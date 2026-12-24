#!/usr/bin/env python3
"""Deterministic VFX/SFX review loop helpers. Requires ffmpeg and ffprobe on PATH."""

from __future__ import annotations

import base64
import json
import math
import re
import shutil
import struct
import subprocess
import wave
from pathlib import Path
from typing import Any

from ..media_policy import validate_final_media

MAX_ITERATIONS = 5
ROOT = Path.cwd().resolve()
STATE_DIR = ROOT / ".sculta-review"


def _run(args: list[str], timeout: int = 180) -> subprocess.CompletedProcess:
    try:
        return subprocess.run(args, check=True, capture_output=True, text=True, timeout=timeout)
    except FileNotFoundError as exc:
        raise RuntimeError(f"Required executable not found: {args[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise RuntimeError((exc.stderr or exc.stdout or str(exc))[-5000:]) from exc


def _path(value: str, must_exist: bool = True) -> Path:
    p = (ROOT / value).resolve() if not Path(value).is_absolute() else Path(value).resolve()
    if p != ROOT and ROOT not in p.parents:
        raise ValueError(f"Path escapes the Sculta workspace: {value}")
    if must_exist and not p.is_file():
        raise ValueError(f"Asset does not exist or is not a file: {value}")
    return p


def _probe(path: Path) -> dict[str, Any]:
    data = json.loads(
        _run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(path)]
        ).stdout
    )
    fmt, streams = data.get("format", {}), data.get("streams", [])
    return {
        "duration": float(fmt.get("duration", 0) or 0),
        "size_bytes": int(fmt.get("size", path.stat().st_size) or path.stat().st_size),
        "video": next((s for s in streams if s.get("codec_type") == "video"), None),
        "audio": next((s for s in streams if s.get("codec_type") == "audio"), None),
        "streams": len(streams),
    }


def _validate(script: dict[str, Any]):
    if not isinstance(script, dict):
        raise ValueError("script must be a JSON object")
    source = _path(str(script.get("input_video", "")))
    info = _probe(source)
    if not info["video"]:
        raise ValueError("input_video has no video stream")
    start, end = float(script.get("start", 0)), float(script.get("end", info["duration"]))
    if not (
        math.isfinite(start) and math.isfinite(end) and 0 <= start < end <= info["duration"] + 0.05
    ):
        raise ValueError(
            f"Invalid range {start}..{end}; source duration is {info['duration']:.3f}s"
        )
    audio, overlays = script.get("audio", []), script.get("overlays", [])
    if not isinstance(audio, list) or not isinstance(overlays, list):
        raise ValueError("audio and overlays must be arrays")
    assets = [source]
    for item in audio:
        p = _path(str(item.get("path", "")))
        if not _probe(p)["audio"]:
            raise ValueError(f"Audio asset has no audio stream: {p.name}")
        if float(item.get("start", 0)) < 0 or not 0 <= float(item.get("volume", 1)) <= 4:
            raise ValueError("audio start must be >= 0 and volume 0..4")
        assets.append(p)
    for item in overlays:
        p = _path(str(item.get("path", "")))
        if p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp"}:
            raise ValueError(f"Overlay must be an image: {p.name}")
        if (
            float(item.get("start", 0)) < 0
            or float(item.get("end", end)) <= float(item.get("start", 0))
            or float(item.get("end", end)) > info["duration"] + 0.05
        ):
            raise ValueError("overlay requires 0 <= start < end within source duration")
        assets.append(p)
    safe_zone = script.get("safe_zone")
    if safe_zone is not None:
        if not isinstance(safe_zone, list) or len(safe_zone) != 4:
            raise ValueError("safe_zone must be normalized [x,y,width,height]")
        sx, sy, sw, sh = map(float, safe_zone)
        if (
            any(not math.isfinite(v) for v in (sx, sy, sw, sh))
            or sx < 0
            or sy < 0
            or sw <= 0
            or sh <= 0
            or sx + sw > 1
            or sy + sh > 1
        ):
            raise ValueError("safe_zone must fit inside normalized frame coordinates 0..1")
    timeline = script.get("timeline", [])
    if not isinstance(timeline, list):
        raise ValueError("timeline must be an array")
    by_track = {}
    for item in timeline:
        p = _path(str(item.get("asset", "")))
        a, b = float(item.get("start", 0)), float(item.get("end", 0))
        if not (math.isfinite(a) and math.isfinite(b) and 0 <= a < b <= info["duration"] + 0.05):
            raise ValueError("timeline item requires 0 <= start < end within source duration")
        track = str(item.get("track", "main"))
        if item.get("exclusive", True):
            by_track.setdefault(track, []).append((a, b))
        bounds = item.get("bounds")
        if bounds is not None:
            if not isinstance(bounds, list) or len(bounds) != 4:
                raise ValueError("timeline bounds must be normalized [x,y,width,height]")
            x, y, w, h = map(float, bounds)
            if (
                any(not math.isfinite(v) for v in (x, y, w, h))
                or x < 0
                or y < 0
                or w <= 0
                or h <= 0
                or x + w > 1
                or y + h > 1
            ):
                raise ValueError(
                    "timeline bounds must fit inside normalized frame coordinates 0..1"
                )
            if safe_zone and (x < sx or y < sy or x + w > sx + sw or y + h > sy + sh):
                raise ValueError(f"timeline asset {p.name} extends outside the declared safe zone")
        assets.append(p)
    for track, intervals in by_track.items():
        intervals.sort()
        for previous, current in zip(intervals, intervals[1:], strict=False):
            if current[0] < previous[1] - 1e-6:
                raise ValueError(f"overlapping exclusive timeline items on track {track!r}")
    return source, info, start, end, assets


def plan_lint(script: dict[str, Any]) -> dict[str, Any]:
    source, info, start, end, assets = _validate(script)
    warnings = []
    if not script.get("audio") and not info["audio"]:
        warnings.append("No audio stream or external audio layer is present.")
    if info["video"].get("width", 0) < 720:
        warnings.append("Source is below 720px wide; final export cannot add real detail.")
    return {
        "ok": True,
        "source": str(source.relative_to(ROOT)),
        "duration_seconds": info["duration"],
        "range_seconds": [start, end],
        "assets": [str(p.relative_to(ROOT)) for p in assets],
        "timeline_items": len(script.get("timeline", [])),
        "safe_zone": script.get("safe_zone"),
        "warnings": warnings,
        "errors": [],
        "safe_workspace": True,
    }


def _render(script: dict[str, Any], output: str, fast: bool) -> dict[str, Any]:
    source, info, start, end, _ = _validate(script)
    target = _path(output, False)
    target.parent.mkdir(parents=True, exist_ok=True)
    audio, overlays = script.get("audio", []), script.get("overlays", [])
    cmd = [
        "ffmpeg",
        "-hide_banner",
        "-loglevel",
        "error",
        "-y",
        "-ss",
        f"{start:.6f}",
        "-i",
        str(source),
    ]
    for item in audio:
        cmd += [
            "-itsoffset",
            str(float(item.get("start", 0)) - start),
            "-i",
            str(_path(item["path"])),
        ]
    for item in overlays:
        cmd += ["-loop", "1", "-i", str(_path(item["path"]))]
    filters = []
    vlabel = "0:v"
    for i, item in enumerate(overlays):
        idx = 1 + len(audio) + i
        out = f"v{i+1}"
        a, b = float(item.get("start", 0)), float(item.get("end", end))
        filters.append(
            f"[{vlabel}][{idx}:v]overlay={item.get('x','(W-w)/2')}:{item.get('y','(H-h)/2')}:enable='between(t,{max(0,a-start):.6f},{max(0,b-start):.6f})'[{out}]"
        )
        vlabel = out
    if audio:
        labels = []
        if info["audio"]:
            filters.append("[0:a]volume=1.0000[asrc]")
            labels.append("[asrc]")
        for i, item in enumerate(audio):
            label = f"a{i}"
            filters.append(f"[{i+1}:a]volume={float(item.get('volume',1)):.4f}[{label}]")
            labels.append(f"[{label}]")
        filters.append(
            "".join(labels) + f"amix=inputs={len(labels)}:duration=longest:normalize=0[aout]"
        )
    if filters:
        cmd += ["-filter_complex", ";".join(filters)]
    cmd += ["-map", f"[{vlabel}]" if overlays else "0:v:0"]
    if audio:
        cmd += ["-map", "[aout]"]
    elif info["audio"]:
        cmd += ["-map", "0:a?"]
    cmd += [
        "-t",
        f"{end-start:.6f}",
        "-map_metadata",
        "-1",
        "-fflags",
        "+bitexact",
        "-flags:v",
        "+bitexact",
        "-movflags",
        "+faststart",
    ]
    if fast:
        cmd += [
            "-vf",
            "scale='min(480,iw)':-2:flags=fast_bilinear,fps=15",
            "-c:v",
            "libx264",
            "-preset",
            "ultrafast",
            "-crf",
            "30",
            "-c:a",
            "aac",
            "-b:a",
            "96k",
        ]
    else:
        cmd += [
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            "-b:a",
            "192k",
        ]
    cmd.append(str(target))
    _run(cmd)
    return {"path": str(target.relative_to(ROOT)), "fast": fast, **_probe(target)}


def record_revision(
    file: str, label: str = "draft", project_id: str | None = None
) -> dict[str, Any]:
    source = _path(file)
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_path = STATE_DIR / "revisions.json"
    state = json.loads(state_path.read_text()) if state_path.exists() else {"revisions": []}
    project = project_id or source.stem
    existing = [x for x in state["revisions"] if x["project"] == project]
    if len(existing) >= MAX_ITERATIONS:
        raise RuntimeError(
            f"Review loop stopped: maximum {MAX_ITERATIONS} revisions reached for {project}"
        )
    number = len(existing) + 1
    folder = STATE_DIR / "revisions" / project
    folder.mkdir(parents=True, exist_ok=True)
    dest = folder / f"v{number}-{source.name}"
    if dest.exists():
        raise RuntimeError("Revision target exists; refusing to overwrite immutable revision")
    shutil.copy2(source, dest)
    item = {
        "project": project,
        "version": f"v{number}",
        "label": label,
        "path": str(dest.relative_to(ROOT)),
        "bytes": dest.stat().st_size,
    }
    state["revisions"].append(item)
    state_path.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    return item


def render_draft(script: dict[str, Any], output: str = "output/review/draft.mp4") -> dict[str, Any]:
    result = _render(script, output, True)
    result["revision"] = record_revision(
        result["path"], "draft", Path(str(script.get("input_video", ""))).stem
    )
    return result


def render_final(script: dict[str, Any], output: str = "output/review/final.mp4") -> dict[str, Any]:
    plan_lint(script)
    result = _render(script, output, False)
    final_path = Path(output)
    validate_final_media(final_path, "review final composite video")
    result["revision"] = record_revision(
        result["path"], "final", Path(str(script.get("input_video", ""))).stem
    )
    return result


def _image(path: Path) -> dict[str, str]:
    return {"mimeType": "image/png", "data": base64.b64encode(path.read_bytes()).decode("ascii")}


def inspect_sheet(file: str, fps: float = 1.0, columns: int = 4) -> dict[str, Any]:
    source = _path(file)
    if not 0.1 <= fps <= 8 or not 1 <= columns <= 6:
        raise ValueError("fps must be 0.1..8 and columns 1..6")
    duration = _probe(source)["duration"]
    sample_fps = min(fps, 16 / max(duration, 0.1))
    target = STATE_DIR / "inspection" / f"{source.stem}-contact.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    vf = f"fps={sample_fps},scale=320:-2:flags=lanczos,drawtext=fontcolor=white:fontsize=13:box=1:boxcolor=black@0.65:text='%{{pts\\:hms}}':x=8:y=8,tile={columns}x4"
    _run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(source),
            "-vf",
            vf,
            "-frames:v",
            "1",
            str(target),
        ]
    )
    return {
        "path": str(target.relative_to(ROOT)),
        "fps": sample_fps,
        "columns": columns,
        "image": _image(target),
    }


def frame_at(file: str, at: float, crop_box: list[int] | None = None) -> dict[str, Any]:
    source = _path(file)
    if at < 0 or at > _probe(source)["duration"]:
        raise ValueError("frame timestamp is outside media duration")
    target = STATE_DIR / "inspection" / f"{source.stem}-{at:.3f}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    vf = "null"
    if crop_box:
        if (
            len(crop_box) != 4
            or any(int(v) < 0 for v in crop_box)
            or int(crop_box[2]) <= 0
            or int(crop_box[3]) <= 0
        ):
            raise ValueError("crop_box must be [x,y,width,height]")
        vf = f"crop={int(crop_box[2])}:{int(crop_box[3])}:{int(crop_box[0])}:{int(crop_box[1])}"
    _run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-ss",
            str(at),
            "-i",
            str(source),
            "-frames:v",
            "1",
            "-vf",
            vf,
            str(target),
        ]
    )
    return {"path": str(target.relative_to(ROOT)), "at_seconds": at, "image": _image(target)}


def inspect_audio(file: str) -> dict[str, Any]:
    source = _path(file)
    info = _probe(source)
    if not info["audio"]:
        raise ValueError("file has no audio stream")
    proc = _run(
        [
            "ffmpeg",
            "-hide_banner",
            "-nostats",
            "-i",
            str(source),
            "-af",
            "ebur128=peak=true,silencedetect=noise=-50dB:d=0.08",
            "-f",
            "null",
            "-",
        ],
        240,
    )
    log = proc.stderr
    integrated = re.findall(r"I:\s*(-?[\d.]+)\s*LUFS", log)
    peaks = re.findall(r"Peak:\s*(-?[\d.]+)\s*dBFS", log)
    starts = re.findall(r"silence_start:\s*([\d.]+)", log)
    ends = re.findall(r"silence_end:\s*([\d.]+)", log)
    raw = subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(source),
            "-vn",
            "-ac",
            "1",
            "-ar",
            "8000",
            "-f",
            "s16le",
            "-",
        ],
        check=True,
        capture_output=True,
        timeout=240,
    ).stdout
    samples = struct.unpack("<" + "h" * (len(raw) // 2), raw[: len(raw) // 2 * 2]) if raw else ()
    peak = max((abs(v) for v in samples), default=0) / 32768
    rms = math.sqrt(sum(v * v for v in samples) / max(len(samples), 1)) / 32768
    hits = []
    block = 80
    for start in range(0, len(samples) - block, block):
        local = max(abs(v) for v in samples[start : start + block]) / 32768
        if local >= 10 ** (-12 / 20) and local > max(rms * 1.8, 0.02):
            stamp = start / 8000
            if not hits or stamp - hits[-1] > 0.08:
                hits.append(round(stamp, 3))

    def db(value: float) -> float:
        return 20 * math.log10(max(value, 1e-12))

    return {
        "duration_seconds": info["duration"],
        "sample_rate": info["audio"].get("sample_rate"),
        "channels": info["audio"].get("channels"),
        "integrated_lufs": float(integrated[-1]) if integrated else None,
        "true_peak_dbfs": float(peaks[-1]) if peaks else db(peak),
        "sample_peak_dbfs": db(peak),
        "rms_dbfs": db(rms),
        "clipping_detected": peak >= 0.999,
        "silence_gaps": [
            {"start": float(a), "end": float(b)} for a, b in zip(starts, ends, strict=False)
        ],
        "transient_timestamps_seconds": hits[:200],
    }


def inspect_texture(file: str) -> dict[str, Any]:
    """Inspect a PNG texture: dimensions, alpha presence, and a base64 preview."""
    source = _path(file)
    data = source.read_bytes()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n" or data[12:16] != b"IHDR":
        raise ValueError("file is not a valid PNG with an IHDR header")
    width, height, depth, color_type = struct.unpack(">IIBB", data[16:26])
    return {
        "width": width,
        "height": height,
        "alpha_channel_present": color_type in (4, 6),
        "preview": {"mimeType": "image/png", "data": base64.b64encode(data).decode("ascii")},
    }


def compare_images(before: str, after: str) -> dict[str, Any]:
    """Produce a side-by-side + difference comparison sheet for two images."""
    a, b = _path(before), _path(after)
    target = STATE_DIR / "inspection" / f"compare-{a.stem}-{b.stem}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    graph = (
        "[0:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2[a];"
        "[1:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2[b];"
        "[a][b]blend=all_mode=difference,lutrgb=r='min(val*4,255)':g='min(val*4,255)':b='min(val*4,255)'[d];[a][b][d]hstack=inputs=3[out]"
    )
    _run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-loop",
            "1",
            "-i",
            str(a),
            "-loop",
            "1",
            "-i",
            str(b),
            "-filter_complex",
            graph,
            "-map",
            "[out]",
            "-frames:v",
            "1",
            str(target),
        ]
    )
    return {"comparison_sheet": _image(target), "path": str(target.relative_to(ROOT))}


def compare_audio(before: str, after: str) -> dict[str, Any]:
    """Compare RMS loudness of two mono WAV files."""

    def rms_db(path: Path) -> float | None:
        with wave.open(str(path), "rb") as wav:
            if wav.getsampwidth() != 2:
                return None
            raw = wav.readframes(wav.getnframes())
        samples = (
            struct.unpack("<" + "h" * (len(raw) // 2), raw[: len(raw) // 2 * 2]) if raw else ()
        )
        if not samples:
            return None
        rms = math.sqrt(sum(v * v for v in samples) / len(samples))
        return 20 * math.log10(max(rms / 32768, 1e-12))

    before_db, after_db = rms_db(_path(before)), rms_db(_path(after))
    delta = round((after_db or 0.0) - (before_db or 0.0), 6)
    return {
        "before": {"rms_dbfs": before_db},
        "after": {"rms_dbfs": after_db},
        "delta": {"rms_dbfs": delta},
        "listening_required": abs(delta) > 0.5,
    }


def compare_renders(before: str, after: str) -> dict[str, Any]:
    a, b = _path(before), _path(after)
    ai, bi = _probe(a), _probe(b)
    target = STATE_DIR / "inspection" / f"compare-{a.stem}-{b.stem}.png"
    target.parent.mkdir(parents=True, exist_ok=True)
    graph = (
        "[0:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2[a];"
        "[1:v]scale=320:180:force_original_aspect_ratio=decrease,pad=320:180:(ow-iw)/2:(oh-ih)/2[b];"
        "[a][b]blend=all_mode=difference,lutrgb=r='min(val*4,255)':g='min(val*4,255)':b='min(val*4,255)'[d];[a][b][d]hstack=inputs=3[out]"
    )
    _run(
        [
            "ffmpeg",
            "-hide_banner",
            "-loglevel",
            "error",
            "-y",
            "-i",
            str(a),
            "-i",
            str(b),
            "-filter_complex",
            graph,
            "-map",
            "[out]",
            "-frames:v",
            "1",
            str(target),
        ]
    )
    return {
        "before": {"duration_seconds": ai["duration"], "size_bytes": ai["size_bytes"]},
        "after": {"duration_seconds": bi["duration"], "size_bytes": bi["size_bytes"]},
        "delta": {
            "duration_seconds": round(bi["duration"] - ai["duration"], 6),
            "size_bytes": bi["size_bytes"] - ai["size_bytes"],
        },
        "comparison_sheet": _image(target),
        "path": str(target.relative_to(ROOT)),
    }

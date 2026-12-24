#!/usr/bin/env python3
"""Coordinate Sculta 3D, VFX and SFX production as one game-event asset bundle.

The 3D command is executed only when a Sculta binary is available. Otherwise
its source script is preserved and the manifest records source_only status.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import sys
from pathlib import Path
from typing import Any

from studios.media_policy import minimum_duration_seconds
from studios.sfx.sfx_studio import PRESETS as SFX_PRESETS
from studios.sfx.sfx_studio import generate_sound
from studios.three_d.three_d_studio import generate_model
from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS
from studios.vfx.vfx_studio import generate_flipbook

ENGINES = {"generic", "roblox", "unity", "unreal"}
MAX_LAYERS = 16
MAX_GEOMETRY_CHARS = 1_000_000


def _slug(value: str, label: str) -> str:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be a string")
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-_").lower()
    if not cleaned or len(cleaned) > 80:
        raise ValueError(f"{label} must contain 1..80 letters, numbers, underscores or hyphens")
    return cleaned


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _receipt(path: Path, root: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(root).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": _hash_file(path),
    }


def _event_seconds(event: dict[str, Any], key: str) -> float:
    value = event.get(key, 0.0)
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"event.{key} must be a finite non-negative number")
    number = float(value)
    if not math.isfinite(number) or number < 0 or number > 86_400:
        raise ValueError(f"event.{key} must be between 0 and 86400 seconds")
    return number


def _lua_number(value: float) -> str:
    return format(value, ".9g")


def build_project(
    brief: dict[str, Any],
    output_dir: str | Path,
    sculta_bin: str | None = None,
    timeout: int = 300,
) -> dict[str, Any]:
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    project_name = _slug(brief.get("project", "sculta-game"), "project")
    event_id = _slug(brief.get("event_id", "game_event"), "event_id")
    engine = brief.get("engine", "generic")
    if engine not in ENGINES:
        raise ValueError(f"engine must be one of: {', '.join(sorted(ENGINES))}")
    if not 1 <= timeout <= 1800:
        raise ValueError("timeout must be in 1..=1800 seconds")

    geometry = brief.get("geometry")
    if not isinstance(geometry, dict) or not isinstance(geometry.get("code"), str):
        raise ValueError("geometry.code must contain a Sculta-Pipe source script")
    geometry_code = geometry["code"].strip()
    if not geometry_code:
        raise ValueError("geometry.code cannot be empty")
    if len(geometry_code) > MAX_GEOMETRY_CHARS:
        raise ValueError(f"geometry.code exceeds {MAX_GEOMETRY_CHARS} characters")

    event_details = brief.get("event", {})
    if not isinstance(event_details, dict):
        raise ValueError("event must be an object containing trigger/timing metadata")
    onset_seconds = _event_seconds(event_details, "onsetSeconds")
    cooldown_seconds = _event_seconds(event_details, "cooldownSeconds")

    vfx_layers = brief.get("vfx", [])
    sfx_layers = brief.get("sfx", [])
    if not isinstance(vfx_layers, list) or not isinstance(sfx_layers, list):
        raise ValueError("vfx and sfx must be arrays of layer objects")
    if len(vfx_layers) > MAX_LAYERS or len(sfx_layers) > MAX_LAYERS:
        raise ValueError(f"each studio supports at most {MAX_LAYERS} layers per event")
    if not vfx_layers:
        raise ValueError("at least one VFX layer is required")
    if not sfx_layers:
        raise ValueError("at least one SFX layer is required")

    # Preflight: generated SFX presets cannot meet the per-file final-media floor,
    # so reject the whole package before generating anything rather than producing
    # partial geometry/VFX that must be discarded.
    for index, layer in enumerate(sfx_layers):
        sample_rate = int(layer.get("sample_rate", 44100))
        duration = layer.get("duration")
        required_duration = minimum_duration_seconds(sample_rate)
        if duration is not None and duration < required_duration:
            raise ValueError(
                f"sfx[{index}] '{layer.get('name', 'unnamed')}' at {duration:.3f}s cannot meet the "
                f"{required_duration:.1f}s final-media floor at {sample_rate} Hz. Short preset "
                "SFX export is blocked; use verified long-form audio instead. Do not invoke "
                "creative studio for a final combined package that requires generated SFX."
            )

    root = Path(output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)
    geometry_dir = root / "geometry"
    geometry_result = generate_model(geometry_code, geometry_dir, sculta_bin, timeout)
    for receipt in [
        geometry_result["source"],
        geometry_result["studioManifest"],
        *geometry_result["outputs"],
    ]:
        receipt["path"] = "geometry/" + receipt["path"]

    generated_vfx = []
    seen_vfx_names: set[str] = set()
    for index, layer in enumerate(vfx_layers):
        if not isinstance(layer, dict):
            raise ValueError(f"vfx[{index}] must be an object")
        preset = layer.get("preset", "explosion")
        if preset not in VFX_PRESETS:
            raise ValueError(
                f"vfx[{index}].preset must be one of: {', '.join(sorted(VFX_PRESETS))}"
            )
        name = _slug(layer.get("name", f"{index:02d}-{preset}"), f"vfx[{index}].name")
        if name in seen_vfx_names:
            raise ValueError(f"duplicate VFX layer name: {name}")
        seen_vfx_names.add(name)
        folder = root / "vfx" / name
        tint = tuple(layer.get("tint", [255, 255, 255]))
        result = generate_flipbook(
            preset,
            folder,
            frames=int(layer.get("frames", 16)),
            resolution=int(layer.get("resolution", 128)),
            columns=int(layer.get("columns", 4)),
            seed=int(layer.get("seed", 7 + index)),
            fps=float(layer.get("fps", 24.0)),
            engine=engine,
            tint=tint,
        )
        png_path, manifest_path = Path(result["png"]), Path(result["manifest"])
        generated_vfx.append(
            {
                "name": name,
                "preset": preset,
                "png": _receipt(png_path, root),
                "manifest": _receipt(manifest_path, root),
                "flipbook": {
                    "frames": result["frames"],
                    "width": result["width"],
                    "height": result["height"],
                    "engine": result["engine"],
                },
            }
        )

    generated_sfx = []
    seen_sfx_names: set[str] = set()
    for index, layer in enumerate(sfx_layers):
        if not isinstance(layer, dict):
            raise ValueError(f"sfx[{index}] must be an object")
        preset = layer.get("preset", "impact")
        if preset not in SFX_PRESETS:
            raise ValueError(
                f"sfx[{index}].preset must be one of: {', '.join(sorted(SFX_PRESETS))}"
            )
        name = _slug(layer.get("name", f"{index:02d}-{preset}"), f"sfx[{index}].name")
        if name in seen_sfx_names:
            raise ValueError(f"duplicate SFX layer name: {name}")
        seen_sfx_names.add(name)
        folder = root / "sfx" / name
        result = generate_sound(
            preset,
            folder,
            duration=layer.get("duration"),
            sample_rate=int(layer.get("sample_rate", 44100)),
            seed=int(layer.get("seed", 19 + index)),
            volume=float(layer.get("volume", 0.85)),
            pitch=float(layer.get("pitch", 1.0)),
        )
        generated_sfx.append(
            {
                "name": name,
                "preset": preset,
                "volume": float(layer.get("volume", 0.85)),
                "wav": _receipt(Path(result["wav"]), root),
                "metadata": _receipt(Path(result["metadata"]), root),
                "audio": {
                    "durationSeconds": result["durationSeconds"],
                    "sampleRate": result["sampleRate"],
                    "frames": result["frames"],
                },
            }
        )

    manifest = {
        "schemaVersion": 1,
        "studio": "sculta-creative-studio",
        "project": project_name,
        "eventId": event_id,
        "engineTarget": engine,
        "geometry": geometry_result,
        "vfx": generated_vfx,
        "sfx": generated_sfx,
        "integration": {
            "eventTiming": event_details,
            "notes": [
                "All assets in this manifest share one event ID and project root.",
                "VFX flipbooks and SFX WAVs are generated files; engine upload/import and runtime wiring remain a separate integration step.",
                "Geometry status is generated only when the Sculta CLI successfully writes a non-empty GLB.",
            ],
        },
    }
    manifest_path = root / "event_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")

    if engine == "roblox":
        lines = [
            "-- Generated by Sculta Creative Studio.",
            "-- Upload each texture/audio file, then replace the placeholder asset IDs.",
            "return {",
            f'    Project = "{project_name}",',
            f'    EventId = "{event_id}",',
            f"    OnsetSeconds = {_lua_number(onset_seconds)},",
            f"    CooldownSeconds = {_lua_number(cooldown_seconds)},",
            "    VFX = {",
        ]
        for layer in generated_vfx:
            lines.extend(
                [
                    "        {",
                    f'            Name = "{layer["name"]}",',
                    '            Texture = "rbxassetid://REPLACE_WITH_UPLOADED_TEXTURE_ID",',
                    f'            Frames = {layer["flipbook"]["frames"]},',
                    "        },",
                ]
            )
        lines.extend(["    },", "    SFX = {"])
        for layer in generated_sfx:
            lines.extend(
                [
                    "        {",
                    f'            Name = "{layer["name"]}",',
                    '            SoundId = "rbxassetid://REPLACE_WITH_UPLOADED_AUDIO_ID",',
                    f'            Volume = {_lua_number(layer["volume"])},',
                    f'            DurationSeconds = {_lua_number(layer["audio"]["durationSeconds"])},',
                    "        },",
                ]
            )
        lines.extend(["    },", "}", ""])
        (root / "GameEvent.lua").write_text("\n".join(lines), encoding="utf-8")

    return {
        "project": project_name,
        "eventId": event_id,
        "engine": engine,
        "geometryStatus": geometry_result["status"],
        "vfxLayers": len(generated_vfx),
        "sfxLayers": len(generated_sfx),
        "manifest": str(manifest_path),
        "robloxModule": str(root / "GameEvent.lua") if engine == "roblox" else None,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sculta Creative Studio: coordinate 3D + VFX + SFX assets."
    )
    parser.add_argument("build", nargs="?", default="build")
    parser.add_argument("--brief", required=True, help="JSON project/event brief")
    parser.add_argument("--output-dir", default="output/creative-studio")
    parser.add_argument(
        "--sculta-bin", default=None, help="Optional path/name of the Sculta CLI binary"
    )
    parser.add_argument("--timeout", type=int, default=300)
    args = parser.parse_args(argv)
    try:
        brief = json.loads(Path(args.brief).read_text(encoding="utf-8"))
        result = build_project(brief, args.output_dir, args.sculta_bin, args.timeout)
        print(json.dumps(result, indent=2))
        return 0 if result["geometryStatus"] in {"generated", "source_only"} else 2
    except (OSError, json.JSONDecodeError, ValueError, RuntimeError) as error:
        print(f"creative-studio: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())

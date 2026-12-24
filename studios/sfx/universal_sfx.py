"""Engine-neutral Sculta SFX recipe compiler and procedural WAV/OGG exporter."""

from __future__ import annotations

import json
import math
import random
import shutil
import struct
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

from studios.mcp_stdio import output_root, safe_path, write_json
from studios.media_policy import minimum_duration_seconds

SCHEMA = "sculta.sfx/1"
DEFAULT_RECIPE: dict[str, Any] = {
    "schema": SCHEMA,
    "name": "heavy_impact",
    "duration": 0.85,
    "sampleRate": 44100,
    "seed": 7,
    "masterVolume": 0.85,
    "layers": [
        {
            "name": "sub_boom",
            "oscillator": "sine",
            "frequency": {"start": 92, "end": 38, "curve": "exponential"},
            "gain": 0.72,
            "envelope": {"attack": 0.002, "decay": 0.18, "sustain": 0.0, "release": 0.3},
            "filter": {"type": "lowpass", "cutoff": 650},
        },
        {
            "name": "debris_crack",
            "oscillator": "saw",
            "frequency": {"start": 620, "end": 145, "curve": "linear"},
            "gain": 0.22,
            "envelope": {"attack": 0.001, "decay": 0.07, "sustain": 0.0, "release": 0.14},
            "noise": {"type": "white", "gain": 0.18},
            "filter": {"type": "highpass", "cutoff": 850},
        },
    ],
}


def _num(value: Any, label: str, low: float, high: float) -> float:
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < low
        or value > high
    ):
        raise ValueError(f"{label} must be a finite number in {low}..{high}")
    return float(value)


def validate_recipe(source: dict[str, Any]) -> dict[str, Any]:
    if not isinstance(source, dict) or source.get("schema") != SCHEMA:
        raise ValueError("recipe must be a JSON object with schema sculta.sfx/1")
    recipe = json.loads(json.dumps(source))
    duration = _num(recipe.get("duration", 1.0), "duration", 0.05, 10.0)
    sample_rate = int(_num(recipe.get("sampleRate", 44100), "sampleRate", 8000, 48000))
    if round(duration * sample_rate) > 480000:
        raise ValueError("requested audio exceeds the 480,000-sample safety budget")
    layers = recipe.get("layers")
    if not isinstance(layers, list) or not 1 <= len(layers) <= 8:
        raise ValueError("layers must contain 1..8 oscillator/noise layers")
    normalized = []
    for index, layer in enumerate(layers):
        if not isinstance(layer, dict):
            raise ValueError("each layer must be an object")
        oscillator = layer.get("oscillator", "sine")
        if oscillator not in {"sine", "triangle", "square", "saw"}:
            raise ValueError("oscillator must be sine, triangle, square or saw")
        freq = layer.get("frequency") or {}
        if not isinstance(freq, dict):
            raise ValueError("frequency must be an object")
        nyquist_limit = min(18000.0, sample_rate * 0.49)
        start = _num(freq.get("start", 440), "frequency.start", 10, nyquist_limit)
        end = _num(freq.get("end", start), "frequency.end", 10, nyquist_limit)
        curve = freq.get("curve", "linear")
        if curve not in {"linear", "exponential"}:
            raise ValueError("frequency.curve must be linear or exponential")
        env = layer.get("envelope") or {}
        if not isinstance(env, dict):
            raise ValueError("envelope must be an object")
        envelope = {
            "attack": _num(env.get("attack", 0.005), "envelope.attack", 0, 10),
            "decay": _num(env.get("decay", 0.1), "envelope.decay", 0, 10),
            "sustain": _num(env.get("sustain", 0.0), "envelope.sustain", 0, 1),
            "release": _num(env.get("release", 0.2), "envelope.release", 0, 10),
        }
        noise = layer.get("noise")
        if noise is not None:
            if not isinstance(noise, dict) or noise.get("type", "white") not in {"white", "pink"}:
                raise ValueError("noise.type must be white or pink")
            noise = {
                "type": noise.get("type", "white"),
                "gain": _num(noise.get("gain", 0.1), "noise.gain", 0, 1),
            }
        filt = layer.get("filter") or {"type": "none"}
        if not isinstance(filt, dict):
            raise ValueError("filter must be an object")
        filter_type = filt.get("type", "none")
        if filter_type not in {"none", "lowpass", "highpass"}:
            raise ValueError("filter.type must be none, lowpass or highpass")
        nyquist_limit = min(20000.0, sample_rate * 0.49)
        cutoff = _num(
            filt.get("cutoff", min(12000.0, nyquist_limit)), "filter.cutoff", 20, nyquist_limit
        )
        normalized.append(
            {
                "name": str(layer.get("name") or f"layer_{index + 1}")[:48],
                "oscillator": oscillator,
                "frequency": {"start": start, "end": end, "curve": curve},
                "gain": _num(layer.get("gain", 0.5), "layer.gain", 0, 2),
                "envelope": envelope,
                "noise": noise,
                "filter": {"type": filter_type, "cutoff": cutoff},
            }
        )
    recipe["name"] = str(recipe.get("name") or "sound")[:64]
    recipe["duration"], recipe["sampleRate"] = duration, sample_rate
    recipe["seed"] = int(_num(recipe.get("seed", 7), "seed", 0, 2**31 - 1))
    recipe["masterVolume"] = _num(recipe.get("masterVolume", 0.85), "masterVolume", 0, 1)
    recipe["layers"] = normalized
    return recipe


def _wave_value(kind: str, phase: float) -> float:
    cycle = phase / math.tau
    frac = cycle - math.floor(cycle)
    sine = math.sin(phase)
    if kind == "sine":
        return sine
    if kind == "triangle":
        return (2.0 / math.pi) * math.asin(sine)
    if kind == "square":
        return 1.0 if sine >= 0 else -1.0
    return 2.0 * frac - 1.0


def _envelope(t: float, duration: float, env: dict[str, float]) -> float:
    attack, decay, sustain, release = env["attack"], env["decay"], env["sustain"], env["release"]
    if attack > 0 and t < attack:
        return t / attack
    if decay > 0 and t < attack + decay:
        return 1.0 + (sustain - 1.0) * ((t - attack) / decay)
    release_start = max(0.0, duration - release)
    if release > 0 and t > release_start:
        return sustain * max(0.0, (duration - t) / release)
    return sustain if attack + decay > 0 else 1.0


def synthesize_recipe(source: dict[str, Any]) -> tuple[bytes, dict[str, Any]]:
    recipe = validate_recipe(source)
    rate, count, duration = (
        recipe["sampleRate"],
        round(recipe["duration"] * recipe["sampleRate"]),
        recipe["duration"],
    )
    rngs = [random.Random(recipe["seed"] + 1009 * i) for i in range(len(recipe["layers"]))]
    phases, low_state, filter_state = [0.0] * len(rngs), [0.0] * len(rngs), [0.0] * len(rngs)
    floats: list[float] = []
    peak, clipping = 0.0, 0
    for index in range(count):
        t, u, mixed = index / rate, index / rate / duration, 0.0
        for li, layer in enumerate(recipe["layers"]):
            freq = layer["frequency"]
            frequency = (
                freq["start"] * ((freq["end"] / freq["start"]) ** u)
                if freq["curve"] == "exponential"
                else freq["start"] + (freq["end"] - freq["start"]) * u
            )
            phases[li] += math.tau * frequency / rate
            env = _envelope(t, duration, layer["envelope"])
            sample = _wave_value(layer["oscillator"], phases[li]) * layer["gain"] * env
            noise = layer["noise"]
            if noise:
                n = rngs[li].uniform(-1.0, 1.0)
                if noise["type"] == "pink":
                    low_state[li] = 0.985 * low_state[li] + 0.015 * n
                    n = 0.68 * low_state[li] + 0.32 * n
                sample += n * noise["gain"] * env
            filt = layer["filter"]
            if filt["type"] != "none":
                alpha = 1.0 - math.exp(-math.tau * filt["cutoff"] / rate)
                filter_state[li] += alpha * (sample - filter_state[li])
                sample = (
                    filter_state[li] if filt["type"] == "lowpass" else sample - filter_state[li]
                )
            mixed += sample
        mixed *= recipe["masterVolume"]
        floats.append(mixed)
        peak = max(peak, abs(mixed))
        if abs(mixed) > 1.0:
            clipping += 1

    # Apply a single transparent peak limiter before PCM conversion: no hard clipping first.
    limiter = min(1.0, 0.98 / peak) if peak > 0.98 else 1.0
    pcm = bytearray(count * 2)
    for index, sample in enumerate(floats):
        value = max(-1.0, min(1.0, sample * limiter))
        struct.pack_into("<h", pcm, index * 2, int(value * 32767))
    final_peak = peak * limiter
    metadata = {
        "schema": SCHEMA,
        "studio": "sculta-sfx",
        "name": recipe["name"],
        "engineAgnostic": True,
        "format": "WAV PCM signed 16-bit little-endian",
        "channels": 1,
        "sampleRate": rate,
        "durationSeconds": count / rate,
        "frames": count,
        "layers": len(recipe["layers"]),
        "seed": recipe["seed"],
        "preLimiterPeakDbfs": round(20 * math.log10(max(peak, 1e-9)), 2),
        "peakDbfs": round(20 * math.log10(max(final_peak, 1e-9)), 2),
        "limiterEngaged": limiter < 1.0,
        "limiterGain": round(limiter, 6),
        "preLimiterOverrangeSamples": clipping,
        "notes": [
            "The JSON recipe is the portable source of truth.",
            "Procedural mono game SFX; not recorded Foley, voice or music.",
        ],
    }
    return bytes(pcm), metadata


def _write_wav(path: Path, pcm: bytes, sample_rate: int) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm)


def export_recipe(
    source: dict[str, Any], output_dir: str, formats: list[str] | None = None
) -> dict[str, Any]:
    recipe = validate_recipe(source)
    formats = ["wav", "json"] if formats is None else list(formats)
    if not formats or any(fmt not in {"wav", "ogg", "json"} for fmt in formats):
        raise ValueError("formats may contain only wav, ogg and json")
    if "json" not in formats:
        formats.append("json")  # Always preserve the portable recipe master.
    required_duration = minimum_duration_seconds(recipe["sampleRate"])
    pcm, metadata = synthesize_recipe(recipe)
    out = safe_path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths: dict[str, str] = {}
    wav_path = out / "sound.wav"
    if "wav" in formats or "ogg" in formats:
        _write_wav(wav_path, pcm, recipe["sampleRate"])
        paths["wavMaster"] = str(wav_path.relative_to(output_root()))
    if "ogg" in formats:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise ValueError(
                "OGG export needs ffmpeg on PATH; WAV export works without external tools"
            )
        ogg_path = out / "sound.ogg"
        proc = subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(wav_path),
                "-c:a",
                "libvorbis",
                "-q:a",
                "4",
                str(ogg_path),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise ValueError(
                "ffmpeg OGG export failed: " + (proc.stderr.strip() or "unknown error")
            )
        paths["ogg"] = str(ogg_path.relative_to(output_root()))
    if "json" in formats:
        manifest_path = out / "sound.json"
        write_json(
            manifest_path,
            {
                "schema": SCHEMA,
                "name": recipe["name"],
                "engineAgnostic": True,
                "recipe": recipe,
                "audio": metadata,
            },
        )
        paths["manifest"] = str(manifest_path.relative_to(output_root()))
    return {
        "name": recipe["name"],
        "paths": paths,
        "metadata": metadata,
        "engineAgnosticMaster": "sound.json",
    }


def _decode_pcm(data: bytes, width: int) -> list[int]:
    if width == 2:
        return list(struct.unpack("<" + "h" * (len(data) // 2), data[: len(data) // 2 * 2]))
    if width == 1:
        return [byte - 128 for byte in data]
    if width == 3:
        values = []
        for i in range(0, len(data) - 2, 3):
            raw = data[i] | (data[i + 1] << 8) | (data[i + 2] << 16)
            values.append(raw - (1 << 24) if raw & (1 << 23) else raw)
        return values
    if width == 4:
        return list(struct.unpack("<" + "i" * (len(data) // 4), data[: len(data) // 4 * 4]))
    raise ValueError("unsupported WAV sample width; use 8, 16, 24 or 32-bit PCM")


def _spectrum(samples: list[int], sample_rate: int) -> list[dict[str, Any]]:
    n = min(2048, len(samples))
    if n < 32:
        return []
    data, scale, magnitudes = samples[:n], max(abs(v) for v in samples[:n]) or 1, []
    for k in range(1, min(257, n // 2)):
        real = imag = 0.0
        for i, value in enumerate(data):
            window = 0.5 - 0.5 * math.cos(math.tau * i / max(n - 1, 1))
            angle = math.tau * k * i / n
            sample = value / scale * window
            real += sample * math.cos(angle)
            imag -= sample * math.sin(angle)
        magnitudes.append((math.hypot(real, imag), k * sample_rate / n))
    top = sorted(magnitudes, reverse=True)[:3]
    return [
        {"frequencyHz": round(freq, 1), "relativeMagnitude": round(mag / max(top[0][0], 1e-9), 3)}
        for mag, freq in top
    ]


def _metrics_from_wav(path: Path) -> dict[str, Any]:
    with wave.open(str(path), "rb") as wav:
        channels, width, rate, frames = (
            wav.getnchannels(),
            wav.getsampwidth(),
            wav.getframerate(),
            wav.getnframes(),
        )
        raw = wav.readframes(frames)
    samples = _decode_pcm(raw, width)
    max_value = 127 if width == 1 else (1 << (width * 8 - 1)) - 1
    peak = max((abs(v) for v in samples), default=0)
    rms = math.sqrt(sum(v * v for v in samples) / max(1, len(samples)))
    clipping = sum(1 for v in samples if abs(v) >= max_value)
    norm = max(max_value, 1)
    return {
        "format": "WAV PCM",
        "channels": channels,
        "bitsPerSample": width * 8,
        "sampleRate": rate,
        "frames": frames,
        "durationSeconds": round(frames / rate, 6),
        "peakDbfs": round(20 * math.log10(max(peak / norm, 1e-9)), 2),
        "rmsDbfs": round(20 * math.log10(max(rms / norm, 1e-9)), 2),
        "clippingSamples": clipping,
        "clippingDetected": clipping > 0,
        "frequencySummary": _spectrum(samples, rate),
    }


def inspect_wav(path_value: str) -> dict[str, Any]:
    path = safe_path(path_value, must_exist=True)
    if path.suffix.lower() != ".wav":
        raise ValueError("inspect_wav requires a .wav file")
    result = _metrics_from_wav(path)
    result["path"] = str(path.relative_to(output_root()))
    return result


def inspect_ogg(path_value: str) -> dict[str, Any]:
    path = safe_path(path_value, must_exist=True)
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError(
            "OGG inspection requires ffmpeg on PATH; WAV inspection has no external dependency"
        )
    with tempfile.TemporaryDirectory() as temp:
        decoded = Path(temp) / "decoded.wav"
        proc = subprocess.run(
            [
                ffmpeg,
                "-y",
                "-loglevel",
                "error",
                "-i",
                str(path),
                "-c:a",
                "pcm_s16le",
                str(decoded),
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if proc.returncode != 0:
            raise ValueError(
                "ffmpeg could not decode OGG: " + (proc.stderr.strip() or "unknown error")
            )
        result = _metrics_from_wav(decoded)
    result["path"] = str(path.relative_to(output_root()))
    result["sourceFormat"] = "OGG Vorbis"
    return result


def inspect_recipe(source: dict[str, Any]) -> dict[str, Any]:
    recipe = validate_recipe(source)
    pcm, metadata = synthesize_recipe(recipe)
    samples = list(struct.unpack("<" + "h" * (len(pcm) // 2), pcm))
    return {
        "valid": True,
        "schema": SCHEMA,
        "name": recipe["name"],
        "durationSeconds": metadata["durationSeconds"],
        "sampleRate": recipe["sampleRate"],
        "layers": len(recipe["layers"]),
        "peakDbfs": metadata["peakDbfs"],
        "limiterEngaged": metadata["limiterEngaged"],
        "preLimiterOverrangeSamples": metadata["preLimiterOverrangeSamples"],
        "clippingDetected": False,
        "frequencySummary": _spectrum(samples, recipe["sampleRate"]),
        "recommendation": "Listen to the WAV in-context before shipping.",
    }

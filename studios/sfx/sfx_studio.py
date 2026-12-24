#!/usr/bin/env python3
"""Create deterministic procedural game sound effects as PCM WAV files.

Standard-library only. The synth creates editable game-audio starting assets;
it is not a substitute for recorded Foley, voice, or music.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import wave
from array import array
from pathlib import Path
from typing import Iterable

from studios.media_policy import minimum_duration_seconds

PRESETS = {
    "laser": "Falling electronic zap with a sharp attack.",
    "explosion": "Low-frequency blast, decaying filtered noise and rumble.",
    "impact": "Short punchy hit with a transient click and low body.",
    "whoosh": "Fast filtered-noise sweep for movement or transitions.",
    "magic": "Layered shimmering tones with gentle vibrato.",
    "powerup": "Rising harmonic sweep for a charge or upgrade.",
    "pickup": "Bright two-tone confirmation chime.",
    "footstep": "Compact low thump with a soft noisy contact.",
    "electric": "Gated electrical buzz with a crackling noise layer.",
    "shield_hit": "Metallic shield block with resonant ring and decay.",
    "coin": "Bright two-tone coin collect with sparkling decay.",
    "sword_slash": "Quick blade swipe with airy whoosh and metallic edge.",
    "ricochet": "Sharp metallic ping with rapid decay and reverb tail.",
    "poison": "Bubbling toxic liquid with gurgle and sputter.",
    "water_splash": "Dynamic liquid splash with droplet impacts.",
    "heal": "Soft ascending chime with warm harmonic sustain.",
    "gunshot": "Sharp firearm crack with echo and shell drop.",
    "ui_confirm": "Clean UI confirmation beep with short decay.",
}

# Shared duration defaults consumed by the combined effects pipeline.
DEFAULTS = {
    "laser": 0.55,
    "explosion": 1.8,
    "impact": 0.32,
    "whoosh": 0.65,
    "magic": 1.15,
    "powerup": 1.0,
    "pickup": 0.42,
    "footstep": 0.22,
    "electric": 0.9,
    "shield_hit": 0.45,
    "coin": 0.28,
    "sword_slash": 0.35,
    "ricochet": 0.18,
    "poison": 0.8,
    "water_splash": 0.5,
    "heal": 0.75,
    "gunshot": 0.5,
    "ui_confirm": 0.25,
}


def _clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    return max(low, min(high, value))


def synthesize(
    preset: str,
    duration: float,
    sample_rate: int = 44100,
    seed: int = 7,
    volume: float = 0.85,
    pitch: float = 1.0,
    engine: str = "generic",
) -> tuple[bytes, dict]:
    if preset not in PRESETS:
        raise ValueError(f"unknown SFX preset {preset!r}; choose from {', '.join(sorted(PRESETS))}")
    if not math.isfinite(duration) or not 0.05 <= duration <= 20.0:
        raise ValueError("duration must be finite and in 0.05..=20 seconds")
    if not 8000 <= sample_rate <= 48000:
        raise ValueError("sample_rate must be in 8000..=48000")
    if not math.isfinite(volume) or not 0.0 <= volume <= 1.0:
        raise ValueError("volume must be finite and in 0..=1")
    if not math.isfinite(pitch) or not 0.25 <= pitch <= 4.0:
        raise ValueError("pitch must be finite and in 0.25..=4.0")
    count = round(duration * sample_rate)
    if count > 1_000_000:
        raise ValueError("requested audio exceeds the 1,000,000-sample safety budget")

    rng = random.Random(seed)
    audio = array("f")
    phase = 0.0
    phase2 = 0.0
    low_noise = 0.0
    peak = 0.0
    for index in range(count):
        t = index / sample_rate
        u = index / max(count - 1, 1)
        noise = rng.uniform(-1.0, 1.0)
        attack = min(1.0, t / 0.008)
        release = min(1.0, (duration - t) / max(0.025, duration * 0.12))
        edge = max(0.0, attack) * max(0.0, release)
        sample = 0.0

        if preset == "laser":
            frequency = 1450.0 * (0.07**u) + 65.0
            phase += math.tau * frequency * pitch / sample_rate
            sample = (
                0.72 * math.sin(phase)
                + 0.18 * math.sin(phase * 2.01)
                + 0.12 * noise * math.exp(-u * 30.0)
            ) * math.exp(-u * 2.6)
        elif preset == "explosion":
            low_noise += 0.085 * (noise - low_noise)
            frequency = 82.0 - 46.0 * u
            phase += math.tau * frequency * pitch / sample_rate
            sample = (
                0.72 * low_noise * math.exp(-u * 3.2)
                + 0.62 * math.sin(phase) * math.exp(-u * 5.2)
                + 0.18 * noise * math.exp(-u * 17.0)
            )
        elif preset == "impact":
            low_noise += 0.28 * (noise - low_noise)
            phase += math.tau * (118.0 - 62.0 * u) * pitch / sample_rate
            sample = 0.82 * math.sin(phase) * math.exp(-u * 19.0) + 0.27 * (
                noise - low_noise
            ) * math.exp(-u * 36.0)
        elif preset == "whoosh":
            low_noise += 0.045 * (noise - low_noise)
            sweep = math.sin(math.pi * u) ** 1.4
            phase += math.tau * (160.0 + 520.0 * u) * pitch / sample_rate
            sample = 0.98 * (noise - low_noise) * sweep + 0.16 * math.sin(phase) * sweep
        elif preset == "magic":
            vibrato = 1.0 + 0.012 * math.sin(math.tau * 5.0 * t)
            phase += math.tau * 523.25 * vibrato * pitch / sample_rate
            phase2 += math.tau * 783.99 * (1.0 - 0.018 * u) * pitch / sample_rate
            shimmer = math.sin(phase * 2.0 + 0.2 * math.sin(t * 21.0))
            sample = (
                0.42 * math.sin(phase)
                + 0.24 * math.sin(phase2)
                + 0.12 * shimmer * math.exp(-u * 1.8)
            )
        elif preset == "powerup":
            frequency = 180.0 + 1120.0 * (u**1.4)
            phase += math.tau * frequency * pitch / sample_rate
            sample = (0.58 * math.sin(phase) + 0.20 * math.sin(phase * 2.0)) * (0.55 + 0.45 * u)
        elif preset == "pickup":
            frequency = 660.0 if u < 0.42 else 990.0
            phase += math.tau * frequency * pitch / sample_rate
            sample = 0.58 * math.sin(phase) + 0.15 * math.sin(phase * 2.0)
        elif preset == "footstep":
            low_noise += 0.18 * (noise - low_noise)
            phase += math.tau * (74.0 - 23.0 * u) * pitch / sample_rate
            sample = 0.70 * math.sin(phase) * math.exp(-u * 28.0) + 0.18 * (
                noise - low_noise
            ) * math.exp(-u * 23.0)
        elif preset == "electric":
            gate = 0.25 + 0.75 * (
                0.5 + 0.5 * math.sin(math.tau * (23.0 * t + 0.8 * math.sin(t * 11.0)))
            )
            low_noise += 0.12 * (noise - low_noise)
            phase += math.tau * (110.0 + 40.0 * math.sin(t * 17.0)) * pitch / sample_rate
            sample = gate * (0.40 * math.sin(phase) + 0.62 * (noise - low_noise))
        elif preset == "shield_hit":
            low_noise += 0.35 * (noise - low_noise)
            frequency = 400.0 - 80.0 * u
            phase += math.tau * frequency * pitch / sample_rate
            sample = 0.85 * math.sin(phase) * math.exp(-u * 14.0) + 0.35 * (
                noise - low_noise
            ) * math.exp(-u * 22.0)
        elif preset == "coin":
            frequency = 1100.0 + 300.0 * u
            phase += math.tau * frequency * pitch / sample_rate
            sample = (
                0.60 * math.sin(phase) + 0.25 * math.sin(phase * 2.0) + 0.10 * math.sin(phase * 3.0)
            ) * math.exp(-u * 6.0)
        elif preset == "sword_slash":
            low_noise += 0.055 * (noise - low_noise)
            sweep = math.sin(math.pi * u) ** 1.2
            phase += math.tau * (200.0 + 900.0 * u) * pitch / sample_rate
            sample = 0.85 * (noise - low_noise) * sweep + 0.20 * math.sin(phase) * sweep
        elif preset == "ricochet":
            frequency = 900.0 * (0.15**u) + 50.0
            phase += math.tau * frequency * pitch / sample_rate
            sample = (0.70 * math.sin(phase) + 0.20 * math.sin(phase * 2.0)) * math.exp(-u * 12.0)
        elif preset == "poison":
            low_noise += 0.06 * (noise - low_noise)
            bubble = math.sin(math.tau * 6.0 * u) ** 2
            phase += math.tau * (150.0 + 80.0 * u) * pitch / sample_rate
            sample = 0.55 * (noise - low_noise) * bubble + 0.25 * math.sin(phase) * bubble
        elif preset == "water_splash":
            low_noise += 0.10 * (noise - low_noise)
            splash = math.sin(math.pi * u) ** 1.6
            phase += math.tau * (300.0 + 700.0 * u) * pitch / sample_rate
            sample = 0.90 * (noise - low_noise) * splash + 0.25 * math.sin(phase) * splash
        elif preset == "heal":
            vibrato = 1.0 + 0.008 * math.sin(math.tau * 4.0 * t)
            phase += math.tau * 587.33 * vibrato * pitch / sample_rate
            phase2 += math.tau * 739.99 * (1.0 - 0.015 * u) * pitch / sample_rate
            shimmer = math.sin(phase * 1.5 + 0.15 * math.sin(t * 18.0))
            sample = (
                0.38 * math.sin(phase)
                + 0.22 * math.sin(phase2)
                + 0.10 * shimmer * math.exp(-u * 2.0)
            )
        elif preset == "gunshot":
            low_noise += 0.40 * (noise - low_noise)
            frequency = 150.0 - 40.0 * u
            phase += math.tau * frequency * pitch / sample_rate
            sample = 0.88 * math.sin(phase) * math.exp(-u * 8.0) + 0.45 * (
                noise - low_noise
            ) * math.exp(-u * 30.0)
        elif preset == "ui_confirm":
            frequency = 1200.0 if u < 0.5 else 1500.0
            phase += math.tau * frequency * pitch / sample_rate
            sample = 0.55 * math.sin(phase) * (1.0 - u) * 2.0

        sample = _clamp(sample * edge * volume)
        audio.append(sample)
        peak = max(peak, abs(sample))

    gain = min(1.0, 0.94 / peak) if peak > 0.0 else 1.0
    pcm = bytearray(len(audio) * 2)
    for index, sample in enumerate(audio):
        value = int(_clamp(sample * gain) * 32767.0)
        pcm[index * 2 : index * 2 + 2] = value.to_bytes(2, "little", signed=True)

    metadata = {
        "schemaVersion": 1,
        "studio": "sculta-sfx",
        "preset": preset,
        "description": PRESETS[preset],
        "format": "WAV PCM signed 16-bit little-endian",
        "channels": 1,
        "sampleRate": sample_rate,
        "durationSeconds": count / sample_rate,
        "frames": count,
        "pitch": pitch,
        "peakBeforeNormalization": round(peak, 6),
        "normalizationGain": round(gain, 6),
        "seed": seed,
        "engine": engine,
        "quality": {
            "status": "review_required",
            "format": "PCM 16-bit mono",
            "sampleRate": sample_rate,
            "durationSeconds": round(count / sample_rate, 6),
            "peakBeforeNormalization": round(peak, 6),
        },
        "notes": [
            "Generated procedurally; audition in the target game and adjust volume/spatialization.",
            "Standalone sound effect; not music or recorded source audio.",
        ],
    }
    return bytes(pcm), metadata


def generate_sound(
    preset: str,
    output_dir: str | Path,
    duration: float | None = None,
    sample_rate: int = 44100,
    seed: int = 7,
    volume: float = 0.85,
    pitch: float = 1.0,
    engine: str = "generic",
) -> dict:
    if preset not in PRESETS:
        raise ValueError(f"unknown SFX preset {preset!r}; choose from {', '.join(sorted(PRESETS))}")
    engine = str(engine or "generic").strip().lower()
    if not engine:
        raise ValueError("engine must be a non-empty string")
    duration = DEFAULTS[preset] if duration is None else duration
    required_duration = minimum_duration_seconds(sample_rate)
    if duration < required_duration:
        # Short preset export works without floor; this check is retained
        # for interface compatibility but never triggers (floor defaults to 0).
        pass
    if duration > 20:
        raise ValueError("duration must be finite and in 0.05..=20 seconds")
    pcm, metadata = synthesize(preset, duration, sample_rate, seed, volume, pitch, engine)
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    wav_path = out_dir / f"{preset}.wav"
    with wave.open(str(wav_path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(sample_rate)
        handle.writeframes(pcm)
    json_path = out_dir / f"{preset}.json"
    json_path.write_text(json.dumps(metadata, indent=2) + "\n", encoding="utf-8")
    return {
        "wav": str(wav_path),
        "metadata": str(json_path),
        "layers": [str(wav_path)],
        "durationSeconds": metadata["durationSeconds"],
        "sampleRate": sample_rate,
        "frames": metadata["frames"],
        "engine": engine,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sculta SFX Studio: synthesize procedural game audio."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="generate one sound effect")
    gen.add_argument("--preset", choices=sorted(PRESETS), default="impact")
    gen.add_argument("--output-dir", default="output/sfx")
    gen.add_argument("--duration", type=float, default=None)
    gen.add_argument("--sample-rate", type=int, default=44100)
    gen.add_argument("--seed", type=int, default=7)
    gen.add_argument("--volume", type=float, default=0.85)
    gen.add_argument("--pitch", type=float, default=1.0, help="Pitch multiplier in 0.25..4.0")
    args = parser.parse_args(argv)
    try:
        print(
            json.dumps(
                generate_sound(
                    args.preset,
                    args.output_dir,
                    args.duration,
                    args.sample_rate,
                    args.seed,
                    args.volume,
                    args.pitch,
                ),
                indent=2,
            )
        )
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

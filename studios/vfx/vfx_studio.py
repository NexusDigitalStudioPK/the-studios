#!/usr/bin/env python3
"""Generate deterministic transparent VFX flipbooks and engine-neutral manifests.

Standard-library only. The PNG is an RGBA sprite sheet; effect.json describes how
an agent can play it in a target engine. This is an offline asset generator,
not a real-time particle simulator.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import struct
import zlib
from pathlib import Path
from typing import Iterable

from studios.media_policy import validate_final_media

PRESETS = {
    "fire": {
        "colors": [(105, 12, 2), (235, 52, 5), (255, 154, 22), (255, 238, 150)],
        "blend": "additive",
        "description": "Rising flame plume with animated tongues and embers.",
    },
    "explosion": {
        "colors": [(95, 12, 3), (220, 48, 7), (255, 145, 35), (255, 239, 175)],
        "blend": "additive",
        "description": "Expanding hot shock ring, bright core and radial fragments.",
    },
    "impact": {
        "colors": [(70, 22, 4), (210, 82, 12), (255, 198, 75), (255, 250, 205)],
        "blend": "additive",
        "description": "Fast expanding impact ring with short-lived sparks.",
    },
    "smoke": {
        "colors": [(45, 48, 56), (105, 112, 122), (170, 175, 182), (220, 222, 225)],
        "blend": "alpha",
        "description": "Soft rolling smoke puffs that lift and disperse.",
    },
    "energy": {
        "colors": [(8, 38, 100), (13, 117, 225), (68, 220, 255), (222, 250, 255)],
        "blend": "additive",
        "description": "Pulsing cyan energy ring with a bright inner core.",
    },
    "magic": {
        "colors": [(55, 15, 120), (145, 45, 220), (235, 115, 255), (255, 225, 255)],
        "blend": "additive",
        "description": "Arcane spiral, motes and pulsing violet glow.",
    },
    "portal": {
        "colors": [(4, 44, 70), (0, 150, 168), (60, 240, 220), (220, 255, 250)],
        "blend": "additive",
        "description": "Swirling luminous portal ring.",
    },
    "lightning": {
        "colors": [(30, 55, 145), (80, 145, 255), (190, 225, 255), (255, 255, 255)],
        "blend": "additive",
        "description": "Jagged radial electrical arcs and a bright flash.",
    },
    "spark": {
        "colors": [(115, 30, 5), (245, 105, 15), (255, 210, 85), (255, 255, 225)],
        "blend": "additive",
        "description": "Short energetic starburst and drifting sparks.",
    },
    "muzzle_flash": {
        "colors": [(255, 240, 200), (255, 150, 30), (255, 80, 10), (255, 255, 255)],
        "blend": "additive",
        "description": "Brief muzzle flash with smoke ring and embers.",
    },
    "heal": {
        "colors": [(10, 140, 60), (60, 220, 120), (180, 255, 200), (240, 255, 240)],
        "blend": "additive",
        "description": "Soft healing aura with rising green motes.",
    },
    "shield": {
        "colors": [(30, 120, 200), (80, 180, 255), (150, 220, 255), (220, 245, 255)],
        "blend": "alpha",
        "description": "Translucent energy shield with hexagonal ripple pattern.",
    },
    "poison": {
        "colors": [(60, 140, 30), (120, 220, 40), (200, 255, 100), (240, 255, 200)],
        "blend": "additive",
        "description": "Toxic green gas cloud with bubbling surface.",
    },
    "water_splash": {
        "colors": [(40, 100, 160), (80, 160, 220), (160, 220, 255), (230, 250, 255)],
        "blend": "alpha",
        "description": "Dynamic water splash with droplets and spray.",
    },
    "dust": {
        "colors": [(150, 130, 100), (190, 170, 140), (220, 210, 190), (240, 235, 225)],
        "blend": "alpha",
        "description": "Choking dust cloud with settling particles.",
    },
}


def _clamp(value: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, value))


def _smooth(value: float) -> float:
    value = _clamp(value)
    return value * value * (3.0 - 2.0 * value)


def _palette(value: float, colors: list[tuple[int, int, int]]) -> tuple[int, int, int]:
    value = _clamp(value)
    scaled = value * (len(colors) - 1)
    index = min(int(scaled), len(colors) - 2)
    amount = scaled - index
    a, b = colors[index], colors[index + 1]
    return tuple(round(a[c] + (b[c] - a[c]) * amount) for c in range(3))


def _field(preset: str, x: float, y: float, t: float) -> float:
    dx, dy = x - 0.5, y - 0.5
    radius = math.hypot(dx, dy)
    angle = math.atan2(dy, dx)

    if preset == "fire":
        center = 0.5 + 0.055 * math.sin(t * math.tau * 1.4 + y * 8.0)
        width = 0.075 + 0.23 * _clamp(y + 0.08)
        tongues = 0.72 + 0.28 * math.sin(angle * 5.0 + t * 7.0 + y * 13.0)
        body = max(0.0, 1.0 - abs(x - center) / width) ** 1.35
        vertical = _smooth((0.99 - y) / 0.18) * _smooth((y + 0.12) / 0.18)
        return _clamp(body * vertical * tongues)

    if preset in ("explosion", "impact", "spark"):
        expansion = 0.04 + (0.64 if preset == "explosion" else 0.56) * t
        width = (0.028 if preset != "impact" else 0.018) + 0.055 * (1.0 - t)
        ring = math.exp(-(((radius - expansion) / width) ** 2)) * (1.0 - 0.58 * t)
        core = math.exp(-radius / (0.11 + 0.22 * t)) * (1.0 - t) ** 2
        rays = max(0.0, math.cos(angle * (12 if preset == "spark" else 9) + t * 5.0)) ** 18
        rays *= math.exp(-radius * 2.4) * (1.0 - 0.35 * t)
        return _clamp(max(ring, core * 0.85, rays * 0.9))

    if preset == "smoke":
        intensity = 0.0
        for index in range(5):
            phase = index * 1.71
            cx = 0.5 + 0.105 * math.sin(phase + t * 2.4)
            cy = 0.56 - 0.045 * index - 0.12 * t
            sx = 0.15 + 0.025 * math.sin(phase + t * 3.0)
            sy = 0.14 + 0.015 * index
            blob = math.exp(-(((x - cx) / sx) ** 2 + ((y - cy) / sy) ** 2) * 1.4)
            intensity = max(intensity, blob * (0.78 - 0.06 * index))
        return _clamp(intensity * (1.0 - 0.3 * t))

    if preset == "energy":
        target = 0.27 + 0.045 * math.sin(angle * 5.0 + t * math.tau)
        ring = math.exp(-(((radius - target) / 0.035) ** 2))
        halo = 0.36 * math.exp(-(((radius - target) / 0.10) ** 2))
        core = 0.48 * math.exp(-radius / 0.18) * (0.6 + 0.4 * math.sin(t * math.tau) ** 2)
        return _clamp(max(ring, halo, core))

    if preset in ("magic", "portal"):
        target = 0.30 + 0.055 * math.sin(angle * 3.0 - t * math.tau)
        ring = math.exp(-(((radius - target) / (0.022 if preset == "portal" else 0.034)) ** 2))
        swirl = max(0.0, math.cos(angle * 7.0 - radius * 35.0 + t * math.tau * 2.0)) ** 5
        swirl *= math.exp(-abs(radius - 0.29) * 8.0)
        center = math.exp(-radius / 0.16) * (0.25 + 0.2 * math.sin(t * math.tau) ** 2)
        return _clamp(max(ring, swirl * 0.75, center))

    if preset == "lightning":
        branches = max(0.0, math.cos(angle * 8.0 + 0.55 * math.sin(angle * 3.0 + t * 8.0))) ** 28
        branches *= math.exp(-radius * 1.1) * (0.55 + 0.45 * math.sin(t * math.tau * 2.0) ** 2)
        flash = math.exp(-radius / 0.18) * max(0.0, 1.0 - t * 1.7)
        return _clamp(max(branches, flash * 0.75))

    if preset == "muzzle_flash":
        flash = math.exp(-radius / 0.15) * max(0.0, 1.0 - t * 2.0)
        ring = math.exp(-(((radius - 0.28) / 0.025) ** 2)) * (1.0 - t * 1.5)
        return _clamp(max(flash, ring * 0.8))

    if preset == "heal":
        pulse = 0.4 + 0.3 * math.sin(t * math.tau * 3.0)
        ring = math.exp(-(((radius - 0.32) / 0.030) ** 2)) * pulse
        swirl = max(0.0, math.cos(angle * 6.0 - t * math.tau * 2.0)) ** 4
        swirl *= math.exp(-abs(radius - 0.30) * 6.0)
        return _clamp(max(ring, swirl * 0.7))

    if preset == "shield":
        ring = math.exp(-(((radius - 0.40) / 0.018) ** 2)) * (1.0 - 0.3 * t)
        hex_pattern = max(0.0, math.cos(angle * 6.0 + t * math.tau) ** 10)
        hex_pattern *= math.exp(-abs(radius - 0.40) * 4.0)
        return _clamp(max(ring, hex_pattern * 0.6))

    if preset == "poison":
        bubbles = 0.0
        for i in range(4):
            bx = 0.30 + 0.12 * math.sin(angle * 3.0 + t * math.tau * 2.0 + i)
            by = 0.40 + 0.08 * math.cos(t * math.tau * 1.5 + i * 1.5)
            blob = math.exp(-(((x - bx) / 0.05) ** 2 + ((y - by) / 0.07) ** 2) * 2.0)
            bubbles = max(bubbles, blob * (0.7 - 0.1 * i))
        swirl = max(0.0, math.sin(angle * 8.0 - t * math.tau * 3.0)) ** 3
        swirl *= math.exp(-radius * 1.5)
        return _clamp(max(bubbles, swirl * 0.6))

    if preset == "water_splash":
        splash = math.exp(-radius / 0.20) * max(0.0, 1.0 - t * 2.2)
        ring = math.exp(-(((radius - 0.30) / 0.035) ** 2)) * max(0.0, 1.0 - t * 1.8)
        droplets = max(0.0, math.cos(angle * 10.0 + t * math.tau * 4.0)) ** 20
        droplets *= math.exp(-radius * 2.0)
        return _clamp(max(splash, ring, droplets * 0.7))

    if preset == "dust":
        clouds = 0.0
        for i in range(3):
            cx = 0.35 + 0.08 * math.sin(t * math.tau * 1.0 + i * 2.0)
            cy = 0.50 + 0.05 * math.cos(t * math.tau * 0.8 + i * 2.5)
            blob = math.exp(-(((x - cx) / 0.10) ** 2 + ((y - cy) / 0.08) ** 2) * 1.5)
            clouds = max(clouds, blob * (0.75 - 0.15 * i))
        return _clamp(clouds * (1.0 - 0.4 * t))

    return 0.0


def _blend_particle(
    frame: bytearray,
    resolution: int,
    cx: float,
    cy: float,
    radius: float,
    strength: float,
    color: tuple[int, int, int],
) -> None:
    if strength <= 0.0 or radius <= 0.0:
        return
    x0 = max(0, int((cx - radius) * resolution))
    x1 = min(resolution - 1, int((cx + radius) * resolution) + 1)
    y0 = max(0, int((cy - radius) * resolution))
    y1 = min(resolution - 1, int((cy + radius) * resolution) + 1)
    if x0 > x1 or y0 > y1:
        return
    inv = 1.0 / max(radius * resolution, 1.0)
    for py in range(y0, y1 + 1):
        for px in range(x0, x1 + 1):
            dist = math.hypot((px + 0.5) / resolution - cx, (py + 0.5) / resolution - cy)
            alpha = _clamp(strength * max(0.0, 1.0 - dist * inv) ** 2)
            if alpha <= 0.001:
                continue
            offset = (py * resolution + px) * 4
            old_alpha = frame[offset + 3] / 255.0
            new_alpha = alpha + old_alpha * (1.0 - alpha)
            if new_alpha <= 0.0:
                continue
            for channel in range(3):
                old = frame[offset + channel] / 255.0
                src = color[channel] / 255.0
                mixed = (src * alpha + old * old_alpha * (1.0 - alpha)) / new_alpha
                frame[offset + channel] = round(_clamp(mixed) * 255)
            frame[offset + 3] = round(new_alpha * 255)


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def encode_rgba_png(width: int, height: int, pixels: bytes | bytearray) -> bytes:
    if width <= 0 or height <= 0 or len(pixels) != width * height * 4:
        raise ValueError("invalid RGBA image dimensions or buffer length")
    stride = width * 4
    raw = b"".join(
        b"\x00" + bytes(pixels[row * stride : (row + 1) * stride]) for row in range(height)
    )
    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _png_chunk(b"IHDR", header)
        + _png_chunk(b"IDAT", zlib.compress(raw, 9))
        + _png_chunk(b"IEND", b"")
    )


def generate_flipbook(
    preset: str,
    output_dir: str | Path,
    frames: int = 16,
    resolution: int = 128,
    columns: int = 4,
    seed: int = 7,
    fps: float = 24.0,
    engine: str = "generic",
    tint: tuple[int, int, int] = (255, 255, 255),
    padding: int = 4,
) -> dict:
    if preset not in PRESETS:
        raise ValueError(f"unknown VFX preset {preset!r}; choose from {', '.join(sorted(PRESETS))}")
    if not 2 <= frames <= 64:
        raise ValueError("frames must be in 2..=64")
    if not 32 <= resolution <= 512:
        raise ValueError("resolution must be in 32..=512")
    if not 1 <= columns <= frames:
        raise ValueError("columns must be in 1..=frames")
    if not math.isfinite(fps) or fps <= 0 or fps > 120:
        raise ValueError("fps must be finite, > 0 and <= 120")
    if engine not in {"generic", "roblox", "unity", "unreal"}:
        raise ValueError("engine must be generic, roblox, unity or unreal")
    if len(tint) != 3 or any(
        not isinstance(channel, int) or channel < 0 or channel > 255 for channel in tint
    ):
        raise ValueError("tint must contain exactly three integer channels in 0..255")
    if not isinstance(padding, int) or padding < 0 or padding > 64:
        raise ValueError("padding must be an integer in 0..64")
    rows = math.ceil(frames / columns)
    if engine == "roblox":
        if fps > 30:
            raise ValueError(
                "Roblox ParticleEmitter flipbooks support a maximum framerate of 30 FPS"
            )
        if rows * columns != frames:
            raise ValueError(
                "Roblox flipbook grids must be fully populated (frames must equal columns * rows)"
            )
    width, height = columns * resolution, rows * resolution
    if width * height > 32_000_000:
        raise ValueError("sprite sheet exceeds the 32-megapixel safety budget")
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    particle_color = tuple(
        round(channel * tint[index] / 255)
        for index, channel in enumerate(PRESETS[preset]["colors"][-1])
    )
    particles = [
        (
            rng.uniform(0.14, 0.86),
            rng.uniform(0.18, 0.82),
            rng.uniform(-0.18, 0.18),
            rng.uniform(-0.32, 0.18),
            rng.uniform(0.018, 0.045),
            rng.uniform(0.45, 1.0),
        )
        for _ in range(24)
    ]
    sheet = bytearray(width * height * 4)

    for frame_index in range(frames):
        t = frame_index / max(frames - 1, 1)
        frame = bytearray(resolution * resolution * 4)
        for py in range(resolution):
            y = (py + 0.5) / resolution
            for px in range(resolution):
                intensity = _field(preset, (px + 0.5) / resolution, y, t)
                if intensity <= 0.004:
                    continue
                alpha = _clamp(intensity * (0.76 if preset == "smoke" else 0.94))
                base_color = _palette(intensity, PRESETS[preset]["colors"])
                color = tuple(
                    round(channel * tint[index] / 255) for index, channel in enumerate(base_color)
                )
                offset = (py * resolution + px) * 4
                frame[offset : offset + 4] = bytes((*color, round(alpha * 255)))

        if preset in {"explosion", "impact", "spark", "magic", "portal", "lightning", "fire"}:
            for px, py, vx, vy, size, life in particles:
                age = (t + (px * 0.37 + py * 0.19)) % 1.0
                fade = _clamp((life - age) / max(life, 0.01)) * (0.65 if preset == "fire" else 0.92)
                if preset in {"magic", "portal"}:
                    angle = math.atan2(py - 0.5, px - 0.5) + t * math.tau
                    orbit = 0.24 + 0.035 * math.sin(t * math.tau * 2 + px * 11)
                    cx, cy = 0.5 + math.cos(angle) * orbit, 0.5 + math.sin(angle) * orbit
                else:
                    cx, cy = px + vx * t * 1.6, py + vy * t * 1.6
                _blend_particle(frame, resolution, cx, cy, size, fade, particle_color)

        cell_x, cell_y = (frame_index % columns) * resolution, (frame_index // columns) * resolution
        for row in range(resolution):
            src = row * resolution * 4
            dst = ((cell_y + row) * width + cell_x) * 4
            sheet[dst : dst + resolution * 4] = frame[src : src + resolution * 4]

    png_path = out_dir / f"{preset}_flipbook.png"
    png_path.write_bytes(encode_rgba_png(width, height, sheet))
    # Final-media integrity gate: a rejected atlas is removed, never shipped.
    validate_final_media(png_path, "sculta-vfx flipbook atlas", minimum_bytes=1)
    # Only presets whose procedural field is phase-periodic are marked loopable.
    loop = preset in {"energy", "magic", "portal"}
    manifest = {
        "schemaVersion": 1,
        "name": f"sculta_{preset}",
        "studio": "sculta-vfx",
        "preset": preset,
        "description": PRESETS[preset]["description"],
        "engineTarget": engine,
        "asset": png_path.name,
        "texture": {"format": "PNG", "colorSpace": "sRGB", "channels": "RGBA", "alpha": "straight"},
        "flipbook": {
            "frames": frames,
            "columns": columns,
            "rows": rows,
            "frameWidth": resolution,
            "frameHeight": resolution,
            "contentWidth": resolution,
            "contentHeight": resolution,
            "fps": fps,
            "loop": loop,
            "paddingPixels": padding,
        },
        "rendering": {
            "blendMode": PRESETS[preset]["blend"],
            "orientToCamera": True,
            "softParticlesRecommended": preset in {"smoke", "fire"},
        },
        "emitterDefaults": {
            "lifetimeSeconds": [0.45, 1.1],
            "speed": [1.0, 4.0],
            "size": [0.35, 1.0],
            "rate": 18 if preset in {"fire", "smoke"} else 0,
            "burstCount": 18 if preset not in {"fire", "smoke"} else 0,
        },
        "seed": seed,
        "tint": list(tint),
        "notes": [
            "Procedural flipbook starter; tune scale, lifetime, lighting and spawn rate in the target engine.",
            "The generator creates texture and manifest data, not a native engine project or live simulation.",
        ],
    }
    json_path = out_dir / "effect.json"
    json_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    if engine == "roblox":
        layout = f"Grid{columns}x{rows}" if columns == rows and columns in {2, 4, 8} else "Custom"
        mode = "Loop" if loop else "OneShot"
        lua = (
            "-- Generated by Sculta VFX Studio. Upload the PNG and replace the asset id.\n"
            "-- Apply these fields to a ParticleEmitter; FlipbookFramerate is a NumberRange.\n"
            "return {\n"
            f'    Name = "{manifest["name"]}",\n'
            '    Texture = "rbxassetid://REPLACE_WITH_UPLOADED_ASSET_ID",\n'
            f"    FlipbookLayout = Enum.ParticleFlipbookLayout.{layout},\n"
            f"    FlipbookMode = Enum.ParticleFlipbookMode.{mode},\n"
            f"    FlipbookFramerate = NumberRange.new({fps:g}, {fps:g}),\n"
            + (
                f"    FlipbookSizeX = {columns}, FlipbookSizeY = {rows},\n"
                if layout == "Custom"
                else ""
            )
            + f"    Frames = {frames}, Columns = {columns}, Rows = {rows}, FPS = {fps:g},\n"
            + f'    Loop = {str(loop).lower()}, BlendMode = "{manifest["rendering"]["blendMode"]}",\n'
            + f'    LifetimeMin = {manifest["emitterDefaults"]["lifetimeSeconds"][0]},\n'
            + f'    LifetimeMax = {manifest["emitterDefaults"]["lifetimeSeconds"][1]},\n'
            + f'    SpeedMin = {manifest["emitterDefaults"]["speed"][0]},\n'
            + f'    SpeedMax = {manifest["emitterDefaults"]["speed"][1]},\n'
            + f'    BurstCount = {manifest["emitterDefaults"]["burstCount"]},\n'
            + "}\n"
        )
        (out_dir / "EffectConfig.lua").write_text(lua, encoding="utf-8")
    # Quality report consumed by the effects pipeline inspector; preview is a
    # ready-to-inspect render of the same flipbook sheet.
    quality = {
        "schema": "sculta.vfx-quality/1",
        "preset": preset,
        "summary": {
            "preset": preset,
            "frames": frames,
            "columns": columns,
            "resolution": resolution,
            "fps": fps,
            "loop": loop,
            "blendMode": PRESETS[preset]["blend"],
            "engine": engine,
            "seed": seed,
            "paddingPixels": padding,
        },
        "width": width,
        "height": height,
    }
    quality_path = out_dir / "quality.json"
    quality_path.write_text(json.dumps(quality, indent=2) + "\n", encoding="utf-8")
    # The preview is the flipbook sheet itself, ready to inspect.
    return {
        "png": str(png_path),
        "manifest": str(json_path),
        "quality": str(quality_path),
        "preview": str(png_path),
        "width": width,
        "height": height,
        "frames": frames,
        "engine": engine,
    }


def main(argv: Iterable[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Sculta VFX Studio: generate transparent animated sprite sheets."
    )
    sub = parser.add_subparsers(dest="command", required=True)
    gen = sub.add_parser("generate", help="generate a procedural VFX flipbook")
    gen.add_argument("--preset", choices=sorted(PRESETS), default="explosion")
    gen.add_argument("--output-dir", default="output/vfx")
    gen.add_argument("--frames", type=int, default=16)
    gen.add_argument("--resolution", type=int, default=128)
    gen.add_argument("--columns", type=int, default=4)
    gen.add_argument("--fps", type=float, default=24.0)
    gen.add_argument("--seed", type=int, default=7)
    gen.add_argument(
        "--engine", choices=("generic", "roblox", "unity", "unreal"), default="generic"
    )
    gen.add_argument("--tint", default="255,255,255", help="RGB tint as R,G,B integers in 0..255")
    args = parser.parse_args(argv)
    try:
        tint = tuple(int(part.strip()) for part in args.tint.split(","))
        print(
            json.dumps(
                generate_flipbook(
                    args.preset,
                    args.output_dir,
                    args.frames,
                    args.resolution,
                    args.columns,
                    args.seed,
                    args.fps,
                    args.engine,
                    tint,
                ),
                indent=2,
            )
        )
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""Shared final-media delivery policy for Sculta studios.

Final generated media is a deliverable, not a preview. Source projects,
manifests, scripts and previews are not media deliverables and are
intentionally excluded.

No minimum file size is enforced by default. Use
SCULTA_EFFECTS_MIN_MEDIA_BYTES to opt into a floor if your pipeline
requires it. Roblox Studio uploads are limited to 20 MB per asset and
7 minutes (420 seconds) of audio duration; check_roblox_compatibility()
validates against those limits.
"""

from __future__ import annotations

import os
from pathlib import Path

# No floor by default. Opt in with SCULTA_EFFECTS_MIN_MEDIA_BYTES if needed.
MIN_FINAL_MEDIA_BYTES = int(os.environ.get("SCULTA_EFFECTS_MIN_MEDIA_BYTES", "0"))
IS_DEV_MODE = os.environ.get("SCULTA_STUDIOS_DEV_MODE", "0") == "1"

# Roblox Studio upload limits (https://create.roblox.com/docs)
ROBLOX_MAX_AUDIO_BYTES = 20_000_000  # 20 MB per audio asset
ROBLOX_MAX_AUDIO_SECONDS = 420.0  # 7 minutes = 420 seconds
ROBLOX_MAX_IMAGE_BYTES = 20_000_000  # 20 MB per image/decal

FINAL_MEDIA_EXTENSIONS = {
    ".png",
    ".apng",
    ".tga",
    ".bmp",
    ".gif",
    ".jpg",
    ".jpeg",
    ".webp",
    ".tif",
    ".tiff",
    ".exr",
    ".mp4",
    ".mov",
    ".webm",
    ".avi",
    ".mkv",
    ".wav",
    ".wave",
    ".ogg",
    ".flac",
    ".mp3",
    ".aif",
    ".aiff",
    ".m4a",
    ".blend",
    ".fbx",
    ".obj",
    ".glb",
    ".gltf",
    ".abc",
    ".usd",
    ".usda",
    ".usdc",
    ".vdb",
    ".stl",
    ".step",
    ".stp",
    ".3mf",
    ".rbxm",
    ".rbxl",
    ".svg",
    ".sculta",
}


def is_preview_or_metadata(path: str | Path) -> bool:
    name = Path(path).name.lower()
    return (
        name in {"preview.png", "preview_4view.png", "preview.html"}
        or name.startswith("preview_")
        or name.endswith("_preview.png")
        or Path(path).suffix.lower() in {".json", ".html", ".lua", ".cs", ".tscn"}
    )


def is_final_media(path: str | Path) -> bool:
    candidate = Path(path)
    return candidate.suffix.lower() in FINAL_MEDIA_EXTENSIONS and not is_preview_or_metadata(
        candidate
    )


def minimum_duration_seconds(
    sample_rate: int, channels: int = 1, bytes_per_sample: int = 2
) -> float:
    """Minimum uncompressed PCM duration needed to meet the per-file byte floor.

    Returns 0 when no floor is configured (the default).
    """
    if sample_rate <= 0 or channels <= 0 or bytes_per_sample <= 0:
        raise ValueError("sample_rate, channels and bytes_per_sample must be positive")
    minimum = 1 if IS_DEV_MODE else MIN_FINAL_MEDIA_BYTES
    if minimum <= 0:
        return 0.0
    return minimum / (sample_rate * channels * bytes_per_sample)


def validate_final_media(
    path: str | Path, role: str = "generated media", minimum_bytes: int | None = None
) -> dict[str, int | str]:
    candidate = Path(path)
    if not candidate.is_file():
        raise ValueError(f"{role} output does not exist: {candidate}")
    size = candidate.stat().st_size
    if IS_DEV_MODE and minimum_bytes is None:
        minimum_bytes = 1
    minimum = MIN_FINAL_MEDIA_BYTES if minimum_bytes is None else int(minimum_bytes)
    if size < minimum:
        missing = minimum - size
        raise ValueError(
            f"{role} is below the required minimum: {size:,} bytes; "
            f"minimum is {minimum:,} bytes; "
            f"needs {missing:,} more bytes of genuine media content. "
            "Sculta never pads files with dummy bytes or duplicated filler. "
            "Increase genuine visual detail/resolution or audio duration/quality and render again."
        )
    return {"bytes": size, "minimumBytes": minimum, "status": "pass"}


def check_roblox_compatibility(
    path: str | Path, role: str = "generated media"
) -> dict[str, bool | str | int | float]:
    """Check a generated file against Roblox Studio upload limits.

    Returns a dict with roblox_compatible, max_bytes, max_seconds,
    current_bytes, current_seconds (for audio), warnings and errors.
    Warnings do not block upload; errors indicate the file exceeds a hard limit.
    """
    candidate = Path(path)
    if not candidate.is_file():
        raise ValueError(f"{role} output does not exist: {candidate}")

    size = candidate.stat().st_size
    suffix = candidate.suffix.lower()
    warnings: list[str] = []
    errors: list[str] = []

    if suffix in {".wav", ".wave", ".ogg", ".mp3", ".flac", ".aif", ".aiff", ".m4a"}:
        # Audio: check both byte and duration limits
        import wave

        try:
            with wave.open(str(candidate), "rb") as wav:
                frames = wav.getnframes()
                rate = wav.getframerate()
                duration = frames / max(rate, 1)
        except (OSError, EOFError, wave.Error):
            duration = 0.0
        if size > ROBLOX_MAX_AUDIO_BYTES:
            errors.append(
                f"audio exceeds Roblox 20 MB upload limit ({size:,} bytes > {ROBLOX_MAX_AUDIO_BYTES:,} bytes)"
            )
        if duration > ROBLOX_MAX_AUDIO_SECONDS:
            errors.append(
                f"audio exceeds Roblox 7 minute limit ({duration:.1f}s > {ROBLOX_MAX_AUDIO_SECONDS:.0f}s)"
            )
        if duration > 0 and duration < 0.1:
            warnings.append(
                f"audio is very short ({duration:.3f}s); may be rejected by some importers"
            )
        return {
            "roblox_compatible": len(errors) == 0,
            "max_bytes": ROBLOX_MAX_AUDIO_BYTES,
            "max_seconds": ROBLOX_MAX_AUDIO_SECONDS,
            "current_bytes": size,
            "current_seconds": round(duration, 4),
            "warnings": warnings,
            "errors": errors,
        }

    if suffix in {".png", ".jpg", ".jpeg", ".webp", ".tga", ".bmp", ".gif"}:
        # Image/decal: check byte limit only
        if size > ROBLOX_MAX_IMAGE_BYTES:
            errors.append(
                f"image exceeds Roblox 20 MB upload limit ({size:,} bytes > {ROBLOX_MAX_IMAGE_BYTES:,} bytes)"
            )
        return {
            "roblox_compatible": len(errors) == 0,
            "max_bytes": ROBLOX_MAX_IMAGE_BYTES,
            "current_bytes": size,
            "warnings": warnings,
            "errors": errors,
        }

    # Generic file: check byte limit only
    if size > ROBLOX_MAX_AUDIO_BYTES:
        errors.append(
            f"file exceeds Roblox 20 MB upload limit ({size:,} bytes > {ROBLOX_MAX_AUDIO_BYTES:,} bytes)"
        )
    return {
        "roblox_compatible": len(errors) == 0,
        "max_bytes": ROBLOX_MAX_AUDIO_BYTES,
        "current_bytes": size,
        "warnings": warnings,
        "errors": errors,
    }

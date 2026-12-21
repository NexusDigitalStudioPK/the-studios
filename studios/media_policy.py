"""Shared final-media delivery policy for Sculta studios.

Final generated media is a deliverable, not a preview. The default floor is
50,000,000 bytes per file. Source projects, manifests, scripts and previews are
not media deliverables and are intentionally excluded.

Set SCULTA_STUDIOS_DEV_MODE=1 to bypass the floor for development and preview
workflows (short SFX, quick iterations). Dev mode is not for production delivery.
"""
from __future__ import annotations

import os
from pathlib import Path

MIN_FINAL_MEDIA_BYTES = int(os.environ.get("SCULTA_EFFECTS_MIN_MEDIA_BYTES", "50000000"))
IS_DEV_MODE = os.environ.get("SCULTA_STUDIOS_DEV_MODE", "0") == "1"
FINAL_MEDIA_EXTENSIONS = {
    ".png", ".apng", ".tga", ".bmp", ".gif", ".jpg", ".jpeg", ".webp",
    ".tif", ".tiff", ".exr", ".mp4", ".mov", ".webm", ".avi", ".mkv",
    ".wav", ".wave", ".ogg", ".flac", ".mp3", ".aif", ".aiff", ".m4a",
    ".blend", ".fbx", ".obj", ".glb", ".gltf", ".abc", ".usd", ".usda",
    ".usdc", ".vdb", ".stl", ".step", ".stp", ".3mf", ".rbxm", ".rbxl",
    ".svg", ".sculta",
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
    return candidate.suffix.lower() in FINAL_MEDIA_EXTENSIONS and not is_preview_or_metadata(candidate)


def minimum_duration_seconds(sample_rate: int, channels: int = 1, bytes_per_sample: int = 2) -> float:
    """Minimum uncompressed PCM duration needed to meet the per-file byte floor."""
    if sample_rate <= 0 or channels <= 0 or bytes_per_sample <= 0:
        raise ValueError("sample_rate, channels and bytes_per_sample must be positive")
    minimum = 1 if IS_DEV_MODE else MIN_FINAL_MEDIA_BYTES
    return minimum / (sample_rate * channels * bytes_per_sample)


def validate_final_media(path: str | Path, role: str = "generated media", minimum_bytes: int | None = None) -> dict[str, int | str]:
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
            f"minimum is {minimum:,} bytes (50 MB); "
            f"needs {missing:,} more bytes of genuine media content. "
            "Sculta never pads files with dummy bytes or duplicated filler. "
            "Increase genuine visual detail/resolution or audio duration/quality and render again."
        )
    return {"bytes": size, "minimumBytes": minimum, "status": "pass"}

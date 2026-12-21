"""Sculta VFX Studio package.

Generates deterministic transparent VFX flipbooks and engine-neutral
manifests. Standard-library only.
"""

from .vfx_studio import generate_flipbook, PRESETS, encode_rgba_png

__all__ = ["generate_flipbook", "PRESETS", "encode_rgba_png"]
__version__ = "1.0.0"

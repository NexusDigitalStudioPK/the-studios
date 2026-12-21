"""Sculta 3D Studio package.

Provides geometry generation, GLB export, structural GLB inspection and
Roblox import handoff. Uses the Sculta CLI when available and falls back to
a built-in standalone geometry backend otherwise.
"""

from .three_d_studio import generate_model, MAX_SOURCE_CHARS

__all__ = ["generate_model", "MAX_SOURCE_CHARS"]
__version__ = "1.0.0"

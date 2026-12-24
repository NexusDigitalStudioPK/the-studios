"""Sculta SFX Studio package.

Creates deterministic procedural game sound effects as PCM WAV files.
Standard-library only.
"""

from .sfx_studio import DEFAULTS, PRESETS, generate_sound, synthesize

__all__ = ["generate_sound", "synthesize", "PRESETS", "DEFAULTS"]
__version__ = "1.0.0"

import io
import math
import os
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios import media_policy


class MediaPolicyTests(unittest.TestCase):
    def test_default_floor_is_zero(self):
        """No minimum floor by default - short assets work without dev mode."""
        self.assertEqual(media_policy.MIN_FINAL_MEDIA_BYTES, 0)
        self.assertFalse(media_policy.IS_DEV_MODE)

    def test_is_final_media_excludes_previews_and_metadata(self):
        self.assertTrue(media_policy.is_final_media("output/flipbook.png"))
        self.assertTrue(media_policy.is_final_media("output/sound.wav"))
        self.assertFalse(media_policy.is_final_media("output/preview.png"))
        self.assertFalse(media_policy.is_final_media("output/preview_4view.png"))
        self.assertFalse(media_policy.is_final_media("output/effect.json"))
        self.assertFalse(media_policy.is_final_media("output/EffectConfig.lua"))
        self.assertTrue(media_policy.is_final_media("output/model.sculta"))

    def test_minimum_duration_seconds_returns_zero_without_floor(self):
        self.assertEqual(media_policy.minimum_duration_seconds(44100), 0.0)
        self.assertEqual(media_policy.minimum_duration_seconds(22050), 0.0)

    def test_minimum_duration_seconds_scales_with_floor(self):
        with patch.object(media_policy, "MIN_FINAL_MEDIA_BYTES", 50_000_000):
            d44100 = media_policy.minimum_duration_seconds(44100)
            d48000 = media_policy.minimum_duration_seconds(48000)
            self.assertGreater(d44100, d48000)
            self.assertAlmostEqual(d44100, 50_000_000 / (44100 * 1 * 2))

    def test_dev_mode_reduces_minimum_duration(self):
        with patch.object(media_policy, "IS_DEV_MODE", True):
            d = media_policy.minimum_duration_seconds(44100)
            self.assertLess(d, 1.0)

    def test_validate_final_media_rejects_undersized_with_floor(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "small.wav"
            path.write_bytes(b"x" * 100)
            with patch.object(media_policy, "MIN_FINAL_MEDIA_BYTES", 1000):
                with self.assertRaises(ValueError):
                    media_policy.validate_final_media(path, "test audio")

    def test_validate_final_media_passes_adequate_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ok.wav"
            path.write_bytes(b"x" * 100)
            result = media_policy.validate_final_media(path, "test audio",
                                                       minimum_bytes=1)
            self.assertEqual(result["status"], "pass")

    def test_dev_mode_passes_undersized_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "small.wav"
            path.write_bytes(b"x" * 100)
            with patch.object(media_policy, "IS_DEV_MODE", True):
                result = media_policy.validate_final_media(path, "test audio",
                                                           minimum_bytes=1)
            self.assertEqual(result["status"], "pass")

    def _make_wav(self, path, duration_seconds, sample_rate=44100):
        """Create a WAV file of the given duration."""
        frames = int(duration_seconds * sample_rate)
        with path.open("wb") as f:
            f.write(b"RIFF")
            f.write(struct.pack("<I", 36 + frames * 2))  # file size
            f.write(b"WAVE")
            f.write(b"fmt ")
            f.write(struct.pack("<I", 16))  # fmt chunk size
            f.write(struct.pack("<HH", 1, 1))  # format, channels
            f.write(struct.pack("<I", sample_rate))  # sample rate
            f.write(struct.pack("<I", sample_rate * 2))  # byte rate
            f.write(struct.pack("<HH", 2, 16))  # block align, bits
            f.write(b"data")
            f.write(struct.pack("<I", frames * 2))  # data size
            f.write(b"\x00" * (frames * 2))

    def test_roblox_compatible_short_audio(self):
        """Short audio under 20 MB and 7 min is Roblox compatible."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "coin.wav"
            self._make_wav(path, 0.5)
            result = media_policy.check_roblox_compatibility(path, "coin sound")
            self.assertTrue(result["roblox_compatible"])
            self.assertEqual(len(result["errors"]), 0)
            self.assertGreater(result["current_bytes"], 0)
            self.assertAlmostEqual(result["current_seconds"], 0.5)

    def test_roblox_incompatible_audio_too_large(self):
        """Audio over 20 MB is not Roblox compatible."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "big.wav"
            # Create a file > 20 MB directly (skip WAV header for size test)
            path.write_bytes(b"x" * 20_000_001)
            result = media_policy.check_roblox_compatibility(path, "big audio")
            self.assertFalse(result["roblox_compatible"])
            self.assertGreater(len(result["errors"]), 0)
            self.assertIn("20 MB", result["errors"][0])

    def test_roblox_incompatible_audio_too_long(self):
        """Audio over 7 minutes is not Roblox compatible."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "long.wav"
            # Use 8000 Hz so file stays under 20 MB but duration exceeds 7 min
            frames = int(500.0 * 8000)
            with path.open("wb") as f:
                f.write(b"RIFF")
                f.write(struct.pack("<I", 36 + frames * 2))
                f.write(b"WAVE")
                f.write(b"fmt ")
                f.write(struct.pack("<I", 16))
                f.write(struct.pack("<HH", 1, 1))
                f.write(struct.pack("<I", 8000))
                f.write(struct.pack("<I", 8000 * 2))
                f.write(struct.pack("<HH", 2, 16))
                f.write(b"data")
                f.write(struct.pack("<I", frames * 2))
                f.write(b"\x00" * (frames * 2))
            result = media_policy.check_roblox_compatibility(path, "long audio")
            self.assertFalse(result["roblox_compatible"])
            self.assertGreater(len(result["errors"]), 0)
            self.assertIn("7 minute", result["errors"][0])

    def test_roblox_compatible_image(self):
        """Image under 20 MB is Roblox compatible."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "flipbook.png"
            path.write_bytes(b"x" * 1000)
            result = media_policy.check_roblox_compatibility(path, "flipbook")
            self.assertTrue(result["roblox_compatible"])
            self.assertEqual(len(result["errors"]), 0)

    def test_roblox_incompatible_image_too_large(self):
        """Image over 20 MB is not Roblox compatible."""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "big.png"
            path.write_bytes(b"x" * 20_000_001)
            result = media_policy.check_roblox_compatibility(path, "big image")
            self.assertFalse(result["roblox_compatible"])
            self.assertGreater(len(result["errors"]), 0)


if __name__ == "__main__":
    unittest.main()

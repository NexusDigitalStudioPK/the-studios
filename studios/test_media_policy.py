import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios import media_policy


class MediaPolicyTests(unittest.TestCase):
    def test_default_floor_is_50mb(self):
        self.assertEqual(media_policy.MIN_FINAL_MEDIA_BYTES, 50_000_000)
        self.assertFalse(media_policy.IS_DEV_MODE)

    def test_is_final_media_excludes_previews_and_metadata(self):
        self.assertTrue(media_policy.is_final_media("output/flipbook.png"))
        self.assertTrue(media_policy.is_final_media("output/sound.wav"))
        self.assertFalse(media_policy.is_final_media("output/preview.png"))
        self.assertFalse(media_policy.is_final_media("output/preview_4view.png"))
        self.assertFalse(media_policy.is_final_media("output/effect.json"))
        self.assertFalse(media_policy.is_final_media("output/EffectConfig.lua"))
        # .sculta source scripts ARE treated as final media by the policy
        self.assertTrue(media_policy.is_final_media("output/model.sculta"))

    def test_minimum_duration_seconds_scales_with_sample_rate(self):
        d44100 = media_policy.minimum_duration_seconds(44100)
        d48000 = media_policy.minimum_duration_seconds(48000)
        self.assertGreater(d44100, d48000)
        self.assertAlmostEqual(d44100, 50_000_000 / (44100 * 1 * 2))

    def test_dev_mode_reduces_minimum_duration(self):
        with patch.object(media_policy, "IS_DEV_MODE", True):
            d = media_policy.minimum_duration_seconds(44100)
            self.assertLess(d, 1.0)

    def test_validate_final_media_rejects_undersized(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "small.wav"
            path.write_bytes(b"x" * 100)
            with self.assertRaises(ValueError):
                media_policy.validate_final_media(path, "test audio")

    def test_validate_final_media_passes_adequate_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "ok.wav"
            path.write_bytes(b"x" * (50_000_001))
            result = media_policy.validate_final_media(path, "test audio")
            self.assertEqual(result["status"], "pass")

    def test_dev_mode_passes_undersized_file(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "small.wav"
            path.write_bytes(b"x" * 100)
            with patch.object(media_policy, "IS_DEV_MODE", True):
                result = media_policy.validate_final_media(path, "test audio",
                                                          minimum_bytes=1)
            self.assertEqual(result["status"], "pass")


if __name__ == "__main__":
    unittest.main()

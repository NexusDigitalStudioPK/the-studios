import json
import tempfile
import unittest
import wave
from pathlib import Path

from studios.sfx.sfx_studio import generate_sound, synthesize


class SfxStudioTests(unittest.TestCase):
    def test_short_preset_export_works_without_media_floor(self):
        """Short SFX presets generate successfully without the 50 MB floor."""
        with tempfile.TemporaryDirectory() as temp:
            result = generate_sound("impact", temp, duration=0.12,
                                    sample_rate=12000, seed=4)
            self.assertTrue(Path(result["wav"]).is_file())
            self.assertTrue(Path(result["metadata"]).is_file())
            with wave.open(result["wav"], "rb") as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertGreater(wav.getnframes(), 0)

    def test_output_is_deterministic_for_same_seed(self):
        first, meta1 = synthesize("laser", 0.1, sample_rate=8000, seed=21)
        second, meta2 = synthesize("laser", 0.1, sample_rate=8000, seed=21)
        self.assertEqual(first, second)
        self.assertEqual(meta1["frames"], meta2["frames"])
        pitched, pitched_meta = synthesize("laser", 0.1, sample_rate=8000, seed=21, pitch=0.7)
        self.assertEqual(pitched_meta["pitch"], 0.7)
        self.assertNotEqual(first, pitched)

    def test_volume_control_is_not_normalized_away(self):
        quiet, _ = synthesize("laser", 0.1, sample_rate=8000, seed=5, volume=0.2)
        loud, _ = synthesize("laser", 0.1, sample_rate=8000, seed=5, volume=0.8)
        peak = lambda data: max(abs(int.from_bytes(data[i:i + 2], "little", signed=True))
                               for i in range(0, len(data), 2))
        self.assertGreater(peak(loud), peak(quiet) * 2)

    def test_invalid_pitch_is_rejected(self):
        with self.assertRaises(ValueError):
            synthesize("impact", 0.1, sample_rate=8000, pitch=8.0)

    def test_invalid_audio_duration_is_rejected(self):
        with self.assertRaises(ValueError):
            synthesize("explosion", 0.01)

    def test_dev_mode_bypasses_final_media_floor(self):
        import os
        from unittest.mock import patch
        from studios import media_policy
        # Patch IS_DEV_MODE directly so minimum_duration_seconds and
        # validate_final_media observe dev mode without touching env vars.
        with patch.object(media_policy, "IS_DEV_MODE", True):
            self.assertTrue(media_policy.IS_DEV_MODE)
            # Dev mode minimum duration is 1 byte / rate, not 50MB floor
            duration = media_policy.minimum_duration_seconds(44100)
            self.assertLess(duration, 1.0, "dev mode should reduce minimum duration drastically")
            # Undersized file should pass in dev mode
            result = media_policy.validate_final_media(__file__, "test", minimum_bytes=1)
            self.assertEqual(result["status"], "pass")

    def test_all_sfx_presets_generate_valid_wav(self):
        import os
        from unittest.mock import patch
        from studios import media_policy
        from studios.sfx.sfx_studio import PRESETS, DEFAULTS
        for preset in PRESETS:
            self.assertIn(preset, DEFAULTS, f"{preset} missing duration default")
            with tempfile.TemporaryDirectory() as temp:
                with patch.object(media_policy, "IS_DEV_MODE", True):
                    result = generate_sound(preset, temp, duration=0.5, sample_rate=22050,
                                            seed=7, engine="generic")
                self.assertTrue(Path(result["wav"]).is_file(), f"{preset} missing WAV")
                self.assertTrue(Path(result["metadata"]).is_file(), f"{preset} missing metadata")
                self.assertTrue(Path(result["layers"][0]).is_file(), f"{preset} missing layer WAV")
                with wave.open(result["wav"], "rb") as wav:
                    self.assertEqual(wav.getnchannels(), 1)
                    self.assertEqual(wav.getsampwidth(), 2)
                    self.assertGreater(wav.getnframes(), 0)
                metadata = json.loads(Path(result["metadata"]).read_text(encoding="utf-8"))
                self.assertEqual(metadata["preset"], preset)
                self.assertEqual(metadata["engine"], "generic")
                self.assertIn("quality", metadata)
                self.assertEqual(metadata["quality"]["status"], "review_required")


if __name__ == "__main__":
    unittest.main()

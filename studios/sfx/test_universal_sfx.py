import json
import os
import tempfile
import unittest
import wave
from pathlib import Path

from studios.sfx.universal_sfx import DEFAULT_RECIPE, export_recipe, inspect_recipe, inspect_wav, synthesize_recipe, validate_recipe


class UniversalSfxTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = os.environ.get("SCULTA_STUDIOS_OUTPUT")
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name

    def tearDown(self):
        if self.old is None:
            os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)
        else:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = self.old
        self.temp.cleanup()

    def test_recipe_synthesizes_and_exports_pcm_wav(self):
        result = export_recipe(DEFAULT_RECIPE, "sfx/test", ["wav", "json"])
        with wave.open(os.path.join(self.temp.name, "sfx/test/sound.wav"), "rb") as wav:
            self.assertEqual(wav.getnchannels(), 1)
            self.assertEqual(wav.getsampwidth(), 2)
            self.assertEqual(wav.getframerate(), 44100)
        self.assertIn("manifest", result["paths"])
        metrics = inspect_wav(result["paths"]["wavMaster"])
        self.assertGreater(metrics["frames"], 0)
        self.assertIn("clippingDetected", metrics)
        self.assertFalse(metrics["clippingDetected"])

    def test_deterministic_synthesis(self):
        a, ma = synthesize_recipe(DEFAULT_RECIPE)
        b, mb = synthesize_recipe(DEFAULT_RECIPE)
        self.assertEqual(a, b)
        self.assertEqual(ma["frames"], mb["frames"])

    def test_invalid_filter_is_rejected(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["layers"][0]["filter"] = {"type": "bandpass", "cutoff": 500}
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_sample_count_boundary_is_accepted_and_duration_is_bounded(self):
        max_recipe = json.loads(json.dumps(DEFAULT_RECIPE))
        max_recipe["duration"], max_recipe["sampleRate"] = 10, 48000
        normalized = validate_recipe(max_recipe)
        self.assertEqual(round(normalized["duration"] * normalized["sampleRate"]), 480000)
        max_recipe["duration"] = 10.01
        with self.assertRaises(ValueError):
            validate_recipe(max_recipe)

    def test_pitch_is_limited_by_sample_rate_nyquist(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["sampleRate"] = 8000
        bad["layers"][0]["frequency"]["start"] = 7000
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_low_sample_rate_uses_a_safe_default_filter_cutoff(self):
        low_rate = json.loads(json.dumps(DEFAULT_RECIPE))
        low_rate["sampleRate"] = 8000
        recipe = validate_recipe(low_rate)
        self.assertTrue(all(layer["filter"]["cutoff"] < 4000 for layer in recipe["layers"]))

    def test_inspection_returns_frequency_and_clipping_metrics(self):
        result = inspect_recipe(DEFAULT_RECIPE)
        self.assertTrue(result["valid"])
        self.assertIn("frequencySummary", result)
        self.assertIn("clippingDetected", result)
        self.assertIn("limiterEngaged", result)


if __name__ == "__main__":
    unittest.main()

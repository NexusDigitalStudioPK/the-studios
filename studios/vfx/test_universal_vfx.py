import json
import os
import tempfile
import unittest
from pathlib import Path

from studios.vfx.universal_vfx import (
    DEFAULT_RECIPE,
    export_recipe,
    inspect_png,
    inspect_recipe,
    validate_recipe,
)


class UniversalVfxTests(unittest.TestCase):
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

    def test_recipe_validation_and_preview_exports(self):
        result = export_recipe(DEFAULT_RECIPE, "vfx/test")
        self.assertIn("flipbook", result["paths"])
        self.assertIn("preview4View", result["paths"])
        self.assertIn("manifest", result["paths"])
        self.assertTrue(Path(self.temp.name, result["paths"]["flipbook"]).is_file())
        preview = inspect_png(result["paths"]["preview4View"])
        self.assertEqual((preview["width"], preview["height"]), (192, 192))
        self.assertTrue(preview["hasAlpha"])
        self.assertEqual(
            json.loads(Path(self.temp.name, result["paths"]["manifest"]).read_text())["schema"],
            "sculta.vfx/1",
        )

    def test_curve_times_must_be_monotonic(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["appearance"]["sizeCurve"][1]["time"] = 0
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_emitter_count_is_bounded(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["emitter"]["burst"] = 1501
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_total_particle_budget_is_enforced(self):
        bad = json.loads(json.dumps(DEFAULT_RECIPE))
        bad["emitter"]["rate"] = 500
        bad["simulation"]["duration"] = 10
        with self.assertRaises(ValueError):
            validate_recipe(bad)

    def test_engine_adapters_are_optional_scaffolds(self):
        result = export_recipe(DEFAULT_RECIPE, "vfx/roblox", ["json"], "roblox")
        adapter = Path(self.temp.name, result["paths"]["adapter"]).read_text()
        self.assertIn("ParticleEmitter", adapter)
        self.assertIn("effect.json", adapter)

        unreal = export_recipe(DEFAULT_RECIPE, "vfx/unreal", ["json"], "unreal")
        config = json.loads(Path(self.temp.name, unreal["paths"]["adapter"]).read_text())
        self.assertEqual(config["type"], "unreal-niagara-sprite-config")
        self.assertIn("Niagara", config["module"])

    def test_inspection_reports_particle_and_frame_summary(self):
        result = inspect_recipe(DEFAULT_RECIPE)
        self.assertTrue(result["valid"])
        self.assertGreater(result["particlesSimulated"], 0)
        self.assertGreater(result["frameCount"], 1)


if __name__ == "__main__":
    unittest.main()

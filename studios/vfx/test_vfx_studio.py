import json
import tempfile
import unittest
from pathlib import Path

from studios.vfx.vfx_studio import generate_flipbook


class VfxStudioTests(unittest.TestCase):
    def test_generates_transparent_flipbook_and_manifest(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook(
                "explosion", temp, frames=4, resolution=32, columns=2, seed=9, tint=(255, 160, 80)
            )
            png = Path(result["png"]).read_bytes()
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n")
            self.assertEqual((result["width"], result["height"]), (64, 64))
            self.assertEqual(manifest["flipbook"]["frames"], 4)
            self.assertEqual(manifest["flipbook"]["rows"], 2)
            self.assertEqual(manifest["texture"]["channels"], "RGBA")
            self.assertEqual(manifest["tint"], [255, 160, 80])
            self.assertFalse(manifest["flipbook"]["loop"])
            self.assertGreater(len(png), 100)

    def test_roblox_engine_writes_config_scaffold(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook(
                "fire", temp, frames=4, resolution=32, columns=2, engine="roblox"
            )
            config = Path(temp, "EffectConfig.lua")
            self.assertTrue(config.exists())
            self.assertIn("REPLACE_WITH_UPLOADED_ASSET_ID", config.read_text(encoding="utf-8"))
            self.assertEqual(result["engine"], "roblox")

    def test_roblox_config_maps_native_flipbook_properties(self):
        with tempfile.TemporaryDirectory() as temp:
            generate_flipbook(
                "fire", temp, frames=16, resolution=32, columns=4, fps=24, engine="roblox"
            )
            config = Path(temp, "EffectConfig.lua").read_text(encoding="utf-8")
            self.assertIn("Enum.ParticleFlipbookLayout.Grid4x4", config)
            self.assertIn("Enum.ParticleFlipbookMode.OneShot", config)
            self.assertIn("NumberRange.new(24, 24)", config)
            self.assertNotIn("FlipbookSizeX", config)

    def test_roblox_custom_flipbook_grid_exports_dimensions(self):
        with tempfile.TemporaryDirectory() as temp:
            generate_flipbook("energy", temp, frames=10, resolution=32, columns=5, engine="roblox")
            config = Path(temp, "EffectConfig.lua").read_text(encoding="utf-8")
            self.assertIn("Enum.ParticleFlipbookLayout.Custom", config)
            self.assertIn("FlipbookSizeX = 5, FlipbookSizeY = 2", config)

    def test_roblox_rejects_flipbook_framerates_above_engine_limit(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "maximum framerate of 30 FPS"):
                generate_flipbook(
                    "fire", temp, frames=16, resolution=32, columns=4, fps=31, engine="roblox"
                )

    def test_roblox_rejects_partially_filled_flipbook_grids(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(ValueError, "fully populated"):
                generate_flipbook(
                    "fire", temp, frames=10, resolution=32, columns=4, engine="roblox"
                )

    def test_only_periodic_effects_are_marked_loopable(self):
        with tempfile.TemporaryDirectory() as temp:
            result = generate_flipbook("energy", temp, frames=4, resolution=32, columns=2)
            manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            self.assertTrue(manifest["flipbook"]["loop"])

    def test_invalid_tint_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_flipbook("magic", temp, tint=(300, 0, 0))

    def test_invalid_resolution_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_flipbook("magic", temp, resolution=12)

    def test_all_vfx_presets_generate_valid_flipbooks(self):
        from studios.vfx.vfx_studio import PRESETS

        for preset in PRESETS:
            with tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(preset, temp, frames=4, resolution=32, columns=2, seed=7)
                self.assertTrue(Path(result["png"]).is_file(), f"{preset} missing PNG")
                self.assertTrue(Path(result["manifest"]).is_file(), f"{preset} missing manifest")
                self.assertTrue(
                    Path(result["quality"]).is_file(), f"{preset} missing quality report"
                )
                png = Path(result["png"]).read_bytes()
                self.assertEqual(png[:8], b"\x89PNG\r\n\x1a\n", f"{preset} not a valid PNG")
                self.assertGreater(len(png), 100, f"{preset} PNG too small")

    def test_all_vfx_presets_support_roblox_engine(self):
        from studios.vfx.vfx_studio import PRESETS

        for preset in PRESETS:
            with tempfile.TemporaryDirectory() as temp:
                result = generate_flipbook(
                    preset, temp, frames=4, resolution=32, columns=2, engine="roblox", seed=7
                )
                self.assertEqual(result["engine"], "roblox", f"{preset} roblox engine mismatch")
                self.assertTrue(Path(result["png"]).is_file(), f"{preset} roblox PNG missing")


if __name__ == "__main__":
    unittest.main()

import unittest

from studios.vfx.roblox_ui_particles import build_luau_config


class RobloxUiParticleTests(unittest.TestCase):
    def test_native_square_layouts(self):
        for frames, cols, rows, layout in (
            (4, 2, 2, "Grid2x2"),
            (16, 4, 4, "Grid4x4"),
            (64, 8, 8, "Grid8x8"),
        ):
            with self.subTest(layout=layout):
                self.assertIn(
                    f"Enum.ParticleFlipbookLayout.{layout}",
                    build_luau_config(frames=frames, columns=cols, rows=rows),
                )

    def test_custom_grid_and_one_shot(self):
        out = build_luau_config(frames=6, columns=3, rows=2)
        self.assertIn("Enum.ParticleFlipbookLayout.Custom", out)
        self.assertIn("FlipbookSizeX = 3", out)
        self.assertIn("FlipbookSizeY = 2", out)
        self.assertIn("Enum.ParticleFlipbookMode.OneShot", out)

    def test_loop_mode_and_asset_uri(self):
        out = build_luau_config(frames=4, columns=2, rows=2, loop=True, asset_id="123456")
        self.assertIn("Enum.ParticleFlipbookMode.Loop", out)
        self.assertIn("rbxassetid://123456", out)
        self.assertIn('parent:IsA("GuiObject")', out)

    def test_rejects_partial_grid(self):
        with self.assertRaisesRegex(ValueError, "exactly fill"):
            build_luau_config(frames=5, columns=2, rows=3)

    def test_rejects_framerate_above_limit(self):
        with self.assertRaisesRegex(ValueError, "30"):
            build_luau_config(frames=4, columns=2, rows=2, fps=30.01)

    def test_rejects_non_finite_framerate(self):
        with self.assertRaises(ValueError):
            build_luau_config(frames=4, columns=2, rows=2, fps=float("nan"))

    def test_rejects_luau_string_injection(self):
        with self.assertRaisesRegex(ValueError, "asset_id"):
            build_luau_config(frames=4, columns=2, rows=2, asset_id='123"\nprint(1)')


if __name__ == "__main__":
    unittest.main()

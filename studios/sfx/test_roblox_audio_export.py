import unittest

from studios.sfx.roblox_audio_export import build_luau_config


class RobloxAudioExportTests(unittest.TestCase):
    def test_2d_routes_audio_player_to_device_output(self):
        result = build_luau_config(asset_id="123456", mode="2d")
        self.assertIn('Instance.new("AudioPlayer")', result)
        self.assertIn('Instance.new("AudioDeviceOutput")', result)
        self.assertIn("wire.SourceInstance = player", result)
        self.assertIn("wire.TargetInstance = output", result)

    def test_3d_routes_audio_player_to_emitter(self):
        result = build_luau_config(asset_id="rbxassetid://98765", mode="3d")
        self.assertIn('Instance.new("AudioEmitter")', result)
        self.assertIn('parent:IsA("BasePart")', result)
        self.assertIn("wire.TargetInstance = emitter", result)

    def test_options_are_applied(self):
        result = build_luau_config(asset_id="123", volume=0.35, looped=True, name="Footstep")
        self.assertIn("player.Volume = 0.35", result)
        self.assertIn("player.Looping = true", result)
        self.assertIn("local function Footstep(parent)", result)

    def test_rejects_invalid_asset_ids(self):
        for value in ("", "abc", '123"\nprint(1)', "rbxassetid://"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                build_luau_config(asset_id=value)

    def test_rejects_invalid_mode_volume_and_identifier(self):
        for kwargs in (
            {"mode": "spatial"},
            {"volume": -0.1},
            {"volume": 1.1},
            {"volume": float("nan")},
            {"name": "not-valid"},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                build_luau_config(asset_id="123", **kwargs)


if __name__ == "__main__":
    unittest.main()

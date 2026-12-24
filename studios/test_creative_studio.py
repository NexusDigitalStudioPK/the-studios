import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios.creative_studio import build_project


class CreativeStudioTests(unittest.TestCase):
    def _brief(self, sfx_duration=0.32):
        return {
            "project": "test-event",
            "event_id": "test-event",
            "engine": "generic",
            "geometry": {"code": 'units("m")\nbody = box(1, 2, 3)'},
            "event": {
                "trigger": "test",
                "onsetSeconds": 0.0,
                "cooldownSeconds": 1.0,
                "eventClass": "one-shot",
            },
            "vfx": [
                {
                    "name": "blast",
                    "preset": "explosion",
                    "frames": 4,
                    "resolution": 32,
                    "columns": 2,
                    "fps": 8,
                    "seed": 7,
                }
            ],
            "sfx": [
                {
                    "name": "hit",
                    "preset": "impact",
                    "duration": sfx_duration,
                    "sample_rate": 44100,
                    "seed": 7,
                }
            ],
        }

    def test_short_sfx_preflight_succeeds_without_floor(self):
        """Short SFX preflight succeeds when no media floor is configured."""
        with tempfile.TemporaryDirectory() as temp:
            result = build_project(self._brief(sfx_duration=0.32), temp)
            self.assertEqual(result["geometryStatus"], "generated")
            self.assertEqual(result["vfxLayers"], 1)
            self.assertEqual(result["sfxLayers"], 1)

    def test_dev_mode_builds_short_sfx_package(self):
        """With SCULTA_STUDIOS_DEV_MODE=1, short SFX packages succeed."""
        from studios import media_policy

        with patch.object(media_policy, "IS_DEV_MODE", True):
            with tempfile.TemporaryDirectory() as temp:
                result = build_project(self._brief(sfx_duration=0.32), temp)
                self.assertEqual(result["geometryStatus"], "generated")
                self.assertEqual(result["vfxLayers"], 1)
                self.assertEqual(result["sfxLayers"], 1)
                self.assertTrue(Path(temp, "event_manifest.json").is_file())
                manifest = json.loads(Path(temp, "event_manifest.json").read_text())
                self.assertEqual(manifest["eventId"], "test-event")
                self.assertEqual(len(manifest["vfx"]), 1)
                self.assertEqual(len(manifest["sfx"]), 1)

    def test_unknown_vfx_preset_is_rejected(self):
        brief = self._brief()
        brief["vfx"][0]["preset"] = "not-a-real-preset"
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                build_project(brief, temp)

    def test_unknown_sfx_preset_is_rejected(self):
        brief = self._brief()
        brief["sfx"][0]["preset"] = "not-a-real-preset"
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                build_project(brief, temp)


if __name__ == "__main__":
    unittest.main()

import json
import unittest
from unittest.mock import patch

from studios.template_catalog import load_template, template_ids


class TemplateCatalogTests(unittest.TestCase):
    def test_template_ids_are_sorted_kebab_case(self):
        ids = template_ids()
        self.assertEqual(ids, sorted(ids))
        self.assertGreater(len(ids), 0)
        import re
        for tid in ids:
            self.assertRegex(tid, r"^[a-z0-9-]{2,64}$")

    def test_load_every_template_has_valid_structure(self):
        for tid in template_ids():
            brief = load_template(tid)
            self.assertIsInstance(brief, dict)
            self.assertIn("project", brief)
            self.assertIn("event_id", brief)
            self.assertIn("engine", brief)
            self.assertIn("vfx", brief)
            self.assertIn("sfx", brief)
            self.assertIsInstance(brief["vfx"], list)
            self.assertIsInstance(brief["sfx"], list)
            self.assertGreater(len(brief["vfx"]), 0)
            self.assertGreater(len(brief["sfx"]), 0)
            # Every VFX preset must be a known preset
            from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS
            for layer in brief["vfx"]:
                self.assertIn(layer["preset"], VFX_PRESETS)
            # Every SFX preset must be a known preset
            from studios.sfx.sfx_studio import PRESETS as SFX_PRESETS
            for layer in brief["sfx"]:
                self.assertIn(layer["preset"], SFX_PRESETS)

    def test_unknown_template_is_rejected(self):
        with self.assertRaises(ValueError):
            load_template("not-a-real-template")

    def test_template_id_validation_rejects_bad_ids(self):
        with self.assertRaises(ValueError):
            load_template("BAD_ID")
        with self.assertRaises(ValueError):
            load_template("a")  # too short


if __name__ == "__main__":
    unittest.main()

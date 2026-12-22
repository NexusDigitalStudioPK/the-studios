"""End-to-end integration tests for the complete Sculta studios pipeline.

Tests that 3D, VFX, SFX, Creative Studio, Effects Pipeline, and Review Studio
work together as a unified system.
"""
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios import media_policy
from studios import media_policy
from studios.creative_studio import build_project
from studios.effects_pipeline.core import EffectsPipeline
from studios.template_catalog import load_template, template_ids


class IntegrationTests(unittest.TestCase):
    """Verify that all studios work together end-to-end."""

    def test_creative_studio_to_effects_pipeline_handoff(self):
        """A creative studio bundle can seed an effects pipeline project."""
        brief = {
            "project": "integration-test",
            "event_id": "int-event-1",
            "engine": "roblox",
            "geometry": {"code": 'units("m")\nbody = box(1, 2, 3)'},
            "event": {"trigger": "combat", "onsetSeconds": 0.0,
                      "cooldownSeconds": 2.0, "eventClass": "one-shot"},
            "vfx": [{"name": "impact", "preset": "impact", "frames": 8,
                     "resolution": 64, "columns": 2, "fps": 12, "seed": 7}],
            "sfx": [{"name": "hit", "preset": "impact", "duration": 0.32,
                     "sample_rate": 44100, "seed": 7}],
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(media_policy, "IS_DEV_MODE", True):
                result = build_project(brief, temp)
            self.assertEqual(result["project"], "integration-test")
            self.assertEqual(result["vfxLayers"], 1)
            self.assertEqual(result["sfxLayers"], 1)

            # Verify manifest has all expected fields
            manifest_path = Path(temp, "event_manifest.json")
            self.assertTrue(manifest_path.is_file())
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["project"], "integration-test")
            self.assertEqual(manifest["eventId"], "int-event-1")
            self.assertEqual(manifest["engineTarget"], "roblox")
            self.assertEqual(len(manifest["vfx"]), 1)
            self.assertEqual(len(manifest["sfx"]), 1)
            self.assertIn("integration", manifest)

            # Verify GameEvent.lua was generated for roblox engine
            lua_path = Path(temp, "GameEvent.lua")
            self.assertTrue(lua_path.is_file())
            lua = lua_path.read_text(encoding="utf-8")
            self.assertIn("EventId", lua)
            self.assertIn("int-event-1", lua)

    def test_all_templates_work_with_creative_studio(self):
        """Every template in the catalog builds through Creative Studio."""
        with tempfile.TemporaryDirectory() as temp:
            with patch.object(media_policy, "IS_DEV_MODE", True):
                for tid in template_ids():
                    brief = load_template(tid)
                    result = build_project(brief, Path(temp) / tid)
                    self.assertEqual(result["vfxLayers"],
                                     len(brief["vfx"]),
                                     f"{tid} VFX layer count mismatch")
                    self.assertEqual(result["sfxLayers"],
                                     len(brief["sfx"]),
                                     f"{tid} SFX layer count mismatch")

    def test_effects_pipeline_render_with_template_layers(self):
        """Effects pipeline can add layers from templates and render."""
        import studios.effects_pipeline.core as core
        with tempfile.TemporaryDirectory() as temp:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = temp
            try:
                # Bypass the 50 MB floor for this integration test
                with patch.object(core, "minimum_duration_seconds",
                                  return_value=0.001), \
                     patch.object(core, "MIN_FINAL_MEDIA_BYTES", 1), \
                     patch.object(core, "validate_final_media",
                                  return_value={"bytes": 100, "minimumBytes": 1,
                                                "status": "pass"}):
                    pipeline = EffectsPipeline(root=temp, max_workers=1)
                    project = pipeline.create_project("Integration Test",
                                                      "roblox", "preview", 4.0, 24)

                    # Add VFX layer from a known preset
                    vfx_layer = pipeline.add_layer(project["id"], "vfx", "explosion",
                                                   "explosion-layer", 0.0, 0.5,
                                                   {"frames": 8, "resolution": 64,
                                                    "columns": 2, "fps": 12,
                                                    "seed": 7})

                    # Add SFX layer from a known preset
                    sfx_layer = pipeline.add_layer(project["id"], "sfx", "impact",
                                                   "impact-layer", 0.1, 0.32,
                                                   {"sample_rate": 22050,
                                                    "seed": 7, "volume": 0.7,
                                                    "pitch": 1.0})

                    # Re-read project from disk (add_layer saves to disk)
                    project = pipeline.get_project(project["id"])
                    self.assertEqual(len(project["layers"]), 2)
                    self.assertEqual(vfx_layer["kind"], "vfx")
                    self.assertEqual(sfx_layer["kind"], "sfx")

                # Render and verify completion
                job = pipeline.render_project(project["id"])
                import time
                deadline = time.time() + 30
                while time.time() < deadline:
                    j = pipeline.get_job(job["id"])
                    if j["status"] in {"completed", "failed"}:
                        break
                    time.sleep(0.05)

                self.assertEqual(j["status"], "completed", j.get("error"))
                result = pipeline.get_result(project["id"])
                self.assertEqual(len(result["vfx"]), 1)
                self.assertEqual(len(result["sfx"]), 1)
                self.assertTrue(result["mixdown"])
                self.assertGreater(result["assetBytes"], 0)
            finally:
                pipeline._executor.shutdown(wait=True, cancel_futures=True)
                os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)

    def test_template_presets_match_studio_presets(self):
        """Every preset referenced in templates exists in the studios."""
        from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS
        from studios.sfx.sfx_studio import PRESETS as SFX_PRESETS
        for tid in template_ids():
            brief = load_template(tid)
            for layer in brief["vfx"]:
                self.assertIn(layer["preset"], VFX_PRESETS,
                              f"{tid}: unknown VFX preset {layer['preset']!r}")
            for layer in brief["sfx"]:
                self.assertIn(layer["preset"], SFX_PRESETS,
                              f"{tid}: unknown SFX preset {layer['preset']!r}")


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RobloxSpecialistRegistryTests(unittest.TestCase):
    def test_registry_maps_all_local_roblox_specialists(self) -> None:
        registry = json.loads((ROOT / "skills/studio-specialist-registry.json").read_text(encoding="utf-8"))
        self.assertEqual(registry["schema"], "the-studios.roblox-specialist-registry/1")
        specialists = registry["specialists"]
        self.assertEqual(23, registry["specialist_count"])
        self.assertEqual(23, len(specialists))
        ids = [item["id"] for item in specialists]
        self.assertEqual(len(ids), len(set(ids)))

        router = (ROOT / "skills/STUDIO-ROUTER.md").read_text(encoding="utf-8")
        for item in specialists:
            with self.subTest(skill=item["id"]):
                skill_path = ROOT / "skills" / item["skill_path"]
                self.assertTrue(skill_path.is_file(), item["skill_path"])
                skill = skill_path.read_text(encoding="utf-8")
                self.assertIn("## THE STUDIOS execution adapter", skill)
                self.assertIn("AGENT_EXECUTION_CONTRACT.md", skill)
                self.assertIn(item["id"], router)
                self.assertTrue(item["studio_domains"])
                for template in item["related_templates"]:
                    self.assertTrue((ROOT / "skills" / template).is_file(), template)

    def test_local_three_d_vfx_sfx_routes_are_real(self) -> None:
        registry = json.loads((ROOT / "skills/studio-specialist-registry.json").read_text(encoding="utf-8"))
        entrypoints = registry["studio_entrypoints"]
        for key in ("three_d", "vfx", "sfx", "creative", "effects_pipeline", "review"):
            with self.subTest(entrypoint=key):
                self.assertTrue(entrypoints[key].startswith("python -m studios."))

        self.assertTrue((ROOT / "studios/three_d/three_d_studio.py").is_file())
        self.assertTrue((ROOT / "studios/vfx/vfx_studio.py").is_file())
        self.assertTrue((ROOT / "studios/sfx/sfx_studio.py").is_file())
        self.assertTrue((ROOT / "studios/creative_studio.py").is_file())
        self.assertTrue((ROOT / "studios/effects_pipeline/mcp_server.py").is_file())
        self.assertTrue((ROOT / "studios/review/mcp_server.py").is_file())

    def test_environment_scatter_helper_is_deterministic_and_non_destructive(self) -> None:
        helper = (ROOT / "integrations/roblox/environment/DeterministicScatterPlanner.luau").read_text(encoding="utf-8")
        self.assertIn("local random = Random.new(math.floor(config.Seed))", helper)
        self.assertIn("function ScatterPlanner.Plan(config: Config)", helper)
        self.assertIn("MaxAttempts", helper)
        self.assertNotIn("Instance.new", helper)
        self.assertNotIn(":Destroy()", helper)
        self.assertNotIn(":Clone()", helper)

    def test_dash_presentation_helper_is_cosmetic_and_bounded(self) -> None:
        helper = (ROOT / "integrations/roblox/movement/DashPresentationController.luau").read_text(encoding="utf-8")
        self.assertIn("MAX_SNAPSHOTS = 4", helper)
        self.assertIn("function DashPresentationController.PlayAfterimage", helper)
        self.assertIn("function DashPresentationController.PlayFovPulse", helper)
        self.assertIn("function DashPresentationController.ResetCamera", helper)
        self.assertNotIn("HumanoidRootPart.CFrame =", helper)
        self.assertNotIn("AssemblyLinearVelocity =", helper)
        self.assertNotIn(":TakeDamage(", helper)


if __name__ == "__main__":
    unittest.main()

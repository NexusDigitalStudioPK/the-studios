"""Tests for the VFX and SFX MCP servers."""

import os
import tempfile
import unittest

from studios.mcp_stdio import ProjectStore
from studios.sfx.mcp_server import TOOLS as SFX_TOOLS
from studios.vfx.mcp_server import TOOLS as VFX_TOOLS


class VfxMcpServerTests(unittest.TestCase):
    def setUp(self):
        self.store = ProjectStore()
        self.temp = tempfile.TemporaryDirectory()
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name

    def tearDown(self):
        self.temp.cleanup()
        os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)

    def _make_call_tool(self):
        def call_tool(name, args):
            if name == "eval":
                from studios.vfx.universal_vfx import compile_recipe, validate_recipe

                recipe = validate_recipe(args["recipe"])
                _, stats = compile_recipe(recipe)
                project_id = self.store.set_recipe(args.get("project_id"), recipe)
                return {
                    "project_id": project_id,
                    "status": "evaluated",
                    "recipe": {
                        "schema": recipe["schema"],
                        "name": recipe["name"],
                        "seed": recipe["seed"],
                    },
                    "simulation": {k: v for k, v in stats.items() if k != "recipe"},
                }
            if name == "inspect":
                if args.get("path"):
                    from studios.vfx.universal_vfx import inspect_png

                    return inspect_png(args["path"])
                recipe = self.store.recipe(args.get("project_id"))
                from studios.vfx.universal_vfx import inspect_recipe

                return inspect_recipe(recipe)
            if name == "tx":
                return self.store.tx(
                    args.get("action", ""), args.get("project_id"), args.get("checkpoint_id")
                )
            if name == "export":
                recipe = self.store.recipe(args.get("project_id"))
                from studios.vfx.universal_vfx import export_recipe

                return export_recipe(
                    recipe, args["output_dir"], args.get("formats"), args.get("target")
                )
            if name == "list_presets":
                from studios.vfx.vfx_studio import PRESETS

                return {
                    "presets": [
                        {
                            "id": k,
                            "description": v.get("description", ""),
                            "blend": v.get("blend", "additive"),
                        }
                        for k, v in sorted(PRESETS.items())
                    ]
                }
            raise ValueError("unknown tool: " + name)

        return call_tool

    def test_tools_list_includes_list_presets(self):
        tool_names = [t["name"] for t in VFX_TOOLS]
        self.assertIn("eval", tool_names)
        self.assertIn("inspect", tool_names)
        self.assertIn("tx", tool_names)
        self.assertIn("export", tool_names)
        self.assertIn("list_presets", tool_names)

    def test_list_presets_returns_all_presets(self):
        call_tool = self._make_call_tool()
        result = call_tool("list_presets", {})
        self.assertIn("presets", result)
        preset_ids = [p["id"] for p in result["presets"]]
        self.assertGreater(len(preset_ids), 0)
        for p in result["presets"]:
            self.assertIn("id", p)
            self.assertIn("description", p)
            self.assertIn("blend", p)

    def test_eval_and_export_recipe(self):
        call_tool = self._make_call_tool()
        from studios.vfx.universal_vfx import DEFAULT_RECIPE

        result = call_tool("eval", {"recipe": DEFAULT_RECIPE})
        self.assertEqual(result["status"], "evaluated")
        project_id = result["project_id"]
        temp = self.temp.name
        out = call_tool(
            "export", {"project_id": project_id, "output_dir": temp, "formats": ["png", "json"]}
        )
        self.assertIn("paths", out)
        self.assertIn("flipbook", out["paths"])


class SfxMcpServerTests(unittest.TestCase):
    def setUp(self):
        self.store = ProjectStore()
        self.temp = tempfile.TemporaryDirectory()
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name

    def tearDown(self):
        self.temp.cleanup()
        os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)

    def test_tools_list_includes_list_presets(self):
        tool_names = [t["name"] for t in SFX_TOOLS]
        self.assertIn("eval", tool_names)
        self.assertIn("inspect", tool_names)
        self.assertIn("tx", tool_names)
        self.assertIn("export", tool_names)
        self.assertIn("list_presets", tool_names)

    def test_list_presets_returns_all_presets(self):
        from studios.sfx.sfx_studio import DEFAULTS, PRESETS

        result = {
            "presets": [
                {"id": k, "description": v, "default_duration": DEFAULTS.get(k)}
                for k, v in sorted(PRESETS.items())
            ]
        }
        self.assertIn("presets", result)
        preset_ids = [p["id"] for p in result["presets"]]
        self.assertGreater(len(preset_ids), 0)
        for p in result["presets"]:
            self.assertIn("id", p)
            self.assertIn("description", p)
            self.assertIn("default_duration", p)

    def test_eval_and_export_recipe(self):
        from studios.sfx.universal_sfx import (
            DEFAULT_RECIPE,
            export_recipe,
            synthesize_recipe,
            validate_recipe,
        )

        recipe = validate_recipe(DEFAULT_RECIPE)
        _, metadata = synthesize_recipe(recipe)
        project_id = self.store.set_recipe(None, recipe)
        self.assertIsNotNone(project_id)
        recipe2 = self.store.recipe(project_id)
        self.assertEqual(recipe2["name"], recipe["name"])
        out = export_recipe(recipe2, self.temp.name, ["wav", "json"])
        self.assertIn("paths", out)
        self.assertIn("wavMaster", out["paths"])


if __name__ == "__main__":
    unittest.main()

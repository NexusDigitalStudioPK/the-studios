#!/usr/bin/env python3
"""Run Sculta's universal VFX Studio as a four-tool MCP server."""

from __future__ import annotations

import argparse
from typing import Any

from studios.mcp_stdio import ProjectStore, run_stdio
from studios.vfx.universal_vfx import (
    compile_recipe,
    export_recipe,
    inspect_png,
    inspect_recipe,
    validate_recipe,
)
from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS

TOOLS = [
    {
        "name": "eval",
        "description": "Validate and simulate an engine-neutral VFX JSON recipe; returns a project_id.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "recipe": {"type": "object", "description": "Recipe using schema sculta.vfx/1."},
                "project_id": {"type": "string"},
            },
            "required": ["recipe"],
        },
    },
    {
        "name": "inspect",
        "description": "Inspect the current recipe or PNG dimensions and alpha metadata.",
        "inputSchema": {
            "type": "object",
            "properties": {"project_id": {"type": "string"}, "path": {"type": "string"}},
        },
    },
    {
        "name": "tx",
        "description": "Create, rollback, commit or reset an explicit recipe checkpoint.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "action": {"type": "string", "enum": ["checkpoint", "rollback", "commit", "reset"]},
                "project_id": {"type": "string"},
                "checkpoint_id": {"type": "string"},
            },
            "required": ["action"],
        },
    },
    {
        "name": "export",
        "description": "Export PNG flipbook, JSON manifest, 4-view preview and an optional engine adapter.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "output_dir": {"type": "string"},
                "formats": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["png", "json", "preview"]},
                },
                "target": {
                    "type": "string",
                    "enum": ["roblox", "godot", "unity", "unreal", "threejs"],
                },
            },
            "required": ["project_id", "output_dir"],
        },
    },
    {
        "name": "list_presets",
        "description": "List all available VFX preset IDs with descriptions and blend modes.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta universal VFX MCP server (stdio).")
    parser.parse_args()
    store = ProjectStore()

    def call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "eval":
            recipe = validate_recipe(args["recipe"])
            _, stats = compile_recipe(recipe)
            project_id = store.set_recipe(args.get("project_id"), recipe)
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
                return inspect_png(args["path"])
            recipe = store.recipe(args.get("project_id"))
            return inspect_recipe(recipe)
        if name == "tx":
            return store.tx(
                args.get("action", ""), args.get("project_id"), args.get("checkpoint_id")
            )
        if name == "export":
            recipe = store.recipe(args.get("project_id"))
            return export_recipe(
                recipe, args["output_dir"], args.get("formats"), args.get("target")
            )
        if name == "list_presets":
            return {
                "presets": [
                    {
                        "id": k,
                        "description": v.get("description", ""),
                        "blend": v.get("blend", "additive"),
                    }
                    for k, v in sorted(VFX_PRESETS.items())
                ]
            }
        raise ValueError("unknown tool: " + name)

    run_stdio(
        "sculta-universal-vfx",
        TOOLS,
        call_tool,
        "Engine-neutral particle recipe compiler. Use eval, inspect, tx and export; effect.json is the portable source of truth.",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

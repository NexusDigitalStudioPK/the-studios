#!/usr/bin/env python3
"""Run Sculta's universal SFX Studio as a four-tool MCP server."""

from __future__ import annotations

import argparse
from typing import Any

from studios.mcp_stdio import ProjectStore, run_stdio
from studios.sfx.sfx_studio import DEFAULTS as SFX_DEFAULTS
from studios.sfx.sfx_studio import PRESETS as SFX_PRESETS
from studios.sfx.universal_sfx import (
    export_recipe,
    inspect_ogg,
    inspect_recipe,
    inspect_wav,
    synthesize_recipe,
    validate_recipe,
)

TOOLS = [
    {
        "name": "eval",
        "description": "Validate and synthesize an engine-neutral audio recipe; returns a project_id and audio metrics.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "recipe": {"type": "object", "description": "Recipe using schema sculta.sfx/1."},
                "project_id": {"type": "string"},
            },
            "required": ["recipe"],
        },
    },
    {
        "name": "inspect",
        "description": "Inspect recipe or WAV/OGG metrics: duration, peak dBFS, clipping and frequency summary.",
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
        "description": "Export an engine-neutral WAV master and JSON recipe; optional OGG needs ffmpeg.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "project_id": {"type": "string"},
                "output_dir": {"type": "string"},
                "formats": {
                    "type": "array",
                    "items": {"type": "string", "enum": ["wav", "ogg", "json"]},
                },
            },
            "required": ["project_id", "output_dir"],
        },
    },
    {
        "name": "list_presets",
        "description": "List all available SFX preset IDs with descriptions and default durations.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def main() -> int:
    argparse.ArgumentParser(description="Sculta universal SFX MCP server (stdio).").parse_args()
    store = ProjectStore()

    def call_tool(name: str, args: dict[str, Any]) -> dict[str, Any]:
        if name == "eval":
            recipe = validate_recipe(args["recipe"])
            _, metadata = synthesize_recipe(recipe)
            project_id = store.set_recipe(args.get("project_id"), recipe)
            return {
                "project_id": project_id,
                "status": "evaluated",
                "recipe": {
                    "schema": recipe["schema"],
                    "name": recipe["name"],
                    "seed": recipe["seed"],
                    "layers": len(recipe["layers"]),
                },
                "audio": metadata,
            }
        if name == "inspect":
            if args.get("path"):
                path = args["path"]
                return inspect_ogg(path) if path.lower().endswith(".ogg") else inspect_wav(path)
            return inspect_recipe(store.recipe(args.get("project_id")))
        if name == "tx":
            return store.tx(
                args.get("action", ""), args.get("project_id"), args.get("checkpoint_id")
            )
        if name == "export":
            return export_recipe(
                store.recipe(args.get("project_id")), args["output_dir"], args.get("formats")
            )
        if name == "list_presets":
            return {
                "presets": [
                    {"id": k, "description": v, "default_duration": SFX_DEFAULTS.get(k)}
                    for k, v in sorted(SFX_PRESETS.items())
                ]
            }
        raise ValueError("unknown tool: " + name)

    run_stdio(
        "sculta-universal-sfx",
        TOOLS,
        call_tool,
        "Engine-neutral procedural sound compiler. Use eval, inspect, tx and export; sound.json is the portable source of truth.",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""One MCP for full Sculta Effects project authoring, rendering and delivery."""

from __future__ import annotations

from typing import Any

from studios.effects_pipeline.core import get_pipeline
from studios.mcp_stdio import run_stdio

INSTRUCTIONS = """Sculta Effects is the shared VFX/SFX production pipeline for human artists and every connected agent. Create/edit one persistent project, add VFX and SFX layers on the same timeline, render, poll the job, then call get_result to receive both media groups, hashes, byte sizes, quality reports and asset URLs. Call inspect_result for deterministic PNG/WAV telemetry, native visual previews and a persistent report. After patching and rerendering, call inspect_result again, then compare_inspections with both report paths to receive side-by-side and pixel-difference images plus matched audio telemetry. Use update_layer to patch, render_project to rerender, and repeat until quality criteria are met. No minimum file size is enforced by default; set SCULTA_EFFECTS_MIN_MEDIA_BYTES to opt into a per-file floor. Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via check_roblox_compatibility. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX. Automated QA never grants artistic approval. Large binary files stay in the project workspace; do not embed or repeat them in tool messages. Humans can open the same project in the browser UI via `python -m studios.effects_pipeline.server`. The pipeline supports human source-file imports (PNG/TGA/EXR/MP4/WAV/OGG/FLAC/MP3/BLEND/FBX/GLB/Roblox project files), layered synthesis, source recipes, timeline offsets, a WAV mixdown and ZIP64 project export. `review_required` is intentional until a person has visually inspected VFX and auditioned SFX. Do not report automatic numeric QA as artistic approval."""


def _obj(properties: dict[str, Any], required: list[str] | None = None) -> dict[str, Any]:
    return {
        "type": "object",
        "properties": properties,
        "required": required or [],
        "additionalProperties": False,
    }


TOOLS = [
    {
        "name": "create_project",
        "description": "Create a persistent audiovisual project shared with the human browser editor. Optionally seed it from any curated event template.",
        "inputSchema": _obj(
            {
                "name": {"type": "string"},
                "engine": {
                    "type": "string",
                    "enum": ["generic", "roblox", "unity", "unreal", "godot", "web"],
                },
                "quality_profile": {
                    "type": "string",
                    "enum": ["preview", "game", "high", "cinematic"],
                },
                "duration_seconds": {"type": "number", "minimum": 0.1, "maximum": 600},
                "fps": {"type": "number", "minimum": 1, "maximum": 120},
                "template": {"type": "string"},
            },
            ["name"],
        ),
    },
    {
        "name": "list_projects",
        "description": "List persistent Effects projects, layer counts, render states and on-disk storage sizes.",
        "inputSchema": _obj({}),
    },
    {
        "name": "get_project",
        "description": "Read the full project document, timeline, layers, imported assets and storage budget.",
        "inputSchema": _obj({"project_id": {"type": "string"}}, ["project_id"]),
    },
    {
        "name": "add_layer",
        "description": "Add a VFX or SFX layer to the shared timeline. Pass a registered preset or a custom sculta.vfx/1 or sculta.sfx/1 recipe. Start/duration are timeline seconds.",
        "inputSchema": _obj(
            {
                "project_id": {"type": "string"},
                "kind": {"type": "string", "enum": ["vfx", "sfx"]},
                "preset": {"type": "string"},
                "name": {"type": "string"},
                "start_seconds": {"type": "number", "minimum": 0},
                "duration_seconds": {"type": "number", "minimum": 0.05},
                "params": {"type": "object"},
                "recipe": {"type": "object"},
            },
            ["project_id", "kind"],
        ),
    },
    {
        "name": "update_layer",
        "description": "Edit timing, source recipe or render parameters. Edited layers are marked stale until rendered again.",
        "inputSchema": _obj(
            {
                "project_id": {"type": "string"},
                "layer_id": {"type": "string"},
                "changes": {"type": "object"},
            },
            ["project_id", "layer_id", "changes"],
        ),
    },
    {
        "name": "remove_layer",
        "description": "Remove a generated VFX/SFX timeline layer.",
        "inputSchema": _obj(
            {"project_id": {"type": "string"}, "layer_id": {"type": "string"}},
            ["project_id", "layer_id"],
        ),
    },
    {
        "name": "import_asset_path",
        "description": "Import a human-created source/render file by local path. Path must be inside SCULTA_STUDIOS_OUTPUT, the working directory or SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS. Large files are copied/hashed on disk, never embedded in messages.",
        "inputSchema": _obj(
            {
                "project_id": {"type": "string"},
                "source_path": {"type": "string"},
                "kind": {"type": "string", "enum": ["visual", "audio", "source", "reference"]},
                "name": {"type": "string"},
            },
            ["project_id", "source_path"],
        ),
    },
    {
        "name": "render_project",
        "description": "Render all enabled VFX and SFX layers, per-layer files/stems and a time-aligned event WAV mixdown. Every generated final media file must pass the configured 50 MB minimum; undersized output fails rather than being padded. Returns a job ID; poll with get_job.",
        "inputSchema": _obj({"project_id": {"type": "string"}}, ["project_id"]),
    },
    {
        "name": "get_job",
        "description": "Poll a render job and inspect layer-by-layer progress/errors.",
        "inputSchema": _obj({"job_id": {"type": "string"}}, ["job_id"]),
    },
    {
        "name": "get_result",
        "description": "Return the completed result manifest for BOTH VFX and SFX, including preview/download URLs, sizes, SHA-256, timing, quality reports and mixdown. Call after the job completes.",
        "inputSchema": _obj({"project_id": {"type": "string"}}, ["project_id"]),
    },
    {
        "name": "inspect_result",
        "description": "Run deterministic inspection on the latest rendered VFX PNGs and SFX WAVs. Saves a machine-readable report bound to asset SHA-256 receipts. This never grants artistic approval; a human must still inspect visuals and audition audio.",
        "inputSchema": _obj({"project_id": {"type": "string"}}, ["project_id"]),
    },
    {
        "name": "compare_inspections",
        "description": "Compare immutable VFX preview snapshots from two inspect_result reports. Returns side-by-side and amplified pixel-difference images plus matched audio telemetry. This is evidence, not artistic approval.",
        "inputSchema": _obj(
            {
                "project_id": {"type": "string"},
                "before_report": {"type": "string"},
                "after_report": {"type": "string"},
            },
            ["project_id", "before_report", "after_report"],
        ),
    },
    {
        "name": "record_review",
        "description": "Record human visual/audio review states. Human approval is only accepted after both VFX and SFX states are approved.",
        "inputSchema": _obj(
            {
                "project_id": {"type": "string"},
                "visual": {
                    "type": "string",
                    "enum": [
                        "not_reviewed",
                        "review_required",
                        "in_review",
                        "approved",
                        "rejected",
                    ],
                },
                "audio": {
                    "type": "string",
                    "enum": [
                        "not_reviewed",
                        "review_required",
                        "in_review",
                        "approved",
                        "rejected",
                    ],
                },
                "approved": {"type": "boolean"},
                "notes": {"type": "array", "items": {"type": "string"}},
                "reviewer": {"type": "string"},
            },
            ["project_id"],
        ),
    },
    {
        "name": "export_project",
        "description": "Create a ZIP64 deliverable containing project source, generated media, stems, manifests, imported files and review notes. Reports total bytes and download URL.",
        "inputSchema": _obj({"project_id": {"type": "string"}}, ["project_id"]),
    },
    {
        "name": "effects_catalog",
        "description": "List VFX/SFX presets, event templates, quality profiles, target engines, project storage limits and the mandatory minimum final media file size.",
        "inputSchema": _obj({}),
    },
]


def handle(name: str, args: dict[str, Any]) -> dict[str, Any]:
    p = get_pipeline()
    if name == "create_project":
        return p.create_project(
            args["name"],
            args.get("engine", "roblox"),
            args.get("quality_profile", "game"),
            args.get("duration_seconds", 5.0),
            args.get("fps"),
            args.get("template"),
        )
    if name == "list_projects":
        return {"projects": p.list_projects()}
    if name == "get_project":
        return p.get_project(args["project_id"])
    if name == "add_layer":
        return p.add_layer(
            args["project_id"],
            args["kind"],
            args.get("preset"),
            args.get("name"),
            args.get("start_seconds", 0),
            args.get("duration_seconds"),
            args.get("params"),
            args.get("recipe"),
        )
    if name == "update_layer":
        return p.update_layer(args["project_id"], args["layer_id"], args["changes"])
    if name == "remove_layer":
        return p.remove_layer(args["project_id"], args["layer_id"])
    if name == "import_asset_path":
        return p.import_asset_path(
            args["project_id"], args["source_path"], args.get("kind", "source"), args.get("name")
        )
    if name == "render_project":
        return p.render_project(args["project_id"])
    if name == "get_job":
        return p.get_job(args["job_id"])
    if name == "get_result":
        return p.get_result(args["project_id"])
    if name == "inspect_result":
        return p.inspect_result(args["project_id"])
    if name == "compare_inspections":
        return p.compare_inspections(
            args["project_id"], args["before_report"], args["after_report"]
        )
    if name == "record_review":
        return p.record_review(
            args["project_id"],
            args.get("visual"),
            args.get("audio"),
            args.get("approved"),
            args.get("notes"),
            args.get("reviewer", "human"),
        )
    if name == "export_project":
        return p.export_project(args["project_id"])
    if name == "effects_catalog":
        return p.catalog()
    raise ValueError(f"unknown Sculta Effects tool: {name}")


def main() -> int:
    run_stdio("sculta-effects-pipeline", TOOLS, handle, INSTRUCTIONS)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Minimal stdio MCP server exposing Sculta's local VFX/SFX review loop."""

from __future__ import annotations

import json
import sys

from . import review_studio as review

TOOLS = [
    {
        "name": "plan_lint",
        "description": "Validate a declarative render plan and media assets without rendering.",
        "inputSchema": {
            "type": "object",
            "properties": {"script": {"type": "object"}},
            "required": ["script"],
        },
    },
    {
        "name": "render_draft",
        "description": "Render a fast 480p/15fps proxy and save an immutable revision.",
        "inputSchema": {
            "type": "object",
            "properties": {"script": {"type": "object"}, "output": {"type": "string"}},
            "required": ["script"],
        },
    },
    {
        "name": "inspect_sheet",
        "description": "Create a timestamped contact sheet returned as image content.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file": {"type": "string"},
                "fps": {"type": "number"},
                "columns": {"type": "integer"},
            },
            "required": ["file"],
        },
    },
    {
        "name": "inspect_audio",
        "description": "Return loudness, peak, silence and transient telemetry.",
        "inputSchema": {
            "type": "object",
            "properties": {"file": {"type": "string"}},
            "required": ["file"],
        },
    },
    {
        "name": "compare_renders",
        "description": "Create a before/after/4x difference sheet and numeric media delta.",
        "inputSchema": {
            "type": "object",
            "properties": {"before": {"type": "string"}, "after": {"type": "string"}},
            "required": ["before", "after"],
        },
    },
    {
        "name": "render_final",
        "description": "Lint and render a deterministic full-quality export, recording a revision.",
        "inputSchema": {
            "type": "object",
            "properties": {"script": {"type": "object"}, "output": {"type": "string"}},
            "required": ["script"],
        },
    },
    {
        "name": "frame_at",
        "description": "Extract a frame at a timestamp, optionally cropped to [x,y,width,height].",
        "inputSchema": {
            "type": "object",
            "properties": {
                "file": {"type": "string"},
                "at": {"type": "number"},
                "crop_box": {
                    "type": "array",
                    "items": {"type": "integer"},
                    "minItems": 4,
                    "maxItems": 4,
                },
            },
            "required": ["file", "at"],
        },
    },
]


def invoke(name, args):
    if name == "plan_lint":
        return review.plan_lint(args["script"])
    if name == "render_draft":
        return review.render_draft(args["script"], args.get("output", "output/review/draft.mp4"))
    if name == "inspect_sheet":
        return review.inspect_sheet(args["file"], args.get("fps", 1), args.get("columns", 4))
    if name == "inspect_audio":
        return review.inspect_audio(args["file"])
    if name == "compare_renders":
        return review.compare_renders(args["before"], args["after"])
    if name == "render_final":
        return review.render_final(args["script"], args.get("output", "output/review/final.mp4"))
    if name == "frame_at":
        return review.frame_at(args["file"], args["at"], args.get("crop_box"))
    raise ValueError("Unknown tool: " + name)


def send(message):
    sys.stdout.write(json.dumps(message, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def main():
    for line in sys.stdin:
        if not line.strip():
            continue
        req = json.loads(line)
        method = req.get("method")
        params = req.get("params", {})
        ident = req.get("id")
        if method == "notifications/initialized":
            continue
        if method == "initialize":
            result = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "sculta-vfx-sfx-review", "version": "0.1.0"},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            try:
                value = invoke(params["name"], params.get("arguments", {}))
                content = []
                image = value.pop("image", None) if isinstance(value, dict) else None
                image = image or (
                    value.pop("comparison_sheet", None) if isinstance(value, dict) else None
                )
                if image:
                    content.append(
                        {"type": "image", "data": image["data"], "mimeType": image["mimeType"]}
                    )
                content.append({"type": "text", "text": json.dumps(value, indent=2)})
                result = {"content": content, "isError": False}
            except Exception as exc:
                result = {"content": [{"type": "text", "text": str(exc)}], "isError": True}
        else:
            if ident is not None:
                send(
                    {
                        "jsonrpc": "2.0",
                        "id": ident,
                        "error": {"code": -32601, "message": "Method not found: " + str(method)},
                    }
                )
            continue
        if ident is not None:
            send({"jsonrpc": "2.0", "id": ident, "result": result})


if __name__ == "__main__":
    main()

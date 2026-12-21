---
name: sculta-universal-vfx-mcp
description: Author engine-neutral particle recipes and compile them into transparent PNG flipbooks, four-frame previews and optional Roblox, Godot, Unity, Unreal Niagara and Three.js adapter scaffolds.
---

# Sculta Universal VFX MCP

Use the VFX MCP server for particle or flipbook assets. It exposes exactly four tools: eval, inspect, tx and export. JSON using schema sculta.vfx/1 is the source of truth.

## Connect

Install with Python 3.10+: python -m pip install .

    { "mcpServers": { "sculta-vfx": { "command": "sculta-vfx-mcp" } } }

Or run from source with python -m studios.vfx.mcp_server. To use one archive, run python scripts/build_universal_studios_zipapp.py then python dist/sculta-studios.pyz vfx.

## Recipe

Define simulation duration, FPS, frame count, resolution and columns. Define emitter rate, burst, lifetime range, shape (point/disk/sphere/cone), 3D position, spawn radius, velocity min/max, acceleration and drag. Define alpha/additive blend mode and time-normalized RGBA color and size curves.

Curve points must cover 0..1 with strictly increasing times. Safety limits: 1,500 particles, 64 frames and 16 megapixels. Rendering is deterministic and CPU-only.

## Workflow

1. Call eval with recipe; retain project_id.
2. Call inspect with project_id to check particle count, frame count, duration, blend mode and bounds.
3. Use tx(action=checkpoint) before edits. Roll back by checkpoint_id or commit after approval.
4. Call export with project_id and a relative output_dir. Default outputs: flipbook.png, effect.json and preview_4view.png.
5. Inspect preview_4view.png visually; it is a four-frame contact sheet, not proof the full animation is seamless.
6. Keep effect.json as portable master. Add target=roblox, godot, unity, unreal or threejs only when a scaffold helps.

All filesystem paths are restricted to SCULTA_STUDIOS_OUTPUT (default ./sculta-output).

## Output honesty

PNG is a standard straight-alpha RGBA atlas. Adapters are partial starter mappings, including an Unreal Niagara JSON scaffold; they are not complete engine projects or identical renderers. Tune and QA texture animation, emitter shape, blend mode, lighting and scale in the target engine.

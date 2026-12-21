# Sculta 3D Studio

Sculta 3D Studio is the geometry arm of the Creative Studio suite. It uses the Sculta modeling kernel and CLI when available, and falls back to a built-in standalone geometry backend when the CLI is not installed.

## Quickstart

```bash
python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
```

When the Sculta CLI is not on PATH, pass `--sculta-bin /path/to/sculta`. If no CLI is available, the built-in standalone backend generates a basic primitive GLB (box, sphere or cylinder) so the repository can independently produce GLB deliverables without an external Rust toolchain.

The generator always saves the source script and a `3d_manifest.json` file. Its status is:

- `generated`: strict Sculta evaluation succeeded (CLI available), a non-empty GLB exists and GLB structural inspection passes; **or** the standalone fallback produced a primitive GLB without the CLI.
- `source_only`: no longer reported — the standalone backend always produces a GLB when the CLI is unavailable.
- `failed`, `timeout`, or `incomplete`: no verified GLB was produced or structural validation failed.

## Standalone geometry backend

When `sculta` is not installed, `generate_model` parses the source script for primitive hints (`box(`, `sphere(`, `icosphere(`, `cyl(`, `cylinder(`) and emits a deterministic GLB using `studios/three_d/standalone_geometry.py`. Output kind is recorded in `manifest.standaloneKind`. Standalone output is a development placeholder: it is exempt from the 50 MB final-media floor (`minimum_bytes=1`) and is not a substitute for Sculta kernel output.

## Production workflow

1. Plan real dimensions/units, component names, style, polygon budget, material zones, UV needs, collision and target format.
2. Build coarse silhouette and separate named parts in Sculta-Pipe.
3. Refine only components that need extra detail. The current icosphere primitive supports up to level 7 (327,680 triangles); this is a bounded primitive, not unlimited sculpting.
4. Run strict geometry checks and craftsmanship critique. Fix non-manifold results, approximate booleans, accidental gaps and bad proportions.
5. Inspect preview views and the `glb_validation` report. Resolve container/accessor/topology errors. Missing normals/UVs are surfaced for human review.
6. Import the GLB in Roblox Studio. Review importer warnings, material/texture fidelity, collision fidelity and RenderFidelity; profile the real scene on target devices.
7. Export the high-detail source. Create decimated runtime LODs and collision copies separately, keeping the approved source mesh intact.
8. Return the source, GLB, preview, blueprint and manifest.

See [GLB inspection and Roblox handoff](GLB_INSPECTION.md) for validation scope and research references.

For a coordinated event with VFX and SFX, use [Sculta Creative Studio](../creative_studio.py) and its [agent skill](../../skills/sculta-creative-studio/SKILL.md).


## Blender helper scripts

Optional non-destructive examples live in `blender_helpers/`:

- `generate_katana_blockout.py` creates a named katana blockout collection; it does not clear the scene or export automatically.
- `build_chest_rig_anim.py` creates a multipart chest rig/animation example in a new collection; inspect hinge axes and weights before export.
- `export_selected_fbx.py` and `export_selected_rig.py` export only selected mesh/armature objects, without clearing the scene or applying arbitrary transforms automatically.

Run these inside Blender's Python environment (Text Editor/Python Console), not ordinary CPython. Review the scene, selected objects, scale, origins, armature and export settings manually. Exporting is not proof of Roblox import compatibility.

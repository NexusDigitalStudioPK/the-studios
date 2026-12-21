# Sculta 3D Studio

Sculta 3D Studio is the geometry arm of the Creative Studio suite. It uses the pure-Rust Sculta modeling kernel and CLI to build inspectable solid geometry, then exports a GLB, PNG preview and SVG blueprint.

## Quickstart

```bash
python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
```

When the Sculta CLI is not on PATH, pass `--sculta-bin /path/to/sculta`. The generator always saves the source script and a `3d_manifest.json` file. Its status is:

- `generated`: strict Sculta evaluation succeeded, a non-empty GLB exists and GLB structural inspection passes.
- `source_only`: source is saved but the CLI was unavailable.
- `failed`, `timeout`, or `incomplete`: no verified GLB was produced or structural validation failed.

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

# Sculta Creative Studio example

Build one shared gameplay event containing all three asset types: a Sculta 3D model, multiple VFX layers, and multiple SFX layers.

From the repository root:

```bash
python3 -m studios.creative_studio --brief examples/creative-studio/heavy-impact.json --output-dir output/heavy-impact
```

The example uses no required third-party Python packages. If a Sculta CLI binary is available on PATH (or in `target/release`), the runner executes strict geometry evaluation and writes a GLB, PNG preview and SVG blueprint. Otherwise it preserves the geometry source and reports `source_only` rather than pretending a model was built.

See the output's `event_manifest.json` for SHA-256 receipts and the common event ID. On the Roblox target, `GameEvent.lua` is also generated; replace the upload IDs after importing the PNGs and WAVs.

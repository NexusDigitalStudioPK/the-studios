# Sculta Creative Studio: Unified 3D + VFX + SFX Pipeline

Use one JSON brief to create the geometry, VFX layers and SFX layers for a single gameplay event. Every output is recorded under one event ID and included in a manifest with file size and SHA-256.

## Quickstart

```bash
python3 -m studios.creative_studio --brief examples/creative-studio/heavy-impact.json --output-dir output/heavy-impact
```

The runner:
1. Uses the dedicated 3D Studio to save the Sculta-Pipe source and, when a Sculta CLI binary is installed, invokes strict geometry evaluation with craftsmanship critique and scene export to GLB, PNG preview and SVG blueprint.
2. Generates each VFX layer as a transparent PNG flipbook with effect metadata. Color can be varied with RGB tint, frame count, resolution and seed.
3. Generates each SFX layer as a PCM WAV with duration, volume, pitch, sample rate and seed.
4. Writes `event_manifest.json` with relative paths and SHA-256 hashes, plus a Roblox `GameEvent.lua` scaffold when `engine` is `roblox`.

## Honest 3D status

- `generated`: Sculta CLI returned success and a non-empty GLB exists.
- `source_only`: the geometry source was saved but Sculta CLI was unavailable.
- `failed`, `timeout` or `incomplete`: the CLI did not create a verifiable GLB. Do not treat the event bundle as fully built until fixed.

Pass `--sculta-bin /path/to/sculta` when the executable is not on PATH. `--timeout` accepts 1–1800 seconds.

## Example brief schema

The supplied [heavy-impact brief](../examples/creative-studio/heavy-impact.json) demonstrates the schema. It requires:
- `project`, `event_id` and `engine`;
- `geometry.code`: a valid Sculta-Pipe source script;
- `vfx`: an array of layer objects with `preset` and optional `name`, `frames`, `resolution`, `columns`, `fps`, `seed`, and `tint`;
- `sfx`: an array of layer objects with `preset` and optional `name`, `duration`, `sample_rate`, `seed`, `volume`, and `pitch`;
- optional `event` details such as trigger, onset and cooldown.

At least one layer from each studio is required. Names are normalized to safe output folder names. A maximum of 16 VFX and 16 SFX layers is enforced per event to avoid accidental runaway jobs.

## Agent QA gates

- Confirm the GLB receipt exists and geometry status is `generated`; strict mode must pass.
- Inspect the model preview and open the GLB in a viewer when available.
- Inspect each VFX flipbook's alpha channel, dimensions and frame layout. Only energy, magic and portal presets are currently marked loopable.
- Listen to each WAV, compare seed/pitch/volume variations, and verify duration and sample rate.
- Confirm every asset appears in the manifest under the same event ID. Import the generated PNG/WAV files into the target engine and replace upload placeholders in `GameEvent.lua`.

These local studios produce actual source/texture/audio files and integration scaffolds, not full native game-engine projects or a live GPU particle simulation.

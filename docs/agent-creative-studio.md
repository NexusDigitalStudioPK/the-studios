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

- `generated` with `standalone: false`: the Sculta CLI returned success and wrote a GLB that passed structural inspection and the final-media gate.
- `generated` with `standalone: true`: the optional CLI was unavailable and the built-in backend created a basic box/sphere/cylinder GLB placeholder. This is useful for a first pipeline smoke test, not a finished high-poly model.
- `failed`, `timeout` or `incomplete`: no verified geometry output was produced or structural/final-media validation failed.

Inspect `geometry/3d_manifest.json`, including `standalone`, `standaloneKind`, `note` and `glb_validation`. Pass `--sculta-bin /path/to/sculta` when the CLI is not on PATH. `--timeout` accepts 1–1800 seconds.

## Example brief schema

The supplied [heavy-impact brief](../examples/creative-studio/heavy-impact.json) demonstrates the schema. It requires:
- `project`, `event_id` and `engine`;
- `geometry.code`: a valid Sculta-Pipe source script;
- `vfx`: an array of layer objects with `preset` and optional `name`, `frames`, `resolution`, `columns`, `fps`, `seed`, and `tint`;
- `sfx`: an array of layer objects with `preset` and optional `name`, `duration`, `sample_rate`, `seed`, `volume`, and `pitch`;
- optional `event` details such as trigger, onset and cooldown.

At least one VFX and one SFX layer are required. Names are normalized to safe output folder names. A maximum of 16 VFX and 16 SFX layers is enforced per event. **Important:** the current production-media policy makes ordinary short generated SFX impossible: the short preset renderer is capped at 20 seconds while the 50 MB mono WAV floor requires several minutes. Creative Studio preflights this and rejects the entire short-SFX package before generating assets. Do not lower the size floor, add silence or pad files. Use a genuinely long-form source when appropriate, or use Effects Pipeline to import human-created/licensed audio (imported human sources are exempt) and coordinate it with visual assets.

## Agent QA gates

- Confirm the GLB receipt exists. Read `geometry/3d_manifest.json`; distinguish a real Sculta CLI GLB from the basic `standalone: true` primitive placeholder.
- Inspect the model preview and open the GLB in a viewer when available.
- Inspect each VFX flipbook's alpha channel, dimensions and frame layout. Only energy, magic and portal presets are currently marked loopable.
- When a valid human-created/imported WAV is used in Effects Pipeline, audition it at matched level and verify duration/sample rate. Do not expect Creative Studio to generate compliant short final SFX under the current size policy.
- Confirm every asset appears in the manifest under the same event ID. Import the generated PNG/WAV files into the target engine and replace upload placeholders in `GameEvent.lua`.

These local studios produce actual source/texture/audio files and integration scaffolds, not full native game-engine projects or a live GPU particle simulation.

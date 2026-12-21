---
name: sculta-creative-studio
description: Create one complete game-event asset bundle using Sculta's 3D, VFX and SFX studios, with a shared event ID, model source/export, layered transparent VFX flipbooks, layered procedural WAV sounds and an asset manifest.
---

# Sculta Creative Studio

For any game asset or gameplay event request, coordinate all three studios rather than treating them as unrelated tools. Read `docs/agent-high-poly-assets.md`, `docs/agent-vfx-sfx-studios.md`, and `studios/three_d/README.md`.

## Required workflow

1. Turn the brief into a project name, event ID, target engine, model dimensions/units, VFX layers, SFX layers, timing and integration requirements.
2. Follow the [3D Studio Skill](../sculta-3d-studio/SKILL.md), write a Sculta-Pipe model script for the geometry and save it in the brief's `geometry.code`.
3. Choose multiple VFX layers where the visual needs separate flash, shockwave, smoke, particles or magic/energy. Configure tint, resolution, frames, seed and FPS.
4. Choose multiple SFX layers where the sound needs separate low body, transient, debris/air tail. Configure pitch, duration, volume, sample rate and seed.
5. Put all layers into one JSON brief and run:

```bash
python3 -m studios.creative_studio --brief event.json --output-dir output/event-name
```

6. Review `event_manifest.json`. Every generated output has a relative path, byte count and SHA-256 hash, all grouped under the same event ID.
7. Use strict geometry status: `generated` means the Sculta CLI successfully generated a non-empty GLB, `source_only` means only the source script was saved, and `failed`/`timeout` must be fixed before delivery.
8. Inspect visual outputs and listen to sounds before marking them final. Import textures/WAVs into the game engine, replace placeholder IDs, and wire event timing/cooldowns.
9. For Roblox, upload each WAV through Studio/Creator Dashboard and generate its modular Audio API route with [the SFX exporter](../../studios/sfx/ROBLOX_AUDIO_EXPORT.md). Use 2D AudioDeviceOutput for non-positional cues or a 3D AudioEmitter parented to a BasePart/Attachment for spatial cues. Generate UI particle wiring separately with [the UI particle exporter](../../studios/vfx/README.md). These are integration scaffolds; asset upload, permissions, attenuation, and runtime behavior require Studio verification.

## Output requirements

Deliver the geometry source plus GLB/preview/blueprint when the CLI is available, every VFX PNG and metadata manifest, every SFX WAV and metadata sidecar, the shared event manifest, and a concise QA report. Never claim a 3D model was generated when status is `source_only`.

## Preflight

Stop if the package requires generated SFX: the short-form SFX renderer cannot meet the per-file final-media floor, so generated audio is not a compliant final deliverable. Do not invoke it for a final combined package; treat SFX as a preview/starter that must be replaced with verified long-form audio before delivery.

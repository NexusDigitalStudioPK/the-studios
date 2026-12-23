---
name: sculta-vfx-studio
description: Generate procedural game VFX assets with Sculta's VFX Studio: transparent animated flipbook textures, effect manifests, layered bursts, fire, smoke, explosions, magic, energy, lightning, spark, muzzle_flash, heal, shield, poison, water_splash and dust.
---

# Sculta VFX Studio

Read `docs/agent-vfx-sfx-studios.md` and `studios/vfx/README.md` first.

Generate actual asset files:

```bash
python3 -m studios.vfx.vfx_studio generate --preset explosion --frames 16 --resolution 128 --columns 4 --fps 24 --seed 7 --engine generic --output-dir output/vfx/explosion
```

Presets: `fire`, `explosion`, `impact`, `smoke`, `energy`, `magic`, `portal`, `lightning`, `spark`, `muzzle_flash`, `heal`, `shield`, `poison`, `water_splash`, `dust`. The tool writes an RGBA flipbook PNG and `effect.json`; `--engine roblox` also writes an `EffectConfig.lua` scaffold. Target labels for Unity and Unreal provide integration-oriented settings, not native project files.

## Production rules

- Define gameplay purpose, trigger, timing, silhouette, palette, camera distance, loop/burst mode and performance target.
- Use multiple sheets for layered effects rather than overloading one sprite.
- Generate seed variations, inspect the outputs and verify dimensions/alpha/frame layout.
- Integrate and tune the emitter in the target engine.
- Never claim visual review or engine integration unless performed.

## Media size policy

A generated flipbook PNG is a starter texture, not a compliant final deliverable by itself. Raw pixel count does not predict compressed PNG size. Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Increase genuine resolution/detail and frame content before treating VFX output as final media. The universal VFX recipe compiler has a stricter 16-megapixel safety budget than the preset generator.

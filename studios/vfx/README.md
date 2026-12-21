# VFX Studio

Generate transparent animated sprite sheets and an effect manifest for an AI agent's game asset pipeline.

## Quickstart

```bash
python3 -m studios.vfx.vfx_studio generate \
  --preset explosion --frames 16 --resolution 128 --columns 4 \
  --fps 24 --seed 7 --engine roblox --output-dir output/vfx/explosion
```

Outputs: `explosion_flipbook.png` (transparent RGBA sprite sheet), `effect.json` (frame layout and emitter settings), and `EffectConfig.lua` when `--engine roblox` is selected. Replace the placeholder asset ID after upload.

Presets: `fire`, `explosion`, `impact`, `smoke`, `energy`, `magic`, `portal`, `lightning`, `spark`.

Engine labels: `generic`, `roblox`, `unity`, `unreal`. The manifest is an integration scaffold, not a native engine project file. Import the flipbook and map the settings to the target engine particle system.

## Agent workflow

1. Define purpose, trigger, duration, scale, camera distance, palette and loop/burst behavior.
2. Generate at least two deterministic seed variations and compare them visually.
3. Check alpha, frame order, grid layout and loop seam.
4. Integrate the PNG and tune spawn rate, lifetime, speed, size, orientation, lighting and blend in-engine.
5. For hero effects, combine layers (flash + shock ring + smoke + sparks) rather than overloading one sheet.


For combined geometry + effects + audio, use the [Creative Studio runner](../README.md) with a single event brief.

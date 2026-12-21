# Agent Runbook: VFX Studio and SFX Studio

Use the VFX and SFX studios when a task needs actual game-effect files, not only written descriptions. Both are local Python tools with no third-party Python dependencies. For a complete event that also needs 3D geometry, use the [unified Creative Studio](agent-creative-studio.md).

## VFX Studio

**Output:** transparent RGBA PNG flipbooks and an `effect.json` manifest. For Roblox, the generator also writes an `EffectConfig.lua` scaffold with a placeholder texture asset ID.

```bash
python3 -m studios.vfx.vfx_studio generate \
  --preset explosion --frames 16 --resolution 128 --columns 4 \
  --fps 24 --seed 7 --tint 255,180,110 --engine roblox --output-dir output/vfx/explosion
```

Presets: fire, explosion, impact, smoke, energy, magic, portal, lightning, spark. Use `--tint R,G,B` to create color variants. Only energy, magic and portal are marked loopable; one-shot effects are not falsely labelled as seamless loops.

Agent requirements:
1. Define gameplay purpose, trigger, duration, camera distance, scale, palette, readability, loop/burst behavior and performance budget.
2. Generate layers separately where appropriate (flash, shockwave, smoke, sparks and debris), then compose them in-engine.
3. Generate at least two seed variations and inspect the PNG. Do not claim visual QA unless an image viewer was used.
4. Confirm PNG dimensions, alpha channel, frame grid, frame count and loop metadata.
5. Import the texture and tune emitter lifetime, speed, spawn rate, orientation, lighting and blend in the target engine. The manifest/config is a scaffold, not a native engine project.

## SFX Studio

**Output:** actual mono 16-bit PCM WAV plus JSON metadata.

```bash
python3 -m studios.sfx.sfx_studio generate \
  --preset impact --sample-rate 44100 --seed 7 \
  --output-dir output/sfx/impact
```

Presets: laser, explosion, impact, whoosh, magic, powerup, pickup, footstep, electric. Use `--pitch` (0.25–4.0) and `--volume` to shape sound variants.

Agent requirements:
1. Define event, perceived material/weight, distance, duration, pitch envelope, intensity and one-shot/loop behavior.
2. Create layered variants (low boom, transient crack, debris, tail) when one preset sounds flat.
3. Generate multiple seeds and listen to the WAV. Do not claim listening/quality checks unless playback or waveform inspection actually happened.
4. Verify sample rate/duration/headroom and keep source WAV separate from compressed runtime copies.
5. Integrate in the target engine and set volume, spatialization/rolloff, cooldown and concurrency in-engine.

### Roblox Audio API export

Roblox recommends its modular audio objects for new dynamic audio workflows rather than the legacy Sound/SoundGroup/SoundEffect approach. After uploading a WAV you have rights to use and obtaining an asset ID, generate a Luau wiring scaffold:

```bash
# 2D, non-positional audio: AudioPlayer -> Wire -> AudioDeviceOutput
python3 -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 2d --output output/sfx/RobloxAudio.lua

# 3D positional audio: AudioPlayer -> Wire -> AudioEmitter
python3 -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 3d --output output/sfx/RobloxSpatialAudio.lua
```

For 2D audio, pass a suitable container such as SoundService as the factory parent. For 3D audio, pass a BasePart or Attachment; the emitter uses that instance's world position. Configure distance/angle attenuation in Studio. The scaffold does not upload audio, grant permissions, or verify runtime playback. Validate the asset's privacy permissions for the target experience and test in Studio.

## Combined VFX/SFX event authoring

Author visual and audio cues together but export them separately. Example: a heavy impact may include an impact ring + flash + sparks and a low boom + transient crack. Align event onset, duration and cooldown. Record all files against one shared event ID in the game's own asset manifest.

Keep these studios outside the Rust geometry kernel. VFX generates textures/manifests; it is not a GPU particle simulator. SFX synthesizes procedural short sounds; it is not recorded Foley, voice, or music. Memory, CPU, pixel/sample budgets and game-engine constraints still apply.

## Official Roblox references

- [Audio objects](https://create.roblox.com/docs/audio/objects)
- [AudioPlayer](https://create.roblox.com/docs/reference/engine/classes/AudioPlayer)
- [AudioEmitter](https://create.roblox.com/docs/reference/engine/classes/AudioEmitter)
- [AudioDeviceOutput](https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput)
- [Wire](https://create.roblox.com/docs/reference/engine/classes/Wire)
- [Audio asset requirements and permissions](https://create.roblox.com/docs/audio/assets)


## Specialist skill routes

For detailed VFX/flipbook work load `skills/roblox-custom-vfx/SKILL.md`, `skills/roblox-ai-vfx-effect-forge/SKILL.md`, `skills/roblox-sprite-art-director/SKILL.md` and `skills/roblox-vfx-qa-engineer/SKILL.md` as needed. For sound load `skills/roblox-sfx-designer/SKILL.md` and `skills/roblox-audio-cinematic-director/SKILL.md`. For a combined 3D/VFX/SFX event load the relevant `boss-defeat`, `chest-reward-reveal`, `spellcraft-game-feel` or `dash-game-feel` specialist with Creative Studio/Effects Pipeline. See `skills/STUDIO-ROUTER.md` for the complete mapping.

---
name: sculta-sfx-studio
description: Create procedural game sound effects as actual WAV assets with Sculta's SFX Studio, including impacts, explosions, lasers, whooshes, magic, powerups, pickups, footsteps, electricity, shield hits, coins, sword slashes, ricochets, poison, water splashes, heals, gunshots and UI confirmations; export Roblox's modern Audio API wiring.
---

# Sculta SFX Studio

Read `docs/agent-vfx-sfx-studios.md` and `studios/sfx/README.md` first.

Generate a real PCM audio file:

```bash
python3 -m studios.sfx.sfx_studio generate --preset impact --sample-rate 44100 --seed 7 --output-dir output/sfx/impact
```

Presets: `laser`, `explosion`, `impact`, `whoosh`, `magic`, `powerup`, `pickup`, `footstep`, `electric`, `shield_hit`, `coin`, `sword_slash`, `ricochet`, `poison`, `water_splash`, `heal`, `gunshot`, `ui_confirm`.

The tool writes a mono 16-bit PCM `.wav` and a JSON metadata sidecar. Set `--duration`, `--volume`, `--sample-rate` and `--seed` to create variations.

## Roblox integration

For Roblox targets, upload the WAV through Studio's Asset Manager or Creator Dashboard after confirming you own or have permission to use it. Use the approved audio asset ID to generate native modular Audio API wiring:

```bash
# Non-positional UI/music/global feedback (pass SoundService as parent at runtime)
python3 -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 2d --output output/sfx/RobloxAudio.lua

# Positional audio (pass a BasePart or Attachment as parent at runtime)
python3 -m studios.sfx.roblox_audio_export --asset-id 123456 --mode 3d --output output/sfx/RobloxSpatialAudio.lua
```

The exporter creates an `AudioPlayer`, a `Wire`, and either an `AudioDeviceOutput` (2D) or `AudioEmitter` (3D). It does not upload the WAV, grant asset permissions, or validate Studio runtime behavior. Configure spatial attenuation and test playback in Studio. Prefer this modern Audio API over legacy `Sound`/`SoundGroup` patterns.

## Production rules

- Define event purpose, material/weight, distance, timing, pitch, intensity and loop/one-shot behavior.
- Layer transient, body and tail components for richer signature sounds.
- Generate variations, listen and select the strongest. Verify duration, sample rate and headroom.
- Integrate volume, spatial falloff and concurrency in the target engine.
- Do not claim to have listened to a sound if it was only generated.
- Never claim an audio asset is uploaded or usable in an experience until Roblox permissions and runtime playback are verified.

## Final-media floor

No minimum file size is enforced by default. Short SFX presets (under 20
seconds) generate successfully but may not meet Roblox Studio upload limits
(20 MB per asset, 7 minutes of audio) for final delivery. Use
`studios.media_policy.check_roblox_compatibility()` to verify outputs before
importing into Roblox Studio. Use verified long-form audio for production SFX
delivery. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor
if your pipeline requires it; `SCULTA_STUDIOS_DEV_MODE=1` bypasses any
configured floor for development and preview workflows.

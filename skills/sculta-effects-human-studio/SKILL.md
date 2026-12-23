---
name: sculta-effects-human-studio
description: Human artist workflow for Sculta Effects Studio: VFX/SFX timeline, source-file imports, preview, audition, review and large project exports.
---

# Sculta Effects Studio — human artist workflow

Start the browser editor from the repository root:

    python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765

Open `http://127.0.0.1:8765`. This browser panel and the Effects MCP read/write the same persistent project folders; an agent does not get a separate asset database.

## Artist workflow

1. Create a project and select Roblox, Unity, Unreal, Godot, web or generic; select Preview, Game, High or Cinematic quality.
2. Start from a gameplay-event template, or add your own VFX/SFX layers.
3. Import human-created PNG/APNG/TGA/EXR, image/video, WAV/OGG/FLAC/MP3/M4A, Blender/FBX/GLB/OBJ, USD/VDB or Roblox project assets. Files stream to disk and retain their original bytes and SHA-256. Visual/audio imports automatically become editable timeline layers; geometry/source/reference files remain in the library until used.
4. Arrange timing, edit parameters and select a preset or paste a custom `sculta.vfx/1` / `sculta.sfx/1` recipe. Keep an editable recipe and a named source layer for every important result.
5. Render both categories. Inspect the VFX atlas at native/thumbnail scale; listen to individual SFX layers and the full event mixdown. Compare changes after edits; old renders are marked stale.
6. Record independent human visual and audio review decisions. Both must be approved before the project is marked fully approved.
7. Export a ZIP64 project pack for sharing with your team or moving into the target engine.

## Quality profiles and scale

- Preview: fast iteration.
- Game: general-purpose interactive assets.
- High: larger textures/sample rates.
- Cinematic: 1024px VFX tile, 24 frames at 30 FPS, 48 kHz audio profile. The individual atlas still observes the 32-megapixel budget.

Default project storage is 4 GiB; each upload defaults to a 2 GiB cap. Configure with `SCULTA_EFFECTS_MAX_PROJECT_BYTES` and `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`. These are storage limits, not a request to artificially inflate small effects. Large packages should be naturally large because they contain real high-resolution sources, sequences, masters, stems and project data.

## Review standards

Read `docs/effects-quality-standard.md`. A generated asset is a draft until actual visual inspection and matched-level audio audition happen. Do not approve an effect on behalf of a human.


## Media size policy

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor if your pipeline requires it.

Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX.

Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files to satisfy a size floor. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again.

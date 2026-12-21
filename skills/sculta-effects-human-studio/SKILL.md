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


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.

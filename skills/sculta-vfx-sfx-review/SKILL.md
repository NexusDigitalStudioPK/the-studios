---
name: sculta-vfx-sfx-review
description: Inspect VFX PNG atlases, rendered event shots and SFX mixes with Sculta's review MCP, identify specific defects, patch narrowly, compare revisions and preserve evidence.
---

# Sculta VFX/SFX Review Loop

Run from the repository root:

    python3 -m studios.review.mcp_server

Requires Python 3.10+ and FFmpeg/FFprobe for render/audio/video analysis. Review tools are workspace-confined and do not execute arbitrary shell commands from the plan.

## Asset review sequence

1. **Lint:** plan_lint on a declarative compositing plan; resolve unsafe paths, invalid ranges, overlaps, missing assets and safe-zone violations.
2. **Inspect VFX source:** inspect_texture on each PNG atlas and preview. Check dimensions/alpha and visually inspect the returned image at native/thumbnail scale. Read the generator quality_report.json for frame coverage, edge coverage, temporal delta and loop seam.
3. **Inspect SFX source:** inspect_audio on master and important stems. Record integrated loudness (when FFmpeg provides it), true/sample peak, RMS, clipping, silence windows and transient timestamps.
4. **Listen:** use an actual audio player/DAW/target engine to audition master and stems at matched perceived level. Review MCP telemetry does not play or judge sound.
5. **Compose proxy:** render_draft for the gameplay shot if the real source video/assets are available.
6. **Inspect proxy:** inspect_sheet and frame_at; check camera read, layering, alignment, edge flicker and timing.
7. **Critique:** log up to five concrete issues with frame/time, image region, metric or audible observation. Do not write generic “make it better”.
8. **Patch narrowly:** change only the responsible layer/parameter; keep seed and unrelated parameters fixed.
9. **Compare:** compare_renders for picture; compare_audio for telemetry. Matched-level human A/B listening remains mandatory.
10. **Final:** render_final only after review gates are approved. Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Five immutable revisions maximum per project.

## Available tools

- plan_lint: validate a safe render plan.
- inspect_texture: preview PNG flipbooks and report dimensions/alpha channel.
- inspect_sheet: create a timestamped contact sheet from video.
- inspect_audio: loudness, peak, silence and transient telemetry.
- compare_audio: before/after audio metrics; not listening approval.
- render_draft: 480p/15fps proxy and revision record.
- frame_at: frame extraction and optional crop.
- compare_renders: before/after/difference image and media deltas.
- render_final: deterministic full-quality composited video.

## Plan format

    {
      "input_video": "assets/source/impact-shot.mp4",
      "start": 0,
      "end": 4.5,
      "audio": [
        {"path": "output/sfx/impact/sound.wav", "start": 0.12, "volume": 0.9}
      ],
      "overlays": [
        {"path": "output/vfx/flash/flash.png", "start": 0, "end": 0.25,
         "x": "(W-w)/2", "y": "(H-h)/2"}
      ]
    }

Animated atlas playback and engine particle systems must be tested in the target engine. This compositing review tool does not replace real engine QA. If no source video exists, review the individual PNG atlas directly and leave the final gameplay-composite gate open.

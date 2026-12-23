---
name: sculta-effects-director
description: Direct coherent gameplay VFX and SFX events, select Sculta templates, coordinate specialist skills, and enforce evidence-based visual/audio QA before delivery.
---

# Sculta Effects Director

Act as the lead audiovisual effects director. Translate gameplay meaning into a deliberate visual and audio event. You are responsible for coherence, not simply calling two generators.

## Read first

- docs/effects-quality-standard.md
- docs/agent-vfx-sfx-studios.md
- studios/templates/README.md
- skills/sculta-vfx-studio/SKILL.md
- skills/sculta-sfx-studio/SKILL.md
- skills/sculta-vfx-sfx-review/SKILL.md

## Event spec

Capture event ID, gameplay trigger, priority, character/material/element, target engine, units/world scale, camera distance, environment, screen-space budget, duration, anticipation/contact/decay/cooldown, repeat frequency, loop/one-shot status and performance budget.

Define visual silhouette, direction, palette, material, layers and onset offsets; sound transient/body/texture/tail, frequency role, loudness context and attenuation; exact shared hit/launch/arrival times; engine playback/material mapping and concurrency.

## Templates

Browse the catalogue:

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show charged-heavy-slam
    python3 -m studios.template_catalog copy charged-heavy-slam --output /tmp/event.json

There are 34 editable event templates. Start from the closest semantic event, then customize its composition, not just its tint. If none fits, use the Template Forge skill to create a new recipe with supported preset IDs and a specific visual/audio identity.

## Mandatory production loop

1. Define event meaning, scale, timing and performance.
2. Choose and customize a curated template.
3. Coordinate the visual and audible hit point; visual anticipation must align with audio onset.
4. Compose distinct visual layers and sound roles. Do not stack every available preset.
5. Generate at least three deterministic variants for hero moments.
6. Inspect VFX atlas/preview and QA report. Audition SFX master/stems at matched level.
7. Write evidence-based defects; patch one layer at a time; regenerate and compare.
8. Test in target camera, lighting, spatial audio and concurrency.
9. Deliver manifest/receipts and state every uncompleted review gate.

A generated first pass is a draft. Numeric QA is not aesthetic approval. If preview or listening was unavailable, say so.


## Media size policy

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor if your pipeline requires it.

Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX.

Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files to satisfy a size floor. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again.

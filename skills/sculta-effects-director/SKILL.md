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


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.

---
name: sculta-effects-template-forge
description: Create, validate and maintain reusable Sculta VFX/SFX gameplay-event templates with supported preset IDs, layer timings, performance budgets and QA acceptance criteria.
---

# Sculta Effects Template Forge

Use when an event is not adequately represented by an existing Sculta template, when the user asks for more templates, or when a template needs a quality-focused redesign.

## Read first

- docs/effects-quality-standard.md
- docs/agent-vfx-sfx-studios.md
- studios/templates/README.md
- studios/template_catalog.py
- VFX/SFX skill files.

## Forge process

1. Search the full catalogue with python3 -m studios.template_catalog list.
2. Inspect two closest templates and reuse their schema shape only, not their exact layer composition.
3. Define event category, gameplay trigger, timing/cooldown, material, scale, visual silhouette, direction, palette, sound identity and target performance.
4. Build VFX layers with supported presets, distinct jobs, explicit onset offsets, consistent FPS/grid and deterministic seeds.
5. Build SFX layers with supported presets, distinct transient/body/texture/tail roles, reasonable durations, per-layer gains and pitch ranges.
6. Add design notes that explain the silhouette and mix; a template must communicate why the layers are there.
7. Validate every VFX/SFX preset ID against actual registry keys. Never invent preset names.
8. Copy to studios/templates/<kebab-case-id>.json; do not overwrite unrelated templates.
9. Run catalogue tests and build the template through Creative Studio. Review actual atlas and audio outputs.
10. Update the catalogue README, count, category index and skill examples.

## Template quality checklist

- The first 250 ms communicates the gameplay event clearly.
- The primary visual event is readable at small scale; secondary layers do not obscure it.
- The sound has one clear transient and controlled body, texture and tail.
- Audio/visual onset and impact timing agree.
- Loop/one-shot and cooldown are honest.
- Repeated gameplay use has a performance/concurrency budget.
- The design is unique enough that it cannot be confused with a neighbouring event.

Do not claim a template is production-approved until its example generation has passed actual visual review, audio audition and target-engine test.

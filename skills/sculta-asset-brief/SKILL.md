---
name: sculta-asset-brief
description: Turn a vague game asset, prop, VFX, SFX or gameplay-event request into a measurable Sculta production brief. Use before generation when requirements, scale, target engine, style, performance or acceptance criteria are missing; do not use to operate generators or review finished assets.
---

# Sculta Asset Brief

Convert the user's intent into a compact brief that downstream Sculta skills and tools can execute without guessing. Do not invent creative requirements that materially change the request.

## Intake workflow

1. Identify deliverable type: 3D asset, sculpt/texture, VFX, SFX, combined gameplay event, or engine handoff.
2. Extract explicit constraints: reference files, style, dimensions/units, platform, target engine, camera distance, animation/timing, file formats, performance budget, deadline and any size/delivery policy.
3. Separate facts from assumptions. Preserve user-provided names, references and constraints exactly. Mark inferred values as proposed defaults.
4. Ask only for the most consequential missing detail. If the user wants speed, state a conservative assumption and proceed only where safe.
5. Define the asset's purpose in game: gameplay read, visual hierarchy, player feedback, world-building, or UI.
6. Set measurable acceptance criteria appropriate to the asset. Do not turn aesthetic preferences into fake numeric guarantees.
7. Route the completed brief to the narrowest production skill(s).

## Brief template

```yaml
request:
  title: ""
  deliverable: "3d | vfx | sfx | combined | engine-handoff"
  gameplay_purpose: ""
  references: []
  user_constraints: []
  assumptions: []
target:
  engine: "unknown"
  platform: "unknown"
  units: "unknown"
  camera_distance: "unknown"
style:
  direction: ""
  silhouette_or_identity: ""
  palette_material: ""
production:
  duration_seconds: null
  loop: "unknown"
  quality_profile: "preview"
  performance_budget: "unknown"
outputs:
  formats: []
  source_required: true
  final_assets: []
acceptance:
  measurable_checks: []
  human_review: ["visual"]
  engine_test_required: true
risks:
  capability_gaps: []
  unresolved_questions: []
```

## Decision rules

- Do not select maximum quality by default; create a preview first when the workflow supports it.
- Do not request 3D dimensions for a purely visual effect unless scale/world placement requires them.
- For VFX/SFX events, capture a common event ID, trigger, anticipation/contact/tail timing and repeat/concurrency expectations.
- For audio, capture mono/stereo, sample rate, target playback context and whether the user needs a short effect or sustained sound.
- For 3D, capture units, dimensions, component breakdown, triangle/LOD/collision requirements and whether textures are actually required.
- Ask for a reference image only when visual fidelity depends on it; do not block an original concept on optional references.
- Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Never pad or duplicate content. If the requested asset type cannot currently meet a configured floor, disclose the blocker before promising final delivery.

## Handoff

Return the brief with assumptions clearly labeled, unresolved questions limited to blockers, and the exact specialist skill(s) to load next. A brief is not proof that an asset has been generated or validated.

# Foliage and Environment LOD Plan

## Biome rules

- Biome ID / version:
- Random seed:
- Bounds / generation chunk:
- Allowed surface materials:
- Min/max elevation:
- Minimum surface normal Y (slope threshold):
- Shoreline / cliff / route exclusions:
- Player spawn / objective clearance:
- No-plant sightlines:
- Wind exposure:
- Regeneration policy:

## Asset set

| Asset ID | Role (hero/filler/ground cover) | Mesh/texture owner | Size range | LOD/RenderFidelity | Collision/query | Shadow casting | Streaming chunk |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

## Density and placement controls

- Target counts per chunk:
- Minimum spacing:
- Cluster size / cluster spacing:
- Height and slope constraints:
- Material allow-list:
- Rotation range:
- Scale range:
- Deterministic seed:
- Maximum generation attempts:
- Reproducibility check (same seed/config produces same placements):
- Manual hero-prop overrides:

## Runtime and performance

- Generation location (offline / Studio tool / bounded runtime):
- Chunk size:
- Max placements per batch:
- Streaming settings:
- LOD transition:
- Low-end fallback density:
- Active shadow casters:
- Transparent foliage layers:
- Worst-case camera view:
- MicroProfiler baseline/result:
- Memory/texture streaming observations:

## QA

- [ ] No foliage blocks player navigation unexpectedly.
- [ ] No unintended collision/touch/query events.
- [ ] No vegetation appears on near-vertical cliffs or inside water.
- [ ] Seeded output is reproducible.
- [ ] No visible repetition/stamping from normal player routes.
- [ ] Low/high graphics quality reviewed.
- [ ] Fast camera pans show no mass pop-in or overdraw spike.
- [ ] Spawn, objective, enemy and combat sightlines remain clear.
- [ ] Same-device performance comparison is recorded.

## Sign-off

- Exact changed paths:
- Preview evidence:
- Known LOD/streaming tradeoffs:
- Status: PASS / FAIL / BLOCKED / NOT RUN

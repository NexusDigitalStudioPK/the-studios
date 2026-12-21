# Procedural Content Generation Specification

## Content purpose and boundaries
- Content layer (bits/assets / rooms / spaces / encounters / systems / scenarios):
- Player purpose and intended decisions:
- Terrain Builder / Level Design / World Architect boundaries:
- Edit-time or runtime:
- Server, per-session or per-player:

## Generator identity
- Generator name:
- Generator version/source revision:
- Seed:
- Derived sub-seed scheme:
- Parameter schema and defaults:
- Asset catalog/version:
- Reproduction limitations:

## Generation method
- Constructive / graph-first / curated chunks / constraint-search / ProceduralModel:
- Why this method fits:
- Output container and ownership:
- Known-valid fallback:
- Retry/candidate bounds:
- Cancellation/timeout/yield strategy:

## Hard constraints
- Spawn and objective connectivity:
- Room adjacency and route reachability:
- Collision, clearance and traversal:
- Team/co-op fairness:
- Reward access and exploit boundaries:
- Asset rights/provenance:
- Instance/render/physics/memory budget:

## Evaluation matrix
| Seed | Parameters | Hard constraints | Quality review | Diversity | Controllability | Runtime cost | Notes |
|---|---|---|---|---|---|---|---|
| | | | | | | | |

- Representative seed-suite size:
- Random holdout seed-suite size:
- Generation failure rate:
- Human playtest scenarios:
- Device/server measurements:
- Known limitations:

## Safety, rollback and delivery
- Existing content preserved:
- Scoped container:
- Backup/checkpoint:
- Rollback:
- Studio read-back:
- Tests run / NOT RUN / BLOCKED:
- Saved or published (never conflate):

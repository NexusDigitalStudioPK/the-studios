# Terrain Builder — Working Template

> Optional worksheet. Fill observed facts; do not invent measurements or treat this template as permission to edit or publish.

## 1. Request and ownership
- Project / experience:
- Target place / environment:
- Request owner:
- Implementer:
- Related specialists:
- Budget: $0 / 0 Robux unless owner changes it
- Approval boundaries:

## 2. Current state — evidence only
| Item | Observed value | Evidence / path | Evidence label | Unknowns |
|---|---|---|---|---|
| Current behavior | | | | |
| Existing implementation | | | | |
| Dependencies | | | | |
| Target devices / player load | | | | |

## 3. Goal and acceptance
- Player-facing outcome:
- In scope:
- Out of scope:
- Acceptance checks:
- Regression risks:

## 4. Domain design
Terrain is visual form and gameplay geometry. Establish broad landforms before detail and preserve traversal.

### Inspection checklist
- [ ] Inspect terrain volumes/materials, region boundaries, routes, spawns, water, collision, streaming and checkpoint

### Implementation sequence
1. Define purpose, bounds, heights, materials and transition plan.
2. Create a representative patch; check scale, collision and performance.
3. Sculpt major landforms and route elevation before detail.
4. Blend materials and keep traversal surfaces readable.
5. Test physics, water, visibility, streaming and mobile performance.
6. Save checkpoint and report exact region before broad edits.

### Invariants
- Do not replace whole Terrain without approval and backup.
- Do not hide pickups, hazards or silhouettes.
- Check collision/navigation, not editor camera alone.

## 5. Failure and edge-case review
- [ ] Terrain deletion
- [ ] Hidden hazards
- [ ] Non-traversable slopes
- [ ] Noisy materials
- [ ] Streaming gaps and excessive decoration
- [ ] Duplicate request / repeated execution
- [ ] Disconnect, rejoin or respawn where relevant
- [ ] Invalid, stale or missing data
- [ ] Device, latency or scale edge case
- [ ] Cleanup, rollback and recovery behavior

## 6. Verification record
| Check | Expected | Actual | Evidence | Status |
|---|---|---|---|---|
| Static/schema validation | | | | NOT RUN |
| Normal flow | | | | NOT RUN |
| Negative/abuse flow | | | | NOT RUN |
| Multiplayer/rejoin | | | | NOT RUN |
| Target device/performance | | | | NOT RUN |
| Regression | | | | NOT RUN |

Use PASS, FAIL, BLOCKED or NOT RUN. Explain BLOCKED. Repository tests do not substitute for Studio playtests.

## 7. Rollout and rollback
- Changed paths / instances:
- Data compatibility impact:
- Feature flag / staged rollout:
- Rollback trigger:
- Rollback steps:
- Owner approval required:
- Save state:
- Publish state: NOT PUBLISHED unless authorized

## 8. Completion report
Region is scoped; routes playable; transitions coherent; collision/streaming/performance checked; rollback exists.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

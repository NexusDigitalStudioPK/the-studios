# Sprite and Flipbook Art Director — Working Template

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
Art direction, timing and atlas structure are one deliverable. Maintain stable silhouette and motion readability.

### Inspection checklist
- [ ] Confirm target size, frame count, atlas constraints, transparency, pivot, order, texture budget, camera distance and usage

### Implementation sequence
1. Write subject, motion arc, palette, frame count, dimensions and display use.
2. Storyboard and validate consistency before atlas packing.
3. Use equal cells, predictable order, transparency and clean crop.
4. Document frame rate, loop/hold, pivot, blend and import settings.
5. Preview in Roblox at actual size/speed; check aliasing, blur and pacing.
6. Deliver source, atlas and QA report; retain editable source.

### Invariants
- Do not use copyrighted characters or unlicensed references.
- Avoid high-frequency flashing; offer reduced-motion/static alternatives.
- Inspect imported frame boundaries.

## 5. Failure and edge-case review
- [ ] Frame drift
- [ ] Cropped particles
- [ ] Uneven pacing
- [ ] Halos
- [ ] Shimmer
- [ ] Unreadable sprites and atlas memory waste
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
Frames align and loop as specified; pivot/settings documented; runtime preview readable; rights/source tracked.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

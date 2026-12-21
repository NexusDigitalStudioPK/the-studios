# Character and Creature Artist — Working Template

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
Silhouette, readability and movement precede micro-detail. Build clean pivots, named attachments and predictable collision.

### Inspection checklist
- [ ] Check target rig, proportions, animation needs, attachments, collision, mesh/material budgets, art direction and import constraints

### Implementation sequence
1. Write brief for role, personality, silhouette, scale, movement and distance readability.
2. Block out proportions and compare with avatars and environment.
3. Plan rig, joints, pivots, attachments, collision proxy and animation range.
4. Build materials/detail within rendering and memory budgets.
5. Export with axis/scale convention and import to test place before replacement.
6. Validate idle, walk, jump, attack, emotes, accessories and distance.

### Invariants
- Do not overwrite working rigs/assets without approval and backup.
- Avoid detail invisible at gameplay camera distance.
- Separate visual model from authoritative hitboxes.

## 5. Failure and edge-case review
- [ ] Wrong scale
- [ ] Broken joints
- [ ] Bad pivots
- [ ] Expensive materials
- [ ] Clipping and weak motion readability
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
Asset imports correctly; rig/attachments match; animations pass; collision, budget and rights are reviewed.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

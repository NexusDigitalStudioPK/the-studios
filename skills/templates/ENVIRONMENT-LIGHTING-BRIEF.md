# Environment Lighting Artist — Working Template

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
Build a readable palette and hierarchy between foreground, objectives, threats and background. Mood supports play.

### Inspection checklist
- [ ] Record current Lighting, effects, time-of-day, exposure, materials, player visibility, device tier and scripts changing lighting

### Implementation sequence
1. Capture baseline and record current Lighting properties and scripts.
2. Define art references, mood, palette and readability criteria.
3. Prototype isolated or reversible changes before global edits.
4. Review dark corners, bright surfaces, VFX, UI contrast and silhouettes.
5. Profile target devices and check exposure, flicker and transitions.
6. Apply approved scoped changes and provide rollback details.

### Invariants
- Do not overwrite global Lighting blindly.
- Never obscure critical information with dark or flashing effects.
- Maintain contrast and non-color cues.

## 5. Failure and edge-case review
- [ ] Washed-out scenes
- [ ] Crushed shadows
- [ ] Bloom overload
- [ ] Script conflicts
- [ ] Flashing and low mobile visibility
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
Art direction is consistent, gameplay remains readable, device checks pass and changes are reversible.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

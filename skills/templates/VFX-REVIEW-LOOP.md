# VFX Quality Assurance Engineer — Working Template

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
Use Generate, Inspect, Critique, Patch, Re-render. Score readability, timing, silhouette, contrast, impact, cleanup and cost separately.

### Inspection checklist
- [ ] Inspect real trigger, camera distance, brightness, target hardware and player count
- [ ] Capture baseline and record particle/light/trail counts and lifetimes

### Implementation sequence
1. Define gameplay message, emotion, timing and view distance.
2. Render baseline with fixed camera, lighting, timing and scenario where possible.
3. Score shape, contrast, anticipation, impact, recovery and style consistency.
4. Patch highest-impact defects in emitters, timing, color, size, texture or layering.
5. Re-render identically and compare side by side; reject spectacle that harms clarity.
6. Run cleanup, reduced-motion and low-end checks; record remaining limits.

### Invariants
- Effects communicate gameplay, not just particles.
- Cap lifetimes and clean emitters, attachments, connections and instances.
- Client VFX cannot prove hits or rewards.

## 5. Failure and edge-case review
- [ ] Particle spam
- [ ] Muddy silhouettes
- [ ] Mismatched style
- [ ] Overdraw
- [ ] Orphaned emitters and camera-distance failure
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
Effect message is clear, renders are comparable, priority defects resolved and lifecycle/performance checks pass.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

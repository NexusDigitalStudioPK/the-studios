# Sound Effects Designer — Working Template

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
Sound communicates state and impact. Prioritize gameplay-critical, UI, ambience and cosmetic cues; preserve mix headroom.

### Inspection checklist
- [ ] Inventory assets, rights, audio graph, priorities, spatial settings, overlap, volume controls and device output

### Implementation sequence
1. Create cues tied to player actions and authoritative transitions.
2. Verify rights and distinguish original, licensed and placeholder audio.
3. Choose spatial presentation, priority, rolloff, variation and concurrency limits.
4. Use currently supported Roblox audio objects; consult research before migration.
5. Balance loudness and frequency conflicts; test repeated cues with ambience.
6. Test volume settings, low-end devices, respawn cleanup and non-audio alternatives.

### Invariants
- Do not use unlicensed audio or imitate protected recordings.
- Audio is not the only warning/objective signal.
- Avoid clipping, jumps and high-frequency spam.

## 5. Failure and edge-case review
- [ ] Clipping
- [ ] Frequency masking
- [ ] Cue fatigue
- [ ] Spatial leaks
- [ ] Rights issues and inaccessible audio-only feedback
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
Cue purpose/rights documented; overlap mix is clear; controls work; cleanup and non-audio alternatives verified.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

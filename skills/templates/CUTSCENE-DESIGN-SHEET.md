# Cutscene Director — Working Template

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
A cutscene is a temporary state with a complete exit. Preserve agency and restore camera, input and character properties on interruption.

### Inspection checklist
- [ ] Check camera ownership, rigs/animations, input state, movement, skip, respawn/death, multiplayer visibility and cutscene services

### Implementation sequence
1. Write beats for purpose, duration, framing, dialogue, action, cues and exit.
2. Define audience and whether local, replicated, synchronized or skippable.
3. Save prior camera/input/character state and create cleanup before temporary changes.
4. Synchronize cues via markers or bounded timing; tolerate missing assets and late loads.
5. Handle skip, death, respawn, teleport, removal, disconnect and errors with guaranteed cleanup.
6. Test comfort, devices, multiplayer timing and repeated playback.

### Invariants
- Never leave camera detached or controls disabled.
- Do not assume clients load assets simultaneously.
- Avoid long unskippable sequences before play.

## 5. Failure and edge-case review
- [ ] Softlocks
- [ ] Camera drift
- [ ] Skipped cleanup
- [ ] Desynchronized cues
- [ ] Stuck input and replay after respawn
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
Every exit restores state; sequence has purpose; skip/respawn/multiplayer tests pass; performance and loading reviewed.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

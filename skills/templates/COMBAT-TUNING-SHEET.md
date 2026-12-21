# Combat Systems Engineer — Working Template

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
Represent attacks as state machines. Server validates eligibility and resolves outcomes. Separate visual impact from authoritative hit confirmation.

### Inspection checklist
- [ ] Trace attack input, ability state, animation markers, server validation, hit resolution, health, respawn, team rules and presentation

### Implementation sequence
1. Specify startup, active frames, recovery, range, filters, cooldown, interrupts and cancellation.
2. Choose hit detection and document sampling, collision groups and latency limits.
3. Resolve damage on server with team, safe-zone, invulnerability and ownership checks.
4. Use animation markers for presentation only.
5. Test misses, duplicate hits, invalid states, latency and multiple targets.
6. Playtest duels and group fights across devices; tune readability and counterplay.

### Invariants
- Client may predict cosmetics but cannot declare hits or set health.
- Prevent duplicate damage from overlap frames, replay and duplicate listeners.
- Respawn, stun, death and disconnect cancel tasks and connections.

## 5. Failure and edge-case review
- [ ] Hitbox abuse
- [ ] Damage stacking
- [ ] Desync
- [ ] Spawn camping
- [ ] Infinite stun and unreadable effects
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
Server owns outcomes; attack windows and counterplay are defined; abuse tests pass; multiplayer feedback is readable.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

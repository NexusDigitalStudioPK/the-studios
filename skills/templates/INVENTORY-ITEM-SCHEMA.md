# Inventory Systems Engineer — Working Template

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
Separate immutable item definitions from per-player instances. Server owns identity, quantity, ownership and transfer; UI reflects confirmed state.

### Inspection checklist
- [ ] Find authoritative schema, persistence adapter, item definitions, unique IDs, equip slots, UI cache, trading, purchases and duplication protections

### Implementation sequence
1. Define item identity, stack rules, metadata, rarity, capacity, slots and schema.
2. Specify acquire, consume, split, merge, equip, craft, drop and transfer transitions.
3. Use recoverable transactions for cross-player trades and make operations idempotent.
4. Validate capacity, ownership, prerequisites and destination before mutation.
5. Recover from disconnect, crash, duplicate request and partial persistence failure.
6. Test no-duplication, nonnegative quantities, ownership and transfer conservation.

### Invariants
- Never trust client inventory, price, rarity, quantity or ownership.
- UI state cannot grant stats or entitlements.
- Do not enable trading before atomic transfer and rollback tests pass.

## 5. Failure and edge-case review
- [ ] Duplication
- [ ] Double spend
- [ ] Stale equip state
- [ ] Stack math errors
- [ ] Split-brain transactions and malformed metadata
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
Transitions validate server-side, ownership persists, conservation passes failure tests, and trading is gated safely.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

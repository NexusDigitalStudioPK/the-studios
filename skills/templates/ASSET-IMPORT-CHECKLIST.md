# Asset Pipeline Engineer — Working Template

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
Every asset is traceable from source to instance. Make imports deterministic and keep originals separate from exports.

### Inspection checklist
- [ ] Inventory sources, creator/license data, formats, scale, pivots, collision, textures, naming, duplicates and asset IDs

### Implementation sequence
1. Create asset register with creator, source, license, permission, version and intended use.
2. Define naming, folders, units, axis, pivot, texture, collision and animation rules.
3. Automate non-destructive preflight for format, size, missing files and duplicate names.
4. Import a sample and compare scale, material, collision and runtime cost.
5. Review visual quality, rights, memory/render budgets and devices.
6. Package approved assets with provenance and rollback metadata.

### Invariants
- Never invent IDs, rights or permissions.
- Do not use paid/restricted assets under zero-budget default without approval.
- Keep originals separate from exports.

## 5. Failure and edge-case review
- [ ] License violations
- [ ] Missing files
- [ ] Wrong scale
- [ ] Texture bloat
- [ ] Broken references and silent replacement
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
Shipped assets have provenance; import is repeatable; device cost is reviewed; source and exports are recoverable.
- Implemented:
- Read-back performed:
- Tests run:
- Tests not run:
- Known risks:
- Remaining decisions:
- Cost: $0 / 0 Robux

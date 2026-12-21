# Layered VFX Multi-Angle and Performance Review

| Scenario | Silhouette | Depth/parallax | Alpha sorting | Clipping | Gameplay readability | Performance evidence | Pass / Fail / Not Run | Notes |
|---|---|---|---|---|---|---|---|---|
| Intended gameplay camera | | | | | | | | |
| Close front | | | | | | | | |
| Close side | | | | | | | | |
| 45-degree orbit | | | | | | | | |
| Rear | | | | | | | | |
| Top-down | | | | | | | | |
| Low graphics quality | | | | | | | | |
| Mobile-sized viewport | | | | | | | | |
| Multiple overlapping effects | | | | | | | | |
| Rapid repeated trigger/cancel | | | | | | | | |

## Before/after measurement

- Device / hardware:
- Graphics quality:
- Studio / client version:
- Test place and commit:
- Baseline active instances:
- Baseline emitters / particles:
- Baseline frame-time evidence:
- Post-change active instances:
- Post-change emitters / particles:
- Post-change frame-time evidence:
- Worst-case concurrency tested:
- Measurement method and sample duration:

## Lifecycle tests

- [ ] Trigger once.
- [ ] Trigger repeatedly at expected maximum rate.
- [ ] Cancel mid-effect.
- [ ] Player dies / respawns.
- [ ] Character is removed.
- [ ] Player leaves.
- [ ] Streaming changes while effect is active.
- [ ] Multiple players see the intended effect.
- [ ] Client cannot spoof hit/damage/reward through the VFX remote.
- [ ] No residual instances, connections, lights, camera effects or loops remain.

## Final decision

- Visual quality: PASS / FAIL / BLOCKED / NOT RUN
- Runtime/performance: PASS / FAIL / BLOCKED / NOT RUN
- Multiplayer/security: PASS / FAIL / BLOCKED / NOT RUN
- Known tradeoffs:
- Exact files changed:
- Saved / published state:
- QA owner and date:

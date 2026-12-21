# Dash Multiplayer and Performance QA

## Test matrix

| Scenario | Expected movement | Expected presentation | Server/client evidence | PASS / FAIL / NOT RUN |
|---|---|---|---|---|
| Single ground dash | | | | |
| Air dash | | | | |
| Wall/obstacle hit | | | | |
| Slope/uneven ground | | | | |
| Stun/ragdoll during dash | | | | |
| Death/respawn | | | | |
| Teleport/round reset | | | | |
| High latency | | | | |
| Server rejects prediction | | | | |
| Multiple players dash | | | | |
| Dense accessories/avatars | | | | |
| Mobile/touch | | | | |
| Controller | | | | |
| Reduced motion | | | | |

## Performance budget

- Max afterimage snapshots per dash:
- Max transparent character parts per snapshot:
- Trail/Beam count:
- Active ParticleEmitter count:
- Maximum lifetime:
- Maximum simultaneous dashes:
- MicroProfiler capture(s):
- Render/CPU frame-time delta:
- Memory/instance churn:
- Low-end fallback:

## Cleanup audit

- [ ] No leftover afterimage clones.
- [ ] No active trails/beams after interruption.
- [ ] Camera FOV/offset restored.
- [ ] Dash sound is stopped/faded on cancellation.
- [ ] Movement state restored on death and respawn.
- [ ] Server rejects impossible displacement/velocity requests.
- [ ] Repeated requests do not bypass cooldown or create duplicate effects.

## Evidence and decision

- Baseline capture:
- Revised capture:
- What changed (mechanics separately from presentation):
- Largest measured improvement:
- Largest regression:
- Status: PASS / FAIL / BLOCKED / NOT RUN

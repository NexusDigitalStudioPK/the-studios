# Physics System Design

## Purpose and player outcome
- Mechanic:
- Player-facing result:
- Authoritative outcome:
- Target place / region:
- Evidence status:

## Existing physics inventory
| Object / assembly | Path | Anchored? | Mass / scale | Constraints | Collision group | Owner | Status |
|---|---|---|---|---|---|---|---|

## Simulation model
- Assembly boundaries:
- Attachments / joints:
- Selected mover/mechanical constraints:
- Force, torque, velocity and angular limits:
- Collision filtering:
- Sleeping / adaptive timestep considerations:
- Units / scale assumptions:

## Authority and network ownership
| State | Owner | Client request | Server validation | Replication |
|---|---|---|---|---|
| Position / velocity | | | | |
| Contact / hit | | | | |
| Damage / reward | | | | |
| Vehicle / mechanism state | | | | |

- Network ownership assignment and release plan:
- What happens on owner disconnect / respawn:
- Anti-teleport, speed and out-of-bounds validation:
- Why client-owned physics is acceptable (or not):

## Jolt boundary
- Is this an external/native prototype or Roblox runtime feature?
- External C++ build/toolchain available and approved:
- What results will be translated into Roblox-native constraints:
- Confirmed: no unsupported Jolt Luau runtime API is assumed.

## Terrain and collision interaction
- Terrain region / voxel bounds:
- Traversal / water / slope checks:
- Mesh collision fidelity choice and why:
- Dynamic-object collision test:
- Rollback/checkpoint:

## Performance and quality measurements
| Test | Device / player count | Baseline | After | Result |
|---|---|---:|---:|---|
| Frame time / physics | | | | |
| Replication / jitter | | | | |
| Contact stability | | | | |
| Streaming / memory | | | | |

## Acceptance gates
- [ ] Existing physics and ownership rules inspected.
- [ ] One bounded prototype passes before expansion.
- [ ] Server validates high-value outcomes.
- [ ] Collision and traversal match visuals.
- [ ] Respawn, disconnect, latency and exploit cases tested.
- [ ] Target-device performance measured.
- [ ] Rollback exists and the edited region/assemblies were read back.
- [ ] Save state is distinguished from publication.

## Risks, unrun tests and next safe action
- Risks:
- NOT RUN / BLOCKED:
- Next safe action:

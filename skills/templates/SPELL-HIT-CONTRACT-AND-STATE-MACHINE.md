# Spell Hit Contract and State Machine

## State graph

Ready → Windup → Charging → Committed → Traveling → Impacted/Missed → ZoneActive → Recovery → Ready

- States skipped by this spell:
- Explicit cancellation transitions:
- State timeout/failsafe:
- Server-owned fields:
- Cosmetic client-predicted fields:

## Event contract

| Event | Sender → receiver | Required payload | Server validation | Deduplication key | Cosmetic-only or gameplay |
|---|---|---|---|---|---|
| CastRequest | Client → Server | AbilityId, aim/target intent, input sequence | Alive, equipped, cooldown, resources, allowed aim/range, rate limit | RequestSequence | Request only |
| CastAccepted | Server → clients | CastId, approved parameters, server start time | Server-generated | CastId | Replicated state |
| CastRejected | Server → owner | CastId/request sequence, reason category | Server-generated | RequestSequence | Feedback |
| ImpactConfirmed | Server → clients | CastId, ImpactId, position/normal, target, hit category | Authoritative resolver | ImpactId | Confirmed gameplay result |
| ZoneCreated | Server → clients | ZoneId, shape, duration, approved parameters | Server-owned | ZoneId | Gameplay + visuals |
| ZoneTick | Server internal | ZoneId, target, tick index | Server overlap/query and immunity rules | ZoneId + target + tick | Gameplay |
| ZoneExpired | Server → clients | ZoneId, expiry reason | Server-owned | ZoneId | Cleanup |

Use the existing game's remote/event framework. This table is a design schema, not a requirement to create a separate RemoteEvent for every row.

## Authority checklist

- [ ] Server validates cast availability, equipment, cost and cooldown.
- [ ] Server creates CastId; clients cannot choose or reuse another cast's ID.
- [ ] Server determines hit/miss and applies damage/status.
- [ ] Animation markers only trigger local presentation cues.
- [ ] A client prediction cannot award damage, status, cooldown or resource refunds.
- [ ] Impact result is idempotent and bounded.
- [ ] Projectile/zone state has explicit lifetime, range and cleanup.
- [ ] Remote parameters are typed, bounded and rate-limited.

## State transitions and cleanup

| Current state | Event | Next state | Server action | Client presentation | Cleanup |
|---|---|---|---|---|---|
| Ready | Valid request | Windup | Reserve/validate cost policy | Immediate input cue | |
| Windup | Charge begins | Charging | Start charge window | Charge pose/audio | |
| Charging | Release accepted | Committed | Commit resource/cooldown | Release windup | |
| Committed | Projectile created | Traveling | Spawn/track projectile | Travel VFX | |
| Traveling | Collision | Impacted | Resolve and apply result once | Impact/reaction cues | Projectile |
| Traveling | Timeout/block | Missed | Close cast without hit | Miss/deflect cue | Projectile |
| Impacted | Lingering effect | ZoneActive | Create/maintain zone state | Persistent visuals | Zone expiry |
| Any active | Death/respawn/round end | Cancelled | Stop gameplay state | Stop/fade visuals | All cast-owned assets |
| Recovery | Timer complete | Ready | Re-enable cast | Ready cue | Temporary cast objects |

## Failure cases

- Duplicate CastRequest:
- Duplicate ImpactConfirmed:
- Projectile speed changes:
- Target destroyed mid-flight:
- Caster dies during charge:
- Cast rejected after local prediction:
- Client disconnects:
- Server shuts down:
- Zone overlaps another zone:
- Target immune / shielded / friendly:

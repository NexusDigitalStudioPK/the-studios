# Spell Area-Denial and Target-Reaction QA

## Target reaction matrix

| Hit category | Light reaction | Heavy reaction | Status/immune behavior | Boss/elite override | Repeat-hit protection |
|---|---|---|---|---|---|
| Light impact | | | | | |
| Heavy impact | | | | | |
| Critical / interrupt | | | | | |
| Fire / burn | | | | | |
| Ice / freeze | | | | | |
| Shock / stagger | | | | | |
| Shield / armor | | | | | |

## Persistent zone specification

- Zone ID / version:
- Shape / radius / dimensions:
- Owner / caster rules:
- Lifetime:
- Tick interval:
- Maximum targets per query:
- Team / NPC / player filtering:
- Line-of-sight:
- Tick dedup key:
- Stacking policy (stack / refresh / replace / cap / coexist):
- Status application / cleanse / immunity:
- Telegraph and exit/counterplay:
- Server manager / source of truth:
- Visual cleanup policy:

## Test matrix

| Scenario | Expected gameplay result | Expected client presentation | Observed result / evidence | PASS / FAIL / NOT RUN |
|---|---|---|---|---|
| Single confirmed hit | One damage/status transaction | One impact and reaction | | |
| Projectile miss | No target damage/reaction | Miss/deflect cue only | | |
| Wall blocks projectile | No through-wall hit | Collision/deflect cue | | |
| Projectile speed changed | Hit timing follows real collision | No stale animation-timed burst | | |
| Target immune | No forbidden status | Correct resist/blocked feedback | | |
| Repeated impacts | Dedup/priority rules hold | No flinch lock or VFX spam | | |
| Two players cast same spell | Independent CastIds/results | Each cast reads correctly | | |
| Zone overlaps same target | Stacking/cap policy followed | Visuals do not multiply without bound | | |
| Zone expires | No further ticks | Visuals and sounds stop | | |
| Caster dies/leaves | Cleanup and ownership rules hold | No orphaned projectile/zone unless designed | | |
| Respawn/round reset | Old casts invalidated | No stale cues replay | | |
| High latency | Server result remains authoritative | Prediction corrects gracefully | | |
| Mobile / low graphics | Gameplay cue remains readable | Reduced detail where needed | | |
| Reduced motion | No disorienting forced motion | Accessible alternative | | |

## Visual-noise and balance review

- Are damage numbers necessary, aggregated or suppressed?
- Can the target silhouette and hit result still be read with 4+ simultaneous casts?
- Does charge commitment justify the spell's damage, range, control and area duration?
- Is counterplay visible before unavoidable damage?
- Do sound/camera/VFX cues overlap or mask one another?
- Are boss interruptions and status durations capped?
- Has worst-case server query/zone tick cost been measured?

## Sign-off

- Exact tested place/version:
- Devices/latency conditions:
- Server and client logs:
- Known edge cases:
- Status: PASS / FAIL / BLOCKED / NOT RUN

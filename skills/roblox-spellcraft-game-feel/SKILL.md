---
name: roblox-spellcraft-game-feel
description: >
  Designs expressive Roblox magic abilities through deliberate casting, telegraphs,
  projectile travel, authoritative hit confirmation, target reactions, persistent spell
  zones, audiovisual/VFX timing, counterplay, multiplayer synchronization and combat QA.
---

# Roblox Spellcraft and Impact Game Feel

## Mission

Make a spell feel like a deliberate magical action with a readable cause, satisfying payoff and fair gameplay result—not merely a glowing ball that touches an enemy. Design the entire spell contract from player intent through cast commitment, release, travel, confirmed impact, target reaction, world response, lingering effect and recovery.

The creator reference is Egor's Reel “How to make a spell juicy” (https://www.instagram.com/reel/Deff1_AtlFi/). The accessible caption supplies the title but not a full step-by-step transcript; the video player was unavailable in the inspected page. Public comments include an engineering question about driving target reactions from a hit event rather than a fixed spell-animation timestamp, and a design critique that magic should communicate casting commitment, positioning and meaningful power rather than only a glowing projectile. Treat these as discussion points, not as a verified transcript or the creator's exact method. A nearby post by the same creator is titled “8 steps to a juicy ice attack” (https://www.instagram.com/vasilev.yegor/reel/DetoueoNkIr/); its caption likewise does not expose the eight steps.

Budget: $0 / 0 Robux. Prefer existing animations, Roblox-native runtime effects and project assets. Do not require paid VFX packs, plugins, AI services or marketplace purchases.

## When to load

- Magic attacks feel weightless, generic, unclear or unsatisfying.
- A spell is only a glowing projectile and needs cast identity, impact, target reaction or world response.
- Casting, charge-up, projectile release, hit confirmation and animation timing drift apart.
- A spell should create a persistent wall, pool, field, hazard, summon or other temporary world zone.
- Damage numbers, particles, camera shake or sound effects overwhelm combat readability.
- A spell needs fair counterplay, interruption, charge commitment, multiplayer synchronization or boss-specific reactions.

## Ownership and trust boundaries

- This skill owns spell-specific design, timing, reaction choreography and validation.
- Character Abilities owns reusable input/cooldown/ability interfaces.
- Combat Systems owns damage, hit resolution, teams, immunity and authoritative combat rules.
- Networking and Security own remote contracts, validation and rate limits.
- Custom VFX and SFX own the reusable effect/audio runtime and cleanup.
- Animation Rig and Camera Systems own authored animation and camera behavior.
- Automated QA and Performance own regression, multiplayer and profiling evidence.

Do not create a duplicate combat manager, ability framework, VFX service, damage handler or status-effect registry if one already exists. Extend the established source of truth.

## Spell design principle: the payoff must justify the commitment

Before implementation, answer: what fantasy does the spell deliver; what meaningful choice does the player make before committing; what can the target see/hear before the spell becomes unavoidable; what changes in the world after a hit; what gameplay state makes the hit matter; what counterplay/recovery exists; and does the spectacle remain readable when several players cast simultaneously?

A long cast is not automatically better. Commitment must be proportionate to damage, range, utility, area coverage and interruption risk. A slow spell without a visible, fair payoff is just unresponsive. A fast spell still needs strong release/impact clarity.

## Required spell beat model

1. Intent/input: accepted input, aim direction/target point, input buffer and immediate local feedback.
2. Windup: pose, hand/weapon preparation, sound cue, glyph/rune/charge visual or casting stance.
3. Charge/commit: optional variable charge with clear readable levels, movement/turning tradeoffs, interrupt rules and server-owned resource/cooldown logic.
4. Release: sharply readable release pose, launch cue, projectile/beam/spread or immediate area activation.
5. Travel/telegraph: projectile movement, trail, target warning, impact-zone preview or travel sound.
6. Impact confirmation: actual server-validated hit or miss; this is gameplay truth.
7. Target reaction: flinch, stagger, knockback, freeze, burn, shield break or boss-specific reaction selected from the confirmed result.
8. World response: ground crack, scorch, ice growth, displaced debris, light pulse, elemental interaction or temporary area.
9. Persistent zone/aftermath: optional wall, pool, field, lingering damage, slow, hazard, healing or terrain control with explicit duration/tick rules.
10. Recovery/counterplay: end lag, cancel window, movement return, cooldown, dodge/block option and clear state reset.

Use the Spell Ability Beat Sheet to time these beats and state their gameplay purpose.

## Animation markers versus authoritative hit events

- AnimationTrack:GetMarkerReachedSignal() is useful for local presentation events such as hand flash, cast sound, release pose, camera cue or a predicted cosmetic projectile.
- Animation markers do not prove that a target was hit. A server-side projectile/raycast/overlap resolver or ability-specific collision system determines the real outcome.
- A projectile whose speed changes, is blocked, misses, gets destroyed, or is interrupted must not trigger a target flinch merely because a fixed animation time elapsed.
- On confirmed impact, the server emits a compact result event containing unique CastId/ImpactId, ability ID, authoritative hit position/normal, target identifier where relevant, hit category and approved parameters. Clients render the corresponding hit reaction and cosmetic impact.
- For instant spells, the server can resolve the target/area immediately. For projectiles, the server owns projectile state/hit resolution or validates an explicitly designed client-prediction result before applying effects.
- Client effects may predict feel, but the server confirms, corrects or rejects the prediction. Never accept a client-supplied target, damage amount, cooldown reset, status duration or zone tick without server validation.

Use RemoteEvents only through the project's existing networking layer. Payloads must be typed, bounded, rate-limited and versioned where needed.

## State machine and failure handling

Represent the cast lifecycle explicitly, for example:

Ready → Windup → Charging → Committed → Traveling → Impacted/Missed → ZoneActive → Recovery → Ready

Cancellation routes must cover input release, stun/silence/disarm, death/respawn, caster removal, invalid target, wall collision, projectile timeout/range, teleport, server shutdown, ability replacement and server rejection. Each cast receives a unique CastId or sequence; every impact/status/zone tick is idempotent against duplicate messages. Clean up connections, projectiles, particles, lights, sounds, camera effects and temporary instances on every terminal path.

Use the Spell Hit Contract and State Machine template as the implementation contract.

## Target reactions that feel connected

Select reactions from the resolved hit category and target capability:

- light hit: small flinch, recoil, contact spark or short sound accent;
- heavy hit: stronger stagger or knockback if allowed;
- elemental status: freeze, burn, shock, soak, chill or mark with a server-owned duration/stack rule;
- armor/shield/boss: custom feedback that preserves boss control and does not permanently lock an encounter;
- area/environment hit: world response without inventing a humanoid hit reaction.

Define reaction priority and interruption rules. A weak hit should not override a critical animation; repeated weak hits should not trap an NPC/player in endless flinch. Use per-target cooldowns, state gates or weighted reaction selection.

The actual hit event should trigger the target's reaction. Animation markers should trigger the caster's authored presentation. Keep these separate even when they occur at nearly the same frame.

## Persistent spells and area denial

For walls, pools, traps, zones, storms or lingering fields, define server-authoritative shape/radius/orientation, duration, tick interval, allowed target/team categories, line-of-sight, stacking/refresh/replace/cap policy, per-target tick deduplication, status/cleanse/immunity, visible boundary/telegraph, counterplay and cleanup after expiry/caster removal/round transition.

Use bounded spatial queries and a controlled tick schedule. Do not run one Heartbeat loop per particle, target or zone. Prefer the central scheduler/manager already present. Visual walls/particles are cosmetic; the server gameplay volume defines the real hazard.

## Damage numbers and visual noise

Floating numbers are optional. Prefer hit confirmation sound, target reaction and readable health/state change; aggregate/suppress repeated ticks; reserve emphasis for critical events; offer reduced-clutter options; never use colour alone to communicate meaning; keep numbers away from reticle/objectives and silhouettes.

## VFX, audio, camera and haptics

Give each spell a distinct silhouette, rhythm, sound identity and shape language. Separate cast, travel, contact, target reaction and lingering ambience into cues with explicit owners. Align release visuals with launch state and impact burst with confirmed hit/miss. Use layered sound (transient, body, tail), local camera impulse scaled by importance and reduced-motion options. Persistent hazards need a visible edge and must not obscure players/targets.

## Balance and counterplay

Document cast time, charge curve, cooldown, resource cost, range, travel speed, hit area, damage/status, zone duration/tick interval, recovery, interruptibility and counterplay. High damage + large radius + long duration + fast travel + no interrupt is unfair regardless of VFX quality. Tune target-dummy and multiplayer scenarios, not a single showcase.

## Workflow

1. Read the execution contract; inspect existing ability, combat, status, network, animation, VFX and SFX architecture.
2. Fill the Spell Ability Beat Sheet and write the gameplay/telegraph contract.
3. Define a server-authoritative cast state machine and unique cast/impact identity.
4. Implement/adapt using Character Abilities and Combat Systems; keep damage/status decisions on the server.
5. Add caster animation markers for presentation only; trigger target reaction and impact from confirmed hit results.
6. Add VFX/audio/camera cues with clear timing, cancellation and cleanup.
7. For persistent zones, implement bounded server queries, tick deduplication, stacking rules and expiry.
8. Test latency, duplicate events, miss/block/interruption, multiple targets, immunity, respawn and overlapping zones.
9. Complete QA and profile worst-case simultaneous casts.

## Non-negotiable invariants

- Client animation time is never proof of a successful hit.
- No client-authoritative damage, resource, cooldown, target status or zone tick.
- Every cast/impact/tick has unique identity and duplicate-safe behavior.
- Persistent zones have bounded lifetime, tick rate, target filtering and cleanup.
- Target reaction priority prevents flinch-lock and boss-lock.
- Damage numbers and camera shake remain optional, readable and bounded.
- No paid dependency or claim that the inaccessible Reel's exact steps were reproduced.

## Failure modes to catch

- Target flinches on a timer even when a projectile misses.
- Projectile speed changes but impact VFX still uses the original animation timestamp.
- Spell has no clear telegraph/counterplay.
- Charge feels slow without a payoff.
- Lingering zone continues ticking after expiry.
- Duplicate impacts apply damage/status more than once.
- Hit reactions cause flinch-lock.
- Damage numbers, flashes and camera shake hide combat state.
- Persistent VFX is implemented as many independent Heartbeat loops.

## Collaborating skills

- Character Abilities — input, cooldown and activation.
- Combat Systems — server hit resolution, damage and status rules.
- Networking/Security — trusted event contracts.
- Animation Rig — caster/target animation and markers.
- Custom VFX/SFX — presentation and lifecycle.
- Camera Systems — camera feedback and player comfort.
- Performance/Automated QA — worst-case performance and regression.

## Required templates

- SPELL-ABILITY-BEAT-SHEET.md
- SPELL-HIT-CONTRACT-AND-STATE-MACHINE.md
- SPELL-AREA-DENIAL-AND-REACTION-QA.md

## Research and platform baseline

- Animation Events: https://create.roblox.com/docs/animation/events
- AnimationTrack markers: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- RemoteEvent: https://create.roblox.com/docs/reference/engine/classes/RemoteEvent
- Client-server security boundary: https://create.roblox.com/docs/scripting/security/client-server-boundary
- OverlapParams and spatial queries: https://create.roblox.com/docs/reference/engine/datatypes/OverlapParams
- ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Beam: https://create.roblox.com/docs/reference/engine/classes/Beam
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Creator reference: https://www.instagram.com/reel/Deff1_AtlFi/
- Related creator reference: https://www.instagram.com/vasilev.yegor/reel/DetoueoNkIr/

The spell Reel's accessible caption does not expose exact steps. Treat its title and public discussion as inspiration; platform docs and inspected game architecture define implementation behavior.


## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md before editing assets or game source.

**Studio route:** vfx + sfx + creative + effects_pipeline + review

Use VFX Studio for the transparent visual layers and engine-neutral recipes; use SFX Studio for transient/body/texture/tail cues; align their timing with one Creative Studio event brief or a persistent Effects Pipeline timeline. Review Studio can inspect PNG/audio telemetry and compare immutable revisions. Use the supplied spell/dash templates to record gameplay beats, state authority, visual cost and acceptance evidence.

THE STUDIOS does not execute Roblox gameplay, change a live place, set character velocity, resolve combat hits, import assets, or publish an experience. Server-authoritative movement/damage, animation events and client presentation shown in this skill are a Roblox implementation handoff; confirm them in an actual connected Studio session. Preserve source, use a new output directory, and follow the 50 MB final-media policy—short SFX are preview/development only while the current renderer cannot produce compliant short finals.

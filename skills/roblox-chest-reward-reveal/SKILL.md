---
name: roblox-chest-reward-reveal
description: >
  Builds satisfying Roblox loot-chest opening and reward-reveal sequences, including
  Blender split-mesh props, hinge pivots, UV/material setup, Studio animation or
  HingeConstraint motion, inner reward staging, light/particle reveal, server-owned
  loot grants, animation-marker synchronization and multiplayer QA.
---

# Roblox Chest Reward Reveal

## Mission

Build a chest opening that makes the reward feel valuable and understandable. The deliverable is not just a chest model or a particle burst: it is a Roblox-ready prop, a reliable opening mechanism, a staged reveal, an authoritative reward grant, and a tested reset/reopen policy.

The source Reel by **@vasilev.yegor** is captioned “7 steps to a juicy chest opening”. Instagram could not play the video, but a detailed comment describes a seven-part pipeline: separate lid/base meshes, UV unwrap and texture, animate without a rig, set up the animation/materials, place the reward inside, add glow/light/particles, and trigger the effects from animation events. The comment is community-provided and may not be the creator's exact workflow. This skill translates that pipeline into Roblox Studio, including the security and engine-specific details needed for production.

**Budget:** $0 / 0 Robux. Use Blender, Roblox Studio built-ins and assets already owned or created for the project. No paid plugin, model pack or subscription is required.

## Use when

- A loot chest opens but the reveal feels flat or confusing.
- A chest lid rotates around the wrong point, lifts the base, clips, or jitters.
- Reward visuals appear before the chest is open or do not match the granted item.
- Chest interactions grant duplicate loot, desync across clients or can be triggered remotely by exploiters.
- A game needs reusable chest tiers, rarity variants, event chests or reward reveal sequences.

## Required routing

Read `../AGENT_EXECUTION_CONTRACT.md` and route actual Studio edits through `../roblox-game-builder/SKILL.md`.

Load specialists only when needed:
- `../roblox-detailed-modeling/SKILL.md` — mesh preparation, scale, pivots, collisions and import.
- `../roblox-animation-rig/SKILL.md` — authored animation, prop joints, markers and track playback.
- `../roblox-custom-vfx/SKILL.md` — glow, particles, reveal burst, cleanup and quality tiers.
- `../roblox-audio-cinematic-director/SKILL.md` — latch, lid, reveal sting and audio mix.
- `../roblox-progression-builder/SKILL.md` — reward pacing, rarity and player-facing economy.
- `../roblox-inventory-systems-engineer/SKILL.md` — inventory grant and ownership invariants.
- `../roblox-data-persistence-engineer/SKILL.md` — durable reward claim and retry policy.
- `../roblox-security-engineer/SKILL.md` — prompt validation, remotes and exploit resistance.
- `../roblox-automated-qa/SKILL.md` — test matrix and regression evidence.

## Core invariants

1. **A chest animation is not a reward grant.** The server owns chest eligibility, claim state, random selection, inventory/currency mutation and persistence.
2. **Grant once.** Each chest interaction/claim has a server-generated unique claim ID and idempotent reward path.
3. **Reveal the actual reward.** Do not display a rare item or quantity until the server has selected/granted that exact result.
4. **One authoritative chest state.** Clients may request an interaction and render cosmetics; they cannot decide whether a chest is unlocked, opened, consumed or rewarded.
5. **No arbitrary remote input.** Never accept a client-supplied reward ID, rarity, item asset path, currency amount, animation ID or chest state.
6. **Choose the correct motion system.** A static chest with a hinged lid can use a HingeConstraint; a choreographed reveal can use an authored animation on a Motor6D rig. Do not combine conflicting welds and constraints.
7. **No forced wait for reward persistence.** The presentation can continue while the server performs its normal safe reward transaction, but the UI must not claim success until the server result is confirmed.
8. **Keep the prop readable.** The lid must not obscure the reward; the reveal must work at normal camera distance and on mobile.

## Stage 1 — Inspect and choose the chest state model

Before creating anything, inspect:
- Existing chest model, lid/base hierarchy, attachments, welds, constraints, animation controller and prompt.
- Existing loot tables, keys/currency costs, inventory service, profile/data layer and reward notifications.
- Whether chest is personal-per-player, shared-world, one-time, reusable, timed or instanced.
- StreamingEnabled behavior, spawn/reset lifecycle, proximity rules and existing remotes.
- Current chest rarity design, UI conventions, sound buses, VFX service and accessibility settings.

Write down the exact chest policy:
- Who can open it?
- Does opening consume a key/currency?
- Is it one-time per player or one-time globally?
- Can multiple players open it simultaneously?
- Does the reward go to inventory, currency, a quest, or a world drop?
- What happens if persistence fails or inventory is full?
- Can it reset, and who owns the reset timer?

Never assume a global one-time chest when the game intends per-player claims.

## Stage 2 — Build the prop in Blender

### 2.1 Separate moving and stationary geometry

- Duplicate the source blend file and preserve an untouched backup.
- Separate the **base**, **lid**, and optional **hinge/lock/latch** into named objects.
- Keep decorative pieces parented to the part that should move with them.
- Set the lid origin/pivot on the intended hinge axis, not at the mesh center.
- Apply object transforms deliberately; verify scale, rotation and normals before export.
- Use simple collision geometry. Avoid detailed decorative mesh collision.
- Keep the chest's opening arc clear of walls, floors and nearby props.

Suggested naming:
`Chest_Base`, `Chest_Lid`, `Chest_Lock`, `Chest_RewardSocket`, `Chest_Hinge_L`, `Chest_Hinge_R`.

### 2.2 UVs and materials

- Unwrap base and lid as separate islands/objects where practical.
- Keep texel density consistent across visible surfaces.
- Put trim, metal, wood and emissive reveal surfaces in deliberate material groups.
- Avoid unnecessary unique materials; reuse shared material families across chest tiers.
- Create rarity variation through palette, trim and small accents—not by making the entire chest emissive.
- Check texture readability at actual Roblox camera distance.
- Preserve original source textures and record licenses/provenance for external assets.

### 2.3 Export and import

- Export only the intended chest geometry with consistent forward/up orientation and scale.
- Import into a test place first.
- Inspect mesh bounds, pivot, normals, material appearance, collision fidelity and performance.
- Never claim an asset ID or import succeeded unless Studio confirms it.
- Keep the base and lid as separate moving parts if the selected Roblox motion system requires it.

## Stage 3 — Choose one Roblox opening mechanism

### Option A: HingeConstraint for a physically hinged lid

Use when the chest is a prop with a simple open/close angle and physical interaction is appropriate.

1. Keep base fixed using the project's existing anchoring/assembly convention.
2. Add one Attachment on the base and one on the lid at the same world-space hinge point.
3. Align the attachment axes; mismatched axes cause twist or unexpected motion.
4. Add a HingeConstraint and reference the two attachments.
5. Set actuator/limits only as required; use a Servo for controlled target-angle motion when appropriate.
6. Ensure no WeldConstraint or Motor6D also locks the same moving lid to the base.
7. Test with collisions enabled, then decide whether decorative pieces should be non-collidable.

If the chest is cosmetic and should not react to physics, a scripted Motor/animation may be more predictable than a physically simulated hinge.

### Option B: Authored prop animation with Motor6D

Use when the opening is choreographed: lid eases open, lock flips, reward rises, lights pulse, and the camera/UI sync to markers.

1. Create a stable root/base and connect the moving lid with a Motor6D.
2. Build the correct joint hierarchy; ensure the animated part is not simultaneously locked by a conflicting weld.
3. Author a short prop animation in the Roblox Animation Editor or the project's existing animation workflow.
4. Add named markers such as `LatchRelease`, `LidPeak`, `RevealStart`, `RewardRise`, and `RevealComplete`.
5. Load/play through the existing Animator/animation controller.
6. Connect marker events to cosmetic presentation only; the server's reward transaction remains independent.
7. Stop/reset tracks cleanly on cancellation, despawn and player leave.

Do not assume Blender keyframes import as a Roblox animation without a verified supported conversion path. If the pipeline does not preserve animation, animate in Studio or use HingeConstraint/TweenService.

## Stage 4 — Stage the reward inside the chest

- Create a dedicated reward socket/attachment or pivot at the intended center.
- Ensure the reward model is authored as a cosmetic preview, not the authoritative inventory item itself.
- Keep reward geometry hidden/occluded while the lid is closed.
- When the reveal marker fires, show a local preview of the **server-selected** reward.
- Use a controlled rise/scale/rotation and a clear silhouette; avoid spinning too quickly to inspect.
- Match the preview to the server result: item name, icon, rarity and quantity must agree.
- If the reward cannot be granted, do not show a success reveal. Show the game's existing failure/retry/overflow response.

## Stage 5 — Design the reveal stack

Use a deliberate sequence rather than enabling every effect at once:

| Layer | Job | Roblox implementation |
|---|---|---|
| Mechanical cue | Communicate latch and lid movement | Animation marker + short sound |
| Inner core | Direct attention to the reward | Small PointLight/SurfaceLight or emissive material |
| Light shaft | Create a visible upward reveal | Beam or restrained particle stream |
| Reward emergence | Show the actual item | Local preview model tween / authored track |
| Accent particles | Add sparkle and motion | ParticleEmitter with bounded lifetime/rate |
| Rarity signature | Distinguish tiers | Palette, sound variation, restrained beam/particles |
| UI confirmation | State the earned item | Existing inventory/reward UI after server confirmation |

### Rarity hierarchy

Define a documented visual language for the project's actual rarity tiers. Example only:
- Common: short neutral glow and minimal particles.
- Uncommon: a little stronger accent and a distinct chime.
- Rare: brighter core, a short beam and a richer sting.
- Epic/Legendary: more elaborate accent, but keep the item readable and keep duration bounded.

Do not invent rarity names or colors if the game already has them. Do not imply a random chance is higher than it is. If odds are shown, use the real server-side loot table and applicable Roblox disclosure requirements.

## Stage 6 — Synchronize animation, VFX, audio and reward

Use named animation markers for visual timing:
- `LatchRelease`: latch movement and click.
- `LidPeak`: lid reaches open pose; play hinge/wood sound.
- `RevealStart`: inner light and subtle particles begin.
- `RewardRise`: show/tween the local preview of the server-selected item.
- `RevealComplete`: allow the reward UI to take focus and restore normal input.

Markers are presentation cues, not security boundaries. The server may grant the reward before, during or after the cosmetic reveal according to the existing transaction design, but the client must not invent a result or display a success message without server confirmation.

Avoid timing everything with separate `task.wait()` calls. If an animation marker is missed or the animation is interrupted, a timeout/fallback path must still clean up visuals and present the confirmed server result.

## Stage 7 — Implement secure interaction and claim lifecycle

- Prefer the existing ProximityPrompt or interaction framework.
- Server validates chest identity, prompt enabled state, player character/root, distance, line-of-sight if required, alive/eligible state, key/cost, cooldown and chest policy.
- Server chooses loot from a server-owned table. Never trust client-provided reward data.
- Use an idempotent claim identifier; protect against repeated Triggered events and duplicate persistence callbacks.
- Decide atomic order for cost deduction and reward grant. Reuse the existing inventory/economy transaction and rollback behavior.
- Persist per-player/global claim state according to the actual chest policy.
- Define behavior for inventory full, DataStore failure, player leaving mid-open, chest despawn and server shutdown.
- Broadcast only a small allowlisted cosmetic packet after the authoritative claim decision.
- Clients render a reveal; they never grant inventory or currency.

Do not add a new RemoteEvent if the current interaction framework already provides a secure path. Do not let a client fire a global chest-open event.

## Stage 8 — Cleanup, reset and replay

- Destroy or return cosmetic preview models to the existing pool after the maximum reveal lifetime.
- Disconnect marker listeners when tracks stop or the character/player leaves.
- Restore local camera, UI, input and lighting changes on every exit path.
- Reset hinge angle/animation state only if the chest's policy permits another opening.
- For shared chests, replicate the authoritative open/claimed state so late joiners see the correct result.
- For per-player chests, keep each player's state isolated; don't let one player's reveal globally consume the chest.
- Test streaming out/in and server restart for persistent chests.

## Test matrix

1. Valid first open; exactly one server reward.
2. Repeated prompt activation and spam; no duplicate reward/cost deduction.
3. Two players trigger simultaneously; policy is respected.
4. Player walks away/dies/leaves during opening.
5. Chest streams out and returns.
6. Animation is interrupted or marker never fires; cleanup and reward truth remain correct.
7. Inventory full, missing key, insufficient currency and persistence failure.
8. Common through highest rarity; visual language matches real loot table.
9. Low graphics/mobile and Reduced Motion.
10. Large chest count; no unbounded particles, lights, connections or preview models.
11. Reset/reopen or one-time claim behavior matches policy.
12. Late joiner sees the correct authoritative chest state.

## Performance and accessibility

- Cap active particles, lights, transparent layers, preview model complexity and effect lifetime.
- Prefer one hero beam/light and a few particles over many overlapping transparent emitters.
- Use reduced/disabled camera motion and lower particle rates on low quality.
- Avoid intense flashes and prolonged camera locks.
- Keep prompt text and reward UI readable on touch devices and gamepad.
- Profile a representative scene with many chests, not only a single isolated prop.

## Deliverables

- Chest policy and interaction state diagram.
- Blender source and exported base/lid assets, pivots and texture notes.
- Chosen motion mechanism and joint/attachment map.
- Animation marker map and reveal beat sheet.
- Server-side claim/reward integration and idempotency key.
- Reward preview mapping and rarity visual language.
- Before/after captures and test results.
- Exact changed paths, unverified assets, save/publish status and blockers.

## Acceptance

- [ ] Base remains stationary while lid rotates around the intended hinge axis.
- [ ] Exactly one motion mechanism controls the lid; no conflicting weld/constraint.
- [ ] Reward preview matches the server-selected and confirmed reward.
- [ ] Client cannot select/grant rewards, bypass costs or mutate chest state.
- [ ] Repeated and simultaneous opens obey the documented chest policy.
- [ ] Marker interruption/missing marker has a safe fallback and cleanup.
- [ ] Reward UI, camera, input and temporary effects restore correctly.
- [ ] Mobile/Low quality and Reduced Motion remain readable.
- [ ] All tests and actual Studio evidence are reported.

## Peer skills

- `../roblox-game-builder/SKILL.md` — required implementation orchestrator.
- `../roblox-detailed-modeling/SKILL.md` — Blender/mesh prep and Studio import.
- `../roblox-animation-rig/SKILL.md` — Motor6D prop animation and markers.
- `../roblox-custom-vfx/SKILL.md` — reveal VFX.
- `../roblox-audio-cinematic-director/SKILL.md` — mechanical/reveal audio.
- `../roblox-progression-builder/SKILL.md` — reward pacing.
- `../roblox-inventory-systems-engineer/SKILL.md` and `../roblox-data-persistence-engineer/SKILL.md` — secure, durable grants.
- `../roblox-security-engineer/SKILL.md` and `../roblox-automated-qa/SKILL.md` — trust boundary and QA.

## Starter templates

- `templates/chest-asset-and-rig-checklist.md` — Blender/Studio asset preparation.
- `templates/chest-reveal-sequence.md` — marker/timing and rarity worksheet.
- `templates/chest-interaction-test-matrix.md` — server, persistence and multiplayer test cases.
- `../references/BLENDER-HINGED-CHEST.md` — existing concise hinge reference; this skill expands it into the complete production workflow.
- `../AGENT_EXECUTION_CONTRACT.md` — required Studio execution contract.

## Research and platform baseline

- Read `../research/README.md` and `../research/SKILL-RESEARCH-MATRIX.md` for shared source and evidence rules.
- Verify current HingeConstraint, Motor6D, Animation Events, ProximityPrompt, ParticleEmitter, PointLight, RemoteEvents and DataStore behavior in Creator Hub.
- Use `../templates/ASSET-IMPORT-CHECKLIST.md`, `../templates/ANIMATION-BEAT-SHEET.csv`, `../templates/SFX-MIX-PLAN.md` and `../templates/INVENTORY-ITEM-SCHEMA.md` as applicable.
- Treat the Reel caption and public comment as a useful workflow outline, not a verified transcript or proof of a specific rigging implementation.

## Sources

- Creator reference: https://www.instagram.com/reel/Deo9lu7tzCT/
- Roblox Creator Hub — HingeConstraint: https://create.roblox.com/docs/reference/engine/classes/HingeConstraint
- Roblox Creator Hub — Motor6D: https://create.roblox.com/docs/reference/engine/classes/Motor6D
- Roblox Creator Hub — Animation Events: https://create.roblox.com/docs/animation/events
- Roblox Creator Hub — ProximityPrompt: https://create.roblox.com/docs/reference/engine/classes/ProximityPrompt
- Roblox Creator Hub — ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox Creator Hub — PointLight: https://create.roblox.com/docs/reference/engine/classes/PointLight
- Roblox Creator Hub — Data stores: https://create.roblox.com/docs/cloud-services/data-stores
- Roblox Creator Hub — Remote events: https://create.roblox.com/docs/scripting/events/remote

## THE STUDIOS execution adapter

This specialist is integrated with THE STUDIOS. Read ../AGENT_EXECUTION_CONTRACT.md and inspect current assets/code before production.

**Studio route:** three_d + vfx + sfx + creative + effects_pipeline + review

Build the chest as separate base/lid/lock meshes, rig/animate in Blender, stage a reward reveal with VFX and SFX layers, and keep the loot grant server-authoritative in the target game. Use the local Blender chest rig helper as a starting blockout only.

Use a new output directory and preserve originals. For coordinated outputs use `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>`. Use the persistent Effects Pipeline for VFX/SFX timeline work and Review Studio for measured PNG/WAV inspection. Blender helpers are examples run inside Blender; they do not run in ordinary Python and do not automatically upload to Roblox.

THE STUDIOS generates and packages assets; it does not control a live Roblox Studio session, modify a published place, upload assets or publish an experience. Runtime, animation and target-device checks remain explicit handoff tasks. Follow docs/effects-quality-standard.md and the 50 MB per-final-media policy; never pad outputs.

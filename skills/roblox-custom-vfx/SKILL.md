---
name: roblox-custom-vfx
description: >
  Implements gameplay-driven Roblox visual effects such as combat telegraphs, impacts, trails,
  level-ups, auras, and reveal animations with authoritative server triggers, client-only rendering,
  motion accessibility, mobile quality scaling, and cleanup tests.
---

# Roblox Custom VFX

Read `../AGENT_EXECUTION_CONTRACT.md`. Build effects in the actual place when Studio tools are available. Never connect a VFX remote directly to an unvalidated gameplay claim.

## Workflow

1. Inspect existing combat/effect systems, remote paths, assets, cleanup folders, and performance patterns.
2. Define the three effect beats: telegraph/wind-up, impact/peak, fade/cleanup. Ensure the telegraph matches the actual server-validated gameplay radius/timing.
3. Keep gameplay outcomes server-authoritative. A server gameplay script validates the action/hit/reward and only then broadcasts a small allowlisted effect message. Clients render transient visuals only.
4. Keep remote payloads typed, bounded, and allowlisted. Never accept arbitrary class names, asset IDs, instance paths, Lua code, or permanent world mutations from clients.
5. Use a ModuleScript for a module that returns a table (such as `VFXService`); install `VFXServerBootstrap.server.luau` as a server Script to call `VFXService.Init()` at server startup. The gameplay system calls `VFXService.Broadcast()` only after its own server validation. Use a client LocalScript to listen to the remote and dispatch allowlisted effect IDs to `VFXController`.
6. Respect reduced-motion settings and quality tiers; the sample controller skips effects when `GuiService.ReducedMotionEnabled` is true. Prefer client-side transient parts under a dedicated folder, short lifetimes, `Debris` cleanup, and no unnecessary shadows/collisions.
7. Playtest normal trigger, invalid request, spam/cooldown rejection, player leave, and cleanup. Check that no VFX instances remain after the max lifetime.

## Rules

- VFX never grant damage, currency, loot, unlocks, or purchase success.
- Don't rotate/move a live replicated gameplay model for an effect; animate a local clone or a dedicated cosmetic rig.
- Cap effect radius, lifetime, particle count, lights, and remote payload size.
- Respect player motion/accessibility preferences.
- Never trust a client as the authority to broadcast a global effect.

## Bundled skill assets

The four portable templates are in `assets/`:
- `assets/VFXService.luau` — server-side ModuleScript; only validated server gameplay calls may broadcast.
- `assets/VFXServerBootstrap.server.luau` — server Script that initializes the RemoteEvent.
- `assets/VFXController.luau` — client-side cosmetic presentation module.
- `assets/VFXClient.client.luau` — allowlisted remote-to-controller LocalScript bridge.
- `assets/README.md` — asset roles, canonical-source relationship, and safe integration notes.
- `../references/vfx-recipes-and-budgets.md` — effect recipes, audio design, performance and cleanup guidance.

These skill-local files are synchronized copies of the repository-root `scripts/` templates. CI checks that they stay identical. When using a full repository checkout, either copy may be used; do not install duplicate remotes/controllers into an existing game.


## Asset implementation notes

The starter assets are in `scripts/` and `references/`. Treat them as examples to adapt, not drop-in production systems. Inspect and reuse the game's existing remotes, folders, SoundGroups and effect controllers before installing. `VFXService` broadcasts only allowlisted cosmetic packets; call it only after the authoritative gameplay system has validated the action. The included client controller uses simple placeholder geometry and must be replaced or extended with the project's approved visual assets. Validate every Luau script in Studio before use.

## Extended VFX design standards (reviewed from the supplied source pack)

### Three-beat timing
Every combat or reward effect should define:
- **Wind-up / telegraph:** readable warning that matches the server's actual timing and area.
- **Impact / peak:** short, high-contrast payoff after the server has validated the result.
- **Fade / cleanup:** controlled fade and guaranteed destruction/return-to-pool.

### Common archetypes
Choose only the archetype that fits the feature:
- Weapon swing: Trail between named attachments during the active swing window; brief impact sparks/shock ring.
- Area effect: boundary telegraph using the same radius as the authoritative server attack; then impact and aftermath.
- Reward reveal: readable anticipation, reveal burst, and optional short-lived idle effect.
- Level-up/buff: brief pillar/aura or radial accent, never a permanent screen-obscuring effect.
- Dash/movement: short trail with cooldown and cleanup.

### Performance and accessibility
Use temporary client-local cosmetic parts, non-colliding/non-querying objects, Debris cleanup or a bounded pool, and no live replicated gameplay-model mutation for cosmetic motion. The supplied recipes' particle counts and rates are starting heuristics only—profile the actual scene and low-end devices before adopting them. Reduce particle count/light/shadow/camera movement for constrained quality tiers. Respect GuiService.ReducedMotionEnabled and avoid white full-screen flashes or prolonged camera shake.

### Cleanup proof
Track active VFX under a dedicated folder or collection; after the longest effect lifetime plus a small buffer, verify that the effect's own instances have been removed. Do not use an unconditional workspace.VFX child-count assertion if other game systems legitimately own effects in that folder; tag or namespace the instances created by the tested feature.


## VFX + SFX Master Upgrade — Cherry Blossom Quality Target

Own both visual effects and sound design. Build a cohesive timed performance, not isolated particles. The Instagram reference is a Cherry Blossom ability showcase by @kyr.odev (Nov 11, 2026); playable frames/audio were unavailable, so use Sakura as a quality direction, not verified implementation details or material to copy.

### Quality bar and workflow
Every finished ability needs a readable silhouette, anticipation → charge → release → impact → aftermath → cleanup, layered visual motion, synchronized sound, gameplay readability, quality/accessibility tiers, and tested cleanup. Target polished anime action-RPG presentation: controlled palette, strong shape language, purposeful motion, satisfying impact, brief memorable aftermath.

Before editing: read `../AGENT_EXECUTION_CONTRACT.md`; identify the correct Studio instance; inspect ability/combat scripts, animation markers, attachments, existing VFX/SFX folders, remotes, SoundGroups, camera controller, volume/quality settings, and cleanup patterns. Reuse existing modules/assets; avoid duplicate controllers/remotes. Fill `../templates/VFX-SFX-CUE-SHEET.csv` for each effect (beats, gameplay trigger, animation marker, visual/audio layers, quality tier, cleanup and provenance). Use `../templates/ANIMATION-BEAT-SHEET.csv` when animation timing or cancellation matters, and `../templates/ASSET-PROVENANCE-REGISTER.csv` for new imagery, meshes, animation or audio. Write an effect brief covering theme, gameplay trigger/radius/duration, palette/contrast, shape/motion, beat sheet, camera, animation markers, SFX stack, replication scope, quality tiers, reduced-motion path, and asset provenance.

### Layered VFX
Use `ParticleEmitter` for petals/sparks/embers/dust/motes/smoke; tune lifetime, rate, speed, spread, drag, acceleration, size/transparency/color, rotation. Use `Beam` + `Attachment` for curved ribbons/arcs; `Trail` + attachments for weapon/dash streaks during the active animation window; meshes/parts for hero crescents, rings, sigils, petals, shockwaves, branches and ground accents; TweenService for controlled motion/fades. Lights/highlights are brief accents; centralize camera effects. Build hero shape + supporting motion + fine detail + optional environment response + finishing accent. Each layer needs a distinct job/timing/scale. Avoid one-emitter effects, endless spam, uniform rings, excessive transparent overdraw, opaque overlays, rapid flicker and white flashes. Cosmetic movement uses local clones/dedicated rigs, never a live replicated gameplay model. Temporary parts normally stay anchored, non-colliding/non-touching/non-querying and shadow-free. Use Debris or bounded pools.

### SFX sound-stack design
Design audio alongside the visual beat sheet: (1) subtle pre-cue, (2) rising charge tone/shimmer/rumble, (3) directional release whoosh, (4) impact body + midrange crack/thump + high-frequency detail, (5) material layer (petals/leaves/metal/stone/glass/electricity/water), (6) short tail/decay. Use verified, permitted Roblox audio IDs only; prefer original, user-owned, Roblox-approved or clearly licensed audio. Never rip the reel audio, invent IDs, or assume Toolbox assets are safe. Route through existing SoundService/SoundGroups (master/music/SFX/UI). For world sounds, parent to meaningful attachments/parts and tune RollOffMode, RollOffMinDistance, RollOffMaxDistance and EmitterSize. Respect existing SFX volume settings; do not create a competing settings menu. Prevent clipping, harsh transients, excessive bass, repetitive layers and masking of dialogue/UI/gameplay. Test close/medium/far, music on/off, simultaneous abilities and volume changes. Stop/destroy sounds on cancellation/cleanup.

### Animation and gameplay synchronization
Use animation markers such as `Charge`, `Release`, `Impact`, `Recover` or the game's established timeline; avoid arbitrary wait chains for critical sync. Align audio/visual transients with animation contact and server-validated results. Telegraph radius/duration must match authoritative hitboxes. Server validates state, cooldown, range, target and result; clients render cosmetics only. Broadcast small typed allowlisted effect messages after validation. Never accept arbitrary asset IDs, class names, instance paths, code or unbounded counts from clients. Reuse the existing remote architecture.

### Sakura / Cherry Blossom signature recipe
- Palette: rose/pink + warm ivory petals, deep plum contrast, restrained gold/white accents; adapt to map contrast.
- Charge: orbiting petal cluster, curved energy ribbon/blossom sigil, gentle upward drift, rising airy shimmer.
- Release: directional petal stream or crescent sweep following hand/weapon/aim direction, paired with crisp short whoosh.
- Impact: blossom-shaped flash/sigil, expanding ring or ground bloom, radial petals and a few larger hero petals; warm impact body + crisp petal/wood/energy detail.
- Aftermath: varied petal sizes/rotations spiral and descend; subtle ground accent/motes fade; short airy sound tail.
- Ultimate: brief branch/canopy silhouette, staged waves, controlled camera emphasis and final bloom. Keep UI/enemy telegraphs readable.
- Avoid flat pink fog, endless petal spam, generic loud explosion audio, opaque overlays and unbounded world decorations.

### Architecture, performance, accessibility
Adapt to inspected conventions: `ReplicatedStorage/Assets/VFX/<EffectId>`, `ReplicatedStorage/Assets/SFX/<Category>`, shared typed definitions/allowlist, server validation/broadcast, client presentation controller, animation markers, dedicated cleanup folder/pool. Do not force this structure if the game already has one. Define per-effect budgets for particles, emitters, beams/trails, lights, transparent parts, sound voices, camera effects and lifetime. Provide High, Medium, Low (hero silhouette + essential cues), and Reduced Motion (no shake/FOV/large screen movement; preserve gameplay cues). Scale for mobile/low-end; respect `GuiService.ReducedMotionEnabled` when available and existing player settings. Pool only when profiling justifies it. Cancel tweens/connections and stop sounds on teardown.

### Mandatory playtests and report
Test start/release/hit/miss/cancel/interruption; telegraph vs hitbox timing; cooldown rejection, malformed payload, out-of-range and spam; multiplayer replication/simultaneous effects; R6/R15 and missing attachments; all quality tiers/reduced motion; mobile/low-end where available; audio at multiple distances, music on/off and volume changes; cleanup after max lifetime, respawn and leave. Inspect screenshots, console, owned-instance counts and profiler evidence; repair defects. Report target place/studio_id, inspected/changed paths, verified asset provenance/IDs, beat sheet, SFX layers, replication/authority, accessibility, test evidence, performance, save/publish status and blockers. Repository edits are not live Studio edits; never claim built/saved/published/optimized/tested without evidence.


## AI-generated anime 2D / 2.5D artwork integration

For original AI-assisted hand-drawn slashes, impact frames, aura sheets, elemental bursts, lightning, energy waves or other frame-based anime art, load `../roblox-ai-anime-vfx/SKILL.md`. That specialist owns the artwork brief, transparent source generation, sprite-sheet validation, flipbook/GUI representation and art-to-Roblox assembly. This skill remains canonical for gameplay authority, allowlisted effect broadcasts, sound architecture, accessibility, performance budgets and cleanup. Do not duplicate the VFX remote/controller architecture; inspect and extend the existing system.


## Research and platform baseline

Use the repository's central [research library](../research/README.md) and [skill research matrix](../research/SKILL-RESEARCH-MATRIX.md) as the shared evidence index. Re-check current Creator Hub documentation before using changing APIs or platform policy; source notes explain scope and limitations. Do not treat general game research as a guaranteed Roblox outcome. This specialist's relevant official references:
- Studio MCP: https://create.roblox.com/docs/studio/mcp; Luau typing: https://create.roblox.com/docs/luau/type-checking; security boundary: https://create.roblox.com/docs/scripting/security/client-server-boundary; DataStore: https://create.roblox.com/docs/cloud-services/data-stores/best-practices
- Onboarding/FTUE: https://create.roblox.com/docs/production/game-design/onboarding; experiments: https://create.roblox.com/docs/production/experiments; data and security architecture: https://create.roblox.com/docs/scripting/security/security-tactics
- Luau/Animator API must be checked in current Creator Hub: https://create.roblox.com/docs/reference/engine/classes/Animator; performance profiling: https://create.roblox.com/docs/performance-optimization/microprofiler
- Roblox performance optimization: https://create.roblox.com/docs/performance-optimization; streaming semantics: https://create.roblox.com/docs/workspace/streaming; use project-specific mesh and memory budgets, not invented universal triangle limits.
- Onboarding/FTUE: https://create.roblox.com/docs/production/game-design/onboarding; cross-platform input: https://create.roblox.com/docs/input; gamepad input: https://create.roblox.com/docs/input/gamepad
- Security tactics: https://create.roblox.com/docs/scripting/security/security-tactics; client-server boundary: https://create.roblox.com/docs/scripting/security/client-server-boundary; server authority: https://create.roblox.com/docs/projects/server-authority; physics ownership: https://create.roblox.com/docs/physics/network-ownership
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler; performance optimization: https://create.roblox.com/docs/performance-optimization; Reduced Motion and accessibility must be checked against current API docs.

Apply only the principles relevant to the inspected game. Label observed facts, owner-provided evidence, research findings, hypotheses and unknowns separately. Never invent API names, asset IDs, performance wins, analytics or test results. Repository tests do not substitute for Roblox Studio runtime verification.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md and inspect current source assets before production.

**Studio route:** vfx + creative + effects_pipeline + review

Own effect identity, layer design and runtime event handoff. Use the VFX Studio to create transparent flipbooks/recipe source and Effects Pipeline for synchronized VFX/SFX timelines; use the included Roblox VFX runtime examples only as a starter adapter, not as a full particle engine.

Use the relevant generator or persistent pipeline rather than duplicating renderer logic. For 3D, run `python -m studios.three_d.three_d_studio generate --script <source.sculta> --output-dir <new-output>`; for VFX use `python -m studios.vfx.vfx_studio` or the engine-neutral VFX MCP; for cross-domain events use Creative Studio; for media inspection use Review Studio. Do not overwrite the editable source or reuse an output directory containing user assets.

THE STUDIOS does not edit/publish a live Roblox place. Treat generated Luau/GLB/PNG as handoff assets until actual Studio import, playback, visual checks and target-device profiling are performed. Respect the 50 MB final-media gate and never pad content.

---
name: roblox-dash-game-feel
description: >
  Makes Roblox dash, dodge and burst-movement abilities feel fast through responsive
  control, acceleration and displacement tuning, pose and frame design, afterimages,
  speed lines, camera lag, layered audio, multiplayer prediction and transparency profiling.
---

# Roblox Dash and Speed Game Feel

## Mission

Make a dash read as fast, intentional displacement rather than frictionless sliding. Improve both halves of the experience: the movement must respond immediately and the presentation must provide evidence of acceleration, direction, compression, release and recovery. Do not try to fix weak movement solely by adding more particles or increasing the dash speed.

The creator reference is motionbykrit's Reel “Your dash works... but it looks like sliding on ice — 5 steps to make it feel FAST” (https://www.instagram.com/reel/DehPnhjxUvB/), published October 15, 2026. The accessible page exposes the five-step headline but not the actual five steps in the video. Public comments raise useful implementation issues: profile afterimages because layered transparency increases draw calls; consider a camera that trails behind rather than leads; reduce frames/animation time where the dash feels sluggish; preserve immediate input response; and tune distance and acceleration separately from VFX. These are discussion points and engineering implications, not a verbatim reconstruction of the unavailable video.

## When to load

- A dash is mechanically fast but visually reads like ice skating or sliding.
- A dodge/burst lacks anticipation, launch, directional read or an obvious recovery.
- Afterimages, speed lines, particles or camera offsets make movement expensive or disorienting.
- Dash input has latency, acceleration feels wrong, or movement differs across framerates.
- The effect needs safe client prediction with server-validated movement limits.

## Ownership and boundaries

- Character Abilities owns input, cooldown and ability state.
- Movement/Physics owns velocity, acceleration, displacement, collision, constraints and server-authoritative limits.
- Networking/Security owns the remote request contract and validation.
- Animation Rig owns the body pose, root-motion policy and animation marker authoring.
- Custom VFX/SFX own reusable presentation components.
- Camera Systems owns camera lead/lag, FOV and shake.
- Performance/QA owns transparency, frame-time and multiplayer regression checks.

Do not create a duplicate movement controller, dash service, VFX service or camera controller if the project already has one.

## First diagnose mechanics separately from presentation

Capture a baseline before editing:

- Input-to-visible-response delay.
- Dash start/end velocity and acceleration curve.
- Total displacement, duration and cooldown.
- Ground/air behavior and slope handling.
- Collision/obstacle response and network ownership.
- Character animation timing and root/hip alignment.
- Number of visible afterimages, transparent layers, trails and active emitters.
- Camera offset/FOV response and input latency.
- MicroProfiler evidence during repeated dashes.

Use fixed camera and route tests. Keep speed/distance/acceleration changes distinct from VFX changes so you know what actually improved the feel.

## Dash beat model

1. **Input acknowledgement:** give immediate, lightweight feedback on accepted input. Don't delay responsiveness while waiting for a long anticipation animation.
2. **Anticipation/compression:** a very short pose shift, foot/torso compression or orientation cue may imply stored energy. Keep this brief and optional for responsive movement.
3. **Launch:** a clear directional impulse, animation pose, transient whoosh and controlled camera response communicate that the dash has begun.
4. **Travel:** use a readable body pose, limited speed lines/Trail/Beam or a few afterimages to make motion direction and path visible. The character remains the primary silhouette.
5. **Deceleration/stop:** communicate controlled arrival with a short landing/foot plant, dust kick or trail release. Avoid a long unresponsive slide after the actual dash movement ends.
6. **Recovery:** restore ordinary movement, camera state, animation and effects cleanly. Do not leave camera lag or post-processing enabled.

Not every dash needs every beat. Preserve immediate input response; omit or shorten anticipation when it makes the move feel sluggish.

## Movement tuning contract

Document and tune separately:

- dash duration;
- target displacement;
- initial launch speed;
- acceleration and deceleration curves;
- horizontal versus vertical influence;
- facing/aim direction policy;
- air dash count and reset conditions;
- slope/ground friction interactions;
- collision response and obstruction handling;
- cooldown and cancel windows;
- stun/knockback interaction;
- server-authoritative maximum displacement/speed;
- latency prediction and reconciliation.

Use a stable time-based simulation and server-validated limits. Avoid frame-count-only movement logic. Test at varied frame rates and latency. If the game uses physics ownership, ensure clients cannot convert the dash into arbitrary velocity/teleport authority. The server validates ability availability, allowed direction/range, state, cooldown and maximum movement outcome through the project's existing movement service.

## Presentation techniques and Roblox mapping

### Afterimages

- Use a small, bounded pool of short-lived character silhouettes or a cheaper authored mesh representation.
- Copy only necessary visual parts; strip scripts, joints, collision, touch/query and unnecessary descendants from cosmetic copies.
- Set anchored/collisionless/cast-shadow settings intentionally and assign a strict Debris/lifetime cleanup.
- Fade transparency and optionally scale/colour across the sequence.
- Profile the effect: multiple transparent body parts across multiple afterimages can multiply transparent draw calls and overdraw. Reduce clone count, simplify the silhouette, use a single proxy mesh or replace long trails with short timed snapshots.
- Never leave cloned accessories, SurfaceAppearance textures or particle emitters running after the image lifetime.

### Speed lines and motion streaks

- Use Trail for attachment history, Beam for controlled line/ribbon geometry, or a lightweight transparent flipbook for stylized bursts.
- Align direction with actual dash vector and scale length by measured movement, not a guessed facing direction.
- Avoid many overlapping full-screen streaks. Keep the central character and hazards readable.
- A 2D speed-line overlay may be appropriate for stylized games; keep it local to the player camera and remove it on cancellation.

### Camera lag and FOV

- A small camera position/orientation lag can make the player seem to surge ahead of the camera. A restrained lead can communicate anticipation or direction, but too much lead can reduce perceived speed or spoil aim.
- Keep the camera response local to the viewer. Do not replicate camera offsets to other players.
- Use a bounded, short-lived spring/tween with explicit reset when dash ends, is canceled, player dies, or camera subject changes.
- FOV expansion can suggest speed but should be subtle and optional. Respect reduced-motion settings and avoid nausea-inducing shake or persistent distortion.
- Camera lag is an art-direction option, not a universal law. Test trailing, neutral and slight-lead variants with the real gameplay camera and target audience.

### Animation and frame timing

- The launch pose should visually match the actual start of movement. If the character moves instantly but the animation delays the lean, players may perceive input latency.
- Trim unnecessary anticipation and recovery frames when they make control feel slow.
- Do not rely on an animation event timestamp to determine the actual dash displacement or collision.
- Animation markers may trigger local footstep, whoosh, launch flash and presentation cues. The gameplay movement controller owns movement, collision and hit/obstacle outcome.
- Restore movement/idle locomotion blending at completion; avoid snapping into an unrelated pose.

### Audio

- Give the launch a sharp transient and a short directional air/whoosh body; optionally add a surface/foot contact on departure or landing.
- Keep the cue short enough that repeated dashes do not smear into constant noise.
- Vary pitch or layer only within controlled bounds; match perceived loudness and avoid clipping.
- Test spatialization/attenuation and local-vs-other-player mix. A local player may need stronger feedback than distant observers.

## Networking, cancellation and state recovery

- Use the existing ability/movement/network service; do not trust a client to set an arbitrary CFrame, velocity, displacement or dash duration.
- Treat local prediction as visual/control responsiveness, not permission to bypass server validation.
- Use a unique dash/request sequence if the architecture needs duplicate protection.
- Server validates character state, cooldown, allowed direction, environment, max distance/speed and obstruction handling.
- On server correction/rejection, reconcile movement without leaving ghost afterimages or a stuck camera.
- Cancel and restore presentation on death, respawn, stun, ragdoll, teleport, character removal, round reset and ability replacement.
- Ensure every pooled afterimage/Trail/Beam/camera modifier/audio instance is restored before reuse.

## Performance and QA gates

- Profile with VFX disabled, then add each visual layer separately; compare frame-time and render cost.
- Test one dash, repeated dash, many players dashing simultaneously, high-density accessories, low-end/mobile graphics and a crowded combat scene.
- Track afterimage count, rendered transparent parts, Trail/Beam segments, particles, lifetime and memory churn.
- Check overdraw on bright backgrounds and around many overlapping characters.
- Test at varied frame rates and realistic latency.
- Check controller, touch and keyboard responsiveness.
- Verify dash displacement, collision, cooldown, air reset, cancel and server reconciliation separately from visual acceptance.
- Provide reduced-motion option for camera effects and keep the character/hazard silhouettes legible.

## Workflow

1. Read the shared execution contract and inspect current Character Abilities, movement, camera, animation, networking, VFX and SFX implementations.
2. Fill the Dash Feel Tuning and Presentation Matrix template.
3. Record baseline input response, movement curve, displacement, camera behavior and performance.
4. Tune movement mechanics without VFX until the displacement is responsive and fair.
5. Tune animation timing so input, launch pose and actual movement agree.
6. Add one presentation layer at a time: audio, Trail/Beam/speed lines, bounded afterimage, optional camera response.
7. Profile transparency/overdraw and reduce visual cost before adding more layers.
8. Test latency, frame rate, collision, interruption, reset and reduced-motion behavior.
9. Record exact changed paths, measurements and target-engine evidence.

## Non-negotiable invariants

- Don't try to fix poor movement solely with VFX.
- No arbitrary client-authoritative teleport/velocity.
- No animation marker is gameplay truth for displacement or collision.
- No unbounded cloned character afterimages or transparent parts.
- Camera modifiers must reset on every cancellation/death/respawn path.
- Don't delay accepted input with a long anticipation animation unless the design explicitly requires commitment.
- No performance gain claimed without comparable MicroProfiler evidence.

## Failure modes to catch

- Dash speed is high but animation pose and camera make it read as ice sliding.
- Afterimages look good alone but tank performance with several players.
- Layered transparency produces high draw calls/overdraw.
- Camera lead makes direction predictable but reduces perceived speed; excessive lag makes aiming difficult.
- Dash animation contains too much anticipation or recovery for a move that should feel instant.
- Movement curve changes with frame rate.
- Client can send arbitrary velocity or CFrame to the server.
- Death/respawn leaves camera spring, trails, sounds or clones alive.
- VFX hides ledges, enemy projectiles, hazards or the character.

## Collaborating skills

- Character Abilities and Movement/Physics — mechanical dash behavior.
- Animation Rig — pose, marker and locomotion blend.
- Custom VFX, AI VFX Effect Forge and Layered 3D VFX Pipeline — motion accents.
- SFX Designer and Audio Cinematic Director — launch/contact cues.
- Camera Systems — trailing/lead/FOV.
- Performance Engineer and VFX QA Engineer — render cost and repeatable review.
- Security Engineer and Automated QA — server-authoritative movement and interruption tests.

## Required templates

- DASH-FEEL-TUNING-SHEET.md
- DASH-PRESENTATION-MATRIX.md
- DASH-MULTIPLAYER-PERFORMANCE-QA.md

## Research and platform baseline

- Creator reference: https://www.instagram.com/reel/DehPnhjxUvB/
- Animation Events: https://create.roblox.com/docs/animation/events
- AnimationTrack: https://create.roblox.com/docs/reference/engine/classes/AnimationTrack
- Trail: https://create.roblox.com/docs/reference/engine/classes/Trail
- Beam: https://create.roblox.com/docs/reference/engine/classes/Beam
- Debris: https://create.roblox.com/docs/reference/engine/classes/Debris
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Client-server security boundary: https://create.roblox.com/docs/scripting/security/client-server-boundary

The Reel's accessible caption exposes the five-step headline but not the complete video sequence. The skill captures the documented context and technical implications without claiming to reproduce the creator's unavailable five steps.


## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md before editing assets or game source.

**Studio route:** vfx + sfx + creative + effects_pipeline + review

Use VFX Studio for the transparent visual layers and engine-neutral recipes; use SFX Studio for transient/body/texture/tail cues; align their timing with one Creative Studio event brief or a persistent Effects Pipeline timeline. Review Studio can inspect PNG/audio telemetry and compare immutable revisions. Use the supplied spell/dash templates to record gameplay beats, state authority, visual cost and acceptance evidence.

THE STUDIOS does not execute Roblox gameplay, change a live place, set character velocity, resolve combat hits, import assets, or publish an experience. Server-authoritative movement/damage, animation events and client presentation shown in this skill are a Roblox implementation handoff; confirm them in an actual connected Studio session. Preserve source, use a new output directory, and follow the 50 MB final-media policy—short SFX are preview/development only while the current renderer cannot produce compliant short finals.


THE STUDIOS also includes a bounded local presentation example: [DashPresentationController.luau](../../integrations/roblox/movement/DashPresentationController.luau). It creates at most four local afterimage snapshots and a short optional FOV pulse; it does not set movement velocity/CFrame or validate the dash. It is a starting example, not a drop-in replacement for the game's movement/ability system. Profile it under the actual avatar/accessory and multiplayer load.

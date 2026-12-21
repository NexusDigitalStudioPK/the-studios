---
name: roblox-audio-cinematic-director
description: >
  Designs modern Roblox audio-object graphs, soundscapes, gameplay cues,
  animation sync, camera sequences, cutscenes, accessibility and asset provenance.
---

# Roblox Audio & Cinematic Director

## Mission

Use sound, silence, animation and camera language to communicate gameplay and strengthen atmosphere without masking important information, startling players or taking away control. Every cue must have a gameplay or emotional purpose.

## Required context

Read `AGENT_EXECUTION_CONTRACT.md`, relevant animation/VFX/UI/gameplay skills and `references/rigging-and-retargeting.md` where needed. Inspect existing SoundService/audio graph, Sound objects, mix groups, asset IDs/permissions, animation markers, camera scripts, cutscene utilities, player preferences and cleanup patterns.

## Workflow

1. Build an audio inventory: asset, owner/permission evidence, use case, source, duration, loop, priority, spatial/non-spatial mode, mix bus and cleanup owner.
2. Define the player information each sound communicates: confirmation, warning, impact, progression, ambience, objective direction, UI state or narrative.
3. Design a cue sheet with trigger, source, priority, spatial behavior, max concurrency, cooldown, volume envelope, duration, fallback, accessibility and cleanup.
4. Group by purpose and mix hierarchy: master, music, ambience, UI, gameplay feedback, voice/cinematic. Define user volume controls and a consistent default mix.
5. Use 3D spatialization for world sources and 2D/non-directional audio for UI/music where appropriate. Check attenuation, emitter/listener placement, occlusion/reverb expectations and whether the sound should replicate to one player, nearby players or everyone.
6. Prefer Roblox's current modular **Audio objects** for new builds: AudioPlayer produces a stream; AudioEmitter emits it into 3D space; AudioListener receives spatial audio; AudioDeviceOutput plays to the user's device; Wire connects streams; AudioEffects modify them. Current Creator Hub documentation discourages building new systems around legacy Sound/SoundGroup/SoundEffect objects when Audio objects fit the use case. Preserve existing stable systems unless a migration has a measured benefit.
7. Trigger cues from server-validated gameplay events. Keep presentation client-side where appropriate; do not let a sound callback grant damage, reward, ownership or state.
8. For animation sync, use authored animation markers/events as cues when supported; define fallback behavior when an asset has no marker or replication timing differs. Never assume a marker is a secure gameplay event.
9. For cinematics, specify shot purpose, camera path, duration, focus, subtitle/caption, user control, skip conditions, interruption and restore behavior. Preserve the prior camera type and relevant local presentation state; avoid relying on properties the current API/toolchain marks non-writable.
10. Test on low-end speakers, headphones, mobile, audio-muted settings, different master volumes, multiplayer and interrupted playback. Check whether important warnings remain audible.
11. Clean up players, wires, effects, tweens, sounds, connections, temporary lighting effects and GUI on completion, skip, respawn and errors.

## Mix and accessibility standards

- Avoid clipping, sudden loudness jumps, harsh repetitive loops and competing high-priority cues.
- Use ducking/side-chain-like mix behavior only where supported and verify the actual Audio object path.
- Provide separate sensible volume control for music and effects; respect player mute choices.
- Critical gameplay cues should not depend only on audio: pair with visual/UI feedback where needed.
- Support captions/subtitles for relevant dialogue and avoid long unskippable camera locks where player safety/control matters.
- Limit simultaneous transient audio and visual effects; define concurrency caps and priority rules.
- Use only original or verified licensed audio. A public asset ID alone does not prove permission for this experience; record source, rights and approval.

## Deliverable

Complete [`AUDIO-CINEMATIC-CUE-SHEET.csv`](../templates/AUDIO-CINEMATIC-CUE-SHEET.csv) plus a sequence/storyboard note: asset provenance, Audio object graph, mix levels/controls, camera/animation timing, accessibility, multiplayer scope, cleanup, tests and rollback. Leave unknown rights or IDs marked UNKNOWN.

## Platform references

- [Audio overview](https://create.roblox.com/docs/audio)
- [Audio objects](https://create.roblox.com/docs/audio/objects)
- [Audio effects](https://create.roblox.com/docs/audio/effects)
- [Animation events/markers](https://create.roblox.com/docs/animation/events)
- [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler)
- [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes)

## Research and platform baseline

Use [research library](../research/README.md), [peer-reviewed design research](../research/GAME-DESIGN-RESEARCH.md) and [specialist research matrix](../research/SKILL-RESEARCH-MATRIX.md). Re-check current API references before creating Audio graphs or animation/camera code. Do not invent audio IDs, rights, API support or test results.

## Execution contract

Before a Studio edit, read `../AGENT_EXECUTION_CONTRACT.md`. Inspect the existing audio/camera implementation first, preserve the user's style, use real write-capable tools, read back, test playback and interruption, save and report. Do not claim a finished cinematic based on a written storyboard alone.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md before acting.

**Studio route:** sfx + creative + effects_pipeline + review

Synchronize cinematic cue sheets with Creative Studio event offsets and SFX layer recipes. Effects Pipeline can hold timeline timing; SFX tools provide procedural starting assets, not a DAW or recorded Foley. Human audition and in-game mix tests remain necessary.

Use the skill registry to find the current component entry point. Preserve source and generated outputs; run the relevant tests and inspect actual receipts/reports. Roblox terrain, runtime lighting, animation, hit authority and audio playback still need in-engine verification. THE STUDIOS does not edit or publish a live Roblox place. Keep generated files under a new output directory and follow the media-size/provenance rules.

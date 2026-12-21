---
name: roblox-animation-rig
description: >
  Builds and repairs character and prop rigs, R6/R15 animations, Blender FBX retargeting,
  Motor6D mechanisms, and scripted camera cutscenes. Includes interruption, respawn, and
  performance testing in Roblox Studio.
---

# Roblox Animation & Rigging

Read `../AGENT_EXECUTION_CONTRACT.md`. When asked for an animation or rig change, inspect the live rig, hierarchy, animation ownership, existing Animator/AnimationController, and camera/input lifecycle. Then implement and test in Studio when available.

## Workflow

1. Identify target rig type (R6, R15, custom, or rigid prop), skeleton hierarchy, existing Motor6Ds/bones, animation assets, and target device/performance.
2. Define a pose sheet or motion plan: anticipation → action → overshoot → recovery. Specify duration, frame rate, loop behavior, and root-motion ownership.
3. Use Blender for complex weight-paint/retarget/export work and Studio for Motor6D, KeyframeSequence, Animator, and camera integration.
4. Apply transforms, verify scale/orientation, normalize organic weights, and use rigid-part weights only for rigid props.
5. Load animations through an `Animator` (not deprecated `Humanoid:LoadAnimation`).
6. For cutscenes, preserve and restore camera type, subject, FOV, movement/jump settings, active UI/input state, and clean up on skip, error, death, respawn, and player departure.
7. Playtest full run, interruption/skip, rapid re-trigger, respawn, and device layouts. Inspect screenshots/video only where needed and check console errors.

## Hard rules

- Never change a live character rig's joints or collision settings before inspecting the animation controller and dependencies.
- Do not create duplicate Animator objects or stack unbounded animation tracks.
- Do not leave `CameraType.Scriptable`, frozen movement, stuck input, or orphaned post-processing effects.
- Keep animation asset IDs as explicit placeholders in templates; do not claim an animation is uploaded or playable until verified in the target experience.

## Templates

- `scripts/blender_rig_export.py`
- `scripts/build_keyframe_sequence.luau`
- `scripts/CutscenePlayer.luau`
- `scripts/stress_test_anim.luau`
- `references/rigging-and-retargeting.md`


## Extended rigging and animation workflow (reviewed from the supplied source pack)

### Four-beat pose sheet
Before keyframing, define:
1. Anticipation.
2. Action/peak.
3. Overshoot.
4. Recovery/settle.
For loops, start and end poses must match. Record FPS, duration, easing and root-motion ownership.

### Rigid props
For doors, chests, levers and traps, locate pivots at the real hinge. Split rigid pieces into separate named parts and use rigid weights/joints rather than organic deformation. A direct Studio Motor6D hinge can be appropriate, but setting Anchored/CanCollide or adding joints changes physics: inspect existing assemblies and constraints first and get approval for broad or risky changes.

### FBX/retargeting
Export only intended meshes/armature. Keep leaf bones off unless specifically required. Verify axis and scale with a test import. Exact Blender global scale depends on import pipeline; do not assume 0.01 or any universal value. Keep original .blend sources and inspect imported rig orientation, bone names, pivots and attachments.

### R6/R15/Mixamo
Inspect the actual rig hierarchy and animation ownership. Use a mapping reference as a starting point, not an automatic retarget truth. Always load through an Animator, not deprecated Humanoid:LoadAnimation. Use animation priorities deliberately and stop/fade superseded tracks to avoid stacked loops.

### Stress and cleanup gate
Test full playback, early interruption, rapid re-trigger, death/respawn and player departure. Cutscenes must restore CameraType, CameraSubject, FieldOfView, movement, input, UI and post-processing even when a callback errors or the player skips. Capture the result and inspect console output.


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

## Animation Editor and external authoring handoff

Use Studio's Animation Editor as the baseline handoff because it is available in the Roblox toolchain. If the project already uses an external plugin such as Moon Animator, treat it as an optional authoring dependency: verify the installed version, owner/license, rig compatibility and export result; do not require a paid or unknown-cost plugin under the $0 default.

Every animation handoff should include:
- Rig contract: R6/R15/custom type, hierarchy/joint names, scale, neutral pose and root-motion owner.
- Clip ID/name, intended owner/permissions, loop/priority, duration and start/end pose expectation.
- Timeline notes for anticipation, action, recovery and exact marker names/times used by gameplay or audio.
- Required animation weight/blend behavior and which other tracks must stop/fade.
- Export/import format, source project path and a known-good test place/version.
- Evidence: Studio preview, runtime Animator playback, marker receipt and interruption/respawn cleanup.

Do not let an animation marker decide damage, rewards or other server-owned gameplay. Before publishing/uploading a clip, verify the correct creator/group ownership and permissions and obtain required user approval.

### Handoff verification
1. Open the receiving rig and confirm the exact joint/bone hierarchy; repair the rig contract before retargeting.
2. Preview in Animation Editor (or the existing authorized external workflow), then import/play through the actual Animator.
3. Confirm clip permission and asset ID in the target experience rather than copying an ID from another creator context.
4. Test blend/priority with the real locomotion/combat tracks, markers at expected times, interruption, death/respawn and repeated playback.
5. Save the editable source and a concise change note; record plugin/version when external authoring was used.

Definition of done: a teammate can identify the intended rig, clip/version, marker contract, ownership, import steps and cleanup behavior without guessing.


## THE STUDIOS execution adapter

This specialist is integrated with THE STUDIOS asset pipeline. Read the local execution contract at `../AGENT_EXECUTION_CONTRACT.md` and inspect the current studio code before production.

**Studio route:** three_d + creative

Use the matching generator or shared pipeline; preserve source files and use a new output directory. For a combined event, use `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>`. For a persistent VFX/SFX timeline, use `python -m studios.effects_pipeline.server` and its MCP server. For review, use `python -m studios.review.mcp_server`.

THE STUDIOS creates and inspects asset source/output packages; it does not control an open Roblox Studio session, upload assets to Roblox, edit a live place or publish an experience. Roblox runtime instructions in this skill are a handoff contract for the user or a separately connected Roblox Studio agent.

Respect the 50,000,000-byte final-media policy and the current renderer limits. Development previews are not production finals; do not pad media to satisfy the size floor. See `docs/effects-quality-standard.md` and `studios/media_policy.py`.

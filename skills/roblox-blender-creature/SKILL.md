---
name: roblox-blender-creature
description: >
  Converts a user's reference image into a clean Roblox-ready creature, pet, character,
  or prop asset through an optional local image-to-3D pipeline, Blender cleanup, inspection,
  and calibrated FBX export. Use for image-to-3D creature and pet workflows or when the user
  explicitly requests this Blender creature pipeline.
---

# Roblox Blender Creature Pipeline

Read ../AGENT_EXECUTION_CONTRACT.md before touching Blender or Roblox Studio. This is a specialist for reference-image-to-3D asset creation; it complements, rather than replaces, roblox-detailed-modeling.

## Mission

Create an original, game-ready model from the user's reference images. Use an optional local image-to-3D model for the initial shape, then inspect and clean the geometry in Blender, prepare a calibrated export, import to a staging area in Roblox Studio, and verify the result in the actual game context.

Do not stop after describing the workflow when the required tools and files are available. Do not claim an asset was generated, exported, imported, or tested unless that step actually happened.

## When to use this skill

Use this skill for:
- Reference-image-to-creature, pet, mascot, character, or organic prop modelling.
- Separating a model into useful colourable parts.
- Blender mesh cleanup, orientation, scale checks, topology reduction, and FBX preparation.
- Optional Roblox-style stud overlay on MeshParts.

For hard-surface hero weapons, buildings, vehicles, tools, and detailed props, use ../roblox-detailed-modeling/SKILL.md. For rigging or animation, combine with ../roblox-animation-rig/SKILL.md. For gameplay effects, route to ../roblox-custom-vfx/SKILL.md.

## Prerequisite and cost gate

The image-to-3D stage is OPTIONAL, not a requirement for every machine.

Before attempting it, inspect the actual machine and installed software:
- Blender 4.2 or newer.
- A working Blender MCP connector or another confirmed way to execute Blender Python.
- Hunyuan3D-2 installed locally, with its model weights already available.
- A compatible NVIDIA GPU with at least 8 GB VRAM is the upstream project's stated baseline; confirm the actual GPU and available VRAM rather than assuming.
- Python dependencies required by the local Hunyuan3D installation, including its own PyTorch/CUDA build and Pillow.

If any requirement is missing, do not install software, download model weights, change drivers, or use cloud inference automatically. Report the precise missing prerequisite and continue with an available free Blender/Studio modelling workflow where practical. Do not imply that every laptop can run Hunyuan3D. In particular, do not assume a Dell Latitude 5480 or integrated graphics system meets the GPU requirement.

Hunyuan3D model weights and first-run components can be large. Downloading them requires explicit user approval. Do not use paid APIs, paid assets, subscriptions, or unknown-cost generation services under the repository's $0 / 0 Robux policy.

Hunyuan3D is governed by the Tencent Hunyuan Community License. Check its current terms and commercial-use restrictions before using generated output commercially. The copied helper scripts are MIT-licensed; that MIT license does not relicense Hunyuan3D weights or dependencies.

## Reference-image preparation

1. Inspect all user-provided references and identify the intended subject and deliverable.
2. For Hunyuan3D, select one clear full-body view (front three-quarter is usually best). Do not feed an entire multi-view sheet to the shape generator.
3. Crop the selected view with a small margin; keep other angles and the colour palette for visual checking after generation.
4. Record target type, approximate target height/width, desired part separation, style, intended animation, pivot, collision intent, and Studio destination.
5. Keep the original reference and source files unchanged. Record provenance and user permissions for any supplied or third-party reference.

## Build workflow

1. **Inspect tools and project.** Confirm Blender is connected and identify the correct Studio place and studio_id when Studio work is needed. Inspect existing asset naming, rig, scale, pivot, attachments, import paths, and model conventions.
2. **Preflight generation.** Check GPU, VRAM, local Hunyuan3D installation, model cache, input image, output directory, and available disk space. The generation helper defaults to local-only model loading. Set its explicit download flag only after the user approves downloading missing weights.
3. **Generate a base mesh.** Run scripts/hy3d_shape.py only after the preflight passes. A generated mesh is a starting point, not a finished asset. Try alternate seeds only when needed and retain the best result.
4. **Clean in a dedicated Blender collection.** Run scripts/blender_cleanup.py inside Blender with GLB, NAME, HEIGHT, and TRIS configured. It must not clear the scene or replace a pre-existing collection unless the user has approved replacement and the explicit replacement flag is set.
5. **Review before export.** Compare front, side, back, and three-quarter renders against the reference. Inspect silhouette, face, limbs, small details, normals, non-manifold areas, loose fragments, and topology. If orientation cannot be inferred reliably, rotate manually; do not blindly guess the head direction.
6. **Export a test asset.** Use scripts/export_roblox_fbx.py with an explicit output path and calibrated GLOBAL_SCALE. Do not assume a universal Blender-unit-to-stud or FBX scale factor. First export a simple reference block, import it into a staging area, measure it in Studio, then set and record the project-specific scale.
7. **Import and verify in Studio.** Import into a new staging folder/model, never over the live asset by default. Check scale, orientation, pivot, materials, mesh count, collision, performance, and any intended interactions. Compare against the measured rig or reference object in the actual place.
8. **Polish and hand off.** Split parts only when there is a clear material, animation, or gameplay reason. Supply the colour palette as hex values when requested. Preserve the .blend source, reference, exported file, settings, and rights/provenance notes.

## Blender cleanup safety

The cleanup script works only on the newly imported mesh and a named collection. It must:
- Refuse to clear a non-empty collection unless REPLACE_OWN_COLLECTION is explicitly enabled for a collection known to belong to this task.
- Refuse missing/invalid input paths, non-positive height, non-positive triangle targets, and imports with no mesh.
- Keep the rest of the Blender scene untouched.
- Apply orientation and scaling only to the imported mesh.
- Avoid claiming the final Roblox triangle or mesh limits from an old tutorial. Check current Creator Hub limits and profile the target experience.
- Leave export as a separate, explicit step.

## Export and Roblox import safety

- Never overwrite an existing FBX unless ALLOW_OVERWRITE is explicitly true after confirming the target.
- Keep the Blender project and source mesh; do not export or upload automatically.
- Use the reference-block calibration workflow. The upstream source's original 0.01 export scale is not a universal default.
- Import to a staging location and verify the actual Studio result before replacing anything.
- Never mass-change Anchored, CanCollide, CanTouch, CanQuery, Massless, welds, pivots, or attachments without inspecting the specific assembly and getting approval where required.

## Optional stud overlay

scripts/roblox_studs.luau is a Roblox Studio Command Bar helper. It is dry-run by default. Upload assets/studs_overlay.png yourself through an authorized Studio asset workflow, confirm the asset ID, then set APPLY_CHANGES = true after checking the selected target. The script only replaces textures tagged as its own generated overlay; it does not delete unrelated textures.

## Quality gate

An asset is complete only when:
- Its source/reference and rights are recorded.
- The Blender scene remains intact outside the task collection.
- Scale and orientation are validated against a Studio reference.
- Mesh and material appearance are checked from useful angles.
- Import, pivot, collision, attachment, and interaction are verified as relevant.
- The asset runs acceptably in the target experience and on supported devices.
- The .blend and export are saved in the agreed location.
- Remaining limitations are stated honestly.

## Required completion report

Report:
- Target asset and Roblox place (if Studio was used).
- References and source/provenance inspected.
- Hardware/software prerequisite results, including whether Hunyuan3D was available.
- Exact Blender collections, files, scripts, and Studio paths changed.
- Export scale calibration and import checks.
- Visual/functional tests actually run.
- Whether the .blend was saved, the asset was imported, or the place was published.
- Cost: confirm no unapproved downloads, paid services, or Robux were used.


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

This specialist is integrated with THE STUDIOS. Read ../AGENT_EXECUTION_CONTRACT.md and inspect current assets/code before production.

**Studio route:** three_d

Use the selected-object Blender/export workflow for creature and pet source. Preserve the Blender master; generate/import GLB or FBX separately and complete Roblox importer, rig and target-device checks.

Use a new output directory and preserve originals. For coordinated outputs use `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>`. Use the persistent Effects Pipeline for VFX/SFX timeline work and Review Studio for measured PNG/WAV inspection. Blender helpers are examples run inside Blender; they do not run in ordinary Python and do not automatically upload to Roblox.

THE STUDIOS generates and packages assets; it does not control a live Roblox Studio session, modify a published place, upload assets or publish an experience. Runtime, animation and target-device checks remain explicit handoff tasks. Follow docs/effects-quality-standard.md and the 50 MB per-final-media policy; never pad outputs.

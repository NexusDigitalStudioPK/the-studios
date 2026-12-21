---
name: roblox-detailed-modeling
description: >
  Creates detailed Roblox 3D models, skins, props, weapons, architecture, pets, and vehicles using
  Blender bpy/bmesh or Roblox Studio procedural tools. Includes blueprint-first scale, pivots,
  UV/PBR, export/import, parity, collision, and in-Studio verification.
---

# Roblox Detailed Modeling

Read `../AGENT_EXECUTION_CONTRACT.md` before edits. For a user request to build a model, perform the work in Blender/Studio when those tools are actually available; do not return only a modeling recipe.

## Workflow

1. Inspect the place and find existing assets/skins that the new model must match. Confirm whether the asset is a Tool, character accessory, environment prop, vehicle, or structural piece.
2. Create a blueprint: target dimensions in studs, intended silhouette, component list, pivot/grip, material zones, collisions, attachment names, and performance tier.
3. Choose Blender `bpy/bmesh` for detailed custom geometry or Studio's available procedural model/mesh tools for simpler models. Check tool availability and cost before using generated assets.
4. Build a low-detail blockout and validate scale against the actual R15/target object before adding detail.
5. Add bevels/curves/secondary forms only when they improve silhouette and readability. Avoid decorative trim that floats, intersects, or harms collision.
6. UV unwrap and create PBR maps only when supported by the target pipeline. Apply transforms, recalculate normals, validate orientation, pivots, material maps, and collision.
7. Import into Studio, compare scale/attachments/grip/pivot to the original, and use a copy or backup before replacing anything.
8. Playtest equipping/holding/interaction if relevant. Capture at least three useful views and inspect output/errors.

## Hard constraints

- Treat Blender export scale and orientation as project-specific; verify the first test import against a Studio reference block before detailing.
- Never assume R15 dimensions apply to every rig or game.
- Do not auto-anchor, unanchor, weld, or rewrite collision settings on an entire model without inspecting its hierarchy and constraints.
- Preserve skin parity when replacing a variant: bounding dimensions, pivot, attachments, grip, and animation compatibility.
- Split meshes to comply with current Roblox limits; check the latest official asset/import docs instead of relying on stale triangle budgets.
- Do not upload copyrighted designs or unlicensed reference assets.

## Bundled skill assets

The three portable helpers are in `assets/`:
- `assets/blender_katana_generator.py` — non-destructive, collection-scoped katana blockout.
- `assets/blender_export_fbx.py` — selected-object-only FBX export helper.
- `assets/verify_model.luau` — read-only model/Tool structure and parity verifier.
- `assets/README.md` — usage and canonical-source notes.
- `../references/blender-and-studio-pipeline.md` — blueprint, scale, pivot, import and parity workflow.

These skill-local files are synchronized copies of the repository-root `scripts/` templates; CI verifies they remain identical. Inspect every script and replace example target names/paths using observed project data. The verifier is read-only; export remains a deliberate separate step.


## Included asset usage and validation

The three starter scripts are under `scripts/`. `blender_katana_generator.py` creates a placeholder blockout only; measure the actual target and tune dimensions/pivot before export. `blender_export_fbx.py` exports only the selected objects and writes to a local Blender-relative path; inspect the result in Studio before replacing anything. `verify_model.luau` is read-only and requires `TARGET_PATH` to be changed to an observed hierarchy. Run Blender scripts inside Blender's Python environment, then validate Luau in Studio. These scripts do not upload assets or make a finished production-ready model by themselves.

## Specialist delegation

For a reference-image-driven creature, pet, mascot, or organic prop, delegate the initial image-to-3D and Blender cleanup pipeline to `../roblox-blender-creature/SKILL.md`. Continue using this skill for target-specific dimensions, pivots, attachments, materials, collision, Studio staging, and final gameplay verification. The Hunyuan3D stage is optional and must pass the specialist's hardware, licensing, download-approval, and $0-budget checks.

## Extended modeling craft standards (reviewed from the supplied source pack)

### Blueprint and silhouette
Before creating geometry, record:
- Intended use (Tool, Accessory, environment prop, building, vehicle, pet, or skin).
- Observed target dimensions, rig type, attachment/grip positions, pivot, collision and expected interaction.
- Silhouette at thumbnail/gameplay distance, secondary forms, material zones, and performance budget.
- For a skin, the original asset's extents, pivot/PivotOffset, Tool grip, and named attachment frames.

Do not assume an R15 dummy size or universal stud-to-metre conversion. Measure the actual reference in Studio and validate a low-detail import before detailing.

### Shape language
- Hero weapons should have a readable profile, taper and controlled cross-section. For a katana-like blade, a four-point ridge/diamond profile, gentle curvature (sori), tip taper, guard, collar, grip and wrap elements can create a more convincing result than a flat blade.
- Architectural props can use layered construction: base/plinth, recessed body/panels, crown/cap, brackets, seams and fasteners. Avoid floating trim and intersections that create z-fighting.
- Curves, bevels and smooth shading should support the intended style. Never add detail merely to increase polygon count.
- Keep collision geometry simpler than the visible hero mesh when appropriate.

### UV and surface appearance
Use clean UV islands with suitable margins, consistent texel density, correct normal orientation, and no unintended overlaps when texture baking. Apply PBR maps through a SurfaceAppearance only when the target mesh and import pipeline support them. Verify color map color space and normal/roughness/metalness map assignments in Studio. Use material contrast intentionally (metal vs cloth/wood) rather than a single glossy material for everything.

### Skin parity verification
Compare the new asset against its original:
- GetExtentsSize and pivot/PivotOffset.
- Tool.Grip and attachment names/CFrames.
- Hand alignment in actual equip animation.
- Collision, weight/mass, and interaction behavior.
Do not auto-weld or alter anchored/collision settings across every descendant. Inspect each assembly and use a deliberate, reversible joint plan.

### Model visual gate
Inspect at least three views where relevant: full silhouette beside the real rig/reference, three-quarter view, and grip/attachment/detail close-up. Test import, equip, collision and interaction in Play mode. Fix observed defects; do not claim quality solely from a generated mesh or source code.


## Research and platform baseline

Use the repository's central [research library](../research/README.md) and [skill research matrix](../research/SKILL-RESEARCH-MATRIX.md) as the shared evidence index. Re-check current Creator Hub documentation before using changing APIs or platform policy. Research findings are design inputs, not guarantees of Roblox-specific outcomes. Relevant sources:
- Performance optimization: https://create.roblox.com/docs/performance-optimization
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- use provenance/asset-rights records and verify import behavior in current Studio.

Apply only what fits the inspected project. Separate verified facts, observations, research findings, hypotheses and unknowns. Never invent APIs, asset IDs, analytics, performance wins or test outcomes. CI is not proof of in-Studio correctness.

## Production-ready mesh handoff

- Keep a documented real-world-to-studs scale, origin/pivot, forward/up axes, naming and attachment convention. Apply transforms before export where the rig/animation workflow permits.
- Separate render geometry from collision intent. Use simple collision proxies for ordinary props; reserve high-fidelity collision decomposition for objects whose gameplay truly requires it.
- Check topology, normals, UVs, texture/material count, PBR maps, transparency, skin weights, rig hierarchy and animation export before importing.
- Use supported Studio Importer formats (.fbx, .gltf/.glb or .obj as appropriate); inspect the import preview and every warning rather than assuming parity with Blender.
- Choose `RenderFidelity` and `CollisionFidelity` intentionally. Precise collision generally has a higher compute cost; test contact, doorways, cavities and moving-object behavior in Studio.
- Keep high-detail source files in the external art pipeline and import only game-ready assets into the place. Track source file, version, license/provenance and Roblox asset ID in the asset register.
- Do not invent universal triangle, texture-size or memory budgets. Measure the actual asset family on the weakest supported device and with the target number of simultaneous objects.

See `../research/PHYSICS-TERRAIN-3D-WORLD.md` and `../templates/ASSET-IMPORT-CHECKLIST.md` for current source and handoff criteria.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md and inspect current source assets before production.

**Studio route:** three_d + creative

Plan dimensions, named parts, silhouette, materials, topology and collision; generate a primitive prototype or hand off source to Blender/Sculta modeling. The standalone GLB backend is primitive-only and must not be described as full high-poly sculpting.

Use the relevant generator or persistent pipeline rather than duplicating renderer logic. For 3D, run `python -m studios.three_d.three_d_studio generate --script <source.sculta> --output-dir <new-output>`; for VFX use `python -m studios.vfx.vfx_studio` or the engine-neutral VFX MCP; for cross-domain events use Creative Studio; for media inspection use Review Studio. Do not overwrite the editable source or reuse an output directory containing user assets.

THE STUDIOS does not edit/publish a live Roblox place. Treat generated Luau/GLB/PNG as handoff assets until actual Studio import, playback, visual checks and target-device profiling are performed. Respect the 50 MB final-media gate and never pad content.

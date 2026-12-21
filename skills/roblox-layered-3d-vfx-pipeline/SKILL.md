---
name: roblox-layered-3d-vfx-pipeline
description: >
  Reconstructs complex layered 3D game effects from references or Unreal/Niagara source
  into original Roblox-ready meshes, textures, particles, beams and trails, with depth,
  timing, gameplay synchronization, multi-angle review and measured performance QA.
---

# Roblox Layered 3D VFX Pipeline

## Mission

Read the shared execution rules in ../AGENT_EXECUTION_CONTRACT.md before acting.

Turn a complex reference effect—especially a layered Unreal Engine/Niagara effect—into an original, readable and performant Roblox effect. The output is not a flattened screenshot or an imported Unreal system: it is a documented reconstruction made from Roblox-supported assets and runtime components, with depth, independent motion, controlled transparency, timing, gameplay integration and cleanup.

This skill is informed by YorusDevs' Reel about rebuilding a flat-looking flipbook effect as layered 3D depth and the linked longer tutorial. The public tutorial demonstrates separating effect components/layers, rebuilding selected pieces as 3D geometry, retaining color and shape, and checking the result from more than one camera angle. It is a workflow reference, not a promise that Niagara assets can be imported directly into Roblox.

**Budget: $0 / 0 Robux.** Prefer Blender, Roblox Studio, local tools already installed and existing project assets. Never require paid plugins, paid asset packs, paid AI services or a marketplace purchase. If an optional tool is unavailable, provide a manual or Roblox-native route.

## When to load

- A flipbook/sprite effect looks flat and needs depth or parallax.
- A VFX reference contains multiple rings, streaks, ribbons, shards, cores, smoke, glows or impact layers.
- A user wants to translate an Unreal/Niagara effect into Roblox.
- A Roblox effect needs an art-to-runtime pipeline, layer inventory or multi-angle QA.

## Scope boundaries

- This skill owns VFX reconstruction and asset composition. Gameplay authorization belongs to Gameplay/Combat/Security; shared runtime effect lifecycle belongs to Custom VFX; audio mix belongs to SFX; source mesh quality belongs to Detailed Modeling/Asset Pipeline; measured runtime budget belongs to Performance Engineer.
- Niagara emitters, modules, renderer settings, Unreal material graphs and Niagara simulations do not execute in Roblox. Rebuild their visual intent with supported Roblox instances and assets.
- Do not assume a Niagara system can be exported as a complete Roblox-ready model. Export or recreate individual source meshes/textures where the source project permits, then validate each asset independently.
- Preserve originality. Do not reproduce proprietary artwork, logos, exact assets or protected character designs from a reference.

## Required inspection

Before editing:
1. Identify the target place, existing VFX service/module, asset folders, event contracts and current effect lifecycle.
2. Inspect the reference and write a visual beat breakdown: silhouette, focal point, direction, duration, color, rhythm, camera relationship and intended gameplay meaning.
3. If Unreal source is supplied, record engine version, Niagara system/emitter names, renderer types, materials, mesh references, texture dependencies and export permissions.
4. If only a video/image is supplied, mark hidden geometry, exact timing and material behavior UNKNOWN rather than inventing them.
5. Capture the existing effect in Studio at baseline quality settings and record current instance/particle counts and observed frame-time impact where measurable.

## Layer extraction and reconstruction

### 1. Build a layer inventory before modeling

Separate the effect by visual job, not merely by every source emitter. Common layers include:
- Core / focal form: the energy source, impact center or readable hit location.
- Primary silhouette: large ring, slash, crescent, burst, wave or directional shape.
- Secondary geometry: fragments, blades, arcs, ribbons, orbiting pieces or shock rings.
- Fine detail: sparks, motes, small streaks and debris.
- Atmosphere: smoke, dust, haze or soft glow.
- Ground/contact: decals, radial ground wave, scorch or impact marker.
- Motion accents: trails, beams and transient streaks.

For every layer record purpose, source asset, geometry, world scale, orientation, pivot, depth offset, color, transparency behavior, material/texture, lifetime, motion curve, emission count, attachment and cleanup owner. Use the Layered VFX Layer Inventory template.

### 2. Decide what should be 3D, 2D or procedural

- Use MeshParts for persistent volumetric silhouettes, blades, rings, shards, stylized shapes and geometry that must hold up during camera orbit.
- Use ParticleEmitter for many short-lived sparks, smoke puffs, motes and repeated small sprites. Use texture sheets only when frame layout and alpha are validated.
- Use Beam for controlled ribbons, arcs and line-like energy between attachments; use Trail for motion history behind moving attachments.
- Use BillboardGui/SurfaceGui only when a deliberately camera-facing graphic is appropriate; do not use it to disguise a required 3D silhouette.
- Use Decal/Texture for ground/contact marks where surface projection is sufficient.
- Use PointLight/SpotLight sparingly for local illumination; a glow texture is not equivalent to lighting the world.
- Avoid turning every layer into a MeshPart. Choose the cheapest representation that preserves the visual job.

### 3. Rebuild source meshes and textures

- In Blender, create or clean each geometry layer separately. Apply transforms, set pivots/origins intentionally, name objects by effect/layer, remove hidden/internal faces where safe, and keep topology appropriate to silhouette.
- Use UVs and baked textures for stylized gradients, masks, erosion and color breakup that Roblox materials cannot reproduce directly.
- Roblox does not execute Unreal material graphs. Bake or recreate only the visual features actually needed; document any lost shader behavior.
- For a source flipbook, verify frame dimensions, alpha, padding, frame order, playback direction and frame rate. Do not stretch a 2D sheet over a 3D mesh unless the UV mapping and intended projection support it.
- Export one asset at a time, preserve editable Blender source, and validate scale, orientation, normals, texture paths and collision settings in Studio.
- Use MeshPart collision settings appropriate to a cosmetic effect; most transient VFX geometry should not create gameplay collision or touch events.

### 4. Assemble depth deliberately

- Establish a stable effect origin and a clear local coordinate convention (forward, up, radial plane).
- Offset layers enough to avoid z-fighting, but not so far that the effect looks like unrelated floating parts.
- Vary scale, orientation, curvature, parallax and motion across layers. A stack of coplanar cards is still a flat effect.
- Keep the focal layer readable at gameplay distance; fine detail must not overpower the primary silhouette.
- Handle transparency ordering carefully. Overlapping transparent MeshParts and particles can sort unexpectedly; test different camera positions and simplify overlapping alpha surfaces if artifacts persist.
- Use attachments for local motion and Beams/Trails; avoid per-frame loops when TweenService, animation tracks or built-in emitter properties are sufficient.
- Define a single owner for start, cancellation, pooling, and cleanup. Every temporary instance must have a bounded lifetime and be cleaned on interruption.

## Roblox runtime and gameplay integration

- Use an existing VFX service/event contract where present; do not create a second parallel effect framework.
- Server validates the gameplay outcome and sends a compact effect identifier plus validated transform/parameters. The client renders cosmetic detail; never trust a client-reported hit, damage, reward or cooldown.
- Whitelist effect IDs and validate vectors, numbers, ranges and rate limits. Never let a remote choose arbitrary asset IDs, create arbitrary instances or replicate unbounded particle counts.
- Use local-only camera shake and screen effects where appropriate. Respect reduced-motion preferences and preserve combat readability.
- Synchronize visual beats to authoritative gameplay events or animation markers; never let the VFX itself decide whether an attack hit.
- Define interruption behavior for death, respawn, character removal, effect cancellation, streaming changes and player leaving.

## Multi-angle visual review

Review the effect from:
1. intended gameplay camera and distance;
2. close-up front and side;
3. 45-degree orbit;
4. rear view;
5. top-down;
6. low graphics quality and mobile-sized viewport;
7. crowded combat with multiple overlapping effects.

Check silhouette, depth, clipping, z-fighting, alpha sorting, color contrast, screen coverage, particle density, timing, readability and whether the effect obscures targets or objectives. Compare against the reference only for broad visual intent; preserve original art.

## Performance and acceptance gates

- Record before/after instance counts, active emitters, particles-per-emitter, mesh/texture sizes, effect lifetime and frame-time evidence on the same device/quality setting.
- Profile worst-case simultaneous effects, not just a single showcase instance.
- Bound emission, lifetime and concurrent instances. Pool only when measured churn justifies it; reset every mutable property before reuse.
- Test repeated triggers, rapid cancellation, player removal, respawn, streaming and maximum expected concurrent combat.
- Do not claim a frame-rate improvement without comparable measurements. Do not invent universal particle or triangle budgets; derive budgets from target devices and measured scene conditions.

## Workflow

1. Read the Agent Execution Contract and inspect the target project read-only.
2. Complete the visual brief and layer inventory.
3. Choose 3D/2D/procedural representation for each layer and identify unsupported source behavior.
4. Build and validate source meshes/textures in Blender or existing local tools.
5. Import to a disposable Studio place first; verify scale, UVs, materials, alpha, orientation and asset permissions.
6. Assemble layers under the existing VFX service and validated event contract.
7. Add timing, cancellation, cleanup and reduced-motion behavior.
8. Capture all required camera/device views; profile the worst-case effect stack.
9. Fix visible defects and rerun tests; preserve source assets and record exact changed paths.

## Non-negotiable invariants

- No direct Niagara runtime/import compatibility claims.
- No client authority over combat outcomes.
- No unbounded emitters, loops, instances or lifetimes.
- No hidden collision or gameplay touch behavior on cosmetic meshes.
- No unreviewed overwrite of existing assets or VFX services.
- No fake Studio validation, performance claims or asset IDs.

## Failure modes to catch

- Flat stack of cards presented as 3D reconstruction.
- Coplanar meshes causing z-fighting.
- Alpha sorting artifacts hidden by a single camera screenshot.
- Missing textures, broken UVs, incorrect normals or scale after import.
- Unreal-only shader behavior assumed to survive export.
- Effect rendered on server with unnecessary replication load.
- Remote accepts arbitrary effect IDs, transforms or counts.
- Cancellation leaves particles, lights, connections or camera effects alive.
- Effect obscures enemies, hit feedback, UI or objective markers.

## Collaborating skills

- AI VFX Effect Forge — idea-to-effect pipeline and iterative critique.
- AI Anime VFX and Sprite Art Director — 2D/flipbook authoring.
- Custom VFX — runtime service and event architecture.
- Detailed Modeling and Asset Pipeline Engineer — mesh production/import.
- VFX QA Engineer and Performance Engineer — visual and runtime verification.
- Security Engineer and Game Builder — trusted triggers and actual Studio implementation.

## Required templates

- ../templates/LAYERED-VFX-LAYER-INVENTORY.md
- ../templates/LAYERED-VFX-IMPORT-CHECKLIST.md
- ../templates/LAYERED-VFX-REVIEW-MATRIX.md

## Research and platform baseline

- Shared research library: ../research/README.md and ../research/SKILL-RESEARCH-MATRIX.md.

- Roblox MeshPart: https://create.roblox.com/docs/reference/engine/classes/MeshPart
- Roblox ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox Beam: https://create.roblox.com/docs/reference/engine/classes/Beam
- Roblox Trail: https://create.roblox.com/docs/reference/engine/classes/Trail
- Roblox SurfaceAppearance: https://create.roblox.com/docs/reference/engine/classes/SurfaceAppearance
- Roblox asset import: https://create.roblox.com/docs/art/modeling/3d-viewport
- Roblox client/server boundary: https://create.roblox.com/docs/scripting/security/client-server-boundary
- Roblox MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Creator reference: https://www.instagram.com/reel/DhL0yhVKQtv/
- Linked tutorial: https://www.youtube.com/watch?v=PCqbjtha_6o

Re-check current API properties and import limits before implementation. The creator video is a workflow reference; Roblox documentation defines runtime behavior.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md and inspect current source assets before production.

**Studio route:** three_d + vfx + creative + review

Use 3D Studio/Blender helpers for source meshes, VFX Studio for flipbooks and recipes, then assemble/inspect layers in the target game. Niagara and Unreal material graphs are not Roblox runtime formats; preserve layer inventory, import evidence and camera-angle QA.

Use the relevant generator or persistent pipeline rather than duplicating renderer logic. For 3D, run `python -m studios.three_d.three_d_studio generate --script <source.sculta> --output-dir <new-output>`; for VFX use `python -m studios.vfx.vfx_studio` or the engine-neutral VFX MCP; for cross-domain events use Creative Studio; for media inspection use Review Studio. Do not overwrite the editable source or reuse an output directory containing user assets.

THE STUDIOS does not edit/publish a live Roblox place. Treat generated Luau/GLB/PNG as handoff assets until actual Studio import, playback, visual checks and target-device profiling are performed. Respect the 50 MB final-media gate and never pad content.

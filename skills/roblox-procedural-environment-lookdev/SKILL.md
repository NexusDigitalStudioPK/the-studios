---
name: roblox-procedural-environment-lookdev
description: >
  Builds polished Roblox environments by translating procedural 3D rendering techniques
  into supported terrain, meshes, PBR materials, foliage placement, lighting, shadows,
  ambient occlusion, water flow, particles, atmosphere, light shafts and bloom, with
  low-end device fallbacks and measured performance review.
---

# Roblox Procedural Environment Lookdev

## Mission

Turn a blockout or procedural world into a visually coherent, production-ready Roblox environment. Treat visual polish as a sequence of controlled systems—not a pile of effects. This skill owns the look-development pipeline: terrain/material response, vegetation composition, environment lighting, water motion, atmospheric depth, light shafts, post-processing, and performance-aware presentation.

The creator reference is the 20x AI Engineer Reel “I asked AI to make a floating island” (https://www.instagram.com/reel/DhM8iCeN-4o/). Its accessible caption describes a Three.js/WebGL procedural floating island and lists ten changes: displacement mapping with triplanar texturing, instanced foliage, image-based lighting/tone mapping, PCSS soft shadows, ambient occlusion, flow-map waterfall, soft particles, height fog, volumetric light, and bloom. The video itself was not playable in the inspected page; this skill translates the ten captioned techniques into Roblox equivalents and clearly distinguishes exact support from approximations. The Reel's reported 40 FPS is the creator's own Three.js result, not a Roblox performance target or guarantee.

Budget: $0 / 0 Robux. Prefer Roblox Studio, Blender and tools already available locally. Do not require paid vegetation packs, plugins, AI subscriptions, texture services or external rendering tools. If an asset/tool is unavailable, provide a procedural or hand-authored Studio fallback.

## When to load

- A procedural world, floating island, biome, cliff, forest, waterfall or vista needs visual polish.
- Environments look flat, repetitive, too clean, muddy, over-lit or disconnected from their setting.
- A team wants to translate Three.js/WebGL look-development keywords into Roblox Studio.
- Foliage density, terrain/material detail, fog, lighting or post-processing causes performance problems.
- The environment needs an art direction that works at the intended gameplay camera and across device quality levels.

## Ownership and boundaries

- This skill coordinates visual cohesion and look development.
- Terrain Builder owns terrain sculpting, voxel editing and biome material construction.
- Procedural Content Engineer owns deterministic generation algorithms, seeds and constraint-safe world generation.
- World Architect and Level Design own spatial flow, landmarks, player routes and playable composition.
- Detailed Modeling and Asset Pipeline own mesh creation, import, naming, provenance and collision settings.
- Environment Lighting Artist owns lighting/post-processing implementation; this skill creates the joined-up look-development plan and validates the entire stack.
- Performance Engineer and Automated QA own profiling and repeatable performance/functional verification.

Do not create a second terrain generator, foliage placement framework, lighting controller or asset catalogue if the project already has one. Extend the current architecture in focused changes.

## Required inspection

Before changing the place:

1. Inspect the current map, terrain, asset folders, lighting stack, post-effects, vegetation assets, water implementation and existing environment-generation scripts.
2. Record target devices, expected camera height/distance, gameplay paths, streaming settings, graphics-quality coverage and target frame-time objective.
3. Capture a baseline from the same fixed camera positions. Record lighting settings, terrain/mesh counts, visible foliage density, texture use, particle counts and MicroProfiler evidence where available.
4. Identify art-direction anchors: time of day, key/fill/rim light, dominant hue, material roughness, fog distance, visual focal point and silhouette.
5. Mark unavailable reference details as UNKNOWN. Do not infer exact shader graphs, geometry, or procedural seeds from a short Reel.

## The ten rendering techniques, translated correctly

Use the environment rendering mapping matrix template to record the chosen implementation and its fidelity limits.

### 1. Displacement mapping and triplanar-looking rock

- Use actual mesh displacement in Blender or a heightmap/voxel workflow when the silhouette must change.
- For surface-only detail, use PBR maps through SurfaceAppearance on MeshParts or supported TerrainDetail maps/MaterialVariants for terrain.
- TerrainDetail normal maps can add bumps, cracks and dents to lighting without adding polygons. They do not move the terrain silhouette.
- Roblox PBR maps are UV/tangent-space based; do not claim a SurfaceAppearance setting provides arbitrary shader-based triplanar mapping. If triplanar projection is needed, bake a world-aligned/triplanar result into a UV texture in Blender or another local content tool before import.
- Check texel density, normal-map channel convention, seams, texture scale and visual response at gameplay distance.

### 2. Foliage placement and reusable vegetation

- Use authored low/medium/high-detail foliage clusters or MeshParts selected by distance/importance. Keep roots/pivots aligned to the sampled surface.
- Generate placements deterministically from a stored seed and rules for slope, altitude, terrain material, biome masks, exclusion zones, density, spacing and player visibility.
- Terrain grass decoration and TerrainDetail can add surface character; they are not a replacement for full branching trees or authored silhouettes.
- Roblox does not expose a generic Three.js-style GPU-instancing switch for arbitrary foliage. Do not label repeated Model clones as hardware instancing. Use reusable mesh assets, sensible chunking, streaming, RenderFidelity and platform-appropriate density.
- Never create thousands of instances at runtime in one frame. Generate offline/in Studio or in bounded chunks, and keep collision disabled on decorative foliage unless gameplay requires it.

### 3. Image-based/environment lighting and tone

- Use Lighting's environment-derived diffuse/specular settings, a coherent Sky, LightingStyle, ClockTime, ExposureCompensation and PBR material response.
- Realistic lighting provides dynamic shadows and ambient occlusion at supported quality levels. Outdoor reflection/lighting behavior is not a full interchangeable HDRI/Three.js IBL pipeline; Roblox uses its supported environment/sky and reflection behavior.
- Tune ambient/outdoor ambient against environment-derived lighting rather than stacking every value at maximum.
- Use ColorCorrectionEffect sparingly to establish final contrast and palette. Do not rely on post-processing to repair incorrect albedo/roughness or poor scene composition.

### 4. Soft shadows (PCSS-like intent)

- Enable GlobalShadows where appropriate and tune Lighting.ShadowSoftness with a supported shadow-map lighting path/device.
- Roblox exposes shadow softness; do not claim direct PCSS kernel controls or identical PCSS behavior.
- Test shadow readability at multiple graphics levels. Thin twigs and small foliage details may not cast reliable shadows; bake critical self-shadowing into textures or simplify the foliage silhouette rather than adding thousands of shadow casters.

### 5. Ambient occlusion

- Use Lighting's current AmbientOcclusionIntensity where supported. Roblox release notes for version 750 introduced this control; check the active Studio/runtime version and current Lighting properties before depending on it.
- Realistic lighting and ambient occlusion quality are graphics-level dependent. AO is for subtle contact grounding, not black outlines or fake cavity painting everywhere.
- For assets with fine/thin detail or where runtime shadows are unreliable, bake essential contact shading into the color map. Keep it subtle so the asset still responds to lighting.

### 6. Flow-map waterfalls and moving water

- Terrain water exposes color, reflectance, transparency, wave size and wave speed, but it is not an arbitrary flow-map shader.
- Use Beam textures with TextureSpeed for directional waterfall ribbons, cascades and energy-like streams between attachments.
- Use scrolling Texture offsets on controlled surfaces for simple stylized flow, or layered Beams, meshes and particles for foam/spray. Keep the number of overlapping transparent layers bounded.
- Build the waterfall silhouette first; animated texture alone does not create convincing volume, collision, splash interaction or water physics.
- Separate visual flow from gameplay physics. If the waterfall pushes/harms players, implement that as a separate server-authoritative gameplay volume.

### 7. Soft-particle intent (mist and spray)

- Use ParticleEmitter lifetime transparency/size/color sequences, texture alpha, velocity orientation and careful placement to create soft edges.
- Do not assume native depth-intersection fading/soft-particle depth fade is exposed as a normal ParticleEmitter property. Use authored alpha gradients, controlled particle depth/placement and lower density to reduce hard intersections.
- Test against sky, terrain, dark rock, bright water and characters. Avoid using opaque particles to hide geometry errors.

### 8. Height fog and atmospheric depth

- Use Atmosphere Density, Haze, Offset, Color, Decay and StartDistance for aerial perspective and distance haze.
- Atmosphere is not a true arbitrary height-fog volume with a programmable vertical density curve. For a stronger valley/cloud layer, use deliberate low-cost layered cloud meshes or sparse particle volumes, placed so they do not obscure paths and landmarks.
- Preserve visibility of traversable ground, hazards, enemy silhouettes and objective markers. Avoid globally raising density to fix one local valley.

### 9. Volumetric-light / god-ray intent

- Use SunRaysEffect for supported screen-space sun rays and Beams or carefully authored translucent mesh shafts for local world-space rays through tree gaps or architecture.
- These are approximations, not a general voxel volumetric-scattering renderer. Use a restrained number of shafts, test camera movement, and avoid large transparent sheets that disappear or sort incorrectly from other angles.
- Pair rays with actual light direction, openings and occluders. Rays that do not line up with the sun/key light break the scene.

### 10. Bloom and emissive accents

- Use BloomEffect with intentional threshold, intensity and size. Keep bloom restricted to genuinely bright lanterns, magic, lava, or other emissive focal points.
- Bloom is a post-process, not a replacement for emissive texture/material design or local lights.
- Check night/day transitions and low/high graphics quality. Bloom that washes out player silhouettes, UI or material contrast fails lookdev.

## Coherence before effects

Use this order; do not start by turning on every effect:

1. Composition: establish island/biome silhouette, playable routes, focal landmark, foreground framing, horizon and safe navigation.
2. Primary forms: build terrain volumes, cliffs, rock shelves, waterfall shape and key structures.
3. Material language: choose a small palette of terrain materials and PBR rock/wood/metal assets; vary roughness and scale intentionally.
4. Vegetation masses: create a few readable clusters and negative-space corridors before adding small plants.
5. Lighting: set time, key direction, environment fill, contrast and exposure; validate silhouettes.
6. Water and atmosphere: match flow direction and mist placement to the geography.
7. Secondary effects: add rays, particles and bloom only where they reinforce the focal point.
8. Optimization and review: compare fixed camera views, player paths and low-end settings.

## Procedural generation and foliage rules

- Use a stored integer seed and versioned generation settings so rebuilds are reproducible.
- Use biome masks and placement rules, not uniform random scatter. Control slope, elevation, surface material, minimum spacing, clustering, wind exposure, shoreline clearance, hazard clearance and line-of-sight.
- Keep a small set of authored hero plants/trees and a larger set of inexpensive filler assets. Vary rotation/scale within art direction limits; avoid obvious repeated stamps.
- Use LOD/RenderFidelity, StreamingEnabled and chunk boundaries as appropriate. Avoid one Model per leaf, per-blade collision, per-frame foliage cloning or unbounded Heartbeat loops.
- Do not use random scale to disguise identical silhouettes. Add a genuinely different shape/material variant or reduce density.
- Preserve deterministic placement when regenerating: same seed + same asset/config version should reproduce the same planned locations.

## Performance and acceptance

- Profile the same map, camera path, device and graphics setting before and after changes.
- Inspect MicroProfiler frame times and spikes, not only average FPS. Separate rendering bottlenecks from script/physics work.
- Measure or record visible mesh/part count, draw calls where available, transparent layers, foliage clusters, active emitters, texture memory pressure and streaming behavior.
- Test low graphics quality, mobile-sized viewport, fast camera turns, distant vistas, dense foliage, waterfall spray and worst-case player paths.
- Check occlusion, collision, raycast/query settings and touch behavior for decorative meshes. Most foliage should not block movement or generate gameplay contacts.
- Do not copy the Reel's claimed 40 FPS as a target. Establish the game's actual device/frame-time budget and make measured tradeoffs.

## Workflow

1. Read the Agent Execution Contract, inspect the current place and preserve all existing user work.
2. Fill the Procedural Environment Art Brief.
3. Record each of the ten technique mappings, native support level and fallback in the Environment Rendering Mapping Matrix.
4. Build/adjust terrain and meshes using Terrain Builder, Detailed Modeling and Asset Pipeline specialists.
5. Plan seeded biome/foliage distribution using the Foliage and Environment LOD Plan; generate in bounded, reviewable chunks.
6. Apply lighting, shadows, AO, water motion, fog, rays and bloom in the order above.
7. Capture the same camera views and performance evidence, then complete the matrix.
8. Fix the largest visible issue first; rerun validation and record exact changed assets/scripts.

## Non-negotiable invariants

- No Three.js/WebGL shader feature is described as a direct Roblox feature unless official Roblox docs confirm it.
- No GPU-instancing claim for arbitrary cloned Models.
- No live destructive terrain rewrite without a checkpoint and approval.
- No paid asset/plugin requirement.
- No unbounded foliage, particle, light-shaft or transparent-layer count.
- No fake performance results or claim that the creator's 40 FPS transfers to Roblox.

## Failure modes to catch

- One-at-a-time effect stacking that makes every surface/glow too strong.
- Baked triplanar map stretched or visibly tiled after UV export.
- Normal maps with wrong tangent convention or missing tangents.
- Uniformly scattered forest with no composition or gameplay clearance.
- Hundreds of shadow-casting twigs and tiny plants.
- Water that moves but has no believable shape, source, basin or splash.
- Fog hiding the floor, routes, enemies or player silhouettes.
- Fake volumetric rays that fail when the camera rotates.
- Bloom that clips highlights and flattens the palette.
- High-quality editor screenshot that collapses on low-end graphics.

## Collaborating skills

- World Architect — world silhouette, routes, landmarks and composition.
- Terrain Builder — terrain, materials, water and biome construction.
- Procedural Content Engineer — deterministic generation and constraint rules.
- Environment Lighting Artist — Lighting, Atmosphere and post-processing.
- Detailed Modeling and Asset Pipeline — meshes, PBR and import.
- Performance Engineer and Automated QA — performance and regression evidence.

## Required templates and helper

- PROCEDURAL-ENVIRONMENT-ART-BRIEF.md
- ENVIRONMENT-RENDERING-MAPPING-MATRIX.md
- FOLIAGE-AND-ENVIRONMENT-LOD-PLAN.md
- assets/DeterministicScatterPlanner.luau — a non-destructive deterministic placement planner; returns candidates only and never clones/deletes instances.

## Research and platform baseline

Use the shared research library and specialist evidence matrix. Re-check these official references during implementation:

- Terrain and water: https://create.roblox.com/docs/parts/terrain
- Terrain API / voxel editing: https://create.roblox.com/docs/reference/engine/classes/Terrain
- TerrainDetail: https://create.roblox.com/docs/reference/engine/classes/TerrainDetail
- PBR SurfaceAppearance: https://create.roblox.com/docs/art/modeling/surface-appearance
- Mesh LOD / RenderFidelity: https://create.roblox.com/docs/reference/engine/enums/RenderFidelity
- Lighting: https://create.roblox.com/docs/environment/lighting
- Lighting API: https://create.roblox.com/docs/reference/engine/classes/Lighting
- Atmosphere: https://create.roblox.com/docs/environment/atmosphere
- Bloom / post-processing: https://create.roblox.com/docs/environment/post-processing-effects
- Beam texture flow: https://create.roblox.com/docs/effects/beams
- ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Texture streaming: https://create.roblox.com/docs/parts/textures-decals
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Artist environment curriculum: https://create.roblox.com/docs/tutorials/curriculums/environmental-art/construct-your-world
- Creator reference: https://www.instagram.com/reel/DhM8iCeN-4o/

The source Reel's ten labels are evidence of a Three.js look-development demonstration. Roblox Creator Hub defines what can run in the actual Roblox client.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md and inspect current source assets/code before production.

**Studio route:** three_d + vfx + creative + review

Translate the Ten-rendering-technique floating-island Reel into Roblox-specific terrain, mesh/PBR, foliage, lighting, waterfall, atmosphere and post-effect tasks. Use Blender helpers/3D Studio for mesh sources, VFX for spray/flow accents and the new mapping/LOD templates; several WebGL techniques are only approximations in Roblox.

For integrated assets use Creative Studio with one event brief; use Effects Pipeline for persistent VFX/SFX timeline jobs, and Review Studio for immutable measurements and comparisons. Preserve editable source, deterministic seeds and output receipts. Do not imply that a generated texture, recipe or terrain plan has been imported into a Roblox place.

THE STUDIOS is an asset-generation/handoff toolkit, not an active Roblox Studio editor. Any in-engine setup, scripts, terrain painting, lighting, import and device profiling remain separately verified steps. Observe the final-media size policy; SFX short-form outputs remain previews where they cannot reach the 50 MB minimum without violating duration/content integrity.


THE STUDIOS includes a non-destructive [DeterministicScatterPlanner.luau](../../integrations/roblox/environment/DeterministicScatterPlanner.luau) helper. It generates candidate positions from a supplied surface sampler, fixed seed, minimum spacing and allowed-material filter; it never raycasts, clones assets, mutates terrain or places instances. Use [the environment integration notes](../../integrations/roblox/environment/README.md) and the Foliage/Environment LOD Plan; actual terrain sampling and approved Studio placement remain a separate integration step.

# Agent Runbook: High-Poly and Large 3D Asset Production

This runbook makes Sculta agents behave like a small 3D production team rather than a one-shot primitive generator. It is an orchestration and quality workflow. It does not claim that Sculta's compact Rust kernel is a full digital sculpting package.

## Mission

Generate detailed, correctly scaled, well-organized 3D assets and large scenes. Prioritize silhouette, coherent forms, clean topology, meaningful component structure, materials, UV/export readiness, and verifiable output. File size is not an arbitrary product requirement: do not downscale or decimate merely to satisfy a made-up small file limit. Real limits remain available RAM, CPU time, export format, and the target application.

## Capability routing

Choose the geometry path before modeling:

| Asset / task | Primary path | Sculta's role |
|---|---|---|
| Mechanical parts, weapons, tools, hard-surface props, enclosures, vehicles, modular architecture | Sculta-Pipe parametric modeling + booleans + bevels + sweeps | Primary generator, assembly, manifold checks, export |
| Dense spherical/organic base forms | `icosphere(r, subdiv=7)` when appropriate | Dense base, transforms, validation, export |
| Multi-million-polygon sculpting, characters, creatures, rocks, foliage, cloth, terrain | Dedicated sculpt/mesh tool or Blender bridge if the host agent has one | Import, inspect, assemble, validate, export |
| Very large environments | Procedural modules and repeated named components | Scene hierarchy, transforms, collision/print checks, multi-object export |

Do not fabricate unavailable tools. If no sculpt backend or Blender bridge is available, state that limitation and build the best procedural Sculta approximation instead of pretending a sculpt workflow ran.

## Required agent roles

Run these roles sequentially (they may be implemented by one agent if subagents are unavailable):

1. **Asset Director** — convert the brief into a production spec: dimensions, units, reference interpretation, target platform, style, silhouette, camera views, materials, component list, triangle budget, UV requirements, collision/LOD requirements, and deliverable formats. Ask only for missing details that materially change the model.
2. **Geometry Lead** — build the primary silhouette and structural volumes. Use named parts, reusable macros, consistent units, and modular geometry. Keep each object separate until the assembly is verified.
3. **Detail Artist** — add secondary forms, bevels, grooves, panel lines, fasteners, vents, seams, surface relief, and material zones. Prefer real geometry for silhouette-changing details; use materials/decals for small non-silhouette details when the export pipeline supports them.
4. **Topology / QA Engineer** — inspect manifoldness, winding, disconnected shells, thin walls, self-intersections, part contacts, normals, dimensions, and triangle counts. For watertight solid parts require `WT=ok`, `NM=0`, and no unexplained boundary edges.
5. **Optimization Engineer** — create runtime LODs/collision meshes only after the high-detail source is approved. Keep the source asset unchanged; use decimation on a copy and compare silhouette/deviation.
6. **Export Engineer** — export named parts, preserve transforms/materials, reopen or re-import exports when possible, and produce a preview plus an artifact manifest.

## High-poly budget rules

### Icosphere levels

The in-kernel icosphere face count is `20 × 4^level`:

| Level | Triangles |
|---:|---:|
| 0 | 20 |
| 1 | 80 |
| 2 | 320 |
| 3 | 1,280 |
| 4 | 5,120 |
| 5 | 20,480 |
| 6 | 81,920 |
| 7 | 327,680 |

The supported kernel maximum is level 7. A future change to this ceiling must include memory/runtime benchmarks and manifold regression tests. Do not silently raise it based on a prompt alone.

### Subdivision discipline

- Before subdivision, estimate the output face count. Catmull–Clark subdivision is approximately a 4× face multiplier per level on triangle/quad meshes; repeated levels compound quickly.
- Subdivide only the component that needs more curvature. Do not subdivide bolts, flat panels, hidden internals, or an entire environment to add detail.
- Use one level, inspect, then decide whether another level is justified. Preserve the coarse control mesh or a checkpoint.
- Do not confuse polygon count with visual quality. A dense mesh with poor silhouette, stretched polygons, noisy surfaces, or bad proportions is not a high-quality asset.
- Keep the high-detail source and optimized runtime copy separate. Record face counts before and after decimation.

## Large-scene architecture

- Create one named mesh per logical component: body, trim, glass, wheels, doors, fasteners, interior, collision, and so on.
- Use instancing/repetition or procedural arrays for repeated props where supported; avoid duplicating complex geometry manually.
- Use a scene hierarchy and sensible origins/pivots. Use consistent real-world scale and document units.
- Avoid giant Boolean unions across an entire level. Boolean only local intersecting components that need a fused watertight result.
- Build environments from reusable modules (floor, wall, corner, doorway, stairs, roof, props) and keep distant/hidden detail lighter.
- Export the full scene with `scene: true` or `--scene`; do not accidentally export only the last-modified object.

## Materials, UVs, and surface finish

- Assign physically plausible PBR material values and meaningful material names.
- Use Sculta's supported UV unwrap/export path when suitable. Inspect seams and distortion in a downstream viewer if available.
- For image textures, decals, normal maps, roughness maps, or high-frequency surface detail, use an available texture-generation/baking tool. Do not claim that a color-only material is a texture.
- Preserve material separation by named object or material assignment. Avoid merging objects solely to simplify export.
- If an imported mesh already has UVs or textures, verify that the export path preserves them; report any unsupported channel honestly.

## Mandatory build / inspect / iterate loop

1. Write an asset spec and a component manifest before generating.
2. Build the primary forms at coarse resolution.
3. Export a preview and inspect front, side, rear, top, and three-quarter views as relevant.
4. Fix silhouette, proportions, intersections, and assembly gaps before adding detail.
5. Add detail only to visible or functionally important areas.
6. Increase density selectively. Record triangle counts at each stage.
7. Run strict checks for solid components. For imported open-surface sculpt meshes, report open boundaries explicitly rather than forcing them into a watertight solid.
8. Create optimized LOD/collision copies only when required by the target platform.
9. Export and verify every requested format. Re-import GLB/OBJ/STL outputs when possible and compare object count, bounds, transforms, materials, and triangle counts.
10. Return the project script/source, high-detail output, optimized output if requested, preview, and QA report. Never claim an export or visual inspection that was not actually performed.

## Sculta-Pipe patterns

Dense icosphere base:

```sculta
units("m")
organic_base = icosphere(1.0, subdiv=7)
```

Hard-surface assembly pattern:

```sculta
units("mm")
body = box(180, 90, 42)
  | bevel(outer_rim, 2.0, segs=3)
panel = box(150, 2, 24, at=(0, -46, 0))
fasteners = [cyl(2.5, 4, at=(x, y, 22)) for x in [-70, 70] for y in [-30, 30]]
```

Treat these as starting patterns, not guaranteed production assets. Run the script through the installed Sculta version and fix syntax/geometry errors based on actual tool output.

## Completion report

Report:
- asset name, dimensions, units, and component count;
- source and runtime triangle counts;
- topology status per solid component;
- materials/UV/texture status;
- LOD/collision status;
- exact exported filenames and formats;
- checks actually run and any unresolved limitations.

A deliverable is not complete merely because a script was written. The geometry must be evaluated, inspected, exported, and verified in the tools available to the agent.


## Roblox-focused specialist routing and local Blender helpers

For Roblox-specific hard-surface assets, multipart props, weapons and mesh import constraints, load `skills/roblox-detailed-modeling/SKILL.md` and `skills/roblox-asset-pipeline-engineer/SKILL.md`. For characters/creatures use `skills/roblox-character-artist/SKILL.md` or `skills/roblox-blender-creature/SKILL.md`; for rigs and animated props use `skills/roblox-animation-rig/SKILL.md`.

Optional Blender-only helpers are in `studios/three_d/blender_helpers/`. They create named starter collections and export selected objects; they do not clear the scene, automatically sculpt/retopologize or prove Roblox import compatibility. Read that folder's README and inspect the scene/selection before running any script.

The standalone 3D backend in THE STUDIOS generates a basic primitive GLB when the Sculta CLI is absent. Its manifest marks `standalone: true`; treat it as a prototype placeholder, not a high-poly deliverable. The existing 50 MB final-media rule and visual/topology/import gates still apply.

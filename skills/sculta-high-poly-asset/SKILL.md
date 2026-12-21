---
name: sculta-high-poly-asset
description: Plan and produce dense or multi-part 3D assets with Sculta and a verified specialist backend. Use for detailed props, vehicles, architecture, creatures or large scenes with polygon/LOD budgets; use 3d-studio for ordinary parametric parts and sculpt-studio for implemented sculpt/texture operations.
---

# Sculta High-Poly Asset Production

Read the repository's `docs/agent-high-poly-assets.md` runbook first. Follow its capability routing, six production roles, polygon-budget rules, large-scene architecture, QA loop, and completion report.

## Non-negotiable rules

- Do not promise unlimited geometry or unlimited file size. RAM, CPU, topology operations, export formats, and target applications impose real limits.
- Sculta's in-kernel icosphere maximum is subdivision level 7 (327,680 triangles). Do not assume multi-million-polygon sculpting is available in the core.
- Use Sculta as the primary engine for parametric/hard-surface parts, assemblies, strict solid checks, and exports.
- For organic sculpting or meshes beyond Sculta's current kernel ceiling, use a dedicated sculpt/mesh tool or Blender bridge only when the host environment actually exposes one. Otherwise disclose the limitation and produce a procedural approximation.
- Keep source/high-detail meshes separate from decimated runtime LODs.
- Never claim a mesh was generated, inspected, rendered, or exported unless the relevant tool returned success.

## Required sequence

1. Translate the request into dimensions, units, style, platform, component manifest, triangle target, material/UV requirements, LODs, collision, and output formats.
2. Build coarse silhouettes and named components first.
3. Preview from multiple views and fix proportions before detail.
4. Add secondary and tertiary details selectively.
5. Estimate polygon growth before every subdivision/remesh step. Refine only components that need it.
6. Run strict topology and scene checks; distinguish closed solids from intentionally open sculpt surfaces.
7. Produce separate source, runtime, and collision meshes when requested.
8. Export, re-import where possible, compare bounds/object counts/materials/triangle counts, and provide a QA report.

## High-poly primitive reference

`icosphere(radius, subdiv=7)` produces up to 327,680 triangles in the current core. Each level multiplies faces by four. Do not apply maximum subdivision to every object by default.

## Sculta versus external tools

Sculta is not currently a replacement for a full sculpting suite. Use it for precision construction, CSG, assembly, manifold validation, and interchange. Route dense character sculpting, multi-million-polygon terrain, retopology, texture painting, rigging, and baking to supported specialist tools when available. Do not invent integrations or claim these features are native Sculta capabilities.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.

---
name: sculta-3d-studio
description: Build, refine, inspect, validate and export high-quality 3D geometry using Sculta's pure-Rust polyhedral kernel and high-poly production workflow.
---

# Sculta 3D Studio

Read `docs/agent-high-poly-assets.md`, `studios/three_d/README.md` and `studios/three_d/GLB_INSPECTION.md` before asset production.

Generate and verify assets using:

```bash
python3 -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
```

Use Sculta-Pipe to produce named solid components, run strict evaluation and craftsmanship critique, and create GLB, PNG preview and SVG blueprint files. Pass `--sculta-bin` when the CLI is installed outside PATH.

When the Sculta CLI is unavailable, the built-in standalone geometry backend generates a basic primitive GLB (box, sphere or cylinder) so the repository can independently produce GLB deliverables without an external Rust toolchain. Standalone output is a development placeholder and is not subject to any configured media floor.

## Production rules

- Plan scale/units, silhouette, components, material regions, UVs, collision and target formats before modeling.
- Build the silhouette first, then add bevels, seams, fasteners and surface detail selectively.
- Keep multi-part scenes as named objects; do not boolean-merge an entire environment just for export.
- Current icosphere limit is subdivision level 7 (327,680 triangles). Use specialist sculpting tools for work beyond Sculta's actual kernel capabilities.
- Only report `generated` when the CLI returns success, a non-empty GLB receipt exists, and structural GLB inspection passes; **or** when the standalone backend produces a primitive GLB without the CLI. `source_only` is no longer reported — the standalone fallback always emits a GLB.
- Inspect `glb_validation` in the manifest. Resolve structural errors before handoff; treat missing normals/UVs and external resource references as review warnings, not automatic proof of failure.
- Structural validation is not visual review or Roblox import validation. Import through Roblox Studio, inspect warnings, verify collision fidelity and RenderFidelity, and test on representative target devices.
- Preserve the approved high-detail source; create decimated LOD/collision copies separately. Do not claim LODs exist unless actual separate meshes are delivered and inspected.

## Final-media floor

The **GLB alone** is the final generated 3D media file. SVG blueprint are supporting outputs and are exempt from the per-file final-media floor. An undersized GLB is removed rather than shipped. `source_only` is a saved script, not a generated model: report `generated` only when the CLI writes a non-empty GLB that passes structural inspection.

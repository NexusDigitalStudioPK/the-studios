# GLB inspection and Roblox handoff

Sculta 3D Studio now performs a dependency-free structural inspection of every non-empty `asset.glb` after a successful CLI run. The report is included in `3d_manifest.json` under `glb_validation`.

The inspector checks the GLB 2.0 header, declared file length, chunk boundaries/order, JSON payload, glTF asset version, buffer length declarations, mesh primitive references, position/index accessor counts and triangle topology. It reports mesh, primitive, vertex and estimated triangle counts. Missing normals and UV0 are warnings, not automatic failures: some untextured or downstream-generated assets may legitimately omit them.

This is a structural gate, not a visual or Roblox compatibility guarantee. It does not decode vertex buffers, validate every glTF extension, fetch external resources, prove manifoldness, calculate geometric error, generate LOD meshes, or verify materials/collisions in Roblox Studio. External/data URI buffers are surfaced as warnings. Always import through Roblox Studio's 3D Importer, inspect its warnings, verify collision fidelity and RenderFidelity, and profile on target devices.

## Commands

The normal 3D Studio command automatically inspects the output. To inspect an existing file from Python:

```python
from studios.three_d.glb_inspector import inspect_glb
print(inspect_glb("output/3d/asset.glb"))
```

An invalid GLB changes the generation result to `incomplete`; the artifact is retained for debugging and is never silently deleted.

## Research and official references

- Roblox Creator Hub, [Meshes](https://create.roblox.com/docs/parts/meshes): MeshPart import, render fidelity and collision fidelity.
- Roblox Creator Hub, [Importer](https://create.roblox.com/docs/studio/importer): supported 3D import workflows and inspection of import warnings.
- Khronos, [glTF 2.0 specification](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html): GLB header, chunk structure, buffers, accessors and primitive modes.
- Garland & Heckbert, [Surface Simplification Using Quadric Error Metrics](https://doi.org/10.1145/258734.258849), SIGGRAPH 1997: peer-reviewed mesh simplification and multiresolution modeling. This is research context only; this PR does not claim to implement QEM or generate LODs.

## Limits

No arbitrary Roblox triangle budget is imposed: suitable budgets depend on scene density, platform, draw distance, material count, collision needs and profiling. No automatic decimation is performed because changing topology without measured geometric/visual error could damage silhouettes, UV seams, hard edges or collision behavior.

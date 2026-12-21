# Blender and Roblox Studio Modeling Pipeline

## Scope and source of truth
This workflow covers Blender mesh creation, FBX export/import, Roblox Studio scale, tool/skin parity, collision, and final in-game inspection. Do not rely on a universal Blender-to-stud conversion, triangle budget, or axis convention without a test import in the target place. Export/import settings and allowed mesh complexity can change; verify current Creator Hub documentation and compare a simple reference block first.

## Blueprint
Before modeling record:
- Target type: Tool, Accessory, prop, vehicle, building, or environment mesh.
- Observed target dimensions and reference rig from the actual place.
- Pivot, grip, attachment names/frames, collision and physics intent.
- Silhouette, material zones, color/roughness intent, and variants.
- Performance target and current Roblox import limits, checked date/source.

## Blender steps
1. Create a new Collection for the asset; never clear the user's scene.
2. Build a blockout and compare against a reference object.
3. Use bevels, curves, controlled topology, and weighted normals only where they improve the silhouette.
4. Apply transforms only after confirming that current pivots and animation relationships are preserved.
5. Validate mesh normals, UVs, materials, object names, collection membership, and selected export set.
6. Export only selected objects to an explicit path. Keep the source .blend file.

## Studio import and parity
- Import to a staging folder/model first.
- Confirm scale, orientation, pivot, collision, materials, LOD behavior, and performance.
- For a Tool, inspect Handle, Grip, attachments, and existing joints before changing anything.
- Compare skin extents and named attachment frames to the original.
- Never weld, anchor, unanchor, or alter collision for an entire model by default.

## Read-only verifier
Run scripts/verify_model.luau after setting a unique, observed TARGET_NAME. The script prints parts, attachments, joints, extents and Tool grip. It does not change any properties.

## Acceptance
A model is not complete until it imports correctly, looks correct from representative angles, has expected collision and pivot, and works in the actual gameplay context. Store the .blend, export file, version and rights/provenance notes.


## Detailed hero-asset construction notes

For a blade, a four-point ridge profile extruded along a controlled curve can create a readable central ridge and tapered tip. Separate guard, grip, collar, pommel and wrap geometry into named logical components. Apply bevels and weighted normals in a way that preserves the silhouette.

For architecture/props, use visual tiers (base, recessed body, crown/cap) and add trim, brackets or seams only when they improve readability and do not create floating/intersecting geometry.

The source archive includes a detailed katana blockout example at scripts/blender_katana_generator.py. The revised version creates a new collection, retains the curved blade/guard/grip/collar/wrap detail, and deliberately does not clear the user's scene or export automatically.

## Rigged prop example

scripts/blender_chest_rig_anim.py provides a separate collection-based Base/Lid/Lock chest with a hinge pose sheet. It is a starting example: inspect bone orientation, parenting, hinge axis, actual dimensions and exported animation in Blender/Studio before adapting it to production.


## Reference-image creature and pet workflow

Use ../roblox-blender-creature/SKILL.md for the optional Hunyuan3D-to-Blender creature/pet pipeline. It complements this document's blueprint, staging, pivot, collision, and parity checks; it does not bypass them.

- Select one clear subject view for image-to-3D generation and reserve other angles for visual review.
- Hunyuan3D is optional and hardware-intensive. Confirm the installed model, NVIDIA GPU, VRAM, disk space, and license before attempting it.
- Do not download large model weights or install a runtime without explicit user approval. If prerequisites are unavailable, continue with existing free Blender/Studio modelling tools where practical.
- Preserve the Blender scene and work in a dedicated task collection. Never clear or silently replace user content.
- Calibrate export scale against a measured reference block in the actual target Studio place. Do not treat the upstream script's original FBX scale factor as universal.
- Import to a staging location; inspect silhouette, dimensions, pivot, parts, materials, collision, and in-game behavior before replacing or publishing anything.

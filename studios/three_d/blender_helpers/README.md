# Blender helper scripts

These optional scripts run inside Blender's Python environment and create starter geometry/rigs or export selected objects.

- `generate_katana_blockout.py` — non-destructive multipart katana blockout.
- `build_chest_rig_anim.py` — multipart chest, hinge-origin and short rig/animation example.
- `export_selected_fbx.py` — selected mesh/armature FBX export.
- `export_selected_rig.py` — selected rigged mesh/armature FBX export.

They do not clear the current scene or automatically publish assets. Inspect scene scale, origins, bone orientation, materials, topology and selected objects before export. After export, inspect the GLB/FBX in an appropriate viewer/importer and verify it in Roblox Studio. A successful export does not prove correct rigs, collision or game runtime behavior.

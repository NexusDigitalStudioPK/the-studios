"""Export only selected mesh/armature objects to FBX.

This helper never clears the scene and never applies transforms automatically.
Run from Blender's Python console or Text Editor.
"""
from __future__ import annotations

import os
import bpy


def export_selected_fbx(filepath: str, *, bake_animation: bool = False) -> None:
    if not filepath or not filepath.lower().endswith(".fbx"):
        raise ValueError("Provide an explicit .fbx output path.")
    selected = [obj for obj in bpy.context.selected_objects if obj.type in {"MESH", "ARMATURE"}]
    if not selected:
        raise RuntimeError("Select the intended Mesh/Armature objects before export.")
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=filepath,
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z",
        axis_up="Y",
        use_mesh_modifiers=True,
        add_leaf_bones=False,
        bake_anim=bake_animation,
    )
    print(f"[FBX EXPORT] Wrote {filepath} from {len(selected)} selected objects.")

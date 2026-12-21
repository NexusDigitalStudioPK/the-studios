"""Export selected rigged Blender objects without clearing or auto-transforming the scene."""
from __future__ import annotations

import os
import bpy


def export_selected_rig(filepath: str, *, bake_animation: bool = True) -> None:
    if not filepath or not filepath.lower().endswith(".fbx"):
        raise ValueError("Provide an explicit .fbx path.")
    selected = [obj for obj in bpy.context.selected_objects if obj.type in {"MESH", "ARMATURE"}]
    armatures = [obj for obj in selected if obj.type == "ARMATURE"]
    if not armatures:
        raise RuntimeError("Select the intended Armature and its Mesh children.")
    if len(armatures) > 1:
        raise RuntimeError("Select exactly one Armature per export.")
    os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
    bpy.ops.export_scene.fbx(
        filepath=filepath,
        use_selection=True,
        global_scale=1.0,
        apply_unit_scale=True,
        apply_scale_options="FBX_SCALE_NONE",
        axis_forward="-Z",
        axis_up="Y",
        add_leaf_bones=False,
        bake_anim=bake_animation,
    )
    print(f"[RIG EXPORT] Wrote {filepath}; verify scale/orientation in Studio before replacement.")

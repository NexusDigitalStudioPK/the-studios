"""Non-destructive Blender chest rig and four-beat animation example.

Creates Base, Lid, Lock and an Armature in a new collection. Does not clear the
existing scene and does not export automatically. Review scale, hinges, bone
orientation and parenting in Blender before using the selected-only rig exporter.
"""
from __future__ import annotations

import bpy
import math


def _move_to_collection(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)


def _cube(collection: bpy.types.Collection, name: str, location: tuple[float, float, float],
          scale: tuple[float, float, float]) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1, location=location)
    obj = bpy.context.object
    obj.name = name
    obj.scale = scale
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    _move_to_collection(obj, collection)
    return obj


def build_chest_rig(collection_name: str = "Roblox_Animated_Chest_Blockout"):
    collection = bpy.data.collections.new(collection_name)
    bpy.context.scene.collection.children.link(collection)
    base = _cube(collection, "Chest_Base", (0, 0, 0.35), (1.4, 1.0, 0.7))
    lid = _cube(collection, "Chest_Lid", (0, 0, 0.85), (1.44, 1.04, 0.3))
    lock = _cube(collection, "Chest_Lock", (0, -0.54, 0.68), (0.24, 0.1, 0.28))

    cursor_original = bpy.context.scene.cursor.location.copy()
    bpy.context.scene.cursor.location = (0, 0.5, 0.7)
    bpy.context.view_layer.objects.active = lid
    bpy.ops.object.origin_set(type="ORIGIN_CURSOR")
    bpy.context.scene.cursor.location = cursor_original

    bpy.ops.object.armature_add(enter_editmode=True, location=(0, 0, 0))
    armature = bpy.context.object
    armature.name = "Chest_Armature"
    _move_to_collection(armature, collection)
    edit_bones = armature.data.edit_bones
    root = edit_bones[0]
    root.name = "Root"
    root.head, root.tail = (0, 0, 0), (0, 0, 0.4)
    lid_bone = edit_bones.new("Lid")
    lid_bone.parent = root
    lid_bone.head, lid_bone.tail = (0, 0.5, 0.7), (0, -0.3, 0.7)
    lock_bone = edit_bones.new("Lock")
    lock_bone.parent = lid_bone
    lock_bone.head, lock_bone.tail = (0, -0.54, 0.68), (0, -0.54, 0.9)
    bpy.ops.object.mode_set(mode="OBJECT")

    arm_inverse = armature.matrix_world.inverted()
    for mesh, bone_name in ((base, "Root"), (lid, "Lid"), (lock, "Lock")):
        group = mesh.vertex_groups.new(name=bone_name)
        group.add([vertex.index for vertex in mesh.data.vertices], 1.0, "REPLACE")
        modifier = mesh.modifiers.new("Chest_Armature", "ARMATURE")
        modifier.object = armature
        mesh.parent = armature
        mesh.matrix_parent_inverse = arm_inverse

    bpy.context.view_layer.objects.active = armature
    bpy.ops.object.mode_set(mode="POSE")
    lid_pose = armature.pose.bones["Lid"]
    lid_pose.rotation_mode = "XYZ"
    for frame, degrees in ((1, 0), (5, 5), (16, -102), (22, -90)):
        bpy.context.scene.frame_set(frame)
        lid_pose.rotation_euler = (math.radians(degrees), 0, 0)
        lid_pose.keyframe_insert(data_path="rotation_euler", frame=frame)
    bpy.context.scene.frame_start = 1
    bpy.context.scene.frame_end = 22
    bpy.ops.object.mode_set(mode="OBJECT")
    for obj in (base, lid, lock, armature):
        obj["RobloxSkillGenerated"] = True
        obj["RobloxSkillCollection"] = collection.name
    print("[CHEST RIG] Created a non-destructive blockout and four-beat action.")
    print("No export or scene clearing. Test the hinge and hierarchy before export.")
    return armature, (base, lid, lock)


if __name__ == "__main__":
    build_chest_rig()

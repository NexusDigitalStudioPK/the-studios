"""Non-destructive detailed katana blockout generator for Roblox asset prototyping.

Creates a new Blender Collection with a curved ridge-profile blade, guard, collar,
pommel, grip and wrap rings. It never clears the scene and never exports automatically.
Run from Blender's Python console or Text Editor.
"""
from __future__ import annotations

import math
import bpy
import bmesh


def _new_collection(name: str) -> bpy.types.Collection:
    collection = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(collection)
    return collection


def _move_to_collection(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    for current in list(obj.users_collection):
        current.objects.unlink(obj)
    collection.objects.link(obj)


def _material(name: str, color: tuple[float, float, float], metallic: float, roughness: float) -> bpy.types.Material:
    material = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    material.diffuse_color = (*color, 1.0)
    material.use_nodes = True
    shader = material.node_tree.nodes.get("Principled BSDF") if material.node_tree else None
    if shader:
        shader.inputs["Base Color"].default_value = (*color, 1.0)
        shader.inputs["Metallic"].default_value = metallic
        shader.inputs["Roughness"].default_value = roughness
    return material


def _bevel(obj: bpy.types.Object, width: float, segments: int = 2) -> None:
    modifier = obj.modifiers.new("RobloxAssetBevel", "BEVEL")
    modifier.width = width
    modifier.segments = segments
    modifier.limit_method = "ANGLE"
    modifier.angle_limit = math.radians(30)
    if obj.type == "MESH":
        for polygon in obj.data.polygons:
            polygon.use_smooth = True


def _add_primitive(collection: bpy.types.Collection, kind: str, name: str, **kwargs) -> bpy.types.Object:
    if kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(**kwargs)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(**kwargs)
    else:
        raise ValueError(f"Unsupported primitive kind: {kind}")
    obj = bpy.context.object
    obj.name = name
    _move_to_collection(obj, collection)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return obj


def _build_blade(collection: bpy.types.Collection, material: bpy.types.Material) -> bpy.types.Object:
    mesh = bpy.data.meshes.new("Katana_Blade")
    obj = bpy.data.objects.new("Katana_Blade", mesh)
    collection.objects.link(obj)
    bm = bmesh.new()
    length, curve, segments = 2.9, 0.14, 24
    rings = []
    for i in range(segments + 1):
        t = i / segments
        y = 0.06 + t * length
        z_curve = (t * t) * curve
        taper = 1.0 - 0.68 * (t ** 3)
        rings.append([
            bm.verts.new((0.0, y, z_curve - 0.065 * taper)),
            bm.verts.new((0.022 * taper, y, z_curve)),
            bm.verts.new((0.0, y, z_curve + 0.028 * taper)),
            bm.verts.new((-0.022 * taper, y, z_curve)),
        ])
    for i in range(segments):
        before, after = rings[i], rings[i + 1]
        for side in range(4):
            nxt = (side + 1) % 4
            bm.faces.new((before[side], before[nxt], after[nxt], after[side]))
    bm.faces.new(tuple(reversed(rings[0])))
    bm.faces.new(tuple(rings[-1]))
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(material)
    _bevel(obj, 0.004, 1)
    return obj


def generate_katana_blockout(collection_name: str = "Roblox_Katana_Blockout") -> list[bpy.types.Object]:
    collection = _new_collection(collection_name)
    steel = _material("RobloxAsset_DamascusSteel", (0.78, 0.82, 0.88), 0.92, 0.22)
    brass = _material("RobloxAsset_AgedBrass", (0.85, 0.65, 0.22), 0.88, 0.28)
    wrap = _material("RobloxAsset_ItoCord", (0.14, 0.12, 0.18), 0.0, 0.85)
    parts = [_build_blade(collection, steel)]

    guard = _add_primitive(collection, "cylinder", "Katana_Tsuba",
        vertices=16, radius=0.16, depth=0.035, location=(0, 0.02, 0),
        rotation=(math.radians(90), 0, 0))
    guard.scale = (0.85, 1.0, 1.0)
    bpy.context.view_layer.objects.active = guard
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    guard.data.materials.append(brass)
    _bevel(guard, 0.006, 2)
    parts.append(guard)

    handle = _add_primitive(collection, "cylinder", "Katana_Tsuka",
        vertices=16, radius=0.048, depth=0.95, location=(0, -0.47, -0.02),
        rotation=(math.radians(90), 0, 0))
    handle.scale = (0.78, 1.0, 1.15)
    bpy.context.view_layer.objects.active = handle
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    handle.data.materials.append(wrap)
    _bevel(handle, 0.005, 2)
    parts.append(handle)

    for name, y_pos, radius, depth in [
        ("Katana_Habaki", 0.08, 0.055, 0.09), ("Katana_Kashira", -0.96, 0.052, 0.07)
    ]:
        collar = _add_primitive(collection, "cylinder", name,
            vertices=16, radius=radius, depth=depth, location=(0, y_pos, -0.02 if y_pos < 0 else 0),
            rotation=(math.radians(90), 0, 0))
        collar.scale = (0.8, 1.0, 1.15)
        bpy.context.view_layer.objects.active = collar
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        collar.data.materials.append(brass)
        _bevel(collar, 0.005, 2)
        parts.append(collar)

    for i in range(9):
        ring = _add_primitive(collection, "torus", f"Katana_ItoWrap_{i}",
            major_radius=0.048, minor_radius=0.011, location=(0, -0.08 - i * 0.095, -0.018),
            rotation=(math.radians(90), 0, 0))
        ring.scale = (0.82, 1.0, 1.18)
        bpy.context.view_layer.objects.active = ring
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        ring.data.materials.append(wrap)
        parts.append(ring)

    for obj in parts:
        obj["RobloxSkillGenerated"] = True
        obj["RobloxSkillCollection"] = collection.name
    return parts


if __name__ == "__main__":
    generated = generate_katana_blockout()
    print("[KATANA BLOCKOUT] Created", len(generated), "parts in a new collection.")
    print("No scene clearing, transform reset, or export was performed. Inspect scale and pivot first.")

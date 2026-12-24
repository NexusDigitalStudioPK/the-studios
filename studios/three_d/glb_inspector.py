"""Dependency-free structural inspection for GLB 2.0 assets.

This validates the binary container and reports geometry signals. It is not a
replacement for importing the asset into Roblox Studio or visually reviewing it.
"""

from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any

_GLB_MAGIC = 0x46546C67
_JSON_CHUNK = 0x4E4F534A
_BIN_CHUNK = 0x004E4942


def inspect_glb(path: str | Path) -> dict[str, Any]:
    source = Path(path)
    errors: list[str] = []
    warnings: list[str] = []
    meshes = primitives = vertices = triangles = 0
    with source.open("rb") as handle:
        data = handle.read()

    if len(data) < 20:
        return {
            "status": "invalid",
            "errors": ["File is too small to contain a GLB header and JSON chunk."],
            "warnings": [],
            "bytes": len(data),
        }
    magic, version, declared_length = struct.unpack_from("<III", data, 0)
    if magic != _GLB_MAGIC:
        errors.append("Invalid GLB magic; expected glTF.")
    if version != 2:
        errors.append(f"Unsupported GLB container version: {version}.")
    if declared_length != len(data):
        errors.append(f"Header length {declared_length} does not match file length {len(data)}.")

    offset = 12
    json_doc = None
    bin_length = 0
    chunk_index = 0
    while offset + 8 <= len(data):
        chunk_length, chunk_type = struct.unpack_from("<II", data, offset)
        offset += 8
        end = offset + chunk_length
        if end > len(data):
            errors.append("Chunk extends beyond the end of the file.")
            break
        if chunk_length % 4:
            errors.append("Chunk length is not 4-byte aligned.")
        payload = data[offset:end]
        if chunk_index == 0 and chunk_type != _JSON_CHUNK:
            errors.append("The first GLB chunk must contain JSON.")
        if chunk_type == _JSON_CHUNK:
            if json_doc is not None:
                errors.append("GLB contains more than one JSON chunk.")
            else:
                try:
                    json_doc = json.loads(payload.decode("utf-8").rstrip(" "))
                except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                    errors.append(f"JSON chunk is invalid: {exc}.")
        elif chunk_type == _BIN_CHUNK:
            if bin_length:
                errors.append("GLB contains more than one BIN chunk.")
            bin_length = chunk_length
        offset = end
        chunk_index += 1

    if offset != len(data):
        errors.append("Trailing or truncated bytes exist after the final GLB chunk.")
    if json_doc is None:
        errors.append("GLB is missing its required JSON chunk.")
        return {"status": "invalid", "errors": errors, "warnings": warnings, "bytes": len(data)}
    asset_doc = json_doc.get("asset") if isinstance(json_doc, dict) else None
    if not isinstance(asset_doc, dict):
        errors.append("glTF JSON is missing the asset object.")
        asset_doc = {}
    elif asset_doc.get("version") != "2.0":
        errors.append("glTF asset.version must be '2.0'.")

    buffers = json_doc.get("buffers", []) if isinstance(json_doc, dict) else []
    if not isinstance(buffers, list):
        errors.append("Buffers must be an array.")
        buffers = []
    if buffers:
        if len(buffers) != 1:
            warnings.append(
                "GLB uses multiple buffer declarations; only structural BIN presence is checked."
            )
        for buffer in buffers:
            if not isinstance(buffer, dict):
                errors.append("A buffer declaration is not an object.")
                continue
            required = buffer.get("byteLength")
            if isinstance(required, bool) or not isinstance(required, int) or required < 0:
                errors.append("Buffer byteLength must be a non-negative integer.")
                continue
            if "uri" in buffer:
                warnings.append(
                    "Buffer has an external/data URI; this inspector does not fetch external resources."
                )
            elif required > bin_length:
                errors.append(
                    f"Buffer byteLength ({required}) exceeds embedded BIN chunk ({bin_length})."
                )

    accessors = json_doc.get("accessors", []) if isinstance(json_doc, dict) else []
    meshes_data = json_doc.get("meshes", []) if isinstance(json_doc, dict) else []
    if not isinstance(accessors, list) or not isinstance(meshes_data, list):
        errors.append("Accessors and meshes must be arrays.")
        accessors, meshes_data = [], []
    meshes = len(meshes_data)
    for mesh_index, mesh in enumerate(meshes_data):
        if not isinstance(mesh, dict) or not isinstance(mesh.get("primitives", []), list):
            errors.append(f"Mesh {mesh_index} has an invalid primitives array.")
            continue
        for primitive_index, primitive in enumerate(mesh.get("primitives", [])):
            primitives += 1
            if not isinstance(primitive, dict):
                errors.append(f"Mesh {mesh_index} primitive {primitive_index} is not an object.")
                continue
            attrs = primitive.get("attributes", {})
            if not isinstance(attrs, dict):
                errors.append(
                    f"Mesh {mesh_index} primitive {primitive_index} has invalid attributes."
                )
                continue
            position_index = attrs.get("POSITION")
            if (
                isinstance(position_index, bool)
                or not isinstance(position_index, int)
                or position_index < 0
                or position_index >= len(accessors)
            ):
                errors.append(
                    f"Mesh {mesh_index} primitive {primitive_index} has no valid POSITION accessor."
                )
                position_count = 0
            else:
                position = accessors[position_index]
                position_count = position.get("count", 0) if isinstance(position, dict) else 0
                if not isinstance(position, dict):
                    errors.append(
                        f"Mesh {mesh_index} primitive {primitive_index} POSITION accessor is not an object."
                    )
                if (
                    isinstance(position_count, bool)
                    or not isinstance(position_count, int)
                    or position_count < 0
                ):
                    errors.append(
                        f"Mesh {mesh_index} primitive {primitive_index} has invalid POSITION count."
                    )
                    position_count = 0
                if isinstance(position_count, int):
                    vertices += position_count
            if "NORMAL" not in attrs:
                warnings.append(
                    f"Mesh {mesh_index} primitive {primitive_index} has no NORMAL attribute."
                )
            if "TEXCOORD_0" not in attrs:
                warnings.append(
                    f"Mesh {mesh_index} primitive {primitive_index} has no TEXCOORD_0 UV attribute."
                )
            mode = primitive.get("mode", 4)
            index_ref = primitive.get("indices")
            if index_ref is not None:
                if (
                    isinstance(index_ref, bool)
                    or not isinstance(index_ref, int)
                    or index_ref < 0
                    or index_ref >= len(accessors)
                ):
                    errors.append(
                        f"Mesh {mesh_index} primitive {primitive_index} has an invalid indices accessor."
                    )
                    index_count = 0
                else:
                    index_accessor = accessors[index_ref]
                    index_count = (
                        index_accessor.get("count", 0) if isinstance(index_accessor, dict) else 0
                    )
                    if not isinstance(index_accessor, dict):
                        errors.append(
                            f"Mesh {mesh_index} primitive {primitive_index} index accessor is not an object."
                        )
            else:
                index_count = position_count
            if isinstance(index_count, bool) or not isinstance(index_count, int) or index_count < 0:
                errors.append(
                    f"Mesh {mesh_index} primitive {primitive_index} has an invalid index count."
                )
                index_count = 0
            if mode == 4:
                if index_count % 3:
                    errors.append(
                        f"Mesh {mesh_index} primitive {primitive_index} triangle index count is not divisible by 3."
                    )
                triangles += index_count // 3
            elif mode in (5, 6):
                triangles += max(0, index_count - 2)
            elif mode in (0, 1, 2, 3):
                warnings.append(
                    f"Mesh {mesh_index} primitive {primitive_index} is not a triangle surface (mode {mode})."
                )
            else:
                errors.append(
                    f"Mesh {mesh_index} primitive {primitive_index} uses invalid primitive mode {mode}."
                )

    if meshes == 0:
        warnings.append("GLB contains no meshes.")
    if primitives == 0:
        warnings.append("GLB contains no mesh primitives.")
    if triangles == 0 and primitives:
        warnings.append("No triangle faces were counted; verify primitive modes and geometry.")
    return {
        "status": "valid" if not errors else "invalid",
        "bytes": len(data),
        "glb_version": version,
        "gltf_version": asset_doc.get("version"),
        "meshes": meshes,
        "primitives": primitives,
        "vertices": vertices,
        "triangles": triangles,
        "has_embedded_bin": bin_length > 0,
        "errors": errors,
        "warnings": warnings,
    }

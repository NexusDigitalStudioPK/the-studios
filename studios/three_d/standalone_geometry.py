"""Standalone geometry backend for Sculta 3D Studio.

Generates basic solid primitives (box, sphere, cylinder) as GLB 2.0 without
requiring the external Sculta CLI. This is a fallback geometry kernel: it
produces simple, watertight meshes suitable for placeholder assets and
prototyping, not a replacement for the full Sculta modeling kernel.

All output is deterministic (no randomness) so the same script always yields
the same GLB bytes.
"""

from __future__ import annotations

import json
import math
import struct
from array import array
from pathlib import Path
from typing import Any


def _accessor(
    buffer_view: int,
    component_type: int,
    count: int,
    type_str: str,
    byte_offset: int,
    min_val: list[float] | None = None,
    max_val: list[float] | None = None,
) -> dict[str, Any]:
    accessor: dict[str, Any] = {
        "bufferView": buffer_view,
        "componentType": component_type,
        "count": count,
        "type": type_str,
    }
    if byte_offset:
        accessor["byteOffset"] = byte_offset
    if min_val is not None:
        accessor["min"] = min_val
    if max_val is not None:
        accessor["max"] = max_val
    return accessor


def _box_mesh(size: list[float]) -> tuple[list[float], list[int]]:
    """Generate a unit cube centered at origin, scaled by size."""
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    # 8 corners
    positions = [
        -sx,
        -sy,
        -sz,
        sx,
        -sy,
        -sz,
        sx,
        sy,
        -sz,
        -sx,
        sy,
        -sz,
        -sx,
        -sy,
        sz,
        sx,
        -sy,
        sz,
        sx,
        sy,
        sz,
        -sx,
        sy,
        sz,
    ]
    # 12 triangles (2 per face), indices CW when viewed from outside
    # (reversed so face normals point outward in a right-handed system)
    indices = [
        # -Z face (back)
        0,
        2,
        1,
        0,
        3,
        2,
        # +Z face (front)
        4,
        5,
        6,
        4,
        6,
        7,
        # -X face (left)
        0,
        7,
        3,
        0,
        4,
        7,
        # +X face (right)
        1,
        6,
        5,
        1,
        2,
        6,
        # -Y face (bottom)
        0,
        5,
        4,
        0,
        1,
        5,
        # +Y face (top)
        3,
        6,
        2,
        3,
        7,
        6,
    ]
    return positions, indices


def _sphere_mesh(radius: float, segments: int = 16) -> tuple[list[float], list[int]]:
    """Generate a UV sphere centered at origin."""
    positions: list[float] = []
    indices: list[int] = []
    for i in range(segments + 1):
        lat = math.pi * (-0.5 + float(i) / segments)
        for j in range(segments + 1):
            lon = 2.0 * math.pi * float(j) / segments
            x = radius * math.cos(lat) * math.cos(lon)
            y = radius * math.sin(lat)
            z = radius * math.cos(lat) * math.sin(lon)
            positions.extend([x, y, z])
    for i in range(segments):
        for j in range(segments):
            first = i * (segments + 1) + j
            second = first + segments + 1
            indices.extend([first, second, first + 1])
            indices.extend([second, second + 1, first + 1])
    return positions, indices


def _cylinder_mesh(
    radius: float, height: float, segments: int = 16
) -> tuple[list[float], list[int]]:
    """Generate a cylinder centered at origin, aligned to Y axis."""
    positions: list[float] = []
    indices: list[int] = []
    h = height / 2
    # Side vertices
    for i in range(segments + 1):
        angle = 2.0 * math.pi * float(i) / segments
        x = radius * math.cos(angle)
        z = radius * math.sin(angle)
        positions.extend([x, h, z])  # top
        positions.extend([x, -h, z])  # bottom
    # Top cap center
    positions.extend([0.0, h, 0.0])
    top_center = len(positions) // 3 - 1
    # Bottom cap center
    positions.extend([0.0, -h, 0.0])
    bottom_center = len(positions) // 3 - 1
    # Side triangles
    for i in range(segments):
        i0 = i * 2
        i1 = ((i + 1) % segments) * 2
        indices.extend([i0, i1, i0 + 1])
        indices.extend([i1, i1 + 1, i0 + 1])
    # Top cap triangles
    for i in range(segments):
        i0 = i * 2
        i1 = ((i + 1) % segments) * 2
        indices.extend([top_center, i1, i0])
    # Bottom cap triangles
    for i in range(segments):
        i0 = i * 2 + 1
        i1 = ((i + 1) % segments) * 2 + 1
        indices.extend([bottom_center, i0, i1])
    return positions, indices


def _encode_gltf_json(gltf: dict[str, Any]) -> bytes:
    return json.dumps(gltf).encode("utf-8")


def _build_glb(positions: list[float], indices: list[int]) -> bytes:
    """Build a minimal GLB 2.0 file from position + index data."""
    pos_bytes = array("f", positions).tobytes()
    idx_bytes = array("H", indices).tobytes()

    # Align helpers
    def align4(n: int) -> int:
        return (n + 3) & ~3

    pos_aligned = align4(len(pos_bytes))
    idx_aligned = align4(len(idx_bytes))
    json_bytes = b""  # filled below
    bin_chunk = b"\x00" * (pos_aligned + idx_aligned)
    # Write position data
    bin_chunk = bytearray(bin_chunk)
    bin_chunk[0 : len(pos_bytes)] = pos_bytes
    bin_chunk[pos_aligned : pos_aligned + len(idx_bytes)] = idx_bytes

    # Build GLTF JSON
    gltf = {
        "asset": {"version": "2.0", "minVersion": "2.0"},
        "scene": 0,
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [
            {
                "primitives": [
                    {
                        "attributes": {"POSITION": 0},
                        "indices": 1,
                        "mode": 4,  # TRIANGLES
                    }
                ]
            }
        ],
        "accessors": [
            _accessor(
                0,
                5126,
                len(positions) // 3,
                "VEC3",
                0,
                min_val=[min(positions[i::3]) for i in range(3)],
                max_val=[max(positions[i::3]) for i in range(3)],
            ),
            _accessor(1, 5123, len(indices), "SCALAR", pos_aligned),
        ],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": pos_aligned},
            {"buffer": 0, "byteOffset": pos_aligned, "byteLength": idx_aligned},
        ],
        "buffers": [{"byteLength": pos_aligned + idx_aligned}],
    }
    json_bytes = _encode_gltf_json(gltf)
    json_aligned = align4(len(json_bytes))
    json_padded = json_bytes + b"\x20" * (json_aligned - len(json_bytes))

    # GLB header
    header = struct.pack("<III", 0x46546C67, 2, 0)  # magic, version, length placeholder
    # Chunk 0: JSON
    chunk0_type = struct.pack("<I", 0x4E4F534A)  # JSON
    chunk0 = chunk0_type + struct.pack("<I", json_aligned) + json_padded
    # Chunk 1: BIN
    chunk1_type = struct.pack("<I", 0x004E4942)  # BIN \0
    chunk1 = chunk1_type + struct.pack("<I", len(bin_chunk)) + bytes(bin_chunk)

    total_length = len(header) + len(chunk0) + len(chunk1)
    header = struct.pack("<III", 0x46546C67, 2, total_length)
    return header + chunk0 + chunk1


def generate_primitive(
    kind: str,
    size: list[float] | None = None,
    radius: float | None = None,
    height: float | None = None,
    segments: int = 16,
) -> tuple[list[float], list[int]]:
    """Generate a primitive mesh. Returns (positions, indices)."""
    if kind == "box":
        if size is None:
            size = [1.0, 1.0, 1.0]
        return _box_mesh(size)
    if kind == "sphere":
        if radius is None:
            radius = 1.0
        return _sphere_mesh(radius, segments)
    if kind == "cylinder":
        if radius is None:
            radius = 1.0
        if height is None:
            height = 1.0
        return _cylinder_mesh(radius, height, segments)
    raise ValueError(f"unknown primitive kind: {kind!r}; choose box, sphere or cylinder")


def write_glb(path: Path, positions: list[float], indices: list[int]) -> None:
    """Write a GLB file to path."""
    glb = _build_glb(positions, indices)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(glb)

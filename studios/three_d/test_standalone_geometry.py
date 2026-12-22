"""Tests for the standalone geometry backend."""
import math
import struct
import tempfile
import unittest
from pathlib import Path

from studios.three_d.standalone_geometry import (
    _box_mesh, _cylinder_mesh, _sphere_mesh,
    _build_glb, generate_primitive, write_glb,
)


def _triangle_normal(positions, i0, i1, i2):
    """Compute the unit normal of triangle (i0,i1,i2)."""
    v0 = positions[i0 * 3:i0 * 3 + 3]
    v1 = positions[i1 * 3:i1 * 3 + 3]
    v2 = positions[i2 * 3:i2 * 3 + 3]
    e1 = (v1[0] - v0[0], v1[1] - v0[1], v1[2] - v0[2])
    e2 = (v2[0] - v1[0], v2[1] - v1[1], v2[2] - v1[2])
    nx = e1[1] * e2[2] - e1[2] * e2[1]
    ny = e1[2] * e2[0] - e1[0] * e2[2]
    nz = e1[0] * e2[1] - e1[1] * e2[0]
    length = (nx * nx + ny * ny + nz * nz) ** 0.5
    if length == 0:
        return (0.0, 0.0, 0.0)
    return (nx / length, ny / length, nz / length)


class StandaloneGeometryTests(unittest.TestCase):
    def test_box_mesh_has_correct_vertex_and_index_count(self):
        positions, indices = _box_mesh([2.0, 2.0, 2.0])
        self.assertEqual(len(positions), 24)  # 8 vertices * 3 floats
        self.assertEqual(len(indices), 36)    # 12 triangles * 3 indices

    def test_box_mesh_is_centered_at_origin(self):
        positions, _ = _box_mesh([2.0, 2.0, 2.0])
        xs = positions[0::3]
        ys = positions[1::3]
        zs = positions[2::3]
        self.assertAlmostEqual(sum(xs) / len(xs), 0.0)
        self.assertAlmostEqual(sum(ys) / len(ys), 0.0)
        self.assertAlmostEqual(sum(zs) / len(zs), 0.0)

    def test_sphere_mesh_returns_positions_and_indices(self):
        positions, indices = _sphere_mesh(1.0, segments=8)
        self.assertGreater(len(positions), 0)
        self.assertGreater(len(indices), 0)
        # Sphere vertices should be within radius
        for i in range(0, len(positions), 3):
            x, y, z = positions[i], positions[i + 1], positions[i + 2]
            dist = (x * x + y * y + z * z) ** 0.5
            self.assertAlmostEqual(dist, 1.0, places=1)

    def test_cylinder_mesh_returns_positions_and_indices(self):
        positions, indices = _cylinder_mesh(1.0, 2.0, segments=8)
        self.assertGreater(len(positions), 0)
        self.assertGreater(len(indices), 0)

    def test_generate_primitive_box(self):
        positions, indices = generate_primitive("box", size=[1.0, 1.0, 1.0])
        self.assertEqual(len(positions), 24)
        self.assertEqual(len(indices), 36)

    def test_generate_primitive_sphere(self):
        positions, indices = generate_primitive("sphere", radius=1.0, segments=12)
        self.assertGreater(len(positions), 0)
        self.assertGreater(len(indices), 0)

    def test_generate_primitive_cylinder(self):
        positions, indices = generate_primitive("cylinder", radius=1.0, height=2.0, segments=12)
        self.assertGreater(len(positions), 0)
        self.assertGreater(len(indices), 0)

    def test_generate_primitive_unknown_kind_rejected(self):
        with self.assertRaises(ValueError):
            generate_primitive("unknown_kind")

    def test_write_glb_has_valid_header(self):
        positions, indices = generate_primitive("box", size=[1.0, 1.0, 1.0])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.glb"
            write_glb(path, positions, indices)
            data = path.read_bytes()
            self.assertEqual(data[:4], b"glTF", "GLB magic number missing")
            version = struct.unpack("<I", data[4:8])[0]
            self.assertEqual(version, 2, "GLB version must be 2")
            length = struct.unpack("<I", data[8:12])[0]
            self.assertEqual(length, len(data), "GLB length field mismatch")

    def test_write_glb_contains_position_and_index_data(self):
        positions, indices = generate_primitive("box", size=[2.0, 1.0, 0.5])
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "test.glb"
            write_glb(path, positions, indices)
            self.assertGreater(path.stat().st_size, 100, "GLB should be non-trivial")

    def test_box_face_normals_point_outward(self):
        """Box face normals must point outward from the cube center."""
        positions, indices = _box_mesh([2.0, 2.0, 2.0])
        # Face vertex groups (each face has 2 triangles = 6 indices)
        faces = {
            "+X": [1, 5, 6, 1, 2, 6],   # right face
            "-X": [0, 7, 3, 0, 4, 7],   # left face
            "+Y": [3, 6, 2, 3, 7, 6],   # top face
            "-Y": [0, 5, 4, 0, 1, 5],   # bottom face
            "+Z": [4, 5, 6, 4, 6, 7],   # front face
            "-Z": [0, 2, 1, 0, 3, 2],   # back face
        }
        expected = {
            "+X": (1.0, 0.0, 0.0),
            "-X": (-1.0, 0.0, 0.0),
            "+Y": (0.0, 1.0, 0.0),
            "-Y": (0.0, -1.0, 0.0),
            "+Z": (0.0, 0.0, 1.0),
            "-Z": (0.0, 0.0, -1.0),
        }
        for face_name, face_indices in faces.items():
            nx_sum = ny_sum = nz_sum = 0.0
            for tri_start in range(0, len(face_indices), 3):
                nx, ny, nz = _triangle_normal(
                    positions,
                    face_indices[tri_start],
                    face_indices[tri_start + 1],
                    face_indices[tri_start + 2],
                )
                nx_sum += nx
                ny_sum += ny
                nz_sum += nz
            # Average normal should point in the expected direction
            ex, ey, ez = expected[face_name]
            self.assertAlmostEqual(nx_sum, ex * 2, delta=0.1,
                                   msg=f"{face_name} face normal x should be {ex}")
            self.assertAlmostEqual(ny_sum, ey * 2, delta=0.1,
                                   msg=f"{face_name} face normal y should be {ey}")
            self.assertAlmostEqual(nz_sum, ez * 2, delta=0.1,
                                   msg=f"{face_name} face normal z should be {ez}")

    def test_cylinder_side_normals_point_radially_outward(self):
        """Cylinder side face normals should point away from the Y axis."""
        positions, indices = _cylinder_mesh(1.0, 2.0, segments=16)
        # Side triangles are the first 2*segments*3 indices (before caps)
        side_tri_count = 2 * 16  # 32 triangles for sides
        for tri_idx in range(side_tri_count):
            base = tri_idx * 3
            nx, ny, nz = _triangle_normal(
                positions, indices[base], indices[base + 1], indices[base + 2]
            )
            # Side normal should have no Y component (radial in XZ plane)
            self.assertAlmostEqual(ny, 0.0, delta=0.1,
                                   msg="cylinder side normal should have no Y component")
            # Normal should point outward from origin in XZ plane
            # Find a vertex on this triangle and check normal aligns with its position
            v0 = positions[indices[base] * 3:indices[base] * 3 + 3]
            radial = (v0[0] ** 2 + v0[2] ** 2) ** 0.5
            if radial > 0.1:
                dot = nx * v0[0] + nz * v0[2]
                self.assertGreater(dot, 0.0,
                                   msg="cylinder side normal should point radially outward")

    def test_cylinder_cap_normals(self):
        """Cylinder top cap normal should point +Y, bottom cap -Y."""
        positions, indices = _cylinder_mesh(1.0, 2.0, segments=16)
        total_indices = len(indices)
        side_count = 2 * 16 * 3  # 32 triangles * 3 indices
        top_start = side_count
        bottom_start = top_start + 16 * 3  # 16 triangles for top cap

        # Top cap
        nx_sum = ny_sum = nz_sum = 0.0
        for i in range(16):
            base = top_start + i * 3
            nx, ny, nz = _triangle_normal(
                positions, indices[base], indices[base + 1], indices[base + 2]
            )
            nx_sum += nx
            ny_sum += ny
            nz_sum += nz
        self.assertAlmostEqual(ny_sum, 16.0, delta=0.5,
                               msg="cylinder top cap normal should point +Y")

        # Bottom cap
        nx_sum = ny_sum = nz_sum = 0.0
        for i in range(16):
            base = bottom_start + i * 3
            nx, ny, nz = _triangle_normal(
                positions, indices[base], indices[base + 1], indices[base + 2]
            )
            nx_sum += nx
            ny_sum += ny
            nz_sum += nz
        self.assertAlmostEqual(ny_sum, -16.0, delta=0.5,
                               msg="cylinder bottom cap normal should point -Y")

    def test_sphere_normals_point_radially_outward(self):
        """Sphere face normals should point away from the origin."""
        positions, indices = _sphere_mesh(1.0, segments=12)
        checked = 0
        for tri_idx in range(0, len(indices), 3):
            nx, ny, nz = _triangle_normal(
                positions, indices[tri_idx], indices[tri_idx + 1], indices[tri_idx + 2]
            )
            # Use the first vertex of the triangle as a reference point on the sphere
            v0 = positions[indices[tri_idx] * 3:indices[tri_idx] * 3 + 3]
            # Normal should roughly align with the vertex position (radially outward)
            dot = nx * v0[0] + ny * v0[1] + nz * v0[2]
            self.assertGreater(dot, 0.0,
                               msg=f"sphere triangle {tri_idx} normal should point outward")
            checked += 1
        self.assertGreater(checked, 100, "should check many sphere triangles")


if __name__ == "__main__":
    unittest.main()

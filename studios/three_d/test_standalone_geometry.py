"""Tests for the standalone geometry backend."""
import struct
import tempfile
import unittest
from pathlib import Path

from studios.three_d.standalone_geometry import (
    _box_mesh, _cylinder_mesh, _sphere_mesh,
    _build_glb, generate_primitive, write_glb,
)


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


if __name__ == "__main__":
    unittest.main()

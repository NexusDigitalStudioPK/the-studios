import json
import struct
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from studios.three_d.three_d_studio import generate_model


def valid_glb():
    document = {
        "asset": {"version": "2.0"},
        "accessors": [{"count": 3}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0}}]}],
    }
    payload = json.dumps(document, separators=(",", ":")).encode("utf-8")
    payload += b" " * ((-len(payload)) % 4)
    chunk = struct.pack("<II", len(payload), 0x4E4F534A) + payload
    return struct.pack("<III", 0x46546C67, 2, 12 + len(chunk)) + chunk


class ThreeDStudioTests(unittest.TestCase):
    def test_saves_source_and_generates_standalone_glb_without_binary(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = generate_model('units("m")\nbody = box(1, 2, 3)', temp)
            self.assertEqual(result["status"], "generated")
            self.assertTrue(result.get("standalone"), "standalone fallback should be used")
            self.assertTrue(Path(temp, "model.sculta").is_file())
            self.assertTrue(Path(temp, "asset.glb").is_file())
            self.assertTrue(Path(temp, "3d_manifest.json").is_file())
            self.assertGreater(len(result["outputs"]), 0)
            self.assertEqual(result["outputs"][0]["path"], "asset.glb")

    def test_cli_success_requires_valid_non_empty_glb(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                (Path(cwd) / "asset.glb").write_bytes(valid_glb())
                (Path(cwd) / "preview.png").write_bytes(b"preview")
                (Path(cwd) / "blueprint.svg").write_bytes(b"blueprint")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with (
                patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run),
                patch(
                    "studios.three_d.three_d_studio.validate_final_media",
                    return_value={"status": "pass", "bytes": 1234, "minimumBytes": 1},
                ),
            ):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))

            self.assertEqual(result["status"], "generated")
            self.assertEqual(len(result["outputs"]), 3)
            self.assertEqual(result["glb_validation"]["status"], "valid")
            self.assertEqual(len(result["studioManifest"]["sha256"]), 64)

    def test_invalid_glb_is_incomplete_and_retained(self):
        """Invalid GLB is marked incomplete but retained (not removed) without a floor."""
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                (Path(cwd) / "asset.glb").write_bytes(b"not a GLB")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))
            self.assertEqual(result["status"], "incomplete")
            # Invalid GLB is retained (not removed) when no floor is configured
            self.assertTrue(
                Path(root, "generated", "asset.glb").is_file(),
                "invalid GLB is retained for debugging when no floor is set",
            )

    def test_undersized_glb_is_removed_but_supporting_outputs_remain(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")

            def fake_run(command, input, text, cwd, capture_output, check, timeout):
                (Path(cwd) / "asset.glb").write_bytes(valid_glb())
                (Path(cwd) / "preview.png").write_bytes(b"preview")
                (Path(cwd) / "blueprint.svg").write_bytes(b"blueprint")
                return SimpleNamespace(returncode=0, stdout="OK", stderr="")

            with (
                patch("studios.three_d.three_d_studio.subprocess.run", side_effect=fake_run),
                patch(
                    "studios.three_d.three_d_studio.validate_final_media",
                    side_effect=ValueError("below the required minimum"),
                ),
            ):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))

            self.assertEqual(result["status"], "incomplete")
            self.assertFalse(Path(root, "generated", "asset.glb").is_file())
            self.assertTrue(Path(root, "generated", "preview.png").is_file())
            self.assertTrue(Path(root, "generated", "blueprint.svg").is_file())
            self.assertEqual(len(result["outputs"]), 2)

    def test_cli_success_without_glb_is_incomplete(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            binary = root / "sculta"
            binary.write_text("fake executable", encoding="utf-8")
            with patch(
                "studios.three_d.three_d_studio.subprocess.run",
                return_value=SimpleNamespace(returncode=0, stdout="OK", stderr=""),
            ):
                result = generate_model("body = box(1, 1, 1)", root / "generated", str(binary))
            self.assertEqual(result["status"], "incomplete")

    def test_invalid_source_and_timeout_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                generate_model(" ", temp)
            with self.assertRaises(ValueError):
                generate_model("body = box(1,1,1)", temp, timeout=0)

    def test_standalone_sphere_and_cylinder_generate_glb(self):
        for kind, script in (
            ("sphere", 'units("m")\nball = icosphere(1.0, subdiv=2)'),
            ("cylinder", 'units("mm")\ncan = cyl(1.0, 2.0, segs=12)'),
        ):
            with tempfile.TemporaryDirectory() as temp:
                with patch(
                    "studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None
                ):
                    result = generate_model(script, temp)
                self.assertEqual(result["status"], "generated", f"{kind} should generate")
                self.assertTrue(result.get("standalone"), f"{kind} should use standalone fallback")
                self.assertEqual(result.get("standaloneKind"), kind)
                self.assertTrue(Path(temp, "asset.glb").is_file())
                self.assertGreater(result["outputs"][0]["bytes"], 0)

    def test_standalone_glb_has_valid_header(self):
        with tempfile.TemporaryDirectory() as temp:
            with patch("studios.three_d.three_d_studio._resolve_sculta_binary", return_value=None):
                result = generate_model('units("m")\nbody = box(1, 1, 1)', temp)
            glb_path = Path(temp, "asset.glb")
            data = glb_path.read_bytes()
            self.assertEqual(data[:4], b"glTF", "GLB magic number missing")
            self.assertEqual(struct.unpack("<I", data[4:8])[0], 2, "GLB version must be 2")


if __name__ == "__main__":
    unittest.main()

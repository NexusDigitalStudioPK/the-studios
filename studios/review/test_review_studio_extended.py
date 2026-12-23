"""Tests for the Review Studio module."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios.review import review_studio


class ReviewStudioTests(unittest.TestCase):
    def test_workspace_path_escape_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio._path("../outside.mp4", must_exist=False)

    def test_absolute_path_outside_workspace_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio._path("/tmp/outside.mp4", must_exist=False)

    def test_non_object_plan_is_rejected(self):
        with self.assertRaises(ValueError):
            review_studio.plan_lint(["not", "an", "object"])

    def test_revision_limit_is_five(self):
        self.assertEqual(review_studio.MAX_ITERATIONS, 5)

    def test_undersized_final_video_not_removed_without_floor(self):
        """Without a configured floor, undersized video is NOT removed."""
        import os
        with tempfile.TemporaryDirectory() as temp:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = temp
            try:
                source = Path(temp) / "source.mp4"
                source.write_bytes(b"source")
                output = str(Path(temp) / "final.mp4")
                Path(output).write_bytes(b"small")

                def fake_render(script, output, fast):
                    Path(output).write_bytes(b"small")
                    return {"path": output}

                with patch.object(review_studio, "plan_lint", return_value={"ok": True}), \
                     patch.object(review_studio, "_render", side_effect=fake_render):
                    result = review_studio.render_final({"input_video": str(source)}, output=output)
                self.assertTrue(Path(output).is_file(),
                                "video without floor should NOT be removed")
                self.assertEqual(result["path"], output)
            finally:
                os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)

    def test_inspect_texture_returns_dimensions_and_alpha(self):
        with tempfile.TemporaryDirectory() as temp:
            # Create a minimal valid PNG (at least 33 bytes for IHDR + CRC)
            png_path = Path(temp) / "test.png"
            png_data = (b"\x89PNG\r\n\x1a\n"  # PNG signature
                        b"IHDR"                 # chunk type
                        b"\x00\x00\x00\x01"     # width = 1
                        b"\x00\x00\x00\x01"     # height = 1
                        b"\x08\x06\x00\x00\x00" # bit depth, color type, compression, filter, interlace
                        b"\x00\x00\x00\x00"     # CRC (placeholder)
                        b"\x00\x00\x00\x00")     # extra padding
            png_path.write_bytes(png_data)
            # Patch _path to return the actual file path
            with patch.object(review_studio, "_path", return_value=png_path):
                result = review_studio.inspect_texture(str(png_path))
            self.assertIn("width", result)
            self.assertIn("height", result)
            self.assertIn("alpha_channel_present", result)
            self.assertIn("preview", result)

    def test_compare_images_returns_comparison_sheet(self):
        with tempfile.TemporaryDirectory() as temp:
            before = Path(temp) / "before.png"
            after = Path(temp) / "after.png"
            png_data = (b"\x89PNG\r\n\x1a\n"
                        b"IHDR"
                        b"\x00\x00\x00\x01\x00\x00\x00\x01"
                        b"\x08\x06\x00\x00\x00"
                        b"\x00\x00\x00\x00"
                        b"\x00\x00\x00\x00")
            before.write_bytes(png_data)
            after.write_bytes(png_data)
            # Create the comparison output file that _run would normally create
            comparison_path = review_studio.STATE_DIR / "inspection" / "compare-before-after.png"
            comparison_path.parent.mkdir(parents=True, exist_ok=True)
            comparison_path.write_bytes(png_data)
            with patch.object(review_studio, "_path", side_effect=[before, after]), \
                 patch.object(review_studio, "_run", return_value=None):
                result = review_studio.compare_images(str(before), str(after))
            self.assertIn("comparison_sheet", result)
            self.assertIn("path", result)

    def test_compare_audio_returns_rms_delta(self):
        with tempfile.TemporaryDirectory() as temp:
            before = Path(temp) / "before.wav"
            after = Path(temp) / "after.wav"
            # Create minimal WAV files
            import wave, struct
            for path, samples in ((before, [0] * 100), (after, [1000] * 100)):
                with wave.open(str(path), "wb") as wav:
                    wav.setnchannels(1)
                    wav.setsampwidth(2)
                    wav.setframerate(8000)
                    wav.writeframes(b"".join(struct.pack("<h", s) for s in samples))
            result = review_studio.compare_audio(str(before), str(after))
            self.assertIn("before", result)
            self.assertIn("after", result)
            self.assertIn("delta", result)
            self.assertIn("listening_required", result)


if __name__ == "__main__":
    unittest.main()

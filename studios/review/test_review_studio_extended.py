"""Tests for the Review Studio Module."""

import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from studios.review import review_studio


def _make_png(width=1, height=1):
    """Create a minimal valid RGBA PNG."""
    import zlib

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    ihdr_crc = struct.pack(">I", zlib.crc32(b"IHDR" + ihdr) & 0xFFFFFFFF)
    ihdr_chunk = struct.pack(">I", 13) + b"IHDR" + ihdr + ihdr_crc
    raw = b"\x00" + b"\x00\x00\x00\xff"
    compressed = zlib.compress(raw)
    idat_crc = struct.pack(">I", zlib.crc32(b"IDAT" + compressed) & 0xFFFFFFFF)
    idat_chunk = struct.pack(">I", len(compressed)) + b"IDAT" + compressed + idat_crc
    iend_crc = struct.pack(">I", zlib.crc32(b"IEND") & 0xFFFFFFFF)
    iend_chunk = struct.pack(">I", 0) + b"IEND" + iend_crc
    return b"\x89PNG\r\n\x1a\n" + ihdr_chunk + idat_chunk + iend_chunk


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

                # Patch ROOT and STATE_DIR to temp dir so path checks pass
                with (
                    patch.object(review_studio, "plan_lint", return_value={"ok": True}),
                    patch.object(review_studio, "_render", side_effect=fake_render),
                    patch.object(review_studio, "ROOT", Path(temp)),
                    patch.object(review_studio, "STATE_DIR", Path(temp) / ".sculta-review"),
                    patch("studios.mcp_stdio.output_root", return_value=Path(temp)),
                ):
                    result = review_studio.render_final({"input_video": str(source)}, output=output)
                self.assertTrue(Path(output).is_file(), "video without floor should NOT be removed")
                self.assertEqual(result["path"], output)
            finally:
                os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)

    def test_inspect_texture_returns_dimensions_and_alpha(self):
        with tempfile.TemporaryDirectory() as temp:
            png_path = Path(temp) / "test.png"
            png_path.write_bytes(_make_png())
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
            before.write_bytes(_make_png())
            after.write_bytes(_make_png())
            with (
                patch.object(review_studio, "_path", side_effect=[before, after]),
                patch.object(review_studio, "_run", return_value=None),
            ):
                result = review_studio.compare_images(str(before), str(after))
            self.assertIn("comparison_sheet", result)
            self.assertIn("path", result)

    def test_compare_audio_returns_rms_delta(self):
        import os

        with tempfile.TemporaryDirectory() as temp:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = temp
            try:
                before = Path(temp) / "before.wav"
                after = Path(temp) / "after.wav"
                import struct
                import wave

                for path, samples in ((before, [0] * 100), (after, [1000] * 100)):
                    with wave.open(str(path), "wb") as wav:
                        wav.setnchannels(1)
                        wav.setsampwidth(2)
                        wav.setframerate(8000)
                        wav.writeframes(b"".join(struct.pack("<h", s) for s in samples))
                with (
                    patch.object(review_studio, "ROOT", Path(temp)),
                    patch.object(review_studio, "STATE_DIR", Path(temp) / ".sculta-review"),
                ):
                    result = review_studio.compare_audio(str(before), str(after))
                self.assertIn("before", result)
                self.assertIn("after", result)
                self.assertIn("delta", result)
                self.assertIn("listening_required", result)
            finally:
                os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)


if __name__ == "__main__":
    unittest.main()

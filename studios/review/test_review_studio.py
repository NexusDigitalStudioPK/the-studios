from __future__ import annotations
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from studios.review import review_studio

class ReviewSafetyTests(unittest.TestCase):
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
        from unittest.mock import patch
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
                with patch.object(review_studio, "plan_lint", return_value={"ok": True}), \
                     patch.object(review_studio, "_render", side_effect=fake_render), \
                     patch.object(review_studio, "ROOT", Path(temp)), \
                     patch.object(review_studio, "STATE_DIR", Path(temp) / ".sculta-review"), \
                     patch("studios.mcp_stdio.output_root", return_value=Path(temp)):
                    result = review_studio.render_final({"input_video": str(source)}, output=output)
                self.assertTrue(Path(output).is_file(),
                                "video without floor should NOT be removed")
                self.assertEqual(result["path"], output)
            finally:
                os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)


if __name__ == "__main__":
    unittest.main()

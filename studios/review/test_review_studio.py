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

    def test_undersized_final_video_is_removed_before_revision(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "source.mp4"
            source.write_bytes(b"source")
            output = str(Path(temp) / "final.mp4")
            Path(output).write_bytes(b"small")

            def fake_render(script, output, fast):
                Path(output).write_bytes(b"small")
                return {"path": output}

            with patch.object(review_studio, "plan_lint", return_value={"ok": True}), \
                 patch.object(review_studio, "_render", side_effect=fake_render):
                with self.assertRaises(ValueError):
                    review_studio.render_final({"input_video": str(source)}, output=output)
            self.assertFalse(Path(output).is_file(),
                             "an undersized final video must be removed before revision")


if __name__ == "__main__":
    unittest.main()

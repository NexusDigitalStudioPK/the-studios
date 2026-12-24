from __future__ import annotations

import io
import os
import tempfile
import time
import unittest
import wave
import zipfile
from pathlib import Path
from unittest.mock import patch

from studios.effects_pipeline.core import MIN_FINAL_MEDIA_BYTES, SCHEMA, EffectsPipeline
from studios.vfx.vfx_studio import encode_rgba_png


class EffectsPipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old_output = os.environ.get("SCULTA_STUDIOS_OUTPUT")
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name
        self.media_size_patch = patch("studios.effects_pipeline.core.MIN_FINAL_MEDIA_BYTES", 1)
        self.media_size_patch.start()
        self.shared_media_size_patch = patch("studios.media_policy.MIN_FINAL_MEDIA_BYTES", 1)
        self.shared_media_size_patch.start()
        self.pipeline = EffectsPipeline(root=self.temp.name, max_workers=1)

    def tearDown(self):
        if self.old_output is None:
            os.environ.pop("SCULTA_STUDIOS_OUTPUT", None)
        else:
            os.environ["SCULTA_STUDIOS_OUTPUT"] = self.old_output
        self.pipeline._executor.shutdown(wait=True, cancel_futures=True)
        self.media_size_patch.stop()
        self.shared_media_size_patch.stop()
        self.temp.cleanup()

    def _project(self):
        return self.pipeline.create_project("Combat Event", "roblox", "preview", 2.0, 24)

    def _wait_job(self, job_id):
        deadline = time.time() + 25
        while time.time() < deadline:
            job = self.pipeline.get_job(job_id)
            if job["status"] in {"completed", "failed"}:
                return job
            time.sleep(0.05)
        self.fail("render job did not complete within the test window")

    def test_final_generated_media_has_no_default_floor(self):
        """No minimum file size is enforced by default."""
        self.assertEqual(MIN_FINAL_MEDIA_BYTES, 0)
        sample = Path(self.temp.name) / "deliverable.wav"
        sample.write_bytes(b"genuine-audio")
        # With no floor, even tiny files pass validation
        receipt = self.pipeline._validate_final_media_size(sample, "test audio")
        self.assertEqual(receipt["status"], "pass")
        # With an opt-in floor, undersized files are rejected
        with patch("studios.effects_pipeline.core.MIN_FINAL_MEDIA_BYTES", 1000):
            with self.assertRaisesRegex(ValueError, "below the required minimum"):
                self.pipeline._validate_final_media_size(sample, "test audio")
        self.assertTrue(self.pipeline._is_final_generated_media(Path("effect_flipbook.png")))
        self.assertTrue(self.pipeline._is_final_generated_media(Path("sound.wav")))
        self.assertFalse(self.pipeline._is_final_generated_media(Path("preview_4view.png")))
        self.assertFalse(self.pipeline._is_final_generated_media(Path("effect.json")))

    def test_project_contract_is_persistent_and_uses_shared_timeline(self):
        project = self._project()
        self.assertEqual(project["schema"], SCHEMA)
        self.assertEqual(project["engine"], "roblox")
        vfx = self.pipeline.add_layer(
            project["id"],
            "vfx",
            "energy",
            "energy-core",
            0.1,
            0.5,
            {
                "frames": 4,
                "resolution": 64,
                "columns": 2,
                "fps": 8,
                "seed": 5,
                "tint": [100, 180, 255],
            },
        )
        sfx = self.pipeline.add_layer(
            project["id"],
            "sfx",
            "impact",
            "impact-hit",
            0.12,
            0.15,
            {"sample_rate": 22050, "seed": 7, "volume": 0.6, "pitch": 0.9},
        )
        saved = self.pipeline.get_project(project["id"])
        self.assertEqual([x["id"] for x in saved["layers"]], [vfx["id"], sfx["id"]])
        self.assertAlmostEqual(saved["layers"][0]["startSeconds"], 0.1)
        self.assertAlmostEqual(saved["layers"][1]["startSeconds"], 0.12)
        self.assertIn("maxBytes", saved["storage"])

    def test_render_returns_both_media_groups_hashes_and_mixdown(self):
        project = self._project()
        self.pipeline.add_layer(
            project["id"],
            "vfx",
            "energy",
            "energy",
            0,
            0.5,
            {"frames": 4, "resolution": 64, "columns": 2, "fps": 8, "seed": 15},
        )
        self.pipeline.add_layer(
            project["id"],
            "sfx",
            "impact",
            "contact",
            0.1,
            0.2,
            {"sample_rate": 22050, "seed": 18, "volume": 0.7, "pitch": 1},
        )
        job = self.pipeline.render_project(project["id"])
        final = self._wait_job(job["id"])
        self.assertEqual(final["status"], "completed", final.get("error"))
        result = self.pipeline.get_result(project["id"])
        self.assertEqual(len(result["vfx"]), 1)
        self.assertEqual(len(result["sfx"]), 1)
        self.assertTrue(result["mixdown"])
        self.assertGreater(result["assetBytes"], 0)
        self.assertTrue(result["review"]["humanApproval"] is False)
        self.assertTrue(
            all(
                len(a["sha256"]) == 64 and a["bytes"] > 0
                for group in (result["vfx"], result["sfx"])
                for layer in group
                for a in layer["assets"]
            )
        )
        self.assertTrue(result["resultUrl"].endswith("/result.json"))

    def test_inspect_result_persists_automated_report_without_artistic_approval(self):
        from unittest.mock import patch

        from studios.review import review_studio

        project = self._project()
        self.pipeline.add_layer(
            project["id"],
            "vfx",
            "energy",
            "energy",
            0,
            0.5,
            {"frames": 4, "resolution": 64, "columns": 2, "fps": 8, "seed": 15},
        )
        self.pipeline.add_layer(
            project["id"],
            "sfx",
            "impact",
            "impact",
            0,
            0.2,
            {"sample_rate": 22050, "seed": 18, "volume": 0.7, "pitch": 1},
        )
        job = self.pipeline.render_project(project["id"])
        final = self._wait_job(job["id"])
        self.assertEqual(final["status"], "completed", final.get("error"))

        # Keep the test deterministic and independent of ffmpeg/ffprobe availability.
        with (
            patch.object(Path, "cwd", return_value=Path(self.temp.name)),
            patch.object(review_studio, "ROOT", Path(self.temp.name)),
            patch.object(
                review_studio,
                "inspect_texture",
                return_value={
                    "width": 64,
                    "height": 64,
                    "alpha_channel_present": True,
                    "preview": {"mimeType": "image/png", "data": "aGVsbG8="},
                },
            ),
            patch.object(
                review_studio,
                "inspect_audio",
                return_value={
                    "duration_seconds": 0.2,
                    "clipping_detected": False,
                },
            ),
        ):
            report = self.pipeline.inspect_result(project["id"])

        self.assertEqual(report["summary"]["status"], "inspection_complete")
        self.assertGreaterEqual(report["summary"]["visualAssetsInspected"], 1)
        self.assertGreaterEqual(report["summary"]["audioAssetsInspected"], 1)
        self.assertFalse(report["humanApproval"])
        self.assertEqual(report["_mcpContent"][0]["type"], "image")
        saved = self.pipeline.get_project(project["id"])
        self.assertFalse(saved["review"]["humanApproval"])
        self.assertEqual(saved["review"]["visual"], "review_required")
        self.assertTrue(
            (self.pipeline._project_dir(project["id"]) / report["reportPath"]).is_file()
        )
        with (
            patch.object(Path, "cwd", return_value=Path(self.temp.name)),
            patch.object(review_studio, "ROOT", Path(self.temp.name)),
            patch.object(
                review_studio,
                "inspect_texture",
                return_value={
                    "width": 64,
                    "height": 64,
                    "alpha_channel_present": True,
                    "preview": {"mimeType": "image/png", "data": "aGVsbG8="},
                },
            ),
            patch.object(
                review_studio,
                "inspect_audio",
                return_value={
                    "duration_seconds": 0.2,
                    "clipping_detected": False,
                },
            ),
        ):
            second_report = self.pipeline.inspect_result(project["id"])
        with (
            patch.object(Path, "cwd", return_value=Path(self.temp.name)),
            patch.object(
                review_studio,
                "compare_images",
                return_value={
                    "comparison_sheet": {"mimeType": "image/png", "data": "Y29tcGFyZQ=="},
                    "path": ".sculta-review/inspection/compare.png",
                },
            ),
            patch.object(
                review_studio,
                "compare_audio",
                return_value={
                    "before": {"rms_dbfs": -20.0},
                    "after": {"rms_dbfs": -18.0},
                    "delta": {"rms_dbfs": 2.0},
                    "listening_required": True,
                },
            ),
        ):
            comparison = self.pipeline.compare_inspections(
                project["id"], report["reportPath"], second_report["reportPath"]
            )
        self.assertEqual(comparison["summary"]["comparedVisualLayers"], 1)
        self.assertEqual(comparison["summary"]["comparedAudioLayers"], 1)
        self.assertTrue(comparison["audioComparisons"][0]["listening_required"])
        self.assertEqual(comparison["_mcpContent"][0]["type"], "image")
        self.pipeline.record_review(
            project["id"], visual="approved", audio="approved", approved=True
        )
        reviewed_result = self.pipeline.get_result(project["id"])
        self.assertEqual(reviewed_result["review"]["automatedReport"], second_report["reportPath"])
        self.assertEqual(reviewed_result["review"]["automatedStatus"], "inspection_complete")
        self.assertTrue(reviewed_result["review"]["humanApproval"])

    def test_human_visual_and_audio_uploads_become_timeline_layers_and_render(self):
        project = self._project()
        png = encode_rgba_png(4, 4, bytearray([30, 180, 230, 220] * 16))
        visual = self.pipeline.import_asset_stream(
            project["id"], "artist-spark.png", "visual", io.BytesIO(png), len(png)
        )
        audio_buffer = io.BytesIO()
        with wave.open(audio_buffer, "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(8000)
            wav.writeframes(b"\x10\x00" * 800)
        audio_data = audio_buffer.getvalue()
        audio = self.pipeline.import_asset_stream(
            project["id"], "recorded-hit.wav", "audio", io.BytesIO(audio_data), len(audio_data)
        )
        saved = self.pipeline.get_project(project["id"])
        self.assertEqual(len(saved["assets"]), 2)
        self.assertEqual(len(saved["layers"]), 2)
        self.assertEqual(saved["layers"][0]["source"]["assetId"], visual["id"])
        self.assertEqual(saved["layers"][1]["source"]["assetId"], audio["id"])
        job = self.pipeline.render_project(project["id"])
        final = self._wait_job(job["id"])
        self.assertEqual(final["status"], "completed", final.get("error"))
        result = self.pipeline.get_result(project["id"])
        self.assertEqual(len(result["vfx"]), 1)
        self.assertEqual(len(result["sfx"]), 1)
        self.assertTrue(result["mixdown"])
        self.assertTrue(
            any(a["path"].endswith("artist-spark.png") for a in result["vfx"][0]["assets"])
        )

    def test_edits_mark_previous_render_stale(self):
        project = self._project()
        layer = self.pipeline.add_layer(
            project["id"],
            "sfx",
            "impact",
            "hit",
            0,
            0.2,
            {"sample_rate": 22050, "seed": 2, "volume": 0.6, "pitch": 1},
        )
        result = self.pipeline.update_layer(
            project["id"], layer["id"], {"startSeconds": 0.25, "name": "new-hit"}
        )
        self.assertEqual(result["name"], "new-hit")
        self.assertEqual(self.pipeline.get_project(project["id"])["render"]["status"], "stale")

    def test_visual_and_audio_human_approval_are_both_required(self):
        project = self._project()
        with self.assertRaises(ValueError):
            self.pipeline.record_review(project["id"], visual="approved", approved=True)
        self.pipeline.record_review(project["id"], visual="approved", reviewer="artist")
        review = self.pipeline.record_review(
            project["id"], audio="approved", approved=True, reviewer="sound-designer"
        )
        self.assertTrue(review["humanApproval"])

    def test_large_project_zip_export_uses_zip64_compatible_archive(self):
        project = self._project()
        data = b"artist-source-data" * 1024
        self.pipeline.import_asset_stream(
            project["id"],
            "source-take.bin".replace(".bin", ".zip"),
            "source",
            io.BytesIO(data),
            len(data),
        )
        receipt = self.pipeline.export_project(project["id"])
        path = self.pipeline.file_path("effects/projects/" + project["id"] + "/" + receipt["path"])
        self.assertGreater(receipt["bytes"], 0)
        self.assertEqual(receipt["format"], "ZIP64")
        with zipfile.ZipFile(path) as archive:
            self.assertIn("project.json", archive.namelist())
            self.assertIn("assets/imported/source/", "\n".join(archive.namelist()))

    def test_unsafe_or_unsupported_imports_are_rejected(self):
        project = self._project()
        with self.assertRaises(ValueError):
            self.pipeline.import_asset_stream(
                project["id"], "../../shell.sh", "source", io.BytesIO(b"x"), 1
            )
        with self.assertRaises(ValueError):
            self.pipeline.import_asset_stream(
                project["id"], "unknown.bin", "source", io.BytesIO(b"x"), 1
            )

    def test_template_bootstrap_creates_editable_vfx_and_sfx_layers(self):
        project = self.pipeline.create_project(
            "Void Portal", "roblox", "preview", 4, 24, template="void-rift"
        )
        self.assertGreater(len([layer for layer in project["layers"] if layer["kind"] == "vfx"]), 0)
        self.assertGreater(len([layer for layer in project["layers"] if layer["kind"] == "sfx"]), 0)


if __name__ == "__main__":
    unittest.main()

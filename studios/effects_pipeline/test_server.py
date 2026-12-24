from __future__ import annotations

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from studios.effects_pipeline.core import EffectsPipeline
from studios.effects_pipeline.server import ContentLengthReader, EffectsHTTPServer, Handler


class EffectsServerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.old = {
            k: os.environ.get(k)
            for k in (
                "SCULTA_STUDIOS_OUTPUT",
                "SCULTA_EFFECTS_API_TOKEN",
                "SCULTA_EFFECTS_ALLOWED_ORIGINS",
            )
        }
        os.environ["SCULTA_STUDIOS_OUTPUT"] = self.temp.name
        os.environ.pop("SCULTA_EFFECTS_API_TOKEN", None)
        self.pipeline = EffectsPipeline(self.temp.name, max_workers=1)
        self.server = EffectsHTTPServer(("127.0.0.1", 0), Handler)
        self.server.pipeline = self.pipeline
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"
        os.environ["SCULTA_EFFECTS_ALLOWED_ORIGINS"] = self.base

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2)
        self.pipeline._executor.shutdown(wait=True, cancel_futures=True)
        for k, value in self.old.items():
            if value is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = value
        self.temp.cleanup()

    def request(self, path, method="GET", data=None, headers=None):
        req = urllib.request.Request(
            self.base + path, data=data, method=method, headers=headers or {}
        )
        return urllib.request.urlopen(req, timeout=5)

    def test_studio_page_and_catalog_are_served(self):
        page = self.request("/").read().decode("utf-8")
        self.assertIn("THE STUDIOS", page)
        self.assertIn("SFX Studio", page)
        catalog = self.request("/api/catalog").read().decode("utf-8")
        self.assertIn("cinematic", catalog)

    def test_stream_reader_never_consumes_next_keepalive_request(self):
        import io

        reader = ContentLengthReader(io.BytesIO(b"assetNEXT_REQUEST"), 5)
        self.assertEqual(reader.read(3), b"ass")
        self.assertEqual(reader.read(10), b"et")
        self.assertEqual(reader.read(10), b"")
        self.assertEqual(reader.remaining, 0)

    def test_untrusted_browser_origin_is_rejected(self):
        req = urllib.request.Request(
            self.base + "/api/health", headers={"Origin": "https://evil.example"}
        )
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(req, timeout=5)
        self.assertEqual(caught.exception.code, 403)

    def test_file_access_requires_token_when_api_token_is_enabled(self):
        os.environ["SCULTA_EFFECTS_API_TOKEN"] = "test-secret"
        path = Path(self.temp.name) / "effects" / "private.bin"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"large-asset-data")
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.request("/files/effects/private.bin")
        self.assertEqual(caught.exception.code, 401)
        data = self.request("/files/effects/private.bin?token=test-secret").read()
        self.assertEqual(data, b"large-asset-data")
        self.assertEqual(
            self.request("/api/health", headers={"Authorization": "Bearer test-secret"}).status, 200
        )

    def _post_json(self, path, data):
        body = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            self.base + path, data=body, method="POST", headers={"Content-Type": "application/json"}
        )
        return urllib.request.urlopen(req, timeout=10)

    def test_project_lifecycle_create_add_layer_render(self):
        # Create project
        resp = self._post_json(
            "/api/projects",
            {
                "name": "Integration Test",
                "engine": "roblox",
                "qualityProfile": "preview",
                "durationSeconds": 4.0,
                "fps": 24,
            },
        )
        self.assertEqual(resp.status, 201)
        project = json.loads(resp.read().decode("utf-8"))
        project_id = project["id"]
        self.assertEqual(project["name"], "Integration Test")
        self.assertEqual(project["engine"], "roblox")

        # Add VFX layer
        resp = self._post_json(
            f"/api/projects/{project_id}/layers",
            {
                "kind": "vfx",
                "preset": "explosion",
                "name": "explosion-layer",
                "startSeconds": 0.0,
                "durationSeconds": 0.5,
                "params": {"frames": 8, "resolution": 64, "columns": 2, "fps": 12, "seed": 7},
            },
        )
        self.assertEqual(resp.status, 201)

        # Add SFX layer
        resp = self._post_json(
            f"/api/projects/{project_id}/layers",
            {
                "kind": "sfx",
                "preset": "impact",
                "name": "impact-layer",
                "startSeconds": 0.1,
                "durationSeconds": 0.32,
                "params": {"sample_rate": 22050, "seed": 7, "volume": 0.7, "pitch": 1.0},
            },
        )
        self.assertEqual(resp.status, 201)

        # Get project and verify layers
        resp = self.request(f"/api/projects/{project_id}")
        project = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(len(project["layers"]), 2)

        # Render project
        resp = self._post_json(f"/api/projects/{project_id}/render", {})
        self.assertEqual(resp.status, 202)
        job = json.loads(resp.read().decode("utf-8"))
        job_id = job["id"]

        # Poll for completion
        import time

        deadline = time.time() + 30
        while time.time() < deadline:
            resp = self.request(f"/api/jobs/{job_id}")
            job = json.loads(resp.read().decode("utf-8"))
            if job["status"] in {"completed", "failed"}:
                break
            time.sleep(0.05)

        self.assertEqual(job["status"], "completed", job.get("error"))

        # Get result
        resp = self.request(f"/api/projects/{project_id}/result")
        self.assertEqual(resp.status, 200)
        result = json.loads(resp.read().decode("utf-8"))
        self.assertEqual(len(result["vfx"]), 1)
        self.assertEqual(len(result["sfx"]), 1)
        self.assertTrue(result["mixdown"])
        self.assertGreater(result["assetBytes"], 0)


if __name__ == "__main__":
    unittest.main()

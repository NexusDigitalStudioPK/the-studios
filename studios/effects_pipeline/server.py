#!/usr/bin/env python3
"""Local HTTP/API host and built-in human Effects Studio browser UI."""
from __future__ import annotations

import argparse
import importlib.resources
import json
import os
import mimetypes
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

from studios.effects_pipeline.core import EffectsPipeline, get_pipeline

UI_DIR = Path(__file__).resolve().parent / "ui"


class EffectsHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


class ContentLengthReader:
    """A bounded view over an HTTP request body on a keep-alive connection."""
    def __init__(self, stream, length: int) -> None:
        self.stream = stream
        self.remaining = max(0, int(length))

    def read(self, size: int = -1) -> bytes:
        if self.remaining <= 0:
            return b""
        request = self.remaining if size is None or size < 0 else min(self.remaining, size)
        chunk = self.stream.read(request)
        if not chunk:
            raise ValueError("request body ended before Content-Length bytes were received")
        self.remaining -= len(chunk)
        return chunk


class Handler(BaseHTTPRequestHandler):
    server_version = "ScultaEffects/1.0"
    protocol_version = "HTTP/1.1"

    @property
    def pipeline(self) -> EffectsPipeline:
        return self.server.pipeline  # type: ignore[attr-defined]

    def log_message(self, format: str, *args: object) -> None:
        if os.environ.get("SCULTA_EFFECTS_ACCESS_LOG", "0") == "1":
            super().log_message(format, *args)

    def _authorized(self, query_string: str = "") -> bool:
        token = os.environ.get("SCULTA_EFFECTS_API_TOKEN", "")
        if not token:
            return True
        header = self.headers.get("Authorization", "")
        if secrets.compare_digest(header, "Bearer " + token):
            return True
        query = parse_qs(query_string)
        supplied = query.get("token", [""])[0]
        return bool(supplied) and secrets.compare_digest(supplied, token)

    def _allowed_origins(self) -> set[str]:
        configured = os.environ.get("SCULTA_EFFECTS_ALLOWED_ORIGINS", "")
        defaults = {"http://127.0.0.1:8765", "http://localhost:8765"}
        host = self.headers.get("Host", "")
        if host.startswith("127.0.0.1:") or host.startswith("localhost:") or host.startswith("[::1]:"):
            defaults.add("http://" + host)
        return defaults | {x.strip().rstrip("/") for x in configured.split(",") if x.strip()}

    def _origin_allowed(self) -> bool:
        origin = self.headers.get("Origin")
        return not origin or origin.rstrip("/") in self._allowed_origins()

    def _headers(self, status: int, content_type: str, length: int | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        origin = self.headers.get("Origin")
        if origin and origin.rstrip("/") in self._allowed_origins():
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Credentials", "true")
        self.send_header("Access-Control-Allow-Methods", "GET,POST,PUT,PATCH,DELETE,OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type,Authorization,X-File-Name")
        self.send_header("X-Sculta-Effects-Version", "1.0.0")
        if length is not None:
            self.send_header("Content-Length", str(length))
        self.end_headers()

    def _json(self, status: int, payload: dict) -> None:
        raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8", len(raw))
        self.wfile.write(raw)

    def _body_json(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0 or length > 8 * 1024 * 1024:
            raise ValueError("JSON request body must be 1 byte..8 MiB")
        value = json.loads(self.rfile.read(length).decode("utf-8"))
        if not isinstance(value, dict):
            raise ValueError("request body must be a JSON object")
        return value

    def _file(self, relative: str) -> None:
        path = self.pipeline.file_path(relative)
        size = path.stat().st_size
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self._headers(200, mime, size)
        with path.open("rb") as source:
            while True:
                chunk = source.read(1024 * 1024)
                if not chunk:
                    break
                self.wfile.write(chunk)

    def do_OPTIONS(self) -> None:
        if not self._origin_allowed():
            self._json(403, {"error": "browser origin is not in SCULTA_EFFECTS_ALLOWED_ORIGINS"}); return
        self._headers(204, "text/plain", 0)

    def do_GET(self) -> None:
        parsed = urlsplit(self.path)
        path = unquote(parsed.path)
        if not self._origin_allowed():
            self._json(403, {"error": "browser origin is not in SCULTA_EFFECTS_ALLOWED_ORIGINS"}); return
        if path == "/" or path == "/index.html":
            data = importlib.resources.files("studios.effects_pipeline").joinpath("ui/index.html").read_bytes()
            self._headers(200, "text/html; charset=utf-8", len(data)); self.wfile.write(data); return
        if path == "/app.js":
            data = importlib.resources.files("studios.effects_pipeline.ui").joinpath("app.js").read_bytes()
            self._headers(200, "application/javascript; charset=utf-8", len(data)); self.wfile.write(data); return
        if path.startswith("/files/"):
            if not self._authorized(parsed.query):
                self._json(401, {"error": "unauthorized file request"}); return
            try:
                self._file(path.removeprefix("/files/"))
            except (OSError, ValueError) as exc:
                self._json(404, {"error": str(exc)})
            return
        if not self._authorized():
            self._json(401, {"error": "unauthorized; provide Authorization: Bearer SCULTA_EFFECTS_API_TOKEN"}); return
        parts = [x for x in path.split("/") if x]
        try:
            if path == "/api/health":
                self._json(200, {"ok": True, "service": "sculta-effects", "version": "1.0.0",
                                 "storageRoot": str(self.pipeline.root), "maxProjectBytes": self.pipeline.catalog()["limits"]["maxProjectBytes"]})
            elif path == "/api/catalog":
                self._json(200, self.pipeline.catalog())
            elif path == "/api/projects":
                self._json(200, {"projects": self.pipeline.list_projects()})
            elif len(parts) == 3 and parts[:2] == ["api", "projects"]:
                self._json(200, self.pipeline.get_project(parts[2]))
            elif len(parts) == 4 and parts[:2] == ["api", "projects"] and parts[3] == "result":
                self._json(200, self.pipeline.get_result(parts[2]))
            elif len(parts) == 3 and parts[:1] == ["api"] and parts[1] == "jobs":
                self._json(200, self.pipeline.get_job(parts[2]))
            else:
                self._json(404, {"error": "route not found"})
        except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})

    def do_POST(self) -> None:
        parsed = urlsplit(self.path); path = unquote(parsed.path); parts = [x for x in path.split("/") if x]
        if not self._origin_allowed():
            self._json(403, {"error": "browser origin is not in SCULTA_EFFECTS_ALLOWED_ORIGINS"}); return
        if not self._authorized():
            self._json(401, {"error": "unauthorized"}); return
        try:
            if path == "/api/projects":
                body = self._body_json()
                result = self.pipeline.create_project(body.get("name", "New Effects Project"),
                    body.get("engine", "roblox"), body.get("qualityProfile", "game"),
                    body.get("durationSeconds", 5), body.get("fps"), body.get("template"))
                self._json(201, result); return
            if len(parts) == 4 and parts[:2] == ["api", "projects"]:
                project_id, action = parts[2], parts[3]
                if action == "layers":
                    body = self._body_json()
                    result = self.pipeline.add_layer(project_id, body.get("kind"), body.get("preset"),
                        body.get("name"), body.get("startSeconds", 0), body.get("durationSeconds"),
                        body.get("params"), body.get("recipe"))
                    self._json(201, result); return
                if action == "render":
                    self._json(202, self.pipeline.render_project(project_id)); return
                if action == "export":
                    self._json(200, self.pipeline.export_project(project_id)); return
                if action == "review":
                    body = self._body_json()
                    self._json(200, self.pipeline.record_review(project_id, body.get("visual"), body.get("audio"),
                        body.get("approved"), body.get("notes"), body.get("reviewer", "human"))); return
                if action == "assets":
                    query = parse_qs(parsed.query)
                    name = query.get("name", [self.headers.get("X-File-Name", "uploaded-asset")])[0]
                    kind = query.get("kind", ["source"])[0]
                    length = int(self.headers.get("Content-Length", "0"))
                    asset = self.pipeline.import_asset_stream(project_id, name, kind, ContentLengthReader(self.rfile, length), length)
                    self._json(201, asset); return
            self._json(404, {"error": "route not found"})
        except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})

    def do_PATCH(self) -> None:
        if not self._origin_allowed():
            self._json(403, {"error": "browser origin is not in SCULTA_EFFECTS_ALLOWED_ORIGINS"}); return
        if not self._authorized():
            self._json(401, {"error": "unauthorized"}); return
        parts = [x for x in unquote(urlsplit(self.path).path).split("/") if x]
        try:
            if len(parts) == 5 and parts[:2] == ["api", "projects"] and parts[3] == "layers":
                changes = self._body_json()
                self._json(200, self.pipeline.update_layer(parts[2], parts[4], changes)); return
            self._json(404, {"error": "route not found"})
        except (ValueError, KeyError, OSError, json.JSONDecodeError) as exc:
            self._json(400, {"error": str(exc)})

    def do_DELETE(self) -> None:
        if not self._origin_allowed():
            self._json(403, {"error": "browser origin is not in SCULTA_EFFECTS_ALLOWED_ORIGINS"}); return
        if not self._authorized():
            self._json(401, {"error": "unauthorized"}); return
        parts = [x for x in unquote(urlsplit(self.path).path).split("/") if x]
        try:
            if len(parts) == 5 and parts[:2] == ["api", "projects"] and parts[3] == "layers":
                self._json(200, self.pipeline.remove_layer(parts[2], parts[4])); return
            self._json(404, {"error": "route not found"})
        except (ValueError, KeyError, OSError) as exc:
            self._json(400, {"error": str(exc)})


def serve(host: str = "127.0.0.1", port: int = 8765, pipeline: EffectsPipeline | None = None) -> None:
    if host not in {"127.0.0.1", "localhost", "::1"} and not os.environ.get("SCULTA_EFFECTS_API_TOKEN"):
        raise SystemExit("Refusing non-loopback bind without SCULTA_EFFECTS_API_TOKEN")
    instance = EffectsHTTPServer((host, port), Handler)
    instance.pipeline = pipeline or get_pipeline()  # type: ignore[attr-defined]
    print(f"Sculta Effects Studio: http://{host}:{port}")
    print(f"Project workspace: {instance.pipeline.root}")
    if os.environ.get("SCULTA_EFFECTS_API_TOKEN"):
        print("HTTP API authentication is enabled.")
    try:
        instance.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Sculta Effects Studio...")
    finally:
        instance.server_close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run the human-facing Sculta VFX/SFX Effects Studio")
    parser.add_argument("--host", default=os.environ.get("SCULTA_EFFECTS_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=int(os.environ.get("SCULTA_EFFECTS_PORT", "8765")))
    args = parser.parse_args(argv)
    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Tiny dependency-free MCP stdio transport shared by Sculta asset studios.

Supports the 2026-07-28 discovery protocol and the legacy 2025-11-25
initialize handshake. Stdout is reserved for newline-delimited JSON-RPC.
"""

from __future__ import annotations

import copy
import json
import os
import secrets
import sys
from pathlib import Path
from typing import Any, Callable

SUPPORTED_VERSIONS = ("2026-07-28", "2025-11-25")
SERVER_VERSION = "0.2.0"
SERVER_META_KEY = "io.modelcontextprotocol/serverInfo"
PROTOCOL_META_KEY = "io.modelcontextprotocol/protocolVersion"


def output_root() -> Path:
    root = Path(os.environ.get("SCULTA_STUDIOS_OUTPUT", "sculta-output")).expanduser()
    root.mkdir(parents=True, exist_ok=True)
    return root.resolve()


def safe_path(value: str | Path, *, must_exist: bool = False) -> Path:
    """Resolve a model-supplied path only inside SCULTA_STUDIOS_OUTPUT."""
    if not isinstance(value, (str, Path)) or not str(value).strip():
        raise ValueError("path must be a non-empty string")
    root = output_root()
    candidate = Path(value).expanduser()
    if not candidate.is_absolute():
        candidate = root / candidate
    resolved = candidate.resolve(strict=must_exist)
    try:
        resolved.relative_to(root)
    except ValueError as exc:
        raise ValueError(
            "path must stay inside the configured Sculta studios output directory"
        ) from exc
    return resolved


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    temp.replace(path)


class ProjectStore:
    """Explicit, process-local project handles and recipe checkpoints."""

    def __init__(self) -> None:
        self._projects: dict[str, dict[str, Any]] = {}

    def create(self, recipe: dict[str, Any] | None = None) -> str:
        project_id = secrets.token_urlsafe(12)
        self._projects[project_id] = {"recipe": copy.deepcopy(recipe), "checkpoints": {}}
        return project_id

    def get(self, project_id: str) -> dict[str, Any]:
        if not project_id or project_id not in self._projects:
            raise ValueError(
                "unknown project_id; call eval first or tx(action='reset') to create a new project"
            )
        return self._projects[project_id]

    def set_recipe(self, project_id: str | None, recipe: dict[str, Any]) -> str:
        if project_id is None:
            project_id = self.create(recipe)
        else:
            self.get(project_id)["recipe"] = copy.deepcopy(recipe)
        return project_id

    def recipe(self, project_id: str | None) -> dict[str, Any]:
        if project_id is None:
            raise ValueError("project_id is required; pass the id returned by eval")
        recipe = self.get(project_id)["recipe"]
        if recipe is None:
            raise ValueError("project has no evaluated recipe; call eval first")
        return copy.deepcopy(recipe)

    def tx(
        self, action: str, project_id: str | None = None, checkpoint_id: str | None = None
    ) -> dict[str, Any]:
        if action == "reset" and project_id is None:
            new_id = self.create()
            return {"action": "reset", "project_id": new_id, "checkpoints": 0}
        if project_id is None:
            raise ValueError("project_id is required for this transaction action")
        project = self.get(project_id)
        snapshots = project["checkpoints"]
        if action == "checkpoint":
            if project["recipe"] is None:
                raise ValueError("evaluate a recipe before creating a checkpoint")
            handle = secrets.token_urlsafe(10)
            snapshots[handle] = copy.deepcopy(project["recipe"])
            return {
                "action": action,
                "project_id": project_id,
                "checkpoint_id": handle,
                "checkpoints": len(snapshots),
            }
        if action == "rollback":
            if not checkpoint_id or checkpoint_id not in snapshots:
                raise ValueError("checkpoint_id is missing or unknown")
            project["recipe"] = copy.deepcopy(snapshots[checkpoint_id])
            for key in list(snapshots):
                if key != checkpoint_id:
                    del snapshots[key]
            return {
                "action": action,
                "project_id": project_id,
                "checkpoint_id": checkpoint_id,
                "restored": True,
            }
        if action == "commit":
            if checkpoint_id:
                if checkpoint_id not in snapshots:
                    raise ValueError("checkpoint_id is unknown")
                del snapshots[checkpoint_id]
            else:
                snapshots.clear()
            return {
                "action": action,
                "project_id": project_id,
                "checkpoints": len(snapshots),
                "committed": True,
            }
        if action == "reset":
            self._projects[project_id] = {"recipe": None, "checkpoints": {}}
            return {"action": action, "project_id": project_id, "checkpoints": 0}
        raise ValueError("action must be checkpoint, rollback, commit or reset")


def _jsonrpc_error(request_id: Any, code: int, message: str, data: Any = None) -> dict[str, Any]:
    error: dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        error["data"] = data
    return {"jsonrpc": "2.0", "id": request_id, "error": error}


def run_stdio(
    server_name: str,
    tools: list[dict[str, Any]],
    handler: Callable[[str, dict[str, Any]], dict[str, Any]],
    instructions: str,
) -> None:
    """Serve MCP over stdio; each input line is one JSON-RPC message."""
    server_info = {"name": server_name, "version": SERVER_VERSION}

    def success(request_id: Any, result: dict[str, Any], modern: bool) -> dict[str, Any]:
        payload = dict(result)
        if modern:
            payload.setdefault("resultType", "complete")
            payload.setdefault("_meta", {SERVER_META_KEY: server_info})
        return {"jsonrpc": "2.0", "id": request_id, "result": payload}

    def emit(response: dict[str, Any]) -> None:
        sys.stdout.write(json.dumps(response, ensure_ascii=False, separators=(",", ":")) + "\n")
        sys.stdout.flush()

    for raw_line in sys.stdin:
        if len(raw_line) > 8_000_000:
            emit(_jsonrpc_error(None, -32600, "Request line exceeds 8 MB"))
            continue
        line = raw_line.strip()
        if not line:
            continue
        request_id: Any = None
        try:
            request = json.loads(line)
            if (
                not isinstance(request, dict)
                or request.get("jsonrpc") != "2.0"
                or "method" not in request
            ):
                emit(_jsonrpc_error(None, -32600, "Invalid JSON-RPC request"))
                continue
            request_id = request.get("id")
            method = request.get("method")
            params = request.get("params") or {}
            if not isinstance(params, dict):
                emit(_jsonrpc_error(request_id, -32602, "params must be an object"))
                continue
            meta = params.get("_meta") or {}
            version = meta.get(PROTOCOL_META_KEY) if isinstance(meta, dict) else None
            modern = version == "2026-07-28"

            if method in {"notifications/initialized", "notifications/cancelled"}:
                continue
            if method == "server/discover":
                response = success(
                    request_id,
                    {
                        "supportedVersions": ["2026-07-28"],
                        "capabilities": {"tools": {}, "resources": {}},
                        "instructions": instructions,
                        "ttlMs": 60000,
                        "cacheScope": "public",
                    },
                    True,
                )
            elif version is not None and version not in SUPPORTED_VERSIONS:
                response = _jsonrpc_error(
                    request_id,
                    -32600,
                    "Unsupported protocol version",
                    {"supported": list(SUPPORTED_VERSIONS)},
                )
            elif method == "initialize":
                # The legacy lifecycle is pinned to the last handshake-based version.
                response = success(
                    request_id,
                    {
                        "protocolVersion": "2025-11-25",
                        "capabilities": {"tools": {"listChanged": False}},
                        "serverInfo": server_info,
                        "instructions": instructions,
                    },
                    False,
                )
            elif method == "tools/list":
                body: dict[str, Any] = {"tools": tools}
                if modern:
                    body.update({"ttlMs": 60000, "cacheScope": "public"})
                response = success(request_id, body, modern)
            elif method == "tools/call":
                name, arguments = params.get("name"), params.get("arguments") or {}
                if not isinstance(name, str) or not isinstance(arguments, dict):
                    response = _jsonrpc_error(
                        request_id, -32602, "tools/call requires name and object arguments"
                    )
                else:
                    try:
                        value = handler(name, arguments)
                        response = success(
                            request_id,
                            {
                                "content": [
                                    {
                                        "type": "text",
                                        "text": json.dumps(
                                            value, ensure_ascii=False, separators=(",", ":")
                                        ),
                                    }
                                ],
                                "structuredContent": value,
                                "isError": False,
                            },
                            modern,
                        )
                    except (ValueError, TypeError, KeyError) as exc:
                        response = success(
                            request_id,
                            {
                                "content": [{"type": "text", "text": str(exc)}],
                                "isError": True,
                            },
                            modern,
                        )
                    except Exception as exc:
                        response = success(
                            request_id,
                            {
                                "content": [
                                    {"type": "text", "text": "internal error: " + str(exc)}
                                ],
                                "isError": True,
                            },
                            modern,
                        )
            elif method == "ping" and not modern:
                response = success(request_id, {}, False)
            else:
                response = _jsonrpc_error(request_id, -32601, "Method not found: " + str(method))
            if request_id is not None:
                emit(response)
        except json.JSONDecodeError:
            emit(_jsonrpc_error(None, -32700, "Parse error"))
        except Exception as exc:
            emit(_jsonrpc_error(request_id, -32603, "Internal error", str(exc)))

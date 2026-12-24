#!/usr/bin/env python3
"""Persistent project, asset, render-job and delivery service for Sculta Effects.

Large binaries stay on disk. Tools return manifests, checksums, sizes and URLs,
not base64-encoded hundreds-of-megabytes assets.
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
import mimetypes
import os
import re
import shutil
import subprocess
import threading
import uuid
import wave
import zipfile
from array import array
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path, PurePath
from typing import Any, BinaryIO

from studios.mcp_stdio import output_root
from studios.media_policy import (
    MIN_FINAL_MEDIA_BYTES,
    minimum_duration_seconds,
    validate_final_media,
)
from studios.sfx.sfx_studio import DEFAULTS as SFX_DEFAULTS
from studios.sfx.sfx_studio import PRESETS as SFX_PRESETS
from studios.sfx.sfx_studio import generate_sound
from studios.sfx.universal_sfx import export_recipe as export_sfx_recipe
from studios.template_catalog import load_template, template_ids
from studios.vfx.universal_vfx import export_recipe as export_vfx_recipe
from studios.vfx.vfx_studio import PRESETS as VFX_PRESETS
from studios.vfx.vfx_studio import generate_flipbook

SCHEMA = "sculta.effects-project/1"
ENGINES = {"generic", "roblox", "unity", "unreal", "godot", "web"}
PROFILES = {
    "preview": {"resolution": 128, "frames": 16, "fps": 24, "columns": 4, "sample_rate": 22050},
    "game": {"resolution": 256, "frames": 24, "fps": 24, "columns": 4, "sample_rate": 44100},
    "high": {"resolution": 512, "frames": 32, "fps": 30, "columns": 4, "sample_rate": 48000},
    "cinematic": {"resolution": 1024, "frames": 24, "fps": 30, "columns": 4, "sample_rate": 48000},
}
MAX_LAYERS = int(os.environ.get("SCULTA_EFFECTS_MAX_LAYERS", "128"))
MAX_PROJECT_BYTES = int(os.environ.get("SCULTA_EFFECTS_MAX_PROJECT_BYTES", str(4 * 1024**3)))
MAX_UPLOAD_BYTES = int(os.environ.get("SCULTA_EFFECTS_MAX_UPLOAD_BYTES", str(2 * 1024**3)))
MAX_TIMELINE_SECONDS = int(os.environ.get("SCULTA_EFFECTS_MAX_TIMELINE_SECONDS", "600"))
MAX_MIX_SECONDS = int(os.environ.get("SCULTA_EFFECTS_MAX_MIX_SECONDS", "600"))
FINAL_MEDIA_EXTENSIONS = {
    ".png",
    ".apng",
    ".tga",
    ".bmp",
    ".gif",
    ".jpg",
    ".jpeg",
    ".webp",
    ".tif",
    ".tiff",
    ".exr",
    ".mp4",
    ".mov",
    ".webm",
    ".avi",
    ".mkv",
    ".wav",
    ".wave",
    ".ogg",
    ".flac",
    ".mp3",
    ".aif",
    ".aiff",
    ".m4a",
    ".blend",
    ".fbx",
    ".obj",
    ".glb",
    ".gltf",
    ".abc",
    ".usd",
    ".usda",
    ".usdc",
    ".vdb",
    ".stl",
    ".step",
    ".stp",
    ".3mf",
    ".rbxm",
    ".rbxl",
    ".svg",
    ".sculta",
}
CHUNK = 1024 * 1024

ALLOWED_EXTENSIONS = {
    ".png",
    ".apng",
    ".tga",
    ".tif",
    ".tiff",
    ".exr",
    ".jpg",
    ".jpeg",
    ".webp",
    ".bmp",
    ".gif",
    ".mp4",
    ".mov",
    ".webm",
    ".avi",
    ".mkv",
    ".wav",
    ".wave",
    ".ogg",
    ".flac",
    ".mp3",
    ".aif",
    ".aiff",
    ".m4a",
    ".blend",
    ".fbx",
    ".obj",
    ".glb",
    ".gltf",
    ".abc",
    ".usd",
    ".usda",
    ".usdc",
    ".vdb",
    ".rbxm",
    ".rbxl",
    ".json",
    ".zip",
    ".7z",
    ".sculta",
}


def _utc() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _slug(value: str, field: str = "name") -> str:
    if not isinstance(value, str):
        raise ValueError(f"{field} must be a string")
    value = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-_").lower()
    if not value or len(value) > 80:
        raise ValueError(f"{field} must be 1..80 letters, numbers, '_' or '-'")
    return value


def _project_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9-]{36}", value):
        raise ValueError("project_id must be a UUID returned by create_project")
    return value


def _layer_id(value: str) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[a-f0-9-]{36}", value):
        raise ValueError("layer_id must be a UUID returned by add_layer")
    return value


def _json_copy(value: Any) -> Any:
    return json.loads(json.dumps(value, ensure_ascii=False))


def _atomic_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    temp.replace(path)


def _hash_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _receipt(path: Path, project_root: Path) -> dict[str, Any]:
    return {
        "path": path.relative_to(project_root).as_posix(),
        "bytes": path.stat().st_size,
        "sha256": _hash_file(path),
        "mimeType": mimetypes.guess_type(path.name)[0] or "application/octet-stream",
    }


class EffectsPipeline:
    """Single source of truth shared by the browser UI, Bloxbot and all MCP agents."""

    def __init__(self, root: str | Path | None = None, max_workers: int = 2) -> None:
        self.output_root = Path(root).expanduser().resolve() if root else output_root()
        self.root = (self.output_root / "effects").resolve()
        self.projects_root = self.root / "projects"
        self.jobs_root = self.root / "jobs"
        self.projects_root.mkdir(parents=True, exist_ok=True)
        self.jobs_root.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._jobs: dict[str, dict[str, Any]] = {}
        self._executor = ThreadPoolExecutor(
            max_workers=max(1, min(max_workers, 8)), thread_name_prefix="sculta-effects"
        )
        self.public_url = os.environ.get(
            "SCULTA_EFFECTS_PUBLIC_URL", "http://127.0.0.1:8765"
        ).rstrip("/")

    def _project_dir(self, project_id: str) -> Path:
        pid = _project_id(project_id)
        path = (self.projects_root / pid).resolve()
        if self.projects_root.resolve() not in path.parents:
            raise ValueError("project path escaped the effects workspace")
        return path

    def _read_project(self, project_id: str) -> dict[str, Any]:
        path = self._project_dir(project_id) / "project.json"
        if not path.is_file():
            raise ValueError(f"unknown project_id: {project_id}")
        data = json.loads(path.read_text(encoding="utf-8"))
        if data.get("schema") != SCHEMA or data.get("id") != project_id:
            raise ValueError("project manifest failed schema/id validation")
        return data

    def _save_project(self, project: dict[str, Any]) -> None:
        project["updatedAt"] = _utc()
        _atomic_json(self._project_dir(project["id"]) / "project.json", project)

    def _project_usage(self, project_id: str) -> int:
        root = self._project_dir(project_id)
        total = 0
        for item in root.rglob("*"):
            if item.is_file() and not item.is_symlink():
                total += item.stat().st_size
        return total

    def _assert_quota(self, project_id: str, extra_bytes: int = 0) -> None:
        used = self._project_usage(project_id)
        if used + extra_bytes > MAX_PROJECT_BYTES:
            raise ValueError(
                f"project storage budget exceeded: {used:,} + {extra_bytes:,} > {MAX_PROJECT_BYTES:,} bytes; raise SCULTA_EFFECTS_MAX_PROJECT_BYTES to increase it"
            )

    @staticmethod
    def _is_final_generated_media(path: Path) -> bool:
        """Identify deliverable media, excluding previews, manifests and imported masters."""
        name = path.name.lower()
        if name in {"preview.png", "preview_4view.png"} or name.endswith("_preview.png"):
            return False
        return path.suffix.lower() in FINAL_MEDIA_EXTENSIONS

    @staticmethod
    def _validate_final_media_size(
        path: Path, role: str = "generated media"
    ) -> dict[str, int | str]:
        return validate_final_media(path, role, minimum_bytes=MIN_FINAL_MEDIA_BYTES)

    def create_project(
        self,
        name: str,
        engine: str = "roblox",
        quality_profile: str = "game",
        duration: float = 5.0,
        fps: float | None = None,
        template: str | None = None,
    ) -> dict[str, Any]:
        name = str(name or "New Effects Project").strip()[:96]
        if not name:
            raise ValueError("project name cannot be empty")
        if engine not in ENGINES:
            raise ValueError(f"engine must be one of {sorted(ENGINES)}")
        if quality_profile not in PROFILES:
            raise ValueError(f"quality_profile must be one of {sorted(PROFILES)}")
        if (
            isinstance(duration, bool)
            or not isinstance(duration, (int, float))
            or not math.isfinite(duration)
            or not 0.1 <= duration <= MAX_TIMELINE_SECONDS
        ):
            raise ValueError(f"duration must be .1..{MAX_TIMELINE_SECONDS} seconds")
        profile = PROFILES[quality_profile]
        fps = profile["fps"] if fps is None else fps
        if (
            isinstance(fps, bool)
            or not isinstance(fps, (int, float))
            or not math.isfinite(fps)
            or not 1 <= fps <= 120
        ):
            raise ValueError("fps must be between 1 and 120")
        project_id = str(uuid.uuid4())
        project = {
            "schema": SCHEMA,
            "version": 1,
            "id": project_id,
            "name": name,
            "engine": engine,
            "qualityProfile": quality_profile,
            "timeline": {
                "durationSeconds": float(duration),
                "fps": float(fps),
                "timeUnit": "seconds",
            },
            "layers": [],
            "assets": [],
            "render": {"status": "not_rendered", "lastJobId": None, "lastManifest": None},
            "review": {
                "visual": "not_reviewed",
                "audio": "not_reviewed",
                "humanApproval": False,
                "notes": [],
            },
            "createdAt": _utc(),
            "updatedAt": _utc(),
        }
        project_dir = self._project_dir(project_id)
        for folder in (
            "source",
            "assets/vfx",
            "assets/sfx",
            "assets/imported",
            "previews",
            "exports",
            "reviews",
        ):
            (project_dir / folder).mkdir(parents=True, exist_ok=True)
        if template:
            brief = load_template(template)
            project["name"] = (
                brief.get("template", {}).get("id", template).replace("-", " ").title()
                + " — "
                + name
            )
            project["event"] = _json_copy(brief.get("event", {}))
            for raw in brief.get("vfx", [])[:MAX_LAYERS]:
                self.add_layer(
                    project_id,
                    "vfx",
                    raw.get("preset"),
                    raw.get("name"),
                    raw.get("onset_seconds", 0),
                    raw.get("duration", None),
                    {
                        "frames": raw.get("frames", profile["frames"]),
                        "resolution": raw.get("resolution", profile["resolution"]),
                        "columns": raw.get("columns", profile["columns"]),
                        "fps": raw.get("fps", profile["fps"]),
                        "seed": raw.get("seed", 7),
                        "tint": raw.get("tint", [255, 255, 255]),
                        "engine": engine,
                    },
                    project_override=project,
                )
            for raw in brief.get("sfx", [])[:MAX_LAYERS]:
                self.add_layer(
                    project_id,
                    "sfx",
                    raw.get("preset"),
                    raw.get("name"),
                    raw.get("onset_seconds", 0),
                    raw.get("duration"),
                    {
                        "sample_rate": raw.get("sample_rate", profile["sample_rate"]),
                        "seed": raw.get("seed", 7),
                        "volume": raw.get("volume", 0.75),
                        "pitch": raw.get("pitch", 1.0),
                        "engine": engine,
                    },
                    project_override=project,
                )
        self._save_project(project)
        return self.get_project(project_id)

    def list_projects(self) -> list[dict[str, Any]]:
        output = []
        for path in sorted(
            self.projects_root.glob("*/project.json"), key=lambda p: p.stat().st_mtime, reverse=True
        ):
            try:
                p = json.loads(path.read_text(encoding="utf-8"))
                output.append(
                    {
                        "id": p["id"],
                        "name": p["name"],
                        "engine": p["engine"],
                        "qualityProfile": p["qualityProfile"],
                        "layerCount": len(p.get("layers", [])),
                        "updatedAt": p.get("updatedAt"),
                        "storageBytes": self._project_usage(p["id"]),
                        "renderStatus": p.get("render", {}).get("status", "not_rendered"),
                    }
                )
            except (OSError, ValueError, KeyError, json.JSONDecodeError):
                continue
        return output

    def get_project(self, project_id: str) -> dict[str, Any]:
        project = self._read_project(project_id)
        project["storage"] = {
            "usedBytes": self._project_usage(project_id),
            "maxBytes": MAX_PROJECT_BYTES,
            "uploadMaxBytes": MAX_UPLOAD_BYTES,
        }
        project["assetBaseUrl"] = f"{self.public_url}/files/effects/projects/{project_id}"
        return project

    def add_layer(
        self,
        project_id: str,
        kind: str,
        preset: str | None = None,
        name: str | None = None,
        start: float = 0.0,
        duration: float | None = None,
        params: dict[str, Any] | None = None,
        recipe: dict[str, Any] | None = None,
        project_override: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        project = (
            project_override if project_override is not None else self._read_project(project_id)
        )
        if kind not in {"vfx", "sfx"}:
            raise ValueError("kind must be 'vfx' or 'sfx'; human-imported files use import_asset")
        if len(project["layers"]) >= MAX_LAYERS:
            raise ValueError(f"a project may contain at most {MAX_LAYERS} generated layers")
        if (
            isinstance(start, bool)
            or not isinstance(start, (int, float))
            or not math.isfinite(start)
            or start < 0
        ):
            raise ValueError("layer start must be a non-negative timeline second")
        profile = PROFILES[project["qualityProfile"]]
        raw_params = _json_copy(params or {})
        if kind == "vfx":
            if recipe is None and preset not in VFX_PRESETS:
                raise ValueError(f"unknown VFX preset; choose from {sorted(VFX_PRESETS)}")
            if recipe is not None and recipe.get("schema") != "sculta.vfx/1":
                raise ValueError("custom VFX recipe schema must be sculta.vfx/1")
            defaults = {
                "frames": profile["frames"],
                "resolution": profile["resolution"],
                "columns": profile["columns"],
                "fps": profile["fps"],
                "seed": 7,
                "tint": [255, 255, 255],
                "padding": 4,
                "engine": project["engine"],
            }
            defaults.update(raw_params)
            if defaults["resolution"] not in (
                64,
                96,
                128,
                192,
                256,
                384,
                512,
                768,
                1024,
                1536,
                2048,
            ):
                raise ValueError(
                    "VFX layer resolution must be 64..2048 pixels using a supported texture size"
                )
            if not 2 <= int(defaults["frames"]) <= 64:
                raise ValueError("VFX frames must be 2..64")
            if not 1 <= int(defaults["columns"]) <= int(defaults["frames"]):
                raise ValueError("VFX columns must be 1..frames")
            layer_duration = float(
                duration if duration is not None else defaults["frames"] / float(defaults["fps"])
            )
            source = (
                {"type": "recipe", "recipe": _json_copy(recipe)}
                if recipe is not None
                else {"type": "preset", "preset": preset}
            )
            layer_name = _slug(
                name or (recipe or {}).get("name") or preset or "vfx-layer", "layer name"
            )
            clean_params = defaults
        else:
            if recipe is None and preset not in SFX_PRESETS:
                raise ValueError(f"unknown SFX preset; choose from {sorted(SFX_PRESETS)}")
            if recipe is not None and recipe.get("schema") != "sculta.sfx/1":
                raise ValueError("custom SFX recipe schema must be sculta.sfx/1")
            defaults = {
                "sample_rate": profile["sample_rate"],
                "seed": 7,
                "volume": 0.85,
                "pitch": 1.0,
                "engine": project["engine"],
            }
            defaults.update(raw_params)
            layer_duration = float(
                duration
                if duration is not None
                else ((recipe or {}).get("duration") or SFX_DEFAULTS.get(preset, 1.0))
            )
            source = (
                {"type": "recipe", "recipe": _json_copy(recipe)}
                if recipe is not None
                else {"type": "preset", "preset": preset}
            )
            layer_name = _slug(
                name or (recipe or {}).get("name") or preset or "sfx-layer", "layer name"
            )
            clean_params = defaults
        if not math.isfinite(layer_duration) or not 0.05 <= layer_duration <= MAX_TIMELINE_SECONDS:
            raise ValueError(f"layer duration must be .05..{MAX_TIMELINE_SECONDS} seconds")
        if kind == "sfx":
            minimum_sfx_seconds = minimum_duration_seconds(int(clean_params["sample_rate"]))
            if layer_duration < minimum_sfx_seconds:
                raise ValueError(
                    f"SFX layer '{layer_name}' is too short for the 50 MB final-media rule at "
                    f"{clean_params['sample_rate']} Hz mono 16-bit PCM; it needs at least "
                    f"{minimum_sfx_seconds:.2f} seconds of genuine audio. Do not pad with silence or repeats."
                )
            renderer_limit = 20.0 if source["type"] == "preset" else 10.0
            if MIN_FINAL_MEDIA_BYTES >= 50_000_000 and layer_duration > renderer_limit:
                raise ValueError(
                    f"The current {'preset' if source['type'] == 'preset' else 'universal recipe'} SFX renderer "
                    f"is capped at {renderer_limit:g} seconds, but a 50 MB WAV needs at least "
                    f"{minimum_sfx_seconds:.2f} seconds at this sample rate. This renderer cannot yet "
                    "produce a compliant final audio file; use no undersized output and do not pad it."
                )
        if start + layer_duration > MAX_TIMELINE_SECONDS:
            raise ValueError("layer end exceeds the project timeline safety limit")
        layer = {
            "id": str(uuid.uuid4()),
            "kind": kind,
            "name": layer_name,
            "enabled": True,
            "startSeconds": float(start),
            "durationSeconds": layer_duration,
            "source": source,
            "params": clean_params,
            "render": {"status": "not_rendered", "assets": []},
        }
        project["layers"].append(layer)
        project["timeline"]["durationSeconds"] = max(
            float(project["timeline"]["durationSeconds"]), start + layer_duration
        )
        if project_override is None:
            self._save_project(project)
        return _json_copy(layer)

    def update_layer(
        self, project_id: str, layer_id: str, changes: dict[str, Any]
    ) -> dict[str, Any]:
        project = self._read_project(project_id)
        lid = _layer_id(layer_id)
        layer = next((x for x in project["layers"] if x["id"] == lid), None)
        if layer is None:
            raise ValueError("layer_id not found in project")
        allowed = {"name", "enabled", "startSeconds", "durationSeconds", "params", "source"}
        unknown = set(changes) - allowed
        if unknown:
            raise ValueError(f"unsupported layer fields: {sorted(unknown)}")
        updated = _json_copy(layer)
        updated.update(_json_copy(changes))
        if "name" in changes:
            updated["name"] = _slug(updated["name"], "layer name")
        for key in ("startSeconds", "durationSeconds"):
            if key in changes and (
                isinstance(updated[key], bool)
                or not isinstance(updated[key], (int, float))
                or not math.isfinite(updated[key])
                or updated[key] < (0 if key == "startSeconds" else 0.05)
            ):
                raise ValueError(f"{key} is outside the valid range")
        if updated["startSeconds"] + updated["durationSeconds"] > MAX_TIMELINE_SECONDS:
            raise ValueError("layer end exceeds project timeline safety limit")
        if "params" in changes and not isinstance(updated["params"], dict):
            raise ValueError("params must be an object")
        if "source" in changes:
            source = updated["source"]
            if not isinstance(source, dict) or source.get("type") not in {
                "preset",
                "recipe",
                "imported",
            }:
                raise ValueError("source.type must be preset, recipe or imported")
            if source["type"] == "preset":
                allowed_ids = VFX_PRESETS if updated["kind"] == "vfx" else SFX_PRESETS
                if source.get("preset") not in allowed_ids:
                    raise ValueError("source references an unknown preset")
        updated["render"] = {
            "status": "stale",
            "assets": [],
            "reason": "layer was edited after render",
        }
        project["layers"] = [updated if x["id"] == lid else x for x in project["layers"]]
        project["timeline"]["durationSeconds"] = max(
            float(project["timeline"]["durationSeconds"]),
            updated["startSeconds"] + updated["durationSeconds"],
        )
        project["render"]["status"] = "stale"
        self._save_project(project)
        return updated

    def remove_layer(self, project_id: str, layer_id: str) -> dict[str, Any]:
        project = self._read_project(project_id)
        lid = _layer_id(layer_id)
        before = len(project["layers"])
        project["layers"] = [x for x in project["layers"] if x["id"] != lid]
        if len(project["layers"]) == before:
            raise ValueError("layer_id not found in project")
        project["render"]["status"] = "stale"
        self._save_project(project)
        return {"removed": lid, "layerCount": len(project["layers"])}

    def _new_import_path(self, project_id: str, name: str, kind: str) -> tuple[Path, str]:
        if kind not in {"visual", "audio", "source", "reference"}:
            raise ValueError("import kind must be visual, audio, source or reference")
        clean_name = PurePath(name.replace("\\", "/")).name
        if not clean_name or clean_name in {".", ".."} or len(clean_name) > 200:
            raise ValueError("asset filename is invalid")
        suffix = Path(clean_name).suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            raise ValueError(
                f"unsupported asset extension {suffix!r}; supported: {sorted(ALLOWED_EXTENSIONS)}"
            )
        asset_id = str(uuid.uuid4())
        target = (
            self._project_dir(project_id) / "assets" / "imported" / kind / asset_id / clean_name
        )
        target.parent.mkdir(parents=True, exist_ok=True)
        return target, asset_id

    def import_asset_stream(
        self,
        project_id: str,
        name: str,
        kind: str,
        source: BinaryIO,
        content_length: int | None = None,
    ) -> dict[str, Any]:
        project = self._read_project(project_id)
        if content_length is not None and (content_length < 1 or content_length > MAX_UPLOAD_BYTES):
            raise ValueError(f"upload size must be 1..{MAX_UPLOAD_BYTES:,} bytes")
        target, asset_id = self._new_import_path(project_id, name, kind)
        temp = target.with_suffix(target.suffix + ".part")
        digest, total = hashlib.sha256(), 0
        usage_before = self._project_usage(project_id)
        try:
            with temp.open("wb") as handle:
                while True:
                    chunk = source.read(CHUNK)
                    if not chunk:
                        break
                    total += len(chunk)
                    if total > MAX_UPLOAD_BYTES:
                        raise ValueError(f"upload exceeds {MAX_UPLOAD_BYTES:,} bytes")
                    if usage_before + total > MAX_PROJECT_BYTES:
                        raise ValueError(
                            f"project storage budget exceeded: {usage_before + total:,} > {MAX_PROJECT_BYTES:,} bytes"
                        )
                    handle.write(chunk)
                    digest.update(chunk)
            if content_length is not None and total != content_length:
                raise ValueError("uploaded byte count does not match Content-Length")
            if total == 0:
                raise ValueError("uploaded file is empty")
            temp.replace(target)
        except Exception:
            temp.unlink(missing_ok=True)
            raise
        asset = {
            "id": asset_id,
            "kind": kind,
            "name": target.name,
            "path": target.relative_to(self._project_dir(project_id)).as_posix(),
            "bytes": total,
            "sha256": digest.hexdigest(),
            "mimeType": mimetypes.guess_type(target.name)[0] or "application/octet-stream",
            "source": "human_import",
            "createdAt": _utc(),
            "url": f"{self.public_url}/files/effects/projects/{project_id}/{target.relative_to(self._project_dir(project_id)).as_posix()}",
        }
        project["assets"].append(asset)
        # Visual/audio imports are timeline-native layers. This is the human-authored
        # counterpart of generated preset/recipe layers; both share the same result schema.
        if kind in {"visual", "audio"}:
            if len(project["layers"]) >= MAX_LAYERS:
                target.unlink(missing_ok=True)
                project["assets"] = [a for a in project["assets"] if a["id"] != asset_id]
                raise ValueError(f"project may contain at most {MAX_LAYERS} timeline layers")
            layer_kind = "vfx" if kind == "visual" else "sfx"
            imported_duration = float(project["timeline"]["durationSeconds"])
            if layer_kind == "sfx" and target.suffix.lower() in {".wav", ".wave"}:
                try:
                    with wave.open(str(target), "rb") as wav:
                        imported_duration = max(
                            0.05,
                            min(
                                MAX_TIMELINE_SECONDS, wav.getnframes() / max(1, wav.getframerate())
                            ),
                        )
                except (OSError, EOFError, wave.Error):
                    pass
            imported_duration = min(imported_duration, MAX_TIMELINE_SECONDS)
            project["layers"].append(
                {
                    "id": str(uuid.uuid4()),
                    "kind": layer_kind,
                    "name": _slug(Path(target.name).stem, "layer name"),
                    "enabled": True,
                    "startSeconds": 0.0,
                    "durationSeconds": imported_duration,
                    "source": {
                        "type": "imported",
                        "assetId": asset_id,
                        "path": asset["path"],
                        "mimeType": asset["mimeType"],
                    },
                    "params": {"volume": 1.0, "engine": project["engine"], "imported": True},
                    "render": {"status": "not_rendered", "assets": []},
                }
            )
        self._save_project(project)
        return asset

    def import_asset_path(
        self, project_id: str, source_path: str, kind: str = "source", name: str | None = None
    ) -> dict[str, Any]:
        src = Path(source_path).expanduser().resolve(strict=True)
        allowed_roots = [self.output_root.resolve(), Path.cwd().resolve()]
        extra = os.environ.get("SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS", "")
        allowed_roots.extend(
            Path(p).expanduser().resolve() for p in extra.split(os.pathsep) if p.strip()
        )
        if not src.is_file() or not any(
            src == root or root in src.parents for root in allowed_roots
        ):
            raise ValueError(
                "source_path must be a file inside SCULTA_STUDIOS_OUTPUT, the working directory, or SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS"
            )
        with src.open("rb") as handle:
            return self.import_asset_stream(
                project_id, name or src.name, kind, handle, src.stat().st_size
            )

    def _render_one_layer(self, project: dict[str, Any], layer: dict[str, Any]) -> dict[str, Any]:
        project_id = project["id"]
        project_dir = self._project_dir(project_id)
        layer_dir = project_dir / "assets" / layer["kind"] / layer["id"]
        layer_dir.mkdir(parents=True, exist_ok=True)
        source = layer["source"]
        params = layer["params"]
        outputs: list[Path] = []
        quality: dict[str, Any] = {
            "status": "review_required",
            "warnings": [],
            "humanReviewRequired": True,
        }
        if source["type"] == "imported":
            imported = next(
                (a for a in project.get("assets", []) if a["id"] == source.get("assetId")), None
            )
            if imported is None:
                raise ValueError(
                    f"imported asset {source.get('assetId')} is missing from the project asset library"
                )
            imported_path = project_dir / imported["path"]
            outputs = [imported_path]
            quality = {
                "status": "review_required",
                "warnings": ["human-authored source asset requires visual/audio review"],
                "humanReviewRequired": True,
                "source": "human_import",
            }
            if layer["kind"] == "vfx" and imported_path.suffix.lower() != ".png":
                ffmpeg = shutil.which("ffmpeg")
                if ffmpeg:
                    preview = layer_dir / "import-preview.png"
                    convert = subprocess.run(
                        [
                            ffmpeg,
                            "-y",
                            "-hide_banner",
                            "-loglevel",
                            "error",
                            "-i",
                            str(imported_path),
                            "-frames:v",
                            "1",
                            "-vf",
                            "scale=2048:2048:force_original_aspect_ratio=decrease:flags=lanczos",
                            str(preview),
                        ],
                        capture_output=True,
                        text=True,
                        timeout=180,
                    )
                    if convert.returncode == 0 and preview.is_file() and preview.stat().st_size:
                        outputs.append(preview)
                        quality["preview"] = (
                            "first-frame PNG generated; original source remains unchanged"
                        )
                    else:
                        quality["warnings"].append(
                            "no browser preview was generated; open the original source in its authoring application"
                        )
        elif source["type"] == "recipe":
            if layer["kind"] == "vfx":
                relative = layer_dir.relative_to(self.output_root).as_posix()
                result = export_vfx_recipe(
                    source["recipe"], relative, ["png", "json", "preview"], project["engine"]
                )
                outputs = [
                    self.output_root / value
                    for key, value in result["paths"].items()
                    if isinstance(value, str)
                ]
                quality = (
                    result["stats"].get("quality", {"status": "review_required"})
                    if "stats" in result
                    else {"status": "review_required", "warnings": []}
                )
                recipe_file = layer_dir / "recipe.json"
                _atomic_json(recipe_file, source["recipe"])
                outputs.append(recipe_file)
            else:
                relative = layer_dir.relative_to(self.output_root).as_posix()
                result = export_sfx_recipe(source["recipe"], relative, ["wav", "json", "stems"])
                paths = result["paths"]
                for value in paths.values():
                    if isinstance(value, str):
                        outputs.append(self.output_root / value)
                    elif isinstance(value, dict):
                        outputs.extend(
                            self.output_root / stem["path"]
                            for stem in value.values()
                            if isinstance(stem, dict) and stem.get("path")
                        )
                recipe_file = layer_dir / "recipe.json"
                _atomic_json(recipe_file, source["recipe"])
                outputs.append(recipe_file)
                quality = result["metadata"].get("quality", {"status": "review_required"})
        elif layer["kind"] == "vfx":
            result = generate_flipbook(
                source["preset"],
                layer_dir,
                frames=int(params["frames"]),
                resolution=int(params["resolution"]),
                columns=int(params["columns"]),
                seed=int(params["seed"]),
                fps=float(params["fps"]),
                engine=project["engine"],
                tint=tuple(params.get("tint", [255, 255, 255])),
                padding=int(params.get("padding", 4)),
            )
            outputs = []
            _seen_paths = set()
            for key in ("png", "manifest", "quality", "preview"):
                path = Path(result[key])
                if path not in _seen_paths:
                    _seen_paths.add(path)
                    outputs.append(path)
            quality = json.loads(Path(result["quality"]).read_text(encoding="utf-8"))["summary"]
            effect_manifest = json.loads(Path(result["manifest"]).read_text(encoding="utf-8"))
            quality.update(
                {
                    "loop": effect_manifest["flipbook"]["loop"],
                    "frames": effect_manifest["flipbook"]["frames"],
                    "fps": effect_manifest["flipbook"]["fps"],
                    "columns": effect_manifest["flipbook"]["columns"],
                    "resolution": effect_manifest["flipbook"]["contentWidth"],
                    "padding": effect_manifest["flipbook"]["paddingPixels"],
                }
            )
        else:
            result = generate_sound(
                source["preset"],
                layer_dir,
                duration=float(layer["durationSeconds"]),
                sample_rate=int(params["sample_rate"]),
                seed=int(params["seed"]),
                volume=float(params["volume"]),
                pitch=float(params["pitch"]),
                engine=project["engine"],
            )
            outputs = []
            _seen_paths = set()
            for key in ("wav", "metadata"):
                path = Path(result[key])
                if path not in _seen_paths:
                    _seen_paths.add(path)
                    outputs.append(path)
            for path in result.get("layers", []):
                path = Path(path)
                if path not in _seen_paths:
                    _seen_paths.add(path)
                    outputs.append(path)
            quality = json.loads(Path(result["metadata"]).read_text(encoding="utf-8"))["quality"]
        receipts = [_receipt(p, project_dir) for p in outputs if p.is_file()]
        if not receipts:
            raise RuntimeError(f"renderer returned no output files for layer {layer['name']}")
        size_checks = []
        if source["type"] != "imported":
            for output in outputs:
                if output.is_file() and self._is_final_generated_media(output):
                    size_checks.append(
                        {
                            "path": output.relative_to(project_dir).as_posix(),
                            **self._validate_final_media_size(
                                output, f"{layer['kind']} layer '{layer['name']}'"
                            ),
                        }
                    )
        mix_gain = (
            float(layer.get("render", {}).get("mixGain", 1.0))
            if source["type"] == "imported"
            else 1.0
        )
        return {
            "layerId": layer["id"],
            "kind": layer["kind"],
            "name": layer["name"],
            "startSeconds": layer["startSeconds"],
            "durationSeconds": layer["durationSeconds"],
            "source": source,
            "quality": quality,
            "mixGain": mix_gain,
            "assets": receipts,
            "mediaSizeChecks": size_checks,
            "renderedAt": _utc(),
        }

    def _build_mixdown(
        self, project: dict[str, Any], rendered_layers: list[dict[str, Any]]
    ) -> dict[str, Any] | None:
        project_dir = self._project_dir(project["id"])
        audio_entries = []
        for layer_result in rendered_layers:
            if layer_result["kind"] != "sfx":
                continue
            master = next(
                (
                    a
                    for a in layer_result["assets"]
                    if a["mimeType"].startswith("audio/")
                    or Path(a["path"]).suffix.lower()
                    in {".wav", ".wave", ".ogg", ".flac", ".mp3", ".aif", ".aiff", ".m4a"}
                ),
                None,
            )
            if master:
                layer = next(x for x in project["layers"] if x["id"] == layer_result["layerId"])
                audio_entries.append((layer, project_dir / master["path"]))
        if not audio_entries:
            return None
        duration = min(
            MAX_MIX_SECONDS,
            max(
                project["timeline"]["durationSeconds"],
                max(layer["startSeconds"] + layer["durationSeconds"] for layer, _ in audio_entries),
            ),
        )
        sample_rate = max(
            [int(layer["params"].get("sample_rate", 48000)) for layer, _ in audio_entries] + [48000]
        )
        sample_rate = min(48000, max(8000, sample_rate))
        total_frames = int(duration * sample_rate)
        mix = array("i", [0]) * total_frames
        included = 0
        for layer, path in audio_entries:
            if included >= 64:
                break
            try:
                playable_path = path
                if path.suffix.lower() not in {".wav", ".wave"}:
                    ffmpeg = shutil.which("ffmpeg")
                    if not ffmpeg:
                        continue
                    converted = (
                        project_dir / "assets" / "sfx" / ("mix-source-" + layer["id"] + ".wav")
                    )
                    probe = subprocess.run(
                        [
                            ffmpeg,
                            "-y",
                            "-hide_banner",
                            "-loglevel",
                            "error",
                            "-i",
                            str(path),
                            "-ac",
                            "1",
                            "-ar",
                            str(sample_rate),
                            "-sample_fmt",
                            "s16",
                            str(converted),
                        ],
                        capture_output=True,
                        text=True,
                        timeout=180,
                    )
                    if probe.returncode != 0:
                        continue
                    playable_path = converted
                with wave.open(str(playable_path), "rb") as wav:
                    channels, width, rate = (
                        wav.getnchannels(),
                        wav.getsampwidth(),
                        wav.getframerate(),
                    )
                    if width != 2:
                        continue
                    source_frames = wav.getnframes()
                    raw = wav.readframes(source_frames)
                values = array("h")
                values.frombytes(raw[: len(raw) - len(raw) % 2])
                if channels > 1:
                    mono = array("h")
                    for i in range(0, len(values) - channels + 1, channels):
                        mono.append(int(sum(values[i : i + channels]) / channels))
                    values = mono
                start_frame = int(layer["startSeconds"] * sample_rate)
                gain = float(layer.get("render", {}).get("mixGain", 1.0))
                if rate == sample_rate:
                    count = min(len(values), total_frames - start_frame)
                    for i in range(max(0, count)):
                        mix[start_frame + i] += int(values[i] * gain)
                else:
                    out_count = min(
                        int(len(values) * sample_rate / rate), total_frames - start_frame
                    )
                    for i in range(max(0, out_count)):
                        source_pos = i * rate / sample_rate
                        lo = int(source_pos)
                        hi = min(lo + 1, len(values) - 1)
                        frac = source_pos - lo
                        sample = values[lo] * (1 - frac) + values[hi] * frac
                        mix[start_frame + i] += int(sample * gain)
                included += 1
            except (OSError, EOFError, wave.Error, ValueError):
                continue
        pcm = array("h", (max(-32768, min(32767, value)) for value in mix))
        if pcm.itemsize != 2:
            raise RuntimeError("platform does not support 16-bit signed short arrays")
        out = project_dir / "assets" / "sfx" / "event_mix.wav"
        out.parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(out), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(pcm.tobytes())
        size_check = self._validate_final_media_size(out, "event mixdown")
        return {
            **_receipt(out, project_dir),
            "channels": 1,
            "sampleRate": sample_rate,
            "durationSeconds": duration,
            "layersMixed": included,
            "mediaSizeCheck": size_check,
        }

    def _run_render(self, job_id: str, project_id: str) -> None:
        job_path = self.jobs_root / f"{job_id}.json"

        def patch(**updates: Any) -> None:
            with self._lock:
                current = self._jobs.get(job_id) or json.loads(job_path.read_text(encoding="utf-8"))
                current.update(updates)
                current["updatedAt"] = _utc()
                self._jobs[job_id] = current
                _atomic_json(job_path, current)

        try:
            project = self._read_project(project_id)
            enabled_layers = [x for x in project["layers"] if x.get("enabled", True)]
            if not enabled_layers:
                raise ValueError("project has no enabled generated VFX/SFX layers")
            patch(
                status="running",
                startedAt=_utc(),
                total=len(enabled_layers),
                completed=0,
                progress=0.0,
                currentLayer=None,
                errors=[],
            )
            rendered = []
            for index, layer in enumerate(enabled_layers):
                patch(
                    currentLayer={"id": layer["id"], "name": layer["name"], "kind": layer["kind"]},
                    progress=round(index / len(enabled_layers), 4),
                )
                result = self._render_one_layer(project, layer)
                rendered.append(result)
                layer["render"] = {
                    "status": "rendered",
                    "assets": result["assets"],
                    "quality": result["quality"],
                    "mixGain": result.get("mixGain", 1.0),
                    "renderedAt": result["renderedAt"],
                }
                patch(
                    completed=index + 1,
                    progress=round((index + 1) / len(enabled_layers), 4),
                    layerResults=rendered,
                )
            mixdown = self._build_mixdown(project, rendered)
            project_dir = self._project_dir(project_id)
            manifest = {
                "schema": "sculta.effects-result/1",
                "projectId": project_id,
                "projectName": project["name"],
                "engine": project["engine"],
                "qualityProfile": project["qualityProfile"],
                "timeline": project["timeline"],
                "renderedAt": _utc(),
                "status": "rendered",
                "vfx": [x for x in rendered if x["kind"] == "vfx"],
                "sfx": [x for x in rendered if x["kind"] == "sfx"],
                "mixdown": mixdown,
                "assetCount": sum(len(x["assets"]) for x in rendered) + (1 if mixdown else 0),
                "assetBytes": sum(a["bytes"] for x in rendered for a in x["assets"])
                + (mixdown["bytes"] if mixdown else 0),
                "review": {
                    "visual": "review_required",
                    "audio": "review_required",
                    "humanApproval": False,
                    "automatedQAIsNotArtisticApproval": True,
                },
            }
            _atomic_json(project_dir / "result.json", manifest)
            project["render"] = {
                "status": "rendered",
                "lastJobId": job_id,
                "lastManifest": "result.json",
                "renderedAt": manifest["renderedAt"],
            }
            self._save_project(project)
            patch(
                status="completed",
                completed=len(enabled_layers),
                progress=1.0,
                currentLayer=None,
                finishedAt=_utc(),
                result=self._result_summary(project_id, manifest),
                error=None,
            )
        except Exception as exc:
            patch(
                status="failed",
                finishedAt=_utc(),
                currentLayer=None,
                error=f"{type(exc).__name__}: {exc}",
            )
            try:
                project = self._read_project(project_id)
                project["render"]["status"] = "failed"
                project["render"]["lastJobId"] = job_id
                self._save_project(project)
            except Exception:
                pass

    def render_project(self, project_id: str) -> dict[str, Any]:
        project = self._read_project(project_id)
        job_id = str(uuid.uuid4())
        job = {
            "id": job_id,
            "projectId": project_id,
            "status": "queued",
            "progress": 0.0,
            "completed": 0,
            "total": 0,
            "createdAt": _utc(),
            "updatedAt": _utc(),
        }
        with self._lock:
            self._jobs[job_id] = job
            _atomic_json(self.jobs_root / f"{job_id}.json", job)
        project["render"]["status"] = "queued"
        project["render"]["lastJobId"] = job_id
        self._save_project(project)
        self._executor.submit(self._run_render, job_id, project_id)
        return job

    def get_job(self, job_id: str) -> dict[str, Any]:
        if not isinstance(job_id, str) or not re.fullmatch(r"[a-f0-9-]{36}", job_id):
            raise ValueError("job_id must be a UUID returned by render_project")
        with self._lock:
            if job_id in self._jobs:
                return _json_copy(self._jobs[job_id])
        path = self.jobs_root / f"{job_id}.json"
        if not path.is_file():
            raise ValueError("unknown render job")
        return json.loads(path.read_text(encoding="utf-8"))

    def _result_summary(self, project_id: str, manifest: dict[str, Any]) -> dict[str, Any]:
        return {
            "projectId": project_id,
            "status": manifest["status"],
            "assetCount": manifest["assetCount"],
            "assetBytes": manifest["assetBytes"],
            "vfxLayers": len(manifest["vfx"]),
            "sfxLayers": len(manifest["sfx"]),
            "mixdown": manifest["mixdown"],
            "review": manifest["review"],
            "resultUrl": f"{self.public_url}/files/effects/projects/{project_id}/result.json",
        }

    def get_result(self, project_id: str) -> dict[str, Any]:
        project_dir = self._project_dir(project_id)
        path = project_dir / "result.json"
        if not path.is_file():
            project = self._read_project(project_id)
            raise ValueError(
                f"project has no completed result; render status is {project['render']['status']}"
            )
        manifest = json.loads(path.read_text(encoding="utf-8"))
        base = f"{self.public_url}/files/effects/projects/{project_id}"
        for group in ("vfx", "sfx"):
            for layer in manifest[group]:
                for asset in layer["assets"]:
                    asset["url"] = f"{base}/{asset['path']}"
        if manifest.get("mixdown"):
            manifest["mixdown"]["url"] = f"{base}/{manifest['mixdown']['path']}"
        manifest["resultUrl"] = f"{base}/result.json"
        manifest["delivery"] = (
            "Assets remain in the project workspace. Fetch URLs or export the project ZIP; do not ask the model to repeat large binary payloads."
        )
        return manifest

    def inspect_result(self, project_id: str) -> dict[str, Any]:
        """Run deterministic media inspection on the latest render without granting artistic approval.

        Inspection is deliberately read-only with respect to generated assets. The report is
        bound to the exact SHA-256 receipts in result.json so edits/re-renders cannot silently
        inherit an earlier review.
        """
        project_dir = self._project_dir(project_id)
        manifest_path = project_dir / "result.json"
        if not manifest_path.is_file():
            raise ValueError("project has no completed result to inspect; render it first")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        if (
            manifest.get("schema") != "sculta.effects-result/1"
            or manifest.get("projectId") != project_id
        ):
            raise ValueError("result manifest failed schema/project validation")

        from studios.review import review_studio

        mcp_images: list[dict[str, str]] = []
        review_id = uuid.uuid4().hex[:12]
        report: dict[str, Any] = {
            "schema": "sculta.effects-review/1",
            "projectId": project_id,
            "renderedAt": manifest.get("renderedAt"),
            "inspectedAt": _utc(),
            "automatedOnly": True,
            "humanApproval": False,
            "humanVisualReviewRequired": True,
            "humanAudioAuditionRequired": True,
            "visual": [],
            "audio": [],
            "warnings": [],
        }
        for group in ("vfx", "sfx"):
            for layer in manifest.get(group, []):
                for asset in layer.get("assets", []):
                    rel = Path(asset.get("path", ""))
                    source = (project_dir / rel).resolve()
                    try:
                        source.relative_to(project_dir.resolve())
                    except ValueError as exc:
                        raise ValueError("result asset path escaped its project directory") from exc
                    if not source.is_file():
                        report["warnings"].append(f"Missing rendered asset: {asset.get('path')}")
                        continue
                    actual = _receipt(source, project_dir)
                    if actual["sha256"] != asset.get("sha256"):
                        report["warnings"].append(
                            f"Asset changed since render receipt: {asset.get('path')}"
                        )
                        continue
                    suffix = source.suffix.lower()
                    try:
                        # Review Studio intentionally confines paths to the Sculta workspace.
                        # Skip, rather than weakening that boundary, if a custom output root
                        # lives outside the current workspace.
                        source.relative_to(Path.cwd().resolve())
                        if group == "vfx" and suffix == ".png":
                            metrics = dict(review_studio.inspect_texture(str(source)))
                            preview = metrics.pop("preview", None)
                            snapshot_path = None
                            if preview and preview.get("mimeType") == "image/png":
                                preview_bytes = base64.b64decode(
                                    preview.get("data", ""), validate=True
                                )
                                if preview_bytes and len(preview_bytes) <= 700_000:
                                    snapshot_path = f"reviews/{review_id}-visual-{len(report['visual']) + 1}.png"
                                    (project_dir / snapshot_path).write_bytes(preview_bytes)
                                    if len(mcp_images) < 8:
                                        mcp_images.append(
                                            {
                                                "type": "image",
                                                "data": preview["data"],
                                                "mimeType": preview["mimeType"],
                                            }
                                        )
                            report["visual"].append(
                                {
                                    "layerId": layer.get("layerId"),
                                    "asset": actual,
                                    "metrics": metrics,
                                    "previewSnapshotPath": snapshot_path,
                                    "previewSnapshotUrl": (
                                        f"{self.public_url}/files/effects/projects/{project_id}/{snapshot_path}"
                                        if snapshot_path
                                        else None
                                    ),
                                    "previewUrl": f"{self.public_url}/files/effects/projects/{project_id}/{asset['path']}",
                                }
                            )
                        elif group == "sfx" and suffix in {".wav", ".wave"}:
                            metrics = review_studio.inspect_audio(str(source))
                            audio_snapshot = (
                                f"reviews/{review_id}-audio-{len(report['audio']) + 1}.wav"
                            )
                            self._assert_quota(project_id, actual["bytes"])
                            shutil.copy2(source, project_dir / audio_snapshot)
                            report["audio"].append(
                                {
                                    "layerId": layer.get("layerId"),
                                    "asset": actual,
                                    "metrics": metrics,
                                    "audioSnapshotPath": audio_snapshot,
                                }
                            )
                    except ValueError as exc:
                        report["warnings"].append(f"Skipped {asset.get('path')}: {exc}")
                    except RuntimeError as exc:
                        report["warnings"].append(
                            f"Inspection unavailable for {asset.get('path')}: {exc}"
                        )

        mixdown = manifest.get("mixdown")
        if mixdown:
            source = (project_dir / mixdown.get("path", "")).resolve()
            try:
                source.relative_to(project_dir.resolve())
            except ValueError as exc:
                raise ValueError("mixdown path escaped its project directory") from exc
            if source.is_file() and source.suffix.lower() in {".wav", ".wave"}:
                actual = _receipt(source, project_dir)
                if actual["sha256"] == mixdown.get("sha256"):
                    try:
                        source.relative_to(Path.cwd().resolve())
                        from_mix = review_studio.inspect_audio(str(source))
                        report["audio"].append(
                            {
                                "layerId": None,
                                "asset": actual,
                                "role": "mixdown",
                                "metrics": from_mix,
                            }
                        )
                    except (ValueError, RuntimeError) as exc:
                        report["warnings"].append(f"Mixdown inspection unavailable: {exc}")
                else:
                    report["warnings"].append(
                        "Mixdown changed since render receipt; re-render before inspection."
                    )

        report["summary"] = {
            "visualAssetsInspected": len(report["visual"]),
            "audioAssetsInspected": len(report["audio"]),
            "warnings": len(report["warnings"]),
            "status": (
                "inspection_complete"
                if report["visual"] or report["audio"]
                else "inspection_incomplete"
            ),
            "artisticApproval": "not_granted",
        }
        reviews_dir = project_dir / "reviews"
        reviews_dir.mkdir(parents=True, exist_ok=True)
        report_name = f"automated-review-{uuid.uuid4().hex[:12]}.json"
        _atomic_json(reviews_dir / report_name, report)
        # Preserve the explicit human gate in both the project and result manifests.
        project = self._read_project(project_id)
        project["review"]["automatedReport"] = f"reviews/{report_name}"
        project["review"]["automatedStatus"] = report["summary"]["status"]
        project["review"]["humanApproval"] = False
        project["review"]["visual"] = "review_required"
        project["review"]["audio"] = "review_required"
        self._save_project(project)
        manifest["review"] = {
            **manifest.get("review", {}),
            "automatedReport": f"reviews/{report_name}",
            "automatedStatus": report["summary"]["status"],
            "humanApproval": False,
            "automatedQAIsNotArtisticApproval": True,
        }
        _atomic_json(manifest_path, manifest)
        report["reportPath"] = f"reviews/{report_name}"
        report["reportUrl"] = (
            f"{self.public_url}/files/effects/projects/{project_id}/reviews/{report_name}"
        )
        # Reserved transport field: the MCP layer emits these as native image blocks,
        # while the persisted JSON report remains small and machine-readable.
        if mcp_images:
            report["_mcpContent"] = mcp_images
        return report

    def compare_inspections(
        self, project_id: str, before_report: str, after_report: str
    ) -> dict[str, Any]:
        """Compare immutable visual snapshots from two automated inspection reports."""
        project_dir = self._project_dir(project_id)

        def read_report(value: str) -> dict[str, Any]:
            rel = Path(value)
            if rel.is_absolute() or ".." in rel.parts:
                raise ValueError("report paths must be relative paths inside the project")
            path = (project_dir / rel).resolve()
            try:
                path.relative_to(project_dir.resolve())
            except ValueError as exc:
                raise ValueError("report path escaped the project directory") from exc
            if not path.is_file():
                raise ValueError(f"inspection report not found: {value}")
            data = json.loads(path.read_text(encoding="utf-8"))
            if (
                data.get("schema") != "sculta.effects-review/1"
                or data.get("projectId") != project_id
            ):
                raise ValueError("inspection report schema/project validation failed")
            return data

        before = read_report(before_report)
        after = read_report(after_report)
        from studios.review import review_studio

        old_by_layer = {
            item.get("layerId"): item
            for item in before.get("visual", [])
            if item.get("previewSnapshotPath")
        }
        comparisons = []
        audio_comparisons = []
        for item in after.get("audio", []):
            old_audio = next(
                (
                    entry
                    for entry in before.get("audio", [])
                    if entry.get("layerId") == item.get("layerId")
                    and entry.get("audioSnapshotPath")
                ),
                None,
            )
            if not old_audio or not item.get("audioSnapshotPath"):
                continue
            old_audio_path = (project_dir / old_audio["audioSnapshotPath"]).resolve()
            new_audio_path = (project_dir / item["audioSnapshotPath"]).resolve()
            for candidate in (old_audio_path, new_audio_path):
                try:
                    candidate.relative_to(project_dir.resolve())
                    candidate.relative_to(Path.cwd().resolve())
                except ValueError as exc:
                    raise ValueError("audio snapshot escaped the Sculta workspace") from exc
                if not candidate.is_file():
                    raise ValueError("audio snapshot is missing; cannot compare revisions")
            audio_comparisons.append(
                {
                    "layerId": item.get("layerId"),
                    **review_studio.compare_audio(str(old_audio_path), str(new_audio_path)),
                }
            )
        images = []
        for item in after.get("visual", []):
            old = old_by_layer.get(item.get("layerId"))
            if not old:
                continue
            old_path = (project_dir / old["previewSnapshotPath"]).resolve()
            new_path = (project_dir / item["previewSnapshotPath"]).resolve()
            for candidate in (old_path, new_path):
                try:
                    candidate.relative_to(project_dir.resolve())
                    candidate.relative_to(Path.cwd().resolve())
                except ValueError as exc:
                    raise ValueError("visual snapshot escaped the Sculta workspace") from exc
                if not candidate.is_file():
                    raise ValueError("visual snapshot is missing; cannot compare revisions")
            result = review_studio.compare_images(str(old_path), str(new_path))
            image = result.pop("comparison_sheet", None)
            comparisons.append(
                {
                    "layerId": item.get("layerId"),
                    "before": old["previewSnapshotPath"],
                    "after": item["previewSnapshotPath"],
                    **result,
                }
            )
            if image and len(images) < 4:
                images.append(
                    {"type": "image", "data": image["data"], "mimeType": image["mimeType"]}
                )
        return {
            "schema": "sculta.effects-comparison/1",
            "projectId": project_id,
            "beforeReport": before_report,
            "afterReport": after_report,
            "comparisons": comparisons,
            "audioComparisons": audio_comparisons,
            "summary": {
                "comparedVisualLayers": len(comparisons),
                "comparedAudioLayers": len(audio_comparisons),
                "status": (
                    "comparison_complete"
                    if comparisons or audio_comparisons
                    else "no_matching_layers"
                ),
            },
            **({"_mcpContent": images} if images else {}),
            "humanVisualReviewRequired": True,
            "artisticApproval": "not_granted",
        }

    def record_review(
        self,
        project_id: str,
        visual: str | None = None,
        audio: str | None = None,
        approved: bool | None = None,
        notes: list[str] | None = None,
        reviewer: str = "human",
    ) -> dict[str, Any]:
        project = self._read_project(project_id)
        allowed = {"not_reviewed", "review_required", "in_review", "approved", "rejected"}
        review = project["review"]
        for key, value in (("visual", visual), ("audio", audio)):
            if value is not None:
                if value not in allowed:
                    raise ValueError(f"{key} review state must be one of {sorted(allowed)}")
                review[key] = value
        if approved is not None:
            if not isinstance(approved, bool):
                raise ValueError("approved must be boolean")
            if approved and (review["visual"] != "approved" or review["audio"] != "approved"):
                raise ValueError(
                    "humanApproval requires both visual and audio review states to be approved"
                )
            review["humanApproval"] = approved
        if notes:
            if not isinstance(notes, list) or any(not isinstance(n, str) for n in notes):
                raise ValueError("notes must be an array of strings")
            review["notes"].extend(
                {"text": n[:2000], "reviewer": reviewer[:80], "at": _utc()} for n in notes[:20]
            )
        review["reviewedAt"] = _utc()
        self._save_project(project)
        result_path = self._project_dir(project_id) / "result.json"
        if result_path.is_file():
            result = json.loads(result_path.read_text(encoding="utf-8"))
            result["review"] = {
                **result.get("review", {}),
                "visual": review["visual"],
                "audio": review["audio"],
                "humanApproval": review["humanApproval"],
                "automatedQAIsNotArtisticApproval": True,
                "reviewedAt": review["reviewedAt"],
                "notes": review["notes"],
            }
            _atomic_json(result_path, result)
        return _json_copy(review)

    def export_project(self, project_id: str) -> dict[str, Any]:
        project = self._read_project(project_id)
        project_dir = self._project_dir(project_id)
        exports = project_dir / "exports"
        exports.mkdir(exist_ok=True)
        target = exports / f"{_slug(project['name'], 'project name')}-{project_id[:8]}.zip"
        temp = target.with_suffix(".zip.part")
        result_path = project_dir / "result.json"
        if result_path.is_file():
            result = json.loads(result_path.read_text(encoding="utf-8"))
            for group in ("vfx", "sfx"):
                for layer in result.get(group, []):
                    if layer.get("source", {}).get("type") == "imported":
                        continue
                    for asset in layer.get("assets", []):
                        media_path = (project_dir / asset.get("path", "")).resolve()
                        try:
                            media_path.relative_to(project_dir.resolve())
                        except ValueError as exc:
                            raise ValueError(
                                "generated media path escaped its project before export"
                            ) from exc
                        if media_path.is_file() and self._is_final_generated_media(media_path):
                            self._validate_final_media_size(media_path, f"exported {group} asset")
            mixdown = result.get("mixdown")
            if mixdown:
                mix_path = (project_dir / mixdown.get("path", "")).resolve()
                try:
                    mix_path.relative_to(project_dir.resolve())
                except ValueError as exc:
                    raise ValueError("mixdown path escaped its project before export") from exc
                if mix_path.is_file():
                    self._validate_final_media_size(mix_path, "exported event mixdown")
        files = [
            p
            for p in project_dir.rglob("*")
            if p.is_file()
            and p != target
            and p != temp
            and "exports" not in p.relative_to(project_dir).parts
        ]
        with zipfile.ZipFile(temp, "w", allowZip64=True, compression=zipfile.ZIP_STORED) as archive:
            for path in files:
                relative = path.relative_to(project_dir).as_posix()
                archive.write(path, relative)
        temp.replace(target)
        receipt = _receipt(target, project_dir)
        receipt["url"] = f"{self.public_url}/files/effects/projects/{project_id}/{receipt['path']}"
        receipt["format"] = "ZIP64"
        receipt["filesIncluded"] = len(files)
        return receipt

    def catalog(self) -> dict[str, Any]:
        return {
            "engines": sorted(ENGINES),
            "profiles": PROFILES,
            "vfx": [
                {"id": k, "description": str(v.get("description", ""))}
                for k, v in sorted(VFX_PRESETS.items())
            ],
            "sfx": [{"id": k, "description": str(v)} for k, v in sorted(SFX_PRESETS.items())],
            "templates": [
                {"id": k, "brief": load_template(k).get("template", {})} for k in template_ids()
            ],
            "limits": {
                "maxLayers": MAX_LAYERS,
                "maxProjectBytes": MAX_PROJECT_BYTES,
                "maxUploadBytes": MAX_UPLOAD_BYTES,
                "maxTimelineSeconds": MAX_TIMELINE_SECONDS,
                "minFinalMediaBytes": MIN_FINAL_MEDIA_BYTES,
                "minFinalMediaMiB": round(MIN_FINAL_MEDIA_BYTES / 1024**2, 2),
                "minSfxDurationSeconds": {
                    str(rate): round(minimum_duration_seconds(rate), 2)
                    for rate in (22050, 44100, 48000)
                },
            },
        }

    def file_path(self, relative_path: str) -> Path:
        candidate = (self.output_root / relative_path).resolve(strict=True)
        if self.output_root.resolve() not in candidate.parents or not candidate.is_file():
            raise ValueError("file is outside the Sculta output workspace")
        return candidate


_DEFAULT: EffectsPipeline | None = None
_DEFAULT_LOCK = threading.Lock()


def get_pipeline() -> EffectsPipeline:
    global _DEFAULT
    with _DEFAULT_LOCK:
        if _DEFAULT is None:
            _DEFAULT = EffectsPipeline()
        return _DEFAULT

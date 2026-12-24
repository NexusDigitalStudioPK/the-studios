# THE STUDIOS — Effects Pipeline

The Effects Pipeline is the shared, persistent VFX/SFX event workspace used by the browser editor, MCP tools and local Python APIs. Projects keep their timeline, source files, generated media, render manifests, review records and ZIP64 delivery in one place.

## Launch the browser workspace

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765).

The browser workspace supports:
- Creating projects and starting from the built-in event templates.
- Adding and editing VFX/SFX layers on a shared timeline.
- Importing original source assets without replacing them.
- Rendering, monitoring render progress, reviewing generated media and exporting a ZIP64 project.
- Responsive desktop, tablet and mobile layouts.

The dedicated 3D Studio remains a separate production tool. The Effects Pipeline timeline does not claim to create or edit 3D models.

## Run the unified MCP

```bash
python -m studios.effects_pipeline.mcp_server
```

The MCP exposes project, layer, render, result, automated inspection, visual iteration comparison, human-review recording and ZIP64-export operations. Discover the actual tools exposed by the running MCP client before relying on an integration.

## Other studio entry points

- 3D: `python -m studios.three_d.three_d_studio`
- VFX: `python -m studios.vfx.vfx_studio`
- SFX: `python -m studios.sfx.sfx_studio`
- Creative coordinator: `python -m studios.creative_studio`

See [studio entry points](../README.md), [pipeline architecture](../../docs/effects-pipeline-architecture.md), and the [human artist workflow](../../skills/sculta-effects-human-studio/SKILL.md).

## Export and media policy

ZIP64 export includes the project manifest, imported source files, generated assets, render results and available review records. Media is streamed to disk and represented by receipts containing paths, byte sizes and SHA-256 hashes.

No minimum generated-media size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` only when a project has a justified delivery requirement. Roblox compatibility checks and upload limits are reported separately; a successful local render is not proof of successful Roblox Studio import or playback.

## Configuration

- `SCULTA_STUDIOS_OUTPUT`: shared output directory.
- `SCULTA_EFFECTS_MAX_PROJECT_BYTES`: project storage limit (default 4 GiB).
- `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`: individual import limit (default 2 GiB).
- `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS`: additional local import roots.
- `SCULTA_VFX_MAX_PIXELS`: VFX atlas pixel budget.
- `SCULTA_EFFECTS_API_TOKEN`: bearer token for non-loopback deployments.
- `SCULTA_EFFECTS_ALLOWED_ORIGINS`: allowed browser origins.
- `SCULTA_EFFECTS_MIN_MEDIA_BYTES`: optional generated-media size floor.

## Validation

```bash
python -m unittest discover -s studios -t . -p "test_*.py" -v
python scripts/validate_skills.py
python scripts/validate_skill_behavior.py
ruff check studios scripts
black --check studios scripts
```

Browser UI contract tests check duplicate element IDs, JavaScript-to-HTML references and module dependencies. CI does not replace manual browser testing, live Roblox Studio import/playback tests or target-device performance checks.

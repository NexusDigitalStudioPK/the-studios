# Sculta Effects Pipeline

One persistent VFX/SFX project workspace for human artists, Bloxbot and any MCP-capable agent. The browser editor and unified MCP share the same project documents, timeline layers, file library, render jobs, result manifest and ZIP64 export.

## Run the human studio

    python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765

Open http://127.0.0.1:8765.

## Run the unified MCP

    python -m studios.effects_pipeline.mcp_server

Or install the package and use `sculta-effects-mcp` / `sculta-effects-studio` commands. One MCP includes project, layer, render, poll, get-both-results, automated inspection, visual iteration comparison, human-review recording and ZIP64-export tools.

## Portable zipapp

    python scripts/build_universal_studios_zipapp.py
    python dist/sculta-studios.pyz studio --port 8765
    python dist/sculta-studios.pyz effects

Also available: `vfx` and `sfx` MCP servers from the same bundle.

## Final media size policy

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor if your pipeline requires it.

Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX.

The VFX atlas pixel ceiling is independently controlled by `SCULTA_VFX_MAX_PIXELS` (default 32, maximum 512).

## Large-file configuration

- `SCULTA_STUDIOS_OUTPUT`: shared disk root.
- `SCULTA_EFFECTS_MAX_PROJECT_BYTES`: default 4 GiB.
- `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`: default 2 GiB.
- `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS`: extra local source paths agents may import.
- `SCULTA_VFX_MAX_PIXELS`: per-atlas megapixel budget (default 32, maximum 512).
- `SCULTA_EFFECTS_API_TOKEN`: bearer token for non-loopback server deployment.
- `SCULTA_EFFECTS_MIN_MEDIA_BYTES`: optional per-file floor for generated final media.
- `SCULTA_STUDIOS_DEV_MODE=1`: bypasses any configured floor for development and preview workflows.

Media is streamed to disk, SHA-256 hashed and returned as URLs/receipts; binary payloads are not embedded in model messages. ZIP64 export contains the project source, imported originals, rendered media, stems, mixdown, manifests and reviews.

Read [pipeline architecture](../../docs/effects-pipeline-architecture.md), the [agent production skill](../../skills/sculta-effects-pipeline/SKILL.md), the [human artist skill](../../skills/sculta-effects-human-studio/SKILL.md) and Bloxbot integration docs.

For the isolated agent browser (optional Playwright dependency):

    python -m pip install -e ".[browser]"
    python -m playwright install chromium   # only if Chrome is not installed
    python -m studios.browser_agent.mcp_server

The portable zipapp also exposes `python dist/sculta-studios.pyz browser`; install the `browser` extra alongside it. See [Agent Chrome](../browser_agent/README.md).

## Closed-loop media review

1. Render the project and poll `get_job` until it is `completed`.
2. Call `get_result` to obtain the exact asset receipts and URLs.
3. Call `inspect_result`. It verifies PNG/WAV files against SHA-256 render receipts, computes deterministic texture/audio telemetry, saves an immutable JSON report, snapshots VFX previews, and returns native MCP image blocks so a vision-capable agent can inspect the output.
4. Critique the returned images and audio telemetry against the brief and quality standard. Distinguish measurable defects from subjective art direction; matched-level human audio audition remains required.
5. Patch the responsible layer with `update_layer` (or revise its custom recipe), render again, and call `inspect_result` again.
6. Call `compare_inspections` with the earlier and newer report paths. It returns a side-by-side image and amplified pixel-difference image for matching VFX layers, plus matched before/after audio telemetry for SFX layers. Explain what improved or regressed, then repeat patch → render → inspect → compare until acceptance criteria pass or the iteration budget is exhausted.
7. Only a human reviewer may call `record_review` to mark both visual and audio review approved. Automated inspection/comparison always preserves `humanApproval: false`.

If a custom `SCULTA_STUDIOS_OUTPUT` directory is outside the current Sculta workspace, Review Studio's path boundary prevents inspection; the tool records a warning rather than weakening path isolation. Keep the output directory under the workspace root for the integrated review loop.

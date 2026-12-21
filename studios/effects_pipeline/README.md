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

## Final media size requirement

Every generated deliverable media file must be at least **50,000,000 bytes (50 MB)**: VFX flipbook/atlas images, generated audio masters, separate generated WAV stems and the event mixdown. Preview-only images, HTML previews, JSON manifests/reports, scripts and imported artist source files are excluded. The renderer checks actual file sizes before a render can be marked complete; an undersized output fails the job and reports the missing byte count. Sculta never appends dummy bytes or pads files. Increase genuine visual detail/resolution or genuine audio duration/quality, then render again.

Configure the floor with `SCULTA_EFFECTS_MIN_MEDIA_BYTES` (default `50000000`). The VFX atlas pixel ceiling is independently controlled by `SCULTA_VFX_MAX_PIXELS`; large audio renders also consume substantial memory, disk and render time. A 50 MB floor is a delivery constraint, not a quality score—large files can still look or sound bad and must pass the normal human review gates.

## Large-file configuration

- `SCULTA_STUDIOS_OUTPUT`: shared disk root.
- `SCULTA_EFFECTS_MAX_PROJECT_BYTES`: default 4 GiB.
- `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`: default 2 GiB.
- `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS`: extra local source paths agents may import.
- `SCULTA_VFX_MAX_PIXELS`: per-atlas megapixel budget (default 32, maximum 512).
- `SCULTA_EFFECTS_API_TOKEN`: bearer token for non-loopback server deployment.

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


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.


Current SFX preset and universal recipe exporters are short-form (20s/10s) and cannot reach the 50 MB WAV floor; SFX final export is therefore rejected before writing undersized audio. Do not lower the threshold or pad with silence/repeats. A long-form sustained-audio renderer is required.

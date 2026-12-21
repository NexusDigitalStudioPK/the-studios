# Sculta Studios

Optional production systems layered above the pure-Rust geometry kernel. Keep media dependencies, project persistence and artist-facing interfaces outside `crates/sculta-core`.

## Studio map

| Component | Responsibility | Entry point |
|---|---|---|
| 3D Studio | Geometry source, GLB, preview, blueprint and verification manifest | `python -m studios.three_d.three_d_studio` |
| VFX Studio | Engine-neutral particle recipes, transparent flipbooks, per-frame QA and export | `python -m studios.vfx.vfx_studio` / `python -m studios.vfx.mcp_server` |
| SFX Studio | Layered procedural audio, WAV/stems, signal QA and export | `python -m studios.sfx.sfx_studio` / `python -m studios.sfx.mcp_server` |
| Effects Pipeline | Persistent human + agent projects, imports, timeline, render jobs, results gallery, review gates and ZIP64 delivery | `python -m studios.effects_pipeline.server` / `python -m studios.effects_pipeline.mcp_server` |
| Review Studio | PNG/frame inspection, audio telemetry, A/B comparison, proxy/final review and revision loop | `python -m studios.review.mcp_server` |
| Creative Studio | Coordinates 3D + VFX + SFX into one event bundle and manifest | `python -m studios.creative_studio` |
| Template Catalog | Browse and validate reusable gameplay-event briefs | `python -m studios.template_catalog` |

## Which workflow should I use?

- One VFX or SFX asset: standalone studio CLI/MCP.
- A coordinated event with multiple assets: Creative Studio.
- A persistent project shared by an artist and agents: Effects Pipeline.
- Automated visual/audio quality iteration: Review Studio, with final human approval.

The Effects Pipeline is the project/workspace layer and must call the standalone studios rather than reimplement their renderers. Review Studio inspects immutable revisions and reports findings; it must not silently approve or overwrite source media.

## Distribution packages

Build both current distribution files from the repository root:

```bash
python scripts/build_effects_production_zip.py
python scripts/build_universal_studios_zipapp.py
```

The source ZIP includes the Effects Pipeline, standalone VFX/SFX, Review Studio, 3D/Creative Studio, Bloxbot and generic agent integrations, specialist skills, docs and tests. The `sculta-studios.pyz` portable bundle includes the shared 50 MB policy. CI publishes both as `sculta-effects-production-bundles`.

## Canonical commands

Run from the repository root:

```bash
python -m compileall -q studios scripts
python -m unittest discover -s studios -p 'test_*.py' -v

# Human browser studio
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765

# Shared Effects MCP
python -m studios.effects_pipeline.mcp_server

# Standalone VFX and SFX MCP
python -m studios.vfx.mcp_server
python -m studios.sfx.mcp_server

# Portable bundle
python scripts/build_universal_studios_zipapp.py
```

Install the optional package with `python -m pip install -e .`. Python 3.10+ is required. FFmpeg/FFprobe-dependent capabilities must detect missing binaries and provide actionable errors; basic PNG/WAV workflows should remain usable without them.

## Storage and delivery

- `SCULTA_STUDIOS_OUTPUT` selects the persistent output root.
- Effects Pipeline defaults: 4 GiB/project, 2 GiB/upload. Configure via `SCULTA_EFFECTS_MAX_PROJECT_BYTES` and `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`.
- `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS` permits additional local import directories.
- `SCULTA_VFX_MAX_PIXELS` controls the atlas pixel budget.
- Non-loopback server deployments require `SCULTA_EFFECTS_API_TOKEN`.

Stream large media to disk. Return receipts (relative path, MIME, byte size, SHA-256, dimensions/frame rate or sample rate/duration) instead of embedding binary data in model messages. ZIP64 packages preserve source masters, rendered assets, stems, mixdowns, manifests and review records.

## Architecture and agent docs

- [Repository map and architecture boundaries](../docs/repository-map-and-architecture.md)
- [Effects Pipeline architecture](../docs/effects-pipeline-architecture.md)
- [VFX/SFX quality standard](../docs/effects-quality-standard.md)
- [Production runbook](../docs/agent-vfx-sfx-studios.md)
- [Creative Studio runbook](../docs/agent-creative-studio.md)
- [Effects Pipeline skill](../skills/sculta-effects-pipeline/SKILL.md)
- [Human Studio skill](../skills/sculta-effects-human-studio/SKILL.md)
- [Review skill](../skills/sculta-vfx-sfx-review/SKILL.md)
- [Template catalog](templates/README.md)
- [Bloxbot adapter boundary](../integrations/bloxbot/README.md)

## Capability boundary

These tools generate procedural, engine-neutral assets and starter adapters. They are not a full DCC particle simulator, DAW, Foley library or native game-engine editor. Validate adapters and outputs inside the target engine before claiming production readiness. Agents may recommend changes but cannot self-approve final output.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.

# Sculta Effects Pipeline: human + agent production architecture

The Effects Pipeline turns Sculta's existing VFX and SFX studios into one persistent audiovisual production workspace. Humans and agents share a project/timeline/source library/result schema. Bloxbot is supplied a drop-in React panel and a single MCP integration; all other MCP-capable agents use the same server.

## Architecture

```mermaid
flowchart TB
    Human[Human artist] --> UI[Browser Effects Studio]
    Bloxbot[Bloxbot] --> AgentMCP[Unified Effects MCP]
    Other[Other agents] --> AgentMCP
    UI --> API[Local Effects HTTP API]
    AgentMCP --> Core[Effects Pipeline Core]
    API --> Core
    Core --> Project[(Persistent project folder)]
    Core --> Jobs[(Render jobs)]
    Core --> VFX[VFX renderer / custom recipes]
    Core --> SFX[SFX synthesizer / custom recipes]
    Core --> Import[Human asset imports]
    VFX --> Files[(Large asset workspace)]
    SFX --> Files
    Import --> Files
    Files --> Mix[Timeline audio mixdown]
    Files --> Result[result.json + checksums]
    Result --> UI
    Result --> AgentMCP
    Result --> Zip[ZIP64 delivery pack]
```

## One source of truth

Projects live under `SCULTA_STUDIOS_OUTPUT/effects/projects/<project-uuid>/`:

- `project.json`: event identity, target engine, quality profile, timeline, generated/imported layers, render state and human-review state.
- `source/`: original recipes/authoring source when imported.
- `assets/imported/`: exact artist-created files with SHA-256 and byte count.
- `assets/vfx/<layer-id>/`: generated atlas, effect manifest, preview and recipe.
- `assets/sfx/<layer-id>/`: generated WAV masters, editable stems, metadata and recipe.
- `assets/sfx/event_mix.wav`: timeline-aligned mono event preview/mixdown when the sources are decodable.
- `result.json`: unified `sculta.effects-result/1` manifest.
- `previews/`, `reviews/`, `exports/`: immutable inspection reports, VFX preview snapshots, comparison receipts and ZIP64 delivery packs.

A human import of a visual or audio file creates a timeline layer that participates in the same render/result handoff. Other 3D/project/reference files remain in the shared asset library until an agent or human uses them.

## Human artist surface

Run:

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

The browser studio supports project creation, templates, timeline clips, per-layer parameter/recipe editing, large source imports via drag/drop, preview and audio audition, render progress, results browsing, ZIP64 export and independent visual/audio human review.

The panel is served by the HTTP host and packaged in the standalone zipapp. It is the same workspace agents access. Editing a layer marks previous render outputs stale.

## Agent surface

Connect `sculta-effects` MCP using `integrations/agents/mcp-config.json` or `integrations/bloxbot/mcp-config.json`.

Core tools:

- `effects_catalog`
- `create_project`, `list_projects`, `get_project`
- `add_layer`, `update_layer`, `remove_layer`
- `import_asset_path`
- `render_project`, `get_job`
- `get_result`
- `record_review`, `export_project`

Required completion path: create project → author both categories → render → poll job → call `get_result` → `inspect_result` → inspect native visual previews and audio telemetry → critique → targeted `update_layer` patch → rerender → inspect again → `compare_inspections` → repeat until acceptance criteria pass → return URLs, hashes and byte sizes or ZIP64. Agents must not say “complete” from the render submission response; `get_result` is the handoff contract. Human review and matched-level audio audition remain separate gates.

## Result schema

`sculta.effects-result/1` groups per-layer outputs under `vfx[]` and `sfx[]`. Each layer includes the source recipe/preset, onset and duration, quality warnings and individual asset receipts (`path`, `bytes`, `sha256`, `mimeType`, `url`). The root may include a WAV `mixdown`, `assetCount`, `assetBytes` and a review object whose `humanApproval` remains false until humans approve both categories.

## Large media and storage

The pipeline is filesystem-backed, not chat-message-backed. It streams uploads in 1 MiB chunks, computes SHA-256 incrementally and returns references rather than base64 content. Project ZIP exports use ZIP64 and do not recompress/duplicate the source binaries.

Defaults:

| Setting | Default |
|---|---:|
| Project storage budget | 4 GiB |
| Single upload cap | 2 GiB |
| Layer count | 128 |
| Timeline duration cap | 600 seconds |
| Mixdown cap | 300 seconds |
| VFX single-atlas budget | 32 megapixels (configurable up to 512 megapixels) |
| Maximum VFX tile size | 2048 px |

Configure with `SCULTA_EFFECTS_MAX_PROJECT_BYTES`, `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`, `SCULTA_EFFECTS_MAX_LAYERS`, `SCULTA_EFFECTS_MAX_TIMELINE_SECONDS`, `SCULTA_EFFECTS_MAX_MIX_SECONDS`, and `SCULTA_VFX_MAX_PIXELS`. The default keeps allocations bounded; raising the VFX pixel budget can make a single flipbook tens/hundreds of MB and requires enough RAM.

These are real capacity budgets, not artificial padding. A file is tens/hundreds of MB when it contains a real high-resolution atlas/sequence, recording, project source, multiple editable stems, large scene/texture source or a package of many assets. Sculta does not enlarge small output files with junk bytes.

## Bloxbot integration boundary

This Sculta checkout did not include the Bloxbot application source repository. `integrations/bloxbot/ScultaEffectsPanel.tsx`, `panel-manifest.json`, `mcp-config.json` and `agent-instructions.md` provide a drop-in panel and agent integration contract. The panel must be mounted in the actual Bloxbot frontend by copying the component and adding it as an Asset Tools / Effects tab. This PR does not claim to have edited an absent Bloxbot app repository.

## Security and deployment

The default HTTP host binds to loopback only. The host refuses a non-loopback bind unless `SCULTA_EFFECTS_API_TOKEN` is set. Set one shared absolute `SCULTA_STUDIOS_OUTPUT` location for the human UI and MCP process. File paths are confined to the output workspace. Imported arbitrary paths from MCP are restricted to the workspace, working directory or explicitly configured `SCULTA_EFFECTS_ALLOWED_IMPORT_ROOTS`.

For a remote Bloxbot process, use a secured reverse proxy/tunnel and token; do not expose the unauthenticated loopback development server directly on a public interface.

## Current limits

- Existing VFX renderers still create CPU flipbooks; the new project layer/timeline UI is not a native Niagara/Unity/Roblox GPU simulation editor.
- SFX is procedural synthesis plus human-recorded audio import/mixdown; it is not a full DAW with spectral editing, convolution, multitrack automation or middleware integration.
- Human visual inspection, matched-level audition and target-engine tests remain mandatory. Automated reports are evidence, not aesthetic approval.

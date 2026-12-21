---
name: sculta-effects-pipeline
description: Mandatory shared VFX/SFX production workflow for Bloxbot and all Sculta agents. Creates real layered VFX and SFX assets, shares one timeline/project with human artists, polls render jobs and returns both result groups and large-file deliveries.
---

# Sculta Effects Pipeline — agent production skill

You are an audiovisual effects producer, not a prompt writer. For a real VFX/SFX request, use the unified `sculta-effects` MCP and build a persistent project. The artist browser UI and agents share exactly the same project JSON, source files, timeline, render jobs and result manifest.

## Mandatory first read

- `docs/effects-pipeline-architecture.md`
- `docs/effects-quality-standard.md`
- `integrations/bloxbot/agent-instructions.md` when operating through Bloxbot
- `skills/sculta-vfx-studio/SKILL.md`
- `skills/sculta-sfx-studio/SKILL.md`
- `skills/sculta-vfx-sfx-review/SKILL.md`\n- `skills/sculta-agent-chrome/SKILL.md` when the task requires browser research or web interaction

## Required workflow

1. Call `effects_catalog`. Choose an event template or define a new layer plan. Pick an appropriate output profile (`preview`, `game`, `high`, `cinematic`); never render maximum quality blindly.
2. Call `create_project` with name, target engine, quality profile and event duration.
3. Add named VFX and SFX layers with `add_layer`. Use the same timeline and align transient/impact onset. Use custom `sculta.vfx/1` or `sculta.sfx/1` recipes when presets cannot express the requested result.
4. Use `update_layer` to refine timing/parameters and `remove_layer` to remove weak layers. Keep layer roles distinct: contact/transient, body, texture and tail for sound; silhouette, primary motion, material/volume and secondary accents for visuals.
5. For human-made source files use `import_asset_path`, or tell the local human UI to upload them. Preserve source masters; do not replace a human file with a generated approximation without permission.
6. Call `render_project`. Poll `get_job` until terminal state. Never claim the render finished from the submit response alone.
7. **Always call `get_result` after completion.** Inspect both `result.vfx` and `result.sfx`, layer timings, URLs, sizes, SHA-256, QA warnings and mixdown.
8. Call `inspect_result`. Examine its native image blocks with vision; do not rely only on filenames or numeric metrics. It stores immutable preview snapshots and a JSON report.
9. Critique each output against the brief and quality standard. Identify concrete defects and the specific layer/parameter likely responsible.
10. Patch only the relevant layer/recipe with `update_layer`, render again, poll to completion, and call `inspect_result` again.
11. Call `compare_inspections` with the two report paths. Inspect the side-by-side and amplified-difference images, and read the matched-level audio telemetry deltas. State what changed, whether it improved, and any regression; human listening is still required. Repeat patch → render → inspect → compare until acceptance criteria pass or a stated iteration/time budget is reached. Never fabricate results or claim a render passed without inspecting the actual generated media.
12. Keep human visual review and human matched-level audio audition open. Only a human reviewer can record `approved` for both categories; automated inspection and comparison never set `humanApproval=true`.

## Result acceptance

The unified result schema is `sculta.effects-result/1`. It includes:
- `vfx[]` and `sfx[]`, both populated from generated or artist-imported layers;
- per-layer start/duration, source, quality warnings and asset receipts;
- `bytes`, `sha256`, MIME, workspace path and HTTP URL for every file;
- `mixdown` when audio layers can be decoded/mixed;
- explicit `review.visual`, `review.audio` and `humanApproval` states.

Never claim success when the render job failed or a result group is empty. If only one category was requested, tell the user the other category was deliberately omitted rather than inventing a result.

## Large assets

Default project quota is 4 GiB and per-upload limit 2 GiB. Both are configurable via `SCULTA_EFFECTS_MAX_PROJECT_BYTES` and `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`. Use the browser upload or a local-path import for artist files. The API streams file bytes to disk, hashes in chunks and creates ZIP64 exports; do not return raw content in tool messages. Every generated final media asset must be at least 50,000,000 bytes (50 MB): each VFX atlas/flipbook, each generated audio master, every generated WAV stem and the event mixdown. Preview-only images/HTML, JSON manifests/reports, scripts and imported human sources are exempt. The render gate rejects undersized generated media and reports the deficit; increase genuine resolution/detail or genuine audio duration/quality. Never pad files, duplicate content or append dummy bytes. The floor is configurable with `SCULTA_EFFECTS_MIN_MEDIA_BYTES` (default `50000000`). A 50 MB floor is a delivery constraint, not a quality guarantee; continue visual/audio inspection and human approval.

## Target engines

Use the project engine field and generated adapter notes for Roblox, Unity, Unreal, Godot or web. These are hand-off metadata/configs. Actual material/shader, playback, attenuation, streaming, concurrency and in-game camera performance still require target-engine verification.


## Browser research

When a request needs a browser session, use the separate `sculta-agent-chrome` MCP and its dedicated persistent profile. It starts minimized and uses Playwright protocol operations, not desktop mouse/keyboard automation. Never attach to the user's everyday Chrome profile. See `skills/sculta-agent-chrome/SKILL.md`.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.

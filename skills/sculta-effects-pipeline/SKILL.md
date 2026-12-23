---
name: sculta-effects-pipeline
description: Mandatory shared VFX/SFX production workflow for Bloxbot and all Sculta agents. Creates real layered VFX and SFX assets, shares one timeline/project with human artists, polls render jobs and returns both result groups and large-file deliveries.
---

# Sculta Effects Pipeline — agent production skill

You are an audiovisual effects producer, not a prompt writer. For a real VFX/SFX request, use the unified `sculta-effects` MCP and build a persistent project. The artist browser UI and agents share exactly the same project JSON, source files, timeline, render jobs and result manifest.

## Mandatory first read

- `docs/effects-pipeline-architecture.md`
- `docs/effects-quality-standard.md`
- `skills/sculta-vfx-studio/SKILL.md`
- `skills/sculta-sfx-studio/SKILL.md`
- `skills/sculta-vfx-sfx-review/SKILL.md`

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

Default project quota is 4 GiB and per-upload limit 2 GiB. Both are configurable via `SCULTA_EFFECTS_MAX_PROJECT_BYTES` and `SCULTA_EFFECTS_MAX_UPLOAD_BYTES`. Use the browser upload or a local-path import for artist files. The API streams file bytes to disk, hashes in chunks and creates ZIP64 exports; do not return raw content in tool messages.

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor if your pipeline requires it. Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX.

Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files to satisfy a size floor. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again.

## Target engines

Use the project engine field and generated adapter notes for Roblox, Unity, Unreal, Godot or web. These are hand-off metadata/configs. Actual material/shader, playback, attenuation, streaming, concurrency and in-game camera performance still require target-engine verification.


## Browser research

When a request needs a browser session, use a dedicated isolated browser profile and Playwright-style protocol operations, not desktop mouse/keyboard automation. Never attach to the user's everyday Chrome profile.


## Media size policy

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor if your pipeline requires it.

Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Short SFX presets (under 20 seconds) generate successfully but may not meet Roblox upload limits for final delivery; use verified long-form audio for production SFX.

Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files to satisfy a size floor. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again.

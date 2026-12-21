# Sculta VFX/SFX Review Loop

This package adds an agent-operated review cycle around the existing deterministic VFX and SFX studios. It is a separate local MCP process; it does not change the 3D geometry kernel or existing generators.

## Requirements
- Python 3.10+
- FFmpeg and FFprobe on PATH
- No Python third-party dependencies

## Connect the MCP server
Run from the repository root so workspace-relative asset paths are resolved safely:

```json
{
  "mcpServers": {
    "sculta-vfx-sfx-review": {
      "command": "python3",
      "args": ["-m", "studios.review.mcp_server"],
      "cwd": "/absolute/path/to/sculta"
    }
  }
}
```

On Windows, use `python` instead of `python3`.

## Declarative render plan

```json
{
  "input_video": "assets/source/impact-shot.mp4",
  "start": 0,
  "end": 4.5,
  "audio": [{"path": "output/sfx/impact/impact.wav", "start": 0.12, "volume": 0.9}],
  "overlays": [{"path": "output/vfx/explosion/explosion_flipbook.png", "start": 0, "end": 1.2, "x": "(W-w)/2", "y": "(H-h)/2"}]
}
```

Paths are restricted to the repository workspace. Lint checks required media, stream types, source duration, timing ranges, exclusive-track overlaps and optional normalized safe-zone bounds. Supply optional `timeline` entries with `track`, `start`, `end`, `asset`, and `bounds`; overlapping entries on an exclusive track are rejected. The overlay input is a still image; animated flipbook playback and engine-native particle behavior remain the target engine's responsibility.

## MCP tools
| Tool | Purpose |
|---|---|
| `plan_lint(script)` | Validate the declarative plan without rendering |
| `render_draft(script, output?)` | Fast 480p/15fps proxy render and immutable revision |
| `inspect_sheet(file, fps?, columns?)` | Timestamped contact sheet returned as MCP image content |
| `inspect_audio(file)` | LUFS, sample/true peak, RMS, silence windows and transient timestamps |
| `compare_renders(before, after)` | Before/after/4×-amplified-difference contact panel and numeric delta |
| `render_final(script, output?)` | Lint then full-quality deterministic render |
| `frame_at(file, at, crop_box?)` | Optional frame crop for detailed inspection |

## Closed-loop agent policy
1. Call `plan_lint`; repair all errors before rendering.
2. Call `render_draft` and inspect its contact sheet with `inspect_sheet`.
3. Call `inspect_audio` for each audio layer and the mix; use measured loudness and transient timing.
4. When visual detail is unclear, use `frame_at` with a crop.
5. Patch only the relevant layer/parameters, render a new draft, then call `compare_renders` against the previous revision.
6. Keep the better revision. Do not overwrite earlier versions.
7. Stop after five recorded revisions. A human/agent approval decision is required before `render_final`.

The tools provide measured evidence; aesthetic critique and patch selection remain the agent's responsibility. A contact sheet or telemetry does not prove an effect looks or sounds good in every engine.

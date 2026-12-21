# Universal VFX and SFX MCP Studios

Sculta's VFX and SFX studios are separate, dependency-free, headless stdio MCP servers. They stay outside the Rust geometry kernel and each exposes exactly four tools: eval, inspect, tx and export. Both accept compact JSON recipes and write real files locally.

## Install and connect

Requires Python 3.10+. From the repository root:

    python -m pip install .

Add to the MCP client:

    {
      "mcpServers": {
        "sculta-vfx": { "command": "sculta-vfx-mcp" },
        "sculta-sfx": { "command": "sculta-sfx-mcp" }
      }
    }

### Single-file zipapp

    python scripts/build_universal_studios_zipapp.py
    python dist/sculta-studios.pyz vfx
    python dist/sculta-studios.pyz sfx

The zipapp contains both servers and the stdlib runtime in one compressed Python archive; it still requires Python 3.10+ and is not a native machine-code binary. In MCP config, invoke it with command python and args [absolute_path_to_sculta-studios.pyz, vfx] or sfx.

Set SCULTA_STUDIOS_OUTPUT to a writable root (default ./sculta-output). All server read/write paths are confined to this directory.

## Architecture

- Shared stdlib JSON-RPC stdio transport. Newline-delimited messages; stdout is reserved for protocol responses.
- Supports modern MCP 2026-07-28 discovery and legacy 2025-11-25 initialize handshake.
- Explicit project_id and checkpoint_id handles keep transactions independent of hidden client session state.
- Source of truth is effect.json (VFX) or sound.json (SFX).

## VFX recipe and outputs

Schema: sculta.vfx/1. A recipe defines simulation duration/FPS/frame count/resolution/grid; emitter rate, burst, lifetime, shape, position, velocity range, acceleration and drag; plus alpha/additive blend mode and normalized size/RGBA curves.

Default exports: flipbook.png (straight-alpha RGBA texture atlas), preview_4view.png (2x2 sample frames), and effect.json (portable recipe and metadata). Optional adapter scaffolds: Roblox Luau ParticleEmitter, Godot tscn, Unity C#, Unreal Niagara JSON and Three.js config. These adapters map a subset of recipe properties; they are not complete native projects.

Example recipe: ../examples/universal-studios/vfx/energy-burst.json.

## SFX recipe and outputs

Schema: sculta.sfx/1. Each of 1-8 layers may define a sine/triangle/square/saw oscillator, linear/exponential pitch sweep, ADSR envelope, gain, optional white or pink-colored noise, and a one-pole lowpass/highpass filter.

Default exports: sound.wav (mono signed 16-bit little-endian PCM) and sound.json (portable recipe and metadata). Optional OGG Vorbis output requires FFmpeg with libvorbis available.

Inspect reports WAV/OGG duration, channels, sample rate, peak/RMS dBFS, actual clipped samples and approximate dominant spectral bins. Recipe inspection also reports pre-limiter over-range and limiter engagement. These are objective diagnostics, not subjective listening QA.

Example recipe: ../examples/universal-studios/sfx/heavy-impact.json.

## Tool contract

| Tool | VFX | SFX |
|---|---|---|
| eval | Validate and simulate recipe; return project_id and frame summary | Validate and synthesize recipe; return project_id and audio metadata |
| inspect | Recipe or PNG dimensions/alpha | Recipe or WAV/OGG metrics |
| tx | checkpoint, rollback, commit, reset | checkpoint, rollback, commit, reset |
| export | Flipbook, JSON, four-view preview, optional adapter | WAV, JSON, optional OGG |

Existing preset CLIs remain backwards compatible. All engines consume the standard image/audio formats and portable JSON; integration adapters are optional conveniences, not guarantees of identical runtime behavior.

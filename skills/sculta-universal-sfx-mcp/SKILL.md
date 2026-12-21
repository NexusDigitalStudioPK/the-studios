---
name: sculta-universal-sfx-mcp
description: Author layered, engine-neutral procedural sound recipes and export PCM WAV or optional OGG with objective audio inspection metrics.
---

# Sculta Universal SFX MCP

Use the SFX MCP server for game sound effects. It exposes exactly four tools: eval, inspect, tx and export. JSON using schema sculta.sfx/1 is the portable source of truth.

## Connect

Install with Python 3.10+: python -m pip install .

    { "mcpServers": { "sculta-sfx": { "command": "sculta-sfx-mcp" } } }

Or run from source with python -m studios.sfx.mcp_server. To use one archive, run python scripts/build_universal_studios_zipapp.py then python dist/sculta-studios.pyz sfx.

## Recipe

Set duration, sampleRate, seed, masterVolume and 1–8 layers. Each layer supports sine/triangle/square/saw oscillators, linear/exponential frequency sweeps, ADSR envelopes, gain, optional white or pink-colored noise, and one-pole lowpass/highpass filters.

The standard-library synthesizer generates deterministic mono 16-bit PCM. Safety limits: 10 seconds and 480,000 samples. OGG encoding/inspection is optional and requires FFmpeg with Vorbis.

## Workflow

1. Call eval with recipe and retain project_id.
2. Inspect project_id for duration, sample rate, peak dBFS, limiter engagement and dominant spectral bins.
3. Create checkpoint before exploratory edits; use tx rollback or commit with checkpoint_id.
4. Export to a relative output_dir. Defaults: sound.wav and sound.json. Add ogg to formats when FFmpeg is available.
5. Inspect the exported audio path; audition it in context before shipping.

All filesystem paths are restricted to SCULTA_STUDIOS_OUTPUT (default ./sculta-output).

## Output honesty

Audio metrics are objective; they cannot determine whether a sound feels realistic or satisfying. PCM WAV is the portable lossless master. OGG is an optional runtime copy. This is procedural SFX, not recorded Foley, voice or music.

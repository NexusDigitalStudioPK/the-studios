# ROBLOX PRO DEV ↔ Sculta GitHub Production Workflow

This runbook defines how ROBLOX PRO DEV should use this repository as the source of truth for procedural 3D, VFX, SFX, and coordinated event assets.

## Source of truth

- Repository: `NexusDigitalStudioPK/sculta`
- Stable production interfaces: `studios.three_d.three_d_studio`, `studios.vfx.vfx_studio`, `studios.sfx.sfx_studio`, and `studios.creative_studio`.
- Do not replace these generators with chat-only prompts or duplicate implementations inside the desktop client.
- Pin the Git revision used for each production run and store it in the output manifest.

## Required workflow

1. Read the relevant studio README and agent skill before generating.
2. Check the installed Sculta CLI and Python environment. Do not silently substitute a mock generator.
3. Generate into the selected game repository, never into an ambiguous global folder.
4. Preserve editable source: `.sculta` source for geometry, event brief JSON, and generator parameters/seeds.
5. Generate and validate outputs:
   - 3D: GLB, PNG preview, SVG blueprint, and 3D manifest.
   - VFX: transparent RGBA flipbook PNG and effect manifest; Roblox Lua config when requested.
   - SFX: PCM WAV and synthesis metadata.
   - Combined event: geometry + ordered VFX layers + ordered SFX layers + SHA-256 manifest.
6. Run the relevant tests and verify files are non-empty, decodable, and within declared budgets.
7. Return preview/playback links in the desktop UI. Report missing CLI, missing asset upload, or engine-import steps honestly.
8. Record the Sculta commit SHA, generator version, seed, parameters, target engine, validation results, and output hashes.

## GitHub write policy

- Read from the default branch for stable releases.
- Make improvements on a feature branch named `roblox-pro-dev/<topic>`.
- Never force-push, rewrite history, or overwrite user assets.
- Keep each change focused and run targeted tests before opening a PR.
- Do not commit generated game assets unless the user explicitly chooses a destination repository and asks to version those assets. Prefer writing outputs to the selected game's working tree.
- Open a pull request for reviewed generator changes; do not auto-merge.
- If upstream has changed since the last sync, rebase/merge carefully and rerun tests rather than replacing files.

## Quality gates

### 3D
- strict Sculta evaluation succeeds;
- GLB parses and has non-zero geometry;
- preview and blueprint exist;
- dimensions, scale, pivots, named parts, collision intent, and LOD budgets are recorded.

### VFX
- PNG is RGBA with non-empty alpha;
- frame count, grid dimensions, FPS, blend mode, loop intent, and seed match the manifest;
- at least two seed variations are reviewed for hero effects;
- engine-specific configuration is a scaffold until imported and tested in Roblox Studio.

### SFX
- WAV is valid PCM with declared sample rate/bit depth;
- no clipping or unintended DC offset;
- duration and peak/RMS budgets are checked;
- the result is auditioned before shipping.

### Combined event
- all referenced assets exist;
- event timeline, trigger, attachment/pivot, and spatial intent are consistent;
- hashes match the final files;
- Roblox upload IDs remain explicit placeholders until uploaded by an authorized user.

## Zero-budget and token efficiency

- Prefer the repository's standard-library Python generators and local Rust CLI.
- Do not add paid APIs, subscriptions, cloud renderers, or paid assets.
- Read only the skill and research notes relevant to the current task; do not dump the entire skill library into every prompt.
- Inspect existing code and tests before writing. Patch the smallest surface that solves the issue.
- Reuse existing generators and adapters. Do not reimplement geometry, flipbook, or WAV synthesis in the Electron renderer.
- Summarize diffs and test output rather than pasting whole source files into model context.

## Continuous maintenance

A maintenance pass should check upstream Sculta changes, failing studio tests, generator regressions, output-format compatibility, Roblox Creator Hub changes, and newly relevant peer-reviewed research. Propose focused PRs with sources and tests. Never claim that a scheduled audit has changed code unless a commit or PR URL exists.

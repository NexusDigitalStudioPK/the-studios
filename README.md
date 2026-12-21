# THE STUDIOS

A standalone, $0-budget production toolkit migrated from the Roblox-relevant parts of [Sculta](https://github.com/NexusDigitalStudioPK/sculta). It contains three focused asset studios—3D, VFX and SFX—plus the unified event pipeline, review tools, agent skills, examples and quality checks.

## Studios

- **3D Studio** — geometry generation, GLB export, structural GLB inspection and Roblox import handoff.
- **VFX Studio** — transparent PNG flipbooks, engine-neutral manifests and Roblox UI ParticleEmitter2D Luau export.
- **SFX Studio** — deterministic PCM WAV synthesis and modern Roblox Audio API Luau export.
- **Creative Studio** — coordinates 3D, VFX and SFX outputs under a shared event ID and manifest.
- **Effects Pipeline + Review** — reusable event bundles, validation and closed-loop output review.

## Quick start

Python 3.10+ recommended. The VFX, SFX, exporter, review and validation code uses the Python standard library. The 3D generator can use the Sculta CLI when installed; without it, it preserves the source script and reports `source_only` rather than pretending a model was generated.

```bash
python -m studios.vfx.vfx_studio --help
python -m studios.sfx.sfx_studio --help
python -m studios.creative_studio --help
python -m unittest discover -s studios -t . -p "test_*.py" -v
python scripts/validate_skills.py
python scripts/validate_skill_behavior.py
```

Read [Studios guide](studios/README.md), [agent skills](skills/README.md), and [migration notes](docs/MIGRATION_FROM_SCULTA.md) before changing the pipeline.

## Project rules

- No paid dependencies, services or asset APIs are required by the migrated code.
- Keep generated/user assets separate from source; do not overwrite user assets.
- Preserve provenance when porting files from Sculta or its open PR branches.
- Treat Python tests, Roblox Studio import/runtime checks and target-device profiling as separate verification stages.
- Do not claim Roblox runtime compatibility solely from generated Luau or unit tests.

## Status

Migration complete on `main`. All 67 unit tests, `scripts/validate_skills.py` and `scripts/validate_skill_behavior.py` pass. The 3D generator can use the Sculta CLI when installed; without it, it preserves the source script and reports `source_only` rather than pretending a model was generated. Standalone decoupling (removing optional Sculta CLI integration) and Roblox Studio runtime verification remain follow-up work.


## Roblox specialist integration

THE STUDIOS includes a routed library of 23 Roblox specialists for 3D modeling/Blender/environment, VFX/sprites/review, SFX/cinematics and combined spell/dash/game-event presentation. Start at [the skill index](skills/README.md), [the specialist router](skills/STUDIO-ROUTER.md), and [the machine-readable registry](skills/studio-specialist-registry.json). The skills are wired to local 3D, VFX, SFX, Creative, Effects Pipeline and Review entry points; live Roblox Studio editing/import/publishing still requires a separate connected Studio session.


## Roblox specialist integration status

The 23-specialist integration is proposed in [PR #2](https://github.com/NexusDigitalStudioPK/the-studios/pull/2). Registry, template and router structure has been rechecked. The first CI run exposed a setuptools package-data TOML syntax issue, which has been fixed. A follow-up run got past TOML parsing but reported existing repo-wide Ruff diagnostics and integration/review fixture failures as described in [progress.md](progress.md). The three missing routes in the new registry were also fixed after that run; a fresh CI run for the latest head is not yet available. Roblox Studio runtime/import checks remain unperformed.

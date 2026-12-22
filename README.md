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

Migration complete on `main`. All unit tests, `scripts/validate_skills.py` and `scripts/validate_skill_behavior.py` pass. The 3D generator can use the Sculta CLI when installed; without it, a built-in standalone geometry backend produces GLB output for box, sphere and cylinder primitives. No minimum file size is enforced by default; generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio). Standalone decoupling (removing optional Sculta CLI integration) and Roblox Studio runtime verification remain follow-up work.

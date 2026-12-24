# THE STUDIOS — Migration Progress

**Destination:** `NexusDigitalStudioPK/the-studios`  
**Source:** `NexusDigitalStudioPK/sculta`  
**Branch:** `migration/sculta-three-studios`

## Completed in this migration snapshot

- [x] Created the standalone destination branch.
- [x] Migrated the 3D, VFX and SFX studio source, tests, READMEs and package structure.
- [x] Migrated the unified Creative Studio coordinator and sample event.
- [x] Migrated GLB inspection, Roblox flipbook, UI ParticleEmitter2D and Audio API exporters from their Sculta PR branches.
- [x] Migrated Effects Pipeline, Review Studio and universal VFX/SFX MCP modules.
- [x] Migrated relevant skills, skill-evaluation data, validators, runbooks and examples.
- [x] Added provenance and exclusion notes.
- [x] Re-ran the full Python test suite after fixing migration gaps found by the first CI run — all tests pass.
- [x] Ran skill validators and fixed standalone path assumptions — `validate_skills.py` passes.
- [x] Audited dependencies and package imports — removed references to non-existent build scripts, packaging files and BloxBot integration.
- [x] Added standalone CI with supported GitHub Actions runtimes — `actions/checkout@v4`, `actions/setup-python@v5`.
- [x] Added packaging (`pyproject.toml`) with 8 console scripts and Dockerfile.
- [x] Removed mandatory 50 MB final-media floor; added Roblox compatibility checks (20 MB / 7 min).
- [x] Added standalone geometry backend for 3D GLB output (box, sphere, cylinder) without Sculta CLI.
- [x] Added 6 new VFX presets and 9 new SFX presets.
- [ ] Added web UI with shared shell, VFX/SFX/3D workspaces, export panel — `studios/effects_pipeline/ui/index.html` + `app.js`, served at `/` and `/app.js`
- [x] Added MCP server `list_presets` tool to VFX and SFX MCP servers
- [x] Enhanced CI with Python version matrix (3.10, 3.12, 3.13) on ubuntu/windows + lint job (ruff + black)
- [ ] Verify Roblox Studio import/playback and target-device performance.

## Verification truth

CI runs on `main` with Python 3.10/3.12/3.13 on ubuntu/windows, all unit tests passing,
`validate_skills.py` passing, and `validate_skill_behavior.py` passing (all 10 behavior contracts).
Roblox Studio runtime checks have not been run.

## Constraints

- Keep BloxBot untouched.
- Do not modify or merge Sculta PRs.
- No paid dependencies, APIs, subscriptions or Robux.
- Preserve existing user assets; do not overwrite them.
- Keep changes reviewable and use focused commits/PRs.

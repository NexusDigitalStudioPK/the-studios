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
- [x] Re-ran the full Python test suite after fixing migration gaps found by the first CI run — all 67 tests pass.
- [x] Ran skill validators and fixed standalone path assumptions — `validate_skills.py` passes.
- [x] Audited dependencies and package imports — removed references to non-existent build scripts, packaging files and BloxBot integration.
- [x] Added standalone CI with supported GitHub Actions runtimes — `actions/checkout@v4`, `actions/setup-python@v5`.
- [ ] Verify Roblox Studio import/playback and target-device performance.
- [ ] Replace optional Sculta CLI dependency with a standalone geometry backend for 3D GLB output.

## Verification truth

The files have been copied into the destination Git tree. The first GitHub Actions run exposed three migration issues (a missing SFX duration-compatibility constant, missing event template catalog files, and an f-string escaping bug in the review tool). The compatibility constant, all 37 template/catalog files, and the escaping issue have been patched. CI now runs cleanly on `main` with all 67 Python tests, `validate_skills.py` and `validate_skill_behavior.py` passing. Roblox Studio runtime checks have not been run.

## Constraints

- Keep BloxBot untouched.
- Do not modify or merge Sculta PRs.
- No paid dependencies, APIs, subscriptions or Robux.
- Preserve existing user assets; do not overwrite them.
- Keep changes reviewable and use focused commits/PRs.

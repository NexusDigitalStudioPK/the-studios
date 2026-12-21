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
- [ ] Run the full Python test suite in the destination repository.
- [ ] Run skill validators and fix any standalone path assumptions.
- [ ] Audit dependencies and package imports.
- [ ] Add standalone CI with supported GitHub Actions runtimes.
- [ ] Verify Roblox Studio import/playback and target-device performance.

## Verification truth

The files have been copied into the destination Git tree. Tests and Roblox Studio runtime checks have **not** been run as part of this migration step. No test pass or runtime compatibility is claimed.

## Constraints

- Keep BloxBot untouched.
- Do not modify or merge Sculta PRs.
- No paid dependencies, APIs, subscriptions or Robux.
- Preserve existing user assets; do not overwrite them.
- Keep changes reviewable and use focused commits/PRs.

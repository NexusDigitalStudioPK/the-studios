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


## Roblox 3D / VFX / SFX specialist integration (feature branch)

**Branch:** `feat/roblox-art-studios-specialist-integration`  
**Companion source:** `NexusDigitalStudioPK/roblox-studio-pro-skills`

### Implemented in this branch

- [x] Added 23 Roblox production specialists under `skills/roblox-*/SKILL.md`, spanning 3D modeling/Blender/rigs/characters, terrain/procedural environment/lighting, layered VFX/sprites/VFX QA, SFX/audio/cinematics, boss/chest/cutscene, spellcraft and dash feel.
- [x] Added `skills/studio-specialist-registry.json` (23 specialists) and `skills/STUDIO-ROUTER.md`; linked the new skill families from the library index.
- [x] Added the common `skills/AGENT_EXECUTION_CONTRACT.md`, Roblox research references and 20+ practical templates.
- [x] Added Roblox VFX runtime starter examples, selected-object Blender export/rig examples, a katana blockout helper, a chest rig helper, and the deterministic foliage scatter planner.
- [x] Added a bounded client-only dash presentation helper: afterimage cap + optional FOV pulse. It does not control movement.
- [x] Added a registry test and 92 positive/negative routing cases across 23 specialists; expanded the behavior contracts.
- [x] Updated 3D/VFX/SFX runbooks and root/skills README routes.
- [ ] Run fresh branch CI after these changes and fix any validator/test failures.
- [ ] Verify helpers in Blender and a separate Roblox test place; no live Studio import, playtest or publication has been performed.

### Capability truth

- The 3D standalone backend still outputs only a primitive placeholder when Sculta CLI is unavailable; the Blender scripts are optional starter operations, not a native high-poly kernel.
- The environment scatter helper only returns candidate placements using a supplied surface sampler; it does not sculpt terrain or place/clone objects.
- VFX examples are runtime handoff snippets; the VFX generator remains a CPU flipbook/recipe tool, not a native GPU particle simulation.
- Short generated SFX cannot meet the 50 MB final-media rule with the current 20-second limit. Creative Studio rejects short SFX bundles before writing partial assets. Do not pad media.
- Spell/dash skills document the gameplay handoff; THE STUDIOS helpers do not change hitboxes, damage, velocity, cooldowns, live places or Roblox publishing.


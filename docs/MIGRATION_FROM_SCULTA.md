# Migration from Sculta

## Source snapshot

- Source repository: `NexusDigitalStudioPK/sculta`
- Source main snapshot: `c98007c59936568fe51fb860d0155573ef548593`
- Destination: `NexusDigitalStudioPK/the-studios`
- Destination branch: `migration/sculta-three-studios`

## What was migrated

- The 3D, VFX and SFX studio implementations, their tests, READMEs and package initializers.
- The unified Creative Studio coordinator and event example.
- The GLB structural inspector and Roblox handoff note from Sculta PR #12.
- The Roblox flipbook compatibility implementation from PR #6.
- The Roblox UI ParticleEmitter2D exporter and tests from PR #9.
- The modern Roblox Audio API exporter and tests from PR #10.
- Roblox skill updates and Creative Studio validation from PRs #8, #11 and #12.
- Effects Pipeline, Review Studio, MCP servers, universal VFX/SFX modules, 34 JSON event templates plus the catalog and package files (37 files total) and sample bundles from PRs #2, #3 and #4.
- Skills, skill-evaluation cases and quality validators from PR #7.
- Relevant agent runbooks, workflow notes and examples.

Files were copied into their matching paths to preserve the original package layout and relative references. Sculta's source repository and its PRs were not modified.

## Deliberate exclusions

- BloxBot integration files and its repository were not copied or changed.
- Sculta's manufacturing/3D-printing research RAG corpus and SQLite database were excluded because they are not Roblox/game-development research.
- Unrelated Rust kernel, CAD/print assets, release tooling and application code were excluded.
- No source PR was merged as part of this migration. Selected files were copied from their recorded PR branch heads; this does not imply those PRs were accepted upstream.

## Important compatibility notes

- Some module names, documentation and skill identifiers still say `Sculta`; they are preserved for compatibility and traceability.
- The 3D generator can call the Sculta CLI. This repository does not yet contain a standalone replacement geometry kernel.
- Roblox Luau exporters do not upload assets or grant asset permissions.
- Unit tests do not replace manual Roblox Studio import, playback, permission and device-performance checks.
- The migrated CI and dependencies need a standalone verification pass before the first release.

## Provenance map

- Sculta main: core `studios/three_d`, `studios/vfx`, `studios/sfx`, skills and agent docs.
- PR #2: shared effects pipeline, review studio, studio MCP infrastructure, templates and examples.
- PR #3: closed-loop VFX/SFX review updates.
- PR #4: universal VFX/SFX MCP tools and skills.
- PR #5: GitHub workflow guide (archived under `docs/archive`).
- PR #6: Roblox flipbook compatibility.
- PR #7: skill quality validators and evaluation cases.
- PR #8: Roblox event configuration validation.
- PR #9: Roblox UI ParticleEmitter2D export.
- PR #10: Roblox modular Audio API export.
- PR #11: Roblox audio/VFX skill integration.
- PR #12: GLB inspection quality gate.
- PR #13: prior progress handoff (archived under `docs/archive`).

## Next verification steps

1. Run all Python studio tests in this repository.
2. Run both skill validators and resolve any path/metadata issues.
3. Audit imports for hidden Sculta-root dependencies.
4. Replace or adapt CI for this standalone repository, including current GitHub Actions runtime versions.
5. Verify generated GLB import, UI particles and modular audio graph in Roblox Studio.

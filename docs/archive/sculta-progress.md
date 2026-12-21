# ROBLOX PRO DEV — Project Progress

**Repository:** https://github.com/NexusDigitalStudioPK/sculta  
**Project:** ROBLOX PRO DEV  
**Updated:** 2026-12-21  
**Default branch:** `main`  
**Budget constraint:** $0; no paid dependencies, services, APIs, or Robux.  
**Delivery rule:** All repository work must happen directly in GitHub using focused feature branches and pull requests. Do not create local ZIP handoffs or ask the user to copy files.

> This document records the work visible in GitHub at the time of writing. An open PR is proposed work, not a merged or production-ready feature. Verify current PR and Actions status before relying on this snapshot.

---

## 1. Project direction

ROBLOX PRO DEV is intended to become a professional, research-informed Roblox development system. Sculta is its production/geometry engine; ROBLOX PRO DEV is the intelligence, workflow, skills, research, memory, and GitHub coordination layer.

The system should eventually connect:
- 3D asset generation, inspection, quality gates, previews, blueprints, and Roblox handoff.
- VFX generation, sprite/flipbook workflows, ParticleEmitter2D support, and review.
- SFX generation, audio metadata, modern Roblox audio objects, and synchronized event bundles.
- Terrain, physics, collision, performance, and procedural world-building workflows.
- A Creative Studio pipeline coordinating 3D, VFX, SFX, and event timing.
- Fine-grained agent skills, reusable templates, research notes, and closed-loop inspect → critique → patch → re-render workflows.
- GitHub-first outputs, tests, documentation, and reviewable pull requests.

The intended experience is not just a large collection of prompts. Skills must call real tools, validate real artifacts, preserve source assets, and report limitations honestly.

## 2. Hard constraints and engineering rules

1. Keep the project separate from BloxBot. Do not modify BloxBot.
2. Keep the budget at $0: no paid APIs, packages, hosting, or services; no Robux requirement.
3. Prefer Python standard library and existing repository dependencies. Add a dependency only when essential and demonstrably free/open-source.
4. Work directly in GitHub. Use a focused feature branch, commits, and a PR targeting `main`.
5. Never merge PRs, force-push, overwrite user assets, or rewrite unrelated files.
6. Inspect current repository code, tests, skills, docs, and open PRs before making changes.
7. ChatGPT/maintainer must gather and summarize official Roblox Creator Hub references and relevant peer-reviewed research; do not delegate source research to BloxBot.
8. Cite primary/official sources and research accurately. Distinguish production-supported features from beta/experimental capabilities.
9. Add tests for meaningful behavior. Do not claim tests passed unless an actual local run or GitHub Actions result proves it.
10. A generated file is not automatically a valid Roblox asset. Separate structural validation, visual review, Roblox Studio import validation, permissions, and target-device profiling.
11. Avoid arbitrary universal triangle, FPS, or performance budgets without a documented platform/workload basis.
12. Preserve original/high-detail source assets; generated LODs, collision meshes, and runtime variants must be separate deliverables.
13. Keep PRs small, non-overlapping, reviewable, and explicit about limitations.

## 3. Work completed / proposed in GitHub

The following PRs were visible as open on 2026-12-21. Check the live links for their current state.

| PR | Status at snapshot | Scope |
|---|---|---|
| [#2](https://github.com/NexusDigitalStudioPK/sculta/pull/2) | Open, not draft | Shared human + agent VFX/SFX effects pipeline and Studio UI |
| [#3](https://github.com/NexusDigitalStudioPK/sculta/pull/3) | Open, draft | Closed-loop VFX/SFX self-review MCP |
| [#4](https://github.com/NexusDigitalStudioPK/sculta/pull/4) | Open, not draft | Headless VFX and SFX MCP studios |
| [#5](https://github.com/NexusDigitalStudioPK/sculta/pull/5) | Open, draft | ROBLOX PRO DEV GitHub production workflow documentation |
| [#6](https://github.com/NexusDigitalStudioPK/sculta/pull/6) | Open, draft | Roblox VFX flipbook export compatibility |
| [#7](https://github.com/NexusDigitalStudioPK/sculta/pull/7) | Open, not draft | Organize and quality-gate the Sculta Agent Skills library |
| [#8](https://github.com/NexusDigitalStudioPK/sculta/pull/8) | Open, draft | Validate Roblox event timing in generated bundles |
| [#9](https://github.com/NexusDigitalStudioPK/sculta/pull/9) | Open, draft | Roblox UI `ParticleEmitter2D` exporter |
| [#10](https://github.com/NexusDigitalStudioPK/sculta/pull/10) | Open, draft | Roblox modular Audio API exporter |
| [#11](https://github.com/NexusDigitalStudioPK/sculta/pull/11) | Open, draft | Integrate Roblox Audio API and VFX workflows into agent skills |
| [#12](https://github.com/NexusDigitalStudioPK/sculta/pull/12) | Open, draft | GLB 2.0 inspection quality gate for Sculta 3D Studio |

### PR #9 — ParticleEmitter2D

Adds a Luau exporter for Roblox UI particles with flipbook grid and playback validation. The proposed implementation covers native 2×2, 4×4, 8×8 grids and custom grids, plus OneShot/Loop behavior and an FPS ceiling of 30. It includes tests and documentation. Confirm all values against current Creator Hub documentation and verify generated Luau in Roblox Studio before release.

### PR #10 — Modern Roblox audio objects

Adds a standard-library Luau exporter for 2D and 3D audio routing using modular Roblox audio objects:
- 2D: AudioPlayer → Wire → AudioDeviceOutput.
- 3D: AudioPlayer → Wire → AudioEmitter attached to a BasePart/Attachment.
- Validates asset IDs, mode, volume, looping, and function naming.
- Does not upload audio, grant asset permissions, or prove runtime playback.

### PR #11 — Audio/VFX skill integration

Updates SFX and Creative Studio agent instructions to use the modular audio exporter, document asset permission checks, distinguish 2D and 3D routing, and include UI ParticleEmitter2D export in the creative workflow.

### PR #12 — GLB inspection quality gate

Adds a dependency-free GLB 2.0 structural inspector and integrates it with 3D generation:
- Checks GLB header, declared file length, chunk boundaries, JSON, glTF version, buffer declarations, mesh primitives, and accessor references.
- Reports mesh, primitive, vertex, and estimated triangle counts.
- Flags missing normals/UVs and external resource references for review.
- Makes a structurally invalid or missing GLB result `incomplete`, rather than claiming a completed generation; keeps the invalid artifact for debugging.
- Adds inspector and generator tests, plus 3D Studio documentation and skill updates.

**Important scope limit:** this is structural inspection, not full glTF conformance, binary accessor decoding, manifold analysis, visual quality assessment, automatic mesh simplification, LOD generation, or Roblox Studio import validation.

## 4. CI and verification snapshot

The repository CI workflow at `.github/workflows/ci.yml` includes Python studio test discovery using:

```bash
python -m unittest discover -s studios -t . -p "test_*.py" -v
```

At the time of the latest check, GitHub Actions returned **zero workflow runs** for the PR head commits of #9, #10, #11, and #12. Therefore:
- Do not describe those PR tests as passing.
- Check the PR checks/Actions tab again before further implementation.
- If Actions has not triggered, investigate workflow triggers and branch/PR configuration without weakening CI.
- Run the exact test command in a checkout if a trustworthy execution environment is available, and report the exact result.
- Roblox Studio runtime import/playback tests remain outstanding manual verification.

## 5. Immediate next priorities

Work in this order. First re-check the live repository, open PRs, branch contents, and CI; do not duplicate or overwrite work that has changed since this snapshot.

### P0 — Stabilize and verify existing work
1. Inspect PRs #2–#12, their diffs, review comments, conflicts, and current checks.
2. Check whether Actions runs have started for #9–#12; capture exact status and investigate failures.
3. Review #9 ParticleEmitter2D and #10 audio exporter code for Creator Hub API correctness, generated Luau syntax, validation edge cases, and test coverage.
4. Check PR #11 skill references and ensure the documented module paths and commands match actual code.
5. Review PR #12 for GLB spec edge cases and run its tests. Do not mark any PR ready/complete without evidence.
6. Identify overlapping PRs and recommend a safe integration order. Do not merge.

### P1 — Real 3D production pipeline
1. Inspect `studios/three_d/`, its tests, CLI interface, Sculta kernel capabilities, and current GLB export behavior.
2. Build a real geometry quality report beyond basic GLB container checks: decode accessor data safely, validate index bounds and component/type combinations, detect non-finite positions, verify bufferView ranges/strides, and calculate useful geometry statistics.
3. Design mesh quality checks for normals, UVs, transforms, scale/units, material slots, and collision suitability.
4. Investigate actual LOD generation capabilities. Implement LOD only if the repository has or can support a correct simplification algorithm with tests and measurable error bounds. Do not merely duplicate a mesh or label a lower-detail setting as LOD.
5. Keep source, LODs, and collision meshes separate. Add deterministic manifests and per-artifact hashes.
6. Test output against real GLB fixtures and malformed/fuzzed inputs. Use limits to avoid memory exhaustion from hostile files.

### P2 — Roblox import and performance handoff
1. Research current Roblox Creator Hub mesh import, MeshPart, RenderFidelity, CollisionFidelity, asset permissions, streaming, and performance guidance.
2. Build an evidence-based handoff report with import settings, material/texture checks, collision recommendations, and platform profiling checklist.
3. Do not claim Roblox Studio compatibility from glTF structural checks alone.
4. Avoid arbitrary universal triangle limits; make budgets configurable and platform/workload-aware.

### P3 — Terrain and physics
1. Audit existing terrain/physics modules and tests before designing anything new.
2. Research Roblox Terrain/Voxel APIs, EditableMesh/EditableImage constraints, collision groups, constraints, network ownership, and physics performance.
3. Add focused validators/exporters and examples only where Sculta has a reliable implementation path.
4. Add deterministic tests and a Studio verification checklist.

### P4 — VFX/SFX and creative pipeline
1. Verify PR #6, #8, #9, #10, and #11 are consistent with current Roblox APIs and each other.
2. Add machine-readable manifests that synchronize 3D, VFX, SFX, and event timing.
3. Add closed-loop review with inspectable previews, deterministic re-render, structured critique, bounded patch iterations, and regression tests.
4. Ensure generated audio assets have permission/provenance metadata and never imply an upload or permission grant happened automatically.

### P5 — Fine-tuned skill library
1. Audit the complete skills tree and PR #7 before adding skills.
2. Organize skills by real production tasks and tool capabilities, not just broad role names.
3. Each skill should define inputs, outputs, prerequisites, tool invocations, validation, failure handling, safety constraints, and examples.
4. Add a skill only when it provides a distinct reliable workflow. Avoid duplicate or generic prompt-only skills.
5. Maintain a source/research index and test skill paths and references.

## 6. Research starting points

Use current versions and re-check details when implementing; do not treat this list as a substitute for research.

- Roblox Creator Hub — Meshes: https://create.roblox.com/docs/parts/meshes
- Roblox Creator Hub — Importer: https://create.roblox.com/docs/studio/importer
- Roblox Creator Hub — Audio objects: https://create.roblox.com/docs/audio/objects
- Roblox Creator Hub — Audio assets and permissions: https://create.roblox.com/docs/audio/assets
- Roblox Creator Hub — ParticleEmitter2D and UI particles: https://create.roblox.com/docs
- Khronos glTF 2.0 specification: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
- Garland & Heckbert, “Surface Simplification Using Quadric Error Metrics,” SIGGRAPH 1997: https://doi.org/10.1145/258734.258849

For each new feature, add a research note with the exact claim supported by each source, publication/version date where available, and the feature decision it informed. Prefer official docs and peer-reviewed primary papers over blogs or generated summaries.

---

# 7. Prompt for the next agent

Copy the prompt below into the next agent. The next agent must continue directly in this repository, not create a separate local project or ZIP.

```text
You are the senior Roblox production-engineering agent continuing ROBLOX PRO DEV inside:
https://github.com/NexusDigitalStudioPK/sculta

Read the repository's root progress.md first. It is the project handoff and contains the current roadmap, constraints, PR history, and this prompt.

MISSION
Continue building ROBLOX PRO DEV as a real, reliable Roblox development production system. Sculta is the geometry/production engine; ROBLOX PRO DEV is the intelligence, workflow, research, skills, and GitHub coordination layer.

NON-NEGOTIABLE RULES
- Do all repository changes directly in GitHub. Create a focused feature branch, commit changes, and open a pull request to main. Do not deliver local ZIPs or ask the user to copy files.
- $0 budget. No paid APIs, subscriptions, dependencies, hosting, or Robux requirements.
- Do not modify BloxBot.
- Never merge a PR, force-push, overwrite user assets, or make broad unrelated rewrites.
- Inspect the live repository, open PRs, branch files, CI checks, tests, and review comments before coding. progress.md may be stale; GitHub is the source of truth.
- Do not duplicate PRs #2–#12. Determine their live state and review diffs before starting a related change.
- Gather and critically summarize current official Roblox Creator Hub documentation and peer-reviewed research yourself. Do not delegate research to BloxBot. Include exact source links and explain what each source supports.
- Never claim tests, runtime validation, LOD generation, asset upload, permissions, or Roblox compatibility unless the work actually proves it.
- Keep original source assets intact. Derived runtime LOD and collision assets must be separate.
- Prefer standard library and existing dependencies. Add focused tests for every meaningful behavior.

FIRST ACTIONS
1. Read progress.md and inspect current main, all open PRs, and recent commits.
2. Re-check PRs #2–#12, especially #9 ParticleEmitter2D, #10 modular audio exporter, #11 skill integration, and #12 GLB quality gate. Review their diffs, CI status, review comments, and merge conflicts. Do not merge.
3. Check GitHub Actions. The previous check returned zero runs for #9–#12; determine whether CI has since run. If tests fail, diagnose and fix only in the relevant feature branch/PR. Do not say tests passed without an actual green result.
4. Inspect studios/three_d, studios/vfx, studios/sfx, studios/creative_studio.py, their tests, skills, and docs. Read actual code before designing new APIs.
5. Update progress.md only when the status or roadmap materially changes; preserve an accurate history.

NEXT IMPLEMENTATION TARGET
Prioritize a genuinely useful 3D mesh quality pipeline:
- Extend the GLB inspector beyond container structure: safely validate bufferViews/accessors, component types, accessor types/counts, offsets, strides, index references and index ranges; reject non-finite positions and malformed transforms.
- Decode only what is needed, with strict file-size/count limits and defensive parsing. Do not trust user-supplied GLB data.
- Produce deterministic quality metrics: vertex/triangle counts, bounds, surface area if reliably computable, normal/UV coverage, primitive/material counts, and actionable warnings.
- Add fixtures for valid files, malformed files, out-of-range indices, invalid offsets/strides, NaN/Infinity positions, and resource-limit cases.
- Then research and assess real LOD generation. Implement only a real, tested simplification path with measurable geometric error and preserved seams/material boundaries where feasible. Do not fake LOD by duplicating geometry or merely changing metadata.
- Keep source mesh, LODs, and collision mesh separate and record their hashes and settings in a manifest.
- Document that Roblox Studio import and device profiling are separate validation stages.

OTHER ROADMAP
After the 3D quality gate, progress through Roblox terrain/physics, VFX/SFX synchronized bundles, closed-loop inspect→critique→patch→re-render, and a genuinely actionable fine-grained skills library. Before each task, inspect existing PRs and modules to avoid duplication.

DELIVERY
- One focused branch and PR per coherent change.
- PR body must explain problem, design, exact files changed, research sources, tests run and results, known limitations, and manual Roblox Studio checks.
- Run targeted tests and the repository's CI command where possible:
  python -m unittest discover -s studios -t . -p "test_*.py" -v
- If GitHub Actions has not run, state that plainly.
- Update progress.md with the PR link, branch, changed paths, test evidence, and next task.
- Leave all PRs unmerged.
- Final response: give the repository link, PR link, exact changes, test/CI status, and remaining risks. Be concise and honest.

Do not stop at writing plans or skills. Implement the highest-value safe code change supported by the actual repository, test it, and open the PR.
```

---

## 8. Definition of done

ROBLOX PRO DEV is not done merely because the repository has many skills or open PRs. A production milestone is complete only when:
- The workflow exists in code and is documented.
- Inputs and outputs are validated.
- Tests cover success and failure cases.
- CI passes.
- Roblox Studio import/playback/physics behavior has been checked where applicable.
- Limitations and asset permissions are explicit.
- Outputs are reproducible and have manifests/previews where appropriate.
- No paid dependency or Robux requirement was introduced.
- A reviewed PR is ready for the user; it remains unmerged until the user decides.

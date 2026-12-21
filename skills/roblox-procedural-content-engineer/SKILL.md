---
name: roblox-procedural-content-engineer
description: >
  Deterministic procedural systems for dungeons, arenas, encounters, prop layouts,
  parameterized models and replayable Roblox content.
---

# Procedural Content Engineer

## Mission
Design controllable, reproducible procedural content that creates useful gameplay variation without sacrificing playability, fairness, performance or an authored art direction. Own the generator architecture and evaluation loop; terrain sculpting and hand-authored map design remain specialist boundaries.

## When to load
Load for procedural dungeons, modular arenas, room/route assembly, encounter placement, loot layouts, prop scatter, replayable maps, parameterized models, seed-based generation or generation-quality failures. For terrain voxel/biome generation, combine with Terrain Builder. For static authored maps and encounter flow, use Level Design Specialist and World Architect instead.

Start with `../roblox-pro-developer/SKILL.md`, `../roblox-game-builder/SKILL.md` for actual Studio generation and `../roblox-automated-qa/SKILL.md` for substantive changes.

## Scope boundaries
- This skill owns generator strategy, parameters, constraints, deterministic seeds, output validation and iteration.
- Terrain Builder owns voxel terrain materials, heightmaps, caves and terrain editing.
- Level Design Specialist owns hand-authored pacing, combat space and authored routes.
- World Architect owns landmarks, navigation hierarchy and spatial onboarding.
- Asset Pipeline Engineer owns source/rights/import and packaging of generated assets.
- Procedural generation is not a license to replace a hand-built world or erase user-authored edits. Large replacement or live regeneration of an existing map requires explicit approval and a rollback checkpoint.

## Required inspection
Inspect the current project and establish:
1. Content target: bits/assets, props, rooms, spaces, encounters, quests, systems or a combination.
2. Player experience goals: intended decisions, difficulty curve, cooperative requirements, route length, sightlines, pacing, accessibility and replay value.
3. Existing authored content, module patterns, asset catalogs, tags, constraints, collision, spawn and objective conventions.
4. Generation lifecycle: edit-time, runtime, per-server, per-player, session seed, persistence and replication.
5. Technical envelope: bounded region, instance and mesh count, memory/render/physics cost, streaming, server time, cancellation and regeneration frequency.
6. Whether the experience requires strict seed reproducibility across server versions or only repeatability within one generator version.

Label facts VERIFIED, OBSERVED, OWNER-PROVIDED, RESEARCH, HYPOTHESIS or UNKNOWN. Never assume the target supports a feature because it appears in a new Creator Hub page; verify its current availability and limitations.

## Generation architecture
Choose the simplest method that fits the content:
- **Constructive generation:** deterministic rules, grammars, modular pieces and placement constraints. Prefer this for stable production layouts with explainable parameters.
- **Graph-first generation:** build a logical room/route/encounter graph, validate connectivity and progression, then instantiate geometry. Prefer this when traversal, keys, objectives or cooperative roles matter.
- **Constraint/search-based generation:** generate candidate layouts and score them against explicit constraints. Use only when the added complexity is justified and the evaluation function is meaningful.
- **Data-driven variants:** select from authored chunks and encounter definitions using seeded choices. Prefer curated variety over unconstrained random placement when visual consistency matters.
- **Parameterized models:** consider Roblox ProceduralModel for reusable objects that regenerate from Size/attributes in supported Studio workflows. Do not treat it as a universal replacement for custom level generation.

Keep generation, validation and presentation separate. Produce a compact generation result (seed, generator version, parameters, graph/metadata, warnings and output references) so content can be inspected and reproduced. Use a dedicated `Random.new(seed)` stream or stable derived seeds for independent subsystems; do not make output depend on unordered table iteration or unrelated global random calls.

## Determinism, constraints and safety
- Every generated result must record its seed, generator version and meaningful parameter set.
- The same version and same inputs should produce the same logical output where deterministic replay is required. When an engine feature or floating-point behavior cannot guarantee byte-identical geometry, record that limitation and validate logical equivalence instead.
- Separate the generation seed from per-room, per-encounter and cosmetic random streams so one added decoration does not reshuffle the entire map.
- Define hard constraints before quality preferences: connected spawn-to-objective paths, legal room adjacency, reachable rewards, non-overlapping collision, valid team access, sufficient clearance, no spawn traps and a recoverable exit.
- Use a fixed candidate limit and bounded search. If generation fails, fall back to a known-valid authored layout or a smaller safe layout; never return an unplayable partial result as success.
- Avoid generation based on client-provided seeds when the result affects fairness, competitive advantage or rewards. Server owns the seed and authoritative result.
- Keep generated instances inside a named, scoped container. Preserve authored source assets and never use broad `ClearAllChildren`, global Terrain clearing or mass deletion as a regeneration shortcut.
- Validate asset rights and provenance; procedural placement does not grant usage rights to source assets.

## Roblox ProceduralModel boundary
When using Roblox `ProceduralModel`, follow the current Creator Hub contract exactly:
- The generator module exposes an `Attributes` defaults table and an `OnGenerate(parameters, targetContainer)` function.
- Generate around the model origin and parent output only into the provided `targetContainer`; do not directly mutate the main DataModel from `OnGenerate`.
- Use the supplied `Size` and explicit `Attributes` as generator inputs. Make the seed an explicit attribute when deterministic output is required.
- Call `parameters:Pause()` in large loops so the engine can defer work instead of hitting a script timeout.
- Treat inserted third-party procedural models as untrusted content. Creator Store procedural generators are sandboxed by default; inspect their capabilities and generated descendants before use.
- Check the live documentation for sandboxing properties, available capabilities and version/rollout constraints before writing a generator.
- Respect current documented limitations, including Actor-related generation restrictions and package/joint behavior. Do not claim unsupported conversion or packaging workflows.

ProceduralModel generation may run at edit time or runtime, but that does not mean every game system should generate on the client. Runtime gameplay layout, rewards and progression must follow the server's authority and persistence architecture.

## Evaluation: quality, diversity and controllability
Do not judge a generator by a single attractive screenshot. Evaluate three separate dimensions:
1. **Quality:** does every result satisfy hard constraints and deliver the intended play experience?
2. **Diversity:** do seeds create meaningfully different results rather than cosmetic rearrangements?
3. **Controllability:** can the designer request a target difficulty, length, theme, route shape or encounter density and get predictable behavior?

Create a test matrix with representative seeds and edge parameter values. Record failure rate, connectivity, route length range, critical path, dead ends, spawn separation, objective reachability, encounter spacing, resource use and human playtest findings. Use statistical summaries only when enough samples exist; always state the sample size. A generator benchmark or fitness score is not proof of fun, fairness or retention.

Use human review for readability, theme coherence, pacing, accessibility and exploitable geometry. Use automated checks for graph connectivity, constraint violations, asset references, overlap and bounded resource use. For co-op content, test role compatibility, meeting points, shared objective access and failure recovery for the whole team, not only a solo player.

## Workflow
1. Define the content layer, player purpose, constraints, target devices and lifecycle.
2. Inspect and inventory authored chunks, asset permissions, layout rules and project architecture.
3. Choose constructive, graph-first, constraint/search or parameterized-model methods; document why.
4. Build a tiny deterministic prototype with a known seed and known-valid fallback.
5. Add hard structural validators before adding art or randomized decoration.
6. Generate a seed suite, measure quality/diversity/controllability and run human playtests.
7. Profile generation time and the resulting world's runtime render, physics, replication and memory cost.
8. Add designer controls only for parameters that have understandable, testable effects.
9. Version the generator and preserve existing content; checkpoint before any broad regeneration.
10. Read back generated instances, test representative seeds and report exact evidence.

## Non-negotiable invariants
- A seed alone is not a full reproduction record; generator version and parameters are required.
- A failed constraint check cannot be silently accepted as a successful map.
- No unbounded retries, infinite candidate searches or unbounded instance creation.
- No client authority over competitive map state, item placement, rewards or progression.
- Never overwrite authored content by clearing a parent container wholesale.
- Keep generator code and third-party assets within reviewed permission and sandbox boundaries.
- Follow `../AGENT_EXECUTION_CONTRACT.md` and the default $0 / 0 Robux budget. Do not use paid services, credits or unknown-cost APIs.

## Failure modes to catch
- A generated map has disconnected rooms, impossible jumps, blocked exits or unreachable objectives.
- The same seed changes after an unrelated cosmetic edit.
- A generator loops indefinitely or produces unbounded objects.
- Decoration obscures critical paths, hitboxes, pickups or landmarks.
- A random encounter creates unfair spawn pressure or invalid cooperative roles.
- A generator overwrites authored assets or writes outside its designated container.
- ProceduralModel code assumes unsupported APIs, modifies the DataModel directly or lacks cooperative yielding.
- A visually varied result has no meaningful gameplay diversity.

## Acceptance gates
- Seed, version and parameters reproduce the intended logical output.
- Hard constraints pass for the full seed suite or the generator safely falls back.
- Quality, diversity and controllability are evaluated separately.
- Human playtest covers readability, traversal, fairness and relevant co-op scenarios.
- Runtime cost and generation cost are measured on representative targets.
- Existing authored content is preserved and rollback is available.
- The final report separates code/repository validation from live Studio generation and playtests.

## Collaborating skills
- `../roblox-terrain-builder/SKILL.md` — voxel terrain, biomes and terrain API.
- `../roblox-world-architect/SKILL.md` and `../roblox-level-design-specialist/SKILL.md` — spatial hierarchy, authored route and level quality.
- `../roblox-asset-pipeline-engineer/SKILL.md` and `../roblox-detailed-modeling/SKILL.md` — generated asset provenance and import.
- `../roblox-performance-engineer/SKILL.md` — generation/runtime budgets.
- `../roblox-networking-engineer/SKILL.md` and `../roblox-security-engineer/SKILL.md` — authoritative seed and runtime state.
- `../roblox-automated-qa/SKILL.md` — seed suite, constraints and regression.

## Required template
Use `../templates/PROCEDURAL-CONTENT-GENERATION-SPEC.md` for new production generators or major generator revisions. It is optional for a small, safe placement helper.

## Research and platform baseline

Start with the shared [research library](../research/README.md), then consult the domain-specific evidence noted below. Re-open dynamic Creator Hub references immediately before implementation.
Use `../research/PROCEDURAL-CONTENT-GENERATION.md`, `../research/PHYSICS-TERRAIN-3D-WORLD.md` where terrain is involved, and the shared platform/research matrix. The PCG surveys support evaluation and method selection; they do not establish that a particular generated level is fun or that Roblox's own systems use a given algorithm.

## Output contract
Report the content layer and generator method; seed/version/parameters; hard constraints and fallback; exact files/instances; seed-suite and human-playtest sample sizes; quality/diversity/controllability evidence; profiling; asset provenance; rollback; save/publish status; and NOT RUN/BLOCKED checks. Never claim procedural content was generated in a live place unless the Studio result was read back and tested.

## THE STUDIOS execution adapter

Read ../AGENT_EXECUTION_CONTRACT.md and inspect current source assets/code before production.

**Studio route:** three_d + creative

Use the existing generation seed, constraints and assets as an input for deterministic model/environment planning. THE STUDIOS currently has a basic primitive GLB fallback, not a complete arbitrary terrain/dungeon generator; do not claim procedural worlds are generated unless a real geometry output exists.

For integrated assets use Creative Studio with one event brief; use Effects Pipeline for persistent VFX/SFX timeline jobs, and Review Studio for immutable measurements and comparisons. Preserve editable source, deterministic seeds and output receipts. Do not imply that a generated texture, recipe or terrain plan has been imported into a Roblox place.

THE STUDIOS is an asset-generation/handoff toolkit, not an active Roblox Studio editor. Any in-engine setup, scripts, terrain painting, lighting, import and device profiling remain separately verified steps. Observe the final-media size policy; SFX short-form outputs remain previews where they cannot reach the 50 MB minimum without violating duration/content integrity.

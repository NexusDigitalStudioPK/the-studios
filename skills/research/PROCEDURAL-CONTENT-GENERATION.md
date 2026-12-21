# Procedural Content Generation — Roblox Evidence Note

**Research snapshot: 2026-12-20.** Re-open Creator Hub pages before relying on engine features, sandbox behavior or rollout status.

## Scope
This note covers deterministic procedural content systems for rooms, dungeons, arena layouts, encounters, prop placement and parameterized models. Terrain voxels and biome editing remain covered by [PHYSICS-TERRAIN-3D-WORLD.md](PHYSICS-TERRAIN-3D-WORLD.md) and the Terrain Builder skill.

The core rule is to generate content that is **playable, diverse and controllable**, not merely random or visually novel.

## Current Roblox platform evidence

### ProceduralModel
Roblox's [Procedural models guide](https://create.roblox.com/docs/parts/procedural-models) and [ProceduralModel API](https://create.roblox.com/docs/reference/engine/classes/ProceduralModel) describe parameter-driven models. A generator module returns an `Attributes` defaults table and an `OnGenerate(parameters, targetContainer)` function. The engine invokes the generator when supported parameters change; generation can occur in Studio/edit-time or at runtime.

Important implementation boundaries in the current docs:
- Generate content around the model origin and parent results only into the supplied `targetContainer`. The generator should not directly mutate the wider DataModel.
- Use explicit `Size` and `Attributes` inputs. Make the random seed an attribute for deterministic regeneration.
- Call `parameters:Pause()` in long loops so the engine can defer work and avoid script timeouts.
- Creator Store procedural models are sandboxed by default. Inspect generator source, capability configuration and output before trusting third-party content.
- Respect documented limitations, including no generation inside Actor instances and constraints around packages/joints. Re-check the live docs before building around these features.

Official sources:
- [Procedural models guide](https://create.roblox.com/docs/parts/procedural-models)
- [ProceduralModel API](https://create.roblox.com/docs/reference/engine/classes/ProceduralModel)
- [Terrain Editor generation](https://create.roblox.com/docs/studio/terrain-editor) — for terrain-specific generation only.

### Deterministic generation
Use an explicit seed and generator version. Derive stable sub-seeds for rooms, encounters, loot and cosmetic dressing so adding one prop does not reshuffle the entire layout. Avoid output dependencies on unordered iteration, incidental global random calls or wall-clock time when the result must be reproducible.

A reproduction record should include seed, generator version/source revision, parameter values, content/asset catalog version, generation lifecycle (edit-time/runtime/session) and output validation summary. A seed by itself is not a complete reproducibility contract if the generator code or asset catalog changes.

## Research evidence
- Hendrikx et al., [Procedural Content Generation for Games: A Survey](https://doi.org/10.1145/2422956.2422957), ACM TOMCCAP (2013). This survey describes a six-layer taxonomy of game content: bits, space, systems, scenarios, design and derived content. Use it to clarify what is being generated before choosing a method. It is a taxonomy and survey, not proof that any one method produces better player outcomes.
- Togelius et al., [Search-Based Procedural Content Generation: A Taxonomy and Survey](https://doi.org/10.1109/TCIAIG.2011.2148116), IEEE Transactions on Computational Intelligence and AI in Games (2011). It frames search-based generation through representation and fitness/quality evaluation, and discusses open research problems. A fitness function is a proxy; human playability review remains necessary.
- Khalifa et al., [The Procedural Content Generation Benchmark: An Open-source Testbed for Generative Challenges in Games](https://arxiv.org/abs/2503.21474) (2025). The benchmark compares generation methods across quality, diversity and controllability, illustrating that objective choices affect these dimensions differently. It motivates measuring the three separately; its benchmark tasks are not Roblox game tests.
- [Procedural Content Generation for Cooperative Games—A Systematic Review](https://doi.org/10.1109/TG.2025.3530419) (2025) reports that research specifically on cooperative-game PCG remains limited. For co-op Roblox maps, evaluate team roles, shared objectives, meeting points and joint failure recovery rather than extrapolating solo-map metrics.

## Recommended generation architecture
1. Declare content type, player purpose, lifecycle, target devices and hard constraints.
2. Choose the least complex suitable method: constructive rules, graph-first assembly, curated chunk selection, constraint/search or a parameterized model.
3. Generate logical topology and gameplay-critical constraints before visual decoration.
4. Use a fixed seed suite and a known-valid fallback.
5. Validate graph connectivity, spawn/objective reachability, room adjacency, jump clearance, collision, safe boundaries and reward accessibility.
6. Measure **quality**, **diversity** and **controllability** separately.
7. Have humans review readability, difficulty, atmosphere, pacing, accessibility and exploitable geometry.
8. Profile generation time and runtime physics, rendering, memory, streaming and replication.
9. Version the generator and retain seed/parameter/output metadata.
10. Keep regeneration bounded and reversible. Do not clear or replace existing authored content without owner approval.

## Evaluation protocol
For each generator revision, keep a fixed representative seed suite and a separate random holdout suite. Record sample count and generation failures. Compare equivalent parameter ranges. Useful measurements include connected-component count, route length, dead-end rate, objective reachability, spawn-to-objective time, encounter spacing, overlap/collision failures, memory/instance cost and generation time. These measurements do not quantify fun by themselves.

Use a human playtest to inspect clarity, fairness, challenge, theme consistency and co-op compatibility. Do not present a generator score as a success probability, fun score or retention prediction.

## Evidence classification
- **VERIFIED:** current engine workflow and API behavior supported by Creator Hub.
- **RESEARCH:** generation taxonomy/evaluation practices supported by the cited surveys and benchmark.
- **HYPOTHESIS:** a content rule expected to improve a particular game; validate with playtests.
- **UNKNOWN:** engine rollout, target-game behavior or generated-content quality not inspected.

A local script test verifies code, not a live Roblox map. State the actual seeds, sample count, Studio tests and profiling performed.

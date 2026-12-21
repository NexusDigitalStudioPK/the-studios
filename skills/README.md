# Sculta Skills Library

This folder contains portable Agent Skills. Each skill is a focused, reusable workflow; the catalog below is the routing index. Read only the selected skill and the references it explicitly requires.

## Library map

### Planning and orchestration
| Skill | Use it for | Not for |
|---|---|---|
| [sculta-asset-brief](sculta-asset-brief/SKILL.md) | Turning a vague asset request into a measurable 3D/VFX/SFX brief before production | Running the generators |
| [sculta-creative-studio](sculta-creative-studio/SKILL.md) | Planning and coordinating a cross-domain event brief and handoff | Expecting a final generated 3D+VFX+SFX package while SFX export is blocked |
| [sculta-effects-director](sculta-effects-director/SKILL.md) | Directing a coherent VFX/SFX event and coordinating specialist skills | Full geometry/texture asset packages |
| [sculta-effects-pipeline](sculta-effects-pipeline/SKILL.md) | Operating persistent VFX projects, review jobs and exports after capability preflight | Generated SFX final export under the current 20s/10s renderer caps |
| [sculta-effects-template-forge](sculta-effects-template-forge/SKILL.md) | Creating or revising reusable gameplay-event templates | Producing a one-off event only |

### 3D and sculpting
| Skill | Use it for | Not for |
|---|---|---|
| [sculta-3d-studio](sculta-3d-studio/SKILL.md) | Parametric/hard-surface geometry, strict checks and exports | Unsupported organic sculpting |
| [sculta-high-poly-asset](sculta-high-poly-asset/SKILL.md) | Dense props, multi-part scenes, high-poly planning and optimization | Claims of unlimited native sculpt capability |
| [sculta-sculpt-studio](sculta-sculpt-studio/SKILL.md) | Capability-gated sculpt, displacement, UV, baking and LOD workflows | Assuming unfinished APIs exist |

### VFX, SFX and review
| Skill | Use it for | Not for |
|---|---|---|
| [sculta-vfx-studio](sculta-vfx-studio/SKILL.md) | Designing and producing real-time VFX flipbooks/events | Audio-only tasks |
| [sculta-sfx-studio](sculta-sfx-studio/SKILL.md) | Sound design briefs, procedural recipe evaluation and audio QA planning | Claiming a playable preview or compliant generated final WAV/stems today |
| [sculta-universal-vfx-mcp](sculta-universal-vfx-mcp/SKILL.md) | Engine-neutral VFX recipe authoring via headless MCP | Human studio UI workflow |
| [sculta-universal-sfx-mcp](sculta-universal-sfx-mcp/SKILL.md) | Engine-neutral SFX recipe authoring via headless MCP | Human studio UI workflow |
| [sculta-vfx-sfx-review](sculta-vfx-sfx-review/SKILL.md) | Evidence-based inspection, patching and before/after comparison | Human approval or target-engine approval by proxy |
| [sculta-effects-human-studio](sculta-effects-human-studio/SKILL.md) | Human artist UI, imports, timeline editing, audition and export | Agent-only MCP orchestration |
| [sculta-bloxbot-effects](sculta-bloxbot-effects/SKILL.md) | Bloxbot integration and shared Effects MCP entry point | General effects production instructions duplicated from pipeline |

### Integration and skill maintenance
| Skill | Use it for | Not for |
|---|---|---|
| [sculta-engine-handoff](sculta-engine-handoff/SKILL.md) | Translating verified assets into Roblox/Unity/Unreal/Godot/web handoff and integration checks | Claiming in-engine tests without executing them |
| [sculta-agent-chrome](sculta-agent-chrome/SKILL.md) | Isolated persistent browser research/automation | Controlling the user's normal browser |
| [sculta-skill-engineering](sculta-skill-engineering/SKILL.md) | Auditing, authoring, testing and iteratively refining this skill library | Generating a skill from generic assumptions alone |

## Routing rules

1. Start with the narrowest skill matching the user's actual deliverable.
2. Use a planning/orchestration skill only when the task spans multiple production domains.
3. Load specialist skills only for the stages actually required.
4. The Effects Pipeline is the single source of truth for shared VFX/SFX project operations; Bloxbot skill adds only its integration-specific setup.
5. The review skill reports evidence; it cannot approve for a human or substitute for target-engine testing.
6. If the task is ambiguous, ask for the one missing production-critical detail rather than loading every skill.
7. Do not create a new skill if an existing skill can be improved without broadening its purpose.

## Quality policy

- Keep each `SKILL.md` focused, operational and normally below 500 lines.
- Put detailed schemas, long examples and platform-specific notes in one-hop `references/` files.
- Descriptions must explain both capability and activation scenarios; near-miss boundaries belong in the description when useful.
- Every new or materially revised skill needs positive and negative routing cases plus implementation-grounded behavior contracts where source/tool limits affect completion.
- Prefer observed Sculta source, tests, tool schemas, failure reports and user corrections over generic web advice.
- Never claim a test, render, review, integration or capability passed unless evidence exists.
- Run `python scripts/validate_skills.py` and `python scripts/validate_skill_behavior.py` before publishing skill changes. These are structural/static contract checks, not live model-routing benchmarks.
- See `skill-evals/routing-cases.json` and the skill-engineering rubric for iterative evaluation.

## Global Sculta constraints

Every generated final media file must individually satisfy the repository's 50,000,000-byte policy. Preview files and metadata are exempt; imported human-created sources are exempt. Never pad files or duplicate filler. Consult `studios/media_policy.py` and the relevant production skill for exact scope and current renderer limits.


## Roblox production specialist library

The portable Roblox specialist set is indexed in [studio-specialist-registry.json](studio-specialist-registry.json) and routed by [STUDIO-ROUTER.md](STUDIO-ROUTER.md). It contains 23 focused specialists adapted from the companion [roblox-studio-pro-skills library](https://github.com/NexusDigitalStudioPK/roblox-studio-pro-skills). These are task instructions and handoff contracts; they do not by themselves connect to Roblox Studio.

### 3D modeling, Blender and environment
| Specialist | Use it for |
|---|---|
| [roblox-detailed-modeling](roblox-detailed-modeling/SKILL.md) | Hard-surface and multipart props, weapons, buildings and mesh production. |
| [roblox-asset-pipeline-engineer](roblox-asset-pipeline-engineer/SKILL.md) | Provenance, imports, source retention, receipts and cross-studio packaging. |
| [roblox-animation-rig](roblox-animation-rig/SKILL.md) | Rigging/animation source prep and Roblox animation handoff. |
| [roblox-blender-creature](roblox-blender-creature/SKILL.md) | Creature/pet modeling and Blender asset preparation. |
| [roblox-character-artist](roblox-character-artist/SKILL.md) | Roblox-ready character, pet and NPC art. |
| [roblox-environment-lighting-artist](roblox-environment-lighting-artist/SKILL.md) | Environment lighting, atmosphere and post-effect art direction. |
| [roblox-layered-3d-vfx-pipeline](roblox-layered-3d-vfx-pipeline/SKILL.md) | Layered 3D effect reconstruction and Roblox-supported geometry/texture handoff. |
| [roblox-procedural-content-engineer](roblox-procedural-content-engineer/SKILL.md) | Seeded and constraint-checked procedural asset/world planning. |
| [roblox-procedural-environment-lookdev](roblox-procedural-environment-lookdev/SKILL.md) | Floating-island lookdev, foliage, materials, water and atmospheric rendering translation. |
| [roblox-terrain-builder](roblox-terrain-builder/SKILL.md) | Terrain/biome/water design and Roblox Terrain handoff. |
| [roblox-quality-fiver](roblox-quality-fiver/SKILL.md) | Environment and asset visual-quality audits. |

### VFX, sprites and review
| Specialist | Use it for |
|---|---|
| [roblox-ai-anime-vfx](roblox-ai-anime-vfx/SKILL.md) | Original 2D/2.5D anime-inspired artwork and impact flipbooks. |
| [roblox-ai-vfx-effect-forge](roblox-ai-vfx-effect-forge/SKILL.md) | AI-assisted effect briefs, procedural/asset fallback and iterative VFX production. |
| [roblox-custom-vfx](roblox-custom-vfx/SKILL.md) | Custom gameplay VFX layers, cues, runtime ownership and cleanup. |
| [roblox-sprite-art-director](roblox-sprite-art-director/SKILL.md) | Spritesheets, flipbooks, frame grids and alpha/memory QA. |
| [roblox-vfx-qa-engineer](roblox-vfx-qa-engineer/SKILL.md) | Evidence-based PNG/frame QA, revision comparison and performance review. |

### SFX, cinematic and combined events
| Specialist | Use it for |
|---|---|
| [roblox-sfx-designer](roblox-sfx-designer/SKILL.md) | Procedural SFX recipes, sound roles, mix and audio QA. |
| [roblox-audio-cinematic-director](roblox-audio-cinematic-director/SKILL.md) | Syncing audio cues to cinematic/gameplay timing. |
| [roblox-boss-defeat-game-feel](roblox-boss-defeat-game-feel/SKILL.md) | Boss defeat choreography and coordinated model/VFX/SFX presentation. |
| [roblox-chest-reward-reveal](roblox-chest-reward-reveal/SKILL.md) | Chest prop, rig, staged VFX/SFX reveal and reward handoff. |
| [roblox-cutscene-director](roblox-cutscene-director/SKILL.md) | Cutscene assets and camera/animation/audio handoff. |
| [roblox-spellcraft-game-feel](roblox-spellcraft-game-feel/SKILL.md) | Spell charge, projectile, authoritative hit confirmation, reactions and persistent zones. |
| [roblox-dash-game-feel](roblox-dash-game-feel/SKILL.md) | Dash movement feel, afterimages, speed lines, audio, camera and transparency profiling. |

## Production selection rules

- A single mesh request uses the 3D specialists and 3D Studio; do not load every VFX/SFX skill.
- A standalone flipbook uses VFX/AI VFX/Sprite and VFX QA; a sound uses SFX and human audition.
- A synchronized event uses Creative Studio or the Effects Pipeline so geometry, VFX and SFX share one event identity and timeline.
- Review Studio inspects immutable outputs; it does not grant human aesthetic approval or prove runtime behavior in Roblox.
- Every specialist must obey [the execution contract](AGENT_EXECUTION_CONTRACT.md), zero-budget policy, provenance requirements and the honest capability limits documented by the actual generator code.

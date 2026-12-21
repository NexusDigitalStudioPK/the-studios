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

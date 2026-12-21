---
name: sculta-skill-engineering
description: Audit, organize, create, test and iteratively improve Sculta Agent Skills. Use when asked to build new skills, refine SKILL.md instructions, fix routing overlap, add skill evaluations, or maintain the Sculta skills library; do not use for ordinary asset generation.
---

# Sculta Skill Engineering

Own the quality of the Sculta skills library as a tested software product. Do not generate generic instructions from memory: ground every change in the current repository, real tool contracts, tests, user corrections and observed execution outcomes.

## Workflow

1. **Inventory.** Read `skills/README.md`, enumerate every `skills/*/SKILL.md`, inspect frontmatter, headings, references and file sizes. Check current branch and working tree before editing.
2. **Research.** Verify the current Agent Skills format and authoring/evaluation guidance. Prefer official specifications and primary documentation; use community research only as supporting evidence. Record source URLs and date in the evaluation report, not inside every skill.
3. **Ground in Sculta.** Inspect the relevant implementation, MCP schemas, tests, docs, integration adapters, recent fixes and known failures. Treat code and tests as the capability source of truth. Never convert a roadmap item into a current capability.
4. **Map responsibilities.** Give each skill one coherent job. Identify overlaps, false-trigger risks and handoff contracts. Improve an existing skill rather than creating a near-duplicate.
5. **Draft.** Write a trigger-oriented description, short operational workflow, exact tool/file names, critical constraints, success criteria and recovery behavior. Use a default path; avoid a menu of equally weighted tools.
6. **Progressive disclosure.** Keep the main `SKILL.md` focused. Move long schemas, examples, troubleshooting and engine-specific detail into directly linked `references/` files. Do not create multi-hop reference chains.
7. **Evaluate routing.** Add should-trigger, should-not-trigger and competitive near-miss prompts to `skill-evals/routing-cases.json`. Test casual wording, shorthand, typos and overlapping Sculta skills.
8. **Evaluate behavior.** Run realistic task prompts with the skill. Inspect execution traces and outputs, not just final self-reports. Compare against baseline/previous skill when feasible. Record false positives, omissions, wasted tool calls, unsupported claims and regressions.
9. **Patch narrowly.** Change the smallest instruction that addresses an observed defect. Keep known-good constraints. Re-run all relevant checks after each iteration.
10. **Publish evidence.** Run `python scripts/validate_skills.py` and `python scripts/validate_skill_behavior.py`; run the relevant domain tests; summarize what was actually tested and what remains unverified. Behavior-contract checks verify skill instructions against current source limits but do not replace executing the actual tools.

## Iteration and stopping criteria

Do not claim a skill is "perfect" or infinitely fine-tuned. A skill is ready for review when:
- all structural validation and source-to-skill behavior-contract checks pass;
- every required positive case selects the intended skill and every negative/near-miss case avoids it, or documented platform limitations explain the result;
- all critical task assertions pass on at least three representative scenarios;
- no known safety, capability-honesty, data-loss or media-policy regression remains;
- two consecutive refinement rounds produce no new critical defects;
- remaining limitations and untested environments are explicit.

If live model-trigger testing is unavailable, label routing cases as authored test fixtures—not executed model results. Do not fabricate pass rates.

## Sculta-specific non-negotiables

- Treat current source code, tests and MCP schemas as authoritative; docs can lag.
- Preserve the 50,000,000-byte minimum for each generated final media file. Never pad or duplicate content.
- Keep previews, metadata and imported human-created source files distinct from generated final deliverables.
- The short-form SFX renderers currently cannot meet the final-media floor; do not imply they can.
- Separate automated QA, visual inspection, human audio audition, human approval and target-engine testing.
- Do not state that a renderer, engine integration, sculpt/bake feature or MCP tool exists unless it is present in the checked-out branch.
- Never overwrite unrelated user work or merge a PR without authorization and verified checks.

## Required output

For every audit/refinement, report:
1. skills inspected and their responsibility boundaries;
2. changed/created paths;
3. evidence used (source, tests, docs, research);
4. structural and functional checks actually run;
5. routing cases added and whether they were executed;
6. known gaps and next highest-value iteration.

## References

- Read [evaluation-rubric.md](references/evaluation-rubric.md) when scoring a skill or deciding whether to stop.
- Read [research-sources.md](references/research-sources.md) before a substantial authoring/reorganization pass.
- Use `python scripts/validate_skills.py` for deterministic structural checks.

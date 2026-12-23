# Sculta Skill Evaluation Rubric

Use this rubric for each new or materially revised skill. Score each dimension 0–4 and attach evidence. Do not use a high average to hide a critical failure.

| Dimension | 0 | 2 | 4 |
|---|---|---|---|
| Routing precision | Triggers unrelated work or misses core use | Mixed triggers/boundaries | Correctly activates for target tasks and yields to adjacent skills |
| Grounding | Generic or invented details | Some repo-specific facts | Exact current tools, paths, limits and failure modes verified |
| Actionability | Aspirational statements only | Partial steps | Ordered workflow with inputs, actions, outputs and recovery |
| Capability honesty | Claims unavailable behavior | Some uncertainty | Clear capability gates; distinguishes implemented, preview, planned and external |
| Validation | No acceptance criteria | Basic checks | Evidence-backed assertions and explicit human/engine gates |
| Context efficiency | Duplicates docs or bloats body | Some repetition | Focused body; on-demand references; no unnecessary reading |
| Portability | Hardcoded environment assumptions | Some adaptation | Portable paths, clear prerequisites and explicit platform boundaries |
| Safety/data integrity | Unsafe/irreversible ambiguity | Partial guardrails | Protects source files, secrets, user data and approvals |

## Critical-failure gates

Any of these blocks release regardless of numeric score:
- false claim that a tool or capability exists;
- bypass of any configured media floor without authorization;
- padding/duplicating media to satisfy a size floor;
- claiming a render/test/review/approval not performed;
- unsafe overwrite, deletion, upload or publication without required authorization;
- reference path that does not exist;
- a should-not-trigger case that causes a serious workflow hijack.

## Routing test design

For each skill, the baseline suite must contain:
- at least 2 positive prompts using different phrasings;
- at least 2 negative prompts that are realistic near misses;
- competitive cases where another Sculta skill should win.

Before calling a skill mature/release-ready, expand to at least 5 positive and 5 negative prompts, including casual phrasing, shorthand, typos and cross-skill competition.

These are test fixtures until actually executed against a model/runtime. Record expected skill, competing skill, rationale and observed result separately.

## Functional evaluation

Use 3–5 representative tasks:
1. a normal happy path;
2. a boundary/capability-limited task;
3. a failure/recovery task;
4. a cross-skill task when orchestration is in scope;
5. a regression task based on a previous correction.

Assertions should be objective where possible: exact tool call sequence, expected files, schema validity, required receipt fields, no forbidden claims, and correct terminal status. Human judgment remains necessary for aesthetics and sound.

## Release thresholds

A suggested review threshold is:
- no critical-failure gates;
- average score at least 3.2/4;
- routing accuracy at least 90% on an executed held-out set;
- all mandatory functional assertions pass;
- two consecutive iterations without a new critical defect.

Do not report these thresholds as achieved unless the evaluations were actually run. For small fixture sets, report raw counts and examples rather than implying statistical certainty.

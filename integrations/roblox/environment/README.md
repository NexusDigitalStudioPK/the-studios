# Roblox environment placement handoff

## Deterministic scatter planner

- `DeterministicScatterPlanner.luau` returns candidate placements from a fixed seed, sampled surface normal/material, minimum spacing, and scale/rotation ranges.
- It does not raycast, clone models, mutate terrain or place instances; the caller must provide a safe `SampleSurface` callback and decide whether/how to apply the candidates.
- Same seed and same input/configuration produce repeatable candidates.
- Generation must be bounded by `Count` and `MaxAttempts`; place only in an approved new Studio collection/folder and preserve existing map assets.
- Use `skills/templates/FOLIAGE-AND-ENVIRONMENT-LOD-PLAN.md` to record biome masks, exclusions, chunks, LOD, collision/query settings and device density.
- This is a placement planner, not a terrain generator or a foliage mesh creator.

The source is adapted from the companion specialist skill library's deterministic, non-destructive scatter helper.

---
name: sculta-engine-handoff
description: Prepare and verify Sculta asset handoffs for Roblox, Unity, Unreal, Godot and web projects. Use when mapping exported geometry, VFX atlases, audio stems or manifests into a target engine, diagnosing import/playback issues, or planning engine QA; do not use for generating the source assets themselves.
---

# Sculta Engine Handoff

Turn Sculta outputs into an honest, engine-aware integration package. Distinguish portable adapter metadata from actual engine-native implementation and runtime verification.

## Workflow

1. Identify engine and exact version, platform, render pipeline, units, import settings and runtime constraints. If unknown, mark them unknown; do not silently assume.
2. Inventory real output receipts: filenames, formats, byte sizes, hashes, dimensions, frame rate/grid, sample rate/channels, mesh counts, materials and source recipes.
3. Inspect the matching adapter or export code in the current checkout. Use its actual schema and supported fields; never invent adapter keys.
4. Map each asset to engine concepts:
   - Geometry: scale, axis/up convention, mesh hierarchy, materials, collision and LOD.
   - VFX: atlas dimensions/grid, frame order, alpha mode, playback timing, blend mode, material/shader and bounds.
   - SFX: codec/container, sample rate, channel layout, spatialization, attenuation, concurrency, streaming and loop metadata.
5. Produce engine-specific import instructions and a mapping table from source receipt to target resource.
6. Run static validation available in Sculta. If the actual engine editor/runtime is available, import and test there; otherwise label the result as a handoff plan or static validation only.
7. Test representative gameplay conditions: camera distance, lighting, scale, frame pacing, audio distance, simultaneous emitters, memory and platform build.
8. Report failures and unresolved gates. Never use the phrase "engine verified" unless the actual engine import/build/runtime test was executed.

## Target-specific cautions

- **Roblox:** verify Studio import, texture/mesh limits, particle emitter behavior, sound asset permissions and live-client performance. A JSON adapter is not a Roblox Studio project.
- **Unity:** distinguish Built-in, URP and HDRP shader/material paths; test texture compression, import settings, prefab references and player build.
- **Unreal:** distinguish Niagara/material setup from a portable flipbook; verify texture sampler, material domain, emitter settings and packaged build.
- **Godot:** verify resource import, shader language/version, audio bus and exported project.
- **Web:** verify browser format support, GPU/memory budget, autoplay restrictions and actual deployment build.

## Handoff report

Include engine/version, platform, source receipts, import mapping, exact settings, validation performed, runtime observations, known limitations and next manual action. If no engine is installed, explicitly state that no engine-level validation was performed.

## Media and approval gates

No minimum file size is enforced by default. Set `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a per-file floor. Generated media is checked against Roblox Studio upload limits (20 MB per asset, 7 minutes for audio) via `studios.media_policy.check_roblox_compatibility()`. Never pad or duplicate media. Human visual approval, matched-level audio audition and target-engine verification are separate gates; one cannot stand in for another.

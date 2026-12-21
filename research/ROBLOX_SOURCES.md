# Roblox production research starting points

This file records references already present in the migrated Sculta Roblox PRs and runbooks. It is a starting bibliography, not a claim that every feature has been validated in Roblox Studio.

## Official Roblox Creator Hub

- Meshes: https://create.roblox.com/docs/parts/meshes
- Studio Importer: https://create.roblox.com/docs/studio/importer
- Audio objects: https://create.roblox.com/docs/audio/objects
- AudioPlayer: https://create.roblox.com/docs/reference/engine/classes/AudioPlayer
- AudioEmitter: https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- AudioDeviceOutput: https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput
- Wire: https://create.roblox.com/docs/reference/engine/classes/Wire
- Audio assets and permissions: https://create.roblox.com/docs/audio/assets

## Technical specifications and peer-reviewed research

- Khronos Group, glTF 2.0 specification: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
- Garland & Heckbert, “Surface Simplification Using Quadric Error Metrics,” SIGGRAPH 1997: https://doi.org/10.1145/258734.258849

## Notes

- The GLB inspector is structural validation, not full glTF validation or visual review.
- Roblox Studio import warnings, materials, collision fidelity, RenderFidelity and device performance require hands-on checks.
- UI ParticleEmitter2D and modular Audio API exporters produce Luau configuration; they do not upload assets or set asset permissions.
- The unrelated Sculta manufacturing research corpus was intentionally not copied into this repository.

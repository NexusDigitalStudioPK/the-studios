# Roblox production research references

This file records verified official documentation, technical specifications and
practical implementation notes for the three studios. It is a research
bibliography, not a claim that every feature has been validated in Roblox Studio.

## Official Roblox Creator Hub

### Assets and import
- Meshes: https://create.roblox.com/docs/parts/meshes
- Studio Importer: https://create.roblox.com/docs/studio/importer
- Mesh parts and import settings: https://create.roblox.com/docs/parts/mesh-parts
- Importing models: https://create.roblox.com/docs/importing-models

### Audio
- Audio objects: https://create.roblox.com/docs/audio/objects
- AudioPlayer: https://create.roblox.com/docs/reference/engine/classes/AudioPlayer
- AudioEmitter: https://create.roblox.com/docs/reference/engine/classes/AudioEmitter
- AudioDeviceOutput: https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput
- Wire: https://create.roblox.com/docs/reference/engine/classes/Wire
- Audio assets and permissions: https://create.roblox.com/docs/audio/assets
- SoundService: https://create.roblox.com/docs/reference/engine/classes/SoundService

### VFX / particles
- ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- ParticleFlipbookLayout: https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookLayout
- ParticleFlipbookMode: https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookMode
- BillboardGui / SurfaceGui (UI particles): https://create.roblox.com/docs/particles/ui-particles

### Rendering and materials
- Materials: https://create.roblox.com/docs/materials
- PBR materials: https://create.roblox.com/docs/pbr-materials
- RenderFidelity: https://create.roblox.com/docs/reference/engine/properties/RenderFidelity
- Collision fidelity: https://create.roblox.com/docs/parts/collision-fidelity

## Technical specifications

- Khronos Group, glTF 2.0 specification: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html
- GLB (binary glTF) container format: https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html#glb-file-format-specification
- RFC 2397, data URI scheme (for embedded assets): https://datatracker.ietf.org/doc/html/rfc2397
- ISO/IEC 11172-3, MPEG-1 Audio Layer III (MP3): https://www.iso.org/standard/22409.html
- WAVE_FORMAT_PCM, Microsoft PCM audio format: https://learn.microsoft.com/en-us/windows/win32/api/mmeapi/ns-mmeapi-waveformatex

## Research references

- Garland & Heckbert, “Surface Simplification Using Quadric Error Metrics,” SIGGRAPH 1997: https://doi.org/10.1145/258734.258849
- Hoppe et al., “Mesh Optimization,” SIGGRAPH 1993: https://doi.org/10.1145/166114.166131

## Implementation notes by studio

### 3D Studio
- GLB output follows the glTF 2.0 binary container layout: GLB header, JSON chunk, BIN chunk.
- The standalone backend emits a single mesh primitive with POSITION attributes and TRIANGLES mode; normals, UVs, materials and morph targets are not yet produced.
- The Sculta CLI path delegates all geometry, material and scene authoring to the external Rust kernel; this repository does not reimplement those features.
- GLB structural inspection (`glb_inspector.py`) validates container and accessor layout, not visual correctness or Roblox import behavior.

### VFX Studio
- Flipbooks use row-major cell layout: cell_x = frame_index % columns, cell_y = frame_index / columns.
- Roblox ParticleEmitter flipbooks require fully populated grids (rows * columns == frames) and framerate <= 30 FPS.
- Loopable presets (energy, magic, portal) have phase-periodic procedural fields; one-shot presets (fire, explosion, impact, spark, smoke, lightning) do not.
- Transparent PNG output uses straight alpha; blend mode is per-preset (additive for energetic effects, alpha for smoke).

### SFX Studio
- All output is mono 16-bit PCM WAV, little-endian, single channel.
- The short-form preset renderer is capped at 20 seconds; the universal recipe exporter at 10 seconds.
- Under the 50 MB final-media floor, a compliant mono WAV at 44.1 kHz needs ~566.9 seconds (~9.4 minutes); at 48 kHz, ~520.8 seconds (~8.7 minutes). Short-form presets cannot meet this floor and are rejected before writing.
- Set SCULTA_STUDIOS_DEV_MODE=1 to bypass the floor for development/preview workflows.

### Effects Pipeline
- Final-media floor (50 MB per file) is enforced in `studios.media_policy.validate_final_media`; never pad files.
- 50 MB floor applies to VFX atlases, SFX masters/stems, event mixdowns and final video. Previews, manifests, reports, scripts and adapters are exempt.
- ZIP64 export preserves source masters, rendered assets and review records; does not embed binary data in tool messages.

## Verification status

- Python unit tests: pass (67 tests).
- Skill validation: pass.
- Behavior contracts: pass (10 contracts).
- Roblox Studio import/playback/permission/device-performance checks: not yet run. See `docs/MIGRATION_FROM_SCULTA.md` for the manual verification checklist.

# Environment Rendering Technique Mapping Matrix

> Record how each WebGL/Three.js technique is implemented or approximated in Roblox. Never label an approximation as a native equivalent.

| Reel technique | Intended visual result | Roblox-supported mapping | Fidelity: native / approximation / offline bake | Limitations / fallback | Verification evidence |
|---|---|---|---|---|---|
| Displacement mapping | Rock silhouette and surface relief | Blender mesh displacement; Terrain heightmap/voxel sculpt; TerrainDetail normal maps for surface-only bumps | | | |
| Triplanar texturing | Reduce texture stretch on cliffs | Bake world-aligned/triplanar projection into UV maps before import; use TerrainDetail/MaterialVariant per face | | Roblox runtime does not expose generic triplanar shader mapping | |
| Instanced foliage | Dense trees/grass | Reusable MeshPart clusters, deterministic scatter, Terrain grass decoration, streaming and RenderFidelity/LOD | | No generic arbitrary GPU-instancing switch; avoid per-leaf Model clones | |
| Image-based lighting | Environment fill/reflections | Lighting EnvironmentDiffuseScale/EnvironmentSpecularScale, Sky, LightingStyle, PBR SurfaceAppearance | | Not a full interchangeable HDRI/Three.js IBL pipeline | |
| Tone mapping | Film-like exposure/contrast | Lighting exposure and restrained ColorCorrectionEffect | | Do not use grading to hide bad materials | |
| PCSS soft shadows | Softer contact shadows | GlobalShadows + supported Lighting.ShadowSoftness path | | Not direct PCSS kernel control; device/quality dependent | |
| Ambient occlusion | Ground objects/contact | Lighting.AmbientOcclusionIntensity where supported; bake critical AO into color maps | | Quality-level dependent; keep subtle | |
| Flow map | Directional flowing water | Beam.TextureSpeed, scrolling Texture offsets, layered mesh/particle spray, Terrain water wave settings | | Terrain water is not an arbitrary flow-map shader | |
| Soft particles | Mist/spray without hard intersections | ParticleEmitter alpha/size/lifetime sequences, authored texture alpha, controlled placement | | No assumed depth-fade property; validate intersections | |
| Height fog | Haze concentrated down low | Atmosphere for aerial perspective; bounded low-altitude cloud/fog meshes or sparse particles | | Atmosphere is not an arbitrary height-density volume | |
| Volumetric light | God rays | SunRaysEffect, Beams or authored transparent mesh shafts | | Approximation; not general volumetric scattering | |
| Bloom | Bright accents glow | BloomEffect on Lighting/CurrentCamera | | Can wash out silhouettes and UI; quality-dependent | |

## Scene-level configuration

- LightingStyle:
- GlobalShadows:
- ShadowSoftness:
- AmbientOcclusionIntensity (version/property checked):
- EnvironmentDiffuseScale:
- EnvironmentSpecularScale:
- ClockTime / Brightness / ExposureCompensation:
- Atmosphere Density / Haze / Offset:
- Bloom Threshold / Intensity / Size:
- SunRaysEffect settings:
- Terrain WaterColor / Reflectance / Transparency / WaveSize / WaveSpeed:

## Review decision

- Highest-value improvement:
- Strongest fidelity limitation:
- Lowest-end fallback:
- What is intentionally omitted:
- Same-camera comparison captured:
- Performance evidence:

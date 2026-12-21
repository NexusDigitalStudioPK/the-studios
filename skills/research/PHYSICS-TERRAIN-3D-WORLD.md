# Physics, Terrain and 3D-World Research

**Research snapshot:** 2026-12-20  
**Scope:** Roblox-native experience runtime, optional external physics prototyping, terrain generation, 3D asset import and measured presentation quality.

## 1. Physics engine boundary: Roblox runtime vs Jolt

### Roblox experience runtime

Roblox documents a built-in rigid-body physics engine. Non-anchored BaseParts participate in simulation; physical assemblies are built with rigid joints/motors, Attachments and constraints. Supported mechanisms include mover constraints such as LinearVelocity, AngularVelocity, AlignPosition and VectorForce, and mechanical constraints such as Hinge, BallSocket, Spring, Rope and Prismatic.

**Runtime recommendation:** implement interactive gameplay using Roblox's supported physics/constraint APIs. Do not insert a second physics loop that attempts to compete with Roblox's World simulation.

### Jolt Physics

[Jolt Physics](https://github.com/jrouwe/JoltPhysics) is a separate multi-core C++ physics/collision library. Its build documentation describes C++17 toolchains and native CMake integration; the [Jolt 5.1 documentation](https://jrouwe.github.io/JoltPhysicsDocs/5.1.0/) describes its body types, shapes, simulation updates and solver.

**Compatibility finding:** the official Roblox Creator Hub describes the experience runtime through Roblox engine physics APIs and Luau. This research did not find a supported path to link arbitrary native C++ physics libraries into an ordinary Roblox experience. Therefore:
- Do not claim that Jolt can replace Roblox's in-experience physics engine.
- Do not invent a Luau `JoltPhysicsService`, package import or Studio plugin API.
- Jolt may be used only in a separately built native/offline prototype or tool when that external C++ build environment is available and its cost/security is understood.
- If the external prototype informs a gameplay mechanic, reimplement the mechanic with Roblox physics constraints and retest it in Studio. Do not treat external body state as authoritative Roblox server state.
- For typical Roblox work, the free native physics engine is the practical default; a separate Jolt build adds complexity and is not required.

## 2. Network ownership is a gameplay trust boundary

Roblox distributes physics simulation between server and connected clients. Client ownership can improve local responsiveness and distribute server work, but an owning client controls simulation for its unanchored parts/assemblies. Roblox's security guidance describes how exploiters can manipulate owned assemblies and send untrusted positions/velocities or trigger contact events.

Engineering consequences:
- Use automatic ownership only when its security implications are acceptable.
- For high-value competitive mechanics, keep outcomes server-authoritative and independently validate movement, distance, state and consequences.
- Never award damage, territory, currency or progress solely from a client-owned part's Touched event.
- Do not assume client physics is deterministic across all players or that the server has verified a client-owned contact.
- Test latency, ownership handoff, respawn, character death, extreme velocities, out-of-bounds movement and concurrent contact.

## 3. Physics systems: a safe build sequence

1. Inventory the existing physics configuration, constraints, collision groups, ownership rules, assemblies and scripts. Preserve existing movement and save behavior.
2. Define units, mass/density expectations, allowed velocities, force/torque limits, collision filters and desired responsiveness.
3. Prototype one bounded assembly with the simplest native constraint that fits the design.
4. Decide which state is authoritative. Separate cosmetic local motion from server-validated outcomes.
5. Measure solver/frame cost, jitter, tunneling, contact stability and network correction on the weakest supported device.
6. Expand only after the representative prototype passes Studio tests.

Use forces/constraints for continuous motion and joints for mechanisms. Avoid large numbers of per-frame CFrame writes where physically simulated behavior is expected. Anchor static geometry; do not anchor an entire vehicle or mechanism just to suppress a bug. Choose collision groups intentionally and avoid unnecessary precise mesh collision.

## 4. Terrain as a 3D world system

Roblox Terrain is voxel-based; Creator Hub describes voxel regions as 4×4×4 studs. The Terrain Editor supports sculpting, painting and heightmap/colormap workflows; the Terrain class supports bounded methods including FillBall, FillBlock, FillCylinder, FillRegion and FillWedge. Custom terrain-material channels have separate writing APIs.

Practical workflow:
- Build macro elevation, water and route topology before material noise or decoration.
- Use stable seeds and explicit generation bounds so results can be reproduced and rolled back.
- Treat spawn areas, routes, objectives and sightlines as design constraints, not afterthoughts.
- Test collision, traversability, fall cases, water and dynamic physics.
- Use MeshParts for authored overhangs, bridges, caves, buildings and unique silhouettes where voxels are the wrong representation.
- Use chunking/instance streaming where the actual world scale warrants it; streaming changes which Workspace instances are available on the client.
- Never use a global terrain clear/fill as a convenience operation. Create a scoped region backup and verify the exact region after editing.

## 5. Blender-to-Studio 3D asset pipeline

Roblox's Studio Importer supports meshes in FBX, OBJ and glTF formats; FBX/glTF support multiple mesh objects, hierarchies and relevant material/rig/animation data. Blender guidance describes axis/scale conventions for imports and exports. MeshPart provides render and collision fidelity settings.

Recommended handoff:
1. Produce a reference sheet/brief with dimensions in studs, silhouette, pivot, orientation, gameplay role and target device.
2. Build and name render meshes, collision proxies, attachments and rig hierarchy separately where appropriate.
3. Check transforms, normals, UVs, texture/PBR maps, material count, skin weights and animation export.
4. Export an appropriate supported format and inspect Studio's Importer preview and warnings.
5. Choose collision fidelity from the object's actual interaction: Box for simple noninteractive props, Hull for simple convex shapes, Default for general cases, and precise decomposition only when needed and measured.
6. Check visible geometry and collision geometry in Studio, then test interaction and performance on target hardware.
7. Track provenance, source file/version, license and asset IDs. No unsupported asset IDs or copied protected artwork.

Do not invent universal triangle, draw-call, texture-memory or particle-count targets. Measure representative scenes on target devices and choose project-specific budgets.

## 6. Procedural content generation research

**Togelius, J., Yannakakis, G. N., Stanley, K. O., & Browne, C. (2011).** “Search-Based Procedural Content Generation: A Taxonomy and Survey.” *IEEE Transactions on Computational Intelligence and AI in Games*, 3(3), 172–186. DOI: https://doi.org/10.1109/TCIAIG.2011.2148116

The survey organizes procedural generation research around what is generated, how content is represented and how quality is evaluated. For Roblox terrain/level generation, this supports defining measurable constraints and quality checks, rather than treating variation or randomness as proof of quality. It does not establish that procedural maps outperform authored maps in a particular genre.

## 7. Audio presentation evidence (2026)

**Heikkilä, E., Danso, A., & Luck, G. (2026).** “Sound and music in video games: A systematic review of player engagement and a meta-analysis of positively valenced player experience.” *PLOS ONE*, 21(10), e0361519. Published 27 October 2026. DOI: https://doi.org/10.1371/journal.pone.0361519

The review covered 14 studies, six included in meta-analysis. It found a positive association between game audio and positively valenced experience compared with silence, but the authors explicitly state that quantitative effects on engagement have not been tested and that evidence is preliminary. Use this as motivation to test purposeful sound feedback and mix clarity, not as a claim of retention or discovery uplift.

## 8. Official references and primary sources

- Roblox Physics: https://create.roblox.com/docs/physics
- Mover constraints: https://create.roblox.com/docs/physics/mover-constraints
- Mechanical constraints: https://create.roblox.com/docs/physics/mechanical-constraints
- Network ownership: https://create.roblox.com/docs/physics/network-ownership
- Network ownership security: https://create.roblox.com/docs/scripting/security/network-ownership
- Terrain: https://create.roblox.com/docs/parts/terrain
- Terrain API: https://create.roblox.com/docs/reference/engine/classes/Terrain
- Studio Importer: https://create.roblox.com/docs/studio/importer
- Meshes: https://create.roblox.com/docs/parts/meshes
- Blender workflow: https://create.roblox.com/docs/art/blender
- Collisions: https://create.roblox.com/docs/workspace/collisions
- Instance streaming: https://create.roblox.com/docs/workspace/streaming
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Jolt source/build: https://github.com/jrouwe/JoltPhysics
- Jolt architecture docs: https://jrouwe.github.io/JoltPhysicsDocs/5.1.0/
- Procedural generation paper: https://doi.org/10.1109/TCIAIG.2011.2148116
- Audio systematic review: https://doi.org/10.1371/journal.pone.0361519

Re-check current Creator Hub documentation immediately before implementation. This document records a dated research snapshot and is not a promise that platform APIs, betas or service behavior remain unchanged.

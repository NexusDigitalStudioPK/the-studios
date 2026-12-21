# THE STUDIOS — Roblox Production Specialist Router

Read [AGENT_EXECUTION_CONTRACT.md](AGENT_EXECUTION_CONTRACT.md) first. Use this router with [studio-specialist-registry.json](studio-specialist-registry.json). Pick the narrowest specialist set and the smallest production route that can complete the requested asset.

## Route by requested output

| User asks for | Load first | Add only when needed | Local production route |
|---|---|---|---|
| Hard-surface prop, weapon, building, vehicle or multipart mesh | `roblox-detailed-modeling` | Asset Pipeline, Animation Rig, Character Artist | 3D Studio / Blender helper → GLB inspection |
| Creature, pet, character or NPC art | `roblox-character-artist` or `roblox-blender-creature` | Animation Rig, Asset Pipeline | Blender source → selected FBX/GLB handoff → Roblox import |
| Rig, hinged prop, animation beat or character pose | `roblox-animation-rig` | Character Artist, Chest Reward Reveal, Cutscene Director | Blender helpers → animation/import handoff |
| Procedural island, biome, forest, waterfall or vista | `roblox-procedural-environment-lookdev` | Terrain Builder, Procedural Content Engineer, Environment Lighting, Detailed Modeling, Asset Pipeline | Art brief + rendering mapping matrix → 3D/Blender sources → VFX accents → measured handoff |
| Procedural geometry, seeded placement or reusable prop variation | `roblox-procedural-content-engineer` | Terrain Builder, World/Level design companion skill, Asset Pipeline | Generation spec → 3D backend preflight → seeded outputs; no claim of a terrain generator unless implemented |
| Roblox terrain, biome materials or water | `roblox-terrain-builder` | Procedural Environment Lookdev, Environment Lighting | Terrain design handoff; actual voxel/terrain editing remains a Roblox Studio task |
| Lighting, fog, atmosphere, bloom or environment quality | `roblox-environment-lighting-artist` | Procedural Environment Lookdev, Quality Fiver | Environment lighting brief → Roblox Lighting/Atmosphere setup handoff |
| Layered 3D effect, Unreal/Niagara reconstruction or 2.5D depth | `roblox-layered-3d-vfx-pipeline` | Detailed Modeling, Asset Pipeline, Custom VFX, Sprite Art, VFX QA | Layer inventory → mesh/texture + VFX assets → Review Studio → Roblox camera/device QA |
| AI-assisted VFX recipe/forge, layered effect variations or procedural visual effect brief | `roblox-ai-vfx-effect-forge` | Custom VFX, Sprite Art, Layered VFX, VFX QA | VFX Studio recipes/flipbook → native preview review → target-engine handoff |
| Cross-domain model/texture/audio import, provenance, versioning or checksums | `roblox-asset-pipeline-engineer` | Detailed Modeling, Blender Creature, VFX, SFX, Creative Studio | Asset Import Checklist + provenance register → manifests and hashes → package/engine handoff |
| Visual quality audit for environment assets, mesh/material polish or VFX framing | `roblox-quality-fiver` | Procedural Environment Lookdev, Environment Lighting, Layered VFX, VFX QA | Fixed-view brief → 3D/PNG evidence → Review Studio comparison → target-device QA |
| AI-assisted VFX recipe/forge, layered variations or effect asset generation | `roblox-ai-vfx-effect-forge` | Custom VFX, Sprite Art, Layered VFX, VFX QA | VFX Studio recipe/flipbook → native preview inspection → target-engine handoff |
| Cross-studio model/texture/audio imports, provenance, versions or checksums | `roblox-asset-pipeline-engineer` | Detailed Modeling, Blender Creature, VFX, SFX, Creative Studio | Asset Import Checklist + provenance register → manifests/hashes → package and engine handoff |
| Visual quality audit for environment assets, mesh/material polish or VFX framing | `roblox-quality-fiver` | Procedural Environment Lookdev, Environment Lighting, Layered VFX, VFX QA | Fixed-view brief → 3D/PNG evidence → Review Studio comparison → target-device QA |
| Original anime-style attack, impact frame or 2D flipbook | `roblox-ai-anime-vfx` | AI VFX Effect Forge, Sprite Art, Custom VFX, VFX QA | VFX Studio flipbook → frame/alpha check → Roblox emitter handoff |
| New gameplay particle effect or visual accent | `roblox-custom-vfx` | AI VFX Effect Forge, Layered VFX, Sprite Art, VFX QA | VFX Studio/recipe → Roblox runtime adapter → Review Studio |
| Sprite sheet, flipbook, texture animation or atlas | `roblox-sprite-art-director` | Custom VFX, AI VFX, VFX QA | VFX Studio → atlas/alpha/frame QA → import handoff |
| Automated VFX inspection, revision critique or comparison | `roblox-vfx-qa-engineer` | Custom VFX, AI VFX, Layered VFX, Performance companion | Review Studio inspect → focused patch → immutable comparison |
| A game sound, impact, movement or magic SFX | `roblox-sfx-designer` | Audio Cinematic Director, Creative Studio | SFX recipe → WAV telemetry → matched-level human audition → Roblox Audio API handoff |
| Cinematic audio timing or synchronized sound layers | `roblox-audio-cinematic-director` | SFX Designer, Cutscene Director | Cue sheet → SFX Studio → Creative Studio/Effects Pipeline timeline |
| Boss defeat, phase transition or victory payoff | `roblox-boss-defeat-game-feel` | Detailed Modeling, Animation Rig, Custom VFX, SFX, Cutscene | One event ID via Creative Studio → Review Studio → server/target game QA |
| Treasure chest open/reward reveal | `roblox-chest-reward-reveal` | Detailed Modeling, Animation Rig, Custom VFX, Audio, Asset Pipeline | Blender chest helper → Creative Studio bundle → secure reward handoff |
| Cutscene prop, cinematic beat or character presentation | `roblox-cutscene-director` | Animation Rig, Detailed Modeling, Custom VFX, Audio | 3D source + cue plan → Creative Studio; camera/control lifecycle checked in game |
| Magic spell with charge, impact, reactions or lingering area | `roblox-spellcraft-game-feel` | Character Abilities/Combat companion, Custom VFX, SFX, Animation Rig | Spell beat sheet → visual/audio asset event → Effects Pipeline; damage/hit truth stays server-side |
| Dash, dodge or burst movement that feels slow/slippery | `roblox-dash-game-feel` | Animation Rig, Custom VFX, SFX, Camera/Movement companion | Dash tuning sheet → afterimage/line/audio cues → local presentation helper → multiplayer/performance QA |
| Whole event with geometry + VFX + SFX | `sculta-creative-studio` | The narrow domain specialists above | `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>` |
| Persistent timeline with imported artist files, render jobs and review | `sculta-effects-pipeline` | Effects Director, VFX/SFX specialists | Effects Pipeline browser/MCP → render → get_result → inspect → compare |
| Review PNG/audio/video before final delivery | `sculta-vfx-sfx-review` | VFX QA, SFX Designer | Review MCP; human approval remains independent |

## One studio or several?

- **3D-only:** Use 3D Studio/Blender and the asset pipeline. Do not create empty VFX/SFX layers to force a combined bundle.
- **VFX-only:** Use VFX Studio and Review Studio. The result is an engine-neutral PNG/recipe, not a live Roblox effect until imported and verified.
- **SFX-only:** Use SFX Studio for synthesis/preview and human listening. Current short-form WAV tools cannot reach the repository's 50 MB final-media floor for ordinary brief game cues; do not label these previews as compliant finals.
- **Combined event:** Use Creative Studio when the request needs a deterministic one-shot multi-asset package. Use Effects Pipeline when a persistent timeline, human imports, revision history or artist UI is needed.
- **Final approval:** Automated validators and Review Studio reports are evidence, not aesthetic sign-off. A human must review the model/texture and audition sound; Roblox runtime import, playback and device testing remain separate.

## Companion skill source

The 23 Roblox specialists are mirrored from [NexusDigitalStudioPK/roblox-studio-pro-skills](https://github.com/NexusDigitalStudioPK/roblox-studio-pro-skills). THE STUDIOS adapter sections map them to local Python generators and handoff limits. If a specialist references a missing Roblox gameplay system, load the source specialist from that companion library; do not invent a local implementation.

## Source-of-truth rule

- The 3D, VFX and SFX generator code remains the implementation source of truth.
- Creative Studio coordinates a cross-domain event; it does not duplicate generators.
- Effects Pipeline owns persistent VFX/SFX project operations and timelines.
- Review Studio owns immutable media inspection/comparison.
- Roblox gameplay scripts own movement, damage, cooldowns, rewards and server validation.

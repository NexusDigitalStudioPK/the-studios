---
name: roblox-ai-anime-vfx
description: >
  Creates original anime-inspired 2D and 2.5D visual effects for Roblox using AI-assisted
  image generation, sprite-sheet planning, flipbooks, layered textures and Studio-native
  rendering. Covers slashes, impact frames, auras, explosions, lightning, energy waves,
  elemental effects and ability sequences. Routes secure gameplay triggers and sound to
  roblox-custom-vfx and the existing builder.
---

# Roblox AI Anime VFX — 2D Art-to-Effect Production Skill

## Mission

Create striking, readable, original anime-inspired VFX for Roblox by treating every effect as a small art-production pipeline: define the gameplay beat, generate or draw source artwork, clean and slice it into animation frames, assemble it in Roblox, synchronize it with gameplay/audio, optimize it, and prove cleanup.

This skill is inspired by YorusDevs' Reel [how i make anime effects for my roblox game with ai](https://www.instagram.com/reel/DfYRdjQGYwQ/) and the linked tutorial [How Opus 5.5 drew every visual effect in my Roblox game](https://youtube.com/watch?v=7VQpF5ERE0M). The Reel caption confirms AI-drawn effects; search-visible tutorial text describes AI drawing effects such as slashes, explosions, auras and lightning without manually painting. The full video playback/transcript could not be independently extracted in this run. Therefore, this is an original production workflow based on the stated technique and Roblox engineering practice—not a claim to reproduce the creator's exact prompts, proprietary process, or software settings.

**Default budget: $0 / 0 Robux.** Use tools and local software the user already has. Never require paid AI credits, subscriptions, plugins, asset packs, or uploads. If a free tier, export, or generation limit is uncertain, label it UNKNOWN and provide a local/manual fallback.

## When to use

- Create anime-style combat effects with AI-generated 2D artwork.
- Build sprite sheets / flipbooks for slashes, bursts, elemental attacks, auras, impacts or energy waves.
- Replace generic particle spam with authored hero shapes and layered 2D/2.5D animation.
- Create an art-to-Roblox pipeline that can be reused across a game's abilities.
- Improve existing effects while preserving their gameplay timing, server authority and visual style.

For general gameplay VFX/SFX architecture and existing templates, always combine with `../roblox-custom-vfx/SKILL.md`. For live place edits, use `../roblox-game-builder/SKILL.md` and read `../AGENT_EXECUTION_CONTRACT.md`.

## Non-negotiable rules

1. Inspect the actual place, ability scripts, existing VFX controllers, animation markers, assets, remotes and quality settings before editing.
2. Build original artwork. Use the Reel as inspiration, not permission to copy its frames, exact effects, branding, audio, or another game's protected assets.
3. Never send private game code, credentials, player data or unpublished assets to an external AI service without explicit authorization.
4. Do not assume AI-generated images are automatically Roblox-ready. Validate alpha, dimensions, frame alignment, texture readability, file size, import constraints and license/usage terms.
5. Keep gameplay outcomes server-authoritative. Clients render only cosmetic effects from validated, allowlisted effect IDs.
6. No arbitrary client-supplied image IDs, asset paths, class names, instance paths, code, particle counts or effect parameters.
7. Respect the existing $0 / 0 Robux budget. No paid generation or external asset purchases.
8. Never publish, mass-replace assets, overwrite existing effect systems or make broad destructive edits without required approval.
9. Do not claim a generated image, uploaded asset, Studio import, playtest or performance improvement occurred unless it actually did.
10. No guaranteed performance, virality, retention, CCU or revenue outcomes.

## Production pipeline

### 1. Inspect and define the effect brief

For each production effect, use `../templates/VFX-SFX-CUE-SHEET.csv` and `../templates/ANIMATION-BEAT-SHEET.csv` to synchronize visual frames, animation markers and audio. Register source artwork and audio in `../templates/ASSET-PROVENANCE-REGISTER.csv`.


For the requested ability, identify:
- Gameplay trigger and authoritative source.
- Wind-up, charge, release, impact, aftermath and cleanup timing.
- Actual hitbox radius/duration/direction from server gameplay.
- Character rig, attachment points, animation markers and camera system.
- Existing VFX/SFX controllers, remotes, asset folders and cleanup conventions.
- Target devices, quality tiers, reduced-motion settings and current performance baseline.

Write a one-page effect brief:
- Effect name / allowlisted ID.
- Theme and original visual identity.
- Main silhouette and secondary details.
- Palette, contrast and transparency.
- Frame count, canvas dimensions and intended playback duration.
- World-space / screen-space / billboard / surface use.
- Attachment/origin and direction.
- SFX beat sheet.
- Performance budget and cleanup lifetime.
- Asset source and license/provenance.

### 2. Design the artwork as layers

Do not ask an image model for a complete opaque screenshot of a game scene. Generate isolated, transparent visual elements with clear silhouettes and consistent framing.

Recommended layer roles:
- **Hero shape:** the readable slash, arc, sigil, burst, wave or elemental silhouette.
- **Energy body:** internal glow, gradient or secondary contour.
- **Motion accents:** streaks, ribbons, sparks, petals, embers, droplets or fragments.
- **Impact detail:** short-lived radial lines, debris, ring or flash.
- **Atmosphere:** optional low-density motes/smoke/embers.
- **Ground/environment accent:** optional decal/ring/crack, only when gameplay allows it.

Generate each role separately when compositing provides better control. Keep a consistent canvas, origin, palette and scale across a sequence. Avoid text, logos, UI, characters, backgrounds, watermarks, fake transparency checkerboards and baked-in shadows unless explicitly wanted.

### 3. Prompt for animation-ready assets

Use prompts that specify production constraints, not only style. Example prompt template:

> Create an original 2D anime action VFX sprite for a Roblox game. Subject: [single effect element]. Composition: isolated centered silhouette on a genuinely transparent background, square canvas, consistent pivot at [location], no character, no environment, no text, no logo, no watermark, no UI, no fake checkerboard. Style: hand-inked cel-animation energy art, decisive black/dark contour where appropriate, controlled [palette], crisp readable shape at small on-screen size. Design for [N] sequential animation frames: preserve the same visual identity, scale and origin; change only [specific motion]. Export each frame separately or as a perfectly aligned uniform sprite sheet with equal cells, no gutters, no labels and no borders.

For an individual frame, describe its exact beat (anticipation / expansion / peak / breakup / fade). For a sprite sheet, specify grid dimensions and equal cell size before generation; inspect every cell for consistent alignment. Do not assume a single generated image is an animation.

### 4. Choose the correct representation

Use the simplest representation that delivers the desired result:

| Representation | Best use | Key checks |
|---|---|---|
| Flipbook / sprite sheet | Hand-drawn slash, impact burst, flame shape, aura pulse | Equal frames, frame order, frame rate, alpha, sheet dimensions |
| Decal / texture | Static sigil, ground mark, rune, UI icon | Readability, transparency, tiling, surface scale |
| BillboardGui / SurfaceGui image | Camera-facing or surface-aligned 2D art | Facing, scale, depth sorting, mobile readability |
| ParticleEmitter texture | Repeated petals, sparks, embers, small fragments | Rate, lifetime, spread, speed, overdraw |
| Beam / Trail | Continuous arcs, weapon paths, dash streaks | Attachment positions, lifetime, width curve, active window |
| Mesh / Parts + TweenService | 2.5D rings, waves, crescents, impact geometry | Collision/query/shadow settings, tween cleanup |
| Layered hybrid | Hero flipbook plus 3D accents and particles | Layer timing, draw order, performance |

Prefer flipbooks for authored hand-drawn hero shapes; use ParticleEmitters for supporting particles rather than trying to make every effect from particles. Do not force a flipbook if a Trail or Beam is a better fit.

### 5. Prepare and validate sprite sheets

For each sheet:
- Record source dimensions and intended rows/columns.
- Verify width and height divide evenly by the grid.
- Ensure each cell contains exactly one frame with no bleed into neighbors.
- Keep the pivot / visual center consistent across frames.
- Check alpha edges for halos, black matte or white matte.
- Remove stray pixels and accidental background.
- Confirm frame order; create a contact sheet for visual review.
- Check legibility at actual in-game size, not just full resolution.
- Export a lossless source copy and a Roblox-ready derivative when needed.
- Track source file, generation method, author, date, license and any edits.

If the image tool returns only a flat image, do not call it a sprite sheet or claim animation. Either generate frames separately, use local editing software already available, or fall back to Studio-native procedural effects.

### 6. Import and assemble in Roblox Studio

Before importing, check current Roblox documentation for supported image/texture constraints, asset moderation, upload ownership and any current import limits. Never invent an upload API or asset ID.

Use the existing project's asset folder and controller. If none exists, propose a minimal, additive structure such as:
- `ReplicatedStorage/Assets/VFX/Textures/<EffectName>`
- `ReplicatedStorage/Shared/VFX/<EffectName>Config`
- Client-local controller / transient effects folder in the established project location.

Adapt to the real DataModel; do not create duplicate folders, remotes or controllers if equivalents already exist.

For flipbook playback:
- Use Roblox's supported flipbook/sprite-sheet particle workflow only after verifying current API/property names and constraints in official docs.
- Configure sheet layout, frame selection/playback mode, frame rate and lifetime based on the imported sheet.
- For GUI-based flipbooks, update image crop/offset deterministically and stop at the intended final frame.
- If the project uses a custom frame controller, validate frame indices and avoid per-frame allocations or unbounded connections.

Never guess property names. If a specific flipbook feature is unavailable in the current Studio/API, use an explicit GUI frame sequence or a pre-rendered animated asset only if the current Roblox pipeline supports it.

### 7. Compose the effect sequence

A polished effect has readable timing:
1. **Anticipation:** brief silhouette cue or small gathering motion.
2. **Charge:** energy builds; supporting layers converge.
3. **Release:** directional hero shape follows the actual attack vector.
4. **Impact:** brief high-contrast hit shape and impact sound after server validation.
5. **Aftermath:** fragments/motes decay with a controlled tail.
6. **Cleanup:** every temporary image, part, emitter, beam, tween, connection and sound is stopped or destroyed.

Keep each layer's job distinct. Avoid constant motion with no focal point, excessive bloom, opaque full-screen overlays, white flashes, long camera shake, particle spam and multiple competing hero silhouettes.

### 8. Synchronize gameplay and SFX

Use the existing animation markers (for example Charge, Release, Impact, Recover) where available. Avoid arbitrary wait chains for critical sync. Server validates ability state, cooldown, range, target and hit result; only then should it broadcast an allowlisted cosmetic event.

Audio should follow the same beat sheet:
- soft pre-cue;
- rising charge;
- directional release whoosh;
- impact body + crisp transient;
- material-specific detail;
- short decay.

Use only verified, permitted Roblox audio IDs (original, user-owned, Roblox-approved or clearly licensed). Never rip the Reel's audio or invent asset IDs. Respect current volume controls and existing SoundGroups.

### 9. Quality tiers and accessibility

Provide High / Medium / Low and Reduced Motion behavior:
- High: full hero animation, secondary accents and restrained atmosphere.
- Medium: reduce secondary particles, layers and lights.
- Low: preserve the hero silhouette and essential gameplay cue; remove decorative extras.
- Reduced Motion: remove camera shake, strong FOV changes, excessive screen movement and flashing; retain clear attack/impact information.

Respect existing player settings and `GuiService.ReducedMotionEnabled` where available. Do not introduce a competing settings menu. Ensure important telegraphs remain readable without color alone.

### 10. Performance, cleanup and tests

Define per-effect budgets for:
- Active flipbooks / image instances.
- Particle emitters and particles.
- Beams, trails, lights and transparent layers.
- Sound voices and camera effects.
- Maximum lifetime and concurrent instances.

Use client-local transient visuals, non-colliding/non-touching/non-querying parts, no unnecessary shadows, Debris or bounded pools. Profile before introducing pooling or complex batching.

Test:
- Trigger, cancel, miss, hit, interruption and cooldown rejection.
- Multiplayer replication and simultaneous abilities.
- R6/R15, missing attachments and respawn.
- All quality tiers and reduced motion.
- Mobile/low-end device readability and frame rate where available.
- SFX distance, music on/off and volume changes.
- Cleanup after max lifetime, player leave and character respawn.
- Malformed payload, arbitrary asset ID attempt, spam and out-of-range request.

Inspect console, hierarchy, screenshots, active-instance counts and profiler evidence. Repair observed defects.

## Anime attack impact-frame playbook

When the requested effect is a decisive anime-style strike, also load `templates/anime-attack-impact-frame.md`. This adds a reusable staged recipe based on the Reel [“How to make an attack like in anime”](https://www.instagram.com/reel/Deidw81hnmg/): target read, offset orange afterimage, directional burst lines, hero impact and controlled breakup. The source page exposed the Reel title and comments but not the playable frames; the recipe clearly labels the white-target/orange-silhouette cue as comment-derived and does not pretend to reproduce the exact video.

Use the playbook as an additional composition recipe, not a replacement for this skill's art-to-Roblox pipeline or `../roblox-custom-vfx/SKILL.md` architecture. Preserve server-confirmed hit triggers, client-only cosmetics, allowlisted effects, strict cleanup, quality tiers and reduced-motion behavior. In particular, do not imitate the rapid flashing criticized in the Reel's comments: no full-screen strobe or repeated high-contrast flash sequence.

## Specialist routing

- General VFX/SFX architecture, server-authoritative broadcast, cleanup, accessibility: `../roblox-custom-vfx/SKILL.md`.
- Live Studio implementation: `../roblox-game-builder/SKILL.md`.
- Ability state, hitboxes and cooldowns: `../roblox-character-abilities/SKILL.md` and `../roblox-gameplay-systems/SKILL.md`.
- Animation markers and rigs: `../roblox-animation-rig/SKILL.md`.
- Detailed 3D hero meshes or props: `../roblox-detailed-modeling/SKILL.md`.

## Required completion report

- Target place / Studio instance and inspected paths.
- Effect brief and beat sheet.
- Original artwork assets generated/used, source files, frame count, dimensions, alpha and provenance.
- Representation chosen and reason.
- Exact Roblox assets/instances/scripts changed.
- Server/client ownership and remote validation.
- SFX sources and sync markers.
- Quality tiers, reduced-motion path and performance budget.
- Tests run, console findings, cleanup evidence and devices tested.
- Saved vs published state.
- Actual cost ($ / Robux) and remaining unknowns.

Do not say an effect is finished because an image exists. It is finished only when it is correctly imported, assembled, triggered, synchronized, tested and cleaned up in the actual place.


## Research and platform baseline

Use the repository's central [research library](../research/README.md) and [skill research matrix](../research/SKILL-RESEARCH-MATRIX.md) as the shared evidence index. Re-check current Creator Hub documentation for image/texture import limits, animation properties, audio APIs and reduced-motion support before implementation. Relevant official references:
- MicroProfiler: https://create.roblox.com/docs/performance-optimization/microprofiler
- Performance optimization: https://create.roblox.com/docs/performance-optimization
- Animator reference: https://create.roblox.com/docs/reference/engine/classes/Animator
- Client-server security boundary for cosmetic event triggers: https://create.roblox.com/docs/scripting/security/client-server-boundary

Use generated artwork as an asset source, not proof of an in-game effect. Verify alpha, frame alignment, import, provenance, low-end readability, frame timing, and cleanup in Studio. Research-derived design guidance is not a guarantee of engagement, retention or performance. Separate verified facts, observations, research, hypotheses and unknowns; never invent asset IDs or test results.


## THE STUDIOS execution adapter

This specialist is integrated with THE STUDIOS asset pipeline. Read the local execution contract at `../AGENT_EXECUTION_CONTRACT.md` and inspect the current studio code before production.

**Studio route:** vfx + creative + review

Use the matching generator or shared pipeline; preserve source files and use a new output directory. For a combined event, use `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>`. For a persistent VFX/SFX timeline, use `python -m studios.effects_pipeline.server` and its MCP server. For review, use `python -m studios.review.mcp_server`.

THE STUDIOS creates and inspects asset source/output packages; it does not control an open Roblox Studio session, upload assets to Roblox, edit a live place or publish an experience. Roblox runtime instructions in this skill are a handoff contract for the user or a separately connected Roblox Studio agent.

Respect the 50,000,000-byte final-media policy and the current renderer limits. Development previews are not production finals; do not pad media to satisfy the size floor. See `docs/effects-quality-standard.md` and `studios/media_policy.py`.

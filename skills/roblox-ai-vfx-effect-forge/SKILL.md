---
name: roblox-ai-vfx-effect-forge
description: >
  Turns a visual-effects idea or reference into original AI-assisted Roblox VFX through
  effect briefs, prompt-directed artwork, procedural fallbacks, layered Studio assembly,
  iterative visual critique, safe gameplay integration, and performance verification.
---

# Roblox AI VFX Effect Forge

## Mission

Turn an idea, screenshot, or short-form creator reference into a polished, original Roblox visual effect. Treat AI as an art and iteration assistant—not as a magic button that outputs a finished Roblox effect. The deliverable is a working, timed, optimized effect in the actual experience, with source assets, implementation notes, and test evidence.

This skill is inspired by the public Reel by [@yorusdevs](https://www.instagram.com/reel/Dfp-ayBl5fw/), whose caption says their AI drew multiple game effects and points to a longer YouTube video. The Reel's caption and metadata were accessible, but its video playback was not; therefore, this skill captures the broad AI-assisted VFX concept and does not claim to reproduce the creator's exact tools, prompts, assets, or steps.

**Default budget: $0 / 0 Robux.** Prefer tools and software the user already has, open-source/local workflows, and Roblox-native procedural effects. Never make a paid AI subscription, paid plugin, asset pack, or external upload service a requirement. If a free tool's current limits are unknown, label them unknown and offer a no-cost fallback.

## When to use

- User wants AI to design or draw multiple VFX for a Roblox game.
- Turn an ability concept, mood board, screenshot, or reference clip into a reusable effect.
- Create slashes, magic circles, elemental attacks, explosions, portals, trails, auras, impacts, UI effects, environmental ambience, or reward reveals.
- Build an iterative AI art → Roblox assembly → screenshot critique → revision workflow.
- Replace placeholder particles with designed, cohesive hero effects.

Use `../roblox-ai-anime-vfx/SKILL.md` for anime 2D/2.5D flipbook-specialist work; use `../roblox-custom-vfx/SKILL.md` for canonical gameplay networking, SFX, cleanup and runtime architecture. For live place changes, route through `../roblox-game-builder/SKILL.md` and obey `../AGENT_EXECUTION_CONTRACT.md`.

## Core operating principles

1. Inspect the actual place and existing VFX system before designing or editing.
2. Convert vague requests into a short visual brief and a measurable acceptance checklist.
3. Generate isolated, original assets—not screenshots of a whole game scene—unless a full scene concept is explicitly requested.
4. Prefer a small number of readable layers with clear roles over particle spam.
5. AI artwork is optional. If image generation is unavailable, use Studio-native Parts, Attachments, Beams, Trails, ParticleEmitters, UI gradients, and TweenService.
6. Never claim that an image is animated, transparent, imported, or playable unless it has been checked.
7. Gameplay remains server-authoritative; clients render only allowlisted cosmetic effects after validated gameplay events.
8. Keep all work within the user's $0 / 0 Robux constraint unless they explicitly change it.

## Workflow

### 1. Inspect before designing

Read the execution contract. Identify the target `studio_id`, current place hierarchy, existing VFX/SFX modules, remotes, attachment conventions, ability state, animation markers, asset ownership, quality settings, and cleanup strategy. Search before creating folders or controllers. Preserve existing names and architecture.

If Studio is not connected, do not claim to inspect or modify the live place. Produce the brief, asset plan, and code proposal with the exact live-validation blocker stated.

### 2. Write an effect brief

For every effect, define:

- **Effect ID:** stable, allowlisted identifier.
- **Gameplay purpose:** what the player should understand or feel.
- **Visual hook:** one dominant silhouette or motion idea.
- **Style:** match the existing game's art direction; do not impose anime, realistic, cartoon, or neon style by default.
- **Palette and contrast:** primary, secondary, accent, background interaction.
- **Beat sheet:** anticipation, charge, release, impact, aftermath, cleanup; omit beats that do not fit.
- **Representation:** 2D flipbook, decal, GUI image, ParticleEmitter, Beam, Trail, mesh/parts, or hybrid.
- **Scale and orientation:** world/screen space, origin, facing, attack vector, target dimensions.
- **Timing:** exact intended duration and the event/marker that starts each beat.
- **Device tier:** High, Medium, Low and Reduced Motion behavior.
- **Budget:** concurrent instances, particle rate/count, lights, transparency layers, lifetime and sound voices.
- **Provenance:** source prompt, generated asset, author/tool, date and permitted usage.

Ask one concise question only if a missing choice materially changes the design. Otherwise make a reversible, clearly stated assumption.

### 3. Plan assets as a layer stack

Use distinct layers with one responsibility each:

| Layer | Role | Common representations |
|---|---|---|
| Hero silhouette | The effect's recognizable shape | Flipbook, mesh, GUI image |
| Core energy | Inner glow, heat, magic or energy body | Texture, particles, mesh |
| Motion accents | Direction, speed and flow | Trail, Beam, streak sprites |
| Impact detail | Brief hit confirmation | Ring, burst, fragments |
| Atmosphere | Supporting sparks, embers, mist or motes | ParticleEmitter |
| Ground / world mark | Optional spatial cue | Decal, surface effect, mesh |

Do not add every layer automatically. The hero silhouette must remain readable at normal gameplay camera distance and on a small screen.

### 4. Generate artwork with production prompts

Use an image model only when available at no cost within the user's constraints. Keep prompts specific about output properties:

**Reusable prompt template**

> Create one original, production-ready 2D visual-effects element for a Roblox game. Effect: [describe one element]. Visual style: [match the supplied style reference without copying protected characters, logos, or exact artwork]. Composition: isolated, centered, readable silhouette; transparent background if supported; no text, UI, character, scenery, watermark, border, or fake checkerboard. Palette: [colors]. Lighting: [controlled glow/edge]. Canvas: [dimensions/aspect]. Pivot: [center/origin]. It must remain legible when displayed at [in-game size]. This is [one static element / frame N of a sequence]. Keep shape language, scale and pivot consistent with the other frames.

For a sequence, request each frame separately or a uniform grid with explicit rows, columns, equal cell dimensions, and frame order. Do not assume a single still image is an animation. If true transparency is unavailable, remove the background locally or switch to a Roblox-native procedural representation.

Never upload private source code, player data, unpublished assets, or credentials to an external service without explicit permission. Check the generator's terms and asset provenance before production use.

### 5. Inspect and prepare every asset

Before import:

- Verify file type, pixel dimensions, aspect ratio, alpha channel and actual transparent pixels.
- Detect fake checkerboards, matte halos, stray pixels, unintended text and watermarks.
- Check edges against both light and dark in-game backgrounds.
- For sprite sheets, verify grid divisibility, equal cells, frame order, no gutters/bleed, and stable pivot.
- Preview at actual gameplay size and camera distance.
- Keep an untouched source and a clearly named Roblox-ready derivative.
- Record source and usage terms; do not invent Roblox asset IDs or claim an upload succeeded.

If the asset fails, revise the prompt or use procedural Studio geometry. Do not ship a visibly flawed asset just because generation completed.

### 6. Assemble in Studio

Choose the simplest representation that matches the brief:

- **ParticleEmitter:** repeated small elements, sparks, embers, dust and debris.
- **Beam / Trail:** continuous paths, weapon arcs, tethers and dash streaks.
- **Parts / meshes + TweenService:** rings, shockwaves, crescents, portals and controlled 3D motion.
- **ImageLabel / BillboardGui / SurfaceGui:** authored 2D art in screen, camera-facing or surface space.
- **Flipbook:** sequential hand-drawn frames when the current Roblox workflow supports the required sheet layout and playback.
- **Hybrid:** one hero representation plus restrained supporting accents.

Verify current Roblox API names and property behavior in official documentation before writing code. Never guess property names or asset import limits. Reuse the project's existing folders, controllers, remotes, and pooling/cleanup conventions. Do not install duplicate systems.

### 7. Integrate with gameplay safely

- Server validates ability state, cooldown, range, hit result and target.
- Server broadcasts only a small typed payload containing an allowlisted effect ID and bounded transform/parameters.
- Client renders cosmetic visuals only; it never decides damage, rewards, purchases, inventory or hit success.
- Reject unknown IDs, oversized values, invalid vectors, arbitrary asset IDs, instance paths, class names and client-provided code.
- Prefer animation markers or explicit gameplay events over arbitrary `task.wait()` chains for critical sync.
- Keep client-only visual instances in a dedicated transient folder and clean them deterministically.

For existing remote and service patterns, follow `../roblox-custom-vfx/SKILL.md`; do not replace its canonical architecture.

### 8. Run the visual critique loop

Use a closed loop for each effect:

1. **Build:** implement the smallest testable effect slice.
2. **Capture:** trigger it in Studio and collect screenshots/video at gameplay camera distance.
3. **Inspect:** evaluate silhouette, readability, timing, composition, style match, clipping, transparency, seams and hierarchy clutter.
4. **Critique:** list concrete defects, each tied to a visible observation—not vague taste.
5. **Patch:** change only the relevant prompt, asset, timing, layer, scale, color, or code.
6. **Re-render:** repeat the same camera, trigger and quality conditions.
7. **Compare:** keep before/after evidence and state what improved or regressed.

A critique must distinguish visual defects from gameplay defects and performance defects. Never state that the effect looks better without comparable evidence. Limit each iteration to a small set of high-impact changes to avoid random prompt drift.

### 9. Performance and accessibility

- Set per-effect limits for active instances, particles, lights, transparent layers and lifetime.
- Use client-local transient visuals, bounded pools only when profiling justifies them, and deterministic cleanup.
- Disable collision, touch, query and shadows on cosmetic parts unless explicitly required.
- Scale down decorative layers for Medium/Low; preserve the primary gameplay cue.
- Reduced Motion removes or softens camera shake, aggressive FOV changes, rapid movement and intense flashes.
- Do not use repeated full-screen white flashes, strobing, long camera shake or screen-obscuring effects.
- Test mobile readability and low-end performance; do not infer performance from desktop alone.

### 10. Verify and report

Test normal trigger, cancel/interruption, hit/miss, cooldown rejection, malformed remote payload, spam, simultaneous players, respawn, player leave, quality tiers, Reduced Motion and maximum-lifetime cleanup. Inspect console output, active instances, screenshots and profiler evidence where available.

Completion report must include:

- Target place and Studio instance; inspected paths.
- Effect brief, layer stack, timing and representation.
- Asset files, dimensions, alpha/frame checks and provenance.
- Scripts/instances changed and server/client ownership.
- Remote validation and SFX/animation sync.
- Quality tiers, accessibility and performance budgets.
- Tests actually run and evidence captured.
- What remains unverified, whether saved or published, and actual cost.

An effect is not complete merely because an AI image exists. It is complete only when the intended asset is assembled, triggered correctly, visually reviewed, tested, and cleaned up in the actual place.

## Peer skills

- `../roblox-ai-anime-vfx/SKILL.md` — specialist 2D/2.5D anime artwork and flipbooks.
- `../roblox-custom-vfx/SKILL.md` — gameplay authority, VFX/SFX runtime and cleanup.
- `../roblox-game-builder/SKILL.md` — live Studio implementation.
- `../roblox-performance-engineer/SKILL.md` — profiling and device budgets.
- `../roblox-automated-qa/SKILL.md` — repeatable verification.

## Starter templates

- `../AGENT_EXECUTION_CONTRACT.md` — required execution and safety contract.
- `../references/vfx-recipes-and-budgets.md` — effect recipes and performance guidance.
- `../../integrations/roblox/vfx_runtime/VFXController.luau` — inspect and adapt the existing client controller; do not install blindly.

## Acceptance

- The brief and acceptance checklist exist before generation or edits.
- Every generated asset is checked for real alpha, dimensions, readability and provenance.
- A procedural fallback exists when AI image generation is unavailable or violates the $0 constraint.
- Live Studio edits reuse the existing VFX architecture and target the correct Studio instance.
- Only server-validated gameplay can trigger allowlisted cosmetic events.
- A screenshot-based critique/patch/re-render cycle is documented.
- Reduced Motion, low-quality settings and cleanup are tested.
- The final report separates verified results from assumptions and blockers.

## Research and platform baseline

- Read `../research/README.md` and `../research/SKILL-RESEARCH-MATRIX.md` for shared evidence and source-quality rules.
- Verify current ParticleEmitter, Beam, Trail, TweenService, texture import and Studio MCP behavior against the official Creator Hub before implementation.
- Use `../references/vfx-recipes-and-budgets.md` as a starting point, then profile the actual place. Do not treat example budgets as universal limits.
- The source Reel is a creative reference only; the accessible caption is not evidence of exact tools or implementation details.

## Sources

- Creator reference: https://www.instagram.com/reel/Dfp-ayBl5fw/
- Roblox Creator Hub — ParticleEmitter: https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter
- Roblox Creator Hub — Beam: https://create.roblox.com/docs/reference/engine/classes/Beam
- Roblox Creator Hub — Trail: https://create.roblox.com/docs/reference/engine/classes/Trail
- Roblox Creator Hub — TweenService: https://create.roblox.com/docs/reference/engine/classes/TweenService
- Roblox Studio MCP setup: https://create.roblox.com/docs/studio/mcp


## THE STUDIOS execution adapter

This specialist is integrated with THE STUDIOS asset pipeline. Read the local execution contract at `../AGENT_EXECUTION_CONTRACT.md` and inspect the current studio code before production.

**Studio route:** vfx + creative + review

Use the matching generator or shared pipeline; preserve source files and use a new output directory. For a combined event, use `python -m studios.creative_studio --brief <brief.json> --output-dir <new-output>`. For a persistent VFX/SFX timeline, use `python -m studios.effects_pipeline.server` and its MCP server. For review, use `python -m studios.review.mcp_server`.

THE STUDIOS creates and inspects asset source/output packages; it does not control an open Roblox Studio session, upload assets to Roblox, edit a live place or publish an experience. Roblox runtime instructions in this skill are a handoff contract for the user or a separately connected Roblox Studio agent.

Respect the 50,000,000-byte final-media policy and the current renderer limits. Development previews are not production finals; do not pad media to satisfy the size floor. See `docs/effects-quality-standard.md` and `studios/media_policy.py`.

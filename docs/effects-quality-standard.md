# Sculta Effects Quality Standard

This is the acceptance contract for generated game VFX and SFX. A PNG/WAV existing is not completion. A generated asset remains a draft until its visual read, sound, in-game scale and mix context have been reviewed.

## 0. Mandatory final media delivery size

Every generated final media asset must be at least **50,000,000 bytes (50 MB)**. This applies individually to each final VFX atlas/flipbook, each generated audio master, each generated audio stem and the final event mixdown. It does not apply to preview-only images, preview HTML, manifests, scripts, reports or imported human source files.

The pipeline enforces this before marking a render complete. An undersized file is a failed deliverable, not a pass with a warning. The agent must improve the real source output—texture resolution/detail/frame content or genuine audio duration/quality—and render again. Never append random bytes, duplicate media, inflate metadata or otherwise pad an asset to satisfy the threshold. File size is not a substitute for artistic quality; all visual, audio and target-engine review gates still apply.

The default is `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000`. The 50 MB requirement can create very large textures and extremely long audio files; agents must account for memory, disk, project quota and render-time limits before choosing settings. If the requested effect cannot reasonably produce a useful 50 MB asset, report the constraint honestly instead of manufacturing filler.

## 1. Art direction before generation

Every event brief records gameplay meaning, actor/target, material, scale, world units, camera distance, screen footprint, environment brightness, timing (anticipation/contact/peak/decay/cooldown), loop/one-shot mode, target engine and performance budget.

Write one sentence for the visual motion and one for the audio identity. If the effect could be swapped with any other game event without changing its meaning, it is not designed specifically enough.

## 2. VFX acceptance

### Read and composition

- Read the effect as a thumbnail at the intended gameplay camera distance before inspecting fine detail.
- Establish one primary silhouette and one dominant motion direction. Secondary elements support, not obscure, the primary read.
- Use separate layers with separate jobs and timing. A heavy impact can use a short contact flash, thin fast pressure ring, slower wider dust and ballistic debris. A projectile needs a trail, not a centered explosion.
- Reserve negative space around the gameplay subject. Use contrast to guide attention rather than filling every pixel with bloom.
- Choose blend mode per material: additive for hot energy/sparks, alpha for smoke/dust/mist and translucent surfaces. Additive is not a universal “make it pop” switch.
- Use a deliberate palette. Material colors must remain distinguishable from the environment and other concurrently active events.

### Motion and temporal coherence

- Motion must have acceleration, drag, direction and size evolution that fit the material. Fire rises and breaks into tongues; smoke billows and shears; dust hugs the floor; sparks travel ballistically; liquid forms sheets, droplets and ripples.
- Randomness must be deterministic per seed and coherent across adjacent frames. Never regenerate particle topology independently each frame.
- A loop must be periodic in position, orientation, size and opacity. A projectile trail, impact, explosion, poison spit or lightning strike is a one-shot unless a specific cyclic treatment has been designed.
- Check first-to-last frame seam on every loop. Do not infer a seamless loop from a manifest flag.
- Look for frozen frames, sudden jumps, popping particles, abrupt cutoff, clipped trajectories, edge-touching alpha and inconsistent frame density.

### Texture and runtime

- Export straight-alpha RGBA unless the target material explicitly requires premultiplication. Keep transparent gutters between atlas cells to reduce filtering/mipmap bleed.
- Check the atlas on both light and dark backgrounds. Inspect alpha fringes and the actual exported texture, not just a screenshot of the preview.
- Choose frame count/FPS/atlas dimensions for expected playback. Higher resolution is not a substitute for a readable silhouette.
- Profile overdraw, particle count, screen coverage and concurrency in the actual engine before shipping.
- The CPU flipbook renderer and engine adapter scaffolds are not a GPU simulation or a native Roblox/Unity/Niagara/Godot project.

### Automated VFX gate

The VFX renderer emits per-frame coverage, bounds, edge coverage, frame-delta and (for loops) seam-difference diagnostics. Warnings must be inspected and explained. A “pass” means no selected objective threshold was crossed; it does not certify artistic quality.

Required evidence:
1. Atlas plus effect manifest.
2. Per-frame quality report.
3. Preview/contact sheet and explicit silhouette/motion review.
4. At least three deterministic variants for a hero effect, compared with all other settings held constant.
5. Target-engine integration check before an engine-ready claim.

## 3. SFX acceptance

### Sound identity

Build a sound from roles, not a pile of presets:

- **Transient:** exact contact, click, crack or ignition. Its timing communicates the event.
- **Body:** weight/size of the material or action.
- **Texture:** grit, splinters, electrical fizz, liquid, cloth, air or breath.
- **Tail:** resonance, debris, reverb-like decay or spatial release.

Every layer needs a reason to exist. Do not stack multiple dominant sub-booms, full-band noise or bright metallic rings simply to make the asset “bigger”.

### Synthesis and mix

- Use appropriate attack/decay/sustain/release and pitch movement for the event. A footstep, UI confirmation, thunder roll and portal cannot share the same envelope.
- Choose oscillators/noise by material. Use band-limited waveforms or oversampling where discontinuous oscillators would alias. Respect the Nyquist limit.
- Use filter sweeps and modulation intentionally; avoid uncontrolled wobble, harsh highs and static broadband noise.
- Keep separate layer stems. Balance layers at matched playback level; do not choose the loudest variant by default.
- Avoid frequency masking between transient/body/texture/tail, particularly repeated low-frequency layers. Leave headroom for dialogue/music and unpredictable gameplay overlap.
- Positional mono is useful for 3D engine spatialization. UI sounds are generally non-positional. Set attenuation, rolloff, concurrency and mixer routing in the target engine.

### Automated SFX gate

Record sample peak, true/sample peak where available, RMS/LUFS where available, crest factor, DC offset, clipping, silence windows, zero-crossing rate, transient locations and spectral summary. Compare revisions at matched perceived level.

Automated checks cannot determine whether a sound feels like metal, wood, glass, water or a believable creature. A human must audition the master and important stems on headphones/speakers, at normal gameplay level and inside the intended mix. The current procedural synth does not create recorded Foley or a professional sound-library recording.

Required evidence:
1. WAV master and separate layer stems.
2. Recipe/manifest, seed, pitch, volume and synthesis parameters.
3. Objective signal report.
4. Matched-level A/B comparison of at least three variants for hero sounds.
5. Actual listening result and contextual in-game test.

## 4. Closed-loop improvement protocol

Use this exact sequence:

1. **Brief:** record event meaning, camera/world scale, style, target engine, timing, performance and mix context.
2. **Template:** copy the closest of the 34 event recipes. Change the event-specific composition; never blindly reuse every default.
3. **Generate:** create first pass with deterministic seed. Generate two alternate seeds for hero events.
4. **Inspect:** call the Effects MCP `inspect_result`; examine its returned native image blocks at native and thumbnail scale. Read every QA warning, inspect WAV telemetry and audition master/stems.
5. **Critique:** write no more than five concrete issues with evidence: frame/time, screen region, metric, layer or audible problem.
6. **Patch:** change only parameters tied to a finding. Hold seed and unrelated settings constant for a clean comparison.
7. **Re-render:** regenerate the changed layer and full composite; call `inspect_result` again and `compare_inspections` with both report paths. Inspect the actual side-by-side and amplified pixel-difference images.
8. **Iterate:** repeat patch → render → inspect → compare. Keep reports and preview snapshots immutable. Stop after five recorded revisions without human direction, or sooner if the quality target passes.
9. **Accept or reject:** do not accept a revision if it regresses readability, timing, mix clarity or runtime cost. Keep a rejected version and the reason.
10. **Integrate:** test at actual camera distance, lighting, frame rate, attenuation, concurrency and gameplay repeat rate.

Limit the agent to five recorded revisions per asset without human direction. If no real preview or listening path is available, leave that review gate open.

## 5. Style direction library

| Style | Visual language | Sound language |
|---|---|---|
| Stylized combat | bold readable shapes, short anticipation, clean silhouettes, controlled sparks | dry attack, shaped body, concise tail |
| Elemental fantasy | clear material palette, directional motion, layered motes and release | material transient plus harmonic/elemental texture |
| Dark/void sci-fi | negative space, sharp rim, restrained emissive detail, phase motion | sub/low resonance plus filtered air and bright transient |
| Cartoon/comic | graphic arcs, impact stars, readable timing and squash/stretch | exaggerated transient, tuned body, short designed tail |
| Realistic-inspired | varied scale, turbulence, ballistic motion and restrained brightness | layered transient/body/texture with material-dependent resonance |
| Stealth/UI | low screen occupancy, short controlled shimmer | quiet, precise, non-fatiguing and non-positional where appropriate |

## 6. Research-informed design notes

The renderer is a compact procedural authoring tool, not a solver implementing the papers below. These publications inform design choices:

- Schechter and Bridson, “Evolving Sub-Grid Turbulence for Smoke Animation” (SCA 2008), discusses multiscale turbulent detail and evolving eddies for smoke. This supports coherent multi-scale motion rather than frame-independent noise. [Paper](https://www.cs.ubc.ca/~rbridson/docs/schechter-sca08-turbulence.pdf)
- Selle, Mohr and Chenney, “Cartoon Rendering of Smoke Animations” (NPAR 2004), addresses temporal coherence and primitive evolution for flicker-free stylized smoke. [Paper DOI](https://doi.org/10.1145/987657.987666)
- Menexopoulos, Pestana and Reiss, “The State of the Art in Procedural Audio” (JAES, 2023), surveys procedural-audio approaches, controllability and quality challenges in interactive media. [Paper](https://doi.org/10.17743/jaes.2022.0108)
- Zong, Garcia-Sihuay and Reiss, “A Machine learning method to evaluate and improve sound effects synthesis model design” (AES Audio for Games, 2024), explores systematic evaluation/parameter estimation for synthesis models. Sculta currently uses deterministic telemetry, not their learned evaluation method. [AES paper](https://aes.org/publications/elibrary/elibrary-page/?id=22417)

These sources are guidance, not a claim that Sculta reproduces their simulations or models.


## Mandatory 50 MB final-media rule

Every generated final media file must individually be at least **50,000,000 bytes (50 MB)**. This applies to final VFX atlases/flipbooks, generated audio masters, every generated audio stem, event mixdowns, and supported final video/3D deliverables. Preview-only images/HTML, manifests, reports, scripts, adapters and imported human-created source files are exempt. The rule is enforced in both standalone VFX/SFX generators and the unified Effects Pipeline through `studios.media_policy`; MCP configs set `SCULTA_EFFECTS_MIN_MEDIA_BYTES=50000000` (override only deliberately). An undersized generated file is a failed deliverable. Never append dummy bytes, duplicate content, inflate metadata or otherwise pad files. Increase genuine resolution/detail, frame content, audio duration/quality or model detail, then render again. ZIP/source packages are software distribution artifacts, not media assets, and are not subject to the 50 MB-per-media-file floor. Human visual review, audio audition and target-engine validation remain mandatory.


### Important SFX compatibility limit under the 50 MB rule

Uncompressed mono 16-bit WAV requires about **566.90 seconds at 44.1 kHz** or **520.84 seconds at 48 kHz** to reach 50,000,000 bytes. The current short-form preset renderer is capped at 20 seconds and the universal recipe exporter at 10 seconds. They therefore cannot currently produce a compliant final SFX master/stem under this rule; export is rejected before writing undersized audio. Do not lower the floor, append silence, loop duplicate hits or pad files. A long-form, genuinely sustained audio renderer is required before final SFX delivery can be supported. Recipe evaluation/preview remains available, but it is not a final deliverable.

# THE STUDIOS — Agent Execution Contract

This is the execution contract for every skill under `skills/`. The repository is an asset-production toolkit for 3D models, VFX and SFX. It is not a live Roblox Studio controller or a game-publishing service.

## 1. Route before acting

- Read `skills/studio-specialist-registry.json` and `skills/STUDIO-ROUTER.md`.
- Load only the smallest specialist set needed for the requested deliverable.
- Use `python -m studios.skill_catalog list --studio <three_d|vfx|sfx|creative|effects_pipeline|review>` to inspect available routes.
- Keep the skill's creative/design responsibility separate from generator responsibility and target-engine implementation.
- For combined game events, use Creative Studio or Effects Pipeline rather than running unrelated generators with disconnected timings.

## 2. Inspect and preserve

- Inspect existing code, asset sources, output directories and tests before editing.
- Write generated work under a new, user-approved output directory. Never overwrite the user's source/model/texture/audio.
- Preserve editable source, seeds, manifests, project IDs, revision reports and hashes.
- Treat uploaded/imported human media as immutable originals unless the user explicitly requests editing.
- Do not silently replace an existing VFX/SFX service, template, asset or pipeline.

## 3. Actual studio commands

Run from the repository root with Python 3.10+:

```bash
python -m studios.three_d.three_d_studio generate --script model.sculta --output-dir output/3d
python -m studios.vfx.vfx_studio generate --preset impact --frames 16 --resolution 128 --columns 4 --fps 24 --seed 7 --engine roblox --output-dir output/vfx/impact
python -m studios.sfx.sfx_studio generate --preset impact --sample-rate 44100 --seed 7 --output-dir output/sfx/impact
python -m studios.creative_studio --brief examples/creative-studio/heavy-impact.json --output-dir output/events/heavy-impact
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
python -m studios.effects_pipeline.mcp_server
python -m studios.review.mcp_server
```

Use each generator's `--help` and the relevant README for the current argument contract. The shared Effects Pipeline calls the standalone generators; do not reimplement renderers in the orchestration layer.

## 4. Capability truth

- **3D Studio:** writes source and manifests, validates GLB structure, and can generate primitive fallback geometry without an external Sculta CLI. The standalone fallback is a placeholder, not organic sculpting, advanced retopology, UV authoring, rigging, decimation or automatic LOD production. Complex meshes require a verified external Sculta/Blender workflow or human-authored import.
- **VFX Studio:** creates deterministic CPU-rendered transparent PNG flipbooks and engine-neutral recipes/manifests. It is not a real-time GPU particle simulator, Niagara editor or native Roblox project. The Roblox UI ParticleEmitter2D exporter is a specific adapter, not proof that every VFX recipe runs unchanged in Roblox.
- **SFX Studio:** creates deterministic procedural PCM WAV starting assets and engine-neutral recipes. It is not recorded Foley, voice, music or a full DAW. The short-form renderer has duration limits; under the current 50,000,000-byte final-media floor, short SFX cannot be claimed as compliant final masters. Keep them as previews/development outputs until the sustained-audio limitation is resolved.
- **Creative Studio:** coordinates 3D + VFX + SFX under one event ID and manifest. A bundle is not complete when any required component is `source_only`, `failed`, `timeout` or `incomplete`.
- **Effects Pipeline:** owns persistent VFX/SFX projects, timelines, renders and revision history. It does not replace the standalone generators.
- **Review Studio:** measures/compares PNG/audio/video evidence. It cannot provide subjective human audio audition, approve artistic quality, or validate a Roblox runtime by itself.

Never report a capability, output, preview, export, test or performance result that the tools did not return and that a human did not inspect where required.

## 5. Delivery and quality

- Use the current VFX/SFX quality rules in `docs/effects-quality-standard.md` and media constraints in `studios/media_policy.py`.
- The current final-media policy requires 50,000,000 bytes per applicable generated final media file. Preview images, metadata, reports, scripts and imported human sources have separate exemptions. Never pad files, append silence, duplicate frames or inflate metadata to pass.
- Development/preview bypasses must be explicit and must never be described as a production final.
- Validate GLB structure, PNG dimensions/alpha/frame layout, SFX sample rate/duration/clipping and all SHA-256 receipts as appropriate.
- Run the relevant studio tests and validators. Record commands and actual outcomes.
- Target Roblox Studio import, in-game rendering, playback, mobile performance and publishing are separate manual/connected checks. Do not claim them from Python unit tests or an adapter file.

## 6. Budget and rights

- Maintain the $0 / 0 Robux constraint. No paid plugin, API, model/texture pack, subscription or marketplace asset is a requirement.
- Preserve source/provenance/licensing for every imported model, texture, sound and reference.
- Build original assets from references; do not copy proprietary game assets or brand identities.
- If a workflow requires an unavailable or paid feature, stop at the honest free boundary and give a usable alternative.

## 7. Required completion report

Report:
- skill IDs used and the studio route chosen;
- exact source and output paths;
- generation status for each asset;
- manifest/receipt paths, byte sizes and SHA-256 where present;
- inspections and tests actually run;
- warnings, unsupported features and manual target-engine checks still outstanding;
- whether the output is preview, development artifact or verified final.

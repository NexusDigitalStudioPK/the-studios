# THE STUDIOS

A standalone production workspace for three specialist asset studios—**3D, VFX and SFX**—plus the shared creative coordinator, Effects Pipeline, Review Studio, agent skills and the complete migrated Sculta engine/data payload.

This is not a 245 KB demo package. The repository now carries the original Sculta CAD workspace, sample assets, benchmark corpus, research knowledge base, WebAssembly engine, source examples and tests alongside the THE STUDIOS improvements.

## The three studios

- **3D Studio** — Python orchestration and validation, GLB inspection, and the Sculta Rust CAD/geometry engine. The source workspace is included under `crates/`; build the CLI with `cargo build --release -p sculta-cli`. The generated binary is `target/release/sculta` (Windows: `target/release/sculta.exe`).
- **VFX Studio** — transparent PNG flipbooks, engine-neutral manifests and Roblox UI ParticleEmitter2D Luau export.
- **SFX Studio** — deterministic PCM WAV synthesis and modern Roblox Audio API Luau export.
- **Creative Studio** — coordinates 3D, VFX and SFX outputs under a shared event ID and manifest.
- **Effects Pipeline + Review** — shared VFX/SFX event timeline, render coordination, automated inspection, iteration comparison and ZIP64 delivery.

## Included production payload

| Payload | Contents |
|---|---|
| `studios/` | Three studio implementations, shared pipeline, review tools and tests |
| `crates/`, `Cargo.toml`, `Cargo.lock` | Original Sculta Rust CAD/geometry engine workspace |
| `assets/` | Original GLB, STEP, 3MF, SVG, PNG sample models and visual references |
| `bench/` | Benchmark runners, reference meshes, evaluation data and recorded results |
| `research/` | Research corpus, schemas, RAG scripts and SQLite knowledge base |
| `wasm/` | Sculta WebAssembly module |
| `tests/` | Original Sculta engine regression and end-to-end test corpus |
| `skills/`, `SKILL.md`, `AGENTS.md` | Studio skills and agent operating guidance |
| `docs/`, `examples/`, `notebooks/` | Original documentation, practical examples and research notebooks |
| `studios/effects_pipeline/ui/` | Browser UI assets, served by the local Effects Pipeline server |

## Quick start

Python 3.10+ is required for the studio orchestration.

```bash
python -m pip install -e .
python -m unittest discover -s studios -t . -p "test_*.py" -v
python scripts/validate_skills.py
python scripts/validate_skill_behavior.py
```

Build the included Sculta 3D engine:

```bash
cargo build --release -p sculta-cli
```

Run the browser Effects Pipeline:

```bash
python -m studios.effects_pipeline.server --host 127.0.0.1 --port 8765
```

Open [http://127.0.0.1:8765](http://127.0.0.1:8765). The browser workspace coordinates VFX/SFX events; 3D modelling is handled by the dedicated 3D Studio and Sculta engine rather than being falsely advertised as a browser modelling tool.

## Source ZIP

The repository source ZIP includes the studio code, browser UI, Sculta engine, assets, benchmark data, research corpus, examples, docs and tests. Build artifacts, virtual environments, caches and the previous ZIP are excluded. The ZIP is a compressed archive, so its download size will be lower than the expanded source-tree size.

## Project rules

- No paid dependencies, services or asset APIs are required for the source workflow.
- Keep generated/user assets separate from source; do not overwrite user assets.
- Preserve upstream Sculta provenance and licensing.
- Treat Python tests, Rust engine tests, Roblox Studio import/runtime checks and target-device profiling as separate verification stages.
- Do not claim Roblox runtime compatibility solely from generated Luau or unit tests.

## Licensing

This repository contains material from two origins. THE STUDIOS-authored material retains the repository's MIT license. Sculta-derived engine/source components retain their upstream GPL-3.0-or-later terms; the upstream license text is preserved at `LICENSES/SCULTA-GPL-3.0.txt`. See `LICENSES/README.md` and the upstream Sculta repository for provenance. Do not assume the root MIT license relicenses GPL-derived files.

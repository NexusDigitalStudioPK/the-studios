# Sculta → THE STUDIOS migration manifest

**Source:** `NexusDigitalStudioPK/sculta`  
**Source ref:** `main`  
**Source commit:** `c98007c59936568fe51fb860d0155573ef548593`  
**Destination:** `NexusDigitalStudioPK/the-studios`  
**Destination branch:** `quality/ui-rebuild-2026-12`

## Path-level result

- Sculta source snapshot: 486 tracked files.
- THE STUDIOS before this migration pass: 150 tracked files.
- Exact path overlaps: 32.
- New source paths added: 454.
- Existing THE STUDIOS paths overwritten by this payload migration: 0.
- Resulting branch at the latest audit: 604 tracked files before the license/migration documentation additions.

All 486 paths from the Sculta source snapshot are represented in the destination: 454 were added at their original paths; 32 existing destination paths were retained as THE STUDIOS versions. This is a path-preservation report, not a claim that every upstream behavior has already been integrated or runtime-tested.

## Payload areas

The migration includes the full original assets library, benchmark tools and results, Rust crates, research corpus and RAG database, WASM module, source examples, docs, test corpus, agent instructions and supporting project files. The destination also retains the enhanced THE STUDIOS Python studios, review system, unified VFX/SFX Effects Pipeline and browser UI.

## Important boundaries

- The 3D Studio Python orchestrator and the Sculta Rust engine source are both present. Building the engine is a separate step: `cargo build --release -p sculta-cli`.
- The browser UI is the VFX/SFX event workspace; it is not a full browser 3D modelling application.
- The repository includes the upstream Sculta GPL-3.0 license text under `LICENSES/`; see [LICENSES/README.md](../LICENSES/README.md).
- CI and manual runtime checks remain separate. Presence of source files does not prove successful build, live Roblox Studio import or playback.

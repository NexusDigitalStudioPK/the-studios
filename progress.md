# THE STUDIOS — Quality and Migration Progress

**Repository:** `NexusDigitalStudioPK/the-studios`  
**Working branch:** `quality/ui-rebuild-2026-12`  
**Base branch:** `main`

## Complete Sculta payload migration

- [x] Audited the source snapshot `NexusDigitalStudioPK/sculta` at `c98007c59936568fe51fb860d0155573ef548593`.
- [x] Compared every source file path against THE STUDIOS before copying.
- [x] Preserved all 32 overlapping paths as the existing THE STUDIOS versions; no existing destination file was overwritten during the payload migration.
- [x] Added all 454 source files that were absent from THE STUDIOS.
- [x] Migrated the complete 3D/VFX/SFX source tree and original studio test files.
- [x] Migrated the Sculta Rust workspace (`crates/`, `Cargo.toml`, `Cargo.lock`), WASM module, original model assets, benchmark runners/results/reference meshes, research corpus and SQLite knowledge base.
- [x] Migrated remaining upstream documentation, examples, tests, agent instructions, notebooks and support files.
- [x] Preserved the upstream GPL-3.0 license text and documented the mixed-origin licensing boundary.

## Verified source payload size

At the latest tree audit, before rebuilding the archive, the branch contained 604 files totalling 18,020,398 bytes (17.19 MiB uncompressed), including the browser UI and the previous small ZIP. The migrated source payload alone accounts for approximately 16 MiB. The compressed ZIP size will be measured from the generated artifact; it must not be padded with dummy files.

Key migrated directories:
- `assets/`: 23 files, 4,600,110 bytes.
- `bench/`: 62 files, 3,506,130 bytes.
- `crates/`: 143 files, 3,699,276 bytes.
- `research/`: 16 files, 2,326,907 bytes.
- `wasm/`: 1 file, 1,897,143 bytes.
- `studios/`: 99 files, 515,622 bytes.

## UI and quality work

- [x] Rebuilt the Effects Pipeline browser workspace with responsive layout, clearer project states and improved controls.
- [x] Added project creation, templates, VFX/SFX layers, editing/removal, imports, render polling, results and ZIP64 export wiring.
- [x] Added browser UI contract tests for duplicate IDs, missing DOM references and missing modules.
- [x] Applied safe Ruff fixes and Black formatting; the lint job passed on the working branch.
- [ ] Finish the current cross-platform Python CI matrix.
- [x] Applied rustfmt to the complete migrated Rust workspace with a one-time formatting pass.\n- [ ] Run Rust workspace tests/build on the supported toolchain.
- [ ] Exercise the browser UI against a live server, including import, render, playback and ZIP64 export.
- [ ] Validate generated GLB, VFX atlas and audio assets in Blender/Roblox Studio.
- [ ] Verify keyboard navigation, screen-reader labels and narrow-screen layouts in real browsers.

## Product boundaries

- The browser Effects Pipeline is the VFX/SFX event workspace; it is not a browser-based 3D modelling application.
- The dedicated 3D Studio and full Sculta engine source are included in this repository.
- Automated inspection is not human artistic approval.
- Local CI does not prove Roblox Studio import, runtime playback, publishing or target-device performance.

## Safety

Existing THE STUDIOS files and prior changes were preserved. Migration work is on a feature branch; do not merge until CI and manual acceptance checks pass. No paid services or Robux are required for the repository changes.

# Sculta Studios Changelog

## [1.0.0] - 2026-12-21

### Added
- **Standalone 3D geometry backend** (`studios/three_d/standalone_geometry.py`): deterministic GLB 2.0 generation for box/sphere/cylinder primitives without requiring the external Sculta CLI. `generate_model()` falls back to this backend when `sculta` is not installed.
- **Media policy**: removed the mandatory 50 MB final-media floor; no minimum is enforced by default. Use `SCULTA_EFFECTS_MIN_MEDIA_BYTES` to opt into a floor. `SCULTA_STUDIOS_DEV_MODE=1` bypasses any configured floor for development and preview workflows.
- **New VFX presets**: muzzle_flash, heal, shield, poison, water_splash, dust (9 total VFX presets).
- **New SFX presets**: shield_hit, coin, sword_slash, ricochet, poison, water_splash, heal, gunshot, ui_confirm (17 total SFX presets).
- **Packaging**: `pyproject.toml` with 8 console scripts (`sculta-vfx`, `sculta-sfx`, `sculta-3d`, `sculta-creative`, `sculta-effects`, `sculta-effects-mcp`, `sculta-vfx-mcp`, `sculta-sfx-mcp`).
- **Enhanced CLI** (`studios/__main__.py`): supports `vfx`, `sfx`, `3d`, `creative`, `effects`, `effects-mcp`, `vfx-mcp`, `sfx-mcp`, `studio`, `browser`, `templates`, `catalog`.
- **Integration tests** (`studios/test_integration.py`): end-to-end tests for Creative Studio → Effects Pipeline handoff, template catalog compatibility, and template preset validation.
- **Unit tests for new modules**: `studios/test_creative_studio.py`, `studios/test_media_policy.py`, `studios/test_template_catalog.py`.

### Changed
- **VFX studio**: Added `padding` parameter to `generate_flipbook()`, `quality.json` and `preview.png` outputs, `contentWidth`/`contentHeight`/`paddingPixels` in flipbook manifest.
- **SFX studio**: Added `engine` parameter to `generate_sound()`, `quality` and `engine` in metadata, `layers` list in output.
- **3D studio**: `source_only` status replaced by standalone fallback; `generate_model()` always produces a GLB (CLI or standalone).
- **Effects Pipeline**: Deduplicated output paths (preview.png now references the same file as png), integrity gate on all VFX/SFX outputs.
- **Review Studio**: Added `inspect_texture()`, `compare_images()`, `compare_audio()` functions.
- **Documentation**: `studios/README.md` audited and fixed (removed broken links, non-existent build scripts, BloxBot references). `progress.md` updated to mark completed items. `research/ROBLOX_SOURCES.md` expanded with official Roblox docs and technical specs.

### Fixed
- **CI workflow**: Pinned `actions/checkout@v4` and `actions/setup-python@v5` (v7 does not exist).
- **Template catalog**: Fixed 85 invalid preset references across 31 event templates.
- **Skill library**: Fixed broken local links, removed references to deliberately-excluded skills (BloxBot, agent-chrome, sculpt-studio).
- **VFX/SFX pipeline mismatches**: Added missing keys (`paddingPixels`, `contentWidth`, `quality`, `engine`, `layers`) that the Effects Pipeline expected but studios didn't produce.

### Removed
- `source_only` status from 3D studio (standalone backend always produces GLB).
- References to non-existent `build_effects_production_zip.py` and `build_universal_studios_zipapp.py` scripts.
- References to `integrations/bloxbot/README.md` (deliberately excluded from migration).

### Fixed Bugs
- `generate_flipbook()` missing `padding` parameter that Effects Pipeline passed.
- `generate_sound()` missing `engine` parameter that Effects Pipeline passed.
- `void-rift.json` template referenced non-existent `portal_open` SFX preset.
- Review Studio missing `inspect_texture`, `compare_images`, `compare_audio` functions.
- VFX `preview.png` was a duplicate of `png` instead of referencing the same file.
- Test assertions outside `tempfile.TemporaryDirectory` scope checking deleted files.

[1.0.0]: https://github.com/NexusDigitalStudioPK/the-studios/releases/tag/v1.0.0

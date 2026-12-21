# Sculta Game-Event Template Catalogue

The repository contains **34 editable gameplay-event briefs** coordinating VFX and SFX under one event ID. Each is a starting composition with design notes, per-layer timing, seeds, color direction and audio layer roles. The geometry source remains a placeholder anchor until replaced with the actual event model.

## Browse and copy

    python3 -m studios.template_catalog list
    python3 -m studios.template_catalog show charged-heavy-slam
    python3 -m studios.template_catalog copy charged-heavy-slam --output /tmp/charged-heavy-slam.json

## Build

    python3 -m studios.creative_studio --template charged-heavy-slam --engine roblox --output-dir output/charged-heavy-slam

Or edit the JSON brief and pass it to Creative Studio:

    python3 -m studios.creative_studio --brief /tmp/charged-heavy-slam.json --output-dir output/custom-event

Customize event trigger, geometry source, engine, VFX palette, seeds, frame grid, onset offsets, SFX layers, pitch, duration and gains. Keep deterministic seeds when comparing single-parameter changes.

## Catalogue by intent

### Combat and destruction

- arcane-parry
- charged-heavy-slam
- charged-fireball
- crystal-shatter
- earthquake
- lightning-chain
- muzzle-flash
- shield-block
- shield-break
- sword-slash
- weapon-ricochet

### Magic and transition

- boss-death
- boss-phase-transition
- heal-resurrection
- healing-pulse
- ice-burst
- ice-spell-cast
- lightning-strike
- stealth-cloak
- teleport
- void-rift

### Nature and ambience

- ambient-campfire
- fire-breath
- fireball
- poison-cloud
- poison-spit
- underwater-bubbles
- water-splash

### Movement and rewards

- dash-afterimage
- footstep-pack
- rare-loot-drop
- treasure-pickup

## Acceptance rules

These are curated starting recipes, not guaranteed final-quality assets. Every template must be built at least once, checked against actual preset registries, visually inspected and audibly auditioned before it is marked approved. Read per-effect QA reports, inspect atlas previews, audition master/stems at matched level and validate timing in the target engine.

For a missing or unique event, use the sculta-effects-template-forge skill. Do not add duplicate template names, invent preset IDs or replace the whole catalogue with generic one-layer recipes.

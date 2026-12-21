# Environment Audit and Polish Playbook

## Read-only baseline
1. Confirm target place/map and capture baseline screenshots.
2. Inspect moving assemblies, constraints, terrain, collision, invisible parts, gameplay zones and Lighting effects.
3. Treat diagnostic scripts as candidate lists only. An unanchored part may be a door, vehicle, moving platform or physics prop. Z-overlap heuristics may flag intentional geometry.
4. Record exact instance path, evidence, impact, confidence, proposed fix, dependencies and rollback.

## Apply phase
- Apply only targeted, reversible changes after inspection.
- Never anchor all unanchored parts, move overlapping geometry automatically, replace Lighting globally, disable unrelated GUIs, or mass-edit materials.
- Use path allowlists, explicit opt-in flags and a place version checkpoint.
- If a change touches global Lighting, physics, terrain, or existing UI, secure approval for the broad change.

## Environment preset
scripts/elevate_environment.luau is a dry-run template by default. It changes Lighting only when both apply and confirmation flags are enabled. Ambient dust requires a real, reviewed anchor part and never creates a zone at world origin.

## Interactive guidance
scripts/InteractiveGuide.luau creates a temporary Beam/Highlight for a target and returns an idempotent cleanup callback. Call cleanup when the task is complete, the character despawns, or the player closes the tutorial.

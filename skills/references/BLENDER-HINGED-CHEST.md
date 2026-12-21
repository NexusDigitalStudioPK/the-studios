# Blender-to-Roblox Hinged Chest Prop

## Goal
Create a chest whose lid rotates around a real hinge without lifting the base or rotating the whole model.

## Blender preparation
1. Duplicate/back up the source model.
2. Separate lid and base into distinct objects/meshes.
3. Set the lid origin/pivot on the intended hinge axis; apply transforms and verify orientation.
4. Ensure the base and lid have sensible origins, names, scale and collision geometry.
5. Export with consistent orientation/scale and import into Studio; inspect mesh bounds and pivots.

## Roblox assembly
1. Keep the base anchored and stationary.
2. Keep the lid as a separate assembly part; do not leave a conflicting weld that locks it to the base.
3. Add two Attachments: one on the base and one on the lid. Align their axes and world positions exactly on the hinge axis.
4. Add a HingeConstraint referencing the attachments.
5. Configure limits and servo/motor behavior only as needed; test orientation before adding interaction logic.
6. Use a server-authoritative interaction with distance/state validation, cooldown/debounce and a single open/close state. Clients may request the action and render cosmetic effects; server owns state.

## Common failures
- Entire chest lifts/rotates: base not anchored or assembly/weld structure is wrong.
- Lid swings around wrong point: attachment axes/positions or imported pivot are wrong.
- Lid refuses to move: duplicate weld, incorrect attachment reference, collision obstruction or incompatible constraint settings.
- Multiplayer desync: state is client-owned or interaction lacks server authority.

## Validation
Test closed/open endpoints, collisions, repeated toggles, player obstruction, multiplayer, server restart/persistence if chest state is saved, and performance with many chests. Do not replace existing chest systems before inspecting dependencies.

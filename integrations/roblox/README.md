# Roblox asset/runtime handoff examples

These examples are optional handoff assets for a game developer or connected Roblox Studio agent. They do not connect to or modify a live place.

## Dash presentation

- `movement/DashPresentationController.luau` — local-only, bounded afterimage and short FOV-pulse presentation helpers.
- It never applies velocity, sets CFrame, resolves collision, handles cooldowns, or grants gameplay outcomes.
- Call it from the existing ability client only after a locally accepted/predicted dash; cancel/reset it on server rejection, death, respawn, camera replacement or round reset.
- Profile the clone count and transparency in the real game. A cap on snapshots is not a proof of a low draw-call count.

## VFX examples

- `vfx_runtime/` — allowlisted transient presentation examples copied from the companion Roblox skills library.
- Keep server-authoritative gameplay separate from client cosmetics. Broadcast only after the game-specific action is validated.

All files are starter examples. Import them into a test place, run Luau/static checks, and verify client/server behavior before production use.

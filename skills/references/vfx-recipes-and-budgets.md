# Gameplay VFX Recipes and Budgets

## Authority boundary
Combat, captures, damage, loot, currency and progression are resolved by the server. VFX only renders presentation after the validated outcome. Never use VFX messages as gameplay commands.

## Message contract
The provided VFX service accepts allowlisted effect IDs and bounded Vector3/Color3 data from server code. The gameplay script that calls it must independently validate player action, range, state, cooldown and result. Never let arbitrary clients broadcast effects to everyone.

## Effect lifecycle
- Telegraph: communicates the real attack shape/radius before the event.
- Impact: occurs only after authoritative resolution.
- Fade/cleanup: short lifetime, no permanent instance leaks.
- Use client-local cosmetic parts, no collisions/touch/query, and Debris cleanup.
- Never mutate or pivot the live replicated gameplay model for a cosmetic effect; use a local clone for moving visuals.

## Accessibility/performance
Check the game's Reduced Motion setting and quality policy. Avoid high-frequency particles, full-screen flashes, large dynamic lights, excessive shadows and long-lived parts. Provide a reduced-motion path and tune for low-end devices.

## Templates
- scripts/VFXService.luau: server-only ModuleScript, called only after game-specific validation.
- scripts/VFXController.luau: client-only presentation module.
- scripts/VFXClient.client.luau: LocalScript bridge with an effect-ID allowlist.


## VFX + SFX production recipes

### Sakura / cherry blossom
Hero layer: blossom sigil, expanding bloom or petal crescent. Motion: directional petal stream with varied trajectories. Detail: drifting petals and occasional larger hero petals. Environment: brief ground bloom only if it does not obscure combat. Finish: petals slow, rotate, descend and fade. Sound: airy pre-cue → rising shimmer → directional swish → warm impact body + crisp petal/wood detail → short airy tail. Ultimate may add a brief canopy/branch silhouette and staged waves while preserving enemy telegraphs.

### Other useful stacks
- Sword/melee: Trail between attachments during active animation; short arc on release; hit sparks/material impact only on validated hit. Sound: swing whoosh + contact transient + material-specific body. Never play hit audio for a miss.
- Lightning: readable thin path, branching detail, impact flash. Sound: rising electrical tension + short crack + controlled body + brief fizz. Avoid continuous full-bright beams/random flicker.
- Fire/explosion: telegraph boundary, core flash, local short-lived embers/debris, smoke fade. Sound: pressure build + launch + low-end body + crack + sparse tail. Avoid clipping/bass overload.
- Reward reveal: anticipation and clear reveal hierarchy without obscuring text. Sound: short rise + reveal transient + sparkle tail.

### SFX checklist
Verify audio IDs/permissions; never invent IDs or rip reference audio. Reuse existing SoundGroups and player volume controls. Use positional parenting and deliberate rolloff for world events. Stop/destroy sounds on cancellation and cleanup. Test close/medium/far, simultaneous events, music on/off and volume changes. Prevent clipping, harsh transients, excessive bass, repetitive layers and audio masking.

### Profiling and cleanup
Set budgets for active emitters/particles, beams/trails, lights/shadows, transparent parts, sound voices, camera post-processing and lifetime. Preserve hero silhouette and essential cues at every tier; profile the weakest supported device. Track only instances owned by this system. After max lifetime plus a buffer, confirm parts, emitters, beams, trails, sounds, tweens and connections are removed. Test cancellation, respawn and player leave; do not require a shared VFX folder to be empty if other systems own effects there.

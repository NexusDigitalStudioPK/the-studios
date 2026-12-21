# Specialist Research Matrix

Every specialist skill in this repository uses the central research library and current official Roblox docs. This matrix gives domain-specific starting points; it is not a limit on further research.

| Skill | Research / official evidence to consult | Decision it should improve |
|---|---|---|
| roblox-pro-developer | Entire research library; execution contract | End-to-end architecture, routing and evidence quality |
| roblox-game-builder | Studio MCP, Luau typing, security boundary, DataStore best practices | Actual safe Studio edits and reliable verification |
| roblox-ai-game-development | Onboarding, experiments, core design research | Scope a playable core loop before art/content expansion |
| roblox-growth-intelligence-agent | Analytics, funnels, retention, experiments, motivational research | Identify a measured player bottleneck and test an intervention |
| roblox-progression-builder | SDT/game motivation, onboarding, funnels, persistence | Build mastery, choices, reward pacing and a satisfying free path |
| roblox-gameplay-systems | Client/server security, remotes, server authority, data stores | Secure state machines, combat, rewards and concurrent actions |
| roblox-character-abilities | Security boundary, server authority, networking and input | Server-validated abilities and readable, fair feedback |
| roblox-cartoon-ui | Onboarding, cross-platform input, usability research | Discoverable and accessible interface on target devices |
| roblox-game-polish | Onboarding, analytics, MicroProfiler, input | Prioritize player-visible friction and verified polish |
| roblox-quality-fiver | MicroProfiler, performance and streaming | Improve environment quality without breaking physics or device budgets |
| roblox-detailed-modeling | Performance optimization, MicroProfiler, asset provenance | Model detail versus runtime/render budget and rights |
| roblox-blender-creature | Performance, streaming, model import and provenance | Safe offline asset generation and calibrated import |
| roblox-animation-rig | Animator reference, profiling and rig-specific playtests | Animation correctness, replication, markers and cleanup |
| roblox-custom-vfx | MicroProfiler, performance, security boundary, reduced motion | Readable event-driven effects with predictable budgets/cleanup |
| roblox-ai-anime-vfx | MicroProfiler, Animator, texture import and provenance | Turn original artwork into tested in-game effects |\n| roblox-ai-vfx-effect-forge | Creator reference analysis, texture/alpha validation, ParticleEmitter/Beam/Trail, MicroProfiler | Convert effect ideas into verified Roblox VFX with procedural fallback and critique loop |\n| roblox-boss-defeat-game-feel | Animation markers, server-authoritative combat/rewards, Camera, Audio objects, VFX and accessibility | Make boss defeat readable and satisfying without duplicate rewards or long forced cutscenes |\n| roblox-chest-reward-reveal | Blender pivots/UVs, HingeConstraint, Motor6D, animation markers, ProximityPrompt and DataStore | Create a polished chest reveal while keeping loot grants server-owned and idempotent |
| roblox-npc-ai-engineer | [Pathfinding guide/API, PathfindingLink, PathfindingModifier, streaming, server security, MicroProfiler; planning/pathfinding surveys] | Separate perception/decision/navigation/presentation; recover from blocked paths and scale server-owned NPCs. |
| roblox-procedural-content-engineer | [ProceduralModel guide/API, procedural content generation surveys and 2025 PCG benchmark, terrain/streaming/performance] | Reproducible generation with quality, diversity and controllability tests. |
| roblox-vehicle-systems-engineer | [Physics/assemblies, mechanical/mover constraints, HingeConstraint, VehicleSeat and network-ownership/security references] | Vehicle-specific assembly and constraint design, input/occupant lifecycle, handling and validated multiplayer physics. |
| roblox-camera-systems-engineer | [Camera API, camera scripting, Input Action System, PreferredInput, gamepad, UI/cutscene lifecycle] | Single camera ownership, predictable mode transitions, obstruction handling and comfort across devices. |
| roblox-audio-cinematic-director | Audio asset rights, animation markers, input/camera usability, profiling | Communicate gameplay beats without audio/camera lock or performance debt |
| roblox-world-architect | Onboarding, streaming, input and performance | Fair routes, landmarks, orientation and device navigation |
| roblox-security-engineer | Security tactics, boundary, server authority, network ownership | Validate intent and defend valuable state |
| roblox-automated-qa | Studio MCP, Luau type checking, remote security, persistence | Produce repeatable evidence and honest test statuses |
| roblox-performance-engineer | MicroProfiler, performance optimization, streaming | Identify real client/server bottlenecks before optimizing |
| roblox-player-analytics | Analytics, funnels, retention, experiments | Define valid metrics, cohorts and guardrails |
| roblox-monetization-engineer | Monetization, developer products, paid-random-item policy, PolicyService | Secure, transparent and policy-aware purchase flows |
| roblox-liveops-manager | Analytics, experiments, funnels, fair design research | Sustainable event calendar and reliable reset/claim rules |
| roblox-reel-playbooks | Current Creator Hub docs, source-quality rules, game design research | Treat social creator techniques as hypotheses until verified |

## Asset, combat and growth specialist evidence

| Specialist | Primary source | Application boundary |
|---|---|---|
| roblox-asset-pipeline-engineer | [Texture specifications](https://create.roblox.com/docs/art/modeling/texture-specifications), [Studio importer](https://create.roblox.com/docs/studio/importer), [asset privacy](https://create.roblox.com/docs/projects/assets/privacy) | Re-check supported formats, import behavior and access permissions; set budgets from measured target-device cost. |
| roblox-combat-systems-engineer | [Raycasting](https://create.roblox.com/docs/workspace/raycasting), [WorldRoot overlap queries](https://create.roblox.com/docs/reference/engine/classes/WorldRoot), [network ownership security](https://create.roblox.com/docs/scripting/security/network-ownership) | Select hit detection from actual geometry and workload; clients cannot decide damage or ownership-sensitive outcomes. |
| roblox-onboarding-designer | [Analytics event types](https://create.roblox.com/docs/production/analytics/event-types), [accessibility](https://create.roblox.com/docs/production/publishing/accessibility) | Separate prompt exposure, player attempt and server-confirmed success; analytics is evidence about behavior, not a causal explanation. |
| roblox-discovery-packaging-specialist | [Analytics event types](https://create.roblox.com/docs/production/analytics/event-types), [Creator Dashboard experiments](https://create.roblox.com/docs/production/experiments) | Test accurate creative claims against real exposure and downstream player-quality guardrails; do not infer ranking factors. |
| roblox-retention-experiment-designer | [Experiments](https://create.roblox.com/docs/production/experiments), [Analytics event types](https://create.roblox.com/docs/production/analytics/event-types) | Predeclare metric and denominator, verify assignment/events, heed experiment duration/SRM and harm metrics; no causal claim from invalid exposure. |
| roblox-vfx-qa-engineer | [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter), [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) | Compare identical render scenarios and measured workload; do not invent a universal particle budget. |

## Incident, character, code and input specialist evidence

| Specialist | Primary source | Application boundary |
|---|---|---|
| roblox-live-incident-responder | [Session observability](https://create.roblox.com/docs/production/analytics/observability), [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) | Use versioned, sanitized evidence; operational containment does not undo durable transactions. |
| roblox-character-artist | [Character appearance](https://create.roblox.com/docs/characters/appearance), [Humanoid](https://create.roblox.com/docs/reference/engine/classes/Humanoid) | Use current applied descriptions and documented yielding apply methods; validate Avatar Settings and target rigs. |
| roblox-luau-engineer | [Luau type checking](https://create.roblox.com/docs/luau/type-checking), [Luau language](https://create.roblox.com/docs/luau) | Use strict types as useful static checks; types do not replace runtime validation of untrusted values. |
| roblox-cutscene-director | [Camera](https://create.roblox.com/docs/reference/engine/classes/Camera), [RunService](https://create.roblox.com/docs/reference/engine/classes/RunService) | Render bindings are client-side and must be unbound; restore camera/control ownership on every exit. |
| roblox-level-design-specialist | [Streaming](https://create.roblox.com/docs/workspace/streaming), [SpawnLocation](https://create.roblox.com/docs/reference/engine/classes/SpawnLocation) | Validate actual routes/spawn fairness in the target experience and streaming configuration; docs do not prove map fairness. |
| roblox-input-accessibility-engineer | [Input](https://create.roblox.com/docs/input), [Accessibility](https://create.roblox.com/docs/production/publishing/accessibility) | Preserve alternate bindings when PreferredInput changes; verify each supported device and accessibility setting. |

## Mandatory specialist practice
1. Start from the relevant source in this matrix and shared research library.
2. Re-open dynamic official docs immediately before using an API or policy.
3. Inspect current game implementation and verify whether a proposed system already exists.
4. Convert applicable research into a game-specific, testable hypothesis.
5. Avoid broad claims from small samples or unrelated genres.
6. Report source, date, limitation and test evidence.
7. Never claim a live-game result from repository-only tests.

## Physics, procedural world and presentation evidence

| Specialist | Additional evidence | Application boundary |
|---|---|---|
| roblox-networking-engineer | [Roblox physics](https://create.roblox.com/docs/physics), [network ownership](https://create.roblox.com/docs/physics/network-ownership), [security implications](https://create.roblox.com/docs/scripting/security/network-ownership), [Jolt source](https://github.com/jrouwe/JoltPhysics) | Use Roblox physics APIs in runtime; treat client simulation ownership as a trust boundary; Jolt is external C++ tooling, not a Luau drop-in. |
| roblox-terrain-builder | [Terrain API and 4-stud voxels](https://create.roblox.com/docs/parts/terrain), [procedural content survey](https://doi.org/10.1109/TCIAIG.2011.2148116) | Constrain generation and evaluate traversal, visibility, fairness and actual device performance. |
| roblox-detailed-modeling | [3D Importer](https://create.roblox.com/docs/studio/importer), [Blender pipeline](https://create.roblox.com/docs/art/blender), [collision fidelity](https://create.roblox.com/docs/workspace/collisions) | Preview imported meshes; choose collision representations from gameplay need and measured cost. |
| roblox-cartoon-ui | [ScreenGui display order](https://create.roblox.com/docs/reference/engine/classes/ScreenGui), [GuiObject ZIndex](https://create.roblox.com/docs/reference/engine/classes/GuiObject), [UI layout](https://create.roblox.com/docs/ui) | Manage windows, focus and modal state without replacing existing screens. |
| roblox-sfx-designer | [2026 PLOS ONE systematic review](https://doi.org/10.1371/journal.pone.0361519) | Audio may support positive affect; the review did not quantitatively establish engagement/retention uplift. |

See [PHYSICS-TERRAIN-3D-WORLD.md](PHYSICS-TERRAIN-3D-WORLD.md) for consolidated sources and limitations.


## New specialist evidence boundaries

- **NPC AI:** official PathfindingService, PathfindingLink and PathfindingModifier docs define Roblox API behavior; general academic pathfinding surveys support method selection only. Do not claim Roblox internally uses A* or another algorithm unless official documentation says so.
- **Procedural content:** Roblox ProceduralModel is a parameterized generation feature with a specific target-container and sandbox contract. Broader PCG literature supports separating quality, diversity and controllability; it does not certify a generated level as fun or balanced.
- **Camera systems:** use current Camera and Input Action System docs. The default camera is a working platform system; custom camera code must own its property writes and cleanup deliberately. A camera CFrame is not authoritative evidence for a server-side hit.

- **Vehicle Systems:** Creator Hub physics and VehicleSeat references define API behavior and documented topology limits; Network Ownership documentation defines the security trade-off. Tune handling empirically; docs do not provide universal force constants or safe vehicle counts.


## Communication, persistence, matchmaking and localization evidence (refreshed 2026-12-20)

| Specialist | Current primary evidence | Required practical distinction |
|---|---|---|
| roblox-player-communication-safety-engineer | [Chat system guidelines](https://create.roblox.com/docs/chat/guidelines), [TextChatService](https://create.roblox.com/docs/reference/engine/classes/TextChatService), [TextService](https://create.roblox.com/docs/reference/engine/classes/TextService), [TextFilterResult](https://create.roblox.com/docs/reference/engine/classes/TextFilterResult) | Classify every surface by behavior. Chat under 60 seconds uses TextChatService; qualifying non-chat editable text uses server filtering and rate limit. |
| roblox-social-systems-engineer | [TextChatService direct-chat APIs](https://create.roblox.com/docs/reference/engine/classes/TextChatService), [MemoryStore](https://create.roblox.com/docs/cloud-services/memory-stores) | Group membership/invites do not grant message permissions. Membership and capacity changes must be atomic/idempotent. |
| roblox-data-persistence-engineer | [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices), [DataStoreService](https://create.roblox.com/docs/reference/engine/classes/DataStoreService) | In-memory profile, stable keys, few keys, serialized retries per key, UpdateAsync concurrency and measured request schedules. |
| roblox-matchmaking-engineer | [MemoryStore queues](https://create.roblox.com/docs/cloud-services/memory-stores/queue), [TeleportService](https://create.roblox.com/docs/reference/engine/classes/TeleportService) | MemoryStore delivery can be retried after invisibility timeout; idempotent claims and current TeleportAsync flow are required. |
| roblox-localization-specialist | [Automatic translation](https://create.roblox.com/docs/production/localization/automatic-translations), [LocalizationService](https://create.roblox.com/docs/reference/engine/classes/LocalizationService), [LocalizationTable](https://create.roblox.com/docs/reference/engine/classes/LocalizationTable) | Automatic capture/translation has defined limits; preserve manual translations and avoid mutating tables as runtime storage. |

Research is scoped to documented APIs and current platform guidance. None of these sources prove that a particular social, matchmaking or localization design will increase retention or revenue.


## UI motion, sprites and environment lighting research

| Specialist | Current primary evidence | Required practical distinction |
|---|---|---|
| roblox-ui-motion-designer | [UI tweens](https://create.roblox.com/docs/ui/animation), [accessibility guidelines](https://create.roblox.com/docs/production/publishing/accessibility), [ScreenGui](https://create.roblox.com/docs/reference/engine/classes/ScreenGui), [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) | Respect ReducedMotionEnabled and CoreUISafeInsets; animations have one property owner, cancellation and canonical restore. |
| roblox-sprite-art-director | [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter), [ParticleFlipbookLayout](https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookLayout), [ParticleFlipbookMode](https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookMode) | Flipbook texture dimensions and grid must match; OneShot timing follows particle Lifetime; GUI atlas and ParticleEmitter paths differ. |
| roblox-environment-lighting-artist | [Atmosphere](https://create.roblox.com/docs/environment/atmosphere), [post-processing](https://create.roblox.com/docs/environment/post-processing-effects), [BloomEffect](https://create.roblox.com/docs/reference/engine/classes/BloomEffect), [ColorCorrectionEffect](https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect) | Atmosphere is a visibility control; post effects can compose and vary by graphics quality, so verify gameplay sightlines on target settings. |


## Economy, audio and release engineering evidence

| Specialist | Current primary evidence | Required practical distinction |
|---|---|---|
| roblox-sfx-designer | [Audio objects](https://create.roblox.com/docs/audio/objects), [audio assets/privacy](https://create.roblox.com/docs/audio/assets), [AudioEmitter](https://create.roblox.com/docs/reference/engine/classes/AudioEmitter), [AudioListener](https://create.roblox.com/docs/reference/engine/classes/AudioListener), [AudioDeviceOutput](https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput) | Audio graph must define producer, emitter/listener, wire, device-output audience and asset permissions; avoid assuming an unset output is private. |
| roblox-economy-balancer | [Developer Products](https://create.roblox.com/docs/production/monetization/developer-products), [ProcessReceipt](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) plus observed game telemetry | Simulate sources/sinks and cohort distributions; purchase receipts are idempotency/ownership work for Monetization and Security, not an economy-tuning shortcut. |
| roblox-build-release-engineer | [Rojo](https://create.roblox.com/docs/projects/rojo), [fully managed Rojo CI](https://create.roblox.com/docs/projects/rojo/fully-managed), [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use), [artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations) | Separate partial/full source-of-truth, isolate fork PRs from secrets, least-privilege workflows, protected environments and exact-artifact promotion. |



## Monetization receipts and analytics experiment evidence

| Specialist | Current primary evidence | Required practical distinction |
|---|---|---|
| roblox-monetization-engineer | [Developer Products](https://create.roblox.com/docs/production/monetization/developer-products), [MarketplaceService.ProcessReceipt](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) | PurchaseId is the durable dedup key; same receipt can be processed on two servers concurrently, pending receipts are out-of-order and can remain unresolved after acknowledgement. |
| roblox-player-analytics | [Event types](https://create.roblox.com/docs/production/analytics/event-types), [Custom fields](https://create.roblox.com/docs/production/analytics/custom-fields), [Funnels](https://create.roblox.com/docs/production/analytics/funnel-events), [Experiments](https://create.roblox.com/docs/production/experiments), [Experience configs](https://create.roblox.com/docs/production/configs) | Server/published event constraints, low-cardinality schemas, recurring funnel session IDs, experiment MDE/rollout/duration and staged-vs-published config semantics. |


## Inventory, quest and progression transaction ownership

| Specialist | Primary evidence/architecture | Required practical distinction |
|---|---|---|
| roblox-inventory-systems-engineer | [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices), project profile/session-lock service, item catalogue and transaction journal | Single-profile craft/split/merge should be one idempotent mutation. Cross-profile trades and world drops need a durable coordinator/escrow journal or remain disabled; two key writes are not an atomic transfer. |
| roblox-quest-systems-designer | [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices), [server/client security boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary), [Analytics event types](https://create.roblox.com/docs/production/analytics/event-types) | Progress comes from trusted server events with stable EventIds; claims record OperationId and reward state together; reset windows use server time and versioned periods. |
| roblox-progression-builder | Shared transaction ownership across Quest, Inventory, Economy, Data Persistence, Monetization and Security | Orchestrates the player journey without creating parallel reward handlers, currency paths, quest engines or persistence systems. |



## LiveOps and staged configuration evidence

| Specialist | Current primary evidence | Required practical distinction |
|---|---|---|
| roblox-liveops-manager | [Experience Configs](https://create.roblox.com/docs/production/configs), [Analytics Experiments](https://create.roblox.com/docs/production/experiments), [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) | Config snapshots/targeting control rollout; durable event progress and claims still belong to existing profile/transaction services. Staged configs are not live until published. |



## BloxBase market research and layered VFX reconstruction

| Specialist | Primary evidence | Required practical distinction |
|---|---|---|
| roblox-bloxbase-trend-intelligence | BloxBase trends (https://bloxbase.net/trends), BloxBase game directory (https://bloxbase.net/rising), Roblox analytics (https://create.roblox.com/docs/production/analytics), Roblox third-party app policy (https://en.help.roblox.com/hc/en-us/articles/37924211313044-Creator-Third-Party-App-Policy) | BloxBase pages are third-party point-in-time observations. No public API is documented in the inspected pages; never invent one. Validate game identity, preserve timestamps, exclude paid products and do not infer retention/revenue from player counts. |
| roblox-layered-3d-vfx-pipeline | MeshPart, ParticleEmitter, Beam, Trail, SurfaceAppearance and MicroProfiler official references | Niagara is not a Roblox runtime format. Rebuild visual layers as Roblox-supported geometry/textures/emitters; verify pivots, UVs, alpha sorting, depth, multiple views, client/server ownership, cleanup and measured worst-case performance. |

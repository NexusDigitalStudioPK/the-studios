# Roblox Platform Knowledge — Official Sources

**Snapshot date: 2026-12-20.** Official Creator Hub documentation is authoritative for current Roblox APIs and policies. Open the linked page again before implementing a changing feature; code snippets and notes in this repository are not a substitute for current reference documentation.

## Studio and AI-agent integration
- [Roblox Studio MCP setup and tool reference](https://create.roblox.com/docs/studio/mcp) — Studio runs a local MCP server and exposes operations to inspect the DataModel, read/edit scripts, run Luau and playtest. Discover actual connected tool schemas in the agent session; availability and client configuration matter.
- [AI on Roblox](https://create.roblox.com/docs/ai/accelerated-workflows) — AI-assisted Studio setup and workflow overview.
- [Luau type checking](https://create.roblox.com/docs/luau/type-checking) — gradual typing modes; use strict typing for pure contracts/modules where it improves correctness and respect existing code style.
- [Luau getting started](https://luau.org/getting-started/) — CLI and static tooling information; pin tool versions deliberately and re-check upstream releases before upgrades.
- [Studio testing modes](https://create.roblox.com/docs/studio/testing-modes) — Test, Test Here, Run and Server & Clients modes for client/server behavior.
- [StudioTestService](https://create.roblox.com/docs/reference/engine/classes/StudioTestService) — automated play/multiplayer methods have Plugin security; use only from a supported Studio plugin context, not ordinary game Scripts or assumed agent tools.

## Client/server architecture and security
- [Client-server runtime](https://create.roblox.com/docs/projects/client-server) — execution contexts, replication and client/server separation.
- [Server authority](https://create.roblox.com/docs/projects/server-authority) — authoritative simulation concepts; use the supported model appropriate to the game.
- [Security tactics](https://create.roblox.com/docs/scripting/security/security-tactics) — assume client inputs can be manipulated; server decides valuable outcomes.
- [Client-server boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) — validate arguments, context, permission, ownership and rate limits on the server.
- [Server-side detection](https://create.roblox.com/docs/scripting/security/server-side-detection) — detection, mitigation and escalation; one anomaly is not evidence for punitive sanction.
- [Remote events and callbacks](https://create.roblox.com/docs/scripting/events/remote) — select RemoteEvent/RemoteFunction/UnreliableRemoteEvent according to delivery semantics.
- [Network ownership](https://create.roblox.com/docs/physics/network-ownership) — understand physics simulation ownership and its effect on trust and consistency.

Engineering rule: clients request intent; the server validates current state and derives authoritative results. Validate every client-triggerable remote's payload shape, type, bounds, ownership, state, distance/line-of-sight where relevant, cooldown and per-player request rate before changing state. Make reward, purchase and claim operations idempotent.

## Persistence and cross-server state
- [Data stores](https://create.roblox.com/docs/cloud-services/data-stores) — durable experience data; separate Studio/test data from production data.
- [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) — small fixed stores, per-key organization, pcall, bounded retries with exponential backoff/jitter, ordered retries per key, and UpdateAsync where concurrent updates require latest state.
- [Memory stores](https://create.roblox.com/docs/cloud-services/memory-stores) — high-throughput ephemeral cross-server state such as matchmaking/queues; not a replacement for durable player profiles.

Never introduce a second profile/DataStore framework before inspecting the existing one. Test save/load, failure, retries, duplicate claims, rejoin and shutdown in a safe test experience. Never perform a live data reset/migration without explicit approval.

## Performance, rendering and streaming
- [Performance optimization](https://create.roblox.com/docs/performance-optimization) — profile, identify, improve and monitor.
- [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) — frame-level task timing to distinguish script, physics, animation and rendering costs.
- [Workspace streaming](https://create.roblox.com/docs/workspace/streaming) — instance streaming can affect join time and memory, but changes which Workspace instances are available on clients. Test streamed-out references, respawn, teleport, persistent models and fast movement.

Do not invent universal part counts, triangle limits, particle budgets or frame-rate improvements. Set budgets from target devices and measured representative scenes. Compare equivalent before/after runs with device, graphics level, player count, network conditions and method recorded.

## Player experience, input and analytics
- [Onboarding / FTUE](https://create.roblox.com/docs/production/game-design/onboarding) — first minutes, goals and funnel drop-off.
- [Analytics overview](https://create.roblox.com/docs/production/analytics) — engagement, retention, monetization and technical signals available to the experience.
- [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events) — onboarding, progression and shop steps.
- [Retention](https://create.roblox.com/docs/production/analytics/retention) — cohort-based D1/D7/D30 definitions.
- [Experiments](https://create.roblox.com/docs/production/experiments) — controlled tests can measure causal impact when correctly configured and sufficiently powered.
- [Cross-platform input](https://create.roblox.com/docs/input) and [gamepad input](https://create.roblox.com/docs/input/gamepad) — support touch, keyboard/mouse and gamepad where the experience claims support.

Current Creator Hub event constraints: custom events and economy events are sent from the server in published experiences, not from clients or Studio; custom-event charts aggregate daily and may take up to 24 hours; the current custom-event limit is 100. Prefer stable event names with low-cardinality fields. Funnel steps should describe ordered player actions. Similar-experience benchmark scorecards are comparison context, not direct discovery-algorithm inputs. Define each event, denominator, cohort and time window. Public experience metadata is not private Creator Analytics. Correlation is not causation; do not attribute changes to one feature if acquisition, seasonality, platform mix or updates also changed.

## Audio architecture
- [Audio objects](https://create.roblox.com/docs/audio/objects) — current modular graph: AudioPlayer, AudioEmitter, AudioListener, AudioDeviceOutput, Wire and AudioEffects. Roblox discourages new systems built around legacy Sound, SoundGroup and SoundEffect objects where Audio objects fit; do not migrate an existing stable audio system without a measured reason.
- [Audio overview](https://create.roblox.com/docs/audio) — 2D/3D playback and routing.

## Purchases, policy and player restrictions
- [Monetization overview](https://create.roblox.com/docs/production/monetization) — transparent purchase design and platform requirements.
- [Developer products](https://create.roblox.com/docs/production/monetization/developer-products) — server-side ProcessReceipt handling.
- [Paid random items policy](https://create.roblox.com/docs/production/monetization/paid-random-items) — possible outcomes and numerical odds must be disclosed for paid random items, including relevant indirect Robux-funded currencies.
- [PolicyService](https://create.roblox.com/docs/reference/engine/classes/PolicyService) — per-player policies based on location, age group and platform; retrieve and respect applicable flags rather than guessing eligibility.

Paid-random-item odds must show every possible final outcome before purchase and sum to 100% under the current policy's precision/rounding rules. Update the displayed odds when unique outcomes, pity progress or paid probability modifiers change. The policy also specifies IsPaidItemTradingAllowed for trading restrictions. PolicyService:GetPolicyInfoForPlayerAsync is asynchronous and must be protected with pcall; the API reference shows a LocalPlayer client example and states clients cannot query non-local players. Query in a supported context for the target player, cache appropriately, never trust a client-supplied policy flag to authorize a server grant/trade, and handle lookup errors safely for the regulated interaction. Do not use IsEligibleToPurchaseCommerceProduct as a universal permission flag for all game passes/developer products. Never grant purchases from a client-only completion callback. Process receipts idempotently, verify real product IDs and prices, handle retries/disconnects. Live product/price changes require explicit owner approval.

## Physics, collision and 3D world pipeline

- [Physics overview](https://create.roblox.com/docs/physics) — Roblox's rigid-body physics engine, assemblies, attachments, constraints, collision filtering, adaptive timestepping and sleep system.
- [Mover constraints](https://create.roblox.com/docs/physics/mover-constraints) and [mechanical constraints](https://create.roblox.com/docs/physics/mechanical-constraints) — supported force/torque and joint mechanisms.
- [Network ownership](https://create.roblox.com/docs/physics/network-ownership) and [network-ownership security](https://create.roblox.com/docs/scripting/security/network-ownership) — client-owned physics improves responsiveness but grants simulation authority and creates exploit risk.
- [Terrain](https://create.roblox.com/docs/parts/terrain) — Terrain Editor, voxel regions and scripting methods. Terrain voxels are documented as 4×4×4 studs.
- [3D Importer](https://create.roblox.com/docs/studio/importer), [meshes](https://create.roblox.com/docs/parts/meshes), [Blender workflow](https://create.roblox.com/docs/art/blender) and [collision fidelity](https://create.roblox.com/docs/workspace/collisions) — supported mesh import, PBR/rigging, render fidelity and collision trade-offs.
- [Instance streaming](https://create.roblox.com/docs/workspace/streaming) and [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) — evaluate large worlds on target devices and real replication conditions.

Engineering rule: use Roblox-native assemblies, attachments, constraints, Terrain and MeshParts for experience runtime. Profile real device and server behavior before changing simulation settings. Client network ownership is not proof that client-reported contact, position or damage is trustworthy; validate high-value outcomes on the server.

Jolt compatibility boundary: the official [Jolt Physics repository](https://github.com/jrouwe/JoltPhysics) describes a C++17 rigid-body library intended to be compiled into native applications. Roblox Creator documentation describes the supported in-experience physics surface through Roblox engine APIs and Luau. No supported drop-in Jolt runtime integration is documented here. Do not invent `JoltService`, require C++ headers from Luau, or claim Jolt replaces Roblox physics. Use Jolt only for separately built offline/native prototypes or tooling when that separate build pipeline is explicitly available; port only the design results into a Roblox-native implementation and retest there.

Procedural-world research is indexed in [PHYSICS-TERRAIN-3D-WORLD.md](PHYSICS-TERRAIN-3D-WORLD.md).

## Source maintenance
- API/class/member/property names and restrictions can change.
- Search snippets are discovery aids, not enough evidence for a breaking API change.
- Prefer current official class/API reference and migration docs.
- When a feature is unavailable in the connected Studio build or tool schema, report the mismatch and implement a supported alternative only when safe.


## NPC navigation and AI

- [Pathfinding](https://create.roblox.com/docs/characters/pathfinding) — CreatePath parameters, ComputeAsync, waypoint actions, navigation mesh visualization, blocked routes, streaming and custom links.
- [PathfindingService](https://create.roblox.com/docs/reference/engine/classes/PathfindingService), [PathfindingLink](https://create.roblox.com/docs/reference/engine/classes/PathfindingLink) and [PathfindingModifier](https://create.roblox.com/docs/reference/engine/classes/PathfindingModifier) — supported route construction, custom traversal and region cost control.
- [Streaming](https://create.roblox.com/docs/workspace/streaming), [client-server security](https://create.roblox.com/docs/scripting/security/client-server-boundary) and [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) — client instance availability, server authority and measured scaling.

Engineering rule: state machine, perception, navigation and visual presentation must be separable. Replan for a meaningful destination change, a blockage ahead or a measured stuck condition—not every frame. Validate that the physical rig can traverse the computed path. See [NPC-AI-AND-PATHFINDING.md](NPC-AI-AND-PATHFINDING.md).

## Procedural content and parameterized models

- [Procedural models](https://create.roblox.com/docs/parts/procedural-models) and [ProceduralModel API](https://create.roblox.com/docs/reference/engine/classes/ProceduralModel) — generator module, Attributes, OnGenerate, targetContainer, Pause, sandboxing and documented limitations.
- [Terrain Editor generation](https://create.roblox.com/docs/studio/terrain-editor) — terrain generation workflow; terrain-specific voxel editing belongs to Terrain Builder.
- [Streaming](https://create.roblox.com/docs/workspace/streaming) and [MicroProfiler](https://create.roblox.com/docs/performance-optimization/microprofiler) — measure generated worlds under realistic client/server conditions.

Engineering rule: record seed, generator version and parameters; validate hard playability constraints before visual polish; measure quality, diversity and controllability separately. ProceduralModel generators must write only to their provided output container and yield cooperatively with parameters:Pause() during long loops. See [PROCEDURAL-CONTENT-GENERATION.md](PROCEDURAL-CONTENT-GENERATION.md).

## Camera and cross-device controls

- [Customize the camera](https://create.roblox.com/docs/workspace/camera) and [Camera API](https://create.roblox.com/docs/reference/engine/classes/Camera) — CurrentCamera, Scriptable mode, CFrame, Focus, FOV and render-time updates.
- [Input](https://create.roblox.com/docs/input), [gamepad input](https://create.roblox.com/docs/input/gamepad), [UserInputService](https://create.roblox.com/docs/reference/engine/classes/UserInputService) and [ContextActionService](https://create.roblox.com/docs/reference/engine/classes/ContextActionService) — action binding and preferred-input detection.

Engineering rule: prefer the Input Action System for new cross-device bindings, but inspect and preserve an existing working binding architecture. A custom camera is client-side, must have one intentional owner at a time and must restore state on death, respawn, modal UI, cutscene, vehicle exit and errors.


## Vehicle physics, assemblies and constraints

- [Physics](https://create.roblox.com/docs/physics) and [Assemblies](https://create.roblox.com/docs/physics/assemblies) — rigid-body assemblies, assembly root, force application and replication/ownership context.
- [Mechanical constraints](https://create.roblox.com/docs/physics/mechanical-constraints) and [Mover constraints](https://create.roblox.com/docs/physics/mover-constraints) — hinges, springs, universal/prismatic/cylindrical/ball-socket connections and force/velocity/orientation movers.
- [HingeConstraint](https://create.roblox.com/docs/reference/engine/classes/HingeConstraint) and [Hinge guide](https://create.roblox.com/docs/physics/constraints/hinge) — attachment alignment, motor/servo modes, torque, acceleration and angle limits.
- [VehicleSeat](https://create.roblox.com/docs/reference/engine/classes/VehicleSeat) — built-in seating and vehicle input; its motor discovery only covers motors directly connected or rigidly connected to the seat. Current float inputs are SteerFloat and ThrottleFloat; legacy Steer and Throttle are deprecated.
- [Network ownership](https://create.roblox.com/docs/physics/network-ownership) and [network ownership security](https://create.roblox.com/docs/scripting/security/network-ownership) — distributed physics, automatic/manual ownership and the trust implications of client-owned parts.

Engineering rule: inspect the full assembly graph before tuning. Attachment axes and rigid/hinge topology must match the intended mechanism. Treat client-owned vehicle motion as untrusted for race/checkpoint/damage/reward decisions; validate consequential outcomes on the server. See [ROBLOX-VEHICLE-PHYSICS.md](ROBLOX-VEHICLE-PHYSICS.md).


## Player communication and user-generated text safety

- [Chat system guidelines](https://create.roblox.com/docs/chat/guidelines) — classify by whether players can hold back-and-forth communication in under 60 seconds. Examples include custom chat UIs, radios, phones, direct/team messages and admin messaging tools.
- [TextChatService](https://create.roblox.com/docs/reference/engine/classes/TextChatService) and [TextChannel](https://create.roblox.com/docs/reference/engine/classes/TextChannel) — platform chat lifecycle, eligibility checks and direct-message requester gating.
- [TextService](https://create.roblox.com/docs/reference/engine/classes/TextService) and [TextFilterResult](https://create.roblox.com/docs/reference/engine/classes/TextFilterResult) — non-chat user-generated text filtering. Use broadcast or recipient-specific results according to the audience; these do not replace TextChatService for chat.

Engineering rule: classify every player-authored text surface before implementation. Rapid back-and-forth chat must use TextChatService. Non-chat player-editable text visible to others must follow the documented filter and per-player rate-limit path. Filter failure must never reveal raw text. See [ROBLOX-COMMUNICATION-SAFETY.md](ROBLOX-COMMUNICATION-SAFETY.md).

## DataStore reliability and player profile lifecycle

- [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) — few stores/keys, stable UserId-based keys, in-memory session data, staggered autosaves, bounded exponential backoff with jitter, serial per-key retry ordering, and UpdateAsync for concurrent value-dependent writes.
- [DataStoreService](https://create.roblox.com/docs/reference/engine/classes/DataStoreService) — current request operations and API contracts.
- [Save player data](https://create.roblox.com/docs/tutorials/use-case-tutorials/data-storage/save-player-data) — baseline load, autosave and leave/shutdown workflow.

Engineering rule: never persist every gameplay tick. Keep one authoritative profile in memory, serialize save operations per key, avoid retry storms and fail closed when the existing profile cannot be safely acquired. The documented 4 MB object limit is not a target; keep headroom and measure size.

## MemoryStore queues and cross-server matchmaking

- [Memory stores](https://create.roblox.com/docs/cloud-services/memory-stores) and [MemoryStoreQueue](https://create.roblox.com/docs/cloud-services/memory-stores/queue) — ephemeral cross-server coordination, FIFO/priority queueing, item TTL/invisibility timeout and asynchronous failures.
- [TeleportService](https://create.roblox.com/docs/reference/engine/classes/TeleportService) — current TeleportAsync entry point and TeleportInitFailed lifecycle; several older convenience teleport methods are documented as deprecated.

Engineering rule: MemoryStore is temporary coordination, not durable profile storage. Queue items can be returned again if processing/removal fails or their invisibility timeout expires. Use stable item/match IDs and idempotent claims. Verify TeleportAsync and TeleportOptions behavior immediately before implementation; do not create duplicate matches or silently split parties.

## Localization capture, tables and translators

- [Automatic translations](https://create.roblox.com/docs/production/localization/automatic-translations) — automatic text capture and translation behavior, including capture delay, AutoLocalize and blank-entry behavior.
- [LocalizationService](https://create.roblox.com/docs/reference/engine/classes/LocalizationService) — translator APIs and locale selection.
- [LocalizationTable](https://create.roblox.com/docs/reference/engine/classes/LocalizationTable) — authored source/translation entries and runtime replication behavior.

Engineering rule: LocalizationTables are resources, not per-player runtime databases. Preserve manually approved translations; automatic translation fills blank entries. Test TextBox PlaceholderText and player-entered Text separately, and do not assume all dynamic text is automatically captured.


## UI motion, accessibility and safe areas

- [UI animation/tweens](https://create.roblox.com/docs/ui/animation) — use TweenService and TweenInfo to move GuiObjects between explicit states; anchor points and scale-based UDim2 positions matter for responsive layout.
- [Accessibility guidelines](https://create.roblox.com/docs/production/publishing/accessibility) — Reduced Motion maps to GuiService.ReducedMotionEnabled; current examples show snapping non-essential tweens to target state when motion is reduced.
- [ScreenGui](https://create.roblox.com/docs/reference/engine/classes/ScreenGui) and [ScreenInsets](https://create.roblox.com/docs/reference/engine/enums/ScreenInsets) — CoreUISafeInsets keeps interactive content away from device cutouts and Roblox core UI; None is unsuitable for interactive content that must remain visible.
- [GuiService](https://create.roblox.com/docs/reference/engine/classes/GuiService) — GetInsetArea and GetGuiInset help inspect usable layout regions; don't double-apply insets that ScreenGui already applies.

Engineering rule: every animated property has one owner, stale tween callbacks cannot override newer UI states, and cancellation/error restores a canonical state. Test preference changes and gamepad focus as well as the happy-path animation.

## Particle flipbooks and sprite-sheet import

- [ParticleEmitter](https://create.roblox.com/docs/reference/engine/classes/ParticleEmitter) — FlipbookLayout, FlipbookMode, FlipbookFramerate, FlipbookSizeX/Y, FlipbookStartRandom and FlipbookBlendFrames.
- [ParticleFlipbookLayout](https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookLayout) — None, Grid2x2, Grid4x4, Grid8x8 and Custom layouts.
- [ParticleFlipbookMode](https://create.roblox.com/docs/reference/engine/enums/ParticleFlipbookMode) — Loop, OneShot, PingPong and Random. OneShot does not use FlipbookFramerate; the particle Lifetime distributes the frames.
- [2D particle emitters](https://create.roblox.com/docs/ui/2D-particle-emitters) — GUI/world 2D particle flipbook workflow.

Engineering rule: the texture pixel dimensions must be exact multiples of the selected grid; document grid, mode, lifetime, frame rate and random/blend behavior together. Do not conflate ParticleEmitter flipbooks with ImageLabel/ImageButton atlas animation.

## Atmosphere and post-processing

- [Atmosphere](https://create.roblox.com/docs/environment/atmosphere) — Density and StartDistance alter distance visibility; density can obscure objects and terrain.
- [Post-processing effects](https://create.roblox.com/docs/environment/post-processing-effects) — Bloom, Blur and ColorCorrection effects compose and should be used with an intentional visual hierarchy.
- [BloomEffect](https://create.roblox.com/docs/reference/engine/classes/BloomEffect) — glow response can differ with Studio rendering quality settings.
- [ColorCorrectionEffect](https://create.roblox.com/docs/reference/engine/classes/ColorCorrectionEffect) — Brightness, Contrast, Saturation and TintColor affect the rendered world.

Engineering rule: atmosphere affects navigational sightlines, while post-processing appearance can vary by rendering quality. Test the worst visibility route, interactive silhouettes and low/high graphics settings, not only a single editor screenshot.


## Audio object graphs and asset privacy

- [Audio objects](https://create.roblox.com/docs/audio/objects) — AudioPlayer produces streams, AudioEmitter emits into 3D space, AudioListener receives spatial streams, AudioDeviceOutput plays to a hardware device, and Wire carries the stream. Roblox discourages legacy Sound/SoundGroup/SoundEffect for new work where Audio objects are suitable.
- [Audio assets](https://create.roblox.com/docs/audio/assets) — uploaded audio must be rights-cleared, meet import requirements and pass moderation. Audio privacy controls which experiences can access private asset IDs.
- [AudioEmitter](https://create.roblox.com/docs/reference/engine/classes/AudioEmitter) — emits from its parent location; an Attachment, Camera or PVInstance parent is required for a valid spatial source. DistanceAttenuation/AngleAttenuation define how the source is heard.
- [AudioListener](https://create.roblox.com/docs/reference/engine/classes/AudioListener) — listens from its parent transform; wire its output to the device output. Reuse the existing SoundService listener configuration where possible.
- [AudioDeviceOutput](https://create.roblox.com/docs/reference/engine/classes/AudioDeviceOutput) — Player is an optional intended listener. If unspecified, wired streams are heard by everyone; define audience deliberately.

Engineering rule: validate the complete producer → emitter/listener → output graph and each Wire endpoint. Asset ID alone does not prove rights/access. An unset AudioDeviceOutput.Player is not a private-output guarantee.

## Economy and receipt behavior

- [Developer Products](https://create.roblox.com/docs/production/monetization/developer-products) — ProcessReceipt is the required server-side developer-product receipt processing path; PromptProductPurchaseFinished is not proof of a successful purchase.
- [MarketplaceService.ProcessReceipt](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) — receipt fields include PurchaseId, PlayerId, ProductId, PlaceIdWherePurchased and CurrencySpent. The callback may run on two servers for the same purchase concurrently, pending receipts can be called again after rejoin or a later purchase, and multiple purchases may be processed in non-deterministic order.

Engineering rule: implement receipt ownership/idempotency in Monetization and Security skills with persistent PurchaseId handling. Economy Balancer models the resulting flow; it must not invent purchase metrics or make reward grants.

## Rojo and release pipeline boundaries

- [Rojo](https://create.roblox.com/docs/projects/rojo) — file-system-first source sync/build tool; Roblox Creator Hub describes it as a community tool, not Roblox-maintained. Most teams can use partial management: Git owns code, while Studio/Team Create/packages retain assets and content not managed by Rojo.
- [Fully managed Rojo](https://create.roblox.com/docs/projects/rojo/fully-managed) — a complete source-controlled place needs deliberate asset merging and a staged CI publishing pipeline. Its example separates PR build/test from dev deployment, release tags and approved production publishing.
- [GitHub Actions secure use](https://docs.github.com/en/actions/reference/security/secure-use) — use least-privilege GITHUB_TOKEN permissions, protect secrets and pin external action dependencies to immutable full-length SHAs or a supported workflow dependency lockfile.
- [Workflow artifacts](https://docs.github.com/en/actions/concepts/workflows-and-actions/workflow-artifacts) and [artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations) — store, share and verify the provenance of build/test outputs.

Engineering rule: PR workflows run without publishing credentials. Production publishing uses a protected environment, approved operator, target allowlist and the exact reviewed artifact. A green CI result, tag or upload is not publishing approval.


## Developer-product receipt concurrency and durable grant semantics

- [Developer Products](https://create.roblox.com/docs/production/monetization/developer-products) — use ProcessReceipt for server-side developer-product grants; PromptProductPurchaseFinished is not a proof of purchase.
- [MarketplaceService API](https://create.roblox.com/docs/reference/engine/classes/MarketplaceService) — ProcessReceipt includes PurchaseId, PlayerId, ProductId, PlaceIdWherePurchased and CurrencySpent. The callback may run on two different servers concurrently for the same purchase, pending receipts can be delivered in non-deterministic order, and Roblox can fail to record a PurchaseGranted result, leaving a receipt unresolved.
- The current API says ProcessReceipt has no time-based retry schedule; NotProcessedYet is retried when the player rejoins any server in the experience or makes another developer-product purchase. Do not design around an assumed minute-based retry.
- A developer-product ProcessReceipt callback can be assigned by only one server-side script. Centralize the handler and delegate by validated ProductId.
- MarketplaceService now also exposes BindReceiptHandler for other receipt types, such as Robux transfer sender/receiver receipts. Do not conflate their TransferRequestId/ReceiptDecision semantics with developer-product PurchaseId/ProcessReceipt.

Engineering rule: persist PurchaseId deduplication with the durable grant state under the existing player-profile/transaction owner. Handle two-server concurrency, offline player, profile unavailable, out-of-order pending receipts and uncertain write outcomes. Never acknowledge an award before it is durably committed.

## Analytics event schemas and experiment controls

- [Custom events](https://create.roblox.com/docs/production/analytics/custom-events) — custom events are server-only in published experiences, daily aggregated (charts may take up to 24 hours), with a maximum of 100 custom event names. Use custom fields to compare event variants rather than multiplying event names.
- [Event types and limitations](https://create.roblox.com/docs/production/analytics/event-types) — documented global AnalyticsService request-rate limit is 120 + (20 × CCU) per minute; economy, funnel and custom events permit three custom fields; economy, funnel and custom event limits vary by resource/event/funnel category. Re-open this table before defining the schema.
- [Custom fields](https://create.roblox.com/docs/production/analytics/custom-fields) — custom fields are string values with a maximum of three supported field keys and a documented 8,000 unique value-combinations limit.
- [Funnel events](https://create.roblox.com/docs/production/analytics/funnel-events) — up to ten funnels and 100 steps per funnel; recurring funnels may use funnelSessionId to distinguish separate attempts. Analytics retains only the ten most recent unique funnelSessionId values per user per funnel.
- [Economy events](https://create.roblox.com/docs/production/analytics/economy-events) — log true source/sink outcomes from the server, after the transaction succeeds, using the documented flow and transaction types.
- [Experiments](https://create.roblox.com/docs/production/experiments) — in-experience experiments use configs, have a documented 14–60 day duration, at most two variants plus one control, and respect a rollout percentage. Metrics update on their documented cadence; check minimum detectable effect before launch.
- [Experience configs](https://create.roblox.com/docs/production/configs) — ConfigService:GetConfigAsync() retrieves global configuration, while GetConfigForPlayerAsync() retrieves conditional per-player config. New config changes are staged for Studio team testing before publication to live players; publishing can be immediate or gradual.

Engineering rule: define metric denominator/cohort/window before reading the chart, use low-cardinality event names and custom fields, and log only completed server-validated outcomes. A before/after observation does not establish causality. Treat sample size, MDE, rollout and observation window as part of the experiment design.


## Inventory, quest rewards and multi-profile transactions

- [DataStore best practices](https://create.roblox.com/docs/cloud-services/data-stores/best-practices) — use the existing profile/session-lock abstraction, stable keys, atomic transforms and serialized saves. UpdateAsync is a concurrency-safe update of one key; it does not create a multi-key transaction spanning two player profiles.
- [Client-server security boundary](https://create.roblox.com/docs/scripting/security/client-server-boundary) — client requests are intent. Server validates objective events, item ownership, inventory capacity, trade participants and claims.
- [Analytics event types](https://create.roblox.com/docs/production/analytics/event-types) — publish custom/economy events from server code only after successful outcomes; Studio/client calls do not populate live dashboards.

Engineering rule: progress uses a stable server-generated EventId and replay protection; each reward/upgrade/craft uses an OperationId and durable result. A single-profile transaction can be one profile mutation; a cross-profile trade or inventory/world-drop handoff needs an explicit journal/escrow/compensation path or must remain disabled. Do not assume two separate player DataStore writes are atomic. Quest daily/weekly periods use server time and stored period IDs, not client wall-clock time.


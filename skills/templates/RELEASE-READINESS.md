# Roblox Release Readiness

> A release checklist, not permission to publish. Publishing requires the approval in AGENT_EXECUTION_CONTRACT.md.

## Experience and player journey
- [ ] Correct target experience, universe and place IDs verified.
- [ ] First join, onboarding, core loop and natural session end tested.
- [ ] Main features and failure states work as intended.
- [ ] Mobile, desktop and gamepad layouts/controls tested where supported.
- [ ] Accessibility and reduced-motion behavior reviewed.
- [ ] Discovery icon, title, thumbnails and description accurately represent real gameplay.

## Code, security and multiplayer
- [ ] No new unexplained errors/warnings in server/client output.
- [ ] No duplicate scripts, remotes, UI or competing services.
- [ ] Valuable state remains server-authoritative.
- [ ] Client payloads are bounded, validated and rate-limited.
- [ ] Spam, replay, invalid state, team/ownership and range tests pass.
- [ ] Cleanup, player leave, respawn and shutdown paths checked.
- [ ] Performance measured in representative scenes/devices; limitations recorded.

## Data and monetization
- [ ] Existing profile/save architecture reused.
- [ ] Schema changes are versioned, backward-compatible and tested safely.
- [ ] Purchase receipts are handled server-side and idempotently.
- [ ] Product IDs, grants, prices and entitlements verified against the real experience.
- [ ] Non-paying progression remains viable and fair.
- [ ] No production migration or live price change without approval.

## Assets, rights and moderation
- [ ] Asset provenance register complete for new release assets.
- [ ] Creator, source, license and permission evidence checked.
- [ ] Audio and image asset IDs verified; no invented placeholders.
- [ ] No copied protected content, misleading advertising or fake gameplay.
- [ ] Maturity questionnaire matches actual content.
- [ ] Current Roblox documentation/policies rechecked where rules may change.

## Operations and rollback
- [ ] Baseline checkpoint recorded.
- [ ] Known issues and mitigations documented.
- [ ] Rollback procedure verified.
- [ ] Monitoring/analytics events are defined and privacy-conscious.
- [ ] Support / incident owner and stop conditions identified.
- [ ] $0 / 0 Robux cost check completed.

## Approval gate
- Release target: [Experience/place]
- Diff / commit / saved place version: [Fill in]
- Tests and evidence: [Fill in]
- Known limitations: [Fill in]
- Requested approval for publish: [Not requested / pending / granted with evidence]
- Published: [No by default; verify operation result]

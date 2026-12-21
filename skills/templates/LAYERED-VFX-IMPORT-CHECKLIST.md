# Layered VFX Asset Import Checklist

## Before export

- [ ] Each source layer has a unique stable name.
- [ ] Geometry has intentional origin/pivot and applied transforms.
- [ ] Normals, UVs and scale are inspected.
- [ ] Hidden/internal geometry is removed only when safe.
- [ ] Collision is disabled or configured for cosmetic use.
- [ ] Textures are packed/linked and source files retained.
- [ ] Alpha, frame padding, orientation and frame order are checked.
- [ ] Unreal-only material/shader behavior is baked or explicitly dropped.
- [ ] Asset provenance and reuse rights are recorded.

## Roblox Studio import

- [ ] Import into a disposable place or isolated folder first.
- [ ] Verify MeshPart scale, orientation, normals and pivot.
- [ ] Verify SurfaceAppearance maps and texture permissions.
- [ ] Verify particle texture and flipbook properties if used.
- [ ] Check transparency sorting from front, side, rear and orbit views.
- [ ] Check z-fighting and depth offsets.
- [ ] Confirm no unexpected collision, touch or query behavior.
- [ ] Move into the target asset folder only after review and approval.

## Runtime assembly

- [ ] Reuse existing VFX service and effect IDs.
- [ ] Server validates gameplay event; client renders cosmetic detail.
- [ ] Parameters are bounded and remote calls rate-limited.
- [ ] Start/cancel/cleanup lifecycle is explicit.
- [ ] All temporary instances and connections are cleaned.
- [ ] Reduced-motion and combat readability are considered.

## Evidence

- Source file paths:
- Export settings:
- Studio place / version:
- Import screenshots:
- Console warnings/errors:
- Known limitations:
- Approval status: PASS / FAIL / BLOCKED / NOT RUN

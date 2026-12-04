# GENISOM base L1

Candidate engineering-description conversion of the base point-foot 钢镚 L1,
not L1 Maker, L1 EDU or L1-W. Independent reviews and publication are pending.

- Maker source: [`zsibot/genisom_model`](https://github.com/zsibot/genisom_model/tree/e6aa98e22d38ae3fdf4d448f79820295e78e83a5)
- Commit: `e6aa98e22d38ae3fdf4d448f79820295e78e83a5`
- Entry: `zsl-1/urdf/ZSL-1.urdf`
- Geometry licence: **BSD-3-Clause**, copyright ZsiBot; original notice in `LICENSE`.
- Product: https://www.genisomai.com/product-robot/L1

## Identity evidence

[Maker documentation at b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92](https://github.com/zsibot/genisom_docs/blob/b74dc07f946a4cf3f43a67311d8cd7c3c3eaab92/l1/md/03-system-architecture.md)
labels `l1/assets/downloads/zsl-1-urdf.rar` as the base L1 URDF.
Archive SHA-256: `2694e81610852b114cf623c71d8c2b4d4fd3a8db5a237aa9b5ee6be1f84aaa5a`.
All 17 imported meshes byte-match that archive. Link definitions, joint
transforms and angular limits match after normalizing model/package names.
The licensed source changes joint effort/velocity from the archive's zero
placeholders to 28. These values are retained, not performance guarantees.

## Candidate geometry

Build with `python -m gri_models.build '=l1' --no-render`.

- 17 visual bodies: one body, four three-link legs, four fixed feet.
- 12 revolute joints, with original source angular limits.
- Illustrative pose: hips 0.8 rad, knees -1.6 rad; other joints zero.
- Unscaled source bounds in that pose: **626.760 × 376.306 × 414.056 mm**
  (length × width × height). All four foot minima lie on the ground.
- Maker nominal standing dimensions: approximately **630 × 360 × 415 mm**;
  the width is not forced to match. Pose and geometric envelope differ.
- 220,000 output triangles, 1,097,280-byte meshopt GLB.
- GLB SHA-256: `4e80e7d8feca2c82adf4f1cfce0488d7267bbfbd5193a885d970d1cfcdaa473a`.

Live listing `l1` has no photo or height field. Original maker product photo,
dimension drawing, documents, archive, live DB snapshot, URL/hash provenance
and independent structural checks are preserved locally in ignored
`review/l1/sources/`. The drawing depicts another stance (382.8 mm height);
it is not a target for rescaling this pose. No performance simulation or
visual-review approval is implied by the automatic checks.

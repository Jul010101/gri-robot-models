# Published-listing 3D coverage audit — 3 December 2026

Live database snapshot, after A3 Ultra publication: **186 of 2,052 published
listings have a published `robot_models` record (9.1%).**
This is listing coverage, not the number of downloadable packages or assemblies.
It is not an estimate of the eventual achievable coverage.

The denominator includes components: 427 actuators, 112 reducers, 91 lidars and
121 other components (751 listings), as well as 102 dexterous-hand listings.
These require different source discovery and geometry checks from full robots.

| Category | Published listings | Published 3D | Missing 3D |
|---|---:|---:|---:|
| Industrial arm | 449 | 53 | 396 |
| Actuator | 427 | 0 | 427 |
| AMR | 228 | 0 | 228 |
| Cobot | 186 | 80 | 106 |
| Other component | 121 | 0 | 121 |
| Reducer | 112 | 0 | 112 |
| Dexterous hand | 102 | 21 | 81 |
| Humanoid | 92 | 17 | 75 |
| Lidar | 91 | 0 | 91 |
| Service | 79 | 0 | 79 |
| Quadruped | 43 | 11 | 32 |
| Mobile manipulator | 32 | 4 | 28 |
| Exoskeleton | 27 | 0 | 27 |
| Outdoor | 20 | 0 | 20 |
| Drone | 19 | 0 | 19 |
| Education | 14 | 0 | 14 |
| Medical | 6 | 0 | 6 |
| Underwater drone | 4 | 0 | 4 |
| **Total** | **2,052** | **186** | **1,866** |

## Candidate acceptance

`registry/coverage-queue.json` tracks every published listing by exact slug.
Initial reconciliation: 186 live, 35 missing listings with an existing
permission/identity request, and 1,831 awaiting source audit. The last number
does **not** mean those listings lack usable files. Existing requests are
linked to prevent duplicate outreach; their replies still need review.

### Fastest-first execution order

1. Exact model + clear geometry licence + all meshes present + standalone
   URDF/MJCF: build first.
2. Same evidence, but Xacro expansion, multiple repositories, CAD tessellation
   or documented joint/pose fixes required: next batch.
3. Ambiguous variant, incomplete geometry or unclear rights: resolve the
   specific blocker with the manufacturer before publication.
4. No source found after checking the manufacturer's resources: request an
   exact-version model and redistribution permission.

An outreach request should identify the affected listings, request URDF/MJCF
with meshes or a complete STEP assembly (GLB/FBX/OBJ also usable for exterior
display), ask for hardware revision, dimensions and joint information where
available, and explicitly cover web display, conversion and downloadable
redistribution with maker attribution. Never imply an exterior-only CAD model
contains validated articulation or internal components.

Check existing permission and maker-contact records first. Send external
email only through the GRI HighLevel sub-account, with a dry run and a recorded
message ID. Previously sent requests remain pending rather than being resent
as a new batch.

Count an import candidate only when a currently published listing without 3D
matches a specific source model, its licence covers the geometry and permits
redistribution, and the referenced geometry exists. A family-name match alone
is insufficient. Conversion and independent review still determine publication.

First bounded audit: FANUC, Yaskawa, KUKA and ABB source repositories. ABB's
ROS-Industrial repository is community-maintained; its provenance must remain
explicit. Pending variant, licence or completeness questions are recorded
separately, not counted as confirmed additions.

## Reproduction

Read published listings through `gri_models.sources.gri_db.robots()`, filter
`status == 'published'`, then join their IDs to
`robot_models?select=robot_id,status&status=eq.published`. Group by
`category_slug`; count each listing once. The older `registry/status.json`
snapshot is not the source of these totals.

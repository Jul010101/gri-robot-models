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

## Overnight execution and decisions

The initial table above is the baseline, not a rolling total. The queue's
`generated` timestamp and counts identify its latest reconciliation.

- A3 Ultra was an omitted import; its exact P1.0 manufacturer model is live.
- The bounded cached-source check did not substantiate a promise of dozens of
  immediate additional industrial arms. Many filenames match existing models
  or variants without a published listing. This does not establish that all
  remaining industrial-arm listings lack source files.
- Seven exact candidates were built: Reachy 2, Fourier GR-1/GR1T1, and
  RealSense D405/D415/D435/D435i/D455. Each requires independent review.
  D436 was excluded because its upstream Xacro references D435 geometry.
- D405/D415 manufacturer shells omit visible front optical details. They must
  disclose these omissions; “no optical performance” alone is inadequate.
- Reachy 2 exposed chained-mimic and meshless-driver bugs. Source import now
  composes mimic offsets before baking the rest pose; the website applies only
  delta motion afterward. Regression tests cover both sides.
- Small static camera models need size validation suited to components.
  They expose orbit only, with no invented articulation or exploded internals.
- Owner approval now permits GPL/CC BY-SA with full compliance, and accurate
  exterior-only geometry. NC remains excluded. Implemented GPL support is
  deliberately per-package: global GPL policy remains review-required.
  A public hash-verified source archive, retained licence, and an independent
  `corresponding_source_complete` pass are required before publication.

### Manufacturer requests sent

Nine new targeted requests were sent through the GRI HighLevel account after
dry runs and duplicate checks: Efort, Inspire, Yaskawa, Kofon, MOONS, EYOUBOT,
Comau, CubeMars and Hikrobot. They explicitly name 27 listings and request exact
files/revisions and conversion, web-display and download rights. These are
requests, not manufacturer approvals or 27 guaranteed additions.

Message IDs, contact-source URLs and send results are in
`registry/coverage-outreach-2026-12-03.json`; finished request text is under
`docs/requests/2026-12-03/`. Do not resend these as fresh outreach. The tenth
candidate, Jinan Keya, was held because the proposed email was not directly
verified on an official page. Existing requests from 2 December were not chased.

### Remaining roadmap

1. Finish independent reviews of these seven candidates; publish only passed
   versions and retain exact held reasons for the others.
2. Reconcile the live database into the full coverage queue and link the 27
   newly requested listings to their existing message IDs.
3. Audit the next exact matches from official repositories/CAD catalogs.
   Expand source discovery beyond robot_descriptions/Menagerie; suppress
   family-only false matches (for example hydraulic Atlas vs electric Atlas).
4. Review manufacturer replies for exact rights/revisions before importing.
   Do not describe a reply or permission request as maker verification.

No defensible total “eventually achievable” count exists until exact-source
audits and manufacturer replies establish it. Unaudited listings must not be
reported as licensing-blocked or no-source.

## Reproduction

Read published listings through `gri_models.sources.gri_db.robots()`, filter
`status == 'published'`, then join their IDs to
`robot_models?select=robot_id,status&status=eq.published`. Group by
`category_slug`; count each listing once. The older `registry/status.json`
snapshot is not the source of these totals.

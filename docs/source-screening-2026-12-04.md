# Additional source screening — 4 December 2026

These are bounded screening results, not a claim that all available robot
models have been exhausted. Last reconciled coverage: 205 published 3D models
among 2,134 published listings.

## XT32 and OS1 follow-up

Hesai XT32 has a built static-exterior candidate from Clearpath's pinned
`b3b2bfe9a8b17a28b09428a156d9ec9fbaaab6ee` sensor description, BSD-3-Clause.
The listing-linked maker brochure specifies 76 mm height and 100/103 mm
top/base diameters; the mesh matches those dimensions. Its 108.753 mm full
X envelope includes the connector projection. One body, no joints, orbit only;
Independent reviews passed. XT32 is published as `90e713d9d8f2`; public
page, GLB, preview and front-image smoke checks passed after one site-health
timeout delayed the initial publication attempt. The omitted trailing cable
remains explicitly disclosed.

ROBOTIS HX5-D20-MLT/MRT and XT32 licence notices deployed in site commit
`ebb3c83`, Vercel deployment `dpl_7X1MnJwzidrLuZEsyG52b1UVwTeH` (READY,
aliased to production). This deploy is notice preparation, not publication
approval; independent model reviews remain required.

Following XT32 publication, live DB reconciliation found **206 models among
2,140 published listings**. Six newly published listings (five Deep Trekker
underwater vehicles and WingtraRAY) were added to the unaudited queue; no
existing published listings disappeared. ROBOTIS reviews initially lacked
accessible SKU PDFs and, for the left hand, a real product reference image.
Evidence recovery is in progress; these hands have not been published.

Ouster OS1 remains an incomplete source audit: the Clearpath capless mesh
matches Rev7-family dimensions, while the listing performance matches Rev8.
Optional base/halo/fins cannot establish generation equivalence. The audit
also flags the stored listing photo as OS1 Max on the current maker page
(https://ouster.com/products/hardware/os1-lidar-sensor); this needs an
independent photo check. No photo was deleted and no OS1 model was published.

## Cached maker repositories

57 checkouts representing 55 repositories received filename/identity screening,
including URDF, Xacro/macros and MJCF/XML. This was not a fresh dependency and
licence audit of every repository. No additional conversion-ready exact match
was established in that pass. The ROKAE checkout was initially excluded because
a parallel audit owned it; subsequent suggested CR-series additions were
already represented in `catalog.py`, not new coverage.

P7 at Linker Sim historical revision
`e84cdc2b663510b07de335ceeef37f6185ed5a66` has none of its 16 referenced LFS mesh
payloads in the local cache. No licence was established across nine P7-bearing
refs, and retail identity remains unresolved. Missing cached bytes alone do not
prove the upstream payloads are unavailable.

## robot_descriptions and Menagerie

All 272 inventory records were screened against the current queue and catalog:

| Stored-proposal disposition | Records |
|---|---:|
| Published proposals already cataloged/live | 54 |
| Proposes a missing published listing | 20 |
| Proposals only outside the published queue | 3 |
| No stored proposal | 195 |

These are description records, not unique robots. Of the 20 missing-listing
proposals, 17 were identity mismatches and three were the existing UR15/20/30
graphical-documentation permission holds. Typical false matches were ANYmal
B/C/D to X, hydraulic to electric Atlas, Franka FR3 to Fairino FR3, and
DEX-EE to DEX-EE Chiral. The 195 unmatched records were name/maker-screened but
not all subjected to complete source-closure audits.

One additional lead merits follow-up: `1x-eve`, using original Halodi EVE R3
sources rather than the unlicensed aggregation. The cached aggregation has
25 unique mesh dependencies, nine absent qb_hand meshes, and no repository
licence. The upstream source, hand rights and exact generation mapping are
under separate investigation.

## New manufacturer-source findings

- **Neuromeka Moby RP:** official `neuromeka-robotics/moby-ros2` at
  `8bd5c2a52d155e883e329f294fb87a6930f2aaaa`, entry
  `moby_description/urdf/moby.urdf.xacro`, `moby_type:=moby_rp`.
  AMRs are eligible. Root MIT, package BSD-3-Clause and Intel Apache notices
  require accurate aggregation; mixed permissive licences are not themselves
  disqualifying. Exact configuration and third-party sensor mesh provenance
  are undergoing further verification.
- **Moby Agri:** the Agri generation block is commented out and visual YAML
  points to nonexistent mesh paths in both ROS2 and ROS1 sources. Mesh files
  alone do not establish a complete working robot description.
- **Topstar:** `MatrixZTlab/topstar_ros2` at
  `bb45f54dc6a311e56d5eb06470787c89e5532518` contains H1/H2 humanoid work,
  not the queued R/TRH/TRV industrial robots. No whole-repository licence was
  established. Earlier claims that it supplied licensed industrial variants
  were not substantiated.
- **Siasun:** the 3Dfindit catalogue returned HTTP 403. Product pages establish
  product identity but no exact downloadable, licensed geometry was verified.

No outreach was sent in these audits. The approved ten new requests have
already been used. No new models were published on the strength of screening
alone.

## Permission-thread check

On 4 December, all ten existing GitHub permission threads were checked:
JAKA, AUBO, EngineAI, Galaxea, FAIRINO, Fourier, Kawasaki, LinkerBot, ROKAE
and Reachy Mini. All remain open with zero replies from other accounts.
No comments or duplicate requests were sent. This check does not cover email
replies and establishes no new permission to publish.

## EVE and Moby candidates — independent review outcomes

- **EVE:** complete source closure established at
  `robot-descriptions/halodi-robot-models@5d1d5eb3c15c9979f94b9611142158b9d80127ba`,
  with Apache-2.0 Halodi and BSD-3-Clause qb notices retained. Candidate has
  66 visual bodies, 23 moving joints and authentic 1.827 m height. Historical
  maker imagery supports lineage, but the independent reviewer did not approve
  association with the later industrial listing. Wheels incorrectly grouped
  as feet were corrected in catalog overrides and the rebuilt manifest was
  checked. Visual re-review remains pending while identity is held. No publication.
- **Moby RP:** the older default configuration is not the listed V3.3.
  Current pinned `moby_rp_v3` does produce a 959.1 × 659.1 × 601.3 mm platform
  with Indy7 and 14 moving joints. Visual review passed. The original maker
  company-profile PDF, page 23, was supplied locally with SHA-256
  `30289278c6252dc36403b0d5ff35ad87e9198e887e497cb28522729dc3287729`.
  It confirms V3.3's 960 × 660 × 600 mm platform and equipment. The independent
  reviewer still held identity because no explicit maker mapping from the
  repository's V3 selector to V3.3 was found. Matching dimensions alone were
  not treated as approval. No publication.

These holds do not establish that the assets are unusable in all contexts.
Neither will be retried against unchanged evidence merely to seek a passing
verdict. The next audit covers additional published hand/end-effector models.

The technical policy now recognizes the two exact combined permissive
expressions `Apache-2.0 AND BSD-3-Clause` and `MIT AND Apache-2.0`, with both
original notices required. Unknown, copyleft and restrictive expressions retain
their existing treatment; no general expression parser or review-gate bypass
was added. Both candidates now pass technical build checks but retain their
independent identity holds. Full Python suite: **236 passed**.

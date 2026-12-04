# Additional source screening — 4 December 2026

These are bounded screening results, not a claim that all available robot
models have been exhausted. Last reconciled coverage: 205 published 3D models
among 2,134 published listings.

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

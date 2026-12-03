# Overnight continuation — 4 December 2026

Work continues under the owner's overnight authorization.

## Published

- Noetix N2: `b9b441a798f2`, independent visual/evidence review passed,
  publication smoke passed. Official 18-joint model, 21 bodies, 1.139 m high.
  BSD licence notice deployed; README points to GRI source and live download.
- Coverage queue now records 193 published models against the 2,052-listing
  scope. This includes components, not only complete robots.

## In progress

- Husky A300 and Warthog W200: complete standard Clearpath assemblies built,
  automated checks passed, independent reviews running. Licence notices deployed
  in `dpl_B1NvQC7nj193vCdNnU97sYRGqd57`.
- PAL TIAGo OMNI Base and Robotnik RB-Vogui: official pinned sources audited,
  conversion underway. Neither is publication-cleared.

### Subsequent publication checkpoint

Husky A300 (`c275a3b2c384`), Warthog W200 (`fd16baefcb8e`) and PAL
TIAGo OMNI Base (`053f59888eec`) passed independent visual/evidence gates,
published and passed all smoke checks. Model READMEs include live downloads.
Wheels now have their own part group and translated label; Clearpath assembly
wrappers are publicly inspectable at pinned GRI commit
`33e1e1f5f4e5a510783a0bbb7fcd538edad3dc9f`, with maker dependencies pinned.

Current live DB reconciliation: **196/2,052**. Queue: 1,793 unaudited sources,
27 new manufacturer requests, 34 earlier requests, GR-1 variant hold,
RB-VOGUI geometry hold. None of the unaudited count implies no usable source.

Website label and licence changes deployed as
`dpl_EB1Pjn1fMjcaHxTXhFiHfi6TpHGk` (site commit `43c4d3a`).
The task website now has its own frozen-lockfile dependencies rather than a
shared node_modules symlink: the shared target became unusable and caused
missing render packets. Renders were regenerated and independently reviewed.

## GR-1: source blocker resolved; identity remains held

Lossless pageable STL projections and exhaustive URDF reference mapping now let
the independent reviewer inspect the actual binary source. Trusted verification
checks 83 references, 59 meshes and all 67 upstream files against pinned Git
bytes. The original source capsule is unchanged.

The latest valid independent evidence review passes licence coverage, permitted
use, complete corresponding source, dimensions and DoF. It holds identity,
variant and related visitor claims because the GR1T1 directory/README conflicts
with the URDF's `gr1t2` robot tag. Do not publish or rerun merely to seek a pass;
obtain evidence resolving that conflict first.

Verification code received separate adversarial review. Fixed ordinary XML
comment handling, recovery after unavailable Git objects, legacy packet refresh,
and reader truncation of long closure-map lines. Full suite: 176 passed before
the pageable-map formatting change; targeted suite afterward: 61 passed.
Code and N2 records pushed through `ef3cb57`; later outcomes remain incremental.

No extra manufacturer messages have been sent in this continuation.

### Dingo-O publication

Clearpath Dingo-O (`32778ec9ae8c`) passed independent visual/evidence gates,
published and passed smoke checks. Bare four-mecanum-wheel configuration is
supported by the listing's omnidirectional specifications. The source omits
upright antennas visible in the maker's hero rendering; this is disclosed.
The assembly wrapper is public at `7b618453db74dffd9503a78519327660e073b530`.
Notices deployed in `dpl_9wrkVB2c5b63mvGCNGbHhxMeaBp7`.

Reference fetches initially failed TLS and silently fell back to a GitHub
placeholder. Recovered the source auditor's original manufacturer image bytes,
verified their SHA-256 hashes, rebuilt references, and recorded the original
download method (same S3 object via virtual-host URL, certificate verification
disabled for dotted-bucket mismatch). Both genuine references were confirmed
in the packet before the successful independent visual review.

Latest live DB count: **197/2,052**; 1,792 source-audit-pending, 27 new requests,
34 earlier requests, one variant hold and one geometry hold. Five complete
robots were added during this continuation. No claim of full coverage.

## Additional bounded source audit

No acceptance-ready import found for these specific leads; this is not a
whole-web absence claim:

- Petoi Bittle X V2 / Nybble Q: `PetoiCamp/ros_opencat` at
  `85962928970ee47f38d53cad56f8e304863a87f5` describes legacy Bittle/Nybble.
  Package MIT notices do not establish all mesh rights; maker printable assets
  in NonCodeFiles have non-commercial restrictions. Exact variants unresolved.
- Innok INSPECTOS / RAINOS: official `innok_heros_description` at
  `23ce50901a2550765f3aee18a33b935a813ebb11` identifies Heros, not those products.
- DJI RoboMaster EP Core / S1: official SDK at
  `ff6646e115ab125af3207a4ed3df42cc76c795b2` has no complete robot meshes/URDF.
  Community simulation projects still need geometry provenance verification.
- temi V3: official SDK at `ae1c713cb89ccd9b1e6fe2d497a4e05c1c45edad`
  did not establish an exact complete model.
- Padbot X3: Auki integration lead does not establish manufacturer geometry
  provenance or licence.

Robotnik's original base dimensions are supported by its official 2021
datasheet (JB.04.21): 1040 × 650 × 530 mm, 150 kg payload, 235 mm wheels,
approximately 735 mm wheelbase. Scanner protrusions explain larger overall
source bounds. Evidence review passed, but visual review holds apparent
unsupported scanner geometry. Investigation confirmed an upstream omission:
the scanner macros have no brackets, and the original transforms leave a 63 mm
vertical gap below the chassis. Independent scene-transform evaluation matched
the importer within 2.7 nanometres. Do not invent supports or reposition sensors.
Hold for corrected maker geometry or clarification.

Further bounded audit found no exact import-ready source:
- DOBOT ATOM / Max: official `dobot_atom_ros2` at
  `695c8da4bca8da43b4e2171480f3e63cc9239c0e` and `dobot_atom_urdf` at
  `d27e011e490c59002097966ef22492d98d06f6a4` do not resolve P2/P3/W configuration
  mapping to the retail names. Package Apache declaration lacks a supplied
  licence/notice file; mesh rights/completeness not established.
- LinkerBot humanoid / V2: `linker-sim-assets` at
  `ebe8e62e1e41351d95754b75bd4c15032af38bcc` LW-v0 is a tabletop workstation,
  not the listed differential-drive humanoid.
- 1X EVE / NEO: `1xgpt` at `006973446bda975b93a7f93ac6a41e33ddccc865`
  did not establish a complete licensed exterior model.
- Ghost Robotics discovery yielded no acceptance-ready pinned model.
Web search was unavailable for this slice; findings concern inspected GitHub
sources only, not all possible manufacturer CAD.

### Next bounded candidates

- myCobot 320 M5 and Pi: exact official 2022 URDFs were located at
  `elephantrobotics/mycobot_ros@8a2347b5db17d46b4955546fa862c61b61bcc035`.
  Initial builds exposed ignored COLLADA millimetre units, producing a false
  208 m height. The importer now applies file units to mesh vertices and scene
  translations before URDF transforms, preserving metre-valued joint offsets.
  Corrected M5 dimensions are 144 × 221 × 553 mm; Pi 153 × 210 × 554 mm.
  Twenty-four unit tests and the 200-test full suite passed. A follow-up audit
  of all 226 catalog entries found no other Elephant entries affected; the
  216 cached millimetre DAEs are not 216 published models. Independent model
  reviews are running; neither candidate is approved or published yet.
- Doosan A0509F: `doosan-robotics/doosan-robot2` at
  `243af5d1a071f030818bbcd6e9e5ee23d9edacae` supplies `a0509.white.urdf`
  under `dsr_description2/urdf/` and Apache-2.0 notices. The bounded audit
  resolved all 28 mesh references, but did not establish F/S exterior
  equivalence or finish texture dependency checks. Exact-variant research
  continues; shared reach and payload alone are insufficient.
- Leju Kuavo: `LejuRobotics/kuavo-ros-opensource` at
  `0db682cc6efc426fe6e7cbc7d36d01c9f58bec14` supplies
  `src/kuavo_assets/models/biped_s45/urdf/biped_s45.urdf`, with all 38 mesh
  references resolving. The generic listing is not yet mapped to hardware
  version 4.5 and its selectable hands; third-party hand provenance remains
  unverified. Root MIT alone does not settle those questions.

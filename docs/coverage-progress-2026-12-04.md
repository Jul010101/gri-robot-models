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
  reviews both passed. Both are published: M5 `8a6e3758437c`, Pi
  `e8d78a03f686`. M5 smoke passed immediately; Pi's image request timed out
  during TLS connection and its separate full smoke retry passed.
  Maker notices deployed in website commit `06a5835`,
  deployment `dpl_8jkchq2DJnrcmNovqDQfTiAXGoL7`.
- Doosan A0509F: `doosan-robotics/doosan-robot2` at
  `243af5d1a071f030818bbcd6e9e5ee23d9edacae` supplies `a0509.white.urdf`
  under `dsr_description2/urdf/` and Apache-2.0 notices. The bounded audit
  resolved all 28 mesh references. Follow-up parsed all referenced DAEs and
  found no external image textures. Official manuals distinguish the S
  force-torque-sensor variant (903 mm reach) from the 900 mm base model and
  identify F as non-FTS, but do not map the F exterior to this URDF. F remains
  held for exact maker geometry evidence. Other missing Doosan entries are
  A0509S/A0912F/A0912S, also without exact suffixed descriptions; unsuffixed
  models are already cataloged. Shared reach and payload are insufficient.
- Leju Kuavo: `LejuRobotics/kuavo-ros-opensource` at
  `0db682cc6efc426fe6e7cbc7d36d01c9f58bec14` supplies
  `src/kuavo_assets/models/biped_s45/urdf/biped_s45.urdf`, with all 38 mesh
  references resolving. The generic listing is not yet mapped to hardware
  version 4.5 and its selectable hands; third-party hand provenance remains
  unverified. Root MIT alone does not settle those questions.

### Official CAD leads requiring rights or configuration evidence

- Hanwha now supplies exact HCR-3A/5A/12A CAD through official announcement
  `https://hanwharobotics.com/en/newsroom/download_view?menuSeq=85&bbsTypeSeq=12&bbsSeq=133`
  (28 August 2026). HCR-3A attachment 115 has SHA-256
  `152de5116851fa4e363eeff7996e3db33525b5cff86a43c0b24911b9af3adc8c`,
  containing `Body HCR3A R00 3D.stp` (27 manifold solid BREP entities).
  No external document references were found, but completeness needs rendering.
  Download permission for integration/planning is not a public redistribution
  licence. Tenth authorized targeted request sent via GRI HighLevel to
  `rbt_sales@hanwha.com`: `highlevel:g3hPUVImiLsrOMx6nYIH`. Official contact
  verified in Hanwha's June 2025 brochure. Prior-contact checks covered local
  registries, production outreach/contacts and all accessible GRI HighLevel
  contacts/conversations/messages. All ten authorized new requests are now used.
- Han's Robot / Huayan official `https://www.huayan-robotics.net/service/download/3dmoxing`
  lists HY-15 (1192), HY7 (1191), ECHO15 (1190), Echo-05 (1189), Echo 3 (1188).
  Download requires information submission; none submitted. No inspected archive
  or redistribution licence yet.
- Epson official `Epson-Robots/epson-robot-ros2` at
  `7ead19a7189e052ab7fb49fdc6922f484f893cdd` includes
  `epson_robot_description/models/GX8-C452S/urdf/epson_robot.urdf.xacro`.
  Four STL references resolve; `j3` is an explicit zero-size primitive.
  Apache-2.0 notices exist. Follow-up resolved the configuration: Epson's
  `https://files.support.epson.com/far/docs/gx_robot_r10.pdf` pp.144–145
  identifies C452S as 450 mm reach, 200 mm Z stroke, Standard/IP20, tabletop;
  pp.150–152 share drawings across GX8-A/B/C452S, and p.404 groups them as GX8.
  The listing explicitly covers multiple lengths/configurations, so a clearly
  labelled C-generation representation is supported, not a claim to show the
  original 2022 A model. Four actuated joints include a geometry-less J3 whose
  child J4 carries the translating/rotating shaft. Import/build now underway.
- Kassow's Bosch Rexroth ROS2 guide says descriptions must be requested from
  Kassow; mentioning `kr810/urdf/kr810_description.urdf.xacro` establishes
  neither downloadable source nor geometry rights.
- Denso HS035A1-N: inspected official ROS2 tree did not supply that exact model;
  its selectable Z strokes also need explicit configuration mapping.
- Elite DC300: no complete exact assembly established in the inspected official
  sources. `arc-base@2a742519649c3127cbf52409f7703f20634a6eb0` is a Java plugin,
  not a robot geometry package.

### Updated listing scope

Live reconciliation after myCobot publication found **82 newly published
listings** since the 2,052-listing baseline; none had disappeared. The queue now
covers **2,134 listings, 199 with published 3D**, with 1,869 source audits
pending, 30 named listings covered by ten new requests, 34 earlier requests,
one variant-identity hold and one source-geometry hold. Counts are snapshots
of a changing directory, not a fixed denominator.

`dobot-cr16` has now become published, removing its prior listing-status
blocker. Its existing catalog entry uses official
`Dobot-Arm/DOBOT_6Axis_ROS2_V4@7807ef8fb31e8f86a76cd474a4a9cddffef6eca9`,
`dobot_rviz/urdf/cr16_robot.urdf`, MIT Copyright 2026 Dobot.
All seven STLs resolve; none duplicates its corresponding CR10 mesh.
The official CR16 drawing matches 176.5/512/363/125 mm source dimensions.
Review must retain disclosures: source upright bounds 1231.8 mm versus drawing
1223 mm, terminal offset 108.4 versus 111.4 mm, J3 source limits approximately
±163.9° versus published ±160°, and source velocities not hardware guarantees.
The exact CR16 bare-arm build is underway; no CR16A/CR16LA substitution.

Epson licence notice deployment is ready: website commit `e028a24`,
`dpl_6YoZgHpTdcmn8aMPSSVH3RuQg256`. Visual review passed, but independent
evidence review **failed identity**: the current listing's maker source/photo
represents GX8-A652S, not GX8-C452S. This supersedes the initial import
recommendation above. Shared family drawings do not establish that this
listing represents the newer generation. No publication: obtain exact
licensed A-generation geometry or use a separately sourced GX8C listing.

CR16 build passed all automatic checks: 7 bodies, 6 revolute joints,
232 × 395 × 1232 mm, 65,596 faces, approximately 327 KB. Existing deployed
Dobot notices already include CR16. Both independent reviews passed.
Published version `3fa3eef8107a`; initial release-image fetch timed out,
separate full smoke retry passed. Reconciled live count is now **200/2,134**.
The queue records 1,860 pending source audits, seven partially audited source
leads, 30 newly requested listings, 34 earlier requests, two variant holds and
one geometry hold.

### Next RealMan batch

Official `RealManRobot/rm_robot@62869d45c2c66b8a0ee6265612ebb812a0f2ad5f`
provides exact standard-model descriptions:
`rm_description/urdf/RM65/rm_65.urdf`,
`rm_description/urdf/RM75/rm_75.urdf`, and
`rm_description/urdf/ECO65/eco65.urdf`, for published slugs `rm65`, `rm75`,
`eco65`. Their 7/8/7 visual DAEs and matching collision STLs resolve; DAEs use
metres and no external textures. Manufacturer ROS docs distinguish standard
models from `_6f`/`_6fb` sensor variants; listing specs match standard
610 mm reach, 5 kg, and 6/7/6 DoF.

Pinned root LICENSE and explicit README “all packages” grant are Apache-2.0,
Copyright 2024 realman-robotics. `rm_description/package.xml` instead says BSD
with TODO template fields; preserve and disclose this inconsistency for
independent licence review. Standard-model builds are underway, not yet
approved or published.

Bounded checks of Dr Robot's four inspected control repositories found no
complete geometry; the Jaguar community description is not established maker
source. NEURA's inspected public organization had MiPA, not the queued targets.
No exact licensed complete descriptions were established for the inspected
Agile or SEER variants. These are bounded audit findings, not proof of absence.

RealMan expanded to five standard arms with `eco63` and `rml63`, both
900 mm configurations excluding the longer force-sensor variants. All five
builds pass automatic checks. First reviews identified a real distribution
issue: upstream's LICENSE is only Apache boilerplate, not the full text.
All five packages now preserve that notice and also ship the complete
canonical Apache-2.0 licence through the existing declared-licence mechanism.
Website notices updated and deployed: `b9445d3`,
`dpl_CTXNL2pKeTuLTN68QJGtY49Xbj5E`.

Initial RM75/ECO65 visual packets had only an RM65 screenshot after reference
downloads failed. Exact official references were recovered with recorded
hashes: RM75 manual's seven-joint `RM_75_image1.png`
(`217ae729b19c7755a5327b65292cff192da88759fa13d355a7f53131975bf41f`)
and ECO65 standard product image
(`5a6da1cb5730a669c2a5e9fe54bdfe78b03fc9edff3ef4c159ca041f3c713a77`).
Reference refresh preserved original URLs and labels; the reused RM65/RM75
marketing hero is explicitly not independent identity evidence.
Corrected five-model reviews are running. RML63's listing category was corrected
from `humanoid` to `industrial-arm` using existing `curate.py`, with evidence in
`data/pipeline/data/curated/rml63.json` and the curation log. Other product
fields/specifications were preserved. Refresh RML63 review facts after the
active batch completes so its publication decision uses the corrected listing.

Latest RealMan checkpoint: ECO63 `b1814a9fc78d`, RM65 `d7f3e3a5bc72` and
RM75 `4069479cd8df` are published and smoke-verified. Live reconciliation is
203/2,134. RML63's initial silhouette failure was resolved with the official
paired orthogonal drawing: the same link is straight-looking in one projection
and curved in the perpendicular view. Raw source curvature is authentic, not
an invented hardware-generation difference. Revised visual review passed.
Drawing SHA-256:
`f4421ac86fd910bb6819e460d16a2dc2041f29e1d5f167d956200c0101366e3d`.

Generic licence headers now accurately refer to quoted owner declarations,
not automatically to package.xml. Corrected package notices retain the original
copyright and full Apache text. Website commit `5d296a8`, deployment
`dpl_DcpfBuLC5uzMKyQR7UTWGRrzxKEP`, is ready. Final RML63 and ECO65 evidence
reviews pass; their publication checks are running.

Reliability commit `28e0ef9` rejects incomplete/invalid required renders before
review and retries transient smoke-test transport errors; exhausted/unexpected
failures trigger existing rollback handling. Parent verified 11 targeted tests;
full suite passed 211 tests. The next bounded source audit covers Topstar,
Borunte, Siasun, remaining Rokae variants and Neuromeka.

Final RealMan publication checks passed: RML63 `a0206cff7c74` and ECO65
`f7c2bb5e49ce` are live, including page/model/preview/front smoke verification.
All five RealMan standard arms are now published. Live DB reconciliation:
**205/2,134 listings with 3D**. Since the overnight baseline after A3 Ultra,
19 additions are live (14 complete robots/platforms and five cameras);
including A3 Ultra, 20 additions (15 complete robots/platforms and five cameras).

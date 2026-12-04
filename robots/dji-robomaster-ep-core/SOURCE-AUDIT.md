# RoboMaster EP Core — candidate source audit, 2026-12-04

Candidate build only; no independent review or publication approval.

## Identity and references

Live read-only DB query confirmed published `dji-robomaster-ep-core`, name
RoboMaster EP Core, education, UUID `9445ae9e-ab1d-4a1d-8030-b8801e64af12`.
Current specs: educational competition platform with arm/gripper; block
programming/Python 3.6/SDK; runtime 1.42 h; weight 3.3 kg.
These facts are not independent proof of exact mesh identity.

The live listing has `image_url=null`. Its previous multi-product photograph
was rejected. That rejected non-maker image is not used as an identity reference.
The subsequently recovered original maker manual supplies the exact product
configuration diagram; it does not change the live listing photo.

Maker reference: https://www.dji.com/support/product/robomaster-ep-core

Maker manual:
https://dl.djicdn.com/downloads/ROBOMASTER_EP_CORE/20200727/RoboMaster_EP_Core_User_Manual_v1.0_EN.pdf

Maker announcement:
https://www.dji.com/media-center/announcements/new-robomaster-ep-core-educational-robot-system-sparks-inspiration-in-the-classroom

Official manual p.57 gives 390 x 245 x 330 mm, about 3.3 kg.
Indexed official support FAQ agrees; the same support page's specification
table conflicts with 320 x 240 x 270 mm. The manual is the preferred reference.
Initial direct product/announcement retrieval redirected to Chinese-locale 404s,
and the first manual request timed out. Subsequent evidence recovery resolved
the manual-access gap. Original maker bytes are now retained at
`review/dji-robomaster-ep-core/sources/rm-official-ep.pdf`.
SHA256: `1fdf9ead610849e6abe16174ac1d0d2fa95218fe20a8b1b24fe701eee804dfdf`.
The chosen complete page-6 diagram (zero-based PDF page 5) is
`sources/rm-official-ep-page-6.png`, with numbered physical-component legend.
SHA256: `7591e3c025c52a9f98bd8743db3249cc370789ecf5dfe78051eb79e45bbcc623`.
`sources/rm-official-ep-provenance.json` records the original URL and hashes.
Both copied files were hash-verified. The full-page image was inspected and
shows EP Core arm, gripper, camera, controller, extension platforms and wheels.
Use this chosen full page, not an arbitrary embedded image. The existing Python
PDF image extractor lacks the AES cryptography dependency in this environment;
the supplied full-page PNG is accessible without that extraction path.
Maker evidence is retained for review, not relicensed as MIT robot geometry.

## Pinned source and rights

https://github.com/jeguzzi/robomaster_ros/tree/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3

Entry: `robomaster_description/urdf/robomaster_ep.urdf.xacro`.
Pinned `docs/robomaster_description.rst` explicitly calls this assembled
**EP Core**, arm/gripper/metal extension, controller on extension, camera on arm.
Do not equate this with the EP warrior configuration or claim interchangeability
of S1/EP Core electronics: the maker FAQ specifically distinguishes modules.

Root MIT, Copyright (c) 2021 Jérôme Guzzi, is copied byte-for-byte as `LICENSE`.
SHA-256: `0b77fd0c5e4ac213cc3f72f17ec42646ad2cb2fbbb18c8e29a4d0a89773da1b6`.
`robomaster_description/package.xml` says `TODO: License declaration`.
Meshes entered in `98defe48905c473f16f0a41e126b3561e7cd381c`,
2021-03-22, Jerome Guzzi, “Added meshes. Added S1”; mesh history also includes
`3e36a56`. Root licence began at `2f50445`.
README/docs did not establish original mesh authorship or external geometry
provenance. DAE metadata uses generic `Blender User`; sample chassis records
Blender 2.79.0, 2021-01-18, metre units, Z_UP. This is community geometry under
a root grant requiring asset-rights review, not DJI-approved CAD.
Automatic `MIT(allowed)` is only the build's SPDX policy classification.

## Closure, presentation and gaps

Default Xacro expansion: 43 links, 38 visual links, 64 distinct referenced
visual/collision meshes, 43 distinct visual meshes, all present.
All three referenced texture paths resolve. Default camera yaw 0, rear metal
extension enabled, optional ToF sensors absent. No new geometry or scale fix.

Unscaled normalized default-pose bounds:
409.263974 x 245.068141 x 340.153908 mm (length x width x height).
Independent PyCollada reproduced these bounds and confirmed source transforms.
Camera determines maximum height; a gripper finger determines the front extent.
DJI's measuring pose is undefined. Difference from 390 x 245 x 330 mm remains
unresolved; pose/configuration is a possibility, not an established explanation.
The recovered manual diagram supports configuration identity, not exact retail
dimensional equivalence. Qualified independent review remains required; never
rescale to force agreement.

Diagnosis evidence is retained in this model's review `sources/` directory:
`rm-independent-bboxes.json`, `rm-link-bboxes-mm.csv`, `rm-source-sha256.json`.
These diagnostic files are not maker measurements or publication approvals.

Source has 25 nonfixed joints: four wheels, eight arm/linkage joints, and
thirteen gripper joints. Five arm joints have source mimic relations, but
gripper joints are independent continuous axes without complete closure.
The arm's three independent revolute source joints also need reconciliation
with the maker's two-axis mechanism. Do not animate these independently.

Static candidate: `motion=r'(?!)'`, `explode=0`, `internals=False`; no verified
coupled-mechanism claim and no inference of zero physical DoF.
Physical groups: body, sensor, wheel, arm, gripper. Real rods remain part of the
arm group; nothing is presented as invented internal machinery.

Existing runtime quirk: multipart modes still advertise `explode`, although
all displacement vectors are zero. No importer/runtime edits were made.

Build: 38 bodies, 61,667 faces, 356,764 bytes, no render.
Automatic checks passed, but no DB height spec was available.
No visual review, rights approval, DB mutation or publication performed.

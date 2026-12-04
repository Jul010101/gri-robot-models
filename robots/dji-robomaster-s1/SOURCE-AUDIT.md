# RoboMaster S1 — candidate source audit, 2026-12-04

Candidate build only; no independent review or publication approval.

## Identity and references

Live read-only DB query confirmed published `dji-robomaster-s1`, name
RoboMaster S1, education, UUID `d732b3e5-404d-438e-ba88-c9d91e640ec6`.
Current specs: programmable educational robot; Scratch/Python; runtime 0.58 h.
These software/runtime facts do not validate geometry or joint mechanics.

Listing photo source: https://store.dji.com/product/robomaster-s1

Original image retrieved and inspected:
https://se-cdn.djiits.com/tpc/uploads/spu/cover/58d2ea1c-f1ef-420c-8ba1-d65fa3aa40f7@ultra.png

It shows the wheeled S1, blaster/gimbal, camera above the blaster, intelligent
controller and two antennas. This agrees with the named source configuration,
but is not an independent rendered-model comparison.

Maker specs: https://www.dji.com/robomaster-s1/specs

Maker manual:
https://dl.djicdn.com/downloads/robomaster-s1/20220429UM/RoboMaster_S1_User_Manual_v1.8_EN.pdf

Indexed maker specifications give 320 x 240 x 270 mm, controllable pitch
-20 to +35 degrees, yaw +/-250 degrees. Direct DJI page retrieval redirected
to the Chinese locale and did not return the expected specifications; these
figures were retrieved from indexed official content, not a locally archived PDF.

## Pinned source and rights

https://github.com/jeguzzi/robomaster_ros/tree/a8cdf42b5a7157fa3699eaa9dbb6ae021570c9c3

Entry: `robomaster_description/urdf/robomaster_s1.urdf.xacro`.
Pinned `docs/robomaster_description.rst` explicitly identifies this as assembled
S1 with gimbal/blaster and gimbal-mounted controller/camera.

Root MIT, Copyright (c) 2021 Jérôme Guzzi, is copied byte-for-byte as `LICENSE`.
SHA-256: `0b77fd0c5e4ac213cc3f72f17ec42646ad2cb2fbbb18c8e29a4d0a89773da1b6`.
`robomaster_description/package.xml` says `TODO: License declaration`.
No guessed DJI licence or maker approval is asserted.

Git history adds meshes at `98defe48905c473f16f0a41e126b3561e7cd381c`,
2021-03-22, Jerome Guzzi, “Added meshes. Added S1”; subsequent mesh changes
appear in `3e36a56` (2021-04-07). Root licence began at `2f50445`.
README/docs searches found no mesh-original-author attribution or external
model-source credit. Sample `chassis.dae` asset metadata: `Blender User`,
Blender 2.79.0, creation/modification 2021-01-18, metre units, Z_UP.
This supports honest community-repository attribution, not proof of original
mesh authorship. Root grant coverage of the assets requires independent review;
the build's automatic `MIT(allowed)` label does not resolve that question.

## Closure, presentation and gaps

Default Xacro expansion: 23 links, 21 visual links, 48 distinct referenced
visual/collision meshes, 41 distinct visual meshes, all present. The two
referenced texture paths resolve. No optional ToF sensors enabled; no added
geometry, scale correction, invented joints or reconstructed internals.

Unscaled normalized bounds (length x width x height):
333.770426 x 245.068141 x 342.222640 mm.
Independent PyCollada diagnosis reproduced these bounds and confirmed the source
transforms. The upright antennas determine the 342.222640 mm maximum. However,
the housing without antennas reaches 277.373 mm, still above DJI's 270 mm:
antennas do not explain the entire discrepancy. No rescaling or exact retail
dimensional approval is justified. Qualified independent identity review remains
required.

Diagnosis evidence is retained under `review/dji-robomaster-s1/sources/`:
`rm-independent-bboxes.json`, `rm-link-bboxes-mm.csv`, `rm-source-sha256.json`.
These are independent diagnostic measurements/source hashes, not maker dimensions.

Source has four continuous wheel joints and two revolute gimbal joints.
Pitch source range -0.5236 to 0.4363 rad is not reconciled to maker pitch;
no coordinate-convention correction was invented. Static candidate uses
`motion=r'(?!)'`, `explode=0`, `internals=False`; zero displayed moving joints
does not mean zero hardware DoF. Physical groups: body, sensor, wheel.

Known existing runtime quirks, not changed: multipart `modes` still contains
`explode` despite every displacement being zero; automatic import note calls
all filtered joints “closed linkages”, which is not a literal mechanical
description of the S1 wheels/gimbal. This audit gives the actual static rationale.

Build: 21 bodies, 49,519 faces, 289,820 bytes, no render.
Automatic checks passed, but no DB height spec was available.
No visual review, motion validation, rights approval or publication performed.

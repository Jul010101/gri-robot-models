# DENSO VSA Series — VS-060 source preparation

**Status: build blocked; no GLB or manifest produced.**

Representative: **VS060A3-AV6-NNN-NNN A (VS-060), 605 mm arm length**.
This does not represent every VSA reach, protection option or accessory.

## Source and rights

- Maker: DENSO WAVE INCORPORATED.
- Repository: [DENSORobot/denso_robot_ros2](https://github.com/DENSORobot/denso_robot_ros2/tree/2805694999b0375861e632426b5abc484d9a9936).
- Pin: `2805694999b0375861e632426b5abc484d9a9936`.
- Entry: `denso_robot_descriptions/urdf/denso_robot.urdf.xacro`, `model:=vs060`.
- The description package explicitly declares Apache-2.0. All seven DAE assets name DENSO WAVE as author.
- [LICENSE](LICENSE) preserves the complete maker root file byte-for-byte, including its MIT, Apache-2.0 and BSD texts.

## Build blocker

The original-environment `--no-render` build expands Xacro successfully, but
`gri_models/importers/urdf.py::_load_collada` rejects all seven maker meshes:
`ValueError: COLLADA unit must be finite and positive`.
Each source has `<unit/>` with no `meter` attribute; the importer defaults that
attribute to `nan`. The resulting build fails with `model has no visual geometry`.

No importer, source mesh, scale, transform or joint limit was changed.
Scratch-only diagnostics made the default metre unit explicit to measure the
source geometry; those copies were not used to build a distributable package.

## Preparation

The catalog groups the base, arm (J1–J3), wrist (J4–J5) and flange (J6), preserving
the source colours and all six revolute joints. It supplies official product,
photo and dimensional-drawing references.

Original evidence, hashes, read-only live listing snapshot and diagnostics:
[`review/denso-robotics-vsa-series/sources/`](../../review/denso-robotics-vsa-series/sources/).
No independent review or publication has been performed.

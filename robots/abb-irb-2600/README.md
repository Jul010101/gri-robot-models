# ABB IRB 2600 — IRB 2600-12/1.85 family representative

This package shows the standard **12 kg / 1.85 m** variant. The published GRI
listing describes the IRB 2600 family and combines maxima from different variants:
20 kg and 1.85 m are not the specifications of one robot.

## Source and licence

- Community source: [gonzalocasas/abb](https://github.com/gonzalocasas/abb/tree/157c1bd0e678017814e4929538450fd6be5535ad),
  commit `157c1bd0e678017814e4929538450fd6be5535ad`.
- Entry: `abb_irb2600_support/urdf/irb2600_12_185.xacro`.
- [ROS-Industrial PR229](https://github.com/ros-industrial/abb/pull/229) corrects
  the original flange mesh's tenfold scale error. This is an **unmerged community
  contribution, not maker approval**.
- `LICENSE` retains both complete original Apache-2.0 package licence files and
  the original support/resources package manifests, including author attribution.
- Conversion: GRI glTF export and mesh compression; no locally reconstructed
  geometry or locally corrected source meshes.

## Identity and dimensions

ABB's **3HAC035959-001, revision AG**, identifies this variant and its dimensions
on pp. 16–17, specifies the **63 mm** flange on p. 61, and lists motion limits on
p. 64 and velocities on p. 68. The 900 mm lower-arm joint offset and 1.582 m
zero-pose top height match the drawing. The nominal 1.85 m reach is a working
envelope, not the zero-pose bounding-box width.

The original listing photograph comes from ABB's generic articulated-robots
header and is not evidence of this model/variant. Use the exact maker drawings
for identity checks.

## Scope and status

Seven exterior bodies, six revolute joints. No controller, end tool or internal
mechanisms. Not Type C, IRB 2600ID or a claim of FoundryPlus2 configuration.
Motion uses standard floor-mounted limits; installation-dependent restrictions
and extended multi-turn options are excluded. Effort values are placeholders.

Built with `--no-render`; automatic checks passed. **No independent review or
publication performed.** Local primary references, hashes, all 14 source mesh
records, live DB snapshots and build result are retained in
`review/abb-irb-2600/sources/`.

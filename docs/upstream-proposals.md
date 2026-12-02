# Proposed upstream contributions (prepared, NOT submitted)

Nothing here has been sent. Every external submission (issue, pull request, contributor agreement)
needs the owner's go-ahead first. Only engineering data we are allowed to redistribute is proposed,
never AI-reconstructed geometry.

| # | Target | Proposal | Why it helps | Evidence | Effort |
|---|--------|----------|--------------|----------|--------|
| 1 | robot_descriptions (robot-descriptions/robot_descriptions.py) | Add loaders for official maker descriptions it does not list yet: Booster K1 (booster_assets, BSD-3), Deep Robotics Lite3 / X30 / DR02 (deep_robotics_model, BSD-3), LinkerHand L6/L20/L20 Lite/O6/O20 (linkerhand-urdf, Apache-2.0), Doosan M/H/A/E series (doosan-robot2, Apache-2.0), Techman TM5/TM12/TM14/TM16/TM20 (tmr_ros2, BSD-3), Dobot CR series (DOBOT_6Axis_ROS2_V4, MIT), Rokae xMate SR3/SR5 (rokae_ros2, Apache-2.0), FANUC CRX (fanuc_description, Apache-2.0), Unitree H2 / R1 / A2 / Go2-W / B2-W / Dex5 (unitree_ros / unitree_mujoco, BSD-3) | One `pip install` gives researchers 40+ more official robots; the project accepts new descriptions by pull request | All load and pass our checks (catalog.py entries, pinned commits); none of these module names exist in robot_descriptions 3.4.0 | 1 PR per maker, ~30 lines each |
| 2 | DoosanRobotics/doosan-robot2 | `dsr_description2/meshes/h2017_*/H2017_2_2.dae` starts with whitespace before `<?xml ...?>`, which is not well-formed XML; strict COLLADA readers (pycollada, trimesh) refuse the file | Fixes loading of the H2017 in common tools | We repair it at import (`importers/urdf.py`, note "repaired mesh") | 1-line fix, 2 files |
| 3 | DoosanRobotics/doosan-robot2 | `mujoco_models/<model>/<model>.xml` reference meshes as `<model>/assets/...` (relative to the parent folder), so opening the model file itself fails in MuJoCo (`Error opening file 'm1013/assets/MF1013_4_0.stl'`) | Lets users open each model directly | Reproduced with mujoco 4.0.1 | small: `meshdir` or paths |
| 4 | Upstream repos without a licence file (FAIR-INNOVATION/frcobot_ros2, JakaCobot/jaka_ros2, AuboRobot/aubo_description, engineai-robotics/engineai_robotics_description) | Ask the maker to add a licence (e.g. BSD-3 or Apache-2.0) to its public description repository | Without a licence nobody may legally redistribute or modify the models; this is the only blocker for these robots on GRI | `docs/sources.md` | an issue per repo (owner decision: it is also a licensing request) |
| 5 | google-deepmind/mujoco_menagerie | No submission proposed yet. Menagerie expects hand-tuned, simulation-quality MJCF with physical parameters checked; our conversions are visual packages. A future candidate would be an MJCF for a robot that only has a URDF today, built and checked by hand | Quality bar is high; wrong physics would harm the project | — | large |
| 6 | GRI toolkit itself (`robot-models`) | Publishing the importer/explode/validation toolkit as open source under Apache-2.0 | Lets makers build GRI packages themselves | Repository is self-contained (no secrets; DB access through env) | owner decision |
| 7 | ros-industrial/abb (`abb_irb2600_support`) | `meshes/irb2600_12_165/visual/link_6.stl` (used by both IRB 2600 files) is a disk 0.63 m wide and 0.34 m long, not the tool flange | Report as an issue with the mesh bounds; a correct flange mesh would let the IRB 2600 be shown | Load the STL: bounds x -0.34..0, y/z -0.315..0.315 m | not submitted |
| 8 | Dobot-Arm/DOBOT_6Axis_ROS2_V4 (`dobot_rviz`) | `meshes/cr6al/*.STL` are byte-identical copies of `meshes/cr10/*.STL`, while `urdf/cr6al_robot.urdf` places the links for another layout (joint 3 is 0.883 m along z), so the CR6AL links float apart | Report as an issue; the real CR6AL meshes would let the CR6AL be shown | `md5` of each cr6al mesh equals the cr10 mesh of the same name (commit 7807ef8) | not submitted |
| 9 | Comau/COMAU-ROS2-DRIVER (`nj-165-30_description`) | `urdf/nj-165-30/nj-165-30.urdf.xacro` line 309: the link_5 visual points to `package://nj_165_30/meshes/link_5.STL` (no such package), while the collision on line 322 names the real file `package://nj-165-30_description/meshes/nj-165-30/link_5.STL` | Report as an issue or a one-line pull request; GRI uses the real file and records the correction |
| 10 | Dobot-Arm/M1Pro-ROS | the URDF marks the three rotary joints as continuous, while Dobot publishes J1 ±85°, J2 ±130°, J4 ±360° | Report as an issue; GRI applies the published ranges |

## Lists that would link to this toolkit

Owner goal (30 Nov 2026): recognition and links for the open-source release. These are curated
"awesome" lists whose scope covers robot-description converters and model collections. Each entry
follows the list's own format; submit one pull request per list, from the owner's account.

| List | Section | Proposed line |
|---|---|---|
| [jslee02/awesome-robotics-libraries](https://github.com/jslee02/awesome-robotics-libraries) (3.1k stars): **not yet eligible** (its automated bar: repository 6 months old, 100 stars, 3 outside people who opened issues or PRs; suggestions go through its issue form, not PRs) | Robot Description & Models | `* 🟢 [GRI robot-models](https://github.com/global-robot-index/robot-models) - Converts URDF, Xacro and MJCF robot descriptions into web-ready glTF with part groups, joints, sources and licences; 130+ converted robot models.` |
| [gbionics/awesome-urdf](https://github.com/gbionics/awesome-urdf) (170 stars): **submitted 30 Nov 2026 as [PR #22](https://github.com/gbionics/awesome-urdf/pull/22)** | Tools | `- [GRI robot-models](https://github.com/global-robot-index/robot-models) - Converts URDF/Xacro (and MJCF) into glTF for the web, keeping links, joints and coupled joints, with licence and provenance per model. [Apache-2.0]` |

Not proposed: robot-descriptions/awesome-robot-descriptions lists robot description files, not
converters, and our GLB packages are derived files whose originals are already listed there.

Checklist before any submission: confirm the licence of the files touched, follow the target's
CONTRIBUTING guide and code style, run its tests, describe the change with the reproduction above,
and never include GRI-internal data.

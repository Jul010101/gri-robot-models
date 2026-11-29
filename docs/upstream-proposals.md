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

Checklist before any submission: confirm the licence of the files touched, follow the target's
CONTRIBUTING guide and code style, run its tests, describe the change with the reproduction above,
and never include GRI-internal data.

# Sources and coverage (29 Nov 2026)

## Source inventory

| Source | What it has | Licence situation | Used |
|---|---|---|---|
| MuJoCo Menagerie (google-deepmind) | ~60 curated MJCF models, high quality | per folder (Apache, BSD, MIT, CC-BY, some NC) | 22 packages |
| robot_descriptions.py (robot-descriptions) | catalogue of ~230 URDF/MJCF descriptions, clone helpers | per upstream repo | 9 packages + the inventory |
| awesome-robot-descriptions | human list of the above + extras | per repo | discovery only |
| Official maker repos (GitHub) | ROS / MuJoCo descriptions published by the maker | per repo, often missing | 52 packages (Unitree, Deep Robotics, Booster, LinkerBot, Doosan, Techman, Dobot, FANUC, Rokae) |
| unitree_ros / unitree_mujoco | all Unitree robots incl. G1 variants and hands | BSD-3-Clause | yes (pinned) |
| Drake models | a few arms/hands (iiwa, Allegro, Jaco) | BSD / per model | not yet (Menagerie covers them) |
| NVIDIA Isaac Sim assets | USD robots | NVIDIA licences, check each | not used |
| Gazebo Fuel / SDF | mostly mobile robots and worlds | per model | not used |

Discovery: `python -m gri_models.sources.inventory` writes `registry/inventory.json`:
272 candidates (229 robot_descriptions + 43 Menagerie folders), 68 matched to a GRI robot by
maker + model name. Licence status of candidates: 209 allowed, 57 review, 3 share-alike,
3 blocked. Every match is checked by a person before it enters `catalog.py`.

### Maker repositories checked (official GitHub)

| Maker | Repository | Licence | Decision |
|---|---|---|---|
| Unitree | unitreerobotics/unitree_ros, unitree_mujoco | BSD-3 | used: B2, B2-W, Go2-W, A2, H2, R1, Dex3-1, Dex5-1, G1 variants |
| Deep Robotics | DeepRoboticsLab/deep_robotics_model | BSD-3 | used: Lite3, X30, DR02 |
| Booster | BoosterRobotics/booster_assets | BSD-3 | used: K1 (T1 from Menagerie) |
| LinkerBot | linker-bot/linkerhand-urdf | Apache-2.0 | used: L6, L20, L20 Lite, O6, O20 (L30/O30: variant unclear) |
| Doosan | DoosanRobotics/doosan-robot2 | Apache-2.0 | used: 9 arms |
| Techman | TechmanRobotInc/tmr_ros2 | BSD-3 | used: TM5-700/900, TM12/14/16/20 |
| Dobot | Dobot-Arm/DOBOT_6Axis_ROS2_V4 | MIT | used: CR3/5/7/10/12/16/30H, CR5AF/10AF/20AF, Nova 2/5 |
| FANUC | FANUC-CORPORATION/fanuc_description | REUSE: Apache-2.0 for descriptions | used: CRX-10iA, -10iA/L, -20iA/L, -30iA |
| Rokae | RokaeRobot/rokae_ros2 | Apache-2.0 | used: xMate SR3, SR5 |
| DexRobot | DexRobot/dexrobot_urdf | Apache-2.0 | held: cannot tell DexHand021 S from Mass Production |
| Xiaomi | MiRoboticsLab/cyberdog_ros2 | Apache-2.0 | held: repo has no usable meshes |
| AgiBot | AgibotTech/agibot_x2_urdf | Mulan PSL v2 (root LICENSE covers the repo, incl. meshes) | used: X2 Ultra (v1.4.0 files, nameplate "X2 Ultra -N"); X2 EDU and the OmniHand/OmniPicker variants are in the same repo |
| Fourier | FFTAI/Wiki-GRx-Models | GPL-3.0 | held: copyleft, needs a decision |
| UBTECH | UBTECH-Robot Walker_TienKung_URDF | OpenAtom OpenHW 1.0 (permissive) | used: Walker TienKung Embodied Intelligence (42 joints with hands) |
| Yaskawa | Yaskawa-Global/motoman_ros2_support_packages | Apache/BSD | held: HC10 vs HC10DTP variant |
| Leju | LejuRobotics/kuavo-ros-opensource | MIT | held: Kuavo version ambiguous |
| Elite | Elite-Robots CS description | Apache-2.0 | GRI lists only Elite mobile manipulators |
| FAIR Innovation, JAKA, AUBO, EngineAI | official repos | **no licence file** | not hosted (no licence = no permission) |
| Kepler, Galbot, Hanwha, Inspire, ABB | — | only third-party copies | not hosted |

## Coverage (published GRI robots with a 3D package, incl. those waiting for review)

| Category | GRI robots | 3D packages | Coverage |
|---|---|---|---|
| Cobot | 125 | 50 | 40% |
| Humanoid | 51 | 9 | 18% |
| Quadruped | 25 | 9 | 36% |
| Dexterous hand | 53 | 10 | 19% |
| Mobile manipulator | 11 | 2 | 18% |
| Industrial arm | 197 | 0 | 0% |

Total: 80 robot packages (+3 G1 assemblies), 20 live before this work, 59 + 3 waiting for
review, 1 held (ABB YuMi: community copy without a licence).

## Gaps and next sources (in order of value)

1. Industrial arms: ABB, KUKA (KR series), Yaskawa, FANUC (LR Mate, M-20, R-2000 xacros are in
   the FANUC repo) — mostly in ROS-Industrial support packages (BSD/Apache); identity per
   variant needs care.
2. Humanoids without public descriptions (Tesla, Figure, 1X, Agility, AgiBot A2, Kepler): only a
   Level 1–2 reconstruction is possible, which needs the AI benchmark first.
3. Hands: Inspire RH56 (URDFs inside unitree_ros G1 folders, licence of Inspire meshes to check),
   BrainCo Revo2, Allegro / LEAP (research hands, not in GRI yet).
4. Ask makers directly for permission and for official files (`contributing.md`) where the repo
   has no licence (FAIR Innovation, JAKA, AUBO, EngineAI).

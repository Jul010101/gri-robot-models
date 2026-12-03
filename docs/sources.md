# Sources and coverage (29 Nov 2026)

## Source inventory

| Source | What it has | Licence situation | Used |
|---|---|---|---|
| MuJoCo Menagerie (google-deepmind) | ~60 curated MJCF models, high quality | per folder (Apache, BSD, MIT, CC-BY, some NC) | 22 packages |
| robot_descriptions.py (robot-descriptions) | catalogue of ~230 URDF/MJCF descriptions, clone helpers | per upstream repo | 12 packages + the inventory |
| awesome-robot-descriptions | human list of the above + extras | per repo | discovery only |
| Official maker repos (GitHub) | ROS / MuJoCo descriptions published by the maker | per repo, often missing | 81 packages from 16 repositories (table below) |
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
| Deep Robotics | DeepRoboticsLab/deep_robotics_model | BSD-3 | used: Lite3, X30, DR02, Lynx M20 |
| Booster | BoosterRobotics/booster_assets | BSD-3 | used: K1 (T1 from Menagerie) |
| LinkerBot | linker-bot/linkerhand-urdf | Apache-2.0 | used: L6, L20, L20 Lite, O6, O20, O30 (O30i files: 20 active joints as on the maker page); its L30 file is not used (20 active joints, the listed L30 Pro has 17 active + 4 passive) |
| LinkerBot | linker-bot/linker-sim-assets (tag v1.0.0) | Apache-2.0 | used: L30 Pro (l30 files: 21 joints, 4 coupled = 17 driven + 4 passive, as on the L30 Pro page); not used: AR5_08 arm (no matching listing name; GRI lists Linker Arm H75 and P7), L25 (no listing) |
| Doosan | DoosanRobotics/doosan-robot2 | Apache-2.0 | used: 9 cobots + P3020; A0509S/F, A0912S/F not in the repo |
| Techman | TechmanRobotInc/tmr_ros2 | BSD-3 | used: TM5-700/900, TM12/14/16/20 (TM25S not in the repo) |
| Dobot | Dobot-Arm/DOBOT_6Axis_ROS2_V4 | MIT | used: CR3/5/7/10/12/16/30H, CR5AF/10AF/20AF, Nova 2/5 (no CRA series files). Held: CR6AL (its meshes are copies of the CR10 meshes, so the links float apart) |
| Dobot desktop arms | Dobot-Arm/MG400_ROS, Dobot-Arm/M1Pro-ROS | MIT (package.xml holds the exporter template) | used: MG400 (parallel linkage kept by mimic joints; the round tool flange is not in the file, disclosed) and M1 Pro (Dobot's published joint ranges applied, the file leaves them unlimited) |
| FANUC | FANUC-CORPORATION/fanuc_description | REUSE: Apache-2.0 for descriptions | used: CRX-5iA, -10iA, -10iA/L, -20iA/L, -30iA, LR Mate 200iD, R-2000iC/165F, M-10iD/12, M-20iD/25 (CRX-25iA not in the repo) |
| Kinova | Kinovarobotics/ros2_kortex (via robot_descriptions), Kinovarobotics/ros2_link6 | BSD-3 (ros2_kortex); Apache-2.0 + an untitled BSD 3-clause text in link6_description (both ship) | used: Gen3 7-DoF (Menagerie) plus 11 Gen3 assemblies (6/7 DoF, with or without vision module, Robotiq 2F-85 / 2F-140 from robotiq/robotiq-ros, notices combined) for the configurator; Gen3 lite; Link 6 |
| Rokae | RokaeRobot/rokae_ros2 | Apache-2.0 | used: xMate SR3, SR5; CR12-12/1.4C, CR18-18/1.0C, CR20-20/1.8C (each file's link lengths give the reach in ROKAE's comparison table). Held: xMateCR35 (its header names the CR35-45/1.9C, its link lengths give the 2246 mm of the CR35-35/2.2C). Not used: xMateCR7 (links add up to about 1.2 m, CR7-7/0.98C reaches 988 mm), 5-axis CR20 versions, CR5, ZR6 (no files) |
| Flexiv | flexivrobotics/flexiv_description | Apache-2.0 | used: Rizon 10 (via robot_descriptions), Rizon 4 + F/T Sensor and Rizon 10 + F/T Sensor ("Rizon4s/10s" files: flange 43 mm longer, matching Flexiv's reach difference) |
| UFACTORY | xArm-Developer/xarm_ros2 | BSD-3 | used: xArm 6/7, Lite 6, UFACTORY 850 |
| KUKA | kuka-ros/kuka_robot_descriptions (maintained by KUKA staff) | Apache-2.0 | used: KR 8 R2100-2 arc HW, KR 16 R2010-2, KR 340 R3400-2, LBR iisy 3/8/11/15 (home pose from the ros2_control block). Family listings (KR AGILUS, KR CYBERTECH, KR QUANTEC, KR FORTEC) show one documented type each (KR 10 R1100-2, KR 35 R1840-3, KR 120 R2700-2, KR 340 R3400-2) with a visitor note that the family has other sizes; F/HO/CR/PA variants skipped |
| DENSO | DENSORobot/denso_robot_ros2 (maintainer fa-support@denso-wave.com) | Apache-2.0 (package.xml; root file lists MIT, Apache-2.0 and BSD) | used: HSR series listing shown as HSR065A1-N32 with a note on the 480/550/650 mm versions; COBOTTA (DENSO model files "cobotta"); VS060 has no listing |
| Stäubli (ROS-Industrial) | ros-industrial/staubli_experimental + ros-industrial/staubli (`staubli_resources`) | Apache-2.0 | used: TX2-60, TX2-90 (community descriptions, origin "community") |
| ABB (ROS-Industrial) | ros-industrial/abb | Apache-2.0 declared in every package.xml and the README badge (no licence file) | used: IRB 4600-60/2.05, IRB 6700-235/2.65 as one type of each family listing (visitor note); GoFa CRB 15000-5/0.95 (abb_crb15000_support ships its own Apache-2.0 LICENSE); community descriptions. IRB 2600 withdrawn (bad link_6 mesh) |
| Rainbow Robotics | RainbowRobotics/rbpodo_ros2 | Apache-2.0 | used: RB3-730, RB3-1200, RB5-850, RB6-1700, RB10-1300, RB16-900, RB20-1800, RB20-1900, RB30-1400 (U-Version files); RB6-920 has no file |
| DexRobot | DexRobot/dexrobot_urdf | Apache-2.0 | held: cannot tell DexHand021 S from Mass Production |
| Xiaomi | MiRoboticsLab/cyberdog_simulator | Apache-2.0 | used: CyberDog 2 (Xiaomi's locomotion code is "fully tested only on CyberDog 2"; cyberdog_ros2 has no meshes) |
| AgiBot | AgibotTech/agibot_x2_urdf | Mulan PSL v2 (root LICENSE covers the repo, incl. meshes) | used: X2 Ultra (v1.4.0 files, nameplate "X2 Ultra -N") + OmniHand and OmniPicker assemblies for the configurator; X2 EDU in the same repo (no GRI listing) |
| Fourier | FFTAI/Wiki-GRx-Models | GPL-3.0 | held: copyleft, needs a decision |
| UBTECH | UBTECH-Robot Walker_TienKung_URDF | OpenAtom OpenHW 1.0 (permissive) | used: Walker TienKung Embodied Intelligence (42 joints with hands); the older TK2101 listing has no matching file |
| Universal Robots | UniversalRobots/Universal_Robots_ROS2_Description | BSD-3, except UR8LONG/15/18/20/30 and G-series meshes ("Graphical Documentation" terms) | used: UR3e/5e/7e/10e/12e/16e; held: UR15/20/30 and G-series until UR answers the permission request |
| Galaxea | userguide-galaxea/robot_descriptions | **no licence** | not hosted |
| Yaskawa | Yaskawa-Global/motoman_ros2_support_packages | BSD-3-Clause declared in 40 package.xml files (no licence file) | used: HC10DTP (`hc10dtp_b00`) and 24 industrial arms whose file name matches the listing exactly (GP4 to GP250, GP25-12, GP180-120, AR2010, MotoMINI, MPX1950, HC30PL). Checking them showed the listings' reach was Yaskawa's vertical reach; 71 listings now carry the horizontal reach |
| Astribot | Astribot-Dev/astribot_descriptions | Apache-2.0 (release manifest: licence clearance approved) | used: S1 (MJCF, meshes via Git LFS) |
| RobotEra | roboterax/models | BSD-3-Clause | used: STAR1 with XHAND1 hands (55 joints, upright pose from the README). roboterax/xhand1-pro-u (MIT) describes the XHAND1 Pro-U (16 active + 4 coupled axes), not the 12-DoF XHAND1 listed by GRI: not used |
| Robotiq | robotiq/robotiq-ros | BSD-3-Clause (grippers/LICENSE) | used: Hand-E; duplicate GRI listing `robotiq-hand-e-gripper` carries 2F/vacuum data (data issue) |
| Hello Robot | hello-robot/stretch4_urdf | Clear BSD | used: Stretch 4 (SE4, SG4 gripper) |
| Kawasaki | Kawasaki-Robotics/khi_robot | code BSD, meshes under KHI CAD terms (page unreachable) | held: see permission-requests.md |
| Galbot | GalaxyGeneralRobotics/galbot_s1_description | Apache-2.0 | not used: model is Galbot S1, GRI lists Galbot G1 |
| AgiBot D1 | AgibotTech/agibot_D1_Edu-Ultra | BSD-3-Clause | not used: repository has no model files |
| AgiBot A3 / A3 Ultra | AgibotTech/A3-A3U-robot-model | Mulan PSL v2 (`LICENSE.txt`; GitHub shows NOASSERTION) | A3 uses P1.0 (`a3_p1d0`). A3 Ultra listing is published as of 3 Dec 2026: former listing-status hold was stale. Added Ultra P1.0 (`a3_ultra_p1d0/urdf/model.urdf`) for independent review; base file is identical to T3.0 per maker README. 31 body + 32 finger joints, not asserted to equal commercially advertised independent DoF; configuration disclosed. |
| AgiBot Genie G2 | AgibotTech/genie_sim_robot_model (THIRD_PARTY_NOTICES section 7: G2 body, crs / crsB arms and both grippers are AgiBot's own files) | Apache-2.0 | used: G2 with crs arms and OmniPicker grippers (package default; disclosed). 26 joints without end effectors as in AgiBot's brochure (5 waist/lift, 3 head, 14 arm, 4 wheel steering). The Wuji hand files are under another licence and not used |
| Shadow Robot (Lite series) | shadow-robot/sr_common | BSD-3-Clause (relicensed from GPL-2.0 in Sept 2022; see licensing.md) | used: Dexterous Hand Lite (`hand_g`, fingers th ff mf rf, 16 joints) and Extra Lite (th ff rf, 12 joints; Shadow's xacro: no middle finger). Held: Super Lite (one finger, which one is not documented) |
| PAL TIAGo Pro | pal-robotics/tiago_pro_robot | Apache-2.0 | later: depends on many PAL xacro packages |
| PAL TIAGo Pro Arm | pal-robotics/pal_sea_arm (+ pal_urdf_utils) | Apache-2.0 | used: standalone arm, spherical wrist, no end effector (joint limits equal PAL's arm page; tool changer not modelled, disclosed) |
| ESTUN | ESTUN-R-D/estun_description (package.xml author info@estun.com, ESTUN AUTOMATION; meshes in Git LFS) | Apache-2.0 | used: iER12-1510 and iER20-1760 (exact file names; both GRI listings are still in review, so the models wait). 14 more files (iER7-910-MI, iER20-1200-MI, iER30-2700, ER20-1780-A6 ...) have no GRI listing yet. The meshes carry no colours, so the arms show plain white |
| Comau | Comau/COMAU-ROS2-DRIVER (MIT root licence + BSD-2-Clause declared in every description package.xml, both notices ship), Comau/MyCo-ROS2 (MIT) | MIT / BSD-2-Clause | used: NJ4 110-2.2, NJ4 170-2.9, NJ 60-2.2, NJ 220-2.7, NJ 165-3.0 (one wrong visual mesh path corrected from the file's own collision path), NJ 130-2.6, Racer 3-0.63, Racer 5-0.80, Racer 7-1.4, MyCo 3-0.59 / 3.5-0.95 / 5-0.80 / 8-1.30 / 10-1.00 / 15-1.30. Every model's wrist-centre reach equals the listing's reach. Disclosed on the site: NJ files show the main links only (no cables, balancing or linkage parts), NJ4 170 and NJ 220 files are grey instead of Comau orange, and the MyCo files match Comau's product pages but not the straighter-link MyCo picture of November 2026 |
| OnRobot | OnRobot/onrobot-ros2 (maintainer devsupport@onrobot.com; meshes in Git LFS) | BSD-3-Clause | used: RG2, RG6, 2FG7, 2FG14, 3FG15, 3FG25 (the detailed "realmesh" files) |
| Leju | LejuRobotics/kuavo-ros-opensource | MIT (root LICENSE, Leju copyright) | used: KUAVO 5 Advanced Edition = `biped_s200055` (29 body joints as in Leju's manual, two-finger grippers; the 5.3/5.5/5.6 body revisions share joint limits, so the newest gripper file is used and the revision is disclosed as a limitation). Held: KUAVO 4Pro (listing: 5-DoF arms, 22 DoF; every 4pro file has 7-DoF arms) and KUAVO 5-W (files 62 and 63 differ only in the chassis; which one ships is not public) |
| Pollen Robotics | pollen-robotics/reachy_mini | Apache-2.0 code; README: "Hardware design files are licensed under Creative Commons BY-SA-NC" | held (licence): Reachy Mini built and reviewed, but the meshes are exports of the hardware CAD, so the non-commercial terms apply until Pollen confirms otherwise. Model notes (`robot_no_collision.urdf`, Onshape export; the head's Stewart platform is a closed linkage cut open in the file, so only the body yaw and the two antennas move in the viewer). The robot_descriptions `reachy_description` is the larger Reachy robot, not Reachy Mini |
| Pollen Robotics | pollen-robotics/reachy2_core (`reachy_description/urdf/reachy.urdf.xacro`) | Apache-2.0 | later: Reachy 2 (published listing). The xacro pulls packages from several other Pollen repositories (orbita2d/orbita3d control, zuuu_description, pollen_generic_description), so it needs a multi-repository source first |
| Elite | Elite-Robots CS description | Apache-2.0 | GRI lists only Elite mobile manipulators |
| FAIR Innovation, JAKA, AUBO, EngineAI | official repos | **no licence file** | not hosted (no licence = no permission); requests drafted in `permission-requests.md` |
| Kepler, Galbot, Hanwha, Inspire, ABB | — | only third-party copies | not hosted |

## Coverage (published GRI robots with a live 3D model, 1 Dec 2026 02:30)

| Category | Published GRI robots | With live 3D | Coverage |
|---|---|---|---|
| Cobot | 179 | 73 | 41% |
| Quadruped | 35 | 11 | 31% |
| Humanoid | 81 | 16 | 20% |
| Mobile manipulator | 25 | 4 | 16% |
| Dexterous hand | 93 | 14 | 15% |
| Industrial arm | 432 | 43 | 10% |
| Service | 80 | 0 | 0% |
| AMR | 145 | 0 | 0% |

161 of the 1,693 published GRI robots have a live, independently reviewed 3D model (183 live
packages including 22 configurator assemblies), built from 41 source repositories (158 packages from
the makers' own files). Eight official configurators are live: Unitree G1, AgiBot X2 Ultra, Deep
Robotics DR02, Unitree Go2, UFACTORY xArm 6, Unitree R1, Franka Research 3 and Kinova Gen3.
Waiting: Dobot CR16 (GRI listing still in review; published automatically when it goes live), LinkerBot
O30 (licence coverage unclear), 2 licence-blocked (ABB YuMi community copy, Reachy Mini CC BY-NC-SA
hardware files), ROKAE CR35 held (file header names another version). Per-package state:
`registry/STATUS.md` (`python -m gri_models.registry`) or `python -m gri_models.review.run status`.
The percentages fall as the index adds listings faster than makers publish model files; most remaining
gaps have no licence-clean maker files (see below and docs/permission-requests.md).

## Gaps and next sources (in order of value)

1. Industrial arms: ABB, Yaskawa, Kawasaki, more KUKA (family listings need a specific variant)
   — ROS-Industrial support packages (BSD/Apache); identity per variant needs care.
2. Humanoids without public descriptions (Tesla, Figure, 1X, Agility, AgiBot A2, Kepler): only a
   Level 1–2 reconstruction is possible, which needs the AI benchmark first (blocked on owner
   decisions, see `ai-reconstruction.md`).
3. Grippers and hands: Robotiq, OnRobot, DH-Robotics, Inspire RH56 (URDFs inside unitree_ros G1
   folders, licence of Inspire meshes to check), BrainCo Revo2.
4. Ask makers directly for permission and for official files (`permission-requests.md`) where
   the repo has no licence (FAIR Innovation, JAKA, AUBO, EngineAI, Galaxea) or restrictive terms
   (Universal Robots Graphical Documentation, Fourier GPL).

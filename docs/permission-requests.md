# Permission requests

These robots have public engineering models, but their licence does not clearly
allow Global Robot Index (GRI) to show them. None of these models is published.
The owner approved the requests on 2 Dec 2026 and they were sent the same day:

| Maker | Where | Sent as |
| --- | --- | --- |
| JAKA | https://github.com/JakaCobot/jaka_ros2/issues/6 | issue (EN + ZH) |
| AUBO | https://github.com/AuboRobot/aubo_description/issues/6 | issue (EN + ZH) |
| EngineAI | https://github.com/engineai-robotics/engineai_robotics_description/issues/1 | issue (EN + ZH) |
| Galaxea | https://github.com/userguide-galaxea/robot_descriptions/issues/7 | issue (EN + ZH) |
| FAIR INNOVATION | https://github.com/FAIR-INNOVATION/frcobot_ros2/issues/40 | comment on an open request by another user (EN + ZH) |
| Fourier | https://github.com/FFTAI/Wiki-GRx-Models/issues/6 | issue (EN + ZH) |
| Kawasaki | https://github.com/Kawasaki-Robotics/khi_robot/issues/100 | issue |
| LinkerBot (O30) | https://github.com/linker-bot/linkerhand-urdf/issues/37 | issue (EN + ZH) |
| ROKAE (CR35 identity) | https://github.com/RokaeRobot/rokae_ros2/issues/1 | issue (EN + ZH) |
| Pollen Robotics | https://github.com/pollen-robotics/reachy_mini/issues/1435 | comment on an open request by another user |
| Universal Robots | legal@universal-robots.com | e-mail from julien@globalrobotindex.com |

`registry/permissions.json` lists them; the daily monitor (`gri_models.monitor`)
checks the GitHub threads and files a `permission:<repo>#<n>` job when someone
answers or closes one. E-mail answers arrive in the GRI mailbox. A model is
published only after the answer settles the licence and the package passes the
normal review.

| Maker | GRI listings waiting | Source | Licence situation | What we ask |
| --- | --- | --- | --- | --- |
| Universal Robots | UR15, UR20, UR30, UR10g-1750, UR17g-1300, UR18g-950 (6, all published) | UniversalRobots/Universal_Robots_ROS2_Description | Meshes of these models are "Graphical Documentation" under UR's Terms and Conditions (v1.01). The rest of the repository is BSD-3 (that is why UR3e/5e/7e/10e/12e/16e are live). | Written confirmation that interactive 3D views on GRI listing pages are a permitted "visualization / digital representation" (section 1.1 and 1.3) |
| FAIR INNOVATION (FAIRINO) | FR3, FR5, FR10, FR16, FR20, FR30 | FAIR-INNOVATION/frcobot_ros2 | No licence file | Add an open licence, or written permission |
| JAKA | ZU 3, ZU 5, ZU 7, ZU 12, ZU 18, MiniCobo (6) | JakaCobot/jaka_ros2 | No licence file | Same |
| AUBO | i5, i10, i16, i20 (4) | AuboRobot/aubo_description | No licence file | Same |
| EngineAI | PM01, SE01, SA01 (3) | engineai-robotics/engineai_robotics_description | No licence file | Same |
| Fourier | GR-1, GR-2, GR-3 (3) | FFTAI/Wiki-GRx-Models | GPL-3.0 | Permission to show converted models without GPL source obligations, or owner decision to comply (see below) |
| UBTECH | (none: resolved) | UBTECH-Robot Walker_TienKung_URDF | OpenAtom Open Hardware Licence v1.0, read: permissive | Nothing (see below) |
| Kawasaki | RS007N, RS013N, RS020N, CL105N... | Kawasaki-Robotics/khi_robot | Code BSD; mesh data under the "KHI CAD license" / CAD Data Disclaimer, whose page could not be loaded (SSL error, no archived copy) | The terms of the KHI CAD data, or written permission to show the converted meshes |
| Galaxea | R1 | userguide-galaxea/robot_descriptions | No licence file | Add an open licence, or written permission |
| LinkerBot | Linker Hand O30 | linker-bot/linkerhand-urdf | Root LICENSE Apache-2.0, but the O30 folder's package.xml (an unedited SolidWorks exporter template) says `BSD`; two independent evidence reviews stayed uncertain | Confirmation that Apache-2.0 covers the O30 files (or a corrected package.xml upstream) |
| Pollen Robotics | Reachy Mini | pollen-robotics/reachy_mini | Code Apache-2.0; README: "Hardware design files are licensed under Creative Commons BY-SA-NC" (the URDF meshes come from the hardware CAD) | Confirmation that the URDF meshes may be shown on GRI (a commercial site) under Apache-2.0, or written permission |
| AUBO (note) | | AuboRobot/aubo_description | package.xml says only "BSD" (no version, no licence text) | Which BSD licence applies, ideally a LICENSE file |

## Universal Robots: reading of the Terms (v1.01, 2023-09-12)

Allowed: section 1.1 permits use "for the purposes of creating simulations,
visualizations, digital representations"; section 1.3 permits "a product or
solution that simulates, visualizes, or digitally represents a Universal Robots
product".

Uncertain for GRI:

- 1.1: the use must not "constitute comparative advertising". GRI has
  comparison pages. We are not a competitor advertising against UR, but the
  wording is broad.
- 1.4: the files may be made "available to the public via download" only as
  part of a "downloadable software package that includes a copy of the T&Cs".
  A browser viewer downloads the GLB file.
- 1.4.3: requires the notice "© 2023 Universal Robots A/S. Use hereof is
  subject to Universal Robots A/S' Terms and Conditions for Use of Graphical
  Documentation." (easy to show next to the viewer).
- 2.2: UR owns derivative works (our converted GLB). Acceptable, but it means
  we never relicense those files.

Because the terms invite questions (section 1.7, legal@universal-robots.com),
the clean path is to ask.

Draft (English, to legal@universal-robots.com):

> Subject: Permission request: 3D views of UR15, UR20, UR30 and UR G-series on Global Robot Index
>
> Hello,
>
> Global Robot Index (https://globalrobotindex.com) is an independent
> directory of robots. For UR3e, UR5e, UR7e, UR10e, UR12e and UR16e we show an
> interactive 3D view built from the BSD-3 meshes in
> Universal_Robots_ROS2_Description, for example
> https://globalrobotindex.com/en/robots/universal-robots-ur5e
>
> We would like to do the same for UR15, UR20, UR30, UR10g-1750, UR17g-1300 and
> UR18g-950, whose meshes are Graphical Documentation under your Terms and
> Conditions. We would convert the meshes to a simplified GLB file shown in a
> web viewer on each robot's page, display your copyright notice next to the
> viewer, and link to the Terms. The files would not be offered as a separate
> download package.
>
> Could you confirm that this is a permitted visualization under sections 1.1
> and 1.3, or tell us what you would need from us? We will not publish these
> models before we hear from you.
>
> Thank you,
> Global Robot Index

## Repositories without a licence (FAIR, JAKA, AUBO, EngineAI)

Without a licence nobody may redistribute or modify the files, even though they
are public. Preferred channel: a GitHub issue on the repository (public, and
it helps every user of the repository), plus the maker's contact address when
we have a verified one.

Draft issue (English; a Chinese version follows):

> Title: Please add a licence to the robot description files
>
> Hello, thank you for publishing the URDF and meshes of your robots. The
> repository has no licence file, so others cannot legally reuse or
> redistribute the models (for example in simulators, research code or robot
> directories). Would you consider adding an open licence such as BSD-3-Clause
> or Apache-2.0, as Universal Robots, Doosan Robotics, Techman Robot and Dobot
> do for their description packages?
>
> We run Global Robot Index (https://globalrobotindex.com), an independent
> robot directory, and would like to show an interactive 3D view of your
> robots built from these files, with attribution. We will not do so without a
> licence or your written permission.

> 标题：请为机器人描述文件添加开源许可证
>
> 您好，感谢贵司公开机器人的 URDF 和网格文件。目前仓库没有许可证文件，因此他人无法合法地复用或再分发这些模型（例如用于仿真、科研或机器人目录）。能否考虑添加 BSD-3-Clause 或 Apache-2.0 等开源许可证？优傲（Universal Robots）、斗山机器人、达明机器人和越疆的描述文件均采用此类许可证。
>
> 我们运营独立的机器人目录 Global Robot Index（https://globalrobotindex.com），希望基于这些文件、在注明出处的前提下展示贵司机器人的交互式 3D 视图。在获得许可证或贵司书面许可之前，我们不会发布。

## Fourier (GPL-3.0)

GPL-3.0 allows commercial use and modification, but anyone who conveys the
converted model (our GLB) must offer it under GPL-3.0 with its corresponding
source: the original files plus the conversion scripts. Our options:

1. Ask Fourier for permission to show the converted models with attribution
   and a link to their repository, without the GPL source obligation; or
2. Comply: publish the converted GLB under GPL-3.0, link the exact source
   commit and publish the conversion toolkit (or at least the recipe) under a
   GPL-compatible licence. Separation from the website code is likely fine
   (the viewer does not link against the model), but the toolkit release is an
   owner decision.

Until one of these is chosen the models stay `licensing_blocked`.

## UBTECH (OpenAtom Open Hardware Licence v1.0)

Read in full on 29 Nov 2026: permissive (see `licensing.md`). It allows
modification and redistribution with a copy of the licence (or a lasting URL),
the original notices and a modification notice; no source-disclosure clause.
No permission request is needed. The 42-joint "with hands" model is built for
the Walker TienKung Embodied Intelligence listing (TK2301) and goes through the
normal review; it is published when that listing is public. The TK2101 listing
(4-DoF arms, no hands) has no matching model in the repository.

# AI segmentation and reconstruction (investigation + benchmark plan)

**Status: not run.** Every published package is an engineering description (Level 3).
The benchmark needs a GPU (24–80 GB) or a paid API, which needs Julien's approval first.

## When AI is allowed at all

Only for robots with **no** engineering model (no URDF/MJCF/CAD), to produce a Level 1
(reconstructed exterior) or Level 2 (segmented exterior) asset. AI output never becomes
Level 3–4, never shows internals, never drives joints, and is always labelled
"illustrative" with `provenance.ai = {used: true, tool, version, inputs}`.

## Candidates

| Tool | What it does | Licence (to re-check before use) | Runs on |
|---|---|---|---|
| Hunyuan3D-2.x + Hunyuan3D-Part (P3-SAM, X-Part) | image -> mesh; mesh -> parts (P3-SAM segmentation, X-Part part generation) | Tencent Hunyuan community licence (territory and user-count limits; excludes EU/UK/KR in some versions) | local GPU ≥ 24 GB |
| PartCrafter | image -> mesh already split into parts | MIT-style research code; weights terms to check | local GPU |
| NVIDIA PartField | feature field -> hierarchical part segmentation of an existing mesh | NVIDIA source code licence (non-commercial for some releases) | local GPU |
| SAMPart3D / SAMesh | zero-shot mesh part segmentation | research licences | local GPU |
| Tripo API | image -> textured mesh, part segmentation endpoint | commercial API, per-call cost | cloud (paid) |

Licences of the model weights matter more than of the code; several are non-commercial or
territory-limited, which would block them for GRI (a commercial site).

## Benchmark design (ready to run once approved)

- **Ground truth set**: 12 robots that already have Level 3 packages (G1, H1, Go2, Spot,
  UR5e, Franka FR3, xArm 7, Shadow Hand, Ability Hand, Booster T1, Stretch 3, TIAGo). Render 4
  product-style photos from the GLB (CPU renderer) as the AI input.
- **Reconstruction metrics**: Chamfer distance and F-score @1 cm/2 cm after scale + ICP
  alignment against the engineering mesh; silhouette IoU from 8 views; height error vs spec.
- **Segmentation metrics**: part-level mIoU against the package's component groups (head,
  torso, arm, leg, hand…) after label matching; boundary precision; number of spurious parts.
- **Cost/time**: seconds per robot, GPU memory, API cost per robot.
- **Pass bar for Level 2**: F-score @2 cm ≥ 0.7, part mIoU ≥ 0.6, no part crossing a real joint
  boundary, human review of every asset.
- Output: `registry/ai-benchmark.json` + a contact sheet; decision per tool (use / do not use).

## Decisions needed from Julien

1. GPU: rent (e.g. one A100/H100 for ~1 day) or skip local models.
2. Tripo API: approve a small budget (~50 test calls) or skip.

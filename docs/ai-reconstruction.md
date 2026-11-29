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

## Apple Silicon check (29 Nov 2026, zero-spend policy: no GPU rental, no paid API)

Workstation: M5 Max, 18-core CPU, 40-core GPU, 128 GB unified memory, macOS 27.2.1.

| Tool | Runs on this Mac? | Blocker |
|---|---|---|
| TRELLIS.2 + PR #175 (MPS/Metal) | yes (PR author: M4 Max 36 GB, 1005 s per image at 512 px, 17.8 GB peak RAM, 3.1 M triangles; code MIT) | needs DINOv3 (Meta, gated on Hugging Face: account + accepting its terms); RMBG-2.0 (gated, weights non-commercial) is skipped when we feed our own RGBA cut-outs; Metal extensions are pinned forks; PR not merged |
| stable-fast-3d-mlx (MLX port of Stability SF3D) | yes (~12 s per image reported) | weights gated on Hugging Face (Stability AI Community Licence: free under USD 1 M annual revenue, "Powered by Stability AI" attribution) |
| Hunyuan3D-2.1 (MLX port / MPS port) | yes (~25-30 GB) | Tencent Hunyuan Community Licence excludes the EU, UK and South Korea and needs a separate licence above 1 M monthly users |
| Hunyuan3D-Part (P3-SAM, X-Part) | no (CUDA 12 kernels) | unsupported on Apple Silicon |
| PartCrafter | no (CUDA, ≥ 8 GB NVIDIA) | unsupported on Apple Silicon |
| NVIDIA PartField | no (CUDA) | NVIDIA non-commercial licence: blocked for GRI anyway |
| Tripo API | cloud | paid: not authorised |

Result: nothing has been generated. Every locally runnable candidate needs either a Hugging
Face account that accepts the model's licence terms (TRELLIS.2 via DINOv3, SF3D) or a licence
with a territory restriction (Hunyuan). Accepting licence terms for the company is an owner
decision, so the benchmark below is ready but not run. All 94 current packages are converted
engineering descriptions, so no listing is waiting on AI geometry today.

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

GPU rental and the Tripo API are not authorised (zero-spend policy, 29 Nov 2026). Open:

1. Accept the Hugging Face terms of DINOv3 (for TRELLIS.2) and/or Stable Fast 3D with a GRI
   account, so the local benchmark can run (free, but a licence acceptance for the company).
2. Hunyuan3D: only if GRI's operating territory is outside the EU, UK and South Korea.

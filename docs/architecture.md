# Architecture

## 1. Importers -> one intermediate representation

```
MJCF  (mujoco)      ┐
URDF  (yourdfpy)    ├─> RobotIR { bodies[key,name,parent,origin,pieces], joints[...], up, notes }
Xacro (xacro->URDF) ┤
Meshes (trimesh)    ┘   pieces = triangle meshes with RGBA, in the body frame
```

| Format | Status | Notes |
|---|---|---|
| MJCF | done (`importers/mjcf.py`) | visual geoms only (group ≤ 2), keyframe or `cfg` rest pose, joints from `xanchor/xaxis`, revolute without range = continuous |
| URDF | done (`importers/urdf.py`) | `package://`, relative and `mesh_dir` paths; STL/OBJ/DAE (broken DAE headers repaired); URDF material or mesh colours; `cfg` rest pose |
| Xacro | done (`importers/xacro.py`) | `$(find pkg)` mapped to folders found by `package.xml` scan; args from catalog |
| STL / OBJ / glTF / GLB / DAE | done (`importers/mesh.py`) | one body per scene node; Level 1–2 assets only (no joints) |
| SDF | planned | most SDF robots also ship URDF; convert with `gz sdf -p` when needed |
| USD (Isaac Sim) | planned | `usd-core` (Apache-2.0); Isaac assets are under NVIDIA licences, check each |
| STEP | planned (Level 4) | Open CASCADE / FreeCAD tessellation, assembly tree -> bodies; only from makers |
| FBX | planned | Blender CLI conversion to glTF; rare for robots |

## 2. Conversion pipeline (14 steps)

| # | Step | Where | Automatic? |
|---|---|---|---|
| 1 | Discover candidates | `sources/inventory.py` | yes |
| 2 | Match to a GRI robot (maker + model + variant) | `inventory.py` + person | proposal automatic, decision by a person |
| 3 | Check licence of code **and meshes** | `policy.py`, `resolve.spdx_of` | yes (blocked/review stops the build) |
| 4 | Fetch and pin (commit sha) | `sources/resolve.py` | yes |
| 5 | Import to RobotIR | `importers/*` | yes |
| 6 | Rest pose (keyframe / documented home / standing) | catalog `cfg` | person sets once |
| 7 | Normalise: y-up, metres, ground at y=0, centred | `processing/normalize.py` | yes |
| 8 | Component groups (head, arm, leg, hand, …) | `processing/segmentation.py` | yes + per-model overrides |
| 9 | Explode vectors | `processing/explode.py` | yes + per-model overrides |
| 10 | Export GLB, one node per link, compress | `processing/export.py` | yes |
| 11 | Manifest (joints, provenance, licence, fidelity, modes, options) | `build.py` | yes |
| 12 | Validate (blocking + warnings) | `processing/validate.py` | yes |
| 13 | Preview render | `processing/render.py` | yes (CPU only) |
| 14 | Evidence packet, independent AI review, gates A–H, publication service | `review/*`, `/api/models/publish` | yes; the owner only sees exceptions (see `review-and-publication.md`) |

## 3. Exploded-view engine (website `Robot3D.tsx` + `kinematics.ts`)

- Every link is its own node; the world matrix each frame is
  `T(ex · k) · J(joint pose) · parent · rest`. `k = 0` and joint amount `0` give the exact
  rest matrices, so "Reset" and "Assemble" return to the original model bit-for-bit.
- Explode vectors: cumulative link offsets along the kinematic chain, clamped 5–25 cm, blended
  with a radial push normalised to the robot size. Per-model overrides in the catalog.
- Joint motion only uses documented joints (axis, origin, limits from the source file); the
  demo sweeps each joint inside its limits.
- Modes are switched on only when the package supports them (`policy.modes`): orbit always;
  explode and parts when there are real component boundaries; joints when joints are
  documented; internals only for Level 4 CAD that contains them.
- Controls: explode slider, assemble, move joints, 360° rotation, reset, fullscreen, hover
  and click component isolation with linked specs, height ruler, source + licence link.
- Crawlable twin: `ModelFacts.tsx` renders the component table, joint count, verification
  status, origin, source and licence as HTML (and `3DModel` JSON-LD) for search and AI
  engines. The text says when the model is automatically checked rather than reviewed.

## 4. Fidelity levels

| Level | Key | Source | Viewer modes |
|---|---|---|---|
| 1 | reconstructed-exterior | photos -> AI mesh | orbit only, labelled "illustrative" |
| 2 | segmented-exterior | mesh split into parts (AI or by hand) | orbit, parts; explode only as "illustrative separation" |
| 3 | engineering-description | URDF / MJCF / Xacro | orbit, explode, parts, joints |
| 4 | verified-cad | maker CAD / STEP, reviewed | all, incl. internals if present |

All 94 current packages (29 Nov 2026) are Level 3. Levels 1–2 are not produced yet (see `ai-reconstruction.md`).

## 5. Performance

- Face budget per package (default ~220k before compression), gltfpack meshopt compression
  with quantisation; median package ~0.6 MB, limit 2.5 MB (validation).
- Before simplification, duplicate vertices are welded only when position AND colour match
  (`export.weld`): trimesh's own merge ignores colours, which smeared imprinted lettering and
  colour bands (FANUC, Techman, Flexiv) into large black or striped triangles.
- Colour convention: vertex colours in GRI packages are display (sRGB) values, as authored in
  MJCF/URDF materials and most meshes; the website viewer (`modelMaterial.ts`) converts them to
  linear once before lighting, so the page matches MuJoCo/RViz and the review renders. Sources
  proven to store linear values (KUKA's Blender-exported DAE: exact linear conversions of round
  sRGB codes) are converted at build time (`opts.colours_linear`, noted in `import_notes`).
  Files whose colours misrepresent the product (one uniform simulation grey, or arbitrary link
  colours) get one neutral finish (`opts.colour`) and a visible limitation.
- The website loads three.js and the GLB only when the 3D tab or configurator is on screen
  (dynamic import + IntersectionObserver); phones never load the hero model.
- Packages are served from `/models/<file>` on the site domain, cached at the edge for a year
  (versioned URL `?v=`).
- Static fallback: preview PNG + crawlable component table; the robot photo stays the default
  tab when there is no model.
- LOD: not needed at current sizes; when a Level 4 CAD model is added, export a second
  `model.lod1.glb` with the same node names so explode and parts keep working.

## 6. Review and validation dashboard

`/api/admin` (owner session from the one-time link printed by `python -m gri_models.admin_link`)
shows counts per pipeline stage, the exceptions that need an owner decision, gates A–H per
model with notes and reviewer, the full state history, published versions (withdraw /
rollback), worker heartbeats, manufacturer outreach and feedback. Every action is a POST with
CSRF and same-origin checks and is written to `audit_log`. The old GET review links
(`/api/models/review`) return 410.

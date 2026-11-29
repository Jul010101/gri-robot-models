# GRI robot package, version 1 (`gri-robot-package/1`)

One folder per robot variant: `robots/<gri-slug>/`

| File | Required | Content |
|---|---|---|
| `model.glb` | yes | glTF 2.0 binary, meshopt-compressed (`EXT_meshopt_compression`), one node per component |
| `manifest.json` | yes | everything below |
| `LICENSE` | when the source has one | the source repository's licence, copied verbatim |
| `preview.png` | recommended | static 3-panel render (front, 3/4, exploded); also the no-WebGL fallback |

## Geometry conventions

- Units: metres. Up axis: +Y. Ground: the lowest vertex sits on y = 0. Centred on x/z.
- Front faces +Z (`opts.yaw_deg` fixes models whose source frame differs).
- Pose: the source's documented rest pose (MJCF keyframe 0 or URDF zero configuration, or a `cfg` pose listed in `catalog.py`, e.g. a standing pose for a quadruped).
- Component boundaries: one glTF node per source link/body that has visual geometry. Nodes are never merged by compression (`gltfpack -kn`), so the node list in the GLB equals `bodies[].node` in the manifest (checked).
- Colours: per-vertex sRGB colours from the source materials. Textures are dropped (size, and most description files have none).
- Budget: about 220k triangles and 2.5 MB per model (checked).

## manifest.json

```jsonc
{
  "schema": "gri-robot-package/1",
  "slug": "unitree-g1",                 // GRI robot slug (entity id)
  "category": "humanoid",               // GRI category, selects the part scheme
  "variant": "G1 29-DoF with 3-finger hands",
  "model": { "file": "model.glb", "format": "glb", "compression": "EXT_meshopt_compression",
             "units": "m", "up": "+y", "ground": "y=0", "nodes": 34, "faces": 219874, "bytes": 1155072 },
  "height_m": 1.323, "size_m": [w, d, h],
  "fidelity": { "level": 3, "key": "engineering-description", "label": "Engineering description" },
  "modes": ["orbit", "explode", "parts", "joints"],        // only what the geometry supports
  "bodies": [ { "node": "b1", "name": "pelvis", "part": "torso", "parent": null,
                "ex": [x, y, z],     // explode direction (model frame, metres at full explode)
                "c": [x, y, z],      // centroid at rest
                "faces": 4210 } ],
  "parts": [ { "part": "leg", "nodes": ["b2", "b3"], "anchor": [x, y, z], "fields": ["walking_speed_ms"] } ],
  "joints": [ { "name": "left_knee_joint", "type": "revolute|continuous|prismatic",
                "origin": [x, y, z], "axis": [x, y, z],   // model frame at rest
                "limit": [lo, hi] | null,                // rad or m, from the source
                "depth": 3,                               // depth of the child link, root = 0
                "child": "b5", "moves": ["b5", "b6"] } ],  // every node the joint carries
  "source": "MuJoCo Menagerie / unitree_g1",
  "source_url": "https://github.com/...",
  "license": "BSD-3-Clause: <first line of the LICENSE>",
  "provenance": { "repository": "...", "commit": "79a68d4...", "file": "unitree_g1/g1_with_hands.xml",
                  "format": "mjcf|urdf|xacro|glb|obj|stl|step", "author": "...", "origin": "maker|lab|community|gri",
                  "converted": { "tool": "gri-models 0.1.0", "at": "2026-11-29T09:00:00Z" },
                  "ai": { "used": false },            // or { used, tool, version, steps[] } for levels 1-2
                  "import_notes": [] },
  "license_info": { "spdx": "BSD-3-Clause", "status": "allowed|share-alike|review|blocked",
                    "file": "LICENSE", "attribution": "..." },
  "explode_note": "Visual separation of the documented links; not a disassembly procedure.",
  "verification": { "status": "auto-checked|failed", "checks": [ { "id", "ok", "level": "block|warn", "detail" } ],
                    "reviewed_by": null, "reviewed_at": null }
}
```

## Fidelity levels

| Level | Key | Typical source | Modes allowed |
|---|---|---|---|
| 1 | `reconstructed-exterior` | photo-to-3D or a single scanned/marketing mesh | orbit |
| 2 | `segmented-exterior` | level 1 split into exterior parts (AI or manual) | orbit, explode, parts |
| 3 | `engineering-description` | URDF / Xacro / MJCF / SDF published by the maker or a lab | + joints |
| 4 | `verified-cad` | maker CAD (STEP) with an approved component list | + internals (only if the CAD contains them) |

Rules: levels 1-2 never show internals and never claim joint motion. An exploded view of a level 3 model separates the *documented links*; it is not a disassembly sequence. The viewer and the crawlable page text always state the level and the source.

## Explode vectors

Default: each link moves along its kinematic chain (sum of clamped parent-to-child offsets, 5-25 cm per link), blended in the viewer with a radial push for bodies (humanoids, quadrupeds, hands) and scaled to the robot size. Per-model overrides in `catalog.py` (`opts.explode` scale, `opts.parts` regex -> part). The viewer composes `pose = T(ex * k) * J(joints) * rest`, so `k = 0` and joints at 0 restore the exact rest matrix.

## Verification

Blocking: `component-boundaries`, `parts`, `explode-finite`, `size`, `licence`, `meshes-complete`, `plausible-scale`. Warnings: `joint-pivots-inside`, `height-vs-spec` (humanoid, quadruped, mobile manipulator: model height within 0.75-1.3x the GRI `height_cm` spec). `auto-checked` packages are uploaded as `review`; a person publishes them from the review page.

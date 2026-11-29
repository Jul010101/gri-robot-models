# Dependency register

Everything the pipeline and the viewer depend on, with licence and why. Review before adding.

## Pipeline (Python 3.12, `requirements.txt`)

| Package | Version | Licence | Used for |
|---|---|---|---|
| mujoco | 4.0.1 | Apache-2.0 | Load MJCF, compile kinematics, keyframes, visual geoms |
| trimesh | 5.2.2 | MIT | Read STL/OBJ/DAE/GLB meshes, transforms, GLB export |
| yourdfpy | 0.0.60 | MIT | Parse URDF, forward kinematics for rest poses |
| xacro | 2.1.1 | BSD-3-Clause | Expand `.urdf.xacro` (ROS `$(find)` mapped to cloned folders) |
| PyYAML | 6.0.4 | MIT | Needed by xacro |
| robot_descriptions | 3.4.0 | Apache-2.0 | Catalogue + cloning of ~230 public descriptions |
| fast_simplification | 0.2.0 | MIT | Decimation for previews |
| numpy | 2.5.5 | BSD-3-Clause | Geometry maths |
| lxml | 6.2.0 | BSD-3-Clause | XML |
| pycollada | 0.9.3 | BSD-3-Clause | COLLADA (`.dae`) meshes |
| matplotlib | 3.11.2 | PSF-like (matplotlib) | CPU preview renders (no GPU, no system image tools) |
| pytest | 9.2.0 | MIT | Tests |

## Tools

| Tool | Version | Licence | Used for |
|---|---|---|---|
| gltfpack (meshoptimizer, npm) | 1.3.0 | MIT | Mesh compression (`-cc`), keeps node names (`-kn`), simplification to a face budget |
| git | system | GPL-2.0 (tool only) | Pinned clones of source repositories |

## Website (viewer)

| Package | Licence | Used for |
|---|---|---|
| three (+ `MeshoptDecoder`, `GLTFLoader`) | MIT | Rendering, decoding compressed GLB |
| Next.js, next-intl | MIT | Pages, crawlable component lists, EN/ZH |
| Supabase (storage + Postgres) | Apache-2.0 (client) | Package storage, `robot_models`, `model_assets`, configurator tables |

## Not used (and why)

- `sips`, Preview, Quick Look, Core Image: macOS image paths that use the hardware scaler; the
  Mac had kernel panics in `AppleM2ScalerCSCDriver` (Nov 2026). Previews are drawn on the CPU.
- Blender / FreeCAD / Open CASCADE: needed later for STEP/FBX/USD (see `architecture.md`);
  not installed until a real CAD source exists.
- AI part segmentation / reconstruction models: see `ai-reconstruction.md`; none is used in
  any published package (`provenance.ai.used = false` everywhere).

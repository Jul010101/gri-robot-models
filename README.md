# GRI robot-models

Open-source toolkit that turns public robot descriptions (MJCF, URDF, Xacro, meshes) into
**GRI robot packages**: one compressed GLB with real component boundaries plus a manifest
(hierarchy, joints, explode vectors, component groups, source, licence, provenance,
verification). The Global Robot Index website reads these packages for its 3D viewer,
exploded view, joint motion, component list and configurator.

Shaped like the future public repository `global-robot-index/robot-models`.

## Quick start

```bash
uv venv --python 3.12 .venv && uv pip install -p .venv -r requirements.txt
npm install                                   # gltfpack (mesh compression)
.venv/bin/python -m gri_models.sources.inventory   # candidate list -> registry/inventory.json
.venv/bin/python -m gri_models.build unitree-g1    # one package -> robots/unitree-g1/
.venv/bin/python -m gri_models.build git:          # every entry pulled from a maker repo
.venv/bin/python -m pytest tests                   # offline tests
.venv/bin/python -m gri_models.publish --dry-run   # what would be uploaded (status 'review')
.venv/bin/python -m gri_models.review_links        # signed link to the review dashboard
```

The filter argument of `build`/`publish` is a comma-separated list of substrings matched
against the package key or its source (`doosan,dex5`, `rd:`, `menagerie:`).

## Add a robot

1. Find an official or engineering description (see `docs/sources.md`). Check the exact model
   and variant against the GRI profile; different generations are different robots.
2. Check the licence of the **meshes**, not only the code (`docs/licensing.md`).
3. Add an entry to `catalog.py` (`gri` slug, `cat`, `src`, `variant`, `origin`, `opts`).
   Pin `git:` sources to a commit. Give arms and legged robots a documented rest pose (`cfg`)
   when the zero pose is not how the robot stands.
4. `build <slug>`; look at `robots/<slug>/preview.png`; fix part groups with `opts.parts`.
5. `publish <slug>`: the package is uploaded as **review** and only goes live after a person
   approves it on the review dashboard.

## Layout

| Path | What |
|---|---|
| `gri_models/importers/` | `mjcf.py`, `urdf.py`, `xacro.py`, `mesh.py` -> common `RobotIR` (`ir.py`) |
| `gri_models/processing/` | `normalize` (y-up, metres, ground, centre), `segmentation` (component groups), `explode` (vectors), `export` (GLB + gltfpack), `validate`, `render` (CPU preview) |
| `gri_models/sources/` | `inventory` (discovery), `resolve` (fetch + pin + licence file), `gri_db` |
| `gri_models/policy.py` | licence policy, fidelity levels, supported viewer modes |
| `gri_models/build.py`, `publish.py`, `review_links.py` | pipeline entry points |
| `catalog.py` | every package we build, with its source and options |
| `spec/gri-robot-package.md` | package format specification |
| `docs/` | architecture, sources and coverage, licensing, AI reconstruction, contribution and manufacturer workflow, dependency register |
| `robots/<slug>/` | built packages: `model.glb`, `manifest.json`, `LICENSE`, `preview.png` |
| `tests/` | pytest suite (no network) |

## Rules that never bend

- Geometry comes from engineering descriptions or verified CAD. Arbitrary separation of a
  mesh is never shown as a manufacturer disassembly; internals are never invented.
- Every package records where it came from (repository, commit, file), who made it, its
  licence, and whether a person reviewed it. Nothing is published without review.
- 3D assets never decide what a manufacturer sells (see the website's
  `docs/configurator.md`).

"""Web export: one named node per body (vertex colours) -> GLB -> gltfpack (meshopt, simplified).

Node names must survive optimisation (-kn) and nodes must not be merged, otherwise the viewer loses
component boundaries. No quantisation (-noq) keeps node transforms plain for the explode maths.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import numpy as np
import trimesh

ROOT = Path(__file__).resolve().parents[2]


def weld(tm: trimesh.Trimesh) -> trimesh.Trimesh:
    """Merge duplicate vertices without blending colours.

    trimesh's merge_vertices ignores vertex colours, so where a decal or a colour band is imprinted
    into a surface (shared boundary vertices) the merged vertex takes one colour and large triangles
    of the surrounding surface turn into black or red gradients. Vertices are merged only when
    position and colour agree; meshes without such conflicts keep the plain merge (same output)."""
    if len(tm.faces) == 0:
        return tm
    digits = trimesh.util.decimal_to_digits(trimesh.tol.merge)
    ref = np.zeros(len(tm.vertices), dtype=bool)
    ref[tm.faces] = True
    pos = (tm.vertices * 10 ** digits).round().astype(np.int64)
    col = np.asarray(tm.visual.vertex_colors, dtype=np.int64)
    n_pos = len(trimesh.grouping.unique_rows(pos[ref])[0])
    n_both = len(trimesh.grouping.unique_rows(np.column_stack([pos, col])[ref])[0])
    if n_pos == n_both:
        tm.merge_vertices()
        return tm
    u, inv = trimesh.grouping.unique_rows(np.column_stack([pos, col])[ref], keep_order=True)
    inverse = np.zeros(len(tm.vertices), dtype=np.int64)
    inverse[ref] = inv
    keep = np.nonzero(ref)[0][u]
    return trimesh.Trimesh(vertices=tm.vertices[keep], faces=inverse[tm.faces],
                           vertex_colors=col[keep].astype(np.uint8), process=False)


def write_glb(meshes: dict[str, tuple], node_of: dict[str, str], raw: Path, out: Path, face_budget: int,
              max_error: float | None = None) -> int:
    """max_error: gltfpack -se (simplification error, fraction of mesh size; default 0.01). Lower it
    when thin real parts (antennas, rods) collapse into needles."""
    scene = trimesh.Scene()
    total = 0
    for k, (v, f, c) in meshes.items():
        tm = weld(trimesh.Trimesh(vertices=v, faces=f, vertex_colors=c, process=False))
        trimesh.repair.fix_winding(tm)
        trimesh.repair.fix_normals(tm, multibody=True)
        node = node_of[k]
        scene.add_geometry(tm, node_name=node, geom_name=node)
        total += len(tm.faces)
    raw.parent.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    scene.export(raw)
    si = min(1.0, face_budget / max(total, 1))
    se = ['-se', f'{max_error:g}'] if max_error else []
    subprocess.run(['npx', 'gltfpack', '-i', str(raw), '-o', str(out), '-cc', '-kn', '-noq', '-si', f'{si:.3f}', *se],
                   cwd=ROOT, check=True, capture_output=True)
    return int(total * si)


def glb_json(path: Path) -> dict:
    """The glTF JSON chunk (works on meshopt-compressed files, which trimesh cannot decode)."""
    import json
    import struct
    b = path.read_bytes()
    n, kind = struct.unpack_from('<II', b, 12)
    assert kind == 0x4E4F534A, 'not a GLB'
    return json.loads(b[20:20 + n])


def glb_nodes(path: Path) -> set[str]:
    return {n['name'] for n in glb_json(path).get('nodes', []) if 'mesh' in n and 'name' in n}

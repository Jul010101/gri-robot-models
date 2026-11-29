"""Web export: one named node per body (vertex colours) -> GLB -> gltfpack (meshopt, simplified).

Node names must survive optimisation (-kn) and nodes must not be merged, otherwise the viewer loses
component boundaries. No quantisation (-noq) keeps node transforms plain for the explode maths.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

import trimesh

ROOT = Path(__file__).resolve().parents[2]


def write_glb(meshes: dict[str, tuple], node_of: dict[str, str], raw: Path, out: Path, face_budget: int,
              max_error: float | None = None) -> int:
    """max_error: gltfpack -se (simplification error, fraction of mesh size; default 0.01). Lower it
    when thin real parts (antennas, rods) collapse into needles."""
    scene = trimesh.Scene()
    total = 0
    for k, (v, f, c) in meshes.items():
        tm = trimesh.Trimesh(vertices=v, faces=f, vertex_colors=c, process=False)
        tm.merge_vertices()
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

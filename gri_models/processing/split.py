"""Split physically separate shells out of one link mesh.

Some descriptions model a rigid assembly as a single mesh (e.g. Fourier N1: the head shell is part of
the torso_link mesh, with no neck joint). When the shell is a separate connected component in the
source mesh, it can become its own component node without inventing a boundary: the rule selects
whole connected components that lie above a height in the link frame. The new node is a fixed child
of the link, so it moves with it.

    opts['split'] = [{'body': 'torso_link', 'name': 'head shell', 'part': 'head', 'above': 0.055}]

When two real parts were exported as one connected mesh (Unitree G1 23-DoF: forearm and rubber hand),
`beyond` cuts along the axis of the joint that drives the link instead (see _cut).
"""
from __future__ import annotations

import numpy as np
import trimesh

from ..ir import Body, Piece, RobotIR

UP = {'z': 2, 'y': 1}


def split(ir: RobotIR, rules: list[dict]) -> dict[str, str]:
    """Apply rules in place. Returns {regex of the new body name: part} for the segmentation."""
    overrides: dict[str, str] = {}
    ax = UP[ir.up]
    for r in rules or []:
        b = next((x for x in ir.bodies if x.name == r['body']), None)
        if b is None:
            raise KeyError(f"split: no body named {r['body']!r}")
        keep, moved = [], []
        if 'beyond' in r:
            how = _cut(ir, b, r['beyond'], keep, moved)
        else:
            how = f"connected components above {r['above']} m in the link frame"
            for p in b.pieces:
                mesh = trimesh.Trimesh(p.v, p.f, process=True)
                for c in mesh.split(only_watertight=False):
                    piece = Piece(np.asarray(c.vertices, float), np.asarray(c.faces, np.int64), p.rgba)
                    (moved if c.vertices[:, ax].min() - b.origin[ax] > r['above'] else keep).append(piece)
        if not moved or not keep:
            raise ValueError(f"split: rule {r} does not divide {r['body']!r}")
        b.pieces = keep
        name = f"{b.name} ({r['name']})"
        centre = np.concatenate([p.v for p in moved]).mean(0)
        ir.bodies.insert(ir.bodies.index(b) + 1, Body(key=f'{b.key}_{len(overrides)}s', name=name, parent=b.key,
                                                     origin=centre, pieces=moved))
        ir.notes.append(f"split {len(moved)} piece(s) of {b.name} into '{name}' ({how})" + (f": {r['why']}" if r.get('why') else ''))
        overrides['^' + name.replace('(', r'\(').replace(')', r'\)') + '$'] = r['part']
    return overrides


def _cut(ir: RobotIR, b: Body, beyond: float, keep: list, moved: list) -> str:
    """Partition the link's triangles at a plane across the axis of the joint that drives the link,
    `beyond` metres from the joint origin. No vertex is created or moved: whole triangles go to one
    side, by centroid. Used only when the source models two real parts as one mesh and the boundary
    is documented (the rule must say why)."""
    j = next((x for x in ir.joints if x.child == b.key and x.axis is not None), None)
    if j is None:
        raise KeyError(f'split: no joint drives {b.name!r}, so there is no axis to cut along')
    axis = np.asarray(j.axis, float)
    axis /= np.linalg.norm(axis)
    o = np.asarray(j.origin, float)
    for p in b.pieces:
        t = (p.v[p.f].mean(1) - o) @ axis
        for sel, dst in ((t <= beyond, keep), (t > beyond, moved)):
            f = p.f[sel]
            if len(f):
                used, inv = np.unique(f, return_inverse=True)
                dst.append(Piece(p.v[used], inv.reshape(-1, 3).astype(np.int64), p.rgba))
    return f'triangles beyond {beyond} m along the axis of {j.name}'


def drop(ir: RobotIR, rules: list[dict]) -> None:
    """Remove stray surfaces that are not hardware (e.g. CAD construction planes exported with a camera
    mesh). A rule removes connected components with at most `max_faces` faces from one body and must
    say why; it refuses to remove more than 5 % of the body's faces (or 32 faces).

        opts['drop'] = [{'body': 'camera_link', 'max_faces': 8, 'why': 'two flat construction planes'}]
    """
    for r in rules or []:
        b = next((x for x in ir.bodies if x.name == r['body']), None)
        if b is None:
            raise KeyError(f"drop: no body named {r['body']!r}")
        keep, gone, total = [], 0, sum(len(p.f) for p in b.pieces)
        for p in b.pieces:
            for c in trimesh.Trimesh(p.v, p.f, process=True).split(only_watertight=False):
                if len(c.faces) <= r['max_faces']:
                    gone += len(c.faces)
                else:
                    keep.append(Piece(np.asarray(c.vertices, float), np.asarray(c.faces, np.int64), p.rgba))
        if not gone:
            raise ValueError(f"drop: nothing with <= {r['max_faces']} faces in {r['body']!r}")
        if gone > max(32, 0.05 * total):
            raise ValueError(f"drop: would remove {gone} of {total} faces of {r['body']!r}")
        b.pieces = keep
        ir.notes.append(f"removed {gone} faces of stray surfaces from {b.name} (components of <= {r['max_faces']} "
                        f"faces): {r['why']}")

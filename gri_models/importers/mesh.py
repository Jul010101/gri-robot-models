"""Mesh/assembly importer (GLB, glTF, OBJ, STL, PLY, DAE): every scene node with geometry becomes a body.

Used for maker meshes and Level 1-2 models (reconstructed or segmented exteriors). A single fused
mesh comes out as one body; split it first (processing/segmentation) before an exploded view makes sense.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import trimesh

from ..ir import Body, Piece, RobotIR
from .urdf import GREY, _mesh_color


def load(path: str | Path, up: str = 'y', unit_scale: float = 1.0) -> RobotIR:
    sc = trimesh.load(str(path), force='scene')
    bodies = []
    for node in sc.graph.nodes_geometry:
        Tm, gname = sc.graph[node]
        gm = sc.geometry[gname]
        if not len(getattr(gm, 'faces', [])):
            continue
        v = trimesh.transform_points(np.asarray(gm.vertices, float), Tm) * unit_scale
        c = _mesh_color(gm)
        bodies.append(Body(key=str(node), name=str(node), parent=None, origin=v.mean(0),
                           pieces=[Piece(v, np.asarray(gm.faces, np.int64), c if c is not None else GREY)]))
    return RobotIR(bodies=bodies, joints=[], up=up, source_format=Path(path).suffix.lstrip('.').lower())

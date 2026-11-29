"""Explosion vectors from the kinematic tree.

Each body moves by the sum of its link offsets along the chain (clamped 5-25 cm per link), so a
chain opens up link by link and every body returns exactly to its rest position at 0. The viewer
blends this with a radial push and scales it to the robot's size. This is a visual separation of
documented links, not a disassembly procedure.
"""
from __future__ import annotations

import numpy as np


def geo_parent_map(parent: dict[str, str | None], has_geo: set[str]) -> dict[str, str | None]:
    def gp(k):
        p = parent.get(k)
        while p is not None and p not in has_geo:
            p = parent.get(p)
        return p
    return {k: gp(k) for k in has_geo}


def geo_depth(gparent: dict[str, str | None]) -> dict[str, int]:
    def d(k):
        n, p = 0, gparent[k]
        while p is not None:
            n += 1; p = gparent[p]
        return n
    return {k: d(k) for k in gparent}


def vectors(gparent: dict[str, str | None], cent: dict[str, np.ndarray], xpos: dict[str, np.ndarray],
            scale: float = 1.0) -> dict[str, np.ndarray]:
    ex: dict[str, np.ndarray] = {}

    def go(k):
        if k in ex:
            return ex[k]
        p = gparent[k]
        if p is None:
            ex[k] = np.zeros(3); return ex[k]
        seg = cent[k] - cent[p]
        n = np.linalg.norm(seg)
        if n < 0.02:  # coincident centroids (motor housings): fall back to the frame offset
            seg = xpos[k] - xpos[p]; n = np.linalg.norm(seg)
        seg = seg / n * max(min(n, 0.25), 0.05) * scale if n > 1e-6 else np.zeros(3)
        ex[k] = go(p) + seg
        return ex[k]

    for k in gparent:
        go(k)
    return ex

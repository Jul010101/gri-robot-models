"""Small CPU z-buffer rasteriser (numpy only) for review renders.

The painter's algorithm drew long thin triangles in the wrong order (slivers across a camera face,
fingers cut by the body behind them) and reviewers rightly took that for broken meshes. Here every
pixel keeps the nearest surface. Small triangles are sampled on a barycentric grid finer than a
pixel; large ones are filled pixel by pixel inside their bounding box.
"""
from __future__ import annotations

import numpy as np

STEP = 0.6          # max sample spacing along an edge, pixels
BIG = 24.0          # triangles with a longer edge (px) are filled per pixel
CHUNK = 6_000_000   # samples per batch


def _grid(k: int) -> np.ndarray:
    i, j = np.meshgrid(np.arange(k + 1), np.arange(k + 1), indexing='ij')
    keep = (i + j) <= k
    a, b = i[keep] / k, j[keep] / k
    return np.stack([a, b, 1 - a - b], 1)


def zbuffer(px: np.ndarray, py: np.ndarray, pz: np.ndarray, rgb: np.ndarray, W: int, H: int,
            bg: np.ndarray, with_mask: bool = False):
    """px, py, pz: (n, 3) pixel x, pixel y (row, top = 0) and depth (larger = nearer) per vertex;
    rgb: (n, 3) float colour per triangle. Returns an (H, W, 3) float image, plus an (H, W) bool
    mask of covered pixels when with_mask is set."""
    flat_all, z_all, t_all = [], [], []
    inside = (px.max(1) >= 0) & (px.min(1) < W) & (py.max(1) >= 0) & (py.min(1) < H)
    e = np.stack([np.hypot(px[:, 1] - px[:, 0], py[:, 1] - py[:, 0]),
                  np.hypot(px[:, 2] - px[:, 1], py[:, 2] - py[:, 1]),
                  np.hypot(px[:, 0] - px[:, 2], py[:, 0] - py[:, 2])], 1).max(1)
    small = inside & (e <= BIG)
    ks = np.maximum(1, np.ceil(e / STEP)).astype(int)
    for k in np.unique(ks[small]):
        B = _grid(int(k))
        ids = np.nonzero(small & (ks == k))[0]
        per = max(1, CHUNK // len(B))
        for s in range(0, len(ids), per):
            t = ids[s:s + per]
            X = B @ px[t].T          # (m, nt)
            Y = B @ py[t].T
            Z = B @ pz[t].T
            c, r = np.rint(X).astype(np.int64), np.rint(Y).astype(np.int64)
            ok = (c >= 0) & (c < W) & (r >= 0) & (r < H)
            flat_all.append((r * W + c)[ok])
            z_all.append(Z[ok])
            t_all.append(np.broadcast_to(t, X.shape)[ok])
    for t in np.nonzero(inside & (e > BIG))[0]:
        x, y, z = px[t], py[t], pz[t]
        c0, c1 = max(int(np.floor(x.min())), 0), min(int(np.ceil(x.max())), W - 1)
        r0, r1 = max(int(np.floor(y.min())), 0), min(int(np.ceil(y.max())), H - 1)
        if c1 < c0 or r1 < r0:
            continue
        gx, gy = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
        gx, gy = gx.ravel().astype(float), gy.ravel().astype(float)
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if abs(d) < 1e-12:
            continue
        a = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d
        b = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d
        g = 1 - a - b
        ok = (a >= -1e-6) & (b >= -1e-6) & (g >= -1e-6)
        if not ok.any():
            continue
        flat_all.append(gy[ok].astype(np.int64) * W + gx[ok].astype(np.int64))
        z_all.append((a * z[0] + b * z[1] + g * z[2])[ok])
        t_all.append(np.full(int(ok.sum()), t))
    img = np.empty((H * W, 3))
    img[:] = bg
    hit = np.zeros(H * W, bool)
    if flat_all:
        flat, z, tid = np.concatenate(flat_all), np.concatenate(z_all), np.concatenate(t_all)
        o = np.lexsort((-z, flat))   # per pixel, nearest first
        flat, tid = flat[o], tid[o]
        first = np.ones(len(flat), bool)
        first[1:] = flat[1:] != flat[:-1]
        img[flat[first]] = rgb[tid[first]]
        hit[flat[first]] = True
    if with_mask:
        return img.reshape(H, W, 3), hit.reshape(H, W)
    return img.reshape(H, W, 3)

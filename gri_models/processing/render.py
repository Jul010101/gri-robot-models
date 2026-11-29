"""Preview renders for review (no GPU, no browser): assembled front, assembled side, exploded front."""
from __future__ import annotations

from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402

LIGHT = np.array([0.35, 0.6, 0.72]) / np.linalg.norm([0.35, 0.6, 0.72])
MAX_FACES = 120_000


def _draw(ax, meshes, offsets, yaw):
    c, s = np.cos(yaw), np.sin(yaw)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    polys, cols, depth = [], [], []
    total = sum(len(f) for _, f, _ in meshes.values())
    keep = min(1.0, MAX_FACES / max(total, 1))
    for k, (v, f, col) in meshes.items():
        if keep < 0.98 and len(f) > 300:
            try:
                import fast_simplification
                v2, f2 = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_reduction=1 - keep)
                # colours: nearest original vertex
                idx = np.argmin(((v2[:, None, :] - v[None, ::max(1, len(v) // 2000), :]) ** 2).sum(-1), axis=1) * max(1, len(v) // 2000)
                v, f, col = v2.astype(np.float64), f2.astype(np.int64), col[idx]
            except Exception:
                pass
        vv = (v + offsets.get(k, 0)) @ R.T
        tri = vv[f]
        nrm = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nl = np.linalg.norm(nrm, axis=1, keepdims=True); nl[nl == 0] = 1
        shade = 0.35 + 0.65 * np.abs((nrm / nl) @ LIGHT)
        base = col[f[:, 0], :3] / 255.0
        polys.append(tri[:, :, :2]); cols.append(np.clip(base * shade[:, None], 0, 1)); depth.append(tri[:, :, 2].mean(1))
    P, C, D = np.concatenate(polys), np.concatenate(cols), np.concatenate(depth)
    o = np.argsort(D)  # painter's order: far (negative z) first, camera looks down -z
    ax.add_collection(PolyCollection(P[o], facecolors=C[o], edgecolors='none', antialiased=False))
    pts = P.reshape(-1, 2)
    ax.set_xlim(pts[:, 0].min() - 0.02, pts[:, 0].max() + 0.02)
    ax.set_ylim(pts[:, 1].min() - 0.02, pts[:, 1].max() + 0.02)
    ax.set_aspect('equal'); ax.axis('off')


def preview(meshes: dict, ex: dict, out: Path, title: str = ''):
    size = np.ptp(np.concatenate([v for v, _, _ in meshes.values()]), axis=0).max()
    k = size * 0.9 / max(max((np.linalg.norm(e) for e in ex.values()), default=1), 1e-6)
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.6), dpi=90, facecolor='#101214')
    for ax in axes:
        ax.set_facecolor('#101214')
    _draw(axes[0], meshes, {}, np.radians(-90))
    _draw(axes[1], meshes, {}, np.radians(-30))
    _draw(axes[2], meshes, {kk: e * k * 0.6 for kk, e in ex.items()}, np.radians(-90))
    fig.suptitle(title, color='#ddd', fontsize=10)
    fig.tight_layout()
    fig.savefig(out, facecolor=fig.get_facecolor())
    plt.close(fig)

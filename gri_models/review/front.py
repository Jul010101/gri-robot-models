"""Front view of one model version for the real-scale line-up on GRI (transparent PNG).

The line-up on robot and comparison pages scales a front image of each robot next to a human figure.
These images used to be rendered once per robot by a separate script and were lost whenever a model
got a new version. Here the image is part of the version: rendered from the same viewer dump as the
review renders (CPU only, no browser), stored as models/fronts/<key>--<version>.png and recorded in
the version's meta, so publishing or rolling back a version always brings its own front image.

Conventions as the site expects them: orthographic, Y up, angle 0 = camera on +Z looking back,
angle pi/2 = camera on +X. Humanoids face the camera (the feet decide which way is front), every
other robot shows its widest side. Cropped to the robot, at most 900 px tall.

Usage: python -m gri_models.review.front <key> [--out file.png]
       python -m gri_models.review.front backfill [--dry]   (live versions without a front image)
"""
from __future__ import annotations

import io
import json
import math
import sys
import tempfile
import urllib.parse
from pathlib import Path

import numpy as np
from PIL import Image

from . import evidence, raster

ROOT = Path(__file__).resolve().parents[2]
H = 900          # final height in px
SS = 2           # supersampling
GROUND = np.array([0x50, 0x55, 0x5e]) / 255
KEY = np.array([1.5, 3.0, 4.0]) / np.linalg.norm([1.5, 3.0, 4.0])
FILL = np.array([-3.0, 1.0, 2.0]) / np.linalg.norm([-3.0, 1.0, 2.0])


def _rot_y(v, a):
    c, s = math.cos(a), math.sin(a)
    return np.array([v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c])


def shot(V: np.ndarray, C: np.ndarray, a: float, height: int = H * SS):
    """Orthographic view from horizontal angle a. Returns (rgb float image, coverage mask)."""
    d = np.array([math.sin(a), 0.0, math.cos(a)])        # towards the camera
    right = np.array([math.cos(a), 0.0, -math.sin(a)])
    tri = V.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    nl = np.linalg.norm(n, axis=1, keepdims=True)
    keep = nl[:, 0] > 0
    tri, n = tri[keep], n[keep] / nl[keep]
    n[(n @ d) < 0] *= -1                                  # double-sided, like the viewer
    key, fill = _rot_y(KEY, a), _rot_y(FILL, a)            # the lights turn with the camera
    sky = (n[:, 1:2] * 0.5 + 0.5)
    hemi = sky * 1.0 + (1 - sky) * GROUND
    light = 0.42 * hemi + 0.5 * np.clip(n @ key, 0, None)[:, None] + 0.16 * np.clip(n @ fill, 0, None)[:, None]
    col = np.clip(C.reshape(-1, 3, 3)[keep, 0, :] / 255.0 * np.clip(light, 0, 1.15), 0, 1)
    x, y, z = tri @ right, tri[:, :, 1], tri @ d
    x0, x1, y0, y1 = x.min(), x.max(), y.min(), y.max()
    pad = 0.02 * (y1 - y0)
    x0, x1, y0, y1 = x0 - pad, x1 + pad, y0 - pad, y1 + pad
    s = height / (y1 - y0)
    W = max(1, int(math.ceil((x1 - x0) * s)))
    return raster.zbuffer((x - x0) * s, (y1 - y) * s, z, col, W, height, np.zeros(3), with_mask=True)


def _bbox(m: np.ndarray):
    rows, cols = np.nonzero(m.any(1))[0], np.nonzero(m.any(0))[0]
    if not len(rows):
        return None
    return cols[0], rows[0], cols[-1] + 1, rows[-1] + 1


def _width(m: np.ndarray) -> int:
    b = _bbox(m)
    return b[2] - b[0] if b else 0


def _centroid_x(m: np.ndarray, f0: float, f1: float):
    h, w = m.shape
    strip = m[int(h * f0):max(int(h * f0) + 1, int(h * f1))]
    cols = np.nonzero(strip)[1]
    return cols.mean() / w if len(cols) else None


def front_angle(side: np.ndarray, side_a: float):
    """Feet point forward: compare the foot strip with the shin strip in a side view."""
    b = _bbox(side)
    if not b:
        return None
    m = side[b[1]:b[3], b[0]:b[2]]
    foot, shin = _centroid_x(m, 0.95, 1.0), _centroid_x(m, 0.70, 0.85)
    if foot is None or shin is None or abs(foot - shin) < 0.03:
        return None
    right = foot > shin
    if side_a == 0:
        return math.pi / 2 if right else -math.pi / 2
    return math.pi if right else 0.0


def best_view(V, C, category: str):
    small = 400
    z, x = shot(V, C, 0.0, small), shot(V, C, math.pi / 2, small)
    wz, wx = _width(z[1]), _width(x[1])
    if category != 'humanoid':
        return (0.0, 'wide') if wz >= wx else (math.pi / 2, 'wide')
    side, side_a, wide_a = (x[1], math.pi / 2, 0.0) if wx < wz else (z[1], 0.0, math.pi / 2)
    a = front_angle(side, side_a)
    return (wide_a, 'wide') if a is None else (a, 'front')


def render(V: np.ndarray, C: np.ndarray, category: str) -> tuple[bytes, list[int], str]:
    a, view = best_view(V, C, category)
    img, hit = shot(V, C, a)
    rgba = np.dstack([img, hit.astype(float)])
    im = Image.fromarray((rgba * 255 + 0.5).astype(np.uint8), 'RGBA')
    b = _bbox(hit)
    im = im.crop(b).convert('RGBa')
    if im.height > H:
        im = im.resize((max(1, round(im.width * H / im.height)), H), Image.LANCZOS)
    im = im.convert('RGBA')
    out = io.BytesIO()
    im.save(out, 'PNG', optimize=True)
    return out.getvalue(), [im.width, im.height], view


def for_package(key: str) -> tuple[bytes, list[int], str]:
    """Render the front image of robots/<key> as it is built now (viewer dump in a temp folder)."""
    d = ROOT / 'robots' / key
    m = json.loads((d / 'manifest.json').read_text())
    with tempfile.TemporaryDirectory(prefix='gri-front-') as tmp:
        out = Path(tmp)
        r = evidence.viewer_check((d / 'model.glb').resolve(), m, out)
        if not (out / 'dump.bin').exists():
            raise RuntimeError(f'{key}: viewer dump failed: {json.dumps(r)[:300]}')
        V, C, _ = evidence.load_dump(out)
    return render(V, C, m['category'])


def attach(key: str, v: str, meta: dict) -> dict:
    """Render, upload as models/fronts/<key>--<v>.png and add front_url/front_size/front_view to meta."""
    from ..publish import upload
    png, size, view = for_package(key)
    meta['front_url'] = upload(f'models/fronts/{key}--{v}.png', png, 'image/png').split('?')[0]
    meta['front_size'], meta['front_view'] = size, view
    return meta


def backfill(dry: bool = False) -> None:
    """Give every live version without a front image its own, when the local build is that version.
    Front images another tool already set on a live row are kept."""
    from . import state
    rest = state.rest
    live = rest('GET', 'asset_states?select=key,kind,version&stage=eq.published&kind=in.(model,assembly)&limit=2000')
    for s in sorted(live, key=lambda r: r['key']):
        key, v = s['key'], s['version']
        rows = rest('GET', f'asset_versions?select=id,glb_url,meta&key=eq.{key}&version=eq.{v}')
        if not rows or (rows[0]['meta'] or {}).get('front_url'):
            continue
        if not (ROOT / 'robots' / key / 'manifest.json').exists() or state.version(key) != v:
            print(f'{key}: live version {v} is not the local build, skipped', flush=True)
            continue
        if dry:
            print(f'{key}: would render', flush=True)
            continue
        meta = attach(key, v, dict(rows[0]['meta'] or {}))
        front = {k: meta[k] for k in ('front_url', 'front_size', 'front_view')}
        rest('PATCH', f"asset_versions?id=eq.{rows[0]['id']}", {'meta': meta})
        table = 'robot_models' if s['kind'] == 'model' else 'model_assets'
        where = f"glb_url=eq.{urllib.parse.quote(rows[0]['glb_url'], safe='')}"
        for r in rest('GET', f'{table}?select=meta&{where}'):
            if not (r['meta'] or {}).get('front_url'):
                rest('PATCH', f'{table}?{where}', {'meta': {**(r['meta'] or {}), **front}})
        print(f"{key}: {front['front_view']} {front['front_size'][0]}x{front['front_size'][1]}", flush=True)


def main(argv: list[str]) -> None:
    if argv and argv[0] == 'backfill':
        return backfill('--dry' in argv)
    key = argv[0]
    png, size, view = for_package(key)
    dest = Path(argv[argv.index('--out') + 1]) if '--out' in argv else Path(f'{key}-front.png')
    dest.write_bytes(png)
    print(f'{key}: {view} {size[0]}x{size[1]} -> {dest}')


if __name__ == '__main__':
    main(sys.argv[1:])

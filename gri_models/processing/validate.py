"""Automatic checks on a built package. A package can be published only when every 'block' check passes."""
from __future__ import annotations

from pathlib import Path

import numpy as np

from .export import glb_nodes

MAX_BYTES = 2_500_000
# categories whose GRI 'height_cm' spec is the overall model height
HEIGHT_CATS = {'humanoid', 'quadruped', 'mobile-manipulator'}


def run(m: dict, glb: Path, opts: dict, gri_height_m: float | None = None) -> dict:
    checks = []
    def add(cid, ok, detail='', level='block'):
        checks.append({'id': cid, 'ok': bool(ok), 'level': level, 'detail': detail})

    nodes = {b['node'] for b in m['bodies']}
    in_glb = glb_nodes(glb)
    add('component-boundaries', nodes == in_glb, f'{len(in_glb)} nodes in GLB, {len(nodes)} in manifest')
    add('parts', all(b['part'] for b in m['bodies']) and len(m['parts']) >= 1, f"{len(m['parts'])} parts")
    add('explode-finite', all(np.isfinite(b['ex']).all() for b in m['bodies']))
    lo = np.array([-m['size_m'][0], -0.1, -m['size_m'][1]]) * 0.6 - 0.05
    hi = np.array([m['size_m'][0], m['size_m'][2] * 1.7, m['size_m'][1]]) * 0.6 + 0.05
    bad = [j['name'] for j in m['joints'] if not (np.all(np.array(j['origin']) >= lo) and np.all(np.array(j['origin']) <= hi))]
    add('joint-pivots-inside', not bad, ', '.join(bad[:5]), level='warn')
    add('size', m['bytes'] <= MAX_BYTES, f"{m['bytes'] // 1024} KB")
    add('licence', m['license_info']['status'] in ('allowed', 'share-alike'),
        f"{m['license_info']['spdx']} -> {m['license_info']['status']}")
    notes = m['provenance'].get('import_notes') or []
    add('meshes-complete', not any(n.startswith(('missing', 'unreadable')) for n in notes), '; '.join(notes[:3]))
    h = m['height_m']
    add('plausible-scale', 0.03 < h < 4.0, f'{h} m')
    if gri_height_m and m['category'] in HEIGHT_CATS:
        r = h / gri_height_m
        add('height-vs-spec', 0.75 < r < 1.3, f'model {h} m vs GRI spec {gri_height_m} m', level='warn')
    status = 'auto-checked' if all(c['ok'] for c in checks if c['level'] == 'block') else 'failed'
    return {'status': status, 'checks': checks, 'reviewed_by': None, 'reviewed_at': None}

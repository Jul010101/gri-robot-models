"""Upload built packages to GRI (Supabase storage media/models/<slug>.glb + table robot_models,
or model_assets for extra assemblies of one robot).

Usage: .venv/bin/python -m gri_models.publish [slug-filter] [--dry-run]

Gates (nothing bypasses them):
  - every blocking check passed (verification.status == 'auto-checked')
  - licence status 'allowed' or 'share-alike'
  - fidelity 1-2 (AI / reconstructed) never carry internals
New rows land as status 'review' (visible on preview deployments and in the review page);
a row that is already 'published' stays published when its package is re-converted.
Publishing a new model is a human step: the one-click link from the review page (/api/models/review).
"""
from __future__ import annotations

import json
import sys
import time
import urllib.request
from pathlib import Path

from .sources.gri_db import KEY, URL, rest, upsert

ROOT = Path(__file__).resolve().parents[1]


def db_meta(m: dict) -> dict:
    """The slice of the manifest the website reads (src/components/site/model3d.ts)."""
    v = m['verification']
    return {
        'schema': m['schema'], 'height_m': m['height_m'], 'size_m': m['size_m'],
        'bodies': [{k: b[k] for k in ('node', 'part', 'ex', 'c')} for b in m['bodies']],
        'parts': m['parts'],
        'joints': [{k: j[k] for k in ('name', 'type', 'origin', 'axis', 'limit', 'depth', 'moves')} for j in m['joints']],
        'fidelity': m['fidelity']['level'], 'modes': m['modes'], 'variant': m.get('variant', ''),
        'origin': m['provenance']['origin'], 'commit': m['provenance']['commit'],
        'checks': {'status': v['status'], 'failed': [c['id'] for c in v['checks'] if not c['ok']]},
        'reviewed': bool(v.get('reviewed_by')),
        # documented robot_options keys this geometry shows (configurator matching); never creates an option
        'options': m.get('options', []),
    }


def gate(m: dict) -> str | None:
    if m['verification']['status'] != 'auto-checked':
        return 'blocking check failed: ' + ', '.join(c['id'] for c in m['verification']['checks'] if not c['ok'] and c['level'] == 'block')
    if m['license_info']['status'] not in ('allowed', 'share-alike'):
        return f"licence {m['license_info']['spdx']} is {m['license_info']['status']}"
    if m['fidelity']['level'] <= 2 and 'internals' in m['modes']:
        return 'reconstructed model cannot show internals'
    return None


def upload(path: str, data: bytes, ctype: str) -> str:
    req = urllib.request.Request(f'{URL}/storage/v1/object/media/{path}', data=data, method='POST',
                                 headers={'Authorization': f'Bearer {KEY}', 'apikey': KEY, 'Content-Type': ctype,
                                          'x-upsert': 'true', 'Cache-Control': 'max-age=31536000'})
    urllib.request.urlopen(req, timeout=120).read()
    return f'{URL}/storage/v1/object/public/media/{path}?v={int(time.time())}'


def publish(slug: str, dry: bool = False) -> str:
    d = ROOT / 'robots' / slug
    m = json.loads((d / 'manifest.json').read_text())
    why = gate(m)
    if why:
        return f'held ({why})'
    rows = rest('GET', f"robots?select=id&slug=eq.{m.get('robot') or slug}")
    if not rows:
        return 'robot not in GRI'
    rid = rows[0]['id']
    table, on = ('model_assets', 'key') if m.get('asset') else ('robot_models', 'robot_id')
    cur = rest('GET', f'model_assets?select=status,meta&key=eq.{slug}' if m.get('asset') else f'robot_models?select=status,meta&robot_id=eq.{rid}')
    status = 'published' if cur and cur[0]['status'] == 'published' else 'review'
    meta = db_meta(m)
    if cur and (cur[0].get('meta') or {}).get('reviewed'):
        meta['reviewed'] = True
        meta['review'] = cur[0]['meta'].get('review')
    if dry:
        return f'would upload as {status} ({len(json.dumps(meta)) // 1024} KB meta)'
    url = upload(f'models/{slug}.glb', (d / 'model.glb').read_bytes(), 'model/gltf-binary')
    if (d / 'preview.png').exists():
        meta['preview_url'] = upload(f'models/previews/{slug}.png', (d / 'preview.png').read_bytes(), 'image/png')
    row = {'key': slug, 'options': m.get('options', [])} if m.get('asset') else {}
    upsert(table, [{
        **row, 'robot_id': rid, 'glb_url': url, 'meta': meta, 'source': m['source'], 'source_url': m['source_url'],
        'license': m['license'], 'status': status, 'updated_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    }], on)
    return f"{status} ({m['bytes'] // 1024} KB)"


def main(argv):
    flt = next((a for a in argv if not a.startswith('--')), '')
    want = [f for f in flt.split(',') if f] or ['']
    for d in sorted((ROOT / 'robots').iterdir()):
        if (d / 'manifest.json').exists() and any(f in d.name for f in want):
            print(f'{d.name}: {publish(d.name, "--dry-run" in argv)}', flush=True)


if __name__ == '__main__':
    main(sys.argv[1:])

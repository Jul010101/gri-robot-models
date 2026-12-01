"""One authoritative status table for the library: every catalog entry from robot to live file.

  python -m gri_models.registry            writes registry/status.json and registry/STATUS.md,
                                           then the per-package pages robots/<key>/README.md

Each row follows one chain: GRI robot -> package (base model or add-on assembly) -> source file at a
pinned commit -> licence -> current build version -> independent reviews of that version -> pipeline
stage -> version live on the site (with its preview and front image). The totals at the top are counted
from these rows only, so every figure in a report can be traced back to a row.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

from .review import gates, state

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'registry'


def _live(url: str | None) -> str | None:
    """Version in a live file name (models/<key>--<version>.glb); 'legacy' for files from before the pipeline."""
    if not url:
        return None
    name = unquote(url.split('?')[0].rsplit('/', 1)[-1])
    return name.rsplit('--', 1)[1].removesuffix('.glb') if '--' in name else 'legacy'


def _in(rows: list[str]) -> str:
    return ','.join(f'"{r}"' for r in rows)


def rows() -> list[dict]:
    sys.path.insert(0, str(ROOT))
    from catalog import CATALOG
    slugs = sorted({e['gri'] for e in CATALOG})
    robots = {r['slug']: r for r in state.rest('GET', f'robots?select=id,slug,status&slug=in.({_in(slugs)})')}
    by_id = {r['id']: r for r in robots.values()}
    live = {}
    for r in state.rest('GET', 'robot_models?select=robot_id,glb_url,status,meta->>front_url,meta->>preview_url&limit=2000'):
        if r['robot_id'] in by_id:
            live[by_id[r['robot_id']]['slug']] = r
    for r in state.rest('GET', 'model_assets?select=key,glb_url,status,meta->>front_url,meta->>preview_url&limit=2000'):
        live[r['key']] = r
    stages = {r['key']: r for r in state.rest('GET', 'asset_states?select=key,stage,version,reason&limit=2000')}
    out = []
    for e in CATALOG:
        key = e.get('asset') or e['gri']
        mf = ROOT / 'robots' / key / 'manifest.json'
        m = json.loads(mf.read_text()) if mf.exists() else {}
        prov, lic = m.get('provenance') or {}, m.get('license_info') or {}
        v = state.version(key) if (ROOT / 'robots' / key / 'model.glb').exists() else None
        vis = gates.latest(key, 'visual', v) if v else None
        evi = gates.latest(key, 'evidence', v, gates.basis_of(key)) if v else None
        lv, st = live.get(key), stages.get(key, {})
        live_v = _live(lv['glb_url']) if lv and lv.get('status') == 'published' else None
        out.append({
            'key': key,
            'robot': e['gri'],
            'kind': 'assembly' if e.get('asset') else 'model',
            'listing': (robots.get(e['gri']) or {}).get('status'),
            'variant': m.get('variant') or e.get('variant'),
            'options': m.get('options') or [],
            'source': {'repository': prov.get('repository'), 'commit': prov.get('commit'), 'file': prov.get('file'),
                       'format': prov.get('format'), 'origin': e.get('origin')},
            'licence': {'spdx': lic.get('spdx'), 'status': lic.get('status')},
            'build': {'version': v, 'checks': (m.get('verification') or {}).get('status'),
                      'faces': m.get('faces'), 'bytes': m.get('bytes'), 'joints': len(m.get('joints') or [])},
            'reviews': {'visual': vis and {'verdict': vis['result'].get('verdict'), 'model': vis.get('model')},
                        'evidence': evi and {'verdict': evi['result'].get('verdict'), 'model': evi.get('model'),
                                             'same_file': evi.get('version') == v}},
            'stage': st.get('stage'),
            'reason': (st.get('reason') or '')[:200] or None,
            'live': {'version': live_v, 'current': live_v == v,
                     'preview': bool(lv and lv.get('preview_url')), 'front': bool(lv and lv.get('front_url'))}
                    if live_v else None,
        })
    return out


def totals(rs: list[dict]) -> dict:
    live = [r for r in rs if r['live']]
    return {
        'catalog_entries': len(rs),
        'robots_in_catalog': len({r['robot'] for r in rs}),
        'base_models': sum(r['kind'] == 'model' for r in rs),
        'assemblies': sum(r['kind'] == 'assembly' for r in rs),
        'live_packages': len(live),
        'live_robots': len({r['robot'] for r in live}),
        'live_current_version': sum(r['live']['current'] for r in live),
        'live_older_version': sum(not r['live']['current'] for r in live),
        'live_legacy_files': sum(r['live']['version'] == 'legacy' for r in live),
        'live_without_front': sum(not r['live']['front'] for r in live),
        'live_without_preview': sum(not r['live']['preview'] for r in live),
        'stages': dict(Counter(r['stage'] or 'none' for r in rs)),
        'licences': dict(Counter(r['licence']['spdx'] or 'none' for r in rs)),
        'origins': dict(Counter(r['source']['origin'] or 'unknown' for r in rs)),
        'repositories': len({r['source']['repository'] for r in rs if r['source']['repository']}),
    }


def markdown(rs: list[dict], t: dict, at: str) -> str:
    lines = [f'# Library status ({at})', '',
             'Generated by `python -m gri_models.registry` from the catalog, the built packages, the review',
             'records and the live site database. Do not edit by hand.', '',
             '| Figure | Count |', '|---|---|']
    for k in ('catalog_entries', 'robots_in_catalog', 'base_models', 'assemblies', 'repositories', 'live_packages',
              'live_robots', 'live_current_version', 'live_older_version', 'live_legacy_files',
              'live_without_front', 'live_without_preview'):
        lines.append(f'| {k.replace("_", " ")} | {t[k]} |')
    lines += ['', 'Pipeline stages: ' + ', '.join(f'{k} {v}' for k, v in sorted(t['stages'].items())), '',
              '## Not live, or live on an older version', '',
              '| Package | Listing | Stage | Live version | Reason |', '|---|---|---|---|---|']
    for r in rs:
        if not r['live'] or not r['live']['current']:
            lv = r['live']['version'] if r['live'] else '-'
            lines.append(f"| {r['key']} | {r['listing']} | {r['stage']} | {lv} | {(r['reason'] or '').replace('|', '/')[:120]} |")
    lines += ['', '## All packages', '',
              '| Package | Kind | Variant | Source | Licence | Visual | Evidence | Stage | Live |', '|---|---|---|---|---|---|---|---|---|']
    for r in rs:
        s = r['source']
        src = f"{s['repository'] or ''} @ {(s['commit'] or '')[:7]}"
        vis = (r['reviews']['visual'] or {}).get('verdict', '-')
        evi = (r['reviews']['evidence'] or {}).get('verdict', '-')
        live = ('current' if r['live']['current'] else r['live']['version']) if r['live'] else '-'
        lines.append(f"| {r['key']} | {r['kind']} | {(r['variant'] or '').replace('|', '/')} | {src} | "
                     f"{r['licence']['spdx']} | {vis} | {evi} | {r['stage']} | {live} |")
    return '\n'.join(lines) + '\n'


def main() -> None:
    rs = rows()
    t = totals(rs)
    at = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
    OUT.mkdir(exist_ok=True)
    (OUT / 'status.json').write_text(json.dumps({'generated': at, 'totals': t, 'packages': rs}, indent=1, ensure_ascii=False))
    (OUT / 'STATUS.md').write_text(markdown(rs, t, at))
    from . import readmes  # the per-package GitHub pages show the live version, so refresh them too
    readmes.main()
    print(json.dumps(t, indent=1))


if __name__ == '__main__':
    main()

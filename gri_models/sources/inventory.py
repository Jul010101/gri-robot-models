"""Model discovery: match open robot descriptions to robots in the GRI database.

Usage: .venv/bin/python -m gri_models.sources.inventory
Writes registry/inventory.json (every candidate with its match, licence status and formats) and
prints a coverage summary. Matching is a proposal only: a model enters catalog.py after a human
(or the agent) confirms it is the same robot and hardware generation.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from robot_descriptions._descriptions import DESCRIPTIONS

from ..policy import license_status
from . import gri_db

ROOT = Path(__file__).resolve().parents[2]
MEN = ROOT.parent / 'menagerie'
STOP = {'robotics', 'robot', 'robots', 'inc', 'ltd', 'co', 'technology', 'technologies', 'gmbh', 'ag',
        'the', 'corporation', 'corp', 'dynamics', 'systems', 'lab', 'labs', 'university', 'of', 'and', '&', 'sa', 'llc'}


def norm(s: str) -> str:
    return re.sub(r'[^a-z0-9]', '', (s or '').lower())


def toks(s: str) -> set[str]:
    return {t for t in re.split(r'[^a-z0-9]+', (s or '').lower()) if t and t not in STOP and len(t) > 1}


def menagerie_folders() -> list[str]:
    out = subprocess.run(['git', 'ls-tree', '-d', '--name-only', 'origin/main'], cwd=MEN,
                         capture_output=True, text=True).stdout.split()
    return [f for f in out if not f.startswith('.') and f not in ('assets', 'python', 'test')]


def candidates() -> list[dict]:
    rows = []
    for name, d in DESCRIPTIONS.items():
        rows.append({'id': f'rd:{name}', 'source': 'robot_descriptions', 'robot': d.robot, 'maker': d.maker or '',
                     'formats': sorted(f.name.lower() for f in d.formats), 'tags': sorted(d.tags),
                     'repository': d.repository, 'license': d.license_spdx, 'dof': d.dof})
    return rows


def model_keys(r: dict) -> set[str]:
    keys = {norm(r['name_en']), norm(r.get('model_family') or '')}
    brand = norm(r['company'])
    for k in list(keys):
        if brand and k.startswith(brand) and len(k) > len(brand) + 1:
            keys.add(k[len(brand):])
    return {k for k in keys if len(k) >= 2}


def match(c: dict, robots: list[dict]) -> list[dict]:
    mk = toks(c['maker'])
    rk = norm(re.sub(r'\(.*?\)', '', c['robot']))
    out = []
    for r in robots:
        ctoks = toks(r['company']) | toks(r.get('company_short') or '')
        maker_ok = bool(mk & ctoks) if mk else False
        keys = model_keys(r)
        if rk in keys:
            score = 3 if maker_ok else 1
        elif maker_ok and any(len(k) >= 3 and (k in rk or rk in k) for k in keys):
            score = 2
        else:
            continue
        out.append({'slug': r['slug'], 'name': r['name_en'], 'company': r['company'], 'category': r['category_slug'],
                    'status': r['status'], 'score': score})
    return sorted(out, key=lambda x: -x['score'])[:3]


def main():
    robots = gri_db.robots()
    cands = candidates()
    have_mj = {c['id'][3:-len('_mj_description')] for c in cands if c['id'].endswith('_mj_description')}
    for f in menagerie_folders():
        short = f.split('_', 1)[-1]
        if not any(short.startswith(h) or h.startswith(short) for h in have_mj):
            cands.append({'id': f'menagerie:{f}', 'source': 'menagerie', 'robot': f.replace('_', ' '),
                          'maker': f.split('_')[0], 'formats': ['mjcf'], 'tags': [], 'repository': 'mujoco_menagerie',
                          'license': None, 'dof': None})
    for c in cands:
        c['license_status'] = license_status(c['license'])
        c['matches'] = match(c, robots)
    built = {p.name for p in (ROOT / 'robots').iterdir() if (p / 'manifest.json').exists()}
    reg = ROOT / 'registry'
    reg.mkdir(exist_ok=True)
    (reg / 'inventory.json').write_text(json.dumps({'gri_robots': len(robots), 'candidates': cands}, indent=1))
    strong = [c for c in cands if c['matches'] and c['matches'][0]['score'] >= 2]
    slugs = {c['matches'][0]['slug'] for c in strong}
    print(f'{len(cands)} candidate descriptions, {len(robots)} GRI robots')
    print(f'{len(strong)} candidates match {len(slugs)} GRI robots ({len(slugs & built)} already built)')
    for c in sorted(strong, key=lambda c: c['matches'][0]['slug']):
        m = c['matches'][0]
        print(f"  {m['slug']:<40} <- {c['id']:<38} {','.join(c['formats']):<9} {c['license'] or '?':<14} {c['license_status']:<11} {m['status']}")


if __name__ == '__main__':
    main()

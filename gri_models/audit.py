"""Listing check: compare each GRI listing with the maker's own 3D model of the same robot.

  python -m gri_models.audit          writes registry/audit.json and registry/AUDIT.md

The model files are independent evidence about the listing. Where they disagree, either the listing holds a
wrong figure (a value copied from a sister model, a vertical reach stored as reach, an arm DoF stored as
the robot's DoF) or the model is a different variant than the one listed. Every flag needs a person or
reviewer to open the maker page before anything is changed; this tool only finds the places to look.

Checks (only where both sides exist):
  height     humanoids, quadrupeds, mobile manipulators: model height vs height_cm (outside 0.88-1.12)
  joints     arms: revolute arm joints in the model (gripper joints and coupled joints left out) vs dof
  reach      arms: listing reach_mm outside the range the model's joint chain allows (wrist point 0.9x
             to flange 1.12x, horizontal distance from the first joint axis with the joints moved within their limits)
  photo      what the independent visual reviewer wrote about GRI's own listing photo
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

import numpy as np

from .review import gates
from .sources.gri_db import rest_all

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'registry'
ARMS = {'cobot', 'industrial-arm'}
TALL = {'humanoid', 'quadruped', 'mobile-manipulator'}
TOOL = {'gripper', 'hand', 'fingers', 'thumb', 'palm'}
FIELDS = ('height_cm', 'dof', 'dof_total', 'reach_mm', 'weight_kg')


def specs() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for r in rest_all('robot_specs?is_current=eq.true&field_key=in.(' + ','.join(FIELDS) + ')'
                      '&select=field_key,value_num,value_max,unit,source_quote,robots!inner(slug,status)'):
        if r['robots']['status'] != 'published' or r['value_num'] is None:
            continue
        out.setdefault(r['robots']['slug'], {})[r['field_key']] = r
    return out


def _rot(p: np.ndarray, o: np.ndarray, w: np.ndarray, t: np.ndarray) -> np.ndarray:
    """Rotate points p (n,3) about the axis through o with unit direction w by angles t (n,)."""
    v = p - o
    c, s = np.cos(t)[:, None], np.sin(t)[:, None]
    return o + v * c + np.cross(w, v) * s + w * (v @ w)[:, None] * (1 - c)


def rest_values(e: dict) -> dict[str, float]:
    """Joint values of the pose the package was built in (keyframe, ros2_control home or catalog cfg).

    Manifest joint limits count from the joint's zero, while origins and axes are given in the built pose,
    so the limits must be shifted by these values."""
    from .build import initial_pose
    from .sources.resolve import resolve
    opts = e.get('opts') or {}
    cfg, out = opts.get('cfg'), {}
    res = resolve(e['src'])
    if res.fmt == 'mjcf':
        import mujoco
        mm = mujoco.MjModel.from_xml_path(str(res.path))
        k = opts.get('keyframe', 0)
        q = mm.key_qpos[k] if k is not None and mm.nkey > k else mm.qpos0
        for j in range(mm.njnt):
            out[mujoco.mj_id2name(mm, mujoco.mjtObj.mjOBJ_JOINT, j)] = float(q[mm.jnt_qposadr[j]])
    elif cfg == 'ros2_control':
        built = ROOT / 'cache' / 'xacro' / f"{e.get('asset') or e['gri']}.urdf"
        out = initial_pose(built if built.exists() else res.path)
    if isinstance(cfg, dict):
        out.update(cfg)
    return out


def arm_chain(m: dict, samples: int = 40000, rest: dict | None = None) -> dict | None:
    """Horizontal reach of an arm from the first joint axis, found by moving its joints within their limits.

    Joint origins and axes are given in the rest pose, so a point is moved joint by joint from the last to
    the first (product of exponentials). 'wrist' is the second-to-last arm joint (the wrist point of a
    six-axis arm), 'flange' the centre of the flange link."""
    part = {b['node']: b['part'] for b in m['bodies']}
    js = [j for j in m['joints'] if j['type'] in ('revolute', 'continuous') and not j.get('mimic')
          and part.get(j['child']) not in TOOL]
    if len(js) < 4:
        return None
    js.sort(key=lambda j: j['depth'])
    rng = np.random.default_rng(0)
    o = [np.array(j['origin'], float) for j in js]
    w = [np.array(j['axis'], float) / (np.linalg.norm(j['axis']) or 1) for j in js]
    rest = rest or {}
    lim = np.array([np.array(j['limit'] if j.get('limit') else (-np.pi, np.pi)) - rest.get(j['name'], 0.0)
                    for j in js], float)
    flange = [b for b in m['bodies'] if b['part'] == 'flange'] or [m['bodies'][-1]]

    def reach(p, upto, th):
        q = np.repeat(p[None], len(th), 0)
        for k in range(upto - 1, 0, -1):          # the first joint turns around its own axis: no reach change
            q = _rot(q, o[k], w[k], th[:, k])
        d = q - o[0]
        return np.linalg.norm(d - np.outer(d @ w[0], w[0]), axis=1)

    out = {}
    for name, p, upto in (('wrist', o[-2], len(js) - 2), ('flange', np.array(flange[-1]['c'], float), len(js))):
        # joint values on a grid that includes both limits and zero (stretched poses sit at limits),
        # then a local search around the best poses
        grid = [np.unique(np.r_[np.linspace(lo, hi, 9), np.clip(0, lo, hi)]) for lo, hi in lim]
        th = np.stack([rng.choice(g, samples) for g in grid], 1)
        for sigma in (0.3, 0.1, 0.03, 0.01):
            r = reach(p, upto, th)
            best = th[np.argsort(r)[-64:]]
            th = np.clip(np.repeat(best, samples // 64, 0) + rng.normal(0, sigma, (samples // 64 * 64, len(js))),
                         lim[:, 0], lim[:, 1])
            th = np.r_[best, th]
        out[name] = float(reach(p, upto, th).max())
    return {'joints': len(js), 'wrist_m': round(out['wrist'], 3), 'flange_m': round(out['flange'], 3)}


def photo_notes(key: str) -> list[str]:
    rec = gates.latest(key, 'visual')
    if not rec:
        return []
    res = rec.get('result') or {}
    texts = [res.get('summary') or '']
    texts += [(c or {}).get('note') or '' for c in (res.get('criteria') or {}).values()]
    texts += [d.get('issue') or '' for d in res.get('defects') or []]
    out = []
    for t in texts:
        for s in re.split(r'(?<=[.;])\s+', t):
            if not re.search(r'\b(GRI|listing)\b.{0,40}\b(photo|image)\b|01-photo', s, re.I):
                continue
            if re.search(r'different (robot|product|design|model|parallel|delta|machine|arm|series|generation|variant)'
                         r'|not used (to establish |for )?identity|wrong product|another (robot|product|model)'
                         r'|does not (show|match|depict)|unrelated|is not (a|an|the) ', s, re.I):
                out.append(s.strip())
    return list(dict.fromkeys(out))[:3]


def run() -> list[dict]:
    sys.path.insert(0, str(ROOT))
    from catalog import CATALOG
    status = {p['key']: p for p in json.loads((OUT / 'status.json').read_text())['packages']}
    sp = specs()
    rows = []
    for e in CATALOG:
        if e.get('asset'):
            continue
        key = e['gri']
        mf = ROOT / 'robots' / key / 'manifest.json'
        st = status.get(key) or {}
        if not mf.exists() or not (st.get('live') or {}).get('version'):
            continue
        m = json.loads(mf.read_text())
        s = sp.get(key, {})
        flags = []
        if m['category'] in TALL and 'height_cm' in s:
            want = s['height_cm']['value_num'] / 100
            r = m['height_m'] / want
            if not 0.88 <= r <= 1.12:
                flags.append({'check': 'height', 'listing': f"{s['height_cm']['value_num']:g} cm",
                              'model': f"{m['height_m']:.2f} m", 'ratio': round(r, 2),
                              'quote': s['height_cm'].get('source_quote')})
        if m['category'] in ARMS:
            ch = arm_chain(m, rest=rest_values(e))
            dof = s.get('dof') or s.get('dof_total')
            if ch and dof and dof.get('value_max') is None and int(dof['value_num']) != ch['joints']:
                flags.append({'check': 'joints', 'listing': f"{dof['value_num']:g}", 'model': ch['joints'],
                              'quote': dof.get('source_quote')})
            if ch and 'reach_mm' in s and s['reach_mm'].get('value_max') is None:
                want = s['reach_mm']['value_num'] / 1000
                if not ch["wrist_m"] * 0.9 <= want <= ch["flange_m"] * 1.12:
                    flags.append({'check': 'reach', 'listing': f"{s['reach_mm']['value_num']:g} mm",
                                  'model': f"{ch['wrist_m'] * 1000:.0f}-{ch['flange_m'] * 1000:.0f} mm",
                                  'quote': s['reach_mm'].get('source_quote')})
        notes = photo_notes(key)
        if notes:
            flags.append({'check': 'photo', 'listing': 'GRI photo', 'model': 'reviewer', 'quote': ' | '.join(notes)})
        rows.append({'key': key, 'category': m['category'], 'variant': m['variant'], 'flags': flags})
    return rows


def main() -> None:
    rows = run()
    flagged = [r for r in rows if r['flags']]
    (OUT / 'audit.json').write_text(json.dumps({'checked': len(rows), 'flagged': flagged}, indent=1, ensure_ascii=False))
    lines = ['# Listing check against the 3D models', '',
             f'{len(rows)} live models checked, {len(flagged)} listings flagged. A flag is a place to look, '
             'not a verdict: open the maker page before changing anything.', '',
             '| Listing | Check | Listing says | Model says | Listing quote / reviewer note |', '|---|---|---|---|---|']
    for r in flagged:
        for f in r['flags']:
            q = (f.get('quote') or '').replace('|', '/').replace('\n', ' ')[:160]
            lines.append(f"| {r['key']} | {f['check']} | {f['listing']} | {f['model']} | {q} |")
    (OUT / 'AUDIT.md').write_text('\n'.join(lines) + '\n')
    from collections import Counter
    print(len(rows), 'checked;', len(flagged), 'flagged;', dict(Counter(f['check'] for r in flagged for f in r['flags'])))


if __name__ == '__main__':
    main()

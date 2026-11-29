"""Read/write access to the GRI database through the existing pipeline helpers (../pipeline/gri_common.py)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'pipeline'))
from gri_common import KEY, URL, rest, rest_all, upsert  # noqa: E402,F401


def robots() -> list[dict]:
    comp = {c['id']: c for c in rest_all('companies?select=id,name_en,short_name,status')}
    rows = rest_all('robots?select=id,slug,name_en,model_family,category_slug,status,company_id&status=neq.archived')
    for r in rows:
        c = comp.get(r['company_id'], {})
        r['company'], r['company_short'] = c.get('name_en', ''), c.get('short_name', '')
    return rows


def robot_by_slug(slug: str) -> dict | None:
    rows = rest('GET', f'robots?select=id,slug,name_en,category_slug,status&slug=eq.{slug}')
    return rows[0] if rows else None


def height_spec(robot_id: str) -> float | None:
    """Height in metres from the GRI specs, used to sanity-check model scale."""
    rows = rest('GET', f'robot_specs?select=field_key,value_num,unit&robot_id=eq.{robot_id}&field_key=eq.height_cm')
    v = next((r['value_num'] for r in rows if r.get('value_num')), None)
    return v / 100 if v else None

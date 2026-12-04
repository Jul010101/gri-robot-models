"""Offline tests for static display settings: an explicit explode=0 must stop advertising the
exploded view (its displacement vectors are all zero), and the motion-filter note must only state
that the package's filter excluded the joints, never a mechanical cause. Run: .venv/bin/python -m pytest -q"""
from __future__ import annotations

import textwrap
from pathlib import Path

import pytest
import trimesh

from gri_models import build

# force two part groups on a simple robot (like the multipart static catalog entries)
PARTS = {r'^wheel$': 'wheel', r'.*': 'body'}


def _robot(tmp_path: Path) -> Path:
    for n in ('base', 'arm', 'wheel'):
        trimesh.creation.box(extents=[0.05, 0.05, 0.2]).export(tmp_path / f'{n}.stl')
    u = tmp_path / 'robot.urdf'
    u.write_text(textwrap.dedent('''\
        <?xml version="1.0"?><robot name="r">
          <link name="base"><visual><geometry><mesh filename="base.stl"/></geometry></visual></link>
          <link name="arm"><visual><geometry><mesh filename="arm.stl"/></geometry></visual></link>
          <link name="wheel"><visual><geometry><mesh filename="wheel.stl"/></geometry></visual></link>
          <joint name="j1" type="revolute"><parent link="base"/><child link="arm"/><origin xyz="0 0 0.2"/>
            <axis xyz="0 1 0"/><limit lower="-1" upper="1" effort="1" velocity="1"/></joint>
          <joint name="j2" type="revolute"><parent link="arm"/><child link="wheel"/><origin xyz="0 0 0.2"/>
            <axis xyz="0 1 0"/><limit lower="-1" upper="1" effort="1" velocity="1"/></joint>
        </robot>'''))
    return u


def _build(tmp_path: Path, monkeypatch, **opts):
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')
    return build.build(dict(gri='t-static', cat='service', src=f'file:{_robot(tmp_path)}', variant='t', author='t',
                            origin='lab', license='MIT', opts=dict(parts=PARTS, **opts)), render=False)


def _max_ex(m: dict) -> float:
    return max(sum(c * c for c in b['ex']) ** 0.5 for b in m['bodies'])


def test_default_build_keeps_explode_parts_and_joints(tmp_path, monkeypatch):
    m = _build(tmp_path, monkeypatch)
    assert m['modes'] == ['orbit', 'explode', 'parts', 'joints']
    assert [j['name'] for j in m['joints']] == ['j1', 'j2']
    assert {p['part'] for p in m['parts']} == {'body', 'wheel'}
    assert _max_ex(m) > 0  # the explode vectors carry real displacement
    assert not [n for n in m['provenance']['import_notes'] if n.startswith('motion:')]


def test_positive_explode_keeps_mode_and_scales_displacement(tmp_path, monkeypatch):
    m = _build(tmp_path, monkeypatch)
    m2 = _build(tmp_path, monkeypatch, explode=2.0)
    assert m2['modes'] == m['modes'] and 'explode' in m2['modes']
    assert _max_ex(m2) == pytest.approx(2 * _max_ex(m), rel=1e-3)


@pytest.mark.parametrize('zero', [0, 0.0])
def test_zero_explode_disables_mode_with_zero_displacement(tmp_path, monkeypatch, zero):
    m0 = _build(tmp_path, monkeypatch)
    m = _build(tmp_path, monkeypatch, explode=zero)
    assert 'explode' not in m['modes']
    assert m['modes'] == ['orbit', 'parts', 'joints']  # the other modes are untouched
    assert all(b['ex'] == [0, 0, 0] for b in m['bodies'])
    # the display setting does not touch geometry, part groups or joints
    assert [b['name'] for b in m['bodies']] == [b['name'] for b in m0['bodies']]
    assert m['parts'] == m0['parts']
    assert m['joints'] == m0['joints']


def test_static_entry_disables_explode_and_joints(tmp_path, monkeypatch):
    # the catalog's static pattern: motion=r'(?!)', explode=0, internals=False
    m = _build(tmp_path, monkeypatch, motion=r'(?!)', explode=0, internals=False)
    assert m['modes'] == ['orbit', 'parts']
    assert m['joints'] == []
    assert all(b['ex'] == [0, 0, 0] for b in m['bodies'])
    notes = [n for n in m['provenance']['import_notes'] if n.startswith('motion:')]
    assert len(notes) == 1 and notes[0].startswith('motion: 2 joints are excluded')


def test_motion_filter_note_does_not_claim_a_mechanical_cause(tmp_path, monkeypatch):
    m = _build(tmp_path, monkeypatch, motion=r'^j1$')
    assert [j['name'] for j in m['joints']] == ['j1']
    notes = [n for n in m['provenance']['import_notes'] if n.startswith('motion:')]
    assert len(notes) == 1
    assert notes[0].startswith('motion: 1 joints are excluded')
    assert 'j2' in notes[0]
    assert 'closed linkage' not in notes[0]
    # remaining modes unchanged: one joint still animates, explode is at its default
    assert m['modes'] == ['orbit', 'explode', 'parts', 'joints']

"""Mimic offsets must affect imported geometry and survive virtual-driver pruning."""
from types import SimpleNamespace

import numpy as np
import pytest

from gri_models import build
from gri_models.importers import urdf


@pytest.fixture
def chain(tmp_path):
    links = '<link name="base"/>'
    joints = ''
    # Sibling links deliberately give the driver no visual descendants.
    for name, mimic, visual in [
        ('driver', '', False),
        ('middle', '<mimic joint="driver" multiplier="2" offset="0.3"/>', False),
        ('tip', '<mimic joint="middle" multiplier="-0.5" offset="0.7"/>', True),
        ('unused', '', False),
    ]:
        geometry = ('<visual><origin xyz="1 0 0"/><geometry>'
                    '<box size="0.1 0.2 0.3"/></geometry></visual>') if visual else ''
        links += f'<link name="{name}_link">{geometry}</link>'
        joints += (f'<joint name="{name}" type="revolute"><parent link="base"/>'
                   f'<child link="{name}_link"/><axis xyz="0 0 1"/>'
                   f'<limit lower="-2" upper="2" effort="1" velocity="1"/>{mimic}</joint>')
    path = tmp_path / 'chain.urdf'
    path.write_text(f'<robot name="chain">{links}{joints}</robot>')
    return path


@pytest.mark.parametrize('q', [None, 0.2])
def test_flattened_geometry_and_offsets(chain, q):
    original = chain.read_bytes()
    ir = urdf.load(chain, cfg=None if q is None else {'driver': q})
    tip = next(b for b in ir.bodies if b.name == 'tip_link')
    angle = -(q or 0) + 0.55  # -0.5 * (2*q + 0.3) + 0.7
    assert tip.pieces[0].v.mean(0) == pytest.approx([np.cos(angle), np.sin(angle), 0])
    mimic = next(j for j in ir.joints if j.name == 'tip').mimic
    assert mimic[0] == 'driver'
    assert mimic[1:] == pytest.approx((-1, 0.55))
    assert any('mimic chains flattened' in note for note in ir.notes)
    assert chain.read_bytes() == original


@pytest.mark.parametrize('leader, message', [('tip', 'cyclic mimic'), ('absent', 'mimic leader missing')])
def test_invalid_mimic_chain_fails(chain, leader, message):
    chain.write_text(chain.read_text().replace('joint="driver"', f'joint="{leader}"'))
    with pytest.raises(ValueError, match=message):
        urdf.load(chain)


@pytest.mark.parametrize('motion, expected', [
    (None, {'driver', 'tip'}),
    ('middle|tip|unused', set()),
    ('driver|middle|unused', set()),
])
def test_build_retains_only_required_virtual_drivers(chain, tmp_path, monkeypatch, motion, expected):
    res = SimpleNamespace(path=chain, fmt='urdf', mesh_dir=None, repo_dir=tmp_path,
                          repo_url='https://github.com/test/chain', page_url='https://example.com',
                          commit='test', license_file=None, license_text='')
    monkeypatch.setattr(build, 'resolve', lambda src: res)
    monkeypatch.setattr(build, 'spdx_of', lambda *args: 'MIT')
    monkeypatch.setattr(build, 'gri_height', lambda slug: None)
    monkeypatch.setattr(build, 'ROOT', tmp_path)
    monkeypatch.setattr(build, 'ROBOTS', tmp_path / 'robots')

    def export(meshes, nodes, raw, out, *args):
        out.write_bytes(b'test')
        return 12

    monkeypatch.setattr(build.export, 'write_glb', export)
    monkeypatch.setattr(build.validate, 'run', lambda *args: {})
    manifest = build.build(dict(gri='fixture', cat='cobot', src='fixture',
                               opts={'motion': motion}), render=False)
    joints = {j['name']: j for j in manifest['joints']}
    assert set(joints) == expected
    if expected:
        assert joints['driver']['moves'] == []
        assert joints['driver']['child'] is None
        assert joints['tip']['moves']
        assert joints['tip']['mimic']['joint'] == 'driver'


def test_excluded_leader_removes_transitive_mimics():
    # Also covers importers whose IR may still contain unflattened chains.
    joints = [
        {'name': 'tip', 'moves': ['n1'], 'mimic': {'joint': 'middle'}},
        {'name': 'middle', 'moves': [], 'mimic': {'joint': 'excluded'}},
        {'name': 'unused', 'moves': []},
        {'name': 'independent', 'moves': ['n2']},
    ]
    assert [j['name'] for j in build._retained_joints(joints)] == ['independent']

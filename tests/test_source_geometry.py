import copy
import json
import struct

import pytest

from gri_models.review import source_geometry as g


def stl(values=None, attribute=32769):
    values = values or [-0.0, 0., 1., 0., 0., 0., 1., 0., 0., 0., 1., 0.]
    return b'solid binary'.ljust(80, b'\xff') + struct.pack('<I', 1) + g.RECORD.pack(*values, attribute)


def test_lossless_geometry():
    raw = stl()
    text = g.projection(raw)
    assert b'-0.0' in text and b'32769' in text
    assert g.restore(text) == raw
    assert g.projection(raw) == text


@pytest.mark.parametrize('raw', [
    b'', stl()[:-1], stl() + b'x', stl()[:80] + struct.pack('<I', 2) + stl()[84:],
    stl([float('nan')] + [0.] * 11), stl([float('inf')] + [0.] * 11),
])
def test_bad_stl(raw):
    with pytest.raises(ValueError):
        g.projection(raw)


def test_limits(monkeypatch):
    monkeypatch.setattr(g, 'MAX_TRIANGLES', 0)
    with pytest.raises(ValueError, match='limit'):
        g.projection(stl())
    monkeypatch.setattr(g, 'MAX_TRIANGLES', 1)
    monkeypatch.setattr(g, 'MAX_PROJECTION', 10)
    with pytest.raises(ValueError, match='limit'):
        g.projection(stl())


URDF = b'''<robot name="test"><link name="body">
<visual><geometry><mesh filename="../meshes/body.STL"/></geometry></visual>
<collision><geometry><mesh filename="../meshes/body.STL" scale="1 2 3"/></geometry></collision>
</link></robot>'''
SELECTED = 'upstream/model/urdf/robot.urdf'
MESH = 'upstream/model/meshes/body.STL'


def test_reference_occurrences_collision_and_parent_paths():
    refs = g.trace(URDF, SELECTED, {SELECTED, MESH})
    assert len(refs) == 2
    assert refs[1]['use'] == 'collision' and refs[1]['scale'] == '1 2 3'
    assert {r['archive_path'] for r in refs} == {MESH}


@pytest.mark.parametrize('xml', [
    URDF.replace(b'../meshes/body.STL', b'../../../../escape.STL'),
    URDF.replace(b'../meshes/body.STL', b'/host/body.STL'),
    URDF.replace(b'../meshes/body.STL', b'package://body.STL'),
    URDF.replace(b'../meshes/body.STL', b'file:///body.STL'),
    URDF.replace(b'../meshes/body.STL', b'missing.STL'),
    URDF.replace(b'</robot>', b'<include filename="x"/></robot>'),
    URDF.replace(b'</robot>', b'<material name="x"><texture filename="x"/></material></robot>'),
    b'<!DOCTYPE robot [<!ENTITY x SYSTEM "file:///etc/passwd">]>' + URDF,
    URDF.replace(b'</robot>', b'<gazebo/></robot>'),
    URDF.replace(b'1 2 3', b'1 nan 3'),
    URDF.replace(b'1 2 3', b'1 2'),
])
def test_unsupported_or_unresolved(xml):
    with pytest.raises(ValueError):
        g.trace(xml, SELECTED, {SELECTED, MESH})


def packet(tmp_path, monkeypatch, upstream_available=True):
    originals = {SELECTED: URDF, MESH: stl(), 'upstream/LICENSE': b'GPL'}
    rows = []
    for i, (name, data) in enumerate(originals.items()):
        file = f'{i}.txt'
        (tmp_path / file).write_bytes(data)
        rows.append({'archive_path': name, 'file': file, 'bytes': len(data), 'sha256': g.sha(data)})
    metadata = {'sha256': 'a' * 64, 'upstream_file': 'model/urdf/robot.urdf',
                'upstream_commit': 'b' * 40}
    source = {'metadata': metadata, 'members': rows, 'inventory': 'inventory.json'}
    (tmp_path / 'inventory.json').write_bytes(g.encoded({'archive': metadata, 'members': rows}))
    monkeypatch.setattr(g, 'upstream_bytes', lambda repo, commit, name:
                        originals['upstream/' + name] if upstream_available else None)
    source['geometry'] = g.prepare(tmp_path, source, 'https://example.org/repo', tmp_path / 'cache')
    assert source['geometry']['status'] == ('verified' if upstream_available else 'unverified')
    return source


def test_complete_packet_recomputed(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch)
    assert source['geometry']['references'] == 2 and source['geometry']['meshes'] == 1
    closure = (tmp_path / source['geometry']['file']).read_text()
    assert len(closure.splitlines()) > 20
    assert max(map(len, closure.splitlines())) < 2000  # reader truncates long lines
    g.verify(tmp_path, source, tmp_path / 'cache')
    assert g.prepare(tmp_path, source, 'https://example.org/repo', tmp_path / 'cache') == source['geometry']


@pytest.mark.parametrize('target', ['original', 'projection', 'report', 'inventory', 'schema'])
def test_tampering_fails(tmp_path, monkeypatch, target):
    source = packet(tmp_path, monkeypatch)
    report = json.loads((tmp_path / source['geometry']['file']).read_bytes())
    paths = {'original': '1.txt', 'projection': report['meshes'][0]['projection'],
             'report': source['geometry']['file'], 'inventory': source['inventory']}
    if target == 'schema':
        source['geometry']['schema'] = -1
    else:
        (tmp_path / paths[target]).write_bytes(b'changed')
    with pytest.raises((ValueError, KeyError)):
        g.verify(tmp_path, source, tmp_path / 'cache')


def test_unavailable_upstream_never_verified(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch)
    monkeypatch.setattr(g, 'upstream_bytes', lambda *a: None)
    result = g.prepare(tmp_path, source, 'https://example.org/repo', tmp_path / 'cache')
    assert result['status'] == 'unverified'
    with pytest.raises(ValueError):
        g.verify(tmp_path, source, tmp_path / 'cache')


def test_changed_upstream_rejected(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch)
    monkeypatch.setattr(g, 'upstream_bytes', lambda *a: b'wrong')
    with pytest.raises(ValueError, match='upstream bytes differ'):
        g.verify(tmp_path, source, tmp_path / 'cache')


def test_duplicates_and_path_escape(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch)
    source['members'].append(copy.deepcopy(source['members'][0]))
    (tmp_path / 'inventory.json').write_bytes(g.encoded({'archive': source['metadata'], 'members': source['members']}))
    with pytest.raises(ValueError, match='duplicate'):
        g.verify(tmp_path, source, tmp_path / 'cache')
    with pytest.raises(ValueError, match='unsafe'):
        g.safe_file(tmp_path, '../outside', 100)


def test_symlink_and_aggregate_limits(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch)
    (tmp_path / 'link').symlink_to(tmp_path / '1.txt')
    with pytest.raises(ValueError, match='symlink'):
        g.safe_file(tmp_path, 'link', 1000)
    monkeypatch.setattr(g, 'MAX_TOTAL_TRIANGLES', 0)
    with pytest.raises(ValueError, match='total triangle limit'):
        g.verify(tmp_path, source, tmp_path / 'cache')


def test_derived_outputs_cannot_follow_symlinks_or_replace_evidence(tmp_path):
    (tmp_path / 'elsewhere').mkdir()
    (tmp_path / 'link').symlink_to(tmp_path / 'elsewhere')
    with pytest.raises(ValueError, match='symlink'):
        g.save(tmp_path, 'link/projection', b'data')
    g.save(tmp_path, 'derived/file', b'first')
    with pytest.raises(ValueError, match='changed'):
        g.save(tmp_path, 'derived/file', b'other')


def test_xml_size_and_non_stl_fail_closed(monkeypatch):
    xml = URDF.replace(b'body.STL', b'body.obj')
    with pytest.raises(ValueError, match='unsupported mesh format'):
        g.trace(xml, SELECTED, {MESH.replace('.STL', '.obj')})
    monkeypatch.setattr(g, 'MAX_XML', 4)
    with pytest.raises(ValueError, match='size'):
        g.trace(URDF, SELECTED, {MESH})


def test_comments_are_ignored_without_hiding_unsupported_elements():
    commented = URDF.replace(b'<visual>', b'<!-- inert note: <include filename="unused"/> --><visual>')
    assert g.trace(commented, SELECTED, {SELECTED, MESH}) == g.trace(URDF, SELECTED, {SELECTED, MESH})
    for extra in (b'<include filename="missing"/>', b'<?unsupported processing?>'):
        with pytest.raises(ValueError, match='unsupported URDF element'):
            g.trace(commented.replace(b'</robot>', extra + b'</robot>'), SELECTED, {SELECTED, MESH})
    with pytest.raises(ValueError, match='unresolved mesh reference'):
        g.trace(commented.replace(b'../meshes/body.STL', b'../../../../escape.STL'),
                SELECTED, {SELECTED, MESH})


def test_missing_upstream_then_recovered_preserves_immutable_evidence(tmp_path, monkeypatch):
    source = packet(tmp_path, monkeypatch, upstream_available=False)
    first = source['geometry']
    receipt = (tmp_path / first['file']).read_bytes()
    report = json.loads(receipt)
    projections = {m['projection']: (tmp_path / m['projection']).read_bytes() for m in report['meshes']}
    # A legacy receipt must not block recovery or be modified either.
    legacy = (tmp_path / first['file']).with_name('closure.json')
    legacy.write_bytes(receipt)
    with pytest.raises(ValueError, match='unverified'):
        g.verify(tmp_path, source, tmp_path / 'cache')
    originals = {r['archive_path']: (tmp_path / r['file']).read_bytes() for r in source['members']}
    monkeypatch.setattr(g, 'upstream_bytes', lambda repo, commit, name: originals['upstream/' + name])
    recovered = g.prepare(tmp_path, source, 'https://example.org/repo', tmp_path / 'cache')
    assert recovered['status'] == 'verified'
    assert recovered['file'] != first['file'] and recovered['sha256'] != first['sha256']
    source['geometry'] = recovered
    g.verify(tmp_path, source, tmp_path / 'cache')
    assert g.prepare(tmp_path, source, 'https://example.org/repo', tmp_path / 'cache') == recovered
    assert (tmp_path / first['file']).read_bytes() == receipt == legacy.read_bytes()
    assert all((tmp_path / name).read_bytes() == data for name, data in projections.items())

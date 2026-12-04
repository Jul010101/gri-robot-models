"""Real COLLADA geometry through trimesh and the URDF importer (no mesh mocks)."""
from io import BytesIO

import numpy as np
import pytest
import trimesh
from lxml import etree

from gri_models.importers import urdf


VERTICES = np.array([[0., 0., 0.], [10., 0., 0.], [0., 20., 30.]])
RZ = np.array([[0., -1., 0.], [1., 0., 0.], [0., 0., 1.]])
RX = np.array([[1., 0., 0.], [0., 0., -1.], [0., 1., 0.]])


def dae(unit):
    declaration = '' if unit is None else f'<unit name="Millimeters" meter="{unit}"/>'
    return f'''<?xml version="1.0" encoding="utf-8"?>
<COLLADA xmlns="http://www.collada.org/2005/11/COLLADASchema" version="1.4.1">
 <asset>{declaration}<up_axis>Z_UP</up_axis></asset>
 <library_geometries><geometry id="triangle"><mesh>
  <source id="positions">
   <float_array id="positions-array" count="9">0 0 0 10 0 0 0 20 30</float_array>
   <technique_common><accessor source="#positions-array" count="3" stride="3">
    <param name="X" type="float"/><param name="Y" type="float"/><param name="Z" type="float"/>
   </accessor></technique_common>
  </source>
  <vertices id="vertices"><input semantic="POSITION" source="#positions"/></vertices>
  <triangles count="1"><input semantic="VERTEX" source="#vertices" offset="0"/><p>0 1 2</p></triangles>
 </mesh></geometry></library_geometries>
 <library_visual_scenes><visual_scene id="scene"><node id="translated">
  <matrix>0 -1 0 100 1 0 0 200 0 0 1 300 0 0 0 1</matrix>
  <instance_geometry url="#triangle"/>
 </node></visual_scene></library_visual_scenes>
 <scene><instance_visual_scene url="#scene"/></scene>
</COLLADA>'''.encode()


def robot(tmp_path, unit, scale):
    mesh = tmp_path / 'triangle.dae'
    mesh.write_bytes(dae(unit))
    path = tmp_path / 'robot.urdf'
    path.write_text(f'''<robot name="test">
 <link name="root"/><link name="part">
  <visual><origin xyz="0.4 0.5 0.6" rpy="1.5707963267948966 0 0"/>
   <geometry><mesh filename="triangle.dae" scale="{' '.join(map(str, scale))}"/></geometry>
  </visual>
  <visual><origin xyz="0.4 0.5 1.6" rpy="1.5707963267948966 0 0"/>
   <geometry><mesh filename="triangle.dae" scale="{' '.join(map(str, scale))}"/></geometry>
  </visual>
 </link>
 <joint name="fixed" type="fixed"><parent link="root"/><child link="part"/>
  <origin xyz="1 2 3" rpy="0 0 1.5707963267948966"/>
 </joint>
</robot>''')
    return path, mesh


def sorted_rows(v):
    return v[np.lexsort((v[:, 2], v[:, 1], v[:, 0]))]


@pytest.mark.parametrize('unit', [None, '1', '0.001', '0.01', '1.000001'])
@pytest.mark.parametrize('scale', [(2., 3., .5), (-2., 3., .5)])
def test_file_units_scene_translation_and_urdf_transforms(tmp_path, unit, scale):
    path, mesh = robot(tmp_path, unit, scale)
    original = mesh.read_bytes()
    result = urdf.load(path)
    body = result.body('part')
    assert len(body.pieces) == 2
    factor = float(unit) if unit is not None else 1.
    local = (VERTICES @ RZ.T + [100., 200., 300.]) * factor * scale
    for piece, offset in zip(body.pieces, ([.4, .5, .6], [.4, .5, 1.6])):
        expected = (local @ RX.T + offset) @ RZ.T + [1., 2., 3.]
        np.testing.assert_allclose(sorted_rows(piece.v), sorted_rows(expected), atol=1e-10)
        assert len(piece.f) == 1
    np.testing.assert_allclose(body.origin, [1., 2., 3.])
    assert mesh.read_bytes() == original
    assert not any('unreadable mesh' in note for note in result.notes)


@pytest.mark.parametrize('declaration', [b'<unit/>', b'<unit name="Millimeters"/>'])
@pytest.mark.parametrize('scale', [(1., 1., 1.), (-2., 3., .5)])
def test_omitted_meter_defaults_to_metres_with_transforms(tmp_path, declaration, scale):
    path, mesh = robot(tmp_path, None, scale)
    original = mesh.read_bytes().replace(b'<asset>', b'<asset>' + declaration)
    mesh.write_bytes(original)
    result = urdf.load(path)
    body = result.body('part')
    assert len(body.pieces) == 2
    # No conversion: both vertices and scene translation are already in metres.
    # The descriptive unit name must not override the absent meter default.
    local = (VERTICES @ RZ.T + [100., 200., 300.]) * scale
    for piece, offset in zip(body.pieces, ([.4, .5, .6], [.4, .5, 1.6])):
        expected = (local @ RX.T + offset) @ RZ.T + [1., 2., 3.]
        np.testing.assert_allclose(sorted_rows(piece.v), sorted_rows(expected), atol=1e-10)
        assert len(piece.f) == 1
    np.testing.assert_allclose(body.origin, [1., 2., 3.])
    assert mesh.read_bytes() == original
    assert not any('unreadable mesh' in note for note in result.notes)


def test_loader_that_honors_units_cannot_double_convert(tmp_path, monkeypatch):
    path, _ = robot(tmp_path, '.001', (1., 1., 1.))
    original_load = trimesh.load
    seen = []

    def honoring_loader(stream, **kwargs):
        data = stream.read()
        root = etree.fromstring(data)
        factor = float(root.find('{*}asset/{*}unit').get('meter'))
        seen.append(factor)
        loaded = original_load(BytesIO(data), **kwargs)
        # Simulate a loader that converts both node translations and vertices.
        loaded.apply_scale(factor)
        return loaded

    monkeypatch.setattr(urdf.trimesh, 'load', honoring_loader)
    result = urdf.load(path)
    assert seen == [1.]  # one cached load, neutralised before any loader conversion
    expected = (((VERTICES @ RZ.T + [100., 200., 300.]) * .001) @ RX.T + [.4, .5, .6]) @ RZ.T + [1., 2., 3.]
    np.testing.assert_allclose(sorted_rows(result.body('part').pieces[0].v), sorted_rows(expected), atol=1e-10)


@pytest.mark.parametrize('unit', ['', ' ', '0', '-1', 'nan', 'inf', '-inf', '1e999', 'not-a-number'])
def test_invalid_declared_units_rejected_before_loader(tmp_path, monkeypatch, unit):
    _, mesh = robot(tmp_path, unit, (1., 1., 1.))
    monkeypatch.setattr(urdf.trimesh, 'load', lambda *a, **kw: pytest.fail('unsafe metadata reached loader'))
    with pytest.raises(ValueError):
        urdf._load_collada(mesh)


@pytest.mark.parametrize('change', ['doctype', 'entity', 'duplicate'])
def test_unsafe_or_ambiguous_xml(tmp_path, monkeypatch, change):
    data = dae('.001')
    if change in ('doctype', 'entity'):
        dtd = (b'<!DOCTYPE COLLADA SYSTEM "file:///no-such-resource">' if change == 'doctype' else
               b'<!DOCTYPE COLLADA [<!ENTITY unit "0.001">]>')
        data = data.replace(b'<COLLADA ', dtd + b'<COLLADA ', 1)
        if change == 'entity':
            data = data.replace(b'meter=".001"', b'meter="&unit;"')
    elif change == 'duplicate':
        data = data.replace(b'<up_axis>', b'<unit meter="1"/><up_axis>')
    mesh = tmp_path / 'unsafe.dae'
    mesh.write_bytes(data)
    monkeypatch.setattr(urdf.trimesh, 'load', lambda *a, **kw: pytest.fail('unsafe XML reached loader'))
    with pytest.raises(ValueError):
        urdf._load_collada(mesh)


def test_size_limit_and_existing_leading_whitespace_support(tmp_path, monkeypatch):
    path, mesh = robot(tmp_path, '.001', (1., 1., 1.))
    mesh.write_bytes(b'\n  ' + mesh.read_bytes())
    assert len(urdf.load(path).body('part').pieces) == 2
    monkeypatch.setattr(urdf, 'MAX_COLLADA_BYTES', 32)
    with pytest.raises(ValueError, match='size limit'):
        urdf._load_collada(mesh)


def test_resolver_retains_original_mesh_directory(tmp_path, monkeypatch):
    _, mesh = robot(tmp_path, '.001', (1., 1., 1.))
    (tmp_path / 'texture.png').write_bytes(b'texture-bytes')
    original_load = trimesh.load
    def load(stream, **kwargs):
        assert kwargs['resolver'].get('texture.png') == b'texture-bytes'
        return original_load(stream, **kwargs)
    monkeypatch.setattr(urdf.trimesh, 'load', load)
    _, factor = urdf._load_collada(mesh)
    assert factor == .001

import xml.etree.ElementTree as ET

import pytest
import xacro

from gri_models.importers.xacro import expand


@pytest.mark.parametrize('include', ['', 'extra.xacro'])
def test_legacy_optional_include_preserves_semantics_and_source(tmp_path, include):
    source = tmp_path / 'robot.xacro'
    source.write_text('''<robot xmlns:xacro="http://www.ros.org/wiki/xacro" name="test">
  <xacro:arg name="extra_xacro" default=""/>
  <xacro:property name="extra_xacro" value="$(arg extra_xacro)"/>
  <link name="base"/>
  <xacro:if value="${extra_xacro.__len__() > 0}">
    <xacro:include filename="$(arg extra_xacro)"/>
  </xacro:if>
</robot>''')
    extra = tmp_path / 'extra.xacro'
    extra.write_text('<robot><link name="optional"/></robot>')
    before = {p: p.read_bytes() for p in (source, extra)}
    evaluator = xacro.safe_eval
    out = expand(source, tmp_path, {'extra_xacro': include}, tmp_path / 'expanded.urdf')
    names = {link.get('name') for link in ET.parse(out).getroot().findall('link')}
    assert names == ({'base', 'optional'} if include else {'base'})
    assert {p: p.read_bytes() for p in before} == before
    assert xacro.safe_eval is evaluator


def test_other_dunder_access_stays_rejected_and_evaluator_restored(tmp_path):
    source = tmp_path / 'robot.xacro'
    source.write_text('''<robot xmlns:xacro="http://www.ros.org/wiki/xacro">
  <xacro:property name="extra_xacro" value=""/>
  <link name="${extra_xacro.__class__}"/>
</robot>''')
    before = source.read_bytes()
    evaluator = xacro.safe_eval
    with pytest.raises(xacro.XacroException, match='invalid name'):
        expand(source, tmp_path, out=tmp_path / 'expanded.urdf')
    assert source.read_bytes() == before
    assert xacro.safe_eval is evaluator

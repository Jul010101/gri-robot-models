"""Tests for the plausible-scale check in gri_models/processing/validate.py.

The check is split by category:
- normal robot categories: 0.03 < height_m < 4.0 m
- exact component categories (other-component, lidar, actuator, reducer):
  all size_m finite and > 0, and 0.005 < max(size_m) < 2.0 m

Tests call the helper directly; no GLB needed.
"""
import numpy as np
import pytest

from gri_models.processing.validate import COMPONENT_CATS, plausible_scale_ok


def m(category, size_m, height_m=None):
    return {
        'category': category,
        'size_m': [float(v) for v in size_m],
        'height_m': float(height_m if height_m is not None else size_m[2]),
    }


def test_component_categories_are_exact():
    assert COMPONENT_CATS == {'other-component', 'lidar', 'actuator', 'reducer'}


def test_valid_90x25x25mm_camera_passes():
    # 25 mm camera is a valid small component; height rule would wrongly reject it.
    ok, detail = plausible_scale_ok(m('other-component', [0.09, 0.025, 0.025]))
    assert ok is True, detail


def test_each_component_category_uses_extent_rule():
    for cat in ('lidar', 'actuator', 'reducer', 'other-component'):
        ok, detail = plausible_scale_ok(m(cat, [0.05, 0.05, 0.05]))
        assert ok is True, f'{cat}: {detail}'


def test_1000x_unit_error_rejected():
    # 90 mm stored as 90 m -> max extent 90 m, outside (0.005, 2.0).
    ok, detail = plausible_scale_ok(m('other-component', [90.0, 25.0, 25.0]))
    assert ok is False, detail


def test_zero_dimension_rejected():
    ok, detail = plausible_scale_ok(m('other-component', [0.09, 0.0, 0.025]))
    assert ok is False, detail


def test_nan_dimension_rejected():
    ok, detail = plausible_scale_ok(m('other-component', [0.09, float('nan'), 0.025]))
    assert ok is False, detail


def test_negative_dimension_rejected():
    ok, detail = plausible_scale_ok(m('other-component', [0.09, -0.025, 0.025]))
    assert ok is False, detail


def test_too_small_component_rejected():
    # 4 mm max extent is below the 5 mm floor.
    ok, detail = plausible_scale_ok(m('other-component', [0.004, 0.004, 0.004]))
    assert ok is False, detail


def test_too_large_component_rejected():
    ok, detail = plausible_scale_ok(m('other-component', [3.0, 0.1, 0.1]))
    assert ok is False, detail


def test_humanoid_25mm_still_rejected():
    # Normal categories keep the height rule: 25 mm < 3 cm floor.
    ok, detail = plausible_scale_ok(m('humanoid', [0.25, 0.25, 0.025], height_m=0.025))
    assert ok is False, detail


def test_normal_humanoid_still_passes():
    ok, detail = plausible_scale_ok(m('humanoid', [0.4, 0.3, 1.6], height_m=1.6))
    assert ok is True, detail


def test_normal_category_outside_height_range_rejected():
    ok, detail = plausible_scale_ok(m('humanoid', [0.4, 0.3, 5.0], height_m=5.0))
    assert ok is False, detail
def test_height_comparison_survives_component_scale_change(monkeypatch, tmp_path):
    from gri_models.processing import validate

    monkeypatch.setattr(validate, 'glb_nodes', lambda _: {'torso'})
    manifest = {
        'category': 'humanoid', 'height_m': 1.7, 'size_m': [0.5, 0.3, 1.7],
        'bodies': [{'node': 'torso', 'part': 'body', 'ex': [0, 0, 0]}],
        'parts': ['body'], 'joints': [], 'bytes': 100,
        'license_info': {'spdx': 'MIT', 'status': 'allowed'}, 'provenance': {},
    }
    result = validate.run(manifest, tmp_path / 'model.glb', {}, gri_height_m=1.7)
    assert result['status'] == 'auto-checked'
    assert next(c for c in result['checks'] if c['id'] == 'height-vs-spec')['ok']

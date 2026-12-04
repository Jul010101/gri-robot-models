import pytest

from gri_models.policy import license_status


@pytest.mark.parametrize('expression', [
    'Apache-2.0 AND BSD-3-Clause',
    'MIT AND Apache-2.0',
    'Apache-2.0',
    'BSD-3-Clause',
    'MIT',
])
def test_known_permissive_grants(expression):
    assert license_status(expression) == 'allowed'


@pytest.mark.parametrize('expression', [
    'Apache-2.0 AND GPL-3.0',
    'MIT AND Unknown-License',
    'MIT OR Apache-2.0',
    'MIT AND Apache-2.0 AND GPL-3.0',
    'MIT AND Apache-2.0 AND',
    '(MIT AND Apache-2.0)',
])
def test_unreviewed_expressions_stay_under_review(expression):
    assert license_status(expression) == 'review'


@pytest.mark.parametrize('expression', [
    'Apache-2.0 AND CC-BY-NC-4.0',
    'MIT AND Apache-2.0 AND CC-BY-ND-4.0',
    'MIT AND proprietary',
])
def test_restrictive_grants_remain_blocked(expression):
    assert license_status(expression) == 'blocked'

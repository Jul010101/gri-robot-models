import json

from gri_models.review import photos


def _setup(monkeypatch, tmp_path, verdicts, version='v1'):
    monkeypatch.setattr(photos, 'HOME', tmp_path)
    d = tmp_path / 'some-robot'
    (d / 'reviews').mkdir(parents=True)
    (d / 'photo.json').write_text(json.dumps({'version': version}))
    for i, (family, verdict) in enumerate(verdicts, 1):
        rec = {'version': 'v1', 'family': family, 'model': f'{family}/m',
               'result': {'verdict': verdict, 'criteria': {}, 'summary': ''}}
        (d / 'reviews' / f'photo-{i}.json').write_text(json.dumps(rec))
    return 'some-robot'


def test_photo_is_removed_only_when_two_reviewer_families_say_wrong(monkeypatch, tmp_path):
    slug = _setup(monkeypatch, tmp_path, [('openai', 'fail'), ('qwen', 'fail')])
    assert photos.outcome(slug)[0] == 'reject'


def test_one_failing_reviewer_asks_for_a_second_opinion(monkeypatch, tmp_path):
    slug = _setup(monkeypatch, tmp_path, [('openai', 'fail')])
    assert photos.outcome(slug)[0] == 'second'


def test_disagreement_keeps_the_photo(monkeypatch, tmp_path):
    assert photos.outcome(_setup(monkeypatch, tmp_path, [('openai', 'fail'), ('qwen', 'pass')]))[0] == 'keep'


def test_fail_and_uncertain_stays_uncertain(monkeypatch, tmp_path):
    assert photos.outcome(_setup(monkeypatch, tmp_path, [('openai', 'fail'), ('qwen', 'uncertain')]))[0] == 'uncertain'


def test_reviews_of_an_older_photo_do_not_count(monkeypatch, tmp_path):
    slug = _setup(monkeypatch, tmp_path, [('openai', 'fail'), ('qwen', 'fail')], version='v2')
    assert photos.outcome(slug)[0] == 'open'

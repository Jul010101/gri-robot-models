from __future__ import annotations

import json
import subprocess
from types import SimpleNamespace

from gri_models.review import reviewers

SAVED = '/Users/x/.local/share/opencode/tool-output/tool_abc123'
OTHER = '/Users/x/.local/share/opencode/tool-output/tool_zzz999'


def fake_session(monkeypatch, tmp_path, calls):
    """Run reviewers.run() against a scripted OpenCode session (no model, no network)."""
    monkeypatch.setattr(reviewers, 'SANDBOX', tmp_path / 'gri-review')
    verdict = json.dumps({'verdict': 'pass', 'criteria': {}, 'defects': []})
    lines = [json.dumps({'type': 'tool_use', 'sessionID': 'ses_1', 'part': c}) for c in calls]
    lines.append(json.dumps({'type': 'text', 'sessionID': 'ses_1', 'part': {'text': verdict}}))

    def run(cmd, **kw):
        if cmd[0] == 'git':
            return subprocess.CompletedProcess(cmd, 0)
        return SimpleNamespace(stdout='\n'.join(lines), returncode=0)

    monkeypatch.setattr(reviewers.subprocess, 'run', run)
    packet = tmp_path / 'packet'
    packet.mkdir(exist_ok=True)
    (packet / 'facts.json').write_text('{}')
    return reviewers.run('evidence', 'k', 'prompt', [], model='openai/gpt-x', version='v1', folder=packet)


def fetch(output):
    return {'tool': 'webfetch', 'state': {'status': 'completed', 'input': {'url': 'https://maker.example/p'},
                                          'output': output}}


def grep(path):
    return {'tool': 'grep', 'state': {'status': 'completed', 'input': {'pattern': 'DOF', 'path': path}}}


def test_reviewer_may_search_the_page_text_its_own_fetch_saved(monkeypatch, tmp_path):
    rec = fake_session(monkeypatch, tmp_path, [fetch(f'Output too long, full text saved to {SAVED}'), grep(SAVED)])
    assert 'invalid' not in rec


def test_reading_another_saved_tool_output_leaves_the_sandbox(monkeypatch, tmp_path):
    rec = fake_session(monkeypatch, tmp_path, [fetch(f'full text saved to {SAVED}'), grep(OTHER)])
    assert rec['invalid'].startswith('left the sandbox') and OTHER in rec['invalid']


def test_listing_the_tool_output_folder_leaves_the_sandbox(monkeypatch, tmp_path):
    glob = {'tool': 'glob', 'state': {'status': 'completed',
                                      'input': {'pattern': '*', 'path': '/Users/x/.local/share/opencode/tool-output'}}}
    rec = fake_session(monkeypatch, tmp_path, [fetch(f'saved to {SAVED}'), glob])
    assert rec['invalid'].startswith('left the sandbox')


def test_answer_object_wins_over_verdicts_nested_in_criteria():
    answer = {'verdict': 'pass', 'criteria': {'identity': {'verdict': 'pass', 'notes': 'ok'},
                                              'no_fabrication': {'verdict': 'pass', 'notes': 'ok'}}}
    got = reviewers._parse(['Here is my review:\n```json\n' + json.dumps(answer, indent=2) + '\n```'])
    assert got == answer
    # an answer without criteria is still returned, so the record can say why it does not count
    assert reviewers._parse(['{"verdict": "pass", "notes": "fine"}']) == {'verdict': 'pass', 'notes': 'fine'}


def test_answer_without_criteria_does_not_count(monkeypatch, tmp_path):
    monkeypatch.setattr(reviewers, '_parse', lambda texts: {'verdict': 'pass', 'notes': 'all fine'})
    rec = fake_session(monkeypatch, tmp_path, [])
    assert rec['invalid'].startswith('answer has no criteria')

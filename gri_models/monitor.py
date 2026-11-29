"""Upstream monitoring: has anything changed in the repositories our packages were built from?

    python -m gri_models.monitor [--no-jobs]

For every (repository, commit) used by a built package (manifest provenance), compares the pinned
commit with the default-branch head (git ls-remote) and, when they differ, asks the GitHub compare API
which files changed. A change under the package's source folder files one 'discover' job per
repository (key 'upstream:<owner>/<repo>') for the production agent: updating a pin is a catalog
change, and the new build goes through the full review before it can replace the published version.
Writes registry/upstream.json.
"""
from __future__ import annotations

import json
import subprocess
import sys
import urllib.request
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTAINERS = {'robots', 'unitree_robots', 'urdfs', 'python', 'diff_robot_data'}
GENERIC = {'urdf', 'mjcf', 'xml', 'meshes', 'robot', 'model', 'models', 'description'}


def folder(file: str) -> str:
    """Source folder that matters for a package: up to the first non-container directory."""
    parts = file.split('/')[:-1]
    out = []
    for p in parts:
        out.append(p)
        if p not in CONTAINERS:
            break
    if not out or out[-1] in GENERIC:
        return ''
    return '/'.join(out) + '/'


def head(repo: str) -> str | None:
    r = subprocess.run(['git', 'ls-remote', repo, 'HEAD'], capture_output=True, text=True, timeout=60)
    return r.stdout.split()[0] if r.returncode == 0 and r.stdout else None


def changed_files(repo: str, base: str, new: str) -> list[str] | None:
    owner_repo = repo.removeprefix('https://github.com/').removesuffix('.git')
    req = urllib.request.Request(f'https://api.github.com/repos/{owner_repo}/compare/{base}...{new}',
                                 headers={'Accept': 'application/vnd.github+json', 'User-Agent': 'gri-robot-models'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return [f['filename'] for f in json.load(r).get('files', [])]
    except Exception:  # noqa: BLE001 - rate limit or force-push: report the change without file list
        return None


def main(argv: list[str]) -> None:
    groups: dict[tuple[str, str], list[tuple[str, str]]] = defaultdict(list)
    for p in sorted((ROOT / 'robots').glob('*/manifest.json')):
        m = json.loads(p.read_text())
        pr = m.get('provenance') or {}
        if pr.get('repository', '').startswith('https://github.com/') and pr.get('commit'):
            groups[(pr['repository'], pr['commit'])].append((m['slug'], folder(pr.get('file', ''))))
    report, jobs = [], []
    for (repo, pinned), pkgs in sorted(groups.items()):
        h = head(repo)
        row = {'repository': repo, 'pinned': pinned, 'head': h, 'packages': [k for k, _ in pkgs], 'checked_at': datetime.now(timezone.utc).isoformat()}
        if h and h != pinned:
            files = changed_files(repo, pinned, h)
            hit = sorted({k for k, f in pkgs if files is None or any(x.startswith(f) for x in files)})
            row.update({'changed': True, 'files_changed': None if files is None else len(files), 'affected': hit})
            if hit:
                jobs.append({'key': f"upstream:{repo.removeprefix('https://github.com/')}", 'task': 'discover', 'priority': 3,
                             'payload': {'repository': repo, 'pinned': pinned, 'head': h, 'affected': hit,
                                         'files': (files or [])[:200], 'note': 'update the catalog pin, rebuild, full review'}})
        else:
            row['changed'] = False if h else None
        report.append(row)
        print(f"{repo}: {'unreachable' if not h else 'changed' if row.get('changed') else 'up to date'}"
              f"{' -> ' + ', '.join(row.get('affected', [])) if row.get('affected') else ''}", flush=True)
    (ROOT / 'registry' / 'upstream.json').write_text(json.dumps(report, indent=1) + '\n')
    if jobs and '--no-jobs' not in argv:
        from .worker import enqueue
        n = sum(enqueue(j['key'], j['task'], j['priority'], j['payload']) for j in jobs)
        print(f'filed {n} discover job(s)')


if __name__ == '__main__':
    main(sys.argv[1:])

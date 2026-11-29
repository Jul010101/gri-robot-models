"""Local processing worker: takes jobs from the asset_jobs queue (Supabase) and runs them on this Mac.

    python -m gri_models.worker                 loop forever (launchd: ops/com.globalrobotindex.worker.plist)
    python -m gri_models.worker --once          run at most one job, then exit
    python -m gri_models.worker enqueue <task> <filter> [--priority N]
    python -m gri_models.worker status

The Mac only makes outbound HTTPS calls (Supabase REST, the GRI publication endpoint); nothing listens
on the network. The website never depends on the worker being online.

Chain for one asset: build -> evidence -> review_visual -> review_evidence -> gates (gates publishes
through the website service when every gate passes). 'monitor' checks upstream sources and files
'discover' jobs, which need the production agent (catalog edit) and are never run here.

Resource policy (worker.json next to catalog.py): pause file, minimum free disk and memory, maximum
load average, optional hours for heavy jobs, pause on battery. Jobs run with nice 10, one at a time.
Failures retry with backoff up to max_attempts; stale 'running' jobs are recovered after lock_minutes.
"""
from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent / 'pipeline'))
from gri_common import rest  # noqa: E402

PY = str(ROOT / '.venv' / 'bin' / 'python')
CHAIN = {'build': 'evidence', 'evidence': 'review_visual', 'review_visual': 'review_evidence', 'review_evidence': 'gates'}
HEAVY = {'build', 'evidence'}
RUNNABLE = {'build', 'evidence', 'review_visual', 'review_evidence', 'gates', 'monitor'}
TIMEOUT = {'build': 1200, 'evidence': 1200, 'review_visual': 2400, 'review_evidence': 2400, 'gates': 2400, 'monitor': 900}
FAIL = re.compile(r'\b(FAILED|ERROR|NO RESULT|Traceback)\b')
DEFAULTS = {
    'name': socket.gethostname().split('.')[0], 'poll_seconds': 60, 'max_load': 14.0, 'min_free_disk_gb': 50,
    'min_free_mem_gb': 12, 'heavy_hours': [0, 24], 'pause_file': '~/.gri-worker-pause', 'pause_on_battery': True,
    'lock_minutes': 120, 'log': 'cache/worker.log',
}


def config() -> dict:
    p = ROOT / 'worker.json'
    return {**DEFAULTS, **(json.loads(p.read_text()) if p.exists() else {})}


def now(dt: datetime | None = None) -> str:
    """UTC timestamp without '+' so it can go into a PostgREST query string unescaped."""
    return (dt or datetime.now(timezone.utc)).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def log(cfg: dict, msg: str) -> None:
    line = f'{datetime.now():%Y-%m-%d %H:%M:%S} {msg}'
    print(line, flush=True)
    p = ROOT / cfg['log']
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open('a') as f:
        f.write(line + '\n')


def machine() -> dict:
    st = os.statvfs(str(ROOT))
    disk = st.f_bavail * st.f_frsize / 1e9
    vm = subprocess.run(['vm_stat'], capture_output=True, text=True).stdout
    page = int(re.search(r'page size of (\d+)', vm).group(1)) if 'page size' in vm else 16384
    pages = sum(int(m) for m in re.findall(r'Pages (?:free|inactive|speculative):\s+(\d+)', vm))
    batt = subprocess.run(['pmset', '-g', 'batt'], capture_output=True, text=True).stdout
    return {'load1': round(os.getloadavg()[0], 1), 'mem_free_gb': round(pages * page / 1e9, 1),
            'disk_free_gb': round(disk), 'on_ac': 'AC Power' in batt or not batt}


def blocked(cfg: dict, m: dict, task: str | None = None) -> str | None:
    if Path(os.path.expanduser(cfg['pause_file'])).exists():
        return 'paused by pause file'
    if cfg['pause_on_battery'] and not m['on_ac']:
        return 'on battery'
    if m['disk_free_gb'] < cfg['min_free_disk_gb']:
        return f"disk free {m['disk_free_gb']} GB < {cfg['min_free_disk_gb']}"
    if m['load1'] > cfg['max_load']:
        return f"load {m['load1']} > {cfg['max_load']}"
    if task and task.startswith('review') and m['mem_free_gb'] < cfg['min_free_mem_gb']:
        return f"memory free {m['mem_free_gb']} GB < {cfg['min_free_mem_gb']}"
    h0, h1 = cfg['heavy_hours']
    if task in HEAVY and not (h0 <= datetime.now().hour < h1):
        return f'heavy jobs only between {h0}:00 and {h1}:00'
    return None


def heartbeat(cfg: dict, state: str, m: dict, job: dict | None = None, why: str | None = None) -> None:
    rest('POST', 'worker_heartbeats?on_conflict=worker', [{
        'worker': cfg['name'], 'host': socket.gethostname(), 'state': state, 'seen_at': now(),
        'load': {**m, 'job': f"{job['task']} {job['key']}" if job else None, 'note': why},
    }], 'resolution=merge-duplicates,return=minimal')


def enqueue(key: str, task: str, priority: int = 5, payload: dict | None = None) -> bool:
    """Queue a job unless the same key+task is already queued or running."""
    q = f'asset_jobs?select=id&key=eq.{key}&task=eq.{task}&state=in.(queued,running)'
    if rest('GET', q):
        return False
    rest('POST', 'asset_jobs', [{'key': key, 'task': task, 'priority': priority, 'payload': payload or {}}], 'return=minimal')
    return True


def recover(cfg: dict) -> None:
    cut = now(datetime.now(timezone.utc) - timedelta(minutes=cfg['lock_minutes']))
    for j in rest('GET', f'asset_jobs?select=id,attempts,max_attempts&state=eq.running&locked_at=lt.{cut}') or []:
        state = 'queued' if j['attempts'] < j['max_attempts'] else 'failed'
        rest('PATCH', f"asset_jobs?id=eq.{j['id']}&state=eq.running", {'state': state, 'worker': None, 'updated_at': now(),
             'result': {'error': 'worker stopped while running; recovered'}}, 'return=minimal')


def claim(cfg: dict, m: dict) -> dict | None:
    rows = rest('GET', f"asset_jobs?select=*&state=eq.queued&run_after=lte.{now()}&task=in.({','.join(sorted(RUNNABLE))})"
                       '&order=priority.desc,created_at.asc&limit=20') or []
    for j in rows:
        if blocked(cfg, m, j['task']):
            continue
        got = rest('PATCH', f"asset_jobs?id=eq.{j['id']}&state=eq.queued",
                   {'state': 'running', 'worker': cfg['name'], 'locked_at': now(), 'attempts': j['attempts'] + 1, 'updated_at': now()})
        if got:
            return got[0]
    return None


def command(job: dict) -> list[str]:
    k, t, p = job['key'], job['task'], job.get('payload') or {}
    flt = [] if k == 'all' else [f'={k}']
    if t == 'build':
        return [PY, '-m', 'gri_models.build', f'={k}']
    if t == 'evidence':
        return [PY, '-m', 'gri_models.review.run', 'packets', *flt]
    if t in ('review_visual', 'review_evidence'):
        cmd = [PY, '-m', 'gri_models.review.run', t.split('_')[1], *flt]
        return cmd + (['--model', p['model']] if p.get('model') else [])
    if t == 'gates':
        return [PY, '-m', 'gri_models.review.run', 'decide', *flt] + ([] if p.get('publish') is False else ['--publish'])
    if t == 'monitor':
        return [PY, '-m', 'gri_models.monitor']
    raise ValueError(t)


def run(cfg: dict, job: dict) -> None:
    t0 = time.time()
    log(cfg, f"start #{job['id']} {job['task']} {job['key']} (attempt {job['attempts']})")
    # A pass over every package gets more time; finished keys are skipped on a retry.
    limit = TIMEOUT[job['task']] * (8 if job['key'] == 'all' else 1)
    try:
        r = subprocess.run(['nice', '-n', '10', *command(job)], cwd=ROOT, capture_output=True, text=True, timeout=limit)
        out = (r.stdout + r.stderr)[-4000:]
        # In a pass over every package one key's failure is left for the next day's pass.
        ok = r.returncode == 0 and (job['key'] == 'all' or not FAIL.search(r.stdout))
    except subprocess.TimeoutExpired:
        out, ok = f"timeout after {limit} s", False
    secs = round(time.time() - t0)
    if ok:
        rest('PATCH', f"asset_jobs?id=eq.{job['id']}", {'state': 'done', 'result': {'seconds': secs, 'tail': out[-1500:]}, 'updated_at': now()}, 'return=minimal')
        nxt = CHAIN.get(job['task'])
        if nxt:
            enqueue(job['key'], nxt, job['priority'], {k: v for k, v in (job.get('payload') or {}).items() if k == 'publish'})
        log(cfg, f"done  #{job['id']} {job['task']} {job['key']} {secs}s")
        return
    retry = job['attempts'] < job['max_attempts']
    rest('PATCH', f"asset_jobs?id=eq.{job['id']}", {
        'state': 'queued' if retry else 'failed', 'worker': None, 'updated_at': now(), 'result': {'seconds': secs, 'tail': out[-1500:]},
        'run_after': now(datetime.now(timezone.utc) + timedelta(minutes=15 * job['attempts'])),
    }, 'return=minimal')
    log(cfg, f"FAIL  #{job['id']} {job['task']} {job['key']} {secs}s -> {'retry' if retry else 'failed'}: {out[-300:]!r}")


def schedule_monitor(cfg: dict) -> None:
    """File the upstream check once a day (the job itself runs like any other), plus one pass over
    every package: stale evidence packets are rebuilt, missing reviews are run (keys already
    reviewed on their current version are skipped), then the gates publish what is ready,
    including models whose GRI listing has gone live since."""
    stamp = ROOT / 'cache' / 'monitor.last'
    if stamp.exists() and time.time() - stamp.stat().st_mtime < cfg.get('monitor_hours', 24) * 3600:
        return
    enqueue('monitor', 'monitor', 2)
    enqueue('all', 'evidence', 3)
    stamp.parent.mkdir(parents=True, exist_ok=True)
    stamp.touch()


def loop(once: bool = False) -> None:
    cfg = config()
    recover(cfg)
    while True:
        if not once:
            schedule_monitor(cfg)
        m = machine()
        why = blocked(cfg, m)
        if why:
            heartbeat(cfg, 'paused', m, why=why)
        else:
            job = claim(cfg, m)
            heartbeat(cfg, 'running' if job else 'idle', m, job)
            if job:
                run(cfg, job)
                heartbeat(cfg, 'idle', machine())
                if once:
                    return
                continue
        if once:
            return
        time.sleep(cfg['poll_seconds'])


def status() -> None:
    rows = rest('GET', 'asset_jobs?select=task,state&limit=10000') or []
    counts: dict[str, int] = {}
    for r in rows:
        counts[f"{r['task']}:{r['state']}"] = counts.get(f"{r['task']}:{r['state']}", 0) + 1
    print(json.dumps(dict(sorted(counts.items())), indent=1))
    print(json.dumps(rest('GET', 'worker_heartbeats?select=*'), indent=1))


def main(argv: list[str]) -> None:
    if argv[:1] == ['enqueue']:
        from .review.run import entries
        task, flt = argv[1], argv[2] if len(argv) > 2 else ''
        pri = int(argv[argv.index('--priority') + 1]) if '--priority' in argv else 5
        if task == 'monitor':
            keys = ['monitor']
        elif task == 'build':
            sys.path.insert(0, str(ROOT))
            from catalog import CATALOG
            keys = [k for e in CATALOG for k in [e.get('asset') or e['gri']] if not flt or any(f in k for f in flt.split(','))]
        else:
            keys = [e['key'] for e in entries(flt)]
        print(f"queued {sum(enqueue(k, task, pri) for k in keys)} of {len(keys)}")
    elif argv[:1] == ['status']:
        status()
    elif '--once' in argv:
        loop(True)
    else:
        while True:  # network or database hiccups must not kill the worker
            try:
                loop()
            except Exception as e:  # noqa: BLE001
                log(config(), f'worker error, retrying in 5 min: {e!r}')
                time.sleep(300)


if __name__ == '__main__':
    main(sys.argv[1:])

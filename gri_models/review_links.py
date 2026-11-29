"""Print the signed link to the 3D model review page (/api/models/review on the GRI site).

Usage: .venv/bin/python -m gri_models.review_links [--site https://globalrobotindex.com]
Signature matches src/app/api/models/review/route.ts.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import sys
from pathlib import Path


def secret() -> str:
    """Production uses LEAD_SECRET if set, else REVALIDATE_SECRET; override with GRI_REVIEW_SECRET."""
    import os
    if os.environ.get('GRI_REVIEW_SECRET'):
        return os.environ['GRI_REVIEW_SECRET']
    env = Path.home() / 'Projects/GlobalRobotIndex/.env.local'
    vals = dict(l.split('=', 1) for l in env.read_text().splitlines() if '=' in l) if env.exists() else {}
    return (vals.get('LEAD_SECRET') or vals.get('REVALIDATE_SECRET') or 'dev').strip().strip('"')


def sign(x: str, key: str | None = None) -> str:
    mac = hmac.new((key or secret()).encode(), f'models:{x}'.encode(), hashlib.sha256).digest()
    return base64.urlsafe_b64encode(mac).decode().rstrip('=')[:32]


if __name__ == '__main__':
    site = sys.argv[sys.argv.index('--site') + 1] if '--site' in sys.argv else 'https://globalrobotindex.com'
    print(f'{site}/api/models/review?t={sign("list")}')

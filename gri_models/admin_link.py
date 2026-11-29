"""One-time owner sign-in link for the production dashboard (/api/admin).

Usage: .venv/bin/python -m gri_models.admin_link [--site URL] [--hours 24]
Token format matches src/lib/admin.ts: base64url(json).base64url(HMAC-SHA256(GRI_ADMIN_SECRET, body)).
Opening the link shows a button; the sign-in only happens on that POST, once.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import secrets
import sys
import time
from pathlib import Path


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip('=')


def secret() -> str:
    s = os.environ.get('GRI_ADMIN_SECRET')
    p = Path.home() / '.config' / 'opencode' / 'secrets' / 'gri-admin-secret'
    return s or p.read_text().strip()


def token(purpose: str, role: str, hours: float, sub: str | None = None) -> str:
    body = {'p': purpose, 'r': role, 'exp': int(time.time() + hours * 3600), 'n': secrets.token_urlsafe(8)}
    if sub:
        body['sub'] = sub
    raw = _b64(json.dumps(body, separators=(',', ':')).encode())
    return f"{raw}.{_b64(hmac.new(secret().encode(), raw.encode(), hashlib.sha256).digest())}"


def main(argv: list[str]) -> None:
    site = argv[argv.index('--site') + 1] if '--site' in argv else 'https://globalrobotindex.com'
    hours = float(argv[argv.index('--hours') + 1]) if '--hours' in argv else 24
    print(f"{site}/api/admin/login?t={token('login', 'owner', hours, 'julien')}")


if __name__ == '__main__':
    main(sys.argv[1:])

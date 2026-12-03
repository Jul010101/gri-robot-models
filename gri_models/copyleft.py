"""Conditional GPL-3.0 distribution. Integrity is not proof of source completeness.

The evidence reviewer must inspect the archive for original inputs/meshes, all
licences/notices, converter source, catalog, requirements and BUILD.md.
"""
from __future__ import annotations

import hashlib
import json
import re
import tarfile
import urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit

SOURCE_BASE = 'https://ajwvkxclddofaxvanhmj.supabase.co/storage/v1/object/public/media/models/'
FIELDS = ('url', 'sha256', 'bytes', 'upstream_commit', 'upstream_file')


def metadata(value: dict, provenance: dict) -> dict:
    """Validate and return only public fields; raise ValueError on invalid data."""
    if not isinstance(value, dict):
        raise ValueError('missing corresponding_source metadata')
    out = {k: value.get(k) for k in FIELDS}
    url = out['url']
    if not isinstance(url, str) or not url.startswith(SOURCE_BASE):
        raise ValueError('source URL must use GRI public HTTPS media/models storage')
    parsed = urlsplit(url)
    tail = url[len(SOURCE_BASE):]
    if (parsed.query or parsed.fragment or not re.fullmatch(r'[A-Za-z0-9_./-]+\.tar\.gz', tail)
            or any(x in ('', '.', '..') for x in tail.split('/'))):
        raise ValueError('invalid source archive URL')
    if not isinstance(out['sha256'], str) or not re.fullmatch(r'[0-9a-f]{64}', out['sha256']):
        raise ValueError('source sha256 must be 64 lowercase hex characters')
    if type(out['bytes']) is not int or out['bytes'] <= 0:
        raise ValueError('source bytes must be a positive integer')
    for field, key in (('upstream_commit', 'commit'), ('upstream_file', 'file')):
        if not isinstance(out[field], str) or not out[field] or out[field] != provenance.get(key):
            raise ValueError(f'source {field} does not match resolved provenance')
    if not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', out['upstream_commit']):
        raise ValueError('source commit must be a full resolved commit')
    path = PurePosixPath(out['upstream_file'])
    if path.is_absolute() or '..' in path.parts or '\\' in out['upstream_file']:
        raise ValueError('source upstream_file must be repository-relative')
    return out


def _check_stream(stream, source: dict) -> None:
    digest, size = hashlib.sha256(), 0
    while chunk := stream.read(min(1024 * 1024, source['bytes'] - size + 1)):
        size += len(chunk)
        if size > source['bytes']:
            raise ValueError('source archive byte length mismatch')
        digest.update(chunk)
    if size != source['bytes'] or digest.hexdigest() != source['sha256']:
        raise ValueError('source archive SHA256 or byte length mismatch')


def verify_remote(source: dict) -> None:
    """Anonymous public download, freshly checked each publication; no redirects."""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, req, fp, code, msg, headers, newurl):
            return None

    with urllib.request.build_opener(NoRedirect).open(source['url'], timeout=120) as response:
        _check_stream(response, source)


def _receipt(source: dict) -> str:
    return hashlib.sha256(json.dumps(source, sort_keys=True).encode()).hexdigest()


def prepare(value: dict, provenance: dict, cache: Path) -> tuple[dict, dict]:
    """Catalog local_file is relative to cache/. Check local + already-public bytes.

    Returns (public metadata, integrity receipt). Neither proves completeness.
    Invalid or unavailable bundles raise; callers must not promote the licence.
    """
    source = metadata(value, provenance)
    local = value.get('local_file')
    if not isinstance(local, str) or not local or Path(local).is_absolute() or '..' in Path(local).parts:
        raise ValueError('source local_file must be relative to cache/')
    root = cache.resolve()
    path = (root / local).resolve()
    if not path.is_relative_to(root):
        raise ValueError('source local_file escapes cache/')
    with path.open('rb') as stream:
        _check_stream(stream, source)
    # Check format only; independent review must establish content coverage.
    with tarfile.open(path, 'r:gz') as archive:
        if not archive.next():
            raise ValueError('source archive is empty')
    verify_remote(source)
    return source, {'metadata_sha256': _receipt(source), 'local_and_remote': True}


def source_error(manifest: dict, *, remote: bool = False) -> str | None:
    """GPL-specific gate; persisted build receipt avoids gate network requests."""
    lic = manifest.get('license_info') or {}
    if lic.get('spdx') != 'GPL-3.0':
        return None
    try:
        if lic.get('status') != 'share-alike' or lic.get('file') != 'LICENSE':
            raise ValueError('GPL-3.0 requires share-alike status and retained LICENSE')
        source = metadata(manifest.get('corresponding_source'), manifest.get('provenance') or {})
        if manifest['corresponding_source'] != source:
            raise ValueError('source manifest must contain only public metadata')
        receipt = manifest.get('corresponding_source_verification') or {}
        if receipt.get('local_and_remote') is not True or receipt.get('metadata_sha256') != _receipt(source):
            raise ValueError('source build integrity verification missing or stale')
        if remote:
            verify_remote(source)
    except Exception as exc:
        return f'corresponding source: {exc}'
    return None

"""Trusted, non-executing inspection of plain URDF / binary STL source packets.

Facet JSON lines are a lossless text projection, not repaired/exported geometry.
All paths resolve against archive names, never against host mesh files.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import posixpath
import re
import struct
import subprocess
from pathlib import Path, PurePosixPath

from lxml import etree

SCHEMA = 2  # pageable closure receipts; facet projections remain JSON-lines
MAX_TRIANGLES = 1_000_000
MAX_TOTAL_TRIANGLES = 3_000_000
MAX_XML = 4 * 1024 * 1024
MAX_PROJECTION = 400 * 1024 * 1024
RECORD = struct.Struct('<12fH')


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False) + '\n').encode()


def projection(data: bytes) -> bytes:
    """Header then one [normal, vertex1, vertex2, vertex3, attribute] per line."""
    if len(data) < 84:
        raise ValueError('truncated STL header')
    count = struct.unpack_from('<I', data, 80)[0]
    if not 0 < count <= MAX_TRIANGLES or len(data) != 84 + RECORD.size * count:
        raise ValueError('STL triangle limit or framing mismatch')
    lines = [encoded({'header_hex': data[:80].hex(), 'triangles': count,
                      'layout': ['normal', 'vertex1', 'vertex2', 'vertex3', 'attribute']})]
    size = len(lines[0])
    for values in RECORD.iter_unpack(data[84:]):
        if not all(math.isfinite(v) for v in values[:12]):
            raise ValueError('nonfinite STL geometry')
        line = encoded([list(values[i:i + 3]) for i in (0, 3, 6, 9)] + [values[12]])
        size += len(line)
        if size > MAX_PROJECTION:
            raise ValueError('projection size limit')
        lines.append(line)
    text = b''.join(lines)
    if restore(text) != data:
        raise ValueError('STL projection round trip differs')
    return text


def restore(text: bytes) -> bytes:
    if len(text) > MAX_PROJECTION:
        raise ValueError('projection size limit')
    lines = text.splitlines()
    head = json.loads(lines[0])
    count = head['triangles']
    if not isinstance(count, int) or not 0 < count <= MAX_TRIANGLES or len(lines) != count + 1:
        raise ValueError('projection triangle count')
    header = bytes.fromhex(head['header_hex'])
    if len(header) != 80:
        raise ValueError('projection header length')
    result = bytearray(header + struct.pack('<I', count))
    for line in lines[1:]:
        row = json.loads(line)
        if len(row) != 5 or any(len(v) != 3 for v in row[:4]):
            raise ValueError('projection facet shape')
        values = [v for vector in row[:4] for v in vector]
        if not all(math.isfinite(v) for v in values):
            raise ValueError('nonfinite projection')
        result.extend(RECORD.pack(*values, row[4]))
    return bytes(result)


def safe_file(root: Path, name: str, limit: int) -> bytes:
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('unsafe packet path')
    target = root / path
    if any((root / PurePosixPath(*path.parts[:i])).is_symlink() for i in range(1, len(path.parts) + 1)):
        raise ValueError('symlink in packet path')
    if not target.is_file() or target.stat().st_size > limit:
        raise ValueError('missing or oversized packet file')
    return target.read_bytes()


def save(root: Path, name: str, data: bytes) -> None:
    """Derived evidence is immutable; never follow pre-existing directory links."""
    path = PurePosixPath(name)
    if path.is_absolute() or '..' in path.parts or '\\' in name:
        raise ValueError('unsafe derived path')
    for i in range(1, len(path.parts)):
        parent = root.joinpath(*path.parts[:i])
        if parent.is_symlink():
            raise ValueError('symlink in derived path')
        parent.mkdir(exist_ok=True)
    target = root / path
    if target.is_symlink():
        raise ValueError('symlink in derived path')
    if target.exists():
        if safe_file(root, name, len(data)) != data:
            raise ValueError('existing derived evidence changed')
    else:
        with target.open('xb') as stream:
            stream.write(data)


def trace(data: bytes, selected: str, names: set[str]) -> list[dict]:
    if len(data) > MAX_XML or b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise ValueError('unsupported XML declarations or size')
    tree = etree.fromstring(data, etree.XMLParser(resolve_entities=False, no_network=True))
    # Deliberately bounded format support, rather than guessing dependency semantics.
    allowed = set('robot link inertial origin mass inertia visual collision geometry mesh box cylinder sphere '
                  'material color joint parent child axis limit dynamics mimic safety_controller calibration'.split())
    refs = []
    for node in tree.iter():
        if isinstance(node, etree._Comment):
            continue
        if not isinstance(node.tag, str) or node.tag not in allowed:
            raise ValueError(f'unsupported URDF element: {node.tag}')
        if any(k in node.attrib for k in ('file', 'url')) or (
                'filename' in node.attrib and node.tag != 'mesh'):
            raise ValueError('unsupported URDF reference')
        if node.tag != 'mesh':
            continue
        literal = node.get('filename', '')
        if (not literal or literal.startswith('/') or ':' in literal or '\\' in literal
                or any(ord(c) < 32 for c in literal)):
            raise ValueError('unsupported mesh reference')
        resolved = posixpath.normpath(posixpath.join(posixpath.dirname(selected), literal))
        if not resolved.startswith('upstream/') or resolved not in names:
            raise ValueError(f'unresolved mesh reference: {literal}')
        if PurePosixPath(resolved).suffix.lower() != '.stl':
            raise ValueError('unsupported mesh format')
        scale = node.get('scale', '1 1 1')
        numbers = [float(v) for v in scale.split()]
        if len(numbers) != 3 or not all(math.isfinite(v) for v in numbers):
            raise ValueError('invalid mesh scale')
        ancestors = list(node.iterancestors())
        refs.append({'reference': literal, 'archive_path': resolved, 'line': node.sourceline,
                     'link': next((a.get('name') for a in ancestors if a.tag == 'link'), None),
                     'use': next((a.tag for a in ancestors if a.tag in ('visual', 'collision')), None),
                     'scale': scale})
    if tree.tag != 'robot' or not refs:
        raise ValueError('not a mesh-bearing plain URDF')
    return refs


def upstream_bytes(repo: Path, commit: str, name: str) -> bytes | None:
    if not re.fullmatch(r'[0-9a-f]{40}', commit) or not repo.is_dir():
        return None
    env = {**os.environ, 'GIT_NO_LAZY_FETCH': '1', 'GIT_OPTIONAL_LOCKS': '0',
           'GIT_NO_REPLACE_OBJECTS': '1'}
    try:
        size = subprocess.run(['git', 'cat-file', '-s', f'{commit}:{name}'],
                              cwd=repo, env=env, capture_output=True, timeout=30)
        if size.returncode != 0:
            return None
        if not size.stdout.strip().isdigit() or int(size.stdout) > 256 * 1024 * 1024:
            raise ValueError('upstream blob size limit')
        p = subprocess.run(['git', '--no-pager', 'show', f'{commit}:{name}'],
                           cwd=repo, env=env, capture_output=True, timeout=30)
        return p.stdout if p.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def derive(root: Path, source: dict, repository: str, cache: Path, write: bool = False) -> dict:
    """Recompute from original member bytes; verify mode also checks saved projections."""
    inventory = json.loads(safe_file(root, source['inventory'], 16 * 1024 * 1024))
    if inventory['members'] != source['members'] or inventory['archive']['sha256'] != source['metadata']['sha256']:
        raise ValueError('inventory differs from bound source facts')
    members = {}
    total = 0
    if len(inventory['members']) > 20000:
        raise ValueError('member count limit')
    for row in inventory['members']:
        name = row['archive_path']
        if name in members:
            raise ValueError('duplicate archive member')
        p = PurePosixPath(name)
        if p.is_absolute() or '..' in p.parts or '\\' in name:
            raise ValueError('unsafe archive name')
        if not isinstance(row['bytes'], int) or row['bytes'] < 0:
            raise ValueError('invalid member size')
        total += row['bytes']
        if total > 2 * 1024 * 1024 * 1024:
            raise ValueError('packet size limit')
        data = safe_file(root, row['file'], 256 * 1024 * 1024)
        if len(data) != row['bytes'] or sha(data) != row['sha256']:
            raise ValueError('original member changed')
        members[name] = row
    selected = 'upstream/' + source['metadata']['upstream_file']
    if selected not in members:
        raise ValueError('selected URDF absent')
    refs = trace(safe_file(root, members[selected]['file'], MAX_XML), selected, set(members))
    directory = f'source-geometry/v{SCHEMA}/{source["metadata"]["sha256"]}'
    repo = cache / re.sub(r'[^a-z0-9]+', '-', repository.lower()).strip('-')
    comparisons = []
    for name, row in sorted(members.items()):
        if not name.startswith('upstream/'):
            continue
        original = safe_file(root, row['file'], 256 * 1024 * 1024)
        pinned = upstream_bytes(repo, source['metadata']['upstream_commit'], name[len('upstream/'):])
        comparisons.append({'archive_path': name, 'sha256': sha(original),
                            'pinned_sha256': sha(pinned) if pinned is not None else None})
        if pinned is not None and pinned != original:
            raise ValueError('upstream bytes differ')
    meshes, triangles = [], 0
    for index, name in enumerate(sorted({r['archive_path'] for r in refs})):
        row = members[name]
        original = safe_file(root, row['file'], 84 + 50 * MAX_TRIANGLES)
        count = struct.unpack_from('<I', original, 80)[0] if len(original) >= 84 else 0
        triangles += count
        if triangles > MAX_TOTAL_TRIANGLES:
            raise ValueError('total triangle limit')
        text = projection(original)
        file = f'{directory}/{index:05d}.jsonl'
        if write:
            save(root, file, text)
        elif safe_file(root, file, MAX_PROJECTION) != text:
            raise ValueError('projection changed')
        meshes.append({'archive_path': name, 'original_sha256': row['sha256'],
                       'projection': file, 'projection_sha256': sha(text), 'triangles': count})
    return {'schema': SCHEMA, 'repository': repository, 'commit': source['metadata']['upstream_commit'],
            'archive_sha256': source['metadata']['sha256'], 'references': refs, 'meshes': meshes,
            'upstream': comparisons, 'upstream_verified': bool(comparisons) and all(
                r['sha256'] == r['pinned_sha256'] for r in comparisons)}


def encoded_closure(report: dict) -> bytes:
    """Keep the exhaustive reference map pageable by line-based review tools."""
    return (json.dumps(report, sort_keys=True, indent=2, allow_nan=False) + '\n').encode()


def prepare(root: Path, source: dict, repository: str, cache: Path) -> dict:
    try:
        report = derive(root, source, repository, cache, write=True)
        data = encoded_closure(report)
        # Upstream availability can change without changing the archive or geometry.
        # Keep each receipt immutable while allowing a later verified receipt.
        file = f'source-geometry/v{SCHEMA}/{source["metadata"]["sha256"]}/closure-{sha(data)}.json'
        save(root, file, data)
        return {'schema': SCHEMA, 'file': file, 'sha256': sha(data), 'repository': repository,
                'status': 'verified' if report['upstream_verified'] else 'unverified',
                'references': len(report['references']), 'meshes': len(report['meshes'])}
    except Exception as exc:
        return {'schema': SCHEMA, 'status': 'unavailable', 'error': str(exc)[:400]}


def verify(root: Path, source: dict, cache: Path) -> dict:
    geometry = source.get('geometry') or {}
    if geometry.get('schema') != SCHEMA or geometry.get('status') != 'verified':
        raise ValueError('source geometry or upstream comparison unverified')
    report = derive(root, source, geometry['repository'], cache)
    data = safe_file(root, geometry['file'], 16 * 1024 * 1024)
    if not report['upstream_verified'] or data != encoded_closure(report) or sha(data) != geometry['sha256']:
        raise ValueError('source geometry evidence differs')
    return report

"""Reference images for the independent visual reviewer.

The reviewer compares our renders with pictures the production side did not make:
  photo     GRI's listing photo (cut-out from the maker's website)
  maker     images published on the maker's own product / spec pages (og:image and product <img>)
  commons   Wikimedia Commons photos found by a plain "<maker> <model>" search
  upstream  the render that the model's authors ship with the source repository: same engineering
            model, so it checks the conversion, not the identity

Every file is listed in refs.json with the page it came from. Picking the right picture is left to
the reviewer: a maker page can show a different variant, so the kind and page are always stated.
CPU only (urllib + Pillow).
"""
from __future__ import annotations

import html
import io
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

from PIL import Image

from ..sources.gri_db import rest

UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) GRI-review/1'
SKIP = re.compile(r'logo|icon|favicon|sprite|avatar|flag|qrcode|qr-code|wechat|weixin|badge|placeholder|pixel|/collect|fmt=gif|\.svg|\.gif', re.I)
MAX_SIDE = 1000


def _get(url: str, timeout: int = 20) -> bytes:
    req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept-Language': 'en,zh;q=0.8'})
    return urllib.request.urlopen(req, timeout=timeout).read()


def _image(data: bytes) -> Image.Image | None:
    try:
        im = Image.open(io.BytesIO(data))
        im.load()
    except Exception:
        return None
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGBA', im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return im.convert('RGB')


def _ok(im: Image.Image | None) -> bool:
    return bool(im) and min(im.size) >= 280 and 0.3 <= im.width / im.height <= 3.5


def tokens(name: str) -> list[str]:
    """Distinctive pieces of the model name ('CR5AF' -> ['cr5af', 'cr5'], 'Lite3' -> ['lite3'])."""
    t = [w for w in re.split(r'[^a-z0-9]+', name.lower()) if len(w) >= 2]
    return t + [w.rstrip('abcdefghijklmnopqrstuvwxyz') for w in t if re.search(r'\d[a-z]+$', w)]


def other_model(page: str, toks: list[str]) -> str | None:
    """Model-like word in the page address that is not this robot ('ufactory-850' on an xArm 7 listing)."""
    path = urllib.parse.urlparse(page or '').path.lower()
    if not path.strip('/') or any(t in path for t in toks):
        return None
    words = [w for w in re.split(r'[^a-z0-9]+', path.rstrip('/').split('/')[-1]) if re.search(r'\d', w) and len(w) <= 8]
    return words[0] if words else None


def page_images(page: str, toks: list[str]) -> list[tuple[int, str]]:
    """(score, absolute image url) candidates on one web page, best first."""
    try:
        doc = _get(page).decode('utf-8', 'replace')
    except Exception:
        return []
    found: dict[str, int] = {}
    for m in re.finditer(r'<meta[^>]+(?:property|name)=["\'](?:og:image|twitter:image)["\'][^>]*>', doc, re.I):
        u = re.search(r'content=["\']([^"\']+)', m.group(0))
        if u:
            found[u.group(1)] = max(found.get(u.group(1), 0), 3)
    for m in re.finditer(r'<img\b[^>]*>', doc, re.I):
        tag = m.group(0)
        srcs = re.findall(r'(?:data-src|data-original|src)=["\']([^"\']+)', tag)
        srcset = re.search(r'srcset=["\']([^"\']+)', tag)
        if srcset:
            srcs.append(srcset.group(1).split(',')[-1].strip().split(' ')[0])
        alt = (re.search(r'alt=["\']([^"\']*)', tag) or [None, ''])[1]
        for s in srcs:
            hay = (s + ' ' + alt).lower()
            score = 2 * any(t in hay for t in toks)
            found[s] = max(found.get(s, 0), score)
    out = []
    for u, s in found.items():
        u = urllib.parse.urljoin(page, html.unescape(u.strip()))
        if u.startswith('http') and not SKIP.search(u):
            out.append((s, u))
    return sorted(out, key=lambda x: -x[0])


def commons(query: str, n: int = 2) -> list[tuple[str, str]]:
    """(image url, file page) from Wikimedia Commons for a plain text search."""
    q = urllib.parse.urlencode({'action': 'query', 'format': 'json', 'generator': 'search', 'gsrnamespace': 6,
                                'gsrsearch': query, 'gsrlimit': 6, 'prop': 'imageinfo',
                                'iiprop': 'url|size|mime', 'iiurlwidth': MAX_SIDE})
    try:
        data = json.loads(_get('https://commons.wikimedia.org/w/api.php?' + q))
    except Exception:
        return []
    pages = sorted((data.get('query') or {}).get('pages', {}).values(), key=lambda p: p.get('index', 99))
    out = []
    for p in pages:
        ii = (p.get('imageinfo') or [{}])[0]
        if ii.get('mime') in ('image/jpeg', 'image/png') and ii.get('thumburl'):
            out.append((ii['thumburl'], ii.get('descriptionurl', '')))
    return out[:n]


def upstream_renders(entry: dict) -> list[Path]:
    from ..sources.resolve import resolve
    try:
        res = resolve(entry['src'])
    except Exception:
        return []
    pics = sorted(p for p in res.path.parent.glob('*.png') if p.stat().st_size > 20_000)
    same = [p for p in pics if p.stem.lower() in res.path.stem.lower() or res.path.stem.lower() in p.stem.lower()]
    return (same or pics)[:1]


def maker_pages(robot: dict) -> list[str]:
    site = ((robot.get('companies') or {}).get('website') or '').lower()
    dom = urllib.parse.urlparse(site).netloc.removeprefix('www.')
    pages = [robot['image_source_url']] if robot.get('image_source_url') else []
    if robot.get('id'):
        rows = rest('GET', f"robot_specs?select=sources(url)&robot_id=eq.{robot['id']}&is_current=eq.true")
        for r in rows:
            u = (r.get('sources') or {}).get('url')
            if u and u not in pages and (not dom or dom in u.lower()) and not u.lower().endswith('.pdf'):
                pages.append(u)
    pages = pages[:3]
    if site and site not in pages:
        pages.append(site)  # last resort: the maker's home page
    return pages


def collect(entry: dict, robot: dict, out: Path, max_maker: int = 2) -> list[dict]:
    d = out / 'refs'
    d.mkdir(parents=True, exist_ok=True)
    for f in d.glob('*'):
        f.unlink()
    refs: list[dict] = []

    def keep(im: Image.Image, kind: str, src: str, page: str, note: str) -> None:
        im.thumbnail((MAX_SIDE, MAX_SIDE))
        f = d / f'{len(refs) + 1:02d}-{kind}.jpg'
        im.save(f, quality=88)
        refs.append({'file': f'refs/{f.name}', 'kind': kind, 'image_url': src, 'page': page, 'note': note})

    name = robot.get('name_en') or ''
    toks = tokens(name)

    def warn(page: str) -> str:
        w = other_model(page, toks)
        return f" WARNING: the source page address names '{w}', which may be a different product" if w else ''
    if robot.get('image_url'):
        try:
            im = _image(_get(robot['image_url'], 60))
            if im:
                src = robot.get('image_source_url') or ''
                keep(im, 'photo', robot['image_url'], src,
                     "GRI listing photo, cut out from the maker's website; may show another variant or a costume" + warn(src))
        except Exception:
            pass
    seen = {r['image_url'] for r in refs}
    got = 0
    home = ((robot.get('companies') or {}).get('website') or '').lower()
    # images that also appear on the home page are site-wide banners (e.g. a quadruped og:image on an arm page)
    banners = {u for _, u in page_images(home, [])} if home else set()
    for page in maker_pages(robot):
        if page == home and got:
            break
        for score, u in page_images(page, toks)[:8]:
            if got >= max_maker or u in seen:
                continue
            if page != home and u in banners and not any(t in u.lower() for t in toks):
                continue
            seen.add(u)
            try:
                im = _image(_get(u))
            except Exception:
                continue
            if _ok(im) and (score > 0 or (got == 0 and page != home)):
                keep(im, 'maker', u, page, "image published on the maker's page (product shot, may be a variant or an accessory)" + warn(page))
                got += 1
        if got >= max_maker:
            break
    maker = (robot.get('companies') or {}).get('name_en') or ''
    for u, page in commons(f'"{maker}" {name}' if maker else name, 1):
        try:
            im = _image(_get(u))
        except Exception:
            continue
        if _ok(im):
            keep(im, 'commons', u, page, 'Wikimedia Commons search result: check that it really is this robot')
    for p in upstream_renders(entry):
        im = _image(p.read_bytes())
        if im:
            keep(im, 'upstream', p.name, entry['src'],
                 "render shipped with the source model by its authors (same engineering model, not a photo)")
    (out / 'refs.json').write_text(json.dumps(refs, indent=1))
    return refs

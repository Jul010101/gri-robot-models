"""Independent review of an official configurator: editions, options, rules and the 3D assemblies a
visitor sees for each selection.

    python -m gri_models.review.config packet <robot-slug>
    python -m gri_models.review.config review <robot-slug> [--model M] [--retry-uncertain]
                                       both roles, fresh sessions; --retry-uncertain asks again when the
                                       last review of this version could not decide (never after a fail)
    python -m gri_models.review.config decide <robot-slug> [--publish]
    python -m gri_models.review.config recheck [--publish]
                                       every configurator again; reviewed and decided only when
                                       its rows or one of its 3D models changed since the review

review/config-<slug>/
  config.json       the rows as stored (what the page would show), with source URLs and verbatim quotes
  selections.json   every reachable selection -> assembly shown, caption (website configLogic, headless)
  assemblies.png    front / perspective / close-up of every assembly, labelled with its option set
  facts.json        identity, rows, assemblies (joint names from the source files), deterministic checks
  sources/          maker PDFs the rows cite (the cited pages, unchanged) with their extracted text, because the
                    reviewers' fetch tool cannot read PDFs

Roles: config_truth (each edition/option/rule against the maker's own pages) and config_visual (do
the assemblies show the selected hardware, is every caption honest). Gates A, D, E, F, as required by
the website publication service for kind 'config'.
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

from PIL import Image, ImageDraw

from ..sources.gri_db import rest
from . import gates, reviewers, state

ROOT = Path(__file__).resolve().parents[2]
from .. import WEBSITE as SITE
PIPELINE_CONFIGS = ROOT.parent / 'pipeline' / 'configs'
SRC = 'sources!source_id(url,title)'


def folder(slug: str) -> Path:
    return ROOT / 'review' / f'config-{slug}'


def rows(slug: str) -> dict:
    r = rest('GET', f'robots?select=id,slug,name_en,status,companies(name_en,website)&slug=eq.{slug}')[0]
    rid = r['id']
    eds = rest('GET', f'robot_editions?select=key,name_en,summary_en,revision,is_default,rank,price_low_usd,price_high_usd,'
                      f'price_local,price_note,source_quote,grade,status,{SRC}&robot_id=eq.{rid}&status=neq.archived&order=rank')
    ops = rest('GET', f'robot_options?select=key,grp,label_en,detail_en,kind,editions,standard_in,price_usd,price_local,'
                      f'price_note,conditions,source_quote,grade,status,{SRC},component:robots!component_id(slug,name_en)'
                      f'&robot_id=eq.{rid}&status=neq.archived&order=rank')
    rules = rest('GET', f'robot_option_rules?select=option_key,rule,target_key,status,{SRC}&robot_id=eq.{rid}&status=neq.archived')
    assets = rest('GET', f'model_assets?select=key,options,status&robot_id=eq.{rid}&status=neq.archived')
    return {'robot': r, 'editions': eds, 'options': ops, 'rules': rules, 'assets': assets}


def catalog_assets(slug: str) -> list[str]:
    """Assemblies the catalog defines for this robot. New ones have no database row until they are published,
    yet they must be reviewed together with the configuration that will show them."""
    from catalog import CATALOG
    return [e['asset'] for e in CATALOG if e.get('asset') and e['gri'] == slug and (ROOT / 'robots' / e['asset'] / 'manifest.json').exists()]


def pinned(m: dict, facts: dict) -> dict:
    """Where the reviewer can read the exact source revision. A repository's default branch may be older or newer
    than the commit the model was built from (xarm_ros2 master lacks the BIO gripper argument the pinned commit has)."""
    p = m.get('provenance') or {}
    repo, commit, file = p.get('repository') or '', p.get('commit'), p.get('file')
    out = {'source_repository': repo or None, 'source_commit': commit}
    gh = re.match(r'https://github\.com/([^/]+/[^/]+?)(?:\.git)?/?$', repo)
    if gh and commit and file:
        out['source_file_at_commit'] = f'https://raw.githubusercontent.com/{gh.group(1)}/{commit}/{file}'
    names = ((facts.get('asset') or {}).get('names_inside_file') or {})
    if names.get('xacro_arguments_used'):
        out['xacro_arguments_used'] = names['xacro_arguments_used']
    return out


def assemblies(slug: str, assets: list[dict]) -> list[dict]:
    out = []
    keys = {a['key'] for a in assets} | set(catalog_assets(slug))
    for key in [slug] + sorted(keys):
        m = json.loads((ROOT / 'robots' / key / 'manifest.json').read_text())
        facts = json.loads((ROOT / 'review' / key / 'facts.json').read_text()) if (ROOT / 'review' / key / 'facts.json').exists() else {}
        st = state.get(key) or {}
        out.append({'key': 'base' if key == slug else key, 'model_key': key, 'options': sorted(m.get('options') or []),
                    'variant': m.get('variant'), 'source_file': m['provenance'].get('file'), 'source': m.get('source'),
                    **pinned(m, facts),
                    'joints': [j['name'] for j in m.get('joints') or []], 'model_stage': st.get('stage'),
                    'model_version': state.version(key), 'components': (facts.get('measured') or {}).get('components'),
                    **({'not_shown': sorted(m['not_shown'])} if m.get('not_shown') else {}),
                    **({'limitations': [x['en'] for x in m['limitations']]} if m.get('limitations') else {}),
                    **({'claims_to_verify': facts['asset']['claims_to_verify']}
                       if (facts.get('asset') or {}).get('claims_to_verify') else {})})
    return out


def sheet(out: Path, asm: list[dict]) -> Path:
    W, H, pad = 420, 400, 36
    img = Image.new('RGB', (W * 3, (H + pad) * len(asm)), 'white')
    d = ImageDraw.Draw(img)
    for i, a in enumerate(asm):
        y = i * (H + pad)
        d.text((8, y + 8), f"{a['key']}  options={','.join(a['options']) or '-'}  ({a['variant']})", fill='black')
        rd = ROOT / 'review' / a['model_key'] / 'renders'
        picks = [rd / 'front.png', rd / 'perspective.png'] + sorted(rd.glob('closeup-*.png'))[:1]
        for j, p in enumerate(picks[:3]):
            if p.exists():
                im = Image.open(p).convert('RGB')
                im.thumbnail((W, H))
                img.paste(im, (j * W, y + pad))
    p = out / 'assemblies.png'
    img.save(p)
    return p


def checks(data: dict, sel: dict, asm: list[dict]) -> list[dict]:
    eds = {e['key'] for e in data['editions']}
    ops = {o['key']: o for o in data['options']}
    out = []

    def add(cid, ok, detail):
        out.append({'id': cid, 'ok': bool(ok), 'detail': detail})
    unsourced = [f"edition {e['key']}" for e in data['editions'] if not (e.get('sources') and e.get('source_quote'))]
    unsourced += [f"option {o['key']}" for o in data['options'] if not (o.get('sources') and o.get('source_quote'))]
    add('every-row-sourced', not unsourced, ', '.join(unsourced) or 'every edition and option has a source URL and a verbatim quote')
    badref = [o['key'] for o in data['options'] for e in (o.get('editions') or []) + (o.get('standard_in') or []) if e not in eds]
    badref += [r['option_key'] for r in data['rules'] if r['option_key'] not in ops or
               (r['target_key'] not in ops and r['target_key'].removeprefix('edition:') not in eds)]
    add('references-resolve', not badref, ', '.join(badref) or 'option editions and rule targets exist')
    add('one-default-edition', sum(bool(e['is_default']) for e in data['editions']) == 1 or not data['editions'], 'exactly one default edition')
    rows_ = sel['rows']
    leak = [r for r in rows_ if set(r['picks']) & set(r['unavailable'])]
    add('no-unavailable-picks', not leak, f'{len(leak)} reachable selections contain an option not offered in their edition')
    none = [r for r in rows_ if not r['shows']]
    add('every-selection-has-3d', not none, f'{len(rows_)} reachable selections, {len(none)} without a 3D assembly')
    known = lambda k: k in ops or (k.startswith('edition:') and k[8:] in eds)  # body of one edition
    badasm = [a['key'] for a in asm if not all(known(k) for k in a['options'] + a.get('not_shown', []))]
    add('assembly-options-known', not badasm, ', '.join(badasm) or 'every assembly option is a configurator option or edition')
    base = next(a for a in asm if a['key'] == 'base')
    add('base-model-reviewed', base['model_stage'] in ('ready_to_publish', 'published'), f"base model stage: {base['model_stage']}")
    waiting = [f"{a['key']} ({a['model_stage']})" for a in asm if a['key'] != 'base' and a['model_stage'] not in ('ready_to_publish', 'published')]
    add('assemblies-reviewed', not waiting, ', '.join(waiting) or 'every assembly model passed its own review')
    return out


def version_of(data: dict, asm: list[dict]) -> str:
    # publication status is not content: publishing must not change the reviewed version
    content = {k: [{f: v for f, v in row.items() if f != 'status'} for row in data[k]] for k in ('editions', 'options', 'rules')}
    content['assemblies'] = [(a['key'], a['options'], a['model_version']) for a in asm]
    return hashlib.sha256(json.dumps(content, sort_keys=True, default=str).encode()).hexdigest()[:12]


def packet(slug: str) -> dict:
    out = folder(slug)
    out.mkdir(parents=True, exist_ok=True)
    data = rows(slug)
    asm = assemblies(slug, data['assets'])
    cfg = {'editions': [{'key': e['key'], 'isDefault': e['is_default']} for e in data['editions']],
           'options': [{'key': o['key'], 'grp': o['grp'], 'editions': o['editions'], 'standardIn': o['standard_in'] or [],
                        'label': o['label_en']} for o in data['options']],
           'rules': [{'option': r['option_key'], 'rule': r['rule'], 'target': r['target_key']} for r in data['rules']],
           'assemblies': [{'key': a['key'], 'options': a['options'], 'variant': a['variant'],
                           **({'notShown': a['not_shown']} if a.get('not_shown') else {}),
                           **({'limitations': a['limitations']} if a.get('limitations') else {})} for a in asm]}
    (out / 'logic-input.json').write_text(json.dumps(cfg, indent=1))
    p = subprocess.run(['node', '--no-warnings', '--experimental-strip-types', 'scripts/config-check.ts', str(out / 'logic-input.json')],
                       cwd=SITE, capture_output=True, text=True, timeout=120)
    sel = json.loads(p.stdout)
    (out / 'selections.json').write_text(json.dumps(sel, indent=1))
    (out / 'config.json').write_text(json.dumps({k: data[k] for k in ('editions', 'options', 'rules')}, indent=1, ensure_ascii=False))
    sheet(out, asm)
    r = data['robot']
    facts = {'key': f'config:{slug}', 'version': version_of(data, asm),
             'robot': {'slug': slug, 'name': r['name_en'], 'maker': (r.get('companies') or {}).get('name_en'),
                       'maker_website': (r.get('companies') or {}).get('website'), 'page': f'https://globalrobotindex.com/en/robots/{slug}'},
             'assemblies': asm, 'technical_checks': checks(data, sel, asm)}
    src = PIPELINE_CONFIGS / f'{slug}.json'
    if src.exists():
        spec = json.loads(src.read_text())
        facts['combination_basis'] = spec.get('combination')
        docs = documents(spec.get('sources') or {}, out)
        if docs:
            facts['source_documents'] = docs
    (out / 'facts.json').write_text(json.dumps(facts, indent=1, ensure_ascii=False))
    return facts


def documents(sources: dict, out: Path) -> list[dict]:
    """Maker PDFs (datasheets, user guides) cited by the configuration. The reviewer's fetch tool cannot read PDFs,
    so the pipeline downloads each one from the maker's address, keeps the pages the configuration file lists
    (all pages when it lists none) unchanged, and writes the text pypdf extracts from them next to it."""
    from pypdf import PdfReader, PdfWriter
    from .references import _get
    d = out / 'sources'
    shutil.rmtree(d, ignore_errors=True)
    docs = []
    for key, s in sorted(sources.items()):
        if not s.get('document'):
            continue
        d.mkdir(exist_ok=True)
        # one download per document per week, shared by every packet that cites it
        cached = ROOT / 'cache' / 'documents' / (hashlib.sha256(s['url'].encode()).hexdigest()[:20] + '.pdf')
        if cached.exists() and time.time() - cached.stat().st_mtime < 7 * 86400:
            data = cached.read_bytes()
        else:
            data = _get(s['url'], 600)
            cached.parent.mkdir(parents=True, exist_ok=True)
            cached.write_bytes(data)
        pdf = PdfReader(io.BytesIO(data))
        pages = s.get('pages') or list(range(1, len(pdf.pages) + 1))
        w = PdfWriter()
        text = []
        for n in pages:
            w.add_page(pdf.pages[n - 1])
            text.append(f'--- page {n} of {len(pdf.pages)} ---\n{pdf.pages[n - 1].extract_text() or ""}')
        with open(d / f'{key}.pdf', 'wb') as f:
            w.write(f)
        (d / f'{key}.txt').write_text('\n\n'.join(text))
        docs.append({'source': key, 'url': s['url'], 'title': s.get('title'), 'pdf': f'sources/{key}.pdf', 'text': f'sources/{key}.txt',
                     'pages': pages, 'total_pages': len(pdf.pages), 'sha256': hashlib.sha256(data).hexdigest(),
                     'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())})
    return docs


TRUTH = {
    'identity': 'Every edition really is an edition of this exact robot (maker, model, generation).',
    'editions_supported': "Each edition's name, summary and price match the cited source.",
    'options_supported': 'Each option exists as described on the cited source, with the cited quote present (or an exact translation).',
    'availability_by_edition': 'Each option is offered/standard in exactly the editions the source says.',
    'rules_supported': 'Each requires/excludes rule is stated by the source.',
    'prices_supported': ("Every price shown is one the maker publishes for that edition or option; nothing taken from resellers. "
                         "A null price shows no figure: with price_note 'quote-only' the page says to contact sales (the maker asks for a quote), "
                         "with 'not-listed' it says to see the maker for the price (GRI could not check a model price). "
                         "Judge whether that wording fits the maker's page, not whether a hidden price could be found."),
    'nothing_invented': ('No option, edition, accessory or compatibility claim lacks a manufacturer source. Options the maker lists '
                         'as individually optional for an edition may be combined unless the maker documents a restriction '
                         '(facts.json combination_basis gives the maker evidence used for combining them); count a combination '
                         'as invented only when maker documentation contradicts it.'),
}
VISUAL = {
    'assembly_geometry_matches': "Each assembly image and joint list shows exactly the hardware its option set says (e.g. three-finger hands only for 'dex3-1', extra waist/wrist joints only when its option set lists them). An entry 'edition:<key>' means the assembly is that edition's own body: its joints must match the DoF the maker documents for that edition. 'not_shown' lists standard equipment the assembly lacks; captions must then name it.",
    'selection_mapping': 'For every selection in selections.json the assembly shown is the closest correct one.',
    'captions_honest': "selections.json 'caption' is the exact English text shown under the 3D view. When a selection has no exact 3D match, the caption says so and names the differences, so the page never implies the 3D shows the selected hardware when it does not.",
    'identity': 'All assemblies are the same robot model and generation as the listing.',
}


def _prompt(role: str, facts: dict) -> str:
    r = facts['robot']
    crit = TRUTH if role == 'config_truth' else VISUAL
    head = (f"Independent review of the OFFICIAL CONFIGURATOR for {r['maker']} {r['name']} on Global Robot Index ({r['page']}).\n"
            "The configurator may only offer editions and options the manufacturer itself documents. Files in this folder: "
            "config.json (the rows the page shows, each with its source URL and verbatim quote), selections.json (every selection a "
            "visitor can reach and the 3D assembly the page then shows), facts.json (assemblies with their option sets and joint names, "
            "deterministic checks, and combination_basis: the maker evidence for combining options). Read them fully. They contain no "
            "verdicts.\nYour fetch tool cannot read PDF files. When facts.json lists source_documents, the pipeline downloaded each of "
            "those maker PDFs from the address given and kept the listed pages unchanged (sources/<key>.pdf, with the text pypdf "
            "extracted from them in sources/<key>.txt). Read those files as the cited source; every other source you fetch yourself.\n"
            "Each assembly names its source_commit and source_file_at_commit: the exact revision of the maker's model file it "
            "was built from (with xacro_arguments_used when the file is a xacro). Check model files at that commit; a repository's "
            "default branch may be older or newer.\nAn assembly may list claims_to_verify: statements about its source files with the "
            "file or page that shows them. A claim is not evidence until you open that file or page and see it; an unconfirmed claim "
            "counts for nothing and a false one is a defect.\n")
    if role == 'config_truth':
        task = ("Verify every edition, option, rule and price against the cited manufacturer page(s) yourself with webfetch "
                f"(start with the source URLs in config.json and {r['maker_website']}). Report each unsupported row as a defect "
                "naming its key. Reseller pages are not acceptable evidence.\n")
    else:
        task = ("Attached: assemblies.png (front, perspective and a close-up render of each assembly, labelled with its option set). "
                "Open renders in ../<model_key>/renders/ when you need detail. Check that each assembly shows the hardware its option "
                "set claims and that every selection maps to a sensible assembly with honest captions.\n")
    return (head + task + "\nEvaluate each criterion with pass, fail or uncertain:\n" + reviewers._criteria(crit) +
            "\nA fail needs a concrete defect (row key or selection). verdict = fail if any criterion fails; uncertain if you could not "
            "check the sources; otherwise pass.\n\nReply with only this JSON:\n" + reviewers._schema(crit))


def review(slug: str, model: str | None = None, retry_uncertain: bool = False) -> None:
    out = folder(slug)
    facts = json.loads((out / 'facts.json').read_text())
    for role in ('config_truth', 'config_visual'):
        last = gates.latest(f'config-{slug}', role, facts['version'])
        if last and not (retry_uncertain and (last.get('result') or {}).get('verdict') == 'uncertain'):
            continue
        files = [out / 'assemblies.png'] if role == 'config_visual' else []
        rec = reviewers.run(role, f'config-{slug}', _prompt(role, facts), files, model, version=facts['version'], folder=out)
        res = rec['result'] or {}
        bad = [f"{c}={x.get('result')}" for c, x in (res.get('criteria') or {}).items() if x.get('result') != 'pass']
        print(f"{role}: {res.get('verdict', 'NO RESULT')} {rec['seconds']}s {rec['model']} tools={len(rec['tools_used'])} {' '.join(bad)} "
              f"{'; '.join(rec['errors'])[:200]}", flush=True)


def evaluate(slug: str) -> tuple[dict, str, str, str]:
    out = folder(slug)
    facts = json.loads((out / 'facts.json').read_text())
    v = facts['version']
    tr, vi = gates.latest(f'config-{slug}', 'config_truth', v), gates.latest(f'config-{slug}', 'config_visual', v)
    det = ['deterministic']
    by = [x['model'] for x in (tr, vi) if x]

    def crit(rev, name):
        return gates._crit(rev, name)

    def g(names_tr, names_vi, extra_ok=True, extra_note=''):
        res = [crit(tr, n) for n in names_tr] + [crit(vi, n) for n in names_vi]
        ok = False if 'fail' in res or not extra_ok else None if any(x != 'pass' for x in res) else True
        bad = [f'{n}={crit(tr, n)}' for n in names_tr if crit(tr, n) != 'pass'] + [f'{n}={crit(vi, n)}' for n in names_vi if crit(vi, n) != 'pass']
        return gates._g(ok, '; '.join(([extra_note] if extra_note else []) + bad) or 'pass', by)
    chk = {c['id']: c for c in facts['technical_checks']}
    fails = [f"{c['id']}: {c['detail']}" for c in chk.values() if not c['ok']]
    G = {'A': g(['identity'], ['identity']),
         'D': g([], ['selection_mapping', 'captions_honest', 'assembly_geometry_matches'], not fails, '; '.join(fails)),
         'E': g(['editions_supported', 'options_supported', 'availability_by_edition', 'rules_supported', 'prices_supported',
                 'nothing_invented'], [], chk['every-row-sourced']['ok'] and chk['references-resolve']['ok'])}
    fam = {x['family'] for x in (tr, vi) if x}
    conflict = bool(tr and vi) and {tr['result']['verdict'], vi['result']['verdict']} == {'pass', 'fail'}
    G['F'] = gates._g((not (fam & gates.PRODUCTION_FAMILIES) and tr['session'] != vi['session'] and not conflict) if tr and vi else None,
                      f"truth {tr['model'] + ' ' + tr['result']['verdict'] if tr else 'missing'}; visual "
                      f"{vi['model'] + ' ' + vi['result']['verdict'] if vi else 'missing'}" + ('; reviewers disagree' if conflict else ''), by)
    if not (tr and vi):
        stage = 'awaiting_review'
    elif any(x['pass'] is False for x in G.values()):
        stage = 'corrections_required'
    elif any(x['pass'] is None for x in G.values()):
        stage = 'evidence_insufficient'
    else:
        stage = 'ready_to_publish'
    reason = '; '.join(f"{k}: {x['note']}" for k, x in G.items() if x['pass'] is not True)[:900] or 'all configurator gates passed'
    return G, stage, reason, v


def decide(slug: str, publish: bool = False) -> None:
    G, stage, reason, v = evaluate(slug)
    rid = rest('GET', f'robots?select=id&slug=eq.{slug}')[0]['id']
    key = f'config:{slug}'
    cur = state.get(key)
    if cur and cur['stage'] == 'published' and cur['version'] == v:
        print(f'{key}: already published ({v})')
        return
    state.transition(key, 'config', rid, stage, version=v, gates=G, reason=reason, actor='gates', actor_kind='pipeline')
    print(f'{key}: {stage} {v} ' + ' '.join(f"{k}={'pass' if x['pass'] else 'FAIL' if x['pass'] is False else 'open'}" for k, x in G.items()))
    if publish and stage == 'ready_to_publish':
        if packet(slug)['version'] != v:  # rows changed after the review: review again
            print(f'{key}: rows changed since review, not published')
            return
        from .run import SITE as LIVE, _http, service
        r = service(LIVE, key, 'publish', v)
        print(f"{key}: {r.get('message')}")
        if r.get('ok') and r.get('changed', True):
            for _ in range(6):
                code, raw = _http('GET', f'{LIVE}/en/robots/{slug}?smoke={v}')
                if code == 200 and b'id="configure"' in raw:
                    print(f'{key}: smoke ok')
                    return
                import time
                time.sleep(10)
            print(f"{key}: SMOKE FAILED -> {service(LIVE, key, 'withdraw', reason='configurator missing on the live page').get('message')}")


def recheck(publish: bool = False) -> None:
    """Every configurator that has a state is derived again from the live rows and the live 3D
    models. A new version of a model in one of its assemblies (or a changed row) gives the packet a
    new version: both reviewers look at it again and the gates decide. The live configuration stays
    on the page meanwhile; a failure shows up as an exception on /api/admin."""
    for s in rest('GET', 'asset_states?select=key,stage,version&kind=eq.config&order=key'):
        slug = s['key'].split(':', 1)[1]
        try:
            v = packet(slug)['version']
            if s['stage'] == 'published' and s['version'] == v:
                print(f"{s['key']}: unchanged ({v})", flush=True)
                continue
            print(f"{s['key']}: {s['version']} -> {v}, reviewing again", flush=True)
            review(slug)
            decide(slug, publish)
        except Exception as ex:  # one configurator must not stop the others
            print(f"{s['key']}: ERROR {type(ex).__name__}: {str(ex)[:200]}", flush=True)


def main(argv: list[str]) -> None:
    cmd = argv[0]
    if cmd == 'recheck':
        recheck('--publish' in argv)
        return
    slug = argv[1]
    if cmd == 'packet':
        f = packet(slug)
        print(json.dumps({'version': f['version'], 'checks': f['technical_checks']}, indent=1))
    elif cmd == 'review':
        review(slug, argv[argv.index('--model') + 1] if '--model' in argv else None, '--retry-uncertain' in argv)
    elif cmd == 'decide':
        decide(slug, '--publish' in argv)


if __name__ == '__main__':
    main(sys.argv[1:])

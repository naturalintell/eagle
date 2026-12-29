#!/usr/bin/env python3
"""Write the whole corpus as Eagle programs, one for each section, with the indexes that `eagle` uses to find them.

    python3 scripts/corpus.py SOURCE OUT [--text law.sqlite] [--sections FOLDER] [--parsed FOLDER] [--only us/usc,ca/code]

SOURCE is a folder with the structured law: sections, references and rules. The folder of `--sections` has the law of further states as
text, one line of JSON for each section; `read_law.py` writes down its rules. OUT gets a folder for each body of law:

    code/N.law    40 sections each, as Eagle programs; a line `-- @ us/usc/29/2102` begins a section
    text/N.txt    the official words of the same sections, where they are at hand
    links/N.jsonl what each section cites, what cites it, and the exemptions and penalties that stand elsewhere
    toc/N.tsv     256 sections each: name, citation, status, number of rules, heading
    words/N.tsv, names/N.tsv, folders.tsv   how to find a section by words or by number
    parts.tsv                       the chapters of the United States Code: title, number, name, first and last section, how many
"""
import collections, glob, hashlib, itertools, json, math, os, pickle, re, shutil, sqlite3, subprocess, sys, time
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from multiprocessing import Pool, Process
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import law_code, read_law
from numerals import figures
from places import FOLDERS, STATES, cite, link

TOK = re.compile(r'"(?:[^"\\]|\\.)*"|[⟨⟩\[\]{}(),]|:=|(?:«[^»]*»|[^\s,⟨⟩\[\]{}()"«])+')
SHARD, PAGE = 40, 256


def terms(t):
    """Read one Lean term made of strings, names, lists, tuples and records."""
    toks = TOK.findall(t)
    i = 0

    def go():
        nonlocal i
        x = toks[i]; i += 1
        if x in '[⟨(':
            end, out = {'[': ']', '⟨': '⟩', '(': ')'}[x], []
            while toks[i] != end:
                if toks[i] == ',': i += 1; continue
                out.append(go())
            i += 1
            return out if x == '[' else tuple(out)
        if x == '{':
            out = {}
            while toks[i] != '}':
                if toks[i] == ',': i += 1; continue
                k = toks[i]; assert toks[i + 1] == ':=', toks[i:i + 4]
                i += 2; out[k] = go()
            i += 1
            return out
        if x[0] == '"': return json.loads(x) if '\\x' not in x and '\\u' not in x else x[1:-1]
        if x == 'some': i += 1; return int(toks[i - 1])
        return x
    return go()


def ident(q):
    """`States.CA.Code.Tlab.«s203»` is ca/code/lab/203."""
    a = re.findall(r'«[^»]*»|[^.«»]+', q)
    n = a[-1].strip('«»')
    if a[0] == 'States': base = [a[1].lower()] + [p[1:].lower() if p[0] == 'T' and len(p) > 1 else p.lower() for p in a[2:-1]]
    else:
        k = a[1].lower()
        base = ['us', {'stat': 'pl', 'guid': 'fr'}.get(k, k)] + [(p[1:] if p[0] in 'TCY' and p[1:2].isdigit() else p[2:] if p.startswith('OT') else p).lower() for p in a[2:-1]]
        if k == 'stat': n = n.replace('_', '/', 1)
    return '/'.join(base) + '/' + (n[1:] if re.match(r's\d', n) else n)


def place(l, names):
    s = names.get(l[0], l[0])
    if not s.startswith(('States.', 'UsLaw.')): s = names['.' if s[0] == '«' or '.' not in s else '..'] + '.' + s
    return ident(s) + ('#' + l[1] if l[1] else '')


KEYS = ['kind', 'who', 'what', 'cond', 'exc', 'when', 'amt', 'scope', 'refs', 'quote']


def read_file(p):
    """One Lean file: sections with their status, references and rules."""
    t = open(p, encoding='utf8').read()
    ns = (re.search(r'^namespace (\S+)', t, re.M) or [0, ''])[1]
    names = dict(re.findall(r'^noncomputable abbrev (\w+) : Sec := (\S+)', t, re.M))
    # a name without its folder is one of this file's own, or of a body of law that is opened
    names['.'] = re.sub(r'\.(Refs|N)\d+$', '', ns)
    names['..'] = (re.findall(r'(?:States|UsLaw)\.\S+', (re.search(r'^open (.*)', t, re.M) or [0, ''])[1]) or [names['.'].rsplit('.', 1)[0]])[0]
    secs, refs, rules = [], [], []
    for name, body in re.findall(r'^noncomputable def (\S+) : Sec := (⟨.*⟩)$', t, re.M):
        s = terms(body)
        secs.append((ident(ns + '.' + name), s[1][1:], [(a, b[1:]) for a, b in s[2]]))
    for body in re.findall(r'^noncomputable def \S+ : List Ref := (\[.*?\])\n(?=theorem|noncomputable|end|\n)', t, re.M | re.S):
        refs += [(place(a, names), place(b, names)) for a, b in terms(body)]
    for body in re.findall(r': Coverage :=\n(.*?)(?=\n\n)', t + '\n\n', re.S):
        c = terms(body.replace('fun ', ''))
        sec, items = (c['sec'], c['items']) if isinstance(c, dict) else (c[0], c[1])
        out = []
        for it in items:
            loc, rs = (it['loc'], it['rules']) if isinstance(it, dict) else (it[0], it[1])
            for r in rs:
                r = r if isinstance(r, dict) else dict(zip(KEYS, r))
                d = {'at': loc[1], 'kind': r['kind'][1:], 'who': r['who'], 'what': r['what']}
                for k, o in (('cond', 'if'), ('exc', 'unless'), ('when', 'when'), ('amt', 'amount'), ('scope', 'scope'), ('quote', 'quote')):
                    if r.get(k): d[o] = r[k]
                if r.get('refs'): d['refs'] = [place(x, names) for x in r['refs']]
                out.append(d)
        rules.append((ident(names.get(sec, sec)), out))
    return secs, refs, rules


def safe(p):
    try: return p, read_file(p), None
    except Exception as e: return p, None, f'{type(e).__name__}: {e}'


WORD = re.compile(r"[a-z]+|\d[\d,.]*\d|\d")
STOP = set('a an and any are as at be been but by do does for from had has have he her his i if in into is it its may me my not no of on or other our shall she so such than that the their them then there these they this those to under up upon was we were what when where which who whom whose will with would you your must can'.split())


def stem(w):
    if w[0].isdigit(): return w.replace(',', '')
    for a, b in (('ies', 'y'), ('sses', 'ss'), ('ing', ''), ('ed', ''), ('es', 'e'), ('s', '')):
        if w.endswith(a) and len(w) - len(a) >= 3 and not (a == 's' and w.endswith(('ss', 'us', 'is'))): w = w[:-len(a)] + b; break
    if len(w) > 4 and w[-1] == w[-2] and w[-1] not in 'lsz': w = w[:-1]
    return w[:-1] if len(w) > 4 and w[-1] == 'e' else w


def words(t): return [stem(w) for w in WORD.findall(t.lower()) if w not in STOP]


def bucket(w, n):
    """FNV-1a, which the reader in Lean computes too."""
    h = 2166136261
    for b in w.encode(): h = (h ^ b) * 16777619 & 0xffffffff
    return h % n


def order(i):
    """The order of a code: numbers by their value, and letters after a number as they are counted: 3058a … 3058z, 3058aa."""
    ts = re.findall(r'\d+|[A-Za-z]+|[^\dA-Za-z]+', i)
    return [(0, int(x), '') if x.isdigit() else (1, len(x) if k and ts[k - 1].isdigit() and x.isalpha() else 0, x) for k, x in enumerate(ts)]


def folder(i): return '/'.join(i.split('/')[2:-1]) or '_'


def together(rs, k, d):
    """Do two sections stand in one chapter? Where the number names the chapter, it must be the same; in the United States Code a chapter
    is a run of sections whose numbers follow each other."""
    a, b = (rs[x]['id'].rsplit('/', 1)[1].replace('–', '-') for x in (k, d))
    if '/usc/' in rs[k]['id']:
        ns = [int((re.match(r'\d+', r['id'].rsplit('/', 1)[1]) or ['0'])[0]) for r in rs[min(k, d):max(k, d) + 1]]
        return all(0 <= y - x <= 8 for x, y in zip(ns, ns[1:]))
    p, q = (re.split(r'[.:_-]', x)[:-1] for x in (a, b))
    return bool(p) and p == q


NAMES = {}


def official(db, i, body):
    """Heading and words of a provision in the official texts, whichever way they write its number (2000e-5, 2000e–5, 752.1.) or its name (Appendix A to Part 100—Criteria)."""
    _, _, t, num = i.split('/', 3); num = num.replace('–', '-')
    if '/app-' not in i:
        c = f"{t} {body[3:].upper()} {num}"
        return db.execute('select head, text from law where cite in (?, ?, ?)', (c, c.replace('-', '–'), c + '.')).fetchone()
    slug = lambda x: re.sub(r'[^a-z0-9]+', '-', x.lower()).strip('-')
    if t not in NAMES:
        NAMES[t] = {}
        for (c,) in db.execute('select cite from law where cite like ?', (f'{t} {body[3:].upper()} [%',)):
            name = c.partition('] ')[2]
            for k in (slug(name.split('—')[0]), slug(name)): NAMES[t].setdefault(k, c)
    k = re.sub(r'^appendix-(?=appendix-)', '', slug(num.rsplit('/', 1)[-1][4:])); c = NAMES[t].get(k) or next((c for n, c in NAMES[t].items() if len(k) > 24 and n.startswith(k)), None)
    return c and db.execute('select head, text from law where cite = ?', (c,)).fetchone()


def pick(rs, k, near):
    """What the terms of a section mean: by its own definitions, or by the nearest section of definitions for the same part of the law."""
    out = {}
    for x in rs[k].get('rules', []):
        w = law_code.plain(x['who']).lower()
        if w in out: continue
        ds = [d for d in near.get(w, []) if d[0] == k or d[4] and abs(d[0] - k) <= 120]
        ds = [d for d in ds if d[0] == k or together(rs, k, d[0])]
        if ds: d = min(ds, key=lambda d: (abs(d[0] - k), d[0])); out[w] = (d[2], d[3])
    return out


def most_told(xs, each=500):
    """All citing places in the United States Code, and up to `each` from every other body of law."""
    seen, out = collections.Counter(), []
    for x in xs:
        b = '/'.join(x.split('/')[:2]); seen[b] += 1
        if b == 'us/usc' or seen[b] <= each: out.append(x)
    return out


def printed(t):
    """A citation as a key: its letters, numbers, brackets and dashes, the points inside numbers, and | between two numbers, or two letters with a § between them. `Corpus.printed` in Lean does the same."""
    t = t.lower().replace('–', '-').replace('—', '-').replace('½', ' 1/2'); out, gap, sign = '', False, False; digit = lambda c: '0' <= c <= '9'; letter = lambda c: 'a' <= c <= 'z'
    for k, c in enumerate(t):
        if letter(c) or digit(c) or c in '()-' or c == '.' and digit(t[k + 1:k + 2]): out += ('|' if gap and digit(c) and digit(out[-1:]) or sign and letter(c) and letter(out[-1:]) else '') + c; gap = sign = False
        else: gap = True; sign = sign or c == '§'
    return out


def put(path, xs):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf8') as f: f.write(xs)


NUM = r'\d+[A-Za-z]*(?:[.–-][0-9A-Za-z]+)*(?![0-9A-Za-z])'
SEC = NUM + r'(?:\s?\((?:\d{1,3}|[A-Za-z]{1,5})\))*'
AND = r'(?:\s*[,;]\s*(?:and\s+|or\s+)?|\s+(?:and|or|through|to)\s+)(?:§+\s*)?'
NEXT = r'(?!\s*(?:U\.?\s?S\.?|C\.?F\.?R|Stat|F\.?R|Fed|days?\b|years?\b|percent))'
FORMS = [(re.compile(rf'\b(\d+)\s*(?:U\.?\s?S\.?\s?C\.?(?:\s*A\.)?)\s*(?:§+|[Ss]ec(?:tion|\.)s?)?\s*({SEC}(?:{AND}{SEC}{NEXT})*)'), 'us/usc', 1, 2),
         (re.compile(rf'\b(\d+)\s*(?:C\.?\s?F\.?\s?R\.?)\s*(?:§+|[Ss]ec(?:tion|\.)s?)?\s*({SEC}(?:{AND}{SEC}{NEXT})*)'), 'us/cfr', 1, 2),
         (re.compile(rf'\b[Ss]ections? ({SEC}(?:{AND}{SEC})*),? of (?:such )?[Tt]itle (\d+)\b(?!,? (?:of the )?(?:Code of Federal|C\.?F))'), 'us/usc', 2, 1),
         # “chapter 10 of title 5 (other than section 1013)”
         (re.compile(rf'\b[Tt]itle (\d+)(?:,? United States Code)?,?\s*\(?(?:other than|except(?:ing)?(?: for)?|excluding|with the exception of|not including)\s+[Ss]ections? ({SEC}(?:{AND}{SEC})*)(?!\s*(?:,\s*)?(?:of\b|(?:and|or)\s+§*\s*\d)|\w|\s*\()'), 'us/usc', 1, 2)]
SUCH = re.compile(rf'\b[Ss]ections? ({SEC}(?:{AND}{SEC})*),? of (?:such|that|said) title\b(?! \w*\d)')  # “section 204 of title 37 or … section 206 of such title”
TITLE = re.compile(r'\b[Tt]itle (\w+)\b(,? (?:of the )?(?:Code of Federal|C\.?F\.?R))?')


def said(a):
    """The provisions that the official text of a section names by title and number."""
    text, body, ids = a
    db, out = sqlite3.connect(f'file:{text}?mode=ro', uri=True), []
    for i in ids:
        row = (official(db, i, body) or ())[1:]
        coded = row and (body == 'us/usc' or 'nited States Code' in row[0] or 'U.S.C' in row[0])
        for m in SUCH.finditer(row[0]) if coded else ():
            near = TITLE.findall(re.split(r'\n', row[0][max(0, m.start() - 600):m.start()])[-1])  # the last title named in the same paragraph
            if not near or not near[-1][0].isdigit() or near[-1][1]: continue
            for x in re.finditer(SEC, m[1]):
                n = re.match(NUM, x[0])[0].rstrip('.–-'); out.append((i, f'us/usc/{near[-1][0]}/{n}', '/'.join(re.findall(r'\w+', x[0][len(n):]))))
        for form, to, t, l in FORMS:
            if to == 'us/usc' and form is not FORMS[0][0] and row and not coded: continue  # a title of an act
            for m in form.finditer(row[0]) if row else ():
                for x in re.finditer(SEC, m[l]):
                    n = re.match(NUM, x[0])[0].rstrip('.–-')
                    out.append((i, f'{to}/{m[t]}/{n}', '/'.join(re.findall(r'\w+', x[0][len(n):]))))
    return out


def add_said(parsed, text):
    """References that the source lacks and the official text has: {citing: [[at, cited]]}, {cited: [citing]}."""
    recs = {}
    for body in ('us/usc', 'us/cfr'):
        f = f"{parsed}/{body.replace('/', '-')}.pkl"
        if os.path.exists(f):
            with open(f, 'rb') as g: recs.update((r['id'], {b.split('#')[0] for _, b in r.get('to', [])}) for r in pickle.load(g))
    plain_ = {**{i.lower().replace('–', '-'): i for i in recs}, **{i.replace('–', '-'): i for i in recs}}
    ids = {b: [i for i in recs if i.startswith(b)] for b in ('us/usc', 'us/cfr')}
    to, by = collections.defaultdict(list), collections.defaultdict(list)
    with Pool(7) as p:
        for out in p.imap_unordered(said, [(text, b, x[k:k + 4000]) for b, x in ids.items() for k in range(0, len(x), 4000)]):
            for i, b, at in out:
                b = plain_.get(b.replace('–', '-')) or plain_.get(b.lower().replace('–', '-'))
                if not b or b == i or b in recs[i]: continue
                recs[i].add(b); to[i].append(['', b + ('#' + at if at else '')]); by[b].append(i)
        found, work = {}, [(i, x) for i, x in recs.items() if len(x) > 1]
        for out in p.imap_unordered(runs_in, [(text, b, dict([w for w in work if w[0].startswith(b)][k:k + 3000])) for b in ids for k in range(0, len([1 for w in work if w[0].startswith(b)]), 3000)]): found.update(out)
        for x, l in between(found, recs).items(): by[x] += [i for i in l if x not in recs[i]]
    return to, by


def pack(root):
    """The file system of a Mac can keep these files at a fifth of their size; whoever reads them sees no difference."""
    if sys.platform != 'darwin' or not shutil.which('ditto'): return
    if subprocess.run(['ditto', '--noclone', '--hfsCompression', root, root + '.packed'], capture_output=True).returncode: shutil.rmtree(root + '.packed', ignore_errors=True); return
    shutil.rmtree(root); os.rename(root + '.packed', root)


def write_body(a):
    body, out, parsed, text, more = a
    with open(f"{parsed}/{body.replace('/', '-')}.pkl", 'rb') as f: recs = pickle.load(f)
    if body not in ('us/usc', 'us/cfr'):
        gone = ('repealed', 'reserved', 'expired', 'transferred', 'notYet'); mine = body + '/'; found = {}
        for r in recs:
            if r['status'] in gone: continue
            l = runs(figures(r['text'], body[:2], r['id']) if r.get('text') else '\n'.join(x.get('quote', '') for x in r.get('rules', [])), {b.split('#')[0] for _, b in r.get('to', []) if b.startswith(mine)} | {r['id']})
            if l: found[r['id']] = l
        told = {r['id']: {b.split('#')[0] for _, b in r.get('to', [])} for r in recs if r['id'] in found}
        for x, l in between(found, [r['id'] for r in recs]).items(): more[1][x] = more[1].get(x, []) + [i for i in sorted(l) if x not in told[i] and i not in more[1].get(x, ())]
    for r in recs:
        if r['id'] in more[0]: r['to'] = r.get('to', []) + more[0][r['id']]
        if r['id'] in more[1]:
            r['cited'] = r.get('cited', 0) + len(more[1][r['id']]); r['from'] = most_told(sorted(r.get('from', []) + more[1][r['id']], key=order))
        for x in r.get('rules', []):
            for k in ('who', 'what', 'when', 'if', 'unless', 'amount', 'scope'):
                v = x.get(k)
                if v and '|' in str(v): x[k] = law_code.tidy(v) if isinstance(v, str) else [law_code.tidy(t) if isinstance(t, str) else [law_code.tidy(y) for y in t] for t in v]
    db = sqlite3.connect(f'file:{text}?mode=ro', uri=True) if text and body in ('us/usc', 'us/cfr') else None
    root = os.path.join(out, body); shutil.rmtree(root, ignore_errors=True); os.makedirs(root)
    recs.sort(key=lambda r: order(r['id']))
    post, size, numbers, folders = collections.defaultdict(list), [], collections.defaultdict(list), collections.OrderedDict()
    for n, r in enumerate(recs): folders.setdefault(folder(r['id']), []).append(n)
    count = collections.Counter(); kinds = collections.Counter(); els = collections.Counter()
    code, texts, links, toc = [], [], [], []
    n = 0
    for fo, ns in folders.items():
        rs = [recs[k] for k in ns]
        near = collections.defaultdict(list)
        for k, r in enumerate(rs):
            ds = [x for x in r.get('rules', []) if x['kind'] == 'definition']
            wide = len(ds) >= 3 and len(ds) >= .6 * len(r['rules']) or bool(ds) and 'definition' in r.get('head', '').lower()
            if wide and db:  # its own words may keep it to one section
                row = official(db, r['id'], body)
                wide = not (row and re.search(r'\b(in|of|under|for (the )?purposes? of) this (sub)?section\b', row[1][:300], re.I))
            for x in ds:
                if not re.search(r'this (sub)?section|paragraph', x.get('scope') or ''): near[law_code.plain(x['who']).lower()].append((k, r['id'].rsplit('/', 1)[1], cite(r['id']) + law_code.pin(x['at']), x['what'], wide))
        for k, r in enumerate(rs):
            i, c, rules, live, words_ = r['id'], cite(r['id']), r.get('rules', []), r['status'] == 'inForce', ''
            head = r.get('head', '')
            if db:
                num = i.split('/', 3)[3].replace('–', '-')
                row = official(db, i, body)
                if row: head, words_ = re.sub(r'\s+', ' ', re.sub(r'^\W*' + re.escape(num) + r'\W*', '', row[0])).strip(' .'), row[1]; count['texts'] += 1
            if r.get('text'): words_ = r['text']; count['texts'] += 1
            title = head or (rules and law_code.plain(f"{rules[0]['who']} – {rules[0]['what']}"))[:140] or c
            code.append(f'-- @ {i}\n')
            if live and rules:
                name = re.sub(r'[^a-z0-9]+', '_', i.lower().replace('us/', '', 1).replace('/code/', '/')).strip('_')
                code[-1] += law_code.write(r, name, title, STATES[body.split('/')[0]][0], c, link(i), re.sub(r'[^\w.:–-]+|_', '-', i.rsplit('/', 1)[1]).strip('-.'), words_, pick(rs, k, near), 'corpus/' + i if words_ else '')
                count['programs'] += 1
                els.update(re.findall(r'^(duty|permission|power|right|exemption|penalty|effect|procedure|meaning) ', code[-1], re.M))
            texts.append(f'-- @ {i}\n{words_}\n')
            links.append(json.dumps({k: v for k, v in dict(id=i, cites=[[a, cite(b.split('#')[0]) + law_code.pin(b.partition('#')[2])] for a, b in r.get('to', [])], by=[cite(b.split('#')[0]) + law_code.pin(b.partition('#')[2]) for b in r.get('from', [])],
                                     of=[[b, len(list(l))] for b, l in itertools.groupby('/'.join(b.split('/')[:2]) for b in r.get('from', []))],
                                     cited=r.get('cited'), asof=r.get('date'), exempt=r.get('exempt'), penalty=r.get('penalty')).items() if v}, ensure_ascii=False, separators=(',', ':')) + '\n')
            toc.append('\t'.join([i, c, r['status'], str(len(rules)), re.sub(r'\s+', ' ', title)[:160]]) + '\n')
            num = i.rsplit('/', 1)[1].lower().replace('_', '/' if '/ilcs' in link(i) else ' ').replace('–', '-')
            for key in {num, '=' + i[len(body) + 1:].lower().replace('–', '-'), '~' + printed(cite(i))}: numbers[key].append(n)
            if body == 'us/const' and '.' in num: numbers[num.split('.')[0]].append(n)  # an article or amendment as a whole
            count['provisions'] += (1 + len(r['subs'])) * live; count['sections'] += live; count['rules'] += len(rules) * live; count['references'] += len(r.get('to', []))
            kinds.update(x['kind'] for x in rules if live)
            c = collections.Counter()
            if live:
                for w in words(head): c[w] += 5
                for x in rules:
                    for w in words(' '.join([x['who'], x['what'], *(t if isinstance(t, str) else ' '.join(t) for t in x.get('if', [])), x.get('when', ''), x.get('amount', '')])): c[w] += 1
                for w, m in c.items(): post[w].append((n, m))
            size.append(sum(c.values())); n += 1
    for name, xs, k in (('code/{}.law', code, SHARD), ('text/{}.txt', texts, SHARD), ('links/{}.jsonl', links, SHARD), ('toc/{}.tsv', toc, PAGE)):
        if name[0] == 't' and name[1] == 'e' and not (db or any(r.get('text') for r in recs)): continue
        for j in range(0, len(xs), k): put(f'{root}/' + name.format(j // k), ''.join(xs[j:j + k]))
    docs = max(1, sum(1 for x in size if x)); mean = sum(size) / docs
    nw = 2 ** max(0, min(11, round(math.log2(max(1, sum(map(len, post.values())) / 12000)))))
    files = [[] for _ in range(nw)]
    for w, ps in post.items():
        idf = math.log(1 + (docs - len(ps) + .5) / (len(ps) + .5))
        sc = sorted(((round(100 * idf * m * 2.2 / (m + 1.2 * (.4 + .6 * size[d] / mean))), d) for d, m in ps), reverse=True)[:4000]
        files[bucket(w, nw)].append(w + '\t' + ' '.join(f'{d}:{x}' for x, d in sc) + '\n')
    for b, xs in enumerate(files): put(f'{root}/words/{b}.tsv', ''.join(sorted(xs)))
    nn = 2 ** max(0, min(9, round(math.log2(max(1, len(recs) / 120)))))
    files = [[] for _ in range(nn)]
    for w, ds in numbers.items(): files[bucket(w, nn)].append(w + '\t' + ' '.join(map(str, ds)) + '\n')
    for b, xs in enumerate(files): put(f'{root}/names/{b}.tsv', ''.join(xs))
    put(root + '/folders.tsv', ''.join(f"{f}\t{ns[0]}\t{len(ns)}\t{' '.join(FOLDERS.get(body, {}).get(f.split('_')[0], (f.lower().replace('_', ' '), ''))[::-1]).strip()}\n" for f, ns in folders.items()))
    if body == 'us/usc' and text: put(root + '/parts.tsv', ''.join(map(chapters, sorted(glob.glob(os.path.dirname(text) + '/usc/usc*.xml')))))
    pack(root)
    return body, dict(count, kinds=dict(kinds.most_common()), elements=dict(els.most_common()), words=nw, names=nn, all=len(recs))


def read_section(r):
    subs, rules = read_law.read(r['text']) if r['status'] == 'inForce' and r['text'] else ([], [])
    return dict(id=r['id'], status=r['status'], head=r['head'], text=r['text'], subs=subs, rules=rules, **{k: r[k] for k in ('date', 'newer') if r.get(k)})


HERE = re.compile(r'\b(?:[Ss]ubsections?|[Pp]aragraphs?|[Ss]ubdivisions?|[Ss]ubparagraphs?)\s*\(?([A-Za-z]|[ivx]+|\d{1,3})\b\)?((?:\s?\(\w{1,4}\))*)(?! of (?:§|[Ss]ection|[Cc]hapter|[Tt]itle|[Aa]rticle))')
OF = re.compile(r'^(?:\s?\(\w{1,4}\))*,? of (?:the )?([\w,&. -]{2,60}?) ([Ll]aw|[Cc]ode|[Aa]ct|[Aa]rticle)\b')
CHAPTER = re.compile(r'^(?:\s?\(\w{1,4}\))*,? of (?:said |such )?(?:[Cc]hapter|[Tt]itle) (\w+)')
NUMS = r'\d+[A-Za-z]*(?:[.–:-][0-9A-Za-z]+)*(?![0-9A-Za-z])'
NAMED = re.compile(rf'(?:§+|\b[Ss]ections?|\b[Ss]ecs?\.|\bss?\.|[A-Z]\.|\bRSA|\bMCL|\bIC|\b[Aa]rt(?:icle|\.)|\b[Rr]ules?|(?<=[,;])|\b(?:and|or|to|through))\s*({NUMS})((?:\s?\(\w{{1,4}}\))*)')

# the other numbers of a list: what stands behind the last of them, “of chapter 176G”, holds for each
OTHERS = re.compile(rf'^(?:\s?\(\w{{1,4}}\))*(?:(?:\s*,\s*(?:and |or )?|,? (?:and|or|to|through|thru|inclusive,? and) ){NUMS}(?:\s?\(\w{{1,4}}\))*)*(?:,? inclusive)?')
ACT = re.compile(r',? of (?:the|an) act of [A-Z][a-z]+\.? \d+, (\d{4}) \((?:\w+ Sp\. ?Sess\., )?P\. ?L\. ?[\d,]+, No\. ?(\w+)')  # Pennsylvania: “section 477.15(c) of the act of April 9, 1929 (P.L.177, No.175)”
FOREIGN = re.compile(r'(?:[Ff]ederal )?(?:Internal Revenue|U\.? ?S\.?|United States|Bankruptcy|Social Security|Investment Company|Investment Advisers|Securities(?: Exchange)?|Securities and Exchange|Immigration and Nationality|Fair Labor Standards|Clean (?:Air|Water)|Public Health Service|National Labor Relations|Employee Retirement Income Security)\b|[Ff]ederal\b')


def cited(recs, body):
    """What each section cites: sections of the same body of law by number, federal law, and its own subdivisions."""
    by = collections.defaultdict(list)
    for r in recs:
        n = r['id'].rsplit('/', 1)[1]; by[n.replace('_', '/').lower()].append(r['id'])
    names = {v[1]: k for k, v in FOLDERS.get(body, {}).items()}; words = body[:2] in ('ny', 'ma', 'wv', 'pa'); tops = {folder(r['id']).split('_')[0].lower() for r in recs}
    for r in recs:
        if not r['text']: continue
        me, fo = r['id'], folder(r['id']); own = me.rsplit('/', 1)[1].lower(); seen, subs = set(), set(r['subs'])
        def find(t):
            out = []; t = figures(t, body[:2], me) if words else t
            for m in NAMED.finditer(t):
                n = m[1].rstrip('.–-').lower(); xs = by.get(n)
                if not xs or n == own and len(xs) == 1: continue
                rest = t[m.end():m.end() + 90]; tail = t[m.end() + OTHERS.match(t[m.end():m.end() + 400]).end():][:90]
                o, ch = OF.match(tail), CHAPTER.match(tail)
                act = ACT.match(tail)
                if act: xs = [x for x in xs if folder(x) == f'{act[1]}-{act[2]}']; o = ch = None
                elif o and FOREIGN.match(o[1]) or re.match(r',? of (?:the|an|that) [Aa]ct,? (?:of|approved|entitled|known) ', tail): continue
                if not xs: continue
                if len(xs) > 1 and not act:
                    if ch: xs = [x for x in xs if folder(x).split('_')[0].lower() == ch[1].lower()]
                    elif o and names: xs = [x for x in xs if o[1].lower() in names and names[o[1].lower()] in (folder(x), folder(x).split('_')[0])] or ([x for x in xs if folder(x) == fo] if o[1].lower() in ('this', 'such') else [])
                    else: xs = [x for x in xs if folder(x) == fo]
                    if len(xs) != 1:  # a number that names its own title, unless the commercial code is meant
                        ucc = re.match(r'[^.;]{0,30}(?:Uniform Commercial Code|U\.?C\.?C)', tail)
                        xs = [x for x in by[n] if (folder(x) == 'ucc' if ucc else folder(x).lower() == re.split(r'[.:-]', n)[0])]
                    if len(xs) != 1: continue
                elif ch and ch[1].lower() in tops and folder(xs[0]).split('_')[0].lower() != ch[1].lower() and re.fullmatch(r'\d+[a-z]{0,4}', n): continue  # the chapter that is named has no such section
                elif re.fullmatch(r'\d{1,3}', n) and (o or ch) : continue  # a small number that belongs to something named beside it
                if re.match(r'\s*(?:U\.?\s?S\.?|C\.?F\.?R|Stat\b|days?\b|years?\b|percent|feet|acres|miles)', rest) or xs[0] == me: continue
                out.append(xs[0] + ('#' + '/'.join(re.findall(r'\w+', m[2])) if m[2] else ''))
            for form, to, k, l in FORMS:
                if form is not FORMS[0][0] and form is not FORMS[1][0]: continue
                for m in form.finditer(t):
                    for x in re.finditer(SEC, m[l]):
                        n = re.match(NUM, x[0])[0].rstrip('.–-'); at = '/'.join(re.findall(r'\w+', x[0][len(n):])); out.append(f'{to}/{m[k]}/{n}' + ('#' + at if at else ''))
            return list(dict.fromkeys(out))
        r['to'] = [['', b] for b in find(r['text'])]
        for x in r['rules']:
            q = x.get('quote', '')
            refs = find(q) + [me + '#' + p for m in HERE.finditer(q) for p in ['/'.join([m[1]] + re.findall(r'\w+', m[2]))] if p in subs]
            if refs: x['refs'] = refs[:12]


WORD_RUN = re.compile(rf'({NUMS})(?:\s?\(\w{{1,4}}\))*,?\s+(?:to|through|thru)\s+(?:and including\s+)?(?:[Ss]ections?\s+|§+\s*|[A-Z][\w.]{{0,6}}\s*(?:§+\s*)?)?({NUMS})')
DASH_RUN = re.compile(r'(?<![\w.:-])(\d+[A-Za-z]*(?:[.:-][0-9A-Za-z]+)*)\s*[–—]\s*(?:§+\s*)?(\d+[A-Za-z]*(?:[.:-][0-9A-Za-z]+)*)(?![\w–-])')


def runs(t, ids):
    """The ranges in a text, “sections 76-288 to 76-298”, whose two ends are among the sections that it cites."""
    if len(ids) < 2 or not ('to' in t or 'through' in t or '–' in t or '—' in t or 'thru' in t): return []
    plain_, num, out = (lambda n: n.replace('–', '-').replace('_', '/').lower().rstrip('.:-')), collections.defaultdict(list), set()
    for i in ids: num[plain_(i.rsplit('/', 1)[1])].append(i)
    for form in (WORD_RUN, DASH_RUN):
        for m in form.finditer(t):
            if re.match(r'\s*(?:days?\b|years?\b|percent|feet|acres|miles|hours|months)', t[m.end():m.end() + 10]): continue
            two = [(a, b) for a in num.get(plain_(m[1]), ()) for b in num.get(plain_(m[2]), ()) if a != b and a.rsplit('/', 1)[0] == b.rsplit('/', 1)[0]]
            if len(two) == 1: out.add(two[0])
    return sorted(out)


def between(found, ids):
    """{section: [who cites a range that runs over it]}, from the ranges {citing: [(first, last)]} and the sections of a body of law."""
    rows, at, by = collections.defaultdict(list), {}, collections.defaultdict(set)
    for i in sorted(ids, key=order): f = i.rsplit('/', 1)[0]; at[i] = len(rows[f]); rows[f].append(i)
    for me, l in found.items():
        for a, b in l:
            if a in at and b in at and 1 < at[b] - at[a] <= 400 and not (a[:3] == 'us/' and at[b] - at[a] > len(rows[a.rsplit('/', 1)[0]]) / 2):  # “11 U.S.C. 101 to 1532” is the title and none of its sections
                for x in rows[a.rsplit('/', 1)[0]][at[a] + 1:at[b]]:
                    if x != me: by[x].add(me)
    return by


def runs_in(a):
    text, body, cites = a
    db = sqlite3.connect(f'file:{text}?mode=ro', uri=True); out = {}
    for i, ids in cites.items():
        row = official(db, i, body); l = row and runs(row[1], ids | {i})
        if l: out[i] = l
    return out


def read_body(a):
    """One body of law whose words are at hand. Of a section whose rules are known only the references are read."""
    f, body, to, key, ruled = a
    with open(f, encoding='utf8') as g: rows = [json.loads(x) for x in g]
    for r in rows:
        if r['id'] in ruled and not r.get('newer'): r['status'] = 'known'
    if len(ruled) > len(rows) / 2: recs = list(map(read_section, rows))
    else:
        with ProcessPoolExecutor(8) as p: recs = list(p.map(read_section, rows, chunksize=64))
    for r in recs:
        if r['status'] == 'known': r['status'] = 'inForce'
    cited(recs, body); b, t = who_cites({r['id']: r for r in recs})
    with open(to + '.read', 'wb') as g: pickle.dump(recs, g, protocol=5)
    with open(to + '.out', 'wb') as g: pickle.dump((b, t), g, protocol=5)
    with open(to + '.key', 'w') as g: g.write(key)
    return f"{body}: {len(recs):,} sections, {sum(len(r['rules']) for r in recs):,} rules read"


def read_texts(sections, parsed, known):
    """States whose law is at hand as text: every section is read and its rules written down. A text that was read before with the same reader is not read again.
    `known` has the sections whose rules the structured law gives. Gives what these sections say of the law of other places: {section: [who cites it]} and {section: [(kind, words)]}."""
    t0, back, told, jobs, outs = time.time(), collections.defaultdict(set), collections.defaultdict(list), [], []
    mine = open(__file__, encoding='utf8').read(); here = os.path.dirname(os.path.abspath(__file__))
    reader = mine[mine.index('\nNUM = '):mine.index('\ndef pack')] + mine[mine.index('\ndef read_section'):mine.index('\ndef read_body')] + ''.join(open(f'{here}/{n}', encoding='utf8').read() for n in ('numerals.py', 'read_law.py', 'read_law.json')) + json.dumps(FOLDERS)
    for f in sorted(glob.glob(sections + '/*.jsonl'), key=os.path.getsize, reverse=True):
        body = os.path.basename(f)[:-6].replace('-', '/', 1); to = f"{parsed}/{body.replace('/', '-')}"; ruled = known.get(body, set()); outs.append(to + '.out')
        with open(f, 'rb') as g: key = hashlib.file_digest(g, 'sha256').hexdigest() if hasattr(hashlib, 'file_digest') else hashlib.sha256(g.read()).hexdigest()
        key = hashlib.sha256((key + reader + (str(len(ruled)) if ruled else '')).encode()).hexdigest()
        if not (os.path.exists(to + '.read') and os.path.exists(to + '.key') and open(to + '.key').read() == key): jobs.append((f, body, to, key, ruled))
    say = lambda x: print(x, f'; {time.time() - t0:.0f} s', sep='', flush=True)
    for j in jobs:
        if len(j[4]) <= 1000: say(read_body(j))
    with ProcessPoolExecutor(6) as p:
        for x in p.map(read_body, [j for j in jobs if len(j[4]) > 1000]): say(x)
    for o in outs:
        with open(o, 'rb') as g: b, t = pickle.load(g)
        for i, l in b.items(): back[i] |= l
        for i, l in t.items(): told[i] += l
    return back, told


def join(r, t):
    """A section of the structured law and the same section as its words have it: the words, their heading, and every reference that the structure has not."""
    if t.get('newer'): r['rules'], r['subs'], r['to'] = t['rules'], t['subs'], []  # the words are of a later day than the structure
    have = {b.split('#')[0] for _, b in r.get('to', [])}
    r['to'] = r.get('to', []) + [x for x in t.get('to', []) if x[1].split('#')[0] not in have]
    for k in ('text', 'date', 'head'):
        if t.get(k): r[k] = t[k]
    if t['status'] != 'inForce' and (t.get('newer') or not r.get('rules')): r['status'] = t['status']
    if not r.get('rules'): r['rules'] = t['rules']; r['subs'] = r.get('subs') or t['subs']
    l = plainly({*r.get('from', []), *t.get('from', [])})
    if l: r['cited'] = max(len(l), r.get('cited', 0), t.get('cited', 0)); r['from'] = most_told(sorted(l, key=order))
    return r


def plainly(l):
    """Who cites a section, without those that stand here a second time with the place where they do."""
    more = {i.split('#')[0] for i in l if '#' in i}
    return {i for i in l if '#' in i or i not in more}


GONE = {'repealed', 'omitted', 'transferred', 'renumbered', 'reserved', 'vacant'}


def chapters(path):
    """The chapters of a title of the United States Code: title, number, name, first and last section in force."""
    U, out = '{http://xml.house.gov/schemas/uslm/1.0}', []
    words = lambda e: (e.text or '') + ''.join(('' if 'ootnote' in x.get('class', '') or x.tag.endswith('note') else words(x)) + (x.tail or '') for x in e)
    small = {'of', 'the', 'and', 'or', 'in', 'for', 'to', 'by', 'on', 'from', 'with', 'a', 'an', 'at', 'as', 'against', 'under', 'other', 'than'}
    up = lambda t: t if not t.isupper() else re.sub(r"[\w’']+", lambda m: m[0].lower() if m.start() and m[0].lower() in small else m[0] if m[0] in ('NASA', 'II', 'III', 'IV', 'VI', 'AIDS', 'HIV', 'US') else m[0][0] + m[0][1:].lower(), t)
    for e in ET.parse(path).getroot().iter(U + 'chapter'):
        ks = [s.get('identifier', '').split('/') for s in e.iter(U + 'section') if s.get('status') not in GONE]
        ks = [(k[3][1:], k[4][1:].replace('–', '-')) for k in ks if len(k) == 5 and k[2] == 'usc' and k[4][:1] == 's']
        num, name = e.find(U + 'num'), re.sub(r'\s+', ' ', ''.join(map(words, e.findall(U + 'heading')))).strip(' —.')
        if ks and num is not None and num.get('value') and e.get('status') not in GONE: out.append('\t'.join([ks[0][0], num.get('value'), up(name), ks[0][1], ks[-1][1], str(len(ks))]) + '\n')
    return ''.join(out)


def newest(recs, text):
    """Bring federal law up to the official texts at hand: new sections are read and compiled, regulations that are no longer there are marked."""
    db, dash = sqlite3.connect(f'file:{text}?mode=ro', uri=True), lambda t: t.replace('–', '-').replace('—', '-')
    have = {dash(i) for i in recs if i.startswith(('us/usc/', 'us/cfr/'))}; new = []
    for k, body in (('USC', 'us/usc'), ('CFR', 'us/cfr')):
        for c, h, t in db.execute(f"select cite, head, text from law where cite like '% {k} %'"):
            title, n = c.split(f' {k} ', 1); n = dash(n).rstrip('.'); i = f'{body}/{title}/{n}'
            if i in have or not re.fullmatch(r'[\w.-]+\w', n) or not t.strip(): continue
            new.append(dict(id=i, status='inForce', head=re.sub(r'\s+', ' ', re.sub(r'^\W*' + re.escape(n) + r'\W*', '', h)).strip(' .'), text=t))
    with Pool(7) as p: found = p.map(read_section, new, 16)
    for r in found: r['to'] = [['', b] for b in said_in(r['text'], r['id'])]; recs[r['id']] = r
    gone = 0
    for f in glob.glob(os.path.dirname(text) + '/ecfr/title*.xml'):
        title = re.search(r'title(\d+)', f)[1]
        with open(f, encoding='utf8') as g: there = {re.sub(r'^[§\s]+', '', dash(n)).rstrip('.') for n in re.findall(r'<DIV8 N="([^"]*)"', g.read())}
        for i, r in recs.items() if len(there) > 20 else ():
            if i.startswith(f'us/cfr/{title}/') and i.count('/') == 3 and r['status'] == 'inForce' and re.match(r'[\d.-]+[a-z]?(-\d+)?$', i.rsplit('/', 1)[1]) and dash(i.rsplit('/', 1)[1]) not in there: r['status'] = 'repealed'; gone += 1
    print(f'{len(found):,} newer federal sections compiled from the official texts, {gone:,} that are gone', flush=True)


def said_in(t, me):
    """Federal provisions that a text cites in full."""
    out = []
    for form, to, k, l in FORMS[:2]:
        for m in form.finditer(t):
            for x in re.finditer(SEC, m[l]):
                n = re.match(NUM, x[0])[0].rstrip('.–-'); at = '/'.join(re.findall(r'\w+', x[0][len(n):]))
                if f'{to}/{m[k]}/{n}' != me: out.append(f'{to}/{m[k]}/{n}' + ('#' + at if at else ''))
    return list(dict.fromkeys(out))


def who_cites(recs, back=(), told=()):
    """Who cites whom, and the exemptions and penalties that stand elsewhere. Gives what is said of sections that are not among these."""
    back, away = collections.defaultdict(set, back), collections.defaultdict(list)
    for i, l in dict(told).items():
        for k, x in l:
            if i in recs: recs[i].setdefault(k, []).append(x)
    for r in recs.values():
        if r['status'] in ('repealed', 'reserved', 'expired', 'transferred', 'notYet'): continue  # it says nothing any more, or nothing yet
        for at, b in r.get('to', []): back[b.split('#')[0]].add(r['id'] + ('#' + at if at else ''))
        for x in r.get('rules', []):
            if x['kind'] not in ('exemption', 'penalty'): continue
            for i in {b.split('#')[0] for b in x.get('refs', [])} - {r['id']}:
                k, say = {'exemption': 'exempt', 'penalty': 'penalty'}[x['kind']], [cite(r['id']) + law_code.pin(x['at']), f"{x['who']}: {x['what']}"]
                if i in recs: recs[i].setdefault(k, []).append(say)
                else: away[i].append((k, say))
    # “12 U.S.C. 1701U” means section 1701u
    small = {i.lower().replace('–', '-'): i for i in recs if i.startswith('us/')}
    for i in [i for i in back if i.startswith('us/') and i not in recs and i.lower().replace('–', '-') in small]: back[small[i.lower().replace('–', '-')]] |= back.pop(i)
    for i, l in back.items():
        if i in recs: l = plainly(l); recs[i]['from'] = most_told(sorted(l, key=order)); recs[i]['cited'] = len(l)
    for r in recs.values():
        for k in ('exempt', 'penalty'):
            if k in r: r[k] = r[k][:40]
    return {i: l for i, l in back.items() if i not in recs}, dict(away)


def fresh(path):
    """The place of a file is free: what was there may be the same file as another."""
    if os.path.exists(path): os.remove(path)


def parse(src, parsed, sections=None, text=None):
    """Read the source once and keep one file for each body of law."""
    t0 = time.time()
    files = sorted({f for d in ('UsLaw/*/**', 'States/*/*/**') for f in glob.glob(f'{src}/{d}/*.lean', recursive=True) if '/Faults/' not in f and '/Kernel/' not in f}, key=os.path.getsize, reverse=True)
    recs, bad = {}, []
    def rec(i): return recs.setdefault(i, {'id': i, 'status': 'unknown', 'subs': []})
    with Pool(8) as p:
        for f, r, e in p.imap_unordered(safe, files, 8):
            if e: bad.append((f, e)); continue
            for i, st, subs in r[0]: x = rec(i); x['status'] = st; x['subs'] = [a if b == 'inForce' else f'{a} {b}' for a, b in subs]
            for a, b in r[1]: s, _, at = a.partition('#'); rec(s).setdefault('to', []).append([at, b])
            for i, rs in r[2]: rec(i)['rules'] = rs
    for f, e in bad[:12]: print('refused', f[len(src):], e)
    os.makedirs(parsed, exist_ok=True)
    if text: newest(recs, text)
    known = collections.defaultdict(set)
    for r in recs.values():
        if r.get('rules') and r['id'][:3] != 'us/': known['/'.join(r['id'].split('/')[:2])].add(r['id'])
    who_cites(recs, *(read_texts(sections, parsed, known) if sections else ()))
    bodies = collections.defaultdict(list)
    for r in recs.values(): bodies['/'.join(r['id'].split('/')[:2])].append(r)
    os.makedirs(parsed, exist_ok=True)
    for b, rs in bodies.items():
        to = f"{parsed}/{b.replace('/', '-')}"
        if sections and os.path.exists(to + '.read'):  # the words of these sections are at hand, and perhaps sections that the structured law does not have
            have = {r['id']: r for r in rs}
            with open(to + '.read', 'rb') as f: rs += [r for r in pickle.load(f) if r['id'] not in have or not join(have[r['id']], r)]
        fresh(to + '.pkl')
        with open(to + '.pkl', 'wb') as f: pickle.dump(rs, f, protocol=5)
    for f in glob.glob(parsed + '/*.read'):
        if os.path.basename(f)[:-5].replace('-', '/', 1) not in bodies: fresh(f[:-5] + '.pkl'); os.link(f, f[:-5] + '.pkl')
    print(f'{len(files):,} files read, {len(bad)} refused, {len(recs):,} sections in {len(bodies)} bodies of law; {time.time() - t0:.0f} s', flush=True)


def main():
    src, out = sys.argv[1:3]
    opt = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
    parsed = opt('--parsed', out + '/parsed')
    if not opt('--only') or not glob.glob(parsed + '/*.pkl'):
        p = Process(target=parse, args=(src, parsed, opt('--sections'), opt('--text'))); p.start(); p.join()  # by itself, so that its memory is given back
        if p.exitcode: sys.exit('the texts could not be read')
    t0 = time.time()
    bodies = sorted((os.path.basename(f)[:-4].replace('-', '/', 1) for f in glob.glob(parsed + '/*.pkl')), key=lambda b: -os.path.getsize(f"{parsed}/{b.replace('/', '-')}.pkl"))
    if opt('--only'): bodies = [b for b in bodies if b in opt('--only').split(',')]
    os.makedirs(out, exist_ok=True)
    total = json.load(open(out + '/corpus.json')) if os.path.exists(out + '/corpus.json') and opt('--only') else {}
    to, by = add_said(parsed, opt('--text')) if opt('--text') else (collections.defaultdict(list), collections.defaultdict(list))
    n = sum(map(len, to.values())); import cross; n += cross.add(parsed, to, by, opt('--text'))
    print(f'{n:,} more references read from the official texts; {time.time() - t0:.0f} s', flush=True)
    of = lambda d, b: {i: x for i, x in d.items() if i.startswith(b + '/')}
    with Pool(7) as p:
        for b, c in p.imap_unordered(write_body, [(b, out, parsed, opt('--text'), (of(to, b), of(by, b))) for b in bodies]): total[b] = c
    total = dict(sorted(total.items(), key=lambda x: (x[0][:3] != 'us/', x[0])))
    json.dump(total, open(out + '/corpus.json', 'w'), indent=1)
    put(out + '/bodies.tsv', ''.join(f"{b}\t{STATES[b.split('/')[0]][0]}\t{STATES[b.split('/')[0]][1]}\t{c['words']}\t{c['names']}\t{c['all']}\n" for b, c in total.items()))
    # what is not here, so that a reply can say so: “Arizona”, “Texas (constitution and regulations)”, and the official words, which hold links that the rules do not
    lacks = {n: [w for k, w in (('code', 'statutes'), ('const', 'constitution'), ('admin', 'regulations')) if f'{x}/{k}' not in total] for x, (n, _) in STATES.items() if x != 'us'}
    mute = [b for b, c in total.items() if b.endswith(('/usc', '/cfr', '/code')) and not c.get('texts')]
    words = [f"the official words of {'the sections' if any(b.startswith('us/') for b in mute) else 'the States’ sections'}, and with them some links, most of all from the law of the States to federal law"] if mute else []
    put(out + '/absent.tsv', ''.join(x + '\n' for x in [n + (f" ({' and '.join(l)})" if len(l) < 3 else '') for n, l in sorted(lacks.items()) if l] + words))
    s = lambda k: sum(c.get(k, 0) for c in total.values())
    print(f"{s('programs'):,} programs for {s('sections'):,} sections in force; {s('provisions'):,} provisions, {s('rules'):,} rules, {s('references'):,} references, {s('texts'):,} official texts; {time.time() - t0:.0f} s")


if __name__ == '__main__': main()

"""What the law of a State names outside of its own body of law: sections of federal law, and the statutes that its regulations rest on. `corpus.py` puts it with the references that each section gives by itself."""
import bisect, collections, glob, itertools, os, pickle, re, sqlite3
from multiprocessing import Pool
from corpus import FOLDERS, NEXT, between, official, order
from numerals import figures

PIN = r'(?:\s?\((?:\d{1,3}[A-Z]?|[A-Za-z]{1,5})\))*'
SIGN = r'(?:§+|[Ss]ections?\b|[Ss]ecs?\b\.?|[Ss]s?\.)'
ANN = r'(?:,? ?[Aa]nn(?:otated|\.))?'
GONE = ('repealed', 'reserved', 'expired', 'transferred', 'notYet')


def listed(num, dash=r'\s*[–—]\s*', again=SIGN):
    """A number with the part that is named, and a list of them: “12301(a), (d), or (g), 12302, or 12304”, “343 et seq., 347a and 347b”."""
    one = r'(?<![\w(])' + num + PIN; join = rf'(?:\s*[,;]\s*(?:(?:and|or|and/or|through|to)\s+)?|\s+(?:and|or|and/or|&|through|thru|to)\s+|{dash})'
    more = rf'(?:(?:{join}|\s*-\s*)\((?:\d{{1,3}}|[A-Za-z]{{1,5}})\){PIN})*(?:,?\s*et\.?\s?seq\b\.?|,?\s+and following\b|\s*\[[a-z ]{{4,20}}\])?'
    return one, rf'{one}{more}(?:{join}(?:{again}\s*)?{one}{NEXT}(?!\s*(?:United\s+States\s+Code|Code\s+of\s+Fed)){more})*'


# --- federal law: “15 United States Code section 8206”, “16 U.S.C. ss. 777 to 777k”, “section 1446 of title 28, United States Code”, “United States Code, title 29, section 2101”,
# “(commencing with Section 1396) of Chapter 7 of Title 42 of the United States Code”
NUM = r'\d+[A-Za-z]*(?:[.–-][0-9A-Za-z]+)*(?![0-9A-Za-z])'
DASH = r'\s*(?:[–—]|--)\s*|\s+-\s*(?=\d)|-\s+(?=\d)'
SEC, LIST = listed(NUM, DASH)
AFTER = listed(NUM, DASH, '§+')[1]  # in “42 U.S.C. 3607 or sections 46a-64c and 46a-64d” the last two are the State's own
CODE = r'(?:U\.?\s?S\.?\s?C\.?(?:\s?[AS]\b\.?)?|U\.\s?S\.\s?Code|[Uu]nited [Ss]tates [Cc]ode|C\.?\s?F\.?\s?R\.?|Code of Federal Regulations)(?:,? [Aa]nnotated)?(?!\s*,?\s*[Aa]pp(?:endix|x)?\b)'
WITHIN = r'(?:\)?,?(?:\s*(?:inclusive|as applicable)\b,?)?(?:\s*(?:and|or)\s+(?:[Cc]hapters?|[Pp]arts?|[Ss]ubchapters?)\s+[\w-]+(?:,? (?:and|or) \d+\w*)?)?)?(?:,?\s*(?:of|in|under),?\s+(?:[Ss]ub)?(?:[Cc]hapter|(?:(?<=[Ss]ub)t|[Tt])itle(?= (?:[IVX]|[A-Z]\b))|[Pp]art|[Aa]rticle|[Dd]ivision)\s+[\w.-]+(?:\s*\([^()]{0,60}\))?,?)*'  # “, inclusive, of Subchapter XIX of Chapter 7”, “or chapter 171”
PART = r'(?:\s*(?:[Cc]hapter|[Pp]art|[Ss]ubpart|[Ss]ubchapter)\s+[\w.-]+,?)*'
ANY = r'U\.?\s?S\.?\s?C|C\.?\s?F\.?\s?R|[Uu]nited\s+[Ss]tates|Code\s+of\s+Fed|ederal'
FEDERAL = [re.compile(rf'\b(?P<t>\d+),?\s*(?P<c>{CODE})(?:\s*\((?:C\.?F\.?R|U\.?S\.?C)\.?\))?\s*,?\s*(?:(?:{SIGN}|SECTIONS?|S(?=\d))\s*:?\s*){{0,2}}(?P<l>{AFTER})'),
           re.compile(rf'{SIGN}\s*(?P<l>{LIST}){WITHIN},?\s*(?:(?:of|in|under),?\s+)?(?:the )?[Tt]itle (?P<t>\d+),?\s*(?:of,? )?(?:the )?(?P<c>{CODE}|[Ff]ederal [Cc]ode)'),
           re.compile(rf'\b[Tt]itle (?P<t>\d+),?{PART}\s*{SIGN}\s*(?P<l>{LIST}),?\s*(?:of )?(?:the )?(?P<c>{CODE})'),
           re.compile(rf'(?P<c>{CODE}),?\s*(?:[Aa]nnotated,?\s*)?(?:\(?(?:19|20)\d\d\)?,?\s*)?[Tt]itle (?P<t>\d+),?{PART}\s*{SIGN}\s*(?P<l>{AFTER})'),
           re.compile(rf'\b[Tt]itle (?P<t>\d+),?\s*(?:of )?(?:the )?(?P<c>{CODE}),?{PART}\s*{SIGN}\s*(?P<l>{AFTER})')]

# the Code is named once for several titles, “Section 2701 of Title 18 of, and Section 222 of Title 47 of, the United States Code”, or before, or not at all: “the appropriate District Court of the United States in the manner provided by Section 1446 of Title 28”
SHORT = re.compile(rf'{SIGN}\s*(?P<l>{LIST}){WITHIN},?\s*(?:of|in|under),?\s+[Tt]itle (?P<t>\d+)(?![\w:-]|\.\d)(?P<c>)')
MORE = re.compile(rf'^,?(?: of)?,?\s*(?:and|or|,)\s+(?:{SIGN}\s*{LIST}{WITHIN},?\s*(?:of|in|under),?\s+[Tt]itle \d+,?(?: of)?,?\s*(?:and |or )?)+(?:the )?[Uu]nited [Ss]tates [Cc]ode')
OTHER = re.compile(r'^,? (?:of|in) (?:the )?(?!United States|Code of Fed|U\.)(?:[A-Z]|this|that|said|such|federal [A-Z]|general)|^,? (?:and |or )?(?:Section \w+ of Title [IVX]|Appendix)|^,? (?:[A-Z][\w.]+ ){1,4}(?:Code|Statutes|Laws|Regulations)\b|^,? \(')
NEAR = re.compile(r'\b(?:United States|[Ff]ederal (?:law|court|district|statute|act|government|agency))\b')

# --- the statutes of a State: “RCW 7.70.010”, “section 119.03 of the Revised Code”
OWN = {'ak': r'AS', 'al': r'(?:Ala\.? ?Code|Code of Ala(?:bama|\.))(?:,? 1975)?', 'ar': r'(?:Ark(?:ansas|\.) Code|A\.C\.A\.)', 'az': r'A\.R\.S\.?', 'co': r'C\.R\.S\.?(?:,? ?\(?(?:19|20)\d\d\)?)?', 'ct': r'(?:(?:Connecticut )?General Statutes|Conn\. ?Gen\. ?Stat\.|C\.G\.S\.)',
       'dc': r'D\.C\.? (?:Official )?Code', 'fl': r'(?:F\.S\.|FS\.?(?: Law Implemented)?|Fla\. Stat\.|Florida Statutes)', 'ga': r'(?:O\.C\.G\.A\.|Ga\. Code)', 'hi': r'(?:HRS|H\.R\.S\.|Haw(?:aii|\.) Rev(?:ised|\.) Stat(?:utes|\.))', 'ia': r'(?:Iowa Code(?: Supplement)?|the Code)',
       'id': r'(?:Idaho Code|I\.C\.)', 'in': r'(?:IC|I\.C\.|Ind(?:iana|\.) Code)', 'ks': r'K\.S\.A\.?(?: ?(?:19|20)\d\d ?Supp\.)?', 'ky': r'KRS', 'la': r'(?:La\. ?)?(?:R\.S\.|Rev\. Stat\.|Louisiana Revised Statutes)', 'mi': r'(?:MCLA?|M\.C\.L\.A?\.?|Michigan Compiled Laws)', 'mn': r'(?:Minnesota Statutes|Minn\. ?Stat\.)',
       'mo': r'(?:RSMo\.?|Mo\. ?Rev\. ?Stat\.)', 'ms': r'(?:Miss(?:issippi|\.) Code(?: of 1972)?|MS Code)', 'mt': r'(?:MCA|M\.C\.A\.|Mont(?:ana|\.) Code)', 'nc': r'(?:N\.?C\.? ?)?(?:G\.? ?S\.?|Gen\. ?Stat\.|North Carolina General Statutes?)', 'nd': r'(?:N\.?D\.?C\.?C\.?|N(?:orth|\.) ?D(?:akota|\.) Cent(?:ury|\.) Code)',
       'ne': r'(?:Neb\. ?Rev\. ?Stat\.|Nebraska Revised Statutes|R\.R\.S\.)', 'nh': r'RSA', 'nj': r'(?:N\.J\.S\.A?\.?|N\.J\. ?Stat\.|R\.S\.)', 'nm': r'(?:NMSA|N\.M\.S\.A\.?)(?:,? 1978)?', 'nv': r'NRS', 'oh': r'(?:O?\.?R\.?C\.?|(?:Ohio )?Revised Code)', 'or': r'(?:ORS|O\.R\.S\.|Oregon Revised Statutes?)',
       'ri': r'(?:R\.? ?I\.? ?Gen\.? ?Laws|RIGL|R\.I\.G\.L\.)', 'sc': r'(?:(?:S\.C\.|South Carolina) Code(?: of Laws)?|the Code)', 'sd': r'SDCL', 'tn': r'(?:T\.C\.A\.?|TCA|Tenn(?:essee|\.) Code)', 'ut': r'(?:Utah Code|U\.C\.A\.?)', 'va': r'(?:Code of Virginia|Va\. ?Code)', 'wa': r'RCW',
       'wi': r'Stats\.', 'wv': r'(?:W\. ?Va\.|West Virginia) Code(?! R)', 'wy': r'(?:W\. ?S\.|Wyo(?:ming|\.) Stat(?:utes?|\.))'}
# the title stands before the number: “18 V.S.A. § 4210”, “M.G.L. c. 149, § 148”
TITLED = {'de': r'(?P<t>\d+)\s*Del\. ?C\.', 'ok': r'(?P<t>\d+[A-Z]?)\s*O\. ?S\.(?: ?Supp\.)?(?: ?(?:19|20)\d\d)?', 'me': r'(?P<t>\d+(?:-[A-Z])?)\s*M\. ?R\. ?S\.(?: ?A\.)?', 'vt': r'(?P<t>\d+[A-Z]?)\s*V\.?S\.?A\.?', 'pa': r'(?P<t>\d+)\s*Pa\. ?C\. ?S\.(?: ?A\.)?', 'il': r'(?P<t>\d+)\s*ILCS',
          'ma': r'(?:M\. ?G\. ?L\.?|G\. ?L\.),?\s*c(?:h(?:apter|\.)?|\.)?\s*(?P<t>\d+[A-Z]{0,2})'}
NUMBER = r'\d+[A-Za-z]*(?:[.–:/-][0-9A-Za-z]+)*(?![0-9A-Za-z])'
ONE, MANY = listed(NUMBER, r'\s*(?:[–—]|--)\s*|\s+-\s+(?=\d)')
FED, ROWS = {}, {}
NUMBERED = {str(n) for n in range(1, 100)}
low = lambda t: t.lower().replace('–', '-')
plain = lambda n: ' '.join(w for w in re.findall(r'[a-z]+', re.sub(r"['’]s?\b", '', n.lower())) if w not in ('and', 'the', 'of', 'texas', 'california', 'maryland', 'new', 'york', 'state', 'consolidated', 'laws') or w == 'state')


def fed_ids(ids):
    FED.update({low(i): i for i in ids}); FED.update({i.replace('–', '-'): i for i in ids})
    for i in ids: ROWS.setdefault(i.rsplit('/', 1)[0], []).append((order(i), i))
    for l in ROWS.values(): l.sort()


def beside(i, step):
    """The section that comes next to a number that is gone: the end of a range may have been repealed."""
    l = ROWS.get(i.rsplit('/', 1)[0], []); k = bisect.bisect_left(l, (order(i), '')) + min(step, 0)
    return l[k][1] if 0 <= k < len(l) else None


def read(text, form, num, one, find, near=lambda m, n, step: None, range_=lambda m, a, b: True):
    """What one way of citing finds in a text: the sections with the part that is named, and the ranges."""
    out, runs = [], []
    for m in form.finditer(text):
        last, end = None, 0
        for x in re.finditer(one, m['l']):
            n = re.match(num, x[0])[0].rstrip('.–:/-'); i = find(m, n); gap = m['l'][end:x.start()]; end = x.end()
            over = last and re.search(r'\b(?:to|through|thru)\b|[–—-]', re.split(r'[,;](?!\s*(?:to|through)\b)|\b(?:and|or)\b', re.sub(r'\([^)]*\)', '', gap))[-1])
            if over and not i and re.fullmatch(r'\d+(?:\.\d+)?', n):  # “125.30 through 32”, “R.S. 39:1331 through 1342”
                sign = next((c for c in ':.' if c in last.rsplit('/', 1)[1]), None); i = sign and find(m, last.rsplit('/', 1)[1].rsplit(sign, 1)[0] + sign + n)
            if i and last and re.search(r'^[^,;]*[–—-]\s*$', gap) and order(i) < order(last): i = None; last = None; continue  # “1962(d)–17(a)” is one number
            if i:
                out.append((i, '/'.join(re.findall(r'\w+', x[0][len(n):]))))
                if over: runs.append((last, i))
                last = i; continue
            last = None
            if m['l'][end:end + 1] in ('-', '–') or text[m.end('l'):m.end('l') + 1] in ('-', '–') and end == len(m['l']): continue  # a number that is torn apart
            for k in [k for k, c in enumerate(n) if c in '-–']:  # “6101-6108”, “2101-09”
                a, b = n[:k], n[k + 1:]
                if not range_(m, a, b): continue
                if '.' in a and b.isdigit(): b = a[:a.rindex('.') + 1] + b
                elif b.isdigit() and re.search(r'\d+$', a) and len(b) < len(re.search(r'\d+$', a)[0]): b = a[:-len(b)] + b
                elif b.isalpha() and re.search(r'\d[a-z]+$', a) and len(b) == len(re.search(r'[a-z]+$', a)[0]): b = re.sub(r'[a-z]+$', '', a) + b  # “470aa-mm”
                p, q = find(m, a), find(m, b); digits = lambda x: len(re.match(r'\d*', x)[0])
                if digits(a) != digits(b) and not (p and q): continue
                if p and not q and re.match(r'\d', b): q = near(m, b, -1)
                elif q and not p: p = near(m, a, 1)
                if p and q and order(p) <= order(q): out += [(p, ''), (q, '')]; runs.append((p, q)); last = q; break
    return out, runs


def level(t):
    """One line, with one kind of space and hyphen; a list does not run on into the next item."""
    return re.sub(r'\s+', ' ', re.sub(r'\n(?=\s*(?:[(\[A-Z“"•]|\w{1,3}[.)]\s))', ' ¶ ', t.replace('‑', '-').replace('‐', '-')))


def federal(t, titles=None):
    """The federal sections that a text names, and the ranges of them: ([(id, pin)], [(first, last)]). `titles` are the numbered titles of the State's own law, () where it has none; None for the law of the United States."""
    out, runs = [], []
    body = lambda m: 'us/cfr' if 'F' in m['c'] and 'ederal' not in m['c'] or 'Regul' in m['c'] else 'us/usc'
    def find(m, n):
        n = f"{body(m)}/{m['t']}/{n}".replace('–', '-')
        return FED.get(n) or FED.get(n.lower()) or re.search(r'\d-[a-z]{1,2}$', n) and FED.get(re.sub(r'-([a-z]+)$', r'\1', n))  # “section 552-a of title 5”
    def near(m, n, step): return beside(f"{body(m)}/{m['t']}/{n}", step)
    def range_(m, a, b): return body(m) == 'us/usc' or '.' in a and ('.' in b or m['t'] not in ('26', '41', '48') and b.isdigit() and int(b) > int((re.findall(r'\.(\d+)$', a) or ['0'])[0]))  # “17.100-17.106”, “17.100-106”; “252.227-7018” is one number
    t = level(t)
    t = re.sub(r'((?:U\.?S\.?C|C\.?F\.?R)\.?,?\s)S(?=\d)', r'\1§ ', t)  # some States print § as S
    for form in FEDERAL: a, b = read(t, form, NUM, SEC, find, near, range_); out += a; runs += b
    if titles is None or not re.search(r'[Tt]itle \d', t): return out, runs
    def short(m, n):
        rest = t[m.end():m.end() + 400]
        if not MORE.match(rest):
            if OTHER.match(rest): return None
            before = t[max(0, m.start() - 600):m.start()]
            if m['t'] in titles or not re.search(rf"\b(?:[Tt]itle {m['t']},?(?: of)?(?: the)? (?:U\.? ?S\.? ?C|[Uu]nited [Ss]tates [Cc]ode)|{m['t']} (?:U\.? ?S\.? ?C|[Uu]nited [Ss]tates [Cc]ode))", before) and not NEAR.search(before[-160:]): return None
        return find(m, n)
    a, b = read(t, SHORT, NUM, SEC, short)
    return out + a, runs + b


def statutes(parsed, xx, rules=()):
    """A function that gives the statutes of a State that a text names in the usual way of that State, and their ranges."""
    f = f'{parsed}/{xx}-code.pkl'
    if not os.path.exists(f): return None
    with open(f, 'rb') as g: ids = [r['id'] for r in pickle.load(g)]
    by, at = collections.defaultdict(list), {}
    for i in ids: _, _, *fo, n = i.split('/'); by[low(n).replace('_', '/')].append(i); at[low('/'.join(fo)), low(n).replace('_', '/')] = i
    rules = {low(i.rsplit('/', 1)[1]).replace('_', '/') for i in rules}
    single = lambda m, n: (by.get(low(n)) or [None])[0] if len(by.get(low(n), ())) == 1 else None
    forms = []
    if xx in OWN:
        forms = [(re.compile(rf'(?<![\w.])(?:{OWN[xx]}){ANN}[,:]?\s*(?:{SIGN}\s*)*(?P<l>{MANY})'), single), (re.compile(rf'{SIGN}\s*(?P<l>{MANY})\s*,?\s*(?:of |in )?(?:the )?(?:{OWN[xx]})(?!\w)'), single)]
        if rules:  # a rule says “Section 63G-3-201” where its own numbers look different
            forms += [(re.compile(rf'(?:{SIGN}|\b[Ss]ubsections?)\s*(?P<l>{MANY})'), lambda m, n: single(m, n) if n.replace('–', '-').count('-') > 1 and low(n) not in rules else None)]
        else:  # what the code itself says without its name: “section 9-522(a)”, “[3-60A-5 to 3-60A-18 NMSA 1978]”, “(12A:9-101 et seq.)”
            whole = lambda m, n: single(m, n) if re.search(r'\d[A-Za-z]*[.:–-]\w', n) and len(re.findall(r'\d', n)) > 2 else None
            other = r'(?!\w|\(|,? (?:of|to) (?:the )?(?:[A-Z][\w’\']* )*(?:Act|Public Law|P\. ?L\.|Pub\.|[Ff]ederal|United States|Laws|Acts|Ordinance|former|[Tt]itle \d+,? (?:of the )?(?:United|U\.|Code of Fed))|,? eff)'
            if xx not in ('tx', 'ny', 'ca', 'md', 'il', 'pa', 'vt', 'de', 'ok', 'me'): forms.append((re.compile(rf'{SIGN}\s*(?P<l>{MANY}){other}'), whole))
            if xx == 'nm': forms.append((re.compile(rf'(?P<l>{MANY}),?\s+NMSA'), whole))
            if xx == 'nj': forms.append((re.compile(rf'(?<!A\.C\.)(?<!A\.C\. )(?<![\w.:-])(?P<l>(?=\d+[A-Z]?:\d+[A-Z]*-\d){MANY})'), whole))
    if xx in TITLED:
        def titled(m, n):
            t = low(m['t'])
            return at.get((t, low(n))) or at.get((t.replace('-', '_'), low(n)))
        forms = [(re.compile(rf'(?<![\w.])(?:{TITLED[xx]}){ANN},?\s*(?:{SIGN}\s*)*(?P<l>{MANY})'), titled)]
        if xx == 'ma':  # the commercial code is chapter 106 and the probate code chapter 190B: “section 3-104 of chapter 106”, and in them “section 9-522(a)”
            forms.append((re.compile(rf'{SIGN}\s*(?P<l>{MANY}),? (?:of|in) (?:said )?chapter (?P<t>\d+[A-Z]{{0,2}})\b'), lambda m, n: titled(m, n) if '-' in n else None))
            if not rules: here = re.compile(rf'{SIGN}\s*(?P<l>{MANY})(?!,? (?:of|in) (?:said )?chapter)')
    names = collections.defaultdict(set)
    for fo in {i.split('/')[2] for i in ids}:
        v = FOLDERS.get(f'{xx}/code', {}).get(fo.split('_')[0])
        ws = plain(v[1]).split() if v else []
        while ws:  # “criminal procedure cpl” is the Criminal Procedure Law too
            names[' '.join(ws)].add(fo)
            if len(ws) < 2 or not re.fullmatch(r'[b-df-hj-np-tv-z]+|envtl|e?ptl|fca|scpa|sapa|rpapl|bldgs|ecl|gov|agriculture|commerce', ws[-1]): break
            ws.pop()
    if len(names) > 5:  # “Labor Code § 1194”, “section 2904 of the Insurance Law”
        def in_code(m, n):
            ws = plain(m['n']).split(); k = next((' '.join(w) for w in [ws[j:] for j in range(len(ws))] + ([ws[j:-1] for j in range(len(ws) - 1)] if ws[-1:] == ['law'] else []) if ' '.join(w) in names), None)
            return k and next((i for i in by.get(low(n), ()) if i.split('/')[2] in names[k]), None)
        word = r"(?P<n>(?:[A-Z][\w'’.-]*(?:,? (?:and|&|of|the)|,| [-–])? ){0,5}[A-Z][\w'’.-]*)"
        forms += [(re.compile(rf'{word} (?:Code|Law|Article){ANN},?\s*{SIGN}\s*(?P<l>{MANY})'), in_code), (re.compile(rf'{SIGN}\s*(?P<l>{MANY}),? (?:of|in) (?:the )?{word} (?:Code|Law|Article)\b'), in_code)]
        whose = '|'.join(re.escape(k).replace(r'\ ', r',?[ -](?:and |the |of )?') for k in sorted(names, key=len, reverse=True))  # “the criminal procedure law”, in small letters
        small = rf"(?:of|in) (?:the )?(?i:(?P<n>{whose}) (?:code|law|article))\b"
        forms += [(re.compile(rf'{SIGN}\s*(?P<l>{MANY}),? {small}'), in_code)] if xx == 'ny' else []
        forms.append((re.compile(rf'{SIGN}\s*(?P<l>{MANY})(?=,?(?: (?:and|or))? {SIGN}\s*{MANY}(?:,?(?: (?:and|or))? {SIGN}\s*{MANY})?,? {small})'), in_code))  # “section 140.00 and section 140.05 of the penal law”
    def go(t, me=''):
        out, runs = [], []
        t = level(re.sub(r'\*+ ?', '', t))
        for form, find in forms: a, b = read(t, form, NUMBER, ONE, find); out += a; runs += b
        if xx == 'ma' and '-' in me.rsplit('/', 1)[-1]:
            a, b = read(t, here, NUMBER, ONE, lambda m, n: at.get((me.split('/')[2], low(n)))); out += a; runs += b
        return out, runs
    return go if forms else None


def numbered(xx):
    """The numbers of the titles of a State's code, where its law cites itself by them: “§ 5141 of Title 25” is Delaware's own."""
    return NUMBERED if xx not in ('ca', 'ny', 'md', 'or', 'nm', 'tx', 'ma', 'mi', 'mn', 'wi', 'ia', 'fl', 'nc', 'nh', 'nv', 'ne', 'mo', 'ks', 'oh', 'ct', 'hi', 'il', 'wv', 'in') else ()


def cited(a):
    """What the sections of a body of law add to what is known: [(citing, cited, pin)], and the ranges with everything that the section cites."""
    parsed, f = a
    xx = os.path.basename(f)[:2]
    with open(f, 'rb') as g: recs = pickle.load(g)
    own = statutes(parsed, xx, [r['id'] for r in recs] if f.endswith('-admin.pkl') else ()); titles = numbered(xx)
    out, spans = [], []
    for r in recs:
        t = r.get('text')
        if not t or r['status'] in GONE: continue
        t = figures(t, xx, r['id'])
        one, runs = federal(t, titles) if re.search(ANY, t) else ([], [])
        if own: x, y = own(t, r['id']); one += x; runs += y
        known, new = {b.split('#')[0] for _, b in r.get('to', [])} | {r['id']}, {}
        for i, pin in one:
            if i not in known and (i not in new or pin and not new[i]): new[i] = pin
        out += [(r['id'], i, pin) for i, pin in new.items()]
        runs = sorted({x for x in runs if x[0] != x[1]})
        if runs: spans.append((r['id'], runs, known | set(new)))
    return out, spans


def official_too(a):
    """The same for federal law, from the official words of its sections: “16 U.S.C. 3371-3378”, “section 5.13(d) of title 49, Code of Federal Regulations”."""
    text, body, known = a
    db, out, spans = sqlite3.connect(f'file:{text}?mode=ro', uri=True), [], []
    for i, have in known.items():
        t = (official(db, i, body) or (0, ''))[1]
        if not t or not re.search(ANY, t): continue
        one, runs = federal(t); new = {}
        for b, pin in one:
            if b != i and b not in have and (b not in new or pin and not new[b]): new[b] = pin
        out += [(i, b, pin) for b, pin in new.items()]
        runs = sorted({x for x in runs if x[0] != x[1]})
        if runs: spans.append((i, runs, have | set(new) | {i}))
    return out, spans


def add(parsed, to, by, text=None):
    """Adds to {citing: [[at, cited]]} and {cited: [citing]}; gives how many there are."""
    ids = []
    for body in ('us-usc', 'us-cfr'):
        if os.path.exists(f'{parsed}/{body}.pkl'):
            with open(f'{parsed}/{body}.pkl', 'rb') as f: ids += [r['id'] for r in pickle.load(f)]
    n, found, known = 0, collections.defaultdict(dict), {}
    have, laws = {i: set() for i in ids}, []
    if text:
        for body in ('us-usc', 'us-cfr'):
            if os.path.exists(f'{parsed}/{body}.pkl'):
                with open(f'{parsed}/{body}.pkl', 'rb') as f:
                    for r in pickle.load(f): have[r['id']] |= {b.split('#')[0] for _, b in r.get('to', [])}
        for i in ids: have[i] |= {b.split('#')[0] for _, b in to.get(i, ())}
        for b, l in by.items():
            for i in l:
                if i in have: have[i].add(b)
        for body in ('us/usc', 'us/cfr'):
            l = [i for i in ids if i.startswith(body)]; laws += [(text, body, {i: have[i] for i in l[k:k + 3000]}) for k in range(0, len(l), 3000)]
    files = sorted((f for f in glob.glob(parsed + '/*.pkl') if not os.path.basename(f).startswith('us-')), key=os.path.getsize, reverse=True)
    with Pool(6, fed_ids, (ids,)) as p:
        for one, spans in itertools.chain(p.imap_unordered(official_too, laws, 1), p.imap_unordered(cited, [(parsed, f) for f in files], 1)):
            n += len(one)
            for i, b, pin in one: to[i].append(['', b + ('#' + pin if pin else '')]); by[b].append(i)
            for i, runs, k in spans:
                known[i] = k
                for x in runs: found[x[0][:2]].setdefault(i, []).append(x)
    for xx, l in found.items():
        of = ids
        if xx != 'us':
            with open(f'{parsed}/{xx}-code.pkl', 'rb') as f: of = [r['id'] for r in pickle.load(f)]
        for x, me in between(l, [i for i in of if i[:2] == xx]).items():
            me = [i for i in sorted(me) if x not in known[i]]; n += len(me)
            if me: by[x] += me
    return n

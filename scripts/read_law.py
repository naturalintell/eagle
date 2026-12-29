"""Read the words of a law and write down its rules: who must, may or must not do what, if what, unless what, by when.

`read(text)` gives the subdivisions of a section and its rules, each at the subdivision where it stands, in the words of the law.
A lead-in (“An employer shall:”) is joined with each part of its list; the parts of a condition (“if the employee: (1) …; or (2) …”) become
conditions that all have to hold, or alternatives (a list inside the list of conditions).
"""
import json, os, re

_T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'read_law.json'), encoding='utf8'))
VERBS, OFFICE, KINDS = set(_T['verbs']), set(_T['office']), _T['kinds']

ROMAN = re.compile(r'^(?=[ivxl])(x{0,4})(ix|iv|v?i{0,3})$|^l(x{0,3})(ix|iv|v?i{0,3})$')
MARK = re.compile(r'^\s*(?:\(\s?([A-Za-z]{1,2}(?:\.\d{1,2})?|[ivxl]{1,7}|[IVXL]{1,7}|\d{1,3}(?:[.-]\d{1,2})?[a-z]?)\s?\)|([A-Z]|[IVXL]{1,6}|[a-z]|[ivxl]{1,6}|\d{1,2}(?:-[a-z])?)\.(?=\s|\(|$)|(\d{1,2}|[a-z])\)(?=\s))\s*')


def value(m): return next(g for g in m.groups() if g)


def classes(v):
    out = []; v = re.sub(r'(?<=[A-Za-z])\.\d+$', '', v)
    if v[0].isdigit(): return ['1']
    if ROMAN.match(v.lower()): out.append('i' if v.islower() else 'I')
    if len(v) == 1 or v == v[0] * 2: out.append('a' if v.islower() else 'A')
    return out or ['a' if v.islower() else 'A']


def rank(v, c):
    if c != '1' and '.' in v: return rank(v[:v.index('.')], c) + .1
    if c == '1': return float(re.match(r'\d+', v)[0]) + (.1 if re.match(r'\d+[.a-z-]', v) else 0)
    if c in 'iI':
        n = 0; ds = [dict(i=1, v=5, x=10, l=50)[x] for x in v.lower()]
        for a, b in zip(ds, ds[1:] + [0]): n += -a if a < b else a
        return n
    return (ord(v[0].lower()) - 96) + 26 * (len(v) - 1)


INLINE = re.compile(r'(?<=[a-z0-9)”"][.;:])(?: (?:and|or))?\s+(?=\((?:[a-z]|\d{1,2}|[A-Z])\)\s*(?:\(\w\)\s*)?[A-Z“"])')  # “… of the act. (b) The board …” in one line


class Node:
    __slots__ = ('path', 'text', 'kids', 'tail')
    def __init__(self, path, text=''): self.path, self.text, self.kids, self.tail = path, text, [], ''


def tree(text):
    """The subdivisions of a section. Which level a marker belongs to follows from its style and from what comes before and after it."""
    toks = []
    for line in INLINE.sub('\n', text).split('\n'):
        line = line.strip()
        if not line: continue
        while True:
            m = MARK.match(line)
            if not m or m[2] and len(m[2]) == 1 and m[2].isupper() and re.match(r'[A-Z]\.\s?[A-Z]\.', line): break
            v = value(m); wrap = '(' if m[1] else '.' if m[2] else ')'
            toks.append((v, wrap)); line = line[m.end():]
            if not line: break
        toks.append((None, line))
    marks = [t for t in toks if t[0]]
    root = Node(''); stack = [(None, None, 0, root)]; k = 0; last = root
    for t in toks:
        if t[0] is None:
            if last.text and (last.kids or last is not stack[-1][3]): last.tail += (' ' if last.tail else '') + t[1]
            elif last.kids: last.tail += (' ' if last.tail else '') + t[1]
            else: last.text += ('\n' if last.text else '') + t[1]
            continue
        v, wrap = t; k += 1
        cs = classes(v); best = None
        ahead = {x[0] for x in marks[k:k + 12] if x[1] == wrap}
        if len(cs) == 2 and v.lower() in ('i', 'v', 'x', 'l'):
            nxt = {'i': ('ii', 'j'), 'v': ('vi', 'w'), 'x': ('xi', 'y'), 'l': ('li', 'm')}[v.lower()]
            if v.isupper(): nxt = tuple(x.upper() for x in nxt)
            if nxt[0] in ahead and nxt[1] not in ahead: cs = [cs[0]]
            elif nxt[1] in ahead and nxt[0] not in ahead: cs = [cs[1]]
        for d in range(len(stack) - 1, 0, -1):  # the next one of a level that is open
            w, c, n, _ = stack[d]
            if w == wrap and c in cs and 0 < rank(v, c) - n <= 1.2: best = (d, c); break
        if not best and any(rank(v, c) == 1 for c in cs):
            c = next(c for c in cs if rank(v, c) == 1)
            # a list that begins anew, as in each article of a compact, stands where the list before it stood
            best = (next((d for d in range(1, len(stack)) if stack[d][:2] == (wrap, c)), len(stack)), c)
        if not best:
            for d in range(len(stack) - 1, 0, -1):
                w, c, n, _ = stack[d]
                if w == wrap and c in cs and rank(v, c) > n: best = (d, c); break
        if not best: best = (len(stack), cs[-1])
        d, c = best; stack = stack[:d]
        up = stack[-1][3]; node = Node((up.path + '/' if up.path else '') + v)
        up.kids.append(node); stack.append((wrap, c, rank(v, c), node)); last = node
    return root


# ---- sentences

ABBR = re.compile(r'(?:\b(?:No|Nos|Sec|Secs|Art|Ch|Pt|Stat|Rev|Ann|Gen|Inc|Co|Corp|Ltd|Dr|Mr|Mrs|Ms|Jr|Sr|St|Ave|Dept|Div|Reg|Regs|Const|Pub|Subd|Par|Cir|Supp|Fed|App|Cal|Ct|vs?|et|al|seq|cf|e\.g|i\.e|viz|Sess|Gov|Bus|Prof|Civ|Crim|Proc|Com|Lab|Ins|Tit|Mt|Ft|Approx|Est|Univ|Assn|Bros)|\b[A-Z]|\bU\.S|\b[ap]\.m|\bs|\bss)\.$')


def sentences(t):
    out, a = [], 0
    for m in re.finditer(r'[.;](?:["”’)]*)\s+(?=["“‘(]?[A-Z0-9§])|[.](?:["”’)]*)$|\n', t):
        s = t[a:m.start() + (0 if m[0] == '\n' else 1)]
        if m[0] != '\n' and m[0][0] == '.' and ABBR.search(s): continue
        if m[0][0] == ';' and not re.match(r'(?:Provided|And provided|However|Except)', t[m.end():]): continue
        s = t[a:m.end()].strip()
        if s: out.append(s)
        a = m.end()
    if t[a:].strip(): out.append(t[a:].strip())
    return out


def mask(t):
    """The same length, with what stands in quotation marks or brackets blotted out, so that no word in it is taken for a word of the sentence."""
    t = re.sub(r'“[^”]*”|"[^"]*"', lambda m: '¤' * len(m[0]), t)
    for _ in range(3): t = re.sub(r'\([^()]*\)', lambda m: '¤' * len(m[0]), t)
    return t


ACTORS = r'(?:person|individual|employer|employee|owner|operator|licensee|applicant|party|corporation|entity|court|judge|officer|agency|department|board|commission|municipality|county|city|town|school|district|insurer|lender|landlord|tenant|buyer|seller|dealer|provider|hospital|facility|vendor|contractor|member|director|trustee|child|parent|student|teacher|patient|physician|bank|company|partnership|association|firm|business|organization|holder|permittee|manufacturer|driver|consumer|creditor|debtor|taxpayer|voter|candidate|juvenile|minor|defendant|plaintiff|victim|offender|retailer|distributor|producer|carrier|partner|shareholder|authority|registrant|recipient|claimant|beneficiary|worker|resident|veteran|utility|state|governor|secretary|commissioner|superintendent|administrator|sheriff|clerk|treasurer|auditor|attorney|council|legislature)s?'
TIME = r'(?:(?:no|not) (?:later|less|more|earlier|sooner) than|within|at least|by|on or before|on or after|on and after|from and after|after|before|prior to|upon|until|during|immediately (?:upon|after|following)|promptly (?:upon|after)|as soon as|beginning|commencing|effective|starting|following|every|each year|annually|on)\b'
SCOPE = r'(?:for (?:the )?purposes? of|as used in|in|under|when used in|with(?:in)? (?:the meaning|respect to)|with regard to|with respect to|in the case of|as to)\b'
LEADS = [('if', r"(?:if|when|whenever|where|wherever|in the event(?: that)?|in the event of|in any (?:case|proceeding|action|prosecution|instance)|in all cases|in cases? (?:in which|where|when|of)|provided(?:,? however,?)? that if|as long as|so long as|to the extent(?: that)?|only if|once|while|should|in the case of)\b"),
         ('unless', r'(?:unless|except(?:ing)?(?: (?:as|for|that|when|where|if|in|to|under|upon|with|by|pursuant))*|other than|with the exception of)\b'),
         ('when', TIME), ('scope', SCOPE), ('none', r'(?:notwithstanding|subject to|pursuant to|in accordance with|in addition(?: to)?|as provided|as required|in order to|to|consistent with|regardless of|without|with|under|except as|based (?:up)?on|by|at|for|however|further|moreover|furthermore|provided(?:,? however,?)?(?: that)?|also|therefore|otherwise|likewise|such|thereafter|at the|in)\b')]
LEADS = [(k, re.compile(r'(?:and |or |but )?' + p, re.I)) for k, p in LEADS]

MODAL = re.compile(r"\b(?:(shall|must|will|may|can|should) (not|only|never|neither)\b|(shall|must|may|cannot|will)\b|(is|are|was|were|be) (not )?(entitled to|prohibited from|required to|authorized to|empowered to|permitted to|allowed to|obligated to|exempt from|exempted from|directed to|eligible (?:for|to)|guilty of|liable (?:to|for)|subject to|unlawful|deemed|presumed|void|established|created|appropriated|punishable)|(has|have) (no )?(the right to|a right to|the (?:power|authority|duty|responsibility|burden)|power to|authority to|jurisdiction|a cause of action)|(does|do) not (apply|include|prohibit|limit|affect|require|preclude|constitute|prevent|authorize)|(needs?|need) not|(commits?|constitutes?|means?|includes?|applies|apply|becomes?|expires?|terminates?|takes? effect|governs?|supersedes?|controls?|consists? of|violates?|forfeits?|authorizes?|requires?|prohibits?|is|are|has|have)\b)", re.I)
REL = re.compile(r'\b(?:who|whom|which|that|whose|where|when|as|if|unless|until|before|after|whether|than|while)\b(?:\s+(?:the|a|an|any|such|he|she|it|they|person|does|do|did|also|otherwise|has|have|was|is|are|then|there|so|knowingly|willfully|intentionally|[A-Za-z]+ly)){0,3}\s*$', re.I)


def split_lead(s):
    """The clauses that stand before the main clause: [(kind, words)], and the rest."""
    out = []
    for _ in range(6):
        m0 = mask(s)
        hit = next(((k, m) for k, p in LEADS for m in [p.match(m0)] if m), None)
        if not hit: break
        k, m = hit
        if re.match(r'(?:such|to|with|for|in|by|at|under) (?=\w+ (?:shall|may|must)\b)', m0, re.I): break
        cut = None; bare = m.end()
        then = re.search(r',? then,? (?=(?:the|an?|any|each|every|no|all|such|this|that|these|it|he|she|they|there)\b)', m0) if k == 'if' else None
        if then: out.append((k, s[:then.start()].strip())); s = s[then.end():].strip(); continue
        for c in re.finditer(r',', m0):
            if k in ('if', 'unless'):  # “If, within ten days after the notice, the employer pays …, the employee shall …”
                said = m0[m.end():c.start()].strip(' ,')
                if len(said.split()) < 2 or re.match(rf'(?:{TIME}|at|on|in|as|under|for|pursuant to|with|without|because of)', said, re.I) and not MODAL.search(said) and c.start() - m.start() < 160 and MODAL.search(m0, c.end()) and len(re.findall(',', m0[c.end():])) >= 1: continue
            rest = m0[c.end():].lstrip()
            if re.match(r'(?:and|or|nor|but not|including|such as|as|whether|which|who|that)\b', rest, re.I) and not re.match(r'(?:as used|as provided)', rest, re.I): continue
            q = MODAL.search(rest)
            if not q: continue
            j = rest.find(',')
            if any(p.match(rest) for _, p in LEADS[:4]) or 0 <= q.start() <= 230 and (j < 0 or q.start() < j or re.match(r"(?:the|an?|any|each|every|no|all|such|this|that|these|it|he|she|they|there|his|her|its|their|either|both|one|nothing|[A-Z])", rest)):
                cut = c.start(); break
        if cut is None: break
        words_ = s[:cut].strip()
        if k == 'none' and re.match(r'(?:provided|however|further|moreover|furthermore|also|therefore|likewise|and|but)\b', words_, re.I): pass
        out.append((k, words_)); s = s[cut + 1:].strip()
    return out, s


TRAIL = re.compile(r"(?:,\s*|\s+)(?:(only if|if(?! (?:any|applicable|necessary|appropriate|possible|so|practicable|not|available|known|needed|required|requested)\b[^a-z]*(?:[,;.)]|$|to|and|or|by|in|of|the))|when|whenever|where(?! the context)|in the event(?: that)?|provided,? (?:however,? )?that(?! (?:nothing|no)\b)|as long as|so long as|on condition that|to the extent(?: that)?)|(unless|except (?:as|that|for|when|where|if|in|to|upon|by|under|pursuant to|with)|other than)|((?:(?:no|not) (?:later|less|more|sooner|earlier) than|within|at least|by|on or before|before|prior to|until|upon|after|at the time of|during|immediately (?:upon|after)|as soon as)(?=[^,;]{0,60}?(?:\b(?:days?|hours?|months?|years?|weeks?|minutes?|January|February|March|April|May|June|July|August|September|October|November|December|receipt|expiration|termination|completion|notice|request|filing|date|time|death|hearing|commencement|end|beginning)\b))))\s+", re.I)
WHEN_ONLY = re.compile(r'^(?:in writing|the)', re.I)


def split_trail(p):
    """What the rule says, and the conditions, exceptions and times that follow it."""
    m0 = mask(p); hits = [m for m in TRAIL.finditer(m0) if m.start() > 0]
    out = {'if': [], 'unless': [], 'when': []}
    if not hits: return p.strip(), out
    keep = p[:hits[0].start()]
    if len(re.findall(r'\w+', keep)) < 1: hits = hits[1:]; keep = p[:hits[0].start()] if hits else p
    more = ''
    for a, b in zip(hits, hits[1:] + [None]):
        body = p[a.end():b.start() if b else len(p)].strip(' ,;.')
        if not body: continue
        if a[1]: out['if'].append(body)
        elif a[2]:
            out['unless'].append((re.sub(r'(?i)^(?:except|unless|other than)\s*', '', a[2]) + ' ' + body).strip() if not a[2].lower().startswith('unless') else body)
        else:
            t = (a[3] + ' ' + body).strip()
            if re.match(r'(?:by|during|upon|after|before|until|within|at least)\b', a[3], re.I) and len(t.split()) > 22: more += ' ' + t; continue
            out['when'].append(t)
    return (keep + more).strip(), out


REFS_ONLY = re.compile(r'^(?:as )?(?:is |are |may be |otherwise |specifically |expressly |hereinafter |hereafter |herein )*(?:provided|required|authorized|permitted|specified|prescribed|set forth|stated|allowed|described|limited)\b', re.I)
ART = re.compile(r'^(?:(?:the|an?|any|each|every|all|such|said|this|that|these|those|no|either|both|one or more|any such|every such)\s+)+', re.I)
WHO_REL = re.compile(r"^(.{3,80}?)[, ]+(who|that|which|whose|convicted of|found guilty of|charged with|engaged in|engaging in|employed (?:by|in)|licensed (?:under|by|pursuant)|subject to|violating|holding|operating|receiving|having|with|aggrieved by|required to|authorized to|seeking|applying for|making|owning|not)\s+(.+)$", re.S)
UNLAWFUL = re.compile(r'^\s*(?:it (?:is|shall be) (?:hereby )?(?:declared )?(?:to be )?(?:unlawful|illegal|an offense|a violation|a misdemeanor|a felony|prohibited)[^,.;]{0,60}?(?: for (?P<w>.+?))? to (?P<x>.+))$', re.I | re.S)
NOTHING = re.compile(r'^\s*(?:nothing (?:contained )?(?:in|herein)|no provision of|(?:the provisions of )?this (?:section|chapter|article|part|act|subsection|title|code|subchapter|paragraph|rule|subdivision)[^.]{0,60}? (?:does|do|shall) not (?:apply|be construed|prohibit|affect|limit|require|prevent|preclude))', re.I)
PEN = re.compile(r'\b(?:guilty of|punish(?:ed|able|ment)|misdemeanor|felony|civil penalty|civil fine|administrative (?:fine|penalty)|be fined|a fine of|imprison(?:ed|ment)|infraction|penalty of|penalties|criminal penalty)\b', re.I)
AMT = re.compile(r'\$\s?\d[\d,]*(?:\.\d+)?(?: (?:million|billion|thousand))?|\b(?:\d+(?:\.\d+)?|[a-z-]+) (?:percent|per cent)\b|\b\d+(?:\.\d+)?%')


def head_noun(w):
    t = re.sub(r"[^A-Za-z '’-]", ' ', re.split(r'\b(?:of|for|in|to|who|that|which|with|under|by|on|or)\b|,', ART.sub('', w))[0]).split()
    return t[-1].lower() if t else ''


def office(w):
    t = ART.sub('', w).strip().lower()
    return head_noun(w) in OFFICE or bool(re.match(r'(?:secretary|commissioner|director|department|division|board|commission|court|attorney general|governor|state|superintendent|council|authority|agency|bureau|office|judge|chief)\b', t))


def clean(t): return re.sub(r'\s+', ' ', t).strip(' ,;:.–—-')


def cut(t, n):
    """At most n letters, ending with a whole word, if possible at a comma."""
    t = clean(t)
    if len(t) <= n: return t
    k = max(t.rfind(', ', 0, n), t.rfind('; ', 0, n))
    return clean(t[:k if k > n * .6 else t.rfind(' ', 0, n)])


COMPLEMENT = set('evidence fact finding notice determination proof statement certification showing requirement condition belief allegation presumption provision assurance declaration opinion conclusion order understanding extent'.split())


def subject(w):
    """Who the rule is about, and what the sentence says about them (“a person who violates this section”)."""
    w = re.sub(r'^only\s+(?=an?\b|the\b|persons?\b)', '', clean(w), flags=re.I); conds = []
    if re.match(r'nothing\b', w, re.I): return 'this section', []
    m = WHO_REL.match(w)
    if m and m[2].lower() == 'that' and head_noun(m[1]) in COMPLEMENT: m = None
    if m and len(m[3].split()) >= 2 and not re.search(r'\b(?:and|or)\s*$', m[1]) and mask(m[1]).count('¤') == 0:
        who = ART.sub('', clean(m[1])); r = m[2].lower(); n = head_noun(m[1]) or who
        if r in ('who', 'that', 'which'): conds.append(f'{who} {m[3]}')
        elif r == 'whose': conds.append(f'{who} whose {m[3]}')
        elif r in ('with', 'having'): conds.append(f'{who} has {m[3]}')
        elif r == 'not': conds.append(f'{who} is not {m[3]}')
        else: conds.append(f'{who} {"is " if r.split()[0] in ("convicted", "found", "charged", "engaged", "employed", "licensed", "subject", "aggrieved", "required", "authorized") else ""}{m[2]} {m[3]}')
        w = who
    return cut(ART.sub('', w), 120), [cut(c, 240) for c in conds]


TRACE = None


def kind_of(neg, modal, x, who):
    """Which legal element the words state."""
    if TRACE is not None: TRACE[(who, x)] = modal
    x = x.lower(); ws = re.findall(r'[a-z]+', x)[:3]; off = 'o' if office(who) else 'p'
    k = next((KINDS[y] for n in (3, 2, 1) for y in (f"{modal}|{off}|{' '.join(ws[:n])}", f"{modal}|{' '.join(ws[:n])}") if len(ws) >= n and y in KINDS), None)
    k = k or KINDS.get(f'{modal}|{off}') or {'may': 'permission', 'can': 'permission', 'shall': 'duty', 'must': 'duty', 'will': 'duty'}.get(modal, 'effect')
    if re.match(r'(?:is |are |be |remain )(?:not subject to|(?:hereby )?exempt)', x): k = 'exemption'
    if off == 'p' and modal in ('shall', 'may', 'is', 'must', 'commits', 'constitutes') and re.search(r'\b(?:guilty of|punish(?:ed|able)|fined|imprison|civil penalty|penalty of|fine of|misdemeanor|felony|infraction)\b', x[:160]): k = 'penalty'
    if modal in ('may', 'can') and k in ('permission', 'power'): k = 'power' if off == 'o' else 'permission'
    return k


def clause(s, ctx):
    """The rules of one main clause: [(kind, who, what, conditions of the subject)]."""
    m0 = mask(s)
    m = UNLAWFUL.match(s)
    if m:
        who, cs = subject(m['w'] or 'person'); return [('prohibition', who, m['x'], cs)]
    m = re.match(r'^\s*(?:the terms?|the words?|the phrase|")?\s*[“"‘\']([^”"]{1,120})[”"’\']\s*(?:,? (?:or|and) [“"][^”"]+[”"])*\s*(?:,?[^.;]{0,120}?,?)?\s*\b(means?|shall mean|includes?|shall include|refers? to|has the (?:same )?meaning|have the (?:same )?meaning|does not include|shall have the (?:same )?meaning|is|are|also means|also includes)\b\s*(.*)$', s, re.I | re.S)
    if m:
        v = m[2].lower(); x = m[3]
        if 'meaning' in v: x = 'has the meaning ' + x
        elif 'not include' in v: x = 'does not include ' + x
        elif 'include' in v: x = 'includes ' + x
        elif v == 'is' or v == 'are': x = v + ' ' + x
        return [('definition', m[1].strip(' ,.'), x, [])]
    m = re.match(r'^(?:the (?:terms?|words?|phrase|amount of|definition of) )?[^“"]{0,60}[“"]([^”"]{1,120})[”"][^“”".;]{0,160}?\b(?:shall |must |may |does |do )?(means?|refers? to|not include|includes?|has the meaning|have the meaning)\b\s*(.+)$', s, re.I | re.S)
    if m and not re.search(r'\b(?:shall|may|must)\b', mask(s[:m.start(2)]).replace('shall ', '', 1)):
        v = m[2].lower(); return [('definition', m[1].strip(' ,.'), {'not include': 'does not include ', 'include': 'includes ', 'includes': 'includes '}.get(v, 'has the meaning ' if 'meaning' in v else '') + m[3], [])]
    if NOTHING.match(s):
        m = MODAL.search(m0); a = m.start() if m else 0
        q = re.search(r'\b(?:does not|do not|shall not|shall|may) ?(?:be (?:construed|deemed|interpreted|held)(?: (?:to|as))?|apply(?: to)?|\w+)', m0)
        if q:
            x = s[q.start():]; t = re.search(r'\bappl(?:y|ies|icable) to (.+)', x, re.S)
            if t:
                who, cs = subject(t[1]); return [('exemption', who, clean(s[:q.end()]), cs)]
            return [('exemption', cut(ART.sub('', s[:q.start()]), 120) or 'this section', x if not s.lower().lstrip().startswith('nothing') else 'nothing here is to ' + re.sub(r'^(?:shall|may|does|do) (?:not )?(?:be (?:construed|deemed|interpreted|held) (?:to|as) ?)?', '', x), [])]
    # the main verb: the first one that does not belong to a clause inside the subject
    best = None
    for m in MODAL.finditer(m0):
        before = m0[:m.start()]
        if not re.search(r'\w', before): continue
        weak = bool(m[13])
        if REL.search(before): continue
        tail = re.split(r'\b(?:who|which|that|whose|where|when|if)\b', before)[-1]
        if tail is not before and len(tail.split()) <= 2 and len(before.split()) > len(tail.split()) and weak: continue
        if weak and best is None:
            strong = next((n for n in MODAL.finditer(m0, m.end()) if (n[1] or n[3] or n[4]) and not REL.search(m0[:n.start()])), None)
            if strong and re.search(r'\b(?:who|which|that|whose)\b', before): continue
            if re.search(r'\b(?:who|which|that|whose)\b[^,]*$', before) and any(not REL.search(m0[:n.start()]) for n in MODAL.finditer(m0, m.end()) if n[13]): continue
        best = m; break
    if not best:  # no verb of duty, right or being: what the law does by saying so
        m = re.match(r'^([^,;]{2,160}?)\s+((?:continues?|remains?|survives?|lapses?|ends|begins|runs|vests?|inures?) .+|(?:does|do) not \w.+|(?:retains?|waives?|implements?|refers? to|relates? to|creates?|extends?|consents?|ratif(?:y|ies)|adopts?|declares?|finds?) .+)$', s, re.I | re.S)
        if not m or REL.search(m[1]) or re.match(r'\W*(?:if|when|where|whether|unless|because|to|that|by)\b', m[1], re.I): return []
        who, cs = subject(m[1]); return [('effect', who, clean(m[2]), cs)] if who else []
    m = best; w, rest = s[:m.start()], s[m.end():].strip()
    verb = m[0].lower(); neg = False; out = []
    if m[1]: modal, neg = m[1].lower(), m[2].lower() in ('not', 'never', 'neither')
    elif m[3]: modal = m[3].lower(); neg = modal == 'cannot'
    elif m[4]:
        neg = bool(m[5]); p = m[6].lower(); modal = 'is'
        rest = p + ' ' + rest
        for a, b in (('entitled to', 'right'), ('prohibited from', 'prohibition'), ('required to', 'duty'), ('directed to', 'duty'), ('obligated to', 'duty'), ('authorized to', 'may'), ('empowered to', 'may'), ('permitted to', 'may'), ('allowed to', 'may'), ('exempt', 'exemption')):
            if p.startswith(a):
                x = rest[len(a):].strip()
                who, cs = subject(w)
                if b == 'may': k = 'prohibition' if neg else kind_of(False, 'may', x, who)
                elif b == 'duty' and neg: k, x = 'exemption', 'is not required to ' + x
                elif b == 'right' and neg: k, x = 'effect', 'is not entitled to ' + x
                elif b == 'exemption': k, x = 'exemption', 'is ' + ('not ' if neg else '') + p + ' ' + x
                else: k = b
                return [(k, who, x, cs)]
        if neg: rest = 'not ' + rest
        rest = m[4].lower() + ' ' + rest
    elif m[7]:
        p = m[9].lower(); who, cs = subject(w); x = rest
        if 'right' in p: return [('right', who, x, cs)] if not m[8] else [('effect', who, 'has no right to ' + x, cs)]
        if 'power' in p or 'authority' in p or 'jurisdiction' in p:
            return [('power', who, re.sub(r'^(?:and (?:the )?(?:authority|duty|power|responsibility) )?to\s+', '', x, flags=re.I) if x.startswith(('to ', 'and ')) else f'{p} {x}', cs)]
        if 'duty' in p or 'responsib' in p or 'burden' in p: return [('duty', who, re.sub(r'^to\s+', '', x) if x.startswith('to ') else f'bear {p} {x}', cs)]
        rest = f"{m[7].lower()} {m[8] or ''}{p} {rest}"; modal = 'has'
    elif m[10]: rest = f'{m[10].lower()} not {m[11].lower()} {rest}'; modal = 'does not'
    elif m[12]: who, cs = subject(w); return [('exemption', who, 'need not ' + rest, cs)]
    else: rest = f'{m[13]} {rest}'; modal = m[13].lower()
    no = re.match(r'^\s*(?:no|neither|none of)\s+(.+)$', w, re.I | re.S)
    if no and modal in ('shall', 'may', 'must', 'will', 'can'): neg = True; w = no[1]
    # “each employer and employee shall” keeps its subject; “he” is the one of the sentence before
    who, cs = subject(w)
    if re.match(r'^(?:he|she|it|they|he or she|she or he|such person|the same|who|which)$', who, re.I) and ctx.get('who'): who = ctx['who']
    if not who: who = ctx.get('who') or 'this'
    rest = re.sub(r'^,?\s*(?:but|and) (?:is|are|shall|need|does) not (?:be )?(?:required|obligated|have|need)? ?to,?\s+|^,[^,]{3,80},\s+(?=[a-z]+ )', '', rest)
    rest = re.sub(r'^(?:also|then|thereupon|further|promptly|immediately|in addition|likewise|only)\s+(?=[a-z])', '', rest)
    # several predicates: “shall keep records and may charge a fee”
    parts = []; a = 0; r0 = mask(rest)
    for q in re.finditer(r'(?:,|;)?\s+(?:and|or|but)\s+(?:(shall|must|may|will) (not )?|(is|are) (?=(?:guilty|liable|entitled|subject)))', r0):
        parts.append((modal, neg, rest[a:q.start()])); a = q.end()
        modal, neg = (q[1] or 'is').lower(), bool(q[2])
        if q[3]: a = q.start(3)
    parts.append((modal, neg, rest[a:]))
    for md, ng, x in parts:
        x = x.strip()
        if not x: continue
        if ng and md in ('shall', 'must', 'may', 'will', 'can', 'cannot'):
            y = x.lower()
            if re.match(r'be (?:construed|deemed|considered|held|liable|required|subject|responsible|affected|entitled|eligible|grounds|counted|included|admissible|valid|effective)\b|(?:apply|affect|constitute|exceed|have (?:any )?effect|include|preclude|limit|impair|bar|relieve|prevent)\b', y):
                k = 'exemption' if re.match(r'(?:be (?:liable|required|subject|responsible)|apply)\b', y) else 'effect' if not y.startswith('exceed') else 'prohibition'
                out.append((k, who, (f'{md} not ' if k != 'prohibition' else '') + x, cs)); continue
            out.append(('prohibition', who, x, cs))
        else:
            h = next(((k, m) for k, q in HAVE for m in [q.match(x)] if m), None)
            if h:
                x = x[h[1].end():]; k = kind_of(ng, 'may', x, who) if h[0] == 'may' else h[0]
            else: k = kind_of(ng, md, x, who)
            out.append((k, who, x, cs))
    return out


SUBJ = r"(?:the|an?|any|each|every|no|such|this|that|these|all|he|she|it|they)\b"
SECOND = re.compile(rf"([,;] (?:and|but|or)|;) (?={SUBJ}(?: [\w'’¤/-]+){{0,12}} (?:shall|may|must|is|are)\b)", re.I)
FOLLOW = re.compile(r'[,;:]?\s*(?:(?:do|does|perform|comply with|meet|satisfy|include|contain)?\s*(?:all|any|any one|one|one or more|either|both|each|at least one|any or all|any one or more|only)?\s*(?:of)?\s*the following(?: \w+){0,4}|as follows|the following(?: \w+){0,4}|namely|either|both|all of the following|any of the following)?\s*[:—–-]*\s*$', re.I)
OPEN_COND = re.compile(r'\b(if|when|where|whenever|unless|except(?: that| as| when| if| for| to)?|provided that|only if|who|which|that)\b(?=([^:.;]*)$)', re.I)


CAPTION = re.compile(r'^[A-Z][^.;:]{2,110}\.\s?(?:--|—|–)\s*(?=\S)')
HAVE = [('right', r'(?:have|has) (?:the|a) right to |be entitled to '), ('power', r'(?:have|has) (?:the |full |all )?(?:power|authority|jurisdiction)(?:,? (?:and|or) (?:the )?(?:power|authority|duty|jurisdiction|responsibility))? to '),
        ('duty', r'(?:have|has) (?:the|a) (?:duty|responsibility|obligation) to |be (?:required|obligated|directed) to '), ('prohibition', r'be prohibited from '), ('may', r'be (?:authorized|empowered|permitted|allowed)(?: and (?:directed|required|empowered))? to ')]
HAVE = [(k, re.compile(p, re.I)) for k, p in HAVE]


def rules_of(s, at, ctx, extra=None, quote=None):
    """The rules of one sentence."""
    s = re.sub(r'\s+', ' ', s).strip()
    s = re.sub(r'^(?:that|provided,? (?:however,? )?that|and provided(?: further)?,? that|however,|but|and|or|then|also,)\s+(?=\w)', '', s, flags=re.I) if not re.match(r'(?:that|and|or) (?:is|are|shall|may|has)\b', s, re.I) else s
    s = CAPTION.sub('', s)
    if len(s) < 8: return []
    leads, main = split_lead(s)
    if re.match(r'(?:unless |except (?:as|where|when) )?(?:the )?context (?:clearly |otherwise |plainly )?(?:requires|indicates)', main, re.I) or not re.search(r'\w', main): return []
    main = re.sub(r'^then\s+', '', main)
    more = SECOND.search(mask(main))
    if more and MODAL.search(mask(main[:more.start()])) and not (extra or REL.search(mask(main[:more.start()]))):
        a, b = main[:more.start()], main[more.end(1):].strip(' ,')
        pre = s[:len(s) - len(main)] if s.endswith(main) else ''
        return rules_of(pre + a, at, ctx, None, quote or s) + rules_of(pre + b, at, ctx, None, quote or s)
    conds = {'if': [], 'unless': [], 'when': [], 'scope': []}
    for k, w in leads:
        if k == 'none': continue
        b = clean(w)
        if k == 'if':
            b = re.sub(r'^(?:and |or |but )?(?:if|when(?:ever)?|where(?:ver)?|in the event(?: that| of)?|in (?:any|all) (?:cases?|instance) (?:in which|where|when)|in cases? (?:in which|where|when|of)|provided(?:,? however,?)? that if|as long as|so long as|only if|once|while),?\s+', '', b, flags=re.I)
            conds['if'].append(b)
        elif k == 'unless':
            b = re.sub(r'^(?:and |or |but )?(?:unless|except(?:ing)?|other than|with the exception of),?\s+', '', b, flags=re.I)
            if not REFS_ONLY.match(b): conds['unless'].append(b)
        elif k == 'when': conds['when'].append(b)
        else: conds['scope'].append(re.sub(r'^(?:for (?:the )?purposes? of|as used in|in|under|when used in)\s+', '', b, flags=re.I))
    out = []
    for kind, who, x, cs in clause(main, ctx):
        c = {k: list(v) for k, v in conds.items()}
        if kind != 'definition':
            x, t = split_trail(x)
            for k in ('if', 'when'): c[k] += t[k]
            c['unless'] += [u for u in t['unless'] if not REFS_ONLY.match(u)]
        c['if'] = cs + c['if']
        x = clean(x)
        if not x: continue
        r = {'at': at, 'kind': kind, 'who': cut(who, 120) or 'this', 'what': cut(x, 280)}
        a = AMT.search(x)
        if a and kind != 'definition': r['amount'] = a[0]
        for k in ('if', 'unless'):
            v = [cut(y, 240) for y in c[k] if len(clean(y).split()) > 1]
            if v: r[k] = v
        if c['when']:
            r['when'] = cut(c['when'][0], 160)
            for y in c['when'][1:]: r.setdefault('if', []).append(cut(y, 200))
        if c['scope'] and kind == 'definition': r['scope'] = cut(c['scope'][0], 100)
        if extra: extra(r)
        r['quote'] = quote or s
        out.append(r)
    if out and out[-1]['kind'] != 'definition': ctx['who'] = out[-1]['who']
    return out


def fragment(t):
    """Is this a part of a list and no sentence of its own?"""
    m0 = mask(clean(t)); m = MODAL.search(m0)
    if not m or t[:1].islower() or re.match(r'to [a-z]+\b', m0, re.I): return True
    b = BASE.match(m0.lower())
    if b and b[1] in VERBS and not MODAL.match(m0[b.end():].lstrip()) and not re.match(r'\s*(?:of|by|to|for|and|or|shall|may|must)\b', m0[b.end():]): return True
    if re.match(r'[A-Z][a-z]+(?:ed|ing)\b(?! (?:shall|may|must|is|are)\b)', m0): return True
    return bool(REL.search(m0[:m.start()])) and not any(not REL.search(m0[:q.start()]) for q in MODAL.finditer(m0))


def all_words(n):
    """A subdivision with everything below it, as one line."""
    return clean(' '.join([n.text] + [f"({k.path.rsplit('/', 1)[-1]}) {all_words(k)}" for k in n.kids] + ([n.tail] if n.tail else [])))


def listed(n):
    """Do the parts of a list have to hold together, or is one enough?"""
    for k in n.kids[:-1][::-1][:1] + n.kids[:1]:
        m = re.search(r'[;,.]?\s*\b(and|or|and/or)\s*[.;,]?\s*$', k.text if not k.kids else (k.tail or k.kids[-1].text))
        if m: return 'or' if m[1] != 'and' else 'and'
    return None


BASE = re.compile(r"^(?:(?:not|also|either|to|knowingly|willfully|promptly|otherwise|immediately|annually|[a-z]+ly)\s+)*([a-z]+)\b", re.I)


def verbal(t):
    m = BASE.match(clean(t).lower()); return bool(m) and m[1] in VERBS


MEANS = re.compile(r'[”"][^“”"]{0,80}\b(?:means?|includes?)\b[^.;]{0,120}[:—–-]?\s*$', re.I)


def walk(n, ctx, out, depth=0):
    own = n.text.strip()
    if not n.kids:
        for s in sentences(own): out += rules_of(s, n.path, ctx)
        return
    ss = sentences(own); lead = ''
    if ss and (not re.search(r'[.;]["”’)]*$', ss[-1]) or re.search(r'(?:following|as follows)[^.;]{0,30}[.;]?$', ss[-1])): lead = ss.pop()
    if not lead and ss and all(fragment(k.text) for k in n.kids[:3]) and len(ss) == 1: lead = ss.pop()
    for s in ss: out += rules_of(s, n.path, ctx)
    kids = n.kids
    if lead and all(not k.text and k.kids for k in kids): lead = lead
    frag = [fragment(k.text) if k.text else True for k in kids]
    if lead and (sum(frag) >= max(1, len(kids) * .5) or MEANS.search(lead)): join(n, lead, kids, ctx, out)
    else:
        if lead: out += rules_of(lead, n.path, ctx)
        for k in kids: walk(k, ctx if len(kids) < 2 else dict(ctx), out, depth + 1)
    if n.tail:
        tail = n.tail
        if tail[:1].islower() or fragment(tail) and len(tail) < 300:  # “… is guilty of a misdemeanor” after a list of acts
            if lead and re.search(r'\b(?:who|that|which|if)\b[^.]{0,80}$', FOLLOW.sub('', lead)):
                w = 'any of these is so: ' if listed(n) != 'and' else ''
                parts = [cut(all_words(k), 200) for k in kids]
                rs = rules_of(re.sub(r'\s*\b(?:who|that|which|if|does|do|has|is)?\s*$', '', FOLLOW.sub('', lead)) + ' ' + tail, n.path, ctx, quote=tail)
                for r in rs: r['if'] = r.get('if', []) + ([parts] if w and len(parts) > 1 else parts)
                out += rs; return
        for s in sentences(tail): out += rules_of(s, n.path, ctx)


def join(n, lead, kids, ctx, out):
    """A lead-in and the parts of its list."""
    either = listed(n); bare = FOLLOW.sub('', lead).strip()
    said = re.search(r'the following', lead, re.I)
    one = re.search(r'\b(?:either|one|any one|at least one|one or more)\b(?: of)?(?: the following)?[^.]{0,20}$', lead, re.I)
    if one or re.search(r'\bany(?: of)? the following[^.]{0,30}$', lead, re.I): either = 'or'
    elif re.search(r'\b(?:all|each|both)(?: of)?(?: the following)?[^.]{0,20}$', lead, re.I): either = 'and'
    d = re.match(r'^\s*(?:as used|for (?:the )?purposes? of|when used|in this|the following (?:words|terms|definitions))', lead, re.I)
    if d and not re.search(r'[“"][^”"]+[”"]\s*(?:\w+ ){0,3}(?:means|includes)', lead):
        for k in kids: walk(k, ctx, out)
        return
    m0 = mask(bare); c = None
    for q in OPEN_COND.finditer(m0): c = q
    probe = rules_of(bare + ' it', n.path, dict(ctx))
    cond = None
    if c and c[1].lower() not in ('that', 'which') and MODAL.search(m0[:c.start()]) and len(c[2].split()) <= 25 and not re.search(r'\b(?:shall|may|must)\b', c[2]):
        cond = 'unless' if c[1].lower().startswith(('unless', 'except')) else 'if'
        main, stem = bare[:c.start()], clean(bare[c.end(1):])
        if c[1].lower() in ('who',): cond = None
    if cond is None and re.match(r'^\s*(?:if|when|whenever|where|unless)\b', bare, re.I) and not any(r for r in probe if r['kind'] in ('duty', 'permission', 'power', 'prohibition', 'right', 'penalty', 'exemption')):
        # “If any of the following occurs: … ” with the consequence after the list
        parts = [cut(all_words(k), 200) for k in kids]
        for s in sentences(n.tail) if n.tail else []:
            rs = rules_of(s, n.path, ctx)
            for r in rs: r.setdefault('unless' if bare.lower().startswith('unless') else 'if', []).extend([parts] if either == 'or' and len(parts) > 1 else parts)
            out += rs
        if n.tail and not out: pass
        n.tail = ''
        if any(k.kids for k in kids):
            for k in kids:
                if k.text and not fragment(k.text): walk(k, ctx, out)
        return
    if cond:
        parts = [cut(clean((stem + ' ' if stem and not re.match(r'(?:it is|there is|any|all|one|either|both)\b', stem, re.I) else '') + re.sub(r'[;,]?\s*\b(?:and|or|and/or)\s*$', '', all_words(k))), 230) for k in kids]
        for r in rules_of(main, n.path, ctx, quote=lead):
            r[cond] = r.get(cond, []) + ([parts] if (either == 'or') == (cond == 'if') and len(parts) > 1 else parts)
            out.append(r)
        return
    if not probe:  # a lead-in without a rule of its own: its parts speak for themselves
        for k in kids: walk(k, ctx, out)
        return
    joined = either == 'or' and all(r['kind'] in ('duty', 'penalty', 'definition') for r in probe) and one is not None or all(r['kind'] == 'definition' for r in probe) or all(r['kind'] == 'penalty' for r in probe)
    if joined or len(kids) == 1 and not verbal(kids[0].text):
        t = ('; or ' if either == 'or' else '; ').join(re.sub(r'[;,]?\s*\b(?:and|or|and/or)\s*$', '', clean(all_words(k))) for k in kids)
        out += rules_of(bare + ' ' + t, n.path, ctx, quote=lead); return
    for k in kids:
        t = k.text.strip()
        if k.text and not fragment(k.text): walk(k, ctx, out); continue
        body = re.sub(r'[;,.]?\s*\b(?:and|or|and/or)\s*$', '', clean(t))
        more = [y for y in sentences(t)[1:]] if re.search(r'\.\s+[A-Z]', t) else []
        if more: body = clean(sentences(t)[0])
        if k.kids and all(fragment(y.text) for y in k.kids):
            sub = Node(k.path, bare + ' ' + body); sub.kids, sub.tail = k.kids, k.tail
            if re.search(r'[:—–-]\s*$', t) or not t or True: join(sub, bare + ' ' + body, k.kids, dict(ctx), out)
        else:
            if not body: 
                for y in k.kids: walk(y, dict(ctx), out)
                continue
            rs = rules_of(bare + ' ' + body, k.path, dict(ctx), quote=t)
            out += rs
            for y in k.kids: walk(y, dict(ctx), out)
        for s in more: out += rules_of(s, k.path, ctx)


def read(text):
    """(subdivisions, rules) of the text of one section."""
    root = tree(text); subs, rules = [], []
    def go(n):
        for k in n.kids: subs.append(k.path); go(k)
    go(root); walk(root, {}, rules)
    seen, out = set(), []
    for r in rules:
        k = (r['at'], r['kind'], r['who'].lower(), r['what'].lower(), json.dumps(r.get('if')))
        if k not in seen: seen.add(k); out.append(r)
    return subs, out


if __name__ == '__main__':
    import sys
    subs, rs = read(sys.stdin.read()); print(subs)
    for r in rs: print(json.dumps(r, ensure_ascii=False))

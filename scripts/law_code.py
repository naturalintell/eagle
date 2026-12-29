"""Write one section of law as an Eagle program.

A section comes as rules: who must, may or must not do what, under which conditions, with which exceptions, by when. Each rule becomes one
legal element of the language. Conditions that hold a limit (“50 or more employees”, “after December 31, 2017”, “within 30 days of receipt”)
become comparisons of numbers and dates; every other condition becomes a question that is answered yes or no.
"""
import collections, datetime, re

SMALL = dict(zip('one two three four five six seven eight nine ten eleven twelve fifteen twenty thirty sixty ninety hundred'.split(), [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 20, 30, 60, 90, 100]))
MONTHS = 'january february march april may june july august september october november december'.split()
MON = '(' + '|'.join(MONTHS) + ')'
UNIT = r'(?:business|working|calendar|consecutive|school)?\s*(?:days?|weeks?|months?|years?|hours?|minutes?|percent)'
NUM = r'(\$\s?\d[\d,]*(?:\.\d\d?)?(?:\s(?:million|billion|thousand))?|\d[\d,]*(?:\s(?:million|billion|thousand))?(?:\s?%)?|' + '|'.join(w for w in SMALL if w not in ('one',)) + r')(?![\d.]*\d)'
NOT_LAW = re.compile(r"(§|\b(sections?|subsections?|paragraphs?|subparagraphs?|clauses?|title|chapter|part|subpart|subtitle|article|form|act|law|rule|schedule|class|category|type|level|grade|phase|item|appendix|table|figure|division|region|zone|u\.?s\.?c|c\.?f\.?r))\W*$", re.I)
AFTER_LAW = re.compile(r'^\W*(u\.?\s?s\.?\s?c|c\.?\s?f\.?\s?r|usc|cfr|of the following)', re.I)
BOUNDS = [  # a pattern with the number, and what it says about it
    (rf'\b(?:not more than|no more than|not to exceed|not exceeding|does not exceed|do not exceed|not exceed|not over|at most|up to|a maximum of|maximum of|maximum|max|no greater than|not greater than|less than or equal to)\s+{NUM}', '<='),
    (rf'(?:<=|≤)\s*{NUM}', '<='), (rf'(?:>=|≥)\s*{NUM}', '>='),
    (rf'\b(?:at least|not less than|no less than|not fewer than|no fewer than|a minimum of|minimum of|minimum|min|greater than or equal to)\s+{NUM}', '>='),
    (rf'\b(?:more than|greater than|in excess of|exceeds?|exceeding|exceeded|over|above)\s+{NUM}', '>'), (rf'>\s*{NUM}', '>'),
    (rf'\b(?:less than|fewer than|under|below|smaller than)\s+{NUM}', '<'), (rf'<\s*{NUM}', '<'),
    (rf'(?<![\w$]){NUM}(?P<u>\s{UNIT})?\s*(?:or more|or greater|or older|or over|and over|or longer|and older|or above|and above)\b', '>='), (rf'(?<![\w$]){NUM}\+', '>='),
    (rf'(?<![\w$]){NUM}(?P<u>\s{UNIT})?\s*(?:or less|or fewer|or younger|or under|and under|or shorter|or below)\b', '<='),
    (rf'\bwithin\s+(?:the\s+)?{NUM}(?=\s+{UNIT})', '<='),
]
BOUNDS = [(re.compile(p.replace(r'\b\$', r'\$'), re.I), o) for p, o in BOUNDS]
TYPES = [('days', r'^\s*(?:calendar |consecutive )?days?\b'), ('weeks', r'^\s*(?:calendar |consecutive )?weeks?\b'), ('months', r'^\s*(?:calendar |consecutive )?months?\b'),
         ('years', r'^\s*(?:calendar |consecutive )?years?\b'), ('hours', r'^\s*hours?\b'), ('minutes', r'^\s*minutes?\b'), ('percent', r'^\s*(?:%|percent\b)')]
TYPES = [(t, re.compile(p, re.I)) for t, p in TYPES]


def number(s):
    """The number that is written, whether it is money or a percentage."""
    t = s.lower().strip()
    if t in SMALL: return SMALL[t], None
    k = 1
    for w, m in (('million', 10 ** 6), ('billion', 10 ** 9), ('thousand', 1000)):
        if t.endswith(w): t, k = t[:-len(w)].strip(), m
    ty = 'money' if t[0] == '$' else 'percent' if t[-1] == '%' else None
    t = t.strip('$% ').replace(',', '').rstrip('.')
    if '.' in t:
        a, b = t.split('.')
        return (int(a or 0) * 100 + int((b + '0')[:2])) * k / 100, ty
    return int(t) * k, ty


def literal(ty, n):
    if ty == 'money': return '$' + (f'{int(n):,}' if n == int(n) else f'{n:,.2f}')
    if ty == 'count': return str(n)
    return f'{n} {ty if n != 1 or ty == "percent" else ty[:-1]}'


def limit(t):
    """“employer has 50 or more employees” is (employer has … employees, count, >=, 50); None if the words hold no single limit."""
    if len(re.findall(r'\d[\d,.]*', t)) > 1: return None
    for p, o in BOUNDS:
        m = p.search(t)
        if not m: continue
        before, after = t[:m.start()], t[m.end():]
        if NOT_LAW.search(before) or AFTER_LAW.search(after): return None
        try: n, ty = number(m.group(1))
        except ValueError: return None
        if ty is None:
            u = m.groupdict().get('u') or after
            for k, q in TYPES:
                h = q.search(u)
                if h:
                    ty = k
                    if u is after: after = after[h.end():]
                    break
        ty = ty or 'count'
        if n != int(n) and ty != 'money' or n > 10 ** 13: return None
        # “under 18”, “more than one”: a bare number needs a noun or an age beside it
        rest = (before + ' ' + after).strip(' ,;:-')
        if not re.search(r'[A-Za-z]{3}', rest): rest = ''
        if ty == 'count' and not rest: return None
        return re.sub(r'\s+', ' ', f'{before} … {after}').strip(' ,;'), ty, o, n
    return None


def a_day(t, end=False):
    """A day, a month or a year that is written; the last day of it if `end`."""
    t = t.lower().replace(',', ' ').strip()
    m = re.match(rf'{MON}\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\s+(\d{{4}})$', t)
    if m: y, mo, d = int(m[3]), MONTHS.index(m[1]) + 1, int(m[2])
    else:
        m = re.match(r'(\d{4})-(\d\d?)-(\d\d?)$', t)
        n = re.match(r'(\d\d?)/(\d\d?)/(\d{4})$', t)
        if m: y, mo, d = int(m[1]), int(m[2]), int(m[3])
        elif n: y, mo, d = int(n[3]), int(n[1]), int(n[2])
        else:
            m = re.match(rf'{MON}\s+(\d{{4}})$', t)
            if m:
                y, mo, d = int(m[2]), MONTHS.index(m[1]) + 1, 1
                if end: x = datetime.date(y + mo // 12, mo % 12 + 1, 1) - datetime.timedelta(1); d = x.day
            elif re.match(r'(1[89]|20)\d\d$', t): y, mo, d = (int(t), 12, 31) if end else (int(t), 1, 1)
            else: return None
    try: x = datetime.date(y, mo, d)
    except ValueError: return None
    return x.isoformat() if 1800 <= y <= 2150 else None


DAY = rf'({MON}\.?\s+\d{{1,2}}(?:st|nd|rd|th)?,?\s+\d{{4}}|\d{{4}}-\d\d?-\d\d?|\d\d?/\d\d?/\d{{4}}|{MON},?\s+\d{{4}}|(?:18|19|20)\d\d)'
# `end`: “after 2017” means after its last day, “before 2017” before its first
WHEN = [(rf'^(?:from |between )?{DAY} (?:to|through|until|and|-|–) {DAY}$', 'range'), (rf'^(?:on (?:or|and) after|on and after|from and after|from|since|beginning(?: on)?|starting(?: on)?|effective(?: on)?|commencing(?: on)?) {DAY}$', 'on_or_after'),
        (rf'^after {DAY}$', 'after'), (rf'^(?:before|prior to) {DAY}$', 'before'), (rf'^(?:by|on or before|no later than|not later than|until|through) {DAY}$', 'on_or_before'), (rf'^(?:in |during |on |for )?{DAY}$', 'in')]
WHEN = [(re.compile(p, re.I), o) for p, o in WHEN]
LATER = re.compile(rf'^(?:(on or after|on and after|beginning|effective|starting|after|by|before|within|not later than|no later than|until) )?(\d+) (days?|months?|years?) after {DAY}$', re.I)
OFTEN = re.compile(r'^(annually|monthly|quarterly|weekly|daily|biennially|semiannually|semi-annually|each|every|immediately|promptly|as soon as|at all times|once|periodically|continuously|forthwith|at least (once|annually|every)|any time|at any time|without delay|timely|concurrently)\b', re.I)


def days(t):
    """What a time says about a day: comparisons, each as (operator, day)."""
    t = re.sub(r'\s+', ' ', t.strip(' .,'))
    m = LATER.match(t)
    if m:
        d = a_day(m[4])
        if not d: return None
        n, x = int(m[2]), datetime.date.fromisoformat(d)
        if m[3].startswith('day'): x += datetime.timedelta(n)
        else:
            k = x.year * 12 + x.month - 1 + n * (12 if m[3].startswith('year') else 1)
            if k > 2150 * 12: return None
            x = datetime.date(k // 12, k % 12 + 1, min(x.day, (datetime.date(k // 12 + (k % 12 == 11), (k + 1) % 12 + 1, 1) - datetime.timedelta(1)).day))
        w = (m[1] or '').lower()
        return [('after' if w == 'after' else 'on_or_before' if w in ('by', 'before', 'within', 'not later than', 'no later than', 'until') else 'on_or_after', x.isoformat())]
    for p, o in WHEN:
        m = p.match(t)
        if not m: continue
        ds = [g for g in m.groups() if g and g.lower() not in MONTHS]
        if o == 'range':
            a, b = a_day(ds[0]), a_day(ds[1], True)
            return [('on_or_after', a), ('on_or_before', b)] if a and b and a <= b else None
        if o == 'in':
            a, b = a_day(ds[0]), a_day(ds[0], True)
            return [('on_or_after', a), ('on_or_before', b)] if a and b else None
        d = a_day(ds[0], o in ('after', 'on_or_before'))
        return [(o, d)] if d else None
    return None


SPECIAL = str.maketrans({'"': None, '“': None, '”': None, '[': None, ']': None, '(': '–', ')': None, '{': None, '}': None, '\\': None, '\t': ' ', '\n': ' ', '\u00a0': ' ', '\u2002': ' ', '\u2003': ' ', '\u2009': ' '})


# letters that look like others are written out, and what cannot be seen is left out: the language refuses both
GREEK = {}
for i, n in enumerate('alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho sigma sigma tau upsilon phi chi psi omega'.split()): GREEK[chr(0x3b1 + i)] = n; GREEK[chr(0x391 + i)] = n
UNSEEN = re.compile('[\x00-\x1f\u00ad\u0370-\u058f\u061c\u180e\u1f00-\u1fff\u200b-\u200f\u202a-\u202e\u2060-\u206f\ufeff\uff00-\uffef]')


COMPARED = {'<=': 'at most', '≤': 'at most', '>=': 'at least', '≥': 'at least', '<': 'less than', '>': 'more than', '!=': 'other than', '≠': 'other than', '~': 'about', '=': 'is', '±': 'plus or minus'}


def in_words(t):
    """“<= $5000 fine” as “at most $5000 fine”; places such as “<c/2” stay."""
    t = re.sub(r'\s*(<=|>=|!=|[<>≤≥≠~=±])\s*(?=[$\d.])', lambda m: ' ' + COMPARED[m[1]] + ' ', t)
    return re.sub(r'\s+', ' ', re.sub(r'(?<=\s)(<=|>=|!=|[<>≤≥≠~=±])(?=\s)', lambda m: COMPARED[m[1]], t)).strip()


def tidy(t):
    """The words of one field, without what belongs to another."""
    t = re.sub(r'(\s*\|)+\s*(q|refs|quote)\s*:.*$', '', t)
    t = re.sub(r'(\s*\|)+\s*(until|before|after|in|for|by|from|unless|when|if|with|upon|to|at|on|within|where|except|during)\s*:\s*', r' \2 ', t)
    return re.sub(r'(\s*\|)+\s*', ', ', re.sub(r'(\s*\|)+\s*$', '', t))


def plain(t):
    """Words that fit in a phrase of the language."""
    t = re.sub(r'(?<=[\w)])((?:\((?:[a-z]{1,4}|[A-Z]{1,4}|\d{1,3})\))+)', lambda m: '.' + '.'.join(re.findall(r'\w+', m[1])), t)  # 12(b)(1) is 12.b.1
    t = re.sub(r'(?<!\w)((?:\((?:[a-z]{1,4}|[A-Z]{1,4}|\d{1,3})\))+)', lambda m: '.'.join(re.findall(r'\w+', m[1])), t)
    t = re.sub(r'\s+', ' ', t.translate(SPECIAL)).strip(' ,.;:')
    return ''.join(GREEK.get(c, c) for c in t if c.isprintable() and not UNSEEN.match(c) or c in GREEK)


def the(w): return w if re.match(r'(the|a|an|any|each|every|no|all|this|that|these|those|such|one|whoever|anyone|nobody)\b', w, re.I) or w in ('Congress',) else 'the ' + w


KIND = {  # kind of rule: element of the language, start of its name, phrase, opposite
    'duty': ('duty', 'must', '{w} must {x}', None), 'prohibition': ('duty', 'ban', '{w} must not {x}', None),
    'permission': ('permission', 'may', '{w} may {x}', 'nothing here says that {w} may {x}'), 'power': ('power', 'power', '{w} has the power to {x}', '{w} does not have the power to {x}'),
    'right': ('right', 'right', '{w} has the right to {x}', '{w} does not have the right to {x}'), 'exemption': ('exemption', 'exempt', 'an exemption applies to {w}: {x}', 'no exemption applies to {w}: {x}'),
    'penalty': ('penalty', 'penalty', 'a penalty applies to {w}: {x}', 'no penalty applies to {w}: {x}'), 'effect': ('effect', 'effect', 'for {w} this follows: {x}', 'for {w} this does not follow: {x}'),
    'procedure': ('procedure', 'step', 'the procedure for {w} applies: {x}', 'the procedure for {w} does not apply: {x}'), 'definition': ('meaning', 'means', '{w0} {m}{x}', 'this meaning of {w0} does not apply: {x}'),
    'purpose': ('effect', 'purpose', 'the purpose stated for {w} is: {x}', None), 'establishment': ('effect', 'sets_up', 'this is established – {w0}: {x}', 'this is not established – {w0}: {x}'),
    'appropriation': ('effect', 'funds', 'this money is provided for {w}: {x}', 'this money is not provided for {w}: {x}'), 'other': ('effect', 'also', 'for {w} this also holds: {x}', 'for {w} this does not hold: {x}')}
SKIP = set('a an the of to in on for by with and or any all be is are as at from that which this such its their his her it not no if than other under within into upon who whom whose has have had may must shall will'.split())
INSIDE = re.compile(r'^(.{6,}?),? (only if|if|unless|except if|except when|except where|except that|except for|except as|except)\s+(.{3,})$', re.I)
NO_IF = re.compile(r'\b(determines?|determining|decides?|sees?|asks?|knows?|considers?|evaluates?|checks?|verify|verifies|as|even|assess(es)?|reviews?|indicates?|states?|specify|specifies|identify|identifies|describes?|notify|find|finds|show|shows|disclose|discloses)( whether)?$', re.I)
PART = re.compile(r'^(this |the |these |such )?((sub)?(section|paragraph|chapter|part|title|division|clause)s?|act|article|code|rule|regulation|law|it|this)\b(?! \w+ing)|.*\b(period|date|deadline|effective|time|duration|years?|months?|days?)$', re.I)
WHOLE = re.compile(r'\b(this|the) (section|chapter|subchapter|title|part|subpart|act|subtitle|article|code|rule|regulation)\b', re.I)
PLACE = re.compile(r'^[A-Za-z0-9.–-]{1,7}(/[A-Za-z0-9.–-]{1,7})*$')


def means(t): return '' if re.match(r'(means|includes?|excludes?|does not|do not|has the meaning|have the meaning|is|are|as defined)\b', t, re.I) else 'means '


def pin(at): return ''.join(f'({p})' for p in at.split('/')) if at else ''


def short(t, n=4):
    ws = [w for w in re.findall(r'[a-z0-9]+', t.lower().replace('’', '').replace("'", '')) if w not in SKIP]
    return '_'.join(ws[:n])[:44].strip('_') or 'it'


class Program:
    def __init__(self, ident, title, place, cite, url, num, meanings):
        self.head = (ident, title, place, cite, url); self.num = num; self.meanings = meanings
        self.facts, self.usual, self.strict, self.names, self.phrases = collections.OrderedDict(), [], set(), set(), set()

    def name(self, base):
        n, k = base, 2
        while n in self.names: n = f'{base}_{k}'; k += 1
        self.names.add(n); return n

    def phrase(self, p):
        """Phrases have to differ from each other."""
        p = in_words(p)[:300].rstrip(' ,.;:–')
        p = re.sub(r'^§\s*(?=\d)', 'section ', re.sub(r'^§§\s*(?=\d)', 'sections ', p)); p = re.sub(r'^§+\s*', 'the section ', p)  # a phrase that begins with § is a place in a source
        q, k = p, 2
        while q.lower() in self.phrases: q = f'{p} – {k}'; k += 1
        self.phrases.add(q.lower()); return q

    def fact(self, key, base, yes, ty, ask, no=None, usual=False):
        if key not in self.facts:
            y = self.phrase(yes); n = self.phrase(no) if no else None
            f = self.name(base); self.facts[key] = (f, y, n, ty, in_words(ask))
            if usual: self.usual.append((f, y, True))
        return self.facts[key][0]

    def act(self, e):
        w, x = the(e['who']), e['act']
        return self.fact(('a', x.lower(), e['who'].lower()), 'did_' + short(x), f'{w} does this: {x}', 'yes or no', f'Is this done by {w}: {x}?', f'{w} does not do this: {x}')

    def condition(self, t):
        """A condition in words, as a condition of the language."""
        t = plain(t)
        if not t: return None
        d = days(t)
        if d:
            f = self.fact('day', 'on_day', 'the day that this is about', 'date', 'Which day is this about: when did it happen, or when will it?')
            return ' and '.join(f'{f} {o} {x}' for o, x in d)
        l = limit(t)
        if l:
            r, ty, o, n = l
            what = {'money': 'the amount', 'count': 'the number', 'percent': 'the percentage'}.get(ty, 'the time')
            ask = {'money': 'How much is it', 'count': 'How many are there', 'percent': 'What percentage is it'}.get(ty, f'How many {ty} is it')
            q = r if r != '…' else 'the ' + ty + ' that count here'
            f = self.fact(('n', r.lower(), ty), ('days_' if ty == 'days' else 'n_') + short(r.replace('…', '')), f'{what} in this: {q}', ty, f'{ask}: {q}?')
            return f'{f} {o} {literal(ty, n)}'
        neg = re.match(r'^(?:not|no) (.+)', t, re.I) if t.lower().startswith('not ') else None
        if neg and len(neg[1]) > 3:
            u = neg[1]
            return 'not ' + self.fact(('c', u.lower()), 'if_' + short(u), f'this is so: {u}', 'yes or no', f'Is this so: {u}?', f'this is not so: {u}')
        return self.fact(('c', t.lower()), 'if_' + short(t), f'this is so: {t}', 'yes or no', f'Is this so: {t}?', f'this is not so: {t}')

    def role(self, w, usual=True):
        k = w.lower()
        m = self.meanings.get(k)
        said = f' {m[0]}: {w} {means(m[1])}{plain(m[1])}.' if m else ''
        f = self.fact(('w', k), 'about_' + short(w, 3), f'this concerns {the(w)}', 'yes or no', f'Does this concern {the(w)}?{said}', f'this does not concern {the(w)}', True)
        if not usual: self.strict.add(f)  # that somebody commits an offense is never taken for granted
        return f


def q(s):
    """In quotes; quotation marks inside are single ones."""
    s = re.sub(r'"([^"]*)"', r'‘\1’', s.replace('\\', ''))
    return '"' + s.replace('“', '‘').replace('”', '’').replace('"', '’') + '"'


WHOSE = {'right': 'held by', 'power': 'held by', 'permission': 'held by', 'exemption': 'held by', 'meaning': 'of'}

def write(rec, ident, title, place, cite, url, num, text='', meanings=None, file=''):
    """The program for a section. `rec['rules']` in the order of the text."""
    p = Program(ident, plain(title)[:200] or cite, place, cite, url, num, meanings or {})
    rules = rec.get('rules', [])
    flat = re.sub(r'\s+', ' ', text).translate(str.maketrans('“”‘’', '""\'\'')).lower() if text else ''
    seen, els = collections.Counter(), []
    for r in rules:
        el, base, yes, no = KIND.get(r['kind'], KIND['other'])
        w, x = plain(r['who']) or 'this', plain(r['what']) or 'what the provision says'
        # “no notice required if caused by natural disaster”: what follows the “if” is a condition and no part of the act
        only, but = [], []
        if r['kind'] not in ('definition', 'purpose'):
            m = INSIDE.match(x)
            if m and not (m[2].lower().endswith('if') and NO_IF.search(m[1])):
                x = m[1].rstrip(' ,;'); (only if m[2].lower() in ('if', 'only if') else but).append(m[3])
                said = [set(re.findall(r'\w+', plain(t).lower())) for t in r.get('if', []) + r.get('unless', []) if isinstance(t, str)]
                only, but = ([t for t in ts if not any(set(re.findall(r'\w+', t.lower())) <= s for s in said)] for ts in (only, but))
        r = dict(r, **{'if': r.get('if', []) + only, 'unless': r.get('unless', []) + but})
        amount = plain(r.get('amount', ''))
        if amount and not all(n in x.replace(',', '') for n in re.findall(r'\d+(?:\.\d+)?', amount.replace(',', '')) or [amount]): x += f' – {amount}'
        when = plain(r.get('when', ''))
        by = None  # a deadline, for something that has to be done
        if when and el == 'duty' and r['kind'] == 'duty':
            d, l = days(when), limit(when)
            if d and all(o in ('before', 'on_or_before') for o, _ in d): by = ('day', d, when)
            elif re.match(r'^(by|before|until|prior to|no later than|not later than|in advance|upon|at the time)\b', when, re.I) and not l: by = ('words', None, when)
            elif l and l[1] in ('days', 'weeks', 'months', 'years', 'hours', 'minutes') and re.match(r'^(within|not later than|no later than|not more than|by|at least|not less than|no less than|no more than)\b', when, re.I): by = ('span', l, when)
        if when and (by or OFTEN.match(when)): x += f' – {when}'
        n = p.name(f'{base}_{short(x)}')
        sc = plain(r.get('scope', ''))
        if r['kind'] == 'definition' and sc: x += f' – in {sc}'
        a = dict(w=the(w), w0=w, x=x, m=means(x))
        els.append(dict(r=r, el=el, name=n, at=r['at'], who=w, yes=p.phrase(yes.format(**a)), no=p.phrase(no.format(**a)) if no else None, when='' if by or OFTEN.match(when) else when, by=by, act=x, conds=[], over=[]))
    at = collections.defaultdict(list)
    for e in els: at[e['at']].append(e)
    done, order = set(), []
    # what an exception points to comes first in the file
    def ready(e, path=()):
        if e['name'] in done: return
        r = e['r']; me = rec['id']
        if r['kind'] not in ('purpose', 'definition') and not PART.match(e['who']): e['conds'].append(p.role(e['who'], r['kind'] != 'penalty'))
        for t in r.get('if', []):
            if isinstance(t, list):  # one of these is enough
                cs = list(dict.fromkeys(c for c in map(p.condition, t) if c))
                if cs: e['conds'].append(cs[0] if len(cs) == 1 else '(' + ' or '.join(f'({c})' if ' and ' in c else c for c in cs) + ')')
                continue
            if PLACE.match(t) and t in at and t != e['at']:
                xs = [o for o in at[t] if o['name'] not in path and o is not e and o['el'] != 'duty']
                for o in xs: ready(o, path + (e['name'],))
                if xs: e['conds'].append(xs[0]['name'] if len(xs) == 1 else '(' + ' or '.join(o['name'] for o in xs) + ')'); continue
            c = p.condition(f'what paragraph {pin(t)} describes is the case' if PLACE.match(t) and re.search(r'[/\d]', t) else t)
            if c: e['conds'].append(c)
        if e['when']:
            c = p.condition(e['when'])
            if c: e['conds'].append(c)
        for t in r.get('unless', []):
            if isinstance(t, list):  # all of these have to hold
                cs = list(dict.fromkeys(c for c in map(p.condition, t) if c))
                if cs: e['conds'].append('not (' + ' and '.join(cs) + ')' if len(cs) > 1 or ' ' in cs[0] else 'not ' + cs[0])
                continue
            if PLACE.match(t) and (t in at or '/' in t or len(t) < 3):
                xs = [o for o in at.get(t, []) if o['name'] not in path and o is not e and o['el'] != 'duty']
                for o in xs: ready(o, path + (e['name'],))
                if xs: e['conds'] += [f"not {o['name']}" for o in xs]; continue
                t = f'the exception in paragraph {pin(t)} applies'
            c = p.condition(t)
            if c: e['conds'].append(f'not ({c})' if ' ' in c else f'not {c}')
        if e['el'] == 'exemption' and len(e['conds']) < 2:  # nobody is exempt by default
            e['conds'].append(p.fact(('x', e['name']), 'if_' + short(e['act']), f"this case falls under the exemption: {e['act']}", 'yes or no', f"Does this case fall under the exemption: {e['act']}?", f"this case does not fall under the exemption: {e['act']}"))
            p.usual.append((e['conds'][-1], f"no exemption: {e['act']}", False))
        if e['el'] == 'duty':
            for o in els:  # an exemption from the whole section, or from this part of it
                if o['el'] != 'exemption' or o is e or o['name'] in path: continue
                to = [x.partition('#')[2] for x in o['r'].get('refs', []) if x.partition('#')[0] == me]
                words = o['r'].get('quote', '') + ' ' + o['r']['what']
                if any(t == '' or e['at'] == t or e['at'].startswith(t + '/') for t in to) or WHOLE.search(words):
                    ready(o, path + (e['name'],))
                    if o['name'] in done: e['over'].append(o)
        done.add(e['name']); order.append(e)
    for e in els: ready(e)
    out = []
    pins = collections.Counter()
    def where(e):
        s = num + pin(e['at']); pins[s] += 1
        return f'§{s}' + (f'({pins[s]})' if pins[s] > 1 else '')
    def words(r):
        t = r.get('quote', '')
        return q(t) if t and re.sub(r'\s+', ' ', t).translate(str.maketrans('“”‘’', '""\'\'')).lower() in flat else '""'
    for e in order:
        r = e['r']
        head = f"{e['el']} {e['name']} {q(e['yes'])}" + (f" or {q(e['no'])}" if e['no'] else '')
        lines = []
        if e['el'] == 'duty':
            lines.append(head + '.')
            did = p.act(e)
            act = did
            if e['by'] and e['by'][0] == 'day':
                f = p.fact(('d', e['name']), 'date_' + short(e['act']), f"the day on which this is done: {e['act']}", 'date', f"On what day is this done: {e['act']}?")
                act = f'{did} and ' + ' and '.join(f'{f} {o} {d}' for o, d in e['by'][1])
            elif e['by'] and e['by'][0] == 'span':
                _, ty, o, n = e['by'][1]
                f = p.fact(('s', e['name']), f'{ty}_' + short(e['act']), f"the {ty} taken for this: {e['act']}", ty, f"How many {ty} does it take, counted as the provision says: {e['by'][2]}?")
                act = f'{did} and {f} {o} {literal(ty, n)}'
            lines.append(f"  must {'not ' if r['kind'] == 'prohibition' else ''}be done: {act}.")
        else:
            lines.append(head + f" {WHOSE.get(e['el'], 'for')} {q(e['who'])}.")
            if e['el'] in ('permission', 'power') and r['kind'] in ('permission', 'power'):
                lines.append(f"  may be done: {p.act(e)}.")
        first = where(e)
        lines.append(f'  {first} of text {words(r)}')
        cs = list(dict.fromkeys(e['conds']))
        lines.append('    yes ' + ('if ' + ' and '.join(cs) if cs else 'always') + '.')
        for o in e['over']:
            lines += [f'  {where(o)} of text {words(o["r"])}', f'    despite {first}:', f"    no if {o['name']}."]
        if cs: lines.append('  otherwise no.')
        out.append('\n'.join(lines))
    i, title, place, cite, url = p.head
    top = [f'law {i} {q(title)} of {q(place)}.', f'source text {q(cite)} url {q(url)} file {q(file)}.']
    facts = [f"fact {f} {q(y)}" + (f' or {q(n)}' if n else '') + f' : {ty}, ask {q(ask)}.' for f, y, n, ty, ask in p.facts.values()]
    usual = [f"usually {q(y)}: {'' if yes else 'not '}{f}." for f, y, yes in p.usual if f not in p.strict]
    return '\n'.join(top + [''] + facts + usual + [''] + ['\n\n'.join(out)]) + '\n'

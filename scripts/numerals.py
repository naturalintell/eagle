"""Numbers that a law writes out in words where it names another provision: “section fourteen hundred forty-six of title twenty-eight” is section 1446 of title 28.
New York, Massachusetts and West Virginia write most of their references this way."""
import re

ONES = {w: i + 1 for i, w in enumerate('one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen'.split())}
TENS = {w: 10 * i + 20 for i, w in enumerate('twenty thirty forty fifty sixty seventy eighty ninety'.split())}
SMALL = rf"(?:(?:{'|'.join(TENS)})(?:[- ](?:{'|'.join(list(ONES)[:9])}))?|{'|'.join(sorted(ONES, key=len, reverse=True))})(?![a-z])"
BIG = r'(?![- ](?:hundred|thousand)\b)'
WORDS = (rf"(?:(?:{SMALL}[- ]thousand|one[- ]thousand)(?:,? (?:and )?{SMALL}[- ]hundred)?(?:,?(?: and)?[- ]{SMALL}{BIG})?|{SMALL}[- ]hundred(?:(?: and)?[- ]{SMALL}{BIG})?|{SMALL}{BIG})")
# what stands behind the number: “two hundred two-a”, in Massachusetts “twenty-five B”
SUFFIX = r'(?:-(?:[a-z]{1,2}|[A-Z]{1,2})(?![A-Za-z])(?:-\d+(?!\d))?|(?-i: [A-Z]{1,4}(?= (?:to|of|and|or|inclusive|in|shall|for|by|through|is|are|if|on|with|under|as|may|hereof|above)\b| ?[,.;:()]|$)))?'
PINS = r'(?:\s?\(\w{1,4}\))*'
ITEM = rf'{WORDS}{SUFFIX}{PINS}'
END = r"(?= ?[,.;:()]| (?!or (?:more|less|fewer|greater)|of (?:whom|which|them|its|the members|such members))(?:of|and|or|to|through|inclusive|in|shall|is|are|hereof|above|if|for|as|may|were|was|which|that|with|by|on|under|the|this|such|relating|pertaining|except|when|where|has|have|had|does|do|not|but)\b|$)"
JOIN = r'(?:\s*,\s*(?:(?:and|or|to|through) )?|(?:,? inclusive,?)? (?:and|or|and/or|to|through) )'
PHRASE = re.compile(rf'(?i)\b(?:(?:sub)?(?:sections?|chapters?|articles?|titles?|parts?)) {ITEM}(?:{JOIN}{ITEM}{END})*')
ONE = re.compile(rf'(?i)(?<![A-Za-z-])({WORDS})({SUFFIX})')
ANY = re.compile(rf'(?i)\b(?:section|chapter|article|title|part)s? (?:{"|".join([*ONES, *TENS])})\b')
VIRGINIA = re.compile(r'\b[Ss]ections? (?P<l>\d+[a-z]{0,2}(?:(?:\s*,\s*(?:(?:and|or|to|through) )?| (?:and|or|to|through) )\d+[a-z]{0,2})*)(?:,? inclusive)?,?(?: of)? (?:(?:said )?article (?P<a>\d+[a-zA-Z]{0,2})|(?P<own>this article))(?:,?(?: of)? (?:(?:said )?chapter (?P<c>\d+[a-zA-Z]{0,2})))?')


def value(words):
    n = part = 0
    for w in re.split(r'[- ,]+', words.lower()):
        if w == 'thousand': n += part * 1000; part = 0
        elif w == 'hundred': n += part * 100; part = 0
        else: part += ONES.get(w) or TENS.get(w) or 0
    return n + part


def figures(t, xx='', me=''):
    """The text with the numbers of provisions in figures, as the citations of that State have them. Everything else stays."""
    if not ANY.search(t): return t
    def one(m):
        s = m[2]
        if xx in ('ma', 'wv'): s = s.lstrip(' -')
        return f"{value(m[1])}{s.replace(' ', '-')}"
    t = PHRASE.sub(lambda m: (lambda i: m[0][:i] + ONE.sub(one, m[0][i:]))(m[0].index(' ') + 1), t)
    if xx != 'wv': return t
    here = me.rsplit('/', 1)[-1].split('-') if me else []  # “section three, article ten, chapter three of this code” is section 3-10-3
    def full(m):
        c = m['c'] or (here[0] if len(here) > 2 else ''); a = m['a'] or (here[1] if len(here) > 2 else '')
        return 'sections ' + re.sub(r'\d+[a-z]{0,2}', lambda n: f'{c}-{a}'.upper() + '-' + n[0], m['l']) if c and a else m[0]
    return VIRGINIA.sub(full, t)

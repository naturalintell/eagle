"""A second meaning for Eagle laws, written from docs/LANGUAGE.md and not from the Lean code.

A law here is a Python object that can be written out as Eagle code (`Law.code`) and worked out for one full set of facts
(`Law.outcomes`), by trying every way in which an undecided value could turn out. Amounts are exact fractions of the smallest
unit (cent, day, month, minute, hundredth of a percent).
"""

import calendar, datetime, itertools
from fractions import Fraction as Fr
from math import floor, ceil

EPOCH = datetime.date(1970, 1, 1)
num = lambda d: (d - EPOCH).days
WORD = {"count": "count", "money": "money", "days": "days", "months": "months", "date": "date", "percent": "percent", "yesno": "yes or no"}


class Skip(Exception):
    """The case leaves the calendar that Python has, or has too many outcomes."""


def day(n):
    try:
        return EPOCH + datetime.timedelta(days=int(n))
    except OverflowError:
        raise Skip from None


def plus_months(n, m):
    d = day(n)
    y, m0 = divmod(d.year * 12 + d.month - 1 + int(m), 12)
    if not 1 <= y <= 9998:
        raise Skip
    return num(datetime.date(y, m0 + 1, min(d.day, calendar.monthrange(y, m0 + 1)[1])))


def months_between(a, b):
    """The most months that fit: after `m` months from `a`, `b` has not passed."""
    x, y = day(a), day(b)
    m = (y.year - x.year) * 12 + y.month - x.month + 2
    while plus_months(a, m) > b:
        m -= 1
    return m


def rounding(how, x):
    return {"down": floor(x), "up": ceil(x), "nearest": floor(x + Fr(1, 2))}[how]


def lit(unit, v):
    v = int(v)
    if unit == "money":
        return f"${v // 100:,}" + (f".{v % 100:02d}" if v % 100 else "")
    if unit == "date":
        return day(v).isoformat()
    if unit == "percent":
        assert v % 100 == 0
        return f"{v // 100} percent"
    return str(v) if unit == "count" else f"{v} {unit[:-1] if v == 1 else unit}"


# ---------------------------------------------------------------- amounts and conditions, as tuples


def show(e):
    k = e[0]
    if k == "lit":
        return lit(e[1], e[2])
    if k == "name":
        return e[1]
    if k in "+-*":
        return f"[{show(e[1])} {k} {show(e[2])}]"
    if k == "frac":
        return f"{e[1]}/{e[2]} of {show(e[3])}"
    if k == "pct":
        return f"{e[1]} percent of {show(e[2])}"
    if k in ("lesser", "greater"):
        return f"{k} of {show(e[1])} and {show(e[2])}"
    if k == "round":
        return f"rounded {e[1]} {show(e[2])}"
    if k == "months":
        return f"months from {show(e[1])} to {show(e[2])}"
    if k == "number":
        return f"number of {e[1]} in {show(e[2])}"
    raise ValueError(k)


def value(e, env):
    k = e[0]
    if k == "lit":
        return Fr(e[2])
    if k == "name":
        return Fr(env[e[1]])
    if k == "+months":  # a date moved by months
        return Fr(plus_months(value(e[1], env), value(e[2], env)))
    if k == "frac":
        return Fr(e[1], e[2]) * value(e[3], env)
    if k == "pct":
        return Fr(e[1], 100) * value(e[2], env)
    if k == "round":
        return Fr(rounding(e[1], value(e[2], env)))
    if k == "number":
        return value(e[2], env) / {"weeks": 7, "days": 1, "months": 1, "years": 12, "percent": 100}[e[1]]
    a, b = value(e[1], env), value(e[2], env)
    if k == "+":
        if e[3] == "date" and e[4] == "months":
            return Fr(plus_months(a, b))
        return a + b
    if k == "-":
        if e[3] == "date" and e[4] == "months":
            return Fr(plus_months(a, -b))
        return a - b
    if k == "*":  # a percentage is held in hundredths of a percent; a percentage times a count is a percentage
        return a * b / (10000 if "percent" in (e[3], e[4]) and "count" not in (e[3], e[4]) else 1)
    if k == "lesser":
        return min(a, b)
    if k == "greater":
        return max(a, b)
    if k == "months":
        return Fr(months_between(a, b))
    raise ValueError(k)


def showc(c):
    k = c[0]
    if k == "is":
        return c[1]
    if k == "cmp":
        return f"{show(c[2])} {c[1]} {show(c[3])}"
    if k == "opt":
        return f'{c[1]} is {"" if c[3] else "not "}"{c[2]}"'
    if k == "breach":
        return f"breach of {c[1]}"
    if k == "not":
        return f"not ({showc(c[1])})" if c[1][0] in ("and", "or") else f"not {showc(c[1])}"
    return f" {k} ".join(f"({showc(x)})" if x[0] in ("and", "or") else showc(x) for x in c[1:])


def holds(c, env):
    k = c[0]
    if k == "is":
        return env[c[1]] == 1
    if k == "cmp":
        a, b = value(c[2], env), value(c[3], env)
        return {"<": a < b, "<=": a <= b, "=": a == b, "!=": a != b, ">=": a >= b, ">": a > b, "before": a < b, "on_or_before": a <= b, "on_or_after": a >= b, "after": a > b}[c[1]]
    if k == "opt":
        return (env[c[1]] == c[2]) == c[3]
    if k == "breach":
        return env["breach of " + c[1]] == 1
    if k == "not":
        return not holds(c[1], env)
    return (all if k == "and" else any)(holds(x, env) for x in c[1:])


# ---------------------------------------------------------------- laws


class Clause:
    """val: 1, 0, an amount, or None for `nothing`. cond None: always. over: numbers of the clauses above that it overrides."""

    def __init__(self, val, cond, over=(), since=None, before=None):
        self.val, self.cond, self.over, self.since, self.before = val, cond, list(over), since, before
        self.bare = False  # named without the official words

    def applies(self, env, dated):
        """In force on the day that decides, from its first day and before its last, and its condition holds."""
        if self.since is not None and env[dated] < self.since or self.before is not None and env[dated] >= self.before:
            return False
        return self.cond is None or holds(self.cond, env)

    def span(self):
        return (f", from {day(self.since)}" if self.since is not None else "") + (f", before {day(self.before)}" if self.before is not None else "")


class Rule:
    def __init__(self, name, ty, clauses, default="silent", duty=None, dated=None, table=False, elem=None):
        # duty: (True for must be done, condition); dated: the date that decides which version is in force
        # elem: (kind, other side or None, what may be done or None); a right with a duty says what must be done
        self.elem = elem
        self.dated, self.table = dated, table
        self.name, self.ty, self.clauses, self.default, self.duty = name, ty, clauses, default, duty

    def values(self, env):
        """Every value that the rule allows, or None for any value at all."""
        live = [False] * len(self.clauses)
        for i in reversed(range(len(self.clauses))):
            c = self.clauses[i]
            live[i] = c.applies(env, self.dated) and not any(live[j] and i in self.clauses[j].over for j in range(i + 1, len(self.clauses)))
        give = lambda v: Fr(v) if v in (0, 1) and not isinstance(v, tuple) else value(v, env)
        out = {give(c.val) for i, c in enumerate(self.clauses) if live[i] and c.val is not None}
        if out:
            return out
        return None if self.default == "silent" else {give(self.default)}

    def head(self, both):
        return [f"duty {self.name} {both}\n  must{'' if self.duty[0] else ' not'} be done: {showc(self.duty[1])}." if self.duty else f"define {self.name} {both} : {WORD[self.ty]}."]

    def code(self, phrase):
        both = f'"{phrase}" or "it is false that {phrase}"' if self.ty == "yesno" else f'"{phrase}"'
        if self.elem:
            kind, other, act = self.elem
            acts = kind in ("right", "power", "permission", "exemption")
            whose = {True: "held by", False: "of" if kind == "meaning" else "for"}[acts]
            line = f"\n  must be done: {showc(self.duty[1])}." if self.duty else f"\n  may be done: {showc(act)}." if act else ""
            side = f' {"against" if acts else "toward"} "{other}"' if other else ""
            out = [f'{kind} {self.name} {both} {whose} "the holder"{side}.{line}']
        else:
            out = self.head(both)
        if self.table:
            lines = [f'  from {day(c.since)}{f", before {day(c.before)}" if c.last else ""}: {show(c.val) if isinstance(c.val, tuple) else ("no", "yes")[c.val]}, §{i + 1} of act "words".' for i, c in enumerate(self.clauses)]
            return "\n".join([f"table {self.name} {both} : {WORD[self.ty]}."] + lines)
        gives = lambda v: "nothing" if v is None else ("yes" if v == 1 else "no") if self.ty == "yesno" else "is " + show(v)
        for i, c in enumerate(self.clauses):
            over = "despite " + ", ".join(f"§{j + 1}" for j in c.over) + ": " if c.over else ""
            out.append(f'  §{i + 1} of act "{"" if c.bare else "words"}"{c.span()}{":" if c.span() else ""}\n    {over}{gives(c.val)} {"always" if c.cond is None else "if " + showc(c.cond)}.')
        if self.default != "silent" or not any(c.cond is None and c.val is not None for c in self.clauses):
            out.append(f"  otherwise {'silent' if self.default == 'silent' else gives(self.default)}.")
        return "\n".join(out)


class Judge:
    """A court decides. cases: (values of the factors, outcome, "both" | "floor" | "ceiling")."""

    def __init__(self, name, ty, weighs, cases):
        self.name, self.ty, self.weighs, self.cases = name, ty, weighs, cases

    def le(self, a, b):
        return all((x <= y) if up else (y <= x) for (_, _, up), x, y in zip(self.weighs, a, b))

    def bounds(self, env):
        """The guide: a case no stronger sets a floor, one no weaker a ceiling; where two contradict each other, neither binds."""
        here = [env[n] for n, _, _ in self.weighs]
        fl = [c for c in self.cases if c[2] != "ceiling" and self.le(c[0], here)]
        ce = [c for c in self.cases if c[2] != "floor" and self.le(here, c[0])]
        lo = [f[1] for f in fl if not any(c[1] < f[1] for c in ce)]
        hi = [c[1] for c in ce if not any(c[1] < f[1] for f in fl)]
        return max([0] + lo), min([1] * (self.ty == "yesno") + hi, default=None)

    def code(self, phrase):
        both = f'"{phrase}" or "it is false that {phrase}"' if self.ty == "yesno" else f'"{phrase}"'
        say = lambda ty, v: ("yes" if v else "no") if ty == "yesno" else lit(ty, v)
        out = [f"judge {self.name} {both} : {WORD[self.ty]}.", '  §test of act "words".', "  weighs " + ", ".join(f"{n} {'up' if up else 'down'}" for n, _, up in self.weighs) + "."]
        for i, (at, o, force) in enumerate(self.cases):
            out.append(f"  past k{i}: " + ", ".join(say(ty, v) for (_, ty, _), v in zip(self.weighs, at)) + f"; gives {'' if force == 'both' else force + ' '}{say(self.ty, o)}.")
        return "\n".join(out)


class Law:
    def __init__(self, facts, rules, givens=(), claims=()):
        # facts: (name, type, window or None); type may be ("choice", options)
        self.facts, self.rules, self.givens, self.claims = facts, rules, list(givens), list(claims)

    def code(self, id="t"):
        out = [f'law {id} "Test" of "Nowhere".', 'source act "Act" url "https://example.org" file "none".']
        n = max([len(r.cases) for r in self.rules if isinstance(r, Judge)], default=0)
        out += [f'case k{i} "Case {i}" cited "{i}" court "Court" decided 2001-01-01 url "https://example.org" file "none".' for i in range(n)]
        for name, ty, window in self.facts:
            kind = "one of " + " or ".join(f'"{o}"' for o in ty[1]) if isinstance(ty, tuple) else WORD[ty]
            neg = f' or "{name} is false"' if ty == "yesno" else ""
            pos = f"{name} is true" if ty == "yesno" else f"the size of {name}"
            out.append(f'fact {name} "{pos}"{neg} : {kind}{f" within any {window} days" if window else ""}, ask "What is {name}?".')
        out += [f'given "assumption {i}": {showc(g)}.' for i, g in enumerate(self.givens)]
        out += [f"dated by {x}." for x in sorted({r.dated for r in self.rules if isinstance(r, Rule) and r.dated})]
        out += [r.code(f"{r.name} is so" if r.ty == "yesno" else f"the amount of {r.name}") for r in self.rules]
        out += [f'claim c{i} "claim {i}" : ' + (f"when {showc(h)}, " if h else "") + f"then {showc(c)}." for i, (h, c) in enumerate(self.claims)]
        return "\n".join(out) + "\n"

    def possible(self, facts):
        return all(holds(g, facts) for g in self.givens)

    def outcomes(self, facts, limit=400):
        """Every situation with these facts. Where any value is possible, a few are tried, and `wild` says so."""
        envs, wild = [dict(facts)], set()
        for r in self.rules:
            new = []
            for env in envs:
                if isinstance(r, Judge):
                    lo, hi = r.bounds(env)
                    vs = {lo, lo + 1, lo + 7} if hi is None else set(range(int(lo), int(hi) + 1)) if hi - lo < 20 else {lo, hi, (lo + hi) // 2}
                    if hi is None:
                        wild.add(r.name)
                else:
                    vs = r.values(env)
                    if vs is None:
                        wild.add(r.name)
                        vs = {Fr(x) for x in ((0, 1) if r.ty == "yesno" else (-5, 0, 3, 50))}
                for v in vs:
                    e = dict(env)
                    e[r.name] = v
                    if not isinstance(r, Judge) and r.duty:
                        e["breach of " + r.name] = int(v == 1 and holds(r.duty[1], e) != r.duty[0])
                    new.append(e)
            envs = new
            if len(envs) > limit:
                raise Skip
        # what rests on a value that could be anything is not enumerated in full
        return envs, wild


def names_in(x):
    """Names of values that an amount, a condition or a rule speaks of."""
    if isinstance(x, tuple) and x:
        if x[0] in ("name", "is", "opt", "breach"):
            return {x[1]}
        return set().union(*[names_in(y) for y in x[1:]])
    if isinstance(x, Rule):
        s = set().union(*[names_in(c.val) | names_in(c.cond) for c in x.clauses]) | names_in(x.default)
        return s | (names_in(x.duty[1]) if x.duty else set()) | (names_in(x.elem[2]) if x.elem else set()) | ({x.dated} if x.dated else set())
    if isinstance(x, Judge):
        return {n for n, _, _ in x.weighs}
    return set()


def rests_on(law, name):
    by = {r.name: r for r in law.rules}
    seen, todo = set(), [name]
    while todo:
        n = todo.pop()
        if n not in seen:
            seen.add(n)
            todo += names_in(by[n]) if n in by else ()
    return seen


def product(domains):
    names = list(domains)
    for xs in itertools.product(*domains.values()):
        yield dict(zip(names, xs))

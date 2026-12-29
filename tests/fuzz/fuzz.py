#!/usr/bin/env python3
"""Random laws and random facts: Eagle's answers against the evaluator in oracle.py.

    python3 tests/fuzz/fuzz.py [ask|check|path|compare|prose|all] [laws] [seed]

Each campaign prints what it compared and every disagreement, with a law that shows it. Exit code 1 if there is one.
"""

import json, os, random, re, subprocess, sys, datetime
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from oracle import *
import oracle

HOME = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BIN = os.environ.get("EAGLE_BIN", os.path.join(HOME, ".lake/build/bin/eagle"))
PROCS = int(os.environ.get("EAGLE_PROCS", "3"))
START = num(datetime.date(2023, 12, 28))


def eagle(reqs, procs=PROCS):
    """The replies to (tool, args) requests, spread over a few programs."""
    if not reqs:
        return []
    size = -(-len(reqs) // procs)
    chunks = [reqs[i : i + size] for i in range(0, len(reqs), size)]

    def one(chunk):
        r = subprocess.run([BIN, "lines"], cwd=HOME, input="".join(json.dumps({"tool": t, "args": a}) + "\n" for t, a in chunk), capture_output=True, text=True)
        out = [json.loads(l) for l in r.stdout.split("\n") if l.strip()]
        assert len(out) == len(chunk), f"{len(chunk)} requests, {len(out)} replies, exit code {r.returncode}; {r.stderr[:500]}"
        return out

    with ThreadPoolExecutor(procs) as pool:
        return [x for xs in pool.map(one, chunks) for x in xs]


class Findings:
    def __init__(self, name):
        self.name, self.bad, self.n = name, defaultdict(list), Counter()

    def add(self, kind, **what):
        self.bad[kind].append(what)

    def report(self, show=1):
        print(f"{self.name}: " + ", ".join(f"{v} {k}" for k, v in self.n.items()))
        for k, xs in self.bad.items():
            print(f"  {len(xs)} × {k}")
            for x in sorted(xs, key=lambda x: len(x.get("law", "")))[:show]:
                for a, b in x.items():
                    print(f"      {a}: " + str(b).replace("\n", "\n        "))
        return not self.bad


# ---------------------------------------------------------------- random laws


_time = []


def knows_time():
    """Does this Eagle know provisions that are in force from a day on? (`dated by`, `from`, `before`, `table`)"""
    if not _time:
        text = 'law t "T" of "N".\nsource act "A" url "https://example.org" file "none".\nfact d "the day" : date, ask "?".\ndated by d.\ntable a "the amount" : money.\n  from 2024-01-01: $5, §1 of act "w".\n'
        _time.append("error" not in eagle([("compile", {"text": text})], 1)[0])
    return _time[0]


class Gen:
    def __init__(self, r, window=False, acts=False):
        self.r, self.window, self.acts = r, window, acts  # acts: many duties, rights and permissions about the same acts
        self.time = knows_time()

    def literal(self, ty):
        r = self.r
        if ty == "money":
            return ("lit", ty, r.choice([r.randrange(12), 100 * r.randrange(6)]))
        if ty == "date":
            return ("lit", ty, START + r.randrange(70))
        if ty == "percent":
            return ("lit", ty, 100 * r.randrange(5))
        return ("lit", ty, r.randrange(8))

    def amount(self, ty, scope, depth):
        r = self.r
        have = [n for n, t in scope if t == ty]
        if depth == 0 or r.random() < 0.3:
            return ("name", r.choice(have)) if have and r.random() < 0.8 else self.literal(ty)
        sub = lambda t: self.amount(t, scope, depth - 1)
        if ty == "date":
            k = r.randrange(4)
            if k < 3:
                t = "months" if k else "days"
                b = sub(t)
                return ("+" if r.random() < 0.7 else "-", sub(ty), ("round", "down", b) if t == "months" else ("round", r.choice(["down", "up"]), b), ty, t)
            return (r.choice(["lesser", "greater"]), sub(ty), sub(ty))
        k = r.randrange(11 if ty == "count" else 9)
        if k < 3:
            return (r.choice("+-"), sub(ty), sub(ty), ty, ty)
        if k == 3:
            a, b = (ty, "count" if ty == "count" else r.choice(["count", "percent"]))
            if r.random() < 0.5:
                a, b = b, a
            return ("*", sub(a), sub(b), a, b)
        if k == 4:
            return ("frac", r.randrange(4), r.randrange(1, 5), sub(ty))
        if k == 5:
            return ("pct", r.randrange(1, 130), sub(ty))
        if k == 6:
            return (r.choice(["lesser", "greater"]), sub(ty), sub(ty))
        if k == 7:
            return ("round", r.choice(["down", "up", "nearest"]), sub(ty))
        if k == 8:
            if ty == "months":
                return ("months", sub("date"), sub("date"))
            if ty == "days":
                return ("-", sub("date"), sub("date"), "date", "date")
            return self.amount(ty, scope, depth - 1)
        u, t = r.choice([("weeks", "days"), ("days", "days"), ("months", "months"), ("years", "months")])
        return ("number", u, sub(t))

    def cond(self, scope, depth, duties=()):
        r = self.r
        if depth and r.random() < 0.5:
            k = r.choice(["and", "or", "not", "and", "or"])
            return ("not", self.cond(scope, depth - 1, duties)) if k == "not" else (k,) + tuple(self.cond(scope, depth - 1, duties) for _ in range(r.randrange(2, 4)))
        flat = [(n, t) for n, t in scope if t == "yesno" or isinstance(t, tuple)]
        if duties and r.random() < 0.15:
            return ("breach", r.choice(duties))
        if flat and r.random() < 0.5:
            n, t = r.choice(flat)
            return ("is", n) if t == "yesno" else ("opt", n, r.choice(t[1]), r.random() < 0.7)
        ty = r.choice([t for _, t in scope if t != "yesno" and not isinstance(t, tuple)] or ["count"])
        op = r.choice(["before", "on_or_before", "on_or_after", "after", "=", "!="] if ty == "date" else ["<", "<=", "=", "!=", ">=", ">"])
        return ("cmp", op, self.amount(ty, scope, r.randrange(2)), self.amount(ty, scope, r.randrange(2)))

    def clauses(self, ty, scope, duties):
        r = self.r
        out = []
        for i in range(r.randrange(1, 5)):
            over = [j for j in range(i) if r.random() < 0.45]
            give = lambda: r.randrange(2) if ty == "yesno" else ("round", r.choice(["down", "up", "nearest"]), self.amount(ty, scope, r.randrange(3)))
            val = None if over and r.random() < 0.15 else give()
            out.append(Clause(val, None if r.random() < 0.05 else self.cond(scope, 2, duties), over))
        return out, ("silent" if r.random() < 0.1 else give())

    def elem(self, ty, must, act):
        """A yes-or-no rule may be a right, a power, …; a duty to do something may be a right to it."""
        r = self.r
        if ty != "yesno" or must and not must[0] or r.random() < (0.1 if self.acts and not must else 0.5):
            return None
        kind = "right" if must else r.choice(["right", "power", "permission", "exemption", "penalty", "effect", "procedure", "meaning"])
        may = kind in ("power", "permission", "exemption") and r.random() < 0.7
        return kind, "the other side" if kind != "meaning" and r.random() < 0.5 else None, act if may else None

    def law(self, nfacts=None, givens=True, claims=0):
        r = self.r
        types = ["yesno", "yesno", "count", "count", "money", "days", "months", "date", "date", "percent", ("choice", ["red", "green", "blue"])]
        facts = [(f"f{i}", r.choice(types), None) for i in range(nfacts or r.randrange(2, 6))]
        if self.window:
            facts = [(f"w{i}", "count", r.choice([5, 10, 30])) for i in range(r.randrange(1, 3))] + facts
        scope, rules, duties, acts = [(n, t) for n, t, _ in facts], [], [], []
        dates = [n for n, t, _ in facts if t == "date"]
        dated = r.choice(dates) if self.time and dates and r.random() < 0.5 else None
        for i in range(r.randrange(1, 5)):
            name = f"r{i}"
            weigh = [(n, t) for n, t in scope if t != "date" and not isinstance(t, tuple)]
            if weigh and r.random() < 0.12:
                ws = [(n, t, r.random() < 0.7) for n, t in r.sample(weigh, min(len(weigh), r.randrange(1, 4)))]
                ty = r.choice(["count", "money", "months", "yesno"])
                some = lambda t: r.randrange(2) if t == "yesno" else 100 * r.randrange(5) if t == "percent" else r.randrange(8)
                rules.append(Judge(name, ty, ws, [([some(t) for _, t, _ in ws], r.randrange(2) if ty == "yesno" else r.randrange(9), r.choice(["both"] * 4 + ["floor", "ceiling"])) for _ in range(r.randrange(1, 6))]))
                scope.append((name, ty))
                continue
            if dated and r.random() < 0.25:
                ty = r.choice(["count", "money", "days", "months", "percent", "yesno"])
                days = sorted(r.sample(range(START, START + 70), r.randrange(1, 5)))
                cs = []
                for a, b in zip(days, days[1:] + [None]):
                    last = r.random() < 0.3
                    c = Clause(r.randrange(2) if ty == "yesno" else self.literal(ty), None, (), a, r.randrange(a + 1, (b or START + 80) + 1) if last else b)
                    c.last = last
                    cs.append(c)
                rules.append(Rule(name, ty, cs, dated=dated, table=True))
                scope.append((name, ty))
                continue
            duty = r.random() < (0.6 if self.window or self.acts else 0.15)
            ty = "yesno" if duty or self.acts else r.choice(["yesno", "count", "money", "days", "months", "date", "percent"])
            cs, d = self.clauses(ty, scope, duties)
            for c in cs if dated else ():
                if r.random() < 0.5:
                    a = START + r.randrange(70)
                    c.since, c.before = r.choice([(a, None), (None, a), (a, a + r.randrange(1, 30))])
            for c in cs:
                c.bare = r.random() < 0.1
            act = r.choice(acts) if acts and r.random() < 0.5 else self.cond(scope, 1)
            must = (r.random() < 0.7, act) if duty else None
            rules.append(Rule(name, ty, cs, d, must, dated=dated, elem=self.elem(ty, must, act)))
            if duty or rules[-1].elem and rules[-1].elem[2]:
                acts.append(act)
            scope.append((name, ty))
            if duty:
                duties.append(name)
        plain = [(n, t) for n, t, _ in facts]
        gs = [self.cond(plain, 1) for _ in range(r.randrange(2))] if givens and r.random() < 0.4 else []
        cl = [(self.cond(scope, 1, duties) if r.random() < 0.6 else None, self.cond(scope, 1, duties)) for _ in range(claims)]
        return Law(facts, rules, gs, cl)

    def domain(self, ty, size):
        """A few neighbouring values, near where the random laws turn."""
        r = self.r
        if ty == "yesno":
            return [0, 1] if size > 1 else [r.randrange(2)]
        if isinstance(ty, tuple):
            return list(ty[1]) if size > 1 else [r.choice(ty[1])]
        lo = {"money": lambda: r.choice([r.randrange(12), 100 * r.randrange(6)]), "percent": lambda: 100 * r.randrange(5), "date": lambda: START + r.randrange(70)}.get(ty, lambda: r.randrange(8))()
        return list(range(lo, lo + size))


def given_as(ty, dom):
    if len(dom) == 1:
        v = dom[0]
        return bool(v) if ty == "yesno" else v if isinstance(ty, tuple) else as_text(ty, v)
    return {"min": as_text(ty, dom[0]), "max": as_text(ty, dom[-1])}


def as_text(ty, v):
    return f"{v // 100}.{v % 100:02d}" if ty == "percent" else lit(ty, v)


MONTHS = [datetime.date(2000, m, 1).strftime("%B") for m in range(1, 13)]


def read_value(ty, s):
    """What the English of an answer says, as a number."""
    s = s.strip()
    sign = 1
    if s.startswith("minus "):
        sign, s = -1, s[6:]
    if ty == "money":
        neg = s.startswith("-")
        a, _, b = s.lstrip("-").lstrip("$").replace(",", "").partition(".")
        return (-1 if neg else 1) * (int(a) * 100 + int(b or 0))
    if ty == "date":
        m, d, y = re.fullmatch(r"(\w+) (\d+), (-?\d+)", s).groups()
        if not 1 <= int(y) <= 9999:
            raise Skip
        return num(datetime.date(int(y), MONTHS.index(m) + 1, int(d)))
    if ty == "percent":
        a, _, b = re.fullmatch(r"([\d,.]+) percent", s).group(1).replace(",", "").partition(".")
        return sign * (int(a) * 100 + int(b or 0))
    return sign * int(re.match(r"[\d,]+", s).group().replace(",", ""))


def read_claim(law, name, say):
    """`the size of f1 is at least 3 days` as (name, test)."""
    ty = dict([(n, t) for n, t, _ in law.facts] + [(r.name, r.ty) for r in law.rules])[name]
    rule = any(r.name == name for r in law.rules)
    if ty == "yesno":
        yes = {f"{name} is so" if rule else f"{name} is true": 1, f"it is false that {name} is so" if rule else f"{name} is false": 0}[say]
        return lambda e: e[name] == yes
    head = f"the amount of {name} is " if rule else f"the size of {name} is " if ty != "x" else ""
    assert say.startswith(head), say
    s = say[len(head):]
    if isinstance(ty, tuple):
        opts = s.split(" or ")
        assert all(o in ty[1] for o in opts), say
        return lambda e: e[name] in opts
    if s.startswith("any amount") or s == "anything":
        return lambda e: True
    if s == "not below zero":
        return lambda e: e[name] >= 0
    v = lambda x: read_value(ty, x)
    if s.startswith("at least "):
        return lambda e, a=v(s[9:]): e[name] >= a
    if s.startswith("at most "):
        return lambda e, a=v(s[8:]): e[name] <= a
    if s.startswith("between "):
        a, b = s[8:].split(" and ")
        return lambda e, a=v(a), b=v(b): a <= e[name] <= b
    if s.endswith(" or later"):
        return lambda e, a=v(s[:-9]): e[name] >= a
    if s.endswith(" or earlier"):
        return lambda e, a=v(s[:-11]): e[name] <= a
    return lambda e, a=v(s): e[name] == a


# ---------------------------------------------------------------- ask


def fuzz_ask(n, seed):
    r = random.Random(seed)
    F = Findings("ask")
    cases, reqs = [], []
    while len(cases) < n:
        g = Gen(r)
        law = g.law()
        full = r.random() < 0.4
        sizes = [1 if full or r.random() < 0.5 else r.randrange(2, 5) for _ in law.facts]
        dom = {f: g.domain(t, k) for (f, t, _), k in zip(law.facts, sizes)}
        ty = {f: t for f, t, _ in law.facts}
        facts = {f: given_as(ty[f], d) for f, d in dom.items() if not (len(d) > 1 and (ty[f] == "yesno" or isinstance(ty[f], tuple)))}
        cases.append((law, dom, ty))
        reqs.append(("ask", {"text": law.code(), "facts": facts, "want": [x.name for x in law.rules]}))
    for (law, dom, ty), (_, a), rep in zip(cases, reqs, eagle(reqs)):
        about = {"law": a["text"], "facts": a["facts"]}
        try:
            points = [p for p in product(dom) if law.possible(p)]
            outs = [(p, *law.outcomes(p)) for p in points]
        except Skip:
            F.n["skipped"] += 1
            continue
        F.n["laws"] += 1
        if "error" in rep:
            F.n["refused as impossible"] += 1
            if points or "cannot all be right" not in json.dumps(rep):
                F.add("refused, but possible", reply=rep["error"], **about)
            continue
        if not points:
            F.add("impossible facts are answered", say=[x["say"] for x in rep["answers"]], **about)
            continue
        for x in rep["answers"]:
            rule = next(q for q in law.rules if q.name == x["name"])
            key = "breach of " + rule.name if isinstance(rule, Rule) and rule.duty else rule.name
            wild = {w for _, _, ws in outs for w in ws} & rests_on(law, rule.name)
            # each outcome of the whole law counts, so also those where an earlier value is undecided
            seen = {e[key] for _, es, _ in outs for e in es}
            lo, hi = x["range"]
            here = {"answer": x["name"], "engine": f"{x['status']}: {x['say']}", "right": sorted(map(str, seen))[:8], **about}
            F.n["answers"] += 1
            if (lo is not None and min(seen) < lo) or (hi is not None and max(seen) > hi):
                F.add("WRONG: a possible value is ruled out", **here)
                continue
            if x["status"] == "settled":
                F.n["settled"] += 1
            elif x.get("exact") and not wild and not any(isinstance(q, Judge) and q.name in rests_on(law, rule.name) for q in law.rules) and (lo is not None and lo != min(seen) or hi is not None and hi != max(seen)):
                F.add("said to be exact, but is not", **here)
            elif len(seen) == 1 and not wild:
                F.n["answers lost (one value, but not settled)"] += 1
            # the words of the answer itself
            single = all(len(d) == 1 for d in dom.values())
            if x["status"] == "settled" and key == rule.name:
                try:
                    if not read_claim(law, rule.name, x["say"])({rule.name: next(iter(seen))}):
                        F.add("the sentence is not the value", **here)
                except (KeyError, AssertionError, AttributeError):
                    F.add("the sentence cannot be read", **here)
            if single and isinstance(rule, Rule) and not rule.duty:
                es = outs[0][1]
                vs = [rule.values(e) for e in es]
                upstream = (rests_on(law, rule.name) - {rule.name}) & {q.name for q in law.rules if len({e[q.name] for e in es}) > 1}
                if not upstream:
                    want = "silent" if vs[0] is None else "contradiction" if len(vs[0]) > 1 else "settled"
                    if x["status"] != want:
                        F.add(f"should be {want}, is {x['status']}", **here)
                elif x["status"] in ("range", "open") and not any(isinstance(q, Judge) and q.name in upstream for q in law.rules):
                    F.add("a value rests on a silence or a contradiction, and the answer does not say so", **here)
            # which facts matter
            needs = {q["name"] for q in x.get("needs", [])}
            if x["status"] not in ("settled", "silent", "contradiction") and not single:
                groups = defaultdict(set)
                matter = set()
                vals = {tuple(sorted(p.items())): frozenset(e[key] for e in es) for p, es, _ in outs}
                for f, d in dom.items():
                    if len(d) > 1:
                        by = defaultdict(set)
                        for p, v in vals.items():
                            by[tuple(kv for kv in p if kv[0] != f)].add(v)
                        if any(len(v) > 1 for v in by.values()):
                            matter.add(f)
                if matter - needs:
                    F.add("a fact that changes the answer is not asked for", missing=matter - needs, **here)
                elif not needs and len(set(vals.values())) > 1:
                    F.add("open, and no question is asked", **here)
                F.n["lists of open facts"] += 1
            # because, unless
            if x.get("because") and key in ("breach of " + rule.name, rule.name):
                try:
                    tests = [read_claim(law, b["name"], b["say"]) for b in x["because"]]
                except Exception as e:
                    F.add("a reason cannot be read", because=x["because"], why=repr(e), **here)
                    continue
                want = int(lo)
                tries = 0
                for _ in range(150):
                    p = {f: r.choice(d) if r.random() < 0.6 else r.choice(Gen(r).domain(ty[f], 3 if ty[f] != "yesno" else 2)) + (r.choice([0, 0, 40]) if ty[f] != "yesno" and not isinstance(ty[f], tuple) else 0) if not isinstance(ty[f], tuple) else r.choice(ty[f][1]) for f, d in dom.items()}
                    try:
                        if not law.possible(p):
                            continue
                        es, _ = law.outcomes(p)
                    except Skip:
                        continue
                    for e in es:
                        if all(t(e) for t in tests):
                            tries += 1
                            if e[key] != want:
                                F.add("WRONG: the reasons given do not decide it", because=[b["say"] for b in x["because"]], counterexample=p, **here)
                                break
                    else:
                        continue
                    break
                F.n["reasons"] += 1
                F.n["situations tried against reasons"] += tries
            if single and x.get("unless"):
                for u in x["unless"]:
                    f = u["name"]
                    if f not in dom:
                        continue
                    F.n["changes"] += 1
                    t = read_claim(law, f, u["if"])
                    to = [u["value"] if isinstance(ty[f], tuple) else {"yes": 1, "no": 0}[u["value"]] if ty[f] == "yesno" else read_value(ty[f], u["value"])]
                    to = [v for v in to if t({f: v})]
                    if len(to) != 1:
                        F.add("a change cannot be read", change=u, **here)
                        continue
                    p = {**points[0], f: to[0]}
                    try:
                        es, w = law.outcomes(p)
                        if w & rests_on(law, rule.name) or any(isinstance(q, Judge) and q.name in rests_on(law, rule.name) for q in law.rules):
                            continue  # a court's range is only sampled here
                        if not law.possible(p) or all(e[key] == lo for e in es):
                            F.add("WRONG: the change given does not change it", change=u["if"], **here)
                        elif "nearest" in u:  # “away” does not promise that nothing is nearer
                            a, b = sorted((dom[f][0], to[0]))
                            for v in list(range(a + 1, b))[:60]:
                                q = {**points[0], f: v}
                                if law.possible(q) and any(e[key] != lo for e in law.outcomes(q)[0]):
                                    if not any(b["name"] == f for b in x["because"]):
                                        break
                                    F.add("a nearer change was missed", change=u["if"], nearer=v, **here)
                                    break
                    except Skip:
                        pass
    return F


# ---------------------------------------------------------------- path


def facts_on(law, base, events, d):
    """The guide: `set` replaces, `add` adds, and a fact that counts within N days is the sum over the last N days."""
    now = dict(base)
    evs = [e for e in sorted(events, key=lambda e: e["day"]) if e["day"] <= d]
    for n, t, window in law.facts:
        if window:
            now[n] = base.get(n, 0) + sum(e["add"].get(n, 0) for e in evs if d - window < e["day"])
        else:
            for e in evs:
                now[n] = e["set"].get(n, now[n])
                if n in e["add"]:
                    now[n] += e["add"][n]
    return now


def names(c):
    """The facts that a condition speaks of."""
    if not isinstance(c, tuple):
        return set()
    return {c[1]} if c[0] in ("name", "is", "opt") else set().union(*map(names, c[1:]))


def for_a_time(law, g, r):
    """Does this assumption say for which time the law holds? Then it turns on one date and nothing else. An assumption about two dates,
    such as “the job ends after it begins”, says which facts can be right. A fact counts if some other value of it changes the result;
    this is tried at random, so a mistake here can hide a finding and not invent one."""
    ty = {f: t for f, t, _ in law.facts}

    def counts(n):
        for _ in range(60):
            p = wide(law, r)
            if holds(g, p) != holds(g, {**p, n: wide(law, r)[n]}):
                return True
        return False

    turns = [n for n in sorted(names(g)) if counts(n)]
    return len(turns) <= 1 and all(ty[n] == "date" for n in turns)


def breach(law, duty, facts):
    if not law.possible(facts):
        return "impossible"
    vs = {e["breach of " + duty] for e in law.outcomes(facts)[0]}
    return "open" if len(vs) > 1 else "broken" if vs == {1} else "fine"


def fuzz_path(n, seed):
    r = random.Random(seed)
    F = Findings("path")
    cases, reqs = [], []
    while len(cases) < n:
        g = Gen(r, window=True)
        law = g.law()
        duties = [q.name for q in law.rules if isinstance(q, Rule) and q.duty]
        if not duties:
            continue
        ty = {f: t for f, t, _ in law.facts}
        rolling = {f for f, _, w in law.facts if w}
        base = {f: g.domain(t, 1)[0] for f, t in ty.items() if f not in rolling}
        events = []
        for k in range(r.randrange(1, 6)):
            e = {"day": START + r.choice([0, 0, 4, 5, 9, 10, 29, 30, r.randrange(60)]), "what": f"step {k}", "add": {}, "set": {}}
            for f in r.sample(sorted(ty), r.randrange(1, min(3, len(ty)) + 1)):
                if f in rolling or ty[f] in ("count", "money", "days", "months") and r.random() < 0.4:
                    e["add"][f] = r.randrange(1, 8)
                else:
                    e["set"][f] = g.domain(ty[f], 1)[0]
            events.append(e)
        cases.append((law, duties, base, events, ty))
        reqs.append(("path", {"text": law.code(), "facts": {**{f: given_as(ty[f], [v]) for f, v in base.items()}, **{f: "0" for f in rolling}},
                              "plan": [{"on": day(e["day"]).isoformat(), "what": e["what"], "add": {f: as_text(ty[f], v) for f, v in e["add"].items()}, "set": {f: given_as(ty[f], [v]) for f, v in e["set"].items()}} for e in events]}))
    for (law, duties, base, events, ty), (_, a), rep in zip(cases, reqs, eagle(reqs)):
        about = {"law": a["text"], "facts": a["facts"], "plan": a["plan"]}
        if "error" in rep:
            F.n["refused"] += 1
            if "cannot all be right" not in json.dumps(rep):
                F.add("refused", reply=rep["error"], **about)
            continue
        try:
            F.n["plans"] += 1
            state = lambda evs, d, duty: breach(law, duty, facts_on(law, base, evs, d))
            days = sorted({e["day"] for e in events})
            unmet = {d: [g for g in law.givens if not holds(g, facts_on(law, base, events, d))] for d in days}
            said = {num(datetime.date.fromisoformat(o["on"])) for o in rep.get("outside") or []}
            F.n["plans that contradict the law's assumptions"] += any(unmet.values())
            if any(not for_a_time(law, g, random.Random(repr(g))) for gs in unmet.values() for g in gs):
                F.add("a plan whose facts are impossible is followed without a word", say=rep["say"], outside=rep.get("outside"), **about)
                continue
            if said != {d for d in days if unmet[d]}:
                F.add("WRONG: the days for which the law does not hold", engine=sorted(map(day, said)), right=[day(d) for d in days if unmet[d]], **about)
                continue
            for t in rep["timeline"]:
                d = num(datetime.date.fromisoformat(t["on"]))
                for x in t["duties"]:
                    F.n["states"] += 1
                    want = state(events, d, x["duty"])
                    got = {"broken": "broken", "open": "open"}.get(x["state"], "fine")
                    if d in said:  # the law does not hold on this day, so nothing can be said of its duties
                        want = "open"
                    if want != got:
                        F.add("the state is open, but could be settled" if got == "open" else "WRONG: state of a duty", on=t["on"], duty=x["duty"], engine=x["state"], right=want, **about)
            for b in rep["breaches"]:
                d, duty = num(datetime.date.fromisoformat(b["on"])), b["duty"]
                F.n["breaches"] += 1
                upto = [e for e in events if e["day"] <= d]
                cause = {c["event"] for c in b["caused_by"]}
                if state([e for e in upto if e["what"] in cause], d, duty) not in ("broken", "impossible"):
                    F.add("WRONG: the causes named are not enough", breach=b["on"], duty=duty, causes=cause, **about)
                for c in b["caused_by"]:
                    without = state([e for e in upto if e["what"] != c["event"]], d, duty) not in ("broken", "open", "impossible")  # “no breach” has to be sure
                    if without != bool(c["alone_decides"]):
                        F.add("WRONG: “without it, no breach”", breach=b["on"], duty=duty, event=c, **about)
                if b.get("instead"):
                    F.n["ways out"] += 1
                    to = num(datetime.date.fromisoformat(b["instead"]["not_before"]))
                    for later in list(range(to, to + 45)) + [to + 100, to + 300] if b["instead"].get("every_later_day", True) else [to]:
                        plan = [{**e, "day": later} if e["what"] == b["instead"]["event"] else e for e in events]
                        states = {state(plan, e["day"], duty) for e in plan}
                        if states != {"fine"}:
                            kind = "broken" if "broken" in states else "open" if "open" in states else "impossible"
                            F.add(f"WRONG: the way out is {kind} on " + ("the first day" if later == to else "a later day, though “from … on” is promised"), say=b["instead"]["say"], duty=duty, moved_to=day(later), **about)
                            break
        except Skip:
            F.n["skipped"] += 1
    return F


# ---------------------------------------------------------------- check and compare


def wide(law, r):
    """One set of facts from a wider range."""
    p = {}
    for f, t, _ in law.facts:
        v = Gen(r).domain(t, 1)[0]
        p[f] = v if t == "yesno" or isinstance(t, tuple) or r.random() < 0.8 else v + r.choice([10, 100, 1000])
    return p


def from_words(law, facts):
    """The example of a finding, as facts. Those it leaves out are given any value."""
    ty = {f: t for f, t, _ in law.facts}
    out = {}
    for x in facts:
        t = ty[x["name"]]
        out[x["name"]] = {"yes": 1, "no": 0}[x["value"]] if t == "yesno" else x["value"] if isinstance(t, tuple) else read_value(t, x["value"])
    return out


def complete(law, some, r, tries=300):
    for _ in range(tries):
        p = {**wide(law, r), **some}
        if law.possible(p):
            return p
    raise Skip


def acts_of(q):
    """(what a rule says of an act, the act): "must", "may" or "ban"."""
    if not isinstance(q, Rule):
        return None
    if q.duty:
        must, x = q.duty
        return ("ban" if must else "must", x[1]) if x[0] == "not" else ("must" if must else "ban", x)
    return ("may", q.elem[2]) if q.elem and q.elem[2] else None


def same_acts(law):
    """Pairs of rules, the first of which allows or requires the very act that the second prohibits."""
    said = [(q, acts_of(q)) for q in law.rules if acts_of(q)]
    return [(t, d, x) for t, (k, x) in said for d, (b, y) in said if k != "ban" and b == "ban" and x == y]


def pair_is_one(law, by, f, r, F, about):
    """The example of an act that is allowed or required and prohibited: both apply there; and if both cannot be kept, no other act helps."""
    t, d = (by[x] for x in f["where"].split(" and "))
    (k, x), (b, y) = acts_of(t), acts_of(d)
    y = y if b == "ban" else ("not", y)
    F.n["pairs of acts"] += 1
    try:
        some = from_words(law, f["example"]["facts"])
        p = complete(law, some, r)
        good = lambda e: e[t.name] == 1 and e[d.name] == 1 and holds(x, e)
        if not any(good(e) and holds(y, e) for e in law.outcomes(p)[0]):
            unsure = rests_on(law, t.name) | rests_on(law, d.name)
            if not any(isinstance(z, Judge) and z.name in unsure for z in law.rules) and not law.outcomes(p)[1] & unsure:
                F.add("WRONG: in the example not both apply", finding=f, **about)
            return
        if k != "must" and b == "ban":
            return
        reach = set().union(*[condition_facts(law, by[n]) if isinstance(by.get(n), Rule) else rests_on(law, n) for n in names_in(x)])
        fixed = {n: v for n, v in p.items() if n not in reach and n in condition_facts(law, t) | condition_facts(law, d)}
        for _ in range(60):
            q = {**wide(law, r), **fixed}
            if law.possible(q) and any(good(e) and not holds(y, e) for e in law.outcomes(q)[0]):
                F.add("WRONG: an act that keeps both was found", finding=f, facts=q, **about)
                return
    except Skip:
        pass


def condition_facts(law, q):
    """What decides whether a rule applies, without its act."""
    bare = [z if isinstance(z, Judge) else Rule(z.name, z.ty, z.clauses, z.default, (True, z.duty[1]) if z.duty and "breach" in str([c.cond for y in law.rules if isinstance(y, Rule) for c in y.clauses]) else None, z.dated) for z in law.rules]
    bare = [Rule(z.name, z.ty, z.clauses, z.default, dated=z.dated) if z.name == q.name else z for z in bare]
    return rests_on(Law(law.facts, bare), q.name)


def fuzz_check(n, seed):
    r = random.Random(seed)
    F = Findings("check")
    laws = [Gen(r, acts=i % 2 == 1).law(claims=2) for i in range(n)]
    reqs = [("check", {"text": l.code()}) for l in laws]
    for law, (_, a), rep in zip(laws, reqs, eagle(reqs)):
        about = {"law": a["text"]}
        if "error" in rep:
            F.add("refused", reply=rep["error"], **about)
            continue
        F.n["laws"] += 1
        by = {q.name: q for q in law.rules}
        # what a search through random situations finds
        gaps, clashes, false, both = set(), set(), {}, {}
        pairs = same_acts(law)
        for _ in range(250):
            p = wide(law, r)
            try:
                if not law.possible(p):
                    continue
                es, wild = law.outcomes(p, 60)
            except Skip:
                continue
            for q in law.rules:
                if isinstance(q, Rule):
                    for e in es:
                        v = q.values(e)
                        if v is None:
                            gaps.add(q.name)
                        elif len(v) > 1:
                            clashes.add(q.name)
            for t, d, x in pairs:
                if any(all(1 in (z.values(e) or ()) and e[z.name] == 1 for z in (t, d)) and holds(x, e) for e in es):
                    both[f"{t.name} and {d.name}"] = p
            for i, (h, c) in enumerate(law.claims):
                for e in es:
                    if (h is None or holds(h, e)) and not holds(c, e):
                        false[f"c{i}"] = p
        kinds = defaultdict(set)
        for f in rep["findings"]:
            if f["kind"] in ("no source text", "quote not found", "not quoted"):
                continue
            if f["kind"].endswith("and prohibited"):
                F.n[f["kind"]] += 1
                pair_is_one(law, by, f, r, F, about)
                kinds["both"].add(f["where"])
                continue
            q = f["where"].split(" ")[0]
            kinds[f["kind"]].add(q)
            F.n[f["kind"]] += 1
            if f["kind"] in ("gap", "conflict") and f.get("example"):
                try:
                    p = complete(law, from_words(law, f["example"]["facts"]), r)
                    es, wild = law.outcomes(p)
                    if wild & (rests_on(law, q) - {q}) or any(isinstance(z, Judge) and z.name in rests_on(law, q) for z in law.rules):
                        continue
                    vs = [by[q].values(e) for e in es]
                    if not any(v is None if f["kind"] == "gap" else v and len(v) > 1 for v in vs):
                        F.add(f"WRONG: the example of a {f['kind']} is not one", finding=f, **about)
                except Skip:
                    pass
        for q in gaps - kinds["gap"] - kinds["not settled"] - kinds["no version"]:
            F.add("a gap was missed without a word", rule=q, **about)
        for q in clashes - kinds["conflict"] - kinds["not settled"]:
            F.add("a conflict was missed without a word", rule=q, **about)
        for w in both.keys() - kinds["both"]:
            # a duty that nobody can keep even on its own is a finding of its own
            if not any(f["kind"] == "not settled" and f["where"] == w or f["kind"] == "cannot be kept" and f["where"] in w.split(" and ") for f in rep["findings"]):
                F.add("an act that is allowed or required and prohibited was missed without a word", pair=w, situation=both[w], **about)
        for c in rep["claims"]:
            F.n["claims " + c["status"]] += 1
            h, k = law.claims[int(c["id"][1:])]
            if c["status"] == "proved" and c["id"] in false:
                F.add("WRONG: a false claim is proved", claim=c["id"], counterexample=false[c["id"]], **about)
            if c["status"] == "false":
                try:
                    p = complete(law, from_words(law, c["example"]["facts"]), r)
                    es, wild = law.outcomes(p)
                    deps = set().union(*[rests_on(law, m) for m in names_in(h) | names_in(k)])
                    if not wild & deps and not any(isinstance(z, Judge) and z.name in deps for z in law.rules) and not any((h is None or holds(h, e)) and not holds(k, e) for e in es):
                        F.add("WRONG: the example against a claim does not refute it", claim=c, **about)
                except Skip:
                    pass
    return F


def fuzz_compare(n, seed):
    """An amendment: one rule is drawn again. `never` must be true, and each example must show what it says."""
    r = random.Random(seed)
    F = Findings("compare")
    pairs, reqs = [], []
    for _ in range(n):
        g = Gen(r)
        a = g.law()
        k = r.randrange(len(a.rules))
        q = a.rules[k]
        if isinstance(q, Judge):
            continue
        scope = [(f, t) for f, t, _ in a.facts] + [(x.name, x.ty) for x in a.rules[:k]]
        cs, d = g.clauses(q.ty, scope, [x.name for x in a.rules[:k] if isinstance(x, Rule) and x.duty])
        b = Law(a.facts, a.rules[:k] + [Rule(q.name, q.ty, cs, d, q.duty, elem=q.elem)] + a.rules[k + 1 :], a.givens)
        pairs.append((a, b))
        reqs.append(("check", {"text": a.code(), "against": b.code()}))
    for (a, b), (_, req), rep in zip(pairs, reqs, eagle(reqs)):
        about = {"law": req["text"], "against": req["against"]}
        if "error" in rep:
            F.add("refused", reply=rep["error"], **about)
            continue
        F.n["amendments"] += 1
        rows = {x["name"]: x for x in rep["conclusions"]}
        F.n["conclusions"] += len(rows)
        for _ in range(120):
            p = wide(a, r)
            try:
                if not a.possible(p):
                    continue
                (ea, wa), (eb, wb) = a.outcomes(p, 60), b.outcomes(p, 60)
            except Skip:
                continue
            for name, x in rows.items():
                va, vb = {e[name] for e in ea}, {e[name] for e in eb}
                if len(va) > 1 or len(vb) > 1:
                    continue
                va, vb = min(va), min(vb)
                if va != vb and x["same"] or vb > va and x.get("more") == "never" or vb < va and x.get("less") == "never":
                    F.add("WRONG: a change is denied", name=name, before=va, after=vb, facts=p, row=x, **about)
        for name, x in rows.items():
            for way in ("more", "less"):
                e = x.get(way + "Example")
                if not e:
                    continue
                F.n["examples"] += 1
                try:
                    p = complete(a, from_words(a, e["facts"]), r)
                    (ea, wa), (eb, wb) = a.outcomes(p), b.outcomes(p)
                except Skip:
                    continue
                if (wa | wb) & rests_on(a, name) or (wa | wb) & rests_on(b, name) or any(isinstance(z, Judge) and z.name in rests_on(a, name) | rests_on(b, name) for z in a.rules):
                    continue
                if not any((v[name] > u[name]) if way == "more" else (v[name] < u[name]) for u in ea for v in eb):
                    F.add("WRONG: the example of a change shows none", name=name, way=way, example=e, **about)
    return F


# ---------------------------------------------------------------- code and prose


def fuzz_prose(n, seed):
    """Code to prose and back, with the no-break spaces kept and with all of them lost: the same law, or an error."""
    r = random.Random(seed)
    F = Findings("prose")
    laws = [Gen(r).law(claims=1) for _ in range(n)]
    # phrases that contain each other and the words of the grammar
    tails = ["", " is at least 3", " and the other", " is so", " of f0", " or more", " if anything", " plus 1", " is not so"]
    texts = []
    for l, x in zip(laws, eagle([("compile", {"text": l.code()}) for l in laws])):
        t = l.code()
        flags = [f for f, ty, _ in l.facts if ty == "yesno"]
        # half of the time, a yes-or-no fact is called what a comparison in this law is called
        said = re.findall(r"the size of f\d (?:is|equals)[a-z ]* (?:\d+(?: [a-z]+)?|\$[\d.]+)(?=[ ,.;])", x.get("prose", ""))
        if flags and said and r.random() < 0.6:
            t = t.replace(f'"{r.choice(flags)} is true"', f'"{r.choice(said)}"')
        else:
            for f, ty, _ in l.facts:
                t = t.replace(f'"the size of {f}"', f'"the size of {r.choice(["f0", f])}{r.choice(tails)}{r.choice(["", " " + f])}"')
                if ty == "yesno":
                    t = t.replace(f'"{f} is true"', f'"{r.choice([f, "f0", "the size of f0"])}{r.choice(tails)}{r.choice(["", " " + f])}"')
        texts.append(t)
    first = eagle([("compile", {"text": t}) for t in texts])
    keep = [(t, x) for t, x in zip(texts, first) if x.get("ok")]
    F.n["laws"], F.n["refused as ambiguous"] = len(keep), len(texts) - len(keep)
    exact = eagle([("compile", {"text": x["prose"]}) for _, x in keep])
    lost = eagle([("compile", {"text": x["prose"].replace("\u00a0", " ")}) for _, x in keep])
    for (t, x), y, z in zip(keep, exact, lost):
        F.n["with no-break spaces"] += "\u00a0" in x["prose"]
        if y.get("code") != x["code"]:
            F.add("WRONG: the prose is read as another law", got=y.get("code", y.get("error")), law=x["code"])
        if "error" in z:
            F.n["an error once the no-break spaces are lost"] += 1
        elif z.get("code") != x["code"]:
            a, b = x["code"].split("\n"), z["code"].split("\n")
            F.add("read as ANOTHER LAW without a word, once the no-break spaces are lost", differs=[(p, q) for p, q in zip(a, b) if p != q][:2], law=x["code"])
    return F


CAMPAIGNS = {"ask": fuzz_ask, "path": fuzz_path, "check": fuzz_check, "compare": fuzz_compare, "prose": fuzz_prose}

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    ok = True
    for name, f in CAMPAIGNS.items():
        if which in (name, "all"):
            ok &= f(n, seed).report()
    sys.exit(0 if ok else 1)

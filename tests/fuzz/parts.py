#!/usr/bin/env python3
"""Random tests for the parts of the language that oracle.py does not know: schedules, lists, the causes of a breach, and amendments
of laws that are silent or contradict themselves.

    python3 tests/fuzz/parts.py [schedules|lists|causes|amendments|all] [laws] [seed]

Each part has its own small kind of law, and the right answer is worked out here from the guide: a schedule cent by cent, a list by trying
every value that is possible, causes by trying every set of events, amendments by trying every
value that a version leaves open.
"""

import itertools
import json
import math
import os
import random
import sys
from datetime import date, timedelta
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fuzz import Findings, eagle  # noqa: E402

HEAD = 'law t "Test" of "Nowhere".\nsource act "Act" url "https://example.org" file "none".\n'
OPS = {"<": lambda a, b: a < b, "<=": lambda a, b: a <= b, ">=": lambda a, b: a >= b, ">": lambda a, b: a > b, "=": lambda a, b: a == b, "!=": lambda a, b: a != b}


def cash(c):
    return f"${c // 100:,}.{c % 100:02d}"


# ---------------------------------------------------------------- schedules

ROUND = {"down": math.floor, "up": math.ceil, "nearest": lambda v: math.floor(v + Fraction(1, 2))}


def owed(lines, x, how):
    """What a schedule gives for `x`. A line without a first amount begins with what the lines before it reach."""
    x, firsts = max(x, lines[0][0]), []
    for i, (limit, first, _) in enumerate(lines):
        reached = firsts[-1] + lines[i - 1][2] * (limit - lines[i - 1][0]) if i else Fraction(0)
        firsts.append(reached if first is None else Fraction(first))
    k = max([i for i, line in enumerate(lines) if x > line[0]], default=0)
    return ROUND[how](firsts[k] + lines[k][2] * (x - lines[k][0]))


def fuzz_schedules(n, seed):
    r, F = random.Random(seed), Findings("schedules")
    reqs, cases = [], []
    for _ in range(n):
        limits = sorted(r.sample(range(4000), r.randrange(1, 5)))
        if r.random() < 0.5:
            limits[0] = 0
        lines = [(t, None if r.random() < 0.5 else r.randrange(1500), Fraction(r.randrange(101), 100)) for t in limits]
        how = r.choice(list(ROUND))
        text = HEAD + f'fact x "the income" : money, ask "x?".\nschedule s "the tax" on x, rounded {how}.\n'
        for i, (t, first, rate) in enumerate(lines):
            text += f'  over {cash(t)}: {cash(first) + " plus " if first is not None else ""}{int(rate * 100)} percent of excess, §{i + 1} of act "w".\n'
        for _ in range(3):
            lo = max(0, r.choice([r.choice(limits) + r.randrange(-2, 3), r.randrange(6000)]))
            hi = lo + r.choice([0, 0, 1, 5, 700])
            reqs.append(("ask", {"text": text, "facts": {"x": cash(lo) if lo == hi else f"{cash(lo)}..{cash(hi)}"}, "want": ["s"], "why": False}))
            cases.append((lines, how, lo, hi))
        reqs.append(("check", {"text": text}))
        cases.append((lines, how, None, None))
    for (_, a), (lines, how, lo, hi), rep in zip(reqs, cases, eagle(reqs)):
        if "error" in rep:
            F.add("a schedule is refused", reply=rep["error"], law=a["text"])
        elif lo is not None:
            F.n["amounts"] += 1
            right = [owed(lines, x, how) for x in range(lo, hi + 1)]
            if rep["answers"][0]["range"] != [min(right), max(right)]:
                F.add("WRONG: the amount of a schedule", engine=rep["answers"][0]["range"], right=[min(right), max(right)], facts=a["facts"], law=a["text"])
        else:
            F.n["checks"] += 1
            kinds = {f["kind"] for f in rep["findings"]}
            steps = [owed(lines, t + 1, how) - owed(lines, t, how) for t, _, _ in lines[1:]]
            if min(steps, default=0) < 0 and "drop" not in kinds or max(steps, default=0) > max(q for _, _, q in lines) + 1 and "jump" not in kinds:
                F.add("WRONG: a drop or a jump was missed", engine=sorted(kinds), law=a["text"])
    return F


# ---------------------------------------------------------------- lists


def member_condition(r):
    if r.random() < 0.5:
        n, no = r.choice("kh"), r.random() < 0.5
        return ("not " if no else "") + n, lambda e: bool(e[n]) != no
    n, op, w = r.choice("abg"), r.choice(list(OPS)), r.randrange(5)
    return f"{n} {op} {w}", lambda e: OPS[op](e[n], w)


def member_amount(r):
    v, w, k = r.choice("ab"), r.choice("abg"), r.randrange(5)
    return r.choice([(v, lambda e: e[v]), (f"[{v} + {w}]", lambda e: e[v] + e[w]), (f"[{v} - {k}]", lambda e: e[v] - k), (str(k), lambda e: k),
                     (f"greater of [{v} - {w}] and 0", lambda e: max(e[v] - e[w], 0)), (f"lesser of {v} and {k}", lambda e: min(e[v], k)), (f"[{k} * {v}]", lambda e: k * e[v])])


def list_law(r):
    """A law with a list, what it gives for the facts of all and the list of members, and a claim about it."""
    (c, fc), (x, fx), (y, fy), (p, fp), (q, fq) = member_condition(r), member_amount(r), member_amount(r), member_condition(r), member_condition(r)
    cap, least = r.randrange(9), r.randrange(4)
    text = HEAD + f'''fact g "g size" : count, ask "g?".
fact h "h is so" or "h is not so" : yes or no, ask "h?".
for each m "the members", ask "Who?".
fact a "a size" : count, ask "a?".
fact b "b size" : count, ask "b?".
fact k "k is so" or "k is not so" : yes or no, ask "k?".
define v "the v" : count.
  §1 of act "w"
    is {x} if {c}.
  otherwise is {y}.
define q "q is so" or "q is not so" : yes or no.
  §2 of act "w"
    yes if {p} and {q}.
  otherwise no.
total s "the s" : count of v, §3 of act "w".
total n "the n" : count of q, §4 of act "w".
define z "the z" : count.
  §5 of act "w"
    is [s + g] if n >= {least}.
  otherwise is lesser of s and {cap}.
question "q" answers s, n, z.
'''

    def value(all_, members):
        es = [{**all_, **m} for m in members]
        s, n = sum(fx(e) if fc(e) else fy(e) for e in es), sum(fp(e) and fq(e) for e in es)
        return {**all_, "s": s, "n": n, "z": s + all_["g"] if n >= least else min(s, cap)}
    i, j = r.randrange(12), r.randrange(4)
    say, test = r.choice([
        (f"when n >= {j}, then z >= {i}", lambda e: e["n"] < j or e["z"] >= i), (f"then s >= {i}", lambda e: e["s"] >= i), ("then z >= 0", lambda e: e["z"] >= 0),
        (f"when s <= {i}, then z <= {i + j}", lambda e: e["s"] > i or e["z"] <= i + j), ("then z <= [s + g]", lambda e: e["z"] <= e["s"] + e["g"]),
        ("when n = 0, then s = 0", lambda e: e["n"] != 0 or e["s"] == 0), (f"when h and g >= {j}, then z != {i}", lambda e: not (e["h"] and e["g"] >= j) or e["z"] != i)])
    return text + f'claim c "the claim": {say}.\n', value, test


def fuzz_lists(n, seed):
    r, F = random.Random(seed), Findings("lists")
    some = lambda k, most: r.randrange(most) if k in "abg" else r.randrange(2)
    shown = lambda k, d: (str(d[0]) if len(d) == 1 else f"{d[0]}..{d[-1]}") if k in "abg" else ("yes" if d[0] else "no") if len(d) == 1 else None

    def values(k):
        if k not in "abg":
            return r.choice([[0], [1], [0, 1]])
        lo = r.randrange(5)
        return list(range(lo, lo + r.choice([1, 1, 1, 2, 3])))
    reqs, cases = [], []
    for _ in range(n):
        text, value, test = list_law(r)
        every, members, more = {k: values(k) for k in "gh"}, [{k: values(k) for k in "abk"} for _ in range(r.randrange(4))], r.random() < 0.35
        given = lambda ds: {k: shown(k, d) for k, d in ds.items() if shown(k, d)}
        reqs += [("ask", {"text": text, "facts": {**given(every), "m": [given(m) for m in members] + ["more"] * more}}), ("check", {"text": text})]
        cases += [(value, every, members, more), (value, test)]
    for (tool, a), case, rep in zip(reqs, cases, eagle(reqs)):
        if "error" in rep:
            if "could be below zero" in json.dumps(rep["error"]) and (tool == "check" or case[3]):
                F.n["refused: an open list whose values may be below zero"] += 1
            else:
                F.add("a list is refused", reply=rep["error"], facts=a.get("facts"), law=a["text"])
            continue
        if tool == "ask":
            value, every, members, more = case
            keys = [(None, k) for k in every] + [(i, k) for i, m in enumerate(members) for k in m]
            domains = [every[k] if i is None else members[i][k] for i, k in keys]
            whole = math.prod(map(len, domains)) <= 2000
            seen = []
            for point in itertools.product(*domains) if whole else [tuple(map(r.choice, domains)) for _ in range(2000)]:
                now = {None: {}, **{i: {} for i in range(len(members))}}
                for (i, k), v in zip(keys, point):
                    now[i][k] = v
                for others in [0, 1, 2, 3] if more else [0]:
                    seen.append(value(now[None], [now[i] for i in range(len(members))] + [{k: some(k, 12) for k in "abk"} for _ in range(others)]))
            for x in rep["answers"]:
                F.n["answers"] += 1
                (lo, hi), vs = x["range"], [e[x["name"]] for e in seen]
                here = {"answer": x["say"], "right": sorted(set(vs))[:9], "facts": a["facts"], "law": a["text"]}
                if lo is not None and min(vs) < lo or hi is not None and max(vs) > hi:
                    F.add("WRONG: a possible value is ruled out", **here)
                elif whole and not more and [lo, hi] != [min(vs), max(vs)]:
                    F.add("the range is wider than it has to be", **here)
            continue
        value, test = case
        c = rep["claims"][0]
        F.n["claims " + c["status"]] += 1
        if c["status"] == "proved":
            for _ in range(400):
                every, members = {k: some(k, 8) for k in "gh"}, [{k: some(k, 8) for k in "abk"} for _ in range(r.randrange(4))]
                if not test(value(every, members)):
                    F.add("WRONG: a false claim is proved", facts=every, members=members, law=a["text"])
                    break
        elif c["status"] == "false":
            # the example names what matters; the claim has to be false whatever the rest is
            e = {x["name"]: x["value"] for x in c["example"]["facts"] + c["example"]["so"]}
            count = max((int(k.split("[")[1][:-1]) for k in e if "[" in k), default=0)
            read = lambda k, name: some(k, 8) if name not in e else int(e[name].replace(",", "")) if k in "abg" else int(e[name] == "yes")
            for _ in range(20):
                every, members = {k: read(k, k) for k in "gh"}, [{k: read(k, f"{k}[{i + 1}]") for k in "abk"} for i in range(count)]
                if test(value(every, members)):
                    F.add("WRONG: the example does not refute the claim", example=e, facts=every, members=members, law=a["text"])
                    break
    return F


# ---------------------------------------------------------------- causes


def plan_condition(r):
    def one():
        if r.random() < 0.5:
            n, op, w = r.choice("xy"), r.choice([">=", ">=", "<", "="]), r.randrange(1, 8)
            return f"{n} {op} {w}", lambda e: OPS[op](e[n], w)
        n, no = r.choice("fg"), r.random() < 0.3
        return ("not " if no else "") + n, lambda e: bool(e[n]) != no
    parts, (word, how) = [one() for _ in range(r.choice([1, 1, 2, 2, 3]))], r.choice([("and", all), ("and", all), ("or", any)])
    return f" {word} ".join(p for p, _ in parts), lambda e: how(f(e) for _, f in parts)


def fuzz_causes(n, seed):
    """A set of events is a cause if with it there is surely a breach, and with any smaller part of it surely none. An event is needed if
    there is surely none without it. “Surely” asks for a situation that is possible: what is impossible proves nothing."""
    r, F = random.Random(seed), Findings("causes")
    show = lambda k, v: v if k in "xy" else "yes" if v else "no"
    reqs, cases = [], []
    for _ in range(n):
        rules, givens = [plan_condition(r) for _ in range(r.randrange(1, 4))], [plan_condition(r) for _ in range(r.choice([0, 0, 1]))]
        text = HEAD + 'fact x "the x" : count within any 30 days, ask "?".\nfact y "the y" : count, ask "?".\n'
        text += "".join(f'fact {k} "{k} is so" or "{k} is not so" : yes or no, ask "?".\n' for k in ("f", "g", "done"))
        text += "".join(f'given "assumption {i}": {c}.\n' for i, (c, _) in enumerate(givens)) + 'duty d "must" or "need not"\n  must be done: done.\n'
        text += "".join(f'  §{i + 1} of act "w"\n    yes if {c}.\n' for i, (c, _) in enumerate(rules)) + '  otherwise no.\nquestion "q" answers d.\n'
        base = {"x": r.randrange(4), "y": r.randrange(5), "f": r.randrange(2), "g": r.randrange(2), "done": 0}
        unknown = [k for k in "yfg" if r.random() < 0.2]
        events = []
        for _ in range(r.randrange(2, 6)):
            add = {k: r.randrange(1, 6) for k in "xy" if k not in unknown and r.random() < 0.45}
            put = {k: r.randrange(8 if k == "y" else 2) for k in "fgy" if k not in add and r.random() < 0.2}
            events.append((r.choice([0, 0, 3, 20, 45]), add, put if add or put else {"f": 1}))
        events.sort(key=lambda e: e[0])
        plan = [{"on": str(date(2027, 1, 1) + timedelta(days=d)), "what": f"e{i}", "add": add, "set": {k: show(k, v) for k, v in put.items()}} for i, (d, add, put) in enumerate(events)]
        reqs.append(("path", {"text": text, "facts": {k: show(k, v) for k, v in base.items() if k not in unknown}, "plan": [{k: v for k, v in e.items() if v} for e in plan]}))
        cases.append((rules, givens, base, unknown, events))
    for (_, a), (rules, givens, base, unknown, events), rep in zip(reqs, cases, eagle(reqs)):
        here = {"facts": a["facts"], "plan": a["plan"], "law": a["text"]}

        def state(ids, d):
            seen, first = set(), events[0][0]
            for vs in itertools.product(*[range(12) if k == "y" else (0, 1) for k in unknown]):
                e = {**base, **dict(zip(unknown, vs))}
                added = sum(events[i][1].get("x", 0) for i in ids if d - 30 < events[i][0])
                for i in ids:
                    e["y"] += events[i][1].get("y", 0)
                    e.update(events[i][2])
                # nobody knows how much of the count from before the plan is still inside the window
                for before in [base["x"]] if d == first else range(base["x"] + 1) if d < first + 30 else [0]:
                    w = {**e, "x": added + before}
                    if all(g(w) for _, g in givens):
                        seen.add(any(c(w) for _, c in rules))
            return "impossible" if not seen else "open" if len(seen) > 1 else "broken" if True in seen else "fine"
        if "error" in rep:
            F.n["refused as impossible"] += 1
            if all(state([i for i, e in enumerate(events) if e[0] <= d], d) != "impossible" for d in {e[0] for e in events}):
                F.add("a plan is refused, but possible", reply=rep["error"], **here)
            continue
        F.n["plans"] += 1
        for b in rep["breaches"]:
            F.n["breaches"] += 1
            d = (date.fromisoformat(b["on"]) - date(2027, 1, 1)).days
            ids = [i for i, e in enumerate(events) if e[0] <= d]
            states = {T: state(T, d) for k in range(len(ids) + 1) for T in itertools.combinations(ids, k)}
            sets = {frozenset(T) for T, s in states.items() if s == "broken" and all(states[U] == "fine" for k in range(len(T)) for U in itertools.combinations(T, k))}
            c, of = b["causes"], lambda es: frozenset(int(e["event"][1:]) for e in es)
            got, needed = {of(s) for s in c["sets"]}, of(c["but_for"])
            F.n["sets of causes"] += len(got)
            F.n["but-for causes"] += len(needed)
            if states[tuple(ids)] != "broken":
                F.add("WRONG: a breach that is none", on=b["on"], **here)
            elif any(states[tuple(i for i in ids if i != e)] != "fine" for e in needed):
                F.add("WRONG: “without it, no breach” is not sure", on=b["on"], but_for=sorted(needed), **here)
            elif got - sets:
                F.add("WRONG: a set of causes that is none", on=b["on"], sets=[sorted(s) for s in got - sets], **here)
            elif c["every_set"] and sets - got:
                F.add("WRONG: said to be every set, but one is missing", on=b["on"], missing=[sorted(s) for s in sets - got], **here)
            elif c["every_set"] and not got:
                F.add("no cause is shown, and it is said that there is no other", on=b["on"], but_for=sorted(needed), **here)
            if {int(e["event"][1:]) for e in b["caused_by"] if e["alone_decides"]} != needed & of(b["caused_by"]):
                F.add("two parts of the answer differ on what is needed", on=b["on"], **here)
    return F


# ---------------------------------------------------------------- amendments of laws that are silent or contradict themselves

FREE, SEEN = range(-6, 9), set(range(-3, 5))  # what stands for “any value”, and the part of the results that is compared


class Clauses:
    """A rule as clauses (condition, value, switches off the one before) and what holds otherwise. Values are numbers, `u`, `r` or `u - r`."""

    def __init__(self, r, uses):
        self.clauses, self.other = [], r.choice([None, None, r.randrange(1, 4)])
        for i in range(r.randrange(1, 4)):
            kind, k, n = r.randrange(5 if uses else 4), r.randrange(1, 4), r.choice("pq")
            cond = [(n, lambda e, n=n: e[n]), (f"not {n}", lambda e, n=n: not e[n]), (f"n >= {k}", lambda e, k=k: e["n"] >= k),
                    (f"n < {k} and {n}", lambda e, k=k, n=n: e["n"] < k and e[n]), ("u > r", lambda e: e["u"] > e["r"])][kind]
            value = r.choice([("u", lambda e: e["u"]), ("r", lambda e: e["r"]), ("[u - r]", lambda e: e["u"] - e["r"])]) if uses and r.random() < 0.5 else (str(k), lambda e, k=k: k)
            self.clauses.append((cond, value, i > 0 and r.random() < 0.3))

    def code(self, name):
        text = f'define {name} "the {name}" : count.\n'
        for i, ((cond, _), (value, _), off) in enumerate(self.clauses):
            text += f'  §{i + 1} of act "w"\n    {f"despite §{i}: " if off else ""}is {value} if {cond}.\n'
        return text + ("  otherwise silent.\n" if self.other is None else f"  otherwise is {self.other}.\n")

    def values(self, e):
        on = [bool(cond(e)) for (_, cond), _, _ in self.clauses]
        for i in reversed(range(len(on))):
            if on[i] and self.clauses[i][2]:
                on[i - 1] = False
        got = {value(e) for (_, (_, value), _), there in zip(self.clauses, on) if there}
        return got or (set(FREE) if self.other is None else {self.other})


def fuzz_amendments(n, seed):
    """Two versions with the rules u, r and z. A rule that is the same in both has the same value in both, whatever that is. For the others, a
    change is an old and a new value that differ, one of which the other version rules out. Two rules that read alike are still two rules."""
    r, F = random.Random(seed), Findings("amendments")
    reqs, cases = [], []
    head = HEAD + "".join(f'fact {k} "{k} is so" or "{k} is not so" : yes or no, ask "?".\n' for k in "pq") + 'fact n "the n" : count, ask "?".\n'
    for _ in range(n):
        u = Clauses(r, False)
        old = {"u": u, "r": u if r.random() < 0.5 else Clauses(r, False), "z": Clauses(r, True)}
        new = {k: v if r.random() < 0.6 else Clauses(r, k == "z") for k, v in old.items()}
        reqs.append(("check", {"text": head + "".join(v.code(k) for k, v in old.items()), "against": head + "".join(v.code(k) for k, v in new.items())}))
        cases.append((old, new))
    for (_, a), (old, new), rep in zip(reqs, cases, eagle(reqs)):
        rows = {x["name"]: x for x in rep.get("conclusions", [])}
        if len(rows) != 3:
            F.add("refused", reply=rep.get("error"), **a)
            continue
        both = [k for k in "ur" if old[k] is new[k]]
        more, less = set(), set()
        for p, q, m in itertools.product((0, 1), (0, 1), range(4)):
            e, sets = {"p": p, "q": q, "n": m}, []
            for version in (old, new):
                got = {}
                for x, y in itertools.product(version["u"].values(e), version["r"].values(e)):
                    here = {**e, "u": x, "r": y}
                    shared = tuple(here[k] for k in both)
                    got.setdefault(("u", ()), set()).add(x)
                    got.setdefault(("r", ()), set()).add(y)
                    got.setdefault(("z", shared), set()).update(version["z"].values(here))
                sets.append(got)
            for key in sets[0].keys() & sets[1].keys():
                A, B = sets[0][key] & SEEN, sets[1][key] & SEEN
                ways = {(b > a) for a in A for b in B if a != b and (a not in B or b not in A)}
                more |= {key[0]} if True in ways else set()
                less |= {key[0]} if False in ways else set()
        for name, x in rows.items():
            F.n["conclusions"] += 1
            here = {"name": name, "row": x, "law": a["text"], "against": a["against"]}
            if name in more | less and x["same"] or name in more and x.get("more") == "never" or name in less and x.get("less") == "never":
                F.add("WRONG: a change is denied", **here)
            elif old[name] is new[name] and not x["same"] and (name != "z" or len(both) == 2):
                F.add("WRONG: a rule that did not change is called changed", **here)
            elif not x["same"] and "not settled" in (x.get("more"), x.get("less")):
                F.n["not settled"] += 1
    return F


CAMPAIGNS = {"schedules": fuzz_schedules, "lists": fuzz_lists, "causes": fuzz_causes, "amendments": fuzz_amendments}

if __name__ == "__main__":
    which, n, seed = (sys.argv[1:] + ["all", "200", "1"][len(sys.argv) - 1:])[:3]
    ok = [f(int(n), int(seed)).report() for name, f in CAMPAIGNS.items() if which in (name, "all")]
    sys.exit(0 if all(ok) else 1)

#!/usr/bin/env python3
"""`rule` against brute force: random rules of a company, tested in every case by Eagle and on a grid of cases here.

A proof that a rule holds must not have a counterexample on the grid, a case that is shown must break the statement when the law is asked about it and
the formula is worked out here, and the worst case must be at least as bad as anything on the grid and really be reached."""
import json, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EAGLE = os.path.join(ROOT, ".lake/build/bin/eagle")
ok = bad = 0


def check(cond, what):
    global ok, bad
    if cond: ok += 1
    else: bad += 1; print("FAILED", what)


def lines(calls):
    r = subprocess.run([EAGLE, "lines"], input="".join(json.dumps(c) + "\n" for c in calls), capture_output=True, text=True, cwd=ROOT, timeout=600)
    out = [json.loads(l) for l in r.stdout.splitlines()]
    assert len(out) == len(calls), r.stderr[-400:]
    return out


# A formula is a pair: its text and a function of the case. Numbers are plain: hours, dollars.
def lit(q): return (str(q), lambda e: F(str(q)))
def fact(n): return (n, lambda e: e[n])
def add(a, b): return (f"({a[0]} + {b[0]})", lambda e: a[1](e) + b[1](e))
def sub(a, b): return (f"({a[0]} - {b[0]})", lambda e: a[1](e) - b[1](e))
def mul(q, a): return (f"{q} * {a[0]}", lambda e: F(str(q)) * a[1](e))
def low(a, b): return (f"min({a[0]}, {b[0]})", lambda e: min(a[1](e), b[1](e)))
def top(a, b): return (f"max({a[0]}, {b[0]})", lambda e: max(a[1](e), b[1](e)))
def when(a, op, b, x, y):
    f = {"<": lambda p, q: p < q, "<=": lambda p, q: p <= q, ">": lambda p, q: p > q, ">=": lambda p, q: p >= q}[op]
    return (f"when({a[0]} {op} {b[0]}, {x[0]}, {y[0]})", lambda e: x[1](e) if f(a[1](e), b[1](e)) else y[1](e))


def total(l):
    t = l[0]
    for x in l[1:]: t = add(t, x)
    return t


def cents(x): return F((x * 100 + F(1, 2)).__floor__(), 100)
def number(s): return F(str(s).replace("$", "").replace(",", "").split()[0]) if str(s) not in ("no", "yes") else str(s)


DAYS = [f"day_{k}" for k in range(1, 8)]


def overtime(rng):
    """A payroll formula for a California week, near the law or a little off."""
    rate = rng.choice([18, 20, 25.5, 30, 41.37])
    d = lambda k: fact(f"day_{k}")
    line, far, week = rng.choice([8, 8, 8, 9, 7.5]), rng.choice([12, 12, 11]), rng.choice([40, 40, 40, 38])
    daily = total([top(lit(0), sub(low(d(k), lit(far)), lit(line))) for k in range(1, 8)])
    beyond = total([top(lit(0), sub(d(k), lit(far))) for k in range(1, 8)])
    straight = total([low(d(k), lit(line)) for k in range(1, 8)])
    weekly = top(lit(0), sub(straight, lit(week)))
    kind = rng.randrange(4)
    if kind == 0: hours = total([straight, mul(1.5, daily), mul(2, beyond), mul(0.5, weekly)])
    elif kind == 1: hours = total([straight, mul(1.5, daily), mul(rng.choice([1.5, 2]), beyond)])
    elif kind == 2: hours = add(total([d(k) for k in range(1, 8)]), mul(0.5, top(daily, sub(total([d(k) for k in range(1, 8)]), lit(week)))))
    else: hours = add(total([d(k) for k in range(1, 8)]), when(d(1), ">", lit(line), mul(0.5, weekly), mul(0.5, daily)))
    free = rng.sample(DAYS, 2)
    facts = {k: rng.choice([0, 6, 8, 8, 9.5, 12, 13]) for k in DAYS if k not in free}
    hi = rng.choice([10, 12, 16])
    grid = [{**facts, free[0]: x, free[1]: y} for x in points(hi) for y in points(hi)]
    ours = (f"${rate} * ({hours[0]})", lambda e: F(str(rate)) * hours[1](e))
    return dict(law="ca_overtime", facts={**facts, "pay_rate": rate}, when=[f"{k} <= {hi}" for k in free], ours=ours, value="week_due", grid=grid, free=free)


def points(hi): return sorted({x for b in (0, 6, 7, 7.5, 8, 9, 10, 11, 12, hi) for x in (b, b - 0.5, b + 0.5) if 0 <= x <= hi})


def sick(rng):
    """How many hours of sick leave the company grants in San Francisco."""
    per, cap = rng.choice([30, 30, 40, 26]), rng.choice([72, 72, 48, 80])
    h = fact("city_worked")
    ours = (f"min({cap}, floor(city_worked / {per}))", lambda e: min(F(cap), F((e["city_worked"] / per).__floor__())))
    hi = rng.choice([1200, 2080, 4000])
    small = rng.random() < 0.4
    facts = {"fewer_than_ten": "yes" if small else "no", "sick_taken": 0, "sick_waived": "no"}
    return dict(law="sf_sick_leave", facts=facts, when=[f"city_worked <= {hi}"], ours=ours, value="city_balance", free=["city_worked"],
                grid=[{**facts, "city_worked": x} for x in sorted({*range(0, hi + 1, 30), *range(29, hi + 1, 390), *range(26, hi + 1, 260), hi})])


def crowd(rng):
    """What a portal lets an investor put in."""
    small, big = rng.choice([2500, 2500, 2000]), rng.choice([124000, 124000, 100000])
    line = rng.choice([124000, 124000, 107000])
    a, b = fact("cf_income"), fact("net_worth")
    pick = rng.choice([low, top])
    ours = when(low(a, b), "<", lit(line), top(lit(small), mul(0.05, top(a, b))), low(lit(big), mul(0.1, pick(a, b))))
    facts = {}
    ps = [0, 10000, 40000, 50000, 99999, 100000, 106999, 107000, 123999, 124000, 200000, 1000000, 1240000, 1300000]
    return dict(law="crowdfunding", facts={"cf_day": "2026-12-01", "net_worth": None}, when=["cf_income <= 2000000", "net_worth <= 2000000"], ours=ours, value="cf_limit", free=["cf_income", "net_worth"],
                grid=[{"cf_income": x, "net_worth": y} for x in ps for y in ps], extra={"cf_day": "2026-12-01"})


def ask(c, cases):
    """What the law gives in these cases, with `table`."""
    names = [k for k in cases[0]]
    same = {k: v for k, v in c["facts"].items() if k not in names and v is not None}
    j = lines([{"tool": "table", "args": {"law": c["law"], "rows": ",".join(names) + "\n" + "\n".join(",".join(str(e[k]) for k in names) for e in cases),
                                          "facts": same, "columns": {k: k for k in names}, "want": [c["value"]], "all": True}}])[0]
    if "error" in j: raise SystemExit(json.dumps(j)[:500])
    return [number(next(v["say"] for v in r["values"] if v["name"] == c["value"])) for r in j["cases"]]


def one(seed):
    rng = random.Random(seed)
    c = rng.choice([overtime, overtime, sick, crowd])(rng)
    money = c["law"] != "sf_sick_leave"
    op = rng.choice([">=", ">=", "<=", "="])
    facts = {k: v for k, v in c["facts"].items() if v is not None}
    r = lines([{"tool": "rule", "args": {"law": c["law"], "facts": facts, "rule": {"ours": c["ours"][0]}, "when": c["when"], "claim": f"ours {op} {c['value']}", "most": f"{c['value']} - ours"}}])[0]
    if "error" in r: return [(False, f"{seed}: {json.dumps(r)[:300]}")]
    law = ask(c, c["grid"])
    ours = [c["ours"][1]({k: F(str(v)) if str(v) not in ("yes", "no") else v for k, v in e.items()}) for e in c["grid"]]
    shown = [cents(x) if money else x for x in ours]
    test = {">=": lambda a, b: a >= b, "<=": lambda a, b: a <= b, "=": lambda a, b: a == b}[op]
    broken = [i for i, (a, b) in enumerate(zip(shown, law)) if not test(a, b)]
    out = []
    v = r["results"][0]
    if v["status"] == "holds": out.append((not broken, f"{seed}: said to hold, but {c['grid'][broken[0]] if broken else ''}"))
    elif v["status"] == "fails":
        e = {x["name"]: x["value"] for x in v["case"]["facts"]}
        out.append(again(c, e, v["case"], money, lambda a, b: not test(a, b), f"{seed}: the case shown"))
    else: out.append((None, f"{seed}: not settled"))
    m, worst = r["most"], max(b - a for a, b in zip(ours, law))
    if m["status"] == "exactly" or m["status"] == "at least":
        got = number(m["value"])
        if m["status"] == "exactly": out.append((got >= worst - F(2, 100), f"{seed}: the worst case is {m['value']}, but {float(worst)} is on the grid"))
        else: out.append((None, f"{seed}: worst case not proved"))
        e = {x["name"]: x["value"] for x in m["case"]["facts"]}
        out.append(again(c, e, m["case"], money, lambda a, b: abs((b - a) - got) <= F(1, 50), f"{seed}: the worst case shown"))
    else: out.append((False, f"{seed}: {m['status']}"))
    return out


def again(c, e, case, money, want, what):
    """Work the case out again: the law with `ask`, the formula here."""
    given = {k: v for k, v in c["facts"].items() if v is not None}
    facts = {**e, **given}
    r = lines([{"tool": "ask", "args": {"law": c["law"], "facts": facts, "want": [c["value"]]}}])[0]
    said = next(x["value"] for x in case["law"] if x["name"] == c["value"])
    answer = next((a for a in r.get("answers", []) if a["name"] == c["value"]), None)
    if answer is None: return (False, f"{what}: {json.dumps(r)[:300]}")
    b = number(said)
    env = {}
    for k, v in {**{k: str(x) for k, x in given.items()}, **{k: v for k, v in e.items() if k not in given}}.items(): env[k] = hours(v)
    for x in case["law"]:
        if x["name"] not in env: env[x["name"]] = hours(x["value"])
    a = c["ours"][1](env)
    same = answer["say"].endswith(" is " + said)
    return (same and want(cents(a) if money and "worst" not in what else a, b), f"{what} {e}: ours {float(a)}, law {said}, asked again {answer.get('say') or answer.get('value')}")


def hours(v):
    v = str(v)
    if v in ("yes", "no") or v[:4].isdigit() and v[4:5] == "-": return v
    if "minute" in v:
        w = v.replace(",", "").split(" ")
        return sum((F(n) / (60 if u.startswith("minute") else 1) for n, u in zip(w[::2], w[1::2])), F(0))
    return F(v.replace("$", "").replace(",", "").split(" ")[0])


def fixed():
    """What a rule may say, and what it may not."""
    def r(**a): return lines([{"tool": "rule", "args": a}])[0]
    j = r(law="ca_overtime", rule={"b": "a * 2", "a": "day_1 + 1"}, facts={"pay_rate": 20}, when=["day_1 <= 5"], claim="b <= 12")
    check(j.get("results", [{}])[0].get("status") == "holds", f"names in any order: {j}")
    for what, a, word in [("a circle", dict(rule={"a": "b + 1", "b": "a + 1"}, claim="a > 0"), "circle"), ("a conclusion of the law", dict(rule={"week_due": "8"}, claim="day_1 > 0"), "works out"), ("no duty", dict(claim="not day_1 broken"), "pay_overtime"),
                          ("an unknown name", dict(rule={"a": "dayy_1 + 1"}, claim="a > 0"), "nothing called"), ("no claim", dict(rule={"a": "day_1"}), "claim"),
                          ("impossible conditions", dict(when=["day_1 > 5", "day_1 < 4"], claim="day_1 > 0"), "no case"), ("money and hours", dict(claim="pay_rate > day_1 + pay_rate"), "do not go together"), ("a rate without $", dict(rule={"a": "30 * day_1"}, claim="a >= week_due"), "with $")]:
        j = r(law="ca_overtime", **a)
        check("error" in j and word in json.dumps(j["error"]), f"{what}: {json.dumps(j)[:300]}")
    j = r(law="ca_workday", rule={"second": "when(worked > 12, yes, no)"}, when=["meal_1 = yes", "meal_1_waived = no", "meal_2 = second", "meal_2_waived = when(worked > 10 and worked <= 12, yes, no)", "worked <= 16"], claim="meal_premium = 0")
    check(j.get("results", [{}])[0].get("status") == "holds", f"yes or no in a rule: {j}")
    j = r(law="ca_workday", rule={"meal_1": "worked > 5", "meal_2": "when(worked > 12, 1, 0)", "meal_2_waived": "worked > 10 and worked <= 12", "meal_1_waived": "no"}, when=["worked <= 16"], claim=["meal_premium = 0"])
    check(j.get("results", [{}])[0].get("status") == "holds", f"facts that the rule decides: {j}")
    for per, n, most in (("month", 90, 4), ("month", 30, 3), ("quarter", 90, 2), ("year", 365, 2), ("week", 7, 2), ("week", 8, 2), ("week", 9, 3), ("year", '"12 months"', 2), ("month", '"12 months"', 13)):
        j = r(law="warn", claim=f"periods({per}, {n}) = {most}")
        check(j.get("results", [{}])[0].get("status") == "holds", f"periods({per}, {n}): {json.dumps(j)[:200]}")
    j = r(law="warn", facts={"site_staff": 180}, when=["losses_90 <= 40"], claim="not give_notice broken")
    check(any("4 months" in n for n in j.get("notes", [])), f"a stretch of 90 days is not a calendar month: {json.dumps(j)[:300]}")
    j = r(law="warn", facts={"site_staff": 180}, when=["losses_90 <= 160"], claim="not give_notice broken", most="losses_90")
    check(j["results"][0]["status"] == "fails" and j["most"]["value"] == "160", f"a duty that can be broken: {json.dumps(j)[:300]}")
    j = r(law="ca_overtime", facts={"pay_rate": 30}, when=["day_7 = 0"], most="week_due", rule={})
    check(j["most"]["status"] == "exactly", f"a day has an end: {json.dumps(j)[:300]}")
    # a quantity that the law does not know: the months begun of a bonus that is forgiven month by month
    bonus = dict(law="ca_stay_or_pay", facts={"made_on": "2027-01-04", "pay_on_leaving": True, "kind": "a bonus that is not tied to performance", "separate_paper": True, "lawyer_days": 10, "charges_interest": False, "retention": 24,
                 "received": 24000, "may_defer": True, "even_if_dismissed": True, "left_by_choice": False}, when=["months_begun >= 1", "months_begun <= 24"])
    j = r(**bonus, rule={"demanded": "$1000 * max(0, 24 - months_begun)", "served": "months_begun - 1"}, claim=["not clause_void"], most="demanded")
    check(j.get("results", [{}])[0].get("status") == "fails" and j["most"]["value"] == "$23,000", f"months begun: {json.dumps(j)[:300]}")
    j = r(law="ca_overtime", rule={"a": "$20 * dayy_1"}, when=["dayy_1 >= 0"], claim="a >= week_due")
    check("did you mean day_1" in json.dumps(j.get("error")), f"a slip is not a quantity of one's own: {json.dumps(j)[:300]}")
    # two dates of which only the distance matters: 5/7 of the calendar days, for a penalty that counts all of them
    late = dict(law="final_pay", facts={"dismissed": True, "wilful": True, "cut_short": False, "daily_wage": "$240"}, when=["paid_on >= ended", "paid_on - ended <= 60"])
    j = r(**late, rule={"ours": "daily_wage * min(5/7 * (paid_on - ended), 30)"}, claim=["ours >= penalty"], most="penalty - ours")
    check(j["results"][0]["status"] == "fails" and (j["most"]["status"], j["most"]["value"]) == ("exactly", "$2,057.14"), f"business days for calendar days: {json.dumps(j)[:300]}")
    j = r(**late, rule={"ours": "daily_wage * min(paid_on - ended, 30)"}, claim=["ours = penalty"])
    check(j["results"][0]["status"] == "holds", f"the right count of days: {json.dumps(j)[:300]}")
    j = r(law="iso", rule={"cap": "50% * $200,000"}, facts={"called_iso": True, "is_employee": True}, when=["this_value <= cap", "earlier_value = 0% * $1"], most="this_value")
    check(j["most"]["value"] == "$100,000", f"a percentage in a rule: {json.dumps(j)[:300]}")
    j = r(law="crowdfunding", facts={"cf_day": "2026-12-01"}, most="cf_income")
    check(j["most"]["status"] == "no limit", f"no limit: {json.dumps(j)[:300]}")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 120
    fixed()
    open_ = []
    with ThreadPoolExecutor(6) as pool:
        for res in pool.map(one, range(n)):
            for good, what in res:
                if good is None: open_.append(what)
                else: check(good, what)
    print(f"{ok} checks passed, {bad} failed; {len(open_)} not settled or not proved" + (": " + "; ".join(open_[:6]) if open_ else ""))
    if len(open_) > n // 10: print("FAILED too many cases are not settled")
    return 1 if bad or len(open_) > n // 10 else 0


if __name__ == "__main__": sys.exit(main())

#!/usr/bin/env python3
"""Everything that can go wrong and is not already a theorem.

    lake build && python3 tests/run.py [situations per law]

- The rules, written a second time by hand in Python from the statutes, against the engine: all facts known, and with facts
  missing (the engine's range must then hold the right answer).
- The calendar against Python's.
- Every law: both written forms read back, each quote is in its source, the checks find what we know is there.
- A report is accepted by Lean's kernel, and a report that was tampered with is refused.
- The proofs rest on Lean's three standard axioms only.
- The server for agents answers over the protocol, and its replies to mistakes say what to do.
"""

import calendar, datetime, json, os, random, re, subprocess, sys, tempfile, threading
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
EACH = int(sys.argv[1]) if len(sys.argv) > 1 else 150
failed = []

# The parts below run at the same time. Each has its own random numbers and collects what it prints; the number of programs
# that run at once is limited to the number of processors.
CPUS = max(2, (os.cpu_count() or 4) - 2)
turn = threading.Semaphore(CPUS)
part = threading.local()


class R_:
    """Random numbers of the part that asks."""

    def __getattr__(self, name):
        return getattr(part.random, name)


R = R_()


def say(line):
    part.out.append(line)


def run(*args, stdin=None):
    with turn:
        return subprocess.run([BIN, *args], cwd=HOME, input=stdin, capture_output=True, text=True)


def lines(requests):
    """The replies to requests, which are spread over a few programs."""
    n = min(4, max(1, len(requests) // 25))
    size = -(-len(requests) // n)
    chunks = [requests[i : i + size] for i in range(0, len(requests), size)]

    def one(chunk):
        r = run("lines", stdin="".join(json.dumps(r) + "\n" for r in chunk))
        out = r.stdout.strip().split("\n")
        assert len(out) == len(chunk), f"{len(chunk)} requests, {len(out)} replies {r.stderr[:300]}"
        return [json.loads(l) for l in out]

    with ThreadPoolExecutor(n) as pool:
        return [x for xs in pool.map(one, chunks) for x in xs]


def test(name, ok, detail=""):
    say(("ok    " if ok else "FAILED") + "  " + name + (f": {detail}" if detail else ""))
    if not ok:
        failed.append(name)


# ---------------------------------------------------------------- the rules, a second time

EPOCH = datetime.date(1970, 1, 1)


def plus_months(d, m):
    y, m0 = divmod(d.year * 12 + d.month - 1 + m, 12)
    return datetime.date(y, m0 + 1, min(d.day, calendar.monthrange(y, m0 + 1)[1]))


def months(a, b):
    m = (b.year - a.year) * 12 + b.month - a.month + 1
    while plus_months(a, m) > b:
        m -= 1
    return m


def nearest(a, q):
    return (2 * a + q) // (2 * q)


def esa(f):
    service = months(f["start"], f["last_day"])
    excluded = f["fixed_term"] or f["misconduct"] or (f["impossible"] and not f["illness"]) or f["refused_other_work"] or f["construction"]
    mass = f["terminated"] >= 50 and not (f["terminated"] * 10 <= f["staff"] and not f["part_closed"])
    if excluded or service < 3:
        weeks = 0
    elif mass:
        weeks = 8 if f["terminated"] < 200 else 12 if f["terminated"] < 500 else 16
    else:
        weeks = 1 if service < 12 else 2 if service < 36 else min(8, service // 12)
    missing = max(weeks * 7 - f["notice_given"], 0)
    large = f["wages_four_weeks"] * 13 >= 250000000 or max(f["wages_last_year"], f["wages_year_before"]) >= 250000000
    due = service >= 60 and ((f["part_closed"] and f["severed_in_closure"] >= 50) or large)
    due = due and not (f["misconduct"] or (f["impossible"] and not f["illness"]) or f["refused_other_work"] or f["construction"])
    counted = months(f["start"], f["last_day"] + datetime.timedelta(days=missing))
    severance = min(nearest(f["weekly_wage"] * counted, 12), 26 * f["weekly_wage"]) if due else 0
    return {"service": service, "notice": weeks * 7, "termination_pay": nearest(f["weekly_wage"] * missing, 7), "severance_due": int(due), "severance_pay": severance}


def ends(values):
    """What a court can still decide between: the least and the most."""
    return min(values), max(values)


CIRCUITS = ["Delaware, New Jersey or Pennsylvania", "Louisiana, Mississippi or Texas", "Kentucky, Michigan, Ohio or Tennessee",
            "Arkansas, Iowa, Minnesota, Missouri, Nebraska, North Dakota or South Dakota",
            "Alaska, Arizona, California, Hawaii, Idaho, Montana, Nevada, Oregon or Washington", "Colorado, Kansas, New Mexico, Oklahoma, Utah or Wyoming", "another State"]


def warn(f):
    covered = f["workforce"] >= 100 or f["aggregate_hours"]
    rounds = f["losses_90"] if not f["separate_causes"] else 0
    closing = f["shutdown"] and (f["losses_30"] >= 50 or rounds >= 50)
    layoff = not closing and any(n >= 500 or (n >= 50 and 100 * n >= 33 * f["site_staff"]) for n in (f["losses_30"], rounds))
    days = 60 if covered and (closing or layoff) else 0
    if days and f["unforeseeable"] and f["notice_practicable"]:
        days = min(f["notice_days"], 60)
    # two questions for a court: does a natural disaster leave a duty to give what notice is practicable, and does back pay count
    # calendar days or working days?
    ways = {days} if not f["natural_disaster"] else {0} if f["notice_practicable"] else {0, days}
    missing = {max(d - f["notice_days"], 0) for d in ways}
    half = [min(2 * m, f["days_employed"]) for m in missing]
    # 5 F.3d 39 counts calendar days; five other courts of appeals count working days; elsewhere it is open
    third, open_ = f["site_state"].startswith("Delaware"), f["site_state"] == "another State"
    pay = [nearest(f["daily_pay"] * h, 2) for m in half for h in ([m] if third or open_ else []) + ([] if third else [min(m, 2 * f["workdays"])])]
    # how many more can go: from which number on notice is due, 20 CFR 639.5(a)(1)(ii), and nobody is let go who is not there
    counted = f["losses_30"] if f["separate_causes"] else f["losses_90"]
    trigger = 50 if f["shutdown"] else next(n for n in range(50, 501) if n == 500 or 100 * n >= 33 * f["site_staff"])
    left = min(trigger - 1, f["site_staff"]) if covered else f["site_staff"]
    return {"notice_required": ends(ways), "violation_days": ends(missing), "back_pay": ends(pay), "losses_counted": counted, "losses_trigger": trigger,
            **({"pay_from": (f["own_last_day"] - EPOCH).days + 1, "pay_until": (f["own_last_day"] - EPOCH).days + min(half) // 2} if len(half) == 1 and min(missing) > 0 else {}),
            "losses_left": max(left - counted, 0), "first_end_day": (f["notice_given_on"] - EPOCH).days + 60, "last_notice_day": (f["first_loss_on"] - EPOCH).days - 60,
            "civil_penalty": ends([0 if f["paid_in_time"] else 50000 * m for m in missing])}


def nj_warn(f):
    on = f["place_years"] > 36 and (f["lost_30"] >= 50 or (f["lost_90"] > 50 and not f["separate_causes"])) and not (f["disaster"] and not f["transfer"])
    needed = 90 if on and f["workforce"] >= 100 else 0
    years = months(f["started"], f["ended"]) // 12
    pay = f["weekly_pay"] * (years + (4 if f["notice_days"] < needed else 0)) if on else 0
    # if only groups added together reach the number, a court has to say whether severance pay is due at all
    pays = {pay} if f["lost_30"] >= 50 else {0, pay}
    # one more at a time, all of them in the same 30 days, until the law applies or nobody is left (without an emergency)
    more = 0
    while f["lost_90"] + more < f["workforce"] and not (f["place_years"] > 36 and (f["lost_30"] + more + 1 >= 50 or (f["lost_90"] + more + 1 > 50 and not f["separate_causes"]))):
        more += 1
    return {"triggered": int(on), "notice_required": needed, "severance_owed": ends([max(p, f["other_severance"]) for p in pays]), "losses_left": more,
            "first_end_day": (f["notice_given_on"] - EPOCH).days + 90, "last_notice_day": (f["first_loss_on"] - EPOCH).days - 90}


def final_pay(f):
    due = f["ended"] if f["dismissed"] or f["quit_notice"] >= 3 else f["ended"] + datetime.timedelta(days=3)
    late = max((f["paid_on"] - due).days, 0)
    # the penalty runs until the wages are paid or the person sues for them or refuses them, for 30 days at most
    runs = min(late, max((f["stopped"] - due).days, 0)) if f["cut_short"] else late
    return {"penalty_days": min(runs, 30) if f["wilful"] else 0, "penalty_ends": (due + datetime.timedelta(days=30) - datetime.date(1970, 1, 1)).days, "days_late": late, "penalty": f["daily_wage"] * min(runs, 30) if f["wilful"] else 0}


def past_cases():
    text = open(os.path.join(HOME, "law/ca-on/reasonable-notice.law")).read()
    rows = re.findall(r"past \w+: (\d+) months, (\d+) years, (yes|no), (yes|no); gives (\d+) months", text)
    return [((int(a), int(b), int(c == "yes"), int(d == "yes")), int(o)) for a, b, c, d, o in rows]


def court_notice(here):
    """Like cases alike: the highest floor and the lowest ceiling, leaving out cases that contradict each other here."""
    le = lambda a, b: all(x <= y for x, y in zip(a, b))
    floors = [(v, o) for v, o in past_cases() if le(v, here)]
    ceilings = [(v, o) for v, o in past_cases() if le(here, v)]
    lo = [o for _, o in floors if not any(c < o for _, c in ceilings)]
    hi = [o for _, o in ceilings if not any(g > o for _, g in floors)]
    return max(lo, default=0), min(hi, default=None)


# ---------------------------------------------------------------- situations

yn = lambda: R.random() < 0.3
near = lambda *xs: lambda: max(0, R.choice(xs) + R.choice([-1, 0, 0, 1])) if R.random() < 0.6 else R.randrange(0, 700)
cents = lambda *xs: lambda: max(0, R.choice(xs) + R.choice([-1, 0, 1])) if xs and R.random() < 0.6 else R.randrange(0, 30000000)
day = lambda: datetime.date(2000, 1, 1) + datetime.timedelta(days=R.randrange(9800))

# The pay for a day under the WARN Act stays below $20,000: for far higher pay the program can say that a court's choice has no upper
# limit, which is too wide and not wrong.
LAWS = {
    "esa": (esa, dict(start=day, last_day=day, weekly_wage=cents(), notice_given=lambda: 7 * R.randrange(0, 18), terminated=near(1, 50, 200, 500), staff=near(100, 500, 2000), part_closed=yn, severed_in_closure=near(0, 50), wages_four_weeks=cents(19230770), wages_last_year=cents(250000000), wages_year_before=cents(250000000), misconduct=yn, refused_other_work=yn, impossible=yn, illness=yn, fixed_term=yn, construction=yn)),
    "warn": (warn, dict(workforce=near(100), aggregate_hours=yn, site_staff=near(150, 152, 1000, 1515), losses_30=near(0, 49, 50, 500), losses_90=near(50, 55, 500), shutdown=yn, separate_causes=yn, natural_disaster=yn, unforeseeable=yn, notice_practicable=yn, notice_days=near(0, 60), daily_pay=lambda: R.randrange(0, 2000000), days_employed=near(30, 100, 1000), workdays=near(0, 10, 43, 60), own_last_day=day, site_state=lambda: R.choice(CIRCUITS), notice_given_on=day, first_loss_on=day, paid_in_time=yn)),
    "nj_warn": (nj_warn, dict(workforce=near(100), place_years=near(36, 90), lost_30=near(50), lost_90=near(50, 60), disaster=yn, transfer=yn, separate_causes=yn, notice_days=near(0, 90), started=day, ended=lambda: max(day(), datetime.date(2023, 4, 10) + datetime.timedelta(days=R.randrange(900))), weekly_pay=cents(), other_severance=cents(0), notice_given_on=day, first_loss_on=day)),
    "final_pay": (final_pay, dict(dismissed=yn, ended=day, quit_notice=near(0, 3), paid_on=day, wilful=lambda: R.random() < 0.6, cut_short=yn, stopped=day, daily_wage=cents())),
}
MONEY = {"weekly_wage", "wages_four_weeks", "wages_last_year", "wages_year_before", "daily_pay", "weekly_pay", "other_severance", "daily_wage"}
WEEKS = {"notice_given"}


def possible(law, f):
    return {
        "esa": lambda: f["start"] <= f["last_day"] and (f["part_closed"] or f["severed_in_closure"] == 0),
        "warn": lambda: f["losses_30"] <= f["losses_90"] <= f["site_staff"] <= max(f["workforce"], f["site_staff"]) and f["site_staff"] <= f["workforce"],
        "nj_warn": lambda: f["lost_30"] <= f["lost_90"] <= f["workforce"] and f["started"] <= f["ended"],
        "final_pay": lambda: f["ended"] <= f["paid_on"] and not (f["cut_short"] and f["stopped"] > f["paid_on"]),
    }[law]()


def written(k, v):
    if isinstance(v, bool):
        return v
    if isinstance(v, datetime.date):
        return v.isoformat()
    if k in MONEY:
        return f"${v // 100:,}.{v % 100:02d}"
    return f"{v // 7} weeks" if k in WEEKS else (f"{v} months" if k == "place_years" else str(v))


def situation(law):
    _, make = LAWS[law]
    while True:
        f = {k: g() for k, g in make.items()}
        if law == "esa" and not f["part_closed"]:
            f["severed_in_closure"] = 0
        if law == "final_pay" and R.random() < 0.7:
            f["paid_on"] = f["ended"] + datetime.timedelta(days=R.randrange(45))
            f["stopped"] = f["ended"] + datetime.timedelta(days=R.randrange(-3, 45))
        if possible(law, f):
            return f


def second_time(law):
    rule = LAWS[law][0]
    fs = [situation(law) for _ in range(EACH)]
    want = [{k: v if isinstance(v, tuple) else (v, v) for k, v in rule(f).items()} for f in fs]  # the least and the most
    asked = lambda f, w: {"tool": "ask", "args": {"law": law, "facts": {k: written(k, f[k]) if k in f else None for k in LAWS[law][1]}, "want": list(w), "why": False}}
    bad, n = [], 0
    for f, w, r in zip(fs, want, lines([asked(f, w) for f, w in zip(fs, want)])):
        for a in r.get("answers", [{"name": "error", "range": r}]):
            n += 1
            if a["name"] == "error" or a["range"] != list(w[a["name"]]):
                bad.append((a["name"], w.get(a["name"]), a.get("range"), {k: written(k, v) for k, v in f.items()}))
    test(f"{law}: the same as the rules in Python", not bad, f"{n} answers" if not bad else str(bad[0]))
    # with facts missing
    some = [{k: v for k, v in f.items() if R.random() < 0.6} for f in fs]
    bad, settled = [], 0
    for w, s, r in zip(want, some, lines([asked(s, w) for s, w in zip(some, want)])):
        for a in r.get("answers", [{"name": "error", "range": [0, 0]}]):
            if a["name"] == "error":
                bad.append((r, s))
                continue
            (lo, hi), (x, y) = a["range"], w[a["name"]]
            settled += lo == hi and lo is not None
            if (lo is not None and x < lo) or (hi is not None and y > hi):
                bad.append((a["name"], (x, y), a["range"], {k: written(k, v) for k, v in s.items()}))
    test(f"{law}: with facts missing, the right answer is never ruled out", not bad, f"{settled} of {n} settled all the same" if not bad else str(bad[0]))


def precedents():
    heres = [(R.randrange(0, 480), R.randrange(18, 70), int(R.random() < 0.6), int(R.random() < 0.15)) for _ in range(2 * EACH)]
    first = datetime.date(1980, 5, 1)
    reqs = [{"tool": "ask", "args": {"law": "reasonable_notice", "facts": {"start": first.isoformat(), "last_day": plus_months(first, h[0]).isoformat(), "age": h[1], "senior": bool(h[2]), "exceptional": bool(h[3])}, "want": ["court_notice"], "why": False}} for h in heres]
    bad = [(h, list(court_notice(h)), r["answers"][0]["range"]) for h, r in zip(heres, lines(reqs)) if r["answers"][0]["range"] != list(court_notice(h))]
    test("reasonable_notice: floors and ceilings of past cases, against a search through all of them", not bad, f"{len(heres)} situations" if not bad else str(bad[0]))
    # each case decides itself, unless another contradicts it
    ps = past_cases()
    off = [p for p in ps if not (court_notice(p[0])[0] <= p[1] and (court_notice(p[0])[1] is None or p[1] <= court_notice(p[0])[1]))]
    say(f"        {len(ps)} past cases; {len(ps) - len(off)} fit the limits that the others set for them")


def the_calendar():
    pairs = []
    for _ in range(4 * EACH):
        a = datetime.date(R.randrange(1900, 2090), R.choice([1, 2, 3, 12, R.randrange(1, 13)]), 1) + datetime.timedelta(days=R.choice([0, 27, 28, 29, 30, R.randrange(31)]))
        pairs.append((a, a + datetime.timedelta(days=R.choice([0, 1, 28, 29, 30, 31, 365, 366, 1461, R.randrange(20000)]))))
    got = lines([{"tool": "ask", "args": {"law": "esa", "facts": {"start": a.isoformat(), "last_day": b.isoformat()}, "want": ["service"], "why": False}} for a, b in pairs])
    bad = [(a, b, months(a, b), r["answers"][0]["range"]) for (a, b), r in zip(pairs, got) if r["answers"][0]["range"] != [months(a, b)] * 2]
    test("completed months between two days, against Python's calendar", not bad, f"{len(pairs)} pairs" if not bad else str(bad[0]))


# ---------------------------------------------------------------- the laws

def expected(law):
    """What is known to be wrong with a law, one finding on each line of tests/expect/<law>.txt: `gap`, `cases disagree`,
    or `false` and the name of the claim. A line may end with a comment after `#`."""
    p = os.path.join(HOME, "tests/expect", law + ".txt")
    rows = [l.split("#")[0].strip() for l in open(p)] if os.path.exists(p) else []
    return sorted(r for r in rows if r and not r.startswith("false ")), sorted(r[6:] for r in rows if r.startswith("false "))


def the_laws():
    ids = [l["id"] for l in lines([{"tool": "laws", "args": {}}])[0]["laws"]]
    for law, c, r in zip(ids, lines([{"tool": "compile", "args": {"text": open(p).read()}} for p in files(ids)]), lines([{"tool": "check", "args": {"law": l}} for l in ids])):
        ok = c.get("ok") is True and not c.get("quotes")
        # reading what was written gives the same text again, in both forms
        again = lines([{"tool": "compile", "args": {"text": c[k]}} for k in ("code", "prose")]) if ok else []
        ok = ok and all(a.get("code") == c["code"] and a.get("prose") == c["prose"] for a in again)
        test(f"{law}: code and prose are read back as the same law, and every quote is in its source", ok, "" if ok else json.dumps(c)[:300])
        kinds = sorted(f["kind"] for f in r["findings"])
        wrong = sorted(x["id"] for x in r["claims"] if x["status"] != "proved")
        ok = (kinds, wrong) == expected(law)
        test(f"{law}: the checks find what is known to be there", ok, "" if ok else f"{kinds} {wrong}")


def an_edit_in_prose():
    """What `compile` gives out has ordinary spaces, so this also tests that terms are found again."""
    prose = lines([{"tool": "compile", "args": {"text": open(os.path.join(HOME, "law/us/warn.law")).read()}}])[0]["prose"]
    old = "the number of employees of the business, without part-time employees is at least 100."
    assert old in prose, prose[2000:5000]
    r = lines([{"tool": "compile", "args": {"text": prose.replace(old, old.replace("100", "75"))}}])[0]
    test("a number changed in the prose is changed in the code", "yes if workforce >= 75." in r.get("code", "") and "workforce >= 100." not in r["code"], "" if "code" in r else str(r))
    q = lines([{"tool": "compile", "args": {"text": prose.replace("100 or more employees, excluding part-time", "75 or more employees, excluding part-time")}}])[0]
    test("a quote that is not in the official text is reported", [x["kind"] for x in q.get("quotes", [])] == ["quote not found"], q["quotes"][0]["say"] if q.get("quotes") else str(q)[:200])


def files(ids):
    found = {}
    for root, _, names in os.walk(os.path.join(HOME, "law")):
        for n in names:
            p = os.path.join(root, n)
            found[re.search(r"^law (\w+)", open(p).read(), re.M).group(1)] = p
    return [found[i] for i in ids]


def the_guide():
    text = open(os.path.join(HOME, "docs/LANGUAGE.md")).read()
    demo = re.search(r"```\n(law .*?)```", text, re.S).group(1)
    r = lines([{"tool": "compile", "args": {"text": demo}}, {"tool": "check", "args": {"text": demo}}])
    ok = r[0].get("ok") is True and not r[0].get("quotes") and not r[1]["findings"] and all(c["status"] == "proved" for c in r[1]["claims"])
    test("the example in the guide compiles, its quotes are real and its claim is proved", ok, "" if ok else str(r)[:400])


def plans_and_changes():
    t = run("path", "warn", "examples/layoffs.json").stdout
    test("a plan of three rounds: the day the rule breaks, and the day from which it is safe", "BREACH on 2027-03-29" in t and ("2027-04-11" in t or "April 11, 2027" in t), t.split("\n")[0])
    t = run("check", "esa", "--against", "examples/severance-from-three-years.law", "--json").stdout
    new = json.loads(t)["conclusions"]
    changed = sorted(c["name"] for c in new if not c["same"])
    test("an amendment: which conclusions change, and that none can fall", all((c["more"], c["less"]) == ("yes", "never") for c in new if not c["same"]) and changed == ["pay_severance", "severance_due", "severance_formula", "severance_pay"], ", ".join(changed))
    t = run("check", "warn", "--against", "examples/warn-from-75-employees.law", "--json").stdout
    new = {c["name"]: c for c in json.loads(t)["conclusions"]}
    test("an amendment of the WARN Act: more employers owe notice, and none stops owing it", all((new[n]["more"], new[n]["less"]) == ("yes", "never") for n in ("covered", "give_notice")) and all(new[n]["same"] for n in ("closing", "mass_layoff")))


# ---------------------------------------------------------------- reports, axioms, agents

def reports():
    with tempfile.TemporaryDirectory() as d:
        r = run("report", "warn", "workforce=640", "aggregate_hours=yes", "site_staff=150", "losses_30=12", "losses_90=55", "shutdown=no", "separate_causes=no", "natural_disaster=no", "unforeseeable=no", "notice_days=0", "give_notice", "--question", "Is this layoff illegal?", "--to", d)
        test("a report is accepted by Lean's kernel", r.returncode == 0 and "Lean's kernel checked them" in r.stdout, r.stdout.strip().split("\n")[-1])
        p = os.path.join(d, "report.json")
        test("the report is verified", run("verify", p).stdout.startswith("VERIFIED"))
        data = open(p).read()
        assert '"55"' in data
        open(p, "w").write(data.replace('"55"', '"45"', 1))
        test("a copy with one fact changed is refused", run("verify", p).stdout.startswith("NOT VERIFIED"))


def axioms():
    allowed = {"propext", "Classical.choice", "Quot.sound"}
    with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False) as f:
        f.write('''import Lean.Elab.Command
import Eagle
open Lean Elab Command in
run_cmd do
  let env ← getEnv
  let mut n : Nat := 0
  let mut used : NameSet := {}
  for (c, i) in env.constants.map₁.toList do
    if (`Eagle).isPrefixOf c && !c.isInternal then
      if let .thmInfo _ := i then
        n := n + 1
        for a in ← liftCoreM (collectAxioms c) do used := used.insert a
  logInfo m!"THEOREMS {toString n} AXIOMS {used.toList}"
''')
    out = subprocess.run(["lake", "env", "lean", f.name], cwd=HOME, capture_output=True, text=True)
    os.unlink(f.name)
    m = re.search(r"THEOREMS (\d+) AXIOMS \[(.*?)\]", out.stdout, re.S)
    used = {a.strip() for a in m.group(2).split(",") if a.strip()} if m else set()
    test("the theorems rest on Lean's standard axioms only", bool(m) and used <= allowed, f"{m.group(1)} theorems; {', '.join(sorted(used))}" if m else (out.stdout + out.stderr)[:400])


def agents():
    msgs = [
        {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "1"}}},
        {"jsonrpc": "2.0", "method": "notifications/initialized"},
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"},
        {"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {"name": "ask", "arguments": {"law": "esa", "facts": {"weekly_wagge": 1200}}}},
        {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "ask", "arguments": {"law": "warn", "facts": {"workforce": 60, "aggregate_hours": False}, "want": ["give_notice"]}}},
        {"jsonrpc": "2.0", "id": 5, "method": "nonsense"},
    ]
    out = [json.loads(l) for l in run("mcp", stdin="".join(json.dumps(m) + "\n" for m in msgs)).stdout.strip().split("\n")]
    test("the server answers each request once, and no notification", [m["id"] for m in out] == [1, 2, 3, 4, 5])
    tools = out[1]["result"]["tools"]
    test("it offers its tools", len(tools) == 9 and all(t["inputSchema"]["type"] == "object" for t in tools), f"{len(json.dumps(tools))} characters")
    wrong = out[2]["result"]
    test("a wrong name for a fact is an error that names the right one", wrong["isError"] and "weekly_wage" in wrong["content"][0]["text"], wrong["content"][0]["text"].split("\n")[0])
    small = out[3]["result"]["content"][0]["text"]
    test("two facts settle that a small employer owes no notice", small.startswith("SETTLED"), small.split("\n")[0])
    test("an unknown method is refused", "error" in out[4])


def another(name):
    """Every other test in this folder is a program of its own that fails with a non-zero exit code."""
    with turn:
        r = subprocess.run([sys.executable, os.path.join(HOME, "tests", name)], cwd=HOME, capture_output=True, text=True)
    test(name, r.returncode == 0, (r.stdout.strip().split("\n") or [""])[-1] if r.returncode == 0 else (r.stdout + r.stderr)[-1500:])


def do(job):
    f, *args = job
    part.random, part.out = random.Random(repr(args) + f.__name__), []
    try:
        f(*args)
    except Exception as e:
        test(f"{f.__name__} {args}", False, repr(e)[:1500])
    return part.out


if __name__ == "__main__":
    jobs = [(second_time, law) for law in LAWS] + [(f,) for f in (precedents, the_calendar, the_laws, an_edit_in_prose, the_guide, plans_and_changes, reports, axioms, agents)]
    jobs += [(another, n) for n in sorted(os.listdir(os.path.join(HOME, "tests"))) if n.endswith("_test.py")]
    with ThreadPoolExecutor(len(jobs)) as pool:
        for out in pool.map(do, jobs):
            print("\n".join(out), flush=True)
    print(f"\n{len(failed)} failed" if failed else "\nall passed")
    sys.exit(1 if failed else 0)

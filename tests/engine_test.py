#!/usr/bin/env python3
"""The engine: what it does beyond the laws that come with it. Run on its own or by tests/run.py."""

import datetime, json, os, random, re, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
failed, count = [], 0


def test(name, ok, detail=""):
    global count
    count += 1
    if not ok:
        failed.append(name)
        print("FAILED  " + name + (f": {str(detail)[:1200]}" if detail != "" else ""))


def eagle(*args, home=HOME, cwd=HOME, env=None, stdin=None):
    e = {**os.environ, **(env or {})}
    e.pop("EAGLE_HOME", None)
    if home:
        e["EAGLE_HOME"] = home
    return subprocess.run([BIN, *args], cwd=cwd, env=e, input=stdin, capture_output=True, text=True)


def calls(*requests, home=HOME):
    out = eagle("lines", home=home, stdin="".join(json.dumps({"tool": t, "args": a}) + "\n" for t, a in requests)).stdout
    return [json.loads(l) for l in out.strip().split("\n")]


def ask(law, facts, **more):
    return calls(("ask", {"law": law, "facts": facts, **more}))[0]


# ---------------------------------------------------------------- finding and loading laws

def loading():
    with tempfile.TemporaryDirectory() as d:
        shutil.copytree(os.path.join(HOME, "law"), os.path.join(d, "law"))
        os.symlink(os.path.join(HOME, "sources"), os.path.join(d, "sources"))
        # a file that cannot be read stops nobody who does not need it, and says where it is wrong to those who do
        open(os.path.join(d, "law/us/zoning.law"), "w").write('law zoning "Zoning" of "Texas".\n\nfact lot "the lot" : count, ask "How large?".\nfact broken.\n')
        a, b = calls(("ask", {"law": "warn", "facts": {"workforce": 60, "aggregate_hours": False}, "want": ["give_notice"]}), ("ask", {"law": "zoning", "facts": {}}), home=d)
        test("a broken file does not stop a question about another law", a["answers"][0]["status"] == "settled", a)
        test("a broken file says its line and column", b.get("line") == 4 and b.get("column", 0) > 1 and "zoning.law:4" in b["error"], b)
        # a law that is saved while the server runs is seen
        p = subprocess.Popen([BIN, "lines"], env={**os.environ, "EAGLE_HOME": d}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)

        def one(t, a):
            p.stdin.write(json.dumps({"tool": t, "args": a}) + "\n")
            p.stdin.flush()
            return json.loads(p.stdout.readline())

        q = ("ask", {"law": "warn", "facts": {"workforce": 90, "aggregate_hours": False}, "want": ["give_notice"]})
        before = one(*q)["answers"][0]["status"]
        f = os.path.join(d, "law/us/warn.law")
        text = open(f).read()
        open(f, "w").write(text.replace("yes if workforce >= 100.", "yes if workforce >= 80."))
        after = one(*q)["answers"][0]["status"]
        p.stdin.close()
        p.wait()
        test("a law that is changed while the server runs is read again", (before, after) == ("settled", "open"), (before, after))
        r = eagle("ask", "zzz", home=d)
        test("a wrong name lists the laws there are", r.returncode == 1 and "warn" in r.stderr, r.stderr)
    with tempfile.TemporaryDirectory() as d:
        r = eagle("ask", "warn", home=d)
        test("no law at all: the error names the folder that was tried", r.returncode == 1 and d in r.stderr, r.stderr)
        os.makedirs(os.path.join(d, "law"))
        r = eagle("laws", home=None, cwd=d)
        test("a folder that happens to be called law is passed over", "warn:" in r.stdout, r.stdout + r.stderr)


def reports_elsewhere():
    with tempfile.TemporaryDirectory() as d:
        app = os.path.join(d, "app")
        os.makedirs(app)
        for n in ("law", "sources"):
            os.symlink(os.path.join(HOME, n), os.path.join(app, n))
        work = os.path.join(d, "work")
        os.makedirs(work)
        args = ["report", "warn", "workforce=60", "aggregate_hours=no", "give_notice"]
        r = eagle(*args, home=app, cwd=work)
        test("without Lean, a report does not say that Lean refused it", r.returncode == 0 and "did not accept" not in r.stdout and "not at hand" in r.stdout, r.stdout + r.stderr)
        test("a report goes to the folder one is in", len(os.listdir(os.path.join(work, "eagle-reports"))) == 1)
        r = eagle(*args, home=app, cwd="/", env={"HOME": work})
        test("from the root folder it goes to the home folder", os.path.join(work, "eagle-reports") in r.stdout, r.stdout + r.stderr)
        r = eagle(*args, "--to", "/dev/null/x", home=app, cwd=work)
        test("a folder that cannot be written is an error in words", r.returncode == 1 and r.stderr.startswith("error: the report cannot be written"), r.stderr)


# ---------------------------------------------------------------- answers that an agent can act on

SMALL = {"workforce": 60, "aggregate_hours": False}
ROUNDS = [{"on": "2027-01-11", "what": "first", "add": {"losses_30": 28, "losses_90": 28}}, {"on": "2027-02-22", "what": "second", "add": {"losses_30": 15, "losses_90": 15}},
          {"on": "2027-03-29", "what": "third", "add": {"losses_30": 12, "losses_90": 12}}]


def wording():
    a, b, c, d = calls(
        ("ask", {"law": "warn", "facts": {"workforce": 60}, "guesses": {"aggregate_hours": False}, "want": ["give_notice"]}),
        ("ask", {"law": "warn", "facts": SMALL, "guesses": {"shutdown": True}, "want": ["give_notice"]}),
        ("ask", {"law": "overtime", "facts": {"employee": True, "exempt": False, "hours": 50, "regular_rate": "$20", "overtime_paid": "$0"}, "want": ["overtime_owed"]}),
        ("ask", {"law": "overtime", "facts": {"exempt": "maybe"}}))
    x = a["answers"][0]
    test("an answer that rests on a guess is not settled, and names the guess", (x["status"], x.get("guessed")) == ("guessed", ["aggregate_hours"]), x)
    test("a guess that changes nothing changes nothing", b["answers"][0]["status"] == "settled" and "guessed" not in b["answers"][0], b["answers"][0])
    test("a conclusion can be taken as given", c.get("answers") and c["answers"][0]["range"] == [30000, 30000] and {t["name"] for t in c["taken"]} == {"employee", "exempt"}, c)
    test("a conclusion that makes no sense is refused", "error" in d, d)
    open_, breaks, keeps = calls(*[("path", {"law": "warn", "facts": f, "plan": ROUNDS}) for f in (
        {"workforce": 640, "site_staff": 150, "separate_causes": False},
        {"workforce": 640, "site_staff": 150, "separate_causes": False, "shutdown": False, "natural_disaster": False, "unforeseeable": False, "notice_days": 0}, SMALL | {"site_staff": 60})])
    test("a plan with a duty that is open says so first and says what to ask", open_["verdict"] == "open" and open_["open"][0]["on"] == "2027-03-29" and len(open_["open"][0]["needs"]) > 1, open_["say"])
    test("a plan that breaks a rule", breaks["verdict"] == "breaks" and breaks["breaches"][0]["on"] == "2027-03-29", breaks["say"])
    test("a plan that breaks none", keeps["verdict"] == "keeps", keeps["say"])
    t = eagle("laws", "final", "pay", "Seattle").stdout
    test("a place without a law here is named first", t.startswith("No law of Washington here"), t[:200])
    t = eagle("laws", "last", "paycheck", "California").stdout
    test("a place with one is not", not t.startswith("No law") and "final_pay:" in t, t[:300])
    t = eagle("read", "nj_warn").stdout
    test("claims are shown apart from the law, with whether they are true, and texts with their date", "FALSE: Fifty job losses" in t and "current to December 25, 2026" in t, t[-800:])
    m = [{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "laws", "arguments": {"law": "nj_warn", "form": "prose"}}}]
    t = json.loads(eagle("mcp", stdin=json.dumps(m[0]) + "\n").stdout)["result"]["content"][0]["text"]
    law, _, claims = t.partition("Claims to check, not part of the law:")
    test("an agent that reads the law does not take a claim for a rule", "Fifty job losses count" not in law and "FALSE: Fifty job losses count" in claims)
    t = eagle("ask", "warn", "workforce=640", "--guess", "aggregate_hours=yes").stdout
    steps = re.findall(r"^- .*\[(\w+)\]", t, re.M)
    test("no step is printed twice", len(steps) == len(set(steps)), steps)


# ---------------------------------------------------------------- law that changes on known days

def text(path):
    return open(os.path.join(HOME, path)).read()


WAGES = {"federal_minimum": [("2007-07-24", 585), ("2008-07-24", 655), ("2009-07-24", 725)],
         "state_minimum": [("2024-01-01", 1600), ("2025-01-01", 1650), ("2026-01-01", 1690), ("2027-01-01", 1740), ("2028-01-01", None)],
         "city_minimum": [("2024-07-01", 1867), ("2025-07-01", 1918), ("2026-07-01", 1961), ("2027-07-01", None)]}

DATED = """law notice_rule "Notice" of "New Jersey, United States".
source act "Act" url "https://example.org" file "none.txt".
fact day "the day of the layoff" : date, ask "When?".
fact staff "the staff" : count, ask "How many?".
fact given_days "the notice given" : days, ask "How much notice?".
dated by day.
define needed "the notice needed" : days.
  §2(2007) of act "sixty days", from 2007-12-20, before 2023-04-10: is 60 days if staff >= 100.
  §2(2023) of act "ninety days", from 2023-04-10: is 90 days if staff >= 100.
  §9 of act "a small employer": is 0 days if staff < 100.
  otherwise silent.
duty give "the employer must give notice"
  must be done: given_days >= needed.
  §2 of act "shall give" yes always.
question "How much?" answers needed, give.
"""


def versions():
    law = text("examples/minimum-wage.law")
    days = [f"{y}-{m:02}-{d:02}" for y in (2007, 2009, 2024, 2025, 2026, 2027, 2028) for m, d in ((1, 1), (6, 30), (7, 1), (7, 23), (7, 24), (12, 31))]
    out = calls(*[("ask", {"text": law, "facts": {"work_day": d}, "want": list(WAGES), "why": False}) for d in days])
    wrong = []
    for d, r in zip(days, out):
        for a in r["answers"]:
            v = [x for since, x in WAGES[a["name"]] if since <= d]
            v = v[-1] if v else None
            if (a["status"], a["range"]) != (("settled", [v, v]) if v is not None else ("silent", a["range"])):
                wrong.append((d, a["name"], a["status"], a["range"], v))
    test("a table gives the amount of the day, and none outside its lines", not wrong, wrong[:3])
    r = calls(("ask", {"text": law, "facts": {"work_day": "2026-03-02"}, "want": ["state_minimum"]}))[0]["answers"][0]
    c = r["steps"][0]["clauses"][0]
    test("an answer says which version it used", (c["since"], c["before"], c["version"]) == ("2026-01-01", "2027-01-01", "in force from January 1, 2026 to December 31, 2026"), c)
    r = calls(("check", {"text": law}))[0]
    test("the check names the days that no version covers", [f["kind"] for f in r["findings"]] == ["no version"] * 3 and "from January 1, 2028 on" in r["findings"][1]["say"], r["findings"])
    test("a claim over several years is proved", r["claims"][0]["status"] == "proved", r["claims"])
    a, b, c, p, k = calls(("compile", {"text": DATED}), ("ask", {"text": DATED, "facts": {"day": "2023-04-09", "staff": 200}, "want": ["needed"]}),
                          ("ask", {"text": DATED, "facts": {"day": "2023-04-10", "staff": 200}, "want": ["needed"]}),
                          ("path", {"text": DATED, "facts": {"staff": 200, "given_days": 70}, "plan": [{"on": "2023-04-01", "what": "a", "add": {"staff": 0}}, {"on": "2023-05-01", "what": "b", "add": {"staff": 0}}]}),
                          ("check", {"text": DATED.replace("before 2023-04-10", "before 2020-01-01").replace("  §9 of act \"a small employer\": is 0 days if staff < 100.\n", "")}))
    test("dated clauses read back in both forms", a.get("ok") and "in force from December 20, 2007, before April 10, 2023" in a["prose"] and "from 2007-12-20, before 2023-04-10: is" in re.sub(r"\s+", " ", a["code"]), a)
    test("the day decides the version", (b["answers"][0]["range"], c["answers"][0]["range"]) == ([60, 60], [90, 90]), (b, c))
    test("a plan uses the version in force on each day", [t["duties"][0]["state"] for t in p["timeline"]] == ["kept", "broken"], p)
    gap = [f for f in k["findings"] if f["kind"] == "no version"]
    test("a hole between two versions is found", len(gap) == 1 and "from January 1, 2020 to April 9, 2023" in gap[0]["say"], k["findings"])
    for bad, word in ((DATED.replace("dated by day.\n", ""), "dated by"), (law.replace("from 2008-07-24", "from 2010-07-24"), "oldest"), (DATED.replace("before 2023-04-10", "before 2007-01-01"), "ends before")):
        r = calls(("compile", {"text": bad}))[0]
        test(f"a mistake with dates is explained: {word}", word in r.get("error", ""), r)


# ---------------------------------------------------------------- federal, state and city law together

def wage(day, city_hours, in_california):
    """The rule from 29 U.S.C. 206 and 218(a), Labor Code 1182.12 and the San Francisco ordinance, written again."""
    at = lambda name: [v for since, v in WAGES[name] if since <= day][-1]
    return max([at("federal_minimum")] + ([at("state_minimum")] if in_california else []) + ([at("city_minimum")] if city_hours >= 120 else []))


# Made up, to test the machinery: two States and a federal law that takes one of them out.
LAYERS = """law hours_cap "Hours at the wheel" of "United States".
source act "Act" url "https://example.org" file "none.txt".
fact in_a "the driver is in State A" or "the driver is not in State A" : yes or no, ask "In A?".
fact in_b "the driver is in State B" or "the driver is not in State B" : yes or no, ask "In B?".
fact carrier "the driver works for a carrier under federal rules" or "the driver does not work for a carrier under federal rules" : yes or no, ask "Carrier?".
lowest cap "the longest shift allowed" : hours.
  because §5 of act "the stricter rule governs".
  §1 of act "eleven hours" is 11 hours always.
  §2 of act "ten hours" is 10 hours if in_a.
  §3 of act "nine hours" is 9 hours if in_b.
  §4 of act "a State may not enforce" despite §3 is 11 hours if carrier.
claim never_longer "No State allows more than the federal law" : then cap <= 11 hours.
claim always_stricter "State A is always stricter" : when in_a, then cap <= 9 hours.
question "How long?" answers cap.
"""

FED = """law fed_pay "Federal pay" of "United States".
source act "Act" url "https://example.org" file "none.txt".
fact worked "the time worked" : hours, ask "How long?".
fact tips "the tips" : money, ask "Tips?".
define base "the federal minimum" : money.
  §1 of act "seven" is $7.25 always.
question "What is the pay?" answers base.
"""
STATE = """law state_pay "State pay" of "California, United States".
source act "Act" url "https://example.org" file "none.txt".
fact worked "the time worked" : hours, ask "How long?".
fact tips "the tips that the employer keeps" : money, ask "Tips kept?".
define base "the state minimum" : money.
  §1 of act "sixteen" is $16.90 if tips > $0.
  §2 of act "fifteen" is $15 if not tips > $0.
  otherwise silent.
question "What is the pay in the State?" answers base.
"""
BOTH = """law all_pay "Pay under every law" of "California, United States" uses fed_pay, state_only.
source act "Act" url "https://example.org" file "none.txt".
highest pay "the pay that is due" : money.
  because §9 of act "the higher one".
  §1 of act "federal" is base always.
  §2 of act "state" is floor_ always.
claim enough "The State never gives less than the federal law" : then floor_ >= base.
question "What is due?" answers pay.
"""


def layers():
    law = text("examples/minimum-wage.law")
    asks = [(d, h, c) for d in ("2024-07-01", "2025-06-30", "2025-07-01", "2026-12-31", "2027-06-30") for h in (0, 119, 120, 2400) for c in (True, False) if c or h < 120]
    out = calls(*[("ask", {"text": law, "facts": {"work_day": d, "city_hours": f"{h} minutes", "in_california": "yes" if c else "no"}, "why": False}) for d, h, c in asks])
    wrong = [(q, r) for q, r in zip(asks, out) if r["answers"][0]["range"] != [wage(*q)] * 2]
    test(f"the highest minimum wage governs in {len(asks)} situations", not wrong, wrong[:1])
    r = calls(("ask", {"text": law, "facts": {"work_day": "2026-03-02", "city_hours": 30}}))[0]["answers"][0]["steps"][-1]
    test("the answer says which one governs and why", [c["status"] for c in r["clauses"]] == ["not governing", "applies"] and r["clauses"][0]["by"] == ["§1.4(a)"] and r["combine"]["pin"] == "§218(a)", r)
    k = calls(("check", {"text": law}))[0]
    test("claims across the layers are proved", [c["status"] for c in k["claims"]] == ["proved"] * 3, k["claims"])
    hours = lambda a, b, c: min([11, 10 if a else 99] + ([9] if b and not c else []))
    qs = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    yn = lambda x: "yes" if x else "no"
    out = calls(("compile", {"text": LAYERS}), ("check", {"text": LAYERS}), *[("ask", {"text": LAYERS, "facts": {"in_a": yn(a), "in_b": yn(b), "carrier": yn(c)}, "why": False}) for a, b, c in qs])
    test("the lowest governs, and a provision that is preempted does not count", all(r["answers"][0]["range"] == [60 * hours(*q)] * 2 for q, r in zip(qs, out[2:])), out[2:])
    test("the lowest reads back in both forms", "The lowest governs: the longest shift allowed" in out[0]["prose"] and "lowest cap" in out[0]["code"], out[0])
    test("a claim about the layers is proved, and a false one has a situation", [c["status"] for c in out[1]["claims"]] == ["proved", "false"] and all(f["kind"] == "no source text" for f in out[1]["findings"]), out[1])
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(os.path.join(t, "law"))
        for n, x in (("fed", FED), ("state", STATE), ("only", STATE.replace("state_pay", "state_only").replace("define base", "define floor_").replace("answers base", "answers floor_").replace("fact tips", "fact kept").replace("tips > $0", "kept > $0")), ("both", BOTH)):
            open(os.path.join(t, "law", n + ".law"), "w").write(x)
        a = json.loads(eagle("ask", "fed_pay,state_pay", "worked=3 hours", "tips=$1", "state_pay.tips=$2", "--json", home=t, cwd=t).stdout)
        b = json.loads(eagle("ask", "all_pay", "kept=$0", "--json", home=t, cwd=t).stdout)
    got = {x["name"]: x["range"] for x in a.get("answers", [])}
    test("two laws that use the same names can be asked together", got.get("state_pay.base") == [1690, 1690] and len(a["facts"]) == 3, a)
    lay = [c.get("layer") for c in b["answers"][0]["steps"][-1]["clauses"]]
    test("the answer names the layer that each amount comes from", b["answers"][0]["range"] == [1500, 1500] and lay == ["United States", "California, United States"], b)
    r = calls(("ask", {"law": "nj_warn,warn", "facts": {"notice_days": 60, "warn.notice_days": 60}}))[0]
    test("New Jersey and federal law on layoffs can be asked together", "answers" in r, r)


# ---------------------------------------------------------------- courts: which cases bind

# Made up, to test the machinery: a number of months that courts give, by weeks of work and by whether there was a warning.
COURTS = {"US": "Supreme Court of the United States", "9": "United States Court of Appeals for the Ninth Circuit", "5": "United States Court of Appeals for the Fifth Circuit",
          "11": "United States Court of Appeals for the Eleventh Circuit", "NDCal": "United States District Court for the Northern District of California",
          "SCal": "Supreme Court of California", "ACal": "Court of Appeal of California, First Appellate District", "ATex": "Court of Appeals of Texas"}
FORUMS = {"Ninth Circuit": ("fed", 9), "N.D. Cal.": ("dist", 9, "CA"), "S.D. Tex.": ("dist", 5, "TX"), "N.D. Ala.": ("dist", 11, "AL"), "11th Cir.": ("fed", 11), "scotus": ("US",),
          "Superior Court of California": ("trial", "CA"), "Court of Appeal of California": ("app", "CA"), "Supreme Court of California": ("high", "CA"), "S.D.N.Y.": ("dist", 2, "NY"),
          "District Court of Travis County, Texas": ("trial", "TX")}


def must_follow(forum, court, year, state_law):
    """Stare decisis as every first-year student learns it, written again without looking at Courts.lean."""
    kind = forum[0]
    if court == "US":
        return True
    if court in ("9", "5", "11"):
        old_fifth = court == "5" and year < 1981
        return kind in ("fed", "dist") and (forum[1] == int(court) or (old_fifth and forum[1] == 11))
    if court == "SCal":
        return kind != "US" and (state_law or (kind in ("trial", "app", "high") and forum[1] == "CA"))
    if court in ("ACal", "ATex"):
        return kind == "trial" and forum[1] == {"ACal": "CA", "ATex": "TX"}[court]
    return False  # a trial court binds nobody


def case_law(place, cases):
    lines = [f'case c{i} "Case {i}" cited "{i} T. {i}" court "{COURTS[c]}" decided {y}-06-01 url "https://example.org" file "none.txt".' for i, (c, y, w, warned, out) in enumerate(cases)]
    past = [f"  past c{i}: {w}, {'yes' if warned else 'no'}; gives {out}." for i, (c, y, w, warned, out) in enumerate(cases)]
    return f"""law courts_demo "Courts" of "{place}".
source act "Act" url "https://example.org" file "none.txt".
""" + "\n".join(lines) + """
fact weeks "the weeks worked" : count, ask "Weeks?".
fact warned "there was a warning" or "there was no warning" : yes or no, ask "Warning?".
judge award "the award" : count.
  §1 of act "a fair amount".
  weighs weeks up, warned down.
""" + "\n".join(past) + '\nquestion "How much?" answers award.\n'


def expected(cases, forum, state_law, as_of, weeks, warned):
    live = [(c, y, w, d, o) for c, y, w, d, o in cases if y < as_of and must_follow(forum, c, y, state_law)]
    rank = {"US": 3, "9": 2, "5": 2, "11": 2, "SCal": 2.5,  # of two that bind a federal court on state law, the state's highest court has the last word
             "ACal": 1, "ATex": 1, "NDCal": 0}
    no_stronger = lambda a, b: a[0] <= b[0] and a[1] >= b[1]
    lo, hi = 0, None
    for c, y, w, d, o in live:
        beaten = lambda low: [q for q in live if (q[4] < o if low else q[4] > o) and not rank[c] > rank[q[0]]
                              and (no_stronger((w, d), (q[2], q[3])) and no_stronger((weeks, warned), (q[2], q[3])) if low else no_stronger((q[2], q[3]), (w, d)) and no_stronger((q[2], q[3]), (weeks, warned)))]
        if no_stronger((w, d), (weeks, warned)) and not beaten(True):
            lo = max(lo, o)
        if no_stronger((weeks, warned), (w, d)) and not beaten(False):
            hi = o if hi is None else min(hi, o)
    return [lo, hi]


def courts():
    import random
    rnd = random.Random(5)
    reqs, want = [], []
    for k in range(80):
        cases = [(rnd.choice(list(COURTS)), rnd.choice([1975, 1985, 1995, 2005, 2015]), rnd.randrange(0, 60, 10), rnd.random() < .5, rnd.randrange(0, 24, 3)) for _ in range(6)]
        place = rnd.choice(["United States", "California, United States"])
        law = case_law(place, cases)
        for _ in range(5):
            f, day, weeks, warned = rnd.choice(list(FORUMS)), rnd.choice([1990, 2000, 2030]), rnd.randrange(0, 60, 5), rnd.random() < .5
            reqs.append(("ask", {"text": law, "facts": {"weeks": weeks, "warned": "yes" if warned else "no"}, "forum": f, "as_of": f"{day}-01-01", "why": False}))
            want.append(expected(cases, FORUMS[f], place != "United States", day, weeks, warned))
    out = calls(*reqs)
    wrong = [(r["forum"], r["as_of"], w, o.get("answers", [{}])[0].get("range", o)) for (_, r), w, o in zip(reqs, want, out) if o.get("answers", [{}])[0].get("range") != w]
    test(f"past cases bind the courts that they bind, in {len(reqs)} questions", not wrong, wrong[:4])
    law, same = text("examples/computer-access.law"), {"off_limits": "no", "forbidden_purpose": "yes"}
    now, then, sf, tx, k = calls(("ask", {"text": law, "facts": same}), ("ask", {"text": law, "facts": same, "as_of": "2015-01-01"}), ("ask", {"text": law, "facts": same, "as_of": "2015-01-01", "forum": "San Francisco"}),
                                 ("ask", {"text": law, "facts": same, "as_of": "2015-01-01", "forum": "N.D. Tex."}), ("check", {"text": law.replace("overruled john", "-- john").replace("overruled rodriguez", "-- rodriguez")}))
    a = then["answers"][0]
    test("a circuit split is shown, with the case behind each side", a["status"] == "court" and {r["forum"]: (r["range"][0], r["because"]) for r in a["split"]} == {
        "the Fifth Circuit": (1, ["United States v. John"]), "the Eleventh Circuit": (1, ["United States v. Rodriguez"]), "the Ninth Circuit": (0, ["United States v. Nosal"]),
        "the Fourth Circuit": (0, ["WEC Carolina Energy Solutions LLC v. Miller"])}, a)
    test("the Supreme Court ends the split", now["answers"][0]["range"] == [0, 0] and [p["title"] for p in now["answers"][0]["steps"][-1]["past"]] == ["Van Buren v. United States"] and "split" not in now["answers"][0], now)
    test("the forum decides", (sf["answers"][0]["range"], tx["answers"][0]["range"]) == ([0, 0], [1, 1]) and "California" in sf["forum"], (sf, tx))
    test("a higher court prevails without being told", not [f for f in k["findings"] if f["kind"] == "cases disagree"], k["findings"])
    law = case_law("United States", [("9", 1990, 10, False, 12), ("9", 2010, 30, False, 6)]).replace("question", 'overruled c0 by c1 "no more", as floor.\nquestion')
    a, b, c = calls(("ask", {"text": law, "facts": {"weeks": 40, "warned": "no"}, "as_of": "2000-01-01"}), ("ask", {"text": law, "facts": {"weeks": 40, "warned": "no"}}), ("compile", {"text": law}))
    test("a case can lose only its floor, from a day on", (a["answers"][0]["range"], b["answers"][0]["range"]) == ([12, None], [6, None]), (a, b))
    test("overruled reads back in both forms", c["ok"] and "No longer followed: c0 because of c1" in c["prose"], c)
    bad = calls(("ask", {"text": law, "facts": {}, "forum": "Peru"}), ("ask", {"text": law.replace("by c1", "by act"), "facts": {}}))
    test("an unknown court and an overruling without a day are explained", "no court is known" in bad[0].get("error", "") and "from which day" in bad[1].get("error", ""), bad)
    law = case_law("United States", [("9", 1990, 10, False, 12)])
    towns = {"Kansas City": None, "Nevada City": None, "Washington County": None, "Boston or Chicago": None, "Kansas City, Missouri": "in Missouri", "Kansas City, Kansas": "in Kansas", "New York City": "in New York",
             "Jersey City": "in New Jersey", "San Francisco": "in California", "Hawai'i Supreme Court": "court of Hawaii", "Hawaiʻi Supreme Court": "court of Hawaii", "Florida’s Supreme Court": "court of Florida"}
    got = calls(*(("ask", {"text": law, "facts": {}, "forum": t}) for t in towns))
    wrong = [(t, g.get("forum"), g.get("error")) for (t, w), g in zip(towns.items(), got) if (w not in g.get("forum", "") if w else "no court is known" not in g.get("error", ""))]
    test("a city stands for its state only if one state can be meant", not wrong, wrong)
    own, = calls(("compile", {"text": law.replace("question", 'overruled c0 by c0 "no more".\nquestion')}))
    test("a case cannot overrule itself", "its own force" in own.get("error", ""), own)
    with tempfile.TemporaryDirectory() as t:
        out = eagle("report", "examples/computer-access.law", "off_limits=no", "forbidden_purpose=yes", "--forum", "Fifth Circuit", "--as-of", "2015-01-01", "--to", t)
        v = eagle("verify", os.path.join(t, "report.json"))
        test("a report for one court can be verified, and Lean accepts it", out.returncode == 0 and v.returncode == 0 and "Lean's kernel checked" in out.stdout, (out.stdout, out.stderr, v.stdout))


# ---------------------------------------------------------------- single cases (tests/fuzz_test.py has more)


def repaired():
    warn = {"workforce": 640, "aggregate_hours": "yes", "site_staff": 150, "shutdown": "no", "separate_causes": "no", "natural_disaster": "no", "unforeseeable": "no", "notice_days": 0}
    ev = lambda d, n: {"on": d, "what": "x", "add": {"losses_30": n, "losses_90": n}}
    plan = lambda facts, *evs: ("path", {"law": "warn", "facts": facts, "plan": list(evs), "want": ["give_notice"]})
    had = {**warn, "losses_30": 40, "losses_90": 40}
    a, b, c, d = calls(plan(had, ev("2027-01-11", 5)), plan(had, ev("2027-01-11", 5), ev("2027-01-20", 6)), plan(had, ev("2027-01-11", 5), ev("2027-06-20", 6)), plan(warn, ev("2027-01-11", 5)))
    test("a count from before the plan runs out within its window", (a["verdict"], b["verdict"], c["verdict"]) == ("keeps", "open", "keeps"), (a["say"], b["say"], c["say"]))
    test("a plan says that nothing was counted before it", len(d["assumed"]) == 2 and "assumed" not in a, d)
    r, x = calls(plan(had, ev("2027-01-11", 400)), ("path", {"law": "sf_growing_company", **json.load(open(os.path.join(HOME, "examples/california/startup-growth.json")))}))
    test("a plan with impossible facts is refused, and a day that a law does not speak of leaves only that law open", "error" in r and len(x["outside"]) == 2, (r.get("error"), x.get("outside"), x.get("error")))
    q, bad, two = calls(("ask", {"law": "warn", "facts": {"workforce": 640}, "quick": True}), ("ask", {"law": "warn", "fact": {}}), ("ask", {"law": "warn", "facts": {"workforce": {"minn": 5}}}))
    test("a quick answer says that it is one", q["quick"] is True and "needs" not in q["answers"][0], q)
    test("unknown arguments are named", "did you mean “facts”" in bad["error"] and "minn" in json.dumps(two["error"]), (bad, two))
    p = subprocess.run([BIN, "mcp"], cwd=HOME, input='[{"jsonrpc":"2.0","id":1,"method":"ping"}]\n{"jsonrpc":"2.0","id":2,"method":"initialize","params":{"protocolVersion":"1999-01-01"}}\n', capture_output=True, text=True).stdout.split("\n")
    test("the server answers a batch and names a version that it knows", json.loads(p[0])["error"]["code"] == -32600 and json.loads(p[1])["result"]["protocolVersion"] == "2025-06-18", p)
    with tempfile.TemporaryDirectory() as t:
        out = os.path.join(t, "r")
        os.mkdir(out)
        open(os.path.join(t, "mine"), "w").write("keep")
        os.symlink(os.path.join(t, "mine"), os.path.join(out, "report.json"))
        r = eagle("report", "warn", "workforce=640", "--to", out)
        test("a report does not write through a link", r.returncode == 1 and open(os.path.join(t, "mine")).read() == "keep", r.stdout + r.stderr)
        r = eagle("report", "examples/computer-access.law", "off_limits=no", "--to", os.path.join(t, "s"))
        page = os.path.join(t, "s", "report.html")
        ok = eagle("verify", os.path.join(t, "s", "report.json"))
        open(page, "a").write("<p>Nothing is owed.</p>")
        test("a changed page is found", ok.returncode == 0 and eagle("verify", os.path.join(t, "s", "report.json")).returncode == 1, ok.stdout)


# ---------------------------------------------------------------- schedules with brackets


def money(s):
    whole, _, part = s.replace("$", "").replace(",", "").replace("−", "-").partition(".")
    v = abs(int(whole)) * 100 + int(part or 0)
    return -v if whole.startswith("-") else v


def owed(x, bands, how):
    """A schedule worked out from its lines with fractions, not with the program."""
    x = max(x, bands[0][0])
    base = Fraction(0)
    for i, (over, first, p, q) in enumerate(bands):
        if i:
            base += Fraction(bands[i - 1][2], bands[i - 1][3]) * (over - bands[i - 1][0])
        if first is not None:
            base = Fraction(first)
        if i + 1 == len(bands) or x <= bands[i + 1][0]:
            v = base + Fraction(p, q) * (x - over)
            return {"down": v.__floor__, "up": v.__ceil__, "nearest": (v + Fraction(1, 2)).__floor__}[how]()


def schedules():
    rnd = random.Random(7)
    cash = lambda c: f"${c // 100}.{c % 100:02}"
    asks, want, checks, expect = [], [], [], []
    for k in range(60):
        n, how, limits = rnd.randint(1, 5), rnd.choice(["down", "up", "nearest"]), [rnd.choice([0, 0, 700])]
        while len(limits) < n:
            limits.append(limits[-1] + rnd.randint(1, 90000))
        bands = []
        for i, t in enumerate(limits):
            p, q = rnd.choice([(rnd.randint(0, 60), 100), (rnd.randint(1, 900), 1000), (1, 3)])
            bands.append((t, rnd.choice([None, None, rnd.randint(0, 40000)]), p, q))
        named = n > 1 and rnd.random() < 0.4
        text_ = 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\nfact x "the income" : money, ask "?".\nfact less "the deduction" : money, ask "?".\n'
        text_ += f'define net "the net income" : money.\n  §1 of a "w"\n    is [x - less] always.\ndefine lim "the limit" : money.\n  §1 of a "w"\n    is {cash(limits[-1])} always.\n'
        text_ += f'schedule tax "the tax" on net, rounded {how}.\n'
        for i, (t, b, p, q) in enumerate(bands):
            text_ += f'  over {"lim" if named and i == n - 1 else cash(t)}: {cash(b) + " plus " if b is not None else ""}{f"{p} percent" if q == 100 else f"{p}/{q}"} of excess, §{i + 1} of a "w".\n'
        text_ += 'question "q" answers tax.\n'
        for x in [0, *limits[1:], *(t + 1 for t in limits), rnd.randint(0, 400000)]:
            less = rnd.choice([0, 0, 50, 5000])
            asks.append(("ask", {"text": text_, "facts": {"x": cash(x + less), "less": cash(less)}, "want": ["tax"]}))
            want.append(owed(x, bands, how))
        asks.append(("ask", {"text": text_, "facts": {"x": "$1", "less": "$900"}, "want": ["tax"]}))
        want.append(owed(-89900, bands, how))
        checks.append(("check", {"text": text_}))
        reach = [Fraction(0)]
        for i in range(1, n):
            begin = lambda j: Fraction(bands[j][1]) if bands[j][1] is not None else reach[j]
            reach.append(begin(i - 1) + Fraction(bands[i - 1][2], bands[i - 1][3]) * (limits[i] - limits[i - 1]))
        kinds = {("drop" if b[1] < reach[i] else "jump") for i, b in enumerate(bands) if i and b[1] is not None and b[1] != reach[i]}
        expect.append(kinds)
    got = calls(*asks)
    wrong = [(q[1], w, g) for q, w, g in zip(asks, want, got) if g["answers"][0].get("status") != "settled" or money(g["answers"][0]["value"]) != w]
    test(f"{len(asks)} amounts from 60 random schedules", not wrong, wrong[:1])
    got = calls(*checks)
    wrong = [(q[1]["text"], w, g["findings"]) for q, w, g in zip(checks, expect, got) if {f["kind"] for f in g["findings"]} & {"drop", "jump"} != w or g["schedules"][0]["fits"] != (not w)]
    test("`check` finds every drop and every jump, and no others", not wrong, wrong[:1])
    c = calls(("check", {"text": text("examples/income-tax-2018.law")}))[0]
    test("the 2018 rate tables fit together", all(s["fits"] and s["top"] == "37 percent" for s in c["schedules"]) and not c["findings"], c)
    test("a marriage penalty exists, and none up to $600,000", [x["status"] for x in c["claims"]] == ["false", "proved"], c["claims"])
    single = [(0, None, 10, 100), (952500, None, 12, 100), (3870000, None, 22, 100), (8250000, None, 24, 100), (15750000, None, 32, 100), (20000000, None, 35, 100), (50000000, None, 37, 100)]
    joint = [(0, None, 10, 100), (1905000, None, 12, 100), (7740000, None, 22, 100), (16500000, None, 24, 100), (31500000, None, 32, 100), (40000000, None, 35, 100), (60000000, None, 37, 100)]
    pairs = [(rnd.randint(0, 90000000), rnd.randint(0, 90000000)) for _ in range(40)]
    got = calls(*[("ask", {"text": text("examples/income-tax-2018.law"), "facts": {"first_income": cash(a), "second_income": cash(b)}}) for a, b in pairs])
    wrong = [(p, g) for p, g in zip(pairs, got) if [money(x["value"]) for x in g["answers"]] != [owed(p[0], single, "nearest"), owed(p[1], single, "nearest"), owed(p[0] + p[1], joint, "nearest")]]
    test("80 incomes against the tables written a second time", not wrong, wrong[:1])


# ---------------------------------------------------------------- lists


def lists():
    rnd = random.Random(11)
    cash = lambda c: f"${c // 100}.{c % 100:02}"
    futa = text("examples/unemployment-tax.law")
    asks, want = [], []
    for _ in range(80):
        pays = [rnd.choice([rnd.randint(0, 1500000), None]) for _ in range(rnd.randint(0, 6))]
        more = rnd.random() < 0.3
        lo = sum(min(p or 0, 700000) for p in pays)
        hi = None if more else sum(700000 if p is None else min(p, 700000) for p in pays)
        off = rnd.random() < 0.2
        f = {"quarter_wages": "$1,499.99" if off else "$1,500", "busy_weeks": 19, "employee": [{} if p is None else {"pay": cash(p)} for p in pays] + (["more"] if more else [])}
        near = lambda v: None if v is None else (2 * v * 6 + 100) // 200
        asks.append(("ask", {"text": futa, "facts": f, "want": ["tax"]}))
        want.append([0, 0] if off else [near(lo), near(hi)])
    got = [g["answers"][0]["range"] for g in calls(*asks)]
    ends = got
    read = lambda v: None if v is None else money(v) if isinstance(v, str) else v
    wrong = [(q[1]["facts"], w, e) for q, w, e in zip(asks, want, ends) if [read(x) for x in e] != w]
    test("80 payrolls, some of them open, against a second version", not wrong, wrong[:1])
    small = 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\nfor each child "the children", ask "Who?".\nfact age "the age" : years, ask "Age?".\n'
    small += 'define young "the child is young" or "the child is not young" : yes or no.\n  §1 of a "w"\n    yes if age < 17 years.\n  otherwise no.\ntotal kids "the number of young children" : count of young, §1 of a "w".\n'
    small += 'define credit "the credit" : money.\n  §2 of a "w"\n    is [$2,000 * kids] always.\nquestion "q" answers credit.\nclaim two "the credit is never $4,000": then credit != $4,000.\nclaim odd "the credit is never below zero": then credit >= $0.\n'
    q, o, c, bad1, bad2, bad3, twice, guess = calls(
        ("ask", {"text": small, "facts": {"child": [{"age": "3 years"}, {"age": "20 years"}, {"name": "Bo", "age": "16 years"}]}}),
        ("ask", {"text": small, "facts": {}}), ("check", {"text": small}),
        ("compile", {"text": small.replace("$2,000 * kids", "$2,000 * number of years in age")}),
        ("compile", {"text": small.replace("total kids", "define kids2 \"k\" : count.\n  §1 of a \"w\"\n    is 1 always.\ntotal kids").replace("count of young", "money of young")}),
        ("ask", {"text": small, "facts": {"child": [{"agee": 3}]}}), ("ask", {"text": small, "facts": {"child": [{"age": "3 years"}] * 101}}),
        ("ask", {"text": small, "facts": {}, "guesses": {"child": []}}))
    test("members of whom something is so are counted", q["answers"][0]["value"] == "$4,000" and q["lists"][0]["members"] == ["child 1", "child 2", "Bo"], q)
    test("without the list it is asked for", o["answers"][0]["status"] != "settled" and o["answers"][0]["needs"][0]["name"] == "kids.others", o)
    test("a claim over lists of every length: proved, or refuted with a real list", [x["status"] for x in c["claims"]] == ["false", "proved"] and "kids.others" not in json.dumps(c), c)
    test("a value of one member is not a value of all", "belongs to each child" in bad1["error"], bad1)
    test("a number of members is a count", "count" in bad2["error"], bad2)
    test("mistakes in a list are named", "agee[1]" in json.dumps(bad3["error"]) and "100" in json.dumps(twice["error"]) and "guess" in json.dumps(guess["error"]), (bad3, twice, guess))
    with tempfile.TemporaryDirectory() as t:
        r = eagle("report", "examples/unemployment-tax.law", "quarter_wages=30000", "busy_weeks=52", 'employee=[{"name":"Ana","pay":"$90,000"},{"pay":"$4,000"}]', "--to", os.path.join(t, "s"))
        v = eagle("verify", os.path.join(t, "s", "report.json"))
        test("a report with a list can be verified", r.returncode == 0 and v.returncode == 0 and "$660" in r.stdout, (r.stdout, v.stdout))


# ---------------------------------------------------------------- causes


def causes():
    from datetime import date, timedelta
    from itertools import combinations
    rnd = random.Random(3)
    law = 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\n'
    law += 'fact x "the first count" : count within any 30 days, ask "X?".\nfact y "the second count" : count within any 90 days, ask "Y?".\nfact flag "the switch is on" or "the switch is off" : yes or no, ask "?".\nfact done "the report is filed" or "the report is not filed" : yes or no, ask "?".\n'
    law += 'duty report "the report must be filed" or "no report is needed"\n  must be done: done.\n  §1 of a "w"\n    yes if x >= 50.\n  §2 of a "w"\n    yes if y >= 20 and x >= 10.\n  §3 of a "w"\n    yes if flag and y >= 5.\n  otherwise no.\nquestion "q" answers report.\n'
    plans, want = [], []
    for _ in range(70):
        evs = []
        for k in range(rnd.randint(2, 6)):
            add = {n: v for n, v in (("x", rnd.choice([0, 5, 12, 30, 50])), ("y", rnd.choice([0, 0, 6, 11, 20]))) if v}
            e = {"on": str(date(2027, 1, 1) + timedelta(days=rnd.choice([0, 0, 7, 40, 100]))), "what": f"e{k}", "add": add}
            if rnd.random() < 0.25:
                e["set"] = {"flag": "yes"}
            if not add:
                e.pop("add")
                e["set"] = {"flag": "yes"}
            evs.append(e)

        def broken(es, day):
            n = lambda f, w: sum(e.get("add", {}).get(f, 0) for e in es if day - timedelta(days=w) < date.fromisoformat(e["on"]) <= day)
            on = any("set" in e for e in es if date.fromisoformat(e["on"]) <= day)
            return n("x", 30) >= 50 or (n("y", 90) >= 20 and n("x", 30) >= 10) or (on and n("y", 90) >= 5)
        day = next((d for d in sorted(date.fromisoformat(e["on"]) for e in evs) if broken(evs, d)), None)
        if day is None:
            want.append(None)
        else:
            es = [e for e in evs if date.fromisoformat(e["on"]) <= day]
            sets = []
            for n in range(1, len(es) + 1):
                for c in combinations(es, n):
                    if broken(c, day) and not any(broken(d, day) for m in range(n) for d in combinations(c, m)):
                        sets.append(frozenset(e["what"] for e in c))
            want.append((str(day), set(sets), {e["what"] for e in es if not broken([f for f in es if f is not e], day)}))
        plans.append(("path", {"text": law, "facts": {"done": "no", "flag": "no", "x": 0, "y": 0}, "plan": evs, "proofs": True}))
    got, wrong, several = calls(*plans), [], 0
    for q, w, g in zip(plans, want, got):
        b = (g.get("breaches") or [None])[0]
        have = b and (b["on"], {frozenset(e["event"] for e in s) for s in b["causes"]["sets"]}, {e["event"] for e in b["causes"]["but_for"]})
        several += bool(b and len(b["causes"]["sets"]) > 1)
        if (have or None) != w or (b and not (b["causes"]["every_set"] and b["causes"]["proofs"])):
            wrong.append((q[1]["plan"], w, have or g))
    test("causes of 70 plans: every smallest set and every but-for cause, against brute force", not wrong and several > 5, (several, wrong[:1]))
    two = {"workforce": 200, "aggregate_hours": "yes", "site_staff": 150, "shutdown": "no", "separate_causes": "no", "natural_disaster": "no", "unforeseeable": "no", "notice_days": 0}
    r = calls(("path", {"law": "warn", "facts": two, "plan": [{"on": "2027-01-11", "what": w, "add": {"losses_30": n, "losses_90": n}} for w, n in (("Austin", 60), ("Boston", 55), ("Reno", 2))]}))[0]
    c = r["breaches"][0]["causes"]
    test("two layoffs that were each enough: both are causes, and neither is a but-for cause", sorted(s[0]["event"] for s in c["sets"]) == ["Austin", "Boston"] and not c["but_for"], c)


def moved_dates():
    law = 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\nfact d "the first day" : date, ask "?".\nfact e "the last day" : date, ask "?".\ndefine r "r is so" or "r is not so" : yes or no.\n  §1 of a "w"\n    yes if e before [d + 4 years] and e after [d + 5 years].\n  otherwise no.\n'
    law += 'claim never "no day is before the one and after the other" : then not r.\nclaim year "a year is at least 362 days" : then [[d + 12 months] - d] >= 362 days.\nclaim leap "a year is at most 365 days" : then [[d + 12 months] - d] <= 365 days.\n'
    r = calls(("check", {"text": law}))[0]
    got = {c["id"]: c["status"] for c in r["claims"]}
    test("dates moved by months are compared for every date", got["never"] == got["year"] == "proved" and got["leap"] != "proved", r.get("claims", r))


def small_things():
    head = 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\n'
    law = head + 'fact size "the size" : one of "small" or "more than half", ask "?".\ndefine r "r is so" or "r is not so" : yes or no.\n  §1 of a "w"\n    yes if size is "more than half".\n  otherwise no.\n'
    r = calls(("ask", {"text": law, "facts": {"size": "more than half"}, "want": ["r"]}))[0]
    test("an option may begin with “more than”", r.get("answers", [{}])[0].get("status") == "settled", r)
    law = head + 'fact p "the pay (gross)" : money, ask "?".\ndefine r "r is so" or "r is not so" : yes or no.\n  §1 of a "w"\n    yes if p > $5.\n  otherwise no.\n'
    r = calls(("check", {"text": law}))[0]
    test("check says when a law cannot be written in both forms", any(f["kind"] == "one form only" and "the pay (gross)" in f["say"] for f in r.get("findings", [])), r)
    ids = [x["id"] for x in calls(("laws", {}))[0]["laws"]]
    commas, wrong = 0, []
    for d in calls(*[("laws", {"law": x}) for x in ids]):
        for f in d["facts"] + d["conclusions"]:
            choice = f["kind"].startswith("one of: ")
            if choice != ("options" in f) or (choice and f["kind"] != "one of: " + ", ".join(f["options"])):
                wrong.append((d["id"], f))
            commas += any(", " in o for o in f.get("options", []))
    test("every choice gives its options as a list, also options with commas", commas > 10 and not wrong, (commas, wrong[:2]))
    needs = [n for a in ask("de_inspection", {})["answers"] for n in a.get("needs", []) if n["name"] == "wanted"]
    said = {f["name"]: f for f in calls(("laws", {"law": "de_inspection"}))[0]["facts"]}["wanted"]["options"]
    test("a question to ask gives the same options, and each can be given back", needs and all(n["options"] == said for n in needs)
         and all("error" not in r for r in calls(*[("ask", {"law": "de_inspection", "facts": {"wanted": o}}) for o in said])), (said, needs))


def versions_that_clash():
    """Two versions that are silent or contradict themselves in places, against a list of all values: a change is a value that one allows and the other does not."""
    r, head = random.Random(5), 'law t "T" of "United States".\nsource a "A" url "https://example.org" file "none".\nfact x "the size" : count, ask "?".\n'
    every, reqs, want = range(30), [], []
    for _ in range(120):
        def version():
            return [(lo, lo + r.randrange(6), r.randrange(1, 5)) for lo in (r.randrange(12) for _ in range(r.randrange(1, 4)))]
        def text(cs):
            return head + 'define y "the result" : count.\n' + "".join(f'  §{k} of a "w"\n    is {v} if x >= {lo} and x <= {hi}.\n' for k, (lo, hi, v) in enumerate(cs, 1)) + "  otherwise silent.\n"
        def gives(cs, x):
            return {v for lo, hi, v in cs if lo <= x <= hi} or set(every)
        old = version()
        new = r.sample(old, len(old)) if r.random() < 0.2 else [c if r.random() < 0.7 else version()[0] for c in old]
        pairs = [(u, v) for x in every for o, n in [(gives(old, x), gives(new, x))] for u in o for v in n if v not in o or u not in n]
        reqs.append(("check", {"text": text(old), "against": text(new)}))
        want.append((any(u < v for u, v in pairs), any(u > v for u, v in pairs)))
    wrong = []
    for q, w, rep in zip(reqs, want, calls(*reqs)):
        row = rep["conclusions"][0]
        have = (False, False) if row["same"] else tuple({"yes": True, "never": False}.get(row[k]) for k in ("more", "less"))
        if have != w:
            wrong.append((w, row, q))
    test("two versions that are silent or contradict themselves in places: what changed", not wrong and 10 < sum(w == (False, False) for w in want) < 90, wrong[:1])
    reqs, want = [], []
    for _ in range(40):
        years, day, off = r.randrange(16, 80), f"{r.randrange(2000, 2030)}-{r.randrange(1, 13):02}-{r.randrange(1, 29):02}", r.choice([0, 0, 1, -1])
        other = r.choice(["2000-01-01", "1990-06-15"])
        born = f"{int(day[:4]) - years}{day[4:]}"
        by = str(datetime.date.fromisoformat(born) + datetime.timedelta(days=off))
        def text(cond):
            return head.replace('fact x "the size" : count', 'fact b "the birthday" : date') + f'define y "the result" : count.\n  §1 of a "w"\n    is 3 if {cond}.\n  §2 of a "w"\n    is 4 if b after {other}.\n  otherwise is 5.\n'
        reqs.append(("check", {"text": text(f"months from b to {day} >= {years} years"), "against": text(f"b on_or_before {by}")}))
        want.append(off == 0)
    got = [x["conclusions"][0] for x in calls(*reqs)]
    test("a rule in years of age and the same rule in birthdays are the same, and a day more or less is not", all(g["same"] == w and (w or "yes" in (g["more"], g["less"])) for g, w in zip(got, want)), [(g, q) for g, w, q in zip(got, want, reqs) if g["same"] != w or not (w or "yes" in (g["more"], g["less"]))][:3])


def guide():
    said = text("docs/LANGUAGE.md")
    real = re.sub(r"\s+", " ", "".join(open(os.path.join(d, f), errors="ignore").read() for top in ("examples", "sources") for d, _, fs in os.walk(os.path.join(HOME, top)) for f in fs if f.endswith((".law", ".txt"))))
    blocks = re.findall(r"^```\n(.*?)^```", said, re.S | re.M)
    pins = [q for b in blocks for q in re.findall(r'§\S+ of \w+ "([^"]*)"', b) + re.findall(r'^overruled .*"([^"]*)"', b, re.M) if q not in ("…", "words quoted from the source")]
    lost = [q for q in pins if q not in real]
    test(f"the {len(pins)} quotes in the guide are real", len(pins) > 10 and not lost, lost)


def fractions():
    """The search counts in 64 bits where it can. Its fractions against Lean's own, with numbers around the places where that ends."""
    p = subprocess.run(["lake", "env", "lean", "--run", "tests/fractions.lean"], cwd=HOME, capture_output=True, text=True)
    m = re.search(r"(\d+) pairs, (\d+) wrong, (\d+) products too big", p.stdout)
    test("the quick fractions agree with Lean's own", bool(m) and int(m[1]) >= 60000 and m[2] == "0" and 0 < int(m[3]) < int(m[1]), p.stdout + p.stderr)


def first_questions():
    """Nobody waits long for the first question about a law. The limit is far above what most take (under half a second), so that only a slow law fails.
    Time of the processor is measured and not the clock, because other tests run at the same time. The shared machines of GitHub take about four times as long."""
    limit = 30 if os.environ.get("CI") else 8
    p = subprocess.Popen([BIN, "lines"], cwd=HOME, env={**os.environ, "EAGLE_HOME": HOME}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
    def used():
        t = subprocess.run(["ps", "-o", "time=", "-p", str(p.pid)], capture_output=True, text=True).stdout.strip().replace("-", ":").split(":")
        return sum(float(x) * 60 ** i for i, x in enumerate(reversed(t[-3:])))
    def one(tool, args):
        t = used()
        p.stdin.write(json.dumps({"tool": tool, "args": args}) + "\n")
        p.stdin.flush()
        line = p.stdout.readline()
        return json.loads(line), used() - t
    laws = [x["id"] for x in one("laws", {})[0]["laws"]]
    took = sorted(((one("ask", {"law": x})[1], x) for x in laws), reverse=True)
    p.stdin.close()
    p.wait()
    test(f"the first question about each of the {len(laws)} laws comes within {limit} seconds", len(laws) > 80 and 0.1 < took[0][0] < limit, took[:3])
    if "-v" in sys.argv:
        print("slowest first questions:", ", ".join(f"{x} {t:.2f} s" for t, x in took[:5]))


PARTS = [first_questions, fractions, schedules, lists, causes, moved_dates, small_things, versions_that_clash, guide, loading, reports_elsewhere, wording, versions, layers, courts, repaired]

if __name__ == "__main__":
    def go(f):
        try:
            f()
        except Exception as e:
            test(f.__name__, False, repr(e))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(go, PARTS))
    print(f"{len(failed)} of {count} failed" if failed else f"{count} checks of the engine passed")
    sys.exit(1 if failed else 0)

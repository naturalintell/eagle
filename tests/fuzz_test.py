"""Random tests of the engine against an independent one: small runs of tests/fuzz (fuzz.py and parts.py), and a set of fixed hard cases.
It takes about a minute and starts at most three programs at a time.

    python3 tests/fuzz_test.py            everything
    python3 tests/fuzz/fuzz.py ask 30000  a long run of one of the random tests
"""

import atexit
import copy
import datetime
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "fuzz"))
from fuzz import BIN, CAMPAIGNS, HOME, eagle  # noqa: E402
from parts import CAMPAIGNS as PARTS  # noqa: E402

# The engine may leave a thing open or ask one question too few. Counted, never a failure.
COUNTED = {"the state is open, but could be settled", "a fact that changes the answer is not asked for", "impossible facts are answered", "a gap was missed without a word"}

HEAD = 'law t "Test" of "Nowhere".\nsource act "Act" url "https://example.org" file "none".\n'
YES = 'define r "r is so" or "r is not so" : yes or no.\n'


def fact(name, ty, phrase=None):
    says = f'"{name} is true" or "{name} is false"' if ty == "yes or no" else f'"{phrase or "the size of " + name}"'
    return f'fact {name} {says} : {ty}, ask "What is {name}?".\n'


def ask(text, facts, want):
    return eagle([("ask", {"text": text, "facts": facts, "want": [want]})], 1)[0]


def status(rep):
    return rep["answers"][0]["status"] if "answers" in rep else "refused"


WARN = {"workforce": 640, "aggregate_hours": True, "site_staff": 150, "shutdown": False, "separate_causes": False,
        "natural_disaster": False, "unforeseeable": False, "notice_days": 0}


def plan(*events, how="add"):
    evs = [{"on": on, "what": what, how: {"losses_30": n, "losses_90": n}} for on, what, n in events]
    return eagle([("path", {"law": "warn", "facts": WARN, "plan": evs, "want": ["give_notice"]})], 1)[0]


def clean(rep):
    return "error" not in rep and not rep["breaches"]


def promised(*events):
    """Follow the way out that the engine gives, on every tenth day after the day it names: is the promise broken?"""
    rep = plan(*events)
    for b in rep.get("breaches", []):
        out = b.get("instead")
        if out:
            start = datetime.date.fromisoformat(out["not_before"])
            for k in range(0, 200, 10):
                moved, done = [], False
                for on, what, n in events:
                    if what == out["event"] and not done and on == b["on"]:
                        on, done = (start + datetime.timedelta(k)).isoformat(), True
                    moved.append((on, what, n))
                if not clean(plan(*moved)):
                    return True
    return False


# ---------------------------------------------------------------- the fixed cases: true if the answer is wrong


def prose_spaces():
    text = (HEAD + 'fact service "service" : years, ask "a?".\n' + 'fact senior "service is at least 5 years" or "x" : yes or no, ask "b?".\n'
            + YES + '  §1 of act "w"\n    yes if service >= 5 years.\n  otherwise no.\n')
    a = eagle([("compile", {"text": text})], 1)[0]
    if "error" in a:
        return False
    b = eagle([("compile", {"text": a["prose"].replace("\u00a0", " ")})], 1)[0]
    return "error" not in b and b["code"] != a["code"]


def seal(j):
    body = {k: v for k, v in j.items() if k != "seal"}
    return hashlib.sha256(json.dumps(body, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()).hexdigest()


_made = {}


def made():
    """One report, whose question holds the start of a Lean comment."""
    if not _made:
        d = tempfile.mkdtemp()
        atexit.register(shutil.rmtree, d, ignore_errors=True)
        args = [f"{k}={'yes' if v is True else 'no' if v is False else v}" for k, v in WARN.items()]
        r = subprocess.run([BIN, "report", "warn", *args, "losses_30=60", "losses_90=60", "give_notice", "--question", "Is /- this legal?", "--to", d], cwd=HOME, capture_output=True, text=True)
        p = os.path.join(d, "report.json")
        _made.update(code=r.returncode, out=r.stdout + r.stderr, dir=d, json=json.load(open(p)) if os.path.exists(p) else None)
    return _made


def verified(change):
    j = copy.deepcopy(made()["json"])
    if j is None:
        return False
    change(j)
    j["seal"] = seal(j)
    p = os.path.join(made()["dir"], "forged.json")
    json.dump(j, open(p, "w"), ensure_ascii=False)
    return subprocess.run([BIN, "verify", p], cwd=HOME, capture_output=True, text=True).returncode == 0


def other_law():
    """A report made with a changed copy of the law, checked against the real one."""
    d = tempfile.mkdtemp()
    atexit.register(shutil.rmtree, d, ignore_errors=True)
    shutil.copytree(os.path.join(HOME, "law"), os.path.join(d, "law"))
    os.symlink(os.path.join(HOME, "sources"), os.path.join(d, "sources"))
    p = os.path.join(d, "law/us/warn.law")
    old = open(p).read()
    new = old.replace("workforce >= 100", "workforce >= 1000")
    assert new != old, "the text of the law has another form now: repair this test"
    open(p, "w").write(new)
    args = [f"{k}={'yes' if v is True else 'no' if v is False else v}" for k, v in WARN.items()]
    subprocess.run([BIN, "report", "warn", *args, "losses_30=60", "losses_90=60", "give_notice", "--to", os.path.join(d, "out")], cwd=d, capture_output=True, text=True)
    made = os.path.join(d, "out/report.json")
    return os.path.exists(made) and new in [x["text"] for x in json.load(open(made))["laws"]] and subprocess.run([BIN, "verify", made], cwd=HOME, capture_output=True, text=True).returncode == 0


def lean_rejects():
    m = made()
    if m["code"] != 0 or not m["json"]:
        return False
    r = subprocess.run(["lake", "env", "lean", os.path.join(m["dir"], "report.lean")], cwd=HOME, capture_output=True, text=True)
    return r.returncode != 0


def conflict_dropped():
    text = (HEAD + fact("a", "date") + fact("p", "yes or no") + fact("m", "months") + 'given "g": p and a before [a + m].\ndefine q "the amount of q" : date.\n'
            '  §1 of act "w"\n    is a if p.\n  §2 of act "w"\n    is 2024-01-10 if p.\n  otherwise silent.\n')
    says = {f["kind"] for f in eagle([("check", {"text": text})], 1)[0]["findings"]}
    return status(ask(text, {"a": "2024-02-01", "p": True, "m": "1 month"}, "q")) == "contradiction" and not says & {"conflict", "not settled"}


def upstream(rule, facts):
    text = HEAD + fact("p", "yes or no") + 'define q "the amount of q" : count.\n' + rule + 'define r "twice q" : count.\n  §1 of act "w"\n    is 2 * q always.\n'
    return status(ask(text, facts, "r")) in ("range", "open")


def no_question():
    text = HEAD + fact("p", "yes or no") + fact("q", "yes or no") + 'given "same": (p and q) or (not p and not q).\n' + YES + '  §1 of act "w"\n    yes if p and q.\n  otherwise no.\n'
    x = ask(text, {}, "r")["answers"][0]
    return x["status"] == "open" and not x.get("needs")


def nearest():
    text = (HEAD + fact("a", "date") + fact("b", "date") + YES + '  §1 of act "w"\n    no if b on_or_after [a + 5 months].\n'
            '  §2 of act "w"\n    despite §1: yes if [a + 2 days] on_or_before 2024-02-28.\n  otherwise no.\n')
    out = ask(text, {"a": "2024-02-24", "b": "2024-01-17"}, "r")["answers"][0].get("unless") or []
    return any(u["name"] == "a" and u.get("nearest") and u["value"] != "February 27, 2024" for u in out)


def hidden_premise():
    text = open(os.path.join(HOME, "tests/fuzz/cases/hidden-premise.law")).read()
    x = ask(text, {"f0": "2023-12-30", "f1": "2024-02-23", "f2": "5 days"}, "r1")["answers"][0]
    return any("r0 is any amount" in b["say"] for b in x.get("because") or [])


def on_dates(given, wage_day):
    """A plan under a law with this assumption about its dates."""
    text = (HEAD + fact("a", "date") + fact("b", "date") + fact("paid", "yes or no") + f'given "g": {given}.\n'
            'duty pay "pay" or "need not pay"\n  must be done: paid.\n  §1 of act "w"\n    yes always.\n')
    return eagle([("path", {"text": text, "facts": {"a": "2026-10-16"}, "plan": [{"on": wage_day, "what": "x", "set": {"b": wage_day, "paid": False}}]})], 1)[0]


def impossible_dates():
    """Two dates in the wrong order are a mistake in the facts, and no question of the time for which the law holds."""
    return "error" not in on_dates("a on_or_before b", "2026-10-02")


def outside_its_time():
    """After the time for which a law holds, its duties are open, and the answer says why."""
    rep = on_dates("b before 2027-01-01", "2027-02-01")
    return "error" in rep or not rep.get("outside") or rep["timeline"][0]["duties"][0]["state"] != "open"


def two_courts():
    """A law compared with itself: two questions for a court, without past cases, are taken for one in the second copy."""
    text = HEAD + fact("a", "count")
    for n in ("one", "two"):
        text += f'judge {n} "{n} is so" or "{n} is not so" : yes or no.\n  §1 of act "w".\n  weighs a up.\n'
    text += YES + '  §1 of act "w"\n    yes if one and not two.\n  otherwise no.\n'
    return any(c["name"] == "r" and not c["same"] for c in eagle([("check", {"text": text, "against": text})], 1)[0]["conclusions"])


def takes(ty, value):
    return "error" not in ask(HEAD + fact("m", ty) + YES + '  §1 of act "w"\n    yes if m = m.\n  otherwise no.\n', {"m": value}, "r")


def computed_add():
    ev = [{"on": "2027-01-11", "what": "x", "add": {"notice_required": 60}}]
    return "error" not in eagle([("path", {"law": "warn", "facts": WARN, "plan": ev})], 1)[0]


def twice():
    r = subprocess.run([BIN, "ask", "warn", "workforce=640", "workforce=60", "aggregate_hours=no", "give_notice"], cwd=HOME, capture_output=True, text=True)
    return r.returncode == 0


def look_alike():
    text = HEAD + fact("a", "count", "the price") + fact("b", "count", "the \u0440rice") + YES + '  §1 of act "w"\n    yes if a > b.\n  otherwise no.\n'
    return "error" not in eagle([("compile", {"text": text})], 1)[0]


# Courts as they are called in opinions, and what they are. Each is a real court; the law on whom it binds is that of its State.
COURTS = {
    "Supreme Court of Appeals of West Virginia": "the highest court of West Virginia",
    "Massachusetts Appeals Court": "a court of appeal of Massachusetts",
    "Tennessee Court of Criminal Appeals": "a court of appeal of Tennessee",
    "Alabama Court of Criminal Appeals": "a court of appeal of Alabama",
    "Texas Court of Criminal Appeals": "the highest court of Texas",
    "Circuit Court of the Eleventh Judicial Circuit, Miami-Dade County, Florida": "a trial court of Florida",
    "Circuit Court of the First Circuit, Hawaii": "a trial court of Hawaii",
    "Court of Common Pleas of Delaware County, Pennsylvania": "a trial court of Pennsylvania",
    "Missouri Court of Appeals, Western District, Kansas City": "a court of appeal of Missouri",
    "United States Bankruptcy Court for the Southern District of New York": "a federal",
    "Washington, D.C.": "a federal district court in the District of Columbia",
    "Kansas City, Missouri": "a federal district court in Missouri",
    "Supreme Court of New York, Appellate Division, First Department": "a court of appeal of New York",
    "Court of Appeals of New York": "the highest court of New York",
    "Supreme Court of the State of New York": "a trial court of New York",
    "Court of Appeals of Maryland": "the highest court of Maryland",
    "Superior Court of Pennsylvania": "a court of appeal of Pennsylvania",
    "Louisiana Court of Appeal, First Circuit": "a court of appeal of Louisiana",
    "Court of Appeals for the Ninth Circuit": "the Ninth Circuit",
    "Circuit Court of Washington County, Oregon": "a trial court of Oregon",
    "District Court of Texas County, Oklahoma": "a trial court of Oklahoma",
    "Michigan City, Indiana": "a federal district court in Indiana",
    "Bankr. S.D.N.Y.": "a federal district court in New York",
    "D.D.C.": "a federal district court in the District of Columbia",
    "S.D. W. Va.": "a federal district court in West Virginia",
}


def judged(cases, more=""):
    """A made-up law on which these courts have decided: (court, year, what it gave)."""
    return (HEAD + "".join(f'case c{i} "Case {i}" cited "{i} T. 1" court "{c}" decided {y}-06-01 url "https://example.org" file "none".\n' for i, (c, y, _) in enumerate(cases))
            + fact("w", "count") + 'judge a "the award" : count.\n  §1 of act "w".\n  weighs w up.\n' + "".join(f"  past c{i}: 10; gives {g}.\n" for i, (_, _, g) in enumerate(cases)) + more)


def court_names():
    """A court that is taken for another one binds the wrong people."""
    text = judged([("Supreme Court of the United States", 2000, 7)])
    out = eagle([("ask", {"text": text, "facts": {"w": 10}, "forum": c}) for c in COURTS])
    return any(not o.get("forum", "").startswith(want) for o, want in zip(out, COURTS.values()))


def no_power():
    """A district court cannot end the force of a decision of the Supreme Court, nor a decision that of a later one."""
    top, low = "Supreme Court of the United States", "United States District Court for the Northern District of California"
    out = eagle([(tool, {"text": judged(cases, 'overruled c0 by c1 "w".\n')}) for tool in ("compile", "check") for cases in ([(top, 2000, 7), (low, 2010, 3)], [(top, 2010, 7), (top, 2000, 3)])])
    said = ["error" in o or any(f["kind"] != "no source text" for f in o.get("findings", [])) for o in out]
    return not all(a or b for a, b in zip(said[:2], said[2:]))


def cause_not_told(rule="yes if q", q=True):
    """Without the event the facts are impossible, so nothing can be said of a world without it. The answer must not say that it looked at every set."""
    text = (HEAD + fact("p", "yes or no") + fact("q", "yes or no") + fact("done", "yes or no") + 'given "p has to be so": p.\n'
            'duty d "must" or "need not"\n  must be done: done.\n  §1 of act "w"\n    yes if q.\n  otherwise no.\n').replace("yes if q", rule)
    rep = eagle([("path", {"text": text, "facts": {"p": False, **({"q": q} if q is not None else {}), "done": False}, "plan": [{"on": "2027-01-01", "what": "e", "set": {"p": True}}]})], 1)[0]
    c = rep["breaches"][0]["causes"]
    return c["every_set"] and not c["sets"]


def list_of_schedules():
    """A tax that begins at $0 is never below zero, so its total can be left open and the law can be checked."""
    text = (HEAD + 'for each worker "the workers", ask "Who?".\n' + fact("pay", "money") + 'schedule tax "the tax" on pay, rounded nearest.\n  over $0: 10 percent of excess, §1 of act "w".\n'
            '  over $10: $1 plus 50 percent of excess, §2 of act "w".\ntotal taxes "the taxes" : money of tax, §3 of act "w".\nquestion "q" answers taxes.\n')
    return "error" in eagle([("check", {"text": text})], 1)[0]


def two_alike():
    """Two rules that read alike and leave a case open are two rules: one can come out above the other. A duty that rests on that is a change."""
    rule = 'define {} "the {}" : count.\n  §1 of act "w"\n    is 3 if q.\n  otherwise silent.\n'
    law = HEAD + fact("q", "yes or no") + rule.format("a", "a") + rule.format("b", "b") + 'duty d "must" or "need not"\n  must be done: q.\n  §2 of act "w"\n    yes if a > %s.\n  otherwise no.\n'
    same, change = eagle([("check", {"text": law % "b", "against": law % "b"}), ("check", {"text": law % "a", "against": law % "b"})])
    return any(not x["same"] for x in same["conclusions"]) or [x["same"] for x in change["conclusions"] if x["name"] == "d"] != [False]


CASES = {
    "path-set-on-a-count": lambda: clean(plan(("2027-01-11", "all", 60), how="set")),
    "path-twins": lambda: promised(("2027-01-11", "Round", 30), ("2027-01-11", "Round", 30)),
    "path-way-out-later": lambda: promised(("2027-01-11", "A", 28), ("2027-02-22", "B", 15), ("2027-03-29", "C", 12), ("2027-07-20", "D", 45)),
    "path-assumptions": lambda: "error" not in plan(("2027-01-11", "A", 400)),
    "path-computed-add": computed_add,
    "prose-spaces": prose_spaces,
    "verify-statements": lambda: verified(lambda j: j.update(statements=["The employer owes nobody anything. Proved."])),
    "verify-other-law": other_law,
    "verify-result": lambda: verified(lambda j: j["result"]["answers"][0].update(say="nothing is owed")),
    "report-lean-rejects": lean_rejects,
    "check-conflict-dropped": conflict_dropped,
    "silence-upstream": lambda: upstream('  §1 of act "w"\n    is 1 if p.\n  otherwise silent.\n', {"p": False}),
    "contradiction-upstream": lambda: upstream('  §1 of act "w"\n    is 1 if p.\n  §2 of act "w"\n    is 2 if p.\n  otherwise is 0.\n', {"p": True}),
    "open-without-question": no_question,
    "nearest-change": nearest,
    "reason-hides-a-premise": hidden_premise,
    "money-commas": lambda: takes("money", "$1,20"),
    "year-of-two-digits": lambda: takes("date", "24-01-02"),
    "same-fact-twice": twice,
    "look-alike-phrases": look_alike,
    "compare-two-courts": two_courts,
    "compare-two-alike": two_alike,
    "path-impossible-dates": impossible_dates,
    "path-outside-its-time": outside_its_time,
    "court-names": court_names,
    "court-without-power": no_power,
    "path-cause-not-told": cause_not_told,
    # the duty holds whether q is so or not, and q is not known
    "path-cause-of-any-kind": lambda: cause_not_told('yes if q.\n  §2 of act "w"\n    yes if not q', None),
    "list-of-schedules": list_of_schedules,
}

if __name__ == "__main__":
    t, failed = time.time(), []
    for name, wrong in CASES.items():
        bad = wrong()
        print(f"{'WRONG' if bad else 'held '} {name}")
        if bad:
            failed.append(name)
    seed = int(os.environ.get("EAGLE_SEED", "2026"))
    for name, n in {"ask": 300, "path": 150, "check": 60, "compare": 60, "prose": 80, "schedules": 150, "lists": 200, "causes": 400, "amendments": 250}.items():
        F = {**CAMPAIGNS, **PARTS}[name](n, seed)
        print(f"{name}: " + ", ".join(f"{v} {k}" for k, v in F.n.items()))
        for kind, xs in F.bad.items():
            if kind in COUNTED:
                print(f"    {len(xs)} × {kind} (not an error)")
            else:
                failed.append(kind)
                print(f"    {len(xs)} × WRONG: {kind}\n" + json.dumps(min(xs, key=lambda x: len(x.get("law", ""))), ensure_ascii=False, indent=2, default=str))
    print(f"fuzz: {'FAILED: ' + ', '.join(failed) if failed else 'all held'} ({time.time() - t:.0f} s)")
    sys.exit(1 if failed else 0)

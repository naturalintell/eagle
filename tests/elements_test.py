#!/usr/bin/env python3
"""Rights, powers, permissions, exemptions, penalties, legal effects, procedures and meanings: what they say in every reply, which of their
acts conflict, and clauses without the official words. Run on its own or by tests/run.py."""

import json, os, re, subprocess, sys, tempfile, time

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
failed, count = [], 0


def test(name, ok, detail=""):
    global count
    count += 1
    if not ok:
        failed.append(name)
        print("FAILED  " + name + (f": {str(detail)[:1200]}" if detail != "" else ""))


def eagle(*args, stdin=None):
    return subprocess.run([BIN, *args], cwd=HOME, input=stdin, capture_output=True, text=True, env={**os.environ, "EAGLE_HOME": HOME})


def calls(*requests):
    out = eagle("lines", stdin="".join(json.dumps({"tool": t, "args": a}) + "\n" for t, a in requests)).stdout
    return [json.loads(l) for l in out.strip().split("\n")]


HEAD = '''law t "Test" of "Nowhere".
source s "29 U.S.C. § 2612" url "https://example.org" file "sources/us-ca/federal/usc-29-2612.txt".
fact able "the person is able" or "the person is not able" : yes or no, ask "Able?".
fact strike "there is a strike" or "there is no strike" : yes or no, ask "Strike?".
fact given_ "the leave is given" or "the leave is not given" : yes or no, ask "Given?".
fact drives "the person drives" or "the person does not drive" : yes or no, ask "Drives?".
fact drunk "the person is drunk" or "the person is sober" : yes or no, ask "Drunk?".
fact days "the days asked for" : count, ask "Days?".
fact on_day "the day" : date, ask "Day?".
'''


def item(kind, name, whose, act, *clauses, quote="12 workweeks", other="no"):
    out = [f'{kind} {name} "{name} is there" or "{name} is not there"{" " + whose if whose else ""}' + (" : yes or no." if kind == "define" else ".")]
    if act:
        out.append(f"  {act}.")
    out += [f'  §{i + 1} of s "{quote}"\n    {c}.' for i, c in enumerate(clauses)]
    return "\n".join(out) + f"\n  otherwise {other}.\n"


ACTS = [("right", "must"), ("power", "may"), ("permission", "may"), ("exemption", "may")]
OTHERS = [("penalty", 'for "the employer" toward "the person"'), ("effect", 'for "the person"'), ("procedure", 'for "the person" toward "the court"'), ("meaning", 'of "leave"')]
HELD = 'held by "the person" against "the employer"'
TITLES = {
    "right": "Right of the person against the employer", "power": "Power of the person against the employer", "permission": "Permission for the person against the employer",
    "exemption": "Exemption of the person against the employer", "penalty": "Penalty for the employer toward the person", "effect": "Legal effect for the person",
    "procedure": "Procedure for the person toward the court", "meaning": "Meaning of “leave”",
}


def forms():
    """All eight kinds in both forms, and what a mistake is told."""
    text = HEAD + "".join(item(k, "e_" + k, HELD, f"{m} be done: given_", "yes if able") for k, m in ACTS) + "".join(item(k, "e_" + k, w, None, "yes if able") for k, w in OTHERS)
    text += item("right", "bare_right", 'held by "the person"', None, "yes always") + item("effect", "unquoted", 'for "the person"', None, "yes if able", quote="")
    x = calls(("compile", {"text": text}))[0]
    test("all eight kinds compile", x.get("ok") and x["steps"] == 11, x)
    y, z = calls(("compile", {"text": x["prose"]}), ("compile", {"text": x["prose"].replace("\u00a0", " ")}))
    test("the prose is read as the same law", y["code"] == z["code"] == x["code"], y)
    for line in ["Right: e_right is there, held by “the person”, against “the employer”.", "What must be done: the leave is given.", "What may be done: the leave is given.",
                 "Penalty: e_penalty is there, for “the employer”, toward “the person”.", "Meaning: e_meaning is there, of the term “leave”.", "Legal effect: e_effect is there, for “the person”."]:
        test("in prose: " + line, line in x["prose"].replace("\u00a0", " "), x["prose"][-3000:])

    for what, bad, word in [
        ("a penalty with an act", item("penalty", "e", 'for "x"', "must be done: able", "yes always"), "no line for what must or may be done"),
        ("a meaning with an act", item("meaning", "e", 'of "x"', "may be done: able", "yes always"), "no line for what must or may be done"),
        ("a permission with a must", item("permission", "e", 'held by "x"', "must be done: able", "yes always"), "`may be done: …`"),
        ("a right with a may", item("right", "e", 'held by "x"', "may be done: able", "yes always"), "`must be done: …`"),
        ("a right of nobody", item("right", "e", "", None, "yes always"), "`held by`"),
        ("a penalty held by somebody", item("penalty", "e", 'held by "x"', None, "yes always"), "`for`"),
        ("a meaning of nothing", item("meaning", "e", "", None, "yes always"), "the term that is defined"),
        ("empty words for the holder", item("right", "e", 'held by " "', None, "yes always"), "say in words whose right"),
        ("a breach of a power", item("power", "e", 'held by "x"', "may be done: able", "yes always") + item("define", "f", "", None, "yes if breach of e"), "is not a duty"),
        ("a breach of a right without an act", item("right", "e", 'held by "x"', None, "yes always") + item("define", "f", "", None, "yes if breach of e"), "say in the right what must be done"),
    ]:
        r = calls(("compile", {"text": HEAD + bad}))[0]
        test(what + " is refused in clear words", word in r.get("error", ""), r)


def replies():
    """The kind and the holder in ask, path, rule, table, laws, export and the report; a right that is not honored is a broken duty."""
    law = HEAD + item("right", "leave", HELD, "must be done: given_", "yes if able") + item("duty", "plain", "", "must be done: given_", "yes if able") + \
        item("penalty", "fine", 'for "the employer"', None, "yes if breach of leave") + item("power", "ask_day", HELD, "may be done: days <= 3", "yes if able")
    no, yes, open_ = [calls(("ask", {"text": law, "facts": f, "want": ["leave", "plain", "fine", "ask_day"]}))[0]["answers"]
                      for f in ({"able": True, "given_": False, "days": 2}, {"able": True, "given_": True}, {"able": True})]
    test("a right that is not honored", no[0]["say"] == "leave is there, and this right is not honored" and no[0]["duty"]["verdict"] == "broken", no[0])
    test("a right that is honored", yes[0]["say"] == "leave is there, and this right is honored" and yes[0]["duty"]["verdict"] == "kept", yes[0])
    test("a right that is open asks for the act", open_[0]["status"] == "open" and [n["name"] for n in open_[0]["needs"]] == ["given_"], open_[0])
    test("a duty says what it said before", no[1]["say"] == "plain is there, and has not done so" and "element" not in no[1], no[1])
    test("a penalty rests on the broken right", no[2]["say"] == "fine is there" and yes[2]["say"] == "fine is not there", no[2])
    test("the answer names kind, holder and other side", no[0]["element"] == {"kind": "right", "title": TITLES["right"], "who": "the person", "toward": "the employer", "mustBe": "the leave is given"}, no[0]["element"])
    test("the step says what may be done", no[3]["element"]["mayBe"] == "the days asked for is at most 3" and no[3]["steps"][-1]["may"]["is"] == "yes", no[3])
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "t.law")
        open(f, "w").write(law)
        t = eagle("ask", f, "leave", "ask_day", "able=yes", "given_=no", "days=2")
    test("the text names them too", TITLES["right"] in t.stdout and "Power of the person against the employer; what may be done: the days asked for is at most 3" in t.stdout, t.stdout + t.stderr)

    facts = {"fifty": True, "near_50": 80, "hired_on": "2024-01-01", "leave_from": "2026-10-01", "hours_worked": 1800, "why": "a serious illness of the employee", "asks_note": False}
    p, r, ok, rows, card = calls(
        ("path", {"law": "fmla", "facts": {**facts, "used_weeks": "0 weeks", "leave_granted": True}, "plan": [{"on": "2026-10-01", "what": "refused", "set": {"leave_granted": False}}], "want": ["unpaid_leave"]}),
        ("rule", {"law": "fmla", "facts": facts, "rule": {"leave_granted": "used_weeks < 10"}, "claim": ["not unpaid_leave broken"]}),
        ("rule", {"law": "fmla", "facts": facts, "rule": {"leave_granted": "used_weeks < 12"}, "claim": ["not unpaid_leave broken"]}),
        ("table", {"law": "fmla", "rows": "who,used,ok\nAnn,3,no\nBo,12,no\nCy,2,yes\n", "columns": {"used_weeks": "used", "leave_granted": 'ok = "yes"'}, "facts": facts, "want": ["unpaid_leave"]}),
        ("laws", {"law": "fmla"}))
    title = "Right of an eligible employee against the employer"
    b = p.get("breaches", [{}])[0]
    test("path: the day on which a right is broken", (b.get("on"), b.get("duty"), b.get("element")) == ("2026-10-01", "unpaid_leave", title), p)
    x = r.get("results", [{}])[0]
    test("rule: a rule that breaks a right is shown a case", x.get("status") == "fails" and {"name": "unpaid_leave", "element": title, "value": "applies, and is broken"} in x["case"]["law"], r)
    test("rule: a rule that keeps it holds", ok.get("results", [{}])[0].get("status") == "holds", ok)
    test("table: rows in which a right is broken", [c["name"] for c in rows.get("cases", [])] == ["Ann"] and title in json.dumps(rows, ensure_ascii=False), rows)
    test("laws: the elements by kind", [(e["kind"], e["heading"]) for e in card["elements"]] == [("right", "Rights"), ("power", "Powers"), ("permission", "Permissions"), ("exemption", "Exemptions"),
         ("penalty", "Penalties"), ("effect", "Legal effects"), ("procedure", "Procedures"), ("meaning", "Meanings")] and card["elements"][0]["names"] == ["unpaid_leave", "job_back", "insurance_kept"], card.get("elements"))
    read = eagle("read", "fmla").stdout
    test("read: the elements by kind", "Exemptions (can be asked for with want):\n- key_employee (Exemption of the employer against a highly paid employee)" in read, read[:3000])

    with tempfile.TemporaryDirectory() as d:
        eagle("export", d)
        slots = {s["name"]: s for s in json.load(open(os.path.join(d, "fmla.json")))["slots"] if "name" in s}
        e = slots["unpaid_leave"].get("element", {})
        test("export: kind, holder, other side and act", (e.get("kind"), e.get("who"), e.get("toward"), e["act"]["text"]) == ("right", "an eligible employee", "the employer", "the employer grants the leave"), e)
        test("export: a duty has no such entry", "element" not in slots["no_retaliation"] and slots["unpaid_leave"]["kind"] == slots["no_retaliation"]["kind"] == "duty", slots["no_retaliation"])
        r = eagle("report", "fmla", "unpaid_leave", *[f"{k}={'yes' if v is True else 'no' if v is False else v}" for k, v in facts.items()], "used_weeks=0", "leave_granted=no", "--to", d)
        page = open(os.path.join(d, "report.html")).read()
        v = eagle("verify", os.path.join(d, "report.json"))
        test("report: a broken right, checked again", "this right is not honored" in page and title in page and v.stdout.startswith("VERIFIED"), r.stdout + v.stdout)

    a = item("right", "leave", HELD, None, "yes if able")
    x = calls(("check", {"text": HEAD + a, "against": HEAD + a.replace("the employer", "the State")}))[0]["conclusions"][0]
    test("two versions: another side against whom", x["same"] is False and x["now"].endswith("against the State"), x)


BOTH = "permitted and prohibited"
MUST = "required and prohibited"


def conflicts():
    """Acts that are permitted, required and prohibited at once: found with a situation, and silent where the conditions exclude it."""
    ban = lambda act, *cs: item("duty", "ban", "", "must not be done: " + act, *cs)
    may = lambda kind, act, *cs: item(kind, "may", 'held by "the person"', "may be done: " + act, *cs)
    need = lambda act, *cs: item("duty", "need", "", "must be done: " + act, *cs)
    right = lambda act, *cs: item("right", "need", HELD, "must be done: " + act, *cs)
    rows = [
        ("a permission and a prohibition", may("permission", "given_", "yes if able") + ban("given_", "yes if strike"), [BOTH]),
        ("a power and a prohibition", may("power", "given_", "yes if able") + ban("given_", "yes if strike"), [BOTH]),
        ("an exemption and a prohibition", may("exemption", "given_", "yes if able") + ban("given_", "yes if strike"), [BOTH]),
        ("the prohibition comes first", ban("given_", "yes if strike") + may("permission", "given_", "yes if able"), [BOTH]),
        ("a prohibition written as a duty not to", may("permission", "given_", "yes if able") + need("not given_", "yes if strike"), [BOTH]),
        ("the conditions exclude each other", may("permission", "given_", "yes if not strike") + ban("given_", "yes if strike"), []),
        ("an exception takes the permission away", may("permission", "given_", "yes if able", "despite §1: no if strike") + ban("given_", "yes if strike"), []),
        ("what the law takes for granted excludes it", 'given "never both": not (able and strike).\n' + may("permission", "given_", "yes if able") + ban("given_", "yes if strike"), []),
        ("days exclude it", may("permission", "given_", "yes if on_day before 2026-01-01") + ban("given_", "yes if on_day on_or_after 2026-01-01"), []),
        ("days that overlap by one", may("permission", "given_", "yes if on_day on_or_before 2026-01-01") + ban("given_", "yes if on_day on_or_after 2026-01-01"), [BOTH]),
        ("another act", may("permission", "drives", "yes always") + ban("given_", "yes always"), []),
        ("a limit on the act is no conflict", may("permission", "drives", "yes always") + ban("drives and drunk", "yes always"), []),
        ("up to ten days, and not more than five", may("permission", "days <= 10", "yes always") + ban("days > 5", "yes always"), [BOTH]),
        ("up to five days, and not more than ten", may("permission", "days <= 5", "yes always") + ban("days > 10", "yes always"), []),
        ("an exemption from what must be done", need("given_", "yes if able") + may("exemption", "not given_", "yes if strike"), [BOTH]),
        ("an exemption that the duty makes way for", may("exemption", "not given_", "yes if strike") + need("given_", "yes if able", "despite §1: no if may"), []),
        ("two duties about one act", need("given_", "yes if able") + ban("given_", "yes if strike"), [MUST]),
        ("a right and a prohibition", right("given_", "yes if able") + ban("given_", "yes if strike"), [MUST]),
        ("two duties that never meet", need("given_", "yes if not strike") + ban("given_", "yes if strike"), []),
        ("more than five, and not more than three", need("days > 5", "yes if able") + ban("days > 3", "yes if strike"), [MUST]),
        ("more than three, and not more than five", need("days > 3", "yes if able") + ban("days > 5", "yes if strike"), []),
        ("a permission without an act", item("permission", "may", 'held by "the person"', None, "yes always") + ban("given_", "yes always"), []),
    ]
    for (name, _, want), r in zip(rows, calls(*[("check", {"text": HEAD + t, "proofs": True}) for _, t, _ in rows])):
        got = r.get("findings", [r])
        test("acts: " + name, [f.get("kind") for f in got] == want, got)
        if want and got and "example" in got[0]:
            so = {x["name"]: x["value"] for x in got[0]["example"]["so"]}
            two = got[0]["where"].split(" and ")
            test("acts: " + name + ": in the situation shown both apply", [so.get(x) for x in two] == ["yes", "yes"], got[0])
            test("acts: " + name + ": that both cannot be kept is proved", want != [MUST] or "proof" in got[0], got[0])

    # the one in the act itself: without the clause that lets the exemption go first, the right and the exemption conflict
    law = open(os.path.join(HOME, "law/us/fmla.law")).read()
    cut = re.sub(r"\n  §2614\(b\)\(1\) of s2614 \"An employer may deny[^\n]*\n[^\n]*no if key_employee\.", "", law)
    a, b = calls(("check", {"text": law}), ("check", {"text": cut}))
    test("fmla: no conflict", a["findings"] == [], a["findings"])
    test("fmla: the exemption for key employees needs its exception", cut != law and [(f["kind"], f["where"]) for f in b["findings"]] == [(BOTH, "key_employee and job_back")], b["findings"])


def unquoted():
    """A clause that names its provision without the official words."""
    law = HEAD + item("right", "leave", HELD, None, "yes if able", quote="") + item("effect", "wrong", 'for "the person"', None, "yes if able", quote="words that nobody wrote") + \
        item("effect", "blank", 'for "the person"', None, "yes if able", quote="  ")
    c, k, a = calls(("compile", {"text": law}), ("check", {"text": law}), ("ask", {"text": law, "facts": {"able": True}, "want": ["leave", "wrong"]}))
    kinds = [(f["kind"], f["where"]) for f in k["findings"]]
    test("an empty quote is “not quoted”, a wrong one still “not found”", kinds == [("not quoted", "leave §1"), ("quote not found", "wrong §1"), ("not quoted", "blank §1")], kinds)
    lines = law.split("\n")
    test("a clause without a quote has its line", [lines[f["line"] - 1].strip()[:9] for f in k["findings"]] == ["§1 of s \""] * 3 and k["findings"][0]["line"] < k["findings"][1]["line"], k["findings"])
    test("it is read back in both forms", c.get("ok") and '§1 of s ""' in c["code"] and calls(("compile", {"text": c["prose"]}))[0]["code"] == c["code"], c)
    x, y = [z["steps"][0]["clauses"][0] for z in a["answers"]]
    test("the data say so", x["quote"] == "" and x["quoted"] is False and "quoted" not in y, (x, y))
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, "t.law")
        open(f, "w").write(law)
        t = eagle("ask", f, "leave", "able=yes").stdout
        test("the text has no quotation marks for it", "§1 29 U.S.C. § 2612 (official wording not quoted)" in t and "“”" not in t, t)
        eagle("report", f, "leave", "able=yes", "--to", d)
        page = open(os.path.join(d, "report.html")).read()
        test("nor has the report", "The official wording is not quoted." in page and "<q></q>" not in page, page[:3000])
        r = eagle("check", f).stdout
        test("the check lists it", "NOT QUOTED  leave §1" in r, r)


def large():
    """A file with 400 elements, each with a fact of its own and phrases that need care in prose, is read in both forms in little time."""
    kinds = ACTS + OTHERS
    whose = dict(OTHERS)
    n = 400
    text = HEAD + "".join(f'fact f{i} "the condition number {i} of the chapter is met" or "the condition number {i} of the chapter is not met" : yes or no, ask "Is {i} met?".\n' for i in range(n))
    text += "".join(item(kinds[i % 8][0], f"e{i}", whose.get(kinds[i % 8][0], HELD), None, f"yes if f{i}", quote="" if i % 2 else "12 workweeks") for i in range(n))
    start = time.time()
    x, a = calls(("compile", {"text": text}), ("ask", {"text": text, "facts": {"f7": True}, "want": ["e7"], "quick": True}))
    took = time.time() - start
    test("400 elements compile in both forms", x.get("ok") and x["steps"] == n and a["answers"][0]["say"] == "e7 is there", str(x)[:500])
    test("the last clause without a quote has its line", text.split("\n")[x["quotes"][-1]["line"] - 1].startswith("  §1 of s"), x["quotes"][-1])
    test("in little time (it took 80 s once)", took < 20, took)


for part in (forms, replies, conflicts, unquoted, large):
    try:
        part()
    except Exception as e:
        test(part.__name__, False, repr(e))
print(f"{len(failed)} of {count} failed" if failed else f"{count} checks of rights, powers and the like passed")
sys.exit(1 if failed else 0)

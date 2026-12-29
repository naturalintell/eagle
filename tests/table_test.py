#!/usr/bin/env python3
"""Whole tables at once: the `table` tool, and `path` with the lines of a file as events.

    python3 tests/table_test.py

Sheets with random hours, clock times, amounts and dates are worked out a second time in Python, from the text of the statutes, and every
case and every total has to agree. Then come the things that go wrong with real files: blank cells, words of the company's own, quotation
marks, times past midnight, names that are no fact, columns that are not there.
"""

import datetime, json, os, random, re, subprocess, sys, time
from fractions import Fraction as Fr

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
R = random.Random(20261227)
D, days = datetime.date, lambda n: datetime.timedelta(days=n)
WEEK = ["Sunday", "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
failed, passed = [], 0


def test(name, ok, detail=""):
    global passed
    if ok: passed += 1
    else:
        failed.append(name); print("FAILED ", name, str(detail)[:900])


def call(*requests):
    r = subprocess.run([BIN, "lines"], cwd=HOME, input="".join(json.dumps({"tool": t, "args": a}) + "\n" for t, a in requests), capture_output=True, text=True)
    out = [json.loads(l) for l in r.stdout.splitlines()]
    assert len(out) == len(requests), r.stderr[:500]
    return out


def csv(heads, rows):
    return ",".join(heads) + "\n" + "\n".join(",".join(str(c) for c in r) for r in rows) + "\n"


def cases(reply):
    return {c["name"]: {v["name"]: v["say"] for v in c["values"]} for c in reply["cases"]}


def total(reply, name):
    return next(t["say"] for t in reply["totals"] if t["name"] == name)


def money(q):
    c = int(q * 100 + Fr(1, 2))
    return f"${c // 100:,}" + (f".{c % 100:02d}" if c % 100 else "")


def week_due(hours, rate):
    """Labor Code 510(a): over 8 a day or 40 a week and the first 8 of a seventh day at one and a half; over 12 a day and over 8 of a seventh day double."""
    seventh = all(h > 0 for h in hours)
    double = half = straight = Fr(0)
    for i, h in enumerate(hours):
        if i == 6 and seventh: double += max(h - 8, 0); half += min(h, 8)
        else: double += max(h - 12, 0); half += min(max(h - 8, 0), 4); straight += min(h, 8)
    over = max(straight - 40, 0)
    return rate * (straight - over) + rate * Fr(3, 2) * (half + over) + rate * 2 * double


def payroll():
    """One line for each person."""
    rows = []
    for i in range(60):
        h = [Fr(R.choice([0, 0, 4, 6, 7, 8, 8, 8, 9, 10, 11, 12, 13, 14]) * 4 + R.choice([0, 0, 0, 1, 2]), 4) for _ in range(7)]
        rate = Fr(R.randrange(1800, 6000, 25), 100)
        due = week_due(h, rate)
        rows.append((f"P{i}", h, rate, R.choice([due, sum(h) * rate, due + 20])))
    text = csv(["name", *WEEK, "rate", "gross"], [(n, *(float(x) for x in h), f"${float(r):.2f}", f"{float(g):.4f}".rstrip("0").rstrip(".")) for n, h, r, g in rows])
    [r] = call(("table", {"law": "ca_overtime", "rows": text, "columns": {**{f"day_{i + 1}": d for i, d in enumerate(WEEK)}, "pay_rate": "rate"}, "want": ["week_due"],
                          "also": {"short": "max(0, week_due - gross)"}, "name": ["name"], "all": True}))
    if "error" in r: return test("a payroll of sixty people", False, r["error"])
    got = cases(r)
    # the law rounds the pay of the week to the cent
    due = {n: Fr(int(week_due(h, q) * 100 + Fr(1, 2)), 100) for n, h, q, _ in rows}
    for n, h, q, g in rows:
        test(f"payroll {n}: due", got[n]["week_due"] == money(due[n]), (got[n], money(due[n]), h, q))
        test(f"payroll {n}: short", got[n]["short"] == money(max(due[n] - g, 0)), (got[n], money(max(due[n] - g, 0))))
    test("payroll: total due", total(r, "week_due").startswith(money(sum(due.values())) + " in all"), total(r, "week_due"))
    test("payroll: people who are short", f"more than nothing in {sum(due[n] > g for n, _, _, g in rows)}" in total(r, "short"), total(r, "short"))


def time_clock():
    """One line for each shift, some of them past midnight; the weeks and the meal breaks are read out of it."""
    rows, day = [], D(2026, 1, 4)
    while day < D(2026, 7, 5):
        if R.random() < 0.78:
            start = R.choice([360, 420, 485, 540, 960, 1080, 1200])
            work = R.choice([240, 300, 360, 480, 480, 510, 600, 660, 780])
            meal = None if R.random() < 0.25 else (R.choice([180, 240, 299, 300, 301, 330]), 30)
            if meal and meal[0] >= work: meal = None
            rows.append((day, start, meal, work, start + work + (30 if meal else 0)))
        day += days(1)
    clock = lambda m: f"{m // 60 % 24}:{m % 60:02d}"
    text = csv(["date", "in", "meal start", "meal end", "out"], [(d, clock(s), clock(s + m[0]) if m else "", clock(s + m[0] + 30) if m else "", clock(e)) for d, s, m, w, e in rows])
    worked = 'out - in - blank("meal end" - "meal start", 0)'
    a, b = call(
        ("table", {"law": "ca_overtime", "rows": text, "group": ["week(date, Sunday)"], "facts": {"pay_rate": 24}, "want": ["week_due"], "all": True,
                   "columns": {"worked": worked, **{f"day_{i + 1}": f"sum(worked if weekday(date) = {d})" for i, d in enumerate(WEEK)}}, "also": {"short": "week_due - 24 * sum(worked)"}}),
        ("table", {"law": "ca_workday", "rows": text, "facts": {"day_rate": 24, "meal_1_waived": False, "meal_2": False, "meal_2_waived": False}, "want": ["meal_premium"], "name": ["date"],
                   "columns": {"worked": worked, "meal_1": 'blank("meal start" - in <= 5, no)'}, "all": True}))
    if "error" in a or "error" in b: return test("a time clock", False, (a.get("error"), b.get("error")))
    weeks, paid = {}, {}
    for d, s, m, w, e in rows:
        k = d - days((d.weekday() + 1) % 7)
        weeks.setdefault(k, [Fr(0)] * 7)[(d - k).days] += Fr(w, 60)
        # 512(a): a meal by the end of the fifth hour if the day is longer than five, a second one if it is longer than ten
        paid[d] = 24 if (w > 300 and not (m and m[0] <= 300)) or w > 600 else 0
    got = cases(a)
    for k, h in weeks.items():
        test(f"clock: week of {k}", got[str(k)]["week_due"] == money(week_due(h, Fr(24))), (got[str(k)], money(week_due(h, Fr(24))), h))
    test("clock: owed", total(a, "short").startswith(money(sum(week_due(h, Fr(24)) - 24 * sum(h) for h in weeks.values())) + " in all"), total(a, "short"))
    got = cases(b)
    for d, x in paid.items(): test(f"clock: meal of {d}", got[str(d)]["meal_premium"] == money(x), (got[str(d)], x))
    test("clock: all meals", total(b, "meal_premium").startswith(money(sum(paid.values())) + " in all"), total(b, "meal_premium"))


def running_totals():
    """The same history as a table with a running window, and as a plan of dated events."""
    rows, day = [], D(2025, 11, 3)
    for i in range(40): rows.append((day, R.choice(["Reno", "Boise"]), R.randint(1, 16))); day += days(R.choice([0, 3, 6, 9, 14, 21]))
    text = csv(["date", "site", "people"], rows)
    facts = dict(workforce=640, aggregate_hours=True, site_staff=140, shutdown=False, separate_causes=False, natural_disaster=False, unforeseeable=False, notice_days=0)
    a, b = call(("table", {"law": "warn", "rows": text, "keep": "site = Reno", "facts": facts, "columns": {"losses_30": "within(people, date, 30)", "losses_90": "within(people, date, 90)"}, "also": {"n": "losses_90"},
                           "want": ["give_notice"], "name": ["date"], "all": True}),
                ("path", {"law": "warn", "rows": text, "keep": "site = Reno", "facts": facts, "row": {"on": "date", "what": "site", "add": {"losses_30": "people", "losses_90": "people"}}}))
    if "error" in a or "error" in b: return test("running totals", False, (a.get("error"), b.get("error")))
    line = {str(t["on"]): t for t in b["timeline"]}
    for d in sorted({d for d, s, _ in rows if s == "Reno"}):
        n = sum(p for e, s, p in rows if s == "Reno" and d - days(90) < e <= d)
        test(f"running total on {d}", cases(a)[str(d)]["n"] == str(n), (cases(a)[str(d)], n))
        test(f"plan on {d}", {f["name"]: f["value"] for f in line[str(d)]["facts"]}.get("losses_90") == str(n), (line[str(d)]["facts"], n))
        broken = n >= 50 and Fr(n, 140) >= Fr(33, 100)
        test(f"duty on {d}", (cases(a)[str(d)]["give_notice broken"] == "yes") == (line[str(d)]["duties"][0]["state"] == "broken") == broken, (n, cases(a)[str(d)], line[str(d)]["duties"]))
    test("the largest running total", re.search(r"the most (\d+)", total(a, "n")).group(1) == str(max(sum(p for e, s, p in rows if s == "Reno" and d - days(90) < e <= d) for d, s, _ in rows if s == "Reno")), total(a, "n"))


def other_rows():
    """Section 422(d): options are ISOs up to $100,000 a year, in the order of the grants. And sick leave that is earned and used, month by month."""
    grants = [(f"G{i}", D(2024, 1, 1) + days(40 * i), y, R.randrange(5000, 60000, 500)) for i in range(8) for y in (2026, 2027, 2028)]
    text = csv(["grant", "granted", "year", "value"], [(f"{g} {y}", d, y, f"${v}") for g, d, y, v in grants])
    [r] = call(("table", {"law": "iso", "rows": text, "want": ["other_part"], "name": ["grant"], "all": True,
                          "columns": {"this_value": "value", "earlier_value": "total(value if granted < this.granted and year = this.year)"},
                          "facts": {"called_iso": True, "is_employee": True, "plan_approved": True, "plan_date": "2024-01-01", "granted_on": "2024-02-01", "term_years": 10, "price": 1, "value_at_grant": 1, "good_faith": True, "not_transferable": True, "voting_share": 1}}))
    if "error" in r: return test("options over the yearly limit", False, r["error"])
    for g, d, y, v in grants:
        before = sum(w for _, e, z, w in grants if z == y and e < d)
        over = v - max(0, min(v, 100000 - before))
        test(f"limit {g} {y}", cases(r)[f"{g} {y}"]["other_part"] == money(Fr(over)), (cases(r)[f"{g} {y}"], over))
    people, lines, want = ["Ana", "Bo"], [], {}
    for p in people:
        worked = taken = 0
        for m in range(1, 13):
            h, t = R.choice([80, 120, 160]), R.choice([0, 0, 4, 8])
            worked, taken = worked + h, taken + t
            lines.append((m, p, h, t)); want[f"{p}, {m}"] = (str(worked), str(taken))
    lines.sort()
    [r] = call(("table", {"law": "sf_sick_leave", "rows": csv(["month", "who", "hours", "sick"], lines), "chain": ["who"], "name": ["who", "month"], "want": ["city_balance"], "all": True,
                          "columns": {"city_worked": "blank(before.city_worked, 0) + hours", "sick_taken": "blank(before.sick_taken, 0) + sick"}, "facts": {"employed_for": 400, "fewer_than_ten": False, "sick_waived": False},
                          "also": {"w": "city_worked", "t": "sick_taken", "change": "city_balance - blank(before.city_balance, 0)"}}))
    if "error" in r: return test("a balance that carries over", False, r["error"])
    for k, (w, t) in want.items(): test(f"carried {k}", (cases(r)[k]["w"], cases(r)[k]["t"]) == (w, t), (cases(r)[k], w, t))
    c = cases(r); test("a conclusion of the case before", all(int(c[f"Ana, {m}"]["change"]) == int(c[f"Ana, {m}"]["city_balance"]) - (int(c[f"Ana, {m - 1}"]["city_balance"]) if m > 1 else 0) for m in range(1, 13)), c)


def real_files():
    """What goes wrong with files as people keep them."""
    t = "name;how;last day;paid;daily\n\"Lee, Ann\";let go;9/4/2026;9/11/2026;$200\nMo;walked out;9/9/2026;;$176\n"
    cols = {"dismissed": "how = 'let go'", "ended": '"last day"', "paid_on": "paid", "daily_wage": "daily"}
    [z] = call(("table", {"law": "ca_workday", "rows": "day,in,out\n1,8:00,19:00\n2,8:00,12:00\n", "columns": {"worked": "span - lunch", "lunch": "when(span > 5, 0.5, 0)", "span": "out - in", "day_paid": "20 * worked", "meal_1": "yes", "meal_2": "worked <= 10"},
                          "facts": {"day_rate": 20, "rests": 2, "meal_1_waived": False, "meal_2_waived": False}, "want": ["work_pay", "meal_premium"], "also": {"a_total": "z_short + meal_premium", "z_short": "work_pay - day_paid"}, "name": ["day"], "all": True}))
    test("formulas that refer to each other in any order", "error" not in z and {k: v["a_total"] for k, v in cases(z).items()} == {"1": "$45", "2": "$0"}, z.get("error") or cases(z))
    ok, words, nofact, nocol, bad, none, long_, weekend, typo = call(
        ("table", {"law": "final_pay", "rows": t, "columns": cols, "facts": {"wilful": True, "cut_short": False, "notice_hours": 0}, "want": ["penalty"], "all": True}),
        ("table", {"law": "final_pay", "rows": t.replace("let go", "L"), "columns": {**cols, "dismissed": "how"}, "words": {"dismissed": {"L": "yes", "walked out": "no"}}, "facts": {"wilful": True, "cut_short": False, "notice_hours": 0}, "want": ["penalty"], "all": True}),
        ("table", {"law": "final_pay", "rows": t, "columns": {"dissmissed": "yes"}}),
        ("table", {"law": "final_pay", "rows": t, "columns": {**cols, "daily_wage": "wage"}}),
        ("table", {"law": "final_pay", "rows": t, "columns": {**cols, "daily_wage": "daily * (2"}}),
        ("table", {"law": "final_pay", "columns": cols}),
        ("table", {"law": "final_pay", "rows": "a,b\n1,2,3\n", "columns": cols}),
        ("table", {"law": "currency_reports", "rows": "day,cash\n2026-08-07,6000\n2026-08-08,3000\n2026-08-09,4000\n2026-08-10,3500\n", "group": ["business(day)"], "columns": {"day_in": "sum(cash)", "largest": "max(cash)"},
                   "facts": {"casino": False, "known": True, "filed": False, "day_out": 0}, "want": ["file_report"], "all": True}),
        ("path", {"law": "warn", "rows": "day,people\nsoon,5\n", "row": {"on": "day", "add": {"losses_90": "people"}}}))
    test("semicolons, quotation marks, American dates", "error" not in ok and cases(ok)["Lee, Ann"]["penalty"] == "$1,400", ok.get("error") or cases(ok))
    [z] = call(("table", {"law": "ca_workday", "rows": "who,out\nMo,9:00\nJo,\n", "columns": {"worked": "4"}, "want": ["meals_due"], "also": {"gone": "when(out = blank, 1, 0)", "there": "when(out != blank, 1, 0)"}, "name": ["who"], "all": True}))
    test("a cell compared with blank", "error" not in z and {k: (v["gone"], v["there"]) for k, v in cases(z).items()} == {"Mo": ("0", "1"), "Jo": ("1", "0")}, z.get("error") or cases(z))
    test("a blank day is not known, and the reply says so", "error" not in ok and cases(ok)["Mo"]["penalty"].startswith("between $0") and any("paid_on came out blank in 1 of 2" in n for n in ok["notes"]), ok.get("error") or (cases(ok), ok.get("notes")))
    test("words of the company's own", "error" not in words and cases(words) == cases(ok), words.get("error") or cases(words))
    test("a fact that is not there is named with the right one", "dismissed" in str(nofact.get("error")), nofact)
    test("a column that is not there: the reply lists the columns", "there is no column wage" in str(nocol.get("error")) and "last day" in str(nocol.get("error")), nocol)
    # what agents write without having been told
    t = "date,how,who,for,kind,amount\n2026-11-09,teller,Al,A,cash in,6000\n2026-11-09,night drop,Bo,A,cash in,5000\n2026-11-10,teller,Bo,B,cash in,5500\n2026-11-10,night drop,Al,A,cash out,100\n2026-11-12,teller,Al,A,cash in,9999\n"
    base = {"law": "currency_reports", "rows": t, "facts": {"casino": False, "known": True, "filed": False, "largest": 9999}, "want": ["file_report"], "all": True}
    day = "business(date + 1 if how = 'night drop' else date, '2026-11-11')"
    a, b, c, d, e, f, g = call(
        ("table", {**base, "columns": {"counts": day, "money_in": "amount if kind = 'cash in'", "day_in": "sum(money_in)", "day_out": "sum(amount if kind = 'cash out')"}, "group": ["for", "counts"]}),
        ("table", {**base, "columns": {"counts": "business(when(how = 'night drop', date + 1, date), date('2026-11-11'))", "day_in": "sum(amount if kind in ('cash in', 'coins'))", "day_out": "sum(amount if kind not in ('cash in'))"}, "group": ["who", "counts"]}),
        ("table", {"rows": t, "also": {"people": "distinct(who if amount > 200)", "all_in": "sum(amount if contains(kind, 'IN'))"}}),
        ("table", {**base, "columns": {"day_in": "sum(amount if kind = 'cash in')", "day_out": "0"}}),
        ("table", {"rows": t, "group": ["for"], "columns": {"total_in": "sum(amount if kind = 'cash in')"}, "also": {"over": "when(total_in > 10000, 1, 0)"}, "all": True}),
        ("table", {**base, "facts": {"casino": False}, "columns": {"day_in": "amount"}}),
        ("table", {"rows": t, "columns": {"x": "amount * 2"}}))
    test("business days with a holiday, and money in a column of one's own", "error" not in a and {k: v["file_report broken"] for k, v in cases(a).items()} == {"A, 2026-11-09": "no", "A, 2026-11-10": "no", "B, 2026-11-10": "no", "A, 2026-11-12": "no"}, a.get("error") or cases(a))
    test("grouped by who brings it", "error" not in b and cases(b)["Bo, 2026-11-10"]["file_report broken"] == "yes", b.get("error") or cases(b))
    test("counting without a law", "error" not in c and {x["name"]: x["say"].split(" in all")[0] for x in c["totals"]} == {"people": "2", "all_in": "26499"}, c.get("error") or c.get("totals"))
    test("without a group the whole file is one case", "error" not in d and d["count"] == 1 and cases(d)["the whole table"]["file_report broken"] == "yes", d.get("error") or cases(d))
    test("a sum of one's own for each group", "error" not in e and {k: v["over"] for k, v in cases(e).items()} == {"A": "1", "B": "0"}, e.get("error") or cases(e))
    test("open cases say which facts are missing", "error" not in f and any("known (" in n for n in f.get("notes", [])), f.get("error") or f.get("notes"))
    test("a column of one's own without a law: the rows with it", "error" not in g and sorted(v["x"] for v in cases(g).values()) == ["10000", "11000", "12000", "19998", "200"], g)
    test("a bracket that is not closed", "bracket" in str(bad.get("error")), bad)
    test("no table", "say which table" in str(none.get("error")), none)
    test("a line with too many cells", "line 2 has 3 cells" in str(long_.get("error")), long_)
    test("cash of a weekend counts on Monday", "error" not in weekend and {k: v["file_report broken"] for k, v in cases(weekend).items()} == {"2026-08-07": "no", "2026-08-10": "yes"}, weekend.get("error") or cases(weekend))
    test("an event without a day", "soon is no day" in str(typo.get("error")), typo)


def every_law():
    """A random situation for every law, once through `ask` and once as a table with one line."""
    laws = [l["id"] for l in call(("laws", {}))[0]["laws"]]
    details = call(*[("laws", {"law": l}) for l in laws])
    def value(f):
        k = f["kind"]
        if k.startswith("yes"): return R.choice(["yes", "no"])
        if "date" in k: return f"202{R.randint(4, 6)}-{R.randint(1, 12):02d}-{R.randint(1, 28):02d}"
        if "amount" in k or "money" in k: return str(R.choice([15, 24, 200, 900, 12000, 250000, 6000000]))
        return str(R.choice([0, 1, 2, 5, 8, 12, 30, 45, 60, 150]))
    jobs = []
    for l, d in zip(laws, details):
        for _ in range(2):
            f = {x["name"]: value(x) for x in d.get("facts", []) if not x["kind"].startswith("one of")}
            if f: jobs += [("ask", {"law": l, "facts": f, "why": False}), ("table", {"law": l, "rows": ";".join(f) + "\n" + ";".join(f.values()), "columns": {k: k for k in f}, "all": True})]
    out = call(*jobs)
    n = left = 0
    for (_, args), a, t in zip(jobs[::2], out[::2], out[1::2]):
        if "error" in a or "error" in t:
            test(f"{args['law']}: impossible facts are impossible in both", "error" in a and "error" in t, (a.get("error"), t.get("error"))); continue
        got = {v["name"]: v["say"] for v in t["cases"][0]["values"]}
        for x in a["answers"]:
            y = got.get(x["name"], got.get(x["name"] + " broken")); n += 1
            # “usually … not x or …” holds only for some. A table does not decide from a column for whom, so there the answer stays open.
            if set(x.get("as_usual") or []) - {u["name"] for u in t.get("usual") or []} and y == "yes or no":
                left += 1; continue
            open_ = y is not None and (y in ("open", "yes or no", "not known", "any amount") or y.startswith(("between", "at ", "left to", "the law", "on or", "from", "until")) or y.endswith(", left to a court"))
            test(f"{args['law']}.{x['name']}: the same in a table", y is not None and (y in ("yes", "no") or y in x["say"] if x["status"] == "settled" else open_), (y, x["status"], x["say"], args["facts"]))
    test("enough answers were compared", n > 300, n)
    test("few answers rest on what is usual only for some", left <= 5, left)


def times_of_day():
    """Dates with a time, cells that are written only once, words in quotes; compared with Python's own calendar."""
    from datetime import datetime, timedelta
    base, rows, want = datetime(2026, 2, 27, 8, 0), [], {}
    rate = {}
    for i in range(60):
        start = base + timedelta(minutes=R.randrange(0, 40000, 5)); told = start - timedelta(minutes=R.choice([0, 1439, 1440, 1441, 10079, 10080, 10081, R.randrange(20000)]))
        who, length = R.choice("ABC"), R.choice([3, 4, 4.5, 8])
        cell = "" if who in rate and R.random() < 0.6 else f"{R.randrange(2000, 4000) / 100:.2f}"
        if cell: rate[who] = float(cell)
        kind = R.choice(["cancelled", "own wish", "on call"])
        fmt = R.choice(["%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M:%S", "%m/%d/%Y %I:%M %p"])
        rows.append(f"{i},{who},{start.strftime(fmt)},{told.strftime(fmt)},{length},{kind},{cell}")
        m = (start - told).total_seconds() / 60
        n = 0 if kind == "own wish" or m >= 10080 else 1 if m >= 1440 else 2 if length <= 4 else 4
        want[str(i)] = round(n * rate[who] * 100)
        if R.random() < 0.3: rows.append(rows[-1])  # the export repeats a line
    text = "no,who,start,told,length,what,rate\n" + "\n".join(rows) + "\n"
    args = {"law": "sf_schedules", "rows": text, "facts": {"stores": 60, "city_staff": 60, "standard_look": True}, "chain": ["who"], "group": ["no"], "want": ["extra_pay"], "name": ["no"], "all": True}
    cols = {"r": "blank(rate, before.r)", "shift_event": "when(what = 'own wish', 'nothing', what = 'on call', 'on call and not called in', 'moved, cancelled or added')", "shift_excuse": "no", "shift_length": "length", "shift_rate": "r"}
    out = call(*[("table", {**args, "columns": {**cols, "shift_notice": f}}) for f in ("start - told", "(start - told) * 24", "hours(start - told)", "days(start - told) * 24", "minutes(start - told) / 60")],
               ("table", {**args, "columns": {**cols, "shift_notice": "0 if start - told < 24 else 100"}}),
               ("table", {"rows": "a,b,c\n2026-03-01 09:00,2026-03-01,8:30\n2026-03-02 09:00,2026-03-01,8:30\n", "also": {"same_day": "count(1 if a = b)", "late": "count(1 if a > b + c)", "near": "count(1 if a - hours(24) < b + c)", "long": "sum(a - (b + c))"}}))
    for z in out[:5]:
        test("notice to the minute, rates from the line above, repeated lines", "error" not in z and {k: round(float(v["extra_pay"].strip("$").replace(",", "")) * 100) for k, v in cases(z).items()} == want, z.get("error") or cases(z))
    test("a length of time is not compared with a bare number", "say hours(" in str(out[5].get("error")), out[5])
    test("a day and a clock time together", "error" not in out[6] and [x["say"].split(" ")[0] for x in sorted(out[6]["totals"], key=lambda x: x["name"])] == ["2", "25", "1", "1"], out[6].get("error") or out[6].get("totals"))


def what_was_overlooked():
    """The reply names the words of a column that no formula deals with, guesses mark the whole table, and a conclusion that is settled can be given."""
    t = "no,why,hours\n1,asked,4\n2,swap,4\n3,,5\n4,swap,6\n5,sick,3\n"
    base = {"law": "sf_schedules", "rows": t, "facts": {"stores": 60, "city_staff": 60, "shift_rate": 20, "shift_notice": 5}, "want": ["extra_pay"], "name": ["no"]}
    cols = {"shift_event": "'nothing' if why = 'asked' else 'moved, cancelled or added'", "shift_excuse": "contains(why, 'SICK')", "shift_length": "hours"}
    a, b, c, d, e = call(("table", {**base, "guesses": {"standard_look": True}, "columns": cols}),
                         ("table", {**base, "columns": {**cols, "shift_excuse": "why in ('sick', 'swap') or why = blank"}}),
                         ("table", {**base, "columns": {**cols, "shift_rate": "blank(hours, before.rate)"}}),
                         ("ask", {"law": "ca_data_breach", "facts": {"taken": 1000, "readable": True, "serious_data": True, "careless": True, "holds_data": True, "each_loss": 0, "on_day": "2026-11-19"}, "want": ["least_damages"]}),
                         ("ask", {"law": "ca_data_breach", "facts": {"taken": 1000, "readable": True, "serious_data": True, "careless": True, "holds_data": True, "each_loss": 0, "on_day": "2026-11-19", "ccpa_business": True}, "want": ["least_damages"]}))
    said = " ".join(a.get("notes", []))
    test("words that no formula speaks of", "“swap” in 2" in said and "(blank) in 1" in said and "asked" not in said and "sick" not in said, a)
    test("a guess marks the table", a.get("guessed") == ["standard_look = yes"] and a["totals"][0]["say"].startswith("$200 in all"), a)
    test("nothing overlooked, no note", not any("no formula" in n for n in b.get("notes", [])), b)
    test("before.x that is nothing is an error", "before.shift_rate" in str(c.get("error")), c)
    test("a conclusion that may be settled", d["if_settled"]["name"] == "ccpa_business" and "$107,000" in str(d["if_settled"]["say"]) and "$107,000" in e["answers"][0]["say"] and "if_settled" not in e, (d.get("if_settled"), e.get("answers")))


def up_to_the_row():
    """Totals up to the day of a row against totals up to the row itself, and working days, compared with Python."""
    day, rows = D(2026, 1, 5), []
    for i in range(80):
        rows.append((i + 1, R.choice("ABC"), day, R.randrange(100, 900, 50))); day += days(R.choice([0, 0, 1, 40]))
    def upto(r, strict): return sum(x[3] for x in rows if x[1] == r[1] and r[2] - days(365) < x[2] <= r[2] and (not strict or x[0] <= r[0]))
    text = "who,date,amount\n" + "\n".join(f"{w},{d},{a}" for _, w, d, a in rows)
    f = "total(amount if who = this.who and date <= this.date and date > this.date - 365{})"
    shut = "'2026-02-16', '2026-05-25'"
    loose, strict, work = call(("table", {"rows": text, "also": {"x": f.format("")}, "group": ["row"], "all": True}), ("table", {"rows": text, "also": {"x": f.format(" and row <= this.row")}, "group": ["row"], "all": True}),
                               ("table", {"rows": text, "columns": {"n": f"workdays(date, date + 40, {shut})", "then": f"add_workdays(date, 10, {shut})", "is_a": "who contains 'a'"}, "name": ["row"], "all": True}))
    for name, r, s in (("day", loose, False), ("row", strict, True)):
        test(f"running totals up to the {name}", "error" not in r and all(Fr(cases(r)[str(x[0])]["x"]) == upto(x, s) for x in rows), r.get("error"))
    n = sum(any(y[0] > x[0] and y[1:3] == x[1:3] for y in rows) for x in rows)
    test("the note counts the rows with a later one on the same day", n > 5 and f"in {n} rows" in str(loose.get("notes")) and "further down" not in str(strict.get("notes")), (n, loose.get("notes")))
    closed = (D(2026, 2, 16), D(2026, 5, 25))
    def works(d): return d.weekday() < 5 and d not in closed
    def after(d, n):
        while n: d += days(1); n -= works(d)
        return d
    got = cases(work) if "error" not in work else {}
    test("working days", len(got) == 80 and all(got[str(i)] == {"n": str(sum(works(d + days(k)) for k in range(41))), "then": f"{after(d, 10):%B} {after(d, 10).day}, {after(d, 10).year}", "is_a": "yes" if w == "A" else "no"} for i, w, d, _ in rows), work.get("error") or list(got.items())[:2])


def own_columns():
    """A column of one's own as the group and as a fact, a formula without a law under `want`, a settled conclusion in place of facts, and the attached file at the top of the reply."""
    costs = "quarter,place,cost\n2022 Q1,Boise,1000\n2022 Q3,Boise,2000\n2024 Q2,Lisbon,3000\n2026 Q1,Boise,500\n"
    a, b, c = call(("table", {"law": "research_spread", "rows": costs, "facts": {"tax_year": 2026, "old_choice": OLD, "spread_chosen": False}, "group": ["y", "place"], "all": True, "want": ["spread_deduction", "spread_left"],
                              "columns": {"y": "when(quarter contains '2022', 2022, quarter contains '2024', 2024, 2026)", "cost_year": "y", "cost": "sum(cost)", "abroad": "place = 'Lisbon'"}}),
                   ("table", {"rows": costs, "group": ["place"], "want": ["sum(cost)"]}),
                   ("table", {"law": "crowdfunding", "rows": "day,income,worth,bought\n2026-03-01,150000,90000,9000\n", "columns": {"cf_day": "day", "cf_income": "income", "net_worth": "worth", "cf_bought": "bought"}, "want": ["stay_in_limit"]}))
    test("the group as a fact", "error" not in a and {k: v["spread_deduction"] for k, v in cases(a).items()} == {"2022, Boise": "$600", "2024, Lisbon": "$200", "2026, Boise": "$500"}, a.get("error") or cases(a))
    test("a formula under want", "error" not in b and {k: list(v.values()) for k, v in cases(b).items()} == {"Boise": ["3500"], "Lisbon": ["3000"]}, b.get("error") or cases(b))
    test("the conclusion that saves the questions", "counts_as_accredited" in str(c.get("notes")), c.get("error") or c.get("notes"))


OLD = "nothing was chosen, they go on over five years"


def over_all_cases():
    """Counts over the cases of a table, formulas that speak of conclusions among the columns, and many cases at once against one after the other."""
    rows = [(R.choice(["Ana", "Ben", "Cam", "Dee", "Eli"]), R.randrange(100000, 900000), R.choice([2022, 2023, 2024, 2026]), R.randrange(10000, 200000)) for _ in range(150)]
    text = "who,spent,year,booked\n" + "\n".join(f"{w},{c / 100:.2f},{y},{b / 100:.2f}" for w, c, y, b in rows)
    cols = {"cost": "spent", "cost_year": "year", "short": "max(0, spread_deduction - booked)"}
    base = {"law": "research_spread", "rows": text, "facts": {"tax_year": 2026, "abroad": False, "old_choice": OLD, "spread_chosen": False}, "want": ["spread_deduction"], "name": ["row"], "all": True}
    side, turn = call(("table", {**base, "columns": cols, "also": {"people": "distinct(who if short > 700)", "all_short": "sum(short)", "n": "count(1 if short > 700)"}}),
                      ("table", {**base, "columns": cols, "also": {"gone": "blank(before.short, 0)"}}))
    if "error" in side or "error" in turn: return test("over all cases", False, side.get("error") or turn.get("error"))
    a, b = cases(side), cases(turn)
    test("side by side as one after the other", len(a) == 150 and all(a[k]["spread_deduction"] == b[k]["spread_deduction"] and a[k]["short"] == b[k]["short"] for k in a), "")
    def cents(t): return Fr(t.replace("$", "").replace(",", ""))
    want = [(w, cents(a[str(i + 1)]["short"])) for i, (w, _, _, _) in enumerate(rows)]
    part = {2022: Fr(1, 5), 2023: Fr(1, 5), 2024: Fr(1, 5), 2026: Fr(1)}
    test("each case for itself", all(abs(x - max(Fr(0), (c * part[y] - b) / 100)) <= Fr(1, 100) for (_, x), (_, c, y, b) in zip(want, rows)), want[:3])
    says = {t["name"]: t["say"] for t in side["totals"]}
    test("counts over all cases", says["people"] == str(len({w for w, x in want if x > 700})) and says["n"] == str(sum(x > 700 for _, x in want)) and cents(says["all_short"]) == sum(x for _, x in want), (says, sum(x for _, x in want)))


def other_tables():
    """Sums over the rows of the table itself and of a second one, against plain loops in Python; and a large table in a few seconds."""
    first = D(2026, 1, 5)
    rates = [(who, first + days(R.randrange(0, 90)), Fr(R.randrange(1500, 4000, 25), 100)) for who in "ABCD" for _ in range(3)]
    rates = sorted([(w, first, Fr(20)) for w in "ABCD"] + rates, key=lambda r: r[1])
    lines = [(R.choice(["A", "b", "C", "D"]), first + days(R.randrange(0, 120)), R.randrange(1, 13), R.choice(["day", "night"])) for _ in range(150)]
    text, other = csv(["who", "date", "hours", "kind"], lines), "who;from;rate\n" + "\n".join(f"{w};{d};{float(q)}" for w, d, q in rates)
    formulas = {
        "rate": "last(pay.rate if pay.who = who and pay.from <= date)",
        "raises": "count(pay.rate if pay.who = this.who and from > this.date)",
        "top": "max(pay.rate if pay.who = who)",
        "nights": "total(hours if who = this.who and kind = night)",
        "before_it": "total(hours if who = this.who and date <= this.date and row != this.row)",
        "busy": "number(who = this.who and week(date, Monday) = week(this.date, Monday))",
        "next_day": "number(date - 1 = this.date and who = this.who)",
        "firm": "total(hours)",
    }
    same = lambda a, b: a.lower() == b.lower()
    monday = lambda d: d - days(d.weekday())
    def want(i):
        w, d, _, _ = lines[i]
        mine = [r for r in rates if same(r[0], w)]
        return {"rate": [r[2] for r in mine if r[1] <= d][-1], "raises": sum(r[1] > d for r in mine), "top": max(r[2] for r in mine),
                "nights": sum(x[2] for x in lines if same(x[0], w) and x[3] == "night"), "before_it": sum(x[2] for j, x in enumerate(lines) if same(x[0], w) and x[1] <= d and j != i),
                "busy": sum(same(x[0], w) and monday(x[1]) == monday(d) for x in lines), "next_day": sum(same(x[0], w) and x[1] - days(1) == d for x in lines), "firm": sum(x[2] for x in lines)}
    base = {"rows": text, "more": {"pay": other}, "all": True}
    each, groups, law, *wrong = call(
        ("table", {**base, "columns": formulas, "name": ["row"]}),
        ("table", {**base, "group": ["who"], "also": {"top": formulas["top"], "all_hours": "sum(hours)"}}),
        ("table", {**base, "law": "ca_overtime", "group": ["who", "date"], "columns": {"day_1": "sum(hours)", **{f"day_{i}": "0" for i in range(2, 8)}, "pay_rate": formulas["rate"]}, "want": ["week_due"]}),
        ("table", {**base, "also": {"x": "last(wages.rate if wages.who = who)"}}),
        ("table", {**base, "also": {"x": "last(pay.salary if pay.who = who)"}}),
        ("table", {**base, "columns": {"x": "pay.rate * hours"}}),
        ("table", {**base, "group": ["who"], "also": {"x": "last(pay.rate if pay.who = who and pay.from <= date)"}}),
        ("table", {**base, "columns": {"x": "total(hours if total(1 if who = this.who) > 3)"}}))
    if "error" in each or "error" in groups or "error" in law: return test("other tables", False, (each.get("error"), groups.get("error"), law.get("error")))
    got = cases(each)
    say = lambda t: Fr(t.replace("$", "").replace(",", ""))
    for k in formulas:
        off = [(i + 1, got[str(i + 1)][k], str(want(i)[k])) for i in range(len(lines)) if say(got[str(i + 1)][k]) != want(i)[k]]
        test(f"{k}, against Python", not off, off[:3])
    for n, c in cases(groups).items():
        test(f"group {n}", say(c["top"]) == max(r[2] for r in rates if same(r[0], n)) and say(c["all_hours"]) == sum(x[2] for x in lines if same(x[0], n)), c)
    for t, words in zip(wrong, ("other tables: pay", "it has: who, from, rate", "say of which row", "several values", "give the inner one a column of its own")):
        test(f"an error that helps: {words}", words in str(t.get("error")), t.get("error") or t.get("totals"))
    due = Fr(0)
    for who, d in {(x[0].lower(), x[1]) for x in lines}:
        h = sum(x[2] for x in lines if x[0].lower() == who and x[1] == d)
        if h > 24: return  # such a day is impossible, and the table says so
        i = next(j for j, x in enumerate(lines) if x[0].lower() == who and x[1] == d)
        due += want(i)["rate"] * (min(h, 8) + Fr(3, 2) * min(max(h - 8, 0), 4) + 2 * max(h - 12, 0))
    test("pay with rates from a second table", abs(say(re.search(r"\$[\d,.]+", total(law, "week_due")).group(0)) - due) < 1, (total(law, "week_due"), float(due)))
    many = "who,date,hours\n" + "\n".join(f"W{R.randrange(300)},{first + days(R.randrange(200))},{R.randrange(1, 9)}" for _ in range(4000))
    t = time.time()
    [big] = call(("table", {"rows": many, "columns": {f"d{k}": f"total(hours if who = this.who and date + {k} = this.date)" for k in range(14)}, "also": {"sum": "sum(d0 + d13)"}}))
    test("fourteen sums over 4,000 rows for each of them", "error" not in big and time.time() - t < 30, (time.time() - t, big.get("error")))


def unused_columns():
    """The reply names the columns of the file that no formula looks at."""
    text = "who,in,out,second_break,remark\nMo,8:00,19:00,no,\nJo,8:00,12:00,,\n"
    a, b = call(("table", {"law": "ca_workday", "rows": text, "columns": {"worked": "out - in"}, "name": ["who"], "want": ["meals_due"]}),
                ("table", {"law": "ca_workday", "rows": text, "columns": {"worked": "out - in", "meal_2": "blank(second_break, no)"}, "name": ["who"], "want": ["meals_due"]}))
    test("one is named", "looks at this column of the file: second_break (blank in 1 of 2 rows)." in str(a.get("notes")), a.get("notes"))
    test("none is left", "looks at" not in str(b.get("notes")), b.get("notes"))


def stretches_and_duties():
    """The longest stretch between listed times, formulas about a broken duty, lengths of time in words: against the same rules in Python."""
    clock = lambda m: f"{m // 60 % 24:02d}:{m % 60:02d}"
    rows, gap, bad, late = [], {}, {}, {}
    seen = set()
    for i in range(60):
        who, day = R.choice("abc"), D(2026, 12, 7) + days(R.randrange(4))
        start = 60 * R.randrange(8, 23)
        end = start + R.choice([20, 90, 180, 181, 300, 361])
        shown = sorted({start + x for x in ([0] if R.random() < 0.7 else []) + R.sample([60, 179, 180, 181, 300, 359], R.randrange(3)) if start + x <= end})
        stops = [start, *shown, end]
        gap[f"s{i}"] = max(b - a for a, b in zip(stops, stops[1:]))
        first = (who, day) not in seen
        seen.add((who, day))
        bad[f"s{i}"] = gap[f"s{i}"] > 180 or first and start not in shown
        late[f"s{i}"] = day
        rows.append(f"s{i},{day},{who},{clock(start)},{clock(end)},{' '.join(map(clock, shown))}")
    args = {"law": "ny_chatbots", "rows": "id,date,who,from_,to_,shown\n" + "\n".join(rows) + "\n", "facts": {"ny_companion": True, "protocol": True}, "name": ["id"], "all": True,
            "columns": {"on_day": "date", "reminder": "longest_gap(from_, shown, to_)", "says_at_start": "contains(shown, from_) or number(id if who = this.who and date = this.date and row < this.row) > 0"}}
    a, b, c = call(("table", dict(args, want=["ny_say_machine"], also={"gap": "minutes(longest_gap(from_, shown, to_))", "bad": "1 if ny_say_machine broken else 0"})),
                   ("table", dict(args, want=["ny_say_machine", "number(id if ny_say_machine broken)", "distinct(date if ny_say_machine broken)"])),
                   ("table", dict(args, want=["ny_say_machine broken"], also={"n": "sum(1 if ny_say_machine broken)"})))
    got = cases(a)
    test("the longest stretch without a notice", all(float(got[k]["gap"].replace(",", "")) == v for k, v in gap.items()), a.get("error"))
    test("a formula sees whether a duty is broken", all((got[k]["bad"] == "1") == v == (got[k]["ny_say_machine broken"] == "yes") for k, v in bad.items()) and any(bad.values()), a.get("error"))
    say = lambda j: {t["name"]: t["say"] for t in j.get("totals", [])}
    n, d = sum(bad.values()), len({late[k] for k, v in bad.items() if v})
    test("numbers about a broken duty", say(b).get("number(id if ny_say_machine broken)") == str(n) and say(b).get("distinct(date if ny_say_machine broken)") == str(d) and say(c).get("n") == str(n), (n, d, say(b), say(c), b.get("error"), c.get("error")))
    [e] = call(("table", {"rows": "on,n\n2026-01-31,1\n2024-02-29,12\n", "also": {"later": "on + n months", "two": "on + 2 weeks", "year": "on - 1 year", "far": "days(on + 3 months - on) > 89 days"}, "all": True}))
    test("a word with no meaning in a formula is named", "error" in e and "months" in str(e["error"]), e)
    [e] = call(("table", {"rows": "k,on,n\nx,2026-01-31,1\ny,2024-02-29,12\n", "name": ["k"], "also": {"later": "on + months(n)", "two": "on + 2 weeks", "year": "on - 1 year", "far": "on + 3 months - on > 89 days"}, "all": True}))
    got = cases(e)
    test("dates and lengths of time in words", got.get("x") == {"later": "February 28, 2026", "two": "February 14, 2026", "year": "January 31, 2025", "far": "no"} and got.get("y") == {"later": "February 28, 2025", "two": "March 14, 2024", "year": "February 28, 2023", "far": "yes"}, e)


def sums_of_sums():
    """A count over what whole groups come to, amounts finer than a cent, one figure for the whole file: against the same rules in Python."""
    rows, weeks = [], {}
    for week in ("2026-01-10", "2026-01-17", "2026-01-24"):
        for who in ("Ann", "Bob", "Cy", "Di"):
            lines_ = [(job, R.randrange(20, 120) * 25, rate) for job, rate in R.sample([("roofing", 2700), ("driving", 1850), ("lead", 3000)], R.randrange(1, 4))]
            if not any(j == "roofing" for j, _, _ in lines_): lines_[0] = ("roofing", lines_[0][1], 2700)
            bonus = R.choice([0, 0, 12500])
            weeks[who, week] = (lines_, bonus)
            rows += [f"{week},{who},{j},{h / 100},{r / 100},{bonus / 100 if bonus and k == len(lines_) - 1 else ''}" for k, (j, h, r) in enumerate(lines_)]
    short = {}
    for key, (ls, bonus) in weeks.items():
        hours, pay = Fr(sum(h for _, h, _ in ls), 100), sum(Fr(h * r, 10000) for _, h, r in ls) + Fr(bonus, 100)
        short[key] = max(Fr(0), (pay / hours - 27) / 2 * max(Fr(0), hours - 40))
    late = {k: v for k, v in short.items() if v > 0}
    args = {"rows": "week,who,job,hours,rate,bonus\n" + "\n".join(rows) + "\n", "group": ["who", "week"], "all": True,
            "columns": {"short": "max(0, 0.5 * ((sum(hours * rate) + sum(blank(bonus, 0))) / sum(hours) - max(rate if job = 'roofing')) * max(0, sum(hours) - 40))"}}
    a, b = call(("table", dict(args, also={"weeks": "count(1 if short > 0)", "people": "distinct(who if short > 0)", "owed": "round(sum(short), 2)", "worst": "round(max(short), 1)", "their_hours": "sum(hours if short > 0)"})),
                ("table", dict(args, law="overtime", facts={"employee": True, "exempt": False, "paid_by_day": True, "overtime_paid": 0}, name=["who", "week"], want=["overtime_owed"],
                               columns={"hours": "sum(hours)", "week_from": "week - 6", "regular_rate": "(sum(hours * rate) + sum(blank(bonus, 0))) / sum(hours)"}, also={"weeks": "count(1 if overtime_owed > 0)", "all_": "sum(overtime_owed)"})))
    say = lambda j: {t["name"]: t["say"] for t in j.get("totals", [])}
    num = lambda t: float(t.split(" in all")[0].replace(",", "").replace("$", ""))
    half = lambda q, d: int(q * 10 ** d + Fr(1, 2)) / 10 ** d
    s = say(a)
    test("counts over what whole groups come to", "error" not in a and len(late) > 1 and s["weeks"] == str(len(late)) and s["people"] == str(len({w for w, _ in late})), (s, a.get("error"), len(late)))
    test("sums over what whole groups come to", "error" not in a and num(s["owed"]) == half(sum(short.values()), 2) and num(s["worst"]) == half(max(short.values()), 1), (s, float(sum(short.values()))))
    test("rows of the groups that a count speaks of", "error" not in a and num(s["their_hours"]) == float(sum(Fr(h, 100) for k in late for _, h, _ in weeks[k][0])), s)
    due = {}
    for (who, week), (ls, bonus) in weeks.items():
        hours, pay = Fr(sum(h for _, h, _ in ls), 100), sum(Fr(h * r, 10000) for _, h, r in ls) + Fr(bonus, 100)
        due[f"{who}, {week}"] = half(Fr(int(pay / hours * 100 + Fr(1, 2)), 100) * Fr(3, 2) * max(Fr(0), hours - 40), 2)
    t = say(b)
    test("an average rate goes to the cent and is said", "error" not in b and any("regular_rate was finer than a cent" in n for n in b["notes"]) and abs(num(t["all_"]) - sum(due.values())) < 0.005 and t["weeks"] == str(sum(v > 0 for v in due.values())), (t, sum(due.values()), b.get("error")))
    [c, d, e] = call(("table", {"rows": "k,on,x\na,2026-01-01,none\nb,2026-02-01,3\nc,2026-03-01,\n", "name": ["k"], "also": {"late": "number(k if on > date('2026-01-15'))", "y": "blank(x, 0) * 2", "r": "round(10 / 3, 1)"}, "all": True}),
                     ("table", {"law": "option_price", "rows": "k,p\na,0.4821\n", "columns": {"strike": "p"}}), ("table", {"rows": "k,x\na,1\n", "also": {"r": "round(x, 2.5)"}}))
    s = say(c)
    test("one figure for the whole file is said once", s.get("late") == "2" and all("late" not in v for v in cases(c).values()), c)
    test("none and n/a are blank where a number stands for a blank cell", {k: v["y"] for k, v in cases(c).items()} == {"a": "0", "b": "6", "c": "0"}, c)
    test("a price below a dollar is not rounded without a word", "error" in d and "cent" in str(d["error"]), d)
    test("round with digits", cases(c)["a"]["r"] == "3.30", s)
    [f, g] = call(("table", {"law": "overtime", "rows": "who,h,tip,note\na,50,3,\nb,41,,\n", "columns": {"hours": "h"}, "facts": {"employee": True, "exempt": False}}),
                  ("table", {"rows": "id,n\nk1,1\nk2,2\nk3,3\nk4,4\nk5,5\nk1,6\n", "more": {"prices": "key,price\nk1,10\nk2,20\nk3,30\nk4,40\nk5,50\n"}, "group": ["id"],
                             "columns": {"p": "when(id = 'k1', 10, when(id = 'k2', 20, when(id = 'k3', 30, when(id = 'k4', 40, when(id = 'k5', 50, 0)))))"}, "also": {"x": "sum(n * p)"}}))
    test("an unused column says where it is blank", any("tip (blank in 1 of 2 rows)" in n and "note" not in n for n in f.get("notes", [])), f.get("notes") or f)
    test("values typed in that another file has", any("The file prices has a line for each" in n and "last(prices.column if prices.key = id)" in n for n in g.get("notes", [])), g.get("notes") or g)
    for tool, k, v, word in (("table", "when", "h > 1", "keep"), ("table", "where", "h > 1", "keep"), ("table", "sum", "h", "also"), ("ask", "file", "x.csv", "table"), ("rule", "keep", "h > 1", "table"), ("path", "when", "h > 1", "keep")):
        [r] = call((tool, {"law": "overtime", "facts": {}, k: v}))
        test(f"{tool} says that it has no {k}", f"no argument “{k}”" in str(r.get("error")) and word in str(r.get("error")), r)
    t = {"law": "overtime", "facts": {"employee": True, "exempt": False}, "want": ["overtime_owed"], "all": True}
    [h, i, k] = call(("table", dict(t, rows="who,h,regular_rate\na,50,20\nb,41,30\n", columns={"hours": "h"})), ("table", dict(t, rows="who,h,regular_rate\na,50,20 dollars an hour\nb,41,30\n", columns={"hours": "h"})),
                     ("table", dict(t, rows="who,h,regular_rate\na,50,20\nb,41,30\n", columns={"hours": "h"}, facts=dict(t["facts"], regular_rate=10))))
    test("a column with the name of a fact gives it", cases(h) == {"a": {"overtime_owed": "$300"}, "b": {"overtime_owed": "$45"}} and any("same name: regular_rate" in n for n in h["notes"]), h)
    test("not if its words do not fit", "error" not in i and not any("same name" in n for n in i["notes"]) and cases(i)["a"]["overtime_owed"] != "$300", i)
    test("not if the fact is given", cases(k)["a"] == {"overtime_owed": "$150"}, k)
    test("round with half a digit", "error" in e and "digits" in str(e["error"]), e)


def usual_facts():
    """What a law file says is usually so is taken for granted, is said, and gives way to anything that is said about it."""
    day = {"worked": "1 hour", "planned": 8, "day_rate": 20}
    a, b, c, d, e, f = call(("ask", {"law": "ca_workday", "facts": day, "want": ["paid_hours"]}),
                   ("ask", {"law": "ca_workday", "facts": dict(day, second_call=None), "want": ["paid_hours"]}),
                   ("ask", {"law": "ca_workday", "facts": dict(day, outside_cause=True), "want": ["paid_hours"]}),
                   ("ask", {"law": "ca_workday", "facts": day, "guesses": {"own_wish": True}, "want": ["paid_hours"]}),
                   ("table", {"law": "ca_workday", "rows": "who,h\nMo,1\n", "facts": {"planned": 8}, "columns": {"worked": "h"}, "want": ["paid_hours"], "all": True}),
                   ("table", {"law": "ca_workday", "rows": "who,h,storm\nMo,1,no\nJo,1,yes\n", "facts": {"planned": 8}, "columns": {"worked": "h", "outside_cause": "storm"}, "want": ["paid_hours"], "all": True}))
    names = lambda j: {u["name"] for u in j.get("usual", None) or []}
    test("what is usual is taken and said", a["answers"][0]["status"] == "settled" and a["answers"][0]["range"] == [240, 240] and names(a) == {"second_call", "outside_cause", "own_wish"}, a)
    test("what is said to be unknown stays open", b["answers"][0]["range"] == [240, 360] and "second_call" not in names(b), b["answers"][0])
    test("what is said counts more than what is usual", c["answers"][0]["range"] == [60, 60] and "outside_cause" not in names(c), c["answers"][0])
    test("a guess stays a guess", d["answers"][0]["status"] == "guessed" and d["answers"][0]["guessed"] == ["own_wish"] and "own_wish" not in names(d), d["answers"][0])
    test("usual facts of a table", cases(e)["Mo"] == {"paid_hours": "4 hours"} and names(e) == {"second_call", "outside_cause", "own_wish"} and names(f) == {"second_call", "own_wish"} and cases(f)["Jo"] == {"paid_hours": "1 hour"}, (e, f))
    g, h, i, k, l = call(("ask", {"law": "ca_workday", "facts": dict(day, worked="0.33"), "want": ["worked", "paid_hours"][1:]}), ("ask", {"law": "ca_workday", "facts": dict(day, worked="7.333333"), "want": ["day_straight"]}),
                   ("ask", {"law": "de_takeover", "facts": {"share": "16.666%"}}), ("ask", {"law": "qsbs", "facts": {"field": "software"}, "want": ["good_field"]}), ("ask", {"law": "qsbs", "facts": {"field": "farming"}, "want": ["good_field"], "full": True}))
    test("hours that were cut off", h["answers"][0]["range"] == [440, 440] and g["answers"][0]["range"] == [240, 240], (g, h))
    test("a share that is too fine is not rounded in silence", "error" in i and "hundredths" in str(i["error"]), i)
    test("one of the kinds that an option lists", k["answers"][0]["range"] == [1, 1] and l["answers"][0]["range"] == [0, 0], (k, l))
    [m] = call(("rule", {"law": "ca_workday", "rule": {"ours": "when(worked <= 2 hours, 0, when(worked < 6 hours, 1, 2))"}, "when": ["worked <= 10 hours"], "claim": ["ours >= rests_due"], "most": "rests_due - ours"}))
    test("lengths of time in words in a rule", "error" not in m and m["results"][0]["status"] == "holds", m)


def usual_for_some():
    """What is usual only for people paid by the hour is not taken for somebody with a salary, nor if nobody says how the person is paid."""
    base = {"employee": True, "hours": 50, "regular_rate": 20, "overtime_paid": 0, "week_from": "2026-06-01"}
    salary = dict(base, paid_by_day=False, weekly_guarantee=1500, management=False, directs_two=False, hires=False, annual_pay=78000, office_work=True)
    a, b, c, d, e = call(("ask", {"law": "overtime", "facts": dict(base, paid_by_day=True), "want": ["overtime_owed"]}), ("ask", {"law": "overtime", "facts": salary, "want": ["overtime_owed"]}),
                      ("ask", {"law": "overtime", "facts": dict(salary, duty_kind="none of these"), "want": ["overtime_owed"]}), ("ask", {"law": "overtime", "facts": base, "want": ["overtime_owed"]}),
                      ("table", {"law": "overtime", "rows": "who,h,r\nMo,50,20\n", "columns": {"hours": "h", "regular_rate": "r"}, "facts": {"employee": True, "paid_by_day": True, "week_from": "2026-06-01"}, "want": ["overtime_owed"], "all": True}))
    names = lambda j: {u["name"] for u in j.get("usual", None) or []}
    test("by the hour: taken as usual", a["answers"][0]["range"] == [30000, 30000] and names(a) == {"duty_kind", "weekly_guarantee"}, a["answers"][0])
    test("on a salary: asked for", b["answers"][0]["range"] == [0, 30000] and names(b) == set() and "duty_kind" in [n["name"] for n in b["answers"][0]["needs"]], b["answers"][0])
    test("on a salary and said", c["answers"][0]["range"] == [30000, 30000], c["answers"][0])
    test("nobody says how the person is paid", d["answers"][0]["range"] == [0, 30000], d["answers"][0])
    test("the same in a table", cases(e)["Mo"] == {"overtime_owed": "$300"} and names(e) == {"duty_kind", "weekly_guarantee"}, e)


def days_and_rows():
    """Days are read in their order; a figure of each row can stand beside a figure of all rows; the same on every row is the same for the group."""
    rows = "day,who,n,rate\n2026-03-02,a,5,2\n2026-03-01,b,1,2\n2026-03-05,a,7,2\n2026-03-04,b,9,3\n"
    t = {"rows": rows}
    j, k, l, m, n, o, p, q = call(("table", dict(t, group=["day"], also={"over": "max(0, sum(n) - 4)"})), ("table", dict(t, also={"over": "max(0, n - 4)", "people": "distinct(who if over > 0)", "most": "max(n)"}, name=["day"])),
                         ("table", dict(t, group=["who", "when(day < date('2026-03-04'), 'early', 'late')"], also={"x": "sum(n) * when(day < date('2026-03-04'), 10, 100)"})),
                         ("table", dict(t, group=["who"], also={"x": "n * when(rate = 2, 10, 100)"})), ("table", dict(t, keep="\"n > 4\"", also={"x": "sum(n)"})), ("table", dict(t, keep="n > 40", also={"x": "sum(n)"})),
                         ("table", dict(t, also={"x": "max(2^10 + n * 10**-1)"})), ("table", dict(t, group=["who"], also={"x": "n"})))
    say = lambda r: {x["name"]: x["say"] for x in r["totals"]}
    test("days in their order", [c["name"] for c in j["cases"]] == ["2026-03-02", "2026-03-04", "2026-03-05"] and "(the first 2026-03-02, the last 2026-03-05)" in say(j)["over"], j)
    test("rows beside totals", cases(k) == {"2026-03-02": {"over": "1"}, "2026-03-04": {"over": "5"}, "2026-03-05": {"over": "3"}} and say(k)["people"] == "2" and say(k)["most"] == "9", k)
    test("the same on every row of the group", {c["name"]: c["values"][0]["say"] for c in l["cases"]} == {"a, early": "50", "b, early": "10", "a, late": "700", "b, late": "900"}, l)
    test("different on the rows: says how to add up", 'write "x": "sum(n * when(rate = 2, 10, 100))"' in str(m.get("error")) and "line by line" not in str(q.get("error")), (m, q))
    test("a condition in quotation marks", say(n)["x"].startswith("21 in all"), n)
    test("nothing left", "nothing in the table is n > 40" in str(o.get("error")), o)
    test("powers", say(p)["x"].startswith("1024.9"), p)
    v = dict(t, rows="who,n,h\na,5,412\nb,7,390\n")
    w, x = call(("table", dict(v, columns={"ok": "n > 5"}, keep="ok = true", also={"x": "sum(n)"})), ("table", dict(v, columns={"ok": "n > 5"}, keep="ok = false", also={"x": "sum(n)"})))
    test("true is yes", say(w)["x"].startswith("7 in all") and say(x)["x"].startswith("5 in all"), (w, x))
    y, z = call(("table", {"law": "overtime", "rows": "who,hours,regular_rate\na,50,20\nb,41,30\n", "facts": {"employee": True, "exempt": False}, "want": ["overtime_owed"], "all": True}),
                ("table", {"law": "overtime", "rows": "who,h,regular_rate\na,650,20\n", "columns": {"hours": "h / 13.1"}, "facts": {"employee": True, "exempt": False}, "want": ["overtime_owed"], "all": True}))
    test("columns with the names of the facts are enough", cases(y) == {"a": {"overtime_owed": "$300"}, "b": {"overtime_owed": "$45"}}, y)
    test("hours to the minute", any("finer than a minute" in n for n in z.get("notes", [])) and cases(z) == {"a": {"overtime_owed": "$288.50"}}, z)
    aa, bb = call(("rule", {"law": "iso", "facts": {"disabled": False}, "rule": {"ours": "left_on + 3 months"}, "when": ["left_on on_or_after date('2027-01-01')", "left_on before 2027-02-01"], "claim": ["ours on_or_before latest_exercise"]}),
                  ("rule", {"law": "iso", "rule": {"ours": "left_on + 90"}, "when": ["left_on after date('soon')"], "claim": ["ours <= latest_exercise"]}))
    test("the words of the language and dates in a rule", [c["status"] for c in aa.get("results", [])] == ["holds"], aa)
    test("a date that is none", "date(" in str(bb.get("error")), bb)
    r, s_, u = call(("rule", {"law": "resale", "facts": {"affiliate": True, "outstanding": 52000000, "weekly_volume": 0}, "rule": {"ours": "4 * 10^4 * weeks_sold"}, "when": ["weeks_sold >= 0", "weeks_sold <= 14"], "claim": ["ours <= volume_limit"], "most": "ours - volume_limit"}),
              ("rule", {"law": "resale", "facts": {"outstanding": 1}, "rule": {"ours": "2 ^ sold"}, "when": ["sold >= 0", "sold <= 5"], "claim": ["ours <= 32"]}),
              ("path", {"law": "resale", "facts": {"affiliate": True, "form_144": True}, "plan": [{"on": "2027-01-08", "what": "look"}]}))
    test("weeks as a plain number", r.get("most", {}).get("value") == "40,000", r)
    test("a power of what can change", "cannot be proved" in str(s_.get("error")), s_)
    test("a day on which nothing changes", u.get("verdict") in ("keeps", "open"), u)


def totals_of_open_cases():
    """A formula over cases that are not settled says so, and does not stop the table; a group can be named after a column's own formula."""
    say = lambda j: {t["name"]: t["say"] for t in j.get("totals", [])}
    t = {"law": "warn", "rows": "id,last_day,rate\na,2026-05-22,100\nb,2026-05-22,200\n", "name": ["id"], "want": ["back_pay"], "all": True,
         "facts": {"workforce": 200, "aggregate_hours": False, "site_staff": 200, "shutdown": True, "separate_causes": False, "losses_30": 60, "losses_90": 60, "unforeseeable": False, "notice_days": 0, "days_employed": 1000},
         "columns": {"workdays": "workdays(last_day + 1, last_day + 60)", "daily_pay": "rate"}, "also": {"owed": "sum(back_pay)", "some": "count(1 if back_pay > 0)"}}
    a, b, c = call(("table", t), ("table", dict(t, facts=dict(t["facts"], site_state="Ohio"))),
                   ("table", {"law": "overtime", "rows": "who,day,h\na,2026-06-01,30\na,2026-06-02,20\na,2026-06-08,41\n", "columns": {"week_from": "week(day, Sunday)", "hours": "sum(h)", "regular_rate": "20"}, "group": ["who", "week_from"], "name": ["who", "week_from"], "facts": {"employee": True, "exempt": False}, "want": ["overtime_owed"], "all": True}))
    notes = " ".join(a.get("notes", []))
    test("a total of open cases is not a mistake", "error" not in a and "owed cannot be worked out yet: back_pay is not settled in 2 of 2 cases" in notes and "some leaves cases out" in notes and "$12,600" in str(a.get("totals")), a)
    test("the total once they are settled", say(b)["owed"].startswith("$12,600") and "not settled" not in " ".join(b.get("notes", [])), b)
    d, e = call(("table", {"rows": "who,day\na,2026-06-01\n", "columns": {"x": "week(day)"}}), ("table", {"rows": "who,day\na,2026-06-01\n", "columns": {"x": "workdays(day)"}}))
    test("the message says how a formula is written", "week(date, Sunday)" in str(d.get("error")) and "workdays(first, last)" in str(e.get("error")), (d, e))
    test("a group named after a column that a formula gives", [v for v in cases(c).values()] == [{"overtime_owed": "$300"}, {"overtime_owed": "$30"}], c)


def finding_laws():
    """An agent that knows a section, or half of a name, gets to the law."""
    asked = {"sec_12g": "record_holders", "section 12(g)": "record_holders", "section 280G": "parachute", "IRC 1202": "qsbs", "Rule 144 resale": "resale", "409A": "option_price", "83(b)": "election_83b",
             "31 CFR 1010.311": "currency_reports", "record_holders": "record_holders", "overtime California": "ca_overtime",
             "reporting time pay California restaurant sent home": "ca_workday", "shift cancelled San Francisco store": "sf_schedules"}
    for (q, want), r in zip(asked.items(), call(*[("laws", {"search": q}) for q in asked])):
        near = [x["id"] for k in ("detailed", "laws", "may_fit") for x in r.get(k) or []]  # a citation leads to the section, with the law that is built on it
        test(f"laws {q!r}", near[:1] == [want], near[:3])
    [r] = call(("ask", {"law": "sec_12g", "facts": {}}))
    test("a law with a guessed name", "record_holders" in str(r.get("error")), r)


tests = (totals_of_open_cases, finding_laws, days_and_rows, usual_for_some, sums_of_sums, stretches_and_duties, usual_facts, times_of_day, what_was_overlooked, up_to_the_row, own_columns, over_all_cases, other_tables, unused_columns, payroll, time_clock, running_totals, other_rows, real_files, every_law)
test("no test is left out", {f.__name__ for f in tests} == set(re.findall(r'^def (\w+)\(\):\n    """', open(__file__).read(), re.M)), [f.__name__ for f in tests])
for f in tests: f()
print(f"{passed} checks of whole tables passed" + (f", {len(failed)} FAILED" if failed else ""))
sys.exit(1 if failed else 0)

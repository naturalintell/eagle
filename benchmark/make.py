#!/usr/bin/env python3
"""Fifty tasks of the five kinds that Eagle is built for, ten of each, with their answers.

    python3 benchmark/citations.py citations.json
    python3 benchmark/state_citations.py SECTIONS states.json
    python3 benchmark/nation.py SECTIONS nation.json
    python3 benchmark/make.py SEED citations.json nation.json states.json tasks.json

No answer comes from Eagle. The citations are read from the official texts of the United States Code, the Code of Federal Regulations and the codes of the States
(citations.py, nation.py, state_citations.py). The other answers come from a second version of the rules in Python, written from the statutes (tests/run.py,
tests/california_test.py, tests/startup_test.py), line by line. SEED fixes every number in every task.

The audits are about the five laws of each field with the most provisions that act on each other (`FIELDS`; the count is made from the files in law/)."""
import csv, datetime, io, json, random, re, sys
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "tests"))
_argv, sys.argv = sys.argv, sys.argv[:1]
import california_test as ca, run as us, startup_test as su  # noqa: E402
sys.argv = _argv

D, DAY = datetime.date, datetime.timedelta(days=1)
R = random.Random()
usd = lambda c: f"${c / 100:,.2f}" if c % 100 else f"${c // 100:,}"
long = lambda d: f"{d:%B} {d.day}, {d.year}"
hours = lambda m: f"{m / 60:g}"
TASKS = []
ROUND = 1


def task(kind, name, question, form, answer, files=None):
    """form: how the last line of a reply is read: places (title and section), days, amounts (in cents), numbers, lines (of a file), sections (of one code)."""
    TASKS.append({"id": f"{kind}-{name}", "kind": kind, "question": question.strip(), "form": form, "answer": answer, **({"files": files} if files else {})})


def table(rows):
    f = io.StringIO(); w = csv.writer(f, lineterminator="\n"); w.writerows(rows); return f.getvalue()


AMOUNT = "End with a line “Answer: $…” that has only the amount, to the cent."
LINES = "End with a line “Answer: ” that has only their numbers from the first column, with commas between them, such as “004, 017”."

FIELDS = {
    "pay": ["us-ca/exempt", "us-ca/workday", "us-ca/overtime", "us-ca-sf/minimum-wage", "us/overtime", "us-nj/warn", "us-ca/paga", "us-ca/final-pay", "us-ca/wage-statement", "us-ca/expenses"],
    "people": ["us-ca-sf/health-care", "us/warn", "us/fmla", "us-ca-sf/fair-chance", "us-ca-sf/parental-leave", "us-ca/cal-warn", "us-ca/stay-or-pay", "us-ca-sf/sick-leave", "us-ca/worker-status", "us-ca/leave", "us-ca-sf/schedules"],
    "company": ["us/startup/hsr", "us/startup/crowdfunding", "us/startup/qsbs", "us/startup/iso", "us-de/franchise-tax", "us/startup/research-credit", "us/startup/section-83b", "us/startup/bad-actor", "us/startup/rule-506", "us/startup/parachute",
                "us/startup/form-d", "us/startup/private-fund", "us/startup/rule-144", "us/startup/accredited-investor", "us/startup/cfius", "us-de/business-combination", "us-de/inspection"]}


def provisions(law): return len(re.findall(r"^  (?:§|[A-Z]|\d).*? of \w+ [\"“]", (HOME / "law" / f"{law}.law").read_text(encoding="utf-8"), re.M))


# ------------------------------------------------------------------------------------------------ 1. what a change to a federal statute touches


def trace(known):
    """Five chapters of the Code that other titles refer to, and five that regulations cite."""
    def parts(k):
        t, rest = k.split(" ", 1); a, b = rest.split(" to "); return t, a, b
    called = lambda v: f"“{v['head'].capitalize() if v['head'].isupper() else v['head']}”, {len(v['sections'])} sections"
    first = R.sample(sorted(known["code_chapters"]), 5)
    for k in first:
        t, a, b = parts(k); v = known["code_chapters"][k]
        task("trace", f"{t}-{a}", f"""We are drafting a bill that repeals {t} U.S.C. §§ {a} to {b} ({called(v)}). Which sections in the OTHER titles of the United States Code refer to any of these sections by its number in
their text and so need a conforming amendment? We need the complete list. Leave out sections of title {t} itself, and leave out editorial notes and tables: only the text of the law counts.
End with a line “Answer: ” that has only the sections, each as title, space, section, with commas between them, such as “5 552a, 42 1983”.""", "places", v["cited_by"])
    for k in R.sample(sorted(set(known["regulation_chapters"]) - set(first)), 5):
        t, a, b = parts(k); v = known["regulation_chapters"][k]
        task("trace", f"{t}-{a}-rules", f"""Congress is about to rewrite {t} U.S.C. §§ {a} to {b} ({called(v)}). Which sections of the Code of Federal Regulations, in any title, cite any of these sections (or a part of one) by its number in their own text, so that the agencies have to look at them again?
We need the complete list. Leave out notes on authority and source: only the text of the regulations counts.
End with a line “Answer: ” that has only the sections, each as title, space, section, with commas between them, such as “17 240.10b-5, 29 825.110”.""", "places", v["cited_by"])


# ------------------------------------------------------------------------------------------------ 2. what in all States rests on a federal statute


def nation(known):
    """Ten chapters of the Code that the codes of the States refer to."""
    for k in R.sample(sorted(known), 10):
        t, rest = k.split(" ", 1); a, b = rest.split(" to "); v = known[k]; name = v["head"].capitalize() if v["head"].isupper() else v["head"]
        task("nation", f"{t}-{a}", f"""Congress is about to repeal {t} U.S.C. §§ {a} to {b} (“{name}”, {len(v['sections'])} sections). Which sections in the codes of the 50 States and the District of Columbia refer to any of these sections (or to a part of one)
by its number in title {t} of the United States Code, so that they would point at nothing? We need the complete list for all the States. Leave out constitutions, regulations and editors' notes: only the text of the codes that is in force counts.
End with a line “Answer: ” that has only the sections, each as the two letters of the State, a space and the number of the section without the name of its code or title, with commas between them, such as “TX 661.912, NY 651, IL 105/4”.""", "state-places", v["cited_by"])


# ------------------------------------------------------------------------------------------------ 3. what a change to a State's statute touches


def state(known):
    """Ten States, one chapter of the code of each."""
    for xx in R.sample(sorted(x for x, v in known.items() if v["chapters"]), 10):
        c = known[xx]; k = R.choice(sorted(c["chapters"])); v = c["chapters"][k]; other = sorted(set(c["sections"]) - set(v["cited_by"]) - set(v["sections"]))
        task("state", f"{xx}-{k.split(' ')[0]}", f"""The legislature is about to repeal sections {k} of the {c['name']} ({len(v['sections'])} sections, from “{v['head'][0]}” to “{v['head'][1]}”). Which other sections of the {c['name']} refer to any of these sections (or to a part of one) by its number in their own text, so that they have to be changed too?
We need the complete list. Leave out the constitution, regulations and editors' notes: only the text of the code that is in force counts.
End with a line “Answer: ” that has only the numbers of the sections, with commas between them, such as “{', '.join(R.sample(other, 2))}”.""", "sections", v["cited_by"])


# ------------------------------------------------------------------------------------------------ 4 and 5. a whole file: pay twice, with new numbers; leave, health care, layoffs, stock and deals once


def sheet(kind, name, make, n, columns, intro, ask, form, key, file):
    """`make` draws the facts of one line; `columns`: header, what it is, how a line shows it; `key`: what a line adds (or whether it is on the list)."""
    if ROUND == 2 and kind != "pay": return
    rows, out = [["no", *(c[0] for c in columns)]], []
    for k in range(n):
        f = make(); no = f"{k + 1:03d}"
        rows.append([no, *(c[2](f) for c in columns)]); out.append((no, key(f)))
    listed = "\n".join(f"- {h}: {what}" for h, what, _ in columns)
    answer = [no for no, x in out if x] if form == "lines" else [round(float(sum(x for _, x in out)), 2) if form == "numbers" else sum(x for _, x in out)]
    task(kind, f"{name}-{ROUND}", f"{intro}\n{listed}\n{ask}", form, answer, {file: table(rows)})


yes = lambda k: lambda f: "yes" if f[k] else "no"
money = lambda k: lambda f: f"{f[k] / 100:.2f}".removesuffix(".00")
plain = lambda k: lambda f: f[k]


def file_():
    for m in (ca, su): m.R.seed(R.random())

    def shift():
        w = int(60 * R.choice([1, 2, 3, 3.25, 3.5, 3.75, 4, 5, 5.25, 6, 6.25, 7, 8, 9, 10, 10.25, 11, 12, 12.5])); again = w >= 60 and R.random() < .15
        planned = 60 * R.choice([4, 6, 8, 8, 8, 9, 10]); r = 50 * R.randrange(36, 80); cut = 2 * w < planned
        f = dict(worked=w, planned=planned, outside_cause=cut and R.random() < .2, own_wish=cut and R.random() < .2, second_call=again, second_worked=R.choice([30, 60]) if again else 0, meal_1=R.random() < .75, meal_1_waived=False, meal_2=R.random() < .5,
                 meal_2_waived=False, rests=R.choice([0, 1, 1, 2, 2, 3]), day_rate=r, split_shift=False, least_hour=0, day_paid=us.nearest(r * w, 60))
        f["meal_1_waived"] = not f["meal_1"] and R.random() < .4; f["meal_2_waived"] = not f["meal_2"] and R.random() < .4
        return f
    sheet("pay", "workdays", shift, 180, [
        ("scheduled", "the hours for which the person was scheduled, without a second call", lambda f: hours(f["planned"])), ("worked", "the hours worked on that day in all, a second call included", lambda f: hours(f["worked"])),
        ("called_back", "whether they were called back to work a second time on that day", yes("second_call")), ("worked_second", "the hours worked in that second call", lambda f: hours(f["second_worked"])),
        ("outside_cause", "whether the day was cut short by a cause outside our control", yes("outside_cause")), ("own_wish", "whether they asked to leave early themselves", yes("own_wish")),
        ("meal_1", "whether they got the first meal break of 30 minutes, in time and free of duty", yes("meal_1")), ("waived_1", "whether they and we had agreed to skip it", yes("meal_1_waived")),
        ("meal_2", "the same for the second meal break", yes("meal_2")), ("waived_2", "the same", yes("meal_2_waived")), ("rest_breaks", "how many paid rest breaks of ten minutes they got", plain("rests")),
        ("rate", "the regular rate of pay in dollars an hour", money("day_rate")), ("paid", "what we paid for the day in dollars", money("day_paid"))],
        "The attached file has working days in our California restaurants, each line another person who is not exempt; there is no union contract and there are no split shifts. The columns after the number:",
        f"How much do we still owe for these days, all lines together: wages, daily overtime, reporting time pay and the extra pay for breaks (leave weekly overtime, interest and penalties aside)? {AMOUNT}", "amounts", lambda f: ca.workday(f)["day_short"], "days.csv")

    def leave():
        while True:
            f = ca.situation("ca_leave"); f.update(employees=320, after_pregnancy=False, near_50=min(f["near_50"], 320), used_pregnancy=min(f["used_pregnancy"], f["disabled_weeks"]))
            # nobody asks before the hire, and nobody on the very day on which the first year ends: the statute says more than twelve months, the regulation at least twelve
            if f["hired_on"] < f["leave_from"] != ca.plus_months(f["hired_on"], 12): return f
    sheet("people", "leave", leave, 70, [
        ("near", "our employees within 75 miles of the person's workplace", plain("near_50")), ("hired_on", "the day of the hire", plain("hired_on")), ("leave_from", "the first day of the leave", plain("leave_from")),
        ("hours", "the hours worked in the 12 months before the leave", plain("hours_worked")), ("reason", "the reason of the leave", plain("why")),
        ("used", "weeks already taken in these 12 months for a new child, an own serious illness or the illness of any relative or chosen person, without those for pregnancy", lambda f: f["used_state"] // 7),
        ("used_federal", "weeks already taken in these 12 months for a new child, an own serious illness, pregnancy, or the illness of a minor or dependent child, a parent or the spouse", lambda f: f["used_federal"] // 7),
        ("used_pregnancy", "weeks already taken for this pregnancy", lambda f: f["used_pregnancy"] // 7), ("disabled", "weeks for which this pregnancy disables the person in all, those already taken included", lambda f: f["disabled_weeks"] // 7)],
        "The attached file has people at our company, which has 320 employees, all in California, and the leave for which each of them asks. The columns after the number (those on pregnancy count only for a leave for that reason):",
        "Which of them have no right to leave with protection of the job now, not even for a day: neither under the California Family Rights Act, nor under the state's pregnancy disability leave, nor under the federal Family and Medical Leave Act? "
        f"Leave aside further leave for the child afterwards. {LINES}", "lines", lambda f: not ca.leave(f)["protected_weeks"], "leave.csv")

    def care():
        f = dict(weekly_persons=140, nonprofit=False, on_day=D(2027, 3, 31), manages=R.random() < .25, yearly_pay=100 * R.choice([98000, 125000, 128861, 131000, 131763, 140000, 180000]), city_hours_week=int(60 * R.choice([6, 7.5, 8, 12, 25, 40])),
                 days_since_hire=R.choice([20, 45, 400, 700, 900, 1500]), on_medicare=R.random() < .1, waived_care=R.random() < .1, care_spent=100 * R.choice([0, 0, 200, 600, 900, 1500, 2500]), quarter_ends=D(2027, 3, 31))
        f.update({f"month_{i}": 60 * R.choice([40, 90, 130, 160, 172, 173, 180, 195]) for i in (1, 2, 3)}); return f
    sheet("people", "health-care", care, 130, [
        ("january", "the hours payable to the person in January 2027", lambda f: hours(f["month_1"])), ("february", "in February", lambda f: hours(f["month_2"])), ("march", "in March", lambda f: hours(f["month_3"])),
        ("days_employed", "the days since the hire on March 31, 2027", plain("days_since_hire")), ("city_hours", "the usual hours of work in the city in a week", lambda f: hours(f["city_hours_week"])),
        ("manager", "whether the person is a manager, a supervisor or a confidential employee", yes("manages")), ("yearly_pay", "the pay for a year in dollars", money("yearly_pay")), ("medicare", "whether they are eligible for Medicare or TRICARE", yes("on_medicare")),
        ("waiver", "whether they get care through another employer and signed the city's waiver", yes("waived_care")), ("spent", "what we have spent on their health care for the quarter, in dollars", money("care_spent"))],
        "We are a company with 140 employees in San Francisco. The attached file has all people in the first quarter of 2027. The columns after the number:",
        f"How much more must we spend for the quarter under San Francisco's Health Care Security Ordinance, person by person and then added up (more for one person does not count for another)? {AMOUNT}", "amounts", lambda f: ca.health_care(f)["care_missing"], "quarter.csv")

    def lot():
        a = R.choice([D(2025, 7, 4), D(2025, 7, 5), D(2025, 7, 3), D(2021, 1, 4) + R.randrange(1100) * DAY, D(2025, 7, 5) + R.randrange(500) * DAY]); y = R.choice([2, 3, 3, 4, 4, 5, 5, 6])
        return dict(acquired=a, sold=su.years(a, y) + R.choice([-1, 0, 1, R.randrange(300)]) * DAY, original=True, gain=100000 * R.randrange(20, 900), cost=100000 * R.randrange(1, 30), used_before=0, used_same_year=0, limit_was_reached=False, files_separately=False, is_corporation=False,
                    limit_published=1600000000, assets_published=7700000000, c_corporation=R.random() < .93, gross_assets=100 * R.choice([8000000, 20000000, 49900000, 50000000, 50000001, 62000000, 75000000, 75000001, 90000000]), field=R.choice([su.FIELDS[0]] * 9 + su.FIELDS[1:]),
                    active_share=R.choice([75, 79, 80, 85, 90, 95, 100, 100]), idle_property=False, bought_back_own=False, buyback_share=R.choice([0, 0, 0, 0, 2, 5, 6]))
    sheet("company", "founder-stock", lot, 120, [
        ("issued", "the day on which the shares were issued", plain("acquired")), ("sold", "the day of the sale, done or planned", plain("sold")), ("gain", "the gain in dollars", money("gain")), ("cost", "what the shares cost, in dollars", money("cost")),
        ("c_corporation", "whether the company was a C corporation for practically the whole time", yes("c_corporation")), ("gross_assets", "the company's gross assets right after the issue, the highest so far, in dollars", money("gross_assets")), ("field", "what the company does", plain("field")),
        ("active_percent", "how much of its assets it used in that business, in percent", plain("active_share")), ("buyback_percent", "what it bought back from anybody in the two years around the issue, in percent of the value of its stock", plain("buyback_share"))],
        "The attached file has sales of founder and employee shares, each by a different person and in a different company of the United States. All shares were bought from the company itself, nobody used the exclusion before, all file jointly, and nothing was bought back from the sellers. The columns after the number:",
        f"How much of the gain is free of federal income tax under section 1202 of the Internal Revenue Code, all lines together? {AMOUNT}", "amounts", lambda f: su.qsbs(f)["tax_free"], "lots.csv")

    def company():
        while True:
            f = su.make_franchise(); n, i = f["authorized"], f["issued"]
            f.update(second_shares=0, second_par=0, leap_year=False, days_in_force=365, par_total=R.choice([n // 100, n // 1000, n]) // 100 * 100, assets=f["assets"] // 100 * 100)
            f["millions"] = -(-su.assumed_capital(n, i, f["assets"], f["par_total"], 0, 0) // (i * su.MILLION))
            if f["large_filer"] and su.de_franchise_tax(f)["tax"] != 250000 * 100: continue  # only a company that would owe the highest tax is one
            if f["months_late"] <= 12 and f["par_total"] and (f["months_late"] > 0 or not f["report_late"]): return f
    sheet("company", "franchise-tax", company, 90, [
        ("authorized", "the authorized shares, one class", plain("authorized")), ("issued", "the issued shares", plain("issued")), ("gross_assets", "the total gross assets in dollars", money("assets")),
        ("par_total", "the par value of all authorized shares together, in dollars", money("par_total")), ("figures_in_report", "whether the annual report gives the issued shares and the gross assets", yes("gives_figures")),
        ("large_filer", "whether the company is a large corporate filer", yes("large_filer")), ("report_late", "whether the annual report came after March 1", yes("report_late")), ("months_late", "for how many months, begun ones included, the tax was unpaid after March 1", plain("months_late"))],
        "The attached file has the Delaware corporations in our portfolio; the figures held for the whole tax year 2025. The columns after the number:",
        f"How much do they owe the State of Delaware for the year, all lines together: the franchise tax by the method that the law allows and that is lowest, the penalty for a late report, and the interest on both (leave out the filing fee of the report)? {AMOUNT}", "amounts", lambda f: su.de_franchise_tax(f)["owed"], "portfolio.csv")

    def week():
        n = R.choice([5, 6, 6, 7]); ds = [int(60 * R.choice([8, 8, 8.5, 9, 10, 11, 12, 12.5, 13])) for _ in range(n)] + [0] * (7 - n)
        f = {f"day_{i + 1}": x for i, x in enumerate(ds)}; f.update(pay_rate=25 * R.randrange(72, 170), flat_bonus=100 * R.choice([0, 0, 50, 100, 150, 250]), week_paid=0); f["week_paid"] = us.nearest(f["pay_rate"] * sum(ds), 60)
        return f
    sheet("pay", "overtime", week, 110, [
        *((d, f"the hours worked on the {('first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh')[i]} day of the workweek", (lambda k: lambda f: hours(f[k]))(f"day_{i + 1}")) for i, d in enumerate(("mon", "tue", "wed", "thu", "fri", "sat", "sun"))),
        ("rate", "the hourly rate in dollars", money("pay_rate")), ("bonus", "a flat bonus in dollars for coming to work in that week, which was paid", money("flat_bonus")), ("paid", "what we paid for the hours, in dollars, without the bonus", money("week_paid"))],
        "The attached file has workweeks in our California warehouses, each line another person who is not exempt; there is no union contract and no alternative schedule. The columns after the number:",
        f"How much do we still owe in wages, all lines together, with the overtime that is due on the bonus? {AMOUNT}", "amounts", lambda f: (lambda x: x["overtime_owed"] + x["bonus_overtime"])(ca.overtime(f)), "weeks.csv")

    def paid_how():
        y = R.choice([2022, 2023, 2024, 2025, 2026]); few = R.random() < .4; hour, month, year = ca.SOFTWARE[y]; line = ca.office_line(y, few)
        f = dict(ex_year=str(y), few_employees=few, office_work=R.random() < .55, software_work=False, highly_skilled=R.random() < .75, by_the_hour=R.random() < .25, month_salary=0, year_salary=0, hour_pay=0, usual_week=2700)
        f["software_work"] = not f["office_work"] or R.random() < .1
        near = lambda x: x + R.choice([-60000, -20000, -5000, -100, 0, 100, 5000, 30000, 100000])
        if f["by_the_hour"]: f["hour_pay"] = max(2000, hour + R.choice([-1500, -500, -50, -1, 0, 1, 50, 800]))
        else: f["month_salary"] = (near(month) if f["software_work"] and R.random() < .7 else near(R.choice([line, line, ca.office_line(y, not few)]))) // 100 * 100; f["year_salary"] = 12 * f["month_salary"]
        return f
    sheet("pay", "exempt-staff", paid_how, 90, [
        ("year", "the calendar year", plain("ex_year")), ("small_employer", "yes if the employer had 25 or fewer employees in that year", yes("few_employees")),
        ("office_duties", "yes if more than half of the time goes, with real independent judgment, to managerial, administrative or professional work", yes("office_work")),
        ("software_duties", "yes if more than half of the time goes, with real independent judgment, to designing, developing or analysing software", yes("software_work")),
        ("skilled", "for software: yes if the person is highly skilled and works without close supervision", yes("highly_skilled")), ("paid_by", "how the person is paid", lambda f: "the hour" if f["by_the_hour"] else "a fixed salary"),
        ("salary_month", "the salary for a month in dollars", lambda f: "" if f["by_the_hour"] else money("month_salary")(f)), ("hourly_pay", "the pay for an hour in dollars", lambda f: money("hour_pay")(f) if f["by_the_hour"] else "")],
        "The attached file has people who work in California, each for another employer and all of them full time; the salary of a year is twelve times that of a month. The columns after the number:",
        f"Which of them are NOT exempt, so that they have to get overtime under California law (Labor Code 515(a) and 515.5)? {LINES}", "lines", lambda f: not ca.exempt(f)["ca_is_exempt"], "staff.csv")

    def underpaid():
        d = R.choice([D(2022, 7, 1) + R.randrange(1640) * DAY, R.choice([D(2023, 7, 1), D(2024, 1, 1), D(2024, 7, 1), D(2025, 1, 1), D(2025, 7, 1), D(2026, 1, 1), D(2026, 7, 1)]) + R.choice([-3, -1, 0, 1, 4]) * DAY])
        f = dict(wage_day=d, few_employees=d.year < 2023 and R.random() < .5, city_week=int(60 * R.choice([0, 0, 1, 1.5, 2, 2, 8, 24, 40])), wage_hours=60 * R.randrange(2, 60), wage_good_faith=R.random() < .35, days_unpaid=R.choice([5, 14, 30, 45, 90, 200]))
        f["wage_paid"] = R.choice([ca.STATE_WAGE[d.year][not f["few_employees"]], ca.CITY_WAGE[d.year - (d.month < 7)]]) + R.choice([-250, -100, -50, -1, 0, 0, 50]); return f
    sheet("pay", "minimum-wage", underpaid, 120, [
        ("day", "the day of the work", plain("wage_day")), ("small_employer", "yes if the employer had 25 or fewer employees then", yes("few_employees")), ("hours_in_city", "the hours that the person worked in San Francisco in that week", lambda f: hours(f["city_week"])),
        ("hours", "the hours that were paid at the rate in the next column (for those with two hours or more in San Francisco, all of them there)", lambda f: hours(f["wage_hours"])), ("paid_per_hour", "the pay for an hour, in dollars", money("wage_paid")),
        ("good_faith", "yes if the employer acted in good faith and had reasonable grounds to believe that it paid enough", yes("wage_good_faith")), ("days_late", "for how many days the wages were withheld", plain("days_unpaid"))],
        "The attached file has people who work for employers in California, some of them in San Francisco, and what they were paid. The columns after the number:",
        "How much can they claim in all, all lines together: the wages missing up to the minimum wage that applied on the day (that of the State or that of the City), liquidated damages (the same amount again as the wages missing, up to the minimum of the City where that applied) unless the employer acted in good faith, "
        f"and the amount for each day that San Francisco's Minimum Wage Ordinance gives to the employee? Leave interest aside. {AMOUNT}", "amounts", lambda f: ca.minimum_wage(f)["wage_total"], "wages.csv")

    def federal_week():
        while True:
            f = su.make_overtime(); f["control"] = "typical of an employee"
            f["regular_rate"] = max(f["regular_rate"], 1200)
            if not f["paid_by_day"] and not f["weekly_guarantee"]: continue
            if D(2019, 3, 4) <= f["week_from"] <= D(2024, 6, 10) or D(2025, 1, 6) <= f["week_from"] <= D(2026, 12, 14): return f
    sheet("pay", "federal-overtime", federal_week, 110, [
        ("week_from", "the first day of the workweek", plain("week_from")), ("hours", "the hours worked in that week", plain("hours")), ("regular_rate", "the regular rate for an hour, in dollars", money("regular_rate")),
        ("paid_over_40", "what was paid for the hours over forty, in dollars", money("overtime_paid")), ("pay_by", "how the pay is worked out", lambda f: "by the hour, day or shift" if f["paid_by_day"] else "a fixed salary"),
        ("guaranteed", "the fixed pay guaranteed for any week with some work, in dollars; for a fixed salary, the salary of a week", money("weekly_guarantee")), ("close_to_usual", "yes if that amount is reasonably related to what the person usually earns", yes("guarantee_related")),
        ("manages", "yes if the primary duty is managing the business or a department", yes("management")), ("directs_two", "yes if they regularly direct two or more other employees", yes("directs_two")), ("hires", "yes if they can hire or fire, or are listened to on it", yes("hires")),
        ("pay_in_year", "the total pay of the year in dollars", money("annual_pay")), ("office_work", "yes if the primary duty includes office or non-manual work", yes("office_work")), ("main_duty", "the main duty beside management", plain("duty_kind"))],
        "The attached file has workweeks of employees in several States, each line another person and another employer. The columns after the number:",
        f"How much overtime pay do the employers still owe under the federal Fair Labor Standards Act (29 U.S.C. 207 and 213(a)(1), 29 CFR part 541), all lines together? Leave state law and liquidated damages aside. {AMOUNT}", "amounts", lambda f: su.overtime(f)["overtime_short"], "workweeks.csv")

    def let_go():
        while True:
            site = R.choice([40, 75, 120, 149, 150, 151, 240, 600, 1600]); staff = R.choice([80, 99, 100, 101, 260, 1200, 5000]); lost = R.choice([30, 49, 50, 51, 79, 80, 120, 499, 500])
            f = dict(workforce=max(staff, site), aggregate_hours=False, site_staff=site, losses_30=lost, losses_90=lost + R.choice([0, 0, 0, 1, 20, 40]), shutdown=R.random() < .45, separate_causes=False, natural_disaster=False, unforeseeable=R.random() < .2, notice_practicable=False,
                     notice_days=R.choice([0, 0, 7, 14, 30, 45, 59, 60, 61]), days_employed=R.choice([25, 60, 80, 110, 119, 121, 400, 2500]), site_state=R.choice([x for x in us.CIRCUITS if x != "another State"]), own_last_day=D(2026, 6, 1), daily_pay=50 * R.randrange(240, 900),
                     notice_given_on=D(2026, 1, 1), first_loss_on=D(2026, 3, 1), paid_in_time=True, workdays=0)
            f["notice_practicable"] = f["unforeseeable"] and R.random() < .6
            if f["losses_90"] > site: continue
            gap = min(max(60 - f["notice_days"], 0), f["days_employed"] // 2); f["workdays"] = min(gap, gap * 5 // 7 + R.choice([0, 1]))
            return f
    sheet("people", "plant-closings", let_go, 120, [
        ("workforce", "the employees of the business in all, without part-timers", plain("workforce")), ("site", "the employees at the site, without part-timers", plain("site_staff")), ("lost_30", "how many of those at the site lose their jobs within 30 days", plain("losses_30")),
        ("lost_90", "the same within 90 days, all rounds together and all for the same cause", plain("losses_90")), ("shutdown", "yes if the site or an operating unit in it is shut down", yes("shutdown")),
        ("unforeseeable", "yes if business circumstances that nobody could reasonably foresee are the cause", yes("unforeseeable")), ("gave_what_it_could", "yes if as much notice was given as was practicable, with a short statement of the reason", yes("notice_practicable")),
        ("notice_days", "the days of written notice that the person got", plain("notice_days")), ("days_employed", "for how many days the person had been employed", plain("days_employed")), ("daily_pay", "the regular pay for a day, in dollars", money("daily_pay")),
        ("working_days", "the days on which the person would have worked in the stretch for which back pay is due", plain("workdays")), ("site_in", "where the site is", plain("site_state"))],
        "The attached file has people who lost their jobs, each at another employer; no employer with fewer than 100 full-time employees reaches 4,000 hours a week, and no natural disaster is involved. The columns after the number:",
        "How much back pay do the employers owe under the federal WARN Act (29 U.S.C. 2101 to 2104), all lines together? Where the courts of appeals differ on whether every calendar day or only working days are paid, go by the court for the site. "
        f"Leave benefits, the civil penalty and state law aside. {AMOUNT}", "amounts", lambda f: us.warn(f)["back_pay"][0], "job-losses.csv")

    def asked():
        d = R.choice([D(2026, 8, 10) + R.choice([-20, -3, -1, 0, 1, 15, 90]) * DAY, D(2025, 1, 6) + R.randrange(700) * DAY])
        return dict(staff_everywhere=R.choice([3, 4, 5, 5, 6, 40, 700]), job_in_city=60 * R.choice([4, 7, 8, 8, 9, 20, 40]), record_age=R.choice([12, 60, 83, 84, 85, 96, 150]), with_vulnerable=R.random() < .25, now_legal=R.random() < .2, violated_on=min(d, D(2026, 12, 18)), earlier=R.choice([0, 0, 0, 1, 1, 2, 3]),
                    applicants=R.choice([1, 1, 2, 5, 12]), warned_on=d)
    sheet("people", "old-convictions", asked, 130, [
        ("staff", "the people whom the employer has everywhere, owners included", plain("staff_everywhere")), ("hours_in_city", "the hours a week for which the job is done in San Francisco", lambda f: hours(f["job_in_city"])), ("day", "the day on which the employer took the conviction into account", plain("violated_on")),
        ("months_since_sentence", "the full months since the sentence, one more if some days are left over", plain("record_age")), ("with_vulnerable", "yes if the job is with minors or dependent adults, or is care for people of 65 or older", yes("with_vulnerable")),
        ("no_longer_a_crime", "yes if what the person did is no longer a crime", yes("now_legal")), ("applicants", "how many applicants the same mistake touched", plain("applicants")), ("found_before", "how many violations the City had found against this employer before", plain("earlier"))],
        "The attached file has private employers that took an applicant's conviction into account; no law requires a check for these jobs. The columns after the number:",
        "Some of these convictions were ones that an employer may never take into account under San Francisco's Fair Chance Ordinance (Police Code, article 49), because of their age or because the conduct is now legal. "
        f"Each line is one violation that the City finds, and its penalty is due for each applicant whom it touched. How much can the City ask for those, at most, all lines together? {AMOUNT}", "amounts", lambda f: (lambda x: x["fine_in_all"] if x["too_old"] else 0)(ca.fair_chance(f)), "applicants.csv")

    def deal():
        while True:
            f = su.make_merger_filing()
            f.update(cash_tender=False, second_request=False, cleared_early=False, half_before=R.random() < .08)
            if su.possible_merger_filing(f) and D(2022, 3, 1) <= f["received_on"] and f["closing_on"] <= D(2026, 12, 18) and (f["bought"] == su.VOTING or not (f["half_before"] or f["passive"])): return {k: v // 100 * 100 if k in ("held_after", "buyer_size", "target_assets", "target_sales") else v for k, v in f.items()}
    sheet("company", "merger-filings", deal, 100, [
        ("bought", "what the buyer gets", plain("bought")), ("held_after", "what all voting stock and assets of the target that the buyer holds afterwards are worth, in dollars", money("held_after")), ("buyer_size", "the larger of the buyer's total assets and yearly sales", money("buyer_size")),
        ("target_assets", "the total assets of the target", money("target_assets")), ("target_sales", "the yearly sales of the target", money("target_sales")), ("manufacturer", "yes if the target is engaged in manufacturing", yes("manufacturing")),
        ("votes_after", "the percentage of the votes that the buyer holds afterwards", plain("share_after")), ("only_investing", "yes if the buyer buys solely for the purpose of investment", yes("passive")), ("had_half", "yes if the buyer held half of the votes or more before", yes("half_before")),
        ("share_grows", "yes if the buyer's percentage of the votes grows", yes("share_grows")), ("filed_on", "the day on which the agencies received the filings", plain("received_on")), ("closing_on", "the day of the closing", plain("closing_on"))],
        "The attached file has deals, each between other companies of the United States; the figures are with everything under the same control, and none is a cash tender offer. If a filing was needed, it came on the day in the file. The columns after the number:",
        f"How much was due in filing fees for the deals that had to be notified under the Hart-Scott-Rodino Act (15 U.S.C. 18a), all lines together? {AMOUNT}", "amounts", lambda f: su.merger_filing(f)["fee"], "deals.csv")

    def backer():
        while True:
            f = su.make_crowdfunding(); f.update(is_person=True, licensed=False, insider=False, fund_employee=False, believed=False)
            f["home_value"] = 1000000 * R.randrange(30, 190); f["home_debt_before"] = f["home_value"] * R.randrange(20, 95) // 100; f["home_debt"] = min(f["home_value"], f["home_debt_before"] + R.choice([0, 0, 1, 1]) * 100000 * R.randrange(10, 400))
            income = 100 * R.choice([32000, 60000, 95000, 106999, 107000, 123999, 124000, 180000, 240000]); f.update(cf_income=income, income_last=income, income_before=income + 100 * R.choice([-9000, 0, 5000, 30000]), income_expected=True)
            f["joint_last"], f["joint_before"] = f["income_last"], f["income_before"]
            f["assets"] = f["debts"] + 100 * R.choice([20000, 60000, 106000, 124000, 125000, 400000, 990000, 1000000, 1010000, 1100000]); f["cf_day"] = R.choice([f["cf_day"], D(2022, 9, 20) + R.randrange(-400, 1500) * DAY])
            if not D(2019, 1, 7) <= f["cf_day"] <= D(2026, 12, 18): continue
            f["cf_bought"] = max(10000, su.crowdfunding({**f, "cf_bought": 0})["cf_limit"] // 100 * 100 + 100 * R.choice([-4000, -500, -1, 0, 1, 1, 500, 3000, 9000])); return f
    sheet("company", "crowdfunding-limits", backer, 70, [
        ("day", "the day of the purchase", plain("cf_day")), ("income", "the annual income of the person in the last calendar year, in dollars", money("cf_income")), ("income_year_before", "the same for the year before", money("income_before")),
        ("assets", "everything they own except the home they live in", money("assets")), ("debts", "everything they owe except debts secured by that home", money("debts")), ("home_value", "what the home is worth", money("home_value")), ("home_debt", "the debt secured by the home on that day", money("home_debt")),
        ("home_debt_60_days_before", "the debt secured by the home 60 days earlier", money("home_debt_before")), ("for_buying_the_home", "whether a rise of that debt in those 60 days was for buying the home", yes("home_debt_to_buy")),
        ("bought_in_12_months", "what the person bought in crowdfunding offerings in the 12 months up to and with this purchase, in dollars", money("cf_bought"))],
        "The attached file has people who bought shares in offerings under Regulation Crowdfunding. They are single, expect to earn as much this year as last year, hold no license, and work neither for the companies nor for a fund; the companies know all these figures and have no reason to believe anything else about them. The columns after the number:",
        f"Which of them went over the investment limit of Regulation Crowdfunding (17 CFR 227.100(a)(2)) as it stood on the day of the purchase? {LINES}", "lines", lambda f: (lambda x: x["stay_in_limit"] and f["cf_bought"] > x["cf_limit"])(su.crowdfunding(f)), "backers.csv")

    def option():
        while True:
            f = su.make_iso(); f.update(called_iso=True, not_transferable=True, this_value=5000000, earlier_value=0, good_faith=R.random() < .5)
            f.update({k: f[k] // 100 * 100 for k in ("paid_for_shares", "value_at_exercise", "sale_price")})
            if f["sold_iso_on"] <= D(2026, 12, 18) and f["voting_share"] + f["family_votes"] <= 100 and f["price"]: return f
    sheet("company", "stock-options", option, 100, [
        ("employee", "yes if the person was an employee on the day of the grant", yes("is_employee")), ("plan_approved", "yes if the shareholders approved the plan within twelve months of its adoption", yes("plan_approved")), ("plan_date", "the day on which the plan was adopted, or approved if that was earlier", plain("plan_date")),
        ("granted_on", "the day of the grant", plain("granted_on")), ("term_years", "the years for which the option can be exercised under its terms", plain("term_years")), ("price", "the exercise price of a share in dollars", money("price")), ("value_at_grant", "what a share was worth on the day of the grant", money("value_at_grant")),
        ("tried_to_value", "yes if the company tried in good faith to find that value", yes("good_faith")), ("votes", "the percentage of the votes that the person held", plain("voting_share")), ("family_votes", "the percentage that the parents, children, brothers, sisters and the spouse held", plain("family_votes")),
        ("left_on", "the last day as an employee, blank if the person was still employed at the exercise", lambda f: "" if f["still_employed"] else f["left_on"]), ("disabled", "yes if the person was totally and permanently disabled when they left", yes("disabled")),
        ("exercised_on", "the day of the exercise", plain("exercised_on")), ("sold_on", "the day of the sale of the shares", plain("sold_iso_on")), ("paid", "what the person paid for the shares at the exercise, in dollars", money("paid_for_shares")),
        ("worth_at_exercise", "what the shares were worth on that day", money("value_at_exercise")), ("sold_for", "what the sale brought", money("sale_price")), ("ordinary_sale", "yes if they were sold to a stranger in an ordinary sale, no if to family or in a wash sale", yes("arms_length"))],
        "The attached file has options that companies granted as incentive stock options, each to another person; none can be passed on during life, and none goes over the limit of $100,000 a year. All shares of the option were exercised and later sold together. The columns after the number:",
        f"How much of all this do the people have to report as wages (compensation) for federal income tax under sections 421, 422 and 83 of the Internal Revenue Code, all lines together? Leave capital gains and the alternative minimum tax aside. {AMOUNT}", "amounts", lambda f: su.iso(f)["wage_income"], "options.csv")

    def parent():
        while True:
            f = ca.situation("sf_parental_leave"); f["leave_starts"] = R.choice([D(2027, 1, 1) + R.randrange(365) * DAY, D(2026, 9, 7) + R.randrange(116) * DAY]); f["state_maximum"] = {2025: 168100, 2026: 176500, 2027: 184800}[f["leave_starts"].year]
            f["weekly_pay"] = 100 * R.randrange(600, 4200); f["state_benefit"] = min(f["state_maximum"], 100 * round(f["weekly_pay"] * R.choice([.7, .9]) / 100))
            f["week_in_city"], f["week_in_all"] = (lambda a: (60 * min(a), 60 * max(a)))([R.choice([6, 7, 8, 12, 16, 20, 24, 40]), R.choice([20, 30, 40, 40])]); f["employees"] = R.choice([12, 19, 20, 45, 99, 100, 250]); f["tenure"] = R.choice([60, 89, 90, 120, 179, 180, 181, 400, 900])
            if f["state_benefit"] <= f["weekly_pay"]: return f
    sheet("people", "parental-leave", parent, 110, [
        ("employees", "the people the employer has in all, everywhere", plain("employees")), ("leave_from", "the first day of the leave", plain("leave_starts")), ("bonding", "yes if the state pays family leave to bond with a new child, no if it pays for something else", yes("bonding")),
        ("days_employed", "the days since the first day of the job", plain("tenure")), ("hours_in_city", "the hours a week that the person works in San Francisco", lambda f: hours(f["week_in_city"])), ("hours_in_all", "the hours a week that the person works for the employer in all", lambda f: hours(f["week_in_all"])),
        ("weekly_pay", "the normal gross pay of a week, in dollars", money("weekly_pay")), ("state_pays", "what the state pays the person a week, in dollars", money("state_benefit")), ("own_policy", "yes if the employer's own policy already gives fully paid leave for as many weeks", yes("own_policy")),
        ("form_signed", "yes if the person signed the City's form", yes("agreed"))],
        "The attached file has parents in San Francisco, each with another private employer, and the leave that each of them takes. The state pays at most $1,765 a week in 2026 and $1,848 in 2027, and the City's office counts at most $2,522 of weekly pay in 2026 and $2,640 in 2027. The columns after the number:",
        f"How much do these employers have to add under the City's Paid Parental Leave Ordinance (Labor and Employment Code, article 14) for ONE week of leave, all lines together? {AMOUNT}", "amounts", lambda f: ca.parental_leave(f)["top_up"], "parents.csv")


def main():
    global ROUND
    seed, cites, land, states, out = sys.argv[1:6]
    R.seed(seed); read = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))
    for field, laws in FIELDS.items(): assert laws[:5] == sorted(laws, key=lambda x: -provisions(x))[:5], field
    trace(read(cites)); nation(read(land)); state(read(states))
    for ROUND in (1, 2): file_()
    for t in TASKS: t["kind"] = {"people": "firm", "company": "firm"}.get(t["kind"], t["kind"])
    order = ["trace", "nation", "state", "pay", "firm"]
    TASKS.sort(key=lambda t: order.index(t["kind"]))
    Path(out).write_text(json.dumps(TASKS, ensure_ascii=False, indent=1, default=str) + "\n", encoding="utf-8")
    print(len(TASKS), "tasks:", ", ".join(f"{sum(t['kind'] == k for t in TASKS)} {k}" for k in order))


if __name__ == "__main__":
    main()

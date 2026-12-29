#!/usr/bin/env python3
"""Situations at the edges of the laws, with the right answer.

    python3 tests/law_examples_test.py

The answers were worked out by hand from the provisions. Some are about what a question asks people to count: there the test looks for
the words that say so, and works the example with the right count."""

import json, os, subprocess, sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.environ.get("EAGLE_BIN") or os.path.join(HOME, ".lake/build/bin/eagle")

# the WARN Act: one site of a large employer, no exception, no notice, an employee of long standing at $200 a day
WARN = dict(workforce=640, aggregate_hours=True, site_staff=100, separate_causes=False, natural_disaster=False, unforeseeable=False,
            notice_days=0, days_employed=2000, workdays=43, daily_pay=200)
# New Jersey: ten years at $1,000 a week
NJ = dict(workforce=300, place_years="10 years", separate_causes=False, disaster=False, transfer=False, notice_days=0,
          started="2016-06-01", ended="2026-06-01", weekly_pay=1000, other_severance=0)
OT = dict({k: "typical of an employee" for k in ("control", "investment", "opportunity", "skill", "permanency")}, paid_by_day=True, weekly_guarantee=0, week_from="2026-06-01")
PAY = dict(dismissed=True, wilful=True, daily_wage=200)
CASH = dict(casino=False, known=True, filed=False, day_out=0)
NC = dict(restrains=True, business_sold=False, partnership=False, company_member=False, enforced=True)

# number in the review, law, what happened, facts, and what the answer must be: (status, least, most) or the status alone
CASES = [
    (1, "overtime", "$20 an hour, 50 hours, $300 for the ten hours over forty", dict(OT, hours=50, regular_rate=20, overtime_paid=300), dict(overtime_owed=300, overtime_short=0, pay_overtime="kept")),
    (1, "overtime", "a salary of $800 for 40 hours, 50 hours worked, $240 paid for the rest", dict(OT, paid_by_day=False, duty_kind="none of these", weekly_guarantee=800, management=False, directs_two=False, hires=False, annual_pay=41600, office_work=True, hours=50, regular_rate=20, overtime_paid=240), dict(overtime_owed=300, overtime_short=60, pay_overtime="broken")),
    (2, "overtime", "$200 a day for six days, 60 hours: $20 an hour, and the day rate has paid $400 for the last twenty", dict(OT, hours=60, regular_rate=20, overtime_paid=400), dict(overtime_owed=600, overtime_short=200, pay_overtime="broken")),
    (0, "overtime", "a manager with $500 a week in the last week of 2019", dict(paid_by_day=False, weekly_guarantee=500, annual_pay=26000, office_work=True, management=True, directs_two=True, hires=True, week_from="2019-12-29"), dict(exempt="yes")),
    (0, "overtime", "the same a year later", dict(paid_by_day=False, duty_kind="none of these", weekly_guarantee=500, annual_pay=26000, office_work=True, management=True, directs_two=True, hires=True, week_from="2020-12-28"), dict(exempt="no")),
    (0, "overtime", "a manager with $700 a week in September 2024, when the regulation said $844", dict(paid_by_day=False, weekly_guarantee=700, annual_pay=36400, office_work=True, management=True, directs_two=True, hires=True, week_from="2024-09-02"), dict(exempt="yes")),
    (0, "overtime", "$104,000 a year in 2019 and no say in hiring", dict(paid_by_day=False, weekly_guarantee=2000, annual_pay=104000, office_work=True, management=True, directs_two=True, hires=False, week_from="2019-06-03"), dict(exempt="yes")),
    (0, "overtime", "the same in 2020", dict(paid_by_day=False, duty_kind="none of these", weekly_guarantee=2000, annual_pay=104000, office_work=True, management=True, directs_two=True, hires=False, week_from="2020-06-01"), dict(exempt="no")),
    (3, "overtime", "$100,000 without the gift of $10,000", dict(week_from="2026-06-01", paid_by_day=False, duty_kind="none of these", weekly_guarantee=1900, annual_pay=100000, office_work=True, management=False, directs_two=True, hires=False), dict(exempt="no")),
    (4, "warn", "60 lose their jobs, and 20 of them were hired in the last six months", dict(WARN, shutdown=False, losses_30=40, losses_90=40), dict(notice_required=0, back_pay=0)),
    (5, "warn", "10 jobs lost by closing a unit, and 45 others for another reason: the closing", dict(WARN, site_staff=300, shutdown=True, losses_30=10, losses_90=10), dict(notice_required=0, back_pay=0)),
    (5, "warn", "the same: all 55, which do not result from the closing", dict(WARN, site_staff=300, shutdown=False, losses_30=55, losses_90=55), dict(notice_required=0, back_pay=0)),
    (6, "warn", "a flood closes the site, and nobody gets any notice: the text can be read in two ways", dict(WARN, site_state="Delaware, New Jersey or Pennsylvania", shutdown=True, losses_30=100, losses_90=100, natural_disaster=True, notice_practicable=False), dict(give_notice="court", notice_required=("court", 0, 60), back_pay=("court", 0, 12000))),
    (6, "warn", "a flood closes the site, and as much notice was given as was practicable", dict(WARN, shutdown=True, losses_30=100, losses_90=100, natural_disaster=True, notice_practicable=True, notice_days=2), dict(notice_required=0, back_pay=0)),
    (7, "warn", "the first round is 30 days after the notice, and this person goes after 75 days", dict(WARN, shutdown=True, losses_30=100, losses_90=100, notice_days=75), dict(back_pay=0)),
    (0, "warn", "no notice, in a State whose court of appeals has not decided it: 60 days if calendar days count, 43 if working days count", dict(WARN, site_state="another State", shutdown=True, losses_30=100, losses_90=100), dict(notice_required=60, violation_days=60, back_pay=("court", 8600, 12000))),
    (0, "warn", "the same in Ohio, where Saxion counts working days", dict(WARN, site_state="Kentucky, Michigan, Ohio or Tennessee", shutdown=True, losses_30=100, losses_90=100), dict(calendar_days="no", back_pay=8600)),
    (0, "warn", "the same in Pennsylvania, where North Star counts every day", dict(WARN, site_state="Delaware, New Jersey or Pennsylvania", shutdown=True, losses_30=100, losses_90=100), dict(calendar_days="yes", back_pay=12000)),
    (0, "warn", "somebody employed for 20 days gets at most ten days, whichever days count", dict(WARN, shutdown=True, losses_30=100, losses_90=100, days_employed=20, workdays=10), dict(back_pay=2000)),
    (8, "nj_warn", "three shops close, 20 people in each, at the same time", dict(NJ, lost_30=60, lost_90=60), dict(notice_required=90, statutory_severance=14000, severance_owed=14000)),
    (9, "nj_warn", "a flooded plant moves to another place", dict(NJ, lost_30=60, lost_90=60, disaster=True, transfer=True), dict(notice_required=90, severance_owed=14000)),
    (9, "nj_warn", "a flooded plant closes for good", dict(NJ, lost_30=60, lost_90=60, disaster=True), dict(notice_required=0, severance_owed=0)),
    (0, "nj_warn", "groups of 30 and 30 within 90 days: notice is due, and the text does not say whether severance pay is", dict(NJ, lost_30=30, lost_90=60), dict(notice_required=90, severance_owed=("court", 0, 14000))),
    (10, "final_pay", "fired on October 1, goes to court on October 11, still unpaid on December 27", dict(PAY, ended="2026-10-01", paid_on="2026-12-27", cut_short=True, stopped="2026-10-11"), dict(penalty=2000, days_late=87)),
    (10, "final_pay", "nobody sued or refused the money, and no date is asked for", dict(PAY, ended="2026-10-01", paid_on="2026-12-27", cut_short=False), dict(penalty=6000)),
    (10, "final_pay", "went to court on the 40th day: the 30 days were over", dict(PAY, ended="2026-10-01", paid_on="2026-12-27", cut_short=True, stopped="2026-11-10"), dict(penalty=6000)),
    (10, "final_pay", "the example in the README", dict(dismissed=True, wilful=True, ended="2026-10-02", paid_on="2026-10-16", daily_wage=800, cut_short=False), dict(penalty=11200)),
    (11, "noncompete", "a ban on working for the old firm's clients, in a contract of employment", dict(NC, employment=True), dict(void="yes", not_include="broken", not_enforce="broken")),
    (12, "noncompete", "a contract between two businesses", dict(NC, employment=False), dict(void="silent", not_enforce="does not apply")),
    (12, "noncompete", "the seller of a business promises not to compete in its area", dict(NC, employment=False, business_sold=True), dict(void="no")),
    (13, "currency_reports", "$6,000 on Saturday, December 12, and $6,000 on Monday, both counted on Monday", dict(CASH, largest=6000, day_in=12000), dict(file_report="broken")),
    (0, "currency_reports", "one person brings $6,000 for each of two firms on the same day", dict(CASH, largest=6000, day_in=12000), dict(file_report="broken")),
    (0, "overtime", "$20 an hour, 50 hours, a promised bonus of $100: $22 an hour, and the ten hours were paid with $300 and their part of the bonus", dict(OT, hours=50, regular_rate=22, overtime_paid=320), dict(overtime_owed=330, overtime_short=10, pay_overtime="broken")),
    (0, "nj_warn", "$8,000 of severance and $6,000 of back pay under the federal act", dict(NJ, lost_30=60, lost_90=60, severance_paid=14000), dict(pay_severance="kept")),
]

# what a question must say, so that people bring the right count
WORDS = [
    (1, "overtime", "regular_rate", ["without any overtime premium"]),
    (2, "overtime", "overtime_paid", ["straight time included", "day rate"]),
    (3, "overtime", "annual_pay", ["without discretionary bonuses"]),
    (4, "warn", "workforce", ["6 of the last 12 months", "even full-time"]),
    (4, "warn", "site_staff", ["6 of the last 12 months", "even full-time"]),
    (4, "warn", "losses_30", ["6 of the last 12 months", "even full-time"]),
    (4, "warn", "losses_90", ["6 of the last 12 months", "even full-time"]),
    (5, "warn", "shutdown", ["come from shutting down"]),
    (7, "warn", "notice_days", ["before the job ended"]),
    (8, "nj_warn", "lost_30", ["every place of work of the employer in New Jersey together"]),
    (8, "nj_warn", "lost_90", ["every place of work of the employer in New Jersey together"]),
    (11, "noncompete", "restrains", ["certain clients"]),
    (13, "currency_reports", "day_in", ["weekend", "next business day"]),
    (13, "currency_reports", "day_out", ["weekend", "next business day"]),
    (0, "currency_reports", "day_in", ["for anybody", "all branches"]),
    (0, "overtime", "hours", ["never an average", "sick days"]),
    (0, "overtime", "regular_rate", ["promised bonuses"]),
    (0, "warn", "losses_30", ["offered a transfer"]),
    (0, "warn", "losses_90", ["offered a transfer"]),
    (0, "nj_warn", "severance_paid", ["back pay under the federal WARN Act"]),
    (0, "iso", "this_value", ["before it vests"]),
    (0, "merger_filing", "target_assets", ["with its parent"]),
    (0, "crowdfunding", "cf_sold", ["under the same control"]),
]
MONEY = {"overtime_owed", "overtime_short", "back_pay", "statutory_severance", "severance_owed", "penalty"}


def replies(requests):
    r = subprocess.run([BIN, "lines"], cwd=HOME, input="".join(json.dumps(x) + "\n" for x in requests), capture_output=True, text=True)
    out = [json.loads(l) for l in r.stdout.splitlines()]
    assert len(out) == len(requests), r.stderr[:500]
    return out


def fits(a, want):
    """Is the answer the one that is wanted? A number is a settled value; money is counted in cents."""
    unit = 100 if a["name"] in MONEY else 1
    if want in ("kept", "broken", "does not apply"):
        return a["status"] == "settled" and a.get("duty", {}).get("verdict") == want
    if want in ("yes", "no"):
        return a["status"] == "settled" and a["range"] == [int(want == "yes")] * 2
    if isinstance(want, str):
        return a["status"] == want
    status, lo, hi = want if isinstance(want, tuple) else ("settled", want, want)
    return a["status"] == status and a["range"] == [lo * unit, hi * unit]


failed = 0
for (n, law, what, _, want), r in zip(CASES, replies([{"tool": "ask", "args": {"law": law, "facts": facts, "want": list(want), "why": False}} for _, law, _, facts, want in CASES])):
    got = {a["name"]: a for a in r.get("answers", [])}
    wrong = {k: got.get(k, r) for k, w in want.items() if k not in got or not fits(got[k], w)}
    failed += bool(wrong)
    print(f"{'FAILED' if wrong else 'ok    '}  {n or '-':>2} {law}: {what}" + (f"\n        wanted {want}, got {json.dumps(wrong)[:900]}" if wrong else ""))
laws = sorted({w[1] for w in WORDS})
asks = {l: {f["name"]: f["ask"] for f in r["facts"]} for l, r in zip(laws, replies([{"tool": "laws", "args": {"law": l}} for l in laws]))}
for n, law, name, words in WORDS:
    missing = [w for w in words if w not in asks[law][name]]
    failed += bool(missing)
    print(f"{'FAILED' if missing else 'ok    '}  {n:>2} {law}: the question for {name} says what to count" + (f": {missing} not in “{asks[law][name]}”" if missing else ""))
print(f"{failed} failed" if failed else f"{len(CASES)} situations and {len(WORDS)} questions")
sys.exit(1 if failed else 0)

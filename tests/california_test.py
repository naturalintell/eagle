#!/usr/bin/env python3
"""The California, San Francisco and AI laws, a second time.

    python3 tests/california_test.py [situations per law]

Each function below was written from the official text in sources/, not from the .law file. Situations are drawn at and around the
thresholds. The engine has to give the same numbers when all facts are known, and a range that holds the right number when some
are missing. The judge rules are compared with a search through all past cases. The commands in examples/california/README.md
are run and have to print the lines shown there.
"""

import calendar, datetime, json, os, random, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
EACH = int(sys.argv[1]) if len(sys.argv) > 1 else 40
PROGRAMS = 3
R = random.Random(20261227)
D = datetime.date
EPOCH = D(1970, 1, 1)
failed, passed = [], 0


def days(n):
    return datetime.timedelta(days=n)


def plus_months(d, m):
    y, m0 = divmod(d.year * 12 + d.month - 1 + m, 12)
    return D(y, m0 + 1, min(d.day, calendar.monthrange(y, m0 + 1)[1]))


def nearest(a, q):
    return (2 * a + q) // (2 * q)


# ---------------------------------------------------------------- the rules; money in cents, hours in minutes

def workday(f):
    """Labor Code 510, 512, 226.7; Wage Order 4, sections 5(A) and (B); Brinker for the number of rest breaks."""
    w, r = f["worked"], f["day_rate"]
    double = max(w - 720, 0)
    half = max(w - 480, 0) - double
    straight = w - half - double
    # 512(a): more than five hours, unless at most six and waived; more than ten, unless at most twelve, waived, and the first was not
    first = w > 300 and not f["meal_1"] and not (w <= 360 and f["meal_1_waived"])
    second = w > 600 and not f["meal_2"] and not (w <= 720 and f["meal_2_waived"] and not f["meal_1_waived"])
    # ten minutes per four hours or major fraction, none under three and a half hours
    rests = 0 if w < 210 else w // 240 + (w % 240 > 120)
    premium = int(first or second) + int(f["rests"] < rests)
    # furnished less than half of the scheduled day: half of it, at least two and at most four hours; a second coming counts by itself, with two hours at least
    due = not f["outside_cause"] and not f["own_wish"]
    a = w - f["second_worked"] if f["second_call"] else w
    early = max(min(max(nearest(f["planned"], 2), 120), 240) - a, 0) if 2 * a < f["planned"] and due else 0
    again = max(120 - f["second_worked"], 0) if f["second_call"] and due else 0
    report = early + again
    pay = lambda minutes, idle: nearest(r * sum(2 if m < 480 else 3 if m < 720 else 4 for m in range(int(minutes))) + 2 * r * idle, 120)
    work = nearest(r * (2 * (straight + report) + 3 * half + 4 * double), 120)
    # Wage Order 4, section 4(C): the minimum wage for the day and for one hour more, as far as the pay does not cover it
    split = max(nearest(f["least_hour"] * (w + 60), 60) - work, 0) if f["split_shift"] else 0
    return dict(split_premium=split, day_short=max(work + premium * r - f["day_paid"], 0), day_straight=straight, day_half=half, day_double=double, rests_due=rests, premium_hours=premium, premium_pay=premium * r, reporting_hours=report, first_short=early, second_short=again, paid_hours=w + report, first_pay=pay(a, early), second_pay=work - pay(a, early), work_pay=work, day_due=work + premium * r)


def overtime(f):
    """Labor Code 510: over 8 a day, over 40 a week, the seventh day; one rate only for each hour."""
    d = [f[f"day_{i}"] for i in range(1, 8)]
    seventh = all(d)
    double = sum(max(x - 720, 0) for x in d[:6]) + max(d[6] - (480 if seventh else 720), 0)
    within = sum(min(x, 480) for x in (d[:6] if seventh else d))
    straight = min(within, 2400)
    half = sum(d) - double - straight
    due, ordinary = nearest(f["pay_rate"] * (2 * straight + 3 * half + 4 * double), 120), nearest(f["pay_rate"] * straight, 60)
    out = dict(overtime_due=due - ordinary, overtime_owed=max(due - f["week_paid"], 0))
    # Alvarado: the flat bonus divided by the hours that are not overtime, times 1.5 (or 2) for each hour of overtime
    if not f["flat_bonus"] or not half + double:
        out["bonus_overtime"] = 0
    elif straight in (480, 960, 1440, 1920, 2400):
        out["bonus_overtime"] = nearest(f["flat_bonus"] * (3 * half + 4 * double), 2 * straight)
    return dict(out, week_hours=sum(d), straight_hours=straight, half_hours=half, double_hours=double, federal_overtime_hours=max(sum(d) - 2400, 0), week_due=nearest(f["pay_rate"] * (2 * straight + 3 * half + 4 * double), 120))


# the State's minimum wage in cents: employers with up to 25 people, and all others; the lines for software: hour, month, year
STATE_WAGE = {2019: (1100, 1200), 2020: (1200, 1300), 2021: (1300, 1400), 2022: (1400, 1500), 2023: (1550, 1550), 2024: (1600, 1600), 2025: (1650, 1650), 2026: (1690, 1690), 2027: (1740, 1740)}
SOFTWARE = {2019: (4541, 788362, 9460325), 2020: (4655, 808071, 9696833), 2021: (4748, 824232, 9890770), 2022: (5000, 867916, 10414981), 2023: (5380, 933878, 11206520), 2024: (5558, 964696, 11576335), 2025: (5697, 988813, 11865743), 2026: (5885, 1021444, 12257313), 2027: (6103, 1059237, 12710834)}


def office_line(year, few):
    """Labor Code 515(a): two times the minimum wage, 2,080 hours a year, one twelfth of it, up to the next cent."""
    return -(-STATE_WAGE[year][not few] * 2 * 2080 // 12)


def exempt(f):
    """Labor Code 515(a) and 515.5; 29 CFR 541.600 ($455 a week in 2019, then $684)."""
    y = int(f["ex_year"])
    line = office_line(y, f["few_employees"])
    hour, month, year = SOFTWARE[y]
    salary = not f["by_the_hour"]
    office = f["office_work"] and salary and f["month_salary"] >= line
    soft = f["software_work"] and f["highly_skilled"] and ((f["month_salary"] >= month and f["year_salary"] >= year) if salary else f["hour_pay"] >= hour)
    federal = salary and 12 * f["month_salary"] >= 5200 * (455 if y == 2019 else 684)
    return dict(soft_raise=max(year - f["year_salary"], 0), office_raise=max(line - f["month_salary"], 0), office_line=line, soft_hour=hour, soft_month=month, soft_year=year, office_exempt=office, soft_exempt=soft, ca_is_exempt=office or soft, federal_line_met=federal)


def leave(f):
    """Government Code 12945.2 and 12945; 29 U.S.C. 2611 and 2612."""
    hired, start, why = f["hired_on"], f["leave_from"], f["why"]
    pregnant = why.startswith("a disability from pregnancy")
    wider = why.startswith("a serious illness of a grown child")
    year = plus_months(hired, 12)
    state = 84 if f["employees"] >= 5 and start > year and f["hours_worked"] >= 1250 and not pregnant else 0
    federal = 84 if f["employees"] >= 50 and f["near_50"] >= 50 and start >= year and f["hours_worked"] >= 1250 and not wider else 0
    sick = max(f["disabled_weeks"] - f["used_pregnancy"], 0)  # pregnancy leave lasts as long as the disability
    pregnancy = max(min(121, f["disabled_weeks"]) - f["used_pregnancy"], 0) if f["employees"] >= 5 and pregnant else 0
    federal = max(federal - f["used_federal"], 0)
    out = dict(state_weeks=max(state - f["used_state"], 0), federal_weeks=min(federal, sick) if pregnant else federal, pregnancy_weeks=pregnancy)
    whole = max(out.values())
    # pregnancy leave first, then twelve weeks for the child, if the year of work is over by then (12945.2(a) and (p))
    second = max(84 - f["used_state"], 0) if pregnant and f["employees"] >= 5 and f["hours_worked"] >= 1250 and start + days(whole) > year else 0
    out.update(protected_weeks=whole, birth_and_child_weeks=whole + second)
    # 2 CCR 11087(f)(1)(C): after a pregnancy leave the twelve months are those before the first day of that leave
    until = f["pregnancy_from"] if f["after_pregnancy"] and why == "a new child" else start
    out.update(hours_until=until, hours_since=plus_months(until, -12))
    return dict(out, leave_until=start + days(whole - 1)) if whole else out


def leave_left(f):
    """29 U.S.C. 2612(a)(1); 29 CFR 825.200(c) and (h), 825.205(b)(1)."""
    used = f["full_weeks"] * f["week_hours"] + f["part_hours"]
    return dict(leave_whole=12 * f["week_hours"], leave_used=used, leave_hours=max(12 * f["week_hours"] - used, 0), days_come_back=plus_months(f["oldest_day"], 12))


def expenses(f):
    """Labor Code 2802; Code of Civil Procedure 685.010 (10 percent simple interest from the day of the expense)."""
    owed = (nearest(f["spent"] * f["work_percent"], 100) if f["private_too"] else f["spent"]) if f["for_work"] else 0
    # Gattuso: the rate of the Internal Revenue Service counts as reasonable; tenths of a cent for a mile
    d, n = f["spent_on"], f["miles"]
    rate = {2023: 655, 2024: 670, 2025: 700, 2026: 725 if d.month < 7 else 760}.get(d.year)
    out = dict(owed=owed, owed_interest=nearest(owed * 10 * (f["repaid_on"] - f["spent_on"]).days, 36500))
    if rate:
        by_mile = nearest(n * rate, 10)
        out.update(mileage_rate=100 * rate, mileage_pay=by_mile, mileage_short=max(by_mile - f["repaid"], 0) if n else 0)
    return out


def wage_statement(f):
    """Labor Code 226(c), (e) and (f); 1198.5(b)(1) and (k) for the personnel file: 30 days, with an agreement up to 35."""
    allowed = 21 if f["records_kind"] == "payroll records" else min(max(f["file_days"], 30), 35)
    due = f["records_asked"] + days(allowed)
    n = f["bad_stubs"]
    injured = n > 0 and f["hard_to_tell"] and f["knowing"] and not f["good_faith"]
    return dict(stub_penalty=max(min(5000 + 10000 * (n - 1), 400000), f["actual_damages"]) if injured else 0,
                records_due=due, records_late=max((f["records_given"] - due).days, 0), records_penalty=75000 if f["records_given"] > due else 0)


def paga(f):
    """Labor Code 2699(f), (g), (h), (j), (m) and (o)."""
    bad = f["found_before"] or f["malicious"]
    rate = 2500 if f["stub_only"] else 20000 if bad else 5000 if f["isolated"] else 10000
    n = f["affected_periods"]
    half = 2 if f["weekly_pay"] else 1
    sought = n * rate // half
    capped = not bad or f["stub_only"]  # (g) and (h) are closed to penalties under (f)(2)(B)
    percent = 15 if f["steps_before"] and capped else 30 if f["steps_after"] and capped else 100
    most = sought * percent // 100
    if f["cured"]:
        most = 0 if f["stub_law"] or percent < 100 else min(sought, 1500 * n // half)
    return dict(rate=rate, sought=sought, most=most, to_employees=nearest(35 * most, 100))


def stay_or_pay(f):
    """Business and Professions Code 16608; Labor Code 926."""
    share = f["demanded"] * f["retention"] <= f["received"] * (f["retention"] - f["served"])
    k = f["kind"]
    ok = k in ("a state-approved apprenticeship", "a government loan or grant program", "a loan for a home")
    ok = ok or (k.startswith("paid time off") and f["separate_paper"] and f["advance_hours"] <= 40 and not f["charges_interest"] and f["left_by_choice"])
    ok = ok or (k.startswith("tuition") and f["separate_paper"] and not f["condition_of_job"] and f["stated_amount"] and share and not f["even_if_dismissed"])
    ok = ok or (k.startswith("a bonus") and f["separate_paper"] and f["lawyer_days"] >= 5 and not f["charges_interest"] and share and f["retention"] <= 24 and f["may_defer"] and f["left_by_choice"])
    void = f["made_on"] >= D(2027, 1, 1) and f["pay_on_leaving"] and not ok
    out = dict(clause_void=void, worker_award=max(f["worker_damage"], 500000) if void else 0)
    if f["retention"] in (6, 12, 18, 24):
        out["most_back"] = f["received"] * (f["retention"] - f["served"]) // f["retention"]
        out["asked_too_much"] = max(f["demanded"] - out["most_back"], 0)
    return out


def cal_warn(f):
    """Labor Code 1400.5, 1401, 1402, 1402.5, 1403."""
    covered = f["site_persons"] >= 75
    mass = f["ca_laid_off"] >= 50
    event = covered and (mass or f["moves_away"] or f["ceases"])
    due = 60 if event and not f["calamity"] and not (f["capital_sought"] and (f["moves_away"] or f["ceases"])) else 0
    missing = max(due - f["notice_days"], 0)
    # the shorter of 60 days and half of the time employed, at a day's pay
    back = nearest(min(2 * missing, 120, f["days_employed"]) * f["ca_daily_pay"], 2) if f["half_year"] else 0
    out = dict(ca_covered=covered, ca_event=event, ca_notice=due, ca_missing=missing, ca_back_pay=back, ca_civil_penalty=0 if f["paid_in_three_weeks"] else 50000 * missing)
    return dict(out, ca_notice_by=f["ca_layoff_day"] - days(60)) if due else out


# the City's minimum wage from July 1 of the year; its health care rates from January 1: large, medium, and the pay above which managers are out
CITY_WAGE = {2018: 1500, 2019: 1559, 2020: 1607, 2021: 1632, 2022: 1699, 2023: 1807, 2024: 1867, 2025: 1918, 2026: 1961}
CITY_CARE = {2019: (293, 195, 100796), 2020: (308, 205, 104761), 2021: (318, 212, 107991), 2022: (330, 220, 109643), 2023: (340, 227, 114141), 2024: (351, 234, 121372), 2025: (385, 256, 125405), 2026: (411, 274, 128861), 2027: (449, 299, 131763)}


def minimum_wage(f):
    """The rates that the State and the City publish; Article 1 of the City's code; Labor Code 1194 and 1194.2."""
    d = f["wage_day"]
    state = STATE_WAGE[d.year][not f["few_employees"]]
    city = CITY_WAGE[d.year - (d.month < 7)]
    inside = f["city_week"] >= 120
    least = max(state, city) if inside else state
    short = nearest(max(least - f["wage_paid"], 0) * f["wage_hours"], 60)
    double, fine = 0 if f["wage_good_faith"] else short, 5000 * f["days_unpaid"] if short and inside else 0
    return dict(wage_total=short + double + fine, state_minimum=state, city_minimum=city, minimum=least, wage_short=short, wage_double=double, wage_fine=fine)


def health_care(f):
    """Article 21 of the City's code and the rates for 2019 to 2027."""
    n = f["weekly_persons"]
    large_rate, medium_rate, figure = CITY_CARE[f["on_day"].year]
    large = n >= 100
    medium = (50 if f["nonprofit"] else 20) <= n < 100
    rate = large_rate if large else medium_rate if medium else 0
    manager = f["manages"] and f["yearly_pay"] >= 100 * figure
    covered = f["city_hours_week"] >= 480 and f["days_since_hire"] >= 90 and not manager and not f["on_medicare"] and not f["waived_care"]
    hours = sum(min(f[f"month_{i}"], 172 * 60) for i in (1, 2, 3))  # in minutes
    due = nearest(rate * hours, 60) if covered else 0
    missing = max(due - f["care_spent"], 0)
    return dict(spend_by=f["quarter_ends"] + days(30), care_large=large, care_medium=medium, care_rate=rate, care_covered=covered, payable_hours=hours, care_due=due, care_missing=missing, care_penalty=min(nearest(3 * missing, 2), 10000), full_house=516 * rate * n)


def sick_leave(f):
    """Article 11 of the City's code; Labor Code 246."""
    cap = 40 if f["fewer_than_ten"] else 72
    city = 0 if f["sick_waived"] else min(cap, max(f["city_worked"] // 30 - f["sick_taken"], 0))
    state = min(80, max(f["state_worked"] // 30 - f["sick_taken"], 0)) if f["state_days"] >= 30 else 0
    open_ = f["employed_for"] >= 90
    city_now = city if open_ else 0
    state_now = min(state, max(40 - f["sick_taken_year"], 0)) if open_ else 0
    lost = max(min(f["sick_asked"], city_now) - f["sick_given"], 0)  # only what the City's own article gives
    fine = max(25000, 3 * f["sick_rate"] * lost) if lost else 0
    return dict(usable_from=f["sick_hired"] + days(89), sick_penalty=fine, city_cap=cap, city_balance=city, state_balance=state, city_usable=city_now, state_usable=state_now, usable=max(city_now, state_now))


def parental_leave(f):
    """Article 14 of the City's code as amended with effect from September 7, 2026."""
    n, s = f["employees"], f["leave_starts"]
    # 180 days for everybody until the amendment; since then only until the end of the year for the size
    longer = s < D(2026, 9, 7) or (n >= 100 and s <= D(2026, 12, 31)) or (20 <= n <= 99 and s <= D(2027, 12, 31))
    due = n >= 20 and f["bonding"] and f["tenure"] >= (180 if longer else 90) and f["week_in_city"] >= 480 and 100 * f["week_in_city"] >= 40 * f["week_in_all"]
    due = due and f["agreed"] and not f["own_policy"]
    gap = max(f["weekly_pay"] - f["state_benefit"], 0)
    # at the State's maximum: the wage is taken to be the maximum divided by 70 percent
    # (before 2025: 60 percent, section 2655(e)(3) of the Unemployment Insurance Code)
    percent, top = 60 if s.year < 2025 else 70, f["state_maximum"]
    # the City's office publishes the cap in whole dollars
    cap = {(2025, 168100): 240200, (2026, 176500): 252200, (2027, 184800): 264000}.get((s.year, top)) or nearest(100 * top, percent)
    pay = min(max(cap - top, 0), gap) if f["state_benefit"] == top else gap
    published = {2023: 1620, 2024: 1620, 2025: 1681, 2026: 1765, 2027: 1848}.get(s.year)
    out = dict(needed_tenure=180 if longer else 90, top_up_due=due, top_up=pay if due else 0, top_up_eight_weeks=8 * pay if due else 0, pay_cap=cap)
    return out if published is None else dict(out, published_maximum=100 * published)


def schedules(f):
    """Article 42: 40 stores worldwide, 20 employees in the City; one, two or four hours of pay."""
    chain = f["stores"] >= 40 and f["standard_look"] and f["city_staff"] >= 20
    long = f["shift_length"] > 240
    n = 0
    if chain and not f["shift_excuse"]:
        if f["shift_event"].startswith("moved"):
            n = 0 if f["shift_notice"] >= 7 * 1440 else 1 if f["shift_notice"] >= 1440 else 4 if long else 2
        elif f["shift_event"].startswith("on call"):
            # called off a day ahead or more, it is a scheduled shift that was cancelled (last sentence of (c)(2))
            n = 0 if f["shift_notice"] >= 7 * 1440 else 1 if f["shift_notice"] >= 1440 else 4 if long else 2
    return dict(chain=chain, extra_hours=n, extra_pay=n * f["shift_rate"], extra_short=max(n * f["shift_rate"] - f["shift_paid"], 0))


def fair_chance(f):
    """Police Code 4903, 4904(a), 4909(a)(5); for violations before August 10, 2026 the amounts of Ordinance 54-18, 4909(a)(7)."""
    city = f["staff_everywhere"] >= 5 and f["job_in_city"] >= 480
    first, second, later = (50000, 100000, 200000) if f["violated_on"] < D(2026, 8, 10) else (100000, 200000, 400000)
    each = {0: first, 1: second}.get(f["earlier"], later) if city else 0
    # 4904(h): the applicant has seven days after the notice; the eighth is the first on which the employer can decide
    out = dict(refuse_from=f["warned_on"] + days(8)) if city else {}
    return dict(out, city_applies=city, too_old=city and (f["now_legal"] or (f["record_age"] > 84 and not f["with_vulnerable"])), fine_each=each, fine_in_all=each * f["applicants"])


def flexible(f):
    """Article 32 of the City's code: 32.4(a), 32.5(b), 32.6."""
    right = f["employees"] >= 20 and f["flex_hours"] >= 480 and f["served"] >= 6 and f["care_for"]
    by = f["asked_on"] + days(21)
    out = dict(flex_right=right, answer_by=by, answer_late_days=max((f["answered_on"] - by).days, 0) if right else 0)
    if right and not f["granted"]:
        out.update(review_by=f["answered_on"] + days(30), meet_by=f["review_asked_on"] + days(21), decide_by=f["met_on"] + days(14))
    return out


def ccpa_amounts(d):
    """The line for the revenue, the two fines and the two ends of the fixed damages, which the Agency adjusts every odd year."""
    if d >= D(2027, 1, 1):
        return 2848875000, 284900, 854700, 11400, 85500
    if d >= D(2025, 1, 1):
        return 2662500000, 266300, 798800, 10700, 79900
    return 2500000000, 250000, 750000, 10000, 75000


def is_business(f):
    """Civil Code 1798.140(d); until the end of 2022, 1798.140(c) with 50,000 people."""
    line = ccpa_amounts(f["on_day"])[0]
    people = 100000 if f["on_day"] >= D(2023, 1, 1) else 50000
    return line, f["in_business"] and (f["revenue"] > line or f["traded"] >= people or f["trade_percent"] >= 50)


def privacy(f):
    """Civil Code 1798.130 and 1798.145(h) for the days, 1798.155 for the fine."""
    line, yes = is_business(f)
    fine = ccpa_amounts(f["on_day"])[2 if f["aggravated"] else 1]
    out = dict(ccpa_line=line, ccpa_business=yes, answer_late=0)
    if f["request_kind"].startswith("to delete"):  # a request to stop has 15 business days instead: title 11, 7026(f) and 7027(g)
        by = f["asked_on"] + days(90 if f["told_longer"] else 45)
        out.update(answer_by=by, extend_by=f["asked_on"] + days(45), answer_late=max((f["answered_on"] - by).days, 0) if yes else 0)
    return dict(out, privacy_fine=fine * f["privacy_violations"] if yes else 0)


def data_breach(f):
    """Civil Code 1798.150; 1798.82 for who has to be told."""
    _, yes = is_business(f)
    sue = yes and f["readable"] and f["serious_data"] and f["careless"] and f["taken"] > 0
    lo, hi = ccpa_amounts(f["on_day"])[3:]
    notice = f["holds_data"] and f["taken"] > 0 and f["readable"] and f["serious_data"]
    # (a)(2)(A) and (f): 30 days for the people and 15 for the copy, for what is found since 2026
    dated, late, found = {}, 0, f["found_on"]
    if notice and found >= D(2026, 1, 1):
        if not f["police"]:
            dated["tell_by"] = found + days(30)
            late = max((f["told_on"] - found).days - 30, 0)
        if f["taken"] > 500:
            dated["state_tell_by"] = f["told_on"] + days(15)
    return dict(dated, told_late=late, may_sue=sue, least_damages=max(lo, f["each_loss"]) * f["taken"] if sue else 0, most_damages=max(hi, f["each_loss"]) * f["taken"] if sue else 0,
                notice_due=notice, copy_due=notice and f["taken"] > 500,
                tell_owner=f["keeps_for_others"] and f["taken"] > 0 and f["readable"] and f["serious_data"])


def frontier(f):
    """Business and Professions Code 22757.11, 22757.13, 22757.15."""
    dev = f["compute"] > 100
    large = dev and f["group_revenue"] > 50000000000
    on = f["on_day"] >= D(2026, 1, 1)
    return dict(frontier_developer=dev, large_developer=large, ca_report_time=24 * 60 if f["imminent"] else 15 * 1440)


def audits(f):
    """Title 11, section 7120: who needs a cybersecurity audit."""
    line, _ = is_business(f)
    much = f["revenue"] > line and (f["processed"] >= 250000 or f["sensitive"] >= 50000)
    return dict(audit_needed=f["in_business"] and (f["trade_percent"] >= 50 or much))


def new_york(f):
    """General Business Law 1420, 1422, 1425, 1427, 1428."""
    dev = f["compute"] > 100
    large = dev and f["group_revenue"] > 50000000000
    on = dev and f["on_day"] >= D(2027, 1, 1) and f["in_new_york"] and not f["college"]
    fine = (100000000 if f["earlier_violations"] == 0 else 300000000) if on and large else 0
    return dict(ny_on=on, ny_report_time=24 * 60 if f["imminent"] else 72 * 60, ny_frontier_fine=fine, ny_daily=100000 * f["ny_days_late"] if on and large and not f["ny_statement"] else 0)


def illinois(f):
    """Public Act 104-0538, sections 5, 10(d), 25(a), 99."""
    large = f["compute"] > 100 and f["group_revenue"] > 50000000000
    on = f["on_day"] >= D(2027, 1, 1)
    return dict(il_audit_from=max(D(2028, 1, 1), f["large_since"] + days(90)), il_frontier_fine=(100000000 if f["earlier_violations"] == 0 else 300000000) if on and large else 0)


def colorado(f):
    """C.R.S. 6-1-1701, 1703 to 1706, 6-1-112(1)(a)."""
    covered = f["co_person"] and (f["scores_people"] or f["judges_staff"] or f["other_domain"]) and f["co_material"] and f["on_day"] >= D(2027, 1, 1)
    broken = covered and (not f["told_before"] or not f["co_records"] or (f["lost"] and (f["co_explained_after"] > 30 or not f["correction"])))
    repair = D(2027, 1, 1) <= f["on_day"] < D(2030, 1, 1) and not f["knowing"]
    return dict(covered_use=covered, co_can_repair=repair, co_penalty=2000000 * f["co_people"] if broken and not (repair and f["cured_after"] <= 60) else 0)


def texas(f):
    """Business and Commerce Code 551.002, 552.051(f), 552.052, 552.056, 552.104, 552.105(a)."""
    on = f["in_texas"] and f["on_day"] >= D(2026, 1, 1)
    broken = on and (f["meant_harm"] or f["meant_bias"] or (f["patients"] and not f["patients_told"]))
    most = 0 if not broken else 20000000 if not f["curable"] else 0 if f["fixed_after"] < 60 else 1200000
    n = f["tx_days"]
    return dict(tx_on=on, tx_most=most, tx_daily=4000000 * n if most else 0, tx_least=(1000000 if f["curable"] else 8000000) + 200000 * n if most else 0)


def new_york_city(f):
    """Administrative Code 20-870 to 20-872; rule 5-300."""
    tool = f["nyc_job"] and f["scores_people"] and f["weight"] != "one thing among others" and f["on_day"] >= D(2023, 1, 1)
    stale = tool and (f["on_day"] > plus_months(f["bias_audit_on"], 12) or not f["posted"])
    quiet = tool and f["nyc_resident"] and f["business_days"] < 10
    n = (f["use_days"] if stale else 0) + (f["not_told"] if quiet else 0)
    return dict(audit_good_until=plus_months(f["bias_audit_on"], 12), aedt=tool, nyc_most=max(150000 * n - 100000, 0))


def worker(f):
    """Labor Code 2775(b)(1), the ABC test, and 226.8(b) and (c); without the older test, for which there are the past cases."""
    employee = not (f["free_hand"] and f["outside_business"] and f["own_trade"])
    lo, hi = (1000000, 2500000) if f["pattern"] else (500000, 1500000)
    n = f["wilful_count"] if employee else 0
    return dict(ca_employee=employee, misclass_least=lo * n, misclass_most=hi * n)


def illinois_video(f):
    """820 ILCS 42/15 and 775 ILCS 5/8A-104(K)."""
    broken = f["il_employees"] >= 1 and (f["scores_people"] or f["judges_staff"]) and f["on_day"] >= D(2026, 1, 1) and (f["biased"] or f["zip_codes"] or not f["il_told"])
    fine = {0: 1600000, 1: 4250000}.get(f["earlier_il"], 7000000) if broken else 0
    out = dict(il_penalty=fine)
    return dict(out, delete_video_by=f["deletion_asked_on"] + days(30)) if f["il_job"] and f["recorded"] and f["deletion_asked_on"] >= D(2020, 1, 1) else out


def brokers(f):
    """Civil Code 1798.99.80, 1798.99.82, 1798.99.86: 45 days as amended by Stats. 2025, Ch. 466, and 30 days by Stats. 2026, Ch. 507."""
    _, yes = is_business(f)
    broker = yes and f["sells_strangers"] and not f["other_regime"]
    fine = (20000 if f["on_day"] >= D(2024, 1, 1) else 10000) * f["unregistered_days"] if broker and not f["registered"] else 0
    allowed = 45 if f["received_on"].year <= 2026 else 30
    if broker and f["on_day"] >= D(2026, 8, 1) and f["delete_days"] > allowed:
        fine += 20000 * f["delete_requests"] * (f["delete_days"] - allowed)
    return dict(data_broker=broker, broker_fine=fine, days_allowed=allowed, last_day=f["received_on"] + days(allowed))


def generative(f):
    """Business and Professions Code 22757.1 to 22757.5: from August 2, 2026 with more than 1,000,000 monthly users (SB 942), from September 30, 2026 without (SB 1000)."""
    d = f["on_day"]
    provider = f["makes_genai"] and not f["only_games"] and (d >= D(2026, 9, 30) or (d >= D(2026, 8, 2) and f["system_users"] > 1000000))
    platform = d >= D(2027, 1, 1) and f["sites_users"] > 2000000 and not f["only_games"]
    broken = (provider and f["makes_media"] and not (f["hidden_mark"] and f["free_tool"])) or (platform and not f["shows_origin"])
    return dict(provider=provider, mark_fine=500000 * f["mark_days"] if broken else 0)


def companion(f):
    """Business and Professions Code 22601 to 22605; 22602(c), the reminders for a minor, only in 2026."""
    d = f["on_day"]
    is_one = f["in_ca"] and f["social"] and not f["business_tool"] and not f["internal_only"]
    wrong = [
        d >= D(2026, 1, 1) and f["seems_human"] and not f["says_at_start"],
        d.year == 2026 and f["age"] == "child" and (not f["says_at_start"] or f["reminder"] > 180),
        d >= D(2026, 1, 1) and not f["protocol"],
        d >= D(2027, 7, 1) and not f["yearly_report"],
        D(2027, 1, 1) <= d < D(2031, 1, 1) and f["toy"],
    ]
    return dict(ca_companion=is_one, injured_gets=max(f["real_loss"], 100000 * f["breaches"]) if is_one and any(wrong) else 0)


LEAVE = ["a new child", "a serious illness of the employee", "a serious illness of a minor or dependent child, a parent or the spouse", "a serious illness of a grown child, a parent-in-law, sibling, grandparent, grandchild, domestic partner or chosen person", "a disability from pregnancy or childbirth"]
KINDS = ["a bonus that is not tied to performance", "tuition for a transferable degree", "a state-approved apprenticeship", "a government loan or grant program", "a loan for a home", "paid time off taken before it was earned", "something else"]


WEIGHTS = ["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]


def past(law):
    """The table of past cases of a judge rule: the facts in their order, the decision, and whether it is only a floor."""
    text = open(os.path.join(HOME, "law/us-ca", law + ".law")).read()
    rows = re.findall(r"^  past \w+: (.*?); gives (floor )?(.*?)\.$", text, re.M)
    return [(re.findall(r'"[^"]*"|\$[\d,.]+|yes|no', facts), value, bool(floor)) for facts, floor, value in rows]


# ---------------------------------------------------------------- situations

yn = lambda p=0.4: lambda: R.random() < p
def near(*xs, top=700):
    return lambda: max(0, R.choice(xs) + R.choice([-1, 0, 0, 1])) if R.random() < 0.7 else R.randrange(0, top)
def cents(*xs, top=300000):
    return lambda: max(0, R.choice(xs) + R.choice([-1, 0, 1])) if xs and R.random() < 0.6 else R.randrange(0, top)
def mins(*xs, top=1440):
    return lambda: min(top, max(0, 60 * R.choice(xs) + R.choice([-1, 0, 0, 1, 30]))) if R.random() < 0.7 else R.randrange(0, top + 1)
def about(*ds, wide=500):
    return lambda: R.choice(ds) + days(R.choice([-1, 0, 0, 1])) if R.random() < 0.6 else R.choice(ds) + days(R.randrange(-wide, wide))
def pick(*xs):
    return lambda: R.choice(xs)

NEW_YEAR = D(2027, 1, 1)
COMPANY = dict(on_day=lambda: max(D(2020, 1, 1), about(NEW_YEAR, NEW_YEAR, D(2025, 1, 1), D(2023, 1, 1), D(2021, 1, 1), wide=360)()), in_business=yn(0.9), revenue=cents(2500000000, 2662500000, 2848875000, top=6000000000), traded=near(50000, 100000, 100000, top=200000), trade_percent=near(50, top=101))
LAWS = {
    "ca_workday": (workday, dict(worked=mins(1, 2, 3.5, 5, 6, 8, 10, 12, 14), planned=mins(2, 4, 8, 10), outside_cause=yn(0.2), own_wish=yn(0.2), second_call=yn(), second_worked=mins(0.5, 1, 2, 4), meal_1=yn(), meal_1_waived=yn(), meal_2=yn(), meal_2_waived=yn(), rests=pick(0, 1, 2, 3, 4), day_rate=cents(1690, 1961, 2400), day_paid=cents(top=60000), split_shift=yn(), least_hour=cents(1690, 1961, top=3000))),
    "ca_overtime": (overtime, dict({f"day_{i}": (lambda p: lambda: 0 if R.random() < p else mins(4, 7, 8, 9, 12, 13)())(0.05 if i < 7 else 0.4) for i in range(1, 8)}, pay_rate=cents(), week_paid=cents(top=1500000), flat_bonus=cents(0, 10000, 25000, top=60000))),
    "ca_exempt": (exempt, dict(ex_year=pick(*map(str, STATE_WAGE)), few_employees=yn(), office_work=yn(), software_work=yn(0.7), highly_skilled=yn(0.8), by_the_hour=yn(), month_salary=cents(197167, 296400, top=1500000), year_salary=cents(top=20000000), hour_pay=cents(top=10000))),
    "ca_leave": (leave, dict(employees=near(5, 50), near_50=near(5, 50), hired_on=about(D(2025, 6, 1), D(2024, 2, 29)), leave_from=about(D(2026, 6, 1), D(2025, 2, 28)), hours_worked=near(1250, top=2600), after_pregnancy=yn(), pregnancy_from=lambda: D(2022, R.randrange(1, 13), R.randrange(1, 29)), why=pick(*LEAVE), used_state=lambda: 7 * R.randrange(14), used_federal=lambda: 7 * R.randrange(14), used_pregnancy=lambda: 7 * R.randrange(19), disabled_weeks=lambda: 7 * R.choice([6, 8, 12, 17, 18, R.randrange(25)]))),
    "leave_left": (leave_left, dict(week_hours=lambda: 60 * R.choice([20, 24, 32, 37, 40, 40, 40]), full_weeks=lambda: R.randrange(14), part_hours=lambda: 30 * R.choice([0, 1, 8, 16, 57, R.randrange(960)]), oldest_day=about(D(2026, 3, 2), D(2024, 2, 29)))),
    "ca_expenses": (expenses, dict(spent=cents(), for_work=yn(0.8), private_too=yn(), miles=near(0, 1000, top=3000), repaid=cents(top=100000), work_percent=near(0, 50, 99, top=101), spent_on=about(D(2025, 1, 1), D(2026, 7, 1)), repaid_on=about(D(2026, 12, 1)))),
    "ca_wage_statement": (wage_statement, dict(bad_stubs=near(0, 1, 40, 41, top=60), hard_to_tell=yn(0.8), knowing=yn(0.8), good_faith=yn(0.2), actual_damages=cents(400000), records_kind=pick("payroll records", "personnel file"), file_days=near(30, 35, top=50), records_asked=about(D(2026, 5, 1), wide=30), records_given=about(D(2026, 5, 22), wide=40))),
    "ca_paga": (paga, dict(affected_periods=near(1, 26, 1000, top=5300), found_before=yn(0.2), malicious=yn(0.2), isolated=yn(), stub_only=yn(0.3), stub_law=yn(0.3), weekly_pay=yn(), steps_before=yn(0.3), steps_after=yn(0.4), cured=yn())),
    "ca_stay_or_pay": (stay_or_pay, dict(made_on=about(NEW_YEAR), pay_on_leaving=yn(0.9), kind=pick(*KINDS[:2], *KINDS), separate_paper=yn(0.9), lawyer_days=near(5, top=8), charges_interest=yn(0.1), retention=near(12, 24, top=40), served=near(0, 6, 12, top=40), received=cents(1200000, 2400000, top=3000000), demanded=cents(600000, 1200000, 1800000, top=2000000), may_defer=yn(0.9), left_by_choice=yn(0.9), condition_of_job=yn(0.1), stated_amount=yn(0.9), even_if_dismissed=yn(0.1), advance_hours=near(40, top=80), worker_damage=cents(500000, top=900000))),
    "cal_warn": (cal_warn, dict(ca_layoff_day=about(D(2027, 3, 1)), site_persons=near(75, 100), ca_laid_off=near(50), moves_away=yn(0.2), ceases=yn(0.2), calamity=yn(0.1), capital_sought=yn(0.3), notice_days=near(0, 60, top=90), days_employed=near(60, 120, top=1000), ca_daily_pay=cents(), half_year=yn(0.8), paid_in_three_weeks=yn(0.3))),
    "sf_minimum_wage": (minimum_wage, dict(wage_day=lambda: min(max(about(*(D(y, m, 1) for y in range(2019, 2028) for m in (1, 7)), wide=180)(), D(2019, 1, 1)), D(2027, 6, 30)), few_employees=yn(), city_week=mins(2, top=2400), wage_hours=mins(0.5, 40, top=9000), wage_paid=cents(1100, 1200, 1400, 1690, *CITY_WAGE.values(), top=3000), wage_good_faith=yn(), days_unpaid=near(0, 30))),
    "sf_health_care": (health_care, dict(quarter_ends=pick(D(2026, 12, 31), D(2027, 3, 31), D(2024, 9, 30)), on_day=lambda: min(max(about(*(D(y, 1, 1) for y in CITY_CARE), wide=360)(), D(2019, 1, 1)), D(2027, 12, 31)), weekly_persons=near(20, 50, 100, top=200), nonprofit=yn(0.3), city_hours_week=mins(8, 40, top=2700), days_since_hire=near(90), month_1=mins(172, 80, top=15000), month_2=mins(172, 80, top=15000), month_3=mins(172, 80, top=15000), manages=yn(), yearly_pay=cents(*(100 * x[2] for x in CITY_CARE.values()), top=20000000), on_medicare=yn(0.1), waived_care=yn(0.1), care_spent=cents(top=300000))),
    "sf_sick_leave": (sick_leave, dict(sick_hired=about(D(2026, 1, 1)), city_worked=near(30, 1200, 2160, 2400, top=4000), state_worked=near(30, 1200, 2160, 2400, top=5000), state_days=near(30, top=300), sick_taken=near(0, 40, top=90), sick_taken_year=near(0, 40, top=60), fewer_than_ten=yn(), employed_for=near(90, 365), sick_waived=yn(0.1), sick_asked=near(8, 40, top=60), sick_given=near(0, 8, 40, top=40), sick_rate=cents(top=20000))),
    "sf_parental_leave": (parental_leave, dict(employees=near(20, 100, top=200), leave_starts=about(D(2026, 9, 7), NEW_YEAR, D(2028, 1, 1), D(2025, 1, 1), wide=300), bonding=yn(0.9), tenure=near(90, 180, top=400), week_in_city=mins(8, 16, 40, top=2400), week_in_all=mins(20, 40, top=2700), weekly_pay=cents(top=500000), state_maximum=cents(168100, top=200000), state_benefit=cents(168100, top=200000), own_policy=yn(0.1), agreed=yn(0.9))),
    "sf_schedules": (schedules, dict(stores=near(40, top=90), standard_look=yn(0.9), city_staff=near(20, top=60), shift_event=pick("nothing", "moved, cancelled or added", "on call and not called in", "moved, cancelled or added"), shift_notice=mins(24, 168, top=20000), shift_length=mins(4, 8, top=720), shift_excuse=yn(0.1), shift_rate=cents(), shift_paid=cents(0, 2000))),
    "sf_fair_chance": (fair_chance, dict(warned_on=about(D(2026, 12, 1)), staff_everywhere=near(5, top=40), job_in_city=mins(8, 40, top=2700), now_legal=yn(0.2), record_age=near(84, top=300), with_vulnerable=yn(0.2), earlier=near(0, 1, 2, top=6), applicants=near(1, 200), violated_on=lambda: max(D(2018, 10, 1), about(D(2026, 8, 10), wide=300)()))),
    "sf_flexible_work": (flexible, dict(employees=near(20, top=60), care_for=yn(0.9), flex_hours=mins(8, 40, top=2400), served=near(6, top=40), asked_on=about(D(2026, 10, 1), wide=40), answered_on=about(D(2026, 10, 22), D(2026, 11, 20), wide=40), granted=yn(), review_asked_on=about(D(2026, 11, 20)), met_on=about(D(2026, 12, 10)))),
    "ca_privacy": (privacy, dict(COMPANY, request_kind=pick("to delete, correct or know", "to delete, correct or know", "to stop a use of the data"), asked_on=about(D(2026, 10, 1), wide=60), answered_on=about(D(2026, 11, 15), D(2026, 12, 30), wide=60), told_longer=yn(), privacy_violations=near(1, 100), aggravated=yn())),
    "ca_data_breach": (data_breach, dict(COMPANY, found_on=about(D(2026, 1, 1), D(2026, 6, 1), wide=60), told_on=about(D(2026, 2, 1), D(2026, 7, 1), wide=60), police=yn(0.2), readable=yn(0.9), serious_data=yn(0.9), careless=yn(0.9), taken=near(500, 100000, top=200000), each_loss=cents(10000, 75000, 10700, 11400, 79900, 85500, top=100000), holds_data=yn(0.9), keeps_for_others=yn(0.5))),
    "ca_frontier": (frontier, dict(on_day=about(D(2026, 1, 1)), compute=near(100, top=300), group_revenue=cents(50000000000, top=90000000000), imminent=yn())),
    "ca_privacy_audits": (audits, dict(COMPANY, on_day=about(NEW_YEAR, wide=360), processed=near(250000, top=400000), sensitive=near(50000, top=90000))),
    "ca_data_brokers": (brokers, dict(COMPANY, on_day=about(D(2026, 8, 1), NEW_YEAR, D(2024, 1, 1), D(2023, 1, 1), wide=200), sells_strangers=yn(0.9), other_regime=yn(0.1), registered=yn(), delete_days=near(30, 45, top=90), unregistered_days=near(0, 100), delete_requests=near(0, 10000, top=20000), received_on=about(NEW_YEAR, wide=150))),
    "ca_generative_ai": (generative, dict(on_day=about(D(2026, 8, 2), D(2026, 9, 30), NEW_YEAR, wide=120), makes_genai=yn(0.9), system_users=near(1000000, top=3000000), makes_media=yn(0.9), only_games=yn(0.1), hidden_mark=yn(), free_tool=yn(), sites_users=near(2000000, top=4000000), shows_origin=yn(), mark_days=near(1, 30))),
    "ca_chatbots": (companion, dict(on_day=about(D(2026, 1, 1), NEW_YEAR, D(2027, 7, 1), D(2031, 1, 1), wide=200), in_ca=yn(0.95), social=yn(0.95), business_tool=yn(0.1), internal_only=yn(0.1), seems_human=yn(), says_at_start=yn(0.8), age=pick("adult", "child", "child", "not determined"), reminder=mins(3), protocol=yn(0.8), yearly_report=yn(0.7), toy=yn(0.3), breaches=near(1, 3, top=9), real_loss=cents(100000, 300000, top=900000))),
    "ny_frontier": (new_york, dict(on_day=about(NEW_YEAR), compute=near(100, top=300), group_revenue=cents(50000000000, top=90000000000), in_new_york=yn(0.9), college=yn(0.1), imminent=yn(), earlier_violations=pick(0, 0, 1, 2), ny_statement=yn(), ny_days_late=near(0, 365))),
    "il_frontier": (illinois, dict(on_day=about(NEW_YEAR), compute=near(100, top=300), group_revenue=cents(50000000000, top=90000000000), earlier_violations=pick(0, 0, 1, 2), large_since=about(D(2027, 10, 3), D(2028, 2, 29)))),
    "co_decisions": (colorado, dict(on_day=about(NEW_YEAR, D(2030, 1, 1)), co_person=yn(0.9), scores_people=yn(0.6), judges_staff=yn(0.2), other_domain=yn(0.2), co_material=yn(0.8), told_before=yn(0.8), lost=yn(0.7), co_explained_after=near(30, top=60), correction=yn(0.8), co_records=yn(0.8), knowing=yn(0.3), cured_after=near(60, top=120), co_people=near(1, 1000))),
    "ca_worker_status": (worker, dict(free_hand=yn(0.7), outside_business=yn(0.7), own_trade=yn(0.7), relation=pick("none of these"), wilful_count=near(0, 1, 12, top=60), pattern=yn())),
    "il_hiring": (illinois_video, dict(on_day=about(D(2026, 1, 1), D(2020, 1, 1)), il_employees=near(0, 1, top=30), scores_people=yn(0.8), judges_staff=yn(), biased=yn(), zip_codes=yn(0.2), il_told=yn(0.7), earlier_il=near(0, 1, 2, top=4), il_job=yn(0.9), recorded=yn(0.8), deletion_asked_on=about(D(2026, 11, 1), D(2020, 1, 1)))),
    "texas_ai": (texas, dict(on_day=about(D(2026, 1, 1)), in_texas=yn(0.9), meant_harm=yn(0.2), meant_bias=yn(0.3), patients=yn(), patients_told=yn(), curable=yn(0.7), tx_days=near(0, 30, top=200), fixed_after=near(59, 60, top=120))),
    "nyc_hiring": (new_york_city, dict(on_day=about(D(2023, 1, 1), D(2026, 3, 1)), nyc_job=yn(0.9), scores_people=yn(0.9), weight=pick(*WEIGHTS), bias_audit_on=about(D(2025, 3, 1), D(2022, 6, 1)), posted=yn(0.7), nyc_resident=yn(0.8), business_days=near(10, top=20), use_days=near(0, 1, 30), not_told=near(0, 1, 1000, top=2000))),
}
SLOW = {"ca_workday", "ca_overtime"}  # the engine takes seconds for each of these with many facts missing
MONEY = {"day_rate", "day_paid", "least_hour", "pay_rate", "week_paid", "flat_bonus", "month_salary", "year_salary", "hour_pay", "spent", "repaid", "actual_damages", "received", "demanded", "worker_damage", "ca_daily_pay", "wage_paid", "yearly_pay", "care_spent", "weekly_pay", "state_maximum", "state_benefit", "shift_rate", "shift_paid", "revenue", "group_revenue", "each_loss", "sick_rate", "real_loss"}
MINUTES = {"week_hours", "part_hours", "month_1", "month_2", "month_3", "wage_hours", "worked", "second_worked", "planned", "city_week", "city_hours_week", "flex_hours", "week_in_city", "week_in_all", "shift_notice", "shift_length", "job_in_city", "reminder"} | {f"day_{i}" for i in range(1, 8)}
DAYS = {"file_days", "days_unpaid", "days_since_hire", "state_days", "employed_for", "tenure", "notice_days", "days_employed", "used_state", "used_federal", "used_pregnancy", "disabled_weeks"}
MONTHS = {"retention", "served", "record_age"}
SMALLER = [("second_worked", "worked"), ("near_50", "employees"), ("served", "retention"), ("city_worked", "state_worked"), ("sick_taken_year", "sick_taken"), ("week_in_city", "week_in_all"), ("state_benefit", "state_maximum"), ("ca_laid_off", "site_persons"), ("spent_on", "repaid_on"), ("records_asked", "records_given"), ("asked_on", "answered_on"), ("found_on", "told_on"), ("sick_given", "sick_asked"), ("bias_audit_on", "on_day")]


def written(law, k, v):
    if isinstance(v, bool) or isinstance(v, str):
        return v
    if isinstance(v, D):
        return v.isoformat()
    if k in MONEY and not (law == "ca_paga" and k == "weekly_pay"):
        return f"${v // 100:,}.{v % 100:02d}"
    if k in MINUTES:
        return f"{v} minutes"
    return f"{v} days" if k in DAYS else f"{v} months" if k in MONTHS else str(v)


def situation(law):
    make = LAWS[law][1]
    f = {k: g() for k, g in make.items()}
    if law == "sf_parental_leave" and R.random() < 0.6:
        # at the State's maximum, half of the time the one that was published for the year
        f["state_maximum"] = {2025: 168100, 2026: 176500, 2027: 184800}.get(f["leave_starts"].year, f["state_maximum"]) if R.random() < 0.5 else f["state_maximum"]
        f["state_benefit"] = f["state_maximum"]
    if f.get("stub_only"):
        f["stub_law"] = True
    if law == "ca_exempt" and R.random() < 0.7:  # at the lines of the year
        y = int(f["ex_year"])
        for k, line in zip(("hour_pay", "month_salary", "year_salary"), SOFTWARE[y]):
            f[k] = line + R.choice([-1, 0, 0, 1])
        if R.random() < 0.5:
            f["month_salary"] = office_line(y, f["few_employees"]) + R.choice([-1, 0, 1])
    for a, b in SMALLER:
        if a in f and b in f and f[a] > f[b]:
            f[a], f[b] = f[b], f[a]
    return f


def lines(requests):
    size = -(-len(requests) // PROGRAMS)
    chunks = [requests[i : i + size] for i in range(0, len(requests), size)]

    def one(chunk):
        r = subprocess.run([BIN, "lines"], cwd=HOME, input="".join(json.dumps(q) + "\n" for q in chunk), capture_output=True, text=True)
        out = r.stdout.strip().split("\n")
        assert len(out) == len(chunk), f"{len(chunk)} requests, {len(out)} replies {r.stderr[:300]}"
        return [json.loads(l) for l in out]

    with ThreadPoolExecutor(PROGRAMS) as pool:
        return [x for xs in pool.map(one, chunks) for x in xs]


def number(v):
    return (v - EPOCH).days if isinstance(v, D) else int(v)


def test(name, ok, detail=""):
    global passed
    print(("ok    " if ok else "FAILED") + "  " + name + (f": {detail}" if detail else ""), flush=True)
    if ok:
        passed += 1
    else:
        failed.append(name)


def second_time():
    jobs = []
    for law in LAWS:
        for i in range(EACH):
            f = situation(law)
            w = {k: number(v) for k, v in LAWS[law][0](f).items()}
            some = {k: v for k, v in f.items() if R.random() < 0.65}
            if law in SLOW:
                gone = R.sample(sorted(f), 1)
                some = {k: v for k, v in f.items() if k not in gone}
            jobs += [(law, True, f, w)]
            if law not in SLOW or i % 4 == 0:
                jobs += [(law, False, some, w)]
    R.shuffle(jobs)
    asked = [{"tool": "ask", "args": {"law": l, "facts": {k: written(l, k, f[k]) if k in f else None for k in LAWS[l][1]}, "want": list(w), "why": False}} for l, _, f, w in jobs]
    replies = lines(asked)
    global rows
    rows = list(zip(jobs, asked, replies))
    for law in LAWS:
        bad, n, settled, seen = [], 0, 0, {}
        for (l, whole, f, w), q, r in rows:
            if l != law:
                continue
            if len(r.get("answers", [])) != len(w):
                bad.append(("no answer", str(r)[:400], q["args"]["facts"]))
                continue
            for a in r["answers"]:
                lo, hi = a["range"]
                x = w[a["name"]]
                n += whole
                seen.setdefault(a["name"], set()).add(x)
                settled += not whole and lo == hi and lo is not None
                if (whole and [lo, hi] != [x, x]) or (lo is not None and x < lo) or (hi is not None and x > hi):
                    bad.append((a["name"], "here", x, "engine", a["range"], q["args"]["facts"]))
        test(f"{law}: the same as the rules in Python", not bad, f"{n} answers; with facts missing, {settled} of {n} settled and none wrong" if not bad else f"{len(bad)} differ, {bad[0]}")
        dull = [k for k, v in seen.items() if len(v) < 2 and k != "ca_report_time"]
        if dull:
            print("        always the same in these situations: " + ", ".join(dull))


def courts():
    """A new case is at least as strong as a past one if no factor is weaker. That gives the floor and the ceiling."""
    side = {'"points to a contractor"': 0, '"neutral"': 1, '"points to an employee"': 2, "no": 0, "yes": 1}
    names = {"ca_worker_status": ["bo_control", "bo_distinct", "bo_regular", "bo_tools", "bo_payment"], "ca_punitive": ["pd_physical", "pd_safety", "pd_vulnerable", "pd_repeated", "pd_deceit", "pd_compensatory"]}
    for law, file, goal in [("ca_worker_status", "worker-status", "borello_employee"), ("ca_punitive", "punitive", "pd_ratio")]:
        value = lambda x: -round(float(x[1:].replace(",", "")) * 100) if x[0] == "$" else side[x]
        table = [([value(x) for x in facts], {"yes": 1, "no": 0}[v] if v in ("yes", "no") else 100 * int(v.split()[0]), floor) for facts, v, floor in past(file)]
        asked, want = [], []
        for _ in range(5 * EACH):
            if law == "ca_punitive":
                x = [R.randrange(2) for _ in range(5)] + [-max(1, R.choice([-c[0][5] for c in table]) + R.choice([-1, 0, 0, 1, 5000000, -5000000]))]
                said = ["yes" if v else "no" for v in x[:5]] + [f"${-x[5] // 100:,}.{-x[5] % 100:02d}"]
            else:
                x = [R.randrange(3) for _ in range(5)]
                said = [["points to a contractor", "neutral", "points to an employee"][v] for v in x]
            lo = max([v for c, v, _ in table if all(a <= b for a, b in zip(c, x))], default=None)
            hi = min([v for c, v, floor in table if not floor and all(a >= b for a, b in zip(c, x))], default=None)
            if law == "ca_worker_status":
                lo, hi = lo or 0, 1 if hi is None else hi
            want.append((lo or 0, hi))
            asked.append({"tool": "ask", "args": {"law": law, "facts": dict(zip(names[law], said)), "want": [goal], "why": False}})
        got = [r["answers"][0]["range"] for r in lines(asked)]
        bad = [(q["args"]["facts"], w, g) for q, w, g in zip(asked, want, got) if (w[0], w[1]) != ((g[0] or 0), g[1])]
        tight = sum(w[0] == w[1] for w in want)
        test(f"{law}: the floor and the ceiling from {len(table)} cases", not bad, f"{len(want)} situations, {tight} decided by the cases" if not bad else f"{len(bad)} differ, {bad[0]}")


def stories():
    """Every command in the README of the examples runs and prints each line shown below it."""
    text = open(os.path.join(HOME, "examples/california/README.md")).read()
    pairs = re.findall(r"```bash\n(.*?)\n```\n+```text\n(.*?)\n```", text, re.S)
    assert len(pairs) == text.count("```bash") >= 10

    def one(pair):
        r = subprocess.run(shlex.split(pair[0]), cwd=HOME, capture_output=True, text=True)
        said = r.stdout.split("\n")
        return [l for l in pair[1].split("\n") if l and not any(l in s for s in said)]

    with ThreadPoolExecutor(PROGRAMS) as pool:
        for (command, _), missing in zip(pairs, pool.map(one, pairs)):
            words = shlex.split(command)
            test("story: " + " ".join(words[1:3]), not missing, f"not printed: {missing}" if missing else words[-1])


if __name__ == "__main__":
    second_time()
    courts()
    stories()
    print(f"{len(failed)} failed" if failed else f"{passed} checks passed")
    sys.exit(1 if failed else 0)

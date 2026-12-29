#!/usr/bin/env python3
"""The startup laws, written a second time.

    lake build && python3 tests/startup_test.py [situations per law] [names of laws ...]

The rules below were written from the official texts in `sources/`, not from the files in `law/`. Both must give the same
answer on random facts at and around the thresholds, and the engine's range must hold the right answer when facts are missing.
Thirty situations per law take less than a minute; before a change to a law is merged, run that law with 700.
The commands in the two stories in `examples/startup/` must give the answers that are printed there.
"""

import calendar, json, os, random, re, shlex, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from fractions import Fraction as Fr
from datetime import date, timedelta

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(HOME, ".lake/build/bin/eagle")
EACH = int(sys.argv[1]) if len(sys.argv) > 1 else 30
ONLY = sys.argv[2:]
PROGRAMS = 3
R = random.Random(20261227)


def plus_months(d, m):
    y, m0 = divmod(d.year * 12 + d.month - 1 + m, 12)
    return date(y, m0 + 1, min(d.day, calendar.monthrange(y, m0 + 1)[1]))


def yn(p=0.5):
    return lambda: R.random() < p


def near(*xs):
    """A count at, just below or just above one of the thresholds."""
    return lambda: max(0, R.choice(xs) + R.choice([-1, 0, 0, 1]))


def cents(*dollars):
    """An amount in cents: at a threshold, one cent off, or anywhere up to twice it."""
    def make():
        x = 100 * R.choice(dollars)
        return max(0, R.choice([x, x - 1, x + 1, R.randrange(0, 2 * x + 200)]))
    return make


def pick(*options):
    return lambda: R.choice(options)


def day(a=date(2024, 1, 1), b=date(2028, 12, 31)):
    return lambda: a + timedelta(days=R.randrange((b - a).days + 1))


def around(d, *offsets):
    """The date d moved by one of the offsets in days."""
    return d + timedelta(days=R.choice(offsets or (-1, 0, 1)))


# ---------------------------------------------------------------- securities law, and Delaware's written consents

USD = 100
M = 1_000_000 * USD


def percent_of(p, x):
    """p percent of x, rounded down."""
    return p * x // 100


def next_weekday(d):
    """d itself, or the Monday after it if d is on a weekend."""
    while d.weekday() >= 5:
        d += timedelta(days=1)
    return d


def end_of_period(d, holiday):
    """The end of a period: moved past a weekend, and past a holiday on the first weekday."""
    d = next_weekday(d)
    return next_weekday(d + timedelta(days=1)) if holiday else d


def draw(generators):
    return {name: make() for name, make in generators.items()}


# ---------------------------------------------------------------- 17 CFR 230.501(a)
def accredited(f):
    # (a)(5)(i): the home is no asset; debt on it counts above its value, and below it only if it is new and not for buying the home
    above = max(0, f["home_debt"] - f["home_value"])
    now = min(f["home_debt"], f["home_value"])
    before = min(f["home_debt_before"], f["home_value"])
    new = 0 if f["home_debt_to_buy"] else max(0, now - before)
    net_worth = f["assets"] - f["debts"] - above - new
    if f["is_person"]:
        alone = min(f["income_last"], f["income_before"]) > 200_000 * USD
        joint = min(f["joint_last"], f["joint_before"]) > 300_000 * USD
        ok = (net_worth > 1 * M                                        # (a)(5)
              or (alone or joint) and f["income_expected"]             # (a)(6)
              or f["licensed"]                                         # (a)(10) and the order of 2020
              or f["fund_employee"])                                   # (a)(11)
    else:
        kind = f["entity_kind"]
        fresh = f["formed_to_invest"]
        ok = (kind == BANK                                             # (a)(1)
              or kind == COMPANY and f["entity_assets"] > 5 * M and not fresh                          # (a)(3)
              or kind == TRUST and f["entity_assets"] > 5 * M and not fresh and f["trust_directed"]    # (a)(7)
              or kind == OTHER and f["entity_investments"] > 5 * M and not fresh                       # (a)(9)
              or f["owners_accredited"])                               # (a)(8)
    ok = ok or f["insider"]                                            # (a)(4), which also covers a general partner that is a company
    return {"home_debt_above": above, "home_debt_now_inside": now, "home_debt_before_inside": before, "home_debt_new": new,
            "net_worth": net_worth, "accredited": ok, "worth_missing": max(0, 1 * M - net_worth),
            "counts_as_accredited": ok or f["believed"]}               # (a): "or who the issuer reasonably believes"


BANK = "a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund"
COMPANY = "a corporation, a partnership, a limited liability company or a charity"
TRUST = "a trust"
OTHER = "another kind of entity"


def make_accredited(easy=0.1):
    """easy: how often a status comes from something other than money."""
    f = draw({
        "is_person": yn(0.6), "income_last": cents(200_000), "income_before": cents(200_000), "income_expected": yn(0.8),
        "debts": cents(0, 30_000), "home_value": cents(0, 500_000), "home_debt": cents(0, 400_000, 500_000),
        "home_debt_before": cents(0, 400_000, 500_000), "home_debt_to_buy": yn(0.3), "assets": cents(900_000),
        "insider": yn(easy / 2), "licensed": yn(easy), "fund_employee": yn(easy),
        "entity_kind": pick(BANK, COMPANY, COMPANY, TRUST, TRUST, OTHER, OTHER),
        "entity_assets": cents(5_000_000), "entity_investments": cents(5_000_000), "formed_to_invest": yn(0.25),
        "owners_accredited": yn(0.15), "trust_directed": yn(0.7), "believed": yn(easy)})
    for year in ("last", "before"):
        f["joint_" + year] = max(f["income_" + year], cents(300_000)())
    if R.random() < 0.6:    # a net worth at the threshold
        f["assets"] = max(0, f["assets"] + 1 * M + R.choice([-1, 0, 1]) - accredited(f)["net_worth"])
    return f


def possible_accredited(f):
    return f["joint_last"] >= f["income_last"] and f["joint_before"] >= f["income_before"]


# ---------------------------------------------------------------- Regulation Crowdfunding, 17 CFR part 227
TO_COMPANY, TO_ACCREDITED = "the company", "an accredited investor"
TO_FAMILY = "a family member, a trust of the investor or of family, or somebody after a death or divorce"
TO_REGISTERED, TO_ELSE = "a buyer in a registered offering", "somebody else"


def crowdfunding(f):
    investor = accredited(f)
    income, net_worth = f["cf_income"], investor["net_worth"]
    # 86 FR 3590 (March 15, 2021): $5,000,000, the greater and not the lesser of income and net worth, no limit for the accredited;
    # 87 FR 57394 (September 20, 2022): the amounts of today
    wide, now = f["cf_day"] >= date(2021, 3, 15), f["cf_day"] >= date(2022, 9, 20)
    wealth = max(income, net_worth) if wide else min(income, net_worth)
    least, line = (2_500, 124_000) if now else (2_200, 107_000)
    # § 227.100(a)(2)(i) and (ii)
    if min(income, net_worth) < line * USD:
        limit = max(least * USD, percent_of(5, wealth))
    else:
        limit = min(line * USD, percent_of(10, wealth))
    limited = not wide or not investor["counts_as_accredited"]    # "accredited investor (as defined in Rule 501)", reasonable belief included
    cap = 5 * M if wide else 1_070_000 * USD
    # § 227.100(b)
    fits = (f["us_company"] and not f["cf_reports_to_sec"] and not f["cf_is_fund"] and not f["cf_disqualified"]
            and not f["cf_late_reports"] and not f["cf_no_plan"])
    # § 227.204: only the terms of the offering are restricted
    ad_allowed = not f["ad_names_terms"] or f["ad_minimal"] or f["ad_on_platform"]
    # § 227.100(a)(1) to (4); (4) takes only §§ 227.202 and 227.203(a)(3) and (b) out of the conditions, so § 227.204 is one
    exempt = (fits and f["cf_sold"] <= cap and (not limited or f["cf_bought"] <= limit)
              and f["on_platform"] and f["cf_disclosed"] and ad_allowed)
    # § 227.201(t)
    target = f["target"]
    review, full, first = (124_000, 618_000, 1_235_000) if now else (107_000, 535_000, 1_070_000)
    audit = target > full * USD and not (f["first_cf"] and target <= first * USD)
    # § 227.202(b)
    ends = (f["cf_reports_to_sec"] or f["reports_filed"] >= 1 and f["cf_holders"] < 300
            or f["reports_filed"] >= 3 and f["cf_assets"] <= 10 * M or f["cf_bought_back"])
    has_sold = f["cf_sold"] > 0 or not f["first_cf"]    # § 227.202(a): "an issuer that has offered and sold"
    # § 227.501(a)
    may_resell = f["resale_to"] != TO_ELSE or f["resold_on"] >= plus_months(f["issued_on"], 12)
    return {"wealth": wealth, "cf_limit": limit, "stay_in_limit": limited, "cf_company_fits": fits, "exempt_cf": exempt,
            "cf_cap": cap, "audit_needed": audit, "review_needed": target > review * USD, "ad_allowed": ad_allowed,
            "report_due": f["year_end"] + timedelta(days=120), "reports_end": ends, "yearly_report": has_sold and not ends,
            "may_resell": may_resell, "cf_investor_left": max(0, limit - f["cf_bought"]), "cf_company_left": max(0, cap - f["cf_sold"]),
            "cf_free_from": plus_months(f["issued_on"], 12)}


def make_crowdfunding():
    f = make_accredited(easy=0.04)
    f["is_person"] = R.random() < 0.9
    f["cf_day"] = R.choice([day()(), day(date(2017, 4, 12), date(2022, 12, 31))(), around(date(2021, 3, 15)), around(date(2022, 9, 20))])
    if R.random() < 0.7:    # a net worth around the threshold
        f["assets"] = max(0, f["assets"] + cents(107_000, 124_000)() - accredited(f)["net_worth"])
    f.update(draw({
        "us_company": yn(0.95), "cf_reports_to_sec": yn(0.05), "cf_is_fund": yn(0.05), "cf_disqualified": yn(0.05),
        "cf_no_plan": yn(0.05), "on_platform": yn(0.95), "cf_disclosed": yn(0.95), "cf_sold": cents(0, 1_070_000, 5_000_000, 5_000_000),
        "target": cents(107_000, 535_000, 1_070_000, 124_000, 618_000, 1_235_000), "first_cf": yn(0.5),
        "cf_income": cents(2_500, 50_000, 107_000, 124_000, 124_000, 1_240_000), "ad_names_terms": yn(0.5), "ad_minimal": yn(0.6),
        "ad_on_platform": yn(0.4), "year_end": day(), "report_filed": yn(0.5), "reports_filed": near(0, 1, 3),
        "cf_holders": near(300), "cf_assets": cents(10_000_000), "cf_bought_back": yn(0.1), "issued_on": day(),
        "resale_to": pick(TO_COMPANY, TO_ACCREDITED, TO_FAMILY, TO_REGISTERED, TO_ELSE, TO_ELSE, TO_ELSE, TO_ELSE)}))
    f["cf_late_reports"] = not f["first_cf"] and R.random() < 0.1
    f["cf_today"] = around(f["year_end"], 30, 119, 120, 121, 200)
    f["resold_on"] = around(plus_months(f["issued_on"], 12), -200, -1, 0, 1, 100)
    f["cf_bought"] = max(0, crowdfunding({**f, "cf_bought": 0})["cf_limit"] + R.choice([-100_000, -1, 0, 1, 500_000]))
    return f


# ---------------------------------------------------------------- Rule 144, 17 CFR 230.144
STOCK = "bought or granted as stock"
CONVERTED = "converted from other securities of the company with nothing added, such as a SAFE, a note or preferred stock"
WARRANT = "a cashless exercise of a warrant that was bought"
EMPLOYEE_OPTION = "an exercise of an employee option"


def resale(f):
    # (d)(1)(iii): from full payment; (d)(3)(ii) and (x): from the first security; note 2 to (d)(3)(x): not for employee options
    held_from = f["first_paid_on"] if f["how_got"] in (CONVERTED, WARRANT) else f["paid_on"]
    first_day = plus_months(held_from, 6 if f["reporting"] else 12)                # (d)(1)(i) and (ii)
    if f["affiliate"]:
        information = f["reports_complete"]                                       # (b)(2), (c)
    else:                                                                         # (b)(1)(i) and (ii)
        information = f["reports_complete"] or not f["reporting"] or f["resale_on"] >= plus_months(held_from, 12)
    one_percent = f["outstanding"] // 100
    volume = max(one_percent, f["weekly_volume"])                                 # (e)(1)
    shell_ok = not f["shell"] or f["shell_cured"]                                 # (i)
    notice = f["affiliate"] and (f["selling"] > 5_000 or f["price_of_all"] > 50_000 * USD)    # (h)
    sell = shell_ok and f["resale_on"] >= first_day and information
    if f["affiliate"]:                                                            # (b)(2): all conditions of the section
        sell = sell and f["selling"] <= volume and f["proper_manner"] and (f["form_144"] or not notice)
    return {"held_from": held_from, "first_day": first_day, "information_ok": information, "one_percent": one_percent,
            "volume_limit": volume, "shell_ok": shell_ok, "form_144_needed": notice, "file_144": notice, "may_sell": sell,
            "shares_left": max(0, volume - f["sold_before"])}


def make_resale():
    f = draw({
        "affiliate": yn(0.6), "reporting": yn(0.6), "reports_complete": yn(0.75), "shell": yn(0.2), "shell_cured": yn(0.5),
        "how_got": pick(STOCK, CONVERTED, WARRANT, EMPLOYEE_OPTION), "paid_on": day(), "selling": near(100, 5_000, 5_000),
        "outstanding": pick(500_000, 499_999, 500_100, 1_000_000, 10_000_050), "weekly_volume": near(0, 0, 100, 5_000, 6_000),
        "price_of_all": cents(50_000), "sold_before": near(0, 100, 4_999, 9_999), "proper_manner": yn(0.85), "form_144": yn(0.7)})
    f["first_paid_on"] = f["paid_on"] - timedelta(days=R.choice([0, 1, 90, 200, 400, 900]))
    held_from = f["first_paid_on"] if f["how_got"] in (CONVERTED, WARRANT) else f["paid_on"]
    f["resale_on"] = max(f["paid_on"], around(plus_months(held_from, R.choice([6, 12, 12])), -1, 0, 1, 60))
    if R.random() < 0.3:    # at the limit of volume
        f["selling"] = max(0, max(f["outstanding"] // 100, f["weekly_volume"]) + R.choice([-1, 0, 1]))
    return f


# ---------------------------------------------------------------- Rule 701, 17 CFR 230.701
EMPLOYEE = "an employee, an officer or a director"
CONSULTANT = "a consultant or an adviser who is a person"
ADVICE_COMPANY = "a company that gives advice or services"
INVESTOR = "an investor or somebody else"


def team_equity(f):
    company = not f["company_is_fund"] and (not f["public_reporting"] or f["offered_before"])         # (b)(1) and (2)
    person = f["receiver"] == EMPLOYEE or f["receiver"] == CONSULTANT and not f["raises_capital"]     # (c), (c)(1)
    asset_limit = percent_of(15, f["balance_assets"])                                                 # (d)(2)(ii)
    price_limit = max(1 * M, asset_limit)                                                             # (d)(2)(i) and (ii)
    share_limit = percent_of(15, f["class_outstanding"])                                              # (d)(2)(iii)
    within = f["price_12"] <= price_limit or f["shares_12"] <= share_limit
    disclose = f["price_12"] > 10 * M                                                                 # (e)
    exempt = (company and person and f["written_plan"] and within and f["plan_copy"]
              and (f["full_disclosure"] or not disclose))                                             # (a)
    return {"company_can": company, "person_can": person, "asset_limit": asset_limit, "price_limit": price_limit,
            "share_limit": share_limit, "room_shares": max(0, share_limit - f["shares_12"]), "room_money": max(0, price_limit - f["price_12"]), "within_limits": within, "room_plain": max(0, 10 * M - f["price_12"]), "disclose_fully": disclose, "exempt_701": exempt}


def make_team_equity():
    f = draw({
        "public_reporting": yn(0.2), "offered_before": yn(0.6), "company_is_fund": yn(0.05), "written_plan": yn(0.93),
        "receiver": pick(EMPLOYEE, EMPLOYEE, EMPLOYEE, CONSULTANT, CONSULTANT, ADVICE_COMPANY, INVESTOR), "raises_capital": yn(0.3),
        "plan_copy": yn(0.93), "price_12": cents(1_000_000, 10_000_000, 10_000_000),
        "balance_assets": cents(6_666_667, 20_000_000, 66_666_667, 100_000_000),
        "class_outstanding": near(1_000_000, 10_000_007), "full_disclosure": yn(0.6)})
    f["shares_12"] = percent_of(15, f["class_outstanding"]) + R.choice([-1, 0, 1, 1, 1_000_000])
    if R.random() < 0.3:
        f["price_12"] = max(1 * M, percent_of(15, f["balance_assets"])) + R.choice([-1, 0, 1])
    return f


# ---------------------------------------------------------------- Form D, 17 CFR 230.503 and 230.507
def form_d(f):
    fifteenth = f["first_sale"] + timedelta(days=15)                              # § 230.503(a)(1)
    # § 230.503(a)(3)(iii): on or before the first anniversary of the last filing, if the offering goes on
    next_year = plus_months(f["last_notice_on"], 12)
    filed = f["uses_reg_d"] and f["form_filed"]
    # § 230.503(a)(3)(ii): not after the end of the offering, and (E) not for an increase of up to 10 percent
    change = f["still_selling"] and (f["other_change"] or 10 * f["amount_now"] > 11 * f["amount_filed"])
    return {"fifteenth_day": fifteenth, "filing_day": next_weekday(fifteenth),
            "form_due": end_of_period(fifteenth, f["due_day_holiday"]), "file_form_d": f["uses_reg_d"], "next_year_due": next_year,
            "renew_form_d": filed and f["still_selling"] and f["today"] > next_year, "change_counts": f["mistake"] or change,
            "amend_form_d": filed and (f["mistake"] or change),                   # (a)(3)(i): a mistake at any time
            "barred_for_filing": barred_for_filing(f)}


def barred_for_filing(f):
    return f["enjoined"] and not f["sec_relief"]                                  # § 230.507(a) and (b)


def make_form_d():
    f = draw({
        "uses_reg_d": yn(0.9), "first_sale": day(), "due_day_holiday": yn(0.25), "form_filed": yn(0.8), "still_selling": yn(0.7),
        "amended": yn(0.5), "mistake": yn(0.25), "amount_filed": cents(1_000_000, 5_000_000), "other_change": yn(0.25),
        "enjoined": yn(0.4), "sec_relief": yn(0.4)})
    f["amount_now"] = max(0, f["amount_filed"] * 11 // 10 + R.choice([-1, 0, 0, 1, 1, -f["amount_filed"] // 10]))
    f["form_filed_on"] = around(f["first_sale"], 0, 10, 15, 16, 30)
    f["last_notice_on"] = max(f["form_filed_on"], around(f["form_filed_on"], 0, 0, 100, 365))
    f["today"] = around(plus_months(f["last_notice_on"], 12), -200, -1, 0, 1, 90)
    return f


# ---------------------------------------------------------------- Rule 504, 17 CFR 230.504
STATE_ALL = "registered in every State of sale, with a disclosure document delivered before the sale"
STATE_ONE = ("registered in at least one State, with that document delivered to every buyer before the sale, "
             "also in States without such a procedure")
STATE_EXEMPT = "a State exemption that allows public offers, with sales to accredited investors only"
STATE_NONE = "none of these"


def small_offering(f):
    cap = 10 * M if f["first_sale"] >= date(2021, 3, 15) else 5 * M               # (b)(2), 86 FR 3598
    left = max(0, cap - f["counted_before"])
    public = f["state_way"] != STATE_NONE                                         # (b)(1)(i) to (iii): § 230.502(c) and (d) fall away
    # (a)(1) to (3); (b)(3) and § 230.507: "no exemption ... shall be available" for this issuer
    fits = (not f["reports_to_sec"] and not f["is_fund"] and not f["no_plan"] and not f["bad_actor_present"]
            and not barred_for_filing(f))
    exempt = fits and f["this_offering"] <= left and (public or f["resale_care"] and not f["offered_publicly"])    # § 230.502(c), (d)
    return {"cap_504": cap, "limit_left": left, "may_go_public": public, "company_fits": fits, "exempt_504": exempt, "resale_free": exempt and public}    # § 230.504(b)(1): "offers and sales under this" section


def make_small_offering():
    f = draw({
        "first_sale": lambda: R.choice([day()(), day(date(2019, 1, 1), date(2021, 12, 31))(), around(date(2021, 3, 15))]),
        "counted_before": cents(0, 4_000_000, 5_000_000, 10_000_000), "reports_to_sec": yn(0.08), "is_fund": yn(0.08), "no_plan": yn(0.08),
        "bad_actor_present": yn(0.08), "offered_publicly": yn(0.5), "resale_care": yn(0.8),
        "state_way": pick(STATE_ALL, STATE_ONE, STATE_EXEMPT, STATE_NONE, STATE_NONE),
        "enjoined": yn(0.12), "sec_relief": yn(0.4)})
    f["this_offering"] = max(0, max(0, R.choice([5, 10]) * M - f["counted_before"]) + R.choice([-1 * M, -1, 0, 1, 1 * M]))
    return f


# ---------------------------------------------------------------- Rule 506, 17 CFR 230.506
QUIET, PUBLIC = "Rule 506(b), the quiet round", "Rule 506(c), the public round"


def private_round(f):
    quiet = f["route"] == QUIET
    plain = f["unaccredited"] > 0
    solicits = f["public_offer"] and not (f["demo_day"] and f["demo_day_rules"])                # §§ 230.502(c), 230.148
    fit_b = f["unaccredited_90"] <= 35 and (f["can_judge"] or not plain)                        # § 230.506(b)(2)
    # §§ 230.506(b)(1) and (c)(1) with 230.502(d); 230.506(d); 230.507
    common_conditions = f["resale_care"] and not f["bad_actor_present"] and not barred_for_filing(f)
    b_open = common_conditions and not solicits and fit_b and (f["papers_given"] or not plain)  # § 230.502(b)(1) and (c)
    c_open = common_conditions and not plain and f["verified"]                                  # § 230.506(c)(2)
    exempt = b_open or c_open    # § 230.506(a): "that satisfy the conditions in paragraph (b) or (c)"
    # § 230.508(a)(2): public offers and too many buyers are always significant, on the road where they are forbidden
    never_forgiven = quiet and (solicits or f["unaccredited_90"] > 35)
    return {"solicits": solicits, "buyers_fit_b": fit_b, "b_open": b_open, "c_open": c_open, "exempt_round": exempt,
            "states_kept_out": exempt,                                                          # 15 U.S.C. 77r(a)(1), (b)(4)(F)
            "stay_quiet": quiet, "keep_to_35": quiet, "inform": quiet and plain, "only_accredited": not quiet, "verify": not quiet,
            "small_slip": not never_forgiven,
            "plain_buyers_left": max(0, 35 - f["unaccredited_90"]) if quiet else 0}             # §§ 230.506(b)(2)(i), (c)(2)(i)


def make_private_round():
    f = draw({
        "route": pick(QUIET, QUIET, PUBLIC), "public_offer": yn(0.5), "demo_day": yn(0.5), "demo_day_rules": yn(0.7),
        "unaccredited": near(0, 0, 0, 1, 10, 35), "can_judge": yn(0.85), "papers_given": yn(0.85), "verified": yn(0.6),
        "resale_care": yn(0.93), "bad_actor_present": yn(0.07), "enjoined": yn(0.12), "sec_relief": yn(0.4)})
    f["unaccredited_90"] = max(f["unaccredited"], near(0, 20, 35, 35)())
    return f


# ---------------------------------------------------------------- Integration, 17 CFR 230.152
R_QUIET = "a round that may not be offered in public, such as Rule 506(b)"
R_PUBLIC = "a round that may be offered in public, such as Rule 506(c) or Regulation Crowdfunding"
R_TEAM = "grants to the team under Rule 701 or an employee plan, or sales abroad under Regulation S"
R_REGISTERED = "a registered offering, such as an IPO"


def two_rounds(f):
    first, second, over = f["first_kind"], f["second_kind"], f["first_over"]
    gap = max(0, (f["second_began"] - f["first_ended"]).days)
    far = over and gap > 30                                                       # (b)(1): "more than 30 calendar days"
    # (a)(1) applies to a quiet second round through the proviso of (b)(1), or because no safe harbor applies
    # (day 30 itself belongs to both halves of (b)(1)); and to a quiet first round that is still open beside another
    look = R_TEAM not in (first, second) and (second == R_QUIET and (first == R_PUBLIC or not far) or first == R_QUIET and not over)
    harbor = (far and (not look or f["no_buyer_from_public"])                     # (b)(1)
              or R_TEAM in (first, second)                                        # (b)(2)
              or second == R_REGISTERED and over and (first == R_QUIET            # (b)(3)(i); (iii) is within (b)(1)
                                                      or f["first_public_professional"])    # (b)(3)(ii)
              or second == R_PUBLIC and over)                                     # (b)(4)
    harbor = harbor and not f["scheme"]                                           # introduction: no way around registration
    if harbor:
        apart = True
    elif f["scheme"] or not f["each_stands"]:                                     # introduction; (a)
        apart = False
    else:
        apart = f["no_buyer_from_public"] or not look                             # (a)(1)
    return {"gap": gap, "needs_look": look, "safe_harbor": harbor, "apart": apart, "thirty_over": f["first_ended"] + timedelta(days=31)}


def make_two_rounds():
    f = draw({
        "first_kind": pick(R_QUIET, R_QUIET, R_PUBLIC, R_PUBLIC, R_PUBLIC, R_TEAM),
        "second_kind": pick(R_QUIET, R_QUIET, R_QUIET, R_PUBLIC, R_PUBLIC, R_REGISTERED, R_REGISTERED, R_TEAM),
        "first_ended": day(), "first_over": yn(0.75), "no_buyer_from_public": yn(0.6), "each_stands": yn(0.6), "scheme": yn(0.1),
        "first_public_professional": yn(0.3)})
    f["first_public_professional"] = f["first_public_professional"] and f["first_kind"] == R_PUBLIC
    sign = 1 if f["first_over"] else -1
    f["second_began"] = f["first_ended"] + timedelta(days=sign * R.choice([0, 1, 15, 29, 30, 30, 31, 31, 32, 90]))
    return f


def possible_two_rounds(f):
    return f["first_ended"] <= f["second_began"] if f["first_over"] else f["first_ended"] >= f["second_began"]


# ---------------------------------------------------------------- 15 U.S.C. 78l(g), 17 CFR 240.12g-1, 12g5-1, 12g-6
def record_holders(f):
    crowd_out = f["crowd_reports"] and f["crowd_agent"] and f["total_assets"] <= 25 * M    # § 240.12g-6(a)
    staff_out = f["staff_exempt"]                                                 # § 240.12g5-1(a)(8)
    crowd = 0 if crowd_out else f["crowd_holders"]
    crowd_plain = 0 if crowd_out else f["crowd_plain"]
    staff = 0 if staff_out else f["staff_holders"]
    staff_plain = 0 if staff_out else f["staff_plain"]
    counted = f["holders"] + crowd + staff
    plain = f["plain_holders"] + crowd_plain + staff_plain
    # § 78l(g)(1)(A) and (B); § 240.12g-1
    must = f["total_assets"] > 10 * M and (counted >= 2_000 or plain >= 500 and not f["is_bank"])
    room = max(0, 1_999 - counted)
    return {"holders_left": room, "plain_left": room if f["is_bank"] else max(0, min(room, 499 - plain)), "crowd_left_out": crowd_out, "staff_left_out": staff_out, "crowd_counted": crowd, "crowd_plain_counted": crowd_plain,
            "staff_counted": staff, "staff_plain_counted": staff_plain, "counted": counted, "counted_plain": plain,
            "must_register": must, "register_by": f["fiscal_year_end"] + timedelta(days=120), "register": must}


def make_record_holders():
    f = draw({
        "fiscal_year_end": day(), "total_assets": cents(10_000_000, 10_000_000, 25_000_000, 25_000_000), "staff_holders": near(0, 100, 700),
        "staff_exempt": yn(0.6), "crowd_holders": near(0, 150, 800), "crowd_reports": yn(0.8), "crowd_agent": yn(0.8),
        "is_bank": yn(0.2), "registered": yn(0.4), "holders": near(0, 300, 600), "plain_holders": lambda: 0})
    f["staff_plain"] = R.randrange(min(300, f["staff_holders"]) + 1)
    f["crowd_plain"] = R.randrange(min(300, f["crowd_holders"]) + 1)
    if R.random() < 0.5:    # near 2,000 holders in all
        f["holders"] = max(0, near(2_000)() - record_holders(f)["counted"] + f["holders"])
    f["plain_holders"] = R.randrange(min(500, f["holders"]) + 1)
    if R.random() < 0.6:    # near 500 without accreditation
        f["plain_holders"] = min(f["holders"], max(0, near(500)() - record_holders({**f, "plain_holders": 0})["counted_plain"]))
    f["date_now"] = around(f["fiscal_year_end"], 30, 119, 120, 121, 200)
    f["registered_on"] = around(f["fiscal_year_end"], 30, 119, 120, 121, 200)
    return f


def possible_record_holders(f):
    return (f["plain_holders"] <= f["holders"] and f["staff_plain"] <= f["staff_holders"]
            and f["crowd_plain"] <= f["crowd_holders"])


# ---------------------------------------------------------------- 17 CFR 275.203(l)-1 and 275.203(m)-1, 15 U.S.C. 80b-3(l), (m)
def fund_adviser(f):
    basket, room = percent_of(20, f["commitments"]), percent_of(15, f["commitments"])
    is_vc = (f["venture_strategy"]                                                             # § 275.203(l)-1(a)(1)
             and f["other_assets"] <= basket                                                   # (2)
             and f["borrowed"] <= room and (f["borrowed"] == 0 or f["borrowed_days"] <= 120)   # (3)
             and not f["redeemable"] and not f["fund_registered"])                             # (4), (5)
    small = f["only_private_funds"] and f["fund_assets"] < 150 * M
    if f["all_venture"] or small:    # § 80b-3(l); § 275.203(m)-1(a); with a foreign main office (b): the part managed here is small too
        exempt = True
    else:                            # with a foreign main office, (b) turns on the clients and the assets managed in the United States
        exempt = False if f["us_office"] else None
    return {"basket_left": max(0, basket - f["other_assets"]), "borrowing_left": max(0, room - f["borrowed"]), "basket": basket, "leverage_room": room, "is_vc_fund": is_vc, "adviser_exempt": exempt,
            "must_report": exempt}                                                             # § 80b-3(l)(1), (m)(2)


def make_fund_adviser():
    f = draw({
        "venture_strategy": yn(0.92), "commitments": cents(12_000_000, 12_000_000, 100_000_000), "redeemable": yn(0.08),
        "borrowed_days": near(120), "fund_registered": yn(0.06), "all_venture": yn(0.6), "only_private_funds": yn(0.6),
        "fund_assets": cents(150_000_000), "us_office": yn(0.8)})
    f["other_assets"] = max(0, percent_of(20, f["commitments"]) + R.choice([-1 * M, -1, 0, 0, 1]))
    f["borrowed"] = R.choice([0, 0, max(0, percent_of(15, f["commitments"]) + R.choice([-1 * M, -1, 0, 0, 1]))])
    # facts that would contradict each other: "every fund is a venture fund" with this fund not one, a registered private fund
    f["only_private_funds"] = f["only_private_funds"] and not f["fund_registered"]
    f["all_venture"] = f["all_venture"] and fund_adviser(f)["is_vc_fund"]
    f["only_private_funds"] = f["only_private_funds"] or f["all_venture"]
    return f


def possible_fund_adviser(f):
    return not f["all_venture"] or f["only_private_funds"]


# ---------------------------------------------------------------- 15 U.S.C. 80a-3 and 80a-2(a)(51), 17 CFR 270.3c-7
PERSON = "a person, alone or with a spouse"
FAMILY_COMPANY = "a company of one family"
QUALIFIED_TRUST = "a trust not formed for this purchase whose trustee and donors are all qualified"
OTHER_COMPANY = "another company that invests for itself or for qualified purchasers"
PLAIN_OWNER = "any other person or company"
LEFT_OUT = ("a knowledgeable employee of the fund or its manager when they got the interest", "a company that only knowledgeable employees own",
            "somebody who got the interest as a gift, by inheritance or in a divorce")      # §§ 270.3c-5(b)(1) and (2), 270.3c-6(b)


def private_fund(f):
    count = f["direct_owners"] - f["large_fund_owners"] + f["owners_behind"]      # § 80a-3(c)(1)(A): looking through 10 percent funds
    line = 12 * M if f["fund_day"] >= date(2024, 9, 30) else 10 * M               # 89 FR 70479
    small_vc = fund_adviser(f)["is_vc_fund"] and f["commitments"] <= line       # § 80a-3(c)(1)(C), § 270.3c-7(a)
    limit = 250 if small_vc else 100                                              # § 80a-3(c)(1)
    excluded = not f["fund_offered_publicly"] and (count <= limit or f["all_qualified"])      # § 80a-3(c)(1) and (7)
    # § 80a-2(a)(51)(A)(i) to (iv)
    need = {PERSON: 5 * M, FAMILY_COMPANY: 5 * M, QUALIFIED_TRUST: 0, OTHER_COMPANY: 25 * M}[f["investor_form"]]
    return {"looks_like_fund": f["invests"], "small_fund_line": line, "owner_count": count, "small_vc_fund": small_vc, "owner_limit": limit, "owners_left": max(0, limit - count),
            "fund_exempt": not f["invests"] or excluded, "owner_counts": f["owner_kind"] not in LEFT_OUT, "qualified_purchaser": f["person_investments"] >= need}


def make_private_fund():
    f = make_fund_adviser()
    f.update(draw({
        "fund_day": lambda: R.choice([day(date(2019, 1, 1))(), around(date(2024, 9, 30))]), "invests": yn(0.9), "large_fund_owners": pick(0, 0, 1, 2, 5), "all_qualified": yn(0.25), "fund_offered_publicly": yn(0.12),
        "person_investments": cents(5_000_000, 25_000_000),
        "owner_kind": pick(PLAIN_OWNER, PLAIN_OWNER, *LEFT_OUT),
        "investor_form": pick(PERSON, FAMILY_COMPANY, QUALIFIED_TRUST, OTHER_COMPANY)}))
    f["owners_behind"] = f["large_fund_owners"] * R.choice([1, 7, 20])
    f["direct_owners"] = max(f["large_fund_owners"], near(100, 250)() + R.choice([0, f["large_fund_owners"] - f["owners_behind"]]))
    return f


def possible_private_fund(f):
    return f["large_fund_owners"] <= f["direct_owners"] and possible_fund_adviser(f)


# ---------------------------------------------------------------- 17 CFR 230.506(d) and (e)
ISSUER = "the company itself, or a predecessor or an affiliated company"
SHAREHOLDER, NO_ROLE = "a shareholder", "none of these"
ROLES = (ISSUER, "a director, an executive officer, a general partner or a managing member",
         "another officer who takes part in the offering", SHAREHOLDER, "a promoter",
         "the manager of an investment fund that sells, or one of its people",
         "somebody paid to find investors, or one of their people", NO_ROLE)
CONVICTION = "a conviction about securities, a false filing with the SEC or the business of a securities professional"
INJUNCTION = "a court order that forbids conduct about securities"
REGULATOR_BAR = "an order of a state or federal regulator that bars the person"
FRAUD_ORDER = "a final order of a regulator for fraud or deception"
SEC_LIMITS = "an SEC order that suspends, limits or bars a broker or an adviser"
SEC_DESIST = "an SEC order to cease and desist from fraud or from unregistered sales"
EXCHANGE = "a suspension or expulsion from a securities exchange or a self-regulatory body"
STOP_ORDER = "a stop order against a registration statement or a Regulation A offering"
POSTAL = "a false representation order of the Postal Service"
NO_EVENT = "none of these"
OLD = date(2013, 9, 23)


def bad_actor(f):
    covered = f["voting_power"] >= 20 or f["role"] not in (SHAREHOLDER, NO_ROLE)    # (d)(1): "any beneficial owner of 20% or more"

    def within(years):    # "entered within ... years before such sale"
        return f["sold_on"] <= plus_months(f["event_on"], 12 * years)

    conviction_years = 5 if f["role"] == ISSUER else 10
    now = f["in_force"]
    triggering = {
        CONVICTION: within(conviction_years),    # (d)(1)(i)
        INJUNCTION: now and within(5),           # (ii)
        REGULATOR_BAR: now,                      # (iii)(A)
        FRAUD_ORDER: within(10),                 # (iii)(B): no "at the time of such sale"
        SEC_LIMITS: now,                         # (iv)
        SEC_DESIST: now and within(5),           # (v)
        EXCHANGE: now,                           # (vi): "is suspended or expelled"
        STOP_ORDER: within(5),                   # (vii)
        POSTAL: now and within(5),               # (viii): "is subject to"
        NO_EVENT: False}[f["event"]]
    old = f["event_on"] < OLD                                                     # (d)(2)(i), (e)
    disqualified = covered and triggering and not old and not f["excused"] and not f["could_not_know"]    # (d)(2)(ii) to (iv)
    fades = {CONVICTION: conviction_years, FRAUD_ORDER: 10, INJUNCTION: 5, SEC_DESIST: 5, STOP_ORDER: 5, POSTAL: 5}.get(f["event"])
    return {"event_counts_until": plus_months(f["event_on"], 12 * fades) if fades else None,
            "covered": covered, "conviction_counts_until": plus_months(f["event_on"], 12 * conviction_years),
            "triggering": triggering, "disqualified": disqualified, "tell_old_events": covered and triggering and old}


def make_bad_actor():
    f = draw({
        "role": pick(ISSUER, SHAREHOLDER, SHAREHOLDER, *ROLES), "voting_power": near(20),
        "event": pick(CONVICTION, CONVICTION, INJUNCTION, REGULATOR_BAR, FRAUD_ORDER, FRAUD_ORDER, SEC_LIMITS, SEC_DESIST, EXCHANGE,
                      STOP_ORDER, POSTAL, NO_EVENT),
        "in_force": yn(0.75), "excused": yn(0.12), "could_not_know": yn(0.12), "told_buyers": yn(0.5)})
    if R.random() < 0.35:    # around September 23, 2013
        f["event_on"] = around(OLD, -400, -1, 0, 1)
        f["sold_on"] = day(date(2014, 1, 1), date(2024, 12, 31))()
    else:
        f["event_on"] = day(date(2014, 1, 1), date(2022, 12, 31))()
        f["sold_on"] = around(plus_months(f["event_on"], R.choice([60, 120])), -300, -1, 0, 1)
    return f


# ---------------------------------------------------------------- 15 U.S.C. 18a with the amounts of the yearly notices
VOTING, ASSETS = "voting stock", "assets of a business"
SAFE = "a SAFE, a note, a warrant or an option that does not vote yet"
# from this day on: the four amounts of (a)(2) that began as $10, $50, $100 and $200 million, in tenths of a million
HSR = ((date(2022, 2, 23), (202, 1010, 2020, 4039)), (date(2023, 2, 27), (223, 1114, 2227, 4455)), (date(2024, 3, 6), (239, 1195, 2390, 4780)),
       (date(2025, 2, 21), (253, 1264, 2529, 5058)), (date(2026, 2, 17), (268, 1339, 2678, 5355)))
# the steps of the fee: below this many dollars, that fee; the last one has no upper end
FEES = ((date(2022, 2, 23), ((202_000_000, 45_000), (1_009_800_000, 125_000), (None, 280_000))),
        (date(2023, 2, 27), ((161_500_000, 30_000), (500_000_000, 100_000), (1_000_000_000, 250_000), (2_000_000_000, 400_000), (5_000_000_000, 800_000), (None, 2_250_000))),
        (date(2024, 3, 6), ((173_300_000, 30_000), (536_500_000, 105_000), (1_073_000_000, 260_000), (2_146_000_000, 415_000), (5_365_000_000, 830_000), (None, 2_335_000))),
        (date(2025, 2, 21), ((179_400_000, 30_000), (555_500_000, 105_000), (1_111_000_000, 265_000), (2_222_000_000, 425_000), (5_555_000_000, 850_000), (None, 2_390_000))),
        (date(2026, 2, 17), ((189_600_000, 35_000), (586_900_000, 110_000), (1_174_000_000, 275_000), (2_347_000_000, 440_000), (5_869_000_000, 875_000), (None, 2_460_000))))


def in_force(versions, day_):
    return [value for start, value in versions if start <= day_][-1]


def merger_filing(f):
    ten, fifty, hundred, two_hundred = (n * 100_000 * USD for n in in_force(HSR, f["closing_on"]))
    buyer, held = f["buyer_size"], f["held_after"]
    target = max(f["target_assets"], f["target_sales"])
    # (a)(2)(B)(ii)(I) and (II): the sales count at the lower amount only for a manufacturer; (III)
    size = (buyer >= hundred and (target if f["manufacturing"] else f["target_assets"]) >= ten
            or buyer >= ten and target >= hundred)
    reportable = held > two_hundred or held > fifty and size    # (a)(2)(A) and (B)
    exempt = (f["bought"] == SAFE                                                 # (c)(2), and 16 CFR 802.31 (not in the sources)
              or f["bought"] == VOTING and (f["half_before"]                      # (c)(3)
                                            or f["passive"] and f["share_after"] <= 10    # (c)(9)
                                            or not f["share_grows"]))             # (c)(10)
    must_file = reportable and not exempt                                         # (a)
    fee = next(amount for limit, amount in in_force(FEES, f["received_on"]) if limit is None or held < limit * USD) * USD if must_file else 0
    wait_end = f["received_on"] + timedelta(days=15 if f["cash_tender"] else 30)  # (b)(1)(B)
    # (k) moves the end; (b)(2) and (e)(2): with early termination or a second request the end is another day
    last_day = None if f["cleared_early"] or f["second_request"] else end_of_period(wait_end, f["end_day_holiday"])
    return {"size_met": size, "reportable": reportable, "exempt": exempt, "must_file": must_file, "fee": fee, "wait_end": wait_end,
            "end_weekday": next_weekday(wait_end), "last_wait_day": last_day, "wait": must_file,
            "first_closing": last_day and last_day + timedelta(days=1), "most_unfiled": fifty if size else two_hundred,
            "more_unfiled": max(0, (fifty if size else two_hundred) - held)}


def make_merger_filing():
    begins = R.choice(HSR)[0]
    closing = R.choice([begins + timedelta(days=R.randint(0, 340)), around(begins)])
    # the amounts on both sides of a change
    tens, fifties, hundreds, two_hundreds = zip(*([n * 100_000 for n in in_force(HSR, max(d, HSR[0][0]))] for d in (closing, closing - timedelta(days=60))))
    steps = in_force(FEES, max(closing - timedelta(days=30), HSR[0][0]))
    f = draw({
        "bought": pick(VOTING, VOTING, VOTING, VOTING, ASSETS, ASSETS, SAFE),
        "held_after": cents(*fifties, *fifties, *two_hundreds, *(limit for limit, _ in steps if limit)),
        "buyer_size": cents(*tens, *hundreds, *hundreds), "target_assets": cents(*tens, *tens, *hundreds),
        "target_sales": cents(*tens, *hundreds), "manufacturing": yn(0.4), "passive": yn(0.3), "share_after": near(10, 10, 60),
        "half_before": yn(0.1), "share_grows": yn(0.88), "cash_tender": yn(0.25), "filed": yn(0.8), "end_day_holiday": yn(0.2),
        "second_request": yn(0.15), "cleared_early": yn(0.15), "closing_on": lambda: closing})
    f["received_on"] = f["closing_on"] - timedelta(days=R.choice([10, 15, 16, 17, 18, 30, 31, 32, 33, 60]))
    if f["bought"] != VOTING:
        f["cash_tender"] = False    # a tender offer is for stock
    return f


def possible_merger_filing(f):
    return date(2022, 2, 23) <= f["closing_on"] < date(2027, 3, 1) and f["received_on"] >= date(2022, 2, 23)


# ---------------------------------------------------------------- 31 CFR part 800
def foreign_investor(f):
    tid = f["makes_critical"] or f["infrastructure"] or f["sensitive_data"]       # § 800.248
    investment = (f["foreign"] and not f["excepted"] and tid and not f["control"]
                  and (f["gets_information"] or f["board_right"] or f["takes_part"]))    # § 800.211
    covered = f["foreign"] and f["control"] or investment                         # a covered control transaction or a covered investment
    state = (covered and tid and f["voting_share"] >= 25 and f["government_share"] >= 49 and not f["excepted_state"]
             and not f["us_run_fund"])                                            # §§ 800.401(b), (d)(1), 800.244
    tech = (covered and f["makes_critical"] and f["license_needed"]               # § 800.401(c)
            and not f["excepted"] and not f["us_run_fund"] and not f["exception_fits"])  # (e)(1), (3), (6)
    return {"tid": tid, "covered_investment": investment, "covered": covered, "state_backed": state, "critical_tech": tech,
            "mandatory": state or tech, "last_day": f["closing_on"] - timedelta(days=30), "file": state or tech}    # (a), (g)(2)


def make_foreign_investor():
    f = draw({
        "foreign": yn(0.92), "excepted": yn(0.15), "us_run_fund": yn(0.12), "government_share": near(0, 49, 49, 49, 50),
        "excepted_state": yn(0.15), "makes_critical": yn(0.6), "infrastructure": yn(0.3), "sensitive_data": yn(0.3),
        "license_needed": yn(0.65), "exception_fits": yn(0.25), "voting_share": near(5, 25, 25, 25, 50), "control": yn(0.35),
        "gets_information": yn(0.4), "board_right": yn(0.4), "takes_part": yn(0.3), "closing_on": day(date(2020, 3, 15)),
        "submitted": yn(0.7), "cfius_done": yn(0.3)})
    f["submitted_on"] = around(f["closing_on"], -90, -31, -30, -29, 0)
    return f


# ---------------------------------------------------------------- 31 CFR 1010.380
def owner_reports(f):
    large = f["staff"] > 20 and f["us_office"] and f["us_receipts"] > 5 * M       # (c)(2)(xxi)
    reporting = f["formed_abroad"] and f["registered"] and not large and not f["other_exemption"]    # (c)(1)(ii), (c)(2)
    start = date(2025, 3, 26)                                                     # (a)(1)(i) and (ii)
    due = f["known_on"] + timedelta(days=30) if f["known_on"] >= start else date(2025, 4, 25)
    owner = f["owner_share"] >= 25 or f["owner_control"]                          # (d)
    return {"large_exempt": large, "reporting": reporting, "report_due": due, "file_report": reporting, "beneficial_owner": owner,
            "owner_named": reporting and owner and not f["owner_us"]}             # (b)(1)(ii), (b)(5)(i)


def make_owner_reports():
    f = draw({
        "formed_abroad": yn(0.85), "registered": yn(0.9), "staff": near(20, 21), "us_office": yn(0.8), "us_receipts": cents(5_000_000),
        "other_exemption": yn(0.12), "report_filed": yn(0.5), "owner_us": yn(0.35), "owner_share": near(10, 25, 25),
        "owner_control": yn(0.3), "known_on": day(date(2024, 6, 1), date(2027, 12, 31))})
    if R.random() < 0.3:
        f["known_on"] = around(date(2025, 3, 26))
    due = owner_reports(f)["report_due"]
    f["today"], f["report_filed_on"] = around(due, -10, -1, 0, 1, 50), around(due, -10, -1, 0, 1, 50)
    return f


# ---------------------------------------------------------------- 8 Del. C. §§ 228, 211(b), 141(f)
def de_consent(f):
    everybody = f["votes_signed"] == f["votes_all"]
    enough = f["votes_signed"] >= f["votes_needed"]                               # § 228(a)
    last = f["first_delivered"] + timedelta(days=60)                              # § 228(c), second sentence
    in_window = f["enough_delivered"] <= last
    later_ok = not f["dated_ahead"] or f["effective_on"] <= f["given_on"] + timedelta(days=60)    # § 228(c), third sentence
    election_ok = not f["electing"] or everybody or f["seats_empty"]              # § 211(b)
    decided = not f["forbidden"] and enough and in_window and later_ok and election_ok
    return {"everybody": everybody, "enough": enough, "last_delivery": last, "votes_missing": max(0, f["votes_needed"] - f["votes_signed"]),
            "last_effective": f["given_on"] + timedelta(days=60), "in_window": in_window and later_ok, "decided": decided,
            "tell_others": decided and not everybody,                             # § 228(e)
            "board_decided": not f["board_forbidden"] and f["directors_signed"] == f["directors"]}    # § 141(f)


def make_de_consent():
    f = draw({
        "forbidden": yn(0.1), "electing": yn(0.4), "seats_empty": yn(0.5), "votes_all": near(100, 1_000_000), "first_delivered": day(),
        "dated_ahead": yn(0.4), "others_told": yn(0.5), "board_forbidden": yn(0.15), "directors": pick(1, 2, 3, 5, 7)})
    f["votes_needed"] = R.choice([f["votes_all"] // 2 + 1, f["votes_all"] * 2 // 3 + 1, f["votes_all"]])
    f["votes_signed"] = min(f["votes_all"], R.choice([f["votes_needed"] - 1, f["votes_needed"], f["votes_needed"] + 1, f["votes_all"]]))
    f["enough_delivered"] = around(f["first_delivered"], 0, 10, 59, 60, 60, 61)
    f["given_on"] = around(f["first_delivered"], -5, 0)
    f["effective_on"] = around(f["given_on"], 30, 59, 60, 61)
    f["directors_signed"] = max(0, f["directors"] - R.choice([0, 0, 1]))
    return f


def possible_de_consent(f):
    return (f["votes_signed"] <= f["votes_all"] and 1 <= f["votes_needed"] <= f["votes_all"]
            and f["first_delivered"] <= f["enough_delivered"] and f["directors"] >= 1 and f["directors_signed"] <= f["directors"])


def always(f):
    return True


TABLE = {
    "accredited": (accredited, make_accredited, possible_accredited),
    "crowdfunding": (crowdfunding, make_crowdfunding, possible_accredited),
    "resale": (resale, make_resale, lambda f: f["first_paid_on"] <= f["paid_on"]),
    "team_equity": (team_equity, make_team_equity, always),
    "small_offering": (small_offering, make_small_offering, always),
    "private_round": (private_round, make_private_round, always),
    "two_rounds": (two_rounds, make_two_rounds, possible_two_rounds),
    "record_holders": (record_holders, make_record_holders, possible_record_holders),
    "fund_adviser": (fund_adviser, make_fund_adviser, possible_fund_adviser),
    "private_fund": (private_fund, make_private_fund, possible_private_fund),
    "form_d": (form_d, make_form_d, always),
    "bad_actor": (bad_actor, make_bad_actor, lambda f: f["event_on"] <= f["sold_on"]),
    "merger_filing": (merger_filing, make_merger_filing, possible_merger_filing),
    "foreign_investor": (foreign_investor, make_foreign_investor, lambda f: f["closing_on"] > date(2020, 3, 14)),
    "owner_reports": (owner_reports, make_owner_reports, always),
    "de_consent": (de_consent, make_de_consent, possible_de_consent),
}


# ---------------------------------------------------------------- tax, equity and Delaware

D = 100          # cents in a dollar
MILLION = 1_000_000 * D
OBBBA = date(2025, 7, 4)   # Pub. L. 119-21, the "applicable date" of 26 U.S.C. § 1202(a)(6)


def part(x, num, den):
    """num/den of an amount, to the nearest cent, halves up."""
    return (2 * x * num + den) // (2 * den)


def limit(x, num, den):
    """num/den of an amount as a limit, rounded down to a cent."""
    return x * num // den


def years(d, n):
    return plus_months(d, 12 * n)


# ---------------------------------------------------------------- 26 U.S.C. §§ 421, 422
def iso(f):
    # § 422(b)(4); (c)(1): an attempt in good faith to meet (b)(4) is enough
    price_ok = f["price"] >= f["value_at_grant"] or f["good_faith"]
    # § 422(b)(6) and (c)(5): more than 10 percent of the votes needs 110 percent of the value and at most 5 years
    votes = f["voting_share"] + f["family_votes"]                                           # § 424(d)(1)
    ten_ok = votes <= 10 or (100 * f["price"] >= 110 * f["value_at_grant"] and f["term_years"] <= 5)
    qualifies = (f["called_iso"] and f["is_employee"]                                       # (b), first and last sentence
                 and f["plan_approved"]                                                     # (b)(1)
                 and f["plan_date"] <= f["granted_on"] <= years(f["plan_date"], 10)         # (b)(1), (2)
                 and f["term_years"] <= 10 and price_ok and f["not_transferable"] and ten_ok)  # (b)(3) to (6)
    # § 422(d): $100,000 a year at grant value, older options first
    room = max(0, 100_000 * D - f["earlier_value"])
    iso_part = min(f["this_value"], room) if qualifies else 0
    # § 422(a)(2), (c)(6): three months after leaving, one year when disabled
    latest = plus_months(f["left_on"], 12 if f["disabled"] else 3)
    in_time = f["still_employed"] or f["exercised_on"] <= latest
    tax_free = qualifies and in_time                                                        # § 421(a)(1)
    # § 422(a)(1): no disposition within 2 years from the grant nor within 1 year after the transfer
    held = f["sold_iso_on"] > years(f["granted_on"], 2) and f["sold_iso_on"] > years(f["exercised_on"], 1)
    spread = max(0, f["value_at_exercise"] - f["paid_for_shares"])                          # § 83(a)
    sale_gain = max(0, f["sale_price"] - f["paid_for_shares"])
    if not tax_free:
        wage = spread                                                                       # nonstatutory: § 83(a) at exercise
    elif held:
        wage = 0
    else:                                                                                   # §§ 421(b), 422(c)(2)
        wage = min(spread, sale_gain) if f["arms_length"] else spread
    out = dict(ten_percent_ok=ten_ok, price_ok=price_ok, qualifies=qualifies, room_left=room, iso_part=iso_part,
               other_part=f["this_value"] - iso_part, exercised_in_time=in_time, tax_free_exercise=tax_free,
               held_long_enough=held, spread=spread, sale_gain=sale_gain, wage_income=wage,
               pay_day=f["sold_iso_on"] if tax_free else f["exercised_on"],                 # §§ 83(a) and 421(b), last sentence but one
               counted_votes=100 * votes, lowest_price=f["value_at_grant"] if votes <= 10 else -(-110 * f["value_at_grant"] // 100),
               last_option_day=years(f["granted_on"], 10 if votes <= 10 else 5),
               first_good_sale=max(years(f["granted_on"], 2), years(f["exercised_on"], 1)) + timedelta(days=1))
    if not f["still_employed"]:
        out["latest_exercise"] = latest
    return out


def make_iso():
    plan = day(date(2014, 1, 1), date(2024, 12, 31))()
    granted = R.choice([around(years(plan, 10)), plan, plan + timedelta(days=R.randrange(3600))])
    left = granted + timedelta(days=R.randrange(100, 1500))
    disabled = R.random() < 0.3
    exercised = R.choice([around(plus_months(left, 3)), around(plus_months(left, 12)), left - timedelta(days=R.randrange(100))])
    sold = R.choice([around(years(granted, 2)), around(years(exercised, 1)), exercised + timedelta(days=R.randrange(1200))])
    value = R.choice([1, 10, 50, 100, 137, 1000])
    price = max(0, R.choice([value, value - 1, value + 1, (11 * value + 9) // 10, (11 * value + 9) // 10 - 1]))
    paid = 100 * R.randrange(1, 20000)
    return dict(called_iso=yn(.93)(), is_employee=yn(.93)(), plan_approved=yn(.95)(), plan_date=plan, granted_on=granted,
                term_years=R.choice([4, 5, 5, 6, 10, 10, 10, 11]), price=price, value_at_grant=value, good_faith=yn(.6)(),
                not_transferable=yn(.95)(), voting_share=R.choice([0, 1, 7, 9, 10, 11, 40]), family_votes=R.choice([0, 0, 0, 1, 3, 4, 59]),
                this_value=cents(20_000, 60_000, 100_000)(), earlier_value=R.choice([0, 0, cents(40_000, 100_000)()]),
                still_employed=exercised < left or exercised == left and R.random() < .5, left_on=left, disabled=disabled, exercised_on=exercised, sold_iso_on=max(sold, exercised),
                value_at_exercise=max(0, paid + R.choice([0, 1, -1, R.randrange(-paid, 5 * paid)])), paid_for_shares=paid,
                sale_price=max(0, paid + R.choice([0, 1, -1, R.randrange(-paid, 6 * paid)])), arms_length=yn(.7)())


# ---------------------------------------------------------------- 26 U.S.C. § 83(b)
def election_83b(f):
    shares = f["got"] == "shares of stock"       # § 83(e)(3) for options; a promise is not yet property that is transferred
    thirtieth = f["transferred_on"] + timedelta(days=30)                                    # § 83(b)(2)
    weekday = thirtieth
    while weekday.weekday() >= 5:                                                           # § 7503
        weekday += timedelta(days=1)
    due = weekday
    if f["last_day_holiday"]:
        due += timedelta(days=1)
        while due.weekday() >= 5:
            due += timedelta(days=1)
    can = shares and f["for_work"] and f["at_risk"]
    # 26 CFR § 1.83-2(b): "may be filed prior to the date of transfer", so there is no first day
    elected = can and f["election_sent"] and f["election_on"] <= due
    now = max(0, f["value_then"] - f["paid"])
    later = max(0, f["value_vested"] - f["paid"])
    taxed_at_once = shares and f["for_work"] and (elected or not f["at_risk"])              # § 83(b)(1), § 83(a)
    out = dict(thirtieth_day=thirtieth, e_weekday_due=weekday, election_due=due, can_elect=can, elected=elected,
               still_time=can and f["election_today"] <= due, income_now=now if taxed_at_once else 0)
    if shares:
        out["income_later"] = later if can and not elected else 0                           # § 83(a)
        # § 83(f), 26 CFR § 1.83-4(a): just after vesting; with an election just after the transfer
        out["holding_from"] = f["vested_on"] if can and not elected else f["transferred_on"]
        if f["at_risk"]:
            out["loss_if_left"] = f["paid"]      # 26 CFR § 1.83-2(a)(1), (2): what was paid, never the income that was reported
    return out


def make_83b():
    t = day()()
    paid = R.choice([0, 1, 100, 100_000, 5_000_00])
    got = R.choice(["shares of stock"] * 8 + ["an option that is not exercised yet", "a promise of shares later, such as an RSU"])
    return dict(got=got,
                at_risk=yn(.85)(), for_work=yn(.92)(), transferred_on=t, last_day_holiday=yn(.25)(), election_sent=yn(.8)(),
                election_on=around(t, -3, 0, 10, 29, 30, 31, 32, 33, 34, 35, 60),
                election_today=around(t, 0, 20, 29, 30, 31, 32, 33, 34, 40),
                paid=paid, value_then=max(0, paid + R.choice([0, 1, -1, 50_000, 7_777_777])), vested_on=around(t, 365, 366, 730, 1461),
                value_vested=max(0, paid + R.choice([0, 1, -1, 1_000_000, 123_456_789])))


# ---------------------------------------------------------------- 26 CFR § 1.409A-1(b)(5), 26 U.S.C. § 409A
APPRAISAL = "an independent appraisal"
STARTUP_REPORT = "a written report by a qualified person, for illiquid stock of a startup"
FORMULA = "a formula used for every sale of that stock"
GUESS = "a guess of the board or the price of the last round"


def option_price(f):
    # (b)(5)(iv)(B)(1): more than 12 months old, or later facts that may materially change the value
    stale = f["option_granted_on"] > plus_months(f["valued_on"], 12) or f["big_news"]
    # (b)(5)(iv)(B)(2)(i) to (iii)
    presumed = not stale and (
        f["method"] in (APPRAISAL, FORMULA)
        or f["method"] == STARTUP_REPORT and f["qualified_valuer"] and not f["old_business"] and not f["deal_near"])
    strike_ok = f["strike"] >= f["fair_value"]                                              # (b)(5)(i)(A)(1)
    outside = f["is_iso"] or (                                                              # (b)(5)(ii)
        f["own_stock"] and strike_ok and f["number_fixed"] and not f["extra_deferral"])     # (b)(5)(i)(A)(1), (3), (C), (D)
    return dict(valuation_until=plus_months(f["valued_on"], 12), stale=stale, presumed_right=presumed, strike_ok=strike_ok, outside_409a=outside, burden=presumed,
                extra_tax=0 if outside else part(f["income_included"], 20, 100))            # § 409A(a)(1)(B)(i)(II)


def make_option_price():
    v = day()()
    fair = R.choice([1, 25, 100, 499, 1234])
    return dict(is_iso=yn(.2)(), strike=max(0, fair + R.choice([-1, 0, 0, 1])), fair_value=fair, number_fixed=yn(.9)(),
                extra_deferral=yn(.1)(), own_stock=yn(.9)(), method=R.choice([APPRAISAL, STARTUP_REPORT, STARTUP_REPORT, FORMULA, GUESS]),
                valued_on=v, option_granted_on=max(v, R.choice([v, around(years(v, 1)), v + timedelta(days=R.randrange(500))])),
                big_news=yn(.15)(), old_business=yn(.2)(), deal_near=yn(.2)(), qualified_valuer=yn(.8)(),
                income_included=cents(0, 1, 50_000, 1_234_567)())


# ---------------------------------------------------------------- 26 U.S.C. §§ 280G, 4999, 1361(b)
def parachute(f):
    # § 280G(b)(5)(A)(i) with § 1361(b), leaving out nonresident aliens
    could_be_s = f["us_corporation"] and f["shareholder_count"] <= 100 and f["only_people"] and f["one_class"]
    # § 280G(b)(5)(A)(ii), (B): "more than 75 percent"; 26 CFR § 1.280G-1, Q&A 7(b)(1): the vote must decide the right
    vote_works = not f["traded"] and f["vote_share"] > 75 and f["vote_binding"] and f["shareholders_told"]
    counted = f["payments"] - f["for_later_work"]                                           # § 280G(b)(4)(A)
    threshold = 3 * f["base"]                                                               # § 280G(b)(2)(A)(ii)
    is_parachute = (f["works_for_it"] and f["top_person"] and not could_be_s and not vote_works
                    and counted > 0 and counted >= threshold)                               # "equals or exceeds"
    offset = max(f["base"], f["for_earlier_work"])                                          # § 280G(b)(1), (b)(4)(B) and last sentence
    excess = max(0, counted - offset) if is_parachute else 0
    excise = part(excess, 20, 100)                                                          # § 4999(a)
    # 26 CFR § 1.280G-1, Q&A 24(c)(2) and (4): the gain in time and 1 percent for each full month, never more than the whole value
    vesting = min(f["vesting_value"], f["early_gain"] + part(f["vesting_value"] * f["months_early"], 1, 100))
    most = f["for_later_work"] + max(0, threshold - 1)                                      # one cent below three times the base
    return dict(most_untaxed=most, to_cut=f["payments"] - most if is_parachute else 0, cut_pays=is_parachute and most > f["payments"] - excise,
                vesting_counts=vesting, could_be_s=could_be_s, vote_works=vote_works, counted_payments=counted, threshold=threshold, is_parachute=is_parachute,
                greater_offset=offset, excess=excess, excise=excise, lost_deduction=excess, kept=f["payments"] - excise)


def make_parachute():
    base = R.choice([0, 1, 100_000_00, 200_000_01, R.randrange(50_000_000)])
    later = R.choice([0, 0, base, R.randrange(20_000_000)])
    payments = max(0, 3 * base + later + R.choice([0, 0, 1, -1, 50_000_000, R.randrange(100_000_000)]))
    later = min(later, payments)
    earlier = min(payments - later, R.choice([0, base, base + 1, 2 * base + 777, R.randrange(30_000_000)]))
    return dict(works_for_it=yn(.93)(), top_person=yn(.9)(), base=base, payments=payments, for_later_work=later, for_earlier_work=earlier,
                vesting_value=R.randrange(200_000_000), months_early=R.choice([0, 1, 18, 48, 120]), early_gain=R.randrange(20_000_000),
                traded=yn(.25)(), vote_share=R.choice([0, 0, 50, 74, 75, 76, 100]), vote_binding=yn(.8)(), shareholders_told=yn(.8)(),
                us_corporation=yn(.9)(), shareholder_count=R.choice([2, 99, 100, 101, 500]), only_people=yn(.5)(), one_class=yn(.5)())


# ---------------------------------------------------------------- 26 U.S.C. § 1202
FIELDS = ["software, hardware, biotech, manufacturing, retail or another field that the law does not exclude",
          "health, law, engineering, architecture, accounting, actuarial science, performing arts, consulting, athletics, financial "
          "services or brokerage",
          "a business whose main asset is the reputation or skill of its people",
          "banking, insurance, financing, leasing, investing or the like", "farming, oil, gas or mining",
          "a hotel, a motel, a restaurant or the like"]


def by_year(year, law, for_2027, published):
    """§ 1202(b)(5), (b)(4) second: the amount rises after 2026; Rev. Proc. 2026-35, section 3.42, for 2027."""
    return law if year <= 2026 else for_2027 if year == 2027 else published


def qsbs(f):
    newer = f["acquired"] > OBBBA                                                           # (a)(6)(A)
    # (d)(1): $75,000,000 for stock issued after July 4, 2025, $50,000,000 before (Pub. L. 119-21, § 70431(c)(3))
    assets_limit = by_year(f["acquired"].year, 75 * MILLION, 77_390_000 * D, f["assets_published"]) if newer else 50 * MILLION
    small = f["gross_assets"] <= assets_limit
    good_field = f["field"] == FIELDS[0]                                                    # (e)(3)
    active = f["active_share"] >= 80 and not f["idle_property"] and good_field              # (e)(1), (5)(B), (7)
    qualified = (f["c_corporation"] and f["original"] and small and active                  # (c)(1), (2), (d)(1)
                 and not f["bought_back_own"] and f["buyback_share"] <= 5)                  # (c)(3), 26 CFR § 1.1202-2
    # (a)(1)(A), (4): more than 5 years, all of it; (a)(1)(B), (5): 3, 4 and 5 years
    held = [f["sold"] >= years(f["acquired"], n) for n in (3, 4, 5)]
    if newer:
        percent = 100 if held[2] else 75 if held[1] else 50 if held[0] else 0
    else:
        percent = 100 if f["sold"] > years(f["acquired"], 5) else 0
    # (b)(3), (4), (5)
    full_limit = by_year(f["sold"].year, 15 * MILLION, 15_480_000 * D, f["limit_published"])
    start = (full_limit if newer else 10 * MILLION) // (2 if f["files_separately"] else 1)
    dollar_limit = max(0, start - f["used_before"] - (f["used_same_year"] if newer else 0))
    if f["limit_was_reached"] and newer:         # (b)(5)(B), for the limit that (A) raises: "the applicable dollar limit for such subsequent taxable year shall be zero"
        dollar_limit = 0
    eligible = max(dollar_limit, 10 * f["cost"])                                            # (b)(1)
    covered = min(f["gain"], eligible) if qualified and percent and not f["is_corporation"] else 0
    free = part(covered, percent, 100)
    out = dict(newer=newer, assets_limit=assets_limit, small_enough=small, good_field=good_field, qualified=qualified,
               first_free_sale=years(f["acquired"], 3) if newer else years(f["acquired"], 5) + timedelta(days=1),
               full_free_sale=years(f["acquired"], 5) + timedelta(days=0 if newer else 1),
               dollar_limit=dollar_limit, eligible_limit=eligible, spread_limit=dollar_limit + 10 * f["cost"], covered_gain=covered, tax_free=free, taxed=f["gain"] - free)
    if newer:
        out.update(full_limit=full_limit, half_limit=full_limit // 2)
    return out


def make_qsbs():
    newer = R.random() < .65
    if newer:
        acquired = R.choice([date(2025, 7, 5), day(date(2025, 7, 5), date(2029, 12, 31))(), date(2026, 12, 31), date(2027, 1, 1),
                             date(2027, 12, 31), date(2028, 1, 1)])
        sold = R.choice([around(years(acquired, n)) for n in (3, 4, 5)] + [acquired + timedelta(days=R.randrange(2500))])
    else:
        acquired = R.choice([OBBBA, day(date(2010, 9, 28), OBBBA)(), day(date(2018, 1, 1), OBBBA)()])
        sold = R.choice([around(years(acquired, 5)), acquired + timedelta(days=R.randrange(1900, 4000))])
    limit_published = R.choice([15_000_000, 15_480_000, 15_900_000, 16_330_000]) * D
    assets_published = R.choice([75_000_000, 77_390_000, 79_800_000]) * D
    assets_limit = by_year(acquired.year, 75 * MILLION, 77_390_000 * D, assets_published) if newer else 50 * MILLION
    return dict(is_corporation=yn(.04)(), acquired=acquired, sold=sold, original=yn(.96)(),
                gain=cents(1_000_000, 5_000_000, 10_000_000, 15_000_000, 15_480_000, 40_000_000)(),
                cost=cents(1_000, 100_000, 1_000_000, 1_500_000, 2_000_000)(),
                used_before=R.choice([0, 0, cents(3_000_000, 5_000_000, 10_000_000, 15_000_000)()]),
                used_same_year=R.choice([0, 0, cents(2_000_000, 10_000_000)()]), limit_was_reached=yn(.1)(), files_separately=yn(.25)(),
                limit_published=limit_published, assets_published=assets_published, c_corporation=yn(.96)(),
                gross_assets=R.choice([20 * MILLION, 20 * MILLION, 50 * MILLION, 50 * MILLION + 1, 75 * MILLION, assets_limit - 1, assets_limit, assets_limit + 1]),
                field=R.choice([FIELDS[0]] * 25 + FIELDS[1:]), active_share=R.choice([79, 80, 80, 80, 81, 90, 95, 100]),
                idle_property=yn(.05)(),
                bought_back_own=yn(.05)(), buyback_share=R.choice([0, 0, 0, 0, 3, 5, 5, 6]))


def possible_qsbs(f):
    return (f["limit_published"] >= 15 * MILLION and f["assets_published"] >= 75 * MILLION
            and f["acquired"] > date(2010, 9, 27) and f["sold"] >= f["acquired"])


# ---------------------------------------------------------------- 26 U.S.C. § 1045
def qsbs_rollover(f):
    last_day = f["sold"] + timedelta(days=59)                    # (a)(1): "the 60-day period beginning on the date of such sale"
    can = (qsbs(f)["qualified"] and not f["is_corporation"] and f["chosen"]
           and f["sold"] > plus_months(f["acquired"], 6)                                    # (a): "for more than 6 months"
           and f["sold"] <= f["new_bought_on"] <= last_day and f["new_active"])             # (a)(1), (b)(4)(B)
    not_reinvested = max(0, f["proceeds"] - f["new_cost"])
    # (a), last sentence: ordinary income is not put off; the rest is recognized as far as the price is not put into new stock
    gain_now = f["ordinary_part"] + min(f["gain"] - f["ordinary_part"], not_reinvested) if can else f["gain"]
    moved = f["gain"] - gain_now
    return dict(last_day=last_day, can_roll=can, not_reinvested=not_reinvested, gain_now=gain_now, gain_moved=moved,
                new_basis=f["new_cost"] - moved)                                            # (b)(3)


def make_rollover():
    f = make_qsbs()
    if R.random() < .5:
        f["sold"] = around(plus_months(f["acquired"], 6), -1, 0, 1, 1, 1, 200)
    f["proceeds"] = f["gain"] + R.choice([0, f["cost"], 123_456])
    f["new_cost"] = max(0, R.choice([f["proceeds"], f["proceeds"] - 1, f["proceeds"] - f["gain"] // 3, f["proceeds"] - f["gain"],
                                     R.randrange(f["proceeds"] + 2)]))
    f["new_bought_on"] = around(f["sold"], -1, 0, 1, 30, 58, 59, 59, 59, 60)
    f["chosen"], f["new_active"] = yn(.93)(), yn(.93)()
    f["ordinary_part"] = R.choice([0, 0, 0, f["gain"], R.randrange(f["gain"] + 1)])
    return f


def possible_rollover(f):
    return possible_qsbs(f) and f["gain"] <= f["proceeds"] and f["ordinary_part"] <= f["gain"]


# ---------------------------------------------------------------- 26 U.S.C. § 1244
def startup_loss(f):
    small = f["raised"] <= 1 * MILLION or f["named"]                                        # (c)(3)(A); 26 CFR § 1.1244(c)-2(b)(2)
    receipts_ok = f["receipts_active"] or f["lost_money"]                                   # (c)(1)(C), (c)(2)(C)
    is_1244 = f["domestic"] and small and receipts_ok and f["issued_for"] == "money or other property"      # (c)(1)
    yearly = (100_000 if f["joint"] else 50_000) * D                                        # (b)
    left = max(0, yearly - f["other_1244"])
    counting = f["loss"] if is_1244 else 0
    if not small and f["domestic"] and receipts_ok and f["issued_for"] == "money or other property":
        counting = part(f["loss"], f["counting_rate"], 10_000)                              # 26 CFR § 1.1244(c)-2(b)(3)(iii)
    if not f["person_holder"]:                                                              # (a), (d)(4)
        counting = 0
    ordinary = min(counting, left)
    return dict(counting_loss=counting, small_corporation=small, receipts_ok=receipts_ok, is_1244=is_1244, yearly_limit=yearly, limit_after_others=left,
                ordinary_loss=ordinary, capital_loss=f["loss"] - ordinary)


# ---------------------------------------------------------------- 26 U.S.C. §§ 174A, 174, 172(a)(2), 448(c)
ALL_AT_ONCE = "all in the first year after 2024"
TWO_HALVES = "half in each of the first two years after 2024"
GO_ON = "go on as before"


def research_costs(f):
    # § 174A(a), or (c)(1)(B) over 60 months
    domestic = part(f["domestic_costs"], f["months_used"], 60) if f["spread_domestic"] else f["domestic_costs"]
    foreign = part(f["foreign_costs"], 1, 30)                    # § 174(a)(2)(B): 15 years from the midpoint of the year, so half of 1/15
    # Pub. L. 119-21, § 70302(f)(2)(A)
    if f["catch_up"] == ALL_AT_ONCE:
        older = f["old_unamortized"] if f["is_first_year"] else 0
    elif f["catch_up"] == TWO_HALVES:
        older = part(f["old_unamortized"], 1, 2) if f["is_first_year"] or f["is_second_year"] else 0
    else:
        older = f["go_on_amount"]
    before = f["receipts"] - f["other_costs"] - domestic - foreign - older                  # below zero: a loss of the year
    positive = max(0, before)
    room = limit(positive, 80, 100)                                                         # § 172(a)(2)(B)(ii)
    used = min(f["carried_losses"], room)
    line = {2025: 31, 2026: 32, 2027: 33}[f["year_begins"].year] * MILLION                  # § 448(c), Rev. Procs. 2024-40, 2025-32, 2026-35
    return dict(domestic_deduction=domestic, foreign_deduction=foreign, older_deduction=older,
                cash_result=f["receipts"] - f["other_costs"] - f["domestic_costs"] - f["foreign_costs"],
                income_before_losses=before, positive_income=positive, loss_room=room, losses_used=used, taxable_income=positive - used,
                receipts_line=line, small_taxpayer=f["average_receipts"] <= line)


def make_research_costs():
    which = R.choice([1, 1, 2, 3])
    old = cents(0, 600_000, 1_000_000)()
    return dict(year_begins=date(2024 + which, R.choice([1, 1, 7]), 1), receipts=cents(1_000_000, 3_000_000, 8_000_000)(),
                other_costs=cents(200_000, 700_000)(), domestic_costs=cents(300_000, 1_000_000, 2_000_000)(),
                foreign_costs=cents(0, 150_000, 900_000)(), spread_domestic=yn(.4)(), months_used=R.randrange(13), old_unamortized=old,
                catch_up=R.choice([ALL_AT_ONCE, TWO_HALVES, TWO_HALVES, GO_ON]), go_on_amount=old * R.choice([0, 1, 2, 4]) // 10,
                is_first_year=which == 1, is_second_year=which == 2, carried_losses=R.choice([0, cents(100_000, 1_000_000, 9_000_000)()]),
                average_receipts=cents(1_000_000, 31_000_000, 32_000_000, 33_000_000)())


def possible_research_costs(f):
    return date(2025, 1, 1) <= f["year_begins"] < date(2028, 1, 1) and f["months_used"] <= 12 and not (f["is_first_year"] and f["is_second_year"])


# ---------------------------------------------------------------- 26 U.S.C. § 41
def research_credit(f):
    contract = part(f["contractors"], 65, 100)                                              # (b)(3)(A)
    costs = f["wages"] + f["supplies"] + contract                                           # (b)(1), (2)
    half = part(costs, 1, 2)                                                                # (c)(2)
    receipts_base = part(f["average_receipts_4"], 3, 100)                                   # (c)(1), (3)(B)(ii)(I)
    base = excess = regular = None               # from the sixth year on the percentage is another one, for which there are no facts
    if f["early_years"]:
        base = max(receipts_base, half)
        excess = max(0, costs - base)
        regular = part(excess, 20, 100)                                                     # (a)(1)
    simple_base = part(f["spent_before"], 1, 6)                                             # (c)(4)(A): half of the average of 3 years
    simple_excess = max(0, costs - simple_base)
    simple = part(costs, 6, 100) if f["gap_year"] else part(simple_excess, 14, 100)         # (c)(4)(B)(ii), (A)
    whole = simple if f["simple_method"] else regular
    rate = 21 if f["year_begins"].year >= 2018 else 35                                      # § 11(b), the maximum rate of the year
    given_up = None if whole is None else part(whole, rate, 100)                            # § 280C(c)(2)(B)(ii)
    credit = whole - given_up if whole is not None and f["lower_credit"] else whole
    cut = whole if f["year_begins"].year >= 2025 and not f["lower_credit"] else 0           # § 280C(c)(1), (2)(A)(i)
    # (h)(3)(A)(i), (h)(4)(B)(ii)
    may = f["receipts_year"] < 5 * MILLION and not f["receipts_long_ago"] and f["elections_before"] < 5
    cap = (500_000 if f["year_begins"] >= date(2023, 1, 1) else 250_000) * D
    # (h)(2), (h)(4)(B)(i): the least of that amount, the credit and, for a C corporation only, what the income tax leaves of it
    unused = f["credit_unused"] if f["is_corporation_c"] else None
    if not may or unused == 0:
        offset = 0
    elif credit is None:
        offset = None
    else:
        offset = min(x for x in (cap, credit, unused) if x is not None)
    return dict(contract_part=contract, qualified_costs=costs, half_of_costs=half, receipts_base=receipts_base, base_amount=base,
                regular_excess=excess, regular_credit=regular, simple_base=simple_base, simple_excess=simple_excess, simple_credit=simple,
                whole_credit=whole, credit_given_up=given_up, deduction_cut=cut, credit=credit, may_offset=may, offset_cap=cap, payroll_offset=offset)


def make_research_credit():
    gap = R.random() < .3
    early = R.random() < .85
    f = dict(lower_credit=yn(.35)(), year_begins=date(R.choice([2016, 2017, 2018, 2021, 2022, 2023, 2024, 2025, 2026]), R.choice([1, 1, 7]), 1), wages=100 * D + cents(200_000, 1_500_000, 6_000_000)(), supplies=cents(0, 50_000)(), contractors=cents(0, 100_000, 400_000)(),
             spent_before=R.choice([cents(300_000, 3_000_000)(), 0 if gap else 777_777_77]), gap_year=gap,
             average_receipts_4=cents(0, 1_000_000, 30_000_000)(), early_years=early, simple_method=yn(.6 if early else .8)(),
             receipts_year=cents(1_000_000, 5_000_000, 5_000_000)(), receipts_long_ago=yn(.2)(), elections_before=R.choice([0, 1, 4, 5, 6]),
             is_corporation_c=yn(.8)(), credit_unused=0)
    credit = research_credit(f)["credit"] or 0
    f["credit_unused"] = R.choice([credit, credit, max(0, credit - 1), credit // 3, 0])
    return f


# ---------------------------------------------------------------- 26 U.S.C. §§ 382, 172(a)(2)
def loss_limit(f):
    changed = f["rise"] > 50                                                                # (g)(1): "more than 50 percentage points"
    value = max(0, f["old_value"] - f["recent_capital"] - f["idle_reduction"])              # (e)(1), (l)(1), (l)(4)
    new = limit(value, f["rate"], 10_000) if f["goes_on"] else 0                            # (b)(1), (c)(1)
    year = new + f["unused_limit"] if f["goes_on"] else 0                                   # (b)(2); (c)(1): zero for any year
    room = limit(f["income"], 80, 100)                                                      # § 172(a)(2)(B)(ii)
    both = min(f["old_losses"], room)
    usable = min(both, year) if changed else both                                           # (a)
    out = dict(changed=changed, december_rate=418, income_room=room, losses_and_room=both, usable=usable, taxed_income=f["income"] - usable,
               losses_left=f["old_losses"] - usable, limit_carried=year - usable if changed else 0)
    if changed:                                  # without an ownership change section 382 sets no limit at all
        out.update(counted_value=value, new_limit=new, year_limit=year, change_year_limit=part(new, f["days_after"], 365))      # (b)(3)(B)
    return out


# ---------------------------------------------------------------- 8 Del. C. §§ 502, 503, 504, 510
def de_franchise_tax(f):
    n = f["authorized"]
    blocks = max(0, -((10_000 - n) // 10_000)) if n > 10_000 else 0                         # § 503(a)(1): "or part thereof"
    uncapped = (175 if n <= 5_000 else 250 + 85 * blocks) * D
    shares_tax = min(uncapped, 200_000 * D)                                                 # § 503(c)
    capital_floor = max(400 * D * f["millions"], 400 * D)        # § 503(a)(2), (c), as the Division counts; under $1,000,000 the minimum
    capital_tax = min(capital_floor, 200_000 * D)
    lesser = min(shares_tax, capital_tax)
    tax = lesser if f["gives_figures"] else shares_tax                                      # § 503(a), (b)
    if f["large_filer"] and tax == 200_000 * D:                                             # § 503(c)(4)
        tax = 250_000 * D
    fee = 200 * D if f["report_late"] else 0                                                # § 502(c)
    interest = part((tax + fee) * f["months_late"], 15, 1000)                               # § 504(c); § 502(c): the fee is part of the tax
    out = dict(extra_blocks=blocks, shares_uncapped=uncapped, shares_tax=shares_tax, capital_floor=capital_floor, capital_tax=capital_tax,
               lesser_tax=lesser, tax=tax, late_fee=fee, tax_and_fee=tax + fee, interest=interest, owed=tax + fee + interest,
               in_parts=tax >= 5_000 * D,                                                   # § 504(a)
               void=f["months_late"] > 12)                       # § 510: "for 1 year"; the twelfth month counted so ends on March 1
    out["period_tax"] = part(tax * f["days_in_force"], 1, 366 if f["leap_year"] else 365)    # § 503(d) and (e), and the page of the Division
    out["bill"] = out["owed"] + 50 * D                                                      # the fee for the report of a company that is not exempt
    parts = [part(f["tax_before"], p, 100) if f["tax_before"] >= 5_000 * D else 0 for p in (40, 20, 20)]      # § 504(a)(1) to (3), (e)
    out.update(june_part=parts[0], autumn_part=parts[1], march_part=max(0, tax - sum(parts)))
    if f["gives_figures"] and not f["large_filer"]:
        out["saved"] = shares_tax - lesser
    return out


def assumed_capital(authorized, issued, assets, par_total, second, second_par):
    """§ 503(a)(2) and (c): for each class the assets per issued share or the par value, whichever is higher, times its shares; here times `issued`."""
    return max((authorized - second) * assets, issued * par_total) + max(second * assets, issued * second_par)


def make_franchise():
    n = R.choice([near(5_000, 10_000, 20_000, 1_000_000, 10_000_000, 20_000_000, 23_500_000, 23_510_000)(), R.randrange(1, 60_000_000),
                  10_000_000, 15_000_000])
    n = max(1, n)
    issued = max(1, min(n, R.choice([n, n // 2, n * 4 // 5, 1 + R.randrange(n)])))
    millions = R.choice([1, 2, 3, 12, 13, 40, 499, 500, 501])    # aim at a whole number of millions, then a cent beside it
    assets = max(0, R.choice([millions * MILLION * issued // n + R.choice([-1, 0, 1]), cents(0, 100_000, 3_000_000, 80_000_000)()]))
    par_total = R.choice([n // 100, n // 1000, 0, MILLION, MILLION + 1, n, 100 * n])
    second = R.choice([0, 0, n // 5, n // 2, R.randrange(n + 1)])
    second_par = R.choice([second // 1000, 0, 2 * MILLION, 200 * second]) if second else 0
    top = assumed_capital(n, issued, assets, par_total, second, second_par)
    f = dict(authorized=n, issued=issued, assets=assets, par_total=par_total, second_shares=second, second_par=second_par, gives_figures=yn(.85)(), large_filer=yn(.15)(),
             report_late=yn(.4)(), months_late=R.choice([0, 0, 1, 3, 11, 12, 13, 14]),
             days_in_force=R.choice([1, 45, 183, 365]), leap_year=yn(.2)(), tax_before=cents(400, 5_000, 85_165, 200_000)(), millions=-(-top // (issued * MILLION)))
    return f


def possible_franchise(f):
    a, i, m = f["authorized"], f["issued"], f["millions"]
    def reaches(k):
        return k * i * MILLION >= assumed_capital(a, i, f["assets"], f["par_total"], f["second_shares"], f["second_par"])
    return 1 <= i <= a and f["second_shares"] <= a and reaches(m) and (m == 0 or not reaches(m - 1))


# ---------------------------------------------------------------- 8 Del. C. § 203
KINDS = ["a merger with the holder", "a sale of at least ten percent of the assets to the holder",
         "new shares, loans or other benefits for the holder", "a deal in which the holder is treated like everybody else"]


def de_takeover(f):
    # (b), last sentence, goes before (b)(1) to (4); (b)(4): listed or more than 2,000 holders of record
    applies = f["opted_in"] or (not f["opted_out"] and (f["listed"] or f["record_holders"] > 2_000 or f["caused_by_holder"]))
    interested = f["share"] >= 15 and not f["accident"] and not f["lifted"]                 # (c)(5), (b)(5), (c)(5)(y)
    combination = f["kind"] != KINDS[3]                                                     # (c)(3)
    free_on = years(f["crossed_on"], 3)                                                     # (a)
    two_thirds = f["board_now"] and f["at_meeting"] and 3 * f["votes_for"] >= 2 * f["votes_others"]      # (a)(3)
    allowed = f["board_before"] or f["share_at_close"] >= 85 or two_thirds      # (a)(1), (2), (3)
    return dict(applies=applies, interested=interested, combination=combination, free_on=free_on, two_thirds=two_thirds, votes_needed=(2 * f["votes_others"] + 2) // 3,
                shares_free_to_buy=sum(20 * n < 3 * f["shares_voting"] for n in range(f["shares_held"] + 1, f["shares_voting"] + 1)),       # (c)(5): below 15 percent
                stay_apart=applies and interested and combination and f["deal_on"] < free_on and not allowed)


def make_takeover():
    crossed = day()()
    others = R.choice([1, 3, 300, 1_000, 999_999])
    return dict(listed=yn(.6)(), record_holders=near(2_000, 2_000, 40)(), caused_by_holder=yn(.15)(), opted_out=yn(.12)(),
                opted_in=yn(.15)(),
                share=R.choice([14, 15, 15, 15, 16, 30, 60]), crossed_on=crossed, accident=yn(.07)(), lifted=yn(.1)(), board_before=yn(.15)(),
                share_at_close=R.choice([15, 20, 60, 84, 84, 84, 85, 86]), kind=R.choice(KINDS[:3] * 3 + KINDS[3:]),
                shares_voting=(voting := R.choice([7, 100, 101, 1_000, 1_234])), shares_held=min(voting, R.choice([0, 3 * voting // 20, 3 * voting // 20 + 1, voting // 10])),
                deal_on=R.choice([around(years(crossed, 3)), crossed, crossed + timedelta(days=R.randrange(1000))]),
                board_now=yn(.6)(), at_meeting=yn(.7)(), votes_others=others,
                votes_for=min(others, max(0, 2 * others // 3 + R.choice([-1, 0, 1, 2]))))


# ---------------------------------------------------------------- 8 Del. C. § 220
RECORD, NOMINEE, OPTIONS, DIRECTOR = ("a holder of record", "a person whose shares a broker or a voting trust holds",
                                      "a holder of options, a SAFE or a note only", "a director")
LEDGER, BOARD_PAPERS, YEARLY, EMAILS = (
    "the stock ledger or the list of stockholders", "the charter, the bylaws, and minutes, materials and decisions of the board",
    "yearly financial statements, minutes of stockholders and letters to all stockholders", "emails, messages, contracts and other records")

AGREEMENTS = "a stockholder agreement under section 122(18), or the independence questionnaires of directors and officers"


def de_inspection(f):
    who, wanted = f["who"], f["wanted"]
    holder = who in (RECORD, NOMINEE)                                                       # (a)(3)
    form = f["written_oath"] and f["to_right_place"] and (who == RECORD or f["proof_attached"])     # (b)(1), (5), (7)
    # (b)(1)a, (a)(1)a, b, e, f, h, i without a limit of time; (a)(1)c, d, g for 3 years before the demand
    listed = wanted in (BOARD_PAPERS, AGREEMENTS) or (wanted == YEARLY and f["age"] <= 3)                 # the ledger is not in the list of (a)(1)
    met_b = holder and form and f["good_purpose"] and f["particular"] and f["related"]      # (b)(2)
    ledger = holder and form and f["good_purpose"] and wanted == LEDGER                     # (b)(1)a
    reply, n = f["demanded_on"], 0
    while n < 5:                                                                            # (c): 5 business days after the demand, without holidays
        reply += timedelta(days=1)
        n += reply.weekday() < 5
    out = dict(is_stockholder=holder, on_the_list=listed, reply_by=reply)
    if who == DIRECTOR:                                                                     # (d)
        out.update(may_see=f["good_purpose"], court_may_add=False, company_must_prove=True)
        return out
    out.update(may_see=ledger or met_b and listed,                                          # (b)(1), (2), (e)
               court_may_add=met_b and (f["missing"] or f["compelling"] and not listed and wanted != LEDGER),    # (f), (g)
               may_sue=holder and form and (f["answer"] == "it refuses"                     # (c): "sought ... pursuant to subsection (b)"
                                   or f["answer"] == "it has not answered" and f["business_days"] > 5))
    if holder:
        out.update(form_right=form, company_must_prove=wanted == LEDGER and form)           # (c), after paragraph (3)
    return out


# ---------------------------------------------------------------- 8 Del. C. § 144
INSIDER, LARGE, NOBODY = ("a director or an officer, or a business of theirs", "a large stockholder", "nobody from inside the company")


def de_insider_deal(f):
    controls = f["insider"] == LARGE and (2 * f["votes_held"] > f["votes_all"] or f["names_board"]              # (e)(2)a, b
                                          or 3 * f["votes_held"] >= f["votes_all"] and f["runs_company"])       # (e)(2)c
    out = {"controls": controls} if f["insider"] == LARGE else {}
    if f["insider"] != INSIDER and not controls:
        out["safe"] = True                       # (d)(4): no fiduciary stands on the other side, so section 144 has nothing to cure
        return out
    clean_committee = f["committee"] and f["committee_size"] >= 2 and f["committee_all_clean"]
    informed = f["disclosed"] and f["careful"] and f["clean_majority"]
    if controls:
        directors = informed and clean_committee and f["committee_power"]                   # (b)(1)
        holders = f["holders_yes"] and f["holders_informed"] and f["conditioned"]           # (b)(2)
    else:
        directors = informed and (f["most_disinterested"] or clean_committee)               # (a)(1)
        holders = f["holders_yes"] and f["holders_informed"]                                # (a)(2)
    both_needed = controls and f["going_private"]                                           # (c)(1)
    out.update(by_directors=directors, by_holders=holders,
               safe=f["fair"] or (directors and holders if both_needed else directors or holders))
    return out


def make_insider():
    n = R.choice([1, 2, 3, 300, 1_000, 1_001, 999_999])
    held = min(n, max(0, R.choice([n // 2, n // 2 + 1, n // 3, n // 3 + 1, (n + 2) // 3, n // 5])))
    p = R.choice([.75, .97])
    return dict(insider=R.choice([INSIDER] * 4 + [LARGE] * 6 + [NOBODY]), votes_held=held, votes_all=n, names_board=yn(.2)(),
                runs_company=yn(.5)(), going_private=yn(.4)(), disclosed=yn(p)(), careful=yn(p)(), most_disinterested=yn(.5)(),
                clean_majority=yn(p)(), committee=yn(p)(), committee_size=R.choice([1, 2, 2, 3]), committee_all_clean=yn(p)(),
                committee_power=yn(p)(), holders_yes=yn(.7)(), holders_informed=yn(p)(), conditioned=yn(.7)(), fair=yn(.15)())


# ---------------------------------------------------------------- 8 Del. C. §§ 141, 152, 153, 157
THE_BOARD, DELEGATE, NOT_YET = ("the board", "a person or committee to whom the board gave this power",
                                "nobody yet: it is only in an offer letter or an email")


def de_equity_grant(f):
    board_acted = f["at_meeting"] or f["all_signed"]                                        # § 141(b), (f)
    if f["approved_by"] == THE_BOARD:
        approved = board_acted and f["names_terms"]                                         # § 157(b), § 152(a)
    elif f["approved_by"] == DELEGATE:
        approved = board_acted and f["cap_fixed"] and f["within_cap"] and not f["to_self"]  # § 157(c), § 152(b)
    else:
        approved = False
    price_enough = f["price"] >= f["par"]                                                   # § 153(a), § 157(e), § 152(e)
    shares_enough = f["shares_granted"] <= f["shares_free"]
    return dict(board_acted=board_acted, approved=approved, price_enough=price_enough, shares_enough=shares_enough, shares_short=max(0, f["shares_granted"] - f["shares_free"]),
                # § 161 stops the issue of shares above the authorized number; no section says so of an option
                valid=approved and price_enough and (shares_enough or f["thing"] != "shares"))


def make_grant():
    n = R.choice([1, 1_000, 250_000])
    par = R.choice([0, 1, 1, 100])
    return dict(thing=R.choice(["an option or a warrant", "shares"]), approved_by=R.choice([THE_BOARD] * 4 + [DELEGATE] * 4 + [NOT_YET]),
                at_meeting=yn(.5)(), all_signed=yn(.7)(), names_terms=yn(.85)(), cap_fixed=yn(.88)(), within_cap=yn(.88)(),
                to_self=yn(.1)(),
                price=max(0, par + R.choice([-1, 0, 0, 1, 5_000])), par=par, shares_granted=n,
                shares_free=max(0, n + R.choice([-1, 0, 0, 1, 9_000])))


# ---------------------------------------------------------------- 8 Del. C. § 242
NUMBER, PAR, WORSE, NAME, SPLIT, OTHER_KIND = CHANGES = [
    "more or fewer authorized shares of a class", "another par value for the shares of a class",
    "powers or rights of a class change to its disadvantage", "a new name only", "a split of the shares", "something else"]


def de_charter_vote(f):
    change = f["change"]
    # (d)(1): a name only, or a split of the only class with no more new authorized shares than the split needs
    vote_needed = not (change == NAME or (change == SPLIT and f["one_class"] and f["in_step"]))
    # (b)(2): number (with a split too, as the file says that it raises the number), par value, or worse rights; the charter can
    # take away the vote on the number only
    class_vote = vote_needed and (change in (PAR, WORSE) or (change in (NUMBER, SPLIT) and not f["charter_waives"]))
    all_ok = 2 * f["yes_votes"] > f["all_votes"]                                            # (b)(1)
    class_ok = 2 * f["class_yes"] > f["class_votes"]
    adopted = (f["board_resolved"] and (not vote_needed or all_ok) and (not class_vote or class_ok)
               and (not f["extra_vote"] or f["extra_given"]))                               # (b)(1), (4), (d)
    missing = lambda needed, yes, of: next(n for n in range(of + 2) if 2 * (yes + n) > of) if needed else 0
    return dict(vote_needed=vote_needed, class_vote=class_vote, all_ok=all_ok, class_ok=class_ok, adopted=adopted,
                votes_missing=missing(vote_needed, f["yes_votes"], f["all_votes"]), class_votes_missing=missing(class_vote, f["class_yes"], f["class_votes"]))


def make_charter():
    one = R.random() < .4
    everyone = R.choice([1, 2, 100, 101, 1_000_000])
    klass = everyone if one else 1 + R.randrange(everyone)
    yes = min(everyone, max(0, everyone // 2 + R.choice([0, 1, 1, 2])))
    return dict(change=R.choice(CHANGES + [SPLIT, NUMBER]), one_class=one, in_step=yn(.7)(), board_resolved=yn(.88)(), all_votes=everyone,
                yes_votes=yes, class_votes=klass, class_yes=yes if one else min(klass, klass // 2 + R.choice([0, 1, 1])),
                charter_waives=yn(.3)(), extra_vote=yn(.3)(), extra_given=yn(.6)())


def always_(f):
    return True


OLD_COSTS = ["nothing was chosen, they go on over five years", "the rest was deducted in the first tax year after 2024",
             "the rest was deducted in halves in the first two tax years after 2024", "the old returns were amended to deduct them at once"]


def research_spread(f):
    """26 U.S.C. 174 and 174A, year by year: what each tax year takes of one year's cost, added up from the first year on."""
    cost, first, asked = f["cost"], f["cost_year"], f["tax_year"]
    if not f["abroad"] and first >= 2025 and f["spread_chosen"]:
        return {}
    taken = Fr(0)
    for y in range(first, asked + 1):
        n = y - first
        if f["abroad"]:
            now = Fr(1, 30) if n in (0, 15) else Fr(1, 15) if n < 15 else Fr(0)
        elif first >= 2025:
            now = Fr(1) if n == 0 else Fr(0)
        elif f["old_choice"] == OLD_COSTS[3]:
            now = Fr(1) if n == 0 else Fr(0)
        elif f["old_choice"] == OLD_COSTS[1] and y >= 2025:
            now = 1 - taken
        elif f["old_choice"] == OLD_COSTS[2] and y >= 2025:
            now = (1 - taken) / 2 if y == 2025 else 1 - taken
        else:
            now = Fr(1, 10) if n in (0, 5) else Fr(1, 5) if n < 5 else Fr(0)
        taken += now
    return dict(spread_age=asked - first, spread_deduction=part(cost, now.numerator, now.denominator), spread_left=part(cost, (1 - taken).numerator, (1 - taken).denominator))


def make_research_spread():
    first = R.randint(2022, 2028)
    return dict(cost=cents(90_000, 300_000, 1_234_567)(), abroad=yn(.4)(), cost_year=first, tax_year=first + R.choice([0, 1, 2, 3, 4, 5, 6, 14, 15, 16]),
                old_choice=R.choice([OLD_COSTS[0]] * 3 + OLD_COSTS[1:]), spread_chosen=yn(.1)())


TABLE |= {
    "iso": (iso, make_iso, lambda f: f["granted_on"] <= f["exercised_on"] <= f["sold_iso_on"]),
    "election_83b": (election_83b, make_83b, always_),
    "option_price": (option_price, make_option_price, lambda f: f["valued_on"] <= f["option_granted_on"]),
    "parachute": (parachute, make_parachute, lambda f: f["for_later_work"] + f["for_earlier_work"] <= f["payments"]),
    "qsbs": (qsbs, make_qsbs, possible_qsbs),
    "qsbs_rollover": (qsbs_rollover, make_rollover, possible_rollover),
    "startup_loss": (startup_loss, {
        "loss": cents(5_000, 20_000, 50_000, 100_000, 250_000), "other_1244": lambda: R.choice([0, 0, cents(10_000, 50_000, 100_000)()]),
        "joint": yn(), "person_holder": yn(.9),
        "issued_for": pick(*["money or other property"] * 8, "work",
                           "other stock or securities, such as a note or a SAFE treated as a security"),
        "domestic": yn(.93), "raised": lambda: R.choice([cents(1_000_000)(), 1 * MILLION, 1 * MILLION + 1, 40_000_000]),
        "named": yn(.2), "counting_rate": pick(0, 1, 3333, 5000, 6667, 10_000), "receipts_active": yn(.6), "lost_money": yn(.7)}, always_),
    "research_costs": (research_costs, make_research_costs, possible_research_costs),
    "research_spread": (research_spread, make_research_spread, always_),
    "research_credit": (research_credit, make_research_credit, always_),
    "loss_limit": (loss_limit, {
        "rise": lambda: R.choice([0, 49, 50, 51, 51, 60, 80, 100]), "old_value": cents(3_000_000, 20_000_000),
        "recent_capital": lambda: R.choice([0, 0, cents(1_000_000, 5_000_000)()]),
        "idle_reduction": lambda: R.choice([0, 0, cents(500_000)()]),
        "rate": pick(418, 418, 331, 365, 1), "goes_on": yn(.88), "old_losses": cents(200_000, 1_000_000, 8_000_000),
        "days_after": pick(0, 1, 92, 184, 364), "unused_limit": lambda: R.choice([0, 0, cents(300_000)()]), "income": cents(100_000, 1_000_000, 5_000_000)}, always_),
    "de_franchise_tax": (de_franchise_tax, make_franchise, possible_franchise),
    "de_takeover": (de_takeover, make_takeover,
                    lambda f: f["votes_for"] <= f["votes_others"] >= 1 and f["deal_on"] >= f["crossed_on"]),
    "de_inspection": (de_inspection, {
        "who": pick(RECORD, RECORD, RECORD, NOMINEE, NOMINEE, OPTIONS, DIRECTOR), "proof_attached": yn(.75), "written_oath": yn(.9),
        "to_right_place": yn(.92), "good_purpose": yn(.88), "particular": yn(.9), "related": yn(.9),
        "wanted": pick(LEDGER, BOARD_PAPERS, YEARLY, YEARLY, EMAILS, EMAILS, AGREEMENTS), "age": pick(0, 1, 2, 3, 3, 4, 7), "missing": yn(.3),
        "compelling": yn(.4),
        "answer": pick("it lets the person see the records", "it refuses", "it has not answered", "it has not answered"),
        "business_days": pick(0, 4, 5, 5, 6, 20), "demanded_on": day()}, always_),
    "de_insider_deal": (de_insider_deal, make_insider, lambda f: f["votes_held"] <= f["votes_all"] >= 1),
    "de_equity_grant": (de_equity_grant, make_grant, always_),
    "de_charter_vote": (de_charter_vote, make_charter,
                        lambda f: f["yes_votes"] <= f["all_votes"] >= 1 and f["class_yes"] <= f["class_votes"] >= 1),
}


# ---------------------------------------------------------------- federal law on work, cash and brokers

SOFTWARE, NO_DUTY = "work on software or systems", "none of these"
FREE_OF_SALARY = ("the practice of law or medicine, or teaching at a school", "sales outside the office")      # 29 CFR 541.303(d), 541.304(d), 541.500(c)
SALARIED = ("office work with judgment of one's own", "a learned or creative profession", SOFTWARE)            # 541.200, 541.300, 541.400
FACTORS = ("control", "investment", "opportunity", "skill", "permanency")


def overtime(f):
    """29 U.S.C. 207(a)(1), 213(a)(1); 29 CFR part 541. The levels until the end of 2019: 84 FR 51230."""
    level, high = (455 * D, 100_000 * D) if f["week_from"] < date(2020, 1, 1) else (684 * D, 107_432 * D)
    guarantee, duty = f["weekly_guarantee"], f["duty_kind"]
    basis = guarantee >= level and f["guarantee_related"] if f["paid_by_day"] else guarantee > 0       # 541.602(a), 541.604(b)
    salaried = basis and guarantee >= level
    executive = f["management"] and f["directs_two"] and f["hires"]                                    # 541.100(a)(2) to (4)
    one_duty = f["management"] or f["directs_two"] or f["hires"] or duty in SALARIED[:2]               # 541.601(a)(1): subparts B, C, D
    exempt = (salaried and (executive or duty in SALARIED or f["annual_pay"] >= high and f["office_work"] and one_duty)
              or duty in FREE_OF_SALARY or duty == SOFTWARE and f["paid_by_day"] and f["regular_rate"] >= 2763)     # 541.400(b)
    over = max(0, f["hours"] - 40)
    owed = part(f["regular_rate"] * over, 3, 2) if f["control"] == "typical of an employee" and not exempt else 0
    return dict(salary_level=level, high_level=high, salary_basis=basis, exempt=exempt, overtime_hours=60 * over, overtime_owed=owed,
                overtime_short=max(0, owed - f["overtime_paid"]), salary_missing=max(0, level - guarantee), pay_missing=max(0, high - f["annual_pay"]))


def make_overtime():
    side = R.choice(["typical of an employee"] * 5 + ["typical of a contractor"])
    return dict({k: side for k in FACTORS}, hours=R.choice([0, 39, 40, 41, 50, 60]), regular_rate=R.choice([2762, 2763, cents(20, 80)()]), overtime_paid=cents(300, 1_000)(),
                week_from=R.choice([around(date(2020, 1, 1)), day(date(2019, 1, 1))()]), paid_by_day=yn(.4)(), weekly_guarantee=R.choice([0, cents(455, 684, 684)()]),
                guarantee_related=yn(.7)(), management=yn(.7)(), directs_two=yn(.7)(), hires=yn(.7)(), annual_pay=cents(100_000, 107_432)(), office_work=yn(.8)(),
                duty_kind=R.choice([NO_DUTY] * 5 + [*SALARIED, SOFTWARE, *FREE_OF_SALARY]))


def currency_reports(f):
    """31 CFR 1010.306(a)(1), 1010.311, 1010.313(b)."""
    line = 10_000 * D
    due = not f["casino"] and (f["largest"] > line or f["known"] and max(f["day_in"], f["day_out"]) > line)
    return dict(file_report=due, no_structuring=True, report_by=f["cash_day"] + timedelta(days=15))


def leave_left(f):
    """29 U.S.C. 2612(a)(1); 29 CFR 825.200 and 825.205(b)(1); an answer in hours is in minutes here."""
    used = 60 * (f["full_weeks"] * f["week_hours"] + f["part_hours"])
    return dict(leave_used=used, leave_hours=max(0, 60 * 12 * f["week_hours"] - used), days_come_back=plus_months(f["oldest_day"], 12),
                leave_days=max(0, 12 * f["week_days"] - f["full_weeks"] * f["week_days"] - f["single_days"]), new_weeks_on=plus_months(f["year_began"], 12))


def net_capital(f):
    """17 CFR 240.15c3-1e(c)(2); at exactly 50 percent the rule says nothing."""
    free, w = part(f["capital"], 5, 100), f["risk_weight"]
    over = max(0, f["exposure"] - free)
    return dict(excess=over, exposure_left=max(0, free - f["exposure"]), charge=None if w == 50 else part(over, 5 if w <= 20 else 20 if w < 50 else 50, 100))


TABLE |= {
    "overtime": (overtime, make_overtime, always_),
    "currency_reports": (currency_reports, dict(casino=yn(.1), largest=cents(10_000), day_in=cents(10_000), day_out=cents(10_000), known=yn(.8), filed=yn(), split=yn(), cash_day=day()), always_),
    "leave_left": (leave_left, dict(week_hours=pick(20, 32, 40), full_weeks=lambda: R.randrange(14), part_hours=lambda: R.randrange(90), oldest_day=day(), week_days=pick(2, 4, 5, 5, 6),
                                    single_days=lambda: R.randrange(66), year_began=day()), always_),
    "net_capital": (net_capital, dict(risk_weight=pick(0, 19, 20, 21, 49, 50, 51, 100), exposure=cents(1_000_000, 5_000_000), capital=cents(20_000_000, 100_000_000)), always_),
}


# ---------------------------------------------------------------- against the engine

EPOCH = date(1970, 1, 1)
# The rules in Python say whether a duty applies, and for these two whether it is broken.
BROKEN = {"renew_form_d", "stay_apart"}
# The law does not say how to round parts of a cent on the way, so amounts of these laws may differ by two cents.
ROUNDED = {"qsbs", "qsbs_rollover", "research_costs", "research_spread", "research_credit", "loss_limit"}


def kinds(law):
    """The type of every fact of a law and of the laws it uses, from the files."""
    text = open(FILES[law]).read()
    found = dict(re.findall(r'^fact (\w+) .*? : (yes or no|count|money|date|days|weeks|months|years|hours|percent|one of)', text, re.M))
    for other in uses(law)[1:]:
        found = {**kinds(other), **found}
    return found


def uses(law):
    """The law and the laws it uses."""
    more = re.search(r"^uses (.*)\.", open(FILES[law]).read(), re.M)
    return [law] + [x for other in (more.group(1).split(", ") if more else []) for x in uses(other)]


def files():
    found = {}
    for root, _, names in os.walk(os.path.join(HOME, "law")):
        for n in names:
            p = os.path.join(root, n)
            found[re.search(r"^law (\w+)", open(p).read(), re.M).group(1)] = p
    return found


FILES = files()


def written(kind, v):
    if isinstance(v, (bool, str)):
        return v
    if isinstance(v, date):
        return v.isoformat()
    if kind == "money":
        return f"${v // 100:,}.{v % 100:02d}"
    return str(v) if kind == "count" else f"{v} {kind}"


def number(v):
    return (v - EPOCH).days if isinstance(v, date) else int(v)


def situation(make, possible):
    for _ in range(10000):
        f = make() if callable(make) else {k: g() for k, g in make.items()}
        if possible(f):
            return f
    raise AssertionError("no possible situation found")


def ask(requests):
    r = subprocess.run([BIN, "lines"], cwd=HOME, input="".join(json.dumps(x) + "\n" for x in requests), capture_output=True, text=True)
    out = r.stdout.strip().split("\n")
    assert len(out) == len(requests), f"{len(requests)} requests, {len(out)} replies {r.stderr[:300]}"
    return [json.loads(l) for l in out]


def situations(law):
    """Random facts and what the rules in Python say; every third time once more with some of the facts missing."""
    rule, make, possible = TABLE[law]
    R.seed(law)
    cases = []
    for n in range(EACH):
        f = situation(make, possible)
        want = {k: number(v) for k, v in rule(f).items() if v is not None}
        cases.append((f, want, False))
        if n % 3 == 0:
            cases.append(({k: v for k, v in f.items() if R.random() < 0.7}, want, True))
    return law, cases


def compare(drawn):
    law, cases = drawn
    kind = kinds(law)
    kinds_of_answers = dict(re.findall(r"^define (\w+) .*: ([\w ]+)\.$", "".join(open(FILES[l]).read() for l in uses(law)), re.M))
    # a fact that is left out counts as unknown, not as usual
    show = lambda f: {k: written(kind[k], f[k]) if k in f else None for k in cases[0][0]}
    requests = [{"tool": "ask", "args": {"law": law, "facts": show(f), "want": list(w), "why": False}} for f, w, _ in cases]
    wrong, answers, seen = [], 0, {}
    for (f, want, partly), reply in zip(cases, ask(requests)):
        if "answers" not in reply:
            wrong.append(("no answer", str(reply)[:300], show(f)))
            continue
        for a in reply["answers"]:
            answers += 1
            x, (lo, hi) = want[a["name"]], a["range"]
            slack = 2 if law in ROUNDED and kinds_of_answers.get(a["name"]) == "money" else 0
            if "duty" in a and a["name"] not in BROKEN:  # the engine's range says whether the duty is broken
                lo, hi = {"yes": (1, 1), "no": (0, 0)}.get(a["duty"]["applies"], (0, 1))
            seen.setdefault(a["name"], set()).add(x)
            if ((lo is not None and x < lo - slack) or (hi is not None and x > hi + slack)) if partly else (hi is None or lo is None or max(abs(lo - x), abs(hi - x)) > slack):
                wrong.append((a["name"], f"Python {x}, engine {lo} to {hi}", show(f)))
    same = sorted(k for k, v in seen.items() if len(v) < 2)
    return law, len(cases), answers, wrong, same


def stories():
    wrong, n = [], 0
    for name in ("seed-round.md", "employee-option.md"):
        text = open(os.path.join(HOME, "examples/startup", name)).read()
        for command, want in re.findall(r"```bash\n(.*?)\n```\n```text\n(.*?)\n```", text, re.S):
            out = " ".join(subprocess.run(shlex.split(command), cwd=HOME, capture_output=True, text=True).stdout.split())
            n += 1
            wrong += [(name, w, out[:200]) for w in want.split("\n") if " ".join(w.split()) not in out]
    return n, wrong


if __name__ == "__main__":
    failed = 0
    with ThreadPoolExecutor(PROGRAMS) as pool:
        told = pool.submit(stories) if not ONLY else None
        # the facts are drawn one law after another, so that they are the same each time; only the asking runs at the same time
        # and qsbs, which takes longest by far, goes first
        drawn = sorted((situations(law) for law in ONLY or TABLE), key=lambda d: d[0] != "qsbs")
        for law, n, answers, wrong, same in pool.map(compare, drawn):
            failed += bool(wrong)
            print(("FAILED" if wrong else "ok    ") + f"  {law}: {n} situations, {answers} answers" + (f", {len(wrong)} differ" if wrong else ""))
            for name in sorted({w[0] for w in wrong}):
                print("        ", *next(w for w in wrong if w[0] == name))
            if same:
                print("         never varied: " + ", ".join(same))
        if told:
            n, wrong = told.result()
            failed += bool(wrong)
            print(("FAILED" if wrong else "ok    ") + f"  the {n} commands of the two stories give the answers that are printed" + (f": {wrong[0]}" if wrong else ""))
    sys.exit(1 if failed else 0)

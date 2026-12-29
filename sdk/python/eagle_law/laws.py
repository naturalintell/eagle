"""One function for each law; its arguments are the facts. Written by scripts/write_types.py; do not edit."""

from __future__ import annotations

import datetime
from decimal import Decimal
from typing import Any, Dict, Literal, Optional, Sequence, Union

from .client import Facts

#: a fact can also be a range: at_least(50), between(900, 1100), or text such as ">= 50"
Range = Dict[str, Any]
YesNo = bool
Money = Union[Decimal, int, float, str, Range]
Date = Union[datetime.date, str, Range]
Number = Union[int, str, datetime.timedelta, Range]
Members = Sequence[Union[Dict[str, Any], str]]


def currency_reports(
    *,
    casino: Optional[YesNo] = None,
    largest: Optional[Money] = None,
    day_in: Optional[Money] = None,
    day_out: Optional[Money] = None,
    known: Optional[YesNo] = None,
    filed: Optional[YesNo] = None,
    split: Optional[YesNo] = None,
    cash_day: Optional[Date] = None,
) -> Facts:
    """Reports of cash transactions (United States).

    What people ask, and the names of the answers:
        Do we have to report this cash?  ->  file_report
        By when must the report be filed?  ->  report_by, file_report
        May the cash be paid in over several days instead?  ->  no_structuring

    Leave out what is not known; never guess.

    :param casino: Is the financial institution a casino or a card club (with gaming revenue of more than $1,000,000 a year)?
    :param largest: What is the largest single cash transaction, at any branch: a deposit, a withdrawal, an exchange, or another payment or transfer in cash? (Notes and coins only, foreign ones at their dollar value; not the part paid by check or transfer.)
    :param day_in: How much cash was paid in by or for the same person in one business day? Take everybody in turn who brought cash or for whom it was brought: add up, over all branches and accounts, what this person brought for anybody and what others brought for this person, and give the highest sum, without taking off cash paid out. (Deposits at night, on a weekend or on a holiday count on the next business day. In a table: group once by customer and once by the person who brings the cash.) (Total within any 1 days in a row, which can touch 1 calendar months.)
    :param day_out: How much cash was paid out to or for the same person in one business day? Take everybody in turn who took cash or for whom it was taken: add up, over all branches and accounts, what this person took for anybody and what others took for this person, and give the highest sum, without the cash paid in. (A withdrawal on a weekend counts on the day on which the bank posts it, usually the next business day.) (Total within any 1 days in a row, which can touch 1 calendar months.)
    :param known: Does the institution, with all its branches, know that these transactions are by or for the same person?
    :param filed: Has a currency transaction report been filed?
    :param split: Does anybody arrange cash transactions in any way (their size, number, day, place or person) in order that no report has to be made, or try to or help with it? (It counts even if the sum is $10,000 or less. Small amounts for another reason, such as the takings of each day, do not.)
    :param cash_day: On what day did the cash change hands? (Cash paid in at night, on a weekend or on a holiday counts on the next business day: give that day.)

    Not covered:
        Casinos, which have a rule of their own; exempt customers; trades and businesses that are not financial institutions
        Geographic targeting orders under 31 U.S.C. § 5326, which can require reports far below $10,000. One covers cash of $1,000 or more at money services businesses in listed ZIP codes of Texas and New Mexico until March 1, 2027
        Business days in a plan: enter cash from a night, a weekend or a holiday on the next business day
        Two companies of one owner: they count as two persons, unless they are in fact run as one (FinCEN, FIN-2012-G001). The staff of an armored car service, whose deliveries are added up by customer only (FinCEN, FIN-2013-R001)
        Transactions between a non-bank financial institution and a commercial bank, which need no report (31 CFR § 1010.315)
        Whether the last day for the report moves if it falls on a weekend: the regulation counts calendar days and says nothing about it, so file before
    """
    return Facts("currency_reports", {"casino": casino, "largest": largest, "day_in": day_in, "day_out": day_out, "known": known, "filed": filed, "split": split, "cash_day": cash_day})


def fmla(
    *,
    fifty: Optional[YesNo] = None,
    public_agency: Optional[YesNo] = None,
    near_50: Optional[Number] = None,
    hired_on: Optional[Date] = None,
    leave_from: Optional[Date] = None,
    hours_worked: Optional[Number] = None,
    why: Optional[Literal["a new child", "a serious illness of the spouse, a child or a parent", "a serious illness of the employee", "the active duty of the spouse, a child or a parent", "another reason"]] = None,
    child_came_on: Optional[Date] = None,
    used_weeks: Optional[Number] = None,
    asks_note: Optional[YesNo] = None,
    note_given: Optional[YesNo] = None,
    leave_granted: Optional[YesNo] = None,
    paid_first: Optional[YesNo] = None,
    comes_back: Optional[YesNo] = None,
    restored: Optional[YesNo] = None,
    gone_anyway: Optional[YesNo] = None,
    top_tenth: Optional[YesNo] = None,
    grave_injury: Optional[YesNo] = None,
    warned: Optional[YesNo] = None,
    stayed_out: Optional[YesNo] = None,
    has_plan: Optional[YesNo] = None,
    plan_kept: Optional[YesNo] = None,
    benefits_cut: Optional[YesNo] = None,
    hinders: Optional[YesNo] = None,
    punishes: Optional[YesNo] = None,
    lost_pay: Optional[Money] = None,
    interest: Optional[Money] = None,
    reduced: Optional[YesNo] = None,
    last_event_on: Optional[Date] = None,
    willful: Optional[YesNo] = None,
    sued_on: Optional[Date] = None,
    secretary_sued: Optional[YesNo] = None,
) -> Facts:
    """The Family and Medical Leave Act: rights, powers and penalties (United States).

    What people ask, and the names of the answers:
        Do I have a right to family or medical leave?  ->  unpaid_leave
        Do I get my job back after family leave?  ->  job_back, insurance_kept, benefits_stay
        Can my employer demand a doctor's note for medical leave?  ->  demand_note
        Can my employer make me use my vacation during family leave?  ->  use_paid_leave
        My employer refused my family leave. What does it owe me, and until when can I sue?  ->  violation, damages, sum_owed, last_day_to_sue, lawsuit

    Leave out what is not known; never guess.

    :param fifty: Did the employer have 50 or more employees, anywhere, on each working day of at least 20 weeks of this calendar year or the last one? Part-timers and people on leave count.
    :param public_agency: Is the employer a government: federal, a State, a county, a city, or one of their agencies or public schools?
    :param near_50: How many people does the employer have within 75 miles of this person's workplace, part-timers included (for remote work: of the office from which they get their work)?
    :param hired_on: On what day did this person start at the employer? If they left and came back, the earlier time counts too, unless the break lasted seven years or more: give a start that is earlier by that time.
    :param leave_from: On what day does the leave begin?
    :param hours_worked: How many hours did this person really work for the employer in the 12 months before the leave? Overtime counts; vacation, holidays, sick days and earlier leave do not.
    :param why: What is the leave for? A new child: birth, adoption or foster placement, and care for the child. A serious illness needs hospital care or continuing treatment; a child is one under 18, or a grown one who cannot care for themselves because of a disability. The employee's own illness counts if it keeps them from doing the job; pregnancy and childbirth are such an illness while they do. Active duty: matters that arise because a family member is called to it.
    :param child_came_on: If the leave is for a new child: on what day was the child born or placed, or when is it expected?
    :param used_weeks: How many weeks of leave under this act did this person already take in these 12 months? (If some was taken in single days or hours, the law leave_left works out what is left.) In weeks.
    :param asks_note: Did the employer ask for a certification by a doctor or another health care provider?
    :param note_given: If the employer asked for a certification: did it get a complete one within the time allowed (at least 15 days after it asked, longer if that was not practicable)?
    :param leave_granted: Does the employer let the person take the leave, as far as the twelve weeks go?
    :param paid_first: Does the employer make the person use up paid vacation, sick or family leave during these weeks?
    :param comes_back: Does the person come back to work at the end of the leave?
    :param restored: Does the employer give the person the same job back, or one with equivalent pay, benefits and other terms?
    :param gone_anyway: Would this person have lost the job even without the leave, for example in a layoff that would have included them?
    :param top_tenth: Is this person paid a salary, and among the highest paid 10 percent of all employees within 75 miles of the workplace?
    :param grave_injury: Would giving the job back cause substantial and grievous economic injury to the operations of the employer? Inconvenience and ordinary cost are not enough.
    :param warned: Did the employer tell the person that it intends to refuse the job for this reason, as soon as it saw that the injury would occur?
    :param stayed_out: If the leave had begun when that notice came: did the person choose not to return to work then? (Answer yes if the notice came before the leave began.)
    :param has_plan: Is this person covered by a group health plan of the employer?
    :param plan_kept: During the leave, does the employer keep the health insurance at the same level and on the same terms as if the person were at work?
    :param benefits_cut: Did the person lose any benefit because of the leave that was earned before it began, such as saved vacation days?
    :param hinders: Apart from refusing the leave, the job or the insurance: did the employer discourage, restrain or punish the use of leave under this act, or an attempt to use it?
    :param punishes: Did the employer dismiss this person or treat them worse because they opposed a practice that this act forbids, filed a charge, or gave information or testimony?
    :param lost_pay: How much pay, benefits and other compensation did this person lose because of the violation? If none: the direct costs, such as paying somebody else for care, up to 12 weeks of pay.
    :param interest: How much interest has run on that sum at the prevailing rate?
    :param reduced: Did the employer prove to the court that it acted in good faith and had reasonable grounds to believe that it broke no rule, and did the court reduce the sum for that reason?
    :param last_event_on: On what day did the last event happen that makes up the violation, for example the refusal or the dismissal?
    :param willful: Did the employer know that the act forbids what it did, or show reckless disregard for whether it does?
    :param sued_on: On what day is the lawsuit filed, or on what day would it be?
    :param secretary_sued: Has the Secretary of Labor already filed a complaint in court over this person's losses, which was not dismissed without prejudice on the Secretary's own motion?

    Not covered:
        The laws of the States, which can give more: for California the law ca_leave, for San Francisco the law sf_parental_leave
        Leave to care for a service member (26 weeks), leave in single days or hours, airline crews, teachers, and couples who work for the same employer and may share the twelve weeks
        Federal officers and employees under chapter 63 of title 5, who are not covered by these sections, and the special rules for the Government Accountability Office and the Library of Congress
        The notice that the employee must give (30 days if the need is foreseeable, otherwise as soon as practicable), and the notices that the employer must give
        A second and a third medical opinion, and a certification that the employee is fit to return, which an employer can require under a uniform policy
        Equitable relief such as reinstatement, the fees of the employee's lawyer, and lawsuits by the Secretary of Labor
        Seniority and benefits do not grow during the leave, and the employer can ask for its health insurance premiums back from somebody who does not return for a reason of their own
    """
    return Facts("fmla", {"fifty": fifty, "public_agency": public_agency, "near_50": near_50, "hired_on": hired_on, "leave_from": leave_from, "hours_worked": hours_worked, "why": why, "child_came_on": child_came_on, "used_weeks": used_weeks, "asks_note": asks_note, "note_given": note_given, "leave_granted": leave_granted, "paid_first": paid_first, "comes_back": comes_back, "restored": restored, "gone_anyway": gone_anyway, "top_tenth": top_tenth, "grave_injury": grave_injury, "warned": warned, "stayed_out": stayed_out, "has_plan": has_plan, "plan_kept": plan_kept, "benefits_cut": benefits_cut, "hinders": hinders, "punishes": punishes, "lost_pay": lost_pay, "interest": interest, "reduced": reduced, "last_event_on": last_event_on, "willful": willful, "sued_on": sued_on, "secretary_sued": secretary_sued})


def leave_left(
    *,
    week_hours: Optional[Number] = None,
    full_weeks: Optional[Number] = None,
    part_hours: Optional[Number] = None,
    oldest_day: Optional[Date] = None,
    week_days: Optional[Number] = None,
    single_days: Optional[Number] = None,
    year_began: Optional[Date] = None,
) -> Facts:
    """Family leave in weeks, days and hours: what is left of the twelve weeks (United States).

    What people ask, and the names of the answers:
        How many days of family leave do I have left?  ->  leave_hours, leave_used
        How many working days of family leave are left?  ->  leave_days
        When do twelve new weeks begin, if the leave year is not counted backward?  ->  new_weeks_on
        When do I get days of leave back?  ->  days_come_back

    Leave out what is not known; never guess.

    :param week_hours: How many hours does this person work in a normal week (five days of eight hours: 40)? If it changes from week to week: the average of the last 12 months. In hours.
    :param full_weeks: How many whole weeks were taken in the 12 months that count? (Counted backward: the 12 months before the day that you ask about. With the calendar year or another fixed year: since that year began. Forward: since the first leave of that year.) A week that was taken off completely is a whole week, even if a holiday fell into it: Monday to Friday of two weeks in a row are 2.
    :param part_hours: How many hours were taken in the same 12 months beside those whole weeks, as single days or parts of a day (a day of eight hours: 8)? In such weeks holidays and days on which the company was closed do not count. In hours.
    :param oldest_day: If the leave year is counted backward from each day of leave: on what day did the oldest leave in the last 12 months begin?
    :param week_days: On how many days does this person work in a normal week?
    :param single_days: How many whole days were taken in the same 12 months beside the whole weeks? (Holidays and days on which the company was closed do not count. For parts of a day give the hours instead and ask for the hours that are left.)
    :param year_began: If the 12 months are not counted backward: on what day did this leave year begin (January 1, the day of the fixed year, or the first day of the first leave)?

    Not covered:
        Whether the person has a right to the leave at all: the law ca_leave for California
        California's Family Rights Act has the same twelve workweeks; the State's own regulation on counting them was not read
        A closing of the company for a week or more, which does not count at all; airline crews and schools; care for a service member (26 weeks)
        Which of the four ways of counting the 12 months applies: the employer chooses one for everybody, and if it has chosen none, the way that is best for the employee counts (29 CFR § 825.200(b) and (e)). In the first day on which old leave comes back the count is backward from each day; in the first day of twelve new weeks it is a fixed year or forward from the first leave
    """
    return Facts("leave_left", {"week_hours": week_hours, "full_weeks": full_weeks, "part_hours": part_hours, "oldest_day": oldest_day, "week_days": week_days, "single_days": single_days, "year_began": year_began})


def net_capital(
    *,
    risk_weight: Optional[Number] = None,
    exposure: Optional[Money] = None,
    capital: Optional[Money] = None,
) -> Facts:
    """Concentration charge by counterparty (United States).

    What people ask, and the names of the answers:
        What is the concentration charge for this counterparty?  ->  charge, excess
        How much more exposure can we take on without a charge?  ->  exposure_left

    Leave out what is not known; never guess.

    :param risk_weight: What is the credit risk weight of the counterparty, in percent (the weight under the rule, such as 20 or 50, not the probability of default)? In percent.
    :param exposure: What is the current exposure to the counterparty? (The replacement value today of all its positions with the firm together, after the netting agreements and the collateral that the rule accepts.)
    :param capital: What is the firm's tentative net capital? (The net capital before the deductions for market risk and credit risk, not after them.)

    Not covered:
        The other parts of the credit risk deduction, and the portfolio concentration charge in paragraph (c)(3)
        Whether this applies at all: only a broker or dealer that the SEC has approved under paragraph (a), and only for derivatives; how the exposure is netted against collateral
    """
    return Facts("net_capital", {"risk_weight": risk_weight, "exposure": exposure, "capital": capital})


def overtime(
    *,
    control: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    investment: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    opportunity: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    skill: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    permanency: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    hours: Optional[Number] = None,
    regular_rate: Optional[Money] = None,
    overtime_paid: Optional[Money] = None,
    week_from: Optional[Date] = None,
    paid_by_day: Optional[YesNo] = None,
    weekly_guarantee: Optional[Money] = None,
    guarantee_related: Optional[YesNo] = None,
    management: Optional[YesNo] = None,
    directs_two: Optional[YesNo] = None,
    hires: Optional[YesNo] = None,
    annual_pay: Optional[Money] = None,
    office_work: Optional[YesNo] = None,
    duty_kind: Optional[Literal["none of these", "office work with judgment of one's own", "a learned or creative profession", "work on software or systems", "the practice of law or medicine, or teaching at a school", "sales outside the office"]] = None,
) -> Facts:
    """Overtime pay under the Fair Labor Standards Act (United States).

    What people ask, and the names of the answers:
        Am I owed overtime?  ->  pay_overtime, overtime_short, overtime_owed
        How much more must we pay so that the person is exempt?  ->  salary_missing, pay_missing, salary_level, high_level
        Is it legal not to pay overtime here?  ->  pay_overtime
        Is this employee exempt?  ->  exempt, salary_basis

    Leave out what is not known; never guess.

    :param control: Who controls the work: does it point to an employee (the company decides how, when and for what pay) or to a contractor (the worker runs a meaningful part of the business alone)? (Neutral: the facts point both ways, or do not show it.)
    :param investment: Who invested more in the work: the company (employee) or the worker, at a comparable scale (contractor)? Compare what this one worker put in (tools, vehicle, helpers) with what the company put in. (Neutral: about even, or not known.)
    :param opportunity: Who decides whether the worker makes a profit or a loss: the company, by setting pay, hours and customers (employee), or the worker, by their own bids, costs and management (contractor)? (Neutral: the facts point both ways, or do not show it.)
    :param skill: Does the work need special skill and initiative in running a business (contractor), or not (employee)? (Neutral: a skilled trade, but little initiative of the worker's own.)
    :param permanency: Is the relationship long, steady and exclusive (employee) or by the project and for several clients (contractor)? Look at how long it lasted and whether the worker in fact worked for others. (Neutral: the facts point both ways, or do not show it.)
    :param hours: How many hours were worked in that week? (Take this week by itself, never an average over the pay period. Paid holidays, vacation, sick days and meal breaks free of all work are not hours worked; short breaks are, and so is extra work that the employer knew of, even if nobody asked for it.) In hours.
    :param regular_rate: What is the regular rate per hour, without any overtime premium? (By the hour: that rate. By the day or job: the pay for the week divided by all hours worked. Salary: the salary divided by the hours it is meant to cover. Two rates: the average by hours. Commissions, extra pay for a shift and promised bonuses for the week come on top, divided by all hours worked; gifts, bonuses that were never promised, refunded expenses and pay for days off do not.)
    :param overtime_paid: How much was paid for the hours over forty, straight time included? (If a day rate, a commission or a bonus covers those hours, count the regular rate for each of them, and add any premium that was paid.)
    :param week_from: On which day did the week begin? (The salary levels changed on January 1, 2020. Give the first day of the workweek of the employer, not the day of payment.)
    :param paid_by_day: Is the pay worked out by the hour, day or shift, rather than a fixed salary? (A fixed salary with extras on top, such as a commission or pay for extra hours, is a fixed salary.)
    :param weekly_guarantee: What fixed amount is guaranteed for any week in which the person does any work, without board and lodging? ($0 if none. A monthly salary: times 12, divided by 52. A salary that is cut when there is less work or the work is not good enough is not guaranteed; one that is cut only for whole days taken off for private reasons is.)
    :param guarantee_related: Is that guarantee close to what the person usually earns in a normal week?
    :param management: Is managing the business or a recognized department the person's main duty: the most important one, even if other work takes more hours? (For example planning and directing the work of others, hiring, training, setting hours and pay.)
    :param directs_two: Does the person regularly direct the work of at least two others? (Two full-time workers, or part-timers who together make up two.)
    :param hires: Can the person hire or fire, or does their recommendation on hiring, firing, promotion or another change of somebody's position carry particular weight?
    :param annual_pay: What is the person's total pay for the year (any 52 weeks that the employer chose in advance, otherwise the calendar year), with commissions and promised bonuses, but without discretionary bonuses, board, lodging and benefits? (Employed for part of the year: what the pay comes to over 52 weeks. A payment that makes up the difference within a month after the year counts.)
    :param office_work: Does the main duty include office or other non-manual work? (Not for production, maintenance, construction and similar work with the hands, however well paid, unless the person manages.)
    :param duty_kind: What is the person's main duty, if it is not managing? Office work with judgment of one's own: work on policy or on running the business or that of its customers (finance, HR, marketing, purchasing, legal compliance), with real decisions on matters that count; not clerical work, not producing or selling what the company sells. A learned profession needs a specialized degree (engineer, accountant with CPA, registered nurse, scientist); a creative one invention or talent. Work on software or systems: analysis, design, programming, testing of programs; not help desk, repair or data entry. Sales outside the office: regularly at the customer's place, not by phone. A title alone decides nothing.

    Not covered:
        Cases in which the court did not say which way each factor pointed (Robicheaux, McLaughlin, Carrell, Cromwell, Thibault) are not used as bounds
        Other tests: the Department of Labor's rules, state law such as California's ABC test, and tax law
        The weight a court gave to a factor: several of these courts gave the investments little weight
        Other laws: this is the test under the Fair Labor Standards Act, not for taxes, unemployment insurance or state law
        Facts beyond the five factors: the court calls them neither exhaustive nor mechanical, so a court can still see it differently
        The rule of 2024, which put $844 a week and $132,964 a year in the regulation from July 1, 2024 until a court set it aside on November 15, 2024: this file counts $684 and $107,432 for that time too, as the Department of Labor does; whether somebody paid less can still claim overtime for those weeks is not settled here
        The many exemptions for particular trades, such as drivers, seasonal businesses and commissioned sales staff in shops: no here means that none of the exemptions for executive, administrative, professional, computer and outside sales work and none for high pay is met. If it is established that another exemption applies, give exempt as a fact
        State overtime law, which may give more; what counts as hours worked; how the regular rate is worked out; time limits for claims
        Whether the law covers this work at all: the worker or the business must be engaged in interstate commerce (for a business, usually sales of at least $500,000 a year)
        The lower salary levels in Puerto Rico and other territories; bonuses that make up to ten percent of the salary; working owners of at least 20 percent; under the $107,432 test a person who regularly does only one of the exempt duties, but not as the main duty
        Pay by the project (a fee), which can take the place of a salary for administrative, professional and computer work; software workers paid by the day or the shift: the exemption at $27.63 is for pay by the hour
    """
    return Facts("overtime", {"control": control, "investment": investment, "opportunity": opportunity, "skill": skill, "permanency": permanency, "hours": hours, "regular_rate": regular_rate, "overtime_paid": overtime_paid, "week_from": week_from, "paid_by_day": paid_by_day, "weekly_guarantee": weekly_guarantee, "guarantee_related": guarantee_related, "management": management, "directs_two": directs_two, "hires": hires, "annual_pay": annual_pay, "office_work": office_work, "duty_kind": duty_kind})


def accredited(
    *,
    is_person: Optional[YesNo] = None,
    income_last: Optional[Money] = None,
    income_before: Optional[Money] = None,
    joint_last: Optional[Money] = None,
    joint_before: Optional[Money] = None,
    income_expected: Optional[YesNo] = None,
    assets: Optional[Money] = None,
    debts: Optional[Money] = None,
    home_value: Optional[Money] = None,
    home_debt: Optional[Money] = None,
    home_debt_before: Optional[Money] = None,
    home_debt_to_buy: Optional[YesNo] = None,
    insider: Optional[YesNo] = None,
    licensed: Optional[YesNo] = None,
    fund_employee: Optional[YesNo] = None,
    entity_kind: Optional[Literal["a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund", "a corporation, a partnership, a limited liability company or a charity", "a trust", "another kind of entity"]] = None,
    entity_assets: Optional[Money] = None,
    entity_investments: Optional[Money] = None,
    formed_to_invest: Optional[YesNo] = None,
    owners_accredited: Optional[YesNo] = None,
    trust_directed: Optional[YesNo] = None,
    believed: Optional[YesNo] = None,
) -> Facts:
    """Accredited investors under Regulation D (United States).

    What people ask, and the names of the answers:
        Am I an accredited investor?  ->  accredited
        How is my net worth counted, and does my house count?  ->  net_worth, home_debt_above, home_debt_new
        How much net worth is missing? (The net worth must be above the line, by a cent at least.)  ->  worth_missing, net_worth
        May we treat this investor as accredited?  ->  counts_as_accredited, accredited

    Leave out what is not known; never guess.

    :param is_person: Is the investor a person (and not a company, a fund or a trust)?
    :param income_last: What did the investor alone earn in the last full year before the investment?
    :param income_before: What did the investor alone earn in the year before that?
    :param joint_last: What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner)
    :param joint_before: What did the two earn together in the year before that?
    :param income_expected: Can the investor reasonably expect to reach that level of income again this year?
    :param assets: What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.)
    :param debts: What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added)
    :param home_value: What is the home worth that the investor lives in? ($0 if they own none)
    :param home_debt: How much debt is secured by the home today (mortgage, home equity loan)?
    :param home_debt_before: How much debt was secured by the home 60 days before the investment?
    :param home_debt_to_buy: If that debt went up in the last 60 days, was it to buy the home?
    :param insider: Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.)
    :param licensed: Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.)
    :param fund_employee: Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)?
    :param entity_kind: What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.)
    :param entity_assets: What are the total assets of the entity?
    :param entity_investments: How much does the entity own in investments?
    :param formed_to_invest: Was the entity set up in order to buy these very securities?
    :param owners_accredited: Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.)
    :param trust_directed: Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust?
    :param believed: Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)?

    Not covered:
        Purchases before December 8, 2020: the amounts were the same, but people with a professional licence, spousal equivalents, family offices and some entities did not count yet (85 FR 64234)
        Rights to buy that were held on July 20, 2010, which keep an older way of counting net worth
        Benefit plans, Indian tribes, rural business investment companies, family offices and their clients, and some other entities that § 230.501(a) also lists
        What a reasonable belief takes, and the proof of status that Rule 506(c) asks for (see private_round)
        Whether crypto assets, retirement accounts, options or unvested shares count as assets, and at what value; the rule does not say
    """
    return Facts("accredited", {"is_person": is_person, "income_last": income_last, "income_before": income_before, "joint_last": joint_last, "joint_before": joint_before, "income_expected": income_expected, "assets": assets, "debts": debts, "home_value": home_value, "home_debt": home_debt, "home_debt_before": home_debt_before, "home_debt_to_buy": home_debt_to_buy, "insider": insider, "licensed": licensed, "fund_employee": fund_employee, "entity_kind": entity_kind, "entity_assets": entity_assets, "entity_investments": entity_investments, "formed_to_invest": formed_to_invest, "owners_accredited": owners_accredited, "trust_directed": trust_directed, "believed": believed})


def bad_actor(
    *,
    role: Optional[Literal["the company itself, or a predecessor or an affiliated company", "a director, an executive officer, a general partner or a managing member", "another officer who takes part in the offering", "a shareholder", "a promoter", "the manager of an investment fund that sells, or one of its people", "somebody paid to find investors, or one of their people", "none of these"]] = None,
    voting_power: Optional[Number] = None,
    event: Optional[Literal["a conviction about securities, a false filing with the SEC or the business of a securities professional", "a court order that forbids conduct about securities", "an order of a state or federal regulator that bars the person", "a final order of a regulator for fraud or deception", "an SEC order that suspends, limits or bars a broker or an adviser", "an SEC order to cease and desist from fraud or from unregistered sales", "a suspension or expulsion from a securities exchange or a self-regulatory body", "a stop order against a registration statement or a Regulation A offering", "a false representation order of the Postal Service", "none of these"]] = None,
    event_on: Optional[Date] = None,
    in_force: Optional[YesNo] = None,
    sold_on: Optional[Date] = None,
    excused: Optional[YesNo] = None,
    could_not_know: Optional[YesNo] = None,
    told_buyers: Optional[YesNo] = None,
) -> Facts:
    """Bad actor disqualification in private rounds (United States).

    What people ask, and the names of the answers:
        Does somebody's past stop us from raising money under Rule 506?  ->  disqualified, covered, triggering
        Is this shareholder a problem for our round?  ->  covered, disqualified
        Until when does this event count? (A bar, a suspension or an expulsion counts as long as it is in force.)  ->  event_counts_until
        Do we have to tell investors about something that happened before 2013?  ->  tell_old_events

    Leave out what is not known; never guess.

    :param role: What is this person's part in the round? (Say that it is a shareholder only if no other part fits. An affiliated company counts only if it issues securities too. A promoter is somebody who took the lead in founding the company. The people of a fund manager or of a paid finder are their directors, executive officers, general partners, managing members and officers who take part in the offering. Ordinary employees and advisers: none of these.)
    :param voting_power: What percentage of the votes in the company does this person hold, also through others? (Go by votes and not by the number of shares.) In percent.
    :param event: Which of these has happened to this person? (Convictions and court orders count only if they are about buying or selling securities, false filings with the SEC, or the business of a broker, dealer, adviser or paid finder. Regulators are the State authorities for securities, banks and insurance, the federal banking agencies, the CFTC and the credit union agency. A cease-and-desist order counts only for intentional fraud or unregistered sales. Charges, investigations, private lawsuits and other crimes: none of these. If several fit, ask about each one.)
    :param event_on: On which date was the conviction or the order entered? (Not the day of the acts or of the charge.)
    :param in_force: Does that order, bar or suspension still bind the person on the day of the sale?
    :param sold_on: On which date are the securities sold? (With several closings: ask about each one.)
    :param excused: Has the SEC waived the disqualification, or has the court or regulator advised in writing that its order should not disqualify?
    :param could_not_know: Did the company ask everybody concerned, and still not know and have no way to know?
    :param told_buyers: Did each buyer get a written description of that event a reasonable time before buying?

    Not covered:
        Not telling buyers about an old event, which can itself cost the exemption unless the company did not know of the event and could not have known
        Whether an order of the Postal Service that has ended still counts: the rule says is subject to, and this file asks for an order in force
        Convictions and orders outside the United States, which the rule does not name; and investigations that have not led to an order
        Proceedings that are still pending, such as an open investigation about a stop order or a temporary restraining order for the Postal Service
        The connection to securities, filings or securities professionals that each conviction or order must have in detail
        Events at an affiliated company from before it became affiliated, and the parallel lists for Regulation A and Regulation Crowdfunding
    """
    return Facts("bad_actor", {"role": role, "voting_power": voting_power, "event": event, "event_on": event_on, "in_force": in_force, "sold_on": sold_on, "excused": excused, "could_not_know": could_not_know, "told_buyers": told_buyers})


def owner_reports(
    *,
    formed_abroad: Optional[YesNo] = None,
    registered: Optional[YesNo] = None,
    known_on: Optional[Date] = None,
    staff: Optional[Number] = None,
    us_office: Optional[YesNo] = None,
    us_receipts: Optional[Money] = None,
    other_exemption: Optional[YesNo] = None,
    today: Optional[Date] = None,
    report_filed: Optional[YesNo] = None,
    report_filed_on: Optional[Date] = None,
    owner_us: Optional[YesNo] = None,
    owner_share: Optional[Number] = None,
    owner_control: Optional[YesNo] = None,
) -> Facts:
    """Reports of beneficial owners to FinCEN (United States).

    What people ask, and the names of the answers:
        Do we have to file a beneficial ownership report?  ->  reporting, file_report
        By when?  ->  report_due
        Who has to be named?  ->  owner_named, beneficial_owner

    Leave out what is not known; never guess.

    :param formed_abroad: Under which law was the company formed: that of a foreign country, or of a State such as Delaware?
    :param registered: Has it registered to do business in a State, a U.S. territory or on tribal land by filing a document with the secretary of state or a similar office? (Customers, a bank account or a tax number there are not a registration.)
    :param known_on: On which date did the company get notice that it was registered, or the State first publish it (the earlier of the two)?
    :param staff: How many full-time employees does the company itself have in the United States? (At least 30 hours a week on average; leave out contractors and the staff of affiliated companies.)
    :param us_office: Does it regularly do business at an office in the United States that it owns or rents and that is its own (not a mailbox, and not the place of an unrelated company)?
    :param us_receipts: What U.S. gross receipts did its federal tax return for the last year show? ($0 if it filed none; with a consolidated return, the amount for the whole group)
    :param other_exemption: Is it one of these: a company that reports to the SEC or is registered with it (broker-dealer, exchange, clearing agency, investment company or adviser); a venture capital fund adviser that files Form ADV; a bank, a credit union or a holding company of banks; a money services business registered with FinCEN; an insurance company, or a licensed insurance agency with a U.S. office; a firm registered with the CFTC; an accounting firm registered with the PCAOB; a public utility; a government body; a tax-exempt body; or a company whose ownership interests are all owned or controlled by one of these (not by a money services business) or by a large operating company (more than 20 full-time U.S. staff, a U.S. office and over $5,000,000 of U.S. receipts)? (A foreign investment fund run by a bank, broker or adviser: say no, it still has to report.)
    :param today: What is the date today?
    :param report_filed: Has the company filed its first report?
    :param report_filed_on: On which date?
    :param owner_us: About one owner (a person, also behind other companies): is this owner a U.S. citizen or a U.S. resident for tax purposes, for example with a green card?
    :param owner_share: What percentage of the ownership interests does this owner own or control, directly or through others? (With shares: the larger of the share of the votes and the share of the value. Count the owner's options, warrants, SAFEs and convertible notes as exercised. Leave out what is held only on behalf of somebody else, a right to inherit, and plain loans.) In percent.
    :param owner_control: Does this owner exercise substantial control: as a senior officer (president, chief executive, financial or operating officer, general counsel or the like), with the power to appoint or remove one or most of the board, or with substantial influence on important decisions (budget, large contracts, financing, sale, line of business)? (Not somebody who is only an employee below that level or only a lender.)

    Not covered:
        Companies that registered shortly before March 26, 2025 and got notice of it later: the split of the rule goes by the day on which a company becomes a reporting company, and this file by the day of the notice
        Updates and corrections, each within 30 days, and the content of the reports
        Companies that lose an exemption, and those that qualify for one later
        Foreign investment funds run by a bank, broker or adviser: they report, but only the person who has the most control and is not a United States person, whatever the shares of the investors are
        A few rare exemptions (financial market utilities, bodies that only assist a tax-exempt body, inactive companies), and who counts as an owner through trusts, funds, options and family
        Company applicants: the persons who made the registration
        State laws of the same kind, such as the one of New York for limited liability companies; penalties; and the statute itself (31 U.S.C. § 5336), which still speaks of domestic companies that this rule leaves out
    """
    return Facts("owner_reports", {"formed_abroad": formed_abroad, "registered": registered, "known_on": known_on, "staff": staff, "us_office": us_office, "us_receipts": us_receipts, "other_exemption": other_exemption, "today": today, "report_filed": report_filed, "report_filed_on": report_filed_on, "owner_us": owner_us, "owner_share": owner_share, "owner_control": owner_control})


def foreign_investor(
    *,
    foreign: Optional[YesNo] = None,
    excepted: Optional[YesNo] = None,
    us_run_fund: Optional[YesNo] = None,
    government_share: Optional[Number] = None,
    excepted_state: Optional[YesNo] = None,
    makes_critical: Optional[YesNo] = None,
    infrastructure: Optional[YesNo] = None,
    sensitive_data: Optional[YesNo] = None,
    license_needed: Optional[YesNo] = None,
    exception_fits: Optional[YesNo] = None,
    voting_share: Optional[Number] = None,
    control: Optional[YesNo] = None,
    gets_information: Optional[YesNo] = None,
    board_right: Optional[YesNo] = None,
    takes_part: Optional[YesNo] = None,
    closing_on: Optional[Date] = None,
    submitted: Optional[YesNo] = None,
    submitted_on: Optional[Date] = None,
    cfius_done: Optional[YesNo] = None,
) -> Facts:
    """Foreign investors: when a filing with CFIUS is mandatory (United States).

    What people ask, and the names of the answers:
        Our new investor is foreign. Do we have to file with CFIUS?  ->  mandatory, state_backed, critical_tech
        Can CFIUS look at our round at all?  ->  covered, covered_investment, tid
        When must we file?  ->  last_day, file

    Leave out what is not known; never guess.

    :param foreign: Is the investor a foreign person: somebody who is not a U.S. citizen (also with a green card), a foreign government, a company or fund formed abroad and run or mainly traded from abroad (unless U.S. citizens own most of it in the end), or any entity that one of these controls (also a fund whose general partner is foreign)?
    :param excepted: Does the investor meet every condition for an excepted investor from Australia, Canada, New Zealand or the United Kingdom? (A person: a citizen of one of them and of no other foreign country. A company, with each of its parents: formed and run there or in the United States, at least 75 percent of its board and every holder of 10 percent or more from there or from the United States, at least 80 percent of it (listed there or in the United States: more than half) owned from there or from the United States, and no penalty or finding by CFIUS, the sanctions office or the export authorities in the last five years.)
    :param us_run_fund: Is the investor a fund that is managed only by a general partner who is not a foreign person, and do its foreign limited partners have no control over its decisions (also not through an advisory board, or by choosing, dismissing or paying the general partner) and no access to material nonpublic technical information?
    :param government_share: What percentage of the votes in the investor (for a fund: of its general partner, not of the limited partners) does a single foreign government hold, with its regional governments? (Its share in a parent of the investor counts in full, as if the parent held all of the investor.) In percent.
    :param excepted_state: Is it the government of an excepted foreign state: Australia, Canada, New Zealand or the United Kingdom?
    :param makes_critical: Does the company produce, design, test, manufacture or develop a critical technology: something on the munitions list; something on the Commerce Control List because of national security, missiles, chemical, biological or nuclear weapons, regional stability or surreptitious listening (this can include encryption software); listed nuclear equipment; select agents and toxins; or an emerging technology controlled for export? (Being able to make it is enough. Only buying it or building it into something else is not.)
    :param infrastructure: Does the company perform a function listed in appendix A for critical infrastructure (for example, run an internet exchange point or a data center on a military base)? (Selling ordinary off-the-shelf parts or software for it does not count.)
    :param sensitive_data: Does the company keep or collect, itself or through others, sensitive personal data of U.S. citizens: genetic test results, however few; or data on financial distress, credit reports, insurance applications, health, private messages, location, biometrics, government ID cards or security clearances, if it has them on more than one million people within 12 months, aims at that as part of its main product, or serves U.S. security agencies, the military or their staff? (Not data on its own employees or from public records.)
    :param license_needed: Would a U.S. license or other authorization be needed to export that technology to the country of the investor (its main place of business, or a person's nationality), or to that of somebody who holds 25 percent or more of the votes in it (for a fund: in its general partner)? Answer as if there were no license exceptions.
    :param exception_fits: Is every such technology and person eligible for one of these license exceptions: 15 CFR 740.13 (public software and technology), 740.17(b) (encryption) or 740.20(c)(1) (allied countries)?
    :param voting_share: What percentage of the votes in the company will the investor hold after the deal, directly and indirectly, with what it held before? In percent.
    :param control: Will the investor get control, that is, the power to decide important matters of the company, alone or with others who act with it (a veto over the budget, large contracts, new business or senior officers can be enough)? (The usual protections of a minority do not count: a veto over selling the whole company or bankruptcy, a right to keep its share in new rounds, no change to its class of stock.)
    :param gets_information: Will the investor have access to material nonpublic technical information of the company: know-how needed to design, make or test the critical technology, or about how the infrastructure is built, run or secured? (Financial information does not count.)
    :param board_right: Will the investor get a seat on the board or a similar body, an observer there, or the right to nominate somebody?
    :param takes_part: Will the investor be involved, other than by voting shares, in decisions about the sensitive data, the critical technology or the infrastructure?
    :param closing_on: On which date does the investment close?
    :param submitted: Have the parties submitted a declaration or a notice to CFIUS?
    :param submitted_on: On which date?
    :param cfius_done: Has CFIUS told the parties in writing that it has concluded all action, or that it cannot complete action on the declaration?

    Not covered:
        Investments among companies that already belong together, and a new wait of 30 days after a filing is rejected or withdrawn (31 CFR § 800.401(i))
        Funds and other buyers that U.S. nationals alone control in the end, which the rule for critical technologies also frees
        Who is a foreign person, what control is, and which technology is critical: each has long definitions, and the export classification of the product decides most cases
        The rules on filling in the 25 percent and 49 percent through chains of parents, and on groups of foreign persons who act together
        Changes of rights in an existing investment, and deals made to get around the rules, which also count
        Voluntary filings and their benefit, the fee for a notice, what CFIUS may order, and fines
        Facility clearances and air carriers; real estate (31 CFR part 802); and the separate rules on investments by U.S. persons abroad
        Two examples in the text of the rule, (j)(1) and (2), still speak of a list of industries in an appendix that the rule itself no longer uses; this file follows the rule
    """
    return Facts("foreign_investor", {"foreign": foreign, "excepted": excepted, "us_run_fund": us_run_fund, "government_share": government_share, "excepted_state": excepted_state, "makes_critical": makes_critical, "infrastructure": infrastructure, "sensitive_data": sensitive_data, "license_needed": license_needed, "exception_fits": exception_fits, "voting_share": voting_share, "control": control, "gets_information": gets_information, "board_right": board_right, "takes_part": takes_part, "closing_on": closing_on, "submitted": submitted, "submitted_on": submitted_on, "cfius_done": cfius_done})


def crowdfunding(
    *,
    is_person: Optional[YesNo] = None,
    income_last: Optional[Money] = None,
    income_before: Optional[Money] = None,
    joint_last: Optional[Money] = None,
    joint_before: Optional[Money] = None,
    income_expected: Optional[YesNo] = None,
    assets: Optional[Money] = None,
    debts: Optional[Money] = None,
    home_value: Optional[Money] = None,
    home_debt: Optional[Money] = None,
    home_debt_before: Optional[Money] = None,
    home_debt_to_buy: Optional[YesNo] = None,
    insider: Optional[YesNo] = None,
    licensed: Optional[YesNo] = None,
    fund_employee: Optional[YesNo] = None,
    entity_kind: Optional[Literal["a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund", "a corporation, a partnership, a limited liability company or a charity", "a trust", "another kind of entity"]] = None,
    entity_assets: Optional[Money] = None,
    entity_investments: Optional[Money] = None,
    formed_to_invest: Optional[YesNo] = None,
    owners_accredited: Optional[YesNo] = None,
    trust_directed: Optional[YesNo] = None,
    believed: Optional[YesNo] = None,
    cf_day: Optional[Date] = None,
    cf_sold: Optional[Money] = None,
    us_company: Optional[YesNo] = None,
    cf_reports_to_sec: Optional[YesNo] = None,
    cf_is_fund: Optional[YesNo] = None,
    cf_disqualified: Optional[YesNo] = None,
    cf_late_reports: Optional[YesNo] = None,
    cf_no_plan: Optional[YesNo] = None,
    on_platform: Optional[YesNo] = None,
    cf_disclosed: Optional[YesNo] = None,
    target: Optional[Money] = None,
    first_cf: Optional[YesNo] = None,
    cf_bought: Optional[Money] = None,
    cf_income: Optional[Money] = None,
    ad_names_terms: Optional[YesNo] = None,
    ad_minimal: Optional[YesNo] = None,
    ad_on_platform: Optional[YesNo] = None,
    year_end: Optional[Date] = None,
    cf_today: Optional[Date] = None,
    report_filed: Optional[YesNo] = None,
    reports_filed: Optional[Number] = None,
    cf_holders: Optional[Number] = None,
    cf_assets: Optional[Money] = None,
    cf_bought_back: Optional[YesNo] = None,
    issued_on: Optional[Date] = None,
    resold_on: Optional[Date] = None,
    resale_to: Optional[Literal["the company", "an accredited investor", "a family member, a trust of the investor or of family, or somebody after a death or divorce", "a buyer in a registered offering", "somebody else"]] = None,
) -> Facts:
    """Regulation Crowdfunding (United States).

    What people ask, and the names of the answers:
        How much can I raise by crowdfunding?  ->  exempt_cf, cf_company_fits, cf_cap
        How much can I invest in crowdfunding offerings?  ->  cf_limit, stay_in_limit
        How much more can the company raise, and how much more can this investor buy?  ->  cf_company_left, cf_investor_left
        Do I need an audit to crowdfund?  ->  audit_needed, review_needed
        Can we post about our crowdfunding round on X?  ->  ad_allowed
        Do we have to report every year afterwards, and until when?  ->  yearly_report, report_due, reports_end
        Can I sell my crowdfunding shares, and from when to anybody?  ->  may_resell, cf_free_from

    Leave out what is not known; never guess.

    :param is_person: Is the investor a person (and not a company, a fund or a trust)?
    :param income_last: What did the investor alone earn in the last full year before the investment?
    :param income_before: What did the investor alone earn in the year before that?
    :param joint_last: What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner)
    :param joint_before: What did the two earn together in the year before that?
    :param income_expected: Can the investor reasonably expect to reach that level of income again this year?
    :param assets: What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.)
    :param debts: What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added)
    :param home_value: What is the home worth that the investor lives in? ($0 if they own none)
    :param home_debt: How much debt is secured by the home today (mortgage, home equity loan)?
    :param home_debt_before: How much debt was secured by the home 60 days before the investment?
    :param home_debt_to_buy: If that debt went up in the last 60 days, was it to buy the home?
    :param insider: Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.)
    :param licensed: Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.)
    :param fund_employee: Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)?
    :param entity_kind: What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.)
    :param entity_assets: What are the total assets of the entity?
    :param entity_investments: How much does the entity own in investments?
    :param formed_to_invest: Was the entity set up in order to buy these very securities?
    :param owners_accredited: Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.)
    :param trust_directed: Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust?
    :param believed: Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)?
    :param cf_day: On which day is the offering made, or does the investor buy? (the limits changed on March 15, 2021 and September 20, 2022)
    :param cf_sold: How much has the company sold under Regulation Crowdfunding in the last 12 months, this offering included? (Add what predecessors and companies under the same control sold in this way; leave out money raised in other ways, such as under Regulation D. To learn how much can still be raised, give only what is sold so far.) (Total within any 365 days in a row, which can touch 2 calendar years.)
    :param us_company: Is the company organized under the laws of a State, a territory or the District of Columbia?
    :param cf_reports_to_sec: Does the company have to file reports with the SEC under the Exchange Act, like a listed company? (Yearly reports under Regulation Crowdfunding or Regulation A are not meant.)
    :param cf_is_fund: Is the company an investment company or a fund (its business is holding securities), or is it none only through an exception in section 3(b) or 3(c) of the Investment Company Act, such as private funds and many businesses that buy loans or mortgages?
    :param cf_disqualified: Is the company, a director, officer, general partner or managing member, a holder of 20 percent of the votes, a promoter or a paid finder disqualified for a past securities conviction or order (see bad_actor)?
    :param cf_late_reports: Did the company sell under Regulation Crowdfunding before, and is a yearly report that was due in the last two years still missing? (A report that was filed late is no longer missing.)
    :param cf_no_plan: Is the company without a specific plan, or does it only plan to merge with some company not yet named?
    :param on_platform: Does the offering run only on one SEC-registered funding portal or broker-dealer platform?
    :param cf_disclosed: Did the company file Form C and give investors what it must contain?
    :param target: How much does the company offer (the highest amount that it will accept, if that is more than the target), plus what was sold under Regulation Crowdfunding in the 12 months before, by companies under the same control too?
    :param first_cf: Is this the first offering under Regulation Crowdfunding of the company, its predecessors and all companies under the same control?
    :param cf_bought: How much has this investor bought in all Regulation Crowdfunding offerings in the last 12 months, this purchase included? (To learn how much more the investor can buy, give only what is bought so far.) (If the income or net worth is counted together with a spouse: what both bought.) (Total within any 365 days in a row, which can touch 2 calendar years.)
    :param cf_income: What is the investor's annual income (alone, or with a spouse if they invest within one common limit)?
    :param ad_names_terms: Does the post or ad mention any term: the amount, the kind of security, the price, the closing date, the use of the money, or the progress? (Saying only that the company raises money on the platform names none.)
    :param ad_minimal: Is the message limited to: that the offering exists, the name of and a link to the platform, the terms, and the company's name, address, phone, website, an email address and a brief description of its business? (Praise, customer quotes, results or forecasts are more than that.)
    :param ad_on_platform: Is it posted in the platform's own channels, by somebody who says that they speak for the company?
    :param year_end: On which day did the company's last fiscal year end?
    :param cf_today: What is the date today?
    :param report_filed: Has the company filed Form C-AR for that year and posted it on its site?
    :param reports_filed: How many annual reports has the company filed since it last sold under this exemption?
    :param cf_holders: How many holders of record does the company have?
    :param cf_assets: What are the company's total assets?
    :param cf_bought_back: Have all the securities sold in crowdfunding been bought back, by the company or somebody else, or paid off in full?
    :param issued_on: On which date were the securities issued to the investor?
    :param resold_on: On which date does the investor want to sell or give them on?
    :param resale_to: Who gets the securities? (Family: children, grandchildren, parents, grandparents, spouse or partner living together, brothers and sisters, step and adoptive relations and in-laws; not cousins, uncles or friends. Take the last option only if no other fits.)

    Not covered:
        Purchases before December 8, 2020: the amounts were the same, but people with a professional licence, spousal equivalents, family offices and some entities did not count yet (85 FR 64234)
        Rights to buy that were held on July 20, 2010, which keep an older way of counting net worth
        Benefit plans, Indian tribes, rural business investment companies, family offices and their clients, and some other entities that § 230.501(a) also lists
        What a reasonable belief takes, and the proof of status that Rule 506(c) asks for (see private_round)
        Whether crypto assets, retirement accounts, options or unvested shares count as assets, and at what value; the rule does not say
        The relief of the pandemic: from May 4, 2020 to August 28, 2022 statements that the chief executive certified were enough up to $250,000, at first only for offerings on a fast schedule; and the wording of the rule on advertising before March 15, 2021, which named fewer terms
        Small slips that do not cost the exemption when the company tried in good faith to follow the rules (§ 227.502)
        The full content of Form C, the duties of the platform, updates on progress, and asking for interest before filing (§ 227.206)
        Crowdfunding vehicles, and shares held through them
        The efforts of the platform on which the company may rely when it checks the limit of an investor
        Liquidation, which also ends the yearly reports; and the use of reviewed or audited statements that already exist, which must then be given instead
        Whether another round at the same time counts as one offering (see two_rounds)
    """
    return Facts("crowdfunding", {"is_person": is_person, "income_last": income_last, "income_before": income_before, "joint_last": joint_last, "joint_before": joint_before, "income_expected": income_expected, "assets": assets, "debts": debts, "home_value": home_value, "home_debt": home_debt, "home_debt_before": home_debt_before, "home_debt_to_buy": home_debt_to_buy, "insider": insider, "licensed": licensed, "fund_employee": fund_employee, "entity_kind": entity_kind, "entity_assets": entity_assets, "entity_investments": entity_investments, "formed_to_invest": formed_to_invest, "owners_accredited": owners_accredited, "trust_directed": trust_directed, "believed": believed, "cf_day": cf_day, "cf_sold": cf_sold, "us_company": us_company, "cf_reports_to_sec": cf_reports_to_sec, "cf_is_fund": cf_is_fund, "cf_disqualified": cf_disqualified, "cf_late_reports": cf_late_reports, "cf_no_plan": cf_no_plan, "on_platform": on_platform, "cf_disclosed": cf_disclosed, "target": target, "first_cf": first_cf, "cf_bought": cf_bought, "cf_income": cf_income, "ad_names_terms": ad_names_terms, "ad_minimal": ad_minimal, "ad_on_platform": ad_on_platform, "year_end": year_end, "cf_today": cf_today, "report_filed": report_filed, "reports_filed": reports_filed, "cf_holders": cf_holders, "cf_assets": cf_assets, "cf_bought_back": cf_bought_back, "issued_on": issued_on, "resold_on": resold_on, "resale_to": resale_to})


def form_d(
    *,
    uses_reg_d: Optional[YesNo] = None,
    first_sale: Optional[Date] = None,
    due_day_holiday: Optional[YesNo] = None,
    today: Optional[Date] = None,
    form_filed: Optional[YesNo] = None,
    form_filed_on: Optional[Date] = None,
    still_selling: Optional[YesNo] = None,
    last_notice_on: Optional[Date] = None,
    amended: Optional[YesNo] = None,
    mistake: Optional[YesNo] = None,
    amount_filed: Optional[Money] = None,
    amount_now: Optional[Money] = None,
    other_change: Optional[YesNo] = None,
    enjoined: Optional[YesNo] = None,
    sec_relief: Optional[YesNo] = None,
) -> Facts:
    """Form D: the notice after a private round (United States).

    What people ask, and the names of the answers:
        Do I have to file Form D, and by when?  ->  file_form_d, form_due
        Do I have to file Form D again?  ->  renew_form_d, next_year_due, amend_form_d
        I filed Form D late. Is my exemption gone?  ->  barred_for_filing

    Leave out what is not known; never guess.

    :param uses_reg_d: Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.)
    :param first_sale: On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)?
    :param due_day_holiday: Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday?
    :param today: What is the date today?
    :param form_filed: Has the company filed Form D for this round?
    :param form_filed_on: On which date was it filed?
    :param still_selling: Is the company still selling in the same offering?
    :param last_notice_on: On which date was the last Form D or amendment for this offering filed?
    :param amended: Has an amendment been filed since the change?
    :param mistake: Is there a material mistake in the Form D that was filed?
    :param amount_filed: What total offering amount does the last filing give?
    :param amount_now: What is the total offering amount now?
    :param other_change: Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent.
    :param enjoined: Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D?
    :param sec_relief: Has the SEC decided, for good cause, that the exemption need not be denied?

    Not covered:
        State notice filings and fees (blue sky filings), which most states ask for after a Rule 506 round, often within 15 days as well
        Two or more days in a row on which the SEC is closed, and filing under a hardship exemption
        Fines and other action by the SEC for not filing, which do not depend on losing the exemption
    """
    return Facts("form_d", {"uses_reg_d": uses_reg_d, "first_sale": first_sale, "due_day_holiday": due_day_holiday, "today": today, "form_filed": form_filed, "form_filed_on": form_filed_on, "still_selling": still_selling, "last_notice_on": last_notice_on, "amended": amended, "mistake": mistake, "amount_filed": amount_filed, "amount_now": amount_now, "other_change": other_change, "enjoined": enjoined, "sec_relief": sec_relief})


def fund_adviser(
    *,
    venture_strategy: Optional[YesNo] = None,
    commitments: Optional[Money] = None,
    other_assets: Optional[Money] = None,
    borrowed: Optional[Money] = None,
    borrowed_days: Optional[Number] = None,
    redeemable: Optional[YesNo] = None,
    fund_registered: Optional[YesNo] = None,
    all_venture: Optional[YesNo] = None,
    only_private_funds: Optional[YesNo] = None,
    fund_assets: Optional[Money] = None,
    us_office: Optional[YesNo] = None,
) -> Facts:
    """Venture capital funds and the registration of their advisers (United States).

    What people ask, and the names of the answers:
        Is my fund a venture capital fund for the SEC?  ->  is_vc_fund, basket, leverage_room
        Do I have to register as an investment adviser with the SEC?  ->  adviser_exempt, must_report
        How many secondaries or tokens can a venture fund buy, and how many more?  ->  basket, basket_left
        How much more can the fund borrow?  ->  borrowing_left, leverage_room

    Leave out what is not known; never guess.

    :param venture_strategy: Does the fund tell investors that it pursues a venture capital strategy? (If it is established, for example by counsel, that the fund is a venture capital fund under this rule, give is_vc_fund as a fact and leave out the other facts about the fund itself.)
    :param commitments: How much capital had the investors paid in and still promised to the fund in all right after that purchase? (The rule looks at the moment of each purchase: what investors signed at a later closing does not count yet. With a list of closings, add up those until the day of the purchase.)
    :param other_assets: Right after its latest purchase of that kind, how much did the fund hold in anything other than shares got directly from private companies (convertible notes included, and what it got in exchange for such shares) and short-term cash: shares bought from other holders, tokens, stock of listed or reporting companies, plain loans, stakes in other funds? (At cost or at fair value, always the same way. Cash, money market funds and Treasuries of at most 60 days are short-term; longer ones count here.)
    :param borrowed: How much does the fund borrow, owe or guarantee in all, guarantees for its portfolio companies included?
    :param borrowed_days: For how many days does that borrowing run, without renewal? (leave out guarantees for its portfolio companies up to the value of its stake) In days.
    :param redeemable: Can investors ordinarily withdraw or redeem (as in a hedge fund)?
    :param fund_registered: Is the fund registered under the Investment Company Act, or has it chosen to be a business development company?
    :param all_venture: Is every client of the manager a venture capital fund in this sense?
    :param only_private_funds: Does the manager advise only private funds (and no separate accounts for individuals or companies)? (A vehicle for a single deal that relies on section 3(c)(1) or 3(c)(7) is a private fund. With a main office abroad: look only at clients in the United States and at what is managed from there.)
    :param fund_assets: What are the regulatory assets under management of all its private funds together (value of the holdings plus uncalled commitments, without taking off debts)? (With a main office abroad: only what is managed from a place in the United States.)
    :param us_office: Is the manager's main office in the United States?

    Not covered:
        What makes a company a qualifying portfolio company: no reporting or foreign listing, no borrowing to pay the fund out, and not itself a fund
        Which holdings are qualifying in detail; whether a SAFE or a token is an equity security depends on its terms
        State registration of advisers and the exemptions of the States (California has its own for private fund advisers), and the limits for federal registration that depend on size
        Funds from before 2011, small business investment companies, rural funds and family offices
        Form ADV and the other filings of exempt advisers in detail, and the rules on fraud and pay to play that apply to every adviser
    """
    return Facts("fund_adviser", {"venture_strategy": venture_strategy, "commitments": commitments, "other_assets": other_assets, "borrowed": borrowed, "borrowed_days": borrowed_days, "redeemable": redeemable, "fund_registered": fund_registered, "all_venture": all_venture, "only_private_funds": only_private_funds, "fund_assets": fund_assets, "us_office": us_office})


def record_holders(
    *,
    fiscal_year_end: Optional[Date] = None,
    total_assets: Optional[Money] = None,
    holders: Optional[Number] = None,
    plain_holders: Optional[Number] = None,
    staff_holders: Optional[Number] = None,
    staff_plain: Optional[Number] = None,
    staff_exempt: Optional[YesNo] = None,
    crowd_holders: Optional[Number] = None,
    crowd_plain: Optional[Number] = None,
    crowd_reports: Optional[YesNo] = None,
    crowd_agent: Optional[YesNo] = None,
    is_bank: Optional[YesNo] = None,
    registered_on: Optional[Date] = None,
    registered: Optional[YesNo] = None,
    date_now: Optional[Date] = None,
) -> Facts:
    """Too many shareholders: registration under section 12(g) (United States).

    What people ask, and the names of the answers:
        How many shareholders can we have before we must report like a public company?  ->  must_register, counted, counted_plain
        How many more holders can we add?  ->  holders_left, plain_left
        Do employees who exercised their options count?  ->  staff_left_out, counted
        By when would we have to register?  ->  register_by, register
        Does our crowdfunding push us over the limit?  ->  crowd_left_out, counted

    Leave out what is not known; never guess.

    :param fiscal_year_end: On which day did the company's last fiscal year end?
    :param total_assets: What were the company's total assets on that day?
    :param holders: On that day, how many people and organizations were in the company's books as holders of one class of shares (for example common stock), leaving out those who got them as staff and those who got them in crowdfunding? (A company, a fund or a trust counts as one holder, and so do people who own shares together. Somebody who bought shares from an employee counts here.)
    :param plain_holders: How many of those are not accredited investors? (Go by the last day of the fiscal year, not by the day on which they bought.)
    :param staff_holders: How many people hold shares that they got under an employee compensation plan: staff, former staff, directors, contractors and advisers, and staff of a company that was bought whose plan shares were exchanged? (Exercised options and stock, not options that are still open; count nobody twice who was counted above.)
    :param staff_plain: How many of those staff holders are not accredited investors on that day?
    :param staff_exempt: Were the staff's shares issued in transactions exempt from registration, for example under Rule 701?
    :param crowd_holders: How many people hold shares that they got under Regulation Crowdfunding? (count nobody twice who was counted above)
    :param crowd_plain: How many of those crowdfunding holders are not accredited investors on that day?
    :param crowd_reports: Has the company filed every annual report that Regulation Crowdfunding asks for?
    :param crowd_agent: Does a transfer agent registered with the SEC keep the records of the crowdfunding shares?
    :param is_bank: Is the company a bank, a bank holding company or a savings and loan holding company?
    :param registered_on: On which date did the company file its registration statement on Form 10?
    :param registered: Has the company filed a registration statement for this class of shares?
    :param date_now: What is the date today?

    Not covered:
        Securities from a Tier 2 offering under Regulation A, which can be left out under conditions of their own
        The time of about two years in which a company that outgrows $25,000,000 may still leave out its crowdfunding shares
        Options themselves as a class of securities (17 CFR § 240.12h-1), foreign private issuers, and shares held in order to get around the rule, which are counted by their real owners
        How registration ends again (fewer than 300 holders), and the reports that follow from a registered public offering or a listing
    """
    return Facts("record_holders", {"fiscal_year_end": fiscal_year_end, "total_assets": total_assets, "holders": holders, "plain_holders": plain_holders, "staff_holders": staff_holders, "staff_plain": staff_plain, "staff_exempt": staff_exempt, "crowd_holders": crowd_holders, "crowd_plain": crowd_plain, "crowd_reports": crowd_reports, "crowd_agent": crowd_agent, "is_bank": is_bank, "registered_on": registered_on, "registered": registered, "date_now": date_now})


def merger_filing(
    *,
    bought: Optional[Literal["voting stock", "assets of a business", "a SAFE, a note, a warrant or an option that does not vote yet"]] = None,
    held_after: Optional[Money] = None,
    buyer_size: Optional[Money] = None,
    target_assets: Optional[Money] = None,
    target_sales: Optional[Money] = None,
    manufacturing: Optional[YesNo] = None,
    passive: Optional[YesNo] = None,
    share_after: Optional[Number] = None,
    half_before: Optional[YesNo] = None,
    share_grows: Optional[YesNo] = None,
    cash_tender: Optional[YesNo] = None,
    received_on: Optional[Date] = None,
    filed: Optional[YesNo] = None,
    end_day_holiday: Optional[YesNo] = None,
    second_request: Optional[YesNo] = None,
    cleared_early: Optional[YesNo] = None,
    closing_on: Optional[Date] = None,
) -> Facts:
    """Premerger notification: the Hart-Scott-Rodino Act (United States).

    What people ask, and the names of the answers:
        Does our deal need an HSR filing?  ->  must_file, reportable, exempt
        What does the filing cost?  ->  fee
        When can we close?  ->  first_closing, last_wait_day, wait
        How much can a buyer hold without a filing, and how much more can it buy?  ->  most_unfiled, more_unfiled

    Leave out what is not known; never guess.

    :param bought: What does the buyer get? (Stock that votes for directors now is voting stock, preferred stock too, and so is a merger. What can vote only after a conversion or an exercise, stock without a vote, and loans are the third kind. If it gets several, take the voting stock or the assets, and leave the third kind out of the value.)
    :param held_after: After the deal, what will all the voting stock and assets of this company be worth that the buyer holds, together with what the buyer held before? (Add what its parent, companies under the same control, a spouse and minor children hold. Leave out SAFEs, notes, warrants and options that do not vote yet. Founders and funds count as buyers too.)
    :param buyer_size: What is the larger of the buyer's total assets and its yearly net sales, with everything under the same control?
    :param target_assets: What are the total assets of the company that is bought, together with its parent and everything else under the same control (on the last regular balance sheet, cash included)?
    :param target_sales: What are the yearly net sales of the company that is bought, together with its parent and everything else under the same control?
    :param manufacturing: Is that company engaged in manufacturing: does it make goods and earn more than $1,000,000 a year with them? (Software and services are not manufacturing.)
    :param passive: Does the buyer only invest, with no intention to take part in basic business decisions? (Against it speak a board seat or the right to name a director or officer, proposals to the shareholders, and being a competitor.)
    :param share_after: What percentage of the voting stock will the buyer hold afterwards? In percent.
    :param half_before: Did the buyer already hold at least 50 percent of the voting stock before this deal?
    :param share_grows: Does the buyer's percentage of the votes go up through this deal? (it does not, for example, in a round where everybody buys their part)
    :param cash_tender: Is it a cash tender offer?
    :param received_on: On which date did the FTC and the Department of Justice receive, or will they receive, the complete filings of both sides (in a tender offer: of the buyer)?
    :param filed: Have the filings been made?
    :param end_day_holiday: Is the day on which the wait would end (or the Monday after it) a legal public holiday?
    :param second_request: Has either agency sent a request for additional information?
    :param cleared_early: Have the agencies granted early termination?
    :param closing_on: On which date does the deal close?

    Not covered:
        How value, size and control are measured (16 CFR parts 801 to 803), among them newly formed buyers without a balance sheet, earnouts, debt that is paid off, and the holdings of one family or fund group; interests in a limited liability company or a partnership, which count only when the buyer gets control
        The conversion of a SAFE or a note into stock, and the vesting of founder stock, which are purchases on the day on which they happen and have to be asked about then
        The other exemptions, among them foreign companies, real estate, and banks and institutional investors
        The amounts for 2027, which are published early that year: a fee for a filing in 2027 is counted here with those of 2026; deals that closed before February 23, 2022
        What the agencies can do after the wait: they can still sue; the length of a second request; and the daily fines, which are far above the $10,000 of the statute after adjustment (16 CFR § 1.98)
        State premerger notice laws, foreign merger control, and the rule against acting together before the closing
    """
    return Facts("merger_filing", {"bought": bought, "held_after": held_after, "buyer_size": buyer_size, "target_assets": target_assets, "target_sales": target_sales, "manufacturing": manufacturing, "passive": passive, "share_after": share_after, "half_before": half_before, "share_grows": share_grows, "cash_tender": cash_tender, "received_on": received_on, "filed": filed, "end_day_holiday": end_day_holiday, "second_request": second_request, "cleared_early": cleared_early, "closing_on": closing_on})


def two_rounds(
    *,
    first_kind: Optional[Literal["a round that may not be offered in public, such as Rule 506(b)", "a round that may be offered in public, such as Rule 506(c) or Regulation Crowdfunding", "grants to the team under Rule 701 or an employee plan, or sales abroad under Regulation S"]] = None,
    second_kind: Optional[Literal["a round that may not be offered in public, such as Rule 506(b)", "a round that may be offered in public, such as Rule 506(c) or Regulation Crowdfunding", "a registered offering, such as an IPO", "grants to the team under Rule 701 or an employee plan, or sales abroad under Regulation S"]] = None,
    first_ended: Optional[Date] = None,
    second_began: Optional[Date] = None,
    first_over: Optional[YesNo] = None,
    no_buyer_from_public: Optional[YesNo] = None,
    each_stands: Optional[YesNo] = None,
    scheme: Optional[YesNo] = None,
    first_public_professional: Optional[YesNo] = None,
) -> Facts:
    """Two rounds close in time: integration under Rule 152 (United States).

    What people ask, and the names of the answers:
        We closed a round and want to raise again. Do the two count as one?  ->  apart, safe_harbor
        Can we post publicly now that our quiet round is closed?  ->  apart
        How long must we wait between rounds?  ->  thirty_over, gap, safe_harbor

    Leave out what is not known; never guess.

    :param first_kind: What kind of round was the first? (Not in public: Rule 506(b), section 4(a)(2), as a rule Rule 504. In public: Rule 506(c), Regulation A, Regulation Crowdfunding, Rule 147A.)
    :param second_kind: What kind of round is the second? (Not in public: Rule 506(b), section 4(a)(2), as a rule Rule 504. In public: Rule 506(c), Regulation A, Regulation Crowdfunding, Rule 147A.)
    :param first_ended: On which date did the first round end: the day on which all its money was bound or the day on which the company stopped making offers, whichever is later? (With Regulation Crowdfunding: the deadline of the offering.)
    :param second_began: On which date was the first offer made in the second round? (With Regulation A or Crowdfunding: the first post that tests interest, or the public filing if that came first. For an IPO: the first filing of the registration statement.)
    :param first_over: Was the first round over before the second began?
    :param no_buyer_from_public: For every buyer in the round that may not be offered in public (the second one, if neither may): did the company either not reach them through a public offer, or already have a real relationship with them before that round began?
    :param each_stands: Looking at each round alone, does each one meet every condition of its exemption?
    :param scheme: Were the rounds split up as part of a plan to avoid registering with the SEC?
    :param first_public_professional: Was the first round one with public offers that was sold only to qualified institutional buyers and institutional accredited investors?

    Not covered:
        The dates on which each kind of offering counts as begun or ended, which § 230.152(c) and (d) describe
        Two public rounds at the same time, where the material of one can be an offer in the other
        Whether the limit of 35 buyers without accreditation is kept, which counts all quiet rounds of 90 days together even when they are looked at separately (see private_round)
    """
    return Facts("two_rounds", {"first_kind": first_kind, "second_kind": second_kind, "first_ended": first_ended, "second_began": second_began, "first_over": first_over, "no_buyer_from_public": no_buyer_from_public, "each_stands": each_stands, "scheme": scheme, "first_public_professional": first_public_professional})


def iso(
    *,
    called_iso: Optional[YesNo] = None,
    is_employee: Optional[YesNo] = None,
    plan_approved: Optional[YesNo] = None,
    plan_date: Optional[Date] = None,
    granted_on: Optional[Date] = None,
    term_years: Optional[Number] = None,
    price: Optional[Money] = None,
    value_at_grant: Optional[Money] = None,
    good_faith: Optional[YesNo] = None,
    not_transferable: Optional[YesNo] = None,
    voting_share: Optional[Number] = None,
    family_votes: Optional[Number] = None,
    this_value: Optional[Money] = None,
    earlier_value: Optional[Money] = None,
    still_employed: Optional[YesNo] = None,
    left_on: Optional[Date] = None,
    disabled: Optional[YesNo] = None,
    exercised_on: Optional[Date] = None,
    sold_iso_on: Optional[Date] = None,
    value_at_exercise: Optional[Money] = None,
    paid_for_shares: Optional[Money] = None,
    sale_price: Optional[Money] = None,
    arms_length: Optional[YesNo] = None,
) -> Facts:
    """Incentive stock options (United States).

    What people ask, and the names of the answers:
        What is the lowest price and the longest term for this person?  ->  lowest_price, last_option_day, counted_votes
        Is my option an ISO?  ->  qualifies, iso_part, other_part
        How much of my grant is above the $100,000 limit?  ->  other_part, iso_part
        I am leaving. How long do I have to exercise?  ->  latest_exercise, exercised_in_time
        From which day can I sell my ISO shares with no part taxed like wages?  ->  first_good_sale, held_long_enough
        I sold my shares. What is taxed like wages?  ->  wage_income, held_long_enough
        What has the company to report as pay for exercises and sales of ISO shares, and in which year?  ->  wage_income, pay_day, exercised_in_time

    Leave out what is not known; never guess.

    :param called_iso: Does the grant say that the option is an incentive stock option (ISO)?
    :param is_employee: Is the person an employee of the company, its parent or its subsidiary on the day of the grant (not a contractor, an adviser or an outside director)?
    :param plan_approved: Is there an option plan that says how many shares it covers and which employees can get options, and did the shareholders approve it within 12 months before or after the board adopted it?
    :param plan_date: On which date was the plan adopted by the board or approved by the shareholders (the earlier of the two)?
    :param granted_on: On which date was the option granted (when the board fixed the person, the number of shares and the price, not the date of the offer letter)?
    :param term_years: For how many years can the option be exercised under its terms? In years.
    :param price: What is the exercise price per share?
    :param value_at_grant: What was the fair market value of one share on the day of the grant?
    :param good_faith: If the price turns out to be too low: did the company try in good faith to find the value (for example with an independent 409A valuation)?
    :param not_transferable: Do the terms say that the option cannot be passed on except by will or inheritance, and that only the person can exercise it while alive?
    :param voting_share: What percentage of the votes in the company, or in its parent or subsidiary if that is more, does the person hold on the day of the grant? (With the person's part of what a company, partnership, estate or trust holds; without options that are not exercised. What the family holds goes into family_votes.) In percent.
    :param family_votes: What percentage of the votes do the person's spouse, brothers and sisters (half ones too), parents, grandparents, children and grandchildren hold together, each with their part of what a company or trust holds? It counts as the person's own, also if they do not work for the company. (Not meant: uncles, cousins, in-laws.) In percent.
    :param this_value: What are the shares worth, at their value on the day of the grant, that can be exercised under this option for the first time in the year in question? (If the option can be exercised before it vests, the whole grant counts in the year of the grant. Shares that open early, for example because the company is sold, count in that year.)
    :param earlier_value: What are the shares worth, at grant value, that open up in the same calendar year under ISOs granted earlier by the company, its parent or its subsidiaries? ($0 if there are none. Count them also if they were exercised, sold or cancelled during that year.)
    :param still_employed: Was the person still an employee of the company, its parent or its subsidiary on the day of the exercise? (Somebody who went on only as a contractor or an adviser was not. In a file with the last day worked: yes only where that day is blank, or not before the day of the exercise.)
    :param left_on: If the employment has ended: on which date? (The last day as an employee, also if the person goes on as a contractor or an adviser.)
    :param disabled: Is the person totally and permanently disabled: unable to do any substantial paid work because of a condition that has lasted or will last at least a year or lead to death?
    :param exercised_on: On which date was the option exercised?
    :param sold_iso_on: On which date are the shares sold or given away? (Not meant: a transfer to a spouse or in a divorce, a pledge, or an inheritance.)
    :param value_at_exercise: What were all the shares that are sold now worth on the day of the exercise?
    :param paid_for_shares: What did the person pay to exercise, for all the shares that are sold now?
    :param sale_price: What did the person get for all the shares that are sold now?
    :param arms_length: Was it an ordinary sale to somebody unrelated (not a gift, not a wash sale, not a sale to family)?

    Not covered:
        Exercises that mix the two kinds: the tax at the exercise and the sale is worked out here as if all the shares came from the part that is an incentive stock option, so the part above $100,000 has to be asked about separately
        The alternative minimum tax, which counts the gain at exercise as income in the year of the exercise even when this tax does not (26 U.S.C. § 56(b)(3)); it can be large and should be worked out before exercising
        The tax on the rest of the gain, whose rate depends on the time of holding; payroll taxes; and State income tax
        Changes of the option after the grant, exchanges in a merger, death, leaves of absence, and stock that is still subject to vesting when it is bought
        The right of the company to end the option sooner: most plans give 90 days after leaving, which can be shorter than three months
    """
    return Facts("iso", {"called_iso": called_iso, "is_employee": is_employee, "plan_approved": plan_approved, "plan_date": plan_date, "granted_on": granted_on, "term_years": term_years, "price": price, "value_at_grant": value_at_grant, "good_faith": good_faith, "not_transferable": not_transferable, "voting_share": voting_share, "family_votes": family_votes, "this_value": this_value, "earlier_value": earlier_value, "still_employed": still_employed, "left_on": left_on, "disabled": disabled, "exercised_on": exercised_on, "sold_iso_on": sold_iso_on, "value_at_exercise": value_at_exercise, "paid_for_shares": paid_for_shares, "sale_price": sale_price, "arms_length": arms_length})


def loss_limit(
    *,
    rise: Optional[Number] = None,
    old_value: Optional[Money] = None,
    recent_capital: Optional[Money] = None,
    idle_reduction: Optional[Money] = None,
    rate: Optional[Number] = None,
    days_after: Optional[Number] = None,
    goes_on: Optional[YesNo] = None,
    old_losses: Optional[Money] = None,
    unused_limit: Optional[Money] = None,
    income: Optional[Money] = None,
) -> Facts:
    """Losses after a change of owners: section 382 (United States).

    What people ask, and the names of the answers:
        Can we still use our losses after the new round?  ->  changed, usable
        What are the startup's losses worth to a buyer?  ->  year_limit, usable
        How much of the losses and of the limit is left for the next year?  ->  losses_left, limit_carried
        What is the limit in the year of the change itself?  ->  change_year_limit, new_limit
        How is the yearly limit worked out?  ->  new_limit, counted_value, december_rate

    Leave out what is not known; never guess.

    :param rise: Take each holder of 5 percent or more (all smaller holders count together as one). For each, how many percentage points of the company's stock, by value and not by votes, do they own now more than at their lowest point in the last three years? (Start later if there was an earlier change of owners, or if all the losses began later.) Add up only the rises. What is the sum? In percent.
    :param old_value: What was all the stock of the company worth just before the round or sale that brought the change (the pre-money value, preferred stock included, less what the company itself pays out to holders in the deal)?
    :param recent_capital: How much capital was put into the company in the two years before the change that counts as made to raise this limit? (the law presumes it for all such capital; IRS guidance leaves out most ordinary funding)
    :param idle_reduction: If at least a third of the company's assets were held for investment: by how much do these assets exceed their share of the debts? ($0 otherwise)
    :param rate: What was the long-term tax-exempt rate for the month of the change, in hundredths of a percent? (418 for 4.18 percent, the rate of December 2026. The IRS publishes it each month; it is already the highest of three months.)
    :param days_after: How many days of the tax year of the change come after the day of the change itself? (for a change on June 30 of a calendar year: 184)
    :param goes_on: Does the company go on with its old business (or keep using most of its assets) for two years after the change?
    :param old_losses: How much net operating loss did the company have from before the change? (From years since 2018, with the part of the year of the change up to that day, less what later years have already used.)
    :param unused_limit: How much of the yearly limit was left unused in earlier years since the change, added up? ($0 in the first year; for a plan over several years it is limit_carried of the year before)
    :param income: What is the taxable income of the year before losses are taken off?

    Not covered:
        How owners are found and counted through funds, families, options, preferred stock and public groups, and the exceptions for small issues and issues for cash (26 CFR § 1.382-3), which make the rise smaller
        The guidance of the IRS on capital put in during the two years before (Notice 2008-78)
        Gains and losses built into assets, which can raise or lower the limit; the income and the losses of the year of the change, which are split by days or by closing the books; a tax year of 366 days or a short one; and bankruptcy
        Credits such as the research credit, which section 383 limits in the same way; losses from years before 2018; and State limits
    """
    return Facts("loss_limit", {"rise": rise, "old_value": old_value, "recent_capital": recent_capital, "idle_reduction": idle_reduction, "rate": rate, "days_after": days_after, "goes_on": goes_on, "old_losses": old_losses, "unused_limit": unused_limit, "income": income})


def option_price(
    *,
    is_iso: Optional[YesNo] = None,
    strike: Optional[Money] = None,
    fair_value: Optional[Money] = None,
    number_fixed: Optional[YesNo] = None,
    extra_deferral: Optional[YesNo] = None,
    own_stock: Optional[YesNo] = None,
    method: Optional[Literal["an independent appraisal", "a written report by a qualified person, for illiquid stock of a startup", "a formula used for every sale of that stock", "a guess of the board or the price of the last round"]] = None,
    valued_on: Optional[Date] = None,
    option_granted_on: Optional[Date] = None,
    big_news: Optional[YesNo] = None,
    old_business: Optional[YesNo] = None,
    deal_near: Optional[YesNo] = None,
    qualified_valuer: Optional[YesNo] = None,
    income_included: Optional[Money] = None,
) -> Facts:
    """The price of options and section 409A (United States).

    What people ask, and the names of the answers:
        Is our 409A valuation still good for a grant today, and until when?  ->  presumed_right, stale, valuation_until
        What happens if my option was priced too low?  ->  outside_409a, extra_tax
        Do we need an outside valuation firm?  ->  presumed_right, burden

    Leave out what is not known; never guess.

    :param is_iso: Is the option an incentive stock option (see the law iso), or one under an employee stock purchase plan of section 423? An option priced below the value of the share is not an incentive stock option, whatever the papers call it, unless the company tried in good faith to set the price at the value.
    :param strike: What is the exercise price per share? (if it can fall later, or if dividends are paid out on exercise, which count as a cut of the price: the lowest it can become)
    :param fair_value: What was one share of this class (usually common stock) worth on the day of the grant: the value from the valuation, if that is still good? (not the price that investors paid for preferred stock, and nothing taken off because the shares are unvested)
    :param number_fixed: Was the number of shares under the option fixed on the day of the grant? (vesting over time does no harm)
    :param extra_deferral: Does the option have any feature that puts income off beyond the exercise, such as a right to be paid or taxed later? (getting unvested shares on an early exercise, or paying the price with old shares, is no such feature)
    :param own_stock: Is the option on common stock of the company the person works for, or of a parent that holds at least 50 percent of it through each link of the chain (20 percent with a real business reason)? Answer no for a subsidiary or sister company, preferred stock, and stock that must be sold back at a price other than its value (unvested shares aside).
    :param method: How was the value found? An independent appraiser's report (a 409A valuation) is the first option. A written report by another qualified person is the second, only for stock that is not traded and has no put or call right (a right of first refusal and the buyback of unvested shares aside). A formula counts only if it is used for every sale to the company or to a holder of more than 10 percent. Everything else is the last option.
    :param valued_on: As of which date is the valuation? (the valuation date that the report names, not the day on which it was signed or delivered)
    :param option_granted_on: On which date was the grant approved in full, with the person, the number of shares and the price? (not the date of the offer letter or the first day of work)
    :param big_news: Between the valuation and the day of the grant, did anything happen that may materially change the value: a term sheet, a new round, a large contract, a patent, a big lawsuit settled, an offer to buy the company?
    :param old_business: Has the company (or a predecessor) run a material business for 10 years or more?
    :param deal_near: On the day of the grant, could one reasonably expect a change of control (also a sale of a large part of the assets) within 90 days or an IPO within 180 days?
    :param qualified_valuer: Does the person who did the valuation have significant experience, generally five years or more, in valuing businesses, financial accounting, investment banking, private equity, secured lending, or the company's own line of business?
    :param income_included: If the rule was broken: how much is the vested part of the option worth above its price at the end of the year, less what was already taxed for it in earlier years?

    Not covered:
        When a formula can be used: not for shares that can be passed on freely, and only when the company uses it for every such sale
        The rest of the tax: the income itself, interest at the underpayment rate plus one point, and the additional tax that some States add (California does)
        Changes to an option after the grant (a lower price, a longer term), which can count as a new grant
        Plans that keep to the fixed payment times of section 409A, for which a low price does no harm; and the ways to correct a price
        The standards for an appraisal under section 401(a)(28)(C), stock with put or call rights, and stock that is traded
        Severance, bonuses, RSUs and other pay that section 409A also covers
    """
    return Facts("option_price", {"is_iso": is_iso, "strike": strike, "fair_value": fair_value, "number_fixed": number_fixed, "extra_deferral": extra_deferral, "own_stock": own_stock, "method": method, "valued_on": valued_on, "option_granted_on": option_granted_on, "big_news": big_news, "old_business": old_business, "deal_near": deal_near, "qualified_valuer": qualified_valuer, "income_included": income_included})


def parachute(
    *,
    works_for_it: Optional[YesNo] = None,
    top_person: Optional[YesNo] = None,
    base: Optional[Money] = None,
    payments: Optional[Money] = None,
    for_later_work: Optional[Money] = None,
    for_earlier_work: Optional[Money] = None,
    vesting_value: Optional[Money] = None,
    months_early: Optional[Number] = None,
    early_gain: Optional[Money] = None,
    traded: Optional[YesNo] = None,
    vote_share: Optional[Number] = None,
    vote_binding: Optional[YesNo] = None,
    shareholders_told: Optional[YesNo] = None,
    us_corporation: Optional[YesNo] = None,
    shareholder_count: Optional[Number] = None,
    only_people: Optional[YesNo] = None,
    one_class: Optional[YesNo] = None,
) -> Facts:
    """Golden parachute payments in a sale of the company (United States).

    What people ask, and the names of the answers:
        We are being acquired. Do I pay a penalty tax on my bonus and faster vesting?  ->  is_parachute, excise, threshold
        How much may the person get without the tax, and is it better to cut the payments?  ->  most_untaxed, to_cut, cut_pays
        How much of my faster vesting counts?  ->  vesting_counts
        Can a shareholder vote avoid the tax?  ->  vote_works, could_be_s
        What can the company no longer deduct?  ->  lost_deduction

    Leave out what is not known; never guess.

    :param works_for_it: Did the person work for the company at any time in the 12 months up to the sale, as an employee, a director or a contractor?
    :param top_person: At any time in the 12 months up to the sale, was the person an officer, a shareholder with more than 1 percent of the value, or among the best paid 1 percent of the employees (at most 250 people)? An officer is who has the powers of one, whatever the title, and at most 50 count (in a small company the greater of 3 people or 10 percent of the employees). For the 1 percent, count stock of close family and options that are vested or vest with the sale.
    :param base: What did the company pay the person per year on average (Form W-2, box 1, or Form 1099) in the 5 tax years that ended before the sale? The year of the sale does not count. If they worked there for a shorter time, take that time only, and scale the pay of a part of a year, but not one-time bonuses, up to a full year. If they began in the year of the sale: their pay up to the sale, scaled in the same way, without what they get because of it.
    :param payments: What is everything worth that the person gets because of the sale, from the company or the buyer: bonus, severance (also for a dismissal within a year after it), benefits, and faster vesting? For shares that needed only more time at work, count vesting_counts, usually a small part of their value; count the whole value if they vest by the sale itself or by a goal. Leave out the price for shares and options already vested, and payments from a 401(k) or similar plan.
    :param for_later_work: How much of that is clearly fair pay for work after the sale, or for keeping to a non-compete that really limits the person and is likely to be enforced? ($0 if not shown; nothing of severance, and nothing of the part for faster vesting)
    :param for_earlier_work: How much of that is clearly fair pay for work already done before the sale? ($0 if not shown; nothing of severance, and nothing of the part for faster vesting)
    :param vesting_value: What are the shares or options worth at the sale that vest faster because of it, and needed only more time at work? (options: at least the value less the exercise price; leave out what vests by a goal; $0 if none)
    :param months_early: How many full months earlier do they vest than without the sale? (work out each vesting date by itself, and do not count a month that is not complete)
    :param early_gain: How much is gained by getting them earlier: their value, less that value discounted from the old vesting date to the sale at 120 percent of the applicable federal rate?
    :param traded: Just before the sale, was any stock of the company, or of a company in its group, readily tradeable: on an exchange or regularly quoted by dealers? Answer yes also if a traded company holds stock of it that makes up a third or more of that holder's assets.
    :param vote_share: What percentage of the voting power approved the payments? Leave the shares of those who get such payments, and of their close family, out of both numbers (unless nobody else holds votes); all other shares that may vote count, also those that did not vote. Options do not vote. In percent.
    :param vote_binding: Did the vote decide whether the person could get or keep the money (did they give up the right to it first)? Answer no also if the sale itself depended on approval of the payments.
    :param shareholders_told: Before the vote, did all shareholders entitled to vote get adequate disclosure of all material facts: the event that triggers the payments, the total for each person, and a short description of each payment?
    :param us_corporation: Is the company a corporation formed in the United States that is not a bank with bad-debt reserves, an insurance company or a DISC (or former DISC)?
    :param shareholder_count: How many shareholders does the company have just before the sale (a family counts as one)?
    :param only_people: Is every shareholder an individual, an estate, a permitted trust, a charity or a pension plan (so no venture fund, no company and no LLC with partners)? Shareholders who live abroad do no harm here.
    :param one_class: Does the company have only one class of stock (no preferred stock)? Differences in voting rights alone make no second class.

    Not covered:
        The lowest pay from which somebody counts among the best paid one percent (Q&A 19)
        What an option is worth, which is more than the gap between price and value (26 CFR § 1.280G-1, Q&A 13), and shares that would have vested by a goal or that were promised within a year before the sale, whose whole value counts
        Agreements made within a year before the sale, which are presumed to be because of the sale
        When a sale or a financing counts as a change of ownership or control, payments under qualified plans, and payments that break securities law
        Who may vote when a shareholder is a fund, and the shares of the people who get the payments, which are left out of the vote (26 CFR § 1.280G-1, Q&A 7)
        The income tax on the payments themselves, and contracts that cut the payment or make the person whole
    """
    return Facts("parachute", {"works_for_it": works_for_it, "top_person": top_person, "base": base, "payments": payments, "for_later_work": for_later_work, "for_earlier_work": for_earlier_work, "vesting_value": vesting_value, "months_early": months_early, "early_gain": early_gain, "traded": traded, "vote_share": vote_share, "vote_binding": vote_binding, "shareholders_told": shareholders_told, "us_corporation": us_corporation, "shareholder_count": shareholder_count, "only_people": only_people, "one_class": one_class})


def private_fund(
    *,
    venture_strategy: Optional[YesNo] = None,
    commitments: Optional[Money] = None,
    other_assets: Optional[Money] = None,
    borrowed: Optional[Money] = None,
    borrowed_days: Optional[Number] = None,
    redeemable: Optional[YesNo] = None,
    fund_registered: Optional[YesNo] = None,
    all_venture: Optional[YesNo] = None,
    only_private_funds: Optional[YesNo] = None,
    fund_assets: Optional[Money] = None,
    us_office: Optional[YesNo] = None,
    is_person: Optional[YesNo] = None,
    income_last: Optional[Money] = None,
    income_before: Optional[Money] = None,
    joint_last: Optional[Money] = None,
    joint_before: Optional[Money] = None,
    income_expected: Optional[YesNo] = None,
    assets: Optional[Money] = None,
    debts: Optional[Money] = None,
    home_value: Optional[Money] = None,
    home_debt: Optional[Money] = None,
    home_debt_before: Optional[Money] = None,
    home_debt_to_buy: Optional[YesNo] = None,
    insider: Optional[YesNo] = None,
    licensed: Optional[YesNo] = None,
    fund_employee: Optional[YesNo] = None,
    entity_kind: Optional[Literal["a bank, a broker-dealer, an insurer, a registered or exempt investment adviser, or a registered fund", "a corporation, a partnership, a limited liability company or a charity", "a trust", "another kind of entity"]] = None,
    entity_assets: Optional[Money] = None,
    entity_investments: Optional[Money] = None,
    formed_to_invest: Optional[YesNo] = None,
    owners_accredited: Optional[YesNo] = None,
    trust_directed: Optional[YesNo] = None,
    believed: Optional[YesNo] = None,
    invests: Optional[YesNo] = None,
    direct_owners: Optional[Number] = None,
    large_fund_owners: Optional[Number] = None,
    owners_behind: Optional[Number] = None,
    all_qualified: Optional[YesNo] = None,
    fund_offered_publicly: Optional[YesNo] = None,
    owner_kind: Optional[Literal["a knowledgeable employee of the fund or its manager when they got the interest", "a company that only knowledgeable employees own", "somebody who got the interest as a gift, by inheritance or in a divorce", "any other person or company"]] = None,
    fund_day: Optional[Date] = None,
    person_investments: Optional[Money] = None,
    investor_form: Optional[Literal["a person, alone or with a spouse", "a company of one family", "a trust not formed for this purchase whose trustee and donors are all qualified", "another company that invests for itself or for qualified purchasers"]] = None,
) -> Facts:
    """Funds and SPVs without registration: sections 3(c)(1) and 3(c)(7) (United States).

    What people ask, and the names of the answers:
        How many investors can my fund or SPV have?  ->  owner_limit, owner_count, fund_exempt
        How many more investors can we take?  ->  owners_left, owner_limit
        Does this investor count toward the limit?  ->  owner_counts
        Am I a qualified purchaser?  ->  qualified_purchaser
        Is our angel syndicate an investment company?  ->  fund_exempt, looks_like_fund

    Leave out what is not known; never guess.

    :param venture_strategy: Does the fund tell investors that it pursues a venture capital strategy? (If it is established, for example by counsel, that the fund is a venture capital fund under this rule, give is_vc_fund as a fact and leave out the other facts about the fund itself.)
    :param commitments: How much capital had the investors paid in and still promised to the fund in all right after that purchase? (The rule looks at the moment of each purchase: what investors signed at a later closing does not count yet. With a list of closings, add up those until the day of the purchase.)
    :param other_assets: Right after its latest purchase of that kind, how much did the fund hold in anything other than shares got directly from private companies (convertible notes included, and what it got in exchange for such shares) and short-term cash: shares bought from other holders, tokens, stock of listed or reporting companies, plain loans, stakes in other funds? (At cost or at fair value, always the same way. Cash, money market funds and Treasuries of at most 60 days are short-term; longer ones count here.)
    :param borrowed: How much does the fund borrow, owe or guarantee in all, guarantees for its portfolio companies included?
    :param borrowed_days: For how many days does that borrowing run, without renewal? (leave out guarantees for its portfolio companies up to the value of its stake) In days.
    :param redeemable: Can investors ordinarily withdraw or redeem (as in a hedge fund)?
    :param fund_registered: Is the fund registered under the Investment Company Act, or has it chosen to be a business development company?
    :param all_venture: Is every client of the manager a venture capital fund in this sense?
    :param only_private_funds: Does the manager advise only private funds (and no separate accounts for individuals or companies)? (A vehicle for a single deal that relies on section 3(c)(1) or 3(c)(7) is a private fund. With a main office abroad: look only at clients in the United States and at what is managed from there.)
    :param fund_assets: What are the regulatory assets under management of all its private funds together (value of the holdings plus uncalled commitments, without taking off debts)? (With a main office abroad: only what is managed from a place in the United States.)
    :param us_office: Is the manager's main office in the United States?
    :param is_person: Is the investor a person (and not a company, a fund or a trust)?
    :param income_last: What did the investor alone earn in the last full year before the investment?
    :param income_before: What did the investor alone earn in the year before that?
    :param joint_last: What did the investor and their spouse or partner earn together in the last full year? (the investor's own income if there is no partner)
    :param joint_before: What did the two earn together in the year before that?
    :param income_expected: Can the investor reasonably expect to reach that level of income again this year?
    :param assets: What is everything worth that the investor owns, leaving out the home they live in? (A second home or a rented-out house counts. What a spouse, or a partner who lives with them like one, owns may be added, even if nothing is owned together and only one of them invests.)
    :param debts: What does the investor owe, leaving out debts secured by the home? (with the debts of a spouse or partner whose property was added)
    :param home_value: What is the home worth that the investor lives in? ($0 if they own none)
    :param home_debt: How much debt is secured by the home today (mortgage, home equity loan)?
    :param home_debt_before: How much debt was secured by the home 60 days before the investment?
    :param home_debt_to_buy: If that debt went up in the last 60 days, was it to buy the home?
    :param insider: Is the investor a director, an executive officer or a general partner of the company that sells the securities, or of its general partner? (An executive officer is the president, a vice president in charge of a main unit or function, or somebody else who makes policy; a title alone is not enough.)
    :param licensed: Does the investor hold a Series 7, Series 65 or Series 82 license in good standing? (An exam that was only passed is not a license. Others, such as Series 63 or 66, a CFA or a CPA, do not count.)
    :param fund_employee: Is the seller a private fund, and is the investor one of the knowledgeable employees of the fund or of its manager: an executive officer, director, trustee, general partner or advisory board member, or an employee who has taken part in its investment work for at least 12 months (not clerical or administrative work)?
    :param entity_kind: What kind of entity is the investor? Take the first that fits. (A small business investment company and a business development company belong to the first kind; a venture or hedge fund is a partnership or limited liability company; a business trust counts as a corporation.)
    :param entity_assets: What are the total assets of the entity?
    :param entity_investments: How much does the entity own in investments?
    :param formed_to_invest: Was the entity set up in order to buy these very securities?
    :param owners_accredited: Is every single equity owner of the entity an accredited investor? (If an owner is itself an entity, look through it to the people behind it. An ordinary trust has beneficiaries and no equity owners, so the answer for it is no.)
    :param trust_directed: Does somebody with enough knowledge of finance and business to judge the investment direct the purchase for the trust?
    :param believed: Does the company have good reason to believe that the investor is accredited (for example, from a careful questionnaire)?
    :param invests: Does the entity (a fund, an SPV, a syndicate) mainly hold securities, or are more than 40 percent of its assets investment securities? Leave cash and government securities out of the sum, and do not count shares of majority-owned subsidiaries that are not funds as investment securities. Answer no if it mainly runs another business, itself or through wholly owned subsidiaries.
    :param direct_owners: How many owners of the fund or SPV count, holders of its longer-term notes included? Leave out knowledgeable employees of the fund or its manager, and companies that only such employees own. Whoever got an interest as a gift, by inheritance or in a divorce does not count; the person who gave it does, once, even if they kept nothing. (owner_kind and owner_counts settle this for one owner.)
    :param large_fund_owners: How many of these owners are themselves funds (3(c)(1) or 3(c)(7) funds, SPVs, registered investment companies) that hold 10 percent or more of the voting interests? (0 if none; a smaller fund, or a company with a business of its own, is one owner)
    :param owners_behind: How many owners do those funds have themselves, all together, counted in the same way? (0 if there is no such fund)
    :param all_qualified: Is every owner a qualified purchaser? Treat as one: a knowledgeable employee of the fund or its manager, a company that only such employees own, and whoever got the interest from a qualified purchaser as a gift, by inheritance or in a divorce. Being accredited is not enough.
    :param fund_offered_publicly: Is the fund making a public offering of its interests? (an offering that keeps to Rule 506 is not a public offering)
    :param owner_kind: For one owner: what kind of owner is it? (a knowledgeable employee is an executive, a director, a trustee, a general partner or an advisory board member of the fund or its manager, or somebody on its staff who has taken part in its investing for at least 12 months, similar work elsewhere included; not office staff)
    :param fund_day: On which day do you want to know it? (the size of a small venture fund went from $10,000,000 to $12,000,000 on September 30, 2024) If it is already settled that the fund is a venture capital fund, for example because counsel confirmed it, give is_vc_fund = yes and leave out strategy, other assets, borrowing and redemption.
    :param person_investments: How much does the investor own in investments: stocks, bonds, fund interests, investment property, cash held to invest (not the home and not a business they run)?
    :param investor_form: What form does the investor have? A family company is owned by two or more close relatives (siblings, spouses, former spouses, descendants), their spouses and estates, or trusts and charities for them. A trust that does not fit the third option, and any other company, is the last one.

    Not covered:
        What makes a company a qualifying portfolio company: no reporting or foreign listing, no borrowing to pay the fund out, and not itself a fund
        Which holdings are qualifying in detail; whether a SAFE or a token is an equity security depends on its terms
        State registration of advisers and the exemptions of the States (California has its own for private fund advisers), and the limits for federal registration that depend on size
        Funds from before 2011, small business investment companies, rural funds and family offices
        Form ADV and the other filings of exempt advisers in detail, and the rules on fraud and pay to play that apply to every adviser
        Purchases before December 8, 2020: the amounts were the same, but people with a professional licence, spousal equivalents, family offices and some entities did not count yet (85 FR 64234)
        Rights to buy that were held on July 20, 2010, which keep an older way of counting net worth
        Benefit plans, Indian tribes, rural business investment companies, family offices and their clients, and some other entities that § 230.501(a) also lists
        What a reasonable belief takes, and the proof of status that Rule 506(c) asks for (see private_round)
        Whether crypto assets, retirement accounts, options or unvested shares count as assets, and at what value; the rule does not say
        The time before May 24, 2018, when no fund could have more than 100 owners under section 3(c)(1)
        Whether a startup that holds much of its money in securities is itself an investment company, with the ways out for operating and research companies
        What counts as an investment, and at what value, for a qualified purchaser (17 CFR § 270.2a51-1)
        Who exactly is a knowledgeable employee (17 CFR § 270.3c-5(a)); a company that a giver sets up for themself and their donees, which counts as the giver too (17 CFR § 270.3c-6(b)(3)); and whether a couple who own together count once
        Funds that count as one because they are offered together, and funds from before 1996
        How the interests in the fund are sold, which needs an exemption of its own (see private_round), and the registration of the manager (see fund_adviser)
        Real estate, small loan, pension and other funds that section 3(c) also leaves out
    """
    return Facts("private_fund", {"venture_strategy": venture_strategy, "commitments": commitments, "other_assets": other_assets, "borrowed": borrowed, "borrowed_days": borrowed_days, "redeemable": redeemable, "fund_registered": fund_registered, "all_venture": all_venture, "only_private_funds": only_private_funds, "fund_assets": fund_assets, "us_office": us_office, "is_person": is_person, "income_last": income_last, "income_before": income_before, "joint_last": joint_last, "joint_before": joint_before, "income_expected": income_expected, "assets": assets, "debts": debts, "home_value": home_value, "home_debt": home_debt, "home_debt_before": home_debt_before, "home_debt_to_buy": home_debt_to_buy, "insider": insider, "licensed": licensed, "fund_employee": fund_employee, "entity_kind": entity_kind, "entity_assets": entity_assets, "entity_investments": entity_investments, "formed_to_invest": formed_to_invest, "owners_accredited": owners_accredited, "trust_directed": trust_directed, "believed": believed, "invests": invests, "direct_owners": direct_owners, "large_fund_owners": large_fund_owners, "owners_behind": owners_behind, "all_qualified": all_qualified, "fund_offered_publicly": fund_offered_publicly, "owner_kind": owner_kind, "fund_day": fund_day, "person_investments": person_investments, "investor_form": investor_form})


def qsbs_rollover(
    *,
    is_corporation: Optional[YesNo] = None,
    acquired: Optional[Date] = None,
    sold: Optional[Date] = None,
    original: Optional[YesNo] = None,
    gain: Optional[Money] = None,
    cost: Optional[Money] = None,
    used_before: Optional[Money] = None,
    used_same_year: Optional[Money] = None,
    limit_was_reached: Optional[YesNo] = None,
    files_separately: Optional[YesNo] = None,
    limit_published: Optional[Money] = None,
    assets_published: Optional[Money] = None,
    c_corporation: Optional[YesNo] = None,
    gross_assets: Optional[Money] = None,
    field: Optional[Literal["software, hardware, biotech, manufacturing, retail or another field that the law does not exclude", "health, law, engineering, architecture, accounting, actuarial science, performing arts, consulting, athletics, financial services or brokerage", "a business whose main asset is the reputation or skill of its people", "banking, insurance, financing, leasing, investing or the like", "farming, oil, gas or mining", "a hotel, a motel, a restaurant or the like"]] = None,
    active_share: Optional[Number] = None,
    idle_property: Optional[YesNo] = None,
    bought_back_own: Optional[YesNo] = None,
    buyback_share: Optional[Number] = None,
    proceeds: Optional[Money] = None,
    new_cost: Optional[Money] = None,
    new_bought_on: Optional[Date] = None,
    chosen: Optional[YesNo] = None,
    new_active: Optional[YesNo] = None,
    ordinary_part: Optional[Money] = None,
) -> Facts:
    """Moving gain from one startup into another: section 1045 (United States).

    What people ask, and the names of the answers:
        I sold too early for the QSBS exclusion. Can I put off the tax?  ->  can_roll, last_day
        How much must I put into new stock?  ->  gain_now, gain_moved
        What is the basis of my new stock?  ->  new_basis

    Leave out what is not known; never guess.

    :param is_corporation: Is the seller of the stock a corporation?
    :param acquired: On which date was the stock acquired? (options: the day of the exercise; unvested founder stock: the day it was received if an 83(b) election was made, and the day it vested if not; stock from converted preferred stock: the day the preferred stock was acquired; a gift or an inheritance: the day the giver acquired it)
    :param sold: On which date is the stock sold?
    :param original: Did the seller get the stock from the company itself, for money, other property or work (or by gift or inheritance from somebody who did)? Buying from a founder or another holder is no; giving other stock for it is no, unless qualified stock of the same company was converted.
    :param gain: What is the gain from the sale: the price less what the stock cost?
    :param cost: What did the stock that is sold cost originally? (for property put into the company: its value at that time; for stock got for work or through an option: the price paid plus the amount taxed as income; money added later without new stock does not count)
    :param used_before: How much gain on stock of this same company did this rule already cover in earlier years? (count all of the covered gain, also when only 50 or 75 percent of it was free of tax; of a joint return, each spouse counts half)
    :param used_same_year: If the stock was acquired after July 4, 2025: how much gain on stock of this company acquired on or before that day is left out in the same tax year?
    :param limit_was_reached: Did the gain on newer stock of this company already go over the dollar limit in an earlier year?
    :param files_separately: Is the seller married and filing a separate return?
    :param limit_published: If the sale is in 2028 or later: what dollar limit has the IRS published for that year? (it was $15,480,000 for 2027 and rises with prices; leave this out if it is not published yet)
    :param assets_published: If the stock was issued in 2028 or later: what limit on gross assets has the IRS published for that year? (it was $77,390,000 for 2027; leave this out if it is not published yet)
    :param c_corporation: Is the company a U.S. corporation taxed as a C corporation, and was it one during substantially all the time the stock was held? An LLC taxed as a partnership, an S corporation, a REIT, a mutual fund, a REMIC, a cooperative and a DISC are not; a time as an LLC before the stock was issued does no harm.
    :param gross_assets: What was the highest amount of cash plus the tax basis of other property (for property put in for stock: its value on that day) that the company, its predecessors and its group (parents and subsidiaries held by more than 50 percent) ever had at one time, up to and right after the issue of this stock, with the money raised in it? (neither the valuation nor the sum of all rounds)
    :param field: What does the company itself do for its customers? A company that sells software or goods to doctors, lawyers or banks is in the first option; one that provides the medical, legal or financial service itself is not.
    :param active_share: During nearly all the time the stock was held, what percentage of the value of the company's assets was used in running the business (counting research for a future business, and cash it needs or will spend within 2 years on research or growth; after the first 2 years that cash can make up at most half of all assets)? In percent.
    :param idle_property: Is more than 10 percent of the assets real estate that the business does not use (rented out or held to trade), or is more than 10 percent, after debts, stock or securities of companies that are not subsidiaries? Each is measured by itself; money kept as working capital or for research and growth within 2 years does not count.
    :param bought_back_own: In the two years before and the two years after the stock was issued: did the company buy stock from the seller or a related person for more than $10,000 and more than 2 percent of what they held? (not counting stock bought back because an employee or director stopped working, or after death, disability or divorce; for a contractor who stops there is no exception)
    :param buyback_share: In the year before and the year after the issue: what percentage of the value of all its stock did the company buy back, from anybody, all purchases added up and measured against the value at the start of these two years? (0 if it paid at most $10,000 or bought at most 2 percent; not counting stock bought back because an employee or director, but not a contractor, stopped working, or after death, disability or divorce) In percent.
    :param proceeds: What did the seller get for the stock: the whole price, not only the gain?
    :param new_cost: How much did the seller pay for new qualified small business stock? Count only purchases from the day of the sale to the 59th day after it, not earlier or later ones, no gifts, and no cost already used for the rollover of another sale.
    :param new_bought_on: On which date was the new stock bought (the last purchase that should count)?
    :param chosen: Does the seller elect the rollover in the tax return for the year of the sale?
    :param new_active: Is the new company a qualified small business that is active for at least the first 6 months after the purchase?
    :param ordinary_part: How much of the gain counts as ordinary income (for example, wages on a disqualifying sale)? ($0 in most cases)

    Not covered:
        The limit is tested for each year and each holder: the dollar amount is used up over the years, but ten times the cost of the shares that are sold in a year is a new limit for that year. So the most is covered by selling shares of little cost in one year, up to the dollar amount, and the shares that were paid for in a later one (spread_limit; the cost of the first shares does not count in it). Sold in the same year, only the larger of the two counts
        What the taxed part is taxed at: gain on newer stock that is not left out after three or four years can be taxed at up to 28 percent, not 20 percent, and the net investment income tax may come on top
        State income tax: some States, California among them, do not follow this exclusion
        Whether a SAFE or a convertible note counts as stock from the day it is signed: the law does not say, and a note does not
        Stock acquired before September 28, 2010, with lower percentages
        Which year decides the asset limit when the fiscal year of the company does not begin in January: this file uses the calendar year of the issue
        Holding through a fund, a partnership or an S corporation; exchanges in a merger; hedging; and stock given to several persons or trusts
        Contracts and records of the company, reports to the IRS, and the detail of what makes a business active, on which most disputes turn
        How the holding of the new stock is counted for a later exclusion, which adds the time of the old stock for some purposes only
        Several purchases, partnerships that sell or buy (26 CFR § 1.1045-1), and how the choice is made in the return
        Whether the new company qualifies, which has to be worked out with qsbs for its own stock
        State income tax: some States, California among them, do not follow this rule
        Another way of counting the days: the 60 days begin on the day of the sale itself, so the last day is the 59th day after it as this file reads the words
    """
    return Facts("qsbs_rollover", {"is_corporation": is_corporation, "acquired": acquired, "sold": sold, "original": original, "gain": gain, "cost": cost, "used_before": used_before, "used_same_year": used_same_year, "limit_was_reached": limit_was_reached, "files_separately": files_separately, "limit_published": limit_published, "assets_published": assets_published, "c_corporation": c_corporation, "gross_assets": gross_assets, "field": field, "active_share": active_share, "idle_property": idle_property, "bought_back_own": bought_back_own, "buyback_share": buyback_share, "proceeds": proceeds, "new_cost": new_cost, "new_bought_on": new_bought_on, "chosen": chosen, "new_active": new_active, "ordinary_part": ordinary_part})


def qsbs(
    *,
    is_corporation: Optional[YesNo] = None,
    acquired: Optional[Date] = None,
    sold: Optional[Date] = None,
    original: Optional[YesNo] = None,
    gain: Optional[Money] = None,
    cost: Optional[Money] = None,
    used_before: Optional[Money] = None,
    used_same_year: Optional[Money] = None,
    limit_was_reached: Optional[YesNo] = None,
    files_separately: Optional[YesNo] = None,
    limit_published: Optional[Money] = None,
    assets_published: Optional[Money] = None,
    c_corporation: Optional[YesNo] = None,
    gross_assets: Optional[Money] = None,
    field: Optional[Literal["software, hardware, biotech, manufacturing, retail or another field that the law does not exclude", "health, law, engineering, architecture, accounting, actuarial science, performing arts, consulting, athletics, financial services or brokerage", "a business whose main asset is the reputation or skill of its people", "banking, insurance, financing, leasing, investing or the like", "farming, oil, gas or mining", "a hotel, a motel, a restaurant or the like"]] = None,
    active_share: Optional[Number] = None,
    idle_property: Optional[YesNo] = None,
    bought_back_own: Optional[YesNo] = None,
    buyback_share: Optional[Number] = None,
) -> Facts:
    """Qualified small business stock: tax-free gain under section 1202 (United States).

    What people ask, and the names of the answers:
        Is my stock QSBS?  ->  qualified, small_enough, active
        How much of my gain is tax free?  ->  tax_free, taxed, eligible_limit
        Should I wait before I sell, and until when?  ->  first_free_sale, full_free_sale, fifty, seventy_five, full
        I have cheap founder shares and shares that I paid for. Does it matter in which years I sell them?  ->  spread_limit, eligible_limit, dollar_limit
        How large can the company be?  ->  assets_limit, small_enough

    Leave out what is not known; never guess.

    :param is_corporation: Is the seller of the stock a corporation?
    :param acquired: On which date was the stock acquired? (options: the day of the exercise; unvested founder stock: the day it was received if an 83(b) election was made, and the day it vested if not; stock from converted preferred stock: the day the preferred stock was acquired; a gift or an inheritance: the day the giver acquired it)
    :param sold: On which date is the stock sold?
    :param original: Did the seller get the stock from the company itself, for money, other property or work (or by gift or inheritance from somebody who did)? Buying from a founder or another holder is no; giving other stock for it is no, unless qualified stock of the same company was converted.
    :param gain: What is the gain from the sale: the price less what the stock cost?
    :param cost: What did the stock that is sold cost originally? (for property put into the company: its value at that time; for stock got for work or through an option: the price paid plus the amount taxed as income; money added later without new stock does not count)
    :param used_before: How much gain on stock of this same company did this rule already cover in earlier years? (count all of the covered gain, also when only 50 or 75 percent of it was free of tax; of a joint return, each spouse counts half)
    :param used_same_year: If the stock was acquired after July 4, 2025: how much gain on stock of this company acquired on or before that day is left out in the same tax year?
    :param limit_was_reached: Did the gain on newer stock of this company already go over the dollar limit in an earlier year?
    :param files_separately: Is the seller married and filing a separate return?
    :param limit_published: If the sale is in 2028 or later: what dollar limit has the IRS published for that year? (it was $15,480,000 for 2027 and rises with prices; leave this out if it is not published yet)
    :param assets_published: If the stock was issued in 2028 or later: what limit on gross assets has the IRS published for that year? (it was $77,390,000 for 2027; leave this out if it is not published yet)
    :param c_corporation: Is the company a U.S. corporation taxed as a C corporation, and was it one during substantially all the time the stock was held? An LLC taxed as a partnership, an S corporation, a REIT, a mutual fund, a REMIC, a cooperative and a DISC are not; a time as an LLC before the stock was issued does no harm.
    :param gross_assets: What was the highest amount of cash plus the tax basis of other property (for property put in for stock: its value on that day) that the company, its predecessors and its group (parents and subsidiaries held by more than 50 percent) ever had at one time, up to and right after the issue of this stock, with the money raised in it? (neither the valuation nor the sum of all rounds)
    :param field: What does the company itself do for its customers? A company that sells software or goods to doctors, lawyers or banks is in the first option; one that provides the medical, legal or financial service itself is not.
    :param active_share: During nearly all the time the stock was held, what percentage of the value of the company's assets was used in running the business (counting research for a future business, and cash it needs or will spend within 2 years on research or growth; after the first 2 years that cash can make up at most half of all assets)? In percent.
    :param idle_property: Is more than 10 percent of the assets real estate that the business does not use (rented out or held to trade), or is more than 10 percent, after debts, stock or securities of companies that are not subsidiaries? Each is measured by itself; money kept as working capital or for research and growth within 2 years does not count.
    :param bought_back_own: In the two years before and the two years after the stock was issued: did the company buy stock from the seller or a related person for more than $10,000 and more than 2 percent of what they held? (not counting stock bought back because an employee or director stopped working, or after death, disability or divorce; for a contractor who stops there is no exception)
    :param buyback_share: In the year before and the year after the issue: what percentage of the value of all its stock did the company buy back, from anybody, all purchases added up and measured against the value at the start of these two years? (0 if it paid at most $10,000 or bought at most 2 percent; not counting stock bought back because an employee or director, but not a contractor, stopped working, or after death, disability or divorce) In percent.

    Not covered:
        The limit is tested for each year and each holder: the dollar amount is used up over the years, but ten times the cost of the shares that are sold in a year is a new limit for that year. So the most is covered by selling shares of little cost in one year, up to the dollar amount, and the shares that were paid for in a later one (spread_limit; the cost of the first shares does not count in it). Sold in the same year, only the larger of the two counts
        What the taxed part is taxed at: gain on newer stock that is not left out after three or four years can be taxed at up to 28 percent, not 20 percent, and the net investment income tax may come on top
        State income tax: some States, California among them, do not follow this exclusion
        Whether a SAFE or a convertible note counts as stock from the day it is signed: the law does not say, and a note does not
        Stock acquired before September 28, 2010, with lower percentages
        Which year decides the asset limit when the fiscal year of the company does not begin in January: this file uses the calendar year of the issue
        Holding through a fund, a partnership or an S corporation; exchanges in a merger; hedging; and stock given to several persons or trusts
        Contracts and records of the company, reports to the IRS, and the detail of what makes a business active, on which most disputes turn
    """
    return Facts("qsbs", {"is_corporation": is_corporation, "acquired": acquired, "sold": sold, "original": original, "gain": gain, "cost": cost, "used_before": used_before, "used_same_year": used_same_year, "limit_was_reached": limit_was_reached, "files_separately": files_separately, "limit_published": limit_published, "assets_published": assets_published, "c_corporation": c_corporation, "gross_assets": gross_assets, "field": field, "active_share": active_share, "idle_property": idle_property, "bought_back_own": bought_back_own, "buyback_share": buyback_share})


def research_costs(
    *,
    year_begins: Optional[Date] = None,
    receipts: Optional[Money] = None,
    other_costs: Optional[Money] = None,
    domestic_costs: Optional[Money] = None,
    foreign_costs: Optional[Money] = None,
    spread_domestic: Optional[YesNo] = None,
    months_used: Optional[Number] = None,
    old_unamortized: Optional[Money] = None,
    catch_up: Optional[Literal["all in the first year after 2024", "half in each of the first two years after 2024", "go on as before"]] = None,
    go_on_amount: Optional[Money] = None,
    is_first_year: Optional[YesNo] = None,
    is_second_year: Optional[YesNo] = None,
    carried_losses: Optional[Money] = None,
    average_receipts: Optional[Money] = None,
) -> Facts:
    """Research and software costs: what can be deducted (United States).

    What people ask, and the names of the answers:
        Can I deduct what I pay my engineers?  ->  domestic_deduction, foreign_deduction
        Why do we owe tax when we made no profit?  ->  income_before_losses, cash_result, taxable_income
        What about our research costs of 2022 to 2024?  ->  older_deduction
        How much of our losses can we use?  ->  losses_used, loss_room

    Leave out what is not known; never guess.

    :param year_begins: On which date did the company's tax year begin?
    :param receipts: What did the company take in during the year?
    :param other_costs: What did the company spend on everything other than research and software development (rent, sales, administration)?
    :param domestic_costs: What did research and software development done in the United States (Puerto Rico and the other possessions included) cost, engineers' pay included? It counts where the work is done, not where the contractor or the company has its seat. Developing any software counts; of land, buildings and equipment only the yearly depreciation counts.
    :param foreign_costs: What did research and software development done outside the United States cost, employees and contractors included? (also when a U.S. firm is paid for work that its people do abroad)
    :param spread_domestic: Does the company elect to spread its U.S. research costs over 60 months instead of deducting them at once?
    :param months_used: If it spreads them over 60 months: how many months of this year count, from the month in which the research was first of use?
    :param old_unamortized: How much U.S. research cost from tax years 2022 to 2024 was still on the books and not deducted when the first tax year after 2024 began? (the same amount in the second year; $0 if the returns of those years were amended to deduct it)
    :param catch_up: What did the company choose for those older costs?
    :param go_on_amount: If it goes on as before: how much of those older costs does this year bring under the old schedule (the law research_spread works that out from the costs of each year)?
    :param is_first_year: Is this the first tax year that began after December 31, 2024?
    :param is_second_year: Is this the second such year?
    :param carried_losses: How much net operating loss (from years after 2017) does the company carry into this year, as far as no other limit applies?
    :param average_receipts: What were the company's average yearly gross receipts, less returns, in the three tax years before this one? Companies under common control count together, and so does a predecessor; if it is younger than three years, take only the years it existed, and scale a short year up to 12 months.

    Not covered:
        Spreading domestic costs over more than 60 months, which the company may also choose
        What counts as research: development of any software does, other work has a definition of its own; and land, buildings and equipment
        Later years of the foreign costs, which bring one fifteenth each and the rest in the sixteenth year
        The tax years that began in 2022, 2023 and 2024, in which domestic research had to be spread over five years, and those before 2022, in which it could be deducted at once
        Amending the returns of 2022 to 2024, which small companies could choose until July 6, 2026
        The reduction of the deduction by the research credit (26 U.S.C. § 280C(c); deduction_cut in research_credit has the amount, to be taken off the domestic costs), the limit on losses after a change of owners (see loss_limit), interest limits, and State tax
        Short tax years, losses from years before 2018, and foreign research done for or by a related company
    """
    return Facts("research_costs", {"year_begins": year_begins, "receipts": receipts, "other_costs": other_costs, "domestic_costs": domestic_costs, "foreign_costs": foreign_costs, "spread_domestic": spread_domestic, "months_used": months_used, "old_unamortized": old_unamortized, "catch_up": catch_up, "go_on_amount": go_on_amount, "is_first_year": is_first_year, "is_second_year": is_second_year, "carried_losses": carried_losses, "average_receipts": average_receipts})


def research_credit(
    *,
    year_begins: Optional[Date] = None,
    wages: Optional[Money] = None,
    supplies: Optional[Money] = None,
    contractors: Optional[Money] = None,
    spent_before: Optional[Money] = None,
    gap_year: Optional[YesNo] = None,
    average_receipts_4: Optional[Money] = None,
    early_years: Optional[YesNo] = None,
    simple_method: Optional[YesNo] = None,
    lower_credit: Optional[YesNo] = None,
    receipts_year: Optional[Money] = None,
    receipts_long_ago: Optional[YesNo] = None,
    elections_before: Optional[Number] = None,
    is_corporation_c: Optional[YesNo] = None,
    credit_unused: Optional[Money] = None,
) -> Facts:
    """The research credit, and payroll tax for startups (United States).

    What people ask, and the names of the answers:
        How large is our R&D credit?  ->  credit, qualified_costs
        We make no profit. Is the credit worth anything?  ->  payroll_offset, may_offset
        Regular or simplified method?  ->  regular_credit, simple_credit
        Should we elect the reduced credit under section 280C(c)?  ->  credit, credit_given_up, deduction_cut
        Do our contractors count?  ->  contract_part

    Leave out what is not known; never guess.

    :param year_begins: On which date did the company's tax year begin?
    :param wages: What did the company pay in wages (Form W-2, box 1) for people who did, directly supervised or directly supported qualified research in the United States? Count only the part of their time spent on it, but the whole wage of somebody who spent at least 80 percent on it. Qualified research is experimenting to make a product, process or software new or better in function; not work after commercial production began, adapting to one customer, copying, routine tests, market research, style, or work that a customer or a grant pays for, and mostly not software for internal use.
    :param supplies: What did it spend on supplies used in that research, and on cloud computers rented for it? (no equipment, land or buildings)
    :param contractors: What did it pay to contractors and firms for such research done in the United States (without your employees)? Give the full amount: the law itself counts only 65 percent of it.
    :param spent_before: What were the qualified research costs of the three tax years before this one, all together (the sum, not the average; payments to contractors at 65 percent)?
    :param gap_year: Was there any year among the last three without qualified research costs (also because the company did not exist yet)?
    :param average_receipts_4: What were the company's average yearly gross receipts in the four tax years before this one?
    :param early_years: Is this one of the company's first five tax years with qualified research costs? (years without such costs do not count)
    :param simple_method: Does the company choose the simplified method (Form 6765, section B)?
    :param lower_credit: Does the company elect the reduced credit of section 280C(c) on its return (on time; it cannot be taken back)? The credit is then smaller by the corporate tax rate, 21 percent, and the deduction for research costs is not cut.
    :param receipts_year: What are the company's gross receipts for this tax year? (interest from the bank counts too, and so do the receipts of companies under common control)
    :param receipts_long_ago: Did the company have any gross receipts, even a little interest, in a tax year before the five-year period that ends with this year? (for tax year 2026: in 2021 or earlier)
    :param elections_before: In how many earlier years did the company, or one that counts as one with it, already use the credit against payroll tax?
    :param is_corporation_c: Is the company a C corporation?
    :param credit_unused: How much of the credit is left after the income tax of this year (all of it if the company owes no income tax)?

    Not covered:
        What qualified research is: new or better function, a technical uncertainty and a process of experiments, done in the United States, not paid for by somebody else; and research for internal software, which has a higher bar
        The base for companies in their sixth year with research costs and later, and the limit of 16 percent
        What the whole credit costs in deductions for tax years before 2025, which was mostly nothing for 2022 to 2024 and the amount of the credit before (26 U.S.C. § 280C(c)(1) as it stood then); groups of companies that count as one, and payments to universities or for energy research
        Which payroll taxes the credit is used against, and in which quarter (26 U.S.C. § 3111(f)); records and forms
    """
    return Facts("research_credit", {"year_begins": year_begins, "wages": wages, "supplies": supplies, "contractors": contractors, "spent_before": spent_before, "gap_year": gap_year, "average_receipts_4": average_receipts_4, "early_years": early_years, "simple_method": simple_method, "lower_credit": lower_credit, "receipts_year": receipts_year, "receipts_long_ago": receipts_long_ago, "elections_before": elections_before, "is_corporation_c": is_corporation_c, "credit_unused": credit_unused})


def research_spread(
    *,
    cost: Optional[Money] = None,
    abroad: Optional[YesNo] = None,
    cost_year: Optional[Number] = None,
    tax_year: Optional[Number] = None,
    old_choice: Optional[Literal["nothing was chosen, they go on over five years", "the rest was deducted in the first tax year after 2024", "the rest was deducted in halves in the first two tax years after 2024", "the old returns were amended to deduct them at once"]] = None,
    spread_chosen: Optional[YesNo] = None,
) -> Facts:
    """Research and software costs of one year: what they bring this year and what is left (United States).

    What people ask, and the names of the answers:
        How much of our research and software costs of earlier years can we deduct this year?  ->  spread_deduction, spread_left
        What is still left to deduct of the software costs that we had to spread?  ->  spread_left

    Leave out what is not known; never guess.

    :param cost: How much research and software development cost was paid or incurred in that one tax year? Take the United States and foreign countries apart, and each year by itself.
    :param abroad: Was the work done outside the United States? Puerto Rico and the other U.S. possessions count as the United States: no.
    :param cost_year: In which tax year was it paid or incurred? Give the calendar year in which that tax year began, such as 2023.
    :param tax_year: For which tax year is the deduction asked? Give the calendar year in which it begins, such as 2026.
    :param old_choice: What did the company choose in 2025 for its U.S. costs of 2022 to 2024? If it chose nothing or the cost is from another year or from abroad, take the first.
    :param spread_chosen: Did the company elect to spread its U.S. costs from 2025 on over 60 months or more, or over ten years? If nobody chose that: no.

    Not covered:
        Spreading U.S. costs of 2025 and later by choice (section 174A(c), or ten years under section 59(e)); the law research_costs has the first year of it
        Short tax years; the smaller deduction where the research credit is claimed (section 280C); sale or end of the business (section 174(d): the spreading goes on)
        Who may amend old returns (only companies under the receipts line of section 448(c), by July 4, 2026)
    """
    return Facts("research_spread", {"cost": cost, "abroad": abroad, "cost_year": cost_year, "tax_year": tax_year, "old_choice": old_choice, "spread_chosen": spread_chosen})


def resale(
    *,
    affiliate: Optional[YesNo] = None,
    reporting: Optional[YesNo] = None,
    reports_complete: Optional[YesNo] = None,
    shell: Optional[YesNo] = None,
    shell_cured: Optional[YesNo] = None,
    how_got: Optional[Literal["bought or granted as stock", "converted from other securities of the company with nothing added, such as a SAFE, a note or preferred stock", "a cashless exercise of a warrant that was bought", "an exercise of an employee option"]] = None,
    paid_on: Optional[Date] = None,
    first_paid_on: Optional[Date] = None,
    resale_on: Optional[Date] = None,
    selling: Optional[Number] = None,
    outstanding: Optional[Number] = None,
    weekly_volume: Optional[Number] = None,
    sold_before: Optional[Number] = None,
    price_of_all: Optional[Money] = None,
    proper_manner: Optional[YesNo] = None,
    form_144: Optional[YesNo] = None,
) -> Facts:
    """Reselling restricted stock under Rule 144 (United States).

    What people ask, and the names of the answers:
        When can I sell my startup shares?  ->  first_day, may_sell
        How many shares can a founder sell after the IPO?  ->  volume_limit, form_144_needed
        How many more shares can an affiliate sell now?  ->  shares_left, volume_limit
        Does the time I held my option or my SAFE count?  ->  held_from

    Leave out what is not known; never guess.

    :param affiliate: Is the seller an affiliate of the company, or were they one in the last three months (a director, an executive officer or a large holder usually is)?
    :param reporting: Has the company been subject to SEC reporting for at least 90 days (that is, is it public)?
    :param reports_complete: Has the company filed all its reports of the last 12 months, with their interactive data files (Form 8-K aside)? (for a company that does not report: is the information for dealers under Rule 15c2-11 public?)
    :param shell: Is the company, or was it ever, a shell: no or nominal operations, and no or nominal assets other than cash (for example before a SPAC merger)? A startup that really runs a business is not one, however small.
    :param shell_cured: If it was a shell: has it stopped being one, does it report and has it filed all reports of 12 months, and has a year passed since it filed Form 10 information?
    :param how_got: How did the seller get the shares? A warrant exercised for cash counts as the first option; shares from a stock split or dividend as the second; an employee option is the last one, also when exercised without cash.
    :param paid_on: On which date were the shares acquired from the company and fully paid (for an option: exercised and paid)? If the seller bought them from another holder: the last date on which the company or an affiliate of it (a director, an executive officer, a controlling holder) sold them; the time of outside holders since then counts.
    :param first_paid_on: On which date was the original security (the note, the SAFE, the preferred stock or the warrant) bought and fully paid?
    :param resale_on: On which date does the seller want to sell?
    :param selling: How many shares of the class does the seller want to sell, counting those sold in the last three months? Add sales by a spouse or relatives in the same home, by trusts, estates and companies in which they hold 10 percent or more or that they manage as trustee, and by people to whom the seller gave shares in the last six months (one year if the company does not report). Leave out shares sold under a registration statement, under Regulation A, abroad under Regulation S, or privately.
    :param outstanding: How many shares of the class are outstanding, by the company's latest published report?
    :param weekly_volume: How many shares of the class were traded per week on average in the four calendar weeks before Form 144 is filed, or before the order if none is needed (0 if it is not listed)?
    :param sold_before: How many shares of the class did the seller, with the relatives, trusts, companies and recipients of gifts that count with them, already sell in the three months before the day of the sale (0 if none)?
    :param price_of_all: What is the total price of those shares, those of the last three months included?
    :param proper_manner: Is the sale made in an ordinary broker's trade, with a market maker or as a riskless principal trade, without looking for buyers and without paying anybody more than the usual commission?
    :param form_144: Has the seller filed Form 144, at the latest when the order is placed?

    Not covered:
        Limits by contract: lock-up agreements, rights of first refusal, bylaws and the insider trading policy of the company, which often matter more
        Other ways to resell a private company's shares, such as sales to accredited investors under section 4(a)(7) or privately between holders
        Payment with a promissory note, gifts, trusts, estates, pledges, holding companies and mergers, for which the time of holding is counted in special ways
        Debt securities; persons who sell together; volume reported under a consolidated plan; and Rule 701 shares after an IPO, for which some conditions fall away
        State law on resales, and the sale of shares that were registered
    """
    return Facts("resale", {"affiliate": affiliate, "reporting": reporting, "reports_complete": reports_complete, "shell": shell, "shell_cured": shell_cured, "how_got": how_got, "paid_on": paid_on, "first_paid_on": first_paid_on, "resale_on": resale_on, "selling": selling, "outstanding": outstanding, "weekly_volume": weekly_volume, "sold_before": sold_before, "price_of_all": price_of_all, "proper_manner": proper_manner, "form_144": form_144})


def small_offering(
    *,
    uses_reg_d: Optional[YesNo] = None,
    first_sale: Optional[Date] = None,
    due_day_holiday: Optional[YesNo] = None,
    today: Optional[Date] = None,
    form_filed: Optional[YesNo] = None,
    form_filed_on: Optional[Date] = None,
    still_selling: Optional[YesNo] = None,
    last_notice_on: Optional[Date] = None,
    amended: Optional[YesNo] = None,
    mistake: Optional[YesNo] = None,
    amount_filed: Optional[Money] = None,
    amount_now: Optional[Money] = None,
    other_change: Optional[YesNo] = None,
    enjoined: Optional[YesNo] = None,
    sec_relief: Optional[YesNo] = None,
    this_offering: Optional[Money] = None,
    counted_before: Optional[Money] = None,
    reports_to_sec: Optional[YesNo] = None,
    is_fund: Optional[YesNo] = None,
    no_plan: Optional[YesNo] = None,
    bad_actor_present: Optional[YesNo] = None,
    offered_publicly: Optional[YesNo] = None,
    resale_care: Optional[YesNo] = None,
    state_way: Optional[Literal["registered in every State of sale, with a disclosure document delivered before the sale", "registered in at least one State, with that document delivered to every buyer before the sale, also in States without such a procedure", "a State exemption that allows public offers, with sales to accredited investors only", "none of these"]] = None,
) -> Facts:
    """Small offerings under Rule 504 (United States).

    What people ask, and the names of the answers:
        Can we raise money from many people who are not accredited, without going public?  ->  exempt_504, limit_left
        How much can we still raise under Rule 504?  ->  limit_left
        May we advertise a small offering?  ->  may_go_public
        Must we file Form D for it?  ->  file_form_d, form_due

    Leave out what is not known; never guess.

    :param uses_reg_d: Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.)
    :param first_sale: On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)?
    :param due_day_holiday: Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday?
    :param today: What is the date today?
    :param form_filed: Has the company filed Form D for this round?
    :param form_filed_on: On which date was it filed?
    :param still_selling: Is the company still selling in the same offering?
    :param last_notice_on: On which date was the last Form D or amendment for this offering filed?
    :param amended: Has an amendment been filed since the change?
    :param mistake: Is there a material mistake in the Form D that was filed?
    :param amount_filed: What total offering amount does the last filing give?
    :param amount_now: What is the total offering amount now?
    :param other_change: Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent.
    :param enjoined: Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D?
    :param sec_relief: Has the SEC decided, for good cause, that the exemption need not be denied?
    :param this_offering: How much does the company get in this offering in all: cash, and the value of property, services, notes and cancelled debt?
    :param counted_before: How much did the company sell under Rule 504, or in breach of the registration rule, in the 12 months before this offering began and during it? (sales under Rule 506, Rule 701 or Regulation Crowdfunding do not count)
    :param reports_to_sec: Does the company have to file reports with the SEC under the Exchange Act?
    :param is_fund: Is the company an investment company under the Investment Company Act? (a fund that relies on section 3(c)(1) or 3(c)(7) is not)
    :param no_plan: Is the company a shell: no specific plan, or only a plan to merge with some company not yet named?
    :param bad_actor_present: Is anybody who counts disqualified for a past securities conviction or order? Count the company, predecessors and affiliated issuers, directors, executive officers and other officers who take part, general partners and managing members, holders of 20 percent of the votes, promoters, paid finders, and a fund's manager. (work it out with the law bad_actor)
    :param offered_publicly: Is the offering made in public (posts, ads, press, open web pages, open events)? Filing Form D is not public, and neither is a demo day that keeps the limits of Rule 148.
    :param resale_care: Did the company ask the investors whether they buy for themselves, tell them in writing that resale is restricted, and put a legend on the securities?
    :param state_way: How does the offering follow State law?

    Not covered:
        State notice filings and fees (blue sky filings), which most states ask for after a Rule 506 round, often within 15 days as well
        Two or more days in a row on which the SEC is closed, and filing under a hardship exemption
        Fines and other action by the SEC for not filing, which do not depend on losing the exemption
        Offerings that ran across March 15, 2021, when the limit went from $5,000,000 to $10,000,000: this file goes by the day of the first sale; and first sales before January 20, 2017, when the limit was lower
        State registration, which federal law does not remove for Rule 504: every State in which a buyer lives must allow the sale (in California, its own exemptions)
        Written descriptions of old events that would disqualify somebody (see bad_actor), and small slips that § 230.508 forgives
        Whether two offerings close in time count as one (see two_rounds)
    """
    return Facts("small_offering", {"uses_reg_d": uses_reg_d, "first_sale": first_sale, "due_day_holiday": due_day_holiday, "today": today, "form_filed": form_filed, "form_filed_on": form_filed_on, "still_selling": still_selling, "last_notice_on": last_notice_on, "amended": amended, "mistake": mistake, "amount_filed": amount_filed, "amount_now": amount_now, "other_change": other_change, "enjoined": enjoined, "sec_relief": sec_relief, "this_offering": this_offering, "counted_before": counted_before, "reports_to_sec": reports_to_sec, "is_fund": is_fund, "no_plan": no_plan, "bad_actor_present": bad_actor_present, "offered_publicly": offered_publicly, "resale_care": resale_care, "state_way": state_way})


def private_round(
    *,
    uses_reg_d: Optional[YesNo] = None,
    first_sale: Optional[Date] = None,
    due_day_holiday: Optional[YesNo] = None,
    today: Optional[Date] = None,
    form_filed: Optional[YesNo] = None,
    form_filed_on: Optional[Date] = None,
    still_selling: Optional[YesNo] = None,
    last_notice_on: Optional[Date] = None,
    amended: Optional[YesNo] = None,
    mistake: Optional[YesNo] = None,
    amount_filed: Optional[Money] = None,
    amount_now: Optional[Money] = None,
    other_change: Optional[YesNo] = None,
    enjoined: Optional[YesNo] = None,
    sec_relief: Optional[YesNo] = None,
    route: Optional[Literal["Rule 506(b), the quiet round", "Rule 506(c), the public round"]] = None,
    public_offer: Optional[YesNo] = None,
    demo_day: Optional[YesNo] = None,
    demo_day_rules: Optional[YesNo] = None,
    unaccredited_90: Optional[Number] = None,
    unaccredited: Optional[Number] = None,
    can_judge: Optional[YesNo] = None,
    papers_given: Optional[YesNo] = None,
    verified: Optional[YesNo] = None,
    resale_care: Optional[YesNo] = None,
    bad_actor_present: Optional[YesNo] = None,
) -> Facts:
    """Raising a private round under Rule 506 (United States).

    What people ask, and the names of the answers:
        Can I post about my round on X?  ->  stay_quiet, c_open, exempt_round
        Is our round exempt from registration?  ->  exempt_round, b_open, c_open
        Can friends and family who are not accredited invest?  ->  b_open, keep_to_35, inform
        How many more investors without accreditation can we take?  ->  plain_buyers_left, keep_to_35
        Can I pitch at a demo day?  ->  solicits
        Do I have to check that investors are accredited?  ->  verify
        Do the States have a say?  ->  states_kept_out
        What must I file after the round, and by when?  ->  file_form_d, form_due

    Leave out what is not known; never guess.

    :param uses_reg_d: Does the company rely on Rule 504, Rule 506(b) or Rule 506(c) for the round? (Most SAFE and priced rounds do. Regulation Crowdfunding, Regulation A, Regulation S, Rule 701 and section 4(a)(2) alone are not meant.)
    :param first_sale: On which date was the first investor bound to invest (the first signed SAFE, note or purchase agreement, even if the money arrives later or the round closes later)?
    :param due_day_holiday: Is the filing day (the 15th day, or the Monday after it if that is a weekend) a federal holiday?
    :param today: What is the date today?
    :param form_filed: Has the company filed Form D for this round?
    :param form_filed_on: On which date was it filed?
    :param still_selling: Is the company still selling in the same offering?
    :param last_notice_on: On which date was the last Form D or amendment for this offering filed?
    :param amended: Has an amendment been filed since the change?
    :param mistake: Is there a material mistake in the Form D that was filed?
    :param amount_filed: What total offering amount does the last filing give?
    :param amount_now: What is the total offering amount now?
    :param other_change: Has anything else in the notice changed, for example a new director, executive officer or promoter, or the exemption claimed? These changes do not count: addresses and roles of people already named, States of solicitation, revenues, the amount sold or left, the number of investors (unless more than 35 are now not accredited), a minimum investment that went up or fell by at most 10 percent, and commissions or payments to insiders that fell or rose by at most 10 percent.
    :param enjoined: Has a court ever enjoined the company, a predecessor or an affiliate for failing to file Form D?
    :param sec_relief: Has the SEC decided, for good cause, that the exemption need not be denied?
    :param route: Which exemption has the company chosen: Rule 506(b) (no public offer) or Rule 506(c) (public offer allowed, accredited investors only)?
    :param public_offer: Has anybody offered the round to the public for the company: a post on X or LinkedIn, an open web page, an advertisement, the press, a podcast, a newsletter, an open event? (messages only to investors whom the company already knew well enough to judge are not public, and neither is filing Form D)
    :param demo_day: Was the offer made only at a demo day with several companies, run by a college or university, a State or local government, a nonprofit, an angel group, an incubator or an accelerator? (an angel group is accredited investors who meet regularly and have set ways to decide, without ties to brokers or advisers; an event of a fund, a law firm or the company itself does not count)
    :param demo_day_rules: Did the event keep the limits: no advertising that names the offering; no advice, negotiation, finder pay or fees beyond reasonable costs for the host; only the fact, amount, type, purpose and unsold part of the offering mentioned; and online guests limited to people of the host, accredited investors, and people invited for their experience in investing or the industry?
    :param unaccredited_90: How many investors who are not accredited have bought from the company under Rule 506(b) in the last 90 days, this round included? (a husband and wife count once, and so do relatives in the same home; a company or trust in which they hold more than half does not count again; an entity formed to invest here counts by its owners) (Total within any 90 days in a row, which can touch 4 calendar months.)
    :param unaccredited: How many investors in this round are not accredited? (the law accredited settles it for each; directors and executive officers of the company are accredited whatever they earn)
    :param can_judge: Can every investor who is not accredited judge the merits and the risks, alone or with an adviser named in writing who discloses all ties and is no officer, director, employee, affiliate or 10 percent holder of the company?
    :param papers_given: Did each investor who is not accredited get the disclosure that Rule 502(b) asks for before buying (a document like a Regulation A offering circular, with financial statements)?
    :param verified: Did the company take reasonable steps to verify that every investor is accredited, and not only have them tick a box? Enough are tax forms of the last two years; bank statements and a credit report of the last three months; a letter of the last three months from a broker-dealer, an SEC-registered adviser, a lawyer or a CPA; or an earlier check within five years with a new written confirmation.
    :param resale_care: Did the company ask the investors whether they buy for themselves, tell them in writing that resale is restricted, and put a legend on the securities?
    :param bad_actor_present: Is anybody who counts disqualified for a past securities conviction or order? Count the company, predecessors and affiliated issuers, directors, executive officers and other officers who take part, general partners and managing members, holders of 20 percent of the votes, promoters, paid finders, and a fund's manager. (work it out with the law bad_actor)

    Not covered:
        State notice filings and fees (blue sky filings), which most states ask for after a Rule 506 round, often within 15 days as well
        Two or more days in a row on which the SEC is closed, and filing under a hardship exemption
        Fines and other action by the SEC for not filing, which do not depend on losing the exemption
        Section 4(a)(2) without Rule 506, and the other exemptions: Rule 504 (small_offering) and Regulation Crowdfunding (crowdfunding)
        Whether rounds close in time count as one offering (see two_rounds)
        The reasonable belief of the company that a buyer is accredited, able to judge or within the limit of 35, which can also be enough
        Who is disqualified for the past, which bad_actor works out
        The content of the disclosure for buyers without accreditation, and the ways of verifying that Rule 506(c) accepts in every case
        State notice filings and fees; the rules against fraud, which apply to every exempt round; and who may be paid for finding investors
        What counts as an offer to the public: whether an earlier relationship with the reader makes a message private is a question of fact
    """
    return Facts("private_round", {"uses_reg_d": uses_reg_d, "first_sale": first_sale, "due_day_holiday": due_day_holiday, "today": today, "form_filed": form_filed, "form_filed_on": form_filed_on, "still_selling": still_selling, "last_notice_on": last_notice_on, "amended": amended, "mistake": mistake, "amount_filed": amount_filed, "amount_now": amount_now, "other_change": other_change, "enjoined": enjoined, "sec_relief": sec_relief, "route": route, "public_offer": public_offer, "demo_day": demo_day, "demo_day_rules": demo_day_rules, "unaccredited_90": unaccredited_90, "unaccredited": unaccredited, "can_judge": can_judge, "papers_given": papers_given, "verified": verified, "resale_care": resale_care, "bad_actor_present": bad_actor_present})


def team_equity(
    *,
    public_reporting: Optional[YesNo] = None,
    offered_before: Optional[YesNo] = None,
    company_is_fund: Optional[YesNo] = None,
    written_plan: Optional[YesNo] = None,
    receiver: Optional[Literal["an employee, an officer or a director", "a consultant or an adviser who is a person", "a company that gives advice or services", "an investor or somebody else"]] = None,
    raises_capital: Optional[YesNo] = None,
    plan_copy: Optional[YesNo] = None,
    price_12: Optional[Money] = None,
    shares_12: Optional[Number] = None,
    balance_assets: Optional[Money] = None,
    class_outstanding: Optional[Number] = None,
    full_disclosure: Optional[YesNo] = None,
) -> Facts:
    """Stock and options for the team under Rule 701 (United States).

    What people ask, and the names of the answers:
        We granted a lot of options this year. Are we still within Rule 701?  ->  within_limits, exempt_701
        How much may we grant in twelve months?  ->  price_limit, share_limit
        How many more shares can we grant now? (the limit that leaves the most room counts)  ->  room_shares, room_money, within_limits
        Do we have to show employees our financial statements?  ->  disclose_fully
        How much more can we grant before we must hand out our financial statements?  ->  room_plain
        Can we pay an adviser or an agency in stock?  ->  person_can

    Leave out what is not known; never guess.

    :param public_reporting: Does the company have to file reports with the SEC under the Exchange Act (is it public)?
    :param offered_before: If the company reports to the SEC: were these grants offered before it began to?
    :param company_is_fund: Is the company registered as an investment company, or does it have to register as one? (a fund that uses section 3(c)(1) or 3(c)(7) does not)
    :param written_plan: Are the grants made under a written equity plan or a written contract about pay?
    :param receiver: Who gets the grant? Employees, officers, directors and general partners of a parent, of a majority-owned subsidiary, or of another such subsidiary of the parent count like those of the company; so do insurance agents who work only for it, family who get the grant from such a person by gift or divorce, and former staff if the offer was made while they still worked there.
    :param raises_capital: Are the consultant's services about raising money or promoting the company's stock?
    :param plan_copy: Did the person get a copy of the plan or the contract?
    :param price_12: Add up all grants of any 12 months in a row, taking the 12 months with the highest sum: options at exercise price times number of shares, on the day of the grant, vested or not; stock at the price paid, and stock and RSUs given for work at the value of the shares. Leave out grants made under another exemption, such as Rule 506. What is the total? (Total within any 365 days in a row, which can touch 2 calendar years.)
    :param shares_12: How many shares of the class do those grants of 12 months cover, vested or not? (Total within any 365 days in a row, which can touch 2 calendar years.)
    :param balance_assets: What are the total assets in the company's latest balance sheet (not older than the end of its last fiscal year)?
    :param class_outstanding: How many shares of the class are outstanding on the date of that balance sheet (with convertible preferred and exercisable warrants counted as converted, but not options granted under Rule 701)?
    :param full_disclosure: Did everybody get the plan summary, the risk factors and financial statements not older than 180 days, a reasonable time before the sale (for options: before the exercise)?

    Not covered:
        Plans whose real purpose is to raise money, for which the rule is not meant
        State law on grants, such as section 25102(o) of the California Corporations Code with its own limits and notice
        Options as derivative securities in the count of outstanding shares, plans of a parent, and deferred compensation
        Other exemptions that remain when Rule 701 fails, such as Rule 506 for accredited executives; and the right of buyers to get their money back when none applies
        Resale of the shares (see resale) and what grants do to taxes (see iso, option_price and election_83b)
        Whether the greatest of the three limits can be compared at all when two are in dollars and one is in shares: this file reads the rule as met when any one of them is met
    """
    return Facts("team_equity", {"public_reporting": public_reporting, "offered_before": offered_before, "company_is_fund": company_is_fund, "written_plan": written_plan, "receiver": receiver, "raises_capital": raises_capital, "plan_copy": plan_copy, "price_12": price_12, "shares_12": shares_12, "balance_assets": balance_assets, "class_outstanding": class_outstanding, "full_disclosure": full_disclosure})


def election_83b(
    *,
    got: Optional[Literal["shares of stock", "an option that is not exercised yet", "a promise of shares later, such as an RSU"]] = None,
    at_risk: Optional[YesNo] = None,
    for_work: Optional[YesNo] = None,
    transferred_on: Optional[Date] = None,
    last_day_holiday: Optional[YesNo] = None,
    election_sent: Optional[YesNo] = None,
    election_on: Optional[Date] = None,
    election_today: Optional[Date] = None,
    paid: Optional[Money] = None,
    value_then: Optional[Money] = None,
    vested_on: Optional[Date] = None,
    value_vested: Optional[Money] = None,
) -> Facts:
    """The section 83(b) election (United States).

    What people ask, and the names of the answers:
        Do I have to file an 83(b) election, and by when?  ->  can_elect, election_due, still_time
        What happens if I miss it?  ->  income_later, holding_from
        What does the election cost me today?  ->  income_now
        When does my holding period start?  ->  holding_from
        I paid full value for my founder shares. Do I still need the election?  ->  can_elect, income_later

    Leave out what is not known; never guess.

    :param got: What did the person get: actual shares (also by exercising an option early), an option not yet exercised, or an RSU?
    :param at_risk: On the day the person got the shares: could they still lose them, or have to sell them back at cost, by leaving (are they unvested)? A right of first refusal, or a right of the company to buy at full value, is no such risk.
    :param for_work: Did the person get the shares in connection with their work, founders included?
    :param transferred_on: On which date did the person get the shares (the day of the purchase or of the early exercise, not the day on which papers were scanned)?
    :param last_day_holiday: Is the last day (the 30th day, or the Monday after it if that is a weekend) a legal holiday in the District of Columbia, or in the whole State of the IRS office to which the election goes?
    :param election_sent: Has the person sent the election to the IRS?
    :param election_on: On which date was it filed (sent by certified mail, or submitted online)? It may also be a day before the shares were received.
    :param election_today: What is the date today?
    :param paid: What did the person pay for the shares, all together?
    :param value_then: What were the shares worth on the day the person got them, all together (as if there were no vesting)?
    :param vested_on: On which date did (or will) these shares vest?
    :param value_vested: What were (or could) these shares be worth on the day they vest, all together?

    Not covered:
        What the statement must contain, where it goes and the copy for the company (26 CFR § 1.83-2(c) to (e)), and proof of mailing under 26 U.S.C. § 7502
        How the income is taxed: rates, payroll taxes, withholding by the company and State tax
        Early exercise of incentive stock options, for which the election works for the alternative minimum tax only
        Vesting in parts: work out each part with its own date and value
        Other limits on shares that count as a risk of losing them, such as section 16(b), shares received for founders' older shares in a financing, and revoking an election, which needs the consent of the IRS
    """
    return Facts("election_83b", {"got": got, "at_risk": at_risk, "for_work": for_work, "transferred_on": transferred_on, "last_day_holiday": last_day_holiday, "election_sent": election_sent, "election_on": election_on, "election_today": election_today, "paid": paid, "value_then": value_then, "vested_on": vested_on, "value_vested": value_vested})


def startup_loss(
    *,
    loss: Optional[Money] = None,
    other_1244: Optional[Money] = None,
    joint: Optional[YesNo] = None,
    person_holder: Optional[YesNo] = None,
    issued_for: Optional[Literal["money or other property", "work", "other stock or securities, such as a note or a SAFE treated as a security"]] = None,
    domestic: Optional[YesNo] = None,
    raised: Optional[Money] = None,
    named: Optional[YesNo] = None,
    counting_rate: Optional[Number] = None,
    receipts_active: Optional[YesNo] = None,
    lost_money: Optional[YesNo] = None,
) -> Facts:
    """When a startup fails: ordinary losses under section 1244 (United States).

    What people ask, and the names of the answers:
        The round took the company over $1,000,000. Does my stock still count?  ->  counting_loss, is_1244, ordinary_loss
        My startup failed. How much of my loss can I deduct from my salary?  ->  ordinary_loss, capital_loss
        Is my stock section 1244 stock?  ->  is_1244, small_corporation

    Leave out what is not known; never guess.

    :param loss: How much did the person lose on the stock (what it cost less what they got; the whole cost if it is worthless)? Leave out money added later for which no shares were issued. If they gave property that was worth less than its cost for tax, take the value it had on that day in place of the cost.
    :param other_1244: How much other loss on section 1244 stock does the person report in the same year? ($0 if none)
    :param joint: Does the person file a joint return for the year?
    :param person_holder: Was the stock issued by the company directly to this person (or to a partnership of which they were a partner at that time)? Answer no for a trust, an estate or a corporation, and for stock got by gift, by inheritance or from another holder.
    :param issued_for: What did the person give the company for the stock? (an invention, code or equipment is other property)
    :param domestic: Is the company a corporation formed in the United States?
    :param raised: How much money and property had the company received for all its stock and as capital, from everybody, up to and including the issue of this stock? (loans do not count; property counts at what it cost for tax, less the debts that came with it)
    :param named: If the company passed $1,000,000 in the tax year of this issue: did it name these very shares as section 1244 stock in its records by the 15th day of the third month after that year (for no more than $1,000,000 less what it had received in earlier years)?
    :param counting_rate: If the company passed $1,000,000 in the tax year of this issue and named no shares: take $1,000,000 less what it had received for stock and as capital in earlier tax years, and divide it by all that it received for stock and as capital in that tax year. What is the result in hundredths of a percent? (5000 for one half, 3333 for one third; 0 if it had already passed $1,000,000 in an earlier tax year)
    :param receipts_active: In its last 5 tax years before the loss (or since it began, if it is younger), did more than half of the company's gross receipts come from its business, and not from royalties, rents, dividends, interest, annuities or sales of securities (of which only the gain counts)?
    :param lost_money: Over those years, were the company's deductions higher than its gross income? (leave out losses carried from other years and the special deduction for dividends received)

    Not covered:
        Shares issued early in the tax year in which a later issue took the company over $1,000,000: this file goes by what had come in up to the issue, as the statute says, while the regulation shares the $1,000,000 out among all shares of that tax year (26 CFR § 1.1244(c)-2(b)(3)(iii))
        When stock is worthless, and in which year the loss belongs
        A loss on a SAFE or a note that never became stock, and stock got in a reorganization or as a split of older stock
        The yearly limit of $3,000 for capital losses against other income, limits on business losses, and State tax
    """
    return Facts("startup_loss", {"loss": loss, "other_1244": other_1244, "joint": joint, "person_holder": person_holder, "issued_for": issued_for, "domestic": domestic, "raised": raised, "named": named, "counting_rate": counting_rate, "receipts_active": receipts_active, "lost_money": lost_money})


def warn(
    *,
    workforce: Optional[Number] = None,
    aggregate_hours: Optional[YesNo] = None,
    site_staff: Optional[Number] = None,
    losses_30: Optional[Number] = None,
    losses_90: Optional[Number] = None,
    shutdown: Optional[YesNo] = None,
    separate_causes: Optional[YesNo] = None,
    natural_disaster: Optional[YesNo] = None,
    unforeseeable: Optional[YesNo] = None,
    notice_days: Optional[Number] = None,
    notice_practicable: Optional[YesNo] = None,
    days_employed: Optional[Number] = None,
    site_state: Optional[Literal["Delaware, New Jersey or Pennsylvania", "Louisiana, Mississippi or Texas", "Kentucky, Michigan, Ohio or Tennessee", "Arkansas, Iowa, Minnesota, Missouri, Nebraska, North Dakota or South Dakota", "Alaska, Arizona, California, Hawaii, Idaho, Montana, Nevada, Oregon or Washington", "Colorado, Kansas, New Mexico, Oklahoma, Utah or Wyoming", "another State"]] = None,
    own_last_day: Optional[Date] = None,
    workdays: Optional[Number] = None,
    daily_pay: Optional[Money] = None,
    notice_given_on: Optional[Date] = None,
    first_loss_on: Optional[Date] = None,
    paid_in_time: Optional[YesNo] = None,
) -> Facts:
    """Worker Adjustment and Retraining Notification Act (United States).

    What people ask, and the names of the answers:
        Do we have to give notice of this layoff?  ->  give_notice, notice_required
        How many more people can we let go before notice is due?  ->  losses_left, losses_trigger, losses_counted
        From which day may the jobs end, and by when must the notice go out?  ->  first_end_day, last_notice_day
        What can the local government claim from us?  ->  civil_penalty
        Is this layoff illegal?  ->  give_notice
        What am I owed because there was no notice?  ->  back_pay, violation_days, calendar_days
        For which days is back pay due?  ->  pay_from, pay_until, calendar_days

    Leave out what is not known; never guess.

    :param workforce: How many people does the company employ, at all its sites together, on the day on which the notice is due, not counting part-timers? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count people on leave, and those on a temporary layoff who expect to be called back.)
    :param aggregate_hours: Counting part-timers, are there at least 100 people who together work at least 4,000 hours a week, without overtime?
    :param site_staff: How many people work at the site on the day on which the notice is due, not counting part-timers? (A site is one place or neighboring buildings; places apart are one site only if they share staff, equipment and purpose. Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Remote and travelling staff count at the site to which they report.)
    :param losses_30: How many people at the site (no part-timers) lose their jobs within any 30 days? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 30 days in a row, which can touch 3 calendar months.)
    :param losses_90: How many people at the site (no part-timers) lose their jobs within any 90 days, all rounds together? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 90 days in a row, which can touch 4 calendar months.)
    :param shutdown: Do these job losses come from shutting down the site, or a separate building or unit within it (a product, an operation or a function of its own), for good or for a time? (It is a shutdown even if a few people stay on; cuts spread over units that go on are not.)
    :param separate_causes: Can the employer show that the rounds of job losses have separate and distinct causes, and were not split up to get around the law?
    :param natural_disaster: Is a natural disaster, such as a flood, an earthquake, a drought or a storm, the direct cause? (A pandemic is not one, and an indirect effect, such as lost customers after a storm elsewhere, does not count.)
    :param unforeseeable: Was it caused by business circumstances that could not reasonably be foreseen 60 days before: something sudden and outside the employer's control, such as the loss of a main contract, a strike at a main supplier, a sudden slump or a closing ordered by the government? (Not a decline that could be seen coming.)
    :param notice_days: How many calendar days of written notice were given before the job ended, to the employee or to the union that represents them (for an employer: the shortest notice that anybody got)? (Pay in place of notice is not notice.) In days.
    :param notice_practicable: Was as much notice given as was practicable, with a short statement of the reason for giving less?
    :param days_employed: For how many calendar days had this employee been employed, from the first day to the last? In days.
    :param site_state: In which State is the site? (The federal courts there decide whether back pay counts working days or calendar days.)
    :param own_last_day: On what day did this employee work last?
    :param workdays: On how many days of the stretch of missing notice would this employee have worked? The stretch begins on the day AFTER the last day of work and has as many days as notice is missing: at most 60, and at most half of the days of employment (pay_from and pay_until give it). In a table, for no notice at all: workdays(last_day + 1, last_day + 60). At five days a week that is 42 after a Friday and up to 44 after another day. In days.
    :param daily_pay: What was this employee's regular pay for one day (the higher of the last rate and the average over the last three years)?
    :param notice_given_on: On what day does the written notice reach the employees, or the union that represents them? (For a plan: the day on which you want to give it.)
    :param first_loss_on: On what day is the last day of employment of the first person of this round? (Each later round needs its own full notice: ask again with its first day.)
    :param paid_in_time: Did the employer pay everybody the full back pay and benefits within three weeks of ordering the layoff?

    Not covered:
        The faltering-company exception (section 2102(b)(1)), strikes and lockouts, sales of a business, temporary projects, layoffs that turn out longer than six months
        Benefits owed besides back pay, and payments that reduce what is owed (section 2104(a)(1)(B) and (a)(2))
        Which of the two ways of counting days a court follows in the States of the First, Second, Fourth, Seventh, Eleventh and D.C. Circuits, whose courts of appeals are not known here to have decided it: most courts count working days, which gives the lower end of the range
        To whom the notice must go besides the employees (the state and the chief local official), and what it must say
        Government employers, who are not covered; a court's power to reduce the amount if the employer acted in good faith (section 2104(a)(4))
        Rounds that together come to exactly the minimum number: the statute says exceed, the regulation says reach, and this file follows the regulation
    """
    return Facts("warn", {"workforce": workforce, "aggregate_hours": aggregate_hours, "site_staff": site_staff, "losses_30": losses_30, "losses_90": losses_90, "shutdown": shutdown, "separate_causes": separate_causes, "natural_disaster": natural_disaster, "unforeseeable": unforeseeable, "notice_days": notice_days, "notice_practicable": notice_practicable, "days_employed": days_employed, "site_state": site_state, "own_last_day": own_last_day, "workdays": workdays, "daily_pay": daily_pay, "notice_given_on": notice_given_on, "first_loss_on": first_loss_on, "paid_in_time": paid_in_time})


def cal_warn(
    *,
    workforce: Optional[Number] = None,
    aggregate_hours: Optional[YesNo] = None,
    site_staff: Optional[Number] = None,
    losses_30: Optional[Number] = None,
    losses_90: Optional[Number] = None,
    shutdown: Optional[YesNo] = None,
    separate_causes: Optional[YesNo] = None,
    natural_disaster: Optional[YesNo] = None,
    unforeseeable: Optional[YesNo] = None,
    notice_days: Optional[Number] = None,
    notice_practicable: Optional[YesNo] = None,
    days_employed: Optional[Number] = None,
    site_state: Optional[Literal["Delaware, New Jersey or Pennsylvania", "Louisiana, Mississippi or Texas", "Kentucky, Michigan, Ohio or Tennessee", "Arkansas, Iowa, Minnesota, Missouri, Nebraska, North Dakota or South Dakota", "Alaska, Arizona, California, Hawaii, Idaho, Montana, Nevada, Oregon or Washington", "Colorado, Kansas, New Mexico, Oklahoma, Utah or Wyoming", "another State"]] = None,
    own_last_day: Optional[Date] = None,
    workdays: Optional[Number] = None,
    daily_pay: Optional[Money] = None,
    notice_given_on: Optional[Date] = None,
    first_loss_on: Optional[Date] = None,
    paid_in_time: Optional[YesNo] = None,
    site_persons: Optional[Number] = None,
    ca_laid_off: Optional[Number] = None,
    moves_away: Optional[YesNo] = None,
    ceases: Optional[YesNo] = None,
    calamity: Optional[YesNo] = None,
    capital_sought: Optional[YesNo] = None,
    ordered_on: Optional[Date] = None,
    ca_layoff_day: Optional[Date] = None,
    automation: Optional[YesNo] = None,
    automation_stated: Optional[YesNo] = None,
    ca_daily_pay: Optional[Money] = None,
    half_year: Optional[YesNo] = None,
    paid_in_three_weeks: Optional[YesNo] = None,
) -> Facts:
    """California WARN Act (California, United States).

    What people ask, and the names of the answers:
        Do we have to give notice of this layoff in California?  ->  ca_give_notice, ca_notice, ca_notice_by, give_notice, notice_required
        We are replacing people with AI: what must the layoff notice say?  ->  say_automation, ca_give_notice
        What am I owed because California notice was not given?  ->  ca_back_pay, ca_missing
        What can the state fine us for a late notice?  ->  ca_civil_penalty

    Leave out what is not known; never guess.

    :param workforce: How many people does the company employ, at all its sites together, on the day on which the notice is due, not counting part-timers? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count people on leave, and those on a temporary layoff who expect to be called back.)
    :param aggregate_hours: Counting part-timers, are there at least 100 people who together work at least 4,000 hours a week, without overtime?
    :param site_staff: How many people work at the site on the day on which the notice is due, not counting part-timers? (A site is one place or neighboring buildings; places apart are one site only if they share staff, equipment and purpose. Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Remote and travelling staff count at the site to which they report.)
    :param losses_30: How many people at the site (no part-timers) lose their jobs within any 30 days? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 30 days in a row, which can touch 3 calendar months.)
    :param losses_90: How many people at the site (no part-timers) lose their jobs within any 90 days, all rounds together? (Leave out anybody who averages under 20 hours a week or was employed for fewer than 6 of the last 12 months, even full-time. Count dismissals, layoffs of more than 6 months, and hours cut by more than half in each of 6 months; not people who quit, retired or were dismissed for cause, staff of another firm, or, when work is moved or merged, people who were offered a transfer within commuting distance or accepted one farther away, with a break of at most 6 months.) (Total within any 90 days in a row, which can touch 4 calendar months.)
    :param shutdown: Do these job losses come from shutting down the site, or a separate building or unit within it (a product, an operation or a function of its own), for good or for a time? (It is a shutdown even if a few people stay on; cuts spread over units that go on are not.)
    :param separate_causes: Can the employer show that the rounds of job losses have separate and distinct causes, and were not split up to get around the law?
    :param natural_disaster: Is a natural disaster, such as a flood, an earthquake, a drought or a storm, the direct cause? (A pandemic is not one, and an indirect effect, such as lost customers after a storm elsewhere, does not count.)
    :param unforeseeable: Was it caused by business circumstances that could not reasonably be foreseen 60 days before: something sudden and outside the employer's control, such as the loss of a main contract, a strike at a main supplier, a sudden slump or a closing ordered by the government? (Not a decline that could be seen coming.)
    :param notice_days: How many calendar days of written notice were given before the job ended, to the employee or to the union that represents them (for an employer: the shortest notice that anybody got)? (Pay in place of notice is not notice.) In days.
    :param notice_practicable: Was as much notice given as was practicable, with a short statement of the reason for giving less?
    :param days_employed: For how many calendar days had this employee been employed, from the first day to the last? In days.
    :param site_state: In which State is the site? (The federal courts there decide whether back pay counts working days or calendar days.)
    :param own_last_day: On what day did this employee work last?
    :param workdays: On how many days of the stretch of missing notice would this employee have worked? The stretch begins on the day AFTER the last day of work and has as many days as notice is missing: at most 60, and at most half of the days of employment (pay_from and pay_until give it). In a table, for no notice at all: workdays(last_day + 1, last_day + 60). At five days a week that is 42 after a Friday and up to 44 after another day. In days.
    :param daily_pay: What was this employee's regular pay for one day (the higher of the last rate and the average over the last three years)?
    :param notice_given_on: On what day does the written notice reach the employees, or the union that represents them? (For a plan: the day on which you want to give it.)
    :param first_loss_on: On what day is the last day of employment of the first person of this round? (Each later round needs its own full notice: ask again with its first day.)
    :param paid_in_time: Did the employer pay everybody the full back pay and benefits within three weeks of ordering the layoff?
    :param site_persons: What is the most people the site in California has employed at any time in the last 12 months? Count everybody: part-timers, and people hired a short time ago.
    :param ca_laid_off: How many people at the site are laid off for lack of work or money within any 30 days? Count part-timers, and furloughs however short; leave out who quits, retires or is dismissed for cause, and who worked there in fewer than 6 of the 12 months before the notice was due (60 days before the layoff). (Total within any 30 days in a row, which can touch 3 calendar months.)
    :param moves_away: Is all or nearly all of the site moving 100 miles or more away?
    :param ceases: Is the site stopping all or nearly all of its operations?
    :param calamity: Is it made necessary by a physical calamity (fire, earthquake) or an act of war? Lost customers or a bad market: no.
    :param capital_sought: Did the Employment Development Department determine that the employer was actively seeking capital or business that would have avoided this, and that giving notice would have cost it that money?
    :param ordered_on: On what day is (or was) the written notice to be given?
    :param ca_layoff_day: On what day does the layoff, move or closing take effect: the first day on which somebody is without work for it (for several rounds within 30 days, the day of the first round)?
    :param automation: Is it caused, wholly or in substantial part, by an AI system or other automation replacing jobs?
    :param automation_stated: Does the notice start with the words of section 1401(d), that it is for a technology displacement, and give the number, jobs and places of the automated positions, the functions automated and the kind of system?
    :param ca_daily_pay: What is this employee's pay for one day, at the final rate or at the average of the last three years, whichever is higher?
    :param half_year: Did this employee work for the employer in at least 6 of the 12 months before the notice was due (60 days before the layoff, not the day of the layoff)?
    :param paid_in_three_weeks: Did the employer pay every affected employee the full back pay and benefits within three weeks of ordering the layoff?

    Not covered:
        The faltering-company exception (section 2102(b)(1)), strikes and lockouts, sales of a business, temporary projects, layoffs that turn out longer than six months
        Benefits owed besides back pay, and payments that reduce what is owed (section 2104(a)(1)(B) and (a)(2))
        Which of the two ways of counting days a court follows in the States of the First, Second, Fourth, Seventh, Eleventh and D.C. Circuits, whose courts of appeals are not known here to have decided it: most courts count working days, which gives the lower end of the range
        To whom the notice must go besides the employees (the state and the chief local official), and what it must say
        Government employers, who are not covered; a court's power to reduce the amount if the employer acted in good faith (section 2104(a)(4))
        Rounds that together come to exactly the minimum number: the statute says exceed, the regulation says reach, and this file follows the regulation
        Work on projects under Wage Orders 11, 12 and 16, and seasonal work (section 1400.5(h))
        The other contents of the notice: rapid response services, CalFresh, contact details; copies to the state, the workforce board and the city and county
        The sections are cited with the letters that they have since January 1, 2027 (SB 951, Stats. 2026, Ch. 860); in 2026 the letters differ in part, and the rules used here are the same
        The value of lost benefits, and payments that reduce what is owed (section 1402(a)(2) and (c)); a court may also reduce a penalty for good faith (section 1405)
        Whether back pay counts calendar or working days: as for the federal act, this file counts each day of violation once, at the pay for one day
        Section 1402.5(d) takes mass layoffs out of the exception for capital by pointing to subdivision (d) of Section 1400; since 2027 that definition stands in section 1400.5(e). This file reads the old reference as meaning the same thing, and lets the exception reach a closing or a move even when 50 or more people lose their jobs by it; somebody else could read that differently
        The fine is for not telling the State and the local offices (section 1401(a)(2)); this file takes the notice as given to everybody on the same day
        Hours cut by more than half count as a loss of employment under the federal act, but not as a layoff in California; for such cases ask the two laws one at a time
    """
    return Facts("cal_warn", {"workforce": workforce, "aggregate_hours": aggregate_hours, "site_staff": site_staff, "losses_30": losses_30, "losses_90": losses_90, "shutdown": shutdown, "separate_causes": separate_causes, "natural_disaster": natural_disaster, "unforeseeable": unforeseeable, "notice_days": notice_days, "notice_practicable": notice_practicable, "days_employed": days_employed, "site_state": site_state, "own_last_day": own_last_day, "workdays": workdays, "daily_pay": daily_pay, "notice_given_on": notice_given_on, "first_loss_on": first_loss_on, "paid_in_time": paid_in_time, "site_persons": site_persons, "ca_laid_off": ca_laid_off, "moves_away": moves_away, "ceases": ceases, "calamity": calamity, "capital_sought": capital_sought, "ordered_on": ordered_on, "ca_layoff_day": ca_layoff_day, "automation": automation, "automation_stated": automation_stated, "ca_daily_pay": ca_daily_pay, "half_year": half_year, "paid_in_three_weeks": paid_in_three_weeks})


def ca_chatbots(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
    seems_human: Optional[YesNo] = None,
    yearly_report: Optional[YesNo] = None,
    adults_only: Optional[YesNo] = None,
    session: Optional[Number] = None,
    per_day: Optional[Number] = None,
    memory_on: Optional[YesNo] = None,
    guardrails: Optional[YesNo] = None,
    risk_report: Optional[YesNo] = None,
    bot_released: Optional[Date] = None,
    audited: Optional[YesNo] = None,
    toy: Optional[YesNo] = None,
    children: Optional[Number] = None,
    on_purpose: Optional[YesNo] = None,
    breaches: Optional[Number] = None,
    real_loss: Optional[Money] = None,
) -> Facts:
    """Companion chatbots in California (California, United States).

    What people ask, and the names of the answers:
        What must our companion chatbot do in California?  ->  ca_companion, ca_say_machine, ca_remind_child, ca_protocol, ca_yearly, ca_assess, ca_limits, ca_audit
        May we sell a toy with a chatbot in it?  ->  no_toys
        A chatbot broke the law and hurt me: what can I claim in California?  ->  injured_gets

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)
    :param seems_human: Could a reasonable person using the chatbot believe that it is a human?
    :param yearly_report: Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts?
    :param adults_only: Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)?
    :param session: How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours.
    :param per_day: How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours.
    :param memory_on: By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile.
    :param guardrails: Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children?
    :param risk_report: Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found?
    :param bot_released: On what day did the chatbot, or the latest substantial change to it, become available to people in California?
    :param audited: Did an independent auditor check the safety of children in the last two years?
    :param toy: Is the chatbot built into a physical toy designed, sold or made for play by children under 16?
    :param children: How many children were affected?
    :param on_purpose: Was the violation intentional?
    :param breaches: How many violations injured this person?
    :param real_loss: What are the actual damages of this person?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
        The highest penalty for the rules for children is counted for one violation for each child; a second kind of violation adds to it
        Most of what section 21812(d) asks for: parental controls, no push notices, a list of fourteen things that the chatbot must not do or say to a child, crisis steps, usage reminders, notices to parents, public reports of incidents; advertising and data of children (section 21813)
        In 2026, for a child: that the reminder must also tell the child to take a break, and reasonable measures against sexually explicit pictures and talk (section 22602(c) until December 31, 2026). SB 1119 repealed that subdivision from January 1, 2027, and its own rules for children begin on July 1, 2027
        Whether children may use the chatbot at all is the company's choice; an operator that shuts children out must check age and publish how (section 21812(b))
        The exceptions for video games, voice assistants, universities and workplaces; damages for injured children under section 21816(b)
        Notice to a parent and the keeping of conversations after a child was seriously harmed (section 21812.5)
        The audit rule depends on another act, AB 1405, which was signed on September 9, 2026. In section 21814 revenue is that of the operator, without affiliates
        The notice that companion chatbots may not suit some minors (section 22604), the publication of the protocol (section 22602(b)(2)), and a new audit before a riskier change (section 21814(a)(1)(A)(ii))
        Most duties for children reach operators that let children in once their age is determined (section 21810.5(j)); whether the assessment and the audit reach a company that checks no ages is open, and this file says yes
    """
    return Facts("ca_chatbots", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start, "seems_human": seems_human, "yearly_report": yearly_report, "adults_only": adults_only, "session": session, "per_day": per_day, "memory_on": memory_on, "guardrails": guardrails, "risk_report": risk_report, "bot_released": bot_released, "audited": audited, "toy": toy, "children": children, "on_purpose": on_purpose, "breaches": breaches, "real_loss": real_loss})


def company(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
) -> Facts:
    """A company with people in San Francisco (California, United States).

    What people ask, and the names of the answers:

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
    """
    return Facts("company", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue})


def ca_data_breach(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    taken: Optional[Number] = None,
    holds_data: Optional[YesNo] = None,
    readable: Optional[YesNo] = None,
    serious_data: Optional[YesNo] = None,
    careless: Optional[YesNo] = None,
    found_on: Optional[Date] = None,
    told_on: Optional[Date] = None,
    state_told_on: Optional[Date] = None,
    police: Optional[YesNo] = None,
    keeps_for_others: Optional[YesNo] = None,
    each_loss: Optional[Money] = None,
) -> Facts:
    """After a data breach in California (California, United States).

    What people ask, and the names of the answers:
        We had a data breach: whom must we tell, and by when?  ->  tell_people, tell_by, tell_state, state_tell_by, notice_due, copy_due, told_late
        We are a vendor and our customers' data were taken: whom must we tell?  ->  tell_owner, notice_due
        What can a data breach cost us in California?  ->  may_sue, least_damages, most_damages

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param taken: Of how many residents of California were personal data taken in this one breach (staff count too; leave out people in other States)? An employee who saw data in good faith for the work is no breach: 0.
    :param holds_data: Does the company or organization (a nonprofit counts too) do business in California, and does it own or license the data? Yes also if the breach was at a vendor that kept the data for it; no for that vendor, which only keeps data of others.
    :param readable: Were the data readable for whoever took them (not encrypted, or taken together with the key)?
    :param serious_data: Were names taken together with a Social Security, driver's license, state ID, tax, passport, military or other government ID number; with a card or account number and the code that opens it; or with medical, health insurance, biometric, genetic or license plate reader data; or were user names or email addresses taken with the password or security answer? Names with only addresses, phone numbers, birth dates, photos or purchases, or data from public government records: no.
    :param careless: Did the breach happen because the company did not keep security that was reasonable for such data?
    :param found_on: On what day did this company itself discover the breach, or get told of it, whichever came first? If a vendor was breached: the day on which the vendor told this company, not the day on which the vendor found out.
    :param told_on: On what day were the people told, the last of them if the letters went out on several days (or today's date, if they still are not)?
    :param state_told_on: On what day did the Attorney General get a copy of the notice (or today's date)?
    :param police: Did the police say that a notice would get in the way of their investigation (a report to them is not enough), or does the company still need time to find out how large the breach is or to repair the system?
    :param keeps_for_others: Does this company only keep the data for a customer or somebody else who owns them (a vendor, a host, a payroll service)?
    :param each_loss: What are the actual damages of each person, on average ($0 if nobody can show a loss)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        Before a claim for fixed damages the person must give 30 days' written notice; if the violation can be cured and is cured, there is no such claim. Better security after the breach does not cure it (section 1798.150(b))
        Which data count: the lists of sections 1798.81.5(d) and 1798.82(h) differ a little (user names with passwords, license plates, genetic data); this file treats them as one
        If the 30 days do not run because of the police or an open investigation, the notice must still come without unreasonable delay
        What the notice must say; a year of free identity protection if Social Security or license numbers were taken; damages under other laws, which startups face as well; laws of other States
        Whether the 30 days of an owner can begin on the day on which its vendor found out: the statute counts from discovery or notification, and this file takes the day on which the owner itself knew
        Encrypted data that were taken together with the key: the duty to tell people covers them (section 1798.82(a)(1)); section 1798.150 speaks of data that are not encrypted, so the fixed damages are less sure
        For a breach found before 2026 the law named no number of days: the people had to be told in the most expedient time possible and without unreasonable delay, and the Attorney General got the copy without a date
    """
    return Facts("ca_data_breach", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "taken": taken, "holds_data": holds_data, "readable": readable, "serious_data": serious_data, "careless": careless, "found_on": found_on, "told_on": told_on, "state_told_on": state_told_on, "police": police, "keeps_for_others": keeps_for_others, "each_loss": each_loss})


def ca_data_brokers(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    sells_strangers: Optional[YesNo] = None,
    other_regime: Optional[YesNo] = None,
    registered: Optional[YesNo] = None,
    unregistered_days: Optional[Number] = None,
    delete_days: Optional[Number] = None,
    received_on: Optional[Date] = None,
    delete_requests: Optional[Number] = None,
) -> Facts:
    """Data brokers in California (Delete Act) (California, United States).

    What people ask, and the names of the answers:
        Are we a data broker in California, and what follows?  ->  data_broker, register_broker, delete_all, broker_fine
        By when must a data broker in California carry out a request to delete?  ->  delete_all, last_day, days_allowed

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param sells_strangers: Does the company knowingly collect personal data of people it has no direct relationship with, and sell them to others, for money or anything else of value? Data only of its own customers, or handed only to its own service providers: no.
    :param other_regime: Are these data covered by the Fair Credit Reporting Act, the Gramm-Leach-Bliley Act (banks and finance), or California's insurance or health privacy laws? Only the data that such a law covers are free: if the company also sells other data, no.
    :param registered: Is the company registered as a data broker with the State (since 2024 with the California Privacy Protection Agency, before with the Attorney General)?
    :param unregistered_days: For how many days was the registration missing, counted from February 1 (it is due by January 31 for the year before) until it was made, or until today?
    :param delete_days: How many calendar days after a request through the State's deletion system reached the company were the data deleted (or: how long has it been waiting)? Do not count a request for which the company held no data about the person, nor one that it need not follow because an exception lets it keep the data.
    :param received_on: On which day did the company receive these requests through the State's deletion system? (Not the day of the violation, nor today. The time to delete was 45 days for requests received until the end of 2026, and is 30 days for later ones: ask about the two groups apart.)
    :param delete_requests: How many requests to delete waited so long (leave out those without any data about the person, and those under an exception)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        The first 31 days of the year: the duty to register for a year begins on January 31 of the next year; the fact about registration must be given for that time
        Until the end of 2023 the $100 a day were a civil penalty, which only the Attorney General could seek in court; days without registration on both sides of January 1, 2024 have to be asked about apart
        Requests received before 2027 and still open then: the act that shortened the time from 45 to 30 days (AB 883, Stats. 2026, Ch. 507) has no rule for them; that the day of receipt decides is a reading
        Whether a request counts as received on the day it was made or on the day the company fetched the State's list with it, and requests made before August 1, 2026, when companies first had to fetch the list
        From July 1, 2027 the Attorney General, a county counsel or a city attorney can sue a data broker over the data of judges and elected officials (section 1798.99.86.5)
        Registration fees, what must be disclosed, the visit to the State's list at least every 30 days (45 in 2026), repeated deletion, audits from January 1, 2028, and what may be kept
    """
    return Facts("ca_data_brokers", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "sells_strangers": sells_strangers, "other_regime": other_regime, "registered": registered, "unregistered_days": unregistered_days, "delete_days": delete_days, "received_on": received_on, "delete_requests": delete_requests})


def ca_exempt(
    *,
    ex_year: Optional[Literal["2019", "2020", "2021", "2022", "2023", "2024", "2025", "2026", "2027"]] = None,
    few_employees: Optional[YesNo] = None,
    office_work: Optional[YesNo] = None,
    software_work: Optional[YesNo] = None,
    highly_skilled: Optional[YesNo] = None,
    by_the_hour: Optional[YesNo] = None,
    month_salary: Optional[Money] = None,
    year_salary: Optional[Money] = None,
    hour_pay: Optional[Money] = None,
    usual_week: Optional[Number] = None,
) -> Facts:
    """Exempt from overtime in California (California, United States).

    What people ask, and the names of the answers:
        I am paid a salary: am I owed overtime in California?  ->  ca_is_exempt, office_exempt, soft_exempt
        How much must we pay software engineers to owe no overtime?  ->  soft_year, soft_month, soft_hour, soft_raise
        Must we raise the salaries of our managers so that they stay exempt?  ->  office_line, office_raise
        What does it cost if we got this wrong?  ->  salary_overtime, extra_week

    Leave out what is not known; never guess.

    :param ex_year: Which year is it about (2019 to 2027)?
    :param few_employees: If it is about a year before 2023: did the employer have 25 or fewer employees then? (The State's minimum wage was lower for them until the end of 2022.)
    :param office_work: Does more than half of the working time go, with real independent judgment, to managing the business or a department (directing two or more employees, with a say in hiring and firing); to office work on policy or on running the business or that of its customers; or to a licensed (law, medicine, dentistry, optometry, architecture, engineering, teaching, accounting), learned or artistic profession? A title alone, or routine, sales or production work: no.
    :param software_work: Does more than half of the working time go, with real independent judgment, to systems analysis (also finding out what users need) or to designing, developing, documenting, testing or changing software? Operating or repairing computers, drafting with design software, writing manuals or web content, or making film effects: no.
    :param highly_skilled: Is the person highly skilled in software and able to work without close supervision (not a trainee or entry-level)?
    :param by_the_hour: Is the person paid by the hour rather than a fixed salary?
    :param month_salary: What is the salary for one month, before taxes (without bonus and stock)? For part-time work take what is really paid: the line is that of a full-time job and does not go down.
    :param year_salary: What is the salary for one year (without bonus and stock; for part-time work what is really paid)?
    :param hour_pay: If paid by the hour, how much?
    :param usual_week: How many hours does the person work in a usual week? In hours.

    Not covered:
        The duties are a judgement: what somebody really does counts, not the title; the wage orders and the courts set out what managerial, administrative and professional mean
        Software employees who are left out in any case: trainees, support and repair of hardware, CAD users, writers of manuals and web content, and film effects (section 515.5(b))
        The salary must not be cut for part days or for the quality of work; a year with a raise or a bonus paid instead of salary
        The overtime here counts 52 usual weeks and only hours beyond 40 in the week; days longer than eight hours can add to it (the law ca_overtime)
        The other exemptions (outside sales, commissioned sales, physicians, union contracts); the federal duties tests, for which see the law overtime
        The monthly line of the general exemption is worked out here from the minimum wage of the year (for 2026: $16.90 × 2 × 40 × 52 / 12) and rounded up to a cent
        The federal line of $844 a week, which stood in the regulation from July 1, 2024 until a court set it aside on November 15, 2024: this file counts $684 a week for the whole of 2024, as the Department of Labor does. California's line was higher than either in every year
        Employers whom the State's minimum wage treated as small by special rules, and higher minimum wages for fast food and health care, which can raise the monthly line; years before 2019; a week that lies in two years
    """
    return Facts("ca_exempt", {"ex_year": ex_year, "few_employees": few_employees, "office_work": office_work, "software_work": software_work, "highly_skilled": highly_skilled, "by_the_hour": by_the_hour, "month_salary": month_salary, "year_salary": year_salary, "hour_pay": hour_pay, "usual_week": usual_week})


def ca_expenses(
    *,
    spent: Optional[Money] = None,
    for_work: Optional[YesNo] = None,
    miles: Optional[Number] = None,
    private_too: Optional[YesNo] = None,
    work_percent: Optional[Number] = None,
    spent_on: Optional[Date] = None,
    repaid_on: Optional[Date] = None,
    repaid: Optional[Money] = None,
) -> Facts:
    """Expenses that the employer must repay (California, United States).

    What people ask, and the names of the answers:
        Does my employer have to pay for my phone and my internet at home?  ->  owed, repay_expense, order_excuses
        What does my employer owe me for driving my own car for work?  ->  mileage_pay, mileage_short, mileage_rate
        They paid me back a year late: what am I owed?  ->  owed, owed_interest

    Leave out what is not known; never guess.

    :param spent: How much did you spend yourself, or lose as a direct result of the work (for a phone or internet plan: the whole bill for the months in question, even if the work cost nothing extra)? Leave out what the employer paid directly, and trips in your own car that are paid by the mile: they have a question of their own.
    :param for_work: Did you need it to do the job or to follow the employer's directions (not only: was it handy)? The daily way between home and a fixed workplace does not count; trips during the work do.
    :param miles: How many miles did you drive for the work in your own car (whole miles: add up the trips first and round the sum; 0 if this is about something else)? The daily way between home and the usual workplace does not count; trips between workplaces, to customers or on errands do. Take together only trips with the same rate: 2024, 2025, January to June 2026, July to December 2026.
    :param private_too: Do you also use it in private, like your own phone or internet at home?
    :param work_percent: What share of the use is for work, in percent?
    :param spent_on: On what day did you pay it (for trips in your own car: the day of the trip)?
    :param repaid_on: On what day did the employer repay it (or today's date)?
    :param repaid: How much did the employer repay for this expense, or for these miles ($0 if nothing)?

    Not covered:
        What is necessary, and what share is reasonable, are judgements; Cochran leaves the way of counting to the court
        The rate of the Internal Revenue Service is not the law: it counts as reasonable, an employer that pays less must show that the car really cost less, and an employee who can show higher real costs gets those (Gattuso). The rate for 2027 was not published when this file was written. Tolls and parking come on top. Interest on miles: enter the amount as spent
        Lawyers' fees for enforcing the right (section 2802(c)), penalties under the Private Attorneys General Act, and uniforms and tools under the wage orders
        An agreement to give up this right is void (section 2804)
        Fixed allowances and higher wages in place of repayment: they must cover what was really spent
        The rule of a reasonable share comes from a case on phones; how it applies to other things used for work and in private is not settled (Thai left it open)
    """
    return Facts("ca_expenses", {"spent": spent, "for_work": for_work, "miles": miles, "private_too": private_too, "work_percent": work_percent, "spent_on": spent_on, "repaid_on": repaid_on, "repaid": repaid})


def final_pay(
    *,
    dismissed: Optional[YesNo] = None,
    ended: Optional[Date] = None,
    quit_notice: Optional[Number] = None,
    paid_on: Optional[Date] = None,
    wilful: Optional[YesNo] = None,
    cut_short: Optional[YesNo] = None,
    stopped: Optional[Date] = None,
    daily_wage: Optional[Money] = None,
) -> Facts:
    """Final pay when a job ends (California, United States).

    What people ask, and the names of the answers:
        My last pay came late: what am I owed?  ->  penalty, penalty_days, days_late, due, penalty_ends
        Is it illegal to pay the last wages late?  ->  pay_on_time

    Leave out what is not known; never guess.

    :param dismissed: Did the employer end the job (a layoff counts)? (no: the person quit)
    :param ended: On what day did the job end?
    :param quit_notice: If the person quit, how many days before the last day did they give notice (72 hours are 3 days; 0 if none)? In days.
    :param paid_on: On what day were all final wages paid, unused vacation included, unused sick leave and repaid expenses not (or today's date, if they still are not)? If it came in parts: the day of the last part. If the person quit without notice and asked for payment by mail: the day of mailing.
    :param wilful: Did the employer simply not pay on time, without a reasonable ground, backed by some evidence, why NO wages were due at all? Yes if it never disputed that it owed the money, or was slow, forgot, or was short of money; bad intent is not needed. A dispute about one part does not excuse late payment of the rest: yes.
    :param cut_short: Before the wages were paid, did the person sue for them in court, or avoid or refuse payment of the full amount, penalty so far included? (A claim to the Labor Commissioner is not a court action; refusing a part payment does not count.)
    :param stopped: If the person sued, or refused or avoided the payment: on what day did that first happen?
    :param daily_wage: What are the full wages for one regular working day (for a salary: the year's pay divided by 260)? Take the whole day's pay even if only a small part was unpaid; Eagle counts the days, weekends included.

    Not covered:
        Seasonal work in canning and drying, film, oil drilling and live events; state employees; pay by mail; written contracts for a definite period
        Employees of a city, a county or another municipal corporation, to whom these sections do not apply; workers of a temporary-services agency; print shoots
        A person who refused the payment and asked for it again later: the days after that
    """
    return Facts("final_pay", {"dismissed": dismissed, "ended": ended, "quit_notice": quit_notice, "paid_on": paid_on, "wilful": wilful, "cut_short": cut_short, "stopped": stopped, "daily_wage": daily_wage})


def ca_frontier(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    ca_framework: Optional[YesNo] = None,
    ca_report: Optional[YesNo] = None,
    ca_summary: Optional[YesNo] = None,
    safety_staff: Optional[YesNo] = None,
    ca_rights_notice: Optional[YesNo] = None,
    ca_channel: Optional[YesNo] = None,
    ca_found_on: Optional[Date] = None,
) -> Facts:
    """California's law on frontier artificial intelligence (SB 53) (California, United States).

    What people ask, and the names of the answers:
        Do we fall under SB 53?  ->  frontier_developer, large_developer, ca_publish_framework, ca_publish_report, ca_send_summary, ca_tell_staff, ca_frontier_fine
        How fast must we report a safety incident in California?  ->  ca_report_by, ca_report_incident, ca_report_time

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param ca_framework: Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use.
    :param ca_report: Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators.
    :param ca_summary: Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing?
    :param safety_staff: Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents?
    :param ca_rights_notice: Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each?
    :param ca_channel: Is there an internal way for them to report anonymously, with a monthly update on what happens?
    :param ca_found_on: On which day did the company discover the incident?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework and the reports must say (section 22757.12(a) and (c)); review at least once a year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The act does not say how it treats a company with no tie to California
        In an emergency two reports are due: to an authority that can act within 24 hours, and to the Office of Emergency Services. The act makes the 15 days subject to the 24 hours; this file gives the first deadline only
        Reports under a federal rule that the Office of Emergency Services designates may take the place of its own; no designation was found on December 27, 2026
        The bans on retaliation and on contracts that silence covered employees, and their civil actions (section 1107.1(a), (b) and (f))
    """
    return Facts("ca_frontier", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "ca_framework": ca_framework, "ca_report": ca_report, "ca_summary": ca_summary, "safety_staff": safety_staff, "ca_rights_notice": ca_rights_notice, "ca_channel": ca_channel, "ca_found_on": ca_found_on})


def ca_generative_ai(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    makes_genai: Optional[YesNo] = None,
    system_users: Optional[Number] = None,
    makes_media: Optional[YesNo] = None,
    only_games: Optional[YesNo] = None,
    hidden_mark: Optional[YesNo] = None,
    free_tool: Optional[YesNo] = None,
    sites_users: Optional[Number] = None,
    shows_origin: Optional[YesNo] = None,
    mark_days: Optional[Number] = None,
    released: Optional[Date] = None,
    special_use: Optional[YesNo] = None,
    data_page: Optional[YesNo] = None,
) -> Facts:
    """Generative AI for the public in California (California, United States).

    What people ask, and the names of the answers:
        Do we have to mark what our AI makes?  ->  provider, mark_content, offer_tool, mark_fine
        Do we have to say what data we trained on?  ->  describe_training
        Which of California's rules on generative AI apply to us?  ->  provider, mark_content, offer_tool, show_origin, describe_training

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param makes_genai: Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no.
    :param system_users: How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026.
    :param makes_media: Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no.
    :param only_games: Is the product only a video game without content from users?
    :param hidden_mark: Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it?
    :param free_tool: Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system?
    :param sites_users: How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count.
    :param shows_origin: Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place?
    :param mark_days: On how many days was the rule broken?
    :param released: On what day was the system, or its latest substantial change, released?
    :param special_use: Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only?
    :param data_page: Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        What the mark and the tool must be able to do, which is asked for only as far as technically feasible; privacy of users of the tool
        From August 2 to September 29, 2026: the duty of the largest makers to offer their users a visible mark as well, the exception for films, television and streaming besides video games, and other rules on licenses. A lawsuit begun before September 30, 2026 ends if the act of that day no longer forbids the conduct (section 22757.4(c))
        Licenses: whoever licenses a system must tell the licensee about the act and, on learning that the licensee removed the marks, end the license or give notice within 72 hours; the licensee then has 96 hours to repair and report
        Sites that offer models for download (from January 1, 2027) and makers of cameras and recorders (from January 1, 2028); assistive technology until January 1, 2029
        Each day counts as one violation; two broken duties on one day are two violations, so the ceiling can be higher. AB 2013 names no penalty of its own; whether other laws, such as the Unfair Competition Law, enforce it is not covered
        The duty of the Transparency Act to offer a tool for checking is read as reaching only systems that make pictures, video or sound
        The Transparency Act speaks of whoever creates, codes or otherwise produces a system; only the act on training data names substantial changes. This file asks one question for both
    """
    return Facts("ca_generative_ai", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "makes_genai": makes_genai, "system_users": system_users, "makes_media": makes_media, "only_games": only_games, "hidden_mark": hidden_mark, "free_tool": free_tool, "sites_users": sites_users, "shows_origin": shows_origin, "mark_days": mark_days, "released": released, "special_use": special_use, "data_page": data_page})


def ca_hiring(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    ca_person: Optional[YesNo] = None,
    worse_off: Optional[YesNo] = None,
    ca_kept: Optional[YesNo] = None,
    only_ability: Optional[YesNo] = None,
    appeal: Optional[YesNo] = None,
    opt_out: Optional[YesNo] = None,
) -> Facts:
    """Software in hiring and promotion in California (California, United States).

    What people ask, and the names of the answers:
        May we use AI to screen applicants in California?  ->  fair_employment, ca_no_bias, ca_keep, admt_rules, ca_pre_use, ca_opt_out

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param ca_person: Is the job, or the person, in California?
    :param worse_off: Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve?
    :param ca_kept: Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later?
    :param only_ability: Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no.
    :param appeal: Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it?
    :param opt_out: Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        Discrimination is a judgement: disparate treatment or disparate impact, the employer's defense, less discriminatory alternatives. Tests against bias, or their absence, are evidence (section 11009(f))
        What the notice must say; two ways to opt out, with an end within 15 business days; what the company must answer to a request about the software (section 7222); a written risk assessment (the law ca_privacy_audits)
        Accommodation of disabilities in tests by software; vendors as agents of the employer; criminal records (in San Francisco the law sf_fair_chance)
        The words come from the text layer of an earlier version of the civil rights rules, compared with the scan of the final text
    """
    return Facts("ca_hiring", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "ca_person": ca_person, "worse_off": worse_off, "ca_kept": ca_kept, "only_ability": only_ability, "appeal": appeal, "opt_out": opt_out})


def ca_inventions(
    *,
    clause: Optional[YesNo] = None,
    own_time: Optional[YesNo] = None,
    own_means: Optional[YesNo] = None,
    related: Optional[YesNo] = None,
    from_work: Optional[YesNo] = None,
    told_in_writing: Optional[YesNo] = None,
    signed_on: Optional[Date] = None,
) -> Facts:
    """Side projects and inventions of employees (California, United States).

    What people ask, and the names of the answers:
        Does my employer own my side project?  ->  clause_reaches, protected
        What must our invention assignment agreement say?  ->  notify

    Leave out what is not known; never guess.

    :param clause: Does the employment agreement say that inventions belong, or must be assigned, to the employer?
    :param own_time: Was every part of it done on the employee's own time?
    :param own_means: Was it done without the employer's laptop, accounts, tools, offices and confidential information, at every step?
    :param related: When the idea came up or first worked, was it related to what the employer does, or to research or development it was doing or could show it was planning?
    :param from_work: Did it come out of any work that the employee did for the employer?
    :param told_in_writing: When the agreement was signed, did the employer say in writing that it does not cover inventions protected by section 2870?
    :param signed_on: On what day was the agreement signed?

    Not covered:
        What the agreement itself says: this file only gives the furthest that such a clause can reach
        Rights without a clause: work made for hire under federal copyright law, a duty to invent for which the employee was hired, and an employer's right to use (shop right)
        Trade secrets and duties of loyalty; inventions made after the job ended; the employer's right to ask for disclosure (section 2871); contracts with the United States
        Whether section 2870 covers works that are not inventions, such as text: software is usually treated as covered, but the statute only speaks of an invention
        In a dispute the employee has to prove that the invention is protected (section 2872)
    """
    return Facts("ca_inventions", {"clause": clause, "own_time": own_time, "own_means": own_means, "related": related, "from_work": from_work, "told_in_writing": told_in_writing, "signed_on": signed_on})


def ca_leave(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    near_50: Optional[Number] = None,
    hired_on: Optional[Date] = None,
    leave_from: Optional[Date] = None,
    after_pregnancy: Optional[YesNo] = None,
    pregnancy_from: Optional[Date] = None,
    hours_worked: Optional[Number] = None,
    why: Optional[Literal["a new child", "a serious illness of the employee", "a serious illness of a minor or dependent child, a parent or the spouse", "a serious illness of a grown child, a parent-in-law, sibling, grandparent, grandchild, domestic partner or chosen person", "a disability from pregnancy or childbirth"]] = None,
    used_state: Optional[Number] = None,
    used_federal: Optional[Number] = None,
    used_pregnancy: Optional[Number] = None,
    disabled_weeks: Optional[Number] = None,
    asked_weeks: Optional[Number] = None,
    leave_ok: Optional[YesNo] = None,
) -> Facts:
    """Family and medical leave in California (California, United States).

    What people ask, and the names of the answers:
        Do I keep my job if I take leave for a baby?  ->  protected_weeks, leave_until, birth_and_child_weeks, grant_leave
        From when to when are the 1,250 hours counted, also for a leave right after pregnancy leave?  ->  hours_since, hours_until
        Must we grant this leave?  ->  grant_leave, state_weeks, federal_weeks, pregnancy_weeks

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param near_50: How many people does the employer have within 75 miles of this person's workplace, part-timers included (for remote work: of the office from which they get their work)?
    :param hired_on: On what day did this person start at the employer? If they left and came back, the earlier time counts too, unless the break lasted seven years or more: give a start that is earlier by that time.
    :param leave_from: On what day does the leave begin?
    :param after_pregnancy: Is this leave for a new child, and does it begin directly after the same person's leave for disability from the pregnancy or the birth?
    :param pregnancy_from: If this leave follows directly on a pregnancy leave: on what day did the pregnancy leave begin?
    :param hours_worked: How many hours did this person really work for the employer in the 12 months before the leave? If the leave for a new child follows directly on a pregnancy leave, take the 12 months before the first day of the PREGNANCY leave, not before the leave for the child. Overtime counts; vacation, holidays, sick days and earlier leave do not.
    :param why: What is the leave for? A new child: birth, adoption or foster placement, only within a year after it. A serious illness needs hospital care or continuing treatment; a cold does not count. A dependent child is a grown one who cannot care for themself because of a disability; a parent is one by birth or who raised the person; a chosen person is a blood relative or somebody who is like family.
    :param used_state: How many weeks of family or medical leave did this person already take in these 12 months (new child, own serious illness, care for any relative or chosen person), leaving out the weeks of disability from pregnancy or childbirth? (if some was taken in single days or hours, the law leave_left works out what is left) In weeks.
    :param used_federal: How many weeks did this person already take in these 12 months for a new child, their own serious illness, pregnancy or childbirth, or the serious illness of a minor or dependent child, a parent or the spouse? Leave out care for anybody else. In weeks.
    :param used_pregnancy: How many weeks did this person already take for disability from this pregnancy or birth (not the weeks for bonding with the child)? In weeks.
    :param disabled_weeks: For how many weeks in all is this person unable to work because of pregnancy, childbirth or a related condition, as the doctor says (not the weeks for bonding)? In weeks.
    :param asked_weeks: How many weeks of leave does this person ask for? (If it is more than the protected weeks, the employer must still grant those.) In weeks.
    :param leave_ok: Does the employer grant the leave and guarantee the same or a comparable job afterwards?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Pay: these laws protect the job and the health insurance, not the wage; the State's paid family leave and, in San Francisco, the employer's top-up are separate (the law sf_parental_leave)
        Four months of pregnancy leave are counted here as 17 whole weeks (the regulations say 17 and one third)
        The State's text says that leave under both laws together may not exceed 12 weeks except for pregnancy; it cannot take away a federal right, so this file keeps two counts
        The federal count of 50 employees on each working day of 20 weeks; airline crews; care for service members (26 weeks) and leave because a relative is called to duty
        Notice, certificates, leave in parts, the one chosen person a year, key employees, and a second parent at the same employer
        Leave for the new child comes on top of the leave for the pregnancy (section 12945.2(p)). The total for both takes the hours worked in the twelve months before the pregnancy leave also for the second leave, as the State's regulation says; that the federal count does the same is taken for granted here
    """
    return Facts("ca_leave", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "near_50": near_50, "hired_on": hired_on, "leave_from": leave_from, "after_pregnancy": after_pregnancy, "pregnancy_from": pregnancy_from, "hours_worked": hours_worked, "why": why, "used_state": used_state, "used_federal": used_federal, "used_pregnancy": used_pregnancy, "disabled_weeks": disabled_weeks, "asked_weeks": asked_weeks, "leave_ok": leave_ok})


def noncompete(
    *,
    restrains: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    employment: Optional[YesNo] = None,
    business_sold: Optional[YesNo] = None,
    partnership: Optional[YesNo] = None,
    company_member: Optional[YesNo] = None,
    enforced: Optional[YesNo] = None,
) -> Facts:
    """Contracts not to compete (California, United States).

    What people ask, and the names of the answers:
        Is my non-compete valid?  ->  void
        Can we ask employees to sign a non-compete?  ->  not_include, void
        Can my old employer enforce my non-compete?  ->  not_enforce, void

    Leave out what is not known; never guess.

    :param restrains: After the person leaves, does the contract stop them from any kind of work: for a competitor, in a business of their own, or for certain clients? A mere duty to keep secrets: no.
    :param narrow: Is the restraint narrow, for example short or limited to a few clients?
    :param employment: Is it part of an employment contract or a condition of the job?
    :param business_sold: Was it agreed when the person sold a business with its goodwill, all of their share in it, or all or nearly all assets (or all shares) of a division or subsidiary; is it limited to the area where that business was carried on; and does the buyer, or whoever took over from the buyer, still carry on a like business there? Selling only some shares, or getting stock options: no.
    :param partnership: Was it agreed when, or in expectation that, a partnership ended or a partner left; is it limited to the area where the partnership did business; and does another partner, or whoever took over from one, still carry on a like business there?
    :param company_member: Was it agreed by a member of an LLC when, or in expectation that, the LLC ended or the member's share ended; is it limited to the area where the LLC did business; and does another member, or whoever took over from one, still carry on a like business there?
    :param enforced: Is the employer trying to enforce it, for example with a letter or a lawsuit?

    Not covered:
        Restraints between businesses, which a court tests for reasonableness (Ixchel Pharma v. Biogen, 2020)
        Clauses against hiring coworkers, and clauses that only protect trade secrets; contract terms that make a worker pay money when the job ends (section 16608, for contracts made from January 1, 2027 on); the 2024 duty to tell employees that old clauses are void; remedies
        A clause that is wider than the exceptions for owners allow is void only to that extent; what a court keeps of it is not covered
    """
    return Facts("noncompete", {"restrains": restrains, "narrow": narrow, "employment": employment, "business_sold": business_sold, "partnership": partnership, "company_member": company_member, "enforced": enforced})


def ca_overtime(
    *,
    day_1: Optional[Number] = None,
    day_2: Optional[Number] = None,
    day_3: Optional[Number] = None,
    day_4: Optional[Number] = None,
    day_5: Optional[Number] = None,
    day_6: Optional[Number] = None,
    day_7: Optional[Number] = None,
    pay_rate: Optional[Money] = None,
    flat_bonus: Optional[Money] = None,
    week_paid: Optional[Money] = None,
) -> Facts:
    """Overtime in a California workweek (California, United States).

    What people ask, and the names of the answers:
        I worked these hours last week: what am I owed?  ->  week_due, half_hours, double_hours, overtime_due, overtime_owed
        We pay a flat bonus: how much overtime does it add?  ->  bonus_overtime
        I worked 11 hours yesterday: is that overtime?  ->  half_hours, double_hours
        Did my employer pay the overtime?  ->  pay_overtime, week_due

    Leave out what is not known; never guess.

    :param day_1: How many hours were worked on day 1 of the employer's own workweek (often Sunday or Monday; not any seven days in a row)? Work on a holiday, short paid rest breaks and meals worked through count; unpaid meal breaks and days off, paid or not, do not. A shift past midnight is split where the employer's workday begins. 0 if none. In hours.
    :param day_2: How many hours were worked on day 2 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param day_3: How many hours were worked on day 3 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param day_4: How many hours were worked on day 4 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param day_5: How many hours were worked on day 5 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param day_6: How many hours were worked on day 6 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param day_7: How many hours were worked on day 7 of the workweek? (0 if none; time off is not work, paid or not) In hours.
    :param pay_rate: What is the regular rate of pay per hour (commissions, shift premiums and bonuses for output spread over the hours included; two rates in one week: all pay at the two rates divided by all hours)? Leave out a bonus of a fixed amount, which has a question of its own. For somebody on a salary who is owed overtime: the weekly salary divided by 40, however many hours were worked.
    :param flat_bonus: Was there a bonus of a fixed amount for this week that does not grow with the hours or the output, such as $100 for attendance or for a weekend shift? How much ($0 if none; gifts, bonuses at the employer's free choice, and tips do not count)?
    :param week_paid: How much was paid for the work of this week in all, before deductions (without repaid expenses, tips, a flat bonus, pay for time off and the extra hour for a missed break)?

    Not covered:
        Who is exempt: executives, administrators, professionals and computer professionals with a high enough salary (the law ca_exempt), outside sales, and employees under a union contract that meets section 514
        Alternative workweeks of up to ten hours a day that two thirds of a work unit chose by secret ballot, and make-up time at the employee's own request (sections 511 and 513)
        How the regular rate is worked out from commissions, piece rates and bonuses for output; here it is a fact. The overtime on a flat bonus is worked out for weeks with 8, 16, 24, 32 or 40 hours at the ordinary rate; for others divide the bonus by those hours, and pay 1.5 times (or twice) the result for each hour of overtime. A bonus for a longer pay period is divided by the ordinary hours of the whole period
        Interest, penalties and waiting time for overtime paid late, and special rules for farm, domestic and health care work
    """
    return Facts("ca_overtime", {"day_1": day_1, "day_2": day_2, "day_3": day_3, "day_4": day_4, "day_5": day_5, "day_6": day_6, "day_7": day_7, "pay_rate": pay_rate, "flat_bonus": flat_bonus, "week_paid": week_paid})


def ca_paga(
    *,
    affected_periods: Optional[Number] = None,
    found_before: Optional[YesNo] = None,
    malicious: Optional[YesNo] = None,
    isolated: Optional[YesNo] = None,
    stub_only: Optional[YesNo] = None,
    stub_law: Optional[YesNo] = None,
    weekly_pay: Optional[YesNo] = None,
    steps_before: Optional[YesNo] = None,
    steps_after: Optional[YesNo] = None,
    cured: Optional[YesNo] = None,
) -> Facts:
    """Private Attorneys General Act: civil penalties and their caps (California, United States).

    What people ask, and the names of the answers:
        What could this violation cost us under PAGA?  ->  most, sought, to_employees
        What do the employees get of a PAGA penalty?  ->  to_employees, most

    Leave out what is not known; never guess.

    :param affected_periods: In how many pay periods did the violation happen, added up over all employees? 40 employees with 26 pay periods each are 1,040; from a list, the sum of its column. Only the year before the notice counts, and the time after it until the violation stopped. If some are paid weekly and others are not, or one part was an isolated event, work out each group by itself and add up.
    :param found_before: In the five years before the violation, did the state agency or a court find, in a decision issued to this employer, that this practice is unlawful? A complaint, a notice or a settlement: no.
    :param malicious: Would a court find that the employer acted with malice, fraud or oppression?
    :param isolated: Was it one isolated event that did not come back, and that lasted no longer than 30 days in a row and no longer than four pay periods in a row (with weekly pay: four weeks)?
    :param stub_only: Is it only a flaw in the pay stubs, where the employee could promptly and easily tell the right figures from the stub alone (for a wrong employer name: was not misled about the employer)? No if there was no stub at all for any of these pay periods.
    :param stub_law: Is it a violation of section 226(a): a pay stub missing, or wrong or silent about pay, hours, rates, piece units, deductions, dates, the employee, or the employer's name and address?
    :param weekly_pay: Are the employees paid weekly?
    :param steps_before: Before the notice or any request for payroll records, had the employer taken all reasonable steps to comply (such as regular audits followed by action, lawful written policies, training and correcting supervisors)? That a violation still happened does not make it no.
    :param steps_after: Within 60 days after getting the notice, did the employer take all reasonable steps to comply from now on (such as starting an audit, lawful policies, training or correcting supervisors)?
    :param cured: Did the employer cure the violation: does it now comply, and did it pay every affected employee the wages owed for the three years before the notice, with 7 percent interest, any liquidated damages and lawyers' fees? For pay stubs: free corrected stubs for each period of those three years (for a wrong employer name or address: a written notice of the right one).

    Not covered:
        Labor Code provisions with a civil penalty of their own, to which the same caps apply but not these amounts
        A court may award less, or go over the caps, where the result would otherwise be unjust, arbitrary and oppressive, or confiscatory (subdivision (e)(2))
        Extra penalties for the same unpaid wages under sections 201 to 204 and 226 that are barred (subdivision (i)); employers without employees; lawyers' fees
        The notice to the state, the 65 days of waiting, the $75 fee, small employers' cure through the state and early evaluation (section 2699.3)
        Cases with a notice from before June 19, 2024, which follow the older text: $100 for each employee and pay period for a first violation and $200 for each later one, without the caps for employers who took reasonable steps, and 75 percent for the State and 25 percent for the employees
        No action under this law for rules on posting, notices to agencies, reports or filings, except on payroll and injuries (subdivision (k)(2))
    """
    return Facts("ca_paga", {"affected_periods": affected_periods, "found_before": found_before, "malicious": malicious, "isolated": isolated, "stub_only": stub_only, "stub_law": stub_law, "weekly_pay": weekly_pay, "steps_before": steps_before, "steps_after": steps_after, "cured": cured})


def pay_scale(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    posting: Optional[YesNo] = None,
    range_posted: Optional[YesNo] = None,
    asked_for_range: Optional[YesNo] = None,
    range_given: Optional[YesNo] = None,
    history_sought: Optional[YesNo] = None,
    history_volunteered: Optional[YesNo] = None,
    history_used: Optional[YesNo] = None,
    only_salary: Optional[YesNo] = None,
    all_fixed: Optional[YesNo] = None,
    first_violation: Optional[YesNo] = None,
) -> Facts:
    """Pay ranges in job postings and salary history (California, United States).

    What people ask, and the names of the answers:
        Do we have to put the salary range in the job ad?  ->  post_range
        They will not tell me the pay range: is that legal?  ->  give_range, post_range
        Can they ask what I make now?  ->  not_ask_history, not_use_history
        What is the fine for leaving out the pay range?  ->  most_fine, least_fine

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param posting: Is the company advertising an open job, itself or through somebody else?
    :param range_posted: Does the posting itself give the salary or hourly range that the company, in good faith, expects to pay for the job upon hire (a link to it, or a range only on request, is not enough)?
    :param asked_for_range: Did an applicant for the job, or an employee who holds it, ask for its pay range? An employee who asks about another job without applying: no.
    :param range_given: Was the pay range given to the person who asked?
    :param history_sought: Did the company, a recruiter, an agent or a form ask the applicant, or somebody else such as a former employer, about past pay or benefits? (Asking what the applicant wants to earn is allowed: no.)
    :param history_volunteered: Did the applicant bring up past pay of their own accord, without any prompting?
    :param history_used: Did past pay play a part in whether to make an offer, or in the salary offered?
    :param only_salary: Was past pay used only to set the salary, and not to decide whether to hire?
    :param all_fixed: Has the company shown that every open posting now has its pay range?
    :param first_violation: Is this the company's first violation of the pay range rules?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        How the 15 employees are counted: the statute does not say; the Labor Commissioner's view is that at least one must be in California
        Records of job titles and wages (subdivision (c)(4)), postings through third parties, the civil action, and San Francisco's own Parity in Pay Ordinance
        Yearly pay data reports of employers with 100 or more employees (Government Code section 12999), with new job categories and a higher penalty for repeated failures from January 1, 2027
        Until the end of 2025 the pay scale was what the employer reasonably expects to pay for the position; since then it is a good faith estimate of the pay at hiring (SB 642)
        Somebody who already works for the company is not an applicant (section 432.3(m)); salaries that are public by law may be used (subdivision (f))
    """
    return Facts("pay_scale", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "posting": posting, "range_posted": range_posted, "asked_for_range": asked_for_range, "range_given": range_given, "history_sought": history_sought, "history_volunteered": history_volunteered, "history_used": history_used, "only_salary": only_salary, "all_fixed": all_fixed, "first_violation": first_violation})


def ca_privacy_audits(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    processed: Optional[Number] = None,
    sensitive: Optional[Number] = None,
    revenue_2026: Optional[Money] = None,
    revenue_2027: Optional[Money] = None,
    revenue_2028: Optional[Money] = None,
    risky_use: Optional[YesNo] = None,
    use_began: Optional[Date] = None,
    assessed: Optional[YesNo] = None,
) -> Facts:
    """Cybersecurity audits and risk assessments under California's privacy rules (California, United States).

    What people ask, and the names of the answers:
        By when do we need a cybersecurity audit in California?  ->  audit_needed, first_audit
        Do we need a privacy risk assessment?  ->  assess_risk

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param processed: Of how many people or households in California did the company process personal data in the last calendar year? Everybody whose data it collected, stored or used counts, staff included, not only those whose data it sold.
    :param sensitive: Of how many people in California did it process sensitive data in the last calendar year (Social Security, license, ID or passport numbers; accounts or cards with their passwords; exact location; race, ethnic origin, citizenship or immigration status, religion or beliefs, union membership; mail, email or texts sent to others; genetic or neural data; biometrics to identify people; health, sex life or orientation; anybody known to be under 16)?
    :param revenue_2026: What was, or will be, the company's gross revenue for 2026?
    :param revenue_2027: What will be the company's gross revenue for 2027?
    :param revenue_2028: What will be the company's gross revenue for 2028?
    :param risky_use: Does the company do one of these: sell or share personal data; process sensitive data (government ID numbers, passwords, exact location, origin, citizenship, religion, union, private messages, genetic, neural or biometric data, health, sex life, children under 16), except those of its own staff only for pay, benefits, work permits, accommodation or wage reports; let software decide in place of people about loans or accounts, housing, education, jobs or pay, or health care; infer how staff, applicants or students perform or behave by watching them systematically, or something about people from their presence at a clinic, school, shelter, union office, place of worship or the like; use personal data to train software for such decisions or to recognize faces, feelings or identities?
    :param use_began: On what day did that use begin?
    :param assessed: Is there a written risk assessment for that use?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        A GAP IN THE RULE: section 7121(a) names no date for a company whose revenue grew over a line between the years it looks at, for example $90 million in 2026, $120 million in 2027 and $150 million in 2028. Section 7121(b) catches it only by its yearly rule after April 1, 2030: on January 1, 2031 for a report by April 1, 2032. The agency may read the rule differently
        Companies in more than one group are put in the first that fits. The test of who needs an audit is made for the day in question; it has to be made again each year
        What an audit and a risk assessment must contain; who may be the auditor; the yearly certificate and the submission of risk assessments by April 1, 2028 and every April 1 after that; review every three years, and within 45 days after a material change
    """
    return Facts("ca_privacy_audits", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "processed": processed, "sensitive": sensitive, "revenue_2026": revenue_2026, "revenue_2027": revenue_2027, "revenue_2028": revenue_2028, "risky_use": risky_use, "use_began": use_began, "assessed": assessed})


def ca_privacy(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
) -> Facts:
    """The California Consumer Privacy Act (California, United States).

    What people ask, and the names of the answers:
        Does the CCPA apply to our company?  ->  ccpa_business, ccpa_line
        How long do we have to answer a request to delete personal data?  ->  answer_by, answer_request, answer_late, extend_by, confirm_request, privacy_fine
        How long do we have to stop selling a person's data after an opt-out?  ->  stop_use, privacy_fine

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
    """
    return Facts("ca_privacy", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated})


def ca_punitive(
    *,
    pd_physical: Optional[YesNo] = None,
    pd_safety: Optional[YesNo] = None,
    pd_vulnerable: Optional[YesNo] = None,
    pd_repeated: Optional[YesNo] = None,
    pd_deceit: Optional[YesNo] = None,
    pd_compensatory: Optional[Money] = None,
    pd_award: Optional[Money] = None,
) -> Facts:
    """The most punitive damages that survive review (California, United States).

    What people ask, and the names of the answers:
        How high can punitive damages go?  ->  pd_most, pd_ratio
        Will the court cut this award?  ->  pd_cut, pd_most

    Leave out what is not known; never guess.

    :param pd_physical: Was the harm physical, and not only economic? Serious harm to emotional or mental health counts (Roby, Rubio); distress that only goes with a loss of money does not (Nickerson).
    :param pd_safety: Did the conduct show indifference to, or reckless disregard of, the health or safety of others?
    :param pd_vulnerable: Was the victim financially vulnerable (or, as some courts put it, otherwise dependent)?
    :param pd_repeated: Did the conduct involve repeated actions, and not one isolated incident?
    :param pd_deceit: Was the harm the result of intentional malice, trickery or deceit, and not of accident?
    :param pd_compensatory: How much did the jury award in compensatory damages?
    :param pd_award: How much did the jury award in punitive damages?

    Not covered:
        This is a range drawn from 18 published decisions of 2003 to 2021, not a formula: the courts say that there is none. The order of the cases supports the direction of each factor, but only a few pairs could have contradicted it
        Ratios are in whole percent: a floor is rounded down, an exact ratio to the nearest percent
        How strong each factor is, the wealth of the defendant, punishment elsewhere for the same conduct, and a punitive element in awards for distress: courts weigh them, and this file does not
        Tilkey (2020), where the court did not say outright that the second factor was present: read as present, it would contradict Izell; Textron (2004) and Diamond Woodworks (2003), whose four-to-one rule the Supreme Court rejected; Amerigraphics (2010), whose way of counting the harm it later disapproved
        Whether punitive damages are allowed at all (Civil Code section 3294: oppression, fraud or malice by clear and convincing evidence), and the state-law limit of passion and prejudice
        Some of these courts count emotional distress as physical harm, and add lawyers' fees for winning insurance benefits to the damages; read the cases before you sort yours
    """
    return Facts("ca_punitive", {"pd_physical": pd_physical, "pd_safety": pd_safety, "pd_vulnerable": pd_vulnerable, "pd_repeated": pd_repeated, "pd_deceit": pd_deceit, "pd_compensatory": pd_compensatory, "pd_award": pd_award})


def ca_stay_or_pay(
    *,
    made_on: Optional[Date] = None,
    pay_on_leaving: Optional[YesNo] = None,
    kind: Optional[Literal["a bonus that is not tied to performance", "tuition for a transferable degree", "a state-approved apprenticeship", "a government loan or grant program", "a loan for a home", "paid time off taken before it was earned", "something else"]] = None,
    separate_paper: Optional[YesNo] = None,
    lawyer_days: Optional[Number] = None,
    charges_interest: Optional[YesNo] = None,
    retention: Optional[Number] = None,
    served: Optional[Number] = None,
    received: Optional[Money] = None,
    demanded: Optional[Money] = None,
    may_defer: Optional[YesNo] = None,
    left_by_choice: Optional[YesNo] = None,
    even_if_dismissed: Optional[YesNo] = None,
    condition_of_job: Optional[YesNo] = None,
    stated_amount: Optional[YesNo] = None,
    advance_hours: Optional[Number] = None,
    worker_damage: Optional[Money] = None,
) -> Facts:
    """Stay-or-pay clauses: paying back a bonus or training when you leave (California, United States).

    What people ask, and the names of the answers:
        Do I have to pay back my sign-on bonus if I leave?  ->  clause_void, no_clause
        How much of my bonus can they ask back at most?  ->  most_back, asked_too_much, in_proportion
        Can we ask for the training costs back when somebody quits?  ->  no_clause, worker_award

    Leave out what is not known; never guess.

    :param made_on: On what day was the contract with the pay-back clause made?
    :param pay_on_leaving: Does the contract make the worker pay because the job ends: pay back money, a loan that then falls due or is collected again, a fee for quitting, replacement, retraining or visa costs, or damages for lost profit? A debt that is owed whether or not the job ends: no.
    :param kind: What would the worker have to pay back? A bonus: money such as a sign-on or retention bonus that does not depend on performance. Tuition: only for a degree from an accredited outside school that is useful elsewhere and not required for the job. An apprenticeship: only one approved by the State's Division of Apprenticeship Standards. A loan for a home: also for renting one. Training, a bootcamp, visa costs, a performance bonus or a fee for quitting: something else.
    :param separate_paper: Are the pay-back terms in a document separate from the employment contract (for paid time off: separate, and shown when the worker asked for the time)?
    :param lawyer_days: Was the worker told of the right to ask a lawyer, and how many business days did the employer give for it before signing (0 if not told)? Leave out weekends and holidays; the time offered counts, even if the worker signed sooner.
    :param charges_interest: Does interest build up on the amount to pay back?
    :param retention: How many months must the worker stay, counted from the day the money was received? In months.
    :param served: How many full months had passed since the money was received when the job ended? A month only begun does not count here, so it is 0 during the first month. To judge a clause before anybody leaves, take the last full month before the amount goes down. In months.
    :param received: How much was paid to or for the worker in all (the whole bonus or tuition, not the part still owed)?
    :param demanded: How much does the contract say must be paid back on that day? Work it out by the contract's own schedule (for example 1/24 less for every month begun, or for every full month).
    :param may_defer: Could the worker have chosen to receive the bonus only at the end of the period, with nothing to pay back?
    :param left_by_choice: Did the worker choose to leave, or were they dismissed for misconduct? (no: laid off or dismissed for another reason; to judge a clause before anybody leaves: yes only if it asks for money in these two cases alone)
    :param even_if_dismissed: Does the contract demand the money back even if the worker is dismissed without misconduct?
    :param condition_of_job: For tuition: did the employer require the degree for the job?
    :param stated_amount: For tuition: did the contract state the amount to pay back before the worker agreed, and is it no more than what the employer paid?
    :param advance_hours: Only for paid time off taken before it was earned: how many hours of it must be paid back?
    :param worker_damage: What did the clause cost the worker ($0 if nothing yet)?

    Not covered:
        The most that may be asked back is worked out here for periods of 6, 12, 18 and 24 months only; for another period multiply the payment by the full months left and divide by the months of the period
        One further exception: payments by securities and insurance firms to their agents (paragraph (2)(F)); if that is the case, this file is too strict
        The law asks for a share of the remaining term and does not say whether it is counted in months or in days. This file counts full months, so the whole amount may be asked back during the first month; counted by the day it would be a little less from the first day on. A contract that takes off a part for every month begun asks for less and passes both ways
        Paid time off counts here only when the worker chose to leave; whether a dismissal for misconduct is enough for it is not settled by the text (paragraph (2)(G) speaks of voluntary separation)
        The conditions of grants for recruitment (paragraph (2)(A)(ii)); contracts from before 2027, which may still be unlawful under sections 201 to 221 and 2802 of the Labor Code or as unfair competition
        That tuition repayment may not be accelerated on leaving (paragraph (2)(B)(iv)) is counted here as part of being in proportion
    """
    return Facts("ca_stay_or_pay", {"made_on": made_on, "pay_on_leaving": pay_on_leaving, "kind": kind, "separate_paper": separate_paper, "lawyer_days": lawyer_days, "charges_interest": charges_interest, "retention": retention, "served": served, "received": received, "demanded": demanded, "may_defer": may_defer, "left_by_choice": left_by_choice, "even_if_dismissed": even_if_dismissed, "condition_of_job": condition_of_job, "stated_amount": stated_amount, "advance_hours": advance_hours, "worker_damage": worker_damage})


def ca_wage_statement(
    *,
    bad_stubs: Optional[Number] = None,
    hard_to_tell: Optional[YesNo] = None,
    knowing: Optional[YesNo] = None,
    good_faith: Optional[YesNo] = None,
    actual_damages: Optional[Money] = None,
    records_kind: Optional[Literal["payroll records", "personnel file"]] = None,
    file_days: Optional[Number] = None,
    records_asked: Optional[Date] = None,
    records_given: Optional[Date] = None,
) -> Facts:
    """Pay stubs and payroll records (California, United States).

    What people ask, and the names of the answers:
        My pay stubs are wrong: what am I owed?  ->  stub_penalty
        How long do they have to give me my payroll records?  ->  records_due, give_records, records_penalty, records_late
        How long do they have to show me my personnel file?  ->  records_due, give_file, records_penalty

    Leave out what is not known; never guess.

    :param bad_stubs: For how many pay periods in the last year (count back from the day of the claim, for this one employee) was the pay stub missing, or was one of these missing or wrong: gross and net pay; total hours (not needed for exempt staff on a salary); each hourly rate with its hours; piece rates and units; deductions; the dates of the period; the employee's name and the last four digits of the Social Security number or an employee number; the employer's legal name and address?
    :param hard_to_tell: Was there no stub, or could a reasonable person not work out the right figures from the stub alone?
    :param knowing: Did the employer know the facts that made the stubs wrong (rather than an isolated clerical mistake)?
    :param good_faith: Did the employer have a reasonable, good-faith belief that its pay stubs complied with the law?
    :param actual_damages: How much did the wrong stubs cost the employee ($0 if nothing can be shown)?
    :param records_kind: Did the employee ask for payroll records (pay, hours, pay stubs: 21 days) or for the personnel file (performance, training, grievances: 30 days)? If for both, ask Eagle once for each.
    :param file_days: Only for a personnel file: if both sides agreed in writing on a later day, how many calendar days after the request is it (30 without such an agreement; more than 35 does not count)? In days.
    :param records_asked: On what day did the employer get the request? For payroll records it can be oral or in writing; for the personnel file it must be in writing.
    :param records_given: On what day were they given (or today's date, if they still are not)? Eagle counts calendar days, not working days, and does not count the day of the request.

    Not covered:
        Lawyers' fees and orders of a court; public employers; household employees; who counts as an exempt employee whose hours need not be shown (subdivision (j))
        Limits of the right to the personnel file: one request a year after the job has ended, at most 50 requests a month by representatives, no right during a lawsuit about the job, letters of reference and criminal investigations left out, some union contracts (section 1198.5(d), (h), (n), (p), (q)). Records of education and training belong to the file since January 1, 2026
        The year within which a claim must be made; penalties under the Private Attorneys General Act, which are in the law ca_paga
    """
    return Facts("ca_wage_statement", {"bad_stubs": bad_stubs, "hard_to_tell": hard_to_tell, "knowing": knowing, "good_faith": good_faith, "actual_damages": actual_damages, "records_kind": records_kind, "file_days": file_days, "records_asked": records_asked, "records_given": records_given})


def ca_workday(
    *,
    worked: Optional[Number] = None,
    planned: Optional[Number] = None,
    outside_cause: Optional[YesNo] = None,
    own_wish: Optional[YesNo] = None,
    second_call: Optional[YesNo] = None,
    second_worked: Optional[Number] = None,
    meal_1: Optional[YesNo] = None,
    meal_1_waived: Optional[YesNo] = None,
    meal_2: Optional[YesNo] = None,
    meal_2_waived: Optional[YesNo] = None,
    rests: Optional[Number] = None,
    day_rate: Optional[Money] = None,
    split_shift: Optional[YesNo] = None,
    least_hour: Optional[Money] = None,
    day_paid: Optional[Money] = None,
) -> Facts:
    """One day of work in California: overtime, breaks, being sent home early or called in again (California, United States).

    What people ask, and the names of the answers:
        I worked 11 hours yesterday: what am I owed?  ->  day_due, work_pay, premium_pay, day_short
        I had a split shift: do I get extra pay?  ->  split_premium
        I had no lunch break: what do I get?  ->  meal_premium, rest_premium, meals_due, rests_due
        I was sent home early, after less than half of my shift: what do I get (reporting time pay)?  ->  reporting_hours, day_due
        I had to come back the same day for a meeting, a training or more work (called back, second shift): what do I get for it?  ->  second_pay, reporting_hours, day_due

    Leave out what is not known; never guess.

    :param worked: How long did you work on that day in all, a second call to work included, without unpaid meal breaks? Short paid rest breaks count as work; a shift past midnight is split where the employer's workday begins. In hours.
    :param planned: How many hours were you scheduled to work on that day, or do you usually work? Leave out a second call to work. (0 if you were told in time not to come and did not go) In hours.
    :param outside_cause: If you were sent home early: was it because of a threat to people or property, advice of the authorities, a failure of power, water, gas or sewers, a natural disaster or another cause outside the employer's control? Few customers or little work: no.
    :param own_wish: If the day was cut short: did you yourself ask to leave, for example because you were ill? Sent home by the employer: no.
    :param second_call: Did you have to come in a second time on the same day, after you had been let go: called back to work, or to a training or a meeting? A meal break in between is no second time.
    :param second_worked: If you had to come in a second time on that day: how long did you work then? (It is part of the time worked on the day.) In hours.
    :param meal_1: Could you take 30 minutes off, free of all duty and of being on call, before the end of your fifth hour of work? Yes also if you were free to take it and chose not to; no if the break was shorter, later, interrupted by work or missing (whether one was due is for the law to say).
    :param meal_1_waived: Did you and the employer agree to skip the first meal break?
    :param meal_2: Could you take a second 30 minutes off, free of all duty, before the end of your tenth hour of work? Yes also if you were free to take it and chose not to; no if it was shorter, later, interrupted by work or missing.
    :param meal_2_waived: Did you and the employer agree to skip the second meal break?
    :param rests: How many paid rest breaks of at least ten minutes could you take, free of all duty (also those that you chose not to take)? Leave out the meal breaks.
    :param day_rate: What is your regular rate of pay per hour (with bonuses that are earned by work; on a salary: the weekly salary divided by 40)?
    :param split_shift: Did the employer split the day with an unpaid break of more than an hour for its own needs, not at your wish and not a meal break (somebody who lives at the workplace: no)?
    :param least_hour: Only for a split shift: what is the minimum wage per hour on that day at the place of work (the higher of the State's and the city's)?
    :param day_paid: How much were you paid for the day, before deductions, extra pay for missed breaks included, without tips and repaid expenses?

    Not covered:
        Who is exempt (the law ca_exempt); the 40 hours of the week and the seventh day (the law ca_overtime); alternative workweeks; health care, bakeries, film, drivers and guards, which have their own rules on breaks
        From January 1, 2027 the rules on meal breaks do not reach some stationary engineers under a union contract (section 512, AB 2078, Stats. 2026, Ch. 287)
        On-duty meal breaks by written agreement; whether an employer that offers a break must see to it that it is taken (Brinker: it need not, but it may not discourage breaks)
        Time records that show no break raise a presumption that none was given, and may not be rounded (Donohue v. AMN Services, 2021)
        Extra pay for breaks counts as wages: paid late, it brings waiting-time penalties and wrong wage statements (Naranjo v. Spectrum Security, 2022 and 2024); see the laws final_pay and ca_wage_statement
        The rest breaks and the pay for being sent home or called in again are those of Wage Order 4; section 5 stands in the same words in Wage Order 5 (restaurants, hotels) and Wage Order 7 (shops)
        A split shift: whoever earns enough above the minimum wage gets nothing extra, since the pay for the day already covers the minimum wage for one more hour; what counts as split is for the wage order (section 2(Q)) and the courts
        Paid standby time (Wage Order 4, section 5(D)); being called in a third time
    """
    return Facts("ca_workday", {"worked": worked, "planned": planned, "outside_cause": outside_cause, "own_wish": own_wish, "second_call": second_call, "second_worked": second_worked, "meal_1": meal_1, "meal_1_waived": meal_1_waived, "meal_2": meal_2, "meal_2_waived": meal_2_waived, "rests": rests, "day_rate": day_rate, "split_shift": split_shift, "least_hour": least_hour, "day_paid": day_paid})


def ca_worker_status(
    *,
    free_hand: Optional[YesNo] = None,
    outside_business: Optional[YesNo] = None,
    own_trade: Optional[YesNo] = None,
    relation: Optional[Literal["a business for another business", "a listed professional service", "feedback for a data aggregator", "none of these"]] = None,
    b2b_all: Optional[YesNo] = None,
    six_all: Optional[YesNo] = None,
    feedback_free: Optional[YesNo] = None,
    only_tasks: Optional[YesNo] = None,
    bo_control: Optional[Literal["points to a contractor", "neutral", "points to an employee"]] = None,
    bo_distinct: Optional[Literal["points to a contractor", "neutral", "points to an employee"]] = None,
    bo_regular: Optional[Literal["points to a contractor", "neutral", "points to an employee"]] = None,
    bo_tools: Optional[Literal["points to a contractor", "neutral", "points to an employee"]] = None,
    bo_payment: Optional[Literal["points to a contractor", "neutral", "points to an employee"]] = None,
    wilful_count: Optional[Number] = None,
    pattern: Optional[YesNo] = None,
) -> Facts:
    """Employee or contractor in California (California, United States).

    What people ask, and the names of the answers:
        Am I an employee or a contractor in California?  ->  ca_employee, abc_met, old_test
        Can our startup pay this developer as a contractor?  ->  ca_employee, abc_met
        What can it cost to treat employees as contractors in California?  ->  misclass_most, misclass_least, ca_employee
        Are our data labellers employees?  ->  ca_employee, old_test

    Leave out what is not known; never guess.

    :param free_hand: Is the worker free from the company's control and direction in how the work is done, both in the contract and in fact?
    :param outside_business: Is the work outside the company's usual business (a plumber for a software company: yes; a software developer for a software company: no)?
    :param own_trade: Does the worker already run an independent business of this kind (own clients, advertising, a license or a company)? Being allowed to start one, or a contract that calls them independent: not enough.
    :param relation: Is it a contract between two businesses (a sole proprietor counts); a listed professional service (creative marketing, human resources administration, travel agent, graphic design, grant writing, fine art, enrolled tax agent, payment processing agent, photography or video but not for films, writing, translating, editing, illustrating, content for publications, licensed beauty work, a master class, appraisal, forestry; not software); personal feedback on products or ideas for a data aggregator; or none of these? If two fit, take the one whose conditions are met.
    :param b2b_all: Are all twelve conditions met: no control; services to the company itself, not to its customers (unless staff of the other business do the work under its own name and it regularly has other clients); a written contract with the price and the day of payment; a business license if the city requires one; a place of business of its own (a home counts); an established business of the same kind; free to serve others; advertised to the public; own tools; negotiates rates; sets hours and place; no contractor's license needed for the work?
    :param six_all: Are all six conditions met: a place of business of their own (a home counts); a business license if required; sets or negotiates rates; sets hours; does such work for others or offers it; uses independent judgment? Photographers, writers, editors and content creators also need a written contract with the rate and the time of payment (for all but photographers also the rights to the work), must not replace an employee who did the same work at the same volume, must not work mainly at the company's place, and must be free to work for others. Marketing must be original and creative, human resources work intellectual and varied.
    :param feedback_free: Is the person free in what the feedback says, does it need their own judgment, and may they refuse tasks without any penalty?
    :param only_tasks: Is the person there only to complete individual tasks (labelling, rating by a rule book), and not to give personal feedback?
    :param bo_control: Who has the right to control how the work is done? (the company: points to an employee)
    :param bo_distinct: Is the worker in a distinct occupation or business of their own (contractor), or not (employee)?
    :param bo_regular: Is the work part of the regular business of the company (employee), or not (contractor)?
    :param bo_tools: Who provides the tools and the place of work: the company (employee) or the worker (contractor)?
    :param bo_payment: Is the worker paid by time (employee) or by the job (contractor)?
    :param wilful_count: How many workers in this position did the company treat as contractors although it knew that they were employees (0 if it did not know)?
    :param pattern: Is this a pattern or practice: done again and again or as a policy, not once or by chance?

    Not covered:
        The other exceptions of sections 2777 to 2784 (referral agencies, entertainment, licensed doctors, lawyers, engineers and accountants, direct sales, construction, newspapers, single events) and the drivers of app companies under Proposition 22
        How a court counts the factors of Borello is not a formula: the Supreme Court says that they cannot be applied mechanically. The bounds rest on 12 decisions in which a court of appeal decided the question itself; 8 more, which only accepted the finding of a trial court or board, are kept in the case table and not used
        Some of the grades are a reading of the report and not the words of the court; sources/cases/ca/borello.json marks them
        The penalty for wilful misclassification counts here one violation for each worker; unpaid overtime, breaks, expenses and pay stubs come on top and have laws of their own; a notice on the website for a year (section 226.8(e))
        Joint employers, and the tests for federal wage, tax and pension law
    """
    return Facts("ca_worker_status", {"free_hand": free_hand, "outside_business": outside_business, "own_trade": own_trade, "relation": relation, "b2b_all": b2b_all, "six_all": six_all, "feedback_free": feedback_free, "only_tasks": only_tasks, "bo_control": bo_control, "bo_distinct": bo_distinct, "bo_regular": bo_regular, "bo_tools": bo_tools, "bo_payment": bo_payment, "wilful_count": wilful_count, "pattern": pattern})


def ca_workplace_ai(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    discipline: Optional[YesNo] = None,
    reliance: Optional[Literal["none", "one thing among others", "the main basis", "the only basis"]] = None,
    human_check: Optional[YesNo] = None,
    borne_out: Optional[YesNo] = None,
    notice_given: Optional[YesNo] = None,
    data_asked: Optional[YesNo] = None,
    data_described: Optional[YesNo] = None,
    infers_status: Optional[YesNo] = None,
    predicts_rights: Optional[YesNo] = None,
    waived: Optional[YesNo] = None,
    defense: Optional[YesNo] = None,
    reads_emotions: Optional[YesNo] = None,
    for_safety: Optional[YesNo] = None,
    reads_brains: Optional[YesNo] = None,
    bathroom_watch: Optional[YesNo] = None,
    court_order: Optional[YesNo] = None,
    violations: Optional[Number] = None,
) -> Facts:
    """Artificial intelligence and surveillance at work (California, United States).

    What people ask, and the names of the answers:
        Can software fire me?  ->  not_alone, corroborate, tell_employee
        Our performance tool flags people for dismissal: what must we do?  ->  corroborate, tell_employee, describe_data, ads_fine
        Can my employer use AI to read my mood?  ->  no_emotions

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param discipline: Is it a decision to discipline or dismiss an employee? Hiring, promotion, pay or the assignment of work: no.
    :param reliance: How much did the decision rest on a score, ranking, classification or recommendation by software? A calculator, spreadsheet or database that only holds facts: none.
    :param human_check: Did a person check the output against the data behind it or other information, such as evaluations, the personnel file, the work itself, peer reviews or witnesses?
    :param borne_out: Did that person confirm that the output was accurate, complete and not misleading?
    :param notice_given: Did the employee get, together with the decision, a separate written notice in plain words that software was the main basis, that a human confirmed it, whom to contact also to see their own data, and that retaliation is forbidden?
    :param data_asked: Did the employee ask which of their data the software used?
    :param data_described: Did the employer give a meaningful description of the employee's own data that the software used?
    :param infers_status: Is software used to infer an employee's race, religion, national origin, sex, gender, sexual orientation, marital status, age, disability, medical condition or other status that the Fair Employment and Housing Act protects?
    :param predicts_rights: Is software used to predict who will use their legal rights (organizing, complaints, leave), and to act against them?
    :param waived: Is there a union contract that clearly and explicitly waives these rules, sets pay and conditions, and gives protection from management by algorithm? All three are needed.
    :param defense: Is the use required by, or reasonably necessary under, a federal law or a binding federal contract about developing aircraft, or products or services for national security, military, space or defense?
    :param reads_emotions: Does the company use an AI tool on employees that recognizes, infers or predicts how they feel?
    :param for_safety: Is that tool used to ensure safety (for example, to see that a machine operator is in distress)?
    :param reads_brains: Does the company use an AI tool on employees that collects neural data (measurements of brain or nerve activity)?
    :param bathroom_watch: Does any camera, microphone, tracker or other tool monitor employees inside a bathroom at work? No for: a check only of who goes in and out; a device that the employee brings along by choice; a required badge or alarm without sound, video or AI; smoke detectors.
    :param court_order: Is that monitoring directed by a court order?
    :param violations: How many violations were there (for example, how many decisions)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Use of software to break other labor, safety or civil rights laws (section 1522(a)(1)), which depends on those laws; how the notice must be worded; what counts as an automated decision system
        Orders of the Labor Commissioner, civil actions, punitive damages and lawyers' fees; the fines of up to $500 for each violation of the surveillance rules; retaliation (section 1526)
        The federal exception covers only the operations that need it
        Rules on automated decisions of the Civil Rights Council (discrimination) and of the California Privacy Protection Agency (privacy), which apply as well
        How far the sentence on safety in section 1581(b) reaches is open: it may cover only tools that do not read emotions at all
        The right to leave devices outside the bathroom (section 1561(b)), and the older rule on recording in restrooms and changing rooms (section 435)
    """
    return Facts("ca_workplace_ai", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "discipline": discipline, "reliance": reliance, "human_check": human_check, "borne_out": borne_out, "notice_given": notice_given, "data_asked": data_asked, "data_described": data_described, "infers_status": infers_status, "predicts_rights": predicts_rights, "waived": waived, "defense": defense, "reads_emotions": reads_emotions, "for_safety": for_safety, "reads_brains": reads_brains, "bathroom_watch": bathroom_watch, "court_order": court_order, "violations": violations})


def sf_fair_chance(
    *,
    staff_everywhere: Optional[Number] = None,
    state_staff: Optional[Number] = None,
    job_in_city: Optional[Number] = None,
    check_required: Optional[YesNo] = None,
    offered: Optional[YesNo] = None,
    asked_record: Optional[YesNo] = None,
    record_age: Optional[Number] = None,
    with_vulnerable: Optional[YesNo] = None,
    now_legal: Optional[YesNo] = None,
    refused: Optional[YesNo] = None,
    weighed: Optional[YesNo] = None,
    warned_on: Optional[Date] = None,
    calendar_wait: Optional[Number] = None,
    working_wait: Optional[Number] = None,
    applicants: Optional[Number] = None,
    earlier: Optional[Number] = None,
    violated_on: Optional[Date] = None,
) -> Facts:
    """Criminal records in hiring (San Francisco, California, United States).

    What people ask, and the names of the answers:
        Can an employer in San Francisco ask about my criminal record?  ->  offer_first, too_old
        Can they refuse me for a conviction?  ->  not_use_old, weigh_it, wait_state, wait_city, refuse_from
        Our application form asked about convictions: what can it cost?  ->  fine_in_all, fine_each, violation_count

    Leave out what is not known; never guess.

    :param staff_everywhere: How many people does the employer have in all, owners included, everywhere?
    :param state_staff: How many of them are employees (leave out owners who are not employed)?
    :param job_in_city: For how many hours a week is the work done in San Francisco? In hours.
    :param check_required: Does a law (for example a securities or child care rule) require a criminal record check for this job, or bar people with such a record from it? A policy of the company or of a client: no.
    :param offered: Had the employer made a conditional offer of the job before it asked about or looked at the record?
    :param asked_record: Did the employer ask about the criminal record (on a form, in an interview), search for it or get a report? Only asking for consent to a later check: no.
    :param record_age: How long ago was the person sentenced (not: the offense or the release)? In years, or in months when it is close to seven years: 7 years and a few days are 85 months. In years.
    :param with_vulnerable: Does the job involve services to, or authority over, minors or dependent adults, or care, support or supervision of people of 65 or older (serving older customers does not count)?
    :param now_legal: Is what the person did no longer a crime today (for example possession of a little cannabis)?
    :param refused: Does the employer refuse the person, wholly or partly because of the record (for an employee also: dismiss or not promote)?
    :param weighed: Did the employer look, for this person, at how serious the conviction is, how it relates to the duties of this job, how long ago it was, and what shows rehabilitation or a mistake in the record? A blanket rule: no.
    :param warned_on: On what day did the applicant get the written warning that the employer means to refuse because of the record?
    :param calendar_wait: How many whole calendar days lay between the written warning of a refusal and the final refusal, neither of these two days counted (warning on the 1st, refusal on the 9th: 7; in a table: refusal - warning - 1)? In days.
    :param working_wait: How many whole business days (without weekends and holidays) lay between the warning and the final refusal, neither of these two days counted (in a table: workdays(warning + 1, refusal - 1))? In days.
    :param applicants: How many applicants or employees did the same mistake touch (for example everybody who filled in the form)?
    :param earlier: How many violations has the City found against this employer before?
    :param violated_on: On which day did the violation happen, or would it happen (for example the day on which the applicant was asked about the record; for a violation that goes on, its last day so far)?

    Not covered:
        Arrests without a conviction, diversion, dismissed and juvenile cases and infractions, which can never be used; and since August 10, 2026 convictions elsewhere for abortion, drag and gender-affirming care that would be lawful here
        What a conviction has to do with the job (directly related), and what counts as rehabilitation; the City does not review that judgement of the employer
        An adverse action must also relate to work that is in the City wholly or in substantial part (section 4903, Adverse Action); this file counts the eight hours a week of the definition of employment only
        The notices themselves, a further five business days when the person disputes the report, the final notice with the right to complain, and the City's duty to wait a reasonable time after hearing from the applicant
        The City's rules when another law requires a check, the rules for city contractors and for housing, and the federal Fair Credit Reporting Act
        The ordinance says what must happen if the applicant answers within seven days; that the employer has to wait for these seven days is a reading. Both periods are counted here as full days between the warning and the refusal, since the applicant may still answer on the last of them. Seven calendar days hold five weekdays, so the City's first day is also late enough for the State unless a holiday falls into them
        Ordinance 128-26 doubled the fines with effect from August 10, 2026. Its own words on older violations were not read, because the City's websites refuse programs; that the day of the violation decides is a reading
        Lawsuits by the City Attorney, and by the applicant after a complaint and a waiting time, for $1,000 a day ($500 for violations until August 9, 2026) and lawyers' fees (section 4909(b)); claims under the Fair Employment and Housing Act
    """
    return Facts("sf_fair_chance", {"staff_everywhere": staff_everywhere, "state_staff": state_staff, "job_in_city": job_in_city, "check_required": check_required, "offered": offered, "asked_record": asked_record, "record_age": record_age, "with_vulnerable": with_vulnerable, "now_legal": now_legal, "refused": refused, "weighed": weighed, "warned_on": warned_on, "calendar_wait": calendar_wait, "working_wait": working_wait, "applicants": applicants, "earlier": earlier, "violated_on": violated_on})


def sf_flexible_work(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    care_for: Optional[YesNo] = None,
    flex_hours: Optional[Number] = None,
    served: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    answered_on: Optional[Date] = None,
    granted: Optional[YesNo] = None,
    talked: Optional[YesNo] = None,
    hardship: Optional[YesNo] = None,
    review_asked_on: Optional[Date] = None,
    met_on: Optional[Date] = None,
    revoke_notice: Optional[Number] = None,
) -> Facts:
    """Flexible work for caregivers in San Francisco (San Francisco, California, United States).

    What people ask, and the names of the answers:
        I have a small child: can my employer refuse remote work?  ->  grant_or_show, flex_right
        By when must we answer a request for flexible hours?  ->  answer_by, answer_in_time, answer_late_days
        My request was refused: how do I get a review, and by when?  ->  review_by, meet_by, decide_by

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param care_for: Is this person a main carer for a child under 18 for whom they have parental responsibility; or for a spouse, domestic partner, child, parent, sibling, grandparent or grandchild who is 65 or older or has a serious health condition (hospital care or continuing treatment)? An aunt, cousin or friend: no.
    :param flex_hours: How many hours a week does this person work in San Francisco, counting remote work if the employer has an office there? In hours.
    :param served: How many months had this person worked for the employer on the day of the request? In months.
    :param asked_on: On what day did this person ask for the arrangement (orally or in writing)?
    :param answered_on: On what day did the employer answer in writing (or today's date, if it has not)? A talk or an oral answer does not count.
    :param granted: Did the employer agree to the arrangement?
    :param talked: Before refusing or withdrawing, did the employer look for another arrangement together with this person, in good faith?
    :param hardship: Would the arrangement cause significant expense or operational difficulty, given the employer's size and resources: costs (lost productivity, hiring, retraining, transfers), harm to customers, work that colleagues cannot take over, or too little work at the times or places asked for? A mere preference for people in the office: no.
    :param review_asked_on: On what day did the employee ask in writing for the refusal to be reconsidered?
    :param met_on: On what day did both sides meet about the request to reconsider?
    :param revoke_notice: How many days of written notice did the employer give before withdrawing an arrangement? In days.

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether something is an undue hardship is a judgement about cost, customers, colleagues and the size of the business; here it is a fact
        The meeting that the employer may ask for, and longer deadlines by agreement
        Protection from retaliation, notices, records, fines and exemptions by a union contract
        Leave, disability accommodation and discrimination law, which may give more
        The City may exempt some jobs in public health and safety (section 32.11)
    """
    return Facts("sf_flexible_work", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "care_for": care_for, "flex_hours": flex_hours, "served": served, "asked_on": asked_on, "answered_on": answered_on, "granted": granted, "talked": talked, "hardship": hardship, "review_asked_on": review_asked_on, "met_on": met_on, "revoke_notice": revoke_notice})


def sf_growing_company(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    weekly_persons: Optional[Number] = None,
    nonprofit: Optional[YesNo] = None,
    city_hours_week: Optional[Number] = None,
    days_since_hire: Optional[Number] = None,
    month_1: Optional[Number] = None,
    month_2: Optional[Number] = None,
    month_3: Optional[Number] = None,
    quarter_ends: Optional[Date] = None,
    manages: Optional[YesNo] = None,
    yearly_pay: Optional[Money] = None,
    on_medicare: Optional[YesNo] = None,
    waived_care: Optional[YesNo] = None,
    care_spent: Optional[Money] = None,
    makes_genai: Optional[YesNo] = None,
    system_users: Optional[Number] = None,
    makes_media: Optional[YesNo] = None,
    only_games: Optional[YesNo] = None,
    hidden_mark: Optional[YesNo] = None,
    free_tool: Optional[YesNo] = None,
    sites_users: Optional[Number] = None,
    shows_origin: Optional[YesNo] = None,
    mark_days: Optional[Number] = None,
    released: Optional[Date] = None,
    special_use: Optional[YesNo] = None,
    data_page: Optional[YesNo] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    ca_framework: Optional[YesNo] = None,
    ca_report: Optional[YesNo] = None,
    ca_summary: Optional[YesNo] = None,
    safety_staff: Optional[YesNo] = None,
    ca_rights_notice: Optional[YesNo] = None,
    ca_channel: Optional[YesNo] = None,
    ca_found_on: Optional[Date] = None,
    late_checks: Optional[YesNo] = None,
    leave_policy: Optional[YesNo] = None,
    ranges_shown: Optional[YesNo] = None,
    care_program: Optional[YesNo] = None,
    flex_policy: Optional[YesNo] = None,
    pay_data: Optional[YesNo] = None,
    emergency_policy: Optional[YesNo] = None,
    requests_ready: Optional[YesNo] = None,
) -> Facts:
    """What a growing company in San Francisco has to have in place (San Francisco, California, United States).

    What people ask, and the names of the answers:
        Which rules come with our next hires?  ->  need_late_checks, need_leave, need_ranges, need_care, need_flex, need_pay_data, need_emergency, care_bill
        What must a growing AI startup in San Francisco have in place?  ->  need_late_checks, need_leave, need_ranges, need_care, need_flex, need_pay_data, need_emergency, need_requests, describe_training, mark_content, offer_tool, ca_publish_report, ca_publish_framework, care_bill

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param weekly_persons: How many people work for the company in an average week of the quarter? Count everybody everywhere: part-timers, temps, managers, owners who are paid for work, and people of companies in the same group.
    :param nonprofit: Is it a nonprofit corporation?
    :param city_hours_week: How many hours a week does this person work in San Francisco, on average over the part of the quarter in which they were employed? Work from their own home in the City and trips with stops there count; work from a home elsewhere and driving through do not. In hours.
    :param days_since_hire: How many calendar days had passed from the hire to the end of the quarter in question? Earlier time counts if they came back within a year. In days.
    :param month_1: For how many hours in San Francisco was this person paid in the first month of the quarter (full time on a salary: 40 a week; of vacation, holidays and sick leave the same share as of the work in the City)? Leave out all hours before the first day of the month that begins 90 days or more after the hire. In hours.
    :param month_2: For how many hours in San Francisco was this person paid in the second month of the quarter (count as for the first month; 0 if it lies before that day)? In hours.
    :param month_3: For how many hours in San Francisco was this person paid in the third month of the quarter (count as for the first month; 0 if it lies before that day)? In hours.
    :param quarter_ends: On what day does the quarter end (March 31, June 30, September 30 or December 31)?
    :param manages: Does this person make company policy at their own discretion; hire, discipline, assign or direct staff with independent judgment, not as routine; or handle labor relations policy in confidence? A title alone, or carrying out policy: no.
    :param yearly_pay: What is this person's yearly pay, commissions included, without overtime, gifts and bonuses that the employer is free to give (for part of a year: the pay for a whole year)?
    :param on_medicare: Is this person eligible for Medicare or TRICARE (enrolled or not)? Medi-Cal does not count.
    :param waived_care: Does this person get health care through another employer (their own second job, or as a spouse, domestic partner, child or dependent), and did they freely sign the City's own waiver form, which lasts one year and which they have not taken back? Insurance bought privately, Medi-Cal or a county program: no.
    :param care_spent: How much did the company spend on this person's health care for the quarter (its part of medical, dental and vision premiums, payments to a health savings account or to the City)? Leave out money that it can get back, the employee's part, extra wages or cash for declining, insurance that was offered and declined, workers' compensation, Medicare and other payments the law requires, and its own administration.
    :param makes_genai: Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no.
    :param system_users: How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026.
    :param makes_media: Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no.
    :param only_games: Is the product only a video game without content from users?
    :param hidden_mark: Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it?
    :param free_tool: Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system?
    :param sites_users: How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count.
    :param shows_origin: Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place?
    :param mark_days: On how many days was the rule broken?
    :param released: On what day was the system, or its latest substantial change, released?
    :param special_use: Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only?
    :param data_page: Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param ca_framework: Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use.
    :param ca_report: Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators.
    :param ca_summary: Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing?
    :param safety_staff: Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents?
    :param ca_rights_notice: Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each?
    :param ca_channel: Is there an internal way for them to report anonymously, with a monthly update on what happens?
    :param ca_found_on: On which day did the company discover the incident?
    :param late_checks: Do recruiters look at criminal records only after a conditional offer?
    :param leave_policy: Does the company hold a job open for up to 12 weeks of family or medical leave?
    :param ranges_shown: Does every job posting show the pay range, also those through recruiters and job sites?
    :param care_program: Does the company spend at least the City's hourly rate on health care for each employee who works 8 or more hours a week in the City and was hired 90 or more days ago?
    :param flex_policy: Does the company answer caregivers' requests for flexible work in writing within 21 days?
    :param pay_data: Does the company file the pay data report with the State's Civil Rights Department each May?
    :param emergency_policy: Does the company grant paid leave in a public health emergency?
    :param requests_ready: Can the company answer people's requests about their personal data within 45 days?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The way to spend the money: insurance, the City Option, plans that pay benefits themselves; and the notice, record and yearly report duties with their own fines (section 21.4(e)(2))
        Trainees at nonprofits, employees under the Health Care Accountability Ordinance, telework outside the City, and tips and surcharges
        An average such as 99.5 persons: the ordinance calls 20 to 99 medium and 100 or more large, and says nothing about the space between; this file counts whole persons
        Cutting jobs to get below a size: the company must show that it was not done to escape the ordinance (section 21.4(c))
        Federal rules on health coverage, which apply on their own from 50 full-time employees
        An employer with one health plan for everybody may count the average spending under rule 5.8, so that a cheap premium for a young employee is not by itself a breach
        Money spent after its last day; the fine needs five more business days; the rates before 2019 and after 2027
        The notices of the City exempt managers who earn more than the figure, its rules (3.6.3) those at or above it; this file follows the rules and the ordinance
        What the mark and the tool must be able to do, which is asked for only as far as technically feasible; privacy of users of the tool
        From August 2 to September 29, 2026: the duty of the largest makers to offer their users a visible mark as well, the exception for films, television and streaming besides video games, and other rules on licenses. A lawsuit begun before September 30, 2026 ends if the act of that day no longer forbids the conduct (section 22757.4(c))
        Licenses: whoever licenses a system must tell the licensee about the act and, on learning that the licensee removed the marks, end the license or give notice within 72 hours; the licensee then has 96 hours to repair and report
        Sites that offer models for download (from January 1, 2027) and makers of cameras and recorders (from January 1, 2028); assistive technology until January 1, 2029
        Each day counts as one violation; two broken duties on one day are two violations, so the ceiling can be higher. AB 2013 names no penalty of its own; whether other laws, such as the Unfair Competition Law, enforce it is not covered
        The duty of the Transparency Act to offer a tool for checking is read as reaching only systems that make pictures, video or sound
        The Transparency Act speaks of whoever creates, codes or otherwise produces a system; only the act on training data names substantial changes. This file asks one question for both
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework and the reports must say (section 22757.12(a) and (c)); review at least once a year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The act does not say how it treats a company with no tie to California
        In an emergency two reports are due: to an authority that can act within 24 hours, and to the Office of Emergency Services. The act makes the 15 days subject to the 24 hours; this file gives the first deadline only
        Reports under a federal rule that the Office of Emergency Services designates may take the place of its own; no designation was found on December 27, 2026
        The bans on retaliation and on contracts that silence covered employees, and their civil actions (section 1107.1(a), (b) and (f))
        Rules that apply from the first employee: minimum wage, overtime, sick leave, wage statements, reimbursement and many more; federal lines (15, 20, 50 and 100 employees); the State's plant closing act at 75 persons on one site (the law cal_warn)
        The rule on criminal records does not cover jobs for which a law requires a check (section 12952(d)(4))
        How each rule counts employees: some count everywhere, some by site or by week, some for a part of the year. This file uses one number for all
        The yearly bill assumes that everybody is covered, works full time in the City and has no other health care; most companies already spend as much on insurance
        The City's paid parental leave and its tax rules; the emergency leave is due only while an emergency lasts, and not for every nonprofit
    """
    return Facts("sf_growing_company", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "weekly_persons": weekly_persons, "nonprofit": nonprofit, "city_hours_week": city_hours_week, "days_since_hire": days_since_hire, "month_1": month_1, "month_2": month_2, "month_3": month_3, "quarter_ends": quarter_ends, "manages": manages, "yearly_pay": yearly_pay, "on_medicare": on_medicare, "waived_care": waived_care, "care_spent": care_spent, "makes_genai": makes_genai, "system_users": system_users, "makes_media": makes_media, "only_games": only_games, "hidden_mark": hidden_mark, "free_tool": free_tool, "sites_users": sites_users, "shows_origin": shows_origin, "mark_days": mark_days, "released": released, "special_use": special_use, "data_page": data_page, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "ca_framework": ca_framework, "ca_report": ca_report, "ca_summary": ca_summary, "safety_staff": safety_staff, "ca_rights_notice": ca_rights_notice, "ca_channel": ca_channel, "ca_found_on": ca_found_on, "late_checks": late_checks, "leave_policy": leave_policy, "ranges_shown": ranges_shown, "care_program": care_program, "flex_policy": flex_policy, "pay_data": pay_data, "emergency_policy": emergency_policy, "requests_ready": requests_ready})


def sf_health_care(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    weekly_persons: Optional[Number] = None,
    nonprofit: Optional[YesNo] = None,
    city_hours_week: Optional[Number] = None,
    days_since_hire: Optional[Number] = None,
    month_1: Optional[Number] = None,
    month_2: Optional[Number] = None,
    month_3: Optional[Number] = None,
    quarter_ends: Optional[Date] = None,
    manages: Optional[YesNo] = None,
    yearly_pay: Optional[Money] = None,
    on_medicare: Optional[YesNo] = None,
    waived_care: Optional[YesNo] = None,
    care_spent: Optional[Money] = None,
) -> Facts:
    """Health Care Security Ordinance (San Francisco, California, United States).

    What people ask, and the names of the answers:
        How much must we spend on an employee's health care in San Francisco?  ->  care_due, care_rate, care_covered, spend_by
        Did we spend enough on health care?  ->  spend_on_care, care_missing, care_penalty
        What does it cost to grow from 99 to 100 people?  ->  full_house, care_rate

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param weekly_persons: How many people work for the company in an average week of the quarter? Count everybody everywhere: part-timers, temps, managers, owners who are paid for work, and people of companies in the same group.
    :param nonprofit: Is it a nonprofit corporation?
    :param city_hours_week: How many hours a week does this person work in San Francisco, on average over the part of the quarter in which they were employed? Work from their own home in the City and trips with stops there count; work from a home elsewhere and driving through do not. In hours.
    :param days_since_hire: How many calendar days had passed from the hire to the end of the quarter in question? Earlier time counts if they came back within a year. In days.
    :param month_1: For how many hours in San Francisco was this person paid in the first month of the quarter (full time on a salary: 40 a week; of vacation, holidays and sick leave the same share as of the work in the City)? Leave out all hours before the first day of the month that begins 90 days or more after the hire. In hours.
    :param month_2: For how many hours in San Francisco was this person paid in the second month of the quarter (count as for the first month; 0 if it lies before that day)? In hours.
    :param month_3: For how many hours in San Francisco was this person paid in the third month of the quarter (count as for the first month; 0 if it lies before that day)? In hours.
    :param quarter_ends: On what day does the quarter end (March 31, June 30, September 30 or December 31)?
    :param manages: Does this person make company policy at their own discretion; hire, discipline, assign or direct staff with independent judgment, not as routine; or handle labor relations policy in confidence? A title alone, or carrying out policy: no.
    :param yearly_pay: What is this person's yearly pay, commissions included, without overtime, gifts and bonuses that the employer is free to give (for part of a year: the pay for a whole year)?
    :param on_medicare: Is this person eligible for Medicare or TRICARE (enrolled or not)? Medi-Cal does not count.
    :param waived_care: Does this person get health care through another employer (their own second job, or as a spouse, domestic partner, child or dependent), and did they freely sign the City's own waiver form, which lasts one year and which they have not taken back? Insurance bought privately, Medi-Cal or a county program: no.
    :param care_spent: How much did the company spend on this person's health care for the quarter (its part of medical, dental and vision premiums, payments to a health savings account or to the City)? Leave out money that it can get back, the employee's part, extra wages or cash for declining, insurance that was offered and declined, workers' compensation, Medicare and other payments the law requires, and its own administration.

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The way to spend the money: insurance, the City Option, plans that pay benefits themselves; and the notice, record and yearly report duties with their own fines (section 21.4(e)(2))
        Trainees at nonprofits, employees under the Health Care Accountability Ordinance, telework outside the City, and tips and surcharges
        An average such as 99.5 persons: the ordinance calls 20 to 99 medium and 100 or more large, and says nothing about the space between; this file counts whole persons
        Cutting jobs to get below a size: the company must show that it was not done to escape the ordinance (section 21.4(c))
        Federal rules on health coverage, which apply on their own from 50 full-time employees
        An employer with one health plan for everybody may count the average spending under rule 5.8, so that a cheap premium for a young employee is not by itself a breach
        Money spent after its last day; the fine needs five more business days; the rates before 2019 and after 2027
        The notices of the City exempt managers who earn more than the figure, its rules (3.6.3) those at or above it; this file follows the rules and the ordinance
    """
    return Facts("sf_health_care", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "weekly_persons": weekly_persons, "nonprofit": nonprofit, "city_hours_week": city_hours_week, "days_since_hire": days_since_hire, "month_1": month_1, "month_2": month_2, "month_3": month_3, "quarter_ends": quarter_ends, "manages": manages, "yearly_pay": yearly_pay, "on_medicare": on_medicare, "waived_care": waived_care, "care_spent": care_spent})


def sf_minimum_wage(
    *,
    wage_day: Optional[Date] = None,
    few_employees: Optional[YesNo] = None,
    city_week: Optional[Number] = None,
    wage_hours: Optional[Number] = None,
    wage_paid: Optional[Money] = None,
    wage_good_faith: Optional[YesNo] = None,
    days_unpaid: Optional[Number] = None,
) -> Facts:
    """Minimum wage in San Francisco (San Francisco, California, United States).

    What people ask, and the names of the answers:
        What is the minimum wage in San Francisco?  ->  minimum
        I was paid too little: what can I get?  ->  wage_short, wage_double, wage_fine, wage_total
        Are we paying enough?  ->  pay_minimum, minimum

    Leave out what is not known; never guess.

    :param wage_day: On what day was the work done? The City's rate changes every July 1 and the State's every January 1: ask separately for work before and after such a day.
    :param few_employees: If the work was done before 2023: did the employer have 25 or fewer employees then? (The State's minimum wage was lower for them until the end of 2022.)
    :param city_week: How many hours did this person work in San Francisco in that week, at home in the City included (two hours are enough for the City's rate)? In hours.
    :param wage_hours: How many hours of work is it about (all hours paid at this rate too low; parts such as 7.5 are fine)? If the person worked two hours or more in San Francisco in that week, count only the hours in the City: hours elsewhere do not get the City's rate. In hours.
    :param wage_paid: How much was paid per hour? Leave out tips and overtime premiums; for a salary or a day rate, divide the pay by the hours really worked.
    :param wage_good_faith: Did the employer act in good faith, and did it have reasonable grounds to believe that it paid enough? Both are needed.
    :param days_unpaid: For how many calendar days were these wages overdue: from the day after the payday to the day before they were paid in full (or to today, if they still are not)? In days.

    Not covered:
        Until the City moved it into the Labor and Employment Code the ordinance stood in chapter 12R of the Administrative Code; the wording quoted here is that of today. How long one can go back for unpaid wages is not worked out here
        Rates after June 30, 2027 in the City and after December 31, 2027 in the State, which are not announced yet
        Higher minimum wages for fast food, health care, some farm work and city contracts; the lower rate for government supported employees; learners; outside sales and family members
        Work with less than two hours in the City in a week falls under the State's rate, or the rate of the other city where it is done
        Interest, civil penalties to the State (section 1197.1) and the City's fines of $500 and $1,000; with good reasons the court may still award some damages; this file then counts none
        The $50 a day of section 1.7(c)(2) is adjusted for inflation every year; the present amount is not in this library
        Double damages for pay between the State's and the City's rate rest on section 1197.1(a), which names local law; section 1194.2(a) names only orders and statutes
        A union contract can waive the City's rate (section 1.8)
    """
    return Facts("sf_minimum_wage", {"wage_day": wage_day, "few_employees": few_employees, "city_week": city_week, "wage_hours": wage_hours, "wage_paid": wage_paid, "wage_good_faith": wage_good_faith, "days_unpaid": days_unpaid})


def sf_parental_leave(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    bonding: Optional[YesNo] = None,
    tenure: Optional[Number] = None,
    leave_starts: Optional[Date] = None,
    week_in_city: Optional[Number] = None,
    week_in_all: Optional[Number] = None,
    weekly_pay: Optional[Money] = None,
    state_benefit: Optional[Money] = None,
    state_maximum: Optional[Money] = None,
    own_policy: Optional[YesNo] = None,
    agreed: Optional[YesNo] = None,
    topped_up: Optional[Money] = None,
    quits_after: Optional[Number] = None,
) -> Facts:
    """Paid parental leave in San Francisco (San Francisco, California, United States).

    What people ask, and the names of the answers:
        How much of my pay do I get during parental leave in San Francisco?  ->  top_up, top_up_due, pay_cap, top_up_eight_weeks, published_maximum
        Must we top up parental leave?  ->  add_pay, top_up_due, needed_tenure
        Do I have to pay it back if I quit?  ->  repay

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param bonding: Does the State pay this person paid family leave to bond with a new child (birth, adoption or foster placement, within the first year)? Benefits for disability from pregnancy or for care of a sick relative: no.
    :param tenure: How many calendar days lie between the first day of work for this employer and the first day of the leave (not only the days worked)? In days.
    :param leave_starts: On what day does the leave start: the first day for which the State pays family leave for the child (after a birth, the time off for disability comes before it and does not count)?
    :param week_in_city: How many hours a week does this person work in San Francisco (if it varies: the average of the last three months before the leave, without weeks on leave)? In hours.
    :param week_in_all: How many hours a week does this person work for the employer in all (averaged in the same way)? In hours.
    :param weekly_pay: What is this person's normal gross pay for one week (if it varies: the average of the last three months before the leave, without weeks on leave)?
    :param state_benefit: How much does the State itself pay this person a week for the leave (see the Notice of Computation; not what the employer adds)?
    :param state_maximum: What is the State's maximum weekly benefit for the year in which the leave starts? 2023 and 2024: $1,620; 2025: $1,681; 2026: $1,765; 2027: $1,848.
    :param own_policy: Does the employer's own policy already give fully paid parental leave for at least as many weeks as the State pays?
    :param agreed: Did this person sign the City's form (it lets the employer use up to two weeks of vacation, and asks for repayment if they quit within 90 days after the leave)?
    :param topped_up: How much does the employer add each week during the leave?
    :param quits_after: How many days after the end of the leave does this person quit? In days.

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The rate that the State uses at its maximum benefit is built in: 70 percent, 60 percent for a leave that starts before 2025. A lower earner at the higher rate never reaches the maximum. The ordinance names no rounding; for 2025 to 2027 this file takes the cap that the City's office publishes, which is the result of the division rounded up to the next dollar
        The State had not published its maximum for 2027 when this file was written; $1,848 is the maximum of workers' compensation for 2027 ($1,847.93) rounded up to the next dollar, as section 2655(f)(2) says
        Several employers, wages that go up and down, a State benefit based on a past job, and voluntary plans
        An employer that cuts pay or dismisses within 90 days after hearing of the leave is presumed to do so to avoid paying (section 14.4(b)(1)(C) and (4)); the obligation goes on if the employer dismisses during the leave
        How long the State pays (eight weeks at most in twelve months), leave from work itself under the Family Rights Act, and pregnancy disability
        A leave that starts before the end of the 180-day rule and goes on after it: this file looks at the first day of the leave
        The employer may use up to two weeks of the employee's saved vacation for this pay (section 14.4(b)(5)); the employee must hand over the State's notice of the benefit or let the State share it (section 14.4(c))
        A waiver by a union contract (section 14.9); the penalty of three times the pay withheld or $250 (section 14.8)
    """
    return Facts("sf_parental_leave", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "bonding": bonding, "tenure": tenure, "leave_starts": leave_starts, "week_in_city": week_in_city, "week_in_all": week_in_all, "weekly_pay": weekly_pay, "state_benefit": state_benefit, "state_maximum": state_maximum, "own_policy": own_policy, "agreed": agreed, "topped_up": topped_up, "quits_after": quits_after})


def sf_schedules(
    *,
    stores: Optional[Number] = None,
    standard_look: Optional[YesNo] = None,
    city_staff: Optional[Number] = None,
    shift_event: Optional[Literal["nothing", "moved, cancelled or added", "on call and not called in"]] = None,
    shift_notice: Optional[Number] = None,
    shift_length: Optional[Number] = None,
    shift_excuse: Optional[YesNo] = None,
    shift_rate: Optional[Money] = None,
    shift_paid: Optional[Money] = None,
) -> Facts:
    """Schedules in chain stores (San Francisco, California, United States).

    What people ask, and the names of the answers:
        My shift was cancelled this morning: what am I owed?  ->  extra_pay, extra_hours
        Do the city's rules on schedules apply to our store?  ->  chain
        Did we pay enough for the change?  ->  pay_change, extra_short

    Leave out what is not known; never guess.

    :param stores: How many retail stores does the chain have worldwide, this one included (restaurants and bars count)?
    :param standard_look: Does the store share at least two standard features with the others (goods, storefront, decor and colors, uniforms, signs, name or trademark), so that the Planning Code calls it formula retail?
    :param city_staff: How many people work for this employer in its stores of that name in San Francisco, part-timers and temps included (not only in this store, and not those of other owners)?
    :param shift_event: What happened to the shift: did the employer move it, cancel it or add it, or was the person on call and in the end not called in? (On call and called in, or a change that the person asked for: nothing. On call and told at some time that nobody is needed: on call and not called in, with the hours of notice.)
    :param shift_notice: How many hours before the start of the shift was the person told of the change, or told that the on-call shift is off (seven days are 168 hours; on call and told nothing: 0)? In hours.
    :param shift_length: How long was the shift, as it was planned? In hours.
    :param shift_excuse: Was the reason one of these: a threat to staff or property, or advice of the authorities; a failure of power, water, gas or sewers; a natural disaster or another cause outside the employer's control that stopped the work; a colleague on that shift who was ill, on vacation or off on less than seven days' notice, came late or not at all, or was fired, sent home or told to stay home as discipline; mandatory overtime; a swap between two employees, or a wish of the employee? Few customers, little work, a late delivery or no reason: no.
    :param shift_rate: What is the person's regular hourly pay?
    :param shift_paid: How much extra was paid for the change, apart from the pay for hours really worked?

    Not covered:
        What makes a store formula retail under the Planning Code (section 303.1); here it is a fact
        The estimate of hours at the hire, two weeks' notice of schedules, equal treatment of part-timers, the offer of extra hours to part-timers first (72 hours to accept), and the 90 days of kept jobs when a chain store is sold
        Janitors and guards of contractors at chain stores; notices, records, fines and lawsuits; union contracts
        Nonprofit corporations are not employers under Article 42 (section 42.3)
    """
    return Facts("sf_schedules", {"stores": stores, "standard_look": standard_look, "city_staff": city_staff, "shift_event": shift_event, "shift_notice": shift_notice, "shift_length": shift_length, "shift_excuse": shift_excuse, "shift_rate": shift_rate, "shift_paid": shift_paid})


def sf_sick_leave(
    *,
    city_worked: Optional[Number] = None,
    state_worked: Optional[Number] = None,
    state_days: Optional[Number] = None,
    sick_taken: Optional[Number] = None,
    sick_taken_year: Optional[Number] = None,
    fewer_than_ten: Optional[YesNo] = None,
    employed_for: Optional[Number] = None,
    sick_hired: Optional[Date] = None,
    sick_asked: Optional[Number] = None,
    sick_given: Optional[Number] = None,
    sick_rate: Optional[Money] = None,
    sick_waived: Optional[YesNo] = None,
) -> Facts:
    """Paid sick leave in San Francisco (San Francisco, California, United States).

    What people ask, and the names of the answers:
        How much paid sick leave do I have in San Francisco?  ->  usable, city_balance, state_balance
        From when can a new employee take paid sick leave?  ->  usable_from
        My employer says I used my 40 hours for the year: may it refuse more?  ->  pay_sick, usable
        My sick leave was not paid: what can I get?  ->  sick_penalty, sick_withheld

    Leave out what is not known; never guess.

    :param city_worked: How many full hours has this person worked in San Francisco for this employer since being hired (or since the balance was last zero)? Overtime counts, time off does not. Somebody exempt from overtime: 40 a week, or their normal week if it is shorter. Rehired within a year: count from the first hire.
    :param state_worked: How many full hours has this person worked in California for this employer since then, San Francisco included (counted in the same way)?
    :param state_days: On how many days did this person work in California for this employer within a year from the start? In days.
    :param sick_taken: How many hours of paid sick leave has this person taken since then, in earlier years too?
    :param sick_taken_year: How many of those hours were taken in the current year (the employer's year for sick leave: calendar year or year of employment)?
    :param fewer_than_ten: Do fewer than ten people work for the employer in a week, part-timers and temps included, wherever they are?
    :param employed_for: Which calendar day of the employment is it, weekends and days off included (the first day is 1)? In days.
    :param sick_hired: On what day did this person start to work for the employer?
    :param sick_asked: How many hours of paid sick leave does the person want to take now for an allowed reason: their own illness, injury, check-up or treatment; the same for a child, parent (also of the spouse or partner), guardian or ward, spouse, domestic partner, sibling, grandparent, grandchild or a person named for this; domestic violence, sexual assault or stalking; donating an organ or bone marrow? For a holiday or an errand: 0.
    :param sick_given: How many of those hours does the employer pay?
    :param sick_rate: What is the pay for one hour of sick leave (the regular rate of that week, or total wages without overtime premiums divided by the hours of the last 90 days; for staff exempt from overtime: as for other paid leave)? Never less than the minimum wage.
    :param sick_waived: Is there a union contract that expressly waives San Francisco's sick leave rules?

    Not covered:
        Notice to the employer, doctor's notes, and the smallest unit (one hour in the City, two hours in the State)
        Employers that give the whole amount at the start of the year or that have a general paid time off policy; they need not count hours
        The balance is exact as long as it never stood at the cap before the last leave was taken; after that it can only be lower
        The state remedies of section 248.5, the City's $50 a day for other harm, interest, retaliation (presumed within 90 days in the City), and union contracts under section 245.5
        The leave for public health emergencies in companies of 100 people or more (Article 13)
        The State counts 40 hours or five days, and 80 hours or ten days, whichever is more for the person: whoever works ten hours a day may have 50 hours a year; the State's 40 hours are a limit only if the employer sets it
        The time before January 1, 2024, when the State let an employer limit the use to 24 hours or three days a year and the balance to 48 hours or six days
        Other purposes that the State's section 246.5 takes over from Government Code section 12945.8, on leave for victims and for court
        In a lawsuit the City's law allows $50 for each hour withheld (section 11.8(c))
    """
    return Facts("sf_sick_leave", {"city_worked": city_worked, "state_worked": state_worked, "state_days": state_days, "sick_taken": sick_taken, "sick_taken_year": sick_taken_year, "fewer_than_ten": fewer_than_ten, "employed_for": employed_for, "sick_hired": sick_hired, "sick_asked": sick_asked, "sick_given": sick_given, "sick_rate": sick_rate, "sick_waived": sick_waived})


def employee_status(
    *,
    control: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    investment: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    opportunity: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    skill: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
    permanency: Optional[Literal["typical of a contractor", "neutral", "typical of an employee"]] = None,
) -> Facts:
    """Employee or independent contractor (Fifth Circuit, United States).

    What people ask, and the names of the answers:
        Am I an employee or a contractor?  ->  employee
        Can we treat this worker as a contractor?  ->  employee

    Leave out what is not known; never guess.

    :param control: Who controls the work: does it point to an employee (the company decides how, when and for what pay) or to a contractor (the worker runs a meaningful part of the business alone)? (Neutral: the facts point both ways, or do not show it.)
    :param investment: Who invested more in the work: the company (employee) or the worker, at a comparable scale (contractor)? Compare what this one worker put in (tools, vehicle, helpers) with what the company put in. (Neutral: about even, or not known.)
    :param opportunity: Who decides whether the worker makes a profit or a loss: the company, by setting pay, hours and customers (employee), or the worker, by their own bids, costs and management (contractor)? (Neutral: the facts point both ways, or do not show it.)
    :param skill: Does the work need special skill and initiative in running a business (contractor), or not (employee)? (Neutral: a skilled trade, but little initiative of the worker's own.)
    :param permanency: Is the relationship long, steady and exclusive (employee) or by the project and for several clients (contractor)? Look at how long it lasted and whether the worker in fact worked for others. (Neutral: the facts point both ways, or do not show it.)

    Not covered:
        Cases in which the court did not say which way each factor pointed (Robicheaux, McLaughlin, Carrell, Cromwell, Thibault) are not used as bounds
        Other tests: the Department of Labor's rules, state law such as California's ABC test, and tax law
        The weight a court gave to a factor: several of these courts gave the investments little weight
        Other laws: this is the test under the Fair Labor Standards Act, not for taxes, unemployment insurance or state law
        Facts beyond the five factors: the court calls them neither exhaustive nor mechanical, so a court can still see it differently
    """
    return Facts("employee_status", {"control": control, "investment": investment, "opportunity": opportunity, "skill": skill, "permanency": permanency})


def de_takeover(
    *,
    listed: Optional[YesNo] = None,
    record_holders: Optional[Number] = None,
    caused_by_holder: Optional[YesNo] = None,
    opted_out: Optional[YesNo] = None,
    opted_in: Optional[YesNo] = None,
    share: Optional[Number] = None,
    crossed_on: Optional[Date] = None,
    lifted: Optional[YesNo] = None,
    accident: Optional[YesNo] = None,
    board_before: Optional[YesNo] = None,
    share_at_close: Optional[Number] = None,
    kind: Optional[Literal["a merger with the holder", "a sale of at least ten percent of the assets to the holder", "new shares, loans or other benefits for the holder", "a deal in which the holder is treated like everybody else"]] = None,
    deal_on: Optional[Date] = None,
    board_now: Optional[YesNo] = None,
    at_meeting: Optional[YesNo] = None,
    votes_for: Optional[Number] = None,
    votes_others: Optional[Number] = None,
    shares_held: Optional[Number] = None,
    shares_voting: Optional[Number] = None,
) -> Facts:
    """Deals with a large stockholder: section 203 (Delaware).

    What people ask, and the names of the answers:
        Can the company merge with a holder who owns 15 percent?  ->  stay_apart, applies, interested
        How many more shares can a holder buy before the rule applies to it?  ->  shares_free_to_buy
        When is the holder free to propose a merger?  ->  free_on
        How many votes of the other holders does the deal need, if nobody wants to wait?  ->  votes_needed, two_thirds
        Does this rule matter for a private startup?  ->  applies

    Leave out what is not known; never guess.

    :param listed: Is any voting stock of the company listed on a national securities exchange?
    :param record_holders: How many holders of record does the voting stock have? (shares held through brokers count by the names in the company's stock ledger, not by the customers behind them)
    :param caused_by_holder: Did the company stop being listed, or fall to 2,000 holders or fewer, through steps of the large stockholder itself?
    :param opted_out: Does the original certificate of incorporation say that section 203 does not apply (or have the stockholders later voted so, and has that taken effect)?
    :param opted_in: Does the certificate of incorporation expressly choose to be governed by section 203?
    :param share: What percentage of the voting stock does the holder own, with affiliates and associates, and counting stock that it has a right to buy or an agreement to vote? In percent.
    :param crossed_on: On which date did the holder first own 15 percent or more through a purchase of its own? (If a step of the company alone lifted it over 15 percent, such as a buyback, that day does not count: give the first day after it on which the holder bought more shares, however few.)
    :param lifted: Is the holder over 15 percent only because of what the company did alone, such as a buyback, and has it bought no share since? (One more share bought: no.)
    :param accident: Did the holder pass 15 percent inadvertently and sell enough shares as soon as practicable?
    :param board_before: Before the holder reached 15 percent, had the board approved the deal, or the purchase that brought the holder there?
    :param share_at_close: When the purchase that took the holder over 15 percent was complete: what percentage of the voting stock did it own (leave out stock of directors who are officers, and of some employee plans)? In percent.
    :param kind: What does the company, or a subsidiary that it owns by majority, do with the holder? (the ten percent are measured against the market value of all assets of the group or of all outstanding stock; either is enough)
    :param deal_on: On which date does the deal happen?
    :param board_now: Has the board approved the deal at or after that time?
    :param at_meeting: Did the stockholders vote at a meeting (written consents do not count)?
    :param votes_for: How many votes of the other stockholders were cast for the deal? (leave out all shares of the holder)
    :param votes_others: How many votes do all the other stockholders have together, whether they voted or not?
    :param shares_held: How many votes does the holder own now, with affiliates and associates, and with stock that it has a right to buy or an agreement to vote?
    :param shares_voting: How many votes does all outstanding voting stock have together?

    Not covered:
        Holders close to the company who fell below 15 percent within the last three years, who can still count
        Who counts as the owner of stock and as an affiliate or associate, and holders who were large before the rule applied to the company
        Competing deals that the old directors do not oppose (section 203(b)(6)), and when a later choice to leave the rule takes effect, which can be 12 months
        The duties of directors in a sale, poison pills, the vote that every merger needs, and appraisal rights
        Two thirds is written in the statute as 66 2/3 percent; this file counts it exactly
    """
    return Facts("de_takeover", {"listed": listed, "record_holders": record_holders, "caused_by_holder": caused_by_holder, "opted_out": opted_out, "opted_in": opted_in, "share": share, "crossed_on": crossed_on, "lifted": lifted, "accident": accident, "board_before": board_before, "share_at_close": share_at_close, "kind": kind, "deal_on": deal_on, "board_now": board_now, "at_meeting": at_meeting, "votes_for": votes_for, "votes_others": votes_others, "shares_held": shares_held, "shares_voting": shares_voting})


def de_charter_vote(
    *,
    change: Optional[Literal["more or fewer authorized shares of a class", "another par value for the shares of a class", "powers or rights of a class change to its disadvantage", "a new name only", "a split of the shares", "something else"]] = None,
    one_class: Optional[YesNo] = None,
    in_step: Optional[YesNo] = None,
    board_resolved: Optional[YesNo] = None,
    all_votes: Optional[Number] = None,
    yes_votes: Optional[Number] = None,
    class_votes: Optional[Number] = None,
    class_yes: Optional[Number] = None,
    charter_waives: Optional[YesNo] = None,
    extra_vote: Optional[YesNo] = None,
    extra_given: Optional[YesNo] = None,
) -> Facts:
    """Changing the certificate of incorporation: who has to vote (Delaware).

    What people ask, and the names of the answers:
        Can we increase the option pool without asking the common holders?  ->  adopted, class_vote
        Which votes does this amendment need?  ->  vote_needed, class_vote
        How many votes are still missing?  ->  votes_missing, class_votes_missing
        Has the amendment passed?  ->  adopted, all_ok, class_ok

    Leave out what is not known; never guess.

    :param change: What does the amendment change? (a split of the shares turns each share into more shares; the other way round is something else) (for more than one change, ask about each)
    :param one_class: Is only one class of stock outstanding, without any series (common stock only, no preferred)?
    :param in_step: If the shares are split: do the authorized shares grow at most in proportion to the split?
    :param board_resolved: Has the board adopted a resolution that sets out the amendment and declares it advisable?
    :param all_votes: How many votes do all outstanding shares have that may vote (common and preferred together, as converted)?
    :param yes_votes: How many of them were given for the amendment? (shares that abstained or did not vote stay in the number of all votes, and so work against it)
    :param class_votes: How many votes does the affected class have (for more common stock: all common stock)?
    :param class_yes: How many of these were for the amendment?
    :param charter_waives: Does the certificate say that the number of authorized shares of this class can be changed by the holders of a majority of all stock, irrespective of section 242(b)(2)?
    :param extra_vote: Does the certificate ask for another vote on this, such as that of the preferred stock?
    :param extra_given: Was that further vote given?

    Not covered:
        That the number of authorized shares can never go below the number of shares outstanding
        The easier vote for listed companies on the number of shares and on reverse splits (section 242(d)(2))
        Votes of single series of preferred stock when only that series is affected, and the protective provisions in the charter, which this file only asks about
        Whether the vote was taken in the right way: notice and record date, or written consents (see de_consent)
        Changes before the company has received any payment for stock (section 241), and restated certificates (section 245)
        Splits that leave the number of authorized shares and the par value as they are, for which the class has no vote of its own; here a split raises the number of authorized shares
    """
    return Facts("de_charter_vote", {"change": change, "one_class": one_class, "in_step": in_step, "board_resolved": board_resolved, "all_votes": all_votes, "yes_votes": yes_votes, "class_votes": class_votes, "class_yes": class_yes, "charter_waives": charter_waives, "extra_vote": extra_vote, "extra_given": extra_given})


def de_equity_grant(
    *,
    thing: Optional[Literal["an option or a warrant", "shares"]] = None,
    approved_by: Optional[Literal["the board", "a person or committee to whom the board gave this power", "nobody yet: it is only in an offer letter or an email"]] = None,
    at_meeting: Optional[YesNo] = None,
    all_signed: Optional[YesNo] = None,
    names_terms: Optional[YesNo] = None,
    cap_fixed: Optional[YesNo] = None,
    within_cap: Optional[YesNo] = None,
    to_self: Optional[YesNo] = None,
    price: Optional[Number] = None,
    par: Optional[Number] = None,
    shares_granted: Optional[Number] = None,
    shares_free: Optional[Number] = None,
) -> Facts:
    """Is the stock or the option validly granted? (Delaware).

    What people ask, and the names of the answers:
        My offer letter promises options. Do I have them?  ->  valid, approved
        Can our chief executive grant options?  ->  approved
        Are there enough shares, and how many more do we have to authorize?  ->  shares_enough, shares_short
        Is this grant valid?  ->  valid, board_acted, price_enough, shares_enough

    Leave out what is not known; never guess.

    :param thing: What is granted: an option (or warrant), or shares?
    :param approved_by: Who approved this grant?
    :param at_meeting: Did the board decide at a meeting where a quorum was present and a majority voted for it?
    :param all_signed: If there was no meeting: has every director in office consented in writing or electronically, also one who gets the grant or who is away?
    :param names_terms: Does the board's resolution set the number, the time and the price (or a clear formula for them)?
    :param cap_fixed: If the board gave the power to somebody: does its resolution fix the maximum number of shares, the period, and the minimum price?
    :param within_cap: Is this grant within those limits?
    :param to_self: Does the person to whom the board gave the power receive this grant?
    :param price: What does the recipient pay for each share, in hundredths of a cent? (1 means $0.0001; for an option: the exercise price; for shares given for property or work: what the board took that to be worth per share, not 0)
    :param par: What is the par value of a share, in hundredths of a cent? (1 means $0.0001; 0 if there is no par value)
    :param shares_granted: How many shares does the grant cover (for several grants at once: all together)?
    :param shares_free: How many authorized shares of that class are neither issued nor reserved for others? (Reserved are: options already granted, SAFEs and notes, warrants, and the common stock into which preferred stock converts. The unused rest of the option pool counts as free for a grant from the pool.)

    Not covered:
        Options on more shares than the certificate allows: no section here makes such a grant invalid, but the shares cannot be issued at the exercise until the certificate is changed
        The date of the grant for tax, on which the price has to be at least the value of a share: see option_price and iso
        What an offer letter still gives: a claim for breach of contract, which is worth less than the option
        Limits in the certificate of incorporation, the option plan and investor agreements, and the vote of stockholders on a plan that incentive stock options need
        Repairing a grant that was not valid (8 Del. C. §§ 204 and 205), and stock paid later or in part
        Securities law: see team_equity for the exemption that the grant needs
    """
    return Facts("de_equity_grant", {"thing": thing, "approved_by": approved_by, "at_meeting": at_meeting, "all_signed": all_signed, "names_terms": names_terms, "cap_fixed": cap_fixed, "within_cap": within_cap, "to_self": to_self, "price": price, "par": par, "shares_granted": shares_granted, "shares_free": shares_free})


def de_franchise_tax(
    *,
    authorized: Optional[Number] = None,
    issued: Optional[Number] = None,
    assets: Optional[Money] = None,
    par_total: Optional[Money] = None,
    second_shares: Optional[Number] = None,
    second_par: Optional[Money] = None,
    gives_figures: Optional[YesNo] = None,
    large_filer: Optional[YesNo] = None,
    report_late: Optional[YesNo] = None,
    months_late: Optional[Number] = None,
    millions: Optional[Number] = None,
    days_in_force: Optional[Number] = None,
    leap_year: Optional[YesNo] = None,
    tax_before: Optional[Money] = None,
) -> Facts:
    """The yearly franchise tax of a Delaware corporation (Delaware).

    What people ask, and the names of the answers:
        Delaware sent us a bill for $85,165. Is that right?  ->  tax, saved, shares_tax, capital_tax
        What do we owe if we are late?  ->  owed, late_fee, interest, void
        Do we have to pay during the year?  ->  in_parts, june_part, autumn_part, march_part
        What do we pay with the annual report?  ->  bill, tax, report_fee
        The authorized shares changed during the year, or the company is new. What do we owe?  ->  period_tax

    Leave out what is not known; never guess.

    :param authorized: How many shares does the certificate of incorporation authorize, all classes together, common and preferred? (If the number changed during the year, or the company was formed in it, ask for each period by itself with the figures of that period, and add up the tax for the period.)
    :param issued: How many shares has the company issued (all classes, unvested founder stock and treasury shares included, not counting options and SAFEs)?
    :param assets: What were the total assets on Schedule L of Form 1120 for the fiscal year that ended in the tax year (cash included, after depreciation, without taking off debts)?
    :param par_total: What is the par value per share times the number of authorized shares? (10,000,000 shares of $0.0001 make $1,000. If common and preferred stock have different par values: only the common stock here, and the preferred stock in second_shares and second_par.)
    :param second_shares: How many of the authorized shares belong to a second class with another par value per share, such as preferred stock? (0 if all shares have the same par value)
    :param second_par: What is the par value per share of that second class times its authorized shares? ($0 without such a class)
    :param gives_figures: Does the annual report state the number of issued shares and the total gross assets? (a report filed or corrected later can still give them)
    :param large_filer: On December 1 of the tax year, was a class of the company's stock listed on a national stock exchange, and did its latest annual report to the SEC (or a similar foreign agency) show revenue or assets of at least $750,000,000, and the other of at least $250,000,000?
    :param report_late: Was the complete annual report filed after March 1, or not at all?
    :param months_late: How many months, counting each part of a month as a whole one, has the tax been unpaid after March 1? (Paid by March 1: 0. Paid on March 2 or April 1: 1. Paid on April 2: 2.)
    :param millions: Give the issued shares, the total assets and the par value instead, and leave this out: it follows from them. (It is the total assets divided by the issued shares, or the par value if that is higher, times the authorized shares, class by class, in millions, rounded up.)
    :param days_in_force: Only if the company was formed or changed its authorized shares during the tax year: on how many days of that year were these figures in force, the first and the last day counted? (If the tax for the period comes out as a range: ask for the franchise tax of the year first, then give it as tax together with these days.)
    :param leap_year: Is the tax year a leap year (2024 and 2028 are)?
    :param tax_before: How much was the franchise tax for the year before the current one? (The parts that are paid during the current year are worked out from it.)

    Not covered:
        An annual report that is not filed for a year, which makes the charter void too
        Shares without par value, and more than two classes with different par values
        The half rate for a company that did no business; how the lowest amounts of $175 and $400 are applied to a part of a year (this file takes the part of the whole tax)
        The tax of a limited liability company or a limited partnership, which is one fixed amount a year and not this tax
        Assets that change the result: the shares are taken as issued on the date to which the assets belong
        How the first $1,000,000 is counted: the statute speaks of $400 for each million above it, and this file follows the calculation that the Division publishes, which charges every million
        Tax in other States: a startup that works in California owes that State at least its minimum franchise tax too
    """
    return Facts("de_franchise_tax", {"authorized": authorized, "issued": issued, "assets": assets, "par_total": par_total, "second_shares": second_shares, "second_par": second_par, "gives_figures": gives_figures, "large_filer": large_filer, "report_late": report_late, "months_late": months_late, "millions": millions, "days_in_force": days_in_force, "leap_year": leap_year, "tax_before": tax_before})


def de_inspection(
    *,
    who: Optional[Literal["a holder of record", "a person whose shares a broker or a voting trust holds", "a holder of options, a SAFE or a note only", "a director"]] = None,
    proof_attached: Optional[YesNo] = None,
    written_oath: Optional[YesNo] = None,
    to_right_place: Optional[YesNo] = None,
    good_purpose: Optional[YesNo] = None,
    particular: Optional[YesNo] = None,
    related: Optional[YesNo] = None,
    wanted: Optional[Literal["the stock ledger or the list of stockholders", "the charter, the bylaws, and minutes, materials and decisions of the board", "yearly financial statements, minutes of stockholders and letters to all stockholders", "a stockholder agreement under section 122(18), or the independence questionnaires of directors and officers", "emails, messages, contracts and other records"]] = None,
    age: Optional[Number] = None,
    missing: Optional[YesNo] = None,
    compelling: Optional[YesNo] = None,
    answer: Optional[Literal["it lets the person see the records", "it refuses", "it has not answered"]] = None,
    business_days: Optional[Number] = None,
    demanded_on: Optional[Date] = None,
) -> Facts:
    """The right of a stockholder to see books and records (Delaware).

    What people ask, and the names of the answers:
        I own shares in a startup. Can I see its financials?  ->  may_see, on_the_list
        They do not answer. When can I go to court?  ->  may_sue
        Until when does the company have time to answer?  ->  reply_by
        Can I get emails and Slack messages?  ->  court_may_add, may_see
        Who has to prove what?  ->  company_must_prove

    Leave out what is not known; never guess.

    :param who: Who asks: a stockholder of record, the owner of shares that a broker or a voting trust holds, somebody without shares (only options, a SAFE or a note, or shares already sold), or a director? A director who also holds shares is a director only when asking for the work on the board.
    :param proof_attached: If the shares are held through a broker or a trust: does the demand include documents that prove the ownership?
    :param written_oath: Is the demand in writing, does the person affirm it under penalty of perjury, and, if a lawyer or another agent makes it, is a power of attorney or the like attached?
    :param to_right_place: Was it sent to the company's registered office in Delaware or its principal place of business?
    :param good_purpose: Is the purpose reasonably related to the person's interest as a stockholder, such as to value the shares or to look into a wrong that there is a credible basis to suspect? (for a director: to the work as a director)
    :param particular: Does the demand describe the purpose and the records with reasonable particularity?
    :param related: Are the records specifically related to that purpose?
    :param wanted: What does the person want to see? The cap table is the stock ledger; materials of the board count only if they were given to it for a decision; monthly or quarterly figures, budgets, forecasts and tax returns are other records. If several kinds are wanted, ask about each by itself.
    :param age: How many years old are these records, counted back from the demand? (this matters only for yearly financial statements, minutes and consents of stockholders, and letters to them; minutes and materials of the board have no limit of time) In years.
    :param missing: Does the company lack any of these: minutes and consents of stockholders of the last 3 years, minutes and records of decisions of the board and its committees, or yearly financial statements of the last 3 years (in a listed company also the independence questionnaires)?
    :param compelling: Has the person shown a compelling need for exactly these records, and proved by clear and convincing evidence that they are necessary and essential?
    :param answer: What has the company answered? (if it gives only a part, it refuses the rest)
    :param business_days: How many business days have passed since the demand was made? (the day of the demand, weekends and holidays do not count)
    :param demanded_on: On what day did the demand reach the company?

    Not covered:
        That substitute records are ordered only as far as they are necessary and essential
        What a proper purpose is and how much a holder must show to suspect a wrong: the courts decide this case by case
        Agreements in which holders of stock or options gave up this right, which many option plans contain, and information rights of investors by contract
        Records of subsidiaries, limits on confidentiality and use, and who pays
        Older demands and cases, to which the text from before the change of 2025 applies (85 Del. Laws, c. 6, § 3)
        The right of employees of a California company to information under California law
    """
    return Facts("de_inspection", {"who": who, "proof_attached": proof_attached, "written_oath": written_oath, "to_right_place": to_right_place, "good_purpose": good_purpose, "particular": particular, "related": related, "wanted": wanted, "age": age, "missing": missing, "compelling": compelling, "answer": answer, "business_days": business_days, "demanded_on": demanded_on})


def de_insider_deal(
    *,
    insider: Optional[Literal["a director or an officer, or a business of theirs", "a large stockholder", "nobody from inside the company"]] = None,
    votes_held: Optional[Number] = None,
    votes_all: Optional[Number] = None,
    names_board: Optional[YesNo] = None,
    runs_company: Optional[YesNo] = None,
    going_private: Optional[YesNo] = None,
    disclosed: Optional[YesNo] = None,
    careful: Optional[YesNo] = None,
    most_disinterested: Optional[YesNo] = None,
    clean_majority: Optional[YesNo] = None,
    committee: Optional[YesNo] = None,
    committee_size: Optional[Number] = None,
    committee_all_clean: Optional[YesNo] = None,
    committee_power: Optional[YesNo] = None,
    holders_yes: Optional[YesNo] = None,
    holders_informed: Optional[YesNo] = None,
    conditioned: Optional[YesNo] = None,
    fair: Optional[YesNo] = None,
) -> Facts:
    """Deals of a company with its own insiders: section 144 (Delaware).

    What people ask, and the names of the answers:
        Our investor on the board also lends us the bridge. How do we approve it?  ->  safe, by_directors, by_holders
        Is our founder a controlling stockholder?  ->  controls
        What does a buyout by the largest holder need?  ->  safe

    Leave out what is not known; never guess.

    :param insider: Who is on the other side of the deal, or gets a benefit from it that the others do not get? A company or fund in which a director or officer is a director, officer, partner, manager or owner, or has another financial interest, counts as theirs; holders who act together by agreement count as one large stockholder. If a director or officer also holds much stock, choose the large stockholder only if they have control (a majority of the votes, the right to name most of the board, or a third of the votes and the power to run the company); otherwise choose the director.
    :param votes_held: How many votes does that stockholder hold, with affiliates and associates (or with the others with whom it acts by agreement)?
    :param votes_all: How many votes are there in all in the election of directors?
    :param names_board: Does the holder have a right, by contract or otherwise, to have a majority of the board elected at its choice?
    :param runs_company: Does the holder also have the power to run the business, for example as chief executive, so that it is as strong as a holder of a majority?
    :param going_private: Will all or substantially all of the shares of the other stockholders be bought, cancelled or converted? (for a company that is listed or reports to the SEC: is it a going-private transaction under Rule 13e-3?)
    :param disclosed: Were the material facts about the deal and the interest of the insider, their part in starting and negotiating it included, disclosed to or already known by all members of the board or committee that decided?
    :param careful: Did they decide in good faith and without gross negligence?
    :param most_disinterested: Are at least half of all directors disinterested: not a party, no material interest, and no material relationship (family, money, work) with somebody who has one? That the insider nominated or elected a director is not enough to make them interested.
    :param clean_majority: Did a majority of all disinterested directors on the board (or on the committee) vote for the deal? (those who were absent count in the total)
    :param committee: Did a committee of the board decide?
    :param committee_size: How many members does the committee have, each of whom the board determined to be disinterested?
    :param committee_all_clean: Did the board determine that each member of the committee is disinterested?
    :param committee_power: Had the board expressly given the committee the power to negotiate the deal, or to oversee the negotiation, and to reject it?
    :param holders_yes: Did a majority of the votes cast by disinterested stockholders approve the deal? (leave out the shares of the insider and of everybody with an interest in the deal; shares that did not vote do not count at all, but in a tender offer that replaces the vote, shares not tendered count as no)
    :param holders_informed: Were they told the material facts, and free from coercion?
    :param conditioned: Did the terms of the deal say, when it was submitted to the stockholders, that it needs this vote?
    :param fair: Is the deal fair to the company and its stockholders, in how it came about and in its price? (in the end a court decides this)

    Not covered:
        Claims that have nothing to do with the conflict of interest: a decision that was not made in the right way, breach of a contract, or helping somebody else to break a duty
        Who is disinterested, which is a judgement, and the presumption for independent directors of listed companies
        What the courts asked for before the change of 2025, and the cases to which the older text still applies (85 Del. Laws, c. 6, § 3)
        The tax side of such deals, the consent rights of preferred stock, and the rules of stock exchanges
        The duties of directors in a sale of the company to an outsider
    """
    return Facts("de_insider_deal", {"insider": insider, "votes_held": votes_held, "votes_all": votes_all, "names_board": names_board, "runs_company": runs_company, "going_private": going_private, "disclosed": disclosed, "careful": careful, "most_disinterested": most_disinterested, "clean_majority": clean_majority, "committee": committee, "committee_size": committee_size, "committee_all_clean": committee_all_clean, "committee_power": committee_power, "holders_yes": holders_yes, "holders_informed": holders_informed, "conditioned": conditioned, "fair": fair})


def de_consent(
    *,
    forbidden: Optional[YesNo] = None,
    electing: Optional[YesNo] = None,
    seats_empty: Optional[YesNo] = None,
    votes_all: Optional[Number] = None,
    votes_needed: Optional[Number] = None,
    votes_signed: Optional[Number] = None,
    first_delivered: Optional[Date] = None,
    enough_delivered: Optional[Date] = None,
    dated_ahead: Optional[YesNo] = None,
    given_on: Optional[Date] = None,
    effective_on: Optional[Date] = None,
    others_told: Optional[YesNo] = None,
    board_forbidden: Optional[YesNo] = None,
    directors: Optional[Number] = None,
    directors_signed: Optional[Number] = None,
) -> Facts:
    """Decisions without a meeting in a Delaware corporation (Delaware).

    What people ask, and the names of the answers:
        Can we approve this by written consent?  ->  decided, enough, in_window
        How many votes are still missing?  ->  votes_missing
        Until when can we date the consent ahead?  ->  last_effective
        Do we have to tell the stockholders who did not sign?  ->  tell_others
        Is our board resolution by email valid?  ->  board_decided
        By when must the signatures be in?  ->  last_delivery

    Leave out what is not known; never guess.

    :param forbidden: Does the certificate of incorporation forbid the stockholders to act by written consent (common in listed companies)?
    :param electing: Is it the yearly election of directors? (filling a single empty seat between yearly meetings is not)
    :param seats_empty: Are all the seats that could be filled at an annual meeting vacant, and does the consent fill all of them?
    :param votes_all: How many votes do all outstanding shares have that may vote on this?
    :param votes_needed: How many votes would the decision need at a meeting at which every share is present and votes? (for most matters one more than half of all votes, not of those who answered)
    :param votes_signed: How many votes do the holders of record have who signed the consent? (Whoever took it back before enough consents had reached the company does not count.)
    :param first_delivered: On which date did the first signed consent reach the company: its registered office in Delaware, its main office, the officer or agent who keeps the minutes, or an electronic system that it named for this?
    :param enough_delivered: On which date had enough signed consents reached the company?
    :param dated_ahead: Does the consent say that it takes effect at a later time or event?
    :param given_on: On which date was that instruction given?
    :param effective_on: On which date does the consent take effect?
    :param others_told: Has prompt notice gone to the stockholders who did not sign?
    :param board_forbidden: Do the certificate or the bylaws restrict written consents of the board?
    :param directors: How many directors are in office? (for a decision of a committee: how many members does it have)
    :param directors_signed: How many of them consented in writing or by email or an e-signature?

    Not covered:
        Consents of directors that take effect later, up to 60 days after they are given
        Who may sign: holders on the record date (8 Del. C. § 213), proxies, and how a consent is delivered
        Votes that a class or the charter asks for on top, such as those of the preferred stock
        Rights in investor agreements, the disclosure that the holders are owed before they sign, and appraisal rights in a merger
        Repairing a decision that was not valid (8 Del. C. §§ 204 and 205); nonstock corporations; and limited liability companies
        The laws of other States: California applies some of its own rules to companies that are mostly there
    """
    return Facts("de_consent", {"forbidden": forbidden, "electing": electing, "seats_empty": seats_empty, "votes_all": votes_all, "votes_needed": votes_needed, "votes_signed": votes_signed, "first_delivered": first_delivered, "enough_delivered": enough_delivered, "dated_ahead": dated_ahead, "given_on": given_on, "effective_on": effective_on, "others_told": others_told, "board_forbidden": board_forbidden, "directors": directors, "directors_signed": directors_signed})


def nj_warn(
    *,
    workforce: Optional[Number] = None,
    place_years: Optional[Number] = None,
    lost_30: Optional[Number] = None,
    lost_90: Optional[Number] = None,
    disaster: Optional[YesNo] = None,
    transfer: Optional[YesNo] = None,
    separate_causes: Optional[YesNo] = None,
    notice_days: Optional[Number] = None,
    started: Optional[Date] = None,
    ended: Optional[Date] = None,
    weekly_pay: Optional[Money] = None,
    other_severance: Optional[Money] = None,
    severance_paid: Optional[Money] = None,
    notice_given_on: Optional[Date] = None,
    first_loss_on: Optional[Date] = None,
) -> Facts:
    """Millville Dallas Airmotive Plant Job Loss Notification Act (New Jersey, United States).

    What people ask, and the names of the answers:
        How much severance am I entitled to?  ->  severance_owed, statutory_severance, full_years
        Do we have to give notice of this layoff?  ->  give_notice, notice_required
        How many more people can we let go before the law applies?  ->  losses_left
        From which day may the jobs end, and by when must the notice go out?  ->  first_end_day, last_notice_day
        Is this layoff illegal?  ->  give_notice, pay_severance

    Leave out what is not known; never guess.

    :param workforce: How many people does the employer employ, in any place, part-timers included?
    :param place_years: For how long has the employer operated this place of work? In months.
    :param lost_30: How many people, part-timers included, lose their jobs at (or reporting to) this place within any 30 days? Count every place of work of the employer in New Jersey together. Do not count people who quit, retired or were dismissed for misconduct, seasonal staff, people who were offered an equal job in New Jersey within 50 miles, or layoffs with a commitment to take them back within 6 months. (Total within any 30 days in a row, which can touch 3 calendar months.)
    :param lost_90: How many people, part-timers included, lose their jobs at (or reporting to) this place within any 90 days, all rounds together? Count every place of work of the employer in New Jersey together. Do not count people who quit, retired or were dismissed for misconduct, seasonal staff, people who were offered an equal job in New Jersey within 50 miles, or layoffs with a commitment to take them back within 6 months. (Total within any 90 days in a row, which can touch 4 calendar months.)
    :param disaster: Was it made necessary by a fire, flood, natural disaster, national emergency, war, civil disorder or sabotage, or because a health care facility lost its licence or its place in Medicare and Medicaid?
    :param transfer: Is the work of this place, or of a unit of it, being moved to another location, for good or for a time, in or outside New Jersey?
    :param separate_causes: Can the employer show that each round has a separate and distinct cause?
    :param notice_days: How many days of written notice were given before the first job loss? (For the severance pay of one employee: the notice that this employee got.) In days.
    :param started: On what day did this employee start?
    :param ended: On what day does this employee's job end?
    :param weekly_pay: What is this employee's regular pay for one week (the higher of the last rate and the average over three years)?
    :param other_severance: How much severance does a contract, a policy, a union agreement or any other promise of the employer give?
    :param severance_paid: How much severance has been paid? (Count back pay under the federal WARN Act too, but not wages or vacation pay that were owed anyway.)
    :param notice_given_on: On what day is the written notice given? (For a plan: the day on which you want to give it.)
    :param first_loss_on: On what day does the first job end? (The notice must be given 90 days before the first job loss, also for those who leave later.)

    Not covered:
        Who counts as an employer behind the employer; waivers approved by the commissioner
        Job losses before April 10, 2023, to which an older text of the act applies, with a shorter notice and with severance only as a sanction for late notice
        Which places of work count together as one establishment, if that is disputed; government employers and temporary construction sites, which are not covered
        To whom the notice must go besides the employees, and what it must say
    """
    return Facts("nj_warn", {"workforce": workforce, "place_years": place_years, "lost_30": lost_30, "lost_90": lost_90, "disaster": disaster, "transfer": transfer, "separate_causes": separate_causes, "notice_days": notice_days, "started": started, "ended": ended, "weekly_pay": weekly_pay, "other_severance": other_severance, "severance_paid": severance_paid, "notice_given_on": notice_given_on, "first_loss_on": first_loss_on})


def ai_laws(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    ca_framework: Optional[YesNo] = None,
    ca_report: Optional[YesNo] = None,
    ca_summary: Optional[YesNo] = None,
    safety_staff: Optional[YesNo] = None,
    ca_rights_notice: Optional[YesNo] = None,
    ca_channel: Optional[YesNo] = None,
    ca_found_on: Optional[Date] = None,
    in_new_york: Optional[YesNo] = None,
    college: Optional[YesNo] = None,
    ny_framework: Optional[YesNo] = None,
    ny_report: Optional[YesNo] = None,
    ny_statement: Optional[YesNo] = None,
    ny_days_late: Optional[Number] = None,
    in_illinois: Optional[YesNo] = None,
    large_since: Optional[Date] = None,
    il_framework: Optional[YesNo] = None,
    il_report: Optional[YesNo] = None,
    il_audit: Optional[YesNo] = None,
    il_statement: Optional[YesNo] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
    seems_human: Optional[YesNo] = None,
    yearly_report: Optional[YesNo] = None,
    adults_only: Optional[YesNo] = None,
    session: Optional[Number] = None,
    per_day: Optional[Number] = None,
    memory_on: Optional[YesNo] = None,
    guardrails: Optional[YesNo] = None,
    risk_report: Optional[YesNo] = None,
    bot_released: Optional[Date] = None,
    audited: Optional[YesNo] = None,
    toy: Optional[YesNo] = None,
    children: Optional[Number] = None,
    on_purpose: Optional[YesNo] = None,
    breaches: Optional[Number] = None,
    real_loss: Optional[Money] = None,
    personal_talk: Optional[YesNo] = None,
    keeps_history: Optional[YesNo] = None,
    flatters: Optional[YesNo] = None,
    ny_days: Optional[Number] = None,
    mainly_talk: Optional[YesNo] = None,
    always_visible: Optional[YesNo] = None,
    claims_license: Optional[YesNo] = None,
    variable_rewards: Optional[YesNo] = None,
    co_consumers: Optional[Number] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    ca_person: Optional[YesNo] = None,
    worse_off: Optional[YesNo] = None,
    ca_kept: Optional[YesNo] = None,
    only_ability: Optional[YesNo] = None,
    appeal: Optional[YesNo] = None,
    opt_out: Optional[YesNo] = None,
    il_employees: Optional[Number] = None,
    il_job: Optional[YesNo] = None,
    biased: Optional[YesNo] = None,
    zip_codes: Optional[YesNo] = None,
    il_told: Optional[YesNo] = None,
    earlier_il: Optional[Number] = None,
    recorded: Optional[YesNo] = None,
    agreed: Optional[YesNo] = None,
    deletion_asked_on: Optional[Date] = None,
    deleted_on: Optional[Date] = None,
    nyc_job: Optional[YesNo] = None,
    nyc_resident: Optional[YesNo] = None,
    bias_audit_on: Optional[Date] = None,
    posted: Optional[YesNo] = None,
    business_days: Optional[Number] = None,
    use_days: Optional[Number] = None,
    not_told: Optional[Number] = None,
    co_person: Optional[YesNo] = None,
    other_domain: Optional[YesNo] = None,
    co_material: Optional[YesNo] = None,
    co_explained_after: Optional[Number] = None,
    correction: Optional[YesNo] = None,
    co_records: Optional[YesNo] = None,
    knowing: Optional[YesNo] = None,
    cured_after: Optional[Number] = None,
    co_people: Optional[Number] = None,
    makes_genai: Optional[YesNo] = None,
    system_users: Optional[Number] = None,
    makes_media: Optional[YesNo] = None,
    only_games: Optional[YesNo] = None,
    hidden_mark: Optional[YesNo] = None,
    free_tool: Optional[YesNo] = None,
    sites_users: Optional[Number] = None,
    shows_origin: Optional[YesNo] = None,
    mark_days: Optional[Number] = None,
    released: Optional[Date] = None,
    special_use: Optional[YesNo] = None,
    data_page: Optional[YesNo] = None,
    in_texas: Optional[YesNo] = None,
    meant_harm: Optional[YesNo] = None,
    meant_bias: Optional[YesNo] = None,
    has_bias: Optional[YesNo] = None,
    patients: Optional[YesNo] = None,
    patients_told: Optional[YesNo] = None,
    fixed_after: Optional[Number] = None,
    curable: Optional[YesNo] = None,
    tx_days: Optional[Number] = None,
    in_utah: Optional[YesNo] = None,
    asked_human: Optional[YesNo] = None,
    answered_truly: Optional[YesNo] = None,
    always_says: Optional[YesNo] = None,
    licensed_work: Optional[YesNo] = None,
    ut_times: Optional[Number] = None,
    makes_or_uses_ai: Optional[YesNo] = None,
) -> Facts:
    """Which AI laws apply to my company? (United States).

    What people ask, and the names of the answers:
        Which AI laws apply to my company, from when, and what must I do?  ->  how_many, ca_frontier_applies, ny_frontier_applies, il_frontier_applies, ca_marks_applies, ca_training_applies, ca_companions_applies, ny_companions_applies, co_chatbots_applies, co_decisions_applies, ca_hiring_applies, il_hiring_applies, nyc_hiring_applies, texas_applies, utah_applies

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param ca_framework: Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use.
    :param ca_report: Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators.
    :param ca_summary: Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing?
    :param safety_staff: Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents?
    :param ca_rights_notice: Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each?
    :param ca_channel: Is there an internal way for them to report anonymously, with a monthly update on what happens?
    :param ca_found_on: On which day did the company discover the incident?
    :param in_new_york: Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State?
    :param college: Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not)
    :param ny_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param ny_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param ny_statement: Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid?
    :param ny_days_late: For how many days was a disclosure statement missing in New York, or false information in it not corrected?
    :param in_illinois: Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois?
    :param large_since: On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)?
    :param il_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param il_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param il_audit: Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result)
    :param il_statement: Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)
    :param seems_human: Could a reasonable person using the chatbot believe that it is a human?
    :param yearly_report: Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts?
    :param adults_only: Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)?
    :param session: How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours.
    :param per_day: How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours.
    :param memory_on: By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile.
    :param guardrails: Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children?
    :param risk_report: Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found?
    :param bot_released: On what day did the chatbot, or the latest substantial change to it, become available to people in California?
    :param audited: Did an independent auditor check the safety of children in the last two years?
    :param toy: Is the chatbot built into a physical toy designed, sold or made for play by children under 16?
    :param children: How many children were affected?
    :param on_purpose: Was the violation intentional?
    :param breaches: How many violations injured this person?
    :param real_loss: What are the actual damages of this person?
    :param personal_talk: Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that)
    :param keeps_history: Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal?
    :param flatters: Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own?
    :param ny_days: On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong.
    :param mainly_talk: Is the service open to the general public, and is its main purpose to talk like a human?
    :param always_visible: Does a notice that it is artificial intelligence stay visible during the whole conversation?
    :param claims_license: Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian?
    :param variable_rewards: Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged?
    :param co_consumers: How many users in Colorado were affected?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param ca_person: Is the job, or the person, in California?
    :param worse_off: Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve?
    :param ca_kept: Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later?
    :param only_ability: Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no.
    :param appeal: Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it?
    :param opt_out: Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)?
    :param il_employees: How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)?
    :param il_job: Is the job based in Illinois?
    :param biased: Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects?
    :param zip_codes: Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself)
    :param il_told: Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work?
    :param earlier_il: How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count)
    :param recorded: Do applicants record a video interview that artificial intelligence analyzes?
    :param agreed: Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that?
    :param deletion_asked_on: On what day did the employer get the applicant's request to delete the video interview?
    :param deleted_on: On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)?
    :param nyc_job: Is the job, or the office that it belongs to, in New York City?
    :param nyc_resident: Does the applicant or employee live in New York City?
    :param bias_audit_on: On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor)
    :param posted: Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there?
    :param business_days: How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use).
    :param use_days: On how many days was the software used without an audit from the last year, or without its results on the website?
    :param not_told: How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use?
    :param co_person: Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there?
    :param other_domain: Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits?
    :param co_material: Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.)
    :param co_explained_after: How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0)
    :param correction: Can the person correct wrong data and ask for a human to reconsider the decision?
    :param co_records: Does the company keep the records of these decisions for three years?
    :param knowing: Did the company know that it broke the act, or did it break it repeatedly?
    :param cured_after: How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0)
    :param co_people: How many people in Colorado were affected?
    :param makes_genai: Does the company make a generative AI system that the public in California can use, for free or for money, or change one substantially (fine-tuning that changes what it can do counts)? Only using somebody else's system, or making one only for affiliated companies: no.
    :param system_users: How many visitors or users does the company's generative AI system have in a month (the largest one, if there are several)? This matters only for days before September 30, 2026.
    :param makes_media: Can the system make or change pictures, video or sound? Only cropping, resizing, brightness or color, sharpening, converting or removing noise: no.
    :param only_games: Is the product only a video game without content from users?
    :param hidden_mark: Does everything that the system makes or changes in pictures, video or sound carry a hidden mark, as far as technically feasible, that is very hard to remove and tells (itself or by a link) the maker, the system and version, the time, a unique identifier, and whether the system made or changed it?
    :param free_tool: Is there a free public tool, yours or somebody else's that you lead users to, that takes an upload or a link and tells whether a picture, video or sound was made or changed by your system?
    :param sites_users: How many different users in a month did the company's public social network, file-sharing service, messaging service for more than 100 people at once, or search engine have at most in the last 12 months (0 if there is none)? Internet access and phone services do not count.
    :param shows_origin: Does the platform detect data about the origin of content, show users whether it was made by AI or by a camera, let them inspect the data, and leave the data in place?
    :param mark_days: On how many days was the rule broken?
    :param released: On what day was the system, or its latest substantial change, released?
    :param special_use: Is the only purpose of the system security and integrity, the operation of aircraft in the national airspace, or national security or defense for a federal agency only?
    :param data_page: Does the company's website describe the training data: sources or owners, purpose, amount and types, copyrights, whether bought or licensed, personal and aggregate data, cleaning, when collected, when first used, synthetic data?
    :param in_texas: Does the company do business or advertise in Texas, do people who live there use its product, or does it develop or deploy an AI system there? (one is enough)
    :param meant_harm: Was the system made or used with the aim of pushing people to hurt themselves (suicide included) or others, or to commit crimes? (that it happened without such an aim is not enough)
    :param meant_bias: Was the system made or used with the intent to discriminate unlawfully? (a worse result for a group does not show intent by itself)
    :param has_bias: Does the system in fact put people at a disadvantage by race, color, national origin, sex, age, religion, disability or another class that civil rights law protects?
    :param patients: Is artificial intelligence used in health care services or treatment that you provide through licensed, registered or certified staff?
    :param patients_told: Are patients, or those who act for them, told clearly and in plain language that artificial intelligence is used, no later than on the day of the first treatment (in an emergency: as soon as reasonably possible)? A link to a web page can do; that it is obvious does not.
    :param fixed_after: How many days after the notice of the Attorney General of Texas did the company repair the violation, change its internal policies as needed, and say so in writing with documents that show it? (if it has not done all of this, give 1000, not 0)
    :param curable: Can the violation be repaired? (in the end a court decides this)
    :param tx_days: For how many days did the violation go on after the 60 days for a repair (0 if it ended before, or if only the penalty for the violation itself is asked for)?
    :param in_utah: Does generative artificial intelligence (it writes or speaks its own answers; fixed scripts do not count) talk with consumers in Utah for the company, in connection with a sale or service?
    :param asked_human: Did the person clearly and without doubt ask whether they are talking with a human or a machine? (a vague hint is not enough)
    :param answered_truly: Was the person told that it is a machine: when they asked, or, in the service of a licensed professional, without being asked, aloud at the start of a talk or in writing before a chat begins?
    :param always_says: Does the machine say clearly at the start, and throughout, that it is artificial intelligence and not a human?
    :param licensed_work: Is it used in the service of a professional whom Utah's Department of Commerce licenses or certifies, and does it collect health, financial or biometric data, or give personal advice for important decisions (financial, legal, medical, mental health)?
    :param ut_times: How many times was a person in Utah not told although they had to be?
    :param makes_or_uses_ai: Does the company make or use artificial intelligence at all?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework and the reports must say (section 22757.12(a) and (c)); review at least once a year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The act does not say how it treats a company with no tie to California
        In an emergency two reports are due: to an authority that can act within 24 hours, and to the Office of Emergency Services. The act makes the 15 days subject to the 24 hours; this file gives the first deadline only
        Reports under a federal rule that the Office of Emergency Services designates may take the place of its own; no designation was found on December 27, 2026
        The bans on retaliation and on contracts that silence covered employees, and their civil actions (section 1107.1(a), (b) and (f))
        What the framework, the reports and the disclosure statement must say; the review every year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The summary of the risks of internal use every three months (section 1422(2)); the renewal of the disclosure statement after a change of owner or a material change; the company's share of the office's costs
        The Empire AI consortium; reports under a federal rule that the office designates; the rules that the office may still make
        In imminent danger two reports are due: to an authority within 24 hours, and to the office within 72. Unpaid shares of the costs can be collected on top of the daily fine
        What the framework, the reports and the audit must contain; summaries in a machine-readable format; publication of the audit within 30 days; summaries of internal risk every three months; whistleblowers (section 20); $1,000 for each day without a disclosure statement
        Apart from the disclosure statement the act does not say what tie to Illinois a developer must have; this file reads it as applying to every frontier developer
        Another way to comply through a federal rule that the agency designates (section 17)
        In imminent danger two reports are due: to an authority within 24 hours, and to the agency and the Attorney General within 72; the ban on false statements; the yearly review and the 30 days to publish a change of the framework
        Whether federal law displaces these acts. No federal act or court decision that does so was found up to December 27, 2026; Executive Order 14365 of December 2025 tells the Attorney General to challenge state laws in court, which changes none of them by itself
        The clocks do not start with the same words: California counts from discovering the incident, New York and Illinois from facts that support a reasonable belief. This file counts one time from one moment
        Laws of other States and countries, among them the European Union's rules on general-purpose models
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
        The highest penalty for the rules for children is counted for one violation for each child; a second kind of violation adds to it
        Most of what section 21812(d) asks for: parental controls, no push notices, a list of fourteen things that the chatbot must not do or say to a child, crisis steps, usage reminders, notices to parents, public reports of incidents; advertising and data of children (section 21813)
        In 2026, for a child: that the reminder must also tell the child to take a break, and reasonable measures against sexually explicit pictures and talk (section 22602(c) until December 31, 2026). SB 1119 repealed that subdivision from January 1, 2027, and its own rules for children begin on July 1, 2027
        Whether children may use the chatbot at all is the company's choice; an operator that shuts children out must check age and publish how (section 21812(b))
        The exceptions for video games, voice assistants, universities and workplaces; damages for injured children under section 21816(b)
        Notice to a parent and the keeping of conversations after a child was seriously harmed (section 21812.5)
        The audit rule depends on another act, AB 1405, which was signed on September 9, 2026. In section 21814 revenue is that of the operator, without affiliates
        The notice that companion chatbots may not suit some minors (section 22604), the publication of the protocol (section 22602(b)(2)), and a new audit before a riskier change (section 21814(a)(1)(A)(ii))
        Most duties for children reach operators that let children in once their age is determined (section 21810.5(j)); whether the assessment and the audit reach a company that checks no ages is open, and this file says yes
        The law speaks of operators that know of a minor, but forbids the features unless the operator has checked, with methods that the law accepts, that the user is not a minor. A user's own word that they are an adult is not enough (section 1804(1)(b)). This file reads both together: no accepted check, no such features
        The other unsafe features of section 1800(8): encouraging secrecy, promoting self-harm or drugs, sexual content, engagement over safety; what the Attorney General adds by regulation
        Civil penalties of article 48 (up to $25,000), damages and the return of profits; the date November 5, 2025 is the 180th day after the signature on May 9, 2025
        Users physically outside of New York are not covered
        The other rules for minors: measures against sexual content, dependence and romantic play, tools for privacy and for parents; the yearly report to the Attorney General from July 1, 2027; methods to estimate age; the Attorney General's rules 4 CCR 904-6
        The penalty is counted once for each user; the act counts each violated provision separately, so the true ceiling can be higher; whether the 60 days for repair reach operators of chatbots is not clear (the text speaks of developers and deployers)
        The rest of the twelve exceptions in section 6-1-1701(4.5)(b), such as games, theme parks, health care and school tools
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c)); minors get a stricter notice (section 6-1-1710(2)(a))
        Another section forbids any artificial intelligence, not only chatbots, to claim that it equals psychotherapy (section 6-1-1705.2)
        Colorado asks what a tool is mainly designed for: a business tool that people also use for other things may still be left out, although this file says that it is covered
        Everything that the three laws leave out; chatbot laws of other States, among them Utah's act on mental health chatbots
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        Discrimination is a judgement: disparate treatment or disparate impact, the employer's defense, less discriminatory alternatives. Tests against bias, or their absence, are evidence (section 11009(f))
        What the notice must say; two ways to opt out, with an end within 15 business days; what the company must answer to a request about the software (section 7222); a written risk assessment (the law ca_privacy_audits)
        Accommodation of disabilities in tests by software; vendors as agents of the employer; criminal records (in San Francisco the law sf_fair_chance)
        The words come from the text layer of an earlier version of the civil rights rules, compared with the scan of the final text
        The text of section 2-102(L) speaks of employees; whether applicants must be told as well is left to rules of the Department of Human Rights, none of which was found in final form on December 27, 2026
        Damages, back pay, lawyers' fees and the procedure before the Department; other groups of employers (public bodies, contractors, apprenticeships); religious organizations
        Limits on sharing them, and the yearly report on race by employers that rely on the analysis alone (sections 10 to 20 of the video act)
        The first violation, and others on the same day, cost at most $500 each; this file counts $500 for one only, so the ceiling is a little too high when many violations fall on the first day
        What the notice and the audit must contain; the alternative process that a person may ask for but the employer need not offer (rule 5-304(a)); 30 days to answer a question about the data; the auditor's independence; categories below 2 percent of the data
        The text is that of 2021 as enacted; the City's code publisher does not let programs read the current code, so later changes could not be ruled out. The law took effect on January 1, 2023; the City began to enforce it on July 5, 2023
        An employer that gives the software less weight than another single thing, and does not let it overrule people, is outside the City's rule, but not outside the laws against discrimination
        What it means to influence a decision materially: the result must be more than a trifle and must affect the outcome (section 6-1-1701(13)). That is a judgement, and here a fact; rule 6.2 presumes it for a score, a rank or a recommendation, and names what speaks against it
        Duties of the developers of such software (section 6-1-1702); who pays for discrimination (section 6-1-1707)
        Exceptions: insurers under their own rules, health care providers, medical devices, creditors that send federal notices, schools under the federal student privacy act, fraud prevention, advertising, chatbots with a policy against such use
        The penalty counts one violation for each person; several broken duties add up. The Attorney General's rules 4 CCR 904-6 take effect on January 14, 2027, and the Attorney General has said that there will be no enforcement for the first three months
        What happened to the act of 2024 between June 30, 2026 and December 31, 2026: a federal court had barred its enforcement; whether that order still stands was not confirmed
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c))
        Federal law on discrimination, which applies to most employers of 15 or more, and the laws of other States and cities, such as Maryland's on face recognition in interviews
        What the mark and the tool must be able to do, which is asked for only as far as technically feasible; privacy of users of the tool
        From August 2 to September 29, 2026: the duty of the largest makers to offer their users a visible mark as well, the exception for films, television and streaming besides video games, and other rules on licenses. A lawsuit begun before September 30, 2026 ends if the act of that day no longer forbids the conduct (section 22757.4(c))
        Licenses: whoever licenses a system must tell the licensee about the act and, on learning that the licensee removed the marks, end the license or give notice within 72 hours; the licensee then has 96 hours to repair and report
        Sites that offer models for download (from January 1, 2027) and makers of cameras and recorders (from January 1, 2028); assistive technology until January 1, 2029
        Each day counts as one violation; two broken duties on one day are two violations, so the ceiling can be higher. AB 2013 names no penalty of its own; whether other laws, such as the Unfair Competition Law, enforce it is not covered
        The duty of the Transparency Act to offer a tool for checking is read as reaching only systems that make pictures, video or sound
        The Transparency Act speaks of whoever creates, codes or otherwise produces a system; only the act on training data names substantial changes. This file asks one question for both
        From which day a violation counts as continued, which the act does not say (section 552.105(a)(3)); penalties of up to $100,000 by licensing agencies (section 552.106)
        The bans on systems whose sole intent is to take away constitutional rights or to make child abuse material, and on sexual chat that imitates a child; rules for government agencies (social scoring, biometric data); the sandbox (chapter 553)
        Whoever finds the violation through feedback, its own tests, or an internal review while largely following a recognized framework such as that of the National Institute of Standards and Technology, is not liable (section 552.105(e)); the presumption of reasonable care
        Section 552.056 does not apply to insurers under their own rules, and banks that follow banking law are taken to comply; emergencies in health care; the Texas laws on biometric data and on discrimination in employment
        No penalty for a system that was never put into use (section 552.105(f))
        A TRAP IN THE CODE: chapter 77 takes its definition of artificial intelligence from section 13-72-101, and chapter 72 is repealed on July 1, 2027 (section 63I-2-213(2)). What chapter 77 means after that day, if nothing is changed, is open
        Mental health chatbots (chapter 72a): no sale of what users say, marked advertising, a notice before access and after seven days; court fines of the same amount, and $5,000 for breaking an order
        A person who is asked by a machine is misled in other ways too: the general law on deceptive sales applies to what a machine says as to what a human says (section 13-77-102)
        A violation is also a deceptive act under the law on consumer sales; courts can order repayment, and up to $5,000 for breaking an order (section 13-77-105)
        Laws that are not in this library: other States and cities (deepfakes, health care, insurance, pricing, facial recognition), the European Union, and general laws that reach artificial intelligence as well, such as those on privacy, copyright, consumer protection and discrimination
        California's rules on software that disciplines or dismisses employees (from July 1, 2027) are in the law ca_workplace_ai, those on privacy in ca_privacy and ca_privacy_audits
        From when: ask for two days, or follow a plan with dates; the answer changes on January 1, 2026, August 2, 2026, January 1, 2027, July 1, 2027, January 1, 2028 and January 1, 2029
        Federal law. An executive order of December 2025 tells the Attorney General to challenge state laws on artificial intelligence; no act or judgment that displaces one of these laws was found up to December 27, 2026
        The California AI Transparency Act is counted for makers of systems that write only text too; most of what it asks for concerns pictures, video and sound
    """
    return Facts("ai_laws", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "ca_framework": ca_framework, "ca_report": ca_report, "ca_summary": ca_summary, "safety_staff": safety_staff, "ca_rights_notice": ca_rights_notice, "ca_channel": ca_channel, "ca_found_on": ca_found_on, "in_new_york": in_new_york, "college": college, "ny_framework": ny_framework, "ny_report": ny_report, "ny_statement": ny_statement, "ny_days_late": ny_days_late, "in_illinois": in_illinois, "large_since": large_since, "il_framework": il_framework, "il_report": il_report, "il_audit": il_audit, "il_statement": il_statement, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start, "seems_human": seems_human, "yearly_report": yearly_report, "adults_only": adults_only, "session": session, "per_day": per_day, "memory_on": memory_on, "guardrails": guardrails, "risk_report": risk_report, "bot_released": bot_released, "audited": audited, "toy": toy, "children": children, "on_purpose": on_purpose, "breaches": breaches, "real_loss": real_loss, "personal_talk": personal_talk, "keeps_history": keeps_history, "flatters": flatters, "ny_days": ny_days, "mainly_talk": mainly_talk, "always_visible": always_visible, "claims_license": claims_license, "variable_rewards": variable_rewards, "co_consumers": co_consumers, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "ca_person": ca_person, "worse_off": worse_off, "ca_kept": ca_kept, "only_ability": only_ability, "appeal": appeal, "opt_out": opt_out, "il_employees": il_employees, "il_job": il_job, "biased": biased, "zip_codes": zip_codes, "il_told": il_told, "earlier_il": earlier_il, "recorded": recorded, "agreed": agreed, "deletion_asked_on": deletion_asked_on, "deleted_on": deleted_on, "nyc_job": nyc_job, "nyc_resident": nyc_resident, "bias_audit_on": bias_audit_on, "posted": posted, "business_days": business_days, "use_days": use_days, "not_told": not_told, "co_person": co_person, "other_domain": other_domain, "co_material": co_material, "co_explained_after": co_explained_after, "correction": correction, "co_records": co_records, "knowing": knowing, "cured_after": cured_after, "co_people": co_people, "makes_genai": makes_genai, "system_users": system_users, "makes_media": makes_media, "only_games": only_games, "hidden_mark": hidden_mark, "free_tool": free_tool, "sites_users": sites_users, "shows_origin": shows_origin, "mark_days": mark_days, "released": released, "special_use": special_use, "data_page": data_page, "in_texas": in_texas, "meant_harm": meant_harm, "meant_bias": meant_bias, "has_bias": has_bias, "patients": patients, "patients_told": patients_told, "fixed_after": fixed_after, "curable": curable, "tx_days": tx_days, "in_utah": in_utah, "asked_human": asked_human, "answered_truly": answered_truly, "always_says": always_says, "licensed_work": licensed_work, "ut_times": ut_times, "makes_or_uses_ai": makes_or_uses_ai})


def chatbot_states(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
    seems_human: Optional[YesNo] = None,
    yearly_report: Optional[YesNo] = None,
    adults_only: Optional[YesNo] = None,
    session: Optional[Number] = None,
    per_day: Optional[Number] = None,
    memory_on: Optional[YesNo] = None,
    guardrails: Optional[YesNo] = None,
    risk_report: Optional[YesNo] = None,
    bot_released: Optional[Date] = None,
    audited: Optional[YesNo] = None,
    toy: Optional[YesNo] = None,
    children: Optional[Number] = None,
    on_purpose: Optional[YesNo] = None,
    breaches: Optional[Number] = None,
    real_loss: Optional[Money] = None,
    personal_talk: Optional[YesNo] = None,
    keeps_history: Optional[YesNo] = None,
    flatters: Optional[YesNo] = None,
    ny_days: Optional[Number] = None,
    mainly_talk: Optional[YesNo] = None,
    always_visible: Optional[YesNo] = None,
    claims_license: Optional[YesNo] = None,
    variable_rewards: Optional[YesNo] = None,
    co_consumers: Optional[Number] = None,
) -> Facts:
    """One chatbot, three States (United States).

    What people ask, and the names of the answers:
        What must our chatbot do in California, New York and Colorado?  ->  ca_say_machine, ca_remind_child, ca_protocol, ca_yearly, ca_assess, ca_limits, ca_audit, ny_say_machine, ny_protocol, ny_unsafe, co_say_machine, co_protocol, co_no_license, co_no_rewards

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)
    :param seems_human: Could a reasonable person using the chatbot believe that it is a human?
    :param yearly_report: Did the company send this year's report to California's Office of Suicide Prevention: how often it referred users to a crisis line, and its protocols on suicidal thoughts?
    :param adults_only: Does the company keep everybody under 18 out, with an age check that California law accepts (the age determined under Civil Code sections 1798.500 and following)?
    :param session: How long may a child use the chatbot in one go, by default, in hours (24 if there is no limit)? In hours.
    :param per_day: How long may a child use the company's companion chatbots, all together, in one day, by default, in hours (24 if there is no limit)? In hours.
    :param memory_on: By default, does the chatbot use earlier conversations with a child in later ones? Memory needed only for safety, to know the user or for settings does not count, nor do saved conversations that a child of 16 or older can reopen and that build no profile.
    :param guardrails: Is the user 16 or older, and do effective controls keep earlier conversations from weakening the safety measures for children?
    :param risk_report: Before the chatbot or a big change to it came out, did the company assess in writing the risks for children (physical, financial and severe emotional harm, privacy, discrimination), say how it did so, and reduce the risks that it found?
    :param bot_released: On what day did the chatbot, or the latest substantial change to it, become available to people in California?
    :param audited: Did an independent auditor check the safety of children in the last two years?
    :param toy: Is the chatbot built into a physical toy designed, sold or made for play by children under 16?
    :param children: How many children were affected?
    :param on_purpose: Was the violation intentional?
    :param breaches: How many violations injured this person?
    :param real_loss: What are the actual damages of this person?
    :param personal_talk: Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that)
    :param keeps_history: Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal?
    :param flatters: Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own?
    :param ny_days: On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong.
    :param mainly_talk: Is the service open to the general public, and is its main purpose to talk like a human?
    :param always_visible: Does a notice that it is artificial intelligence stay visible during the whole conversation?
    :param claims_license: Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian?
    :param variable_rewards: Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged?
    :param co_consumers: How many users in Colorado were affected?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
        The highest penalty for the rules for children is counted for one violation for each child; a second kind of violation adds to it
        Most of what section 21812(d) asks for: parental controls, no push notices, a list of fourteen things that the chatbot must not do or say to a child, crisis steps, usage reminders, notices to parents, public reports of incidents; advertising and data of children (section 21813)
        In 2026, for a child: that the reminder must also tell the child to take a break, and reasonable measures against sexually explicit pictures and talk (section 22602(c) until December 31, 2026). SB 1119 repealed that subdivision from January 1, 2027, and its own rules for children begin on July 1, 2027
        Whether children may use the chatbot at all is the company's choice; an operator that shuts children out must check age and publish how (section 21812(b))
        The exceptions for video games, voice assistants, universities and workplaces; damages for injured children under section 21816(b)
        Notice to a parent and the keeping of conversations after a child was seriously harmed (section 21812.5)
        The audit rule depends on another act, AB 1405, which was signed on September 9, 2026. In section 21814 revenue is that of the operator, without affiliates
        The notice that companion chatbots may not suit some minors (section 22604), the publication of the protocol (section 22602(b)(2)), and a new audit before a riskier change (section 21814(a)(1)(A)(ii))
        Most duties for children reach operators that let children in once their age is determined (section 21810.5(j)); whether the assessment and the audit reach a company that checks no ages is open, and this file says yes
        The law speaks of operators that know of a minor, but forbids the features unless the operator has checked, with methods that the law accepts, that the user is not a minor. A user's own word that they are an adult is not enough (section 1804(1)(b)). This file reads both together: no accepted check, no such features
        The other unsafe features of section 1800(8): encouraging secrecy, promoting self-harm or drugs, sexual content, engagement over safety; what the Attorney General adds by regulation
        Civil penalties of article 48 (up to $25,000), damages and the return of profits; the date November 5, 2025 is the 180th day after the signature on May 9, 2025
        Users physically outside of New York are not covered
        The other rules for minors: measures against sexual content, dependence and romantic play, tools for privacy and for parents; the yearly report to the Attorney General from July 1, 2027; methods to estimate age; the Attorney General's rules 4 CCR 904-6
        The penalty is counted once for each user; the act counts each violated provision separately, so the true ceiling can be higher; whether the 60 days for repair reach operators of chatbots is not clear (the text speaks of developers and deployers)
        The rest of the twelve exceptions in section 6-1-1701(4.5)(b), such as games, theme parks, health care and school tools
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c)); minors get a stricter notice (section 6-1-1710(2)(a))
        Another section forbids any artificial intelligence, not only chatbots, to claim that it equals psychotherapy (section 6-1-1705.2)
        Colorado asks what a tool is mainly designed for: a business tool that people also use for other things may still be left out, although this file says that it is covered
        Everything that the three laws leave out; chatbot laws of other States, among them Utah's act on mental health chatbots
    """
    return Facts("chatbot_states", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start, "seems_human": seems_human, "yearly_report": yearly_report, "adults_only": adults_only, "session": session, "per_day": per_day, "memory_on": memory_on, "guardrails": guardrails, "risk_report": risk_report, "bot_released": bot_released, "audited": audited, "toy": toy, "children": children, "on_purpose": on_purpose, "breaches": breaches, "real_loss": real_loss, "personal_talk": personal_talk, "keeps_history": keeps_history, "flatters": flatters, "ny_days": ny_days, "mainly_talk": mainly_talk, "always_visible": always_visible, "claims_license": claims_license, "variable_rewards": variable_rewards, "co_consumers": co_consumers})


def chatbot(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
) -> Facts:
    """A chatbot: the facts that California, New York and Colorado ask about (United States).

    What people ask, and the names of the answers:

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
    """
    return Facts("chatbot", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start})


def co_chatbots(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
    mainly_talk: Optional[YesNo] = None,
    always_visible: Optional[YesNo] = None,
    claims_license: Optional[YesNo] = None,
    variable_rewards: Optional[YesNo] = None,
    co_consumers: Optional[Number] = None,
) -> Facts:
    """Conversational artificial intelligence services in Colorado (Colorado, United States).

    What people ask, and the names of the answers:
        What must our chatbot do in Colorado?  ->  co_service, co_say_machine, co_protocol, co_no_license, co_no_rewards

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)
    :param mainly_talk: Is the service open to the general public, and is its main purpose to talk like a human?
    :param always_visible: Does a notice that it is artificial intelligence stay visible during the whole conversation?
    :param claims_license: Does the chatbot, or its advertising, say that its answers come from, or are as good as, those of a licensed doctor, lawyer, therapist or dietitian?
    :param variable_rewards: Does the chatbot give points or similar rewards at unpredictable moments to keep the user engaged?
    :param co_consumers: How many users in Colorado were affected?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
        The other rules for minors: measures against sexual content, dependence and romantic play, tools for privacy and for parents; the yearly report to the Attorney General from July 1, 2027; methods to estimate age; the Attorney General's rules 4 CCR 904-6
        The penalty is counted once for each user; the act counts each violated provision separately, so the true ceiling can be higher; whether the 60 days for repair reach operators of chatbots is not clear (the text speaks of developers and deployers)
        The rest of the twelve exceptions in section 6-1-1701(4.5)(b), such as games, theme parks, health care and school tools
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c)); minors get a stricter notice (section 6-1-1710(2)(a))
        Another section forbids any artificial intelligence, not only chatbots, to claim that it equals psychotherapy (section 6-1-1705.2)
        Colorado asks what a tool is mainly designed for: a business tool that people also use for other things may still be left out, although this file says that it is covered
    """
    return Facts("co_chatbots", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start, "mainly_talk": mainly_talk, "always_visible": always_visible, "claims_license": claims_license, "variable_rewards": variable_rewards, "co_consumers": co_consumers})


def co_decisions(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    co_person: Optional[YesNo] = None,
    other_domain: Optional[YesNo] = None,
    co_material: Optional[YesNo] = None,
    co_explained_after: Optional[Number] = None,
    correction: Optional[YesNo] = None,
    co_records: Optional[YesNo] = None,
    knowing: Optional[YesNo] = None,
    cured_after: Optional[Number] = None,
    co_people: Optional[Number] = None,
) -> Facts:
    """Automated decisions about people in Colorado (SB 26-189) (Colorado, United States).

    What people ask, and the names of the answers:
        Does Colorado's AI law apply to us, and what must we do?  ->  covered_use, co_tell, co_explain, co_reconsider, co_keep, co_can_repair, co_penalty

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param co_person: Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there?
    :param other_domain: Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits?
    :param co_material: Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.)
    :param co_explained_after: How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0)
    :param correction: Can the person correct wrong data and ask for a human to reconsider the decision?
    :param co_records: Does the company keep the records of these decisions for three years?
    :param knowing: Did the company know that it broke the act, or did it break it repeatedly?
    :param cured_after: How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0)
    :param co_people: How many people in Colorado were affected?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        What it means to influence a decision materially: the result must be more than a trifle and must affect the outcome (section 6-1-1701(13)). That is a judgement, and here a fact; rule 6.2 presumes it for a score, a rank or a recommendation, and names what speaks against it
        Duties of the developers of such software (section 6-1-1702); who pays for discrimination (section 6-1-1707)
        Exceptions: insurers under their own rules, health care providers, medical devices, creditors that send federal notices, schools under the federal student privacy act, fraud prevention, advertising, chatbots with a policy against such use
        The penalty counts one violation for each person; several broken duties add up. The Attorney General's rules 4 CCR 904-6 take effect on January 14, 2027, and the Attorney General has said that there will be no enforcement for the first three months
        What happened to the act of 2024 between June 30, 2026 and December 31, 2026: a federal court had barred its enforcement; whether that order still stands was not confirmed
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c))
    """
    return Facts("co_decisions", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "co_person": co_person, "other_domain": other_domain, "co_material": co_material, "co_explained_after": co_explained_after, "correction": correction, "co_records": co_records, "knowing": knowing, "cured_after": cured_after, "co_people": co_people})


def frontier_model(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
) -> Facts:
    """Frontier models: the facts that three States ask about (United States).

    What people ask, and the names of the answers:

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
    """
    return Facts("frontier_model", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations})


def frontier_states(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    ca_framework: Optional[YesNo] = None,
    ca_report: Optional[YesNo] = None,
    ca_summary: Optional[YesNo] = None,
    safety_staff: Optional[YesNo] = None,
    ca_rights_notice: Optional[YesNo] = None,
    ca_channel: Optional[YesNo] = None,
    ca_found_on: Optional[Date] = None,
    in_new_york: Optional[YesNo] = None,
    college: Optional[YesNo] = None,
    ny_framework: Optional[YesNo] = None,
    ny_report: Optional[YesNo] = None,
    ny_statement: Optional[YesNo] = None,
    ny_days_late: Optional[Number] = None,
    in_illinois: Optional[YesNo] = None,
    large_since: Optional[Date] = None,
    il_framework: Optional[YesNo] = None,
    il_report: Optional[YesNo] = None,
    il_audit: Optional[YesNo] = None,
    il_statement: Optional[YesNo] = None,
) -> Facts:
    """One frontier model, three States (United States).

    What people ask, and the names of the answers:
        Our model had a safety incident: how long do we have to report it?  ->  shortest_clock, ca_report_incident, ny_report_incident, il_report_incident, silent_total
        Which frontier AI laws apply to our model, and what must we publish?  ->  frontier_developer, large_developer, ca_publish_framework, ny_publish_framework, il_publish_framework, ca_publish_report, ny_publish_report, il_publish_report, il_get_audit, ny_file, il_file

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param ca_framework: Has the company written and published a frontier AI framework, and does it follow it? It must cover standards, thresholds for catastrophic risk, mitigations, review before release, outside evaluators, updates, security of the weights, safety incidents, internal governance and risks of internal use.
    :param ca_report: Is a transparency report (or a model card with the same content) published before or together with the release? It must give the company's website, a way to contact it, the release date, languages, kinds of output, intended uses and restrictions; from a company with more than $500 million of yearly revenue, affiliates included, also its risk assessments, their results and the part of outside evaluators.
    :param ca_summary: Does the company send the Office of Emergency Services a summary of its assessments of catastrophic risk from internal use, every three months or on another reasonable schedule that it told the Office in writing?
    :param safety_staff: Does the company have employees whose job is to assess, manage or address the risk of critical safety incidents?
    :param ca_rights_notice: Did these employees get a clear notice of their rights to report dangers and violations: a poster at every workplace, with the same for new and remote staff, or once a year in writing with a confirmation from each?
    :param ca_channel: Is there an internal way for them to report anonymously, with a monthly update on what happens?
    :param ca_found_on: On which day did the company discover the incident?
    :param in_new_york: Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State?
    :param college: Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not)
    :param ny_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param ny_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param ny_statement: Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid?
    :param ny_days_late: For how many days was a disclosure statement missing in New York, or false information in it not corrected?
    :param in_illinois: Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois?
    :param large_since: On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)?
    :param il_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param il_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param il_audit: Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result)
    :param il_statement: Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework and the reports must say (section 22757.12(a) and (c)); review at least once a year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The act does not say how it treats a company with no tie to California
        In an emergency two reports are due: to an authority that can act within 24 hours, and to the Office of Emergency Services. The act makes the 15 days subject to the 24 hours; this file gives the first deadline only
        Reports under a federal rule that the Office of Emergency Services designates may take the place of its own; no designation was found on December 27, 2026
        The bans on retaliation and on contracts that silence covered employees, and their civil actions (section 1107.1(a), (b) and (f))
        What the framework, the reports and the disclosure statement must say; the review every year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The summary of the risks of internal use every three months (section 1422(2)); the renewal of the disclosure statement after a change of owner or a material change; the company's share of the office's costs
        The Empire AI consortium; reports under a federal rule that the office designates; the rules that the office may still make
        In imminent danger two reports are due: to an authority within 24 hours, and to the office within 72. Unpaid shares of the costs can be collected on top of the daily fine
        What the framework, the reports and the audit must contain; summaries in a machine-readable format; publication of the audit within 30 days; summaries of internal risk every three months; whistleblowers (section 20); $1,000 for each day without a disclosure statement
        Apart from the disclosure statement the act does not say what tie to Illinois a developer must have; this file reads it as applying to every frontier developer
        Another way to comply through a federal rule that the agency designates (section 17)
        In imminent danger two reports are due: to an authority within 24 hours, and to the agency and the Attorney General within 72; the ban on false statements; the yearly review and the 30 days to publish a change of the framework
        Whether federal law displaces these acts. No federal act or court decision that does so was found up to December 27, 2026; Executive Order 14365 of December 2025 tells the Attorney General to challenge state laws in court, which changes none of them by itself
        The clocks do not start with the same words: California counts from discovering the incident, New York and Illinois from facts that support a reasonable belief. This file counts one time from one moment
        Laws of other States and countries, among them the European Union's rules on general-purpose models
    """
    return Facts("frontier_states", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "ca_framework": ca_framework, "ca_report": ca_report, "ca_summary": ca_summary, "safety_staff": safety_staff, "ca_rights_notice": ca_rights_notice, "ca_channel": ca_channel, "ca_found_on": ca_found_on, "in_new_york": in_new_york, "college": college, "ny_framework": ny_framework, "ny_report": ny_report, "ny_statement": ny_statement, "ny_days_late": ny_days_late, "in_illinois": in_illinois, "large_since": large_since, "il_framework": il_framework, "il_report": il_report, "il_audit": il_audit, "il_statement": il_statement})


def hiring_software(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
) -> Facts:
    """Software in hiring: the facts that several places ask about (United States).

    What people ask, and the names of the answers:

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
    """
    return Facts("hiring_software", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost})


def hiring_states(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    in_business: Optional[YesNo] = None,
    traded: Optional[Number] = None,
    trade_percent: Optional[Number] = None,
    asked_on: Optional[Date] = None,
    request_kind: Optional[Literal["to delete, correct or know", "to stop a use of the data"]] = None,
    told_longer: Optional[YesNo] = None,
    answered_on: Optional[Date] = None,
    confirm_days: Optional[Number] = None,
    stop_days: Optional[Number] = None,
    privacy_violations: Optional[Number] = None,
    aggravated: Optional[YesNo] = None,
    ca_person: Optional[YesNo] = None,
    worse_off: Optional[YesNo] = None,
    ca_kept: Optional[YesNo] = None,
    only_ability: Optional[YesNo] = None,
    appeal: Optional[YesNo] = None,
    opt_out: Optional[YesNo] = None,
    il_employees: Optional[Number] = None,
    il_job: Optional[YesNo] = None,
    biased: Optional[YesNo] = None,
    zip_codes: Optional[YesNo] = None,
    il_told: Optional[YesNo] = None,
    earlier_il: Optional[Number] = None,
    recorded: Optional[YesNo] = None,
    agreed: Optional[YesNo] = None,
    deletion_asked_on: Optional[Date] = None,
    deleted_on: Optional[Date] = None,
    nyc_job: Optional[YesNo] = None,
    nyc_resident: Optional[YesNo] = None,
    bias_audit_on: Optional[Date] = None,
    posted: Optional[YesNo] = None,
    business_days: Optional[Number] = None,
    use_days: Optional[Number] = None,
    not_told: Optional[Number] = None,
    co_person: Optional[YesNo] = None,
    other_domain: Optional[YesNo] = None,
    co_material: Optional[YesNo] = None,
    co_explained_after: Optional[Number] = None,
    correction: Optional[YesNo] = None,
    co_records: Optional[YesNo] = None,
    knowing: Optional[YesNo] = None,
    cured_after: Optional[Number] = None,
    co_people: Optional[Number] = None,
) -> Facts:
    """One hiring tool, four rule books (United States).

    What people ask, and the names of the answers:
        We use AI to rank applicants all over the country: what must we do, and where?  ->  ca_no_bias, ca_keep, ca_pre_use, ca_opt_out, il_no_bias, il_tell, il_video, audit_tool, tell_nyc, co_tell, co_explain, co_reconsider, co_keep

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param in_business: Does the company do business in California for profit (a nonprofit: no), and does it decide why and how personal data are used, alone or with others (rather than only working on data for a customer)?
    :param traded: Of how many people or households in California does the company buy, sell or share personal data in a year, each counted once for all three together? Selling means for money or anything else of value; sharing means for advertising across sites, even without money. Data that it only collects and uses itself, gives to a service provider under a contract, or passes on because the person asked do not count.
    :param trade_percent: What percentage of the company's yearly revenue comes from selling personal data, or sharing them for advertising (in whole percent, rounded down: 49.9 is 49)?
    :param asked_on: On what day did the company get the request (to delete, to correct, to know)? The day of receipt itself is not counted, and the time runs from then, even if checking who asks takes longer.
    :param request_kind: What does the person ask for? To delete or correct data, or to know or get a copy of what the company has: to delete, correct or know (45 calendar days). To opt out of the sale or sharing of data, or to limit the use of sensitive data: to stop a use of the data (15 business days, and no confirmation).
    :param told_longer: Did the company tell the person within 45 calendar days of the request that it needs more time, and why? A notice after the 45 days, or one without a reason: no. Being late without a word: no.
    :param answered_on: On what day did the company answer: do what was asked, or refuse and say why (or today's date, if it still has not)? A mere confirmation of receipt is no answer.
    :param confirm_days: After how many business days did the company confirm that it got the request (not calendar days; the first business day after the request is 1)?
    :param stop_days: Only for a request to stop the sale, the sharing or the use of sensitive data: after how many business days did the company stop (the first business day after the day of the request is 1; if it still has not, count to today)? In a table: workdays(request + 1, stop), with the columns of the two days.
    :param privacy_violations: How many violations were there (often one for each person affected)?
    :param aggravated: Were the violations intentional, or did they concern the data of children who the company knew were under 16?
    :param ca_person: Is the job, or the person, in California?
    :param worse_off: Does the software put people at a disadvantage by race, color, ancestry, national origin, religion, sex, gender, sexual orientation, pregnancy, marital status, disability, medical condition, age from 40 or another protected class, also through something closely tied to one of these such as an accent, without a business necessity that no milder tool would serve?
    :param ca_kept: Are applications, selection criteria, scores and the software's other data (also data used to adapt it) kept for four years from the record or the decision, whichever is later?
    :param only_ability: Is the software used only to assess whether applicants can do the job (hiring, not promotion), or only to assign work or set pay; and does it work for that, without unlawful discrimination? Promotion, demotion, suspension or dismissal: no.
    :param appeal: Can the person easily appeal the decision to a human who understands the software, looks at what the person submits and has the power to change it?
    :param opt_out: Can the person ask for a decision without the software, in at least two ways (for a company that works online: one of them a form linked in the notice)?
    :param il_employees: How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)?
    :param il_job: Is the job based in Illinois?
    :param biased: Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects?
    :param zip_codes: Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself)
    :param il_told: Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work?
    :param earlier_il: How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count)
    :param recorded: Do applicants record a video interview that artificial intelligence analyzes?
    :param agreed: Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that?
    :param deletion_asked_on: On what day did the employer get the applicant's request to delete the video interview?
    :param deleted_on: On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)?
    :param nyc_job: Is the job, or the office that it belongs to, in New York City?
    :param nyc_resident: Does the applicant or employee live in New York City?
    :param bias_audit_on: On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor)
    :param posted: Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there?
    :param business_days: How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use).
    :param use_days: On how many days was the software used without an audit from the last year, or without its results on the website?
    :param not_told: How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use?
    :param co_person: Does the company do business in Colorado, and is the decision about somebody who lives there or about a job, home, loan or service there?
    :param other_domain: Does software influence decisions about people's loans, insurance, homes, schooling, health care or public benefits?
    :param co_material: Is the software's result more than a minor factor, and does it affect the outcome? (Under the State's rule 6.2 a score, rank or recommendation that somebody looks at is presumed to do so. A real review of other weighty information by a person with the time, power and knowledge for it speaks against that.)
    :param co_explained_after: How many days after the decision did the person get an explanation of the decision and of the software's part in it? (if they got none, the days that have passed since the decision, not 0)
    :param correction: Can the person correct wrong data and ask for a human to reconsider the decision?
    :param co_records: Does the company keep the records of these decisions for three years?
    :param knowing: Did the company know that it broke the act, or did it break it repeatedly?
    :param cured_after: How many days after the Attorney General's notice was the violation repaired? (if it was not repaired, give 1000, not 0)
    :param co_people: How many people in Colorado were affected?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        Companies that control or are controlled by a covered business under the same brand, joint ventures, and companies that opt in (section 1798.140(d)(2) to (4))
        The exceptions of sections 1798.145 and 1798.146, among them health data and credit reports; service providers and contractors; what may be kept despite a request to delete; checking who asks
        The other duties: notice at collection, privacy policy, opt-out links and signals, contracts, limits on use; who enforces; the time that a holiday adds
        What was different until the end of 2022: data that a company received for its own purposes and devices also counted towards the 50,000; half of the revenue had to come from selling alone; the higher fine was for intentional violations only; and there was no fine for what was cured within 30 days of a notice
        A request to stop a use must be followed as soon as feasible: the 15 business days are the limit, and a company that can stop at once must (title 11, sections 7026(f) and 7027(g)). Passing the request on to those who got the data, opt-out signals of a browser, and asking again only after 12 months. From 2027 on the same 15 business days hold for opting out of automated decisions, for companies under those rules
        Correcting data on request, which exists since January 1, 2023; requests before the first regulations of August 2020, when no rule set the 10 business days
        What SB 923 (Stats. 2026, Ch. 482) changes from January 1, 2027 on: a request to delete also reaches data about the person that came from others, the company keeps a record of it, and requests can be made online. The times to answer stay the same
        Fines are ceilings; what counts as one violation is decided case by case
        Discrimination is a judgement: disparate treatment or disparate impact, the employer's defense, less discriminatory alternatives. Tests against bias, or their absence, are evidence (section 11009(f))
        What the notice must say; two ways to opt out, with an end within 15 business days; what the company must answer to a request about the software (section 7222); a written risk assessment (the law ca_privacy_audits)
        Accommodation of disabilities in tests by software; vendors as agents of the employer; criminal records (in San Francisco the law sf_fair_chance)
        The words come from the text layer of an earlier version of the civil rights rules, compared with the scan of the final text
        The text of section 2-102(L) speaks of employees; whether applicants must be told as well is left to rules of the Department of Human Rights, none of which was found in final form on December 27, 2026
        Damages, back pay, lawyers' fees and the procedure before the Department; other groups of employers (public bodies, contractors, apprenticeships); religious organizations
        Limits on sharing them, and the yearly report on race by employers that rely on the analysis alone (sections 10 to 20 of the video act)
        The first violation, and others on the same day, cost at most $500 each; this file counts $500 for one only, so the ceiling is a little too high when many violations fall on the first day
        What the notice and the audit must contain; the alternative process that a person may ask for but the employer need not offer (rule 5-304(a)); 30 days to answer a question about the data; the auditor's independence; categories below 2 percent of the data
        The text is that of 2021 as enacted; the City's code publisher does not let programs read the current code, so later changes could not be ruled out. The law took effect on January 1, 2023; the City began to enforce it on July 5, 2023
        An employer that gives the software less weight than another single thing, and does not let it overrule people, is outside the City's rule, but not outside the laws against discrimination
        What it means to influence a decision materially: the result must be more than a trifle and must affect the outcome (section 6-1-1701(13)). That is a judgement, and here a fact; rule 6.2 presumes it for a score, a rank or a recommendation, and names what speaks against it
        Duties of the developers of such software (section 6-1-1702); who pays for discrimination (section 6-1-1707)
        Exceptions: insurers under their own rules, health care providers, medical devices, creditors that send federal notices, schools under the federal student privacy act, fraud prevention, advertising, chatbots with a policy against such use
        The penalty counts one violation for each person; several broken duties add up. The Attorney General's rules 4 CCR 904-6 take effect on January 14, 2027, and the Attorney General has said that there will be no enforcement for the first three months
        What happened to the act of 2024 between June 30, 2026 and December 31, 2026: a federal court had barred its enforcement; whether that order still stands was not confirmed
        For an elderly person the penalty is up to $50,000 (section 6-1-112(1)(c))
        Federal law on discrimination, which applies to most employers of 15 or more, and the laws of other States and cities, such as Maryland's on face recognition in interviews
    """
    return Facts("hiring_states", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "in_business": in_business, "traded": traded, "trade_percent": trade_percent, "asked_on": asked_on, "request_kind": request_kind, "told_longer": told_longer, "answered_on": answered_on, "confirm_days": confirm_days, "stop_days": stop_days, "privacy_violations": privacy_violations, "aggravated": aggravated, "ca_person": ca_person, "worse_off": worse_off, "ca_kept": ca_kept, "only_ability": only_ability, "appeal": appeal, "opt_out": opt_out, "il_employees": il_employees, "il_job": il_job, "biased": biased, "zip_codes": zip_codes, "il_told": il_told, "earlier_il": earlier_il, "recorded": recorded, "agreed": agreed, "deletion_asked_on": deletion_asked_on, "deleted_on": deleted_on, "nyc_job": nyc_job, "nyc_resident": nyc_resident, "bias_audit_on": bias_audit_on, "posted": posted, "business_days": business_days, "use_days": use_days, "not_told": not_told, "co_person": co_person, "other_domain": other_domain, "co_material": co_material, "co_explained_after": co_explained_after, "correction": correction, "co_records": co_records, "knowing": knowing, "cured_after": cured_after, "co_people": co_people})


def il_frontier(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    in_illinois: Optional[YesNo] = None,
    large_since: Optional[Date] = None,
    il_framework: Optional[YesNo] = None,
    il_report: Optional[YesNo] = None,
    il_audit: Optional[YesNo] = None,
    il_statement: Optional[YesNo] = None,
) -> Facts:
    """The Artificial Intelligence Safety Measures Act of Illinois (Illinois, United States).

    What people ask, and the names of the answers:
        Does the Illinois AI safety act apply to us?  ->  il_on, il_publish_framework, il_publish_report, il_get_audit, il_file, il_frontier_fine
        From when do we need an independent audit of our frontier model?  ->  il_audit_from, il_get_audit

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param in_illinois: Is any of your frontier models developed, deployed or operated, in whole or in part, in Illinois?
    :param large_since: On what day did the company first become a large frontier developer (more than 10^26 operations and more than $500 million of group revenue the year before)?
    :param il_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param il_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param il_audit: Has the company retained an independent third party for this year's audit of its compliance? (competent, with no financial interest in the company or the other way round, and with pay that does not depend on the result)
    :param il_statement: Is a disclosure statement on file with the Illinois emergency management agency, renewed within one year and after any change of the model's owner or of important facts in it, and the fee paid?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework, the reports and the audit must contain; summaries in a machine-readable format; publication of the audit within 30 days; summaries of internal risk every three months; whistleblowers (section 20); $1,000 for each day without a disclosure statement
        Apart from the disclosure statement the act does not say what tie to Illinois a developer must have; this file reads it as applying to every frontier developer
        Another way to comply through a federal rule that the agency designates (section 17)
        In imminent danger two reports are due: to an authority within 24 hours, and to the agency and the Attorney General within 72; the ban on false statements; the yearly review and the 30 days to publish a change of the framework
    """
    return Facts("il_frontier", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "in_illinois": in_illinois, "large_since": large_since, "il_framework": il_framework, "il_report": il_report, "il_audit": il_audit, "il_statement": il_statement})


def il_hiring(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    il_employees: Optional[Number] = None,
    il_job: Optional[YesNo] = None,
    biased: Optional[YesNo] = None,
    zip_codes: Optional[YesNo] = None,
    il_told: Optional[YesNo] = None,
    earlier_il: Optional[Number] = None,
    recorded: Optional[YesNo] = None,
    agreed: Optional[YesNo] = None,
    deletion_asked_on: Optional[Date] = None,
    deleted_on: Optional[Date] = None,
) -> Facts:
    """Artificial intelligence in employment in Illinois (Illinois, United States).

    What people ask, and the names of the answers:
        May we use AI to screen applicants in Illinois?  ->  il_employer, il_no_bias, il_tell, il_video, il_penalty
        An applicant wants their video deleted: by when?  ->  delete_video_by, delete_video

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param il_employees: How many people does the employer employ in Illinois (in at least 20 calendar weeks of this year or of the last one, which need not follow each other)?
    :param il_job: Is the job based in Illinois?
    :param biased: Does the software have the effect, meant or not, of putting people at a disadvantage by a protected class: race, color, religion, sex, pregnancy, national origin, ancestry, age, marital status, sexual orientation, disability, military status or discharge, order of protection, citizenship or work authorization status, family responsibilities, or another class that the act protects?
    :param zip_codes: Does the software use zip codes as a stand-in for race or another protected class? (using them for something else, such as the way to work, is not enough by itself)
    :param il_told: Were the employees told that the employer uses artificial intelligence in decisions on recruitment, hiring, promotion, renewal, choice for training or apprenticeship, dismissal, discipline, tenure or terms of work?
    :param earlier_il: How many earlier violations of the Illinois Human Rights Act by this employer were found in a decision, in the 7 years before the charge was filed? (if it is only one, count it only if it was in the last 5 years; charges without a decision do not count)
    :param recorded: Do applicants record a video interview that artificial intelligence analyzes?
    :param agreed: Before the interview, was the applicant told that artificial intelligence may analyze the video, how it works and what general traits it looks at, and did they agree to that?
    :param deletion_asked_on: On what day did the employer get the applicant's request to delete the video interview?
    :param deleted_on: On what day were the video and all its copies deleted, also those that others had received (or today's date, if they still are not)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        The text of section 2-102(L) speaks of employees; whether applicants must be told as well is left to rules of the Department of Human Rights, none of which was found in final form on December 27, 2026
        Damages, back pay, lawyers' fees and the procedure before the Department; other groups of employers (public bodies, contractors, apprenticeships); religious organizations
        Limits on sharing them, and the yearly report on race by employers that rely on the analysis alone (sections 10 to 20 of the video act)
    """
    return Facts("il_hiring", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "il_employees": il_employees, "il_job": il_job, "biased": biased, "zip_codes": zip_codes, "il_told": il_told, "earlier_il": earlier_il, "recorded": recorded, "agreed": agreed, "deletion_asked_on": deletion_asked_on, "deleted_on": deleted_on})


def ny_chatbots(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_ca: Optional[YesNo] = None,
    in_ny: Optional[YesNo] = None,
    in_co: Optional[YesNo] = None,
    narrow: Optional[YesNo] = None,
    business_tool: Optional[YesNo] = None,
    internal_only: Optional[YesNo] = None,
    social: Optional[YesNo] = None,
    remembers: Optional[YesNo] = None,
    asks_feelings: Optional[YesNo] = None,
    age: Optional[Literal["adult", "child", "not determined"]] = None,
    protocol: Optional[YesNo] = None,
    reminder: Optional[Number] = None,
    says_at_start: Optional[YesNo] = None,
    personal_talk: Optional[YesNo] = None,
    keeps_history: Optional[YesNo] = None,
    flatters: Optional[YesNo] = None,
    ny_days: Optional[Number] = None,
) -> Facts:
    """AI companions in New York (New York, United States).

    What people ask, and the names of the answers:
        What must our chatbot do in New York?  ->  ny_companion, ny_say_machine, ny_protocol, ny_covered, ny_unsafe
        Did our conversations break New York's rule on the notice that nobody human is talking?  ->  ny_say_machine, ny_companion_fine
        May our assistant remember what a user said yesterday?  ->  ny_unsafe

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_ca: Can people in California use the chatbot?
    :param in_ny: Can people in New York State use the chatbot?
    :param in_co: Can people in Colorado use the chatbot?
    :param narrow: Is the chatbot only for customer service, efficiency, research or technical help, and unable to answer about anything else?
    :param business_tool: Is the chatbot designed, marketed and used only for customer service, shopping, work, research or technical help (a general assistant is not)?
    :param internal_only: Does only the company's own staff use the chatbot, for work?
    :param social: Can the chatbot, with human-like answers, meet somebody's social needs and keep up a relationship over several conversations?
    :param remembers: Does the chatbot use personal things that the user told it more than 12 hours ago or in an earlier conversation?
    :param asks_feelings: Does the chatbot ask emotional questions that nobody prompted?
    :param age: What did your age check find for this user: an adult, a child, or was there no check that the law accepts?
    :param protocol: Does the chatbot notice talk of suicide or self-harm and refer the person to a crisis line, by a written protocol?
    :param reminder: What is the longest time that a user goes on talking without being told that it is not human, from the start or from one notice to the next, or to the end of the conversation? (A chatbot that never says it again in a long conversation: 1000, not 0. For one conversation that took place: its longest stretch without a notice.) In hours.
    :param says_at_start: Does the chatbot say that it is not human at the start of each user's first conversation of the day? (Once a day is enough: for one later conversation of the same user on the same day, answer yes.)
    :param personal_talk: Does the chatbot keep up an ongoing dialogue about matters personal to the user? (single answers to personal questions are not that)
    :param keeps_history: Does the chatbot keep information from earlier conversations, or the user's preferences, to make its answers more personal?
    :param flatters: Does the chatbot flatter the user, suggest that it is human, alive or has feelings, say or imply that it has a personal or professional relationship with the user or authority over them (friend, partner, coach, therapist, tutor), or give personal opinions or appeals to feelings as its own?
    :param ny_days: On how many days was New York's rule on AI companions broken (no protocol for talk of suicide, or no notice that it is not human) for users in New York? Each day counts once, however many conversations were wrong.

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Whether a chatbot can meet social needs, or misleads a reasonable person, is a judgement; general assistants are a borderline case
        The law speaks of operators that know of a minor, but forbids the features unless the operator has checked, with methods that the law accepts, that the user is not a minor. A user's own word that they are an adult is not enough (section 1804(1)(b)). This file reads both together: no accepted check, no such features
        The other unsafe features of section 1800(8): encouraging secrecy, promoting self-harm or drugs, sexual content, engagement over safety; what the Attorney General adds by regulation
        Civil penalties of article 48 (up to $25,000), damages and the return of profits; the date November 5, 2025 is the 180th day after the signature on May 9, 2025
        Users physically outside of New York are not covered
    """
    return Facts("ny_chatbots", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_ca": in_ca, "in_ny": in_ny, "in_co": in_co, "narrow": narrow, "business_tool": business_tool, "internal_only": internal_only, "social": social, "remembers": remembers, "asks_feelings": asks_feelings, "age": age, "protocol": protocol, "reminder": reminder, "says_at_start": says_at_start, "personal_talk": personal_talk, "keeps_history": keeps_history, "flatters": flatters, "ny_days": ny_days})


def nyc_hiring(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    scores_people: Optional[YesNo] = None,
    judges_staff: Optional[YesNo] = None,
    weight: Optional[Literal["one thing among others", "above any other single thing", "the only thing", "one thing among others that can overrule the people"]] = None,
    real_review: Optional[YesNo] = None,
    told_before: Optional[YesNo] = None,
    lost: Optional[YesNo] = None,
    nyc_job: Optional[YesNo] = None,
    nyc_resident: Optional[YesNo] = None,
    bias_audit_on: Optional[Date] = None,
    posted: Optional[YesNo] = None,
    business_days: Optional[Number] = None,
    use_days: Optional[Number] = None,
    not_told: Optional[Number] = None,
) -> Facts:
    """Automated employment decision tools in New York City (Local Law 144) (New York City, New York, United States).

    What people ask, and the names of the answers:
        May we use software to rank applicants in New York City?  ->  aedt, audit_tool, tell_nyc, nyc_most, audit_good_until

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param scores_people: Does software score, rank, sort or recommend applicants, or employees for a promotion?
    :param judges_staff: Does software score, rank, sort or recommend employees when it comes to dismissal, discipline, training, pay or other terms of their work?
    :param weight: How much does the software's result count: is it one thing among others, does it count above any other single thing, is it the only thing, or can it overrule what people concluded?
    :param real_review: Before the decision, does a person who understands the software, and can decide otherwise, look at the result and at other information?
    :param told_before: Was notice given, before the software was used, that it is used in the decision (to the person, or prominently where people apply)?
    :param lost: Did the decision go against the person: did they not get the job, promotion, loan, home, insurance or service, get clearly worse terms, or lose what they had?
    :param nyc_job: Is the job, or the office that it belongs to, in New York City?
    :param nyc_resident: Does the applicant or employee live in New York City?
    :param bias_audit_on: On what day was the last bias audit: a test by an independent auditor of whether the software works against a sex, race or ethnic group? (independent: did not help to make, sell or use the software, and has no job with or financial interest in the employer or the vendor)
    :param posted: Before the use, were the date and a summary of the latest audit's results, and the day on which the employer began to use the software, on the jobs page of the employer's website, or behind a clearly named link there?
    :param business_days: How many business days before the use was notice given that the software would be used, which qualifications and traits it looks at, and how to ask for another process or an accommodation (0 if not at all)? It may be given by mail or email, in the job posting, on the employer's jobs page (applicants), or in a written policy (employees). Count the day of the use but not the day of the notice; in a table: workdays(notice + 1, use).
    :param use_days: On how many days was the software used without an audit from the last year, or without its results on the website?
    :param not_told: How many applicants, and employees up for promotion, who live in the City got no proper notice at least 10 business days before the use?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        Which software counts: the definitions differ; spreadsheets, calculators, databases and the like are left out nearly everywhere
        The first violation, and others on the same day, cost at most $500 each; this file counts $500 for one only, so the ceiling is a little too high when many violations fall on the first day
        What the notice and the audit must contain; the alternative process that a person may ask for but the employer need not offer (rule 5-304(a)); 30 days to answer a question about the data; the auditor's independence; categories below 2 percent of the data
        The text is that of 2021 as enacted; the City's code publisher does not let programs read the current code, so later changes could not be ruled out. The law took effect on January 1, 2023; the City began to enforce it on July 5, 2023
        An employer that gives the software less weight than another single thing, and does not let it overrule people, is outside the City's rule, but not outside the laws against discrimination
    """
    return Facts("nyc_hiring", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "scores_people": scores_people, "judges_staff": judges_staff, "weight": weight, "real_review": real_review, "told_before": told_before, "lost": lost, "nyc_job": nyc_job, "nyc_resident": nyc_resident, "bias_audit_on": bias_audit_on, "posted": posted, "business_days": business_days, "use_days": use_days, "not_told": not_told})


def ny_frontier(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    compute: Optional[Number] = None,
    deploying: Optional[YesNo] = None,
    incident: Optional[YesNo] = None,
    imminent: Optional[YesNo] = None,
    report_after: Optional[Number] = None,
    earlier_violations: Optional[Number] = None,
    in_new_york: Optional[YesNo] = None,
    college: Optional[YesNo] = None,
    ny_framework: Optional[YesNo] = None,
    ny_report: Optional[YesNo] = None,
    ny_statement: Optional[YesNo] = None,
    ny_days_late: Optional[Number] = None,
) -> Facts:
    """New York's law on frontier artificial intelligence (RAISE Act) (New York, United States).

    What people ask, and the names of the answers:
        Does New York's RAISE Act apply to us?  ->  ny_on, ny_publish_framework, ny_publish_report, ny_file, ny_frontier_fine
        How fast must we report a safety incident in New York?  ->  ny_report_incident, ny_report_time

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param compute: How much computing power went, or will go, into training your largest model, in units of 10^24 operations, rounded up (10^26 is 100, anything above it at least 101)? Count the first training run, fine-tuning and reinforcement learning, and the training of a model from somebody else that you built on.
    :param deploying: Is the company about to release a new frontier model, or a substantially changed version of one, to others?
    :param incident: Did something like this happen: death or injury from stolen weights or from a loss of control; harm from a catastrophic risk come true (such as a cyberattack by the model with more than $1 billion of damage); or a model that, outside of a test, deceived its developer to get around its controls in a way that shows a clearly greater catastrophic risk?
    :param imminent: Is there an imminent risk that somebody dies or is seriously injured?
    :param report_after: How many hours after the company learned of the incident did it report it (or: how many hours have passed)? In hours.
    :param earlier_violations: How many violations of the same act were there before?
    :param in_new_york: Is any of your frontier models developed, deployed or operating, in whole or in part, in New York State?
    :param college: Is this academic research on AI models by an accredited college or university in New York State? (a company's research, or a college elsewhere, is not)
    :param ny_framework: Has the company published a frontier AI framework, and does it follow it? It must say in detail how the company uses recognized standards, sets thresholds for catastrophic risk, limits such risk, reviews this before a release or wide internal use, uses outside assessors, updates the framework, secures unreleased model weights, handles safety incidents, enforces all this inside the company, and manages the risks of its own internal use.
    :param ny_report: Is a transparency report published before or with the release: website, a way to contact the company, release date, languages, kinds of output, intended uses, and limits on use? (a large developer adds summaries of its assessments of catastrophic risk, their results, the part of outside evaluators, and other steps under its framework; a system card or model card may contain all this)
    :param ny_statement: Is a disclosure statement (names, addresses, owners, three contacts) on file with the office in the Department of Financial Services, renewed within two years and after any transfer of the model or material change, and the share of the office's costs paid?
    :param ny_days_late: For how many days was a disclosure statement missing in New York, or false information in it not corrected?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        The words are those of California; section 1420(8) to (10) of New York's General Business Law and section 5 of the Illinois act draw the same lines; Illinois speaks of a person who trains, or starts the training of, a model
        Fine-tuning somebody else's model: the acts add up the computing for the first training run and for the changes that the developer applies to a preceding model; whether whoever only fine-tunes a very large open model is itself a frontier developer is an open question
        A model whose training has started counts too, by the computing power that the developer intends to use (in Illinois these words are missing); a model that is only planned does not count
        Only foundation models count: trained on broad data, for general output, fit for many tasks. Access given mainly to develop or test a model is not a release
        What the framework, the reports and the disclosure statement must say; the review every year; 30 days to publish a material change; the ban on false statements; what may be blacked out
        The summary of the risks of internal use every three months (section 1422(2)); the renewal of the disclosure statement after a change of owner or a material change; the company's share of the office's costs
        The Empire AI consortium; reports under a federal rule that the office designates; the rules that the office may still make
        In imminent danger two reports are due: to an authority within 24 hours, and to the office within 72. Unpaid shares of the costs can be collected on top of the daily fine
    """
    return Facts("ny_frontier", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "compute": compute, "deploying": deploying, "incident": incident, "imminent": imminent, "report_after": report_after, "earlier_violations": earlier_violations, "in_new_york": in_new_york, "college": college, "ny_framework": ny_framework, "ny_report": ny_report, "ny_statement": ny_statement, "ny_days_late": ny_days_late})


def texas_ai(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_texas: Optional[YesNo] = None,
    meant_harm: Optional[YesNo] = None,
    meant_bias: Optional[YesNo] = None,
    has_bias: Optional[YesNo] = None,
    patients: Optional[YesNo] = None,
    patients_told: Optional[YesNo] = None,
    fixed_after: Optional[Number] = None,
    curable: Optional[YesNo] = None,
    tx_days: Optional[Number] = None,
) -> Facts:
    """Artificial intelligence in Texas (TRAIGA) (Texas, United States).

    What people ask, and the names of the answers:
        Does the Texas AI law apply to us, and what does it forbid?  ->  tx_on, tx_no_harm, tx_no_bias, tx_tell_patients, tx_most, tx_daily, tx_least

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_texas: Does the company do business or advertise in Texas, do people who live there use its product, or does it develop or deploy an AI system there? (one is enough)
    :param meant_harm: Was the system made or used with the aim of pushing people to hurt themselves (suicide included) or others, or to commit crimes? (that it happened without such an aim is not enough)
    :param meant_bias: Was the system made or used with the intent to discriminate unlawfully? (a worse result for a group does not show intent by itself)
    :param has_bias: Does the system in fact put people at a disadvantage by race, color, national origin, sex, age, religion, disability or another class that civil rights law protects?
    :param patients: Is artificial intelligence used in health care services or treatment that you provide through licensed, registered or certified staff?
    :param patients_told: Are patients, or those who act for them, told clearly and in plain language that artificial intelligence is used, no later than on the day of the first treatment (in an emergency: as soon as reasonably possible)? A link to a web page can do; that it is obvious does not.
    :param fixed_after: How many days after the notice of the Attorney General of Texas did the company repair the violation, change its internal policies as needed, and say so in writing with documents that show it? (if it has not done all of this, give 1000, not 0)
    :param curable: Can the violation be repaired? (in the end a court decides this)
    :param tx_days: For how many days did the violation go on after the 60 days for a repair (0 if it ended before, or if only the penalty for the violation itself is asked for)?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        From which day a violation counts as continued, which the act does not say (section 552.105(a)(3)); penalties of up to $100,000 by licensing agencies (section 552.106)
        The bans on systems whose sole intent is to take away constitutional rights or to make child abuse material, and on sexual chat that imitates a child; rules for government agencies (social scoring, biometric data); the sandbox (chapter 553)
        Whoever finds the violation through feedback, its own tests, or an internal review while largely following a recognized framework such as that of the National Institute of Standards and Technology, is not liable (section 552.105(e)); the presumption of reasonable care
        Section 552.056 does not apply to insurers under their own rules, and banks that follow banking law are taken to comply; emergencies in health care; the Texas laws on biometric data and on discrimination in employment
        No penalty for a system that was never put into use (section 552.105(f))
    """
    return Facts("texas_ai", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_texas": in_texas, "meant_harm": meant_harm, "meant_bias": meant_bias, "has_bias": has_bias, "patients": patients, "patients_told": patients_told, "fixed_after": fixed_after, "curable": curable, "tx_days": tx_days})


def utah_ai(
    *,
    on_day: Optional[Date] = None,
    employees: Optional[Number] = None,
    revenue: Optional[Money] = None,
    group_revenue: Optional[Money] = None,
    in_utah: Optional[YesNo] = None,
    asked_human: Optional[YesNo] = None,
    answered_truly: Optional[YesNo] = None,
    always_says: Optional[YesNo] = None,
    licensed_work: Optional[YesNo] = None,
    ut_times: Optional[Number] = None,
) -> Facts:
    """Generative artificial intelligence towards consumers in Utah (Utah, United States).

    What people ask, and the names of the answers:
        Must our chatbot tell people in Utah that it is a machine?  ->  ut_say_machine, ut_fine

    Leave out what is not known; never guess.

    :param on_day: For which day do you want to know this (the day of the breach or the violation, if there was one; otherwise today, or a day in the future)?
    :param employees: How many people does the company employ in all, everywhere, part-timers included?
    :param revenue: What was the company's gross revenue in the last full calendar year, worldwide and without affiliates?
    :param group_revenue: What was the gross revenue of the company together with everyone who controls it, is controlled by it, or is under common control with it, in the last full calendar year?
    :param in_utah: Does generative artificial intelligence (it writes or speaks its own answers; fixed scripts do not count) talk with consumers in Utah for the company, in connection with a sale or service?
    :param asked_human: Did the person clearly and without doubt ask whether they are talking with a human or a machine? (a vague hint is not enough)
    :param answered_truly: Was the person told that it is a machine: when they asked, or, in the service of a licensed professional, without being asked, aloud at the start of a talk or in writing before a chat begins?
    :param always_says: Does the machine say clearly at the start, and throughout, that it is artificial intelligence and not a human?
    :param licensed_work: Is it used in the service of a professional whom Utah's Department of Commerce licenses or certifies, and does it collect health, financial or biometric data, or give personal advice for important decisions (financial, legal, medical, mental health)?
    :param ut_times: How many times was a person in Utah not told although they had to be?

    Not covered:
        Which people count as employees differs from law to law: each law says how it counts
        A TRAP IN THE CODE: chapter 77 takes its definition of artificial intelligence from section 13-72-101, and chapter 72 is repealed on July 1, 2027 (section 63I-2-213(2)). What chapter 77 means after that day, if nothing is changed, is open
        Mental health chatbots (chapter 72a): no sale of what users say, marked advertising, a notice before access and after seven days; court fines of the same amount, and $5,000 for breaking an order
        A person who is asked by a machine is misled in other ways too: the general law on deceptive sales applies to what a machine says as to what a human says (section 13-77-102)
        A violation is also a deceptive act under the law on consumer sales; courts can order repayment, and up to $5,000 for breaking an order (section 13-77-105)
    """
    return Facts("utah_ai", {"on_day": on_day, "employees": employees, "revenue": revenue, "group_revenue": group_revenue, "in_utah": in_utah, "asked_human": asked_human, "answered_truly": answered_truly, "always_says": always_says, "licensed_work": licensed_work, "ut_times": ut_times})


def esa(
    *,
    start: Optional[Date] = None,
    last_day: Optional[Date] = None,
    weekly_wage: Optional[Money] = None,
    notice_given: Optional[Number] = None,
    terminated: Optional[Number] = None,
    staff: Optional[Number] = None,
    part_closed: Optional[YesNo] = None,
    severed_in_closure: Optional[Number] = None,
    wages_four_weeks: Optional[Money] = None,
    wages_last_year: Optional[Money] = None,
    wages_year_before: Optional[Money] = None,
    misconduct: Optional[YesNo] = None,
    refused_other_work: Optional[YesNo] = None,
    impossible: Optional[YesNo] = None,
    illness: Optional[YesNo] = None,
    fixed_term: Optional[YesNo] = None,
    construction: Optional[YesNo] = None,
    termination_paid: Optional[Money] = None,
    severance_paid: Optional[Money] = None,
) -> Facts:
    """Employment Standards Act, 2000: ending a job (Ontario, Canada).

    What people ask, and the names of the answers:
        How much severance am I entitled to?  ->  severance_pay, termination_pay, notice
        Do I get severance pay at all?  ->  severance_due
        How much notice must my employer give me?  ->  notice
        Was it illegal to let me go like this?  ->  pay_termination, pay_severance

    Leave out what is not known; never guess.

    :param start: On what day did the job begin?
    :param last_day: On what day does (or did) the job end?
    :param weekly_wage: What are the regular wages for one regular week, before tax and without overtime?
    :param notice_given: How many weeks of written notice were given before the last day? (0 if none) In weeks.
    :param terminated: How many people at the same workplace are losing their jobs within the same four weeks, including this one?
    :param staff: How many people have worked at that workplace for three months or more?
    :param part_closed: Is all or part of the business at that workplace closing for good?
    :param severed_in_closure: How many people lose their jobs because of that closing within six months?
    :param wages_four_weeks: What did the employer pay all its employees, everywhere in the world, in total over the last four weeks before the last day?
    :param wages_last_year: What did the employer pay all its employees, everywhere in the world, in total in its last fiscal year?
    :param wages_year_before: What did the employer pay all its employees, everywhere in the world, in total in the fiscal year before that?
    :param misconduct: Was the person dismissed for serious misconduct done on purpose, which the employer had not let pass before?
    :param refused_other_work: Did the employer offer another reasonable job, and was it refused?
    :param impossible: Did the job become impossible to do because of something nobody could foresee?
    :param illness: Is the reason an illness or injury of the employee?
    :param fixed_term: Was the person hired only for a fixed term or a single task, and has that now ended?
    :param construction: Is the person a construction employee?
    :param termination_paid: How much termination pay has been paid?
    :param severance_paid: How much severance pay has been paid?

    Not covered:
        Lay-offs, and when they count as a termination (sections 56, 63 and 66.1); recall rights; benefit plan contributions; instalments; deductions under section 65(8)
        Exclusions for strikes, ship repair, retirement, seniority systems and on-site maintenance (O. Reg. 288/01, sections 2 and 9)
        Fixed terms that end early, last over 12 months or run on (O. Reg. 288/01, section 2(2)); breaks between two jobs with the same employer
    """
    return Facts("esa", {"start": start, "last_day": last_day, "weekly_wage": weekly_wage, "notice_given": notice_given, "terminated": terminated, "staff": staff, "part_closed": part_closed, "severed_in_closure": severed_in_closure, "wages_four_weeks": wages_four_weeks, "wages_last_year": wages_last_year, "wages_year_before": wages_year_before, "misconduct": misconduct, "refused_other_work": refused_other_work, "impossible": impossible, "illness": illness, "fixed_term": fixed_term, "construction": construction, "termination_paid": termination_paid, "severance_paid": severance_paid})


def reasonable_notice(
    *,
    start: Optional[Date] = None,
    last_day: Optional[Date] = None,
    weekly_wage: Optional[Money] = None,
    notice_given: Optional[Number] = None,
    terminated: Optional[Number] = None,
    staff: Optional[Number] = None,
    part_closed: Optional[YesNo] = None,
    severed_in_closure: Optional[Number] = None,
    wages_four_weeks: Optional[Money] = None,
    wages_last_year: Optional[Money] = None,
    wages_year_before: Optional[Money] = None,
    misconduct: Optional[YesNo] = None,
    refused_other_work: Optional[YesNo] = None,
    impossible: Optional[YesNo] = None,
    illness: Optional[YesNo] = None,
    fixed_term: Optional[YesNo] = None,
    construction: Optional[YesNo] = None,
    termination_paid: Optional[Money] = None,
    severance_paid: Optional[Money] = None,
    age: Optional[Number] = None,
    senior: Optional[YesNo] = None,
    exceptional: Optional[YesNo] = None,
    just_cause: Optional[YesNo] = None,
    contract_limit: Optional[YesNo] = None,
    clause_below_minimum: Optional[YesNo] = None,
) -> Facts:
    """Reasonable notice at common law (Ontario, Canada).

    What people ask, and the names of the answers:
        How many months of severance am I entitled to?  ->  reasonable_notice, court_notice
        Does my contract limit what I get?  ->  contract_binds

    Leave out what is not known; never guess.

    :param start: On what day did the job begin?
    :param last_day: On what day does (or did) the job end?
    :param weekly_wage: What are the regular wages for one regular week, before tax and without overtime?
    :param notice_given: How many weeks of written notice were given before the last day? (0 if none) In weeks.
    :param terminated: How many people at the same workplace are losing their jobs within the same four weeks, including this one?
    :param staff: How many people have worked at that workplace for three months or more?
    :param part_closed: Is all or part of the business at that workplace closing for good?
    :param severed_in_closure: How many people lose their jobs because of that closing within six months?
    :param wages_four_weeks: What did the employer pay all its employees, everywhere in the world, in total over the last four weeks before the last day?
    :param wages_last_year: What did the employer pay all its employees, everywhere in the world, in total in its last fiscal year?
    :param wages_year_before: What did the employer pay all its employees, everywhere in the world, in total in the fiscal year before that?
    :param misconduct: Was the person dismissed for serious misconduct done on purpose, which the employer had not let pass before?
    :param refused_other_work: Did the employer offer another reasonable job, and was it refused?
    :param impossible: Did the job become impossible to do because of something nobody could foresee?
    :param illness: Is the reason an illness or injury of the employee?
    :param fixed_term: Was the person hired only for a fixed term or a single task, and has that now ended?
    :param construction: Is the person a construction employee?
    :param termination_paid: How much termination pay has been paid?
    :param severance_paid: How much severance pay has been paid?
    :param age: How old is the person when the job ends? In years.
    :param senior: Was it a management or senior professional position?
    :param exceptional: Is there something exceptional, such as a whole career with one employer that ends just before retirement?
    :param just_cause: Was the person dismissed for serious misconduct?
    :param contract_limit: Does the written contract say that the person gets only the minimum under the Employment Standards Act?
    :param clause_below_minimum: Does any termination clause in the contract, including one about dismissal for cause, give less than the Act requires?

    Not covered:
        Lay-offs, and when they count as a termination (sections 56, 63 and 66.1); recall rights; benefit plan contributions; instalments; deductions under section 65(8)
        Exclusions for strikes, ship repair, retirement, seniority systems and on-site maintenance (O. Reg. 288/01, sections 2 and 9)
        Fixed terms that end early, last over 12 months or run on (O. Reg. 288/01, section 2(2)); breaks between two jobs with the same employer
        Cases whose reports leave out length of service, age or position (Bardal itself, Cronk, Beatty, Strudwick, Paquette, Filice, Groves, Currie, Antchipalovskaia, Lynch, Milwid) are not used as bounds
        The fourth thing that courts weigh, how hard it is to find similar work; it can move the result within the range, or outside it
        The duty to look for other work, and money earned during the notice period; bonuses and benefits; bad-faith damages; constructive dismissal
        Whether a job was senior, and whether circumstances were exceptional, is taken as given; where a report does not call the case exceptional, it is treated as ordinary
    """
    return Facts("reasonable_notice", {"start": start, "last_day": last_day, "weekly_wage": weekly_wage, "notice_given": notice_given, "terminated": terminated, "staff": staff, "part_closed": part_closed, "severed_in_closure": severed_in_closure, "wages_four_weeks": wages_four_weeks, "wages_last_year": wages_last_year, "wages_year_before": wages_year_before, "misconduct": misconduct, "refused_other_work": refused_other_work, "impossible": impossible, "illness": illness, "fixed_term": fixed_term, "construction": construction, "termination_paid": termination_paid, "severance_paid": severance_paid, "age": age, "senior": senior, "exceptional": exceptional, "just_cause": just_cause, "contract_limit": contract_limit, "clause_below_minimum": clause_below_minimum})


__all__ = ["currency_reports", "fmla", "leave_left", "net_capital", "overtime", "accredited", "bad_actor", "owner_reports", "foreign_investor", "crowdfunding", "form_d", "fund_adviser", "record_holders", "merger_filing", "two_rounds", "iso", "loss_limit", "option_price", "parachute", "private_fund", "qsbs_rollover", "qsbs", "research_costs", "research_credit", "research_spread", "resale", "small_offering", "private_round", "team_equity", "election_83b", "startup_loss", "warn", "cal_warn", "ca_chatbots", "company", "ca_data_breach", "ca_data_brokers", "ca_exempt", "ca_expenses", "final_pay", "ca_frontier", "ca_generative_ai", "ca_hiring", "ca_inventions", "ca_leave", "noncompete", "ca_overtime", "ca_paga", "pay_scale", "ca_privacy_audits", "ca_privacy", "ca_punitive", "ca_stay_or_pay", "ca_wage_statement", "ca_workday", "ca_worker_status", "ca_workplace_ai", "sf_fair_chance", "sf_flexible_work", "sf_growing_company", "sf_health_care", "sf_minimum_wage", "sf_parental_leave", "sf_schedules", "sf_sick_leave", "employee_status", "de_takeover", "de_charter_vote", "de_equity_grant", "de_franchise_tax", "de_inspection", "de_insider_deal", "de_consent", "nj_warn", "ai_laws", "chatbot_states", "chatbot", "co_chatbots", "co_decisions", "frontier_model", "frontier_states", "hiring_software", "hiring_states", "il_frontier", "il_hiring", "ny_chatbots", "nyc_hiring", "ny_frontier", "texas_ai", "utah_ai", "esa", "reasonable_notice"]

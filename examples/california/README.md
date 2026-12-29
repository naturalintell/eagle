# Two stories from San Francisco

Both companies are invented. Each command below runs as it stands from the root of the repository, and
[tests/california_test.py](../../tests/california_test.py) runs them all and checks the lines shown here. This is
information, not legal advice.

## An AI startup grows

Four people build a model that makes images. [startup-growth.json](startup-growth.json) has their plan: the launch, the day on
which an act of the State changes, their growth, and the books of 2027. Nothing is prepared yet, so the plan shows what each step
brings and on which day.

```bash
.lake/build/bin/eagle path sf_growing_company examples/california/startup-growth.json
```

```text
BREACH on 2026-09-01: the company must publish what data trained the system
BREACH on 2026-09-30: the company must put a hidden mark into every picture, video and sound that its system makes
BREACH on 2026-10-01: criminal records may be looked at only after a conditional offer
BREACH on 2027-01-04: every job posting must show the pay range
BREACH on 2027-04-01: the company must spend the City's rate on health care
BREACH on 2028-01-03: the company must be able to answer requests about personal data
BREACH on 2028-03-01: the company must file the yearly pay data report
```

The launch matters more than the size: the first three duties arrive with four people and no revenue. Two of them come four weeks
after the launch, because until September 29, 2026 the act on marks reached only systems with more than a million users in a
month. The size of the next step can be read off as well. In 2027 the City's health care rule costs 99 people $610,964.64 a year, and
100 people $926,736:

```bash
.lake/build/bin/eagle ask sf_growing_company on_day=2027-06-01 nonprofit=no employees=100 weekly_persons=100 care_bill
```

```text
SETTLED  care_bill: the City's health care spending in a year if everybody works full time in the City is $926,736.
```

One question covers the laws on artificial intelligence of seven places. It answers before everything is known, and says what to ask
next:

```bash
.lake/build/bin/eagle ask ai_laws on_day=2027-01-01 makes_genai=yes in_ca=yes in_ny=yes social=yes business_tool=no internal_only=no compute=0 how_many
```

```text
RANGE  how_many: the number of these AI laws that apply is between 3 and 11, as long as nothing unusual is the case (see TAKEN AS USUAL: only_games).
```

## An engineer's last month

A software engineer in San Francisco earns $125,000 a year and leaves at the end of January 2027.

**New Year's Day.** In 2026 the salary was above the line of the software exemption, so there was no overtime. On January 1, 2027 the
line moved to $127,108.34, and nobody raised the salary.

```bash
.lake/build/bin/eagle ask ca_exempt ex_year=2026 software_work=yes highly_skilled=yes office_work=no by_the_hour=no 'year_salary=$125,000' 'month_salary=$10,416.67' ca_is_exempt
```

```text
SETTLED  ca_is_exempt: the employee is exempt from overtime in California.
```

```bash
.lake/build/bin/eagle ask ca_exempt ex_year=2027 software_work=yes highly_skilled=yes office_work=no by_the_hour=no 'year_salary=$125,000' 'month_salary=$10,416.67' 'usual_week=50 hours' ca_is_exempt salary_overtime
```

```text
SETTLED  ca_is_exempt: the employee is owed overtime in California.
SETTLED  salary_overtime: the overtime pay for a year on top of the salary is $46,875.
```

The missing raise is $2,108.34 a year. The overtime for weeks of 50 hours is $46,875. (That the work is not “office work” with
independent judgment is a judgment about the job: somebody else could read it differently, and then the lower line for managers
and professionals counts.)

**A long day.** Eleven hours before a release, with lunch and three rest breaks, but no second meal. An hour is worth $60.10.

```bash
.lake/build/bin/eagle ask ca_workday 'worked=11 hours' meal_1=yes meal_2=no meal_2_waived=no rests=3 'day_rate=$60.10' day_due
```

```text
SETTLED  day_due: the pay due for the day is $811.35, as long as nothing unusual is the case (see TAKEN AS USUAL: second_call).
```

**The phone.** Half of a $90 phone bill was for being on call.

```bash
.lake/build/bin/eagle ask ca_expenses 'spent=$90' for_work=yes private_too=yes work_percent=50 spent_on=2027-01-04 owed
```

```text
SETTLED  owed: the amount that the employer must repay is $45.
```

**The side project.** Written at night on the engineer's own laptop. That is not enough for an answer, and Eagle says which question
decides:

```bash
.lake/build/bin/eagle ask ca_inventions clause=yes own_time=yes own_means=yes clause_reaches
```

```text
OPEN  clause_reaches: it is open whether the assignment clause can reach the invention.
- related (yes or no): When the idea came up or first worked, was it related to what the employer does, or to research or development it was doing or could show it was planning?
```

**The sign-on bonus.** The contract of February 2026 says that it must be paid back. The new law on such clauses was moved to contracts
made from January 1, 2027, so it does not help here. (Whether the clause holds under other law is not covered.)

```bash
.lake/build/bin/eagle ask ca_stay_or_pay made_on=2026-02-02 pay_on_leaving=yes 'kind=a bonus that is not tied to performance' clause_void
```

```text
SETTLED  clause_void: the pay-back clause is not void under this law.
```

**The non-compete.** It is void, wherever and whenever it was signed (section 16600.5 of the Business and Professions Code).

```bash
.lake/build/bin/eagle ask noncompete restrains=yes employment=yes business_sold=no partnership=no company_member=no void
```

```text
SETTLED  void: the restraint is void.
```

**The last pay.** With two weeks of notice it was due on the last day, January 29. It came on February 12.

```bash
.lake/build/bin/eagle ask final_pay dismissed=no ended=2027-01-29 'quit_notice=14 days' paid_on=2027-02-12 days_late
```

```text
SETTLED  days_late: the days that the final wages were late is 14 days.
```

The penalty is a day's pay for each of these days, up to 30: at $480.80 a day it is $6,731.20. It is owed only if the employer had no
good reason in good faith to pay late, and it stops when the person sues.

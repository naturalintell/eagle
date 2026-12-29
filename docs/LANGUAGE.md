# Writing law in Eagle

A law file is plain text. It lists its sources, the facts it needs, what it concludes from them, and what it leaves out.
Read `law/us-ca/final-pay.law` for a full example. Every word below is part of the language; line breaks are free.

```
law late_paycheck "Pay for a last paycheck that comes late" of "California, United States".

source labor "Labor Code, sections 201 to 203" url "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml?lawCode=LAB&sectionNum=201." file "sources/us-ca/labor-201-203.txt".

fact dismissed "the employer ended the job" or "the employee quit" : yes or no, ask "Did the employer end the job?".
fact days_late "the days that the last wages were late" : days, ask "How many days late was the last paycheck?".
fact daily_wage "the wages for one day" : money, ask "What does this person earn in one day?".
fact wilful "the employer wilfully failed to pay on time" or "the employer did not wilfully fail to pay on time" : yes or no, ask "Did the employer know that the wages were due, and not pay them?".

define penalty "the penalty owed for paying late" : money.
  §203(a) of labor "the wages of the employee shall continue as a penalty from the due date thereof at the same rate until paid or until an action therefor is commenced; but the wages shall not continue for more than 30 days"
    is [daily_wage * number of days in lesser of days_late and 30 days] if wilful.
  otherwise is $0.

duty pay_at_once "the employer must pay the last wages on the day the job ends" or "the employer has more time to pay the last wages"
  must be done: days_late = 0 days.
  §201(a) of labor "If an employer discharges an employee, the wages earned and unpaid at the time of discharge are due and payable immediately"
    yes if dismissed.
  otherwise no.

claim cap "The penalty is never more than 30 days of wages" : then penalty <= [30 * daily_wage].

question "My last paycheck came late. What am I owed?" answers penalty, pay_at_once.

omits "Employees who quit, whose wages are due within 72 hours, and a lawsuit that stops the penalty".
```

## Items

| Item | Form |
| --- | --- |
| law | `law id "title" of "place".` then optionally `uses other_law, another.` to build on other files |
| source | `source id "title" url "…" file "…".` The file holds the official text; every quote must occur in it |
| case | `case id "name" cited "…" court "…" decided 1999-01-07 url "…" file "…".` |
| fact | `fact name "phrase" : type, ask "question".` |
| rolling fact | `fact losses "…" : count within any 90 days, ask "…".` In a plan, events are added up over a moving window |
| given | `given "what is always true": condition.` |
| usually | `usually "what is so unless somebody says otherwise": not called_back.` One value of one fact, also `x = $0` or `x is "…"`. An answer takes it when nobody mentions the fact, and says so; `null` keeps the fact open; `rule` never takes it. `usually "…": not by_the_hour or duty is "none of these".` takes it only for those of whom somebody said that they are paid by the hour |
| define | `define name "phrase" : type.` then clauses, then `otherwise value.` |
| highest, lowest | like `define`, but of all the clauses that apply, the highest (or lowest) value governs (below) |
| dated by | `dated by fact_name.` names the date that decides which version of the law applies (below) |
| table | an amount that changes on certain dates, each line with its own quote (below) |
| schedule | an amount in brackets, like a tax (below) |
| for each, total | rules for each member of a list, and what they add up to (below) |
| duty | `duty name "phrase"` then `must be done: condition.` or `must not be done: condition.`, then clauses that say when it applies, then `otherwise no.` |
| right, power, permission, exemption, penalty, effect, procedure, meaning | what the law gives, allows, imposes or defines, with the person it is about (see “Legal elements”) |
| judge | a value that a court decides, bounded by past cases (below) |
| overruled | a past case that is no longer followed, from a certain day (below) |
| claim | `claim id "text" : when condition, then condition.` or `claim id "text" : then condition.` It is proved or refuted |
| question | `question "What people ask" answers name, name.` |
| omits | `omits "what this file leaves out".` It is repeated with every answer |
| comment | `-- to the end of the line` |

A phrase is a noun phrase in the singular for an amount ("the severance pay owed") and a sentence for a yes-or-no value
("severance pay is due"). Give the opposite sentence with `or "…"`. Phrases must differ from each other, and may not
hold quotation marks, brackets, or a comma or full stop before a space. The prose form is made of them.

**Types.** `yes or no`, `count`, `money`, `date`, `days`, `weeks`, `months`, `years`, `hours`, `minutes`, `percent`,
`one of "a" or "b" or "c"`. Days and weeks are one kind, months and years another; the two do not mix.

## Clauses

```
§pin of source "words quoted from the source"
  despite §earlier, §another:
  yes if condition.
```

- The result is `yes`, `no`, `is <amount>`, or `nothing` (the clause only switches others off).
- `despite` names clauses **above** it that it overrides when it applies. This is how exceptions are written.
- `always` in place of `if …` means without condition; then there is no `otherwise`.
- `otherwise silent.` says that the law gives no answer. The checker then looks for a situation in which that happens.
- If two clauses apply, neither overrides the other and they differ, the law contradicts itself. The checker looks for that too.
- A clause can hold for a time only: `§2 of act "words", from 2007-12-20, before 2023-04-10: is 60 days if …` (below).
- If you do not have the official words, leave the quote empty: `§203(a) of labor ""`. Never fill in words of your own. Answers then name the
  provision without quoting it, and `check` lists it as `NOT QUOTED`. A quote that is there must occur in the source.
- The same provision can be used twice with different pins: `§2102(d)` and `§2102(d)(layoff)`.

## Legal elements

```
right unpaid_leave "the employee has a right to unpaid leave" or "the employee has no right to unpaid leave"
  held by "an eligible employee" against "the employer".
  must be done: leave_granted.
  §2612(a)(1) of s2612 "an eligible employee shall be entitled to a total of 12 workweeks of leave during any 12-month period"
    yes if eligible.
  otherwise no.
```

| Kind | Use it for | Whose it is | Act (optional) |
| --- | --- | --- | --- |
| `right` | what somebody can claim | `held by "…"`, optionally `against "…"` | `must be done: condition.` |
| `power` | what somebody can demand, order or decide | `held by "…"`, optionally `against "…"` | `may be done: condition.` |
| `permission` | what somebody may do | the same | `may be done: condition.` |
| `exemption` | what somebody is excused from | the same | `may be done: condition.` |
| `penalty` | what follows a violation | `for "…"`, optionally `toward "…"` | none |
| `effect` | what the law says becomes of something | the same | none |
| `procedure` | a step that is open or required, such as a lawsuit | the same | none |
| `meaning` | whether a term of the law covers this situation | `of "the term"` | none |

- Each is a yes-or-no value: whether the right, the power, … exists in this situation. Clauses, `despite`, dates and `otherwise` work as in
  `define`, and other rules use its name like any yes-or-no value.
- What a duty requires is a `duty`. An amount, such as the size of a penalty, is a `define` of its own.
- The act of a right is what the other side must do; for something it must leave alone write `must be done: not condition.` A right with an
  act is also a duty of the other side: `breach of unpaid_leave`, plans, and `unpaid_leave broken` in a rule or a table work as for a duty.
- `check` compares the acts of all rules, also those of the laws in `uses`:
  - `PERMITTED AND PROHIBITED`: a power, permission or exemption allows an act that a duty or a right prohibits, and both apply. It is
    reported if whoever does the one always does the other, or if the prohibition looks at nothing but the allowed act and what decides
    whether the two apply. “May drive” and “must not drive drunk” is a limit and no conflict.
  - `REQUIRED AND PROHIBITED`: two duties or rights apply that cannot both be kept.
  - Each comes with a situation. If the conditions of the clauses exclude it, nothing is reported. Where the law resolves the conflict, write
    that with `despite`: `despite §2614(a)(1): no if key_employee.`

`law/us/fmla.law` uses all eight.

## Conditions and amounts

- `and`, `or`, `not`. Do not mix `and` with `or` without round brackets.
- `<`, `<=`, `=`, `!=`, `>=`, `>`; for dates `before`, `on_or_before`, `on_or_after`, `after`; for options `x is "a"`, `x is not "a"`.
- `breach of duty_name` is true when that duty applies and is not kept.
- Arithmetic is always in square brackets, two at a time: `[a + b]`, `[a - b]`, `[a * b]`, `[[a + b] - c]`.
- `1/12 of x`, `33 percent of x`, `lesser of a and b`, `greater of a and b`.
- A product or fraction that may not come out whole must be rounded: `rounded down`, `rounded up`, `rounded nearest`. A half goes up:
  0.5 becomes 1, and -0.5 becomes 0.
- `months from date1 to date2` counts completed months. `[date + 3 days]` and `[date + 2 months]` move a date.
- `number of weeks in x` turns a length of time into a number, to multiply by.
- Literals: `$1,200.50`, `5 years`, `60 days`, `33 percent`, `2024-03-31`, `50`.

Write a cap as `lesser of … and …`; the engine can then prove things about it that it could not from two clauses.

## Time

A law changes. Name the date that decides, and give each version its days:

```
dated by work_day.

table federal_minimum "the federal minimum wage for one hour" : money.
  from 2008-07-24: $6.55, §206(a)(1)(B) of flsa206 "$6.55 an hour, beginning 12 months after that 60th day".
  from 2009-07-24: $7.25, §206(a)(1)(C) of flsa206 "$7.25 an hour, beginning 24 months after that 60th day".
```

- `dated by` names a fact of the type `date`. A file has one.
- A line of a `table` holds until the next line begins. The oldest comes first. Give the last line an end if you know only that much:
  `from 2027-01-01, before 2028-01-01: $17.40, …`. Outside its lines a table is silent.
- A clause takes `from date`, `before date` or both, after its quote.
- An answer says which version it used. `check` says for which days there is no version (`NO VERSION`). At the ends of what you wrote that is
  to be expected; between two versions it is a hole.
- In a plan, each day is judged by the version of that day.
- A `given` about one date and nothing else says for which time the whole file holds. A plan that goes past it leaves the duties of that file
  open and says so.

## Federal, state and city law together

`uses other_law, another.` after the first line builds on other files. Their facts and conclusions have the same names here. If two files
use one name, write `law_name.name`.

Where the law that protects more governs, say so with `highest` (or `lowest`), and quote the provision that makes it so:

```
highest minimum_wage "the lowest wage allowed for one hour" : money.
  because §218(a) of flsa218 "No provision of this chapter or of any order thereunder shall excuse noncompliance with any Federal or State law or municipal ordinance establishing a minimum wage higher than the minimum wage established under this chapter".
  §206(a)(1) of flsa206 "Every employer shall pay to each of his employees who in any workweek is engaged in commerce or in the production of goods for commerce"
    is federal_minimum always.
  §1182.12 of dir "Most employers in California are subject to both the federal and state minimum wage laws."
    is state_minimum if in_california.
```

Two clauses that give different values are no contradiction here. The answer says which one governs and which others apply. A clause that is
preempted is taken out with `despite`, as anywhere else. A claim can compare the layers: `then state_minimum >= federal_minimum`. The whole
file is `examples/minimum-wage.law`.

## Schedules

```
schedule tax "the tax of an unmarried person" on taxable_income, rounded nearest.
  over $0: 10 percent of excess, §1(j)(2)(C) of irc "Not over $9,525 10% of taxable income.".
  over $9,525: $952.50 plus 12 percent of excess, §1(j)(2)(C) of irc "Over $9,525 but not over $38,700 $952.50, plus 12% of the excess over $9,525.".
```

- `on` names an amount of money. Limits and first amounts are money, or names, such as a `table` with the amount of each year.
- Without a first amount, a line begins with what the lines before it reach.
- The result is rounded once, to the cent. What is below the first limit counts as the first limit.
- `check` proves that the lines fit together: more never owes less, and no cent of income costs more than the highest rate. If they do not, it
  shows where the amount drops or jumps.

`examples/income-tax-2018.law` has two whole tables and asks whether two people ever pay more because they are married.

## Lists

```
for each employee "the employees of the year", ask "Who worked here this year, and what was each of them paid?".

fact pay "the pay of the employee for the year" : money, ask "What was the employee paid?".

define wages "the wages of the employee that are taxed" : money.
  §3306(b)(1) of terms "…"
    is lesser of pay and $7,000 always.

total all_wages "the total wages of the year" : money of wages, §3301 of rate "the total wages (as defined in section 3306(b)) paid by such employer during the calendar year".
```

- The facts and rules between `for each` and the first `total` are about one member. `total` adds up over all of them; of a yes-or-no value it counts.
- Give the list as a fact: `"employee": [{"name": "Ana", "pay": "$9,000"}, {"pay": "$4,000"}]`, at most 100 members. It is taken to be complete
  unless it ends with `"more"`. One member's values are then called `pay[1]`, `pay[2]` in the answer.
- Without the list, the total is open. What all those who are not listed add is the fact `all_wages.others`.
- A claim between `for each` and `total` is about any one member. A claim about totals is proved for lists of every length.
- A total that is open needs values that cannot be below zero. If Eagle cannot see that, write `greater of … and $0`.
- Not possible: a rule about two members at once, the highest of a list, and a list inside a list.

## Past cases

```
judge exceeds "the person exceeded authorized access" or "the person did not exceed authorized access" : yes or no.
  §1030(e)(6) of cfaa "the term “exceeds authorized access” means to access a computer with authorization and to use such access to obtain or alter information in the computer that the accesser is not entitled so to obtain or alter".
  weighs off_limits up, forbidden_purpose up.
  past john: no, yes; gives yes.
  past nosal: no, yes; gives no.
  past van_buren: no, yes; gives no.

overruled john by van_buren "It does not cover those who, like Van Buren, have improper motives for obtaining information that is otherwise available to them.".
```

`weighs` lists the factors, each with the direction (`up` or `down`) in which it pushes the result. Each past case gives its factors in
that order. A past case that was no stronger than yours on every factor sets a floor for you, and one that was no weaker
sets a ceiling. Write `gives floor 24 months` or `gives ceiling 24 months` if the case only shows one side. Only use a case whose report
states every factor.

**Which cases bind.** Eagle reads the court from the `case` line. The Supreme Court binds every court. A federal court of appeals binds
itself and the district courts of its circuit. The highest court of a State binds the courts of that State and, on the law of that State, the
federal courts too. A State's court of appeal binds its trial courts. A trial court binds nobody. A case that does not bind is still shown.
This is a simplification: decisions of a full court (en banc), unpublished decisions and local rules are not told apart, and the Federal
Circuit binds only itself here, although every district court must follow it in patent cases.

- `forum` in a question (`--forum "Ninth Circuit"`, or a State, or `N.D. Cal.`) says where it comes up. Without it, an answer gives what holds
  everywhere, and lists the courts that differ: a circuit split.
- `as_of` looks at a day in the past. Later decisions do not count then.
- `overruled a by b "words".` ends the force of `a` on the day of `b`, or on another day: `…, from 2021-06-03`. If only one side of it was given up, add
  `, as floor` or `, as ceiling`.
- Where two past cases that bind the same court contradict each other, the higher court prevails. Between equals neither binds, and the
  answer says so.

The whole file is `examples/computer-access.law`.

## Asking

- **Facts and guesses.** What a person stated goes in `facts`, what you assume goes in `guesses`. An answer that depends on a guess is marked `GUESSED`.
- **Ranges.** A fact can be a range: `>= 100`, `60 days..90 days`. An amount must be written properly: `$1,200.50`, and dates as `2026-03-31`.
- **Conclusions.** A conclusion that nobody disputes can be given by its name like a fact. It is then taken as given and not worked out.
- **`quick`** gives a first range without proofs and without a list of what to ask. It is right, but may be wider than it has to be.
- **Plans.** An event has `on`, `what`, and `add` or `set`. `add` works on facts that count or measure, and not on conclusions. A rolling
  count that you do not give starts at nothing, and the answer says so.
- **Causes.** For each breach a plan shows every smallest set of events that was enough, up to six events in a set. “Without it, no breach” is a
  but-for cause, and it is proved. If two sets were each enough, both are causes, and often no event is a but-for cause: leaving out one of
  them does not help. `proofs: true` gives the certificates.

## How to turn a statute into a file

1. Save the official text under `sources/` and declare it with `source`.
2. List what has to be known as facts, each with a question that a person without legal training can answer.
3. Go through the provisions in order. One clause for one provision, quoting the words that make the rule.
4. Write exceptions as clauses with `despite`, after what they except.
5. Say with `omits` what you left out. This matters as much as the rest.
6. Compile. Read the prose that comes back next to the official text: it is a faithful image of the code.
7. Check. Look at every gap and conflict, and decide whether it is in the law or in your file.
8. Add claims that must be true if you understood the law, and see whether they are proved.
9. Ask from which day the text applies, and in which State. Write both into the file.

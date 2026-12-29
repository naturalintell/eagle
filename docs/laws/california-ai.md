# Work, privacy and artificial intelligence: California, San Francisco and five other places

49 files with some 460 provisions, 102 questions and 39 court decisions, as the law stood on December 27, 2026, with the changes already
enacted for later dates. Of 145 claims about them, 119 are proved and 26 are refuted with an example. This is information, not
legal advice. What each one leaves out is in its `omits` lines, and every answer repeats them.

Start with [the two stories](../../examples/california/README.md), or ask:

```bash
.lake/build/bin/eagle laws "software salary"
```

## What is there

| Law | Files |
| --- | --- |
| Hours and pay | `ca_workday`, `ca_overtime`, `ca_exempt`, `ca_wage_statement`, `final_pay`, `ca_expenses`, `sf_minimum_wage`, `sf_schedules` |
| Who counts as an employee | `ca_worker_status` |
| Leave and care | `ca_leave`, `sf_sick_leave`, `sf_parental_leave`, `sf_health_care`, `sf_flexible_work` |
| Hiring and leaving | `pay_scale`, `sf_fair_chance`, `noncompete`, `ca_stay_or_pay`, `ca_inventions`, `cal_warn` |
| What a claim can cost | `ca_paga`, `ca_punitive` |
| Privacy | `ca_privacy`, `ca_privacy_audits`, `ca_data_brokers`, `ca_data_breach` |
| Frontier models | `ca_frontier` (SB 53), `ny_frontier` (RAISE), `il_frontier`, together in `frontier_states` |
| Chatbots | `ca_chatbots` (SB 243, Adam's Law), `ny_chatbots`, `co_chatbots`, together in `chatbot_states` |
| Generated media and training data | `ca_generative_ai` (AI Transparency Act, AB 2013) |
| AI at work and in hiring | `ca_workplace_ai` (SB 947), `ca_hiring`, `il_hiring`, `nyc_hiring`, `co_decisions`, together in `hiring_states` |
| General AI acts | `texas_ai`, `utah_ai` |
| One question over many laws | `ai_laws`, `sf_growing_company` |

`company`, `chatbot`, `frontier_model` and `hiring_software` hold the facts that several laws ask about. Because the laws share them,
one answer serves all of them, and a claim can compare them.

## What `check` shows

Holes and contradictions in the law itself:

- **No date for an audit.** Section 7121(a) of California's privacy regulations sorts companies by their revenue in three different
  years. One with $90 million in 2026, $120 million in 2027 and $150 million in 2028 is in none of the groups.
  `eagle check ca_privacy_audits`
- **One violation or many?** San Francisco's Police Code says of a mistake that touches many applicants at the same time that it is “a
  single violation rather than multiple violations” in section 4909(a)(2), and “one violation for each impacted employee or applicant”
  in (a)(4). The words that told the two apart, by the day of the violation, were dropped on August 10, 2026. The fine is for each
  applicant either way: one question on a form that 200 people filled in can cost $200,000 ($100,000 before that day).
  `eagle check sf_fair_chance`
- **Two figures that do not match.** For 2027 the State publishes $127,108.34 a year and $10,592.37 a month for software work. Twelve
  equal payments of the yearly figure miss the monthly one by a cent. `eagle check ca_exempt`
- **Duties without a penalty.** A company that trained a frontier model but has less than $500 million of revenue has duties in
  California, New York and Illinois, and faces a civil penalty in none. `eagle check frontier_states`

Where one more person, day or hour changes the result:

- The hundredth hire raises the City's yearly health care bill from $610,964.64 to $926,736 (2027, everybody full time in the City).
  `eagle check sf_growing_company`
- On New Year's Day 2027 the number of AI laws over one chatbot startup goes from five to seven, and the time to report a safety
  incident for a developer of a frontier model falls from 15 days to 3. `eagle check ai_laws`, `eagle check frontier_states`
- In January 2027 a parent with 100 days on the job gets the City's top-up from an employer of 100 people, but not from one of 99.
  `eagle check sf_parental_leave`
- Software that is “one thing among others” in hiring needs no bias audit in New York City, and the same software is covered in
  Colorado, Illinois and California. `eagle check hiring_states`

## The two rules drawn from cases

`ca_worker_status` (12 decisions on the older test for contractors, *Borello*) and `ca_punitive` (18 decisions on the size of punitive
damages) give a range set by past cases. They assume that a factor pushes only one way: a case that is at least as strong on every
factor cannot come out weaker.

- The 12 *Borello* decisions agree with that. Decisions that only called a finding “permissible” are left out, because they do not say
  what a court has to decide.
- For punitive damages, 14 of 342 ordered pairs of decisions could have contradicted the assumption, and none did.
- How each decision is sorted into factors stands in the file, next to the words of the judgment.

## Tests

- Every quote is found in the official text under `sources/`, and every file reads back the same from code and from prose.
- [tests/california_test.py](../../tests/california_test.py) has 31 of the laws a second time in Python, written from the statutes, and
  compares them on situations at and around each threshold, with all facts and with facts missing. It searches the case tables by
  itself and runs the commands of the stories.
- Laws that change on a date hold both versions, each with its own official text. [tests/dates_test.py](../../tests/dates_test.py) stops
  a law that quotes a section changed since January 1, 2026 without looking at a date.

## Where judgement matters most

- `ca_paga`: how the caps, a cure, the halving for weekly pay and the penalty for repeated violations fit together.
- `cal_warn`: the exception for a company seeking capital, and whether back pay counts calendar or working days.
- `ca_worker_status` and `ca_punitive`: how strong each factor is in a new case.
- `co_decisions`, `co_chatbots`, `ny_chatbots`, `ca_chatbots`: new acts that agencies and courts have yet to apply.
- `sf_sick_leave`: the City's and the State's rules are joined by the better result for the employee.
- `noncompete` and `ca_inventions`: short statutes with a long line of cases.

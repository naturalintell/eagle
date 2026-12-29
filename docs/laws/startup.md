# Startup law

Federal and Delaware law that founders, their investors and their first employees meet: 32 laws, from the first SAFE to the sale of the
company. The federal files are in `law/us/startup/`, the Delaware ones in `law/us-de/`, and the official texts that they quote in
`sources/us/startup/` and `sources/us-de/`, with the address and the date on top of each. They follow the texts as retrieved on
December 27, 2026.

They are information and not legal or tax advice. Every answer lists what it leaves out.

## Try it on your company

Leave out what you do not know; Eagle then says which fact decides.

| Ask | Command |
| --- | --- |
| Can I post about my round on X? | `eagle ask private_round public_offer=yes demo_day=no unaccredited=1 exempt_round` |
| By when do I file Form D? | `eagle ask form_d first_sale=2027-01-11 due_day_holiday=no form_due` |
| Delaware sent a bill for $85,165. Is it right? | `eagle ask de_franchise_tax authorized=10000000 issued=8000000 assets=1000000 par_total=1000 gives_figures=yes large_filer=no tax` |
| By when do I mail my 83(b) election? | `eagle ask election_83b transferred_on=2026-12-03 last_day_holiday=no election_due` |
| How long can I wait to exercise after I leave? | `eagle ask iso left_on=2027-06-30 disabled=no latest_exercise` |
| I sell founder stock from July 4, 2025 after four years. What is tax free? | `eagle ask qsbs acquired=2025-07-04 sold=2029-07-06 tax_free` |

(`eagle` is `.lake/build/bin/eagle`.) Two worked stories follow somebody through several of these laws:
[a seed round with two closings](../../examples/startup/seed-round.md) and
[one option, from the offer letter to the sale](../../examples/startup/employee-option.md).

## The laws

| Id | What it decides |
| --- | --- |
| **Raising money** | |
| `private_round` | Rule 506(b) and (c): public offers, demo days, 35 buyers without accreditation in 90 days, verification |
| `accredited` | Accredited investors: income, net worth without the home, licenses, entities |
| `form_d` | Form D: the day it is due, amendments, and what a late one costs |
| `bad_actor` | Past convictions and orders that close Rule 506 |
| `two_rounds` | When two rounds count as one (Rule 152) |
| `small_offering` | Rule 504, up to $10,000,000 in twelve months |
| `crowdfunding` | Regulation Crowdfunding: limits of the company and of each investor, financial statements, reports |
| `record_holders` | Section 12(g): how many holders a private company can have |
| `resale` | Rule 144: when shares may be sold, and how many |
| **Funds** | |
| `fund_adviser` | The venture capital and the $150 million exemption of a fund's manager |
| `private_fund` | Sections 3(c)(1) and 3(c)(7): 100 owners, 250 owners, qualified purchasers |
| **Equity for the team** | |
| `team_equity` | Rule 701: the limits in twelve months and the disclosure above $10,000,000 |
| `iso` | Incentive stock options: $100,000 a year, three months after leaving, two years and one year |
| `option_price` | Section 409A: the price of an option and the valuation behind it |
| `election_83b` | The 83(b) election: its last day, and what it costs and saves |
| `parachute` | Section 280G: three times the average pay, and the vote of the shareholders |
| **Tax** | |
| `qsbs` | Section 1202: is it qualified small business stock, and how much gain is free, with the changes of July 4, 2025 |
| `qsbs_rollover` | Section 1045: moving the gain into another startup within 60 days |
| `startup_loss` | Section 1244: an ordinary loss when a startup fails |
| `research_costs` | Sections 174 and 174A: engineers in the United States and abroad |
| `research_credit` | Section 41: the credit, and its use against payroll tax |
| `loss_limit` | Section 382: what is left of the losses after a change of owners |
| **Deals and foreign owners** | |
| `merger_filing` | The Hart-Scott-Rodino Act with the amounts since February 2022: filing, fee and wait |
| `foreign_investor` | CFIUS: when a filing is mandatory |
| `owner_reports` | Reports of beneficial owners to FinCEN, which now concern foreign companies only |
| **Delaware** | |
| `de_franchise_tax` | The franchise tax by both methods, and the cost of being late |
| `de_consent` | Decisions of stockholders and of the board without a meeting |
| `de_equity_grant` | Whether stock or an option was validly granted |
| `de_charter_vote` | Which votes a change of the charter needs |
| `de_insider_deal` | Deals with directors and controlling stockholders, with the safe harbors of 2025 |
| `de_inspection` | The right of a stockholder to see books and records, as changed in 2025 |
| `de_takeover` | Section 203: three years of waiting for a holder of 15 percent |

## What the claims show

Each file makes claims that Eagle proves or refutes over all situations that the file allows, not over examples. `eagle check LAW` shows
them. Those that surprise most:

| Claim | |
| --- | --- |
| A company sold for $400,000,000 that has $50,000,000 of sales but only $20,000,000 of assets needs no HSR filing, however large the buyer is, if it is not a manufacturer (`merger_filing`) | proved |
| Stock acquired on July 4, 2025 and sold after four and a half years gives no tax-free gain, and the same stock acquired a day later gives 75 percent (`qsbs`) | proved |
| A Delaware startup with 10,000,000 authorized shares gets a bill for $85,165, and owes $800 when its report gives two more figures (`de_franchise_tax`) | proved |
| A payment of $690,000 on a sale leaves an executive with less than a payment of $599,999 (`parachute`, average pay $200,000) | proved |
| A company with $1,000,000 of receipts that spends all of it on engineers abroad has $966,666.67 of taxable income (`research_costs`) | proved |
| Raising the last dollar above $12,000,000 cuts the number of investors that a small venture fund may have from 250 to 100 (`private_fund`) | proved |
| Four signatures of five directors decide nothing without a meeting (`de_consent`) | proved |
| Whoever paid the full value for unvested shares needs no 83(b) election (`election_83b`) | refuted |
| A post about the round on X takes the exemption away (`private_round`) | refuted: not if every buyer is accredited and verified |

## Where the text leaves a choice

Where a provision can be read in more than one way, the file says which reading it follows:

- **Rule 152(b)(1)** speaks of a gap of “more than 30 calendar days” in one place and of “30 calendar days or more” in the next. At
  exactly 30 days, no safe harbor applies here and the buyers have to be looked at.
- **Rule 701(d)(2)** asks for the “greatest” of two amounts in dollars and one in shares. The file is satisfied when any one of the
  three limits is met.
- **Delaware franchise tax.** Section 503(a)(2) speaks of $400 for each $1,000,000 “in excess of $1,000,000”. The Division of
  Corporations charges every million, rounded up, and so does this file.
- **Section 1045** gives a “60-day period beginning on the date of such sale”. The file counts the day of the sale as the first day.
- **Section 422(a)(1)** wants no sale “within 2 years” and “within 1 year”. The file wants the sale after the anniversary, not on it.
- **31 CFR 800.401(j)(1) and (2)** still explain the rule with a list of industries that the rule itself no longer uses. The file follows the rule.
- **17 CFR 230.506(d)(1)(viii)** speaks of somebody who “is subject to” an order of the Postal Service. The file asks for an order that is
  still in force. For fraud orders of regulators and stop orders the rule only counts the years, and so does the file.
- **8 Del. C. § 220.** The list of stockholders and the stock ledger are not in the definition of “books and records”, so the file does
  not ask for a purpose described “with reasonable particularity” before a holder sees them. The words “other books and records” in the
  same section can be read against this.
- **Section 1202(b)(5)(B)** says that “the applicable dollar limit” is zero after the limit was reached. The file applies this to stock
  acquired after July 4, 2025, whose limit is the one that grows with inflation.
- **Section 1202(b)** has two paragraphs numbered (4) in the official code. The file calls the one with the inflation adjustment of
  the asset limit by the same number.

Judgements such as “reasonable care”, “solely for the purpose of investment”, “proper purpose” or “fair” are facts that the person
who asks has to supply. Somebody else could see them differently.

## Where judgement matters most

- `private_round` and `two_rounds`: what is a public offer, and what makes separate rounds one, turn on facts and on staff guidance.
- `qsbs`: the changes of 2025 are young, and guidance will fill in the rest.
- `loss_limit` and `parachute`: the numbers that go in (who counts as a holder, what faster vesting is worth) decide.
- `foreign_investor`: definitions with long lists decide who is foreign and what is critical.
- `de_insider_deal` and `de_inspection`: the sections were rewritten in 2025.

## Amounts that change

Each of these is a number in a clause with the document that sets it. They have to be looked up again:

| Amount | Where | Next change |
| --- | --- | --- |
| HSR thresholds and fees | `merger_filing`, Federal Register of each January since 2022 | early 2027 |
| QSBS limits after 2027 | `qsbs`, Rev. Proc. 2026-35 | autumn 2027; until then it asks for the published amount |
| Long-term tax-exempt rate | `loss_limit`, Rev. Rul. 2026-24 | every month; it asks for the rate |
| Crowdfunding limits | `crowdfunding`, 17 CFR part 227 | the SEC adjusts them every five years |

## Tests

- `python3 tests/run.py` finds every quote in the official text, reads both written forms of each law back, and compares what the checks
  find with `tests/expect/`.
- `python3 tests/startup_test.py` compares the laws with a second version of the rules in Python, on random facts at and around the
  thresholds.

<h1 align="center"><a href="https://natural.inc/eagle/"><img src="docs/images/mark.svg" alt="Eagle logo" width="60" valign="middle"></a> Eagle: US law as code</h1>

<p align="center">
  <a href="https://github.com/naturalintell/eagle/actions/workflows/release.yml"><img src="https://img.shields.io/github/actions/workflow/status/naturalintell/eagle/release.yml?branch=main&style=flat&label=Build&logo=githubactions&logoColor=white" alt="Build status"></a>
  <a href="docs/COVERAGE.md"><img src="https://img.shields.io/badge/US%20law-federal%20%2B%2050%20states-c8321f?style=flat" alt="US law: federal and 50 states"></a>
  <a href="docs/PROOFS.md"><img src="https://img.shields.io/badge/Lean%204-proved-7a52cc?style=flat" alt="Proved in Lean 4"></a>
  <a href="#add-it-to-claude-or-any-mcp-client"><img src="https://img.shields.io/badge/MCP-server-0f9d8a?style=flat&logo=modelcontextprotocol&logoColor=white" alt="MCP server"></a>
  <a href="skills/eagle-law/SKILL.md"><img src="https://img.shields.io/badge/Claude-skill-d97757?style=flat&logo=claude&logoColor=white" alt="Claude skill"></a>
  <a href="sdk"><img src="https://img.shields.io/badge/SDK-Python%20%7C%20TypeScript-3776ab?style=flat&logo=python&logoColor=white" alt="SDK for Python and TypeScript"></a>
  <a href="https://huggingface.co/spaces/naturalinc/eagle"><img src="https://img.shields.io/badge/Hugging%20Face-Space-ffd21e?style=flat&logo=huggingface" alt="Eagle on Hugging Face Spaces"></a>
  <a href="https://x.com/naturalintelinc"><img src="https://img.shields.io/badge/Follow-%40naturalintelinc-15181e?style=flat&logo=x" alt="Follow @naturalintelinc on X"></a>
</p>

<p align="center">
  <b>A programming language for US law, made for legal AI agents.</b><br>
  Ask Claude, or any MCP client, about a case. Get the answer, the clause that decides it, and a formal proof.<br>
  Statutes, regulations and court decisions as programs, built on Lean 4.
</p>

<p align="center">
  <a href="https://natural.inc/eagle/"><b>Try it live</b></a> &nbsp;·&nbsp;
  <a href="#quick-start"><b>Quick start</b></a> &nbsp;·&nbsp;
  <a href="#benchmark"><b>Benchmark</b></a> &nbsp;·&nbsp;
  <a href="#the-law-inside"><b>The law inside</b></a> &nbsp;·&nbsp;
  <a href="docs/LANGUAGE.md"><b>Language guide</b></a>
</p>

<p align="center">A work of <a href="https://natural.inc"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/natural-intelligence-light.png"><img alt="Natural Intelligence logo" src="docs/images/natural-intelligence.png" height="18" align="top"></picture> <b>Natural Intelligence</b></a></p>

<p align="center"><a href="https://natural.inc/eagle/#check/final_pay"><img src="docs/images/demo.gif" width="620" alt="A last paycheck came late. The words of California Labor Code section 203, the program made from them, the facts, the answer of $11,200 and its proof. When the day of payment moves, the answer and the proof follow. When the claimed amount is changed to $11,300, the checker refuses it."></a></p>

A model that reads law gives you its best guess. Eagle runs the law. The same facts always give the same answer, every answer quotes the words it rests on, and a checker proved right in Lean confirms it.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/numbers-dark.svg"><img src="docs/images/numbers.svg" width="100%" alt="3.16 million sections of law, each one a program. 25 million rules, each tied to the words that make it law. 6.4 million links from one provision to another. 311 theorems, every one checked by Lean."></picture>

## Try it in your browser

Each picture opens the live version. Eagle is also on [Hugging Face Spaces](https://huggingface.co/spaces/naturalinc/eagle).

<p align="center">
  <a href="https://natural.inc/eagle/#change/29/8"><img src="docs/images/cards/repeal.png" width="49%" alt="Repeal a law, see what breaks: 1,012 provisions still point to the Fair Labor Standards Act. An eagle whose golden feathers are the titles and states that refer to it."></a>
  <a href="https://natural.inc/eagle/#limit/layoff"><img src="docs/images/cards/limit.png" width="49%" alt="How many people can we let go without 60 days of notice? 49. The words of 20 CFR 639.5 draw the line."></a>
  <a href="https://natural.inc/eagle/#proof"><img src="docs/images/cards/refused.png" width="49%" alt="In California, the penalty for a late last paycheck is never more than 29 days of wages. Refused: one case breaks it. With 30 days, it is proved."></a>
  <a href="https://natural.inc/eagle/#law/ca/dog"><img src="docs/images/cards/read.png" width="49%" alt="Law in, program out. California Civil Code section 3342 on dog bites, beside the program made from it."></a>
  <a href="https://natural.inc/eagle/#limit/rounds"><img src="docs/images/cards/rounds.png" width="49%" alt="Three small layoffs, one breach. 28, 15 and 12 people within 90 days are 55, and the WARN Act asks for notice from 50 on."></a>
  <a href="https://natural.inc/eagle/#proof"><img src="docs/images/cards/bug.png" width="49%" alt="An oil spill with no lawful penalty. Below 33 barrels the lowest penalty of the Clean Water Act is above the highest. One of 35 mistakes in federal law, found and proved."></a>
</p>

## Quick start

Eagle needs [Lean 4](https://lean-lang.org/install/) and nothing else. It builds in about a minute.

```bash
git clone https://github.com/naturalintell/eagle && cd eagle && lake build
```

An engineer in San Francisco who earns $800 a day is let go on October 2 and paid on October 16:

```bash
.lake/build/bin/eagle ask final_pay penalty 'daily_wage=$800' ended=2026-10-02 paid_on=2026-10-16 \
  dismissed=yes wilful=yes cut_short=no
```

```
SETTLED  penalty: the penalty owed for paying late is $11,200.
```

### Add it to Claude or any MCP client

Eagle is a legal MCP server and a [skill for Claude](skills/eagle-law/SKILL.md). For Claude Code it is one command:

```bash
claude mcp add eagle -- "$PWD/.lake/build/bin/eagle" mcp
```

These all work with Eagle, and each has [settings to copy](skills/eagle-law/mcp/README.md):

<p>
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=claude.com&sz=64" alt="" width="16" valign="middle"> Claude Code</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=claude.com&sz=64" alt="" width="16" valign="middle"> Claude Desktop</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=cursor.com&sz=64" alt="" width="16" valign="middle"> Cursor</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=code.visualstudio.com&sz=64" alt="" width="16" valign="middle"> VS Code</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=windsurf.com&sz=64" alt="" width="16" valign="middle"> Windsurf</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=geminicli.com&sz=64" alt="" width="16" valign="middle"> Gemini CLI</kbd></a> &nbsp;
  <a href="skills/eagle-law/mcp/README.md"><kbd><img src="https://www.google.com/s2/favicons?domain=openai.com&sz=64" alt="" width="16" valign="middle"> Codex</kbd></a>
</p>

Then ask in plain English:

| You are | Say to your agent |
| --- | --- |
| **Leaving a job** | I was let go in San Francisco on October 2 and paid on October 16. I earn $800 a day. What am I owed? |
| **Running payroll** | Check examples/payroll.csv against California overtime. Who is short, and by how much? |
| **Planning layoffs** | We plan to let 28, 15 and 12 people go over three months. When do we owe notice, and what would avoid it? |
| **Raising money** | How many investors can our SPV have before we must register it? |
| **Shipping AI** | We launch a chatbot in California, New York and Colorado. What must it do in each? |
| **Drafting a bill** | Congress repeals 29 USC 2101 to 2109. Which statutes and regulations still point to it? |
| **Building legal software** | Give me the answer as JSON, with the provisions and a report that our users can verify. |

### Get the sections

86 laws, worked out to the dollar and the day, come with the clone. The sections of federal law and of 27 states are one command more, about 10 minutes on a laptop with 10 GB free:

```bash
sh scripts/get_corpus.sh
```

```bash
.lake/build/bin/eagle read "29 USC 2101 to 2109" --links
```

The other 23 states, the District of Columbia and the official words of the sections are not in this download. Where that matters, Eagle's reply says what is missing. [What is in it](docs/COVERAGE.md)

[Use it from Python, TypeScript, a spreadsheet or CI](docs/USE.md)

## Benchmark

The same model answers 91% right with Eagle, 32% when it writes its own Python, and 29% with search alone. With Eagle it takes 15 seconds and 5 tool calls, in place of 44 to 54 seconds and 27 to 29 calls.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/benchmark-dark.svg"><img src="docs/images/benchmark.svg" width="100%" alt="Share of right answers by kind of task, with Eagle, with Python and with search alone."></picture>

The 50 tasks are selected: they are of the kinds that Eagle is built for, such as following every link to a law through all 50 states, or applying a law to every line of a file. Claude Haiku 5.5 answered each one three times in each setup, and all three setups can search the web and the full text of the codes. [Tasks, answers and method](benchmark/README.md)

## Proof, not probability

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/proof-dark.svg"><img src="docs/images/proof.svg" width="100%" alt="Your facts go to a search that nobody has to trust. It writes a certificate, and a checker that is proved right in Lean goes through it."></picture>

If the search is wrong, the checker refuses its certificate. There is no `sorry` and no `native_decide`: everything rests on Lean's three standard axioms.

| Theorem | What it says |
| --- | --- |
| `Program.never_below`, `never_above` | The answer lies in the range that Eagle gives, for every value of every fact that is still unknown. |
| `Program.plain_refute_sound` | A rule of your own that Eagle calls right is right in every possible case. |
| `Law.read_write`, `Law.write_inj` | Code and English hold the same law, and two different laws never have the same text. |
| `Precedent.within`, `Precedent.anywhere` | Every judge who follows the past cases lands between floor and ceiling, and could land anywhere between them. |
| `Brackets.no_cliff` | On a smooth schedule of rates, one more dollar never costs more than the top rate. |

[All theorems, stated](docs/PROOFS.md)

## What only a language can do

### Answer while facts are missing

Every real case has gaps. Eagle says what is certain without them, and what to ask next.

```
RANGE  penalty: the penalty owed for paying late is between $0 and $11,200.
Ask next, the most telling first:
- wilful (yes or no): Did the employer simply not pay on time, without a reasonable ground … ?
    if no: the penalty owed for paying late is $0;
    if yes: the penalty owed for paying late is $11,200
```

### Test a company rule on everybody at once

A payroll system pays time and a half after 40 hours a week. A few time sheets look fine. `rule` tries every time sheet there can be, here for California at $30 an hour:

```bash
.lake/build/bin/eagle rule ca_overtime \
  'ours=$30 * (week_hours + 0.5 * max(0, week_hours - 40))' \
  --fact pay_rate=30 --fact day_1=0 --fact day_7=0 \
  --when 'max(day_2, day_3, day_4, day_5, day_6) <= 12' \
  --claim 'ours >= week_due' --most 'week_due - ours'
```

```
FAILS  ours >= week_due: not in every case. For example:
  facts: … day_6 = 9 hours …
  the law: week_hours = 9 hours, week_due = $285
  your rule: ours = $270
MOST  week_due - ours is at most $180 in any case (to the cent): proved.
```

Put daily overtime in, and the reply becomes `HOLDS`: true in every case, and proved.

### Check a plan before it breaks a rule

Rounds of 28, 15 and 12 layoffs, none of them near the limit of 50:

```
BREACH on 2027-03-29: the employer must give 60 days of written notice
  caused by
    2027-01-11 First round (without it, no breach)
    2027-02-22 Second round (without it, no breach)
    2027-03-29 Third round (without it, no breach)
  instead: “Third round” would break no such rule from April 11, 2027 on, if nothing else changes
```

### Find the bugs in a law

Statutes have bugs, like any large program. Eagle has 35 faults in federal law written up, each with a proof that it is there and a repair that is proved to change nothing else:

- **An oil spill with no lawful penalty.** For up to 33 barrels spilled by gross negligence, the lowest penalty of the Clean Water Act is higher than the highest.
- **Six years of a wrong fine.** In 2020 the Department of Justice printed $374,763 where its formula gives $347,763, and has raised the wrong number ever since.
- **A label that must and must not name a fiber.** For a garment of exactly 5 percent rayon, the statute asks for both.

[All of them, with their proofs](docs/FINDINGS.md)

### Read law as code, and code as law

```
define overtime_owed "the overtime pay owed for the week" : money.
  §207(a)(1) of s207 "at a rate not less than one and one-half times the regular rate …"
    is rounded nearest 3/2 of [regular_rate * number of hours in overtime_hours]
    if employee and not exempt.
  otherwise is $0.
```

```
Rule: the overtime pay owed for the week, given as money.
    §207(a)(1) of s207 “at a rate not less than one and one-half times the regular rate …”
        it is the result, rounded off, of 3 / 2 of [the regular rate of pay for one hour
        multiplied by the number of hours in the time over forty hours]
        if all of the following are true:
            (1) the worker is an employee; and
            (2) the employee is not exempt from overtime.
    In any other case, it is $0.
```

Edit either one and compile it into the other. Nothing is lost on the way, and that is a theorem.

### And more

- **Compare two versions of a law.** `check` proves who comes out better or worse under an amendment, and shows a person for whom it changes.
- **Reason from past cases.** Where a statute leaves a question to judges, decided cases set a proved floor and ceiling, for the courts that they bind.
- **Hand over the proof.** `report` writes a page to read, the data, and a Lean file. `verify` checks them again.

## The law inside

The Constitution, the United States Code, the Code of Federal Regulations, public laws, presidential documents, holdings of the Supreme Court, and the constitutions, codes and regulations of all 50 states and the District of Columbia. [What is in it, state by state, with dates and gaps](docs/COVERAGE.md)

Nothing about any law is written into Eagle itself. The engine knows what a duty or a penalty *is*. What the law *says* comes from its text, and each of these is a part of the language with its own logic:

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/rules-dark.svg"><img src="docs/images/rules.svg" width="100%" alt="The rules of the corpus by kind: duties, effects, definitions, powers, prohibitions, permissions, procedures, exemptions, rights and penalties."></picture>

86 laws go further than their sections: they pull statute, regulation and decided cases together and compute amounts, deadlines and thresholds.

<details><summary><b>Work and pay</b>, 28 laws</summary>

| Name | Law | Where | For example |
| --- | --- | --- | --- |
| `final_pay` | Final pay when a job ends | California | My last pay came late: what am I owed? |
| `overtime` | Overtime pay under the Fair Labor Standards Act | Federal | Am I owed overtime? |
| `noncompete` | Contracts not to compete | California | Is my non-compete valid? |
| `employee_status` | Employee or independent contractor | Fifth Circuit | Am I an employee or a contractor? |
| `warn` | Worker Adjustment and Retraining Notification Act | Federal | Do we have to give notice of this layoff? |
| `cal_warn` | California WARN Act | California | Do we have to give notice of this layoff in California? |
| `nj_warn` | Millville Dallas Airmotive Plant Job Loss Notification Act | New Jersey | How much severance am I entitled to? |
| `ca_exempt` | Exempt from overtime in California | California | I am paid a salary: am I owed overtime in California? |
| `ca_expenses` | Expenses that the employer must repay | California | Does my employer have to pay for my phone and my internet at home? |
| `ca_inventions` | Side projects and inventions of employees | California | Does my employer own my side project? |
| `ca_leave` | Family and medical leave in California | California | Do I keep my job if I take leave for a baby? |
| `fmla` | The Family and Medical Leave Act: rights, powers and penalties | Federal | Do I get my job back after family leave? |
| `leave_left` | Family leave in weeks, days and hours: what is left of the twelve weeks | Federal | How many days of family leave do I have left? |
| `ca_overtime` | Overtime in a California workweek | California | I worked these hours last week: what am I owed? |
| `ca_paga` | Private Attorneys General Act: civil penalties and their caps | California | What could this violation cost us under PAGA? |
| `pay_scale` | Pay ranges in job postings and salary history | California | Do we have to put the salary range in the job ad? |
| `ca_stay_or_pay` | Stay-or-pay clauses: paying back a bonus or training when you leave | California | Do I have to pay back my sign-on bonus if I leave? |
| `ca_wage_statement` | Pay stubs and payroll records | California | My pay stubs are wrong: what am I owed? |
| `ca_workday` | One day of work in California: overtime, breaks, being sent home early | California | I worked 11 hours yesterday: what am I owed? |
| `ca_worker_status` | Employee or contractor in California | California | Am I an employee or a contractor in California? |
| `sf_fair_chance` | Criminal records in hiring | San Francisco | Can an employer in San Francisco ask about my criminal record? |
| `sf_flexible_work` | Flexible work for caregivers in San Francisco | San Francisco | I have a small child: can my employer refuse remote work? |
| `sf_growing_company` | What a growing company in San Francisco has to have in place | San Francisco | Which rules come with our next hires? |
| `sf_health_care` | Health Care Security Ordinance | San Francisco | How much must we spend on an employee's health care in San Francisco? |
| `sf_minimum_wage` | Minimum wage in San Francisco | San Francisco | What is the minimum wage in San Francisco? |
| `sf_parental_leave` | Paid parental leave in San Francisco | San Francisco | How much of my pay do I get during parental leave in San Francisco? |
| `sf_schedules` | Schedules in chain stores | San Francisco | My shift was cancelled this morning: what am I owed? |
| `sf_sick_leave` | Paid sick leave in San Francisco | San Francisco | How much paid sick leave do I have in San Francisco? |

</details>

<details><summary><b>Startups and investors</b>, 33 laws</summary>

| Name | Law | Where | For example |
| --- | --- | --- | --- |
| `accredited` | Accredited investors under Regulation D | Federal | Am I an accredited investor? |
| `bad_actor` | Bad actor disqualification in private rounds | Federal | Does somebody's past stop us from raising money under Rule 506? |
| `owner_reports` | Reports of beneficial owners to FinCEN | Federal | Do we have to file a beneficial ownership report? |
| `foreign_investor` | Foreign investors: when a filing with CFIUS is mandatory | Federal | Our new investor is foreign. Do we have to file with CFIUS? |
| `crowdfunding` | Regulation Crowdfunding | Federal | How much can I raise by crowdfunding? |
| `form_d` | Form D: the notice after a private round | Federal | Do I have to file Form D, and by when? |
| `fund_adviser` | Venture capital funds and the registration of their advisers | Federal | Is my fund a venture capital fund for the SEC? |
| `record_holders` | Too many shareholders: registration under section 12(g) | Federal | How many shareholders can we have before we must report like a public company? |
| `merger_filing` | Premerger notification: the Hart-Scott-Rodino Act | Federal | Does our deal need an HSR filing? |
| `two_rounds` | Two rounds close in time: integration under Rule 152 | Federal | We closed a round and want to raise again. Do the two count as one? |
| `iso` | Incentive stock options | Federal | Is my option an ISO? |
| `loss_limit` | Losses after a change of owners: section 382 | Federal | Can we still use our losses after the new round? |
| `option_price` | The price of options and section 409A | Federal | Is our 409A valuation still good for a grant today? |
| `parachute` | Golden parachute payments in a sale of the company | Federal | We are being acquired. Do I pay a penalty tax on my bonus and faster vesting? |
| `private_fund` | Funds and SPVs without registration: sections 3(c)(1) and 3(c)(7) | Federal | How many investors can my fund or SPV have? |
| `qsbs_rollover` | Moving gain from one startup into another: section 1045 | Federal | I sold too early for the QSBS exclusion. Can I put off the tax? |
| `qsbs` | Qualified small business stock: tax-free gain under section 1202 | Federal | Is my stock QSBS? |
| `research_costs` | Research and software costs: what can be deducted | Federal | Can I deduct what I pay my engineers? |
| `research_spread` | Research and software costs of one year: what they bring this year and what is left | Federal | What is still left to deduct of the software costs that we had to spread? |
| `research_credit` | The research credit, and payroll tax for startups | Federal | How large is our R&D credit? |
| `resale` | Reselling restricted stock under Rule 144 | Federal | When can I sell my startup shares? |
| `small_offering` | Small offerings under Rule 504 | Federal | Can we raise money from many people who are not accredited, without going public? |
| `private_round` | Raising a private round under Rule 506 | Federal | Can I post about my round on X? |
| `team_equity` | Stock and options for the team under Rule 701 | Federal | We granted a lot of options this year. Are we still within Rule 701? |
| `election_83b` | The section 83(b) election | Federal | Do I have to file an 83(b) election, and by when? |
| `startup_loss` | When a startup fails: ordinary losses under section 1244 | Federal | My startup failed. How much of my loss can I deduct from my salary? |
| `de_takeover` | Deals with a large stockholder: section 203 | Delaware | Can the company merge with a holder who owns 15 percent? |
| `de_charter_vote` | Changing the certificate of incorporation: who has to vote | Delaware | Can we increase the option pool without asking the common holders? |
| `de_equity_grant` | Is the stock or the option validly granted? | Delaware | My offer letter promises options. Do I have them? |
| `de_franchise_tax` | The yearly franchise tax of a Delaware corporation | Delaware | Delaware sent us a bill for $85,165. Is that right? |
| `de_inspection` | The right of a stockholder to see books and records | Delaware | I own shares in a startup. Can I see its financials? |
| `de_insider_deal` | Deals of a company with its own insiders: section 144 | Delaware | Our investor on the board also lends us the bridge. How do we approve it? |
| `de_consent` | Decisions without a meeting in a Delaware corporation | Delaware | Can we approve this by written consent? |

</details>

<details><summary><b>AI and privacy</b>, 22 laws</summary>

| Name | Law | Where | For example |
| --- | --- | --- | --- |
| `ca_chatbots` | Companion chatbots in California | California | What must our companion chatbot do in California? |
| `ca_data_breach` | After a data breach in California | California | We had a data breach: whom must we tell, and by when? |
| `ca_data_brokers` | Data brokers in California (Delete Act) | California | Are we a data broker in California, and what follows? |
| `ca_frontier` | California's law on frontier artificial intelligence (SB 53) | California | Do we fall under SB 53? |
| `ca_generative_ai` | Generative AI for the public in California | California | Do we have to mark what our AI makes? |
| `ca_hiring` | Software in hiring and promotion in California | California | May we use AI to screen applicants in California? |
| `ca_privacy_audits` | Cybersecurity audits and risk assessments under California's privacy rules | California | By when do we need a cybersecurity audit in California? |
| `ca_privacy` | The California Consumer Privacy Act | California | Does the CCPA apply to our company? |
| `ca_workplace_ai` | Artificial intelligence and surveillance at work | California | Can software fire me? |
| `ai_laws` | Which AI laws apply to my company? | Federal | Which AI laws apply to my company, from when, and what must I do? |
| `chatbot_states` | One chatbot, three States | Federal | What must our chatbot do in California, New York and Colorado? |
| `co_chatbots` | Conversational artificial intelligence services in Colorado | Colorado | What must our chatbot do in Colorado? |
| `co_decisions` | Automated decisions about people in Colorado (SB 26-189) | Colorado | Does Colorado's AI law apply to us, and what must we do? |
| `frontier_states` | One frontier model, three States | Federal | Our model had a safety incident: how long do we have to report it? |
| `hiring_states` | One hiring tool, four rule books | Federal | We use AI to rank applicants all over the country: what must we do, and where? |
| `il_frontier` | The Artificial Intelligence Safety Measures Act of Illinois | Illinois | Does the Illinois AI safety act apply to us? |
| `il_hiring` | Artificial intelligence in employment in Illinois | Illinois | May we use AI to screen applicants in Illinois? |
| `ny_chatbots` | AI companions in New York | New York | What must our chatbot do in New York? |
| `nyc_hiring` | Automated employment decision tools in New York City (Local Law 144) | New York City | May we use software to rank applicants in New York City? |
| `ny_frontier` | New York's law on frontier artificial intelligence (RAISE Act) | New York | Does New York's RAISE Act apply to us? |
| `texas_ai` | Artificial intelligence in Texas (TRAIGA) | Texas | Does the Texas AI law apply to us, and what does it forbid? |
| `utah_ai` | Generative artificial intelligence towards consumers in Utah | Utah | Must our chatbot tell people in Utah that it is a machine? |

</details>

<details><summary><b>Money and courts</b>, 3 laws</summary>

| Name | Law | Where | For example |
| --- | --- | --- | --- |
| `currency_reports` | Reports of cash transactions | Federal | Do we have to report this cash? |
| `net_capital` | Concentration charge by counterparty | Federal | What is the concentration charge for this counterparty? |
| `ca_punitive` | The most punitive damages that survive review | California | How high can punitive damages go? |

</details>

## Questions

<details><summary><b>Is this legal advice?</b></summary><br>

No. Eagle gives information about the law. Every answer lists what it does not cover. Have a lawyer check before you rely on one.
</details>

<details><summary><b>Does it work with Claude?</b></summary><br>

Yes. Claude calls Eagle as an MCP server, and the [skill](skills/eagle-law/SKILL.md) tells Claude when to ask it and how to read a reply. Cursor, VS Code, Codex and other MCP clients work the same way.
</details>

<details><summary><b>How is it different from RAG or legal search?</b></summary><br>

Search finds passages, and a model then guesses what follows from them. Eagle works out what follows, with every exception, date and amount, and proves it. The two go well together: search for news and facts about the world, Eagle for what the law makes of them.
</details>

<details><summary><b>Is there a language model inside?</b></summary><br>

No. Your agent brings the facts, and Eagle brings the law. The same facts always give the same answer.
</details>

<details><summary><b>Do my facts leave my machine?</b></summary><br>

Not through Eagle: it runs locally and uses no network. An agent that you connect sees what you tell it.
</details>

<details><summary><b>What is rules as code?</b></summary><br>

Law written so that a computer can run it. Eagle's programs keep the official words beside every rule, turn back into English without loss, and can be tested, compared and proved like software.
</details>

<details><summary><b>Can I add a law, or my company's own policy?</b></summary><br>

Yes. The [language guide](docs/LANGUAGE.md) shows how, and `eagle compile` says what is wrong until it fits. An agent can do it from the same guide.
</details>

## Contribute

A law that is missing, an answer that looks wrong, a mistake in a statute: [open an issue](https://github.com/naturalintell/eagle/issues/new/choose). [CONTRIBUTING.md](CONTRIBUTING.md) shows how to add a law, and [AGENTS.md](AGENTS.md) tells your agent.

<p align="center"><b>If Eagle answers a question for you, give it a star.</b><br>Stars help other people find it.</p>
<p align="center"><a href="https://github.com/naturalintell/eagle"><img src="docs/images/star.svg" alt="Star Eagle on GitHub" height="46"></a></p>

---

<p align="center">Information about the law, not legal advice. Built on <a href="https://lean-lang.org">Lean 4</a>.</p>

<p align="center">
  A work of <a href="https://natural.inc"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/images/natural-intelligence-light.png"><img alt="Natural Intelligence logo" src="docs/images/natural-intelligence.png" height="18" align="top"></picture> <b>Natural Intelligence</b></a><br>
  <a href="https://natural.inc">Website</a> &nbsp;·&nbsp;
  <a href="https://x.com/naturalintelinc">X</a> &nbsp;·&nbsp;
  <a href="https://github.com/naturalintell">GitHub</a> &nbsp;·&nbsp;
  <a href="https://huggingface.co/naturalinc">Hugging Face</a>
</p>

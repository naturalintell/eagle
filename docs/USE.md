# From nothing to an answer, and into a product

Eagle works out what a law says from facts. This page takes you from an empty folder to a first proved answer, then into an agent, a
program and a spreadsheet. It is information about the law, not legal advice. Have a lawyer check before you rely on an answer.

## 1. Install

With [Lean](https://lean-lang.org/install/):

```bash
git clone https://github.com/naturalintell/eagle && cd eagle && lake build
```

That gives `.lake/build/bin/eagle`. To put it on a computer without Lean, make one folder with everything in it (80 MB, for macOS on Apple
silicon or Linux on x86-64) and install it to `~/.eagle`:

```bash
python3 scripts/package.py && sh dist/install.sh dist/eagle-*.tar.gz
```

### The corpus

The laws in `law/` come with the program. The corpus holds the Constitution, all titles of the United States Code (through Public Law
119-149) and of the Code of Federal Regulations (as of December 3, 2026), public laws, presidential documents, agency guidance, Supreme Court
holdings, and the constitutions, codes and regulations of all 50 states and the District of Columbia. [COVERAGE.md](COVERAGE.md) has the numbers, the days and the gaps, state by state.
3.16 million sections are programs, and the few without a rule have their words.

```bash
sh scripts/get_corpus.sh
```

This takes about 10 minutes and 10 GB, and gets federal law and the law of 27 states. The other 23 states, the District of Columbia and the official words of the sections are not in the download. If you have
their texts, put them into `~/.cache/eagle/sections` in the form that [the script](../scripts/get_corpus.sh) describes, and it compiles them too. Eagle names what your corpus lacks wherever a
reply could look complete without it. To have the official words of every federal section beside its program (`read … --text`), get them from their publishers first:

```bash
python3 findings/official/fetch.py && python3 findings/official/text.py
```

Every section has an address:

```bash
.lake/build/bin/eagle read "29 USC 2102"
```

```bash
.lake/build/bin/eagle read "Cal. Lab. Code 203" --links
```

So has every chapter, and every run of sections such as `29 USC 2101 to 2109`. This is everything that a repeal of the WARN Act would touch, in federal law and in the codes of the states:

```bash
.lake/build/bin/eagle read "29 USC chapter 23" --links
```

Eagle looks for the corpus in `$EAGLE_CORPUS`, in `corpus/` beside the laws, and in `~/.cache/eagle/corpus`.

The command is called `eagle-law` and not `eagle`, because the circuit design program EAGLE already has that name.

## 2. The first answer

Fired in San Francisco on November 2, paid on November 20, $200 a day:

```bash
~/.eagle/bin/eagle-law ask final_pay dismissed=yes ended=2026-11-02 paid_on=2026-11-20 'daily_wage=$200' penalty
```

```
RANGE  penalty: the penalty owed for paying late is between $0 and $3,600.
Ask next, the most telling first:
- wilful (yes or no): Did the employer knowingly pay late, without a good-faith dispute that any wages were due? A dispute about one part does not excuse late payment of the rest: yes.
```

The reply says which facts are missing. Add `wilful=yes`, and `cut_short=no` (nobody went to court or refused the money before it was
paid), and it is settled:

```
SETTLED  penalty: the penalty owed for paying late is $3,600.
```

The reasons and the quoted provisions follow below that line.

**The proof.** The program finds an answer in one way and checks a certificate for it in another, simple one, and a proof in Lean says that
this check is right. To keep the proof and to show it to somebody:

```bash
~/.eagle/bin/eagle-law report final_pay dismissed=yes ended=2026-11-02 paid_on=2026-11-20 wilful=yes cut_short=no 'daily_wage=$200' penalty --to out
```

`out/report.html` is the page to read. `eagle-law verify out/report.json` works it out again. `out/report.lean` is the proof for Lean itself; to
check it you need a source tree (`lake env lean out/report.lean` there). What is proved and what is not is in [the README](../README.md).

`eagle-law laws` lists what there is. If no law fits, Eagle does not cover the question.

## 3. An agent

```bash
claude mcp add --scope user eagle -- ~/.eagle/bin/eagle-law mcp
```

Settings for Claude Desktop, Cursor, VS Code, Windsurf, Gemini CLI and Codex are in
[`skills/eagle-law/mcp`](../skills/eagle-law/mcp/README.md). The [skill](../skills/eagle-law/SKILL.md) tells the agent how to use the tools.

## 4. A program

The clients have no dependencies and start the program themselves. `scripts/package.py` puts them into `dist/`:

```bash
pip install dist/eagle_law-*.whl
```

```bash
npm install ./dist/eagle-law-*.tgz
```

```python
from eagle_law import Eagle, laws

eagle = Eagle()
a = eagle.ask(laws.final_pay(dismissed=True, ended="2026-11-02", paid_on="2026-11-20", daily_wage=200))
print(a["penalty"].say, a.next_question().ask)
```

[Python](../sdk/python/README.md) and [TypeScript](../sdk/typescript/README.md) have the same methods: `ask`, `ask_many`, `interview`, `plan`,
`report`, `verify`. Another language can start `eagle-law lines` and write one JSON request on each line, such as
`{"tool": "ask", "args": {"law": "warn", "facts": {"workforce": 60}}}`; it gets one JSON reply on each line.

### Before you put it in front of people

- **Guessed facts.** `SETTLED` means settled for the facts that were given. If a language model reads the facts out of a text, pass what the
  person did not say as `guesses`. The status is then `guessed` and `value` cannot be read by accident.
  What a law file calls usual (`usually "…": not called_back`) is taken without asking and listed under `usual`; send the fact as `null` to
  say that it is not known.
  [`examples/apps/support`](../examples/apps/support/server.js) counts a fact only with the person's own words.
- **Show the range.** `RANGE`, `COURT` and `SILENT` are answers. Do not turn them into one number.
- **Show the limits.** Print `omits`, the provisions, and that it is not legal advice.
- **Plans.** Use `plan.verdict` and treat `open` and `guessed` as not cleared. `plan.open` holds the questions that would settle it.
- **Speed.** On an Apple laptop one question to `final_pay` takes about 9 ms and one to `warn` about a second, or a third of that if you
  name the one conclusion you `want`. One program answers one question after another, in about 40 MB of memory.
- **Versions.** A new version can hold a corrected law and so give another answer. Pin the version and keep the reports.

## 5. Checks and tables

A file with many people, weeks, payments or sales takes one command. Each fact of the law gets a column or a formula, and `--also` works out
what was asked for:

```bash
eagle table ca_overtime examples/payroll.csv day_1=Sun day_2=Mon day_3=Tue day_4=Wed day_5=Thu day_6=Fri day_7=Sat pay_rate=rate week_due --also 'short=max(0, week_due - gross)' --name name
```

`--group "week(date, Sunday)"` makes one case out of all lines of a week, `sum(out - in if weekday(date) = Monday)` adds up clock times, and
`longest_gap(started, shown_at, ended)` is the longest stretch without one of the times that a cell lists (`17:30 20:30`). `number(if
give_notice broken)` counts the cases in which a duty is broken. With `group`, a count or a sum of what the groups come to goes over all
groups: `count(1 if overtime_short > 0)` is the number of weeks, `distinct(employee if overtime_short > 0)` the number of people. An amount of
money finer than a cent is rounded to the nearest cent, and a note says so. `within(amount, date, 90)` is the total of the 90 days that end on the date of a line, `first(date if so_far > 10000000)` the first day on which such a total `so_far` is over a limit, `last(rates.hourly_rate if rates.badge = badge and rates.from <= date)` looks into a second file (`--more rates=rates.csv`; for an agent, any file attached beside the first), `total(value if granted < this.granted and year = this.year)` adds up other
lines, and `before.balance` is what the case before came to. A column may also be worked out with
`amount if kind = 'cash in' else 0`, `kind in ('a', 'b')`, `contains(remark, 'gift')`, `workdays(from, to)`, `add_workdays(date, 5)` or `business(date, '2026-11-11')`, the business day on which a
date counts, with the holidays named. An agent does the same with the tool `table`; there it may leave the law out, and `table` then only counts and
adds up, so that no figure from a file is counted by hand. Dated lines
can also be the events of a plan: `eagle path warn exits.csv on=date add.losses_90=people …`. Reading a file is ordinary code; the law is worked out for
each case with the same checks as in `eagle ask`. `python3 tests/table_test.py` compares both with a second program in Python.

A company's own rule is not one case but all of them. `eagle rule` looks for a case in which it breaks the law, and proves that there is none if
there is none. An employer in San Francisco gives an hour of sick leave for 30 hours of work, but stops at 48 hours, the limit for small firms:

```bash
eagle rule sf_sick_leave 'ours=min(48, floor(city_worked / 30))' --fact fewer_than_ten=no --fact sick_taken=0 --fact sick_waived=no --claim 'ours >= city_balance' --most 'city_balance - ours'
```

The reply is a case with 1,500 hours of work, and the proof that nobody is ever more than 24 hours short. `python3 tests/rule_test.py` compares the tool with
brute force on random rules.

A rule may speak of something that the law does not know, if `--when` gives its limits: a bonus of $24,000 that is forgiven month by month, with
`'demanded=$1000 * (24 - months_begun)'` and `--when 'months_begun >= 1' --when 'months_begun <= 24'`.

[`examples/apps`](../examples/apps/README.md) has a check for CI, the back end of a support assistant and a table of 200 people.

## 6. Your own rules

Set `EAGLE_HOME`, or `Eagle(home=…)`, to a folder with your own `law/` and `sources/`. The guide is [LANGUAGE.md](LANGUAGE.md), and an
[extension](../editors/vscode/README.md) for VS Code shows mistakes while you type. For typed facts of your own laws, run
`python3 scripts/write_types.py` in the source tree.

---
name: eagle-law
description: Work out what a law says about somebody's facts, with the provisions and a proof, instead of answering from memory. Use for questions such as "am I owed overtime or a late-pay penalty?", "is this layoff legal?", "does my non-compete hold?", "do I have to report this cash?", and to check a plan, a table of people, or a company's own rule or formula against a law. Also use it to find, read and trace any section of federal law and of the codes of all 50 states and the District of Columbia: what a section says as rules, what it cites, and everything that cites it.
---

# Eagle

You bring the facts, Eagle brings the law. It reads the sections of federal law and of the states’ codes as rules with their links, for the places in its corpus, and works
out and proves what follows from the facts, with every exception, date and amount taken into account. Use it **together with search**, which is
for news, for facts about the world, and for what stands under "Not covered".

Use the tools `laws`, `ask`, `table`, `rule`, `path` and `report` of the MCP server `eagle` if you have them. Otherwise use the same commands in a
shell: `~/.eagle/bin/eagle-law laws`, `ask`, `path`, `report` (`help` shows how; `--json` gives data). If neither is there, say that
Eagle is not installed and point to `docs/USE.md`. Do not answer in its name.

## The order of work

1. **Place first.** `laws` with a few words. Compare the country and the state with the person's own. A law of California says nothing
   about Seattle. If none fits, answer from search and do not mention Eagle; without search, say that Eagle does not cover this.
   A section of federal law or of a state’s code can be named by its citation, such as `29 USC 2102` or `Cal. Lab. Code 203`. Take a
   named law first if one fits, because it works out amounts and dates. `form: "text"` gives a section's official words, and
   `form: "links"` what it cites and what cites it.
   “Which laws refer to this section?”, “what does this repeal or this new number touch?”: that is `laws` with the citation as `law` and `form: "links"`. For a whole chapter or
   act give its first and its last section in one citation, `29 USC 2101 to 2109`, or name the chapter, `29 USC chapter 23`: one call has everything that cites any of them. The list
   is drawn from the text of every provision of US law (notes on authority are left out already) and put in order by title, so give it as it stands, whole, section by
   section, with no need to look each one up; a search by words finds only some of them. If the reply ends with “Not in this corpus”, pass that on: it names what was not read.
2. **Read the facts it takes.** The reply to a search has them for the laws that fit best; for another law use `laws` with `law`. Use these names
   and no others.
3. **Give only what was said.** For every fact you must be able to point to the person's words. What you would have to assume stays out,
   even if it seems obvious. That holds most of all for: wilful or good faith, a lawsuit or a refused payment, disaster or emergency,
   "separate causes", part-timers and hours, exemptions, other agreements.
4. `ask`. Name the conclusions you want with `want`; the replies get much shorter.
5. **Read the first word.**

   | | |
   | --- | --- |
   | `SETTLED` | No missing fact can change it. Give it. |
   | `RANGE`, `OPEN` | Say what already holds, then ask the person the first question under "Ask next". Ask one or two at a time. |
   | `GUESSED` | It rests on a fact that you put into `guesses`. Ask for that fact; do not give the answer as settled. |
   | `TAKEN AS USUAL` | Nobody mentioned these facts, and the law file says how they usually are. The answer stands. If the person or the file says otherwise, give the fact and ask again. Do not make a caveat of each. |
   | `COURT` | A court decides within this range. Give the range and the cases. Do not pick a number. If the reply says that places differ, ask where, and give that as `forum`. |
   | `SILENT` | The law does not say. That is the answer. |
   | `CONTRADICTION` | The law says two things. Give both provisions. |

## Settle what the person settled

- Facts in the message are facts. "Letters went out on March 1", "nobody is exempt", "the lawyers agree that it has to be reported": use them and do not
  make the answer depend on them again.
- An exception that nobody mentioned is no reason to leave the answer open. Give the answer for the case as told, and name the exception after it in
  half a sentence: "Yes, notice was due, unless a sudden event outside your control caused the cuts".
- If the person has settled what a law works out ("we are covered by the privacy law", "counsel says that it is a venture fund"), give that conclusion itself as a fact, by its name:
  `"ccpa_business": true`. The reply names such conclusions when it asks for the facts below them.
- Give the day when something happened: amounts and limits change from year to year.
- A fact that changes the answer and is really not in the message is something else: then give the range or both answers, and name the fact.
- Ask Eagle also when you think that you know. It counts days, weekends, thresholds and dates of change that are easy to miss.

## End with one answer

- If the person says how the answer must look (a last line of a certain form, a list in a certain notation), do exactly that, and let nothing follow it. Sources and limits stand before it.
- The person wants one figure, one date, or yes or no, for the case as they told it. Put it at the end, exactly as Eagle gave it: no "about", no rounding that
  nobody asked for.
- If a file says itself why a row may not count (no record found, exempt, a volunteer, already paid, called off), decide by the law whether it counts, and say in
  half a sentence which rows you left out and why. That is one answer. "$149,600, or $126,200 without the exempt ones" is none.
- Two answers belong in the reply only if a fact is really missing that nobody can see from the message or the file. Then say which one.

## The mistake that matters most

`SETTLED` means settled *for the facts you gave*. If you made up one of them, the answer is made up too, and it looks proved.

- Put what you assume into `guesses`, never into `facts`. The answer is then marked `GUESSED` and names the guess.
- Before you write "you are owed" or "it is legal", go through the facts you sent. If the person did not say one of them, move it to
  `guesses` or leave it out, and ask again. If the answer is then a range, the range is the answer.
- If the person wants one number and no questions, give the number **with its condition in the same sentence**: "$3,600 if they
  knew they were late and had no real dispute about the amount, otherwise $0". Never the number alone.
- Say which facts you used, so that the person can correct them.

## Files and lists

When there are several people, weeks, days, payments or other records, use `table` and not one `ask` for each. It works out the law for every
row, or for every group of rows, in one call, with the same checks as `ask`, and adds up.

- **Never count or add up lines yourself**, also when the file is short and also for a plain count: every figure from a file comes out of `table`. If the law is one that Eagle does
  not have, leave out `law`: `table` then only counts and adds up, `"also": {"holders": "distinct(holder_id if how != 'plan')"}`.
- Eagle can read the attached file by its name, however long it is: `"file": "payments.csv"`. Do not copy its rows into the call, and never answer that a file is too long to finish.
- Read the facts of the law first, then give each one a column or a formula: `"day_1": "sum(hours if weekday(date) = Sunday)"`.
- Let `also` work out the figure that was asked for, such as what is still owed: `"short": "max(0, week_due - gross)"`. The totals are in the reply.
  How many different people are concerned is one more formula there: `"people": "distinct(investor_id if short > 0)"`, and how many weeks or cases: `"weeks": "count(1 if short > 0)"`. Take care which of the two the person asks for.
- A second file, such as rates or limits by date, is read by its name in the formula: `"pay_rate": "last(rates.hourly_rate if rates.badge = badge and rates.from <= week)"`
  takes the last row that fits, `total(closings.signed if closings.date <= date)` adds up. Never type its values into the call.
- The reply says which columns no formula looks at. Ask of each whether it holds something that the law asks for, such as a second break.
- A name that is no fact of the law is a column of your own: `"counts_on": "business(date + 1 if how = 'night drop' else date, '2026-11-11')"`. Use it in other formulas and in `group`.
- Before you group, ask who and what the law adds together. If it says "by or on behalf of", group once by the one and once by the other.
- Read the remarks in the file, and give each kind of remark its place in a formula: `sum(1 if not contains(remark, 'gift'))`. If a remark says that somebody
  is an exception, check the exception in the law.
- An empty cell that means "the same as above" is filled with `"rate": "blank(rate_column, before.rate)"` and `chain` (whose rows follow one another). Lines that an export
  repeats become one case with `group` on their number.
- Times of day count to the minute: `hours(shift_start - told_at) < 24`.
- One law often answers one part. A question about overtime and missed breaks takes one call for each law.
- `within(amount, date, 90)` is the total of the 90 days that end on the date of the row, for rules that count over a stretch of time. Ask for the first day over a limit and the highest total outright: `"also": {"first_day": "first(date if so_far > 10000000)", "highest": "max(so_far)"}`; do not pick them from a list.
- `total(value if granted < this.granted and year = this.year)` adds up other rows of the file; `before.balance` is what the case before came to, for
  balances that carry over. A running total up to a day also counts later rows of that same day; `and row <= this.row` leaves them out.
- For figures that a law wants added up over people or periods (`affected_periods`), give the sum of the column. Do not multiply it by the number of people again.
- Look at the case that the reply shows in full: are the facts what the file says?

## A rule of the person's own

A payroll formula, a limit in a form, a sentence in a handbook, a checklist: whether it keeps to the law **for everybody it can meet** is a question for
`rule`. Do not answer it from a few examples: the case that breaks a rule is mostly one that nobody thinks of. `rule` either shows such a case or proves
that there is none.

- Write the rule exactly as the person has it, with its mistakes: `"rule": {"ours": "$30 * (hours + 0.5 * max(0, hours - 40))"}`. Money has a `$`.
- `when` holds the limits within which the rule is used ("nobody works more than 12 hours a day", "we never give more than 30 days"), `facts` what is
  the same in every case. Put nothing there that the person did not say. A fact that you leave open may take any value; the reply lists these.
- `claim` is what must be true: `"ours >= week_due"` for "we never pay too little", `"ours = week_due"` for "it is exactly right", `"not give_notice broken"`.
- `most` is the largest possible value of a formula: `"week_due - ours"` for "how much can it be off?". To find where a rule starts to fail, ask for the
  least or largest value of the fact among the cases that fail: `"when": ["ours < week_due"], "most": "0 - hours"`.
- A quantity that the law does not know, such as the months that have begun, may be used if `when` gives its limits: `"rule": {"served": "months_begun - 1", "demanded": "$1,000 * (24 - months_begun)"}, "when":
  ["months_begun >= 1", "months_begun <= 24"]`. Write the person's own words that way; do not work out the figure in your head.
- If the rule decides a fact of the law, define that fact: `"meal_2": "worked > 12"`. Take the rule at its word: a rule for shifts with more than 12 hours
  of work speaks of the hours that were worked.
- **A limit for each calendar month or year is not a limit for any 90 days or any 12 months.** The end of one period and the start of the next add up. If the
  law counts "within any 90 days" and the rule allows 40 a month, write `"when": ["losses_90 <= 40 * periods(month, 90)"]`; for a yearly limit
  and any 12 months, `periods(year, "12 months")`.
- `HOLDS` is a proof for every case within the conditions; say so, with the conditions. `FAILS` comes with a case: check that it can happen at this
  company, tell it with its figures, and say which part of the rule is wrong. If it cannot happen, add the condition and ask again.
- If the rule can fail in several ways, change it as you would advise, and test the new one before you recommend it.

## Plans

For dated events (rounds of layoffs, deposits, notices) use `path`: put amounts that add up under `add` and facts that change under
`set`. The first word is `BREAKS`, `KEEPS` or `OPEN`. `OPEN` means that a fact is missing, so the plan is not cleared: ask for the fact. A
plan that breaks one duty can leave another open; read them all. If you change a plan, run it again. Never suggest a change whose only
purpose is to get around a rule. If the events are in a file, name the file and say with `row` which column is what.

## The reply

- The answer first, in the person's words and amounts. Do no arithmetic of your own: if a figure is not in a reply, ask for it.
- The provision with its quoted words, and the case if there is one. Only what a reply shows between “ ” after a provision is the law's own text. How Eagle describes facts and conclusions is
  Eagle's wording: say it in your own words, and never put it in quotation marks as if the law said it.
- What it rests on, and the parts under "Not covered" that could matter to this person.
- "This is information about the law, not legal advice. Have a lawyer check before you rely on an answer."
- Offer `report` if the person needs something to keep or to show. It writes a page, its data and a proof.

A `claim` in the text of a law is a statement that somebody tests with `check`. It may be false. It is not part of the law, and it does
not contradict an answer.

If Eagle and your memory disagree, say so, show the quoted words and say how current the reply says the text is. Do not hide either one.

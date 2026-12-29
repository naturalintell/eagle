# eagle-law

What a law says about somebody's facts, worked out and proved, with the provisions quoted. No language model, no network, no
dependencies. The same facts always give the same answer.

This is information about the law, not legal advice. Have a lawyer check before you rely on an answer. `eagle-law laws` lists the laws.

```python
from eagle_law import Eagle, laws

eagle = Eagle()
a = eagle.ask(laws.final_pay(dismissed=True, ended="2026-11-02", paid_on="2026-11-20", daily_wage=200, wilful=True, cut_short=False))

a["penalty"].value          # Decimal('3600.00')
a["penalty"].provisions     # §203(a) …, with the words, the title and the address
```

Each law is a function with its facts as arguments, so an editor completes them and a wrong name is found before anything runs.

**Leave out what you do not know.** The answer is then a range with the questions to ask, and `value` raises `NotSettled`:

```python
a = eagle.ask(laws.final_pay(dismissed=True, ended="2026-11-02", paid_on="2026-11-20", daily_wage=200))
a["penalty"].say            # 'the penalty owed for paying late is between $0 and $3,600'
a.next_question().ask       # 'Did the employer knowingly pay late, …?'
```

**What a language model filled in is a guess.** Put it into `guesses`. An answer that needs one of them has the status `guessed`, and its
`value` cannot be read by accident:

```python
eagle.ask("final_pay", stated, guesses={"wilful": True})
```

Ask until it is settled. `reply` gets a question and returns the person's answer, or `None`:

```python
a = eagle.interview("warn", {"workforce": 640}, want="give_notice", reply=lambda q: input(q.ask + " "))
```

Follow a plan, check many rows, keep a record:

```python
plan = eagle.plan("warn", facts, [{"on": "2027-01-11", "what": "First round", "add": {"losses_30": 28, "losses_90": 28}}, …])
plan.verdict                # 'breaks', 'keeps', 'open' (a missing fact decides) or 'guessed' (it rests on one of the `guesses`)

eagle.ask_many("final_pay", rows, want="penalty")          # a wrong row gives an EagleError in its place

eagle.report("final_pay", facts, to="out", question="What am I owed?")   # a page, its data and a Lean proof
```

Where and when it matters: `forum="Ninth Circuit"` counts only the cases that bind there, and `as_of="2024-06-30"` leaves out cases that
were decided later. `quick=True` gives a first range that is right but may be too wide, without questions. Some laws take a list, such as
the employees of a year:

```python
eagle.ask(law, {"employee": [{"name": "Ana", "pay": 9000}, {"pay": 4000}]})   # complete, unless "more" is its last member
```

`Eagle(home="…")` uses your own folder with `law/` and `sources/`. `EAGLE_BIN` names another program.

The server for agents (MCP) is `eagle-law mcp`.

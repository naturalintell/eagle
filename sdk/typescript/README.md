# eagle-law

What a law says about somebody's facts, worked out and proved, with the provisions quoted. No language model, no network, no
dependencies. The same facts always give the same answer. For Node 18 and later, not for browsers.

This is information about the law, not legal advice. Have a lawyer check before you rely on an answer. `npx eagle-law laws` lists the laws.

```ts
import { Eagle } from "eagle-law";

const eagle = new Eagle();
const a = await eagle.ask("final_pay", { dismissed: true, ended: "2026-11-02", paid_on: "2026-11-20", daily_wage: 200, wilful: true, cut_short: false });

a.get("penalty").value;        // 3600
a.get("penalty").provisions;   // §203(a) …, with the words, the title and the address
```

The names of laws, facts and answers are typed, so a wrong one does not compile.

**Leave out what you do not know.** The answer is then a range with the questions to ask, and `value` throws `NotSettled`:

```ts
const b = await eagle.ask("final_pay", { dismissed: true, ended: "2026-11-02", paid_on: "2026-11-20", daily_wage: 200 });
b.get("penalty").say;          // "the penalty owed for paying late is between $0 and $3,600"
b.nextQuestion()?.ask;         // "Did the employer knowingly pay late, …?"
```

**What a language model filled in is a guess.** Put it into `guesses`. An answer that needs one of them has the status `guessed`, and its
`value` cannot be read by accident:

```ts
await eagle.ask("final_pay", stated, { guesses: { wilful: true } });
```

Ask until it is settled, follow a plan, check many rows, keep a record:

```ts
await eagle.interview("warn", { workforce: 640 }, (q) => askThePerson(q.ask), { want: "give_notice" });

const plan = await eagle.plan("warn", facts, [{ on: "2027-01-11", what: "First round", add: { losses_30: 28, losses_90: 28 } }]);
plan.verdict;                  // "breaks", "keeps", "open" (a missing fact decides) or "guessed" (it rests on one of the `guesses`)

await eagle.askMany("final_pay", rows, { want: "penalty" });   // a wrong row gives an EagleError in its place

await eagle.report("final_pay", facts, { to: "out", question: "What am I owed?" });   // a page, its data and a Lean proof
```

Where and when it matters: `forum: "Ninth Circuit"` counts only the cases that bind there, and `as_of: "2024-06-30"` leaves out cases that
were decided later. `quick: true` gives a first range that is right but may be too wide, without questions. Some laws take a list, such as
the employees of a year: `{ employee: [{ name: "Ana", pay: 9000 }, { pay: 4000 }] }`. It is complete, unless `"more"` is its last member.

`new Eagle({ home })` uses your own folder with `law/` and `sources/`. `EAGLE_BIN` names another program. `eagle.close()` stops it; Node
also ends without it.

The server for agents (MCP) is `npx eagle-law mcp`.

License: see the repository, https://github.com/naturalintell/eagle.

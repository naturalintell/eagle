# For agents

Eagle works out what a law says from facts. You bring the facts, Eagle brings the law. Do not answer a question about one of
its laws from memory, and do not do its arithmetic yourself.

Build it once with `lake build`. Then use the server (`.lake/build/bin/eagle mcp`, set up in `.mcp.json`) or the same commands in a
shell (`eagle help`, with `--json` for data). Without Lean: [docs/USE.md](docs/USE.md). To put Eagle into a program, use the clients in
`sdk/`; to give it to another agent, use `skills/eagle-law`.

## Answering somebody

1. `laws` with a few words finds the law. The reply has named laws, which work out amounts and dates, and sections of the whole of US
   law, which you use by citation: `29 USC 2102`, `29 CFR 825.110(a)`, `Cal. Lab. Code 203`. (The sections are a download, `sh scripts/get_corpus.sh`; a
   reply that ends with “Not in this corpus” says what was not read, and you pass that on.) Take a named law if one fits. Do not
   stretch one that almost fits: check the place first. For a section, `form: "text"` gives its official words and `form: "links"`
   everything that it cites and everything that cites it.
2. `ask` with the facts you already have. Leave out what you do not know; never guess a fact. The names are in `laws` with `law`.
3. Read the first word of the reply.

   | | |
   | --- | --- |
   | `SETTLED` | Give the answer. No missing fact can change it. |
   | `RANGE`, `OPEN` | Say what already holds, then put the first question under “Ask next” to the person and call `ask` again. |
   | `GUESSED` | It rests on a fact that you put into `guesses`. Ask for that fact; do not give the answer as settled. |
   | `TAKEN AS USUAL` | Nobody mentioned these facts, and the law file says how they usually are. The answer stands. If the person or the file says otherwise, give the fact and ask again. Do not make a caveat of each. |
   | `COURT` | No fact is missing: a court decides within this range. Give the range and the cases that set it. Do not pick a number. |
   | `SILENT` | The law does not say. That is the answer. |
   | `CONTRADICTION` | The law says two things. Give both provisions. |

4. Give the provision and its quoted words (only what stands between “ ”; the rest is Eagle's wording) with the answer, and the parts under “Not covered” that could matter to this person.
   Say that this is information and not legal advice.
5. `report` when the person wants something to keep or to show. It returns the folder with the page, the data and the proof.

`SETTLED` means settled for the facts you gave. A fact that you filled in yourself makes the answer yours and not the law's: put
it into `guesses`, and if the answer without it is a range, give the range. If the person wants one number, give it with its condition in the same
sentence. A `claim` in a law file is a statement that `check` tests. It may be false, and it does not contradict an answer.

A fact with a word such as “reasonable” or “wilful” in it is a judgement. Ask the person what happened, say how you read it, and say
that somebody else could read it differently.

For something planned, use `path` with dated events. It says when a rule breaks, which events cause it and what would avoid it.
The first word is `BREAKS`, `KEEPS` or `OPEN`; a duty that is open because a fact is missing is not kept. Rules listed
under “check first” are not settled on the changed plan: ask about them before you suggest it. Do not suggest a change whose only
purpose is to get around a rule.

## Adding or changing a law

Call `compile` without text for the guide (also in `docs/LANGUAGE.md`). Then:

1. Get the official text, from the official publisher, and save it under `sources/`. Never write a quote from memory.
2. Write the file under `law/`. One clause for one provision. List what you leave out with `omits`.
3. `compile` it until every quote is found and both forms read back.
4. Read the prose next to the official text, sentence by sentence.
5. `check` it. Every gap, conflict and false claim is either in the law or in your file: find out which.
6. Write the rule a second time in `tests/run.py`, from the statute and not from your file, and run the tests.

## Working on Eagle itself

- `Eagle/Core` and `Eagle/Lang` are what people have to trust. No `sorry`, no `native_decide`, no new axioms; `tests/run.py` checks.
- After a change to the facts of a law, run `python3 scripts/write_types.py`, so that the clients in `sdk/` know them.
- `Eagle/Solve` may be clever, because its results are checked. If it cannot find a proof it must say “open”.

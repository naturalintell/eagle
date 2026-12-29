# Contributing to Eagle

Thank you for helping. Most contributions are law files in plain text, and need no Lean.

## Good first contributions

| What | Where | Lean? |
| --- | --- | --- |
| An answer that does not match the law | [open an issue](https://github.com/naturalintell/eagle/issues/new/choose) | no |
| A law that is missing | [law](law), by the [language guide](docs/LANGUAGE.md) | no |
| A mistake in a statute or regulation | [findings](findings), with its proof | no |
| An example from work: payroll, layoffs, a company policy | [examples](examples) | no |
| A client or an integration | [sdk](sdk), [skills](skills), [editors](editors) | no |
| The language, the solver or a theorem | [Eagle](Eagle) | yes |

## Set up

```bash
lake build
```

```bash
python3 tests/run.py
```

## Add a law

1. **Get the official text** from the official publisher and save it under `sources/`. Never quote from memory.
2. **Write the file** under `law/`, one clause for one provision. List what you leave out with `omits`.
3. **Compile it** with `eagle compile` until every quote is found and both forms, code and English, read back.
4. **Read the English** next to the official text, sentence by sentence.
5. **Check it** with `eagle check`. Every gap, conflict or false claim is either in the law or in your file: find out which.
6. **Write the rule a second time** in the tests, from the statute and not from your file, and compare.

An agent can do all six: [AGENTS.md](AGENTS.md) has the same steps for it.

## Rules

- **Never name a private person** in an issue, a test or an example. Invent the example.
- **A wrong answer comes first.** It is fixed before anything new is added.
- **No `sorry`, no `native_decide`, no new axioms** in what people have to trust. The tests check.

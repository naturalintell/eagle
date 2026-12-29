# Three small apps

They work offline and need the program: a source tree with `lake build` done, or an [installed copy](../../docs/USE.md).

| | |
| --- | --- |
| [`ci/`](ci/check.py) | Fails a build when a planned layoff or a pay table breaks a rule. A missing fact does not pass: exit code 2. |
| [`support/`](support/server.js) | The back end of a support assistant. A language model proposes facts, and one counts only with the person's own words. |
| [`spreadsheet/`](spreadsheet/exceptions.py) | 200 people who left, checked in one run, and a new table with the exceptions. |

```bash
python3 examples/apps/ci/check.py
```

```bash
python3 examples/apps/spreadsheet/exceptions.py
```

```bash
node examples/apps/support/server.js
```

The names, plans and pay in them are made up. `ci/` in GitHub Actions:

```yaml
- run: pip install eagle-law        # once it is on PyPI; until then, the wheel from the release
- run: python3 check.py compliance/ # a folder with plans/*.json and pay.csv
```

Information about the law, not legal advice. Have a lawyer check before you rely on an answer.

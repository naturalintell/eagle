#!/usr/bin/env python3
"""A check for CI: it fails when a planned layoff or a pay table breaks a rule.

    python3 check.py [FOLDER]      FOLDER holds plans/*.json and pay.csv; this folder if it is left out

Exit code 0: nothing is broken. 1: a rule is broken. 2: a fact is missing or wrong, so nobody can say. A missing fact never passes."""

import csv, json, pathlib, sys

try:
    import eagle_law
except ImportError:  # inside this repository
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "sdk/python"))
from eagle_law import Eagle, EagleError

here = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else __file__).resolve()
here = here if here.is_dir() else here.parent
eagle = Eagle()
broken, unclear, omits = 0, 0, set()


def say(kind, file, text):
    global broken, unclear
    broken += kind == "error"
    unclear += kind == "warning"
    print(f"::{kind} file={file}::{text}")  # GitHub shows these lines beside the file


for path in sorted((here / "plans").glob("*.json")):
    plan = json.loads(path.read_text())
    try:
        result = eagle.plan(plan["law"], plan["facts"], plan["plan"])
    except EagleError as e:
        say("warning", path.name, e)
        continue
    omits.update(result.omits)
    for b in result.breaches:
        causes = ", ".join(c["event"] for c in b["caused_by"])
        way_out = b.get("instead", {}).get("say", "no later day within 400 days would do")
        say("error", path.name, f"On {b['on']} the plan breaks the rule that {b['say']}. Causes: {causes}. {way_out[0].upper()}{way_out[1:]}.")
    for o in result.open:
        ask = "; ".join(f"{q.name} ({q.ask})" for q in o["needs"][:2])
        say("warning", path.name, f"On {o['on']} it is open whether the plan keeps the rule that {o['say']}. Add to its facts: {ask}")

with open(here / "pay.csv", newline="") as f:
    rows = list(csv.DictReader(f))
facts = [{k: v for k, v in r.items() if v and k not in ("job", "treated_as_exempt")} for r in rows]
for row, answers in zip(rows, eagle.ask_many("overtime", facts, want="exempt", why=True)):
    if isinstance(answers, EagleError):
        say("warning", "pay.csv", f"{row['job']}: {answers}")
        continue
    omits.update(answers.omits)
    exempt = answers["exempt"]
    if row["treated_as_exempt"] == "yes" and not exempt.settled:
        q = answers.next_question()
        say("warning", "pay.csv", f"{row['job']}: cannot tell whether overtime is owed. {q.ask if q else exempt.say}")
    elif row["treated_as_exempt"] == "yes" and not exempt.value:
        say("error", "pay.csv", f"{row['job']} is treated as exempt from overtime, but {exempt.say} under the tests checked here, because {'; '.join(exempt.because)}.")

print(f"\n{broken} broken, {unclear} unclear. Not checked:")
print("\n".join(f"- {o}" for o in sorted(omits)))
print("Information about the law, not legal advice.")
sys.exit(1 if broken else 2 if unclear else 0)

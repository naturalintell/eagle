#!/usr/bin/env python3
"""A spreadsheet of people who left, checked in one run: who was paid late under California law, and what it costs.

    python3 exceptions.py [leavers.csv] [exceptions.csv]

Every column that is named like a fact of the law is used; others are kept as they are. An empty cell is a fact that is not known."""

import csv, pathlib, sys
from decimal import Decimal

try:
    import eagle_law
except ImportError:  # inside this repository
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "sdk/python"))
from eagle_law import Eagle, EagleError

LAW, WANT = "final_pay", ["pay_on_time", "penalty"]
source = sys.argv[1] if len(sys.argv) > 1 else pathlib.Path(__file__).with_name("leavers.csv")
target = sys.argv[2] if len(sys.argv) > 2 else "exceptions.csv"

eagle = Eagle()
names = {f["name"] for f in eagle.law(LAW)["facts"]}
with open(source, newline="") as f:
    rows = list(csv.DictReader(f))

found, least, most = [], Decimal(0), Decimal(0)
for row, a in zip(rows, eagle.ask_many(LAW, [{k: v for k, v in r.items() if k in names and v} for r in rows], want=WANT)):
    if isinstance(a, EagleError):
        found.append({**row, "finding": "cannot be read", "least": "", "most": "", "why": str(a)})
        continue
    duty, penalty = a["pay_on_time"], a["penalty"]
    if duty.settled and not duty.broken:
        continue
    question = a.next_question()
    least += penalty.low
    most += penalty.high if penalty.high is not None else 0
    found.append({**row, "finding": "paid late" if duty.settled else "unclear", "least": penalty.low, "most": "no limit known" if penalty.high is None else penalty.high,
                  "why": "; ".join(f"{p.pin} {p.title}" for p in penalty.provisions) + (f". Still to ask: {question.ask}" if question else "")})

with open(target, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=[*rows[0], "finding", "least", "most", "why"])
    w.writeheader()
    w.writerows(found)

count = lambda k: sum(x["finding"] == k for x in found)
print(f"{len(rows)} people: {len(rows) - len(found)} in order, {count('paid late')} paid late, {count('unclear')} unclear, {count('cannot be read')} that cannot be read.")
print(f"Penalties between ${least:,.2f} and ${most:,.2f}. The gap is open until somebody says why the pay was late.")
print(f"The exceptions are in {target}. Information about the law, not legal advice.")

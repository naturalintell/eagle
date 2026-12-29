#!/usr/bin/env python3
"""Which law is in the corpus, body by body, with the day of its text: docs/COVERAGE.md.

    python3 scripts/coverage.py CORPUS SECTIONS > docs/COVERAGE.md
"""
import collections, datetime, json, os, sys
from places import STATES

# bodies of law of which a part is missing, or older than the rest
PARTS = {
    "ar": "Constitution: before the amendments approved in November 2026. Regulations: 8 of 1,123 parts are missing",
    "ca": "Regulations: titles 8 and 18, and parts of titles 1, 2, 3 and 10",
    "dc": "Regulations: all titles but 2 and 13",
    "hi": "Regulations: 731 of 962 chapters",
    "il": "Statutes: three quarters of the sections are compared with the text on the State's own site; among the rest, a few dozen may be cut short",
    "ma": "Regulations: 474 of 4,261 rules are missing, among them the building code",
    "ms": "Statutes: some 500 sections that name a day of their own repeal are kept as in force",
    "ne": "Regulations: one chapter is missing",
    "nm": "Regulations: 19.27.28 is missing",
    "wi": "Regulations: 108 rules have only their heading",
    "me": "Regulations: rules changed since April 2025 stand as they were then; 64 files could not be read",
    "nj": "Regulations: from the agencies' own chapters and archived pages, most of 2019 to 2026",
    "ny": "Regulations: Health, and parts of the other titles",
    "ok": "Regulations: 40 titles; without Human Services and Taxation, and with a part of Health",
    "ri": "Regulations: five parts are missing",
    "tn": "Constitution: before the amendments approved in November 2026. Regulations: each chapter as last archived; a quarter of the rules stand as before 2010",
    "tx": "Regulations: parts of titles 1, 16, 19, 22, 28 and 40",
}
KINDS = (("code", "Statutes"), ("const", "Constitution"), ("admin", "Regulations"))


def day(t): d = datetime.date.fromisoformat(t); return f"{d:%b} {d.day}, {d.year}"


def dates(path):
    """The day that most sections in force have, or the two ends if they are more than two months apart and no day has two thirds of them."""
    c = collections.Counter()
    with open(path, encoding="utf-8") as f:
        for l in f:
            r = json.loads(l)
            if r["status"] == "inForce" and r.get("date"): c[r["date"][:10]] += 1
    if not c: return ""
    n, (top, k), all_ = sum(c.values()), c.most_common(1)[0], sorted(c.elements())
    lo, hi = all_[n // 20], all_[-1 - n // 20]
    near = abs((datetime.date.fromisoformat(hi) - datetime.date.fromisoformat(lo)).days) <= 62
    return day(top) if k * 3 >= 2 * n or near else f"{lo[:4]} to {hi[:4]}" if lo[:4] != hi[:4] else hi[:4]


def main():
    corpus, sections = sys.argv[1:3]
    total = json.load(open(f"{corpus}/corpus.json")); s = lambda k: sum(c.get(k, 0) for c in total.values())
    print(f"""# What is in the corpus

{s('programs'):,} programs for {s('sections'):,} sections in force: {s('rules'):,} rules and {s('references'):,} links. Every program compiles.
The other {s('sections') - s('programs'):,} sections have their words here and no program: most hold only a heading, a date or a note, and in a few Eagle finds no rule.

`scripts/get_corpus.sh` downloads federal law and 27 of the states: Alabama, Alaska, California, Connecticut, Delaware, Florida, Illinois, Iowa, Kentucky, Maine, Minnesota, Missouri,
Montana, Nevada, North Carolina, North Dakota, Oregon, South Carolina, South Dakota, Texas, Utah, Vermont, Virginia, Washington, West Virginia, Wisconsin and Wyoming. Not in the
download: the other 23 states and the District of Columbia, the regulations of Maine and Texas, the constitution of Texas, most of California's regulations, and the official words of the sections. Most
links from state law to federal law are read from those words, so a corpus without them has few of these links. Eagle's replies say so.

## Federal law

| | Sections in force | Rules |
| --- | ---: | ---: |""")
    names = {"us/usc": "United States Code", "us/cfr": "Code of Federal Regulations", "us/const": "Constitution", "us/pl": "Public laws outside the Code", "us/pres": "Orders and proclamations of the President", "us/scotus": "Holdings of the Supreme Court", "us/fr": "Agency guidance in the Federal Register"}
    for b, c in total.items():
        if b.startswith("us/"): print(f"| {names.get(b, b)} | {c['sections']:,} | {c['rules']:,} |")
    print("""
## The States

Sections in force, and the day of the text. Two years stand for a body of law whose parts have different days. `eagle read … --text` prints the day of a section. An empty field: that
body of law is not in the corpus. Where no day stands, the source gives none.

| | Statutes | | Constitution | | Regulations | |
| --- | ---: | --- | ---: | --- | ---: | --- |""")
    for x in sorted((k for k in STATES if k != "us"), key=lambda k: STATES[k][0]):
        row = []
        for k, _ in KINDS:
            c, f = total.get(f"{x}/{k}"), f"{sections}/{x}-{k}.jsonl"
            row += [f"{c['sections']:,}" if c else "", dates(f) if c and os.path.exists(f) else ""]
        if any(row): print(f"| {STATES[x][0]} | " + " | ".join(row) + " |")
    print("\nGaps, and texts older than the rest:\n\n| | |\n| --- | --- |")
    gaps = {x: [t] for x, t in PARTS.items()}
    for b, c in total.items():  # what came as rules and without its words
        x, k = b.split("/")
        if x != "us" and c.get("texts", 0) < .97 * c["sections"]: gaps.setdefault(x, []).append(f"{dict(KINDS)[k]}: {round(100 - 100 * c.get('texts', 0) / c['sections'])}% of the sections have their rules here and not their words")
    for x, l in sorted(gaps.items(), key=lambda p: STATES[p[0]][0]): print(f"| {STATES[x][0]} | {'. '.join(l)} |")


if __name__ == "__main__": main()

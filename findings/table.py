#!/usr/bin/env python3
"""Write the tables in docs/FINDINGS.md from findings/*/finding.json.

    python3 findings/table.py
"""
import json, pathlib, re

HOME = pathlib.Path(__file__).resolve().parent.parent
DOC = HOME / "docs/FINDINGS.md"


def cell(s):
    return s.replace("|", "\\|")


def table(rows):
    out = ["| | Provision | What the text does | Who it touches | In practice |", "| --- | --- | --- | --- | --- |"]
    for n, (name, f) in enumerate(rows, 1):
        prov = "<br>".join(f"[{a}]({u})" for a, u in f["provisions"])
        out.append(f"| {n} | {prov}<br>[{name}](../findings/{name}/) | {cell(f['says'])} | {cell(f['who'])} | {cell(f['practice'])} |")
    return "\n".join(out)


def text(old):
    every = sorted(((p.parent.name, json.loads(p.read_text())) for p in HOME.glob("findings/*/finding.json")), key=lambda x: x[1]["rank"])
    parts = {"fault": [x for x in every if x[1]["kind"] != "design"], "design": [x for x in every if x[1]["kind"] == "design"]}
    for k, rows in parts.items():
        old = re.sub(rf"(<!-- {k} -->\n).*?(<!-- end -->)", lambda m: m[1] + table(rows) + "\n" + m[2], old, flags=re.S)
    return old


if __name__ == "__main__":
    DOC.write_text(text(DOC.read_text()))

#!/usr/bin/env python3
"""Write the names of laws, facts and conclusions into the two clients, so that an editor completes them.

    python3 scripts/write_types.py            after a change to a law
    python3 scripts/write_types.py --check    exit code 1 if the clients name something that the laws no longer have

The clients work with every law that the program knows, also with one that has no types yet."""

import json, keyword, os, re, subprocess, sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.environ.get("EAGLE_BIN") or os.path.join(HOME, ".lake/build/bin/eagle")
PY, TS = os.path.join(HOME, "sdk/python/eagle_law/laws.py"), os.path.join(HOME, "sdk/typescript/laws.d.ts")


def details():
    def lines(rs):
        out = subprocess.run([BIN, "lines"], cwd=HOME, env={**os.environ, "EAGLE_HOME": HOME}, input="".join(json.dumps(r) + "\n" for r in rs), capture_output=True, text=True, check=True).stdout
        return [json.loads(l) for l in out.splitlines()]

    ids = [l["id"] for l in lines([{"tool": "laws", "args": {}}])[0]["laws"]]
    return lines([{"tool": "laws", "args": {"law": i}} for i in ids])


UNITS = {"days", "weeks", "months", "years", "hours", "minutes", "percent", "a whole number"}


def py_type(f):
    kind = f["kind"]
    if kind == "a list":
        return "Members"
    if kind.startswith("one of: "):
        return "Literal[" + ", ".join(json.dumps(o, ensure_ascii=False) for o in f["options"]) + "]"
    return {"yes or no": "YesNo", "money": "Money", "date": "Date"}.get(kind, "Number")


def ts_type(f):
    kind = f["kind"]
    if kind == "a list":
        return "({ name?: string; " + " ".join(f"{m['name']}?: {ts_type(m)};" for m in f["members"]) + ' } | "more")[]'
    if kind.startswith("one of: "):
        return " | ".join(json.dumps(o, ensure_ascii=False) for o in f["options"])
    return {"yes or no": "YesNo", "money": "Money", "date": "DateText"}.get(kind, "Amount")


def ts_value(c):
    kind = c["kind"]
    if kind == "a duty":
        return "Verdict"
    if kind.startswith("one of: "):
        return ts_type(c)
    return {"yes or no": "boolean", "money": "number", "date": "string"}.get(kind, "boolean | number" if kind.startswith("decided") else "number")


def lists(d):
    """The lists of a law, such as its employees, each with the facts of one member."""
    by = {f["name"]: f for f in d["facts"]}
    return [{**l, "kind": "a list", "members": [by[n] for n in l["facts"]]} for l in d.get("lists", [])]


def given(d):
    """What can be given: the facts that do not belong to a member of a list, and the lists."""
    inside = {n for l in d.get("lists", []) for n in l["facts"]}
    return [f for f in d["facts"] if f["name"] not in inside] + lists(d)


def hint(f):
    if f["kind"] == "a list":
        return f["ask"] + " Each member has: " + "; ".join(f"{m['name']} ({hint(m)})" for m in f["members"]) + '. The list counts as complete unless it ends with "more".'
    unit = f" In {f['kind']}." if f["kind"] in UNITS - {"a whole number"} else ""
    return f["ask"] + unit + (f" ({f['window'][0].upper()}{f['window'][1:]}.)" if f.get("window") else "")


def python(ds):
    names = [d["law"]["id"] for d in ds]
    out = ['"""One function for each law; its arguments are the facts. Written by scripts/write_types.py; do not edit."""', "",
           "from __future__ import annotations", "", "import datetime", "from decimal import Decimal", "from typing import Any, Dict, Literal, Optional, Sequence, Union", "",
           "from .client import Facts", "",
           "#: a fact can also be a range: at_least(50), between(900, 1100), or text such as \">= 50\"", "Range = Dict[str, Any]",
           "YesNo = bool", "Money = Union[Decimal, int, float, str, Range]", "Date = Union[datetime.date, str, Range]", "Number = Union[int, str, datetime.timedelta, Range]",
           "Members = Sequence[Union[Dict[str, Any], str]]", ""]
    for d in ds:
        law, facts = d["law"], given(d)
        arg = lambda f: f["name"].replace(".", "_") + ("_" if keyword.iskeyword(f["name"]) else "")
        out += ["", f"def {law['id']}(", "    *,"] + [f"    {arg(f)}: Optional[{py_type(f)}] = None," for f in facts] + [") -> Facts:"]
        doc = [f"{law['title']} ({law['place']}).", ""]
        doc += ["What people ask, and the names of the answers:"] + [f"    {q['text']}  ->  {', '.join(q['answers'])}" for q in d["questions"]] + ["", "Leave out what is not known; never guess.", ""]
        doc += [f":param {arg(f)}: {hint(f)}" for f in facts]
        if d.get("omits"):
            doc += ["", "Not covered:"] + [f"    {o}" for o in d["omits"]]
        body = [("    " + l).rstrip() for l in "\n".join(doc).replace("\\", "\\\\").replace('"""', "'''").split("\n")]
        out += ['    """' + body[0].lstrip()] + body[1:] + ['    """']
        out += [f"    return Facts({json.dumps(law['id'])}, {{" + ", ".join(f"{json.dumps(f['name'])}: {arg(f)}" for f in facts) + "})", ""]
    out += ["", "__all__ = [" + ", ".join(json.dumps(n) for n in names) + "]", ""]
    return "\n".join(out)


def typescript(ds):
    name = lambda i: "".join(p.capitalize() for p in i.split("_"))
    safe = lambda s: s.replace("*/", "* /")
    out = ["// The facts and conclusions of each law. Written by scripts/write_types.py; do not edit.", "",
           'import type { Amount, DateText, Money, Verdict, YesNo } from "./index.js";', ""]
    for d in ds:
        out += [f"/** {safe(d['law']['title'])} ({safe(d['law']['place'])}). Leave out what is not known; never guess. */", f"export interface {name(d['law']['id'])}Facts {{"]
        out += [f"  /** {safe(hint(f))} */\n  {f['name'] if f['name'].isidentifier() else json.dumps(f['name'])}?: {ts_type(f)};" for f in given(d)] + ["}", ""]
        out += [f"export interface {name(d['law']['id'])}Answers {{"]
        out += [f"  /** {safe(c['phrase'])} */\n  {c['name']}: {ts_value(c)};" for c in d["conclusions"]] + ["}", ""]
    out += ["export interface Laws {"] + [f"  {d['law']['id']}: {{ facts: {name(d['law']['id'])}Facts; answers: {name(d['law']['id'])}Answers }};" for d in ds] + ["}", ""]
    return "\n".join(out)


def named(text):
    """Every law with its facts, as the Python file names them."""
    return {m[1]: set(re.findall(r'"([\w.]+)": ', m[2])) for m in re.finditer(r'return Facts\("(\w+)", \{(.*)\}\)', text)}


if __name__ == "__main__":
    ds = details()
    if "--check" in sys.argv:
        have, now = named(open(PY).read()), named(python(ds))
        gone = [f"{l}.{f}" for l, fs in have.items() for f in sorted(fs - now.get(l, set()))]
        new = [l for l in now if l not in have] + [f"{l}.{f}" for l in now if l in have for f in sorted(now[l] - have[l])]
        print("gone: " + ", ".join(gone) if gone else f"{len(have)} laws agree" + (f"; without types yet: {', '.join(new)}" if new else ""))
        if gone or new:
            print("run python3 scripts/write_types.py")
        sys.exit(1 if gone else 0)
    for path, text in ((PY, python(ds)), (TS, typescript(ds))):
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        print(f"{os.path.relpath(path, HOME)}: {len(ds)} laws, {sum(len(d['facts']) for d in ds)} facts")

#!/usr/bin/env python3
"""Every finding in findings/ proved again.

    lake build && python3 tests/findings_test.py            all of them, about ten seconds
    python3 tests/findings_test.py oil-spill-floor          only this one, with what was proved
    python3 tests/findings_test.py --official               also compare the excerpts with the downloaded official texts

For each finding:

1. The law compiles and every quote stands in the excerpt of the official text.
2. `eagle check` finds the fault that finding.json names, and no other.
3. The cases in finding.json come out as written there. Their answers were worked out by hand from the statute, not by Eagle.
4. The mended law has no gap and no conflict, and all of its claims are proved.
5. With the faulty situations taken out, the law as it stands has no fault, and it gives the same answers as the mended law in
   every other situation (`inner` names steps of the calculation that may differ). So the fault is where we say it is, and the repair changes nothing else.
"""
import json, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HOME = pathlib.Path(__file__).resolve().parent.parent
BIN = HOME / ".lake/build/bin/eagle"
AT_ONCE = 3  # this machine is shared


def eagle(*args):
    r = subprocess.run([str(BIN), *map(str, args), "--json"], cwd=HOME, capture_output=True, text=True)
    try:
        return json.loads(r.stdout)
    except ValueError:
        raise AssertionError(f"eagle {' '.join(map(str, args))}: {(r.stderr or r.stdout).strip()[:300]}")


def faults(c):
    """What `eagle check` found, as short lines. That a quote cannot be written as prose says nothing about the law."""
    return sorted([f"{f['kind']} {f['where']}" for f in c["findings"] if f["kind"] != "one form only"] + [f"claim {x['id']} is false" for x in c["claims"] if x["status"] != "proved"])


def result(a):
    return {"silent": "silent", "contradiction": "contradiction"}.get(a["status"], a["value"])


def prove(name, tmp):
    d = HOME / "findings" / name
    f = json.loads((d / "finding.json").read_text())
    law, mended, said = d / "law.law", d / "mended.law", []

    found = faults(eagle("check", law))
    assert found == f["fault"], f"the check finds {found}, finding.json says {f['fault']}"
    assert found, "there is no fault"
    said.append("the fault: " + "; ".join(found))

    for case in f["cases"]:
        got = {a["name"]: result(a) for a in eagle("ask", law, *[f"{k}={v}" for k, v in case["facts"].items()])["answers"]}
        for k, want in case["answers"].items():
            if k not in got:  # not among the answers to the question of the law: ask for it by name
                got[k] = next(result(a) for a in eagle("ask", law, k, *[f"{x}={v}" for x, v in case["facts"].items()])["answers"] if a["name"] == k)
            assert got[k] == want, f"{case['facts']}: {k} is {got[k]}, worked out by hand it is {want}"
        said.append(f"by hand and by Eagle: {case['facts']} gives {case['answers']}")

    if f["repair"] is None:
        assert not mended.exists()
        return said + ["a step that the legislature chose; there is nothing to repair"]
    assert faults(eagle("check", mended)) == [], f"the mended law still has {faults(eagle('check', mended))}"
    said.append("the mended law has no gap and no conflict, and its claims are proved")

    if f["outside"] is None:  # the law has no facts: there is one situation only
        return said
    copies = []
    for x in (law, mended):
        to = tmp / f"{name}-{x.name}"
        to.write_text(x.read_text() + f'\ngiven "the case lies outside the fault": not ({f["outside"]}).\n')
        copies.append(to)
    left = [x for x in faults(eagle("check", copies[0])) if not x.startswith("never")]
    assert left == [], f"outside the faulty situations there is still {left}"
    changed = [c["name"] for c in eagle("check", copies[0], "--against", copies[1])["conclusions"] if not c["same"] and c["name"] not in f.get("inner", [])]
    assert changed == [], f"outside the faulty situations the repair changes {changed}"
    inside = [c["name"] for c in eagle("check", law, "--against", mended)["conclusions"] if not c["same"]]
    assert inside, "the repair changes nothing at all"
    return said + [f"unless {f['outside']}: the law has no fault, and the mended law gives the same answers"]


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    every = sorted(p.parent.name for p in (HOME / "findings").glob("*/finding.json"))
    bad = 0
    with tempfile.TemporaryDirectory() as t, ThreadPoolExecutor(AT_ONCE) as pool:
        jobs = [(n, pool.submit(prove, n, pathlib.Path(t))) for n in names or every]
        for n, j in jobs:
            try:
                said = j.result()
                print(f"ok    {n}" + "".join(f"\n      {s}" for s in said if names))
            except Exception as e:
                bad += 1
                print(f"FAIL  {n}: {e}")
    if not names:
        table = (HOME / "docs/FINDINGS.md").read_text()
        for n in every:
            if f"../findings/{n}/" not in table:
                bad += 1
                print(f"FAIL  {n} is not in docs/FINDINGS.md")
            elif json.loads((HOME / "findings" / n / "finding.json").read_text())["says"] not in table:
                bad += 1
                print(f"FAIL  docs/FINDINGS.md says something else about {n}: run python3 findings/table.py")
        for n in re.findall(r"\.\./findings/([a-z0-9-]+)/", table):
            if n not in every and n != "official":
                bad += 1
                print(f"FAIL  docs/FINDINGS.md names {n}, which is not there")
    if "--official" in sys.argv:
        bad += subprocess.run([sys.executable, "-I", str(HOME / "findings/official/excerpt.py"), "--check", *names]).returncode
    print(f"{len(names or every)} findings, {bad} failures")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

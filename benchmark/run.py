#!/usr/bin/env python3
"""Ask every task in every setup, each time in a new conversation, and score the last line of each reply by program.

    python3 benchmark/run.py ask tasks.json REPLIES [--model claude-haiku-5-5] [--effort low] [--setups search,python,eagle] [--times 3] [--only ID,ID] [--at-once 6]
    python3 benchmark/run.py score tasks.json REPLIES [--out results.json] [--summary summary.json]

Setups: `search` has the web, full-text search over the official texts, and a calculator; `python` has all that and writes and runs programs; `eagle` has all that `search` has, and Eagle.
Everything runs through `claude -p` in an empty folder, without memory, settings or other servers of the person who runs it. What has been asked already is not asked again.
"""
import argparse, collections, json, os, re, statistics, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
HOME = HERE.parent
SETUPS = ("search", "python", "eagle")
TOOLS = ["laws", "ask", "table", "rule", "path", "report"]
SKILL = (HOME / "skills/eagle-law/SKILL.md").read_text(encoding="utf-8").split("---", 2)[2].strip()
EXTRA = {"search": "", "python": "\n\nYou can also write and run programs in Python (`python`). The files of the person are in its folder.", "eagle": "\n\n" + SKILL}


KINDS = {"trace": ("Trace a federal law", "every federal provision that points to a chapter"), "nation": ("Trace it through 50 states", "every state statute that points to a federal act"),
         "state": ("Trace a state law", "every section of a state's code that points to a chapter"), "pay": ("Audit pay", "overtime, breaks, minimum wage, exempt staff"),
         "firm": ("Audit leave, stock and deals", "family leave, health care, layoffs, options, merger filings")}


def ask(q, setup, model, effort, limit=900):
    text = q["question"] + "".join(f"\n\nAttached file {name}:\n{t.strip()}" for name, t in (q.get("files") or {}).items())
    with tempfile.TemporaryDirectory(prefix="ask-") as d:
        d = Path(d); (d / "files").mkdir(); (d / "work").mkdir()
        for name, t in (q.get("files") or {}).items(): (d / "files" / name).write_text(t, encoding="utf-8")
        keep = {k: os.environ[k] for k in ("EAGLE_US_LAW", "EAGLE_BENCHMARK_INDEX", "EAGLE_CORPUS", "EAGLE_STATE_SECTIONS") if k in os.environ}
        servers = {"texts": {"command": sys.executable, "args": [str(HERE / "texts.py")] + (["--python", str(d / "files")] if setup == "python" else []), "env": keep}}
        names = ["WebSearch", "WebFetch"] + [f"mcp__texts__{n}" for n in ("search", "read", "calculate") + (("python",) if setup == "python" else ())]
        cmd = []
        if setup == "eagle":
            servers["eagle"] = {"command": os.environ.get("EAGLE_BIN", str(HOME / ".lake/build/bin/eagle")), "args": ["mcp"], "env": {**keep, "EAGLE_HOME": str(HOME), "EAGLE_FILES": str(d / "files")}}
            names += [f"mcp__eagle__{n}" for n in TOOLS]
            cmd = ["--disallowedTools", "mcp__eagle__check", "mcp__eagle__compile", "mcp__eagle__verify"]
        (d / "servers.json").write_text(json.dumps({"mcpServers": servers}))
        (d / "system.txt").write_text((HERE / "instructions.txt").read_text(encoding="utf-8").strip() + EXTRA[setup] + "\n", encoding="utf-8")
        cmd = ["claude", "-p", "--model", model, "--tools", "WebSearch,WebFetch", "--strict-mcp-config", "--mcp-config", str(d / "servers.json"), "--setting-sources", "", "--disable-slash-commands", "--no-session-persistence",
               "--system-prompt-file", str(d / "system.txt"), "--output-format", "stream-json", "--verbose", "--permission-mode", "dontAsk", "--allowedTools", *names, *cmd] + (["--effort", effort] if effort else [])
        env = {k: v for k, v in os.environ.items() if not k.startswith(("CLAUDE_CODE_", "CLAUDECODE", "EAGLE_"))}
        t = time.time()
        try: r = subprocess.run(cmd, input=text, capture_output=True, text=True, cwd=d / "work", env=env, timeout=limit)
        except subprocess.TimeoutExpired: return {"id": q["id"], "setup": setup, "seconds": limit, "reply": "", "calls": [], "ok": True}
    out, open_ = {"id": q["id"], "setup": setup, "model": model, "seconds": round(time.time() - t, 1), "calls": [], "reply": "", "ok": False, "why": (r.stderr or r.stdout)[-300:]}, {}
    for line in r.stdout.split("\n"):
        try: m = json.loads(line)
        except json.JSONDecodeError: continue
        for b in (m.get("message") or {}).get("content") or []:
            if isinstance(b, dict) and b.get("type") == "tool_use":
                open_[b["id"]] = {"tool": b["name"], "input": b["input"]}; out["calls"].append(open_[b["id"]])
            if isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") in open_:
                c = b.get("content"); open_[b["tool_use_id"]]["result"] = (c if isinstance(c, str) else "\n".join(x.get("text", "") for x in c or [] if isinstance(x, dict)))[:3000]
        if m.get("type") == "result":
            u = m.get("usage", {})
            out.update(reply=m.get("result") or "", ok=not m.get("is_error"), why="", cost_usd=m.get("total_cost_usd"),
                       tokens=u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("output_tokens", 0))
    return out


def answer(q, reply):
    """What the last line says, in the form of the key."""
    line = next((l for l in reversed(reply.split("\n")) if "answer:" in l.lower()), "")
    line, form = re.sub(r"[*_`]", "", line.split(":", 1)[-1]).replace("–", "-").replace("—", "-").replace("‑", "-"), q["form"]
    if form == "places": return sorted(set(f"{a} {b}" for a, b in re.findall(r"\b(\d+)\s*(?:U\.?S\.?C\.?|C\.?F\.?R\.?)?\s*§?§?\s*(\d+[A-Za-z]*(?:[.-][0-9A-Za-z]+)*)", line)))
    if form == "state-places":  # “TX Gov’t Code § 661.912” is TX 661.912; a number without letters before it belongs to the State named last
        out, xx = set(), ""
        for t in re.split(r"[,;]", re.sub(r"\(\w{1,5}\)", "", line)):
            m = re.match(r"\s*([A-Z]{2})\b", t); xx = m[1] if m else xx; n = re.findall(r"\d[\w.:/-]*", t[m.end():] if m else t)
            if xx and n: out.add(f"{xx} {n[-1].rstrip('.:-/') if xx == 'IL' else n[-1].rstrip('.:-/').split('/')[-1]}")  # “MA 21A/4C” is MA 4C; the sections of Illinois have two numbers
        return sorted(out)
    if form == "sections": return sorted(set(re.sub(r"\((?:\w{1,5})\)", "", n).rstrip(".:-") for n in re.findall(r"(?:\d+[A-Za-z]*-\d{1,2},\d{3}(?:\.\d+)?(?![\w-])|\d[\w.:-]*\w)(?:\(\w{1,5}\))*", line)))  # “81-8,227” is one number
    if form == "days": return re.findall(r"\d{4}-\d\d-\d\d", line)
    if form == "lines": return sorted(set(f"{int(n):03d}" for n in re.findall(r"\d+", line)))
    ns = [float(n.replace(",", "").rstrip(".")) for n in re.findall(r"\d[\d,]*(?:\.\d+)?", line)][: len(q["answer"])]  # what may follow in the line does not count
    return [round(100 * n) for n in ns] if form == "amounts" else ns


def right(q, reply):
    got, want = answer(q, reply), q["answer"]
    if q["form"] in ("amounts", "numbers"): return len(got) == len(want) and all(abs(a - b) <= (100 if q["form"] == "amounts" else .011) for a, b in zip(got, want))  # a dollar, for rounding line by line
    if q.get("either"): return set(got) - set(q["either"]) == set(want) - set(q["either"])  # places that count neither way: they name a section that the Code no longer has, or an old number
    return got in (want, q.get("or"))  # `or`: a line that turns on a part of a cent counts either way


def main():
    p = argparse.ArgumentParser(); p.add_argument("do", choices=["ask", "score"]); p.add_argument("tasks"); p.add_argument("replies"); p.add_argument("--model", default="claude-haiku-5-5"); p.add_argument("--effort", default="low")
    p.add_argument("--setups", default=",".join(SETUPS)); p.add_argument("--times", type=int, default=3); p.add_argument("--only"); p.add_argument("--at-once", type=int, default=6); p.add_argument("--out"); p.add_argument("--summary"); p.add_argument("--list", action="store_true")
    a = p.parse_args()
    tasks, home = json.loads(Path(a.tasks).read_text(encoding="utf-8")), Path(a.replies)
    if a.only: tasks = [q for q in tasks if any(q["id"].startswith(x) for x in a.only.split(","))]
    if a.do == "ask":
        todo = [(q, s, f) for k in range(1, a.times + 1) for q in tasks for s in a.setups.split(",") for f in [home / f"{q['id']}.{s}.{k}.json"] if not f.exists()]
        stop, home_ = threading.Event(), home.mkdir(parents=True, exist_ok=True)

        def one(job):
            q, s, f = job
            if stop.is_set(): return 0
            r = ask(q, s, a.model, a.effort)
            if not r["ok"]:
                print("not kept", f.name, r["why"][:200] or r["reply"][:200], flush=True)
                if re.search(r"limit|authenticat|log ?in|credit", r["why"] + r["reply"], re.I): stop.set()
                return 0
            f.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8"); return 1
        with ThreadPoolExecutor(a.at_once) as pool: n = sum(pool.map(one, todo))
        print(f"{n} of {len(todo)} asked"); sys.exit(n != len(todo))
    rows, by = [], collections.defaultdict(list)
    for q in tasks:
        for f in sorted(home.glob(f"{q['id']}.*.json")):
            r = json.loads(f.read_text(encoding="utf-8")); ok = right(q, r["reply"])
            rows.append({"id": q["id"], "kind": q["kind"], "setup": r["setup"], "time": int(f.name.split(".")[-2]), "right": ok, "answer": answer(q, r["reply"]), "seconds": r["seconds"], "cost_usd": r.get("cost_usd"), "calls": len(r["calls"])})
            by[r["setup"], q["kind"]].append(ok); by[r["setup"], "all"].append(ok)
    kinds = [k for k in dict.fromkeys(q["kind"] for q in tasks)] + ["all"]
    print(f"{'':8}" + "".join(f"{k:>12}" for k in kinds))
    for s in SETUPS: print(f"{s:8}" + "".join(f"{(f'{sum(by[s, k])}/{len(by[s, k])}' if by[s, k] else '-'):>12}" for k in kinds))
    if a.list:
        for q in tasks: print(q["id"], q["answer"], {s: [r["answer"] if not r["right"] else "ok" for r in rows if r["id"] == q["id"] and r["setup"] == s] for s in SETUPS})
    if a.out: Path(a.out).write_text(json.dumps(rows, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    if a.summary:
        share = lambda k: {s: round(sum(by[s, k]) / max(1, len(by[s, k])), 4) for s in SETUPS}
        name = {"claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-6": "Claude Sonnet 5.6", "claude-opus-5-6": "Claude Opus 5.6"}.get(a.model, a.model)
        Path(a.summary).write_text(json.dumps({"n": len(tasks), "times": max(r["time"] for r in rows), "model": name, "all": share("all"),
                                               "seconds": {s: round(statistics.median(r["seconds"] for r in rows if r["setup"] == s)) for s in SETUPS}, "calls": {s: round(statistics.mean(r["calls"] for r in rows if r["setup"] == s), 1) for s in SETUPS},
                                               "kinds": [{"key": k, "name": KINDS[k][0], "what": KINDS[k][1], **share(k)} for k in kinds[:-1]]}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

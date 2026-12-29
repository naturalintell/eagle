#!/usr/bin/env python3
"""What engineers put into a product: the clients, the example apps, the editor's check, the settings for agents.

    lake build && python3 tests/adoption_test.py

Uses at most three processes besides this one, and no network. The JavaScript parts are left out if there is no `node`."""

import csv, http.client, json, os, re, shutil, socket, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HOME / "sdk/python"))
from eagle_law import NotSettled, Eagle, EagleError, between, laws  # noqa: E402

ENV = {**os.environ, "EAGLE_BIN": str(HOME / ".lake/build/bin/eagle")}
os.environ["EAGLE_BIN"] = ENV["EAGLE_BIN"]
os.environ.pop("EAGLE_HOME", None)
ENV.pop("EAGLE_HOME", None)
NODE = shutil.which("node")
failed, lock = [], threading.Lock()

LATE = {"dismissed": True, "ended": "2026-11-02", "paid_on": "2026-11-20", "daily_wage": 200, "cut_short": False}


def test(what, ok, seen=""):
    with lock:
        print(("ok    " if ok else "FAIL  ") + what + ("" if ok else f"\n      {str(seen)[:800]}"), flush=True)
        if not ok:
            failed.append(what)


def error(f, kind=EagleError):
    try:
        f()
    except kind as e:
        return str(e)
    return ""


def run(*args, **k):
    return subprocess.run([str(a) for a in args], cwd=HOME, env=ENV, capture_output=True, text=True, timeout=50, **k)


def python_client():
    with Eagle() as p, tempfile.TemporaryDirectory() as d:
        a = p.ask(laws.final_pay(**LATE, wilful=True))
        test("Python: a settled answer has a value and its provisions", a["penalty"].value == Decimal(3600) and str(a["due"].value) == "2026-11-02" and a["pay_on_time"].broken and any("203" in x.pin and x.quote and x.url for x in a["penalty"].provisions), a)
        a = p.ask("final_pay", LATE)
        test("Python: a value that is not settled cannot be read", not a.settled and "wilful" in error(lambda: a["penalty"].value, NotSettled) and (a["penalty"].low, a["penalty"].high) == (0, 3600) and a.next_question().name == "wilful", a)
        a = p.ask("final_pay", LATE, guesses={"wilful": True, "quit_notice": 0})
        test("Python: an answer that rests on a guess is not settled, and the others are", a["penalty"].status == "guessed" and a["penalty"].guessed == ["wilful"] and a["days_late"].settled and bool(error(lambda: a["penalty"].value, NotSettled)), a)
        a = p.ask("startup_loss", {"loss": 1000, "joint": False, "person_holder": True, "issued_for": "money or other property", "domestic": True, "raised": 5000, "receipts_active": True}, want="ordinary_loss")
        test("Python: an answer that takes a fact as usual is settled, and is no guess", a["ordinary_loss"].value == 1000 and a["ordinary_loss"].guessed == [], a)
        said = {"workforce": ["sixty", "60"], "aggregate_hours": ["no"]}
        asked = []

        def reply(q):
            asked.append((q.name, bool(q.problem)))
            return said[q.name].pop(0) if said.get(q.name) else None

        a = p.interview("warn", reply=reply, want="give_notice")
        test("Python: an interview asks again after a reply that cannot be read, and stops when it is settled", a["give_notice"].settled and not a["give_notice"].broken and ("workforce", True) in asked, (a, asked))
        a = p.interview("final_pay", LATE, reply=lambda q: None, want="penalty")
        test("Python: an interview ends if the person does not know", a["penalty"].status == "range", a)
        j = json.loads((HOME / "examples/apps/ci/plans/columbus-reorg.json").read_text())
        plan = p.plan("warn", j["facts"], j["plan"], want="give_notice")
        test("Python: a plan breaks a rule on the right day", plan.verdict == "breaks" and "2027-03-29" in str(plan.breaches[0]["on"]), plan.breaches)
        less = {k: v for k, v in j["facts"].items() if k not in ("separate_causes",)}
        plan = p.plan("warn", less, j["plan"], want="give_notice")
        test("Python: a plan with a missing fact is open and not kept, and says what to ask", plan.verdict == "open" and "separate_causes" in [q.name for q in plan.open[0]["needs"]], plan.raw)
        plan = p.plan("warn", less, j["plan"], want="give_notice", guesses={"separate_causes": False})
        test("Python: a plan that rests on a guess is not a verdict", plan.verdict == "guessed" and plan.guessed == ["separate_causes"], plan)
        plan = p.plan("warn", j["facts"], j["plan"], want="give_notice", guesses={"separate_causes": True, "notice_practicable": False})
        test("Python: a guess does not replace a stated fact, and does not hide a breach", plan.verdict == "breaks" and not plan.guessed, plan)
        many = p.ask_many("final_pay", [{**LATE, "wilful": True}, {"dismised": True}, {**LATE, "wilful": False}], want="penalty")
        test("Python: many rows, with a mistake in its own place", many[0]["penalty"].value == 3600 and isinstance(many[1], EagleError) and "dismissed" in str(many[1]) and many[2]["penalty"].value == 0, many)
        test("Python: mistakes say what to do", "warn" in error(lambda: p.ask("wran")) and "dismissed" in error(lambda: p.ask("final_pay", {"dismised": 1})), error(lambda: p.ask("wran")))
        a = p.ask("final_pay", {**LATE, "wilful": True, "daily_wage": between(100, 200)})
        test("Python: a fact that is known within limits", (a["penalty"].low, a["penalty"].high) == (1800, 3600), a)
        a = p.ask("final_pay", LATE, want="penalty", quick=True)
        test("Python: a quick look is a right range without questions", a["penalty"].status == "range" and (a["penalty"].low, a["penalty"].high) == (0, 3600) and "without `quick`" in error(lambda: a["penalty"].value, NotSettled), a)
        here, there = (p.ask("reasonable_notice", {"start": "2000-01-01", "last_day": "2015-01-01", "age": 48, "senior": False, "exceptional": False}, as_of=d_)["court_notice"] for d_ in (None, "1950-01-01"))
        test("Python: cases that were decided after `as_of` do not count", here.cases and not there.cases, (here.raw, there.raw))
        papers = "the charter, the bylaws, and minutes, materials and decisions of the board"
        test("Python: an option that holds commas is one option, typed and taken", json.dumps(papers) in (HOME / "sdk/python/eagle_law/laws.py").read_text() and json.dumps(papers) in (HOME / "sdk/typescript/laws.d.ts").read_text() and len(p.ask(laws.de_inspection(wanted=papers))) > 0)
        asked = [q for a in p.ask("de_inspection").values() for q in a.needs if q.name == "wanted"]
        test("Python: a question gives its options, and each can be given back", asked and len(asked[0].options) == 5 and papers in asked[0].options and not any(isinstance(r, EagleError) for r in p.ask_many("de_inspection", [{"wanted": o} for o in asked[0].options])), asked)
        p.report("final_pay", {**LATE, "wilful": True}, to=d, want="penalty", question="What am I owed?")
        good = p.verify(d)
        data = Path(d) / "report.json"
        data.write_text(data.read_text().replace("2026-11-20", "2026-11-19"))
        try:
            bad = p.verify(d)[0]
        except EagleError:
            bad = False
        test("Python: a report is written and verified, and refused after a change", good[0] and not bad, good)


JS = """
import { Eagle, NotSettled, EagleError } from "%s";
const p = new Eagle(), late = { dismissed: true, ended: "2026-11-02", paid_on: "2026-11-20", daily_wage: 200, cut_short: false };
const threw = (f) => { try { f(); return null } catch (e) { return e } };
const out = {};
let a = await p.ask("final_pay", { ...late, wilful: true });
out.settled = a.get("penalty").value === 3600 && a.get("due").value === "2026-11-02" && a.get("penalty").provisions.length > 0;
a = await p.ask("final_pay", late);
out.range = threw(() => a.get("penalty").value) instanceof NotSettled && a.nextQuestion().name === "wilful";
a = await p.ask("final_pay", late, { guesses: { wilful: true } });
out.guessed = a.get("penalty").status === "guessed" && a.get("days_late").settled;
a = await p.interview("final_pay", late, async (q) => (q.name === "wilful" ? "no" : undefined), { want: "penalty" });
out.interview = a.get("penalty").value === 0;
const rows = await p.askMany("final_pay", [{ ...late, wilful: true }, { dismised: true }], { want: "penalty" });
out.many = rows[0].get("penalty").value === 3600 && rows[1] instanceof EagleError;
const plan = await p.plan("warn", { workforce: 640, site_staff: 150 }, [{ on: "2027-01-11", add: { losses_30: 28, losses_90: 55 } }], { want: "give_notice" });
out.plan = plan.verdict === "open";
const known = { workforce: 640, site_staff: 150, shutdown: false, natural_disaster: false, unforeseeable: false, notice_days: 0 }, day = [{ on: "2027-01-11", add: { losses_30: 28, losses_90: 55 } }];
const guess = await p.plan("warn", known, day, { want: "give_notice", guesses: { separate_causes: false } });
out.guessedPlan = guess.verdict === "guessed" && guess.guessed[0] === "separate_causes";
a = await p.ask("final_pay", late, { want: "penalty", quick: true });
out.quick = a.get("penalty").high === 3600 && threw(() => a.get("penalty").value).message.includes("quick");
a = await p.ask("de_inspection", {});
out.options = a.all.flatMap((x) => x.needs).find((q) => q.name === "wanted")?.options.length === 5;
out.mistake = await p.ask("wran", {}).then(() => false, (e) => e instanceof EagleError && e.message.includes("warn"));
console.log(JSON.stringify(out));
"""


def js_client():
    r = run(NODE, "--input-type=module", "-e", JS % (HOME / "sdk/typescript/index.js").as_uri())
    out = json.loads(r.stdout) if r.returncode == 0 else {}
    test("TypeScript: answers, ranges, guesses, interview, rows, plan, mistakes", len(out) == 10 and all(out.values()), out or r.stderr)


def lists():
    """A law with a list: its typed function, and an answer for its members."""
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "law").mkdir()
        shutil.copy(HOME / "examples/unemployment-tax.law", Path(d) / "law/futa.law")
        shutil.copytree(HOME / "examples/sources", Path(d) / "examples/sources")
        sys.path.insert(0, str(HOME / "scripts"))
        import write_types

        with Eagle(home=d) as p:
            text = write_types.python([p.law("futa")])
            made = {"__name__": "eagle_law.made"}
            exec(compile(text, "made", "exec"), made)
            facts = made["futa"](quarter_wages=9000, busy_weeks=30, employee=[{"name": "Ana", "pay": 9000}, {"pay": Decimal("4000")}])
            a, more = p.ask(facts), p.ask("futa", {**facts, "employee": [*facts["employee"], "more"]})
            test("Python: a law with a list of people", a["tax"].value == 660 and not more["tax"].settled and more["tax"].low == 660, (a, more))


def ci_app():
    r = run(sys.executable, "examples/apps/ci/check.py")
    test("the check for CI fails on the plan and on the pay table", r.returncode == 1 and "columbus-reorg.json" in r.stdout and "2027-03-29" in r.stdout and "::error file=pay.csv" in r.stdout, r.stdout + r.stderr)
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / "plans").mkdir()
        head = (HOME / "examples/apps/ci/pay.csv").read_text().split("\n")[0]
        n = head.count(",")
        (Path(d) / "pay.csv").write_text(head + "\nClerk,no" + "," * (n - 1) + "\n")
        ok = run(sys.executable, "examples/apps/ci/check.py", d)
        (Path(d) / "pay.csv").write_text(head + "\nClerk,yes" + "," * (n - 1) + "\n")
        open_ = run(sys.executable, "examples/apps/ci/check.py", d)
        test("the check for CI passes what is in order, and does not pass a missing fact", (ok.returncode, open_.returncode) == (0, 2), (ok.stdout, open_.stdout, ok.stderr))


def table_app():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d) / "exceptions.csv"
        r = run(sys.executable, "examples/apps/spreadsheet/exceptions.py", "examples/apps/spreadsheet/leavers.csv", out)
        rows = list(csv.DictReader(open(out, newline="", encoding="utf-8-sig"))) if out.exists() else []
        test("the table of 200 people gives its exceptions", r.returncode == 0 and "200" in r.stdout and 0 < len(rows) < 200, r.stdout + r.stderr)


def support_app():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    server = subprocess.Popen([NODE, "examples/apps/support/server.js", str(port)], cwd=HOME, env=ENV, stdout=subprocess.PIPE, text=True)
    try:
        server.stdout.readline()

        def post(body):
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=20)
            c.request("POST", "/answer", json.dumps(body))
            r = c.getresponse()
            return r.status, json.loads(r.read())

        say = "My boss fired me on Nov 2 and I got my last check on Nov 20. I make $200 a day. I have not gone to court."
        facts = {"dismissed": (True, "fired me"), "ended": ("2026-11-02", "on Nov 2"), "paid_on": ("2026-11-20", "last check on Nov 20"), "daily_wage": (200, "$200 a day"), "cut_short": (False, "I have not gone to court"), "wilful": (True, "they did it on purpose")}
        ask = {"law": "final_pay", "want": ["penalty"], "messages": [say], "facts": {k: {"value": v, "said": s} for k, (v, s) in facts.items()}}
        code, r = post(ask)
        test("support: words that the person did not say make no fact, and it is asked for", code == 200 and not r["settled"] and r["ask"]["name"] == "wilful" and r["provisions"] and "3,600" in r["reply"], r)
        code, r = post({**ask, "messages": [say, "I am sure they did it on purpose."]})
        test("support: with the person's words the answer is settled", code == 200 and r["settled"] and r["ask"] is None, r)
        test("support: a wrong name gives a message and not a crash", post({"law": "final_pay", "facts": {"dismised": {"value": True}}})[0] == 400)
    finally:
        server.terminate()
        server.wait()


EDITOR = """
const { mistakes } = require(%s), fs = require("fs");
(async () => {
  const t = fs.readFileSync("law/us-ca/final-pay.law", "utf8"), at = (m) => m.map((x) => [x.line, x.column, x.message]);
  const check = (x) => mistakes(process.env.EAGLE_BIN, process.cwd(), x);
  console.log(JSON.stringify([at(await check(t)), at(await check(t.replace("if dismissed.", "iff dismissed."))), at(await check(t.replace("if wilful and", "if willful and"))), at(await check(t.replace("discharges an employee", "discharges any employee")))]));
})();
"""


def editor():
    r = run(NODE, "-e", EDITOR % json.dumps(str(HOME / "editors/vscode/check.js")))
    text = (HOME / "law/us-ca/final-pay.law").read_text().split("\n")
    out = json.loads(r.stdout) if r.returncode == 0 else [[1]] * 4
    line = next(i for i, l in enumerate(text) if "if dismissed." in l)
    test("the editor's check: nothing in a good file; a slip, a wrong name and a wrong quote where they are", out[0] == [] and out[1] and out[1][0][0] == line and "wilful" in str(out[2]) and "discharges any" in str(out[3]), out if r.returncode == 0 else r.stderr)


def files():
    r = run(sys.executable, "scripts/write_types.py", "--check")
    test("the typed facts of the clients fit the laws", r.returncode == 0, r.stdout + r.stderr)
    bad = []
    for f in [*HOME.glob("editors/**/*.json"), *HOME.glob("skills/**/*.json"), *HOME.glob("examples/apps/**/*.json"), *HOME.glob("sdk/typescript/*.json")]:
        try:
            json.loads(f.read_text())
        except ValueError as e:
            bad.append(f"{f}: {e}")
    g = json.loads((HOME / "editors/vscode/syntaxes/law.tmLanguage.json").read_text())
    for p in g["patterns"]:
        try:
            re.compile(p.get("match", p.get("begin", "")))
        except re.error as e:
            bad.append(f"grammar: {e}")
    test("settings, grammar and examples are well formed", not bad, bad)
    skill = (HOME / "skills/eagle-law/SKILL.md").read_text()
    test("the skill has a name and a description", re.match(r"---\nname: eagle-law\ndescription: .{50,1000}\n---\n", skill))
    for sh in ("scripts/install.sh", "scripts/try_packages.sh"):
        test(f"{sh} can be read by its shell", run("bash", "-n", sh).returncode == 0)


def agents():
    """The settings that a client is given start a server that answers."""
    entry = json.loads((HOME / "skills/eagle-law/mcp/mcp-servers.json").read_text())["mcpServers"]["eagle"]
    with tempfile.TemporaryDirectory() as d:
        (Path(d) / ".eagle/bin").mkdir(parents=True)
        os.symlink(ENV["EAGLE_BIN"], Path(d) / ".eagle/bin/eagle-law")
        talk = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "test", "version": "0"}}}, {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}]
        r = subprocess.run([entry["command"], *entry["args"]], env={**ENV, "HOME": d, "EAGLE_HOME": str(HOME)}, input="".join(json.dumps(t) + "\n" for t in talk), capture_output=True, text=True, timeout=30)
        test("the settings for MCP clients start the server", '"ask"' in r.stdout and '"path"' in r.stdout, r.stdout + r.stderr)


started = time.time()
# two lanes: a part of the first runs one process, a part of the second two (a program and the `eagle` below it)
lanes = [[python_client, lists, agents], [ci_app, table_app, files] + ([js_client, support_app, editor] if NODE else [])]


def lane(parts):
    for part in parts:
        try:
            part()
        except Exception as e:  # noqa: BLE001
            test(part.__name__, False, f"{type(e).__name__}: {e}")


with ThreadPoolExecutor(2) as pool:
    list(pool.map(lane, lanes))
if not NODE:
    print("left out: node is not here, so the TypeScript client, the support app and the editor's check were not tried")
print(f"\n{len(failed)} failed, {time.time() - started:.0f} s")
sys.exit(1 if failed else 0)

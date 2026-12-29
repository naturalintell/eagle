#!/usr/bin/env python3
"""The search that every setup gets: an MCP server over every section of the United States Code, the Code of Federal Regulations and the codes of the States in the
benchmark, and over the state and local laws and the court decisions in sources/.

    python3 benchmark/texts.py --build              make the index once (needs findings/official/text.py and the sections of the States, see state_citations.py)
    python3 benchmark/texts.py [--python FOLDER]    serve

`search` ranks passages of about 250 words with BM25 over word stems, `read` gives what stands before and after one, `calculate` works out amounts and dates. With --python there is a
fourth tool, `python`, for the setup that writes its own programs: they run in FOLDER, where the person's files are, without network and without writing (macOS `sandbox-exec`)."""
import ast, collections, datetime, json, math, operator, os, re, sqlite3, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import places  # noqa: E402

HOME = Path(__file__).resolve().parent.parent
LAW = Path(os.environ.get("EAGLE_US_LAW", Path.home() / ".cache" / "eagle-us-law")) / "law.sqlite"
INDEX = Path(os.environ.get("EAGLE_BENCHMARK_INDEX", Path.home() / ".cache" / "eagle" / "benchmark.sqlite"))
STATES = Path(os.environ.get("EAGLE_STATE_SECTIONS", Path.home() / ".cache" / "eagle" / "sections"))
SIZE, TOP = 250, 8
STATE = {k: v[0] for k, v in places.STATES.items() if k != "us"}


def pieces(text):
    """Passages of about 250 words, cut between paragraphs where that is possible."""
    out, now, n = [], [], 0
    for par in text.split("\n"):
        w = par.split()
        while len(w) > SIZE:
            if now: out.append("\n".join(now)); now, n = [], 0
            out.append(" ".join(w[:SIZE])); w = w[SIZE:]
        if n + len(w) > SIZE and now: out.append("\n".join(now)); now, n = [], 0
        now.append(" ".join(w)); n += len(w)
    if "".join(now).strip(): out.append("\n".join(now))
    return out


def every():
    for p in sorted((HOME / "sources").rglob("*.txt")):
        head, _, body = p.read_text(encoding="utf-8").partition("\n\n")
        if "/startup/" in str(p) and re.match(r"(usc|cfr)", p.name): continue
        first = next((l.strip() for l in (body or head).split("\n") if l.strip()), "")
        yield str(p.relative_to(HOME)), (head if not head.startswith("URL") else head + " " + first)[:300], body or head, ""
    for cite, head, text in sqlite3.connect(LAW).execute("select cite, head, text from law"):
        cite = cite.replace("–", "-").rstrip(".")  # a section is found however its dash is typed
        yield cite, f"{cite}: {head}"[:300], text, "United States"
    for f in sorted(STATES.glob("*-code.jsonl")):
        with open(f, encoding="utf-8") as rows:
            for r in map(json.loads, rows):
                cite = places.cite(r["id"]).replace("–", "-")
                if r["status"] == "inForce" and r["text"]: yield cite, f"{cite}: {r['head']}"[:300], r["text"], STATE[f.name[:2]]


# “U.S.C.” is one word in the index, however it is written
plain = lambda t: re.sub(r"\bc\.? ?f\.? ?r\b\.?", "cfr", re.sub(r"\bu\.? ?s\.? ?c\b\.?", "usc", t, flags=re.I), flags=re.I)


def build():
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.unlink(missing_ok=True)
    db = sqlite3.connect(INDEX)
    db.executescript("pragma journal_mode=off; pragma synchronous=off; create table part(id integer primary key, name text, k int, n int, head text, body text, place text); create virtual table words using fts5(head, body, content='', tokenize='porter unicode61'); create table common(word text primary key);")
    many, n, now = collections.Counter(), 0, []
    def put():
        db.executemany("insert into part values (?, ?, ?, ?, ?, ?, ?)", now); db.executemany("insert into words(rowid, head, body) values (?, ?, ?)", [(r[0], plain(r[4]), plain(r[5])) for r in now]); now.clear()
    for name, head, text, place in every():
        ps = pieces(text)
        for k, x in enumerate(ps):
            n += 1; now.append((n, name, k + 1, len(ps), head, x, place))
            if n % 40 == 0: many.update(set(re.findall(r"[a-z0-9]+", plain(x).lower())))
        if len(now) > 20000: put()
    put(); db.executemany("insert into common values (?)", [(w,) for w, k in many.items() if k > n / 40 * .08])  # words of every twelfth passage or more hardly count for BM25
    db.executescript("create index by_name on part(name collate nocase, k); create index by_place on part(place collate nocase, id);")
    db.commit(); print(n, "passages", db.execute("select count(*) from common").fetchone()[0], "common words")


def show(r): return f"[{r[0]} | passage {r[1]} of {r[2]}]\n{r[3]}\n{r[4]}"


def search(db, query, page=1, within=""):
    """Words in quotation marks have to stand together in the passage, with OR between them one is enough; the other words decide the order. `within`: only texts whose name begins so, or of this place."""
    split = lambda t: re.findall(r"[a-z0-9]+", plain(t).lower())
    query, groups, ws, either = re.sub("[“”]", '"', query), [], [], False
    for m in re.finditer(r'"([^"]*)"|(\bOR\b)|([^\s"]+)', query):
        if m[2]: either = True; continue
        t = split(m[1] if m[1] is not None else m[3])
        if m[1] is None: ws += t
        elif t: (groups[-1] if either and groups else groups.append([]) or groups[-1]).append(" ".join(t))
        either = False
    ws = list(dict.fromkeys(ws)); rare = [w for w in ws if not db.execute("select 1 from common where word = ?", (w,)).fetchone()]
    ws = rare if rare or groups else ws
    if not ws and not groups: return "Nothing found."
    every_, exact = [w for w in ws], [t for g in groups for t in g]
    q = " AND ".join(["(" + " OR ".join(f'"{t}"' for t in g) + ")" for g in groups] + ["(" + " OR ".join(f'"{w}"' for w in [*exact, *every_]) + ")"])
    lo, hi = 1, 1 << 40
    if within:
        a = db.execute("select min(id), max(id) from part where place = ? collate nocase", (within,)).fetchone()
        if a[0] is None: a = db.execute("select min(id), max(id) from part where name >= ? collate nocase and name < ? collate nocase", (within, within + "\U0010ffff")).fetchone()
        if a[0] is None: return "Nothing found. For `within`, give the beginning of a name, such as 29 USC or 29 CFR, or a State."
        lo, hi = a
    want, rows = (TOP * (max(1, page) - 1), TOP * max(1, page)), []
    for i, in db.execute("select rowid from words where words match ? and rowid between ? and ? order by bm25(words, 2.0, 1.0)", (q, lo, hi)):
        r = db.execute("select name, k, n, head, body, place from part where id = ?", (i,)).fetchone()
        if not within or r[0].lower().startswith(within.lower()) or r[5].lower() == within.lower(): rows.append(r)
        if len(rows) >= want[1]: break
    rows = rows[want[0]:]
    if not rows and page < 2 and exact and ws: return "No passage has the words in quotation marks. Without them:\n\n" + search(db, " ".join(ws), 1, within)
    return "\n\n----\n\n".join(map(show, rows)) or ("Nothing more found." if page > 1 else "Nothing found.")


def read(db, name, first, last):
    rows = db.execute("select name, k, n, head, body from part where name = ? collate nocase and k between ? and ? order by k", (name.replace("–", "-"), first, min(last, first + 11))).fetchall()
    if not rows: return f"There is no text {name} with these passages. Use a name that `search` gave, such as “29 USC 2102” or “29 CFR 639.3”."
    return f"[{name} | passages {rows[0][1]} to {rows[-1][1]} of {rows[0][2]}]\n{rows[0][3]}\n" + "\n".join(r[4] for r in rows)


OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod,
       ast.USub: operator.neg, ast.UAdd: operator.pos, ast.Lt: operator.lt, ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge, ast.Eq: operator.eq, ast.NotEq: operator.ne}
CALLS = {"min": min, "max": max, "sum": lambda *a: sum(a[0] if len(a) == 1 and isinstance(a[0], list) else a), "round": round, "abs": abs, "floor": math.floor, "ceil": math.ceil, "len": len,
         "date": datetime.date.fromisoformat, "days": lambda n: datetime.timedelta(days=n), "weekday": lambda d: d.strftime("%A")}


def work(n):
    """The value of one expression: numbers, lists, the operators and the functions above, and nothing else."""
    if isinstance(n, ast.Constant) and isinstance(n.value, (int, float, str)):
        return n.value
    if isinstance(n, (ast.List, ast.Tuple)):
        return [work(x) for x in n.elts]
    if isinstance(n, ast.BinOp) and type(n.op) in OPS:
        return OPS[type(n.op)](work(n.left), work(n.right))
    if isinstance(n, ast.UnaryOp) and type(n.op) in OPS:
        return OPS[type(n.op)](work(n.operand))
    if isinstance(n, ast.Compare) and len(n.ops) == 1 and type(n.ops[0]) in OPS:
        return OPS[type(n.ops[0])](work(n.left), work(n.comparators[0]))
    if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id in CALLS and not n.keywords:
        return CALLS[n.func.id](*map(work, n.args))
    raise ValueError("only numbers, lists, + - * / // %, comparisons and " + ", ".join(CALLS))


def calculate(lines):
    out = []
    for l in lines:
        try:
            v = work(ast.parse(str(l).strip().replace("$", ""), mode="eval").body)
            out.append(f"{l} = {v.days if isinstance(v, datetime.timedelta) else round(v, 6) if isinstance(v, float) else v}")
        except Exception as e:
            out.append(f"{l}: not worked out ({e})")
    return "\n".join(out)


TOOLS = [
    {"name": "search", "title": "Search the official texts",
     "description": f"Searches every section of the United States Code, the Code of Federal Regulations and the codes of all 50 States and the District of Columbia, and official texts of other state and local laws and court decisions, and gives the {TOP} best passages in full; `page` gives the next ones. "
                    "It ranks by words, so use the words that the law would use, and search again with other words if the first try does not find the provision. "
                    "Put words in quotation marks to find only passages that have exactly these words in a row; \"A\" OR \"B\" finds passages with either.",
     "inputSchema": {"type": "object", "properties": {"query": {"type": "string", "description": "Words to look for"}, "page": {"type": "integer", "description": "1 for the best passages, 2 for the next, and so on"},
                                                           "within": {"type": "string", "description": "Only texts whose name begins with this, such as “29 CFR” or “Cal. Lab. Code”, or the texts of one State, such as “Texas”"}}, "required": ["query"]}},
    {"name": "read", "title": "Read more of a text",
     "description": "Gives passages of one text in order, up to twelve at once: what stands before or after a passage that `search` gave, or a section by its citation, such as “29 USC 2102” or “Colo. Rev. Stat. § 8-4-109”.",
     "inputSchema": {"type": "object", "properties": {"text": {"type": "string", "description": "The name that `search` gave, or a citation such as 29 USC 2102 or 29 CFR 639.3"},
                                                      "first": {"type": "integer"}, "last": {"type": "integer"}}, "required": ["text", "first", "last"]}},
    {"name": "calculate", "title": "Calculate",
     "description": "Works out expressions exactly, as many at once as you like: 1.5 * 20 * 6 + 33.75; max(0, 46 - 40); sum([310.5, 287]); date('2026-03-31') + days(60); "
                    "date('2026-05-30') - date('2026-03-31') (in days); weekday(date('2026-12-14')).",
     "inputSchema": {"type": "object", "properties": {"expressions": {"type": "array", "items": {"type": "string"}}}, "required": ["expressions"]}},
]


PYTHON = {"name": "python", "title": "Run Python",
          "description": "Runs a Python 3 program that you write and gives what it prints. The person's files are in the current folder under their names: open('hours.csv'). Only the standard library "
                         "(csv, datetime, fractions, collections ...); no network, no writing of files, at most 20 seconds. Each call starts afresh.",
          "inputSchema": {"type": "object", "properties": {"code": {"type": "string", "description": "The whole program; print what you want to see"}}, "required": ["code"]}}


def python(code, folder):
    folder = os.path.realpath(folder)
    rules = f'(version 1)(allow default)(deny network*)(deny file-write*)(deny file-read* (subpath "/Users") (subpath "/private/var/folders") (subpath "/private/tmp"))(allow file-read* (subpath "{folder}"))' \
            '(allow file-write* (literal "/dev/null"))(deny process-fork)(deny mach-lookup)(deny appleevent-send)'
    try:
        r = subprocess.run(["/usr/bin/sandbox-exec", "-p", rules, os.path.realpath(PROGRAM), "-I", "-B", "-c", code], cwd=folder, env={"PATH": "/usr/bin:/bin", "LANG": "en_US.UTF-8"}, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=20)
    except subprocess.TimeoutExpired:
        return "Stopped after 20 seconds."
    return (r.stdout[-12000:] + (("\n" + r.stderr[-2000:]) if r.returncode else "")).strip() or "(it printed nothing)"


# the real program and not Apple's launcher of the same name, which starts another process
PROGRAM = os.path.join(sys.base_prefix, "bin", "python3")


def main():
    args = sys.argv[1:]
    if args[:1] == ["--build"]: return build()
    folder = args[1] if args[:1] == ["--python"] else None
    if folder: TOOLS.append(PYTHON)
    db = sqlite3.connect(f"file:{INDEX}?mode=ro", uri=True)
    for line in sys.stdin:
        if not line.strip(): continue
        m = json.loads(line)
        if "id" not in m: continue
        r = {}
        if m["method"] == "initialize":
            r = {"protocolVersion": m["params"].get("protocolVersion", "2025-06-18"), "capabilities": {"tools": {}}, "serverInfo": {"name": "texts", "version": "3"}}
        elif m["method"] == "tools/list":
            r = {"tools": TOOLS}
        elif m["method"] == "tools/call":
            a, name = m["params"].get("arguments", {}), m["params"]["name"]
            try:
                out = (python(a["code"], folder) if name == "python" and folder else calculate(a["expressions"] if isinstance(a["expressions"], list) else [a["expressions"]]) if name == "calculate"
                       else search(db, a["query"], int(a.get("page") or 1), str(a.get("within") or "").strip()) if name == "search" else read(db, a["text"], int(a["first"]), int(a["last"])))
                r = {"content": [{"type": "text", "text": out}]}
            except (KeyError, ValueError, sqlite3.Error) as e:
                r = {"content": [{"type": "text", "text": f"Wrong call: {e!r}"}], "isError": True}
        print(json.dumps({"jsonrpc": "2.0", "id": m["id"], "result": r}, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()

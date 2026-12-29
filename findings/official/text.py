"""Turn the bulk files into plain text, one record for each section, and keep them in a small database.

    python3 -I findings/official/text.py

Reads what fetch.py downloaded. Writes ~/.cache/eagle-us-law/law.sqlite with one row for each section of the Code of Federal
Regulations and of the United States Code: `cite`, `head`, `text` (a paragraph on each line, the cells of a table row separated
by ` | `) and `note` (for the U.S. Code, the footnotes and the editors' notes, which hold the words that were struck out). Repealed, reserved and
omitted sections are left out. Uses at most three processes.
"""
import concurrent.futures as cf
import os, pathlib, re, sqlite3, sys
import xml.etree.ElementTree as ET

CACHE = pathlib.Path(os.environ.get("EAGLE_US_LAW", pathlib.Path.home() / ".cache" / "eagle-us-law"))
DB = CACHE / "law.sqlite"
BLOCK = {"P", "FP", "HD1", "HD2", "HD3", "HEAD", "PSPACE", "TR", "TCAP", "LI", "DIV", "MATH", "EXTRACT", "FTNT", "NOTE", "HED", "BR", "TDESC"}


def squeeze(s):
    s = re.sub(r"[ \t\r\n\u00a0\u2009\u202f]+", " ", s.replace("\n", " "))
    return s.strip()


def flat(e, out):
    """The text of an element; every block and table row on its own line."""
    tag = e.tag.split("}")[-1].upper()
    if tag in ("CITA", "AUTH", "SOURCE", "EDNOTE", "EFFDNOT", "SECAUTH", "IMG", "PRTPAGE"):
        if e.tail:
            out.append(e.tail)
        return
    if tag in BLOCK or re.match(r"P-?\d|FP-?\d|HD\d", tag):
        out.append("\n")
    if tag in ("TD", "TH"):
        out.append("\x1f")
    if e.text:
        out.append(e.text.replace("\n", " "))
    for c in e:
        flat(c, out)
    if tag in ("TD", "TH"):
        out.append("\x1f")
    if tag in BLOCK or re.match(r"P-?\d|FP-?\d|HD\d", tag):
        out.append("\n")
    if e.tail:
        out.append(e.tail.replace("\n", " "))


def lines(s):
    r = []
    for x in s.split("\n"):
        x = squeeze(re.sub(r"\x1f+", " | ", re.sub(r"\x1f\s*\x1f", "\x1f", x)))
        x = re.sub(r"^\| | \|$", "", x)
        if x:
            r.append(x)
    return "\n".join(r)


def ecfr(path):
    title = int(re.search(r"\d+", path.name)[0])
    rows = []
    for _, e in ET.iterparse(path):
        if e.tag in ("DIV8", "DIV9"):
            n, typ = e.get("N", ""), e.get("TYPE", "")
            h = e.find("HEAD")
            head = squeeze("".join(h.itertext())) if h is not None else ""
            if "[Reserved]" in head and len("".join(e.itertext())) < 400:
                e.clear()
                continue
            node = e.get("NODE", "")
            name = n.replace("§", "").strip()
            part = node.split(":")[-1]
            cite = f"{title} CFR {name}" if typ == "SECTION" else f"{title} CFR [{part}] {head[:90]}"
            out = []
            for c in e:
                if c is not h:
                    flat(c, out)
            t = lines("".join(out))
            if t:
                rows.append((cite, head, t, ""))
            e.clear()
    return rows


U = "{http://xml.house.gov/schemas/uslm/1.0}"


def uflat(e, out, notes):
    tag = e.tag.split("}")[-1]
    if tag == "notes":
        notes += [squeeze("".join(p.itertext())) for p in e.iter() if p.tag.endswith("}p") or p.tag.endswith("}heading")]
    elif tag in ("sourceCredit", "toc"):
        pass
    elif tag in ("note",):
        notes.append(squeeze("".join(e.itertext())))
    elif tag == "ref" and "footnoteRef" in (e.get("class") or ""):
        pass
    else:
        block = tag in ("subsection", "paragraph", "subparagraph", "clause", "subclause", "item", "subitem", "chapeau", "continuation", "p", "tr", "heading", "content", "quotedContent")
        if tag in ("subsection", "paragraph", "subparagraph", "clause", "subclause", "item", "subitem", "p", "tr", "continuation"):
            out.append("\n")
        elif block:
            out.append(" ")
        if tag in ("td", "th", "column"):
            out.append("\x1f")
        if e.text:
            out.append(e.text.replace("\n", " "))
        for c in e:
            uflat(c, out, notes)
        if tag in ("td", "th", "column"):
            out.append("\x1f")
        if tag == "heading":
            out.append(" ")
    if e.tail:
        out.append(e.tail.replace("\n", " "))


def usc(path):
    rows = []
    depth = 0
    for ev, e in ET.iterparse(path, events=("start", "end")):
        if e.tag != U + "section":
            continue
        if ev == "start":
            depth += 1
            continue
        depth -= 1
        if depth:
            continue
        i = e.get("identifier", "")
        if e.get("status") or not i:
            e.clear()
            continue
        m = re.match(r"/us/usc/t(\w+)/s(.+)$", i)
        if not m:
            continue
        num, h = e.find(U + "num"), e.find(U + "heading")
        head = squeeze("".join(h.itertext())) if h is not None else ""
        out, notes = [], []
        for c in e:
            if c is not num and c is not h:
                uflat(c, out, notes)
        t = lines("".join(out))
        if t:
            rows.append((f"{m[1]} USC {m[2]}", head, t, "\n".join(notes)))
        e.clear()
    return rows


def read(path):
    return path.name, (ecfr if path.parent.name == "ecfr" else usc)(path)


def main():
    files = sorted((CACHE / "ecfr").glob("*.xml"), key=lambda p: -p.stat().st_size) + sorted((CACHE / "usc").glob("*.xml"), key=lambda p: -p.stat().st_size)
    if DB.exists():
        DB.unlink()
    db = sqlite3.connect(DB)
    db.execute("create table law (cite text, head text, text text, note text)")
    with cf.ProcessPoolExecutor(3) as ex:
        for name, rows in ex.map(read, files):
            db.executemany("insert into law values (?,?,?,?)", rows)
            print(name, len(rows), flush=True)
    db.execute("create index c on law (cite)")
    db.commit()


if __name__ == "__main__":
    main()

"""Write the passages of the official text that a finding quotes, and compare them with it again.

    python3 -I findings/official/excerpt.py            write every excerpt in findings/*/finding.json
    python3 -I findings/official/excerpt.py --check    say which excerpts no longer stand in the downloaded text
    python3 -I findings/official/excerpt.py NAME ...   only these findings

An excerpt is made of whole paragraphs of one section, in their order; `[...]` marks what is left out. finding.json names the
section and, for each stretch, its first words and its last words.
"""
import html, json, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import sqlite3  # noqa: E402
from text import CACHE, DB  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent.parent
MARK = "[...]"


def section(db, cite, col="text"):
    r = db.execute(f"select head, {'note' if col == 'note' else 'text'} from law where cite=?", (cite,)).fetchone()
    if not r:
        raise SystemExit(f"{cite}: not in the downloaded text")
    return r


def notice(number):
    """A document of the Federal Register from the cache: its details and its text."""
    f = CACHE / "fr" / f"{number}.txt"
    m = json.loads(f.with_suffix(".json").read_text())
    return m, html.unescape(re.sub(r"<[^>]+>", "", f.read_text()))


def published(cite):
    """The date of the publisher's file."""
    log = json.loads((CACHE / "manifest.json").read_text())
    title, code = cite.split(" ")[:2]
    if code == "CFR":
        x = log[f"ecfr/title{title}.xml"]
        with open(CACHE / "ecfr" / f"title{title}.xml", encoding="utf-8") as f:
            d = re.search(r"<AMDDATE>([^<]*)", f.read(4000))
        return f"Electronic Code of Federal Regulations, title {title}, as amended through {d[1].strip() if d else '?'} (bulk file of {x['published'][5:16]}, {x['url']})", x["fetched"]
    x = next(v for k, v in log.items() if k.startswith("usc/"))
    point = x["url"].split("@")[-1].removesuffix(".zip")
    return f"United States Code, release point {point} ({x['url']})", x["fetched"]


def cut(text, pieces):
    ls, out, at = text.split("\n"), [], 0
    for first, last in pieces:
        i = next((k for k in range(at, len(ls)) if ls[k].startswith(first) or first in ls[k]), None)
        if i is None:
            raise LookupError(f"no paragraph has: {first}")
        j = next((k for k in range(i, len(ls)) if last in ls[k]), None)
        if j is None:
            raise LookupError(f"after “{first[:40]}” no paragraph has: {last}")
        if i > at:
            out.append(MARK)
        out += ls[i:j + 1]
        at = j + 1
    if at < len(ls):
        out.append(MARK)
    return "\n".join(out)


def main():
    names = [a for a in sys.argv[1:] if not a.startswith("-")]
    db, bad, n = sqlite3.connect(DB), 0, 0
    for f in sorted(HERE.glob("*/finding.json")):
        if names and f.parent.name not in names:
            continue
        for s in json.loads(f.read_text())["sources"]:
            if "cite" not in s:
                continue  # a document that is not in either Code; its header says where it is from
            n += 1
            if "fr" in s:
                m, text = notice(s["fr"])
                head = m["title"]
            else:
                head, text = section(db, s["cite"], s.get("from", "text"))
            to = f.parent / s["file"]
            if "--check" in sys.argv:
                body = to.read_text().split("\n\n", 1)[1]
                for piece in body.split(MARK):
                    if piece.strip() not in text:
                        bad += 1
                        print(f"{to}: this passage is not in the current {s['cite']}: {piece.strip()[:90]}")
                continue
            edition, day = published(s["cite"]) if "fr" not in s else (f"Federal Register document {s['fr']}, published {m['publication_date']}", m["fetched"])
            notes = " (editorial notes)" if s.get("from") == "note" else ""
            try:
                body = cut(text, s["pieces"])
            except LookupError as e:
                bad += 1
                print(f"{to}: {e}")
                continue
            to.write_text(f"{s['cite'].replace('USC', 'U.S.C.')}  {head}{notes}\n{s['url']}\n{edition}\nRetrieved {day}\n\n{body}\n")
    print(f"{n} excerpts, {bad} no longer in the official text" if "--check" in sys.argv else f"{n - bad} of {n} excerpts written")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())

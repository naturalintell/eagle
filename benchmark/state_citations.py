#!/usr/bin/env python3
"""Which sections of a State's code cite which, read from the official texts.

A section is used only if there is no doubt about the list: the strictest reading (its number after “section”, “§” or the like, or in a list that begins so) and the
loosest one (its number anywhere) find the same places, nobody cites it with “et seq.”, and no range of sections runs over it.

A chapter is used only if the same holds for everything that cites any of its sections, taken together.

    python3 benchmark/state_citations.py SECTIONS states.json [PARSED]      SECTIONS: the folder with xx-code.jsonl, one section on each line; PARSED: what scripts/corpus.py leaves behind
"""
import collections, json, pickle, re, sys
from multiprocessing import Pool
from pathlib import Path

NAMES = {"al": "Code of Alabama", "ak": "Alaska Statutes", "az": "Arizona Revised Statutes", "ar": "Arkansas Code", "co": "Colorado Revised Statutes", "ct": "Connecticut General Statutes", "dc": "District of Columbia Code",
         "fl": "Florida Statutes", "ga": "Official Code of Georgia", "hi": "Hawaii Revised Statutes", "ia": "Iowa Code", "id": "Idaho Code", "in": "Indiana Code", "ks": "Kansas Statutes", "ky": "Kentucky Revised Statutes",
         "la": "Louisiana Revised Statutes", "mi": "Michigan Compiled Laws", "mn": "Minnesota Statutes", "mo": "Missouri Revised Statutes", "ms": "Mississippi Code", "mt": "Montana Code", "nc": "North Carolina General Statutes",
         "nd": "North Dakota Century Code", "ne": "Nebraska Revised Statutes", "nh": "New Hampshire Revised Statutes", "nj": "New Jersey Statutes", "nm": "New Mexico Statutes", "nv": "Nevada Revised Statutes", "oh": "Ohio Revised Code",
         "or": "Oregon Revised Statutes", "ri": "Rhode Island General Laws", "sc": "South Carolina Code", "sd": "South Dakota Codified Laws", "tn": "Tennessee Code", "ut": "Utah Code", "va": "Code of Virginia",
         "wa": "Revised Code of Washington", "wi": "Wisconsin Statutes", "wv": "West Virginia Code", "wy": "Wyoming Statutes"}
TOKEN = re.compile(r"(?<![\w.:-])\d+[A-Za-z]{0,2}(?:[.:-]\d*[A-Za-z]{0,3}\d*)*[A-Za-z0-9](?![\w-])(?!:\d)")
ONE = r"\d[\w.:-]*\w(?:\s?\(\w{1,5}\))*"
LIST = re.compile(rf"(?:\b[Ss]ections?|§+|\b[Ss]ecs?\.|\b[Ss]s?\.|C\.R\.S\.|K\.S\.A\.|A\.R\.S\.|\bRSA|\bR\.S\.|\bMCL|\bIC|\bC\.|\bR\.C\.|\bORS|\bNRS|\bRCW|\bG\.\s?S\.|\bKRS|\bW\.S\.|\bAS|\bSDCL)\s*(?:§+\s*)?({ONE}(?:(?:\s*[,;]\s*(?:and|or)?\s*|\s+(?:and|or)\s+)(?:(?:in |under )?[Ss]ections?\s+|§+\s*|IC |RSA |K\.S\.A\. )?{ONE})*)")
RANGE = re.compile(rf"({ONE})\s*(?:to|through|–|—|inclusive of)\s*(?:[Ss]ections?\s+|§+\s*)?({ONE})")
bare = lambda t: re.sub(r"\s?\(\w{1,5}\)", "", t)
def order(n):
    """Numbers by their value, and letters after a number as they are counted: 12A … 12Z, 12AA."""
    ts = re.findall(r"\d+|[A-Za-z]+", n)
    return [(0, int(x), "") if x.isdigit() else (1, len(x) if k and ts[k - 1].isdigit() else 0, x) for k, x in enumerate(ts)]


def state(a):
    folder, xx, parsed = a
    num = lambda r: r["id"].rsplit("/", 1)[1].replace("_", "/")
    rows = [json.loads(x) for x in open(Path(folder) / f"{xx}-code.jsonl", encoding="utf-8")]
    rows = [r for r in rows if r["status"] == "inForce" and r["text"]]
    # what a second source knows of the same sections, also of those whose words are not at hand: a chapter for which it has one place more is left out
    here, p = {r["id"] for r in rows}, Path(parsed or "-") / f"{xx}-code.pkl"
    second = [r for r in pickle.load(open(p, "rb")) if r["status"] == "inForce"] if p.exists() else []
    unseen, also = [r for r in second if r["id"] not in here], collections.defaultdict(set)
    for r in second:
        for _, b in r.get("to", ()):
            if b.startswith(f"{xx}/code/"): also[b.split("#")[0].rsplit("/", 1)[1].replace("_", "/")].add(num(r))
    heads = {num(r): r["head"] for r in rows if len(re.findall(r"[.:-]", num(r))) >= 1 and len(num(r)) >= 5}
    twice = collections.Counter(map(num, rows)); heads = {n: h for n, h in heads.items() if twice[n] == 1}  # as in a commercial code beside the code
    strict, loose, named, seq, spans = collections.defaultdict(set), collections.defaultdict(set), set(), set(), []
    for r in rows:
        me, t = num(r), re.sub(r"(?<=-\d),(?=\d{3}(?!\d))|(?<=-\d\d),(?=\d{3}(?!\d))", "_", r["text"].replace("–", "-").replace("\u2011", "-"))  # “81-8,227” is one number, and not section 81-8
        named.update(n.rstrip(".:-") for n in TOKEN.findall(r["head"]) if n.rstrip(".:-") != me)
        for n in TOKEN.findall(t):
            n = n.rstrip(".:-")
            if n in heads and n != me: loose[n].add(me)
        for m in LIST.finditer(t):
            if re.match(r"[^.;]{0,30}\b(?:of the laws|P\.L\.|Public Law|U\.S\.C|C\.F\.R)", t[m.end():m.end() + 40]): named.update(x.rstrip(".:-") for x in re.findall(r"\d[\w.:-]*\w", bare(m[1])))
            for n in re.findall(r"\d[\w.:-]*\w", bare(m[1])):
                n = n.rstrip(".:-")
                if n in heads and n != me: strict[n].add(me)
        seq.update(x.rstrip(".:-") for x in re.findall(r"(\d[\w.:-]*\w)(?:\s?\(\w{1,5}\))*,? (?:et|and the following|and following)\b", t))
        for x, y in RANGE.findall(t):
            x, y = order(bare(x)), order(bare(y))
            if x and x[:1] == y[:1] and x < y: spans.append((x, y))
    good, doubt = {}, named | seq
    for n, v in strict.items():
        if not 12 <= len(v) <= 45 or v != loose[n] or n in doubt or not heads[n]: continue
        k = order(n)
        if any(x <= k <= y for x, y in spans): continue
        good[n] = {"head": heads[n], "cited_by": sorted(v)}
    # whole chapters: every section whose number begins alike; the loosest reading of all of them finds no place more, and no range reaches out of the chapter
    chapters, whole = collections.defaultdict(list), {}
    every = sorted({num(r) for r in [*rows, *unseen]}, key=order); at = {n: i for i, n in enumerate(every)}
    for r in rows: chapters[re.split(r"[.:-](?=[^.:-]*$)", num(r))[0]].append(num(r))
    for c, ns in chapters.items():
        ns = sorted(ns, key=order)
        if not 5 <= len(ns) <= 20 or len(set(ns)) != len(ns) or any("," in n for n in ns) or any(n not in heads or n in named for n in ns) or not heads[ns[0]] or not heads[ns[-1]]: continue
        if at[ns[-1]] - at[ns[0]] != len(ns) - 1: continue  # another section stands between them
        a, b = order(ns[0]), order(ns[-1])
        if any(x <= b and y >= a and not (a <= x and y <= b) for x, y in spans): continue
        by = {m for n in ns for m in strict[n]} - set(ns)
        if {m for n in ns for m in also[n]} - set(ns) - by: continue
        if any(m not in by and m not in ns for n in ns for m in loose[n]): continue  # the loosest reading finds one more place
        if 15 <= len(by) <= 60 and all(re.search(r"\d[.:-]\d|\w-[A-Z]:\d", m) for m in by) and sum(bool(strict[n] - set(ns)) for n in ns) >= 3:
            whole[f"{ns[0]} to {ns[-1]}"] = {"head": [heads[ns[0]], heads[ns[-1]]], "sections": ns, "cited_by": sorted(by)}
    return xx, len(rows), good, whole


def main():
    folder, parsed = sys.argv[1], sys.argv[3] if len(sys.argv) > 3 else None; here = [xx for xx in sorted(NAMES) if (Path(folder) / f"{xx}-code.jsonl").exists()]
    with Pool(5) as p: found = {xx: (n, g, w) for xx, n, g, w in p.imap_unordered(state, [(folder, xx, parsed) for xx in here])}
    out = {xx: {"name": NAMES[xx], "sections": dict(sorted(found[xx][1].items())), "chapters": dict(sorted(found[xx][2].items()))} for xx in sorted(found)}
    Path(sys.argv[2]).write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print({xx: (n, len(g), len(w)) for xx, (n, g, w) in sorted(found.items())})


if __name__ == "__main__": main()

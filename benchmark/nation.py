#!/usr/bin/env python3
"""Which sections of the codes of the States cite a chapter of the United States Code, read from the official texts of all the codes.

A chapter is used only if there is no doubt about the list: what cites one of its sections in full (“29 U.S.C. 2101”, “29 U.S.C. §§ 2101 to 2109”, “section 2101 of title 29, United States Code”) and the
loosest reading (its number anywhere in a sentence that names the title in any way) find the same places, and no range reaches out of the chapter. A section whose words are not at hand, but
which cites the chapter by what else is known of it, keeps the chapter out too.

    python3 benchmark/nation.py SECTIONS nation.json [PARSED]      SECTIONS: the folder with xx-code.jsonl; PARSED: what scripts/corpus.py leaves behind
"""
import collections, json, pickle, re, sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path
from citations import CACHE, NUM, chapters, dash, marked

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from numerals import figures

ONE = NUM + r"(?:\s?\((?:\d{1,3}|[A-Za-z]{1,5})\))*"
MANY = rf"{ONE}(?:(?:\s*[,;]\s*(?:(?:and|or)\s+)?|\s+(?:and|or|through|to)\s+)(?:(?:[Ss]ections?|[Ss]ecs?\.|§+)\s*)?{ONE}(?!\s*(?:U\.?\s?S|C\.?F\.?R|Stat|F\.?R)))*"
CODE = r"U\.?\s?S\.?\s?C\.?(?:\s?(?:A|S)\b\.?)?(?!\s*,?\s*[Aa]pp)"
FULL = re.compile(rf"\b(\d+),?\s*(?:{CODE}|[Uu]nited [Ss]tates [Cc]ode(?: Annotated)?),?\s*(?:annotated,?\s*)?(?:§+|[Ss]ections?|[Ss]ecs?\.|[Ss]s?\.)?\s*({MANY})")
TITLE = re.compile(rf"(?:[Ss]ections?|[Ss]ecs?\.|§+)\s*({MANY}),? (?:of|in) [Tt]itle (\d+),? (?:of )?(?:the )?(?:[Uu]nited [Ss]tates [Cc]ode|U\.?S\.?C|U\.\s?S\. Code|federal code)")
FIRST = re.compile(rf"(?:[Uu]nited [Ss]tates [Cc]ode(?: Annotated)?|{CODE}|U\.\s?S\. Code),?\s*[Tt]itle (\d+),?\s*(?:§+|[Ss]ections?|[Ss]ecs?\.)\s*({MANY})|[Tt]itle (\d+),? (?:of )?(?:the )?(?:United States Code|{CODE}|U\.\s?S\. Code),?\s*(?:§+|[Ss]ections?|[Ss]ecs?\.)\s*({MANY})")  # “United States Code, title 29, section 2101”
SHORT = re.compile(rf"(?:[Ss]ections?|[Ss]ecs?\.|§+)\s*({MANY}),? (?:of|in) [Tt]itle (\d+)(?=,? (?:or other|and|or)\b| of,|[.;,])")  # “the District Court of the United States in the manner provided by Section 1446 of Title 28”
PLAIN = ("ca", "ct", "fl", "hi", "ia", "il", "in", "ks", "ma", "md", "mi", "mn", "mo", "nc", "ne", "nh", "nm", "nv", "ny", "oh", "or", "tx", "wi", "wv")  # their own law has no numbered titles, or does not cite itself by them
SPAN = re.compile(rf"({NUM})(?:\([^)]*\))*\s*(?:through|to|–|—|-)\s*(?:§+\s*)?({NUM})")
first = lambda n: int(re.match(r"\d+", n)[0])


def state(a):
    f, usc = a
    xx = f.name[:2]; strict, loose, spans, texts = collections.defaultdict(set), collections.defaultdict(set), set(), set()
    for r in map(json.loads, open(f, encoding="utf-8")):
        if r["status"] != "inForce" or not r["text"]: continue
        texts.add(r["id"]); act = "act " if xx == "pa" and re.match(r"\d{4}-", r["id"].split("/")[2]) else ""; me = f"{xx.upper()} {act}{r['id'].rsplit('/', 1)[1].replace('_', '/')}"; t = figures(re.sub(r"[ \t\u00a0\u2009]+", " ", dash(r["text"]).replace("\u2011", "-")), xx, r["id"])
        if not re.search(r"U\.?\s?S\.?\s?C|[Uu]nited [Ss]tates [Cc]ode|[Tt]itle \d+", t): continue
        bare = [(m[2], m[1]) for m in SHORT.finditer(t) if re.search(r"United States", t[max(0, m.start() - 160):m.start()])] if xx in PLAIN else []
        for t_, ns in bare + [(m[1], m[2]) for m in FULL.finditer(t)] + [(m[2], m[1]) for m in TITLE.finditer(t)] + [(m[1] or m[3], m[2] or m[4]) for m in FIRST.finditer(t)]:
            x = re.sub(r"\s?\([^)]*\)", "", ns)
            for n in re.findall(NUM, x):
                strict[f"{t_} {n.lower()}"].add(me)
                if "-" in n and f"{t_} {n.lower()}" not in usc:  # “29 U.S.C. 2101-2109”
                    a, b = n.lower().rsplit("-", 1); spans.add((t_, a, b, me))
            spans.update((t_, a.lower(), b.lower(), me) for a, b in SPAN.findall(x))
        for p in re.split(r"(?<=[a-z)\d][.;])\s+(?=[A-Z(])|\n", t):  # any number in the same sentence as the title
            titles = set(re.findall(rf"\b(\d+),?\s*(?:{CODE}|[Uu]nited [Ss]tates [Cc]ode)", p)) | set(re.findall(r"\b[Tt]itle (\d+),? (?:of )?(?:the )?(?:[Uu]nited [Ss]tates|U\.? ?S\.?|federal)", p)) | set(re.findall(r"(?:[Uu]nited [Ss]tates [Cc]ode|U\.? ?S\.? ?C(?:ode|\.)?),? [Tt]itle (\d+)", p))
            if xx in PLAIN and re.search(r"United States|[Ff]ederal", p): titles |= set(re.findall(r"\b[Tt]itle (\d+)(?=,? (?:or other|and|or)\b| of,|[.;,])", p))
            if titles:
                p = re.sub(r"\b(?:Pub\. ?L\.|P\.L\.|Public Law|Stat\.|C\.F\.R\.|CFR|Part|part)(?: No\.)? ?[\d., -]*\d", " ", p)
                for n in set(re.findall(rf"(?<![\w.:-]){NUM}(?![\w:-]|\.\d)", p)):
                    for x in titles: loose[f"{x} {n.lower()}"].add(me)
    return xx, dict(strict), dict(loose), spans, texts


def touching(x, t, lo, hi, a, b, at):
    p, q = at.get(f"{t} {x[0]}"), at.get(f"{t} {x[1]}")
    if p is None or q is None: return not (a < first(x[0]) and first(x[1]) < b) and first(x[0]) <= b and first(x[1]) >= a
    return p <= hi and q >= lo and p <= q and not (lo <= p and q <= hi)


def main():
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    with ProcessPoolExecutor(5) as pool:
        files = [f for f in sorted((CACHE / "usc").glob("usc*.xml")) if f.stem[-1].isdigit()]
        order = [k.lower() for xs in pool.map(marked, files) for k, _ in xs]; usc = set(order); at = {k: i for i, k in enumerate(order)}
        parts = [x for xs in pool.map(partial(chapters, most=60), files) for x in xs]
        found = list(pool.map(state, [(f, usc) for f in sorted(folder.glob("*-code.jsonl"))]))
    strict, loose, spans, unseen = collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for xx, s, l, sp, texts in found:
        for k, v in s.items(): strict[k] |= v
        for k, v in l.items(): loose[k] |= v
        for t, a, b, me in sp:
            if re.match(r"\d", b) and first(a) <= first(b): spans[t].add((a, b, me))
        p = Path(sys.argv[3]) / f"{xx}-code.pkl" if len(sys.argv) > 3 else None
        if p and p.exists():
            for r in pickle.load(open(p, "rb")):
                if r["id"] in texts or r["status"] != "inForce": continue
                for _, b in r.get("to", []):
                    if b.startswith("us/usc/"): unseen[" ".join(b.split("#")[0].split("/")[2:4]).lower()].add(r["id"])
    res, why, near = {}, collections.Counter(), {}
    for kind, no, name, ks in parts:
        ls = [k.lower() for k in ks]; t = ls[0].split()[0]; a, b = first(ls[0].split()[1]), first(ls[-1].split()[1])
        if not name or any(k not in at for k in ls) or sorted(at[k] for k in ls) != list(range(at[ls[0]], at[ls[0]] + len(ls))): continue
        if kind != "chapter": continue
        lo, hi, got, out_ = at[ls[0]], at[ls[-1]], set().union(*(strict.get(k, set()) for k in ls)), False
        for x, y, me in spans[t]:
            p, q = at.get(f"{t} {x}"), at.get(f"{t} {y}")
            if p is None or q is None: inside, touches = a < first(x) and first(y) < b, first(x) <= b and first(y) >= a
            else: inside, touches = lo <= p <= q <= hi, p <= hi and q >= lo and p <= q
            if inside: got.add(me)
            elif touches and me not in got: out_ = True  # one can read it either way, unless this section cites the chapter beside the range
        if not 12 <= len(got) <= 60: continue
        if out_: why["a range reaches out"] += 1; near[f"{ks[0]} to {ks[-1]}"] = [x for x in spans[t] if touching(x, t, lo, hi, a, b, at)][:3]; continue
        if any(loose.get(k, set()) - got for k in ls): why["a looser reading finds more"] += 1; near[f"{ks[0]} to {ks[-1]}"] = sorted(set().union(*(loose.get(k, set()) for k in ls)) - got)[:4]; continue
        if any(unseen.get(k) for k in ls): why["a section without its words"] += 1; continue
        if any(" act " in m for m in got): why["an act outside of a code"] += 1; continue  # Pennsylvania has statutes that no code holds: their sections have no number of their own
        if len({m[:2] for m in got}) < 6 or not all(re.fullmatch(r"[A-Z]{2} [\w.:/-]+", m) for m in got): why["few States"] += 1; continue
        res[f"{ks[0]} to {ks[-1].split(' ', 1)[1]}"] = {"kind": kind, "number": no, "head": name, "sections": ks, "cited_by": sorted(got)}
    # a subchapter that has the same sections as its chapter counts once
    Path(out).write_text(json.dumps(res, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(len(found), "codes;", len(res), "chapters;", dict(why))
    json.dump(near, open(str(out) + ".near", "w"), indent=0)


if __name__ == "__main__": main()

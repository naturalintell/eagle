#!/usr/bin/env python3
"""Who cites what, read from the official texts.

Within the United States Code: which sections cite which from another title, where two readings agree: the links that the Office of the Law Revision Counsel marks in its
XML, and the words (“section 2101 of title 29”); a section is left out if any looser reading of the words finds one more place. From the Code of Federal Regulations to the United States Code: the citations in full (“42 U.S.C. 7414(a)”), for
sections whose number appears in no other way in the same parts or next to their title, so that the list is beyond doubt. A section that is cited only in a line on
authority inside a regulation is left out of the tasks too, for one can read it either way.

For a chapter, everything that cites any of its sections counts, whether the official links mark it or the words name it (“section 5 of title 40”, “22 U.S.C. 2770 and 2778”). It is
used only if the loosest reading of the words finds no place more, and if nobody cites a range that reaches out of it.

    python3 findings/official/fetch.py && python3 -I findings/official/text.py
    python3 benchmark/citations.py citations.json
"""
import collections, json, os, re, sqlite3, sys
import xml.etree.ElementTree as ET
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

CACHE = Path(os.environ.get("EAGLE_US_LAW", Path.home() / ".cache" / "eagle-us-law"))
U = "{http://xml.house.gov/schemas/uslm/1.0}"
NOT_LAW = {"notes", "note", "sourceCredit", "toc", "footnote", "heading"}
GONE = ("repealed", "omitted", "transferred", "renumbered")
NUM = r"\d+[A-Za-z]*(?:[-–]\d+[A-Za-z]*)*"
SEC = NUM + r"(?:\(\w+\))*"
WORDS = re.compile(rf"\b[Ss]ections? ((?:{SEC})(?:(?:,? and |,? or |, | to | through )(?:(?:paragraph|subsection|clause|subparagraph)s? [()\w ,]+ of (?:section )?)?(?:{SEC}))*),? of title (\d+)\b(?!,? (?:of the )?(?:Code of Fed|C\.?\s?F\.?\s?R))")
dash = lambda s: s.replace("–", "-").replace("—", "-")


def marked(path):
    out = []

    def links(e, into):
        for c in e:
            if c.tag.replace(U, "") in NOT_LAW: continue
            h = c.get("href", "").split("/")
            if c.tag == U + "ref" and h[1:3] == ["us", "usc"] and len(h) > 4 and h[4][:1] == "s": into.add(f"{h[3][1:]} {dash(h[4][1:])}")
            links(c, into)

    for s in ET.parse(path).getroot().iter(U + "section"):
        i = s.get("identifier", "").split("/")
        if len(i) == 5 and i[2] == "usc" and i[4][:1] == "s" and s.get("status") not in GONE:
            found = set(); links(s, found)
            out.append((f"{i[3][1:]} {dash(i[4][1:])}", found))
    return out


def chapters(path, most=25):
    """The parts of a title with 4 to `most` sections in force: (kind, number, name, [sections])."""
    out = []
    for kind in ("chapter", "subchapter", "part"):
        for e in ET.parse(path).getroot().iter(U + kind):
            ks = []
            for s in e.iter(U + "section"):
                i = s.get("identifier", "").split("/")
                if len(i) == 5 and i[2] == "usc" and i[4][:1] == "s" and s.get("status") not in GONE: ks.append(f"{i[3][1:]} {dash(i[4][1:])}")
            text = lambda t: re.sub(r"\s+", " ", "".join("".join(x.itertext()) for x in e.findall(U + t))).strip(" —.")
            if 4 <= len(ks) <= most and len(set(ks)) == len(ks) and e.get("status") not in GONE: out.append((kind, text("num"), text("heading"), ks))
    return out


def whole(parts, usable, by, loosely, spans, every):
    """Chapters with everything that cites any of their sections, if the loosest reading of all of them finds no place more; a range must not reach out of the chapter."""
    out, n = {}, lambda k: int(re.match(r"\d+", k.split(" ", 1)[1])[0])
    at = {k: i for l in every.values() for i, k in enumerate(l)}  # in the order of the Code
    for kind, no, name, ks in parts:
        t, a, b = ks[0].split()[0], n(ks[0]), n(ks[-1])
        if not name or not all(usable(k) for k in ks) or sorted(at[k] for k in ks) != list(range(at[ks[0]], at[ks[0]] + len(ks))): continue  # nothing else stands between them
        if any(x <= b and y >= a and not (a <= x and y <= b) for x, y in spans(t)): continue
        got = {m for k in ks for m in by.get(k, ())} - set(ks)
        if 13 <= len(got) <= 60 and sum(bool(by.get(k)) for k in ks) >= 3 and loosely(ks, got) and all(re.fullmatch(r"\d+ [\w.-]+", x) for x in got):
            out[f"{ks[0]} to {ks[-1].split(' ', 1)[1]}"] = {"kind": kind, "number": no, "head": name, "sections": ks, "cited_by": sorted(got)}
    return out


ONE = NUM + r"(?:\s?\((?:\d{1,3}|[A-Za-z]{1,5})\))*"
FULL = re.compile(rf"\b(\d+)\s*U\.?\s?S\.?\s?C\.?\s*(?:§+|[Ss]ections?|[Ss]ecs?\.)?\s*({ONE}(?:(?:,?\s*et\.?\s*seq\.?)?(?:\s*[,;]\s*(?:and|or)?\s*|\s+(?:and|or|through|to)\s+)(?:§+\s*)?{ONE}(?!\s*(?:U\.?\s?S|C\.?F\.?R|Stat|F\.?R)))*)(\s*,?\s*et\.? seq)?")


def regulations(db, heads, parts, every):
    known, of = {k.lower(): k for k in heads}, lambda t, n: f"{t} {n}" if f"{t} {n}" in heads else known.get(f"{t} {n}".lower(), f"{t} {n}")  # “12 U.S.C. 1701U” is section 1701u
    at, runs = {k: i for l in every.values() for i, k in enumerate(l)}, set()
    strict, doubt, noted, loose, spans, near = collections.defaultdict(set), set(), set(), collections.defaultdict(set), collections.defaultdict(set), collections.defaultdict(set)
    for cite, head, text in db.execute("select cite, head, text from law where cite like '% CFR %'"):
        me, text = dash(cite).replace(" CFR ", " "), dash(text)
        tokens = set(re.findall(rf"(?<![\w.-]){NUM}(?![\w-])", dash(head) + "\n" + text))
        part = me.rsplit(".", 1)[0]
        for n in tokens: near[part, n.lower()].add(me)
        titles = set(re.findall(r"\b(\d+)\s*U\.?\s?S\.?\s?C", head + "\n" + text)) | set(re.findall(r"\btitle (\d+)", text, re.I))
        if me.startswith("26 ") or re.search(r"Internal Revenue Code|I\.?R\.?C\b|I\.R\.C\.|the Code\b", text): titles.add("26")  # there a bare “section 1563” is one of title 26
        if not titles: continue
        for m in FULL.finditer(text):
            ns = re.findall(NUM, re.sub(r"\s?\([^)]*\)", "", m[2]))
            for n in ns: strict[of(m[1], n)].add(me)
            if m[3]: doubt.add(of(m[1], ns[-1]))
            if re.search(r"(?:Authority|AUTHORITY|Sec\.|[Ss]tatutory)[^.\n]{0,200}$", text[:m.start()]): noted.update(of(m[1], n) for n in ns)
            for a, b in [n.rsplit("-", 1) for n in ns if "-" in n and of(m[1], n) not in heads] + re.findall(rf"({NUM})\s+(?:through|to)\s+({NUM})", re.sub(r"\s?\([^)]*\)", "", m[2])):
                if re.match(r"\d", b): spans[m[1]].add((int(re.match(r"\d+", a)[0]), int(re.match(r"\d+", b)[0]))); runs.add((of(m[1], a), of(m[1], b), me))
        for t in titles:
            for n in tokens: loose[of(t, n)].add(me)
    for a, b, me in runs:  # “16 U.S.C. 3371-3378” cites every section between, too
        if a in at and b in at and 0 < at[b] - at[a] <= 400:
            for k in every[a.split()[0]][at[a]:at[b] + 1]: strict[k].add(me)
    good = {}
    for k, v in sorted(strict.items()):
        t, s = k.split(" ", 1); n = int(re.match(r"\d+", s)[0])
        if k in heads and k not in doubt and k not in noted and 5 <= len(v) and loose[k] == v and all(near[x.rsplit(".", 1)[0], s.lower()] <= v for x in v) and all(re.fullmatch(r"\d+ [\w.-]+", x) for x in v) and not any(a <= n <= b for a, b in spans[t]):
            good[k] = {"head": heads[k], "cited_by": sorted(v)}
    def loosely(ks, got): return all(loose.get(k, set()) <= got and all(near[x.rsplit(".", 1)[0], k.split(" ", 1)[1].lower()] <= got for x in strict.get(k, ())) for k in ks)
    return good, whole(parts, lambda k: k in heads and k not in noted, strict, loosely, lambda t: spans[t], every)


def main():
    with ProcessPoolExecutor(3) as pool:
        files = [f for f in sorted((CACHE / "usc").glob("usc*.xml")) if f.stem[-1].isdigit()]
        sections = dict(x for xs in pool.map(marked, files) for x in xs)
        parts = [x for xs in pool.map(chapters, files) for x in xs]
    by_link, by_words, heads, anyhow, within, in_full = collections.defaultdict(set), collections.defaultdict(set), {}, set(), set(), set()
    for s, found in sections.items():
        for r in found:
            if r.split()[0] != s.split()[0]: by_link[r].add(s)
    db = sqlite3.connect(CACHE / "law.sqlite")
    for cite, head, text in db.execute("select cite, head, text from law where cite like '% USC %'"):
        me = dash(cite.replace(" USC ", " ")); heads[me] = re.sub(r"\s+", " ", re.sub(r"^\W*" + re.escape(me.split(" ", 1)[1]) + r"\W*", "", dash(head))).strip(" .")
        for m in WORDS.finditer(text):
            for n in re.findall(NUM, re.sub(r"\(\w+\)", "", m[1])):
                if m[2] != me.split()[0]: by_words[f"{m[2]} {dash(n)}"].add(me)
        for m in FULL.finditer(dash(text)):  # “22 U.S.C. 2770 and 2778”
            if m[1] != me.split()[0]: in_full.update((f"{m[1]} {n}", me) for n in re.findall(NUM, re.sub(r"\s?\([^)]*\)", "", m[2])))
        # every number that stands before “title 40” in the same breath, however the words go, and every number inside a range
        for m in re.finditer(r"\b[Tt]itle (\d+)\b|Internal Revenue Code", text):
            t = m[1] or "26"
            if t == me.split()[0]: continue
            before = dash(re.split(r"[Tt]itle \d|\. [A-Z(]|\n", text[max(0, m.start() - 400):m.start()])[-1])
            before = re.sub(r"\((?:\w{1,5})\)", "", before)
            anyhow.update((f"{t} {n}", me) for n in re.findall(rf"(?<![\w.-]){NUM}(?![\w-])", before))
            within.update((t, int(re.match(r"\d+", a)[0]), int(re.match(r"\d+", b)[0])) for a, b in re.findall(rf"({NUM})\s+(?:through|to)\s+({NUM})", before))
        # “chapter 53 of title 5 (except section 5303)”, and “section 206 of such title” after another title was named
        for m in re.finditer(r"\b[Tt]itle (\d+)\b[^.;]{0,30}?\b(?:other than|except\w*|excluding|exception of|not including)\b([^.;]{0,120})", text):
            if m[1] != me.split()[0]: anyhow.update((f"{m[1]} {n}", me) for n in re.findall(rf"(?<![\w.-]){NUM}(?![\w-])", dash(re.sub(r"\((?:\w{1,5})\)", "", m[2]))))
        for m in re.finditer(r"([^.;\n]{0,160})\bof (?:such|that|said) title\b", text):
            for t in set(re.findall(r"\b[Tt]itle (\d+)\b", text[max(0, m.start() - 600):m.end()])) - {me.split()[0]}:
                anyhow.update((f"{t} {n}", me) for n in re.findall(rf"(?<![\w.-]){NUM}(?![\w-])", dash(re.sub(r"\((?:\w{1,5})\)", "", m[1]))))
        for t, n in re.findall(rf"\b(\d+) U\.?S\.?C\.? (?:§+ ?)?({NUM})", dash(text)):
            if t != me.split()[0]: anyhow.add((f"{t} {n}", me))
    more = {k for k, me in anyhow if me not in by_words[k]}
    inside = lambda k: any(t == k.split()[0] and a < int(re.match(r"\d+", k.split()[1])[0]) < b for t, a, b in within)
    both = {k: {"head": heads[k], "cited_by": sorted(v)} for k, v in sorted(by_link.items()) if k in sections and k in heads and by_words[k] == v and k not in more and not inside(k)}
    ranges, every = collections.defaultdict(set), collections.defaultdict(list)
    for k in sections: every[k.split()[0]].append(k)
    for t, a, b in within: ranges[t].add((a, b))
    some, named = collections.defaultdict(set), collections.defaultdict(set)
    for k, me in anyhow | in_full: some[k].add(me)
    for by in (by_link, by_words): [named[k].update(v) for k, v in by.items()]
    for k, me in in_full: named[k].add(me)
    codes = whole(parts, lambda k: k in sections and k in heads, named, lambda ks, got: all(some.get(k, set()) <= got for k in ks), lambda t: ranges[t], every)
    rests, rules = regulations(db, heads, parts, every)
    Path(sys.argv[1]).write_text(json.dumps({"code": both, "regulations": rests, "code_chapters": codes, "regulation_chapters": rules}, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
    print(len(both), "sections of the Code and", len(rests), "that regulations cite;", len(codes), "and", len(rules), "whole chapters")


if __name__ == "__main__":
    main()

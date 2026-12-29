#!/usr/bin/env python3
"""Draw the charts of the README, each for light and for dark pages: docs/images/{numbers,rules,proof,benchmark}.svg and …-dark.svg, and the badges.

    python3 scripts/images.py       the numbers come from the corpus and from benchmark/summary.json
"""
import json, os, re
from pathlib import Path

HOME = Path(__file__).resolve().parent.parent
OUT = HOME / "docs" / "images"
CORPUS = Path(os.environ.get("EAGLE_CORPUS", Path.home() / ".cache" / "eagle" / "corpus"))
LIGHT = dict(BLUE="#1746d1", LINE="#071a52", INK="#0b1638", SOFT="#51608a", MIST="#eef3ff", SKY="#dce6ff", MID="#7e8bb0", PALE="#b9c3dc", PAPER="#ffffff")
DARK = dict(BLUE="#5b86ff", LINE="#c9d6ff", INK="#eef3ff", SOFT="#a9b6da", MIST="#16275f", SKY="#22356f", MID="#7f8fbd", PALE="#4a5a8c", PAPER="#0a1536")
YELLOW, NAVY = "#ffc21a", "#071a52"
globals().update(LIGHT)
STYLE = lambda: """<style>
text{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;fill:%s;font-size:17px}
.h{font-family:Rockwell,'Roboto Slab',Georgia,serif;font-weight:700;font-size:30px;letter-spacing:-.4px}
.n{font-weight:700}.s{fill:%s;font-size:15.5px}.m{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-size:16.5px}.w{fill:#fff}.d{fill:%s}
</style>""" % (INK, SOFT, NAVY)
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;")


def text(x, y, t, c="", end="start"): return f'<text x="{x}" y="{y}" class="{c}" text-anchor="{end}">{esc(t)}</text>'
def bar(x, y, w, h, fill): return f'<path d="M{x} {y}h{max(w - 4, 0):.1f}q4 0 4 4v{h - 8}q0 4 -4 4h{-max(w - 4, 0):.1f}z" fill="{fill}"/>'


def save(name, w, h, label, body):
    name = name if PAPER == LIGHT["PAPER"] else name.replace(".svg", "-dark.svg")
    (OUT / name).write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{esc(label)}">{STYLE()}<rect width="{w}" height="{h}" rx="14" fill="{PAPER}"/>{body}</svg>\n', encoding="utf-8")


def short(n): return f"{n / 1e6:.2f}".rstrip("0").rstrip(".") + "M" if n >= 1e6 else f"{round(n / 1e3)}k"


KINDS = [("duty", "somebody must do something"), ("effect", "something follows by itself"), ("definition", "a word gets its meaning"), ("power", "somebody can change the law for others"), ("prohibition", "somebody must not do something"),
         ("permission", "somebody may do something"), ("procedure", "steps come in an order"), ("exemption", "a rule stops for some"), ("right", "somebody can demand something"), ("penalty", "a breach has a price")]


def numbers():
    total = json.loads((CORPUS / "corpus.json").read_text()).values(); s = lambda k: sum(c.get(k, 0) for c in total) / 1e6
    theorems = sum(len(re.findall(r"^(?:@\[[^\]]*\] )?(?:private |protected )?theorem ", f.read_text(encoding="utf-8"), re.M)) for f in [*(HOME / "Eagle").rglob("*.lean")])
    cells = [(f"{s('programs'):.2f}M", "sections of law,", "each one a program"), (f"{s('rules'):.0f}M", "rules, each tied to the", "words that make it law"), (f"{s('references'):.1f}M", "links from one", "provision to another"), (str(theorems), "theorems, every one", "checked by Lean")]
    b = "".join(f'<text x="{40 + 240 * i}" y="84" class="h" style="font-size:52px;letter-spacing:-1.5px;fill:{BLUE}">{n}</text>' + text(40 + 240 * i, 118, a, "s") + text(40 + 240 * i, 140, c, "s") + (f'<path d="M{16 + 240 * i} 40v104" stroke="{SKY}" stroke-width="2"/>' if i else "") for i, (n, a, c) in enumerate(cells))
    save("numbers.svg", 1000, 180, ", ".join(f"{n} {a} {c}".rstrip(",") for n, a, c in cells), b)


def rules():
    counts = {}
    for c in json.loads((CORPUS / "corpus.json").read_text()).values():
        for k, n in c["kinds"].items(): counts[k] = counts.get(k, 0) + n
    top, b = max(counts[k] for k, _ in KINDS), text(40, 62, f"{short(sum(counts.values()))} rules, by what they do", "h")
    for i, (k, t) in enumerate(sorted(KINDS, key=lambda x: -counts[x[0]])):
        y = 100 + 38 * i
        b += text(40, y + 16, k, "m") + text(182, y + 16, t, "s") + bar(500, y, 380 * counts[k] / top, 22, BLUE) + text(512 + 380 * counts[k] / top, y + 17, short(counts[k]), "n")
    save("rules.svg", 1000, 500, "The rules of the corpus by kind: " + ", ".join(f"{k} {short(counts[k])}" for k, _ in KINDS), b)


def proof():
    b, w = "", 292
    steps = [("Your facts", "Some known, some not", MIST, ""), ("Search", "Fast, and nobody has to trust it", MIST, ""), ("Certificate", "Why it holds in every case", YELLOW, "d"), ("Checker", "Proved right in Lean", "#1746d1", "w")]
    x = 40
    for i, (a, t, fill, c) in enumerate(steps):
        b += f'<rect x="{x}" y="40" width="206" height="118" rx="12" fill="{fill}"/><text x="{x + 20}" y="86" class="h {c}" style="font-size:23px">{a}</text>'
        words, line, y = t.split(), "", 114
        for word in [*words, None]:
            if word is None or len(line) + len(word) > 21:
                b += f'<text x="{x + 20}" y="{y}" class="{c or ""}" style="font-size:15.5px">{line.strip()}</text>'; line, y = "", y + 21
            if word: line += word + " "
        if i < 3: b += f'<path d="M{x + 212} 99h18m-7 -7l7 7l-7 7" fill="none" stroke="{LINE}" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"/>'
        x += 238
    save("proof.svg", 1000, 198, "Facts go to a search that nobody has to trust. It writes a certificate, and a checker that is proved right in Lean goes through it.", b)


def benchmark():
    f = HOME / "benchmark" / "summary.json"
    if not f.exists(): return
    d = json.loads(f.read_text()); sets = [("eagle", "Search + Eagle", BLUE), ("python", "Search + Python", MID), ("search", "Search", PALE)]
    pct = lambda x: round(100 * x)
    b = text(40, 62, f"{pct(d['all']['eagle'])}% right with Eagle, {pct(d['all']['python'])}% with Python, {pct(d['all']['search'])}% with search", "h") + text(40, 92, f"{d['n']} selected tasks of the five kinds that Eagle is built for, asked {['', 'once', 'twice', 'three times'][d['times']]} each. {d['model']}.", "s")
    x = 40
    for _, name, fill in sets: b += f'<rect x="{x}" y="116" width="14" height="14" rx="3" fill="{fill}"/>' + text(x + 22, 129, name); x += 40 + 9 * len(name)
    y = 162
    for k in d["kinds"]:
        b += f'<path d="M40 {y - 10}h920" stroke="{SKY}"/>' + text(40, y + 24, k["name"], "n") + text(40, y + 48, k["what"], "s")
        for i, (s, name, fill) in enumerate(sets): b += bar(500, y + 21 * i, max(3, 400 * k[s]), 19, fill) + text(512 + max(3, 400 * k[s]), y + 21 * i + 15, f"{pct(k[s])}%", "n" if s == "eagle" else "")
        y += 86
    save("benchmark.svg", 1000, y, "Share of right answers. " + " ".join(f"{k['name']}: " + ", ".join(f"{n} {pct(k[s])}%" for s, n, _ in sets) + "." for k in d["kinds"]), b)


def badge(name, left, right, fill, ink="#fff"):
    """A label of two parts, in capitals."""
    left, right = left.upper(), right.upper(); wide = lambda t, c: round(sum(4 if x in " .,I1" else 11 if x in "MW" else c for x in t) + 22)
    a, b = wide(left, 8.1), wide(right, 8.9)
    (OUT / "badges").mkdir(exist_ok=True)
    (OUT / "badges" / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{a + b}" height="28" role="img" aria-label="{esc(left)}: {esc(right)}"><rect width="{a + b}" height="28" rx="5" fill="{fill}"/><path d="M5 0H{a}V28H5a5 5 0 0 1-5-5V5a5 5 0 0 1 5-5Z" fill="{NAVY}"/>'
        f'<g text-anchor="middle" font-family="Verdana,Geneva,\'DejaVu Sans\',sans-serif" font-size="10.5" letter-spacing=".6"><text x="{a / 2}" y="18" fill="#fff">{esc(left)}</text><text x="{a + b / 2}" y="18" fill="{ink}" font-weight="700">{esc(right)}</text></g></svg>\n', encoding="utf-8")


if __name__ == "__main__":
    for colours in (LIGHT, DARK):
        globals().update(colours); numbers(); rules(); proof(); benchmark()
    badge("law", "US law", "Federal and 50 states", "#1746d1"); badge("lean", "Lean 4", "Proved", "#1746d1"); badge("mcp", "MCP", "Server", "#1746d1"); badge("claude", "Claude Code", "Skill", "#1746d1")
    badge("sdk", "SDK", "Python and TypeScript", "#1746d1"); badge("private", "Runs", "On your machine", "#1746d1"); badge("live", "Live demo", "natural.inc/eagle", YELLOW, NAVY)
    print(*sorted(p.name for p in OUT.iterdir()))

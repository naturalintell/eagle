#!/usr/bin/env python3
"""Every section of US law compiles, can be written as prose and as code, and is read back as the same program.

    python3 tests/corpus_test.py [--all] [--corpus DIR] [--eagle PROGRAM] [--seed N]

Without --all: a sample from every title of the United States Code and of the Code of Federal Regulations and from every State, in about a
minute. With --all: all of them, in about three hours on eight cores. Skipped if the corpus is not installed.
"""
import argparse, collections, json, os, random, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'scripts'))
import places
SHARD = 40


def programs(path):
    """The sections of a file: (id, program)."""
    out = []
    with open(path, encoding='utf8') as f: t = f.read()
    for x in t.split('-- @ ')[1:]:
        i, _, code = x.partition('\n')
        if code.strip(): out.append((i, code))
    return out


def run(eagle, xs, limit):
    """Compile some programs in one process. A program that takes too long, and those after it, come back as None."""
    ask = ''.join(json.dumps({'tool': 'compile', 'args': {'text': t}}) + '\n' for _, t in xs)
    try: out = subprocess.run([eagle, 'lines'], input=ask, capture_output=True, text=True, timeout=limit, cwd=HOME).stdout
    except subprocess.TimeoutExpired as e: out = (e.stdout or b'').decode('utf8', 'ignore') if isinstance(e.stdout, (bytes, type(None))) else e.stdout
    ls = [l for l in out.split('\n') if l.strip()]
    rs = []
    for l in ls[:len(xs)]:
        try: rs.append(json.loads(l))
        except json.JSONDecodeError: break
    return rs + [None] * (len(xs) - len(rs))


def verdict(j):
    if j is None: return 'slow'
    if j.get('error'): return 'error: ' + str(j['error'])
    return 'ok' if j.get('ok', True) else 'not in both forms: ' + ' '.join(map(str, j.get('notes') or j.get('problems') or [json.dumps(j, ensure_ascii=False)[:400]]))


def main():
    p = argparse.ArgumentParser(); p.add_argument('--all', action='store_true'); p.add_argument('--corpus'); p.add_argument('--seed', type=int, default=1)
    p.add_argument('--eagle', default=os.path.join(HOME, '.lake/build/bin/eagle')); p.add_argument('--jobs', type=int, default=8); p.add_argument('--only'); p.add_argument('--each', type=int, default=6); p.add_argument('--log', action='store_true', help='print every failure')
    a = p.parse_args()
    root = next((c for c in [a.corpus or os.environ.get('EAGLE_CORPUS'), os.path.join(HOME, 'corpus'), os.path.expanduser('~/.cache/eagle/corpus')] if c and os.path.exists(os.path.join(c, 'bodies.tsv'))), None)
    if not root: print('the corpus is not installed: skipped'); return
    start, rnd = time.time(), random.Random(a.seed)
    bodies = [l.split('\t')[0] for l in open(os.path.join(root, 'bodies.tsv'), encoding='utf8') if l.strip()]
    if a.only: bodies = [b for b in bodies if b in a.only.split(',')]
    jobs = []
    for b in bodies:
        n = len(os.listdir(os.path.join(root, b, 'code')))
        if a.all: jobs += [(b, k, None) for k in range(n)]; continue
        # at least one file from every title or code
        for l in open(os.path.join(root, b, 'folders.tsv'), encoding='utf8'):
            _, first, many = l.split('\t')[:3]
            if int(many): jobs += [(b, (int(first) + rnd.randrange(int(many))) // SHARD, a.each)]
        jobs = list(dict.fromkeys(jobs))
    count, bad, slow, lost = collections.Counter(), [], [], []

    def job(j):
        b, k, most = j
        xs = programs(os.path.join(root, b, 'code', f'{k}.law'))
        if most: xs = random.Random(k).sample(xs, min(most, len(xs)))
        rs, out, at = [], [], 0
        while at < len(xs):  # after a program that takes too long, go on with the next one
            rs = run(a.eagle, xs[at:], 60)
            done = next((i for i, r in enumerate(rs) if r is None), len(rs))
            out += [(xs[at + i], verdict(r)) for i, r in enumerate(rs[:done])]
            at += done
            if at < len(xs): out.append((xs[at], verdict(run(a.eagle, [xs[at]], 300)[0]))); at += 1
        return b, out

    def cited(b):
        """The citation of a section, as it is printed, leads to that section; and so does one of a part of it."""
        out, n = [], len(os.listdir(os.path.join(root, b, 'toc')))
        rows = [l.rstrip('\n').split('\t') for k in rnd_of[b].sample(range(n), min(n, 5)) for l in open(os.path.join(root, b, 'toc', f'{k}.tsv'), encoding='utf8')]
        rows = [r for r in rows if r[2] == 'inForce' and r[3] != '0']
        rows = rnd_of[b].sample(rows, min(len(rows), 40))
        env = {**os.environ, 'EAGLE_CORPUS': root}
        ask = ''.join(json.dumps({'tool': 'laws', 'args': {'law': t, 'form': 'links'}}) + '\n' for r in rows for t in (r[1], r[0]))
        rs = [json.loads(l) for l in subprocess.run([a.eagle, 'lines'], input=ask, capture_output=True, text=True, cwd=HOME, env=env).stdout.split('\n') if l.strip()]
        for k, r in enumerate(rows):
            for t, x in zip((r[1], r[0]), rs[2 * k:2 * k + 2]):
                ids = [(x.get('section') or {}).get('id')] + [y['id'] for y in x.get('sections', [])]
                if r[0] not in ids: out.append((t, f"does not lead to {r[0]} but to {ids}: {str(x.get('error'))[:120]}"))
        return 2 * len(rows), out

    def parts(b):
        """A run of sections, “29 USC 2101 to 2109”: it has the sections in force between its ends, and everything that cites one of them, but not what they say of each other."""
        out, n, done = [], len(os.listdir(os.path.join(root, b, 'toc'))), 0
        env, bare, rnd = {**os.environ, 'EAGLE_CORPUS': root}, lambda t: re.sub(r'(?<=\w)\(.*', '', t) if '§' in t else t, random.Random(f'{a.seed} parts {b}')
        for k in rnd.sample(range(n), min(n, 3)):
            rows = [l.rstrip('\n').split('\t') for l in open(os.path.join(root, b, 'toc', f'{k}.tsv'), encoding='utf8')]
            at = rnd.randrange(max(1, len(rows) - 12)); run_ = rows[at:at + rnd.randint(3, 12)]
            if len(run_) < 3 or len({r[0].rsplit('/', 1)[0] for r in run_}) != 1 or run_[0][2] != 'inForce' or run_[-1][2] != 'inForce': continue
            live = [r for r in run_ if r[2] == 'inForce']; ask = [f"{run_[0][1]} to {run_[-1][1]}"] + [r[0] for r in live]
            rs = [json.loads(l) for l in subprocess.run([a.eagle, 'lines'], input=''.join(json.dumps({'tool': 'laws', 'args': {'law': t, 'form': 'links'}}) + '\n' for t in ask), capture_output=True, text=True, cwd=HOME, env=env).stdout.split('\n') if l.strip()]
            if any('sections' in x for x in rs): continue  # a number that stands for more than one section
            done += 1; mine = {r[1] for r in live}
            if 'members' not in rs[0]: out.append((ask[0], f"is not read as a part: {str(rs[0])[:160]}")); continue
            got, want = {bare(t) for t in rs[0]['links'].get('by') or []}, {bare(t) for x in rs[1:] for t in (x.get('links') or {}).get('by') or []} - {bare(m) for m in mine}
            if {m['cite'] for m in rs[0]['members']} != mine: out.append((ask[0], 'has other sections than those in force between its ends'))
            if got - {bare(m) for m in mine} != want: out.append((ask[0], f"lacks {sorted(want - got)[:3]}, has more: {sorted(got - want)[:3]}"))
        return done, out

    rnd_of = {b: random.Random(f'{a.seed} {b}') for b in bodies}
    with ThreadPoolExecutor(a.jobs) as pool:
        for n, out in pool.map(cited, bodies): count['citations'] += n; lost += out
        for n, out in pool.map(parts, bodies): count['parts'] += n; lost += out
    with ThreadPoolExecutor(a.jobs) as pool:
        for n, (b, out) in enumerate(pool.map(job, jobs)):
            for (i, _), v in out:
                count['sections'] += 1; count[b] += 1
                if v == 'slow': slow.append(i)
                elif v != 'ok': bad.append((i, v))
            if a.all and n % 2000 == 1999: print(f"{count['sections']:,} sections, {len(bad)} wrong, {len(slow)} slow, {time.time() - start:.0f} s", flush=True)
    # federal law and the codes have their official words for (nearly) every section in force; where regulations lack them, docs/COVERAGE.md says so
    told = open(os.path.join(HOME, 'docs/COVERAGE.md'), encoding='utf8').read()
    for b, c in json.load(open(os.path.join(root, 'corpus.json'), encoding='utf8')).items():
        few = b in bodies and c.get('texts') and c['texts'] < .97 * c['sections']
        share = f"{round(100 - 100 * c['texts'] / c['sections'])}% of the sections have their rules" if few else ''
        if few and (b.startswith('us/') or b.endswith('/code') or not any(l.startswith(f"| {places.STATES[b[:2]][0]} |") and share in l for l in told.split('\n'))): lost.append((b, f"{c['sections'] - c['texts']:,} of {c['sections']:,} sections have no text"))
    for i, v in (bad + lost)[:None if a.log else 20]: print('  WRONG', i, v[:300])
    for i in slow[:20]: print('  over five minutes', i)
    print(f"{count['citations']:,} citations and {count['parts']:,} parts of a code looked up, {len(lost)} lead elsewhere")
    print(f"{count['sections']:,} sections from {sum(1 for b in bodies if count[b])} bodies of law, {len(bad)} do not compile, {len(slow)} take too long; {time.time() - start:.0f} s")
    sys.exit(1 if bad or slow or lost else 0)


if __name__ == '__main__': main()

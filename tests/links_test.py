#!/usr/bin/env python3
"""References from one body of law to another are found however a State writes them, and the links of a chapter are shown State by State.

    python3 tests/links_test.py [--corpus DIR] [--eagle PROGRAM]

The second part is skipped if the corpus is not installed.
"""
import argparse, os, pickle, re, subprocess, sys, tempfile

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'scripts'))
import corpus, cross
from numerals import figures

FEDERAL = ['us/usc/15/8206', 'us/usc/28/1343', 'us/usc/28/1446', 'us/usc/29/2101', 'us/usc/29/2105', 'us/usc/29/2109', 'us/usc/42/1983', 'us/usc/42/300aa–1', 'us/cfr/29/825.110', 'us/cfr/29/825.112', 'us/usc/15/6501', 'us/usc/16/3371', 'us/usc/16/3372', 'us/usc/16/3373']
ASK = [('15 United States Code section 8206', ['us/usc/15/8206']), ('section 1446 of title 28, United States Code', ['us/usc/28/1446']), ('Section 1446(b) of Title 28 of the United States Code', ['us/usc/28/1446#b']),
       ('29 U.S.C. ss. 2101-2109', ['us/usc/29/2101', 'us/usc/29/2109']), ('29 U.S.C. 2101-09', ['us/usc/29/2101', 'us/usc/29/2109']), ('29 USCS Section 2101 et seq.', ['us/usc/29/2101']),
       ('42 U.S.C. 1983, 28 U.S.C. 1343', ['us/usc/28/1343', 'us/usc/42/1983']), ('42 U.S.C. § 300aa-1', ['us/usc/42/300aa–1']), ('29 CFR 825.110(a) and 825.112', ['us/cfr/29/825.110#a', 'us/cfr/29/825.112']),
       ('United States Code, title 15, section 6501', ['us/usc/15/6501']), ('16 U.S.C. 3371-3373', ['us/usc/16/3371', 'us/usc/16/3373']), ('29 U.S.C. S2101', ['us/usc/29/2101']),
       ('50 U.S.C. App. Sec. 2101', []), ('Section 8206 of the Insurance Code', [])]
STATES = {'nm': ['nm/code/3/3-60A-5'], 'nj': ['nj/code/12a/12A:9-101'], 'md': [f'md/code/{f}/3-203' for f in ('gcr', 'ab', 'ag', 'cl', 'ed', 'in', 'tr')], 'wa': ['wa/code/7/7.70.010', 'wa/code/9a/9A.46.080'], 'ma': ['ma/code/149/148', 'ma/code/149/150', 'ma/code/93/148', 'ma/code/106/3-104'], 'ny': [f'ny/code/{f}/{n}' for f, n in (('lab', '651'), ('isc', '2904'), ('pbh', '2904'), ('gbs', '899-aa'), ('edn', '4402'), ('tax', '1'), ('env', '1'))],
          'or': ['or/code/652/652.150'], 'vt': ['vt/code/18/4210', 'vt/code/9/4210']}
OWN = [('wa', 'as defined in RCW 7.70.010 or 9A.46.080', ['wa/code/7/7.70.010', 'wa/code/9a/9A.46.080']), ('ma', 'under M.G.L. c. 149, §§ 148 and 150', ['ma/code/149/148', 'ma/code/149/150']),
       ('ma', 'as defined in section 3-104 of chapter 106', ['ma/code/106/3-104']), ('nm', 'pursuant to Section 3-60A-5 NMSA 1978', ['nm/code/3/3-60A-5']), ('nj', 'N.J.S.12A:9-101', ['nj/code/12a/12A:9-101']), ('md', '§ 3-203 of the Criminal Law Article', ['md/code/gcr/3-203']),
       ('ny', 'pursuant to Insurance Law section 2904', ['ny/code/isc/2904']), ('ny', 'section 2904 of the Public Health Law', ['ny/code/pbh/2904']), ('or', 'ORS 652.150(2)', ['or/code/652/652.150#2']), ('vt', '18 V.S.A. § 4210', ['vt/code/18/4210'])]

# a State's law that names the Code late, once for two titles, or not at all; what a State's own title 25 is stays its own
SHORT = [((), 'to the District Court of the United States in the manner provided by Section 1446 of Title 28, or other authority', ['us/usc/28/1446']), (('28', '42'), 'Section 1446 of Title 28 of, and Section 1983 of Title 42 of, the United States Code', ['us/usc/28/1446', 'us/usc/42/1983']),
         (('28',), 'the United States, as defined in § 1446 of Title 28', []), ((), 'federal law or Section 1446 of Title 28 of the California Code of Regulations', []), ((), 'section 1446 of title 28 of the united states code', ['us/usc/28/1446'])]
WORDS = [('ny', '', 'section fourteen hundred forty-six of title twenty-eight of the United States code', 'section 1446 of title 28 of the United States code'), ('ny', '', 'sections sixty-five hundred, sixty-five hundred one and two hundred two-a of this article', 'sections 6500, 6501 and 202-a of this article'),
         ('ny', '', 'section ten, two or more persons', 'section 10, two or more persons'), ('ma', '', 'section twenty-five B of chapter one hundred and eleven, within', 'section 25B of chapter 111, within'), ('wv', 'wv/code/33/33-11A-12', 'section four, article eleven of this chapter', 'sections 33-11-4 of this chapter'),
         ('wv', '', 'sections one-a and three-b, article two-a, chapter eighteen-b of this code', 'sections 18B-2A-1a and 18B-2A-3b of this code')]
# sections of a State's own law, and what each of them cites
INNER = {'ma/code': {'ma/code/111/1': 'as defined in sections nine A and ten of chapter one hundred and seventy-six G', 'ma/code/111/10': 'under section 9A', 'ma/code/111/9A': 'Repealed text', 'ma/code/176g/9A': 'sections 10 and 9A of this chapter', 'ma/code/176g/10': 'section 401 or 10 of the Internal Revenue Code'},
         'pa/code': {'pa/code/1929-175/477': 'x', 'pa/code/1929-176/477': 'x', 'pa/code/1929-176/5': 'section 477(c) of the act of April 9, 1929 (P.L.177, No.175), known as The Administrative Code', 'pa/code/1929-176/6': 'section four hundred seventy-seven of this act'},
         'ok/code': {'ok/code/21/20': 'x', 'ok/code/57/20': 'x', 'ok/code/57/21': 'x', 'ok/code/21/21': 'Sections 20 and 21 of Title 57 of the Oklahoma Statutes'}}
CITES = {'ma/code/111/1': ['ma/code/176g/10', 'ma/code/176g/9A'], 'ma/code/111/10': ['ma/code/111/9A'], 'ma/code/176g/9A': ['ma/code/176g/10'], 'pa/code/1929-176/5': ['pa/code/1929-175/477#c'], 'pa/code/1929-176/6': ['pa/code/1929-176/477'], 'ok/code/21/21': ['ok/code/57/20', 'ok/code/57/21']}


def main():
    p = argparse.ArgumentParser(); p.add_argument('--corpus'); p.add_argument('--eagle', default=os.path.join(HOME, '.lake/build/bin/eagle')); a = p.parse_args(); bad = []
    cross.fed_ids(FEDERAL); names = lambda l: sorted(i + ('#' + pin if pin else '') for i, pin in l)
    for t, want in ASK:
        got = names(cross.federal(t)[0])
        if got != sorted(want): bad.append(f'{t}: {got}')
    if cross.federal('29 U.S.C. §§ 2101-2109')[1] != [('us/usc/29/2101', 'us/usc/29/2109')]: bad.append('a range is not read as a range')
    with tempfile.TemporaryDirectory() as d:
        for xx, ids in STATES.items():
            with open(f'{d}/{xx}-code.pkl', 'wb') as f: pickle.dump([{'id': i} for i in ids], f)
        for xx, t, want in OWN:
            got = sorted(set(names(cross.statutes(d, xx)(t)[0])))
            if got != sorted(want): bad.append(f'{xx}, {t}: {got}')
    for titles, x, want in SHORT:
        got = names(cross.federal(x, titles)[0])
        if got != sorted(want): bad.append(f'{x}: {got}')
    for xx, me, x, want in WORDS:
        if figures(x, xx, me) != want: bad.append(f'{x}: {figures(x, xx, me)}')
    n = 0
    for body, l in INNER.items():
        recs = [{'id': i, 'text': x, 'subs': [], 'rules': []} for i, x in l.items()]; corpus.cited(recs, body)
        for r in recs:
            got = sorted(b for _, b in r.get('to', [])); n += 1
            if got != CITES.get(r['id'], []): bad.append(f"{r['id']}: {got}")
    print(f'{len(ASK) + 1 + len(OWN) + len(SHORT) + len(WORDS) + n} ways of citing', end='')
    root = next((c for c in [a.corpus or os.environ.get('EAGLE_CORPUS'), os.path.join(HOME, 'corpus'), os.path.expanduser('~/.cache/eagle/corpus')] if c and os.path.exists(os.path.join(c, 'bodies.tsv'))), None)
    if not root: print('; the corpus is not installed: the links are skipped')
    else:
        run = lambda c, *x: (lambda r: r.stdout + r.stderr)(subprocess.run([a.eagle, *x], capture_output=True, text=True, env={**os.environ, 'EAGLE_CORPUS': c}))
        with open(os.path.join(root, 'bodies.tsv'), encoding='utf-8') as f: bodies = f.read().splitlines()
        have = {l.split('\t')[0] for l in bodies}
        out = run(root, 'read', '29 USC 2101 to 2109', '--links')
        m = re.search(r'Codes of the States, (\d+) sections? in (\d+) of them:', out); rows = re.findall(r'^\s*(?:- )?([A-Z][A-Za-z. ]+): (.+)$', out[m.end():] if m else '', re.M)
        mute = 'the official words of' in out  # a corpus without the words of the States' sections has few of these links, and says so
        if mute: print('; without the official words, the links of the States are not checked', end='')
        elif not m or int(m[1]) < 20 or int(m[2]) < 10: bad.append('the codes of the States that cite the WARN Act are not listed: ' + out[:300])
        elif len(rows) < int(m[2]): bad.append(f'{m[2]} States, but {len(rows)} lines')
        for b, x in (('ny/code', 'N.Y. Lab. Law'), ('ca/code', 'Cal. Unemp. Ins. Code')):
            if b in have and not mute and x not in out: bad.append(f'{x} does not stand with those that cite the WARN Act')
        print(f"; the WARN Act is cited in the codes of {m[2] if m else 0} States")
        # a corpus without some places says so wherever a reader could take a list for the whole of the law; without any corpus, a section is not looked for
        with tempfile.TemporaryDirectory() as d:
            for x in os.listdir(root):
                if x not in ('bodies.tsv', 'absent.tsv', 'ny'): os.symlink(os.path.join(root, x), os.path.join(d, x))
            with open(f'{d}/bodies.tsv', 'w', encoding='utf-8') as f: f.write('\n'.join(l for l in bodies if not l.startswith('ny/')) + '\n')
            with open(f'{d}/absent.tsv', 'w', encoding='utf-8') as f: f.write('New York\nTexas (regulations)\nthe official words of the sections\n')
            says = 'Not in this corpus: the law of New York, Texas (regulations); the official words of the sections.'
            for x in (['read', '29 USC 2101 to 2109', '--links'], ['read', '29 USC 2102', '--links'], ['read', 'N.Y. Lab. Law § 860', '--links'], ['laws']):
                if run(d, *x).count(says) != 1: bad.append(f'{x} does not say once which places are not here')
            if 'The list is complete:' in run(d, 'read', '29 USC 2102', '--links'): bad.append('a list without New York is called complete')
        with tempfile.TemporaryDirectory() as d:
            if 'scripts/get_corpus.sh' not in run(d, 'read', '29 USC 2102'): bad.append('without a corpus, a section is not explained')
        if 'Not in this corpus' in out and not os.path.exists(os.path.join(root, 'absent.tsv')): bad.append('a whole corpus is said to lack something')
    for b in bad: print('WRONG', b)
    sys.exit(bool(bad))


if __name__ == '__main__': main()

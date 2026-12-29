#!/usr/bin/env python3
"""The words of a law become the right rules: who, what, if, unless, by when; and the rules become a program that compiles.

    python3 tests/read_law_test.py
"""
import json, os, subprocess, sys

HOME = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HOME, 'scripts'))
import law_code, read_law  # noqa: E402

CASES = [  # words, what the rules have to be (the fields that are given)
    ('An employer shall pay all wages due within six days after the employee is discharged.',
     [dict(kind='duty', who='employer', what='pay all wages due', when='within six days after the employee is discharged')]),
    ('No person shall sell fireworks unless the person holds a permit.', [dict(kind='prohibition', who='person', what='sell fireworks', unless=['the person holds a permit'])]),
    ('It is unlawful for a landlord to retain a deposit.', [dict(kind='prohibition', who='landlord', what='retain a deposit')]),
    ('The commissioner may adopt rules and shall publish them.', [dict(kind='power', who='commissioner', what='adopt rules'), dict(kind='duty', who='commissioner', what='publish them')]),
    ('An employee may inspect the file.', [dict(kind='right', who='employee', what='inspect the file')]),
    ('A dealer may sell a used car.', [dict(kind='permission', who='dealer', what='sell a used car')]),
    ('An employee is entitled to receive a copy.', [dict(kind='right', who='employee', what='receive a copy')]),
    ('A person who violates this section is guilty of a misdemeanor.', [dict(kind='penalty', who='person', **{'if': ['person violates this section']})]),
    ('This section does not apply to a nonprofit corporation.', [dict(kind='exemption', who='nonprofit corporation')]),
    ('“Dealer” means a person who sells vehicles.', [dict(kind='definition', who='Dealer', what='a person who sells vehicles')]),
    ('As used in this chapter, “board” refers to the board of trustees.', [dict(kind='definition', who='board', what='the board of trustees')]),
    ('All rules adopted by the department continue in effect until repealed.', [dict(kind='effect', who='rules adopted by the department')]),
    ('This chapter does not create a cause of action against a person.', [dict(kind='effect', who='chapter', what='does not create a cause of action against a person')]),
    ('A data center retains its certification regardless of a transfer.', [dict(kind='effect', who='data center')]),
    ('The clerk shall issue the permit unless the owner:\n(1) is barred by law; and\n(2) has unpaid fines.',
     [dict(kind='duty', who='clerk', what='issue the permit', unless=[['the owner is barred by law', 'the owner has unpaid fines']])]),
    ('The board may suspend a license if the licensee:\n(1) is convicted of a felony; or\n(2) fails to pay the fee.',
     [dict(kind='power', who='board', **{'if': [['the licensee is convicted of a felony', 'the licensee fails to pay the fee']]})]),
    ('(a) An employer shall:\n(1) keep a record; and\n(2) post a notice.\n(b) The board may inspect it.',
     [dict(at='a/1', kind='duty', what='keep a record'), dict(at='a/2', kind='duty', what='post a notice'), dict(at='b', kind='power', who='board')]),
    ('(h) The owner shall pay.\n(i) The owner shall sign.\n(j) The owner shall leave.', [dict(at='h'), dict(at='i'), dict(at='j')]),
    ('(h) The owner shall:\n(i) pay the fee; and\n(ii) sign the form.', [dict(at='h/i'), dict(at='h/ii')]),
    ('If, within ten days after notice, the owner pays the fee, the clerk shall issue the permit.',
     [dict(kind='duty', who='clerk', what='issue the permit', **{'if': ['within ten days after notice, the owner pays the fee']})]),
]


def main():
    bad = 0
    for t, want in CASES:
        _, got = read_law.read(t)
        ok = len(got) == len(want) and all(all(g.get(k) == v for k, v in w.items()) for g, w in zip(got, want))
        if not ok: bad += 1; print('wrong:', t, '\n  ', json.dumps(got, ensure_ascii=False))
    lines = ''
    for t, _ in CASES:
        subs, rules = read_law.read(t)
        lines += json.dumps({'tool': 'compile', 'args': {'text': law_code.write(dict(id='x/code/1', rules=rules, subs=subs), 'sample', 'Sample', 'Ohio', 'Sample § 1', 'https://example.org', '1', t, {}, 'sample.txt')}}) + '\n'
    out = subprocess.run([os.path.join(HOME, '.lake/build/bin/eagle'), 'lines'], input=lines, capture_output=True, text=True, cwd=HOME, timeout=120).stdout
    rs = [json.loads(x) for x in out.split('\n') if x.strip()]
    bad += sum(1 for r in rs if r.get('error') or not r.get('ok', True)) + abs(len(rs) - len(CASES))
    print(f'{len(CASES)} pieces of law read, {len(rs)} programs compiled, {bad} wrong')
    sys.exit(bool(bad))


if __name__ == '__main__': main()

#!/usr/bin/env python3
"""No law may apply next year's rule to this year.

    python3 tests/dates_test.py

A code taken from its publisher in December can already hold the text of January. (So it was with the section on data brokers: the
file said 30 days, and in 2026 it was 45.) Most official texts say under each section since when it stands so. This test reads
these notes. Where a section has changed or begun after January 1, 2026, each clause of a law that quotes it must either

- belong to a rule that looks at a date: one of its conditions, or of the rules from the same official text on which it builds, names
  the day of the change or a later one (a date in another act, such as the yearly amounts of the privacy act, does not count); or
- stand in the list SAME below, with the reason why the change does not matter.

It cannot see a change that the publisher does not note, an older rule that a law leaves out, nor whether the older rule was encoded
rightly. For California every section was also compared, by a program and by reading, with the text in force in 2026.
"""

import datetime, pathlib, re, sys

HOME = pathlib.Path(__file__).resolve().parent.parent
SINCE = datetime.date(2026, 1, 1)  # a question about any day from here on must get the rule of that day
MONTHS = "january february march april may june july august september october november december".split()
NOTE = re.compile(r"(?<!repealed, )\b(?:takes? effect|effective|operative|eff\.|oper\.)(?: date)?,?(?: on| as of)?:? (?:(" + "|".join(MONTHS) + r") (\d{1,2}), (\d{4})|(\d{1,2})/(\d{1,2})/(\d{4}))", re.I)

# (law, how the number of the clause begins): why the clause needs no date
SAME = {
    ("ai_laws", "22601(e)"): "the words quoted were the same in 2026; SB 867 added a definition of toys",
    ("ca_chatbots", "22601(b)"): "the words quoted were the same in 2026; SB 867 added a definition of toys",
    ("ca_chatbots", "22602(a)"): "the words quoted were the same in 2026; SB 1119 repealed only subdivision (c), which has a rule with dates",
    ("ca_chatbots", "22602(b)(1)"): "the words quoted were the same in 2026; SB 1119 repealed only subdivision (c), which has a rule with dates",
    ("cal_warn", "1400.5"): "the same definitions in 2026, in part under other letters; the law says so",
    ("cal_warn", "1401"): "the words quoted were the same in 2026; what is new, the notice about automation, has a date",
    ("ca_workday", "512(a)"): "the words quoted were the same in 2026; the new exception for stationary engineers is named among the things left out",
    ("ca_workday", "226.7"): "the words quoted were the same in 2026; the part on security guards ended, and the law leaves guards out",
    ("ca_workday", "5("): "of Wage Order 4 only sections 4(A) and 10(C) change every year",
    ("ca_workday", "12(A)"): "of Wage Order 4 only sections 4(A) and 10(C) change every year",
    ("ca_workday", "4(C)"): "of Wage Order 4 only sections 4(A) and 10(C) change every year; the minimum wage itself is a fact that is asked for",
    ("ca_workplace_ai", "1522(b)(2)"): "a definition; the duty that uses it begins on July 1, 2027",
    ("ca_privacy", "1798.130"): "the 45 days were the same in 2026; what SB 923 changes is named among the things left out",
    ("sf_growing_company", "1798.130"): "the 45 days were the same in 2026",
    ("ca_stay_or_pay", "926("): "the same rule as section 16608, whose clause in this law looks at the date of the contract",
    ("ca_stay_or_pay", "16608(b)(2)"): "exceptions to a rule for contracts made from January 1, 2027 on, which looks at the date",
    ("il_frontier", "15(c)"): "a time limit; the duty to report looks at the date",
    ("ny_frontier", "1422(3)"): "a time limit; the duty to report looks at the date",
    ("sf_growing_company", "12999(a)(1)"): "the words quoted were the same in 2026; the penalty for repeated failures, which rose, is not stated",
    ("sf_fair_chance", "4903"): "five persons since October 1, 2018 (Ordinance 54-18)",
    ("sf_fair_chance", "4904"): "these rules are older (Ordinances 17-14 and 54-18); Ordinance 128-26 raised the fines, which have dates, and added what the law leaves out",
}


def noted(m):
    month, day, year, m2, d2, y2 = m.groups()
    return datetime.date(int(year), MONTHS.index(month.lower()) + 1, int(day)) if month else datetime.date(int(y2), int(m2), int(d2))


def flat(s):
    return re.sub(r"\s+", " ", s)


def sections(path):
    """The sections of an official text, each with the last day on which it changed or began, if that is after SINCE."""
    head, _, body = path.read_text().partition("\n\n")
    for text in re.split(r"\n\s*\n", body):
        days = [d for d in map(noted, NOTE.finditer(flat(text))) if d > SINCE]
        yield flat(text), max(days, default=None)


def clauses(text):
    """Each clause of a law: the rule it belongs to, its number, the source, the quote and the condition."""
    rule = None
    for block in re.split(r"\n(?=\S|  §|  otherwise)", text):
        if m := re.match(r"(?:define|duty|table) (\w+)", block):
            rule = m[1]
        elif m := re.match(r'  §(\S+) of (\w+) "([^"]*)"(.*)', block, re.S):
            yield rule, m[1], m[2], m[3], m[4]


def main():
    laws = {p: p.read_text() for p in sorted((HOME / "law").rglob("*.law"))}
    conditions, quoted = {}, {}  # over all laws: what each rule looks at, and which texts it quotes
    for text in laws.values():
        files = dict(re.findall(r'^source (\w+) .*? file "([^"]*)"', text, re.M))
        for rule, _, source, _, condition in clauses(text):
            conditions[rule] = conditions.get(rule, "") + " " + condition
            quoted.setdefault(rule, set()).add(files.get(source))
        for rule, done in re.findall(r"^duty (\w+) .*\n  must (?:not )?be done: (.*)", text, re.M):
            conditions[rule] = conditions.get(rule, "") + " " + done

    def last_day(rule, file, seen=()):
        """The latest day that a rule names, itself or through the rules from the same text on which it builds."""
        condition = conditions[rule]
        days = [datetime.date.fromisoformat(d) for d in re.findall(r"\d{4}-\d\d-\d\d", condition)] + [datetime.date(int(y), 1, 1) for y in re.findall(r'is "(20\d\d)"', condition)]
        for name in set(re.findall(r"\w+", re.sub(r'"[^"]*"', "", condition))) - {rule, *seen}:
            if file in quoted.get(name, ()):
                days.append(last_day(name, file, (*seen, rule)))
        return max(days, default=datetime.date.min)

    texts, wrong, looked, used = {}, [], 0, set()
    for path, text in laws.items():
        name = re.match(r"law (\w+)", text)[1]
        files = dict(re.findall(r'^source (\w+) .*? file "([^"]*)"', text, re.M))
        for rule, pin, source, quote, _ in clauses(text):
            if source not in files:
                continue
            if files[source] not in texts:
                texts[files[source]] = list(sections(HOME / files[source]))
            day = min((d or datetime.date.min for t, d in texts[files[source]] if flat(quote) in t), default=None)
            if day is None or day == datetime.date.min:
                continue
            looked += 1
            if last_day(rule, files[source]) >= day:
                continue
            key = next((k for k in SAME if k[0] == name and pin.startswith(k[1])), None)
            used.add(key)
            if not key:
                wrong.append(f"{name}: {rule} quotes §{pin}, which changed or began on {day}, and looks at no such date")
    for w in wrong:
        print("FAILED  " + w)
    for k in SAME.keys() - used:
        print(f"FAILED  the exception {k} is not needed")
    print(f"{looked} clauses quote a section that changed or began after {SINCE}; {len(used - {None})} exceptions with a reason")
    return 1 if wrong or SAME.keys() - used else 0


if __name__ == "__main__":
    sys.exit(main())

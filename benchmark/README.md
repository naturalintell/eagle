# Benchmark

<picture><source media="(prefers-color-scheme: dark)" srcset="../docs/images/benchmark-dark.svg"><img src="../docs/images/benchmark.svg" width="100%" alt="Share of right answers of the same model with Eagle, with Python and with search alone"></picture>

Fifty tasks that a search cannot finish: every link to a chapter in a whole code, and every line of a file under one of the laws with the most
moving parts. They are a selection, chosen to show what changes when an agent has the law as programs. They do not measure how a model
answers legal questions in general.

| Right answers | With Eagle | With Python | Search alone |
| --- | --- | --- | --- |
| **All 50 tasks** | **90.7%** | 32% | 29.3% |
| Trace a federal law | **100%** | 26.7% | 10% |
| Trace it through 50 states | **80%** | 3.3% | 10% |
| Trace a state law | **96.7%** | 23.3% | 43.3% |
| Audit pay | **96.7%** | 50% | 46.7% |
| Audit leave, stock and deals | **80%** | 56.7% | 36.7% |
| Seconds, median | **15** | 44 | 54 |
| Tool calls, mean | **5** | 28.8 | 26.6 |

Each task was asked three times in each setup, 450 replies in all, on December 28, 2026.

## The tasks

| Kind | Ten tasks each | The answer that counts |
| --- | --- | --- |
| **Trace a federal law** | “We are drafting a bill that repeals 18 U.S.C. §§ 3551 to 3586. Which sections in the other titles of the United States Code refer to any of these sections?”; the same for the Code of Federal Regulations | the complete list, nothing missing and nothing extra |
| **Trace it through 50 states** | “Congress is about to repeal 29 U.S.C. §§ 2101 to 2109. Which sections in the codes of the 50 States and the District of Columbia refer to any of these sections?” | the complete list |
| **Trace a state law** | the same question about a chapter of a State's code, in ten States | the complete list |
| **Audit pay** | single workdays with breaks and split shifts, overtime, exempt staff, minimum wage in California and San Francisco, federal overtime; 90 to 180 lines | the amount owed for the whole file, or the lines |
| **Audit leave, stock and deals** | family and parental leave, health care, layoffs under the WARN Act, criminal records, merger filings, crowdfunding limits, stock options, startup stock, franchise tax; 45 to 130 lines | the amount, or the lines |

[`tasks.json`](tasks.json) has every question, every file and every answer.

**How they were chosen.** The five kinds were picked because they need the whole law, or every line of a file. Within a kind, a rule picks and not a result.
A chapter to trace is drawn at random among all that a fixed number of other sections cite. The laws of the audits are the five in each of three fields (pay, people, companies) that have
the most provisions acting on each other in [Eagle's library](../law). [`make.py`](make.py) draws the facts at random, many of them right at the limits that the law sets, and a seed fixes the draw. The fifty tasks were drawn once, before any of them was run, and
all of them count.

**Which run.** The numbers are from the second run of these tasks. After the first, the answer lists and Eagle's reading of citations were corrected, and all three setups
answered every task again. One more list was corrected after that, and every reply was scored again.

## The three setups

The same model, Claude Haiku 5.5, answers each task in a new conversation, with nothing from earlier ones.

| | Search | Search + Python | Search + Eagle |
| --- | --- | --- | --- |
| Web search and reading of pages | ✓ | ✓ | ✓ |
| Full-text search in every section of the United States Code, the Code of Federal Regulations and the codes of all 50 States and the District of Columbia, with exact phrases, `OR`, and a filter by code or State | ✓ | ✓ | ✓ |
| The official texts of the State and city laws that the tasks turn on | ✓ | ✓ | ✓ |
| A calculator | ✓ | ✓ | ✓ |
| Writing and running programs on the files | | ✓ | |
| Eagle's tools | | | ✓ |

## The answers

No answer comes from Eagle.

- The links in federal law are read from the official texts by [`citations.py`](citations.py). For the Code, a section counts if the Office of the Law
  Revision Counsel marks the link or if its words name the provision. A chapter is used only if the loosest reading, any number near the
  title's, finds no place more, and if nobody cites a range of sections that reaches beyond it. For the CFR, the numbers of its sections may appear in no
  other way in the parts that cite them.
- The links in state law are read from the words of the codes by [`nation.py`](nation.py) and [`state_citations.py`](state_citations.py), in the same way: a strict reading and a
  loose one have to give the same list. A chapter of a State is left out where the structured edition of the code knows of one more place that cites it.
- The files are worked out by second versions of the laws, written in Python straight from the official texts ([`tests/`](../tests)). They share no code with Eagle.
- Six sections, in three of the lists, name a section that the Code no longer has, such as 7 U.S.C. 5940, or use a number from before its title was renumbered. They count neither for nor against a reply, in any setup; the field `either` in
  `tasks.json` names them.

A program scores the last line of each reply. A list has to be exactly right; an amount may be off by a dollar, for rounding.

## Run it

```bash
python3 benchmark/run.py ask benchmark/tasks.json replies --times 3
python3 benchmark/run.py score benchmark/tasks.json replies --out benchmark/results.json --summary benchmark/summary.json
```

This uses Claude Code (`claude -p`) with your own account, and the corpus and the official texts on your machine
(`scripts/get_corpus.sh`, `findings/official/fetch.py`). The state tasks need the texts of all 50 states, which `get_corpus.sh` does not download. [`results.json`](results.json) has every reply's answer, time and number of tool calls.

"""The client: it starts the `eagle` program once and talks to it over standard input and output. No dependencies, no network."""

from __future__ import annotations

import atexit
import datetime
import json
import os
import platform
import queue
import subprocess
import sys
import threading
from collections import deque
from decimal import Decimal
from pathlib import Path
from typing import Any, Callable, Dict, Iterable, Iterator, List, Mapping, Optional, Sequence, Tuple, Union



# ---------------------------------------------------------------- mistakes

class EagleError(Exception):
    """Something could not be worked out. The message says what to do."""


class NotSettled(EagleError):
    """The value was read although the answer is not settled. `answer` holds the range and what to ask next."""

    def __init__(self, message: str, answer: "Answer"):
        super().__init__(message)
        self.answer = answer


# ---------------------------------------------------------------- finding the program

def find_program(on_path: bool = True) -> str:
    """The `eagle` program: EAGLE_BIN, the copy inside this package, a source tree around this file, or an installed copy.

    A program that is merely called `eagle` is not used: the circuit design program EAGLE has that name."""
    looked: List[str] = []

    def there(p: Path) -> bool:
        looked.append(str(p))
        return p.is_file() and os.access(str(p), os.X_OK)

    named = os.environ.get("EAGLE_BIN")
    if named:
        if there(Path(named)):
            return named
        raise EagleError(f"EAGLE_BIN is {named}, and there is no program there. Correct it or unset it.")
    here = Path(__file__).resolve()
    if there(here.parent / "program" / "bin" / "eagle-law"):
        return looked[-1]
    for above in here.parents:
        if (above / "lakefile.toml").is_file() and there(above / ".lake" / "build" / "bin" / "eagle"):
            return looked[-1]
    if there(Path(os.environ.get("EAGLE_INSTALL", str(Path.home() / ".eagle"))) / "bin" / "eagle-law"):
        return looked[-1]
    if on_path:
        for folder in os.environ.get("PATH", "").split(os.pathsep):
            if folder and there(Path(folder) / "eagle-law"):
                return looked[-1]
    raise EagleError(
        "The eagle program was not found. Install it (see docs/USE.md), or set EAGLE_BIN to its path. "
        f"This computer is {platform.system()} {platform.machine()}; there are builds for macOS arm64 and Linux x86-64. Looked at: "
        + ", ".join(p for p in looked if "/.lake/" in p or "program" in p or ".eagle" in p)
    )


# ---------------------------------------------------------------- facts

class Facts(Dict[str, Any]):
    """Facts for one law, made by a function of `eagle_law.laws`. What is None is not known and is left out."""

    def __init__(self, law: str, facts: Mapping[str, Any]):
        super().__init__({k: v for k, v in facts.items() if v is not None})
        self.law = law


def between(low: Any, high: Any) -> Dict[str, Any]:
    """A fact that is only known within limits: `weekly_wage=between(900, 1100)`."""
    return {"min": low, "max": high}


def at_least(low: Any) -> Dict[str, Any]:
    return {"min": low}


def at_most(high: Any) -> Dict[str, Any]:
    return {"max": high}


def _plain(v: Any) -> Any:
    if isinstance(v, bool) or v is None or isinstance(v, (int, str)):
        return v
    if isinstance(v, datetime.datetime):
        return v.date().isoformat()
    if isinstance(v, datetime.date):
        return v.isoformat()
    if isinstance(v, datetime.timedelta):
        return f"{v.days} days"
    if isinstance(v, Decimal):
        return format(v, "f")
    if isinstance(v, float):
        return format(Decimal(repr(v)), "f")
    if isinstance(v, Mapping):
        return {str(k): _plain(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):  # the members of a list, such as employees
        return [_plain(x) for x in v]
    raise EagleError(f"a fact cannot be a {type(v).__name__}; give yes or no as a bool, a number, a date, or text such as '$1,200' or '>= 50'")


# ---------------------------------------------------------------- answers

class Question:
    """A fact that is still missing, with the question to put to the person."""

    def __init__(self, raw: Mapping[str, Any]):
        self.raw = raw
        self.name: str = raw["name"]
        self.ask: str = raw.get("ask") or raw["phrase"]
        self.kind: str = raw["kind"]
        #: what can be answered, if that is a fixed list; do not split `kind`, an option can hold a comma
        self.options: List[str] = list(raw.get("options", [])) or (["yes", "no"] if self.kind == "yes or no" else [])
        #: what each reply would do to the answer, for example [("no", "the penalty … is $0"), …]
        self.then: List[Tuple[str, str]] = [(t["if"], t["say"]) for t in raw.get("then", [])]
        #: why the last reply could not be used; set when `interview` has to ask again
        self.problem: Optional[str] = None

    def __repr__(self) -> str:
        return f"<Question {self.name}: {self.ask}>"


class Provision:
    """A provision of the law, quoted from the official text."""

    def __init__(self, raw: Mapping[str, Any], about: str):
        src = raw.get("source", {})
        self.pin: str = raw["pin"]
        #: the official words; empty if the law file names the provision without them
        self.quote: str = raw["quote"]
        self.title: str = src.get("title", "")
        self.cite: str = src.get("cite", "")
        self.url: str = src.get("url", "")
        #: "applies", "not met", "overridden" or "open"
        self.status: str = raw["status"]
        #: the step of the reasoning that it belongs to
        self.about = about

    def __str__(self) -> str:
        return f"{self.pin} {self.title}{', ' + self.cite if self.cite else ''}" + (f": “{self.quote}”" if self.quote else " (official wording not quoted)")

    def __repr__(self) -> str:
        return f"<Provision {self.pin} {self.title}>"


_EPOCH = datetime.date(1970, 1, 1)
_IN = {"weeks": 7, "years": 12, "hours": 60, "percent": 100}


def _value(kind: str, raw: Optional[int], text: str, one: bool) -> Any:
    """The engine counts in cents, days, months, minutes and hundredths of a percent; give back what the kind says."""
    if raw is None:
        return None
    if kind.startswith("decided by a court"):
        kind = "yes or no" if text in ("yes", "no", "yes or no") else "money" if "$" in text else ""
    if kind == "yes or no":
        return raw >= 1
    if kind == "money":
        return Decimal(raw) / 100
    if kind == "date":
        return _EPOCH + datetime.timedelta(days=raw)
    if kind.startswith("one of: "):
        return text if one else None  # a choice has no lowest and highest
    n = _IN.get(kind, 1)
    return raw // n if raw % n == 0 else raw / n


class Answer:
    """One conclusion. Read `value` only when `settled`; otherwise `text` gives the range and `needs` what to ask."""

    def __init__(self, raw: Mapping[str, Any], kind: str, omits: Sequence[str] = ()):
        self.raw = raw
        self.kind = kind
        self.name: str = raw["name"]
        #: "settled", "range", "open", "court", "silent", "contradiction", or "guessed" if it rests on `guesses`
        self.status: str = raw["status"]
        #: a sentence that can be shown as it is
        self.say: str = raw["say"]
        self.is_duty = "duty" in raw
        #: for a duty: "broken", "kept", "not broken", "does not apply" or "open"
        self.verdict: Optional[str] = raw["duty"]["verdict"] if self.is_duty else None
        self.text: str = self.verdict if self.verdict else raw["value"]
        lo, hi = raw["range"]
        #: the limits that hold whatever the missing facts are; None means that there is none
        self.low = None if self.is_duty else _value(kind, lo, raw["value"], lo == hi)
        self.high = None if self.is_duty else _value(kind, hi, raw["value"], lo == hi)
        self.needs = [Question(n) for n in raw.get("needs", [])]
        self.because: List[str] = [b["say"] for b in raw.get("because", [])]
        #: changes that would turn the answer round; "a smaller change may do too" where the nearest one is not proved
        self.unless: List[str] = [u["if"] + (f" ({u['nearest']})" if "nearest" in u else f" ({u['away']}; a smaller change may do too)" if "away" in u else "") for u in raw.get("unless", [])]
        #: what courts in different places would say, if they differ: [{"forum": …, "say": …}, …]
        self.split: List[Dict[str, Any]] = list(raw.get("split", []))
        self.omits = list(omits)
        #: the guesses that this answer rests on; see `Eagle.ask`
        self.guessed: List[str] = list(raw.get("guessed") or [])
        if self.guessed:
            self.status = "guessed"
            self.say += f", if these guesses are right: {', '.join(self.guessed)}"
        self._quick = False

    @property
    def settled(self) -> bool:
        """No missing fact can change it, and it does not rest on a guess."""
        return self.status == "settled"

    @property
    def value(self) -> Any:
        """The answer as a bool, Decimal, date or number; for a duty, its verdict. Raises `NotSettled` if there is no single answer."""
        if not self.settled:
            raise NotSettled(self._why_not(), self)
        return self.verdict if self.is_duty else self.low

    @property
    def broken(self) -> bool:
        """For a duty: is it broken? Raises `NotSettled` if that is open."""
        if not self.is_duty:
            raise EagleError(f"{self.name} is not a duty, so it cannot be broken; read `value`")
        return bool(self.value == "broken")

    def _why_not(self) -> str:
        if self.status == "guessed":
            return f"{self.say}. Ask for them, then give them as facts."
        if self.status == "court":
            return f"{self.say}. No fact is missing: a court decides. Use `text`, `low` and `high`, and name the cases in `cases`."
        if self.status == "silent":
            return f"{self.say}. That is the answer: the law gives none."
        if self.status == "contradiction":
            return f"{self.say}. Show both provisions."
        if self.needs:
            return f"{self.say}. Still needed: {'; '.join(f'{q.name} ({q.ask})' for q in self.needs[:3])}{' …' if len(self.needs) > 3 else ''}"
        if self._quick:
            return f"{self.say}. This was a quick look; ask again without `quick`."
        return f"{self.say}. The engine could not settle it."

    @property
    def provisions(self) -> List[Provision]:
        """The provisions that apply, each once. If none applies, those that were looked at and are not met."""
        every: List[Provision] = [Provision(c, s["say"]) for s in self.raw.get("steps", []) for c in s.get("clauses", [])]
        kept = [p for p in every if p.status == "applies"] or [p for p in every if p.status == "not met"]
        seen, out = set(), []
        for p in kept:
            if (p.pin, p.title, p.quote) not in seen:
                seen.add((p.pin, p.title, p.quote))
                out.append(p)
        return out

    @property
    def cases(self) -> List[Dict[str, Any]]:
        """The past cases that set the limits, if a court decides."""
        out = []
        for c in self.raw.get("courts", []):
            for side in ("atLeast", "atMost"):
                for x in c.get(side, {}).get("because", []):
                    out.append({"title": x["title"], "cite": x.get("cite", ""), "url": x.get("url", ""), "side": "floor" if side == "atLeast" else "ceiling", "result": x["result"]})
        return out

    def __repr__(self) -> str:
        return f"<{self.status} {self.name}: {self.text}>"


class Answers(Mapping[str, Answer]):
    """Answers by name, with what they do not cover."""

    def __init__(self, raw: Mapping[str, Any], kinds: Mapping[str, str]):
        self.raw = raw
        self.omits: List[str] = list(raw.get("omits", []))
        self.laws: List[Dict[str, str]] = list(raw.get("laws", []))
        #: how current the text of each statute is, if its source file says so
        self.current: List[Dict[str, str]] = list(raw.get("current", []))
        self._by = {a["name"]: Answer(a, kinds.get(a["name"], ""), self.omits) for a in raw["answers"]}
        for a in self._by.values():
            a._quick = bool(raw.get("quick"))

    def __getitem__(self, name: str) -> Answer:
        if name not in self._by:
            raise EagleError(f"`{name}` was not worked out; there are {', '.join(self._by)}. Name it in `want` to get it.")
        return self._by[name]

    def __iter__(self) -> Iterator[str]:
        return iter(self._by)

    def __len__(self) -> int:
        return len(self._by)

    def __contains__(self, name: object) -> bool:
        return name in self._by

    @property
    def settled(self) -> bool:
        return all(a.settled for a in self.values())

    @property
    def say(self) -> str:
        """Every answer in sentences, one on each line."""
        return "\n".join(a.say[:1].upper() + a.say[1:] + "." for a in self.values())

    def next_question(self, skip: Iterable[str] = ()) -> Optional[Question]:
        """The most telling fact to ask for, or None. `skip` names facts that the person cannot give."""
        skip = set(skip)
        return next((q for a in self.values() for q in a.needs if q.name not in skip), None)

    def __repr__(self) -> str:
        return f"<Answers {list(self._by.values())!r}>"


class Plan:
    """A plan that was followed over time."""

    def __init__(self, raw: Mapping[str, Any]):
        self.raw = raw
        self.breaches: List[Dict[str, Any]] = list(raw["breaches"])
        self.timeline: List[Dict[str, Any]] = list(raw["timeline"])
        self.omits: List[str] = list(raw.get("omits", []))
        #: guesses that the outcome rests on; see `Eagle.plan`
        self.guessed: List[str] = list(raw.get("guessed") or [])
        #: days on which the facts are outside what the law takes for granted; what rests on that is open
        self.outside: List[str] = [o["say"] for o in raw.get("outside", [])]
        #: duties that a missing fact leaves open: the first such day, the duty, and under "needs" the questions that settle it
        self.open: List[Dict[str, Any]] = [{**o, "needs": [Question(q) for q in o.get("needs", [])]} for o in raw.get("open", [])]

    @property
    def verdict(self) -> str:
        """"breaks" if a duty is broken, "open" if a missing fact leaves one open, "guessed" if it rests on a guess, else "keeps"."""
        return "guessed" if self.guessed else "breaks" if self.breaches else "open" if self.open else "keeps"

    def __repr__(self) -> str:
        return f"<Plan {self.verdict}: {self.raw['say']}>"


class Report:
    """Three files that say the same: a page, the data, and a proof for Lean."""

    def __init__(self, raw: Mapping[str, Any]):
        self.raw = raw
        self.page = Path(raw["page"])
        self.data = Path(raw["data"])
        self.proof = Path(raw["proof"])
        self.seal: str = raw["seal"]
        #: who checked the proof
        self.checked: str = raw["kernel"]
        #: False if Lean refused the proof. Then do not use the report.
        self.ok: bool = bool(raw.get("ok", True))

    def __repr__(self) -> str:
        return f"<Report {self.page}>"


# ---------------------------------------------------------------- the client

Law = Union[str, Facts]


class Eagle:
    """`Eagle()` starts the program when it is first needed and keeps it. Safe to share between threads.

    `home` is a folder with your own `law/` and `sources/`; leave it out for the laws that come with Eagle."""

    def __init__(self, program: Optional[str] = None, home: Optional[str] = None, timeout: float = 60):
        self._program = program
        self._home = home
        self.timeout = timeout
        self._lock = threading.RLock()
        self._run: Optional["subprocess.Popen[str]"] = None
        self._pid = 0
        self._out: "queue.Queue[Optional[str]]" = queue.Queue()
        self._err: "deque[str]" = deque(maxlen=20)
        self._info: Dict[str, Dict[str, Any]] = {}
        atexit.register(self.close)

    # -- the program

    def _start(self) -> "subprocess.Popen[str]":
        if self._run is not None and self._run.poll() is None and self._pid == os.getpid():
            return self._run
        self._program = self._program or find_program()
        env = dict(os.environ, **({"EAGLE_HOME": str(self._home)} if self._home else {}))
        try:
            run = subprocess.Popen([self._program, "lines"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8", env=env)
        except OSError as e:
            raise EagleError(f"{self._program} could not be started: {e.strerror}. If it is a build for another computer, install the right one (docs/USE.md).") from e
        out, err = queue.Queue(), deque(maxlen=20)  # type: ignore[var-annotated]

        def read() -> None:
            for line in run.stdout:  # type: ignore[union-attr]
                out.put(line)
            out.put(None)

        threading.Thread(target=read, daemon=True).start()
        threading.Thread(target=lambda: err.extend(run.stderr), daemon=True).start()  # type: ignore[arg-type]
        self._run, self._pid, self._out, self._err = run, os.getpid(), out, err
        return run

    def close(self) -> None:
        with self._lock:
            run, self._run = self._run, None
            self._info = {}
            if run is not None and self._pid == os.getpid():
                run.kill()
                run.wait()
                for f in (run.stdin, run.stdout, run.stderr):
                    try:
                        f.close()  # type: ignore[union-attr]
                    except OSError:
                        pass

    def __enter__(self) -> "Eagle":
        return self

    def __exit__(self, *_: Any) -> None:
        self.close()

    def _many(self, requests: Sequence[Tuple[str, Mapping[str, Any]]]) -> List[Dict[str, Any]]:
        text = [json.dumps({"tool": t, "args": {k: v for k, v in a.items() if v is not None}}, ensure_ascii=False) + "\n" for t, a in requests]
        with self._lock:
            run = self._start()

            def write() -> None:
                try:
                    for line in text:
                        run.stdin.write(line)  # type: ignore[union-attr]
                    run.stdin.flush()  # type: ignore[union-attr]
                except (OSError, ValueError):
                    pass  # the reader below says that the program has stopped

            threading.Thread(target=write, daemon=True).start()
            replies = []
            for t, _ in requests:
                try:
                    line = self._out.get(timeout=self.timeout)
                except queue.Empty:
                    self.close()
                    raise EagleError(f"`{t}` took more than {self.timeout} seconds and was stopped. Give more facts, name fewer conclusions in `want`, or raise `timeout`.") from None
                if line is None:
                    said = "".join(self._err).strip()
                    self.close()
                    raise EagleError(f"the eagle program stopped during `{t}`{': ' + said if said else ''}. The next call starts it again.")
                replies.append(json.loads(line))
            return replies

    def call(self, tool: str, **args: Any) -> Dict[str, Any]:
        """One request to the program as it is, and its reply as data. The other methods are made of this."""
        return _checked(self._many([(tool, args)])[0])

    # -- laws

    def laws(self, search: str = "") -> List[Dict[str, Any]]:
        """The laws that can be reasoned about: id, title, place and the questions that people ask."""
        found: List[Dict[str, Any]] = self.call("laws", search=search)["laws"]
        return found

    def law(self, name: str) -> Dict[str, Any]:
        """The facts a law needs, what can be worked out from them, and what it leaves out."""
        if name not in self._info:
            self._info[name] = self.call("laws", law=name)
        return self._info[name]

    def _kinds(self, name: str) -> Dict[str, str]:
        return {c["name"]: c["kind"] for c in self.law(name)["conclusions"]}

    # -- answers

    def ask(self, law: Law, facts: Optional[Mapping[str, Any]] = None, *, want: Union[str, Sequence[str], None] = None, guesses: Optional[Mapping[str, Any]] = None, as_of: Union[datetime.date, str, None] = None, forum: Optional[str] = None, why: bool = True, quick: bool = False) -> Answers:
        """Work out an answer: `ask(laws.final_pay(dismissed=True))` or `ask("final_pay", {"dismissed": True})`.

        Give only what was stated. Anything that you or a language model filled in goes into `guesses`: an answer that
        needs one of them has the status "guessed", and its `value` cannot be read by accident.

        `as_of` is a date: cases decided later do not count. `forum` is the state or the court where the question comes up:
        only cases that bind there set limits. `quick` gives a first range that is right but may be too wide, and no questions."""
        name, known = _subject(law, facts)
        args = {"law": name, "facts": known, "want": _names(want), "guesses": _extra(guesses, known), "as_of": _plain(as_of), "forum": forum, "why": why, "quick": quick or None}
        return Answers(self.call("ask", **args), self._kinds(name))

    def ask_many(self, law: str, rows: Iterable[Mapping[str, Any]], *, want: Union[str, Sequence[str], None] = None, as_of: Union[datetime.date, str, None] = None, forum: Optional[str] = None, why: bool = False, quick: bool = False) -> List[Union[Answers, EagleError]]:
        """The same question for many sets of facts, in order. A row that is wrong gives an EagleError in its place, so that the
        others are still answered. Set `why=True` for the smallest reasons, which takes longer."""
        kinds, wanted = self._kinds(law), _names(want)
        out: List[Union[Answers, EagleError]] = []
        good: List[Tuple[str, Mapping[str, Any]]] = []
        where: List[int] = []
        for i, row in enumerate(rows):
            try:
                good.append(_subject(law, row))
                where.append(i)
                out.append(EagleError("not worked out"))
            except EagleError as e:
                out.append(e)
        for i, r in zip(where, self._many([("ask", {"law": n, "facts": f, "want": wanted, "as_of": _plain(as_of), "forum": forum, "why": why, "quick": quick or None}) for n, f in good])):
            try:
                out[i] = Answers(_checked(r), kinds)
            except EagleError as e:
                out[i] = e
        return out

    def interview(self, law: Law, facts: Optional[Mapping[str, Any]] = None, *, reply: Callable[[Question], Any], want: Union[str, Sequence[str], None] = None, as_of: Union[datetime.date, str, None] = None, forum: Optional[str] = None, limit: int = 40) -> Answers:
        """Ask for the missing facts, the most telling first, until nothing that is still open could change the answer.

        `reply` gets a Question and gives the person's answer, or None if they do not know. A reply that cannot be read, or
        that does not fit the other facts, is asked for again, with the reason in `question.problem`."""
        name, known = _subject(law, facts)
        skip: List[str] = []
        answers = self.ask(name, known, want=want, as_of=as_of, forum=forum)
        for _ in range(limit):
            q = answers.next_question(skip)
            if q is None:
                break
            for _ in range(3):
                given = reply(q)
                if given is None or given == "":
                    skip.append(q.name)
                    break
                try:
                    answers = self.ask(name, {**known, q.name: given}, want=want, as_of=as_of, forum=forum)
                    known[q.name] = _plain(given)
                    break
                except EagleError as e:
                    q.problem = str(e)
            else:
                skip.append(q.name)
        return answers

    def plan(self, law: Law, facts: Optional[Mapping[str, Any]] = None, events: Sequence[Mapping[str, Any]] = (), *, want: Union[str, Sequence[str], None] = None, guesses: Optional[Mapping[str, Any]] = None, forum: Optional[str] = None) -> Plan:
        """Follow dated events: `{"on": "2027-01-11", "what": "First round", "add": {"losses_30": 28}, "set": {…}}`.

        `guesses` are as in `ask`: a verdict that rests on one is "guessed"."""
        name, known = _subject(law, facts)
        plan = [{k: _plain(v) for k, v in e.items()} for e in events]
        args = {"law": name, "facts": known, "plan": plan, "want": _names(want), "forum": forum}
        full = Plan(self.call("path", guesses=_extra(guesses, known), **args))
        if full.guessed:
            sure = Plan(self.call("path", **args))
            if sure.verdict == "breaks":
                return sure  # the stated facts alone break a duty
        return full

    def report(self, law: Law, facts: Optional[Mapping[str, Any]] = None, *, to: Union[str, Path], question: str = "", want: Union[str, Sequence[str], None] = None, guesses: Optional[Mapping[str, Any]] = None, as_of: Union[datetime.date, str, None] = None, forum: Optional[str] = None) -> Report:
        """Write a page, its data and a Lean proof into the folder `to`."""
        name, known = _subject(law, facts)
        return Report(self.call("report", law=name, facts=known, want=_names(want), question=question or None, guesses=_extra(guesses, known), as_of=_plain(as_of), forum=forum, folder=str(Path(to).resolve())))

    def verify(self, report: Union[str, Path]) -> Tuple[bool, List[str]]:
        """Work a report out again: whether it holds, and the notes on why."""
        p = Path(report)
        r = self.call("verify", report=str((p / "report.json" if p.is_dir() else p).resolve()))
        return bool(r["ok"]), list(r["notes"])


def _names(want: Union[str, Sequence[str], None]) -> Optional[List[str]]:
    return None if want is None else [want] if isinstance(want, str) else list(want)


def _subject(law: Law, facts: Optional[Mapping[str, Any]]) -> Tuple[str, Dict[str, Any]]:
    known = {**(law if isinstance(law, Facts) else {}), **(facts or {})}
    return (law.law if isinstance(law, Facts) else law), {k: _plain(v) for k, v in known.items() if v is not None}


def _extra(guesses: Optional[Mapping[str, Any]], known: Mapping[str, Any]) -> Optional[Dict[str, Any]]:
    """The guesses that no stated fact replaces."""
    return {k: _plain(v) for k, v in (guesses or {}).items() if v is not None and k not in known} or None


def _checked(r: Dict[str, Any]) -> Dict[str, Any]:
    if "error" in r:
        e = r["error"]
        raise EagleError("; ".join(e) if isinstance(e, list) else str(e))
    return r


def main() -> None:
    """The command `eagle-law`: the program itself, with this package's laws."""
    try:
        program = find_program(on_path=False)
    except EagleError as e:
        sys.exit(str(e))
    os.execv(program, [program, *sys.argv[1:]])

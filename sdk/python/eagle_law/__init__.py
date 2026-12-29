"""Eagle: what a law says, worked out from facts and proved. See docs/USE.md.

    from eagle_law import Eagle, laws

    eagle = Eagle()
    answers = eagle.ask(laws.final_pay(dismissed=True, ended="2026-11-02", paid_on="2026-11-20", wilful=True, cut_short=False, daily_wage="$200"))
    print(answers["penalty"].value, answers["penalty"].provisions)

It is information about the law, not legal advice. Have a lawyer check before you rely on an answer."""

from . import laws
from .client import Answer, Answers, Facts, NotSettled, Eagle, EagleError, Plan, Provision, Question, Report, at_least, at_most, between, find_program

__all__ = ["Eagle", "laws", "Answer", "Answers", "Facts", "NotSettled", "EagleError", "Plan", "Provision", "Question", "Report", "at_least", "at_most", "between", "find_program"]

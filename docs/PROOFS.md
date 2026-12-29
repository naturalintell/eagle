# What is proved

All of this is checked by Lean when the project is built. `tests/run.py` confirms that nothing rests on more than Lean's three
standard axioms.

## What a law means

A compiled law is a `Program`: a number of facts, then steps, each worked out from what comes before it. Every value is a whole
number (cents, days, months, minutes, a count, 1 for yes and 0 for no). An `Env` gives a value to everything. `p.Valid env` says that
`env` obeys every step; where a court decides, any value that respects the past cases is allowed. Facts that are only partly known
are a `box`: one range for each fact.

## The answers

```
theorem Program.range_of_eval (p) (box) (i) (v) … (h : lookup (p.eval box) i = v)
    (env) (hbox : InBox env 0 box) (hv : p.Valid env) : Iv.Mem (env i) v

theorem Program.never_below (p) (box) (givens) (i) (m) (uses) (c : Cert) (h : p.refutes … c = true)
    (env) (hbox : InBox env 0 box) (hv : p.Valid env) (hg : ∀ f ∈ givens, f.holds env) : m ≤ env i

theorem Program.never_above … : env i ≤ m
```

Read: in every situation that fits what is known, and with every decision that a court may take, the value lies in the range that
was worked out. A report is a Lean file that applies these to its own law and facts. The compiled program is written out in it as data,
and `decide` runs the checker inside the kernel.

The theorems are about ranges, and they assume `givens`: what the law file takes for granted with `given`. They say nothing about the words
around a result: `SILENT`, `CONTRADICTION` and `COURT`, the reasons, what would change the answer, and the walk through a plan. Those are
ordinary code. What a plan says about causes has a proof of its own, below.

`refutes` is the checker for certificates. The solver splits cases and adds up inequalities; the certificate records which. The
checker narrows ranges, follows the splits, adds up the same inequalities and looks for a contradiction (`Program.refute_sound`).
It knows about rounding, products, completed months and the bounds of past cases.

## A rule of somebody's own

`rule` puts a company's formula beside the law and asks for a case that breaks the statement. The formula often works out the same things as the law in
other words, so both are first brought into plainer steps: sums in the place of names, known factors multiplied out, the hours above a line written with the hours below it.

```
theorem Program.plain_valid        (p) (box) (goal) (env) : InBox env 0 box → p.Valid env → (∀ f ∈ goal, f.holds env) → (p.plain box goal).Valid env
theorem Program.plain_refute_sound (p) (box) (given goal) (uses) (c : Cert) (h : (p.plain box given).refutes box (given ++ goal) uses c = true)
    (env) : InBox env 0 box → p.Valid env → ¬ ∀ f ∈ given ++ goal, f.holds env
```

Read: a certificate for the plainer steps is a proof about the law itself. So `HOLDS` and the upper end of `MOST` are proved for every case. A case that is shown is
worked out again under the law as it stands. Reading the person's formulas is ordinary code (`tests/rule_test.py` compares it with brute force).

## Code and prose

```
theorem Law.read_write (m : Mode) (ext) (l : Law) (h : l.writable m ext = true) : parse m (l.write m ext) = .ok l
theorem Law.write_inj  (m : Mode) (ext) (a b : Law) … (h : a.write m ext = b.write m ext) : a = b
```

`Mode` is code or prose, and one grammar serves both. `writable` is checked by the compiler for each law: no two terms have the same
words, and no term begins with a word that the grammar needs.

In the exact prose the words of one term are held together by no-break spaces. Those get lost in editors and in chat, so the reader
puts them back from the list of terms at the top. That step is not part of the theorem. `compile` therefore reads its own output
again before it gives it out, and falls back on the exact text if the result is not the same law.

## Past cases

`le` compares two situations: no stronger on any factor. `Fair f` says that `f` never gives less to a stronger case, and
`Follows f cs` that it decides the past cases as they were decided.

```
theorem Precedent.within   : Fair le f → Follows f cs → AboveFloor le cs x (f x) ∧ BelowCeiling le cs x (f x)
theorem Precedent.anywhere : Consistent le cs → AboveFloor le cs x v → BelowCeiling le cs x v → ∃ f, Fair le f ∧ Follows f cs ∧ f x = v
theorem Precedent.forced_yes : … (every fair f that follows the cases says yes to x) ↔ ∃ c ∈ cs, c.out = 1 ∧ le c.at_ x
```

Real cases sometimes contradict each other. Then no judge can follow them all, and `anywhere` does not apply. The program leaves a
floor out if some past case sets a lower ceiling for the same situation, and a ceiling out if some past case sets a higher floor. The
answer names the cases. That choice is a convention of this language, not a theorem about courts.

The program computes the floors and ceilings that these theorems describe:

```
theorem judge_exact : (no binding case has a rival) →
  ((Step.judge (pastBounds ws ps)).holds env v ↔ AboveFloor … (env v) ∧ BelowCeiling … (env v))
```

It covers laws in which no two binding cases contradict each other on the same facts. For the others the rule above, which leaves both
out, is tested.

### Courts

`Court.binds q c f` says that a court `f` must follow a decision of `c`; `bindingIn q f cs` are the cases that `f` must follow.

```
theorem Court.supreme_binds   : known f = true → binds q .supreme f = true
theorem Court.binds_below     : Below g f → binds q c f = true → binds q c g = true
theorem everywhere            : f ∈ fs → Fair le g → Follows g (bindingIn q f cs) →
                                  AboveFloor le (bindingAll q fs cs) x (g x) ∧ BelowCeiling le (bindingAll q fs cs) x (g x)
theorem no_common_rule        : c ∈ cs → d ∈ ds → le c.at_ x → le x d.at_ → d.out < c.out →
                                  ¬ ∃ f, Fair le f ∧ Follows f cs ∧ Follows f ds
```

Read `binds_below`: what binds a court binds the courts whose decisions are appealed to it. Read `everywhere`: an answer without a `forum`,
from the cases that bind every court, holds in each of them. Read `no_common_rule`: in a circuit split no single fair rule fits both
sides, so an answer has to name the court. Which court decided a case is read from its name; that is ordinary code.

## Several laws at once

```
theorem Layers.highest      : (Step.rule (topClauses up ps) d).holds env v ↔
                                (some layer in play gives env v, and none in play gives more [less]) ∨ (none is in play, and d holds)
theorem Layers.never_below  : p ∈ ps → p.1.holds env → p.2.eval env ≤ env v
theorem Layers.more_layers  : (every layer of ps is in qs) → (one of ps is in play) → env v ≤ env w
```

With `highest`, nobody gets less than any law in play gives, and one law more never gives less. These are about clauses without `despite`.

## Schedules

`raw` is the amount before rounding, `Rising` says that it never drops where one line ends and the next begins, `Smooth` that the lines meet.

```
theorem Brackets.exact        : Sorted env a bs → (the lines are worked out) → (the rule holds) → env v = roundDiv r (raw …) q
theorem Brackets.program_mono : (same lines, Rising) → x.eval env ≤ x.eval env' → env v ≤ env' v
theorem Brackets.no_cliff     : Smooth a bs → x ≤ y → raw a bs y - raw a bs x ≤ top a bs * (y - x)
theorem Brackets.marginal     : Smooth a bs → raw a bs x = a.at_ x + extra a.rate bs x
theorem Brackets.joins_smooth : (∀ f ∈ joins a bs, f.holds env) → Smooth … ∧ Sorted env a bs
```

More never owes less; what is added never costs more than the highest rate; and the table is the same as “each rate on its own slice”.
`check` proves the conditions `joins` for the numbers in the file, or shows the line at which they fail. Rounding can move an amount by a cent,
which is why a claim that compares three rounded amounts allows for one.

## Lists

```
theorem Lists.exact       : (total is rest).holds env v ↔ env v = sumOf env is + rest
theorem Lists.open_covers : (total (listed ++ others) none).holds env v → (∀ i ∈ others, 0 ≤ env i) → … →
                              ∃ x, 0 ≤ x ∧ (total listed (some rest)).holds (env with x for rest) v
```

A total over a list of any length is covered by the open total, in which one number stands for all who are not listed. So what holds for the
open total holds for every list. The other direction is not true: the open total also allows numbers that no list can give, and two totals over
one list are not tied together. Before `check` calls a claim false it looks for a real list on which it fails; if it finds none, it says “not settled”.

## Causes

A plan has events. A world is the plan with only some of them. `Enough s S`: the events `S` can happen, and in every situation that fits what is known
they lead to the breach. `Spared s S`: they can happen without the others, and then in no situation is there a breach. “Can happen” is part of both,
because anything could be said of a world that is impossible. So a certificate also carries one possible situation.

```
def ButFor s all e   := Enough s all ∧ Spared s (without e all)
def Minimal s S      := Enough s S ∧ ∀ T, T.Sublist S → T ≠ S → Spared s T

theorem butFor_sound     : isButFor s certificates all e = true → ButFor s all e
theorem minimal_sound    : isMinimal s certificates S = true → Minimal s S
theorem butFor_in_every  : Mounting s → ButFor s all e → S.Sublist all → Enough s S → e ∈ S
theorem two_fires        : Mounting s → Enough s S → Enough s T → (no event in both) → … → ∀ e, ¬ ButFor s all e
```

`path` says “without it, no breach” only if the certificates pass `isButFor`, and lists only sets that pass `isMinimal`. `Mounting` says that more events
never undo a breach; the last two theorems need it, the first two do not. That the worlds are built from the events in the right way (which
counts are added up on which day) is ordinary code, tested against a second version in Python.

This is a definition for rules, and a narrow one. Courts ask more, such as whether a harm was foreseeable.

## Time

`monthsBetween` counts completed months between two days, with the short months handled: a month after January 31 is the last day of
February. `monthsBetween_mono` and `plusMonths_mono` prove that later days never give fewer months, which is why the ends of a range of
dates give the ends of the range of results. The tests compare the calendar with Python's.

`plusMonths_days` says how many days some months are at least and at most, whatever the first day is. So the checker knows that five years
after a day is later than four years after it.

When one of the two days is known, the checker also gets the day on which each number of months in the law is reached: “months from birth
to 2032-12-31 is at least 73 years” becomes “born on or before December 31, 1959”. So a rule in years of age can be compared with the same
rule in dates of birth. `Step.fms_sound` proves this step. If neither day is known, such a comparison can stay “not settled”.

## Two versions of a law

`check --against` asks for each conclusion whether it can come out higher or lower. “Never” is a certificate that `refutes` accepts, for the
two versions side by side over the same facts. Where a law is silent or contradicts itself, it allows several values. That is no change if
both versions allow the same ones, so the certificate is then about values that one version allows and the other does not. A change is
only reported with a situation that shows it. How the two versions are put side by side is ordinary code, tested with random amendments.

Dated clauses and tables have no theorem of their own. The compiler turns the days of a version into a condition on the date, so the theorems
about answers cover them as they cover any condition.

## What has to be trusted

- Lean's kernel.
- For an answer without a report: Lean's compiler too, since the program runs as compiled code. A report does not need that.
- That the file says what the statute says, and that the facts are true.
- The step from a law file to the program that the theorems are about: `Eagle/Lang/Elab.lean` decides what a clause, an exception or a past
  case means. It is tested with random laws against a second version of the rules in Python, not proved.
- For the sentences in an answer: the code that puts numbers into words. The report states each claim in Lean next to its sentence, and names what
  the law takes for granted. Read the claim if it matters.
- For a report that somebody gives you: that the law in it is the real one. `verify` makes the report again from the law and the facts inside it,
  compares every sentence and every proof, and says whether the law is the one in your library. It cannot say who made the report, or whether
  the facts are true.

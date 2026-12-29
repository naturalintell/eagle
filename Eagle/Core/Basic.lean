/-!
# The core: what a law means

Every law written in Eagle becomes a `Program`: a list of facts, then a list of steps that each fix one more value.
All values are integers (cents, days, months, counts; yes is 1 and no is 0), and all conditions are linear, so that
questions about *every* case can be settled and not only questions about one.

This file is the whole meaning. Everything else in the project is either a way of writing programs or a way of finding
answers about them, and each way of finding answers has a theorem that refers back to `Program.Valid` below.
-/

namespace Eagle

/-- A situation: the value of every fact and of everything the law concludes. -/
abbrev Env := Nat → Int

/-- A linear expression `k + c₁·x₁ + c₂·x₂ + …`. -/
structure Lin where
  k : Int
  ts : List (Int × Nat)
deriving DecidableEq, Repr, Inhabited, BEq

namespace Lin

def sum (env : Env) : List (Int × Nat) → Int
  | [] => 0
  | (c, i) :: ts => c * env i + sum env ts

def eval (env : Env) (l : Lin) : Int := l.k + sum env l.ts

def const (k : Int) : Lin := ⟨k, []⟩
def var (i : Nat) : Lin := ⟨0, [(1, i)]⟩

/-- Put one term into a sum and go on with `rest`. Written this way, without a measure, so that the kernel can run it. -/
def mergeAt (c : Int) (i : Nat) (rest : List (Int × Nat) → List (Int × Nat)) : List (Int × Nat) → List (Int × Nat)
  | [] => (c, i) :: rest []
  | (d, j) :: bs =>
    if i < j then (c, i) :: rest ((d, j) :: bs)
    else if j < i then (d, j) :: mergeAt c i rest bs
    else if c + d = 0 then rest bs
    else (c + d, i) :: rest bs

/-- Merge two sums, joining equal variables when both are sorted. -/
def merge : List (Int × Nat) → List (Int × Nat) → List (Int × Nat)
  | [] => fun b => b
  | (c, i) :: as => mergeAt c i (merge as)

def add (a b : Lin) : Lin := ⟨a.k + b.k, merge a.ts b.ts⟩

def scale (m : Int) (a : Lin) : Lin :=
  if m = 0 then const 0 else ⟨m * a.k, a.ts.map fun (c, i) => (m * c, i)⟩

def neg (a : Lin) : Lin := scale (-1) a
def sub (a b : Lin) : Lin := add a (neg b)
/-- `a + n` -/
def shift (n : Int) (a : Lin) : Lin := ⟨a.k + n, a.ts⟩

@[simp] theorem sum_nil (env) : sum env [] = 0 := rfl
@[simp] theorem sum_cons (env c i ts) : sum env ((c, i) :: ts) = c * env i + sum env ts := rfl

theorem sum_merge (env : Env) (a b : List (Int × Nat)) : sum env (merge a b) = sum env a + sum env b := by
  induction a generalizing b with
  | nil => simp [merge]
  | cons t as ih =>
    obtain ⟨c, i⟩ := t
    simp only [merge]
    induction b with
    | nil => simp [mergeAt, ih]
    | cons u bs ihb =>
      obtain ⟨d, j⟩ := u
      simp only [mergeAt]
      split
      · simp only [sum_cons, ih]; omega
      · split
        · simp only [sum_cons, ihb]; omega
        · have e : i = j := by omega
          subst e
          split
          · have : d = -c := by omega
            subst this
            simp only [ih, sum_cons, Int.neg_mul]; omega
          · simp only [sum_cons, ih, Int.add_mul]; omega

theorem sum_scale (env : Env) (m : Int) (a : List (Int × Nat)) :
    sum env (a.map fun (c, i) => (m * c, i)) = m * sum env a := by
  induction a with
  | nil => simp
  | cons t ts ih => obtain ⟨c, i⟩ := t; simp only [List.map_cons, sum_cons, ih, Int.mul_add, Int.mul_assoc]

@[simp] theorem eval_const (env k) : (const k).eval env = k := by simp [const, eval]
@[simp] theorem eval_var (env i) : (var i).eval env = env i := by simp [var, eval]
@[simp] theorem eval_add (env a b) : (add a b).eval env = a.eval env + b.eval env := by
  simp only [add, eval, sum_merge]; omega
@[simp] theorem eval_scale (env m a) : (scale m a).eval env = m * a.eval env := by
  unfold scale
  split
  · next h => simp [h]
  · simp only [eval, sum_scale, Int.mul_add]
@[simp] theorem eval_neg (env a) : (neg a).eval env = - a.eval env := by simp [neg]
@[simp] theorem eval_sub (env a b) : (sub a b).eval env = a.eval env - b.eval env := by simp [sub]; omega
@[simp] theorem eval_shift (env n a) : (shift n a).eval env = a.eval env + n := by simp [shift, eval]; omega

end Lin

/-- Conditions. `le l` says `l ≤ 0`. There is no "not": over the integers the opposite of `l ≤ 0` is `1 - l ≤ 0`. -/
inductive Fm where
  | tt
  | ff
  | le (l : Lin)
  | and (f g : Fm)
  | or (f g : Fm)
deriving DecidableEq, Repr, Inhabited, BEq

namespace Fm

def holds (env : Env) : Fm → Prop
  | tt => True
  | ff => False
  | le l => l.eval env ≤ 0
  | and f g => f.holds env ∧ g.holds env
  | or f g => f.holds env ∨ g.holds env

def neg : Fm → Fm
  | tt => ff
  | ff => tt
  | le l => le (l.neg.shift 1)
  | and f g => or f.neg g.neg
  | or f g => and f.neg g.neg

instance decHolds (env : Env) : (f : Fm) → Decidable (f.holds env)
  | tt => .isTrue trivial
  | ff => .isFalse id
  | le l => inferInstanceAs (Decidable (l.eval env ≤ 0))
  | and f g => @instDecidableAnd _ _ (decHolds env f) (decHolds env g)
  | or f g => @instDecidableOr _ _ (decHolds env f) (decHolds env g)

@[simp] theorem holds_tt (env) : tt.holds env ↔ True := Iff.rfl
@[simp] theorem holds_ff (env) : ff.holds env ↔ False := Iff.rfl
@[simp] theorem holds_le (env l) : (le l).holds env ↔ l.eval env ≤ 0 := Iff.rfl
@[simp] theorem holds_and (env f g) : (and f g).holds env ↔ f.holds env ∧ g.holds env := Iff.rfl
@[simp] theorem holds_or (env f g) : (or f g).holds env ↔ f.holds env ∨ g.holds env := Iff.rfl

/-- The opposite of a condition holds exactly when the condition does not. -/
@[simp] theorem holds_neg (env : Env) (f : Fm) : f.neg.holds env ↔ ¬ f.holds env := by
  induction f with
  | tt => simp [neg]
  | ff => simp [neg]
  | le l => simp [neg]; omega
  | and f g ihf ihg =>
    simp only [neg, holds_or, holds_and, ihf, ihg]
    exact Decidable.not_and_iff_or_not.symm
  | or f g ihf ihg => simp only [neg, holds_or, holds_and, ihf, ihg, not_or]

/-- `a ≤ b` -/
def leq (a b : Lin) : Fm := le (a.sub b)
/-- `a = b` -/
def eql (a b : Lin) : Fm := and (leq a b) (leq b a)
/-- the yes/no value `i` is yes -/
def yes (i : Nat) : Fm := le ((Lin.var i).neg.shift 1)

@[simp] theorem holds_leq (env a b) : (leq a b).holds env ↔ a.eval env ≤ b.eval env := by simp [leq]; omega
@[simp] theorem holds_eql (env a b) : (eql a b).holds env ↔ a.eval env = b.eval env := by simp [eql]; omega
@[simp] theorem holds_yes (env i) : (yes i).holds env ↔ 1 ≤ env i := by simp [yes]; omega

end Fm

/-! ## Rules with exceptions -/

/-- One clause of a rule. When its condition holds it gives the value `val`, or, if `val` is `none`, it only switches
off the clauses it overrides. `over` lists the positions of the earlier clauses it overrides ("despite subsection (1)"). -/
structure Clause where
  cond : Fm
  val : Option Lin
  over : List Nat
deriving DecidableEq, Repr, Inhabited, BEq

/-- No later clause that overrides clause `i` is live. -/
def unblocked (i : Nat) : List Clause → List Fm → Fm
  | d :: ds, f :: fs => if d.over.contains i then .and f.neg (unblocked i ds fs) else unblocked i ds fs
  | _, _ => .tt

/-- A clause is *live* when its condition holds and no live clause overrides it. -/
def liveFms : Nat → List Clause → List Fm
  | _, [] => []
  | i, c :: cs =>
    let later := liveFms (i + 1) cs
    .and c.cond (unblocked i cs later) :: later

/-- Some live clause gives the value `v`. -/
def someLive (v : Nat) : List Clause → List Fm → Fm
  | c :: cs, f :: fs =>
    match c.val with
    | some l => .or (.and f (.eql (.var v) l)) (someLive v cs fs)
    | none => someLive v cs fs
  | _, _ => .ff

/-- No live clause gives any value. -/
def noneLive : List Clause → List Fm → Fm
  | c :: cs, f :: fs =>
    match c.val with
    | some _ => .and f.neg (noneLive cs fs)
    | none => noneLive cs fs
  | _, _ => .tt

def dfltFm (v : Nat) : Option Lin → Fm
  | some l => .eql (.var v) l
  | none => .tt

/-- What a rule says about its value `v`. If live clauses give several values, any of them may be the answer: the law
contradicts itself, and Eagle does not choose. If none is live and there is no "otherwise", any value may be the
answer: the law is silent. -/
def ruleFm (v : Nat) (cs : List Clause) (dflt : Option Lin) : Fm :=
  .or (someLive v cs (liveFms 0 cs)) (.and (noneLive cs (liveFms 0 cs)) (dfltFm v dflt))

/-! ## Rounding and the calendar -/

inductive Round where
  | down
  | up
  | near
deriving DecidableEq, Repr, Inhabited, BEq

/-- `a / q` rounded. Halves round up. -/
def roundDiv : Round → Int → Nat → Int
  | .down, a, q => a / q
  | .up, a, q => -((-a) / q)
  | .near, a, q => (2 * a + q) / (2 * q)

/-- Days since 1970-01-01 of a date in the Gregorian calendar (Hinnant's algorithm). -/
def dayNumber (y m d : Int) : Int :=
  let y' := if m ≤ 2 then y - 1 else y
  let era := y' / 400
  let yoe := y' - era * 400
  let mp := (m + 9) % 12
  let doy := (153 * mp + 2) / 5 + d - 1
  let doe := yoe * 365 + yoe / 4 - yoe / 100 + doy
  era * 146097 + doe - 719468

/-- The year, month and day of a day number. -/
def civil (z : Int) : Int × Int × Int :=
  let z := z + 719468
  let era := z / 146097
  let doe := z - era * 146097
  let yoe := (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365
  let doy := doe - (365 * yoe + yoe / 4 - yoe / 100)
  let mp := (5 * doy + 2) / 153
  let d := doy - (153 * mp + 2) / 5 + 1
  let m := if mp < 10 then mp + 3 else mp - 9
  let y := yoe + era * 400
  (if m ≤ 2 then y + 1 else y, m, d)

def daysInMonth (y m : Int) : Int :=
  if m = 2 then (if y % 4 = 0 ∧ (y % 100 ≠ 0 ∨ y % 400 = 0) then 29 else 28)
  else if m = 4 ∨ m = 6 ∨ m = 9 ∨ m = 11 then 30 else 31

/-- The same day of the month, `m` months later; the last day of that month if it is shorter. -/
def plusMonths (z m : Int) : Int :=
  let (y, mo, d) := civil z
  let t := y * 12 + (mo - 1) + m
  let y' := t / 12
  let mo' := t % 12 + 1
  dayNumber y' mo' (min d (daysInMonth y' mo'))

/-- Completed months from date `a` to date `b`. -/
def monthsBetween (a b : Int) : Int :=
  let (ya, ma, _) := civil a
  let (yb, mb, _) := civil b
  let m := (yb * 12 + mb) - (ya * 12 + ma)
  if plusMonths a m ≤ b then m else m - 1

/-! ## Programs -/

/-- A limit on what a decision-maker may decide: when `guard` holds, the value is at least (or at most) `bound`. -/
structure Bound where
  guard : Fm
  lower : Bool
  bound : Lin
deriving DecidableEq, Repr, Inhabited, BEq

/-- One step. Each fixes the next value from the facts and the values before it. -/
inductive Step where
  /-- the value is given by clauses, with exceptions -/
  | rule (cs : List Clause) (dflt : Option Lin)
  /-- a person decides the value, within these bounds; precedents are bounds -/
  | judge (bs : List Bound)
  | mul (a b : Lin)
  | round (r : Round) (q : Nat) (a : Lin)
  | min (a b : Lin)
  | max (a b : Lin)
  | plusMonths (d m : Lin)
  | monthsBetween (a b : Lin)
deriving DecidableEq, Repr, Inhabited, BEq

def Bound.ok (env : Env) (v : Nat) (b : Bound) : Prop :=
  b.guard.holds env → if b.lower then b.bound.eval env ≤ env v else env v ≤ b.bound.eval env

/-- The step is respected: value `v` is what the step says. -/
def Step.holds (env : Env) (v : Nat) : Step → Prop
  | .rule cs d => (ruleFm v cs d).holds env
  | .judge bs => ∀ b ∈ bs, b.ok env v
  | .mul a b => env v = a.eval env * b.eval env
  | .round r q a => env v = roundDiv r (a.eval env) q
  | .min a b => env v = Min.min (a.eval env) (b.eval env)
  | .max a b => env v = Max.max (a.eval env) (b.eval env)
  | .plusMonths d m => env v = Eagle.plusMonths (d.eval env) (m.eval env)
  | .monthsBetween a b => env v = Eagle.monthsBetween (a.eval env) (b.eval env)

/-- A range of integers; `none` is no limit. -/
structure Iv where
  lo : Option Int
  hi : Option Int
deriving DecidableEq, Repr, Inhabited, BEq

def Iv.Mem (x : Int) (v : Iv) : Prop := (∀ a, v.lo = some a → a ≤ x) ∧ (∀ b, v.hi = some b → x ≤ b)

/-- Every value listed in `box` is in its range; the first range is for value `i`. -/
def InBox (env : Env) : Nat → List Iv → Prop
  | _, [] => True
  | i, v :: vs => Iv.Mem (env i) v ∧ InBox env (i + 1) vs

def StepsHold (env : Env) : Nat → List Step → Prop
  | _, [] => True
  | v, s :: ss => s.holds env v ∧ StepsHold env (v + 1) ss

/-- The steps of a law. Value `i` is a fact when `i < n` and the result of a step from `n` on. -/
structure Program where
  /-- how many facts there are -/
  n : Nat
  steps : List Step
deriving DecidableEq, Repr, Inhabited, BEq

/-- **The meaning of a law.** A situation is valid when every step is respected. -/
def Program.Valid (p : Program) (env : Env) : Prop := StepsHold env p.n p.steps

end Eagle

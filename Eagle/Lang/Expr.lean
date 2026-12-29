import Eagle.Core.Basic
import Eagle.Lang.Tok

/-!
# Amounts and conditions, in code and in prose

`payroll >= $2,500,000 and (service >= 60 months or retired)` in code is, in prose,

    all of the following are true:
        (1) the employer's payroll is at least $2,500,000; and
        (2) any of the following is true:
            (2.1) the employee's length of service is at least 60 months; or
            (2.2) the employee has retired

Statutes number their paragraphs so that "and" and "or" cannot be confused. The prose form does the same, always, and
in code a mix of `and` and `or` without brackets is refused. `Cond.read_write` proves for both forms that what is
written is what is read.
-/

namespace Eagle.Lang

inductive Unit_ where
  | count | days | weeks | months | years | hours | minutes | percent
deriving DecidableEq, Repr, Inhabited

inductive Op where
  | add | sub | mul
deriving DecidableEq, Repr, Inhabited

inductive Num where
  | lit (u : Unit_) (n : Nat)
  | cash (cents : Nat)
  | date (y m d : Nat)
  | name (x : String)
  | bin (o : Op) (a b : Num)
  /-- `p/q of a` -/
  | frac (p q : Nat) (a : Num)
  | pct (p : Nat) (a : Num)
  | lesser (a b : Num)
  | greater (a b : Num)
  | round (r : Round) (a : Num)
  /-- completed months from one date to another -/
  | months (a b : Num)
  /-- the number of days, weeks, months, … in a length of time -/
  | count (u : Unit_) (a : Num)
deriving DecidableEq, Repr, Inhabited

inductive Cmp where
  | lt | le | eq | ge | gt | ne
  | before | onBefore | onAfter | after
deriving DecidableEq, Repr, Inhabited

inductive Cond where
  | name (x : String)
  | cmp (c : Cmp) (a b : Num)
  | opt (x o : String) (pos : Bool)
  | breach (x : String)
  | not (c : Cond)
  | and (a b : Cond)
  | or (a b : Cond)
deriving DecidableEq, Repr, Inhabited

/-- An error, and how many tokens were left when it was found. -/
structure Err where
  msg : String
  left : Nat
deriving Repr, Inhabited, DecidableEq

/-- What a reader returns: what it read, and the tokens after it. -/
notation:max "Res(" α ")" => Except Err (α × List Tok)

def fail {α} (msg : String) (ts : List Tok) : Except Err α := .error ⟨msg, ts.length⟩

/-- Take these tokens off the front. -/
def eat : List Tok → List Tok → Option (List Tok)
  | [], ts => some ts
  | k :: ks, t :: ts => if k = t then eat ks ts else none
  | _ :: _, [] => none

@[simp] theorem eat_app (ks r : List Tok) : eat ks (ks ++ r) = some r := by
  induction ks with
  | nil => rfl
  | cons k ks ih => simp [eat, ih]

def words (s : String) : List Tok := (splitOn ' ' s.toList).map fun cs =>
  match cs with
  | [c] => if isPunct c then .sym c else .w (String.ofList cs)
  | _ => .w (String.ofList cs)

/-! ## How names are written

In code a name is an identifier. In prose it is the phrase that the law gives it, and a yes/no name also has a phrase
for "no". -/

structure Names where
  word : String → String
  read : String → Option String
  neg : String → Option String
  readNeg : String → Option String

/-- Words that begin something other than a name. -/
def reserved : Mode → List String
  | .code => ["lesser", "greater", "rounded", "months", "number", "not", "breach"]
  | .prose => ["the", "it", "there", "all", "any"]

/-- The names do not get in the way of the fixed words. -/
def Names.fits (d : Names) (m : Mode) : Bool :=
  (reserved m).all fun s => (d.read s).isNone && (d.readNeg s).isNone

/-- The name is written in a way that can be read. -/
def Names.ok (d : Names) (x : String) : Bool :=
  d.read (d.word x) == some x && (d.readNeg (d.word x)).isNone &&
    (match d.neg x with | some s => d.readNeg s == some x | none => true)

/-! ## Fixed words -/

def unitWord : Unit_ → Nat → List Tok
  | .count, _ => []
  | .days, n => [.w (if n = 1 then "day" else "days")]
  | .weeks, n => [.w (if n = 1 then "week" else "weeks")]
  | .months, n => [.w (if n = 1 then "month" else "months")]
  | .years, n => [.w (if n = 1 then "year" else "years")]
  | .hours, n => [.w (if n = 1 then "hour" else "hours")]
  | .minutes, n => [.w (if n = 1 then "minute" else "minutes")]
  | .percent, _ => [.w "percent"]

def unit? (s : String) : Option Unit_ :=
  if s = "days" ∨ s = "day" then some .days
  else if s = "weeks" ∨ s = "week" then some .weeks
  else if s = "months" ∨ s = "month" then some .months
  else if s = "years" ∨ s = "year" then some .years
  else if s = "hours" ∨ s = "hour" then some .hours
  else if s = "minutes" ∨ s = "minute" then some .minutes
  else if s = "percent" then some .percent
  else none

def opToks : Mode → Op → List Tok
  | .code, .add => [.w "+"]
  | .code, .sub => [.w "-"]
  | .code, .mul => [.w "*"]
  | .prose, .add => [.w "plus"]
  | .prose, .sub => [.w "minus"]
  | .prose, .mul => [.w "multiplied", .w "by"]

def op? (m : Mode) (ts : List Tok) : Option (Op × List Tok) :=
  match eat (opToks m .add) ts with
  | some r => some (.add, r)
  | none => match eat (opToks m .sub) ts with
    | some r => some (.sub, r)
    | none => match eat (opToks m .mul) ts with
      | some r => some (.mul, r)
      | none => none

inductive KN where
  | lesser | greater | down | up | near | months | number
deriving DecidableEq, Repr

def KN.toks : Mode → KN → List Tok
  | .code, .lesser => [.w "lesser", .w "of"]
  | .code, .greater => [.w "greater", .w "of"]
  | .code, .down => [.w "rounded", .w "down"]
  | .code, .up => [.w "rounded", .w "up"]
  | .code, .near => [.w "rounded", .w "nearest"]
  | .code, .months => [.w "months", .w "from"]
  | .code, .number => [.w "number", .w "of"]
  | .prose, .lesser => [.w "the", .w "lesser", .w "of"]
  | .prose, .greater => [.w "the", .w "greater", .w "of"]
  | .prose, .down => [.w "the", .w "result", .sym ',', .w "rounded", .w "down", .sym ',', .w "of"]
  | .prose, .up => [.w "the", .w "result", .sym ',', .w "rounded", .w "up", .sym ',', .w "of"]
  | .prose, .near => [.w "the", .w "result", .sym ',', .w "rounded", .w "off", .sym ',', .w "of"]
  | .prose, .months => [.w "the", .w "number", .w "of", .w "completed", .w "months", .w "from"]
  | .prose, .number => [.w "the", .w "number", .w "of"]

def KN.all : List KN := [.lesser, .greater, .down, .up, .near, .months, .number]

def kn? (m : Mode) (ts : List Tok) : List KN → Option (KN × List Tok)
  | [] => none
  | k :: ks => match eat (k.toks m) ts with | some r => some (k, r) | none => kn? m ts ks

/-! ## Amounts -/

def Num.size : Num → Nat
  | .lit _ _ | .cash _ | .date _ _ _ | .name _ => 1
  | .bin _ a b | .lesser a b | .greater a b | .months a b => a.size + b.size + 1
  | .frac _ _ a | .pct _ a | .round _ a | .count _ a => a.size + 1

def roundKN : Round → KN | .down => .down | .up => .up | .near => .near

def Num.write (m : Mode) (d : Names) : Num → List Tok
  | .lit u n => .num n :: unitWord u n
  | .cash c => [.money c]
  | .date y mo da => [.date y mo da]
  | .name x => [.w (d.word x)]
  | .bin o a b => .sym '[' :: (a.write m d ++ (opToks m o ++ (b.write m d ++ [.sym ']'])))
  | .frac p q a => .num p :: .w "/" :: .num q :: .w "of" :: a.write m d
  | .pct p a => .num p :: .w "percent" :: .w "of" :: a.write m d
  | .lesser a b => KN.lesser.toks m ++ (a.write m d ++ .w "and" :: b.write m d)
  | .greater a b => KN.greater.toks m ++ (a.write m d ++ .w "and" :: b.write m d)
  | .round r a => (roundKN r).toks m ++ a.write m d
  | .months a b => KN.months.toks m ++ (a.write m d ++ .w "to" :: b.write m d)
  | .count u a => KN.number.toks m ++ (.w (match unitWord u 2 with | [.w s] => s | _ => "units") :: .w "in" :: a.write m d)

/-- After a whole number: a unit, a fraction, a percentage, or nothing. -/
def readLit (rec : List Tok → Res(Num)) (k : Nat) (ts : List Tok) : Res(Num) :=
  match ts with
  | .w s :: r =>
    if s = "/" then
      match r with
      | .num q :: .w s' :: r =>
        if s' = "of" then do let (a, r) ← rec r; .ok (.frac k q a, r) else fail "after a fraction, write `of`" r
      | _ => fail "after `/` write a whole number and `of`" r
    else
      match unit? s with
      | some u =>
        match u, r with
        | .percent, .w s' :: r' =>
          if s' = "of" then do let (a, r) ← rec r'; .ok (.pct k a, r) else .ok (.lit u k, r)
        | _, _ => .ok (.lit u k, r)
      | none => .ok (.lit .count k, ts)
  | _ => .ok (.lit .count k, ts)

/-- `… + b - c`, from left to right, up to where no sign follows. -/
def readOps (m : Mode) (rec : List Tok → Res(Num)) : Nat → Option Op → Num → List Tok → Res(Num)
  | 0, _, _, ts => fail "too long" ts
  | n + 1, prev, a, ts =>
    match op? m ts with
    | none => .ok (a, ts)
    | some (o, r) =>
      if prev.any (fun p => (p == .mul) != (o == .mul)) then
        fail "`*` is mixed with `+` or `-`: put square brackets around one of them, like `[a * b] + c`" ts
      else do
        let (b, r) ← rec r
        readOps m rec n (some o) (.bin o a b) r

def expectW (s : String) (ts : List Tok) : Except Err (List Tok) :=
  match ts with
  | .w t :: r => if t = s then .ok r else fail s!"expected `{s}`" ts
  | _ => fail s!"expected `{s}`" ts

def expectS (c : Char) (ts : List Tok) : Except Err (List Tok) :=
  match ts with
  | .sym t :: r => if t = c then .ok r else fail s!"expected `{c}`" ts
  | _ => fail s!"expected `{c}`" ts

def readN (m : Mode) (d : Names) : Nat → List Tok → Res(Num)
  | 0, ts => fail "too deeply nested" ts
  | n + 1, ts =>
    match ts with
    | .num k :: r => readLit (readN m d n) k r
    | .money c :: r => .ok (.cash c, r)
    | .date y mo da :: r => .ok (.date y mo da, r)
    | .sym c :: r =>
      if c = '[' then do
        let (a, r) ← readN m d n r
        let (a, r) ← readOps m (readN m d n) (n + 1) none a r
        let r ← expectS ']' r
        .ok (a, r)
      else fail "expected a number, an amount, a date or a name" ts
    | .w s :: r =>
      match d.read s with
      | some x => .ok (.name x, r)
      | none =>
        match kn? m ts KN.all with
        | some (.lesser, r) => do
          let (a, r) ← readN m d n r; let r ← expectW "and" r; let (b, r) ← readN m d n r; .ok (.lesser a b, r)
        | some (.greater, r) => do
          let (a, r) ← readN m d n r; let r ← expectW "and" r; let (b, r) ← readN m d n r; .ok (.greater a b, r)
        | some (.down, r) => do let (a, r) ← readN m d n r; .ok (.round .down a, r)
        | some (.up, r) => do let (a, r) ← readN m d n r; .ok (.round .up a, r)
        | some (.near, r) => do let (a, r) ← readN m d n r; .ok (.round .near a, r)
        | some (.months, r) => do
          let (a, r) ← readN m d n r; let r ← expectW "to" r; let (b, r) ← readN m d n r; .ok (.months a b, r)
        | some (.number, r) =>
          match r with
          | .w s :: r => do
            let r ← expectW "in" r
            match unit? s with
            | some u => let (a, r) ← readN m d n r; .ok (.count u a, r)
            | none => fail s!"`{s}` is not a unit; use days, weeks, months, years, hours or minutes" r
          | _ => fail "expected a unit" r
        | none => fail s!"`{s}` is not a name in this law" ts
    | _ => fail "expected a number, an amount, a date or a name" ts

def Num.good (d : Names) : Num → Bool
  | .lit _ _ | .cash _ | .date _ _ _ => true
  | .name x => d.ok x
  | .bin _ a b | .lesser a b | .greater a b | .months a b => a.good d && b.good d
  | .frac _ _ a | .pct _ a | .round _ a => a.good d
  | .count u a => u != .count && a.good d

/-- What may follow an amount without being taken for a part of it. -/
def clearN : List Tok → Bool
  | .w s :: _ => (unit? s).isNone && s != "/" && s != "of"
  | _ => true

theorem readLit_lit (rec) (u : Unit_) (k : Nat) (r : List Tok) (h : clearN r = true) :
    readLit rec k (unitWord u k ++ r) = .ok (.lit u k, r) := by
  cases u with
  | count =>
    simp only [unitWord, List.nil_append, readLit]
    split
    · next s r' =>
      simp only [clearN, Bool.and_eq_true, bne_iff_ne, ne_eq, Option.isNone_iff_eq_none] at h
      simp [h.1.1, h.1.2]
    · rfl
  | percent =>
    simp only [unitWord, List.cons_append, List.nil_append, readLit]
    simp only [show unit? "percent" = some .percent from by decide]
    simp only [show ("percent" = "/") = False from by simp, ite_false]
    split
    · next s r' =>
      simp only [clearN, Bool.and_eq_true, bne_iff_ne, ne_eq] at h
      simp [h.2]
    · rfl
  | _ =>
    simp only [unitWord, List.cons_append, List.nil_append]
    split <;> simp [readLit, unit?]

theorem op?_op (m : Mode) (o : Op) (r : List Tok) : op? m (opToks m o ++ r) = some (o, r) := by
  cases m <;> cases o <;> simp [op?, opToks, eat]

theorem clearN_op (m : Mode) (o : Op) (r : List Tok) : clearN (opToks m o ++ r) = true := by
  cases m <;> cases o <;> simp [opToks, clearN, unit?]

theorem kn?_kn (m : Mode) (k : KN) (r : List Tok) (h : k = .number → ∀ r', r ≠ .w "completed" :: r') :
    kn? m (k.toks m ++ r) KN.all = some (k, r) := by
  cases m <;> cases k <;> simp [kn?, KN.all, KN.toks, eat]
  cases r with
  | nil => simp [eat]
  | cons t r =>
    by_cases ht : Tok.w "completed" = t
    · exact absurd (by rw [← ht]) (h rfl r)
    · simp [eat, ht]

theorem kn_head (m : Mode) (k : KN) : ∃ s t, k.toks m = .w s :: t ∧ s ∈ reserved m := by
  cases m <;> cases k <;> simp [KN.toks, reserved]

theorem Names.fits_read {d : Names} {m : Mode} (h : d.fits m = true) {s : String} (hs : s ∈ reserved m) :
    d.read s = none ∧ d.readNeg s = none := by
  have := List.all_eq_true.1 h s hs
  simpa [Option.isNone_iff_eq_none] using this

theorem readN_kn {m : Mode} {d : Names} (hd : d.fits m = true) (k : KN) (r : List Tok)
    (h : k = .number → ∀ r', r ≠ .w "completed" :: r') :
    ∃ s t, k.toks m ++ r = .w s :: t ∧ d.read s = none ∧ d.readNeg s = none ∧ kn? m (.w s :: t) KN.all = some (k, r) := by
  obtain ⟨s, t, h1, h2⟩ := kn_head m k
  refine ⟨s, t ++ r, by simp [h1], (d.fits_read hd h2).1, (d.fits_read hd h2).2, ?_⟩
  have := kn?_kn m k r h
  rwa [h1] at this

@[simp] theorem expectW_self (s : String) (r : List Tok) : expectW s (.w s :: r) = .ok r := by simp [expectW]
@[simp] theorem expectS_self (c : Char) (r : List Tok) : expectS c (.sym c :: r) = .ok r := by simp [expectS]

theorem clearN_and (r) : clearN (.w "and" :: r) = true := by simp [clearN, unit?]
theorem clearN_to (r) : clearN (.w "to" :: r) = true := by simp [clearN, unit?]

theorem Num.size_pos (a : Num) : 0 < a.size := by cases a <;> simp [Num.size]

/-- **Amounts survive being written and read.** -/
theorem Num.read_write {m : Mode} {d : Names} (hd : d.fits m = true) : ∀ (n : Nat) (a : Num) (r : List Tok),
    a.size ≤ n → a.good d = true → clearN r = true → readN m d n (a.write m d ++ r) = .ok (a, r) := by
  intro n
  induction n with
  | zero => intro a r h; cases a <;> simp [Num.size] at h
  | succ n ih =>
    intro a r hs hg hr
    cases a with
    | lit u k => simp only [Num.write, List.cons_append, readN]; exact readLit_lit _ u k r hr
    | cash c => simp [Num.write, readN]
    | date y mo da => simp [Num.write, readN]
    | name x =>
      simp only [Num.good, Names.ok, Bool.and_eq_true, beq_iff_eq] at hg
      simp [Num.write, readN, hg.1.1]
    | bin o a b =>
      simp only [Num.size] at hs
      simp only [Num.good, Bool.and_eq_true] at hg
      simp only [Num.write, List.cons_append, List.append_assoc, readN, ite_true, List.nil_append]
      rw [ih a _ (by omega) hg.1 (clearN_op m o _)]
      simp only [bind, Except.bind, readOps, op?_op, Option.any_none, Bool.false_eq_true, ite_false]
      rw [ih b _ (by omega) hg.2 (by simp [clearN])]
      cases n with
      | zero => have := a.size_pos; omega
      | succ n =>
        have : op? m (.sym ']' :: r) = none := by cases m <;> simp [op?, opToks, eat]
        simp [readOps, this]
    | frac p q a =>
      simp only [Num.size] at hs
      simp only [Num.good] at hg
      simp only [Num.write, List.cons_append, readN, readLit, ite_true]
      rw [ih a r (by omega) hg hr]; rfl
    | pct p a =>
      simp only [Num.size] at hs
      simp only [Num.good] at hg
      simp only [Num.write, List.cons_append, readN, readLit]
      simp only [show unit? "percent" = some .percent from by decide, show ("percent" = "/") = False from by simp, ite_false, ite_true]
      rw [ih a r (by omega) hg hr]; rfl
    | lesser a b =>
      simp only [Num.size] at hs
      simp only [Num.good, Bool.and_eq_true] at hg
      simp only [Num.write, List.append_assoc, List.cons_append]
      obtain ⟨s, t, h1, h2, _, h3⟩ := readN_kn hd .lesser (a.write m d ++ (.w "and" :: (b.write m d ++ r))) (by simp)
      rw [h1]; simp only [readN, h2, h3]
      rw [ih a _ (by omega) hg.1 (clearN_and _)]
      simp only [bind, Except.bind, expectW_self]
      rw [ih b r (by omega) hg.2 hr]
    | greater a b =>
      simp only [Num.size] at hs
      simp only [Num.good, Bool.and_eq_true] at hg
      simp only [Num.write, List.append_assoc, List.cons_append]
      obtain ⟨s, t, h1, h2, _, h3⟩ := readN_kn hd .greater (a.write m d ++ (.w "and" :: (b.write m d ++ r))) (by simp)
      rw [h1]; simp only [readN, h2, h3]
      rw [ih a _ (by omega) hg.1 (clearN_and _)]
      simp only [bind, Except.bind, expectW_self]
      rw [ih b r (by omega) hg.2 hr]
    | round rd a =>
      simp only [Num.size] at hs
      simp only [Num.good] at hg
      simp only [Num.write, List.append_assoc]
      obtain ⟨s, t, h1, h2, _, h3⟩ := readN_kn hd (roundKN rd) (a.write m d ++ r) (by cases rd <;> simp [roundKN])
      rw [h1]; simp only [readN, h2, h3]
      cases rd <;> simp only [roundKN] <;> rw [ih a r (by omega) hg hr] <;> rfl
    | months a b =>
      simp only [Num.size] at hs
      simp only [Num.good, Bool.and_eq_true] at hg
      simp only [Num.write, List.append_assoc, List.cons_append]
      obtain ⟨s, t, h1, h2, _, h3⟩ := readN_kn hd .months (a.write m d ++ (.w "to" :: (b.write m d ++ r))) (by simp)
      rw [h1]; simp only [readN, h2, h3]
      rw [ih a _ (by omega) hg.1 (clearN_to _)]
      simp only [bind, Except.bind, expectW_self]
      rw [ih b r (by omega) hg.2 hr]
    | count u a =>
      simp only [Num.size] at hs
      simp only [Num.good, Bool.and_eq_true, bne_iff_ne, ne_eq] at hg
      simp only [Num.write, List.append_assoc, List.cons_append]
      obtain ⟨s, t, h1, h2, _, h3⟩ := readN_kn hd .number
        (.w (match unitWord u 2 with | [.w s] => s | _ => "units") :: (.w "in" :: (a.write m d ++ r)))
        (by intro _ r'; cases u <;> simp [unitWord])
      rw [h1]; simp only [readN, h2, h3, bind, Except.bind, expectW_self]
      have : unit? (match unitWord u 2 with | [.w s] => s | _ => "units") = some u := by
        cases u <;> simp_all [unitWord, unit?]
      simp only [this]
      rw [ih a r (by omega) hg.2 hr]

/-! ## Conditions -/

def Cmp.toks : Mode → Cmp → List Tok
  | .code, .lt => [.w "<"]
  | .code, .le => [.w "<="]
  | .code, .eq => [.w "="]
  | .code, .ge => [.w ">="]
  | .code, .gt => [.w ">"]
  | .code, .ne => [.w "!="]
  | .code, .before => [.w "before"]
  | .code, .onBefore => [.w "on_or_before"]
  | .code, .onAfter => [.w "on_or_after"]
  | .code, .after => [.w "after"]
  | .prose, .lt => [.w "is", .w "less", .w "than"]
  | .prose, .le => [.w "is", .w "at", .w "most"]
  | .prose, .eq => [.w "is", .w "equal", .w "to"]
  | .prose, .ge => [.w "is", .w "at", .w "least"]
  | .prose, .gt => [.w "is", .w "more", .w "than"]
  | .prose, .ne => [.w "is", .w "not", .w "equal", .w "to"]
  | .prose, .before => [.w "is", .w "before"]
  | .prose, .onBefore => [.w "is", .w "on", .w "or", .w "before"]
  | .prose, .onAfter => [.w "is", .w "on", .w "or", .w "after"]
  | .prose, .after => [.w "is", .w "after"]

def Cmp.all : List Cmp := [.lt, .le, .eq, .ge, .gt, .ne, .before, .onBefore, .onAfter, .after]

def cmp? (m : Mode) (ts : List Tok) : List Cmp → Option (Cmp × List Tok)
  | [] => none
  | c :: cs => match eat (c.toks m) ts with | some r => some (c, r) | none => cmp? m ts cs

def notToks : Mode → List Tok
  | .code => [.w "not"]
  | .prose => [.w "it", .w "is", .w "not", .w "the", .w "case", .w "that"]

def breachToks : Mode → List Tok
  | .code => [.w "breach", .w "of"]
  | .prose => [.w "there", .w "is", .w "a", .w "breach", .w "of", .w "the", .w "rule", .w "that"]

/-- What opens a list joined by "and" (`true`) or "or" (`false`). -/
def openToks : Mode → Bool → List Tok
  | .code, _ => [.sym '(']
  | .prose, true => [.w "all", .w "of", .w "the", .w "following", .w "are", .w "true", .sym ':']
  | .prose, false => [.w "any", .w "of", .w "the", .w "following", .w "is", .w "true", .sym ':']

def closeToks : Mode → List Tok
  | .code => [.sym ')']
  | .prose => []

def opWord (o : Bool) : String := if o then "and" else "or"

def itemToks (m : Mode) (P : List Nat) (i : Nat) : List Tok :=
  match m with
  | .code => []
  | .prose => [.mark (P ++ [i])]

def sepToks (m : Mode) (o last : Bool) : List Tok :=
  match m with
  | .code => [.w (opWord o)]
  | .prose => if last then [.sym ';', .w (opWord o)] else [.sym ';']

/-- Where a condition stands: at place `P` by itself, or as item `i` and following of the list at `P`. -/
abbrev Place := Option (Bool × Nat)

def lead (m : Mode) (P : List Nat) : Place → List Tok
  | none => []
  | some (o, i) => sepToks m o true ++ itemToks m P i

def Place.path (P : List Nat) : Place → List Nat
  | none => P
  | some (_, i) => P ++ [i]

def Cond.write (m : Mode) (d : Names) : Cond → List Nat → Place → List Tok
  | .name x, P, t => lead m P t ++ [.w (d.word x)]
  | .cmp c a b, P, t => lead m P t ++ (a.write m d ++ (c.toks m ++ b.write m d))
  | .opt x o pos, P, t => lead m P t ++ (.w (d.word x) :: .w "is" :: ((if pos then [] else [.w "not"]) ++ [.str o]))
  | .breach x, P, t => lead m P t ++ (breachToks m ++ [.w (d.word x)])
  | .not c, P, t =>
    lead m P t ++
      (match c with
      | .name x => match d.neg x with | some s => [.w s] | none => notToks m ++ [.w (d.word x)]
      | c => notToks m ++ c.write m d (t.path P) none)
  | .and a b, P, t =>
    match t with
    | some (true, i) => sepToks m true false ++ (itemToks m P i ++ (a.write m d (P ++ [i]) none ++ b.write m d P (some (true, i + 1))))
    | t => lead m P t ++ (openToks m true ++ (itemToks m (t.path P) 1 ++ (a.write m d (t.path P ++ [1]) none ++
        (b.write m d (t.path P) (some (true, 2)) ++ closeToks m))))
  | .or a b, P, t =>
    match t with
    | some (false, i) => sepToks m false false ++ (itemToks m P i ++ (a.write m d (P ++ [i]) none ++ b.write m d P (some (false, i + 1))))
    | t => lead m P t ++ (openToks m false ++ (itemToks m (t.path P) 1 ++ (a.write m d (t.path P ++ [1]) none ++
        (b.write m d (t.path P) (some (false, 2)) ++ closeToks m))))

/-- The next item of the list with item numbers of length `k`, if the list goes on. -/
def nextItem (m : Mode) (o : Bool) (k : Nat) (ts : List Tok) : Option (List Tok) :=
  match m, ts with
  | .code, .w s :: r => if s = opWord o then some r else none
  | .prose, .sym c :: .mark p :: r => if c = ';' ∧ p.length = k then some r else none
  | .prose, .sym c :: .w s :: .mark p :: r => if c = ';' ∧ (s = "and" ∨ s = "or") ∧ p.length = k then some r else none
  | _, _ => none

def join (o : Bool) (a b : Cond) : Cond := if o then .and a b else .or a b

def readTail (m : Mode) (rec : List Tok → Res(Cond)) (o : Bool) (k : Nat) : Nat → Cond → List Tok → Res(Cond)
  | 0, _, ts => fail "too long" ts
  | n + 1, a, ts =>
    match nextItem m o k ts with
    | none =>
      if m = .code ∧ (nextItem m (!o) k ts).isSome then
        fail "`and` is mixed with `or`: put brackets around one of them, like `(a and b) or c`" ts
      else .ok (a, ts)
    | some r => do
      let (b, r) ← rec r
      let (c, r) ← readTail m rec o k n b r
      .ok (join o a c, r)

/-- The rest of a list, if there is one, in code. -/
def readRest (m : Mode) (rec : List Tok → Res(Cond)) (k n : Nat) (a : Cond) (ts : List Tok) : Res(Cond) :=
  match nextItem m true k ts with
  | some _ => readTail m rec true k n a ts
  | none => match nextItem m false k ts with
    | some _ => readTail m rec false k n a ts
    | none => .ok (a, ts)

/-- A comparison, a choice, or a yes/no name. -/
def readAtom (m : Mode) (d : Names) (n : Nat) (ts : List Tok) : Res(Cond) := do
  let (a, r) ← readN m d n ts
  let (a, r) ← readOps m (readN m d n) (n + 1) none a r
  match cmp? m r Cmp.all with
  | some (c, r) =>
    let (b, r) ← readN m d n r
    let (b, r) ← readOps m (readN m d n) (n + 1) none b r
    .ok (.cmp c a b, r)
  | none =>
    match a, r with
    | .name x, .w s :: .str o :: r' => if s = "is" then .ok (.opt x o true, r') else .ok (.name x, r)
    | .name x, .w s :: .w s' :: .str o :: r' => if s = "is" ∧ s' = "not" then .ok (.opt x o false, r') else .ok (.name x, r)
    | .name x, _ => .ok (.name x, r)
    | _, _ => fail "expected a comparison such as `>= 5`" r

def readC (m : Mode) (d : Names) : Nat → Nat → List Tok → Res(Cond)
  | 0, _, ts => fail "too deeply nested" ts
  | n + 1, k, ts =>
    let list (o : Bool) (r : List Tok) : Res(Cond) := do
      let r ← match r with
        | .mark p :: r' => if p.length = k + 1 then .ok r' else fail "this item number does not fit here" r
        | _ => fail "expected an item number such as (1)" r
      let (a, r) ← readC m d n (k + 1) r
      match nextItem m o (k + 1) r with
      | none => fail "a list needs at least two items" r
      | some _ => readTail m (readC m d n (k + 1)) o (k + 1) (n + 1) a r
    match ts with
    | .sym c :: r =>
      if c = '(' then do
        let (a, r) ← readC m d n (k + 1) r
        let (a, r) ← readRest m (readC m d n (k + 1)) (k + 1) (n + 1) a r
        match expectS ')' r with
        | .ok r => .ok (a, r)
        | .error e => .error { e with msg := "expected `)`. For arithmetic use square brackets: `[a + b] >= c`" }
      else readAtom m d n ts
    | .w s :: r =>
      match d.readNeg s with
      | some x => .ok (.not (.name x), r)
      | none =>
        match d.read s with
        | some _ => readAtom m d n ts
        | none =>
          match eat (notToks m) ts with
          | some r => do let (c, r) ← readC m d n k r; .ok (.not c, r)
          | none =>
            match eat (breachToks m) ts with
            | some r =>
              match r with
              | .w s :: r' => match d.read s with
                | some x => .ok (.breach x, r')
                | none => fail s!"`{s}` is not the name of a duty" r
              | _ => fail "expected the name of a duty" r
            | none =>
              match eat (openToks .prose true) ts with
              | some r => list true r
              | none =>
                match eat (openToks .prose false) ts with
                | some r => list false r
                | none => readAtom m d n ts
    | _ => readAtom m d n ts

/-- A whole condition. In code the outermost list needs no brackets. -/
def readTop (m : Mode) (d : Names) (n : Nat) (ts : List Tok) : Res(Cond) :=
  match m with
  | .prose => readC m d n 0 ts
  | .code => do
    let (a, r) ← readC m d n 1 ts
    readRest m (readC m d n 1) 1 (n + 1) a r

def Cond.writeTop (m : Mode) (d : Names) (c : Cond) : List Tok :=
  match m, c with
  | .code, .and a b => a.write m d [1] none ++ b.write m d [] (some (true, 2))
  | .code, .or a b => a.write m d [1] none ++ b.write m d [] (some (false, 2))
  | .code, c => c.write m d [1] none
  | .prose, c => c.write m d [] none

/-! ## Conditions survive being written and read -/

def Cond.size : Cond → Nat
  | .name _ | .opt _ _ _ | .breach _ => 2
  | .cmp _ a b => a.size + b.size
  | .not c => c.size + 1
  | .and a b | .or a b => a.size + b.size + 1

def Cond.good (d : Names) : Cond → Bool
  | .name x | .opt x _ _ | .breach x => d.ok x
  | .cmp _ a b => a.good d && b.good d
  | .not c => c.good d
  | .and a b | .or a b => a.good d && b.good d

/-- What follows a condition: a mark of punctuation, or "and" or "or". -/
def calm : List Tok → Bool
  | .sym _ :: _ => true
  | .w s :: _ => s == "and" || s == "or"
  | _ => false

/-- In prose, no item of a deeper list follows. -/
def Quiet (m : Mode) (k : Nat) (r : List Tok) : Prop := m = .prose → ∀ o j, k < j → nextItem .prose o j r = none

/-- The list ends here. -/
def Closed (m : Mode) (k : Nat) (r : List Tok) : Prop := Quiet m k r ∧ (m = .code → ∀ o j, nextItem .code o j r = none)

theorem Cond.size_pos (c : Cond) : 0 < c.size := by
  cases c <;> simp [Cond.size]
  next a b => have := a.size_pos; omega

theorem calm_clearN {r} (h : calm r = true) : clearN r = true := by
  unfold calm at h
  split at h
  · rfl
  · simp only [Bool.or_eq_true, beq_iff_eq] at h; rcases h with rfl | rfl <;> simp [clearN, unit?]
  · simp at h

theorem calm_op {r} (m : Mode) (h : calm r = true) : op? m r = none := by
  unfold calm at h
  split at h
  · cases m <;> simp [op?, opToks, eat]
  · simp only [Bool.or_eq_true, beq_iff_eq] at h; rcases h with rfl | rfl <;> cases m <;> simp [op?, opToks, eat]
  · simp at h

theorem calm_cmp {r} (m : Mode) (h : calm r = true) : cmp? m r Cmp.all = none := by
  unfold calm at h
  split at h
  · cases m <;> simp [cmp?, Cmp.all, Cmp.toks, eat]
  · simp only [Bool.or_eq_true, beq_iff_eq] at h
    rcases h with rfl | rfl <;> cases m <;> simp [cmp?, Cmp.all, Cmp.toks, eat]
  · simp at h

theorem cmp?_cmp (m : Mode) (c : Cmp) (r : List Tok) : cmp? m (c.toks m ++ r) Cmp.all = some (c, r) := by
  cases m <;> cases c <;> simp [cmp?, Cmp.all, Cmp.toks, eat]

theorem clearN_cmp (m : Mode) (c : Cmp) (r : List Tok) : clearN (c.toks m ++ r) = true := by
  cases m <;> cases c <;> simp [Cmp.toks, clearN, unit?]

theorem op?_cmp (m : Mode) (c : Cmp) (r : List Tok) : op? m (c.toks m ++ r) = none := by
  cases m <;> cases c <;> simp [Cmp.toks, op?, opToks, eat]

theorem nextItem_sep (m : Mode) (o last : Bool) (P : List Nat) (i : Nat) (X : List Tok) :
    nextItem m o (P.length + 1) (sepToks m o last ++ (itemToks m P i ++ X)) = some X := by
  cases m
  · simp [sepToks, itemToks, nextItem]
  · cases last <;> cases o <;> simp [sepToks, itemToks, nextItem, opWord]

theorem sep_calm (m : Mode) (o last : Bool) (Y : List Tok) : calm (sepToks m o last ++ Y) = true := by
  cases m <;> cases last <;> cases o <;> simp [sepToks, calm, opWord]

theorem sep_quiet (m : Mode) (o last : Bool) (P : List Nat) (i : Nat) (X : List Tok) :
    Quiet m (P.length + 1) (sepToks m o last ++ (itemToks m P i ++ X)) := by
  rintro rfl o' j hj
  cases last <;> simp [sepToks, itemToks, nextItem] <;> omega

/-- What stands in a list begins with the separator and the item number. -/
theorem Cond.write_item (m : Mode) (d : Names) (b : Cond) (P : List Nat) (o : Bool) (i : Nat) :
    ∃ last X, b.write m d P (some (o, i)) = sepToks m o last ++ (itemToks m P i ++ X) := by
  cases b with
  | and a b => cases o <;> simp only [Cond.write, lead, List.append_assoc] <;> exact ⟨_, _, rfl⟩
  | or a b => cases o <;> simp only [Cond.write, lead, List.append_assoc] <;> exact ⟨_, _, rfl⟩
  | not c => cases c <;> simp only [Cond.write, lead, List.append_assoc] <;> exact ⟨_, _, rfl⟩
  | _ => simp only [Cond.write, lead, List.append_assoc]; exact ⟨_, _, rfl⟩

/-- An item that is not a longer part of the same list is the separator, the number and the condition by itself. -/
theorem Cond.write_last (m : Mode) (d : Names) (b : Cond) (P : List Nat) (o : Bool) (i : Nat)
    (h : ∀ x y, b ≠ join o x y) :
    b.write m d P (some (o, i)) = sepToks m o true ++ (itemToks m P i ++ b.write m d (P ++ [i]) none) := by
  cases b with
  | and a b => cases o
               · simp [Cond.write, lead, Place.path, List.append_assoc]
               · exact absurd rfl (h a b)
  | or a b => cases o
              · exact absurd rfl (h a b)
              · simp [Cond.write, lead, Place.path, List.append_assoc]
  | not c => cases c <;> simp [Cond.write, lead, Place.path, List.append_assoc]
  | _ => simp [Cond.write, lead, List.append_assoc]

theorem Cond.write_more (m : Mode) (d : Names) (x y : Cond) (P : List Nat) (o : Bool) (i : Nat) :
    (join o x y).write m d P (some (o, i)) =
      sepToks m o false ++ (itemToks m P i ++ (x.write m d (P ++ [i]) none ++ y.write m d P (some (o, i + 1)))) := by
  cases o <;> simp [join, Cond.write]

/-- The induction hypothesis for conditions up to size `n`. -/
def ReadsUpTo (m : Mode) (d : Names) (n : Nat) : Prop := ∀ (c : Cond) (P : List Nat) (r : List Tok),
  c.size ≤ n → c.good d = true → calm r = true → Quiet m P.length r →
    readC m d n P.length (c.write m d P none ++ r) = .ok (c, r)

theorem nextItem_closed {m k r} (hc : Closed m k r) (o : Bool) : nextItem m o (k + 1) r = none := by
  cases m
  · exact hc.2 rfl o _
  · exact hc.1 rfl o _ (by omega)

theorem readTail_write {m d n} (H : ReadsUpTo m d n) (o : Bool) (P : List Nat) (r : List Tok) (hr : calm r = true)
    (hc : Closed m P.length r) : ∀ (n' : Nat) (b a : Cond) (i : Nat), b.size ≤ n → b.size < n' → b.good d = true →
    readTail m (readC m d n (P.length + 1)) o (P.length + 1) n' a (b.write m d P (some (o, i)) ++ r) = .ok (join o a b, r) := by
  intro n'
  induction n' with
  | zero => intro b a i _ h; omega
  | succ n' ih =>
    intro b a i hs hs' hg
    have hstop : ∀ n'' b, 0 < n'' → readTail m (readC m d n (P.length + 1)) o (P.length + 1) n'' b r = .ok (b, r) := by
      intro n'' b h0
      cases n'' with
      | zero => omega
      | succ n'' => simp [readTail, nextItem_closed hc]
    by_cases hj : ∃ x y, b = join o x y
    · obtain ⟨x, y, rfl⟩ := hj
      have hsz : (join o x y).size = x.size + y.size + 1 := by cases o <;> rfl
      have hgd : (join o x y).good d = (x.good d && y.good d) := by cases o <;> rfl
      rw [hsz] at hs hs'
      rw [hgd, Bool.and_eq_true] at hg
      rw [Cond.write_more]
      simp only [List.append_assoc, readTail, nextItem_sep]
      obtain ⟨last, X, hX⟩ := y.write_item m d P o (i + 1)
      have h1 := H x (P ++ [i]) (y.write m d P (some (o, i + 1)) ++ r) (by omega) hg.1
        (by rw [hX, List.append_assoc]; exact sep_calm ..)
        (by rw [hX]; simp only [List.append_assoc, List.length_append, List.length_cons, List.length_nil]; exact sep_quiet m o last P (i + 1) (X ++ r))
      simp only [List.length_append, List.length_cons, List.length_nil] at h1
      rw [h1]
      simp only [bind, Except.bind]
      rw [ih y x (i + 1) (by omega) (by omega) hg.2]
    · have hj' : ∀ x y, b ≠ join o x y := fun x y e => hj ⟨x, y, e⟩
      rw [Cond.write_last m d b P o i hj']
      simp only [List.append_assoc, readTail, nextItem_sep]
      have h1 := H b (P ++ [i]) r hs hg hr (by
        intro hm o' j hj; simp only [List.length_append, List.length_cons, List.length_nil] at hj
        exact hc.1 hm o' j (by omega))
      simp only [List.length_append, List.length_cons, List.length_nil] at h1
      rw [h1]
      have := b.size_pos
      simp only [bind, Except.bind]
      rw [hstop n' b (by omega)]

theorem readAtom_cmp {m d} (hd : d.fits m = true) (n : Nat) (c : Cmp) (a b : Num) (r : List Tok)
    (hs : a.size + b.size ≤ n + 1) (hg : a.good d = true ∧ b.good d = true) (hr : calm r = true) :
    readAtom m d n (a.write m d ++ (c.toks m ++ (b.write m d ++ r))) = .ok (.cmp c a b, r) := by
  have h1 := a.size_pos; have h2 := b.size_pos
  simp only [readAtom]
  rw [Num.read_write hd n a _ (by omega) hg.1 (clearN_cmp m c _)]
  simp only [bind, Except.bind, readOps, op?_cmp, cmp?_cmp]
  rw [Num.read_write hd n b r (by omega) hg.2 (calm_clearN hr)]
  simp only [calm_op m hr]

theorem kn_not (m : Mode) (k : KN) (r : List Tok) : eat (notToks m) (k.toks m ++ r) = none ∧
    eat (breachToks m) (k.toks m ++ r) = none ∧ eat (openToks .prose true) (k.toks m ++ r) = none ∧
    eat (openToks .prose false) (k.toks m ++ r) = none := by
  cases m <;> cases k <;> simp [notToks, breachToks, openToks, KN.toks, eat]

theorem readC_atom {m d} (hd : d.fits m = true) (n k : Nat) (a : Num) (X : List Tok) (hg : a.good d = true) :
    readC m d (n + 1) k (a.write m d ++ X) = readAtom m d n (a.write m d ++ X) := by
  have hk : ∀ (kn : KN) (Y : List Tok), readC m d (n + 1) k (kn.toks m ++ Y) = readAtom m d n (kn.toks m ++ Y) := by
    intro kn Y
    obtain ⟨s, t, h1, h2⟩ := kn_head m kn
    have h3 := kn_not m kn Y
    have h4 := d.fits_read hd h2
    rw [h1] at h3 ⊢
    simp only [List.cons_append] at h3 ⊢
    simp only [readC, h4.1, h4.2, h3.1, h3.2.1, h3.2.2.1, h3.2.2.2]
  cases a with
  | lit u k => simp [Num.write, readC]
  | cash c => simp [Num.write, readC]
  | date y mo da => simp [Num.write, readC]
  | name x =>
    simp only [Num.good, Names.ok, Bool.and_eq_true, beq_iff_eq, Option.isNone_iff_eq_none] at hg
    simp [Num.write, readC, hg.1.1, hg.1.2]
  | bin o a b => simp [Num.write, readC]
  | frac p q a => simp [Num.write, readC]
  | pct p a => simp [Num.write, readC]
  | lesser a b => simp only [Num.write, List.append_assoc]; exact hk _ _
  | greater a b => simp only [Num.write, List.append_assoc]; exact hk _ _
  | round r a => simp only [Num.write, List.append_assoc]; exact hk _ _
  | months a b => simp only [Num.write, List.append_assoc]; exact hk _ _
  | count u a => simp only [Num.write, List.append_assoc]; exact hk _ _

theorem Names.ok_word {d : Names} {x : String} (h : d.ok x = true) :
    d.read (d.word x) = some x ∧ d.readNeg (d.word x) = none ∧ ∀ s, d.neg x = some s → d.readNeg s = some x := by
  simp only [Names.ok, Bool.and_eq_true, beq_iff_eq, Option.isNone_iff_eq_none] at h
  refine ⟨h.1.1, h.1.2, fun s hs => ?_⟩
  have := h.2
  rw [hs] at this
  simpa using this

theorem readC_list {m d n} (hd : d.fits m = true) (H : ReadsUpTo m d n) (o : Bool) (a b : Cond) (P : List Nat) (r : List Tok)
    (hs : a.size + b.size ≤ n) (hg : a.good d = true ∧ b.good d = true) (hr : calm r = true) (hq : Quiet m P.length r) :
    readC m d (n + 1) P.length (openToks m o ++ (itemToks m P 1 ++ (a.write m d (P ++ [1]) none ++
      (b.write m d P (some (o, 2)) ++ (closeToks m ++ r))))) = .ok (join o a b, r) := by
  have h1 := a.size_pos; have h2 := b.size_pos
  obtain ⟨last, X, hX⟩ := b.write_item m d P o 2
  have hc : Closed m P.length (closeToks m ++ r) := by
    refine ⟨?_, ?_⟩
    · rintro rfl; simpa [closeToks] using hq rfl
    · rintro rfl o' j; simp [closeToks, nextItem]
  have hr' : calm (closeToks m ++ r) = true := by cases m <;> simp [closeToks, calm]; exact hr
  have ha := H a (P ++ [1]) (b.write m d P (some (o, 2)) ++ (closeToks m ++ r)) (by omega) hg.1
    (by rw [hX, List.append_assoc]; exact sep_calm ..)
    (by rw [hX]; simp only [List.append_assoc, List.length_append, List.length_cons, List.length_nil]; exact sep_quiet m o last P 2 (X ++ (closeToks m ++ r)))
  simp only [List.length_append, List.length_cons, List.length_nil] at ha
  have ht := readTail_write H o P _ hr' hc (n + 1) b a 2 (by omega) (by omega) hg.2
  have hn : nextItem m o (P.length + 1) (b.write m d P (some (o, 2)) ++ (closeToks m ++ r)) = some (X ++ (closeToks m ++ r)) := by
    rw [hX]; simp only [List.append_assoc]; exact nextItem_sep ..
  cases m with
  | code =>
    simp only [openToks, itemToks, List.cons_append, List.nil_append, readC, ite_true]
    simp only [Nat.zero_add] at ha
    rw [ha]
    simp only [bind, Except.bind, readRest]
    cases o with
    | true => simp only [hn, ht]; simp [closeToks]
    | false =>
      have hn' : nextItem .code true (P.length + 1) (b.write .code d P (some (false, 2)) ++ (closeToks .code ++ r)) = none := by
        rw [hX]; simp [sepToks, nextItem, opWord]
      simp only [hn', hn, ht]; simp [closeToks]
  | prose =>
    have hall := d.fits_read hd (s := "all") (by simp [reserved])
    have hany := d.fits_read hd (s := "any") (by simp [reserved])
    simp only [Nat.zero_add] at ha
    cases o with
    | true =>
      simp only [openToks, itemToks, List.cons_append, List.nil_append, readC, hall.1, hall.2]
      simp only [eat, notToks, breachToks]
      simp only [bind, Except.bind, List.length_append, List.length_cons, List.length_nil, Nat.zero_add, ite_true, ha, hn, ht]
      simp [closeToks]
    | false =>
      simp only [openToks, itemToks, List.cons_append, List.nil_append, readC, hany.1, hany.2]
      simp only [eat, notToks, breachToks]
      simp only [bind, Except.bind, List.length_append, List.length_cons, List.length_nil, Nat.zero_add, ite_true, ha, hn, ht]
      simp [closeToks]

/-- **Conditions survive being written and read**, in code and in prose. -/
theorem Cond.read_write {m : Mode} {d : Names} (hd : d.fits m = true) : ∀ n, ReadsUpTo m d n := by
  intro n
  induction n with
  | zero => intro c P r h; have := c.size_pos; omega
  | succ n ih =>
    intro c P r hs hg hr hq
    cases c with
    | name x =>
      have hx := Names.ok_word hg
      simp only [Cond.size] at hs
      obtain ⟨n, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
      simp only [Cond.write, lead, List.nil_append, List.cons_append, readC, hx.1, hx.2.1]
      simp only [readAtom, readN, hx.1, bind, Except.bind, readOps, calm_op m hr, calm_cmp m hr]
      cases r with
      | nil => simp [calm] at hr
      | cons t r =>
        cases t with
        | sym c => rfl
        | w s =>
          simp only [calm, Bool.or_eq_true, beq_iff_eq] at hr
          rcases hr with rfl | rfl <;> split <;>
            first | (simp_all; done) | (simp_all; rename_i h; rw [← h.1]; simp)
        | _ => simp [calm] at hr
    | cmp c a b =>
      simp only [Cond.size] at hs
      simp only [Cond.good, Bool.and_eq_true] at hg
      simp only [Cond.write, lead, List.nil_append, List.append_assoc]
      rw [readC_atom hd n _ a _ hg.1]
      exact readAtom_cmp hd n c a b r hs hg hr
    | opt x o pos =>
      have hx := Names.ok_word hg
      simp only [Cond.size] at hs
      obtain ⟨n, rfl⟩ : ∃ k, n = k + 1 := ⟨n - 1, by omega⟩
      simp only [Cond.write, lead, List.nil_append, List.cons_append, List.append_assoc, readC, hx.1, hx.2.1]
      cases pos <;> cases m <;>
        simp [readAtom, readN, hx.1, bind, Except.bind, readOps, op?, opToks, eat, cmp?, Cmp.all, Cmp.toks]
    | breach x =>
      have hx := Names.ok_word hg
      cases m with
      | code =>
        have h := d.fits_read hd (s := "breach") (by simp [reserved])
        simp [Cond.write, lead, breachToks, readC, h.1, h.2, hx.1, eat, notToks]
      | prose =>
        have h := d.fits_read hd (s := "there") (by simp [reserved])
        simp [Cond.write, lead, breachToks, readC, h.1, h.2, hx.1, eat, notToks]
    | not c =>
      simp only [Cond.size] at hs
      simp only [Cond.good] at hg
      have key : ∀ X, readC m d n P.length (X ++ r) = .ok (c, r) →
          readC m d (n + 1) P.length (notToks m ++ (X ++ r)) = .ok (.not c, r) := by
        intro X hX
        cases m with
        | code =>
          have h := d.fits_read hd (s := "not") (by simp [reserved])
          simp only [notToks, List.cons_append, List.nil_append, readC, h.1, h.2]
          simp [eat, hX, bind, Except.bind]
        | prose =>
          have h := d.fits_read hd (s := "it") (by simp [reserved])
          simp only [notToks, List.cons_append, List.nil_append, readC, h.1, h.2]
          simp [eat, hX, bind, Except.bind]
      have hc := ih c P r (by omega) hg hr hq
      cases c with
      | name x =>
        have hx := Names.ok_word (d := d) (x := x) hg
        simp only [Cond.write, lead, List.nil_append]
        cases hn : d.neg x with
        | some s => simp [readC, hx.2.2 s hn]
        | none =>
          simp only [Cond.write, lead, List.nil_append] at hc
          simpa only [List.append_assoc] using key [.w (d.word x)] hc
      | _ =>
        rw [show ∀ c', (∀ x, c' ≠ .name x) → (Cond.not c').write m d P none = notToks m ++ c'.write m d P none from by
          intro c' hc'; cases c' <;> first | exact absurd rfl (hc' _) | simp [Cond.write, lead, Place.path] ] <;>
          first | (rw [List.append_assoc]; exact key _ hc) | simp
    | and a b =>
      simp only [Cond.size] at hs
      simp only [Cond.good, Bool.and_eq_true] at hg
      simp only [Cond.write, lead, Place.path, List.nil_append, List.append_assoc]
      exact readC_list hd ih true a b P r (by omega) hg hr hq
    | or a b =>
      simp only [Cond.size] at hs
      simp only [Cond.good, Bool.and_eq_true] at hg
      simp only [Cond.write, lead, Place.path, List.nil_append, List.append_assoc]
      exact readC_list hd ih false a b P r (by omega) hg hr hq

theorem Cond.read_writeTop {m : Mode} {d : Names} (hd : d.fits m = true) (n : Nat) (c : Cond) (s : Char) (r : List Tok)
    (hsz : c.size ≤ n) (hg : c.good d = true) (hs : s ≠ ';') :
    readTop m d n (c.writeTop m d ++ .sym s :: r) = .ok (c, .sym s :: r) := by
  have hq : ∀ k, Quiet m k (.sym s :: r) := by
    rintro k rfl o j _
    unfold nextItem; split <;> simp_all
  have hcl : ∀ k, Closed m k (.sym s :: r) := fun k => ⟨hq k, by rintro rfl o j; rfl⟩
  have H := Cond.read_write hd n
  cases m with
  | prose =>
    simp only [readTop, Cond.writeTop]
    exact H c [] _ hsz hg rfl (hq _)
  | code =>
    have two : ∀ (o : Bool) (a b : Cond), (join o a b).size ≤ n → (join o a b).good d = true →
        readTop .code d n ((a.write .code d [1] none ++ b.write .code d [] (some (o, 2))) ++ .sym s :: r) =
          .ok (join o a b, .sym s :: r) := by
      intro o a b hsz hg
      have hsz' : a.size + b.size + 1 ≤ n := by cases o <;> exact hsz
      have hg' : a.good d = true ∧ b.good d = true := by cases o <;> simpa [join, Cond.good] using hg
      obtain ⟨last, X, hX⟩ := b.write_item .code d [] o 2
      have ha := H a [1] (b.write .code d [] (some (o, 2)) ++ .sym s :: r) (by omega) hg'.1
        (by rw [hX, List.append_assoc]; exact sep_calm ..) (by intro h; simp at h)
      have ht := readTail_write H o [] (.sym s :: r) rfl (hcl _) (n + 1) b a 2 (by omega) (by omega) hg'.2
      have hn : nextItem .code o 1 (b.write .code d [] (some (o, 2)) ++ .sym s :: r) = some (X ++ .sym s :: r) := by
        rw [hX]; simp only [List.append_assoc]; exact nextItem_sep .code o last [] 2 _
      simp only [readTop, List.append_assoc]
      simp only [List.length_cons, List.length_nil, Nat.zero_add] at ha ht
      rw [ha]
      simp only [bind, Except.bind, readRest]
      cases o with
      | true => simp only [hn, ht]
      | false =>
        have hn' : nextItem .code true 1 (b.write .code d [] (some (false, 2)) ++ .sym s :: r) = none := by
          rw [hX]; simp [sepToks, nextItem, opWord]
        simp only [hn', hn, ht]
    have one : (∀ o a b, c ≠ join o a b) → readTop .code d n (c.write .code d [1] none ++ .sym s :: r) = .ok (c, .sym s :: r) := by
      intro _
      have := H c [1] (.sym s :: r) hsz hg rfl (hq _)
      simp only [readTop]
      simp only [List.length_cons, List.length_nil, Nat.zero_add] at this
      rw [this]; rfl
    cases c with
    | and a b => exact two true a b hsz hg
    | or a b => exact two false a b hsz hg
    | _ => exact one (by intro o a b; cases o <;> simp [join])

end Eagle.Lang

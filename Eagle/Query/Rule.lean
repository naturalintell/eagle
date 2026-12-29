import Eagle.Query.Check
import Eagle.Query.Table
import Eagle.Core.Plain

/-!
# Testing somebody's own rule against the law, in every case

A company has a rule of its own: a formula in its payroll, a limit in a form, a sentence in a handbook. The question is not what
the law says of one person but whether the rule keeps to the law for everybody it can ever meet. This file reads the rule from formulas, as
in `Table`, writes it as clauses of a small law beside the real one, and lets the solver look for a case that breaks the statement. Either there is
one, and it is shown, or there is a proof that there is none. With `most`, the worst case is found in the same way: a case that reaches it, and a
proof that none goes beyond.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean Json

/-- A formula that has been read: a number without a unit, an amount with its kind and the denominator of its fraction, a condition, or a word. -/
inductive RVal where
  | raw (q : Rat)
  | amount (ty : Ty) (e : Num) (den : Nat)
  | cond (c : Cond)
  | choice (name : String) (opts : List String)
  | word (s : String)
deriving Inhabited

structure RState where
  /-- the clauses so far, the newest first -/
  items : List Item := []
  /-- what each name stands for -/
  own : List (String × RVal) := []
  k : Nat := 0

abbrev RM := StateT RState (Except String)

def ruleSource : String := "own_rule_text"

def oneRule (n : Nat) (v : Val) (c : Option Cond) : Rule := ⟨s!"rule {n}", ruleSource, "", none, none, [], v, c⟩

def RM.fresh : RM Nat := modifyGet fun s => (s.k + 1, { s with k := s.k + 1 })
def RM.put (i : Item) : RM Unit := modify fun s => { s with items := i :: s.items }

/-- How many of the smallest steps of its kind one unit has: 60 for hours, 100 for money. -/
def Ty.steps : Ty → Nat
  | .unit u => u.dim.2
  | .money => 100
  | _ => 1

/-- A plain number as an amount of a kind: 8 as eight hours, 30 as $30. -/
def rawAs (ty : Ty) (q : Rat) : Except String (Num × Nat) := do
  let one := fun (n : Nat) => match ty with
    | .money => pure (Num.cash (100 * n))
    | .unit u => pure (Num.lit u n)
    | _ => throw s!"{q} is not a date or an option"
  let part := (one 1).map fun e => Num.frac q.num.natAbs q.den e
  let pos ← if q.den = 1 then one q.num.natAbs else match ty with
    | .money => if (q * 100).den = 1 then pure (Num.cash (q * 100).num.natAbs) else part
    | _ => part
  let den := (q * (Ty.steps ty : Int)).den
  if q < 0 then return (.bin .sub (← one 0) pos, den) else return (pos, den)

def RVal.kind : RVal → String
  | .raw _ => "a number" | .amount .. => "an amount" | .cond _ => "a yes or no" | .choice .. => "a choice" | .word s => s!"the word {s}"

def Ty.word : Ty → String
  | .money => "money" | .date => "a date" | .unit u => (match u.dim.1 with | .minutes => "hours or minutes" | .count => "a plain number" | .percent => "a percentage" | .months => "months or years" | _ => "days or weeks")
  | _ => "a choice"

def alike : Ty → Ty → Bool
  | .unit u, .unit v => u.dim.1 == v.dim.1
  | a, b => a == b

/-- Which calendar period a day lies in, counted on. -/
def periodOf (w : String) : Option (Int → Int) :=
  let ym := fun (f : Int → Int → Int) (d : Int) => let (y, m, _) := civil d; f y m
  let w := lower w
  if w.startsWith "week" then some fun d => (d + 3) / 7 else if w.startsWith "month" then some (ym fun y m => y * 12 + m) else if w.startsWith "quarter" then some (ym fun y m => y * 4 + (m - 1) / 3)
  else if w.startsWith "year" then some (ym fun y _ => y) else none

/-- How long a stretch is: `90`, `"90 days"`, `"12 months"`; and whether it is counted in months. -/
def stretch : RVal → Except String (Rat × Bool)
  | .raw q => .ok (q, false)
  | .word w =>
    let bad := .error s!"periods: “{w}” is not understood; write a number of days, or \"12 months\""
    match w.splitOn " " with
    | [a, u] => match a.toNat? with
      | none => bad
      | some n =>
        let is := fun (x : String) => (lower u).startsWith x
        if is "day" then .ok (n, false) else if is "week" then .ok ((7 * n : Nat), false) else if is "month" then .ok (n, true) else if is "year" then .ok ((12 * n : Nat), true) else bad
    | _ => bad
  | x => .error s!"periods: the second is a number of days, or \"12 months\", not {x.kind}"

/-- The most calendar periods that a stretch of so many days, or months, can touch, wherever it begins: 90 days can touch 4 months. -/
def touched (k : Int → Int) (n : Int) (months : Bool) : Nat :=
  (List.range 1461).foldl (init := 0) fun m (i : Nat) =>
    let a := dayNumber 2024 1 1 + (i : Int)
    let z := (if months then plusMonths a n else a + n) - 1
    max m (k z - k a + 1).toNat

/-- Two values as amounts of one kind. -/
def same (a b : RVal) : Except String (Ty × (Num × Nat) × (Num × Nat)) := match a, b with
  | .amount t x dx, .amount u y dy => if alike t u then return (t, (x, dx), (y, dy)) else
    throw s!"{Ty.word t} and {Ty.word u} do not go together{if t == .money || u == .money then "; write a rate or an amount of money with $: $30 * week_hours is money, 30 * week_hours is hours" else ""}"
  | .amount t x dx, .raw q => return (t, (x, dx), ← rawAs t q)
  | .raw q, .amount t y dy => return (t, ← rawAs t q, (y, dy))
  | .raw p, .raw q => return (.unit .count, ← rawAs (.unit .count) p, ← rawAs (.unit .count) q)
  | a, b => throw s!"{a.kind} and {b.kind} do not go together"

def RVal.asCond : RVal → Except String Cond
  | .cond c => return c
  | .raw q => if q == 0 || q == 1 then return .cmp .eq (.lit .count 0) (.lit .count (if q == 1 then 0 else 1)) else throw s!"{q} stands where a condition is needed"
  | .word w => if ["yes", "true"].contains (lower w) then return .cmp .eq (.lit .count 0) (.lit .count 0) else if ["no", "false"].contains (lower w) then return .cmp .eq (.lit .count 0) (.lit .count 1) else throw s!"{w} is not a condition"
  | v => throw s!"{v.kind} stands where a condition is needed"

/-- Give an amount a name of its own. What may end between two whole steps is held as a whole multiple, so that nothing is rounded on the way. -/
def nameIt (name phrase : String) (ty : Ty) (alts : List (Num × Nat × Option Cond)) : RM RVal := do
  let m := alts.foldl (fun m a => Nat.lcm m a.2.1) 1
  if m > 1 && ty == .date then throw s!"{phrase}: a date has to come out as a whole day"
  if m > 1000000 then throw s!"{phrase}: the fractions are too fine; use simpler numbers"
  let n ← RM.fresh
  let up := fun (e : Num) => if m = 1 then e else Num.frac m 1 e
  let rules := alts.filterMap fun (e, _, c) => c.map fun c => oneRule n (.num (up e)) (some c)
  let last := alts.findSome? fun (e, _, c) => if c.isNone then some (Val.num (up e)) else none
  let nm := if m = 1 then name else name ++ "_parts"
  RM.put (.define ⟨nm, phrase, none⟩ ty (if rules.isEmpty then last.toList.map fun v => oneRule n v none else rules) (if rules.isEmpty then none else last))
  return .amount ty (if m = 1 then .name nm else .frac 1 m (.name nm)) m

/-- Money that may end within a cent, against an amount in whole cents: it counts as rounded, as the law's own amounts are. No rounding has to be
worked out for that, since `round x ≥ w` is the same as `2 x ≥ 2 w - 1`, and so on. -/
def roundedCmp (c : Cmp) (e w : Num) : Cond :=
  let two := fun (x : Num) => Num.frac 2 1 x
  let lo := Num.bin .sub (two w) (.cash 1)
  let hi := Num.bin .add (two w) (.cash 1)
  match c with
  | .ge => .cmp .ge (two e) lo | .lt => .cmp .lt (two e) lo | .gt => .cmp .ge (two e) hi | .le => .cmp .lt (two e) hi
  | .eq => .and (.cmp .ge (two e) lo) (.cmp .lt (two e) hi) | .ne => .or (.cmp .lt (two e) lo) (.cmp .ge (two e) hi)
  | c => .cmp c e w

def Cmp.turned : Cmp → Cmp | .lt => .gt | .le => .ge | .ge => .le | .gt => .lt | c => c

section
variable (law : String → Option Ty) (duties : List String) (outs : String → List String)

partial def readRule : Fx → RM RVal
  | .at .. | .own _ | .over .. | .joined .. => throw "a rule has no rows of a table"
  | .lit c => match c with
    | .num q => return .raw q
    | .date d => let (y, m, dd) := civil d; return .amount .date (.date y.toNat m.toNat dd.toNat) 1
    | .stamp _ => throw s!"{c.show}: a rule counts in whole days or in hours before and after, not with times of a day"
    | .span m => return .amount (.unit .minutes) (.lit .minutes m.toNat) 1
    | .time m => return .amount (.unit .minutes) (.lit .minutes m.toNat) 1
    | .text s => return .word s
    | .blank => throw "a blank has no meaning in a rule"
  | .col n _ => do
    if let some v := (← get).own.lookup n then return v
    if n.endsWith " broken" then
      let d := (n.dropEnd 7).toString
      if duties.contains d then return .cond (.breach d) else
        throw s!"{d} is not a duty; \"X broken\" is for {if duties.isEmpty then "duties, and this law has none" else String.intercalate ", " duties}. Send `rule` again with a claim about what follows from {d}: {String.intercalate "; " (outs d)}"
    match law n with
    | some .yesno => return .cond (.name n)
    | some (.choice os) => return .choice n os
    | some t => return .amount t (.name n) 1
    | none => return .word n
  | .not a => return .cond (.not (← (← readRule a).asCond))
  | .bin o a b => do
    let x ← readRule a; let y ← readRule b
    -- a word is only right beside a fact that takes one of several words
    if !(o == "=" || o == "!=") then
      for v in [x, y] do
        if let .word w := v then throw s!"there is nothing called {w}; use the facts and conclusions of the law, or define it in `rule`; a quantity of the person's own needs its limits in `when`, such as {w} >= 0"
    match o with
    | "and" => return .cond (.and (← x.asCond) (← y.asCond))
    | "or" => return .cond (.or (← x.asCond) (← y.asCond))
    | "*" => match x, y with
      | .raw p, .raw q => return .raw (p * q)
      | .raw q, .amount t e d | .amount t e d, .raw q => times t e d q
      | .amount t e d, .amount u f g => do
        -- the kind that stays, and the other as a plain number
        let num := fun (t : Ty) (e : Num) (d : Nat) => (match t with
          | .unit .count | .unit .percent => pure (e, d * (if t == .unit .percent then 10000 else 1))
          | .unit u => pure (.count u e, d * u.dim.2)
          | _ => throw "money cannot be multiplied by money, nor a date by anything" : Except String (Num × Nat))
        if t == .money || (u != .money && (u == .unit .count || u == .unit .percent)) then do let (n, k) ← num u f g; return .amount t (.bin .mul e n) (d * k)
        else do let (n, k) ← num t e d; return .amount u (.bin .mul f n) (g * k)
      | x, y => throw s!"{x.kind} cannot be multiplied by {y.kind}"
    | "^" => match x, y with
      | .raw p, .raw q => match power p q with | some z => return .raw z | none => throw "only whole powers from -400 to 400 can be worked out"
      | _, _ => throw "a power with something in it that can change cannot be proved for every case; put the values one by one into a `table`, or give the number that it comes to at most"
    | "/" => match x, y with
      | .raw p, .raw q => if q == 0 then throw "division by zero" else return .raw (p / q)
      | .amount t e d, .raw q => if q == 0 then throw "division by zero" else times t e d (1 / q)
      | _, _ => throw "divide only by a number; to compare a share, multiply instead: a >= 0.1 * b in place of a / b >= 0.1"
    | "+" | "-" =>
      let op := if o == "+" then Op.add else Op.sub
      match x, y with
      | .raw p, .raw q => return .raw (if o == "+" then p + q else p - q)
      | .amount .date e _, .raw q => do let (n, _) ← rawAs (.unit .days) q; return .amount .date (.bin op e n) 1
      | .amount .date e _, .amount .date f _ => if o == "-" then return .amount (.unit .days) (.bin .sub e f) 1 else throw "two dates cannot be added"
      | .amount .date e _, .amount u f _ => if u == .money then throw "money and a date do not go together" else return .amount .date (.bin op e f) 1
      | x, y => do let (t, (e, d), (f, g)) ← same x y; return .amount t (.bin op e f) (Nat.lcm d g)
    | _ => compareThem o x y
  | .call f args cond => do
    if cond.isSome then throw s!"{f}(… if …) goes over the rows of a file; a rule has none: use when(condition, value, otherwise)"
    let xs ← args.mapM readRule
    match f, xs with
    | "when", [c, a] => pick (← c.asCond) a (.raw 0)
    | "when", [c, a, b] => pick (← c.asCond) a b
    | "when", [c, a, d, b] => do pick (← c.asCond) a (← pick (← d.asCond) b (.raw 0))
    | "when", [c, a, d, b, e] => do pick (← c.asCond) a (← pick (← d.asCond) b e)
    | "min", x :: r => r.foldlM (init := x) fun a b => lesser true a b
    | "max", x :: r => r.foldlM (init := x) fun a b => lesser false a b
    | "dollars", [.raw q] => do let (e, d) ← rawAs .money q; return .amount .money e d
    | "dollars", [.amount (.unit u) e d] => return .amount .money (.bin .mul (.cash 100) (.count u e)) (d * u.dim.2)
    | "abs", [.raw q] => return .raw (if q < 0 then -q else q)
    | "abs", [.amount t e d] => do let (z, _) ← rawAs t 0; return .amount t (.greater e (.bin .sub z e)) d
    | "floor", [x] => whole .down x
    | "ceil", [x] => whole .up x
    | "round", [x] => match x with
      | .amount .money e d => return .amount .money (if d = 1 then e else .round .near e) 1
      | x => whole .near x
    | "months", [.amount .date a _, .amount .date b _] => return .amount (.unit .months) (.months a b) 1
    | "minutes", [.raw q] => length .minutes q
    | "hours", [.raw q] => length .hours q
    | "days", [.raw q] => length .days q
    | "weeks", [.raw q] => length .weeks q
    | "months", [.raw q] => length .months q
    | "date", [.word w] => match readCell w with
      | .date d => let (y, m, dd) := civil d; return .amount .date (.date y.toNat m.toNat dd.toNat) 1
      | _ => throw s!"{w} is no date; write it as 2026-12-31"
    | "date", [.amount .date e d] => return .amount .date e d
    | "years", [.raw q] => length .years q
    | "days", [x] | "hours", [x] => return x
    | "periods", [.word per, len] => do
      let some k := periodOf per | throw s!"periods({per}, …): the first is week, month, quarter or year"
      let (n, months) ← stretch len
      if n.den != 1 || n < 1 || n > 4000 then throw "periods: the stretch is a whole number of days between 1 and 4000"
      return .raw (touched k n.num months : Nat)
    | "sum", x :: r => r.foldlM (init := x) fun a b => do match a, b with
      | .raw p, .raw q => return .raw (p + q)
      | a, b => do let (t, (e, d), (f, g)) ← same a b; return .amount t (.bin .add e f) (Nat.lcm d g)
    | f, _ => throw s!"{f}( ) cannot be used in a rule, or not in this way; there are when(condition, value, otherwise), min, max, abs, floor, ceil, round, sum(a, b, …), months(from, to)"
where
  length (u : Unit_) (q : Rat) : RM RVal := do let (e, d) ← rawAs (.unit u) q; return .amount (.unit u) e d
  times (t : Ty) (e : Num) (d : Nat) (q : Rat) : RM RVal := do
    if t == .date then throw "a date cannot be multiplied"
    let x := if q == 1 then e else Num.frac q.num.natAbs q.den e
    if q < 0 then do let (z, _) ← rawAs t 0; return .amount t (.bin .sub z x) (d * q.den) else return .amount t x (d * q.den)
  lesser (small : Bool) (a b : RVal) : RM RVal := match a, b with
    | .raw p, .raw q => return .raw (if small == decide (p ≤ q) then p else q)
    | a, b => do
      let (t, (e, d), (f, g)) ← same a b
      if t == .date then pick (.cmp (if small then .onBefore else .onAfter) e f) a b else return .amount t (if small then .lesser e f else .greater e f) (Nat.lcm d g)
  pick (c : Cond) (a b : RVal) : RM RVal := do
    match a, b with
    | .cond _, _ | _, .cond _ | .word _, _ | _, .word _ => do let x ← a.asCond; let y ← b.asCond; return .cond (.or (.and c x) (.and (.not c) y))
    | _, _ => do
      let (t, (e, d), (f, g)) ← same a b
      let n := (← get).k + 1
      nameIt s!"own_part_{n}" s!"part {n} of the rule" t [(e, d, some c), (f, g, none)]
  whole (r : Round) (x : RVal) : RM RVal := match x with
    | .raw q => return .raw (match r with | .down => (q.floor : Int) | .up => (q.ceil : Int) | .near => ((q + mkRat 1 2).floor : Int))
    | .amount .money e _ => return .amount .money (.frac 100 1 (.round r (.frac 1 100 e))) 1
    | .amount (.unit u) e d => if u.dim.2 = 1 then return .amount (.unit u) (if d = 1 then e else .round r e) 1
      else return .amount (.unit u) (.bin .mul (.round r (.count u e)) (.lit u 1)) 1
    | x => throw s!"{x.kind} cannot be rounded"
  compareThem (o : String) (x y : RVal) : RM RVal := do
    let yes := fun (w : String) => if ["yes", "true"].contains (lower w) then some true else if ["no", "false"].contains (lower w) then some false else none
    let side := fun (b : Bool) (c : Cond) => if b then c else Cond.not c
    match x, y with
    | .choice n os, .word w | .word w, .choice n os =>
      match os.find? fun p => lower p == lower w with
      | some p => return .cond (.opt n p (o != "!="))
      | none => throw s!"{n} cannot be {w}; it is one of: {String.intercalate "; " os}"
    | .cond c, .word w | .word w, .cond c => match yes w with
      | some b => return .cond (side (b == (o != "!=")) c)
      | none => throw s!"{w} is neither yes nor no"
    | .cond c, .raw q | .raw q, .cond c => if q == 0 || q == 1 then return .cond (side ((q == 1) == (o != "!=")) c) else throw s!"{q} is neither yes nor no"
    | .cond c, .amount (.unit .count) e _ | .amount (.unit .count) e _, .cond c => let b := Cond.cmp .ge e (.lit .count 1); return .cond (side (o != "!=") (.or (.and c b) (.and (.not c) (.not b))))
    | .cond a, .cond b => return .cond (side (o != "!=") (.or (.and a b) (.and (.not a) (.not b))))
    | .word w, _ | _, .word w => throw s!"there is nothing called {w}{hint w}"
    | _, _ => do
      let (t, (a, d), (b, g)) ← same x y
      let dates := t == .date
      let c ← match o with
        | "<" => pure (if dates then Cmp.before else .lt) | "<=" => pure (if dates then Cmp.onBefore else .le)
        | ">" => pure (if dates then Cmp.after else .gt) | ">=" => pure (if dates then Cmp.onAfter else .ge)
        | "=" => pure Cmp.eq | "!=" => pure Cmp.ne | o => throw s!"{o} is not understood"
      return .cond (if t != .money || (d = 1) == (g = 1) then .cmp c a b else if g = 1 then roundedCmp c a b else roundedCmp (Cmp.turned c) b a)
  hint (_ : String) : String := "; use the facts and conclusions of the law, or define it in `rule`; a quantity of the person's own needs its limits in `when`, such as {w} >= 0"
end

/-- What the person's own names came to. -/
structure OwnName where
  name : String
  ty : Ty
  /-- how many parts of the smallest step it is counted in -/
  parts : Nat
  slot : String

structure RuleLaw where
  law : Law
  own : List OwnName
  most : Option OwnName

/-- Of what kind a formula is, as far as that can be seen without the quantities of the person's own. -/
partial def kindOf (law : String → Option Ty) : Fx → Option Ty
  | .lit (.date _) => some .date
  | .lit (.time _) => some (.unit .hours)
  | .lit _ | .at .. | .own _ | .over .. | .joined .. => none
  | .col n _ => if ["yes", "no", "true", "false"].contains (lower n) then some .yesno else law n
  | .bin o a b => if ["+", "-"].contains o then (match kindOf law a, kindOf law b with
      | some .date, some .date => some (.unit .days) | some .date, _ | _, some .date => some .date | x, y => x.or y) else
    if o == "*" then (match kindOf law a, kindOf law b with | some .money, _ | _, some .money => some .money | x, y => x.or y) else if o == "/" then kindOf law a else none
  | .not _ => some .yesno
  | .call "dollars" .. => some .money
  | .call "months" .. => some (.unit .months)
  | .call "when" (_ :: r) _ => r.findSome? (kindOf law)
  | .call "periods" .. | .call "count" .. => some (.unit .count)
  | .call _ xs _ => xs.findSome? (kindOf law)

/-- What the formulas say about the kind of the name `n`: that of whatever it is added to or compared with. -/
partial def hints (law : String → Option Ty) (n : String) : Fx → List Ty
  | .lit _ | .col .. | .at .. | .own _ | .over .. | .joined .. => []
  | .not a => hints law n a
  | .call _ xs c => xs.flatMap (hints law n) ++ (c.map (hints law n)).getD []
  | .bin o a b =>
    let here := if ["and", "or", "*", "/"].contains o then [] else
      let one := fun (x y : Fx) => if bareSum x then (kindOf law y).toList.filter fun t => !(t == .yesno && !(["=", "!="].contains o)) else []
      one a b ++ one b a
    here ++ hints law n a ++ hints law n b
where
  /-- `n` itself, or `n` with something added -/
  bareSum : Fx → Bool
    | .col m _ => m == n
    | .bin o a b => ["+", "-"].contains o && (bareSum a || bareSum b)
    | .call f xs _ => ["min", "max"].contains f && xs.any bareSum
    | _ => false

/-- A quantity of the person's own that the law does not know, such as the number of months begun: the kind of what it stands beside, or what its name says. -/
def ownKind (law : String → Option Ty) (fs : List Fx) (n : String) (plain : Bool) : Ty :=
  let has := fun (w : String) => ((lower n).splitOn w).length > 1
  match (fs.flatMap (hints law n)).find? fun t => !(t matches .choice _) with
  | some t => t
  | none => if plain then .unit .count else if has "hour" then .unit .hours else if has "minute" then .unit .minutes else if has "month" then .unit .months else if has "year" then .unit .years else if has "week" then .unit .weeks else if has "day" then .unit .days else .unit .count

/-- The rule, the conditions and the statements as a small law beside the real one. -/
def ruleLaw (s : Set_) (own : List (String × Fx)) (when_ claims : List (String × Fx)) (most : Option (String × Fx)) (plain : Bool := false) : Except (List String) RuleLaw := do
  let tys := (namedSlots s).filter fun p => p.2.head.name != "" && !(p.2.kind matches .breach _)
  let law := fun (n : String) => (tys.find? (·.2.head.name == n)).map (·.2.ty)
  let duties := (namedSlots s).filterMap fun p => match p.2.kind with | .duty .. => if p.2.head.name == "" then none else some p.2.head.name | _ => none
  let asked := (s.c.questions.filter (·.1 == s.docs.length - 1)).flatMap (·.2.2)
  let outs := fun (d : String) =>
    let from_ := (namedSlots s).find? fun p => p.2.head.name == d
    ((namedSlots s).filter fun p => s.c.prog.n ≤ p.1 && (asked.isEmpty || asked.contains p.1) && (from_.all fun f => (cone s.c.prog [p.1]).contains f.1) && p.2.head.name != "" && !(p.2.kind matches .breach _) && !(p.2.kind matches .duty ..)).map fun p =>
    s!"{p.2.head.name} ({p.2.head.pos}), as in \"{p.2.head.name} = {match p.2.ty with | .yesno => "no" | .money => "$0" | .choice os => os.headD "" | .date => "2026-12-31" | _ => "0"}\""
  let place := fun (what : String) (e : String) => [s!"{what}: {e}"]
  let mut st : RState := {}
  let mut names : List OwnName := []
  let mut bad : List String := []
  -- quantities of the person's own: names that neither the law nor the rule has, with limits in `when`
  let words := tys.flatMap fun p => match p.2.ty with | .choice os => os.map lower | _ => []
  let limited := (when_.flatMap (·.2.columns)).eraseDups.filter fun n => (law n).isNone && !own.any (·.1 == n) && !words.contains (lower n) && !(n.endsWith " broken") &&
    !["yes", "no", "true", "false", "blank", "week", "month", "quarter", "year"].contains (lower n) && n.toList.all (fun c => c.isAlphanum || c == '_') && (n.toList.head?.map Char.isAlpha).getD false
  for n in limited do
    match nearest n tys with
    | some m => bad := bad ++ [s!"there is nothing called {n}; did you mean {m}?"]
    | none =>
      let ty := ownKind law ((own ++ when_ ++ claims ++ most.toList).map (·.2)) n plain
      st := { st with items := Item.fact ⟨n, s!"{n} (your own quantity)", if ty == .yesno then some s!"not: {n} (your own quantity)" else none⟩ ty none "" :: st.items,
                      own := st.own ++ [(n, if ty == .yesno then .cond (.name n) else .amount ty (.name n) 1)] }
  -- names may be defined in any order
  let mut rest := own
  for _ in List.range (own.length + 1) do
    let ready := rest.filter fun (k, f) => !(f.columns.any fun c => c != k && (rest.any (·.1 == c)))
    rest := rest.filter fun (k, _) => !(ready.any (·.1 == k))
    for (k, f) in ready do
      if (law k).isSome then bad := bad ++ [s!"{k} is what the law works out; choose another name for your own rule, and compare the two in `claim`"] else
      if !(k.toList.all fun c => c.isAlphanum || c == '_') || !(k.toList.head?.map Char.isAlpha).getD false then bad := bad ++ [s!"{k}: a name has letters, digits and _ only"] else
      let phrase := s!"{k} (your rule)"
      let go : RM RVal := do
        match ← readRule law duties outs f with
        | .amount t e d => nameIt k phrase t [(e, d, none)]
        | .cond c => do
          let n ← RM.fresh
          RM.put (.define ⟨k, phrase, some s!"not: {phrase}"⟩ .yesno [oneRule n .yes (some c)] (some .no)); return .cond (.name k)
        | .word w => throw s!"there is nothing called {w}; use the facts and conclusions of the law, or define it in `rule`; a quantity of the person's own needs its limits in `when`, such as {w} >= 0"
        | v => return v
      match go.run st with
      | .ok (v, st') =>
        st := { st' with own := st'.own ++ [(k, v)] }
        match v with
        | .amount t _ d => names := names ++ [⟨k, t, d, if d = 1 then k else k ++ "_parts"⟩]
        | .cond _ => names := names ++ [⟨k, .yesno, 1, k⟩]
        | _ => pure ()
      | .error e => bad := bad ++ place k e
  if !rest.isEmpty then bad := bad ++ [s!"{String.intercalate ", " (rest.map (·.1))}: defined in a circle"]
  let conds := fun (st : RState) (l : List (String × Fx)) => l.foldl (init := (st, ([] : List (String × Cond)), ([] : List String))) fun (st, out, bad) (t, f) =>
    match (do (← readRule law duties outs f).asCond : RM Cond).run st with
    | .ok (c, st') => (st', out ++ [(t, c)], bad)
    | .error e => (st, out, bad ++ place t e)
  let (st1, ws, b1) := conds st when_
  let (st2, cs, b2) := conds st1 claims
  st := st2; bad := bad ++ b1 ++ b2
  let mut top : Option OwnName := none
  if let some (t, f) := most then
    let go : RM RVal := do
      match ← readRule law duties outs f with
      | .amount ty e d => nameIt "own_most" t ty [(e, d, none)]
      | .raw _ => throw "this is a number that no case changes"
      | v => throw s!"{v.kind} has no largest value"
    match go.run st with
    | .ok (.amount ty _ d, st') => st := st'; top := some ⟨t, ty, d, if d = 1 then "own_most" else "own_most_parts"⟩
    | .ok _ => pure ()
    | .error e => bad := bad ++ place "most" e
  if !bad.isEmpty then
    -- a definition that failed is not to be called missing where it is used
    let failed := (own.map (·.1) ++ limited).filterMap fun k => if st.own.any (·.1 == k) then none else some k
    let first := bad.filter fun e => !(failed.any fun k => (e.splitOn s!"nothing called {k};").length > 1)
    throw (if first.isEmpty then bad else first).eraseDups
  let main := (s.docs.getLastD default).law
  let items := [Item.source ruleSource "Your own rule" "" ""] ++ st.items.reverse ++ ws.map (fun (t, c) => Item.given t c) ++ (numbered cs 1).map fun (i, t, c) => Item.claim s!"own_claim_{i}" t none c
  return ⟨{ id := "own_rule", title := "Your own rule", place := main.place, uses := [main.id], items }, names, top⟩

/-- Round values that people can read, for the facts of an example. -/
def plainer (ty : Ty) (x : Int) : List Int :=
  let down := fun (k : Int) => (x / k) * k
  let near := fun (k : Int) => [down k, down k + k]
  match ty with
  | .yesno => [0]
  | .choice _ | .date => []
  | .money => [0] ++ near 10000000 ++ near 1000000 ++ near 100000 ++ near 10000 ++ near 1000 ++ near 100
  | .unit u => if u.dim.1 == .minutes then [0, 480] ++ near 60 ++ near 30 else if u.dim.1 == .percent then [0] ++ near 1000 ++ near 100
    else if u.dim.1 == .months then [0] ++ near 12 else [0, 1] ++ near 100 ++ near 10

/-- The same kind of case with plain numbers where any will do. -/
def Asked.tidy (a : Asked) (goal : List Fm) (first : List Int) (about : List Nat) : List Int := Id.run do
  let mut g := goal
  let mut v := first
  let mut tries := 60
  for i in ((cone a.prog about).filter (· < a.prog.n)).reverse do
    if (a.iv i).isPoint.isSome then continue
    let x := v.getD i 0
    let mut done := false
    for c in (plainer (a.slot i).ty x).eraseDups.filter (fun c => (Iv.point c).meet (a.iv i) == Iv.point c) ++ [x] do
      if done || tries = 0 then break
      let g' := Fm.eql (.var i) (.const c) :: g
      if c == x then g := g'; done := true
      else
        tries := tries - 1
        match a.settleGoal g' .show_ with
        | .situation w => v := w; g := g'; done := true
        | _ => pure ()
  return v

def showParts (ty : Ty) (parts : Nat) (x : Int) (gap : Bool := false) : String := if parts = 1 then showVal ty x else match ty with
  -- half a cent of a difference can come from the law's own rounding
  | .money => showMoney (if gap then -(mkRat 1 2 - mkRat x parts).floor else (mkRat x parts + mkRat 1 2).floor)
  | .unit u => showCell false (.num (mkRat x (parts * u.dim.2))) ++ " " ++ (match unitWord u 2 with | [.w s] => s | _ => "")
  | _ => showVal ty x

/-- A case in words: the facts that bear on it, the law's conclusions that the rule names, and the values of the rule. -/
def Asked.caseJson (a : Asked) (r : RuleLaw) (v : List Int) (about : List Nat) (named : List String) : Json :=
  let c := (cone a.prog about).reverse
  let val := fun (i : Nat) => v.getD i 0
  let of_ := fun (i : Nat) => ("element", match (a.slot i).elem with | some e => Json.str e.title | none => Json.null)
  let one := fun (i : Nat) => obj [("name", (a.slot i).head.name), of_ i, ("value", showVal (a.slot i).ty (val i))]
  obj [("facts", arr ((c.filter (· < a.prog.n)).map one)),
    ("law", arr (named.filterMap fun n => (a.index n).bind fun i => if i < a.prog.n then none else match (a.slot i).kind with
      | .duty _ _ _ _ b => some (obj [("name", n), of_ i, ("value", if val i ≥ 1 then (if val b ≥ 1 then "applies, and is broken" else "applies, and is kept") else "does not apply")])
      | _ => some (one i))),
    ("own", arr (r.own.filterMap fun o => (a.index o.slot).map fun i => obj [("name", o.name), ("value", showParts o.ty o.parts (val i))]))]

/-- The same law and rule in plainer steps, for the facts that are given; `Program.plain_valid` proves that nothing is lost. The rule often works out the
same things as the law, and the search does not have to try them twice. -/
def Asked.plain (a : Asked) : Asked := mkAsked { a.set with c := { a.set.c with prog := a.prog.plain a.box a.givens } } a.known

inductive Top where
  /-- the largest value, a case that reaches it, and whether it is proved that none goes beyond -/
  | top (value : Int) (case_ : List Int) (proved : Bool)
  /-- a case with this much, and no end in sight -/
  | noLimit (value : Int) (case_ : List Int)
  | nothing

/-- The roundest number above `lo` and up to `hi`: worst cases mostly lie at round amounts. -/
def roundest (lo hi : Int) : Int :=
  (([1000000, 500000, 100000, 50000, 10000, 6000, 5000, 1000, 500, 100, 60, 50, 10, 5] : List Int).findSome? fun k =>
    let m := ((lo + hi + 1) / 2) / k * k
    if lo < m && m ≤ hi then some m else if lo < m + k && m + k ≤ hi then some (m + k) else none).getD ((lo + hi + 1) / 2)

/-- The largest value of `i` in any case, to `grain`: go up in growing steps from a case that exists until there is a proof that no case lies further up, then close the gap. -/
def Asked.largest (a : Asked) (i : Nat) (parts : Int) (grain : Int := 1) : Top := Id.run do
  let hard := fun (m : Int) (fuel : Nat) => decideGoal a.prog a.box (a.givens ++ [.leq (.const m) (.var i)]) a.dates fuel .show_
  let from_ := fun (m : Int) => match hard m 6000 with
    | .unknown => hard m 40000
    | r => r
  let .situation v0 := a.settleGoal [] .show_ | return .nothing
  let mut best := v0.getD i 0
  let mut case_ := v0
  let mut hi : Option Int := (a.iv i).hi
  let mut step := 100 * parts
  let mut sure := true
  -- up
  for _ in List.range 24 do
    if hi.any fun h => decide (best + step > h) then break
    match from_ (best + step) with
    | .situation v => best := v.getD i 0; case_ := v; step := step * 8
    | .proof .. => hi := some (best + step - 1)
    | .unknown => hi := some (best + step - 1); sure := false
  let some h0 := hi | return .noLimit best case_
  if best ≥ 10 ^ 13 then return .noLimit best case_
  let mut h := h0
  -- and between
  for _ in List.range 60 do
    if best + grain > h then break
    -- a round amount that was reached is often the end
    let m := if best % (100 * parts) = 0 then best + grain else roundest (best + grain - 1) h
    match from_ m with
    | .situation v => best := v.getD i 0; case_ := v
    | .proof .. => h := m - 1
    | .unknown => h := m - 1; sure := false
  return .top best case_ sure

/-- Test a rule. `facts` hold in every case, as do the conditions `when_`. -/
def ruleOf (s0 : Set_) (facts : List (String × Json)) (own when_ claims : List (String × Json)) (most : String) : Except (List String) Json := do
  let (whens0, claims0, owns0) := (when_.map fun p => jsonText p.2, claims.map fun p => jsonText p.2, own.map fun p => jsonText p.2)
  let fx := fun (what : String) (t : String) => (readFx t).mapError fun e => [s!"{what}: {e}"]
  -- a fact that the rule decides, such as whether there is a second break, is a condition on that fact
  let factNames := (namedSlots s0).filterMap fun p => match p.2.kind with | .fact .. => some p.2.head.name | _ => none
  let (fixed, own) := own.partition fun p => factNames.contains p.1
  let fixed ← fixed.mapM fun (k, v) => return (s!"{k} = {jsonText v}", Fx.bin "=" (.col k) (← fx k (jsonText v)))
  let own ← own.mapM fun (k, v) => return (k, ← fx k (jsonText v))
  let when_ := fixed ++ (← when_.mapM fun (_, v) => return (jsonText v, ← fx (jsonText v) (jsonText v)))
  let claims ← claims.mapM fun (_, v) => return (jsonText v, ← fx (jsonText v) (jsonText v))
  let top ← if most == "" then pure none else (fx most most).map fun f => some (most, f)
  if claims.isEmpty && top.isNone then throw ["say with `claim` what should be true in every case, for example \"ours >= week_due\", or with `most` what should be as large as possible, for example \"week_due - ours\""]
  -- “weeks” in a name is a number of weeks; if that does not go together, it is a plain number, as in 40000 * weeks_sold
  let r ← match ruleLaw s0 own when_ claims top with
    | .ok r => pure r
    | .error es => match ruleLaw s0 own when_ claims top (plain := true) with | .ok r => pure r | .error _ => throw es
  let s ← (compileDocs (s0.docs ++ [⟨"your rule", "", r.law, []⟩]) s0.c.view).mapError fun e => [e.msg]
  let (s, known) ← prepare s facts
  let first := mkAsked s known
  let a := first.plain
  -- a case is shown only if the law itself, not only the plainer steps, comes to these values
  let real := fun (goal : List Fm) (v : List Int) => first.prog.meets first.box (first.givens ++ goal) (envOf v.toArray)
  let used := ((own ++ when_ ++ claims ++ top.toList).flatMap (·.2.columns)).eraseDups.map fun n => if n.endsWith " broken" then (n.dropEnd 7).toString else n
  let named := used.filter fun n => (a.index n).any fun i => a.prog.n ≤ i && (a.slot i).law < s0.docs.length
  -- can the conditions be met at all?
  if let .proof .. := a.settleGoal [] .exists_ then throw ["no case at all meets these conditions and facts together; one of them is wrong or too narrow"]
  let outs := (a.set.c.claims.filter (·.law == s0.docs.length)).map fun cl =>
    let goal := [cl.concl.fm.neg]
    let about := (goal.flatMap Fm.vars).eraseDups
    match a.settleGoal goal .show_ with
    | .proof .. => obj [("claim", cl.text), ("status", "holds")]
    | .situation v =>
      let w := a.tidy goal v about
      let v := if real goal w then w else v
      if real goal v then obj [("claim", cl.text), ("status", "fails"), ("case", first.caseJson r v about named)] else obj [("claim", cl.text), ("status", "not settled")]
    | .unknown => obj [("claim", cl.text), ("status", "not settled")]
  let mostJ := match top, r.most with
    | some (t, _), some o => (match a.index o.slot with
      | none => Json.null
      | some i =>
        let case_ := fun (x : Int) (v : List Int) => first.caseJson r (a.tidy [.leq (.const x) (.var i)] v [i]) [i] named
        match a.largest i o.parts (if o.ty == .money then o.parts else 1) with
        | .top h v sure => obj [("of", t), ("value", showParts o.ty o.parts h true), ("status", if sure then "exactly" else "at least"), ("case", case_ h v)]
        | .noLimit x v => obj [("of", t), ("status", "no limit"), ("case", case_ x v)]
        | .nothing => Json.null)
    | _, _ => Json.null
  let free := ((a.set.c.claims.filter (·.law == s0.docs.length)).flatMap fun cl => Fm.vars cl.concl.fm) ++ (r.most.bind fun o => a.index o.slot).toList
  -- facts that the person's rule and conditions do not speak of
  let open_ := ((cone a.prog free).filter fun i => i < a.prog.n && (a.iv i).isPoint.isNone && !used.contains (a.slot i).head.name).reverse
  -- a limit for each calendar month says something else than a total within any 90 days
  let spelled := (whens0 ++ claims0 ++ owns0 ++ [most]).any fun t => (t.splitOn "periods(").length > 1
  let notes := if spelled then [] else (namedSlots s0).filterMap fun p => match p.2.kind with
    | .fact (some n) _ => if used.contains p.2.head.name || open_.any (fun i => (a.slot i).head.name == p.2.head.name) then
        let t := fun (w : String) => touched ((periodOf w).getD id) n false
        some s!"{p.2.head.name} is the total within any {n} days, wherever they begin. Such a stretch can touch {t "week"} calendar weeks, {t "month"} months, {t "quarter"} quarters and {t "year"} years. If the person's limit is for each calendar month, write {p.2.head.name} <= LIMIT * periods(month, {n}), and so on."
      else none
    | _ => none
  return obj [("law", lawHead (s0.docs.getLastD default)), ("results", some? outs), ("most", mostJ), ("conditions", some? (when_.map fun (t, _) => (Json.str t))),
    ("open", some? (open_.map fun i => obj [("name", (a.slot i).head.name), ("range", showIv (a.slot i).ty (a.iv i))])), ("named", arr (named.map Json.str)),
    ("notes", some? (notes.map Json.str)), ("omits", some? (omitsOf s0))]

def caseText (j : Json) : List String :=
  let part := fun (k : String) => String.intercalate ", " ((a j k).map fun x => s!"{s x "name"}{if has x "element" then s!" ({s x "element"})" else ""} = {s x "value"}")
  [s!"  facts: {part "facts"}"] ++ (if (a j "law").isEmpty then [] else [s!"  the law: {part "law"}"]) ++ (if (a j "own").isEmpty then [] else [s!"  your rule: {part "own"}"])

def ruleText (j : Json) : String := lines (
  ((a j "results").flatMap fun r => match s r "status" with
    | "holds" => [s!"HOLDS  {s r "claim"}: true in every case that meets the conditions. Proved for all of them, not tried on examples."]
    | "fails" => s!"FAILS  {s r "claim"}: not in every case. For example:" :: caseText (o r "case")
    | _ => [s!"NOT SETTLED  {s r "claim"}: no case against it was found, and no proof. Fix a rate or another fact in `facts`, narrow the conditions, or compare hours in place of money."]) ++
  (if has j "most" then
    let m := o j "most"
    match s m "status" with
    | "exactly" => s!"MOST  {s m "of"} is at most {s m "value"} in any case{if (s m "value").contains '$' then " (to the cent)" else ""}: proved. A case that reaches it:" :: caseText (o m "case")
    | "at least" => s!"MOST  {s m "of"} reaches {s m "value"} in this case; whether another goes beyond is not proved:" :: caseText (o m "case")
    | _ => s!"NO LIMIT  {s m "of"} can grow without end under these conditions; fix the rate, the size or the time that makes it grow." :: (if has m "case" then "For example:" :: caseText (o m "case") else [])
   else []) ++
  (strs (a j "notes")).map ("NOTE  " ++ ·) ++
  (if (a j "conditions").isEmpty then [] else [s!"Conditions of every case: {String.intercalate "; " (strs (a j "conditions"))}."]) ++
  (if (a j "open").isEmpty then [] else [s!"The rule does not speak of these facts, so any value was allowed: {String.intercalate ", " ((a j "open").map fun x => s!"{s x "name"} ({s x "range"})")}. If one of these is settled in the person's rule, add it to `facts` or `when`."]))

end Eagle.Query

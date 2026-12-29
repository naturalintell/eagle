import Eagle.Lang.Doc
import Eagle.Core.Cert
import Eagle.Core.Layers
import Eagle.Core.Brackets
import Eagle.Core.Lists
import Eagle.Lang.Courts
import Eagle.Solve.Decide

/-!
# From a law to its meaning

`compile` turns the laws that are read together into one `Program`: every fact, then one step for each rule, duty,
question for the court and calculation. It checks that names exist, that units fit ("days" are not "months"), that an
amount which can fall between two cents says how it is rounded, and that an exception names a provision that is there.
Nothing is guessed: what does not fit is refused, with the place and what to do about it.
-/

namespace Eagle.Lang

/-- The unit an amount is held in. -/
inductive Dim where
  | count | money | days | months | minutes | percent | date
deriving DecidableEq, Repr, Inhabited

def Dim.words : Dim → String
  | .count => "a count" | .money => "money" | .days => "days or weeks" | .months => "months or years"
  | .minutes => "hours or minutes" | .percent => "a percentage" | .date => "a date"

/-- Percentages are held in hundredths of a percent. -/
def Unit_.dim : Unit_ → Dim × Nat
  | .count => (.count, 1) | .days => (.days, 1) | .weeks => (.days, 7) | .months => (.months, 1)
  | .years => (.months, 12) | .hours => (.minutes, 60) | .minutes => (.minutes, 1) | .percent => (.percent, 100)

def Ty.dim? : Ty → Option (Dim × Nat)
  | .yesno | .choice _ => none
  | .unit u => some u.dim
  | .money => some (.money, 1)
  | .date => some (.date, 1)

/-- An exact fraction of a linear expression. -/
structure Q where
  num : Lin
  den : Nat
deriving Repr, Inhabited, DecidableEq

namespace Q

def gcdTs : Nat → List (Int × Nat) → Nat
  | g, [] => g
  | g, (c, _) :: ts => gcdTs (Nat.gcd g c.natAbs) ts

def norm (q : Q) : Q :=
  let g := gcdTs (Nat.gcd q.den q.num.k.natAbs) q.num.ts
  if g ≤ 1 then q else ⟨⟨q.num.k / g, divTs g q.num.ts⟩, q.den / g⟩

def const (n : Int) (d : Nat := 1) : Q := norm ⟨.const n, d⟩
def add (a b : Q) : Q :=
  let l := Nat.lcm a.den b.den
  norm ⟨(a.num.scale (l / a.den : Nat)).add (b.num.scale (l / b.den : Nat)), l⟩
def scale (p : Int) (q : Nat) (a : Q) : Q := norm ⟨a.num.scale p, a.den * q⟩
def sub (a b : Q) : Q := add a (scale (-1) 1 b)
def leq (a b : Q) : Fm := .leq (a.num.scale b.den) (b.num.scale a.den)
def lt (a b : Q) : Fm := (leq b a).neg
def isConst (a : Q) : Option Int := if a.num.ts.isEmpty then some a.num.k else none

end Q

/-- A condition, kept in the shape it was written in so that it can be explained. -/
inductive Node where
  | leaf (c : Cond) (f : Fm)
  | not (a : Node)
  | and (a b : Node)
  | or (a b : Node)
deriving Repr, Inhabited

def Node.fm : Node → Fm
  | .leaf _ f => f
  | .not a => a.fm.neg
  | .and a b => .and a.fm b.fm
  | .or a b => .or a.fm b.fm

structure ClauseInfo where
  rule : Rule
  cond : Option Node
  val : Option Lin
  over : List Nat
deriving Repr, Inhabited

def ClauseInfo.clause (c : ClauseInfo) : Clause := ⟨(c.cond.map Node.fm).getD .tt, c.val, c.over⟩

/-- Why a past case does not bind here. -/
inductive Sway where
  | binds
  /-- it was decided after the day that was asked about -/
  | later
  /-- a later decision or a statute took its force -/
  | overruled (by_ : String)
  /-- it comes from a court that this one need not follow -/
  | persuades
  /-- its court did not publish it as precedent -/
  | unpublished
  /-- no forum was named, and it binds in some places only -/
  | elsewhere
deriving DecidableEq, Repr, Inhabited

/-- A past case as the bounds it gives. -/
structure PastInfo where
  past : Past
  vals : List Int
  out : Int
  ruling : Ruling := default
  /-- whose law the question is about -/
  whose : Whose := .federal
  sway : Sway := .binds
deriving Repr, Inhabited

inductive Kind where
  | fact (over : Option Nat) (ask : String)
  | rule (cs : List ClauseInfo) (dflt : Option Lin)
  /-- the highest (`up`) or the lowest of what the clauses give; the provision is the one that says so -/
  | most (up : Bool) (pin src quote : String) (cs : List ClauseInfo) (dflt : Option Lin)
  /-- whether a duty applies -/
  | duty (must : Bool) (act : Node) (cs : List ClauseInfo) (dflt : Option Lin) (breach : Nat)
  /-- the duty applies and is not kept -/
  | breach (duty : Nat)
  | judge (pin src quote : String) (weighs : List (Nat × Bool)) (cases : List PastInfo)
  | work (a : Num)
  /-- a conclusion that is taken as given and not worked out -/
  | taken
deriving Repr, Inhabited

/-- A right, a power, … : whose it is, against whom, and what is done under it. Whether it is there is a value like any other; a right that
says what must be done is also a duty, and its slot is of the kind `duty`. -/
structure ElemInfo where
  elem : Elem
  who : String
  toward : Option String
  act : Option Node
deriving Repr, Inhabited

def Elem.all : List Elem := [.right, .power, .permission, .exemption, .penalty, .effect, .procedure, .meaning]
/-- One of them and several of them, in words. -/
def Elem.noun : Elem → String × String
  | .right => ("Right", "Rights") | .power => ("Power", "Powers") | .permission => ("Permission", "Permissions") | .exemption => ("Exemption", "Exemptions")
  | .penalty => ("Penalty", "Penalties") | .effect => ("Legal effect", "Legal effects") | .procedure => ("Procedure", "Procedures")
  | .meaning => ("Meaning", "Meanings")

/-- “Right of an eligible employee against the employer” -/
def ElemInfo.title (i : ElemInfo) : String := if i.elem = .meaning then s!"Meaning of “{i.who}”" else
  s!"{i.elem.noun.1} {if i.elem matches .right | .power | .exemption then "of" else "for"} {i.who}" ++
    (match i.toward with | some t => s!" {if i.elem.acts then "against" else "toward"} {t}" | none => "")

/-- What value `i` of the program is. -/
structure Slot where
  head : Head
  ty : Ty
  law : Nat
  item : Nat
  kind : Kind
  elem : Option ElemInfo := none
deriving Repr, Inhabited

structure CClaim where
  law : Nat
  item : Nat
  id : String
  text : String
  hyp : Option Node
  concl : Node
deriving Repr, Inhabited

/-! ## Names, changed -/

def Num.renamed (f : String → String) : Num → Num
  | .name x => .name (f x)
  | .bin o a b => .bin o (a.renamed f) (b.renamed f)
  | .frac p q a => .frac p q (a.renamed f)
  | .pct p a => .pct p (a.renamed f)
  | .lesser a b => .lesser (a.renamed f) (b.renamed f)
  | .greater a b => .greater (a.renamed f) (b.renamed f)
  | .round r a => .round r (a.renamed f)
  | .months a b => .months (a.renamed f) (b.renamed f)
  | .count u a => .count u (a.renamed f)
  | n => n

def Cond.renamed (f : String → String) : Cond → Cond
  | .name x => .name (f x)
  | .cmp c a b => .cmp c (a.renamed f) (b.renamed f)
  | .opt x o p => .opt (f x) o p
  | .breach x => .breach (f x)
  | .not c => .not (c.renamed f)
  | .and a b => .and (a.renamed f) (b.renamed f)
  | .or a b => .or (a.renamed f) (b.renamed f)

def Val.renamed (f : String → String) : Val → Val | .num a => .num (a.renamed f) | v => v
def Head.renamed (f : String → String) (h : Head) : Head := { h with name := f h.name }
def Rule.renamed (f : String → String) (r : Rule) : Rule := { r with val := r.val.renamed f, cond := r.cond.map (·.renamed f) }

def Amt.renamed (f : String → String) : Amt → Amt | .name x => .name (f x) | a => a

def Item.renamed (f : String → String) : Item → Item
  | .fact h t o a => .fact (h.renamed f) t o a
  | .given t c => .given t (c.renamed f)
  | .usual t c => .usual t (c.renamed f)
  | .define h t rs d => .define (h.renamed f) t (rs.map (·.renamed f)) (d.map (·.renamed f))
  | .duty h m a rs d => .duty (h.renamed f) m (a.renamed f) (rs.map (·.renamed f)) (d.map (·.renamed f))
  | .element e h w t a rs d => .element e (h.renamed f) w t (a.map (·.renamed f)) (rs.map (·.renamed f)) (d.map (·.renamed f))
  | .judge h t p s q ws cs => .judge (h.renamed f) t p s q (ws.map fun (x, up) => (f x, up)) cs
  | .dated x => .dated (f x)
  | .table h t es => .table (h.renamed f) t es
  | .schedule h x r bs => .schedule (h.renamed f) (f x) r (bs.map fun b => { b with over := b.over.renamed f, base := b.base.map (·.renamed f) })
  | .most up h t p s q rs d => .most up (h.renamed f) t p s q (rs.map (·.renamed f)) (d.map (·.renamed f))
  | .claim i t h c => .claim i t (h.map (·.renamed f)) (c.renamed f)
  | .question t ns => .question t (ns.map f)
  | .total h t o p s q => .total (h.renamed f) t (f o) p s q
  | i@(.each ..) | i@(.source ..) | i@(.decided ..) | i@(.omits _) | i@(.overruled ..) => i

/-- A list that was given: the members by name, and whether there may be others. -/
structure Listed where
  group : String
  members : List String
  more : Bool
deriving DecidableEq, Repr, Inhabited

/-- Where a question comes up and when: the cases that bind depend on it. -/
structure View where
  /-- a court or a state, as the person named it -/
  forum : Option String := none
  /-- the same, once it is known which court it is -/
  court : Option Court := none
  /-- only what had been decided by that day counts -/
  asOf : Option Int := none
  /-- the lists that the question gives; a law about a list that is not here is read with one member who stands for all -/
  lists : List Listed := []
deriving DecidableEq, Repr, Inhabited

/-- Compiled laws. -/
structure Compiled where
  laws : List Law
  prog : Program
  slots : List Slot
  givens : List (String × Node)
  claims : List CClaim
  questions : List (Nat × String × List Nat)
  /-- the days that decide which version applies -/
  dated : List Nat
  schedules : List Brackets.Sched := []
  /-- for each of `givens`, the law that takes it for granted -/
  givenBy : List Nat := []
  /-- what a fact is unless somebody says otherwise, and the words of the law file for it -/
  usual : List (Nat × Int × String × Option (Nat × Int)) := []
  view : View := {}
deriving Repr, Inhabited

/-- What is wrong, and where. -/
structure CErr where
  law : Nat
  item : Nat
  place : String
  msg : String
deriving Repr, Inhabited

structure St where
  laws : List Law
  n : Nat
  steps : List Step
  slots : List Slot
  /-- where the item being compiled is -/
  law : Nat
  item : Nat
  place : String
  /-- the day that decides which version applies here -/
  dated : Option String := none
  view : View := {}
  /-- the values that belong to each member of a list -/
  each : List (String × String) := []
  /-- the list whose member the item is about -/
  inside : Option String := none
deriving Inhabited

abbrev M := StateT St (Except CErr)

def bad {α} (msg : String) : M α := fun s => .error ⟨s.law, s.item, s.place, msg⟩
def at_ (place : String) : M Unit := modify ({ · with place })

def findSlot (x : String) : List Slot → Nat → Option (Nat × Slot)
  | [], _ => none
  | s :: ss, i => if s.head.name = x then some (i, s) else findSlot x ss (i + 1)

/-- Names one or two letters away. -/
def close (a b : String) : Bool :=
  let a := a.toList; let b := b.toList
  let common := (a.zip b).takeWhile (fun (x, y) => x == y) |>.length
  let tail := (a.reverse.zip b.reverse).takeWhile (fun (x, y) => x == y) |>.length
  a.length + b.length ≤ 2 * (common + tail) + 3 && common + tail > 1

def nameSlot (x : String) : M (Nat × Slot) := do
  let s ← get
  if let some g := s.each.lookup x then
    if s.inside != some g then bad s!"`{x}` belongs to each {g}; outside of `for each {g}` use a `total` of it"
  match findSlot x s.slots 0 with
  | some r => pure r
  | none =>
    let later := (heads (s.laws.flatMap (·.items))).any (·.name == x)
    let near := (s.slots.map (·.head.name)).filter fun y => y != "" && close x y
    bad (if later then s!"`{x}` is defined further down; move its definition above this one"
      else s!"there is no `{x}`" ++ (if near.isEmpty then "" else s!"; did you mean `{near.headD ""}`?"))

/-- Add a step, or use an earlier one that is the same calculation. -/
def step (st : Step) (slot : Slot) (reuse : Bool) : M Nat := do
  let s ← get
  match (if reuse then s.steps.findIdx? (· == st) else none) with
  | some i => pure (s.n + i)
  | none =>
    set { s with steps := s.steps ++ [st], slots := s.slots ++ [slot] }
    pure (s.n + s.steps.length)

def dimTy : Dim → Ty
  | .count => .unit .count | .money => .money | .days => .unit .days | .months => .unit .months
  | .minutes => .unit .minutes | .percent => .unit .percent | .date => .date

def work (a : Num) (d : Dim) (st : Step) : M Lin := do
  let s ← get
  return .var (← step st ⟨⟨"", "", none⟩, dimTy d, s.law, s.item, .work a, none⟩ true)

def fitDims (what : String) (a b : Dim) : M Unit :=
  if a = b then pure () else bad s!"{what} {a.words} and {b.words}: these are different units"

def numE : Num → M (Dim × Q)
  | .lit u n => pure (u.dim.1, .const (n * u.dim.2))
  | .cash c => pure (.money, .const c)
  | .date y m d =>
    if 1 ≤ m ∧ m ≤ 12 ∧ 1 ≤ d ∧ (d : Int) ≤ daysInMonth y m then pure (.date, .const (dayNumber y m d))
    else bad s!"{y}-{m}-{d} is not a day of the calendar"
  | .name x => do
    let (i, s) ← nameSlot x
    match s.ty.dim? with
    | some (d, _) => pure (d, ⟨.var i, 1⟩)
    | none => bad (match s.ty with
      | .yesno => s!"`{x}` is a yes or no, not an amount"
      | _ => s!"`{x}` is one of several options, not an amount; write `{x} is \"…\"`")
  | t@(.bin .add a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    match da, db with
    | .date, .days | .days, .date => pure (.date, a.add b)
    | .date, .months => return (.date, ⟨← plus t a b, 1⟩)
    | .months, .date => return (.date, ⟨← plus t b a, 1⟩)
    | .date, .date => bad "two dates cannot be added"
    | _, _ => do fitDims "cannot add" da db; pure (da, a.add b)
  | t@(.bin .sub a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    match da, db with
    | .date, .days => pure (.date, a.sub b)
    | .date, .months => return (.date, ⟨← plus t a (.scale (-1) 1 b), 1⟩)
    | .date, .date => pure (.days, a.sub b)
    | _, _ => do fitDims "cannot subtract" da db; pure (da, a.sub b)
  | t@(.bin .mul a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    let (d, k) ← (match da, db with
      | .date, _ | _, .date => bad "a date cannot be multiplied"
      | .count, d | d, .count => pure (d, 1)
      | .percent, d | d, .percent => pure (d, 10000)
      | _, _ => bad s!"cannot multiply {da.words} by {db.words}; take the number of one of them, as in `number of hours in …`" : M (Dim × Nat))
    match a.isConst, b.isConst with
    | some x, _ => pure (d, b.scale x (a.den * k))
    | _, some y => pure (d, a.scale y (b.den * k))
    | _, _ => do let v ← work t .count (.mul a.num b.num); pure (d, Q.norm ⟨v, a.den * b.den * k⟩)
  | .frac p q a => do
    if q = 0 then bad "a fraction cannot be over 0"
    let (d, a) ← numE a
    if d = .date then bad "a fraction of a date makes no sense"
    pure (d, a.scale p q)
  | .pct p a => do
    let (d, a) ← numE a
    if d = .date then bad "a percentage of a date makes no sense"
    pure (d, a.scale p 100)
  | t@(.lesser a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    fitDims "cannot compare" da db
    let l := Nat.lcm a.den b.den
    pure (da, Q.norm ⟨← work t da (.min (a.num.scale (l / a.den : Nat)) (b.num.scale (l / b.den : Nat))), l⟩)
  | t@(.greater a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    fitDims "cannot compare" da db
    let l := Nat.lcm a.den b.den
    pure (da, Q.norm ⟨← work t da (.max (a.num.scale (l / a.den : Nat)) (b.num.scale (l / b.den : Nat))), l⟩)
  | t@(.round r a) => do
    let (d, a) ← numE a
    if a.den = 1 then pure (d, a) else pure (d, ⟨← work t d (.round r a.den a.num), 1⟩)
  | t@(.months a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    if da ≠ .date ∨ db ≠ .date then bad "`months from … to …` needs two dates"
    pure (.months, ⟨← work t .months (.monthsBetween a.num b.num), 1⟩)
  | .count u a => do
    let (d, a) ← numE a
    let (du, k) := u.dim
    if d ≠ du then bad s!"cannot count {match unitWord u 2 with | [.w s] => s | _ => "units"} in {d.words}"
    pure (.count, a.scale 1 k)
where
  plus (t : Num) (a b : Q) : M Lin := do
    if b.den ≠ 1 then bad "say how the months are rounded before they are added to a date"
    work t .date (.plusMonths a.num b.num)

def cmpE (c : Cmp) (a b : Q) : Fm := match c with
  | .lt | .before => a.lt b
  | .le | .onBefore => a.leq b
  | .eq => .and (a.leq b) (b.leq a)
  | .ge | .onAfter => b.leq a
  | .gt | .after => b.lt a
  | .ne => .or (a.lt b) (b.lt a)

def condE : Cond → M Node
  | t@(.name x) => do
    let (i, s) ← nameSlot x
    match s.ty with
    | .yesno => pure (.leaf t (.yes i))
    | _ => bad s!"`{x}` is not a yes or no; compare it with something"
  | t@(.cmp c a b) => do
    let (da, a) ← numE a; let (db, b) ← numE b
    fitDims "cannot compare" da db
    match c with
    | .lt | .le | .ge | .gt => if da = .date then bad "dates are compared with before, on_or_before, on_or_after and after"
    | .before | .onBefore | .onAfter | .after => if da ≠ .date then bad "before and after compare dates; use < <= >= > for amounts"
    | _ => pure ()
    pure (.leaf t (cmpE c a b))
  | t@(.opt x o pos) => do
    let (i, s) ← nameSlot x
    match s.ty with
    | .choice os =>
      match os.findIdx? (· == o) with
      | some k => let f := Fm.eql (.var i) (.const k); pure (.leaf t (if pos then f else f.neg))
      | none => bad (s!"`{x}` cannot be \"{o}\"; it is one of " ++ String.intercalate ", " (os.map fun o => s!"\"{o}\""))
    | _ => bad s!"`{x}` is not a choice between options"
  | t@(.breach x) => do
    let (_, s) ← nameSlot x
    match s.kind with
    | .duty _ _ _ _ b => pure (.leaf t (.yes b))
    | _ => bad (s!"`{x}` is not a duty, so there is no breach of it" ++ (if s.elem.any (·.elem = .right) then "; say in the right what must be done" else ""))
  | .not a => return .not (← condE a)
  | .and a b => do let a ← condE a; let b ← condE b; pure (.and a b)
  | .or a b => do let a ← condE a; let b ← condE b; pure (.or a b)

def valE (ty : Ty) : Val → M (Option Lin)
  | .off => pure none
  | .yes => match ty with | .yesno => pure (some (.const 1)) | _ => bad "this rule gives an amount, not a yes or no; write `is …`"
  | .no => match ty with | .yesno => pure (some (.const 0)) | _ => bad "this rule gives an amount, not a yes or no; write `is …`"
  | .num a => do
    match ty.dim? with
    | none => bad "this rule gives a yes or no, not an amount"
    | some (d, _) =>
      let (da, a) ← numE a
      if da ≠ d then bad s!"this rule gives {d.words}, but this clause gives {da.words}"
      if a.den ≠ 1 then bad "this amount can fall between two whole units; say how it is rounded, as in `is rounded nearest …`"
      pure (some a.num)

def srcOk (x : String) : M Unit := do
  let s ← get
  let all := s.laws.flatMap (·.items)
  if all.any (fun | .source i .. | .decided i .. => i == x | _ => false) then pure ()
  else bad s!"there is no source `{x}`; add `source {x} \"title\" url \"…\" file \"…\".`"

def positions (p : String) : List String → Nat → List Nat
  | [], _ => []
  | q :: qs, i => if p = q then i :: positions p qs (i + 1) else positions p qs (i + 1)

/-- The condition that a provision is in force: from its first day on, and before the day on which it ends. -/
def inForce (since before : Option Day) : M (Option Node) := do
  if since.isNone && before.isNone then return none
  let some x := (← get).dated | bad "this provision holds from a certain day on; say above it which day decides, with `dated by` and the name of a date"
  let one := fun (c : Cmp) (d : Day) => condE (.cmp c (.name x) (.date d.1 d.2.1 d.2.2))
  match since, before with
  | some a, some b => do
    if dayNumber b.1 b.2.1 b.2.2 ≤ dayNumber a.1 a.2.1 a.2.2 then bad "it ends before it begins"
    return some (.and (← one .onAfter a) (← one .before b))
  | some a, none => return some (← one .onAfter a)
  | none, some b => return some (← one .before b)
  | none, none => return none

def both : Option Node → Option Node → Option Node
  | some a, some b => some (.and a b)
  | some a, none => some a
  | none, b => b

def rulesE (name : String) (ty : Ty) : List Rule → List String → M (List ClauseInfo)
  | [], _ => pure []
  | r :: rs, before => do
    at_ s!"`{name}`, §{r.pin}"
    srcOk r.src
    let over ← r.despite.mapM fun p => match positions p before 0 with
      | [] => bad s!"`despite §{p}`: no clause above this one is §{p}, so there is nothing to override"
      | is => pure is
    let cond := both (← inForce r.since r.before) (← r.cond.mapM condE)
    let val ← valE ty r.val
    if val.isNone && over.isEmpty then bad "this clause gives nothing and overrides nothing; add `despite §…` or a value"
    let rest ← rulesE name ty rs (before ++ [r.pin])
    pure (⟨r, cond, val, over.flatten⟩ :: rest)

def dfltE (name : String) (ty : Ty) : Option Val → M (Option Lin)
  | none => pure none
  | some v => do
    at_ s!"`{name}`, otherwise"
    match ← valE ty v with
    | some l => pure (some l)
    | none => bad "`otherwise` needs a value; write `otherwise silent.` if the law does not say"

def litE (s : Slot) : Lit → M Int
  | .yes => if s.ty = .yesno then pure 1 else bad s!"`{s.head.name}` is not a yes or no"
  | .no => if s.ty = .yesno then pure 0 else bad s!"`{s.head.name}` is not a yes or no"
  | .opt o => match s.ty with
    | .choice os => match os.findIdx? (· == o) with
      | some k => pure k
      | none => bad s!"`{s.head.name}` cannot be \"{o}\""
    | _ => bad s!"`{s.head.name}` is not a choice between options"
  | .num u n => match s.ty.dim? with
    | some (d, _) => if d = u.dim.1 then pure (n * u.dim.2) else bad s!"`{s.head.name}` is {d.words}, not {u.dim.1.words}"
    | none => bad s!"`{s.head.name}` is not an amount"
  | .money c => if s.ty = .money then pure c else bad s!"`{s.head.name}` is not money"

def Lit.val : Lit → Val
  | .yes => .yes | .no => .no | .num u n => .num (.lit u n) | .money c => .num (.cash c) | .opt _ => .off

/-- The lines of a table as clauses. Each holds until the next begins. -/
def linesE (h : Head) (ty : Ty) : List Entry → M (List ClauseInfo)
  | [] => pure []
  | e :: es => do
    at_ s!"`{h.name}`, from {e.since.1}-{e.since.2.1}-{e.since.2.2}"
    srcOk e.src
    let day := fun (d : Day) => dayNumber d.1 d.2.1 d.2.2
    let next := es.head?.map (·.since)
    if next.any fun n => day n ≤ day e.since then bad "the lines of a table go from the oldest to the newest"
    let before ← match e.before, next with
      | some b, some n => if day n < day b then bad "this line ends after the next one begins" else pure (some b)
      | b, n => pure (b.or n)
    let cond ← inForce (some e.since) before
    let v ← litE ⟨h, ty, 0, 0, default, none⟩ e.val
    let rest ← linesE h ty es
    pure (⟨⟨e.pin, e.src, e.quote, some e.since, before, [], e.val.val, none⟩, cond, some (.const v), []⟩ :: rest)

/-! ## Schedules

The program is `Brackets.clauses` over one rounding step for each line, which is what `Brackets.exact` speaks of. The clauses that are
shown to people say the same in words. -/

def Amt.num : Amt → Num | .cash c => .cash c | .name x => .name x

/-- `p / q` of what lies between two amounts. -/
def partOf (b : Band) (hi : Num) : Num :=
  let d := match b.over with | .cash 0 => hi | o => .bin .sub hi o.num
  if b.q = 100 then .pct b.p d else .frac b.p b.q d

def bandsE (h : Head) (x : String) (r : Round) (bs : List Band) : M (List ClauseInfo × Brackets.Sched) := do
  let s ← get
  let (i, sl) ← nameSlot x
  if sl.ty ≠ .money then bad s!"a schedule is on an amount of money, and `{x}` is not one"
  let b0 :: _ := bs | bad "a schedule needs at least one line, such as `over $0: 10 percent of excess, §1 of source \"…\".`"
  let amt := fun (a : Amt) => do
    let (d, v) ← numE a.num
    if d ≠ .money then bad s!"a limit and a first amount are money, and `{match a with | .name x => x | _ => ""}` is not"
    pure v.num
  -- what does not reach the first limit counts as the first limit
  let on_ ← if b0.over = .cash 0 && i < s.n then pure (Lin.var i) else do
    let t ← amt b0.over
    work (.greater (.name x) b0.over.num) .money (.max (.var i) t)
  let q := bs.foldl (fun l b => Nat.lcm l b.q) 1
  let mut lines : List Brackets.Line := []
  let mut info : List ClauseInfo := []
  let mut sums : Option Num := none
  let mut prev : Option (Band × Brackets.Line) := none
  let mut above : Option (Cond × Fm) := none
  for (b, next) in bs.zip ((bs.drop 1).map some ++ [none]) do
    at_ s!"`{h.name}`, §{b.pin}"
    srcOk b.src
    if b.q = 0 then bad "a fraction cannot be over 0"
    let t ← amt b.over
    if let some (_, p) := prev then
      if t.ts.isEmpty && p.over.ts.isEmpty && t.k ≤ p.over.k then bad "the limits of a schedule go from the lowest to the highest"
    let base ← match b.base, prev with
      | some a, _ => do pure ((← amt a).scale q)
      | none, some (_, p) => pure (p.base.add ((t.sub p.over).scale p.rate))
      | none, none => pure (.const 0)
    let before := match b.base, prev with
      | some (.cash 0), _ | none, none => none
      | some a, _ => some a.num
      | none, some (p, _) => let part := partOf p b.over.num; some (match sums with | some z => .bin .add z part | none => part)
    sums := before
    let mine := partOf b (.name x)
    let val := match b.base, before with
      | some _, some z => .bin .add z (.round r mine)
      | _, some z => .round r (.bin .add z mine)
      | _, none => .round r mine
    let line : Brackets.Line := { over := t, base, rate := b.p * (q / b.q), slot := 0 }
    let v ← step (line.step r q on_) ⟨⟨"", "", none⟩, .money, s.law, s.item, .work val, none⟩ true
    let line := { line with slot := v }
    let below : Option (Cond × Fm) ← match next with
      | some n => do pure (some (.cmp .le (.name x) n.over.num, Fm.leq on_ (← amt n.over)))
      | none => pure none
    let leaf := fun (p : Cond × Fm) => Node.leaf p.1 p.2
    info := info ++ [⟨⟨b.pin, b.src, b.quote, none, none, [], .num val, match above, below with
        | some a, some c => some (.and a.1 c.1) | some a, none => some a.1 | none, c => c.map (·.1)⟩,
      both (above.map leaf) (below.map leaf), some (.var v), []⟩]
    lines := lines ++ [line]
    above ← match next with
      | some n => do pure (some (.cmp .gt (.name x) n.over.num, (Fm.leq on_ (← amt n.over)).neg))
      | none => pure none
    prev := some (b, line)
  at_ s!"`{h.name}`"
  pure (info, { slot := 0, on_, round := r, q, first := lines.headD default, rest := lines.drop 1 })

/-- A case is no stronger than another: on every factor. -/
def noStronger : List (Nat × Bool) → List Int → List Int → Bool
  | (_, up) :: ws, a :: as, b :: bs => (if up then decide (a ≤ b) else decide (b ≤ a)) && noStronger ws as bs
  | _, _, _ => true

/-- `floor = true`: the past case is no stronger than the situation. `floor = false`: it is no weaker. -/
def applies (floor : Bool) : List (Nat × Bool) → List Int → Fm
  | [], _ | _, [] => .tt
  | [(i, up)], [a] => if up == floor then .leq (.const a) (.var i) else .leq (.var i) (.const a)
  | (i, up) :: ws, a :: as =>
    .and (if up == floor then .leq (.const a) (.var i) else .leq (.var i) (.const a)) (applies floor ws as)

def Past.floors (p : Past) : Bool := p.force != .ceiling
def Past.ceils (p : Past) : Bool := p.force != .floor

/-- Past cases that contradict `p` where both apply: `q` was at least as strong and did worse. A case of a court below does not
count against one of a court above it. -/
def rivals (ws : List (Nat × Bool)) (floor : Bool) (p : PastInfo) (ps : List PastInfo) : List PastInfo :=
  ps.filter fun q => q.sway == .binds && !(p.ruling.court.above p.whose q.ruling.court) && if floor then q.past.ceils && decide (q.out < p.out) && noStronger ws p.vals q.vals
    else q.past.floors && decide (p.out < q.out) && noStronger ws q.vals p.vals

def andAll : Fm → List Fm → Fm
  | f, [] => f
  | f, g :: gs => andAll (.and f g) gs

/-- The bounds that past cases give. Where two of them contradict each other, the one of the higher court binds, or neither. -/
def pastBounds (ws : List (Nat × Bool)) (ps : List PastInfo) : List Bound :=
  (ps.filter (·.sway == .binds)).flatMap fun p =>
    (if p.past.floors then [⟨andAll (applies true ws p.vals) ((rivals ws true p ps).map fun q => (applies false ws q.vals).neg), true, .const p.out⟩] else []) ++
    (if p.past.ceils then [⟨andAll (applies false ws p.vals) ((rivals ws false p ps).map fun q => (applies true ws q.vals).neg), false, .const p.out⟩] else [])

/-- The places between which these cases tell apart. -/
def leaves (ps : List PastInfo) : List Court := (ps.filterMap (·.ruling.court.leaf)).eraseDups

/-- Which of the past cases bind, for a court or a day that was named, or everywhere if none was. -/
def standing (items : List Item) (ps : List PastInfo) : M (List PastInfo) := do
  let view := (← get).view
  let now := fun (day : Int) => match view.asOf with | some d => decide (day ≤ d) | none => true
  let cites := items.filterMap fun | .decided i _ c _ y m d _ _ => some (i, c, dayNumber y m d) | _ => none
  let gone := items.filterMap fun
    | .overruled o n _ since side => some (o, n, match since with | some d => dayNumber d.1 d.2.1 d.2.2 | none => ((cites.lookup n).map (·.2)).getD 0, side)
    | _ => none
  let ps := ps.map fun p =>
    if !now p.ruling.day then { p with sway := .later } else
    (gone.filter fun (o, _, day, _) => o == p.past.src && now day).foldl (init := p) fun p (_, n, _, side) =>
      match side, p.past.force with
      | .floor, .both => { p with past := { p.past with force := .ceiling } }
      | .ceiling, .both => { p with past := { p.past with force := .floor } }
      | .floor, .ceiling | .ceiling, .floor => p
      | _, _ => { p with sway := .overruled n }
  let some first := ps.head? | return ps
  let mark := fun (f : PastInfo → Sway) => ps.map fun p => if p.sway == .binds then { p with sway := f p } else p
  let forum ← match view.court, view.forum with
    | some c, _ => pure (some c)
    | none, some t => match readForum first.whose t with
      | some c => pure (some c)
      | none => bad s!"no court is known by “{t}”; name one such as “Ninth Circuit”, “N.D. Cal.”, “Supreme Court of California” or a state"
    | none, none => pure none
  match forum with
  | some f =>
    if ps.any fun p => !p.ruling.court.known then bad "a forum can only be named where all past cases come from courts of the United States"
    return mark fun p => if !p.ruling.binds p.whose f then .persuades else if unpublished ((cites.lookup p.past.src).map (·.1) |>.getD "") p.ruling then .unpublished else .binds
  | none =>
    let live := ps.filter (·.sway == .binds)
    let fs := leaves live
    if live.any fun p => !p.ruling.court.known then return ps
    return mark fun p => if fs.all (p.ruling.binds p.whose) then .binds else .elsewhere

/-- Characters that cannot be seen, or that look like another letter: Greek and Cyrillic beside Latin, spaces without width, marks that
turn the direction of the text. With them two terms could look the same. -/
def unseen (c : Char) : Bool :=
  let n := c.toNat
  (n < 32 && c != '\n' && c != '\t') || n == 0xAD || (0x370 ≤ n && n ≤ 0x58F) || n == 0x61C || n == 0x180E || (0x1F00 ≤ n && n ≤ 0x1FFF) || (0x200B ≤ n && n ≤ 0x200F) ||
    (0x202A ≤ n && n ≤ 0x202E) || (0x2060 ≤ n && n ≤ 0x206F) || n == 0xFEFF || (0xFF00 ≤ n && n ≤ 0xFFEF)

def plainly (t : String) : M Unit := do
  if let some c := t.toList.find? unseen then bad s!"“{t}” contains a character that cannot be seen or that looks like another letter (U+{String.ofList (Nat.toDigits 16 c.toNat) |>.toUpper}); write it with plain letters"

def newName (h : Head) : M Unit := do
  let s ← get
  for t in [h.name, h.pos, h.neg.getD ""] do plainly t
  match findSlot h.name s.slots 0 with
  | some _ => bad s!"`{h.name}` is defined twice"
  | none => pure ()

def Head.breach (h : Head) : Head := ⟨"breach of " ++ h.name, "there is a breach of the rule that " ++ h.pos, some ("there is no breach of the rule that " ++ h.pos)⟩

structure Out where
  givens : List (String × Node) := []
  claims : List CClaim := []
  questions : List (Nat × String × List Nat) := []
  dated : List Nat := []
  schedules : List Brackets.Sched := []
  givenBy : List Nat := []
  usual : List (Nat × Int × String × Option (Nat × Int)) := []
deriving Inhabited

/-! ## Lists -/

/-- What a value of this kind can be. -/
def Ty.range : Ty → Iv
  | .yesno => ⟨some 0, some 1⟩
  | .choice os => ⟨some 0, some (os.length - 1)⟩
  | .date => .top
  | _ => ⟨some 0, none⟩

def Item.ty? : Item → Option Ty
  | .fact _ t .. | .define _ t .. | .judge _ t .. | .table _ t _ | .total _ t .. | .most _ _ t .. => some t
  | .schedule .. => some .money
  | .duty .. | .element .. => some .yesno
  | _ => none

/-- The part of a law that is about each member of a list: from `for each` to the first total. -/
def groupsOf : Option String → List Item → List (Option String)
  | _, [] => []
  | _, .each g _ _ :: its => none :: groupsOf (some g) its
  | _, .total .. :: its => none :: groupsOf none its
  | g, _ :: its => g :: groupsOf g its

/-- The endings of the names for each member, with what is said of them. The empty one stands for any member at all; it is there as long
as the list may go on. -/
def View.endings (v : View) (g : String) : List (String × String) :=
  match v.lists.find? (·.group == g) with
  | none => [("", "")]
  | some l => (l.members.mapIdx fun i m => (s!"[{i + 1}]", if m = "" then s!" ({g} {i + 1})" else s!" ({m})")) ++ (if l.more then [("", "")] else [])

def Head.ending (e : String × String) (h : Head) : Head := ⟨h.name ++ e.1, h.pos ++ e.2, h.neg.map (· ++ e.2)⟩

def Item.mapHead (f : Head → Head) : Item → Item
  | .fact h t o a => .fact (f h) t o a
  | .define h t rs d => .define (f h) t rs d
  | .duty h m a rs d => .duty (f h) m a rs d
  | .element e h w t a rs d => .element e (f h) w t a rs d
  | .judge h t p s q ws cs => .judge (f h) t p s q ws cs
  | .table h t es => .table (f h) t es
  | .schedule h x r bs => .schedule (f h) x r bs
  | .most up h t p s q rs d => .most up (f h) t p s q rs d
  | .given t c => .given (t ++ (f ⟨"", "", none⟩).pos) c
  | .usual t c => .usual (t ++ (f ⟨"", "", none⟩).pos) c
  | i => i

/-- The same item for one member. -/
def Item.member (each : List (String × String)) (g : String) (e : String × String) (it : Item) : Item :=
  if e.1 = "" then it else
  let it := (it.renamed fun x => if each.lookup x == some g then x ++ e.1 else x).mapHead fun h => { h.ending e with name := h.name }
  match it with
  | .fact h t o a => .fact h t o (a ++ e.2)
  | it => it

def eachOf (ls : List Law) : List (String × String) :=
  ls.flatMap fun l => (l.items.zip (groupsOf none l.items)).filterMap fun (it, g) => do pure ((← it.head?).name, ← g)

/-- The fact that stands for all who are not listed. -/
def othersOf (h : Head) : Head := ⟨h.name ++ ".others", s!"what all who are not listed add to {h.pos}", none⟩

/-- Whether value `v` is proved to be at least nothing, for all facts. The search only proposes the proof; `Program.refutes` accepts it or not. -/
def neverBelowZero (p : Program) (box : List Iv) (v : Nat) : Bool :=
  let goal := [Fm.leq (.var v) (.const (-1))]
  match Solve.decideGoal p box goal [] 2000 .proof with
  | .proof uses c => p.refutes box goal uses c
  | _ => false

def itemE (o : Out) (it : Item) : M Out := do
  let s ← get
  match it with
  | .source .. | .decided .. | .fact .. | .omits .. => pure o
  | .each g _ _ => do
    at_ s!"`for each {g}`"
    if (s.laws.flatMap (·.items)).countP (fun | .each g' .. => g' == g | _ => false) > 1 && (s.laws.getD s.law default).items.countP (fun | .each g' .. => g' == g | _ => false) > 1 then
      bad s!"there are two lists called `{g}`"
    if (s.slots.any (·.head.name == g)) then bad s!"`{g}` is already the name of something else"
    pure o
  | .total h ty x pin src q => do
    at_ s!"`{h.name}`"
    newName h
    srcOk src
    let some g := s.each.lookup x | bad s!"`{x}` is not a value that each member of a list has; name something between `for each` and this total"
    let ends := s.view.endings g
    let find := fun (e : String × String) => (match findSlot (x ++ e.1) s.slots 0 with | some r => pure r | none => bad s!"`{x}` is defined further down" : M (Nat × Slot))
    let slots ← ends.mapM find
    let (counts, one) := match s.laws.flatMap (·.items) |>.findSome? fun it => if (it.head?.map (·.name)) == some x then some it else none with
      | some it => (it.ty? == some Ty.yesno, it.ty?)
      | none => (false, none)
    if counts then (if ty != .unit .count then bad s!"`{x}` is a yes or no, so its total is a `count`" else pure ())
    else if one != some ty then bad s!"a total is of the same kind as what it adds up"
    if ty matches .date | .choice _ | .yesno | .unit .percent then bad "only money, counts and lengths of time can be added up"
    let isOpen := ends.any (·.1 == "")
    if isOpen then
      -- `Lists.open_covers` needs that nobody counts for less than nothing
      let rs := (Program.mk s.n s.steps).eval ((s.slots.take s.n).map (·.ty.range))
      for ((i, _), e) in slots.zip ends do
        if e.1 == "" && !((rs.getD i .top).lo.any (0 ≤ ·)) && !neverBelowZero (Program.mk s.n s.steps) ((s.slots.take s.n).map (·.ty.range)) i then
          bad s!"`{x}` could be below zero as far as can be seen here, and then nothing could be said about a list that goes on; define it as `greater of … and {if ty == .money then "$0" else "0"}`"
    let listed := (slots.zip ends).filterMap fun ((i, _), e) => if e.1 == "" then none else some i
    let rest := if isOpen then (findSlot (othersOf h).name s.slots 0).map (·.1) else none
    let names := (ends.filterMap fun e => if e.1 == "" then none else some (x ++ e.1)) ++ (if isOpen then [(othersOf h).name] else [])
    let sum := match names with
      | [] => if ty == .money then Num.cash 0 else .lit .count 0
      | n :: ns => ns.foldl (fun a b => .bin .add a (.name b)) (.name n)
    let _ ← step (Lists.total listed rest) ⟨h, ty, s.law, s.item, .rule [⟨⟨pin, src, q, none, none, [], .num sum, none⟩, none, some (Lists.lin listed rest), []⟩] none, none⟩ false
    pure o
  | .overruled old new _ since _ => do
    at_ s!"overruled `{old}`"
    let all := s.laws.flatMap (·.items)
    let isCase := fun (x : String) => all.any fun | .decided i .. => i == x | _ => false
    if !isCase old then bad s!"there is no case `{old}`; name it with `case {old} …` first"
    srcOk new
    if old == new then bad s!"`{old}` cannot end its own force; name the case that overruled it"
    if !isCase new && since.isNone then bad s!"`{new}` is not a case, so say from which day on, as in `, from 2024-01-01`"
    let whose := whoseLaw (s.laws.getD s.law default).place
    let ruling := fun (x : String) => all.findSome? fun | .decided i _ _ ct y m d _ _ => if i == x then some (ct, (⟨readCourt ct, dayNumber y m d⟩ : Ruling)) else none | _ => none
    if let some (oldCt, o) := ruling old then
      if let some d := since then if dayNumber d.1 d.2.1 d.2.2 < o.day then bad s!"`{old}` was decided after that day"
      if let some (newCt, n) := ruling new then
        if n.day < o.day then bad s!"`{new}` was decided before `{old}`, so it cannot end the force of it"
        if o.court.known && n.court.known && o.court != n.court && !n.binds whose o.court then
          bad s!"`{new}` cannot end the force of `{old}`: {oldCt} does not have to follow {newCt}"
    pure o
  | .given t c => do
    at_ "given"
    return { o with givens := o.givens ++ [(t, ← condE c)], givenBy := o.givenBy ++ [s.law] }
  | .usual t c => do
    at_ "usually"
    let _ ← condE c
    let one := fun (x : String) (f : Slot → M Int) => (do
      let (i, sl) ← nameSlot x
      if s.n ≤ i then bad s!"`{x}` is worked out by the law; `usually` is about a fact"
      return (i, ← f sl) : M (Nat × Int))
    let single := fun (c : Cond) => (match c with
    | .name x => one x fun _ => pure 1
    | .not (.name x) => one x fun _ => pure 0
    | .opt x v true => one x fun sl => match sl.ty with
      | .choice os => match os.findIdx? (· == v) with | some k => pure k | none => bad s!"`{x}` has no option “{v}”"
      | _ => bad s!"`{x}` is not a choice"
    | .cmp .eq (.name x) v => one x fun sl => do
      let (_, q) ← numE v
      match q.isConst, sl.ty.dim? with
      | some k, some (_, _) => if k % q.den = 0 then pure (k / q.den) else bad "this does not come to a whole number of the smallest unit"
      | _, _ => bad s!"write the usual value of `{x}` as an amount"
    | _ => bad "`usually` takes one value of one fact, such as `usually \"…\": not called_back.` or `usually \"…\": paid_before = $0.`, or `usually \"…\": not by_the_hour or office_worker.` if it is usual only for people paid by the hour" : M (Nat × Int))
    let (except_, c) := match c with | .or a b => (some a, b) | c => (none, c)
    let (i, v) ← single c
    let except_ ← except_.mapM single
    -- two laws that are read together may say the same of a fact that they share
    if o.usual.any fun u => u.1 == i && u.2.1 == v && u.2.2.2 == except_ then return o
    if o.usual.any (·.1 == i) then bad s!"`usually` says twice what `{(s.slots.getD i default).head.name}` is"
    return { o with usual := o.usual ++ [(i, v, t, except_)] }
  | .define h ty rs d => do
    at_ s!"`{h.name}`"
    newName h
    if ty matches .choice _ then bad "a rule gives a yes or no or an amount; use one yes/no rule for each option"
    let cs ← rulesE h.name ty rs []
    let d ← dfltE h.name ty d
    let _ ← step (.rule (cs.map (·.clause)) d) ⟨h, ty, s.law, s.item, .rule cs d, none⟩ false
    pure o
  | .dated x => do
    at_ s!"dated by `{x}`"
    let (i, sl) ← nameSlot x
    if sl.ty ≠ .date then bad s!"`{x}` is not a date"
    modify ({ · with dated := some x })
    return { o with dated := if o.dated.contains i then o.dated else o.dated ++ [i] }
  | .table h ty es => do
    at_ s!"`{h.name}`"
    newName h
    if es.isEmpty then bad "a table needs at least one line, such as `from 2026-01-01: $10, §1 of source \"…\".`"
    if ty matches .choice _ | .date then bad "a table gives an amount or a yes or no"
    let cs ← linesE h ty es
    let _ ← step (.rule (cs.map (·.clause)) none) ⟨h, ty, s.law, s.item, .rule cs none, none⟩ false
    pure o
  | .schedule h x r bs => do
    at_ s!"`{h.name}`"
    newName h
    let (info, sch) ← bandsE h x r bs
    let v ← step (.rule (Brackets.clauses sch.on_ none sch.first sch.rest) none) ⟨h, .money, s.law, s.item, .rule info none, none⟩ false
    return { o with schedules := o.schedules ++ [{ sch with slot := v }] }
  | .most up h ty pin src q rs d => do
    at_ s!"`{h.name}`"
    newName h
    let word := if up then "highest" else "lowest"
    if ty.dim?.isNone then bad s!"the {word} of several needs amounts or dates"
    srcOk src
    let cs ← rulesE h.name ty rs []
    if (cs.filter (·.val.isSome)).length < 2 then bad s!"the {word} of several needs two clauses at least that give a value; use `define` for one"
    let d ← dfltE h.name ty d
    let _ ← step (.rule (topClauses up (layersOf (cs.map (·.clause)))) d) ⟨h, ty, s.law, s.item, .most up pin src q cs d, none⟩ false
    pure o
  | .duty h must act rs d => do
    at_ s!"`{h.name}`"
    newName h
    let cs ← rulesE h.name .yesno rs []
    let d ← dfltE h.name .yesno d
    at_ s!"`{h.name}`, what must{if must then "" else " not"} be done"
    let a ← condE act
    let s ← get
    let i := s.n + s.steps.length
    let _ ← step (.rule (cs.map (·.clause)) d) ⟨h, .yesno, s.law, s.item, .duty must a cs d (i + 1), none⟩ false
    let f := .and (.yes i) (if must then a.fm.neg else a.fm)
    let _ ← step (.rule [⟨f, some (.const 1), []⟩] (some (.const 0))) ⟨h.breach, .yesno, s.law, s.item, .breach i, none⟩ false
    pure o
  | .element e h who toward act rs d => do
    at_ s!"`{h.name}`"
    newName h
    for t in who :: toward.toList do
      plainly t
      if t.all isSpace then bad (if e = .meaning then "say which term it is the meaning of" else s!"say in words whose {e.word} it is")
    if e = .meaning && toward.isSome then bad "a meaning is of a term and not toward somebody"
    if act.isSome && !e.acts then bad s!"{e.aWord} has no line for what must or may be done"
    let cs ← rulesE h.name .yesno rs []
    let d ← dfltE h.name .yesno d
    at_ s!"`{h.name}`, what {if e = .right then "must" else "may"} be done"
    let a ← act.mapM condE
    let s ← get
    let i := s.n + s.steps.length
    let info : ElemInfo := ⟨e, who, toward, a⟩
    let clauses := Step.rule (cs.map (·.clause)) d
    match e, a with
    -- what somebody has a right to is a duty of the other side
    | .right, some a =>
      let _ ← step clauses ⟨h, .yesno, s.law, s.item, .duty true a cs d (i + 1), some info⟩ false
      let _ ← step (.rule [⟨.and (.yes i) a.fm.neg, some (.const 1), []⟩] (some (.const 0))) ⟨h.breach, .yesno, s.law, s.item, .breach i, none⟩ false
    | _, _ => let _ ← step clauses ⟨h, .yesno, s.law, s.item, .rule cs d, some info⟩ false
    pure o
  | .judge h ty pin src q ws cs => do
    at_ s!"`{h.name}`"
    newName h
    if ty matches .choice _ | .date then bad "the court decides a yes or no or an amount here"
    srcOk src
    let ws' ← ws.mapM fun (x, up) => do
      let (i, s) ← nameSlot x
      if s.ty = .date then bad s!"`{x}` is a date; weigh a length of time instead"
      pure ((i, up), s)
    let w := ws'.map (·.1)
    let whose := whoseLaw (s.laws.getD s.law default).place
    let rulings := ((s.laws.getD s.law default).items ++ s.laws.flatMap (·.items)).filterMap fun
      | .decided i _ _ ct y m d _ _ => some (i, (⟨readCourt ct, dayNumber y m d⟩ : Ruling)) | _ => none
    let ps ← cs.mapM fun p => do
      at_ s!"`{h.name}`, past {p.src}"
      srcOk p.src
      if p.at_.length ≠ ws.length then bad s!"{ws.length} factors are weighed, but {p.at_.length} are given here"
      let vs ← (ws'.zip p.at_).mapM fun ((_, s), l) => litE s l
      let out ← litE ⟨h, ty, 0, 0, default, none⟩ p.out
      pure ({ past := p, vals := vs, out, ruling := (rulings.lookup p.src).getD default, whose } : PastInfo)
    at_ s!"`{h.name}`"
    let ps ← standing ((s.laws.getD s.law default).items ++ s.laws.flatMap (·.items)) ps
    let dom : List Bound := match ty with
      | .yesno => [⟨.tt, true, .const 0⟩, ⟨.tt, false, .const 1⟩]
      | _ => [⟨.tt, true, .const 0⟩]
    let _ ← step (.judge (dom ++ pastBounds w ps)) ⟨h, ty, s.law, s.item, .judge pin src q w ps, none⟩ false
    pure o
  | .claim id t hyp c => do
    at_ s!"claim `{id}`"
    let hyp ← hyp.mapM condE
    let c ← condE c
    return { o with claims := o.claims ++ [⟨s.law, s.item, id, t, hyp, c⟩] }
  | .question t ns => do
    at_ "question"
    -- what is asked about each member is answered for every one that is listed
    let ids ← ns.mapM fun x => do
      match s.each.lookup x with
      | none => return [(← nameSlot x).1]
      | some g =>
        let ends := s.view.endings g
        let ends := if ends.length > 1 then ends.filter (·.1 != "") else ends
        return ends.filterMap fun e => (findSlot (x ++ e.1) s.slots 0).map (·.1)
    return { o with questions := o.questions ++ [(s.law, t, ids.flatten)] }

def itemsE (o : Out) (l : Nat) : List (Item × Option String) → Nat → M Out
  | [], _ => pure o
  | (it, g) :: its, i => do
    modify ({ · with law := l, item := i, inside := g })
    let s ← get
    let o ← match g with
      | some g =>
        let ends := s.view.endings g
        -- a claim about each member is checked for one, since the rules are the same for all
        let ends := if it matches .claim .. then ends.take 1 else if it matches .question .. | .dated _ | .source .. then [("", "")] else ends
        ends.foldlM (fun o e => itemE o (it.member s.each g e)) o
      | none => itemE o it
    itemsE o l its (i + 1)

def lawsE (o : Out) : List Law → Nat → M Out
  | [], _ => pure o
  | l :: ls, i => do modify ({ · with dated := none }); let o ← itemsE o i (l.items.zip (groupsOf none l.items)) 0; lawsE o ls (i + 1)

def factsE : List (Nat × Nat × Item) → M Unit
  | [] => pure ()
  | (l, i, .fact h ty over ask) :: r => do
    modify ({ · with law := l, item := i, place := s!"fact `{h.name}`" })
    -- two laws read together may ask for the same fact
    if ((← get).slots.any fun s => s.head == h && s.ty == ty && s.law != l) then return ← factsE r
    newName h
    if over.isSome && (match ty with | .unit .count | .money => false | _ => true) then
      bad "only a count or money can be added up over a number of days"
    modify fun s => { s with n := s.n + 1, slots := s.slots ++ [⟨h, ty, l, i, .fact over ask, none⟩] }
    factsE r
  | _ :: r => factsE r

def numbered {α} : List α → Nat → List (Nat × α)
  | [], _ => []
  | a :: as, i => (i, a) :: numbered as (i + 1)

/-- Compile laws that are read together. A law may use the names of the laws before it. -/
def compile (ls : List Law) (view : View := {}) : Except CErr Compiled := do
  let each := eachOf ls
  -- a fact about each member is one fact for every member, and an open total has one for all others
  let all := (numbered ls 0).flatMap fun (l, x) => (numbered (x.items.zip (groupsOf none x.items)) 0).flatMap fun (i, it, g) =>
    match g, it with
    | some g, .fact .. => (view.endings g).map fun e => (l, i, it.member each g e)
    | _, .total h ty o _ _ _ => match each.lookup o with
      | some g => if (view.endings g).any (·.1 == "") then
          let ask := ls.flatMap (·.items) |>.findSome? fun | .each g' _ a => if g' == g then some a else none | _ => none
          [(l, i, .fact (othersOf h) ty none ((ask.getD "") ++ s!" (Or say what all who are not listed add to {h.pos}.)"))] else []
      | none => []
    | _, _ => [(l, i, it)]
  let run : M Out := do factsE all; lawsE {} ls 0
  let (o, s) ← run { laws := ls, n := 0, steps := [], slots := [], law := 0, item := 0, place := "", view, each }
  pure ⟨ls, ⟨s.n, s.steps⟩, s.slots, o.givens, o.claims, o.questions, o.dated, o.schedules, o.givenBy, o.usual, view⟩

/-- Ranges that hold whatever the facts are. -/
def Compiled.box (c : Compiled) : List Iv := (c.slots.take c.prog.n).map (·.ty.range)

end Eagle.Lang

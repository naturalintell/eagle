import Eagle.Query.Show
import Eagle.Query.Load
import Eagle.Solve.Decide
import Lean.Data.Json

/-!
# Answers

`Asked` is a set of laws together with the facts that are known. From it come values with the steps that lead to them,
the facts that are still needed, the smallest set of facts that settles a point, and what would change it. Every
statement about "every case" carries a certificate.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean

instance : Inhabited Names := ⟨codeNames⟩

structure Asked where
  set : Set_
  slots : Array Slot
  names : Names
  dates : List Nat
  /-- what is known of each fact -/
  known : List (Nat × Iv)
  /-- ranges of the facts: what is known, or else what is possible -/
  box : List Iv
  /-- ranges of all values -/
  full : Array Iv
deriving Inhabited

def Asked.prog (a : Asked) : Program := a.set.c.prog
def Asked.slot (a : Asked) (i : Nat) : Slot := a.slots.getD i default
def Asked.iv (a : Asked) (i : Nat) : Iv := a.full.getD i .top
def Asked.givens (a : Asked) : List Fm := a.set.c.givens.map (·.2.fm)

def mkAsked (s : Set_) (known : List (Nat × Iv)) : Asked :=
  let slots := s.c.slots.toArray
  let box := (numbered s.c.box 0).map fun (i, d) => match known.find? (·.1 == i) with | some (_, v) => v.meet d | none => d
  let hs := heads (s.docs.flatMap (·.law.items))
  { set := s, slots, names := proseNames hs, known, box
    dates := (List.range slots.size).filter fun i => (slots.getD i default).ty == .date
    full := (s.c.prog.eval box).toArray }

def Asked.index (a : Asked) (x : String) : Option Nat := a.slots.findIdx? fun s => s.head.name == x

/-- Decide whether some situation that fits the facts meets `goal`. -/
def Asked.settleGoal (a : Asked) (goal : List Fm) (want : Want := .proof) : Ans :=
  if a.set.quick then .unknown else decideGoal a.prog a.box (a.givens ++ goal) a.dates 6000 want

/-- The same with nothing known. -/
def Asked.settleAny (a : Asked) (goal : List Fm) (want : Want := .proof) : Ans :=
  if a.set.quick then .unknown else decideGoal a.prog a.set.c.box (a.givens ++ goal) a.dates 6000 want

/-! ## Evidence, and JSON for the program -/

partial def certJson : Cert → Json
  | .farkas ms => Json.arr #["f", comboJson ms]
  | .cut ms d c => Json.arr #["c", comboJson ms, (d : Json), certJson c]
  | .split h l r => Json.arr #["s", (h : Json), certJson l, certJson r]
  | .branch x l r => Json.arr #["b", linJson x, certJson l, certJson r]
where
  comboJson (ms : List (Nat × Nat)) : Json := Json.arr (ms.map fun (h, m) => Json.arr #[(h : Json), Json.num m]).toArray
  linJson (l : Lin) : Json := Json.arr (#[Json.num l.k] ++ (l.ts.map fun (c, i) => Json.arr #[Json.num c, (i : Json)]).toArray)

def linJson := certJson.linJson

partial def fmJson : Fm → Json
  | .tt => Json.bool true
  | .ff => Json.bool false
  | .le l => linJson l
  | .and f g => Json.mkObj [("and", Json.arr #[fmJson f, fmJson g])]
  | .or f g => Json.mkObj [("or", Json.arr #[fmJson f, fmJson g])]

def optJson {α} (f : α → Json) : Option α → Json | some a => f a | none => Json.null
def intJson (x : Int) : Json := Json.num x
def ivJson (v : Iv) : Json := Json.arr #[optJson intJson v.lo, optJson intJson v.hi]

def stepJson : Step → Json
  | .rule cs d => Json.mkObj [("op", "rule"), ("clauses", Json.arr (cs.map fun c =>
      Json.mkObj [("if", fmJson c.cond), ("val", optJson linJson c.val), ("over", toJson c.over)]).toArray), ("else", optJson linJson d)]
  | .judge bs => Json.mkObj [("op", "judge"), ("bounds", Json.arr (bs.map fun b =>
      Json.mkObj [("if", fmJson b.guard), ("lower", b.lower), ("bound", linJson b.bound)]).toArray)]
  | .mul a b => Json.mkObj [("op", "mul"), ("a", linJson a), ("b", linJson b)]
  | .round r q a => Json.mkObj [("op", match r with | .down => "down" | .up => "up" | .near => "near"), ("a", linJson a), ("q", (q : Json))]
  | .min a b => Json.mkObj [("op", "min"), ("a", linJson a), ("b", linJson b)]
  | .max a b => Json.mkObj [("op", "max"), ("a", linJson a), ("b", linJson b)]
  | .plusMonths a b => Json.mkObj [("op", "plusMonths"), ("a", linJson a), ("b", linJson b)]
  | .monthsBetween a b => Json.mkObj [("op", "monthsBetween"), ("a", linJson a), ("b", linJson b)]

def progJson (p : Program) : Json := Json.mkObj [("n", (p.n : Json)), ("steps", Json.arr (p.steps.map stepJson).toArray)]

/-- A statement that no situation meets `goal`, with its proof, in a form that can be checked again elsewhere. -/
structure Proof where
  box : List Iv
  goal : List Fm
  uses : List Nat
  cert : Cert
deriving Inhabited

def Proof.json (p : Proof) : Json := Json.mkObj [("box", Json.arr (p.box.map ivJson).toArray),
  ("goal", Json.arr (p.goal.map fmJson).toArray), ("uses", toJson p.uses), ("cert", certJson p.cert)]

/-- Prove that no situation that fits the facts meets `goal`. -/
def Asked.prove (a : Asked) (goal : List Fm) (any : Bool := false) : Option Proof :=
  match if any then a.settleAny goal .show_ else a.settleGoal goal .show_ with
  | .proof uses cert => some ⟨if any then a.set.c.box else a.box, a.givens ++ goal, uses, cert⟩
  | _ => none

/-- Whether it can be proved, without the proof. -/
def Asked.never (a : Asked) (goal : List Fm) : Bool := match a.settleGoal goal with | .proof _ _ => true | _ => false

/-! ## The best range for a value -/

inductive By where
  /-- worked out from the facts (`Program.eval_sound`) -/
  | working
  /-- by certificates (`Program.refute_sound`) -/
  | proofs (ps : List Proof)
deriving Inhabited

structure Range where
  iv : Iv
  by_ : By
  /-- two situations, one at or near each end -/
  ends : List (List Int)
  /-- whether both ends are known to be reached -/
  tight : Bool
deriving Inhabited

/-- The least `m` in `[lo, hi]` for which `ok m` holds, if `ok` holds at `hi` and stays true upwards. -/
partial def leastFrom (lo hi : Int) (ok : Int → Bool) : Int :=
  if hi ≤ lo then hi else
  let mid := (lo + hi) / 2
  if ok mid then leastFrom lo mid ok else leastFrom (mid + 1) hi ok

/-- The greatest `m` in `[good, bad]` for which `look m` proves that nothing lies below `m`, if it proves it at `good` and something lies
at `bad`, with the proof if it is at hand. A value that turns up on the way shows that no greater `m` will do. Proofs take longest near
the end, so a new `bad` is tried itself before the middle: if nothing lies below it, one proof is enough. -/
partial def climb (look : Want → Int → Ans) (v : Nat) (sign : Int) (good bad : Int) (fresh : Bool := true) (by_ : Option (List Nat × Cert) := none) :
    Int × Option (List Nat × Cert) :=
  if bad ≤ good then (good, by_) else
  let m := if fresh then bad else (good + bad + 1) / 2
  match look (if fresh then .short else .proof) m with
  | .proof uses c => climb look v sign m bad false (if fresh then some (uses, c) else none)
  | .situation s => climb look v sign good (max good (min (m - 1) (sign * s.getD v m))) (!fresh) by_
  | .unknown => climb look v sign good (m - 1) false by_

/-- The same, but first look whether anything can be gained at all. -/
def climbs (look : Want → Int → Ans) (v : Nat) (sign : Int) (good bad : Int) : Int × Option (List Nat × Cert) :=
  if bad ≤ good then (good, none) else match look .proof (good + 1) with
  | .proof _ _ => climb look v sign (good + 1) bad
  | _ => (good, none)

/-- Walk from `x` in growing strides until `ok` holds; at most `n` strides. -/
partial def stride (x step : Int) (n : Nat) (ok : Int → Bool) : Option Int :=
  if n = 0 then none else if ok x then some x else stride (x + step) (step * 4) (n - 1) ok

/-- Narrow the range of value `v` as far as proofs allow. -/
def Asked.range (a : Asked) (v : Nat) : Range :=
  let iv := a.iv v
  let x := Lin.var v
  match iv.isPoint with
  | some _ => ⟨iv, .working, [], true⟩
  | none =>
    let below := fun (m : Int) => a.prove [.leq x (.const (m - 1))]
    let above := fun (m : Int) => a.prove [.leq (.const (m + 1)) x]
    let low := fun (m : Int) => a.never [.leq x (.const (m - 1))]
    let high := fun (m : Int) => a.never [.leq (.const (m + 1)) x]
    -- what cannot be proved this far out cannot be proved nearer
    let far : Int := 100 * 4 ^ 11
    match a.settleGoal [] .exists_ with
    | .situation w0 =>
      let w := w0.getD v 0
      -- a lower end: the greatest m such that nothing lies below m
      let lowW := match iv.lo with
        | some l => (match a.settleGoal [.leq x (.const l)] .exists_ with | .situation s => some s | _ => none)
        | none => none
      let (lo, loP, lowW) := match lowW with
        | some s => (iv.lo, none, some s)
        | none =>
          let start := match iv.lo with
            | some l => some l
            | none => if !low (w - far) then none else (stride (w - 1) (-100) 12 fun m => (low m))
          match start with
          | some l =>
            -- `below m` holds for m ≤ the true minimum
            let g := fun (m : Int) => [Fm.leq x (.const (m - 1))]
            let (m, c) := climbs (fun want m => a.settleGoal (g m) want) v 1 l w
            (some m, match c with | some (uses, c) => some (⟨a.box, a.givens ++ g m, uses, c⟩ : Proof) | none => below m, match a.settleGoal [.leq x (.const m)] .exists_ with | .situation s => some s | _ => none)
          | none => (none, none, none)
      let highW := match iv.hi with
        | some h => (match a.settleGoal [.leq (.const h) x] .exists_ with | .situation s => some s | _ => none)
        | none => none
      let (hi, hiP, highW) := match highW with
        | some s => (iv.hi, none, some s)
        | none =>
          let start := match iv.hi with
            | some h => some h
            | none => if !high (w + far) then none else (stride (w + 1) 100 12 fun m => (high m))
          match start with
          | some h =>
            let g := fun (m : Int) => [Fm.leq (.const (m + 1)) x]
            let (m, c) := climbs (fun want m => a.settleGoal (g (-m)) want) v (-1) (-h) (-w)
            let m := -m
            (some m, match c with | some (uses, c) => some (⟨a.box, a.givens ++ g m, uses, c⟩ : Proof) | none => above m, match a.settleGoal [.leq (.const m) x] .exists_ with | .situation s => some s | _ => none)
          | none => (none, none, none)
      let ps := [loP, hiP].filterMap id
      -- where an end is open, any situation further out will do
      let out := fun (g : Fm) => match a.settleGoal [g] .exists_ with | .situation s => s | _ => w0
      ⟨⟨lo, hi⟩, if ps.isEmpty then .working else .proofs ps, [lowW.getD (if lo.isNone then out (.leq x (.const (w - 1))) else w0),
          highW.getD (if hi.isNone then out (.leq (.const (w + 1)) x) else w0)],
        (lo.isNone || lowW.isSome) && (hi.isNone || highW.isSome)⟩
    | _ => ⟨iv, .working, [], false⟩

/-- What the law ties to the known facts so that only one value is left, such as a number that is rounded up from them,
counts as known, so that the conclusions that rest on it can be worked out. Each such value is proved. -/
def Asked.pinned (a : Asked) (ts : List Nat) : Asked :=
  if a.set.quick then a else
  let isOpen := fun (i : Nat) => i < a.prog.n && ((a.box.getD i .top).isPoint).isNone
  let wanted := (cone a.prog (ts.filter fun t => (a.iv t).isPoint.isNone)).filter isOpen
  if wanted.isEmpty then a else
  let tied := (a.givens.flatMap fun g => match (cone a.prog (Fm.vars g)).filter isOpen with | [i] => if wanted.contains i then [i] else [] | _ => []).eraseDups
  let box := tied.foldl (init := a.box) fun box i => match (a.range i).iv.isPoint with | some x => box.set i (.point x) | none => box
  if tied.isEmpty then a else { a with box, full := (a.prog.eval box).toArray }

/-! ## Which facts still matter -/

/-- Two copies of the law that share every fact except `x`: can the answer differ? `none` if that is not settled within `fuel`. -/
def Asked.matters (a : Asked) (t x fuel : Nat) : Option Bool := Id.run do
  let p := a.prog
  let deps := cone p [t]
  if !deps.contains x then return some false
  -- values that depend on x
  let mut hit : Array Bool := (Array.replicate (p.n + p.steps.length) false).set! x true
  let mut j := p.n
  for s in p.steps do
    if (Step.vars s).any (hit[·]!) then hit := hit.set! j true
    j := j + 1
  if !hit[t]! then return some false
  let kept := deps.reverse.filter fun v => p.n ≤ v
  -- a court's own judgment is not fixed by the facts, so a factor it weighs always matters
  if kept.any fun v => hit[v]! && (p.steps.getD (v - p.n) default matches .judge _) then return some true
  let copies := kept.filter (hit[·]!)
  let base := p.n + 1
  let orig := fun (v : Nat) => if v < p.n then v else base + (kept.idxOf v)
  let copy := fun (v : Nat) => if v = x then p.n else if v ≥ p.n && hit[v]! then base + kept.length + copies.idxOf v else orig v
  let ren := fun (f : Nat → Nat) (l : Lin) => (⟨l.k, []⟩ : Lin) |> fun z => l.ts.foldl (fun z (c, v) => z.add ⟨0, [(c, f v)]⟩) z
  let rec renF (f : Nat → Nat) : Fm → Fm
    | .tt => .tt | .ff => .ff | .le l => .le (ren f l)
    | .and g h => .and (renF f g) (renF f h) | .or g h => .or (renF f g) (renF f h)
  let renS := fun (f : Nat → Nat) (s : Step) => match s with
    | .rule cs d => Step.rule (cs.map fun c => ⟨renF f c.cond, c.val.map (ren f), c.over⟩) (d.map (ren f))
    | .judge bs => .judge (bs.map fun b => ⟨renF f b.guard, b.lower, ren f b.bound⟩)
    | .mul a b => .mul (ren f a) (ren f b) | .round r q a => .round r q (ren f a)
    | .min a b => .min (ren f a) (ren f b) | .max a b => .max (ren f a) (ren f b)
    | .plusMonths a b => .plusMonths (ren f a) (ren f b) | .monthsBetween a b => .monthsBetween (ren f a) (ren f b)
  let step := fun v => p.steps.getD (v - p.n) default
  let q : Program := ⟨base, kept.map (fun v => renS orig (step v)) ++ copies.map (fun v => renS copy (step v))⟩
  let box := a.box ++ [a.box.getD x .top]
  let within := fun (f : Fm) => (Fm.vars f).all fun v => v < p.n || kept.contains v
  let gs := a.givens.filter within
  let goal := gs.map (renF orig) ++ gs.map (renF copy) ++ [.or (Q.lt ⟨.var (orig t), 1⟩ ⟨.var (copy t), 1⟩) (Q.lt ⟨.var (copy t), 1⟩ ⟨.var (orig t), 1⟩)]
  match decideGoal q box goal a.dates fuel .proof with
  | .proof _ _ => return some false
  | .situation _ => return some true
  | .unknown => return none

/-- The range of `x`, cut where the law treats its values differently. -/
def Asked.pieces (a : Asked) (x : Nat) : List Iv :=
  let v := a.box.getD x .top
  let ts := ((a.prog.steps.flatMap Step.conds ++ a.givens).flatMap (Fm.turns x)).eraseDups.mergeSort (· ≤ ·)
  let ts := ts.filter fun t => (v.lo.all fun l => l < t) && (v.hi.all fun h => t ≤ h)
  let los := v.lo :: ts.map some
  let his := ts.map (fun t => some (t - 1)) ++ [v.hi]
  (los.zip his).map fun (l, h) => ⟨l, h⟩

/-- A value in a piece, to try. -/
def pickIn (v : Iv) (dflt : Int) : Int := match v.lo, v.hi with
  | some l, some h => if h - l > 1 then l + (h - l) / 2 else l
  | some l, none => if l = 0 then dflt else l + l.natAbs / 4
  | none, some h => h
  | none, none => dflt

def typical : Ty → Int
  | .money => 100000 | .date => dayNumber 2024 1 15 | .unit .percent => 1000 | .unit _ => 12 | _ => 0

/-- What is needed to try out one fact after another on given situations. -/
structure Tester where
  steps : Array Step
  /-- values to try for each fact -/
  tries : Array (List Int)
  givens : List Fm
  /-- what the answer and the conditions on the facts rest on, in order -/
  order : List Nat
  /-- for each fact, the values that depend on it, and the conditions that speak of those -/
  after : List (Nat × List Nat × List Fm)
deriving Inhabited

def Asked.tester (a : Asked) (t : Nat) (xs : List Nat) : Tester :=
  let p := a.prog
  let tries := (List.range p.n).toArray.map fun i =>
    let v := a.box.getD i .top
    match v.isPoint with
    | some x => [x]
    | none =>
      let ty := (a.slot i).ty
      let one := (a.pieces i).map fun q => pickIn q (typical ty)
      let inside := fun (y : Int) => v.lo.all (· ≤ y) && v.hi.all (y ≤ ·)
      -- dates are only compared with each other, so spread them; an amount that no condition mentions can still count
      if ty == Ty.date then (match ([0, 200, 800, 2200, 4000, 9000] : List Int).map (typical ty - ·) |>.filter inside with | [] => one | l => l)
      else if one.length < 2 && !(ty matches .yesno | .choice _) then one ++ ((one.getLast?.map (· * 2 + 1)).toList.filter inside) else one
  let gs := a.givens
  let steps := p.steps.toArray
  let deps := steps.map Step.vars
  let order := ((cone p (t :: gs.flatMap Fm.vars)).reverse).filter (p.n ≤ ·)
  let after := xs.map fun x => let l := onto deps p.n x order; (x, l, gs.filter fun g => let vs := Fm.vars g; vs.contains x || l.any vs.contains)
  { steps, tries, givens := gs, order, after }

/-- The facts whose value decides the answer when everything else is as in `facts`. -/
def Tester.telling (k : Tester) (n t : Nat) (facts : Array Int) : List Nat :=
  match rerun k.steps n k.order (facts ++ Array.replicate k.steps.size 0) with
  | none => []
  | some whole =>
    let failing := k.givens.filter fun g => !fmAt whole g
    k.after.filterMap fun (x, later, near) =>
      -- a condition that fails for another reason fails for every value of `x`
      if failing.any fun g => !near.contains g then none else
      let rec differ (first : Option Int) : List Int → Bool
        | [] => false
        | c :: cs => match (if whole[x]! == c then some whole else rerun k.steps n later (whole.set! x c)) with
          | none => differ first cs
          | some e => if near.all (fmAt e) then
              let y := e.getD t 0
              match first with
              | none => differ (some y) cs
              | some z => y != z || differ first cs
            else differ first cs
      if differ none k.tries[x]! then some x else none

/-- For each unknown fact, how often it changes the answer in a sample of situations. This is used to order the
questions and to save work; whether a fact matters at all is settled by `matters`. -/
def Asked.sway (a : Asked) (k : Tester) (t : Nat) (xs : List Nat) (n : Nat := 120) (even : Bool := false) : List (Nat × Nat) := Id.run do
  let p := a.prog
  let mut seed : Nat := 20260810
  let mut count : Array Nat := .replicate p.n 0
  for _ in List.range n do
    let mut base : Array Int := .emptyWithCapacity (p.n + p.steps.length)
    for i in List.range p.n do
      seed := (seed * 1103515245 + 12345) % 2147483648
      let r := (seed / 1024 ^^^ seed / 1048576) % 65536
      let c := k.tries[i]!
      -- most yes-or-no facts are exceptions, so "no" is tried more often
      let j := if !even && (a.slot i).ty == .yesno && c.length = 2 then (if r % 6 = 0 then 1 else 0) else r % c.length
      base := base.push (c.getD j 0)
    for x in k.telling p.n t base do count := count.modify x (· + 1)
  return xs.map fun x => (x, count[x]!)

/-- Where a condition compares facts with each other, the line depends on the others: add the values on both sides of it. -/
def Asked.meeting (a : Asked) (tries : Array (List Int)) (deps : List Nat) : Array (List Int) :=
  let steps := a.prog.steps.toArray
  let conds := (deps.filter (a.prog.n ≤ ·)).flatMap fun v => Step.conds (steps.getD (v - a.prog.n) default)
  let rec sums : Fm → List Lin
    | .le l => if l.ts.length > 1 && l.ts.all (·.2 < a.prog.n) then [l] else []
    | .and f g | .or f g => sums f ++ sums g
    | _ => []
  let ls := (conds.flatMap sums).eraseDups
  (List.range tries.size).toArray.map fun x =>
    let own := tries[x]!
    if own.length < 2 then own else
    let v := a.box.getD x .top
    let more := ls.flatMap fun l => match l.ts.find? (·.2 == x) with
      | none => []
      | some (c, _) =>
        let others := l.ts.filter (·.2 != x)
        let rests := others.foldl (init := [l.k]) fun rs (d, y) => (rs.flatMap fun r => (tries[y]!.take 4).map fun z => r + d * z).take 8
        rests.flatMap fun r => let y := (-r) / c; [y, y + 1]
    own ++ ((more.filter fun y => v.lo.all (· ≤ y) && v.hi.all (y ≤ ·)).eraseDups.filter (!own.contains ·)).take 12

/-- Unknown facts that can still change value `t`, the most telling first. `ends` are situations with different answers: on
the way from one to the other, one fact at a time, the answer turns, so the facts that matter are easy to see there. -/
def Asked.needs (a : Asked) (t : Nat) (ends : List (List Int)) : List Nat :=
  if a.set.quick then [] else
  let p := a.prog
  let deps := cone p [t]
  let xs := (List.range p.n).filter fun x => deps.contains x && ((a.box.getD x .top).isPoint).isNone
  let k := a.tester t xs
  let sw := a.sway k t xs
  let rare := (sw.filter (·.2 = 0)).map (·.1)
  let k := if rare.isEmpty then k else { k with tries := a.meeting k.tries deps, after := k.after.filter fun q => rare.contains q.1 }
  let near := if rare.isEmpty then [] else ((a.sway k t rare 120 true).filter (0 < ·.2)).map (·.1) ++ match ends with
    | [x, y] =>
      let walk : Array Int → Array Int → List Nat := fun from_ to => (List.range (xs.length + 1)).flatMap fun i =>
        k.telling p.n t ((xs.take i).foldl (fun b j => b.set! j (to.getD j 0)) from_)
      let x := x.toArray.extract 0 p.n; let y := y.toArray.extract 0 p.n
      walk x y ++ walk y x
    | _ => []
  -- a fact stays in the list unless it is proved that it cannot matter. Where one such search came to nothing, the next ones get less time
  let (sw, _) := sw.foldl (init := (([] : List (Nat × Nat)), 1500)) fun (out, fuel) (x, c) =>
    if 0 < c || near.contains x then ((x, c) :: out, fuel) else match a.matters t x fuel with
      | some true => ((x, c) :: out, fuel)
      | some false => (out, fuel)
      | none => ((x, c) :: out, 300)
  let sw := sw.reverse
  let found := (sw.mergeSort fun p q => p.2 ≥ q.2).map (·.1)
  if !found.isEmpty then found else
  -- facts that the law ties together: none of them can change alone, but two situations with different answers differ in some
  match ends with
  | [x, y] => if x.getD t 0 == y.getD t 0 then [] else xs.filter fun i => x.getD i 0 != y.getD i 0
  | _ => []

/-- What the answer would be for each kind of value of a fact, everything else staying as open as it is. -/
def Asked.effects (a : Asked) (t x : Nat) : List (Iv × Iv) :=
  let out := (a.pieces x).map fun q => (q, lookup (a.prog.eval (a.box.set x q)) t)
  out.foldr (init := []) fun (q, r) acc => match acc with
    | (q', r') :: rest => if r == r' then (⟨q.lo, q'.hi⟩, r) :: rest else (q, r) :: acc
    | [] => [(q, r)]

/-! ## Why: the smallest set of facts that settles a point, and what would change it -/

structure Premise where
  v : Nat
  iv : Iv
deriving Inhabited, BEq

def Premise.fms (p : Premise) : List Fm := Iv.fms p.v p.iv

/-- A named value that comes straight from the calendar. A reason may stop there: "seven years of service" says more
than two dates. -/
partial def Asked.natural (a : Asked) (v : Nat) : Bool :=
  (a.slot v).head.name != "" && (a.slot v).ty != .yesno && (a.iv v).lo.isSome && (a.iv v).hi.isSome && direct v
where direct (v : Nat) : Bool :=
  a.prog.n ≤ v && match a.prog.steps[v - a.prog.n]? with
    | some (.monthsBetween ..) | some (.plusMonths ..) => true
    | some s => (Step.vars s).any fun u => (a.slot u).head.name == "" && direct u
    | none => false

/-- The known values that a formula rests on. -/
partial def Asked.grounds (a : Asked) (vs : List Nat) : List Nat := Id.run do
  let mut seen : List Nat := []
  let mut out : List Nat := []
  let mut todo := vs
  while !todo.isEmpty do
    match todo with
    | [] => break
    | v :: r =>
      todo := r
      if seen.contains v then continue
      seen := v :: seen
      if v < a.prog.n then
        if a.known.any (·.1 == v) then out := v :: out
      else if a.natural v && !vs.contains v then out := v :: out
      else todo := Step.vars (a.prog.steps.getD (v - a.prog.n) default) ++ todo
  return out.mergeSort (· ≤ ·)

structure Why where
  premises : List Premise
  proof : Proof
deriving Inhabited

/-- Prove `o` from the known values, then drop and loosen them as far as the proof still goes through. -/
def Asked.why (a : Asked) (o : Fm) : Option Why := do
  if a.set.quick then none
  let start := (a.grounds (Fm.vars o)).map fun v => (⟨v, a.iv v⟩ : Premise)
  let goal := fun (ps : List Premise) => ps.flatMap Premise.fms ++ [o.neg]
  -- the premises that a proof from `ps` used, if there is a proof
  let core : List Premise → Option (List Premise) := fun ps => match decideCore a.prog a.set.c.box (a.givens ++ goal ps) a.dates 6000 .proof with
    | (.proof _ _, at_) =>
      let owner : List (Option Premise) := a.givens.map (fun _ => none) ++ ps.flatMap fun p => p.fms.map fun _ => some p
      some (ps.filter fun p => at_.any fun i => (owner.getD i none) == some p)
    | _ => none
  -- drop: what an accepted proof did not use need not be tried by itself
  let shrink := fun (ps : List Premise) => (core ps).map fun c => if c.length < ps.length && (core c).isSome then c else ps
  let c0 ← shrink start
  let (kept, _) := start.foldl (init := (start, c0)) fun (ps, c) p =>
    let less := ps.filter (· != p)
    if !c.contains p then (less, c) else match shrink less with
    | some c => (less, c)
    | none => (ps, c)
  -- loosen amounts, but only to values at which the law itself turns
  let conds := a.prog.steps.flatMap Step.conds
  let loose := kept.foldl (init := kept) fun ps p =>
    let put := fun (iv : Iv) => ps.map fun q => if q == p then ⟨p.v, iv⟩ else q
    let holds := fun (iv : Iv) => (core (put iv)).isSome
    let r := (a.slot p.v).ty.range
    match p.iv.lo, p.iv.hi with
    | some x, some y =>
      if (a.slot p.v).ty == .yesno then ps else
      let ts := (conds.flatMap (Fm.turns p.v)).eraseDups.mergeSort (· ≤ ·)
      let low := ((ts.filter (· ≤ x)).reverse.takeWhile fun t => holds ⟨some t, r.hi⟩).getLast?
      let high := ((ts.filter (y < ·)).takeWhile fun t => holds ⟨r.lo, some (t - 1)⟩).getLast?
      match low, high with
      | some t, _ => put ⟨some t, r.hi⟩
      | none, some t => put ⟨r.lo, some (t - 1)⟩
      | none, none => ps
    | _, _ => ps
  let proof ← a.prove (goal loose) true
  return ⟨loose, proof⟩

/-- One change that would undo the point. -/
structure Change where
  v : Nat
  /-- a value that undoes it, the nearest that was found -/
  to : Int
  situation : List Int
  /-- whether it is proved that no nearer value does -/
  nearest : Bool := false
deriving Inhabited

/-- For each premise: with everything else as it is, what is the nearest value of it that would undo `o`? -/
def Asked.changes (a : Asked) (o : Fm) (ps : List Premise) : List Change :=
  ps.filterMap fun p => if p.iv == a.iv p.v && p.v ≥ a.prog.n then none else
    -- everything known except what this premise rests on
    let under := cone a.prog [p.v]
    let fixed := (a.known.filter fun (v, _) => !under.contains v).flatMap fun (v, iv) => Iv.fms v iv
    let r := (a.slot p.v).ty.range
    let try_ := fun (iv : Iv) =>
      let iv := iv.meet r
      if iv.lo.any fun l => iv.hi.any (· < l) then none else
      match a.settleAny (fixed ++ Iv.fms p.v iv ++ [o.neg]) .exists_ with
      | .situation s => some s
      | _ => none
    let now := a.iv p.v
    -- the search goes by situations that were found; that nothing lies nearer needs a proof of its own
    let none_ := fun (x y : Int) => y < x || (a.settleAny (fixed ++ Iv.fms p.v ⟨some x, some y⟩ ++ [o.neg]) matches .proof ..)
    let down := now.lo.bind fun x => if p.iv.lo.isNone || p.iv.lo == r.lo then none else (try_ ⟨none, some (x - 1)⟩).map fun s =>
      -- the greatest failing value below x
      let y := -(leastFrom (-(x - 1)) (-(s.getD p.v 0)) fun k => (try_ ⟨some (-k), some (x - 1)⟩).isSome)
      (⟨p.v, y, ((try_ ⟨some y, some y⟩).getD s), none_ (y + 1) (x - 1)⟩ : Change)
    let up := now.hi.bind fun x => if p.iv.hi.isNone || p.iv.hi == r.hi then none else (try_ ⟨some (x + 1), none⟩).map fun s =>
      let y := leastFrom (x + 1) (s.getD p.v 0) fun k => (try_ ⟨some (x + 1), some k⟩).isSome
      (⟨p.v, y, ((try_ ⟨some y, some y⟩).getD s), none_ (x + 1) (y - 1)⟩ : Change)
    let plain := p.iv == a.iv p.v && (a.slot p.v).ty == .money
    up.or (down.filter fun c => !(plain && c.to = 0))

end Eagle.Query

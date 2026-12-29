import Eagle.Solve.Search

/-!
# Is there such a situation?

`decideGoal` either finds a situation that fits the facts, respects the law and meets the goal, or proves that there is
none, or says that it could not settle the question. A situation is checked by evaluating the law on it
(`Program.holds_sound`), a proof by `Program.refutes` (`Program.refute_sound`); the search itself is not trusted.
-/

namespace Eagle

namespace Solve

def Lin.vars (l : Lin) : List Nat := l.ts.map (·.2)
def Fm.vars : Fm → List Nat
  | .tt | .ff => []
  | .le l => Lin.vars l
  | .and f g | .or f g => Fm.vars f ++ Fm.vars g

def Step.vars : Step → List Nat
  | .rule cs d => cs.flatMap (fun c => Fm.vars c.cond ++ (c.val.map Lin.vars).getD []) ++ (d.map Lin.vars).getD []
  | .judge bs => bs.flatMap fun b => Fm.vars b.guard ++ Lin.vars b.bound
  | .mul a b | .min a b | .max a b | .plusMonths a b | .monthsBetween a b => Lin.vars a ++ Lin.vars b
  | .round _ _ a => Lin.vars a

/-- Everything that the values in `start` depend on, the last first. What `known` says is given is not followed further. -/
def cone (p : Program) (start : List Nat) (known : List Nat := []) : List Nat := Id.run do
  let total := p.n + p.steps.length
  let mut mark : Array Bool := .replicate total false
  for v in start do mark := mark.set! v true
  let steps := p.steps.toArray
  for j in List.range steps.size do
    let i := steps.size - 1 - j
    if mark[p.n + i]! && !known.contains (p.n + i) then
      for v in Step.vars steps[i]! do mark := mark.set! v true
  return (List.range total).reverse.filter fun v => mark[v]!

/-- An answer that can be checked. -/
inductive Ans where
  | proof (uses : List Nat) (c : Cert)
  | situation (vals : List Int)
  | unknown
deriving Inhabited

def envOf (a : Array Int) : Env := fun i => a.getD i 0

/-! Evaluating on an array, without building formulas. Nothing rests on this: what comes out is checked by `meets`. -/

def linAt (a : Array Int) (l : Lin) : Int := go l.k l.ts
where go (s : Int) : List (Int × Nat) → Int
  | [] => s
  | (c, i) :: ts => go (s + c * a.getD i 0) ts

def fmAt (a : Array Int) : Fm → Bool
  | .tt => true
  | .ff => false
  | .le l => linAt a l ≤ 0
  | .and f g => fmAt a f && fmAt a g
  | .or f g => fmAt a f || fmAt a g

def overridden (i : Nat) : List Clause → List Bool → Bool
  | c :: cs, l :: ls => (l && c.over.contains i) || overridden i cs ls
  | _, _ => false

/-- Which clauses are live. -/
def liveAt (a : Array Int) : Nat → List Clause → List Bool
  | _, [] => []
  | i, c :: cs => let later := liveAt a (i + 1) cs; (fmAt a c.cond && !overridden i cs later) :: later

/-- The value that a step gives, using `hint` where the law leaves a choice. -/
def valueOf (a : Array Int) (hint : Int) : Step → Option Int
  | .rule cs d =>
    let rec vals : List Clause → List Bool → List Int
      | c :: cs, l :: ls => match c.val with
        | some v => if l then linAt a v :: vals cs ls else vals cs ls
        | none => vals cs ls
      | _, _ => []
    match vals cs (liveAt a 0 cs) with
    | [] => some (match d with | some l => linAt a l | none => hint)
    | v :: vs => some (if v == hint || vs.contains hint then hint else v)
  | .judge bs =>
    let on := bs.filter fun b => fmAt a b.guard
    let lo := on.foldl (fun (m : Option Int) b => if b.lower then some (match m with | some m => max m (linAt a b.bound) | none => linAt a b.bound) else m) none
    let hi := on.foldl (fun (m : Option Int) b => if b.lower then m else some (match m with | some m => min m (linAt a b.bound) | none => linAt a b.bound)) none
    let x := match lo with | some l => max l hint | none => hint
    let x := match hi with | some h => min h x | none => x
    if (match lo with | some l => decide (l ≤ x) | none => true) then some x else none
  | .mul x y => some (linAt a x * linAt a y)
  | .round r q x => some (roundDiv r (linAt a x) q)
  | .min x y => some (min (linAt a x) (linAt a y))
  | .max x y => some (max (linAt a x) (linAt a y))
  | .plusMonths d m => some (plusMonths (linAt a d) (linAt a m))
  | .monthsBetween x y => some (monthsBetween (linAt a x) (linAt a y))

/-- Work out every value from the facts. -/
def run (p : Program) (facts : List Int) (hint : Nat → Int) : Option (Array Int) :=
  p.steps.foldlM (init := facts.toArray) fun a s => (valueOf a (hint a.size) s).map a.push

/-- Work out some of the values again, in this order. -/
def rerun (steps : Array Step) (n : Nat) : List Nat → Array Int → Option (Array Int)
  | [], a => some a
  | v :: vs, a => match valueOf a 0 (steps.getD (v - n) default) with
    | some x => rerun steps n vs (a.setIfInBounds v x)
    | none => none

/-- The values in `among` that depend on `x`, in order. -/
def onto (steps : Array (List Nat)) (n x : Nat) (among : List Nat) : List Nat := Id.run do
  let mut hit : List Nat := [x]
  let mut out : List Nat := []
  for v in among do
    if n ≤ v && (steps.getD (v - n) []).any hit.contains then hit := v :: hit; out := v :: out
  return out.reverse

/-- Dates are searched for as if every month had the same length; then a free date is moved to fit. -/
partial def settle (p : Program) (box : Array Iv) (facts : List Int) (hint : Nat → Int) (fuel : Nat := 8) : Option (Array Int) := do
  let a ← run p facts hint
  if fuel = 0 then return a
  let free := fun i => i < p.n && (box.getD i .top).isPoint.isNone
  let env := envOf a
  let fix := (p.steps.zip (List.range p.steps.length)).findSome? fun (s, j) =>
    let v := p.n + j
    if a.getD v 0 == hint v then none else
    match s with
    | .monthsBetween x y =>
      match x.ts, y.ts with
      | [(1, i)], _ => if free i then some (i, plusMonths (y.eval env) (-(hint v)) - x.k) else none
      | _, [(1, i)] => if free i then some (i, plusMonths (x.eval env) (hint v) - y.k) else none
      | _, _ => none
    | .plusMonths x m => match x.ts with
      | [(1, i)] => if free i then some (i, plusMonths (hint v) (-(m.eval env)) - x.k) else none
      | _ => none
    | _ => none
  match fix with
  | some (i, x) => if facts.getD i 0 == x then return a else settle p box (facts.set i x) hint (fuel - 1)
  | none => return a

/-- Conditions that only make a found situation easier to read. -/
def soft (p : Program) (dates : List Nat) (uses : List Nat) : List Fm :=
  dates.filter uses.contains |>.flatMap (fun i => [.leq (.const (dayNumber 2010 1 4)) (.var i), .leq (.var i) (.const (dayNumber 2027 12 20))])
    |>.append <| uses.flatMap fun v => if v < p.n then [] else match p.steps[v - p.n]? with
      | some (.monthsBetween a b) =>
        [.leq ((Lin.var v).scale 3044) ((b.sub a).scale 100), .leq ((b.sub a).scale 100) (((Lin.var v).scale 3044).shift 3043)]
      | some (.plusMonths d m) =>
        [.leq ((m.scale 3044).add (d.scale 100)) (((Lin.var v).scale 100).shift 100), .leq ((Lin.var v).scale 100) (((m.scale 3044).add (d.scale 100)).shift 100)]
      | _ => []

/-- Rounder numbers to try instead of `x`. -/
def rounder (x : Int) : List Int :=
  let ps : List Nat := [100000000, 10000000, 1000000, 100000, 10000, 1000, 100, 10]
  0 :: ps.flatMap fun p => if p ≤ x.natAbs * 10 then [x / p * p, x / p * p + p] else []

def pretty (p : Program) (box : List Iv) (goal : List Fm) (dates : List Nat) (uses : List Nat) (a : Array Int) : Array Int := Id.run do
  let mut a := a
  let boxA := box.toArray
  for i in List.range p.n do
    if (boxA.getD i .top).isPoint.isSome || dates.contains i then continue
    let x := a[i]!
    if x == 0 then continue
    let cands := if uses.contains i then rounder x else [0, x]
    for c in cands do
      if c == x then break
      let facts := (a.extract 0 p.n).set! i c
      let hint := a
      match run p facts.toList (fun j => hint.getD j 0) with
      | some b => if p.meets box goal (envOf b) then a := b; break
      | none => pure ()
  return a

/-- What the law says about the values in `uses`, and the goal, newest first. -/
def context (p : Program) (full : List Iv) (goal : List Fm) (uses : List Nat) : List Fm :=
  pushAll goal (pushAll (knownFms p (p.marks goal) full uses) [])

/-- Facts that are multiplied by something else that is not known. -/
def factors (p : Program) (full : List Iv) (uses : List Nat) : List Nat :=
  (uses.filterMap fun v => if v < p.n then none else match p.steps[v - p.n]? with
    | some (.mul a b) => if (a.iv full).isPoint.isSome || (b.iv full).isPoint.isSome then none else
      match a.ts, b.ts with
      | [(_, i)], _ => if i < p.n then some i else none
      | _, [(_, i)] => if i < p.n then some i else none
      | _, _ => none
    | _ => none).eraseDups

/-- How much is wanted: only whether it can be proved, the same with a short proof, also a real situation, or one that is easy to read and a
short proof. -/
inductive Want where
  | proof | short | exists_ | show_
deriving DecidableEq, Inhabited

/-- The positions in `goal` of the conditions at the places `at_`, counted from the oldest. -/
def coreOf (goal : List Fm) (at_ : List Nat) : List Nat :=
  -- the goal was pushed in order, so its last condition is the newest
  let (out, _, _) := goal.foldl (init := (([] : List Nat), 0, 0)) fun (acc, k, i) g =>
    let m := k + (push g []).length
    (if at_.any (fun h => k ≤ h && h < m) then i :: acc else acc, m, i + 1)
  out.reverse

/-- Conditions often contradict each other by themselves, such as two brackets of one amount. That is seen at once, without all that
the law says about the values in them. -/
def quick (p : Program) (box : List Iv) (goal : List Fm) : Option (Ans × List Nat) :=
  let ctx := pushAll goal []
  match solve (p.n + p.steps.length) ctx 60 with
  | .none c used => if p.refutes box goal [] c then some (.proof [] c, coreOf goal (used.map fun pos => ctx.length - 1 - pos)) else none
  | _ => none

/-- Is there a situation in `box` that meets every condition of `goal`? With a proof come the positions in `goal` of the
conditions that it used. -/
def decideCore (p : Program) (box : List Iv) (goal : List Fm) (dates : List Nat) (fuel : Nat) (want : Want) : Ans × List Nat :=
  match quick p box goal with
  | some a => a
  | none =>
  let full := p.ranges box goal
  let total := p.n + p.steps.length
  let uses := cone p (goal.flatMap Fm.vars)
  let known := pushAll (knownFms p (p.marks goal) full uses) []
  let ctx := pushAll goal known
  match solve total ctx fuel with
  | .none c used =>
    let fromGoal := ctx.length - known.length
    let core := fun (_ : Unit) =>
      coreOf goal (used.filterMap fun pos => if pos < fromGoal then some (fromGoal - 1 - pos) else none)
    if want == .proof || want == .exists_ then (if p.refutes box goal uses c then (.proof uses c, core ()) else (.unknown, [])) else
    -- keep only what the proof needs, and prove it again from that
    let hit := used.filterMap fun pos => if pos < fromGoal then none else some (ctx.length - 1 - pos)
    let (need, _) := uses.foldl (init := (([] : List Nat), 0)) fun (acc, n) u =>
      let k := (pushAll (knownFms p (p.marks goal) full [u]) []).length
      (if hit.any (fun h => n ≤ h && h < n + k) then acc ++ [u] else acc, n + k)
    let small := match solve total (context p full goal need) fuel with
      | .none c' _ => if p.refutes box goal need c' then some (Ans.proof need c') else none
      | _ => none
    match small with
    | some a => (a, core ())
    | none => if p.refutes box goal uses c then (.proof uses c, core ()) else (.unknown, [])
  | .point v =>
    if want == .proof || want == .short then (.situation v, []) else
    let boxA := box.toArray
    let attempt := fun (v : List Int) =>
      let a := v.toArray
      let facts := (List.range p.n).map fun i => match (boxA.getD i .top).isPoint with
        | some x => x
        | none => if uses.contains i then a.getD i 0 else match (boxA.getD i .top).lo with
          | some l => l
          | none => if dates.contains i then dayNumber 2026 1 5 else 0
      let good := fun (b : Option (Array Int)) => b.filter fun b => p.meets box goal (envOf b)
      -- the dates may have been right before they were moved
      (good (settle p boxA facts (fun i => a.getD i 0))).or (good (run p facts (fun i => a.getD i 0)))
    let nice := fun (_ : Unit) => match solve total (pushAll (soft p dates uses) ctx) fuel with
      | .point v => attempt v
      | _ => none
    if want == .exists_ then
      match (attempt v).or (nice ()) with
      | some b => (.situation b.toList, [])
      | none => (.unknown, [])
    else match (nice ()).or (attempt v) with
    | some b => (.situation (pretty p box goal dates uses b).toList, [])
    | none => (.unknown, [])
  | .unknown => (.unknown, [])

/-- The search works with products as if they were free between their limits, so a situation that it proposes may not
multiply out. Then it tries again with a round value for one factor of each product. -/
def decideGoal (p : Program) (box : List Iv) (goal : List Fm) (dates : List Nat := []) (fuel : Nat := 20000) (want : Want := .show_) : Ans :=
  match (decideCore p box goal dates fuel want).1 with
  | .proof uses c => .proof uses c
  | first =>
    if want == .proof || want == .short then first else
    if want == .exists_ && (first matches .situation _) then first else
    let full := p.ranges box goal
    let xs := factors p full (cone p (goal.flatMap Fm.vars))
    if xs.isEmpty then first else
    let try_ := fun (c : Int) => match (decideCore p box (goal ++ xs.map fun i => .eql (.var i) (.const c)) dates fuel want).1 with
      | .situation v => if p.meets box goal (envOf v.toArray) then some (Ans.situation v) else none
      | _ => none
    (([100000, 10000, 1000, 100, 1] : List Int).findSome? try_).getD first

end Solve
end Eagle

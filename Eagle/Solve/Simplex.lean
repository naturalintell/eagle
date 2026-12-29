import Eagle.Core.Basic
import Eagle.Solve.Frac
import Std.Data.HashMap

/-!
# Exact simplex

Finds a rational point that meets a set of linear bounds, or multiples of the bounds that contradict each other
(Dutertre and de Moura's method). This is search and nothing here is trusted: its answers are checked by `Cert.check`
or by evaluating the law.
-/

namespace Eagle.Solve

/-- A bound `x ≤ val` or `val ≤ x`, which is `coef` times condition number `id`. Bounds are whole numbers, because a sum is
divided by the common factor of its coefficients and rounded before it is bounded. -/
structure Bnd where
  val : Int
  id : Nat
  coef : Rat
  num : Frac := .ofInt val
deriving Inhabited

/-- A sum, ordered by variable. -/
inductive Row where
  | nil
  | cons (x : Nat) (c : Frac) (r : Row)
deriving Inhabited

namespace Row

def toList : Row → List (Nat × Frac)
  | nil => []
  | cons x c r => (x, c) :: r.toList

/-- `m` times `b`. -/
def scale (m : Frac) : Row → Row
  | nil => nil
  | cons x c r => cons x (m.mul c) (r.scale m)

/-- `a` and `m` times `b`, without the variable `j` of `a`. -/
partial def addDel (a : Row) (j : Nat) (m : Frac) (b : Row) : Row := match a, b with
  | nil, b => b.scale m
  | cons x c a, nil => if x == j then a else cons x c (a.addDel j m nil)
  | cons x c a, cons y d b =>
    if x == j then a.addDel j m (cons y d b)
    else if x < y then cons x c (a.addDel j m (cons y d b))
    else if y < x then cons y (m.mul d) ((cons x c a).addDel j m b)
    else let e := c.add (m.mul d); if e.isZero then a.addDel j m b else cons x e (a.addDel j m b)

/-- The coefficient of `j`, if it is there. -/
def coef? (j : Nat) : Row → Option Frac
  | nil => none
  | cons x c r => if x == j then some c else if j < x then none else r.coef? j

/-- The row solved for `j`, whose coefficient is `a`, when the row stands for `i`: `j = i/a - (rest)/a`. `ia` is `1/a` and `na` is `-1/a`. -/
def turn (i j : Nat) (ia na : Frac) : Row → Bool → Row
  | nil, done => if done then nil else cons i ia nil
  | cons x c r, done =>
    if !done && i < x then cons i ia (if x == j then r.turn i j ia na true else cons x (na.mul c) (r.turn i j ia na true))
    else if x == j then r.turn i j ia na done
    else cons x (na.mul c) (r.turn i j ia na done)

/-- The first variable that `ok` accepts. -/
def find (ok : Nat → Frac → Bool) : Row → Option Nat
  | nil => none
  | cons x c r => if ok x c then some x else r.find ok

end Row

structure Tab where
  /-- `some row`: this variable is the sum in `row` of variables that have no row -/
  rows : Array (Option Row)
  lo : Array (Option Bnd)
  hi : Array (Option Bnd)
  val : Array Frac
  names : Std.HashMap (List (Int × Nat)) Nat
deriving Inhabited

/-- Multiples of conditions, by number. -/
abbrev Combo := List (Nat × Rat)

def Tab.empty (n : Nat) : Tab := ⟨.replicate n none, .replicate n none, .replicate n none, .replicate n (.s 0 1), {}⟩

/-- The variable that stands for a sum. -/
def Tab.sumVar (t : Tab) (ts : List (Int × Nat)) : Tab × Nat :=
  match ts with
  | [(1, x)] => (t, x)
  | _ => match t.names[ts]? with
    | some v => (t, v)
    | none =>
      let row : Row := ts.foldl (fun (r : Row) (c, x) =>
        let c := Frac.ofInt c
        match t.rows[x]! with
        | some rx => r.addDel noVar c rx
        | none => r.addDel noVar c (.cons x (.s 1 1) .nil)) .nil
      let v := total t.val (.s 0 1) row
      let k := t.rows.size
      ({ rows := t.rows.push (some row), lo := t.lo.push none, hi := t.hi.push none, val := t.val.push v, names := t.names.insert ts k }, k)
where
  /-- larger than every variable -/
  noVar : Nat := 1000000000000
  total (val : Array Frac) (s : Frac) : Row → Frac
    | .nil => s
    | .cons x c r => total val (s.add (c.mul val[x]!)) r

/-- Move a variable without a row to `v`. -/
def Tab.move (t : Tab) (x : Nat) (v : Frac) : Tab :=
  let d := v.add (t.val[x]!).neg
  let val := t.rows.size.fold (init := t.val) fun i _ a => match t.rows[i]! with
    | some r => (match r.coef? x with
      | some c => a.modify i fun y => y.add (c.mul d)
      | none => a)
    | none => a
  { t with val := val.set! x v }

def Tab.putHi (t : Tab) (x : Nat) (b : Bnd) : Tab :=
  let t := { t with hi := t.hi.set! x (some b) }
  if (t.rows[x]!).isNone && b.num.lt t.val[x]! then t.move x b.num else t

def Tab.putLo (t : Tab) (x : Nat) (b : Bnd) : Tab :=
  let t := { t with lo := t.lo.set! x (some b) }
  if (t.rows[x]!).isNone && (t.val[x]!).lt b.num then t.move x b.num else t

def Tab.setHi (t : Tab) (x : Nat) (b : Bnd) : Except Combo Tab :=
  if (t.hi[x]!).any (fun h => decide (h.val ≤ b.val)) then .ok t
  else match t.lo[x]! with
    | some l => if b.val < l.val then .error [(l.id, l.coef), (b.id, b.coef)] else .ok (t.putHi x b)
    | none => .ok (t.putHi x b)

def Tab.setLo (t : Tab) (x : Nat) (b : Bnd) : Except Combo Tab :=
  if (t.lo[x]!).any (fun h => decide (b.val ≤ h.val)) then .ok t
  else match t.hi[x]! with
    | some h => if h.val < b.val then .error [(h.id, h.coef), (b.id, b.coef)] else .ok (t.putLo x b)
    | none => .ok (t.putLo x b)

/-- Swap `i`, which has the row `ri`, with `j`, which is in that row, and bring `i` to `v`. -/
def Tab.pivot (t : Tab) (i j : Nat) (ri : Row) (v : Frac) : Tab :=
  let ia := ((ri.coef? j).getD (.s 1 1)).inv
  let d := (v.add (t.val[i]!).neg).mul ia
  let rj := ri.turn i j ia ia.neg false
  let vals := (t.val.set! i v).set! j ((t.val[j]!).add d)
  let (rows, vals) := t.rows.size.fold (init := (t.rows, vals)) fun k _ (rows, vals) =>
    if k = i then (rows, vals) else match rows[k]! with
      | none => (rows, vals)
      | some r => match r.coef? j with
        | none => (rows, vals)
        | some c => (rows.set! k (some (r.addDel j c rj)), vals.modify k fun y => y.add (c.mul d))
  { t with rows := (rows.set! i none).set! j (some rj), val := vals }

/-- The first variable with a row that is out of its bounds, from `i` on: which bound, and whether it is the lower one. -/
partial def Tab.bad (t : Tab) (i : Nat) : Option (Nat × Row × Bool × Bnd) :=
  if i ≥ t.rows.size then none else match t.rows[i]! with
    | none => t.bad (i + 1)
    | some r =>
      let v := t.val[i]!
      let low := match t.lo[i]! with | some l => v.lt l.num | none => false
      if low then (t.lo[i]!).map fun l => (i, r, true, l) else
      let high := match t.hi[i]! with | some h => h.num.lt v | none => false
      if high then (t.hi[i]!).map fun h => (i, r, false, h) else t.bad (i + 1)

/-- Bring every variable within its bounds, or explain why that is impossible. -/
def Tab.solve (t : Tab) : Nat → Except (Option Combo) Tab
  | 0 => .error none
  | fuel + 1 =>
    match t.bad 0 with
    | none => .ok t
    | some (i, r, low, b) =>
      let free := r.find fun x c =>
        if c.isNeg != low then (match t.hi[x]! with | some h => (t.val[x]!).lt h.num | none => true)
        else (match t.lo[x]! with | some l => l.num.lt t.val[x]! | none => true)
      match free with
      | some j => (t.pivot i j r b.num).solve fuel
      | none =>
        .error (some ((b.id, b.coef) :: r.toList.filterMap fun (x, c) =>
          let e := if c.isNeg != low then t.hi[x]! else t.lo[x]!
          e.map fun e => (e.id, e.coef * (if c.isNeg then c.neg else c).toRat)))

end Eagle.Solve

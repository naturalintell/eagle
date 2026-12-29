import Eagle.Solve.Simplex
import Eagle.Core.Cert

/-!
# Looking for a situation, or for a proof that there is none

Given conditions, look for whole numbers that meet them all; if there are none, return a certificate for `Cert.check`.
Alternatives are tried only where the current point fails one of them, and a branch that did not need its assumption
closes its parent as well. Nothing here is trusted.
-/

namespace Eagle.Solve

/-- A certificate in which conditions are called by number. -/
inductive ICert where
  | farkas (ms : Combo)
  | cut (h d new : Nat) (c : ICert)
  | split (h : Nat) (li : List Nat) (l : ICert) (ri : List Nat) (r : ICert)
  | branch (x : Lin) (li : Nat) (l : ICert) (ri : Nat) (r : ICert)
deriving Inhabited

def lcmDen (ms : Combo) : Nat := ms.foldl (fun l (_, c) => Nat.lcm l c.den) 1

def ICert.toCert (ids : List Nat) : ICert → Cert
  | .farkas ms =>
    let l := lcmDen ms
    .farkas (ms.map fun (h, c) => (ids.idxOf h, (c * l).num.toNat))
  | .cut h d new c => .cut [(ids.idxOf h, 1)] d (c.toCert (new :: ids))
  | .split h li l ri r => .split (ids.idxOf h) (l.toCert (li.reverse ++ ids)) (r.toCert (ri.reverse ++ ids))
  | .branch x li l ri r => .branch x (l.toCert (li :: ids)) (r.toCert (ri :: ids))

/-- An alternative, with what the bounds say about each side of it. -/
structure Or_ where
  id : Nat
  f : Fm
  g : Fm
  vars : List Nat
  tf : Option Bool
  tg : Option Bool
deriving Inhabited

structure S where
  tab : Tab
  ors : List Or_
  /-- values whose bounds have moved since the alternatives were last looked at -/
  moved : List Nat
deriving Inhabited

def Fm.occurs : Fm → List Nat → List Nat
  | .tt, a | .ff, a => a
  | .le l, a => l.ts.foldl (fun a (_, x) => if a.contains x then a else x :: a) a
  | .and f g, a | .or f g, a => Fm.occurs g (Fm.occurs f a)

inductive Found where
  | none (c : ICert) (used : List Nat)
  | point (v : Array Frac)
  | unknown
deriving Inhabited

structure G where
  next : Nat
  fuel : Nat
deriving Inhabited

abbrev R := StateM G

def fresh : R Nat := modifyGet fun g => (g.next, { g with next := g.next + 1 })

/-- What came of adding a condition: the numbers given, the cuts made, and the new state or a contradiction. -/
structure Added where
  ids : List Nat
  cuts : List (Nat × Nat × Nat)
  st : Except Combo S

def gcdOf (ts : List (Int × Nat)) : Nat := ts.foldl (fun g (c, _) => Nat.gcd g c.natAbs) 0

/-- The lowest and highest value of a sum, from the bounds. -/
def ends (t : Tab) : List (Int × Nat) → Option Int → Option Int → Option Int × Option Int
  | [], a, b => (a, b)
  | (c, x) :: ts, a, b =>
    let lo := t.lo[x]!; let hi := t.hi[x]!
    let (p, q) := if 0 < c then (lo, hi) else (hi, lo)
    let a := match a, p with | some a, some p => some (a + c * p.val) | _, _ => none
    let b := match b, q with | some b, some q => some (b + c * q.val) | _, _ => none
    if a.isNone && b.isNone then (none, none) else ends t ts a b

def triLin (t : Tab) (l : Lin) : Option Bool :=
  let (a, b) := ends t l.ts (some l.k) (some l.k)
  if b.any (· ≤ 0) then some true else if a.any (0 < ·) then some false else none

def triFm (t : Tab) : Fm → Option Bool
  | .tt => some true
  | .ff => some false
  | .le l => triLin t l
  | .and f g => match triFm t f with
    | some false => some false
    | some true => triFm t g
    | none => match triFm t g with | some false => some false | _ => none
  | .or f g => match triFm t f with
    | some true => some true
    | some false => triFm t g
    | none => match triFm t g with | some true => some true | _ => none

def mkOr (t : Tab) (id : Nat) (f g : Fm) : Or_ := ⟨id, f, g, Fm.occurs g (Fm.occurs f []), triFm t f, triFm t g⟩

/-- Look again at the alternatives whose bounds have moved, and leave out those that hold in any case. -/
def refresh (t : Tab) (moved : List Nat) (ors : List Or_) : List Or_ :=
  ors.filterMap fun o =>
    let o := if moved.any o.vars.contains then { o with tf := triFm t o.f, tg := triFm t o.g } else o
    if o.tf == some true || o.tg == some true then none else some o

def addLe (s : S) (id : Nat) (l : Lin) : R (List (Nat × Nat × Nat) × Except Combo S) := do
  match l.ts with
  | [] => pure ([], if 0 < l.k then .error [(id, 1)] else .ok s)
  | (c0, _) :: _ =>
    let g := gcdOf l.ts
    let (cuts, id, k, coef) ← (if g > 1 && l.k % g != 0 then do
        let n ← fresh
        pure ([(id, g, n)], n, -((-l.k) / g), (1 : Rat))
      else pure ([], id, l.k / g, (1 : Rat) / g) : R (List (Nat × Nat × Nat) × Nat × Int × Rat))
    let pos := 0 < c0
    let base := l.ts.map fun (c, x) => ((if pos then c else -c) / g, x)
    let (tab, x) := s.tab.sumVar base
    let r := if pos then tab.setHi x { val := -k, id, coef } else tab.setLo x { val := k, id, coef }
    pure (cuts, r.map fun tab => { s with tab, moved := x :: s.moved })

def add (s : S) : Fm → R Added
  | .tt => pure ⟨[], [], .ok s⟩
  | .ff => do let i ← fresh; pure ⟨[i], [], .error [(i, 1)]⟩
  | .le l => do let i ← fresh; let (cs, r) ← addLe s i l; pure ⟨[i], cs, r⟩
  | .or f g => do let i ← fresh; pure ⟨[i], [], .ok { s with ors := s.ors ++ [mkOr s.tab i f g] }⟩
  | .and f g => do
    let a ← add s f
    match a.st with
    | .error e => do let b ← number g; pure ⟨a.ids ++ b, a.cuts, .error e⟩
    | .ok s => do let b ← add s g; pure ⟨a.ids ++ b.ids, a.cuts ++ b.cuts, b.st⟩
where
  number : Fm → R (List Nat)
  | .tt => pure []
  | .and f g => do let a ← number f; let b ← number g; pure (a ++ b)
  | _ => do let i ← fresh; pure [i]

def wrapCuts (cuts : List (Nat × Nat × Nat)) (c : ICert) (used : List Nat) : ICert × List Nat :=
  cuts.foldr (init := (c, used)) fun (h, d, n) (c, used) =>
    if used.contains n then (.cut h d n c, let u := used.filter (· != n); if u.contains h then u else h :: u) else (c, used)

def atPoint (v : Array Frac) : Fm → Bool
  | .tt => true
  | .ff => false
  | .le l => let s := sum (.ofInt l.k) l.ts; s.isNeg || s.isZero
  | .and f g => atPoint v f && atPoint v g
  | .or f g => atPoint v f || atPoint v g
where
  sum (s : Frac) : List (Int × Nat) → Frac
    | [] => s
    | (c, x) :: ts => sum (s.add ((Frac.ofInt c).mul v[x]!)) ts

def union (a b : List Nat) : List Nat := a.foldl (fun b x => if b.contains x then b else x :: b) b
def minus (a b : List Nat) : List Nat := a.filter fun x => !b.contains x

/-- How far apart the bounds of a value are, if it has both. -/
def width (t : Tab) (x : Nat) : Option Int := match t.lo[x]!, t.hi[x]! with
  | some a, some b => some (b.val - a.val)
  | _, _ => none

/-- Which value to make whole first. Two dates that move together could be made whole forever, a day further each time, while the days between them
have an end. So a value with a wide range waits for the narrowest value or sum of values that is not whole. -/
def narrowest (t : Tab) (n x0 : Nat) : Nat × List (Int × Nat) :=
  let own := fun (x : Nat) => (x, [((1 : Int), x)])
  if (width t x0).any (· ≤ 1500) then own x0 else
  let better := fun (best : (Nat × List (Int × Nat)) × Option Int) (y : Nat) (ts : List (Int × Nat)) =>
    if (t.val[y]!).den1 then best else match width t y, best.2 with
      | some a, some b => if a < b then ((y, ts), some a) else best
      | some a, none => ((y, ts), some a)
      | none, _ => best
  let start := (List.range n).foldl (init := (own x0, width t x0)) fun best y => better best y [(1, y)]
  (t.names.fold (init := start) fun best ts y => better best y ts).1

/-- `must`: the point has to be worked out now, because these conditions are expected to fail. Otherwise alternatives with
only one side left are settled first, from the bounds alone. -/
partial def search (n : Nat) (s : S) (must : Bool := false) : R Found := do
  let g ← get
  if g.fuel = 0 then return .unknown
  set { g with fuel := g.fuel - 1 }
  let s : S := if must then s else { s with ors := refresh s.tab s.moved s.ors, moved := [] }
  let easy := !must && s.ors.any fun o => o.tf == some false || o.tg == some false
  match (if easy then .ok s.tab else s.tab.solve 5000) with
  | .error (some ms) => return .none (.farkas ms) (ms.map (·.1))
  | .error none => return .unknown
  | .ok tab =>
    let ors := refresh tab s.moved s.ors
    let s : S := { tab, ors, moved := [] }
    let unit : Option Or_ := ors.find? fun o => o.tf == some false || o.tg == some false
    let next := match unit with
      | some o => some o
      | none => ors.find? fun o => !(atPoint tab.val o.f || atPoint tab.val o.g)
    match next with
    | some o =>
      let rest := { s with ors := ors.filter (·.id != o.id) }
      let swap := o.tf == some false
      -- the side that fails at once goes first, so that its reason is known
      let first := if swap then o.f else o.g
      let second := if swap then o.g else o.f
      let (firstIsF) := swap
      let (ia, ra) ← side rest first unit.isSome
      match ra with
      | .none ca ua =>
        if !(ua.any ia.contains) then return ra
        let (ib, rb) ← side rest second
        match rb with
        | .none cb ub =>
          if !(ub.any ib.contains) then return rb
          let used := union [o.id] (union (minus ua ia) (minus ub ib))
          return .none (if firstIsF then .split o.id ia ca ib cb else .split o.id ib cb ia ca) used
        | r => return r
      | .point _ => return ra
      | .unknown =>
        let (_, rb) ← side rest second
        match rb with
        | .point _ => return rb
        | _ => return .unknown
    | none =>
      -- every condition holds at this point; are the values whole?
      match (List.range n).find? fun x => !(tab.val[x]!).den1 with
      | none => return .point (tab.val.extract 0 n)
      | some x0 =>
        let (x, ts) := narrowest tab n x0
        let v := (tab.val[x]!).floor
        let l : Lin := ⟨-v, ts⟩
        let (ia, ra) ← side s (.le l)
        match ra with
        | .none ca ua =>
          if !(ua.any ia.contains) then return ra
          let (ib, rb) ← side s (.le (l.neg.shift 1))
          match rb with
          | .none cb ub =>
            if !(ub.any ib.contains) then return rb
            return .none (.branch l (ia.headD 0) ca (ib.headD 0) cb) (union (minus ua ia) (minus ub ib))
          | r => return r
        | r => return r
where
  side (s : S) (f : Fm) (must : Bool := false) : R (List Nat × Found) := do
    let a ← add s f
    match a.st with
    | .error ms => let (c, u) := wrapCuts a.cuts (.farkas ms) (ms.map (·.1)); return (a.ids, .none c u)
    | .ok s => match ← search n s must with
      | .none c u => let (c, u) := wrapCuts a.cuts c u; return (a.ids, .none c u)
      | r => return (a.ids, r)

inductive Outcome where
  | none (c : Cert) (used : List Nat)
  | point (v : List Int)
  | unknown
deriving Inhabited

/-- `ctx` is newest first, as `check` sees it. Reports the positions of the conditions that were needed. -/
def solve (n : Nat) (ctx : List Fm) (fuel : Nat := 20000) : Outcome :=
  let go : R (List Nat × Found) := do
    let mut s : S := ⟨Tab.empty n, [], []⟩
    let mut ids : List Nat := []
    let mut cuts : List (Nat × Nat × Nat) := []
    let mut dead : Option Combo := none
    let mut ors : List (Nat × Fm × Fm) := []
    -- oldest first, so that numbers follow the order in which conditions were added
    for f in ctx.reverse do
      let i ← fresh
      ids := i :: ids
      if dead.isNone then
        match f with
        | .or f g => ors := (i, f, g) :: ors
        | .le l =>
          let (cs, r) ← addLe s i l
          cuts := cuts ++ cs
          match r with
          | .ok s' => s := s'
          | .error ms => dead := some ms
        | .ff => dead := some [(i, 1)]
        | _ => pure ()
    let t := s.tab
    s := { s with ors := ors.map fun (i, f, g) => mkOr t i f g, moved := [] }
    match dead with
    | some ms => let (c, u) := wrapCuts cuts (.farkas ms) (ms.map (·.1)); return (ids, .none c u)
    | none => match ← search n s with
      | .none c u => let (c, u) := wrapCuts cuts c u; return (ids, .none c u)
      | r => return (ids, r)
  let ((ids, r), _) := go.run ⟨0, fuel⟩
  match r with
  | .none c u => .none (c.toCert ids) (u.map ids.idxOf)
  | .point v => .point (v.toList.map (·.top))
  | .unknown => .unknown

end Eagle.Solve

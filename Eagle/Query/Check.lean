import Eagle.Query.Ask

/-!
# Testing a law, and comparing two versions of it

For people who write laws. Every finding is either a situation, which has been checked against the law, or a proof
that no such situation exists.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean

/-- A situation in words: the facts that bear on the point, and what follows from them. -/
def situation (slots : Nat → Slot) (p : Program) (vals : List Int) (about : List Nat) : Json :=
  let c := (cone p about).reverse
  let v := vals.toArray
  let one := fun i => obj [("name", (slots i).head.name), ("say", sayVal (slots i) (v.getD i 0)), ("value", showVal (slots i).ty (v.getD i 0))]
  obj [("facts", arr ((c.filter (· < p.n)).map one)),
    ("so", arr ((c.filter fun i => p.n ≤ i && (slots i).head.name != "" && !((slots i).ty == .yesno && v.getD i 0 < 1 && !about.contains i)).map one))]

def Asked.situationJson (a : Asked) (vals : List Int) (about : List Nat) : Json := situation a.slot a.prog vals about

/-- Is there any situation at all that meets `goal`? -/
def Asked.test (a : Asked) (goal : List Fm) : String × Json × Option Proof :=
  match a.settleAny goal .show_ with
  | .situation v => ("yes", a.situationJson v (goal.flatMap Fm.vars).eraseDups, none)
  | .proof uses cert => ("no", Json.null, some ⟨a.set.c.box, a.givens ++ goal, uses, cert⟩)
  | .unknown => ("unknown", Json.null, none)

def differ (x y : Lin) : Fm := .or (Q.lt ⟨x, 1⟩ ⟨y, 1⟩) (Q.lt ⟨y, 1⟩ ⟨x, 1⟩)

structure Finding where
  kind : String
  place : String
  say : String
  example_ : Json := Json.null
  proof : Option Proof := none
deriving Inhabited

def Finding.json (f : Finding) (proofs : Bool) : Json := obj [("kind", f.kind), ("where", f.place), ("say", f.say), ("example", f.example_),
  ("proof", if proofs then optJson Proof.json f.proof else Json.null)]

def Asked.testRule (a : Asked) (t : Nat) (cs : List ClauseInfo) (open_ : Bool) (top : Bool := false) : List Finding := Id.run do
  let s := a.slot t
  let live := (liveFms 0 (cs.map (·.clause)))
  let mut out : List Finding := []
  let holes := uncovered cs
  if !holes.isEmpty then
    let one := fun (h : Option Int × Option Int) => match h with
      | (none, some b) => s!"before {showDate b}" | (some x, some b) => s!"from {showDate x} to {showDate (b - 1)}" | (some x, none) => s!"from {showDate x} on" | _ => "ever"
    out := [{ kind := "no version", place := s.head.name, say := s!"no version of the rule on {s.head.pos} is given {String.intercalate ", or " (holes.map one)}" }]
  if open_ then
    -- days without a version are named above; other gaps are looked for on the days that have one
    let dated := cs.filterMap fun c => if c.rule.since.isSome || c.rule.before.isSome then c.cond.map (window c.rule) else none
    let within := if holes.isEmpty then [] else [dated.foldl (fun f g => Fm.or f g) .ff]
    match a.test (noneLive (cs.map (·.clause)) live :: within) with
    | ("yes", e, _) => out := out ++ [{ kind := "gap", place := s.head.name, say := s!"the law does not say what {s.head.pos} is in this situation", example_ := e }]
    | ("no", _, _) => pure ()
    | _ => out := out ++ [{ kind := "not settled", place := s.head.name, say := s!"whether there is a gap in {s.head.pos} could not be settled" }]
  let l := (cs.zip live)
  for (c, f) in l do
    match a.test [f] with
    | ("no", _, p) => out := out ++ [{ kind := "never applies", place := s!"{s.head.name} §{c.rule.pin}", say := s!"§{c.rule.pin} never applies: whenever its condition is met, another provision overrides it, or it cannot be met", proof := p }]
    | _ => pure ()
  -- where the highest governs, two answers are not a conflict
  let mut rest := if top then [] else l
  while !rest.isEmpty do
    match rest with
    | [] => break
    | (c, f) :: r =>
      rest := r
      for (d, g) in r do
        match c.val, d.val with
        | some x, some y =>
          if x == y then continue
          match a.test [f, g, differ x y] with
          | ("yes", e, _) => out := out ++ [{ kind := "conflict", place := s!"{s.head.name} §{c.rule.pin} and §{d.rule.pin}", say := s!"§{c.rule.pin} and §{d.rule.pin} both apply and give different answers", example_ := e }]
          | ("no", _, _) => pure ()
          -- the amounts may be what makes it hard; often the two can never apply together
          | _ => if (a.test [f, g]).1 == "no" then continue else out := out ++ [{ kind := "not settled", place := s!"{s.head.name} §{c.rule.pin} and §{d.rule.pin}", say := s!"whether §{c.rule.pin} and §{d.rule.pin} can both apply and give different answers could not be settled" }]
        | _, _ => pure ()
  return out

where
  /-- the part of the condition that says when the clause is in force -/
  window (r : Rule) (n : Node) : Fm := match r.cond, n with
    | some _, .and w _ => w.fm
    | _, n => n.fm

/-- Pairs of cases where the one that looks at least as strong came out lower. -/
def clashes (ws : List (Nat × Bool)) (ps : List PastInfo) : List (PastInfo × PastInfo) :=
  ps.flatMap fun p => ps.filterMap fun q =>
    let atLeast := (ws.zip (p.vals.zip q.vals)).all fun ((_, up), (x, y)) => if up then x ≤ y else y ≤ x
    let still := fun (x : PastInfo) => x.sway == .binds || x.sway == .elsewhere
    let above := p.ruling.court.above p.whose q.ruling.court || q.ruling.court.above p.whose p.ruling.court
    if atLeast && q.out < p.out && p.past.floors && q.past.ceils && still p && still q && !above then some (p, q) else none

def Asked.testSlot (a : Asked) (t : Nat) : List Finding :=
  let s := a.slot t
  match s.kind with
  | .rule cs d => a.testRule t cs d.isNone
  | .most _ _ _ _ cs d => a.testRule t cs d.isNone true
  | .duty _ _ cs d b =>
    a.testRule t cs d.isNone ++ (match a.test [.yes t, (Fm.yes b).neg] with
      | ("no", _, p) => match a.test [.yes t] with
        | ("yes", e, _) => [{ kind := "cannot be kept", place := s.head.name, say := s!"whenever {s.head.pos}, it is impossible to comply", example_ := e, proof := p }]
        | _ => []
      | _ => [])
  | .judge _ _ _ ws ps => (clashes ws ps).map fun (p, q) =>
      let title := fun (x : PastInfo) => (a.src s.law x.past.src).title
      if p.sway == .elsewhere || q.sway == .elsewhere then
        { kind := "courts differ", place := s.head.name,
          say := s!"{title q} ({(a.src s.law q.past.src).court}) was at least as strong on every factor as {title p} ({(a.src s.law p.past.src).court}), but came out lower ({showVal s.ty q.out} against {showVal s.ty p.out}); no single rule follows both, so it depends on the court" }
      else
      { kind := "cases disagree", place := s.head.name,
        say := s!"{title q} was at least as strong on every factor as {title p}, but came out lower ({showVal s.ty q.out} against {showVal s.ty p.out}); neither binds the other" }
  | _ => []

/-- Do the lines of a schedule fit together? If each begins with what the one before it reaches, `Brackets.joins_smooth` gives `Smooth`,
and with it `Brackets.program_mono` and `Brackets.no_cliff` for every amount. -/
def Asked.testSchedule (a : Asked) (s : Brackets.Sched) : List Finding × Json := Id.run do
  let h := (a.slot s.slot).head
  let mut out : List Finding := []
  let mut ps : List Proof := []
  let mut open_ := false
  let mut prev := s.first
  for (b, f) in s.rest.zip (Brackets.joins s.first s.rest) do
    let reach := prev.base.add ((b.over.sub prev.over).scale prev.rate)
    let at_ := match b.over.ts with | [] => s!" of {showVal .money b.over.k}" | [(_, i)] => s!" `{(a.slot i).head.name}`" | _ => ""
    let by_ := if (reach.sub b.base).ts.isEmpty then " by " ++ showVal .money (((reach.sub b.base).k.natAbs / s.q : Nat) : Int) else ""
    match a.test [f.neg] with
    | ("no", _, p) => ps := ps ++ p.toList
    | _ =>
      let mut found := false
      for (kind, say, g) in [("limits out of order", s!"the limit{at_} can be below the one before it", Q.lt ⟨b.over, 1⟩ ⟨prev.over, 1⟩),
          ("drop", s!"over the limit{at_}, {h.pos} falls{by_}: more can owe less", Q.lt ⟨b.base, 1⟩ ⟨reach, 1⟩),
          ("jump", s!"over the limit{at_}, {h.pos} jumps{by_}: one cent more can cost more than its rate", Q.lt ⟨reach, 1⟩ ⟨b.base, 1⟩)] do
        match a.test [g] with
        | ("yes", e, _) => out := out ++ [{ kind, place := h.name, say, example_ := e }]; found := true
        | _ => pure ()
      if !found then open_ := true
    prev := b
  let top := (s.rest.foldl (fun n b => max n b.rate) s.first.rate : Nat)
  let rate := let t := top * 10000 / s.q; if t % 100 == 0 then s!"{t / 100} percent" else s!"{t / 100}.{if t % 10 == 0 then toString (t % 100 / 10) else (if t % 100 < 10 then "0" else "") ++ toString (t % 100)} percent"
  let fits := out.isEmpty && !open_
  return (out, obj [("name", h.name), ("fits", fits), ("top", rate), ("lines", (s.rest.length + 1 : Nat)),
    ("say", if fits then s!"{h.pos}: the lines fit together. More never owes less, and what is added never costs more than {rate} of it, before rounding"
      else if out.isEmpty then s!"{h.pos}: whether the lines fit together could not be settled" else s!"{h.pos}: the lines do not fit together"),
    ("proofs", arr (ps.map (·.json)))])

/-! ## Acts that are permitted, required and prohibited -/

/-- An act that a duty or a right is about: who says so, whether it must be done or must not, and the act. `must be done: not x` prohibits x. -/
def Asked.demand (a : Asked) (t : Nat) : Option (Bool × Node) := match (a.slot t).kind with
  | .duty must act .. => match act with | .not n => some (!must, n) | n => some (must, n)
  | _ => none

/-- The act that a power, a permission or an exemption allows. -/
def Asked.allowed (a : Asked) (t : Nat) : Option Node := match (a.slot t).elem with
  | some i => if i.elem = .right then none else i.act
  | none => none

/-- It is so because the law says so, not because the law is silent and anything could be. -/
def Asked.said (a : Asked) (t : Nat) : List Fm := .yes t :: match rulesOf (a.slot t) with
  | some (cs, none, _) => [(noneLive (cs.map (·.clause)) (liveFms 0 (cs.map (·.clause)))).neg]
  | _ => []

/-- `t` allows or requires the act `x`, and `d` prohibits the act `y`. Is there a situation in which both speak of one act?

First a situation in which both apply and both acts are done. Then the facts on which it depends that the two apply are held as they are there.
If the first act cannot be done without the second, whoever does it breaks the prohibition: that is proved. An allowed act is
also one with the prohibited act if the prohibition looks at nothing else: “up to 10 days” and “not more than 5 days”. A prohibition that looks at
something more (“may drive”, “must not drive drunk”) only limits what is allowed, and is no conflict. With `leaves`, `d` is a duty to do
something and `y` is leaving it undone; then only what is proved counts: whoever does what `t` allows breaks that duty. -/
def Asked.testAct (a : Asked) (t : Nat) (x : Node) (must : Bool) (d : Nat) (y : Node) (leaves := false) : List Finding := Id.run do
  let facts := fun (vs : List Nat) => (cone a.prog vs).filter (· < a.prog.n)
  let of_ := facts (Fm.vars x.fm)
  let no := facts (Fm.vars y.fm)
  let near := no.any of_.contains
  -- what the law takes for granted can tie two facts to each other
  let tied := a.givens.foldl (init := of_) fun reach _ => (a.givens.map fun g => facts (Fm.vars g)).foldl (init := reach) fun reach g => if g.any reach.contains then (reach ++ g).eraseDups else reach
  if !no.any tied.contains then return []
  let place := s!"{(a.slot t).head.name} and {(a.slot d).head.name}"
  let (this, that) := (condText a.names (nodeCond x), condText a.names (nodeCond y))
  let act := if leaves then s!"permitted: {this}; prohibited, because a duty says otherwise: {that}" else if this == that then this else s!"{if must then "required" else "permitted"}: {this}; prohibited: {that}"
  let open_ : Finding := { kind := "not settled", place, say := s!"whether one act can be {if must then "required" else "permitted"} by {(a.slot t).head.name} and prohibited by {(a.slot d).head.name} at once could not be settled" }
  let on := a.said t ++ a.said d
  match a.settleAny (on ++ [x.fm, y.fm]) .show_ with
  | .proof .. => return []
  | .unknown => return if near then [open_] else []
  | .situation v =>
    let when_ := facts [t, d]
    let held := (when_.filter (!of_.contains ·)).map fun i => Fm.eql (.var i) (.const (v.getD i 0))
    let goal := on ++ held ++ [x.fm, y.fm.neg]
    let found := fun (p : Option Proof) =>
      let both := s!"{(a.slot t).head.pos}, and {(a.slot d).head.pos}"
      [({ kind := if must then "required and prohibited" else "permitted and prohibited", place, proof := p, example_ := a.situationJson v (t :: d :: Fm.vars x.fm).eraseDups,
          say := if must then s!"one act must be done and must not be done ({act}): {both}. In this situation nobody can keep both"
            else s!"one act is permitted and prohibited ({act}): {both}. In this situation both apply" } : Finding)]
    match a.settleAny goal .proof with
    | .proof uses cert =>
      -- a prohibition that is broken here whatever is done is not in conflict with `t`
      if this != that && (a.settleAny (a.said d ++ held ++ [y.fm.neg]) matches .proof ..) then return []
      return found (some ⟨a.set.c.box, a.givens ++ goal, uses, cert⟩)
    | r =>
      if !must && !leaves && near && no.all fun i => of_.contains i || when_.contains i then return found none
      return if near && r matches .unknown then [open_] else []

/-- Every pair of an act that is allowed or required and one that is prohibited, if one of the two is in the law that is checked. -/
def Asked.testActs (a : Asked) (me : Nat) : List Finding :=
  let ts := (List.range a.slots.size).filter fun i => a.prog.n ≤ i
  let demands := ts.filterMap fun t => (a.demand t).map (t, ·)
  let bans := demands.filterMap fun (t, must, n) => if must then none else some (t, n)
  let acts := (ts.filterMap fun t => (a.allowed t).map (t, false, ·)) ++ demands.filterMap fun (t, must, n) => if must then some (t, true, n) else none
  let mine := fun (t d : Nat) => (a.slot t).law == me || (a.slot d).law == me
  acts.flatMap fun (t, must, x) =>
    (bans.flatMap fun (d, y) => if mine t d then a.testAct t x must d y else []) ++
    if must then [] else demands.flatMap fun (d, need, y) => if need && mine t d then a.testAct t x false d (.not y) true else []

/-- The same laws with complete lists of one, two and no members. -/
def Asked.concrete (a : Asked) : List Asked :=
  let groups := (a.set.docs.flatMap fun d => d.law.items.filterMap fun | .each g .. => some g | _ => none).eraseDups
  if groups.isEmpty then [] else [1, 2, 0].filterMap fun n =>
    (compileDocs a.set.docs { a.set.c.view with lists := groups.map fun g => ⟨g, List.replicate n "", false⟩ }).toOption.map fun s => mkAsked s []

/-- Each claim of the law, with whether it is true in every situation. A claim that is proved holds for lists of every length
(`Lists.open_covers`). One that fails only for a total of members who are not named is tried again with real lists. -/
def Asked.claims (a : Asked) (proofs : Bool) : List Json :=
  (a.set.c.claims.filter (·.law + 1 == a.set.docs.length)).map fun cl =>
    let goal := (match cl.hyp with | some h => [h.fm] | none => []) ++ [cl.concl.fm.neg]
    let (r, e, p) := a.test goal
    let (r, e) := if r != "yes" then (r, e) else match a.concrete with
      | [] => (r, e)
      | bs => (bs.findSome? fun b => (b.set.c.claims.find? fun c => c.law == cl.law && c.item == cl.item).bind fun c =>
          match b.test ((match c.hyp with | some h => [h.fm] | none => []) ++ [c.concl.fm.neg]) with
          | ("yes", e, _) => some ("yes", e) | _ => none).getD ("unknown", Json.null)
    obj [("id", cl.id), ("text", cl.text), ("status", if r == "no" then "proved" else if r == "yes" then "false" else "not settled"),
      ("example", e), ("proof", if proofs then optJson Proof.json p else Json.null)]

/-- Everything that can be said about the law without facts. -/
def check (s : Set_) (proofs : Bool) : Json :=
  let a := mkAsked s []
  let me := s.docs.length - 1
  let ts := (List.range a.slots.size).filter fun i => a.prog.n ≤ i && (a.slot i).law == me
  let sch := (s.c.schedules.filter fun x => (a.slot x.slot).law == me).map a.testSchedule
  let findings := ts.flatMap a.testSlot ++ a.testActs me ++ sch.flatMap (·.1)
  obj [("law", lawHead (s.docs.getD me default)), ("findings", arr (findings.map (·.json proofs))), ("claims", arr (a.claims proofs)),
    ("schedules", some? (sch.map fun (_, j) => if proofs then j else j.setObjVal! "proofs" Json.null)),
    ("omits", some? ((s.docs.getD me default).law.items.filterMap fun i => match i with | .omits t => some (Json.str t) | _ => none))]

/-! ## Comparing two versions -/

def Lin.ren (f : Nat → Nat) (l : Lin) : Lin := l.ts.foldl (fun z (c, v) => z.add ⟨0, [(c, f v)]⟩) ⟨l.k, []⟩
def Fm.ren (f : Nat → Nat) : Fm → Fm
  | .tt => .tt | .ff => .ff | .le l => .le (Lin.ren f l)
  | .and g h => .and (Fm.ren f g) (Fm.ren f h) | .or g h => .or (Fm.ren f g) (Fm.ren f h)
def Step.ren (f : Nat → Nat) : Step → Step
  | .rule cs d => .rule (cs.map fun c => ⟨Fm.ren f c.cond, c.val.map (Lin.ren f), c.over⟩) (d.map (Lin.ren f))
  | .judge bs => .judge (bs.map fun b => ⟨Fm.ren f b.guard, b.lower, Lin.ren f b.bound⟩)
  | .mul a b => .mul (Lin.ren f a) (Lin.ren f b) | .round r q a => .round r q (Lin.ren f a)
  | .min a b => .min (Lin.ren f a) (Lin.ren f b) | .max a b => .max (Lin.ren f a) (Lin.ren f b)
  | .plusMonths a b => .plusMonths (Lin.ren f a) (Lin.ren f b) | .monthsBetween a b => .monthsBetween (Lin.ren f a) (Lin.ren f b)

/-- Both versions side by side over the same facts. Calculations that are the same in both are one step, and so are rules and questions for a
court that also have the same name. -/
structure Pair where
  prog : Program
  box : List Iv
  givens : List Fm
  slots : Array Slot
  old : Array Nat
  new : Array Nat
deriving Inhabited

def pair (x y : Compiled) : Pair := Id.run do
  let nx := x.prog.n; let ny := y.prog.n
  let sx := x.slots.toArray; let sy := y.slots.toArray
  let mut facts : Array Slot := sx.extract 0 nx
  let mut mapY : Array Nat := #[]
  for i in List.range ny do
    let s := sy.getD i default
    match (facts.extract 0 nx).findIdx? fun t => t.head.name == s.head.name && t.ty == s.ty with
    | some j => mapY := mapY.push j
    | none => mapY := mapY.push facts.size; facts := facts.push s
  let n := facts.size
  let mut mapX : Array Nat := (List.range nx).toArray
  let mut slots := facts
  let mut steps : Array Step := #[]
  for (s, k) in x.prog.steps.zip (List.range x.prog.steps.length) do
    let m := mapX
    steps := steps.push (Step.ren (fun v => m.getD v 0) s)
    mapX := mapX.push slots.size
    slots := slots.push (sx.getD (nx + k) default)
  for (s, k) in y.prog.steps.zip (List.range y.prog.steps.length) do
    let m := mapY
    let t := Step.ren (fun v => m.getD v 0) s
    -- a court can decide two questions with the same limits differently, and two rules that read alike can come out differently where they are
    -- silent or contradict themselves: they are one thing in both versions only if they have the same name
    let name := (sy.getD (ny + k) default).head.name
    match (List.range steps.size).find? fun j => steps.getD j default == t && (!(t matches .judge _ | .rule ..) || (slots.getD (n + j) default).head.name == name) with
    | some j => mapY := mapY.push (n + j)
    | none =>
      steps := steps.push t
      mapY := mapY.push slots.size
      slots := slots.push (sy.getD (ny + k) default)
  let bx := x.box; let by_ := y.box
  let box := (List.range n).map fun i => if i < nx then bx.getD i .top else match mapY.findIdx? (· == i) with | some j => by_.getD j .top | none => .top
  let (mx, my) := (mapX, mapY)
  let gx := x.givens.map fun (_, g) => Fm.ren (fun v => mx.getD v 0) g.fm
  let gy := y.givens.map fun (_, g) => Fm.ren (fun v => my.getD v 0) g.fm
  return ⟨⟨n, steps.toList⟩, box, (gx ++ gy).eraseDups, slots, mapX, mapY⟩

/-- What a step allows its value to be, said of value `w`. -/
def Step.allows (w : Nat) : Step → Fm
  | .rule cs d => ruleFm w cs d
  | .judge bs => bs.foldr (fun b f => .and (.or b.guard.neg (if b.lower then .leq b.bound (.var w) else .leq (.var w) b.bound)) f) .tt
  | _ => .ff

/-- Can value `lo` come out below value `hi` because the versions differ? Where a version is silent or contradicts itself it allows several
values, and two of them that differ are no change if both versions allow both. So one of the two has to be ruled out by the other version.
The answer comes with the goal that it is about. -/
def Pair.differ (p : Pair) (dates : List Nat) (lo hi : Nat) : Ans × List Fm :=
  let goal := [Q.lt ⟨.var lo, 1⟩ ⟨.var hi, 1⟩]
  let ask := fun (g : List Fm) => decideGoal p.prog p.box (p.givens ++ g) dates 6000 .show_
  let n := p.prog.n
  let both := (List.range p.prog.steps.length).filterMap fun k => if p.old.contains (n + k) && p.new.contains (n + k) then some (n + k) else none
  -- with the same facts, and the same values for what both versions share
  let real := fun (v : List Int) =>
    let at_ := fun (i : Nat) => Lin.const (v.getD i 0)
    let box := (List.range n).map fun i => Iv.point (v.getD i 0)
    let not_ := fun (x y : Nat) => decideGoal p.prog box (p.givens ++ both.map (fun i => Fm.eql (.var i) (at_ i)) ++ [.eql (.var x) (at_ y)]) dates 6000 .proof matches .proof ..
    not_ lo hi || not_ hi lo
  match ask goal with
  | .proof us c => (.proof us c, goal)
  | first =>
    if (match first with | .situation v => real v | _ => false) then (first, goal) else
    let step := fun (i : Nat) => p.prog.steps.getD (i - n) default
    let strict := goal ++ [.or (Step.allows hi (step lo)).neg (Step.allows lo (step hi)).neg]
    match ask strict with
    | .situation v => (if real v then .situation v else .unknown, strict)
    | r => (r, strict)

/-- For every conclusion that both versions have: can it come out differently, and which way? -/
def compare (x y : Set_) (proofs : Bool) : Json :=
  let p := pair x.c y.c
  let dates := (List.range p.slots.size).filter fun i => (p.slots.getD i default).ty == .date
  let slot := fun i => p.slots.getD i default
  let named := fun (c : Compiled) => (numbered c.slots 0).filter fun (i, s) => c.prog.n ≤ i && s.head.name != "" && !(s.kind matches .breach _)
  let old := named x.c; let new := named y.c
  let rows := old.filterMap fun (i, s) => (new.find? fun (_, t) => t.head.name == s.head.name).map fun (j, t) =>
    let a := p.old.getD i 0; let b := p.new.getD j 0
    if s.ty != t.ty then obj [("name", s.head.name), ("phrase", s.head.pos), ("same", false), ("say", "it is a different kind of value now")]
    else if a == b then obj [("name", s.head.name), ("phrase", s.head.pos), ("same", true)]
    else
      let (up, upGoal) := p.differ dates a b; let (down, downGoal) := p.differ dates b a
      -- a value that the law leaves free must not be told as if the law gave it
      let said := fun (v : List Int) (i : Nat) => match p.prog.steps.getD (i - p.prog.n) default with
        | .rule cs d =>
          let env := v.toArray
          let vals := ((cs.zip (liveAt env 0 cs)).filterMap fun (c, on) => if on then c.val.map (linAt env) else none).eraseDups
          if vals.isEmpty && d.isNone then s!"the law does not say what {(slot i).head.pos} is"
          else if vals.length > 1 then s!"the law contradicts itself: {String.intercalate ", and " (vals.map (sayVal (slot i)))}"
          else sayVal (slot i) (v.getD i 0)
        | _ => sayVal (slot i) (v.getD i 0)
      let show_ := fun (r : Ans) => match r with
        | .situation v => obj [("old", said v a), ("new", said v b),
            ("facts", (situation slot p.prog v [a, b]).getObjValD "facts")]
        | _ => Json.null
      let pr := fun (r : Ans) (goal : List Fm) => match r with
        | .proof us c => if proofs then (⟨p.box, p.givens ++ goal, us, c⟩ : Proof).json else Json.null
        | _ => Json.null
      let w := fun (r : Ans) => match r with | .situation _ => "yes" | .proof _ _ => "never" | .unknown => "not settled"
      obj [("name", s.head.name), ("phrase", s.head.pos), ("same", (up matches .proof ..) && (down matches .proof ..)),
        ("more", w up), ("less", w down), ("moreExample", show_ up), ("lessExample", show_ down),
        ("moreProof", pr up upGoal), ("lessProof", pr down downGoal)]
  -- whose right it is and what it is about are no part of the condition, so they are compared as words
  let told := fun (c : Compiled) (sl : Slot) => (sl.elem.map fun (i : ElemInfo) =>
    let act : String := match i.act with | some n => s!", {if i.elem = .right then "must" else "may"} be done: {condText (proseNames (heads (c.laws.flatMap Law.items))) (nodeCond n)}" | none => ""
    i.title ++ act : Option String)
  let rows := rows.map fun r =>
    let find := fun (c : Compiled) (l : List (Nat × Slot)) => (l.find? fun p => (r.getObjValD "name") == Json.str p.2.head.name).bind fun p => told c p.2
    let (was, now) := (find x.c old, find y.c new)
    if was == now then r else r.mergeObj (obj [("same", false), ("was", was.getD "no right, power or the like"), ("now", now.getD "no right, power or the like")])
  let gone := old.filter fun (_, s) => !new.any fun (_, t) => t.head.name == s.head.name
  let added := new.filter fun (_, s) => !old.any fun (_, t) => t.head.name == s.head.name
  obj [("old", lawHead (x.docs.getLastD default)), ("new", lawHead (y.docs.getLastD default)), ("conclusions", arr rows),
    ("gone", some? (gone.map fun (_, s) => Json.str s.head.name)), ("added", some? (added.map fun (_, s) => Json.str s.head.name)),
    ("program", if proofs then progJson p.prog else Json.null)]

end Eagle.Query

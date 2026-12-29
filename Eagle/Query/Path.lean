import Eagle.Query.Check
import Eagle.Core.Cause

/-!
# Plans over time

A company's plan is a list of dated events. After each one, every duty is worked out again; facts that count "within
any N days" are added up over a moving window. For the first breach the engine says which events cause it, how far the
plan was from the line before, and the first day on which the last event could happen without a breach of that duty.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean

structure Event where
  /-- its place in the plan as given; two events may be alike in everything else -/
  id : Nat
  day : Int
  label : String
  set : List (Nat × Iv)
  add : List (Nat × Int)
deriving Inhabited

def windowOf (s : Set_) (i : Nat) : Option Nat := match (s.c.slots.getD i default).kind with | .fact o _ => o | _ => none

/-- The facts on a day, after the events so far. `start` is the day that the facts given at the beginning speak of: a total that
was given for a window of days runs out within that window, and until then nobody has said how much of it is left. -/
def factsOn (s : Set_) (base : List (Nat × Iv)) (evs : List Event) (start day : Int) : List (Nat × Iv) :=
  let evs := evs.filter (·.day ≤ day)
  let touched := (evs.flatMap fun e => e.set.map (·.1) ++ e.add.map (·.1)).eraseDups
  let given_ := fun (i : Nat) => (base.find? (·.1 == i)).map (·.2)
  let range := fun (i : Nat) => (s.c.slots.getD i default).ty.range
  let sum := fun (i : Nat) (es : List Event) => es.foldl (fun n e => n + ((e.add.filter (·.1 == i)).map (·.2)).sum) (0 : Int)
  let one := fun (i : Nat) => match windowOf s i with
    | some n =>
      let before := (given_ i).getD (.point 0)
      let left := if day ≤ start then before else if start + n ≤ day then .point 0 else ⟨some (min 0 (before.lo.getD 0)), before.hi⟩
      (i, Iv.add left (.point (sum i (evs.filter fun e => day - (n : Int) < e.day))))
    | none =>
      -- the last `set`, and what was added since
      let k := evs.length - ((evs.reverse.findIdx? fun e => e.set.any (·.1 == i)).getD evs.length)
      let from_ := if k = 0 then (given_ i).getD (range i) else (((evs.getD (k - 1) default).set.find? (·.1 == i)).map (·.2)).getD (range i)
      (i, Iv.add from_ (.point (sum i (evs.drop (if k = 0 then 0 else k - 1)))))
  -- unless something else is given, the version of the law is the one in force on that day
  let version := (s.c.dated.filter fun i => i < s.c.prog.n && !touched.contains i && !base.any (·.1 == i)).map fun i => (i, Iv.point day)
  let rolling := (base.filter fun (i, _) => (windowOf s i).isSome).map (·.1)
  (base.filter fun (i, _) => !touched.contains i && !rolling.contains i) ++ (touched ++ rolling.filter (!touched.contains ·)).map one ++ version

def duties (s : Set_) : List (Nat × Nat) := (numbered s.c.slots 0).filterMap fun (i, sl) => match sl.kind with | .duty _ _ _ _ b => some (i, b) | _ => none

/-- Something on the way to this value comes from a law that does not speak of this day. -/
def Asked.outside (a : Asked) (b : Nat) : Bool := !a.set.off.isEmpty && (cone a.prog [b]).any fun v => a.set.off.contains (a.slot v).law && a.prog.n ≤ v

/-- 1: broken, 0: not broken, -1: open. -/
def Asked.broken (a : Asked) (b : Nat) : Int := if a.outside b then -1 else match (a.iv b).isPoint with
  | some x => if x ≥ 1 then 1 else 0
  | none => match a.prove [.yes b], a.prove [(Fm.yes b).neg] with
    | some _, _ => 0
    | _, some _ => 1
    | _, _ => -1

/-- A plan that is being followed. -/
structure Plan where
  set : Set_
  base : List (Nat × Iv)
  start : Int
deriving Inhabited

/-- The plan with these events, in order. A count over some days that nobody gave starts at nothing, also in a world in which none of
its events happens. -/
def Plan.of (s : Set_) (base : List (Nat × Iv)) (evs : List Event) : Plan :=
  let new := (evs.flatMap fun e => e.add.map (·.1)).eraseDups.filter fun i => (windowOf s i).isSome && !base.any (·.1 == i)
  ⟨s, base ++ new.map fun i => (i, .point 0), (evs.map (·.day)).headD 0⟩

/-- It rests on one fact, and that is a date. -/
def Asked.dayOnly (a : Asked) (f : Fm) : Bool := match (cone a.prog (Fm.vars f)).filter (· < a.prog.n) with
  | [v] => (a.slot v).ty == .date
  | _ => false

/-- What a law takes for granted (“this file has the rates for 2026 and 2027”) and what is not so on this day, with the law.
Only what is said of one date counts: that is how a file says for which time it holds. Anything else that is not so, such as wages paid
before the job ended, or more people laid off than there are, is a mistake in the facts. -/
def Asked.unmet (a : Asked) : List (Nat × String) :=
  (a.set.c.givens.zip a.set.c.givenBy).filterMap fun ((t, n), l) => if a.dayOnly n.fm && n.fm.tri a.box' == .no then some (l, t) else none

/-- The laws on a day. A law that takes something for granted that is not so then says nothing about that day; the others still do. -/
def Plan.at_ (p : Plan) (evs : List Event) (day : Int) : Asked :=
  let a := mkAsked p.set (factsOn p.set p.base evs p.start day)
  let off := (a.unmet.map (·.1)).eraseDups
  if off.isEmpty then a else
  let kept := (a.set.c.givens.zip a.set.c.givenBy).filter fun (_, l) => !off.contains l
  { a with set := { a.set with off, c := { a.set.c with givens := kept.map (·.1), givenBy := kept.map (·.2) } } }

def Plan.breaks (p : Plan) (evs : List Event) (day : Int) (b : Nat) : Bool := (p.at_ evs day).broken b == 1

/-- Is the duty surely kept on the day of every event? -/
def Plan.fine (p : Plan) (evs : List Event) (b : Nat) : Bool :=
  (evs.map (·.day)).eraseDups.all fun d => (p.at_ evs d).broken b == 0

/-- By day; events of one day stay in the order in which the plan names them. -/
def sortEvents (evs : List Event) : List Event := evs.mergeSort fun x y => x.day < y.day || (x.day == y.day && x.id ≤ y.id)

/-- Why no answer can be given for a day: the facts of that day cannot all be right. -/
def Plan.trouble (p : Plan) (evs : List Event) (day : Int) : Option String :=
  let facts := factsOn p.set p.base evs p.start day
  match facts.find? fun (i, v) => let w := v.meet (p.set.c.slots.getD i default).ty.range; w.lo.any fun l => w.hi.any (· < l) with
  | some (i, v) => some s!"on {showDate day}, {(p.set.c.slots.getD i default).head.pos} would be {showIv (p.set.c.slots.getD i default).ty v}, which is not possible"
  | none => match (p.at_ evs day).impossible with
    | some j => some s!"on {showDate day}, {(j.getObjValD "error").getStr?.toOption.getD "these facts cannot all be right"}"
    | none => none

/-- From which day on would `last` break no rule? What holds on the day of an event depends on the moved event only through the
order of the days and through the windows, so it can change only on the days in `turns`; between two of them it stays. All of them
are looked at, so the answer speaks of every later day. If the law itself changes with the day, only single days are
tried, and the answer is the first that will do. -/
def Plan.wayOut (p : Plan) (evs : List Event) (last : Event) (b : Nat) : Option (Int × Bool) :=
  let others := evs.filter (·.id != last.id)
  let good := fun (d : Int) => let moved := sortEvents ({ last with day := d } :: others)
    p.fine moved b && (moved.map (·.day)).eraseDups.all fun d => (p.trouble moved d).isNone
  if p.set.c.dated.any fun i => !p.base.any (·.1 == i) then
    (((List.range 400).map fun (k : Nat) => last.day + 1 + (k : Int)).find? good).map (·, false)
  else
    let ns := ((List.range p.set.c.prog.n).filterMap (windowOf p.set)).eraseDups
    let turns := (last.day + 1) :: ((p.start :: others.map (·.day)).eraseDups.flatMap fun d => d :: (d + 1) :: (ns.map Int.ofNat).flatMap fun n => [d + n, d + n + 1, d - n, d - n + 1])
    let turns := ((turns.filter (last.day < ·)).mergeSort (· ≥ ·)).eraseDups
    ((turns.takeWhile good).getLast?).map (·, true)

/-! ## Causes -/

/-- The question of `Cause`: the law, the facts that a set of events leaves on this day, and the breach. -/
def Plan.setting (p : Plan) (evs : List Event) (day : Int) (b : Nat) : Cause.Setting where
  law := p.set.c.prog
  givens := (p.at_ evs day).givens
  box := fun ids => (p.at_ (evs.filter fun e => ids.contains e.id) day).box
  harm := .yes b

/-- A certificate that with these events there is a breach, or that there is none. -/
def Plan.case (p : Plan) (evs : List Event) (day : Int) (b : Nat) (ids : List Nat) (harm : Bool) : Option Cause.Case :=
  let a := p.at_ (evs.filter fun e => ids.contains e.id) day
  -- in a world that the laws do not speak of, everything would follow
  if a.set.off != (p.at_ evs day).set.off || a.impossible.isSome then none else
  match a.settleGoal [if harm then (Fm.yes b).neg else .yes b], a.settleGoal [] .exists_ with
  | .proof uses cert, .situation seen => some ⟨ids, harm, uses, cert, seen⟩
  | _, _ => none

structure Causes where
  /-- sets of events that were enough, with nothing in them that was not needed -/
  sets : List (List Nat) := []
  /-- without this event alone, no breach -/
  butFor : List Nat := []
  /-- every set was looked at, and none stayed open -/
  every : Bool := false
  cases : List Cause.Case := []
deriving Inhabited

/-- The causes of a breach on `day`. The search proposes; only what `Cause.isMinimal` and `Cause.isButFor` accept is said. `one` is a set
that is enough, for plans with too many events to look at every set. -/
def Plan.causes (p : Plan) (evs : List Event) (day : Int) (b : Nat) (one : List Nat) : Causes := Id.run do
  let evs := evs.filter (·.day ≤ day)
  let all := evs.map (·.id)
  let st := p.setting evs day b
  let deps := cone p.set.c.prog [b]
  -- an event that no rule on the way to this breach looks at is in no smallest set
  let some_ := (evs.filter fun e => (e.set.map (·.1) ++ e.add.map (·.1)).any deps.contains).map (·.id)
  let mut out : Causes := {}
  let whole := (p.case evs day b all true).toList
  for e in all do
    let cs := whole ++ (p.case evs day b (Cause.without e all) false).toList
    if Cause.isButFor st cs all e then out := { out with butFor := out.butFor ++ [e], cases := out.cases ++ cs.filter fun c => !out.cases.any fun d => d.set == c.set && d.harm == c.harm }
  let few := some_.length ≤ 8
  let mut open_ := false
  for T in (if few then (Cause.parts some_).mergeSort (fun x y => x.length ≤ y.length) else [one]) do
    -- a set that holds a smaller one that is enough is not minimal
    if out.sets.any fun S => S.all T.contains then continue
    let mine := evs.filter fun e => T.contains e.id
    -- nothing can be said of a world that cannot be, so it is not said that every set was looked at
    if (p.trouble mine day).isSome then open_ := true; continue
    match (p.at_ mine day).broken b with
    | 0 => pure ()
    | 1 =>
      let ps := Cause.parts T
      let cs := if T.length ≤ 6 then ps.flatMap fun S => (p.case evs day b S (S == T)).toList else []
      if Cause.isMinimal st cs T then
        out := { out with sets := out.sets ++ [T], cases := out.cases ++ cs.filter fun c => !out.cases.any fun d => d.set == c.set && d.harm == c.harm }
      else open_ := true
    | _ => open_ := true
  return { out with every := few && !open_ }

def path (s : Set_) (base : List (Nat × Iv)) (evs : List Event) (only : List Nat) (proofs : Bool := false) : Json := Id.run do
  let evs := sortEvents evs
  let ds := (duties s).filter fun (d, _) => only.isEmpty || only.contains d
  let days := (evs.map (·.day)).eraseDups
  let plan : Plan := .of s base evs
  for day in days do
    if let some t := plan.trouble evs day then return obj [("error", t)]
  -- a count that nobody gave starts at nothing, and the answer says so
  let assumed := ((evs.flatMap fun e => e.add.map (·.1)).eraseDups.filter fun i => (windowOf s i).isSome && !base.any (·.1 == i)).map fun i =>
    obj [("name", (s.c.slots.getD i default).head.name), ("say", s!"before {showDate plan.start}, nothing counts towards {(s.c.slots.getD i default).head.pos}")]
  let outside := days.flatMap fun day => (plan.at_ evs day).set.off.flatMap fun l =>
    ((mkAsked s (factsOn s plan.base evs plan.start day)).unmet.filter (·.1 == l)).map fun (_, t) =>
      let d := (s.docs.getD l default).law
      obj [("on", isoDate day), ("law", d.id), ("say", s!"on {showDate day}, the facts are outside what “{d.title}” takes for granted: {t}. What rests on it is left open")]
  let mut lines : List Json := []
  let mut done : List Nat := []
  let mut breaches : List Json := []
  let mut open_ : List (Nat × Json) := []
  for day in days do
    let a := plan.at_ evs day
    let here := evs.filter (·.day == day)
    let touched := (here.flatMap fun e => e.set.map (·.1) ++ e.add.map (·.1)).eraseDups
    let mut states : List Json := []
    let of_ := fun (d : Nat) => ("element", match (a.slot d).elem with | some i => Json.str i.title | none => Json.null)
    for (d, b) in ds do
      let st := a.broken b
      let word := match st with
        | 1 => "broken" | 0 => (if (a.iv d).isPoint == some 0 then "does not apply" else "kept") | _ => "open"
      -- how near the line is
      let near := if st == 0 then match a.why (Fm.yes b).neg with
          | some w => (a.changes (Fm.yes b).neg w.premises).filter fun c => a.prog.n > c.v
          | none => []
        else []
      states := states ++ [obj [("duty", (a.slot d).head.name), ("phrase", (a.slot d).head.pos), of_ d, ("state", word),
        ("say", match st with | 1 => s!"{(a.slot d).head.pos}, and this plan does not{if (a.slot d).elem.isSome then " honor it" else ""}" | 0 => (if (a.iv d).isPoint == some 0 then Head.no (a.slot d).head else s!"{(a.slot d).head.pos}, and this plan {if (a.slot d).elem.isSome then "honors it" else "does"}") | _ => s!"it is open whether the rule that {(a.slot d).head.pos} is broken"),
        ("line", some? (near.map a.changeJson))]]
      if st == -1 && !open_.any (·.1 == b) then
        open_ := open_ ++ [(b, obj [("duty", (a.slot d).head.name), ("say", (a.slot d).head.pos), of_ d, ("on", isoDate day), ("date", showDate day),
          ("needs", some? ((a.needs b (a.range b).ends).map (a.needJson b)))])]
      if st == 1 && !done.contains b then
        done := b :: done
        let upTo := evs.filter (·.day ≤ day)
        -- causes: a smallest set of events that is enough, and those without which there is no breach
        let need := (upTo.foldl (init := upTo) fun es e =>
          let less := es.filter (·.id != e.id)
          if plan.breaks less day b then less else es)
        let causes := plan.causes evs day b (need.map (·.id))
        let butFor := causes.butFor
        let eventJson := fun (i : Nat) => match upTo.find? (·.id == i) with | some e => obj [("on", isoDate e.day), ("event", e.label)] | none => Json.null
        -- a later day for the event that crosses the line
        let last := here.getLastD default
        let later := plan.wayOut evs last b
        -- a later day helps with this duty only; the others are looked at too, so that the way out of one is not a way into another
        let still : List (Nat × Nat) := match later with
          | none => []
          | some (d', _) =>
            let moved := sortEvents ({ last with day := d' } :: evs.filter (·.id != last.id))
            (duties s).filter fun (_, b') => b' != b && !plan.fine moved b'
        let why := a.why (.yes b)
        breaches := breaches ++ [obj [("on", isoDate day), ("date", showDate day), ("duty", (a.slot d).head.name), ("say", (a.slot d).head.pos), of_ d,
          ("because", match why with | some w => arr (w.premises.map fun p => Json.str (a.premiseText p)) | none => Json.null),
          ("caused_by", arr (need.map fun e => obj [("on", isoDate e.day), ("event", e.label), ("alone_decides", butFor.contains e.id)])),
          ("causes", obj [("sets", arr (causes.sets.map fun S => arr (S.map eventJson))), ("but_for", arr (butFor.map eventJson)), ("every_set", causes.every),
            ("proofs", if proofs then arr (causes.cases.map fun c => obj [("events", toJson c.set), ("breach", c.harm),
              ("proof", Proof.json ⟨(plan.setting upTo day b).box c.set, c.goal (plan.setting upTo day b), c.uses, c.cert⟩), ("possible", toJson c.seen)]) else Json.null)]),
          ("instead", match later with | some (d', onward) => obj [("event", last.label), ("not_before", isoDate d'), ("date", showDate d'), ("every_later_day", onward),
            ("say", if onward then s!"“{last.label}” would break no such rule from {showDate d'} on, if nothing else changes" else s!"“{last.label}” would break no such rule on {showDate d'}, if nothing else changes; the law changes with time, so look at other days again"),
            ("check_first", some? (still.map fun (p : Nat × Nat) => let d' := p.1; obj [("duty", (a.slot d').head.name), ("say", (a.slot d').head.pos), of_ d']))] | none => Json.null),
          ("or", match why with | some w => some? (((a.changes (.yes b) w.premises).filter fun c => c.v < a.prog.n).map a.changeJson) | none => Json.null),
          ("trace", arr ((a.chain b).filter (fun v => a.prog.n ≤ v && (a.slot v).head.name != "") |>.map a.stepOf))]]
    lines := lines ++ [obj [("on", isoDate day), ("date", showDate day), ("events", arr (here.map fun e => Json.str e.label)),
      ("facts", arr (touched.map fun i => a.factJson i true)), ("duties", arr states)]]
  -- a duty that is open on one day and broken on a later one counts as broken
  let still := (open_.filter fun o => !done.contains o.1).map (·.2)
  let count := fun (n : Nat) => s!"{n} {if n = 1 then "duty" else "duties"}"
  let more := if still.isEmpty then "" else s!"; whether it keeps {count still.length} more is open"
  return obj [("laws", arr (s.docs.map lawHead)), ("timeline", arr lines), ("breaches", arr breaches),
    ("verdict", if !breaches.isEmpty then "breaks" else if !still.isEmpty then "open" else "keeps"),
    ("say", if !breaches.isEmpty then s!"the plan breaks the law: {count breaches.length}{more}"
      else if !still.isEmpty then s!"facts are missing: whether the plan keeps {count still.length} is open"
      else "the plan breaks none of these duties, on the facts given"),
    ("open", some? still), ("assumed", some? assumed), ("outside", some? outside),
    ("omits", some? (omitsOf s))]

/-! ## Reading a plan -/

def readEvents (s : Set_) (js : List Json) : Except (List String) (List Event) :=
  let slots := namedSlots s
  let one := fun (j : Json) (n : Nat) => (do
    let day ← match j.getObjVal? "on" with | .ok d => readDate (jsonText d) | _ => .error s!"event {n}: say on which day, as \"on\": \"2026-03-31\""
    let label := match j.getObjVal? "what" with | .ok l => jsonText l | _ => s!"event {n}"
    let entries := fun (k : String) => match j.getObjVal? k with | .ok (.obj m) => m.toList | _ => []
    if let .obj m := j then
      if let some (k, _) := m.toList.find? fun p => !["on", "what", "add", "set"].contains p.1 then .error s!"event {n}: there is no “{k}” in an event; use on, what, add and set"
    let set ← (entries "set").filterMapM fun (k, v) => do
      if let some (i, sl) := slots.find? fun p => p.2.head.name == k then
        if let some w := windowOf s i then .error s!"{k}: {sl.head.pos} is counted up over any {w} days, so an event adds to it; use \"add\", and give what counts already under \"facts\""
      readNamed s k v
    let add ← (entries "add").mapM fun (k, v) => match slots.find? fun p => p.2.head.name == k with
      | some (i, sl) => do
        if s.c.prog.n ≤ i then .error s!"{k}: the law works this out; add to the facts it rests on instead"
        if sl.ty matches .yesno | .choice _ | .date then .error s!"{k}: nothing can be added to {sl.head.pos}; use \"set\""
        let x ← readVal sl.ty (jsonText v)
        if x < 0 && (windowOf s i).isSome then .error s!"{k}: an event cannot take back what has been counted; leave out or change the earlier event"
        pure (i, x)
      | none => .error (noSuchFact s k)
    .ok (⟨n, day, label, set, add⟩ : Event) : Except String Event)
  let res := (js.zip (List.range js.length)).map fun (j, n) => one j (n + 1)
  let bad := res.filterMap fun | .error e => some e | _ => none
  if bad.isEmpty then .ok (res.filterMap fun | .ok x => some x | _ => none) else .error bad

/-- What happens to each duty on each day of a plan. -/
def states (s : Set_) (base : List (Nat × Iv)) (evs : List Event) (only : List Nat) : List Int :=
  let evs := sortEvents evs
  let plan : Plan := .of s base evs
  (evs.map (·.day)).eraseDups.flatMap fun day =>
    let a := plan.at_ evs day
    ((duties s).filter fun (d, _) => only.isEmpty || only.contains d).map fun (_, b) => a.broken b

def askPath (s : Set_) (facts guesses : List (String × Json)) (plan : List Json) (what : List String) (proofs : Bool := false) : Json :=
  let guesses := guesses.filter fun g => !g.2.isNull && !facts.any fun f => f.1 == g.1 && !f.2.isNull
  match prepare s (facts ++ guesses), readEvents s plan with
  | .error es, .error fs => obj [("error", arr ((es ++ fs).map Json.str))]
  | .error es, _ | _, .error es => obj [("error", arr (es.map Json.str))]
  | .ok (s', base), .ok evs =>
    let only := (namedSlots s).filterMap fun (i, sl) => if what.contains sl.head.name then some i else none
    if evs.isEmpty then obj [("error", "the plan has no events")] else
    let r := path s' base evs only proofs
    if !(r.getObjValD "error").isNull then r else
    let all := states s' base evs only
    match restsOn guesses fun gs => match prepare s (facts ++ gs) with | .ok (s, base) => states s base evs only == all | .error _ => false with
    | [] => r
    | names => r.setObjVal! "guessed" (arr (names.map Json.str))

end Eagle.Query

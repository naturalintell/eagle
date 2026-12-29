import Eagle.Query.Answer

/-! # Answers with their reasons, as JSON -/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean

def obj (l : List (String × Json)) : Json := Json.mkObj (l.filter fun (_, v) => !v.isNull)
def arr (l : List Json) : Json := Json.arr l.toArray
/-- Leave out what is empty. -/
def some? (l : List Json) : Json := if l.isEmpty then Json.null else arr l

def triJson : Tri → Json | .yes => "yes" | .no => "no" | .open => "open"

/-- The words of the law as data; `quoted` is false where the law file does not have them. -/
def quoteData (q : String) : List (String × Json) := if noWords q then [("quote", ""), ("quoted", false)] else [("quote", q)]
/-- “: ” and the words in quotation marks, or that they are not quoted. -/
def quoteWords (c : Json) : String := match c.getObjValD "quote" with
  | .str q => if noWords q then " (official wording not quoted)" else s!": “{q}”"
  | _ => ""

structure SrcInfo where
  id : String
  title : String
  cite : String
  url : String
  file : String
  court : String
  date : String
  isCase : Bool
deriving Inhabited

def Item.src? : Item → Option SrcInfo
  | .source i t u f => some ⟨i, t, "", u, f, "", "", false⟩
  | .decided i t c ct y m d u f => some ⟨i, t, c, u, f, ct, showDate (dayNumber y m d), true⟩
  | _ => none

def Asked.src (a : Asked) (law : Nat) (id : String) : SrcInfo :=
  let here := (a.set.docs.getD law default).law.items.filterMap Item.src?
  let all := a.set.docs.flatMap (·.law.items.filterMap Item.src?)
  ((here.find? (·.id == id)).or (all.find? (·.id == id))).getD default

def SrcInfo.json (s : SrcInfo) : Json :=
  obj [("id", s.id), ("title", s.title), ("cite", if s.cite = "" then Json.null else s.cite), ("url", s.url)]

def Asked.valOf (a : Asked) (x : String) : String := match a.index x with
  | some i => showIv (a.slot i).ty (a.iv i)
  | none => x

def Asked.box' (a : Asked) : List Iv := a.full.toList

partial def Asked.nodeJson (a : Asked) (n : Node) : Json :=
  let t := triJson (n.fm.tri a.box')
  match n with
  | .leaf c _ => obj [("text", condText a.names c), ("is", t), ("with", some? ((Cond.names c).eraseDups.filterMap fun x => (a.index x).bind fun i =>
      let s := a.slot i
      let v := a.iv i
      if (s.ty matches .yesno | .choice _) && v.isPoint.isSome then none
      else some (obj [("name", x), ("phrase", s.head.pos), ("value", if v.isPoint.isNone && i < a.prog.n && !a.known.any (·.1 == i) then "not known" else showIv s.ty v)])))]
  | .not m => obj [("not", a.nodeJson m), ("is", t)]
  | .and .. => obj [("all", arr ((ands n).map a.nodeJson)), ("is", t)]
  | .or .. => obj [("any", arr ((ors n).map a.nodeJson)), ("is", t)]
where
  ands : Node → List Node | .and a b => ands a ++ ands b | n => [n]
  ors : Node → List Node | .or a b => ors a ++ ors b | n => [n]

/-- The condition as it was written. -/
def nodeCond : Node → Cond
  | .leaf c _ => c | .not a => .not (nodeCond a) | .and a b => .and (nodeCond a) (nodeCond b) | .or a b => .or (nodeCond a) (nodeCond b)

partial def nodeNames : Node → List String
  | .leaf c _ => Cond.names c
  | .not a => nodeNames a
  | .and a b | .or a b => nodeNames a ++ nodeNames b

structure ClauseView where
  info : ClauseInfo
  /-- applies, overridden, not met, open; where the highest governs, also: not governing -/
  status : String
  by_ : List String

def Asked.clauses (a : Asked) (cs : List ClauseInfo) (top : Option Bool := none) : List ClauseView :=
  let live := (liveFms 0 (cs.map (·.clause))).map fun f => f.tri a.box'
  -- whether nothing in play gives more
  let best : List Tri := cs.map fun (c : ClauseInfo) => match top, c.val with
    | some up, some l => (bestFm up l (layersOf (cs.map (·.clause)))).tri a.box'
    | _, _ => Tri.yes
  let conds := cs.map fun c => (c.clause.cond).tri a.box'
  let governs := (cs.zip (live.zip best)).filterMap fun (c, l, b) => if l == .yes && b == .yes then some c.rule.pin else none
  (cs.zip (live.zip (conds.zip best))).zip (List.range cs.length) |>.map fun ((c, l, k, b), i) =>
    let status := match k, l with
      | .no, _ => "not met" | _, .yes => (match b with | .yes => "applies" | .no => "not governing" | .open => "open") | .yes, .no => "overridden" | _, _ => "open"
    let by_ := if status == "not governing" then governs else ((cs.zip live).drop (i + 1)).filterMap fun (d, l) => if d.over.contains i && l == .yes then some d.rule.pin else none
    ⟨c, status, by_⟩

/-- Clauses worth showing: those that apply and those they override; if none applies, why each fails. -/
def shown (vs : List ClauseView) (settled : Bool) : List ClauseView :=
  if vs.any (fun v => v.status == "applies" && v.info.val.isSome) && settled then vs.filter fun v => v.status == "applies" || v.status == "overridden" || v.status == "not governing"
  else if settled then vs
  else vs.filter (·.status != "not met")

def Asked.gives (a : Asked) (s : Slot) (r : Rule) : Json := match r.val with
  | .yes => s.head.pos
  | .no => Head.no s.head
  | .off => "switches off the provisions it overrides"
  | .num n => match n with
    | .lit .. | .cash _ | .date .. => filled a.valOf n
    | _ => s!"{numText a.names n}"

/-- When a provision is in force, in words. Its last day is the one before the day on which it ends. -/
def versionText (r : Rule) : String :=
  let day := fun (d : Day) => dayNumber d.1 d.2.1 d.2.2
  match r.since, r.before with
  | some a, some b => s!"in force from {showDate (day a)} to {showDate (day b - 1)}"
  | some a, none => s!"in force since {showDate (day a)}"
  | none, some b => s!"in force until {showDate (day b - 1)}"
  | none, none => ""

/-- The place of the law that an amount comes from, if it is another one than this. -/
def Asked.layer (a : Asked) (s : Slot) (r : Rule) : Json := match r.val with
  | .num (.name x) => match a.index x with
    | some i => let t := a.slot i
      if t.law == s.law then Json.null else Json.str (a.set.docs.getD t.law default).law.place
    | none => Json.null
  | _ => Json.null

/-- The clauses of a slot, what holds otherwise, and whether the highest or the lowest of them governs. -/
def rulesOf (s : Slot) : Option (List ClauseInfo × Option Lin × Option Bool) := match s.kind with
  | .rule cs d | .duty _ _ cs d _ => some (cs, d, none)
  | .most up _ _ _ cs d => some (cs, d, some up)
  | _ => none

def Asked.clauseJson (a : Asked) (s : Slot) (v : ClauseView) : Json :=
  let r := v.info.rule
  let sums : Json := match r.val with
    | .num n => if (Num.names n).isEmpty then Json.null else Json.str (filled a.valOf n)
    | _ => Json.null
  let day := fun (d : Day) => Json.str (isoDate (dayNumber d.1 d.2.1 d.2.2))
  obj [("pin", "§" ++ r.pin), ("version", if versionText r = "" then Json.null else versionText r), ("since", optJson day r.since), ("before", optJson day r.before), ("source", (a.src s.law r.src).json), ("layer", a.layer s r), ("status", v.status),
    ("by", some? (v.by_.map fun p => Json.str ("§" ++ p))), ("gives", a.gives s r), ("worked", if v.status == "applies" || v.status == "not governing" then sums else Json.null),
    ("if", optJson a.nodeJson v.info.cond)] |>.mergeObj (obj (quoteData r.quote))

/-- A right, a power, … as data. -/
def elemJson (names : Names) (s : Slot) : Json := match s.elem with
  | none => Json.null
  | some i => obj [("kind", i.elem.word), ("title", i.title), ("who", i.who), ("toward", optJson Json.str i.toward),
      (if i.elem = .right then "mustBe" else "mayBe", optJson (fun a => Json.str (condText names (nodeCond a))) i.act)]

/-! ## Past cases -/

def Asked.caseViews (a : Asked) (ty : Ty) (ws : List (Nat × Bool)) (ps : List PastInfo) : List (PastInfo × String × String) :=
  ps.map fun p =>
    -- a "yes" cannot be a ceiling, nor a "no" a floor
    let here := p.sway == .binds
    let fl := if here && p.past.floors && !(ty == .yesno && p.out < 1) then (applies true ws p.vals).tri a.box' else .no
    let ce := if here && p.past.ceils && !(ty == .yesno && p.out ≥ 1) then (applies false ws p.vals).tri a.box' else .no
    let rf := (rivals ws true p ps).filter fun q => (applies false ws q.vals).tri a.box' != .no
    let rc := (rivals ws false p ps).filter fun q => (applies true ws q.vals).tri a.box' != .no
    let f := if fl == .yes then (if rf.isEmpty then "binds" else "disputed") else if fl == .open then "open" else "no"
    let c := if ce == .yes then (if rc.isEmpty then "binds" else "disputed") else if ce == .open then "open" else "no"
    (p, f, c)

/-- Would this case matter here if it did bind? -/
def Asked.speaks (a : Asked) (ty : Ty) (ws : List (Nat × Bool)) (p : PastInfo) : Bool :=
  (p.past.floors && !(ty == .yesno && p.out < 1) && (applies true ws p.vals).tri a.box' == .yes) ||
    (p.past.ceils && !(ty == .yesno && p.out ≥ 1) && (applies false ws p.vals).tri a.box' == .yes)

/-- Why a case does not bind, as a word for programs and in words. -/
def Sway.say (title : String → String) (court : Court) : Sway → String × String
  | .binds => ("binds", "it binds")
  | .later => ("later", "it was decided later")
  | .overruled n => ("overruled", s!"it is no longer followed, because of {title n}")
  | .persuades => ("persuades", "it does not bind this court and can only persuade it")
  | .unpublished => ("unpublished", "its court did not publish it as precedent")
  | .elsewhere => ("elsewhere", match court with
      | .district .. | .trial _ => "a trial court's decision binds no other court"
      | .circuit _ => s!"it binds only in {Court.name court}"
      | c => match c.ofState with | some s => s!"it binds only the courts of {s}" | none => "it binds in some places only")

def Asked.courtJson (a : Asked) (j : Nat) : Json :=
  let s := a.slot j
  match s.kind with
  | .judge pin src q ws ps =>
    let vs := a.caseViews s.ty ws ps
    let fl := vs.filterMap fun (p, f, _) => if f == "binds" then some p.out else none
    let ce := vs.filterMap fun (p, _, c) => if c == "binds" then some p.out else none
    let best := fl.foldl max (fl.headD 0); let worst := ce.foldl min (ce.headD 0)
    let one := fun (p : PastInfo) (role : Json) => let i := a.src s.law p.past.src
      obj [("id", p.past.src), ("title", i.title), ("cite", i.cite), ("court", i.court), ("decided", i.date), ("url", i.url), ("role", role),
        ("factors", arr ((ws.zip p.vals).map fun ((w, _), x) => obj [("name", (a.slot w).head.name), ("text", sayVal (a.slot w) x), ("raw", intJson x)])),
        ("result", sayVal s p.out), ("raw", intJson p.out)]
    obj [("name", s.head.name), ("question", s.head.pos), ("pin", "§" ++ pin), ("source", (a.src s.law src).json), ("quote", if noWords q then "" else q), ("quoted", if noWords q then false else Json.null),
      ("weighs", arr (ws.map fun (w, up) => obj [("name", (a.slot w).head.name), ("phrase", (a.slot w).head.pos), ("up", up), ("value", showIv (a.slot w).ty (a.iv w))])),
      ("atLeast", if fl.isEmpty || (s.ty == .yesno && best = 0) then Json.null else obj [("text", showVal s.ty best), ("because", arr (vs.filterMap fun (p, f, _) => if f == "binds" && p.out == best then some (one p "floor") else none))]),
      ("atMost", if ce.isEmpty || (s.ty == .yesno && worst ≥ 1) then Json.null else obj [("text", showVal s.ty worst), ("because", arr (vs.filterMap fun (p, _, c) => if c == "binds" && p.out == worst then some (one p "ceiling") else none))]),
      ("persuasive", some? (vs.filterMap fun (p, _, _) => if p.sway != .binds && a.speaks s.ty ws p then
        let (w, t) := Sway.say (fun n => (a.src s.law n).title) p.ruling.court p.sway
        some ((one p w).setObjVal! "why" (t : Json)) else none)),
      ("disagree", some? (vs.filterMap fun (p, f, c) => if f == "disputed" || c == "disputed" then some (one p "disputed") else none)),
      ("cases", arr (vs.map fun (p, f, c) => one p (if p.sway != .binds then (Sway.say id p.ruling.court p.sway).1 else if f == "binds" && c == "binds" then "both" else if f == "binds" then "floor" else if c == "binds" then "ceiling"
        else if f == "disputed" || c == "disputed" then "disputed" else if f == "open" || c == "open" then "open" else "neither")))]
  | _ => Json.null

/-! ## Steps -/

/-- The names that the explanation of value `v` goes on to. -/
def Asked.leads (a : Asked) (v : Nat) : List Nat :=
  let s := a.slot v
  let names := match rulesOf s with
    | some (cs, _, top) =>
      (shown (a.clauses cs top) (a.iv v).isPoint.isSome).flatMap fun (w : ClauseView) =>
        (match w.info.cond with | some n => nodeNames n | none => []) ++
        (if w.status == "applies" || w.status == "open" || w.status == "not governing" then (match w.info.rule.val with | .num n => Num.names n | _ => []) else [])
    | none => []
  let extra := match s.kind with
    | .breach d => d :: (match (a.slot d).kind with | .duty _ act _ _ _ => (nodeNames act).filterMap a.index | _ => [])
    | _ => []
  names.filterMap a.index ++ extra

partial def Asked.chain (a : Asked) (t : Nat) : List Nat := (go [t] []).mergeSort (· ≤ ·)
where
  go : List Nat → List Nat → List Nat
    | [], seen => seen
    | v :: r, seen => if seen.contains v then go r seen else go (a.leads v ++ r) (v :: seen)

def Asked.stepOf (a : Asked) (v : Nat) : Json :=
  let s := a.slot v
  let iv := a.iv v
  let base := [("name", (s.head.name : Json)), ("law", ((a.set.docs.getD s.law default).law.id : Json)), ("say", sayIv s iv)]
  match rulesOf s with
  | some (cs, d, top) =>
    let vs := a.clauses cs top
    let none_ := !vs.any fun w => w.status != "not met" && w.status != "overridden" && w.info.val.isSome
    let combine := match s.kind with
      | .most up pin src q _ _ => obj [("governs", if up then "the highest" else "the lowest"), ("pin", "§" ++ pin), ("source", (a.src s.law src).json)] |>.mergeObj (obj (quoteData q))
      | _ => Json.null
    -- what may be done under a power, a permission or an exemption, and whether it is
    let may := match s.elem, s.kind with
      | some i, .rule .. => optJson a.nodeJson i.act
      | _, _ => Json.null
    obj (base ++ [("element", match s.elem with | some i => Json.str i.title | none => Json.null), ("may", may), ("combine", combine), ("clauses", some? ((shown vs iv.isPoint.isSome).map (a.clauseJson s))),
      ("otherwise", if none_ then (match d with | some l => (match l.iv a.box' |>.isPoint with | some x => (sayVal s x : Json) | none => Json.null) | none => "the law does not say") else Json.null)])
  | none => match s.kind with
  | .breach d => match (a.slot d).kind with
    | .duty must act _ _ _ => obj (base ++ [("duty", Json.str (a.slot d).head.name), ("applies", triJson ((Fm.yes d).tri a.box')),
        ("must", Json.bool must), ("act", a.nodeJson act)])
    | _ => obj base
  | .judge _ _ _ ws ps => obj (base ++ [("court", Json.bool true),
      -- where past cases settle it, say which
      ("past", if iv.isPoint.isNone then Json.null else some? ((a.caseViews s.ty ws ps).filterMap fun (p, f, c) => if f == "binds" || c == "binds" then
        let i := a.src s.law p.past.src
        some (obj [("title", i.title), ("cite", i.cite), ("court", i.court), ("decided", i.date), ("url", i.url), ("result", sayVal s p.out)]) else none)),
      ("persuasive", if iv.isPoint.isNone then Json.null else (a.courtJson v).getObjValD "persuasive")])
  | .taken => obj (base ++ [("taken", Json.bool true)])
  | _ => obj base

def kindText : Ty → String
  | .yesno => "yes or no"
  | .choice os => "one of: " ++ String.intercalate ", " os
  | .money => "money"
  | .date => "date"
  | .unit .count => "a whole number"
  | .unit u => match unitWord u 2 with | [.w w] => w | _ => "a number"

/-- The options as a list, for programs: an option can hold a comma. -/
def optionsOf : Ty → Json
  | .choice os => arr (os.map Json.str)
  | _ => Json.null

def Asked.factJson (a : Asked) (i : Nat) (withValue : Bool) : Json :=
  let s := a.slot i
  obj ([("name", (s.head.name : Json)), ("phrase", s.head.pos)] ++
    (if withValue then [("value", (showIv s.ty (a.iv i) : Json)), ("say", sayIv s (a.iv i))]
     else [("ask", (match s.kind with | .fact _ q => (if q = "" then Json.null else q) | _ => Json.null)),
      ("kind", Json.str (kindText s.ty)), ("options", optionsOf s.ty)]))

/-- A question still to ask, and what each reply would do to the answer. -/
def Asked.needJson (a : Asked) (t i : Nat) : Json :=
  let s := a.slot i
  let es := a.effects t i
  let when_ := fun (q : Iv) => match s.ty with | .yesno => (if q.lo == some 1 then "yes" else "no") | _ => showIv s.ty q
  match a.factJson i false with
  | .obj m => .obj (if es.length < 2 then m else m.insert "then" (arr (es.map fun (q, r) => obj [("if", when_ q), ("say", sayIv (a.slot t) r), ("range", ivJson r)])))
  | j => j

def Asked.premiseText (a : Asked) (p : Premise) : String :=
  -- of a value that the law works out, this says something: it could be below zero
  if a.prog.n ≤ p.v && p.iv == ⟨some 0, none⟩ && ((a.slot p.v).ty matches .money | .unit _) then s!"{(a.slot p.v).head.pos} is not below zero"
  else sayIv (a.slot p.v) p.iv

/-- The change needed in one value, in words. -/
def Asked.changeJson (a : Asked) (c : Change) : Json :=
  let s := a.slot c.v
  let by_ := match (a.iv c.v).isPoint, s.ty with
    | some x, .date => Json.str s!"{plural (c.to - x).natAbs "day" "days"} {if c.to < x then "earlier" else "later"}"
    | some x, .unit _ | some x, .money => Json.str s!"{showVal s.ty ((c.to - x).natAbs : Int)} {if c.to < x then "less" else "more"}"
    | _, _ => Json.null
  obj [("name", s.head.name), ("if", sayVal s c.to), (if c.nearest then "nearest" else "away", by_), ("value", showVal s.ty c.to)]

/-- The days on which no version of a rule is in force: from, and before. Only for a rule all of whose clauses are dated. -/
def uncovered (cs : List ClauseInfo) : List (Option Int × Option Int) :=
  let day := fun (d : Day) => dayNumber d.1 d.2.1 d.2.2
  if cs.isEmpty || cs.any (fun c => c.val.isSome && c.rule.since.isNone && c.rule.before.isNone) then [] else
  let spans := ((cs.filter (·.val.isSome)).map fun c => (c.rule.since.map day, c.rule.before.map day)).mergeSort fun x y =>
    match x.1, y.1 with | none, _ => true | _, none => false | some a, some b => a ≤ b
  -- `upTo`: every day before it is dealt with
  let rec go : Option Int → List (Option Int × Option Int) → List (Option Int × Option Int)
    | upTo, [] => [(upTo, none)]
    | upTo, (a, b) :: r =>
      let hole := match upTo, a with
        | none, some a => [(none, some a)]
        | some u, some a => if u < a then [(some u, some a)] else []
        | _, none => []
      hole ++ match b with
        | none => []
        | some b => go (some (match upTo with | some u => max u b | none => b)) r
  go none spans

/-- A rule that leaves its value open by itself: the law says nothing, or it says two things. -/
def Asked.mute (a : Asked) (i : Nat) : String :=
  let s := a.slot i
  if (a.iv i).isPoint.isSome || s.head.name == "" then "" else
  match rulesOf s with
  | none => ""
  | some (cs, d, top) =>
    let vs := a.clauses cs top
    if d.isNone && vs.all fun c => c.status == "not met" || c.status == "overridden" || (c.status == "applies" && c.info.val.isNone) then "silent" else
    let gives := ((vs.filter (·.status == "applies")).filterMap (·.info.val)).map (·.iv a.box')
    if top.isNone && gives.eraseDups.length > 1 then "contradiction" else ""

/-- Yes-or-no conclusions on the way to `t` that are open because two or more facts are missing. If one of them is settled already ("we are covered by the
privacy law"), it can be given as a fact itself, and nobody has to be asked for what it rests on. -/
def Asked.shortcuts (a : Asked) (t : Nat) (needs : List Nat) : List Json :=
  if needs.length < 2 || a.set.quick then [] else
  let missing := fun (v : Nat) => (cone a.prog [v]).filter fun x => x < a.prog.n && (a.iv x).isPoint.isNone && (a.slot x).head.name != ""
  let found := (cone a.prog [t]).filterMap fun v =>
    let s := a.slot v
    if v == t || v < a.prog.n || s.ty != .yesno || s.head.name == "" || !(s.kind matches .rule ..) || (a.iv v).isPoint.isSome then none else
    let xs := missing v
    if (needs.filter xs.contains).length < 2 then none else some (v, xs)
  -- what another law works out comes first ("the privacy act applies to us" is said more often than the conclusion itself), then the widest; one
  -- that lies within another is not named apart
  let other := fun (v : Nat) => (a.slot v).law != (a.slot t).law
  let found := found.mergeSort fun x y => if other x.1 == other y.1 then x.2.length ≥ y.2.length else other x.1
  let found := found.foldl (init := ([] : List (Nat × List Nat))) fun l x => if l.any fun y => (cone a.prog [y.1]).contains x.1 then l else l ++ [x]
  (found.take 2).map fun (v, xs) => obj [("name", (a.slot v).head.name), ("phrase", (a.slot v).head.pos),
    ("instead_of", arr ((needs.filter xs.contains).map fun x => Json.str (a.slot x).head.name))]

/-- What was asked for, in full. -/
def Asked.answer (a : Asked) (t0 : Nat) (deep proofs : Bool) : Json := Id.run do
  let s0 := a.slot t0
  -- for a duty, the point is whether it is broken
  let (t, isDuty) := match s0.kind with | .duty _ _ _ _ b => (b, true) | _ => (t0, false)
  let s := a.slot t
  let r := a.range t
  -- a question for a court that the answer does not turn on is not worth a word
  let courts := if r.iv.isPoint.isSome then [] else (cone a.prog [t]).reverse.filter fun v => match (a.slot v).kind with | .judge .. => a.prog.n ≤ v && (a.iv v).isPoint.isNone | _ => false
  let settled := r.iv.isPoint.isSome
  let silent := !settled && a.mute t == "silent"
  let clash := !settled && a.mute t == "contradiction"
  let needs := if settled then [] else a.needs t r.ends
  -- nothing to ask and nothing for a court: then it hangs on a rule further up that says nothing, or two things
  let under := if s0.kind matches .fact .. || a.set.quick || settled || silent || clash || !needs.isEmpty || !courts.isEmpty then [] else
    (cone a.prog [t]).reverse.filterMap fun v => if v == t || v < a.prog.n then none else match a.mute v with | "" => none | m => some (v, m)
  let silentUp := under.any (·.2 == "silent")
  let status := if settled then "settled" else if clash then "contradiction" else if silent || silentUp then "silent" else if !under.isEmpty then "contradiction"
    else if needs.isEmpty && !courts.isEmpty then "court" else if s.ty == .yesno then "open" else if r.iv.lo == some 0 && r.iv.hi.isNone then "open" else "range"
  let duty := if isDuty then
      let ap := (a.range t0).iv.isPoint
      let verdict := match r.iv.isPoint, ap with
        | some b, _ => if b ≥ 1 then "broken" else if ap == some 0 then "does not apply" else if ap == some 1 then "kept" else "not broken"
        | none, some 0 => "does not apply"
        | none, _ => "open"
      let act := match s0.kind with | .duty must act _ _ _ => (must, condText a.names (nodeCond act)) | _ => (true, "")
      obj [("verdict", verdict), ("applies", match ap with | some x => (if x ≥ 1 then "yes" else "no") | none => "open"),
        (if act.1 then "mustBe" else "mustNotBe", act.2)]
    else Json.null
  let say := if isDuty then (match r.iv.isPoint with
      | some b => if b ≥ 1 then (if s0.elem.isSome then s!"{s0.head.pos}, and this right is not honored" else s!"{s0.head.pos}, and has not done so") else match (a.range t0).iv.isPoint with
        | some 0 => Head.no s0.head | some _ => (if s0.elem.isSome then s!"{s0.head.pos}, and this right is honored" else s!"{s0.head.pos}, and has done so") | none => s!"there is no breach of the rule that {s0.head.pos}"
      | none => s!"it is open whether the rule that {s0.head.pos} is broken")
    else if silent && (match s.kind with | .rule cs _ => !(uncovered cs).isEmpty | _ => false) then s!"no version of the rule on {s.head.pos} is given for that day"
    else if silent then s!"the law does not say what {s.head.pos} is" else if clash then s!"the law gives more than one answer for {s.head.pos}" else sayIv s r.iv
  let say := match s0.kind, r.iv.isPoint with
    | .duty false _ _ _ _, some b => if b ≥ 1 then s!"{s0.head.pos}; here that is done" else if (a.range t0).iv.isPoint == some 0 then Head.no s0.head else s!"{s0.head.pos}; here that is not done"
    | _, _ => say
  let say := if status == "court" then
      (if s.ty == .yesno then (if isDuty then s!"the past cases do not settle whether the rule that {s0.head.pos} is broken" else s!"the past cases do not settle whether {s.head.pos}")
       else s!"{say}; within that, past cases leave the choice to the court")
    else say
  let say := if under.isEmpty then say else
    let of_ := fun (m : String) => String.intercalate " or " ((under.filter (·.2 == m)).map fun p => if (a.slot p.1).ty == .yesno then s!"whether {(a.slot p.1).head.pos}" else s!"what {(a.slot p.1).head.pos} is")
    if silentUp then s!"{say}: the law does not say {of_ "silent"}, and this rests on it" else s!"{say}: the law gives more than one answer to {of_ "contradiction"}, and this rests on it"
  let o : Option Fm := match s.ty, r.iv.isPoint with
    | .yesno, some x => some (if x ≥ 1 then .yes t else (Fm.yes t).neg)
    | _, _ => none
  let why := if deep then o.bind a.why else none
  let chg := match o, why with | some o, some w => a.changes o w.premises | _, _ => []
  let base := [("name", (s0.head.name : Json)), ("phrase", s0.head.pos), ("status", status), ("say", say), ("value", showIv s.ty r.iv),
    ("range", ivJson r.iv), ("by", match r.by_ with | .working => (if settled then "worked out from the facts" else Json.null) | .proofs _ => "proved"),
    ("rests_on", some? (under.map fun (v, m) => obj [("name", (a.slot v).head.name), ("phrase", (a.slot v).head.pos), ("status", m)])),
    ("exact", if settled || r.iv == .top then Json.null else r.tight), ("duty", duty), ("element", elemJson a.names s0),
    ("steps", arr ((a.chain t).filter (fun v => a.prog.n ≤ v && (a.slot v).head.name != "") |>.map a.stepOf)),
    ("courts", some? (courts.map a.courtJson)),
    ("needs", some? (needs.map (a.needJson t))), ("shortcuts", some? (a.shortcuts t needs))]
  let deepPart := match why with
    | some w => [("because", some? (w.premises.map fun p => obj [("name", (a.slot p.v).head.name), ("say", a.premiseText p), ("now", showIv (a.slot p.v).ty (a.iv p.v))])),
        ("unless", some? (chg.map a.changeJson))]
    | none => []
  let proofPart := if !proofs then [] else [("slot", (t : Json)), ("proofs", some? ((match r.by_ with | .proofs ps => ps.map (·.json) | _ => []))),
    ("becauseProof", match why with | some w => w.proof.json | none => Json.null)]
  return obj (base ++ deepPart ++ proofPart)

/-! ## Reading what is asked -/

def jsonText : Json → String
  | .str s => s
  | .num n => toString n
  | .bool b => if b then "yes" else "no"
  | j => j.compress

def readFact (s : Slot) (j : Json) : Except String Iv := do
  match j with
  | .obj _ =>
    match j.getObjVal? "from", j.getObjVal? "to" with
    | .ok f, .ok t =>
      let f ← readDate (jsonText f); let t ← readDate (jsonText t)
      match s.ty.dim? with
      | some (.months, _) => return .point (monthsBetween f t)
      | some (.days, _) => return .point (t - f)
      | _ => throw "from … to … gives a length of time, which this fact is not"
    | _, _ =>
      if let .obj m := j then
        if m.isEmpty then throw "say a value, or {\"min\": …, \"max\": …}, or {\"from\": …, \"to\": …}"
        if let some (k, _) := m.toList.find? fun p => !["min", "max"].contains p.1 then throw s!"there is no “{k}” here; use min and max, or from and to"
      let side := fun k => match j.getObjVal? k with | .ok v => (readVal s.ty (jsonText v)).map some | .error _ => .ok none
      return ⟨← side "min", ← side "max"⟩
  | .null => return .top
  | _ => readIv s.ty (jsonText j)

def namedSlots (s : Set_) : List (Nat × Slot) := numbered s.c.slots 0

def nearest (k : String) (l : List (Nat × Slot)) : Option String :=
  (l.find? fun p => p.2.head.name != "" && close k p.2.head.name).map fun p => p.2.head.name

def noSuchFact (s : Set_) (k : String) : String :=
  if s.docs.any fun d => d.law.items.any fun | .each g .. => g == k | _ => false then
    s!"{k}: this is a list, and a plan cannot change it; give the whole list under \"facts\"" else
  let facts := (namedSlots s).take s.c.prog.n
  s!"{k}: no such fact" ++ (match nearest k facts with | some n => s!"; did you mean {n}?" | none => s!"; the facts are: {String.intercalate ", " (facts.map (·.2.head.name))}")

/-- One fact by name; `none` if it is given as not known. -/
def readNamed (s : Set_) (k : String) (j : Json) : Except String (Option (Nat × Iv)) :=
  if j.isNull then .ok none else
  match (namedSlots s).find? fun p => p.2.head.name == k with
  | some (i, sl) =>
    if i < s.c.prog.n then
      match readFact sl j with
      | .ok iv =>
        let iv' := iv.meet sl.ty.range
        if iv'.lo.any fun l => iv'.hi.any (· < l) then
          .error s!"{k}: {jsonText j} is not possible for {sl.head.pos}"
        else .ok (some (i, iv'))
      | .error e => .error s!"{k}: {e}"
    else .error s!"{k}: the law works this out; give the facts it rests on instead"
  | none => .error (noSuchFact s k)

/-! ## Lists

`"employee": [{"name": "Ana", "pay": "$9,000"}, {"pay": "$4,000"}]` is one object for each member. The list is taken to be complete;
`"more"` as its last entry says that it may not be. -/

/-- The entries of a list, if this is one. -/
def entries (j : Json) : Option (List Json) := match j with
  | .arr l => some l.toList
  | .str t => if t.trimAscii.startsWith "[" then match Json.parse t with | .ok (.arr l) => some l.toList | _ => none else none
  | _ => none

/-- Which lists the facts give, for the law to be read with. -/
def listsIn (facts : List (String × Json)) : Except String (List Listed) := do
  let mut out : List Listed := []
  for (g, j) in facts do
    let some es := entries j | continue
    let more := es.getLast? == some (.str "more")
    let es := if more then es.dropLast else es
    if es.length > 100 then throw s!"{g}: a list has at most 100 members here; add up the others and give the sum as `….others`, with \"more\" at the end of the list"
    let names ← es.mapM fun e => match e with
      | .obj m => pure (match m.toList.lookup "name" with | some (.str n) => n | _ => "")
      | _ => throw s!"{g}: each member of the list is an object with its facts, such as \{\"name\": \"Ana\", …}; \"more\" at the end says that there may be others"
    out := out ++ [⟨g, names, more⟩]
  return out

/-- Each fact of a member is a fact of its own: `pay[2]`. -/
def spread (s : Set_) (facts : List (String × Json)) : List (String × Json) :=
  facts.flatMap fun (g, j) => match s.c.view.lists.find? (·.group == g), entries j with
    | some _, some es => if !s.docs.any (fun d => d.law.items.any fun | .each g' .. => g' == g | _ => false) then [(g, j)] else
      (es.mapIdx fun i e => match e with | .obj m => (m.toList.filter (·.1 != "name")).map fun (k, v) => (s!"{k}[{i + 1}]", v) | _ => []).flatten
    | _, _ => [(g, j)]

def listsJson (s : Set_) : Json :=
  let groups := s.docs.flatMap fun d => d.law.items.filterMap fun | .each g p _ => some (g, p) | _ => none
  some? (groups.eraseDups.filterMap fun (g, p) => (s.c.view.lists.find? (·.group == g)).map fun l =>
    obj [("list", g), ("of", p), ("members", arr (l.members.mapIdx fun i m => Json.str (if m = "" then s!"{g} {i + 1}" else m))), ("more", l.more)])

/-- Facts by name. Collects every mistake rather than the first. -/
def readFacts (s : Set_) (facts : List (String × Json)) : Except (List String) (List (Nat × Iv)) :=
  let res := (spread s facts).map fun (k, j) => readNamed s k j
  let bad := res.filterMap fun | .error e => some e | _ => none
  if bad.isEmpty then .ok (res.filterMap fun | .ok x => x | _ => none) else .error bad

/-- The law with some of its values taken as given: each is replaced by a rule that always gives that value. The result is a
program like any other, so everything that is proved about programs holds for it. -/
def Set_.taking (s : Set_) (vs : List (Nat × Int)) : Set_ :=
  if vs.isEmpty then s else
  let n := s.c.prog.n
  let steps := s.c.prog.steps.mapIdx fun k st => match vs.lookup (n + k) with
    | some v => Step.rule [⟨.tt, some (.const v), []⟩] none
    | none => st
  let slots := s.c.slots.mapIdx fun i sl => if (vs.lookup i).isSome then { sl with kind := .taken } else sl
  { s with c := { s.c with prog := { s.c.prog with steps }, slots } }

/-- What was given: conclusions become part of the law, and the facts are read. -/
def prepare (s : Set_) (given_ : List (String × Json)) : Except (List String) (Set_ × List (Nat × Iv)) :=
  let given_ := spread s given_
  let find := fun (k : String) => (namedSlots s).find? fun p => p.2.head.name == k && s.c.prog.n ≤ p.1
  let one := fun (k : String) (j : Json) (i : Nat) (sl : Slot) => (do
    match sl.kind with
    | .duty .. | .breach _ => throw s!"{k}: whether this duty applies is worked out; give the facts or the conclusions it rests on"
    | _ => pure ()
    let iv ← (readFact sl j).mapError fun e => s!"{k}: {e}"
    match iv.isPoint with
    | some v => if (Iv.point v).meet sl.ty.range == Iv.point v then pure (i, v) else throw s!"{k}: {jsonText j} is not possible for {sl.head.pos}"
    | none => throw s!"{k}: the law works this out; it can be taken as given only with one value, not a range" : Except String (Nat × Int))
  let taken := given_.filterMap fun (k, j) => if j.isNull then none else (find k).map fun (i, sl) => one k j i sl
  let bad := taken.filterMap fun | .error e => some e | _ => none
  match readFacts s (given_.filter fun (k, _) => (find k).isNone) with
  | .error es => .error (bad ++ es)
  | .ok known => if bad.isEmpty then .ok (s.taking (taken.filterMap fun | .ok x => some x | _ => none), known) else .error bad

/-- What to answer: names, or the names behind a question that people ask, or everything asked in the main law. -/
def targets (s : Set_) (ask : List String) : Except String (List Nat) := do
  let slots := namedSlots s
  if ask.isEmpty then
    let last := s.docs.length - 1
    return (s.c.questions.filter (·.1 == last)).flatMap (·.2.2) |>.eraseDups
  let names := slots.filterMap fun (i, sl) =>
    if s.c.prog.n ≤ i && sl.head.name != "" && !(sl.kind matches .breach _) then some sl.head.name else none
  let one := fun (q : String) =>
    -- `X broken` is how a reply names a duty
    let q := if q.endsWith " broken" then (q.dropEnd 7).toString else q
    -- a value of each member: for all that are listed
    let each := slots.filterMap fun (i, sl) => if sl.head.name.startsWith (q ++ "[") then some i else none
    if !each.isEmpty then Except.ok each else
    match slots.find? (·.2.head.name == q), s.c.questions.find? (·.2.1 == q) with
    | some (i, _), _ => Except.ok [i]
    | none, some (_, _, ns) => .ok ns
    | none, none =>
      let hint := match nearest q slots with
        | some n => s!"; did you mean `{n}`?"
        | none => "; ask for one of: " ++ String.intercalate ", " names
      Except.error (s!"nothing here is called `{q}`" ++ hint)
  let ts ← ask.mapM one
  return ts.flatten.eraseDups

/-- The facts contradict each other or the law's own assumptions. -/
def Asked.impossible (a : Asked) : Option Json :=
  let bad := a.set.c.givens.filter fun (_, n) => n.fm.tri a.box' == .no
  match bad with
  | (t, n) :: _ => some (obj [("error", s!"these facts cannot all be right: {t}"), ("rule", a.nodeJson n)])
  | [] => match a.settleGoal [] with
    | .proof _ _ => some (obj [("error", "these facts cannot all be right together")])
    | _ => none

def lawHead (d : Doc) : Json := obj [("id", d.law.id), ("title", d.law.title), ("place", d.law.place)]

def omitsOf (s : Set_) : List Json := s.docs.flatMap fun d => d.law.items.filterMap fun i => match i with | .omits t => some (Json.str t) | _ => none

def askPlain (s : Set_) (facts : List (String × Json)) (what : List String) (deep proofs : Bool) : Json :=
  match prepare s facts with
  | .error es => obj [("error", arr (es.map Json.str))]
  | .ok (s, known) =>
    let a := mkAsked s known
    match a.impossible with
    | some e => e
    | none => match targets s what with
      | .error e => obj [("error", e)]
      | .ok ts =>
        let a := a.pinned (ts.map fun t => match (a.slot t).kind with | .duty _ _ _ _ b => b | _ => t)
        obj [("laws", arr (s.docs.map lawHead)),
          ("facts", arr (known.map fun (i, _) => a.factJson i true)),
          ("taken", some? ((numbered s.c.slots 0).filterMap fun (i, sl) => if sl.kind matches .taken then some (a.factJson i true) else none)),
          ("lists", listsJson s),
          ("quick", if s.quick then Json.bool true else Json.null),
          ("answers", arr (ts.map fun t => a.answer t deep proofs)),
          ("omits", some? (omitsOf s))]

/-- What was asked for. Where a conclusion on the way is open that may be settled already, the answer also says how it comes out if it is. -/
def ask (s : Set_) (facts : List (String × Json)) (what : List String) (deep proofs : Bool) : Json :=
  let r := askPlain s facts what deep proofs
  match r.getObjVal? "answers" with
  | .ok (.arr l) =>
    match (l.toList.filterMap fun x => match x.getObjVal? "shortcuts" with | .ok (.arr c) => c[0]? | _ => none).head? with
    | none => r
    | some c =>
      let name : String := match c.getObjVal? "name" with | .ok (.str n) => n | _ => ""
      match (askPlain s (facts ++ [(name, Json.bool true)]) what false false).getObjVal? "answers" with
      | .ok (.arr m) =>
        let says := m.toList.filterMap fun x => match x.getObjVal? "say" with | .ok (.str t) => some (Json.str t) | _ => none
        r.setObjVal! "if_settled" (obj [("name", name), ("phrase", c.getObjValD "phrase"), ("instead_of", c.getObjValD "instead_of"), ("say", arr says)])
      | _ => r
  | _ => r

/-! ## Forums -/

/-- The places in which different past cases bind, if there are several. -/
def forumsOf (c : Compiled) : List Court :=
  (c.slots.flatMap fun s => match s.kind with
    | .judge _ _ _ _ ps => if ps.any (·.sway == .elsewhere) then leaves (ps.filter fun p => p.sway == .binds || p.sway == .elsewhere) else []
    | _ => []).eraseDups

def forumName : Court → String
  | .district n "" => Court.name (.circuit n)
  | .trial s => s!"the courts of {s}"
  | c => Court.name c

/-- The court and the day that an answer is for, if they were named. -/
def viewJson (c : Compiled) : Json :=
  let court := match c.view.forum with
    | none => none
    | some f => (c.slots.findSome? fun s => match s.kind with | .judge _ _ _ _ (p :: _) => (readForum p.whose f).map Court.name | _ => none).or (some f)
  obj [("forum", match court with | some f => Json.str f | none => Json.null), ("as_of", match c.view.asOf with | some d => Json.str (showDate d) | none => Json.null)]

/-- The same question in each place where other cases bind. `sets` are the laws as they stand there. Added to an answer that does
not come out the same everywhere. -/
def splitJson (sets : List (Court × Set_)) (facts : List (String × Json)) (what : List String) (k : Nat) : Json := Id.run do
  let rows := sets.filterMap fun (c, s) =>
    let r := ask s facts what false false
    match r.getObjVal? "answers" with
    | .ok (.arr l) => l[k]?.map fun x => (c, x)
    | _ => none
  let ranges := (rows.map fun (_, x) => (x.getObjValD "range").compress).eraseDups
  if ranges.length < 2 then return Json.null
  return arr (rows.map fun (c, x) =>
    -- the cases that decide it there
    let because := match sets.find? (·.1 == c) with
      | some (_, s) => match prepare s facts with
        | .ok (s, known) => let a := mkAsked s known
          (List.range a.slots.size).flatMap fun i => match (a.slot i).kind with
            | .judge _ _ _ ws ps => (a.caseViews (a.slot i).ty ws ps).filterMap fun (p, f, c) => if f == "binds" || c == "binds" then some (Json.str (a.src (a.slot i).law p.past.src).title) else none
            | _ => []
        | .error _ => []
      | none => []
    obj [("forum", forumName c), ("status", x.getObjValD "status"), ("say", x.getObjValD "say"), ("range", x.getObjValD "range"), ("because", some? because)])

/-! ## Guesses -/

/-- What the law files say is usually so, for the facts that nobody mentioned: name, value, words. A fact that is given as `null` is said to be
unknown and stays open. -/
def usualOf (s : Set_) (facts : List (String × Json)) : List (String × String × String) := s.c.usual.filterMap fun (i, v, t, except_) =>
  let sl := s.c.slots.getD i default
  let said := facts.map (·.1)
  -- what is usual only for some is taken only if somebody said that it is about them
  if (match except_ with
    | none => false
    | some (j, w) =>
      let other := s.c.slots.getD j default
      match facts.lookup other.head.name with
      | none | some .null => true
      | some x => match readFact other x with | .ok iv => (match iv.isPoint with | some y => y == w | none => true) | .error _ => true) then none else
  if said.any fun n => n == sl.head.name || sl.head.name.startsWith (n ++ "[") then none else some (sl.head.name, showVal sl.ty v, t)

/-- Which guesses a result rests on. `same` says whether the result stays as it is with only these guesses. Nothing, if it stays
without any of them; otherwise those that cannot be left out alone, or all of them if each can. -/
def restsOn (guesses : List (String × Json)) (same : List (String × Json) → Bool) : List String :=
  if guesses.isEmpty || same [] then [] else
  let need := guesses.filter fun g => !same (guesses.filter (·.1 != g.1))
  (if need.isEmpty then guesses else need).map (·.1)

/-- The same as `ask`, when some of the facts were not stated but guessed. An answer that would be different without them says so. -/
def askWith (s : Set_) (facts guesses : List (String × Json)) (what : List String) (deep proofs : Bool) : Json :=
  let guesses := guesses.filter fun g => !g.2.isNull && !facts.any fun f => f.1 == g.1 && !f.2.isNull
  let full := ask s (facts ++ guesses) what deep proofs
  if guesses.isEmpty then full else
  match full.getObjVal? "answers", targets s what with
  | .ok (.arr answers), .ok ts =>
    let rangeWith := fun (gs : List (String × Json)) (t : Nat) => match prepare s (facts ++ gs) with
      | .error _ => none
      | .ok (s, known) => let a := (mkAsked s known).pinned [t]
        some (a.range (match (a.slot t).kind with | .duty _ _ _ _ b => b | _ => t)).iv
    let marked := (answers.toList.zip ts).map fun (j, t) =>
      let r := rangeWith guesses t
      match restsOn guesses fun gs => rangeWith gs t == r with
      | [] => j
      | names => let j := j.setObjVal! "guessed" (arr (names.map Json.str))
        if j.getObjValD "status" == Json.str "settled" then j.setObjVal! "status" "guessed" else j
    (full.setObjVal! "answers" (arr marked)).setObjVal! "guesses" (arr (guesses.map fun g => Json.str g.1))
  | _, _ => full

end Eagle.Query

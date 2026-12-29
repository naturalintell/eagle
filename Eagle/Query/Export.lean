import Eagle.Query.Api

/-!
# Laws as data

For programs that do not run Lean, such as the web page: the compiled steps, the words that go with them, and the
proofs. A certificate can be checked again by anyone who reads `Core/Cert.lean`; the web page does so in the browser
with code of its own.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean Json

def tyJson : Ty → Json
  | .yesno => obj [("t", "yesno")]
  | .money => obj [("t", "money")]
  | .date => obj [("t", "date")]
  | .choice os => obj [("t", "choice"), ("of", arr (os.map Json.str))]
  | .unit u => obj [("t", "unit"), ("unit", match u with | .count => "count" | .days => "days" | .weeks => "weeks" | .months => "months" | .years => "years" | .hours => "hours" | .minutes => "minutes" | .percent => "percent")]

/-- A calculation in words, with places for the values. -/
def workJson (a : Asked) (n : Num) : Json :=
  let mark := fun (x : String) => match a.index x with | some i => s!"\{{i}}" | none => x
  Json.str (filled mark n)

partial def nodeData (a : Asked) : Node → Json
  | .leaf c f => obj [("text", condText a.names c), ("fm", fmJson f), ("on", arr ((Cond.names c).eraseDups.filterMap fun x => (a.index x).map fun i => (i : Json)))]
  | .not m => obj [("not", nodeData a m)]
  | n@(.and ..) => obj [("all", arr ((Asked.nodeJson.ands n).map (nodeData a)))]
  | n@(.or ..) => obj [("any", arr ((Asked.nodeJson.ors n).map (nodeData a)))]

def clauseData (a : Asked) (s : Slot) (c : ClauseInfo) : Json :=
  let day := fun (d : Day) => Json.str (isoDate (dayNumber d.1 d.2.1 d.2.2))
  obj [("pin", c.rule.pin), ("version", if versionText c.rule = "" then Json.null else versionText c.rule), ("since", optJson day c.rule.since), ("before", optJson day c.rule.before), ("src", c.rule.src), ("over", toJson c.over), ("if", optJson (nodeData a) c.cond),
    ("gives", match a.gives s c.rule with | .str t => (match c.rule.val with | .num n => (match n with | .lit .. | .cash _ | .date .. => Json.str t | _ => Json.str (numText a.names n)) | _ => Json.str t) | j => j),
    ("work", match c.rule.val with | .num n => (if (Num.names n).isEmpty then Json.null else workJson a n) | _ => Json.null),
    ("on", match c.rule.val with | .num n => arr ((Num.names n).eraseDups.filterMap fun x => (a.index x).map fun i => (i : Json)) | _ => Json.null)] |>.mergeObj (obj (quoteData c.rule.quote))

def slotData (a : Asked) (s : Slot) : Json :=
  let base := [("name", (s.head.name : Json)), ("yes", s.head.pos), ("no", match s.ty with | .yesno => Json.str (Head.no s.head) | _ => Json.null), ("type", tyJson s.ty),
    ("law", ((a.set.docs.getD s.law default).law.id : Json)),
    -- a right that says what must be done has the kind `duty`, with its breach
    ("element", match s.elem with
      | some i => obj [("kind", i.elem.word), ("title", i.title), ("who", i.who), ("toward", optJson Json.str i.toward), ("act", optJson (nodeData a) i.act)]
      | none => Json.null)]
  match s.kind with
  | .fact over ask => obj (base ++ [("kind", ("fact" : Json)), ("ask", if ask = "" then Json.null else ask), ("within", optJson (fun (n : Nat) => (n : Json)) over)])
  | .rule cs _ => obj (base ++ [("kind", ("rule" : Json)), ("clauses", arr (cs.map (clauseData a s)))])
  | .most up pin src q cs _ => obj (base ++ [("kind", ("most" : Json)), ("up", up), ("pin", pin), ("src", src)] ++ quoteData q ++ [ ("clauses", arr (cs.map (clauseData a s)))])
  | .duty must act cs _ b => obj (base ++ [("kind", ("duty" : Json)), ("must", must), ("act", nodeData a act), ("breach", (b : Json)), ("clauses", arr (cs.map (clauseData a s)))])
  | .breach d => obj (base ++ [("kind", ("breach" : Json)), ("duty", (d : Json))])
  | .judge pin src q ws ps => obj (base ++ [("kind", ("judge" : Json)), ("pin", pin), ("src", src)] ++ quoteData q ++ [
      ("weighs", arr (ws.map fun (w, up) => obj [("on", (w : Json)), ("up", up)])),
      ("cases", arr (ps.map fun p => obj [("src", p.past.src), ("vals", arr (p.vals.map intJson)), ("out", intJson p.out), ("floor", p.past.floors), ("ceiling", p.past.ceils), ("binds", p.sway == .binds), ("why", if p.sway == .binds then Json.null else Json.str (Sway.say id p.ruling.court p.sway).1)]))])
  | .work _ => obj (base ++ [("kind", ("work" : Json))])
  | .taken => obj (base ++ [("kind", ("taken" : Json))])

def srcData (i : SrcInfo) : Json := obj [("title", i.title), ("cite", if i.cite = "" then Json.null else i.cite), ("url", i.url),
  ("court", if i.court = "" then Json.null else i.court), ("decided", if i.date = "" then Json.null else i.date)]

def blocks (s : String) : List String := ((plain s).splitOn "\n\n").map fun x => (x.dropEndWhile Char.isWhitespace).toString

/-- One law, with those that it builds on. -/
def lawData (s : Set_) : Json :=
  let a := mkAsked s []
  let me := s.docs.length - 1
  let d := s.docs.getD me default
  let checked := check s true
  obj [("id", d.law.id), ("title", d.law.title), ("place", d.law.place),
    ("laws", arr (s.docs.map fun d => obj [("id", d.law.id), ("title", d.law.title), ("place", d.law.place), ("file", d.file), ("sha256", Sha.ofString d.text)])),
    ("sources", Json.mkObj (s.docs.map fun d => (d.law.id, Json.mkObj ((d.law.items.filterMap Item.src?).map fun i => (i.id, srcData i))))),
    ("program", progJson s.c.prog), ("box", arr (s.c.box.map ivJson)),
    ("givens", arr (s.c.givens.map fun (t, n) => obj [("text", t), ("fm", fmJson n.fm)])),
    ("slots", arr (s.c.slots.map (slotData a))),
    ("questions", arr ((s.c.questions.filter (·.1 == me)).map fun (_, t, ns) => obj [("text", t), ("want", toJson ns)])),
    ("dated", if s.c.dated.isEmpty then Json.null else toJson s.c.dated),
    ("claims", arr (a_ checked "claims")), ("findings", arr (a_ checked "findings")), ("omits", arr (omitsOf s)),
    ("code", arr ((blocks (d.law.write .code [])).map Json.str)), ("prose", arr ((blocks (d.law.write .prose (extHeads s.docs d.law.id))).map Json.str))]
where a_ (j : Json) (k : String) : List Json := Json.a j k

end Eagle.Query

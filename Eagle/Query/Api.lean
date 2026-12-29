import Eagle.Query.Report
import Eagle.Query.Places
import Eagle.Query.Table
import Eagle.Query.Rule

/-!
# One function for each thing that can be asked

The command line and the agent server both call `call`. Arguments and results are JSON; `render` turns a result into
short text.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean Json

def guideText : String := include_str "../../docs/LANGUAGE.md"

/-- A mistake in a text as data: in words, and where it is. -/
def Trouble.json (t : Trouble) (more : List (String × Json) := []) : Json :=
  obj ([("error", (t.say : Json)), ("file", t.file), ("line", (t.line : Json)), ("column", (t.col : Json))] ++ more)

def fail_ {α} (m : String) : ExceptT Json IO α := throw (obj [("error", m)])

/-- Names of laws: a list, or a string with commas. -/
def idsOf (j : Json) (k : String) : List String := match j.getObjVal? k with
  | .ok (.arr l) => strs l.toList
  | .ok (.str t) => ((t.splitOn ",").map fun x => x.trimAscii.toString).filter (· != "")
  | _ => []

def objOf (j : Json) (k : String) : Except String (List (String × Json)) := match j.getObjVal? k with
  | .ok (.obj m) => .ok m.toList
  | .ok (.str t) => match Json.parse t with | .ok (.obj m) => .ok m.toList | _ => .error s!"`{k}` must be an object"
  | .ok .null => .ok []
  | .ok _ => .error s!"`{k}` must be an object"
  | _ => .ok []

def listOf (j : Json) (k : String) : List Json := match j.getObjVal? k with
  | .ok (.arr l) => l.toList
  | .ok (.str t) => match Json.parse t with | .ok (.arr l) => l.toList | _ => []
  | _ => []

/-- Laws by name, compiled together. They are kept until a file changes. -/
def pick (lib : Lib) (ids : List String) (view : View := {}) : ExceptT Json IO Set_ := do
  if lib.files.isEmpty then fail_ lib.nothing
  if ids.isEmpty then fail_ ("say which law; there are: " ++ String.intercalate ", " lib.ids)
  let key := ids ++ (match view.forum with | some f => ["forum " ++ f] | none => []) ++ (match view.asOf with | some d => [s!"as of {d}"] | none => []) ++ (match view.court with | some c => ["court " ++ Court.name c] | none => [])
  let key := key ++ view.lists.map fun l => s!"list {l.group} {l.more} {l.members}"
  if let some s := (← lib.sets.get).lookup key then return s
  if let some e := ids.findSome? fun id => (lib.find id).bind fun f => match f.doc.get with | .error e => some e | .ok _ => none then throw e.json
  match gather lib.get ids with
  | .error e => fail_ e
  | .ok ds => match compileDocs ds view with
    | .error e => throw e.json
    | .ok s => lib.sets.modify fun l => (key, s) :: l.take 63; return s

/-! ## Quotes -/

def squash (s : String) : String := Id.run do
  let mut out : List Char := []
  let mut gap := false
  for c in s.toList do
    -- a law file cannot hold double quotation marks inside a quote, so all kinds of them count as one
    let c := if ['’', '‘', '“', '”', '"'].contains c then '\'' else c
    if isSpace c || c == nbsp then gap := true
    else
      if gap && !out.isEmpty then out := ' ' :: out
      gap := false; out := c :: out
  return String.ofList out.reverse

/-- Every quote with the file that should hold it. -/
def quotesOf (d : Doc) (all : List Doc) : List (String × String × String × String × String) :=
  let srcs := (d :: all).flatMap (·.law.items.filterMap Item.src?)
  let file := fun (id : String) => ((srcs.find? (·.id == id)).map (·.file)).getD ""
  d.law.items.flatMap fun
    | .define h _ rs _ | .duty h _ _ rs _ | .element _ h _ _ _ rs _ => rs.map fun r => (s!"{h.name} §{r.pin}", r.pin, r.src, r.quote, file r.src)
    | .table h _ es => es.map fun e => (s!"{h.name} §{e.pin}", e.pin, e.src, e.quote, file e.src)
    | .schedule h _ _ bs => bs.map fun b => (s!"{h.name} §{b.pin}", b.pin, b.src, b.quote, file b.src)
    | .total h _ _ pin src q => [(s!"{h.name} §{pin}", pin, src, q, file src)]
    | .most _ h _ pin src q rs _ => (s!"{h.name} §{pin}", pin, src, q, file src) :: rs.map fun r => (s!"{h.name} §{r.pin}", r.pin, r.src, r.quote, file r.src)
    | .overruled old new q _ _ => [(s!"overruled {old}", old, new, q, file new)]
    | .judge h _ pin src q _ _ => [(s!"{h.name} §{pin}", pin, src, q, file src)]
    | _ => []

/-- A text with the places of its section signs, its line ends and whatever stands in quotation marks, so that many places in it can be found without
reading it again. -/
structure Indexed where
  text : Array Char
  signs : Array Nat
  ends : Array Nat
  quoted : Std.HashMap String Nat

def indexed (s : String) : Indexed :=
  let text := (s.toList.map fun c => if c == nbsp then ' ' else c).toArray
  let all := fun (x : Char) => (Array.range text.size).filter fun i => text[i]! == x
  let marks := (Array.range text.size).filter fun i => ['"', '“', '”'].contains text[i]!
  let quoted := (marks.zip (marks.extract 1 marks.size)).foldl (init := {}) fun (m : Std.HashMap String Nat) (i, j) => m.insertIfNew (String.ofList (text.extract (i + 1) j).toList) (i + 1)
  ⟨text, all '§', all '\n', quoted⟩

/-- How many of these places, which go up, come before `i`. -/
def before (xs : Array Nat) (i : Nat) : Nat := Id.run do
  let mut (a, b) := (0, xs.size)
  while a < b do
    let m := (a + b) / 2
    if xs[m]! < i then a := m + 1 else b := m
  return a

/-- Do the characters of `p` stand at place `i`? -/
def Indexed.has (x : Indexed) (i : Nat) (p : Array Char) : Bool := i + p.size ≤ x.text.size && Nat.all p.size fun k _ => x.text[i + k]! == p[k]!

/-- The first place of `p` between `a` and `b`. -/
def Indexed.find (x : Indexed) (p : Array Char) (a b : Nat) : Option Nat := Id.run do
  let mut i := a
  while i + p.size ≤ b do
    if x.has i p then return some i
    i := i + 1
  return none

/-- Line and column of a quote: the first place after its provision where the words stand. An empty quote is at its provision. -/
def Indexed.at (x : Indexed) (pin q : String) : Nat × Nat :=
  let place := fun (i : Nat) => let n := before x.ends i; (n + 1, if n == 0 then i + 1 else i - x.ends[n - 1]!)
  if let some i := if noWords q then none else x.quoted[q]? then place i else
  let p := pin.toList.toArray
  let q' := q.toList.toArray
  let size := x.text.size
  -- the provision with this number, wherever it is named, and the text up to the next one
  let named := (x.signs.filter fun i => x.has (i + 1) p).toList
  let parts := (named.zip (named.drop 1 ++ [size])).map fun (i, to) => (i, i + 1 + p.size, to)
  let found := if noWords q then
      parts.findSome? fun (i, a, to) =>
        let to := min to ((x.ends.find? (a ≤ ·)).getD size)
        let line := (String.ofList (x.text.extract a to).toList).replace "“" "\"" |>.replace "”" "\""
        if line.startsWith " " && noWords ((line.splitOn "\"").getD 1 "x") then some i else none
    else (((0, 0, named.headD size) :: parts).findSome? fun (_, a, to) => x.find q' a to).or (x.find q' 0 size)
  place (found.getD 0)

/-- The place of `q` in `t` from byte `a` on, but before `b`. -/
def bytesAt (t q : ByteArray) (a b : Nat) : Option Nat := Id.run do
  if q.size == 0 then return some a
  let first := q[0]!
  let mut i := a
  while i < b && i + q.size ≤ t.size do
    if t[i]! == first && Nat.all q.size fun k _ => t[i + k]! == q[k]! then return some i
    i := i + 1
  return none

def quoteTrouble (lib : Lib) (d : Doc) (all : List Doc) : IO (List Json) := do
  let mut out := #[]
  -- the words of each file, and where the last quote was found: the next one is seldom far from it
  let mut cache : List (String × ByteArray × Nat) := []
  let text_ : Thunk Indexed := Thunk.mk fun _ => indexed d.text
  let trouble := fun (kind place pin q say : String) =>
    let (l, c) := text_.get.at pin q
    obj [("kind", kind), ("where", place), ("file", d.file), ("line", (l : Json)), ("column", (c : Json)), ("say", say)]
  for (place, pin, src, q, file) in quotesOf d all do
    if noWords q then
      out := out.push (trouble "not quoted" place pin q s!"the official words of §{pin} of {src} are left out, so nothing was compared with the official text")
      continue
    let (text, last) ← match cache.lookup file with
      | some c => pure c
      | none => do
        let p := lib.root / file
        let t ← if let some t := lib.texts.lookup file then pure (squash t) else if file != "" && (← p.pathExists) then squash <$> IO.FS.readFile p else pure ""
        cache := (file, t.toUTF8, 0) :: cache; pure (t.toUTF8, 0)
    if text.size == 0 then out := out.push (trouble "no source text" place pin q s!"the text of {src} is not at {file}")
    else
      let words := (squash q).toUTF8
      match (bytesAt text words last text.size).or (bytesAt text words 0 last) with
      | some i => cache := cache.map fun (f, t, k) => (f, t, if f == file then i else k)
      | none => out := out.push (trouble "quote not found" place pin q s!"these words are not in {file}: “{q}”")
  return out.toList

/-! ## Laws -/

def lawCard (d : Card) : Json := obj [("id", d.id), ("title", d.title), ("place", d.place), ("uses", some? (d.uses.map Json.str)),
  ("questions", arr (d.questions.map Json.str))]

/-- How current the text of each statute or regulation is, from the first lines of the file that holds it. -/
def currentOf (root : System.FilePath) (s : Set_) : IO (List Json) := do
  let srcs := ((s.docs.flatMap (·.law.items.filterMap Item.src?)).filter (!·.isCase)).foldl (init := []) fun l x => if l.any (·.file == x.file) then l else l ++ [x]
  srcs.filterMapM fun x => (do
    let h ← IO.FS.Handle.mk (root / x.file) .read
    let mut found := ""; let mut got := ""
    for _ in List.range 6 do
      let l := (← h.getLine).trimAscii.toString
      if l.startsWith "Current to: " && found == "" then 
        -- a date, or a public law with its date; what the publisher adds in brackets is left out
        let t := ((l.drop 12).toString.splitOn ", except").headD ""
        found := "current to " ++ (if t.startsWith "Public Law" then t else (t.splitOn " (").headD "")
      if l.startsWith "Retrieved: " && got == "" then got := "retrieved " ++ (l.drop 11).toString
    let text := String.intercalate ", " ([found, got].filter (· != ""))
    return if text == "" then none else some (obj [("title", x.title), ("text", text), ("file", x.file)]) : IO (Option Json)).catchExceptions fun _ => pure none

def claimsText (j : Json) : List String := if (a j "claims").isEmpty then [] else
  "Claims to check, not part of the law:" :: (a j "claims").map fun c => s!"- {match s c "status" with | "proved" => "PROVED" | "false" => "FALSE" | _ => "NOT SETTLED"}: {s c "text"}  [{s c "id"}]"

def lawDetail (s : Set_) : Json :=
  let a := mkAsked s []
  let me := s.docs.length - 1
  let slots := numbered s.c.slots 0
  let facts := slots.filter fun (i, _) => i < s.c.prog.n
  obj [("law", lawCard (s.docs.getD me default).card),
    ("facts", arr (facts.map fun (i, sl) => obj [("name", sl.head.name), ("kind", kindText sl.ty), ("options", optionsOf sl.ty), ("phrase", sl.head.pos),
      ("usual", match s.c.usual.find? (·.1 == i) with | some (_, v, _, u) => Json.str (showVal sl.ty v ++ match u with | some (j, w) => let o := s.c.slots.getD j default; s!" if {o.head.name} is given and is not {showVal o.ty w}" | none => "") | none => Json.null),
      ("ask", match sl.kind with | .fact _ q => q | _ => ""), ("window", match sl.kind with | .fact (some n) _ => Json.str s!"total within any {n} days in a row{if n ≤ 370 then s!", which can touch {touched ((periodOf (if n ≤ 200 then "month" else "year")).getD id) n false} calendar {if n ≤ 200 then "months" else "years"}" else ""}" | _ => Json.null),
      ("law", (s.docs.getD sl.law default).law.id)])),
    ("conclusions", arr ((slots.filter fun (i, sl) => s.c.prog.n ≤ i && sl.head.name != "" && !(sl.kind matches .breach _)).map fun (_, sl) =>
      obj [("name", sl.head.name), ("phrase", sl.head.pos), ("kind", match sl.kind with | .duty .. => "a duty" | .judge .. => "decided by a court, within past cases" | _ => kindText sl.ty), ("options", optionsOf sl.ty), ("element", elemJson a.names sl), ("law", (s.docs.getD sl.law default).law.id)])),
    -- the same by kind: which rights, which powers, …
    ("elements", some? (Elem.all.filterMap fun e =>
      let mine := slots.filterMap fun (_, sl) => if sl.elem.any (·.elem = e) then some (Json.str sl.head.name) else none
      if mine.isEmpty then none else some (obj [("kind", e.word), ("heading", e.noun.2), ("names", arr mine)]))),
    ("questions", arr ((s.c.questions.filter (·.1 == me)).map fun (_, t, ns) => obj [("text", t), ("answers", arr (ns.map fun n => Json.str (a.slot n).head.name))])),
    ("lists", some? ((s.docs.getD me default).law.items.filterMap fun | .each g p q => some (obj [("name", g), ("of", p), ("ask", q),
      ("facts", arr ((facts.filter fun (_, sl) => (eachOf (s.docs.map (·.law))).lookup sl.head.name == some g).map fun (_, sl) => Json.str sl.head.name))]) | _ => none)),
    ("claims", some? ((a.claims false).map fun c => obj [("id", c.getObjValD "id"), ("text", c.getObjValD "text"), ("status", c.getObjValD "status")])),
    ("omits", some? (omitsOf s))]

/-! ## The functions -/

def readText (lib : Lib) (name text : String) (uses : List String) (view : View := {}) : ExceptT Json IO Set_ := do
  match readLaw name text with
  | .error e => throw (e.json [("hint", "call compile without text to read how laws are written")])
  | .ok d =>
    -- the law itself replaces one with the same name in the library
    match gather (fun id => if id == d.law.id then .ok d else lib.get id) (uses ++ [d.law.id]) with
    | .error e => fail_ e
    | .ok ds => match compileDocs ds view with
      | .error e => throw e.json
      | .ok s => return s

/-- Make the folder for a report: the one that was asked for, or a new one in the current folder, or else in the home folder. -/
def reportFolder (root : System.FilePath) (asked name : String) : IO (Except String System.FilePath) := do
  let here ← IO.currentDir
  let home := (← IO.getEnv "HOME").map fun h => (h : System.FilePath) / "eagle-reports" / name
  let own := if here == root then here / "out" / name else here / "eagle-reports" / name
  let cands : List System.FilePath := if asked != "" then [asked] else (if here.toString == "/" then [] else [own]) ++ home.toList
  for c in cands do
    -- a link in the folder could lead the writing to a file elsewhere
    for f in ["report.lean", "report.json", "report.html"] do
      let link ← (do return (← (c / f).symlinkMetadata).type == .symlink : IO Bool).catchExceptions fun _ => pure false
      if link then return .error s!"{c / f} is a link to another file; name another folder"
    let ok ← (do IO.FS.createDirAll c; IO.FS.writeFile (c / "report.lean") ""; pure true : IO Bool).catchExceptions fun _ => pure false
    if ok then return .ok c
  return .error s!"the report cannot be written to {String.intercalate " or " (cands.map (·.toString))}; name another folder"

/-- Let Lean itself read the proofs, if it is here with Eagle's own files. -/
def kernelSays (root file : System.FilePath) : IO String := do
  let absent := kernelAbsent
  if !((← (root / "lakefile.toml").pathExists) && (← (root / ".lake" / "build" / "lib").pathExists)) then return absent
  (do
    let o ← IO.Process.output { cmd := "lake", args := #["env", "lean", (← IO.FS.realPath file).toString], cwd := some root }
    if o.exitCode = 0 && (o.stdout.splitOn "sorry").length < 2 then return kernelOk
    -- only what Lean says about the report itself counts as a refusal
    if (o.stdout.splitOn "report.lean:").length > 1 && (o.stdout.splitOn "unknown module").length < 2 then return s!"Lean did not accept them: {o.stdout.take 300}"
    return absent : IO String).catchExceptions fun _ => pure absent

def dirName (p : System.FilePath) : String := p.toString

/-- What was taken as usual, as far as it matters. -/
def usualJson (l : List (String × String × String)) (matters : String → Bool) : String × Json :=
  ("usual", some? ((l.filter fun p => matters p.1).map fun (k, v, t) => obj [("name", k), ("value", v), ("text", t)]))

/-- An answer that rests on what is usual and on no guess of the one who asks counts as settled, and says what it takes as usual. -/
def asUsual (l : List (String × String × String)) (x : Json) : Json :=
  let (mine, theirs) := (strs (a x "guessed")).partition fun n => l.any (·.1 == n)
  if mine.isEmpty then x else
  let x := (x.setObjVal! "guessed" (if theirs.isEmpty then Json.null else arr (theirs.map Json.str))).setObjVal! "as_usual" (arr (mine.map Json.str))
  if theirs.isEmpty && s x "status" == "guessed" then x.setObjVal! "status" "settled" else x

/-- Every argument that some tool takes. -/
def argNames : List String := ["law", "text", "uses", "facts", "guesses", "want", "why", "proofs", "search", "form", "claims_apart", "plan", "against", "to",
  "question", "folder", "date", "report", "forum", "as_of", "quick", "file", "rows", "columns", "words", "also", "name", "group", "keep", "all", "row", "chain", "rule", "when", "claim", "most", "more", "full"]

/-- What a tool has no use for, and what to give instead. An argument is never dropped without a word. -/
def notFor (tool k : String) : Option String :=
  let rows := "to choose the lines of the file, give the condition as “keep”"
  match tool with
  | "table" =>
    if ["when", "where", "filter", "only", "if"].contains k then some rows
    else if ["claim", "most", "rule"].contains k then some "that belongs to the tool `rule`; what is to be worked out beside the conclusions goes into “also”"
    else if ["plan", "row"].contains k then some "that belongs to the tool `path`"
    else if ["sum", "totals", "total", "count", "formulas", "compute"].contains k then some "formulas go into “also”, for example \"also\": {\"paid\": \"sum(amount)\"}" else none
  | "path" => if ["when", "where", "filter"].contains k then some rows else if ["columns", "also", "group", "name", "words", "chain", "more"].contains k then some "that belongs to the tool `table`" else none
  | "rule" => if ["file", "rows", "columns", "also", "group", "keep", "name", "words", "chain", "more"].contains k then some "that belongs to the tool `table`; `rule` looks at every possible case" else none
  | "ask" => if ["file", "rows", "columns", "also", "group", "keep", "when", "where", "name", "words", "chain", "more"].contains k then some "that belongs to the tool `table`; `ask` works out one case" else none
  | _ => none

/-- The files that the person gave, with their columns, so that nobody copies them. -/
def attached : IO (List Json) := (do
  let some dir ← IO.getEnv "EAGLE_FILES" | return []
  let es ← (dir : System.FilePath).readDir
  let mut out := []
  for e in es do
    if let .ok sh := readSheet (← IO.FS.readFile e.path) then
      -- a column with few different words says which, so that no kind of line is overlooked
      let words := sh.heads.zipIdx.filterMap fun (h, i) =>
        let cells := sh.rows.map fun r => r.getD i .blank
        let texts := (cells.filterMap fun | .text t => some t | _ => none)
        let kinds := texts.eraseDups
        if texts.length < 4 || kinds.length > 12 || cells.any (fun c => !(c matches .text _) && c != .blank) then none else
        some s!"{h}: {String.intercalate ", " (kinds.map fun k => s!"“{(k.take 60).toString}”")}{if cells.contains .blank then ", or blank" else ""}"
      out := out ++ [Json.str s!"{e.fileName} ({sh.rows.length} rows; columns {String.intercalate ", " sh.heads}{if words.isEmpty then "" else s!". Words in them: {String.intercalate "; " words}"})"]
  return out : IO (List Json)).catchExceptions fun _ => pure []

/-- The table that `file` names or `rows` holds. The other attached files, and those that `more` names, can be looked into by formulas. -/
def sheetOf (j : Json) : ExceptT Json IO Sheet := do
  let dir ← (IO.getEnv "EAGLE_FILES" : IO (Option String))
  let fileOf := fun (f : String) => (do
    -- the folder of the files that the person gave, if the program that runs this server says where it is
    let p : System.FilePath := match dir with | some d => (d : System.FilePath) / ((f : System.FilePath).fileName.getD f) | none => f
    if (← p.pathExists) && !(← p.isDir) then return some (← IO.FS.readFile p) else return none : IO (Option String))
  let read := fun (what t : String) => (match readSheet t with | .ok s => pure s | .error e => fail_ s!"{what}{e}" : ExceptT Json IO Sheet)
  let text ← match s j "rows", s j "file" with
    | "", "" => fail_ "say which table: `file` for a file that was attached, or `rows` for the lines themselves, the first with the names of the columns"
    | "", f => do
      match ← (fileOf f : IO (Option String)) with
      | some t => pure t
      | none => fail_ s!"there is no file {f}; give the lines of the table as `rows`"
    | t, _ => pure t
  let sheet ← read "" text
  let named ← match j.getObjVal? "more" with
    | .ok (.obj m) => m.toList.mapM fun (k, v) => do
      let v := jsonText v
      if (v.splitOn "\n").length > 1 then return (k, ← read s!"{k}: " v) else
      match ← (fileOf v : IO (Option String)) with
      | some t => return (k, ← read s!"{k}: " t)
      | none => fail_ s!"{k}: there is no file {v}; give the name of an attached file or its lines, the first with the names of the columns"
    | _ => pure []
  let found ← match dir with
    | none => pure []
    | some d => ((do
        let es ← (d : System.FilePath).readDir
        es.toList.filterMapM fun e => do
          match readSheet (← IO.FS.readFile e.path) with
          | .ok sh => return some ((e.path.fileStem.getD e.fileName), sh)
          | .error _ => return none : IO (List (String × Sheet))).catchExceptions fun _ => pure [] : IO (List (String × Sheet)))
  let all := named ++ found.filter fun f => !named.any (·.1 == f.1)
  return { sheet with others := all.map fun (k, sh) => (k, sh.heads, sh.rows.map fun r => r ++ List.replicate (sh.heads.length - r.length) Cell.blank) }

def call (lib : Lib) (tool : String) (j : Json) : ExceptT Json IO Json := do
  if let .obj m := j then
    if let some (k, hint) := m.toList.findSome? fun p => (notFor tool p.1).map fun h => (p.1, h) then fail_ s!"`{tool}` has no argument “{k}”: {hint}"
    if let some (k, _) := m.toList.find? fun p => !argNames.contains p.1 then
      fail_ s!"there is no argument “{k}”{match argNames.find? (close k) with | some n => s!"; did you mean “{n}”?" | none => ""}"
  let facts ← match objOf j "facts" with | .ok f => pure f | .error e => fail_ e
  let guesses ← match objOf j "guesses" with | .ok f => pure f | .error e => fail_ e
  let want := idsOf j "want"
  let asOf ← match s j "as_of" with
    | "" => pure none
    | t => match readDate t with | .ok d => pure (some d) | .error e => fail_ s!"as_of: {e}"
  -- a city stands for its state
  let forum := match s j "forum" with
    | "" => none
    | t => some (if (readForum .federal t).isSome then t else (stateOfCity t).getD t)
  let lists ← match listsIn facts with | .ok l => pure l | .error e => fail_ e
  if let .ok (g :: _) := listsIn guesses then fail_ s!"{g.group}: who is on the list is a fact, not a guess; leave out what you do not know about a member, or guess it by name, as in `pay[1]`"
  let view : View := { forum, asOf, lists }
  -- the text of a law can stand in for its name
  let under := fun (v : View) => (match j.getObjVal? "text" with
    | .ok (.str t) => readText lib "text" t (idsOf j "uses") v
    | _ => pick lib (idsOf j "law") v : ExceptT Json IO Set_)
  let subject := under view
  match tool with
  | "laws" =>
    match idsOf j "law" with
    | [] =>
      let ws := (((lower (s j "search")).map fun c => if c.isAlphanum then c else ' ').splitOn " ").filter (· != "")
      if lib.files.isEmpty then fail_ lib.nothing
      -- a law that is called by its name comes first
      let called := lib.cards.filter fun c => c.id == (lower (s j "search")).trimAscii.toString
      let found := called.map ((100.0 : Float), ·) ++ (nearFirst (s j "search") (rank lib.cards ws (s j "search"))).filter fun p => !called.any (·.id == p.2.id)
      let ds := if ws.isEmpty && (sections (s j "search")).isEmpty then lib.cards else found.map (·.2)
      -- of the questions that a law answers, those that share the most words with the search stand first
      let same := fun (q : String) => (ws.filter fun w => ((lower q).splitOn w).length > 1).length
      let ds := ds.map fun c => { c with questions := (c.questions.zipIdx.mergeSort fun a b => same a.1 > same b.1 || (same a.1 == same b.1 && a.2 ≤ b.2)).map (·.1) }
      -- the law or the two that fit best come with their facts, which saves a call
      let top := (found.headD (0.0, default)).1
      let best ← ((found.take 2).filter fun p => p.1 ≥ 0.6 * top).mapM fun p => do
        let st ← pick lib [p.2.id]
        return (lawDetail st).mergeObj (obj [("current", some? (← currentOf lib.root st))])
      return obj [("best", some? best), ("files", some? (← attached)), ("notice", some? ((placeNotice (s j "search") lib.cards).map Json.str)), ("laws", arr (ds.map lawCard)), ("broken", some? ((lib.files.filterMap fun f => if f.card.get.isSome then none else match f.doc.get with | .error e => some e | .ok _ => none).map fun t => Json.str t.say))]
    | ids =>
      let st ← pick lib ids
      let d := st.docs.getLastD default
      match s j "form" with
      | "" | "facts" => do
        let current ← currentOf lib.root st
        return (lawDetail st).mergeObj (obj [("current", some? current), ("files", some? (← attached))])
      | form =>
        -- agents read a claim as if it were the law; they get the claims apart, each with whether it is true
        let apart := b j "claims_apart"
        let law := if apart then { d.law with items := d.law.items.filter fun i => !(i matches .claim ..) } else d.law
        let text := if form == "prose" then writtenOut .prose (extHeads st.docs d.law.id) law else if apart then writtenOut .code [] law else d.text
        return obj [("text", text), ("claims", if apart then (lawDetail st).getObjValD "claims" else Json.null)]
  | "ask" =>
    let st ← subject
    let st := { st with quick := b j "quick" }
    let usual := usualOf st (facts ++ guesses)
    let guesses := guesses ++ usual.map fun (k, v, _) => (k, Json.str v)
    let r := askWith st facts guesses want (!(match j.getObjVal? "why" with | .ok (.bool false) => true | _ => false)) (b j "proofs")
    if has r "error" then return r
    let r := r.mergeObj (viewJson st.c)
    -- where past cases bind in some places only: the answer in each of them
    let fs := if view.forum.isSome then [] else forumsOf st.c
    let r ← if fs.isEmpty then pure r else do
      let sets ← fs.mapM fun c => return (c, ← under { view with court := some c })
      let answers := (numbered (a r "answers") 0).map fun (k, x) => if s x "status" == "settled" then x else x.mergeObj (obj [("split", splitJson sets (facts ++ guesses) want k)])
      pure (r.setObjVal! "answers" (arr answers))
    let current ← currentOf lib.root st
    let shown := usualJson usual fun k => (a r "answers").any fun x => (strs (a x "guessed")).contains k
    -- what is usual is not among the facts that somebody gave
    let r := r.setObjVal! "facts" (arr ((a r "facts").filter fun f => !usual.any (·.1 == s f "name")))
    return (r.setObjVal! "answers" (arr ((a r "answers").map (asUsual usual)))).mergeObj (obj [("current", some? current), shown])
  | "table" =>
    -- a file can also be counted and added up without any law
    let st ← if (idsOf j "law").isEmpty && s j "text" == "" then
        (match compileDocs [⟨"no law", "", { id := "no_law", title := "No law", place := "", uses := [], items := [] }, []⟩] view with
          | .ok c => (pure c : ExceptT Json IO Set_) | .error e => fail_ e.msg)
      else subject
    let sheet ← sheetOf j
    let cols ← match objOf j "columns" with | .ok f => pure f | .error e => fail_ e
    let also ← match objOf j "also" with | .ok f => pure f | .error e => fail_ e
    -- a formula with commas is one formula
    let texts := fun (k : String) => match j.getObjVal? k with | .ok (.arr l) => strs l.toList | .ok (.str "") => [] | .ok (.str t) => [t] | _ => []
    -- the columns may already have the names of the facts
    let same := if !(texts "group").isEmpty || (cols.isEmpty && !also.isEmpty) then [] else sameNames st sheet ((facts ++ guesses ++ cols).map (·.1))
    let cols := cols ++ same.map fun n => (n, Json.str s!"\"{n}\"")
    if cols.isEmpty && also.isEmpty && !(want.any fun w => (w.splitOn "(").length > 1) then fail_ "say with `columns` which column or formula gives each fact, for example {\"pay_rate\": \"rate\", \"day_1\": \"sum(hours if weekday(date) = Sunday)\"}"
    let usual := usualOf st (facts ++ guesses ++ cols)
    let guesses := guesses.filter fun g => !g.2.isNull && !facts.any fun f => f.1 == g.1 && !f.2.isNull
    -- only what bears on the conclusions that are asked for is worth saying
    let named := want ++ ((also ++ cols).flatMap fun p => ((jsonText p.2).map fun c => if c.isAlphanum || c == '_' then c else ' ').splitOn " ")
    let taken := (namedSlots st).filterMap fun p => if (facts ++ guesses ++ cols).any (·.1 == p.2.head.name) then some p.1 else none
    let under := cone st.c.prog (known := taken) ((match targets st want with | .ok l => l | .error _ => []) ++ (namedSlots st).filterMap fun p => if st.c.prog.n ≤ p.1 && named.contains p.2.head.name then some p.1 else none)
    let bears := fun (k : String) => (namedSlots st).any fun p => p.2.head.name == k && under.contains p.1
    match tableOf st sheet (facts ++ guesses ++ usual.map fun (k, v, _) => (k, Json.str v)) cols (o j "words") also (texts "name") (texts "group") (texts "chain") (s j "keep") want (b j "all") with
    | .error es => throw (obj [("error", arr (es.map Json.str))])
    | .ok r =>
      let r := r.mergeObj (obj [usualJson usual bears])
      let r := if same.isEmpty then r else r.setObjVal! "notes" (arr (a r "notes" ++ [Json.str s!"taken from the columns of the same name: {String.intercalate ", " same}"]))
      return if guesses.isEmpty then r else r.setObjVal! "guessed" (arr (guesses.map fun g => Json.str s!"{g.1} = {jsonText g.2}"))
  | "rule" =>
    let st ← subject
    let own ← match objOf j "rule" with | .ok f => pure f | .error e => fail_ e
    let list := fun (k : String) => match j.getObjVal? k with | .ok (.arr l) => l.toList.map (k, ·) | .ok (.str "") => [] | .ok (.str t) => [(k, Json.str t)] | _ => []
    -- one formula, however it is packed
    let most := match j.getObjVal? "most" with
      | .ok (.arr l) => (l.toList.map jsonText).headD ""
      | .ok (.obj m) => ((m.toList.map fun p => jsonText p.2).headD "")
      | _ => let t := s j "most"; match Json.parse t with | .ok (.obj m) => (m.toList.map fun p => jsonText p.2).headD "" | .ok (.arr l) => (l.toList.map jsonText).headD "" | _ => t
    match ruleOf st facts own (list "when") (list "claim") most with
    | .error es => throw (obj [("error", arr (es.map Json.str))])
    | .ok r => return r
  | "path" =>
    let st ← subject
    let more ← if s j "rows" == "" && s j "file" == "" then pure [] else do
      let sheet ← sheetOf j
      match eventsOf sheet (o j "row") (s j "keep") with
      | .ok l => pure l
      | .error es => throw (obj [("error", arr (es.map Json.str))])
    let usual := usualOf st (facts ++ guesses)
    let r := askPath st facts (guesses ++ usual.map fun (k, v, _) => (k, Json.str v)) (more ++ listOf j "plan") want (b j "proofs")
    return (asUsual usual r).mergeObj (obj [usualJson usual fun k => (strs (a r "guessed")).contains k])
  | "check" =>
    let st ← subject
    match j.getObjVal? "against" with
    | .ok (.str t) =>
      -- a name, or a new text of the same law
      let new ← if (lib.find t).isSome then pick lib [t] else readText lib "against" t (idsOf j "uses")
      return compare st new (b j "proofs")
    | _ =>
      let me := st.docs.getLastD default
      let q ← quoteTrouble lib me st.docs
      let forms := ((writeTrouble st.docs me).map fun t => obj [("kind", "one form only"), ("where", me.law.id), ("say", s!"the law cannot be written both as code and as prose: {t}")]).toList
      let r := check st (b j "proofs")
      return r.setObjVal! "findings" (arr (q ++ forms ++ a r "findings"))
  | "compile" =>
    match j.getObjVal? "text" with
    | .ok (.str _) =>
      let st ← subject
      let d := st.docs.getLastD default
      let q ← quoteTrouble lib d st.docs
      let ext := extHeads st.docs d.law.id
      if let some t := lostSpaces ext d.law then fail_ t
      let trouble := writeTrouble st.docs d
      return obj [("ok", trouble.isNone), ("law", d.law.id), ("facts", (st.c.prog.n : Json)), ("steps", (st.c.prog.steps.length : Json)),
        ("round_trip", match trouble with | none => "both forms read back as the same law (theorem Law.read_write)" | some t => t),
        ("warnings", match runTogether (ext ++ heads d.law.items) with | some t => arr [Json.str t] | none => Json.null), ("quotes", some? q), ("code", if s j "to" == "prose" then Json.null else Json.str (writtenOut .code [] d.law)),
        ("prose", if s j "to" == "code" then Json.null else Json.str (writtenOut .prose ext d.law))]
    | _ => return obj [("guide", guideText)]
  | "report" =>
    let st ← subject
    let now := s j "date"
    let guesses := guesses ++ (usualOf st (facts ++ guesses)).map fun (k, v, _) => (k, Json.str v)
    match makeReport st facts guesses want (s j "question") now with
    | .error e => throw e
    | .ok r =>
      let name := ((s r.json "seal").take 12).toString
      let dir ← match ← (reportFolder lib.root (s j "folder") name : IO _) with
        | .ok d => pure d
        | .error e => fail_ e
      IO.FS.writeFile (dir / "report.lean") r.lean
      let kernel ← kernelSays lib.root (dir / "report.lean")
      IO.FS.writeFile (dir / "report.json") (r.json.pretty ++ "\n")
      IO.FS.writeFile (dir / "report.html") (pageHtml r.json r.lean kernel)
      let ok := kernel == kernelOk || kernel == kernelAbsent
      return obj [("ok", ok), ("page", dirName (dir / "report.html")), ("data", dirName (dir / "report.json")), ("proof", dirName (dir / "report.lean")),
        ("seal", s r.json "seal"), ("kernel", kernel), ("says", arr ((a (o r.json "result") "answers").map fun x => Json.str (s x "say")))]
  | "verify" =>
    let src ← match j.getObjVal? "report" with
      | .ok (.str p) => (do
          let p : System.FilePath := p
          if ← p.pathExists then IO.FS.readFile p else pure p.toString : IO String)
      | .ok x => pure x.compress
      | _ => fail_ "say which report: the path of its report.json"
    match Json.parse src with
    | .ok r =>
      let v := verifyReport r fun id => (lib.get id).toOption
      let mut ok := v.ok; let mut notes := v.notes
      -- the page and the Lean file that lie beside the data
      if let .ok (.str p) := j.getObjVal? "report" then
        let dir := (p : System.FilePath).parent.getD "."
        let mut same : List String := []
        for (f, fits) in ([("report.lean", fun t => t == v.lean), ("report.html", fun t => t == pageHtml r v.lean kernelOk || t == pageHtml r v.lean kernelAbsent)] : List (String × (String → Bool))) do
          if v.lean != "" && (← (dir / f).pathExists) then
            if fits (← (IO.FS.readFile (dir / f) : IO _)) then same := same ++ [f] else ok := false; notes := notes ++ [s!"{f}, which lies beside it, is not the one that belongs to this report"]
        if !same.isEmpty then notes := notes ++ [s!"{String.intercalate " and " same} beside it {if same.length = 1 then "is" else "are"} the same as made again"]
      let mut found := 0; let mut missing := false; let mut bare := 0
      for d in v.docs do
        let t ← (quoteTrouble lib d v.docs : IO _)
        for q in t do
          if s q "kind" == "not quoted" then bare := bare + 1
          else if s q "kind" == "quote not found" then ok := false; notes := notes ++ [s!"{s q "where"}: {s q "say"}"] else missing := true
        found := found + (quotesOf d v.docs).length - t.length
      notes := notes ++ [s!"{found} quotes were found in the saved official texts{if missing then "; for others there is no saved text here" else ""}{if bare > 0 then s!"; {plural bare "provision is" "provisions are"} named without the official words" else ""}",
        "NOT checked: that the facts are true, who made the report and when, the wording of the question, and whether the law file says what the law means"]
      return obj [("ok", ok), ("notes", arr (notes.map Json.str))]
    | .error _ => fail_ "that is not the data file of a report; give the path of report.json"
  | t => fail_ s!"there is no `{t}`"

/-- What a law needs and what it can be asked, for an agent. Conclusions that no usual question names are listed by name only. -/
def detailText (j : Json) : List String :=
  let usual := ((a j "questions").flatMap fun q => strs (a q "answers")).eraseDups
  let (first, rest) := ((a j "conclusions").filter fun c => !has c "element").partition fun c => usual.contains (s c "name") || s c "kind" == "a duty"
  let (first, rest) := if first.isEmpty then (rest, []) else (first, rest)
  [s!"{s (o j "law") "id"}: {s (o j "law") "title"} ({s (o j "law") "place"})", "Facts to give (leave out what is not known):"] ++
  (a j "facts").map (fun f => s!"- {s f "name"} ({s f "kind"}{if has f "window" then ", " ++ s f "window" else ""}{if has f "usual" then "; taken as " ++ s f "usual" ++ " unless you give it" else ""}): {s f "ask"}") ++
  (a j "lists").map (fun l => s!"The facts {String.intercalate ", " (strs (a l "facts"))} are asked for each {s l "name"} ({s l "of"}). Give a list: \"{s l "name"}\": [\{\"name\": …, facts of this one}, …], with \"more\" at the end if there may be others.") ++
  (a j "elements").flatMap (fun g => s!"{s g "heading"} (can be asked for with want):" :: (a j "conclusions").filterMap fun c =>
    if !(strs (a g "names")).contains (s c "name") then none else
    let e := o c "element"
    some s!"- {s c "name"} ({s e "title"}): {s c "phrase"}{if has e "mustBe" then "; must be done: " ++ s e "mustBe" else if has e "mayBe" then "; may be done: " ++ s e "mayBe" else ""}") ++
  (if first.isEmpty then [] else ["Can be asked for (want):"]) ++ first.map (fun c => s!"- {s c "name"} ({s c "kind"}): {s c "phrase"}") ++
  (if rest.isEmpty then [] else ["- and the steps in between: " ++ String.intercalate "; " (rest.map fun c => s!"{s c "name"} ({s c "phrase"})")]) ++
  ["Questions people ask:"] ++ (a j "questions").map (fun q => s!"- {s q "text"} → {String.intercalate ", " (strs (a q "answers"))}") ++
  claimsText j ++ (if has j "current" then "Text of the law:" :: bullets "- " ((a j "current").map fun c => s!"{s c "title"}: {s c "text"}") else []) ++ omitText j

def filesText (j : Json) : List String :=
  if !has j "files" then [] else
  let files := strs (a j "files")
  let law := match (a j "best").head? with | some d => s (o d "law") "id" | none => s (o j "law") "id"
  let name := ((files.headD "").splitOn " (").headD ""
  [s!"ATTACHED: {String.intercalate "; " files}.",
   s!"Eagle can read {if files.length == 1 then "this file" else "these files"}, all rows at once. Do not count or add up by hand and do not copy rows: call `table` with \{\"law\": \"{law}\", \"file\": \"{name}\", \"facts\": \{what is the same for all rows}, \"columns\": \{\"a fact of the law\": \"the column or formula that gives it\"}}, or without `law` to count and add up."]

def render (tool : String) (full : Bool) (j : Json) : String :=
  if has j "error" then lines (errText j ++ (if has j "hint" then [s j "hint"] else [])) else
  match tool with
  | "laws" =>
    if has j "text" then s j "text" ++ (if has j "claims" then "\n\n" ++ lines (claimsText j) else "") else if has j "guide" then s j "guide"
    else if has j "laws" then
      let best := a j "best"
      (if has j "files" then lines (filesText j) ++ "\n\n" else "") ++
      (if best.isEmpty then lines (strs (a j "notice") ++ (a j "laws").flatMap fun l => s!"{s l "id"}: {s l "title"} ({s l "place"})" :: bullets "  - " (strs (a l "questions"))) else
        lines (strs (a j "notice") ++ ["The laws that fit best:"] ++ ((a j "laws").take 8).map fun l => s!"{s l "id"}: {s l "title"} ({s l "place"}): {String.intercalate " / " ((strs (a l "questions")).take 2)}") ++
        String.join (best.map fun d => "\n\n" ++ lines (detailText d)) ++
        "\n\n" ++ lines (["Do these laws fit the place, the date and the question? Then call `ask` for one case, `table` for a list of cases, `path` for dated events, or `rule` if the person asks whether a rule, formula or limit of their own is always right. If another law of the list fits better, read its facts with `laws` and `law`."])) ++
        (if has j "broken" then "\nFiles that do not compile:\n" ++ lines (strs (a j "broken")) else "")
    else lines (filesText j ++ detailText j ++
      ["To answer a question, call `ask` now with the facts that were stated, or `rule` if the person asks whether a rule, formula or limit of their own is always right. The whole text (`form`) is not needed for that; each answer quotes the provisions it rests on."])
  | "ask" => askText full j
  | "table" => tableText j
  | "path" => pathText j
  | "rule" => ruleText j
  | "check" => if has j "conclusions" then compareText j else checkText j
  | "compile" =>
    if has j "guide" then s j "guide" else
    lines ([if b j "ok" then s!"{s j "law"} compiles: {s j "facts"} facts, {s j "steps"} steps; {s j "round_trip"}." else s!"{s j "law"} compiles, but cannot be written in both forms: {s j "round_trip"}."] ++
      ((strs (a j "warnings")).map ("WARNING  " ++ ·)) ++ (a j "quotes").map fun q => s!"{(s q "kind").toUpper}  {s q "where"}: {s q "say"}") ++
      (if has j "code" then "\n\n--- code ---\n" ++ s j "code" else "") ++ (if has j "prose" then "\n\n--- prose ---\n" ++ s j "prose" else "")
  | "report" => lines ((strs (a j "says")).map (· ++ ".") ++ [s!"page:  {s j "page"}", s!"data:  {s j "data"}", s!"proof: {s j "proof"}", s!"fingerprint: {s j "seal"}", s j "kernel"])
  | "verify" => lines ((if b j "ok" then "VERIFIED" else "NOT VERIFIED") :: bullets "- " (strs (a j "notes")))
  | _ => j.pretty

end Eagle.Query

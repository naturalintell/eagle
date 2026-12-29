import Std.Data.HashMap
import Eagle.Query.Show
import Eagle.Lang.Together

/-! # Finding laws and their sources on disk -/

namespace Eagle.Query
open Eagle.Lang

/-- A mistake in a text, where it is, and what to do. -/
structure Trouble where
  file : String
  line : Nat
  col : Nat
  text : String
  msg : String
deriving Inhabited, Repr

def Trouble.say (t : Trouble) : String :=
  if t.line = 0 then s!"{t.file}: {t.msg}" else s!"{t.file}:{t.line}:{t.col}: {t.msg}\n    {t.text}"

/-- A law, with the text it was read from. -/
structure Doc where
  file : String
  text : String
  law : Law
  /-- the terms listed at the top, if it is prose -/
  hs : List Head := []
deriving Inhabited

def lineCol (s : String) (at_ : Nat) : Nat × Nat × String := Id.run do
  let mut line := 1; let mut col := 1; let mut i := 0
  let cs := s.toList
  let mut cur : List Char := []
  for c in cs do
    if i ≥ at_ then break
    if c == '\n' then line := line + 1; col := 1; cur := [] else col := col + 1; cur := c :: cur
    i := i + 1
  let rest := (cs.drop at_).takeWhile (· != '\n')
  return (line, col, (String.ofList (cur.reverse ++ rest)).trimAscii.toString)

/-- Which form a text is in: prose begins with the list of terms. -/
def modeOf (s : String) : Mode := if s.trimAsciiStart.toString.startsWith "Terms" then .prose else .code

/-- Where each item begins, by reading the items again one at a time. -/
def spansOf (m : Mode) (s : String) (hs : List Head) : List (Nat × Nat) := Id.run do
  let toks := lexRest m (s.toList.length + 1) s.toList
  let total := s.toList.length
  let x : Ctx := ⟨m, hs⟩
  let arr := toks.toArray
  let start := fun (left : Nat) => if left = 0 then total else total - (arr[arr.size - left]!).2.length
  -- everything before the first item
  let mut ts := toks.map (·.1)
  let mut out : List (Nat × Nat) := []
  -- skip to the first item keyword at the top level
  let mut fuel := ts.length + 1
  let mut inBody := false
  while fuel > 0 && !ts.isEmpty do
    fuel := fuel - 1
    if inBody || (firstK m ts itemKs).isSome then
      match rdItem x fuel_ ts with
      | .ok (_, r) => out := (start ts.length, start r.length) :: out; ts := r; inBody := true
      | .error _ => if inBody then break else ts := ts.drop 1
    else ts := ts.drop 1
  return out.reverse
where fuel_ := Lang.fuel

def plainSpace (t : String) : String := plain t

/-- In prose, the words of one term are held together by no-break spaces. An editor or an agent easily turns these into
ordinary spaces, so this puts them back: wherever a term of the list at the top occurs, the longest one is taken, and dates
are held together too. The length stays the same, so places of mistakes stay right. -/
def bindTerms (s : String) (known : Option (List String) := none) : String := Id.run do
  let mut terms : List (Array Char) := []
  for l in s.splitOn "\n" do
    let t := l.trimAscii.toString
    if t.startsWith "“" then
      match t.splitOn "”: " with
      | _ :: rest@(_ :: _) =>
        let body := (String.intercalate "”: " rest).trimAscii.toString
        let body := if body.endsWith "." then (body.dropEnd 1).toString else body
        terms := (body.splitOn ", or else ").map (fun p => (plainSpace p).toList.toArray) ++ terms
      | _ => pure ()
    else if !terms.isEmpty then break
  if let some l := known then terms := l.map fun t => (plainSpace t).toList.toArray
  -- by the first characters, the longest first
  let start := 16
  let (long, short) := (terms.toArray.qsort fun a b => a.size > b.size).partition fun t => start ≤ t.size
  let byWords := long.foldl (init := (∅ : Std.HashMap String (Array (Array Char)))) fun m t =>
    m.alter (String.ofList (t.extract 0 start).toList) fun x => some ((x.getD #[]).push t)
  let byStart := short.foldl (init := (∅ : Std.HashMap Char (Array (Array Char)))) fun m t =>
    if h : 0 < t.size then m.alter t[0] fun x => some ((x.getD #[]).push t) else m
  let nothing := terms.any (·.isEmpty)
  let mut cs := s.toList.toArray
  let given := cs.map fun c => if c == nbsp then ' ' else c
  let word := fun (c : Char) => c.isAlphanum || c == '_'
  let fits := fun (i : Nat) (p : Array Char) =>
    i + p.size ≤ given.size && Nat.all p.size (fun k _ => given[i + k]! == p[k]!) && !(i + p.size < given.size && word given[i + p.size]!)
  let mut i := 0
  let mut quoted := false
  while i < cs.size do
    let c := given[i]!
    if quoted then quoted := c != '”'; i := i + 1
    else if c == '“' then quoted := true; i := i + 1
    else if i > 0 && word given[i - 1]! then i := i + 1
    else
      let n := match ((byWords.getD (String.ofList (given.extract i (i + start)).toList) #[]).find? (fits i)).or ((byStart.getD c #[]).find? (fits i)) with
        | some p => p.size
        | none => if nothing then 0 else
          -- January 2, 2026
          match monthNames.find? fun m => fits i m.toList.toArray with
          | some m =>
            let d := ((given.extract (i + m.length) (i + m.length + 9)).toList)
            match d with
            | ' ' :: a :: ',' :: ' ' :: y => if a.isDigit && (y.take 4).length = 4 && (y.take 4).all (·.isDigit) then m.length + 8 else 0
            | ' ' :: a :: b :: ',' :: ' ' :: y => if a.isDigit && b.isDigit && y.length ≥ 3 && y.all (·.isDigit) then m.length + 9 else 0
            | _ => 0
          | none => 0
      for k in List.range n do
        if given[i + k]! == ' ' then cs := cs.set! (i + k) nbsp
      i := i + max n 1
  return String.ofList cs.toList

def readLaw (file text : String) : Except Trouble Doc :=
  let m := modeOf text
  -- the text as it is comes first; terms are put back together only if it cannot be read
  let text := if m == .prose && (rdLaw m (lex m text)).toOption.isNone then bindTerms text else text
  let toks := lex m text
  match rdLaw m toks with
  | .error e =>
    let total := text.toList.length
    let k := toks.length - e.left
    let pos := match leftAt m text k with | some left => total - left | none => total
    let (l, c, t) := lineCol text pos
    .error ⟨file, l, c, t, e.msg⟩
  | .ok law =>
    let hs := match m with
      | .code => []
      | .prose => match (do let r ← kw .prose .terms toks; rdMany isTerm rdTerm (r.length + 1) r : Res(List Head)) with
        | .ok (hs, _) => hs
        | .error _ => []
    .ok ⟨file, text, law, hs⟩

/-- What a list of laws shows. It is read quickly, line by line, without reading the law itself. -/
structure Card where
  id : String
  title : String
  place : String
  uses : List String
  questions : List String
  /-- the words that a search looks through, in small letters -/
  bag : String
  /-- the sections whose words it quotes: the place of the code, the first and the last section -/
  rests : List (String × String × String) := []
deriving Inhabited

/-- A number of a section in parts, so that § 22757.10 comes after § 22757.6. -/
def numberParts (t : String) : List Nat := (t.splitOn ".").map fun p => (p.takeWhile Char.isDigit).toString.toNat?.getD 0

/-- The section that an address of an official publisher leads to: the place of the code in the corpus, and the number. -/
def addressed (url : String) : Option (String × String) :=
  let after := fun (a : String) => match url.splitOn a with | _ :: r@(_ :: _) => some (String.intercalate a r) | _ => none
  let upTo := fun (stops : List Char) (t : String) => (t.takeWhile fun c => !stops.contains c).toString
  let some_ := fun (p : String × String) => if p.2 == "" then none else some p
  match after "/us/usc/t" with
  | some r => some_ (s!"us/usc/{upTo ['/'] r}", upTo ['/'] ((r.splitOn "/s").getD 1 ""))
  | none => match after "/title-" with
  | some r => some_ (s!"us/cfr/{upTo ['/'] r}", upTo ['/', '?'] ((r.splitOn "/section-").getD 1 ""))
  | none => match after "USCODE-" with
  | some r => some_ (s!"us/usc/{upTo ['/', '-'] ((r.splitOn "-title").getD 1 "")}", upTo ['.'] ((r.splitOn "-sec").getD 1 ""))
  | none => match after "lawCode=" with
  | some r => some_ (s!"ca/code/{lower (upTo ['&'] r)}", (upTo ['&'] ((r.splitOn "sectionNum=").getD 1 "")).dropEndWhile (· == '.') |>.toString)
  | none => match after "delcode.delaware.gov/title" with
  | some r => some_ (s!"de/code/{upTo ['/'] r}", ((r.splitOn "#").getD 1 ""))
  | none => none

/-- The sections that a source holds: that of its address, or all of “sections 201 to 203” in its name. -/
def sectionsOf (title url : String) : Option (String × String × String) := (addressed url).map fun (code, n) =>
  let ws := (title.map fun c => if c == ',' || c == '(' || c == ')' then ' ' else c).splitOn " " |>.filter (· != "")
  let num := fun (w : String) => (w.toList.headD ' ').isDigit
  match (ws.zip ((ws.drop 1).zip (ws.drop 2))).find? fun (a, t, b) => t == "to" && num a && num b && (title.splitOn "ections ").length > 1 with
  | some (a, _, b) => (code, a, b)
  | none => (code, n, n)

/-- Is this section of the corpus one that the law is built on? -/
def Card.restsOnSection (c : Card) (id : String) : Bool :=
  let parts := id.splitOn "/"
  let n := parts.getLastD ""
  let code := String.intercalate "/" parts.dropLast
  let leq := fun (a b : List Nat) => a == b || a < b
  c.rests.any fun (k, a, b) => (k == code || code.startsWith (k ++ "/") || code.startsWith (k ++ "_")) && (if a == b then lower a == lower n else leq (numberParts a) (numberParts n) && leq (numberParts n) (numberParts b))

/-- The numbers of sections in a text, written alike: "12(g)", "sec_12g" and "section 12 (g)" all give "12g". -/
def sections (t : String) : List String :=
  let ps := (((lower t).toList.filter fun c => c != '(' && c != ')').map fun c => if c.isAlphanum then c else ' ')
  let ws := (String.ofList ps).splitOn " " |>.filter (· != "")
  let one := fun (w : String) => (w.toList.head?.map Char.isDigit).getD false && w.toList.any Char.isAlpha
  let two := (ws.zip (ws.drop 1)).filterMap fun (a, b) => if a.toList.all Char.isDigit && b.length == 1 && b.toList.all Char.isAlpha then some (a ++ b) else none
  (ws.filter one ++ two ++ ws.filter fun w => w.length > 2 && w.toList.all Char.isDigit).eraseDups

/-- The sections that the name of a source gives, marked so that a search for a section finds them. -/
def marks (t : String) : String := String.join ((sections t).map fun x => s!" §{x} ")

/-- Words that a question is made with, and that say nothing about its subject. -/
def fillers : List String := ("a an and any are as at be been but by do does for from had has have he her his i if in into is it its may me my not no of on or other our she so such than that the their them then there these they this those to under up upon was we were what when where which who whom whose will with would you your must can could should shall how much many long am did done get got let go went came come just still too very also us anything something everything nothing now please").splitOn " "

/-- A text as words with a space before and after each. -/
def spaced (t : String) : String := " " ++ (t.map fun c => if c.isAlphanum then c else ' ') ++ " "

/-- A card, with the words that a search looks through, those of its title and those of its place. -/
structure Shelf where
  card : Card
  bag : String
  head : String
  place : String
  size : Float

def shelves (cards : List Card) : List Shelf := cards.map fun c =>
  ⟨c, spaced c.bag, spaced (lower (c.title ++ " " ++ c.place ++ " " ++ c.id)), spaced (lower c.place), ((c.bag.splitOn " ").length).toFloat⟩

def uses (w t : String) : Nat := (t.splitOn w).length - 1

/-- The words of a question that say what it is about, as they are looked for: without the ending of the plural, and a word that stands nowhere
cut to a shorter one that does, such as paycheck to pay. A word fits those that begin with it. -/
def subjects (l : List Shelf) (words : List String) : List String :=
  let known := fun (w : String) => l.any fun s => uses w s.bag > 0
  ((words.filter fun w => w.length > 1 && !fillers.contains w).map fun w =>
    let w := if w.length > 4 && w.endsWith "s" && !w.endsWith "ss" then (w.dropEnd 1).toString else w
    let form := if w.length < 3 then " " ++ w ++ " " else " " ++ w
    if known form then form else (((List.range (w.length - 3)).map fun k => s!" {(w.dropEnd (k + 1)).toString} ").find? known).getD form).eraseDups

/-- Cards by how well they fit the words: rare words count for more, a second and third use of a word for less, a word in a long law for less, and a
word of the title for most. The name of a place says where, not what: it only decides between laws that fit equally well otherwise. -/
def rank (cards : List Card) (words : List String) (asked : String := "") : List (Float × Card) :=
  let secs := sections asked
  let l := shelves cards
  let all := cards.length.toFloat
  let usual := (l.map (·.size)).foldl (· + ·) 1.0 / (all + 1.0)
  let weighed := (subjects l words).map fun w => (w, Float.log (1.0 + all / (1.0 + ((l.filter fun s => uses w s.bag > 0).length).toFloat)), l.any fun s => uses w s.place > 0)
  let score := fun (s : Shelf) => (weighed.map fun (w, x, isPlace) => if isPlace then (if uses w s.place > 0 then 0.3 else 0.0) else
    let n := (uses w s.bag).toFloat
    x * (n / (n + 0.4 + 0.6 * s.size / usual) + (if uses w s.head > 0 then 1.0 else 0.0))).foldl (· + ·) 0.0 +
      (if secs.isEmpty then 0.0 else 6.0 * ((sections s.card.title).filter secs.contains).length.toFloat + 3.0 * ((secs.filter fun x => uses s!"§{x} " s.card.bag > 0 && !(sections s.card.title).contains x).length.toFloat))
  ((l.map fun s => (score s, s.card)).filter fun p => p.1 > 0.0).mergeSort fun p q => p.1 ≥ q.1

/-- The strings between quotation marks, with what stands before each. -/
def quoted (l : String) : List (String × String) :=
  let rec go : List String → List (String × String)
    | a :: q :: r => (a, q) :: go r
    | _ => []
  go (l.splitOn "\"")

/-- A card, from the lines that begin an item. Only for laws written as code. -/
def cardOf (text : String) : Option Card := Id.run do
  let mut card : Option Card := none
  let mut bag := ""
  let mut rests := []
  for l in text.splitOn "\n" do
    if l.startsWith "law " then
      -- the whole head, which may go over several lines, read as a law without items
      let head := ((text.splitOn "\nlaw ").getLastD "" |> fun t => if text.startsWith "law " then text else "law " ++ t).splitOn ".\n"
      match rdLaw .code (lex .code (head.headD "" ++ ".")) with
      | .ok h => card := some ⟨h.id, h.title, h.place, h.uses, [], "", []⟩
      | .error _ => return none
    else if l.startsWith "question " then
      match quoted l with
      | (_, q) :: _ => card := card.map fun c => { c with questions := q :: c.questions }; bag := bag ++ " " ++ q ++ " " ++ q
      | [] => return none
    else if l.startsWith "source " then
      let q := quoted l
      bag := bag ++ marks ((q.headD ("", "")).2)
      if let some r := sectionsOf (q.headD ("", "")).2 ((q.lookup " url ").getD "") then rests := rests ++ [r]
    else if (Elem.all.any fun e => l.startsWith (e.word ++ " ")) || l.startsWith "fact " || l.startsWith "define " || l.startsWith "duty " || l.startsWith "judge " || l.startsWith "table " || l.startsWith "schedule " || l.startsWith "total " || l.startsWith "highest " || l.startsWith "lowest " then
      for (before, q) in quoted l do
        if !(before.endsWith " or " || before.endsWith " of ") then bag := bag ++ " " ++ q
  return card.map fun c => { c with questions := c.questions.reverse, rests := rests, bag := lower (c.title ++ " " ++ c.place ++ " " ++ c.id ++ bag) }

def Doc.card (d : Doc) : Card :=
  let l := d.law
  ⟨l.id, l.title, l.place, l.uses, l.items.filterMap fun i => match i with | .question t _ => some t | _ => none,
    lower (l.title ++ " " ++ l.place ++ " " ++ l.id ++ " " ++ String.intercalate " " (l.items.flatMap fun i => match i with
      | .question t _ => [t, t] | .source _ t _ _ => [marks t] | .fact h _ _ a => [h.pos, a] | .element _ h w t .. => h.pos :: w :: t.toList | .define h .. | .duty h .. | .judge h .. | .table h .. | .schedule h .. | .total h .. | .most _ h .. => [h.pos] | _ => [])),
    l.items.filterMap fun i => match i with | .source _ t u _ => sectionsOf t u | _ => none⟩

/-- A file under `law/`. The law in it is read when it is first needed, and only once. -/
structure LawFile where
  name : String
  /-- when it was last saved, and its size: if neither has changed, it is not read again -/
  stamp : IO.FS.SystemTime × UInt64
  /-- the name that the law gives itself, if it is written as code -/
  id : Option String
  doc : Thunk (Except Trouble Doc)
  card : Thunk (Option Card)

def LawFile.make (name : String) (stamp : IO.FS.SystemTime × UInt64) (text : String) : LawFile :=
  let after := match text.splitOn "\nlaw " with
    | _ :: b :: _ => some b
    | _ => none
  let head := if text.startsWith "law " then some (text.drop 4).toString else after
  let id := if modeOf text == .prose then none else head.map fun t => (t.trimAsciiStart.takeWhile fun c => c.isAlphanum || c == '_').toString
  let doc := Thunk.mk fun _ => readLaw name text
  ⟨name, stamp, id, doc, Thunk.mk fun _ => (if id.isSome then cardOf text else none).or (doc.get.toOption.map Doc.card)⟩

def LawFile.is (f : LawFile) (id : String) : Bool := match f.id with
  | some i => i == id
  | none => match f.doc.get with | .ok d => d.law.id == id | .error _ => false

/-- Laws read together and compiled. -/
structure Set_ where
  /-- only what follows at once from the facts: no proofs, and no search for what to ask -/
  quick : Bool := false
  /-- laws that take something for granted that is not so on the day that is looked at -/
  off : List Nat := []
  docs : List Doc
  c : Compiled
deriving Inhabited

/-- The laws on disk. `sets` keeps what has been compiled while no file changes. -/
structure Lib where
  root : System.FilePath
  /-- the folders that were tried -/
  tried : List String
  files : List LawFile
  /-- official words that are at hand without a file of their own, by the name that a source gives for its file -/
  texts : List (String × String) := []
  sets : IO.Ref (List (List String × Set_))
  /-- the laws worked out in detail that `laws` has shown so far -/
  seen : IO.Ref (List (String × String))

def Lib.cards (l : Lib) : List Card := l.files.filterMap (·.card.get)
def Lib.ids (l : Lib) : List String := l.cards.map (·.id)
def Lib.find (l : Lib) (id : String) : Option LawFile := l.files.find? (·.is id)
/-- Files that cannot be read, among all of them: this reads every law. -/
def Lib.broken (l : Lib) : List Trouble := l.files.filterMap fun f => match f.doc.get with | .error e => some e | .ok _ => none

def Lib.nothing (l : Lib) : String := "no law was found. A folder with laws in `law/` is looked for in " ++ String.intercalate ", " l.tried ++ "; or set EAGLE_HOME to it"

partial def lawFiles (p : System.FilePath) : IO (List (System.FilePath × IO.FS.Metadata)) := do
  let es ← p.readDir
  let es := es.qsort (fun a b => a.fileName < b.fileName)
  let mut out := []
  for e in es do
    let m ← e.path.metadata
    if m.type == .dir then out := out ++ (← lawFiles e.path)
    else if e.path.extension == some "law" then out := out ++ [(e.path, m)]
  return out

def filesIn (root : System.FilePath) : IO (List (System.FilePath × IO.FS.Metadata)) :=
  (lawFiles (root / "law")).catchExceptions fun _ => pure []

/-- The folder that holds `law/` and `sources/`: EAGLE_HOME, or the current folder, or one above the program. A folder counts
only if there is a law in it. -/
def findRoot : IO (System.FilePath × List String × List (System.FilePath × IO.FS.Metadata)) := do
  let cands : List System.FilePath ← match ← IO.getEnv "EAGLE_HOME" with
    | some r => pure [(r : System.FilePath)]
    | none => do
      let mut cands : List System.FilePath := [← IO.currentDir]
      let mut d := (← IO.appPath).parent
      for _ in List.range 5 do
        match d with
        | some p => cands := cands ++ [p]; d := p.parent
        | none => pure ()
      pure cands
  let tried := (cands.map (·.toString)).eraseDups
  for c in cands do
    let fs ← filesIn c
    if !fs.isEmpty then return (c, tried, fs)
  return (cands.headD ".", tried, [])

/-- Look at the disk again. Files that have not changed are kept as they are. -/
def Lib.load (old : Option Lib) : IO Lib := do
  let (root, tried, found) ← match old with
    | some l => do
      let fs ← filesIn l.root
      if fs.isEmpty then findRoot else pure (l.root, l.tried, fs)
    | none => findRoot
  let had := match old with | some l => if l.root == root then l.files else [] | none => []
  -- the law of the United States comes first
  let base := (root / "law").toString ++ "/"
  let ours := fun (f : System.FilePath × IO.FS.Metadata) => (f.1.toString.dropPrefix base).toString.startsWith "us"
  let mut files := #[]
  let mut same := true
  for (f, m) in found.filter ours ++ found.filter (!ours ·) do
    let name := (f.toString.dropPrefix (root.toString ++ "/")).toString
    match had.find? fun h => h.name == name && h.stamp.1 == m.modified && h.stamp.2 == m.byteSize with
    | some h => files := files.push h
    | none => files := files.push (LawFile.make name (m.modified, m.byteSize) (← IO.FS.readFile f)); same := false
  match old with
  | some l => if same && files.size = l.files.length then return l
  | none => pure ()
  return { root, tried, files := files.toList, sets := ← IO.mkRef [], seen := ← match old with | some l => pure l.seen | none => IO.mkRef [] }

def loadLib : IO Lib := Lib.load none

/-- The laws asked for, and before each the laws it uses. `find` gives a law by its name. -/
partial def gather (find : String → Except String Doc) (ids : List String) : Except String (List Doc) := go ids [] []
where
  go : List String → List String → List Doc → Except String (List Doc)
    | [], _, acc => .ok acc
    | id :: ids, open_, acc => do
      if acc.any (·.law.id == id) then go ids open_ acc
      else if open_.contains id then .error s!"`{id}` uses itself"
      else
        let d ← find id
        let acc ← go d.law.uses (id :: open_) acc
        go ids open_ (acc ++ [d])

def Lib.get (l : Lib) (id : String) : Except String Doc := match l.find id with
  | some f => f.doc.get.mapError (·.say)
  | none => .error (if l.files.isEmpty then l.nothing else
      -- it may be in a file that cannot be read
      match l.broken.filter fun t => (t.file.splitOn id).length > 1 with
      | [] =>
        let ws := ((lower id).map fun c => if c.isAlphanum then c else ' ').splitOn " " |>.filter fun w => w.length > 2
        let near := (rank l.cards ws id).take 6
        if near.isEmpty then s!"there is no law `{id}`; there are: " ++ String.intercalate ", " l.ids
        else s!"there is no law with the name `{id}`; did you mean one of these? " ++ String.intercalate "; " (near.map fun (_, d) => s!"{d.id} ({d.title}, {d.place})")
      | ts => String.intercalate "\n" (ts.map (·.say)))

def compileDocs (docs : List Doc) (view : View := {}) : Except Trouble Set_ :=
  match compile (together (docs.map (·.law))) view with
  | .ok c => .ok { docs, c }
  | .error e =>
    let d := docs.getD e.law default
    let (a, b) := (spansOf (modeOf d.text) d.text d.hs).getD e.item (0, 0)
    -- point at the clause, if the place names one
    let item := String.ofList ((d.text.toList.drop a).take (b - a))
    let off := match e.place.splitOn "§" with
      | [_, pin] => match item.splitOn ("§" ++ pin) with
        | x :: _ :: _ => x.length
        | _ => 0
      | _ => 0
    let (l, c, t) := lineCol d.text (a + off)
    .error ⟨d.file, l, c, t, s!"in {e.place}: {e.msg}"⟩

/-- The phrases by their first characters, so that those inside a longer one are found without trying each of them. -/
structure Phrases where
  short : List String
  long : Std.HashMap String (List (Array Char))

def Phrases.start : Nat := 8

def Phrases.of (l : List String) : Phrases :=
  let (short, long) := l.partition (·.length < start)
  ⟨short.filter (· != ""), long.foldl (init := ∅) fun m p => m.alter (p.take start).toString fun x => some (p.toList.toArray :: x.getD [])⟩

/-- The phrases, shorter than `t`, whose words stand in `t`. -/
def Phrases.within (x : Phrases) (t : String) : List String :=
  let cs := t.toList.toArray
  (x.short.filter fun p => p.length < cs.size && (t.splitOn p).length > 1) ++ (List.range (cs.size + 1 - start)).flatMap fun i =>
    (x.long.getD (String.ofList (cs.extract i (i + start)).toList) []).filterMap fun p =>
      if p.size < cs.size && i + p.size ≤ cs.size && Nat.all p.size fun k _ => cs[i + k]! == p[k]! then some (String.ofList p.toList) else none

/-- Two terms run together: the words of one term can also be read as a statement about others, as “service is at least 5 years” can
when “service” is a term too. The prose keeps them apart by no-break spaces, which nobody sees and which email and web pages lose.
Whoever writes a law is told of such a pair. -/
def runTogether (hs : List Head) : Option String :=
  let phrases := hs.flatMap fun h => h.pos :: h.neg.toList
  let index := Phrases.of phrases
  let owners := hs.foldl (init := (∅ : Std.HashMap String (List Head))) fun m h => (h.pos :: h.neg.toList).foldl (init := m) fun m p => m.alter p fun x => some (h :: x.getD [])
  hs.findSome? fun h => (h.pos :: h.neg.toList).findSome? fun t =>
    -- only a term that holds another one can be read this way, and only as a statement about the terms that it holds
    let said := (index.within t).filter fun p => p != h.pos && some p != h.neg
    if said.isEmpty then none else
    let others := (said.flatMap fun p => (owners.getD p []).reverse).filter (·.name != h.name)
    let toks := lex .prose (bindTerms t (some said))
    let names := proseNames others
    let whole := (match readTop .prose names (toks.length + 1) toks with | .ok (_, []) => true | _ => false) ||
      (match readN .prose names (toks.length + 1) toks with | .ok (_, []) => true | _ => false)
    if whole then some s!"the words of `{h.name}`, “{t}”, can also be read as a statement about {String.intercalate " and " (((others.filter fun g => (t.splitOn g.pos).length > 1).map fun g => s!"`{g.name}`").take 3)}; prose could not tell the two apart, so describe `{h.name}` in other words" else none

/-- The prose with ordinary spaces is read as another law. Such a law is refused. -/
def lostSpaces (ext : List Head) (l : Law) : Option String :=
    match readLaw "" (plainSpace (l.write .prose ext)) with
    | .ok d => if d.law.write .code [] == l.write .code [] then none else
      if let some t := runTogether (ext ++ heads l.items) then some t else
      let odd := (l.items.zip d.law.items).find? fun (a, b) => a != b
      some s!"the prose is read as another law once its no-break spaces are lost, as they are in email and on web pages{match odd.bind fun p => (heads [p.1]).head? with | some h => s!"; look at `{h.name}`: a term in it begins with the words of another" | none => ""}"
    | .error _ => none

/-- Both forms can be written and read back. Says which term is in the way if not. -/
def writeTrouble (docs : List Doc) (d : Doc) : Option String :=
  let ext := heads ((docs.takeWhile (·.law.id != d.law.id)).flatMap (·.law.items))
  if d.law.writable .code [] && d.law.writable .prose ext then none else
  let hs := ext ++ heads d.law.items
  let badTok := [(Mode.code, wrLaw .code [] d.law), (Mode.prose, wrLaw .prose ext d.law)].findSome? fun (m, ps) =>
    ((strip ps).find? fun t => !t.ok m).map fun t => s!"`{(String.ofList (t.chars m)).replace "\u00a0" " "}` cannot be read back; quotation marks, brackets, and a comma or full stop before a space do not fit inside a term"
  let dup := hs.findSome? fun h => (hs.find? fun g => g.name != h.name && (g.pos == h.pos || some g.pos == h.neg)).map fun g =>
    s!"`{h.name}` and `{g.name}` are described in the same words (“{h.pos}”); prose could not tell them apart"
  let same := hs.findSome? fun h => if some h.pos == h.neg then some s!"`{h.name}` has the same words for yes and for no" else none
  some ((badTok.or dup |>.or same).getD "it cannot be written in both forms: two terms cannot be told apart, or a term begins with a reserved word")

/-- A law in one of its forms, with ordinary spaces if that text is still read as the same law. If not, the exact text of
`Law.write`, which always is (`Law.read_write`), with its no-break spaces. -/
def writtenOut (m : Mode) (ext : List Head) (l : Law) : String :=
  let exact := l.write m ext
  let plain := plainSpace exact
  match readLaw "" plain with
  | .ok d => if d.law.write .code [] == l.write .code [] then plain else exact
  | .error _ => exact

def extHeads (docs : List Doc) (id : String) : List Head := heads ((docs.takeWhile (·.law.id != id)).flatMap (·.law.items))

end Eagle.Query

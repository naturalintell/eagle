import Eagle.Query.Api
import Eagle.Query.Corpus

/-! # A citation can stand wherever a law is named

`callAll` finds the sections that a request cites, puts their programs beside the laws of the library, and passes the request on. So `ask`,
`rule`, `path`, `table`, `check` and `report` work with any section of US law as they do with any other law. -/

namespace Eagle.Query
open Lean Json

/-- Could these words be a citation and not a name in the library? -/
def looksCited (lib : Lib) (t : String) : Bool :=
  (lib.find t).isNone && t.length < 160 && !t.contains '\n' && (t.any Char.isDigit || ((lower t).splitOn "const").length > 1 || ((lower t).splitOn "amend").length > 1)

def Section.json (x : Section) : Json := obj [("cite", x.cite), ("id", x.id), ("title", x.head), ("place", x.body.place), ("status", x.sayStatus), ("rules", (x.rules : Json))]

/-- The section, with the day of the edition that its words were taken from, if the corpus has it. -/
def Section.dated (x : Section) (l : Json) : Json := match l.getObjVal? "asof" with | .ok d => x.json.setObjVal! "asof" d | _ => x.json

/-- What stands in other sections and bears on this one. -/
def elsewhere (l : Json) : List (String × Json) :=
  let pairs := fun (k : String) => some? (((a l k).map fun x => match x with | .arr v => strs v.toList | _ => []).map fun p => obj [("cite", p.headD ""), ("say", p.getD 1 "")])
  [("exempt", pairs "exempt"), ("penalty", pairs "penalty"), ("cited", l.getObjValD "cited")]

/-- The section that is meant, or a reply that says why there is none to work with. -/
def theSection (c : Corpus) (t : String) : ExceptT Json IO Section := do
  match ← c.lookup t with
  | [x] => return x
  | [] => match c.readCite t with
    | none => fail_ s!"“{t}” is neither a law of the library nor a citation that can be read; cite it as “29 USC 2102”, “29 CFR 825.110”, “Cal. Lab. Code § 203” or “820 ILCS 115/5”, or search with `laws`{if c.absent.isEmpty then "" else ". " ++ notHere c.absent}"
    | some q => throw (obj [("error", s!"there is no section “{t}” in the law of {q.place} here{if (wholePart t).isSome || [" to ", " through ", " thru "].any fun w => (t.splitOn w).length > 1 then ". For a part of a code give its first and its last section, such as “29 USC 2101 to 2109”; both must exist, with no more than 600 sections from one to the other" else ""}"), ("missing", Json.bool true)])
  | xs => throw (obj [("error", s!"“{t}” fits more than one section: {String.intercalate "; " ((xs.take 12).map (·.cite))}. Say which."), ("sections", arr ((xs.take 12).map Section.json))])

/-- Its program, put beside the laws of the library, and the name by which it is now known. -/
def withSection (c : Corpus) (lib : Lib) (x : Section) (pin : String) : ExceptT Json IO (Lib × String × List Piece_) := do
  if x.status != "inForce" then
    throw (obj [("error", s!"{x.cite} is not in force: {x.sayStatus}"), ("section", x.json)])
  let some (f, ps) ← x.file c pin | throw (obj [("error", s!"{x.cite} states no rule of its own"), ("section", x.json)])
  let some id := f.id | fail_ s!"{x.cite}: the program cannot be read"
  return ({ lib with files := lib.files ++ [f], texts := (s!"corpus/{x.id}", ← x.part c "text") :: lib.texts }, id, ps)

/-- How many elements `ask` answers when nothing is said about which. -/
def mostAsked : Nat := 24

/-- What to answer for a section when nothing is wanted by name: every element, or in a long section those that speak of the facts given. -/
def wanted (ps : List Piece_) (facts : List String) : List String × Nat :=
  if ps.length ≤ mostAsked then (ps.map (·.name), 0) else
  let score := fun (p : Piece_) => let ns := namesIn p.text; (facts.filter ns.contains).length
  let best := (ps.zipIdx.mergeSort fun a b => score a.1 > score b.1 || (score a.1 == score b.1 && a.2 ≤ b.2)).take mostAsked
  (((best.mergeSort fun a b => a.2 ≤ b.2).map (·.1.name)), ps.length - mostAsked)

/-- A citation cut before its subdivision: “2 U.S.C. § 1302(a)(9)” is “2 U.S.C. § 1302” and “(a)(9)”. -/
def cutPin (t : String) : String × String :=
  if !t.contains '§' then (t, "") else
  match t.splitOn "(" with
  | [] | [_] => (t, "")
  | h :: r => (h.trimAscii.toString, "(" ++ String.intercalate "(" r)

/-- How well the detailed laws `ids` speak of what is asked. 2: one of them has all the words that are looked for, or at least two of them and half of
all. 1: it has a third of them. Names of places and numbers do not count. -/
def speaksOf (c : Corpus) (lib : Lib) (search : String) (ids : List String) : Nat :=
  let l := shelves lib.cards
  let places := spaced (lower (String.intercalate " " ((lib.cards.map (·.place) ++ c.bodies.map (·.place)).eraseDups)))
  let ws := (subjects l ((spaced (lower search)).splitOn " ")).filter fun w => uses w places == 0 && !(w.trimAscii.toString.all Char.isDigit)
  ((l.filter fun s => ids.contains s.card.id).map fun s =>
    let n := (ws.filter fun w => uses w s.bag > 0).length
    if n == ws.length || (2 ≤ n && ws.length ≤ 2 * n) then 2 else if 1 ≤ n && ws.length ≤ 3 * n then 1 else 0).foldl max 0

def callOnce (lib : Lib) (tool : String) (j : Json) : ExceptT Json IO Json := do
  let some c ← Corpus.open_ lib.root
    | if let some t := (idsOf j "law").find? fun t => looksCited lib t && !t.any ['_', '/'].contains then
        fail_ s!"“{t}” is a section of US law, and only the laws worked out in detail are installed here. `sh scripts/get_corpus.sh` gets the sections."
      call lib tool j
  let place := s j "place"
  let j := match j with | .obj m => Json.mkObj (m.toList.filter fun p => !(p.1 == "place" && tool == "laws")) | _ => j
  -- a search for a citation is a wish to read that section
  let j := if tool == "laws" && (idsOf j "law").isEmpty && looksCited lib (s j "search") && (c.readCite (s j "search")).any (fun q => !q.nums.isEmpty && q.nums.getLastD "" != "")
    && !(searchWords (s j "search")).isEmpty && ((s j "search").splitOn " ").length < 9 then
      let t := s j "search"; Json.mkObj [("search", t), ("cited", Json.bool true)] else j
  if b j "cited" then
    match ← (c.lookup (s j "search") : IO _) with
    | [x] => return ← callAll' c lib tool (Json.mkObj [("law", x.id)])
    | _ => return ← find c lib (Json.mkObj [("search", s j "search")]) place
  if tool == "laws" && (idsOf j "law").isEmpty then find c lib j place else callAll' c lib tool j
where
  /-- search the library and the whole law -/
  find (c : Corpus) (lib : Lib) (j : Json) (place : String) : ExceptT Json IO Json := do
    let r ← call lib "laws" j
    if s j "search" == "" then
      return r.mergeObj (obj [("corpus", obj [("sections", ((((c.bodies.map (·.size)).sum : Nat) : Json))), ("places", arr ((c.bodies.map (·.place)).eraseDups.map Json.str))])])
    let found ← c.search (s j "search") (c.within (s j "search") place) 10
    -- “section 280G” alone: the section of the United States Code with that number, if few have it
    let alone := ((((s j "search").replace "§" " ").splitOn " ").map fun w => ((w.splitOn "(").headD "")).filter fun w => w != "" && !["section", "sec", "sec.", "the", "code", "of", "us"].contains (lower w)
    let numbered ← match alone, c.bodies.find? (·.path == "us/usc") with
      | [n], some b => if n.any Char.isDigit then (do let xs ← c.numbered b (lower n); return xs.filter (·.status == "inForce") : IO _) else pure []
      | _, _ => pure []
    let found := if numbered.isEmpty || numbered.length > 3 then found else ((numbered.map fun x => (0, x)) ++ found.filter fun (p : Nat × Section) => !numbered.any fun x => x.id == p.2.id).take 10
    -- detailed laws about something else would only stand in the way of the sections that were found
    let covers := lib.cards.filter fun c => (found.take 3).any fun p => c.restsOnSection p.2.id
    let near := (a r "laws").take 3
    let fit := if found.isEmpty || has r "files" then 2 else speaksOf c lib (s j "search") (near.map fun l => s l "id")
    let r := if fit == 2 then r else ((r.setObjVal! "best" (arr [])).setObjVal! "laws" (arr [])).setObjVal! "may_fit"
      (arr ((covers.map lawCard ++ if fit == 1 then near.filter fun l => !covers.any (·.id == s l "id") else []).take 4))
    return r.mergeObj (obj [("sections", some? (found.map fun p => p.2.json))])
  callAll' (c : Corpus) (lib₀ : Lib) (tool : String) (j : Json) : ExceptT Json IO Json := do
    let mut lib := lib₀
    let mut names : List (String × String) := []
    let mut secs : List Section := []
    let mut parts : List Piece_ := []
    -- “Vt. Stat. tit. 9, § 2453” is one citation, though a comma can also stand between two laws
    let mut asked := idsOf j "law"
    if let .ok (.str t) := j.getObjVal? "law" then
      if asked.length > 1 then
        let there := fun (p : String) => do return !(← c.lookup p).isEmpty || !(← c.range p).isEmpty
        let each ← (asked.mapM fun p => do if (lib.find p).isSome then return true else there p : IO _)
        if !each.all id && (← (there t : IO _)) then asked := [t]
    -- a part of a code, from one section to another: everything that cites any of them
    if tool == "laws" && ["", "facts", "links", "text"].contains (s j "form") && !asked.isEmpty && asked.length ≤ 12 && asked.all (looksCited lib) then
      let spans ← (asked.mapM fun t => do match ← c.lookup t with | [] => return (← c.range t, true) | xs => return (xs.take 1, false) : IO _)
      if spans.any (·.2) && spans.all fun p => !p.1.isEmpty then
        let xs := (spans.flatMap (·.1)).foldl (fun l x => if l.any fun (y : Section) => y.id == x.id then l else l ++ [x]) []
        if s j "form" == "text" then
          if 25 < xs.length then fail_ s!"these are {xs.length} sections; ask for the words of up to 25 at once, such as “{(xs.headD default).cite} to {(((xs[24]?).getD default).cite.splitOn " ").getLastD ""}”"
          return obj [("each", arr (← xs.mapM fun x => do return obj [("section", x.dated (← x.links c)), ("text", Json.str (← words_ c x))]))]
        let ls ← (xs.mapM (·.links c) : IO _)
        let mine := xs.map (·.cite)
        let pairs := ((ls.flatMap fun l => (strs (a l "by")).zip (strs (a l "of") ++ List.replicate (a l "by").length "")).eraseDups).filter fun p => !mine.contains (cutPin p.1).1
        let by_ := pairs.map (·.1)
        let left := (ls.map fun l => (l.getObjValAs? Nat "cited").toOption.getD 0 - (a l "by").length).sum
        let (x, y) := (xs.headD default, xs.getLastD default)
        let ch ← if asked.length == 1 then (c.chapter (asked.headD "") : IO _) else pure none
        let all := obj [("cite", if spans.length == 1 then if x.cite == y.cite then x.cite else s!"{(x.cite.replace "§§" "§").replace "§" "§§"} to {(y.cite.splitOn " ").getLastD ""}" else String.intercalate ", " asked), ("title", ((ch.map (·.name ++ ", ")).getD "") ++ plural xs.length "section" "sections"), ("status", "in force"), ("id", x.id)]
        return obj [("section", all), ("members", arr (xs.map fun x => obj [("cite", x.cite), ("title", x.head)])), ("links", obj [("by", arr (by_.map Json.str)), ("of", arr (pairs.map (Json.str ·.2))), ("cited", ((by_.length + left : Nat) : Json))])]
    -- the words or the links of several sections at once
    if tool == "laws" && ["text", "links"].contains (s j "form") && asked.length > 1 && asked.all (looksCited lib) then
      let form := s j "form"
      let each ← (asked.take 12).mapM fun id => do
        let x ← theSection c id
        let l ← x.links c
        if form == "links" then return obj [("section", x.dated l), ("links", l)]
        return obj [("section", x.dated l), ("text", Json.str (← words_ c x))]
      return obj [("each", arr each)]
    for id in (asked ++ idsOf j "uses" ++ (if (s j "against").contains '\n' then [] else idsOf j "against")).eraseDups do
      if looksCited lib id then
        -- a name that somebody guessed: the library says which names come near
        if id.contains '_' && (← (c.lookup id : IO _)).isEmpty then return ← call lib₀ tool j
        let x ← theSection c id
        let form := s j "form"
        if tool == "laws" && form == "text" then
          let more := (lib₀.cards.filter fun k => k.restsOnSection x.id).take 4
          return obj ([("section", x.dated (← x.links c)), ("text", Json.str (← words_ c x))] ++ (if more.isEmpty then [] else [("detailed", arr (more.map lawCard))]))
        if tool == "laws" && form == "links" then let l ← x.links c; return obj [("section", x.dated l), ("links", l)]
        let (l, n, ps) ← withSection c lib x (pinOf id)
        lib := l; names := names ++ [(id, n)]; secs := secs ++ [x]; parts := parts ++ ps
    if secs.isEmpty then return ← call lib tool j
    -- a law that is worked out in detail goes further than the section it is built on
    let detailed := (lib₀.cards.filter fun k => secs.any fun x => k.restsOnSection x.id).take 4
    let swap := fun (v : Json) => match v with
      | .str t => match names.lookup t with
        | some n => Json.str n
        | none => if asked.length > 1 && t == s j "law" then arr (asked.map fun t => Json.str ((names.lookup t).getD t)) else Json.str t
      | .arr xs => Json.arr (xs.map fun x => match x with | .str t => Json.str ((names.lookup t).getD t) | x => x)
      | v => v
    let j := match j with | .obj m => Json.mkObj (m.toList.map fun (k, v) => (k, if ["law", "uses", "against"].contains k then swap v else v)) | _ => j
    let given := match j.getObjVal? "facts" with | .ok (.obj m) => m.toList.map (·.1) | _ => []
    let (want, more) := if ["ask", "report", "path"].contains tool && (idsOf j "want").isEmpty then wanted parts given else ([], 0)
    let j := if want.isEmpty then j else j.setObjVal! "want" (arr (want.map Json.str))
    -- to work through a file one needs the facts of that law, not those of the bare section
    if tool == "laws" && s j "form" == "" && (idsOf j "uses").isEmpty then
      if let [k] := detailed then
        let r ← call lib₀ tool (j.setObjVal! "law" (Json.str k.id))
        if has r "files" then return r.mergeObj (obj [("built_on", arr (secs.map Section.json))])
    let r ← call lib tool j
    let r := if more == 0 then r else r.setObjVal! "more" (more : Json)
    let r := if detailed.isEmpty then r else r.mergeObj (obj [("detailed", arr (detailed.map lawCard))])
    if !["laws", "ask", "report"].contains tool then return r
    let l ← (secs.headD default).links c
    return r.mergeObj (obj (("section", (secs.headD default).json) :: elsewhere l))
  words_ (c : Corpus) (x : Section) : IO String := do
    let t := (← x.part c "text").trimAscii.toString
    if t == "" then return s!"The official words of {x.cite} are published at {← url c x}." else return t
  url (c : Corpus) (x : Section) : IO String := do
    let t ← x.part c "code"
    return ((((t.splitOn " url \"").getD 1 "").splitOn "\"").headD "")

/-- The places that cite a section, by the body of law that they are in, one line for each section. -/
def citedBy (self : String) (by_ : List String) (of_ : List String) (more : Nat := 0) (part : Bool := false) : List String :=
  let complete := if part then "The list covers only what this corpus holds; the end of this reply says what is missing." else if more == 0 then "The list is complete: every section of the corpus that is in force was read, and a text search finds only part of them." else "The list is not complete: see its end."
  let self := (cutPin self).1
  let title := (self.splitOn " U.S.C.").headD ""
  let kind := fun (t : String) =>
    if (t.splitOn " U.S.C. § ").length > 1 then (if self != title && t.startsWith (title ++ " U.S.C.") then s!"United States Code, title {title} itself" else
      if self != title then "United States Code, other titles" else "United States Code")
    else if (t.splitOn " C.F.R. ").length > 1 then "Code of Federal Regulations" else if t.startsWith "Pub. L." then "Public laws" else "Elsewhere"
  let all := (by_.map cutPin).filter (·.1 != self)
  -- the law of a State: its own code first
  let own := (self.splitOn "§").headD self
  if (self.splitOn " U.S.C.").length == 1 && (self.splitOn " C.F.R.").length == 1 then
    let here := (all.map (·.1)).eraseDups.filter fun h => (h.splitOn "§").headD h == own
    let other := (all.map (·.1)).eraseDups.filter fun h => (h.splitOn "§").headD h != own
    [s!"Cited by {plural here.length "other section" "other sections"} of the same code. {complete}"] ++
      (if here.isEmpty then [] else [String.intercalate "; " here]) ++ (if other.isEmpty then [] else [s!"Elsewhere, {plural other.length "section" "sections"}: {String.intercalate "; " other}"]) else
  -- the law of the States by kind and by State; `of_` says for each place in which body of law it stands, such as “Texas/code”
  let away := ((by_.zip of_).filter (·.2 != "")).map fun p => (p.2, (cutPin p.1).1)
  let states := [("code", "Codes of the States"), ("const", "Constitutions of the States"), ("admin", "Regulations of the States")].flatMap fun (k, name) =>
    let xs := (away.filter fun p => p.1.endsWith s!"/{k}").eraseDups
    let where_ := (xs.map (·.1)).eraseDups.mergeSort (fun a b => decide (a ≤ b))
    if xs.isEmpty then [] else s!"{name}, {plural xs.length "section" "sections"} in {where_.length} of them:" :: where_.map fun w => s!"  {(w.splitOn "/").headD ""}: {String.intercalate "; " ((xs.filter (·.1 == w)).map (·.2))}"
  let kinds := ["United States Code, other titles", "United States Code", s!"United States Code, title {title} itself", "Code of Federal Regulations", "Public laws", "Elsewhere"]
  [s!"Cited by the sections below. {complete} (Read from the words of each provision; notes on authority and source are not counted.)"] ++ kinds.flatMap fun k => (if k == "Elsewhere" then states else []) ++
    let xs := all.filter fun p => kind p.1 == k && !(k == "Elsewhere" && away.any (·.2 == p.1))
    let heads := (xs.map (·.1)).eraseDups
    if xs.isEmpty then [] else
      let where_ := heads.filterMap fun h => match (xs.filter (·.1 == h)).map (·.2) |>.filter (· != "") with | [] => none | pins => some s!"{h}: {String.intercalate ", " (pins.take 6)}{if pins.length > 6 then ", …" else ""}"
      [s!"{k}, {plural heads.length "section" "sections"}: {String.intercalate "; " heads}"] ++ (if where_.isEmpty || 40 < heads.length then [] else [s!"  where in them: {String.intercalate "; " where_}"])

/-- The same, and what the laws shown before have to do with it. A table without a law, after a law was found that may work these things out itself, has to say that no law is wanted. -/
def callAll (lib : Lib) (tool : String) (j : Json) : ExceptT Json IO Json := do
  let plain := tool == "table" && (idsOf j "law").map lower == ["none"]
  let j := match j with | .obj m => if plain then Json.mkObj (m.toList.filter (·.1 != "law")) else j | _ => j
  if tool == "table" && !plain && (idsOf j "law").isEmpty && s j "text" == "" then
    let l ← lib.seen.get
    if !l.isEmpty then
      fail_ s!"Which law decides? You have looked up {String.intercalate "; " ((l.take 3).map fun p => s!"{p.1} ({p.2})")}. If the question turns on one of them, give it as `law` and a column or formula for each of its facts: it applies the exceptions, limits and figures of each year itself. If you only want to count or add up what stands in the file, give \"law\": \"none\"."
  let r ← callOnce lib tool j
  -- who reads a list of what cites a law has to know which law was not read
  let r ← if has r "links" || has r "corpus" || (a r "each").any (has · "links") then
      (do match ← Corpus.open_ lib.root with | some c => return if c.absent.isEmpty then r else r.setObjVal! "absent" (arr (c.absent.map Json.str)) | none => return r : IO Json) else pure r
  if tool == "laws" then
    let shown := (a r "detailed" ++ (a r "laws").take 2).map (fun l => (s l "id", s l "title")) ++ (idsOf j "law").filterMap fun id => (lib.cards.find? (·.id == id)).map fun k => (k.id, k.title)
    lib.seen.modify fun l => ((shown.filter (·.1 != "")) ++ l).eraseDups.take 12
  return r

/-- What stands elsewhere, and the sections that a search found, as text. -/
partial def renderAll (tool : String) (full : Bool) (j : Json) (part : Bool := false) : String :=
  let part := part || has j "absent"
  let gone := if has j "absent" then "\n" ++ notHere (strs (a j "absent")) else ""
  if has j "each" then String.intercalate "\n\n" ((a j "each").map fun x => if has x "text" then s!"{s (o x "section") "cite"}: {s (o x "section") "title"}\n{s x "text"}" else renderAll tool full x part) ++ gone else
  let sec := fun (x : Json) => s!"{s x "cite"}: {s x "title"}{if s x "status" == "in force" then "" else s!" ({s x "status"})"}{if s x "asof" == "" then "" else s!" (text as of {s x "asof"})"}"
  let tail := lines <|
    (if has j "sections" && !has j "error" then ["", "In the whole law, the sections that fit best (give the citation as `law` to read, ask or test one):"] ++ (a j "sections").map fun x => "- " ++ sec x else []) ++
    (if (a j "may_fit").isEmpty then [] else ["", "Laws worked out in detail that may bear on it (give the name as `law`):"] ++ (a j "may_fit").map fun l => s!"- {s l "id"}: {s l "title"} ({s l "place"}){String.join (((strs (a l "questions")).take 1).map (": " ++ ·))}") ++
    (if has j "corpus" then ["", s!"And {(o j "corpus").getObjValD "sections"} sections of US law by citation or by words: federal law and the law of {String.intercalate ", " ((strs (a (o j "corpus") "places")).drop 1)}."] else []) ++
    (if has j "more" then [s!"{j.getObjValD "more"} more elements of this section are not shown; cite a subsection, such as “{s (o j "section") "cite"}(b)”, or name them with `want`."] else []) ++
    (if has j "exempt" then "Exemptions that stand in other sections:" :: ((a j "exempt").take 8).map fun x => s!"- {s x "cite"}: {s x "say"}" else []) ++
    (if has j "penalty" then "Penalties that stand in other sections:" :: ((a j "penalty").take 8).map fun x => s!"- {s x "cite"}: {s x "say"}" else [])
  if has j "links" then
    let l := o j "links"
    let only := (a j "members").map fun x => s!"{((s x "cite").splitOn " ").getLastD ""} {s x "title"}"
    let first := if only.isEmpty then [sec (o j "section")] else [sec (o j "section"), s!"The sections: {String.intercalate "; " (only.take 60)}{if only.length > 60 then "; …" else ""}.", "What cites any of them, without what they say of each other:"]
    lines (first ++ (if !only.isEmpty then [] else if has l "cites" then ["Cites:"] ++ (a l "cites").map (fun p => let p := strs (match p with | .arr x => x.toList | _ => []); s!"- {if p.headD "" == "" then "" else "(" ++ (p.headD "").replace "/" ")(" ++ ") → "}{p.getD 1 ""}") else ["It cites no other section."]) ++
      (if has l "by" then let more := (l.getObjValAs? Nat "cited").toOption.getD 0 - (a l "by").length; citedBy (s (o j "section") "cite") (strs (a l "by")) (strs (a l "of")) more part ++ (if more == 0 then [] else [s!"And {more} more places outside the United States Code."]) else [if part then "No other section in this corpus cites it." else "No other section cites it."])) ++ tail ++ gone
  else
    let detailed := if has j "detailed" then
        lines ("WORKED OUT IN DETAIL. For an amount, a day, a yes or no, or the lines of a file, use this law in place of the section; it joins the section with the rules around it:" ::
          (a j "detailed").map fun l => s!"- {s l "id"}: {s l "title"} ({s l "place"}): {String.intercalate " / " ((strs (a l "questions")).take 2)}") ++ "\n\n" else ""
    let detailed := if has j "built_on" then
        let on := String.intercalate " and " ((a j "built_on").map (s · "cite"))
        s!"{on}: Eagle has a law worked out in detail on it, which joins it with the rules around it. That law follows; use it by its name, with its own facts. For the official words of {on} use `form: \"text\"`.\n\n" else detailed
    let r := detailed ++ render tool full j
    (if r == "" then (tail.dropWhile (· == '\n')).toString else r ++ (if tail == "" then "" else "\n" ++ tail)) ++ gone

end Eagle.Query

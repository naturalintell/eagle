import Lean.Data.Json
import Eagle.Query.Load

/-! # All of US law

The corpus holds one Eagle program for each section of the law: the Constitution, the United States Code, the Code of Federal
Regulations, public laws, orders of the President, holdings of the Supreme Court, and the codes and regulations of the States. This file finds
a section by its citation or by words, and gives its program to the same compiler that reads every other law. Nothing about any law
is written here: the names of places and codes, the ways to cite them and the programs are files of the corpus. -/

namespace Eagle.Query
open Lean

/-- One body of law, such as the United States Code: its folder, the place, other names of the place, and the sizes of its indexes. -/
structure Body where
  path : String
  place : String
  also : List String
  words : Nat
  names : Nat
  size : Nat
deriving Inhabited

structure Corpus where
  root : System.FilePath
  bodies : List Body
  /-- what is not here: places whose law, or a part of it, is missing (“Arizona”, “Texas (regulations)”), and, starting with “the”, anything else (“the official words of …”) -/
  absent : List String

/-- One section as its table of contents gives it. -/
structure Section where
  body : Body
  /-- its place in the body of law, from 0 -/
  at_ : Nat
  id : String
  cite : String
  status : String
  rules : Nat
  head : String
deriving Inhabited

def Corpus.shard : Nat := 40
def Corpus.page : Nat := 256

/-- FNV-1a, as the program that writes the corpus computes it. -/
def fnv (s : String) : Nat := (s.toUTF8.foldl (fun h b => (h ^^^ b.toUInt32) * 16777619) (2166136261 : UInt32)).toNat

def readLines (p : System.FilePath) : IO (List String) :=
  (do return ((← IO.FS.readFile p).splitOn "\n").filter (· != "") : IO (List String)).catchExceptions fun _ => pure []

/-- The corpus is in EAGLE_CORPUS, in `corpus/` beside the laws, or in `~/.cache/eagle/corpus`. -/
def Corpus.open_ (home : System.FilePath) : IO (Option Corpus) := do
  let own := (← IO.getEnv "HOME").map fun h => (h : System.FilePath) / ".cache" / "eagle" / "corpus"
  let cands := match ← IO.getEnv "EAGLE_CORPUS" with | some p => [(p : System.FilePath)] | none => (home / "corpus") :: own.toList
  for c in cands do
    let bs := (← readLines (c / "bodies.tsv")).filterMap fun l => match l.splitOn "\t" with
      | [p, n, a, w, k, z] => some { path := p, place := n, also := (a.splitOn " ").filter (· != ""), words := w.toNat!, names := k.toNat!, size := z.toNat! : Body }
      | _ => none
    if !bs.isEmpty then return some ⟨c, bs, ← readLines (c / "absent.tsv")⟩
  return none

/-- What a reply has to say of the law that is not here. -/
def notHere (absent : List String) : String :=
  let (other, places) := absent.partition (·.startsWith "the ")
  if absent.isEmpty then "" else s!"Not in this corpus: {String.intercalate "; " ((if places.isEmpty then [] else ["the law of " ++ String.intercalate ", " places]) ++ other)}."

def Corpus.sectionAt (c : Corpus) (b : Body) (n : Nat) : IO (Option Section) := do
  let ls ← readLines (c.root / b.path / "toc" / s!"{n / Corpus.page}.tsv")
  return (ls[n % Corpus.page]?).bind fun l => match l.splitOn "\t" with
    | [i, ci, st, k, h] => some ⟨b, n, i, ci, st, k.toNat!, h⟩
    | _ => none

/-- The part of a file that belongs to this section. -/
def Section.part (c : Corpus) (x : Section) (kind : String) : IO String := do
  let p := c.root / x.body.path / kind / s!"{x.at_ / Corpus.shard}.{if kind == "code" then "law" else "txt"}"
  let t ← (IO.FS.readFile p : IO String).catchExceptions fun _ => pure ""
  match t.splitOn s!"-- @ {x.id}\n" with
  | _ :: r :: _ => return (r.splitOn "\n-- @ ").headD ""
  | _ => return ""

def Section.links (c : Corpus) (x : Section) : IO Json := do
  let ls ← readLines (c.root / x.body.path / "links" / s!"{x.at_ / Corpus.shard}.jsonl")
  match ls[x.at_ % Corpus.shard]? with
  | some l => match Json.parse l with
    -- `of` counts how many of the places in `by` stand in one body of law after another; here each place gets its own, such as “Texas/code”
    | .ok j => return match j.getObjVal? "of" with
      | .ok (.arr l) => j.setObjVal! "of" (Json.arr (l.flatMap fun p => match p with
        | .arr #[.str b, n] =>
          let place := if b.startsWith "us/" then "" else ((c.bodies.find? (·.path == b)).map (·.place)).getD "" ++ "/" ++ (b.splitOn "/").getLastD ""
          Array.replicate (n.getNat?.toOption.getD 0) (Json.str place)
        | _ => #[]))
      | _ => j
    | .error _ => return Json.null
  | none => return Json.null

def Section.sayStatus (x : Section) : String := match x.status with
  | "inForce" => "in force" | "unknown" => "of unknown status" | s => s

/-! ## Citations -/

/-- A citation, taken apart: the place, the kind of law, the numbers in it without the subdivision, and the other words. -/
structure Cited where
  place : String
  kinds : List String
  nums : List String
  hints : List String
  whole : String

def romanNat (t : String) : Option Nat :=
  let v := fun (c : Char) => match c with | 'i' => some 1 | 'v' => some 5 | 'x' => some 10 | 'l' => some 50 | _ => none
  let ds := t.toList.filterMap v
  if ds.isEmpty || ds.length != t.length then none
  else some ((ds.zip (ds.drop 1 ++ [0])).foldl (fun (s : Int) (a, b) => if a < b then s - a else s + a) 0).toNat

def ordinals : List String := "first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth twentieth".splitOn " "

/-- A citation as a key of the index: its letters, numbers, brackets and dashes, the points inside numbers, and | between two numbers or two letters with a § between them. `printed` in scripts/corpus.py does the same. -/
def printed (t : String) : String :=
  let cs := ((lower t).replace "½" " 1/2").toList.map fun c => if c == '–' || c == '—' then '-' else c
  let letter := fun (c : Char) => 'a' ≤ c && c ≤ 'z'
  -- the characters so far, whether something was left out after them, and whether that was a §
  let out := (cs.zip (cs.drop 1 ++ [' '])).foldl (init := (([] : List Char), false, false)) fun (out, gap, sign) (c, d) =>
    if c.isDigit || letter c || ['(', ')', '-'].contains c || (c == '.' && d.isDigit) then
      (c :: (if (gap && c.isDigit && (out.head?.any Char.isDigit)) || (sign && letter c && out.head?.any letter) then '|' :: out else out), false, false)
    else (out, true, sign || c == '§')
  String.ofList out.1.reverse

/-- The comma in a number such as 4-3,948 belongs to the number. -/
def numberComma (t : String) : String :=
  let cs := t.toList.toArray
  String.ofList <| cs.toList.zipIdx.map fun (c, i) =>
    let digit := fun (k : Nat) => (cs.getD k ' ').isDigit
    let word := ((cs.extract 0 i).toList.reverse.takeWhile (· != ' '))
    if c == ',' && word.contains '-' && digit (i - 1) && digit (i + 1) && digit (i + 2) && digit (i + 3) && !digit (i + 4) then '‚' else c

def toRoman (n : Nat) : String := Id.run do
  let mut (n, out) := (n, "")
  for (v, r) in [(100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")] do
    while n ≥ v do n := n - v; out := out ++ r
  return out

/-- Read a citation in any usual form: “29 U.S.C. § 2102(a)”, “Cal. Lab. Code § 203”, “820 ILCS 115/5”, “us/usc/29/2102”. -/
def Corpus.readCite (c : Corpus) (t : String) : Option Cited := do
  let low := (lower t).trimAscii.toString
  let low := [("w. va.", "wva"), ("w.va.", "wva"), ("w va ", "wva "), ("n. c.", "nc"), ("n. d.", "nd"), ("s. c.", "sc"), ("s. d.", "sd"), ("n. car.", "nc"), ("s. car.", "sc"), ("nmsa 1978", "nmsa")].foldl (fun t p => t.replace p.1 p.2) low
  let low := numberComma low
  -- the name that the corpus itself uses
  if let some b := c.bodies.find? fun b => low.startsWith (b.path ++ "/") then
    let r := (low.drop (b.path.length + 1)).toString.splitOn "/"
    return ⟨b.place, [b.path], [String.intercalate "/" (r.take (r.length - 1)), r.getLastD ""], [], r.getLastD ""⟩
  -- “2102(a)(1)” is section 2102; a dash of any kind is a dash
  let cut := fun (w : String) => if w.startsWith "(" then "" else (w.splitOn "(").headD ""
  let ws := (((low.map fun ch => if ch == '§' || ch == ',' || ch == ';' || ch == '\u00a0' then ' ' else if ch == '–' || ch == '—' then '-' else ch).splitOn " ").map cut).filter (· != "")
  let trim := fun (w : String) => (w.dropEndWhile (· == '.')).toString
  let bare := fun (w : String) => String.ofList (w.toList.filter fun ch => ch != '.')
  let isNum := fun (w : String) => w.any Char.isDigit && !["u.s.c", "c.f.r"].contains w
  let nums := (ws.filter isNum).map fun w => (trim w).replace "‚" ","
  let words := (ws.filter (!isNum ·)).map bare
  let ordinal := fun (w : String) => (ordinals.idxOf? w).map (· + 1) |>.or (if ["st", "nd", "rd", "th"].any (w.endsWith ·) then (w.dropEnd 2).toString.toNat? else none)
  let has := fun (l : List String) => words.any l.contains
  let us := ((c.bodies.find? fun b => b.path.startsWith "us/").map (·.place)).getD ""
  let skip := ["section", "sec", "s", "title", "tit", "chapter", "the", "of", "code", "art", "article", "amend", "amendment", "part", "§§", "ann", "stat", "statutes", "in", "and", "&", "r", "reg", "regs", "admin", "const", "constitution"]
  let hints := words.filter fun w => !skip.contains w
  let next := fun (l : List String) => ((ws.map bare).dropWhile fun w => !l.contains w)[1]?
  -- a State that is named: its full name, or a short form as a word of the citation
  let named := fun (first : Nat) => (c.bodies.filter fun b => !b.path.startsWith "us/").find? fun b =>
    let full := lower b.place
    !(full == "virginia" && words.contains "west") && ((s!" {String.intercalate " " words} ".splitOn s!" {full} ").length > 1 || b.also.any fun a => (words.take first).contains (bare a) && (bare a != "or" && bare a != "in" && bare a != "me" && bare a != "de" || words.head? == some (bare a)))
  -- the first word comes first: “N.Y. Fam. Ct. Act” is not a law of Connecticut
  let state := (named 1).or (named 3)
  if has ["usc", "usca"] then return ⟨us, ["us/usc"], nums, [], ""⟩
  if has ["cfr"] then return ⟨us, ["us/cfr"], nums, [], ""⟩
  -- the tax code by its own name: “IRC 1202”, “section 280G of the Internal Revenue Code”
  if has ["irc"] || (low.splitOn "internal revenue code").length > 1 then return ⟨us, ["us/usc"], ["26", nums.headD ""], [], ""⟩
  if low.startsWith "pub" && has ["l", "law"] then
    let n := (nums.headD "").replace "-" "/"
    return ⟨us, ["us/pl"], [n, "s" ++ nums.getD 1 "1"], [], ""⟩
  if has ["executive", "eo"] then return ⟨us, ["us/pres"], ["eo", nums.headD ""], [], ""⟩
  if has ["proclamation"] then return ⟨us, ["us/pres"], ["proc", nums.headD ""], [], ""⟩
  if state.isNone && has ["const", "constitution", "amendment", "amend"] then
    let am := has ["amend", "amendment"]
    let k ← (ws.findSome? ordinal).or <| ((next (if am then ["amend", "amendment"] else ["art", "article"])).bind fun w => (romanNat w).or w.toNat?).or ((words.findSome? fun w => if w.length > 1 || w == "v" || w == "x" || w == "i" then romanNat w else none).or ((nums.head?).bind String.toNat?))
    let sec := (nums.filter fun n => n != toString k && n.all Char.isDigit).head?
    return ⟨us, ["us/const"], ["_", (if am then "amdt" else "art") ++ toString k ++ (match sec with | some s => ".s" ++ s | none => "")], [], ""⟩
  let b ← state
  let st := (b.path.splitOn "/").headD ""
  let admin := has ["admin", "regs", "reg", "regulations", "administrative", "kar", "oar", "wac", "nac", "csr", "vac", "ncac", "aac", "regulation", "rule", "rules", "csr1"] || (words.contains "r" && !words.contains "ann")
  if has ["const", "constitution"] then
    -- “Cal. Const. art. I, § 7”, as the corpus prints it
    let art := (next ["art", "article"]).map fun w => match w.toNat? with | some n => toRoman n | none => w
    let sec := (nums.filter fun n => some n != next ["art", "article"]).getLastD ""
    return ⟨b.place, [s!"{st}/const"], nums, [], printed s!"{b.place} Const. art. {art.getD ""}, § {sec}"⟩
  let kinds := if admin then ["admin"] else ["code"]
  -- some regulations are numbered with words in between: “16 NCAC 06A .0104”
  let whole := String.intercalate " " ((ws.map fun w => if w.any Char.isDigit then trim w else w).filter fun w => !b.also.contains w || ["ncac", "aac"].contains (bare w))
  return ⟨b.place, kinds.map fun k => s!"{st}/{k}", nums, hints.filter fun w => !(b.also.map bare).contains w && !((lower b.place).splitOn " ").contains w, whole⟩

/-- All sections with this number, in one body of law. -/
def Corpus.numbered (c : Corpus) (b : Body) (n : String) : IO (List Section) := do
  if n == "" then return []
  let ls ← readLines (c.root / b.path / "names" / s!"{fnv n % b.names}.tsv")
  let some l := ls.find? (·.startsWith (n ++ "\t")) | return []
  ((((l.splitOn "\t").getD 1 "").splitOn " ").filterMap String.toNat?).filterMapM (c.sectionAt b)

/-- The words that name each title or code of a body of law. -/
def Corpus.folders (c : Corpus) (b : Body) : IO (List (String × Nat × Nat × List String)) := do
  return (← readLines (c.root / b.path / "folders.tsv")).filterMap fun l => match l.splitOn "\t" with
    | [f, a, n, w] => some (f, a.toNat!, n.toNat!, (((lower w).map fun ch => if ch.isAlphanum || ch == '\'' then ch else ' ').splitOn " ").filter (· != "")) | _ => none

/-- The name of a section's program: `us/usc/29/2102` is `usc_29_2102`, `ca/code/lab/1198.5` is `ca_lab_1198_5`. -/
def programName (id : String) : String :=
  let t := (lower (if id.startsWith "us/" then (id.drop 3).toString else id)).replace "/code/" "/"
  String.intercalate "_" (((t.map fun c => if c.isDigit || ('a' ≤ c && c ≤ 'z') then c else ' ').splitOn " ").filter (· != ""))

/-- The section whose program has this name. -/
def Corpus.named (c : Corpus) (t : String) : IO (Option Section) := do
  if !t.contains '_' || t.any (fun ch => !(ch.isDigit || ('a' ≤ ch && ch ≤ 'z') || ch == '_')) then return none
  for b in c.bodies do
    let pre := programName (b.path ++ "/") ++ "_"
    if t.startsWith pre then
      for (f, a, n, _) in ← c.folders b do
        if f == "" || t.startsWith (pre ++ programName f ++ "_") then
          for k in [a / Corpus.page : (a + n + Corpus.page - 1) / Corpus.page] do
            for (l, i) in (← readLines (c.root / b.path / "toc" / s!"{k}.tsv")).zipIdx do
              if programName ((l.splitOn "\t").headD "") == t then return ← c.sectionAt b (k * Corpus.page + i)
  return none

/-- The words that name a whole chapter or part, and its number: “29 CFR part 825”, “RSA chapter 275”. -/
def wholePart (t : String) : Option (String × String) :=
  let ws := ((lower t).splitOn " ").filter (· != "")
  let bare := fun (w : String) => (w.dropEndWhile fun ch => ch == '.' || ch == ',').toString
  let ws := ws.map bare
  if ws.length < 3 || t.contains '§' then none else
  match ws.reverse with
  | n :: w :: more => if (["chapter", "ch", "chap", "part", "pt", "subchapter", "subpart"].contains w || w == "c" && ["m.g.l", "g.l", "mgl", "laws"].contains (more.headD "")) && n.any Char.isDigit then some (String.intercalate " " (ws.take (ws.length - 2)), n) else none
  | _ => none

/-- A chapter of the United States Code, with its first and last section in force. -/
structure Chapter where
  title : String
  number : String
  name : String
  first : String
  last : String

/-- The chapter that “29 USC chapter 8” names. -/
def Corpus.chapter (c : Corpus) (t : String) : IO (Option Chapter) := do
  let some (before, n) := wholePart t | return none
  let some b := c.bodies.find? (·.path == "us/usc") | return none
  if !((c.readCite (before ++ " 1")).any fun q => q.kinds.contains "us/usc") then return none
  let title := (((before.map fun ch => if ch.isAlphanum then ch else ' ').splitOn " ").find? fun w => w.any Char.isDigit).getD ""
  if !(["chapter", "chap", "ch"].any fun w => ((lower t).splitOn (w ++ " ")).length > 1 || ((lower t).splitOn (w ++ ". ")).length > 1) then return none
  return (← readLines (c.root / b.path / "parts.tsv")).findSome? fun l => match l.splitOn "\t" with
    | t' :: n' :: name :: a :: z :: _ => if lower t' == title && lower n' == n then some ⟨t', n', name, a, z⟩ else none
    | _ => none

/-- The two ends of a run of sections: “29 USC 2101” and “2109” of “29 USC 2101 to 2109”. Each end has a number or can be read as a citation. -/
def Corpus.ends (c : Corpus) (t : String) : Option (String × String) :=
  [" to ", " through ", " thru "].findSome? fun w => match t.splitOn w with
    | [a, b] => if [a, b].all fun x => x.any Char.isDigit || (c.readCite x).isSome then some (a, b) else none
    | _ => none

/-- The sections that a citation can mean, best first; more than one if it does not say which. -/
def Corpus.lookup (c : Corpus) (t : String) : IO (List Section) := do
  let live := fun (xs : List Section) => let ys := xs.filter (·.status == "inForce"); if ys.isEmpty then xs.take 1 else ys
  if (wholePart t).isSome || (c.ends t).isSome then
    -- “7 C.F.R. part 1944, Exhibit D to Subpart K of Part 1944” is the name of one section, and not a part of the code
    let place := (c.readCite t).map (·.place)
    for b in c.bodies.filter fun b => some b.place == place do
      let xs ← c.numbered b ("~" ++ printed t)
      if !xs.isEmpty then return live xs
    return []
  -- the citation as the corpus prints it, or its own name for the section
  let low := ((lower t).trimAscii.toString.replace "–" "-")
  if let some b := c.bodies.find? fun b => low.startsWith (b.path ++ "/") then return live (← c.numbered b ("=" ++ (low.drop (b.path.length + 1)).toString))
  if let some x ← c.named low then return [x]
  let q := c.readCite t
  for b in c.bodies.filter fun b => q.all (·.place == b.place) do
    let xs ← c.numbered b ("~" ++ printed t)
    if !xs.isEmpty then return live xs
  let some q := q | return []
  if q.kinds.all (·.endsWith "/const") && !q.whole.isEmpty then
    for b in c.bodies.filter fun b => q.kinds.contains b.path do
      let xs ← c.numbered b ("~" ++ q.whole)
      if !xs.isEmpty then return live xs
  let mut out : List (Nat × Section) := []
  for b in c.bodies.filter fun b => q.kinds.contains b.path do
    let n := q.nums.getLastD ""
    let mut found ← c.numbered b n
    if found.isEmpty && q.whole != n then found ← c.numbered b q.whole
    let title := if q.nums.length > 1 then (q.nums.dropLast).getLastD "" else ""
    let fs ← if q.hints.isEmpty then pure [] else c.folders b
    for x in found do
      let ps := (x.id.splitOn "/").drop 2
      let folder := String.intercalate "/" ps.dropLast
      let base := (folder.splitOn "_").headD ""
      let same := title == "" || title == folder || title == base || title.replace "-" "_" == folder || (title == "_" && folder == "")
      let keys := ((fs.find? (·.1 == folder)).map (·.2.2.2)).getD []
      let fit := (q.hints.filter fun h => keys.any fun k => k.startsWith h || h.startsWith k && k.length > 2).length
      if same then out := out ++ [(fit, x)]
  let top := out.foldl (fun m p => max m p.1) 0
  -- what is in force comes first
  return live ((out.filter (·.1 == top)).map (·.2))

/-! ## Words -/

def stopWords : List String := ("a an and any are as at be been but by do does for from had has have he her his i if in into is it its may me my not no of on or other our shall she so such than that the their them then there these they this those to under up upon was we were what when where which who whom whose will with would you your must can").splitOn " "

/-- The sections in force from one to another, as a bill names them: “29 USC 2101 to 2109”, “Ark. Code 4-88-101 through 4-88-115”, “29 USC 2101-2109”; or a whole chapter or part whose number
begins the numbers of its sections, such as “29 CFR part 825” and “RSA chapter 275”. -/
def Corpus.range (c : Corpus) (t : String) (most : Nat := 600) : IO (List Section) := do
  let t := (((t.replace "§§" "§").replace "–" "-").replace "—" "-").trimAscii.toString
  let folder := fun (z : Section) => (z.id.splitOn "/").dropLast
  let live := fun (xs : List Section) => xs.filter (·.status == "inForce")
  let one := fun (s : String) => do match ← (c.lookup s : IO _) with | [x] => return some x | _ => return none
  let between := fun (a b : String) => do
    let (a, b) := (a.trimAscii.toString, b.trimAscii.toString)
    let some x ← one a | return []
    let before := String.intercalate " " (a.splitOn " ").dropLast
    -- the end is a citation of its own, or a number alone
    let y ← match ← one b with | some y => pure (some y) | none => one (before ++ " " ++ ((b.splitOn " ").getLastD ""))
    let some y := y | return []
    if folder x != folder y || y.at_ < x.at_ || x.at_ + most < y.at_ then return []
    return live (← (List.range (y.at_ + 1 - x.at_)).filterMapM fun k => (c.sectionAt x.body (x.at_ + k) : IO _))
  if let some (before, n) := wholePart t then
    -- a chapter of the United States Code, whose sections have numbers of their own
    if let some ch ← c.chapter t then return ← between s!"{ch.title} USC {ch.first}" s!"{ch.title} USC {ch.last}"
    -- one section of it, and from there both ways
    let own := fun (x : Section) => let k := ((lower x.id).splitOn "/").getLastD ""; [".", "-", ":"].any fun d => k.startsWith (n ++ d)
    -- a code that is cited by chapter and section: “Mass. Gen. Laws ch. 93A, § 2”
    for k in ["1", "2", "1a"] do
      if let some x ← one s!"{before} ch. {n}, § {k}" then
        if ((lower x.cite).splitOn s!"ch. {n}, §").length > 1 then
          let some (_, a, z, _) := (← c.folders x.body).find? fun f => f.1 == String.intercalate "/" (((x.id.splitOn "/").drop 2).dropLast) | return []
          if most < z then return []
          return live (← (List.range z).filterMapM fun k => (c.sectionAt x.body (a + k) : IO _))
    for k in [".1", ".100", ".101", ".01", ".10", ":1", "-1", "-2", "-101", "-01"] do
      if let some x ← one s!"{before} {n}{k}" then
        if own x then
          let go := fun (ks : List Nat) => do
            let mut out : List Section := []
            for k in ks do
              let some y ← (c.sectionAt x.body k : IO _) | break
              if !(own y && folder y == folder x) then break
              out := out ++ [y]
            return out
          let back ← go ((List.range (min x.at_ (most + 1))).map fun d => x.at_ - 1 - d)
          let on ← go ((List.range (most + 1)).map (x.at_ + ·))
          -- more than can be shown: better no answer than a part of it
          return if most < back.length + on.length then [] else live (back.reverse ++ on)
    return []
  for w in [" to ", " through ", " thru ", " - "] do
    if let [a, b] := t.splitOn w then return ← between a b
  let ws := t.splitOn "-"
  for k in (List.range ws.length).drop 1 do
    let xs ← between (String.intercalate "-" (ws.take k)) (String.intercalate "-" (ws.drop k))
    if !xs.isEmpty then return xs
  return []

/-- The stem of a word, cut the same way as in the index. -/
def stem (w : String) : String :=
  if (w.toList.headD ' ').isDigit then String.ofList (w.toList.filter (· != ',')) else
  let cut := [("ies", "y"), ("sses", "ss"), ("ing", ""), ("ed", ""), ("es", "e"), ("s", "")].find? fun (a, _) =>
    w.endsWith a && w.length ≥ a.length + 3 && !(a == "s" && (w.endsWith "ss" || w.endsWith "us" || w.endsWith "is"))
  let w := match cut with | some (a, b) => (w.dropEnd a.length).toString ++ b | none => w
  let cs := w.toList.reverse
  let w := match cs with | x :: y :: r => if w.length > 4 && x == y && !['l', 's', 'z'].contains x then String.ofList (y :: r).reverse else w | _ => w
  if w.length > 4 && w.endsWith "e" then (w.dropEnd 1).toString else w

def searchWords (t : String) : List String :=
  let cs := (lower t).toList.map fun c => if c.isDigit || ('a' ≤ c && c ≤ 'z') then c else ' '
  (((String.ofList cs).splitOn " ").filter fun w => w != "" && !stopWords.contains w).map stem |>.eraseDups

/-- The sections that hold these words, best first, in the bodies of law that are asked for. -/
def Corpus.search (c : Corpus) (text : String) (bodies : List Body) (most : Nat := 8) : IO (List (Nat × Section)) := do
  -- a State that is named says where to look, and is not a word to look for
  let states := (bodies.filter fun b => !b.path.startsWith "us/").map (·.place) |>.eraseDups
  let placed := states.flatMap fun p => searchWords p
  let ws := (searchWords text).filter fun w => !placed.contains w
  let mut all : List (Nat × Body × Nat) := []
  for b in bodies do
    let mut score : Std.HashMap Nat Nat := {}
    for w in ws do
      let ls ← readLines (c.root / b.path / "words" / s!"{fnv w % b.words}.tsv")
      let some l := ls.find? (·.startsWith (w ++ "\t")) | continue
      for p in ((l.splitOn "\t").getD 1 "").splitOn " " do
        if let [n, s] := p.splitOn ":" then score := score.alter n.toNat! fun o => some (o.getD 0 + s.toNat!)
    let best := (score.toList.map fun (n, s) => (s, n)).mergeSort fun a b => a.1 > b.1 || (a.1 == b.1 && a.2 ≤ b.2)
    let near := if states.isEmpty || states.contains b.place then 2 else 1
    all := all ++ (best.take most).map fun (s, n) => (s * near, b, n)
  let top := (all.mergeSort fun a b => a.1 ≥ b.1).take most
  top.filterMapM fun (s, b, n) => return (← c.sectionAt b n).map ((s, ·))

/-- The bodies of law to search: federal law, and that of a State if the words or `place` name it. -/
def Corpus.within (c : Corpus) (text place : String) : List Body :=
  let t := s!" {String.intercalate " " (((lower (text ++ " " ++ place)).map fun ch => if ch.isAlpha then ch else ' ').splitOn " " |>.filter (· != ""))} "
  let named := c.bodies.filter fun b => !b.path.startsWith "us/" && ((t.splitOn s!" {lower b.place} ").length > 1 && !(b.place == "Virginia" && (t.splitOn " west virginia ").length > 1)
    || (place != "" && b.also.contains (lower place).trimAscii.toString))
  if place != "" && !named.isEmpty then named else (c.bodies.filter fun b => ["us/usc", "us/cfr", "us/const"].contains b.path) ++ named

/-! ## Part of a section -/

/-- The subdivision that a citation ends with: “(b)(2)” of “29 USC 2102(b)(2)”; for a name of the corpus, what follows `#`. -/
def pinOf (t : String) : String :=
  match t.splitOn "#" with
  | [_, p] => String.join ((p.splitOn "/").map fun x => s!"({x})")
  | _ =>
    let last := ((t.splitOn " ").filter fun w => w.any Char.isAlphanum).getLastD ""
    -- “§ 2102 (b)” is written with a space too
    let before := (t.splitOn " (").drop 1
    let w := if last.startsWith "(" && !before.isEmpty then "(" ++ String.join (before.map fun p => "(" ++ p) |>.drop 1 |>.toString else last
    match w.splitOn "(" with
    | [_] => ""
    | _ :: ps => let p := "(" ++ String.intercalate "(" ps; ((p.dropEndWhile fun ch => ch != ')').toString.replace " " "")
    | [] => ""

/-- The names in a piece of a program, without what stands in quotes. -/
def namesIn (t : String) : List String :=
  let bare := String.join ((t.splitOn "\"").zipIdx.filterMap fun (p, i) => if i % 2 == 0 then some p else none)
  ((bare.map fun ch => if ch.isAlphanum || ch == '_' then ch else ' ').splitOn " ").filter (· != "")

/-- An element of a program: its kind, its name, the provision that states it, and its text. -/
structure Piece_ where
  kind : String
  name : String
  at_ : String
  text : String

def blocksOf (t : String) : List String := ((t.splitOn "\n\n").map fun b => b.trimAscii.toString).filter (· != "")

def piecesOf (t : String) : List Piece_ := (blocksOf t).filterMap fun b =>
  let ws := ((b.splitOn "\n").headD "").splitOn " "
  if ["law", "source", "fact", "usually"].contains (ws.headD "") then none
  else some ⟨ws.headD "", ws.getD 1 "", ((((b.splitOn "\n  §").getD 1 "").splitOn " ").headD ""), b⟩

/-- The program of one subdivision: its elements, and all that they rest on. -/
def slice (t pin : String) : Option String := Id.run do
  let ps := piecesOf t
  -- “§2102(b)(2)” begins with “2102(b)”, and “§21(a)(1)” with “21(a)”
  let mut keep := (ps.filter fun p => ((p.at_.splitOn "(").drop 1 |> String.intercalate "(" |> ("(" ++ ·)).startsWith pin).map (·.name)
  if keep.isEmpty then return none
  let used := fun (names : List String) => ps.filter fun p => names.contains p.name
  for _ in List.range ps.length do
    let more := (used keep).flatMap fun p => (namesIn p.text).filter fun n => ps.any (·.name == n)
    let next := (keep ++ more).eraseDups
    if next.length == keep.length then break
    keep := next
  let body := used keep
  let names := (body.flatMap fun p => namesIn p.text).eraseDups
  match blocksOf t with
  | top :: rest =>
    let facts := (rest.flatMap (·.splitOn "\n")).filter fun l => if l.startsWith "usually " then names.contains ((namesIn l).getLastD "") else l.startsWith "fact " && names.contains ((l.splitOn " ").getD 1 "")
    let id := (top.splitOn " ").getD 1 ""
    let tag := String.ofList (((lower pin).toList.map fun ch => if ch.isAlphanum then ch else ' ')) |>.splitOn " " |>.filter (· != "") |> String.intercalate "_"
    return some ((top.replace s!"law {id} " s!"law {id}__{tag} ") ++ "\n\n" ++ String.intercalate "\n" facts ++ "\n\n" ++ String.intercalate "\n\n" (body.map (·.text)) ++ "\n")
  | _ => return none

/-- The section as a file of the library, or the part of it that is pinned; and the elements in it. -/
def Section.file (c : Corpus) (x : Section) (pin : String := "") : IO (Option (LawFile × List Piece_)) := do
  let t ← x.part c "code"
  if t.trimAscii.toString == "" then return none
  let t := if pin == "" then t else (slice t pin).getD t
  return some (LawFile.make s!"corpus/{x.id}{pin}" default t, piecesOf t)

end Eagle.Query

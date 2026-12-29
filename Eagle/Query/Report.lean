import Eagle.Query.Text
import Eagle.Query.Lean
import Eagle.Query.Sha

/-!
# Reports

A report is three files that say the same thing: a page to read and print, the data, and a Lean file in which the
statements behind the answer are theorems. The data holds the text of the laws that were used, so that anyone can work
the answer out again.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean Json

/-- The statements behind the answers, ready for Lean. -/
def Asked.stmts (a : Asked) (t0 : Nat) : List Stmt :=
  let s0 := a.slot t0
  let t := match s0.kind with | .duty _ _ _ _ b => b | _ => t0
  let s := a.slot t
  let r := a.range t
  let gs := a.set.c.givens.map fun g => g.1
  let granted := if gs.isEmpty then "" else s!", with what the law takes for granted ({String.intercalate "; " gs})"
  -- each proof is about one end of the range, and its sentence says no more than that
  let lower := fun (p : Proof) => match r.iv.lo with | some l => p.goal.getLast? == some (Fm.leq (.var t) (.const (l - 1))) | none => false
  let side := fun (p : Proof) => match r.iv.lo, r.iv.hi, lower p with
    | some l, _, true => if s.ty == Ty.yesno then sayVal s l else s!"{s.head.pos} is {if s.ty == Ty.date then "not before" else "at least"} {showVal s.ty l}"
    | _, some h, false => if s.ty == Ty.yesno then sayVal s h else s!"{s.head.pos} is {if s.ty == Ty.date then "not after" else "at most"} {showVal s.ty h}"
    | _, _, _ => sayIv s r.iv
  let main := match r.by_ with
    | .working => [⟨s!"With these facts, {sayIv s (a.iv t)}. (Value {t})", stmtEval t (a.iv t)⟩]
    | .proofs ps => ps.map fun p =>
      ⟨s!"In every situation that fits these facts and obeys the law{granted}, {side p}. The theorem says that no such situation meets all the conditions listed in it, of which the last is the opposite. (Value {t})", stmtNever p.box p.goal p.uses p.cert⟩
  let o : Option Fm := match s.ty, r.iv.isPoint with
    | .yesno, some x => some (if x ≥ 1 then .yes t else (Fm.yes t).neg)
    | _, _ => none
  let why := match o.bind a.why with
    | some w => [⟨s!"These facts alone decide it{granted}, whatever the others are: {String.intercalate "; " (w.premises.map a.premiseText)}. Nobody of whom they are true is in a different position.", stmtNever w.proof.box w.proof.goal w.proof.uses w.proof.cert⟩]
    | none => []
  main ++ why

structure ReportOut where
  json : Json
  lean : String
deriving Inhabited

/-- The facts as given, so that they can be given again. -/
def factsObj (facts : List (String × Json)) : Json := Json.mkObj facts

def makeReport (s : Set_) (facts guesses : List (String × Json)) (want : List String) (question made : String) : Except Json ReportOut := do
  let res := askWith s facts guesses want true true
  if has res "error" then throw res
  let (s, known) ← match prepare s (facts ++ guesses) with | .ok k => pure k | .error _ => throw res
  let ts ← match targets s want with | .ok t => pure t | .error _ => throw res
  let first := mkAsked s known
  let a := first.pinned (ts.map fun t => match (first.slot t).kind with | .duty _ _ _ _ b => b | _ => t)
  -- what the law leaves only one value for is proved first; the rest counts on it
  let tied := (List.range first.prog.n).filter fun i => first.box.getD i .top != a.box.getD i .top
  let stmts := (tied ++ ts.filter (!tied.contains ·)).flatMap fun t => (if tied.contains t then first else a).stmts t
  let head := s!"An Eagle report.{if question = "" then "" else s!"\nQuestion: {question}"}\nLaws: {String.intercalate "; " (s.docs.map fun d => d.law.title)}\n\nEach theorem below speaks of every situation `s`: a value for every fact and conclusion, numbered as listed.\n`InBox` says that it fits the facts, `Valid` that it obeys the law. Lean's kernel checks the proofs."
  let lean := leanFile a.slots a.prog a.box head stmts
  let body := Json.mkObj [("eagle", "1"), ("made", made), ("question", question), ("facts", factsObj facts), ("guesses", factsObj guesses),
    ("forum", match s.c.view.forum with | some f => Json.str f | none => Json.null), ("as_of", match s.c.view.asOf with | some d => Json.str (isoDate d) | none => Json.null), ("want", arr (want.map Json.str)),
    ("laws", arr (s.docs.map fun d => obj [("id", d.law.id), ("title", d.law.title), ("place", d.law.place), ("file", d.file), ("sha256", Sha.ofString d.text), ("text", d.text)])),
    ("program", progJson s.c.prog), ("box", arr (a.box.map ivJson)), ("result", res), ("statements", arr (stmts.map fun st => Json.str st.says)), ("lean_sha256", Sha.ofString lean)]
  let fingerprint := Sha.ofString body.compress
  return ⟨body.setObjVal! "seal" (Json.str fingerprint), lean⟩

/-! ## The page -/

def esc (s : String) : String := (((s.replace "&" "&amp;").replace "<" "&lt;").replace ">" "&gt;").replace "\"" "&quot;"
def tag (t c body : String) : String := s!"<{t}{if c = "" then "" else s!" class=\"{c}\""}>{body}</{t}>"
def link (url text : String) : String := if url.startsWith "https://" || url.startsWith "http://" then s!"<a href=\"{esc url}\">{esc text}</a>" else esc text
def ul (c : String) (l : List String) : String := if l.isEmpty then "" else tag "ul" c (String.join (l.map (tag "li" "")))
def section_ (title body : String) : String := if body = "" then "" else s!"<section><h2>{esc title}</h2>{body}</section>"
def cap1 (s : String) : String := esc (cap s)

partial def condHtml (j : Json) : String :=
  let mark := s!"<b class=\"{s j "is"}\">{match s j "is" with | "yes" => "✓" | "no" => "✗" | _ => "?"}</b> "
  if has j "all" then mark ++ "all of" ++ ul "cond" ((a j "all").map condHtml)
  else if has j "any" then mark ++ "any of" ++ ul "cond" ((a j "any").map condHtml)
  else if has j "not" then mark ++ "not" ++ ul "cond" [condHtml (o j "not")]
  else mark ++ esc (s j "text") ++ (let w := (a j "with").map fun x => esc (s x "value"); if w.isEmpty then "" else s!" <i>({String.intercalate "; " w})</i>")

def clauseHtml (c : Json) : String :=
  let src := o c "source"
  tag "li" (s c "status") (s!"<span class=\"pin\">{esc (s c "pin")}</span> {link (s src "url") (s src "title")}" ++
    (if noWords (s c "quote") then "<p class=\"small\">The official wording is not quoted.</p>" else s!"<q>{esc (s c "quote")}</q>") ++
    (if s c "status" == "overridden" then s!"<p class=\"small\">Overridden by {esc (String.intercalate ", " (strs (a c "by")))}.</p>" else if s c "status" == "open" then "<p class=\"small\">Open: it depends on facts that are not known.</p>" else if s c "status" == "not met" then "<p class=\"small\">Its condition is not met.</p>" else "") ++
    (if has c "if" then s!"<div class=\"if\">{condHtml (o c "if")}</div>" else "") ++
    (if has c "worked" then s!"<p class=\"worked\">{esc (s c "worked")}</p>" else ""))

def stepHtml (j : Json) : String :=
  tag "li" "" (s!"<p class=\"say\">{cap1 (s j "say")}.</p>" ++
    (if has j "element" then s!"<p class=\"small\">{esc (s j "element")}</p>" else "") ++
    (if (a j "clauses").isEmpty then "" else tag "ul" "clauses" (String.join ((a j "clauses").map clauseHtml))) ++
    (if has j "otherwise" then s!"<p class=\"small\">No provision applies.</p>" else "") ++
    (if has j "act" then s!"<div class=\"if\">{condHtml (o j "act")}</div>" else "") ++
    (if has j "may" then s!"<div class=\"if\">What may be done: {condHtml (o j "may")}</div>" else "") ++
    (if has j "taken" then "<p class=\"small\">Taken as given. It was not worked out.</p>" else "") ++
    (if has j "court" then "<p class=\"small\">A court decides this; see the past cases.</p>" else ""))

def caseHtml (x : Json) : String :=
  link (s x "url") (s x "title") ++ (if has x "cite" then s!", {esc (s x "cite")}" else "") ++ s!" <span class=\"small\">{esc (s x "court")}, {esc (s x "decided")}</span><br><span class=\"small\">{esc (String.intercalate "; " ((a x "factors").map fun f => s f "text"))}: {esc (s x "result")}</span>"

def courtHtml (c : Json) : String :=
  s!"<p>{cap1 (s c "question")} is for a court to decide. It must treat like cases alike: a past case that was no stronger on any point sets a floor, and one that was no weaker on any point sets a ceiling.</p>" ++
  (if has c "atLeast" then s!"<h3>At least {esc (s (o c "atLeast") "text")}</h3>" ++ ul "" ((a (o c "atLeast") "because").map caseHtml) else "<p>No past case sets a floor here.</p>") ++
  (if (a c "persuasive").isEmpty then "" else "<h3>Other cases on such facts, which do not bind here</h3>" ++ ul "" ((a c "persuasive").map fun x => caseHtml x ++ s!" <span class=\"small\">{esc (s x "why")}</span>")) ++
  (if has c "atMost" then s!"<h3>At most {esc (s (o c "atMost") "text")}</h3>" ++ ul "" ((a (o c "atMost") "because").map caseHtml) else "<p>No past case sets a ceiling here.</p>") ++
  (if (a c "disagree").isEmpty then "" else "<h3>Cases that contradict each other, and so bind nobody here</h3>" ++ ul "" ((a c "disagree").map caseHtml))

def answerHtml (j : Json) : String :=
  let verdict := match s j "status" with
    | "settled" => "Settled" | "guessed" => "Settled, but only if a guess is right" | "court" => "Within what past cases allow" | "range" => "Partly open" | "silent" => "The law is silent" | "contradiction" => "The law contradicts itself" | _ => "Open"
  s!"<article><p class=\"verdict\">{verdict}</p><p class=\"answer\">{cap1 (s j "say")}.</p>{if has j "element" then s!"<p class=\"small\">{esc (s (o j "element") "title")}</p>" else ""}" ++
  section_ "What was guessed" (if has j "guessed" then s!"<p>This answer holds only if these facts, which nobody stated, are right: {esc (String.intercalate ", " (strs (a j "guessed")))}.</p>" else "") ++
  section_ "What this rests on" (if has j "because" then "<p>These alone decide it. No other fact can change the answer.</p>" ++ ul "" ((a j "because").map fun p => cap1 (s p "say")) else "") ++
  section_ "What would change it" (ul "" ((a j "unless").map fun c => cap1 (s c "if") ++ (if farText c == "" then "" else s!"<span class=\"small\">{esc (farText c)}</span>"))) ++
  section_ "Past cases" (String.join ((a j "courts").map courtHtml)) ++
  section_ "Still to ask" (ul "" ((a j "needs").map fun n => esc (if has n "ask" then s n "ask" else s n "phrase"))) ++
  section_ "Step by step" (tag "ol" "steps" (String.join ((a j "steps").map stepHtml))) ++ "</article>"

def css : String := "
@page { margin: 22mm 20mm }
* { box-sizing: border-box }
body { font: 16px/1.55 -apple-system, 'Helvetica Neue', Helvetica, Arial, sans-serif; color: #000; background: #fff; max-width: 44rem; margin: 0 auto; padding: 4rem 1.5rem 6rem }
h1, h2, h3, .answer { font-family: 'Cormorant Garamond', Garamond, 'EB Garamond', Georgia, serif; font-weight: 500; line-height: 1.15 }
h1 { font-size: 2.6rem; margin: 0 0 .75rem; letter-spacing: -.01em }
h2 { font-size: 1.5rem; margin: 3rem 0 .75rem }
h3 { font-size: 1.15rem; margin: 1.5rem 0 .25rem }
a { color: inherit; text-underline-offset: .15em; text-decoration-thickness: 1px }
.small, .meta { font-size: .875rem; color: #555 }
.verdict { margin: 3.5rem 0 .5rem; font-size: .875rem; color: #555 }
.answer { font-size: 2rem; margin: 0 }
table { width: 100%; border-collapse: collapse; font-size: .95rem }
td { padding: .5rem 0; border-top: 1px solid #ddd; vertical-align: top } td:last-child { text-align: right; padding-left: 1.5rem; white-space: nowrap }
ul, ol { padding-left: 1.2rem } li { margin: .35rem 0 }
ol.steps { padding: 0; list-style: none; counter-reset: n } ol.steps > li { counter-increment: n; border-top: 1px solid #ddd; padding: 1rem 0 1rem 2.5rem; position: relative; margin: 0; break-inside: avoid }
ol.steps > li::before { content: counter(n); position: absolute; left: 0; color: #888; font-variant-numeric: tabular-nums }
.say { margin: 0; font-weight: 600 }
ul.clauses { list-style: none; padding: 0; margin: .5rem 0 0 } ul.clauses > li { margin: .75rem 0; font-size: .925rem }
li.overridden, li[class='not met'], li.open { color: #666 }
.pin { font-weight: 600 } q { display: block; margin: .25rem 0; font-family: 'Cormorant Garamond', Garamond, Georgia, serif; font-size: 1.1rem; line-height: 1.35 }
.if { font-size: .875rem; color: #444 } ul.cond { list-style: none; margin: 0; padding-left: 1.1rem } ul.cond li { margin: .1rem 0 }
.worked { margin: .25rem 0; font-variant-numeric: tabular-nums }
code, pre { font: .8rem/1.5 ui-monospace, Menlo, monospace } pre { white-space: pre-wrap; overflow-wrap: anywhere }
details { margin: 1rem 0 } summary { cursor: pointer }
@media print { body { padding: 0; font-size: 11pt } details { display: none } }
"

def pageHtml (j : Json) (lean : String) (kernel : String) : String :=
  let res := o j "result"
  let laws := a j "laws"
  let title := if s j "question" = "" then "What the law says" else s j "question"
  let facts := a res "facts" ++ a res "taken"
  let bare := (a res "answers").any fun x => (a x "steps").any fun st => (a st "clauses").any fun c => noWords (s c "quote")
  "<!doctype html>\n<html lang=\"en\"><head><meta charset=\"utf-8\"><meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">" ++
  s!"<title>{esc title}</title><style>{css}</style></head><body>" ++
  s!"<h1>{esc title}</h1><p class=\"meta\">{esc (String.intercalate "; " (laws.map fun l => s!"{s l "title"} ({s l "place"})"))}<br>Report made on {esc (s j "made")}</p>" ++
  String.join ((a res "answers").map answerHtml) ++
  section_ "The facts given" (if facts.isEmpty then "<p>None.</p>" else tag "table" "" (String.join (facts.map fun f => s!"<tr><td>{cap1 (s f "phrase")}</td><td>{esc (s f "value")}</td></tr>"))) ++
  section_ "What this does not cover" (ul "" ((a res "omits").map fun | .str t => esc t | _ => "")) ++
  section_ "How this was checked" (
    s!"<p>The answer was not written by a language model. The law was written as a program in Eagle, and the answer was worked out from that program and the facts above. The statements below are theorems about every situation that fits these facts. {esc kernel}</p>" ++
    ul "" ((a j "statements").map fun | .str t => esc t | _ => "") ++
    s!"<p>What the check does not show: that the facts are right, or that the program says what the law means. For the second, each step names its provision {if bare then "and quotes it where the law file has the official words" else "and quotes it"}, so that it can be compared with the official text.</p>" ++
    tag "table" "" (String.join (laws.map fun l => s!"<tr><td>{esc (s l "file")}</td><td><code>{esc ((s l "sha256").take 16).toString}</code></td></tr>") ++ s!"<tr><td>This report</td><td><code>{esc ((s j "seal").take 16).toString}</code></td></tr>") ++
    s!"<details><summary>The proof, for Lean</summary><pre>{esc lean}</pre></details>") ++
  "<p class=\"small\" style=\"margin-top:4rem\">This is information about the law, not legal advice.</p>" ++
  s!"<script type=\"application/json\" id=\"eagle\">{(j.compress.replace "<" "\\u003c")}</script></body></html>\n"

def kernelOk : String := "Lean's kernel checked them when this report was made."
def kernelAbsent : String := "Lean was not at hand when this report was made; the built-in checker, which is itself proved correct, accepted the proofs."

structure Checked where
  ok : Bool
  notes : List String
  lean : String := ""
  docs : List Doc := []
deriving Inhabited

/-- Make the whole report again from the law texts, the facts and the question that it holds, and compare every part. A fingerprint
that fits shows nothing by itself: whoever changes a report can work it out again. -/
def verifyReport (j : Json) (lib : String → Option Doc) : Checked := Id.run do
  let laws := a j "laws"
  let mut other : List String := []
  let mut alone : List String := []
  for l in laws do
    match lib (s l "id") with
    | some d => if d.text != s l "text" then other := other ++ [s l "id"]
    | none => alone := alone ++ [s l "id"]
  let mut notes : List String := []
  if !other.isEmpty then notes := notes ++ [s!"this report does not rest on this library's text of {String.intercalate ", " other}: the law was changed since, or the text in the report was"]
  if !alone.isEmpty then notes := notes ++ [s!"{String.intercalate ", " alone} is not in this library, so nothing here says whether the text in the report is the law"]
  let docs := laws.map fun l => readLaw (s l "file") (s l "text")
  let good := docs.filterMap fun | .ok d => some d | _ => none
  if laws.isEmpty || good.length != docs.length then return ⟨false, notes ++ ["a law in the report cannot be read"], "", []⟩
  let lists := match j.getObjVal? "facts" with
    | .ok (.obj m) => (listsIn m.toList).toOption.getD []
    | _ => []
  let view : View := { forum := if has j "forum" then some (s j "forum") else none, asOf := (readDate (s j "as_of")).toOption, lists }
  match compileDocs good view with
  | .error e => return ⟨false, notes ++ [e.say], "", []⟩
  | .ok st =>
    let given_ := fun (k : String) => match j.getObjVal? k with | .ok (.obj m) => m.toList | _ => []
    match makeReport st (given_ "facts") (given_ "guesses") (strs (a j "want")) (s j "question") (s j "made") with
    | .error e => return ⟨false, notes ++ (strs (a e "error")) ++ ["with these facts the law texts in the report give no answer"], "", good⟩
    | .ok r =>
      let keys := fun (x : Json) => match x with | .obj m => m.toList.map fun (p : String × Json) => p.1 | _ => []
      let odd := ((keys j ++ keys r.json).eraseDups).filter fun k => (j.getObjValD k).compress != (r.json.getObjValD k).compress
      let named := fun (k : String) => match k with
        | "seal" => "the fingerprint" | "result" => "the answer" | "statements" => "the statements" | "program" => "the program" | "box" => "the ranges of the facts" | "lean_sha256" => "the fingerprint of the Lean file" | "laws" => "the list of laws" | k => s!"“{k}”"
      let all := if odd.isEmpty then [s!"made again from the law texts and the facts in it: the answer, the statements and the proofs are the same, and every certificate was accepted"]
        else [s!"made again from the law texts and the facts in it, these parts come out differently: {String.intercalate ", " (odd.map named)}"]
      return ⟨odd.isEmpty && other.isEmpty, notes ++ all, r.lean, good⟩

end Eagle.Query

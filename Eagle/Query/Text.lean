import Eagle.Query.Path

/-! # Results as short text, for agents and terminals -/

namespace Eagle.Query
open Lean

def Json.s (j : Json) (k : String) : String := match j.getObjVal? k with
  | .ok (.str s) => s | .ok (.num n) => toString n | .ok (.bool b) => if b then "yes" else "no" | _ => ""
def Json.a (j : Json) (k : String) : List Json := match j.getObjVal? k with | .ok (.arr a) => a.toList | _ => []
def Json.o (j : Json) (k : String) : Json := j.getObjValD k
def Json.has (j : Json) (k : String) : Bool := match j.getObjVal? k with | .ok .null => false | .ok _ => true | _ => false
def Json.b (j : Json) (k : String) : Bool := match j.getObjVal? k with | .ok (.bool b) => b | _ => false
def strs (l : List Json) : List String := l.map fun | .str s => s | j => j.compress

open Json

/-- How far away a change is. That no smaller change would do is said only where it is proved. -/
def farText (c : Json) : String := if has c "nearest" then s!" ({s c "nearest"})" else if has c "away" then s!" ({s c "away"}; a smaller change may do too)" else ""

def lines (l : List String) : String := String.intercalate "\n" (l.filter (· != ""))
def bullets (pre : String) (l : List String) : List String := l.map (pre ++ ·)

def clauseText (c : Json) : String :=
  let by_ := strs (a c "by")
  let st := match s c "status" with
    | "applies" => "" | "overridden" => s!" [overridden by {String.intercalate ", " by_}]" | "not met" => " [not met]" | "not governing" => (if by_.isEmpty then " [applies, but another one governs]" else s!" [applies, but {String.intercalate ", " by_} governs]") | x => s!" [{x}]"
  let work := if has c "worked" then s!" = {s c "worked"}" else ""
  let when_ := if has c "version" then s!" ({s c "version"})" else ""
  let layer := if has c "layer" then s!"{s c "layer"}: " else ""
  s!"{layer}{s c "pin"} {s (o c "source") "title"}{quoteWords c}{when_}{st}{work}"

partial def condLines (ind : String) (j : Json) : List String :=
  let mark := match s j "is" with | "yes" => "✓" | "no" => "✗" | _ => "?"
  if has j "all" then s!"{ind}{mark} all of:" :: (a j "all").flatMap (condLines (ind ++ "  "))
  else if has j "any" then s!"{ind}{mark} any of:" :: (a j "any").flatMap (condLines (ind ++ "  "))
  else if has j "not" then s!"{ind}{mark} not:" :: condLines (ind ++ "  ") (o j "not")
  else
    let w := (a j "with").map fun x => s!"{s x "phrase"}: {s x "value"}"
    [s!"{ind}{mark} {s j "text"}{if w.isEmpty then "" else s!"  ({String.intercalate "; " w})"}"]

def stepText (full : Bool) (j : Json) : List String :=
  s!"- {s j "say"}  [{s j "name"}]{if has j "element" then s!" ({s j "element"})" else ""}{if has j "taken" then " (taken as given, not worked out)" else ""}" ::
  (if has j "combine" then let c := o j "combine"; [s!"    {s c "governs"} governs: {s c "pin"} {s (o c "source") "title"}{quoteWords c}"] else []) ++
  ((a j "clauses").flatMap fun c => s!"    {clauseText c}" :: (if full && has c "if" then condLines "      " (o c "if") else [])) ++
  ((a j "past").map fun x => s!"    settled by {s x "title"}, {s x "cite"}, {s x "court"} ({s x "result"})") ++
  ((a j "persuasive").map fun x => s!"    not binding: {s x "title"}, {s x "cite"} ({s x "result"}): {s x "why"}") ++
  (if has j "otherwise" then [s!"    no provision applies, so: {s j "otherwise"}"] else []) ++
  (if has j "act" then condLines "    " (o j "act") else []) ++
  (if has j "may" then "    what may be done:" :: condLines "      " (o j "may") else [])

def courtText (c : Json) : List String :=
  let one := fun (x : Json) => s!"{s x "title"}{if has x "cite" then s!", {s x "cite"}" else ""} ({s x "result"}; {String.intercalate "; " ((a x "factors").map fun f => s f "text")})"
  s!"Decided by a court: {s c "question"}. The test comes from {s (o c "source") "title"}{if has (o c "source") "cite" then ", " ++ s (o c "source") "cite" else ""}." ::
  (if has c "atLeast" then s!"  at least {s (o c "atLeast") "text"}, because of" :: bullets "    " ((a (o c "atLeast") "because").map one) else ["  no past case sets a floor here"]) ++
  (if has c "atMost" then s!"  at most {s (o c "atMost") "text"}, because of" :: bullets "    " ((a (o c "atMost") "because").map one) else ["  no past case sets a ceiling here"]) ++
  (if (a c "persuasive").isEmpty then [] else "  other cases on such facts:" :: bullets "    " ((a c "persuasive").map fun x => s!"{s x "title"}, {s x "cite"} ({s x "result"}): {s x "why"}")) ++
  (if (a c "disagree").isEmpty then [] else "  past cases that contradict each other here, so that neither binds:" :: bullets "    " ((a c "disagree").map one))

def needText (n : Json) : List String :=
  s!"- {s n "name"} ({s n "kind"}): {if has n "ask" then s n "ask" else s n "phrase"}" ::
  (if has n "then" then ["    " ++ String.intercalate "; " ((a n "then").map fun e => s!"if {s e "if"}: {s e "say"}")] else [])

/-- `before`: steps that were shown for an earlier answer and are not shown again. -/
def answerText (full : Bool) (j : Json) (before : List String := []) : List String :=
  let if_ := if has j "guessed" then s!", only if these guesses are right: {String.intercalate ", " (strs (a j "guessed"))}" else ""
  let if_ := if_ ++ if has j "as_usual" then s!", as long as nothing unusual is the case (see TAKEN AS USUAL: {String.intercalate ", " (strs (a j "as_usual"))})" else ""
  let head := s!"{(s j "status").toUpper}  {s j "name"}: {s j "say"}{if_}."
  [head] ++
  (if has j "element" then [s!"  {s (o j "element") "title"}{if has (o j "element") "mayBe" then "; what may be done: " ++ s (o j "element") "mayBe" else ""}."] else []) ++
  (if has j "duty" then [s!"  {if has j "element" then "Duty to honor it" else "Duty"}: {s (o j "duty") "verdict"} (applies: {s (o j "duty") "applies"}; {if has (o j "duty") "mustBe" then "must be done: " ++ s (o j "duty") "mustBe" else "must not be done: " ++ s (o j "duty") "mustNotBe"})"] else []) ++
  (if has j "because" then "Because (nothing else is needed):" :: bullets "- " ((a j "because").map (s · "say")) else []) ++
  (if has j "unless" then "It would change if:" :: bullets "- " ((a j "unless").map fun c => s c "if" ++ farText c) else []) ++
  (if has j "split" then "It depends on where the question comes up:" :: ((a j "split").map fun r => s!"- {s r "forum"}: {s r "say"}{if (a r "because").isEmpty then "" else s!" ({String.intercalate "; " (strs (a r "because"))})"}") ++
    [s!"- any other court: {s j "say"}", "  Name the court or the state as `forum` to get the answer there."] else []) ++
  (if has j "courts" then (a j "courts").flatMap courtText else []) ++
  let needs := a j "needs"
  let few := if full then needs else needs.take 5
  (if needs.isEmpty then [] else "Ask next, the most telling first:" :: few.flatMap needText ++
    (if few.length < needs.length then [s!"  then: {String.intercalate ", " ((needs.drop few.length).map (s · "name"))}"] else [])) ++
  -- while much is missing the steps are mostly "open"; they come once they say something
  if !full && needs.length > 3 then ["(Steps are left out while this much is open. Send \"full\": true to see them.)"] else
  let new := (a j "steps").filter fun t => !before.contains (s t "name")
  let old := ((a j "steps").map (s · "name")).filter before.contains
  (if new.isEmpty then [] else "Steps:" :: new.flatMap (stepText full)) ++
  (if old.isEmpty then [] else [s!"Steps that are shown above: {String.intercalate ", " old}"])

def errText (j : Json) : List String :=
  (match j.getObjVal? "error" with | .ok (.arr l) => bullets "error: " (strs l.toList) | .ok (.str e) => ["error: " ++ e] | _ => []) ++
  (if has j "rule" then condLines "  " (o j "rule") else [])

def omitText (j : Json) : List String := if (a j "omits").isEmpty then [] else "Not covered, so say so:" :: bullets "- " (strs (a j "omits"))

/-- What was taken as usual because nobody said anything about it. -/
def usualText (j : Json) : List String := if (a j "usual").isEmpty then [] else
  [s!"TAKEN AS USUAL, because you did not say: {String.intercalate "; " ((a j "usual").map fun f => s!"{s f "name"} = {s f "value"} ({s f "text"})")}. If what the person said or the file shows is different, give the fact and ask again; otherwise the answer stands."]

def askText (full : Bool) (j : Json) : String :=
  if has j "error" then lines (errText j) else
  let answers := ((a j "answers").foldl (init := (([] : List String), ([] : List String))) fun (out, seen) x =>
    let showsSteps := full || (a x "needs").length ≤ 3
    (out ++ [lines (answerText full x seen)], if showsSteps then seen ++ (a x "steps").map (s · "name") else seen)).1
  let answers := answers ++ if has j "if_settled" then (let x := o j "if_settled"
    [s!"IF the person has said or it is settled that {s x "phrase"}: give {s x "name"} = yes as a fact, and do not ask for {String.intercalate ", " (strs (a x "instead_of"))}. Then {String.intercalate "; " (strs (a x "say"))}."]) else []
  let given_ := if (a j "facts").isEmpty && (a j "taken").isEmpty then [] else
    [s!"Facts as read: {String.intercalate "; " (((a j "facts" ++ a j "taken").filter fun f => !(a j "usual").any fun u => s u "name" == s f "name").map fun f => s!"{s f "name"} = {s f "value"}")}. If the person did not say one of these, move it from `facts` to `guesses` and ask again."]
  let given_ := usualText j ++ given_
  let given_ := given_ ++ (a j "lists").map fun l =>
    let ms := strs (a l "members")
    s!"Counted for “{s l "of"}”: {if ms.isEmpty then "nobody" else String.intercalate ", " ms}{if b l "more" then ", and perhaps others" else ", and nobody else. If there may be others, put \"more\" at the end of the list"}."
  let texts := if (a j "current").isEmpty then [] else "Text of the law:" :: bullets "- " ((a j "current").map fun c => s!"{s c "title"}: {s c "text"}")
  let view := (if has j "forum" then [s!"Forum: {s j "forum"}. Only cases that this court must follow bind here."] else []) ++ (if has j "as_of" then [s!"Past cases as of {s j "as_of"}."] else [])
  let given_ := (if b j "quick" then ["Worked out quickly: a range here is right, but the law may narrow it further, and facts may be missing that are not named. Ask without `quick` for that."] else []) ++ given_
  String.intercalate "\n\n" (answers ++ given_ ++ (if view.isEmpty then [] else [lines view]) ++ (if texts.isEmpty then [] else [lines texts]) ++ (if (a j "omits").isEmpty then [] else [lines (omitText j)]))

def exampleText (ind : String) (e : Json) : List String :=
  [s!"{ind}facts: {String.intercalate "; " ((a e "facts").map (s · "say"))}", s!"{ind}then: {String.intercalate "; " ((a e "so").map (s · "say"))}"]

def checkText (j : Json) : String :=
  if has j "error" then lines (errText j) else
  let (bare, fs) := (a j "findings").partition fun f => s f "kind" == "not quoted"
  lines ([s!"{s (o j "law") "title"} ({s (o j "law") "place"})"] ++
    (if fs.isEmpty then ["No gaps, no conflicts, no provision that can never apply."] else [])  ++ ((
      fs.flatMap fun f => s!"{(s f "kind").toUpper}  {s f "where"}: {s f "say"}." :: (if has f "example" then exampleText "    " (o f "example") else [])) ++
    bare.map fun f => s!"NOT QUOTED  {s f "where"}: {s f "say"}.") ++
    ((a j "schedules").map fun c => s!"{if b c "fits" then "PROVED" else "SCHEDULE"}  {s c "name"}: {s c "say"}.") ++
    (a j "claims").flatMap fun c =>
      s!"CLAIM {(s c "status").toUpper}  {s c "id"}: {s c "text"}." :: (if has c "example" then "    here is a situation in which it fails" :: exampleText "    " (o c "example") else []))

def compareText (j : Json) : String :=
  if has j "error" then lines (errText j) else
  lines ((a j "conclusions").flatMap fun r =>
    if has r "was" then [s!"CHANGED   {s r "name"}: {s r "phrase"}; before: {s r "was"}; after: {s r "now"}"] ++
      (if has r "say" then [s!"    {s r "say"}"] else ["more", "less"].filterMap fun k => if s r k == "yes" then
        let e := o r (k ++ "Example"); some s!"    {k}: before, {s e "old"}; after, {s e "new"}; facts: {String.intercalate "; " ((a e "facts").map (s · "say"))}" else none)
    else if b r "same" then [s!"SAME      {s r "name"}: the same in every situation"]
    else if has r "say" then [s!"CHANGED   {s r "name"}: {s r "say"}"]
    else
      let one := fun (w : String) (e : Json) => if e.isNull then [] else [s!"    {w}: before, {s e "old"}; after, {s e "new"}", s!"      facts: {String.intercalate "; " ((a e "facts").map (s · "say"))}"]
      -- a change is only claimed with a situation that shows it
      s!"{if s r "more" == "yes" || s r "less" == "yes" then "CHANGED   " else "NOT SETTLED  "}{s r "name"}: {s r "phrase"}; more: {s r "more"}, less: {s r "less"}" :: one "more" (o r "moreExample") ++ one "less" (o r "lessExample")) ++
    (if has j "gone" then "\nGone: " ++ String.intercalate ", " (strs (a j "gone")) else "") ++
    (if has j "added" then "\nNew: " ++ String.intercalate ", " (strs (a j "added")) else "")

def pathText (j : Json) : String :=
  let of_ := fun (x : Json) => if has x "element" then s!" ({s x "element"})" else ""
  if has j "error" then lines (errText j) else
  let if_ := if has j "guessed" then s!", only if these guesses are right: {String.intercalate ", " (strs (a j "guessed"))}" else ""
  let if_ := if_ ++ if has j "as_usual" then s!", as long as nothing unusual is the case (see TAKEN AS USUAL: {String.intercalate ", " (strs (a j "as_usual"))})" else ""
  lines ([s!"{(s j "verdict").toUpper}  {s j "say"}{if_}."] ++
    usualText j ++
    ((a j "assumed").map fun x => s!"Taken for granted: {s x "say"}. If something does, give it as a fact  [{s x "name"}].") ++
    bullets "Note: " ((a j "outside").map (s · "say" ++ ".")) ++
    ((a j "open").flatMap fun x => s!"OPEN from {s x "on"}: {s x "say"}  [{s x "duty"}]{of_ x}" :: (if (a x "needs").isEmpty then [] else "  Ask next, the most telling first:" :: ((a x "needs").take 5).flatMap fun n => (needText n).map ("  " ++ ·))) ++
    -- a long history: one line for each day
    (if (a j "timeline").length > 12 then (a j "timeline").map fun t =>
      s!"{s t "on"}  {String.intercalate "; " (strs (a t "events"))}: {String.intercalate ", " ((a t "facts").map fun f => s!"{s f "name"} {s f "value"}")}; {String.intercalate ", " ((a t "duties").map fun d => s!"{s d "duty"} {(s d "state").toUpper}")}" else
    (a j "timeline").flatMap (fun t =>
      s!"{s t "on"}  {String.intercalate "; " (strs (a t "events"))}" :: bullets "    " ((a t "facts").map (s · "say")) ++
      (a t "duties").flatMap fun d => s!"    {(s d "state").toUpper}  {s d "duty"}: {s d "say"}{of_ d}" ::
        (a d "line").map fun c => s!"      the line: {s c "if"}{farText c}")) ++
    (a j "breaches").flatMap fun x =>
      [s!"BREACH on {s x "on"}: {s x "say"}{of_ x}"] ++
      (if (a x "caused_by").isEmpty then ["  caused by: not settled, because the facts are impossible or open without some of the events"] else "  caused by" :: (a x "caused_by").map fun e => s!"    {s e "on"} {s e "event"}{if b e "alone_decides" then " (without it, no breach)" else ""}") ++
      (let sets := (a (o x "causes") "sets").map fun S => match S with | .arr l => l.toList | _ => []
       if sets.length ≤ 1 then [] else
        s!"  {sets.length} sets of events were each enough, with nothing in them that was not needed{if b (o x "causes") "every_set" then "" else " (there may be more)"}:" ::
          sets.map (fun S => "    " ++ String.intercalate " + " (S.map fun e => s!"{s e "event"} ({s e "on"})")) ++
          (if (a (o x "causes") "but_for").isEmpty then ["    so there would have been a breach without any one of these events"] else [])) ++
      ("  because" :: bullets "    " (strs (a x "because"))) ++
      (if has x "instead" then s!"  instead: {s (o x "instead") "say"}" ::
        (if has (o x "instead") "check_first" then "  but this only looks at that rule. Broken or open on such a plan, so check first:" :: (a (o x "instead") "check_first").map (fun d => s!"    {s d "say"}  [{s d "duty"}]{of_ d}") else []) else ["  no later day was found on which the last event would surely keep this rule"]) ++
      (if has x "or" then "  or, on that day:" :: (a x "or").map (fun c => s!"    {s c "if"}{farText c}") else [])) ++
  "\n" ++ lines (omitText j)

end Eagle.Query

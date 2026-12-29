import Eagle.Query.Answer

/-! # Programs, facts and certificates as Lean source, for reports that Lean's kernel checks again -/

namespace Eagle.Query
open Eagle.Lang

def lInt (x : Int) : String := if x < 0 then s!"({x})" else toString x
def lList {α} (f : α → String) (l : List α) : String := "[" ++ String.intercalate ", " (l.map f) ++ "]"
def lOpt {α} (f : α → String) : Option α → String | none => "none" | some a => s!"(some {f a})"
def lLin (l : Lin) : String := s!"⟨{lInt l.k}, {lList (fun (c, i) => s!"({lInt c}, {i})") l.ts}⟩"
def lFm : Fm → String
  | .tt => ".tt" | .ff => ".ff"
  | .le l => s!"(.le {lLin l})"
  | .and f g => s!"(.and {lFm f} {lFm g})"
  | .or f g => s!"(.or {lFm f} {lFm g})"
def lStep : Step → String
  | .rule cs d => s!".rule {lList (fun c => s!"⟨{lFm c.cond}, {lOpt lLin c.val}, {c.over}⟩") cs} {lOpt lLin d}"
  | .judge bs => s!".judge {lList (fun b => s!"⟨{lFm b.guard}, {b.lower}, {lLin b.bound}⟩") bs}"
  | .mul a b => s!".mul {lLin a} {lLin b}"
  | .round r q a => s!".round .{match r with | .down => "down" | .up => "up" | .near => "near"} {q} {lLin a}"
  | .min a b => s!".min {lLin a} {lLin b}"
  | .max a b => s!".max {lLin a} {lLin b}"
  | .plusMonths a b => s!".plusMonths {lLin a} {lLin b}"
  | .monthsBetween a b => s!".monthsBetween {lLin a} {lLin b}"
def lIv (v : Iv) : String := s!"⟨{lOpt lInt v.lo}, {lOpt lInt v.hi}⟩"
partial def lCert : Cert → String
  | .farkas ms => s!"(.farkas {ms})"
  | .cut ms d c => s!"(.cut {ms} {d} {lCert c})"
  | .split h l r => s!"(.split {h} {lCert l} {lCert r})"
  | .branch x l r => s!"(.branch {lLin x} {lCert l} {lCert r})"

/-- One checked statement of a report. -/
structure Stmt where
  says : String
  body : String
deriving Inhabited

/-- Text for inside a comment: it neither ends the comment nor begins another. -/
def inComment (s : String) : String := (s.replace "-/" "- /").replace "/-" "/ -"
def oneLine (s : String) : String := inComment (s.replace "\n" " ")

def lProgram (slots : Array Slot) (p : Program) : String :=
  let note := fun i => let s := slots.getD i default; if s.head.name = "" then "" else s!"  -- {i}: {oneLine s.head.pos}"
  let steps := (p.steps.zip (List.range p.steps.length)).map fun (s, k) => s!"  | {p.n + k} => {lStep s}{note (p.n + k)}"
  let _ := steps
  let lines := (p.steps.zip (List.range p.steps.length)).map fun (s, k) =>
    s!"    {if k = 0 then "" else ", "}{lStep s}{note (p.n + k)}"
  let facts := (List.range p.n).map fun i => s!"--   {i}: {oneLine (slots.getD i default).head.pos}"
  "-- Values 0 to " ++ toString (p.n - 1) ++ " are the facts:\n" ++ String.intercalate "\n" facts ++
  s!"\ndef law : Program := ⟨{p.n}, [\n" ++ String.intercalate "\n" lines ++ "\n  ]⟩\n"

def stmtEval (i : Nat) (v : Iv) : String :=
  s!"(s : Env) (fits : InBox s 0 facts) (obeys : law.Valid s) :\n    Iv.Mem (s {i}) {lIv v} :=\n  law.range_of_eval facts {i} _ rfl (by decide +kernel) s fits obeys"

def stmtNever (box : List Iv) (goal : List Fm) (uses : List Nat) (c : Cert) : String :=
  s!"(s : Env) (fits : InBox s 0 {lList lIv box}) (obeys : law.Valid s) :\n    ¬ ∀ f ∈ ({lList lFm goal} : List Fm), f.holds s :=\n  law.refute_sound _ _ {uses} {lCert c} (by decide +kernel) s fits obeys"

def leanFile (slots : Array Slot) (p : Program) (box : List Iv) (head : String) (ss : List Stmt) : String :=
  s!"import Eagle.Core.Cert\nopen Eagle\n\n/-!\n{inComment head}\n-/\n\nset_option maxRecDepth 100000\n\n" ++ lProgram slots p ++
  s!"\n/-- What is known of the facts, in order. -/\ndef facts : List Iv := {lList lIv box}\n\n" ++
  String.join ((ss.zip (List.range ss.length)).map fun (s, k) => s!"/-- {oneLine s.says} -/\ntheorem statement_{k + 1} {s.body}\n\n") ++
  String.join ((List.range ss.length).map fun k => s!"#print axioms statement_{k + 1}\n")

end Eagle.Query

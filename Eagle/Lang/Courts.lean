import Eagle.Core.Courts

/-! # Reading the names of courts -/

namespace Eagle.Lang

/-- The states, how their names are shortened in citations, and the circuit that they are in. -/
def states : List (String × List String × Nat) :=
  [("Alabama", ["ala."], 11), ("Alaska", [], 9), ("Arizona", ["ariz."], 9), ("Arkansas", ["ark."], 8), ("California", ["cal."], 9),
   ("Colorado", ["colo."], 10), ("Connecticut", ["conn."], 2), ("Delaware", ["del."], 3), ("Florida", ["fla."], 11), ("Georgia", ["ga."], 11),
   ("Hawaii", ["haw."], 9), ("Idaho", [], 9), ("Illinois", ["ill."], 7), ("Indiana", ["ind."], 7), ("Iowa", [], 8), ("Kansas", ["kan."], 10),
   ("Kentucky", ["ky."], 6), ("Louisiana", ["la."], 5), ("Maine", ["me."], 1), ("Maryland", ["md."], 4), ("Massachusetts", ["mass."], 1),
   ("Michigan", ["mich."], 6), ("Minnesota", ["minn."], 8), ("Mississippi", ["miss."], 5), ("Missouri", ["mo."], 8), ("Montana", ["mont."], 9),
   ("Nebraska", ["neb."], 8), ("Nevada", ["nev."], 9), ("New Hampshire", ["n.h."], 1), ("New Jersey", ["n.j."], 3), ("New Mexico", ["n.m."], 10),
   ("New York", ["n.y."], 2), ("North Carolina", ["n.c."], 4), ("North Dakota", ["n.d."], 8), ("Ohio", [], 6), ("Oklahoma", ["okla."], 10),
   ("Oregon", ["or."], 9), ("Pennsylvania", ["pa."], 3), ("Puerto Rico", ["p.r."], 1), ("Rhode Island", ["r.i."], 1), ("South Carolina", ["s.c."], 4),
   ("South Dakota", ["s.d."], 8), ("Tennessee", ["tenn."], 6), ("Texas", ["tex."], 5), ("Utah", [], 10), ("Vermont", ["vt."], 2),
   ("West Virginia", ["w. va."], 4), ("Virginia", ["va."], 4), ("Washington", ["wash."], 9), ("Wisconsin", ["wis."], 7), ("Wyoming", ["wyo."], 10)]

def circuitNames : List (List String) :=
  [["first", "1st"], ["second", "2d", "2nd"], ["third", "3d", "3rd"], ["fourth", "4th"], ["fifth", "5th"], ["sixth", "6th"], ["seventh", "7th"],
   ["eighth", "8th"], ["ninth", "9th"], ["tenth", "10th"], ["eleventh", "11th"], ["district of columbia", "d.c."], ["federal", "fed."]]

def titled (s : String) : String := String.intercalate " " ((s.splitOn " ").map fun w => if w == "of" then w else match w.toList with | c :: r => String.ofList (c.toUpper :: r) | [] => w)

def lowered (s : String) : String := s.map Char.toLower
/-- The words of a name, in small letters. A full stop belongs to its word. The courts of Hawaii write it with one of several apostrophes. -/
def wordsOf (s : String) : List String := ((["'", "’", "‘", "ʻ", "`"].foldl (fun l a => l.replace ("hawai" ++ a ++ "i") "hawaii") (lowered s)).map fun c => if c.isAlphanum || c == '.' then c else ' ').splitOn " " |>.filter (· != "")
/-- The words `w` stand in `s`, one after the other. -/
def hasWords (s w : String) : Bool :=
  let w := wordsOf w
  let rec go : List String → Bool
    | [] => w.isEmpty
    | x :: xs => w.isPrefixOf (x :: xs) || go xs
  go (wordsOf s)

def inDC (s : String) : Bool := ["district of columbia", "d.c.", "d.d.c."].any (hasWords s)

/-- The names in `names` that stand in these words, in order, each with the two words before it and after it. At one place the longest
name counts, so West Virginia is not Virginia. -/
def namesIn (names : List (List String × α)) : String → List String → List (String × α × String)
  | _, [] => []
  | before, x :: xs =>
    let here := (names.filter fun (n, _) => !n.isEmpty && n.isPrefixOf (x :: xs)).foldl (init := none) fun (b : Option (List String × α)) n =>
      match b with | some m => if m.1.length < n.1.length then some n else b | none => some n
    (match here with | some (n, a) => [(before, a, String.intercalate " " (((x :: xs).drop n.length).take 2))] | none => []) ++
      -- the words of a name that was found are not looked at again
      namesIn names (((before.splitOn " ").getLastD "") ++ " " ++ x) (xs.drop ((here.map (·.1.length - 1)).getD 0))
termination_by _ l => l.length
decreasing_by simp only [List.length_drop, List.length_cons]; omega

/-- The state that is named, in full or as in a citation: the last one, since a place is named before its state. A county or a city can have the
name of another state. -/
def stateIn (s : String) (short : Bool := true) : Option (String × Nat) :=
  -- S.D.N.Y. is written without a space; N.D. Tex. is not in North Dakota
  let l := lowered s
  let l := if l.startsWith "bankr. " then (l.drop 7).toString else l
  let s := match ["n.d.", "s.d.", "e.d.", "w.d.", "c.d.", "m.d.", "d."].find? fun p => l.startsWith p && !l.startsWith "d.c." && !l.startsWith "d.d.c." with
    | some p => (l.drop p.length).toString
    | none => l
  let ws := wordsOf s
  let found := namesIn (states.map fun (n, _, c) => (wordsOf n, (n, c))) "" ws
  let then_ := fun (x : String × (String × Nat) × String) (w : String) => (x.2.2.splitOn " ").head? == some w && x.2.2 != w ++ " of"
  let place := fun (x : String × (String × Nat) × String) => then_ x "county" || then_ x "city" || x.1 == "county of" || (x.2.1.1 == "Washington" && inDC s)
  let abbr := namesIn ((states.flatMap fun (n, ab, c) => ab.map fun a => (wordsOf a, (n, c))) ++ [(["w.va."], ("West Virginia", 4))]) "" ws
  if let some x := (found.filter (!place ·)).getLast? then some x.2.1 else
  if inDC s then none else
  if let some x := (if short then abbr.getLast? else none) then some x.2.1 else
  -- these do lie in the state of the same name
  (found.find? fun x => (then_ x "city" && ["New York", "Oklahoma", "Iowa", "Texas"].contains x.2.1.1) || x.2.1.1 == "New York").map (·.2.1)

/-- A federal court of appeals. The trial courts of some states sit in circuits too, and so does the court of appeal of Louisiana. -/
def circuitIn (s : String) : Option Nat :=
  let l := lowered s
  let ca := if l.startsWith "ca" then (l.drop 2).toString.toNat? else none
  match ca with
  | some n => if 1 ≤ n && n ≤ 11 then some n else none
  | none =>
    if l == "cadc" then some 12 else if l == "cafc" then some 13 else
    if !(hasWords s "circuit" || hasWords s "cir.") || hasWords s "bankruptcy appellate panel" then none else
    let n := (circuitNames.findIdx? fun ns => ns.any (hasWords s)).map (· + 1)
    if ["united states", "u.s.", "federal", "fed."].any (hasWords s) then n else
    match stateIn s with
    | some (_, c) => if hasWords s "court" || hasWords s "ct." || n != some c then none else n
    | none => if hasWords s "judicial circuit" || (hasWords s "circuit court" && !hasWords s "circuit court of appeals") then none else n

def Court.name : Court → String
  | .supreme => "the Supreme Court of the United States"
  | .circuit n => s!"the {titled ((circuitNames.getD (n - 1) []).headD "")} Circuit"
  | .district n s => s!"a federal district court in {s} ({titled ((circuitNames.getD (n - 1) []).headD "")} Circuit)"
  | .high s => s!"the highest court of {s}"
  | .appeal s => s!"a court of appeal of {s}"
  | .trial s => s!"a trial court of {s}"
  | .other n => n

/-- The court that a name stands for. In New York the Supreme Court is a trial court and the Court of Appeals the highest one. -/
def readCourt (s : String) : Court :=
  let has := hasWords s
  if has "scotus" || has "supreme court of the united states" || has "united states supreme court" || has "u.s. supreme court" then .supreme else
  match circuitIn s with
  | some n => .circuit n
  | none =>
    match stateIn s with
    | none =>
      if !inDC s then .other s
      else if has "d.d.c." || ["united states district court", "u.s. district court", "bankruptcy court"].any has then .district 12 "the District of Columbia"
      else if has "court of appeals" then .high "the District of Columbia"
      else if has "superior court" then .trial "the District of Columbia"
      else .other s
    | some (st, n) =>
      -- N.D. Cal., S.D.N.Y., D. Mass. A bankruptcy court is a part of the district court
      if ["united states district court", "u.s. district court", "bankruptcy court", "bankr.", "federal"].any has || ["n.d.", "s.d.", "e.d.", "w.d.", "c.d.", "m.d.", "d."].any (fun p => (lowered s).startsWith p) then .district n st
      else if ["appellate division", "appellate court", "appellate term", "appeals court", "special appeals", "commonwealth court"].any has || (st == "Pennsylvania" && has "superior court") then .appeal st
      else if has "supreme court of appeals" || ((st == "New York" || st == "Maryland") && has "court of appeals") then .high st
      -- in Texas and Oklahoma nobody stands above this court in criminal cases; elsewhere the supreme court does
      else if has "criminal appeals" then (if st == "Texas" || st == "Oklahoma" then .high st else .appeal st)
      else if has "court of appeal" || has "court of appeals" || has "court of civil appeals" || has "district court of appeal" then .appeal st
      else if has "supreme court" then (if st == "New York" then .trial st else .high st)
      else if has "supreme judicial court" then .high st
      else if has "court" then .trial st
      else .other s

/-- Whose law it is, by the place that the law names. -/
def whoseLaw (place : String) : Whose := match stateIn place false with
  | some (s, _) => .state s
  | none => if inDC place then .state "the District of Columbia" else .federal

/-- Where a question comes up: a court, or a state. In a state, a question of its own law goes to its courts, and one of federal
law to the federal court there. -/
def readForum (q : Whose) (s : String) : Option Court := match readCourt s with
  | .other _ => match stateIn s with
    | some (st, n) => some (if q == .federal then .district n st else .trial st)
    | none => if inDC s then some (if q == .federal then .district 12 "the District of Columbia" else .trial "the District of Columbia") else none
  | c => some c

/-- An opinion that its court did not publish as precedent. In the Fifth Circuit those from before 1996 do bind (5th Cir. R. 47.5.3). -/
def unpublished (cite : String) (r : Ruling) : Bool :=
  (["unpublished", "not for publication", "f. app'x", "fed. appx.", "f. app’x", "summary order", "nonprecedential"].any fun w => ((lowered cite).splitOn w).length > 1) &&
    !(r.court == .circuit 5 && decide (r.day < 9496))

end Eagle.Lang

import Eagle.Lang.Elab

/-! # Values and conditions in plain words, and facts read from what people type -/

namespace Eagle.Query
open Eagle.Lang

/-- With ordinary spaces. (Not with `String.map`: the two kinds of space differ in length, and it would move the rest of the text each time.) -/
def plain (s : String) : String := String.ofList (s.toList.map fun c => if c == nbsp then ' ' else c)

def plural (n : Nat) (one many : String) : String := s!"{String.ofList (digits n)} {if n = 1 then one else many}"

/-- A clause may leave out the official words, with an empty quote. Then no reply may look as if it quoted them. -/
def noWords (q : String) : Bool := q.toList.all fun c => isSpace c || c == nbsp

def showMoney (x : Int) : String := (if x < 0 then "-" else "") ++ String.ofList ((Tok.money x.natAbs).chars .code)

def showDate (x : Int) : String :=
  let (y, m, d) := civil x
  s!"{monthNames.getD (m.toNat - 1) ""} {d}, {y}"

def isoDate (x : Int) : String :=
  let (y, m, d) := civil x
  String.ofList ((Tok.date y.toNat m.toNat d.toNat).chars .code)

/-- `big` big units and `small` small ones. -/
def twoUnits (x per : Nat) (b bs s ss : String) : String :=
  if x % per = 0 then plural (x / per) b bs
  else if x < per then plural x s ss
  else plural (x / per) b bs ++ " " ++ plural (x % per) s ss

def showUnit (u : Unit_) (x : Int) : String :=
  let n := x.natAbs
  let sign := if x < 0 then "minus " else ""
  sign ++ match u with
  | .count => String.ofList (digits n)
  | .days => plural n "day" "days"
  | .weeks => twoUnits n 7 "week" "weeks" "day" "days"
  | .months => plural n "month" "months" ++ (if n ≥ 24 then s!" ({twoUnits n 12 "year" "years" "month" "months"})" else "")
  | .years => twoUnits n 12 "year" "years" "month" "months"
  | .minutes => plural n "minute" "minutes"
  | .hours => twoUnits n 60 "hour" "hours" "minute" "minutes"
  | .percent => String.ofList (digits (n / 100)) ++ (if n % 100 = 0 then "" else "." ++ String.ofList (pad2 (n % 100))) ++ " percent"

def showVal : Ty → Int → String
  | .yesno, x => if x ≥ 1 then "yes" else "no"
  | .choice os, x => os.getD x.toNat "?"
  | .money, x => showMoney x
  | .date, x => showDate x
  | .unit u, x => showUnit u x

def Head.no (h : Head) : String := h.neg.getD s!"it is not the case that {h.pos}"

def cap (s : String) : String := match s.toList with | c :: cs => String.ofList (c.toUpper :: cs) | [] => s

/-- "severance pay owed is $1,200", "the employee is not …" -/
def sayVal (s : Slot) (x : Int) : String := match s.ty with
  | .yesno => if x ≥ 1 then s.head.pos else Head.no s.head
  | .date => s!"{s.head.pos} is {showVal s.ty x}"
  | _ => s!"{s.head.pos} is {showVal s.ty x}"

def showIv (ty : Ty) (v : Iv) : String := match v.lo, v.hi with
  | some a, some b =>
    if a = b then showVal ty a else match ty with
      | .yesno => "yes or no"
      | .choice os => String.intercalate " or " (os.drop a.toNat |>.take (b - a + 1).toNat)
      | _ => s!"between {showVal ty a} and {showVal ty b}"
  | some a, none => if a = 0 && (ty matches .unit _ | .money) then "any amount" else match ty with
      | .date => s!"{showVal ty a} or later" | _ => s!"at least {showVal ty a}"
  | none, some b => match ty with | .date => s!"{showVal ty b} or earlier" | _ => s!"at most {showVal ty b}"
  | none, none => "not known"

def sayIv (s : Slot) (v : Iv) : String := match s.ty, v.isPoint with
  | _, some x => sayVal s x
  | .yesno, _ => s!"it is open whether {s.head.pos}"
  | .date, _ => match v.lo, v.hi with
    | some a, none => s!"{s.head.pos} is {showVal .date a} or later"
    | none, some b => s!"{s.head.pos} is {showVal .date b} or earlier"
    | _, _ => s!"{s.head.pos} is {showIv s.ty v}"
  | _, _ => s!"{s.head.pos} is {showIv s.ty v}"

/-! ## Conditions in words -/

def tokensOut (ts : List Tok) : String := plain (write .prose (ts.map .t))

def condText (names : Names) (c : Cond) : String := tokensOut (c.write .prose names [] none)
def numText (names : Names) (a : Num) : String := tokensOut (a.write .prose names)

def Num.names : Num → List String
  | .name x => [x]
  | .lit .. | .cash _ | .date .. => []
  | .bin _ a b | .lesser a b | .greater a b | .months a b => Num.names a ++ Num.names b
  | .frac _ _ a | .pct _ a | .round _ a | .count _ a => Num.names a

def Cond.names : Cond → List String
  | .name x | .opt x _ _ | .breach x => [x]
  | .cmp _ a b => Num.names a ++ Num.names b
  | .not a => Cond.names a
  | .and a b | .or a b => Cond.names a ++ Cond.names b

/-- A calculation with the values filled in. -/
def filled (val : String → String) : Num → String
  | .lit u n => match u with | .count => String.ofList (digits n) | _ => showUnit u (n * u.dim.2)
  | .cash c => showMoney c
  | .date y m d => showDate (dayNumber y m d)
  | .name x => val x
  | .bin o a b => s!"({filled val a} {match o with | .add => "+" | .sub => "−" | .mul => "×"} {filled val b})"
  | .frac p q a => s!"{p}/{q} of {filled val a}"
  | .pct p a => s!"{p}% of {filled val a}"
  | .lesser a b => s!"the lesser of {filled val a} and {filled val b}"
  | .greater a b => s!"the greater of {filled val a} and {filled val b}"
  | .round .down a => s!"{filled val a}, rounded down"
  | .round .up a => s!"{filled val a}, rounded up"
  | .round .near a => s!"{filled val a}, rounded off"
  | .months a b => s!"the completed months from {filled val a} to {filled val b}"
  | .count u a => s!"{match unitWord u 2 with | [.w s] => s | _ => "units"} in {filled val a}"

/-! ## Facts as people type them -/

def lower (s : String) : String := s.map Char.toLower

/-- `12.5` as a fraction. -/
def decimal? (s : String) : Option (Int × Nat) := do
  -- `67/3`
  if let [a, b] := s.splitOn "/" then
    let (neg, a) := if a.startsWith "-" then (true, (a.drop 1).toString) else (false, a)
    let n ← natOf? a.toList; let d ← natOf? b.toList
    if d = 0 then none else return (if neg then -(n : Int) else n, d)
  let cs := s.toList
  let (neg, cs) := match cs with | '-' :: r => (true, r) | r => (false, r)
  let (a, b) ← match splitOn '.' cs with
    | [a] => some (a, [])
    | [a, b] => some (a, b)
    | _ => none
  if b.contains ',' || !(b.all isDigit) then none else
  let whole ← if a.isEmpty && !b.isEmpty then some 0 else natOf? a
  let n := b.foldl (fun n c => n * 10 + (c.toNat - '0'.toNat)) whole
  some (if neg then -(n : Int) else n, 10 ^ b.length)

/-- `n / d` of something that is counted in steps of `1 / per`. A length of time that was cut off, such as `23.67` hours, is taken as the one
step it can stand for: 23 hours and 40 minutes. Money and shares are not touched, except for what a computer leaves behind the twelfth digit. -/
def scaled (n : Int) (d per : Nat) (time : Bool := false) (money : Bool := false) : Except String Int :=
  if (n * per) % d = 0 then .ok (n * per / d) else
  let near := (2 * n * per + d) / (2 * d)
  if 1000000 * (n * per - near * d).natAbs ≤ d then .ok near else
  -- the digits stand for everything from half a digit below to half a digit above
  let top := ((2 * n + 1) * per) / (2 * d)
  let bottom := (2 * n - 1) * per
  if time && d % 10 = 0 && top * (2 * d) > bottom && (top - 1) * (2 * d) ≤ bottom then .ok top else
  .error (if time then "only whole minutes, days or months can be given here; write it out, such as 114 hours 50 minutes or 6 weeks 5 days, or give a range such as 46 days..47 days"
    else if money then "money goes to the cent; round it" else "only whole numbers, or hundredths of a percent, can be given here; round it (in a table: round(x, 0), floor(x) or ceil(x)), or give a range such as 16.66%..16.67%")

def monthNo? (s : String) : Option Nat :=
  let s := lower s
  (monthNames.findIdx? fun m => lower m == s || (s.length ≥ 3 && (lower m).startsWith s)).map (· + 1)

def mkDate (y m d : Nat) : Except String Int :=
  if 1 ≤ m ∧ m ≤ 12 ∧ 1 ≤ d ∧ (d : Int) ≤ daysInMonth y m then .ok (dayNumber y m d) else .error s!"{y}-{m}-{d} is not a day of the calendar"

def readDate (s : String) : Except String Int :=
  let ws := (s.toList.map fun c => if c == ',' || c == nbsp then ' ' else c) |> String.ofList |>.splitOn " " |>.filter (· != "")
  let num := fun (s : String) => if s.toList.contains ',' then none else natOf? s.toList
  -- a year has four digits: `24` could be a day or a year of another century
  let year := fun (s : String) => if s.length == 4 then num s else none
  match ws with
  | [a] => match a.splitOn "-" with
    | [y, m, d] => match year y, num m, num d with
      | some y, some m, some d => mkDate y m d
      | _, _, _ => .error "write a date as 2024-03-31"
    | _ => .error "write a date as 2024-03-31"
  | [a, b, c] => match monthNo? a, num b, year c with
    | some m, some d, some y => mkDate y m d
    | _, _, _ => match num a, monthNo? b, year c with
      | some d, some m, some y => mkDate y m d
      | _, _, _ => .error "write a date as 2024-03-31"
  | _ => .error "write a date as 2024-03-31"

/-- Which of the options somebody means: the same words, with or without an article, or words that stand in one option only. An option
that says no to something is only taken when its “not” is there too: “exempt” does not mean “not exempt”. -/
def pickOption (os : List String) (s : String) : Option Nat :=
  -- the kinds that an option lists: “software, hardware or another field”; nothing is taken from a list that says what is not meant
  let parts := fun (o : String) => (((o.splitOn ", ").flatMap (·.splitOn " or ")).map fun p => (p.trimAscii.toString)).filter (· != "")
  let listed := fun (o : String) =>
    let ps := parts o
    let no := fun (p : String) => (p.splitOn " ").any fun w => ["not", "no", "never", "without", "neither", "nor", "nobody", "except", "but", "than"].contains (lower w)
    let catchAll := fun (p : String) => (lower p).startsWith "another " || (lower p).startsWith "other "
    if ps.length < 2 || ps.any (fun p => no p && !catchAll p) then [] else ps.filter fun p => !catchAll p
  let ws := fun (t : String) => ((String.ofList ((lower t).toList.map fun c => if c.isAlphanum || c == '\'' then c else ' ')).splitOn " ").filter (· != "")
  let core := fun (t : String) => (ws t).filter fun w => !["a", "an", "the"].contains w
  let nos := fun (t : String) => (ws t).filter fun w => ["not", "no", "never", "without", "neither", "nobody", "except", "other", "else"].contains w
  (os.findIdx? fun o => lower o == lower s).or <| (os.findIdx? fun o => core o == core s && !(core s).isEmpty).or <|
    match (os.zipIdx.filter fun (o, _) => !(core s).isEmpty && (core s).all (core o).contains && nos o == nos s) with
    | [(_, i)] => some i
    | _ => match os.zipIdx.filter fun (o, _) => !(core s).isEmpty && (listed o).any fun p => core p == core s with
      | [(_, i)] => some i
      | _ => none

/-- A single value of the given kind. -/
def readVal (ty : Ty) (s : String) : Except String Int := do
  let s := s.trimAscii.toString
  -- a word that was put in quotation marks once more
  let s := match ty with | .yesno => ((s.dropWhile fun c => c == '\'' || c == '"').dropEndWhile fun c => c == '\'' || c == '"').toString | _ => s
  match ty with
  | .yesno =>
    if ["yes", "true", "y"].contains (lower s) then .ok 1 else if ["no", "false", "n"].contains (lower s) then .ok 0
    else .error "say yes or no"
  | .choice os => match pickOption os s with
    | some i => .ok i
    | none => .error ("say one of: " ++ String.intercalate ", " os)
  | .date => readDate s
  | .money => match decimal? (if s.startsWith "-$" then "-" ++ (s.drop 2).toString else if s.startsWith "$" then (s.drop 1).toString else s) with
    | some (n, d) => scaled n d 100 (money := true)
    | none => .error "write money as 1200 or $1,200.50"
  | .unit u =>
    let ws := (s.splitOn " ").filter (· != "")
    let rec go : List String → Except String Int
      | [] => .ok 0
      | n :: w :: r => do
        match decimal? n, unit? (lower w) with
        | some (k, d), some v =>
          if v.dim.1 ≠ u.dim.1 then .error s!"`{w}` does not fit; this fact is in {match unitWord u 2 with | [.w s] => s | _ => "whole numbers"}"
          else return (← scaled k d v.dim.2 (v != .percent && v != .count)) + (← go r)
        | _, _ => .error s!"cannot read `{n} {w}`"
      | [n] => match decimal? (n.replace "%" "") with
        | some (k, d) => scaled k d u.dim.2 (u != .percent && u != .count)
        | none => .error s!"cannot read `{n}` as a number"
    if ws.isEmpty then .error "nothing was given" else go ws

/-- A value, or a range such as `>= 5 years`, `3 to 5 years` or `under 50`. -/
def readIv (ty : Ty) (s : String) : Except String Iv := do
  -- options have no order, and one of them may begin with “more than”
  if ty matches .choice _ then return .point (← readVal ty s)
  let s := s.trimAscii.toString
  let after := fun (p : String) => (s.drop p.length).trimAscii.toString
  for (p, f) in ([(">=", fun x => (⟨some x, none⟩ : Iv)), ("<=", fun x => ⟨none, some x⟩), (">", fun x => ⟨some (x + 1), none⟩), ("<", fun x => ⟨none, some (x - 1)⟩),
      ("at least ", fun x => ⟨some x, none⟩), ("at most ", fun x => ⟨none, some x⟩), ("over ", fun x => ⟨some (x + 1), none⟩),
      ("more than ", fun x => ⟨some (x + 1), none⟩), ("under ", fun x => ⟨none, some (x - 1)⟩), ("less than ", fun x => ⟨none, some (x - 1)⟩)] : List (String × (Int → Iv))) do
    if (lower s).startsWith p then return (f (← readVal ty (after p)))
  match s.splitOn ".." with
  | [a, b] => return ⟨some (← readVal ty a), some (← readVal ty b)⟩
  | _ => return .point (← readVal ty s)

end Eagle.Query

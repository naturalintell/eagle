import Eagle.Query.Text
import Std.Data.HashMap
import Std.Data.HashSet

/-!
# A whole table at once

One case for each row, or for each group of rows. A formula over the columns gives each fact, and the law is worked out for every case
as `ask` would do it. Reading a table is not proved; what the law says about the facts read from it is.
-/

namespace Eagle.Query
open Eagle.Lang Eagle.Solve Lean Json

/-! ## Cells -/

inductive Cell where
  | num (q : Rat) | date (d : Int) | time (m : Int)
  /-- a day with a time of day, in minutes since day 0 -/
  | stamp (m : Int)
  /-- the time between two of these, in minutes. It is no plain number: whether hours or days are meant has to be said. -/
  | span (m : Int)
  | text (s : String) | blank
deriving Inhabited, BEq

def clock (m : Int) : String := s!"{m / 60}:{if m % 60 < 10 then "0" else ""}{m % 60}"

def Cell.show : Cell → String
  | .num q => if q.den = 1 then toString q.num else s!"{q.num}/{q.den}"
  | .date d => isoDate d
  | .time m => clock m
  | .stamp m => s!"{isoDate (m / 1440)} {if m % 1440 < 600 then "0" else ""}{clock (m % 1440)}"
  | .span m =>
    let n := m.natAbs
    let part := fun (k : Nat) (w : String) => if k = 0 then [] else [s!"{k} {w}{if k = 1 then "" else "s"}"]
    (if m < 0 then "minus " else "") ++ (if n = 0 then "0 hours" else String.intercalate " " (part (n / 60) "hour" ++ part (n % 60) "minute"))
  | .text s => s
  | .blank => ""

def usDate? (s : String) : Option Int := match s.splitOn "/" with
  | [m, d, y] => do
    let y ← natOf? y.toList
    (mkDate (if y < 100 then 2000 + y else y) (← natOf? m.toList) (← natOf? d.toList)).toOption
  | _ => none

/-- `7:05`, `19:30`, `7:05 pm`, `7 pm` as minutes after midnight. -/
def time? (s : String) : Option Int := do
  let s := (lower s).replace "." ""
  let (s, half) := if s.endsWith "am" then ((s.dropEnd 2).trimAscii.toString, some 0) else if s.endsWith "pm" then ((s.dropEnd 2).trimAscii.toString, some 12) else (s, none)
  let (h, m) ← match s.splitOn ":" with
    | [h, m] => some (← natOf? h.toList, ← natOf? m.toList)
    -- seconds are left out
    | [h, m, x] => match x.splitOn "." with
      | n :: _ => match natOf? n.toList with | some n => if n < 60 then some (← natOf? h.toList, ← natOf? m.toList) else none | none => none
      | [] => none
    | [h] => if half.isSome then some (← natOf? h.toList, 0) else none
    | _ => none
  if m > 59 || h > 24 then none else
  return ((match half with | some k => (if h = 12 then 0 else h) + k | none => h) * 60 + m : Nat)

/-- `2026-09-01 10:00`, `2026-09-01T10:00:00`, `9/1/2026 10:00 am`: a day with a time of day. -/
def stamp? (s : String) : Option Int :=
  let cs := s.toList
  let near := (none :: cs.map some).zip (cs.zip ((cs.drop 1).map some ++ [none]))
  let s := String.ofList (near.filterMap fun (a, c, b) => if c == 'T' && a.any isDigit && b.any isDigit then some ' ' else if c == 'Z' && a.any isDigit && b.isNone then none else some c)
  let ws := (s.splitOn " ").filter (· != "")
  (List.range ws.length).findSome? fun k => if k = 0 then none else do
    let day := String.intercalate " " (ws.take k)
    let day := if day.endsWith "," then (day.dropEnd 1).toString else day
    let d ← match readDate day with | .ok d => some d | .error _ => usDate? day
    let t ← time? (String.intercalate " " (ws.drop k))
    return d * 1440 + t

def readCell (s : String) : Cell :=
  let s := s.trimAscii.toString
  if s = "" || s = "-" || s = "–" || s = "—" || lower s = "n/a" then .blank else
  let bare := if s.startsWith "$" then (s.drop 1).toString else if s.startsWith "-$" then "-" ++ (s.drop 2).toString else if s.endsWith "%" then (s.dropEnd 1).trimAscii.toString else s
  match decimal? bare with
  | some (n, d) => .num (mkRat n d)
  | none => match readDate s with
    | .ok d => .date d
    | .error _ => match usDate? s with
      | some d => .date d
      | none => match time? s with | some m => .time m | none => match stamp? s with | some m => .stamp m | none => .text s

/-- The cells of one line; a cell in quotation marks may hold the separator. -/
def splitLine (sep : Char) (l : String) : List String := Id.run do
  let mut out : List String := []
  let mut cur : List Char := []
  let mut inside := false
  for c in l.toList do
    if c == '"' then inside := !inside
    else if c == sep && !inside then out := String.ofList cur.reverse :: out; cur := []
    else cur := c :: cur
  return (String.ofList cur.reverse :: out).reverse.map fun s => s.trimAscii.toString

structure Sheet where
  heads : List String
  rows : List (List Cell)
  /-- of two columns with one name, take the last. A fact of the whole case stands before the columns of its rows; a sum means the rows. -/
  inRows : Bool := false
  /-- other tables that formulas may look into, each with its name, its columns and its rows -/
  others : List (String × List String × List (List Cell)) := []

def readSheet (t : String) : Except String Sheet := do
  let ls := ((t.splitOn "\n").map fun l => l.trimAscii.toString).filter fun l => l != "" && !(l.toList.all fun c => c == '|' || c == '-' || c == ':' || c == ' ')
  let h :: rs := ls | throw "the table is empty"
  let sep := ([',', ';', '\t', '|'].map fun c => ((splitLine c h).length, c)).foldl (fun a b => if b.1 > a.1 then b else a) (1, ',') |>.2
  -- a table in Markdown has bars at both ends
  let cut := fun (l : String) => let l := if sep == '|' then ((if l.startsWith "|" then (l.drop 1).toString else l) |> fun l => if l.endsWith "|" then (l.dropEnd 1).toString else l) else l
    splitLine sep l
  let heads := cut h
  for (r, i) in rs.zipIdx do
    if (cut r).length > heads.length then throw s!"line {i + 2} has {(cut r).length} cells and the first line has {heads.length}: {r}"
  return { heads, rows := rs.map fun r => (cut r).map readCell }

/-! ## Formulas -/

inductive Fx where
  | lit (c : Cell)
  /-- a column by its name; in single quotes it may also be a text that stands for itself -/
  | col (name : String) (text : Bool := false)
  | bin (op : String) (a b : Fx)
  | not (a : Fx)
  | call (f : String) (args : List Fx) (cond : Option Fx)
  /-- a column whose place is known -/
  | at (i : Nat) (name : String)
  /-- over all rows of a table: this one (no name) or another. Columns are those of its rows; `own` is worked out for the row or the case that asks. -/
  | over (table f : String) (args : List Fx) (cond : Option Fx)
  | own (a : Fx)
  /-- the same with the rows at hand, sorted by what has to be equal: the columns, the rows, the rows by key, what the row that asks gives as its key -/
  | joined (table : String) (heads : List String) (rows : List (List Cell)) (byKey : Std.HashMap String (List (List Cell))) (keys : List Fx) (f : String) (args : List Fx) (cond : Option Fx)
deriving Inhabited

inductive FTok where | num (s : String) | word (s : String) | quoted (s : String) (text : Bool) | op (s : String)
deriving BEq, Inhabited

/-- The rest of a number of dollars that is written with commas: `$124,000`. -/
partial def thousands : List Char → List Char × List Char
  | ',' :: a :: b :: c :: r => if [a, b, c].all isDigit && !(r.head?.any isDigit) then let (w, r) := thousands r; (a :: b :: c :: w, r) else ([], ',' :: a :: b :: c :: r)
  | r => ([], r)

partial def fxToks : List Char → Except String (List FTok)
  | [] => .ok []
  | c :: r =>
    if isSpace c then fxToks r
    else if c == '"' || c == '\'' || c == '[' then
      let e := if c == '[' then ']' else c
      let w := r.takeWhile (· != e)
      if w.length = r.length then .error s!"a {c} that is not closed" else do return .quoted (String.ofList w) (c == '\'') :: (← fxToks (r.drop (w.length + 1)))
    else if isDigit c || c == '$' then
      let w := (c :: r).takeWhile fun c => isDigit c || c == '.' || c == '$' || c == ':'
      -- a date
      let more := r.drop (w.length - 1)
      let (big, more) := if c == '$' then thousands more else ([], more)
      let w := w ++ big
      match more with
      | '-' :: a :: b :: '-' :: d :: e :: rest => if w.length = 4 && [a, b, d, e].all isDigit then do return .num (String.ofList (w ++ ['-', a, b, '-', d, e])) :: (← fxToks rest) else do return .num (String.ofList w) :: (← fxToks more)
      -- `25%`, and `1% of shares`
      | _ => match more.dropWhile (· == ' ') with
        | '%' :: rest =>
          let rest' := rest.dropWhile (· == ' ')
          let rest' := if rest'.take 3 == ['o', 'f', ' '] then '*' :: rest'.drop 3 else rest'
          do return [.op "(", .num (String.ofList w), .op "/", .num "100", .op ")"] ++ (← fxToks rest')
        | _ => do return .num (String.ofList w) :: (← fxToks more)
    else if c.isAlpha || c == '_' then
      -- `this.date` is the date of the row that asks, `before.balance` the balance of the case before, `rates.pay` a column of the table `rates`
      let w := (c :: r).takeWhile fun c => c.isAlphanum || c == '_'
      let after := r.drop (w.length - 1)
      match after with
      | '.' :: '"' :: more =>
        let q := more.takeWhile (· != '"')
        do return .quoted (String.ofList (w ++ '.' :: q)) false :: (← fxToks (more.drop (q.length + 1)))
      | '.' :: d :: more =>
        let w := if d.isAlpha || d == '_' then w ++ '.' :: (d :: more).takeWhile fun c => c.isAlphanum || c == '_' else w
        do return .word (String.ofList w) :: (← fxToks (r.drop (w.length - 1)))
      | _ => do return .word (String.ofList w) :: (← fxToks after)
    else match c, r with
      | '<', '=' :: r | '≤', r => do return .op "<=" :: (← fxToks r)
      | '>', '=' :: r | '≥', r => do return .op ">=" :: (← fxToks r)
      | '!', '=' :: r | '≠', r => do return .op "!=" :: (← fxToks r)
      | '=', '=' :: r => do return .op "=" :: (← fxToks r)
      | '−', r => do return .op "-" :: (← fxToks r)
      | '×', r => do return .op "*" :: (← fxToks r)
      | '*', '*' :: r => do return .op "^" :: (← fxToks r)
      | _, _ => if ['+', '-', '*', '/', '(', ')', ',', '<', '>', '=', '^'].contains c then do return .op (String.singleton c) :: (← fxToks r) else .error (if c == '%' then "write 0.1 for 10%" else s!"what is {c}?")

def functions : List String := ["sum", "count", "min", "max", "first", "last", "weekday", "week", "month", "year", "blank", "when", "abs", "days", "round", "floor", "ceil", "months", "periods", "within", "distinct", "date", "hours", "minutes", "time", "contains", "oneof", "total", "number", "business", "workdays", "add_workdays", "weeks", "years", "dollars", "longest_gap"]

/-- How a function is written, for the message to somebody who wrote it otherwise. -/
def usage? : String → Option String
  | "within" => some "within(amount, date, 90)" | "months" => some "months(from, to)" | "days" => some "to - from" | "hours" => some "hours(to - from)"
  | "years" => some "date + 2 years, or floor(months(from, to) / 12)" | "weeks" => some "date + 3 weeks, or (to - from) / 7"
  | "workdays" => some "workdays(first, last)" | "add_workdays" => some "add_workdays(date, 10)" | "business" => some "business(date)"
  | "when" => some "when(condition, then, otherwise)" | "contains" => some "contains(remark, 'gift')" | "oneof" => some "oneof(kind, 'a', 'b')"
  | "date" => some "date('2027-01-31')" | "round" => some "round(x, 2)" | "weekday" => some "weekday(date)" | "month" => some "month(date)" | "year" => some "year(date)"
  | "sum" | "total" => some "sum(amount if condition)" | "count" => some "count(1 if condition)" | _ => none

/-- The function that makes a number into a length of time, for the words of a unit. -/
def unitName? : String → Option String
  | "minute" | "minutes" => some "minutes" | "hour" | "hours" => some "hours" | "day" | "days" => some "days"
  | "week" | "weeks" => some "weeks" | "month" | "months" => some "months" | "year" | "years" => some "years" | _ => none

/-- Functions that look at several rows; an `if` in them says which rows count. -/
def gathers : List String := ["sum", "count", "distinct", "first", "last", "total", "number"]

mutual
partial def fxOr (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxAnd t
  match t with | .word "or" :: r => do let (b, r) ← fxOr r; return (.bin "or" a b, r) | _ => return (a, t)
/-- What follows `x if`: a condition, and perhaps `else y`. -/
partial def fxIf (a : Fx) (t : List FTok) : Except String (Fx × List FTok) := do
  let (c, t) ← fxOr t
  match t with
  | .word "else" :: r => do let (b, r) ← fxWhole r; return (.call "when" [c, a, b] none, r)
  | _ => return (.call "when?" [c, a] none, t)
partial def fxWhole (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxOr t
  match t with | .word "if" :: r => fxIf a r | _ => return (a, t)
partial def fxAnd (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxNot t
  match t with | .word "and" :: r => do let (b, r) ← fxAnd r; return (.bin "and" a b, r) | _ => return (a, t)
partial def fxNot (t : List FTok) : Except String (Fx × List FTok) := match t with
  | .word "not" :: r => do let (a, r) ← fxNot r; return (.not a, r)
  | _ => fxCmp t
partial def fxCmp (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxSum t
  match t with
  | .op o :: r => if ["<", "<=", ">", ">=", "=", "!="].contains o then do let (b, r) ← fxSum r; return (.bin o a b, r) else return (a, t)
  -- the words that a law file has for days
  | .word "after" :: r => do let (b, r) ← fxSum r; return (.bin ">" a b, r)
  | .word "before" :: r => do let (b, r) ← fxSum r; return (.bin "<" a b, r)
  | .word "on_or_after" :: r => do let (b, r) ← fxSum r; return (.bin ">=" a b, r)
  | .word "on_or_before" :: r => do let (b, r) ← fxSum r; return (.bin "<=" a b, r)
  -- `kind in ('a', 'b')`
  | .word "in" :: .op "(" :: r => do let (bs, r) ← fxList r; return (.call "oneof" (a :: bs) none, r)
  | .word "not" :: .word "in" :: .op "(" :: r => do let (bs, r) ← fxList r; return (.not (.call "oneof" (a :: bs) none), r)
  -- `why contains 'swap'`
  | .word "contains" :: r => do let (b, r) ← fxSum r; return (.call "contains" [a, b] none, r)
  | _ => return (a, t)
partial def fxList (t : List FTok) : Except String (List Fx × List FTok) := do
  let (a, r) ← fxOr t
  match r with
  | .op "," :: r => do let (l, r) ← fxList r; return (a :: l, r)
  | .op ")" :: r => return ([a], r)
  | _ => throw "a list in brackets is not closed"
partial def fxSum (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxMul t
  fxMore ["+", "-"] fxMul a t
partial def fxMul (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxPow t
  fxMore ["*", "/"] fxPow a t
/-- `10^6`: a number times itself. -/
partial def fxPow (t : List FTok) : Except String (Fx × List FTok) := do
  let (a, t) ← fxOne t
  match t with | .op "^" :: r => do let (b, r) ← fxPow r; return (.bin "^" a b, r) | _ => return (a, t)
partial def fxMore (ops : List String) (next : List FTok → Except String (Fx × List FTok)) (a : Fx) (t : List FTok) : Except String (Fx × List FTok) := match t with
  | .op o :: r => if ops.contains o then do let (b, r) ← next r; fxMore ops next (.bin o a b) r else return (a, t)
  | _ => return (a, t)
partial def fxOne (t : List FTok) : Except String (Fx × List FTok) := match t with
  | .op "-" :: r => do let (a, r) ← fxOne r; return (.bin "-" (.lit (.num 0)) a, r)
  | .op "(" :: r => do
    let (a, r) ← fxWhole r
    match r with | .op ")" :: r => return (a, r) | _ => throw "a bracket is not closed"
  -- `$30` is money, where that makes a difference
  | .num s :: .word u :: r => match unitName? (lower u) with
    -- `2 hours`, `3 months`: a length of time
    | some f => if s.startsWith "$" || r.head? matches some (.op "(") then return (.lit (readCell s), .word u :: r) else return (.call f [.lit (readCell s)] none, r)
    | none => return (if s.startsWith "$" then .call "dollars" [.lit (readCell s)] none else .lit (readCell s), .word u :: r)
  | .num s :: r => return (if s.startsWith "$" then .call "dollars" [.lit (readCell s)] none else .lit (readCell s), r)
  | .quoted s t :: r => return (.col s t, r)
  | .word w :: .op "(" :: r => do
    if !functions.contains (lower w) then throw s!"there is no function {w}; there are {String.intercalate ", " functions}"
    let mut args : List Fx := []
    let mut r := r
    if let .op ")" :: rest := r then return (.call (lower w) [] none, rest)
    if let .word "if" :: rest := r then
      let (c, rest) ← fxOr rest
      match rest with | .op ")" :: rest => return (.call (lower w) [] (some c), rest) | _ => throw s!"{w}( is not closed"
    repeat
      let (a, rest) ← fxOr r
      -- `x if condition else y`; without `else`, it says which rows count
      let (a, rest) ← (match rest with
        | .word "if" :: more => do
          let (b, rest') ← fxIf a more
          if !(rest'.head? matches some (.op ")")) || !(b matches .call "when?" ..) || !(gathers.contains (lower w) || (["min", "max"].contains (lower w) && args.isEmpty)) then return (b, rest') else return (a, rest)
        | _ => return (a, rest) : Except String (Fx × List FTok))
      args := args ++ [a]; r := rest
      match r with | .op "," :: rest => r := rest | _ => break
    let (cond, rest) ← match r with | .word "if" :: rest => do let (c, rest) ← fxOr rest; pure (some c, rest) | _ => pure (none, r)
    match rest with | .op ")" :: rest => return (.call (lower w) args cond, rest) | _ => throw s!"{w}( is not closed"
  -- a duty of the law, as the reply names it: whether it is broken
  | .word w :: .word "broken" :: r => return (.col (w ++ " broken"), r)
  | .word w :: r => return (.col w, r)
  | .op o :: _ => throw s!"{o} is in the wrong place"
  | [] => throw "something is missing at the end"
end

def FTok.show : FTok → String | .num s | .word s | .op s | .quoted s _ => s

def readFx (s : String) : Except String Fx := do
  let (a, r) ← fxWhole (← fxToks s.toList)
  if let x :: _ := r then throw s!"what does `{x.show}` do here? Before it stands a whole formula; join two with + - * / and or, or write `value if condition else other`"
  return a

def bare (s : String) : String := String.ofList ((lower s).toList.filter Char.isAlphanum)

def weekdayNames : List String := ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

/-- 0 for Monday. Day 0 of the calendar here is measured against a known Monday, January 5, 2026. -/
def weekdayOf (d : Int) : Nat := ((d - dayNumber 2026 1 5) % 7).toNat

def weekday? (s : String) : Option Nat := if s.length < 3 then none else weekdayNames.findIdx? fun w => (lower w).startsWith (lower s)

/-- “true” is another word for yes. -/
def sayTruth (t : String) : String := if t == "true" then "yes" else if t == "false" then "no" else t

/-- Texts are compared without regard to capitals; names of weekdays also when they are cut short. -/
def Cell.same (a b : Cell) : Bool := match a, b with
  | .text a, .text b => sayTruth (lower a) == sayTruth (lower b) || (match weekday? a, weekday? b with | some x, some y => x == y | _, _ => false)
  | a, b => a == b

/-- A time of a day as the day alone. -/
def Cell.day : Cell → Cell | .stamp m => .date (m / 1440) | c => c

def yesCell (b : Bool) : Cell := .text (if b then "yes" else "no")
def Cell.isYes (c : Cell) : Bool := match c with | .text s => ["yes", "true", "y"].contains (lower s) | _ => false

/-- Two cells that are the same have the same key. A length of time has none, because it can equal a number. -/
def Cell.key : Cell → Option String
  | .text t => some (match weekday? t with | some k => s!"w{k}" | none => "t" ++ sayTruth (lower t))
  | .num q => some s!"n{q.num}/{q.den}" | .date d => some s!"d{d}" | .stamp m => some s!"d{m / 1440}" | .time m => some s!"c{m}" | .blank => some "b" | .span _ => none

/-- A time of day as a moment after the start `a`: past midnight, it is on the next day. -/
def placeOf (a t : Int) : Int := if a ≥ 1440 && t < 1440 then (let m := a / 1440 * 1440 + t; if m < a then m + 1440 else m) else if t < a then t + 1440 else t

/-- The longest stretch from `a` to `b` in which none of the moments `ts` falls. -/
def gapOf (a b : Int) (ts : List Int) : Cell :=
  let ts := ((ts.filter fun t => a ≤ t && t ≤ b).mergeSort (· ≤ ·)) ++ [b]
  .span (ts.foldl (fun (last, best) t => (t, max best (t - last))) (a, 0)).2

/-- The conditions that have to hold together. -/
partial def Fx.parts : Fx → List Fx | .bin "and" a b => a.parts ++ b.parts | f => [f]

/-- Whether a formula has something that belongs to the row that asks. -/
partial def Fx.asks : Fx → Bool
  | .own _ => true
  | .lit _ | .col .. | .at .. | .over .. | .joined .. => false
  | .bin _ a b => a.asks || b.asks
  | .not a => a.asks
  | .call _ xs c => xs.any Fx.asks || c.any Fx.asks

/-- Whether a formula has a column of these. -/
partial def Fx.uses (heads : List String) : Fx → Bool
  | .col n _ => heads.any fun h => bare h == bare n
  | .at .. => true
  | .lit _ | .own _ | .over .. | .joined .. => false
  | .bin _ a b => a.uses heads || b.uses heads
  | .not a => a.uses heads
  | .call _ xs c => xs.any (Fx.uses heads) || c.any (Fx.uses heads)

/-- Find the places of the columns once and not for every row. A name that stands twice is left alone. -/
partial def Fx.placed (heads : List String) (f : Fx) : Fx :=
  let on := Fx.placed heads
  match f with
  | .col n t => match heads.zipIdx.filter fun p => bare p.1 == bare n with | [(_, i)] => .at i n | _ => .col n t
  | .bin o a b => .bin o (on a) (on b)
  | .not a => .not (on a)
  -- here the second is a word and no column
  | .call "contains" [x, w] c => .call "contains" [on x, w] c
  | .call "week" [x, w] c => .call "week" [on x, w] c
  | .call g xs c => .call g (xs.map on) (c.map on)
  | f => f

/-- Put values in the place of what belongs to the row that asks. -/
partial def Fx.told (v : Fx → Except String Cell) : Fx → Except String Fx
  | .own e => return .lit (← v e)
  | .bin o a b => return .bin o (← a.told v) (← b.told v)
  | .not a => return .not (← a.told v)
  | .call g xs c => return .call g (← xs.mapM (Fx.told v)) (← c.mapM (Fx.told v))
  | f => return f

/-- A sum inside a sum is one of the whole group, not of the single row that is just being looked at. -/
partial def Fx.hoist (v : Fx → Except String Cell) : Fx → Except String Fx
  | .call g xs c => do
    if ["sum", "count", "distinct", "first", "last"].contains g || (["min", "max"].contains g && xs.length = 1) then return .lit (← v (.call g xs c))
    return .call g (← xs.mapM (Fx.hoist v)) (← c.mapM (Fx.hoist v))
  | .bin o a b => return .bin o (← a.hoist v) (← b.hoist v)
  | .not a => return .not (← a.hoist v)
  | f => return f

/-- Say of each name in a sum over a table whose it is. `total` and `number` go over the table itself, and `this.x` is the row that asks. A name such as `rates.hourly_rate` goes to the table `rates`. -/
partial def Fx.link (others : List (String × List String × List (List Cell))) (own : List String) (f : Fx) : Except String Fx := do
  let on := Fx.link others own
  let split := fun (n : String) => match n.splitOn "." with
    | t :: c :: r => (others.find? fun o => lower o.1 == lower t).map fun o => (o, String.intercalate "." (c :: r))
    | _ => none
  let rec names : Fx → List String
    | .lit _ | .at .. | .over .. | .joined .. => [] | .col n _ => [n] | .own a | .not a => names a
    | .bin _ a b => names a ++ names b | .call _ xs c => xs.flatMap names ++ (c.map names).getD []
  let rec sums : Fx → Bool
    | .call g xs c => ["sum", "count", "distinct", "total", "number"].contains g || xs.any sums || (c.map sums).getD false
    | .bin _ a b => sums a || sums b | .not a | .own a => sums a | _ => false
  let has := fun (heads : List String) (n : String) => heads.any fun h => bare h == bare n
  -- `wages.rate` without a table `wages` is a mistake, and no word that stands for itself
  let lost := fun (n : String) (t : Bool) => !t && !has own n && (split n).isNone && match n.splitOn "." with
    | a :: b :: _ => a != "" && !["this", "before"].contains (lower a) && a.toList.all (fun c => c.isAlphanum || c == '_') && (b.toList.head?.map Char.isAlpha).getD false
    | _ => false
  let noTable := fun (n : String) => s!"{n}: there is no table {(n.splitOn ".").headD ""}; {if others.isEmpty then "there is only the one table. Give a second one with `more`, for example \"more\": {\"rates\": \"rates.csv\"}" else s!"other tables: {String.intercalate ", " (others.map (·.1))}"}. A text goes in single quotes"
  match f with
  | .call g xs c =>
    let all := (xs ++ c.toList).flatMap names
    let tables := (all.filterMap split).map (·.1)
    let many := gathers.contains g || (["min", "max"].contains g && xs.length = 1)
    if many && !(tables.isEmpty && !(g == "total" || g == "number")) then
      if (xs ++ c.toList).any sums then throw s!"{g}( ) has another sum or count in it; give the inner one a column of its own and use its name here"
      let which := tables.head?
      if (tables.map (·.1)).eraseDups.length > 1 then throw s!"{g}( ) looks into two tables at once; take one at a time"
      let this := all.any fun n => (lower n).startsWith "this."
      let rec go : Fx → Except String Fx
        | .col n t => do
          if lost n t then throw (noTable n)
          if (lower n).startsWith "this." then return .own (.col (n.drop 5).toString t)
          match which with
          | none => return .col n t
          | some (tn, heads, _) => match split n with
            | some (_, c) => if has heads c then return .col c t else throw s!"the table {tn} has no column {c}; it has: {String.intercalate ", " heads}"
            | none => if has heads n && (this || !has own n) then return .col n t else if has own n then return .own (.col n t) else return .col n t
        | .bin o a b => return .bin o (← go a) (← go b)
        | .not a => return .not (← go a)
        | .call g xs c => return .call g (← xs.mapM go) (← c.mapM go)
        | f => return f
      return .over ((which.map (·.1)).getD "") g (← xs.mapM go) (← c.mapM go)
    return .call g (← xs.mapM on) (← c.mapM on)
  | .col n _ => match split n with
    | some (o, c) => if has own n then return f else throw s!"{n} is a column of another table; say of which row, for example last({n} if {o.1}.{o.2.1.headD "id"} = {(own.headD "id")}), or total({o.1}.{c} if …) for a sum"
    | none => if (match f with | .col _ t => lost n t | _ => false) then throw (noTable n) else return f
  | .bin o a b => return .bin o (← on a) (← on b)
  | .not a => return .not (← on a)
  | f => return f

/-- Whether a formula looks at several rows. -/
partial def Fx.gathers : Fx → Bool
  | .lit _ | .col .. | .at .. => false
  | .own a => a.gathers
  | .over _ _ xs c | .joined _ _ _ _ _ _ xs c => xs.any Fx.gathers || c.any Fx.gathers
  | .bin _ a b => a.gathers || b.gathers
  | .not a => a.gathers
  | .call f xs c => ["sum", "count", "distinct", "first", "last"].contains f || (["min", "max"].contains f && xs.length = 1) || xs.any Fx.gathers || c.any Fx.gathers

/-- A whole power of a number, if it is not too large to write down. -/
def power (x y : Rat) : Option Rat := if y.den != 1 || y.num.natAbs > 400 || (x == 0 && y < 0) then none else
  some (if y < 0 then 1 / x ^ y.num.natAbs else x ^ y.num.natAbs)

mutual
/-- The value of a formula for a group of rows. What looks at one row only and comes to the same on each row of the group has that value for the group. -/
partial def Fx.eval (sh : Sheet) (rows : List (List Cell)) (f : Fx) : Except String Cell :=
  match f.evalAll sh rows with
  | .ok c => .ok c
  | .error e =>
    if (match f with | .col .. | .at .. | .lit _ => true | _ => false) || f.gathers then .error e else
    match rows with
    | r :: r' :: rs => do
      let c ← (f.evalAll sh [r]).mapError fun _ => e
      if (r' :: rs).all fun x => (match f.evalAll sh [x] with | .ok d => d.same c | .error _ => false) then return c else .error e
    | _ => .error e

/-- The same, read for all rows at once. A column by itself has to have one value in the group. -/
partial def Fx.evalAll (sh : Sheet) (rows : List (List Cell)) : Fx → Except String Cell
  | .lit c => .ok c
  | .col n quoted => match (let i := sh.heads.findIdx? (fun h => bare h == bare n); if sh.inRows then ((sh.heads.zipIdx.filter fun p => bare p.1 == bare n).getLast?.map (·.2)).or i else i) with
    | some i => match rows with
      | [] => .ok .blank
      | r :: rs => let v := r.getD i .blank
        if rs.all fun x => (x.getD i .blank).same v then .ok v else .error s!"{n} has several values in this group; say sum({n}), min({n}), max({n}), first({n}) or last({n})"
    | none =>
      -- the first case has nothing before it
      if (lower n).startsWith "before." then .ok .blank else
      if quoted then .ok (readCell n) else
      -- a word that is no column stands for itself, if it can: Sunday, yes, fired
      if (weekday? n).isSome || ["yes", "no", "true", "false"].contains (lower n) then .ok (readCell n) else
      if n.toList.any (fun c => c == ' ' || c == '-') || n.toList.all isDigit then .ok (readCell n) else .error s!"there is no column {n}; there are: {String.intercalate ", " sh.heads}{if sh.others.isEmpty then "" else s!"; other tables: {String.intercalate "; " (sh.others.map fun o => s!"{o.1} with {String.intercalate ", " o.2.1}")}"}. A text to compare with goes in single quotes and must differ from every column"
  | .not a => do return yesCell !(← a.eval sh rows).isYes
  | .bin o a b => do
    -- in a comparison with a column, the other side may be a word that stands for itself
    let side := fun (x : Fx) => match x with | .col n _ => (if ["=", "!="].contains o && !(sh.heads.any fun h => bare h == bare n) then .ok (if lower n == "blank" then .blank else readCell n) else x.eval sh rows : Except String Cell) | _ => x.eval sh rows
    -- “= 'no'” beside a yes or a no is the answer, even if a column with the numbers of the lines has that name
    let answer := fun (x : Fx) => match x with | .col n _ | .at _ n => if ["yes", "no"].contains (lower n) then some (lower n == "yes") else none | _ => none
    let told := fun (x : Fx) (w : Bool) => match x.eval sh rows with | .ok (.text t) => if ["yes", "no", "true", "false"].contains (lower t) then some ((Cell.text t).isYes == w) else none | _ => none
    if ["=", "!="].contains o then
      if let some same := ((answer b).bind (told a)).or ((answer a).bind (told b)) then return yesCell (same == (o == "="))
    let x ← side a
    if o == "and" && !x.isYes then return yesCell false
    if o == "or" && x.isYes then return yesCell true
    -- a date and so many weeks, months or years
    if let .call u [n] _ := b then
      if (o == "+" || o == "-") && ["weeks", "months", "years"].contains u then
        let d ← match x with
          | .blank => return .blank | .date d => pure d | .stamp m => pure (m / 1440) | c => throw s!"{u} are added to a date, not to {c.show}"
        let k ← match ← n.eval sh rows with
          | .blank => return .blank | .num q => if q.den = 1 then pure q.num else throw s!"only whole {u} can be added to a date" | c => throw s!"{u}( ) needs a number, not {c.show}"
        let k := if o == "-" then -k else k
        return .date (if u == "weeks" then d + 7 * k else plusMonths d (if u == "years" then 12 * k else k))
    let y ← side b
    let wrong := fun (_ : Unit) => (.error s!"cannot work out {x.show} {o} {y.show}" : Except String Cell)
    let length := fun (m : Int) => (.error s!"{(Cell.span m).show} is a length of time and no number; say hours(…) or days(…), for example hours(start - told) < 24" : Except String Cell)
    -- hours(24) and minutes(30) beside a day or a time are lengths of time
    let dur := fun (e : Fx) (v other : Cell) => match e, v, other with
      | .call "hours" [_] _, .num q, .stamp _ | .call "hours" [_] _, .num q, .date _ => if (q * 60).den = 1 then Cell.span (q * 60).num else v
      | .call "minutes" [_] _, .num q, .stamp _ | .call "minutes" [_] _, .num q, .date _ => if q.den = 1 then Cell.span q.num else v
      -- and beside a length of time
      | .call "hours" [_] _, .num q, .span _ => if (q * 60).den = 1 then Cell.span (q * 60).num else v
      | .call "minutes" [_] _, .num q, .span _ => if q.den = 1 then Cell.span q.num else v
      | .call "days" [_] _, .num q, .span _ => if (q * 1440).den = 1 then Cell.span (q * 1440).num else v
      | _, _, _ => v
    let y := dur b y x
    let order := fun (f : Rat → Rat → Bool) => match x, y with
      | .num x, .num y => .ok (yesCell (f x y))
      | .date x, .date y | .time x, .time y | .stamp x, .stamp y | .span x, .span y => .ok (yesCell (f x y))
      -- a time against a whole day: the day counts
      | .stamp x, .date y => .ok (yesCell (f (x / 1440 : Int) y))
      | .date x, .stamp y => .ok (yesCell (f x (y / 1440 : Int)))
      | .span x, .num y => if y == 0 then .ok (yesCell (f x 0)) else length x
      | .num x, .span y => if x == 0 then .ok (yesCell (f 0 y)) else length y
      | .blank, _ | _, .blank => .ok .blank
      | _, _ => wrong ()
    match o with
    | "and" | "or" => return yesCell y.isYes
    | "=" | "!=" => match x, y with
      | .span m, .num q | .num q, .span m => if q == 0 then return yesCell ((m == 0) == (o == "=")) else length m
      | .stamp m, .date d | .date d, .stamp m => return yesCell ((m / 1440 == d) == (o == "="))
      | _, _ => return yesCell ((x.same y) == (o == "="))
    | "<" => order (· < ·) | "<=" => order (· ≤ ·) | ">" => order (· > ·) | ">=" => order (· ≥ ·)
    | _ => match x, y with
      | .blank, _ | _, .blank => return .blank
      | .num x, .num y => match o with
        | "+" => return .num (x + y) | "-" => return .num (x - y) | "*" => return .num (x * y)
        | "^" => (match power x y with | some z => .ok (.num z) | none => .error s!"{(Cell.num x).show} ^ {(Cell.num y).show}: only whole powers from -400 to 400 can be worked out")
        | _ => if y == 0 then .error "division by zero" else return .num (x / y)
      | .date d, .num n => if n.den = 1 && (o == "+" || o == "-") then return .date (if o == "+" then d + n.num else d - n.num) else wrong ()
      | .date d, .date e => if o == "-" then return .num (d - e : Int) else wrong ()
      | .stamp a, .stamp b => if o == "-" then return .span (a - b) else wrong ()
      | .stamp a, .date e => if o == "-" then return .num (a / 1440 - e : Int) else wrong ()
      | .date d, .stamp b => if o == "-" then return .num (d - b / 1440 : Int) else wrong ()
      | .date d, .time t | .time t, .date d => if o == "+" then return .stamp (d * 1440 + t) else wrong ()
      | .stamp a, .num n => if (n * 1440).den = 1 && (o == "+" || o == "-") then return .stamp (if o == "+" then a + (n * 1440).num else a - (n * 1440).num) else wrong ()
      | .stamp a, .span m => if o == "+" then return .stamp (a + m) else if o == "-" then return .stamp (a - m) else wrong ()
      | .date d, .span m => if o == "+" then return .stamp (d * 1440 + m) else if o == "-" then return .stamp (d * 1440 - m) else wrong ()
      | .span a, .span b => match o with
        | "+" => return .span (a + b) | "-" => return .span (a - b)
        | "/" => if b == 0 then .error "division by zero" else return .num (mkRat a b.natAbs * (if b < 0 then -1 else 1))
        | _ => wrong ()
      -- `(end - start) * 24` and the like say what was meant: days made into hours, minutes made into hours
      | .span m, .num n => match o with
        | "*" => if n == 24 then return .num (mkRat m 60) else if n == 1440 || n == 60 then return .num m else length m
        | "/" => if n == 24 || n == 1440 || n == 86400 then return .num (mkRat m 1440) else if n == 60 || n == 3600 then return .num (mkRat m 60) else length m
        | _ => if n == 0 then return .span m else length m
      | .num n, .span m => match o with
        | "*" => if n == 24 then return .num (mkRat m 60) else if n == 1440 || n == 60 then return .num m else length m
        | "+" => if n == 0 then return .span m else length m
        | "-" => if n == 0 then return .span (-m) else length m
        | _ => length m
      -- two times of day: the hours between them, over midnight if need be
      | .time a, .time b => if o == "-" then return .num (mkRat (if a < b then a - b + 1440 else a - b) 60) else wrong ()
      | _, _ => wrong ()
  | .at i n => match rows with
    | [] => .ok .blank
    | r :: rs => let v := r.getD i .blank
      if rs.all fun x => (x.getD i .blank).same v then .ok v else .error s!"{n} has several values in this group; say sum({n}), min({n}), max({n}), first({n}) or last({n})"
  | .own a => a.eval sh rows
  | .call "total" xs cond => do (← (Fx.call "total" xs cond).link sh.others sh.heads).eval sh rows
  | .call "number" xs cond => do (← (Fx.call "number" xs cond).link sh.others sh.heads).eval sh rows
  | .over t f xs cond => do
    let (heads, all) ← if t == "" then pure (sh.heads, sh.rows) else match sh.others.lookup t with | some x => pure x | none => throw s!"there is no table {t}"
    (Fx.joined t heads all ∅ [] f (xs.map (Fx.placed heads)) (cond.map (Fx.placed heads))).eval sh rows
  | .joined t heads all byKey keys f xs cond => do
    -- in this table, the first row of a group asks; for another table, the group has to agree on what it asks for
    let mine := fun (e : Fx) => e.eval sh (if t == "" then rows.take 1 else rows)
    let key : Option (List String) := if keys.isEmpty then none else keys.mapM fun k => match (k.told mine).bind fun k => k.eval { heads := [], rows := [] } [[]] with | .ok c => c.key | .error _ => none
    let some_ := match key with | some k => byKey.getD (String.intercalate "\t" k) [] | none => all
    let g := match f, xs with | "total", _ => "tally" | "number", _ :: _ => "howmany" | "number", [] => "count" | g, _ => g
    (Fx.call g (← xs.mapM (Fx.told mine)) (← cond.mapM (Fx.told mine))).eval { heads, rows := some_ } some_
  | .call f args cond => do
    let one := fun (x : Fx) => x.eval sh rows
    let group := ["sum", "count", "distinct", "first", "last"].contains f || (["min", "max"].contains f && args.length = 1)
    let args ← if group then args.mapM (Fx.hoist one) else pure args
    let cond ← if group then cond.mapM (Fx.hoist one) else pure cond
    let days := fun (c : Cell) => (match c with | .date d => .ok d | .stamp m => .ok (m / 1440) | c => .error s!"{f}( ) needs a date, not {c.show}" : Except String Int)
    let kept ← match cond with
      | none => pure rows
      | some c => rows.filterM fun r => return (← c.eval { sh with inRows := true } [r]).isYes
    let each := fun (x : Fx) => kept.mapM fun r => x.eval { sh with inRows := true } [r]
    let nums := fun (l : List Cell) => l.mapM fun | .num q => .ok q | c => (.error s!"{f}( ) needs numbers, not {if c == .blank then "a blank cell; write blank(…, 0) if blank means none" else c.show}" : Except String Rat)
    let best := fun (l : List Cell) (big : Bool) => (l.foldlM (init := Cell.blank) fun a b => match a, b with
      | .blank, b => .ok b | a, .blank => .ok a
      | .num x, .num y => .ok (.num (if (x < y) == big then y else x))
      | .date x, .date y => .ok (.date (if big then max x y else min x y))
      | .time x, .time y => .ok (.time (if big then max x y else min x y))
      | .stamp x, .stamp y => .ok (.stamp (if big then max x y else min x y))
      | .span x, .span y => .ok (.span (if big then max x y else min x y))
      | .span x, .num y | .num y, .span x => if y == 0 then .ok (.span (if big then max x 0 else min x 0)) else .error s!"{(Cell.span x).show} is a length of time and no number; say hours(…) or days(…)"
      -- of several conditions: the largest is yes if one of them holds
      | .text x, .text y => if ["yes", "no"].contains x && ["yes", "no"].contains y then .ok (yesCell (if big then x == "yes" || y == "yes" else x == "yes" && y == "yes")) else .error s!"cannot compare {x} and {y}"
      | a, b => .error s!"cannot compare {a.show} and {b.show}" : Except String Cell)
    match f, args with
    | "sum", [x] => do
      let l ← each x
      if l.any (· matches .span _) && l.all fun c => c matches .span _ || c == .num 0 then return .span (l.foldl (fun n c => match c with | .span m => n + m | _ => n) 0)
      if l.any (· matches .span _) then throw "sum( ) of lengths of time and numbers; say hours(…) for the lengths of time"
      return .num ((← nums l).foldl (· + ·) 0)
    -- of conditions, how many hold; of numbers, their sum
    | "tally", [x] => do
      let l ← each x
      if l.all (fun | .text t => ["yes", "no"].contains t | _ => false) then return .num (l.filter Cell.isYes).length
      if l.any (· matches .span _) && l.all fun c => c matches .span _ || c == .num 0 then return .span (l.foldl (fun n c => match c with | .span m => n + m | _ => n) 0)
      let l ← l.mapM fun | .num q => .ok q | c => (.error s!"total( ) needs numbers, not {if c == .blank then "a blank cell; write blank(…, 0) if blank means none" else c.show}" : Except String Rat)
      return .num (l.foldl (· + ·) 0)
    -- how many conditions hold, or how many rows have something here; ones and nothings are added up
    | "howmany", [x] => do
      let l ← each x
      if l.all fun c => c == .num 0 || c == .num 1 || c == .blank then return .num (l.filter (· == .num 1)).length
      return .num (l.filter fun c => c != .blank && !(c matches .text "no")).length
    | "count", [] => return .num kept.length
    | "count", [x] => return .num ((← each x).filter fun c => c != .blank && !(c matches .text "no")).length
    | "min", [x] => best (← each x) false
    | "max", [x] => best (← each x) true
    | "min", xs => best (← xs.mapM one) false
    | "max", xs => best (← xs.mapM one) true
    | "first", [x] => return (← each x).headD .blank
    | "last", [x] => return (← each x).getLastD .blank
    | "weekday", [x] => match ← one x with | .blank => return .blank | c => return .text (weekdayNames.getD (weekdayOf (← days c)) "")
    | "week", [x, s] => match ← one x with
      | .blank => return .blank
      | c => do
        let d ← days c
        let some k := weekday? (match s with | .col n _ => n | .lit c => c.show | _ => "") | throw "say on which day the week begins: week(date, Sunday)"
        return .date (d - ((weekdayOf d + 7 - k) % 7 : Nat))
    -- a Saturday or a Sunday counts as the Monday after it, and so on past the days that are named as closed
    | "business", x :: closed => match ← one x with
      | .blank => return .blank
      | c => do
        let closed ← closed.mapM fun y => do days (← one y)
        let mut d ← days c
        for _ in List.range 30 do
          if weekdayOf d ≥ 5 || closed.contains d then d := d + 1 else break
        return .date d
    -- Monday to Friday from the first day to the second, both counted, without the days that are named as closed
    | "workdays", x :: y :: closed => match ← one x, ← one y with
      | .blank, _ | _, .blank => return .blank
      | a, b => do
        let (a, b) := (← days a, ← days b)
        let closed ← closed.mapM fun y => do days (← one y)
        if b - a > 40000 then throw "workdays( ) counts at most a hundred years"
        return .num ((List.range (b - a + 1).toNat).filter fun (i : Nat) => decide (weekdayOf (a + (i : Int)) < 5) && !closed.contains (a + (i : Int))).length
    -- the day that is so many working days after another, which does not count itself
    | "add_workdays", x :: n :: closed => match ← one x, ← one n with
      | .blank, _ | _, .blank => return .blank
      | a, .num q => do
        let closed ← closed.mapM fun y => do days (← one y)
        if q.den != 1 || q < 0 || q > 5000 then throw "add_workdays(date, n) needs a whole number of days"
        let mut d ← days a
        let mut left := q.num.toNat
        for _ in List.range 20000 do
          if left = 0 then break
          d := d + 1
          if weekdayOf d < 5 && !closed.contains d then left := left - 1
        return .date d
      | _, c => throw s!"add_workdays(date, n) needs a number of days, not {c.show}"
    | "date", [x] => match ← one x with | .stamp m => return .date (m / 1440) | .text s => (match readCell s with | .date d => return .date d | _ => throw s!"{s} is no date; write 2026-12-31") | c => return c
    | "date", [y, m, d] => match ← one y, ← one m, ← one d with | .num y, .num m, .num d => return .date (dayNumber y.floor.toNat m.floor.toNat d.floor.toNat) | _, _, _ => throw "write a date as 2026-12-31"
    | "month", [x] => match ← one x with | .blank => return .blank | c => return .num (civil (← days c)).2.1
    | "year", [x] => match ← one x with | .blank => return .blank | c => return .num (civil (← days c)).1
    | "months", [x, y] => match ← one x, ← one y with | .blank, _ | _, .blank => return .blank | a, b => return .num (monthsBetween (← days a) (← days b))
    -- where a number is to stand for a blank cell, "none" and "n/a" are blank too
    | "blank", [x, y] => match ← one x with
      | .blank => one y
      | .text t => if ["none", "n/a", "na", "nil", "-", "–", "—"].contains (lower t) then (match ← one y with | .num q => return .num q | _ => return .text t) else return .text t
      | c => return c
    -- `amount if condition`: nothing where it does not hold
    | "oneof", x :: xs => do
      for y in xs do if (← (Fx.bin "=" x y).eval sh rows).isYes then return yesCell true
      return yesCell false
    -- the longest time without one of the times that a cell lists, from the first time to the last: longest_gap(started, shown_at, ended)
    | "longest_gap", [x, l, y] => match ← one x, ← one y with
      | .blank, _ | _, .blank => return .blank
      | a, b => do
        let at_ := fun (c : Cell) => (match c with | .time m => .ok m | .stamp m => .ok m | c => .error s!"longest_gap(from, times, to) needs times, not {c.show}" : Except String Int)
        let a0 ← at_ a; let b0 ← at_ b
        let b0 := if b0 < a0 then b0 + 1440 else b0
        let ts ← match ← one l with
          | .blank => pure []
          | .text t => ((t.map fun c => if c == ';' || c == ',' || c == '|' then ' ' else c).splitOn " ").filter (· != "") |>.mapM fun w => at_ (readCell w)
          | c => return ← (do let t ← at_ c; pure (gapOf a0 b0 [placeOf a0 t]))
        return gapOf a0 b0 (ts.map (placeOf a0))
    | "contains", [x, w] => do
      -- a column's name stands for what the column says, a word for itself
      let w ← match w with
        | .col n false => if sh.heads.any fun h => bare h == bare n then return ← (do match ← one x, ← one w with
              | .blank, _ | _, .blank => return yesCell false
              | c, v => return yesCell (c.same v || ((c.show.map fun c => if c == ';' || c == ',' || c == '|' then ' ' else c).splitOn " ").any fun p => p != "" && (readCell p).same v)) else pure n
        | .col n true => pure n | .lit c => pure c.show | _ => pure ""
      match ← one x with | .blank => return yesCell false | c => return yesCell (((lower c.show).splitOn (lower w)).length > 1 && w != "")
    | "when?", [c, x] => do
      let v ← one x
      match ← one c with | .blank => return .blank | c => return if c.isYes then v else match v with | .num _ => .num 0 | .span _ => .span 0 | _ => .blank
    | "when", [c, x, y] => match ← one c with | .blank => return .blank | c => if c.isYes then one x else one y
    -- several conditions, one after the other: when(a, x, b, y, otherwise)
    | "when", c :: x :: d :: y :: r => match ← one c with | .blank => return .blank | c' => if c'.isYes then one x else (Fx.call "when" (d :: y :: r) none).eval sh rows
    | "when", [c, x] => (Fx.call "when?" [c, x] none).eval sh rows
    | "dollars", [x] => one x
    | "weeks", [_] | "months", [_] | "years", [_] => throw s!"{f} only go beside a date, as in started + 3 months; to compare, write the number in the unit of the column, such as 14 for two weeks in days"
    | "days", [x] => match ← one x with | .span m => return .num (mkRat m 1440) | c => return c
    | "hours", [x] => match ← one x with | .span m => return .num (mkRat m 60) | .time m => return .num (mkRat m 60) | .stamp m => throw s!"{(Cell.stamp m).show} is a point in time; say hours(end - start)" | c => return c
    | "minutes", [x] => match ← one x with | .span m => return .num m | .time m => return .num m | .stamp m => throw s!"{(Cell.stamp m).show} is a point in time; say minutes(end - start)" | c => return c
    | "time", [x] => match ← one x with | .stamp m => return .time (m % 1440) | c => return c
    | "abs", [x] => match ← one x with | .num q => return .num (if q < 0 then -q else q) | .span m => return .span m.natAbs | c => return c
    -- the total up to this row and including it, over the last so many days; rows of the same day count together
    | "within", [x, d, n] => match (← one d).day, ← one n with
      | .date day, .num n => do
        let sh := { sh with inRows := true }
        let near ← sh.rows.filterM fun r => return match (← d.eval sh [r]).day with | .date e => e ≤ day && day - n.floor < e | _ => false
        return .num ((← nums (← near.mapM fun r => x.eval sh [r])).foldl (· + ·) 0)
      | .blank, _ => return .blank
      | _, _ => throw "say within(amount, date, 90): the total of the 90 days that end on the date of this row"
    | "distinct", [x] => return .num ((((← each x).filter (· != .blank)).map Cell.show).eraseDups.length)
    | "floor", [x] => match ← one x with | .num q => return .num (q.floor : Int) | c => return c
    | "ceil", [x] => match ← one x with | .num q => return .num (q.ceil : Int) | c => return c
    | "round", [x] => match ← one x with | .num q => return .num (mkRat ((q * 100 + mkRat 1 2).floor) 100) | c => return c
    | "round", [x, n] => match ← one x, ← one n with
      | .num q, .num n => if n.den != 1 || n < 0 || 9 < n then throw "round(x, n) needs the number of digits after the point, 0 to 9" else
          return .num (mkRat ((q * (10 ^ n.num.toNat : Nat) + mkRat 1 2).floor) (10 ^ n.num.toNat))
      | c, _ => return c
    | "week", _ => throw "say on which day the week begins: week(date, Sunday)"
    | _, _ => throw s!"{f}( ) is used wrongly{match usage? f with | some u => s!"; write {u}" | none => ""}"
end

/-- A condition that came in quotation marks of its own is meant as the condition. -/
def unquoted (heads : List String) (keep : String) : String := match readFx keep with
  | .ok (.col n _) => if !["\"", "'"].any (fun q => (keep.trimAscii.toString).startsWith q) then keep else if heads.any (fun h => bare h == bare n) then keep else match readFx n with | .ok (.bin ..) | .ok (.not _) | .ok (.call ..) => n | _ => keep
  | _ => keep

/-- What to write if a formula speaks of one line, where a group has several. -/
def lineByLine (said : List (String × String)) (k e : String) : String := match said.lookup k with
  | some t => if (e.splitOn " has several values in this group").length > 1 && !((readFx t).toOption.map Fx.gathers).getD true && !(readFx t matches .ok (.col ..)) then
      s!". To work it out line by line and add it up, write \"{k}\": \"sum({t})\"" else ""
  | none => ""

/-- A cell as the text that a fact of this kind is read from. -/
def Cell.asFact (ty : Ty) (c : Cell) : String := match ty, c with
  | .unit u, .num q => if u.dim.1 == Unit_.minutes.dim.1 && q.den != 1 && u == .hours && (q * 60).den = 1 then s!"{(q * 60).num} minutes" else c.show
  | .unit u, .time m => if u == .hours then s!"{m} minutes" else c.show
  | .unit u, .span m => if u.dim.1 == Unit_.minutes.dim.1 then s!"{m} minutes" else if u == .days && m % 1440 = 0 then toString (m / 1440) else c.show
  | .date, .stamp m => isoDate (m / 1440)
  -- a condition where a number is wanted: whether this one counts
  | .unit .count, .text t => if ["yes", "true"].contains (lower t) then "1" else if ["no", "false"].contains (lower t) then "0" else c.show
  | _, c => c.show

/-- Whether a cell can be the value of a fact of this kind as it stands. -/
def fitsFact (ty : Ty) (c : Cell) : Bool := match ty, c with
  | _, .blank => true
  | .yesno, .text t => ["yes", "no", "true", "false"].contains (lower t)
  | .choice os, .text t => os.any fun o => lower o == lower t
  | .date, .date _ => true
  | .money, .num q => (q * 100).den = 1
  | .unit _, .num q => q.den = 1
  | _, _ => false

/-- Money goes to the cent and hours go to the minute. An amount below a dollar is left as it is, so that a price per share is not lost without a word. -/
def Cell.toCent (ty : Ty) (c : Cell) : Cell := match ty, c with
  | .money, .num q => if (q * 100).den = 1 || (-1 < q && q < 1) then c else .num (mkRat (q * 100 + mkRat 1 2).floor 100)
  | .unit .hours, .num q => if (q * 60).den = 1 then c else .num (mkRat (q * 60 + mkRat 1 2).floor 60)
  | _, c => c

/-! ## The table -/

structure Case where
  name : String
  facts : List (String × Json)
  values : List (Nat × Iv)
  /-- the same for every conclusion that a formula names -/
  vals : List (Nat × Iv) := []
  /-- what to say in place of a value that the law or the past cases leave open -/
  words : List (Nat × String) := []
  /-- formulas over the columns and the conclusions -/
  also : List (String × Cell) := []
  /-- the facts whose amount was finer than a cent -/
  rounded : List String := []
deriving Inhabited

/-- A value of the law as a cell, for formulas over it. What is not settled is blank. -/
def cellOf (ty : Ty) (iv : Iv) : Cell := match iv.isPoint with
  | none => .blank
  | some x => match ty with
    | .yesno => yesCell (x ≥ 1)
    | .choice os => .text (os.getD x.toNat "?")
    | .money => .num (mkRat x 100)
    | .date => .date x
    | .unit u => .num (mkRat x u.dim.2)

/-- An amount as money, if the formula speaks of money. -/
def showCell (money : Bool) (c : Cell) : String := match c with
  | .num q => if money then showMoney ((q * 100 + mkRat 1 2).floor) else if q.den = 1 then toString q.num else
      let h := ((q * 100 + mkRat 1 2).floor); s!"{if h < 0 then "-" else ""}{h.natAbs / 100}.{if h.natAbs % 100 < 10 then "0" else ""}{h.natAbs % 100}"
  | .date d => showDate d
  | .blank => "not settled"
  | c => c.show

partial def Fx.columns : Fx → List String
  | .lit _ => []
  | .col n _ => [n]
  | .bin _ a b => a.columns ++ b.columns
  | .not a => a.columns
  | .call _ xs c => xs.flatMap Fx.columns ++ (match c with | some c => c.columns | none => [])
  | .at _ n => [n]
  | .own a => a.columns
  -- of another table only what the row that asks gives
  | .over t _ xs c | .joined t _ _ _ _ _ xs c => if t == "" then (xs ++ c.toList).flatMap Fx.columns else (xs ++ c.toList).flatMap mine
where mine : Fx → List String
  | .own a => a.columns
  | .bin _ a b => mine a ++ mine b
  | .not a => mine a
  | .call _ xs c => (xs ++ c.toList).flatMap mine
  | _ => []

/-- `give_notice broken` is what a table says under the name of the duty itself. A total or a number that speaks of a conclusion of the law can
only go over the cases, since the file does not have it. -/
partial def Fx.duty (duties made heads : List String) (f : Fx) : Fx :=
  let on := Fx.duty duties made heads
  match f with
  | .col n false =>
    let d := if n.endsWith " broken" then (n.dropEnd 7).toString else n
    if d != n && duties.contains d && !heads.contains n then .col d false else f
  | .bin o a b => .bin o (on a) (on b)
  | .not a => .not (on a)
  | .call g xs c =>
    let xs := xs.map on
    let c := c.map on
    let late := (g == "total" || g == "number") && (xs ++ c.toList).any fun x => x.columns.any fun n => made.contains n && !heads.contains n
    .call (if late then (if g == "total" then "sum" else "count") else g) xs c
  | f => f

/-- Whether somewhere in the formula a sum or a count speaks of something that only a whole group of rows has. -/
partial def Fx.overGroups (ofCase : String → Bool) : Fx → Bool
  | .lit _ | .col .. | .at .. | .over .. | .joined .. => false
  | .own a | .not a => a.overGroups ofCase
  | .bin _ a b => a.overGroups ofCase || b.overGroups ofCase
  | .call g xs c => (Fx.gathers (.call g (xs.map fun _ => .lit .blank) none) && (xs ++ c.toList).any fun x => x.columns.any ofCase) || (xs ++ c.toList).any (Fx.overGroups ofCase)

/-- Whether a formula needs all rows of the table when it is worked out. -/
partial def Fx.near : Fx → Bool
  | .lit _ | .col .. | .at .. => false
  | .own a | .not a => a.near
  | .bin _ a b => a.near || b.near
  | .over .. => true
  | .joined _ _ _ _ keys _ xs c => (keys ++ xs ++ c.toList).any Fx.near
  | .call f xs c => ["within", "total", "number"].contains f || (xs ++ c.toList).any Fx.near

/-- Whether a formula with a total over the file says the same for every row, since nothing in it belongs to the row that asks. -/
partial def Fx.flat : Fx → Bool
  | .lit _ => true
  | .col .. | .at .. | .own _ | .joined .. => false
  | .over _ _ xs c => !(xs ++ c.toList).any asks
  | .bin _ a b => a.flat && b.flat
  | .not a => a.flat
  | .call _ xs c => (xs ++ c.toList).all Fx.flat
where asks : Fx → Bool
  | .own _ => true
  | .bin _ a b => asks a || asks b
  | .not a => asks a
  | .call _ xs c | .over _ _ xs c => (xs ++ c.toList).any asks
  | _ => false

/-- Put the formulas of other names in their place, so that formulas can refer to each other in any order. A column of the table goes before a formula of the same name. -/
partial def Fx.fill (defs : List (String × Fx)) (heads : List String) (deep : Nat := 12) (f : Fx) : Fx :=
  let on := Fx.fill defs heads deep
  match f with
  | .lit c => .lit c
  | .col n t => if deep = 0 || heads.any (fun h => bare h == bare n) then .col n t else match defs.find? fun d => d.1 == n with
    | some (k, g) => Fx.fill (defs.filter (·.1 != k)) heads (deep - 1) g
    | none => .col n t
  | .bin o a b => .bin o (on a) (on b)
  | .not a => .not (on a)
  | .call g xs c => .call g (xs.map on) (c.map on)
  | .own a => .own (on a)
  | .over t g xs c => if t == "" then .over t g (xs.map on) (c.map on) else .over t g (xs.map mine) (c.map mine)
  | f => f
where mine : Fx → Fx
  | .own a => .own (Fx.fill defs heads deep a)
  | .bin o a b => .bin o (mine a) (mine b)
  | .not a => .not (mine a)
  | .call g xs c => .call g (xs.map mine) (c.map mine)
  | f => f

/-- Get a formula ready for many rows or cases: rows of a table that a sum goes over are sorted by what has to be equal, so that nobody goes through all of them for every row. With `here`, the columns of the row itself get their places too. -/
partial def Fx.ready (sh : Sheet) (here : Bool) (f : Fx) : Fx :=
  let on := Fx.ready sh here
  match f with
  | .col .. => if here then f.placed sh.heads else f
  | .bin o a b => .bin o (on a) (on b)
  | .not a => .not (on a)
  | .call "contains" [x, w] c => .call "contains" [on x, w] c
  | .call "week" [x, w] c => .call "week" [on x, w] c
  | .call g xs c => .call g (xs.map on) (c.map on)
  | .own a => .own (on a)
  | .over t g xs c =>
    match if t == "" then some (sh.heads, sh.rows) else sh.others.lookup t with
    | none => f
    | some (heads, all) =>
      let side : Sheet := { heads, rows := [] }
      let place := fun (e : Fx) => inner heads e
      let parts := (c.map fun c => (place c).parts).getD []
      -- what is the same for whoever asks is looked at once
      let fixed := parts.takeWhile fun p => !p.asks
      let all := match all.filterM fun r => fixed.allM fun p => return (← p.eval side [r]).isYes with | .ok l => l | .error _ => all
      let pairs := parts.filterMap fun
        | .bin "=" a b => if b.asks && !b.uses heads && !a.asks && a.uses heads then some (a, b) else if a.asks && !a.uses heads && !b.asks && b.uses heads then some (b, a) else none
        | _ => none
      let good := pairs.filterMap fun (a, b) => match all.mapM fun r => match a.eval side [r] with | .ok c => c.key | .error _ => none with | some ks => some (ks, b) | none => none
      let ks := all.zipIdx.map fun (r, i) => (r, i)
      let table := if good.isEmpty then ∅ else
        let cols := good.map fun g => g.1.toArray
        (ks.foldr (init := (∅ : Std.HashMap String (List (List Cell)))) fun (r, i) m => m.alter (String.intercalate "\t" (cols.map fun c => c.getD i "")) fun l => some (r :: l.getD []))
      .joined t heads all table (good.map (·.2)) g (xs.map place) (c.map place)
  | f => f
where inner (heads : List String) : Fx → Fx
  | .own a => .own (Fx.ready sh here a)
  | .bin o a b => .bin o (inner heads a) (inner heads b)
  | .not a => .not (inner heads a)
  | .call "contains" [x, w] c => .call "contains" [inner heads x, w] c
  | .call "week" [x, w] c => .call "week" [inner heads x, w] c
  | .call g xs c => .call g (xs.map (inner heads)) (c.map (inner heads))
  | f => f.placed heads

/-- The tests of a formula on the words of a column: the column, the word, and whether it is enough that the cell contains it. -/
partial def Fx.words (heads : List String) : Fx → List (String × String × Bool)
  | .lit _ | .col .. | .at .. | .joined .. => []
  | .not a | .own a => a.words heads
  | .over t _ xs c => if t == "" then (xs ++ c.toList).flatMap (Fx.words heads) else []
  | .bin o a b =>
    let head := fun (n : String) => heads.any fun h => bare h == bare n
    let word := fun (x : Fx) => match x with | .lit (.text t) => some t | .col n _ => if head n || (lower n).startsWith "this." || (lower n).startsWith "before." then none else some n | _ => none
    let one := fun (x y : Fx) => match x, word y with | .col n _, some w => if head n then [(bare n, lower w, false)] else [] | _, _ => []
    (if o == "=" || o == "!=" then one a b ++ one b a else []) ++ a.words heads ++ b.words heads
  | .call f xs c =>
    let text := fun (x : Fx) => match x with | .lit c => c.show | .col n _ => n | _ => ""
    (match f, xs with
      | "contains", [.col n _, w] => [(bare n, lower (text w), true)]
      | "oneof", .col n _ :: ws => ws.map fun w => (bare n, lower (text w), false)
      | _, _ => []) ++ xs.flatMap (Fx.words heads) ++ (c.map (Fx.words heads)).getD []

/-- If formulas ask for some words of a column, the other words that stand in it: an exception that nobody looked for is seen that way. -/
def unread (sheet : Sheet) (fs : List Fx) : List String :=
  let asked := fs.flatMap (Fx.words sheet.heads)
  (sheet.heads.zipIdx.filterMap fun (h, i) =>
    let mine := (asked.filter (·.1 == bare h)).map (·.2)
    if mine.isEmpty then none else
    let cells := sheet.rows.map fun r => r.getD i .blank
    let left := cells.filter fun c => !mine.any fun (w, part) => if part then ((lower c.show).splitOn w).length > 1 && w != "" else lower c.show == w || (c == .blank && w == "blank")
    let kinds := (left.map fun c => lower c.show).eraseDups.take 200
    let counted := (kinds.map fun k => (k, (left.filter fun c => lower c.show == k).length)).mergeSort fun a b => a.2 ≥ b.2
    -- a column with that many different words holds names or numbers, not kinds of cases
    if counted.isEmpty || counted.length > 25 then none else
    -- of two kinds, the other one has been thought of
    if counted.length == 1 && (cells.map fun c => lower c.show).eraseDups.length ≤ 2 then none else
    let show_ := fun ((w, n) : String × Nat) => s!"{if w == "" then "(blank)" else s!"“{(w.take 70).toString}”"} in {n}"
    some s!"no formula speaks of these words in {h}: {String.intercalate ", " ((counted.take 12).map show_)}{if counted.length > 12 then s!" and {counted.length - 12} more" else ""}. Is one of them an exception, or a case of its own?")

/-- If formulas name many values of a column one by one and another file has them, what was typed in belongs to that file. -/
def typedIn (sheet : Sheet) (fs : List Fx) : List String :=
  let asked := fs.flatMap (Fx.words sheet.heads)
  sheet.heads.filterMap fun h =>
    let mine := ((asked.filter (·.1 == bare h)).map (·.2.1)).eraseDups
    if mine.length < 5 then none else
    sheet.others.findSome? fun (t, heads, rows) =>
      if heads == sheet.heads.filter (heads.contains ·) then none else
      (heads.zipIdx.find? fun (_, i) =>
        let there := (rows.map fun r => lower (r.getD i .blank).show).eraseDups
        mine.all there.contains && there.length = rows.length).map fun (k, _) =>
          s!"the formulas name {mine.length} values of {h} one by one. The file {t} has a line for each: read from there what belongs to them, and do not type it in: last({t}.column if {t}.{k} = {h}). Its columns: {String.intercalate ", " heads}"

/-- The running totals in a formula: the condition, and the column that has to be at most that of the row that asks. -/
partial def Fx.running : Fx → List (Fx × String)
  | .lit _ | .col .. | .at .. | .joined .. => []
  | .not a | .own a => a.running
  | .bin _ a b => a.running ++ b.running
  | .call _ xs c => (xs ++ c.toList).flatMap Fx.running
  | .over t _ _ c => if t != "" then [] else
    match c with
    | some c => if c.columns.any (fun n => bare n == "row") then [] else
      c.parts.filterMap fun
        | .bin "<=" (.col a _) (.own (.col b _)) | .bin ">=" (.own (.col b _)) (.col a _) => if bare a == bare b then some (c, a) else none
        | _ => none
    | none => []

/-- In how many rows a running total up to a day also counts rows that stand further down but have the same day. -/
def sameDay (sh : Sheet) (c : Fx) (x : String) : Nat :=
  match sh.heads.findIdx? (fun h => bare h == bare x) with
  | none => 0
  | some i =>
    let c := c.placed sh.heads
    let rec go : List (List Cell) → Nat → Nat
      | [], n => n
      | me :: later, n =>
        let mine := me.getD i .blank
        let near := later.filter fun r => r.getD i .blank == mine
        go later (if !near.isEmpty && (match c.told fun e => e.eval sh [me] with | .ok c => near.any fun r => (match c.eval sh [r] with | .ok v => v.isYes | .error _ => false) | .error _ => false) then n + 1 else n)
    go sh.rows 0

/-- The columns that have the name of a fact, and nothing but what fits it: they give that fact if each line is a case and nothing else gives it. -/
def sameNames (s0 : Set_) (sheet : Sheet) (known : List String) : List String :=
  ((namedSlots s0).filter (·.1 < s0.c.prog.n)).filterMap fun (_, sl) =>
    let n := sl.head.name
    if n == "" || known.contains n then none else
    match sheet.heads.idxOf? n with
    | some i => if sheet.rows.all (fun r => fitsFact sl.ty (r.getD i .blank)) && sheet.rows.any (fun r => r.getD i .blank != .blank) then some n else none
    | none => none

def tableOf (s0 : Set_) (sheet : Sheet) (shared cols : List (String × Json)) (words : Json) (also : List (String × Json)) (name group chain : List String) (keep : String) (want : List String) (all : Bool) : Except (List String) Json := do
  let one := fun {α} (x : Except String α) => (x.mapError fun e => [e] : Except (List String) α)
  let said := (cols ++ also).map fun p => (p.1, jsonText p.2)
  let numbered := !sheet.heads.any fun h => bare h == "row"
  let own := sheet.heads ++ (if numbered then ["row"] else []) ++ cols.map (·.1) ++ also.map (·.1) ++ (namedSlots s0).map (·.2.head.name)
  let duties := (namedSlots s0).filterMap fun p => if p.2.kind matches .duty .. then some p.2.head.name else none
  let fx := fun (what t : String) => (((((readFx t).map (Fx.duty duties ((namedSlots s0).filterMap fun p => if s0.c.prog.n ≤ p.1 then some p.2.head.name else none) sheet.heads)).bind (Fx.link sheet.others own))).mapError fun e => [s!"{what}: {t}: {e}"] : Except (List String) Fx)
  -- the number of a row is a column too, unless the file has one with that name
  let sheet := if numbered then { sheet with heads := sheet.heads ++ ["row"], rows := sheet.rows.mapIdx fun i r => r ++ List.replicate (sheet.heads.length - r.length) Cell.blank ++ [Cell.num (i + 1)] } else sheet
  -- without a law, what is asked for may be a formula
  let (want, also) :=
    let mine := want.filter fun w => !(cols.any (·.1 == w) || also.any (·.1 == w)) && (match readFx w with | .ok f => f.gathers || (f matches .call "total" .. | .call "number" ..) | _ => false)
    (want.filter fun w => !mine.contains w, also ++ mine.map fun w => (w, Json.str w))
  let cols ← cols.mapM fun (k, v) => return (k, ← fx k (jsonText v))
  let slots := namedSlots s0
  let isFact := fun (k : String) => slots.any fun p => p.2.head.name == k
  -- columns of one's own that look at the row before, such as a rate that is written only once: they are worked out row by row, before anything else
  let mine := cols.filter fun p => !isFact p.1 && !p.2.gathers
  let inRow := fun (n : String) => sheet.heads.any (fun h => bare h == bare n) || mine.any (·.1 == n)
  let back := (mine.filter fun p => p.2.columns.any fun n => (lower n).startsWith "before." && inRow (n.drop 7).toString).map (·.1)
  let start := sheet
  let allFx := cols.map (·.2) ++ also.filterMap fun p => (fx "" (jsonText p.2)).toOption
  -- `before.x` has to be something: a column, a conclusion or a formula
  let known := sheet.heads ++ slots.map (·.2.head.name) ++ cols.map (·.1) ++ also.map (·.1)
  for (k, f) in cols do
    for n in f.columns do
      if (lower n).startsWith "before." && !known.any fun h => bare h == bare (n.drop 7).toString then
        throw [s!"{k}: {n}: there is no column, fact or conclusion {n.drop 7}. For the value of {k} itself in the row before, write before.{k}"]
  -- a column of one's own that only needs the row itself becomes a column of the table; the other formulas are put in where they are named
  let mut alone : List String := []
  for _ in mine do
    let have_ := alone
    alone := (mine.filter fun p => p.2.columns.all fun n => sheet.heads.any (fun h => bare h == bare n) || have_.contains n || !(cols.any (·.1 == n) || slots.any (·.2.head.name == n))).map (·.1)
  let made := alone
  let cols := cols.map fun (k, f) => (k, f.fill (cols.filter fun p => p.1 != k && !back.contains p.1 && !made.contains p.1) sheet.heads)
  -- a name that is no fact of the law is a column of its own, for the other formulas
  let helpers := cols.filter fun p => !isFact p.1
  let cols := cols.filter fun p => isFact p.1
  -- without a fact there is still something to count, if a formula asks for it
  let lawless := s0.c.prog.n = 0
  let also := if lawless && group.isEmpty && also.isEmpty && !helpers.isEmpty && !(helpers.any fun p => p.2.gathers) then helpers.map fun p => (p.1, Json.str s!"\"{p.1}\"") else also
  if cols.isEmpty && also.isEmpty && !(helpers.any fun p => p.2.gathers) then
    if lawless && group.isEmpty then throw ["say what to count or add up, for example \"also\": {\"people\": \"distinct(name)\", \"paid\": \"sum(amount)\"}"]
    if !lawless then
      match helpers.find? fun p => (nearest p.1 slots).isSome with
      | some p => throw [noSuchFact s0 p.1]
      | none =>
        let facts := (slots.take s0.c.prog.n).map (·.2.head.name)
        let like := ((slots.take s0.c.prog.n).find? fun p => p.2.ty == .money || (p.2.ty matches .unit _)).map (·.2.head.name) |>.getD (facts.headD "")
        let mine := ((helpers.filter fun p => !group.contains p.1).headD (helpers.headD ("", .lit .blank))).1
        throw [s!"none of these columns gives a fact of the law. Its facts are: {String.intercalate ", " facts}. Give at least one of them a formula, for example \"{like}\": \"{if group.isEmpty then mine else s!"sum({mine})"}\""]
  -- what looks at several rows is worked out for each group and not for each row
  let (wide, helpers) := helpers.partition fun p => p.2.gathers
  -- a column of one's own that speaks of a conclusion is worked out beside the conclusions
  let mut lateNames : List String := []
  for _ in helpers do
    let sofar := lateNames
    lateNames := (helpers.filter fun p => !back.contains p.1 && p.2.columns.any fun n => sofar.contains n ||
      (!(sheet.heads.any fun h => bare h == bare n) && !helpers.any (·.1 == n) && slots.any fun q => q.2.head.name == ((n.splitOn " broken").headD n))).map (·.1)
  let lateOnes := helpers.filter fun p => lateNames.contains p.1
  let helpers := helpers.filter fun p => !lateNames.contains p.1
  -- a column of one's own that is asked for in a group of rows is added up
  let summed := if group.isEmpty then [] else helpers.filter fun p => want.contains p.1 || (want.isEmpty && lawless && also.isEmpty && wide.isEmpty && !group.contains p.1)
  let strange := shared.filter fun p => !isFact p.1
  let shared := shared.filter fun p => isFact p.1
  let mut sheet := sheet
  -- each after those that it uses
  let mut todo := helpers
  let mut inOrder : List (String × Fx) := []
  for _ in helpers do
    match todo.find? fun p => !todo.any fun q => q.1 != p.1 && p.2.columns.any fun n => bare n == bare q.1 with
    | some p => inOrder := inOrder ++ [p]; todo := todo.filter (·.1 != p.1)
    | none => break
  let rowChain ← chain.mapM (fx "chain")
  for (k, f) in inOrder ++ todo do
    let sh := sheet
    if back.contains k then
      let heads := sh.heads ++ (sh.heads ++ [k]).map ("before." ++ ·)
      let mut seen : List (String × List Cell) := []
      let mut out : List (List Cell) := []
      for (r, i) in sh.rows.zipIdx do
        let r := r ++ List.replicate (sh.heads.length - r.length) Cell.blank
        let link ← rowChain.mapM fun c => (c.eval sh [r]).mapError fun e => [s!"row {i + 1}: chain: {e}"]
        let link := String.intercalate "\t" (link.map Cell.show)
        let old := (seen.lookup link).getD (List.replicate (sh.heads.length + 1) Cell.blank)
        let v ← (f.eval { sh with heads } [r ++ old]).mapError fun e => [s!"row {i + 1}: {k}: {e}"]
        seen := (link, r ++ [v]) :: seen.filter (·.1 != link)
        out := (r ++ [v]) :: out
      sheet := { sh with heads := sh.heads ++ [k], rows := out.reverse }
      continue
    let f := f.ready sh true
    let vals ← sh.rows.zipIdx.mapM fun (r, i) => (f.eval sh [r]).mapError fun e => [s!"row {i + 1}: {k}: {e}"]
    sheet := { sh with heads := sh.heads ++ [k], rows := (sh.rows.zip vals).map fun (r, v) => r ++ List.replicate (sh.heads.length - r.length) Cell.blank ++ [v] }
  let also ← also.mapM fun (k, v) => return (k, ← fx k (jsonText v))
  let also := also ++ lateOnes.filter fun p => !also.any (·.1 == p.1)
  -- the one that no other uses comes first and sorts the cases
  let (top, under) := also.partition fun p => !also.any fun q => q.1 != p.1 && q.2.columns.contains p.1
  let known := sheet.heads ++ slots.map (·.2.head.name)
  let written := top ++ under
  let also := (top ++ under).map fun (k, f) => (k, f.fill (also.filter (·.1 != k) ++ wide.filter (·.1 != k)) known)
  let also := also ++ (summed.filter fun p => !also.any (·.1 == p.1)).map (fun p => (p.1, Fx.call "sum" [.col p.1] none)) ++ wide.filter fun p => (cols.isEmpty || lawless || want.contains p.1) && !also.any (·.1 == p.1)
  -- the whole table is one case if a formula looks at several rows and nothing says how to group them
  let whole := group.any (fun g => ["all", "none", "everything", "1"].contains (lower g)) || (group.isEmpty && (cols ++ also).any fun p => p.2.gathers)
  let group := if whole then [] else group
  -- a group may be named after a fact that a formula gives for each row
  let byFact := fun (f : Fx) => f.fill (cols.filter fun p => !p.2.gathers) sheet.heads
  let group := (← group.mapM (fx "group")).map byFact
  let name := (← name.mapM (fx "name")).map byFact
  let chain ← chain.mapM (fx "chain")
  let keep := unquoted sheet.heads keep
  let rows ← if keep == "" then pure sheet.rows else do
    let c := (← fx "keep" keep).ready sheet true
    sheet.rows.filterM fun r => return (← one (c.eval sheet [r])).isYes
  if rows.isEmpty then throw [if keep == "" then "the table has no rows" else s!"no rows are left: nothing in the table is {keep}"]
  let unreadNote := typedIn start allFx ++ unread { start with rows := rows.take 5000 } allFx
  -- a column that nobody looked at can hold what decides a case, such as a second break
  let looked := ((allFx ++ group ++ name ++ chain).flatMap Fx.columns ++ (match readFx keep with | .ok f => f.columns | .error _ => [])).map bare
  let idle := start.heads.filter fun h => !(numbered && h == "row") && !looked.contains (bare h) && !looked.contains ("before" ++ bare h) && (sheet.heads.idxOf? h).any fun i => rows.any fun r => r.getD i .blank != .blank
  -- a first column with another entry in every row only names the rows
  let idle := idle.filter fun h => !(start.heads.head? == some h && ((rows.map fun r => (r.getD 0 .blank).show).eraseDupsBy (· == ·)).length == rows.length)
  let unreadNote := (if lawless || idle.isEmpty then [] else [s!"no formula looks at {if idle.length == 1 then "this column" else "these columns"} of the file: {String.intercalate ", " ((idle.take 8).map fun h =>
    let empty := match sheet.heads.idxOf? h with | some i => (rows.filter fun r => r.getD i .blank == .blank).length | none => 0
    if empty = 0 then h else s!"{h} (blank in {empty} of {rows.length} rows)")}{if idle.length > 8 then s!" and {idle.length - 8} more" else ""}. Does what is in {if idle.length == 1 then "it" else "them"} matter to a fact of the law?"]) ++ unreadNote
  -- if the facts are different from row to row, each row is a case, and a sum or a count among the formulas is one over the cases
  let differs := fun (p : String × Fx) => match p.2.eval sheet rows with | .error _ => true | .ok _ => false
  let rowsAsCases := whole && group.isEmpty && !(cols.any fun p => p.2.gathers) && (if lawless then also.any fun p => !p.2.gathers && differs p else cols.any differs)
  let whole := whole && !rowsAsCases
  let (over, also) := if rowsAsCases then also.partition fun p => p.2.gathers else ([], also)
  sheet := { sheet with rows }
  let ties := ((helpers ++ wide ++ cols ++ also ++ over).flatMap fun p => p.2.running.map fun (c, x) => (p.1, x, sameDay { sheet with rows := rows.take 5000 } c x)).filter fun p => p.2.2 > 0
  let ties := (ties.foldl (init := ([] : List (String × String × Nat))) fun l p => if l.any (·.2 == p.2) then l else l ++ [p]).map fun (k, x, n) =>
    s!"{k}: in {n} rows this total also counts rows further down in the file with the same {x}. If the rows are in the order in which things happened and only what came up to the row itself should count, write: {x} <= this.{x} and row <= this.row"
  -- groups in the order of their first row
  let groupBy := group.map (Fx.ready sheet true)
  let keyed ← rows.mapM fun r => return ((← groupBy.mapM fun g => one (g.eval sheet [r])).map Cell.show, r)
  let groups : List (List String × List (List Cell)) := if whole then [(["the whole table"], rows)] else if group.isEmpty then keyed.mapIdx fun i p => ([toString (i + 1)], [p.2]) else

    let byKey := keyed.foldr (init := (∅ : Std.HashMap String (List (List Cell)))) fun (k, r) m => m.alter (String.intercalate "\t" k) fun l => some (r :: l.getD [])
    ((keyed.foldl (init := (([] : List (List String)), (∅ : Std.HashSet String))) fun (l, seen) (k, _) => let t := String.intercalate "\t" k; if seen.contains t then (l, seen) else (k :: l, seen.insert t)).1.reverse).map fun k => (k, byKey.getD (String.intercalate "\t" k) [])
  -- a sum or a count that speaks of what a whole group comes to goes over the groups: count(1 if short > 0)
  let inSheet := fun (n : String) => sheet.heads.any fun h => bare h == bare n
  let ofCase := fun (n : String) => !inSheet n && (also.any (·.1 == n) || wide.any (·.1 == n) || cols.any (·.1 == n) || slots.any (·.2.head.name == n))
  let same := fun (n : String) => match sheet.heads.findIdx? (fun h => bare h == bare n) with
    | none => true
    | some i => groups.all fun (_, rs) => match rs with | [] => true | r :: rs => rs.all fun x => (x.getD i .blank).same (r.getD i .blank)
  let (byCase, also) := if whole || group.isEmpty then ([], also) else
    let (yes, _) := written.partition fun p => p.2.overGroups ofCase && p.2.columns.all same
    (yes, also.filter fun p => !yes.any (·.1 == p.1))
  let also := also ++ wide.filter fun p => !also.any (·.1 == p.1) && byCase.any fun q => q.2.columns.contains p.1
  let over := over ++ byCase.map fun (k, f) => (k, f.fill (byCase.filter (·.1 != k)) (sheet.heads ++ also.map (·.1)))
  let ts ← if cols.isEmpty || lawless then pure [] else one (targets s0 (want.filter fun w => !(also.any (·.1 == w) || over.any (·.1 == w) || wide.any (·.1 == w) || helpers.any (·.1 == w))))
  let tyOf := fun (t : Nat) => match (s0.c.slots.getD t default).kind with | .duty .. => Ty.yesno | _ => (s0.c.slots.getD t default).ty
  -- the conclusions that a formula names are worked out too
  let named := ((also ++ over ++ cols).flatMap fun p => (p.2.columns.filter fun n => (lower n).startsWith "before." || also.any (·.1 == p.1) || over.any (·.1 == p.1)).map fun n => if (lower n).startsWith "before." then (n.drop 7).toString else n).filterMap fun n => if sheet.heads.any fun h => bare h == bare n then none else (slots.find? fun p => s0.c.prog.n ≤ p.1 && p.2.head.name == n).map (·.1)
  let every := (ts ++ named).eraseDups
  let everyName := every.map fun t => (s0.c.slots.getD t default).head.name
  let plain := sheet
  let colsReady := cols.map fun (k, f) => (k, match f with | .col .. => f | _ => f.ready plain true)
  let alsoReady := also.map fun (k, f) => (k, f.ready plain false)
  let nameReady := name.map (Fx.ready plain true)
  -- one case: what is wrong with it, or the case with all that is known of it, and its first row
  let work : List (String × Cell) → List String × List (List Cell) → Except (List String) (Case × List (String × Cell) × List Cell) := fun old (key, rs) => do
    let here : Sheet := { plain with heads := plain.heads ++ old.map ("before." ++ ·.1), rows := plain.rows }
    let rs := rs.map fun r => r ++ List.replicate (plain.heads.length - r.length) Cell.blank ++ old.map (·.2)
    let label := match nameReady.mapM fun n => n.eval here rs with
      | .ok (c :: cs) => String.intercalate ", " ((c :: cs).map Cell.show)
      | _ => if whole then "the whole table" else if group.isEmpty then (match rs with | (Cell.text t :: _) :: _ => t | _ => s!"row {key.headD ""}") else String.intercalate ", " key
    let got := colsReady.map fun (k, f) => (do
      -- "no" as the answer to a yes-or-no question is no column, even if one with the numbers of the lines has that name
      let plainWord := (match f with | .col w false => ["yes", "no"].contains (lower w) | _ => false) && slots.any fun p => p.2.head.name == k && p.2.ty == Ty.yesno
      let c ← if plainWord then pure (match f with | .col w _ => Cell.text (lower w) | _ => Cell.blank) else f.eval here rs
      let c := match (words.getObjValD k).getObjVal? c.show with | .ok v => readCell (jsonText v) | .error _ => c
      let ty : Ty := match slots.find? (fun (p : Nat × Slot) => p.2.head.name == k) with | some (_, sl) => sl.ty | none => Ty.yesno
      return (k, if c == Cell.blank then Json.null else Json.str ((c.toCent ty).asFact ty), c.toCent ty != c) : Except String (String × Json × Bool)).mapError fun e => s!"{label}: {k}: {e}{lineByLine said k e}"
    let errs := got.filterMap fun | .error e => some e | _ => none
    if !errs.isEmpty then throw errs
    let facts := shared.filter (fun p => !cols.any (·.1 == p.1)) ++ got.filterMap fun | .ok (k, v, _) => some (k, v) | _ => none
    let rounded := got.filterMap fun | .ok (k, _, true) => some k | _ => none
    match prepare s0 facts with
    | .error es => throw (es.map (s!"{label}: " ++ ·))
    | .ok (s, known) =>
      let a := mkAsked s known
      match a.impossible with
      | some e => throw [s!"{label}: {match e.getObjVal? "error" with | .ok (.str t) => t | _ => "these facts cannot all be right"}"]
      | none =>
        let a := a.pinned (every.map fun t => match (a.slot t).kind with | .duty _ _ _ _ b => b | _ => t)
        let vals := every.map fun t => (t, (a.range (match (a.slot t).kind with | .duty _ _ _ _ b => b | _ => t)).iv)
        let more := vals.map fun (t, iv) => cellOf (tyOf t) iv
        -- names of the case first: its facts, the conclusions, and what was worked out beside them so far
        let mut names := facts.map (·.1) ++ everyName
        let mut front := facts.map (fun p => if p.2.isNull then Cell.blank else readCell (jsonText p.2)) ++ more
        let mut done : List (String × Cell) := []
        let mut bad : List String := []
        -- a formula over a conclusion that is still open is open too: max(0, x) must not make nothing of it. A yes or no is tried both ways
        let mut hang : List String := (vals.zip everyName).filterMap fun ((t, iv), n) => if iv.isPoint.isSome || a.mute t == "silent" || a.mute t == "contradiction" then none else some n
        let ends := vals.map fun (t, iv) => match iv.isPoint, iv.lo, iv.hi with
          | none, some l, some h => if h - l == 1 then some (cellOf (tyOf t) (.point l), cellOf (tyOf t) (.point h)) else none
          | _, _, _ => none
        for (k, f) in alsoReady do
          let reads := hang.filter fun n => f.columns.contains n || f.columns.contains (n ++ " broken")
          let evalOn := fun (front : List Cell) => f.eval { here with heads := names ++ here.heads, rows := if f.near then here.rows.map (List.replicate names.length Cell.blank ++ ·) else [] } (rs.map (front ++ ·))
          match evalOn front with
          | .ok c =>
            let same := match reads with
              | [n] => match (everyName.idxOf? n).bind fun i => (ends.getD i none).map fun e => (facts.length + i, e) with
                | some (at_, l, h) => match evalOn (front.set at_ l), evalOn (front.set at_ h) with | .ok x, .ok y => if x == y then some x else none | _, _ => none
                | none => none
              | _ => none
            let c := if reads.isEmpty then c else same.getD .blank
            if !reads.isEmpty && same.isNone then hang := k :: hang
            let c := match c with | .span m => .num (mkRat m 60) | c => c
            names := names ++ [k]; front := front ++ [c]; done := done ++ [(k, c)]
          | .error e => bad := bad ++ [s!"{label}: {k}: {e}{lineByLine said k e}"]
        let words := vals.filterMap fun (t, iv) => if iv.isPoint.isSome then none else
          let t' := match (a.slot t).kind with | .duty _ _ _ _ b => b | _ => t
          match a.mute t' with
          | "silent" => some (t, "the law does not say")
          | "contradiction" => some (t, "the law gives more than one answer")
          | _ => if (a.needs t' (a.range t').ends).isEmpty && (cone a.prog [t']).any fun v => match (a.slot v).kind with | .judge .. => a.prog.n ≤ v && (a.iv v).isPoint.isNone | _ => false then
              some (t, (if (tyOf t) == .yesno then "" else showIv (tyOf t) iv ++ ", ") ++ "left to a court") else none
        if !bad.isEmpty then throw bad
        return ({ name := label, facts, vals, values := vals.filter fun p => ts.contains p.1, words, also := done, rounded }, names.zip front, rs.headD [])
  -- a yes or no that is made up from the column of another fact is the caller's own reading, and often a wrong one
  let gives := fun (k : String) (n : String) => cols.find? fun (k2, g) => k2 != k && (match g with | .col c _ => bare n == bare c | _ => false) &&
    slots.any fun p => p.2.head.name == k2 && p.2.ty != .yesno && !(p.2.ty matches .choice _)
  let readings : List (Bool × String) := cols.filterMap fun (k, f) => match slots.find? (fun p => p.2.head.name == k) with
    | some (_, sl) => if sl.ty != .yesno || (f matches .col ..) then none else
        (f.columns.findSome? (gives k)).map fun (k2, _) =>
          (f.columns.all fun n => (gives k n).isSome, s!"{k} is your own reading of a column that already gives {k2}. {match sl.kind with | .fact _ ask => if ask == "" then "" else s!"It asks: {ask} " | _ => ""}")
    | none => none
  -- nothing else speaks for it: then it is not taken as a fact without more
  let made := (readings.filter (·.1)).map (·.2)
  if !made.isEmpty then
    throw (made.map fun t => t ++ "The law compares the numbers itself. If the question answers this for all rows, give it in `facts`; if nothing says it, leave it out. Only if the column really tells it, make a column of your own name with the formula and give that column here.")
  let mut cases : List Case := []
  let mut bad : List String := []
  let mut known_ : List (List (String × Cell) × List Cell) := []
  -- what the last case with the same `chain` came to, for `before.`
  let mut last : List (List String × List (String × Cell)) := []
  let inTurn := groups.length < 40 || (cols ++ also ++ over).any (fun p => p.2.columns.any fun n => (lower n).startsWith "before.") || (group ++ name).any fun f => f.columns.any fun n => (lower n).startsWith "before."
  for (key, rs) in if inTurn then groups else groups.take 10 do
    let link := match chain.mapM fun c => c.eval plain rs with | .ok l => l.map Cell.show | .error _ => []
    match work ((last.lookup link).getD []) (key, rs) with
    | .error es => bad := bad ++ es
    | .ok (c, all_, row) =>
      last := (link, all_) :: last.filter (·.1 != link)
      cases := c :: cases
      known_ := (all_, row) :: known_
    if bad.length > 8 then break
  -- many cases that do not depend on each other are worked out side by side
  if !inTurn && bad.length ≤ 8 then
    let rest := (groups.drop 10).toArray
    let n := 32
    let tasks := (List.range n).map fun i => Task.spawn fun _ => ((rest.extract (rest.size * i / n) (rest.size * (i + 1) / n)).toList.map (work []))
    for t in tasks do
      for r in t.get do
        match r with
        | .error es => bad := bad ++ es
        | .ok (c, all_, row) => cases := c :: cases; known_ := (all_, row) :: known_
  cases := cases.reverse
  known_ := known_.reverse
  -- the sums and counts over the cases
  let mut overall : List (String × Cell) := []
  let mut openNotes : List String := []
  let openIn := fun (n : String) => match (every.zip everyName).find? fun p => p.2 == n || p.2 ++ " broken" == n with
    | some (t, _) => (cases.filter fun c => (c.vals.lookup t).any fun iv => iv.isPoint.isNone).length
    | none => 0
  if bad.isEmpty then
    let heads := (known_.headD ([], [])).1.map (·.1) ++ plain.heads
    let sh : Sheet := { plain with heads, rows := known_.map fun (all_, row) => all_.map (·.2) ++ row }
    for (k, f) in over do
      let unsettled := (f.fill also (sheet.heads ++ everyName)).columns.eraseDups.filter fun n => 0 < openIn n
      let which := String.intercalate " and " (unsettled.map fun n => s!"{n} is not settled in {openIn n} of {cases.length} cases")
      match f.eval sh sh.rows with
      | .ok c =>
        overall := overall ++ [(k, match c with | .span m => .num (mkRat m 60) | c => c)]
        if !unsettled.isEmpty then openNotes := openNotes ++ [s!"{k} leaves cases out: {which}. The TOTAL of the conclusion itself has the range"]
      | .error e =>
        if unsettled.isEmpty then bad := bad ++ [s!"{k}, over all cases: {e}"] else
          openNotes := openNotes ++ [s!"{k} cannot be worked out yet: {which}. The TOTAL of the conclusion itself has the range"]
  if !bad.isEmpty then throw (bad.take 3 ++ (if bad.length > 3 then ["and more like these"] else []))
  let blanks := cols.filterMap fun (k, _) => match (cases.filter fun c => (c.facts.lookup k).any Json.isNull).length with
    | 0 => none
    | n => some s!"{k} came out blank in {n} of {cases.length} cases, so it counts as not known there. If a blank cell means something, say so in the formula: blank(…, 0) or blank(…, no)"
  let rounds := cols.filterMap fun (k, _) => match (cases.filter fun c => c.rounded.contains k).length with
    | 0 => none
    | n =>
      let unit := if slots.any fun p => p.2.head.name == k && p.2.ty == .money then "cent" else "minute"
      some s!"{k} was finer than a {unit} in {n} of {cases.length} cases and was rounded to the nearest {unit}. If every fraction counts, add up a formula of your own in `also`"
  let own := if lawless && !sheet.rows.isEmpty then ["no law was applied: these are the results of your formulas alone. If the question turns on what the law says, find the law with `laws` and {\"search\": \"…\"}, and give its name here as `law`: then its exceptions and limits are applied to every row"] else []
  let notes := own ++ (readings.map fun p => p.2 ++ "Leave it out unless the file or the person says so") ++ openNotes ++ blanks ++ rounds ++ ties ++ unreadNote ++ (if strange.isEmpty then [] else [s!"not used, because this law has no such fact: {String.intercalate ", " (strange.map (·.1))}"])
  let slotOf := fun (t : Nat) => s0.c.slots.getD t default
  -- a formula speaks of money if one of the conclusions or facts in it does
  let isMoney := fun (f : Fx) => !(f matches .call "count" ..) && f.columns.any fun n => slots.any (fun p => p.2.head.name == n && p.2.ty == .money) || cols.any fun (k, g) => g.columns.any (fun m => bare m == bare n) && slots.any fun p => p.2.head.name == k && p.2.ty == .money
  let money := also.map fun (k, f) => (k, isMoney f)
  let overTotals := overall.map fun (k, c) => obj [("name", k), ("phrase", "over all cases"), ("say", showCell (match over.lookup k with | some f => (isMoney f || f.columns.any fun n => (money.lookup n).getD false) && !(f matches .call "distinct" ..) | none => false) c)]
  let cellWeight := fun (c : Cell) => (match c with | .num q => (q * 1000).floor | .blank => 1 | .text s => if ["no", "false", ""].contains (lower s) then 0 else 1 | _ => 1 : Int)
  let heading := fun (t : Nat) => match (slotOf t).kind with | .duty .. => (slotOf t).head.name ++ " broken" | _ => (slotOf t).head.name
  -- the first formula that is not nothing everywhere sorts the cases
  let key := (((also.filter fun p => !(p.2.near && p.2.flat)).map (·.1)).find? fun k => cases.any fun c => (c.also.lookup k).any fun x => cellWeight x != 0).getD ((also.map (·.1)).headD "")
  let weight : Case → Int := fun c => match c.also.lookup key with | some x => cellWeight x | none => c.values.foldl (init := (0 : Int)) fun n (_, iv) => if n != 0 then n else match iv.isPoint with | some x => x | none => 1
  let byDay := 1 < cases.length && cases.all fun c => (readCell c.name) matches .date _
  let span := fun (names : List String) => if !byDay || names.isEmpty then "" else
    s!" (the first {names.foldl (fun a b => if b < a then b else a) (names.headD "")}, the last {names.foldl (fun a b => if a < b then b else a) (names.headD "")})"
  -- an amount beside a yes or no: how much of it falls on the cases with a yes
  let yeses := (ts.filter fun t => tyOf t matches .yesno).take 4
  let split := fun (amount : Case → Option Rat) (show_ : Rat → String) (self : Option Nat) => (yeses.filter (some · != self)).filterMap fun y =>
    let rows := cases.filterMap fun c => (amount c).bind fun q => ((c.values.lookup y).bind Iv.isPoint).map fun v => (q, v)
    let on := rows.filter (·.2 ≥ 1)
    let more := fun (l : List (Rat × Int)) => (l.filter (·.1 != 0)).length
    if rows.length != cases.length || on.isEmpty || more on == more rows then none else some s!"where {heading y} is yes: {show_ ((on.map (·.1)).foldl (· + ·) 0)}"
  let sums := ts.map fun t =>
    let ivs := cases.filterMap fun c => (c.values.lookup t).map fun iv => (c.name, iv)
    let known := ivs.filterMap fun (n, iv) => iv.isPoint.map fun x => (n, x)
    let open_ := ivs.length - known.length
    let ty := tyOf t
    let parts : List String := match ty with
      | .yesno => [s!"yes in {(known.filter (·.2 ≥ 1)).length}, no in {(known.filter (·.2 ≤ 0)).length}"]
      | .choice os => os.mapIdx (fun i o => ((known.filter (·.2 == (i : Int))).length, o)) |>.filter (·.1 > 0) |>.map fun (n, o) => s!"{o} in {n}"
      | .date => if known.isEmpty then [] else [s!"first {showDate (known.foldl (fun a x => min a x.2) (known.headD ("", 0)).2)}, last {showDate (known.foldl (fun a x => max a x.2) (known.headD ("", 0)).2)}"]
      | ty =>
        let lo := ivs.foldl (fun n (_, iv) => n + (iv.lo.getD 0)) 0
        let hi := ivs.foldl (init := some (0 : Int)) fun n (_, iv) => match n, iv.hi with | some n, some h => some (n + h) | _, _ => none
        let more := known.filter (·.2 > 0)
        [(if some lo == hi then s!"{showVal ty lo} in all" else match hi with | some h => s!"between {showVal ty lo} and {showVal ty h} in all" | none => s!"at least {showVal ty lo} in all"), s!"more than nothing in {more.length}{span (more.map (·.1))}"] ++
          split (fun c => ((c.values.lookup t).bind Iv.isPoint).map fun x => (x : Rat)) (fun q => showVal ty q.floor) (some t)
    obj [("name", heading t), ("phrase", (slotOf t).head.pos), ("element", match (slotOf t).elem with | some i => Json.str i.title | none => Json.null), ("say", String.intercalate "; " (parts ++ if open_ > 0 then [s!"not settled in {open_}"] else []))]
  let flat := (also.filter fun p => p.2.near && p.2.flat).map (·.1)
  let extra := money.map fun (k, m) =>
    let cs := cases.filterMap fun c => c.also.lookup k
    let yesOf := fun (f : Cell → Bool) => (cases.filter fun c => (c.also.lookup k).any f).map (·.name)
    if flat.contains k then obj [("name", k), ("phrase", "over the whole file"), ("say", showCell m (cs.headD .blank))] else
    let most := (cases.filterMap fun c => match c.also.lookup k with | some (.num q) => some (c.name, q) | _ => none).foldl (init := (none : Option (String × Rat))) fun a b => match a with | none => some b | some x => if x.2 < b.2 then some b else a
    let ns := cs.filterMap fun | .num q => some q | _ => none
    let open_ := (cs.filter (· == .blank)).length
    obj [("name", k), ("say", (if open_ > 0 && !cols.isEmpty then s!"NOT SETTLED YET, {open_} of {cases.length} cases are open; the others: " else "") ++ String.intercalate "; " ((if ns.isEmpty then [s!"yes in {(cs.filter Cell.isYes).length}{span (yesOf Cell.isYes)}"] else [s!"{showCell m (.num (ns.foldl (· + ·) 0))} in all", s!"more than nothing in {(ns.filter (0 < ·)).length}{span (yesOf fun | .num q => decide (0 < q) | _ => false)}"] ++ (match most with | some (n, q) => if 0 < q && 1 < cases.length then [s!"the most {showCell m (.num q)} ({n})"] else [] | none => []) ++
      (if ns.any (· < 0) then [s!"less than nothing in {(ns.filter (· < 0)).length} (the positive ones alone: {showCell m (.num ((ns.filter (0 < ·)).foldl (· + ·) 0))})"] else []) ++
        (if ns.isEmpty then [] else split (fun c => match c.also.lookup k with | some (.num q) => some q | _ => none) (fun q => showCell m (.num q)) none)) ++ if open_ > 0 then [s!"not settled in {open_}"] else []))]
  let sorted := cases.mergeSort fun a b => weight a ≥ weight b
  let shown := if all then cases else (sorted.filter fun c => weight c != 0).take 60
  -- days are read in their order, and what is asked is often the first of them
  let shown := if byDay then shown.mergeSort fun a b => a.name ≤ b.name else shown
  let hidden := (if all then [] else cases.filter fun c => weight c == 0)
  let left := cases.length - shown.length - hidden.length
  let line := fun (c : Case) => obj [("name", c.name), ("values", arr (((c.also.filter fun p => !flat.contains p.1).map fun (k, x) => obj [("name", k), ("say", showCell ((money.lookup k).getD false) x)]) ++ c.values.map fun (t, iv) => obj [("name", heading t), ("say", match c.words.lookup t, (slotOf t).kind, iv.isPoint with | some w, _, _ => w | _, .duty .., none => "open" | _, _, _ => showIv (tyOf t) iv)]))]
  -- one case in full, so that the reading of the columns can be checked and the provisions can be quoted
  let model := sorted.headD default
  let whole := ask s0 model.facts want true false
  -- why some cases are open: the facts to give first
  let openCase := cases.find? fun c => c.values.any fun (t, iv) => iv.isPoint.isNone && (c.words.lookup t).isNone
  let missing := match openCase with
    | none => []
    | some c => ((a (if c.name == model.name then whole else ask s0 c.facts want true false) "answers").flatMap fun x => a x "needs").foldl (init := ([] : List Json)) fun l n => if l.any (fun m => s m "name" == s n "name") then l else l ++ [n]
  let notes := notes ++ (if missing.isEmpty then [] else [s!"some cases are not settled, because these facts are not given: {String.intercalate "; " ((missing.take 5).map fun n => s!"{s n "name"}{if s n "ask" == "" then "" else s!" ({s n "ask"})"}")}. Give them in `facts` if they are the same for all, or in `columns`{match (a whole "answers").flatMap fun x => a x "shortcuts" with | [] => "" | c :: _ => s!". If it is settled for a row already whether {s c "phrase"}, give {s c "name"} (yes or no, or a column) in place of {String.intercalate ", " (strs (a c "instead_of"))}"}"])
  let used := (a whole "answers").flatMap fun x => (a x "steps").flatMap fun st => (a st "clauses").filterMap fun c => if s c "status" == "applies" then some s!"{s c "pin"} {s (o c "source") "title"}{quoteWords c}" else none
  return obj [("laws", arr (s0.docs.map lawHead)), ("rows", (rows.length : Json)), ("count", (cases.length : Json)), ("totals", arr (overTotals ++ extra ++ sums)), ("cases", arr (shown.map line)),
    ("nothing", arr (hidden.map fun c => Json.str c.name)), ("left", if left = 0 then Json.null else (left : Json)), ("model", obj [("name", model.name), ("facts", whole.getObjValD "facts"), ("answers", arr ((a whole "answers").map fun x => obj [("say", x.getObjValD "say"), ("needs", x.getObjValD "needs")]))]),
    ("notes", some? (notes.map Json.str)), ("provisions", some? (used.eraseDups.map Json.str)), ("omits", whole.getObjValD "omits")]

/-- The lines of a table as the events of a plan. `row` is an event in which formulas over the columns stand for the values. -/
def eventsOf (sheet : Sheet) (row : Json) (keep : String) : Except (List String) (List Json) := do
  let fx := fun (what t : String) => ((readFx t).mapError fun e => [s!"{what}: {t}: {e}"] : Except (List String) Fx)
  let entries := fun (k : String) => (match row.getObjVal? k with
    | .ok (.obj m) => m.toList.mapM fun (n, v) => return (n, ← fx n (jsonText v))
    | _ => .ok [] : Except (List String) (List (String × Fx)))
  let on ← match row.getObjVal? "on" with
    | .ok d => fx "on" (jsonText d)
    | _ => throw ["say in `row` which column has the day, for example {\"on\": \"date\", \"what\": \"name\", \"add\": {\"losses_90\": \"people\"}}"]
  let what ← match row.getObjVal? "what" with | .ok l => (fx "what" (jsonText l)).map some | _ => pure none
  let add ← entries "add"
  let set ← entries "set"
  let keep := unquoted sheet.heads keep
  let rows ← if keep == "" then pure sheet.rows else do
    let c ← fx "keep" keep
    sheet.rows.filterM fun r => return (← (c.eval sheet [r]).mapError fun e => [s!"keep: {e}"]).isYes
  let sheet := { sheet with rows }
  let made ← rows.zipIdx.mapM fun (r, i) => do
    let one := fun (k : String) (f : Fx) => ((f.eval sheet [r]).mapError fun e => [s!"row {i + 1}: {k}: {e}"] : Except (List String) Cell)
    let vals := fun (l : List (String × Fx)) (zero : Bool) => (l.filterMapM fun (k, f) => do
      let c ← one k f
      return if c == .blank || (zero && c == .num 0) then none else some (k, Json.str c.show) : Except (List String) (List (String × Json)))
    let day ← one "on" on
    let day := day.day
    if !(day matches .date _) then throw [s!"row {i + 1}: on: {if day == .blank then "there is no day" else s!"{day.show} is no day"}"]
    let add ← vals add true
    let set ← vals set false
    let what ← match what with | some f => do pure (← one "what" f).show | none => pure s!"row {i + 1}"
    return if add.isEmpty && set.isEmpty then none else some (obj ([("on", Json.str day.show), ("what", Json.str what)] ++
      (if add.isEmpty then [] else [("add", obj add)]) ++ if set.isEmpty then [] else [("set", obj set)]))
  return made.filterMap id

def tableText (j : Json) : String :=
  if has j "error" then lines (errText j) else
  let row := fun (c : Json) => s!"- {s c "name"}: {String.intercalate "; " ((a c "values").map fun v => s!"{s v "name"} {s v "say"}")}"
  lines ([s!"TABLE  {s j "rows"} rows, {s j "count"} cases, each worked out by itself."] ++
    (if has j "guessed" then [s!"GUESSED  All of this is right only if these guesses are: {String.intercalate ", " (strs (a j "guessed"))}. If the person said it, give it under `facts`."] else []) ++ usualText j ++ bullets "NOTE  " (strs (a j "notes")) ++
    (a j "totals").map (fun t => s!"TOTAL  {s t "name"}{if has t "phrase" then s!" ({s t "phrase"}{if has t "element" then "; " ++ s t "element" else ""})" else ""}: {s t "say"}.") ++
    (if (a j "cases").isEmpty then [] else "Cases:" :: (a j "cases").map row) ++
    (if has j "left" then [s!"and {s j "left"} more; send \"all\": true to see every case"] else []) ++
    (if (a j "nothing").isEmpty then [] else [s!"Nothing (no, or $0) in the other {(a j "nothing").length}: {String.intercalate ", " ((strs (a j "nothing")).take 60)}{if (a j "nothing").length > 60 then ", …" else ""}"])) ++
  let m := o j "model"
  "\n\n" ++ lines ([s!"Check that the columns were read as you meant. {s m "name"}: {String.intercalate "; " ((a m "facts").map fun f => s!"{s f "name"} = {s f "value"}")}."] ++
    bullets "  so " ((a m "answers").map fun x => s x "say" ++ ".") ++
    ["Provisions that decide it:"] ++ bullets "- " (strs (a j "provisions")) ++ omitText j)

end Eagle.Query

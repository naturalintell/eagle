import Eagle.Lang.Expr

/-!
# A whole law, in code and in prose

A `Law` is a list of items: sources and past cases, facts, rules with their exceptions, duties, questions for a
decision-maker with the precedents that bind them, claims to be checked, and questions people ask. This file writes a
law in both forms and reads both back. `Law.read_write` says that nothing is lost either way, for every law.
-/

namespace Eagle.Lang

/-- What kind of value a fact or a rule has. -/
inductive Ty where
  | yesno
  | unit (u : Unit_)
  | money
  | date
  /-- one of these, in this order -/
  | choice (opts : List String)
deriving DecidableEq, Repr, Inhabited

/-- What a clause gives: yes, no, an amount, or nothing of its own (it only switches other clauses off). -/
inductive Val where
  | yes
  | no
  | num (a : Num)
  | off
deriving DecidableEq, Repr, Inhabited

/-- A day of the calendar: year, month, day. -/
abbrev Day := Nat × Nat × Nat

/-- A provision, the words it is quoted by, and what it does. -/
structure Rule where
  pin : String
  src : String
  quote : String
  /-- the first day on which it is in force, if it was not always -/
  since : Option Day
  /-- the first day on which it is no longer in force, if there is one -/
  before : Option Day
  despite : List String
  val : Val
  cond : Option Cond
deriving DecidableEq, Repr, Inhabited

/-- A name in the law: how it is written in code, in prose, and in prose when it is "no". -/
structure Head where
  name : String
  pos : String
  neg : Option String
deriving DecidableEq, Repr, Inhabited

inductive Lit where
  | yes
  | no
  | opt (s : String)
  | num (u : Unit_) (n : Nat)
  | money (c : Nat)
deriving DecidableEq, Repr, Inhabited

/-- How a past case binds: its outcome is a floor for stronger cases, a ceiling for weaker ones, or both. -/
inductive Force where
  | both | floor | ceiling
deriving DecidableEq, Repr, Inhabited

/-- One line of a table: from that day on the value is this, until the next line begins or until `before`. -/
structure Entry where
  since : Day
  before : Option Day
  val : Lit
  pin : String
  src : String
  quote : String
deriving DecidableEq, Repr, Inhabited

/-- An amount in a schedule: written out, or a name that stands for one, such as a table of limits for each year. -/
inductive Amt where
  | cash (c : Nat)
  | name (x : String)
deriving DecidableEq, Repr, Inhabited

/-- One line of a schedule: over this limit, the first amount plus `p / q` of the excess. Without a first amount it begins with what
the lines before it add up to. -/
structure Band where
  over : Amt
  base : Option Amt
  p : Nat
  q : Nat
  pin : String
  src : String
  quote : String
deriving DecidableEq, Repr, Inhabited

structure Past where
  src : String
  at_ : List Lit
  out : Lit
  force : Force
deriving DecidableEq, Repr, Inhabited

/-- What a law gives or lays on somebody, beside duties. Each is there or not there in a situation, like a yes-or-no rule. -/
inductive Elem where
  | right | power | permission | exemption | penalty | effect | procedure | meaning
deriving DecidableEq, Repr, Inhabited

/-- Whether something is done under it: what the other side must do for a right, or what the holder may do. -/
def Elem.acts : Elem → Bool
  | .right | .power | .permission | .exemption => true
  | .penalty | .effect | .procedure | .meaning => false

inductive Item where
  /-- a statute or regulation -/
  | source (id title url file : String)
  /-- a decided case -/
  | decided (id title cite court : String) (y m d : Nat) (url file : String)
  /-- `over` is a number of days: the fact is then the total within any that many days -/
  | fact (h : Head) (ty : Ty) (over : Option Nat) (ask : String)
  /-- something always true of the facts -/
  | given (text : String) (c : Cond)
  /-- what is so unless somebody says otherwise: one value of one fact, which an answer names as assumed -/
  | usual (text : String) (c : Cond)
  | define (h : Head) (ty : Ty) (rules : List Rule) (dflt : Option Val)
  /-- a duty (`must = true`) or a prohibition; `act` says when the thing is done -/
  | duty (h : Head) (must : Bool) (act : Cond) (rules : List Rule) (dflt : Option Val)
  /-- a right, a power, … of `who`, against `toward`. `act` is what must be done for whoever has the right, or what the holder of a
  power, a permission or an exemption may do -/
  | element (e : Elem) (h : Head) (who : String) (toward : Option String) (act : Option Cond) (rules : List Rule) (dflt : Option Val)
  /-- a value that a court or official decides; `up` factors push it up; past cases bound it -/
  | judge (h : Head) (ty : Ty) (pin src quote : String) (weighs : List (String × Bool)) (cases : List Past)
  /-- the day that decides which version of a provision applies, for the items that follow -/
  | dated (name : String)
  /-- an amount that changes on known days -/
  | table (h : Head) (ty : Ty) (lines : List Entry)
  /-- an amount of money that rises in brackets on the amount `on_` -/
  | schedule (h : Head) (on_ : String) (r : Round) (bands : List Band)
  /-- the items that follow, up to the first total, are about each member of a list -/
  | each (group phrase ask : String)
  /-- the sum of a value over all members, or the number of members of whom something is so; the provision says that they are added -/
  | total (h : Head) (ty : Ty) (of_ pin src quote : String)
  /-- several laws give a value and the highest (or the lowest) governs; `pin`, `src` and `quote` are the provision that says so -/
  | most (up : Bool) (h : Head) (ty : Ty) (pin src quote : String) (rules : List Rule) (dflt : Option Val)
  /-- a past case that a later decision, or a statute from a day on, took the force from: all of it, or only its floor or ceiling -/
  | overruled (old new quote : String) (since : Option Day) (side : Force)
  /-- a statement about every case, to be proved or refuted -/
  | claim (id text : String) (hyp : Option Cond) (concl : Cond)
  | question (text : String) (names : List String)
  /-- what this file leaves out -/
  | omits (text : String)
deriving DecidableEq, Repr, Inhabited

structure Law where
  id : String
  title : String
  place : String
  uses : List String
  items : List Item
deriving DecidableEq, Repr, Inhabited

/-! ## Fixed words of a document -/

inductive K where
  | law | of | uses | source | decided | fact | given | define | duty | judge | claim | question | omits
  | cite | court | on | url | file | ask | despite | iff | always | otherwise | silent | must | mustNot | terms
  | weighs | up | down | past | floor | ceiling | gives | when | thenn | answers | orNeg | kind | within
  | dated | table | since | before | entry | highest | lowest | because
  | overruled | by_ | asFloor | asCeiling
  | schedule | onn | rdown | rup | rnear | over | plus | excess
  | each | total | sumOf | usual
  | right | power | permission | exemption | penalty | effect | procedure | meaning
  | heldBy | against | forr | toward | may | term
deriving DecidableEq, Repr

def K.toks : Mode → K → List Tok
  | .code, .law => [.w "law"]
  | .code, .of => [.w "of"]
  | .code, .uses => [.w "uses"]
  | .code, .source => [.w "source"]
  | .code, .decided => [.w "case"]
  | .code, .fact => [.w "fact"]
  | .code, .given => [.w "given"]
  | .code, .usual => [.w "usually"]
  | .code, .define => [.w "define"]
  | .code, .duty => [.w "duty"]
  | .code, .judge => [.w "judge"]
  | .code, .claim => [.w "claim"]
  | .code, .question => [.w "question"]
  | .code, .omits => [.w "omits"]
  | .code, .cite => [.w "cited"]
  | .code, .court => [.w "court"]
  | .code, .on => [.w "decided"]
  | .code, .url => [.w "url"]
  | .code, .file => [.w "file"]
  | .code, .ask => [.sym ',', .w "ask"]
  | .code, .despite => [.w "despite"]
  | .code, .iff => [.w "if"]
  | .code, .always => [.w "always"]
  | .code, .otherwise => [.w "otherwise"]
  | .code, .silent => [.w "silent"]
  | .code, .must => [.w "must", .w "be", .w "done", .sym ':']
  | .code, .mustNot => [.w "must", .w "not", .w "be", .w "done", .sym ':']
  | .code, .terms => [.w "terms", .sym ':']
  | .code, .weighs => [.w "weighs"]
  | .code, .up => [.w "up"]
  | .code, .down => [.w "down"]
  | .code, .past => [.w "past"]
  | .code, .floor => [.w "floor"]
  | .code, .ceiling => [.w "ceiling"]
  | .code, .gives => [.w "gives"]
  | .code, .when => [.w "when"]
  | .code, .thenn => [.w "then"]
  | .code, .answers => [.w "answers"]
  | .code, .orNeg => [.w "or"]
  | .code, .kind => [.sym ':']
  | .code, .within => [.w "within", .w "any"]
  | .code, .dated => [.w "dated", .w "by"]
  | .code, .table => [.w "table"]
  | .code, .since => [.sym ',', .w "from"]
  | .code, .before => [.sym ',', .w "before"]
  | .code, .entry => [.w "from"]
  | .code, .highest => [.w "highest"]
  | .code, .lowest => [.w "lowest"]
  | .code, .because => [.w "because"]
  | .code, .overruled => [.w "overruled"]
  | .code, .by_ => [.w "by"]
  | .code, .asFloor => [.sym ',', .w "as", .w "floor"]
  | .code, .asCeiling => [.sym ',', .w "as", .w "ceiling"]
  | .code, .schedule => [.w "schedule"]
  | .code, .onn => [.w "on"]
  | .code, .rdown => [.sym ',', .w "rounded", .w "down"]
  | .code, .rup => [.sym ',', .w "rounded", .w "up"]
  | .code, .rnear => [.sym ',', .w "rounded", .w "nearest"]
  | .code, .over => [.w "over"]
  | .code, .plus => [.w "plus"]
  | .code, .excess => [.w "of", .w "excess"]
  | .code, .each => [.w "for", .w "each"]
  | .code, .total => [.w "total"]
  | .code, .sumOf => [.w "of"]
  | .code, .right => [.w "right"]
  | .code, .power => [.w "power"]
  | .code, .permission => [.w "permission"]
  | .code, .exemption => [.w "exemption"]
  | .code, .penalty => [.w "penalty"]
  | .code, .effect => [.w "effect"]
  | .code, .procedure => [.w "procedure"]
  | .code, .meaning => [.w "meaning"]
  | .code, .term => [.w "of"]
  | .code, .heldBy => [.w "held", .w "by"]
  | .code, .against => [.w "against"]
  | .code, .forr => [.w "for"]
  | .code, .toward => [.w "toward"]
  | .code, .may => [.w "may", .w "be", .w "done", .sym ':']
  | .prose, .law => [.w "Law"]
  | .prose, .of => [.w "of"]
  | .prose, .uses => [.w "This", .w "law", .w "is", .w "read", .w "together", .w "with"]
  | .prose, .source => [.w "Source"]
  | .prose, .decided => [.w "Decided", .w "case"]
  | .prose, .fact => [.w "Fact", .sym ':']
  | .prose, .given => [.w "It", .w "is", .w "always", .w "so", .w "that"]
  | .prose, .usual => [.w "Unless", .w "somebody", .w "says", .w "otherwise", .sym ',']
  | .prose, .define => [.w "Rule", .sym ':']
  | .prose, .duty => [.w "Duty", .sym ':']
  | .prose, .judge => [.w "Question", .w "for", .w "the", .w "court", .sym ':']
  | .prose, .claim => [.w "Claim"]
  | .prose, .question => [.w "People", .w "ask"]
  | .prose, .omits => [.w "Not", .w "covered", .w "here", .sym ':']
  | .prose, .cite => [.w "cited", .w "as"]
  | .prose, .court => [.w "in", .w "the"]
  | .prose, .on => [.w "on"]
  | .prose, .url => [.w "published", .w "at"]
  | .prose, .file => [.w "kept", .w "in"]
  | .prose, .ask => [.sym ',', .w "asked", .w "as"]
  | .prose, .despite => [.w "despite"]
  | .prose, .iff => [.w "if"]
  | .prose, .always => [.w "in", .w "every", .w "case"]
  | .prose, .otherwise => [.w "In", .w "any", .w "other", .w "case", .sym ',']
  | .prose, .silent => [.w "this", .w "law", .w "does", .w "not", .w "say"]
  | .prose, .must => [.w "What", .w "must", .w "be", .w "done", .sym ':']
  | .prose, .mustNot => [.w "What", .w "must", .w "not", .w "be", .w "done", .sym ':']
  | .prose, .terms => [.w "Terms", .w "used", .w "in", .w "this", .w "law", .sym ':']
  | .prose, .weighs => [.w "The", .w "court", .w "weighs"]
  | .prose, .up => [.w "in", .w "favour"]
  | .prose, .down => [.w "against"]
  | .prose, .past => [.w "Past", .w "case"]
  | .prose, .floor => [.w "at", .w "least"]
  | .prose, .ceiling => [.w "at", .w "most"]
  | .prose, .gives => [.w "the", .w "answer", .w "was"]
  | .prose, .when => [.w "Whenever"]
  | .prose, .thenn => [.w "it", .w "follows", .w "that"]
  | .prose, .answers => [.w "answered", .w "by"]
  | .prose, .orNeg => [.w "or"]
  | .prose, .kind => [.sym ',', .w "given", .w "as"]
  | .prose, .within => [.w "within", .w "any"]
  | .prose, .dated => [.w "The", .w "version", .w "that", .w "applies", .w "is", .w "the", .w "one", .w "in", .w "force", .w "on"]
  | .prose, .table => [.w "Table", .sym ':']
  | .prose, .since => [.sym ',', .w "in", .w "force", .w "from"]
  | .prose, .before => [.sym ',', .w "before"]
  | .prose, .entry => [.w "From"]
  | .prose, .highest => [.w "The", .w "highest", .w "governs", .sym ':']
  | .prose, .lowest => [.w "The", .w "lowest", .w "governs", .sym ':']
  | .prose, .because => [.w "This", .w "is", .w "so", .w "because", .w "of"]
  | .prose, .overruled => [.w "No", .w "longer", .w "followed", .sym ':']
  | .prose, .by_ => [.w "because", .w "of"]
  | .prose, .asFloor => [.sym ',', .w "but", .w "only", .w "where", .w "it", .w "gave", .w "a", .w "floor"]
  | .prose, .asCeiling => [.sym ',', .w "but", .w "only", .w "where", .w "it", .w "gave", .w "a", .w "ceiling"]
  | .prose, .schedule => [.w "Schedule", .sym ':']
  | .prose, .onn => [.sym ',', .w "on"]
  | .prose, .rdown => [.sym ',', .w "rounded", .w "down"]
  | .prose, .rup => [.sym ',', .w "rounded", .w "up"]
  | .prose, .rnear => [.sym ',', .w "rounded", .w "to", .w "the", .w "nearest", .w "cent"]
  | .prose, .over => [.w "Over"]
  | .prose, .plus => [.w "plus"]
  | .prose, .excess => [.w "of", .w "the", .w "excess"]
  | .prose, .each => [.w "For", .w "each"]
  | .prose, .total => [.w "Total", .sym ':']
  | .prose, .sumOf => [.sym ',', .w "added", .w "up", .w "from"]
  | .prose, .right => [.w "Right", .sym ':']
  | .prose, .power => [.w "Power", .sym ':']
  | .prose, .permission => [.w "Permission", .sym ':']
  | .prose, .exemption => [.w "Exemption", .sym ':']
  | .prose, .penalty => [.w "Penalty", .sym ':']
  | .prose, .effect => [.w "Legal", .w "effect", .sym ':']
  | .prose, .procedure => [.w "Procedure", .sym ':']
  | .prose, .meaning => [.w "Meaning", .sym ':']
  | .prose, .term => [.sym ',', .w "of", .w "the", .w "term"]
  | .prose, .heldBy => [.sym ',', .w "held", .w "by"]
  | .prose, .against => [.sym ',', .w "against"]
  | .prose, .forr => [.sym ',', .w "for"]
  | .prose, .toward => [.sym ',', .w "toward"]
  | .prose, .may => [.w "What", .w "may", .w "be", .w "done", .sym ':']

/-- Neither list begins the other. -/
def apart : List Tok → List Tok → Bool
  | a :: as, b :: bs => if a = b then apart as bs else true
  | _, _ => false

theorem eat_apart : ∀ {a b : List Tok} (r : List Tok), apart a b = true → eat a (b ++ r) = none
  | [], _, _, h => by simp [apart] at h
  | _ :: _, [], _, h => by simp [apart] at h
  | a :: as, b :: bs, r, h => by
    simp only [apart] at h
    simp only [List.cons_append, eat]
    split
    · next e => simp only [e, ite_true] at h; exact eat_apart r h
    · rfl

/-! ## Reading and writing, piece by piece

`Syn` is a way of writing something together with a way of reading it. `RT` says that reading undoes writing, for the
values that `ok` allows and before anything that `next` allows. -/

structure Syn (α : Type) where
  wr : α → List Piece
  rd : List Tok → Res(α)

def Syn.RT {α} (s : Syn α) (ok : α → Prop) (next : List Tok → Prop) : Prop :=
  ∀ a r, ok a → next r → s.rd (strip (s.wr a) ++ r) = .ok (a, r)

def ts (l : List Tok) : List Piece := l.map .t
@[simp] theorem strip_ts (l : List Tok) : strip (ts l) = l := by
  induction l with
  | nil => rfl
  | cons t l ih => simp only [ts, List.map_cons, strip] at ih ⊢; rw [ih]
@[simp] theorem strip_append (a b : List Piece) : strip (a ++ b) = strip a ++ strip b := by
  induction a with
  | nil => rfl
  | cons p a ih => cases p <;> simp [strip, ih]
@[simp] theorem strip_t (x : Tok) (ps) : strip (.t x :: ps) = x :: strip ps := rfl
@[simp] theorem strip_nl (k : Nat) (ps) : strip (.nl k :: ps) = strip ps := rfl
@[simp] theorem strip_nil : strip [] = [] := rfl

def kw (m : Mode) (k : K) (ts : List Tok) : Except Err (List Tok) :=
  match eat (k.toks m) ts with
  | some r => .ok r
  | none => match k.toks m with
    | .w s :: _ => fail s!"expected `{s}`" ts
    | .sym c :: _ => fail s!"expected `{c}`" ts
    | _ => fail "something is missing here" ts

@[simp] theorem kw_app (m k r) : kw m k (k.toks m ++ r) = .ok r := by simp [kw]

/-- A full stop ends a sentence. In code it may be left out where it is clear that a new item begins. -/
def stop (ts : List Tok) : List Tok :=
  match ts with
  | .sym c :: r => if c = '.' then r else ts
  | _ => ts
@[simp] theorem stop_dot (r) : stop (.sym '.' :: r) = r := by simp [stop]

def rdStr (what : String) (ts : List Tok) : Res(String) :=
  match ts with
  | .str s :: r => .ok (s, r)
  | _ => fail s!"expected {what} in quotes" ts
def rdSec (ts : List Tok) : Res(String) :=
  match ts with
  | .sec s :: r => .ok (s, r)
  | _ => fail "expected a provision such as §12(a)" ts
def rdWord (what : String) (ts : List Tok) : Res(String) :=
  match ts with
  | .w s :: r => .ok (s, r)
  | _ => fail s!"expected {what}" ts
def rdDate (ts : List Tok) : Res(Nat × Nat × Nat) :=
  match ts with
  | .date y m d :: r => .ok ((y, m, d), r)
  | _ => fail "expected a date such as 2024-03-31" ts

@[simp] theorem rdStr_str (w s r) : rdStr w (.str s :: r) = .ok (s, r) := rfl
@[simp] theorem rdSec_sec (s r) : rdSec (.sec s :: r) = .ok (s, r) := rfl
@[simp] theorem rdWord_w (w s r) : rdWord w (.w s :: r) = .ok (s, r) := rfl
@[simp] theorem rdDate_date (y m d r) : rdDate (.date y m d :: r) = .ok ((y, m, d), r) := rfl

/-- Items with `sep` between them. -/
def wrSep {α} (sep : Tok) (f : α → List Tok) : List α → List Tok
  | [] => []
  | [a] => f a
  | a :: b :: as => f a ++ sep :: wrSep sep f (b :: as)

def rdSep {α} (sep : Tok) (g : List Tok → Res(α)) : Nat → List Tok → Res(List α)
  | 0, ts => fail "too long" ts
  | n + 1, ts => do
    let (a, r) ← g ts
    match r with
    | t :: r' => if t = sep then do let (as, r) ← rdSep sep g n r'; .ok (a :: as, r) else .ok ([a], r)
    | [] => .ok ([a], r)

/-- The list does not go on. -/
def noSep (sep : Tok) (r : List Tok) : Bool := r.head? != some sep

theorem rdSep_wr {α} {sep : Tok} (f : α → List Tok) (g : List Tok → Res(α)) (ok : α → Prop) (nx : List Tok → Prop)
    (h : ∀ a r, ok a → nx r → g (f a ++ r) = .ok (a, r)) (hsep : ∀ r, nx (sep :: r)) :
    ∀ (n : Nat) (as : List α) (r : List Tok), as ≠ [] → as.length ≤ n → (∀ a ∈ as, ok a) → nx r → noSep sep r = true →
      rdSep sep g n (wrSep sep f as ++ r) = .ok (as, r)
  | 0, as, r, h0, hn, _, _, _ => by cases as <;> simp_all
  | n + 1, [], r, h0, _, _, _, _ => absurd rfl h0
  | n + 1, [a], r, _, _, ho, hr, hr' => by
    simp only [wrSep, rdSep]
    rw [h a r (ho a List.mem_cons_self) hr]
    simp only [bind, Except.bind]
    split
    · next t r' =>
      have : t ≠ sep := by simpa [noSep] using hr'
      simp [this]
    · rfl
  | n + 1, a :: b :: as, r, _, hn, ho, hr, hr' => by
    simp only [wrSep, rdSep, List.append_assoc, List.cons_append]
    rw [h a _ (ho a List.mem_cons_self) (hsep _)]
    simp only [bind, Except.bind, ite_true]
    rw [rdSep_wr f g ok nx h hsep n (b :: as) r (by simp) (by simpa using hn) (fun x hx => ho x (List.mem_cons_of_mem _ hx)) hr hr']

theorem wrSep_len {α} {sep : Tok} (f : α → List Tok) (hf : ∀ a, 0 < (f a).length) : ∀ as : List α, as.length ≤ (wrSep sep f as).length
  | [] => by simp
  | [a] => by have := hf a; simp [wrSep]; omega
  | a :: b :: as => by
    have h1 := wrSep_len (sep := sep) f hf (b :: as)
    have h2 := hf a
    simp only [wrSep, List.length_append, List.length_cons] at h1 ⊢
    omega

/-- Sentences one after another, each begun by `is`, up to the first that is not. -/
def rdMany {α} (is : List Tok → Bool) (g : List Tok → Res(α)) : Nat → List Tok → Res(List α)
  | 0, ts => fail "too long" ts
  | n + 1, ts => if is ts then do let (a, r) ← g ts; let (as, r) ← rdMany is g n r; .ok (a :: as, r) else .ok ([], ts)

theorem rdMany_wr {α} (is : List Tok → Bool) (f : α → List Tok) (g : List Tok → Res(α)) (ok : α → Prop)
    (h1 : ∀ a r, ok a → is (f a ++ r) = true) (h2 : ∀ a r, ok a → g (f a ++ r) = .ok (a, r)) :
    ∀ (n : Nat) (as : List α) (r : List Tok), as.length < n → (∀ a ∈ as, ok a) → is r = false →
      rdMany is g n (as.flatMap f ++ r) = .ok (as, r)
  | 0, as, r, hn, _, _ => by omega
  | n + 1, [], r, _, _, hr => by simp [rdMany, hr]
  | n + 1, a :: as, r, hn, ho, hr => by
    simp only [List.flatMap_cons, List.append_assoc, rdMany, h1 a _ (ho a List.mem_cons_self), ite_true]
    rw [h2 a _ (ho a List.mem_cons_self)]
    simp only [bind, Except.bind]
    rw [rdMany_wr is f g ok h1 h2 n as r (by simpa using hn) (fun x hx => ho x (List.mem_cons_of_mem _ hx)) hr]

/-! `rdSep` and `rdMany` stop because a number counts down. Any number above the length of the text will do, but to count a long text anew for each of
its items takes a time that grows with the square of its length. So the program walks down the text itself instead, and the two are proved equal. -/

def rdSepOf {α} (sep : Tok) (g : List Tok → Res(α)) (ts : List Tok) : Res(List α) := rdSep sep g (ts.length + 1) ts

def rdSepOn {α} (sep : Tok) (g : List Tok → Res(α)) : List Tok → List Tok → Res(List α)
  | [], ts => fail "too long" ts
  | _ :: n, ts => do
    let (a, r) ← g ts
    match r with
    | t :: r' => if t = sep then do let (as, r) ← rdSepOn sep g n r'; .ok (a :: as, r) else .ok ([a], r)
    | [] => .ok ([a], r)

theorem rdSepOn_eq {α} (sep : Tok) (g : List Tok → Res(α)) : ∀ n ts : List Tok, rdSepOn sep g n ts = rdSep sep g n.length ts
  | [], _ => rfl
  | _ :: n, ts => by simp only [rdSepOn, List.length_cons, rdSep, rdSepOn_eq sep g n]

def rdSepWalk {α} (sep : Tok) (g : List Tok → Res(α)) (ts : List Tok) : Res(List α) := rdSepOn sep g (sep :: ts) ts

@[csimp] theorem rdSepOf_walk : @rdSepOf = @rdSepWalk := by
  funext α sep g ts; simp only [rdSepOf, rdSepWalk, rdSepOn_eq, List.length_cons]

def rdManyOf {α} (is : List Tok → Bool) (g : List Tok → Res(α)) (ts : List Tok) : Res(List α) := rdMany is g (ts.length + 1) ts

def rdManyOn {α} (is : List Tok → Bool) (g : List Tok → Res(α)) : List Tok → List Tok → Res(List α)
  | [], ts => fail "too long" ts
  | _ :: n, ts => if is ts then do let (a, r) ← g ts; let (as, r) ← rdManyOn is g n r; .ok (a :: as, r) else .ok ([], ts)

theorem rdManyOn_eq {α} (is : List Tok → Bool) (g : List Tok → Res(α)) : ∀ n ts : List Tok, rdManyOn is g n ts = rdMany is g n.length ts
  | [], _ => rfl
  | _ :: n, ts => by simp only [rdManyOn, List.length_cons, rdMany, rdManyOn_eq is g n]

def rdManyWalk {α} (is : List Tok → Bool) (g : List Tok → Res(α)) (ts : List Tok) : Res(List α) := rdManyOn is g (.sym '.' :: ts) ts

@[csimp] theorem rdManyOf_walk : @rdManyOf = @rdManyWalk := by
  funext α is g ts; simp only [rdManyOf, rdManyWalk, rdManyOn_eq, List.length_cons]

/-! ## Names of a law -/

/-- The names that a law gives, in order. -/
def Item.head? : Item → Option Head
  | .fact h _ _ _ | .define h _ _ _ | .duty h _ _ _ _ | .element _ h _ _ _ _ _ | .judge h _ _ _ _ _ _ | .table h _ _ | .schedule h _ _ _ | .total h _ _ _ _ _ | .most _ h _ _ _ _ _ _ => some h
  | _ => none

def heads (items : List Item) : List Head := items.filterMap Item.head?

/-- In code, a name is written as itself. Any word that is not a fixed word of conditions can be a name. -/
def codeNames : Names where
  word x := x
  read s := if (reserved .code).contains s then none else some s
  neg _ := none
  readNeg _ := none

/-- In prose, a name is written as its phrase. -/
def proseNames (hs : List Head) : Names where
  word x := ((hs.find? (·.name == x)).map (·.pos)).getD x
  read s := (hs.find? (·.pos == s)).map (·.name)
  neg x := (hs.find? (·.name == x)).bind (·.neg)
  readNeg s := (hs.find? (·.neg == some s)).map (·.name)

/-- What a reader needs to know about the names: how they are written, and the list itself. -/
structure Ctx where
  m : Mode
  hs : List Head
deriving Inhabited

def Ctx.names (x : Ctx) : Names := match x.m with | .code => codeNames | .prose => proseNames x.hs

/-- In prose the list of names stands at the beginning, so a name is introduced by its phrase alone. -/
def wrHead (x : Ctx) (h : Head) : List Tok :=
  match x.m with
  | .code => .w h.name :: .str h.pos :: (match h.neg with | some s => K.orNeg.toks .code ++ [.str s] | none => [])
  | .prose => [.w h.pos]

def rdHead (x : Ctx) (ts : List Tok) : Res(Head) :=
  match x.m with
  | .code => do
    let (n, r) ← rdWord "a name" ts
    let (p, r) ← rdStr "the words for it" r
    match eat (K.orNeg.toks .code) r with
    | some r => do let (q, r) ← rdStr "the words for its opposite" r; .ok (⟨n, p, some q⟩, r)
    | none => .ok (⟨n, p, none⟩, r)
  | .prose =>
    match ts with
    | .w s :: r => match x.hs.find? (·.pos == s) with
      | some h => .ok (h, r)
      | none => fail s!"“{s}” is not in the list of terms" ts
    | _ => fail "expected a term" ts

/-- The names can be told apart when written. -/
def Ctx.good (x : Ctx) : Bool :=
  x.names.fits x.m && (match x.m with
    | .code => true
    | .prose => x.hs.all fun h => x.hs.find? (·.pos == h.pos) == some h)

def Head.good (x : Ctx) (h : Head) : Bool := match x.m with | .code => true | .prose => x.hs.contains h

def noOr (r : List Tok) : Prop := eat (K.orNeg.toks .code) r = none

theorem rdHead_wr {x : Ctx} (hx : x.good = true) (h : Head) (r : List Tok) (hg : h.good x = true) (hr : noOr r) :
    rdHead x (wrHead x h ++ r) = .ok (h, r) := by
  obtain ⟨m, hs⟩ := x
  cases m with
  | code =>
    obtain ⟨n, p, q⟩ := h
    cases q with
    | none =>
      simp only [noOr] at hr
      simp [wrHead, rdHead, bind, Except.bind, hr]
    | some q => simp [wrHead, rdHead, bind, Except.bind]
  | prose =>
    simp only [Ctx.good, Bool.and_eq_true, List.all_eq_true, beq_iff_eq] at hx
    simp only [Head.good, List.contains_iff_mem] at hg
    simp [wrHead, rdHead, hx.2 h hg]

/-! ## Kinds of value -/

def wrTy : Ty → List Tok
  | .yesno => [.w "yes", .w "or", .w "no"]
  | .unit u => [.w (match u with
      | .count => "count" | .days => "days" | .weeks => "weeks" | .months => "months" | .years => "years"
      | .hours => "hours" | .minutes => "minutes" | .percent => "percent")]
  | .money => [.w "money"]
  | .date => [.w "date"]
  | .choice os => .w "one" :: .w "of" :: wrSep (.w "or") (fun s => [.str s]) os

def rdTy (ts : List Tok) : Res(Ty) :=
  match ts with
  | .w s :: r =>
    if s = "yes" then
      match r with
      | .w _ :: .w _ :: r => .ok (.yesno, r)
      | _ => fail "expected `yes or no`" ts
    else if s = "yes/no" then .ok (.yesno, r)
    else if s = "one" then do
      let r ← expectW "of" r
      let (os, r) ← rdSepOf (.w "or") (rdStr "an option") r
      .ok (.choice os, r)
    else if s = "money" then .ok (.money, r)
    else if s = "date" then .ok (.date, r)
    else if s = "count" then .ok (.unit .count, r)
    else match unit? s with
      | some u => .ok (.unit u, r)
      | none => fail s!"`{s}` is not a kind of value; use yes/no, count, money, date, days, weeks, months, years, hours, minutes, percent or one of \"a\" or \"b\"" ts
  | _ => fail "expected a kind of value" ts

def Ty.good : Ty → Bool
  | .choice os => !os.isEmpty
  | _ => true

theorem rdTy_wr (t : Ty) (r : List Tok) (hg : t.good = true) (hr : noSep (.w "or") r = true) : rdTy (wrTy t ++ r) = .ok (t, r) := by
  cases t with
  | yesno => simp [wrTy, rdTy]
  | unit u => cases u <;> simp [wrTy, rdTy, unit?]
  | money => simp [wrTy, rdTy]
  | date => simp [wrTy, rdTy]
  | choice os =>
    have h0 : os ≠ [] := by rintro rfl; simp [Ty.good] at hg
    have hl := wrSep_len (sep := .w "or") (fun s => [Tok.str s]) (by simp) os
    simp only [wrTy, List.cons_append, rdTy]
    simp only [show ("one" = "yes") = False from by simp, show ("one" = "yes/no") = False from by simp, ite_false, ite_true,
      expectW_self, bind, Except.bind]
    rw [rdSepOf, rdSep_wr (fun s => [Tok.str s]) (rdStr "an option") (fun _ => True) (fun _ => True) (by intro a r _ _; rfl)
      (fun _ => trivial) _ os r h0 (by simp only [List.length_append]; omega) (by simp) trivial hr]

/-! ## Clauses -/

def wrVal (x : Ctx) (h : Head) : Val → List Tok
  | .yes => match x.m with | .code => [.w "yes"] | .prose => [.w h.pos]
  | .no => match x.m with | .code => [.w "no"] | .prose => [.w (h.neg.getD "no")]
  | .num a => match x.m with | .code => .w "is" :: a.write x.m x.names | .prose => .w "it" :: .w "is" :: a.write x.m x.names
  | .off => match x.m with | .code => [.w "nothing"] | .prose => [.w "those", .w "provisions", .w "do", .w "not", .w "apply"]

def rdVal (x : Ctx) (h : Head) (n : Nat) (ts : List Tok) : Res(Val) :=
  match x.m with
  | .code =>
    match ts with
    | .w s :: r =>
      if s = "yes" then .ok (.yes, r) else if s = "no" then .ok (.no, r) else if s = "nothing" then .ok (.off, r)
      else if s = "is" then do
        let (a, r) ← readN x.m x.names n r
        let (a, r) ← readOps x.m (readN x.m x.names n) (n + 1) none a r
        .ok (.num a, r)
      else fail "expected `yes`, `no`, `nothing` or `is` and an amount" ts
    | _ => fail "expected `yes`, `no`, `nothing` or `is` and an amount" ts
  | .prose =>
    match ts with
    | .w s :: r =>
      if s = h.pos then .ok (.yes, r) else if s = h.neg.getD "no" then .ok (.no, r)
      else if s = "it" then do
        let r ← expectW "is" r
        let (a, r) ← readN x.m x.names n r
        let (a, r) ← readOps x.m (readN x.m x.names n) (n + 1) none a r
        .ok (.num a, r)
      else do
        let r ← kwOff ts
        .ok (.off, r)
    | _ => fail s!"expected “{h.pos}”, its opposite, or `it is` and an amount" ts
where
  kwOff (ts : List Tok) : Except Err (List Tok) :=
    match eat [.w "those", .w "provisions", .w "do", .w "not", .w "apply"] ts with
    | some r => .ok r
    | none => fail s!"expected “{h.pos}”, its opposite, or `it is` and an amount" ts

def Val.good (x : Ctx) (h : Head) : Val → Bool
  | .num a => a.good x.names && (x.m == .code || (h.pos != "it" && h.neg.getD "no" != "it"))
  | .off => x.m == .code || (h.pos != "those" && h.neg.getD "no" != "those")
  | .yes => true
  | .no => x.m == .code || h.pos != h.neg.getD "no"

def Val.size : Val → Nat | .num a => a.size | _ => 0

theorem rdVal_wr {x : Ctx} (hx : x.names.fits x.m = true) (h : Head) (v : Val) (n : Nat) (r : List Tok) (hg : v.good x h = true)
    (hs : v.size ≤ n) (hr : clearN r = true) (hr' : op? x.m r = none) : rdVal x h n (wrVal x h v ++ r) = .ok (v, r) := by
  obtain ⟨m, hs'⟩ := x
  cases v with
  | yes => cases m <;> simp [wrVal, rdVal]
  | no =>
    cases m
    · simp [wrVal, rdVal]
    · simp only [Val.good, Bool.or_eq_true, bne_iff_ne, ne_eq, beq_iff_eq, reduceCtorEq, false_or] at hg
      simp [wrVal, rdVal, Ne.symm hg]
  | off =>
    cases m
    · simp [wrVal, rdVal]
    · simp only [Val.good, Bool.or_eq_true, Bool.and_eq_true, bne_iff_ne, ne_eq, beq_iff_eq, reduceCtorEq, false_or] at hg
      simp [wrVal, rdVal, rdVal.kwOff, Ne.symm hg.1, Ne.symm hg.2, eat, bind, Except.bind]
  | num a =>
    simp only [Val.good, Bool.and_eq_true] at hg
    simp only [Val.size] at hs
    cases m with
    | code =>
      simp only [wrVal, List.cons_append, rdVal]
      simp only [show ("is" = "yes") = False from by simp, show ("is" = "no") = False from by simp,
        show ("is" = "nothing") = False from by simp, ite_false, ite_true]
      rw [Num.read_write hx n a r hs hg.1 hr]
      simp only [bind, Except.bind, readOps]
      simp only at hr'
      rw [hr']
    | prose =>
      have hg2 := hg.2
      simp only [Bool.or_eq_true, Bool.and_eq_true, bne_iff_ne, ne_eq, beq_iff_eq, reduceCtorEq, false_or] at hg2
      simp only [wrVal, List.cons_append, rdVal, Ne.symm hg2.1, Ne.symm hg2.2, ite_false, ite_true, expectW_self, bind, Except.bind]
      rw [Num.read_write hx n a r hs hg.1 hr]
      simp only [readOps]
      simp only at hr'
      rw [hr']

/-- "if …" or "always". -/
def wrIf (x : Ctx) : Option Cond → List Tok
  | some c => K.iff.toks x.m ++ c.writeTop x.m x.names
  | none => K.always.toks x.m

def rdIf (x : Ctx) (n : Nat) (ts : List Tok) : Res(Option Cond) :=
  match eat (K.iff.toks x.m) ts with
  | some r => do let (c, r) ← readTop x.m x.names n r; .ok (some c, r)
  | none => match eat (K.always.toks x.m) ts with
    | some r => .ok (none, r)
    | none => match ts with
      | .sym c :: _ => if c = '.' then .ok (none, ts) else fail "expected `if` and a condition, or `always`" ts
      | _ => fail "expected `if` and a condition, or `always`" ts

def goodC (x : Ctx) (n : Nat) (c : Cond) : Bool := c.good x.names && decide (c.size ≤ n)
def goodCO (x : Ctx) (n : Nat) : Option Cond → Bool | some c => goodC x n c | none => true

theorem readTop_wr {x : Ctx} (hx : x.names.fits x.m = true) (n : Nat) (c : Cond) (s : Char) (r : List Tok) (hg : goodC x n c = true)
    (hs : s ≠ ';') : readTop x.m x.names n (c.writeTop x.m x.names ++ .sym s :: r) = .ok (c, .sym s :: r) := by
  simp only [goodC, Bool.and_eq_true, decide_eq_true_eq] at hg
  exact Cond.read_writeTop hx n c s r hg.2 hg.1 hs

theorem rdIf_wr {x : Ctx} (hx : x.names.fits x.m = true) (n : Nat) (c : Option Cond) (r : List Tok) (hg : goodCO x n c = true) :
    rdIf x n (wrIf x c ++ .sym '.' :: r) = .ok (c, .sym '.' :: r) := by
  cases c with
  | some c =>
    simp only [wrIf, rdIf, List.append_assoc, eat_app]
    rw [readTop_wr hx n c '.' r hg (by decide)]; rfl
  | none =>
    have : eat (K.iff.toks x.m) (K.always.toks x.m ++ .sym '.' :: r) = none := eat_apart _ (by cases x.m <;> rfl)
    simp [wrIf, rdIf, this]

/-- A day after some words, or nothing. -/
def wrDay (m : Mode) (k : K) : Option Day → List Tok
  | some (y, mo, d) => k.toks m ++ [.date y mo d]
  | none => []

def rdDay (m : Mode) (k : K) (ts : List Tok) : Res(Option Day) :=
  match eat (k.toks m) ts with
  | some r => do let (d, r) ← rdDate r; .ok (some d, r)
  | none => .ok (none, ts)

theorem rdDay_wr (m : Mode) (k : K) (d : Option Day) (r : List Tok) (h : eat (k.toks m) r = none) :
    rdDay m k (wrDay m k d ++ r) = .ok (d, r) := by
  cases d with
  | none => simp [wrDay, rdDay, h]
  | some d => obtain ⟨y, mo, d⟩ := d; simp [wrDay, rdDay, bind, Except.bind]

/-- The time in which something is in force: from a day, before a day, and a colon. -/
def wrSpan (m : Mode) (a b : Option Day) : List Tok :=
  wrDay m .since a ++ (wrDay m .before b ++ (if a.isNone && b.isNone then [] else [.sym ':']))

/-- The colon may be left out. -/
def colon : List Tok → List Tok
  | .sym c :: r => if c = ':' then r else .sym c :: r
  | r => r

def rdSpan (m : Mode) (ts : List Tok) : Res(Option Day × Option Day) := do
  let (a, r) ← rdDay m .since ts
  let (b, r) ← rdDay m .before r
  .ok ((a, b), colon r)

/-- What follows begins with a word. -/
def wordNext : List Tok → Bool | .w _ :: _ => true | _ => false

theorem rdSpan_wr (m : Mode) (a b : Option Day) (r : List Tok) (h : wordNext r = true) : rdSpan m (wrSpan m a b ++ r) = .ok ((a, b), r) := by
  obtain ⟨w, r', rfl⟩ : ∃ w r', r = .w w :: r' := by
    cases r with
    | nil => simp [wordNext] at h
    | cons t r => cases t <;> simp [wordNext] at h; exact ⟨_, _, rfl⟩
  have hw : ∀ k, k = K.since ∨ k = K.before → ∀ (t : Tok) q, t ≠ .sym ',' → eat (k.toks m) (t :: q) = none := by
    intro k hk t q ht
    rcases hk with rfl | rfl <;> cases m <;> simp [K.toks, eat, Ne.symm ht]
  cases a <;> cases b <;>
    simp [rdSpan, wrSpan, wrDay, rdDay, bind, Except.bind, hw, colon, List.append_assoc, eat_apart _ (show apart (K.since.toks m) (K.before.toks m) = true by cases m <;> rfl)]

def wrRule (x : Ctx) (h : Head) (c : Rule) : List Piece :=
  .nl 4 :: (ts (.sec c.pin :: (K.of.toks x.m ++ (.w c.src :: .str c.quote :: wrSpan x.m c.since c.before))) ++ .nl 8 ::
    ts ((if c.despite.isEmpty then [] else K.despite.toks x.m ++ (wrSep (.sym ',') (fun p => [.sec p]) c.despite ++ [.sym ':'])) ++
      (wrVal x h c.val ++ (wrIf x c.cond ++ [.sym '.']))))

def rdRule (x : Ctx) (h : Head) (n : Nat) (ts : List Tok) : Res(Rule) := do
  let (pin, r) ← rdSec ts
  let r ← kw x.m .of r
  let (src, r) ← rdWord "the short name of a source" r
  let (q, r) ← rdStr "the official words" r
  let ((a, b), r) ← rdSpan x.m r
  let (ds, r) ← match eat (K.despite.toks x.m) r with
    | some r => do
      let (ds, r) ← rdSepOf (.sym ',') rdSec r
      .ok (ds, match r with | .sym c :: r' => if c = ':' then r' else r | _ => r)
    | none => .ok ([], r)
  let (v, r) ← rdVal x h n r
  let (c, r) ← rdIf x n r
  .ok (⟨pin, src, q, a, b, ds, v, c⟩, stop r)

def Rule.good (x : Ctx) (h : Head) (n : Nat) (c : Rule) : Bool :=
  c.val.good x h && decide (c.val.size ≤ n) && goodCO x n c.cond &&
    (x.m == .code || (h.pos != "despite" && h.neg.getD "no" != "despite"))

theorem wrIf_clear (x : Ctx) (c : Option Cond) (r : List Tok) : clearN (wrIf x c ++ r) = true ∧ op? x.m (wrIf x c ++ r) = none := by
  obtain ⟨m, hs⟩ := x
  cases c <;> cases m <;> simp [wrIf, K.toks, clearN, unit?, op?, opToks, eat]

theorem wrVal_despite {x : Ctx} (h : Head) (v : Val) (r : List Tok)
    (hg : (x.m == .code || (h.pos != "despite" && h.neg.getD "no" != "despite")) = true) :
    eat (K.despite.toks x.m) (wrVal x h v ++ r) = none := by
  obtain ⟨m, hs⟩ := x
  cases m with
  | code => cases v <;> simp [wrVal, K.toks, eat]
  | prose =>
    simp only [Bool.or_eq_true, Bool.and_eq_true, bne_iff_ne, ne_eq, beq_iff_eq, reduceCtorEq, false_or] at hg
    cases v <;> simp [wrVal, K.toks, eat, Ne.symm hg.1, Ne.symm hg.2]

theorem wrVal_word (x : Ctx) (h : Head) (v : Val) (r : List Tok) : wordNext (wrVal x h v ++ r) = true := by
  cases v <;> cases hm : x.m <;> simp [wrVal, hm, wordNext]

theorem rdRule_wr {x : Ctx} (hx : x.names.fits x.m = true) (h : Head) (n : Nat) (c : Rule) (r : List Tok)
    (hg : c.good x h n = true) : rdRule x h n (strip (wrRule x h c) ++ r) = .ok (c, r) := by
  obtain ⟨pin, src, q, a, b, ds, v, cd⟩ := c
  simp only [Rule.good, Bool.and_eq_true, decide_eq_true_eq] at hg
  obtain ⟨⟨⟨h1, h2⟩, h3⟩, h4⟩ := hg
  have hv := rdVal_wr hx h v n (wrIf x cd ++ .sym '.' :: r) h1 h2 (wrIf_clear x cd _).1 (wrIf_clear x cd _).2
  have hi := rdIf_wr hx n cd r h3
  simp only [wrRule, strip_nl, strip_append, strip_ts, List.cons_append, List.append_assoc, List.nil_append, rdRule, rdSec_sec,
    bind, Except.bind, kw_app, rdWord_w, rdStr_str]
  cases ds with
  | nil =>
    simp only [List.isEmpty_nil, ite_true, List.nil_append]
    rw [rdSpan_wr x.m a b _ (wrVal_word x h v (wrIf x cd ++ .sym '.' :: r))]
    simp only []
    rw [wrVal_despite h v _ h4]
    simp only [hv, hi, stop_dot]
  | cons d ds =>
    have hl := wrSep_len (sep := .sym ',') (fun p => [Tok.sec p]) (by simp) (d :: ds)
    simp only [List.isEmpty_cons, Bool.false_eq_true, ite_false, List.append_assoc, List.cons_append, List.nil_append]
    have hc : ∀ r, wordNext (K.despite.toks x.m ++ r) = true := by intro r; cases x.m <;> simp [K.toks, wordNext]
    rw [rdSpan_wr x.m a b _ (hc _)]
    simp only [eat_app]
    rw [rdSepOf, rdSep_wr (fun p => [Tok.sec p]) rdSec (fun _ => True) (fun _ => True) (by intro a r _ _; rfl) (fun _ => trivial) _
      (d :: ds) _ (by simp) (by simp only [List.length_append]; omega) (by simp) trivial (by simp [noSep])]
    simp only [ite_true, hv, hi, stop_dot]

def isSec : List Tok → Bool | .sec _ :: _ => true | _ => false

/-- A clause with no condition: there is no other case, and nothing more is written about one. -/
def covers (cs : List Rule) : Bool := cs.any fun c => c.cond.isNone && c.val != .off

def wrRules (x : Ctx) (h : Head) (cs : List Rule) (d : Option Val) : List Piece :=
  cs.flatMap (wrRule x h) ++ (match d with
    | some v => .nl 4 :: ts (K.otherwise.toks x.m ++ wrVal x h v ++ [.sym '.'])
    | none => if covers cs then [] else .nl 4 :: ts (K.otherwise.toks x.m ++ K.silent.toks x.m ++ [.sym '.']))

def rdRules (x : Ctx) (h : Head) (n : Nat) (ts : List Tok) : Res(List Rule × Option Val) := do
  let (cs, r) ← rdManyOf isSec (rdRule x h n) ts
  match eat (K.otherwise.toks x.m) r with
  | none => if covers cs then .ok ((cs, none), r) else fail "expected another clause, or `otherwise …`; write `otherwise silent.` if the law does not say" r
  | some r =>
    match eat (K.silent.toks x.m) r with
    | some r => .ok ((cs, none), stop r)
    | none => do let (v, r) ← rdVal x h n r; .ok ((cs, some v), stop r)

def goodRules (x : Ctx) (h : Head) (n : Nat) (cs : List Rule) (d : Option Val) : Bool :=
  cs.all (·.good x h n) && (match d with
    | some v => v.good x h && decide (v.size ≤ n) && (x.m == .code || (h.pos != "this" && h.neg.getD "no" != "this"))
    | none => true)

theorem strip_flatMap {α} (f : α → List Piece) (as : List α) : strip (as.flatMap f) = as.flatMap fun a => strip (f a) := by
  induction as with
  | nil => rfl
  | cons a as ih => simp [ih]

theorem flatMap_len {α} (f : α → List Tok) (hf : ∀ a, 0 < (f a).length) (as : List α) : as.length ≤ (as.flatMap f).length := by
  induction as with
  | nil => simp
  | cons a as ih => have := hf a; simp only [List.flatMap_cons, List.length_append, List.length_cons]; omega

def isOther (m : Mode) (ts : List Tok) : Bool := (eat (K.otherwise.toks m) ts).isSome

theorem rdRules_wr {x : Ctx} (hx : x.names.fits x.m = true) (h : Head) (n : Nat) (cs : List Rule) (d : Option Val) (r : List Tok)
    (hg : goodRules x h n cs d = true) (hr : isOther x.m r = false ∧ isSec r = false) :
    rdRules x h n (strip (wrRules x h cs d) ++ r) = .ok ((cs, d), r) := by
  simp only [goodRules, Bool.and_eq_true, List.all_eq_true] at hg
  obtain ⟨h1, h2⟩ := hg
  have hr1 : eat (K.otherwise.toks x.m) r = none := by simpa [isOther] using hr.1
  have hlen := flatMap_len (fun c => strip (wrRule x h c)) (by intro c; simp [wrRule]) cs
  have many : ∀ (Y : List Tok), isSec Y = false → rdMany isSec (rdRule x h n) ((cs.flatMap (fun c => strip (wrRule x h c)) ++ Y).length + 1)
      (cs.flatMap (fun c => strip (wrRule x h c)) ++ Y) = .ok (cs, Y) := fun Y hY =>
    rdMany_wr isSec (fun c => strip (wrRule x h c)) (rdRule x h n) (fun c => c.good x h n = true)
      (by intro a r _; simp [wrRule, isSec]) (by intro a r ha; exact rdRule_wr hx h n a r ha) _ cs _
      (by simp only [List.length_append]; omega) (fun a ha => h1 a ha) hY
  simp only [wrRules, strip_append, strip_flatMap, rdRules, rdManyOf, List.append_assoc]
  cases d with
  | none =>
    by_cases hc : covers cs = true
    · simp only [hc, ite_true, strip_nil, List.nil_append]
      rw [many r hr.2]
      simp [bind, Except.bind, hr1, hc]
    · simp only [hc, ite_false, strip_nl, strip_ts, List.append_assoc, Bool.false_eq_true]
      rw [many _ (by cases x.m <;> simp [K.toks, isSec])]
      simp [bind, Except.bind]
  | some v =>
    simp only [strip_nl, strip_ts, List.append_assoc]
    rw [many _ (by cases x.m <;> simp [K.toks, isSec])]
    simp only [bind, Except.bind, eat_app]
    simp only [Bool.and_eq_true, decide_eq_true_eq] at h2
    obtain ⟨⟨h2, h3⟩, h4⟩ := h2
    have hs : eat (K.silent.toks x.m) (wrVal x h v ++ ([Tok.sym '.'] ++ r)) = none := by
      obtain ⟨m, hs⟩ := x
      cases m with
      | code => cases v <;> simp [wrVal, K.toks, eat]
      | prose =>
        simp only [Bool.or_eq_true, Bool.and_eq_true, bne_iff_ne, ne_eq, beq_iff_eq, reduceCtorEq, false_or] at h4
        cases v <;> simp [wrVal, K.toks, eat, Ne.symm h4.1, Ne.symm h4.2]
    simp only [hs]
    rw [rdVal_wr hx h v n _ h2 h3 (by simp [clearN]) (by cases x.m <;> simp [op?, opToks, eat])]
    simp

/-! ## Past cases -/

def wrLit : Lit → List Tok
  | .yes => [.w "yes"]
  | .no => [.w "no"]
  | .opt s => [.str s]
  | .num u n => .num n :: unitWord u n
  | .money c => [.money c]

def rdLit (ts : List Tok) : Res(Lit) :=
  match ts with
  | .w s :: r => if s = "yes" then .ok (.yes, r) else if s = "no" then .ok (.no, r) else fail "expected `yes`, `no`, an option or a number" ts
  | .str s :: r => .ok (.opt s, r)
  | .money c :: r => .ok (.money c, r)
  | .num n :: r => match r with
    | .w s :: r' => match unit? s with | some u => .ok (.num u n, r') | none => .ok (.num .count n, r)
    | _ => .ok (.num .count n, r)
  | _ => fail "expected `yes`, `no`, an option or a number" ts

def noUnit : List Tok → Bool | .w s :: _ => (unit? s).isNone | _ => true

theorem rdLit_wr (l : Lit) (r : List Tok) (hr : noUnit r = true) : rdLit (wrLit l ++ r) = .ok (l, r) := by
  cases l with
  | yes => simp [wrLit, rdLit]
  | no => simp [wrLit, rdLit]
  | opt s => simp [wrLit, rdLit]
  | money c => simp [wrLit, rdLit]
  | num u n =>
    cases u with
    | count =>
      simp only [wrLit, unitWord, List.cons_append, List.nil_append, rdLit]
      split
      · next s r' => simp only [noUnit, Option.isNone_iff_eq_none] at hr; simp [hr]
      · rfl
    | percent => simp [wrLit, unitWord, rdLit, unit?]
    | _ => by_cases h1 : n = 1 <;> simp [wrLit, unitWord, rdLit, h1, unit?]

def wrPast (x : Ctx) (p : Past) : List Piece :=
  .nl 4 :: ts (K.past.toks x.m ++ (.w p.src :: .sym ':' :: (wrSep (.sym ',') wrLit p.at_ ++ (.sym ';' :: (K.gives.toks x.m ++
    ((match p.force with | .both => [] | .floor => K.floor.toks x.m | .ceiling => K.ceiling.toks x.m) ++ (wrLit p.out ++ [.sym '.'])))))))

def rdPast (x : Ctx) (ts : List Tok) : Res(Past) := do
  let r ← kw x.m .past ts
  let (s, r) ← rdWord "the short name of a case" r
  let r ← expectS ':' r
  let (as, r) ← rdSepOf (.sym ',') rdLit r
  let r ← expectS ';' r
  let r ← kw x.m .gives r
  let (f, r) := match eat (K.floor.toks x.m) r with
    | some r => (Force.floor, r)
    | none => match eat (K.ceiling.toks x.m) r with
      | some r => (Force.ceiling, r)
      | none => (Force.both, r)
  let (o, r) ← rdLit r
  .ok (⟨s, as, o, f⟩, stop r)

theorem wrLit_force (x : Ctx) (l : Lit) (r : List Tok) :
    eat (K.floor.toks x.m) (wrLit l ++ r) = none ∧ eat (K.ceiling.toks x.m) (wrLit l ++ r) = none := by
  cases x.m <;> cases l <;> simp [wrLit, K.toks, eat]

theorem rdPast_wr (x : Ctx) (p : Past) (r : List Tok) (hg : p.at_ ≠ []) : rdPast x (strip (wrPast x p) ++ r) = .ok (p, r) := by
  obtain ⟨s, as, o, f⟩ := p
  have hl := wrSep_len (sep := .sym ',') wrLit (by intro a; cases a <;> simp [wrLit]) as
  simp only at hg
  simp only [wrPast, strip_nl, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdPast, kw_app, bind, Except.bind,
    rdWord_w, expectS_self]
  rw [rdSepOf, rdSep_wr wrLit rdLit (fun _ => True) (fun r => noUnit r = true) (fun a r _ hr => rdLit_wr a r hr) (fun _ => rfl) _ as _ hg
    (by simp only [List.length_append]; omega) (by simp) (by simp [noUnit]) (by simp [noSep])]
  simp only [expectS_self, kw_app]
  have h1 := wrLit_force x o (Tok.sym '.' :: r)
  have h2 := rdLit_wr o (Tok.sym '.' :: r) rfl
  cases f with
  | both => simp only [List.nil_append, h1.1, h1.2, h2, stop_dot]
  | floor => simp only [eat_app, h2, stop_dot]
  | ceiling =>
    have : eat (K.floor.toks x.m) (K.ceiling.toks x.m ++ (wrLit o ++ (Tok.sym '.' :: r))) = none := eat_apart _ (by cases x.m <;> rfl)
    simp only [this, eat_app, h2, stop_dot]

/-! ## Tables -/

def wrEntry (x : Ctx) (e : Entry) : List Piece :=
  .nl 4 :: ts (K.entry.toks x.m ++ (.date e.since.1 e.since.2.1 e.since.2.2 :: (wrDay x.m .before e.before ++ (.sym ':' :: (wrLit e.val ++
    (.sym ',' :: .sec e.pin :: (K.of.toks x.m ++ [.w e.src, .str e.quote, .sym '.'])))))))

def rdEntry (x : Ctx) (ts : List Tok) : Res(Entry) := do
  let r ← kw x.m .entry ts
  let (a, r) ← rdDate r
  let (b, r) ← rdDay x.m .before r
  let r ← expectS ':' r
  let (v, r) ← rdLit r
  let r ← expectS ',' r
  let (pin, r) ← rdSec r
  let r ← kw x.m .of r
  let (src, r) ← rdWord "the short name of a source" r
  let (q, r) ← rdStr "the official words" r
  .ok (⟨a, b, v, pin, src, q⟩, stop r)

def isEntry (m : Mode) (ts : List Tok) : Bool := (eat (K.entry.toks m) ts).isSome

theorem rdEntry_wr (x : Ctx) (e : Entry) (r : List Tok) : rdEntry x (strip (wrEntry x e) ++ r) = .ok (e, r) := by
  obtain ⟨⟨y, mo, d⟩, b, v, pin, src, q⟩ := e
  simp only [wrEntry, strip_nl, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdEntry, kw_app, bind, Except.bind, rdDate_date]
  rw [rdDay_wr x.m .before b _ (by cases x.m <;> simp [K.toks, eat])]
  simp only [expectS_self]
  rw [rdLit_wr v _ (by simp [noUnit])]
  simp only [expectS_self, rdSec_sec, kw_app, rdWord_w, rdStr_str, stop_dot]

/-! ## Schedules -/

def wrAmt (x : Ctx) : Amt → Tok
  | .cash c => .money c
  | .name n => .w (x.names.word n)

def rdAmt (x : Ctx) (ts : List Tok) : Res(Amt) :=
  match ts with
  | .money c :: r => .ok (.cash c, r)
  | .w s :: r => match x.names.read s with
    | some n => .ok (.name n, r)
    | none => fail s!"`{s}` is not a name in this law" ts
  | _ => fail "expected an amount of money or a name" ts

def Amt.good (x : Ctx) : Amt → Bool
  | .cash _ => true
  | .name n => x.names.ok n

theorem rdAmt_wr (x : Ctx) (a : Amt) (r : List Tok) (h : a.good x = true) : rdAmt x (wrAmt x a :: r) = .ok (a, r) := by
  cases a with
  | cash c => rfl
  | name n => simp [wrAmt, rdAmt, (Names.ok_word h).1]

def wrBase (x : Ctx) : Option Amt → List Tok
  | none => []
  | some a => wrAmt x a :: K.plus.toks x.m

def rdBase (x : Ctx) (ts : List Tok) : Res(Option Amt) :=
  match ts with
  | .num _ :: _ => .ok (none, ts)
  | _ => do let (a, r) ← rdAmt x ts; let r ← kw x.m .plus r; .ok (some a, r)

def wrRate (p q : Nat) : List Tok := if q = 100 then [.num p, .w "percent"] else [.num p, .w "/", .num q]
def rdRate (ts : List Tok) : Res(Nat × Nat) :=
  match ts with
  | .num p :: .w s :: r =>
    if s = "percent" then .ok ((p, 100), r) else
      match r with
      | .num q :: r => if s = "/" then .ok ((p, q), r) else fail "expected a rate, such as 15 percent or 396/1000" ts
      | _ => fail "expected a rate, such as 15 percent or 396/1000" ts
  | _ => fail "expected a rate, such as 15 percent or 396/1000" ts

theorem rdRate_wr (p q : Nat) (r : List Tok) : rdRate (wrRate p q ++ r) = .ok ((p, q), r) := by
  unfold wrRate
  split
  · next h => simp [rdRate, h]
  · simp [rdRate]

theorem rdBase_wr (x : Ctx) (b : Option Amt) (p q : Nat) (r : List Tok) (h : b.all (Amt.good x) = true) :
    rdBase x (wrBase x b ++ (wrRate p q ++ r)) = .ok (b, wrRate p q ++ r) := by
  cases b with
  | none => unfold wrRate; split <;> simp [wrBase, rdBase]
  | some a =>
    have := rdAmt_wr x a (K.plus.toks x.m ++ (wrRate p q ++ r)) h
    cases a <;> simp only [wrBase, List.cons_append, wrAmt, rdBase] at this ⊢ <;> simp [this, bind, Except.bind]

def wrBand (x : Ctx) (b : Band) : List Piece :=
  .nl 4 :: ts (K.over.toks x.m ++ (wrAmt x b.over :: .sym ':' :: (wrBase x b.base ++ (wrRate b.p b.q ++ (K.excess.toks x.m ++
    (.sym ',' :: .sec b.pin :: (K.of.toks x.m ++ [.w b.src, .str b.quote, .sym '.'])))))))

def rdBand (x : Ctx) (ts : List Tok) : Res(Band) := do
  let r ← kw x.m .over ts
  let (a, r) ← rdAmt x r
  let r ← expectS ':' r
  let (b, r) ← rdBase x r
  let ((p, q), r) ← rdRate r
  let r ← kw x.m .excess r
  let r ← expectS ',' r
  let (pin, r) ← rdSec r
  let r ← kw x.m .of r
  let (src, r) ← rdWord "the short name of a source" r
  let (w, r) ← rdStr "the official words" r
  .ok (⟨a, b, p, q, pin, src, w⟩, stop r)

def Band.good (x : Ctx) (b : Band) : Bool := b.over.good x && b.base.all (Amt.good x)
def isBand (m : Mode) (ts : List Tok) : Bool := (eat (K.over.toks m) ts).isSome

theorem rdBand_wr (x : Ctx) (b : Band) (r : List Tok) (h : b.good x = true) : rdBand x (strip (wrBand x b) ++ r) = .ok (b, r) := by
  obtain ⟨o, b, p, q, pin, src, w⟩ := b
  simp only [Band.good, Bool.and_eq_true] at h
  simp only [wrBand, strip_nl, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdBand, kw_app, bind, Except.bind]
  rw [rdAmt_wr x o _ h.1]
  simp only [expectS_self]
  rw [rdBase_wr x b p q _ h.2]
  simp only [rdRate_wr, kw_app, expectS_self, rdSec_sec, rdWord_w, rdStr_str, stop_dot]

def roundK : Round → K | .down => .rdown | .up => .rup | .near => .rnear

def rdRound (m : Mode) (ts : List Tok) : Res(Round) :=
  match eat (K.rdown.toks m) ts with
  | some r => .ok (.down, r)
  | none => match eat (K.rup.toks m) ts with
    | some r => .ok (.up, r)
    | none => do let r ← kw m .rnear ts; .ok (.near, r)

theorem rdRound_wr (m : Mode) (d : Round) (r : List Tok) : rdRound m ((roundK d).toks m ++ r) = .ok (d, r) := by
  cases d <;> cases m <;> simp [rdRound, roundK, K.toks, eat, kw, bind, Except.bind]

/-! ## Items -/

def itemKs : List K := [.source, .decided, .fact, .given, .define, .duty, .judge, .claim, .question, .omits, .dated, .table, .highest, .lowest, .overruled, .schedule, .each, .total, .usual,
  .right, .power, .permission, .exemption, .penalty, .effect, .procedure, .meaning]

def firstK (m : Mode) (ts : List Tok) : List K → Option (K × List Tok)
  | [] => none
  | k :: ks => match eat (k.toks m) ts with | some r => some (k, r) | none => firstK m ts ks

theorem firstK_k (m : Mode) (k : K) (hk : k ∈ itemKs) (r : List Tok) : firstK m (k.toks m ++ r) itemKs = some (k, r) := by
  simp only [itemKs, List.mem_cons, List.not_mem_nil, or_false] at hk
  rcases hk with rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl | rfl <;> cases m <;> simp [firstK, itemKs, K.toks, eat]

def isPast (m : Mode) (ts : List Tok) : Bool := (eat (K.past.toks m) ts).isSome

def dot : List Piece := [.t (.sym '.')]

def wrWeigh (x : Ctx) (p : String × Bool) : List Tok := .w (x.names.word p.1) :: (if p.2 then K.up.toks x.m else K.down.toks x.m)
def rdWeigh (x : Ctx) (ts : List Tok) : Res(String × Bool) :=
  match ts with
  | .w s :: r => match x.names.read s with
    | some n => match eat (K.up.toks x.m) r with
      | some r => .ok ((n, true), r)
      | none => do let r ← kw x.m .down r; .ok ((n, false), r)
    | none => fail s!"`{s}` is not a name in this law" ts
  | _ => fail "expected the name of a fact" ts

theorem rdWeigh_wr (x : Ctx) (p : String × Bool) (r : List Tok) (h : x.names.ok p.1 = true) : rdWeigh x (wrWeigh x p ++ r) = .ok (p, r) := by
  obtain ⟨n, u⟩ := p
  have h := (Names.ok_word h).1
  cases u with
  | true => simp [wrWeigh, rdWeigh, h]
  | false =>
    have : eat (K.up.toks x.m) (K.down.toks x.m ++ r) = none := eat_apart _ (by cases x.m <;> rfl)
    simp [wrWeigh, rdWeigh, h, this, bind, Except.bind]

def wrName (x : Ctx) (n : String) : List Tok := [.w (x.names.word n)]
def rdName (x : Ctx) (ts : List Tok) : Res(String) :=
  match ts with
  | .w s :: r => match x.names.read s with
    | some n => .ok (n, r)
    | none => fail s!"`{s}` is not a name in this law" ts
  | _ => fail "expected a name" ts

theorem rdName_wr (x : Ctx) (n : String) (r : List Tok) (h : x.names.ok n = true) : rdName x (wrName x n ++ r) = .ok (n, r) := by
  simp [wrName, rdName, (Names.ok_word h).1]

/-! ### Rights, powers and the like -/

def Elem.k : Elem → K
  | .right => .right | .power => .power | .permission => .permission | .exemption => .exemption
  | .penalty => .penalty | .effect => .effect | .procedure => .procedure | .meaning => .meaning

/-- Whose it is: a right is held by somebody against somebody, a penalty is for somebody toward somebody, a meaning is of a term. -/
def Elem.whoK (e : Elem) : K := if e.acts then .heldBy else if e = .meaning then .term else .forr
def Elem.towardK (e : Elem) : K := if e.acts then .against else .toward
def Elem.actK : Elem → K | .right => .must | _ => .may

def Elem.word : Elem → String
  | .right => "right" | .power => "power" | .permission => "permission" | .exemption => "exemption"
  | .penalty => "penalty" | .effect => "effect" | .procedure => "procedure" | .meaning => "meaning"
def Elem.aWord (e : Elem) : String := (if e = .exemption ∨ e = .effect then "an " else "a ") ++ e.word

def wrHold (m : Mode) (e : Elem) (who : String) (toward : Option String) : List Tok :=
  e.whoK.toks m ++ (.str who :: (match toward with | some t => e.towardK.toks m ++ [.str t] | none => []))

def rdHold (m : Mode) (e : Elem) (ts : List Tok) : Res(String × Option String) :=
  match eat (e.whoK.toks m) ts with
  | none => fail (if e = .meaning then "expected `of` and in quotes the term that is defined" else s!"expected `{if e.acts then "held by" else "for"}` and in quotes whose {e.word} it is") ts
  | some r => do
    let (who, r) ← rdStr (if e = .meaning then "the term that is defined" else s!"whose {e.word} it is") r
    match eat (e.towardK.toks m) r with
    | some r => do let (t, r) ← rdStr "the other side" r; .ok ((who, some t), r)
    | none => .ok ((who, none), r)

theorem rdHold_wr (m : Mode) (e : Elem) (who : String) (t : Option String) (r : List Tok) :
    rdHold m e (wrHold m e who t ++ (Tok.sym '.' :: r)) = .ok ((who, t), .sym '.' :: r) := by
  cases t with
  | some t => simp [wrHold, rdHold, bind, Except.bind]
  | none =>
    have : eat (e.towardK.toks m) (Tok.sym '.' :: r) = none := by cases e <;> cases m <;> simp [Elem.towardK, Elem.acts, K.toks, eat]
    simp [wrHold, rdHold, bind, Except.bind, this]

/-- A line that says what must or may be done. -/
def isAct (m : Mode) (ts : List Tok) : Bool := (eat (K.must.toks m) ts).isSome || (eat (K.mustNot.toks m) ts).isSome || (eat (K.may.toks m) ts).isSome

def wrAct (x : Ctx) (e : Elem) : Option Cond → List Piece
  | some c => .nl 4 :: ts (e.actK.toks x.m ++ (c.writeTop x.m x.names ++ [.sym '.']))
  | none => []

def rdAct (x : Ctx) (n : Nat) (e : Elem) (ts : List Tok) : Res(Option Cond) :=
  if e.acts then
    match eat (e.actK.toks x.m) ts with
    | some r => do let (c, r) ← readTop x.m x.names n r; .ok (some c, stop r)
    | none =>
      if isAct x.m ts then fail (if e = .right then "a right says what the other side must do: `must be done: …`, or `must be done: not …` for what it must leave alone"
        else s!"{e.aWord} says what its holder may do: `may be done: …`; what must be done is a `duty`") ts
      else .ok (none, ts)
  else if isAct x.m ts then fail s!"{e.aWord} has no line for what must or may be done; its clauses say when it is there, and a `duty` or a `right` says what must be done" ts
  else .ok (none, ts)

/-- No clause begins like such a line. -/
theorem wrRules_act (x : Ctx) (h : Head) (cs : List Rule) (d : Option Val) (r : List Tok) : isAct x.m (strip (wrRules x h cs d) ++ r) = false := by
  obtain ⟨m, hs⟩ := x
  cases cs with
  | nil => cases d <;> cases m <;> simp [wrRules, covers, isAct, K.toks, eat]
  | cons c cs => cases m <;> simp [wrRules, wrRule, isAct, K.toks, eat]

theorem rdAct_wr {x : Ctx} (hx : x.names.fits x.m = true) (n : Nat) (e : Elem) (a : Option Cond) (r : List Tok) (hg : goodCO x n a = true)
    (he : (a.isNone || e.acts) = true) (hr : isAct x.m r = false) : rdAct x n e (strip (wrAct x e a) ++ r) = .ok (a, r) := by
  cases a with
  | some c =>
    simp only [Option.isNone_some, Bool.false_or] at he
    simp only [wrAct, strip_nl, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdAct, he, ite_true, eat_app]
    rw [readTop_wr hx n c '.' r hg (by decide)]
    simp [bind, Except.bind]
  | none =>
    have h : eat (e.actK.toks x.m) r = none := by
      simp only [isAct, Bool.or_eq_false_iff, Option.isSome_eq_false_iff, Option.isNone_iff_eq_none] at hr
      cases e <;> simp [Elem.actK, hr]
    simp [wrAct, rdAct, h, hr]

def rdElem (x : Ctx) (n : Nat) (e : Elem) (r : List Tok) : Res(Item) := do
  let (h, r) ← rdHead x r
  let ((who, t), r) ← rdHold x.m e r
  let (a, r) ← rdAct x n e (stop r)
  let ((cs, d), r) ← rdRules x h n r
  .ok (.element e h who t a cs d, r)

def kMost (up : Bool) : K := if up then .highest else .lowest

def rdMost (x : Ctx) (n : Nat) (up : Bool) (r : List Tok) : Res(Item) := do
  let (h, r) ← rdHead x r
  let r ← kw x.m .kind r
  let (t, r) ← rdTy r
  let r ← kw x.m .because (stop r)
  let (pin, r) ← rdSec r
  let r ← kw x.m .of r
  let (src, r) ← rdWord "the short name of a source" r
  let (q, r) ← rdStr "the official words" r
  let ((cs, d), r) ← rdRules x h n (stop r)
  .ok (.most up h t pin src q cs d, r)

def wrSide (m : Mode) : Force → List Tok
  | .both => []
  | .floor => K.asFloor.toks m
  | .ceiling => K.asCeiling.toks m

def rdSide (m : Mode) (r : List Tok) : Force × List Tok :=
  match eat (K.asFloor.toks m) r with
  | some r => (.floor, r)
  | none => match eat (K.asCeiling.toks m) r with
    | some r => (.ceiling, r)
    | none => (.both, r)

theorem rdSide_wr (m : Mode) (f : Force) (r : List Tok) : rdSide m (wrSide m f ++ (Tok.sym '.' :: r)) = (f, .sym '.' :: r) := by
  cases f with
  | both => cases m <;> simp [rdSide, wrSide, K.toks, eat]
  | floor => simp [rdSide, wrSide]
  | ceiling =>
    have : eat (K.asFloor.toks m) (K.asCeiling.toks m ++ (Tok.sym '.' :: r)) = none := eat_apart _ (by cases m <;> rfl)
    simp [rdSide, wrSide, this]

theorem wrSide_since (m : Mode) (f : Force) (r : List Tok) : eat (K.since.toks m) (wrSide m f ++ (Tok.sym '.' :: r)) = none := by
  cases f <;> cases m <;> simp [wrSide, K.toks, eat]

def wrItem (x : Ctx) : Item → List Piece
  | .source id t u f => ts (K.source.toks x.m ++ (.w id :: .str t :: (K.url.toks x.m ++ (.str u :: (K.file.toks x.m ++ [.str f, .sym '.'])))))
  | .decided id t c ct y mo d u f =>
    ts (K.decided.toks x.m ++ (.w id :: .str t :: (K.cite.toks x.m ++ (.str c :: (K.court.toks x.m ++ (.str ct :: (K.on.toks x.m ++
      (.date y mo d :: (K.url.toks x.m ++ (.str u :: (K.file.toks x.m ++ [.str f, .sym '.'])))))))))))
  | .fact h t o a =>
    ts (K.fact.toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++
      ((match o with | some n => K.within.toks x.m ++ [.num n, .w "days"] | none => []) ++
        ((if a.isEmpty then [] else K.ask.toks x.m ++ [.str a]) ++ [.sym '.']))))))
  | .given t c => ts (K.given.toks x.m ++ (.str t :: .sym ':' :: (c.writeTop x.m x.names ++ [.sym '.'])))
  | .usual t c => ts (K.usual.toks x.m ++ (.str t :: .sym ':' :: (c.writeTop x.m x.names ++ [.sym '.'])))
  | .define h t cs d => ts (K.define.toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++ [.sym '.'])))) ++ wrRules x h cs d
  | .duty h must act cs d =>
    ts (K.duty.toks x.m ++ (wrHead x h ++ [.sym '.'])) ++
      (.nl 4 :: ts ((if must then K.must.toks x.m else K.mustNot.toks x.m) ++ (act.writeTop x.m x.names ++ [.sym '.']))) ++ wrRules x h cs d
  | .element e h who t a cs d =>
    ts (e.k.toks x.m ++ (wrHead x h ++ (wrHold x.m e who t ++ [.sym '.']))) ++ wrAct x e a ++ wrRules x h cs d
  | .judge h t pin src q ws cs =>
    ts (K.judge.toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++ [.sym '.'])))) ++
      (.nl 4 :: ts (.sec pin :: (K.of.toks x.m ++ [.w src, .str q, .sym '.']))) ++
      (.nl 4 :: ts (K.weighs.toks x.m ++ (wrSep (.sym ',') (wrWeigh x) ws ++ [.sym '.']))) ++ cs.flatMap (wrPast x)
  | .claim id t hyp c =>
    ts (K.claim.toks x.m ++ (.w id :: .str t :: .sym ':' ::
      ((match hyp with | some h => K.when.toks x.m ++ (h.writeTop x.m x.names ++ [.sym ',']) | none => []) ++
        (K.thenn.toks x.m ++ (c.writeTop x.m x.names ++ [.sym '.'])))))
  | .question t ns => ts (K.question.toks x.m ++ (.str t :: (K.answers.toks x.m ++ (wrSep (.sym ',') (wrName x) ns ++ [.sym '.']))))
  | .omits t => ts (K.omits.toks x.m ++ [.str t, .sym '.'])
  | .dated n => ts (K.dated.toks x.m ++ (wrName x n ++ [.sym '.']))
  | .table h t es => ts (K.table.toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++ [.sym '.'])))) ++ es.flatMap (wrEntry x)
  | .schedule h n d bs => ts (K.schedule.toks x.m ++ (wrHead x h ++ (K.onn.toks x.m ++ (wrName x n ++ ((roundK d).toks x.m ++ [.sym '.']))))) ++ bs.flatMap (wrBand x)
  | .each g p a => ts (K.each.toks x.m ++ (.w g :: .str p :: (K.ask.toks x.m ++ [.str a, .sym '.'])))
  | .total h t o pin src q => ts (K.total.toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++ (K.sumOf.toks x.m ++ (wrName x o ++
      (.sym ',' :: .sec pin :: (K.of.toks x.m ++ [.w src, .str q, .sym '.']))))))))
  | .overruled o n q d f => ts (K.overruled.toks x.m ++ (.w o :: (K.by_.toks x.m ++ (.w n :: .str q :: (wrDay x.m .since d ++ (wrSide x.m f ++ [.sym '.']))))))
  | .most up h t pin src q cs d =>
    ts ((kMost up).toks x.m ++ (wrHead x h ++ (K.kind.toks x.m ++ (wrTy t ++ [.sym '.'])))) ++
      (.nl 4 :: ts (K.because.toks x.m ++ (.sec pin :: (K.of.toks x.m ++ [.w src, .str q, .sym '.'])))) ++ wrRules x h cs d

def rdItem (x : Ctx) (n : Nat) (ts : List Tok) : Res(Item) :=
  match firstK x.m ts itemKs with
  | some (.source, r) => do
    let (id, r) ← rdWord "a short name" r
    let (t, r) ← rdStr "a title" r
    let r ← kw x.m .url r
    let (u, r) ← rdStr "an address" r
    let r ← kw x.m .file r
    let (f, r) ← rdStr "a file" r
    .ok (.source id t u f, stop r)
  | some (.decided, r) => do
    let (id, r) ← rdWord "a short name" r
    let (t, r) ← rdStr "the name of the case" r
    let r ← kw x.m .cite r
    let (c, r) ← rdStr "a citation" r
    let r ← kw x.m .court r
    let (ct, r) ← rdStr "a court" r
    let r ← kw x.m .on r
    let ((y, mo, d), r) ← rdDate r
    let r ← kw x.m .url r
    let (u, r) ← rdStr "an address" r
    let r ← kw x.m .file r
    let (f, r) ← rdStr "a file" r
    .ok (.decided id t c ct y mo d u f, stop r)
  | some (.fact, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .kind r
    let (t, r) ← rdTy r
    let (o, r) ← match eat (K.within.toks x.m) r with
      | some (.num n :: .w _ :: r) => (.ok (some n, r) : Res(Option Nat))
      | some r => fail "expected a number of days" r
      | none => .ok (none, r)
    match eat (K.ask.toks x.m) r with
    | some r => do let (a, r) ← rdStr "a question" r; .ok (.fact h t o a, stop r)
    | none => .ok (.fact h t o "", stop r)
  | some (.given, r) => do
    let (t, r) ← rdStr "an explanation" r
    let r ← expectS ':' r
    let (c, r) ← readTop x.m x.names n r
    .ok (.given t c, stop r)
  | some (.usual, r) => do
    let (t, r) ← rdStr "an explanation" r
    let r ← expectS ':' r
    let (c, r) ← readTop x.m x.names n r
    .ok (.usual t c, stop r)
  | some (.define, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .kind r
    let (t, r) ← rdTy r
    let ((cs, d), r) ← rdRules x h n (stop r)
    .ok (.define h t cs d, r)
  | some (.duty, r) => do
    let (h, r) ← rdHead x r
    let r := stop r
    let (must, r) ← match eat (K.must.toks x.m) r with
      | some r => (.ok (true, r) : Res(Bool))
      | none => do let r ← kw x.m .mustNot r; .ok (false, r)
    let (act, r) ← readTop x.m x.names n r
    let ((cs, d), r) ← rdRules x h n (stop r)
    .ok (.duty h must act cs d, r)
  | some (.judge, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .kind r
    let (t, r) ← rdTy r
    let (pin, r) ← rdSec (stop r)
    let r ← kw x.m .of r
    let (src, r) ← rdWord "the short name of a source" r
    let (q, r) ← rdStr "the official words" r
    let r ← kw x.m .weighs (stop r)
    let (ws, r) ← rdSepOf (.sym ',') (rdWeigh x) r
    let r := stop r
    let (cs, r) ← rdManyOf (isPast x.m) (rdPast x) r
    .ok (.judge h t pin src q ws cs, r)
  | some (.claim, r) => do
    let (id, r) ← rdWord "a short name" r
    let (t, r) ← rdStr "the claim in words" r
    let r ← expectS ':' r
    match eat (K.when.toks x.m) r with
    | some r => do
      let (h, r) ← readTop x.m x.names n r
      let r ← expectS ',' r
      let r ← kw x.m .thenn r
      let (c, r) ← readTop x.m x.names n r
      .ok (.claim id t (some h) c, stop r)
    | none => do
      let r ← kw x.m .thenn r
      let (c, r) ← readTop x.m x.names n r
      .ok (.claim id t none c, stop r)
  | some (.question, r) => do
    let (t, r) ← rdStr "a question" r
    let r ← kw x.m .answers r
    let (ns, r) ← rdSepOf (.sym ',') (rdName x) r
    .ok (.question t ns, stop r)
  | some (.omits, r) => do
    let (t, r) ← rdStr "what is left out" r
    .ok (.omits t, stop r)
  | some (.dated, r) => do
    let (n, r) ← rdName x r
    .ok (.dated n, stop r)
  | some (.table, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .kind r
    let (t, r) ← rdTy r
    let r := stop r
    let (es, r) ← rdManyOf (isEntry x.m) (rdEntry x) r
    .ok (.table h t es, r)
  | some (.schedule, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .onn r
    let (nm, r) ← rdName x r
    let (d, r) ← rdRound x.m r
    let r := stop r
    let (bs, r) ← rdManyOf (isBand x.m) (rdBand x) r
    .ok (.schedule h nm d bs, r)
  | some (.each, r) => do
    let (g, r) ← rdWord "one word for a member of the list" r
    let (p, r) ← rdStr "what the list is of" r
    let r ← kw x.m .ask r
    let (q, r) ← rdStr "the question that asks for the list" r
    .ok (.each g p q, stop r)
  | some (.total, r) => do
    let (h, r) ← rdHead x r
    let r ← kw x.m .kind r
    let (t, r) ← rdTy r
    let r ← kw x.m .sumOf r
    let (o, r) ← rdName x r
    let r ← expectS ',' r
    let (pin, r) ← rdSec r
    let r ← kw x.m .of r
    let (src, r) ← rdWord "the short name of a source" r
    let (q, r) ← rdStr "the official words" r
    .ok (.total h t o pin src q, stop r)
  | some (.right, r) => rdElem x n .right r
  | some (.power, r) => rdElem x n .power r
  | some (.permission, r) => rdElem x n .permission r
  | some (.exemption, r) => rdElem x n .exemption r
  | some (.penalty, r) => rdElem x n .penalty r
  | some (.effect, r) => rdElem x n .effect r
  | some (.procedure, r) => rdElem x n .procedure r
  | some (.meaning, r) => rdElem x n .meaning r
  | some (.highest, r) => rdMost x n true r
  | some (.lowest, r) => rdMost x n false r
  | some (.overruled, r) => do
    let (o, r) ← rdWord "the short name of a case" r
    let r ← kw x.m .by_ r
    let (nw, r) ← rdWord "the short name of a case or a source" r
    let (q, r) ← rdStr "the official words" r
    let (d, r) ← rdDay x.m .since r
    let (f, r) := rdSide x.m r
    .ok (.overruled o nw q d f, stop r)
  | _ => fail "expected a new item: source, case, overruled, fact, given, usually, define, highest, lowest, table, schedule, for each, total, dated by, duty, right, power, permission, exemption, penalty, effect, procedure, meaning, judge, claim, question or omits" ts

def Item.good (x : Ctx) (n : Nat) : Item → Bool
  | .source .. | .decided .. | .omits .. | .overruled .. | .each .. => true
  | .fact h t _ _ => h.good x && t.good
  | .given _ c | .usual _ c => goodC x n c
  | .define h t cs d => h.good x && t.good && goodRules x h n cs d
  | .duty h _ act cs d => h.good x && goodC x n act && goodRules x h n cs d
  | .element e h _ _ a cs d => h.good x && (goodCO x n a && (a.isNone || e.acts)) && goodRules x h n cs d
  | .judge h t _ _ _ ws cs => h.good x && t.good && !ws.isEmpty && ws.all (fun p => x.names.ok p.1) && cs.all (fun p => !p.at_.isEmpty)
  | .claim _ _ hyp c => goodCO x n hyp && goodC x n c
  | .question _ ns => !ns.isEmpty && ns.all x.names.ok
  | .dated n => x.names.ok n
  | .table h t _ => h.good x && t.good
  | .total h t o _ _ _ => h.good x && t.good && x.names.ok o
  | .schedule h nm _ bs => h.good x && x.names.ok nm && bs.all (·.good x)
  | .most _ h t _ _ _ cs d => h.good x && t.good && goodRules x h n cs d

theorem noOr_kind (x : Ctx) (r) : noOr (K.kind.toks x.m ++ r) := by cases x.m <;> simp [noOr, K.toks, eat]
theorem noOr_onn (x : Ctx) (r) : noOr (K.onn.toks x.m ++ r) := by cases x.m <;> simp [noOr, K.toks, eat]
theorem noOr_hold (x : Ctx) (e : Elem) (w t r) : noOr (wrHold x.m e w t ++ r) := by
  cases e <;> cases x.m <;> simp [noOr, wrHold, Elem.whoK, Elem.acts, K.toks, eat]
theorem noOr_dot (r) : noOr (Tok.sym '.' :: r) := by simp [noOr, K.toks, eat]

theorem rdItem_wr {x : Ctx} (hx : x.good = true) (n : Nat) (it : Item) (r : List Tok) (hg : it.good x n = true)
    (hr : isPast x.m r = false ∧ (isOther x.m r = false ∧ isSec r = false) ∧ isEntry x.m r = false ∧ isBand x.m r = false) : rdItem x n (strip (wrItem x it) ++ r) = .ok (it, r) := by
  have hf : x.names.fits x.m = true := by simp only [Ctx.good, Bool.and_eq_true] at hx; exact hx.1
  have fk : ∀ k ∈ itemKs, ∀ r, firstK x.m (k.toks x.m ++ r) itemKs = some (k, r) := fun k hk r => firstK_k x.m k hk r
  have dn : noSep (.w "or") [Tok.sym '.'] = true := by simp [noSep]
  cases it with
  | source id t u f => simp [wrItem, rdItem, fk K.source (by simp [itemKs]), bind, Except.bind]
  | decided id t c ct y mo d u f => simp [wrItem, rdItem, fk K.decided (by simp [itemKs]), bind, Except.bind]
  | omits t => simp [wrItem, rdItem, fk K.omits (by simp [itemKs]), bind, Except.bind]
  | fact h t o a =>
    simp only [Item.good, Bool.and_eq_true] at hg
    have h1 : ∀ r, eat (K.within.toks x.m) (K.ask.toks x.m ++ r) = none := fun r => eat_apart _ (by cases x.m <;> rfl)
    have h2 : eat (K.within.toks x.m) (Tok.sym '.' :: r) = none := by cases x.m <;> simp [K.toks, eat]
    have h3 : eat (K.ask.toks x.m) (Tok.sym '.' :: r) = none := by cases x.m <;> simp [K.toks, eat]
    simp only [wrItem, strip_ts, List.append_assoc, rdItem, fk _ (show K.fact ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ hg.2 (by cases o <;> simp only [] <;> split <;> cases x.m <;> simp [noSep, K.toks])]
    by_cases ha : a = ""
    · subst ha; cases o <;> simp [h2, h3]
    · cases o <;> simp [ha, h1]
  | given t c =>
    simp only [Item.good] at hg
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, rdItem, fk _ (show K.given ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdStr_str, expectS_self, List.nil_append]
    rw [readTop_wr hf n c '.' r hg (by decide)]
    simp
  | usual t c =>
    simp only [Item.good] at hg
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, rdItem, fk _ (show K.usual ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdStr_str, expectS_self, List.nil_append]
    rw [readTop_wr hf n c '.' r hg (by decide)]
    simp
  | define h t cs d =>
    simp only [Item.good, Bool.and_eq_true] at hg
    simp only [wrItem, strip_ts, strip_append, List.append_assoc, rdItem, fk _ (show K.define ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ hg.1.2 (by simp [noSep])]
    simp only [List.cons_append, List.nil_append, stop_dot]
    rw [rdRules_wr hf h n cs d r hg.2 hr.2.1]
  | duty h must act cs d =>
    simp only [Item.good, Bool.and_eq_true] at hg
    simp only [wrItem, strip_ts, strip_append, strip_nl, List.append_assoc, rdItem, fk _ (show K.duty ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (by simpa using noOr_dot _)]
    simp only [List.cons_append, List.nil_append, stop_dot]
    cases must with
    | true =>
      simp only [ite_true, eat_app]
      rw [readTop_wr hf n act '.' _ hg.1.2 (by decide)]
      simp only [stop_dot]
      rw [rdRules_wr hf h n cs d r hg.2 hr.2.1]
    | false =>
      have : ∀ r, eat (K.must.toks x.m) (K.mustNot.toks x.m ++ r) = none := fun r => eat_apart _ (by cases x.m <;> rfl)
      simp only [Bool.false_eq_true, ite_false, this, kw_app]
      rw [readTop_wr hf n act '.' _ hg.1.2 (by decide)]
      simp only [stop_dot]
      rw [rdRules_wr hf h n cs d r hg.2 hr.2.1]
  | element e h who t a cs d =>
    simp only [Item.good, Bool.and_eq_true] at hg
    have hrd : ∀ r, rdItem x n (e.k.toks x.m ++ r) = rdElem x n e r := by
      intro r; cases e <;> simp only [rdItem, Elem.k, fk K.right (by simp [itemKs]), fk K.power (by simp [itemKs]), fk K.permission (by simp [itemKs]), fk K.exemption (by simp [itemKs]), fk K.penalty (by simp [itemKs]), fk K.effect (by simp [itemKs]), fk K.procedure (by simp [itemKs]), fk K.meaning (by simp [itemKs])]
    simp only [wrItem, strip_ts, strip_append, List.append_assoc, hrd, rdElem, bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (noOr_hold x e who t _)]
    simp only [List.cons_append, List.nil_append, rdHold_wr, stop_dot]
    rw [rdAct_wr hf n e a _ hg.1.2.1 hg.1.2.2 (wrRules_act x h cs d r)]
    simp only []
    rw [rdRules_wr hf h n cs d r hg.2 hr.2.1]
  | judge h t pin src q ws cs =>
    simp only [Item.good, Bool.and_eq_true, Bool.not_eq_true', List.all_eq_true, List.isEmpty_eq_false_iff] at hg
    obtain ⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩ := hg
    have hl := wrSep_len (sep := .sym ',') (wrWeigh x) (by simp [wrWeigh]) ws
    have hl2 := flatMap_len (fun c => strip (wrPast x c)) (by intro c; simp [wrPast]; omega) cs
    simp only [wrItem, strip_ts, strip_append, strip_nl, List.append_assoc, rdItem, fk _ (show K.judge ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ h1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ h2 (by simp [noSep])]
    simp only [List.cons_append, List.nil_append, List.append_assoc, stop_dot, rdSec_sec, kw_app, rdWord_w, rdStr_str]
    rw [rdSepOf, rdSep_wr (wrWeigh x) (rdWeigh x) (fun p => x.names.ok p.1 = true) (fun _ => True) (fun a r ha _ => rdWeigh_wr x a r ha)
      (fun _ => trivial) _ ws _ h3 (by simp only [List.length_append]; omega) (fun a ha => h4 a ha) trivial (by simp [noSep])]
    simp only [stop_dot, strip_flatMap]
    rw [rdManyOf, rdMany_wr (isPast x.m) (fun c => strip (wrPast x c)) (rdPast x) (fun p => p.at_ ≠ [])
      (by intro a r _; simp [wrPast, isPast]) (fun a r ha => rdPast_wr x a r ha) _ cs r
      (by simp only [List.length_append]; omega) (fun a ha => h5 a ha) hr.1]
  | dated nm =>
    simp only [Item.good] at hg
    simp only [wrItem, strip_ts, List.append_assoc, rdItem, fk _ (show K.dated ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdName_wr x nm _ hg]
    simp
  | table h t es =>
    simp only [Item.good, Bool.and_eq_true] at hg
    have hl := flatMap_len (fun c => strip (wrEntry x c)) (by intro c; simp [wrEntry]; omega) es
    simp only [wrItem, strip_ts, strip_append, List.append_assoc, rdItem, fk _ (show K.table ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ hg.2 (by simp [noSep])]
    simp only [List.cons_append, List.nil_append, stop_dot, strip_flatMap]
    rw [rdManyOf, rdMany_wr (isEntry x.m) (fun c => strip (wrEntry x c)) (rdEntry x) (fun _ => True)
      (by intro a r _; simp [wrEntry, isEntry]) (fun a r _ => rdEntry_wr x a r) _ es r
      (by simp only [List.length_append]; omega) (fun _ _ => trivial) hr.2.2.1]
  | schedule h nm d bs =>
    simp only [Item.good, Bool.and_eq_true, List.all_eq_true] at hg
    have hl := flatMap_len (fun c => strip (wrBand x c)) (by intro c; simp [wrBand]; omega) bs
    simp only [wrItem, strip_ts, strip_append, List.append_assoc, rdItem, fk _ (show K.schedule ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (noOr_onn x _)]
    simp only [kw_app]
    rw [rdName_wr x nm _ hg.1.2]
    simp only [rdRound_wr, List.cons_append, List.nil_append, stop_dot, strip_flatMap]
    rw [rdManyOf, rdMany_wr (isBand x.m) (fun c => strip (wrBand x c)) (rdBand x) (fun b => b.good x = true)
      (by intro a r _; simp [wrBand, isBand]) (fun a r ha => rdBand_wr x a r ha) _ bs r
      (by simp only [List.length_append]; omega) (fun b hb => hg.2 b hb) hr.2.2.2]
  | each g p a =>
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdItem, fk _ (show K.each ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdWord_w, rdStr_str, kw_app, stop_dot]
  | total h t o pin src q =>
    simp only [Item.good, Bool.and_eq_true] at hg
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdItem, fk _ (show K.total ∈ itemKs by simp [itemKs]), bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ hg.1.2 (by cases x.m <;> simp [noSep, K.toks])]
    simp only [kw_app]
    rw [rdName_wr x o _ hg.2]
    simp only [expectS_self, rdSec_sec, kw_app, rdWord_w, rdStr_str, stop_dot]
  | overruled o nw q d f =>
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdItem, fk _ (show K.overruled ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdWord_w, rdStr_str, kw_app]
    rw [rdDay_wr x.m .since d _ (wrSide_since x.m f r)]
    simp only [rdSide_wr, stop_dot]
  | most up h t pin src q cs d =>
    simp only [Item.good, Bool.and_eq_true] at hg
    have hrd : ∀ r, rdItem x n ((kMost up).toks x.m ++ r) = rdMost x n up r := by
      intro r; cases up <;> simp only [rdItem, kMost, fk K.highest (by simp [itemKs]), fk K.lowest (by simp [itemKs]), Bool.false_eq_true, ite_true, ite_false]
    simp only [wrItem, strip_ts, strip_append, strip_nl, List.append_assoc, hrd, rdMost, bind, Except.bind]
    rw [rdHead_wr hx h _ hg.1.1 (noOr_kind x _)]
    simp only [kw_app]
    rw [rdTy_wr t _ hg.1.2 (by simp [noSep])]
    simp only [List.cons_append, List.nil_append, List.append_assoc, stop_dot, kw_app, rdSec_sec, rdWord_w, rdStr_str]
    rw [rdRules_wr hf h n cs d r hg.2 hr.2.1]
  | claim id t hyp c =>
    simp only [Item.good, Bool.and_eq_true] at hg
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, rdItem, fk _ (show K.claim ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdWord_w, rdStr_str, expectS_self, List.nil_append]
    cases hyp with
    | some hy =>
      simp only [List.append_assoc, List.cons_append, List.nil_append, eat_app]
      rw [readTop_wr hf n hy ',' _ hg.1 (by decide)]
      simp only [expectS_self, kw_app]
      rw [readTop_wr hf n c '.' r hg.2 (by decide)]
      simp
    | none =>
      have : ∀ r, eat (K.when.toks x.m) (K.thenn.toks x.m ++ r) = none := fun r => eat_apart _ (by cases x.m <;> rfl)
      simp only [List.nil_append, this, kw_app]
      rw [readTop_wr hf n c '.' r hg.2 (by decide)]
      simp
  | question t ns =>
    simp only [Item.good, Bool.and_eq_true, Bool.not_eq_true', List.all_eq_true, List.isEmpty_eq_false_iff] at hg
    have hl := wrSep_len (sep := .sym ',') (wrName x) (by simp [wrName]) ns
    simp only [wrItem, strip_ts, List.append_assoc, List.cons_append, rdItem, fk _ (show K.question ∈ itemKs by simp [itemKs]), bind,
      Except.bind, rdStr_str, kw_app, List.nil_append]
    rw [rdSepOf, rdSep_wr (wrName x) (rdName x) (fun p => x.names.ok p = true) (fun _ => True) (fun a r ha _ => rdName_wr x a r ha)
      (fun _ => trivial) _ ns _ hg.1 (by simp only [List.length_append]; omega) (fun a ha => hg.2 a ha) trivial (by simp [noSep])]
    simp

/-! ## The whole law -/

def itemK : Item → K
  | .source .. => .source | .decided .. => .decided | .fact .. => .fact | .given .. => .given | .usual .. => .usual | .define .. => .define
  | .duty .. => .duty | .judge .. => .judge | .claim .. => .claim | .question .. => .question | .omits .. => .omits
  | .dated .. => .dated | .table .. => .table | .schedule .. => .schedule | .each .. => .each | .total .. => .total | .most up .. => kMost up
  | .overruled .. => .overruled | .element e .. => e.k

theorem wrItem_head (x : Ctx) (it : Item) : ∃ Y, strip (wrItem x it) = (itemK it).toks x.m ++ Y := by
  cases it <;> simp only [wrItem, strip_append, strip_ts, List.append_assoc, itemK] <;> exact ⟨_, rfl⟩

theorem wrItem_next (x : Ctx) (it : Item) (r : List Tok) :
    isPast x.m (strip (wrItem x it) ++ r) = false ∧ (isOther x.m (strip (wrItem x it) ++ r) = false ∧ isSec (strip (wrItem x it) ++ r) = false) ∧
      isEntry x.m (strip (wrItem x it) ++ r) = false ∧ isBand x.m (strip (wrItem x it) ++ r) = false := by
  obtain ⟨Y, h⟩ := wrItem_head x it
  have h1 : ∀ r, eat (K.past.toks x.m) ((itemK it).toks x.m ++ r) = none := fun r =>
    eat_apart r (by cases it <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl))
  have h2 : ∀ r, eat (K.otherwise.toks x.m) ((itemK it).toks x.m ++ r) = none := fun r =>
    eat_apart r (by cases it <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl))
  have h3 : ∀ r, eat (K.entry.toks x.m) ((itemK it).toks x.m ++ r) = none := fun r =>
    eat_apart r (by cases it <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl))
  have h4 : ∀ r, eat (K.over.toks x.m) ((itemK it).toks x.m ++ r) = none := fun r =>
    eat_apart r (by cases it <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl))
  refine ⟨by simp [h, isPast, h1], ⟨by simp [h, isOther, h2], ?_⟩, by simp [h, isEntry, h3], by simp [h, isBand, h4]⟩
  rw [h]
  cases it <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl)

/-- Items up to the end of the text. -/
def rdItems (x : Ctx) (n : Nat) : Nat → List Tok → Except Err (List Item)
  | 0, ts => fail "too long" ts
  | _ + 1, [] => .ok []
  | k + 1, ts => do let (a, r) ← rdItem x n ts; let as ← rdItems x n k r; .ok (a :: as)

theorem rdItems_wr {x : Ctx} (hx : x.good = true) (n : Nat) : ∀ (k : Nat) (its : List Item), its.length < k →
    its.all (·.good x n) = true → rdItems x n k (its.flatMap fun i => strip (wrItem x i)) = .ok its
  | 0, _, h, _ => by omega
  | _ + 1, [], _, _ => rfl
  | k + 1, it :: its, h, hg => by
    simp only [List.all_cons, Bool.and_eq_true] at hg
    have hp : isPast x.m (its.flatMap fun i => strip (wrItem x i)) = false ∧ (isOther x.m (its.flatMap fun i => strip (wrItem x i)) = false ∧
        isSec (its.flatMap fun i => strip (wrItem x i)) = false) ∧ isEntry x.m (its.flatMap fun i => strip (wrItem x i)) = false ∧
        isBand x.m (its.flatMap fun i => strip (wrItem x i)) = false := by
      cases its with
      | nil => cases x.m <;> exact ⟨rfl, ⟨rfl, rfl⟩, rfl, rfl⟩
      | cons j js => simp only [List.flatMap_cons]; exact wrItem_next x j _
    have h1 := rdItem_wr hx n it _ hg.1 hp
    simp only [List.flatMap_cons]
    rw [rdItems]
    · rw [h1]
      simp only [bind, Except.bind]
      rw [rdItems_wr hx n k its (by simpa using h) hg.2]
    · intro h0
      obtain ⟨Y, hY⟩ := wrItem_head x it
      rw [hY] at h0
      have : (itemK it).toks x.m ≠ [] := by cases it <;> cases x.m <;> first | (simp [itemK, K.toks]; done) | (rename_i up _ _ _ _ _ _ _; cases up <;> simp [itemK, kMost, K.toks]) | (rename_i e _ _ _ _ _ _; cases e <;> simp [itemK, Elem.k, K.toks])
      simp_all

/-- One line of the list of terms, in prose. -/
def wrTerm (h : Head) : List Piece :=
  .nl 4 :: ts (.str h.name :: .sym ':' :: .w h.pos :: ((match h.neg with | some s => [.sym ',', .w "or", .w "else", .w s] | none => []) ++ [.sym '.']))

def rdTerm (ts : List Tok) : Res(Head) :=
  match ts with
  | .str n :: .sym _ :: .w p :: .sym _ :: .w a :: .w _ :: .w q :: r =>
    if a = "or" then .ok (⟨n, p, some q⟩, stop r) else .ok (⟨n, p, none⟩, .w a :: ts.drop 5)
  | .str n :: .sym _ :: .w p :: r => .ok (⟨n, p, none⟩, stop r)
  | _ => fail "expected a term" ts

def isTerm : List Tok → Bool | .str _ :: _ => true | _ => false

theorem rdTerm_wr (h : Head) (r : List Tok) (hr : ∀ a b, r = .w a :: b → a ≠ "or") (hd : ∀ a b, r = .w a :: b → True) :
    rdTerm (strip (wrTerm h) ++ r) = .ok (h, r) := by
  obtain ⟨n, p, q⟩ := h
  cases q with
  | some q => simp [wrTerm, rdTerm]
  | none =>
    simp only [wrTerm, strip_nl, strip_ts, List.nil_append, List.cons_append]
    unfold rdTerm
    split
    · next h =>
      simp only [List.cons.injEq, Tok.str.injEq, Tok.w.injEq] at h
      obtain ⟨rfl, _, rfl, _, rfl⟩ := h
      simp [hr _ _ rfl]
    · next h => simp only [List.cons.injEq, Tok.str.injEq, Tok.w.injEq] at h; obtain ⟨rfl, _, rfl, rfl⟩ := h; simp
    · next h => exact absurd rfl (h n ':' p (.sym '.' :: r))

/-- Nesting deeper than this is refused. -/
def fuel : Nat := 100000

def ctxOf (m : Mode) (ext : List Head) (l : Law) : Ctx := ⟨m, match m with | .code => [] | .prose => ext ++ heads l.items⟩

def wrBody (x : Ctx) (l : Law) : List Piece :=
  ts (K.law.toks x.m ++ (.w l.id :: .str l.title :: (K.of.toks x.m ++ [.str l.place, .sym '.']))) ++
  (if l.uses.isEmpty then [] else .nl 0 :: ts (K.uses.toks x.m ++ (wrSep (.sym ',') (fun u => [.w u]) l.uses ++ [.sym '.']))) ++
  l.items.flatMap fun i => .nl 0 :: .nl 0 :: wrItem x i

def rdBody (x : Ctx) (ts : List Tok) : Except Err Law := do
  let r ← kw x.m .law ts
  let (id, r) ← rdWord "the short name of the law" r
  let (t, r) ← rdStr "the title of the law" r
  let r ← kw x.m .of r
  let (p, r) ← rdStr "the place whose law it is" r
  let r := stop r
  let (us, r) ← match eat (K.uses.toks x.m) r with
    | some r => do let (us, r) ← rdSepOf (.sym ',') (rdWord "the short name of a law") r; .ok (us, stop r)
    | none => (.ok ([], r) : Res(List String))
  let its ← rdItems x fuel (r.length + 1) r
  .ok ⟨id, t, p, us, its⟩

/-- A law in code or prose. Prose begins with the list of terms; `ext` are the terms of the laws it is read with. -/
def wrLaw (m : Mode) (ext : List Head) (l : Law) : List Piece :=
  let x := ctxOf m ext l
  match m with
  | .code => wrBody x l
  | .prose => ts (K.terms.toks .prose) ++ (x.hs.flatMap wrTerm ++ (.nl 0 :: .nl 0 :: wrBody x l))

def rdLaw (m : Mode) (ts : List Tok) : Except Err Law :=
  match m with
  | .code => rdBody ⟨.code, []⟩ ts
  | .prose => do
    let r ← kw .prose .terms ts
    let (hs, r) ← rdManyOf isTerm rdTerm r
    rdBody ⟨.prose, hs⟩ r

/-- The law can be written in this form: its names can be told apart, and each token survives as text. The compiler
checks this and refuses a law that fails it. -/
def Law.writable (m : Mode) (ext : List Head) (l : Law) : Bool :=
  let x := ctxOf m ext l
  x.good && l.items.all (·.good x fuel) && (strip (wrLaw m ext l)).all (·.ok m)

theorem K.toks_pos (m : Mode) (k : K) : 0 < (k.toks m).length := by cases m <;> cases k <;> simp [K.toks]

theorem rdBody_wr {x : Ctx} (hx : x.good = true) (l : Law) (hg : l.items.all (·.good x fuel) = true) :
    rdBody x (strip (wrBody x l)) = .ok l := by
  obtain ⟨id, t, p, us, its⟩ := l
  simp only at hg
  have hit : ∀ (its : List Item), (its.flatMap fun a => strip (.nl 0 :: .nl 0 :: wrItem x a)) = its.flatMap fun i => strip (wrItem x i) := by
    intro its; simp
  have hlen := flatMap_len (fun i => strip (wrItem x i)) (by
    intro i; obtain ⟨Y, h⟩ := wrItem_head x i
    rw [h, List.length_append]
    have := K.toks_pos x.m (itemK i)
    omega) its
  have hits := rdItems_wr hx fuel _ its (Nat.lt_succ_of_le hlen) hg
  simp only [wrBody, strip_append, strip_ts, List.append_assoc, List.cons_append, List.nil_append, rdBody, kw_app, bind, Except.bind,
    rdWord_w, rdStr_str, stop_dot, strip_flatMap, hit]
  cases us with
  | nil =>
    have : eat (K.uses.toks x.m) (its.flatMap fun i => strip (wrItem x i)) = none := by
      cases its with
      | nil => cases x.m <;> simp [K.toks, eat]
      | cons i is =>
        obtain ⟨Y, h⟩ := wrItem_head x i
        simp only [List.flatMap_cons, h, List.append_assoc]
        exact eat_apart _ (by cases i <;> cases x.m <;> first | rfl | (rename_i up _ _ _ _ _ _ _; cases up <;> rfl) | (rename_i e _ _ _ _ _ _; cases e <;> rfl))
    simp only [List.isEmpty_nil, ite_true, strip_nil, List.nil_append, this, hits]
  | cons u us =>
    have hl := wrSep_len (sep := .sym ',') (fun u => [Tok.w u]) (by simp) (u :: us)
    simp only [List.isEmpty_cons, Bool.false_eq_true, ite_false, strip_nl, strip_ts, List.append_assoc, eat_app, List.cons_append, List.nil_append]
    rw [rdSepOf, rdSep_wr (fun u => [Tok.w u]) (rdWord "the short name of a law") (fun _ => True) (fun _ => True) (by intro a r _ _; rfl)
      (fun _ => trivial) _ (u :: us) _ (by simp) (by simp only [List.length_append]; omega) (by simp) trivial (by simp [noSep])]
    simp only [stop_dot, hits]

theorem rdLaw_wr (m : Mode) (ext : List Head) (l : Law) (h : l.writable m ext = true) : rdLaw m (strip (wrLaw m ext l)) = .ok l := by
  simp only [Law.writable, Bool.and_eq_true] at h
  obtain ⟨⟨hx, hg⟩, _⟩ := h
  cases m with
  | code => exact rdBody_wr hx l hg
  | prose =>
    have hb : ∃ Y, strip (wrBody (ctxOf .prose ext l) l) = .w "Law" :: Y := by
      simp only [wrBody, ctxOf, strip_append, strip_ts, K.toks, List.cons_append, List.nil_append]
      exact ⟨_, rfl⟩
    obtain ⟨Y, hY⟩ := hb
    have hmain := rdBody_wr hx l hg
    simp only [wrLaw, strip_append, strip_ts, strip_nl, strip_flatMap, rdLaw, kw_app, bind, Except.bind]
    have hlen := flatMap_len (fun h => strip (wrTerm h)) (by intro c; simp [wrTerm]) (ctxOf .prose ext l).hs
    have hterm : ∀ (n : Nat) (hs : List Head) (r : List Tok), hs.length < n → (∃ Y, r = .w "Law" :: Y) →
        rdMany isTerm rdTerm n (hs.flatMap (fun h => strip (wrTerm h)) ++ r) = .ok (hs, r) := by
      intro n
      induction n with
      | zero => intro hs r h; omega
      | succ n ih =>
        intro hs r hn hr
        cases hs with
        | nil => obtain ⟨Y, rfl⟩ := hr; simp [rdMany, isTerm]
        | cons h hs =>
          have hnext : ∀ a b, hs.flatMap (fun h => strip (wrTerm h)) ++ r = .w a :: b → a ≠ "or" := by
            intro a b e
            cases hs with
            | nil => obtain ⟨Y, rfl⟩ := hr; simp at e; rintro rfl; simp at e
            | cons h' hs => simp [wrTerm] at e
          have h1 := rdTerm_wr h (hs.flatMap (fun h => strip (wrTerm h)) ++ r) hnext (fun _ _ _ => trivial)
          have ht : isTerm (strip (wrTerm h) ++ (hs.flatMap (fun h => strip (wrTerm h)) ++ r)) = true := by simp [wrTerm, isTerm]
          simp only [List.flatMap_cons, List.append_assoc, rdMany, ht, ite_true, h1, bind, Except.bind]
          rw [ih hs r (by simpa using hn) hr]
    rw [rdManyOf, hterm _ _ _ (by simp only [List.length_append]; omega) ⟨Y, hY⟩]
    exact hmain

/-! ## The compiler, both ways -/

/-- In prose, each point of a list stands on a line of its own. -/
def layout : List Piece → List Piece
  | [] => []
  | .t (.mark p) :: ps => .nl (4 * p.length + 8) :: .t (.mark p) :: layout ps
  | p :: ps => p :: layout ps

theorem strip_layout : ∀ ps, strip (layout ps) = strip ps
  | [] => rfl
  | .nl _ :: ps => by simp [layout, strip_layout ps]
  | .t x :: ps => by cases x <;> simp [layout, strip_layout ps]

/-- The text of a law, as code or as prose. -/
def Law.write (m : Mode) (ext : List Head) (l : Law) : String := Lang.write m (layout (wrLaw m ext l))

/-- Read a law from text. -/
def parse (m : Mode) (s : String) : Except Err Law := rdLaw m (lex m s)

/-- **Law to code and back, code to law and back.** Whatever law it is, reading what the compiler wrote gives exactly
that law again, for both forms. -/
theorem Law.read_write (m : Mode) (ext : List Head) (l : Law) (h : l.writable m ext = true) : parse m (l.write m ext) = .ok l := by
  have hok : (strip (wrLaw m ext l)).all (·.ok m) = true := by
    simp only [Law.writable, Bool.and_eq_true] at h; exact h.2
  have hok : (strip (layout (wrLaw m ext l))).all (·.ok m) = true := by rw [strip_layout]; exact hok
  simp only [parse, Law.write, lex_write m _ hok, strip_layout]
  exact rdLaw_wr m ext l h

/-- Two laws with the same prose are the same law: the prose hides nothing. -/
theorem Law.write_inj (m : Mode) (ext : List Head) (a b : Law) (ha : a.writable m ext = true) (hb : b.writable m ext = true)
    (h : a.write m ext = b.write m ext) : a = b := by
  have h1 := a.read_write m ext ha
  rw [h, b.read_write m ext hb] at h1
  exact (Except.ok.inj h1).symm

end Eagle.Lang

/-!
# Words

Both ways of writing a law, as code and as prose, are made of the same tokens. This file turns tokens into text and
text into tokens, and proves that going there and back loses nothing (`lex_render`).

A term such as "the employee's weekly wage" is one token. In text its spaces are no-break spaces, which look the same
and keep the term in one piece, so prose can use the words of the law and still be read without guessing.
-/

namespace Eagle.Lang

inductive Tok where
  | w (s : String)
  | str (s : String)
  | sym (c : Char)
  /-- a provision: `§64(1)(b)` -/
  | sec (s : String)
  | num (n : Nat)
  | money (cents : Nat)
  | date (y m d : Nat)
  /-- the number of an item in a list: `(2.1)` -/
  | mark (p : List Nat)
deriving DecidableEq, Repr, Inhabited

/-- Which of the two ways of writing. -/
inductive Mode where
  | code
  | prose
deriving DecidableEq, Repr, Inhabited

def nbsp : Char := '\u00a0'
def isSpace (c : Char) : Bool := c == ' ' || c == '\n' || c == '\t' || c == '\r'
def isPunct (c : Char) : Bool := c == ',' || c == ';' || c == ':' || c == '.'
def isOpen (c : Char) : Bool := c == '(' || c == '['
def isClose (c : Char) : Bool := c == ')' || c == ']'
def openQ : Mode → Char | .code => '"' | .prose => '“'
def closeQ : Mode → Char | .code => '"' | .prose => '”'

/-- Characters that stand alone as a token. In prose `(` begins the number of an item. -/
def isSym (m : Mode) (c : Char) : Bool := isPunct c || isClose c || c == '[' || (m == .code && c == '(')

def startsBreak : List Char → Bool
  | [] => true
  | d :: _ => isSpace d || isClose d

/-- Read to the end of a word. A comma or full stop belongs to the word unless a space follows it. `raw` words, which
are provisions and item numbers, may hold brackets. -/
def takeW (raw : Bool) : List Char → List Char × List Char
  | [] => ([], [])
  | c :: cs =>
    if isSpace c || (!raw && (isOpen c || isClose c)) || (isPunct c && startsBreak cs) then ([], c :: cs)
    else let r := takeW raw cs; (c :: r.1, r.2)

def takeQ (q : Char) : List Char → List Char × List Char
  | [] => ([], [])
  | c :: cs => if c == q then ([], cs) else let r := takeQ q cs; (c :: r.1, r.2)

/-! ## Numbers and dates -/

def isDigit (c : Char) : Bool := '0' ≤ c && c ≤ '9'

/-- Digits with commas: `2,500,000`. -/
def digits (n : Nat) : List Char :=
  let ds := (toString n).toList
  let rec go : List Char → List Char
    | [] => []
    | c :: cs => if cs.length % 3 == 0 && !cs.isEmpty then c :: ',' :: go cs else c :: go cs
  go ds

/-- A whole number. Commas may be left out, but where they stand they set off three digits each: `1,20` is no number. -/
def natOf? (cs : List Char) : Option Nat :=
  let ds := cs.filter (· != ',')
  if ds.isEmpty || !ds.all isDigit then none else
  let n := ds.foldl (fun n c => n * 10 + (c.toNat - '0'.toNat)) 0
  if cs.contains ',' && digits n != cs then none else some n

def pad2 (n : Nat) : List Char := if n < 10 then '0' :: (toString n).toList else (toString n).toList

def monthNames : List String :=
  ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]

def splitOn (q : Char) : List Char → List (List Char)
  | [] => [[]]
  | c :: cs =>
    if c == q then [] :: splitOn q cs
    else match splitOn q cs with
      | r :: rs => (c :: r) :: rs
      | [] => [[c]]

def dateOf? (cs : List Char) : Option Tok :=
  match splitOn '-' cs with
  | [y, m, d] =>
    match natOf? y, natOf? m, natOf? d with
    | some y', some m', some d' => if y.length == 4 && m.length == 2 && d.length == 2 then some (.date y' m' d') else none
    | _, _, _ => none
  | _ =>
    match splitOn nbsp cs with
    | [m, d, y] =>
      match monthNames.idxOf? (String.ofList m), natOf? (d.filter (· != ',')), natOf? y with
      | some i, some d', some y' => if y.length == 4 then some (.date y' (i + 1) d') else none
      | _, _, _ => none
    | _ => none

def moneyOf? (cs : List Char) : Option Tok :=
  match splitOn '.' cs with
  | [a] => (natOf? a).map fun n => .money (n * 100)
  | [a, b] => if b.length == 2 then do some (.money ((← natOf? a) * 100 + (← natOf? b))) else none
  | _ => none

def markOf? (cs : List Char) : Option Tok :=
  match cs.getLast? with
  | some ')' => ((splitOn '.' cs.dropLast).mapM natOf?).map .mark
  | _ => none

def unspace (cs : List Char) : String := String.ofList (cs.map fun c => if c == nbsp then ' ' else c)
def respace (s : String) : List Char := s.toList.map fun c => if c == ' ' then nbsp else c

/-- What a word is. `3/2` is read as three tokens. -/
def classify (cs : List Char) : List Tok :=
  match cs with
  | '§' :: r => [.sec (unspace r)]
  | '(' :: r => match markOf? r with | some t => [t] | none => [.sym '(', .w (unspace r)]
  | '$' :: r => match moneyOf? r with | some t => [t] | none => [.w (unspace cs)]
  | _ =>
    match natOf? cs with
    | some n => [.num n]
    | none =>
      match dateOf? cs with
      | some t => [t]
      | none =>
        match splitOn '/' cs with
        | [a, b] => match natOf? a, natOf? b with
          | some x, some y => [.num x, .w "/", .num y]
          | _, _ => [.w (unspace cs)]
        | _ => [.w (unspace cs)]

/-! ## Text to tokens -/

def isRaw (m : Mode) (c : Char) : Bool := c == '§' || (m == .prose && c == '(')

def skipLine : List Char → List Char
  | [] => []
  | c :: cs => if c == '\n' then cs else skipLine cs

def isComment (m : Mode) : List Char → Bool
  | '-' :: '-' :: _ => m == .code
  | _ => false

/-- Each token comes with the number of characters left where it began, to say where an error is. -/
def lexGo (m : Mode) : Nat → List Char → List (Tok × Nat)
  | 0, _ => []
  | _ + 1, [] => []
  | n + 1, c :: cs =>
    if isSpace c then lexGo m n cs
    else if isComment m (c :: cs) then lexGo m n (skipLine cs)
    else if isSym m c then (.sym c, cs.length + 1) :: lexGo m n cs
    else if c == openQ m then
      let r := takeQ (closeQ m) cs
      (.str (String.ofList r.1), cs.length + 1) :: lexGo m n r.2
    else
      let r := takeW (isRaw m c) (c :: cs)
      -- `takeW` always moves on here, except at a stray bracket, which is skipped as a word of its own
      if r.1.isEmpty then (.w (String.ofList [c]), cs.length + 1) :: lexGo m n cs
      else (classify r.1).map (·, cs.length + 1) ++ lexGo m n r.2

def lexPos (m : Mode) (s : String) : List (Tok × Nat) := lexGo m (s.toList.length + 1) s.toList
def lex (m : Mode) (s : String) : List Tok := (lexPos m s).map (·.1)

/-- The same, but each token comes with the text left where it began. To count its characters at every token takes long in a long text,
and only a mistake needs the count, for one token. -/
def lexRest (m : Mode) : Nat → List Char → List (Tok × List Char)
  | 0, _ => []
  | _ + 1, [] => []
  | n + 1, c :: cs =>
    if isSpace c then lexRest m n cs
    else if isComment m (c :: cs) then lexRest m n (skipLine cs)
    else if isSym m c then (.sym c, c :: cs) :: lexRest m n cs
    else if c == openQ m then
      let r := takeQ (closeQ m) cs
      (.str (String.ofList r.1), c :: cs) :: lexRest m n r.2
    else
      let r := takeW (isRaw m c) (c :: cs)
      if r.1.isEmpty then (.w (String.ofList [c]), c :: cs) :: lexRest m n cs
      else (classify r.1).map (·, c :: cs) ++ lexRest m n r.2

theorem lexGo_rest (m : Mode) : ∀ (n : Nat) (cs : List Char), lexGo m n cs = (lexRest m n cs).map fun p => (p.1, p.2.length)
  | 0, _ => rfl
  | _ + 1, [] => rfl
  | n + 1, c :: cs => by
    simp only [lexRest, lexGo, lexGo_rest m n]
    repeat' split
    all_goals simp [Function.comp_def]

def lexQuick (m : Mode) (s : String) : List Tok := (lexRest m (s.toList.length + 1) s.toList).map (·.1)

/-- The compiled program reads with `lexQuick`; the theorems speak of `lex`. -/
@[csimp] theorem lex_eq : @lex = @lexQuick := by
  funext m s; simp [lex, lexPos, lexQuick, lexGo_rest, Function.comp_def]

/-- The number of characters left where token `k` began. -/
def leftAt (m : Mode) (s : String) (k : Nat) : Option Nat := (lexRest m (s.toList.length + 1) s.toList)[k]?.map (·.2.length)

theorem leftAt_eq (m : Mode) (s : String) (k : Nat) : leftAt m s k = (lexPos m s)[k]?.map (·.2) := by
  simp [leftAt, lexPos, lexGo_rest, Function.comp_def]

/-! ## Tokens to text -/

def intercalateDots : List Nat → List Char
  | [] => []
  | [n] => (toString n).toList
  | n :: ns => (toString n).toList ++ '.' :: intercalateDots ns

def Tok.chars (m : Mode) : Tok → List Char
  | .w s => respace s
  | .str s => openQ m :: (s.toList ++ [closeQ m])
  | .sym c => [c]
  | .sec s => '§' :: respace s
  | .num n => digits n
  | .money c => '$' :: (digits (c / 100) ++ (if c % 100 == 0 then [] else '.' :: pad2 (c % 100)))
  | .date y mo d =>
    match m with
    | .code => (toString y).toList ++ '-' :: pad2 mo ++ '-' :: pad2 d
    | .prose => (monthNames.getD (mo - 1) "").toList ++ nbsp :: (toString d).toList ++ ',' :: nbsp :: (toString y).toList
  | .mark p => '(' :: (intercalateDots p ++ [')'])

/-- The token survives being written and read. The compiler checks this for every token it writes. -/
def Tok.ok (m : Mode) (t : Tok) : Bool :=
  match t with
  | .sym c => isSym m c
  | .str s => !(s.toList.contains (closeQ m))
  | t =>
    match t.chars m with
    | [] => false
    | c :: cs =>
      !isSpace c && !isComment m (c :: cs) && !isSym m c && c != openQ m &&
      takeW (isRaw m c) (c :: cs ++ [' ']) == (c :: cs, [' ']) && classify (c :: cs) == [t]

inductive Piece where
  | t (x : Tok)
  /-- a new line, indented -/
  | nl (indent : Nat)
deriving Repr, Inhabited

def strip : List Piece → List Tok
  | [] => []
  | .t x :: ps => x :: strip ps
  | .nl _ :: ps => strip ps

/-- No space is needed between these two tokens. -/
def glued : Option Tok → Tok → Bool
  | some (.sym c), .sym d => isOpen c || (isClose c && (isClose d || isPunct d))
  | some (.sym c), _ => isOpen c
  | some (.sec _), .sym d => isPunct d
  | some (.mark _), _ => false
  | some _, .sym d => isPunct d || isClose d
  | some _, _ => false
  | none, _ => true

def render (m : Mode) : Option Tok → List Piece → List Char
  | _, [] => []
  | _, .nl k :: ps => '\n' :: (List.replicate k ' ' ++ render m none ps)
  | prev, .t x :: ps => (if glued prev x then [] else [' ']) ++ (x.chars m ++ render m (some x) ps)

/-! ## There and back -/

theorem takeW_app {raw : Bool} : ∀ (a : List Char) (r : List Char),
    takeW raw (a ++ [' ']) = (a, [' ']) →
    (r = [] ∨ ∃ c cs, r = c :: cs ∧ (isSpace c = true ∨ (raw = false ∧ isClose c = true) ∨ (isPunct c = true ∧ startsBreak cs = true))) →
    takeW raw (a ++ r) = (a, r)
  | [], r, _, hr => by
    rcases hr with rfl | ⟨c, cs, rfl, h⟩
    · rfl
    · rcases h with h | h | h <;> simp [takeW, h]
  | c :: a, r, h, hr => by
    simp only [List.cons_append, takeW] at h ⊢
    split at h
    · simp at h
    · next hc =>
      simp only [Prod.mk.injEq, List.cons.injEq, true_and] at h
      have ih := takeW_app a r (by ext1 <;> simp [h]) hr
      have hs : startsBreak (a ++ [' ']) = false ∨ isPunct c = false := by
        cases h1 : isPunct c <;> cases h2 : startsBreak (a ++ [' ']) <;> simp_all
      have hc' : (isSpace c || (!raw && (isOpen c || isClose c)) || (isPunct c && startsBreak (a ++ r))) = false := by
        rcases hs with hs | hs
        · cases a with
          | nil => simp [startsBreak, isSpace] at hs
          | cons d a => simp_all [startsBreak]
        · simp_all
      simp [hc', ih]

theorem takeQ_app {q : Char} : ∀ (a r : List Char), a.contains q = false → takeQ q (a ++ q :: r) = (a, r)
  | [], r, _ => by simp [takeQ]
  | c :: a, r, h => by
    simp only [List.contains_cons, Bool.or_eq_false_iff] at h
    have hc : (c == q) = false := by
      have := h.1
      simp only [beq_eq_false_iff_ne, ne_eq] at this ⊢
      exact fun e => this e.symm
    simp [takeQ, hc, takeQ_app a r h.2]

theorem ofList_toList (s : String) : String.ofList s.toList = s := by simp

/-- What follows a token lets the token end. -/
def Ends (x : Tok) (r : List Char) : Prop :=
  r = [] ∨ ∃ c cs, r = c :: cs ∧
    (isSpace c = true ∨ (isClose c = true ∧ (∀ s, x ≠ .sec s) ∧ ∀ p, x ≠ .mark p) ∨ (isPunct c = true ∧ startsBreak cs = true))

theorem render_punct {m c} (hc : isPunct c = true) : ∀ ps, startsBreak (render m (some (.sym c)) ps) = true
  | [] => rfl
  | .nl k :: ps => by simp [render, startsBreak, isSpace]
  | .t x :: ps => by
    have h1 : isOpen c = false := by revert hc; simp only [isPunct, isOpen]; intro hc; simp at hc; rcases hc with ((rfl | rfl) | rfl) | rfl <;> rfl
    have h2 : isClose c = false := by revert hc; simp only [isPunct, isClose]; intro hc; simp at hc; rcases hc with ((rfl | rfl) | rfl) | rfl <;> rfl
    cases x <;> simp [render, glued, h1, h2, startsBreak, isSpace]

theorem render_ends {m} (x : Tok) (hx : ∀ c, x ≠ .sym c) : ∀ ps, Ends x (render m (some x) ps)
  | [] => .inl rfl
  | .nl k :: ps => .inr ⟨'\n', _, rfl, .inl rfl⟩
  | .t y :: ps => by
    cases hg : glued (some x) y with
    | false => exact .inr ⟨' ', y.chars m ++ render m (some y) ps, by simp [render, hg], .inl rfl⟩
    | true =>
      cases y with
      | sym d =>
        refine .inr ⟨d, render m (some (.sym d)) ps, by simp [render, hg, Tok.chars], ?_⟩
        by_cases hp : isPunct d = true
        · exact .inr (.inr ⟨hp, render_punct hp ps⟩)
        · have hd : isClose d = true ∧ (∀ s, x ≠ .sec s) ∧ ∀ p, x ≠ .mark p := by
            cases x <;> simp_all [glued]
          exact .inr (.inl hd)
      | _ => cases x <;> simp_all [glued]

theorem lexGo_mono {m} : ∀ (n k : Nat) (cs : List Char), cs.length < n → cs.length < k → lexGo m n cs = lexGo m k cs := by
  intro n
  induction n with
  | zero => intro k cs h; omega
  | succ n ih =>
    intro k cs h hk
    cases k with
    | zero => omega
    | succ k =>
      cases cs with
      | nil => rfl
      | cons c cs =>
        have skip_len : ∀ l : List Char, (skipLine l).length ≤ l.length := by
          intro l; induction l with
          | nil => simp [skipLine]
          | cons c l ih => simp only [skipLine]; split <;> simp <;> omega
        have takeQ_len : ∀ (q : Char) (l : List Char), (takeQ q l).2.length ≤ l.length := by
          intro q l; induction l with
          | nil => simp [takeQ]
          | cons c l ih => simp only [takeQ]; split <;> simp <;> omega
        have takeW_len : ∀ (raw : Bool) (l : List Char), (takeW raw l).1.length + (takeW raw l).2.length = l.length := by
          intro raw l; induction l with
          | nil => simp [takeW]
          | cons c l ih => simp only [takeW]; split <;> simp <;> omega
        simp only [List.length_cons] at h hk
        simp only [lexGo]
        have s1 := skip_len cs
        have s2 := takeQ_len (closeQ m) cs
        have s3 := takeW_len (isRaw m c) (c :: cs)
        simp only [List.length_cons] at s3
        rw [ih k cs (by omega) (by omega), ih k (skipLine cs) (by omega) (by omega),
          ih k (takeQ (closeQ m) cs).2 (by omega) (by omega)]
        split
        · rfl
        · split
          · rfl
          · split
            · rfl
            · split
              · rfl
              · split
                · rfl
                · next he =>
                  have : 0 < (takeW (isRaw m c) (c :: cs)).1.length := by
                    cases hq : (takeW (isRaw m c) (c :: cs)).1 <;> simp_all
                  rw [ih k _ (by omega) (by omega)]

/-- Reading one written token, whatever comes after it. -/
theorem lexGo_tok {m} (x : Tok) (hx : x.ok m = true) (ps : List Piece) (n : Nat)
    (hn : (x.chars m ++ render m (some x) ps).length < n) :
    (lexGo m n (x.chars m ++ render m (some x) ps)).map (·.1) =
      x :: (lexGo m n (render m (some x) ps)).map (·.1) := by
  have main : (∀ c, x ≠ .sym c) → (∀ s, x ≠ .str s) →
      (lexGo m n (x.chars m ++ render m (some x) ps)).map (·.1) =
        x :: (lexGo m n (render m (some x) ps)).map (·.1) := by
    intro hs hq
    have hok : (match x.chars m with
        | [] => false
        | c :: cs => !isSpace c && !isComment m (c :: cs) && !isSym m c && c != openQ m &&
            takeW (isRaw m c) (c :: cs ++ [' ']) == (c :: cs, [' ']) && classify (c :: cs) == [x]) = true := by
      cases x <;> first | exact absurd rfl (hs _) | exact absurd rfl (hq _) | exact hx
    generalize hr : render m (some x) ps = r at hn ⊢
    have he : Ends x r := hr ▸ render_ends x hs ps
    cases hc : x.chars m with
    | nil => simp [hc] at hok
    | cons c cs =>
      rw [hc] at hok hn
      simp only [Bool.and_eq_true, Bool.not_eq_true', beq_iff_eq, bne_iff_ne] at hok
      obtain ⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩ := hok
      have hraw : isRaw m c = true → (∃ s, x = .sec s) ∨ ∃ p, x = .mark p := by
        intro hw
        have h6' := h6
        simp only [isRaw, Bool.or_eq_true, beq_iff_eq, Bool.and_eq_true] at hw
        rcases hw with rfl | ⟨_, rfl⟩
        · simp only [classify] at h6'; exact .inl ⟨_, (by simpa using h6'.symm)⟩
        · simp only [classify] at h6'
          split at h6'
          · next t ht =>
            simp only [markOf?] at ht
            split at ht
            · simp only [Option.map_eq_some_iff] at ht
              obtain ⟨p, _, rfl⟩ := ht
              exact .inr ⟨p, by simpa using h6'.symm⟩
            · simp at ht
          · simp at h6'
      have ht := takeW_app (raw := isRaw m c) (c :: cs) r h5 (by
        rcases he with rfl | ⟨d, ds, rfl, hd⟩
        · exact .inl rfl
        · refine .inr ⟨d, ds, rfl, ?_⟩
          rcases hd with hd | ⟨hd, hd2, hd3⟩ | hd
          · exact .inl hd
          · refine .inr (.inl ⟨?_, hd⟩)
            cases hw : isRaw m c with
            | false => rfl
            | true => rcases hraw hw with ⟨s, rfl⟩ | ⟨p, rfl⟩
                      · exact absurd rfl (hd2 _)
                      · exact absurd rfl (hd3 _)
          · exact .inr (.inr hd))
      have hcm : isComment m (c :: (cs ++ r)) = false := by
        cases m with
        | prose => simp only [isComment]; split <;> simp_all
        | code =>
          cases cs with
          | nil =>
            simp only [List.nil_append]
            by_cases hd : c = '-'
            · subst hd
              rcases he with rfl | ⟨d, ds, rfl, hd⟩
              · rfl
              · have : d ≠ '-' := by
                  rintro rfl
                  revert hd; simp [isSpace, isClose, isPunct]
                simp only [isComment]; split
                · simp_all
                · rfl
            · simp only [isComment]; split
              · simp_all
              · rfl
          | cons d ds =>
            revert h2; simp only [isComment, List.cons_append]
            split <;> split <;> simp_all
      cases n with
      | zero => omega
      | succ n =>
        simp only [List.cons_append] at ht hn ⊢
        rw [lexGo]
        have h4' : (c == openQ m) = false := by simpa using h4
        simp only [h1, hcm, h3, h4', ht, List.isEmpty_cons, h6, Bool.false_eq_true, ite_false, List.map_cons, List.map_nil, List.cons_append, List.nil_append, List.cons.injEq, true_and]
        rw [lexGo_mono n (n + 1) r (by simp at hn; omega) (by simp at hn; omega)]
  cases x with
  | sym c =>
    simp only [Tok.ok] at hx
    cases n with
    | zero => omega
    | succ n =>
      have h1 : isSpace c = false := by
        revert hx; simp only [isSym, isPunct, isClose, isSpace, Bool.or_eq_true, beq_iff_eq, Bool.and_eq_true]
        intro hx
        rcases hx with (((((rfl | rfl) | rfl) | rfl) | (rfl | rfl)) | rfl) | ⟨_, rfl⟩ <;> rfl
      have h2 : ∀ r, isComment m (c :: r) = false := by
        intro r
        simp only [isComment]
        split
        · next h => simp only [List.cons.injEq] at h; obtain ⟨rfl, _⟩ := h; revert hx; simp [isSym, isPunct, isClose]
        · rfl
      simp only [Tok.chars, List.cons_append, List.nil_append] at hn ⊢
      rw [lexGo]
      simp only [h1, h2, hx, Bool.false_eq_true, ite_false, ite_true, List.map_cons, List.cons.injEq, true_and]
      rw [lexGo_mono n (n + 1) _ (by simp at hn; omega) (by simp at hn; omega)]
  | str s =>
    simp only [Tok.ok, Bool.not_eq_true'] at hx
    cases n with
    | zero => omega
    | succ n =>
      simp only [Tok.chars, List.cons_append, List.append_assoc, List.nil_append] at hn ⊢
      rw [lexGo]
      have e1 : isSpace (openQ m) = false := by cases m <;> rfl
      have e2 : ∀ r, isComment m (openQ m :: r) = false := by intro r; cases m <;> simp [isComment, openQ]
      have e3 : isSym m (openQ m) = false := by cases m <;> rfl
      simp only [e1, e2, e3, Bool.false_eq_true, ite_false, beq_self_eq_true, ite_true, takeQ_app _ _ hx,
        List.map_cons, ofList_toList, List.cons.injEq, true_and]
      rw [lexGo_mono n (n + 1) _ (by simp at hn; omega) (by simp at hn; omega)]
  | _ => exact main (by simp) (by simp)

theorem lexGo_space {m} (cs : List Char) (n : Nat) (hn : cs.length + 1 < n) :
    lexGo m n (' ' :: cs) = lexGo m n cs ∧ lexGo m n ('\n' :: cs) = lexGo m n cs := by
  cases n with
  | zero => omega
  | succ n =>
    constructor <;> (rw [lexGo]; simp only [isSpace]; simp; exact lexGo_mono _ _ _ (by omega) (by omega))

theorem lexGo_render {m} : ∀ (ps : List Piece) (prev : Option Tok) (n : Nat),
    (strip ps).all (·.ok m) = true → (render m prev ps).length < n →
    (lexGo m n (render m prev ps)).map (·.1) = strip ps
  | [], prev, n, _, hn => by cases n <;> simp [render, lexGo, strip]
  | .nl k :: ps, prev, n, h, hn => by
    simp only [render, strip, List.length_cons, List.length_append, List.length_replicate] at h hn ⊢
    rw [(lexGo_space _ n (by simp; omega)).2]
    have : ∀ j, j ≤ k → lexGo m n (List.replicate j ' ' ++ render m none ps) = lexGo m n (render m none ps) := by
      intro j; induction j with
      | zero => intro _; rfl
      | succ j ih =>
        intro hj
        rw [List.replicate_succ, List.cons_append, (lexGo_space _ n (by simp; omega)).1, ih (by omega)]
    rw [this k (Nat.le_refl _)]
    exact lexGo_render ps none n h (by omega)
  | .t x :: ps, prev, n, h, hn => by
    simp only [strip, List.all_cons, Bool.and_eq_true] at h ⊢
    have key := lexGo_tok (m := m) x h.1 ps n
    have ih := lexGo_render ps (some x) n h.2
    simp only [render] at hn ⊢
    split at hn <;> simp only [List.nil_append, List.cons_append, List.length_cons, List.length_append] at hn <;> split <;> simp_all
    · exact ih (by omega)
    · rw [(lexGo_space _ n (by simp; omega)).1, key (by omega), ih (by omega)]

def write (m : Mode) (ps : List Piece) : String := String.ofList (render m none ps)

/-- **Writing tokens and reading them back gives the same tokens**, in both ways of writing, for any layout. -/
theorem lex_write (m : Mode) (ps : List Piece) (h : (strip ps).all (·.ok m) = true) : lex m (write m ps) = strip ps := by
  simp only [lex, lexPos, write, String.toList_ofList]
  exact lexGo_render ps none _ h (Nat.lt_succ_self _)

end Eagle.Lang

import Eagle.Core.Interval
import Eagle.Core.Layers

/-!
# Schedules with brackets

"Over $36,900 but not over $89,150: $5,535, plus 28 percent of the excess over $36,900." A tax is given by lines like this one, and
people ask two things about them. Can more income ever leave less after tax? Does the tax jump at a limit? If the amount with which
each line begins is what the lines before it add up to, both are settled for every income at once:

* `mono`: more never owes less;
* `no_cliff`: one dollar more never costs more than the highest rate of it;
* `marginal`: the schedule is the sum of its marginal rates, each on what lies above its limit.

`exact` says that the steps of the program are this schedule. Rates are fractions over one denominator `q`, and amounts are counted in
parts of `q`, so that everything is an integer until it is rounded at the end.
-/

namespace Eagle.Brackets

/-- One line: over the amount `over`, `base / q` plus `rate / q` of the excess. -/
structure Rung where
  over : Int
  base : Int
  rate : Nat
deriving DecidableEq, Repr, Inhabited

def Rung.at_ (r : Rung) (x : Int) : Int := r.base + r.rate * (x - r.over)

/-- The amount before rounding, in parts of `q`: the last line whose limit `x` is over. -/
def raw (a : Rung) : List Rung → Int → Int
  | [], x => a.at_ x
  | b :: bs, x => if b.over < x then raw b bs x else a.at_ x

/-- The limits go up, and no line begins below the amount that the one before it reaches. -/
def Rising (a : Rung) : List Rung → Prop
  | [] => True
  | b :: bs => (a.over ≤ b.over ∧ a.at_ b.over ≤ b.base) ∧ Rising b bs

/-- The limits go up, and each line begins with exactly the amount that the one before it reaches. -/
def Smooth (a : Rung) : List Rung → Prop
  | [] => True
  | b :: bs => (a.over ≤ b.over ∧ a.at_ b.over = b.base) ∧ Smooth b bs

instance : ∀ (bs : List Rung) (a : Rung), Decidable (Rising a bs)
  | [], _ => .isTrue trivial
  | b :: bs, _ => @instDecidableAnd _ _ _ (instDecidableRising bs b)
instance : ∀ (bs : List Rung) (a : Rung), Decidable (Smooth a bs)
  | [], _ => .isTrue trivial
  | b :: bs, _ => @instDecidableAnd _ _ _ (instDecidableSmooth bs b)

theorem Smooth.rising {a : Rung} {bs : List Rung} (h : Smooth a bs) : Rising a bs := by
  induction bs generalizing a with
  | nil => trivial
  | cons b bs ih => exact ⟨⟨h.1.1, by rw [h.1.2]; exact Int.le_refl _⟩, ih h.2⟩

theorem Rung.at_mono (r : Rung) {x y : Int} (h : x ≤ y) : r.at_ x ≤ r.at_ y := by
  have := Int.mul_le_mul_of_nonneg_left (show x - r.over ≤ y - r.over by omega) (Int.natCast_nonneg r.rate)
  simp only [Rung.at_]; omega

theorem raw_from {a : Rung} {bs : List Rung} (h : Rising a bs) {x : Int} (hx : a.over ≤ x) : a.base ≤ raw a bs x := by
  induction bs generalizing a with
  | nil =>
    have := a.at_mono hx
    simp only [Rung.at_, Int.sub_self, Int.mul_zero] at this
    simp only [raw, Rung.at_]; omega
  | cons b bs ih =>
    have ha := a.at_mono hx
    have hb := a.at_mono h.1.1
    have e : a.at_ a.over = a.base := by simp [Rung.at_]
    simp only [raw]
    split
    · next hl => have := ih h.2 (Int.le_of_lt hl); have := h.1.2; omega
    · omega

/-- **More never owes less.** -/
theorem raw_mono {a : Rung} {bs : List Rung} (h : Rising a bs) {x y : Int} (hxy : x ≤ y) : raw a bs x ≤ raw a bs y := by
  induction bs generalizing a with
  | nil => exact a.at_mono hxy
  | cons b bs ih =>
    simp only [raw]
    split
    · next hx => rw [ite_eq_left (by omega)]; exact ih h.2
    · next hx =>
      split
      · next hy =>
        have h1 := a.at_mono (show x ≤ b.over by omega)
        have h2 := raw_from h.2 (Int.le_of_lt hy)
        have := h.1.2
        omega
      · exact a.at_mono hxy

/-- The same after rounding, whichever way. -/
theorem mono (r : Round) (q : Nat) {a : Rung} {bs : List Rung} (h : Rising a bs) {x y : Int} (hxy : x ≤ y) :
    roundDiv r (raw a bs x) q ≤ roundDiv r (raw a bs y) q := Iv.roundDiv_mono r q (raw_mono h hxy)

/-- The highest rate. -/
def top (a : Rung) (bs : List Rung) : Nat := bs.foldr (fun b n => max b.rate n) a.rate

theorem Rung.at_step (r : Rung) (t : Nat) (hr : r.rate ≤ t) {x y : Int} (h : x ≤ y) : r.at_ y - r.at_ x ≤ t * (y - x) := by
  have h1 : (r.rate : Int) * (y - x) ≤ t * (y - x) := Int.mul_le_mul_of_nonneg_right (by omega) (by omega)
  have h2 : r.at_ y - r.at_ x = r.rate * (y - x) := by
    simp only [Rung.at_]
    have : (r.rate : Int) * (y - x) = r.rate * (y - r.over) - r.rate * (x - r.over) := by rw [← Int.mul_sub]; congr 1; omega
    omega
  omega

theorem raw_step (t : Nat) {a : Rung} {bs : List Rung} (h : Smooth a bs) (ha : a.rate ≤ t) (hb : ∀ b ∈ bs, b.rate ≤ t) {x y : Int}
    (hxy : x ≤ y) : raw a bs y - raw a bs x ≤ t * (y - x) := by
  induction bs generalizing a x with
  | nil => exact a.at_step t ha hxy
  | cons b bs ih =>
    have hb' := hb b (by simp)
    have hbs : ∀ c ∈ bs, c.rate ≤ t := fun c hc => hb c (List.mem_cons_of_mem _ hc)
    simp only [raw]
    split
    · next hy =>
      split
      · exact ih h.2 hb' hbs hxy
      · next hx =>
        have h1 := a.at_step t ha (show x ≤ b.over by omega)
        have h2 := ih (x := b.over) h.2 hb' hbs (Int.le_of_lt hy)
        have h3 : raw b bs b.over = b.base := by
          have ne : ∀ (bs : List Rung), Smooth b bs → raw b bs b.over = b.base := fun bs hs => by
            cases bs with
            | nil => simp [raw, Rung.at_]
            | cons c cs => simp only [raw]; rw [ite_eq_right (by have := hs.1.1; omega)]; simp [Rung.at_]
          exact ne bs h.2
        have h4 := h.1.2
        have h5 : (t : Int) * (y - x) = t * (y - b.over) + t * (b.over - x) := by rw [← Int.mul_add]; congr 1; omega
        omega
    · rw [ite_eq_right (by omega)]; exact a.at_step t ha hxy

/-- **No cliff.** If the lines fit together, `y - x` more costs at most the highest rate of it (before rounding, in parts of `q`). -/
theorem no_cliff {a : Rung} {bs : List Rung} (h : Smooth a bs) {x y : Int} (hxy : x ≤ y) : raw a bs y - raw a bs x ≤ top a bs * (y - x) := by
  have ht : ∀ (bs : List Rung), a.rate ≤ top a bs ∧ ∀ b ∈ bs, b.rate ≤ top a bs := by
    intro bs
    induction bs with
    | nil => simp [top]
    | cons b bs ih =>
      have e : top a (b :: bs) = max b.rate (top a bs) := rfl
      rw [e]
      refine ⟨by have := ih.1; omega, ?_⟩
      intro c hc
      rcases List.mem_cons.1 hc with rfl | hc
      · omega
      · have := ih.2 c hc; omega
  exact raw_step _ h (ht bs).1 (ht bs).2 hxy

/-- What each line adds to the one before it: the difference of the rates, on what lies above its limit. -/
def extra (r : Nat) : List Rung → Int → Int
  | [], _ => 0
  | b :: bs, x => ((b.rate : Int) - r) * max (x - b.over) 0 + extra b.rate bs x

/-- **The schedule is the sum of its marginal rates.** -/
theorem marginal {a : Rung} {bs : List Rung} (h : Smooth a bs) (x : Int) : raw a bs x = a.at_ x + extra a.rate bs x := by
  induction bs generalizing a with
  | nil => simp [raw, extra]
  | cons b bs ih =>
    have low : ∀ (bs : List Rung) (c : Rung), Smooth c bs → x ≤ c.over → extra c.rate bs x = 0 := by
      intro bs
      induction bs with
      | nil => intros; rfl
      | cons d ds ihd =>
        intro c hs hx
        have := hs.1.1
        simp only [extra]
        rw [ihd d hs.2 (by omega), show max (x - d.over) 0 = 0 by omega]; simp
    simp only [raw, extra]
    split
    · next hx =>
      rw [ih h.2, show max (x - b.over) 0 = x - b.over by omega]
      have e := h.1.2
      simp only [Rung.at_] at e ⊢
      have h1 : (a.rate : Int) * (x - a.over) = a.rate * (x - b.over) + a.rate * (b.over - a.over) := by rw [← Int.mul_add]; congr 1; omega
      rw [Int.sub_mul]; omega
    · next hx => rw [low bs b h.2 (by omega), show max (x - b.over) 0 = 0 by omega]; simp

/-! ## The steps of the program -/

/-- A line as the program has it: the limit, the amount that it begins with in parts of `q`, the rate in parts of `q`, and the value
that holds the rounded result of this line. -/
structure Line where
  over : Lin
  base : Lin
  rate : Nat
  slot : Nat
deriving DecidableEq, Repr, Inhabited, BEq

def Line.rung (env : Env) (l : Line) : Rung := ⟨l.over.eval env, l.base.eval env, l.rate⟩

/-- The step that works a line out. -/
def Line.step (r : Round) (q : Nat) (x : Lin) (l : Line) : Step := .round r q (l.base.add ((x.sub l.over).scale l.rate))

theorem Line.step_holds {env r q x} {l : Line} (h : (l.step r q x).holds env l.slot) : env l.slot = roundDiv r ((l.rung env).at_ (x.eval env)) q := by
  simpa [Line.step, Step.holds, Line.rung, Rung.at_] using h

/-- Over the limit `s`, if there is one. -/
def beyond (x : Lin) : Option Lin → Fm
  | none => .tt
  | some s => (Fm.leq x s).neg

/-- Over its own limit and not over the next one, each line gives its value. The first has no limit from below. -/
def clauses (x : Lin) (above : Option Lin) (a : Line) : List Line → List Clause
  | [] => [⟨beyond x above, some (.var a.slot), []⟩]
  | b :: bs => ⟨.and (beyond x above) (.leq x b.over), some (.var a.slot), []⟩ :: clauses x (some b.over) b bs

theorem clauses_plain (x : Lin) : ∀ (bs : List Line) (above : Option Lin) (a : Line), ∀ c ∈ clauses x above a bs, c.over = [] ∧ c.val.isSome
  | [], _, _ => by simp [clauses]
  | b :: bs, _, _ => fun c hc => by
    rcases List.mem_cons.1 hc with rfl | hc
    · simp
    · exact clauses_plain x bs (some b.over) b c hc

/-- The limits go up. -/
def Sorted (env : Env) (a : Line) : List Line → Prop
  | [] => True
  | b :: bs => a.over.eval env ≤ b.over.eval env ∧ Sorted env b bs

theorem clauses_over {env x} : ∀ (bs : List Line) (s : Lin) (a : Line), Sorted env a bs → s.eval env ≤ a.over.eval env →
    ∀ c ∈ clauses x (some s) a bs, c.cond.holds env → s.eval env < x.eval env
  | [], s, a, _, _ => by simp [clauses, beyond]
  | b :: bs, s, a, h, hs => fun c hc hl => by
    rcases List.mem_cons.1 hc with rfl | hc
    · simp [beyond] at hl; exact hl.1
    · have := clauses_over bs b.over b h.2 (Int.le_refl _) c hc hl
      have := h.1
      omega

theorem clauses_give {env x r q} : ∀ (bs : List Line) (above : Option Lin) (a : Line), Sorted env a bs →
    (∀ l ∈ a :: bs, (l.step r q x).holds env l.slot) → ∀ c ∈ clauses x above a bs, c.cond.holds env → ∀ l, c.val = some l →
      l.eval env = roundDiv r (raw (a.rung env) (bs.map (Line.rung env)) (x.eval env)) q
  | [], above, a, _, hw => by
    intro c hc _ l hv
    simp only [clauses, List.mem_singleton] at hc
    subst hc
    simp only [Option.some.injEq] at hv
    subst hv
    simpa [raw] using Line.step_holds (hw a (by simp))
  | b :: bs, above, a, hs, hw => by
    intro c hc hl l hv
    simp only [List.map_cons, raw]
    rcases List.mem_cons.1 hc with rfl | hc
    · simp only [Option.some.injEq] at hv
      subst hv
      simp only [Fm.holds_and, Fm.holds_leq] at hl
      rw [ite_eq_right (by simp only [Line.rung]; omega)]
      simpa using Line.step_holds (hw a (by simp))
    · have := clauses_over bs b.over b hs.2 (Int.le_refl _) c hc hl
      rw [ite_eq_left (by simpa [Line.rung] using this)]
      exact clauses_give bs (some b.over) b hs.2 (fun l hl => hw l (List.mem_cons_of_mem _ hl)) c hc hl l hv

theorem clauses_cover {env x} : ∀ (bs : List Line) (above : Option Lin) (a : Line), (beyond x above).holds env → ∃ c ∈ clauses x above a bs, c.cond.holds env
  | [], _, _, h => ⟨_, List.mem_singleton.2 rfl, h⟩
  | b :: bs, above, a, h => by
    by_cases hx : x.eval env ≤ b.over.eval env
    · exact ⟨_, List.mem_cons_self, by simpa [h] using hx⟩
    · obtain ⟨c, hc, hl⟩ := clauses_cover bs (some b.over) b (by simpa [beyond] using hx)
      exact ⟨c, List.mem_cons_of_mem _ hc, hl⟩

/-- **The program is the schedule.** If the lines are worked out and the limits go up, the value of the rule is the schedule at `x`,
rounded. So `mono`, `no_cliff` and `marginal` speak of the program too. -/
theorem exact {env : Env} {r : Round} {q : Nat} {x : Lin} {a : Line} {bs : List Line} {v : Nat} (hs : Sorted env a bs)
    (hw : ∀ l ∈ a :: bs, (l.step r q x).holds env l.slot) (h : (Step.rule (clauses x none a bs) none).holds env v) :
    env v = roundDiv r (raw (a.rung env) (bs.map (Line.rung env)) (x.eval env)) q := by
  have hp := clauses_plain x bs none a
  simp only [Step.holds, ruleFm] at h
  rw [Layers.live_plain env 0 _ (fun c hc => (hp c hc).1)] at h
  rcases h with ⟨c, hc, hl, l, he, hv⟩ | ⟨hn, _⟩
  · rw [hv]; exact clauses_give bs none a hs hw c hc hl l he
  · obtain ⟨c, hc, hl⟩ := clauses_cover (env := env) (x := x) bs none a trivial
    exact absurd hl (hn c hc (hp c hc).2)

/-- More never owes less, said of the program: two situations that have the same lines. -/
theorem program_mono {env env' : Env} {r : Round} {q : Nat} {x : Lin} {a : Line} {bs : List Line} {v : Nat} (hs : Sorted env a bs) (hs' : Sorted env' a bs)
    (hw : ∀ l ∈ a :: bs, (l.step r q x).holds env l.slot) (hw' : ∀ l ∈ a :: bs, (l.step r q x).holds env' l.slot)
    (h : (Step.rule (clauses x none a bs) none).holds env v) (h' : (Step.rule (clauses x none a bs) none).holds env' v)
    (same : (a :: bs).map (Line.rung env) = (a :: bs).map (Line.rung env')) (hr : Rising (a.rung env) (bs.map (Line.rung env)))
    (hx : x.eval env ≤ x.eval env') : env v ≤ env' v := by
  simp only [List.map_cons, List.cons.injEq] at same
  rw [exact hs hw h, exact hs' hw' h', ← same.1, ← same.2]
  exact mono r q hr hx

/-- A schedule in a program: the amount it is on, and its lines. -/
structure Sched where
  slot : Nat
  on_ : Lin
  round : Round
  q : Nat
  first : Line
  rest : List Line
deriving Repr, Inhabited

/-- What `check` proves about each pair of lines that follow each other, so that `Smooth` holds in every situation. -/
def joins : Line → List Line → List Fm
  | _, [] => []
  | a, b :: bs => .and (.leq a.over b.over) (.eql (a.base.add ((b.over.sub a.over).scale a.rate)) b.base) :: joins b bs

theorem joins_smooth {env : Env} : ∀ (bs : List Line) (a : Line), (∀ f ∈ joins a bs, f.holds env) →
    Smooth (a.rung env) (bs.map (Line.rung env)) ∧ Sorted env a bs
  | [], _, _ => ⟨trivial, trivial⟩
  | b :: bs, a, h => by
    have h1 := h _ (List.mem_cons_self)
    have ⟨h2, h3⟩ := joins_smooth bs b (fun f hf => h f (List.mem_cons_of_mem _ hf))
    simp only [Fm.holds_and, Fm.holds_leq, Fm.holds_eql, Lin.eval_add, Lin.eval_scale, Lin.eval_sub] at h1
    exact ⟨⟨⟨h1.1, h1.2⟩, h2⟩, h1.1, h3⟩

end Eagle.Brackets

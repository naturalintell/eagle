import Eagle.Core.Cert

/-!
# The same law in plainer steps

A rule that a company writes for itself often works out the same things as the law: the first eight hours of a day, the hours of a
week. And much of a formula is no more than a sum once the rate of pay is known. `Program.plain` puts sums in the place of the names that stand
for them, multiplies by what is known, takes the common divisor out of a rounding, and works out the same thing only once. The search has much less
to try then. The theorem `plain_valid` says that nothing is lost: every situation that is valid under the law is valid under the plainer
steps, so what is proved of them is true of the law.
-/

namespace Eagle

/-- What is known of a value: the sum that it always equals. -/
abbrev Sums := List (Nat × Lin)

def Sums.Right (env : Env) (m : Sums) : Prop := ∀ p ∈ m, p.2.eval env = env p.1

def Sums.get (m : Sums) (i : Nat) : Lin := match m.find? (·.1 == i) with | some p => p.2 | none => .var i

theorem Sums.eval_get {env} {m : Sums} (h : m.Right env) (i : Nat) : (m.get i).eval env = env i := by
  unfold Sums.get
  split
  · next p hp =>
    have h1 := h p (List.mem_of_find?_eq_some hp)
    have h2 := List.find?_some hp
    simp only [beq_iff_eq] at h2
    rw [h1, h2]
  · simp

def Lin.putAll (m : Sums) (k : Int) : List (Int × Nat) → Lin
  | [] => .const k
  | (c, i) :: ts => ((m.get i).scale c).add (putAll m k ts)

/-- Put the sums in the place of the names that stand for them. -/
def Lin.put (m : Sums) (l : Lin) : Lin := putAll m l.k l.ts

theorem Lin.eval_put {env} {m : Sums} (h : m.Right env) (l : Lin) : (l.put m).eval env = l.eval env := by
  have : ∀ ts, (Lin.putAll m l.k ts).eval env = l.k + Lin.sum env ts := by
    intro ts
    induction ts with
    | nil => simp [Lin.putAll]
    | cons t ts ih => obtain ⟨c, i⟩ := t; simp only [Lin.putAll, Lin.eval_add, Lin.eval_scale, Sums.eval_get h, ih, Lin.sum_cons]; omega
  exact this l.ts

theorem Lin.eval_of_empty {env} {l : Lin} (h : l.ts = []) : l.eval env = l.k := by simp [Lin.eval, h]

/-- Every number of a sum divided by `g`. -/
def Lin.quot (g : Int) (l : Lin) : Lin := ⟨l.k / g, l.ts.map fun (c, i) => (c / g, i)⟩

theorem Lin.eval_quot {env} (g : Int) (l : Lin) (hk : g ∣ l.k) (ht : ∀ t ∈ l.ts, g ∣ t.1) : g * (l.quot g).eval env = l.eval env := by
  have : ∀ ts : List (Int × Nat), (∀ t ∈ ts, g ∣ t.1) → g * Lin.sum env (ts.map fun (c, i) => (c / g, i)) = Lin.sum env ts := by
    intro ts
    induction ts with
    | nil => intro _; simp
    | cons t ts ih =>
      obtain ⟨c, i⟩ := t
      intro h
      have h1 : g * (c / g) = c := Int.mul_ediv_cancel' (h (c, i) (by simp))
      have h2 := ih fun t ht => h t (by simp [ht])
      simp only [List.map_cons, Lin.sum_cons, Int.mul_add, h2, ← Int.mul_assoc, h1]
  simp only [Lin.eval, Lin.quot, Int.mul_add, this l.ts ht, Int.mul_ediv_cancel' hk]

theorem roundDiv_scale (r : Round) (g : Nat) (hg : 0 < g) (x : Int) (q : Nat) : roundDiv r (g * x) (g * q) = roundDiv r x q := by
  have hg' : (0 : Int) < g := by omega
  cases r with
  | down => simp only [roundDiv, Int.natCast_mul]; exact Int.mul_ediv_mul_of_pos _ _ hg'
  | up =>
    simp only [roundDiv, Int.natCast_mul]
    rw [show -((g : Int) * x) = g * -x by rw [Int.mul_neg], Int.mul_ediv_mul_of_pos _ _ hg']
  | near =>
    simp only [roundDiv, Int.natCast_mul]
    rw [show 2 * ((g : Int) * x) + g * q = g * (2 * x + q) by grind, show 2 * ((g : Int) * q) = g * (2 * q) by grind, Int.mul_ediv_mul_of_pos _ _ hg']

theorem roundDiv_one (r : Round) (x : Int) : roundDiv r x 1 = x := by cases r <;> simp [roundDiv] <;> omega

def Step.sum (l : Lin) : Step := .rule [] (some l)

theorem Step.sum_holds {env v l} : (Step.sum l).holds env v ↔ env v = l.eval env := by
  simp [Step.sum, Step.holds, ruleFm, someLive, noneLive, dfltFm]

/-- The common divisor of a sum and `q`. -/
def Lin.common (l : Lin) (q : Nat) : Nat := l.ts.foldl (fun g t => Nat.gcd g t.1.natAbs) (Nat.gcd q l.k.natAbs)

def plainRound (r : Round) (q : Nat) (a : Lin) : Step :=
  let g := a.common q
  if 0 < g ∧ q % g = 0 ∧ (g : Int) ∣ a.k ∧ ∀ t ∈ a.ts, (g : Int) ∣ t.1 then
    if q / g = 1 then .sum (a.quot g) else .round r (q / g) (a.quot g)
  else .round r q a

theorem plainRound_holds {env v r q a} (h : env v = roundDiv r (a.eval env) q) : (plainRound r q a).holds env v := by
  unfold plainRound
  simp only
  split
  · next hd =>
    obtain ⟨hg, hq, hk, ht⟩ := hd
    generalize a.common q = g at *
    have h1 := Lin.eval_quot (env := env) g a hk ht
    have h2 : g * (q / g) = q := Nat.mul_div_cancel' (Nat.dvd_of_mod_eq_zero hq)
    rw [← h1, ← h2, roundDiv_scale r g hg] at h
    split
    · next h3 => rw [Step.sum_holds, h, h3, roundDiv_one]
    · exact h
  · exact h

/-- What is known of a least value: pairs `(d, e)` where `e` is always the lesser of 0 and `d`. A minimum, a maximum and an amount above a line are all
of this kind: `min a b = a + min 0 (b - a)` and `max a b = b - min 0 (b - a)`. -/
abbrev Mins := List (Lin × Lin)

def Mins.Right (env : Env) (l : Mins) : Prop := ∀ p ∈ l, p.2.eval env = Min.min 0 (p.1.eval env)

def Mins.get (l : Mins) (d : Lin) : Option Lin := match l.find? (fun p => decide (p.1 = d)) with
  | some p => some p.2
  | none => (l.find? fun p => decide (p.1 = d.neg)).map fun p => d.add p.2

theorem Mins.eval_get {env} {l : Mins} (h : l.Right env) {d e : Lin} (he : l.get d = some e) : e.eval env = Min.min 0 (d.eval env) := by
  unfold Mins.get at he
  split at he
  · next p hp =>
    have h1 := h p (List.mem_of_find?_eq_some hp)
    have h2 := List.find?_some hp
    simp only [decide_eq_true_eq] at h2
    simp only [Option.some.injEq] at he
    rw [← he, h1, h2]
  · rw [Option.map_eq_some_iff] at he
    obtain ⟨p, hp, rfl⟩ := he
    have h1 := h p (List.mem_of_find?_eq_some hp)
    have h2 := List.find?_some hp
    simp only [decide_eq_true_eq] at h2
    rw [h2] at h1
    simp only [Lin.eval_add, Lin.eval_neg] at h1 ⊢
    omega

/-- What is known before a step. -/
structure Before where
  sums : Sums
  mins : Mins
  steps : List (Step × Nat)

/-- Steps whose value is worked out from their parts alone. -/
def Step.fixed : Step → Bool
  | .rule _ _ | .judge _ => false
  | _ => true

theorem Step.fixed_eq {env i j} {s : Step} (hf : s.fixed = true) (hi : s.holds env i) (hj : s.holds env j) : env i = env j := by
  cases s <;> simp_all [Step.fixed, Step.holds]

def Before.Right (env : Env) (b : Before) : Prop :=
  b.sums.Right env ∧ b.mins.Right env ∧ ∀ p ∈ b.steps, p.1.fixed = true ∧ p.1.holds env p.2

def atLeast0 (v : Iv) : Bool := match v.lo with | some x => decide (0 ≤ x) | none => false
def atMost0 (v : Iv) : Bool := match v.hi with | some x => decide (x ≤ 0) | none => false

theorem atLeast0_sound {x v} (h : atLeast0 v = true) (m : Iv.Mem x v) : 0 ≤ x := by
  unfold atLeast0 at h
  split at h
  · next y hy => have := m.1 y hy; simp only [decide_eq_true_eq] at h; omega
  · simp at h

theorem atMost0_sound {x v} (h : atMost0 v = true) (m : Iv.Mem x v) : x ≤ 0 := by
  unfold atMost0 at h
  split at h
  · next y hy => have := m.2 y hy; simp only [decide_eq_true_eq] at h; omega
  · simp at h

/-- A step that was worked out before. -/
def Before.again (b : Before) (s : Step) : Step := match b.steps.find? fun (p : Step × Nat) => decide (p.1 = s) with
  | some p => .sum (.var p.2)
  | none => s

theorem Before.again_holds {env v} {b : Before} (h : b.Right env) {s : Step} (hs : s.holds env v) : (b.again s).holds env v := by
  unfold Before.again
  split
  · next p hp =>
    have h3 := List.find?_some hp
    simp only [decide_eq_true_eq] at h3
    have h4 := h.2.2 p (List.mem_of_find?_eq_some hp)
    rw [Step.sum_holds, Lin.eval_var]
    rw [h3] at h4
    exact Step.fixed_eq h4.1 hs h4.2
  · exact hs

/-- One step with the sums put in, and what it says of a least value. `full` are the ranges of all values. -/
def Step.plain (full : List Iv) (b : Before) (v : Nat) : Step → Step × Mins
  | .rule [] (some l) => (.sum (l.put b.sums), [])
  | .rule [⟨.tt, some l, []⟩] _ => (.sum (l.put b.sums), [])
  | .mul x y =>
    let x := x.put b.sums; let y := y.put b.sums
    (if x.ts = [] then .sum (y.scale x.k) else if y.ts = [] then .sum (x.scale y.k) else b.again (.mul x y), [])
  | .round r q x => (b.again (plainRound r q (x.put b.sums)), [])
  | .min x y =>
    let x := x.put b.sums; let y := y.put b.sums; let d := y.sub x
    if atLeast0 (d.iv full) then (.sum x, []) else if atMost0 (d.iv full) then (.sum y, []) else
    match b.mins.get d with
    | some e => (.sum (x.add e), [])
    | none => (.min x y, [(d, (Lin.var v).sub x)])
  | .max x y =>
    let x := x.put b.sums; let y := y.put b.sums; let d := y.sub x
    if atLeast0 (d.iv full) then (.sum y, []) else if atMost0 (d.iv full) then (.sum x, []) else
    match b.mins.get d with
    | some e => (.sum (y.sub e), [])
    | none => (.max x y, [(d, y.sub (.var v))])
  | .plusMonths x n => (b.again (.plusMonths (x.put b.sums) (n.put b.sums)), [])
  | .monthsBetween x y => (b.again (.monthsBetween (x.put b.sums) (y.put b.sums)), [])
  | s => (s, [])

theorem Mins.right_nil (env : Env) : Mins.Right env [] := by intro p hp; simp at hp

theorem Step.plain_holds {env v full} {b : Before} (hf : Fits env full) (h : b.Right env) {s : Step} (hs : s.holds env v) :
    (s.plain full b v).1.holds env v ∧ Mins.Right env (s.plain full b v).2 := by
  have hp := fun l => Lin.eval_put h.1 l
  unfold Step.plain
  split
  · next l => exact ⟨by rw [Step.sum_holds, hp]; exact Step.sum_holds.1 hs, Mins.right_nil env⟩
  · next l d =>
    refine ⟨?_, Mins.right_nil env⟩
    rw [Step.sum_holds, hp]
    simpa [Step.holds, ruleFm, someLive, noneLive, liveFms, dfltFm, unblocked] using hs
  · next x y =>
    have hs : env v = x.eval env * y.eval env := hs
    refine ⟨?_, Mins.right_nil env⟩
    simp only
    split
    · next e => rw [Step.sum_holds, Lin.eval_scale, ← Lin.eval_of_empty (env := env) e, hp, hp, hs]
    · split
      · next e => rw [Step.sum_holds, Lin.eval_scale, ← Lin.eval_of_empty (env := env) e, hp, hp, hs, Int.mul_comm]
      · exact Before.again_holds h (by simpa [Step.holds, hp] using hs)
  · next r q x =>
    refine ⟨Before.again_holds h (plainRound_holds ?_), Mins.right_nil env⟩
    rw [hp]; exact hs
  · next x y =>
    have hs : env v = Min.min (x.eval env) (y.eval env) := hs
    simp only
    have hd := Lin.mem_iv hf ((y.put b.sums).sub (x.put b.sums))
    split
    · next e =>
      have := atLeast0_sound e hd
      simp only [Lin.eval_sub, hp] at this
      exact ⟨by rw [Step.sum_holds, hp]; omega, Mins.right_nil env⟩
    · split
      · next e =>
        have := atMost0_sound e hd
        simp only [Lin.eval_sub, hp] at this
        exact ⟨by rw [Step.sum_holds, hp]; omega, Mins.right_nil env⟩
      · split
        · next e he =>
          have := Mins.eval_get h.2.1 he
          simp only [Lin.eval_sub, hp] at this
          exact ⟨by rw [Step.sum_holds, Lin.eval_add, hp]; omega, Mins.right_nil env⟩
        · refine ⟨by simpa [Step.holds, hp] using hs, ?_⟩
          intro p hq
          simp only [List.mem_singleton] at hq
          subst hq
          simp only [Lin.eval_sub, Lin.eval_var, hp]
          omega
  · next x y =>
    have hs : env v = Max.max (x.eval env) (y.eval env) := hs
    simp only
    have hd := Lin.mem_iv hf ((y.put b.sums).sub (x.put b.sums))
    split
    · next e =>
      have := atLeast0_sound e hd
      simp only [Lin.eval_sub, hp] at this
      exact ⟨by rw [Step.sum_holds, hp]; omega, Mins.right_nil env⟩
    · split
      · next e =>
        have := atMost0_sound e hd
        simp only [Lin.eval_sub, hp] at this
        exact ⟨by rw [Step.sum_holds, hp]; omega, Mins.right_nil env⟩
      · split
        · next e he =>
          have := Mins.eval_get h.2.1 he
          simp only [Lin.eval_sub, hp] at this
          exact ⟨by rw [Step.sum_holds, Lin.eval_sub, hp]; omega, Mins.right_nil env⟩
        · refine ⟨by simpa [Step.holds, hp] using hs, ?_⟩
          intro p hq
          simp only [List.mem_singleton] at hq
          subst hq
          simp only [Lin.eval_sub, Lin.eval_var, hp]
          omega
  · exact ⟨Before.again_holds h (by simpa [Step.holds, hp] using hs), Mins.right_nil env⟩
  · exact ⟨Before.again_holds h (by simpa [Step.holds, hp] using hs), Mins.right_nil env⟩
  · exact ⟨hs, Mins.right_nil env⟩

def Step.asSum : Step → Option Lin
  | .rule [] (some l) => some l
  | _ => none

theorem Step.asSum_eval {env v l} {s : Step} (h : s.asSum = some l) (hs : s.holds env v) : l.eval env = env v := by
  unfold Step.asSum at h
  split at h
  · simp only [Option.some.injEq] at h; subst h; exact (Step.sum_holds.1 hs).symm
  · simp at h

def Before.after (b : Before) (v : Nat) (t : Step) (ms : Mins) : Before where
  sums := match t.asSum with | some l => b.sums ++ [(v, l)] | none => b.sums
  mins := ms ++ b.mins
  steps := if t.fixed then (t, v) :: b.steps else b.steps

theorem Before.after_right {env v t ms} {b : Before} (h : b.Right env) (ht : t.holds env v) (hm : Mins.Right env ms) : (b.after v t ms).Right env := by
  refine ⟨?_, ?_, ?_⟩
  · unfold Before.after; simp only
    split
    · next l hl =>
      intro p hp
      rcases List.mem_append.1 hp with hp | hp
      · exact h.1 p hp
      · simp only [List.mem_singleton] at hp; subst hp; exact Step.asSum_eval hl ht
    · exact h.1
  · intro p hp
    rcases List.mem_append.1 hp with hp | hp
    · exact hm p hp
    · exact h.2.1 p hp
  · unfold Before.after; simp only
    split
    · next hf =>
      intro p hp
      rcases List.mem_cons.1 hp with hp | hp
      · subst hp; exact ⟨hf, ht⟩
      · exact h.2.2 p hp
    · exact h.2.2

/-- Every step in turn. -/
def plainSteps (full : List Iv) : Nat → Before → List Step → List Step
  | _, _, [] => []
  | v, b, s :: ss => (s.plain full b v).1 :: plainSteps full (v + 1) (b.after v (s.plain full b v).1 (s.plain full b v).2) ss

theorem plainSteps_hold {env full} (hf : Fits env full) : ∀ (ss : List Step) (v : Nat) (b : Before), b.Right env →
    StepsHold env v ss → StepsHold env v (plainSteps full v b ss)
  | [], _, _, _, _ => trivial
  | s :: ss, v, b, hb, ⟨hs, hss⟩ => by
    have h := Step.plain_holds (v := v) hf hb hs
    exact ⟨h.1, plainSteps_hold hf ss (v + 1) _ (Before.after_right hb h.1 h.2) hss⟩

/-- The values that can only be one number. -/
def pointsOf (box : List Iv) : Sums := (List.range box.length).filterMap fun i => (lookup box i).isPoint.map fun x => (i, .const x)

theorem pointsOf_right {env box} (h : Fits env box) : (pointsOf box).Right env := by
  intro p hp
  simp only [pointsOf, List.mem_filterMap, Option.map_eq_some_iff] at hp
  obtain ⟨i, _, x, hx, rfl⟩ := hp
  simp [Iv.eq_of_isPoint hx (h i)]

/-- The law in plainer steps, for the situations in `box` that meet `goal`. -/
def Program.plain (p : Program) (box : List Iv) (goal : List Fm) : Program :=
  if box.length = p.n then { p with steps := plainSteps (p.ranges box goal) p.n ⟨pointsOf (p.ranges box goal), [], []⟩ p.steps } else p

@[simp] theorem Program.plain_n (p : Program) (box : List Iv) (goal : List Fm) : (p.plain box goal).n = p.n := by unfold Program.plain; split <;> rfl

/-- **Nothing is lost.** Every situation that the law allows, that is in `box` and meets `goal`, is allowed by the plainer steps. -/
theorem Program.plain_valid (p : Program) (box : List Iv) (goal : List Fm) (env : Env) (hbox : InBox env 0 box) (hv : p.Valid env)
    (hg : ∀ f ∈ goal, f.holds env) : (p.plain box goal).Valid env := by
  unfold Program.plain
  split
  · next hn =>
    have hf := p.ranges_sound box goal hn env hbox hv hg
    exact plainSteps_hold hf p.steps p.n _ ⟨pointsOf_right hf, Mins.right_nil env, by simp⟩ hv
  · exact hv

/-- A certificate for the plainer steps is a proof about the law: no situation meets the conditions `given` together with `goal`. -/
theorem Program.plain_refute_sound (p : Program) (box : List Iv) (given goal : List Fm) (uses : List Nat) (c : Cert)
    (h : (p.plain box given).refutes box (given ++ goal) uses c = true) (env : Env) (hbox : InBox env 0 box) (hv : p.Valid env) :
    ¬ ∀ f ∈ given ++ goal, f.holds env := fun hg =>
  (p.plain box given).refute_sound box (given ++ goal) uses c h env hbox
    (p.plain_valid box given env hbox hv fun f hf => hg f (List.mem_append_left _ hf)) hg

end Eagle

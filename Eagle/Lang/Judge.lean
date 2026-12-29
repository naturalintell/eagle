import Eagle.Lang.Elab

/-!
# The step of the program and the theory of precedent say the same

`Precedent.lean` proves what past cases say about a new one, for any order of "at least as strong". The program that Eagle runs has
a list of bounds, each with a guard. `judge_exact` closes the gap: a value respects those bounds exactly when it is above
the floor and below the ceiling that the binding cases give in the sense of `Precedent.lean`.
-/

namespace Eagle.Lang
open Eagle.Precedent

/-- `a` is no stronger than `b`, for these factors. -/
def Weaker (ws : List (Nat × Bool)) (a b : List Int) : Prop := noStronger ws a b = true

/-- What the situation says on each factor. -/
def here (ws : List (Nat × Bool)) (env : Env) : List Int := ws.map fun w => env w.1

theorem applies_floor (env : Env) : ∀ (ws : List (Nat × Bool)) (vs : List Int), (applies true ws vs).holds env ↔ Weaker ws vs (here ws env)
  | [], vs => by simp [applies, Weaker, noStronger]
  | _ :: _, [] => by simp [applies, Weaker, noStronger]
  | [(i, up)], [a] => by cases up <;> simp [applies, Weaker, noStronger, here]
  | (i, up) :: w :: ws, [a] => by cases up <;> simp [applies, Weaker, noStronger, here]
  | [(i, up)], a :: b :: as => by cases up <;> simp [applies, Weaker, noStronger, here]
  | (i, up) :: w :: ws, a :: b :: as => by
    have ih := applies_floor env (w :: ws) (b :: as)
    simp only [Weaker, here] at ih
    cases up <;> simp [applies, Weaker, noStronger, here, ih]

theorem applies_ceiling (env : Env) : ∀ (ws : List (Nat × Bool)) (vs : List Int), (applies false ws vs).holds env ↔ Weaker ws (here ws env) vs
  | [], vs => by simp [applies, Weaker, noStronger]
  | _ :: _, [] => by simp [applies, Weaker, noStronger]
  | [(i, up)], [a] => by cases up <;> simp [applies, Weaker, noStronger, here]
  | (i, up) :: w :: ws, [a] => by cases up <;> simp [applies, Weaker, noStronger, here]
  | [(i, up)], a :: b :: as => by cases up <;> simp [applies, Weaker, noStronger, here]
  | (i, up) :: w :: ws, a :: b :: as => by
    have ih := applies_ceiling env (w :: ws) (b :: as)
    simp only [Weaker, here] at ih
    cases up <;> simp [applies, Weaker, noStronger, here, ih]

theorem holds_andAll (env : Env) (f : Fm) (l : List Fm) : (andAll f l).holds env ↔ f.holds env ∧ ∀ g ∈ l, g.holds env := by
  induction l generalizing f with
  | nil => simp [andAll]
  | cons g l ih => simp [andAll, ih, and_assoc]

/-- The cases that set a floor, and those that set a ceiling. -/
def floorCases (ps : List PastInfo) : List (Case (List Int)) := ((ps.filter (·.sway == .binds)).filter (·.past.floors)).map fun p => ⟨p.vals, p.out⟩
def ceilingCases (ps : List PastInfo) : List (Case (List Int)) := ((ps.filter (·.sway == .binds)).filter (·.past.ceils)).map fun p => ⟨p.vals, p.out⟩

/-- **The bounds of the program are the floor and the ceiling of the theory**, when no binding case contradicts another. -/
theorem judge_exact (ws : List (Nat × Bool)) (ps : List PastInfo) (env : Env) (v : Nat)
    (calm : ∀ p ∈ ps, p.sway = .binds → rivals ws true p ps = [] ∧ rivals ws false p ps = []) :
    (Step.judge (pastBounds ws ps)).holds env v ↔
      AboveFloor (Weaker ws) (floorCases ps) (here ws env) (env v) ∧ BelowCeiling (Weaker ws) (ceilingCases ps) (here ws env) (env v) := by
  simp only [Step.holds, pastBounds, List.mem_flatMap, List.mem_filter, List.mem_append, AboveFloor, BelowCeiling, floorCases, ceilingCases, List.mem_map]
  constructor
  · intro h
    refine ⟨?_, ?_⟩
    · rintro c ⟨p, ⟨⟨hp, hs⟩, hf⟩, rfl⟩ hw
      have hr := (calm p hp (by simpa using hs)).1
      have := h _ ⟨p, ⟨hp, hs⟩, .inl (by simp only [hf, ite_true]; exact List.mem_singleton.2 rfl)⟩
      simpa [Bound.ok, holds_andAll, hr, applies_floor, hw] using this
    · rintro c ⟨p, ⟨⟨hp, hs⟩, hf⟩, rfl⟩ hw
      have hr := (calm p hp (by simpa using hs)).2
      have := h _ ⟨p, ⟨hp, hs⟩, .inr (by simp only [hf, ite_true]; exact List.mem_singleton.2 rfl)⟩
      simpa [Bound.ok, holds_andAll, hr, applies_ceiling, hw] using this
  · rintro ⟨h1, h2⟩ b ⟨p, ⟨hp, hs⟩, hb⟩
    have hr := calm p hp (by simpa using hs)
    rcases hb with hb | hb
    · split at hb
      · next hf =>
        rw [List.mem_singleton.1 hb]
        intro hg
        simp only [holds_andAll, applies_floor] at hg
        simpa using h1 _ ⟨p, ⟨⟨hp, hs⟩, hf⟩, rfl⟩ hg.1
      · simp at hb
    · split at hb
      · next hf =>
        rw [List.mem_singleton.1 hb]
        intro hg
        simp only [holds_andAll, applies_ceiling] at hg
        simpa using h2 _ ⟨p, ⟨⟨hp, hs⟩, hf⟩, rfl⟩ hg.1
      · simp at hb

end Eagle.Lang

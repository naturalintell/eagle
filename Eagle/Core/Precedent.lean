/-!
# What past cases say about a new one

A court that decided `o` in a case with factors `p` has also spoken about every case at least as strong. Eagle makes
no other assumption about judges: being at least as strong on every factor cannot make the outcome lower. That is the
"a fortiori" reading of precedent (Ashley's HYPO; Horty's result model; here with amounts as well as yes and no).

For a new case `x` the past cases then give a floor (the best outcome of a case that is no stronger) and a ceiling (the
lowest outcome of a case that is no weaker). This file proves that floor and ceiling are *exactly* what the cases say:

* `within`: every judge who follows the cases lands between floor and ceiling, and
* `anywhere`: for every value between them there is a judge who follows all the cases and gives that value.

So nothing between the two can be deduced from the cases, and a tool that claims more is guessing.
-/

namespace Eagle.Precedent

variable {α : Type} (le : α → α → Prop)

/-- A past case: its factors and its outcome. -/
structure Case (α : Type) where
  at_ : α
  out : Int

/-- A way of deciding every case, which never gives less to a case that is at least as strong. -/
def Fair (f : α → Int) : Prop := ∀ x y, le x y → f x ≤ f y

/-- It decides the past cases as they were decided. -/
def Follows (f : α → Int) (cs : List (Case α)) : Prop := ∀ c ∈ cs, f c.at_ = c.out

/-- `m` is at least the floor: no past case that `x` is as strong as did better. -/
def AboveFloor (cs : List (Case α)) (x : α) (m : Int) : Prop := ∀ c ∈ cs, le c.at_ x → c.out ≤ m
def BelowCeiling (cs : List (Case α)) (x : α) (m : Int) : Prop := ∀ c ∈ cs, le x c.at_ → m ≤ c.out

/-- The past cases do not contradict each other. -/
def Consistent (cs : List (Case α)) : Prop := ∀ c ∈ cs, ∀ d ∈ cs, le c.at_ d.at_ → c.out ≤ d.out

theorem within {cs : List (Case α)} {f} (hf : Fair le f) (hc : Follows f cs) (x : α) :
    AboveFloor le cs x (f x) ∧ BelowCeiling le cs x (f x) :=
  ⟨fun c h hl => hc c h ▸ hf _ _ hl, fun c h hl => hc c h ▸ hf _ _ hl⟩

open Classical in
/-- The best outcome of the past cases that `y` is as strong as, and at least `base`. -/
noncomputable def best (base : Int) : List (Case α) → α → Int
  | [], _ => base
  | c :: cs, y => if le c.at_ y then max c.out (best base cs y) else best base cs y

theorem best_le {base cs y m} (hb : base ≤ m) (h : AboveFloor le cs y m) : best le base cs y ≤ m := by
  induction cs with
  | nil => exact hb
  | cons c cs ih =>
    have ih := ih (fun d hd => h d (List.mem_cons_of_mem _ hd))
    simp only [best]
    split
    · next hl => have := h c List.mem_cons_self hl; omega
    · exact ih

theorem le_best {base cs y} {c : Case α} (hc : c ∈ cs) (hl : le c.at_ y) : c.out ≤ best le base cs y := by
  induction cs with
  | nil => simp at hc
  | cons d cs ih =>
    simp only [best]
    rcases List.mem_cons.1 hc with rfl | hc
    · simp only [hl, ite_true]; omega
    · have := ih hc; split <;> omega

theorem base_le_best {base cs y} : base ≤ best le base cs (y : α) := by
  induction cs with
  | nil => exact Int.le_refl _
  | cons d cs ih => simp only [best]; split <;> omega

theorem best_mono (trans : ∀ a b c, le a b → le b c → le a c) {base cs y z} (h : le y z) :
    best le base cs y ≤ best le base cs z :=
  best_le le (base_le_best le) fun _ hc hl => le_best le hc (trans _ _ _ hl h)

/-- **The cases say no more than their floor and ceiling.** If the past cases do not contradict each other and `v` lies
between floor and ceiling for `x`, then some fair way of deciding follows every past case and gives `x` exactly `v`. -/
theorem anywhere (refl : ∀ a, le a a) (trans : ∀ a b c, le a b → le b c → le a c)
    {cs : List (Case α)} (hc : Consistent le cs) (x : α) (v : Int)
    (hl : AboveFloor le cs x v) (hu : BelowCeiling le cs x v) :
    ∃ f, Fair le f ∧ Follows f cs ∧ f x = v := by
  classical
  -- a base below every outcome and below `v`
  obtain ⟨base, hb, hbv⟩ : ∃ base : Int, (∀ c ∈ cs, base ≤ c.out) ∧ base ≤ v := by
    clear hc hl hu
    induction cs with
    | nil => exact ⟨v, by simp, Int.le_refl _⟩
    | cons c cs ih =>
      obtain ⟨b, h1, h2⟩ := ih
      refine ⟨min b c.out, ?_, by omega⟩
      intro d hd
      rcases List.mem_cons.1 hd with rfl | hd
      · omega
      · have := h1 d hd; omega
  refine ⟨fun y => if le x y then max v (best le base cs y) else best le base cs y, ?_, ?_, ?_⟩
  · intro y z h
    have hm : best le base cs y ≤ best le base cs z := best_mono le trans h
    by_cases hx : le x y
    · have hz := trans _ _ _ hx h
      simp only [hx, hz, ite_true]; omega
    · simp only [hx, ite_false]; split <;> omega
  · intro c hcm
    have e : best le base cs c.at_ = c.out := by
      have h1 : best le base cs c.at_ ≤ c.out := best_le le (hb c hcm) fun d hd hl => hc d hd c hcm hl
      have h2 := le_best (base := base) le hcm (refl c.at_)
      omega
    show (if le x c.at_ then _ else _) = _
    rw [e]
    split
    · next h => have := hu c hcm h; omega
    · rfl
  · show (if le x x then _ else _) = _
    simp only [refl x, ite_true]
    have := best_le (m := v) le hbv hl
    omega

/-- When the outcome is yes (1) or no (0): the answer "yes" is forced exactly when some past case that was answered yes
is no stronger than the new one. -/
theorem forced_yes {cs : List (Case α)} (refl : ∀ a, le a a) (trans : ∀ a b c, le a b → le b c → le a c)
    (hc : Consistent le cs) (h01 : ∀ c ∈ cs, c.out = 0 ∨ c.out = 1) (x : α) :
    (∀ f, Fair le f → Follows f cs → (f x = 0 ∨ f x = 1) → f x = 1) ↔ ∃ c ∈ cs, c.out = 1 ∧ le c.at_ x := by
  constructor
  · intro h
    refine Classical.byContradiction fun hn => ?_
    have hl : AboveFloor le cs x 0 := fun c hcm hle => by
      rcases h01 c hcm with h | h
      · omega
      · exact absurd ⟨c, hcm, h, hle⟩ hn
    have hu : BelowCeiling le cs x 0 := fun c hcm _ => by rcases h01 c hcm with h | h <;> omega
    obtain ⟨f, h1, h2, h3⟩ := anywhere le refl trans hc x 0 hl hu
    have := h f h1 h2 (Or.inl h3)
    omega
  · rintro ⟨c, hcm, ho, hle⟩ f hf hfo h
    have := (within le hf hfo x).1 c hcm hle
    omega

end Eagle.Precedent

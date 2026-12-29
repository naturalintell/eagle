import Eagle.Core.Basic

/-!
# Several laws at once

Federal, state and city law can each give a value for the same thing. Usually the one that protects more governs: the highest
minimum wage, the lowest maximum of hours. A provision can also take another one out (`over`), as when federal law preempts
state law. This file turns "the highest of the provisions that apply" into an ordinary rule and proves that it is that:

* `highest`: the value is one that a provision in play gives, no provision in play gives more, and there is always such a value;
* `never_below`: whatever the facts are, no provision in play gives more than the result;
* `more_layers`: adding a layer never lowers the result. A state or a city can add protection but cannot take any away.
-/

namespace Eagle

/-- A provision in play: the condition on which it counts, and what it gives. -/
abbrev Layer := Fm × Lin

/-- The provisions that give a value, each on the condition that it applies and nothing in play overrides it. -/
def layersOf (cs : List Clause) : List Layer :=
  (cs.zip (liveFms 0 cs)).filterMap fun (c, f) => c.val.map (f, ·)

/-- `up`: `a` is at least `b`. Otherwise: at most. -/
def beatsFm (up : Bool) (a b : Lin) : Fm := if up then .leq b a else .leq a b

/-- Every one of these is out of play or gives no more (or no less) than `l`. -/
def bestFm (up : Bool) (l : Lin) : List Layer → Fm
  | [] => .tt
  | (g, m) :: ps => if m = l then bestFm up l ps else .and (.or g.neg (beatsFm up l m)) (bestFm up l ps)

/-- The rule "the highest of these governs" (or the lowest): each gives its value when it is in play and nothing in play beats it. -/
def topClauses (up : Bool) (ps : List Layer) : List Clause :=
  ps.map fun (f, l) => ⟨.and f (bestFm up l ps), some l, []⟩

namespace Layers

/-- `a` is at least as good as `b`. -/
def Beats (up : Bool) (a b : Int) : Prop := if up then b ≤ a else a ≤ b

theorem Beats.refl (up a) : Beats up a a := by unfold Beats; split <;> exact Int.le_refl a
theorem Beats.trans {up a b c} (h : Beats up a b) (h' : Beats up b c) : Beats up a c := by
  unfold Beats at *; split at h <;> simp_all <;> omega
theorem Beats.total (up a b) : Beats up a b ∨ Beats up b a := by unfold Beats; split <;> omega

theorem holds_beats (env up a b) : (beatsFm up a b).holds env ↔ Beats up (a.eval env) (b.eval env) := by
  unfold beatsFm Beats; split <;> simp

theorem holds_best (env up l) (ps : List Layer) :
    (bestFm up l ps).holds env ↔ ∀ p ∈ ps, p.1.holds env → Beats up (l.eval env) (p.2.eval env) := by
  induction ps with
  | nil => simp [bestFm]
  | cons p ps ih =>
    obtain ⟨g, m⟩ := p
    simp only [bestFm]
    split
    · next h => subst h; simp only [ih, List.mem_cons, forall_eq_or_imp]; exact ⟨fun h => ⟨fun _ => .refl _ _, h⟩, fun h => h.2⟩
    · simp only [Fm.holds_and, Fm.holds_or, Fm.holds_neg, holds_beats, ih, List.mem_cons, forall_eq_or_imp, Decidable.imp_iff_not_or]

/-- Without exceptions a clause is live exactly when its condition holds. -/
theorem live_plain (env) : ∀ (i : Nat) (cs : List Clause), (∀ c ∈ cs, c.over = []) →
    ∀ v d, ((Fm.or (someLive v cs (liveFms i cs)) (.and (noneLive cs (liveFms i cs)) (dfltFm v d))).holds env ↔
      (∃ c ∈ cs, c.cond.holds env ∧ ∃ l, c.val = some l ∧ env v = l.eval env) ∨
        ((∀ c ∈ cs, c.val.isSome → ¬ c.cond.holds env) ∧ (dfltFm v d).holds env)) := by
  have hu : ∀ (i : Nat) (cs : List Clause) (fs : List Fm), (∀ c ∈ cs, c.over = []) → unblocked i cs fs = .tt := by
    intro i cs
    induction cs with
    | nil => intro fs _; cases fs <;> rfl
    | cons c cs ih =>
      intro fs h
      cases fs with
      | nil => rfl
      | cons f fs => simp [unblocked, h c List.mem_cons_self, ih fs fun d hd => h d (List.mem_cons_of_mem _ hd)]
  have hs : ∀ (cs : List Clause) (i v : Nat), (∀ c ∈ cs, c.over = []) →
      ((someLive v cs (liveFms i cs)).holds env ↔ ∃ c ∈ cs, c.cond.holds env ∧ ∃ l, c.val = some l ∧ env v = l.eval env) := by
    intro cs
    induction cs with
    | nil => intro i v _; simp [someLive]
    | cons c cs ih =>
      intro i v h
      have ih := ih (i + 1) v fun d hd => h d (List.mem_cons_of_mem _ hd)
      have hu := hu i cs (liveFms (i + 1) cs) fun d hd => h d (List.mem_cons_of_mem _ hd)
      cases hv : c.val <;> simp [someLive, liveFms, hu, hv, ih]
  have hn : ∀ (cs : List Clause) (i : Nat), (∀ c ∈ cs, c.over = []) →
      ((noneLive cs (liveFms i cs)).holds env ↔ ∀ c ∈ cs, c.val.isSome → ¬ c.cond.holds env) := by
    intro cs
    induction cs with
    | nil => intro i _; simp [noneLive]
    | cons c cs ih =>
      intro i h
      have ih := ih (i + 1) fun d hd => h d (List.mem_cons_of_mem _ hd)
      have hu := hu i cs (liveFms (i + 1) cs) fun d hd => h d (List.mem_cons_of_mem _ hd)
      cases hv : c.val <;> simp [noneLive, liveFms, hu, hv, ih]
  intro i cs h v d
  simp only [Fm.holds_or, Fm.holds_and, hs cs i v h, hn cs i h]

/-- If any provision is in play, one of those in play is the best. -/
theorem exists_best (env up) : ∀ (ps : List Layer), (∃ p ∈ ps, p.1.holds env) →
    ∃ p ∈ ps, p.1.holds env ∧ ∀ q ∈ ps, q.1.holds env → Beats up (p.2.eval env) (q.2.eval env)
  | [], h => by simp at h
  | p :: ps, h => by
    by_cases ht : ∃ q ∈ ps, q.1.holds env
    · obtain ⟨b, hb, hl, hall⟩ := exists_best env up ps ht
      by_cases hp : p.1.holds env
      · rcases Beats.total up (p.2.eval env) (b.2.eval env) with h1 | h1
        · refine ⟨p, List.mem_cons_self, hp, fun q hq hq' => ?_⟩
          rcases List.mem_cons.1 hq with rfl | hq
          · exact .refl _ _
          · exact h1.trans (hall q hq hq')
        · refine ⟨b, List.mem_cons_of_mem _ hb, hl, fun q hq hq' => ?_⟩
          rcases List.mem_cons.1 hq with rfl | hq
          · exact h1
          · exact hall q hq hq'
      · refine ⟨b, List.mem_cons_of_mem _ hb, hl, fun q hq hq' => ?_⟩
        rcases List.mem_cons.1 hq with rfl | hq
        · exact absurd hq' hp
        · exact hall q hq hq'
    · obtain ⟨q, hq, hq'⟩ := h
      rcases List.mem_cons.1 hq with rfl | hq
      · refine ⟨q, List.mem_cons_self, hq', fun r hr hr' => ?_⟩
        rcases List.mem_cons.1 hr with rfl | hr
        · exact .refl _ _
        · exact absurd ⟨r, hr, hr'⟩ ht
      · exact absurd ⟨q, hq, hq'⟩ ht

/-- **What the rule means.** Its value is the best of the values that the provisions in play give; if none is in play, it is
what `otherwise` says. -/
theorem highest (env up) (ps : List Layer) (d : Option Lin) (v : Nat) :
    (Step.rule (topClauses up ps) d).holds env v ↔
      ((∃ p ∈ ps, p.1.holds env ∧ env v = p.2.eval env) ∧ ∀ p ∈ ps, p.1.holds env → Beats up (env v) (p.2.eval env)) ∨
        ((∀ p ∈ ps, ¬ p.1.holds env) ∧ (dfltFm v d).holds env) := by
  have hplain := live_plain env 0 (topClauses up ps) (by intro c hc; simp only [topClauses, List.mem_map] at hc; obtain ⟨_, _, rfl⟩ := hc; rfl) v d
  simp only [Step.holds, ruleFm]
  rw [hplain]
  have hmem : ∀ c, c ∈ topClauses up ps ↔ ∃ p ∈ ps, c = ⟨.and p.1 (bestFm up p.2 ps), some p.2, []⟩ := by
    intro c; simp only [topClauses, List.mem_map]; exact ⟨fun ⟨p, h, e⟩ => ⟨p, h, e.symm⟩, fun ⟨p, h, e⟩ => ⟨p, h, e.symm⟩⟩
  constructor
  · rintro (⟨c, hc, hl, l, he, hv⟩ | ⟨hn, hd⟩)
    · obtain ⟨p, hp, rfl⟩ := (hmem c).1 hc
      simp only [Fm.holds_and, holds_best, Option.some.injEq] at hl he
      subst he
      exact .inl ⟨⟨p, hp, hl.1, hv⟩, fun q hq hq' => hv ▸ hl.2 q hq hq'⟩
    · refine .inr ⟨fun p hp hl => ?_, hd⟩
      obtain ⟨b, hb, hb', hall⟩ := exists_best env up ps ⟨p, hp, hl⟩
      exact hn _ ((hmem _).2 ⟨b, hb, rfl⟩) rfl ⟨hb', (holds_best ..).2 hall⟩
  · rintro (⟨⟨p, hp, hl, hv⟩, hall⟩ | ⟨hn, hd⟩)
    · exact .inl ⟨_, (hmem _).2 ⟨p, hp, rfl⟩, ⟨hl, (holds_best ..).2 fun q hq hq' => hv ▸ hall q hq hq'⟩, _, rfl, hv⟩
    · refine .inr ⟨fun c hc _ hl => ?_, hd⟩
      obtain ⟨p, hp, rfl⟩ := (hmem c).1 hc
      exact hn p hp hl.1

/-- Whatever the facts are, no provision in play gives more than what governs. -/
theorem never_below {env ps d v} (h : (Step.rule (topClauses true ps) d).holds env v) {p : Layer} (hp : p ∈ ps) (hl : p.1.holds env) :
    p.2.eval env ≤ env v := by
  rcases (highest env true ps d v).1 h with ⟨_, h⟩ | ⟨h, _⟩
  · simpa [Beats] using h p hp hl
  · exact absurd hl (h p hp)

/-- A further layer adds protection and never takes any away: with more provisions in play, the highest is no lower. -/
theorem more_layers {env ps qs d v w} (h : (Step.rule (topClauses true ps) d).holds env v) (h' : (Step.rule (topClauses true qs) d).holds env w)
    (sub : ∀ p ∈ ps, p ∈ qs) (some_ : ∃ p ∈ ps, p.1.holds env) : env v ≤ env w := by
  rcases (highest env true ps d v).1 h with ⟨⟨p, hp, hl, hv⟩, _⟩ | ⟨h, _⟩
  · exact hv ▸ never_below h' (sub p hp) hl
  · obtain ⟨p, hp, hl⟩ := some_; exact absurd hl (h p hp)

end Layers

end Eagle

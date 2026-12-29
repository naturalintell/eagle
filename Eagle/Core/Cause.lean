import Eagle.Core.Cert

/-!
# What caused a breach

Law asks two questions about causes. *But for* this event, would it have happened? And if several events were each enough, as with two
fires that meet, the first question finds no cause at all; then the question is whether the event was *part of a set that was enough,
with nothing in it that was not needed*. Both speak of worlds in which some of the events did not happen. Here such a world is the law
together with the facts that these events leave, so both questions are statements about a program, and a certificate settles them.

`minimal_sound` and `butFor_sound` say that what the checkers accept is true. `butFor_in_every` and `two_fires` say how the two notions
fit: if more events never undo the harm, a but-for cause is in every set that is enough, and where two such sets share no event there is
no but-for cause.
-/

namespace Eagle.Cause

/-- A law, what is always true of the facts, the facts that a set of events leaves, and the harm. -/
structure Setting where
  law : Program
  givens : List Fm
  box : List Nat → List Iv
  harm : Fm

/-- A situation in which these events happened and no others. -/
def Setting.World (s : Setting) (S : List Nat) (env : Env) : Prop :=
  InBox env 0 (s.box S) ∧ s.law.Valid env ∧ ∀ f ∈ s.givens, f.holds env

/-- The law and the facts leave room for a situation with these events. Without this, everything could be said of them. -/
def Possible (s : Setting) (S : List Nat) : Prop := ∃ env, s.World S env

/-- These events can happen, and they are enough: the harm follows, whatever is not known. -/
def Enough (s : Setting) (S : List Nat) : Prop := Possible s S ∧ ∀ env, s.World S env → s.harm.holds env
/-- These events can happen without the others, and then there is no harm, whatever is not known. -/
def Spared (s : Setting) (S : List Nat) : Prop := Possible s S ∧ ∀ env, s.World S env → ¬ s.harm.holds env

theorem not_both {s S} (h : Enough s S) : ¬ Spared s S := fun g => let ⟨env, hw⟩ := h.1; g.2 env hw (h.2 env hw)

def without (e : Nat) (S : List Nat) : List Nat := S.filter (· != e)

/-- The harm came, and without `e` there would have been none. -/
def ButFor (s : Setting) (all : List Nat) (e : Nat) : Prop := Enough s all ∧ Spared s (without e all)

/-- Enough, and nothing in it can be left out: with any smaller part of it there is no harm. -/
def Minimal (s : Setting) (S : List Nat) : Prop := Enough s S ∧ ∀ T, T.Sublist S → T ≠ S → Spared s T

/-- `e` is a needed part of a set that was enough. -/
def PartOf (s : Setting) (all : List Nat) (e : Nat) : Prop := ∃ S, S.Sublist all ∧ e ∈ S ∧ Minimal s S

/-! ## Certificates -/

/-- With the events `set` there is harm, or there is none: the certificate shows that the opposite cannot be, and `seen` is
a situation with these events. -/
structure Case where
  set : List Nat
  harm : Bool
  uses : List Nat
  cert : Cert
  seen : List Int
deriving Repr, Inhabited

def Case.env (c : Case) : Env := fun i => c.seen.toArray.getD i 0
def Case.goal (s : Setting) (c : Case) : List Fm := s.givens ++ [if c.harm then s.harm.neg else s.harm]
def Case.ok (s : Setting) (c : Case) : Bool := s.law.refutes (s.box c.set) (c.goal s) c.uses c.cert && s.law.meets (s.box c.set) s.givens c.env

theorem Case.sound {s : Setting} {c : Case} (h : c.ok s = true) : if c.harm then Enough s c.set else Spared s c.set := by
  simp only [Case.ok, Bool.and_eq_true] at h
  have can : Possible s c.set := ⟨c.env, s.law.meets_sound _ _ _ h.2⟩
  have key : ∀ env, s.World c.set env → ¬ (if c.harm then s.harm.neg else s.harm).holds env := by
    intro env ⟨hb, hv, hg⟩ hf
    refine s.law.refute_sound _ _ _ _ h.1 env hb hv fun f hm => ?_
    rcases List.mem_append.1 hm with hm | hm
    · exact hg f hm
    · simp only [List.mem_singleton] at hm; exact hm ▸ hf
  cases hh : c.harm with
  | true => simp only [hh, ite_true, Fm.holds_neg, Decidable.not_not] at key ⊢; exact ⟨can, key⟩
  | false => simp only [hh, Bool.false_eq_true, ite_false] at key ⊢; exact ⟨can, key⟩

def shows (s : Setting) (cs : List Case) (S : List Nat) (harm : Bool) : Bool := cs.any fun c => c.set == S && c.harm == harm && c.ok s

theorem shows_enough {s cs S} (h : shows s cs S true = true) : Enough s S := by
  simp only [shows, List.any_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  obtain ⟨c, _, ⟨rfl, hh⟩, hc⟩ := h
  simpa [hh] using Case.sound hc

theorem shows_spared {s cs S} (h : shows s cs S false = true) : Spared s S := by
  simp only [shows, List.any_eq_true, Bool.and_eq_true, beq_iff_eq] at h
  obtain ⟨c, _, ⟨rfl, hh⟩, hc⟩ := h
  simpa [hh] using Case.sound hc

/-- Every part of a list, in order. -/
def parts : List Nat → List (List Nat)
  | [] => [[]]
  | a :: as => parts as ++ (parts as).map (a :: ·)

theorem mem_parts {T : List Nat} : ∀ {S : List Nat}, T.Sublist S → T ∈ parts S
  | [], h => by simp [parts, List.sublist_nil.1 h]
  | a :: as, h => by
    cases h with
    | cons _ h => exact List.mem_append_left _ (mem_parts h)
    | cons_cons _ h => exact List.mem_append_right _ (List.mem_map_of_mem (mem_parts h))

def isMinimal (s : Setting) (cs : List Case) (S : List Nat) : Bool := shows s cs S true && (parts S).all fun T => T == S || shows s cs T false
def isButFor (s : Setting) (cs : List Case) (all : List Nat) (e : Nat) : Bool := shows s cs all true && shows s cs (without e all) false

/-- **What `path` calls a set of causes is one**, for every situation that fits what is known. -/
theorem minimal_sound {s cs S} (h : isMinimal s cs S = true) : Minimal s S := by
  simp only [isMinimal, Bool.and_eq_true, List.all_eq_true, Bool.or_eq_true, beq_iff_eq] at h
  exact ⟨shows_enough h.1, fun T hT hne => shows_spared ((h.2 T (mem_parts hT)).resolve_left hne)⟩

/-- **“Without it, no breach” is proved.** -/
theorem butFor_sound {s cs all e} (h : isButFor s cs all e = true) : ButFor s all e := by
  simp only [isButFor, Bool.and_eq_true] at h
  exact ⟨shows_enough h.1, shows_spared h.2⟩

/-! ## How the two notions fit together -/

/-- More events never undo the harm. -/
def Mounting (s : Setting) : Prop := ∀ S T : List Nat, S.Sublist T → Spared s T → ∀ env, s.World S env → ¬ s.harm.holds env

theorem without_sublist {e : Nat} {S all : List Nat} (h : S.Sublist all) (he : e ∉ S) : S.Sublist (without e all) := by
  have := h.filter (· != e)
  rwa [show S.filter (· != e) = S from List.filter_eq_self.2 fun a ha => by simp; exact fun e' => he (e' ▸ ha)] at this

/-- A but-for cause is in every set that is enough. -/
theorem butFor_in_every {s all e S} (hm : Mounting s) (h : ButFor s all e) (sub : S.Sublist all) (hS : Enough s S) : e ∈ S := by
  refine Decidable.byContradiction fun he => ?_
  obtain ⟨env, hw⟩ := hS.1
  exact hm S _ (without_sublist sub he) h.2 env hw (hS.2 env hw)

/-- **Two fires.** If two sets that share no event are each enough, nothing is a but-for cause, though each set is a cause. -/
theorem two_fires {s all S T} (hm : Mounting s) (hS : S.Sublist all) (hT : T.Sublist all) (eS : Enough s S) (eT : Enough s T)
    (apart : ∀ e, e ∈ S → e ∉ T) : ∀ e, ¬ ButFor s all e :=
  fun e h => apart e (butFor_in_every hm h hS eS) (butFor_in_every hm h hT eT)

/-- If the whole plan is minimal, each event in it is a but-for cause. -/
theorem all_needed {s all} (h : Minimal s all) {e : Nat} (he : e ∈ all) : ButFor s all e :=
  ⟨h.1, h.2 _ List.filter_sublist fun hq => by
    have : e ∈ without e all := by rw [hq]; exact he
    simp [without] at this⟩

end Eagle.Cause

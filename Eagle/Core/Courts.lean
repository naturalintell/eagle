import Eagle.Core.Precedent

/-!
# Which cases bind which court

In the United States a case binds only the courts below the one that decided it, and in most courts of appeals that court
itself. Any other case may persuade, but nobody has to follow it. So the floor and the ceiling that past cases give depend on
where the question comes up, and two circuits can differ on the same facts until the Supreme Court decides.

This file says who binds whom, and proves what follows for floors and ceilings:

* `binds_below`: what binds a court binds every court whose decisions are appealed to it;
* `fewer_above`, `fewer_below`: with fewer cases the range can only get wider, so what holds with the cases that bind
  everywhere holds in every court;
* `no_common_rule`: where one circuit's floor is above another circuit's ceiling, no fair way of deciding follows both.
-/

namespace Eagle

inductive Court where
  /-- the Supreme Court of the United States -/
  | supreme
  /-- a federal court of appeals: 1 to 11, 12 for the District of Columbia, 13 for the Federal Circuit -/
  | circuit (n : Nat)
  /-- a federal district court, by circuit and state -/
  | district (n : Nat) (state : String)
  /-- the highest court of a state -/
  | high (state : String)
  | appeal (state : String)
  | trial (state : String)
  /-- a court that this file knows nothing about, by name -/
  | other (name : String)
deriving DecidableEq, Repr, Inhabited

/-- Whose law a question is about. -/
inductive Whose where
  | federal
  | state (name : String)
deriving DecidableEq, Repr, Inhabited

namespace Court

def known : Court → Bool
  | .other _ => false
  | _ => true

/-- The state whose own court this is. -/
def ofState : Court → Option String
  | .high s | .appeal s | .trial s => some s
  | _ => none

/-- A case decided by `c` must be followed by `f`. A case of the Supreme Court is taken to be about federal law. -/
def binds (q : Whose) (c f : Court) : Bool := match c, f with
  | _, .other _ => false
  | .supreme, _ => true
  -- a panel follows the earlier panels of its own circuit
  | .circuit n, .circuit m | .circuit n, .district m _ => n == m
  -- on the law of its own state, the highest court of the state has the last word everywhere; federal courts follow it too
  | .high _, .supreme => false
  | .high s, f => q == .state s || f.ofState == some s
  | .appeal s, .trial t => s == t
  | _, _ => false

/-- `c` stands above `d`: it binds it and is not bound by it. -/
def above (q : Whose) (c d : Court) : Bool := binds q c d && !binds q d c

/-- Decisions of `g` are appealed to `f`. -/
inductive Below : Court → Court → Prop
  | district (n s) : Below (.district n s) (.circuit n)
  | circuit (n) : Below (.circuit n) .supreme
  | trial (s) : Below (.trial s) (.appeal s)
  | appeal (s) : Below (.appeal s) (.high s)
  | high (s) : Below (.high s) .supreme

/-- The lowest court on the side where this one sits: whatever binds anybody there binds it. -/
def leaf : Court → Option Court
  | .supreme | .other _ => none
  | .circuit n => some (.district n "")
  | .district n s => some (.district n s)
  | .high s | .appeal s | .trial s => some (.trial s)

/-- What binds a court binds every court below it. -/
theorem binds_below {q c f g} (h : Below g f) (hb : binds q c f = true) : binds q c g = true := by
  cases h <;> cases c <;> simp_all [binds, ofState]

/-- The Supreme Court of the United States binds every court that is known here. -/
theorem supreme_binds (q f) (h : known f = true) : binds q .supreme f = true := by cases f <;> simp_all [binds, known]

/-- No court stands above the Supreme Court. -/
theorem none_above_supreme (q c) : above q c .supreme = false := by cases c <;> simp [above, binds]

end Court

/-- A decision: who made it, and on which day. -/
structure Ruling where
  court : Court
  day : Int
deriving DecidableEq, Repr, Inhabited

/-- Since October 1, 1981 (day 4291) the Eleventh Circuit is a court of its own. It took over the decisions that the old
Fifth Circuit had made before that day: Bonner v. City of Prichard, 661 F.2d 1206 (11th Cir. 1981). -/
def Ruling.binds (q : Whose) (r : Ruling) (f : Court) : Bool :=
  r.court.binds q f || (r.court == .circuit 5 && decide (r.day < 4291) && (Court.circuit 11).binds q f)

theorem Ruling.binds_below {q r f g} (h : Court.Below g f) (hb : r.binds q f = true) : Ruling.binds q r g = true := by
  simp only [Ruling.binds, Bool.or_eq_true, Bool.and_eq_true] at *
  exact hb.imp (Court.binds_below h) fun ⟨h1, h2⟩ => ⟨h1, Court.binds_below h h2⟩

namespace Precedent

variable {α : Type} (le : α → α → Prop)

theorem follows_fewer {f : α → Int} {cs ds : List (Case α)} (h : ∀ c ∈ ds, c ∈ cs) (hf : Follows f cs) : Follows f ds :=
  fun c hc => hf c (h c hc)

/-- With fewer cases every value above the floor stays above it, -/
theorem fewer_above {cs ds : List (Case α)} (h : ∀ c ∈ ds, c ∈ cs) {x m} (ha : AboveFloor le cs x m) : AboveFloor le ds x m :=
  fun c hc => ha c (h c hc)

/-- and every value below the ceiling stays below it. -/
theorem fewer_below {cs ds : List (Case α)} (h : ∀ c ∈ ds, c ∈ cs) {x m} (ha : BelowCeiling le cs x m) : BelowCeiling le ds x m :=
  fun c hc => ha c (h c hc)

/-- A past case with the decision that it is. -/
abbrev Decided (α : Type) := Ruling × Case α

/-- The cases that a court must follow. -/
def bindingIn (q : Whose) (f : Court) (cs : List (Decided α)) : List (Case α) := (cs.filter fun c => c.1.binds q f).map (·.2)

/-- The cases that every one of these courts must follow. -/
def bindingAll (q : Whose) (fs : List Court) (cs : List (Decided α)) : List (Case α) := (cs.filter fun c => fs.all fun f => c.1.binds q f).map (·.2)

theorem bindingAll_sub {q fs f} {cs : List (Decided α)} (hf : f ∈ fs) : ∀ c ∈ bindingAll q fs cs, c ∈ bindingIn q f cs := by
  intro c hc
  simp only [bindingAll, bindingIn, List.mem_map, List.mem_filter, List.all_eq_true] at *
  obtain ⟨d, ⟨h1, h2⟩, rfl⟩ := hc
  exact ⟨d, ⟨h1, h2 f hf⟩, rfl⟩

/-- **What holds everywhere holds here.** A judge in court `f` who follows the cases that bind `f` also stays within the
floor and the ceiling of the cases that bind all of the courts. -/
theorem everywhere {q fs f} {cs : List (Decided α)} (hf : f ∈ fs) {g : α → Int} (fair : Fair le g) (hg : Follows g (bindingIn q f cs)) (x : α) :
    AboveFloor le (bindingAll q fs cs) x (g x) ∧ BelowCeiling le (bindingAll q fs cs) x (g x) :=
  within le fair (follows_fewer (bindingAll_sub hf) hg) x

/-- A court follows at least the cases that bind the court above it. -/
theorem binding_below {q f g} {cs : List (Decided α)} (h : Court.Below g f) : ∀ c ∈ bindingIn q f cs, c ∈ bindingIn q g cs := by
  intro c hc
  simp only [bindingIn, List.mem_map, List.mem_filter] at *
  obtain ⟨d, ⟨h1, h2⟩, rfl⟩ := hc
  exact ⟨d, ⟨h1, Ruling.binds_below h h2⟩, rfl⟩

/-- **A split.** If a case in one circuit puts the floor for `x` above the ceiling that a case in another circuit sets for it,
then no fair way of deciding follows the cases of both. Whoever says that there is one rule for the whole country is wrong. -/
theorem no_common_rule {cs ds : List (Case α)} {c d : Case α} (hc : c ∈ cs) (hd : d ∈ ds) {x : α} (h1 : le c.at_ x) (h2 : le x d.at_)
    (h : d.out < c.out) : ¬ ∃ f, Fair le f ∧ Follows f cs ∧ Follows f ds := by
  rintro ⟨f, hf, h3, h4⟩
  have a := (within le hf h3 x).1 c hc h1
  have b := (within le hf h4 x).2 d hd h2
  omega

end Precedent

end Eagle

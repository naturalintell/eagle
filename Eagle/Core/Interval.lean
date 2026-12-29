import Eagle.Core.Basic
import Eagle.Core.Calendar

/-!
# Answers when some facts are not known

An agent rarely knows every fact. This evaluator takes a *range* for each fact (a point when it is known, everything
when it is not) and returns a range for everything the law concludes. The theorem `eval_sound` says that the range is
right for every situation that fits: whatever the missing facts turn out to be, and whatever a court decides within the
bounds that precedent sets, the true value is in the range. If the range is a single point, no further question can
change the answer.
-/

namespace Eagle

namespace Iv

def top : Iv := ⟨none, none⟩
def point (x : Int) : Iv := ⟨some x, some x⟩

def isPoint (v : Iv) : Option Int :=
  match v.lo, v.hi with
  | some a, some b => if a = b then some a else none
  | _, _ => none

def add (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (x + y) | _, _ => none,
   match a.hi, b.hi with | some x, some y => some (x + y) | _, _ => none⟩

def scale (c : Int) (v : Iv) : Iv :=
  if c = 0 then point 0
  else if 0 < c then ⟨v.lo.map (c * ·), v.hi.map (c * ·)⟩
  else ⟨v.hi.map (c * ·), v.lo.map (c * ·)⟩

/-- The smallest range that holds both. -/
def hull (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (Min.min x y) | _, _ => none,
   match a.hi, b.hi with | some x, some y => some (Max.max x y) | _, _ => none⟩

/-- The values in both. -/
def meet (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (Max.max x y) | some x, none => some x | none, y => y,
   match a.hi, b.hi with | some x, some y => some (Min.min x y) | some x, none => some x | none, y => y⟩

def minI (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (Min.min x y) | _, _ => none,
   match a.hi, b.hi with | some x, some y => some (Min.min x y) | some x, none => some x | none, y => y⟩

def maxI (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (Max.max x y) | some x, none => some x | none, y => y,
   match a.hi, b.hi with | some x, some y => some (Max.max x y) | _, _ => none⟩

def mulI (a b : Iv) : Iv :=
  match a.isPoint, b.isPoint with
  | some x, _ => scale x b
  | none, some y => scale y a
  | none, none =>
    match a.lo, b.lo with
    | some x, some y =>
      if 0 ≤ x ∧ 0 ≤ y then
        ⟨some (x * y), match a.hi, b.hi with | some u, some w => some (u * w) | _, _ => none⟩
      else top
    | _, _ => top

def roundI (r : Round) (q : Nat) (a : Iv) : Iv := ⟨a.lo.map (roundDiv r · q), a.hi.map (roundDiv r · q)⟩

/-- Where `f` never falls when either value grows. -/
def upI (f : Int → Int → Int) (a b : Iv) : Iv :=
  ⟨match a.lo, b.lo with | some x, some y => some (f x y) | _, _ => none,
   match a.hi, b.hi with | some x, some y => some (f x y) | _, _ => none⟩

/-- Months from one range of dates to another. -/
def monthsI (a b : Iv) : Iv :=
  ⟨match a.hi, b.lo with | some x, some y => some (monthsBetween x y) | _, _ => none,
   match a.lo, b.hi with | some x, some y => some (monthsBetween x y) | _, _ => none⟩

theorem mem_top (x) : Mem x top := ⟨by simp [top], by simp [top]⟩
theorem mem_point {x} : Mem x (point x) := ⟨by simp [point], by simp [point]⟩

theorem eq_of_isPoint {x a : Int} {v : Iv} (h : v.isPoint = some a) (m : Mem x v) : x = a := by
  obtain ⟨lo, hi⟩ := v
  unfold isPoint at h
  cases lo <;> cases hi <;> simp_all [Mem]
  omega

theorem mem_add {x y a b} (hx : Mem x a) (hy : Mem y b) : Mem (x + y) (add a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := hx; obtain ⟨h3, h4⟩ := hy
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [add]; omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [add]; omega

theorem mem_scale {x v} (c : Int) (h : Mem x v) : Mem (c * x) (scale c v) := by
  obtain ⟨lo, hi⟩ := v
  obtain ⟨h1, h2⟩ := h
  unfold scale
  split
  · next h => subst h; simp only [Int.zero_mul]; exact mem_point
  · split
    · next _ hc =>
      constructor
      · intro a ha; cases lo <;> simp_all; subst ha; exact Int.mul_le_mul_of_nonneg_left h1 (by omega)
      · intro a ha; cases hi <;> simp_all; subst ha; exact Int.mul_le_mul_of_nonneg_left h2 (by omega)
    · next _ hc =>
      constructor
      · intro a ha; cases hi <;> simp_all; subst ha; exact Int.mul_le_mul_of_nonpos_left (by omega) h2
      · intro a ha; cases lo <;> simp_all; subst ha; exact Int.mul_le_mul_of_nonpos_left (by omega) h1

theorem mem_hull_left {x a b} (h : Mem x a) : Mem x (hull a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := h
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [hull]; omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [hull]; omega

theorem mem_hull_right {x a b} (h : Mem x b) : Mem x (hull a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := h
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [hull]; omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [hull]; omega

theorem mem_meet {x a b} (h : Mem x a) (h' : Mem x b) : Mem x (meet a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := h; obtain ⟨h3, h4⟩ := h'
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [meet]; omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [meet]; omega

theorem mem_minI {x y a b} (h : Mem x a) (h' : Mem y b) : Mem (Min.min x y) (minI a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := h; obtain ⟨h3, h4⟩ := h'
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [minI]; omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [minI] <;> omega

theorem mem_maxI {x y a b} (h : Mem x a) (h' : Mem y b) : Mem (Max.max x y) (maxI a b) := by
  obtain ⟨al, ah⟩ := a; obtain ⟨bl, bh⟩ := b
  obtain ⟨h1, h2⟩ := h; obtain ⟨h3, h4⟩ := h'
  constructor
  · intro c hc; cases al <;> cases bl <;> simp_all [maxI] <;> omega
  · intro c hc; cases ah <;> cases bh <;> simp_all [maxI]; omega

theorem mem_mulI {x y a b} (h : Mem x a) (h' : Mem y b) : Mem (x * y) (mulI a b) := by
  unfold mulI
  split
  · next hp => rw [eq_of_isPoint hp h]; exact mem_scale _ h'
  · next hp => rw [eq_of_isPoint hp h', Int.mul_comm]; exact mem_scale _ h
  · split
    · next u w hu hw =>
      split
      · next hn =>
        have hxu := h.1 _ hu
        have hyw := h'.1 _ hw
        constructor
        · intro c hc; simp at hc; subst hc
          exact Int.mul_le_mul hxu hyw hn.2 (by omega)
        · intro c hc
          split at hc
          · next s t hs ht =>
            simp at hc; subst hc
            exact Int.mul_le_mul (h.2 _ hs) (h'.2 _ ht) (by omega) (by have := h.2 _ hs; omega)
          · simp at hc
      · exact mem_top _
    · exact mem_top _

theorem ediv_mono {a b : Int} (h : a ≤ b) (q : Int) (hq : 0 ≤ q) : a / q ≤ b / q := by
  by_cases h0 : q = 0
  · subst h0; simp
  · exact Int.ediv_le_ediv (by omega) h

theorem roundDiv_mono (r : Round) (q : Nat) {a b : Int} (h : a ≤ b) : roundDiv r a q ≤ roundDiv r b q := by
  cases r with
  | down => exact ediv_mono h _ (by omega)
  | up => simp only [roundDiv]; have := @ediv_mono (-b) (-a) (by omega) q (by omega); omega
  | near => exact ediv_mono (by omega) _ (by omega)

theorem mem_roundI {x a} (r q) (h : Mem x a) : Mem (roundDiv r x q) (roundI r q a) := by
  obtain ⟨al, ah⟩ := a
  obtain ⟨h1, h2⟩ := h
  constructor
  · intro c hc; cases al <;> simp_all [roundI]; subst hc; exact roundDiv_mono _ _ h1
  · intro c hc; cases ah <;> simp_all [roundI]; subst hc; exact roundDiv_mono _ _ h2

theorem mem_plusI {x y a b} (h : Mem x a) (h' : Mem y b) : Mem (plusMonths x y) (upI plusMonths a b) := by
  constructor
  · intro c hc; simp only [upI] at hc
    split at hc
    · next u w hu hw => simp at hc; subst hc; exact plusMonths_mono (h.1 _ hu) (h'.1 _ hw)
    · simp at hc
  · intro c hc; simp only [upI] at hc
    split at hc
    · next u w hu hw => simp at hc; subst hc; exact plusMonths_mono (h.2 _ hu) (h'.2 _ hw)
    · simp at hc

theorem mem_monthsI {x y a b} (h : Mem x a) (h' : Mem y b) : Mem (monthsBetween x y) (monthsI a b) := by
  constructor
  · intro c hc; simp only [monthsI] at hc
    split at hc
    · next u w hu hw => simp at hc; subst hc; exact monthsBetween_mono (h.2 _ hu) (h'.1 _ hw)
    · simp at hc
  · intro c hc; simp only [monthsI] at hc
    split at hc
    · next u w hu hw => simp at hc; subst hc; exact monthsBetween_mono (h.1 _ hu) (h'.2 _ hw)
    · simp at hc

end Iv

/-! ## Expressions and conditions -/

def lookup (box : List Iv) (i : Nat) : Iv := (box[i]?).getD .top

def Lin.ivSum (box : List Iv) : List (Int × Nat) → Iv
  | [] => .point 0
  | (c, i) :: ts => .add (.scale c (lookup box i)) (ivSum box ts)

def Lin.iv (box : List Iv) (l : Lin) : Iv := .add (.point l.k) (Lin.ivSum box l.ts)

inductive Tri where
  | yes
  | no
  | open
deriving DecidableEq, Repr, Inhabited, BEq

def Fm.tri (box : List Iv) : Fm → Tri
  | .tt => .yes
  | .ff => .no
  | .le l =>
    let v := l.iv box
    match v.hi, v.lo with
    | some h, some lo => if h ≤ 0 then .yes else if 1 ≤ lo then .no else .open
    | some h, none => if h ≤ 0 then .yes else .open
    | none, some lo => if 1 ≤ lo then .no else .open
    | none, none => .open
  | .and f g =>
    match f.tri box, g.tri box with
    | .no, _ => .no
    | _, .no => .no
    | .yes, .yes => .yes
    | _, _ => .open
  | .or f g =>
    match f.tri box, g.tri box with
    | .yes, _ => .yes
    | _, .yes => .yes
    | .no, .no => .no
    | _, _ => .open

/-- `env` fits `box` on every value that `box` speaks of. -/
def Fits (env : Env) (box : List Iv) : Prop := ∀ i, Iv.Mem (env i) (lookup box i)

theorem Lin.mem_iv {env box} (h : Fits env box) (l : Lin) : Iv.Mem (l.eval env) (l.iv box) := by
  have hs : ∀ ts, Iv.Mem (Lin.sum env ts) (Lin.ivSum box ts) := by
    intro ts
    induction ts with
    | nil => exact Iv.mem_point
    | cons t ts ih => obtain ⟨c, i⟩ := t; exact Iv.mem_add (Iv.mem_scale c (h i)) ih
  exact Iv.mem_add Iv.mem_point (hs _)

theorem Fm.tri_sound {env box} (h : Fits env box) (f : Fm) :
    (f.tri box = .yes → f.holds env) ∧ (f.tri box = .no → ¬ f.holds env) := by
  induction f with
  | tt => simp [tri]
  | ff => simp [tri]
  | le l =>
    have m := l.mem_iv h
    simp only [tri, holds_le]
    obtain ⟨m1, m2⟩ := m
    cases hl : (l.iv box).lo <;> cases hh : (l.iv box).hi <;> simp only [hl, hh] at m1 m2 ⊢
    · simp
    · have := m2 _ rfl; constructor <;> split <;> simp_all <;> omega
    · have := m1 _ rfl; constructor <;> split <;> simp_all <;> omega
    · have := m1 _ rfl; have := m2 _ rfl
      constructor
      · split
        · intro; omega
        · split <;> simp
      · split
        · simp
        · split
          · intro; omega
          · simp
  | and f g ihf ihg =>
    simp only [tri, holds_and]
    cases hf : f.tri box <;> cases hg : g.tri box <;> simp_all
  | or f g ihf ihg =>
    simp only [tri, holds_or]
    cases hf : f.tri box <;> cases hg : g.tri box <;> simp_all

/-! ## Steps -/

def joinOpt : Option Iv → Option Iv → Option Iv
  | some a, some b => some (.hull a b)
  | some a, none => some a
  | none, b => b

/-- The values of the clauses that may be live. -/
def someIv (box : List Iv) : List Clause → List Fm → Option Iv
  | c :: cs, f :: fs =>
    match c.val with
    | some l => if f.tri box = .no then someIv box cs fs else joinOpt (some (l.iv box)) (someIv box cs fs)
    | none => someIv box cs fs
  | _, _ => none

def dfltIv (box : List Iv) : Option Lin → Iv
  | some l => l.iv box
  | none => .top

def ruleIv (box : List Iv) (cs : List Clause) (dflt : Option Lin) : Iv :=
  let ls := liveFms 0 cs
  let a := someIv box cs ls
  let b := if (noneLive cs ls).tri box = .no then none else some (dfltIv box dflt)
  (joinOpt a b).getD .top

def judgeIv (box : List Iv) : List Bound → Iv
  | [] => .top
  | b :: bs =>
    if b.guard.tri box = .yes then
      .meet (if b.lower then ⟨(b.bound.iv box).lo, none⟩ else ⟨none, (b.bound.iv box).hi⟩) (judgeIv box bs)
    else judgeIv box bs

def Step.iv (box : List Iv) : Step → Iv
  | .rule cs d => ruleIv box cs d
  | .judge bs => judgeIv box bs
  | .mul a b => .mulI (a.iv box) (b.iv box)
  | .round r q a => .roundI r q (a.iv box)
  | .min a b => .minI (a.iv box) (b.iv box)
  | .max a b => .maxI (a.iv box) (b.iv box)
  | .plusMonths d m => .upI Eagle.plusMonths (d.iv box) (m.iv box)
  | .monthsBetween a b => .monthsI (a.iv box) (b.iv box)

def evalSteps (box : List Iv) : List Step → List Iv
  | [] => box
  | s :: ss => evalSteps (box ++ [s.iv box]) ss

/-- The range of every fact and every conclusion. `box` gives the ranges of the facts. -/
def Program.eval (p : Program) (box : List Iv) : List Iv := evalSteps box p.steps

theorem someIv_sound {env box v} (h : Fits env box) (cs : List Clause) (fs : List Fm)
    (hl : (someLive v cs fs).holds env) : ∃ iv, someIv box cs fs = some iv ∧ Iv.Mem (env v) iv := by
  induction cs generalizing fs with
  | nil => simp [someLive] at hl
  | cons c cs ih =>
    cases fs with
    | nil => simp [someLive] at hl
    | cons f fs =>
      simp only [someLive, someIv] at hl ⊢
      cases hv : c.val with
      | none => simp only [hv] at hl ⊢; exact ih fs hl
      | some l =>
        simp only [hv, Fm.holds_or, Fm.holds_and, Fm.holds_eql, Lin.eval_var] at hl ⊢
        rcases hl with ⟨hf, he⟩ | hl
        · have hn : f.tri box ≠ .no := fun hc => (f.tri_sound h).2 hc hf
          simp only [hn, ite_false]
          have hm : Iv.Mem (env v) (l.iv box) := he ▸ l.mem_iv h
          cases hs : someIv box cs fs with
          | none => exact ⟨_, rfl, hm⟩
          | some w => exact ⟨_, rfl, Iv.mem_hull_left hm⟩
        · obtain ⟨w, hw, hm⟩ := ih fs hl
          split
          · exact ⟨w, hw, hm⟩
          · rw [hw]; exact ⟨_, rfl, Iv.mem_hull_right hm⟩

theorem Step.iv_sound {env box v} (h : Fits env box) (s : Step) (hs : s.holds env v) :
    Iv.Mem (env v) (s.iv box) := by
  cases s with
  | rule cs d =>
    simp only [Step.holds, ruleFm, Fm.holds_or, Fm.holds_and] at hs
    simp only [Step.iv, ruleIv]
    rcases hs with hs | ⟨hn, hd⟩
    · obtain ⟨w, hw, hm⟩ := someIv_sound h cs _ hs
      rw [hw]
      split
      · exact hm
      · exact Iv.mem_hull_left hm
    · have hn' : (noneLive cs (liveFms 0 cs)).tri box ≠ .no := fun hc => (Fm.tri_sound h _).2 hc hn
      simp only [hn', ite_false]
      have hm : Iv.Mem (env v) (dfltIv box d) := by
        cases d with
        | none => exact Iv.mem_top _
        | some l => simp only [dfltFm, Fm.holds_eql, Lin.eval_var] at hd; exact hd ▸ l.mem_iv h
      cases hs : someIv box cs (liveFms 0 cs) with
      | none => exact hm
      | some w => exact Iv.mem_hull_right hm
  | judge bs =>
    simp only [Step.holds] at hs
    simp only [Step.iv]
    induction bs with
    | nil => exact Iv.mem_top _
    | cons b bs ih =>
      have ih := ih (fun b' hb => hs b' (List.mem_cons_of_mem _ hb))
      have hb := hs b List.mem_cons_self
      simp only [judgeIv]
      split
      · next hg =>
        have hb := hb ((b.guard.tri_sound h).1 hg)
        have hm := b.bound.mem_iv h
        refine Iv.mem_meet ?_ ih
        split
        · next hl =>
          simp only [hl, ite_true] at hb
          exact ⟨fun a ha => Int.le_trans (hm.1 a ha) hb, by simp⟩
        · next hl =>
          simp only [hl] at hb
          exact ⟨by simp, fun a ha => Int.le_trans hb (hm.2 a ha)⟩
      · exact ih
  | mul a b => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_mulI (a.mem_iv h) (b.mem_iv h)
  | round r q a => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_roundI _ _ (a.mem_iv h)
  | min a b => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_minI (a.mem_iv h) (b.mem_iv h)
  | max a b => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_maxI (a.mem_iv h) (b.mem_iv h)
  | plusMonths a b => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_plusI (a.mem_iv h) (b.mem_iv h)
  | monthsBetween a b => simp only [Step.holds] at hs; rw [hs]; exact Iv.mem_monthsI (a.mem_iv h) (b.mem_iv h)

theorem Fits.snoc {env box iv} (h : Fits env box) (hm : Iv.Mem (env box.length) iv) : Fits env (box ++ [iv]) := by
  intro i
  unfold lookup
  rw [List.getElem?_append]
  split
  · exact h i
  · by_cases hi : i = box.length
    · subst hi; simpa using hm
    · have : ([iv] : List Iv)[i - box.length]? = none := by
        rw [List.getElem?_eq_none]; simp; omega
      rw [this]; exact Iv.mem_top _

theorem evalSteps_sound {env} (ss : List Step) (box : List Iv) (h : Fits env box)
    (hs : StepsHold env box.length ss) : Fits env (evalSteps box ss) := by
  induction ss generalizing box with
  | nil => exact h
  | cons s ss ih =>
    obtain ⟨h1, h2⟩ := hs
    exact ih _ (h.snoc (s.iv_sound h h1)) (by simpa using h2)

theorem InBox.fits {env} : ∀ (box : List Iv) (n : Nat), InBox env n box → ∀ i, Iv.Mem (env (n + i)) (lookup box i)
  | [], _, _, _ => Iv.mem_top _
  | v :: vs, n, h, i => by
    cases i with
    | zero => exact h.1
    | succ i =>
      have := InBox.fits vs (n + 1) h.2 i
      simpa [lookup, Nat.add_assoc, Nat.add_comm 1 i] using this

/-- **Answers are right for every way the open facts can turn out.** Take any ranges for the facts, and any situation
that fits them and respects the law. Then every conclusion of the law lies in the range that `eval` computed. -/
theorem Program.eval_sound (p : Program) (box : List Iv) (hn : box.length = p.n) (env : Env)
    (hbox : InBox env 0 box) (hv : p.Valid env) (i : Nat) : Iv.Mem (env i) (lookup (p.eval box) i) := by
  have hf : Fits env box := fun i => by simpa using InBox.fits box 0 hbox i
  exact evalSteps_sound p.steps box hf (by rw [hn]; exact hv) i

end Eagle

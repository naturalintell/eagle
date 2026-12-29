import Eagle.Core.Interval

/-!
# Answers about every case

"Nobody in this position can be owed less than …", "this plan cannot break the rule", "these three facts decide the
case". Each says that *no* situation of some kind exists. A search looks for such a situation; when there is none it
hands over a certificate, and `check` below decides whether the certificate is any good. The search is not trusted:
`refute_sound` says that an accepted certificate is a proof.
-/

namespace Eagle

/-- Why a list of conditions cannot all hold. Positions count from the newest condition. -/
inductive Cert where
  /-- these multiples of the conditions add up to something positive being at most zero -/
  | farkas (ms : List (Nat × Nat))
  /-- a combination whose coefficients are all divisible by `d` may be divided and rounded -/
  | cut (ms : List (Nat × Nat)) (d : Nat) (c : Cert)
  /-- condition `h` is "one or the other": both lead nowhere -/
  | split (h : Nat) (l r : Cert)
  /-- either `x ≤ 0` or `x ≥ 1`: both lead nowhere -/
  | branch (x : Lin) (l r : Cert)
deriving Repr, Inhabited, BEq

/-- Add a condition, taking "and" apart. -/
def push : Fm → List Fm → List Fm
  | .tt, c => c
  | .and f g, c => push g (push f c)
  | .ff, c => .ff :: c
  | .le l, c => .le l :: c
  | .or f g, c => .or f g :: c

def pushAll : List Fm → List Fm → List Fm
  | [], c => c
  | f :: fs, c => pushAll fs (push f c)

def linOf : Option Fm → Lin
  | some (.le l) => l
  | some .ff => .const 1
  | _ => .const 0

def comb (ctx : List Fm) : List (Nat × Nat) → Lin
  | [] => .const 0
  | (h, m) :: ms => .add (.scale m (linOf ctx[h]?)) (comb ctx ms)

def allZero : List (Int × Nat) → Bool
  | [] => true
  | (c, _) :: ts => c == 0 && allZero ts

def divides (d : Int) : List (Int × Nat) → Bool
  | [] => true
  | (c, _) :: ts => c % d == 0 && divides d ts

def divTs (d : Int) : List (Int × Nat) → List (Int × Nat)
  | [] => []
  | (c, i) :: ts => (c / d, i) :: divTs d ts

def divided (d : Int) (l : Lin) : Lin := ⟨-((-l.k) / d), divTs d l.ts⟩

def check (ctx : List Fm) : Cert → Bool
  | .farkas ms => let l := comb ctx ms; allZero l.ts && decide (1 ≤ l.k)
  | .cut ms d c =>
    let l := comb ctx ms
    decide (0 < d) && divides d l.ts && check (.le (divided d l) :: ctx) c
  | .split h l r =>
    match ctx[h]? with
    | some (.or f g) => check (push f ctx) l && check (push g ctx) r
    | _ => false
  | .branch x l r => check (.le x :: ctx) l && check (.le (x.neg.shift 1) :: ctx) r

def All (env : Env) (ctx : List Fm) : Prop := ∀ f ∈ ctx, f.holds env

theorem All.push {env} : ∀ (f : Fm) {ctx}, All env ctx → f.holds env → All env (push f ctx)
  | .tt, _, h, _ => h
  | .and f g, _, h, hf => (All.push g (All.push f h hf.1) hf.2)
  | .ff, _, _, hf => hf.elim
  | .le _, _, h, hf => by intro x hx; rcases List.mem_cons.1 hx with rfl | hx; exact hf; exact h x hx
  | .or _ _, _, h, hf => by intro x hx; rcases List.mem_cons.1 hx with rfl | hx; exact hf; exact h x hx

theorem All.pushAll {env} : ∀ (fs : List Fm) {ctx}, All env ctx → All env fs → All env (pushAll fs ctx)
  | [], _, h, _ => h
  | f :: fs, _, h, hf =>
    All.pushAll fs (All.push f h (hf f List.mem_cons_self)) (fun x hx => hf x (List.mem_cons_of_mem _ hx))

theorem linOf_le {env ctx} (h : All env ctx) (i : Nat) : (linOf ctx[i]?).eval env ≤ 0 := by
  cases hc : ctx[i]? with
  | none => simp [linOf]
  | some f =>
    have := h f (List.mem_of_getElem? hc)
    cases f <;> simp_all [linOf]

theorem comb_le {env ctx} (h : All env ctx) (ms) : (comb ctx ms).eval env ≤ 0 := by
  induction ms with
  | nil => simp [comb]
  | cons m ms ih =>
    obtain ⟨i, m⟩ := m
    simp only [comb, Lin.eval_add, Lin.eval_scale]
    have h1 := linOf_le h i
    have : (m : Int) * (linOf ctx[i]?).eval env ≤ 0 := Int.mul_nonpos_of_nonneg_of_nonpos (by omega) h1
    omega

theorem sum_allZero {env} : ∀ ts, allZero ts = true → Lin.sum env ts = 0
  | [], _ => rfl
  | (c, i) :: ts, h => by
    simp only [allZero, Bool.and_eq_true, beq_iff_eq] at h
    simp [h.1, sum_allZero ts h.2]

theorem sum_divides {env} (d : Int) : ∀ ts, divides d ts = true →
    Lin.sum env ts = d * Lin.sum env (divTs d ts)
  | [], _ => by simp [divTs]
  | (c, i) :: ts, h => by
    simp only [divides, Bool.and_eq_true, beq_iff_eq] at h
    have h1 : d * (c / d) = c := Int.mul_ediv_cancel' (Int.dvd_of_emod_eq_zero h.1)
    simp only [Lin.sum_cons, divTs, sum_divides d ts h.2, Int.mul_add, ← Int.mul_assoc, h1]

theorem divided_le {env} (d : Int) (hd : 0 < d) (l : Lin) (h : divides d l.ts = true) (hl : l.eval env ≤ 0) :
    (divided d l).eval env ≤ 0 := by
  simp only [Lin.eval, divided] at hl ⊢
  rw [sum_divides d _ h] at hl
  have : Lin.sum env (divTs d l.ts) ≤ (-l.k) / d := by
    rw [Int.le_ediv_iff_mul_le hd, Int.mul_comm]; omega
  omega

theorem check_sound {env} (c : Cert) : ∀ {ctx}, check ctx c = true → ¬ All env ctx := by
  induction c with
  | farkas ms =>
    intro ctx h ha
    simp only [check, Bool.and_eq_true, decide_eq_true_eq] at h
    have h1 := comb_le ha ms
    have h2 := sum_allZero (env := env) _ h.1
    simp only [Lin.eval, h2] at h1
    omega
  | cut ms d c ih =>
    intro ctx h ha
    simp only [check, Bool.and_eq_true, decide_eq_true_eq] at h
    refine ih h.2 (All.push (.le _) ha ?_)
    exact divided_le d (by omega) _ h.1.2 (comb_le ha ms)
  | split i l r ihl ihr =>
    intro ctx h ha
    simp only [check] at h
    split at h
    · next f g hc =>
      simp only [Bool.and_eq_true] at h
      rcases ha _ (List.mem_of_getElem? hc) with hf | hg
      · exact ihl h.1 (ha.push f hf)
      · exact ihr h.2 (ha.push g hg)
    · simp at h
  | branch x l r ihl ihr =>
    intro ctx h ha
    simp only [check, Bool.and_eq_true] at h
    by_cases hx : x.eval env ≤ 0
    · exact ihl h.1 (All.push (.le x) ha hx)
    · exact ihr h.2 (All.push (.le _) ha (by simp; omega))

/-! ## What the steps say, as conditions -/

def orElseTT (c : Bool) (f : Fm) : Fm := if c then f else .tt

/-- What the sign of `b` says about a product `w = a·b`, when the limits of `b` are not known. -/
def signFms (w a b : Lin) (ia : Iv) : List Fm :=
  (match ia.lo with
    | some x => [Fm.or (.leq b (.const (-1))) (.leq (b.scale x) w), .or (.leq (.const 1) b) (.leq w (b.scale x))]
    | none => []) ++
  (match ia.hi with
    | some x => [Fm.or (.leq b (.const (-1))) (.leq w (b.scale x)), .or (.leq (.const 1) b) (.leq (b.scale x) w)]
    | none => [])

/-- Inequalities that hold for a product when its factors have known limits. -/
def mulFms (v : Nat) (a b : Lin) (ia ib : Iv) : List Fm :=
  let w := Lin.var v
  let corner (up : Bool) : Option Int → Option Int → List Fm
    | some x, some y =>
      let l := ((b.scale x).add (a.scale y)).shift (-(x * y))
      [if up then .leq w l else .leq l w]
    | _, _ => []
  (match ia.isPoint with | some x => [Fm.eql w (b.scale x)] | none => []) ++
  (match ib.isPoint with | some y => [Fm.eql w (a.scale y)] | none => []) ++
  corner false ia.lo ib.lo ++ corner false ia.hi ib.hi ++ corner true ia.lo ib.hi ++ corner true ia.hi ib.lo ++
  (if ib.lo.isNone then signFms w a b ia else []) ++ (if ia.lo.isNone then signFms w b a ib else [])

/-- The values of `x` at which some condition about `x` alone turns. -/
def Fm.turns (x : Nat) : Fm → List Int
  | .le ⟨k, [(c, y)]⟩ => if x ≠ y then [] else if 0 < c then [(-k) / c + 1] else if c < 0 then [-((-k) / (-c))] else []
  | .and f g | .or f g => Fm.turns x f ++ Fm.turns x g
  | _ => []

def Step.conds : Step → List Fm
  | .rule cs _ => cs.map (·.cond)
  | .judge bs => bs.map (·.guard)
  | _ => []

/-- Every number at which a condition of the law or of the goal turns on value `v` alone, such as an age that the law names. -/
def Program.marks (p : Program) (goal : List Fm) (v : Nat) : List Int :=
  ((goal ++ p.steps.flatMap Step.conds).flatMap (Fm.turns v)).foldr (fun m ms => if ms.contains m then ms else m :: ms) []

/-- Dates at which a count of months changes, at most forty of them. Any list would do; these make the count exact. -/
def turns (count : Int → Int) (at_ : Int → Int) (l h : Int) : List Int :=
  let m := count l; let n := count h
  let lo := Min.min m n; let k := (Max.max m n - lo).toNat
  let step := k / 40 + 1
  (List.range (k / step)).map fun (i : Nat) => at_ (lo + 1 + (i * step : Nat))

/-- The latest day from which `m` months fit before `b`. -/
def latestFrom (b m : Int) : Int :=
  let p := plusMonths b (-m)
  if monthsBetween (p + 3) b ≥ m then p + 3 else if monthsBetween (p + 2) b ≥ m then p + 2 else if monthsBetween (p + 1) b ≥ m then p + 1 else p

/-- With one date known and the other in a range, the months are tied to the date: at the counts in `ms`, which the law speaks of, and at some
others in between. -/
def monthsFms (ms : List Int) (v : Nat) (a b : Lin) (ia ib : Iv) : List Fm :=
  .or (.leq (b.shift 1) a) (.leq (.const 0) (.var v)) ::
  match ia.isPoint, ib.isPoint with
  | some x, none => (ms.map (plusMonths x ·) ++ between ib (monthsBetween x ·) (plusMonths x ·)).flatMap fun t =>
      [.or (.leq b (.const (t - 1))) (.leq (.const (monthsBetween x t)) (.var v)),
       .or (.leq (.const t) b) (.leq (.var v) (.const (monthsBetween x (t - 1))))]
  | none, some y => (ms.map (latestFrom y ·) ++ between ia (monthsBetween · y) (latestFrom y ·)).flatMap fun t =>
      [.or (.leq (.const (t + 1)) a) (.leq (.const (monthsBetween t y)) (.var v)),
       .or (.leq a (.const t)) (.leq (.var v) (.const (monthsBetween (t + 1) y)))]
  | _, _ => []
where between (iv : Iv) (count at_ : Int → Int) : List Int := match iv.lo, iv.hi with
  | some l, some h => turns count at_ l h
  | _, _ => []

/-- Conditions that every situation meets when it respects the step. -/
def Step.fms (ms : Nat → List Int) (box : List Iv) (v : Nat) : Step → List Fm
  | .rule cs d => [ruleFm v cs d]
  | .judge bs => bs.map fun b =>
      .or b.guard.neg (if b.lower then .leq b.bound (.var v) else .leq (.var v) b.bound)
  | .min a b => [.leq (.var v) a, .leq (.var v) b, .or (.leq a (.var v)) (.leq b (.var v))]
  | .max a b => [.leq a (.var v), .leq b (.var v), .or (.leq (.var v) a) (.leq (.var v) b)]
  | .round r q a =>
    if q = 0 then [] else
    match r with
    | .down => [.leq ((Lin.var v).scale q) a, .leq (a.shift (1 - q)) ((Lin.var v).scale q)]
    | .up => [.leq a ((Lin.var v).scale q), .leq ((Lin.var v).scale q) (a.shift (q - 1))]
    | .near =>
      let a' := (a.scale 2).shift q
      [.leq ((Lin.var v).scale (2 * q)) a', .leq (a'.shift (1 - 2 * q)) ((Lin.var v).scale (2 * q))]
  | .mul a b => mulFms v a b (a.iv box) (b.iv box)
  | .plusMonths d m => match (m.iv box).isPoint with
    | some n => if 0 ≤ n then [.leq (d.shift (fewest n)) (.var v), .leq (.var v) (d.shift (most n))] else []
    | none => []
  | .monthsBetween a b => monthsFms (ms v) v a b (a.iv box) (b.iv box)

theorem ediv_bounds (a : Int) (q : Int) (hq : 0 < q) : q * (a / q) ≤ a ∧ a < q * (a / q) + q := by
  have h1 := Int.mul_ediv_add_emod a q
  have h2 := Int.emod_nonneg a (Int.ne_of_gt hq)
  have h3 := Int.emod_lt_of_pos a hq
  omega

theorem corner_ll {a b x y : Int} (h1 : x ≤ a) (h2 : y ≤ b) : x * b + y * a - x * y ≤ a * b := by
  have := Int.mul_nonneg (Int.sub_nonneg_of_le h1) (Int.sub_nonneg_of_le h2); grind
theorem corner_uu {a b x y : Int} (h1 : a ≤ x) (h2 : b ≤ y) : x * b + y * a - x * y ≤ a * b := by
  have := Int.mul_nonneg (Int.sub_nonneg_of_le h1) (Int.sub_nonneg_of_le h2); grind
theorem corner_lu {a b x y : Int} (h1 : x ≤ a) (h2 : b ≤ y) : a * b ≤ x * b + y * a - x * y := by
  have := Int.mul_nonneg (Int.sub_nonneg_of_le h1) (Int.sub_nonneg_of_le h2); grind
theorem corner_ul {a b x y : Int} (h1 : a ≤ x) (h2 : y ≤ b) : a * b ≤ x * b + y * a - x * y := by
  have := Int.mul_nonneg (Int.sub_nonneg_of_le h1) (Int.sub_nonneg_of_le h2); grind

theorem signFms_sound {env w a b ia} (ha : Iv.Mem (a.eval env) ia) (hw : w.eval env = a.eval env * b.eval env) :
    All env (signFms w a b ia) := by
  intro f hf
  simp only [signFms, List.mem_append] at hf
  rcases hf with hf | hf
  · split at hf
    · next x hx =>
      have h := ha.1 _ hx
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
      rcases hf with rfl | rfl
      · by_cases hb : 0 ≤ b.eval env
        · refine Or.inr ?_; have := corner_ll h hb; simp [hw]; omega
        · refine Or.inl ?_; simp; omega
      · by_cases hb : b.eval env ≤ 0
        · refine Or.inr ?_; have := corner_lu h hb; simp [hw]; omega
        · refine Or.inl ?_; simp; omega
    · simp at hf
  · split at hf
    · next x hx =>
      have h := ha.2 _ hx
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
      rcases hf with rfl | rfl
      · by_cases hb : 0 ≤ b.eval env
        · refine Or.inr ?_; have := corner_ul h hb; simp [hw]; omega
        · refine Or.inl ?_; simp; omega
      · by_cases hb : b.eval env ≤ 0
        · refine Or.inr ?_; have := corner_uu h hb; simp [hw]; omega
        · refine Or.inl ?_; simp; omega
    · simp at hf

theorem mulFms_sound {env v a b ia ib} (ha : Iv.Mem (a.eval env) ia) (hb : Iv.Mem (b.eval env) ib)
    (hv : env v = a.eval env * b.eval env) : All env (mulFms v a b ia ib) := by
  intro f hf
  simp only [mulFms, List.mem_append] at hf
  rcases hf with ((((((hf | hf) | hf) | hf) | hf) | hf) | hf) | hf
  · split at hf
    · next x hx => simp at hf; subst hf; simp [hv, Iv.eq_of_isPoint hx ha]
    · simp at hf
  · split at hf
    · next x hx => simp at hf; subst hf; simp [hv, Iv.eq_of_isPoint hx hb, Int.mul_comm]
    · simp at hf
  · split at hf
    · next x y hx hy => simp at hf; subst hf; have := corner_ll (ha.1 _ hx) (hb.1 _ hy); simp [hv]; omega
    · simp at hf
  · split at hf
    · next x y hx hy => simp at hf; subst hf; have := corner_uu (ha.2 _ hx) (hb.2 _ hy); simp [hv]; omega
    · simp at hf
  · split at hf
    · next x y hx hy => simp at hf; subst hf; have := corner_lu (ha.1 _ hx) (hb.2 _ hy); simp [hv]; omega
    · simp at hf
  · split at hf
    · next x y hx hy => simp at hf; subst hf; have := corner_ul (ha.2 _ hx) (hb.1 _ hy); simp [hv]; omega
    · simp at hf
  · split at hf
    · exact signFms_sound (w := .var v) ha (by simpa using hv) f hf
    · simp at hf
  · split at hf
    · exact signFms_sound (w := .var v) hb (by rw [Int.mul_comm]; simpa using hv) f hf
    · simp at hf

theorem monthsFms_sound {env ms v a b ia ib} (ha : Iv.Mem (a.eval env) ia) (hb : Iv.Mem (b.eval env) ib)
    (hv : env v = monthsBetween (a.eval env) (b.eval env)) : All env (monthsFms ms v a b ia ib) := by
  intro f hf
  simp only [monthsFms, List.mem_cons] at hf
  rcases hf with rfl | hf
  · by_cases hc : a.eval env ≤ b.eval env
    · refine Or.inr ?_; have := monthsBetween_nonneg hc; simp [hv]; omega
    · refine Or.inl ?_; simp; omega
  · split at hf
    · next x hx _ =>
      have hx := Iv.eq_of_isPoint hx ha
      · simp only [List.mem_flatMap, List.mem_cons, List.not_mem_nil, or_false] at hf
        obtain ⟨t, _, rfl | rfl⟩ := hf
        · by_cases hc : t ≤ b.eval env
          · refine Or.inr ?_; have := monthsBetween_mono (Int.le_refl x) hc; simp [hv, hx]; omega
          · refine Or.inl ?_; simp; omega
        · by_cases hc : t ≤ b.eval env
          · exact Or.inl (by simp; omega)
          · refine Or.inr ?_; have := @monthsBetween_mono x x (b.eval env) (t - 1) (Int.le_refl x) (by omega); simp [hv, hx]; omega
    · next y _ hy =>
      have hy := Iv.eq_of_isPoint hy hb
      · simp only [List.mem_flatMap, List.mem_cons, List.not_mem_nil, or_false] at hf
        obtain ⟨t, _, rfl | rfl⟩ := hf
        · by_cases hc : a.eval env ≤ t
          · refine Or.inr ?_; have := monthsBetween_mono hc (Int.le_refl y); simp [hv, hy]; omega
          · refine Or.inl ?_; simp; omega
        · by_cases hc : a.eval env ≤ t
          · exact Or.inl (by simp; omega)
          · refine Or.inr ?_; have := @monthsBetween_mono (a.eval env) (t + 1) y y (by omega) (Int.le_refl y); simp [hv, hy]; omega
    · simp at hf

theorem Step.fms_sound {env ms box v} (h : Fits env box) (s : Step) (hs : s.holds env v) : All env (s.fms ms box v) := by
  cases s with
  | rule cs d => intro f hf; simp only [Step.fms, List.mem_singleton] at hf; subst hf; exact hs
  | judge bs =>
    intro f hf
    simp only [Step.fms, List.mem_map] at hf
    obtain ⟨b, hb, rfl⟩ := hf
    have := hs b hb
    by_cases hg : b.guard.holds env
    · have := this hg
      refine Or.inr ?_
      split <;> simp_all
    · exact Or.inl (by simpa using hg)
  | min a b =>
    simp only [Step.holds] at hs
    intro f hf; simp only [Step.fms, List.mem_cons, List.not_mem_nil, or_false] at hf
    rcases hf with rfl | rfl | rfl <;> simp [hs] <;> omega
  | max a b =>
    simp only [Step.holds] at hs
    intro f hf; simp only [Step.fms, List.mem_cons, List.not_mem_nil, or_false] at hf
    rcases hf with rfl | rfl | rfl <;> simp [hs] <;> omega
  | round r q a =>
    simp only [Step.holds] at hs
    simp only [Step.fms]
    split
    · intro f hf; simp at hf
    · next hq =>
      have hq' : (0 : Int) < q := by omega
      cases r with
      | down =>
        have := ediv_bounds (a.eval env) q hq'
        intro f hf; simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
        rcases hf with rfl | rfl <;> simp [hs, roundDiv] <;> omega
      | up =>
        have := ediv_bounds (-(a.eval env)) q hq'
        have e : (q : Int) * -(-(a.eval env) / q) = -(q * (-(a.eval env) / q)) := by grind
        intro f hf; simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
        rcases hf with rfl | rfl <;> simp only [Fm.holds_leq, Lin.eval_scale, Lin.eval_var, Lin.eval_shift, hs, roundDiv, e] <;> omega
      | near =>
        have := ediv_bounds (2 * a.eval env + q) (2 * q) (by omega)
        intro f hf; simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
        rcases hf with rfl | rfl <;> simp only [Fm.holds_leq, Lin.eval_scale, Lin.eval_var, Lin.eval_shift, hs, roundDiv] <;> omega
  | mul a b => exact mulFms_sound (a.mem_iv h) (b.mem_iv h) hs
  | plusMonths a b =>
    simp only [Step.holds] at hs
    simp only [Step.fms]
    split
    · next n hn =>
      have e := Iv.eq_of_isPoint hn (b.mem_iv h)
      split
      · next h0 =>
        have := plusMonths_days (a.eval env) h0
        intro f hf; simp only [List.mem_cons, List.not_mem_nil, or_false] at hf
        rcases hf with rfl | rfl <;> simp [hs, e] <;> omega
      · intro f hf; simp at hf
    · intro f hf; simp at hf
  | monthsBetween a b => exact monthsFms_sound (a.mem_iv h) (b.mem_iv h) hs

def Iv.fms (v : Nat) (iv : Iv) : List Fm :=
  (match iv.lo with | some a => [.leq (.const a) (.var v)] | none => []) ++
  (match iv.hi with | some b => [.leq (.var v) (.const b)] | none => [])

theorem Iv.fms_sound {env v iv} (h : Iv.Mem (env v) iv) : All env (iv.fms v) := by
  intro f hf
  simp only [Iv.fms, List.mem_append] at hf
  rcases hf with hf | hf
  · split at hf
    · next a ha => simp at hf; subst hf; simpa using h.1 _ ha
    · simp at hf
  · split at hf
    · next a ha => simp at hf; subst hf; simpa using h.2 _ ha
    · simp at hf

/-- What is known about the values in `uses`: their ranges, and the steps that give them. -/
def knownFms (p : Program) (ms : Nat → List Int) (full : List Iv) : List Nat → List Fm
  | [] => []
  | v :: vs =>
    (lookup full v).fms v ++
    (if p.n ≤ v then (match p.steps[v - p.n]? with | some s => s.fms ms full v | none => []) else []) ++
    knownFms p ms full vs

/-! ## Ranges that the goal itself gives -/

/-- `l ≤ 0` about a single value narrows the range of that value. -/
def narrow (l : Lin) (box : List Iv) : List Iv :=
  match l.ts with
  | [(c, i)] =>
    if 0 < c then box.set i ((lookup box i).meet ⟨none, some ((-l.k) / c)⟩)
    else if c < 0 then box.set i ((lookup box i).meet ⟨some (-((-l.k) / (-c))), none⟩)
    else box
  | _ => box

def narrowFm : Fm → List Iv → List Iv
  | .le l, box => narrow l box
  | .and f g, box => narrowFm g (narrowFm f box)
  | _, box => box

def narrowAll : List Fm → List Iv → List Iv
  | [], box => box
  | f :: fs, box => narrowAll fs (narrowFm f box)

theorem Fits.set {env box i iv} (h : Fits env box) (hm : Iv.Mem (env i) iv) : Fits env (box.set i iv) := by
  intro j
  simp only [lookup, List.getElem?_set]
  split
  · next e =>
    subst e
    split
    · simpa using hm
    · simp only [Option.getD_none]; exact Iv.mem_top _
  · exact h j

theorem narrow_fits {env box} (l : Lin) (h : Fits env box) (hl : l.eval env ≤ 0) : Fits env (narrow l box) := by
  obtain ⟨k, ts⟩ := l
  unfold narrow
  split
  · next c i e =>
    simp only at e
    subst e
    simp only [Lin.eval, Lin.sum_cons, Lin.sum_nil] at hl
    split
    · next hc =>
      refine h.set (Iv.mem_meet (h i) ⟨by simp, ?_⟩)
      intro b hb; simp only [Option.some.injEq] at hb; subst hb
      rw [Int.le_ediv_iff_mul_le hc, Int.mul_comm]; omega
    · split
      · next hc =>
        refine h.set (Iv.mem_meet (h i) ⟨?_, by simp⟩)
        intro a ha; simp only [Option.some.injEq] at ha; subst ha
        have : -env i ≤ (-k) / (-c) := by
          rw [Int.le_ediv_iff_mul_le (by omega), Int.mul_comm, Int.neg_mul_neg]; omega
        omega
      · exact h
  · exact h

theorem narrowFm_fits {env} : ∀ (f : Fm) {box}, Fits env box → f.holds env → Fits env (narrowFm f box)
  | .le l, _, h, hf => narrow_fits l h hf
  | .and f g, _, h, hf => narrowFm_fits g (narrowFm_fits f h hf.1) hf.2
  | .tt, _, h, _ | .ff, _, h, _ | .or _ _, _, h, _ => h

theorem narrowAll_fits {env} : ∀ (fs : List Fm) {box}, Fits env box → (∀ f ∈ fs, f.holds env) → Fits env (narrowAll fs box)
  | [], _, h, _ => h
  | f :: fs, _, h, hf =>
    narrowAll_fits fs (narrowFm_fits f h (hf f List.mem_cons_self)) (fun g hg => hf g (List.mem_cons_of_mem _ hg))

theorem narrow_length (l box) : (narrow l box).length = box.length := by
  unfold narrow
  split
  · split
    · simp
    · split <;> simp
  · rfl
theorem narrowFm_length : ∀ f box, (narrowFm f box).length = box.length
  | .le l, box => narrow_length l box
  | .and f g, box => by simp [narrowFm, narrowFm_length g, narrowFm_length f]
  | .tt, _ | .ff, _ | .or _ _, _ => rfl
theorem narrowAll_length : ∀ fs box, (narrowAll fs box).length = box.length
  | [], _ => rfl
  | f :: fs, box => by simp [narrowAll, narrowAll_length fs, narrowFm_length]

theorem Fits.inBox {env} : ∀ (box : List Iv) (n : Nat), (∀ i, Iv.Mem (env (n + i)) (lookup box i)) → InBox env n box
  | [], _, _ => trivial
  | _ :: vs, n, h => ⟨by simpa [lookup] using h 0, Fits.inBox vs (n + 1) fun i => by
      have := h (i + 1); simpa [lookup, Nat.add_assoc, Nat.add_comm 1 i] using this⟩

/-- The range of every value in a situation that fits the facts and meets the goal. -/
def Program.ranges (p : Program) (box : List Iv) (goal : List Fm) : List Iv := narrowAll goal (p.eval (narrowAll goal box))

theorem Program.ranges_sound (p : Program) (box : List Iv) (goal : List Fm) (hn : box.length = p.n) (env : Env)
    (hbox : InBox env 0 box) (hv : p.Valid env) (hg : ∀ f ∈ goal, f.holds env) : Fits env (p.ranges box goal) := by
  have h0 : Fits env box := fun i => by simpa using InBox.fits box 0 hbox i
  have h1 := narrowAll_fits goal h0 hg
  have h2 : InBox env 0 (narrowAll goal box) := Fits.inBox _ 0 fun i => by simpa using h1 i
  exact narrowAll_fits goal (p.eval_sound _ (by rw [narrowAll_length, hn]) env h2 hv) hg

/-- An accepted certificate that no situation in `box` which respects the law meets all of `goal`. -/
def Program.refutes (p : Program) (box : List Iv) (goal : List Fm) (uses : List Nat) (c : Cert) : Bool :=
  decide (box.length = p.n) && check (pushAll goal (pushAll (knownFms p (p.marks goal) (p.ranges box goal) uses) [])) c

theorem StepsHold.get {env} : ∀ {ss : List Step} {v : Nat} {i : Nat} {s : Step},
    StepsHold env v ss → ss[i]? = some s → s.holds env (v + i)
  | [], _, _, _, _, h => by simp at h
  | _ :: _, _, 0, _, h, hs => by simp at hs; subst hs; exact h.1
  | _ :: _, v, i + 1, _, h, hs => by
    have := StepsHold.get (i := i) h.2 (by simpa using hs)
    simpa [Nat.add_assoc, Nat.add_comm 1 i] using this

/-- **Certificates are proofs.** If `refutes` accepts, then no situation that fits the facts and respects the law
meets the goal: not one that was tried, but any. -/
theorem Program.refute_sound (p : Program) (box : List Iv) (goal : List Fm) (uses : List Nat) (c : Cert)
    (h : p.refutes box goal uses c = true) (env : Env) (hbox : InBox env 0 box) (hv : p.Valid env) :
    ¬ ∀ f ∈ goal, f.holds env := by
  simp only [refutes, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨hn, hc⟩ := h
  intro hg
  have hfit : Fits env (p.ranges box goal) := p.ranges_sound box goal hn env hbox hv hg
  have hk : ∀ us, All env (knownFms p (p.marks goal) (p.ranges box goal) us) := by
    intro us
    induction us with
    | nil => intro f hf; simp [knownFms] at hf
    | cons v vs ih =>
      intro f hf
      simp only [knownFms, List.mem_append] at hf
      rcases hf with (hf | hf) | hf
      · exact Iv.fms_sound (hfit v) f hf
      · split at hf
        · next hle =>
          split at hf
          · next s hs =>
            have := StepsHold.get hv hs
            rw [Nat.add_sub_cancel' hle] at this
            exact s.fms_sound hfit this f hf
          · simp at hf
        · simp at hf
      · exact ih f hf
  exact check_sound c hc (All.pushAll goal (All.pushAll _ (by intro f hf; simp at hf) (hk uses)) hg)

/-! ## The three statements that reports make -/

/-- Worked out from the facts: the value lies in the computed range. -/
theorem Program.range_of_eval (p : Program) (box : List Iv) (i : Nat) (v : Iv) (hn : box.length = p.n)
    (h : lookup (p.eval box) i = v) (env : Env) (hbox : InBox env 0 box) (hv : p.Valid env) : Iv.Mem (env i) v :=
  h ▸ p.eval_sound box hn env hbox hv i

/-- The value is never less than `m`. -/
theorem Program.never_below (p : Program) (box : List Iv) (givens : List Fm) (i : Nat) (m : Int) (uses : List Nat) (c : Cert)
    (h : p.refutes box (givens ++ [.leq (.var i) (.const (m - 1))]) uses c = true) (env : Env) (hbox : InBox env 0 box)
    (hv : p.Valid env) (hg : ∀ f ∈ givens, f.holds env) : m ≤ env i := by
  refine Int.not_lt.mp fun hlt => p.refute_sound _ _ _ _ h env hbox hv fun f hf => ?_
  rcases List.mem_append.mp hf with hf | hf
  · exact hg f hf
  · simp only [List.mem_singleton] at hf; subst hf; simp; omega

/-- The value is never more than `m`. -/
theorem Program.never_above (p : Program) (box : List Iv) (givens : List Fm) (i : Nat) (m : Int) (uses : List Nat) (c : Cert)
    (h : p.refutes box (givens ++ [.leq (.const (m + 1)) (.var i)]) uses c = true) (env : Env) (hbox : InBox env 0 box)
    (hv : p.Valid env) (hg : ∀ f ∈ givens, f.holds env) : env i ≤ m := by
  refine Int.not_lt.mp fun hlt => p.refute_sound _ _ _ _ h env hbox hv fun f hf => ?_
  rcases List.mem_append.mp hf with hf | hf
  · exact hg f hf
  · simp only [List.mem_singleton] at hf; subst hf; simp; omega

/-! ## Situations that were found -/

instance (env : Env) (v : Nat) (b : Bound) : Decidable (b.ok env v) := by unfold Bound.ok; infer_instance

instance Step.decHolds (env : Env) (v : Nat) (s : Step) : Decidable (s.holds env v) := by
  cases s <;> simp only [Step.holds] <;> infer_instance

def stepsHoldB (env : Env) : Nat → List Step → Bool
  | _, [] => true
  | v, s :: ss => decide (s.holds env v) && stepsHoldB env (v + 1) ss

def inBoxB (env : Env) : Nat → List Iv → Bool
  | _, [] => true
  | i, v :: vs => (match v.lo with | some a => decide (a ≤ env i) | none => true) &&
    (match v.hi with | some b => decide (env i ≤ b) | none => true) && inBoxB env (i + 1) vs

/-- The situation fits the facts, respects the law and meets the goal. -/
def Program.meets (p : Program) (box : List Iv) (goal : List Fm) (env : Env) : Bool :=
  inBoxB env 0 box && stepsHoldB env p.n p.steps && goal.all fun f => decide (f.holds env)

theorem stepsHoldB_sound {env} : ∀ {ss : List Step} {v : Nat}, stepsHoldB env v ss = true → StepsHold env v ss
  | [], _, _ => trivial
  | _ :: _, _, h => by
    simp only [stepsHoldB, Bool.and_eq_true, decide_eq_true_eq] at h
    exact ⟨h.1, stepsHoldB_sound h.2⟩

theorem inBoxB_sound {env} : ∀ {box : List Iv} {i : Nat}, inBoxB env i box = true → InBox env i box
  | [], _, _ => trivial
  | v :: _, _, h => by
    simp only [inBoxB, Bool.and_eq_true] at h
    refine ⟨⟨fun a ha => ?_, fun b hb => ?_⟩, inBoxB_sound h.2⟩
    · have := h.1.1; simpa [ha] using this
    · have := h.1.2; simpa [hb] using this

/-- **Counterexamples are real.** What `meets` accepts is a situation under this law. -/
theorem Program.meets_sound (p : Program) (box : List Iv) (goal : List Fm) (env : Env) (h : p.meets box goal env = true) :
    InBox env 0 box ∧ p.Valid env ∧ ∀ f ∈ goal, f.holds env := by
  simp only [meets, Bool.and_eq_true, List.all_eq_true, decide_eq_true_eq] at h
  exact ⟨inBoxB_sound h.1.1, stepsHoldB_sound h.1.2, h.2⟩

end Eagle

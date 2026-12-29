import Eagle.Core.Basic

/-!
# The calendar keeps its order

`monthsBetween` and `plusMonths` are worked out with divisions, but a later end never gives fewer months and a later
start never gives more. So a range of dates gives an exact range of months, which the evaluator uses.
-/

namespace Eagle

/-- The parts of a day number that `civil` works out: the year, which here begins in March, the month and the day. -/
def yoeOf (doe : Int) : Int := (doe - doe / 1460 + doe / 36524 - doe / 146096) / 365

theorem yoe_range (d : Int) (h0 : 0 ≤ d) (h1 : d ≤ 146096) : 0 ≤ yoeOf d ∧ yoeOf d ≤ 399 := by unfold yoeOf; omega

theorem yoe_mono (d e : Int) (h0 : 0 ≤ d) (h : d ≤ e) (h1 : e ≤ 146096) : yoeOf d ≤ yoeOf e := by unfold yoeOf; omega

/-- Within a cycle of 400 years, the day of the year is a day of the year. -/
theorem doy_range (d : Int) (h0 : 0 ≤ d) (h1 : d ≤ 146096) :
    0 ≤ d - (365 * yoeOf d + yoeOf d / 4 - yoeOf d / 100) ∧ d - (365 * yoeOf d + yoeOf d / 4 - yoeOf d / 100) ≤ 365 := by
  have hc : d / 36524 = 0 ∨ d / 36524 = 1 ∨ d / 36524 = 2 ∨ d / 36524 = 3 ∨ d / 36524 = 4 := by omega
  have hy : yoeOf d = (d - d / 1460 + d / 36524 - d / 146096) / 365 := rfl
  generalize yoeOf d = y at *
  have hs : y % 4 = 0 ∨ y % 4 = 1 ∨ y % 4 = 2 ∨ y % 4 = 3 := by omega
  rcases hc with hc | hc | hc | hc | hc <;> rw [hc] at hy
  all_goals
    have he : d / 146096 = 0 ∨ d / 146096 = 1 := by omega
    have hg : y / 100 = d / 36524 ∨ (y / 100 = 3 ∧ d = 146096) := by omega
    rcases hs with hs | hs | hs | hs <;> constructor <;> omega

/-! The parts of a date, counted from the first of March of a year divisible by 400. -/

def eraOf (z : Int) : Int := (z + 719468) / 146097
def doeOf (z : Int) : Int := z + 719468 - eraOf z * 146097
def doyOf (d : Int) : Int := d - (365 * yoeOf d + yoeOf d / 4 - yoeOf d / 100)
def mpOf (d : Int) : Int := (5 * doyOf d + 2) / 153
/-- Months since year 0, from March. -/
def monthIx (z : Int) : Int := 12 * (yoeOf (doeOf z) + eraOf z * 400) + mpOf (doeOf z)
def domOf (z : Int) : Int := doyOf (doeOf z) - (153 * mpOf (doeOf z) + 2) / 5 + 1

theorem doe_range (z : Int) : 0 ≤ doeOf z ∧ doeOf z ≤ 146096 := by unfold doeOf eraOf; omega

theorem mp_range (d : Int) (h0 : 0 ≤ d) (h1 : d ≤ 146096) : 0 ≤ mpOf d ∧ mpOf d ≤ 11 := by
  have := doy_range d h0 h1
  unfold mpOf doyOf; omega

theorem civil_eq (z : Int) : civil z =
    (if (if mpOf (doeOf z) < 10 then mpOf (doeOf z) + 3 else mpOf (doeOf z) - 9) ≤ 2 then yoeOf (doeOf z) + eraOf z * 400 + 1 else yoeOf (doeOf z) + eraOf z * 400,
      (if mpOf (doeOf z) < 10 then mpOf (doeOf z) + 3 else mpOf (doeOf z) - 9), domOf z) := rfl

theorem civil_ix (z : Int) : (civil z).1 * 12 + (civil z).2.1 = monthIx z + 3 := by
  have := mp_range _ (doe_range z).1 (doe_range z).2
  rw [civil_eq]; unfold monthIx
  simp only
  repeat' split
  all_goals omega

theorem doy_mono (d e : Int) (h : d ≤ e) (hy : yoeOf d = yoeOf e) : doyOf d ≤ doyOf e := by
  unfold doyOf; rw [hy]; omega

theorem monthIx_mono {a b : Int} (h : a ≤ b) : monthIx a ≤ monthIx b := by
  have ha := doe_range a; have hb := doe_range b
  have ma := mp_range _ ha.1 ha.2; have mb := mp_range _ hb.1 hb.2
  have ya := yoe_range _ ha.1 ha.2; have yb := yoe_range _ hb.1 hb.2
  have he : eraOf a ≤ eraOf b := by unfold eraOf; omega
  unfold monthIx
  by_cases hc : eraOf a = eraOf b
  · have hd : doeOf a ≤ doeOf b := by unfold doeOf; rw [hc]; omega
    have hy := yoe_mono _ _ ha.1 hd hb.2
    by_cases hy' : yoeOf (doeOf a) = yoeOf (doeOf b)
    · have := doy_mono _ _ hd hy'
      have : mpOf (doeOf a) ≤ mpOf (doeOf b) := by unfold mpOf; omega
      omega
    · omega
  · omega

/-- In the same month, a later day has a later day of the month. -/
theorem dom_mono {a b : Int} (h : a ≤ b) (hm : monthIx a = monthIx b) : domOf a ≤ domOf b := by
  have ha := doe_range a; have hb := doe_range b
  have ma := mp_range _ ha.1 ha.2; have mb := mp_range _ hb.1 hb.2
  have ya := yoe_range _ ha.1 ha.2; have yb := yoe_range _ hb.1 hb.2
  unfold monthIx at hm
  have he : eraOf a = eraOf b := by omega
  have hy : yoeOf (doeOf a) = yoeOf (doeOf b) := by omega
  have hp : mpOf (doeOf a) = mpOf (doeOf b) := by omega
  have hd : doeOf a ≤ doeOf b := by unfold doeOf; rw [he]; omega
  have := doy_mono _ _ hd hy
  unfold domOf; rw [hp]; omega

theorem dom_pos (z : Int) : 1 ≤ domOf z := by
  have := doe_range z
  have := doy_range _ this.1 this.2
  unfold domOf mpOf doyOf at *; omega

/-! ## Moving by months -/

/-- The day `d` of the month `t` (January of year 0 is month 0), or the last day of that month. -/
def dayIn (t d : Int) : Int := dayNumber (t / 12) (t % 12 + 1) (min d (daysInMonth (t / 12) (t % 12 + 1)))

theorem plusMonths_eq (z m : Int) : plusMonths z m = dayIn (monthIx z + 2 + m) (domOf z) := by
  have h := civil_ix z
  have hd : (civil z).2.2 = domOf z := by rw [civil_eq]
  unfold plusMonths dayIn
  generalize hc : civil z = c at *
  obtain ⟨y, mo, d⟩ := c
  simp only at h hd ⊢
  subst hd
  have : y * 12 + (mo - 1) + m = monthIx z + 2 + m := by omega
  rw [this]

theorem dayNumber_add (y m d e : Int) : dayNumber y m (d + e) = dayNumber y m d + e := by unfold dayNumber; simp only; omega

theorem dayIn_mono_day (t : Int) {d e : Int} (h : d ≤ e) : dayIn t d ≤ dayIn t e := by
  unfold dayIn
  generalize daysInMonth _ _ = k
  have h1 := dayNumber_add (t / 12) (t % 12 + 1) 0 (min d k)
  have h2 := dayNumber_add (t / 12) (t % 12 + 1) 0 (min e k)
  rw [Int.zero_add] at h1 h2
  rw [h1, h2]; omega

/-- The first day of the month `t`. -/
def firstOf (t : Int) : Int := dayNumber (t / 12) (t % 12 + 1) 1

theorem dim_pos (y m : Int) : 28 ≤ daysInMonth y m := by unfold daysInMonth; repeat' split <;> omega

theorem first_next (t : Int) : firstOf (t + 1) = firstOf t + daysInMonth (t / 12) (t % 12 + 1) := by
  have h : t % 12 = 0 ∨ t % 12 = 1 ∨ t % 12 = 2 ∨ t % 12 = 3 ∨ t % 12 = 4 ∨ t % 12 = 5 ∨ t % 12 = 6 ∨ t % 12 = 7 ∨ t % 12 = 8 ∨ t % 12 = 9 ∨ t % 12 = 10 ∨ t % 12 = 11 := by omega
  have hy : (t + 1) / 12 = if t % 12 = 11 then t / 12 + 1 else t / 12 := by split <;> omega
  have hm : (t + 1) % 12 = if t % 12 = 11 then 0 else t % 12 + 1 := by split <;> omega
  unfold firstOf
  rw [hy, hm]
  generalize t / 12 = y
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h <;> rw [h] <;> simp [dayNumber, daysInMonth] <;> (try split) <;> omega

theorem dayIn_eq (t d : Int) : dayIn t d = firstOf t + min d (daysInMonth (t / 12) (t % 12 + 1)) - 1 := by
  unfold dayIn firstOf
  generalize daysInMonth _ _ = k
  have h1 := dayNumber_add (t / 12) (t % 12 + 1) 0 (min d k)
  have h2 := dayNumber_add (t / 12) (t % 12 + 1) 0 1
  rw [Int.zero_add] at h1 h2
  rw [h1, h2]; omega

theorem firstOf_step (t : Int) (n : Nat) : firstOf t ≤ firstOf (t + n) := by
  induction n with
  | zero => simp
  | succ n ih =>
    have := first_next (t + n)
    have := dim_pos ((t + n) / 12) ((t + n) % 12 + 1)
    have e : t + ((n + 1 : Nat) : Int) = t + n + 1 := by omega
    rw [e]; omega

/-- Any day of a month comes before any day of a later month. -/
theorem dayIn_lt {t u d e : Int} (h : t < u) (he : 1 ≤ e) : dayIn t d < dayIn u e := by
  rw [dayIn_eq, dayIn_eq]
  have h1 := first_next t
  have h2 := firstOf_step (t + 1) (u - (t + 1)).toNat
  have h3 : t + 1 + ((u - (t + 1)).toNat : Int) = u := by omega
  rw [h3] at h2
  have := dim_pos (u / 12) (u % 12 + 1)
  omega

theorem plusMonths_mono {a b m n : Int} (h : a ≤ b) (hm : m ≤ n) : plusMonths a m ≤ plusMonths b n := by
  rw [plusMonths_eq, plusMonths_eq]
  have hx := monthIx_mono h
  by_cases he : monthIx a + 2 + m = monthIx b + 2 + n
  · rw [he]; exact dayIn_mono_day _ (dom_mono h (by omega))
  · exact Int.le_of_lt (dayIn_lt (by omega) (dom_pos b))

theorem monthsBetween_eq (a b : Int) :
    monthsBetween a b = if plusMonths a (monthIx b - monthIx a) ≤ b then monthIx b - monthIx a else monthIx b - monthIx a - 1 := by
  have h1 := civil_ix a; have h2 := civil_ix b
  unfold monthsBetween
  generalize civil a = x at *; generalize civil b = y at *
  obtain ⟨ya, ma, _⟩ := x; obtain ⟨yb, mb, _⟩ := y
  simp only at h1 h2 ⊢
  have : yb * 12 + mb - (ya * 12 + ma) = monthIx b - monthIx a := by omega
  rw [this]

/-- **A longer time never counts as fewer months.** -/
theorem monthsBetween_mono {a a' b b' : Int} (ha : a' ≤ a) (hb : b ≤ b') : monthsBetween a b ≤ monthsBetween a' b' := by
  have ia := monthIx_mono ha; have ib := monthIx_mono hb
  rw [monthsBetween_eq, monthsBetween_eq]
  by_cases he : monthIx b - monthIx a = monthIx b' - monthIx a'
  · rw [he]
    have := @plusMonths_mono a' a (monthIx b' - monthIx a') _ ha (Int.le_refl _)
    split <;> split <;> omega
  · split <;> split <;> omega

theorem firstOf_ix (z : Int) : firstOf (monthIx z + 2) + domOf z - 1 = z := by
  have hz := doe_range z
  have hm := mp_range _ hz.1 hz.2
  have hy := yoe_range _ hz.1 hz.2
  have hd : doeOf z = z + 719468 - eraOf z * 146097 := rfl
  have hv : doyOf (doeOf z) = doeOf z - (365 * yoeOf (doeOf z) + yoeOf (doeOf z) / 4 - yoeOf (doeOf z) / 100) := rfl
  unfold firstOf monthIx domOf
  rw [hv]
  generalize mpOf (doeOf z) = p at *
  generalize yoeOf (doeOf z) = y at *
  generalize doeOf z = d at *
  generalize eraOf z = e at *
  have h : p = 0 ∨ p = 1 ∨ p = 2 ∨ p = 3 ∨ p = 4 ∨ p = 5 ∨ p = 6 ∨ p = 7 ∨ p = 8 ∨ p = 9 ∨ p = 10 ∨ p = 11 := by omega
  have q1 : (12 * (y + e * 400) + p + 2) / 12 = if p ≤ 9 then y + e * 400 else y + e * 400 + 1 := by split <;> omega
  have q2 : (12 * (y + e * 400) + p + 2) % 12 = if p ≤ 9 then p + 2 else p - 10 := by split <;> omega
  have q3 : (y + e * 400) / 400 = e := by omega
  rw [q1, q2]
  unfold dayNumber
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h <;> subst h <;> simp [q3] <;> omega

theorem monthsBetween_nonneg {a b : Int} (h : a ≤ b) : 0 ≤ monthsBetween a b := by
  refine Int.le_trans ?_ (monthsBetween_mono (Int.le_refl a) h)
  rw [monthsBetween_eq, Int.sub_self, plusMonths_eq, dayIn_eq, Int.add_zero]
  have := firstOf_ix a
  split <;> omega

/-! ## How many days some months are -/

theorem dim_le (y m : Int) : daysInMonth y m ≤ 31 := by unfold daysInMonth; repeat' split <;> omega

theorem dom_le (z : Int) : domOf z ≤ 31 := by
  have := doe_range z
  have := doy_range _ this.1 this.2
  unfold domOf mpOf doyOf at *; omega

theorem first_year (t : Int) : firstOf t + 365 ≤ firstOf (t + 12) ∧ firstOf (t + 12) ≤ firstOf t + 366 := by
  have h : t % 12 = 0 ∨ t % 12 = 1 ∨ t % 12 = 2 ∨ t % 12 = 3 ∨ t % 12 = 4 ∨ t % 12 = 5 ∨ t % 12 = 6 ∨ t % 12 = 7 ∨ t % 12 = 8 ∨ t % 12 = 9 ∨ t % 12 = 10 ∨ t % 12 = 11 := by omega
  have hy : (t + 12) / 12 = t / 12 + 1 := by omega
  have hm : (t + 12) % 12 = t % 12 := by omega
  unfold firstOf
  rw [hy, hm]
  generalize t / 12 = y
  rcases h with h | h | h | h | h | h | h | h | h | h | h | h <;> rw [h] <;> simp [dayNumber] <;> omega

theorem first_months (t : Int) (n : Nat) : firstOf t + 28 * n ≤ firstOf (t + n) ∧ firstOf (t + n) ≤ firstOf t + 31 * n := by
  induction n with
  | zero => simp
  | succ n ih =>
    have := first_next (t + n)
    have := dim_pos ((t + n) / 12) ((t + n) % 12 + 1)
    have := dim_le ((t + n) / 12) ((t + n) % 12 + 1)
    have e : t + ((n + 1 : Nat) : Int) = t + n + 1 := by omega
    rw [e]; omega

theorem first_years (t : Int) (k : Nat) : firstOf t + 365 * k ≤ firstOf (t + 12 * k) ∧ firstOf (t + 12 * k) ≤ firstOf t + 366 * k := by
  induction k with
  | zero => simp
  | succ k ih =>
    have := first_year (t + 12 * k)
    have e : t + 12 * ((k + 1 : Nat) : Int) = t + 12 * k + 12 := by omega
    rw [e]; omega

/-- The fewest and the most days that `m` months can be. A day that the last month does not have moves back, by three days at most. -/
def fewest (m : Int) : Int := 365 * (m / 12) + 28 * (m % 12) - 3
def most (m : Int) : Int := 366 * (m / 12) + 31 * (m % 12)

theorem plusMonths_days (z : Int) {m : Int} (h : 0 ≤ m) : z + fewest m ≤ plusMonths z m ∧ plusMonths z m ≤ z + most m := by
  have hz := firstOf_ix z
  have h1 := first_years (monthIx z + 2) (m / 12).toNat
  have h2 := first_months (monthIx z + 2 + 12 * ((m / 12).toNat : Int)) (m % 12).toNat
  have e : monthIx z + 2 + 12 * ((m / 12).toNat : Int) + ((m % 12).toNat : Int) = monthIx z + 2 + m := by omega
  have e1 : ((m / 12).toNat : Int) = m / 12 := by omega
  have e2 : ((m % 12).toNat : Int) = m % 12 := by omega
  rw [e, e1, e2] at h2
  rw [e1] at h1
  rw [plusMonths_eq, dayIn_eq]
  have := dim_pos ((monthIx z + 2 + m) / 12) ((monthIx z + 2 + m) % 12 + 1)
  have := dom_le z
  unfold fewest most; omega

end Eagle

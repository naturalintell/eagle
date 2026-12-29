import Eagle.Core.Layers

/-!
# Totals over a list

"The total of the wages of all employees" is a sum over a list, and how long the list is belongs to the facts. The program has the
rules for one member once for each member that is listed, and one step that adds up. If the list may go on, the step adds one more
value, `rest`, for all who are not listed. `open_covers` says that this misses nothing: whatever the others are, as long as none of
them counts for less than nothing, there is a value of `rest` with the same total. So what is proved with `rest` holds for every list,
however long.
-/

namespace Eagle.Lists

def sumOf (env : Env) : List Nat → Int
  | [] => 0
  | i :: is => env i + sumOf env is

/-- The members that are listed, and the rest if there may be one. -/
def lin (is : List Nat) (rest : Option Nat) : Lin :=
  is.foldr (fun i l => (Lin.var i).add l) (match rest with | some r => .var r | none => .const 0)

def total (is : List Nat) (rest : Option Nat) : Step := .rule [⟨.tt, some (lin is rest), []⟩] none

theorem eval_lin (env : Env) (is : List Nat) (rest : Option Nat) :
    (lin is rest).eval env = sumOf env is + (match rest with | some r => env r | none => 0) := by
  induction is with
  | nil => cases rest <;> simp [lin, sumOf]
  | cons i is ih => simp only [lin, List.foldr_cons, Lin.eval_add, Lin.eval_var, sumOf] at ih ⊢; omega

/-- **The step is the sum.** -/
theorem exact (env : Env) (is : List Nat) (rest : Option Nat) (v : Nat) :
    (total is rest).holds env v ↔ env v = sumOf env is + (match rest with | some r => env r | none => 0) := by
  rw [← eval_lin]
  simp only [total, Step.holds, ruleFm]
  rw [Layers.live_plain env 0 _ (by simp)]
  simp

theorem sumOf_append (env : Env) (is js : List Nat) : sumOf env (is ++ js) = sumOf env is + sumOf env js := by
  induction is with
  | nil => simp [sumOf]
  | cons i is ih => simp only [List.cons_append, sumOf, ih]; omega

theorem sumOf_congr {env env' : Env} : ∀ (is : List Nat), (∀ i ∈ is, env i = env' i) → sumOf env is = sumOf env' is
  | [], _ => rfl
  | i :: is, h => by simp only [sumOf, h i (by simp), sumOf_congr is fun j hj => h j (by simp [hj])]

theorem sumOf_nonneg {env : Env} : ∀ (is : List Nat), (∀ i ∈ is, 0 ≤ env i) → 0 ≤ sumOf env is
  | [], _ => by simp [sumOf]
  | i :: is, h => by
    have := h i (by simp)
    have := sumOf_nonneg is fun j hj => h j (by simp [hj])
    simp only [sumOf]; omega

/-- **An open list misses nobody.** Take any situation in which the total is over the members listed and any others, none of whom
counts for less than nothing. With all of the others put into `rest`, it is a situation of the open list, with the same total. -/
theorem open_covers {env : Env} {listed others : List Nat} {v rest : Nat} (h : (total (listed ++ others) none).holds env v)
    (pos : ∀ i ∈ others, 0 ≤ env i) (fresh : rest ∉ listed) (hv : v ≠ rest) :
    ∃ x, 0 ≤ x ∧ (total listed (some rest)).holds (fun i => if i = rest then x else env i) v := by
  refine ⟨sumOf env others, sumOf_nonneg others pos, ?_⟩
  rw [exact] at h ⊢
  have : sumOf (fun i => if i = rest then sumOf env others else env i) listed = sumOf env listed :=
    sumOf_congr listed fun i hi => by have : i ≠ rest := fun e => fresh (e ▸ hi); simp [this]
  rw [this]
  simp only [hv, ite_false, ite_true, h, sumOf_append]
  omega

end Eagle.Lists

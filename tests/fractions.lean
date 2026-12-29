import Eagle.Solve.Frac

/-! The quick fractions of the search against Lean's own `Rat`, with numbers around the places where 64 bits end.
`lake env lean --run tests/fractions.lean [pairs]`; `tests/engine_test.py` runs it. -/

open Eagle.Solve

def next (s : Nat) : Nat := (s * 6364136223846793005 + 1442695040888963407) % 18446744073709551616

def pick (s : Nat) : Rat × Nat :=
  let a := next s; let b := next a; let c := next b
  let bits := [2, 8, 20, 31, 33, 45, 61, 62, 63, 70][(a / 65536) % 10]!
  let below := [0, 0, 0, 0, 1, 3, 10, 31, 40, 62][(b / 65536) % 10]!
  let n : Int := ((b / 7) * c) % 2 ^ bits
  let n := if (a / 131072) % 4 = 0 then 2 ^ bits - (n % 3) else n
  (mkRat (if (c / 65536) % 2 = 0 then n else -n) (1 + (c / 3) % 2 ^ below), c)

/-- Small numbers are kept in lowest terms and in 64 bits, all others as a `Rat`. -/
def shape : Frac → Bool
  | .s n d => 0 < d && n.toInt.natAbs < 2 ^ 62 && d.toInt < 2 ^ 62 && Nat.gcd n.toInt.natAbs d.toInt.toNat == 1
  | .b r => r.num.natAbs ≥ 2 ^ 62 || r.den ≥ 2 ^ 62

def right (a b : Rat) : Bool :=
  let x := Frac.ofRat a; let y := Frac.ofRat b
  let ok (n : Frac) (r : Rat) := shape n && n.toRat == r
  ok x a && ok (x.add y) (a + b) && ok (x.mul y) (a * b) && ok x.neg (-a) && (a == 0 || ok x.inv a⁻¹) && (x.lt y == decide (a < b)) &&
    x.floor == a.floor && x.isZero == (a == 0) && x.isNeg == decide (a < 0) && x.den1 == (a.den == 1) && (x.den1 == false || x.top == a.num) &&
    ok (Frac.ofInt a.num) a.num && ok (x.add x.neg) 0 && !(x.lt x)

def main (args : List String) : IO Unit := do
  let pairs := (args.head?.bind String.toNat?).getD 60000
  let mut s := 1; let mut wrong := 0; let mut big := 0
  for _ in [0:pairs] do
    let (a, s1) := pick s; let (b, s2) := pick s1; s := s2
    if ((Frac.ofRat a).mul (Frac.ofRat b)) matches .b _ then big := big + 1
    if !right a b then wrong := wrong + 1; if wrong < 5 then IO.println s!"{a} and {b}"
  IO.println s!"{pairs} pairs, {wrong} wrong, {big} products too big for 64 bits"

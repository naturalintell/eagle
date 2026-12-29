/-!
# Fractions that are quick when they are small

The search spends nearly all its time adding and multiplying fractions. Lean keeps a whole number in one word only up to 32 bits, and cents times
minutes are more than that. So a fraction is kept here in two machine words while it fits, and as a `Rat` when it does not. The result
is always exact, and it is the same as with `Rat`. Nothing here is trusted: what the search finds is checked with ordinary whole numbers.
-/

namespace Eagle.Solve

/-- `s n d` is `n / d` in lowest terms, with `0 < d` and both below 2^62; everything else is `b`. -/
inductive Frac where
  | s (n d : Int64)
  | b (r : Rat)
deriving Inhabited

namespace Frac

@[inline] def size (a : Int64) : UInt64 := if a < 0 then (0 - a).toUInt64 else a.toUInt64

/-- Whether the product fits, for factors below 2^62. -/
@[inline] def fits (a b : Int64) : Bool :=
  (size a < 0x80000000 && size b < 0x80000000) || a == 0 || (a * b) / a == b

@[inline] def small (a : Int64) : Bool := size a < 0x4000000000000000

partial def gcd (a b : UInt64) : UInt64 := if b == 0 then a else gcd b (a % b)

def toRat : Frac → Rat
  | .s n d => if d == 1 then (n.toInt : Rat) else mkRat n.toInt d.toInt.toNat
  | .b r => r

def ofRat (r : Rat) : Frac :=
  if r.num.natAbs < 0x4000000000000000 && r.den < 0x4000000000000000 then .s r.num.toInt64 (Int64.ofNat r.den) else .b r

@[inline] def ofInt (a : Int) : Frac := if a.natAbs < 0x4000000000000000 then .s a.toInt64 1 else .b a

def den1 : Frac → Bool
  | .s _ d => d == 1
  | .b r => r.den == 1

/-- `n / d` in lowest terms, for `0 < d` and `n` of one word. -/
@[inline] def lowest (n d : Int64) : Frac :=
  if n == 0 then .s 0 1 else
  let g := (gcd d.toUInt64 (size n)).toInt64
  let n := n / g
  if small n then .s n (d / g) else ofRat (mkRat n.toInt (d / g).toInt.toNat)

def addR (a b : Frac) : Frac := ofRat (a.toRat + b.toRat)
def mulR (a b : Frac) : Frac := ofRat (a.toRat * b.toRat)

def add : Frac → Frac → Frac
  | .s n d, .s m e =>
    if d == e then
      let k := n + m
      if d == 1 then (if small k then .s k 1 else addR (.s n d) (.s m e)) else lowest k d
    else if fits n e && fits m d && fits d e && small (n * e) && small (m * d) && small (d * e) then lowest (n * e + m * d) (d * e)
    else addR (.s n d) (.s m e)
  | x, y => addR x y

def mul : Frac → Frac → Frac
  | .s n d, .s m e =>
    if fits n m && fits d e && small (n * m) && small (d * e) then
      if d == 1 && e == 1 then .s (n * m) 1 else lowest (n * m) (d * e)
    else mulR (.s n d) (.s m e)
  | x, y => mulR x y

def neg : Frac → Frac
  | .s n d => .s (0 - n) d
  | .b r => ofRat (-r)

def inv : Frac → Frac
  | .s n d => if n < 0 then .s (0 - d) (0 - n) else if n == 0 then .s 0 1 else .s d n
  | .b r => ofRat r⁻¹

def isZero : Frac → Bool
  | .s n _ => n == 0
  | .b r => r.num == 0

def isNeg : Frac → Bool
  | .s n _ => n < 0
  | .b r => r.num < 0

def lt : Frac → Frac → Bool
  | .s n d, .s m e => if d == e then n < m else if fits n e && fits m d then n * e < m * d else decide ((Frac.s n d).toRat < (Frac.s m e).toRat)
  | x, y => decide (x.toRat < y.toRat)

def floor : Frac → Int
  | .s n d => n.toInt / d.toInt
  | .b r => r.floor

/-- The value above the line. -/
def top : Frac → Int
  | .s n _ => n.toInt
  | .b r => r.num

end Frac

end Eagle.Solve

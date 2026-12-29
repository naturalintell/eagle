/-! # SHA-256, to seal reports -/

namespace Eagle.Query.Sha

def k : Array UInt32 := #[
  0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
  0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
  0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
  0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
  0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
  0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
  0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
  0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2]

def rotr (x : UInt32) (n : UInt32) : UInt32 := (x >>> n) ||| (x <<< (32 - n))

def hash (data : ByteArray) : String := Id.run do
  let len := data.size
  let mut d := data.push 0x80
  while d.size % 64 ≠ 56 do d := d.push 0
  let bits := len * 8
  for i in List.range 8 do d := d.push (UInt8.ofNat (bits / 256 ^ (7 - i) % 256))
  let mut h : Array UInt32 := #[0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]
  for b in List.range (d.size / 64) do
    let mut w : Array UInt32 := Array.emptyWithCapacity 64
    for i in List.range 16 do
      let j := b * 64 + i * 4
      w := w.push ((d.get! j).toUInt32 <<< 24 ||| (d.get! (j + 1)).toUInt32 <<< 16 ||| (d.get! (j + 2)).toUInt32 <<< 8 ||| (d.get! (j + 3)).toUInt32)
    for i in [16:64] do
      let x := w[i - 15]!; let y := w[i - 2]!
      let s0 := rotr x 7 ^^^ rotr x 18 ^^^ (x >>> 3)
      let s1 := rotr y 17 ^^^ rotr y 19 ^^^ (y >>> 10)
      w := w.push (w[i - 16]! + s0 + w[i - 7]! + s1)
    let mut v := h
    for i in List.range 64 do
      let e := v[4]!; let a := v[0]!
      let s1 := rotr e 6 ^^^ rotr e 11 ^^^ rotr e 25
      let ch := (e &&& v[5]!) ^^^ ((~~~ e) &&& v[6]!)
      let t1 := v[7]! + s1 + ch + k[i]! + w[i]!
      let s0 := rotr a 2 ^^^ rotr a 13 ^^^ rotr a 22
      let mj := (a &&& v[1]!) ^^^ (a &&& v[2]!) ^^^ (v[1]! &&& v[2]!)
      v := #[t1 + s0 + mj, a, v[1]!, v[2]!, v[3]! + t1, e, v[5]!, v[6]!]
    h := (h.zip v).map fun (x, y) => x + y
  let hex := fun (n : Nat) => "0123456789abcdef".toList.getD n '0'
  return String.ofList (h.toList.flatMap fun x => (List.range 8).map fun i => hex (x.toNat / 16 ^ (7 - i) % 16))

def ofString (s : String) : String := hash s.toUTF8

end Eagle.Query.Sha

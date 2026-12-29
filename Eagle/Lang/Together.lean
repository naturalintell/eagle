import Eagle.Lang.Elab

/-!
# Laws that do not know each other, read together

A person can ask about federal and state law at once. The two files were written apart, so they may use the same name for
different things. What is the same fact in both (the same name, the same words, the same kind) is one fact. Any other name
that is taken is written with its law in front in the later one: `warn.notice_days`.
-/

namespace Eagle.Lang

/-- Everything that a law builds on, itself included. `ls` are the laws before it. -/
def Law.reach (ls : List Law) (l : Law) : List String :=
  -- each law comes after those that it uses
  ls.foldr (fun m acc => if acc.contains m.id then acc ++ m.uses else acc) (l.id :: l.uses)

/-- A name that is taken: by which law, how that law writes it, how it is written now, and what it is. -/
structure Taken where
  law : String
  old : String
  new : String
  item : Item

def sameFact : Item → Item → Bool
  | .fact h t o _, .fact h' t' o' _ => h == h' && t == t' && o == o'
  | _, _ => false

/-- The same laws, with names that do not collide. A law that builds on another one still may not use its names again. -/
def together (ls : List Law) : List Law :=
  if ls.length < 2 then ls else go [] [] ls
where
  go (done : List Law) (names : List Taken) : List Law → List Law
    | [] => done
    | l :: ls =>
      let mine := l.reach done
      let new := l.items.filterMap fun it => it.head?.map fun h =>
        let clash := names.any fun t => t.new == h.name && !mine.contains t.law && !sameFact t.item it
        ({ law := l.id, old := h.name, new := if clash then s!"{l.id}.{h.name}" else h.name, item := it } : Taken)
      let f := fun x => match new.find? (·.old == x) with
        | some t => t.new
        | none => match names.find? fun t => mine.contains t.law && t.old == x with
          | some t => t.new
          | none => x
      go (done ++ [{ l with items := l.items.map (·.renamed f) }]) (names ++ new) ls

end Eagle.Lang

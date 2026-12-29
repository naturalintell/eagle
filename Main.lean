import Eagle
open Eagle.Query Lean

def usage : String := "eagle: law that can be checked

  eagle find WORDS|CITATION [--in PLACE]    find laws and sections in all of US law
  eagle read LAW [--prose | --code | --text | --links]
                                             what a law needs and concludes, its program, its official words, or what
                                             it cites and what cites it. LAW is a name or a citation, such as
                                             '29 USC 2102', '29 CFR 825.110' or 'Cal. Lab. Code 203'
  eagle ask LAW [name=value ...] [want ...] [--full]
                                             work out an answer from facts;
                                             --guess name=value for a fact that nobody stated
                                             --forum 'Ninth Circuit', --as-of 2019-01-01: which past cases bind
                                             --quick for a first range without proofs
  eagle rule LAW NAME=FORMULA ... --claim 'NAME >= conclusion' [--when condition] [--fact name=value] [--most formula]
                                           test a rule of your own in every case: a proof, or a case that breaks it
  eagle path LAW PLAN.json [want ...]      follow a dated plan: {\"facts\": {...}, \"plan\": [...]}
  eagle path LAW FILE.csv on=date add.FACT=column [set.FACT=column ...] [what=column]
                                             the same with the lines of a table as events
  eagle table LAW FILE.csv [fact=formula ...] [want ...] [--group FORMULA] [--also name=formula] [--name COLUMN] [--keep CONDITION] [--chain COLUMN] [--more NAME=FILE.csv] [--all]
                                             a case for every line of a table, or for every group of lines
  eagle check LAW|FILE [--against LAW|FILE]
                                             test the logic of a law, or compare two versions
  eagle compile FILE [--prose | --code]    turn code into prose and prose into code
  eagle report LAW [name=value ...] [want ...] [--question TEXT] [--to FOLDER]
                                             write a report with its proof
  eagle verify REPORT.json                 work a report out again and check it
  eagle export FOLDER                      every law as data, for programs that do not run Lean
  eagle mcp                                serve agents over standard input and output
  eagle lines                              the same for programs: a JSON request on each line, a JSON result on each line

Add --json to any of them for data in place of text.
"

structure Args where
  flags : List String := []
  opts : List (String × String) := []
  pairs : List (String × Json) := []
  words : List String := []

partial def readArgs (withValue : List String) : List String → Args → Args
  | [], a => { a with words := a.words.reverse, pairs := a.pairs.reverse }
  | x :: r, a =>
    if withValue.contains x then match r with
      | v :: r => readArgs withValue r { a with opts := (x, v) :: a.opts }
      | [] => a
    else if x.startsWith "--" then readArgs withValue r { a with flags := x :: a.flags }
    else match x.splitOn "=" with
      | k :: v :: vs => if k.all (fun c => c.isAlphanum || c == '_' || c == '.' || c == '[' || c == ']') then readArgs withValue r { a with pairs := (k, Json.str (String.intercalate "=" (v :: vs))) :: a.pairs }
        else readArgs withValue r { a with words := x :: a.words }
      | _ => readArgs withValue r { a with words := x :: a.words }

/-- One request on each line, `{"tool": "ask", "args": {...}}`, and one result on each line. -/
partial def serveLines (old : Option Lib := none) : IO Unit := do
  let mut lib := old
  let line ← (← IO.getStdin).getLine
  if line.isEmpty then return
  if line.trimAscii.toString != "" then
    let r ← match Json.parse line with
      | .error e => pure (Json.mkObj [("error", Json.str e)])
      | .ok m =>
        let args := match m.getObjValD "args" with | .obj a => Json.obj a | _ => Json.mkObj []
        let tool := match m.getObjVal? "tool" with | .ok (.str t) => t | _ => ""
        let args ← if tool == "report" && args.getObjValD "date" == Json.null then do pure (args.setObjVal! "date" (Json.str (← today))) else pure args
        let now ← Lib.load lib
        lib := some now
        match ← (callAll now tool args).run.catchExceptions fun e => pure (.error (Json.mkObj [("error", Json.str e.toString)])) with
        | .ok r => pure r
        | .error r => pure r
    let out ← IO.getStdout
    out.putStr (r.compress ++ "\n"); out.flush
  serveLines lib

/-- A name of a law, or a file with one. -/
def subject (x : String) : IO (List (String × Json)) := do
  if x.endsWith ".law" || x.endsWith ".txt" || x.endsWith ".md" then return [("text", Json.str (← IO.FS.readFile x))]
  else return [("law", Json.str x)]

def main (args : List String) : IO UInt32 := do
  match args with
  | ["mcp"] => serve; return 0
  | ["lines"] => serveLines; return 0
  | [] | ["help"] | ["--help"] | ["-h"] => IO.print usage; return 0
  | ["export", dir] =>
    -- one file for each law, and a list of them
    let lib ← loadLib
    IO.FS.createDirAll dir
    let mut cards : List Json := []
    if lib.files.isEmpty then throw (IO.userError lib.nothing)
    for t in lib.broken do throw (IO.userError t.say)
    for d in lib.files.filterMap (·.doc.get.toOption) do
      match (gather lib.get [d.law.id]).bind fun ds => (compileDocs ds).mapError (·.say) with
      | .ok s =>
        IO.FS.writeFile (System.FilePath.mk dir / s!"{d.law.id}.json") ((lawData s).compress ++ "\n")
        cards := cards ++ [lawCard d.card]
      | .error e => throw (IO.userError e)
    IO.FS.writeFile (System.FilePath.mk dir / "laws.json") ((Json.arr cards.toArray).compress ++ "\n")
    return 0
  | cmd :: rest =>
    let a := readArgs ["--in", "--against", "--question", "--to", "--guess", "--forum", "--as-of", "--group", "--also", "--name", "--keep", "--chain", "--more", "--when", "--claim", "--most", "--fact"] rest {}
    -- the same fact twice: which of the two was meant?
    for (k, _) in a.pairs do
      if (a.pairs.filter (·.1 == k)).length > 1 then IO.eprintln s!"error: {k} is given twice"; return 1
    let lib ← loadLib
    let want := fun (l : List String) => ("want", Json.arr (l.map Json.str).toArray)
    let first := a.words.headD ""
    let guesses := ("guesses", Json.mkObj (a.opts.filterMap fun (k, v) => if k != "--guess" then none else match v.splitOn "=" with
      | x :: y :: r => some (x, Json.str (String.intercalate "=" (y :: r)))
      | _ => some (v, Json.str "yes")))
    if let some x := a.flags.find? fun x => !["--prose", "--code", "--proofs", "--quick", "--all", "--json", "--full", "--text", "--links"].contains x then
      IO.eprintln s!"error: there is no option {x}; try `eagle help`"; return 1
    let form := if a.flags.contains "--prose" then "prose" else if a.flags.contains "--code" then "code" else if a.flags.contains "--text" then "text" else if a.flags.contains "--links" then "links" else ""
    let (tool, j) ← (match cmd with
      | "laws" | "find" => pure ("laws", [("search", Json.str (String.intercalate " " a.words)), ("place", Json.str ((a.opts.lookup "--in").getD ""))])
      | "read" => pure ("laws", [("law", Json.str first), ("form", Json.str form)])
      | "ask" => do pure ("ask", (← subject first) ++ [("facts", Json.mkObj a.pairs), guesses, want (a.words.drop 1), ("proofs", Json.bool (a.flags.contains "--proofs")), ("quick", Json.bool (a.flags.contains "--quick"))])
      | "table" => do
        let all := fun (k : String) => (a.opts.filter (·.1 == k)).reverse.map (·.2)
        pure ("table", (← subject first) ++ [("rows", Json.str (← IO.FS.readFile (a.words.getD 1 ""))), ("columns", Json.mkObj a.pairs), want (a.words.drop 2),
          ("group", Json.arr ((all "--group").map Json.str).toArray), ("name", Json.arr ((all "--name").map Json.str).toArray), ("chain", Json.arr ((all "--chain").map Json.str).toArray), ("keep", Json.str ((a.opts.lookup "--keep").getD "")),
          ("more", Json.mkObj ((all "--more").map fun t => match t.splitOn "=" with | k :: r => (k, Json.str (String.intercalate "=" r)) | [] => (t, Json.str t))),
          ("also", Json.mkObj ((all "--also").map fun t => match t.splitOn "=" with | k :: r => (k, Json.str (String.intercalate "=" r)) | [] => (t, Json.str t))), ("all", Json.bool (a.flags.contains "--all"))])
      | "rule" => do
        let all := fun (k : String) => (a.opts.filter (·.1 == k)).reverse.map (·.2)
        pure ("rule", (← subject first) ++ [("rule", Json.mkObj a.pairs), ("when", Json.arr ((all "--when").map Json.str).toArray), ("claim", Json.arr ((all "--claim").map Json.str).toArray),
          ("most", Json.str ((a.opts.lookup "--most").getD "")), ("facts", Json.mkObj ((all "--fact").map fun t => match t.splitOn "=" with | k :: r => (k, Json.str (String.intercalate "=" r)) | [] => (t, Json.str t)))])
      | "path" => if (a.words.getD 1 "").endsWith ".csv" then do
        let within := fun (k : String) => Json.mkObj (a.pairs.filterMap fun (n, v) => if n.startsWith k then some ((n.drop k.length).toString, v) else none)
        let plain := a.pairs.filter fun p => !p.1.startsWith "add." && !p.1.startsWith "set."
        pure ("path", (← subject first) ++ [("rows", Json.str (← IO.FS.readFile (a.words.getD 1 ""))), ("facts", Json.mkObj (plain.filter fun p => p.1 != "on" && p.1 != "what")),
          ("row", Json.mkObj ((plain.filter fun p => p.1 == "on" || p.1 == "what") ++ [("add", within "add."), ("set", within "set.")])), ("keep", Json.str ((a.opts.lookup "--keep").getD "")), want (a.words.drop 2)]) else do
        let t ← IO.FS.readFile (a.words.getD 1 "")
        match Json.parse t with
        | .ok p => pure ("path", (← subject first) ++ [("facts", p.getObjValD "facts"), ("guesses", p.getObjValD "guesses"), ("plan", p.getObjValD "plan"), want (a.words.drop 2)])
        | .error e => throw (IO.userError s!"{a.words.getD 1 ""}: {e}")
      | "check" => do
        let against ← match a.opts.lookup "--against" with
          | some x => do let t ← subject x; pure [("against", (t.headD ("", Json.null)).2)]
          | none => pure []
        pure ("check", (← subject first) ++ against ++ [("proofs", Json.bool (a.flags.contains "--proofs"))])
      | "compile" => do
        let text ← if first = "" then pure [] else do pure [("text", Json.str (← IO.FS.readFile first))]
        pure ("compile", text ++ [("to", Json.str form)])
      | "report" => do pure ("report", (← subject first) ++ [("facts", Json.mkObj a.pairs), guesses, want (a.words.drop 1), ("question", Json.str ((a.opts.lookup "--question").getD "")),
          ("folder", Json.str ((a.opts.lookup "--to").getD "")), ("date", Json.str (← today))])
      | "verify" => pure ("verify", [("report", Json.str first)])
      | c => throw (IO.userError s!"there is no `{c}`; try `eagle help`") : IO (String × List (String × Json)))
    let j := j ++ [("forum", Json.str ((a.opts.lookup "--forum").getD "")), ("as_of", Json.str ((a.opts.lookup "--as-of").getD ""))]
    match ← (callAll lib tool (Json.mkObj (j.filter fun (_, v) => !v.isNull && v != Json.str ""))).run with
    | .ok r =>
      if a.flags.contains "--json" then IO.println r.pretty
      else if tool == "compile" && form != "" then
        -- the law alone, so that it can be kept in a file; what there is to say about it goes beside
        IO.eprintln (renderAll tool false ((r.setObjVal! "code" Json.null).setObjVal! "prose" Json.null))
        IO.println ((r.getObjValD form).getStr?.toOption.getD "")
      else IO.println (renderAll tool (a.flags.contains "--full") r)
      return if (r.getObjVal? "error").toOption.isSome || ((tool == "verify" || tool == "report") && r.getObjValD "ok" != Json.bool true) then 1 else 0
    | .error r =>
      if a.flags.contains "--json" then IO.println r.pretty else IO.eprintln (renderAll tool false r)
      return 1

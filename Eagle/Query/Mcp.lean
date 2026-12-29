import Eagle.Query.Whole

/-! # The server that agents connect to: Model Context Protocol over standard input and output -/

namespace Eagle.Query
open Lean Json

def str (d : String) : Json := obj [("type", "string"), ("description", d)]
def bool (d : String) : Json := obj [("type", "boolean"), ("description", d)]
def names (d : String) : Json := obj [("type", "array"), ("items", obj [("type", "string")]), ("description", d)]
def factsArg : Json := obj [("type", "object"), ("description", "What is known, by fact name, for example {\"ended\": \"2026-01-05\", \"daily_pay\": \"$320\", \"shutdown\": false, \"workforce\": \">= 100\"}. Leave out what is not known. A value can be a range (\"60 days..90 days\", \">= 50\"). A conclusion that nobody disputes can be given too, by its name; it is then taken as given and not worked out.")]
def guessesArg : Json := obj [("type", "object"), ("description", "Facts that the person did not state and that you assume, in the same form. An answer that depends on one is marked GUESSED and names it.")]
def forumArg : Json := str "Where the question comes up: a state (\"California\") or a court (\"Ninth Circuit\", \"N.D. Cal.\"). Only past cases that this court must follow then bind. Matters only for laws with past cases; leave it out if the person has not said where."
def asOfArg : Json := str "A date. Cases that were decided later do not count, and those that were overruled later still do. Leave out for today."
def lawArg : Json := str "Name of the law, from `laws`, or the citation of a section of US law: \"29 USC 2102\", \"29 CFR 825.110(a)\", \"Cal. Lab. Code 203\". Several can be given with commas."
def textArg : Json := str "The text of a law, in place of its name."

def tool (name title desc : String) (props : List (String × Json)) (req : List String) (readOnly : Bool := true) : Json :=
  obj [("name", name), ("title", title), ("description", desc),
    ("inputSchema", obj [("type", "object"), ("properties", obj props), ("required", arr (req.map Json.str))]),
    ("annotations", obj [("readOnlyHint", readOnly), ("openWorldHint", false)])]

/-- The codes of the States that are here, as the descriptions of the tools name them. -/
def stateCodes (c : Corpus) : String :=
  let gone := c.absent.filter fun t => !t.startsWith "the " && (!t.contains '(' || (t.splitOn "statutes").length > 1)
  if gone.isEmpty then "the codes of all 50 states and the District of Columbia" else s!"the codes of {(c.bodies.filter (·.path.endsWith "/code")).length} states (not here: {String.intercalate ", " gone})"

def tools (c : Option Corpus) : Json := arr [
  tool "laws" "Find and read laws"
    ("Start here. With `search`, finds laws and sections by words" ++ (match c with
      | some c => s!" in the US Code, the Code of Federal Regulations, the Constitution, and {stateCodes c}"
      | none => " among the laws worked out in detail; the sections of US law are not installed here, so they cannot be cited") ++ ". With `law`, a name or a citation, gives the facts that it needs, each with the question to put to the person, and what can be asked for. " ++
      "`form: \"text\"` gives the official words of a section, `form: \"links\"` everything that it cites and everything that cites it" ++ (if c.any (!·.absent.isEmpty) then " in the law that is here" else " in federal law and in the law of every State") ++ ", also for a whole part of a code at once: {\"law\": \"29 USC 2101 to 2109\", \"form\": \"links\"} or {\"law\": \"29 USC chapter 23\", \"form\": \"links\"}, `form: \"prose\"` the program as readable text. Without arguments, lists the laws with worked amounts and dates.")
    [("search", str "Words to look for, such as \"last paycheck late california\", or a citation."), ("place", str "Only here: \"US Code\", \"CFR\" or a state."), ("law", lawArg),
     ("form", obj [("type", "string"), ("enum", arr ["facts", "prose", "code", "text", "links"]), ("description", "facts (default), prose or code; for a section also text (its official words) or links (what it cites and what cites it).")])] [],
  tool "ask" "Work out an answer"
    "Works out what the law says from the facts. Give only facts that the person stated. The answer is settled, a range, left to a court within what past cases allow, or open; it comes with the provisions and quotes, the smallest set of facts that decides it, what would change it, and which facts to ask for next, the most telling first. Ask for one or two of those at a time and call again. Report the answer as it is given, name the provisions, and pass on what is not covered."
    [("law", lawArg), ("facts", factsArg), ("guesses", guessesArg), ("forum", forumArg), ("as_of", asOfArg), ("quick", bool "Only what follows at once: a range that is right but may be wider than it need be, and no list of what to ask. For a large law with many facts missing."), ("want", names "What to work out, by name; leave out for everything that people usually ask of this law."), ("why", bool "Set to false to skip the reasons, which is faster."), ("full", bool "Set to true for every open fact and every condition, met or not."), ("text", textArg)] ["facts"],
  tool "table" "Work through a whole table" ("For a file or list with many records: payroll, time sheets, people who left, deposits, sales. Works out the law for every row, or for every group of rows, in one call, and gives the totals and the cases that stand out. " ++
      "Use it instead of many calls of `ask` and do not copy the rows: name the attached file. First read the facts of the law with `laws`, then say with `columns` which column or formula gives each fact. " ++
      "Also for a plain count or sum over a file: never count lines yourself. With \"law\": \"none\" it only counts and adds up, for example {\"law\": \"none\", \"file\": \"register.csv\", \"also\": {\"holders\": \"distinct(holder_id if status = 'active')\"}}.")
    [("law", lawArg), ("file", str "Name of the attached file, for example \"payroll.csv\"."), ("rows", str "Only if there is no file: the lines of the table, the first with the names of the columns."),
     ("columns", obj [("type", "object"), ("description", "For each fact the column, or a formula over columns. A name that is no fact of the law becomes a column of your own that later formulas can use, for example {\"worked\": \"out - in\", \"day_1\": \"sum(worked if weekday(date) = Sunday)\"}. Operators: + - * / = != < <= > >= and or not. A date minus a date gives days; a clock time minus a clock time gives hours. A date with a time (2026-09-01 10:00) minus another is a length of time: hours(start - told) < 24, days(start - told). Single quotes for a text, double quotes for a column. Functions: weekday(date), week(date, Sunday) (the day on which the week began), business(date) (a Saturday or Sunday becomes the Monday after it; name holidays or closed days too: business(date, '2026-11-11')), workdays(from, to) (both counted) and add_workdays(date, 5), closed days after that, months(from, to), month(date), year(date), blank(x, 0) (0 where a cell is blank), when(condition, x, y) or x if condition else y, kind in ('a', 'b'), contains(remark, 'gift'), longest_gap(started, shown_at, ended) (the longest stretch without one of the times that a cell lists, such as 17:30 20:30), date('2026-12-31'), started + 3 months, min, max, abs, round(x, 2), floor, ceil, and within(amount, date, 90): the total of the 90 days that end on the date of this row. Over the other rows of the file: total(x if condition), number(if condition), where this.column is the row that asks, for example total(value if granted < this.granted and year = this.year); row is the number of the row, so `date <= this.date and row <= this.row` leaves out later rows of the same day. Out of a second attached file, by its name without the ending: last(rates.hourly_rate if rates.badge = badge and rates.from <= date) for the value in force on that day (the last row that fits, so the file must be in the order of its dates), total(closings.signed if closings.date <= date) for a sum; do not type such values into when(…). before.name is a conclusion, a fact or a column of yours in the case before (blank in the first), for balances that carry over, and before.rate is the row before for a cell that is written only once ({\"rate\": \"blank(hourly_rate, before.rate)\"} with `chain` [\"employee\"]): {\"city_worked\": \"blank(before.city_worked, 0) + hours\"}. A duty of the law that is broken: number(if give_notice broken), distinct(date if give_notice broken). A count or a sum of what the groups come to goes over all groups: count(1 if overtime_short > 0), distinct(employee if overtime_short > 0). For a group of rows: sum(x), sum(x if condition), count(x if condition), distinct(x), min, max, first, last. Column names with spaces go in double quotes. Examples: {\"pay_rate\": \"rate\", \"day_1\": \"sum(out - in - blank(meal_end - meal_start, 0) if weekday(date) = Sunday)\", \"noticed_early\": \"notice_days >= 3\"}")]),
     ("more", obj [("type", "object"), ("description", "Only if a second table is not an attached file or needs another name: {\"rates\": \"rates.csv\"} or its lines as text, the first with the names of the columns.")]),
     ("facts", obj [("type", "object"), ("description", "Facts that are the same for every case, as in `ask`.")]),
     ("group", names "Columns or formulas; rows with the same values are one case, for example [\"employee\", \"week(date, Sunday)\"]. Leave out if each row is a case. \"all\" makes the whole file one case, as do sums and counts without a group."),
     ("chain", names "With before.name: the columns that say which cases follow one another, for example [\"employee\"]."),
     ("words", obj [("type", "object"), ("description", "What the words in a column mean, for example {\"how\": {\"let go\": \"dismissed\"}}.")]),
     ("also", obj [("type", "object"), ("description", "What to work out beside it from the conclusions, the facts and the columns, for example {\"short\": \"max(0, week_due - gross)\"}. The first of these sorts the cases, and it is added up. If each row is a case, a sum or a count goes over all cases: {\"over\": \"max(0, cf_bought - cf_limit)\", \"people\": \"distinct(investor_id if over > 0)\"}. Use it for differences and sums, so that you need no arithmetic of your own.")]),
     ("name", names "Columns that name a case in the reply."), ("keep", str "Only rows for which this is true, for example \"state = 'CA'\"."), ("want", names "What to work out, by name."), ("all", bool "Set to true to list every case, also those with nothing owed."), ("forum", forumArg)] [],
  tool "path" "Follow a plan over time"
    "Follows a dated plan and works out every duty after each event. The first word is BREAKS, KEEPS, or OPEN if facts are missing. Says whether and when the plan breaks a rule, which events cause it, how far each step is from the line, and the first day on which the last event would be lawful. “Without it, no breach” is proved. If several sets of events were each enough, it lists them all; then leaving out one event does not help. Use it for what a company intends to do."
    [("law", lawArg), ("facts", factsArg), ("guesses", guessesArg), ("plan", obj [("type", "array"), ("description", "Events: {\"on\": \"2026-03-31\", \"what\": \"second round\", \"add\": {\"losses_30\": 30}, \"set\": {\"shutdown\": true}}. `add` adds to a count or an amount; facts that count within any N days are added up over that window."), ("items", obj [("type", "object")])]),
      ("file", str "An attached file whose lines are events, in place of or before those in `plan`. Do not copy them."), ("rows", str "Only if there is no file: such lines, the first with the names of the columns."),
      ("row", obj [("type", "object"), ("description", "With a file: a line as an event, with columns or formulas for the values, as in `table`: {\"on\": \"date\", \"what\": \"buyer\", \"add\": {\"cf_sold\": \"amount\"}}.")]), ("keep", str "Only lines for which this is true."),
      ("forum", forumArg), ("want", names "Duties to follow; leave out for all."), ("proofs", bool "Also give the certificates that show what caused a breach."), ("text", textArg)] ["law"],
  tool "rule" "Test a rule of the person's own in every case"
    ("For a company's own rule, formula, policy, limit or code: does it keep to the law for everybody, or is there a case in which it does not? Not for one person's case (`ask`) or a list of cases (`table`). " ++
      "Write the rule as formulas over the facts of the law (read them with `laws` first), and say with `claim` what must be true of it and of the law's conclusions. The reply is HOLDS, proved for every case there is, or FAILS with a case. " ++
      "With `most` it also finds the worst case: how much too little the rule can pay, how long a delay can get. Example for the law ca_overtime: {\"rule\": {\"ours\": \"pay_rate * (week_hours + 0.5 * max(0, week_hours - 40))\"}, \"when\": [\"day_1 <= 12\", \"day_7 = 0\"], \"facts\": {\"pay_rate\": 30}, \"claim\": \"ours >= week_due\", \"most\": \"week_due - ours\"}.")
    [("law", lawArg), ("rule", obj [("type", "object"), ("description", "The person's rule: names of your own with formulas over the facts and conclusions of the law and over each other. Operators as in `table`, and when(condition, value, otherwise), min, max, abs, floor, ceil, round, sum(a, b), months(from, to), periods(month, 90) for how many calendar months a stretch of 90 days can touch. A fact of the law may be a name too, if the rule decides it: \"meal_2\": \"worked > 12\". Plain numbers take the unit of what they stand beside: 8 beside hours is 8 hours. Money is written with $: $30 * week_hours. Leave out if the claim needs no names.")]),
     ("when", names "What is true of every case, as conditions: the limits within which the rule is used. A quantity of the person's own that the law does not know, such as months_begun, may be used once it has limits here: \"months_begun >= 1\". \"X broken\" is true when the duty X is broken."), ("facts", obj [("type", "object"), ("description", "Facts that are the same in every case, as in `ask`: a rate, a date, a size of the company.")]),
     ("claim", names "What should be true in every case, for example \"ours >= week_due\" or \"not pay_overtime broken\"."), ("most", str "A formula whose largest possible value you want, for example \"week_due - ours\"."), ("forum", forumArg)] ["law"],
  tool "check" "Test the logic of a law"
    "Tests a law without facts: gaps, provisions that contradict each other, provisions that can never apply, acts that are permitted or required and prohibited at once, provisions without their official words, past cases that disagree, and whether its claims are true in every situation. Each finding is a proof or a concrete situation. With `against`, compares two versions and shows for each conclusion whether it can come out higher or lower, with an example."
    [("law", lawArg), ("text", textArg), ("against", str "A second law, by name or as text, to compare with: for example an amendment.")] [],
  tool "compile" "Turn text into law code and back"
    "Reads a law in either form, code or prose, and gives both, or says where the mistake is. Both forms are proved to hold the same law. Without `text`, gives the guide to writing laws: read it before you turn a statute into code."
    [("text", str "The law, as code or as the prose that this tool writes."), ("uses", names "Other laws that it builds on, if they are not named in the text."), ("to", obj [("type", "string"), ("enum", arr ["code", "prose"]), ("description", "Give only this form.")])] [],
  tool "report" "Make a report with proof"
    "Works out an answer and writes a report: a page to read and print, the data, and a Lean file whose theorems are the statements behind the answer. Give the same facts as in `ask`."
    [("law", lawArg), ("facts", factsArg), ("guesses", guessesArg), ("forum", forumArg), ("as_of", asOfArg), ("want", names "What to report on."), ("question", str "The question in the person's own words; it becomes the title."), ("folder", str "Where to write it; leave out for a new folder.")] ["law", "facts"] false,
  tool "verify" "Verify a report"
    "Makes a report again from the law texts and the facts that it holds, compares every part and the files beside it, and says what this cannot show."
    [("report", str "Path of the report.json file.")] ["report"]]

def instructions (c : Option Corpus) : String :=
  "Eagle works out what the law says by calculation and proof, not by searching text. Use it instead of answering legal questions from memory. " ++ (match c with
    | some c => s!"Every section of the US Code, the Code of Federal Regulations and {stateCodes c} can be cited as a law. "
    | none => "") ++
  "Order of work: `laws` to find the law and the facts that it needs, a named law before a cited section, because named laws work out amounts and dates; `ask` with what the person told you; ask them for the facts under \"Ask next\", one or two at a time; `ask` again. " ++
  "Put only what was stated in `facts`; what you assume goes in `guesses`. Give the answer with its provisions, say what it rests on and what is not covered, and offer `report` for a record that can be verified. " ++
  "It is information about the law, not legal advice. For a law that is not here, read the guide (`compile` without text), write it from the official text, compile it and check it; tell the person that you wrote it."

def reply (id : Json) (r : Json) : Json := Json.mkObj [("jsonrpc", "2.0"), ("id", id), ("result", r)]
def replyErr (id : Json) (code : Int) (m : String) : Json := Json.mkObj [("jsonrpc", "2.0"), ("id", id), ("error", obj [("code", Json.num code), ("message", m)])]

def today : IO String := do
  let t ← IO.Process.output { cmd := "date", args := #["+%Y-%m-%d"] }
  match readDate t.stdout.trimAscii.toString with
  | .ok d => return showDate d
  | .error _ => return t.stdout.trimAscii.toString

partial def serve (lib : Option Lib := none) : IO Unit := do
  let mut lib := lib
  let stdin ← IO.getStdin
  let stdout ← IO.getStdout
  let line ← stdin.getLine
  if line.isEmpty then return
  let corpus : IO (Option Corpus) := do Corpus.open_ (← Lib.load lib).root
  if line.trimAscii.toString != "" then
    match Json.parse line with
    | .error e => put stdout (replyErr Json.null (-32700) e)
    | .ok (.arr _) => put stdout (replyErr Json.null (-32600) "send one request at a time; batches are not part of this protocol")
    | .ok m =>
      match m.getObjVal? "id" with
      | .error _ => pure ()
      | .ok id =>
        let p := o m "params"
        match s m "method" with
        | "initialize" =>
          let v := s p "protocolVersion"
          put stdout (reply id (obj [("protocolVersion", if ["2024-11-05", "2025-03-26", "2025-06-18"].contains v then v else "2025-06-18"), ("capabilities", Json.mkObj [("tools", Json.mkObj [])]),
            ("serverInfo", obj [("name", "eagle"), ("title", "Eagle"), ("version", "0.1.0")]), ("instructions", instructions (← corpus))]))
        | "ping" => put stdout (reply id (Json.mkObj []))
        | "tools/list" => put stdout (reply id (obj [("tools", tools (← corpus))]))
        | "tools/call" =>
          let name := s p "name"
          let args := match p.getObjVal? "arguments" with | .ok (.obj a) => Json.obj a | _ => Json.mkObj []
          let args ← if name == "report" then do pure (args.setObjVal! "date" (Json.str (← today))) else if name == "laws" then pure (args.setObjVal! "claims_apart" (Json.bool true)) else pure args
          -- the disk is looked at each time, so that a file saved a moment ago is seen
          let now ← Lib.load lib
          lib := some now
          let (bad, r) ← (do
              match ← (callAll now name args).run with
              | .ok r => pure (false, r)
              | .error r => pure (true, r) : IO (Bool × Json)).catchExceptions fun e => pure (true, obj [("error", e.toString)])
          let bad := bad || has r "error"
          put stdout (reply id (Json.mkObj [("content", arr [obj [("type", "text"), ("text", renderAll name (b args "full") r)]]), ("isError", Json.bool bad)]))
        | x => put stdout (replyErr id (-32601) s!"no method {x}")
  serve lib
where
  put (h : IO.FS.Stream) (j : Json) : IO Unit := do h.putStr (j.compress ++ "\n"); h.flush

end Eagle.Query

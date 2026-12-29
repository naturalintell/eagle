import Eagle.Query.Load

/-! # Places that people name in a question, so that a law of another place is not taken for theirs -/

namespace Eagle.Query

/-- The states, and large cities with the state that they are in. -/
def places : List (String × List String) :=
  [("Alabama", ["birmingham alabama"]), ("Alaska", ["anchorage"]), ("Arizona", ["phoenix", "tucson"]), ("Arkansas", ["little rock"]),
   ("California", ["los angeles", "san francisco", "san diego", "san jose", "oakland", "sacramento", "fresno"]), ("Colorado", ["denver", "boulder"]),
   ("Connecticut", ["hartford", "new haven"]), ("Delaware", ["wilmington"]), ("Florida", ["miami", "orlando", "tampa", "jacksonville"]),
   ("Georgia", ["atlanta"]), ("Hawaii", ["honolulu"]), ("Idaho", ["boise"]), ("Illinois", ["chicago"]), ("Indiana", ["indianapolis"]),
   ("Iowa", ["des moines"]), ("Kansas", ["wichita"]), ("Kentucky", ["louisville"]), ("Louisiana", ["new orleans"]), ("Maine", []),
   ("Maryland", ["baltimore"]), ("Massachusetts", ["boston", "cambridge"]), ("Michigan", ["detroit", "ann arbor"]), ("Minnesota", ["minneapolis"]),
   ("Mississippi", []), ("Missouri", ["kansas city", "st. louis"]), ("Montana", []), ("Nebraska", ["omaha"]), ("Nevada", ["las vegas", "reno"]),
   ("New Hampshire", []), ("New Jersey", ["newark", "jersey city"]), ("New Mexico", ["albuquerque"]), ("New York", ["nyc", "brooklyn", "manhattan", "buffalo"]),
   ("North Carolina", ["charlotte", "raleigh"]), ("North Dakota", []), ("Ohio", ["columbus", "cleveland", "cincinnati"]), ("Oklahoma", ["tulsa"]),
   ("Oregon", ["portland"]), ("Pennsylvania", ["philadelphia", "pittsburgh"]), ("Rhode Island", ["providence"]), ("South Carolina", ["charleston"]),
   ("South Dakota", []), ("Tennessee", ["nashville", "memphis"]), ("Texas", ["houston", "dallas", "austin", "san antonio"]), ("Utah", ["salt lake city"]),
   ("Vermont", []), ("Virginia", ["richmond"]), ("Washington", ["seattle", "tacoma", "spokane"]), ("West Virginia", []), ("Wisconsin", ["milwaukee"]),
   ("Wyoming", []), ("the District of Columbia", ["washington dc", "washington d.c.", "district of columbia"]), ("Puerto Rico", ["san juan"])]

/-- The states that a question names. -/
def placesIn (search : String) : List String :=
  let clean := " " ++ (lower search).map (fun c => if c.isAlphanum || c == '.' then c else ' ') ++ " "
  let has := fun (w : String) => (clean.splitOn (" " ++ lower w ++ " ")).length > 1
  let l := (places.filter fun (st, cities) => has st || cities.any has).map (·.1)
  -- a longer name holds a shorter one: West Virginia, Washington DC
  l.filter fun x => !(x == "Virginia" && l.contains "West Virginia") && !(x == "Washington" && l.contains "the District of Columbia")

/-- The state of a city, if only one can be meant. The name of a state in it does not count: Nevada City is in California, and there is a
Kansas City on both sides of the border. -/
def stateOfCity (name : String) : Option String :=
  let clean := " " ++ (lower name).map (fun c => if c.isAlphanum || c == '.' then c else ' ') ++ " "
  let has := fun (w : String) => (clean.splitOn (" " ++ lower w ++ " ")).length > 1
  match placesIn name with
  | [st] => if (places.find? (·.1 == st)).any (·.2.any has) then some (st.dropPrefix "the ").toString else none
  | _ => none

/-- What holds at the place that a search names comes first: its own laws and those of the country. The laws of other places follow. -/
def nearFirst (search : String) (found : List (Float × Card)) : List (Float × Card) :=
  -- the law of a city counts for less when the question does not name the city
  let city := fun (c : Card) => match c.place.splitOn ", " with | [c, _, _] => !((lower search).splitOn (lower c)).length > 1 | _ => false
  let found := (found.map fun (x, c) => (if city c then 0.7 * x else x, c)).mergeSort fun p q => p.1 ≥ q.1
  let ps := placesIn search
  let ps := (ps ++ ps.filterMap stateOfCity).map lower
  if ps.isEmpty then found else
  let near := fun (c : Card) => c.place == "United States" || ps.any fun p => ((lower c.place).splitOn p).length > 1
  found.filter (near ·.2) ++ found.filter (!near ·.2)

/-- What to say first when no law here belongs to a place that the question names. -/
def placeNotice (search : String) (cards : List Card) : List String :=
  (placesIn search).filterMap fun p =>
    if cards.any fun c => ((lower c.place).splitOn (lower p)).length > 1 then none
    else some s!"No law of {p} here. The laws below are for other places; federal law applies in every state."

end Eagle.Query

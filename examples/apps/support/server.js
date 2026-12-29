// The back end of a support assistant. A language model reads the person's messages and proposes facts; this program decides what
// may be said. A fact counts only with the words in which the person said it. Everything else is a guess, and no answer rests on a guess.
//
//   node server.js [PORT]
//
//   curl localhost:8787/answer -d '{"law":"final_pay","want":["penalty"],
//     "messages":["My boss fired me on Nov 2 and I got my last check on Nov 20. I make $200 a day."],
//     "facts":{"dismissed":{"value":true,"said":"fired me"},"ended":{"value":"2026-11-02","said":"on Nov 2"},
//              "paid_on":{"value":"2026-11-20","said":"last check on Nov 20"},"daily_wage":{"value":200,"said":"$200 a day"},
//              "wilful":{"value":true}}}'
import { createServer } from "node:http";

const { Eagle, EagleError } = await import("eagle-law").catch(() => import("../../../sdk/typescript/index.js")); // the second: inside this repository
const eagle = new Eagle();

const flat = (s) => s.toLowerCase().replace(/[’‘]/g, "'").replace(/\s+/g, " ").trim();

/** Facts with words that are really in a message, and the others. */
function sort(facts, messages) {
  const all = messages.map(flat).join("\n");
  const stated = {}, guesses = {};
  for (const [name, f] of Object.entries(facts ?? {})) (f.said && flat(f.said).length > 1 && all.includes(flat(f.said)) ? stated : guesses)[name] = f.value;
  return { stated, guesses };
}

export async function answer({ law, want, messages = [], facts = {} }) {
  const { stated, guesses } = sort(facts, messages);
  const answers = await eagle.ask(law, stated, { want, guesses });
  // a guess is a good question: put it to the person first
  const guessed = answers.all.flatMap((a) => a.guessed)[0];
  const asked = guessed && (await eagle.law(law)).facts.find((f) => f.name === guessed);
  const next = asked ? { name: guessed, ask: asked.ask, options: asked.kind === "yes or no" ? ["yes", "no"] : [] } : answers.nextQuestion();
  // what the stated facts alone say
  const sure = guessed ? await eagle.ask(law, stated, { want }) : answers;
  return {
    settled: sure.settled,
    reply: [sure.say, next && `To say more: ${next.ask}`].filter(Boolean).join("\n\n"),
    ask: next ? { name: next.name, question: next.ask, options: next.options } : null,
    provisions: [...new Map(sure.all.flatMap((a) => a.provisions).map((p) => [p.pin + p.title, { provision: `${p.pin} ${p.title}`, quote: p.quote, url: p.url }])).values()],
    cases: sure.all.flatMap((a) => a.cases),
    usedFacts: stated,
    notUsed: guesses,
    notCovered: sure.omits,
    note: "Information about the law, not legal advice. Have a lawyer check before you rely on an answer.",
  };
}

const server = createServer(async (req, res) => {
  const send = (code, body) => res.writeHead(code, { "content-type": "application/json; charset=utf-8" }).end(JSON.stringify(body, null, 2) + "\n");
  if (req.method !== "POST" || req.url !== "/answer") return send(404, { error: "POST /answer" });
  let text = "";
  for await (const part of req) if ((text += part).length > 100_000) return send(413, { error: "the request is too long" });
  try {
    send(200, await answer(JSON.parse(text)));
  } catch (e) {
    // a wrong name or an impossible fact: the message says which, so that the model can correct it
    if (e instanceof EagleError || e instanceof SyntaxError) send(400, { error: e.message });
    else (console.error(e), send(500, { error: "something went wrong here" }));
  }
});
server.listen(Number(process.argv[2] ?? 8787), "127.0.0.1", () => console.log(`listening on http://127.0.0.1:${server.address().port}`));

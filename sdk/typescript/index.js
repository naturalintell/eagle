// The client: it starts the `eagle` program once and talks to it over standard input and output. No dependencies, no network.
import { spawn } from "node:child_process";
import { accessSync, constants, existsSync, statSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { delimiter, dirname, join, resolve } from "node:path";
import { createInterface } from "node:readline";
import { fileURLToPath } from "node:url";

/** Something could not be worked out. The message says what to do. */
export class EagleError extends Error {
  name = "EagleError";
}

/** The value was read although the answer is not settled. `answer` holds the range and what to ask next. */
export class NotSettled extends EagleError {
  name = "NotSettled";
  constructor(message, answer) {
    super(message);
    this.answer = answer;
  }
}

// ---------------------------------------------------------------- finding the program

/** EAGLE_BIN, the copy that npm installed for this computer, a source tree around this file, or an installed copy.
 * A program that is merely called `eagle` is not used: the circuit design program EAGLE has that name. */
export function findProgram({ onPath = true } = {}) {
  const there = (p) => {
    try {
      accessSync(p, constants.X_OK);
      return statSync(p).isFile();
    } catch {
      return false;
    }
  };
  const named = process.env.EAGLE_BIN;
  if (named) {
    if (there(named)) return named;
    throw new EagleError(`EAGLE_BIN is ${named}, and there is no program there. Correct it or unset it.`);
  }
  const looked = [];
  const pkg = `eagle-law-${process.platform}-${process.arch}`;
  try {
    const p = join(dirname(createRequire(import.meta.url).resolve(`${pkg}/package.json`)), "bin", "eagle-law");
    looked.push(p);
    if (there(p)) return p;
  } catch {
    looked.push(`the npm package ${pkg}`);
  }
  for (let d = dirname(fileURLToPath(import.meta.url)); d !== dirname(d); d = dirname(d)) {
    const p = join(d, ".lake", "build", "bin", "eagle");
    if (existsSync(join(d, "lakefile.toml")) && there(p)) return p;
  }
  const home = join(process.env.EAGLE_INSTALL ?? join(homedir(), ".eagle"), "bin", "eagle-law");
  looked.push(home);
  if (there(home)) return home;
  if (onPath) for (const d of (process.env.PATH ?? "").split(delimiter)) if (d && there(join(d, "eagle-law"))) return join(d, "eagle-law");
  throw new EagleError(`The eagle program was not found. Install it (see docs/USE.md), or set EAGLE_BIN to its path. This computer is ${process.platform} ${process.arch}; there are builds for darwin arm64 and linux x64. Looked at: ${looked.join(", ")}`);
}

// ---------------------------------------------------------------- facts

/** A fact that is only known within limits. */
export const between = (low, high) => ({ min: low, max: high });
export const atLeast = (low) => ({ min: low });
export const atMost = (high) => ({ max: high });

function plain(v, name) {
  if (typeof v === "boolean" || typeof v === "string") return v;
  if (typeof v === "number" && Number.isFinite(v)) return String(v);
  if (Array.isArray(v)) return v.map((x) => plain(x, name)); // the members of a list, such as employees
  if (v && typeof v === "object" && Object.getPrototypeOf(v) === Object.prototype) return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, plain(x, name)]));
  if (v instanceof Date) throw new EagleError(`${name}: give the day as text, such as "2026-11-02"; a Date is a moment, and its day depends on the time zone`);
  throw new EagleError(`${name}: a fact cannot be ${typeof v === "number" ? v : `a ${v?.constructor?.name ?? typeof v}`}; give a boolean, a number, a day such as "2026-11-02", or text such as "$1,200" or ">= 50"`);
}

const known = (facts) => Object.fromEntries(Object.entries(facts ?? {}).filter(([, v]) => v !== undefined && v !== null).map(([k, v]) => [k, plain(v, k)]));
// the guesses that no stated fact replaces
const extra = (guesses, given) => {
  const g = Object.entries(known(guesses)).filter(([k]) => !(k in given));
  return g.length ? Object.fromEntries(g) : undefined;
};
const names = (want) => (want === undefined ? undefined : [want].flat());

// ---------------------------------------------------------------- answers

const PER = { money: 100, weeks: 7, years: 12, hours: 60, percent: 100 };

// The engine counts in cents, days, months, minutes and hundredths of a percent; give back what the kind says.
function value(kind, raw, text, one) {
  if (raw === null || raw === undefined) return undefined;
  if (kind.startsWith("decided by a court")) kind = ["yes", "no", "yes or no"].includes(text) ? "yes or no" : text.includes("$") ? "money" : "";
  if (kind === "yes or no") return raw >= 1;
  if (kind === "date") return new Date(raw * 86400000).toISOString().slice(0, 10);
  if (kind.startsWith("one of: ")) return one ? text : undefined; // a choice has no lowest and highest
  return raw / (PER[kind] ?? 1);
}

const question = (n) => ({
  name: n.name,
  ask: n.ask ?? n.phrase,
  kind: n.kind,
  options: n.kind === "yes or no" ? ["yes", "no"] : (n.options ?? []), // do not split `kind`: an option can hold a comma
  then: (n.then ?? []).map((t) => ({ if: t.if, say: t.say })),
  problem: undefined,
});

/** One conclusion. Read `value` only when `settled`; otherwise `text` gives the range and `needs` what to ask. */
export class Answer {
  constructor(raw, kind, omits) {
    this.raw = raw;
    this.kind = kind;
    this.name = raw.name;
    this.status = raw.status;
    this.say = raw.say;
    this.isDuty = raw.duty !== undefined;
    this.verdict = raw.duty?.verdict;
    this.text = this.verdict ?? raw.value;
    const one = raw.range[0] === raw.range[1];
    this.low = this.isDuty ? undefined : value(kind, raw.range[0], raw.value, one);
    this.high = this.isDuty ? undefined : value(kind, raw.range[1], raw.value, one);
    this.needs = (raw.needs ?? []).map(question);
    this.because = (raw.because ?? []).map((b) => b.say);
    this.unless = (raw.unless ?? []).map((u) => u.if + (u.nearest ? ` (${u.nearest})` : u.away ? ` (${u.away}; a smaller change may do too)` : ""));
    this.split = raw.split ?? [];
    this.omits = omits;
    this.guessed = raw.guessed ?? [];
    if (this.guessed.length) {
      this.status = "guessed";
      this.say += `, if these guesses are right: ${this.guessed.join(", ")}`;
    }
  }

  get settled() {
    return this.status === "settled";
  }

  get value() {
    if (!this.settled) throw new NotSettled(this.#whyNot(), this);
    return this.isDuty ? this.verdict : this.low;
  }

  get broken() {
    if (!this.isDuty) throw new EagleError(`${this.name} is not a duty, so it cannot be broken; read \`value\``);
    return this.value === "broken";
  }

  #whyNot() {
    if (this.status === "guessed") return `${this.say}. Ask for them, then give them as facts.`;
    if (this.status === "court") return `${this.say}. No fact is missing: a court decides. Use \`text\`, \`low\` and \`high\`, and name the cases in \`cases\`.`;
    if (this.status === "silent") return `${this.say}. That is the answer: the law gives none.`;
    if (this.status === "contradiction") return `${this.say}. Show both provisions.`;
    if (this.needs.length) return `${this.say}. Still needed: ${this.needs.slice(0, 3).map((q) => `${q.name} (${q.ask})`).join("; ")}${this.needs.length > 3 ? " …" : ""}`;
    if (this.quick) return `${this.say}. This was a quick look; ask again without \`quick\`.`;
    return `${this.say}. The engine could not settle it.`;
  }

  /** The provisions that apply, each once. If none applies, those that were looked at and are not met. */
  get provisions() {
    const every = (this.raw.steps ?? []).flatMap((s) => (s.clauses ?? []).map((c) => ({ pin: c.pin, title: c.source?.title ?? "", cite: c.source?.cite ?? "", quote: c.quote, url: c.source?.url ?? "", status: c.status, about: s.say })));
    const met = every.filter((p) => p.status === "applies");
    const kept = met.length ? met : every.filter((p) => p.status === "not met");
    const seen = new Set();
    return kept.filter((p) => !seen.has(p.pin + p.title + p.quote) && seen.add(p.pin + p.title + p.quote));
  }

  /** The past cases that set the limits, if a court decides. */
  get cases() {
    return (this.raw.courts ?? []).flatMap((c) => [["atLeast", "floor"], ["atMost", "ceiling"]].flatMap(([k, side]) => (c[k]?.because ?? []).map((x) => ({ title: x.title, cite: x.cite ?? "", url: x.url ?? "", side, result: x.result }))));
  }

  toJSON() {
    const { name, status, settled, say, text, verdict, because, unless, split, needs, guessed, provisions, cases, omits } = this;
    return { name, status, settled, say, text, verdict, because, unless, split, needs, guessed, provisions, cases, omits };
  }
}

/** Answers by name, with what they do not cover. */
export class Answers {
  constructor(raw, kinds) {
    this.raw = raw;
    this.omits = raw.omits ?? [];
    this.laws = raw.laws ?? [];
    this.current = raw.current ?? []; // how current the text of each statute is, if its source file says so
    this.all = raw.answers.map((a) => new Answer(a, kinds[a.name] ?? "", this.omits));
    for (const a of this.all) a.quick = raw.quick === true;
  }

  get(name) {
    const a = this.all.find((x) => x.name === name);
    if (!a) throw new EagleError(`\`${name}\` was not worked out; there are ${this.all.map((x) => x.name).join(", ")}. Name it in \`want\` to get it.`);
    return a;
  }

  get settled() {
    return this.all.every((a) => a.settled);
  }

  /** Every answer in sentences, one on each line. */
  get say() {
    return this.all.map((a) => a.say[0].toUpperCase() + a.say.slice(1) + ".").join("\n");
  }

  /** The most telling fact to ask for. `skip` names facts that the person cannot give. */
  nextQuestion(skip = []) {
    for (const a of this.all) for (const q of a.needs) if (!skip.includes(q.name)) return q;
    return undefined;
  }

  toJSON() {
    return { settled: this.settled, answers: this.all, omits: this.omits, laws: this.laws };
  }
}

/** A plan that was followed over time. */
export class Plan {
  constructor(raw) {
    this.raw = raw;
    this.breaches = raw.breaches;
    this.timeline = raw.timeline;
    this.omits = raw.omits ?? [];
    this.open = (raw.open ?? []).map((o) => ({ ...o, needs: (o.needs ?? []).map(question) }));
    this.guessed = raw.guessed ?? [];
    this.outside = (raw.outside ?? []).map((o) => o.say);
    this.verdict = this.guessed.length ? "guessed" : this.breaches.length ? "breaks" : this.open.length ? "open" : "keeps";
  }
}

// ---------------------------------------------------------------- the client

function checked(r) {
  if (r.error !== undefined) throw new EagleError(Array.isArray(r.error) ? r.error.join("; ") : String(r.error));
  return r;
}

export class Eagle {
  #program;
  #home;
  #run;
  #waiting = [];
  #timer;
  #info = new Map();

  constructor({ program, home, timeout = 60000 } = {}) {
    this.#program = program;
    this.#home = home;
    this.timeout = timeout;
  }

  #start() {
    if (this.#run) return this.#run;
    this.#program ??= findProgram();
    const run = spawn(this.#program, ["lines"], { stdio: "pipe", env: { ...process.env, ...(this.#home ? { EAGLE_HOME: this.#home } : {}) } });
    let said = "";
    const stop = (why) => {
      if (this.#run !== run) return;
      this.#run = undefined;
      this.#info.clear();
      clearTimeout(this.#timer);
      for (const w of this.#waiting.splice(0)) w.fail(new EagleError(`${why}${said ? `: ${said.trim()}` : ""}. The next call starts it again.`));
    };
    run.on("error", (e) => stop(`${this.#program} could not be started (${e.code ?? e.message}). If it is a build for another computer, install the right one (docs/USE.md)`));
    run.on("close", () => stop("the eagle program stopped"));
    run.stderr.on("data", (d) => (said = (said + d).slice(-2000)));
    run.stdin.on("error", () => {});
    createInterface({ input: run.stdout }).on("line", (l) => {
      if (this.#run !== run) return;
      this.#waiting.shift()?.done(JSON.parse(l));
      this.#clock();
    });
    // an open program does not keep Node running; a call that waits for a reply does
    for (const x of [run, run.stdin, run.stdout, run.stderr]) x.unref?.();
    return (this.#run = run);
  }

  close() {
    const run = this.#run;
    this.#run = undefined;
    this.#info.clear();
    clearTimeout(this.#timer);
    for (const w of this.#waiting.splice(0)) w.fail(new EagleError("the client was closed"));
    run?.kill();
  }

  // Replies come in order, so the time is counted for the first request that waits, from the last reply on.
  #clock() {
    clearTimeout(this.#timer);
    const first = this.#waiting[0];
    if (!first) return;
    this.#timer = setTimeout(() => {
      const e = new EagleError(`\`${first.tool}\` took more than ${this.timeout / 1000} seconds and was stopped. Give more facts, name fewer conclusions in \`want\`, or raise \`timeout\`.`);
      for (const w of this.#waiting.splice(0)) w.fail(e);
      this.close();
    }, this.timeout);
  }

  #send(tool, args) {
    return new Promise((done, fail) => {
      const run = this.#start();
      this.#waiting.push({ tool, done, fail });
      if (this.#waiting.length === 1) this.#clock();
      run.stdin.write(JSON.stringify({ tool, args }) + "\n");
    });
  }

  /** One request to the program as it is, and its reply as data. The other methods are made of this. */
  async call(tool, args = {}) {
    return checked(await this.#send(tool, args));
  }

  async laws(search = "") {
    return (await this.call("laws", { search })).laws;
  }

  async law(name) {
    if (!this.#info.has(name)) this.#info.set(name, await this.call("laws", { law: name }));
    return this.#info.get(name);
  }

  async #kinds(name) {
    return Object.fromEntries((await this.law(name)).conclusions.map((c) => [c.name, c.kind]));
  }

  async ask(law, facts = {}, { want, guesses, as_of, forum, why = true, quick } = {}) {
    const given = known(facts);
    const kinds = await this.#kinds(law);
    return new Answers(await this.call("ask", { law, facts: given, want: names(want), guesses: extra(guesses, given), as_of, forum, why, quick }), kinds);
  }

  async askMany(law, rows, { want, as_of, forum, why = false, quick } = {}) {
    const kinds = await this.#kinds(law);
    return Promise.all(
      Array.from(rows, async (row) => {
        try {
          return new Answers(checked(await this.#send("ask", { law, facts: known(row), want: names(want), as_of, forum, why, quick })), kinds);
        } catch (e) {
          if (e instanceof EagleError) return e;
          throw e;
        }
      }),
    );
  }

  async interview(law, facts, reply, { want, as_of, forum, limit = 40 } = {}) {
    const given = { ...facts };
    const skip = [];
    let answers = await this.ask(law, given, { want, as_of, forum });
    for (let n = 0; n < limit; n++) {
      const q = answers.nextQuestion(skip);
      if (!q) break;
      let used = false;
      for (let t = 0; t < 3 && !used; t++) {
        const r = await reply(q);
        if (r === undefined || r === null || r === "") break;
        try {
          answers = await this.ask(law, { ...given, [q.name]: r }, { want, as_of, forum });
          given[q.name] = r;
          used = true;
        } catch (e) {
          if (!(e instanceof EagleError)) throw e;
          q.problem = e.message;
        }
      }
      if (!used) skip.push(q.name);
    }
    return answers;
  }

  async plan(law, facts, events, { want, guesses, forum } = {}) {
    const part = (e) => ({ ...e, ...(e.add ? { add: known(e.add) } : {}), ...(e.set ? { set: known(e.set) } : {}) });
    const given = known(facts);
    const args = { law, facts: given, plan: events.map(part), want: names(want), forum };
    const full = new Plan(await this.call("path", { ...args, guesses: extra(guesses, given) }));
    if (!full.guessed.length) return full;
    const sure = new Plan(await this.call("path", args));
    return sure.verdict === "breaks" ? sure : full; // the stated facts alone may break a duty
  }

  async report(law, facts, { to, question = "", want, guesses, as_of, forum } = {}) {
    if (!to) throw new EagleError("say in which folder to write the report: { to: \"reports/ana\" }");
    const r = await this.call("report", { law, facts: known(facts), want: names(want), question, guesses: extra(guesses, known(facts)), as_of, forum, folder: resolve(to) });
    return { page: r.page, data: r.data, proof: r.proof, seal: r.seal, checked: r.kernel, ok: r.ok !== false };
  }

  async verify(report) {
    const p = resolve(report);
    const r = await this.call("verify", { report: existsSync(join(p, "report.json")) ? join(p, "report.json") : p });
    return { ok: r.ok, notes: r.notes };
  }
}

import type { Laws } from "./laws.js";
export type { Laws } from "./laws.js";

/** true, false, "yes" or "no". */
export type YesNo = boolean | "yes" | "no";
/** Dollars as a number, or text such as "$1,200.50"; a range such as between(900, 1100) or ">= 900" is allowed too. */
export type Money = number | (string & {}) | Range;
/** A number in the unit of the fact, or text such as "3 weeks" or ">= 50". */
export type Amount = number | (string & {}) | Range;
/** A day, such as "2026-11-02". */
export type DateText = (string & {}) | Range;
export interface Range { min?: number | string; max?: number | string }
/** What a duty came to. "not broken" means that it is kept or does not apply, whichever it is. */
export type Verdict = "broken" | "kept" | "not broken" | "does not apply";

export function between(low: number | string, high: number | string): Range;
export function atLeast(low: number | string): Range;
export function atMost(high: number | string): Range;

/** Something could not be worked out. The message says what to do. */
export class EagleError extends Error {}
/** The value was read although the answer is not settled. */
export class NotSettled extends EagleError { answer: Answer }

export function findProgram(options?: { onPath?: boolean }): string;

/** A fact that is still missing, with the question to put to the person. */
export interface Question {
  name: string;
  ask: string;
  kind: string;
  /** What can be answered, if that is a fixed list. */
  options: string[];
  /** What each reply would do to the answer. */
  then: { if: string; say: string }[];
  /** Why the last reply could not be used, when `interview` asks again. */
  problem?: string;
}

/** A provision of the law, quoted from the official text. `quote` is empty if the law file names the provision without its words. */
export interface Provision {
  pin: string; title: string; cite: string; quote: string; url: string;
  status: "applies" | "not met" | "overridden" | "open";
  /** The step of the reasoning that it belongs to. */
  about: string;
}

export interface PastCase { title: string; cite: string; url: string; side: "floor" | "ceiling"; result: string }

/** One conclusion. */
export class Answer<T = unknown> {
  readonly name: string;
  /** "guessed": it rests on something given as `guesses`. "court": no fact is missing, and a court decides within the range. */
  readonly status: "settled" | "range" | "open" | "court" | "silent" | "contradiction" | "guessed";
  /** No missing fact can change it, and it does not rest on a guess. */
  readonly settled: boolean;
  /** A sentence that can be shown as it is. */
  readonly say: string;
  readonly text: string;
  /** Throws `NotSettled` if there is no single answer. For a duty, its verdict. */
  readonly value: T;
  readonly isDuty: boolean;
  readonly verdict?: Verdict | "open";
  /** For a duty: is it broken? Throws `NotSettled` if that is open. */
  readonly broken: boolean;
  /** Limits that hold whatever the missing facts are; undefined if there is none. */
  readonly low?: T;
  readonly high?: T;
  readonly needs: Question[];
  readonly because: string[];
  /** Changes that would turn the answer round; "a smaller change may do too" where the nearest one is not proved. */
  readonly unless: string[];
  readonly guessed: string[];
  /** What courts in different places would say, if they differ. */
  readonly split: { forum: string; say: string }[];
  readonly provisions: Provision[];
  readonly cases: PastCase[];
  readonly omits: string[];
  readonly raw: any;
  toJSON(): object;
}

/** Answers by name, with what they do not cover. */
export class Answers<A = Record<string, unknown>> {
  readonly all: Answer[];
  get<K extends keyof A & string>(name: K): Answer<A[K]>;
  readonly settled: boolean;
  readonly say: string;
  readonly omits: string[];
  readonly laws: { id: string; title: string; place: string }[];
  /** How current the text of each statute is, if its source file says so. */
  readonly current: { title: string; file: string; text: string }[];
  nextQuestion(skip?: string[]): Question | undefined;
  readonly raw: any;
  toJSON(): object;
}

export interface Breach {
  on: string; date: string; duty: string; say: string; because?: string[];
  caused_by: { on: string; event: string; alone_decides: boolean }[];
  instead?: { event: string; not_before: string; date: string; say: string; check_first?: { duty: string; say: string }[] };
  or?: { name: string; if: string; nearest?: string; away?: string; value: string }[];
}

/** A plan that was followed over time. */
export class Plan {
  /** "open" if no duty is broken but a missing fact leaves one open; "guessed" if it rests on one of the `guesses`. */
  readonly verdict: "breaks" | "open" | "keeps" | "guessed";
  readonly guessed: string[];
  /** Days on which the facts are outside what the law takes for granted; what rests on that is open. */
  readonly outside: string[];
  readonly breaches: Breach[];
  /** The first day on which a duty is open, and the questions that settle it. */
  readonly open: { on: string; duty: string; say: string; needs: Question[] }[];
  readonly timeline: any[];
  readonly omits: string[];
  readonly raw: any;
}

export interface PlanEvent<F> { on: string; what?: string; add?: Partial<F>; set?: Partial<F> }

type Id = keyof Laws & string;
type Any = string & {};
type FactsOf<L> = L extends Id ? Laws[L]["facts"] : Record<string, unknown>;
type AnswersOf<L> = L extends Id ? Laws[L]["answers"] : Record<string, unknown>;
type Want<L> = L extends Id ? (keyof Laws[L]["answers"] & string) | (keyof Laws[L]["answers"] & string)[] : string | string[];

/** `as_of`: a date; cases decided later do not count. `forum`: the state or the court where the question comes up; only cases that
 * bind there set limits. */
export interface Where { as_of?: string; forum?: string }

/** Starts the program when it is first needed and keeps it. `home` is a folder with your own `law/` and `sources/`. */
export class Eagle {
  constructor(options?: { program?: string; home?: string; timeout?: number });
  timeout: number;
  close(): void;
  /** One request to the program as it is, and its reply as data. */
  call(tool: string, args?: object): Promise<any>;
  laws(search?: string): Promise<{ id: string; title: string; place: string; questions: string[] }[]>;
  law(name: Id | Any): Promise<any>;
  /** Give only what was stated. What you or a language model filled in goes into `guesses`: an answer that needs one of them
   * has the status "guessed", and its `value` cannot be read by accident. */
  ask<L extends Id | Any>(law: L, facts?: FactsOf<L>, options?: { want?: Want<L>; guesses?: FactsOf<L>; why?: boolean; quick?: boolean } & Where): Promise<Answers<AnswersOf<L>>>;
  /** The same question for many sets of facts, in order. A row that is wrong gives an EagleError in its place. */
  askMany<L extends Id | Any>(law: L, rows: Iterable<FactsOf<L>>, options?: { want?: Want<L>; why?: boolean; quick?: boolean } & Where): Promise<(Answers<AnswersOf<L>> | EagleError)[]>;
  /** Ask for the missing facts, the most telling first, until nothing that is still open could change the answer.
   * `reply` gives the person's answer, or undefined if they do not know. */
  interview<L extends Id | Any>(law: L, facts: FactsOf<L>, reply: (q: Question) => unknown | Promise<unknown>, options?: { want?: Want<L>; limit?: number } & Where): Promise<Answers<AnswersOf<L>>>;
  plan<L extends Id | Any>(law: L, facts: FactsOf<L>, events: PlanEvent<FactsOf<L>>[], options?: { want?: Want<L>; guesses?: FactsOf<L>; forum?: string }): Promise<Plan>;
  /** Write a page, its data and a Lean proof into the folder `to`. */
  report<L extends Id | Any>(law: L, facts: FactsOf<L>, options: { to: string; question?: string; want?: Want<L>; guesses?: FactsOf<L> } & Where): Promise<{ page: string; data: string; proof: string; seal: string; checked: string; /** false if Lean refused the proof */ ok: boolean }>;
  /** Work a report out again. */
  verify(report: string): Promise<{ ok: boolean; notes: string[] }>;
}

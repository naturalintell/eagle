// Mistakes in the text of a law, as the program reports them. No part of VS Code here, so that this can be tested.
const { spawn } = require("node:child_process");
const { existsSync } = require("node:fs");
const { homedir } = require("node:os");
const { delimiter, join } = require("node:path");

/** The program: the setting, a build in the open folder, the installed one, or `eagle-law` on the PATH. */
function program(setting, folders) {
  const onPath = (process.env.PATH ?? "").split(delimiter).map((d) => join(d, "eagle-law"));
  return [setting, ...folders.map((f) => join(f, ".lake", "build", "bin", "eagle")), join(homedir(), ".eagle", "bin", "eagle-law"), ...onPath].find((p) => p && existsSync(p));
}

function ask(bin, home, requests) {
  return new Promise((done, fail) => {
    const run = spawn(bin, ["lines"], { env: { ...process.env, ...(home ? { EAGLE_HOME: home } : {}) } });
    let out = "", err = "";
    const timer = setTimeout(() => run.kill(), 20000);
    run.on("error", fail);
    run.stdin.on("error", () => {});
    run.stdout.on("data", (d) => (out += d));
    run.stderr.on("data", (d) => (err += d));
    run.on("close", () => {
      clearTimeout(timer);
      const replies = out.split("\n").filter(Boolean).map((l) => JSON.parse(l));
      if (replies.length < requests.length) fail(new Error(err.trim() || "the eagle program gave no reply"));
      else done(replies);
    });
    run.stdin.end(requests.map((r) => JSON.stringify(r) + "\n").join(""));
  });
}

/** `{ line, column, length, message, error }` for each mistake; lines and columns count from 0. */
async function mistakes(bin, home, text) {
  const [r] = await ask(bin, home, [{ tool: "compile", args: { text, to: "code" } }]);
  const lines = text.split("\n");
  if (r.error !== undefined) {
    const message = [r.error].flat().join("\n").split("\n    ")[0].replace(/^text(:\d+:\d+)?: /, "");
    const line = Math.min(Math.max((r.line ?? 1) - 1, 0), lines.length - 1);
    const column = Math.max((r.column ?? 1) - 1, 0);
    return [{ line, column, length: Math.max(/^\S*/.exec(lines[line].slice(column))[0].length, 1), message, error: true }];
  }
  return (r.quotes ?? []).map((q) => {
    // the finding holds the quoted words; mark them where they stand
    const words = /“([\s\S]*)”/.exec(q.say)?.[1] ?? "";
    if (q.line && q.column) return { line: q.line - 1, column: q.column - 1, length: Math.max(words.length, 1), message: q.say, error: false };
    const at = words ? text.indexOf(`"${words}"`) : -1;
    const before = at < 0 ? [""] : text.slice(0, at).split("\n");
    return { line: before.length - 1, column: before.at(-1).length, length: at < 0 ? 1 : words.length + 2, message: q.say, error: false };
  });
}

module.exports = { program, mistakes };

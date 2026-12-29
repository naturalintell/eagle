#!/usr/bin/env node
// The command `eagle-law`: the program itself, with the laws of this package.
import { spawn } from "node:child_process";
import { findProgram } from "./index.js";

let program;
try {
  program = findProgram({ onPath: false });
} catch (e) {
  console.error(e.message);
  process.exit(1);
}
const run = spawn(program, process.argv.slice(2), { stdio: "inherit" });
for (const s of ["SIGINT", "SIGTERM", "SIGHUP"]) process.on(s, () => run.kill(s));
run.on("exit", (code, signal) => process.exit(code ?? (signal ? 1 : 0)));

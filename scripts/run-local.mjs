#!/usr/bin/env node
// Runs LogicForge on this computer with no keys:
//   node scripts/run-local.mjs dev   -> hot-reload dev server
//   node scripts/run-local.mjs demo  -> production build, then start
// Data goes to .data/ (embedded Postgres). Code runs in a local Pyodide sandbox,
// which only answers requests to localhost. Never use this mode on a public server.
import { spawnSync } from "node:child_process";

const mode = process.argv[2] === "demo" ? "demo" : "dev";
const port = process.env.PORT || "3000";
const env = {
  ...process.env,
  LOGICFORGE_LOCAL_JUDGE: "1",
  BETTER_AUTH_URL: process.env.BETTER_AUTH_URL || `http://localhost:${port}`,
  NEXT_TELEMETRY_DISABLED: "1",
};
if (mode === "demo") env.LOGICFORGE_LOCAL_DEMO = "1";

const bin = process.platform === "win32" ? "npx.cmd" : "npx";
const run = (args) => {
  const r = spawnSync(bin, args, { stdio: "inherit", env, shell: process.platform === "win32" });
  if (r.status !== 0) process.exit(r.status ?? 1);
};

console.log(`\nLogicForge local ${mode}: open http://localhost:${port}\n`);
if (mode === "demo") {
  run(["next", "build"]);
  run(["next", "start", "-H", "127.0.0.1", "-p", port]);
} else {
  run(["next", "dev", "-H", "127.0.0.1", "-p", port]);
}

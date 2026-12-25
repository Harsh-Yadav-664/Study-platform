import { spawn } from "node:child_process";
import { mkdtemp, rm, writeFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import path from "node:path";
import type { ProgramOutcome } from "./program";
import { PROGRAM_OUTPUT_CAP, PROGRAM_TIMEOUT_MS } from "./program";

const COMPILE_TIMEOUT_MS = 30_000;

export interface Ran {
  stdout: string;
  stderr: string;
  code: number;
  timedOut: boolean;
}

/** One process with no server env (no secrets), its own temp dir, a time limit and capped output. */
export function exec(cmd: string, args: string[], cwd: string, stdin: string, timeoutMs: number, cap = PROGRAM_OUTPUT_CAP): Promise<Ran> {
  return new Promise((resolve) => {
    // Only these three variables: no server secrets reach the learner's program.
    const env = { PATH: process.env.PATH ?? "/usr/bin:/bin", HOME: cwd, LANG: "C.UTF-8" } as unknown as NodeJS.ProcessEnv;
    const child = spawn(cmd, args, { cwd, env });
    let stdout = "";
    let stderr = "";
    let timedOut = false;
    const take = (cur: string, chunk: Buffer) => (cur.length < cap ? (cur + chunk.toString("utf8")).slice(0, cap) : cur);
    child.stdout.on("data", (c: Buffer) => (stdout = take(stdout, c)));
    child.stderr.on("data", (c: Buffer) => (stderr = take(stderr, c)));
    const timer = setTimeout(() => {
      timedOut = true;
      child.kill("SIGKILL");
    }, timeoutMs);
    child.on("error", (e: Error) => {
      clearTimeout(timer);
      resolve({ stdout, stderr: stderr + e.message, code: -1, timedOut });
    });
    child.on("close", (code: number | null) => {
      clearTimeout(timer);
      resolve({ stdout, stderr, code: code ?? -1, timedOut });
    });
    child.stdin.end(stdin);
  });
}

/** Local demo only (see runProgram): compile with g++ or launch with java, in a throwaway folder. */
export async function runLocalProgram(lang: "cpp" | "java", source: string, stdin: string): Promise<ProgramOutcome> {
  const dir = await mkdtemp(path.join(tmpdir(), "lf-prog-"));
  try {
    if (lang === "cpp") {
      await writeFile(path.join(dir, "main.cpp"), source);
      const c = await exec("g++", ["-std=c++20", "-O2", "-o", "main", "main.cpp"], dir, "", COMPILE_TIMEOUT_MS);
      if (c.code === -1 && !c.timedOut && /ENOENT/.test(c.stderr)) return { crash: "g++ is not installed on this computer." };
      if (c.timedOut) return { timeout: true };
      if (c.code !== 0) return { stdout: "", stderr: c.stderr, exitCode: c.code, compileError: true };
      const r = await exec(path.join(dir, "main"), [], dir, stdin, PROGRAM_TIMEOUT_MS);
      if (r.timedOut) return { timeout: true };
      return { stdout: r.stdout, stderr: r.stderr, exitCode: r.code, compileError: false };
    }
    await writeFile(path.join(dir, "Main.java"), source);
    // Java's own compile step counts towards a longer limit: the JVM takes a moment to start.
    const r = await exec("java", ["-XX:TieredStopAtLevel=1", "Main.java"], dir, stdin, PROGRAM_TIMEOUT_MS + 10_000);
    if (r.code === -1 && !r.timedOut && /ENOENT/.test(r.stderr)) return { crash: "Java (JDK 21+) is not installed on this computer." };
    if (r.timedOut) return { timeout: true };
    const compileError = r.code !== 0 && r.stderr.includes("error: compilation failed");
    return { stdout: r.stdout, stderr: r.stderr, exitCode: r.code, compileError };
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
}

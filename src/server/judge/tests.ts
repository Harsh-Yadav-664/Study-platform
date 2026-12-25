import { createHash } from "node:crypto";
import { judgeMode } from "./index";

/**
 * Runs one whole program (Python, C++ or Java) against a list of tests, stdin in, stdout out.
 * Used by the problem bank. Same rules as everything graded:
 * 1. JUDGE0_URL set          -> Judge0 on its own machine (production).
 * 2. LOGICFORGE_LOCAL_JUDGE=1 -> python3 / g++ / java on this machine, only for requests to 127.0.0.1 (local demo).
 * 3. otherwise                -> unavailable.
 * Stops at the first test that fails, like contest judges.
 */
export type ProblemLang = "python" | "cpp" | "java";
export type Expected = string | { sha256: string; tokens: number };
export interface TestCase {
  input: string;
  output: Expected;
}
export type Verdict = "accepted" | "wrong" | "runtime" | "timeout" | "compile";
export interface TestRun {
  verdict: Verdict;
  /** How many tests passed before the first failure (or all of them). */
  passed: number;
  total: number;
  /** For the first failed test: its index, and what the program printed (trimmed). */
  failedAt?: number;
  got?: string;
  stderr?: string;
  /** Slowest test in milliseconds (wall clock, includes process start). */
  ms: number;
  /** With keepGoing: every test's own result (used for the shown examples). */
  each?: { verdict: Verdict; got: string; stderr: string }[];
}
export type TestOutcome = TestRun | { unavailable: true } | { crash: string };

/** Per-test time limits: Java and Python start slower than C++. */
export const TEST_TIME_MS: Record<ProblemLang, number> = { cpp: 2_000, java: 4_000, python: 4_000 };
/** Room for big outputs: the largest expected output in the bank is about 450 KB. */
export const TEST_OUTPUT_CAP = 1_200_000;

const LOOPBACK = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i;

export function tokens(s: string): string[] {
  return s.split(/\s+/).filter(Boolean);
}

/** Token-by-token match, a float tolerance when asked, or a hash for long outputs. */
export function matches(got: string, want: Expected, compare: "tokens" | "float"): boolean {
  const g = tokens(got);
  if (typeof want !== "string") {
    return g.length === want.tokens && createHash("sha256").update(g.join(" ")).digest("hex") === want.sha256;
  }
  const w = tokens(want);
  if (g.length !== w.length) return false;
  for (let i = 0; i < g.length; i++) {
    if (g[i] === w[i]) continue;
    if (compare !== "float") return false;
    const a = Number(g[i]);
    const b = Number(w[i]);
    if (!Number.isFinite(a) || !Number.isFinite(b) || Math.abs(a - b) > 1e-6 * Math.max(1, Math.abs(b))) return false;
  }
  return true;
}

export interface RawRun {
  stdout: string;
  stderr: string;
  exitCode: number;
  timeout: boolean;
  ms: number;
}
/** A runner compiles once, then runs the program once per stdin. */
export interface Runner {
  compileError?: string;
  run(stdin: string): Promise<RawRun>;
  close(): Promise<void>;
}

export async function runTests(
  lang: ProblemLang,
  source: string,
  cases: TestCase[],
  opts: { compare: "tokens" | "float"; requestHost?: string | null; keepGoing?: boolean }
): Promise<TestOutcome> {
  const mode = judgeMode();
  let runner: Runner;
  if (mode === "judge0") {
    const { judge0Runner } = await import("./judge0");
    runner = judge0Runner(lang, source);
  } else if (mode === "local") {
    if (!opts.requestHost || !LOOPBACK.test(opts.requestHost)) return { unavailable: true };
    const { localRunner } = await import("./localTests");
    const r = await localRunner(lang, source);
    if ("crash" in r) return r;
    runner = r;
  } else {
    return { unavailable: true };
  }
  try {
    const total = cases.length;
    if (runner.compileError !== undefined) return { verdict: "compile", passed: 0, total, stderr: runner.compileError.slice(0, 4_000), ms: 0 };
    let ms = 0;
    const each: NonNullable<TestRun["each"]> = [];
    let first: TestRun | undefined;
    for (let i = 0; i < total; i++) {
      const r = await runner.run(cases[i].input);
      if (r.stderr.startsWith("JUDGE:")) return { crash: r.stderr.slice(6) };
      if (r.stderr.startsWith("COMPILE:")) return { verdict: "compile", passed: 0, total, stderr: r.stderr.slice(8, 4_008), ms: 0 };
      ms = Math.max(ms, r.ms);
      const verdict: Verdict = r.timeout ? "timeout" : r.exitCode !== 0 ? "runtime" : matches(r.stdout, cases[i].output, opts.compare) ? "accepted" : "wrong";
      if (opts.keepGoing) each.push({ verdict, got: r.stdout.slice(0, 4_000), stderr: r.stderr.trim().slice(0, 2_000) });
      if (verdict !== "accepted" && !first) {
        first = { verdict, passed: i, total, failedAt: i, got: r.stdout.slice(0, 2_000), stderr: r.stderr.trim().slice(0, 2_000), ms };
        if (!opts.keepGoing) return first;
      }
    }
    const done: TestRun = first ? { ...first, ms } : { verdict: "accepted", passed: total, total, ms };
    return opts.keepGoing ? { ...done, each } : done;
  } finally {
    await runner.close();
  }
}

/** One run with the learner's own input: just the output, no grading. */
export async function runOnce(
  lang: ProblemLang,
  source: string,
  stdin: string,
  opts: { requestHost?: string | null }
): Promise<{ unavailable: true } | { crash: string } | { compileError: string } | RawRun> {
  const mode = judgeMode();
  let runner: Runner;
  if (mode === "judge0") {
    const { judge0Runner } = await import("./judge0");
    runner = judge0Runner(lang, source);
  } else if (mode === "local") {
    if (!opts.requestHost || !LOOPBACK.test(opts.requestHost)) return { unavailable: true };
    const { localRunner } = await import("./localTests");
    const r = await localRunner(lang, source);
    if ("crash" in r) return r;
    runner = r;
  } else {
    return { unavailable: true };
  }
  try {
    if (runner.compileError !== undefined) return { compileError: runner.compileError.slice(0, 4_000) };
    const r = await runner.run(stdin);
    if (r.stderr.startsWith("JUDGE:")) return { crash: r.stderr.slice(6) };
    if (r.stderr.startsWith("COMPILE:")) return { compileError: r.stderr.slice(8, 4_008) };
    return { ...r, stdout: r.stdout.slice(0, 20_000), stderr: r.stderr.slice(0, 4_000) };
  } finally {
    await runner.close();
  }
}

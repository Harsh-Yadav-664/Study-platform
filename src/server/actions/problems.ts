"use server";

import { z } from "zod";
import { getProblem, getSolution, PROBLEM_LANGS } from "@/content/problems";
import { runOnce, type TestRun } from "@/server/judge/tests";
import { runExamples, submitSolution } from "@/server/problems";
import { ActionError, requestHost, requireUser, run, type ActionResult } from "./guard";

const codeSchema = z.object({
  id: z.string().min(1).max(80),
  lang: z.enum(PROBLEM_LANGS),
  code: z.string().min(1).max(40_000),
});

const NEEDS_JUDGE = "Running code needs the code judge, which isn't set up on this site yet.";

function known(id: string) {
  const p = getProblem(id);
  if (!p) throw new ActionError("That problem doesn't exist.", "invalid");
  return p;
}

export interface ExampleResult {
  run: TestRun;
}

/** Run: the shown examples only, nothing saved. */
export async function runProblemExamples(input: z.infer<typeof codeSchema>): Promise<ActionResult<TestRun>> {
  return run(async () => {
    await requireUser("problem-run", 15);
    const { id, lang, code } = codeSchema.parse(input);
    known(id);
    const out = await runExamples(id, lang, code, await requestHost());
    if ("unavailable" in out) throw new ActionError(NEEDS_JUDGE, "unavailable");
    if ("crash" in out) throw new ActionError(`The code judge failed: ${out.crash}`, "unavailable");
    return out;
  });
}

export interface SubmitResult {
  run: TestRun;
  firstSolve: boolean;
  failing?: { input: string; expected: string };
}

/** Submit: every hidden test; the result is saved. */
export async function submitProblem(input: z.infer<typeof codeSchema> & { helped: boolean }): Promise<ActionResult<SubmitResult>> {
  return run(async () => {
    const user = await requireUser("problem-submit", 8);
    const { id, lang, code } = codeSchema.parse(input);
    known(id);
    const res = await submitSolution({ userId: user.id, problemId: id, lang, code, helped: Boolean(input.helped), requestHost: await requestHost() });
    if ("unavailable" in res.outcome) throw new ActionError(NEEDS_JUDGE, "unavailable");
    if ("crash" in res.outcome) throw new ActionError(`The code judge failed: ${res.outcome.crash}`, "unavailable");
    return { run: res.outcome, firstSolve: res.firstSolve, failing: res.failing };
  });
}

const customSchema = codeSchema.extend({ stdin: z.string().max(20_000) });

export interface CustomRun {
  status: "ok" | "compile" | "runtime" | "timeout";
  stdout: string;
  stderr: string;
  ms: number;
}

/** Run with the learner's own input. */
export async function runProblemCustom(input: z.infer<typeof customSchema>): Promise<ActionResult<CustomRun>> {
  return run(async () => {
    await requireUser("problem-run", 15);
    const { id, lang, code, stdin } = customSchema.parse(input);
    known(id);
    const out = await runOnce(lang, code, stdin, { requestHost: await requestHost() });
    if ("unavailable" in out) throw new ActionError(NEEDS_JUDGE, "unavailable");
    if ("crash" in out) throw new ActionError(`The code judge failed: ${out.crash}`, "unavailable");
    if ("compileError" in out) return { status: "compile" as const, stdout: "", stderr: out.compileError, ms: 0 };
    const status = out.timeout ? ("timeout" as const) : out.exitCode === 0 ? ("ok" as const) : ("runtime" as const);
    return { status, stdout: out.stdout, stderr: out.stderr, ms: out.ms };
  });
}

/** The explained approach and reference code. Opening it marks later solves as helped (on the client). */
export async function showProblemSolution(input: { id: string }): Promise<ActionResult<{ approach: string; solution: Record<string, string> }>> {
  return run(async () => {
    await requireUser("problem-solution", 30);
    const id = z.string().min(1).max(80).parse(input.id);
    known(id);
    const s = getSolution(id);
    if (!s) throw new ActionError("No solution for this problem yet.", "invalid");
    return s;
  });
}

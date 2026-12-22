"use server";

import { z } from "zod";
import { runProgram } from "@/server/judge/program";
import { ActionError, requestHost, requireUser, run, type ActionResult } from "./guard";

const runSchema = z.object({
  lang: z.enum(["cpp", "java"]),
  code: z.string().min(1).max(20_000),
  stdin: z.string().max(10_000).optional(),
});

export interface ProgramRun {
  status: "ok" | "compile" | "runtime" | "timeout";
  stdout: string;
  /** Compiler or runtime messages, trimmed */
  stderr: string;
}

/**
 * "Run" on a C++ or Java example. Runs only where graded code may run (Judge0, or the local
 * demo on 127.0.0.1); otherwise says that running C++/Java needs the code judge.
 */
export async function runExample(input: z.infer<typeof runSchema>): Promise<ActionResult<ProgramRun>> {
  return run(async () => {
    await requireUser("run-example", 12);
    const { lang, code, stdin } = runSchema.parse(input);
    const out = await runProgram(lang, code, { stdin, requestHost: await requestHost() });
    if ("unavailable" in out) throw new ActionError("Running C++ and Java needs the code judge, which isn't set up on this site yet.", "unavailable");
    if ("crash" in out) throw new ActionError(`The code judge failed: ${out.crash}`, "unavailable");
    if ("timeout" in out) return { status: "timeout" as const, stdout: "", stderr: "" };
    const stderr = out.stderr.trim().slice(0, 4_000);
    if (out.compileError) return { status: "compile" as const, stdout: "", stderr };
    return { status: out.exitCode === 0 ? ("ok" as const) : ("runtime" as const), stdout: out.stdout.slice(0, 16_000), stderr };
  });
}

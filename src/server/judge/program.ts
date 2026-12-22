import type { CodeLang } from "@/content/roadmap/schema";
import { judgeMode } from "./index";

/** What a plain program run gives back: no tests, just its output. */
export type ProgramOutcome =
  | { stdout: string; stderr: string; exitCode: number; compileError: boolean }
  | { timeout: true }
  | { crash: string }
  | { unavailable: true };

export const PROGRAM_TIMEOUT_MS = 5_000;
/** Most output kept from a run, so a runaway print loop can't fill memory. */
export const PROGRAM_OUTPUT_CAP = 64_000;

const LOOPBACK = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i;

/** C++ and Java examples that are only statements get the same wrapper the build uses. */
export function programSource(lang: Exclude<CodeLang, "python">, code: string): string {
  const indent = (s: string, pad: string) => s.split("\n").map((l) => (l ? pad + l : l)).join("\n");
  if (lang === "cpp") {
    return /\bmain\s*\(/.test(code) ? code : `#include <bits/stdc++.h>\nusing namespace std;\nint main() {\n${indent(code, "  ")}\n}\n`;
  }
  return code.includes("static void main")
    ? code
    : "import java.util.*;\nimport java.util.function.*;\nimport java.util.stream.*;\npublic class Main {\n" +
        `  public static void main(String[] args) throws Exception {\n${indent(code, "    ")}\n  }\n}\n`;
}

/**
 * Runs a C++ or Java program. Same rules as graded Python:
 * 1. JUDGE0_URL set          -> Judge0 on its own machine (production).
 * 2. LOGICFORGE_LOCAL_JUDGE=1 -> g++ / java on this machine, only for requests to 127.0.0.1 (local demo).
 * 3. otherwise                -> unavailable: the page says running C++/Java needs the code judge.
 */
export async function runProgram(
  lang: Exclude<CodeLang, "python">,
  code: string,
  opts: { stdin?: string; requestHost?: string | null } = {}
): Promise<ProgramOutcome> {
  const source = programSource(lang, code);
  const mode = judgeMode();
  if (mode === "judge0") {
    const { runJudge0Program } = await import("./judge0");
    return runJudge0Program(lang, source, opts.stdin ?? "");
  }
  if (mode === "local") {
    if (!opts.requestHost || !LOOPBACK.test(opts.requestHost)) return { unavailable: true };
    const { runLocalProgram } = await import("./localProgram");
    return runLocalProgram(lang, source, opts.stdin ?? "");
  }
  return { unavailable: true };
}

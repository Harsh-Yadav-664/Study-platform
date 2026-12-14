import type { HarnessPayload, HarnessResult } from "@/lib/python/harness";
import { runJudge0 } from "./judge0";

export type JudgeMode = "judge0" | "local" | "off";
export type JudgeOutcome = HarnessResult | { timeout: true } | { crash: string } | { unavailable: true };

const LOOPBACK = /^(localhost|127\.0\.0\.1|\[::1\])(:\d+)?$/i;

/**
 * Where graded code runs. Never on the public app server:
 * 1. JUDGE0_URL set          -> Judge0 on its own machine (production).
 * 2. LOGICFORGE_LOCAL_JUDGE=1 -> Pyodide sandbox on this machine, only for local demo/dev on 127.0.0.1.
 * 3. otherwise                -> grading is off (503).
 */
export function judgeMode(): JudgeMode {
  if (process.env.JUDGE0_URL?.trim()) return "judge0";
  const publicHost = Boolean(process.env.VERCEL || process.env.LOGICFORGE_PUBLIC);
  if (process.env.LOGICFORGE_LOCAL_JUDGE === "1" && !publicHost) return "local";
  return "off";
}

export async function runCode(
  payload: HarnessPayload,
  opts: { needsNumpy?: boolean; requestHost?: string | null } = {}
): Promise<JudgeOutcome> {
  const mode = judgeMode();
  if (mode === "judge0") return runJudge0(payload, opts);
  if (mode === "local") {
    // Belt and braces: the local sandbox only answers requests made to this machine.
    if (!opts.requestHost || !LOOPBACK.test(opts.requestHost)) return { unavailable: true };
    const { runLocal } = await import("./local");
    return runLocal(payload, opts);
  }
  return { unavailable: true };
}

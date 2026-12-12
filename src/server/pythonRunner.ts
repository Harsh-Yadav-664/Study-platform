import fs from "node:fs";
import path from "node:path";
import vm from "node:vm";
import { spawnSync } from "node:child_process";
import { AstRules, ChallengeTestCase, ExecutionResult } from "@/types/learning";

const SERVER_EXECUTION_TIMEOUT_MS = 5000;

let cachedHarness: string | null = null;

function getPythonHarness(): string {
  if (cachedHarness) return cachedHarness;
  const workerPath = path.join(process.cwd(), "public/workers/pyodide.worker.js");
  const workerSrc = fs.readFileSync(workerPath, "utf8");
  const match = workerSrc.match(/const PYTHON_HARNESS = (`[\s\S]*?`);/);
  if (!match) {
    throw new Error("Could not load PYTHON_HARNESS from worker");
  }
  cachedHarness = vm.runInNewContext(match[1]) as string;
  return cachedHarness;
}

/**
 * Executes user Python code on the server against ALL tests (including hidden tests)
 * with a strict 5-second timeout. Hidden test code is NEVER returned to callers.
 */
export async function gradePythonOnServer(params: {
  code: string;
  astRules?: AstRules;
  tests: ChallengeTestCase[];
}): Promise<ExecutionResult & { runner: "judge0" | "local-python" | "unavailable" }> {
  const judge0Url = process.env.JUDGE0_URL;

  if (judge0Url) {
    return gradeViaJudge0(judge0Url, params);
  }

  return gradeViaLocalPython(params);
}

function sanitizeResultForClient(
  raw: ExecutionResult,
  tests: ChallengeTestCase[]
): ExecutionResult {
  const hiddenIds = new Set(tests.filter((t) => t.isHidden).map((t) => t.id));
  return {
    ...raw,
    testResults: raw.testResults.map((tr) => {
      if (!hiddenIds.has(tr.id)) return tr;
      return {
        ...tr,
        isHidden: true,
        // Never leak hidden assertion details or raw locals back to browser
        error: tr.passed
          ? undefined
          : {
              type: tr.error?.type || "AssertionError",
              rawMessage: "Hidden verification case failed",
              line: null,
              plainEnglish: tr.error?.plainEnglish || "A hidden edge-case check failed.",
              suggestion:
                tr.failureHint ||
                "Re-check boundary conditions, empty inputs, invalid values, and immutability.",
            },
      };
    }),
  };
}

function gradeViaLocalPython(params: {
  code: string;
  astRules?: AstRules;
  tests: ChallengeTestCase[];
}): ExecutionResult & { runner: "local-python" | "unavailable" } {
  const harness = getPythonHarness();
  const driver = `
import json, sys
${harness}
payload = json.loads(sys.stdin.read())
print(_lf_execute(payload["code"], json.dumps(payload["rules"]), json.dumps(payload["tests"])))
`;

  const inputJson = JSON.stringify({
    code: params.code,
    rules: params.astRules ?? {},
    tests: params.tests,
  });

  for (const bin of ["python", "python3"]) {
    const proc = spawnSync(/*turbopackIgnore: true*/ bin, ["-E", "-c", driver], {
      input: inputJson,
      encoding: "utf8",
      timeout: SERVER_EXECUTION_TIMEOUT_MS,
      maxBuffer: 2 * 1024 * 1024,
      env: {
        NODE_ENV: process.env.NODE_ENV ?? "production",
        PATH: process.env.PATH ?? "",
        SYSTEMROOT: process.env.SYSTEMROOT ?? "",
        APPDATA: process.env.APPDATA ?? "",
        LOCALAPPDATA: process.env.LOCALAPPDATA ?? "",
        TEMP: process.env.TEMP ?? "",
        TMP: process.env.TMP ?? "",
        PYTHONDONTWRITEBYTECODE: "1",
      },
    });

    if (proc.error && (proc.error as NodeJS.ErrnoException).code === "ENOENT") {
      continue;
    }

    if (proc.error && (proc.error as NodeJS.ErrnoException).code === "ETIMEDOUT") {
      return {
        runner: "local-python",
        ok: false,
        stdout: "",
        stderr: "",
        runtimeError: {
          type: "TimeoutError",
          rawMessage: "Exceeded 5s execution limit",
          line: null,
          plainEnglish: "Your code took more than 5 seconds and was stopped automatically.",
          suggestion: "Check for an infinite while/for loop or slow O(n²) brute-force scan.",
        },
        astWarnings: [],
        testResults: [],
        passedCount: 0,
        totalCount: params.tests.length,
        durationMs: SERVER_EXECUTION_TIMEOUT_MS,
      };
    }

    if (proc.status === 0 && proc.stdout.trim()) {
      const parsed = JSON.parse(proc.stdout.trim()) as ExecutionResult;
      return {
        runner: "local-python",
        ...sanitizeResultForClient(parsed, params.tests),
      };
    }
  }

  return {
    runner: "unavailable",
    ok: false,
    stdout: "",
    stderr: "Server Python runner not found in this environment.",
    astWarnings: [],
    testResults: [],
    passedCount: 0,
    totalCount: params.tests.length,
    durationMs: 0,
  };
}

async function gradeViaJudge0(
  judge0BaseUrl: string,
  params: {
    code: string;
    astRules?: AstRules;
    tests: ChallengeTestCase[];
  }
): Promise<ExecutionResult & { runner: "judge0" | "unavailable" }> {
  try {
    const harness = getPythonHarness();
    const runnerScript = `
import json
${harness}
_CODE = ${JSON.stringify(params.code)}
_RULES = ${JSON.stringify(JSON.stringify(params.astRules ?? {}))}
_TESTS = ${JSON.stringify(JSON.stringify(params.tests))}
print(_lf_execute(_CODE, _RULES, _TESTS))
`;
    const headers: Record<string, string> = { "Content-Type": "application/json" };
    if (process.env.JUDGE0_AUTH_TOKEN) {
      headers["X-Auth-Token"] = process.env.JUDGE0_AUTH_TOKEN;
    }

    const resp = await fetch(
      `${judge0BaseUrl.replace(/\/$/, "")}/submissions?base64_encoded=false&wait=true`,
      {
        method: "POST",
        headers,
        body: JSON.stringify({
          language_id: Number(process.env.JUDGE0_PYTHON_LANG_ID || 71),
          source_code: runnerScript,
          cpu_time_limit: 5,
          wall_time_limit: 8,
        }),
        signal: AbortSignal.timeout(12_000),
      }
    );

    if (!resp.ok) {
      return {
        runner: "unavailable",
        ok: false,
        stdout: "",
        stderr: `Judge0 HTTP ${resp.status}`,
        astWarnings: [],
        testResults: [],
        passedCount: 0,
        totalCount: params.tests.length,
        durationMs: 0,
      };
    }

    const data = (await resp.json()) as { stdout?: string; stderr?: string };
    if (!data.stdout) {
      return {
        runner: "unavailable",
        ok: false,
        stdout: "",
        stderr: data.stderr || "Empty Judge0 output",
        astWarnings: [],
        testResults: [],
        passedCount: 0,
        totalCount: params.tests.length,
        durationMs: 0,
      };
    }

    const parsed = JSON.parse(data.stdout.trim()) as ExecutionResult;
    return {
      runner: "judge0",
      ...sanitizeResultForClient(parsed, params.tests),
    };
  } catch {
    return {
      runner: "unavailable",
      ok: false,
      stdout: "",
      stderr: "Judge0 connection error",
      astWarnings: [],
      testResults: [],
      passedCount: 0,
      totalCount: params.tests.length,
      durationMs: 0,
    };
  }
}

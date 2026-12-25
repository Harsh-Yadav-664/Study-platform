import { buildHarnessProgram, parseHarnessOutput, type HarnessPayload, type HarnessResult } from "@/lib/python/harness";

/**
 * Judge0 client (https://github.com/judge0/judge0). Self-host it on its own VM;
 * never on the app server. Configure JUDGE0_URL and JUDGE0_AUTH_TOKEN.
 */
export async function runJudge0(
  payload: HarnessPayload,
  opts: { needsNumpy?: boolean } = {}
): Promise<HarnessResult | { timeout: true } | { crash: string }> {
  const base = process.env.JUDGE0_URL!.replace(/\/+$/, "");
  const languageId = Number(
    opts.needsNumpy ? process.env.JUDGE0_ML_LANGUAGE_ID : process.env.JUDGE0_PYTHON_LANGUAGE_ID || 71
  );
  if (!languageId) return { crash: "This exercise needs numpy, and JUDGE0_ML_LANGUAGE_ID is not set." };
  const source = Buffer.from(buildHarnessProgram(payload)).toString("base64");
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (process.env.JUDGE0_AUTH_TOKEN) headers["X-Auth-Token"] = process.env.JUDGE0_AUTH_TOKEN;

  const controller = new AbortController();
  const abort = setTimeout(() => controller.abort(), 20_000);
  try {
    const resp = await fetch(`${base}/submissions?base64_encoded=true&wait=true`, {
      method: "POST",
      headers,
      signal: controller.signal,
      body: JSON.stringify({
        source_code: source,
        language_id: languageId,
        cpu_time_limit: 5,
        wall_time_limit: 8,
        memory_limit: 256000,
        enable_network: false,
      }),
    });
    if (!resp.ok) return { crash: `Judge0 HTTP ${resp.status}` };
    const data = (await resp.json()) as { stdout?: string | null; status?: { id: number; description: string } };
    if (data.status?.id === 5) return { timeout: true }; // Time Limit Exceeded
    const stdout = data.stdout ? Buffer.from(data.stdout, "base64").toString("utf8") : "";
    const parsed = parseHarnessOutput(stdout);
    return parsed ?? { crash: data.status?.description ?? "No result from Judge0" };
  } catch (e) {
    return { crash: e instanceof Error && e.name === "AbortError" ? "Judge0 timed out" : "Judge0 unreachable" };
  } finally {
    clearTimeout(abort);
  }
}

/** Judge0 language ids: C++ (GCC) and Java (OpenJDK). Override per installation. */
function programLanguageId(lang: "cpp" | "java"): number {
  return lang === "cpp" ? Number(process.env.JUDGE0_CPP_LANGUAGE_ID || 54) : Number(process.env.JUDGE0_JAVA_LANGUAGE_ID || 62);
}

/** A plain C++ or Java program on Judge0: its output, no tests. */
export async function runJudge0Program(lang: "cpp" | "java", source: string, stdin: string): Promise<import("./program").ProgramOutcome> {
  const base = process.env.JUDGE0_URL!.replace(/\/+$/, "");
  const headers: Record<string, string> = { "Content-Type": "application/json" };
  if (process.env.JUDGE0_AUTH_TOKEN) headers["X-Auth-Token"] = process.env.JUDGE0_AUTH_TOKEN;
  const controller = new AbortController();
  const abort = setTimeout(() => controller.abort(), 30_000);
  const b64 = (s: string) => Buffer.from(s).toString("base64");
  const unb64 = (s?: string | null) => (s ? Buffer.from(s, "base64").toString("utf8") : "");
  try {
    const resp = await fetch(`${base}/submissions?base64_encoded=true&wait=true`, {
      method: "POST",
      headers,
      signal: controller.signal,
      body: JSON.stringify({
        source_code: b64(source),
        language_id: programLanguageId(lang),
        stdin: b64(stdin),
        cpu_time_limit: 5,
        wall_time_limit: 10,
        memory_limit: 256000,
        enable_network: false,
      }),
    });
    if (!resp.ok) return { crash: `Judge0 HTTP ${resp.status}` };
    const data = (await resp.json()) as {
      stdout?: string | null;
      stderr?: string | null;
      compile_output?: string | null;
      exit_code?: number | null;
      status?: { id: number; description: string };
    };
    const id = data.status?.id ?? 0;
    if (id === 5) return { timeout: true };
    if (id === 6) return { stdout: "", stderr: unb64(data.compile_output), exitCode: 1, compileError: true };
    if (id === 13 || id === 14) return { crash: data.status?.description ?? "Judge0 error" };
    return { stdout: unb64(data.stdout), stderr: unb64(data.stderr), exitCode: data.exit_code ?? (id === 3 ? 0 : 1), compileError: false };
  } catch (e) {
    return { crash: e instanceof Error && e.name === "AbortError" ? "Judge0 timed out" : "Judge0 unreachable" };
  } finally {
    clearTimeout(abort);
  }
}

/** Judge0 language id for problem-bank programs. Python uses the same id as graded Python. */
function testLanguageId(lang: "python" | "cpp" | "java"): number {
  return lang === "python" ? Number(process.env.JUDGE0_PYTHON_LANGUAGE_ID || 71) : programLanguageId(lang);
}

/**
 * Problem-bank runner on Judge0: one submission per test (Judge0 compiles inside each), with
 * per-language time limits. A compile error on the first test is reported as such.
 */
export function judge0Runner(lang: "python" | "cpp" | "java", source: string): import("./tests").Runner {
  const limitS = lang === "cpp" ? 2 : 4;
  return {
    async run(stdin: string) {
      const t = Date.now();
      const base = process.env.JUDGE0_URL!.replace(/\/+$/, "");
      const headers: Record<string, string> = { "Content-Type": "application/json" };
      if (process.env.JUDGE0_AUTH_TOKEN) headers["X-Auth-Token"] = process.env.JUDGE0_AUTH_TOKEN;
      const controller = new AbortController();
      const abort = setTimeout(() => controller.abort(), 40_000);
      const b64 = (s: string) => Buffer.from(s).toString("base64");
      const unb64 = (s?: string | null) => (s ? Buffer.from(s, "base64").toString("utf8") : "");
      try {
        const resp = await fetch(`${base}/submissions?base64_encoded=true&wait=true`, {
          method: "POST",
          headers,
          signal: controller.signal,
          body: JSON.stringify({
            source_code: b64(source),
            language_id: testLanguageId(lang),
            stdin: b64(stdin),
            cpu_time_limit: limitS,
            wall_time_limit: limitS * 3,
            memory_limit: 512000,
            stack_limit: 256000,
            enable_network: false,
          }),
        });
        if (!resp.ok) return { stdout: "", stderr: `JUDGE:Judge0 HTTP ${resp.status}`, exitCode: -1, timeout: false, ms: 0 };
        const data = (await resp.json()) as {
          stdout?: string | null;
          stderr?: string | null;
          compile_output?: string | null;
          exit_code?: number | null;
          time?: string | null;
          status?: { id: number; description: string };
        };
        const id = data.status?.id ?? 0;
        const ms = data.time ? Math.round(Number(data.time) * 1000) : Date.now() - t;
        if (id === 6) return { stdout: "", stderr: "COMPILE:" + unb64(data.compile_output), exitCode: 1, timeout: false, ms };
        if (id === 13 || id === 14) return { stdout: "", stderr: `JUDGE:${data.status?.description ?? "Judge0 error"}`, exitCode: -1, timeout: false, ms };
        return {
          stdout: unb64(data.stdout),
          stderr: unb64(data.stderr),
          exitCode: id === 5 ? 1 : (data.exit_code ?? (id === 3 ? 0 : 1)),
          timeout: id === 5,
          ms,
        };
      } catch (e) {
        const msg = e instanceof Error && e.name === "AbortError" ? "Judge0 timed out" : "Judge0 unreachable";
        return { stdout: "", stderr: `JUDGE:${msg}`, exitCode: -1, timeout: false, ms: 0 };
      } finally {
        clearTimeout(abort);
      }
    },
    async close() {},
  };
}

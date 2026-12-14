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

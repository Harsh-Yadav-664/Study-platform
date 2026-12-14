import path from "node:path";
import { Worker } from "node:worker_threads";
import { PYTHON_HARNESS, type HarnessPayload, type HarnessResult } from "@/lib/python/harness";

/** Learner code gets this long once it starts running (AGENTS.md: kill Pyodide runs after 5s). */
export const RUN_TIMEOUT_MS = 5_000;
const BOOT_TIMEOUT_MS = 60_000;

type Warm = { worker: Worker; ready: Promise<void> };
const g = globalThis as unknown as { __lfWarm?: Warm };

function spawn(): Warm {
  const worker = new Worker(path.join(process.cwd(), "src/server/judge/pyodide-worker.mjs"), {
    env: {}, // no server secrets inside the sandbox
    resourceLimits: { maxOldGenerationSizeMb: 384 },
    stdout: true,
    stderr: true,
  });
  worker.unref();
  const ready = new Promise<void>((resolve, reject) => {
    const t = setTimeout(() => reject(new Error("Python sandbox took too long to start")), BOOT_TIMEOUT_MS);
    worker.once("message", (m) => {
      clearTimeout(t);
      if (m?.type === "ready") resolve();
      else reject(new Error("Python sandbox failed to start"));
    });
    worker.once("error", (e) => {
      clearTimeout(t);
      reject(e);
    });
  });
  ready.catch(() => undefined);
  return { worker, ready };
}

/** Pre-start a sandbox so the first submission is quick. */
export function warmLocalJudge(): void {
  if (!g.__lfWarm) g.__lfWarm = spawn();
}

function takeWarm(): Warm {
  const warm = g.__lfWarm ?? spawn();
  // Every run gets a fresh interpreter: start the next one now, in the background.
  g.__lfWarm = spawn();
  return warm;
}

export async function runLocal(payload: HarnessPayload, opts: { needsNumpy?: boolean } = {}): Promise<HarnessResult | { timeout: true } | { crash: string }> {
  const { worker, ready } = takeWarm();
  try {
    await ready;
  } catch (e) {
    void worker.terminate();
    return { crash: e instanceof Error ? e.message : "sandbox failed to start" };
  }
  return new Promise((resolve) => {
    let timer: NodeJS.Timeout | undefined;
    const finish = (v: HarnessResult | { timeout: true } | { crash: string }) => {
      if (timer) clearTimeout(timer);
      worker.removeAllListeners("message");
      void worker.terminate();
      resolve(v);
    };
    worker.on("message", (m) => {
      if (m?.type === "started") {
        timer = setTimeout(() => finish({ timeout: true }), RUN_TIMEOUT_MS);
      } else if (m?.type === "done") {
        try {
          finish(JSON.parse(m.json) as HarnessResult);
        } catch {
          finish({ crash: "unreadable result" });
        }
      } else if (m?.type === "error") {
        finish({ crash: String(m.message) });
      }
    });
    worker.once("error", (e) => finish({ crash: e.message }));
    // Package download (numpy) happens before "started"; cap the whole thing too.
    setTimeout(() => finish({ timeout: true }), BOOT_TIMEOUT_MS).unref();
    worker.postMessage({ harness: PYTHON_HARNESS, payload: JSON.stringify(payload), needsNumpy: Boolean(opts.needsNumpy) });
  });
}

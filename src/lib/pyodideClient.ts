"use client";

import { PYTHON_HARNESS, type HarnessResult } from "@/lib/python/harness";
import { MAX_TRACE_STEPS, TRACE_HARNESS, type TraceResult } from "@/lib/python/trace";

export const BROWSER_RUN_TIMEOUT_MS = 5_000;

export type BrowserRunOutcome =
  | { kind: "result"; result: HarnessResult }
  | { kind: "timeout" }
  | { kind: "error"; message: string };

let worker: Worker | null = null;
let seq = 0;

function getWorker(): Worker {
  if (!worker) worker = new Worker("/workers/pyodide.worker.js");
  return worker;
}

/** Start downloading Python in the background (call when a code exercise opens). */
export function warmBrowserPython(): void {
  if (typeof window !== "undefined") getWorker();
}

/**
 * Runs code against visible tests in the browser. Killed after 5 seconds of running
 * (a fresh worker is created next time). Never used for grading.
 */
export function runInBrowser(
  code: string,
  tests: { name: string; code: string }[],
  needsNumpy = false
): Promise<BrowserRunOutcome> {
  const w = getWorker();
  const id = ++seq;
  return new Promise((resolve) => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (o: BrowserRunOutcome, kill = false) => {
      if (timer) clearTimeout(timer);
      clearTimeout(bootTimer);
      w.removeEventListener("message", onMsg);
      if (kill) {
        w.terminate();
        worker = null;
      }
      resolve(o);
    };
    const bootTimer = setTimeout(
      () => finish({ kind: "error", message: "Python took too long to load. Check your connection." }, true),
      60_000
    );
    const onMsg = (e: MessageEvent) => {
      const m = e.data;
      if (m?.type === "boot-error") return finish({ kind: "error", message: "Couldn't load Python in your browser." }, true);
      if (m?.id !== id) return;
      if (m.type === "started") timer = setTimeout(() => finish({ kind: "timeout" }, true), BROWSER_RUN_TIMEOUT_MS);
      else if (m.type === "done") finish({ kind: "result", result: JSON.parse(m.json) as HarnessResult });
      else if (m.type === "error") finish({ kind: "error", message: String(m.message) });
    };
    w.addEventListener("message", onMsg);
    w.postMessage({
      id,
      harness: PYTHON_HARNESS,
      payload: JSON.stringify({ code, tests: tests.map((t) => ({ ...t, hidden: false })) }),
      needsNumpy,
    });
  });
}

export type TraceOutcome = { kind: "result"; result: TraceResult } | { kind: "timeout" } | { kind: "error"; message: string };

/**
 * Runs code under the visualiser's tracer in the browser and returns every step.
 * Same worker and the same 5-second kill as runInBrowser. Never used for grading.
 */
export function traceInBrowser(code: string): Promise<TraceOutcome> {
  const w = getWorker();
  const id = ++seq;
  return new Promise((resolve) => {
    let timer: ReturnType<typeof setTimeout> | undefined;
    const finish = (o: TraceOutcome, kill = false) => {
      if (timer) clearTimeout(timer);
      clearTimeout(bootTimer);
      w.removeEventListener("message", onMsg);
      if (kill) {
        w.terminate();
        worker = null;
      }
      resolve(o);
    };
    const bootTimer = setTimeout(
      () => finish({ kind: "error", message: "Python took too long to load. Check your connection." }, true),
      60_000
    );
    const onMsg = (e: MessageEvent) => {
      const m = e.data;
      if (m?.type === "boot-error") return finish({ kind: "error", message: "Couldn't load Python in your browser." }, true);
      if (m?.id !== id) return;
      if (m.type === "started") timer = setTimeout(() => finish({ kind: "timeout" }, true), BROWSER_RUN_TIMEOUT_MS);
      else if (m.type === "done") finish({ kind: "result", result: JSON.parse(m.json) as TraceResult });
      else if (m.type === "error") finish({ kind: "error", message: String(m.message) });
    };
    w.addEventListener("message", onMsg);
    w.postMessage({ id, mode: "trace", harness: TRACE_HARNESS, payload: JSON.stringify({ code, max: MAX_TRACE_STEPS }) });
  });
}

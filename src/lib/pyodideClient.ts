"use client";

import { AstRules, AstWarning, ChallengeTestCase, ExecutionResult, FriendlyError } from "@/types/learning";

export type RuntimeStatus = "idle" | "loading-runtime" | "loading-numpy" | "ready" | "error";

interface PendingRequest {
  resolve: (value: unknown) => void;
  reject: (reason?: unknown) => void;
}

class PyodideSandboxClient {
  private worker: Worker | null = null;
  private reqId = 0;
  private pending = new Map<number, PendingRequest>();
  private statusListeners = new Set<(status: RuntimeStatus, msg: string) => void>();
  private currentStatus: RuntimeStatus = "idle";
  private currentMsg = "Python sandbox will boot on first run";

  private ensureWorker(): Worker {
    if (typeof window === "undefined") {
      throw new Error("Pyodide worker can only run in the browser");
    }
    if (!this.worker) {
      this.worker = new Worker("/workers/pyodide.worker.js", { type: "module" });
      this.worker.onmessage = (event) => {
        const data = event.data;
        if (data.type === "status") {
          this.currentStatus = data.status;
          this.currentMsg = data.message;
          this.statusListeners.forEach((cb) => cb(data.status, data.message));
          return;
        }
        const pending = this.pending.get(data.id);
        if (!pending) return;
        this.pending.delete(data.id);
        if (data.type === "worker_error") {
          this.currentStatus = "error";
          this.currentMsg = data.error;
          this.statusListeners.forEach((cb) => cb("error", data.error));
          pending.reject(new Error(data.error));
        } else {
          pending.resolve(data.payload);
        }
      };
      this.worker.onerror = (err) => {
        this.currentStatus = "error";
        this.currentMsg = err.message || "Worker crashed";
        this.statusListeners.forEach((cb) => cb("error", this.currentMsg));
        this.pending.forEach((p) => p.reject(new Error(this.currentMsg)));
        this.pending.clear();
      };
    }
    return this.worker;
  }

  subscribeStatus(listener: (status: RuntimeStatus, msg: string) => void): () => void {
    this.statusListeners.add(listener);
    listener(this.currentStatus, this.currentMsg);
    return () => {
      this.statusListeners.delete(listener);
    };
  }

  async analyze(
    code: string,
    rules?: AstRules,
    requiresNumpy = false
  ): Promise<{ syntaxError: FriendlyError | null; warnings: AstWarning[] }> {
    const worker = this.ensureWorker();
    const id = ++this.reqId;
    return new Promise((resolve, reject) => {
      this.pending.set(id, {
        resolve: resolve as (v: unknown) => void,
        reject,
      });
      worker.postMessage({ id, action: "analyze", code, rules: rules ?? {}, requiresNumpy });
    });
  }

  async execute(
    code: string,
    rules: AstRules | undefined,
    tests: ChallengeTestCase[],
    requiresNumpy = false
  ): Promise<ExecutionResult> {
    const worker = this.ensureWorker();
    const id = ++this.reqId;
    return new Promise((resolve, reject) => {
      this.pending.set(id, {
        resolve: resolve as (v: unknown) => void,
        reject,
      });
      worker.postMessage({
        id,
        action: "execute",
        code,
        rules: rules ?? {},
        tests,
        requiresNumpy,
      });
    });
  }

  resetWorker() {
    if (this.worker) {
      this.worker.terminate();
      this.worker = null;
    }
    this.pending.forEach((p) => p.reject(new Error("Execution stopped by user")));
    this.pending.clear();
    this.currentStatus = "idle";
    this.currentMsg = "Sandbox reset cleanly";
    this.statusListeners.forEach((cb) => cb("idle", this.currentMsg));
  }
}

export const pyodideClient = new PyodideSandboxClient();

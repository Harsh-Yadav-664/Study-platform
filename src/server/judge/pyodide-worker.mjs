// Local demo judge: runs ONE learner submission inside Pyodide (Python compiled to WebAssembly)
// in a Node worker thread, then the parent throws this worker away.
// Started with an empty environment, so learner code can't read server secrets.
// Only used by `npm run demo` / `npm run dev` on 127.0.0.1. Production uses Judge0.
import { parentPort } from "node:worker_threads";
import { loadPyodide } from "pyodide";

const py = await loadPyodide({ stdout: () => {}, stderr: () => {} });
let harnessLoaded = false;

parentPort.on("message", async (msg) => {
  try {
    if (!harnessLoaded) {
      py.runPython(msg.harness);
      harnessLoaded = true;
    }
    if (msg.needsNumpy) await py.loadPackage(["numpy", "pandas"], { messageCallback: () => {} });
    parentPort.postMessage({ type: "started" });
    const main = py.globals.get("__lf_main");
    const json = main(msg.payload);
    main.destroy?.();
    parentPort.postMessage({ type: "done", json });
  } catch (err) {
    parentPort.postMessage({ type: "error", message: String(err?.message ?? err).slice(0, 500) });
  }
});

parentPort.postMessage({ type: "ready" });

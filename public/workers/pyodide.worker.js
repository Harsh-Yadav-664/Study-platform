/* LogicForge browser runner: runs the learner's code against the VISIBLE tests only,
   so they can try things fast, and runs the step-through visualiser (mode "trace").
   Grading (hidden tests) always happens on the server.
   The page kills this worker if a run takes more than 5 seconds. */
const PYODIDE_VERSION = "0.29.5";
const BASE = `https://cdn.jsdelivr.net/pyodide/v${PYODIDE_VERSION}/full/`;

importScripts(`${BASE}pyodide.js`);

let pyodideReady = null;
let harnessLoaded = false;
let traceLoaded = false;

function boot() {
  if (!pyodideReady) {
    pyodideReady = self.loadPyodide({ indexURL: BASE, stdout: () => {}, stderr: () => {} });
  }
  return pyodideReady;
}

self.onmessage = async (event) => {
  const { id, harness, payload, needsNumpy, mode } = event.data || {};
  try {
    const py = await boot();
    if (mode === "trace") {
      /* The visualiser: run under sys.settrace and send back every step. */
      if (!traceLoaded) {
        py.runPython(harness);
        traceLoaded = true;
      }
      self.postMessage({ id, type: "started" });
      const trace = py.globals.get("__lf_trace");
      const json = trace(payload);
      if (trace.destroy) trace.destroy();
      self.postMessage({ id, type: "done", json });
      return;
    }
    if (!harnessLoaded) {
      py.runPython(harness);
      harnessLoaded = true;
    }
    if (needsNumpy) await py.loadPackage(["numpy", "pandas"]);
    self.postMessage({ id, type: "started" });
    const main = py.globals.get("__lf_main");
    const json = main(payload);
    if (main.destroy) main.destroy();
    self.postMessage({ id, type: "done", json });
  } catch (err) {
    self.postMessage({ id, type: "error", message: String((err && err.message) || err).slice(0, 500) });
  }
};

boot().then(
  () => self.postMessage({ type: "ready" }),
  (err) => self.postMessage({ type: "boot-error", message: String(err) })
);

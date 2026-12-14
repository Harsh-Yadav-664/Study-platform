/**
 * The one Python test harness, shared by every runner:
 *  - the browser Pyodide worker ("Run" button, visible tests only),
 *  - the local demo judge (Pyodide in a Node worker thread),
 *  - Judge0 in production,
 *  - scripts/validate-content.ts (CPython).
 *
 * It contains no answers or tests; those are passed in as a payload at run time.
 * Output is one line: __LF__{json}.
 */

export interface HarnessTest {
  name: string;
  code: string;
  hidden: boolean;
}

export interface HarnessPayload {
  code: string;
  tests: HarnessTest[];
}

export interface HarnessTestResult {
  name: string;
  hidden: boolean;
  passed: boolean;
  error?: string;
  message?: string;
}

export interface HarnessResult {
  /** True when the code loaded and every test passed */
  ok: boolean;
  /** "load" if the learner code itself failed before tests ran */
  phase: "load" | "tests";
  stdout: string;
  error: { type: string; message: string; line: number | null } | null;
  tests: HarnessTestResult[];
}

export const RESULT_MARKER = "__LF__";

export const PYTHON_HARNESS = String.raw`
import sys as __lf_sys, io as __lf_io, json as __lf_json, traceback as __lf_tb, contextlib as __lf_ctx

def __lf_lock_host():
    # Inside Pyodide, stop learner code from reaching the JavaScript host.
    if __lf_sys.platform == "emscripten":
        for __m in ("js", "pyodide", "pyodide.code", "pyodide.ffi", "pyodide.http", "pyodide_js", "_pyodide", "_pyodide_core", "micropip"):
            __lf_sys.modules[__m] = None

def __lf_line(exc, filename):
    for frame in reversed(__lf_tb.extract_tb(exc.__traceback__)):
        if frame.filename == filename:
            return frame.lineno
    return getattr(exc, "lineno", None) if isinstance(exc, SyntaxError) else None

def __lf_main(payload_json):
    payload = __lf_json.loads(payload_json)
    out = __lf_io.StringIO()
    res = {"ok": False, "phase": "load", "stdout": "", "error": None, "tests": []}
    ns = {"__name__": "__learner__", "__builtins__": __builtins__}
    try:
        compiled = compile(payload["code"], "main.py", "exec")
    except SyntaxError as e:
        res["error"] = {"type": type(e).__name__, "message": str(e.msg), "line": e.lineno}
        return __lf_json.dumps(res)
    __lf_lock_host()
    try:
        with __lf_ctx.redirect_stdout(out):
            exec(compiled, ns)
    except BaseException as e:
        res["error"] = {"type": type(e).__name__, "message": str(e)[:300], "line": __lf_line(e, "main.py")}
        res["stdout"] = out.getvalue()[-4000:]
        return __lf_json.dumps(res)
    res["phase"] = "tests"
    for t in payload["tests"]:
        entry = {"name": t["name"], "hidden": bool(t["hidden"]), "passed": False}
        try:
            with __lf_ctx.redirect_stdout(__lf_io.StringIO()):
                exec(compile(t["code"], "test.py", "exec"), dict(ns))
            entry["passed"] = True
        except AssertionError as e:
            entry["error"] = "AssertionError"
            entry["message"] = str(e)[:200]
        except BaseException as e:
            entry["error"] = type(e).__name__
            entry["message"] = str(e)[:200]
        res["tests"].append(entry)
    res["stdout"] = out.getvalue()[-4000:]
    res["ok"] = len(res["tests"]) > 0 and all(t["passed"] for t in res["tests"])
    return __lf_json.dumps(res)
`;

/** A complete Python program for runners that take source text (Judge0, CPython). */
export function buildHarnessProgram(payload: HarnessPayload): string {
  return `${PYTHON_HARNESS}\nprint(${JSON.stringify(RESULT_MARKER)} + __lf_main(${JSON.stringify(JSON.stringify(payload))}))\n`;
}

/** Finds and parses the result line. Returns null if the program never printed one. */
export function parseHarnessOutput(stdout: string): HarnessResult | null {
  const line = stdout
    .split("\n")
    .reverse()
    .find((l) => l.startsWith(RESULT_MARKER));
  if (!line) return null;
  try {
    return JSON.parse(line.slice(RESULT_MARKER.length)) as HarnessResult;
  } catch {
    return null;
  }
}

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

/** A pattern the harness spotted in the learner's code (deterministic, no AI). See src/lib/diagnosis.ts. */
export interface HarnessDiagnosis {
  tag: string;
  line: number | null;
  /** The name involved, e.g. the function or variable */
  detail: string;
}

export interface HarnessResult {
  /** True when the code loaded and every test passed */
  ok: boolean;
  /** "load" if the learner code itself failed before tests ran */
  phase: "load" | "tests";
  stdout: string;
  error: { type: string; message: string; line: number | null } | null;
  tests: HarnessTestResult[];
  /** Only when the code failed: patterns found by reading the code's syntax tree. Older runners leave it out. */
  diagnosis?: HarnessDiagnosis[];
  /** Top-level function and class names the learner defined (for "wrong name" checks). */
  defined?: string[];
}

export const RESULT_MARKER = "__LF__";

export const PYTHON_HARNESS = String.raw`
import sys as __lf_sys, io as __lf_io, json as __lf_json, traceback as __lf_tb, contextlib as __lf_ctx, ast as __lf_ast

__LF_BUILTINS = {"list", "dict", "str", "int", "float", "set", "tuple", "sum", "max", "min", "len", "input",
                 "id", "type", "sorted", "range", "map", "filter", "zip", "print", "any", "all", "abs", "round", "next", "iter"}

def __lf_diagnose(tree):
    """Read the code's syntax tree (never runs it) and name common slips. Advice only: grading is the tests."""
    A = __lf_ast
    out = []
    def add(tag, node, detail=""):
        if len(out) < 8 and not any(o["tag"] == tag and o["detail"] == detail for o in out):
            out.append({"tag": tag, "line": getattr(node, "lineno", None), "detail": str(detail)[:60]})
    def names_in(node):
        return {n.id for n in A.walk(node) if isinstance(n, A.Name)}
    top_level = {id(n) for n in tree.body}
    for node in A.walk(tree):
        if isinstance(node, (A.FunctionDef, A.AsyncFunctionDef)):
            args = node.args
            for d in list(args.defaults) + [x for x in args.kw_defaults if x is not None]:
                if isinstance(d, (A.List, A.Dict, A.Set)) or (
                    isinstance(d, A.Call) and isinstance(d.func, A.Name) and d.func.id in ("list", "dict", "set") and not d.args
                ):
                    add("mutable-default", d, node.name)
            for a in args.args + args.kwonlyargs:
                if a.arg in __LF_BUILTINS:
                    add("shadowed-builtin", a, a.arg)
            inner = [n for n in A.walk(node) if n is not node]
            returns = [n for n in inner if isinstance(n, A.Return) and n.value is not None]
            yields = any(isinstance(n, (A.Yield, A.YieldFrom)) for n in inner)
            prints = any(isinstance(n, A.Call) and isinstance(n.func, A.Name) and n.func.id == "print" for n in inner)
            if id(node) not in top_level:
                continue
            if not returns and not yields and not node.name.startswith("__"):
                add("print-not-return" if prints else "missing-return", node, node.name)
            has_params = bool(args.args or args.kwonlyargs or args.vararg)
            if has_params and returns and all(
                isinstance(r.value, A.Constant) and r.value.value is not None and not isinstance(r.value.value, bool) for r in returns
            ):
                add("hardcoded-answer", returns[0], node.name)
        if isinstance(node, A.Assign) and isinstance(node.value, A.Constant) and node.value.value == 0 and not isinstance(node.value.value, bool):
            for t in node.targets:
                if isinstance(t, A.Name) and any(k in t.id.lower() for k in ("max", "min", "best", "largest", "smallest", "biggest", "highest", "lowest", "top")):
                    add("init-zero-extreme", node, t.id)
        if isinstance(node, (A.Assign, A.AnnAssign)):
            targets = node.targets if isinstance(node, A.Assign) else [node.target]
            for t in targets:
                if isinstance(t, A.Name) and t.id in __LF_BUILTINS:
                    add("shadowed-builtin", node, t.id)
        if isinstance(node, A.Call) and isinstance(node.func, A.Name) and node.func.id == "range" and node.args:
            last = node.args[0] if len(node.args) == 1 else node.args[1]
            if (isinstance(last, A.BinOp) and isinstance(last.op, A.Add) and isinstance(last.left, A.Call)
                    and isinstance(last.left.func, A.Name) and last.left.func.id == "len"
                    and isinstance(last.right, A.Constant) and last.right.value == 1):
                add("off-by-one", node, "range(len(...) + 1)")
        if isinstance(node, A.Compare):
            for op, right in zip(node.ops, node.comparators):
                left_side = [node.left, right]
                if isinstance(op, (A.Is, A.IsNot)) and any(
                    isinstance(x, A.Constant) and x.value is not None and not isinstance(x.value, bool) for x in left_side
                ):
                    add("is-vs-equals", node, "is")
        if isinstance(node, A.For) and isinstance(node.iter, A.Name):
            seq = node.iter.id
            for n in A.walk(node):
                if (isinstance(n, A.Call) and isinstance(n.func, A.Attribute) and isinstance(n.func.value, A.Name)
                        and n.func.value.id == seq and n.func.attr in ("remove", "append", "pop", "insert", "extend", "clear")):
                    add("mutate-while-iterating", n, seq)
                if isinstance(n, A.Delete) and any(isinstance(t, A.Subscript) and isinstance(t.value, A.Name) and t.value.id == seq for t in n.targets):
                    add("mutate-while-iterating", n, seq)
        if isinstance(node, (A.For, A.While)):
            body = node.body
            if body and isinstance(body[-1], A.Return):
                add("early-return", body[-1], "loop")
            for st in body:
                if isinstance(st, A.If) and st.orelse and any(isinstance(x, A.Return) for x in st.body) and any(isinstance(x, A.Return) for x in st.orelse):
                    add("early-return", st, "loop")
    return out

def __lf_defined(tree):
    return [n.name for n in tree.body if isinstance(n, (__lf_ast.FunctionDef, __lf_ast.AsyncFunctionDef, __lf_ast.ClassDef))]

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
    # Read the syntax tree before any learner code runs, so the code can't tamper with the reading.
    try:
        tree = __lf_ast.parse(payload["code"])
        diagnosis, defined = __lf_diagnose(tree), __lf_defined(tree)
    except BaseException:
        diagnosis, defined = [], []
    res["defined"] = defined
    __lf_lock_host()
    try:
        with __lf_ctx.redirect_stdout(out):
            exec(compiled, ns)
    except BaseException as e:
        res["error"] = {"type": type(e).__name__, "message": str(e)[:300], "line": __lf_line(e, "main.py")}
        res["stdout"] = out.getvalue()[-4000:]
        res["diagnosis"] = diagnosis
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
    if not res["ok"]:
        res["diagnosis"] = diagnosis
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

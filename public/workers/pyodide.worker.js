/* eslint-disable no-restricted-globals */
// In-browser CPython + NumPy Sandbox Worker with FutureCoder-inspired AST & Friendly Traceback Engine

const PYODIDE_URL = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/pyodide.mjs";
const PYODIDE_INDEX = "https://cdn.jsdelivr.net/pyodide/v0.29.5/full/";

let pyodide = null;
let pyodideLoadingPromise = null;
let numpyLoaded = false;

const PYTHON_HARNESS = `
import ast
import difflib
import io
import json
import sys
import time
import traceback

def _lf_safe_repr(val, max_len=90):
    try:
        r = repr(val)
        if len(r) > max_len:
            return r[:max_len - 3] + "..."
        return r
    except Exception:
        return "<unrepresentable>"

def _lf_analyze_ast(code, rules_json):
    rules = json.loads(rules_json) if rules_json else {}
    warnings = []
    syntax_err = None

    try:
        tree = ast.parse(code, filename="<user_code>")
    except SyntaxError as e:
        lines = code.splitlines()
        src_line = lines[e.lineno - 1] if e.lineno and 0 < e.lineno <= len(lines) else ""
        msg = str(e.msg or "invalid syntax")
        plain = f"Python couldn't read your code on line {e.lineno}: {msg}."
        suggestion = "Check the highlighted line (and the line right above it) for missing colons ':', unmatched brackets '()', or quotes."

        if isinstance(e, IndentationError):
            plain = f"Indentation mismatch on line {e.lineno}: Python uses exact spaces to group blocks."
            suggestion = "Use consistent 4-space indentation under def/if/for/class blocks, and don't mix tabs and spaces."
        elif "expected ':'" in msg:
            plain = f"Missing colon ':' at the end of the header on line {e.lineno}."
            suggestion = "Add ':' right after your def, class, if/elif/else, for, or while statement."
        elif "was never closed" in msg:
            plain = f"You opened a bracket or parenthesis near line {e.lineno} and never closed it."
            suggestion = "Count opening (, [, { and closing ), ], } up to this line."
        elif "cannot assign to" in msg or "maybe you meant '=='" in msg:
            plain = f"Looks like '=' (assignment) was used where '==' (comparison) or another expression was expected on line {e.lineno}."
            suggestion = "Use '==' to compare two values, and '=' only to assign a variable."

        syntax_err = {
            "type": type(e).__name__,
            "rawMessage": msg,
            "line": e.lineno,
            "sourceLine": src_line,
            "plainEnglish": plain,
            "suggestion": suggestion,
        }
        return json.dumps({"syntaxError": syntax_err, "warnings": warnings})

    checks = set(rules.get("checks", []))
    required_classes = rules.get("requiredClasses", {})
    required_functions = rules.get("requiredFunctions", [])

    defined_funcs = set()
    defined_classes = {}
    shadowed_builtins = {"list", "dict", "set", "str", "int", "float", "sum", "len", "max", "min", "id", "type", "input"}

    for node in ast.walk(tree):
        # 1. Mutable default argument trap
        if isinstance(node, ast.FunctionDef):
            defined_funcs.add(node.name)
            all_defaults = list(node.args.defaults) + [d for d in node.args.kw_defaults if d is not None]
            for d in all_defaults:
                if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                    warnings.append({
                        "rule": "no_mutable_default",
                        "line": node.lineno,
                        "severity": "warning",
                        "title": "Mutable default argument trap!",
                        "message": f"In '{node.name}' (line {node.lineno}), using [] or {{}} directly as a default value shares the SAME object across every function call! Use 'param=None' and set 'if param is None: param = []' inside.",
                    })

        # 2. Shadowing Python built-ins
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if isinstance(t, ast.Name) and t.id in shadowed_builtins:
                    warnings.append({
                        "rule": "shadow_builtin",
                        "line": node.lineno,
                        "severity": "tip",
                        "title": f"Overwriting built-in '{t.id}'",
                        "message": f"Line {node.lineno} names a variable '{t.id}', which hides Python's built-in {t.id}() function. Pick a descriptive name like 'items' or 'result' instead.",
                    })

        # 3. Class & methods tracking
        if isinstance(node, ast.ClassDef):
            methods = {item.name for item in node.body if isinstance(item, ast.FunctionDef)}
            defined_classes[node.name] = methods

    # 4. Mutating list while iterating over it
    if "ban_list_mutation_in_loop" in checks or True:
        for node in ast.walk(tree):
            if isinstance(node, ast.For) and isinstance(node.iter, ast.Name):
                iter_name = node.iter.id
                for sub in ast.walk(node):
                    if (
                        isinstance(sub, ast.Call)
                        and isinstance(sub.func, ast.Attribute)
                        and isinstance(sub.func.value, ast.Name)
                        and sub.func.value.id == iter_name
                        and sub.func.attr in ("remove", "pop", "append", "insert", "clear")
                    ):
                        warnings.append({
                            "rule": "ban_list_mutation_in_loop",
                            "line": sub.lineno,
                            "severity": "warning",
                            "title": f"Mutating '{iter_name}' while looping over it",
                            "message": f"Calling '{iter_name}.{sub.func.attr}()' inside 'for ... in {iter_name}' skips elements or causes infinite loops! Iterate over a copy ({iter_name}[:]) or build a new list/comprehension.",
                        })

    # 5. Loops inside NumPy vectorization problems
    if "no_loops_in_numpy" in checks:
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)):
                warnings.append({
                    "rule": "no_loops_in_numpy",
                    "line": node.lineno,
                    "severity": "warning",
                    "title": "Python loop detected in NumPy vectorization task",
                    "message": f"Line {node.lineno} uses a Python loop. In AI/ML pipelines, Python loops are 50-100x slower than vectorized NumPy math (array operations, broadcasting, axis=0/1).",
                })
                break

    # 6. Nested loops warning for O(n^2) traps
    if "warn_nested_loops" in checks:
        flagged = False
        for node in ast.walk(tree):
            if isinstance(node, (ast.For, ast.While)) and not flagged:
                for child in ast.iter_child_nodes(node):
                    for sub in ast.walk(child):
                        if isinstance(sub, (ast.For, ast.While)):
                            warnings.append({
                                "rule": "warn_nested_loops",
                                "line": sub.lineno,
                                "severity": "tip",
                                "title": "Heads up: Nested O(n²) loop detected",
                                "message": f"The nested loop on line {sub.lineno} scales quadratically. Ask yourself: could a dictionary/set lookup or sliding window turn this into a single O(n) pass?",
                            })
                            flagged = True
                            break
                    if flagged:
                        break

    # 7. Generator requirement
    if "require_generator" in checks:
        has_yield = any(isinstance(n, (ast.Yield, ast.YieldFrom)) for n in ast.walk(tree))
        if not has_yield and len(code.strip()) > 30:
            warnings.append({
                "rule": "require_generator",
                "line": None,
                "severity": "tip",
                "title": "Remember to use 'yield' (Generator)",
                "message": "This challenge streams items lazily instead of building a huge list in memory. Use 'yield' instead of returning a giant list.",
            })

    # 8. Decorator requirement
    if "require_decorator" in checks:
        nested_defs = [
            n for n in ast.walk(tree)
            if isinstance(n, ast.FunctionDef)
            and any(isinstance(sub, ast.FunctionDef) for sub in n.body)
        ]
        if not nested_defs and len(code.strip()) > 30:
            warnings.append({
                "rule": "require_decorator",
                "line": None,
                "severity": "tip",
                "title": "Decorator pattern needs an inner wrapper",
                "message": "A decorator takes a function and defines + returns an inner 'def wrapper(*args, **kwargs):' function.",
            })

    # 9. Required classes/methods check (only warn if user started editing past stub)
    for cls_name, methods in required_classes.items():
        if cls_name not in defined_classes:
            warnings.append({
                "rule": "missing_class",
                "line": None,
                "severity": "error",
                "title": f"Missing class '{cls_name}'",
                "message": f"Make sure your code defines 'class {cls_name}:' so the test suite can instantiate it.",
            })
        else:
            missing = [m for m in methods if m not in defined_classes[cls_name]]
            if missing:
                warnings.append({
                    "rule": "missing_method",
                    "line": None,
                    "severity": "warning",
                    "title": f"Class '{cls_name}' is missing method(s)",
                    "message": f"Expected method(s) on {cls_name}: {', '.join(missing)}.",
                })

    for fn in required_functions:
        if fn not in defined_funcs:
            warnings.append({
                "rule": "missing_function",
                "line": None,
                "severity": "error",
                "title": f"Missing function '{fn}'",
                "message": f"Expected a top-level function named '{fn}'.",
            })

    return json.dumps({"syntaxError": None, "warnings": warnings})

def _lf_friendly_traceback(exc, user_code, ns):
    exc_type = type(exc).__name__
    raw_msg = str(exc)
    tb = exc.__traceback__
    user_lines = user_code.splitlines()

    target_frame = None
    target_lineno = None
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == "<user_code>":
            target_frame = tb.tb_frame
            target_lineno = tb.tb_lineno
        tb = tb.tb_next

    src_line = (
        user_lines[target_lineno - 1].strip()
        if target_lineno and 0 < target_lineno <= len(user_lines)
        else ""
    )

    locals_snap = {}
    if target_frame is not None:
        for k, v in target_frame.f_locals.items():
            if not k.startswith("_") and not callable(v) and type(v).__name__ != "module":
                locals_snap[k] = _lf_safe_repr(v)

    plain = f"{exc_type}: {raw_msg}"
    suggestion = "Trace your variable values right before this line—print() or check the variable snapshot below."

    if exc_type == "NameError":
        missing_name = raw_msg.split("'")[1] if "'" in raw_msg else ""
        candidates = list(locals_snap.keys()) + list(ns.keys())
        close = difflib.get_close_matches(missing_name, [c for c in candidates if not c.startswith("_")], n=2, cutoff=0.6)
        plain = f"Python doesn't recognize the name '{missing_name}'—it hasn't been assigned yet in this scope."
        suggestion = (
            f"Did you mean '{close[0]}'? Check spelling or make sure '{missing_name}' is defined before it's used."
            if close
            else f"Define '{missing_name}' first, or check if you forgot quotes around a string literal."
        )
    elif exc_type == "UnboundLocalError":
        plain = f"You tried to read a variable inside a function before assigning it locally ({raw_msg})."
        suggestion = "Initialize the variable before updating it (e.g., 'count = 0' before 'count += 1'), or check shadowing."
    elif exc_type == "KeyError":
        plain = f"Dictionary lookup failed: the key {raw_msg} does not exist in that dict."
        suggestion = "Use 'd.get(key, default)' instead of 'd[key]' when a key might be missing, or initialize keys with 'collections.defaultdict'."
    elif exc_type == "IndexError":
        plain = "You tried to access a list/string position that is out of bounds (off-by-one or empty list)."
        suggestion = "Check whether your list is empty first ('if not items:'), and remember indices run from 0 to len(items) - 1."
    elif exc_type == "TypeError":
        if "not subscriptable" in raw_msg:
            plain = "You used square brackets '[...]' on a value (like None or int) that isn't a list, dict, or string."
            suggestion = "Check if an earlier function returned None (missing 'return' statement!) or an integer instead of a collection."
        elif "takes" in raw_msg and "positional argument" in raw_msg:
            plain = f"Wrong number of arguments passed to function/method ({raw_msg})."
            suggestion = "For class methods, don't forget 'self' as the first parameter: 'def method(self, ...):'."
        else:
            plain = f"Incompatible data types combined ({raw_msg})."
            suggestion = "Check the types in the variable snapshot—for example, you can't add str + int directly or hash a list inside a dict/set."
    elif exc_type == "AttributeError":
        if "'NoneType'" in raw_msg:
            plain = "You called a method or attribute on 'None'!"
            suggestion = "Common culprit: methods like list.sort() or list.append() return None in-place. Or your function forgot a 'return' statement."
        else:
            plain = f"That object doesn't have the method/attribute you asked for ({raw_msg})."
            suggestion = "Verify the variable's actual type (e.g. dict vs list vs class instance) and check spelling."
    elif exc_type == "ValueError":
        plain = f"The type was right, but the value itself was invalid ({raw_msg})."
        suggestion = "Check unpacking counts (e.g. 'a, b = pair'), int('abc') conversions, or NumPy array shape mismatches."
    elif exc_type == "ZeroDivisionError":
        plain = "Division by zero happened here."
        suggestion = "Guard your denominator before dividing (e.g. 'if count == 0:' or adding a tiny epsilon '1e-9' in ML norms)."
    elif exc_type == "AssertionError":
        plain = raw_msg if raw_msg else "Output didn't match the expected test assertion."
        suggestion = "Compare your function's actual return value against what the test expects—watch edge cases like empty inputs, ties, or 0/negative values."

    return {
        "type": exc_type,
        "rawMessage": raw_msg,
        "line": target_lineno,
        "sourceLine": src_line,
        "plainEnglish": plain,
        "suggestion": suggestion,
        "localsSnapshot": locals_snap,
    }

def _lf_execute(user_code, rules_json, tests_json):
    t0 = time.perf_counter()
    analysis = json.loads(_lf_analyze_ast(user_code, rules_json))
    if analysis["syntaxError"]:
        return json.dumps({
            "ok": False,
            "stdout": "",
            "stderr": "",
            "syntaxError": analysis["syntaxError"],
            "astWarnings": analysis["warnings"],
            "testResults": [],
            "passedCount": 0,
            "totalCount": len(json.loads(tests_json or "[]")),
            "durationMs": round((time.perf_counter() - t0) * 1000, 2),
        })

    tests = json.loads(tests_json) if tests_json else []
    stdout_buf = io.StringIO()
    stderr_buf = io.StringIO()
    ns = {"__name__": "__main__"}

    old_out, old_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = stdout_buf, stderr_buf
    runtime_error = None
    try:
        compiled = compile(user_code, "<user_code>", "exec")
        exec(compiled, ns, ns)
    except Exception as e:
        runtime_error = _lf_friendly_traceback(e, user_code, ns)
    finally:
        sys.stdout, sys.stderr = old_out, old_err

    if runtime_error:
        return json.dumps({
            "ok": False,
            "stdout": stdout_buf.getvalue(),
            "stderr": stderr_buf.getvalue(),
            "runtimeError": runtime_error,
            "astWarnings": analysis["warnings"],
            "testResults": [],
            "passedCount": 0,
            "totalCount": len(tests),
            "durationMs": round((time.perf_counter() - t0) * 1000, 2),
        })

    test_results = []
    passed_count = 0

    for tc in tests:
        tc_start = time.perf_counter()
        old_out, old_err = sys.stdout, sys.stderr
        tc_out = io.StringIO()
        sys.stdout = tc_out
        passed = False
        tc_err = None
        try:
            tc_ns = dict(ns)
            exec(compile(tc["testCode"], f"<test:{tc['id']}>", "exec"), tc_ns, tc_ns)
            passed = True
            passed_count += 1
        except Exception as e:
            tc_err = _lf_friendly_traceback(e, user_code, tc_ns)
        finally:
            sys.stdout = old_out
            sys.stderr = old_err

        out_val = tc_out.getvalue().strip()
        if out_val:
            stdout_buf.write((("\\n" if stdout_buf.getvalue() else "") + out_val))

        test_results.append({
            "id": tc["id"],
            "name": tc["name"],
            "description": tc["description"],
            "isHidden": bool(tc.get("isHidden", False)),
            "passed": passed,
            "error": tc_err,
            "failureHint": None if passed else tc.get("failureHint"),
            "durationMs": round((time.perf_counter() - tc_start) * 1000, 2),
        })

    return json.dumps({
        "ok": passed_count == len(tests) and len(tests) > 0,
        "stdout": stdout_buf.getvalue(),
        "stderr": stderr_buf.getvalue(),
        "astWarnings": analysis["warnings"],
        "testResults": test_results,
        "passedCount": passed_count,
        "totalCount": len(tests),
        "durationMs": round((time.perf_counter() - t0) * 1000, 2),
    })
`;

async function ensurePyodide(needsNumpy = false) {
  if (!pyodide) {
    if (!pyodideLoadingPromise) {
      pyodideLoadingPromise = (async () => {
        self.postMessage({ type: "status", status: "loading-runtime", message: "Booting in-browser Python 3.13 sandbox..." });
        const { loadPyodide } = await import(PYODIDE_URL);
        const instance = await loadPyodide({ indexURL: PYODIDE_INDEX });
        await instance.runPythonAsync(PYTHON_HARNESS);
        pyodide = instance;
        return instance;
      })();
    }
    await pyodideLoadingPromise;
  }

  if (needsNumpy && !numpyLoaded) {
    self.postMessage({ type: "status", status: "loading-numpy", message: "Loading NumPy for AI/ML vectorization..." });
    await pyodide.loadPackage("numpy");
    numpyLoaded = true;
  }

  self.postMessage({ type: "status", status: "ready", message: "Python sandbox ready" });
  return pyodide;
}

self.onmessage = async (event) => {
  const { id, action, code, rules, tests, requiresNumpy } = event.data;
  try {
    const needsNp = Boolean(requiresNumpy) || /\bimport\s+numpy\b|\bfrom\s+numpy\b/.test(code || "");
    const py = await ensurePyodide(action === "execute" ? needsNp : false);

    py.globals.set("_lf_user_code", code || "");
    py.globals.set("_lf_rules_json", JSON.stringify(rules || {}));

    if (action === "analyze") {
      const raw = py.runPython("_lf_analyze_ast(_lf_user_code, _lf_rules_json)");
      self.postMessage({ id, type: "analyze_result", payload: JSON.parse(raw) });
    } else if (action === "execute") {
      py.globals.set("_lf_tests_json", JSON.stringify(tests || []));
      const raw = py.runPython("_lf_execute(_lf_user_code, _lf_rules_json, _lf_tests_json)");
      self.postMessage({ id, type: "execute_result", payload: JSON.parse(raw) });
    }
  } catch (err) {
    self.postMessage({
      id,
      type: "worker_error",
      error: err instanceof Error ? err.message : String(err),
    });
  }
};

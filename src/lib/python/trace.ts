/**
 * The step-through visualiser's Python side: runs the learner's code under sys.settrace
 * in the browser's Pyodide worker and records every line it runs, with the variables of
 * each frame on the call stack and what has been printed so far.
 *
 * Variables carry an object id for containers and objects, so the page can show when two
 * names point at the same list (aliasing). Small immutable values (numbers, strings, None,
 * booleans) carry no id: Python may share them, but that never changes what code does.
 * The run stops after MAX_STEPS lines, and the page kills the worker after 5 seconds.
 */

export interface TraceVar {
  name: string;
  /** Short repr, cut to 80 characters */
  repr: string;
  type: string;
  /** id() of a mutable value or object, for spotting two names on one object */
  ref?: number;
}

export interface TraceFrame {
  name: string;
  line: number;
  vars: TraceVar[];
}

export interface TraceStep {
  line: number;
  event: "line" | "return" | "exception";
  /** Outermost frame first */
  stack: TraceFrame[];
  /** Everything printed up to this step */
  out: string;
  /** The value a function returned, on "return" steps */
  ret?: string;
}

export interface TraceResult {
  ok: boolean;
  steps: TraceStep[];
  /** More lines ran than the cap allows */
  truncated: boolean;
  error: { type: string; message: string; line: number | null } | null;
}

export const MAX_TRACE_STEPS = 400;

export const TRACE_HARNESS = String.raw`
import sys as __lt_sys, io as __lt_io, json as __lt_json, types as __lt_types, contextlib as __lt_ctx, builtins as __lt_builtins

class __LtStop(Exception):
    pass

__LT_IMMUTABLE = (int, float, complex, str, bool, bytes, type(None), range)

def __lt_repr(v):
    try:
        if isinstance(v, __lt_types.FunctionType):
            return "function " + v.__name__ + "()"
        if isinstance(v, type):
            return "class " + v.__name__
        r = repr(v)
    except Exception:
        r = "<" + type(v).__name__ + ">"
    return r if len(r) <= 80 else r[:77] + "..."

def __lt_vars(scope, is_module):
    out = []
    for k, v in list(scope.items()):
        if k.startswith("__") or isinstance(v, __lt_types.ModuleType):
            continue
        item = {"name": k, "repr": __lt_repr(v), "type": type(v).__name__}
        if not isinstance(v, __LT_IMMUTABLE) and not isinstance(v, (__lt_types.FunctionType, type)):
            item["ref"] = id(v)
        out.append(item)
    return out

def __lf_trace(payload):
    data = __lt_json.loads(payload)
    code = data["code"]
    cap = int(data.get("max", 400))
    steps = []
    out = __lt_io.StringIO()
    state = {"truncated": False}
    try:
        compiled = compile(code, "<lf>", "exec")
    except SyntaxError as e:
        return __lt_json.dumps({"ok": False, "steps": [], "truncated": False,
            "error": {"type": "SyntaxError", "message": str(e.msg), "line": e.lineno}})

    def snap(frame, event, ret=None):
        chain = []
        f = frame
        while f is not None:
            if f.f_code.co_filename == "<lf>":
                chain.append(f)
            f = f.f_back
        chain.reverse()
        stack = []
        for fr in chain:
            mod = fr.f_code.co_name == "<module>"
            stack.append({"name": "main" if mod else fr.f_code.co_name, "line": fr.f_lineno,
                          "vars": __lt_vars(fr.f_globals if mod else fr.f_locals, mod)})
        step = {"line": frame.f_lineno, "event": event, "stack": stack, "out": out.getvalue()[-4000:]}
        if ret is not None:
            step["ret"] = ret
        steps.append(step)
        if len(steps) >= cap:
            state["truncated"] = True
            raise __LtStop()

    def tracer(frame, event, arg):
        if frame.f_code.co_filename != "<lf>":
            return None
        if event == "line":
            snap(frame, "line")
        elif event == "return":
            snap(frame, "return", None if frame.f_code.co_name == "<module>" else __lt_repr(arg))
        return tracer

    def no_input(*a, **k):
        raise RuntimeError("input() isn't available in the visualiser. Put the value in the code instead.")
    bi = dict(__lt_builtins.__dict__)
    bi["input"] = no_input
    g = {"__name__": "__main__", "__builtins__": bi}
    error = None
    __lt_sys.settrace(tracer)
    try:
        with __lt_ctx.redirect_stdout(out):
            exec(compiled, g)
    except __LtStop:
        pass
    except BaseException as e:
        line = None
        tb = e.__traceback__
        while tb is not None:
            if tb.tb_frame.f_code.co_filename == "<lf>":
                line = tb.tb_lineno
            tb = tb.tb_next
        error = {"type": type(e).__name__, "message": str(e)[:300], "line": line}
    finally:
        __lt_sys.settrace(None)
    if error and steps:
        last = dict(steps[-1])
        last["event"] = "exception"
        last["out"] = out.getvalue()[-4000:]
        if error["line"]:
            last["line"] = error["line"]
        steps.append(last)
    return __lt_json.dumps({"ok": error is None, "steps": steps, "truncated": state["truncated"], "error": error})
`;

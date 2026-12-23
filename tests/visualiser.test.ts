import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { describe, expect, it } from "vitest";
import { aliasGroups } from "@/components/visualise/CodeVisualiser";
import { TRACE_HARNESS, type TraceResult } from "@/lib/python/trace";

/** The same harness the browser runs, under CPython. */
function trace(code: string, max = 400): TraceResult {
  const dir = mkdtempSync(join(tmpdir(), "lf-trace-"));
  const file = join(dir, "run.py");
  writeFileSync(file, `${TRACE_HARNESS}\nimport sys\nprint(__lf_trace(sys.stdin.read()))\n`);
  const out = execFileSync("python3", ["-I", file], { input: JSON.stringify({ code, max }), encoding: "utf8" });
  return JSON.parse(out) as TraceResult;
}

describe("code visualiser", () => {
  it("records each line with variables, output and return values", () => {
    const r = trace("def f(x):\n    y = x * 2\n    return y\nz = f(3)\nprint(z)\n");
    expect(r.ok).toBe(true);
    expect(r.steps.map((s) => s.line)).toEqual([1, 4, 2, 3, 3, 5, 5]);
    const ret = r.steps.find((s) => s.event === "return" && s.ret !== undefined)!;
    expect(ret.ret).toBe("6");
    expect(ret.stack.map((f) => f.name)).toEqual(["main", "f"]);
    expect(r.steps[r.steps.length - 1].out).toBe("6\n");
  });

  it("shows two names on one list as aliases", () => {
    const r = trace("a = [1]\nb = a\nc = list(a)\nb.append(2)\n");
    const last = r.steps[r.steps.length - 1];
    const groups = [...aliasGroups(last).values()];
    expect(groups).toEqual([["a", "b"]]);
  });

  it("reports errors with their line and stops runaway loops", () => {
    const bad = trace("x = 1\ny = [][x]\n");
    expect(bad.ok).toBe(false);
    expect(bad.error).toMatchObject({ type: "IndexError", line: 2 });
    const loop = trace("while True:\n    pass\n", 30);
    expect(loop.truncated).toBe(true);
    expect(loop.steps).toHaveLength(30);
    expect(trace("print(input())").error?.type).toBe("RuntimeError");
  });
});

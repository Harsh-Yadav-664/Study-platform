import { spawnSync } from "node:child_process";
import { mkdtempSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import path from "node:path";
import { describe, expect, it } from "vitest";
import { askFor, diagnose, MISTAKES, mistakeLabelFor, nearName } from "@/lib/diagnosis";
import { buildHarnessProgram, parseHarnessOutput, type HarnessResult } from "@/lib/python/harness";
import { builtInCoach } from "@/server/coach";
import { ALL_PACKS } from "@/content/registry";
import type { Item } from "@/content/schema";

const failed = (over: Partial<HarnessResult> = {}): HarnessResult => ({
  ok: false,
  phase: "tests",
  stdout: "",
  error: null,
  tests: [{ name: "Works on an empty list", hidden: true, passed: false, error: "AssertionError" }],
  ...over,
});

describe("diagnosis (TypeScript side)", () => {
  it("says nothing when the code passed", () => {
    expect(diagnose({ ...failed(), ok: true })).toEqual([]);
  });

  it("turns harness tags into questions with the name filled in, and keeps unknown tags out", () => {
    const d = diagnose(
      failed({
        diagnosis: [
          { tag: "init-zero-extreme", line: 2, detail: "best" },
          { tag: "made-up-tag", line: 1, detail: "x" },
        ],
      })
    );
    expect(d.map((x) => x.tag)).toEqual(["init-zero-extreme", "edge-empty"]);
    expect(d[0].ask).toContain("best");
    expect(d[0].line).toBe(2);
  });

  it("spots a function named differently from the task", () => {
    const d = diagnose(failed({ defined: ["sumList"], tests: [{ name: "basic", hidden: false, passed: false, error: "NameError" }] }), {
      entry: "sum_list",
    });
    expect(d[0].tag).toBe("wrong-name");
    expect(nearName("sumList", "sum_list")).toBe(true);
    expect(nearName("average", "sum_list")).toBe(false);
  });

  it("never asks with the fix in it, and every tag has a label and a question", () => {
    for (const [tag, info] of Object.entries(MISTAKES)) {
      expect(info.label.length).toBeGreaterThan(5);
      expect(info.ask).toMatch(/\?/);
      expect(mistakeLabelFor(tag)).toBe(info.label);
    }
    expect(askFor("not-a-tag", "x")).toBeNull();
    expect(mistakeLabelFor("list-vs-array")).toBe("List vs array");
  });

  it("feeds the built-in coach a question, not a solution", () => {
    const item = ALL_PACKS.flatMap((p) => p.items).find((i) => i.kind === "code" && i.hints) as Item;
    const r = builtInCoach({
      item,
      question: "why?",
      failedTests: ["basic"],
      diagnosis: [{ tag: "print-not-return", line: 1, detail: "add" }],
      mistakeTags: [],
      hintsSeen: 0,
    });
    expect(r.text).toContain("What does add() hand back");
  });
});

const hasPython = spawnSync("python3", ["--version"]).status === 0;

function runHarness(code: string): HarnessResult | null {
  const dir = mkdtempSync(path.join(tmpdir(), "lf-diag-"));
  const file = path.join(dir, "run.py");
  writeFileSync(file, buildHarnessProgram({ code, tests: [{ name: "fails", code: "assert False", hidden: false }] }));
  const r = spawnSync("python3", ["-I", file], { encoding: "utf8", timeout: 10_000 });
  rmSync(dir, { recursive: true, force: true });
  return parseHarnessOutput(r.stdout ?? "");
}

describe.skipIf(!hasPython)("diagnosis (Python harness)", () => {
  const cases: [string, string][] = [
    ["def biggest(xs):\n    best = 0\n    for x in xs:\n        if x > best:\n            best = x\n    return best\n", "init-zero-extreme"],
    ["def add(a, b):\n    print(a + b)\n", "print-not-return"],
    ["def f(x, acc=[]):\n    acc.append(x)\n    return acc\n", "mutable-default"],
    ["def g(xs):\n    t = 0\n    for i in range(len(xs) + 1):\n        t += xs[i]\n    return t\n", "off-by-one"],
    ["def has(xs, t):\n    for x in xs:\n        if x == t:\n            return True\n        else:\n            return False\n", "early-return"],
    ["def rm(xs):\n    for x in xs:\n        if x < 0:\n            xs.remove(x)\n    return xs\n", "mutate-while-iterating"],
    ["def sq(n):\n    return 4\n", "hardcoded-answer"],
    ["list = [1, 2]\n", "shadowed-builtin"],
  ];
  it.each(cases)("finds the slip in %#", (code, tag) => {
    const res = runHarness(code);
    expect(res?.diagnosis?.map((d) => d.tag)).toContain(tag);
  });

  it("stays quiet on clean code and on passing runs, and still reports defined names", () => {
    const res = runHarness("def biggest(xs):\n    best = xs[0]\n    for x in xs[1:]:\n        best = max(best, x)\n    return best\n");
    expect(res?.diagnosis).toEqual([]);
    expect(res?.defined).toEqual(["biggest"]);
  });

  it("doesn't trip on methods that change state", () => {
    const res = runHarness("class Stack:\n    def push(self, x):\n        self.items.append(x)\n");
    expect(res?.diagnosis).toEqual([]);
  });
});

import { describe, expect, it } from "vitest";
import { ALL_PACKS } from "@/content/registry";
import type { Item } from "@/content/schema";
import { buildHarnessProgram, parseHarnessOutput, RESULT_MARKER } from "@/lib/python/harness";
import { builtInCoach, scrubCode } from "@/server/coach";

const item = ALL_PACKS.flatMap((p) => p.items).find((i) => i.kind === "code" && i.hints?.length) as Extract<Item, { kind: "code" }>;

describe("coach", () => {
  it("refuses to hand over the answer and asks a question instead", () => {
    const r = builtInCoach({ item, question: "just tell me the full code", mistakeTags: [], hintsSeen: 0 });
    expect(r.text).toMatch(/won't hand you the code/);
    expect(r.text).not.toContain(item.solution.trim());
  });

  it("explains the error in plain words", () => {
    const r = builtInCoach({
      item,
      question: "why?",
      lastError: { type: "NameError", message: "name 'x' is not defined", line: 3 },
      mistakeTags: [],
      hintsSeen: 0,
    });
    expect(r.text).toContain("NameError on line 3");
  });

  it("strips long code blocks from model replies", () => {
    expect(scrubCode("Try this:\n```python\na=1\nb=2\nc=3\n```")).toContain("code removed");
    expect(scrubCode("Look at `x`:\n```python\nx = 1\n```")).toContain("x = 1");
  });
});

describe("python harness", () => {
  it("builds a program that ends by printing the result line", () => {
    const prog = buildHarnessProgram({ code: "x = 1", tests: [{ name: "t", code: "assert x == 1", hidden: false }] });
    expect(prog).toContain("__lf_main");
    expect(prog.trim().split("\n").at(-1)).toContain(RESULT_MARKER);
  });

  it("reads the last result line and ignores learner prints that fake it badly", () => {
    const good = { ok: true, phase: "tests", stdout: "", error: null, tests: [] };
    const out = `${RESULT_MARKER}{broken\nhello\n${RESULT_MARKER}${JSON.stringify(good)}`;
    expect(parseHarnessOutput(out)?.ok).toBe(true);
    expect(parseHarnessOutput("no marker here")).toBeNull();
  });
});

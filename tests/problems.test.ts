import { describe, expect, it } from "vitest";
import { allProblems, getCases, getSolution, problemTotals } from "@/content/problems";
import { getTopic } from "@/content/roadmap";
import { matches } from "@/server/judge/tests";

describe("problem bank", () => {
  const list = allProblems();

  it("has unique ids, three starters and a solution for each problem", () => {
    expect(list.length).toBeGreaterThanOrEqual(150);
    expect(new Set(list.map((p) => p.id)).size).toBe(list.length);
    for (const p of list) {
      const s = getSolution(p.id);
      expect(s, p.id).toBeDefined();
      for (const lang of ["python", "cpp", "java"] as const) {
        expect(p.starter[lang].length, `${p.id} ${lang}`).toBeGreaterThan(20);
        expect(s!.solution[lang].length, `${p.id} ${lang}`).toBeGreaterThan(20);
      }
    }
  });

  it("links only to roadmap topics that exist", () => {
    for (const p of list) for (const t of p.related) expect(getTopic(t), `${p.id} -> ${t}`).toBeDefined();
  });

  it("ships every test, with the shown examples first", async () => {
    for (const p of list) {
      const cases = await getCases(p.id);
      expect(cases.length, p.id).toBe(p.testCount);
      p.examples.forEach((ex, i) => {
        expect(cases[i].input).toBe(ex.input);
        expect(cases[i].output).toBe(ex.output);
      });
    }
    expect(problemTotals().tests).toBeGreaterThan(1500);
  });
});

describe("output matching", () => {
  it("ignores whitespace differences but not token differences", () => {
    expect(matches("1 2\n3\n", "1 2 3", "tokens")).toBe(true);
    expect(matches("1 2 4", "1 2 3", "tokens")).toBe(false);
    expect(matches("1 2", "1 2 3", "tokens")).toBe(false);
  });
  it("allows tiny float error only in float mode", () => {
    expect(matches("0.3333334", "0.333333333", "float")).toBe(true);
    expect(matches("0.3333334", "0.333333333", "tokens")).toBe(false);
    expect(matches("0.34", "0.333333333", "float")).toBe(false);
  });
  it("checks long outputs by hash", async () => {
    const { createHash } = await import("node:crypto");
    const want = { sha256: createHash("sha256").update("5 6 7").digest("hex"), tokens: 3 };
    expect(matches("5\n6\n7\n", want, "tokens")).toBe(true);
    expect(matches("5 6 8", want, "tokens")).toBe(false);
  });
});

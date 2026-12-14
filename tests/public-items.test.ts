import { describe, expect, it } from "vitest";
import { ALL_PACKS } from "@/content/registry";
import { toPublicItem } from "@/server/content/public";

const items = ALL_PACKS.flatMap((p) => p.items);

describe("what the browser sees", () => {
  it("never includes answers, hidden tests, solutions, rubrics, samples or hints", () => {
    for (const item of items) {
      const pub = toPublicItem(item) as unknown as Record<string, unknown>;
      for (const key of ["answer", "solution", "rubric", "sample", "hints", "optionFeedback", "explanation", "tests", "need"]) {
        expect(pub, `${item.id} leaks ${key}`).not.toHaveProperty(key);
      }
      const json = JSON.stringify(pub);
      if (item.kind === "code") {
        if (item.solution.trim() !== item.starter.trim()) expect(json, `${item.id} solution`).not.toContain(JSON.stringify(item.solution.trim()).slice(1, -1));
        for (const t of item.tests.filter((t) => t.hidden)) expect(json, `${item.id} hidden test`).not.toContain(t.code);
      }
      if (item.kind === "explain") expect(json).not.toContain(item.sample);
    }
  });

  it("shuffles order lines and hides their positions", () => {
    for (const item of items) {
      if (item.kind !== "order") continue;
      const pub = toPublicItem(item);
      if (pub.kind !== "order") throw new Error("kind");
      expect(pub.lines.map((l) => l.text).sort()).toEqual([...item.lines].sort());
      expect(pub.lines.map((l) => l.text)).not.toEqual(item.lines);
      for (const l of pub.lines) expect(l.id).toMatch(/^[A-Za-z0-9_-]{12}$/);
    }
  });

  it("marks check items as having no hints", () => {
    for (const item of items) if (item.role === "check") expect(toPublicItem(item).hasHints).toBe(false);
  });
});

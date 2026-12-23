import { describe, expect, it } from "vitest";
import { GLOSSARY } from "@/content/glossary";
import { formPattern, glossaryHits, stripCode } from "@/content/glossary/match";

describe("glossary", () => {
  it("has about 300 complete entries with unique ids", () => {
    expect(GLOSSARY.length).toBeGreaterThanOrEqual(300);
    expect(new Set(GLOSSARY.map((g) => g.id)).size).toBe(GLOSSARY.length);
    for (const g of GLOSSARY) {
      expect(g.hindi && g.en && g.hi && g.example, g.id).toBeTruthy();
      expect(/[\u0900-\u097F]/.test(g.hi), g.id).toBe(true);
    }
  });

  it("matches whole words only, and acronyms by case", () => {
    expect(formPattern("list").test("a list of items")).toBe(true);
    expect(formPattern("list").test("a listing")).toBe(false);
    expect(formPattern("GIL").test("the gil")).toBe(false);
    expect(formPattern("try/except").test("use try/except here")).toBe(true);
  });

  it("never finds words inside code", () => {
    expect(stripCode("use `deque` and\n```python\nheapq.heappush(h, 1)\n```")).not.toMatch(/deque|heapq/);
    const hits = glossaryHits(["Write `closure` here.", "```\nclosure\n```"], { lang: "en", track: "python" });
    expect(hits.map((h) => h.id)).not.toContain("closure");
  });

  it("keeps ML words out of Python lessons and gives the reader's language", () => {
    const text = "Float precision and a closure.";
    const ids = glossaryHits([text], { lang: "en", track: "python" }).map((h) => h.id);
    expect(ids).toContain("closure");
    expect(ids).not.toContain("precision");
    const hi = glossaryHits(["A closure remembers."], { lang: "hi", track: "python" });
    expect(/[\u0900-\u097F]/.test(hi[0].line)).toBe(true);
  });
});

import { describe, expect, it } from "vitest";
import { allTopics } from "@/content/roadmap";
import { getCheck } from "@/content/roadmap";
import { highlight, searchTopics, stem, tokenize, withinOneEdit } from "@/server/search";

const ids = (q: string, track?: string) => searchTopics(q, { track }).map((h) => h.topicId);

describe("words", () => {
  it("tokenizes and stems the way learners type", () => {
    expect(tokenize("scikit-learn __init__")).toEqual(["scikit", "learn", "init"]);
    expect(stem("dictionaries")).toBe(stem("dictionary"));
    expect(stem("classes")).toBe(stem("class"));
    expect(stem("decorators")).toBe(stem("decorator"));
    expect(stem("encoding")).toBe(stem("encoded"));
  });

  it("counts one edit, including a swap of two neighbours", () => {
    expect(withinOneEdit("dictonary", "dictionary")).toBe(true);
    expect(withinOneEdit("lsit", "list")).toBe(true);
    expect(withinOneEdit("tuple", "table")).toBe(false);
  });
});

describe("searchTopics", () => {
  it("finds dictionaries with a typo", () => {
    const hits = searchTopics("dictonary");
    expect(hits.length).toBeGreaterThan(0);
    expect(hits[0].title.toLowerCase()).toMatch(/dict/);
  });

  it("matches across word forms (stemming)", () => {
    const one = ids("decorator");
    const many = ids("decorators");
    expect(one.length).toBeGreaterThan(0);
    expect(many[0]).toBe(one[0]);
  });

  it("finds AI/ML topics, and the track filter keeps to one track", () => {
    const hits = searchTopics("overfitting");
    expect(hits.length).toBeGreaterThan(0);
    expect(hits[0].trackId).toBe("ai-ml");
    expect(ids("overfitting", "python").every((id) => !id.startsWith("ai-"))).toBe(true);
    const python = searchTopics("list comprehension", { track: "python" });
    expect(python.length).toBeGreaterThan(0);
    expect(python.every((h) => h.trackId === "python")).toBe(true);
  });

  it("understands short learner words", () => {
    expect(searchTopics("ml").length).toBeGreaterThan(0);
    expect(searchTopics("dict").some((h) => /dict/i.test(h.title))).toBe(true);
  });

  it("returns nothing for an empty or meaningless query", () => {
    expect(searchTopics("")).toEqual([]);
    expect(searchTopics("   ")).toEqual([]);
    expect(searchTopics("!!!")).toEqual([]);
    expect(searchTopics("zzqqxxv")).toEqual([]);
  });

  it("respects the limit and marks the matched words", () => {
    const hits = searchTopics("function", { limit: 3 });
    expect(hits.length).toBeLessThanOrEqual(3);
    for (const h of hits) {
      expect(h.titleParts.map((p) => p.text).join("")).toBe(h.title);
      expect(h.snippetParts.map((p) => p.text).join("")).toBe(h.snippet);
    }
    expect(highlight("Lists and tuples", new Set([stem("list")]))).toEqual([
      { text: "Lists", hit: true },
      { text: " and tuples", hit: false },
    ]);
  });

  it("never shows a check's answer or explanation", () => {
    // Every "why" line of every check stays out of snippets.
    const whys = new Set<string>();
    for (const t of allTopics()) t.checks.forEach((_, i) => whys.add(getCheck(`${t.id}#c${i}`)!.check.why));
    for (const q of ["list", "overfitting", "gradient descent", "generator", "pandas"]) {
      for (const h of searchTopics(q, { limit: 50 })) expect(whys.has(h.snippet)).toBe(false);
    }
  });

  it("puts the topic named by the most telling word first", () => {
    expect(searchTopics("pandas groupby")[0].title.toLowerCase()).toContain("groupby");
  });
});

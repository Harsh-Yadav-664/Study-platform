import { describe, expect, it } from "vitest";
import { keepForLang } from "@/server/codeLang";
import type { RoadmapCheck } from "@/content/roadmap/schema";

const predict = (lang?: "python" | "cpp" | "java") => ({ kind: "predict", lang } as unknown as RoadmapCheck);
const concept = { kind: "concept" } as unknown as RoadmapCheck;

describe("keepForLang", () => {
  it("keeps everything without a pick", () => {
    expect(keepForLang("dsa", predict("java"), null)).toBe(true);
  });
  it("keeps only DSA code checks in the picked language", () => {
    expect(keepForLang("dsa", predict("cpp"), "cpp")).toBe(true);
    expect(keepForLang("dsa", predict("java"), "cpp")).toBe(false);
    expect(keepForLang("dsa", predict(), "python")).toBe(true);
    expect(keepForLang("dsa", predict(), "cpp")).toBe(false);
  });
  it("never drops questions without code, or other tracks", () => {
    expect(keepForLang("dsa", concept, "java")).toBe(true);
    expect(keepForLang("cpp", predict("cpp"), "java")).toBe(true);
  });
});

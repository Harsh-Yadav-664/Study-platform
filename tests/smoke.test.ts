import { describe, expect, it } from "vitest";
import { ALL_CHALLENGES } from "@/data";

describe("LogicForge baseline curriculum", () => {
  it("contains all 18 curated challenges across 3 tracks", () => {
    expect(ALL_CHALLENGES.length).toBe(18);
  });
});

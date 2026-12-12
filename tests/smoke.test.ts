import { describe, expect, it } from "vitest";
import { ALL_SERVER_CHALLENGES, getPublicChallenges } from "@/server/challenges";
import { ChallengeSchema } from "@/lib/schemas";

describe("LogicForge server curriculum & sanitization", () => {
  it("contains all 18 curated challenges validated against Zod schema", () => {
    expect(ALL_SERVER_CHALLENGES.length).toBe(18);
    for (const ch of ALL_SERVER_CHALLENGES) {
      const parsed = ChallengeSchema.safeParse(ch);
      expect(parsed.success, `Invalid schema for ${ch.id}`).toBe(true);
    }
  });

  it("strips referenceSolution, solutionExplanation, and hidden tests from public payloads", () => {
    const pub = getPublicChallenges();
    expect(pub.length).toBe(18);
    for (const item of pub) {
      expect("referenceSolution" in item).toBe(false);
      expect("solutionExplanation" in item).toBe(false);
      expect(item.tests.every((t) => !t.isHidden)).toBe(true);
    }
  });
});

import { describe, expect, it } from "vitest";
import { CoachRequestSchema } from "@/lib/schemas";
import { generateBuiltInMentorReply } from "@/lib/watchdog";
import { getPublicChallenges } from "@/server/challenges";

describe("Socratic Coach & Hint Guardrails", () => {
  it("never outputs the full solution when asked directly for the answer", () => {
    const ch = getPublicChallenges().find((c) => c.id === "py-car-showroom-oop")!;
    const reply = generateBuiltInMentorReply({
      question: "Please just give me the full solution code right now",
      challenge: ch,
      code: ch.starterCode,
      lastResult: null,
      hintsUsed: 0,
    });
    expect(reply).not.toContain("self._cars: dict[str, Car]");
    expect(reply.toLowerCase()).toContain("won't spoil");
  });

  it("validates explain_back and hint modes via CoachRequestSchema", () => {
    const ok = CoachRequestSchema.safeParse({
      provider: "built-in",
      challengeTitle: "Variables",
      challengePrompt: "Explain is vs ==",
      userCode: "== compares value, is checks object identity",
      question: "Grade my explanation",
      mode: "explain_back",
      topMistakeTags: ["Mutability & State Traps"],
    });
    expect(ok.success).toBe(true);
  });
});

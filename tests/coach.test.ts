import { describe, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";
import { CoachRequestSchema } from "@/lib/schemas";
import { generateBuiltInMentorReply } from "@/lib/watchdog";
import { getPublicChallenges } from "@/server/challenges";

const mockGetServerSession = vi.fn();

vi.mock("@/server/auth", () => ({
  getServerSession: () => mockGetServerSession(),
}));

vi.mock("@/server/db/queries", () => ({
  logCoachCall: vi.fn(),
}));

describe("Socratic Coach & Security Guardrails", () => {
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

  it("rejects client apiKey, ollamaUrl, model, and provider in CoachRequestSchema", () => {
    const base = {
      challengeTitle: "Variables",
      challengePrompt: "Explain is vs ==",
      userCode: "== compares value, is checks object identity",
      question: "Grade my explanation",
      mode: "explain_back",
      topMistakeTags: ["Mutability & State Traps"],
    };
    expect(CoachRequestSchema.safeParse(base).success).toBe(true);
    expect(CoachRequestSchema.safeParse({ ...base, apiKey: "sk-123" }).success).toBe(false);
    expect(CoachRequestSchema.safeParse({ ...base, ollamaUrl: "http://evil" }).success).toBe(false);
    expect(CoachRequestSchema.safeParse({ ...base, model: "gpt-4o" }).success).toBe(false);
    expect(CoachRequestSchema.safeParse({ ...base, provider: "openai" }).success).toBe(false);
  });

  it("requires an authenticated session on /api/coach", async () => {
    const { POST } = await import("@/app/api/coach/route");
    mockGetServerSession.mockResolvedValueOnce(null);
    const res = await POST(
      new NextRequest("http://localhost/api/coach", {
        method: "POST",
        body: JSON.stringify({
          challengeTitle: "Test",
          challengePrompt: "Test prompt",
          userCode: "pass",
          question: "Help",
        }),
      })
    );
    expect(res.status).toBe(401);
  });
});

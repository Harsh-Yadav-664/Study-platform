import { describe, expect, it } from "vitest";
import { ALL_SERVER_CHALLENGES, getServerChallengeById } from "@/server/challenges";
import { gradePythonOnServer } from "@/server/pythonRunner";
import { checkRateLimit } from "@/server/rateLimit";

describe("Server grading & rate limiting", () => {
  it("runs all 18 server reference solutions cleanly against full + hidden tests", async () => {
    for (const ch of ALL_SERVER_CHALLENGES) {
      const res = await gradePythonOnServer({
        code: ch.referenceSolution,
        astRules: ch.astRules,
        tests: ch.tests,
      });
      if (res.runner === "unavailable") return;
      expect(res.ok, `${ch.id} failed server grade`).toBe(true);
      expect(res.passedCount).toBe(ch.tests.length);
      expect(res.astWarnings).toHaveLength(0);
    }
  }, 30_000);

  it("sanitizes hidden test failures without leaking hidden test code", async () => {
    const showroom = getServerChallengeById("py-car-showroom-oop")!;
    const res = await gradePythonOnServer({
      code: showroom.starterCode,
      astRules: showroom.astRules,
      tests: showroom.tests,
    });
    if (res.runner === "unavailable") return;
    expect(res.ok).toBe(false);
    const hiddenRes = res.testResults.find((t) => t.isHidden);
    expect(hiddenRes?.passed).toBe(false);
    expect(hiddenRes?.error?.rawMessage).toBe("Hidden verification case failed");
  });

  it("enforces sliding-window API rate limits", () => {
    const now = 1_000_000;
    const r1 = checkRateLimit("test:ip", 2, 60_000, now);
    const r2 = checkRateLimit("test:ip", 2, 60_000, now + 100);
    const r3 = checkRateLimit("test:ip", 2, 60_000, now + 200);
    expect(r1.allowed).toBe(true);
    expect(r2.allowed).toBe(true);
    expect(r3.allowed).toBe(false);
    expect(r3.retryAfterSeconds).toBeGreaterThan(0);
  });
});

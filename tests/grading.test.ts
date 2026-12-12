import { beforeEach, describe, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";
import { checkRateLimit } from "@/server/rateLimit";

const mockGetServerSession = vi.fn();
const mockLogSolutionSeenAttempt = vi.fn();

vi.mock("@/server/auth", () => ({
  getServerSession: () => mockGetServerSession(),
}));

vi.mock("@/server/db/queries", () => ({
  logSolutionSeenAttempt: (...args: unknown[]) => mockLogSolutionSeenAttempt(...args),
  logCoachCall: vi.fn(),
}));

describe("Locked API routes (/api/grade & /api/challenge/solution) & rate limiting", () => {
  beforeEach(() => {
    mockGetServerSession.mockReset();
    mockLogSolutionSeenAttempt.mockReset();
  });

  it("rejects unauthenticated requests to /api/grade with 401 and returns 503 when authenticated until Judge0 exists", async () => {
    const { POST } = await import("@/app/api/grade/route");

    mockGetServerSession.mockResolvedValueOnce(null);
    const unauthReq = new NextRequest("http://localhost/api/grade", {
      method: "POST",
      body: JSON.stringify({ challengeId: "py-car-showroom-oop", code: "pass", mode: "practice" }),
    });
    const unauthRes = await POST(unauthReq);
    expect(unauthRes.status).toBe(401);

    mockGetServerSession.mockResolvedValue({ user: { id: "u-grade-1", name: "Test", email: "t@e.com" } });

    const badReq = new NextRequest("http://localhost/api/grade", {
      method: "POST",
      body: JSON.stringify({ challengeId: "", code: "" }),
    });
    const badRes = await POST(badReq);
    expect(badRes.status).toBe(400);

    const validReq = new NextRequest("http://localhost/api/grade", {
      method: "POST",
      body: JSON.stringify({ challengeId: "py-car-showroom-oop", code: "class Car: pass", mode: "proving_ground" }),
    });
    const validRes = await POST(validReq);
    expect(validRes.status).toBe(503);
  });

  it("requires signed-in user for /api/challenge/solution and logs solution_seen", async () => {
    const { POST } = await import("@/app/api/challenge/solution/route");

    mockGetServerSession.mockResolvedValueOnce(null);
    const unauthRes = await POST(
      new NextRequest("http://localhost/api/challenge/solution", {
        method: "POST",
        body: JSON.stringify({ challengeId: "py-car-showroom-oop", mode: "practice" }),
      })
    );
    expect(unauthRes.status).toBe(401);

    mockGetServerSession.mockResolvedValue({ user: { id: "u-sol-1", name: "Test", email: "t@e.com" } });

    const blockedModeRes = await POST(
      new NextRequest("http://localhost/api/challenge/solution", {
        method: "POST",
        body: JSON.stringify({ challengeId: "py-car-showroom-oop", mode: "proving_ground" }),
      })
    );
    expect(blockedModeRes.status).toBe(403);

    const okRes = await POST(
      new NextRequest("http://localhost/api/challenge/solution", {
        method: "POST",
        body: JSON.stringify({ challengeId: "py-car-showroom-oop", mode: "practice" }),
      })
    );
    expect(okRes.status).toBe(200);
    const data = await okRes.json();
    expect(data.referenceSolution).toContain("class Showroom");
    expect(mockLogSolutionSeenAttempt).toHaveBeenCalledWith("u-sol-1", "py-car-showroom-oop");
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

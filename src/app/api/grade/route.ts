import { NextRequest, NextResponse } from "next/server";
import { GradeRequestSchema } from "@/lib/schemas";
import { getServerSession } from "@/server/auth";
import { getServerChallengeById } from "@/server/challenges";
import { submitToJudge0 } from "@/server/judge";
import { checkRateLimit } from "@/server/rateLimit";

export async function POST(req: NextRequest) {
  const session = await getServerSession();
  if (!session) {
    return NextResponse.json({ error: "Authentication required" }, { status: 401 });
  }

  const limit = checkRateLimit(`grade:${session.user.id}`, 30, 60_000);
  if (!limit.allowed) {
    return NextResponse.json(
      { error: `Rate limit exceeded. Try again in ${limit.retryAfterSeconds}s.` },
      { status: 429 }
    );
  }

  let jsonBody: unknown;
  try {
    jsonBody = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  const parsed = GradeRequestSchema.safeParse(jsonBody);
  if (!parsed.success) {
    return NextResponse.json(
      { error: "Validation error", issues: parsed.error.flatten() },
      { status: 400 }
    );
  }

  const challenge = getServerChallengeById(parsed.data.challengeId);
  if (!challenge) {
    return NextResponse.json({ error: "Challenge not found" }, { status: 404 });
  }

  const judgeRes = await submitToJudge0();
  if (!judgeRes) {
    return NextResponse.json(
      { error: "Graded runner unavailable: Judge0 CE is not configured yet (Phase 6)." },
      { status: 503 }
    );
  }

  return NextResponse.json({
    ...judgeRes,
    mode: parsed.data.mode,
    gradedAt: Date.now(),
  });
}

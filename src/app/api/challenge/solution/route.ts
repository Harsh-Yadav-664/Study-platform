import { NextRequest, NextResponse } from "next/server";
import { SolutionRequestSchema } from "@/lib/schemas";
import { getServerSession } from "@/server/auth";
import { getServerChallengeById } from "@/server/challenges";
import { logSolutionSeenAttempt } from "@/server/db/queries";
import { checkRateLimit } from "@/server/rateLimit";

export async function POST(req: NextRequest) {
  const session = await getServerSession();
  if (!session) {
    return NextResponse.json({ error: "Authentication required" }, { status: 401 });
  }

  const limit = checkRateLimit(`solution:${session.user.id}`, 20, 60_000);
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

  const parsed = SolutionRequestSchema.safeParse(jsonBody);
  if (!parsed.success) {
    return NextResponse.json(
      { error: "Reference solutions are only available in Practice Mode." },
      { status: 403 }
    );
  }

  const challenge = getServerChallengeById(parsed.data.challengeId);
  if (!challenge) {
    return NextResponse.json({ error: "Challenge not found" }, { status: 404 });
  }

  await logSolutionSeenAttempt(session.user.id, challenge.id);

  return NextResponse.json({
    referenceSolution: challenge.referenceSolution,
    solutionExplanation: challenge.solutionExplanation,
  });
}

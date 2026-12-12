import { NextRequest, NextResponse } from "next/server";
import { SolutionRequestSchema } from "@/lib/schemas";
import { getServerChallengeById } from "@/server/challenges";
import { checkRateLimit, getClientIdentifier } from "@/server/rateLimit";

export async function POST(req: NextRequest) {
  const clientIp = getClientIdentifier(req.headers);
  const limit = checkRateLimit(`solution:${clientIp}`, 20, 60_000);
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

  return NextResponse.json({
    referenceSolution: challenge.referenceSolution,
    solutionExplanation: challenge.solutionExplanation,
  });
}

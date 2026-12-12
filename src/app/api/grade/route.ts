import { NextRequest, NextResponse } from "next/server";
import { GradeRequestSchema } from "@/lib/schemas";
import { getServerChallengeById } from "@/server/challenges";
import { gradePythonOnServer } from "@/server/pythonRunner";
import { checkRateLimit, getClientIdentifier } from "@/server/rateLimit";

export async function POST(req: NextRequest) {
  const clientIp = getClientIdentifier(req.headers);
  const limit = checkRateLimit(`grade:${clientIp}`, 30, 60_000);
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

  const result = await gradePythonOnServer({
    code: parsed.data.code,
    astRules: challenge.astRules,
    tests: challenge.tests,
  });

  return NextResponse.json({
    ...result,
    mode: parsed.data.mode,
    gradedAt: Date.now(),
  });
}

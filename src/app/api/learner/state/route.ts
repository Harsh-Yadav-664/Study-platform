import { NextRequest, NextResponse } from "next/server";
import { LearnerStateMutationSchema } from "@/lib/schemas";
import { getServerSession } from "@/server/auth";
import {
  insertAttemptRow,
  loadLearnerStateFromDb,
  upsertEnrollmentRow,
  upsertMasteryRow,
  upsertReviewRow,
} from "@/server/db/queries";
import { checkRateLimit } from "@/server/rateLimit";

export async function GET() {
  const session = await getServerSession();
  if (!session) {
    return NextResponse.json({ error: "Authentication required" }, { status: 401 });
  }
  const state = await loadLearnerStateFromDb(session.user.id);
  return NextResponse.json({ state });
}

export async function POST(req: NextRequest) {
  const session = await getServerSession();
  if (!session) {
    return NextResponse.json({ error: "Authentication required" }, { status: 401 });
  }

  const limit = checkRateLimit(`learner:${session.user.id}`, 60, 60_000);
  if (!limit.allowed) {
    return NextResponse.json(
      { error: `Rate limit exceeded. Retry in ${limit.retryAfterSeconds}s.` },
      { status: 429 }
    );
  }

  let body: unknown;
  try {
    body = await req.json();
  } catch {
    return NextResponse.json({ error: "Invalid JSON body" }, { status: 400 });
  }

  const parsed = LearnerStateMutationSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json(
      { error: "Validation error", issues: parsed.error.flatten() },
      { status: 400 }
    );
  }

  const data = parsed.data;
  if (data.kind === "attempt") {
    const id = await insertAttemptRow({ userId: session.user.id, ...data });
    return NextResponse.json({ ok: true, id });
  }
  if (data.kind === "mastery") {
    await upsertMasteryRow(session.user.id, data.state);
    return NextResponse.json({ ok: true });
  }
  if (data.kind === "review") {
    await upsertReviewRow(session.user.id, data.card);
    return NextResponse.json({ ok: true });
  }
  if (data.kind === "enrollment") {
    await upsertEnrollmentRow({
      userId: session.user.id,
      pathId: data.pathId,
      profile: data.profile,
    });
    return NextResponse.json({ ok: true });
  }

  return NextResponse.json({ error: "Unsupported mutation" }, { status: 400 });
}

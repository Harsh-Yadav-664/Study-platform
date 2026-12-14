import { and, desc, eq } from "drizzle-orm";
import { getDb, isDatabaseConfigured } from "./index";
import { attempts, coachMessages, enrollments, mastery, mistakes, reviews } from "./schema";
import {
  BktState,
  ChallengeAttempt,
  MasteryStatus,
  PathId,
  SerializedFsrsCard,
  UserProfile,
} from "@/types/learning";

export interface HydratedLearnerState {
  profile: UserProfile;
  selectedPath: PathId;
  attempts: Record<string, ChallengeAttempt>;
  masteryBySkill: Record<string, BktState>;
  reviewCards: Record<string, SerializedFsrsCard>;
}

export async function loadLearnerStateFromDb(
  userId: string
): Promise<HydratedLearnerState | null> {
  if (!isDatabaseConfigured()) return null;

  try {
    const db = getDb();
    const [enrollmentRows, attemptRows, masteryRows, reviewRows] = await Promise.all([
      db.select().from(enrollments).where(eq(enrollments.userId, userId)).limit(1),
      db
        .select()
        .from(attempts)
        .where(eq(attempts.userId, userId))
        .orderBy(desc(attempts.createdAt)),
      db.select().from(mastery).where(eq(mastery.userId, userId)),
      db.select().from(reviews).where(eq(reviews.userId, userId)),
    ]);

    const enrollment = enrollmentRows[0];
    const profile: UserProfile = {
      targetRole:
        (enrollment?.targetRole as UserProfile["targetRole"]) || "AI/ML Engineer",
      timelineDays:
        enrollment?.timelineDays === 7 || enrollment?.timelineDays === 30
          ? enrollment.timelineDays
          : 14,
      dailyMinutes: enrollment?.dailyMinutes ?? 45,
      createdAt: enrollment?.startedAt?.getTime() ?? 0,
    };

    const selectedPath = (enrollment?.pathId as PathId) || "ml-python";

    const attemptsMap: Record<string, ChallengeAttempt> = {};
    for (const row of attemptRows) {
      const existing = attemptsMap[row.itemId];
      const rowPassed = row.passed;
      const rowSolvedSolo =
        rowPassed && row.hintsUsed === 0 && !row.solutionSeen;
      if (!existing) {
        attemptsMap[row.itemId] = {
          challengeId: row.itemId,
          solved: rowPassed,
          solvedSolo: rowSolvedSolo,
          hintsUsed: row.hintsUsed,
          revealedSolution: row.solutionSeen,
          runsCount: 1,
          failedRunsCount: rowPassed ? 0 : 1,
          mistakeTags: row.errorTags ?? [],
          lastCode: row.code,
          bestTimeSeconds: rowPassed && row.timeMs > 0 ? Math.round(row.timeMs / 1000) : undefined,
          updatedAt: row.createdAt.getTime(),
        };
      } else {
        existing.solved = existing.solved || rowPassed;
        existing.solvedSolo = existing.solvedSolo || rowSolvedSolo;
        existing.revealedSolution = existing.revealedSolution || row.solutionSeen;
        existing.hintsUsed = Math.max(existing.hintsUsed, row.hintsUsed);
        existing.runsCount += 1;
        existing.failedRunsCount += rowPassed ? 0 : 1;
        existing.mistakeTags = Array.from(
          new Set([...existing.mistakeTags, ...(row.errorTags ?? [])])
        ).slice(0, 10);
      }
    }

    const masteryMap: Record<string, BktState> = {};
    for (const m of masteryRows) {
      masteryMap[m.skillId] = {
        skillId: m.skillId,
        pKnown: m.pKnown,
        pLearn: m.pLearn,
        pGuess: m.pGuess,
        pSlip: m.pSlip,
        status: m.status as MasteryStatus,
        observations: m.observations,
        lastErrorKind:
          m.lastErrorKind === "syntax" ||
          m.lastErrorKind === "logic" ||
          m.lastErrorKind === "none"
            ? m.lastErrorKind
            : undefined,
        updatedAt: m.updatedAt.getTime(),
      };
    }

    const reviewsMap: Record<string, SerializedFsrsCard> = {};
    for (const r of reviewRows) {
      reviewsMap[r.skillId] = {
        skillId: r.skillId,
        due: r.due.toISOString(),
        stability: r.stability,
        difficulty: r.difficulty,
        elapsed_days: r.elapsedDays,
        scheduled_days: r.scheduledDays,
        learning_steps: r.learningSteps,
        reps: r.reps,
        lapses: r.lapses,
        state: r.state,
        last_review: r.lastReview ? r.lastReview.toISOString() : undefined,
      };
    }

    return {
      profile,
      selectedPath,
      attempts: attemptsMap,
      masteryBySkill: masteryMap,
      reviewCards: reviewsMap,
    };
  } catch {
    return null;
  }
}

export async function logSolutionSeenAttempt(
  userId: string,
  itemId: string
): Promise<void> {
  if (!isDatabaseConfigured()) return;
  const db = getDb();
  await db.insert(attempts).values({
    id: crypto.randomUUID(),
    userId,
    itemId,
    mode: "practice",
    code: "",
    passed: false,
    timeMs: 0,
    hintsUsed: 0,
    solutionSeen: true,
    errorTags: [],
  });
}

export async function logCoachCall(params: {
  userId: string;
  attemptId?: string;
  role: "user" | "assistant";
  content: string;
  model: string;
  tokensIn?: number;
  tokensOut?: number;
  costUsd?: number;
}): Promise<void> {
  if (!isDatabaseConfigured()) return;
  const db = getDb();
  await db.insert(coachMessages).values({
    id: crypto.randomUUID(),
    userId: params.userId,
    attemptId: params.attemptId ?? null,
    role: params.role,
    content: params.content,
    model: params.model,
    tokensIn: params.tokensIn ?? 0,
    tokensOut: params.tokensOut ?? 0,
    costUsd: params.costUsd ?? 0,
  });
}

export async function upsertMasteryRow(
  userId: string,
  state: BktState
): Promise<void> {
  if (!isDatabaseConfigured()) return;
  const db = getDb();
  await db
    .insert(mastery)
    .values({
      userId,
      skillId: state.skillId,
      pKnown: state.pKnown,
      pLearn: state.pLearn,
      pGuess: state.pGuess,
      pSlip: state.pSlip,
      status: state.status,
      observations: state.observations,
      lastErrorKind: state.lastErrorKind ?? null,
      updatedAt: new Date(state.updatedAt),
    })
    .onConflictDoUpdate({
      target: [mastery.userId, mastery.skillId],
      set: {
        pKnown: state.pKnown,
        status: state.status,
        observations: state.observations,
        lastErrorKind: state.lastErrorKind ?? null,
        updatedAt: new Date(state.updatedAt),
      },
    });
}

export async function upsertReviewRow(
  userId: string,
  card: SerializedFsrsCard
): Promise<void> {
  if (!isDatabaseConfigured()) return;
  const db = getDb();
  await db
    .insert(reviews)
    .values({
      userId,
      skillId: card.skillId,
      due: new Date(card.due),
      stability: card.stability,
      difficulty: card.difficulty,
      elapsedDays: card.elapsed_days,
      scheduledDays: card.scheduled_days,
      learningSteps: card.learning_steps,
      reps: card.reps,
      lapses: card.lapses,
      state: card.state,
      lastReview: card.last_review ? new Date(card.last_review) : null,
    })
    .onConflictDoUpdate({
      target: [reviews.userId, reviews.skillId],
      set: {
        due: new Date(card.due),
        stability: card.stability,
        difficulty: card.difficulty,
        elapsedDays: card.elapsed_days,
        scheduledDays: card.scheduled_days,
        learningSteps: card.learning_steps,
        reps: card.reps,
        lapses: card.lapses,
        state: card.state,
        lastReview: card.last_review ? new Date(card.last_review) : null,
      },
    });
}

export async function insertAttemptRow(params: {
  userId: string;
  itemId: string;
  mode: string;
  code: string;
  passed: boolean;
  timeMs: number;
  hintsUsed: number;
  solutionSeen: boolean;
  errorTags: string[];
}): Promise<string | null> {
  if (!isDatabaseConfigured()) return null;
  const db = getDb();
  const id = crypto.randomUUID();
  await db.insert(attempts).values({
    id,
    userId: params.userId,
    itemId: params.itemId,
    mode: params.mode,
    code: params.code,
    passed: params.passed,
    timeMs: params.timeMs,
    hintsUsed: params.hintsUsed,
    solutionSeen: params.solutionSeen,
    errorTags: params.errorTags,
  });

  for (const tag of params.errorTags) {
    const existing = await db
      .select()
      .from(mistakes)
      .where(and(eq(mistakes.userId, params.userId), eq(mistakes.tag, tag)))
      .limit(1);
    const match = existing[0];
    if (match) {
      await db
        .update(mistakes)
        .set({
          count: match.count + 1,
          lastSeen: new Date(),
          exampleAttemptId: id,
        })
        .where(and(eq(mistakes.userId, params.userId), eq(mistakes.tag, tag)));
    } else {
      await db.insert(mistakes).values({
        userId: params.userId,
        tag,
        count: 1,
        lastSeen: new Date(),
        exampleAttemptId: id,
      });
    }
  }

  return id;
}

export async function upsertEnrollmentRow(params: {
  userId: string;
  pathId: PathId;
  profile: UserProfile;
}): Promise<void> {
  if (!isDatabaseConfigured()) return;
  const db = getDb();
  const existing = await db
    .select()
    .from(enrollments)
    .where(eq(enrollments.userId, params.userId))
    .limit(1);

  if (existing[0]) {
    await db
      .update(enrollments)
      .set({
        pathId: params.pathId,
        targetRole: params.profile.targetRole,
        timelineDays: params.profile.timelineDays,
        dailyMinutes: params.profile.dailyMinutes,
      })
      .where(eq(enrollments.id, existing[0].id));
  } else {
    await db.insert(enrollments).values({
      id: crypto.randomUUID(),
      userId: params.userId,
      pathId: params.pathId,
      targetRole: params.profile.targetRole,
      timelineDays: params.profile.timelineDays,
      dailyMinutes: params.profile.dailyMinutes,
    });
  }
}

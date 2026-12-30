import { and, desc, eq, inArray, lte, sql } from "drizzle-orm";
import type { Grade } from "ts-fsrs";
import type { TrackId } from "@/content/tracks";
import { getDb } from "@/server/db";
import { attempts, cardReviews, studyPlans, topicProgress } from "@/server/db/schema";
import type { SerializedFsrsCard } from "@/types/learning";
import { scheduleInterviewCard } from "./reviews";
import type { Goal } from "./studyPlan";

/* ---------------- study plans ---------------- */

/** A track id, or "jd" for the plan built from a pasted job description. */
export type PlanKey = TrackId | "jd";

export type StudyPlanRow = typeof studyPlans.$inferSelect;

export async function getStudyPlan(userId: string, key: PlanKey): Promise<StudyPlanRow | null> {
  const db = await getDb();
  const rows = await db
    .select()
    .from(studyPlans)
    .where(and(eq(studyPlans.userId, userId), eq(studyPlans.planKey, key)))
    .limit(1);
  return rows[0] ?? null;
}

/** Every plan the learner has, newest first. */
export async function getStudyPlans(userId: string): Promise<StudyPlanRow[]> {
  const db = await getDb();
  return db.select().from(studyPlans).where(eq(studyPlans.userId, userId)).orderBy(desc(studyPlans.startedAt));
}

export async function saveStudyPlan(
  userId: string,
  key: PlanKey,
  input: { goal: Goal; source: "mine" | "everyone"; days: number; minutesPerDay: number; label?: string | null; topicIds?: string[] | null }
): Promise<void> {
  const db = await getDb();
  const now = new Date();
  const values = { ...input, label: input.label ?? null, topicIds: input.topicIds ?? null, startedAt: now, updatedAt: now };
  await db
    .insert(studyPlans)
    .values({ userId, planKey: key, ...values })
    .onConflictDoUpdate({ target: [studyPlans.userId, studyPlans.planKey], set: values });
}

export async function deleteStudyPlan(userId: string, key: PlanKey): Promise<void> {
  const db = await getDb();
  await db.delete(studyPlans).where(and(eq(studyPlans.userId, userId), eq(studyPlans.planKey, key)));
}

/** The plan's deadline: the end of its last day. */
export function planDeadline(p: Pick<StudyPlanRow, "startedAt" | "days">): Date {
  const end = new Date(p.startedAt);
  end.setUTCHours(0, 0, 0, 0);
  return new Date(end.getTime() + p.days * 86_400_000);
}

export function planDaysLeft(p: Pick<StudyPlanRow, "startedAt" | "days">, now = new Date()): number {
  return Math.max(1, Math.ceil((planDeadline(p).getTime() - now.getTime()) / 86_400_000));
}

/* ---------------- topic progress ---------------- */

export type TopicProgressRow = typeof topicProgress.$inferSelect;

export async function getTopicProgress(userId: string): Promise<Map<string, TopicProgressRow>> {
  const db = await getDb();
  const rows = await db.select().from(topicProgress).where(eq(topicProgress.userId, userId));
  return new Map(rows.map((r) => [r.topicId, r]));
}

async function upsertProgress(userId: string, topicId: string, set: Partial<TopicProgressRow>) {
  const db = await getDb();
  await db
    .insert(topicProgress)
    .values({ userId, topicId, ...set, updatedAt: new Date() })
    .onConflictDoUpdate({ target: [topicProgress.userId, topicProgress.topicId], set: { ...set, updatedAt: new Date() } });
}

/** One more sign that a topic hasn't settled (see effectiveReviews in studyPlan.ts). */
export async function bumpShaky(userId: string, topicId: string): Promise<void> {
  const db = await getDb();
  await db
    .insert(topicProgress)
    .values({ userId, topicId, shaky: 1, updatedAt: new Date() })
    .onConflictDoUpdate({
      target: [topicProgress.userId, topicProgress.topicId],
      set: { shaky: sql`${topicProgress.shaky} + 1`, updatedAt: new Date() },
    });
}

export async function markTopicRead(userId: string, topicId: string, depth: "brief" | "deep"): Promise<void> {
  await upsertProgress(userId, topicId, depth === "deep" ? { deepRead: true, briefRead: true } : { briefRead: true });
}

/**
 * Store the first-try score of a full quick check. The first full check finishes the topic;
 * later ones (from the recall queue) count as reviews.
 */
export async function recordTopicCheck(
  userId: string,
  topicId: string,
  right: number,
  total: number,
  existing: TopicProgressRow | undefined
): Promise<{ completed: boolean; reviewed: boolean }> {
  const now = new Date();
  if (!existing?.completedAt) {
    await upsertProgress(userId, topicId, { checksRight: right, checksTotal: total, completedAt: now });
    return { completed: true, reviewed: false };
  }
  // A recall that goes badly restarts the spacing instead of counting as a review.
  const good = right / Math.max(1, total) >= 0.75;
  await upsertProgress(userId, topicId, {
    checksRight: right,
    checksTotal: total,
    reviewCount: good ? existing.reviewCount + 1 : 0,
    lastReviewAt: now,
    // A good recall settles a shaky topic; spacing goes back to normal.
    ...(good ? { shaky: 0 } : {}),
  });
  return { completed: false, reviewed: good };
}

/** The learner's own quick-check answers, by attempt id. */
export async function topicAttempts(userId: string, ids: string[]) {
  if (ids.length === 0) return [];
  const db = await getDb();
  return db
    .select({ id: attempts.id, itemId: attempts.itemId, passed: attempts.passed, mode: attempts.mode })
    .from(attempts)
    .where(and(eq(attempts.userId, userId), inArray(attempts.id, ids)));
}

/* ---------------- interview cards ---------------- */

export async function cardStates(userId: string): Promise<Map<string, SerializedFsrsCard & { dueDate: Date }>> {
  const db = await getDb();
  const rows = await db.select().from(cardReviews).where(eq(cardReviews.userId, userId));
  return new Map(
    rows.map((r) => [
      r.cardId,
      {
        skillId: r.cardId,
        due: r.due.toISOString(),
        dueDate: r.due,
        stability: r.stability,
        difficulty: r.difficulty,
        elapsed_days: r.elapsedDays,
        scheduled_days: r.scheduledDays,
        learning_steps: r.learningSteps,
        reps: r.reps,
        lapses: r.lapses,
        state: r.state,
        last_review: r.lastReview?.toISOString(),
      },
    ])
  );
}

export async function dueCardIds(userId: string, now = new Date()): Promise<string[]> {
  const db = await getDb();
  const rows = await db
    .select({ cardId: cardReviews.cardId })
    .from(cardReviews)
    .where(and(eq(cardReviews.userId, userId), lte(cardReviews.due, now)))
    .orderBy(cardReviews.due);
  return rows.map((r) => r.cardId);
}

export async function rateCard(
  userId: string,
  cardId: string,
  grade: Grade,
  daysToDeadline: number | null
): Promise<SerializedFsrsCard> {
  const db = await getDb();
  const rows = await db
    .select()
    .from(cardReviews)
    .where(and(eq(cardReviews.userId, userId), eq(cardReviews.cardId, cardId)))
    .limit(1);
  const r = rows[0];
  const existing: SerializedFsrsCard | undefined = r
    ? {
        skillId: r.cardId,
        due: r.due.toISOString(),
        stability: r.stability,
        difficulty: r.difficulty,
        elapsed_days: r.elapsedDays,
        scheduled_days: r.scheduledDays,
        learning_steps: r.learningSteps,
        reps: r.reps,
        lapses: r.lapses,
        state: r.state,
        last_review: r.lastReview?.toISOString(),
      }
    : undefined;
  const next = scheduleInterviewCard(existing, cardId, grade, daysToDeadline);
  const values = {
    userId,
    cardId,
    due: new Date(next.due),
    stability: next.stability,
    difficulty: next.difficulty,
    elapsedDays: next.elapsed_days,
    scheduledDays: next.scheduled_days,
    learningSteps: next.learning_steps,
    reps: next.reps,
    lapses: next.lapses,
    state: next.state,
    lastReview: next.last_review ? new Date(next.last_review) : null,
  };
  await db.insert(cardReviews).values(values).onConflictDoUpdate({ target: [cardReviews.userId, cardReviews.cardId], set: values });
  return next;
}

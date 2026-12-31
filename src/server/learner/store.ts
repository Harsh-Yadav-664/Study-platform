import { randomUUID } from "node:crypto";
import { and, desc, eq, gte, inArray, lte, sql } from "drizzle-orm";
import type { PathId } from "@/content/schema";
import { getDb } from "@/server/db";
import {
  learnerPrefs,
  attempts,
  cardReviews,
  coachMessages,
  dailyChallenges,
  exams,
  problemSubmissions,
  streaks,
  enrollments,
  interviewSessions,
  itemEvents,
  mastery,
  mistakes,
  placementRuns,
  reviews,
  studyPlans,
  topicProgress,
} from "@/server/db/schema";
import { createInitialBktState, classifyMastery, updateBktState, type BktObservation } from "./bkt";
import { gradeFromOutcome, scheduleReviewCard } from "./reviews";
import type { BktState, SerializedFsrsCard } from "@/types/learning";

/* ---------------- enrollment ---------------- */

export type Enrollment = typeof enrollments.$inferSelect;

export async function getEnrollment(userId: string): Promise<Enrollment | null> {
  const db = await getDb();
  const rows = await db.select().from(enrollments).where(eq(enrollments.userId, userId)).limit(1);
  return rows[0] ?? null;
}

export async function saveEnrollment(
  userId: string,
  input: { pathId: PathId; dailyMinutes: number; targetDate: Date | null }
): Promise<void> {
  const db = await getDb();
  const timelineDays = input.targetDate
    ? Math.max(1, Math.ceil((input.targetDate.getTime() - Date.now()) / 86_400_000))
    : 30;
  await db
    .insert(enrollments)
    .values({
      id: randomUUID(),
      userId,
      pathId: input.pathId,
      dailyMinutes: input.dailyMinutes,
      targetDate: input.targetDate,
      timelineDays,
    })
    .onConflictDoUpdate({
      target: enrollments.userId,
      set: { pathId: input.pathId, dailyMinutes: input.dailyMinutes, targetDate: input.targetDate, timelineDays },
    });
}

/* ---------------- mastery ---------------- */

function rowToBkt(r: typeof mastery.$inferSelect): BktState {
  return {
    skillId: r.skillId,
    pKnown: r.pKnown,
    pLearn: r.pLearn,
    pGuess: r.pGuess,
    pSlip: r.pSlip,
    status: classifyMastery(r.pKnown),
    observations: r.observations,
    lastErrorKind: (r.lastErrorKind as BktState["lastErrorKind"]) ?? undefined,
    updatedAt: r.updatedAt.getTime(),
  };
}

export async function getMasteryMap(userId: string): Promise<Record<string, BktState>> {
  const db = await getDb();
  const rows = await db.select().from(mastery).where(eq(mastery.userId, userId));
  return Object.fromEntries(rows.map((r) => [r.skillId, rowToBkt(r)]));
}

export async function writeMastery(userId: string, s: BktState): Promise<void> {
  const db = await getDb();
  const values = {
    userId,
    skillId: s.skillId,
    pKnown: s.pKnown,
    pLearn: s.pLearn,
    pGuess: s.pGuess,
    pSlip: s.pSlip,
    status: s.status,
    observations: s.observations,
    lastErrorKind: s.lastErrorKind ?? null,
    updatedAt: new Date(s.updatedAt),
  };
  await db
    .insert(mastery)
    .values(values)
    .onConflictDoUpdate({ target: [mastery.userId, mastery.skillId], set: values });
}

export async function observeSkill(userId: string, skillId: string, obs: BktObservation): Promise<BktState> {
  const db = await getDb();
  const rows = await db
    .select()
    .from(mastery)
    .where(and(eq(mastery.userId, userId), eq(mastery.skillId, skillId)))
    .limit(1);
  const prev = rows[0] ? rowToBkt(rows[0]) : createInitialBktState(skillId);
  const next = updateBktState(prev, obs);
  await writeMastery(userId, next);
  return next;
}

/** Seeds mastery from a placement result (pKnown per skill). */
export async function seedMastery(userId: string, pKnownBySkill: Record<string, number>): Promise<void> {
  for (const [skillId, pKnown] of Object.entries(pKnownBySkill)) {
    const base = createInitialBktState(skillId);
    await writeMastery(userId, { ...base, pKnown, status: classifyMastery(pKnown) });
  }
}

/* ---------------- attempts & item events ---------------- */

export type AttemptMode = "practice" | "check" | "review" | "placement" | "interview" | "topic" | "pretest" | "explain";

export async function recordAttempt(input: {
  userId: string;
  itemId: string;
  mode: AttemptMode;
  code?: string;
  passed: boolean;
  timeMs: number;
  hintsUsed: number;
  solutionSeen: boolean;
  errorTags: string[];
  confidence?: number | null;
}): Promise<string> {
  const db = await getDb();
  const id = randomUUID();
  await db.insert(attempts).values({
    id,
    userId: input.userId,
    itemId: input.itemId,
    mode: input.mode,
    code: (input.code ?? "").slice(0, 20_000),
    passed: input.passed,
    timeMs: Math.max(0, Math.min(input.timeMs, 3_600_000)),
    hintsUsed: input.hintsUsed,
    solutionSeen: input.solutionSeen,
    errorTags: input.errorTags,
    confidence: input.confidence ?? null,
  });
  return id;
}

/** Attempts on this item in the last `hours` (placement excluded). Used for "first try counts". */
export async function recentAttemptCount(userId: string, itemId: string, hours = 24): Promise<number> {
  const db = await getDb();
  const since = new Date(Date.now() - hours * 3_600_000);
  const rows = await db
    .select({ n: sql<number>`count(*)::int` })
    .from(attempts)
    .where(
      and(
        eq(attempts.userId, userId),
        eq(attempts.itemId, itemId),
        gte(attempts.createdAt, since),
        inArray(attempts.mode, ["practice", "check", "review", "interview"])
      )
    );
  return Number(rows[0]?.n ?? 0);
}

export async function failedPracticeAttempts(userId: string, itemId: string): Promise<number> {
  const db = await getDb();
  const rows = await db
    .select({ n: sql<number>`count(*)::int` })
    .from(attempts)
    .where(and(eq(attempts.userId, userId), eq(attempts.itemId, itemId), eq(attempts.passed, false)));
  return Number(rows[0]?.n ?? 0);
}

export async function attemptsForItems(userId: string, itemIds: string[]) {
  if (itemIds.length === 0) return [];
  const db = await getDb();
  return db
    .select({
      itemId: attempts.itemId,
      passed: attempts.passed,
      mode: attempts.mode,
      hintsUsed: attempts.hintsUsed,
      solutionSeen: attempts.solutionSeen,
      createdAt: attempts.createdAt,
    })
    .from(attempts)
    .where(and(eq(attempts.userId, userId), inArray(attempts.itemId, itemIds)))
    .orderBy(attempts.createdAt);
}

export async function attemptCountsByItem(userId: string): Promise<Map<string, number>> {
  const db = await getDb();
  const rows = await db
    .select({ itemId: attempts.itemId, n: sql<number>`count(*)::int` })
    .from(attempts)
    .where(eq(attempts.userId, userId))
    .groupBy(attempts.itemId);
  return new Map(rows.map((r) => [r.itemId, Number(r.n)]));
}

export type ItemEventKind = "hint" | "approaches" | "solution";

export async function logItemEvent(userId: string, itemId: string, kind: ItemEventKind, level = 0) {
  const db = await getDb();
  await db.insert(itemEvents).values({ id: randomUUID(), userId, itemId, kind, level });
}

/** Help used on an item (server-recorded, so the client can't hide it). */
export async function helpUsed(
  userId: string,
  itemId: string
): Promise<{ hints: number; approachesSeen: boolean; solutionSeen: boolean }> {
  const db = await getDb();
  const rows = await db
    .select({ kind: itemEvents.kind, level: itemEvents.level })
    .from(itemEvents)
    .where(and(eq(itemEvents.userId, userId), eq(itemEvents.itemId, itemId)));
  const hints = rows.filter((r) => r.kind === "hint").reduce((m, r) => Math.max(m, r.level), 0);
  return {
    hints,
    approachesSeen: rows.some((r) => r.kind === "approaches"),
    solutionSeen: rows.some((r) => r.kind === "solution"),
  };
}

/* ---------------- reviews (FSRS) ---------------- */

function rowToCard(r: typeof reviews.$inferSelect): SerializedFsrsCard {
  return {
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
    last_review: r.lastReview?.toISOString(),
  };
}

export async function scheduleSkillReview(
  userId: string,
  skillId: string,
  outcome: { passed: boolean; hintsUsed: number; timeSeconds: number }
): Promise<SerializedFsrsCard> {
  const db = await getDb();
  const rows = await db
    .select()
    .from(reviews)
    .where(and(eq(reviews.userId, userId), eq(reviews.skillId, skillId)))
    .limit(1);
  const next = scheduleReviewCard(rows[0] ? rowToCard(rows[0]) : undefined, skillId, gradeFromOutcome(outcome));
  const values = {
    userId,
    skillId,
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
  await db.insert(reviews).values(values).onConflictDoUpdate({ target: [reviews.userId, reviews.skillId], set: values });
  return next;
}

export async function dueReviewSkills(userId: string, now = new Date()): Promise<string[]> {
  const db = await getDb();
  const rows = await db
    .select({ skillId: reviews.skillId })
    .from(reviews)
    .where(and(eq(reviews.userId, userId), lte(reviews.due, now)))
    .orderBy(reviews.due);
  return rows.map((r) => r.skillId);
}

export async function upcomingReviews(userId: string) {
  const db = await getDb();
  return db
    .select({ skillId: reviews.skillId, due: reviews.due, reps: reviews.reps })
    .from(reviews)
    .where(eq(reviews.userId, userId))
    .orderBy(reviews.due);
}

/* ---------------- mistakes ---------------- */

export async function bumpMistakes(userId: string, tags: string[], attemptId: string): Promise<void> {
  if (tags.length === 0) return;
  const db = await getDb();
  for (const tag of tags) {
    await db
      .insert(mistakes)
      .values({ userId, tag, count: 1, lastSeen: new Date(), exampleAttemptId: attemptId })
      .onConflictDoUpdate({
        target: [mistakes.userId, mistakes.tag],
        set: { count: sql`${mistakes.count} + 1`, lastSeen: new Date(), exampleAttemptId: attemptId },
      });
  }
}

/** Attempts by id for this user only (the mistake notebook shows the learner's own example code). */
export async function attemptsByIds(userId: string, ids: string[]) {
  if (ids.length === 0) return [];
  const db = await getDb();
  return db
    .select({ id: attempts.id, itemId: attempts.itemId, code: attempts.code, mode: attempts.mode, createdAt: attempts.createdAt })
    .from(attempts)
    .where(and(eq(attempts.userId, userId), inArray(attempts.id, ids)));
}

export async function topMistakes(userId: string, limit = 8) {
  const db = await getDb();
  return db
    .select()
    .from(mistakes)
    .where(eq(mistakes.userId, userId))
    .orderBy(desc(mistakes.count), desc(mistakes.lastSeen))
    .limit(limit);
}

/* ---------------- proof ---------------- */

/**
 * "Solved alone": first tries on solo checks, reviews and interview questions,
 * passed with no hints and no solution. This is the number that predicts an interview.
 */
export async function soloStats(userId: string) {
  const db = await getDb();
  const rows = await db
    .select({
      itemId: attempts.itemId,
      passed: attempts.passed,
      hintsUsed: attempts.hintsUsed,
      solutionSeen: attempts.solutionSeen,
      mode: attempts.mode,
      createdAt: attempts.createdAt,
    })
    .from(attempts)
    .where(and(eq(attempts.userId, userId), inArray(attempts.mode, ["check", "review", "interview"])))
    .orderBy(attempts.createdAt);
  const firstTry = new Map<string, (typeof rows)[number]>();
  for (const r of rows) if (!firstTry.has(r.itemId)) firstTry.set(r.itemId, r);
  const firsts = [...firstTry.values()];
  const alone = firsts.filter((r) => r.passed && r.hintsUsed === 0 && !r.solutionSeen).length;
  const days = new Set(rows.map((r) => r.createdAt.toISOString().slice(0, 10)));
  return { attempted: firsts.length, solvedAlone: alone, rate: firsts.length ? alone / firsts.length : 0, activeDays: days.size };
}

export async function practiceTotals(userId: string) {
  const db = await getDb();
  const rows = await db
    .select({ n: sql<number>`count(*)::int`, passed: sql<number>`count(*) filter (where ${attempts.passed})::int` })
    .from(attempts)
    .where(eq(attempts.userId, userId));
  return { attempts: Number(rows[0]?.n ?? 0), passed: Number(rows[0]?.passed ?? 0) };
}

/* ---------------- placement & interview rows ---------------- */

export async function getPlacementRun(userId: string, id: string) {
  const db = await getDb();
  const rows = await db
    .select()
    .from(placementRuns)
    .where(and(eq(placementRuns.id, id), eq(placementRuns.userId, userId)))
    .limit(1);
  return rows[0] ?? null;
}

export async function createPlacementRun(userId: string, pathId: string, state: Record<string, unknown>) {
  const db = await getDb();
  const id = randomUUID();
  await db.insert(placementRuns).values({ id, userId, pathId, state, done: false });
  return id;
}

export async function updatePlacementRun(id: string, state: Record<string, unknown>, done: boolean) {
  const db = await getDb();
  await db
    .update(placementRuns)
    .set({ state, done, finishedAt: done ? new Date() : null })
    .where(eq(placementRuns.id, id));
}

export async function latestFinishedPlacement(userId: string) {
  const db = await getDb();
  const rows = await db
    .select()
    .from(placementRuns)
    .where(and(eq(placementRuns.userId, userId), eq(placementRuns.done, true)))
    .orderBy(desc(placementRuns.finishedAt))
    .limit(1);
  return rows[0] ?? null;
}

export async function createInterview(userId: string, pathId: string, itemIds: string[], minutes: number) {
  const db = await getDb();
  const id = randomUUID();
  const now = new Date();
  await db.insert(interviewSessions).values({
    id,
    userId,
    pathId,
    itemIds,
    startedAt: now,
    endsAt: new Date(now.getTime() + minutes * 60_000),
  });
  return id;
}

export async function getInterview(userId: string, id: string) {
  const db = await getDb();
  const rows = await db
    .select()
    .from(interviewSessions)
    .where(and(eq(interviewSessions.id, id), eq(interviewSessions.userId, userId)))
    .limit(1);
  return rows[0] ?? null;
}

export async function activeInterviewForItem(userId: string, itemId: string) {
  const db = await getDb();
  const rows = await db
    .select()
    .from(interviewSessions)
    .where(and(eq(interviewSessions.userId, userId), gte(interviewSessions.endsAt, new Date())));
  return rows.find((r) => !r.finishedAt && r.itemIds.includes(itemId)) ?? null;
}

export async function finishInterview(id: string, report: Record<string, unknown>) {
  const db = await getDb();
  await db.update(interviewSessions).set({ finishedAt: new Date(), report }).where(eq(interviewSessions.id, id));
}

export async function listInterviews(userId: string) {
  const db = await getDb();
  return db
    .select()
    .from(interviewSessions)
    .where(eq(interviewSessions.userId, userId))
    .orderBy(desc(interviewSessions.startedAt))
    .limit(10);
}

export async function logCoachMessage(input: {
  userId: string;
  role: "user" | "assistant";
  content: string;
  model: string;
  tokensIn?: number;
  tokensOut?: number;
  costUsd?: number;
}) {
  const db = await getDb();
  await db.insert(coachMessages).values({
    id: randomUUID(),
    userId: input.userId,
    role: input.role,
    content: input.content.slice(0, 4000),
    model: input.model,
    tokensIn: input.tokensIn ?? 0,
    tokensOut: input.tokensOut ?? 0,
    costUsd: input.costUsd ?? 0,
  });
}

/* ---------------- guest -> account ---------------- */

/** When a guest links an email or Google account, their progress moves with them. */
export async function moveLearnerData(fromUserId: string, toUserId: string): Promise<void> {
  if (fromUserId === toUserId) return;
  const db = await getDb();
  await db.transaction(async (tx) => {
    for (const table of [attempts, itemEvents, placementRuns, interviewSessions, coachMessages, exams, problemSubmissions]) {
      await tx.update(table).set({ userId: toUserId }).where(eq(table.userId, fromUserId));
    }
    const targetEnrollment = await tx.select().from(enrollments).where(eq(enrollments.userId, toUserId)).limit(1);
    if (targetEnrollment.length === 0) {
      await tx.update(enrollments).set({ userId: toUserId }).where(eq(enrollments.userId, fromUserId));
    }
    // Rows keyed by (user, skill|tag): keep the account's own row if both exist.
    await tx.execute(sql`
      insert into ${mastery} (user_id, skill_id, p_known, p_learn, p_guess, p_slip, status, observations, last_error_kind, updated_at)
      select ${toUserId}, skill_id, p_known, p_learn, p_guess, p_slip, status, observations, last_error_kind, updated_at
      from ${mastery} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${reviews} (user_id, skill_id, due, stability, difficulty, elapsed_days, scheduled_days, learning_steps, reps, lapses, state, last_review)
      select ${toUserId}, skill_id, due, stability, difficulty, elapsed_days, scheduled_days, learning_steps, reps, lapses, state, last_review
      from ${reviews} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${mistakes} (user_id, tag, count, last_seen, example_attempt_id)
      select ${toUserId}, tag, count, last_seen, example_attempt_id
      from ${mistakes} where user_id = ${fromUserId}
      on conflict (user_id, tag) do update set count = ${mistakes}.count + excluded.count`);
    await tx.execute(sql`
      insert into ${studyPlans} (user_id, plan_key, label, topic_ids, goal, source, days, minutes_per_day, started_at, updated_at)
      select ${toUserId}, plan_key, label, topic_ids, goal, source, days, minutes_per_day, started_at, updated_at
      from ${studyPlans} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${topicProgress} (user_id, topic_id, brief_read, deep_read, checks_right, checks_total, completed_at, review_count, last_review_at, updated_at)
      select ${toUserId}, topic_id, brief_read, deep_read, checks_right, checks_total, completed_at, review_count, last_review_at, updated_at
      from ${topicProgress} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${cardReviews} (user_id, card_id, due, stability, difficulty, elapsed_days, scheduled_days, learning_steps, reps, lapses, state, last_review)
      select ${toUserId}, card_id, due, stability, difficulty, elapsed_days, scheduled_days, learning_steps, reps, lapses, state, last_review
      from ${cardReviews} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${dailyChallenges} (user_id, day, check_ids, done, counted, "right", completed_at)
      select ${toUserId}, day, check_ids, done, counted, "right", completed_at
      from ${dailyChallenges} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${streaks} (user_id, current, best, last_day, freezes, freezes_used, updated_at)
      select ${toUserId}, current, best, last_day, freezes, freezes_used, updated_at
      from ${streaks} where user_id = ${fromUserId}
      on conflict do nothing`);
    await tx.execute(sql`
      insert into ${learnerPrefs} (user_id, focus_track, updated_at)
      select ${toUserId}, focus_track, updated_at
      from ${learnerPrefs} where user_id = ${fromUserId}
      on conflict do nothing`);
  });
}

/** The subject the learner chose to focus on, or null when they never chose one. */
export async function getFocusPref(userId: string): Promise<string | null> {
  const db = await getDb();
  const rows = await db.select({ f: learnerPrefs.focusTrack }).from(learnerPrefs).where(eq(learnerPrefs.userId, userId)).limit(1);
  return rows[0]?.f ?? null;
}

export async function setFocusPref(userId: string, track: string): Promise<void> {
  const db = await getDb();
  await db
    .insert(learnerPrefs)
    .values({ userId, focusTrack: track, updatedAt: new Date() })
    .onConflictDoUpdate({ target: learnerPrefs.userId, set: { focusTrack: track, updatedAt: new Date() } });
}

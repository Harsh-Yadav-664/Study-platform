import { and, eq } from "drizzle-orm";
import { getDb } from "@/server/db";
import { dailyChallenges, streaks } from "@/server/db/schema";
import { EMPTY_STREAK, type StreakState } from "./streak";

export async function getStreak(userId: string): Promise<StreakState> {
  const db = await getDb();
  const [r] = await db.select().from(streaks).where(eq(streaks.userId, userId)).limit(1);
  if (!r) return EMPTY_STREAK;
  return { current: r.current, best: r.best, lastDay: r.lastDay, freezes: r.freezes, freezesUsed: r.freezesUsed };
}

export async function saveStreak(userId: string, s: StreakState): Promise<void> {
  const db = await getDb();
  const row = { ...s, updatedAt: new Date() };
  await db.insert(streaks).values({ userId, ...row }).onConflictDoUpdate({ target: streaks.userId, set: row });
}

export type DailyRow = typeof dailyChallenges.$inferSelect;

export async function getDaily(userId: string, day: string): Promise<DailyRow | null> {
  const db = await getDb();
  const [r] = await db
    .select()
    .from(dailyChallenges)
    .where(and(eq(dailyChallenges.userId, userId), eq(dailyChallenges.day, day)))
    .limit(1);
  return r ?? null;
}

/** The day's set is drawn once and kept, so a reload shows the same questions. */
export async function createDaily(userId: string, day: string, checkIds: string[]): Promise<DailyRow> {
  const db = await getDb();
  await db.insert(dailyChallenges).values({ userId, day, checkIds }).onConflictDoNothing();
  return (await getDaily(userId, day))!;
}

export async function finishDaily(userId: string, day: string, right: number, counted: boolean): Promise<void> {
  const db = await getDb();
  await db
    .update(dailyChallenges)
    .set({ done: true, counted, right, completedAt: new Date() })
    .where(and(eq(dailyChallenges.userId, userId), eq(dailyChallenges.day, day)));
}

import { randomUUID } from "node:crypto";
import { and, desc, eq } from "drizzle-orm";
import { getDb } from "@/server/db";
import { explainEvents, teachbacks } from "@/server/db/schema";
import type { ExplainStyle } from "./teaching";

export async function recordExplain(input: {
  userId: string;
  topicId: string;
  style: ExplainStyle;
  point: number | null;
  source: "llm" | "built-in";
}): Promise<string> {
  const db = await getDb();
  const id = randomUUID();
  await db.insert(explainEvents).values({ id, ...input });
  return id;
}

/** The learner's answer to "did that one click?". Returns the topic, or null if the event isn't theirs. */
export async function rateExplain(userId: string, id: string, clicked: boolean): Promise<{ topicId: string; already: boolean } | null> {
  const db = await getDb();
  const [row] = await db
    .select({ topicId: explainEvents.topicId, clicked: explainEvents.clicked })
    .from(explainEvents)
    .where(and(eq(explainEvents.id, id), eq(explainEvents.userId, userId)))
    .limit(1);
  if (!row) return null;
  await db.update(explainEvents).set({ clicked }).where(and(eq(explainEvents.id, id), eq(explainEvents.userId, userId)));
  return { topicId: row.topicId, already: row.clicked !== null };
}

/** Every explanation the learner asked for, newest first (enough to learn what works for them). */
export async function explainHistory(userId: string, limit = 400) {
  const db = await getDb();
  return db
    .select({ topicId: explainEvents.topicId, style: explainEvents.style, clicked: explainEvents.clicked })
    .from(explainEvents)
    .where(eq(explainEvents.userId, userId))
    .orderBy(desc(explainEvents.createdAt))
    .limit(limit);
}

export async function recordTeachback(input: {
  userId: string;
  topicId: string;
  covered: number;
  total: number;
  source: "llm" | "self";
}): Promise<void> {
  const db = await getDb();
  await db.insert(teachbacks).values({ id: randomUUID(), ...input });
}

export async function lastTeachback(userId: string, topicId: string) {
  const db = await getDb();
  const [row] = await db
    .select({ covered: teachbacks.covered, total: teachbacks.total, createdAt: teachbacks.createdAt })
    .from(teachbacks)
    .where(and(eq(teachbacks.userId, userId), eq(teachbacks.topicId, topicId)))
    .orderBy(desc(teachbacks.createdAt))
    .limit(1);
  return row ?? null;
}

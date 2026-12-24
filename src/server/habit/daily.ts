import { and, eq, gte, inArray } from "drizzle-orm";
import { allTopics, checkId, getCheck, hasRoadmap, type TopicWithStage } from "@/content/roadmap";
import type { TrackId } from "@/content/tracks";
import { seededRandom } from "@/lib/rand";
import { getDb } from "@/server/db";
import { attempts } from "@/server/db/schema";
import { codeLangPref, keepForLang } from "@/server/codeLang";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { buildQuiz, type QuizInput, type QuizProgress } from "@/server/quiz";
import { toPublicCheck, type PublicCheck } from "@/server/roadmap";
import { focusTrack } from "@/server/tracks";
import * as hs from "./store";
import { countDay, istDay, liveStreak, type StreakState, type StreakUpdate } from "./streak";

/** Questions in a day's challenge: one due review, then fresh ones from the learner's path. */
export const DAILY_SIZE = 3;
const FRESH_WINDOW = 8;

export interface DailyInput {
  topics: readonly TopicWithStage[];
  progress: ReadonlyMap<string, QuizProgress>;
  seen: ReadonlyMap<string, number>;
  deadline: Date | null;
  now: Date;
  keep?: QuizInput["keep"];
}

/**
 * The day's questions (pure, seeded by learner and day so a reload draws the same set).
 * First a recall from a weak or due topic (or one studied, or the track's start), then
 * fresh questions from the next topics not finished yet, in roadmap order.
 */
export function pickDaily(input: DailyInput, seed: string, size = DAILY_SIZE): string[] {
  const rand = seededRandom(seed);
  const out: string[] = [];
  const review = buildQuiz({ ...input, rand }, { scope: "weak", count: 1 }).picks;
  for (const p of review) out.push(checkId(p.topic.id, p.index));
  const next = input.topics.filter((t) => !input.progress.get(t.id)?.completedAt).slice(0, FRESH_WINDOW);
  const pool = next.length > 0 ? next : input.topics;
  const fresh = buildQuiz({ ...input, topics: pool, rand }, { scope: "all", count: size + 2 }).picks;
  for (const p of fresh) {
    const id = checkId(p.topic.id, p.index);
    if (out.length >= size) break;
    if (!out.includes(id)) out.push(id);
  }
  return out;
}

export interface DailyView {
  day: string;
  track: TrackId;
  checks: PublicCheck[];
  done: boolean;
  counted: boolean;
  right: number;
  streak: { current: number; best: number; freezes: number; alive: boolean; doneToday: boolean };
}

function streakView(s: StreakState, day: string): DailyView["streak"] {
  const live = liveStreak(s, day);
  return { current: live.current, best: s.best, freezes: s.freezes, alive: live.alive, doneToday: live.doneToday };
}

export async function getStreakView(userId: string): Promise<DailyView["streak"]> {
  return streakView(await hs.getStreak(userId), istDay());
}

export async function getDailyView(userId: string): Promise<DailyView | null> {
  const day = istDay();
  const track = await focusTrack(userId);
  const usable: TrackId | null = hasRoadmap(track) ? track : null;
  if (!usable) return null;
  let row = await hs.getDaily(userId, day);
  if (!row) {
    const [progress, plan, seen, lang] = await Promise.all([
      rs.getTopicProgress(userId),
      rs.getStudyPlan(userId, usable),
      store.attemptCountsByItem(userId),
      codeLangPref(),
    ]);
    const ids = pickDaily(
      {
        topics: allTopics(usable),
        progress,
        seen,
        deadline: plan ? rs.planDeadline(plan) : null,
        now: new Date(),
        keep: (t, c) => keepForLang(t.track, c, lang),
      },
      `${userId}:${day}`
    );
    if (ids.length === 0) return null;
    row = await hs.createDaily(userId, day, ids);
  }
  const checks = row.checkIds.flatMap((id) => {
    const found = getCheck(id);
    return found ? [{ ...toPublicCheck(id, found.check), topic: { id: found.topic.id, title: found.topic.title } }] : [];
  });
  return {
    day,
    track: usable,
    checks,
    done: row.done,
    counted: row.counted,
    right: row.right,
    streak: streakView(await hs.getStreak(userId), day),
  };
}

/** Start of a day (YYYY-MM-DD, India time) as a Date. */
function dayStart(day: string): Date {
  return new Date(Date.parse(`${day}T00:00:00+05:30`));
}

export interface DailyFinish {
  right: number;
  total: number;
  counted: boolean;
  update: StreakUpdate | null;
  streak: DailyView["streak"];
}

/** Score today's challenge from the server's own attempt rows and count the day if it was clean. */
export async function finishDaily(userId: string, attemptIds: string[]): Promise<DailyFinish | null> {
  const day = istDay();
  const row = await hs.getDaily(userId, day);
  if (!row) return null;
  const prev = await hs.getStreak(userId);
  if (row.done) return { right: row.right, total: row.checkIds.length, counted: row.counted, update: null, streak: streakView(prev, day) };
  const db = await getDb();
  const rows = attemptIds.length
    ? await db
        .select({ itemId: attempts.itemId, passed: attempts.passed, code: attempts.code, mode: attempts.mode })
        .from(attempts)
        .where(and(eq(attempts.userId, userId), inArray(attempts.id, attemptIds), gte(attempts.createdAt, dayStart(day))))
    : [];
  const byCheck = new Map<string, { passed: boolean; skipped: boolean }>();
  for (const r of rows) {
    if (r.mode !== "topic" || !row.checkIds.includes(r.itemId) || byCheck.has(r.itemId)) continue;
    byCheck.set(r.itemId, { passed: r.passed, skipped: r.code === "skip" });
  }
  if (byCheck.size < row.checkIds.length) return null;
  const right = [...byCheck.values()].filter((x) => x.passed).length;
  const counted = [...byCheck.values()].every((x) => !x.skipped);
  await hs.finishDaily(userId, day, right, counted);
  let update: StreakUpdate | null = null;
  let state = prev;
  if (counted) {
    update = countDay(prev, day);
    state = update.state;
    await hs.saveStreak(userId, state);
  }
  return { right, total: row.checkIds.length, counted, update, streak: streakView(state, day) };
}

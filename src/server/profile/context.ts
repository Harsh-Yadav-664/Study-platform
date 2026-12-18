import { desc, eq } from "drizzle-orm";
import { getDb } from "@/server/db";
import { attempts } from "@/server/db/schema";
import { getMistakeNotebook } from "@/server/mistakes";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import type { Lang } from "@/lib/i18n";
import { sayIn, type Say } from "./insights";
import type { ProfileUser } from "./types";

/**
 * What every profile panel can read. Each source loads once per page view, however many panels
 * ask for it (panels load in parallel and share the same promise). A new panel that needs a new
 * source adds one line to `sources` below.
 */

export interface AttemptLogRow {
  itemId: string;
  mode: string;
  passed: boolean;
  solutionSeen: boolean;
  createdAt: Date;
}

/** Most answers a profile reads; older ones beyond this only drop out of first-try counts. */
const LOG_CAP = 20_000;

/** Every answer the learner gave, oldest first. No helper in store.ts returns the whole log. */
async function attemptLog(userId: string): Promise<AttemptLogRow[]> {
  const db = await getDb();
  const rows = await db
    .select({
      itemId: attempts.itemId,
      mode: attempts.mode,
      passed: attempts.passed,
      solutionSeen: attempts.solutionSeen,
      createdAt: attempts.createdAt,
    })
    .from(attempts)
    .where(eq(attempts.userId, userId))
    .orderBy(desc(attempts.createdAt))
    .limit(LOG_CAP);
  return rows.reverse();
}

function once<T>(fn: () => Promise<T>): () => Promise<T> {
  let p: Promise<T> | null = null;
  return () => {
    if (!p) p = fn();
    return p;
  };
}

function makeSources(userId: string) {
  return {
    enrollment: once(() => store.getEnrollment(userId)),
    mastery: once(() => store.getMasteryMap(userId)),
    progress: once(() => rs.getTopicProgress(userId)),
    plans: once(() => rs.getStudyPlans(userId)),
    cards: once(() => rs.cardStates(userId)),
    dueSkills: once(() => store.dueReviewSkills(userId)),
    dueCards: once(() => rs.dueCardIds(userId)),
    solo: once(() => store.soloStats(userId)),
    notebook: once(() => getMistakeNotebook(userId)),
    log: once(() => attemptLog(userId)),
  };
}

export type ProfileSources = ReturnType<typeof makeSources>;

export interface ProfileContext {
  user: ProfileUser;
  now: Date;
  lang: Lang;
  /** Wording in the learner's language */
  say: Say;
  src: ProfileSources;
}

export function createProfileContext(user: ProfileUser, lang: Lang = "en", now = new Date()): ProfileContext {
  return { user, now, lang, say: sayIn(lang), src: makeSources(user.id) };
}

import type { TrackId } from "@/content/tracks";
import { t, tf, type DictKey, type Lang } from "@/lib/i18n";
import type { ActivityData, ActivityDay, ActivityEntry, AreaScore, NextStep, RevisionItem, StageScore } from "./types";

/**
 * Pure helpers behind the profile page: streaks, the activity strip, ranking strong and weak
 * areas, what to revise and the next three steps. No I/O; unit-tested in tests/profile.test.ts.
 * Days are UTC calendar days ("YYYY-MM-DD"), like the rest of the app's day counting.
 */

const DAY_MS = 86_400_000;

/* ---------------- wording ---------------- */

/** Looks up a sentence in the learner's language, with {name} placeholders filled in. */
export type Say = (key: DictKey, vars?: Record<string, string | number>) => string;

export function sayIn(lang: Lang): Say {
  return (key, vars) => (vars ? tf(lang, key, vars) : t(lang, key));
}

/** English, the default for every helper here (and what the tests read). */
const EN: Say = sayIn("en");

/** A pair of keys for "1 thing" and "2 things". Hindi gives both the same text. */
export interface PluralKeys {
  one: DictKey;
  other: DictKey;
}

export function sayCount(say: Say, n: number, keys: PluralKeys, vars: Record<string, string | number> = {}): string {
  return say(n === 1 ? keys.one : keys.other, { n, ...vars });
}

function ago(say: Say, days: number): string {
  if (days === 0) return say("profile.ago.today");
  if (days === 1) return say("profile.ago.yesterday");
  return say("profile.ago.days", { n: days });
}

export function dayKey(d: Date): string {
  return d.toISOString().slice(0, 10);
}

export function addDays(key: string, n: number): string {
  const d = new Date(`${key}T00:00:00.000Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return dayKey(d);
}

/** Whole days from `from` to `to` (0 on the same day). */
export function daysBetween(from: Date, to: Date): number {
  return Math.max(0, Math.floor((Date.parse(dayKey(to)) - Date.parse(dayKey(from))) / DAY_MS));
}

/* ---------------- streak ---------------- */

/**
 * Current streak: consecutive active days ending today, or yesterday if today has nothing yet
 * (so a streak doesn't read 0 every morning). Best: the longest run ever.
 */
export function streakFrom(days: Iterable<string>, today: Date): { current: number; best: number; activeDays: number } {
  const set = new Set(days);
  const t = dayKey(today);
  const start = set.has(t) ? t : set.has(addDays(t, -1)) ? addDays(t, -1) : null;
  let current = 0;
  if (start) for (let d = start; set.has(d); d = addDays(d, -1)) current++;
  let best = 0;
  let run = 0;
  let prev: string | null = null;
  for (const d of [...set].sort()) {
    run = prev !== null && addDays(prev, 1) === d ? run + 1 : 1;
    best = Math.max(best, run);
    prev = d;
  }
  return { current, best: Math.max(best, current), activeDays: set.size };
}

/* ---------------- first tries ---------------- */

export interface LoggedAnswer {
  itemId: string;
  passed: boolean;
  solutionSeen: boolean;
  createdAt: Date;
}

/** First answer on each question: right only if passed without seeing the solution. */
export function firstTryStats(log: LoggedAnswer[]): { right: number; total: number } {
  const first = new Map<string, LoggedAnswer>();
  for (const a of [...log].sort((x, y) => x.createdAt.getTime() - y.createdAt.getTime())) {
    if (!first.has(a.itemId)) first.set(a.itemId, a);
  }
  const firsts = [...first.values()];
  return { right: firsts.filter((a) => a.passed && !a.solutionSeen).length, total: firsts.length };
}

/* ---------------- activity ---------------- */

export type ActivityKind = "read" | "check" | "review" | "practice" | "card";

export interface ActivityEvent {
  at: Date;
  kind: ActivityKind;
  /** "topic:<id>" or "skill:<id>", so a topic read and its checks group together */
  key: string;
  title: string;
  href: string | null;
  passed: boolean | null;
}

interface ActivityGroup {
  date: string;
  title: string;
  href: string | null;
  events: number;
  read: boolean;
  checks: number;
  checksRight: number;
  practice: number;
  practiceRight: number;
  reviews: number;
  cards: number;
}

function describe(g: ActivityGroup, say: Say): string {
  const parts: string[] = [];
  if (g.read) parts.push(say("profile.act.read"));
  if (g.checks) parts.push(sayCount(say, g.checks, { one: "profile.act.checks.one", other: "profile.act.checks.other" }, { right: g.checksRight }));
  if (g.practice)
    parts.push(sayCount(say, g.practice, { one: "profile.act.practice.one", other: "profile.act.practice.other" }, { right: g.practiceRight }));
  if (g.reviews) parts.push(sayCount(say, g.reviews, { one: "profile.act.reviews.one", other: "profile.act.reviews.other" }));
  if (g.cards) parts.push(sayCount(say, g.cards, { one: "profile.act.cards.one", other: "profile.act.cards.other" }));
  return parts.join(" · ");
}

/** The last `days` days as a strip (oldest first), totals for the window, and the latest things done. */
export function buildActivity(
  events: ActivityEvent[],
  today: Date,
  opts: { days?: number; recentLimit?: number; say?: Say } = {}
): ActivityData {
  const days = opts.days ?? 14;
  const recentLimit = opts.recentLimit ?? 8;
  const say = opts.say ?? EN;
  const last = dayKey(today);
  const first = addDays(last, -(days - 1));
  const strip: ActivityDay[] = Array.from({ length: days }, (_, i) => ({ date: addDays(first, i), count: 0 }));
  const index = new Map(strip.map((d, i) => [d.date, i]));
  const totals = { topics: 0, checks: 0, reviews: 0, practice: 0 };
  const topics = new Set<string>();
  const groups = new Map<string, ActivityGroup>();

  for (const e of events) {
    const date = dayKey(e.at);
    const i = index.get(date);
    if (i === undefined) continue;
    strip[i].count++;
    if (e.key.startsWith("topic:") && (e.kind === "read" || e.kind === "check")) topics.add(e.key);
    if (e.kind === "check") totals.checks++;
    if (e.kind === "review" || e.kind === "card") totals.reviews++;
    if (e.kind === "practice") totals.practice++;

    const gk = `${date}|${e.key}`;
    const g: ActivityGroup = groups.get(gk) ?? {
      date,
      title: e.title,
      href: e.href,
      events: 0,
      read: false,
      checks: 0,
      checksRight: 0,
      practice: 0,
      practiceRight: 0,
      reviews: 0,
      cards: 0,
    };
    g.events++;
    if (e.kind === "read") g.read = true;
    if (e.kind === "check") {
      g.checks++;
      if (e.passed) g.checksRight++;
    }
    if (e.kind === "practice") {
      g.practice++;
      if (e.passed) g.practiceRight++;
    }
    if (e.kind === "review") g.reviews++;
    if (e.kind === "card") g.cards++;
    groups.set(gk, g);
  }
  totals.topics = topics.size;

  const recent: ActivityEntry[] = [...groups.values()]
    .sort((a, b) => b.date.localeCompare(a.date) || b.events - a.events || a.title.localeCompare(b.title))
    .slice(0, recentLimit)
    .map((g) => ({ date: g.date, title: g.title, href: g.href, detail: describe(g, say) }));
  return { days: strip, totals, recent };
}

/* ---------------- strengths and gaps ---------------- */

/** Below this share right, an area counts as a gap. */
export const WEAK_BELOW = 0.75;
/** At or above this share right (with at least two answers), an area counts as a strength. */
export const STRONG_FROM = 0.8;

export function rankAreas(areas: AreaScore[], limit = 5): { strong: AreaScore[]; weak: AreaScore[] } {
  const lastMs = (a: AreaScore) => (a.lastAt ? Date.parse(a.lastAt) : 0);
  const weak = areas
    .filter((a) => a.total >= 1 && a.score < WEAK_BELOW)
    .sort((a, b) => a.score - b.score || b.total - b.right - (a.total - a.right) || lastMs(b) - lastMs(a))
    .slice(0, limit);
  const strong = areas
    .filter((a) => a.total >= 2 && a.score >= STRONG_FROM)
    .sort((a, b) => b.score - a.score || b.total - a.total || lastMs(b) - lastMs(a))
    .slice(0, limit);
  return { strong, weak };
}

export interface StageTopicInput {
  id: string;
  title: string;
  track: TrackId;
  stage: number;
  stageTitle: string;
  done: boolean;
  right: number;
  total: number;
}

/** Per-stage progress, in roadmap order. Topics are given in roadmap order. */
export function stageScores(topics: StageTopicInput[]): StageScore[] {
  const out = new Map<string, StageScore>();
  for (const t of topics) {
    const k = `${t.track}-${t.stage}`;
    const s: StageScore = out.get(k) ?? {
      track: t.track,
      no: t.stage,
      title: t.stageTitle,
      done: 0,
      total: 0,
      right: 0,
      answered: 0,
      nextTopic: null,
    };
    s.total++;
    if (t.done) {
      s.done++;
      s.right += t.right;
      s.answered += t.total;
    } else if (!s.nextTopic) {
      s.nextTopic = { id: t.id, title: t.title };
    }
    out.set(k, s);
  }
  return [...out.values()];
}

/** The stage most worth finishing: a started one with the fewest topics left, else the first unfinished one. */
export function stageToFinish(stages: StageScore[]): StageScore | null {
  const open = stages.filter((s) => s.done < s.total && s.nextTopic);
  const started = open.filter((s) => s.done > 0).sort((a, b) => a.total - a.done - (b.total - b.done) || a.no - b.no);
  return started[0] ?? open[0] ?? null;
}

/* ---------------- what to revise ---------------- */

export interface RevisionCandidate {
  topicId: string;
  title: string;
  /** When it was last read, checked or recalled */
  lastTouched: Date;
  right: number;
  total: number;
  /** Spaced recall is due (from the study plan's spacing rule) */
  recallDue: boolean;
}

/** Recalls that are due first, then low scores, then topics not seen for a while. Each topic once. */
export function pickRevision(
  cands: RevisionCandidate[],
  now: Date,
  opts: { oldDays?: number; limit?: number; say?: Say } = {}
): RevisionItem[] {
  const oldDays = opts.oldDays ?? 21;
  const limit = opts.limit ?? 6;
  const say = opts.say ?? EN;
  const daysAgo = (c: RevisionCandidate) => daysBetween(c.lastTouched, now);
  const score = (c: RevisionCandidate) => c.right / Math.max(1, c.total);
  const lastSeen = (c: RevisionCandidate) => say("profile.revise.lastSeen", { ago: ago(say, daysAgo(c)) });
  const picked = new Set<string>();
  const out: RevisionItem[] = [];
  const add = (c: RevisionCandidate, reason: RevisionItem["reason"], detail: string) => {
    if (picked.has(c.topicId)) return;
    picked.add(c.topicId);
    out.push({ topicId: c.topicId, title: c.title, reason, detail, href: `/roadmap/${c.topicId}` });
  };
  [...cands]
    .filter((c) => c.recallDue)
    .sort((a, b) => a.lastTouched.getTime() - b.lastTouched.getTime())
    .forEach((c) => add(c, "due", lastSeen(c)));
  [...cands]
    .filter((c) => c.total > 0 && score(c) < WEAK_BELOW)
    .sort((a, b) => score(a) - score(b) || a.lastTouched.getTime() - b.lastTouched.getTime())
    .forEach((c) => add(c, "low", say("profile.revise.lowDetail", { wrong: c.total - c.right, total: c.total })));
  [...cands]
    .filter((c) => daysAgo(c) >= oldDays)
    .sort((a, b) => a.lastTouched.getTime() - b.lastTouched.getTime())
    .forEach((c) => add(c, "old", lastSeen(c)));
  return out.slice(0, limit);
}

/* ---------------- next steps ---------------- */

export interface NextStepInput {
  /** Nothing answered or read yet */
  isNew: boolean;
  /** Took the skill check */
  placed: boolean;
  dueReviews: number;
  dueCards: number;
  weakest: AreaScore | null;
  revise: RevisionItem | null;
  topMistake: { label: string; count: number; href: string } | null;
  stage: StageScore | null;
  quizHref: string;
  roadmapHref: string;
}

/** Three concrete things to do next, most useful first, no two pointing at the same page. */
export function suggestNextSteps(input: NextStepInput, max = 3, say: Say = EN): NextStep[] {
  const quiz: NextStep = { title: say("profile.next.quiz.title"), why: say("profile.next.quiz.why"), href: input.quizHref };
  const candidates: (NextStep | null)[] = input.isNew
    ? [
        input.placed ? null : { title: say("profile.next.check.title"), why: say("profile.next.check.why"), href: "/check" },
        { title: say("profile.next.roadmap.title"), why: say("profile.next.roadmap.why"), href: input.roadmapHref },
        { title: say("profile.next.plan.title"), why: say("profile.next.plan.why"), href: "/plan" },
        quiz,
      ]
    : [
        input.dueReviews > 0
          ? {
              title: sayCount(say, input.dueReviews, { one: "profile.next.reviews.title.one", other: "profile.next.reviews.title.other" }),
              why: say("profile.next.reviews.why"),
              href: "/review",
            }
          : null,
        input.weakest
          ? {
              title: say("profile.next.weak.title", { title: input.weakest.title }),
              why: say("profile.next.weak.why", { wrong: input.weakest.total - input.weakest.right, total: input.weakest.total }),
              href: input.weakest.href,
            }
          : null,
        input.revise && input.revise.topicId !== input.weakest?.id
          ? { title: say("profile.next.recall.title", { title: input.revise.title }), why: input.revise.detail, href: input.revise.href }
          : null,
        input.topMistake && input.topMistake.count >= 2
          ? {
              title: say("profile.next.mistake.title", { label: input.topMistake.label }),
              why: say("profile.next.mistake.why", { n: input.topMistake.count }),
              href: input.topMistake.href,
            }
          : null,
        input.stage?.nextTopic
          ? {
              title: say("profile.next.stage.title", { title: input.stage.title }),
              why: sayCount(
                say,
                input.stage.total - input.stage.done,
                { one: "profile.next.stage.why.one", other: "profile.next.stage.why.other" },
                { next: input.stage.nextTopic.title }
              ),
              href: `/roadmap/${input.stage.nextTopic.id}`,
            }
          : null,
        input.dueCards > 0
          ? {
              title: sayCount(say, input.dueCards, { one: "profile.next.cards.title.one", other: "profile.next.cards.title.other" }),
              why: say("profile.next.cards.why"),
              href: "/questions",
            }
          : null,
        quiz,
      ];
  const seen = new Set<string>();
  const out: NextStep[] = [];
  for (const c of candidates) {
    if (!c || seen.has(c.href)) continue;
    seen.add(c.href);
    out.push(c);
    if (out.length >= max) break;
  }
  return out;
}

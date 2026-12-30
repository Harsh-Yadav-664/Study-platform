/**
 * Time-boxed study plans over any set of roadmap topics: one track, or a job-description plan.
 *
 * The learner says how many days they have and how many minutes a day.
 * Every topic in scope is ALWAYS in the plan; time decides how deep each one goes:
 *   glance (checklist only) < skim (already known) < brief < deep (+ hands-on practice).
 * The plan is rebuilt from today with what's left, so falling behind compresses it
 * instead of breaking it. Pure: no I/O, unit-tested in tests/study-plan.test.ts.
 *
 * Spacing follows Cepeda et al. 2008: the best gap between reviews is a fraction of the
 * time left until the deadline (about 30% a week out, about 8% months out).
 */

import type { Tier } from "@/content/roadmap/schema";

export type Goal = "basics" | "interview" | "mastery";
export type Depth = "glance" | "skim" | "brief" | "deep";

export const GOALS: Record<Goal, Tier[]> = {
  basics: ["core"],
  interview: ["core", "interview"],
  mastery: ["core", "interview", "mastery"],
};

export interface PlanTopic {
  id: string;
  tier: Tier;
  yield: 1 | 2 | 3;
  briefMin: number;
  deepMin: number;
  checks: number;
  /** Minutes of hands-on practice (the linked skill's ladder), if any and not yet proven */
  practiceMin: number;
}

export interface PlanInput {
  topics: PlanTopic[];
  goal: Goal;
  /** Days left, today included */
  daysLeft: number;
  minutesPerDay: number;
  /** Topics the learner already knows (personal mode): a skim is enough */
  known: Set<string>;
  /** Topics already finished; they leave the schedule and come back as reviews */
  done: Set<string>;
}

export interface PlanBlock {
  topicId: string;
  depth: Depth;
  minutes: number;
  practice: boolean;
}

export interface PlanDay {
  /** 0 = today */
  offset: number;
  blocks: PlanBlock[];
  /** Minutes set aside for recall and interview questions */
  reviewMinutes: number;
  minutes: number;
  final: boolean;
}

export interface Plan {
  days: PlanDay[];
  /** Topics above the goal's tier: available, not scheduled */
  beyond: string[];
  totals: {
    budgetMinutes: number;
    plannedMinutes: number;
    allDeepMinutes: number;
    depth: Record<Depth, number>;
    /** False when even the lightest plan doesn't fit; the plan still lists everything */
    fits: boolean;
    topics: number;
  };
}

const GLANCE_MIN = 1;
const SKIM_MIN = 2;
const CHECK_MIN = 1;

/** Share of each day kept for recall and interview questions. */
export function reviewShare(daysLeft: number): number {
  if (daysLeft <= 3) return 0.25;
  if (daysLeft <= 14) return 0.2;
  return 0.15;
}

export function costOf(t: PlanTopic, depth: Depth): number {
  switch (depth) {
    case "glance":
      return GLANCE_MIN;
    case "skim":
      return SKIM_MIN;
    case "brief":
      return t.briefMin + t.checks * CHECK_MIN;
    case "deep":
      return t.deepMin;
  }
}

const TIER_RANK: Record<Tier, number> = { core: 0, interview: 1, mastery: 2 };

/** Most valuable first: what's asked most, then the more basic tier, then roadmap order. */
function byPriority(order: Map<string, number>) {
  return (a: PlanTopic, b: PlanTopic) =>
    b.yield - a.yield || TIER_RANK[a.tier] - TIER_RANK[b.tier] || (order.get(a.id) ?? 0) - (order.get(b.id) ?? 0);
}

export function buildStudyPlan(input: PlanInput): Plan {
  const daysLeft = Math.max(1, Math.floor(input.daysLeft));
  const perDay = Math.max(10, Math.floor(input.minutesPerDay));
  const tiers = new Set(GOALS[input.goal]);
  const order = new Map(input.topics.map((t, i) => [t.id, i]));
  const scope = input.topics.filter((t) => tiers.has(t.tier));
  const beyond = input.topics.filter((t) => !tiers.has(t.tier)).map((t) => t.id);
  const todo = scope.filter((t) => !input.done.has(t.id));

  const share = reviewShare(daysLeft);
  const dayStudy = Math.max(5, Math.round(perDay * (1 - share)));
  const budget = dayStudy * daysLeft;
  // Topics can't be split across days, so leave a little slack for packing.
  const target = Math.floor(budget * 0.93);

  // 1. Everyone gets the light version first.
  const depth = new Map<string, Depth>();
  const practice = new Set<string>();
  for (const t of todo) depth.set(t.id, input.known.has(t.id) ? "skim" : "brief");
  const total = () =>
    todo.reduce((n, t) => n + costOf(t, depth.get(t.id)!) + (practice.has(t.id) ? t.practiceMin : 0), 0);

  // 2. Too little time: lowest-value topics drop to a checklist glance. Nothing is removed.
  const lowFirst = [...todo].sort(byPriority(order)).reverse();
  for (const t of lowFirst) {
    if (total() <= target) break;
    if (depth.get(t.id) !== "glance") depth.set(t.id, "glance");
  }

  // 3. Spare time: go deep on the most valuable topics, then add hands-on practice.
  const highFirst = [...todo].sort(byPriority(order));
  for (const t of highFirst) {
    if (depth.get(t.id) !== "brief") continue;
    const extra = costOf(t, "deep") - costOf(t, "brief");
    if (total() + extra <= target) depth.set(t.id, "deep");
  }
  for (const t of highFirst) {
    if (depth.get(t.id) !== "deep" || t.practiceMin <= 0) continue;
    if (total() + t.practiceMin <= target) practice.add(t.id);
  }

  // 4. Lay topics out day by day in roadmap order (prerequisites come first).
  const days: PlanDay[] = Array.from({ length: daysLeft }, (_, offset) => ({
    offset,
    blocks: [],
    reviewMinutes: 0,
    minutes: 0,
    final: offset === daysLeft - 1,
  }));
  // Each topic is a reading block; hands-on practice is its own block right after it,
  // so no single block is bigger than it needs to be.
  const units: PlanBlock[] = todo.flatMap((t) => {
    const dep = depth.get(t.id)!;
    const read: PlanBlock = { topicId: t.id, depth: dep, minutes: costOf(t, dep), practice: false };
    return practice.has(t.id) ? [read, { topicId: t.id, depth: dep, minutes: t.practiceMin, practice: true }] : [read];
  });
  // Spread the work evenly over the days it needs (a block goes to the day its midpoint falls in).
  // Days after that are recall days.
  const work = units.reduce((n, u) => n + u.minutes, 0);
  const workDays = Math.min(daysLeft, Math.max(1, Math.ceil(work / (dayStudy * 0.95))));
  let cum = 0;
  for (const u of units) {
    const d = Math.min(workDays - 1, Math.floor(((cum + u.minutes / 2) / Math.max(1, work)) * workDays));
    days[d].blocks.push(u);
    cum += u.minutes;
  }
  for (const day of days) {
    const study = day.blocks.reduce((n, b) => n + b.minutes, 0);
    // Spare study time on a day with no new topics goes to recall and interview questions.
    day.reviewMinutes = Math.max(perDay - study, Math.round(perDay * share));
    day.minutes = study + day.reviewMinutes;
  }

  const counts: Record<Depth, number> = { glance: 0, skim: 0, brief: 0, deep: 0 };
  for (const v of depth.values()) counts[v] += 1;
  return {
    days,
    beyond,
    totals: {
      budgetMinutes: budget,
      plannedMinutes: total(),
      allDeepMinutes: todo.reduce((n, t) => n + t.deepMin + t.practiceMin, 0),
      depth: counts,
      fits: total() <= budget,
      topics: scope.length,
    },
  };
}

/* ---------------- spacing ---------------- */

/**
 * Days until a finished topic should be recalled again, given the days left before
 * the deadline (Cepeda 2008: about 30% of the remaining time a week out, about 8% far out).
 * Always at least 1 day; with no deadline, a 90-day horizon is assumed.
 */
export function nextRecallGapDays(reviewsDone: number, daysToDeadline: number | null): number {
  const horizon = Math.max(1, daysToDeadline ?? 90);
  const ratio = horizon <= 7 ? 0.3 : horizon <= 30 ? 0.15 : 0.08;
  const base = Math.max(1, Math.round(horizon * ratio));
  // First recall comes the next day; later ones spread out by the ratio, doubling each time.
  if (reviewsDone === 0) return 1;
  return Math.max(1, Math.min(horizon, base * 2 ** (reviewsDone - 1)));
}

/**
 * A shaky topic (the learner needed it explained again, missed points teaching it back, or was sure and wrong)
 * comes back one spacing step sooner than its review count alone would say, until a good recall settles it.
 */
export function effectiveReviews(reviewCount: number, shaky = 0): number {
  return shaky > 0 ? Math.max(0, reviewCount - 1) : reviewCount;
}

export function recallDue(
  p: { completedAt: Date | null; lastReviewAt: Date | null; reviewCount: number; shaky?: number },
  deadline: Date | null,
  now: Date = new Date()
): boolean {
  if (!p.completedAt) return false;
  const last = p.lastReviewAt ?? p.completedAt;
  const daysToDeadline = deadline ? Math.ceil((deadline.getTime() - last.getTime()) / 86_400_000) : null;
  if (daysToDeadline !== null && daysToDeadline <= 0) return false;
  const gap = nextRecallGapDays(effectiveReviews(p.reviewCount, p.shaky), daysToDeadline);
  return startOfDay(now).getTime() >= startOfDay(last).getTime() + gap * 86_400_000;
}

function startOfDay(d: Date): Date {
  const x = new Date(d);
  x.setUTCHours(0, 0, 0, 0);
  return x;
}

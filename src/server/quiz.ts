import { allTopics, checkId, hasRoadmap, stages, type TopicWithStage } from "@/content/roadmap";
import type { CheckKind, RoadmapCheck } from "@/content/roadmap/schema";
import type { TrackId } from "@/content/tracks";
import { codeLangPref, keepForLang } from "@/server/codeLang";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { recallDue } from "@/server/learner/studyPlan";
import { newSeed, shuffled, toPublicCheck, type PublicCheck } from "@/server/roadmap";

/**
 * The random quiz: a fresh mixed set of quick-check questions across a track.
 *
 * Quality rules, in order:
 * 1. Topics are spread out: every topic in scope gives one question before any topic gives a second,
 *    and no topic gives more than a quarter of the quiz (at least 2) before a wider scope is used.
 * 2. Fresh first: a question the learner has never answered beats one they have.
 * 3. Kinds are balanced: each pick takes the kind the quiz has least of so far (predict, concept,
 *    review, scenario, fill, order), so a set never turns into ten "predict the output" in a row.
 *    Among seen questions, the less-seen one wins.
 * 4. The order is shuffled, with no two questions from the same topic back to back (and, where it
 *    can, no two of the same kind back to back).
 * Answers, explanations and `expect` never leave the server: every question goes through toPublicCheck.
 */

export const QUIZ_SCOPES = ["all", "stage", "studied", "weak", "mixed"] as const;
export type QuizScope = (typeof QUIZ_SCOPES)[number];
export const QUIZ_COUNTS = [10, 20] as const;
export type QuizCount = (typeof QUIZ_COUNTS)[number];

export interface QuizOptions {
  track: TrackId;
  scope: QuizScope;
  /** Stage number, for scope "stage" */
  stageId?: number;
  count: number;
}

/**
 * Why the set isn't only what was asked for.
 * - widenedToStudied: too few weak spots, so topics you've studied were added
 * - widenedToAll: too few in the chosen scope, so the rest of the track was added
 * - short: the whole track has fewer questions than asked
 */
export type QuizNote = "widenedToStudied" | "widenedToAll" | "short";

export interface Quiz {
  checks: (PublicCheck & { topic: { id: string; title: string } })[];
  seed: string;
  note?: QuizNote;
}

/** What the quiz needs to know about one topic's progress. */
export interface QuizProgress {
  briefRead: boolean;
  deepRead: boolean;
  completedAt: Date | null;
  checksRight: number;
  checksTotal: number;
  lastReviewAt: Date | null;
  reviewCount: number;
}

export interface QuizInput {
  topics: readonly TopicWithStage[];
  progress: ReadonlyMap<string, QuizProgress>;
  /** Times each check id was answered before; fewer first */
  seen?: ReadonlyMap<string, number>;
  /** The track plan's deadline, which shortens recall gaps */
  deadline?: Date | null;
  now?: Date;
  rand?: () => number;
  /** Leave a check out (e.g. DSA code in a language the learner didn't pick); see src/server/codeLang.ts */
  keep?: (t: TopicWithStage, c: RoadmapCheck) => boolean;
}

interface Pick {
  topic: TopicWithStage;
  index: number;
  kind: CheckKind;
}

/* ---------------- scopes ---------------- */

export function isStudied(p: QuizProgress | undefined): boolean {
  return Boolean(p && (p.briefRead || p.deepRead || p.completedAt));
}

/** Checked with a first-try score under 75%, or due for a recall. */
export function isWeak(p: QuizProgress | undefined, deadline: Date | null, now: Date): boolean {
  if (!p?.completedAt) return false;
  if (p.checksTotal > 0 && p.checksRight / p.checksTotal < 0.75) return true;
  return recallDue(p, deadline, now);
}

function inScope(scope: QuizScope, t: TopicWithStage, input: QuizInput, stageId: number | undefined): boolean {
  const p = input.progress.get(t.id);
  if (scope === "stage") return t.stage === stageId;
  if (scope === "studied") return isStudied(p);
  if (scope === "weak") return isWeak(p, input.deadline ?? null, input.now ?? new Date());
  if (scope === "mixed") return isStudied(p);
  return true;
}

/** The scope asked for, then each wider one to fill from. */
function scopeChain(scope: QuizScope): QuizScope[] {
  if (scope === "weak") return ["weak", "studied", "all"];
  if (scope === "studied") return ["studied", "all"];
  if (scope === "stage") return ["stage", "all"];
  if (scope === "mixed") return ["mixed", "all"];
  return ["all"];
}

/* ---------------- picking ---------------- */

/**
 * Take up to `n` questions from `topics`, round by round: one per topic per round (topics shuffled),
 * each time the least-used kind among that topic's unused questions, freshest first, random on ties.
 */
function pickFrom(
  topics: readonly TopicWithStage[],
  n: number,
  used: Set<string>,
  kindCount: Map<CheckKind, number>,
  seen: ReadonlyMap<string, number>,
  rand: () => number,
  perTopic: Map<string, number>,
  cap: number,
  keep: (t: TopicWithStage, c: RoadmapCheck) => boolean = () => true
): Pick[] {
  const out: Pick[] = [];
  const order = shuffled(topics, rand);
  let progressed = true;
  while (out.length < n && progressed) {
    progressed = false;
    for (const t of order) {
      if (out.length >= n) break;
      if ((perTopic.get(t.id) ?? 0) >= cap) continue;
      const options = t.checks
        .map((c, index) => ({ index, kind: c.kind, id: checkId(t.id, index), r: rand(), ok: keep(t, c) }))
        .filter((o) => o.ok && !used.has(o.id));
      if (options.length === 0) continue;
      const fresh = (id: string) => ((seen.get(id) ?? 0) > 0 ? 1 : 0);
      options.sort(
        (a, b) =>
          fresh(a.id) - fresh(b.id) ||
          (kindCount.get(a.kind) ?? 0) - (kindCount.get(b.kind) ?? 0) ||
          (seen.get(a.id) ?? 0) - (seen.get(b.id) ?? 0) ||
          a.r - b.r
      );
      const best = options[0];
      used.add(best.id);
      perTopic.set(t.id, (perTopic.get(t.id) ?? 0) + 1);
      kindCount.set(best.kind, (kindCount.get(best.kind) ?? 0) + 1);
      out.push({ topic: t, index: best.index, kind: best.kind });
      progressed = true;
    }
  }
  return out;
}

/**
 * Shuffle, then lay out so no two neighbours share a topic: each step takes the topic with the most
 * questions left that isn't the last one's, preferring a different kind from the last question.
 */
export function spreadOut<T extends { topicId: string; kind: string }>(items: readonly T[], rand: () => number = Math.random): T[] {
  const left = new Map<string, T[]>();
  for (const it of shuffled(items, rand)) {
    const g = left.get(it.topicId);
    if (g) g.push(it);
    else left.set(it.topicId, [it]);
  }
  const out: T[] = [];
  let last: T | undefined;
  while (out.length < items.length) {
    const groups = [...left.entries()].filter(([, g]) => g.length > 0);
    const others = groups.filter(([id]) => id !== last?.topicId);
    const pool = others.length > 0 ? others : groups;
    const most = Math.max(...pool.map(([, g]) => g.length));
    const top = pool.filter(([, g]) => g.length === most);
    const freshKind = top.filter(([, g]) => g.some((x) => x.kind !== last?.kind));
    const choices = freshKind.length > 0 ? freshKind : top;
    const [, group] = choices[Math.floor(rand() * choices.length)];
    const at = Math.max(0, group.findIndex((x) => x.kind !== last?.kind));
    const [next] = group.splice(at, 1);
    out.push(next);
    last = next;
  }
  return out;
}

/** The pure part of getQuiz: which questions, in which order, and any note. */
export function buildQuiz(input: QuizInput, opts: Omit<QuizOptions, "track">): { picks: Pick[]; note?: QuizNote } {
  const rand = input.rand ?? Math.random;
  const seen = input.seen ?? new Map<string, number>();
  const used = new Set<string>();
  const kindCount = new Map<CheckKind, number>();
  const perTopic = new Map<string, number>();
  const picks: Pick[] = [];
  // One topic never fills most of a quiz: past this many, the next wider scope is used instead.
  // Mixed practice is interleaving: one question per topic, so every answer needs a different idea.
  const mixed = opts.scope === "mixed";
  const cap = mixed ? 1 : Math.max(2, Math.ceil(opts.count / 4));
  let widenedTo: QuizScope | null = null;

  for (const scope of scopeChain(opts.scope)) {
    if (picks.length >= opts.count) break;
    const topics = input.topics.filter((t) => !perTopic.has(t.id) && inScope(scope, t, input, opts.stageId));
    if (topics.length === 0) continue;
    const got = pickFrom(topics, opts.count - picks.length, used, kindCount, seen, rand, perTopic, cap, input.keep);
    // The note names the widest scope that had to help.
    if (got.length > 0 && scope !== opts.scope) widenedTo = scope;
    picks.push(...got);
  }

  // Only when the whole track is too small: more from topics already in the set, past the cap.
  if (picks.length < opts.count) {
    const topics = input.topics.filter((t) => perTopic.has(t.id));
    picks.push(...pickFrom(topics, opts.count - picks.length, used, kindCount, seen, rand, perTopic, Infinity, input.keep));
  }

  // Mixed practice also keeps neighbours in different stages of the roadmap, not only different topics.
  const ordered = spreadOut(
    picks.map((p) => ({ ...p, topicId: mixed ? `stage-${p.topic.stage}` : p.topic.id })),
    rand
  );
  const note: QuizNote | undefined =
    ordered.length < opts.count ? "short" : widenedTo === "studied" ? "widenedToStudied" : widenedTo === "all" ? "widenedToAll" : undefined;
  return { picks: ordered, ...(note ? { note } : {}) };
}

/* ---------------- the server entry ---------------- */

/** True when the track has a stage with this number. */
export function stageExists(track: TrackId, stageId: number): boolean {
  return stages(track).some((s) => s.no === stageId);
}

export async function getQuiz(userId: string, opts: QuizOptions): Promise<Quiz> {
  if (!hasRoadmap(opts.track)) return { checks: [], seed: newSeed(), note: "short" };
  const [progress, plan, seen, lang] = await Promise.all([
    rs.getTopicProgress(userId),
    rs.getStudyPlan(userId, opts.track),
    store.attemptCountsByItem(userId),
    codeLangPref(),
  ]);
  const count = Math.max(1, Math.min(20, Math.floor(opts.count)));
  const { picks, note } = buildQuiz(
    {
      topics: allTopics(opts.track),
      progress,
      seen,
      deadline: plan ? rs.planDeadline(plan) : null,
      keep: (t, c) => keepForLang(t.track, c, lang),
    },
    { scope: opts.scope, stageId: opts.stageId, count }
  );
  return {
    checks: picks.map((p) => ({
      ...toPublicCheck(checkId(p.topic.id, p.index), p.topic.checks[p.index]),
      topic: { id: p.topic.id, title: p.topic.title },
    })),
    seed: newSeed(),
    ...(note ? { note } : {}),
  };
}

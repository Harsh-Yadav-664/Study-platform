import { allTopics, cardId, checkId, getTopic, hasRoadmap, roadmapTotals, stages, type TopicWithStage } from "@/content/roadmap";
import { getTrack, isTrackId, TRACK_IDS, trackForPath, type TrackId } from "@/content/tracks";
import type { RoadmapMedia, Tier } from "@/content/roadmap/schema";
import { getSkill } from "@/content/registry";
import * as rs from "@/server/learner/roadmapStore";
import type { PlanKey } from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";
import { toPlanTopics } from "@/server/learner/planTopics";
import { buildStudyPlan, GOALS, recallDue, type Depth, type Goal } from "@/server/learner/studyPlan";
import type { MasteryStatus } from "@/types/learning";

export { toPlanTopics };

export type TopicState = "new" | "reading" | "done" | "recall";

export interface TopicRow {
  id: string;
  title: string;
  tier: Tier;
  yield: 1 | 2 | 3;
  briefMin: number;
  deepMin: number;
  state: TopicState;
  score: string | null;
  /** Depth the current plan gives it, if scheduled */
  depth: Depth | null;
  known: boolean;
}

export interface PlanSettings {
  goal: Goal;
  source: "mine" | "everyone";
  days: number;
  minutesPerDay: number;
  dayNumber: number;
  daysLeft: number;
}

export interface PlanDayView {
  label: string;
  dayNumber: number;
  minutes: number;
  reviewMinutes: number;
  final: boolean;
  blocks: { topicId: string; title: string; depth: Depth; minutes: number; practice: { id: string; title: string } | null }[];
}

export interface StudyView {
  /** The plan this view is for: a track id or "jd" */
  key: PlanKey;
  /** The track whose roadmap this is, or null for a job-description plan */
  track: TrackId | null;
  /** "Python", "AI and ML", or the job plan's name */
  title: string;
  settings: PlanSettings | null;
  stages: { key: string; no: number; title: string; goal: string; topics: TopicRow[] }[];
  plan: {
    days: PlanDayView[];
    fits: boolean;
    budgetMinutes: number;
    plannedMinutes: number;
    allDeepMinutes: number;
    depth: Record<Depth, number>;
    topics: number;
    beyond: number;
  } | null;
  recall: { id: string; title: string }[];
  dueCards: number;
  progress: { done: number; inScope: number; total: number };
  totals: ReturnType<typeof roadmapTotals>;
}

type LearnerState = Awaited<ReturnType<typeof learnerState>>;

async function learnerState(userId: string) {
  const [plans, progress, mastery, due] = await Promise.all([
    rs.getStudyPlans(userId),
    rs.getTopicProgress(userId),
    store.getMasteryMap(userId),
    rs.dueCardIds(userId),
  ]);
  const proven = new Set(Object.values(mastery).filter((m) => m.status === "known").map((m) => m.skillId));
  const skillStatus = (id: string | null): MasteryStatus | null => (id ? mastery[id]?.status ?? "not_learned" : null);
  return { plans, progress, proven, skillStatus, dueCards: due.length };
}

function isKnown(t: TopicWithStage, proven: Set<string>, p: rs.TopicProgressRow | undefined): boolean {
  if (t.skill && proven.has(t.skill)) return true;
  return Boolean(p?.completedAt && p.checksRight / Math.max(1, p.checksTotal) >= 0.75 && !p.briefRead && !p.deepRead);
}

function stateOf(p: rs.TopicProgressRow | undefined, deadline: Date | null): TopicState {
  if (!p) return "new";
  if (p.completedAt) return recallDue(p, deadline) ? "recall" : "done";
  return p.briefRead || p.deepRead ? "reading" : "new";
}

const DAY_LABEL = (i: number) => (i === 0 ? "Today" : i === 1 ? "Tomorrow" : `Day ${i + 1}`);

/** The topics a plan covers: a track's whole roadmap, or the topics saved with a job plan. */
function planScope(key: PlanKey, row: rs.StudyPlanRow | null): TopicWithStage[] {
  if (key !== "jd") return allTopics(key);
  return (row?.topicIds ?? []).map((id) => getTopic(id)).filter((t): t is TopicWithStage => Boolean(t));
}

function studyViewFor(state: LearnerState, key: PlanKey): StudyView {
  const { progress, proven, dueCards } = state;
  const settings = state.plans.find((p) => p.planKey === key) ?? null;
  const topics = planScope(key, settings);
  const deadline = settings ? rs.planDeadline(settings) : null;
  const daysLeft = settings ? rs.planDaysLeft(settings) : 0;

  let planView: StudyView["plan"] = null;
  const depthById = new Map<string, Depth>();
  if (settings) {
    const goal = settings.goal as Goal;
    const known = new Set(
      settings.source === "mine" ? topics.filter((t) => isKnown(t, proven, progress.get(t.id))).map((t) => t.id) : []
    );
    const done = new Set(topics.filter((t) => progress.get(t.id)?.completedAt).map((t) => t.id));
    const plan = buildStudyPlan({
      topics: toPlanTopics(proven, topics),
      goal,
      daysLeft,
      minutesPerDay: settings.minutesPerDay,
      known,
      done,
    });
    const elapsed = settings.days - daysLeft;
    planView = {
      days: plan.days.map((d) => ({
        label: DAY_LABEL(d.offset),
        dayNumber: elapsed + d.offset + 1,
        minutes: d.minutes,
        reviewMinutes: d.reviewMinutes,
        final: d.final,
        blocks: d.blocks.map((b) => {
          depthById.set(b.topicId, b.depth);
          const t = getTopic(b.topicId)!;
          const sk = b.practice && t.skill ? getSkill(t.skill) : undefined;
          return { topicId: b.topicId, title: t.title, depth: b.depth, minutes: b.minutes, practice: sk ? { id: sk.id, title: sk.title } : null };
        }),
      })),
      fits: plan.totals.fits,
      budgetMinutes: plan.totals.budgetMinutes,
      plannedMinutes: plan.totals.plannedMinutes,
      allDeepMinutes: plan.totals.allDeepMinutes,
      depth: plan.totals.depth,
      topics: plan.totals.topics,
      beyond: plan.beyond.length,
    };
  }

  const tiers = new Set(GOALS[(settings?.goal as Goal) ?? "mastery"]);
  const recall: StudyView["recall"] = [];
  const row = (t: TopicWithStage): TopicRow => {
    const p = progress.get(t.id);
    const st = stateOf(p, deadline);
    if (st === "recall") recall.push({ id: t.id, title: t.title });
    return {
      id: t.id,
      title: t.title,
      tier: t.tier,
      yield: t.yield,
      briefMin: t.briefMin,
      deepMin: t.deepMin,
      state: st,
      score: p?.completedAt ? `${p.checksRight}/${p.checksTotal}` : null,
      depth: depthById.get(t.id) ?? null,
      known: isKnown(t, proven, p),
    };
  };
  const rows: StudyView["stages"] =
    key === "jd"
      ? groupByStage(topics).map((g) => ({ ...g, topics: g.topics.map(row) }))
      : stages(key).map((st) => ({
          key: `${key}-${st.no}`,
          no: st.no,
          title: st.title,
          goal: st.goal,
          topics: st.topics.map((t) => row(getTopic(t.id)!)),
        }));
  const inScope = topics.filter((t) => tiers.has(t.tier));
  return {
    key,
    track: key === "jd" ? null : key,
    title: key === "jd" ? settings?.label ?? "Job plan" : getTrack(key).title,
    settings: settings
      ? {
          goal: settings.goal as Goal,
          source: settings.source as "mine" | "everyone",
          days: settings.days,
          minutesPerDay: settings.minutesPerDay,
          dayNumber: settings.days - daysLeft + 1,
          daysLeft,
        }
      : null,
    stages: rows,
    plan: planView,
    recall: recall.slice(0, 8),
    dueCards,
    progress: {
      done: inScope.filter((t) => progress.get(t.id)?.completedAt).length,
      inScope: inScope.length,
      total: topics.length,
    },
    totals: roadmapTotals(key === "jd" ? undefined : key),
  };
}

/** A job plan's topics grouped by track and stage, in roadmap order. */
function groupByStage(topics: TopicWithStage[]) {
  const groups = new Map<string, { key: string; no: number; title: string; goal: string; topics: TopicWithStage[] }>();
  const sorted = [...topics].sort(
    (a, b) => TRACK_IDS.indexOf(a.track) - TRACK_IDS.indexOf(b.track) || a.order - b.order
  );
  for (const t of sorted) {
    const k = `${t.track}-${t.stage}`;
    if (!groups.has(k)) groups.set(k, { key: k, no: t.stage, title: `${getTrack(t.track).title}: ${t.stageTitle}`, goal: "", topics: [] });
    groups.get(k)!.topics.push(t);
  }
  return [...groups.values()];
}

/** One plan's view: a track's roadmap with its plan, or the job-description plan. */
export async function getStudyView(userId: string, key: PlanKey = "python"): Promise<StudyView> {
  return studyViewFor(await learnerState(userId), key);
}

/** Views for every plan the learner has saved, the focus track first. Today merges these. */
export async function getActiveStudyViews(userId: string, focus: TrackId): Promise<StudyView[]> {
  const state = await learnerState(userId);
  const keys = state.plans
    .map((p) => p.planKey)
    .filter((k): k is PlanKey => k === "jd" || (isTrackId(k) && hasRoadmap(k)));
  keys.sort((a, b) => (a === focus ? -1 : b === focus ? 1 : a === "jd" ? 1 : b === "jd" ? -1 : 0));
  return keys.map((k) => studyViewFor(state, k));
}

/* ---------------- one topic ---------------- */

export interface PublicCheck {
  id: string;
  kind: "predict" | "concept" | "review";
  prompt: string;
  code: string | null;
  options: string[];
}

export interface TopicView {
  id: string;
  track: TrackId;
  trackTitle: string;
  title: string;
  stageTitle: string;
  stageNo: number;
  tier: Tier;
  yield: 1 | 2 | 3;
  briefMin: number;
  deepMin: number;
  covers: string[];
  brief: string;
  deep: string;
  docs: string | null;
  media: RoadmapMedia[];
  cards: { id: string; q: string; twists: string[]; a: string; trap: boolean }[];
  checks: PublicCheck[];
  skill: { id: string; title: string; status: MasteryStatus } | null;
  state: TopicState;
  score: string | null;
  briefRead: boolean;
  deepRead: boolean;
  planDepth: Depth | null;
  prev: { id: string; title: string } | null;
  next: { id: string; title: string } | null;
}

export async function getTopicView(userId: string, topicId: string): Promise<TopicView | null> {
  const t = getTopic(topicId);
  if (!t) return null;
  const state = await learnerState(userId);
  const { progress, skillStatus } = state;
  // Depth comes from the track's plan; a job plan that includes the topic counts when there's none.
  let study = studyViewFor(state, t.track);
  const jd = state.plans.find((x) => x.planKey === "jd");
  if (!study.settings && jd?.topicIds?.includes(t.id)) study = studyViewFor(state, "jd");
  const p = progress.get(t.id);
  const row = study.stages.flatMap((s) => s.topics).find((x) => x.id === t.id)!;
  const list = allTopics(t.track);
  const prev = list[t.order - 1];
  const next = list[t.order + 1];
  const sk = t.skill ? getSkill(t.skill) : undefined;
  return {
    id: t.id,
    track: t.track,
    trackTitle: getTrack(t.track).title,
    title: t.title,
    stageTitle: t.stageTitle,
    stageNo: t.stage,
    tier: t.tier,
    yield: t.yield,
    briefMin: t.briefMin,
    deepMin: t.deepMin,
    covers: t.covers,
    brief: t.brief,
    deep: t.deep,
    docs: t.docs,
    media: t.media,
    cards: t.interview.map((c, i) => ({ id: cardId(t.id, i), q: c.q, twists: c.twists, a: c.a, trap: c.trap })),
    checks: t.checks.map((c, i) => ({ id: checkId(t.id, i), kind: c.kind, prompt: c.prompt, code: c.code ?? null, options: c.options })),
    skill: sk ? { id: sk.id, title: sk.title, status: skillStatus(sk.id) ?? "not_learned" } : null,
    state: row.state,
    score: row.score,
    briefRead: Boolean(p?.briefRead),
    deepRead: Boolean(p?.deepRead),
    planDepth: row.depth,
    prev: prev ? { id: prev.id, title: prev.title } : null,
    next: next ? { id: next.id, title: next.title } : null,
  };
}

/* ---------------- interview question drill ---------------- */

export interface CardDrillView {
  cards: { id: string; topicId: string; topicTitle: string; prompt: string; reworded: boolean; a: string; trap: boolean }[];
  newCount: number;
  dueCount: number;
}

/**
 * Due cards first, then new cards from topics you've read or finished.
 * Each time a card comes back it may be asked in a different wording, because
 * interviewers rephrase and recognising one wording isn't knowing the idea.
 */
export async function getCardDrill(userId: string, limit = 12): Promise<CardDrillView> {
  const [states, progress] = await Promise.all([rs.cardStates(userId), rs.getTopicProgress(userId)]);
  const now = Date.now();
  const due: string[] = [];
  const fresh: string[] = [];
  for (const t of allTopics()) {
    const p = progress.get(t.id);
    const started = Boolean(p?.completedAt || p?.briefRead || p?.deepRead);
    t.interview.forEach((_, i) => {
      const id = cardId(t.id, i);
      const st = states.get(id);
      if (st) {
        if (st.dueDate.getTime() <= now) due.push(id);
      } else if (started) fresh.push(id);
    });
  }
  due.sort((a, b) => states.get(a)!.dueDate.getTime() - states.get(b)!.dueDate.getTime());
  const pick = [...due, ...fresh].slice(0, limit);
  return {
    dueCount: due.length,
    newCount: fresh.length,
    cards: pick.map((id) => {
      const [topicId, rest] = id.split("#q");
      const t = getTopic(topicId)!;
      const c = t.interview[Number(rest)];
      const wordings = [c.q, ...c.twists];
      const reps = states.get(id)?.reps ?? 0;
      const w = wordings[reps % wordings.length];
      return { id, topicId, topicTitle: t.title, prompt: w, reworded: w !== c.q, a: c.a, trap: c.trap };
    }),
  };
}

/* ---------------- "An AI wrote this" drill ---------------- */

/**
 * A mixed set of AI-code review questions: code that looks right and isn't, the way
 * assistant-written code fails. Topics you've started come first, then the rest of your goal.
 */
export async function getAiReviewDrill(userId: string, size = 10): Promise<{ checks: PublicCheck[]; total: number }> {
  const [progress, enrollment] = await Promise.all([rs.getTopicProgress(userId), store.getEnrollment(userId)]);
  const focus = trackForPath(enrollment?.pathId);
  const settings = await rs.getStudyPlan(userId, focus);
  const tiers = new Set(GOALS[(settings?.goal as Goal) ?? "interview"]);
  const pool = allTopics().flatMap((t) =>
    t.checks.flatMap((c, i) =>
      c.kind === "review"
        ? [
            {
              started: progress.has(t.id),
              inGoal: t.track === focus && tiers.has(t.tier),
              check: { id: checkId(t.id, i), kind: c.kind, prompt: c.prompt, code: c.code ?? null, options: c.options },
            },
          ]
        : []
    )
  );
  // Started topics first, then your focus track's goal, then everything else.
  const rank = (x: (typeof pool)[number]) => (x.started ? 0 : x.inGoal ? 1 : 2) + Math.random();
  const picked = pool
    .map((x) => ({ x, r: rank(x) }))
    .sort((a, b) => a.r - b.r)
    .slice(0, size)
    .map(({ x }) => x.check);
  return { checks: picked, total: pool.length };
}

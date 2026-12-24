import type { Item, ItemRole, PathId, Skill } from "@/content/schema";
import { allPaths, curriculumFor, getItem, getItemsForSkill, getPath, getSkill } from "@/content/registry";
import { toPublicItem, type PublicItem } from "@/server/content/public";
import { judgeMode } from "@/server/judge";
import { isLlmConfigured } from "@/server/coach";
import { buildTodayPlan, pickCheckItems } from "@/server/learner/plan";
import * as store from "@/server/learner/store";
import { focusTrack } from "@/server/tracks";
import type { MasteryStatus } from "@/types/learning";
import { allTopics } from "@/content/roadmap";
import { getTrack, trackForPath } from "@/content/tracks";
import type { RoadmapMedia } from "@/content/roadmap/schema";
import { mistakeLabelFor } from "@/lib/diagnosis";
import { contentLang } from "@/content/i18n/lang";
import { interleave } from "@/lib/interleave";
import { glossaryHits, type GlossaryHit } from "@/content/glossary/match";

export type SkillCard = Pick<Skill, "id" | "title" | "outcome" | "minutes" | "path"> & {
  status: MasteryStatus;
  pKnown: number;
};

function card(skill: Skill, m: Record<string, { status: MasteryStatus; pKnown: number }>): SkillCard {
  return {
    id: skill.id,
    title: skill.title,
    outcome: skill.outcome,
    minutes: skill.minutes,
    path: skill.path,
    status: m[skill.id]?.status ?? "not_learned",
    pKnown: m[skill.id]?.pKnown ?? 0.2,
  };
}

export interface ShellView {
  solvedAlone: number;
  soloAttempted: number;
  dueCount: number;
  pathTitle: string;
  /** The learner's focused track, shown quietly in the header */
  focusTrackTitle: string;
  isGuest: boolean;
  name: string;
}

export async function getShellView(user: { id: string; name: string; isAnonymous?: boolean | null }): Promise<ShellView> {
  const [solo, due, enrollment, focus] = await Promise.all([
    store.soloStats(user.id),
    store.dueReviewSkills(user.id),
    store.getEnrollment(user.id),
    focusTrack(user.id),
  ]);
  return {
    solvedAlone: solo.solvedAlone,
    soloAttempted: solo.attempted,
    dueCount: due.length,
    pathTitle: enrollment ? getPath(enrollment.pathId)?.title ?? "" : "",
    focusTrackTitle: getTrack(focus).title,
    isGuest: Boolean(user.isAnonymous),
    name: user.name,
  };
}

/* ---------------- today ---------------- */

export interface TodayView {
  pathId: PathId;
  pathTitle: string;
  dailyMinutes: number;
  targetDate: string | null;
  /** Whole days until the target date, null if none */
  daysLeft: number | null;
  placed: boolean;
  plan: {
    reviews: { skill: SkillCard; itemId: string }[];
    prove: { skill: SkillCard }[];
    learn: SkillCard | null;
    upNext: SkillCard[];
    minutes: number;
    finishedPath: boolean;
  };
  counts: { known: number; shaky: number; notLearned: number; total: number };
  solo: Awaited<ReturnType<typeof store.soloStats>>;
  topMistake: { tag: string; count: number } | null;
  judge: ReturnType<typeof judgeMode>;
}

export async function getTodayView(userId: string): Promise<TodayView | null> {
  const enrollment = await store.getEnrollment(userId);
  if (!enrollment) return null;
  const pathId = enrollment.pathId as PathId;
  const curriculum = curriculumFor(pathId);
  const [m, due, counts, solo, mistakes] = await Promise.all([
    store.getMasteryMap(userId),
    store.dueReviewSkills(userId),
    store.attemptCountsByItem(userId),
    store.soloStats(userId),
    store.topMistakes(userId, 1),
  ]);
  const status = (id: string): MasteryStatus => m[id]?.status ?? "not_learned";
  const plan = buildTodayPlan({
    curriculum,
    status,
    dueSkillIds: due,
    itemsFor: getItemsForSkill,
    attemptsByItem: counts,
    dailyMinutes: enrollment.dailyMinutes,
  });
  const c = (id: string) => card(getSkill(id)!, m);
  const statuses = curriculum.map((s) => status(s.id));
  return {
    pathId,
    pathTitle: getPath(pathId)?.title ?? pathId,
    dailyMinutes: enrollment.dailyMinutes,
    targetDate: enrollment.targetDate ? enrollment.targetDate.toISOString().slice(0, 10) : null,
    daysLeft: enrollment.targetDate ? Math.ceil((enrollment.targetDate.getTime() - Date.now()) / 86_400_000) : null,
    placed: Object.keys(m).length > 0,
    plan: {
      reviews: plan.reviews.map((r) => ({ skill: c(r.skillId), itemId: r.itemId })),
      prove: plan.prove.map((p) => ({ skill: c(p.skillId) })),
      learn: plan.learn ? c(plan.learn.skillId) : null,
      upNext: plan.upNext.map(c),
      minutes: plan.minutes,
      finishedPath: plan.finishedPath,
    },
    counts: {
      known: statuses.filter((s) => s === "known").length,
      shaky: statuses.filter((s) => s === "shaky").length,
      notLearned: statuses.filter((s) => s === "not_learned").length,
      total: curriculum.length,
    },
    solo,
    topMistake: mistakes[0] ? { tag: mistakes[0].tag, count: mistakes[0].count } : null,
    judge: judgeMode(),
  };
}

/* ---------------- map ---------------- */

export interface MapView {
  pathId: PathId;
  pathTitle: string;
  groups: { pathId: PathId; title: string; skills: (SkillCard & { prerequisites: string[]; reviewDue: string | null })[] }[];
}

export async function getMapView(userId: string): Promise<MapView | null> {
  const enrollment = await store.getEnrollment(userId);
  if (!enrollment) return null;
  const pathId = enrollment.pathId as PathId;
  const [m, upcoming] = await Promise.all([store.getMasteryMap(userId), store.upcomingReviews(userId)]);
  const dueBySkill = new Map(upcoming.map((r) => [r.skillId, r.due.toISOString()]));
  const curriculum = curriculumFor(pathId);
  const groups = new Map<PathId, MapView["groups"][number]>();
  for (const s of curriculum) {
    const g = groups.get(s.path) ?? { pathId: s.path, title: getPath(s.path)?.title ?? s.path, skills: [] };
    g.skills.push({ ...card(s, m), prerequisites: s.prerequisites, reviewDue: dueBySkill.get(s.id) ?? null });
    groups.set(s.path, g);
  }
  return { pathId, pathTitle: getPath(pathId)?.title ?? pathId, groups: [...groups.values()] };
}

/* ---------------- lesson ---------------- */

/** Every role's step name, in the order of the full ladder. */
export const ROLE_LABEL: Record<ItemRole, string> = {
  hook: "Guess first",
  predict: "Predict the output",
  order: "Put the lines in order",
  fix: "Fix the bug",
  ai_review: "Review AI-written code",
  modify: "Change working code",
  write: "Write it yourself",
  transfer: "Same idea, new problem",
  explain: "Say it back",
  check: "Solo check",
};

const ROLE_LABEL_HI: Record<ItemRole, string> = {
  hook: "पहले अंदाज़ा",
  predict: "Output बताइए",
  order: "Lines को क्रम में लगाएँ",
  fix: "Bug ठीक करें",
  ai_review: "AI के code का review",
  modify: "चलता code बदलें",
  write: "खुद लिखें",
  transfer: "वही idea, नया problem",
  explain: "अपने शब्दों में बताइए",
  check: "Solo check",
};

/** A step's name in the request's language. */
export function roleLabel(role: ItemRole): string {
  return (contentLang() === "hi" ? ROLE_LABEL_HI : ROLE_LABEL)[role];
}

export type LessonRoute = "quick" | "deep";

/**
 * Two routes through a skill. Quick is the default, a few minutes long: guess, the idea, one prediction,
 * judge some AI code, write it, one solo check. Deep is offered when a learner struggles and walks the full
 * ladder: understand, see it run, predict, complete, debug, modify, build, transfer, explain, prove.
 * Items a skill doesn't have yet are skipped.
 */
const ROUTES: Record<LessonRoute, { role: ItemRole; take: number }[]> = {
  quick: [
    { role: "hook", take: 1 },
    { role: "predict", take: 1 },
    { role: "ai_review", take: 1 },
    { role: "write", take: 1 },
    { role: "check", take: 1 },
  ],
  deep: [
    { role: "hook", take: 1 },
    { role: "predict", take: 2 },
    { role: "order", take: 1 },
    { role: "fix", take: 1 },
    { role: "ai_review", take: 1 },
    { role: "modify", take: 1 },
    { role: "write", take: 1 },
    { role: "transfer", take: 1 },
    { role: "explain", take: 1 },
    { role: "check", take: 2 },
  ],
};

export interface LessonStep {
  item: PublicItem;
  label: string;
  passed: boolean;
  tried: boolean;
}

/** Theory shown beside a lesson: this skill's roadmap topics, and topics of prerequisites not learned yet. */
export interface LessonTheory {
  id: string;
  title: string;
  brief: string;
  media: RoadmapMedia[];
  /** "needed": builds on a skill not learned yet. "refresh": a shaky prerequisite. "this": this lesson's own topic. */
  reason: "needed" | "refresh" | "this";
  forSkill: string;
}

export interface LessonView {
  route: LessonRoute;
  /** Steps in the other route, so the switch can say what it costs */
  otherRouteSteps: number;
  skill: Skill;
  pathTitle: string;
  status: MasteryStatus;
  pKnown: number;
  steps: LessonStep[];
  prerequisites: { id: string; title: string; status: MasteryStatus }[];
  next: { id: string; title: string } | null;
  judge: ReturnType<typeof judgeMode>;
  coachKind: "llm" | "built-in";
  mistakeTags: string[];
  theory: LessonTheory[];
  /** Glossary words used in the idea text, for tap-to-explain */
  terms: GlossaryHit[];
}

function lessonTheory(skill: Skill, m: Record<string, { status: MasteryStatus }>): LessonTheory[] {
  const topics = allTopics();
  const pick = (skillId: string, reason: LessonTheory["reason"], max: number): LessonTheory[] =>
    topics
      .filter((t) => t.skill === skillId)
      .slice(0, max)
      .map((t) => ({ id: t.id, title: t.title, brief: t.brief, media: t.media, reason, forSkill: getSkill(skillId)?.title ?? skillId }));
  const pre = skill.prerequisites.flatMap((id) => {
    const st = m[id]?.status ?? "not_learned";
    return st === "known" ? [] : pick(id, st === "not_learned" ? "needed" : "refresh", 1);
  });
  return [...pre.filter((t) => t.reason === "needed"), ...pre.filter((t) => t.reason === "refresh"), ...pick(skill.id, "this", 3)];
}

export function lessonItems(skillId: string, route: LessonRoute = "quick"): Item[] {
  const items = getItemsForSkill(skillId);
  return ROUTES[route].flatMap((l) => items.filter((i) => i.role === l.role).slice(0, l.take));
}

/** Idea steps (not items) each route shows, for step counts. Deep splits "see it run" into its own step. */
const IDEA_STEPS: Record<LessonRoute, number> = { quick: 1, deep: 2 };

export async function getLessonView(userId: string, skillId: string, route: LessonRoute = "quick"): Promise<LessonView | null> {
  const skill = getSkill(skillId);
  if (!skill) return null;
  const items = lessonItems(skillId, route);
  const other: LessonRoute = route === "quick" ? "deep" : "quick";
  const [m, attemptRows, enrollment, mistakes] = await Promise.all([
    store.getMasteryMap(userId),
    store.attemptsForItems(userId, items.map((i) => i.id)),
    store.getEnrollment(userId),
    store.topMistakes(userId, 5),
  ]);
  const real = attemptRows.filter((a) => a.mode !== "placement");
  const steps = items.map((item) => ({
    item: toPublicItem(item),
    label: roleLabel(item.role),
    passed: real.some((a) => a.itemId === item.id && a.passed),
    tried: real.some((a) => a.itemId === item.id),
  }));
  const curriculum = enrollment ? curriculumFor(enrollment.pathId as PathId) : [];
  const idx = curriculum.findIndex((s) => s.id === skillId);
  const nextSkill = idx >= 0 ? curriculum.slice(idx + 1).find((s) => (m[s.id]?.status ?? "not_learned") !== "known") : undefined;
  return {
    route,
    otherRouteSteps: lessonItems(skillId, other).length + IDEA_STEPS[other],
    skill,
    pathTitle: getPath(skill.path)?.title ?? skill.path,
    status: m[skillId]?.status ?? "not_learned",
    pKnown: m[skillId]?.pKnown ?? 0.2,
    steps,
    prerequisites: skill.prerequisites.map((id) => ({
      id,
      title: getSkill(id)?.title ?? id,
      status: m[id]?.status ?? "not_learned",
    })),
    next: nextSkill ? { id: nextSkill.id, title: nextSkill.title } : null,
    judge: judgeMode(),
    coachKind: isLlmConfigured() ? "llm" : "built-in",
    mistakeTags: mistakes.map((x) => x.tag),
    theory: lessonTheory(skill, m),
    terms: glossaryHits([skill.idea, skill.analogy], { lang: contentLang(), track: trackForPath(skill.path) }),
  };
}

/* ---------------- review & prove ---------------- */

export interface DrillView {
  title: string;
  subtitle: string;
  context: "review" | "prove";
  items: { item: PublicItem; skillTitle: string }[];
  judge: ReturnType<typeof judgeMode>;
}

export async function getReviewView(userId: string): Promise<DrillView> {
  const [due, counts] = await Promise.all([store.dueReviewSkills(userId), store.attemptCountsByItem(userId)]);
  // Interleaved: skills from different paths take turns, so a review never runs one subject in a row.
  const skills = interleave(due.slice(0, 8), (id) => getSkill(id)?.path ?? "");
  const items = skills.flatMap((skillId) =>
    pickCheckItems(getItemsForSkill(skillId), counts, 1).map((id) => ({
      item: toPublicItem(getItem(id)!),
      skillTitle: getSkill(skillId)?.title ?? skillId,
    }))
  );
  return {
    title: hi() ? "Reviews" : "Reviews",
    subtitle: hi()
      ? "जानबूझकर अंतराल पर। भूलने से ठीक पहले किसी चीज़ को याद करना ही उसे पक्का करता है।"
      : "Spaced out on purpose. Recalling something just before you'd forget it is what makes it stick.",
    context: "review",
    items,
    judge: judgeMode(),
  };
}

export async function getProveView(userId: string, skillId: string): Promise<DrillView | null> {
  const skill = getSkill(skillId);
  if (!skill) return null;
  const counts = await store.attemptCountsByItem(userId);
  const ids = pickCheckItems(getItemsForSkill(skillId), counts, 2);
  return {
    title: hi() ? `साबित करें: ${skill.title}` : `Prove it: ${skill.title}`,
    subtitle: hi()
      ? "दो solo सवाल, कोई hint नहीं। पास करें और यह skill हरी हो जाएगी, तो lesson छोड़ सकते हैं।"
      : "Two solo questions, no hints. Pass them and this skill turns green, so you skip the lesson.",
    context: "prove",
    items: ids.map((id) => ({ item: toPublicItem(getItem(id)!), skillTitle: skill.title })),
    judge: judgeMode(),
  };
}

/* ---------------- interview ---------------- */

export interface InterviewView {
  id: string;
  endsAt: string;
  finished: boolean;
  report: Record<string, unknown> | null;
  items: { item: PublicItem; skillTitle: string }[];
}

export async function getInterviewView(userId: string, id: string): Promise<InterviewView | null> {
  const iv = await store.getInterview(userId, id);
  if (!iv) return null;
  return {
    id: iv.id,
    endsAt: iv.endsAt.toISOString(),
    finished: Boolean(iv.finishedAt),
    report: (iv.report as Record<string, unknown>) ?? null,
    items: iv.itemIds.map((itemId) => {
      const item = getItem(itemId)!;
      return { item: toPublicItem(item), skillTitle: getSkill(item.skillId)?.title ?? item.skillId };
    }),
  };
}

export async function getInterviewList(userId: string) {
  const rows = await store.listInterviews(userId);
  return rows.map((r) => ({
    id: r.id,
    startedAt: r.startedAt.toISOString(),
    finished: Boolean(r.finishedAt),
    passed: Number((r.report as { passed?: number } | null)?.passed ?? 0),
    total: r.itemIds.length,
  }));
}

/* ---------------- proof ---------------- */

const hi = () => contentLang() === "hi";

export function mistakeLabel(tag: string): string {
  return mistakeLabelFor(tag, contentLang());
}

export interface ProofView {
  solo: Awaited<ReturnType<typeof store.soloStats>>;
  practice: Awaited<ReturnType<typeof store.practiceTotals>>;
  mistakes: { tag: string; label: string; count: number; lastSeen: string }[];
  counts: { known: number; shaky: number; notLearned: number; total: number };
  knownSkills: string[];
  interviews: Awaited<ReturnType<typeof getInterviewList>>;
  pathTitle: string;
}

export async function getProofView(userId: string): Promise<ProofView | null> {
  const enrollment = await store.getEnrollment(userId);
  if (!enrollment) return null;
  const curriculum = curriculumFor(enrollment.pathId as PathId);
  const [solo, practice, mistakes, m, interviews] = await Promise.all([
    store.soloStats(userId),
    store.practiceTotals(userId),
    store.topMistakes(userId, 8),
    store.getMasteryMap(userId),
    getInterviewList(userId),
  ]);
  const statuses = curriculum.map((s) => m[s.id]?.status ?? "not_learned");
  return {
    solo,
    practice,
    mistakes: mistakes.map((x) => ({ tag: x.tag, label: mistakeLabel(x.tag), count: x.count, lastSeen: x.lastSeen.toISOString() })),
    counts: {
      known: statuses.filter((s) => s === "known").length,
      shaky: statuses.filter((s) => s === "shaky").length,
      notLearned: statuses.filter((s) => s === "not_learned").length,
      total: curriculum.length,
    },
    knownSkills: curriculum.filter((s) => m[s.id]?.status === "known").map((s) => s.title),
    interviews,
    pathTitle: getPath(enrollment.pathId)?.title ?? "",
  };
}

/** Paths a learner can pick, in the request's language. */
export function publicPaths() {
  return allPaths().map((p) => ({
    id: p.id,
    title: p.title,
    blurb: p.blurb,
    skills: curriculumFor(p.id).length,
  }));
}

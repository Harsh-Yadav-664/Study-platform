import { allTopics, getCard, getCheck, getTopic, hasRoadmap, roadmapTracks, type TopicWithStage } from "@/content/roadmap";
import { getItem, getPath, getSkill, skillsInPath } from "@/content/registry";
import { getTrack, isTrackId, trackForPath, type TrackId } from "@/content/tracks";
import { listExams, myCertificates } from "@/server/exams";
import { getStreakView } from "@/server/habit/daily";
import { getReadiness } from "@/server/readiness";
import { t, type DictKey, type Lang } from "@/lib/i18n";
import { planDaysLeft, planDeadline, type TopicProgressRow } from "@/server/learner/roadmapStore";
import { recallDue } from "@/server/learner/studyPlan";
import { liveTracks } from "@/server/tracks";
import { createProfileContext, type ProfileContext } from "./context";
import {
  buildActivity,
  dayKey,
  firstTryStats,
  pickRevision,
  rankAreas,
  stageScores,
  stageToFinish,
  streakFrom,
  suggestNextSteps,
  type ActivityEvent,
  type RevisionCandidate,
} from "./insights";
import type { AreaScore, LoadedPanel, PanelDataMap, PanelId, ProfileUser, StageScore } from "./types";

/**
 * The profile page is a list of panels. To add one:
 *   1. add its data type to PanelDataMap in ./types.ts (that creates its PanelId),
 *   2. add one entry to PANELS below (title, description, how to load it),
 *   3. add its component to the map in src/components/profile/ProfilePanels.tsx.
 * TypeScript flags a missing step. Each panel loads on its own, so one that fails
 * shows a small note and the rest of the page still works.
 */

export interface PanelDef<K extends PanelId> {
  id: K;
  title: DictKey;
  description: DictKey;
  /** Spans two columns on wide screens */
  wide: boolean;
  load(ctx: ProfileContext): Promise<PanelDataMap[K]>;
}

export type AnyPanelDef = { [K in PanelId]: PanelDef<K> }[PanelId];

/** Where the mixed quiz lives. */
const QUIZ_HREF = "/quiz";
const ROADMAP_HREF = "/roadmap";
/** Answers from the skill check only place you; they don't count as first tries. */
const NOT_SCORED_MODES = new Set(["placement"]);

/* ---------------- shared, computed once per page view ---------------- */

function memo<T>(fn: (ctx: ProfileContext) => Promise<T>): (ctx: ProfileContext) => Promise<T> {
  const cache = new WeakMap<ProfileContext, Promise<T>>();
  return (ctx) => {
    let p = cache.get(ctx);
    if (!p) {
      p = fn(ctx);
      cache.set(ctx, p);
    }
    return p;
  };
}

function stageLabel(ctx: ProfileContext, topic: TopicWithStage): string {
  return ctx.say("profile.where.stage", { track: getTrack(topic.track).title, no: topic.stage });
}

const focusTrack = memo(async (ctx) => trackForPath((await ctx.src.enrollment())?.pathId));

/** The roadmap the stage view is about: the focus track's, or the first one built. */
const stageTrack = memo(async (ctx): Promise<TrackId | null> => {
  const focus = await focusTrack(ctx);
  return hasRoadmap(focus) ? focus : roadmapTracks()[0] ?? null;
});

const stagesOf = memo(async (ctx): Promise<StageScore[]> => {
  const track = await stageTrack(ctx);
  if (!track) return [];
  const progress = await ctx.src.progress();
  return stageScores(
    allTopics(track).map((tp) => {
      const p = progress.get(tp.id);
      return {
        id: tp.id,
        title: tp.title,
        track: tp.track,
        stage: tp.stage,
        stageTitle: tp.stageTitle,
        done: Boolean(p?.completedAt),
        right: p?.checksRight ?? 0,
        total: p?.checksTotal ?? 0,
      };
    })
  );
});

/** Every scored area: finished roadmap topics (quick-check score) and skills (first tries on their exercises). */
const areasOf = memo(async (ctx): Promise<AreaScore[]> => {
  const [progress, log] = await Promise.all([ctx.src.progress(), ctx.src.log()]);
  const areas: AreaScore[] = [];
  for (const [id, p] of progress) {
    const topic = getTopic(id);
    if (!topic || !p.completedAt || p.checksTotal === 0) continue;
    areas.push({
      kind: "topic",
      id,
      title: topic.title,
      where: stageLabel(ctx, topic),
      right: p.checksRight,
      total: p.checksTotal,
      score: p.checksRight / p.checksTotal,
      lastAt: p.updatedAt.toISOString(),
      href: `/roadmap/${id}`,
    });
  }
  const bySkill = new Map<string, typeof log>();
  for (const a of log) {
    if (a.mode !== "practice" && a.mode !== "check" && a.mode !== "review") continue;
    const skillId = getItem(a.itemId)?.skillId;
    if (!skillId) continue;
    bySkill.set(skillId, [...(bySkill.get(skillId) ?? []), a]);
  }
  for (const [skillId, rows] of bySkill) {
    const skill = getSkill(skillId);
    if (!skill) continue;
    const { right, total } = firstTryStats(rows);
    if (total === 0) continue;
    areas.push({
      kind: "skill",
      id: skillId,
      title: skill.title,
      where: getPath(skill.path)?.title ?? "",
      right,
      total,
      score: right / total,
      lastAt: rows[rows.length - 1].createdAt.toISOString(),
      href: `/learn/${skillId}`,
    });
  }
  return areas;
});

const rankedAreas = memo(async (ctx) => rankAreas(await areasOf(ctx)));

const revisionOf = memo(async (ctx) => {
  const [progress, plans] = await Promise.all([ctx.src.progress(), ctx.src.plans()]);
  const deadlineFor = (track: TrackId) => {
    const plan = plans.find((p) => p.planKey === track);
    return plan ? planDeadline(plan) : null;
  };
  const cands: RevisionCandidate[] = [];
  for (const [id, p] of progress) {
    const topic = getTopic(id);
    if (!topic || !p.completedAt) continue;
    cands.push({
      topicId: id,
      title: topic.title,
      lastTouched: p.updatedAt,
      right: p.checksRight,
      total: p.checksTotal,
      recallDue: recallDue(p, deadlineFor(topic.track), ctx.now),
    });
  }
  return pickRevision(cands, ctx.now, { say: ctx.say });
});

function finishedCount(progress: Map<string, TopicProgressRow>): number {
  let n = 0;
  for (const p of progress.values()) if (p.completedAt) n++;
  return n;
}

/* ---------------- activity events ---------------- */

const activityEvents = memo(async (ctx): Promise<ActivityEvent[]> => {
  const [log, progress, cards] = await Promise.all([ctx.src.log(), ctx.src.progress(), ctx.src.cards()]);
  const events: ActivityEvent[] = [];
  for (const a of log) {
    const passed = a.passed && !a.solutionSeen;
    if (a.mode === "topic") {
      const topic = getCheck(a.itemId)?.topic;
      if (topic) events.push({ at: a.createdAt, kind: "check", key: `topic:${topic.id}`, title: topic.title, href: `/roadmap/${topic.id}`, passed });
      continue;
    }
    if (a.mode === "placement") {
      events.push({ at: a.createdAt, kind: "check", key: "placement", title: ctx.say("profile.act.placement"), href: "/check", passed });
      continue;
    }
    if (a.mode === "interview") {
      events.push({ at: a.createdAt, kind: "practice", key: "interview", title: ctx.say("profile.act.interview"), href: "/interview", passed });
      continue;
    }
    const skill = getSkill(getItem(a.itemId)?.skillId ?? "");
    if (!skill) continue;
    const kind = a.mode === "review" ? "review" : a.mode === "check" ? "check" : "practice";
    events.push({ at: a.createdAt, kind, key: `skill:${skill.id}`, title: skill.title, href: `/learn/${skill.id}`, passed });
  }
  for (const [id, p] of progress) {
    const topic = getTopic(id);
    if (!topic || !(p.briefRead || p.deepRead)) continue;
    events.push({ at: p.updatedAt, kind: "read", key: `topic:${id}`, title: topic.title, href: `/roadmap/${id}`, passed: null });
  }
  for (const [id, c] of cards) {
    const topic = getCard(id)?.topic;
    if (!topic || !c.last_review) continue;
    events.push({ at: new Date(c.last_review), kind: "card", key: `topic:${topic.id}`, title: topic.title, href: "/questions", passed: null });
  }
  return events;
});

/* ---------------- the panels, in page order ---------------- */

export const PANELS = [
  {
    id: "summary",
    title: "profile.summary.title",
    description: "profile.summary.description",
    wide: true,
    async load(ctx) {
      const [events, log, progress, mastery, solo, focus] = await Promise.all([
        activityEvents(ctx),
        ctx.src.log(),
        ctx.src.progress(),
        ctx.src.mastery(),
        ctx.src.solo(),
        focusTrack(ctx),
      ]);
      const created = ctx.user.createdAt ? new Date(ctx.user.createdAt) : null;
      return {
        name: ctx.user.isAnonymous ? "" : ctx.user.name,
        isGuest: Boolean(ctx.user.isAnonymous),
        memberSince: created && !Number.isNaN(created.getTime()) ? dayKey(created) : null,
        focusTrack: { id: focus, title: getTrack(focus).title },
        streak: streakFrom(
          events.map((e) => dayKey(e.at)),
          ctx.now
        ),
        tracks: liveTracks().map((tr) => {
          const topics = allTopics(tr.id);
          const skills = tr.paths.flatMap((p) => skillsInPath(p));
          return {
            id: tr.id,
            title: tr.title,
            focused: tr.id === focus,
            roadmap: hasRoadmap(tr.id) ? { done: topics.filter((x) => progress.get(x.id)?.completedAt).length, total: topics.length } : null,
            skills: { proven: skills.filter((s) => mastery[s.id]?.status === "known").length, total: skills.length },
          };
        }),
        answered: log.filter((a) => !NOT_SCORED_MODES.has(a.mode)).length,
        firstTry: firstTryStats(log.filter((a) => !NOT_SCORED_MODES.has(a.mode))),
        solo: { alone: solo.solvedAlone, attempted: solo.attempted },
      };
    },
  },
  {
    id: "next-steps",
    title: "profile.nextSteps.title",
    description: "profile.nextSteps.description",
    wide: false,
    async load(ctx) {
      const [log, progress, mastery, dueSkills, dueCards, ranked, revise, notebook, stages] = await Promise.all([
        ctx.src.log(),
        ctx.src.progress(),
        ctx.src.mastery(),
        ctx.src.dueSkills(),
        ctx.src.dueCards(),
        rankedAreas(ctx),
        revisionOf(ctx),
        ctx.src.notebook(),
        stagesOf(ctx),
      ]);
      const top = notebook.entries[0];
      return {
        steps: suggestNextSteps(
          {
            isNew: log.length === 0 && progress.size === 0,
            placed: Object.keys(mastery).length > 0,
            dueReviews: dueSkills.length,
            dueCards: dueCards.length,
            weakest: ranked.weak[0] ?? null,
            revise: revise[0] ?? null,
            topMistake: top ? { label: top.label, count: top.count, href: `/mistakes/${encodeURIComponent(top.tag)}` } : null,
            stage: stageToFinish(stages),
            quizHref: QUIZ_HREF,
            roadmapHref: ROADMAP_HREF,
          },
          3,
          ctx.say
        ),
      };
    },
  },
  {
    id: "habit",
    title: "profile.habit.title",
    description: "profile.habit.description",
    wide: false,
    async load(ctx) {
      const [streak, certs, exams] = await Promise.all([getStreakView(ctx.user.id), myCertificates(ctx.user.id), listExams(ctx.user.id, 5)]);
      const last = exams.find((e) => e.finishedAt && e.scorePct !== null);
      return {
        streak,
        certificates: certs.slice(0, 4).map((c) => ({ id: c.id, track: isTrackId(c.track) ? getTrack(c.track).title : c.track, band: c.band, issued: dayKey(c.issuedAt) })),
        lastTest: last
          ? { id: last.id, kind: last.kind, track: isTrackId(last.track) ? getTrack(last.track).title : last.track, pct: last.scorePct ?? 0, date: dayKey(last.finishedAt!) }
          : null,
      };
    },
  },
  {
    id: "readiness",
    title: "profile.readiness.title",
    description: "profile.readiness.description",
    wide: false,
    async load(ctx) {
      const all = await getReadiness(ctx.user.id, ctx.say("ready.exercises"));
      const best = [...all].sort((a, b) => b.score - a.score)[0];
      return {
        roles: all.map((r) => ({ id: r.role.id, title: r.role.title, score: r.score })),
        best: best ? { title: best.role.title, score: best.score, boost: best.boosts[0] ? { title: best.boosts[0].title, href: best.boosts[0].href } : null } : null,
      };
    },
  },
  {
    id: "revise",
    title: "profile.revise.title",
    description: "profile.revise.description",
    wide: false,
    async load(ctx) {
      const [dueSkills, dueCards, topics, progress] = await Promise.all([
        ctx.src.dueSkills(),
        ctx.src.dueCards(),
        revisionOf(ctx),
        ctx.src.progress(),
      ]);
      return {
        dueSkills: {
          count: dueSkills.length,
          titles: dueSkills
            .map((id) => getSkill(id)?.title)
            .filter((x): x is string => Boolean(x))
            .slice(0, 4),
        },
        dueCards: dueCards.length,
        topics,
        finishedTopics: finishedCount(progress),
      };
    },
  },
  {
    id: "activity",
    title: "profile.activity.title",
    description: "profile.activity.description",
    wide: true,
    async load(ctx) {
      const events = await activityEvents(ctx);
      return { ...buildActivity(events, ctx.now, { days: 14, recentLimit: 6, say: ctx.say }), everActive: events.length > 0 };
    },
  },
  {
    id: "strengths",
    title: "profile.strengths.title",
    description: "profile.strengths.description",
    wide: true,
    async load(ctx) {
      const [ranked, stages, track] = await Promise.all([rankedAreas(ctx), stagesOf(ctx), stageTrack(ctx)]);
      return { strong: ranked.strong, weak: ranked.weak, stages, stageTrackTitle: track ? getTrack(track).title : "" };
    },
  },
  {
    id: "mistakes",
    title: "profile.mistakes.title",
    description: "profile.mistakes.description",
    wide: false,
    async load(ctx) {
      const notebook = await ctx.src.notebook();
      return {
        entries: notebook.entries.slice(0, 5).map((e) => ({
          tag: e.tag,
          label: e.label,
          count: e.count,
          lastSeen: e.lastSeen,
          href: `/mistakes/${encodeURIComponent(e.tag)}`,
          skill: e.skill,
        })),
        total: notebook.total,
      };
    },
  },
  {
    id: "account",
    title: "profile.account.title",
    description: "profile.account.description",
    wide: false,
    async load(ctx) {
      const plans = await ctx.src.plans();
      const isGuest = Boolean(ctx.user.isAnonymous);
      return {
        isGuest,
        email: isGuest ? null : ctx.user.email ?? null,
        plans: plans.map((p) => {
          const track = liveTracks().find((tr) => tr.id === p.planKey);
          return {
            key: p.planKey,
            title: track ? track.title : p.label ?? ctx.say("profile.account.jobPlan"),
            daysLeft: planDaysLeft(p, ctx.now),
            href: track ? `/plan?track=${track.id}` : "/plan/job",
          };
        }),
      };
    },
  },
] as const satisfies readonly AnyPanelDef[];

/** Compile-time check: every PanelId has an entry above (the test checks there's exactly one). */
type MissingPanels = Exclude<PanelId, (typeof PANELS)[number]["id"]>;
export type PanelsCoverEveryId = MissingPanels extends never ? true : { missing: MissingPanels };
const coversEveryId: PanelsCoverEveryId = true;
void coversEveryId;

/** Loads every panel at once. A panel that throws comes back as `status: "error"`; the others still load. */
export async function loadProfile(user: ProfileUser, lang: Lang, now = new Date()): Promise<LoadedPanel[]> {
  const ctx = createProfileContext(user, lang, now);
  const defs: readonly AnyPanelDef[] = PANELS;
  const results = await Promise.allSettled(defs.map((d) => d.load(ctx)));
  return defs.map((d, i): LoadedPanel => {
    const base = { id: d.id, title: t(lang, d.title), description: t(lang, d.description), wide: d.wide };
    const r = results[i];
    if (r.status === "fulfilled") return { ...base, status: "ok", data: r.value } as LoadedPanel;
    console.error(`[profile] panel "${d.id}" failed to load`, r.reason);
    return { ...base, status: "error" };
  });
}

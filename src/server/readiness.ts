import type { TrackId } from "@/content/tracks";
import { stages } from "@/content/roadmap";
import type { RoadmapTopic } from "@/content/roadmap/schema";
import { skillsInPath } from "@/content/registry";
import { contentLang } from "@/content/i18n/lang";
import { ROLES, type RoleDef } from "@/content/roles";
import type { Skill } from "@/content/schema";
import * as rs from "@/server/learner/roadmapStore";
import * as store from "@/server/learner/store";

/**
 * Job readiness (pure core): how much of what a role needs the learner has shown, 0-100.
 * A topic counts fully when finished, scaled by its quick-check score (at least half once
 * finished); a topic only read counts a quarter. A lesson skill counts by its mastery estimate.
 * It is a study guide, not a hiring prediction.
 */

export interface TopicSignal {
  completed: boolean;
  read: boolean;
  right: number;
  total: number;
}

export function topicScore(s: TopicSignal | undefined): number {
  if (!s) return 0;
  if (s.completed) return s.total > 0 ? Math.max(0.5, s.right / s.total) : 1;
  return s.read ? 0.25 : 0;
}

export interface ReadinessUnit {
  kind: "topic" | "skill";
  id: string;
  title: string;
  href: string;
  area: string;
  weight: number;
  score: number;
}

export interface Readiness {
  role: { id: string; title: string };
  score: number;
  areas: { title: string; score: number }[];
  /** The three things that would raise the score most, with the points each could add */
  boosts: { title: string; href: string; area: string; points: number }[];
}

export function scoreUnits(role: { id: string; title: string }, units: readonly ReadinessUnit[]): Readiness {
  const total = units.reduce((s, u) => s + u.weight, 0);
  const got = units.reduce((s, u) => s + u.weight * u.score, 0);
  const areas = new Map<string, { w: number; got: number }>();
  for (const u of units) {
    const a = areas.get(u.area) ?? { w: 0, got: 0 };
    a.w += u.weight;
    a.got += u.weight * u.score;
    areas.set(u.area, a);
  }
  const boosts = units
    .map((u, i) => ({ u, i, gain: total ? (u.weight * (1 - u.score)) / total : 0 }))
    .filter((x) => x.gain > 0)
    .sort((a, b) => b.gain - a.gain || a.i - b.i)
    .slice(0, 3)
    .map(({ u, gain }) => ({ title: u.title, href: u.href, area: u.area, points: Math.max(1, Math.round(gain * 100)) }));
  return {
    role,
    score: total ? Math.round((100 * got) / total) : 0,
    areas: [...areas.entries()].map(([title, a]) => ({ title, score: a.w ? Math.round((100 * a.got) / a.w) : 0 })),
    boosts,
  };
}

/** A role's units: each topic of its stages (core and interview) and each skill of its paths, weight shared out per stage. */
export function roleUnits(
  role: RoleDef,
  topicSignal: (id: string) => TopicSignal | undefined,
  skillScore: (id: string) => number,
  stageTopics: (track: RoleDef["stages"][number]["track"], stage: string) => { title: string; topics: RoadmapTopic[] } | undefined,
  pathSkills: (path: RoleDef["paths"][number]["path"]) => Skill[],
  /** Area name for lesson-path exercises */
  exercisesLabel: string
): ReadinessUnit[] {
  const out: ReadinessUnit[] = [];
  for (const st of role.stages) {
    const found = stageTopics(st.track, st.stage);
    const topics = found?.topics.filter((t) => t.tier !== "mastery") ?? [];
    for (const t of topics)
      out.push({ kind: "topic", id: t.id, title: t.title, href: `/roadmap/${t.id}`, area: found!.title, weight: st.weight / topics.length, score: topicScore(topicSignal(t.id)) });
  }
  for (const p of role.paths) {
    const skills = pathSkills(p.path);
    for (const s of skills)
      out.push({ kind: "skill", id: s.id, title: s.title, href: `/learn/${s.id}`, area: exercisesLabel, weight: p.weight / skills.length, score: skillScore(s.id) });
  }
  return out;
}

export async function getReadiness(userId: string, exercisesLabel: string): Promise<Readiness[]> {
  const [progress, mastery] = await Promise.all([rs.getTopicProgress(userId), store.getMasteryMap(userId)]);
  const signal = (id: string): TopicSignal | undefined => {
    const p = progress.get(id);
    return p ? { completed: Boolean(p.completedAt), read: p.briefRead || p.deepRead, right: p.checksRight, total: p.checksTotal } : undefined;
  };
  const skillScore = (id: string) => (mastery[id]?.status === "known" ? 1 : Math.min(1, mastery[id]?.pKnown ?? 0));
  const stageTopics = (track: TrackId, stage: string) => {
    const st = stages(track).find((s) => s.id === stage);
    return st ? { title: st.title, topics: st.topics } : undefined;
  };
  const hi = contentLang() === "hi";
  return ROLES.map((r) => scoreUnits({ id: r.id, title: hi ? r.hi : r.title }, roleUnits(r, signal, skillScore, stageTopics, skillsInPath, exercisesLabel)));
}

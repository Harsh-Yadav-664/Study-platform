import type { Item, Skill } from "@/content/schema";
import type { MasteryStatus } from "@/types/learning";

export interface TodayPlan {
  reviews: { skillId: string; itemId: string }[];
  prove: { skillId: string; itemIds: string[] }[];
  learn: { skillId: string; minutes: number } | null;
  upNext: string[];
  minutes: number;
  finishedPath: boolean;
}

/** Check items for a skill, least-attempted first (stable). */
export function pickCheckItems(items: Item[], attemptsByItem: Map<string, number>, n: number): string[] {
  return items
    .filter((i) => i.role === "check")
    .map((i, idx) => ({ id: i.id, tries: attemptsByItem.get(i.id) ?? 0, idx }))
    .sort((a, b) => a.tries - b.tries || a.idx - b.idx)
    .slice(0, n)
    .map((x) => x.id);
}

/**
 * Today's plan, sized to the learner's daily minutes:
 * 1. spaced reviews that are due (keep what you learned),
 * 2. "prove it" checks for shaky skills (skip what you already know, fast),
 * 3. the next skill to learn.
 */
export function buildTodayPlan(input: {
  curriculum: Skill[];
  status: (skillId: string) => MasteryStatus;
  dueSkillIds: string[];
  itemsFor: (skillId: string) => Item[];
  attemptsByItem: Map<string, number>;
  dailyMinutes: number;
}): TodayPlan {
  const { curriculum, status, dueSkillIds, itemsFor, attemptsByItem, dailyMinutes } = input;
  const inCurriculum = new Set(curriculum.map((s) => s.id));
  const small = dailyMinutes <= 20;

  const reviews = dueSkillIds
    .filter((id) => inCurriculum.has(id))
    .slice(0, small ? 2 : 3)
    .flatMap((skillId) => pickCheckItems(itemsFor(skillId), attemptsByItem, 1).map((itemId) => ({ skillId, itemId })));

  const prove = curriculum
    .filter((s) => status(s.id) === "shaky")
    .slice(0, small ? 1 : 2)
    .map((s) => ({ skillId: s.id, itemIds: pickCheckItems(itemsFor(s.id), attemptsByItem, 2) }))
    .filter((p) => p.itemIds.length > 0);

  const notLearned = curriculum.filter((s) => status(s.id) === "not_learned");
  const learnSkill = notLearned[0];
  const learn = learnSkill ? { skillId: learnSkill.id, minutes: learnSkill.minutes } : null;
  const upNext = notLearned.slice(1, 4).map((s) => s.id);

  const minutes = reviews.length * 2 + prove.reduce((n, p) => n + p.itemIds.length * 2, 0) + (learn?.minutes ?? 0);
  return {
    reviews,
    prove,
    learn,
    upNext,
    minutes,
    finishedPath: curriculum.every((s) => status(s.id) === "known"),
  };
}

import { getDueReviews } from "@/lib/reviews";
import {
  BktState,
  PathId,
  PublicChallenge,
  SerializedFsrsCard,
  SkillNode,
  TodayTaskItem,
} from "@/types/learning";

export const PATH_META: {
  id: PathId;
  title: string;
  subtitle: string;
  badge: string;
}[] = [
  {
    id: "python-fundamentals",
    title: "Python Fundamentals",
    subtitle: "Variables, memory references, loops, dicts, functions, exceptions",
    badge: "Start Here if Rusty",
  },
  {
    id: "python-intermediate",
    title: "Python Intermediate & OOP",
    subtitle: "Classes, Car Showroom LLD, generators, decorators & clean typing",
    badge: "Job-Ready Core",
  },
  {
    id: "ml-python",
    title: "AI / ML Engineer Python",
    subtitle: "NumPy vectorization, cosine search, softmax, RAG & LLM JSON guards",
    badge: "Auto-Pulls Python Prereqs",
  },
  {
    id: "dsa-python",
    title: "Practical Logic & DSA",
    subtitle: "Hash lookups, sliding windows, intervals, LRU cache & DAG graphs",
    badge: "Interview Patterns",
  },
];

/**
 * Resolves the ordered list of skills needed for a path.
 * Spec rule: choosing ML or DSA without knowing Python fundamentals automatically pulls
 * unmastered prerequisite Python skills first in topological order.
 */
export function getOrderedSkillsForPath(
  pathId: PathId,
  allSkills: SkillNode[],
  masteryBySkill: Record<string, BktState> = {}
): SkillNode[] {
  const skillMap = new Map(allSkills.map((s) => [s.id, s]));
  const targetSkills = allSkills
    .filter((s) => s.path === pathId)
    .sort((a, b) => a.order - b.order);

  const visited = new Set<string>();
  const result: SkillNode[] = [];

  const visit = (skill: SkillNode, isPrerequisite: boolean) => {
    if (visited.has(skill.id)) return;
    visited.add(skill.id);

    for (const prereqId of skill.prerequisites) {
      const prereq = skillMap.get(prereqId);
      if (!prereq) continue;
      const prereqKnown = masteryBySkill[prereqId]?.status === "known";
      // Include prerequisite if it belongs to the same path OR isn't mastered yet
      if (prereq.path === pathId || !prereqKnown) {
        visit(prereq, true);
      }
    }

    if (!isPrerequisite || skill.path === pathId || masteryBySkill[skill.id]?.status !== "known") {
      result.push(skill);
    }
  };

  for (const s of targetSkills) {
    visit(s, false);
  }

  return result;
}

/**
 * Generates the "Today: at most 3 things (~25 min)" plan:
 * 1) Due spaced-repetition review (FSRS)
 * 2) Next unmastered skill on the learner's path
 * 3) One mixed practice problem from an earlier known/shaky skill
 */
export function buildTodayPlan(params: {
  pathId: PathId;
  allSkills: SkillNode[];
  challenges: PublicChallenge[];
  masteryBySkill: Record<string, BktState>;
  reviewCards: Record<string, SerializedFsrsCard>;
  now?: Date;
}): TodayTaskItem[] {
  const { pathId, allSkills, challenges, masteryBySkill, reviewCards, now = new Date() } = params;
  const skillMap = new Map(allSkills.map((s) => [s.id, s]));
  const ordered = getOrderedSkillsForPath(pathId, allSkills, masteryBySkill);
  const items: TodayTaskItem[] = [];

  // 1. Due FSRS review (~5 min)
  const due = getDueReviews(reviewCards, now);
  if (due.length > 0) {
    const dueSkill = skillMap.get(due[0].skillId);
    if (dueSkill) {
      items.push({
        id: `today-review-${dueSkill.id}`,
        kind: "review",
        title: `Review: ${dueSkill.title}`,
        subtitle:
          due.length > 1
            ? `Due today (${due.length} reviews waiting) — keep recall sharp`
            : "Scheduled right before your forgetting curve drops",
        skillId: dueSkill.id,
        challengeId: dueSkill.linkedChallengeIds[0],
        estimatedMinutes: 5,
      });
    }
  }

  // 2. Next unmastered skill (~12 min)
  const nextSkill = ordered.find((s) => masteryBySkill[s.id]?.status !== "known");
  if (nextSkill) {
    const st = masteryBySkill[nextSkill.id]?.status ?? "not_learned";
    items.push({
      id: `today-lesson-${nextSkill.id}`,
      kind: "lesson",
      title: `Next Skill: ${nextSkill.title}`,
      subtitle:
        st === "shaky"
          ? "Marked Shaky — finish the ladder & pass the unaided check"
          : nextSkill.path !== pathId
            ? `Pulled in automatically as a Python prerequisite for ${pathId}`
            : "9-rung interactive ladder from memory model to solo check",
      skillId: nextSkill.id,
      challengeId: nextSkill.linkedChallengeIds[0],
      estimatedMinutes: 12,
    });
  }

  // 3. One mixed problem from an earlier topic (~8 min)
  const mixedCandidate = ordered
    .filter(
      (s) =>
        s.id !== nextSkill?.id &&
        s.id !== items[0]?.skillId &&
        s.linkedChallengeIds.length > 0
    )
    .reverse()
    .find((s) => {
      const m = masteryBySkill[s.id];
      return m && (m.status === "known" || m.status === "shaky");
    });

  if (mixedCandidate) {
    const chId = mixedCandidate.linkedChallengeIds[0];
    const ch = challenges.find((c) => c.id === chId);
    if (ch) {
      items.push({
        id: `today-mixed-${ch.id}`,
        kind: "mixed_practice",
        title: `Mixed Drill: ${ch.title}`,
        subtitle: "Interleaved recall — choose the right pattern without hints",
        skillId: mixedCandidate.id,
        challengeId: ch.id,
        estimatedMinutes: 8,
      });
    }
  }

  return items.slice(0, 3);
}

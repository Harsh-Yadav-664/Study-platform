import { allTopics } from "@/content/roadmap";
import { getSkill } from "@/content/registry";
import type { PlanTopic } from "./studyPlan";

/** Plan inputs for every roadmap topic. Practice time counts only for skills not yet proven. */
export function toPlanTopics(provenSkills: Set<string>): PlanTopic[] {
  return allTopics().map((t) => ({
    id: t.id,
    tier: t.tier,
    yield: t.yield,
    briefMin: t.briefMin,
    deepMin: t.deepMin,
    checks: t.checks.length,
    practiceMin: t.skill && !provenSkills.has(t.skill) ? (getSkill(t.skill)?.minutes ?? 0) : 0,
  }));
}

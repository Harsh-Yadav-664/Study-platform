import { allTopics, type TopicWithStage } from "@/content/roadmap";
import { getSkill } from "@/content/registry";
import type { PlanTopic } from "./studyPlan";

/** Plan inputs for roadmap topics (every track by default). Practice time counts only for skills not yet proven. */
export function toPlanTopics(provenSkills: Set<string>, topics: TopicWithStage[] = allTopics()): PlanTopic[] {
  return topics.map((t) => ({
    id: t.id,
    tier: t.tier,
    yield: t.yield,
    briefMin: t.briefMin,
    deepMin: t.deepMin,
    checks: t.checks.length,
    practiceMin: t.skill && !provenSkills.has(t.skill) ? (getSkill(t.skill)?.minutes ?? 0) : 0,
  }));
}

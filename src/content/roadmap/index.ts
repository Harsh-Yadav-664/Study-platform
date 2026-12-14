import raw from "./python.json";
import { roadmapSchema, type RoadmapCard, type RoadmapCheck, type RoadmapStage, type RoadmapTopic, type Tier } from "./schema";

export const ROADMAP = roadmapSchema.parse(raw);

export type TopicWithStage = RoadmapTopic & { stage: number; stageTitle: string; order: number };

const ordered: TopicWithStage[] = [];
const byId = new Map<string, TopicWithStage>();
for (const st of ROADMAP.stages) {
  for (const t of st.topics) {
    const tw = { ...t, stage: st.no, stageTitle: st.title, order: ordered.length };
    ordered.push(tw);
    byId.set(t.id, tw);
  }
}

export function allTopics(): TopicWithStage[] {
  return ordered;
}
export function stages(): RoadmapStage[] {
  return ROADMAP.stages;
}
export function getTopic(id: string): TopicWithStage | undefined {
  return byId.get(id);
}

/** Stable ids for checks and interview cards: "<topic>#c<n>" and "<topic>#q<n>". */
export function checkId(topicId: string, i: number): string {
  return `${topicId}#c${i}`;
}
export function cardId(topicId: string, i: number): string {
  return `${topicId}#q${i}`;
}

export function getCheck(id: string): { topic: TopicWithStage; check: RoadmapCheck; index: number } | undefined {
  const m = /^([a-z0-9-]+)#c(\d+)$/.exec(id);
  if (!m) return undefined;
  const topic = byId.get(m[1]);
  const index = Number(m[2]);
  const check = topic?.checks[index];
  return topic && check ? { topic, check, index } : undefined;
}

export function getCard(id: string): { topic: TopicWithStage; card: RoadmapCard; index: number } | undefined {
  const m = /^([a-z0-9-]+)#q(\d+)$/.exec(id);
  if (!m) return undefined;
  const topic = byId.get(m[1]);
  const index = Number(m[2]);
  const card = topic?.interview[index];
  return topic && card ? { topic, card, index } : undefined;
}

/** Which tiers a goal includes. */
export const GOAL_TIERS: Record<"basics" | "interview" | "mastery", Tier[]> = {
  basics: ["core"],
  interview: ["core", "interview"],
  mastery: ["core", "interview", "mastery"],
};

export function roadmapTotals() {
  return {
    stages: ROADMAP.stages.length,
    topics: ordered.length,
    cards: ordered.reduce((n, t) => n + t.interview.length, 0),
    twists: ordered.reduce((n, t) => n + t.interview.reduce((k, c) => k + c.twists.length, 0), 0),
    checks: ordered.reduce((n, t) => n + t.checks.length, 0),
    reviews: ordered.reduce((n, t) => n + t.checks.filter((c) => c.kind === "review").length, 0),
  };
}

import { isTrackId, TRACKS, type TrackId } from "@/content/tracks";
import aiMl from "./ai-ml.json";
import python from "./python.json";
import { roadmapSchema, type Roadmap, type RoadmapCard, type RoadmapCheck, type RoadmapStage, type RoadmapTopic, type Tier } from "./schema";

/**
 * Every built roadmap, one per track. Adding a track's roadmap is one import plus one entry here
 * (the JSON comes from `npm run roadmap:build`). Topic ids are unique across all tracks.
 */
const RAW: unknown[] = [python, aiMl];

export const ROADMAPS: Roadmap[] = RAW.map((r) => roadmapSchema.parse(r));

export type TopicWithStage = RoadmapTopic & {
  track: TrackId;
  stage: number;
  stageTitle: string;
  /** Position inside its own track's roadmap */
  order: number;
};

const byTrack = new Map<TrackId, { roadmap: Roadmap; topics: TopicWithStage[] }>();
const byId = new Map<string, TopicWithStage>();
const everything: TopicWithStage[] = [];
for (const rm of ROADMAPS) {
  if (!isTrackId(rm.track)) throw new Error(`Roadmap for unknown track "${rm.track}". Add it to src/content/tracks.ts.`);
  const list: TopicWithStage[] = [];
  for (const st of rm.stages) {
    for (const t of st.topics) {
      if (byId.has(t.id)) throw new Error(`Topic id "${t.id}" is used by two tracks.`);
      const tw: TopicWithStage = { ...t, track: rm.track, stage: st.no, stageTitle: st.title, order: list.length };
      list.push(tw);
      byId.set(t.id, tw);
    }
  }
  byTrack.set(rm.track, { roadmap: rm, topics: list });
  everything.push(...list);
}

/** Tracks that have a roadmap loaded, in the order of src/content/tracks.ts. */
export function roadmapTracks(): TrackId[] {
  return TRACKS.map((t) => t.id).filter((id) => byTrack.has(id));
}
export function hasRoadmap(track: TrackId): boolean {
  return byTrack.has(track);
}

/** Topics of one track in roadmap order, or of every track when no track is given. */
export function allTopics(track?: TrackId): TopicWithStage[] {
  if (!track) return everything;
  return byTrack.get(track)?.topics ?? [];
}
export function stages(track: TrackId): RoadmapStage[] {
  return byTrack.get(track)?.roadmap.stages ?? [];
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

/** Counts for one track, or for every track together. */
export function roadmapTotals(track?: TrackId) {
  const topics = allTopics(track);
  const stageCount = track ? stages(track).length : ROADMAPS.reduce((n, r) => n + r.stages.length, 0);
  return {
    stages: stageCount,
    topics: topics.length,
    cards: topics.reduce((n, t) => n + t.interview.length, 0),
    twists: topics.reduce((n, t) => n + t.interview.reduce((k, c) => k + c.twists.length, 0), 0),
    checks: topics.reduce((n, t) => n + t.checks.length, 0),
    reviews: topics.reduce((n, t) => n + t.checks.filter((c) => c.kind === "review").length, 0),
    diagrams: topics.reduce((n, t) => n + (t.media ?? []).filter((m) => m.kind === "diagram").length, 0),
    videos: topics.reduce((n, t) => n + (t.media ?? []).filter((m) => m.kind === "video").length, 0),
  };
}

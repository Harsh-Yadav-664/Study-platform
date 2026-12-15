import { z } from "zod";

/**
 * A track's roadmap (Python, AI/ML, ...): every topic from zero to interview level to mastery.
 *
 * Source of truth: content-src/roadmaps/<track>/*.py (Python, so every "predict"
 * answer is executed). `python3 content-src/roadmaps/build.py` writes
 * src/content/roadmap/<track>.json, which this schema validates.
 * Answers live on the server only; the browser gets sanitized checks.
 */

export const TIERS = ["core", "interview", "mastery"] as const;
export type Tier = (typeof TIERS)[number];

export const roadmapCardSchema = z.object({
  q: z.string().min(5),
  a: z.string().min(5),
  twists: z.array(z.string()),
  trap: z.boolean(),
});

export const roadmapCheckSchema = z.object({
  kind: z.enum(["predict", "concept", "review"]),
  prompt: z.string().min(5),
  code: z.string().nullable().optional(),
  options: z.array(z.string()).min(2).max(5),
  answer: z.number().int().min(0),
  why: z.string().min(5),
});

const diagramBoxSchema = z.object({
  id: z.string(),
  label: z.string().max(24),
  sub: z.string().max(26).nullable(),
  col: z.number().int().min(0).max(4),
  row: z.number().int().min(0).max(4),
  tone: z.enum(["plain", "name", "object", "accent", "muted"]),
});

export const roadmapMediaSchema = z.discriminatedUnion("kind", [
  z.object({
    kind: z.literal("diagram"),
    title: z.string(),
    caption: z.string(),
    boxes: z.array(diagramBoxSchema).min(1),
    arrows: z.array(
      z.object({ from: z.string(), to: z.string(), label: z.string().nullable(), dashed: z.boolean() })
    ),
  }),
  z.object({
    kind: z.literal("video"),
    // Embedded with YouTube's own player; start/end (seconds) clip a long talk to the part that matters.
    youtube: z.string().regex(/^[A-Za-z0-9_-]{11}$/),
    title: z.string(),
    by: z.string(),
    why: z.string(),
    start: z.number().int().min(0).nullable(),
    end: z.number().int().min(1).nullable(),
  }),
]);

export const roadmapTopicSchema = z.object({
  id: z.string().regex(/^[a-z0-9]+(-[a-z0-9]+)*$/),
  title: z.string(),
  tier: z.enum(TIERS),
  yield: z.union([z.literal(1), z.literal(2), z.literal(3)]),
  briefMin: z.number().int().min(2).max(20),
  deepMin: z.number().int().min(5).max(90),
  covers: z.array(z.string()).min(3),
  brief: z.string().min(40),
  deep: z.string().min(200),
  interview: z.array(roadmapCardSchema).min(3),
  checks: z.array(roadmapCheckSchema).min(2),
  skill: z.string().nullable(),
  docs: z.string().url().nullable(),
  media: z.array(roadmapMediaSchema),
});

export const roadmapStageSchema = z.object({
  no: z.number().int().min(0),
  id: z.string(),
  title: z.string(),
  goal: z.string(),
  topics: z.array(roadmapTopicSchema).min(1),
});

export const roadmapSchema = z.object({
  version: z.number().int(),
  /** Track id from src/content/tracks.ts */
  track: z.string().regex(/^[a-z0-9-]+$/),
  language: z.literal("python"),
  stages: z.array(roadmapStageSchema).min(1),
});

export type RoadmapCard = z.infer<typeof roadmapCardSchema>;
export type RoadmapMedia = z.infer<typeof roadmapMediaSchema>;
export type DiagramMedia = Extract<RoadmapMedia, { kind: "diagram" }>;
export type VideoMedia = Extract<RoadmapMedia, { kind: "video" }>;
export type RoadmapCheck = z.infer<typeof roadmapCheckSchema>;
export type RoadmapTopic = z.infer<typeof roadmapTopicSchema>;
export type RoadmapStage = z.infer<typeof roadmapStageSchema>;
export type Roadmap = z.infer<typeof roadmapSchema>;

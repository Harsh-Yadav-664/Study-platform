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

/** Question kinds. Every kind but "order" is multiple choice: `answer` is the right option's index. */
export const CHECK_KINDS = ["predict", "concept", "review", "scenario", "fill", "order"] as const;
export type CheckKind = (typeof CHECK_KINDS)[number];

/** The blank in a "fill" check's code. */
export const FILL_BLANK = "____";

/** How many times `needle` occurs in `text` (non-overlapping). */
export function countOccurrences(text: string, needle: string): number {
  return text.split(needle).length - 1;
}

/**
 * One quick-check question.
 * - predict / concept / review / scenario: multiple choice, 2-5 options.
 * - fill: `code` holds "____" exactly once; options are what could go in the blank.
 * - order: `options` are 3-9 code lines IN THE RIGHT ORDER (the site shuffles them); `answer` is always 0.
 * `expect` (fill and order) is what the finished code prints. It stays on the server.
 */
/** Languages a roadmap's snippets are written (and executed at build time) in. */
export const CODE_LANGS = ["python", "cpp", "java"] as const;
export type CodeLang = (typeof CODE_LANGS)[number];

export const roadmapCheckSchema = z
  .object({
    kind: z.enum(CHECK_KINDS),
    /** Only when the check's code is in another language than its track's (e.g. C++ in the DSA track). */
    lang: z.enum(CODE_LANGS).optional(),
    prompt: z.string().min(5),
    code: z.string().nullable().optional(),
    options: z.array(z.string()).min(2).max(9),
    answer: z.number().int().min(0),
    why: z.string().min(5),
    expect: z.string().nullable().optional(),
  })
  .superRefine((c, ctx) => {
    if (c.kind === "order") {
      if (c.options.length < 3) ctx.addIssue({ code: "custom", message: "an order check needs at least 3 lines" });
      if (c.answer !== 0) ctx.addIssue({ code: "custom", message: "an order check's answer is always 0" });
      return;
    }
    if (c.options.length > 5) ctx.addIssue({ code: "custom", message: "a multiple-choice check has at most 5 options" });
    if (c.answer >= c.options.length) ctx.addIssue({ code: "custom", message: "answer index is out of range" });
    if (c.kind === "fill" && countOccurrences(c.code ?? "", FILL_BLANK) !== 1)
      ctx.addIssue({ code: "custom", message: `a fill check's code needs "${FILL_BLANK}" exactly once` });
  });

/** The memorable way in, shown above the notes. */
export const roadmapHookSchema = z.object({
  picture: z.string().min(10),
  remember: z.string().min(3),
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
    // Spoken language of the video; Hindi ones are listed first for Hindi learners.
    lang: z.enum(["en", "hi"]).default("en"),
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
  hook: roadmapHookSchema.nullable().optional(),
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
  /** The language the track's code is in by default. */
  language: z.enum(CODE_LANGS),
  stages: z.array(roadmapStageSchema).min(1),
});

export type RoadmapCard = z.infer<typeof roadmapCardSchema>;
export type RoadmapMedia = z.infer<typeof roadmapMediaSchema>;
export type DiagramMedia = Extract<RoadmapMedia, { kind: "diagram" }>;
export type VideoMedia = Extract<RoadmapMedia, { kind: "video" }>;
export type RoadmapCheck = z.infer<typeof roadmapCheckSchema>;
export type RoadmapHook = z.infer<typeof roadmapHookSchema>;
export type RoadmapTopic = z.infer<typeof roadmapTopicSchema>;
export type RoadmapStage = z.infer<typeof roadmapStageSchema>;
export type Roadmap = z.infer<typeof roadmapSchema>;

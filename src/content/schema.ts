import { z } from "zod";

/**
 * Content schema for LogicForge.
 *
 * Content lives in typed TS files under src/content/skills. It is server-only:
 * answers, hidden tests and reference solutions never reach the browser.
 * The browser receives the sanitized shapes from src/server/content/public.ts.
 */

export const PATH_IDS = [
  "python-foundations",
  "python-intermediate",
  "dsa-python",
  "ml-python",
] as const;
export type PathId = (typeof PATH_IDS)[number];

/** The role an item plays in a skill's ladder. */
export const ITEM_ROLES = [
  "hook", // "guess first": asked before any teaching (pretesting effect)
  "predict", // predict the output
  "order", // put the lines in order (Parsons)
  "fix", // fix the bug
  "ai_review", // review AI-written code: find what's wrong
  "modify", // change working code to do something new (deep route)
  "write", // write it yourself
  "transfer", // same idea, new problem: used after a revealed answer and on the deep route
  "explain", // say it back in your own words
  "check", // solo check: no hints, moves the map
] as const;
export type ItemRole = (typeof ITEM_ROLES)[number];

const hintLadder = z
  .tuple([z.string(), z.string(), z.string(), z.string()])
  .describe("nudge question, concept reminder, pseudocode, partial code");

const itemBase = {
  id: z.string().regex(/^[a-z0-9-]+$/),
  skillId: z.string(),
  role: z.enum(ITEM_ROLES),
  /** 1 easy, 2 medium, 3 interview-level */
  level: z.union([z.literal(1), z.literal(2), z.literal(3)]),
  prompt: z.string().min(8),
  /** Shown after answering. Plain words, 1-3 sentences. */
  explanation: z.string().min(8),
  /** True if this item may be used in the placement check */
  placement: z.boolean().optional(),
  hints: hintLadder.optional(),
  /** Mistake tag recorded when the learner gets this wrong (e.g. "alias-vs-copy") */
  mistakeTag: z.string().optional(),
};

export const mcqItemSchema = z.object({
  ...itemBase,
  kind: z.literal("mcq"),
  code: z.string().optional(),
  options: z.array(z.string()).min(2).max(5),
  answer: z.number().int().min(0),
  /** Optional per-option feedback, same length as options */
  optionFeedback: z.array(z.string()).optional(),
});

export const orderItemSchema = z.object({
  ...itemBase,
  kind: z.literal("order"),
  /** Lines in the CORRECT order, indentation included. */
  lines: z.array(z.string()).min(3).max(10),
});

export const codeTestSchema = z.object({
  name: z.string(),
  /** Python run after the learner's code in the same namespace; must raise AssertionError on failure. */
  code: z.string(),
  hidden: z.boolean(),
});

/** A way to solve the problem, shown after the hints and before the answer, so the learner can still code it. */
export const approachSchema = z.object({
  /** Short name, e.g. "Two pointers" */
  name: z.string().min(3).max(60),
  /** The plan in plain words, 1-3 sentences, no code */
  idea: z.string().min(20).max(400),
  /** Time/space or trade-off, e.g. "O(n) time, O(1) space" */
  cost: z.string().max(80).optional(),
});
export type Approach = z.infer<typeof approachSchema>;

export const codeItemSchema = z.object({
  ...itemBase,
  kind: z.literal("code"),
  starter: z.string(),
  tests: z.array(codeTestSchema).min(1),
  solution: z.string(),
  /** Function or class names the learner must define (checked for friendly errors) */
  entry: z.string().optional(),
  needsNumpy: z.boolean().optional(),
  /** 2-4 solution approaches, best first. Required on write and transfer items. */
  approaches: z.array(approachSchema).min(2).max(4).optional(),
});

export const explainItemSchema = z.object({
  ...itemBase,
  kind: z.literal("explain"),
  /** Groups of acceptable words/phrases (lowercase). The answer must hit `need` groups. */
  rubric: z.array(z.array(z.string()).min(1)).min(1),
  need: z.number().int().min(1),
  sample: z.string(),
});

export const itemSchema = z.discriminatedUnion("kind", [
  mcqItemSchema,
  orderItemSchema,
  codeItemSchema,
  explainItemSchema,
]);
export type Item = z.infer<typeof itemSchema>;
export type McqItem = z.infer<typeof mcqItemSchema>;
export type OrderItem = z.infer<typeof orderItemSchema>;
export type CodeItem = z.infer<typeof codeItemSchema>;
export type ExplainItem = z.infer<typeof explainItemSchema>;

export const traceStepSchema = z.object({
  /** 1-based line number in trace.code */
  line: z.number().int().min(1),
  /** Variable name -> value as Python would show it */
  vars: z.record(z.string(), z.string()),
  /** What has been printed so far (optional) */
  out: z.string().optional(),
  note: z.string(),
});

export const skillSchema = z.object({
  id: z.string().regex(/^[a-z0-9-]+$/),
  path: z.enum(PATH_IDS),
  /** Position inside its path, 1-based */
  order: z.number().int().min(1),
  title: z.string(),
  /** One line, plain words: what you can do after this skill */
  outcome: z.string(),
  prerequisites: z.array(z.string()),
  /** Two short lines: where this shows up in real work and in interviews */
  why: z.string(),
  /** The idea in plain words, markdown, about 120-250 words. No walls of text. */
  idea: z.string(),
  /** Everyday analogy, one or two sentences */
  analogy: z.string(),
  /** A step-through trace shown as a worked example */
  trace: z.object({
    title: z.string(),
    code: z.string(),
    steps: z.array(traceStepSchema).min(2),
  }),
  /** Facts interviewers commonly ask, one line each */
  interview: z.array(z.string()).min(2),
  /** Typical minutes for the full ladder */
  minutes: z.number().int().min(5).max(60),
});
export type Skill = z.infer<typeof skillSchema>;

export interface SkillPack {
  skill: Skill;
  items: Item[];
}

export interface PathDef {
  id: PathId;
  title: string;
  blurb: string;
  /** Paths whose skills must come first if not known */
  requires: PathId[];
  /** Shown as "early" when content is still thin */
  status: "ready" | "early";
}

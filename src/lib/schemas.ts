import { z } from "zod";

export const GradeRequestSchema = z.object({
  challengeId: z.string().min(1).max(120),
  code: z.string().min(1).max(50_000),
  mode: z.enum(["practice", "check", "proving_ground"]).default("practice"),
});

export const SolutionRequestSchema = z.object({
  challengeId: z.string().min(1).max(120),
  mode: z.literal("practice"),
});

export const CoachRequestSchema = z.object({
  provider: z.enum(["built-in", "gemini", "openai", "groq", "ollama"]).optional(),
  apiKey: z.string().max(300).optional(),
  model: z.string().max(120).optional(),
  ollamaUrl: z.string().max(300).optional(),
  challengeTitle: z.string().min(1).max(200),
  challengePrompt: z.string().min(1).max(4000),
  userCode: z.string().max(50_000),
  question: z.string().min(1).max(2000),
  mode: z.enum(["hint", "question", "explain_back", "summary"]).default("question"),
  hintLevel: z.number().int().min(1).max(4).optional(),
  selectedApproach: z.string().max(200).optional(),
  lastError: z.string().max(2000).optional(),
  astWarnings: z.array(z.string().max(500)).max(20).optional(),
  failedTests: z.array(z.string().max(200)).max(20).optional(),
  topMistakeTags: z.array(z.string().max(100)).max(5).optional(),
  localsSnapshot: z.record(z.string(), z.string()).optional(),
});

export const ChallengeTestCaseSchema = z.object({
  id: z.string().min(1),
  name: z.string().min(1),
  description: z.string().min(1),
  isHidden: z.boolean().optional(),
  testCode: z.string().min(1),
  failureHint: z.string().optional(),
});

export const ChallengeSchema = z.object({
  id: z.string().min(1),
  track: z.enum(["python-core", "aiml-eng", "practical-logic"]),
  moduleId: z.string().min(1),
  order: z.number().int().positive(),
  title: z.string().min(1),
  difficulty: z.enum(["Beginner", "Intermediate", "Job-Ready"]),
  estimatedMinutes: z.number().int().positive(),
  tags: z.array(z.string().min(1)).min(1),
  requiresNumpy: z.boolean().optional(),
  prompt: z.string().min(10),
  whyItMatters: z.string().min(10),
  conceptCard: z.object({
    mentalModel: z.string().min(5),
    modernSnippetTitle: z.string().min(3),
    modernSnippet: z.string().min(3),
    commonPitfalls: z.array(z.string()).min(1),
  }),
  approaches: z
    .array(
      z.object({
        id: z.string().min(1),
        title: z.string().min(1),
        complexity: z.string().min(1),
        summary: z.string().min(1),
        isOptimal: z.boolean(),
        feedback: z.string().min(1),
      })
    )
    .min(2),
  starterCode: z.string().min(1),
  astRules: z
    .object({
      checks: z
        .array(
          z.enum([
            "no_mutable_default",
            "no_loops_in_numpy",
            "warn_nested_loops",
            "ban_list_mutation_in_loop",
            "require_generator",
            "require_decorator",
          ])
        )
        .optional(),
      requiredClasses: z.record(z.string(), z.array(z.string())).optional(),
      requiredFunctions: z.array(z.string()).optional(),
    })
    .optional(),
  tests: z.array(ChallengeTestCaseSchema).min(2),
  hints: z.tuple([z.string().min(1), z.string().min(1), z.string().min(1)]),
  referenceSolution: z.string().min(5),
  solutionExplanation: z.string().min(5),
});

export const SkillNodeSchema = z.object({
  id: z.string().min(1),
  slug: z.string().min(1),
  title: z.string().min(1),
  path: z.enum(["python-fundamentals", "python-intermediate", "dsa-python", "ml-python"]),
  order: z.number().int().positive(),
  prerequisites: z.array(z.string()),
  whyItMatters: z.string().min(10),
  explainMarkdown: z.string().min(20),
  memoryDiagram: z.object({
    title: z.string().min(1),
    variables: z
      .array(
        z.object({
          name: z.string().min(1),
          pointsTo: z.string().min(1),
          note: z.string().optional(),
        })
      )
      .min(1),
    caption: z.string().min(5),
  }),
  workedExamples: z
    .array(
      z.object({
        title: z.string().min(1),
        code: z.string().min(5),
        steps: z
          .array(
            z.object({
              line: z.number().int().positive(),
              state: z.string().min(1),
              note: z.string().min(1),
            })
          )
          .min(2),
      })
    )
    .min(1),
  interviewFacts: z.array(z.string().min(5)).min(2),
  linkedChallengeIds: z.array(z.string()),
});

export const RungItemSchema = z.object({
  id: z.string().min(1),
  skillId: z.string().min(1),
  type: z.enum([
    "predict_output",
    "parsons_reorder",
    "fix_bug",
    "fill_blank",
    "concept_mcq",
    "write_code",
    "explain_back",
    "unaided_check",
  ]),
  difficulty: z.enum(["Beginner", "Intermediate", "Job-Ready"]),
  isCheck: z.boolean().optional(),
  prompt: z.string().min(5),
  code: z.string().optional(),
  options: z.array(z.string()).optional(),
  correctOptionIndex: z.number().int().nonnegative().optional(),
  linesToOrder: z.array(z.string()).optional(),
  starterCode: z.string().optional(),
  tests: z.array(ChallengeTestCaseSchema).optional(),
  requiresNumpy: z.boolean().optional(),
  rubricKeywords: z.array(z.string()).optional(),
  sampleAnswer: z.string().optional(),
  hintLadder: z.tuple([z.string(), z.string(), z.string(), z.string()]).optional(),
  explanation: z.string().min(5),
});

export const PlacementQuestionSchema = z.object({
  id: z.string().min(1),
  skillId: z.string().min(1),
  difficultyRank: z.number().int().nonnegative(),
  type: z.enum(["predict_output", "concept_mcq", "fix_bug", "parsons_reorder"]),
  prompt: z.string().min(5),
  code: z.string().optional(),
  options: z.array(z.string()).optional(),
  correctOptionIndex: z.number().int().nonnegative().optional(),
  linesToOrder: z.array(z.string()).optional(),
  starterCode: z.string().optional(),
  tests: z.array(ChallengeTestCaseSchema).optional(),
  explanation: z.string().min(5),
});

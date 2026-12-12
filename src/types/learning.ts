export type TrackId = "python-core" | "aiml-eng" | "practical-logic";

export type Difficulty = "Beginner" | "Intermediate" | "Job-Ready";

export type AstRuleId =
  | "no_mutable_default"
  | "no_loops_in_numpy"
  | "warn_nested_loops"
  | "ban_list_mutation_in_loop"
  | "require_generator"
  | "require_decorator";

export interface AstRules {
  checks?: AstRuleId[];
  requiredClasses?: Record<string, string[]>; // e.g. { Showroom: ["add_car", "place_order"] }
  requiredFunctions?: string[];
}

export interface ApproachOption {
  id: string;
  title: string;
  complexity: string;
  summary: string;
  isOptimal: boolean;
  feedback: string;
}

export interface ChallengeTestCase {
  id: string;
  name: string;
  description: string;
  isHidden?: boolean;
  /** Python code executed after user code in the same namespace. Must raise AssertionError on failure, or succeed cleanly. */
  testCode: string;
  /** Optional friendly failure hint shown if this specific test fails */
  failureHint?: string;
}

export interface Challenge {
  id: string;
  track: TrackId;
  moduleId: string;
  order: number;
  title: string;
  difficulty: Difficulty;
  estimatedMinutes: number;
  tags: string[];
  requiresNumpy?: boolean;
  /** Plain-English problem prompt */
  prompt: string;
  /** Why this matters in real jobs / interviews */
  whyItMatters: string;
  /** Quick 60-second concept refresher ("old vs modern Python") */
  conceptCard: {
    mentalModel: string;
    modernSnippetTitle: string;
    modernSnippet: string;
    commonPitfalls: string[];
  };
  /** Step 1: Think before typing */
  approaches: ApproachOption[];
  starterCode: string;
  astRules?: AstRules;
  tests: ChallengeTestCase[];
  /** 3 progressive Socratic hints */
  hints: [string, string, string];
  referenceSolution: string;
  solutionExplanation: string;
}

/**
 * Sanitized challenge payload safe to send to the browser:
 * omits referenceSolution, solutionExplanation, and hidden test code.
 */
export interface PublicChallenge
  extends Omit<Challenge, "referenceSolution" | "solutionExplanation"> {
  hiddenTestCount: number;
}

export interface LearningModule {
  id: string;
  track: TrackId;
  title: string;
  subtitle: string;
  targetOutcome: string;
  classicVsModern: {
    topic: string;
    oldWay: string;
    modernWay: string;
    whyModernWins: string;
  }[];
}

export interface AstWarning {
  rule: string;
  line: number | null;
  severity: "error" | "warning" | "tip";
  title: string;
  message: string;
}

export interface FriendlyError {
  type: string;
  rawMessage: string;
  line: number | null;
  sourceLine?: string;
  plainEnglish: string;
  suggestion: string;
  localsSnapshot?: Record<string, string>;
}

export interface TestCaseResult {
  id: string;
  name: string;
  description: string;
  isHidden?: boolean;
  passed: boolean;
  actual?: string;
  error?: FriendlyError;
  failureHint?: string;
  durationMs: number;
}

export interface ExecutionResult {
  ok: boolean;
  stdout: string;
  stderr: string;
  syntaxError?: FriendlyError;
  runtimeError?: FriendlyError;
  astWarnings: AstWarning[];
  testResults: TestCaseResult[];
  passedCount: number;
  totalCount: number;
  durationMs: number;
}

export interface WatchdogSignal {
  id: string;
  severity: "praise" | "nudge" | "warning" | "error";
  title: string;
  message: string;
  source: "ast" | "telemetry" | "traceback" | "ai";
  timestamp: number;
}

export interface ChallengeAttempt {
  challengeId: string;
  solved: boolean;
  solvedSolo: boolean; // solved in Proving Ground OR with 0 hints & no solution reveal
  hintsUsed: number;
  revealedSolution: boolean;
  selectedApproachId?: string;
  runsCount: number;
  failedRunsCount: number;
  mistakeTags: string[];
  lastCode: string;
  bestTimeSeconds?: number;
  updatedAt: number;
}

export interface ProvingGroundSession {
  id: string;
  createdAt: number;
  presetName: string;
  challengeIds: string[];
  timeLimitMinutes: number;
  completedAt?: number;
  results: {
    challengeId: string;
    passed: boolean;
    passedTests: number;
    totalTests: number;
    timeSpentSeconds: number;
    pasteFlags: number;
    mistakeTags: string[];
    codeSnapshot: string;
  }[];
}

export interface UserProfile {
  targetRole: "AI/ML Engineer" | "Python Backend Dev" | "Full-Stack + DSA";
  timelineDays: 7 | 14 | 30;
  dailyMinutes: number;
  createdAt: number;
}

export interface AiSettings {
  provider: "built-in" | "gemini" | "openai" | "groq" | "ollama";
  apiKey: string;
  model: string;
  ollamaUrl: string;
}

// --- Pedagogical Skill Map, BKT, FSRS & 9-Rung Ladder Types ---

export type PathId = "python-fundamentals" | "python-intermediate" | "dsa-python" | "ml-python";

export type MasteryStatus = "not_learned" | "shaky" | "known";

export interface SkillNode {
  id: string;
  slug: string;
  title: string;
  path: PathId;
  order: number;
  prerequisites: string[];
  whyItMatters: string;
  explainMarkdown: string;
  memoryDiagram: {
    title: string;
    variables: { name: string; pointsTo: string; note?: string }[];
    caption: string;
  };
  workedExamples: {
    title: string;
    code: string;
    steps: { line: number; state: string; note: string }[];
  }[];
  interviewFacts: string[];
  linkedChallengeIds: string[];
}

export type RungItemType =
  | "predict_output"
  | "parsons_reorder"
  | "fix_bug"
  | "fill_blank"
  | "concept_mcq"
  | "write_code"
  | "explain_back"
  | "unaided_check";

export interface RungItem {
  id: string;
  skillId: string;
  type: RungItemType;
  difficulty: Difficulty;
  isCheck?: boolean;
  prompt: string;
  code?: string;
  /** For predict_output / concept_mcq */
  options?: string[];
  correctOptionIndex?: number;
  /** For parsons_reorder */
  linesToOrder?: string[];
  /** For fix_bug / fill_blank / write_code / unaided_check */
  starterCode?: string;
  tests?: ChallengeTestCase[];
  astRules?: AstRules;
  requiresNumpy?: boolean;
  /** For explain_back */
  rubricKeywords?: string[];
  sampleAnswer?: string;
  /** 4-level hint ladder: nudge, concept, pseudocode, partial code */
  hintLadder?: [string, string, string, string];
  explanation: string;
}

export interface BktState {
  skillId: string;
  pKnown: number;
  pLearn: number;
  pGuess: number;
  pSlip: number;
  status: MasteryStatus;
  observations: number;
  lastErrorKind?: "syntax" | "logic" | "none";
  updatedAt: number;
}

export interface SerializedFsrsCard {
  skillId: string;
  due: string; // ISO date
  stability: number;
  difficulty: number;
  elapsed_days: number;
  scheduled_days: number;
  learning_steps: number;
  reps: number;
  lapses: number;
  state: number;
  last_review?: string;
}

export type SelfRating = "never_seen" | "seen_it" | "comfortable";

export interface PlacementQuestion {
  id: string;
  skillId: string;
  difficultyRank: number;
  type: "predict_output" | "concept_mcq" | "fix_bug" | "parsons_reorder";
  prompt: string;
  code?: string;
  options?: string[];
  correctOptionIndex?: number;
  linesToOrder?: string[];
  starterCode?: string;
  tests?: ChallengeTestCase[];
  explanation: string;
}

export interface PlacementAnswerRecord {
  questionId: string;
  skillId: string;
  correct: boolean;
  skipped: boolean;
  timeMs: number;
  errorKind: "syntax" | "logic" | "none";
}

export interface TodayTaskItem {
  id: string;
  kind: "review" | "lesson" | "mixed_practice";
  title: string;
  subtitle: string;
  skillId: string;
  challengeId?: string;
  estimatedMinutes: number;
}


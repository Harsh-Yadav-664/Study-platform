import {
  boolean,
  index,
  integer,
  jsonb,
  pgTable,
  primaryKey,
  real,
  text,
  timestamp,
} from "drizzle-orm/pg-core";

// --- Better Auth Core Tables ---

export const user = pgTable("user", {
  id: text("id").primaryKey(),
  name: text("name").notNull(),
  email: text("email").notNull().unique(),
  emailVerified: boolean("email_verified").notNull().default(false),
  image: text("image"),
  // Better Auth anonymous plugin: guests can learn without an account, then link one later
  isAnonymous: boolean("is_anonymous").default(false),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

export const session = pgTable("session", {
  id: text("id").primaryKey(),
  expiresAt: timestamp("expires_at").notNull(),
  token: text("token").notNull().unique(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
  ipAddress: text("ip_address"),
  userAgent: text("user_agent"),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
});

export const account = pgTable("account", {
  id: text("id").primaryKey(),
  accountId: text("account_id").notNull(),
  providerId: text("provider_id").notNull(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  accessToken: text("access_token"),
  refreshToken: text("refresh_token"),
  idToken: text("id_token"),
  accessTokenExpiresAt: timestamp("access_token_expires_at"),
  refreshTokenExpiresAt: timestamp("refresh_token_expires_at"),
  scope: text("scope"),
  password: text("password"),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

export const verification = pgTable("verification", {
  id: text("id").primaryKey(),
  identifier: text("identifier").notNull(),
  value: text("value").notNull(),
  expiresAt: timestamp("expires_at").notNull(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

// --- LogicForge Content & Learner Tables (docs/SPEC.md) ---

export const skills = pgTable("skills", {
  id: text("id").primaryKey(),
  slug: text("slug").notNull().unique(),
  title: text("title").notNull(),
  track: text("track").notNull(),
  interviewFacts: jsonb("interview_facts").$type<string[]>().notNull().default([]),
});

export const skillEdges = pgTable(
  "skill_edges",
  {
    fromSkillId: text("from_skill_id")
      .notNull()
      .references(() => skills.id, { onDelete: "cascade" }),
    toSkillId: text("to_skill_id")
      .notNull()
      .references(() => skills.id, { onDelete: "cascade" }),
  },
  (t) => [primaryKey({ columns: [t.fromSkillId, t.toSkillId] })]
);

export const paths = pgTable("paths", {
  id: text("id").primaryKey(),
  slug: text("slug").notNull().unique(),
  title: text("title").notNull(),
});

export const pathSkills = pgTable(
  "path_skills",
  {
    pathId: text("path_id")
      .notNull()
      .references(() => paths.id, { onDelete: "cascade" }),
    skillId: text("skill_id")
      .notNull()
      .references(() => skills.id, { onDelete: "cascade" }),
    position: integer("position").notNull(),
  },
  (t) => [primaryKey({ columns: [t.pathId, t.skillId] })]
);

export const items = pgTable("items", {
  id: text("id").primaryKey(),
  skillId: text("skill_id")
    .notNull()
    .references(() => skills.id, { onDelete: "cascade" }),
  type: text("type").notNull(),
  difficulty: text("difficulty").notNull(),
  content: jsonb("content").$type<Record<string, unknown>>().notNull(),
  isCheck: boolean("is_check").notNull().default(false),
  version: integer("version").notNull().default(1),
});

export const tests = pgTable("tests", {
  id: text("id").primaryKey(),
  itemId: text("item_id")
    .notNull()
    .references(() => items.id, { onDelete: "cascade" }),
  input: text("input").notNull(),
  expected: text("expected").notNull(),
  hidden: boolean("hidden").notNull().default(false),
});

// Content (skills, items, tests) is versioned in src/content and validated in CI.
// Learner tables reference content ids as plain text, so content can ship without a seed step.
export const enrollments = pgTable("enrollments", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .unique()
    .references(() => user.id, { onDelete: "cascade" }),
  pathId: text("path_id").notNull(),
  targetRole: text("target_role").notNull().default("AI/ML Engineer"),
  timelineDays: integer("timeline_days").notNull().default(14),
  dailyMinutes: integer("daily_minutes").notNull().default(45),
  startedAt: timestamp("started_at").notNull().defaultNow(),
  targetDate: timestamp("target_date"),
});

/** Small per-learner choices that aren't tied to a skill path, e.g. the subject they're focused on. */
export const learnerPrefs = pgTable("learner_prefs", {
  userId: text("user_id")
    .primaryKey()
    .references(() => user.id, { onDelete: "cascade" }),
  focusTrack: text("focus_track"),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

export const attempts = pgTable("attempts", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  itemId: text("item_id").notNull(),
  mode: text("mode").notNull(),
  code: text("code").notNull().default(""),
  passed: boolean("passed").notNull().default(false),
  timeMs: integer("time_ms").notNull().default(0),
  hintsUsed: integer("hints_used").notNull().default(0),
  solutionSeen: boolean("solution_seen").notNull().default(false),
  errorTags: jsonb("error_tags").$type<string[]>().notNull().default([]),
  /** Quick checks: how sure the learner said they were (1 guessing, 2 fairly sure, 3 sure), if they said. */
  confidence: integer("confidence"),
  createdAt: timestamp("created_at").notNull().defaultNow(),
});

export const mastery = pgTable(
  "mastery",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
      skillId: text("skill_id").notNull(),
    pKnown: real("p_known").notNull().default(0.25),
    pLearn: real("p_learn").notNull().default(0.24),
    pGuess: real("p_guess").notNull().default(0.15),
    pSlip: real("p_slip").notNull().default(0.1),
    status: text("status").notNull().default("not_learned"),
    observations: integer("observations").notNull().default(0),
    lastErrorKind: text("last_error_kind"),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [primaryKey({ columns: [t.userId, t.skillId] })]
);

export const reviews = pgTable(
  "reviews",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
      skillId: text("skill_id").notNull(),
    due: timestamp("due").notNull(),
    stability: real("stability").notNull().default(0),
    difficulty: real("difficulty").notNull().default(0),
    elapsedDays: integer("elapsed_days").notNull().default(0),
    scheduledDays: integer("scheduled_days").notNull().default(0),
    learningSteps: integer("learning_steps").notNull().default(0),
    reps: integer("reps").notNull().default(0),
    lapses: integer("lapses").notNull().default(0),
    state: integer("state").notNull().default(0),
    lastReview: timestamp("last_review"),
  },
  (t) => [primaryKey({ columns: [t.userId, t.skillId] })]
);

export const mistakes = pgTable(
  "mistakes",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    tag: text("tag").notNull(),
    count: integer("count").notNull().default(1),
    lastSeen: timestamp("last_seen").notNull().defaultNow(),
    exampleAttemptId: text("example_attempt_id"),
  },
  (t) => [primaryKey({ columns: [t.userId, t.tag] })]
);

export const coachMessages = pgTable("coach_messages", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  attemptId: text("attempt_id"),
  role: text("role").notNull(),
  content: text("content").notNull(),
  model: text("model").notNull(),
  tokensIn: integer("tokens_in").notNull().default(0),
  tokensOut: integer("tokens_out").notNull().default(0),
  costUsd: real("cost_usd").notNull().default(0),
  createdAt: timestamp("created_at").notNull().defaultNow(),
});

/** One adaptive placement check. State holds the per-skill BKT estimates and question cursor. */
export const placementRuns = pgTable("placement_runs", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  pathId: text("path_id").notNull(),
  state: jsonb("state").$type<Record<string, unknown>>().notNull(),
  done: boolean("done").notNull().default(false),
  createdAt: timestamp("created_at").notNull().defaultNow(),
  finishedAt: timestamp("finished_at"),
});

/** Hint and solution reveals, recorded on the server so "solved alone" can't be faked. */
export const itemEvents = pgTable("item_events", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  itemId: text("item_id").notNull(),
  kind: text("kind").notNull(), // "hint" | "solution"
  level: integer("level").notNull().default(0),
  createdAt: timestamp("created_at").notNull().defaultNow(),
});

/** Timed, no-help mock interview. */
export const interviewSessions = pgTable("interview_sessions", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  pathId: text("path_id").notNull(),
  itemIds: jsonb("item_ids").$type<string[]>().notNull(),
  startedAt: timestamp("started_at").notNull().defaultNow(),
  endsAt: timestamp("ends_at").notNull(),
  finishedAt: timestamp("finished_at"),
  report: jsonb("report").$type<Record<string, unknown>>(),
});

/** Time-boxed study plan over the roadmap: goal, how long, how much a day, and whose map it follows. */
/**
 * Time-boxed study plans. One per (user, planKey): planKey is a track id ("python", "ai-ml")
 * or "jd" for a plan built from a pasted job description, which also stores its topic ids.
 */
export const studyPlans = pgTable(
  "study_plans",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    planKey: text("plan_key").notNull().default("python"),
    /** Shown name for the plan, e.g. "Job: ML engineer". Null for track plans. */
    label: text("label"),
    /** Topic ids for a "jd" plan. Null for a track plan (the goal's tiers pick the topics). */
    topicIds: jsonb("topic_ids").$type<string[]>(),
    goal: text("goal").notNull().default("interview"), // basics | interview | mastery
    source: text("source").notNull().default("mine"), // mine (skips what you know) | everyone (full roadmap)
    days: integer("days").notNull().default(30),
    minutesPerDay: integer("minutes_per_day").notNull().default(60),
    startedAt: timestamp("started_at").notNull().defaultNow(),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [primaryKey({ columns: [t.userId, t.planKey] })]
);

/** Per-topic progress on the roadmap. Quick-check answers are attempts rows (mode "topic"). */
export const topicProgress = pgTable(
  "topic_progress",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    topicId: text("topic_id").notNull(),
    briefRead: boolean("brief_read").notNull().default(false),
    deepRead: boolean("deep_read").notNull().default(false),
    checksRight: integer("checks_right").notNull().default(0),
    checksTotal: integer("checks_total").notNull().default(0),
    completedAt: timestamp("completed_at"),
    reviewCount: integer("review_count").notNull().default(0),
    lastReviewAt: timestamp("last_review_at"),
    /** Signs the topic hasn't settled since its last good recall (needed re-explaining, missed points, sure-but-wrong). */
    shaky: integer("shaky").notNull().default(0),
    updatedAt: timestamp("updated_at").notNull().defaultNow(),
  },
  (t) => [primaryKey({ columns: [t.userId, t.topicId] })]
);

/** Spaced-repetition state for each interview question card (ts-fsrs). */
export const cardReviews = pgTable(
  "card_reviews",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    cardId: text("card_id").notNull(),
    due: timestamp("due").notNull(),
    stability: real("stability").notNull().default(0),
    difficulty: real("difficulty").notNull().default(0),
    elapsedDays: integer("elapsed_days").notNull().default(0),
    scheduledDays: integer("scheduled_days").notNull().default(0),
    learningSteps: integer("learning_steps").notNull().default(0),
    reps: integer("reps").notNull().default(0),
    lapses: integer("lapses").notNull().default(0),
    state: integer("state").notNull().default(0),
    lastReview: timestamp("last_review"),
  },
  (t) => [primaryKey({ columns: [t.userId, t.cardId] })]
);

/** Daily streak. Days are calendar days in India time (YYYY-MM-DD). */
export const streaks = pgTable("streaks", {
  userId: text("user_id")
    .primaryKey()
    .references(() => user.id, { onDelete: "cascade" }),
  current: integer("current").notNull().default(0),
  best: integer("best").notNull().default(0),
  lastDay: text("last_day"),
  freezes: integer("freezes").notNull().default(0),
  freezesUsed: integer("freezes_used").notNull().default(0),
  updatedAt: timestamp("updated_at").notNull().defaultNow(),
});

/** One daily challenge per learner per day: the drawn check ids and whether it counted for the streak. */
export const dailyChallenges = pgTable(
  "daily_challenges",
  {
    userId: text("user_id")
      .notNull()
      .references(() => user.id, { onDelete: "cascade" }),
    day: text("day").notNull(),
    checkIds: jsonb("check_ids").$type<string[]>().notNull(),
    done: boolean("done").notNull().default(false),
    /** False when an answer was revealed before answering: done, but not counted */
    counted: boolean("counted").notNull().default(false),
    right: integer("right").notNull().default(0),
    completedAt: timestamp("completed_at"),
  },
  (t) => [primaryKey({ columns: [t.userId, t.day] })]
);

/** Timed tests: online-assessment mocks ("oa-campus", "oa-product") and certificate exams ("cert"). */
export const exams = pgTable("exams", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  kind: text("kind").notNull(),
  track: text("track").notNull(),
  /** Sections with their question ids, timers and the learner's graded answers */
  state: jsonb("state").$type<Record<string, unknown>>().notNull(),
  startedAt: timestamp("started_at").notNull().defaultNow(),
  endsAt: timestamp("ends_at").notNull(),
  finishedAt: timestamp("finished_at"),
  scorePct: real("score_pct"),
  passed: boolean("passed"),
  report: jsonb("report").$type<Record<string, unknown>>(),
});

/** Issued LogicForge certificates. The id is public (the verify link); nothing else personal is shown. */
export const certificates = pgTable("certificates", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  examId: text("exam_id").notNull(),
  track: text("track").notNull(),
  name: text("name").notNull(),
  band: text("band").notNull(),
  scorePct: real("score_pct").notNull(),
  issuedAt: timestamp("issued_at").notNull().defaultNow(),
});

/** Every Run-all-tests on a problem-bank problem: the verdict and the code as sent. */
export const problemSubmissions = pgTable("problem_submissions", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  problemId: text("problem_id").notNull(),
  lang: text("lang").notNull(),
  verdict: text("verdict").notNull(),
  passed: integer("passed").notNull(),
  total: integer("total").notNull(),
  ms: integer("ms").notNull().default(0),
  /** Hints opened or the solution shown before this run: an accepted run then isn't "solved alone". */
  helped: boolean("helped").notNull().default(false),
  code: text("code").notNull(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
}, (t) => [index("problem_submissions_user_idx").on(t.userId, t.problemId)]);

/**
 * "Explain it another way" on a topic: which way was tried and whether it clicked.
 * This is how LogicForge learns which explanations work for each learner (no "learning style" quiz).
 */
export const explainEvents = pgTable("explain_events", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  topicId: text("topic_id").notNull(),
  /** simpler | picture | steps | real | mixup | basics */
  style: text("style").notNull(),
  /** Index into the topic's covers list, when the learner picked the point they were stuck on */
  point: integer("point"),
  /** "llm" or "built-in" */
  source: text("source").notNull(),
  /** null until the learner says; then true (clicked) or false (still not) */
  clicked: boolean("clicked"),
  createdAt: timestamp("created_at").notNull().defaultNow(),
}, (t) => [index("explain_events_user_idx").on(t.userId, t.topicId)]);

/** "Teach it back": how many of the topic's points the learner's own explanation covered. The text isn't kept. */
export const teachbacks = pgTable("teachbacks", {
  id: text("id").primaryKey(),
  userId: text("user_id")
    .notNull()
    .references(() => user.id, { onDelete: "cascade" }),
  topicId: text("topic_id").notNull(),
  covered: integer("covered").notNull(),
  total: integer("total").notNull(),
  /** "llm" (marked by the AI) or "self" (the learner ticked the points) */
  source: text("source").notNull(),
  createdAt: timestamp("created_at").notNull().defaultNow(),
}, (t) => [index("teachbacks_user_idx").on(t.userId, t.topicId)]);

export const schema = {
  user,
  session,
  account,
  verification,
  skills,
  skillEdges,
  paths,
  pathSkills,
  items,
  tests,
  enrollments,
  attempts,
  mastery,
  reviews,
  mistakes,
  coachMessages,
  placementRuns,
  itemEvents,
  interviewSessions,
  studyPlans,
  topicProgress,
  cardReviews,
  streaks,
  dailyChallenges,
  exams,
  certificates,
  problemSubmissions,
  explainEvents,
  teachbacks,
};

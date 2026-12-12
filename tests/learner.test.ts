import { describe, expect, it } from "vitest";
import { classifyMastery, createInitialBktState, updateBktState } from "@/server/learner/bkt";
import { getDueReviews, gradeFromOutcome, scheduleReviewCard } from "@/server/learner/reviews";
import {
  buildPlacementDiagnosis,
  createPlacementSession,
  selectNextPlacementQuestion,
  submitPlacementAnswer,
} from "@/server/learner/placement";
import { PlacementQuestion, SkillNode } from "@/types/learning";
import { Rating } from "ts-fsrs";

const MOCK_SKILLS: SkillNode[] = [
  {
    id: "s-vars",
    slug: "vars",
    title: "Variables & Types",
    path: "python-fundamentals",
    order: 1,
    prerequisites: [],
    whyItMatters: "",
    explainMarkdown: "",
    memoryDiagram: { title: "", variables: [], caption: "" },
    workedExamples: [],
    interviewFacts: [],
    linkedChallengeIds: [],
  },
  {
    id: "s-dicts",
    slug: "dicts",
    title: "Dictionaries & Lookup",
    path: "python-fundamentals",
    order: 2,
    prerequisites: ["s-vars"],
    whyItMatters: "",
    explainMarkdown: "",
    memoryDiagram: { title: "", variables: [], caption: "" },
    workedExamples: [],
    interviewFacts: [],
    linkedChallengeIds: [],
  },
  {
    id: "s-oop",
    slug: "oop",
    title: "Classes & OOP",
    path: "python-intermediate",
    order: 3,
    prerequisites: ["s-dicts"],
    whyItMatters: "",
    explainMarkdown: "",
    memoryDiagram: { title: "", variables: [], caption: "" },
    workedExamples: [],
    interviewFacts: [],
    linkedChallengeIds: [],
  },
];

const MOCK_QUESTIONS: PlacementQuestion[] = [
  {
    id: "q1",
    skillId: "s-vars",
    difficultyRank: 0,
    type: "concept_mcq",
    prompt: "What does `is` compare?",
    options: ["Identity", "Equality"],
    correctOptionIndex: 0,
    explanation: "",
  },
  {
    id: "q2",
    skillId: "s-dicts",
    difficultyRank: 1,
    type: "predict_output",
    prompt: "Dict lookup",
    options: ["A", "B"],
    correctOptionIndex: 0,
    explanation: "",
  },
  {
    id: "q3",
    skillId: "s-oop",
    difficultyRank: 2,
    type: "concept_mcq",
    prompt: "Self param",
    options: ["Instance", "Class"],
    correctOptionIndex: 0,
    explanation: "",
  },
];

describe("Bayesian Knowledge Tracing (BKT)", () => {
  it("labels mastery thresholds at 0.40 and 0.95", () => {
    expect(classifyMastery(0.39)).toBe("not_learned");
    expect(classifyMastery(0.4)).toBe("shaky");
    expect(classifyMastery(0.94)).toBe("shaky");
    expect(classifyMastery(0.95)).toBe("known");
  });

  it("treats skips and hints as non-independent evidence that does not raise pKnown above failing", () => {
    const init = createInitialBktState("s-dicts", "seen_it");
    const afterSkip = updateBktState(init, {
      correct: false,
      skipped: true,
      mode: "placement",
    });
    const afterHintCorrect = updateBktState(init, {
      correct: true,
      hintsUsed: 1,
      mode: "placement",
    });
    expect(afterSkip.pKnown).toBeLessThan(init.pKnown);
    expect(afterHintCorrect.pKnown).toBeLessThan(init.pKnown);
  });

  it("raises pKnown to known after consecutive clean unaided checks", () => {
    let state = createInitialBktState("s-dicts");
    for (let i = 0; i < 4; i++) {
      state = updateBktState(state, { correct: true, mode: "check" });
    }
    expect(state.pKnown).toBeGreaterThanOrEqual(0.95);
    expect(state.status).toBe("known");
  });
});

describe("FSRS Spaced Repetition", () => {
  it("schedules future review on Good/Easy and detects due cards", () => {
    const now = new Date("2026-12-12T10:00:00Z");
    const card = scheduleReviewCard(undefined, "s-dicts", Rating.Good, now);
    expect(new Date(card.due).getTime()).toBeGreaterThan(now.getTime());

    const future = new Date("2027-01-01T10:00:00Z");
    const dueNow = getDueReviews({ "s-dicts": card }, now);
    const dueLater = getDueReviews({ "s-dicts": card }, future);
    expect(dueNow).toHaveLength(0);
    expect(dueLater).toHaveLength(1);
    expect(gradeFromOutcome({ passed: false, hintsUsed: 0, timeSeconds: 20 })).toBe(Rating.Again);
  });
});

describe("Adaptive Placement Engine", () => {
  it("adapts binary-search cursor and produces a plain-English gap diagnosis", () => {
    let session = createPlacementSession({
      pathId: "python-fundamentals",
      orderedSkills: MOCK_SKILLS,
      questionsPool: MOCK_QUESTIONS,
      maxQuestions: 10,
    });

    const first = selectNextPlacementQuestion(session);
    expect(first?.skillId).toBe("s-dicts"); // middle skill first!

    // Fail/skip dicts -> moves easier (vars)
    session = submitPlacementAnswer(session, {
      questionId: first!.id,
      skillId: first!.skillId,
      correct: false,
      skipped: true,
      timeMs: 4000,
      errorKind: "none",
    });

    const second = selectNextPlacementQuestion(session);
    expect(second?.skillId).toBe("s-vars");

    const diag = buildPlacementDiagnosis(
      MOCK_SKILLS,
      session.masteryBySkill,
      session.answered
    );
    expect(diag.recommendedStartSkill?.id).toBe("s-vars");
    expect(diag.summaryLines[1]).toContain("Variables & Types");
  });
});

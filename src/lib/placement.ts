import { createInitialBktState, updateBktState } from "@/lib/bkt";
import {
  BktState,
  PathId,
  PlacementAnswerRecord,
  PlacementQuestion,
  SelfRating,
  SkillNode,
} from "@/types/learning";

export interface PlacementSessionState {
  pathId: PathId;
  orderedSkills: SkillNode[];
  questionsPool: PlacementQuestion[];
  answered: PlacementAnswerRecord[];
  masteryBySkill: Record<string, BktState>;
  askedQuestionIds: string[];
  currentRankCursor: number;
  minRank: number;
  maxRank: number;
  maxQuestions: number;
  done: boolean;
}

/**
 * Initializes an adaptive binary-search placement session over the ordered skills for a path.
 * Self-ratings establish priors, while real question responses override them via BKT.
 */
export function createPlacementSession(params: {
  pathId: PathId;
  orderedSkills: SkillNode[];
  questionsPool: PlacementQuestion[];
  selfRatings?: Record<string, SelfRating>;
  maxQuestions?: number;
}): PlacementSessionState {
  const maxRank = Math.max(0, params.orderedSkills.length - 1);
  const masteryBySkill: Record<string, BktState> = {};

  for (const skill of params.orderedSkills) {
    const rating = params.selfRatings?.[skill.id];
    masteryBySkill[skill.id] = createInitialBktState(skill.id, rating);
  }

  // Start near the middle of the path (binary search entry)
  const midCursor = Math.floor(maxRank / 2);

  return {
    pathId: params.pathId,
    orderedSkills: params.orderedSkills,
    questionsPool: params.questionsPool,
    answered: [],
    masteryBySkill,
    askedQuestionIds: [],
    currentRankCursor: midCursor,
    minRank: 0,
    maxRank,
    maxQuestions: Math.min(20, params.maxQuestions ?? 12),
    done: params.questionsPool.length === 0 || params.orderedSkills.length === 0,
  };
}

export function selectNextPlacementQuestion(
  session: PlacementSessionState
): PlacementQuestion | null {
  if (session.done) return null;
  if (session.answered.length >= session.maxQuestions) return null;

  const askedSet = new Set(session.askedQuestionIds);
  const available = session.questionsPool.filter((q) => !askedSet.has(q.id));
  if (available.length === 0) return null;

  // Prefer questions on skills not yet observed, nearest to currentRankCursor
  const sorted = [...available].sort((a, b) => {
    const aObs = session.masteryBySkill[a.skillId]?.observations ?? 0;
    const bObs = session.masteryBySkill[b.skillId]?.observations ?? 0;
    if ((aObs === 0) !== (bObs === 0)) return aObs === 0 ? -1 : 1;
    const distA = Math.abs(a.difficultyRank - session.currentRankCursor);
    const distB = Math.abs(b.difficultyRank - session.currentRankCursor);
    if (distA !== distB) return distA - distB;
    return a.difficultyRank - b.difficultyRank;
  });

  return sorted[0] ?? null;
}

export function submitPlacementAnswer(
  session: PlacementSessionState,
  answer: PlacementAnswerRecord
): PlacementSessionState {
  const question = session.questionsPool.find((q) => q.id === answer.questionId);
  const prevSkillState =
    session.masteryBySkill[answer.skillId] ?? createInitialBktState(answer.skillId);

  const effectiveCorrect = answer.correct && !answer.skipped;

  // In placement mode, if someone gets a question right cleanly (no skip), boost more strongly
  // so 1-2 correct checks distinguish familiarity vs total novice, while skips push down cleanly.
  let nextSkillState = updateBktState(prevSkillState, {
    correct: answer.correct,
    skipped: answer.skipped,
    mode: "placement",
    errorKind: answer.errorKind,
  });

  // Update binary search bounds based on performance at this rank
  const qRank = question?.difficultyRank ?? session.currentRankCursor;
  let nextMin = session.minRank;
  let nextMax = session.maxRank;
  let nextCursor = session.currentRankCursor;

  if (effectiveCorrect) {
    nextMin = Math.min(session.maxRank, Math.max(nextMin, qRank + 1));
    nextCursor = Math.floor((nextMin + nextMax) / 2);
    // If answered comfortably right, propagate mild positive confidence to prerequisite skills
    if (nextSkillState.pKnown < 0.75) {
      nextSkillState = updateBktState(nextSkillState, {
        correct: true,
        mode: "check",
        errorKind: "none",
      });
    }
  } else {
    nextMax = Math.max(0, Math.min(nextMax, qRank - 1));
    nextCursor = Math.floor((nextMin + nextMax) / 2);
  }

  const nextMastery = {
    ...session.masteryBySkill,
    [answer.skillId]: nextSkillState,
  };

  // Also infer downstream skills are likely not_learned if learner fails/skips an earlier prerequisite
  if (!effectiveCorrect) {
    for (const skill of session.orderedSkills) {
      if (skill.order > (session.orderedSkills.find((s) => s.id === answer.skillId)?.order ?? 0)) {
        const cur = nextMastery[skill.id];
        if (cur && cur.observations === 0 && cur.pKnown > 0.35) {
          nextMastery[skill.id] = {
            ...cur,
            pKnown: 0.25,
            status: "not_learned",
          };
        }
      }
    }
  }

  const nextAnswered = [...session.answered, answer];
  const nextAsked = [...session.askedQuestionIds, answer.questionId];

  const remainingQuestions = session.questionsPool.filter((q) => !nextAsked.includes(q.id));
  const unobservedSkills = session.orderedSkills.filter(
    (s) =>
      nextMastery[s.id]?.observations === 0 &&
      remainingQuestions.some((q) => q.skillId === s.id)
  );

  const reachedCap = nextAnswered.length >= session.maxQuestions;
  const binaryConverged =
    nextAnswered.length >= Math.min(6, session.orderedSkills.length) &&
    (nextMin > nextMax || unobservedSkills.length === 0);
  const done = remainingQuestions.length === 0 || reachedCap || binaryConverged;

  return {
    ...session,
    answered: nextAnswered,
    askedQuestionIds: nextAsked,
    masteryBySkill: nextMastery,
    minRank: nextMin,
    maxRank: nextMax,
    currentRankCursor: nextCursor,
    done,
  };
}

export function buildPlacementDiagnosis(
  orderedSkills: SkillNode[],
  masteryBySkill: Record<string, BktState>,
  answered: PlacementAnswerRecord[]
): {
  summaryLines: [string, string];
  recommendedStartSkill: SkillNode | undefined;
  syntaxMistakes: number;
  logicMistakes: number;
} {
  const known = orderedSkills.filter((s) => masteryBySkill[s.id]?.status === "known");
  const shaky = orderedSkills.filter((s) => masteryBySkill[s.id]?.status === "shaky");
  const notLearned = orderedSkills.filter(
    (s) => (masteryBySkill[s.id]?.status ?? "not_learned") === "not_learned"
  );

  const firstGap = orderedSkills.find(
    (s) => masteryBySkill[s.id]?.status !== "known"
  );

  const knownStr =
    known.length > 0
      ? `You're solid on ${known.slice(0, 3).map((s) => s.title).join(", ")}${known.length > 3 ? ` (+${known.length - 3} more)` : ""}`
      : "You're starting from a clean slate";

  const gapList = [...shaky, ...notLearned].slice(0, 3).map((s) => s.title);
  const line1 =
    gapList.length > 0
      ? `${knownStr}, but need work on ${gapList.join(", ")}.`
      : `${knownStr} across every tested topic!`;

  const syntaxMistakes = answered.filter((a) => !a.correct && !a.skipped && a.errorKind === "syntax").length;
  const logicMistakes = answered.filter((a) => !a.correct && !a.skipped && a.errorKind === "logic").length;

  const line2 = firstGap
    ? `Start at "${firstGap.title}"${
        syntaxMistakes > logicMistakes
          ? " — most misses were syntax recall rather than logic."
          : logicMistakes > 0
            ? " — focus on worked examples and Predict-the-Output rungs first."
            : "."
      }`
    : "Jump straight into the Proving Ground timed benchmark!";

  return {
    summaryLines: [line1, line2],
    recommendedStartSkill: firstGap ?? orderedSkills[0],
    syntaxMistakes,
    logicMistakes,
  };
}

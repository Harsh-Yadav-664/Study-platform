import { BktState, MasteryStatus, SelfRating } from "@/types/learning";

export const BKT_DEFAULTS = {
  pInit: 0.25,
  pLearn: 0.24,
  pGuess: 0.15,
  pSlip: 0.1,
} as const;

export const MASTERY_THRESHOLDS = {
  shakyMin: 0.4,
  knownMin: 0.95,
} as const;

/**
 * Classifies BKT probability into skill map labels:
 * < 0.40 => not_learned, 0.40..0.94 => shaky, >= 0.95 => known.
 */
export function classifyMastery(pKnown: number): MasteryStatus {
  if (pKnown >= MASTERY_THRESHOLDS.knownMin) return "known";
  if (pKnown >= MASTERY_THRESHOLDS.shakyMin) return "shaky";
  return "not_learned";
}

export function createInitialBktState(
  skillId: string,
  selfRating?: SelfRating,
  now = Date.now()
): BktState {
  let pKnown: number = BKT_DEFAULTS.pInit;
  if (selfRating === "never_seen") pKnown = 0.15;
  else if (selfRating === "seen_it") pKnown = 0.45;
  else if (selfRating === "comfortable") pKnown = 0.72;

  return {
    skillId,
    pKnown,
    pLearn: BKT_DEFAULTS.pLearn,
    pGuess: BKT_DEFAULTS.pGuess,
    pSlip: BKT_DEFAULTS.pSlip,
    status: classifyMastery(pKnown),
    observations: 0,
    updatedAt: now,
  };
}

export interface BktObservation {
  correct: boolean;
  skipped?: boolean;
  hintsUsed?: number;
  solutionSeen?: boolean;
  /** In placement mode, we measure current mastery without assuming teaching occurred */
  mode: "placement" | "practice" | "check" | "review";
  errorKind?: "syntax" | "logic" | "none";
  now?: number;
}

/**
 * Bayesian Knowledge Tracing update.
 * Spec rule: A skip or any hint/solution reveal counts as not knowing independently.
 */
export function updateBktState(state: BktState, obs: BktObservation): BktState {
  const effectiveCorrect =
    obs.correct &&
    !obs.skipped &&
    (obs.hintsUsed ?? 0) === 0 &&
    !obs.solutionSeen;

  const pL = Math.min(0.999, Math.max(0.001, state.pKnown));
  const { pSlip, pGuess, pLearn } = state;

  let posterior: number;
  if (effectiveCorrect) {
    const num = pL * (1 - pSlip);
    const den = num + (1 - pL) * pGuess;
    posterior = den > 0 ? num / den : pL;
  } else {
    const num = pL * pSlip;
    const den = num + (1 - pL) * (1 - pGuess);
    posterior = den > 0 ? num / den : pL;
  }

  // Only apply learning transition when teaching/practicing, or on correct check/review
  const applyTransition =
    obs.mode === "practice" || (obs.mode !== "placement" && effectiveCorrect);
  const nextPKnownRaw = applyTransition
    ? posterior + (1 - posterior) * pLearn
    : posterior;

  // Keep probability within safe numerical bounds
  const nextPKnown = Number(
    Math.min(0.995, Math.max(0.02, nextPKnownRaw)).toFixed(4)
  );

  return {
    ...state,
    pKnown: nextPKnown,
    status: classifyMastery(nextPKnown),
    observations: state.observations + 1,
    lastErrorKind: effectiveCorrect ? "none" : (obs.errorKind ?? state.lastErrorKind),
    updatedAt: obs.now ?? Date.now(),
  };
}

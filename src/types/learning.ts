export type MasteryStatus = "not_learned" | "shaky" | "known";

export type SelfRating = "never_seen" | "seen_it" | "comfortable";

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

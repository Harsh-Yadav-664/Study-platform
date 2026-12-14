import {
  Card,
  createEmptyCard,
  fsrs,
  Grade,
  Rating,
  State,
} from "ts-fsrs";
import { SerializedFsrsCard } from "@/types/learning";

const scheduler = fsrs({
  request_retention: 0.9,
  enable_fuzz: false,
});

export function createInitialReviewCard(
  skillId: string,
  now: Date = new Date()
): SerializedFsrsCard {
  const card = createEmptyCard(now);
  return serializeCard(skillId, card);
}

export function serializeCard(skillId: string, card: Card): SerializedFsrsCard {
  return {
    skillId,
    due: card.due.toISOString(),
    stability: card.stability,
    difficulty: card.difficulty,
    elapsed_days: card.elapsed_days,
    scheduled_days: card.scheduled_days,
    learning_steps: card.learning_steps,
    reps: card.reps,
    lapses: card.lapses,
    state: card.state,
    last_review: card.last_review ? card.last_review.toISOString() : undefined,
  };
}

export function deserializeCard(serialized: SerializedFsrsCard): Card {
  return {
    due: new Date(serialized.due),
    stability: serialized.stability,
    difficulty: serialized.difficulty,
    elapsed_days: serialized.elapsed_days,
    scheduled_days: serialized.scheduled_days,
    learning_steps: serialized.learning_steps,
    reps: serialized.reps,
    lapses: serialized.lapses,
    state: serialized.state as State,
    last_review: serialized.last_review ? new Date(serialized.last_review) : undefined,
  };
}

export function gradeFromOutcome(params: {
  passed: boolean;
  hintsUsed: number;
  timeSeconds: number;
}): Grade {
  if (!params.passed || params.hintsUsed > 1) return Rating.Again;
  if (params.hintsUsed === 1 || params.timeSeconds > 180) return Rating.Hard;
  if (params.timeSeconds <= 60) return Rating.Easy;
  return Rating.Good;
}

export function scheduleReviewCard(
  existing: SerializedFsrsCard | undefined,
  skillId: string,
  grade: Grade,
  now: Date = new Date()
): SerializedFsrsCard {
  const baseCard = existing ? deserializeCard(existing) : createEmptyCard(now);
  const record = scheduler.next(baseCard, now, grade);
  return serializeCard(skillId, record.card);
}

/**
 * Interview-question cards. Before a deadline, intervals are capped at the days left
 * (a 3-day crash plan reviews within days, not weeks), and retention is raised a little.
 */
export function scheduleInterviewCard(
  existing: SerializedFsrsCard | undefined,
  cardId: string,
  grade: Grade,
  daysToDeadline: number | null,
  now: Date = new Date()
): SerializedFsrsCard {
  const capped =
    daysToDeadline === null
      ? scheduler
      : fsrs({ request_retention: 0.93, enable_fuzz: false, maximum_interval: Math.max(1, Math.floor(daysToDeadline)) });
  const baseCard = existing ? deserializeCard(existing) : createEmptyCard(now);
  return serializeCard(cardId, capped.next(baseCard, now, grade).card);
}

export function getDueReviews(
  cards: Record<string, SerializedFsrsCard>,
  now: Date = new Date()
): SerializedFsrsCard[] {
  const nowMs = now.getTime();
  return Object.values(cards)
    .filter((c) => new Date(c.due).getTime() <= nowMs)
    .sort((a, b) => new Date(a.due).getTime() - new Date(b.due).getTime());
}

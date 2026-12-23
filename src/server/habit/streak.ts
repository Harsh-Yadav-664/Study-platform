/**
 * Daily streak with freezes (pure). A day is a calendar day in India time, written YYYY-MM-DD.
 *
 * Rules:
 * - Finishing the day's challenge cleanly (no answer revealed first) counts the day.
 * - The next day continues the streak. Missed days in between are covered by freezes, one each;
 *   if there aren't enough freezes, the streak starts again at 1.
 * - Every 7th day of a streak earns a freeze, up to MAX_FREEZES held at once.
 */

export const MAX_FREEZES = 2;
export const FREEZE_EVERY = 7;
const IST_OFFSET_MS = 330 * 60_000;

export interface StreakState {
  current: number;
  best: number;
  lastDay: string | null;
  freezes: number;
  freezesUsed: number;
}

export const EMPTY_STREAK: StreakState = { current: 0, best: 0, lastDay: null, freezes: 0, freezesUsed: 0 };

/** The calendar day in India for a moment, as YYYY-MM-DD. */
export function istDay(at: Date = new Date()): string {
  return new Date(at.getTime() + IST_OFFSET_MS).toISOString().slice(0, 10);
}

/** Whole days from a to b (both YYYY-MM-DD). */
export function dayGap(a: string, b: string): number {
  return Math.round((Date.parse(`${b}T00:00:00Z`) - Date.parse(`${a}T00:00:00Z`)) / 86_400_000);
}

export interface StreakUpdate {
  state: StreakState;
  /** Freezes spent to cover missed days */
  spent: number;
  /** A freeze was earned by this day */
  earned: boolean;
  /** The streak had broken and started again */
  restarted: boolean;
}

/** Count one finished day. Counting the same day twice changes nothing. */
export function countDay(prev: StreakState, today: string): StreakUpdate {
  if (prev.lastDay === today) return { state: prev, spent: 0, earned: false, restarted: false };
  let current = 1;
  let freezes = prev.freezes;
  let spent = 0;
  let restarted = prev.current > 0;
  if (prev.lastDay) {
    const gap = dayGap(prev.lastDay, today);
    if (gap < 0) return { state: prev, spent: 0, earned: false, restarted: false };
    const missed = gap - 1;
    if (missed === 0 || (missed > 0 && missed <= freezes)) {
      current = prev.current + 1;
      spent = missed;
      freezes -= missed;
      restarted = false;
    }
  }
  const earned = current % FREEZE_EVERY === 0 && freezes < MAX_FREEZES;
  if (earned) freezes += 1;
  return {
    state: {
      current,
      best: Math.max(prev.best, current),
      lastDay: today,
      freezes,
      freezesUsed: prev.freezesUsed + spent,
    },
    spent,
    earned,
    restarted,
  };
}

/**
 * The streak as shown today, without counting anything: 0 when it can no longer be saved
 * (more missed days than freezes), otherwise the running count.
 */
export function liveStreak(s: StreakState, today: string): { current: number; alive: boolean; doneToday: boolean } {
  if (!s.lastDay || s.current === 0) return { current: 0, alive: false, doneToday: false };
  const gap = dayGap(s.lastDay, today);
  if (gap <= 0) return { current: s.current, alive: true, doneToday: true };
  const missed = gap - 1;
  return missed <= s.freezes ? { current: s.current, alive: true, doneToday: false } : { current: 0, alive: false, doneToday: false };
}

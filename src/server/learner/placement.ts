import type { Item, Skill } from "@/content/schema";

/**
 * Adaptive placement: a binary search over the ordered skills of a path.
 * A skill counts as passed only if every question asked on it is right
 * (two questions when available, so a lucky guess on one MCQ isn't enough).
 * Skipping counts as "not known". Placement never marks a skill "known";
 * at most "shaky", which the learner can confirm later with a solo check.
 */
export const PLACEMENT_MAX_QUESTIONS = 10;

export interface PlacementHistoryEntry {
  itemId: string;
  skillId: string;
  correct: boolean;
  skipped: boolean;
}

export interface PlacementState {
  skills: string[];
  lo: number;
  hi: number;
  probe: { index: number; asked: number } | null;
  history: PlacementHistoryEntry[];
  currentItemId: string | null;
  done: boolean;
}

export function createPlacement(skills: Skill[]): PlacementState {
  return {
    skills: skills.map((s) => s.id),
    lo: 0,
    hi: skills.length - 1,
    probe: null,
    history: [],
    currentItemId: null,
    done: skills.length === 0,
  };
}

type ItemsFor = (skillId: string) => Item[];

function unaskedPlacementItem(state: PlacementState, skillId: string, itemsFor: ItemsFor): Item | undefined {
  const asked = new Set(state.history.map((h) => h.itemId));
  return itemsFor(skillId).find((i) => i.placement && !asked.has(i.id));
}

/** Picks the next question, or finishes. Pure: returns a new state. */
export function nextPlacementQuestion(state: PlacementState, itemsFor: ItemsFor): PlacementState {
  if (state.done) return state;
  if (state.history.length >= PLACEMENT_MAX_QUESTIONS) return { ...state, done: true, currentItemId: null };

  if (state.probe) {
    const item = unaskedPlacementItem(state, state.skills[state.probe.index], itemsFor);
    if (item) return { ...state, currentItemId: item.id };
    // nothing more to ask on this skill: it passed
    return nextPlacementQuestion({ ...state, lo: state.probe.index + 1, probe: null }, itemsFor);
  }

  if (state.lo > state.hi) return { ...state, done: true, currentItemId: null };
  const mid = Math.floor((state.lo + state.hi) / 2);
  // nearest skill to mid (inside the window) that still has a question
  const order = [...Array(state.hi - state.lo + 1).keys()]
    .map((k) => state.lo + k)
    .sort((a, b) => Math.abs(a - mid) - Math.abs(b - mid) || a - b);
  for (const index of order) {
    const item = unaskedPlacementItem(state, state.skills[index], itemsFor);
    if (item) return { ...state, probe: { index, asked: 0 }, currentItemId: item.id };
  }
  return { ...state, done: true, currentItemId: null };
}

export function answerPlacement(
  state: PlacementState,
  entry: { itemId: string; correct: boolean; skipped: boolean },
  itemsFor: ItemsFor
): PlacementState {
  if (state.done || !state.probe || entry.itemId !== state.currentItemId) return state;
  const skillId = state.skills[state.probe.index];
  const ok = entry.correct && !entry.skipped;
  const history = [...state.history, { ...entry, skillId, correct: ok }];
  let next: PlacementState = { ...state, history, currentItemId: null };
  const asked = state.probe.asked + 1;

  if (!ok) {
    next = { ...next, hi: state.probe.index - 1, probe: null };
  } else if (asked < 2 && unaskedPlacementItem(next, skillId, itemsFor)) {
    next = { ...next, probe: { index: state.probe.index, asked } };
  } else {
    next = { ...next, lo: state.probe.index + 1, probe: null };
  }
  return nextPlacementQuestion(next, itemsFor);
}

/** Starting pKnown per skill after placement. */
export function placementResult(state: PlacementState): Record<string, number> {
  const out: Record<string, number> = {};
  const passed = new Set<string>();
  const failed = new Set<string>();
  const bySkill = new Map<string, boolean[]>();
  for (const h of state.history) bySkill.set(h.skillId, [...(bySkill.get(h.skillId) ?? []), h.correct]);
  for (const [skill, results] of bySkill) (results.every(Boolean) ? passed : failed).add(skill);

  // The boundary: everything before `lo` looked fine.
  const boundary = state.lo;
  state.skills.forEach((id, i) => {
    if (failed.has(id)) out[id] = 0.15;
    else if (passed.has(id)) out[id] = 0.85;
    else if (i < boundary) out[id] = 0.7;
    else out[id] = 0.2;
  });
  return out;
}

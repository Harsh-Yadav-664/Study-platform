import { contentLang } from "@/content/i18n/lang";
import type { Item } from "@/content/schema";
import { ALL_PACKS, getItem, getItemsForSkill, getSkill } from "@/content/registry";
import { mistakeInfo, mistakeLabelFor } from "@/lib/diagnosis";
import { toPublicItem, type PublicItem } from "@/server/content/public";
import * as store from "@/server/learner/store";

/**
 * The mistake notebook: the slips that keep coming back, in plain words, each with
 * the learner's own example and one targeted exercise to fix the habit.
 */
export interface NotebookEntry {
  tag: string;
  label: string;
  why: string;
  count: number;
  lastSeen: string;
  /** The learner's own code from the latest time it happened, when it was a code answer */
  example: { code: string; prompt: string } | null;
  /** The skill that practises it, if any */
  skill: { id: string; title: string } | null;
  /** True when there's an exercise to practise this right now */
  canPractise: boolean;
}

export interface NotebookView {
  entries: NotebookEntry[];
  total: number;
}

const PRACTICE_ROLES: Item["role"][] = ["fix", "modify", "transfer", "write", "ai_review", "predict"];

/** Items that practise a mistake: ones tagged with it first, then the matching skill's exercises. Never solo checks. */
export function practiceItemsFor(tag: string, fallbackSkill: string | null): Item[] {
  const tagged = ALL_PACKS.flatMap((p) => p.items.map((i) => getItem(i.id)!)).filter((i) => i.mistakeTag === tag && i.role !== "check" && i.role !== "hook");
  const skillId = mistakeInfo(tag, contentLang())?.skill ?? fallbackSkill;
  const fromSkill = skillId ? getItemsForSkill(skillId).filter((i) => PRACTICE_ROLES.includes(i.role)) : [];
  const byRole = (a: Item, b: Item) => PRACTICE_ROLES.indexOf(a.role) - PRACTICE_ROLES.indexOf(b.role);
  const seen = new Set<string>();
  return [...tagged.sort(byRole), ...fromSkill.sort(byRole)].filter((i) => (seen.has(i.id) ? false : (seen.add(i.id), true)));
}

export async function getMistakeNotebook(userId: string): Promise<NotebookView> {
  const rows = await store.topMistakes(userId, 30);
  const examples = await store.attemptsByIds(
    userId,
    rows.map((r) => r.exampleAttemptId).filter((x): x is string => Boolean(x))
  );
  const byId = new Map(examples.map((e) => [e.id, e]));
  const entries = rows.map((r): NotebookEntry => {
    const ex = r.exampleAttemptId ? byId.get(r.exampleAttemptId) : undefined;
    const exItem = ex ? getItem(ex.itemId) : undefined;
    const info = mistakeInfo(r.tag, contentLang());
    const skillId = info?.skill ?? exItem?.skillId ?? null;
    const skill = skillId ? getSkill(skillId) : undefined;
    return {
      tag: r.tag,
      label: mistakeLabelFor(r.tag, contentLang()),
      why: info?.why ?? exItem?.explanation ?? "",
      count: r.count,
      lastSeen: r.lastSeen.toISOString(),
      example:
        ex && exItem?.kind === "code" && ex.code.trim() && ex.code.trim() !== exItem.starter.trim()
          ? { code: ex.code.slice(0, 1500), prompt: exItem.prompt.split("\n")[0].slice(0, 200) }
          : null,
      skill: skill ? { id: skill.id, title: skill.title } : null,
      canPractise: practiceItemsFor(r.tag, exItem?.skillId ?? null).length > 0,
    };
  });
  return { entries, total: rows.reduce((n, r) => n + r.count, 0) };
}

export interface MistakePracticeView {
  tag: string;
  label: string;
  why: string;
  item: PublicItem | null;
  /** Position among this mistake's exercises, and how many there are */
  index: number;
  count: number;
  skill: { id: string; title: string } | null;
}

/** One exercise for a mistake: the first one not passed yet, or the n-th when the learner asks for another. */
export async function getMistakePractice(userId: string, tag: string, n?: number): Promise<MistakePracticeView | null> {
  const row = (await store.topMistakes(userId, 50)).find((r) => r.tag === tag);
  const info = mistakeInfo(tag, contentLang());
  if (!row && !info) return null;
  const ex = row?.exampleAttemptId ? (await store.attemptsByIds(userId, [row.exampleAttemptId]))[0] : undefined;
  const exItem = ex ? getItem(ex.itemId) : undefined;
  const items = practiceItemsFor(tag, exItem?.skillId ?? null);
  const done = new Set((await store.attemptsForItems(userId, items.map((i) => i.id))).filter((a) => a.passed).map((a) => a.itemId));
  const firstOpen = Math.max(0, items.findIndex((i) => !done.has(i.id)));
  const index = n !== undefined && items.length > 0 ? ((n % items.length) + items.length) % items.length : firstOpen;
  const skillId = info?.skill ?? exItem?.skillId ?? null;
  const skill = skillId ? getSkill(skillId) : undefined;
  return {
    tag,
    label: mistakeLabelFor(tag, contentLang()),
    why: info?.why ?? exItem?.explanation ?? "",
    item: items[index] ? toPublicItem(items[index]) : null,
    index,
    count: items.length,
    skill: skill ? { id: skill.id, title: skill.title } : null,
  };
}

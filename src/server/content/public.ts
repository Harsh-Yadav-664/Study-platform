import { createHmac } from "node:crypto";
import type { Item, Skill } from "@/content/schema";
import { getServerSecret } from "@/server/secret";

/**
 * What the browser is allowed to see. No answers, no hidden tests, no solutions,
 * no rubrics, no sample answers, no hints and no approaches (both are fetched in order and logged).
 */
interface PublicBase {
  id: string;
  skillId: string;
  role: Item["role"];
  level: 1 | 2 | 3;
  prompt: string;
  hasHints: boolean;
  /** Code items with solution approaches, unlocked after the last hint */
  hasApproaches: boolean;
}

export type PublicItem =
  | (PublicBase & { kind: "mcq"; code?: string; options: string[] })
  | (PublicBase & { kind: "order"; lines: { id: string; text: string }[] })
  | (PublicBase & {
      kind: "code";
      starter: string;
      visibleTests: { name: string; code: string }[];
      hiddenTestCount: number;
      needsNumpy: boolean;
    })
  | (PublicBase & { kind: "explain" });

export type PublicSkill = Omit<Skill, never>;

/** Opaque, unguessable id for line `index` of an order item. */
export function orderLineId(itemId: string, index: number): string {
  return createHmac("sha256", getServerSecret()).update(`${itemId}:${index}`).digest("base64url").slice(0, 12);
}

function seededShuffle<T>(arr: T[], seed: string): T[] {
  let h = 2166136261;
  for (const ch of seed) h = Math.imul(h ^ ch.charCodeAt(0), 16777619);
  const out = [...arr];
  for (let i = out.length - 1; i > 0; i--) {
    h = Math.imul(h ^ (h >>> 15), 2246822507) >>> 0;
    const j = h % (i + 1);
    [out[i], out[j]] = [out[j], out[i]];
  }
  return out;
}

export function toPublicItem(item: Item): PublicItem {
  const base: PublicBase = {
    id: item.id,
    skillId: item.skillId,
    role: item.role,
    level: item.level,
    prompt: item.prompt,
    hasHints: Boolean(item.hints) && item.role !== "check",
    hasApproaches: item.kind === "code" && Boolean(item.approaches?.length) && item.role !== "check",
  };
  switch (item.kind) {
    case "mcq":
      return { ...base, kind: "mcq", code: item.code, options: item.options };
    case "order": {
      const withIds = item.lines.map((text, i) => ({ id: orderLineId(item.id, i), text }));
      let shuffled = seededShuffle(withIds, item.id);
      if (shuffled.every((l, i) => l.id === withIds[i].id)) shuffled = [...shuffled.slice(1), shuffled[0]];
      return { ...base, kind: "order", lines: shuffled };
    }
    case "code":
      return {
        ...base,
        kind: "code",
        starter: item.starter,
        visibleTests: item.tests.filter((t) => !t.hidden).map((t) => ({ name: t.name, code: t.code })),
        hiddenTestCount: item.tests.filter((t) => t.hidden).length,
        needsNumpy: Boolean(item.needsNumpy),
      };
    case "explain":
      return { ...base, kind: "explain" };
  }
}

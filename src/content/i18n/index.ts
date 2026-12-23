import type { RoadmapStage, RoadmapTopic } from "@/content/roadmap/schema";
import type { Item, PathDef, Skill } from "@/content/schema";
import type { Lang } from "@/lib/i18n";
import { textHash } from "./check";
import { mapItem, mapPath, mapSkill, mapStageHead, mapTopic, rubricKeys, type Tr } from "./fields";
import { HI, type Entry } from "./store";

/**
 * Teaching content in the learner's language. Each string comes from the Hindi store only when
 * its entry was made from exactly this English (hash match); otherwise that one string stays English.
 * Results are memoized per object, so a topic is localized once per process.
 */

type Dict = ReadonlyMap<string, Entry>;

/** A lookup that returns the Hindi for a key when it is current, else the English. Counts misses. */
function lookup(dict: Dict, stats?: { total: number; missing: number }): Tr {
  return (key, en) => {
    if (stats) stats.total++;
    const e = dict.get(key);
    if (e && e.h === textHash(en)) return e.hi;
    if (stats) stats.missing++;
    return en;
  };
}

const memo = new WeakMap<object, unknown>();
function once<T extends object>(src: T, make: () => T): T {
  const hit = memo.get(src) as T | undefined;
  if (hit) return hit;
  const out = make();
  memo.set(src, out);
  return out;
}

export function localizeTopicWith<T extends RoadmapTopic>(t: T, dict: Dict): T {
  return { ...t, ...mapTopic(t, lookup(dict)) };
}

export function localizeTopic<T extends RoadmapTopic>(t: T, lang: Lang): T {
  if (lang !== "hi") return t;
  return once(t, () => localizeTopicWith(t, HI));
}

export function localizeStageHead<T extends Pick<RoadmapStage, "id" | "title" | "goal">>(track: string, st: T, lang: Lang): T {
  if (lang !== "hi") return st;
  return once(st, () => mapStageHead(track, st, lookup(HI)));
}

export function localizeSkill(s: Skill, lang: Lang): Skill {
  if (lang !== "hi") return s;
  return once(s, () => mapSkill(s, lookup(HI)));
}

export function localizeItemWith(it: Item, dict: Dict): Item {
  return mapItem(it, lookup(dict));
}

export function localizeItem(it: Item, lang: Lang): Item {
  if (lang !== "hi") return it;
  return once(it, () => localizeItemWith(it, HI));
}

export function localizePath(p: PathDef, lang: Lang): PathDef {
  if (lang !== "hi") return p;
  return once(p, () => mapPath(p, lookup(HI)));
}

/** Hindi words a written explanation may use, per rubric group (added to the English words). */
export function hindiRubricWith(it: Item, dict: Dict): string[][] {
  return rubricKeys(it).map(({ key, en }) => {
    const e = dict.get(key);
    if (!e || e.h !== textHash(en)) return [];
    return e.hi
      .split(/[,،،]/)
      .map((w) => w.trim().toLowerCase())
      .filter(Boolean);
  });
}

export function hindiRubric(it: Item): string[][] {
  return hindiRubricWith(it, HI);
}

/** How much of a topic is still English in Hindi mode (missing or stale strings). */
export function topicHindiGap(t: RoadmapTopic): { total: number; missing: number } {
  const stats = { total: 0, missing: 0 };
  mapTopic(t, lookup(HI, stats));
  return stats;
}

export { contentLang, inEnglish, withLang } from "./lang";

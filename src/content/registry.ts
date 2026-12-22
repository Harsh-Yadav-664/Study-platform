import type { Item, PathDef, PathId, Skill, SkillPack } from "./schema";
import { localizeItem, localizePath, localizeSkill } from "./i18n";
import { contentLang } from "./i18n/lang";
import { packs as foundationsA } from "./skills/foundations-a";
import { packs as lists } from "./skills/py-lists";
import { packs as foundationsB } from "./skills/foundations-b";
import { packs as foundationsC } from "./skills/foundations-c";
import { packs as intermediate } from "./skills/intermediate";
import { packs as dsaA } from "./skills/dsa-a";
import { packs as dsaB } from "./skills/dsa-b";
import { packs as ml } from "./skills/ml";
import { packs as mlAlgosA } from "./skills/ml-algos-a";
import { packs as mlAlgosB } from "./skills/ml-algos-b";

export const ALL_PACKS: SkillPack[] = [
  ...foundationsA,
  ...lists,
  ...foundationsB,
  ...foundationsC,
  ...intermediate,
  ...dsaA,
  ...dsaB,
  ...ml,
  ...mlAlgosA,
  ...mlAlgosB,
];

export const PATHS: PathDef[] = [
  {
    id: "python-foundations",
    title: "Python from zero",
    blurb: "Variables to classes, from the very first line. Skip what you already know.",
    requires: [],
    status: "ready",
  },
  {
    id: "dsa-python",
    title: "DSA for placements",
    blurb: "The dozen patterns behind most coding rounds, taught as patterns, not memorised answers.",
    requires: ["python-foundations"],
    status: "ready",
  },
  {
    id: "ml-python",
    title: "ML engineer basics",
    blurb: "NumPy, pandas, splits, metrics, linear models and embeddings, with the maths in plain words.",
    requires: ["python-foundations"],
    status: "ready",
  },
  {
    id: "python-intermediate",
    title: "Python interview depth",
    blurb: "Copies, generators, decorators and OOP: the topics interviews like to twist.",
    requires: ["python-foundations"],
    status: "ready",
  },
];

const skillById = new Map<string, Skill>();
const itemById = new Map<string, Item>();
const itemsBySkill = new Map<string, Item[]>();
for (const p of ALL_PACKS) {
  skillById.set(p.skill.id, p.skill);
  itemsBySkill.set(p.skill.id, p.items);
  for (const i of p.items) itemById.set(i.id, i);
}

/* Accessors return content in the request's language (src/content/i18n/lang.ts); *Raw ones are English. */
const ls = (s: Skill): Skill => localizeSkill(s, contentLang());
const li = (i: Item): Item => localizeItem(i, contentLang());

export function getSkillRaw(id: string): Skill | undefined {
  return skillById.get(id);
}
export function getSkill(id: string): Skill | undefined {
  const s = skillById.get(id);
  return s ? ls(s) : undefined;
}
export function getItemRaw(id: string): Item | undefined {
  return itemById.get(id);
}
export function getItem(id: string): Item | undefined {
  const i = itemById.get(id);
  return i ? li(i) : undefined;
}
export function getItemsForSkill(id: string): Item[] {
  return (itemsBySkill.get(id) ?? []).map(li);
}
export function getPath(id: string): PathDef | undefined {
  const p = PATHS.find((x) => x.id === id);
  return p ? localizePath(p, contentLang()) : undefined;
}
/** Every path, in the request's language. */
export function allPaths(): PathDef[] {
  return PATHS.map((p) => localizePath(p, contentLang()));
}
export function allSkills(): Skill[] {
  return ALL_PACKS.map((p) => ls(p.skill));
}
export function skillsInPath(pathId: PathId): Skill[] {
  return allSkills()
    .filter((s) => s.path === pathId)
    .sort((a, b) => a.order - b.order);
}

/**
 * Ordered skills a learner on `pathId` must cover: prerequisites from other
 * paths are pulled in first (topologically), then the path's own skills.
 * Choosing ML without Python puts Python skills first on the map.
 */
export function curriculumFor(pathId: PathId): Skill[] {
  const out: Skill[] = [];
  const seen = new Set<string>();
  const visit = (s: Skill, stack: Set<string>) => {
    if (seen.has(s.id) || stack.has(s.id)) return;
    stack.add(s.id);
    for (const pre of s.prerequisites) {
      const ps = getSkill(pre);
      if (ps) visit(ps, stack);
    }
    stack.delete(s.id);
    seen.add(s.id);
    out.push(s);
  };
  for (const s of skillsInPath(pathId)) visit(s, new Set());
  return out;
}

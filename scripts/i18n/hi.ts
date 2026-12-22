/**
 * Hindi teaching content: list what needs translating, take translations in, check the store.
 *
 *   npx tsx scripts/i18n/hi.ts status                 how much is translated, per store file
 *   npx tsx scripts/i18n/hi.ts extract <dir> [max]    write work units of missing or stale strings
 *   npx tsx scripts/i18n/hi.ts verify <unit> <answer> check one translated unit without saving it
 *   npx tsx scripts/i18n/hi.ts apply <unit> <answer>  check and save one translated unit
 *   npx tsx scripts/i18n/hi.ts check                  every stored translation (used by content:validate)
 *
 * A unit is {bucket, items:[{k, en, max?, min?}]} with fenced code swapped for [[CODEn]].
 * An answer is {"<k>": "<Hindi>"}. Stored entries keep the hash of the English they came from,
 * so an edited English string shows up as stale and the site falls back to English for it.
 * See docs/HINDI.md for the style guide.
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";
import { ROADMAPS } from "@/content/roadmap";
import { ALL_PACKS, PATHS } from "@/content/registry";
import { mapItem, mapPath, mapSkill, mapStageHead, mapTopic, rubricKeys, type FieldRule } from "@/content/i18n/fields";
import { protectFences, restoreFences, textHash, translationProblems } from "@/content/i18n/check";
import { STORE_DIR, type Store } from "@/content/i18n/store";

interface Field {
  k: string;
  en: string;
  rule: FieldRule;
}
interface Group {
  bucket: string;
  label: string;
  fields: Field[];
}

function collect(walk: (tr: (k: string, en: string, rule?: FieldRule) => string) => void): Field[] {
  const out: Field[] = [];
  walk((k, en, rule = {}) => {
    out.push({ k, en, rule });
    return en;
  });
  return out;
}

/** Every translatable string, in groups that keep a topic or a skill together. */
function groups(): Group[] {
  const gs: Group[] = [];
  for (const rm of ROADMAPS) {
    const bucket = `roadmap-${rm.track}`;
    for (const st of rm.stages) {
      gs.push({ bucket, label: `${rm.track}/s${st.no}/head`, fields: collect((tr) => mapStageHead(rm.track, st, tr)) });
      for (const t of st.topics) gs.push({ bucket, label: `${rm.track}/s${st.no}/${t.id}`, fields: collect((tr) => mapTopic(t, tr)) });
    }
  }
  for (const p of ALL_PACKS) {
    const fields = collect((tr) => {
      mapSkill(p.skill, tr);
      for (const it of p.items) mapItem(it, tr);
    });
    for (const it of p.items) for (const r of rubricKeys(it)) fields.push({ k: r.key, en: r.en, rule: { max: 400 } });
    gs.push({ bucket: "skills", label: `skills/${p.skill.path}/${p.skill.id}`, fields });
  }
  gs.push({ bucket: "meta", label: "meta/paths", fields: collect((tr) => PATHS.forEach((p) => mapPath(p, tr))) });
  return gs;
}

const BUCKETS = ["roadmap-python", "roadmap-ai-ml", "roadmap-dsa", "roadmap-cpp", "roadmap-java", "roadmap-cp", "skills", "meta"];

function loadStore(bucket: string): Store {
  try {
    return JSON.parse(readFileSync(join(STORE_DIR, `${bucket}.json`), "utf8")) as Store;
  } catch {
    return {};
  }
}
function saveStore(bucket: string, s: Store) {
  const sorted = Object.fromEntries(Object.keys(s).sort().map((k) => [k, s[k]]));
  writeFileSync(join(STORE_DIR, `${bucket}.json`), JSON.stringify(sorted, null, 1) + "\n");
}

function isRubric(k: string) {
  return /^item\.[a-z0-9-]+\.r\d+$/.test(k);
}

function problemsFor(f: Field, hi: string): string[] {
  if (isRubric(f.k)) return hi.trim() ? [] : ["empty"];
  return translationProblems(f.en, hi, f.rule);
}

interface Unit {
  bucket: string;
  name: string;
  items: { k: string; en: string; max?: number; min?: number }[];
}

function readUnit(path: string): Unit {
  return JSON.parse(readFileSync(path, "utf8")) as Unit;
}

/** Check an answer against its unit; returns the restored strings and the problems found. */
function review(unit: Unit, answer: Record<string, string>) {
  const all = new Map(groups().flatMap((g) => g.fields).map((f) => [f.k, f]));
  const good: Record<string, { h: string; hi: string }> = {};
  const bad: string[] = [];
  for (const it of unit.items) {
    const f = all.get(it.k);
    if (!f) {
      bad.push(`${it.k}: no longer exists`);
      continue;
    }
    const raw = answer[it.k];
    if (typeof raw !== "string") {
      bad.push(`${it.k}: missing`);
      continue;
    }
    const restored = restoreFences(raw, protectFences(f.en).blocks);
    const probs = problemsFor(f, restored);
    if (probs.length) bad.push(`${it.k}: ${probs.join("; ")}`);
    else good[it.k] = { h: textHash(f.en), hi: restored.trim() };
  }
  return { good, bad };
}

const [cmd, a1, a2] = process.argv.slice(2);

if (cmd === "status" || cmd === "check") {
  let failed = 0;
  for (const b of BUCKETS) {
    const store = loadStore(b);
    const fields = groups().filter((g) => g.bucket === b).flatMap((g) => g.fields);
    let done = 0;
    let stale = 0;
    let enChars = 0;
    let doneChars = 0;
    for (const f of fields) {
      enChars += f.en.length;
      const e = store[f.k];
      if (!e) continue;
      if (e.h !== textHash(f.en)) {
        stale++;
        continue;
      }
      const probs = problemsFor(f, e.hi);
      if (probs.length) {
        failed++;
        console.error(`${b} ${f.k}: ${probs.join("; ")}`);
        continue;
      }
      done++;
      doneChars += f.en.length;
    }
    const known = new Set(fields.map((f) => f.k));
    const orphans = Object.keys(store).filter((k) => !known.has(k)).length;
    console.log(
      `${b}: ${done}/${fields.length} strings in Hindi (${Math.round((100 * doneChars) / Math.max(1, enChars))}% of the text), ${stale} stale, ${orphans} unused`
    );
  }
  if (cmd === "check" && failed) {
    console.error(`${failed} stored Hindi strings fail their checks.`);
    process.exit(1);
  }
} else if (cmd === "extract") {
  const dir = a1 ?? "i18n-work";
  const max = Number(a2 ?? 40000);
  mkdirSync(dir, { recursive: true });
  const stores = new Map(BUCKETS.map((b) => [b, loadStore(b)]));
  let n = 0;
  let unit: Unit | null = null;
  let size = 0;
  const flush = () => {
    if (unit && unit.items.length) {
      writeFileSync(join(dir, `${unit.name}.json`), JSON.stringify(unit, null, 1));
      console.log(`${unit.name}: ${unit.items.length} strings, ${size} characters`);
    }
    unit = null;
    size = 0;
  };
  for (const g of groups()) {
    const store = stores.get(g.bucket)!;
    const todo = g.fields.filter((f) => store[f.k]?.h !== textHash(f.en));
    if (!todo.length) continue;
    const chars = todo.reduce((s, f) => s + f.en.length, 0);
    if (unit && (unit.bucket !== g.bucket || size + chars > max)) flush();
    if (!unit) {
      n++;
      unit = { bucket: g.bucket, name: `${String(n).padStart(3, "0")}-${g.label.replace(/[^a-z0-9]+/gi, "-")}`, items: [] };
    }
    for (const f of todo) {
      const item: Unit["items"][number] = { k: f.k, en: protectFences(f.en).text };
      if (f.rule.max !== undefined) item.max = f.rule.max;
      if (f.rule.min !== undefined) item.min = f.rule.min;
      unit.items.push(item);
    }
    size += chars;
  }
  flush();
} else if (cmd === "verify" || cmd === "apply") {
  if (!a1 || !a2) throw new Error("usage: verify|apply <unit.json> <answer.json>");
  const unit = readUnit(a1);
  const answer = Object.assign({}, ...a2.split(",").map((f) => JSON.parse(readFileSync(f, "utf8")) as Record<string, string>));
  const { good, bad } = review(unit, answer);
  for (const b of bad) console.error(b);
  console.log(`${Object.keys(good).length}/${unit.items.length} strings pass`);
  if (cmd === "apply") {
    const store = loadStore(unit.bucket);
    Object.assign(store, good);
    saveStore(unit.bucket, store);
    console.log(`saved to ${unit.bucket}.json`);
  }
  if (bad.length) process.exit(1);
} else {
  console.log("commands: status | extract <dir> [max] | verify <unit> <answer> | apply <unit> <answer> | check");
}

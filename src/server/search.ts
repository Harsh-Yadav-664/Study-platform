import { allTopics, type TopicWithStage } from "@/content/roadmap";
import { allSkills, getPath } from "@/content/registry";
import type { Skill } from "@/content/schema";
import { getTrack, TRACKS, trackForPath, type TrackId } from "@/content/tracks";
import { contentLang, withLang } from "@/content/i18n/lang";
import type { Lang } from "@/lib/i18n";

/**
 * Topic search for the header box and /search.
 *
 * One in-memory index, built on first use, over every roadmap topic of every track (title, what it covers,
 * stage and track, the hook's "remember" line, interview card questions, the brief) and every skill lesson.
 * Only text the topic page already shows goes in: never check answers, card answers or `expect`.
 *
 * Matching: lowercase words with punctuation stripped, a light English stemmer (plurals, -ing, -ed),
 * learner synonyms (dict / dictionary, ml / machine learning...), prefix match on the word being typed,
 * and one-letter typos for words of 5+ letters. Ranking: title > covers > card questions > brief.
 */

export interface TextPart {
  text: string;
  /** True when this run of text matched the search */
  hit: boolean;
}

export interface SearchHit {
  kind: "topic" | "lesson";
  /** Roadmap topic id, or skill id for a lesson */
  topicId: string;
  title: string;
  trackId: TrackId;
  trackTitle: string;
  stageTitle: string;
  /** Short plain-text line that shows why it matched */
  snippet: string;
  href: string;
  titleParts: TextPart[];
  snippetParts: TextPart[];
  score: number;
}

export interface SearchOptions {
  track?: string;
  limit?: number;
}

/* ---------------- words ---------------- */

/** Lowercase words, punctuation stripped. "__init__" -> ["init"], "scikit-learn" -> ["scikit", "learn"]. */
export function tokenize(text: string): string[] {
  return text
    .toLowerCase()
    .split(/[^a-z0-9\u0900-\u0963\u0966-\u097f]+/)
    .filter((w) => w.length > 0);
}

function undouble(s: string): string {
  const a = s[s.length - 1];
  const b = s[s.length - 2];
  return a === b && /[bcdfgkmnprt]/.test(a) ? s.slice(0, -1) : s;
}

/** A light stemmer: dictionaries -> dictionary, classes -> class, decorators -> decorator, encoding/encoded/encode -> encod. */
export function stem(word: string): string {
  if (word.length <= 3 || /\d/.test(word)) return word;
  let s = word;
  if (s.endsWith("ies") && s.length > 4) s = `${s.slice(0, -3)}y`;
  else if (/(ss|ch|sh|x|z)es$/.test(s)) s = s.slice(0, -2);
  else if (s.endsWith("s") && !/(ss|us|is)$/.test(s)) s = s.slice(0, -1);
  if (s.endsWith("ing") && s.length > 5) s = undouble(s.slice(0, -3));
  else if (s.endsWith("ed") && s.length > 4) s = undouble(s.slice(0, -2));
  if (s.endsWith("e") && s.length > 4) s = s.slice(0, -1);
  return s;
}

function stems(text: string): string[] {
  return tokenize(text).map(stem);
}

/** True when a and b are at most one edit apart (insert, delete, replace or swap two neighbours). */
export function withinOneEdit(a: string, b: string): boolean {
  if (a === b) return true;
  const la = a.length;
  const lb = b.length;
  if (Math.abs(la - lb) > 1) return false;
  if (la === lb) {
    const diffs: number[] = [];
    for (let i = 0; i < la; i++) {
      if (a[i] !== b[i]) {
        diffs.push(i);
        if (diffs.length > 2) return false;
      }
    }
    if (diffs.length === 1) return true;
    const [i, j] = diffs;
    return j === i + 1 && a[i] === b[j] && a[j] === b[i];
  }
  const [short, long] = la < lb ? [a, b] : [b, a];
  let i = 0;
  let j = 0;
  let skipped = false;
  while (i < short.length && j < long.length) {
    if (short[i] === long[j]) {
      i++;
      j++;
    } else {
      if (skipped) return false;
      skipped = true;
      j++;
    }
  }
  return true;
}

/** Words that carry little meaning in a search. They add a little score but are never required. */
const SOFT = new Set([
  "a", "an", "the", "of", "in", "on", "to", "for", "and", "or", "is", "are", "be", "what", "whats", "how", "do",
  "does", "i", "my", "with", "it", "its", "by", "at", "as", "from", "about", "why", "when", "which", "this", "that",
  "vs", "versus", "between", "difference", "explain", "python", "use", "using",
]);

/** Learner words -> what the content calls them. Written as plain words, stemmed when the index is built. */
const SYNONYMS: [string, string[]][] = [
  ["dict", ["dictionary"]],
  ["dictionary", ["dict"]],
  ["oop", ["object oriented", "class"]],
  ["ml", ["machine learning"]],
  ["ai", ["artificial intelligence"]],
  ["nn", ["neural network"]],
  ["df", ["dataframe", "data frame"]],
  ["dataframe", ["df", "data frame"]],
  ["regex", ["regular expression", "re module"]],
  ["regexp", ["regex", "regular expression"]],
  ["dsa", ["data structure", "algorithm"]],
  ["llm", ["large language model"]],
  ["nlp", ["natural language processing"]],
  ["cnn", ["convolutional neural network", "convolution"]],
  ["rnn", ["recurrent neural network"]],
  ["func", ["function"]],
  ["fn", ["function"]],
  ["arr", ["array"]],
  ["np", ["numpy"]],
  ["pd", ["pandas"]],
  ["sklearn", ["scikit learn", "scikit"]],
  ["gd", ["gradient descent"]],
  ["svm", ["support vector machine"]],
  ["knn", ["nearest neighbour", "nearest neighbor"]],
  ["pca", ["principal component"]],
  ["eda", ["exploratory data analysis"]],
  ["async", ["asyncio", "asynchronous"]],
  ["lambda", ["anonymous function"]],
  ["exception", ["error"]],
  ["error", ["exception"]],
  ["init", ["constructor"]],
  ["constructor", ["init"]],
  ["gil", ["global interpreter lock"]],
  ["rag", ["retrieval augmented"]],
  ["vs", ["difference", "versus", "compare"]],
  ["versus", ["vs", "difference"]],
  ["comprehension", ["comprehensions"]],
];

interface Alt {
  tokens: string[];
  quality: number;
}

const SYN_MAP = new Map<string, Alt[]>();
/** Multi-word phrases ("machine learning") that stand for one short word ("ml"). */
const PHRASES: { tokens: string[]; short: string }[] = [];
for (const [word, alts] of SYNONYMS) {
  const key = stem(word);
  const list = SYN_MAP.get(key) ?? [];
  for (const alt of alts) {
    const tokens = stems(alt);
    list.push({ tokens, quality: 0.9 });
    if (tokens.length > 1 && !PHRASES.some((p) => p.short === key && p.tokens.join(" ") === tokens.join(" "))) {
      PHRASES.push({ tokens, short: key });
    }
  }
  SYN_MAP.set(key, list);
}

/* ---------------- the index ---------------- */

type FieldName = "title" | "covers" | "cards" | "hook" | "context" | "brief";

const WEIGHT: Record<FieldName, number> = {
  title: 10,
  covers: 6,
  cards: 4,
  hook: 3,
  context: 2.5,
  brief: 1.5,
};
const FIELDS = Object.keys(WEIGHT) as FieldName[];

interface Doc {
  kind: "topic" | "lesson";
  id: string;
  title: string;
  trackId: TrackId;
  trackTitle: string;
  stageTitle: string;
  href: string;
  /** Tie-breaks: core topics first, then track order, then roadmap order */
  rank: number;
  boost: number;
  fields: Record<FieldName, Set<string>>;
  /** Normalised text ("a b c") for exact phrase bonuses */
  phrase: Record<"title" | "covers" | "cards" | "brief", string>;
  /** Plain-text lines a snippet may come from, best first */
  snippetLines: string[];
  fallbackSnippet: string;
}

interface Index {
  docs: Doc[];
  vocab: string[];
  /** How many docs contain each word, in any field */
  df: Map<string, number>;
}

/** One index per language: Hindi learners search Hindi titles and notes (English tech words stay in them). */
const INDEX = new Map<Lang, Index>();

/** Markdown to one plain line. Keeps __dunder__ names intact. */
function plain(md: string): string {
  return md
    .replace(/```[\s\S]*?```/g, " ")
    .replace(/\[([^\]]+)\]\([^)]*\)/g, "$1")
    .replace(/\*\*|`/g, "")
    .replace(/^\s*(?:[-*+]|\d+\.|#{1,6})\s+/gm, "")
    .replace(/\s+/g, " ")
    .trim();
}

/** Plain sentences of a markdown block, one bullet or sentence each. */
function sentences(md: string): string[] {
  return md
    .split(/\n+/)
    .map(plain)
    .flatMap((line) => line.split(/(?<=[.!?])\s+(?=[A-Z0-9])|(?<=[।])\s+/))
    .map((s) => s.trim())
    .filter((s) => s.length > 0);
}

function norm(text: string): string {
  return tokenize(text).join(" ");
}

function stemSet(...texts: string[]): Set<string> {
  const out = new Set<string>();
  for (const t of texts) for (const s of stems(t)) out.add(s);
  return out;
}

/** The hook's "remember" line, if the topic has one. Read defensively so older JSON without hooks still works. */
function hookRemember(t: TopicWithStage): string | null {
  const rec = t as unknown as Record<string, unknown>;
  const hook = rec.hook;
  if (!hook || typeof hook !== "object") return null;
  const remember = (hook as Record<string, unknown>).remember;
  return typeof remember === "string" ? remember : null;
}

function trackOrder(id: TrackId): number {
  const i = TRACKS.findIndex((t) => t.id === id);
  return i < 0 ? TRACKS.length : i;
}

function topicDoc(t: TopicWithStage): Doc {
  const track = getTrack(t.track);
  const remember = hookRemember(t);
  const questions = t.interview.map((c) => c.q);
  const briefLines = sentences(t.brief);
  return {
    kind: "topic",
    id: t.id,
    title: t.title,
    trackId: t.track,
    trackTitle: track.title,
    stageTitle: t.stageTitle,
    href: `/roadmap/${t.id}`,
    rank: (t.tier === "core" ? 0 : t.tier === "interview" ? 1 : 2) * 1e6 + trackOrder(t.track) * 1e4 + t.order,
    boost: 1,
    fields: {
      title: stemSet(t.title),
      covers: stemSet(...t.covers),
      cards: stemSet(...questions),
      hook: stemSet(remember ?? ""),
      context: stemSet(t.stageTitle, track.title),
      brief: stemSet(...briefLines),
    },
    phrase: {
      title: norm(t.title),
      covers: t.covers.map(norm).join(" | "),
      cards: questions.map(norm).join(" | "),
      brief: briefLines.map(norm).join(" | "),
    },
    snippetLines: [...t.covers, ...questions, ...(remember ? [remember] : []), ...briefLines],
    fallbackSnippet: remember ?? briefLines[0] ?? t.covers.join(", "),
  };
}

function lessonDoc(s: Skill): Doc {
  const trackId = trackForPath(s.path);
  const track = getTrack(trackId);
  const pathTitle = getPath(s.path)?.title ?? track.title;
  const why = sentences(s.why);
  const idea = sentences(s.idea);
  return {
    kind: "lesson",
    id: s.id,
    title: s.title,
    trackId,
    trackTitle: track.title,
    stageTitle: pathTitle,
    href: `/learn/${s.id}`,
    rank: 3e6 + trackOrder(trackId) * 1e4 + s.order,
    boost: 0.9,
    fields: {
      title: stemSet(s.title),
      covers: stemSet(s.outcome),
      cards: stemSet(...s.interview),
      hook: stemSet(s.analogy),
      context: stemSet(pathTitle, track.title),
      brief: stemSet(...why, ...idea),
    },
    phrase: {
      title: norm(s.title),
      covers: norm(s.outcome),
      cards: s.interview.map(norm).join(" | "),
      brief: [...why, ...idea].map(norm).join(" | "),
    },
    snippetLines: [s.outcome, ...s.interview, ...why, ...idea],
    fallbackSnippet: s.outcome,
  };
}

function getIndex(lang: Lang): Index {
  const hit = INDEX.get(lang);
  if (hit) return hit;
  const docs: Doc[] = withLang(lang, () => [...allTopics().map(topicDoc), ...allSkills().map(lessonDoc)]);
  const vocab = new Set<string>();
  const df = new Map<string, number>();
  for (const d of docs) {
    const inDoc = new Set<string>();
    for (const f of FIELDS) for (const w of d.fields[f]) inDoc.add(w);
    for (const w of inDoc) {
      vocab.add(w);
      df.set(w, (df.get(w) ?? 0) + 1);
    }
  }
  const idx: Index = { docs, vocab: [...vocab], df };
  INDEX.set(lang, idx);
  return idx;
}

/* ---------------- the query ---------------- */

interface Group {
  /** Concrete index words this group accepts, with how good a match each is (1 = exact) */
  single: Map<string, number>;
  /** Multi-word alternatives: every word must be in the same field */
  multi: Alt[];
  soft: boolean;
  /** Rarer words count more: "groupby" says more about a topic than "pandas" (0.6 to 1.4). */
  weight: number;
}

/** How much a word tells topics apart: rare words near 1.4, words in every topic near 0.6. */
function rarity(words: Iterable<string>, idx: Index): number {
  const n = idx.docs.length;
  let df = Infinity;
  for (const w of words) {
    const c = idx.df.get(w);
    if (c !== undefined && c < df) df = c;
  }
  if (!Number.isFinite(df) || n < 2) return 1;
  return 0.6 + 0.8 * (Math.log((n + 1) / (df + 1)) / Math.log(n + 1));
}

function addSingle(map: Map<string, number>, word: string, quality: number) {
  if ((map.get(word) ?? 0) < quality) map.set(word, quality);
}

function expandWord(raw: string, isLast: boolean, vocab: string[], vocabSet: Set<string>): Group {
  const s = stem(raw);
  const single = new Map<string, number>();
  const multi: Alt[] = [];
  addSingle(single, s, 1);
  if (raw !== s && vocabSet.has(raw)) addSingle(single, raw, 1);

  for (const alt of SYN_MAP.get(s) ?? []) {
    if (alt.tokens.length === 1) addSingle(single, alt.tokens[0], alt.quality);
    else multi.push(alt);
  }

  // The word being typed: "decor" finds "decorator".
  if (isLast && raw.length >= 2) {
    for (const w of vocab) {
      if (w.length > raw.length && (w.startsWith(raw) || (s.length >= 2 && w.startsWith(s)))) {
        addSingle(single, w, 0.55 + 0.3 * (raw.length / w.length));
      }
    }
  }

  // One-letter typos on longer words: "decorater" finds "decorator".
  if (s.length >= 5 && !vocabSet.has(s)) {
    for (const w of vocab) {
      if (w.length >= 5 && Math.abs(w.length - s.length) <= 1 && withinOneEdit(s, w)) addSingle(single, w, 0.6);
    }
  }

  return { single, multi, soft: SOFT.has(raw), weight: 1 };
}

function parseQuery(q: string, idx: Index): Group[] {
  const vocabSet = new Set(idx.vocab);
  const raw = tokenize(q);
  const typingLast = !/\s$/.test(q);
  const groups: Group[] = [];
  const seen = new Set<string>();
  for (let i = 0; i < raw.length; i++) {
    // "machine learning" in the query also finds "ml", and the other way round.
    const phrase = PHRASES.find((p) => p.tokens.every((t, k) => stem(raw[i + k] ?? "") === t));
    if (phrase && phrase.tokens.length > 1) {
      const key = phrase.tokens.join(" ");
      if (!seen.has(key)) {
        seen.add(key);
        const single = new Map<string, number>([[phrase.short, 0.9]]);
        groups.push({ single, multi: [{ tokens: phrase.tokens, quality: 1 }], soft: false, weight: 1 });
      }
      i += phrase.tokens.length - 1;
      continue;
    }
    const w = raw[i];
    if (seen.has(w)) continue;
    seen.add(w);
    const g = expandWord(w, typingLast && i === raw.length - 1, idx.vocab, vocabSet);
    // Weigh by the word as typed (its stem), or by the best-known word it expands to.
    const exact = [...g.single].filter(([, q]) => q === 1).map(([word]) => word);
    g.weight = rarity(exact.length > 0 ? exact : g.single.keys(), idx);
    groups.push(g);
  }
  // A query made only of soft words ("is", "with") still has to match them.
  if (groups.length > 0 && groups.every((g) => g.soft)) for (const g of groups) g.soft = false;
  return groups;
}

/** Best match quality of a group in one field, and the index words that matched. */
function matchField(g: Group, field: Set<string>, matched: Set<string>): number {
  let best = 0;
  for (const [w, quality] of g.single) {
    if (quality > best && field.has(w)) {
      best = quality;
      matched.add(w);
    } else if (field.has(w)) {
      matched.add(w);
    }
  }
  for (const alt of g.multi) {
    if (alt.quality > best && alt.tokens.every((t) => field.has(t))) {
      best = alt.quality;
      for (const t of alt.tokens) matched.add(t);
    }
  }
  return best;
}

interface Scored {
  doc: Doc;
  score: number;
  matchedGroups: number;
  matched: Set<string>;
}

function scoreDoc(doc: Doc, groups: Group[], phrase: string): Scored {
  const matched = new Set<string>();
  let score = 0;
  let matchedGroups = 0;
  let titleGroups = 0;
  // The query's most telling word ("groupby" in "pandas groupby"): a title that has it is the closer match.
  const required = groups.filter((g) => !g.soft);
  const keyGroup = required.length > 1 ? required.reduce((a, b) => (b.weight > a.weight ? b : a)) : undefined;
  for (const g of groups) {
    let best = 0;
    let inTitle = false;
    for (const f of FIELDS) {
      const q = matchField(g, doc.fields[f], matched) * WEIGHT[f];
      if (q > best) best = q;
      if (f === "title" && q > 0) inTitle = true;
    }
    if (g === keyGroup && inTitle) score += 5;
    if (g.soft) {
      score += best * 0.3 * g.weight;
    } else if (best > 0) {
      score += best * g.weight;
      matchedGroups++;
      if (inTitle) titleGroups++;
    }
  }
  if (required.length > 1 && titleGroups === required.length) score += 6;
  if (phrase.length >= 3 && phrase.includes(" ") === false ? phrase.length >= 4 : phrase.length >= 3) {
    if (doc.phrase.title === phrase) score += 20;
    else if (doc.phrase.title.includes(phrase)) score += 12;
    else if (doc.phrase.covers.includes(phrase)) score += 6;
    else if (doc.phrase.cards.includes(phrase)) score += 4;
    else if (doc.phrase.brief.includes(phrase)) score += 2;
  }
  return { doc, score: score * doc.boost, matchedGroups, matched };
}

/* ---------------- snippets and highlights ---------------- */

/** Split text into runs, marking the words whose stem matched. */
export function highlight(text: string, matched: Set<string>): TextPart[] {
  const parts: TextPart[] = [];
  const push = (t: string, hit: boolean) => {
    if (!t) return;
    const last = parts[parts.length - 1];
    if (last && last.hit === hit) last.text += t;
    else parts.push({ text: t, hit });
  };
  const re = /[A-Za-z0-9]+/g;
  let at = 0;
  for (let m = re.exec(text); m !== null; m = re.exec(text)) {
    push(text.slice(at, m.index), false);
    const w = m[0].toLowerCase();
    push(m[0], matched.has(stem(w)) || matched.has(w));
    at = m.index + m[0].length;
  }
  push(text.slice(at), false);
  return parts;
}

function hitCount(text: string, matched: Set<string>): number {
  const found = new Set<string>();
  for (const w of tokenize(text)) {
    const s = stem(w);
    if (matched.has(s)) found.add(s);
    else if (matched.has(w)) found.add(w);
  }
  return found.size;
}

const SNIPPET_MAX = 150;

/** Cut a line to about SNIPPET_MAX characters around its first matched word. */
function clip(text: string, matched: Set<string>): string {
  if (text.length <= SNIPPET_MAX) return text;
  const re = /[A-Za-z0-9]+/g;
  let first = 0;
  for (let m = re.exec(text); m !== null; m = re.exec(text)) {
    const w = m[0].toLowerCase();
    if (matched.has(stem(w)) || matched.has(w)) {
      first = m.index;
      break;
    }
  }
  let start = Math.max(0, first - 50);
  if (start > 0) {
    const space = text.indexOf(" ", start);
    start = space >= 0 && space < first ? space + 1 : start;
  }
  let end = Math.min(text.length, start + SNIPPET_MAX);
  if (end < text.length) {
    const space = text.lastIndexOf(" ", end);
    if (space > start + 40) end = space;
  }
  return `${start > 0 ? "…" : ""}${text.slice(start, end).trim()}${end < text.length ? "…" : ""}`;
}

function snippetFor(doc: Doc, matched: Set<string>): string {
  let best = "";
  let bestCount = 0;
  for (const line of doc.snippetLines) {
    const n = hitCount(line, matched);
    if (n > bestCount) {
      best = line;
      bestCount = n;
    }
  }
  return clip(plain(best || doc.fallbackSnippet), matched);
}

/* ---------------- search ---------------- */

/**
 * Search every topic and lesson. Results are ranked, at most `limit` (default 20, max 100), and carry
 * only what the topic page shows anyway.
 */
export function searchTopics(q: string, opts: SearchOptions = {}): SearchHit[] {
  const lang = contentLang();
  const hits = searchIn(getIndex(lang), q, opts);
  if (lang === "en") return hits;
  // Hindi: also try the English text (a learner may type an English phrase the Hindi notes reword),
  // and show those hits with their Hindi title and line.
  const limit = Math.max(1, Math.min(100, Math.floor(opts.limit ?? 20)));
  if (hits.length >= limit) return hits;
  const local = new Map(getIndex(lang).docs.map((d) => [`${d.kind}:${d.id}`, d]));
  const seen = new Set(hits.map((h) => `${h.kind}:${h.topicId}`));
  const extra = searchIn(getIndex("en"), q, opts)
    .filter((h) => !seen.has(`${h.kind}:${h.topicId}`))
    .flatMap((h): SearchHit[] => {
      const d = local.get(`${h.kind}:${h.topicId}`);
      if (!d) return [];
      return [{ ...h, title: d.title, trackTitle: d.trackTitle, stageTitle: d.stageTitle, snippet: d.fallbackSnippet, titleParts: [{ text: d.title, hit: false }], snippetParts: [{ text: d.fallbackSnippet, hit: false }] }];
    });
  return [...hits, ...extra].slice(0, limit);
}

function searchIn(idx: Index, q: string, opts: SearchOptions): SearchHit[] {
  const query = q.slice(0, 100);
  if (!query.trim()) return [];
  const groups = parseQuery(query, idx);
  const required = groups.filter((g) => !g.soft).length;
  if (required === 0) return [];
  const limit = Math.max(1, Math.min(100, Math.floor(opts.limit ?? 20)));
  const phrase = norm(query);
  const docs = opts.track ? idx.docs.filter((d) => d.trackId === opts.track) : idx.docs;

  const scored = docs.map((d) => scoreDoc(d, groups, phrase)).filter((s) => s.score > 0);
  let kept = scored.filter((s) => s.matchedGroups === required);
  // Nothing has every word: fall back to the best partial matches.
  if (kept.length === 0 && required > 1) {
    kept = scored
      .filter((s) => s.matchedGroups > 0)
      .map((s) => ({ ...s, score: s.score * (s.matchedGroups / required) }));
  }

  kept.sort((a, b) => b.score - a.score || a.doc.rank - b.doc.rank);

  return kept.slice(0, limit).map(({ doc, score, matched }) => {
    const snippet = snippetFor(doc, matched);
    return {
      kind: doc.kind,
      topicId: doc.id,
      title: doc.title,
      trackId: doc.trackId,
      trackTitle: doc.trackTitle,
      stageTitle: doc.stageTitle,
      snippet,
      href: doc.href,
      titleParts: highlight(doc.title, matched),
      snippetParts: highlight(snippet, matched),
      score: Math.round(score * 100) / 100,
    };
  });
}

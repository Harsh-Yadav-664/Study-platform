import type { FieldRule } from "./fields";

/** FNV-1a, 32 bit, as 8 hex digits: ties a translation to the exact English it was made from. */
export function textHash(s: string): string {
  let h = 0x811c9dc5;
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 0x01000193);
  }
  return (h >>> 0).toString(16).padStart(8, "0");
}

const FENCE = /^[ \t]*```[^\n]*\n[\s\S]*?^[ \t]*```[ \t]*$/gm;
const INLINE = /`[^`\n]+`/g;
const DEVANAGARI = /[\u0900-\u097F]/;

function prose(s: string): boolean {
  const words = s.replace(/`[^`]*`/g, " ").match(/[A-Za-z]{2,}/g) ?? [];
  return words.length >= 3;
}

const STOPWORDS = /\b(the|and|is|are|of|to|for|with|that|this|it|you|your|when|what|which|not|but|from|has|have|on|in|at|by|be|can|will|an?)\b/i;

/** Code, names or values (no ordinary English sentence words): fine to leave exactly as in English. */
function looksLikeCode(s: string): boolean {
  const t = s.replace(/`[^`]*`/g, " ");
  if (!STOPWORDS.test(t)) return true;
  // One line of source code, like `List<int> a = new ArrayList<>();`: punctuation that prose never has,
  // and no run of four plain words in a row (an English sentence always has one).
  const line = t.replace(/\/\/.*$/, "").replace(/"[^"]*"|'[^']*'/g, " ");
  const codeShape = /[;{}]|->|::|==|\w\(|\w\[|<\w*>/.test(line) && !s.includes("\n");
  return codeShape && !/[A-Za-z]+ [A-Za-z]+ [A-Za-z]+ [A-Za-z]+/.test(line);
}

function counts(list: string[]): Map<string, number> {
  const m = new Map<string, number>();
  for (const x of list) m.set(x, (m.get(x) ?? 0) + 1);
  return m;
}

/**
 * Problems with one Hindi string against its English source, empty when it is fine.
 * Code must survive untouched: fenced blocks identical and in order, the same `inline code`.
 */
export function translationProblems(en: string, hi: string, rule: FieldRule = {}): string[] {
  const out: string[] = [];
  if (!hi.trim()) return ["empty"];
  const enFences = en.match(FENCE) ?? [];
  const hiFences = hi.match(FENCE) ?? [];
  if (enFences.length !== hiFences.length || enFences.some((f, i) => f !== hiFences[i]))
    out.push("fenced code changed, missing or reordered");
  const enInline = counts((en.replace(FENCE, "").match(INLINE) ?? []));
  const hiInline = counts((hi.replace(FENCE, "").match(INLINE) ?? []));
  const missing = [...enInline].filter(([s, n]) => (hiInline.get(s) ?? 0) < n).map(([s]) => s);
  const extra = [...hiInline].filter(([s, n]) => (enInline.get(s) ?? 0) < n).map(([s]) => s);
  if (missing.length) out.push(`inline code missing: ${missing.slice(0, 4).join(" ")}`);
  if (extra.length) out.push(`inline code added or changed: ${extra.slice(0, 4).join(" ")}`);
  if (prose(en) && !DEVANAGARI.test(hi) && !(hi.trim() === en.trim() && looksLikeCode(en))) out.push("no Hindi text");
  if (/\[\[CODE\d+\]\]/.test(hi)) out.push("code placeholder left in");
  if (rule.max !== undefined && hi.length > rule.max) out.push(`longer than ${rule.max} characters (${hi.length})`);
  if (rule.min !== undefined && hi.length < rule.min) out.push(`shorter than ${rule.min} characters`);
  return out;
}

/** Fenced code blocks swapped for [[CODEn]] so a translator never touches them. */
export function protectFences(md: string): { text: string; blocks: string[] } {
  const blocks: string[] = [];
  const text = md.replace(FENCE, (b) => {
    blocks.push(b);
    return `[[CODE${blocks.length}]]`;
  });
  return { text, blocks };
}

export function restoreFences(text: string, blocks: string[]): string {
  return text.replace(/\[\[CODE(\d+)\]\]/g, (whole, n: string) => blocks[Number(n) - 1] ?? whole);
}

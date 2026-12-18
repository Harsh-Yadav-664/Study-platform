/**
 * Prompt and checks for the on-demand Hindi translation of a roadmap topic.
 * Code blocks never reach the model: they are swapped for [[CODE_n]] lines and put back afterwards.
 * Pure, so it is unit-tested without a model.
 */

export const TRANSLATE_HINDI_SYSTEM_PROMPT = `You translate lesson text from a coding course into Hindi for students in India.

How to write:
1. Natural spoken Hindi in Devanagari, the way a good Indian teacher explains to a student in class. Simple everyday words, not formal or bookish Hindi. Address the reader as "आप".
2. Keep technical terms in English, in Latin letters, as they are: list, dictionary, tuple, function, loop, variable, string, class, object, model, dataset, feature, training, overfitting, and every name of a library, tool, language or company.
3. Never translate or change anything inside backticks. Copy every \`backtick span\` exactly, character for character, with its backticks.
4. Lines like [[CODE_1]] stand for code. Copy each one exactly, on its own line, in the same place.
5. Keep the markdown structure: the same headings (#), list items (-), numbered items, **bold** and line breaks. Translate the words inside them.
6. Numbers, outputs and error names (TypeError, None, True) stay as they are.
7. Do not add, drop or summarise anything. No preface, no notes. Reply with the translated markdown only.`;

export function buildTranslatePrompt(title: string, chunk: string): string {
  return `Topic: ${title.slice(0, 120)}\n\nTranslate this part of the lesson:\n\n${chunk}`;
}

const FENCE_RE = /^([ \t]*)(`{3,}|~{3,})[^\n]*\n[\s\S]*?\n[ \t]*\2[ \t]*$/gm;
const PLACEHOLDER_RE = /\[\[CODE_(\d+)\]\]/g;

/** Swaps each fenced code block for a [[CODE_n]] line. */
export function protectCodeBlocks(md: string): { text: string; blocks: string[] } {
  const blocks: string[] = [];
  const text = md.replace(/\r\n?/g, "\n").replace(FENCE_RE, (block, indent: string) => {
    blocks.push(block.slice(indent.length));
    return `${indent}[[CODE_${blocks.length}]]`;
  });
  return { text, blocks };
}

/** Puts the code blocks back where their placeholders are. */
export function restoreCodeBlocks(text: string, blocks: string[]): string {
  return text.replace(PLACEHOLDER_RE, (whole, n: string) => blocks[Number(n) - 1] ?? whole);
}

/** Inline code spans, sorted, so two texts can be compared as multisets. */
export function inlineCodeSpans(md: string): string[] {
  return [...md.matchAll(/`([^`\n]+)`/g)].map((m) => m[1]).sort();
}

function placeholders(text: string): string[] {
  return [...text.matchAll(PLACEHOLDER_RE)].map((m) => m[1]).sort();
}

/** Splits markdown (with code already swapped out) into parts of at most ~maxChars, at blank lines, preferring headings. */
export function chunkMarkdown(md: string, maxChars = 900): string[] {
  const blocks = md.split(/\n{2,}/).map((b) => b.replace(/\s+$/, "")).filter((b) => b.trim());
  const chunks: string[] = [];
  let cur = "";
  for (const block of blocks) {
    const startsSection = /^#{1,6}\s/.test(block);
    const tooBig = cur.length + block.length + 2 > maxChars;
    if (cur && (tooBig || (startsSection && cur.length > maxChars / 2))) {
      chunks.push(cur);
      cur = "";
    }
    cur = cur ? `${cur}\n\n${block}` : block;
  }
  if (cur) chunks.push(cur);
  return chunks;
}

/** A reply wrapped in a ```markdown fence: take the inside. */
function unwrap(reply: string): string {
  const m = /^```[a-z]*\n([\s\S]*?)\n```\s*$/i.exec(reply.trim());
  return (m ? m[1] : reply).trim();
}

export type TranslationCheck = { ok: true; text: string } | { ok: false; reason: string };

/**
 * Accepts a reply only if it kept every code placeholder and every inline code span exactly,
 * added no code of its own, is in Devanagari and isn't cut short.
 */
export function checkTranslation(source: string, reply: string): TranslationCheck {
  const text = unwrap(reply);
  if (/```|~~~/.test(text)) return { ok: false, reason: "added a code fence" };
  if (placeholders(source).join(",") !== placeholders(text).join(",")) return { ok: false, reason: "code placeholders changed" };
  const a = inlineCodeSpans(source);
  const b = inlineCodeSpans(text);
  if (a.length !== b.length || a.some((s, i) => s !== b[i])) return { ok: false, reason: "inline code changed" };
  const devanagari = (text.match(/[\u0900-\u097F]/g) ?? []).length;
  const words = source.replace(PLACEHOLDER_RE, "").replace(/`[^`\n]+`/g, "");
  if (/[A-Za-z]{3}/.test(words) && devanagari < Math.min(20, words.length / 10)) return { ok: false, reason: "not in Hindi" };
  if (text.replace(PLACEHOLDER_RE, "").length < words.length * 0.45) return { ok: false, reason: "looks cut short" };
  return { ok: true, text };
}

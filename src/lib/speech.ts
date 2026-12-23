/**
 * Read-aloud text preparation: turns lesson markdown into short spoken segments,
 * read the way a person reads a lesson out loud. Pure, no browser APIs (see ReadAloud.tsx for those).
 */

export type SpeechLang = "en" | "hi";
export type CodeMode = "skip" | "mention";

export interface SpeechSegment {
  text: string;
  /** Silence after this segment, in ms */
  pauseAfterMs: number;
  kind: "heading" | "item" | "text" | "code";
}

export interface SpeechOptions {
  codeMode?: CodeMode;
  lang?: SpeechLang;
  /** Longest segment, in characters. Chrome and Android cut long utterances, so keep it short. */
  maxChars?: number;
}

export const PAUSE = {
  sentence: 160,
  item: 320,
  paragraph: 480,
  heading: 700,
  code: 520,
} as const;

/** Chrome (and Android) stop long utterances, so long sentences are split near this length. */
export const MAX_SEGMENT_CHARS = 220;

const CODE_LINE: Record<SpeechLang, string[]> = {
  en: ["There's a code example here, have a look at it.", "Another code example here. Take a look.", "Here's some code. Have a look at it."],
  hi: ["यहाँ एक code example है, उसे एक बार देख लीजिए।", "यहाँ एक और code example है, उसे देख लीजिए।", "यहाँ कुछ code है, एक नज़र डाल लीजिए।"],
};

/* ------------------------------------------------------------------ */
/* words: abbreviations, acronyms and names, said the way a teacher says them */
/* ------------------------------------------------------------------ */

/** Whole-word, case-sensitive replacements. A trailing "s" plural is handled too. */
const SAY_AS: Record<string, string> = {
  AI: "A I",
  ML: "M L",
  SQL: "sequel",
  API: "A P I",
  CSV: "C S V",
  JSON: "jason",
  NumPy: "num pie",
  Numpy: "num pie",
  numpy: "num pie",
  SciPy: "sigh pie",
  scipy: "sigh pie",
  PyTorch: "pie torch",
  PyPI: "pie P I",
  Matplotlib: "mat plot lib",
  matplotlib: "mat plot lib",
  sklearn: "S K learn",
  "scikit-learn": "sci kit learn",
  LLM: "L L M",
  GPU: "G P U",
  CPU: "C P U",
  NLP: "N L P",
  URL: "U R L",
  HTML: "H T M L",
  CSS: "C S S",
  CLI: "C L I",
  IDE: "I D E",
  OOP: "O O P",
  DSA: "D S A",
  RAM: "ram",
  KNN: "K N N",
  SVM: "S V M",
  PCA: "P C A",
  CNN: "C N N",
  RNN: "R N N",
  GPT: "G P T",
  ROC: "R O C",
  AUC: "A U C",
  MSE: "M S E",
  RMSE: "R M S E",
  MAE: "M A E",
  EDA: "E D A",
  ETL: "E T L",
  "TF-IDF": "T F I D F",
  PDF: "P D F",
  UI: "U I",
  UX: "U X",
  JD: "J D",
  OS: "O S",
  REST: "rest",
  HTTP: "H T T P",
  CRUD: "crud",
  GIL: "gill",
};

/** Names inside code, read the way people say them. */
const CODE_NAMES: Record<string, string> = {
  str: "string",
  kwargs: "keyword args",
  NaN: "nan",
  sklearn: "S K learn",
  elif: "else if",
  def: "def",
  init: "init",
  len: "len",
  NumPy: "num pie",
  numpy: "num pie",
};

/** Abbreviations that end with a dot but don't end a sentence. Lower case, without the final dot. */
const NO_BREAK_ABBR = new Set(["e.g", "i.e", "etc", "vs", "mr", "mrs", "ms", "dr", "prof", "approx", "fig", "eq", "cf", "al"]);

const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
const SAY_AS_RE = new RegExp(
  `(?<![\\w-])(${Object.keys(SAY_AS)
    .sort((a, b) => b.length - a.length)
    .map(escapeRe)
    .join("|")})(s?)(?![\\w-])`,
  "g"
);

function sayWords(text: string): string {
  return text.replace(SAY_AS_RE, (_, word: string, plural: string) => SAY_AS[word] + plural);
}

/** "O(n log n)" -> "O of n log n", "n^2" / "n²" -> "n squared". */
function sayMath(text: string): string {
  return text
    .replace(/\bO\(([^()]{1,24})\)/g, (_, inner: string) => `O of ${sayPowers(inner).replace(/\*/g, " times ")}`)
    .replace(/[≈]/g, " about ")
    .replace(/≠/g, " is not equal to ")
    .replace(/≤/g, " less than or equal to ")
    .replace(/≥/g, " greater than or equal to ")
    .replace(/×/g, " times ")
    .replace(/÷/g, " divided by ")
    .replace(/±/g, " plus or minus ")
    .replace(/(\d)\s?%/g, "$1 percent")
    .replace(/(\d)\s?–\s?(\d)/g, "$1 to $2")
    .replace(/(?<![\d-])(\d{1,3})-(\d{1,3})(?![\d-])/g, "$1 to $2")
    .replace(/\s>=\s/g, " greater than or equal to ")
    .replace(/\s<=\s/g, " less than or equal to ")
    .replace(/\s>\s/g, " greater than ")
    .replace(/\s<\s/g, " less than ")
    .replace(/\s&\s/g, " and ");
}

function sayPowers(text: string): string {
  return text
    .replace(/\^\s?2\b|²/g, " squared")
    .replace(/\^\s?3\b|³/g, " cubed")
    .replace(/\^\s?(\w+)/g, " to the power $1");
}

/* ------------------------------------------------------------------ */
/* inline code, read aloud */
/* ------------------------------------------------------------------ */

/** One identifier: "__init__" -> "dunder init", "snake_case_name" -> "snake case name", "DataFrame" -> "Data Frame". */
export function sayIdentifier(id: string): string {
  if (CODE_NAMES[id]) return CODE_NAMES[id];
  if (SAY_AS[id]) return SAY_AS[id];
  const dunder = /^__(\w+?)__$/.exec(id);
  if (dunder) return `dunder ${sayIdentifier(dunder[1])}`;
  const words = id
    .replace(/^_+|_+$/g, "")
    .split(/_+/)
    .flatMap((part) =>
      part
        .replace(/([a-z0-9])([A-Z])/g, "$1 $2")
        .replace(/([A-Z]+)([A-Z][a-z])/g, "$1 $2")
        .split(" ")
    )
    .filter(Boolean)
    .map((w) => CODE_NAMES[w] ?? SAY_AS[w] ?? w);
  return words.join(" ");
}

type Tok = { kind: "id" | "num" | "str" | "op" | "ws"; v: string };

const TOKEN_RE =
  /(\s+)|("(?:[^"\\]|\\.)*"|'(?:[^'\\]|\\.)*')|(\d+(?:\.\d+)?(?:e-?\d+)?)|([A-Za-z_][A-Za-z0-9_]*)|(\*\*=|\/\/=|->|==|!=|<=|>=|\/\/|\*\*|\+=|-=|\*=|\/=|%=|:=|[+\-*/%<>=.,:;()[\]{}@^#!&|~?\\'"`$])/g;

function tokenize(code: string): Tok[] {
  const toks: Tok[] = [];
  for (const m of code.matchAll(TOKEN_RE)) {
    if (m[1]) toks.push({ kind: "ws", v: m[1] });
    else if (m[2]) toks.push({ kind: "str", v: m[2].slice(1, -1) });
    else if (m[3]) toks.push({ kind: "num", v: m[3] });
    else if (m[4]) toks.push({ kind: "id", v: m[4] });
    else if (m[5]) toks.push({ kind: "op", v: m[5] });
  }
  return toks;
}

const BINARY_OPS: Record<string, string> = {
  "==": "is equal to",
  "!=": "is not equal to",
  "<=": "less than or equal to",
  ">=": "greater than or equal to",
  "<": "less than",
  ">": "greater than",
  "->": "returns",
  "**": "to the power",
  "//": "floor divide",
  "%": "mod",
  "+": "plus",
  "-": "minus",
  "*": "times",
  "/": "divided by",
  "=": "equals",
  "+=": "plus equals",
  "-=": "minus equals",
  "*=": "times equals",
  "/=": "divided by equals",
  "//=": "floor divide equals",
  "**=": "power equals",
  "%=": "mod equals",
  ":=": "walrus",
  "^": "to the power",
  "&": "and",
  "|": "or",
  "~": "not",
};

/** An operator on its own, named rather than read as an action. */
const LONE_OPS: Record<string, string> = {
  "/": "slash",
  "//": "double slash",
  "*": "star",
  "**": "double star",
  "...": "ellipsis",
  "->": "arrow",
  "=": "equals sign",
  "#": "hash",
  "@": "at sign",
  ":": "colon",
};

const KEYWORDS = new Set(["and", "or", "not", "in", "is", "if", "elif", "else", "return", "for", "while", "lambda", "yield", "with", "as", "assert", "del", "from", "import", "raise", "await", "async"]);

/** A slice like "[1:3]" or "[::-1]" in words. */
function saySlice(inner: string): string | null {
  const m = /^\s*(-?\w*)\s*:\s*(-?\w*)\s*(?::\s*(-?\w*)\s*)?$/.exec(inner);
  if (!m) return null;
  const [, start, end, step] = m;
  const num = (s: string) => (s.startsWith("-") ? `minus ${s.slice(1)}` : sayIdentifier(s));
  if (!start && !end && step === "-1") return "reversed";
  let out: string;
  if (start && end) out = `from ${num(start)} to ${num(end)}`;
  else if (start) out = `from ${num(start)} on`;
  else if (end) out = `up to ${num(end)}`;
  else out = "all of it";
  if (step && step !== "1") out += `, every ${num(step)}`;
  return out;
}

/**
 * Inline code read the way a teacher says it:
 * `len(x)` -> "len of x", `df.head()` -> "D F dot head", `a != b` -> "a is not equal to b", `[]` -> "empty list".
 */
export function speakCode(code: string): string {
  const c = code.trim();
  const literal: Record<string, string> = {
    "[]": "empty list",
    "{}": "empty dict",
    "()": "empty tuple",
    '""': "empty string",
    "''": "empty string",
    "set()": "empty set",
    "dict()": "empty dict",
    "list()": "empty list",
  };
  if (literal[c]) return literal[c];
  if (LONE_OPS[c]) return LONE_OPS[c];
  if (/^O\(.+\)$/.test(c)) return sayMath(c).trim();

  // Slices first, so their colons don't read as anything else.
  const sliced = c.replace(/\[([^[\]]*:[^[\]]*)\]/g, (whole, inner: string) => {
    const said = saySlice(inner);
    return said ? ` ${said} ` : whole;
  });
  const toks = tokenize(sayPowers(sliced));
  const out: string[] = [];
  let prev: Tok | null = null; // previous non-space token
  for (let i = 0; i < toks.length; i++) {
    const tok = toks[i];
    if (tok.kind === "ws") continue;
    const next = toks.slice(i + 1).find((t) => t.kind !== "ws") ?? null;
    const spaceBefore = i > 0 && toks[i - 1].kind === "ws";
    const spaceAfter = i + 1 < toks.length && toks[i + 1].kind === "ws";
    const prevIsValue = prev !== null && ((prev.kind === "id" && !KEYWORDS.has(prev.v)) || prev.kind === "num" || prev.kind === "str" || prev.v === ")" || prev.v === "]" || prev.v === "}");

    if (tok.kind === "id") out.push(sayIdentifier(tok.v));
    else if (tok.kind === "num") out.push(tok.v);
    else if (tok.kind === "str") out.push(tok.v.trim() ? tok.v.replace(/[{}[\]()<>\\%$]/g, " ") : "empty string");
    else {
      const v = tok.v;
      if (v === "(") {
        if (prev?.kind === "id" && !KEYWORDS.has(prev.v) && next && next.v !== ")") out.push("of");
      } else if (v === ")" || v === "}" || v === ";" || v === "#" || v === "\\" || v === "`" || v === "$" || v === "?" || v === "'" || v === '"') {
        // not said
      } else if (v === "[") {
        if (next?.v === "]") out.push("empty list");
        else out.push(prevIsValue ? "at" : "list");
      } else if (v === "]") {
        // closes an index or a list
      } else if (v === "{") {
        out.push(next?.v === "}" ? "empty dict" : "dict");
      } else if (v === ".") {
        out.push("dot");
      } else if (v === ",") {
        out.push(",");
      } else if (v === ":") {
        out.push(",");
      } else if (v === "@") {
        out.push("at");
      } else if (v === "!") {
        out.push("not");
      } else if ((v === "*" || v === "**") && !prevIsValue && next?.kind === "id") {
        out.push(v === "*" ? "star" : "double star");
      } else if (v === "-" && !prevIsValue) {
        out.push("minus");
      } else if (v === "-" && !spaceBefore && !spaceAfter && prev?.kind === "id" && next?.kind === "id") {
        // a hyphen inside a name, like scikit-learn
      } else if (BINARY_OPS[v]) {
        out.push(BINARY_OPS[v]);
      }
    }
    prev = tok;
  }
  return out
    .join(" ")
    .replace(/\s+,/g, ",")
    .replace(/,(\s*,)+/g, ",")
    .replace(/^,\s*|,\s*$/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

/* ------------------------------------------------------------------ */
/* prose clean-up */
/* ------------------------------------------------------------------ */

const EMOJI_RE = /[\p{Extended_Pictographic}\u{1F1E6}-\u{1F1FF}\u{1F3FB}-\u{1F3FF}\u200D\uFE0F\u20E3]/gu;
const DECOR_RE = /[•·●○◦▪▫■□◆◇▶▸►▹◀◂★☆✓✔✗✘✕✖❌❗❓❤♥※¶§†‡〃│┃├└┌┐┘┤┬┴┼─━═║╔╗╚╝▲△▼▽]/gu;
const ARROW_RE = /\s*(?:→|⟶|⇒|=>|->|←|⟵|⇐|↔|⇔|↑|↓)\s*/g;

/** Code placeholder that survives the clean-up (private-use characters never appear in lessons). */
const PH = (n: number) => `\uE000${n}\uE001`;
const PH_RE = /\uE000(\d+)\uE001/g;

/** Inline markdown to plain spoken words. */
export function speakInline(md: string): string {
  const codes: string[] = [];
  let s = md
    // images and diagram markup go first, so their alt text isn't read
    .replace(/!\[[^\]]*\]\([^)]*\)/g, " ")
    .replace(/!\[[^\]]*\]\[[^\]]*\]/g, " ")
    // inline code is read on its own terms
    .replace(/(`+)([^`]+?)\1/g, (_, __: string, code: string) => {
      codes.push(speakCode(code));
      return ` ${PH(codes.length - 1)} `;
    })
    // links read as their text
    .replace(/\[([^\]]+)\]\((?:[^()]|\([^)]*\))*\)/g, "$1")
    .replace(/\[([^\]]+)\]\[[^\]]*\]/g, "$1")
    .replace(/<https?:\/\/[^>]+>/g, " ")
    // footnote markers
    .replace(/\[\^[^\]]+\]/g, "")
    // HTML tags and entities
    .replace(/<\/?[a-zA-Z][^>]*>/g, " ")
    .replace(/&nbsp;/g, " ")
    .replace(/&amp;/g, " and ")
    .replace(/&[a-z]+;|&#\d+;/g, " ")
    // bare URLs and emails
    .replace(/\b(?:https?:\/\/|www\.)[^\s)]*[^\s).,;:!?'"]/g, " ")
    .replace(/\b[\w.+-]+@[\w-]+\.[\w.]+\b/g, " ")
    // task boxes
    .replace(/^\s*\[[ xX]\]\s+/, "")
    // emphasis markers
    .replace(/\*\*([^*]+)\*\*/g, "$1")
    .replace(/__([^_]+)__/g, "$1")
    .replace(/(^|[\s(])\*([^*\s][^*]*?)\*(?=[\s).,;:!?]|$)/g, "$1$2")
    .replace(/(^|[\s(])_([^_\s][^_]*?)_(?=[\s).,;:!?]|$)/g, "$1$2")
    .replace(/~~([^~]+)~~/g, "$1");

  s = sayMath(sayPowers(s));
  s = s
    .replace(EMOJI_RE, "")
    .replace(DECOR_RE, " ")
    .replace(ARROW_RE, ", ")
    .replace(/\s+[—–]\s+|—/g, ", ")
    .replace(/[*_#>|~`]+/g, " ")
    // "train/test" -> "train test", "and/or" -> "and or"
    .replace(/(\p{L})\/(\p{L})/gu, "$1 $2")
    // "(an aside)" reads as a small pause either side
    .replace(/\s*\(([^()]*)\)/g, (_, inner: string) => (inner.trim() ? `, ${inner.trim()},` : ""))
    .replace(/[[\]{}]/g, " ");

  s = s
    .replace(/\be\.g\.,?/gi, "for example,")
    .replace(/\bi\.e\.,?/gi, "that is,")
    .replace(/\betc\.(?=\s*$)/gi, "and so on.")
    .replace(/\betc\.?/gi, "and so on")
    .replace(/\bvs\.?(?=\s)/gi, "versus")
    .replace(/\bapprox\.(?=\s)/gi, "about");
  s = sayWords(s);

  s = s.replace(PH_RE, (_, n: string) => codes[Number(n)] ?? "");
  return tidy(s);
}

/** Commas, spaces and stray punctuation after the clean-up. */
function tidy(s: string): string {
  return s
    .replace(/\s+/g, " ")
    .replace(/\s+([,.;:!?।])/g, "$1")
    .replace(/([,;:])(?:\s*[,;:])+/g, "$1")
    .replace(/,(\s*[.!?।])/g, "$1")
    .replace(/([.!?।])\s*,/g, "$1")
    .replace(/^[\s,;:.]+/, "")
    .replace(/[\s,;]+$/, "")
    .trim();
}

/* ------------------------------------------------------------------ */
/* sentences */
/* ------------------------------------------------------------------ */

/**
 * Splits text into sentences without breaking on "e.g.", "Mr.", decimals or "df.head()".
 * Sentences longer than maxChars are split again at a comma or semicolon, because Chrome stops long utterances.
 */
export function splitSentences(text: string, maxChars = MAX_SEGMENT_CHARS): string[] {
  const out: string[] = [];
  const re = /([.!?।]+)(["'”’)\]]*)\s+/g;
  let start = 0;
  let m: RegExpExecArray | null;
  while ((m = re.exec(text))) {
    const end = m.index + m[1].length + m[2].length;
    const before = text.slice(start, m.index);
    const lastWord = (/(\S+)$/.exec(before)?.[1] ?? "").toLowerCase();
    const nextChar = text[re.lastIndex] ?? "";
    const isAbbr = m[1] === "." && (NO_BREAK_ABBR.has(lastWord) || NO_BREAK_ABBR.has(lastWord.replace(/^\(/, "")) || /^[a-z]$/i.test(lastWord) || /^(?:[a-z]\.)+[a-z]$/i.test(lastWord));
    const continues = /[a-z]/.test(nextChar);
    if (isAbbr || continues) continue;
    out.push(text.slice(start, end).trim());
    start = re.lastIndex;
  }
  const tail = text.slice(start).trim();
  if (tail) out.push(tail);
  return out.filter(Boolean).flatMap((s) => splitLong(s, maxChars));
}

/** Splits one long sentence at the last comma, semicolon or colon before the limit (else at a space). */
function splitLong(sentence: string, maxChars: number): string[] {
  const parts: string[] = [];
  let rest = sentence.trim();
  while (rest.length > maxChars) {
    const window = rest.slice(0, maxChars);
    const floor = Math.floor(maxChars * 0.35);
    let cut = -1;
    for (const mark of ["; ", ": ", ", ", " — ", " - "]) {
      const at = window.lastIndexOf(mark);
      if (at >= floor) {
        cut = at + mark.trimEnd().length;
        break;
      }
    }
    if (cut < 0) {
      const space = window.lastIndexOf(" ");
      cut = space >= floor ? space : maxChars;
    }
    parts.push(rest.slice(0, cut).trim());
    rest = rest.slice(cut).trim();
  }
  if (rest) parts.push(rest);
  return parts;
}

/* ------------------------------------------------------------------ */
/* markdown to segments */
/* ------------------------------------------------------------------ */

const TABLE_SEP = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;

function isTableLine(line: string, nextLine: string | undefined): boolean {
  const t = line.trim();
  if (TABLE_SEP.test(t) && t.includes("-")) return true;
  if (t.startsWith("|") && t.length > 1) return true;
  // "a | b | c" header followed by a separator row
  return t.includes("|") && nextLine !== undefined && TABLE_SEP.test(nextLine.trim()) && nextLine.includes("-");
}

/**
 * Lesson markdown to spoken segments: one per sentence, with longer pauses after headings,
 * list items and paragraphs. Code blocks, tables, images, URLs, HTML, emoji and markdown syntax are not read.
 */
export function markdownToSpeech(md: string, opts: SpeechOptions = {}): SpeechSegment[] {
  const codeMode = opts.codeMode ?? "mention";
  const lang = opts.lang ?? "en";
  const maxChars = opts.maxChars ?? MAX_SEGMENT_CHARS;
  const segs: SpeechSegment[] = [];
  let codeCount = 0;

  const push = (raw: string, kind: SpeechSegment["kind"], endPause: number) => {
    const spoken = speakInline(raw);
    if (!/[\p{L}\p{N}]/u.test(spoken)) return;
    const sentences = kind === "heading" ? splitLong(spoken, maxChars) : splitSentences(spoken, maxChars);
    sentences.forEach((s, i) => {
      if (!/[\p{L}\p{N}]/u.test(s)) return;
      segs.push({ text: s, kind, pauseAfterMs: i === sentences.length - 1 ? endPause : PAUSE.sentence });
    });
  };
  /** A heading after anything gets a breath before it too. */
  const breathBefore = (ms: number) => {
    const last = segs[segs.length - 1];
    if (last) last.pauseAfterMs = Math.max(last.pauseAfterMs, ms);
  };

  const lines = md.replace(/\r\n?/g, "\n").split("\n");
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    const trimmed = line.trim();

    // fenced code
    const fence = /^(`{3,}|~{3,})/.exec(trimmed);
    if (fence) {
      i++;
      while (i < lines.length && !lines[i].trim().startsWith(fence[1])) i++;
      i++;
      if (codeMode === "mention") {
        const line = CODE_LINE[lang][codeCount % CODE_LINE[lang].length];
        breathBefore(PAUSE.paragraph);
        segs.push({ text: line, kind: "code", pauseAfterMs: PAUSE.code });
      }
      codeCount++;
      continue;
    }
    // HTML blocks and comments
    if (/^<!--/.test(trimmed)) {
      while (i < lines.length && !lines[i].includes("-->")) i++;
      i++;
      continue;
    }
    // tables
    if (isTableLine(line, lines[i + 1])) {
      while (i < lines.length && lines[i].trim() !== "" && (lines[i].includes("|") || TABLE_SEP.test(lines[i].trim()))) i++;
      continue;
    }
    // blank lines, rules, footnote definitions, link definitions, image-only lines
    if (
      trimmed === "" ||
      /^([-*_=])(\s*\1){2,}$/.test(trimmed) ||
      /^\[\^[^\]]+\]:/.test(trimmed) ||
      /^\[[^\]]+\]:\s*\S+/.test(trimmed) ||
      /^!\[[^\]]*\]\([^)]*\)$/.test(trimmed)
    ) {
      i++;
      continue;
    }
    // indented code (4 spaces) that isn't part of a list
    if (/^( {4}|\t)/.test(line) && !/^\s*([-*+] |\d+[.)] )/.test(line) && (i === 0 || lines[i - 1].trim() === "")) {
      while (i < lines.length && (/^( {4}|\t)/.test(lines[i]) || lines[i].trim() === "")) i++;
      if (codeMode === "mention") {
        breathBefore(PAUSE.paragraph);
        segs.push({ text: CODE_LINE[lang][codeCount % CODE_LINE[lang].length], kind: "code", pauseAfterMs: PAUSE.code });
      }
      codeCount++;
      continue;
    }
    // headings (ATX)
    const h = /^#{1,6}\s+(.*?)\s*#*\s*$/.exec(trimmed);
    if (h) {
      breathBefore(PAUSE.paragraph);
      push(h[1].replace(/[.:]$/, "") + ".", "heading", PAUSE.heading);
      i++;
      continue;
    }
    // list items (a continuation line joins its item)
    const li = /^\s*(?:[-*+]|\d+[.)])\s+(.*)$/.exec(line);
    if (li) {
      let item = li[1];
      i++;
      while (i < lines.length && lines[i].trim() !== "" && /^\s{2,}\S/.test(lines[i]) && !/^\s*(?:[-*+]|\d+[.)])\s+/.test(lines[i])) {
        item += " " + lines[i].trim();
        i++;
      }
      push(endWithStop(item), "item", PAUSE.item);
      continue;
    }
    // paragraph (blockquote markers dropped)
    const para: string[] = [];
    while (i < lines.length) {
      const l = lines[i];
      const t = l.trim();
      if (t === "" || /^(`{3,}|~{3,})/.test(t) || /^#{1,6}\s/.test(t) || /^\s*(?:[-*+]|\d+[.)])\s+/.test(l) || isTableLine(l, lines[i + 1])) break;
      para.push(t.replace(/^(>\s?)+/, ""));
      i++;
    }
    if (para.length === 0) {
      i++;
      continue;
    }
    // a heading written as a lone bold line reads like a heading
    const joined = para.join(" ");
    const boldTitle = /^\*\*([^*]+)\*\*:?$/.exec(joined);
    if (boldTitle) {
      breathBefore(PAUSE.paragraph);
      push(boldTitle[1].replace(/[.:]$/, "") + ".", "heading", PAUSE.heading);
    } else {
      push(joined, "text", PAUSE.paragraph);
    }
  }
  const last = segs[segs.length - 1];
  if (last) last.pauseAfterMs = 0;
  return segs;
}

/** A list item without end punctuation still gets a full stop, so the voice drops at its end. */
function endWithStop(item: string): string {
  const t = item.trim();
  return /[.!?।:;]$/.test(t) || /[.!?।]["')\]]$/.test(t) ? t : `${t}.`;
}

/* ------------------------------------------------------------------ */
/* voices */
/* ------------------------------------------------------------------ */

export interface VoiceLike {
  name: string;
  lang: string;
  voiceURI?: string;
  localService?: boolean;
  default?: boolean;
}

const NATURAL_HINTS: [RegExp, number][] = [
  [/natural/i, 30],
  [/neural/i, 30],
  [/premium/i, 26],
  [/enhanced/i, 22],
  [/online/i, 18],
  [/siri/i, 18],
  [/\bgoogle\b/i, 14],
  [/microsoft\s+(aria|jenny|neerja|prabhat|swara|madhur|sonia|ryan|guy|libby|ava|andrew|emma|brian)/i, 16],
];

const BAD_VOICE =
  /espeak|compact|\b(albert|bad news|bahh|bells|boing|bubbles|cellos|good news|jester|organ|pipe organ|superstar|trinoids|whisper|wobble|zarvox|deranged|hysterical|junior|ralph|fred|kathy|grandma|grandpa|eddy|flo|reed|rocko|sandy|shelley)\b/i;

/** "en_IN" (Android) -> "en-in". */
function normLang(tag: string): string {
  return tag.replace(/_/g, "-").toLowerCase();
}

function langRank(voiceLang: string, lang: SpeechLang): number {
  const v = normLang(voiceLang);
  if (lang === "hi") return v === "hi-in" ? 3 : v.startsWith("hi") ? 2 : -1;
  if (v === "en-in") return 4;
  if (v === "en-gb") return 3;
  if (v === "en-us") return 2;
  return v.startsWith("en") ? 1 : -1;
}

function qualityScore(name: string): number {
  return NATURAL_HINTS.reduce((sum, [re, pts]) => (re.test(name) ? sum + pts : sum), 0);
}

export interface RankedVoice<V extends VoiceLike> {
  voice: V;
  /** Sounds natural (neural, premium, online or a known good voice) */
  good: boolean;
}

/**
 * The voices for a language, best first. Natural-sounding voices come before plain ones and
 * robotic or novelty voices go last; inside each group, en-IN then en-GB then en-US (hi-IN for Hindi).
 */
export function rankVoices<V extends VoiceLike>(voices: readonly V[], lang: SpeechLang): RankedVoice<V>[] {
  return voices
    .map((voice) => {
      const rank = langRank(voice.lang, lang);
      const bad = BAD_VOICE.test(voice.name);
      const quality = qualityScore(voice.name);
      const tier = bad ? 0 : quality > 0 ? 2 : 1;
      return { voice, rank, tier, quality };
    })
    .filter((v) => v.rank >= 0)
    .sort((a, b) => b.tier - a.tier || b.rank - a.rank || b.quality - a.quality || Number(Boolean(b.voice.localService)) - Number(Boolean(a.voice.localService)) || a.voice.name.localeCompare(b.voice.name))
    .map(({ voice, tier }) => ({ voice, good: tier === 2 }));
}

/** The best voice for the language, or null when the device has none. */
export function pickVoice<V extends VoiceLike>(voices: readonly V[], lang: SpeechLang): V | null {
  return rankVoices(voices, lang)[0]?.voice ?? null;
}

/**
 * Which voice should read this text: Hindi only when the learner reads in Hindi and the text is
 * Hindi (a string not yet translated is read by an English voice, not mangled by a Hindi one).
 */
export function speechLangFor(text: string, uiLang: SpeechLang): SpeechLang {
  if (uiLang !== "hi") return "en";
  const plain = text.replace(/```[\s\S]*?```/g, " ").replace(/`[^`]*`/g, " ");
  const deva = (plain.match(/[\u0900-\u097F]/g) ?? []).length;
  const latin = (plain.match(/[A-Za-z]/g) ?? []).length;
  return deva > 0 && deva >= latin * 0.25 ? "hi" : "en";
}

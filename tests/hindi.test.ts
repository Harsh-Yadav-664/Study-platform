import { describe, expect, it } from "vitest";
import { allTopicsRaw, getTopicRaw } from "@/content/roadmap";
import { ALL_PACKS, getItem } from "@/content/registry";
import { protectFences, restoreFences, textHash, translationProblems } from "@/content/i18n/check";
import { mapItem, mapTopic } from "@/content/i18n/fields";
import { hindiRubricWith, localizeItemWith, localizeTopicWith } from "@/content/i18n";
import { inEnglish, withLang, contentLang } from "@/content/i18n/lang";
import type { Entry } from "@/content/i18n/store";
import { getTopic } from "@/content/roadmap";
import { diagnose } from "@/lib/diagnosis";
import { gradeExplain, normalizeForRubric } from "@/server/grading";
import { markdownToSpeech, speechLangFor } from "@/lib/speech";
import { actionMessageHi } from "@/server/actions/errors-hi";
import { writesHindi } from "@/server/coach";

/** A dictionary that "translates" every field to a marked Devanagari string, keeping code spans. */
function fakeDict(walk: (tr: (k: string, en: string) => string) => void, stale = new Set<string>()): Map<string, Entry> {
  const d = new Map<string, Entry>();
  walk((k, en) => {
    const spans = en.match(/`[^`\n]+`/g) ?? [];
    const { blocks } = protectFences(en);
    const hi = ["हिंदी", ...blocks, ...spans].join(" ");
    d.set(k, { h: stale.has(k) ? "00000000" : textHash(en), hi });
    return en;
  });
  return d;
}

const topic =
  allTopicsRaw().find((t) => t.media.some((m) => m.kind === "video") && t.checks.some((c) => c.kind === "order") && t.checks.some((c) => c.kind === "fill")) ??
  allTopicsRaw()[0];

describe("Hindi overlay for topics", () => {
  it("uses Hindi only when the hash matches the English", () => {
    const dict = fakeDict((tr) => mapTopic(topic, tr), new Set([`${topic.id}.brief`]));
    const hi = localizeTopicWith(topic, dict);
    expect(hi.title.startsWith("हिंदी")).toBe(true);
    expect(hi.deep.startsWith("हिंदी")).toBe(true);
    // stale entry: English stays
    expect(hi.brief).toBe(topic.brief);
  });

  it("never touches code, predicted outputs or answers", () => {
    const dict = fakeDict((tr) => mapTopic(topic, tr));
    const hi = localizeTopicWith(topic, dict);
    hi.checks.forEach((c, i) => {
      const en = topic.checks[i];
      expect(c.answer).toBe(en.answer);
      expect(c.code ?? null).toBe(en.code ?? null);
      expect(c.kind).toBe(en.kind);
      expect(c.options.length).toBe(en.options.length);
      if (["predict", "fill", "order"].includes(c.kind)) expect(c.options).toEqual(en.options);
    });
    expect(hi.media.filter((m) => m.kind === "video").map((m) => (m.kind === "video" ? m.youtube : ""))).toEqual(
      topic.media.filter((m) => m.kind === "video").map((m) => (m.kind === "video" ? m.youtube : ""))
    );
    expect(hi.id).toBe(topic.id);
  });
});

describe("Hindi overlay for lesson items", () => {
  const items = ALL_PACKS.flatMap((p) => p.items);
  it("keeps answers, order lines and test code", () => {
    for (const it0 of items.slice(0, 80)) {
      const dict = fakeDict((tr) => mapItem(it0, tr));
      const hi = localizeItemWith(it0, dict);
      expect(hi.kind).toBe(it0.kind);
      if (hi.kind === "mcq" && it0.kind === "mcq") {
        expect(hi.answer).toBe(it0.answer);
        expect(hi.code).toBe(it0.code);
      }
      if (hi.kind === "order" && it0.kind === "order") expect(hi.lines).toEqual(it0.lines);
      if (hi.kind === "code" && it0.kind === "code") {
        expect(hi.tests.map((t) => t.code)).toEqual(it0.tests.map((t) => t.code));
        expect(hi.tests.filter((t) => t.hidden).map((t) => t.name)).toEqual(it0.tests.filter((t) => t.hidden).map((t) => t.name));
        expect(hi.solution).toBe(it0.solution);
        expect(hi.starter).toBe(it0.starter);
      }
    }
  });

  it("adds Hindi rubric words to an explain item", () => {
    const ex = items.find((i) => i.kind === "explain");
    expect(ex).toBeDefined();
    if (!ex || ex.kind !== "explain") return;
    const d = new Map<string, Entry>([[`item.${ex.id}.r0`, { h: textHash(ex.rubric[0].join(", ")), hi: "एक ही, same, ek hi" }]]);
    const extra = hindiRubricWith(ex, d);
    expect(extra[0]).toEqual(["एक ही", "same", "ek hi"]);
    expect(extra.slice(1).every((g) => g.length === 0)).toBe(true);
  });
});

describe("translation checks", () => {
  it("flags changed code and missing inline code", () => {
    const en = "Use `x is None`.\n\n```python\nprint(1)\n```";
    expect(translationProblems(en, "`x is None` इस्तेमाल करें।\n\n```python\nprint(1)\n```")).toEqual([]);
    expect(translationProblems(en, "`x is None` इस्तेमाल करें।\n\n```python\nprint(2)\n```").length).toBeGreaterThan(0);
    expect(translationProblems(en, "x is None इस्तेमाल करें।\n\n```python\nprint(1)\n```").join()).toContain("inline code missing");
    expect(translationProblems("A short English sentence here.", "A short English sentence here.").join()).toContain("no Hindi");
  });

  it("protects and restores fenced code", () => {
    const md = "a\n```python\nx = 1\n```\nb";
    const p = protectFences(md);
    expect(p.text).toBe("a\n[[CODE1]]\nb");
    expect(restoreFences(p.text, p.blocks)).toBe(md);
  });
});

describe("request language", () => {
  it("is English outside a request and follows withLang inside one", () => {
    expect(contentLang()).toBe("en");
    withLang("hi", () => {
      expect(contentLang()).toBe("hi");
      inEnglish(() => expect(contentLang()).toBe("en"));
    });
  });

  it("returns the same topic object in English and its Hindi copy in Hindi", () => {
    const en = getTopic(topic.id);
    expect(en).toBe(getTopicRaw(topic.id));
    const hi = withLang("hi", () => getTopic(topic.id));
    expect(hi?.id).toBe(topic.id);
    expect(hi?.checks.map((c) => c.answer)).toEqual(topic.checks.map((c) => c.answer));
  });

  it("serves lesson items with unchanged answers in Hindi", () => {
    const raw = ALL_PACKS[0].items.find((i) => i.kind === "mcq")!;
    const hi = withLang("hi", () => getItem(raw.id));
    expect(hi?.kind).toBe("mcq");
    if (hi?.kind === "mcq" && raw.kind === "mcq") expect(hi.answer).toBe(raw.answer);
  });
});

describe("Hindi in grading, diagnosis, speech and the coach", () => {
  it("keeps Devanagari when grading a written explanation", () => {
    expect(normalizeForRubric("यह एक ही list है")).toContain("एक ही");
    expect(gradeExplain([["same", "एक ही"]], 1, "दोनों नाम एक ही list की तरफ़ इशारा करते हैं").correct).toBe(true);
  });

  it("spots edge cases from Hindi test names", () => {
    const res = {
      ok: false,
      tests: [{ name: "खाली list पर 0", hidden: false, passed: false }],
      error: null,
      diagnosis: [],
      defined: [],
    } as unknown as Parameters<typeof diagnose>[0];
    const d = diagnose(res, { lang: "hi" });
    expect(d[0]?.tag).toBe("edge-empty");
    expect(/[\u0900-\u097F]/.test(d[0]?.label ?? "")).toBe(true);
  });

  it("reads Hindi text with a Hindi voice and English text with an English one", () => {
    expect(speechLangFor("`b = a` list की copy नहीं बनाता।", "hi")).toBe("hi");
    expect(speechLangFor("Lists change in place.", "hi")).toBe("en");
    expect(speechLangFor("कुछ भी", "en")).toBe("en");
  });

  it("translates action messages", () => {
    expect(actionMessageHi("Unknown topic.")).toBe("यह topic पहचाना नहीं गया।");
    expect(actionMessageHi("Slow down a little. Try again in 7s.")).toContain("7");
    expect(actionMessageHi("Something new")).toBe("Something new");
  });

  it("notices a learner writing in Hindi or Hinglish", () => {
    expect(writesHindi("mera loop kyun nahi ruk raha")).toBe(true);
    expect(writesHindi("मेरा loop क्यों नहीं रुक रहा")).toBe(true);
    expect(writesHindi("why does my loop stop early")).toBe(false);
  });
});

describe("read-aloud text cleaning in Hindi", () => {
  it("speaks Hindi sentences, names code instead of reading it, and drops markdown", () => {
    const md = "- **Trap (आम गलती):** `count = count or 10` लिखने से `0` भी `10` बन जाता है।\n\n```python\nprint(1)\n```\n\n### कब इस्तेमाल करें\nजब list बदलनी हो।";
    const mention = markdownToSpeech(md, { lang: "hi" });
    const text = mention.map((s) => s.text).join(" | ");
    expect(text).not.toContain("**");
    expect(text).not.toContain("print(1)");
    expect(text).toContain("code");
    expect(mention.some((s) => s.kind === "code" && /[\u0900-\u097F]/.test(s.text))).toBe(true);
    expect(mention.some((s) => s.kind === "heading" && s.text.includes("कब इस्तेमाल करें"))).toBe(true);
    const skip = markdownToSpeech(md, { lang: "hi", codeMode: "skip" });
    expect(skip.some((s) => s.kind === "code")).toBe(false);
  });
});

import { describe, expect, it } from "vitest";
import { markdownToSpeech, pickVoice, rankVoices, sayIdentifier, speakCode, speakInline, splitSentences, PAUSE } from "@/lib/speech";

const LESSON = `### Lists hold things in order 📦
A **list** keeps items in the order you add them, e.g. names in a class. Use \`len(names)\` to count them.

- Make one with \`[]\` or \`list()\`.
- Add an item with \`names.append("Asha")\` 🚀
- Check \`a == b\` and \`a != b\`: same items, same order.

\`\`\`python
names = ["Asha", "Ravi"]
names.append("Meera")
print(len(names))  # 3
\`\`\`

| Method | What it does |
| --- | --- |
| \`append\` | adds one item |
| \`pop\` | removes the last |

Read more in the [Python tutorial](https://docs.python.org/3/tutorial/datastructures.html) or at https://example.com/lists.
![list diagram](/media/list.svg)

> **Trap:** \`sort()\` returns \`None\`, i.e. it changes the list in place.

Searching a list is O(n), sorting is O(n log n). NumPy and pandas make this fast; SQL does it in the database, vs. Python loops.[^1]

[^1]: A footnote nobody reads out.
`;

const texts = (md: string, opts?: Parameters<typeof markdownToSpeech>[1]) => markdownToSpeech(md, opts).map((s) => s.text);

describe("markdownToSpeech", () => {
  const segs = markdownToSpeech(LESSON);
  const all = segs.map((s) => s.text).join(" ");

  it("reads the heading as its own segment, with a longer pause", () => {
    expect(segs[0]).toMatchObject({ text: "Lists hold things in order.", kind: "heading", pauseAfterMs: PAUSE.heading });
  });

  it("drops markdown syntax, emoji, URLs, images, tables and footnotes", () => {
    for (const junk of ["#", "**", "`", "|", "📦", "🚀", "http", "example.com", "svg", "diagram", "Method", "adds one item", "footnote", "[^1]", ">"]) {
      expect(all).not.toContain(junk);
    }
  });

  it("mentions a code block once instead of reading it", () => {
    const code = segs.filter((s) => s.kind === "code");
    expect(code).toHaveLength(1);
    expect(code[0].text).toBe("There's a code example here, have a look at it.");
    expect(all).not.toContain("Meera");
    expect(all).not.toContain("print");
  });

  it("can skip code quietly", () => {
    const skipped = markdownToSpeech(LESSON, { codeMode: "skip" });
    expect(skipped.some((s) => s.kind === "code")).toBe(false);
  });

  it("uses a Hindi line for code in Hindi text", () => {
    expect(texts("पहले यह पढ़िए।\n\n```python\nx = 1\n```", { lang: "hi" })).toEqual(["पहले यह पढ़िए।", "यहाँ एक code example है, उसे एक बार देख लीजिए।"]);
  });

  it("makes each list item a segment", () => {
    const items = segs.filter((s) => s.kind === "item").map((s) => s.text);
    expect(items).toEqual([
      "Make one with empty list or empty list.",
      "Add an item with names dot append of Asha.",
      "Check a is equal to b and a is not equal to b: same items, same order.",
    ]);
    expect(segs.find((s) => s.kind === "item")?.pauseAfterMs).toBe(PAUSE.item);
  });

  it("reads inline code, links and abbreviations naturally", () => {
    expect(all).toContain("A list keeps items in the order you add them, for example, names in a class.");
    expect(all).toContain("Use len of names to count them.");
    expect(all).toContain("Read more in the Python tutorial or at.");
    expect(all).toContain("Trap: sort returns None, that is, it changes the list in place.");
    expect(all).toContain("Searching a list is O of n, sorting is O of n log n.");
    expect(all).toContain("num pie and pandas make this fast; sequel does it in the database, versus Python loops.");
  });

  it("pauses longer after a paragraph than between its sentences, and not at all at the end", () => {
    const para = segs.filter((s) => s.kind === "text");
    expect(para[0].pauseAfterMs).toBe(PAUSE.sentence);
    expect(para[1].pauseAfterMs).toBe(PAUSE.paragraph);
    expect(segs[segs.length - 1].pauseAfterMs).toBe(0);
  });

  it("treats a lone bold line as a heading and joins wrapped lines", () => {
    expect(texts("**Way 1: write the rules.**\nIf a message has a short link,\nmark it spam.")).toEqual(["Way 1: write the rules.", "If a message has a short link, mark it spam."]);
    expect(texts("**Way 1**\n\nRules first.")).toEqual(["Way 1.", "Rules first."]);
  });

  it("keeps segments short enough for Chrome and Android", () => {
    const long = `${"This sentence keeps going with one more clause, ".repeat(12)}and then it ends.`;
    const out = markdownToSpeech(long);
    expect(out.length).toBeGreaterThan(1);
    for (const s of out) expect(s.text.length).toBeLessThanOrEqual(220);
  });

  it("returns nothing for code-only or empty input in skip mode", () => {
    expect(markdownToSpeech("```\nx = 1\n```", { codeMode: "skip" })).toEqual([]);
    expect(markdownToSpeech("")).toEqual([]);
  });
});

describe("speakCode", () => {
  it.each([
    ["len(x)", "len of x"],
    ["df.head()", "df dot head"],
    ["a == b", "a is equal to b"],
    ["a != b", "a is not equal to b"],
    ["x <= 10", "x less than or equal to 10"],
    ["def area(r) -> float", "def area of r returns float"],
    ["2 ** 10", "2 to the power 10"],
    ["7 // 2", "7 floor divide 2"],
    ["7 % 2", "7 mod 2"],
    ["[]", "empty list"],
    ["{}", "empty dict"],
    ["__init__", "dunder init"],
    ["snake_case_name", "snake case name"],
    ["O(n)", "O of n"],
    ["O(n log n)", "O of n log n"],
    ["nums[0]", "nums at 0"],
    ["nums[1:3]", "nums from 1 to 3"],
    ["s[::-1]", "s reversed"],
    ["x = -1", "x equals minus 1"],
    ["**kwargs", "double star keyword args"],
    ["*args", "star args"],
    ["import numpy as np", "import num pie as np"],
    ["pip install scikit-learn", "pip install scikit learn"],
    ["print(\"hi\")", "print of hi"],
    ["isinstance(x, str)", "isinstance of x, string"],
    ["/", "slash"],
    ["a or (b and c)", "a or b and c"],
    ["x in [1, 2]", "x in list 1, 2"],
  ])("%s -> %s", (code, said) => {
    expect(speakCode(code)).toBe(said);
  });

  it("splits camel case and keeps acronyms said right", () => {
    expect(sayIdentifier("DataFrame")).toBe("Data Frame");
    expect(sayIdentifier("JSON")).toBe("jason");
  });
});

describe("speakInline", () => {
  it("handles asides, arrows, dashes and maths symbols", () => {
    expect(speakInline("ML (machine learning) learns rules → from data — not from you")).toBe("M L, machine learning, learns rules, from data, not from you");
    expect(speakInline("Use 2–3 layers, ≈ 50% of the time")).toBe("Use 2 to 3 layers, about 50 percent of the time");
    expect(speakInline("train/test split and so on etc.")).toBe("train test split and so on and so on.");
  });
});

describe("splitSentences", () => {
  it("doesn't break on abbreviations, decimals, initials or method calls", () => {
    expect(splitSentences("Call df.head() first. Pi is 3.14 here. Mr. Rao said so, e.g. today. Done!")).toEqual([
      "Call df.head() first.",
      "Pi is 3.14 here.",
      "Mr. Rao said so, e.g. today.",
      "Done!",
    ]);
    expect(splitSentences("Lists, tuples etc. are sequences. Sets are not.")).toEqual(["Lists, tuples etc. are sequences.", "Sets are not."]);
  });

  it("splits Hindi at the danda", () => {
    expect(splitSentences("यह list है। इसमें items हैं।")).toEqual(["यह list है।", "इसमें items हैं।"]);
  });

  it("splits long sentences at a comma or semicolon", () => {
    const parts = splitSentences(`${"a".repeat(120)}, ${"b".repeat(120)}; ${"c".repeat(50)}.`, 200);
    expect(parts).toEqual([`${"a".repeat(120)},`, `${"b".repeat(120)}; ${"c".repeat(50)}.`]);
    for (const p of splitSentences(`${"word ".repeat(100)}end.`, 200)) expect(p.length).toBeLessThanOrEqual(200);
  });
});

describe("pickVoice", () => {
  const v = (name: string, lang: string, localService = true) => ({ name, lang, localService, voiceURI: name });
  const voices = [
    v("eSpeak English", "en-IN"),
    v("Microsoft David - English (United States)", "en-US"),
    v("Microsoft Heera - English (India)", "en-IN"),
    v("Google UK English Female", "en-GB", false),
    v("Microsoft Neerja Online (Natural) - English (India)", "en_IN", false),
    v("Google हिन्दी", "hi-IN", false),
    v("Zarvox", "en-US"),
    v("Thomas", "fr-FR"),
  ];

  it("prefers a natural Indian English voice", () => {
    expect(pickVoice(voices, "en")?.name).toBe("Microsoft Neerja Online (Natural) - English (India)");
  });

  it("puts natural voices first, then plain ones by region, and robotic ones last", () => {
    const names = rankVoices(voices, "en").map((r) => r.voice.name);
    expect(names).toEqual([
      "Microsoft Neerja Online (Natural) - English (India)",
      "Google UK English Female",
      "Microsoft Heera - English (India)",
      "Microsoft David - English (United States)",
      "eSpeak English",
      "Zarvox",
    ]);
    expect(rankVoices(voices, "en").filter((r) => r.good)).toHaveLength(2);
  });

  it("picks hi-IN for Hindi and returns null when there is none", () => {
    expect(pickVoice(voices, "hi")?.name).toBe("Google हिन्दी");
    expect(pickVoice([v("Thomas", "fr-FR")], "hi")).toBeNull();
    expect(pickVoice([], "en")).toBeNull();
  });
});

import { describe, expect, it } from "vitest";
import { checkTranslation, chunkMarkdown, inlineCodeSpans, protectCodeBlocks, restoreCodeBlocks } from "@/server/coach/translatePrompt";

const LESSON = `### Lists
A **list** keeps items in order. Use \`len(names)\` to count them.

\`\`\`python
names = ["Asha", "Ravi"]
print(len(names))
\`\`\`

- \`append\` adds one item.
  \`\`\`
  names.append("Meera")
  \`\`\`
`;

describe("protectCodeBlocks", () => {
  it("swaps fenced code for placeholders and puts it back unchanged", () => {
    const { text, blocks } = protectCodeBlocks(LESSON);
    expect(blocks).toHaveLength(2);
    expect(text).not.toContain("```");
    expect(text).toContain("[[CODE_1]]");
    expect(text).toContain("  [[CODE_2]]");
    expect(restoreCodeBlocks(text, blocks)).toBe(LESSON);
  });
});

describe("checkTranslation", () => {
  const { text: source } = protectCodeBlocks(LESSON);
  const good = `### Lists
**list** items को order में रखती है। गिनने के लिए \`len(names)\` इस्तेमाल करें।

[[CODE_1]]

- \`append\` एक item जोड़ता है।
  [[CODE_2]]`;

  it("accepts a reply that kept every placeholder and inline code span", () => {
    expect(checkTranslation(source, good)).toEqual({ ok: true, text: good });
    expect(checkTranslation(source, "```markdown\n" + good + "\n```")).toEqual({ ok: true, text: good });
  });

  it("rejects changed inline code, lost placeholders, new code fences and cut-short replies", () => {
    expect(checkTranslation(source, good.replace("`len(names)`", "`लंबाई(names)`")).ok).toBe(false);
    expect(checkTranslation(source, good.replace("[[CODE_2]]", "")).ok).toBe(false);
    expect(checkTranslation(source, good.replace("[[CODE_1]]", "```\nx\n```\n[[CODE_1]]")).ok).toBe(false);
    expect(checkTranslation(source, "### Lists\n[[CODE_1]] [[CODE_2]] `len(names)` `append`").ok).toBe(false);
    expect(checkTranslation(source, source).ok).toBe(false);
  });
});

describe("chunkMarkdown", () => {
  it("keeps parts small, splits at blank lines and starts a new part at a heading", () => {
    const md = Array.from({ length: 6 }, (_, i) => `### Part ${i}\n${"word ".repeat(80).trim()}`).join("\n\n");
    const chunks = chunkMarkdown(md, 900);
    expect(chunks.length).toBeGreaterThan(1);
    expect(chunks.join("\n\n")).toBe(md);
    for (const c of chunks) {
      expect(c.length).toBeLessThanOrEqual(900);
      expect(c.startsWith("### Part")).toBe(true);
    }
  });

  it("lists inline code spans as a sorted multiset", () => {
    expect(inlineCodeSpans("`b` and `a` and `b`")).toEqual(["a", "b", "b"]);
  });
});

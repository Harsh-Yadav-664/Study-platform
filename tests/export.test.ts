import { describe, expect, it } from "vitest";
import { allTopics, getTopic } from "@/content/roadmap";
import { cardRows, mdToCardHtml, toCsv, toTsv } from "@/server/export/cards";

const labels = { alsoAsked: "Also asked as:", hook: "Memory hook", trap: "Trick question:" };

describe("flashcard export", () => {
  it("turns markdown into safe Anki HTML", () => {
    expect(mdToCardHtml("Use `a < b` and **bold**\n```python\nx = 1 < 2\n```")).toBe(
      "Use <code>a &lt; b</code> and <b>bold</b><br><pre>x = 1 &lt; 2</pre>"
    );
    expect(mdToCardHtml("<script>")).toBe("&lt;script&gt;");
  });

  it("makes one card per interview question plus one per memory hook", () => {
    const t = getTopic("basics-variables")!;
    const rows = cardRows([t], labels);
    expect(rows).toHaveLength(t.interview.length + (t.hook ? 1 : 0));
    expect(rows[0].tags).toContain("logicforge");
  });

  it("writes TSV Anki can import, one line per card, and quoted CSV", () => {
    const rows = cardRows(allTopics("python").slice(0, 3), labels);
    const tsv = toTsv(rows).trimEnd().split("\n");
    expect(tsv.slice(0, 3)).toEqual(["#separator:tab", "#html:true", "#tags column:3"]);
    expect(tsv).toHaveLength(rows.length + 3);
    expect(tsv.slice(3).every((l) => l.split("\t").length === 3)).toBe(true);
    const csv = toCsv([{ front: 'say "hi", ok', back: "b", tags: "t" }]);
    expect(csv).toBe('front,back,tags\r\n"say ""hi"", ok","b","t"\r\n');
  });
});

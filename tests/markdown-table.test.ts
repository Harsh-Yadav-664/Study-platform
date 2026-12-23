import { createElement } from "react";
import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";
import { Markdown } from "@/components/Markdown";

const html = (text: string) => renderToStaticMarkup(createElement(Markdown, { text }));

describe("Markdown tables", () => {
  it("renders a pipe table with inline code", () => {
    const out = html("| Type | Size |\n|---|---|\n| `int` | 4 |\n| `long` | 8 |");
    expect(out).toContain("<table");
    expect(out).toContain("<th>Type</th>");
    expect(out).toContain("<code>int</code>");
  });
  it("treats a lone pipe line as text", () => {
    const out = html("| not a table\nnext line");
    expect(out).not.toContain("<table");
    expect(out).toContain("not a table");
  });
});

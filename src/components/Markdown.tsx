import { Fragment, type ReactNode } from "react";

/**
 * Tiny, safe markdown for lesson text: paragraphs, - lists, ``` fences, **bold**, *italic*, `code`.
 * Builds React nodes (no HTML injection).
 */
function inline(text: string, keyBase: string): ReactNode[] {
  const out: ReactNode[] = [];
  const re = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/g;
  let last = 0;
  let m: RegExpExecArray | null;
  let i = 0;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(text.slice(last, m.index));
    const tok = m[0];
    const k = `${keyBase}-${i++}`;
    if (tok.startsWith("`")) out.push(<code key={k}>{tok.slice(1, -1)}</code>);
    else if (tok.startsWith("**")) out.push(<strong key={k}>{tok.slice(2, -2)}</strong>);
    else out.push(<em key={k}>{tok.slice(1, -1)}</em>);
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(text.slice(last));
  return out;
}

const BLOCK_START = /^\s*([-*] |\d+\. |#{1,4} |```)/;

export function slug(text: string): string {
  return text
    .toLowerCase()
    .replace(/[`*]/g, "")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

/** Headings in a markdown text, for a contents list. */
export function headings(text: string): { id: string; title: string }[] {
  return text
    .split("\n")
    .map((l) => /^#{1,4} (.*)$/.exec(l.trim()))
    .filter((m): m is RegExpExecArray => m !== null)
    .map((m) => ({ id: slug(m[1]), title: m[1].replace(/[`*]/g, "") }));
}

export function Markdown({ text, className = "" }: { text: string; className?: string }) {
  const blocks: ReactNode[] = [];
  const lines = text.replace(/\r\n/g, "\n").split("\n");
  let i = 0;
  let key = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (line.trim().startsWith("```")) {
      const code: string[] = [];
      i++;
      while (i < lines.length && !lines[i].trim().startsWith("```")) code.push(lines[i++]);
      i++;
      blocks.push(
        <pre key={key++} className="codeblock my-3 text-[14.5px]">
          {code.join("\n")}
        </pre>
      );
      continue;
    }
    if (/^\s*[-*] /.test(line)) {
      const items: string[] = [];
      while (i < lines.length && /^\s*[-*] /.test(lines[i])) items.push(lines[i++].replace(/^\s*[-*] /, ""));
      blocks.push(
        <ul key={key++}>
          {items.map((it, j) => (
            <li key={j}>{inline(it, `${key}-${j}`)}</li>
          ))}
        </ul>
      );
      continue;
    }
    if (/^\s*\d+\. /.test(line)) {
      const items: string[] = [];
      while (i < lines.length && /^\s*\d+\. /.test(lines[i])) items.push(lines[i++].replace(/^\s*\d+\. /, ""));
      blocks.push(
        <ol key={key++}>
          {items.map((it, j) => (
            <li key={j}>{inline(it, `${key}-${j}`)}</li>
          ))}
        </ol>
      );
      continue;
    }
    const h = /^#{1,4} (.*)$/.exec(line.trim());
    if (h) {
      blocks.push(
        <h3 key={key++} id={slug(h[1])} className="md-h">
          {inline(h[1], String(key))}
        </h3>
      );
      i++;
      continue;
    }
    if (line.trim() === "") {
      i++;
      continue;
    }
    const para: string[] = [];
    while (i < lines.length && lines[i].trim() !== "" && !BLOCK_START.test(lines[i])) {
      para.push(lines[i++]);
    }
    blocks.push(<p key={key++}>{inline(para.join(" "), String(key))}</p>);
  }
  return <div className={`prose-lf ${className}`}>{blocks.map((b, j) => <Fragment key={j}>{b}</Fragment>)}</div>;
}

export function CodeBlock({ code, highlight, className = "" }: { code: string; highlight?: number; className?: string }) {
  const lines = code.replace(/\n$/, "").split("\n");
  return (
    <pre className={`codeblock ${className}`} aria-label="code">
      {lines.map((l, i) => (
        <span key={i} className={highlight === i + 1 ? "hl" : "block"}>
          <span className="ln">{i + 1}</span>
          {l || " "}
        </span>
      ))}
    </pre>
  );
}

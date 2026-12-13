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
        <pre key={key++} className="codeblock my-3 text-[13.5px]">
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
    if (line.trim() === "") {
      i++;
      continue;
    }
    const para: string[] = [];
    while (i < lines.length && lines[i].trim() !== "" && !/^\s*[-*] /.test(lines[i]) && !lines[i].trim().startsWith("```")) {
      para.push(lines[i++]);
    }
    const t = para.join(" ");
    const h = /^#{1,4} (.*)$/.exec(t);
    blocks.push(
      h ? (
        <p key={key++} className="font-semibold">
          {inline(h[1], String(key))}
        </p>
      ) : (
        <p key={key++}>{inline(t, String(key))}</p>
      )
    );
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

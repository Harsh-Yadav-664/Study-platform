import { Fragment, type ReactNode } from "react";
import type { GlossaryHit } from "@/content/glossary/match";
import { Term } from "./Term";

/** Underlines the first use of each glossary word in a text (never inside code). */
class Linker {
  private used = new Set<string>();
  private patterns: { hit: GlossaryHit; re: RegExp }[];
  constructor(hits: readonly GlossaryHit[], private budget = 14) {
    this.patterns = hits.flatMap((hit) =>
      hit.forms.map((f) => ({
        hit,
        re: new RegExp(`(?<![A-Za-z0-9_])${f.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")}(?![A-Za-z0-9_])`, /^[A-Z0-9-]{2,6}$/.test(f) ? "" : "i"),
      }))
    );
  }
  link(text: string, keyBase: string): ReactNode[] {
    const out: ReactNode[] = [];
    let rest = text;
    let n = 0;
    while (rest && this.budget > 0) {
      let best: { at: number; len: number; hit: GlossaryHit } | null = null;
      for (const p of this.patterns) {
        if (this.used.has(p.hit.id)) continue;
        const m = p.re.exec(rest);
        if (m && (!best || m.index < best.at || (m.index === best.at && m[0].length > best.len)))
          best = { at: m.index, len: m[0].length, hit: p.hit };
      }
      if (!best) break;
      this.used.add(best.hit.id);
      this.budget--;
      if (best.at > 0) out.push(rest.slice(0, best.at));
      out.push(
        <Term key={`${keyBase}-t${n++}`} info={best.hit}>
          {rest.slice(best.at, best.at + best.len)}
        </Term>
      );
      rest = rest.slice(best.at + best.len);
    }
    if (rest) out.push(rest);
    return out;
  }
}

/**
 * Tiny, safe markdown for lesson text: paragraphs, - lists, ``` fences, **bold**, *italic*, `code`.
 * Builds React nodes (no HTML injection).
 */
function inline(text: string, keyBase: string, linker?: Linker): ReactNode[] {
  const out: ReactNode[] = [];
  const plain = (s: string, k: string) => (linker ? linker.link(s, k) : [s]);
  const re = /(`[^`]+`|\*\*[^*]+\*\*|\*[^*\s][^*]*\*)/g;
  let last = 0;
  let m: RegExpExecArray | null;
  let i = 0;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(...plain(text.slice(last, m.index), `${keyBase}-p${i}`));
    const tok = m[0];
    const k = `${keyBase}-${i++}`;
    if (tok.startsWith("`")) out.push(<code key={k}>{tok.slice(1, -1)}</code>);
    else if (tok.startsWith("**")) out.push(<strong key={k}>{tok.slice(2, -2)}</strong>);
    else out.push(<em key={k}>{tok.slice(1, -1)}</em>);
    last = m.index + tok.length;
  }
  if (last < text.length) out.push(...plain(text.slice(last), `${keyBase}-pe`));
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

export function Markdown({ text, className = "", terms }: { text: string; className?: string; terms?: readonly GlossaryHit[] }) {
  const blocks: ReactNode[] = [];
  const linker = terms && terms.length ? new Linker(terms) : undefined;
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
            <li key={j}>{inline(it, `${key}-${j}`, linker)}</li>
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
            <li key={j}>{inline(it, `${key}-${j}`, linker)}</li>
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
    blocks.push(<p key={key++}>{inline(para.join(" "), String(key), linker)}</p>);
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

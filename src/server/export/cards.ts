import type { TopicWithStage } from "@/content/roadmap";

/**
 * Flashcards out of the roadmap: every interview card (question → answer, with the other
 * ways it gets asked) and every memory hook, for Anki or any app that imports TSV or CSV.
 * Anki reads the fields as HTML, so markdown is turned into a few safe tags and the rest escaped.
 */

export interface CardRow {
  front: string;
  back: string;
  tags: string;
}

export interface CardLabels {
  alsoAsked: string;
  hook: string;
  trap: string;
}

function escapeHtml(s: string): string {
  return s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}

/** Lesson markdown to the small HTML Anki shows: code blocks, `code`, **bold**, *italic*, line breaks. */
export function mdToCardHtml(md: string): string {
  const parts = md.split(/(```[\s\S]*?```)/g);
  return parts
    .map((p) => {
      if (p.startsWith("```")) {
        const body = p.replace(/^```[a-z]*\n?/i, "").replace(/```$/, "");
        return `<pre>${escapeHtml(body.replace(/\n$/, ""))}</pre>`;
      }
      return escapeHtml(p)
        .replace(/`([^`]+)`/g, "<code>$1</code>")
        .replace(/\*\*([^*]+)\*\*/g, "<b>$1</b>")
        .replace(/(^|[^*])\*([^*\s][^*]*)\*/g, "$1<i>$2</i>")
        .replace(/\n/g, "<br>");
    })
    .join("");
}

function tag(s: string): string {
  return s.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "");
}

export function cardRows(topics: readonly TopicWithStage[], labels: CardLabels): CardRow[] {
  const rows: CardRow[] = [];
  for (const t of topics) {
    const tags = ["logicforge", t.track, `stage_${t.stage}`, tag(t.id)].join(" ");
    for (const c of t.interview) {
      const twists = c.twists.length ? `<br><br><b>${escapeHtml(labels.alsoAsked)}</b><br>${c.twists.map(mdToCardHtml).join("<br>")}` : "";
      rows.push({
        front: `${c.trap ? `<b>${escapeHtml(labels.trap)}</b> ` : ""}${mdToCardHtml(c.q)}<br><small>${escapeHtml(t.title)}</small>`,
        back: `${mdToCardHtml(c.a)}${twists}`,
        tags,
      });
    }
    if (t.hook) {
      rows.push({
        front: `${escapeHtml(labels.hook)}: ${escapeHtml(t.title)}`,
        back: `${mdToCardHtml(t.hook.picture)}<br><br><b>${mdToCardHtml(t.hook.remember)}</b>`,
        tags: `${tags} hook`,
      });
    }
  }
  return rows;
}

/** Tab-separated, one card per line, with Anki's header lines so it imports in one go. */
export function toTsv(rows: readonly CardRow[]): string {
  const clean = (s: string) => s.replace(/[\t\r\n]+/g, " ");
  return ["#separator:tab", "#html:true", "#tags column:3", ...rows.map((r) => [r.front, r.back, r.tags].map(clean).join("\t"))].join("\n") + "\n";
}

/** Plain CSV (RFC 4180 quoting) for apps that want it. */
export function toCsv(rows: readonly CardRow[]): string {
  const q = (s: string) => `"${s.replace(/"/g, '""')}"`;
  return ["front,back,tags", ...rows.map((r) => [r.front, r.back, r.tags].map(q).join(","))].join("\r\n") + "\r\n";
}

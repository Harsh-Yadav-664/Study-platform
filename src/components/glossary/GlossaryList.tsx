"use client";

import { useMemo, useState } from "react";
import { useT } from "@/lib/i18n/client";

export interface GlossaryRow {
  id: string;
  term: string;
  aliases: string[];
  hindi: string;
  en: string;
  hi: string;
  example: string;
  topic: "python" | "dsa" | "ml" | "general";
}

const TOPICS = ["all", "python", "dsa", "ml", "general"] as const;

/** The whole glossary with a search box and topic filter. Searches the English and Hindi text. */
export function GlossaryList({ rows, lang }: { rows: GlossaryRow[]; lang: "en" | "hi" }) {
  const t = useT();
  const [q, setQ] = useState("");
  const [topic, setTopic] = useState<(typeof TOPICS)[number]>("all");
  const shown = useMemo(() => {
    const needle = q.trim().toLowerCase();
    return rows.filter(
      (r) =>
        (topic === "all" || r.topic === topic) &&
        (!needle ||
          [r.term, ...r.aliases, r.hindi, r.en, r.hi].some((x) => x.toLowerCase().includes(needle)))
    );
  }, [q, rows, topic]);
  return (
    <div>
      <div className="flex flex-wrap items-center gap-3">
        <label className="flex-1 min-w-[240px]">
          <span className="sr-only">{t("glossary.search")}</span>
          <input
            type="search"
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder={t("glossary.search")}
            className="w-full border-[1.5px] border-ink bg-card px-3.5 py-2.5 text-[16px]"
          />
        </label>
        <div className="flex flex-wrap gap-1.5" role="group" aria-label={t("glossary.filter")}>
          {TOPICS.map((x) => (
            <button
              key={x}
              type="button"
              onClick={() => setTopic(x)}
              aria-pressed={topic === x}
              className={`px-3 py-1.5 border-[1.5px] text-[14px] ${topic === x ? "border-red text-red font-semibold" : "border-rule"}`}
            >
              {t(`glossary.topic.${x}`)}
            </button>
          ))}
        </div>
      </div>
      <p className="mt-3 text-[14px] text-ink-3" aria-live="polite">
        {t("glossary.count").replace("{n}", String(shown.length))}
      </p>
      <dl className="mt-4 grid md:grid-cols-2 gap-3">
        {shown.map((r) => (
          <div key={r.id} id={r.id} className="sheet-soft p-4 scroll-mt-24 target:border-red">
            <dt className="font-semibold text-[17px]">
              {r.term} <span className="font-normal text-ink-2">· {r.hindi}</span>
            </dt>
            <dd className="mt-1 text-[15.5px]">{lang === "hi" ? r.hi : r.en}</dd>
            {lang === "hi" ? <dd className="mt-1 text-[14px] text-ink-3">{r.en}</dd> : <dd className="mt-1 text-[14px] text-ink-3">{r.hi}</dd>}
            <dd className="mt-2">
              <code className="text-[13.5px]">{r.example}</code>
            </dd>
          </div>
        ))}
      </dl>
    </div>
  );
}

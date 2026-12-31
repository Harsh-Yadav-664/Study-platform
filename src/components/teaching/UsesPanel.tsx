"use client";

import type { TopicUse } from "@/content/uses";
import { useT } from "@/lib/i18n/client";
import { InlineMd } from "../Markdown";

/** Where people really use the topic, and one small task to try it on your own data. */
export function UsesPanel({ uses }: { uses: TopicUse }) {
  const tr = useT();
  return (
    <section className="sheet p-4 md:p-5 mt-8" aria-label={tr("teach.uses.kicker")} data-testid="uses" lang="en">
      <p className="kicker">{tr("teach.uses.kicker")}</p>
      <ul className="mt-2 space-y-2 text-[15.5px] text-ink-2">
        {uses.where.map((w) => (
          <li key={w} className="flex gap-2">
            <span className="text-red" aria-hidden>
              ·
            </span>
            <span className="prose-inline">
              <InlineMd text={w} />
            </span>
          </li>
        ))}
      </ul>
      <div className="mt-4 border-t border-dashed border-rule pt-3">
        <p className="kicker text-red">{tr("teach.uses.try")}</p>
        <p className="mt-1 text-[15.5px] prose-inline">
          <InlineMd text={uses.tryIt} />
        </p>
        <p className="mt-1 text-[13px] text-ink-3">{tr("teach.uses.tryNote")}</p>
      </div>
    </section>
  );
}

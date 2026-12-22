"use client";

import { useState } from "react";
import { Markdown } from "../Markdown";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";

/** An interview question: try it in your head, then open the answer. Other wordings on demand. */
export function QuestionCard({ q, a, twists, trap }: { q: string; a: string; twists: string[]; trap: boolean }) {
  const tr = useT();
  const lang = useLang();
  const [open, setOpen] = useState(false);
  const [alt, setAlt] = useState(false);
  return (
    <div className="border-[1.5px] border-ink bg-paper-2">
      <div className="p-4">
        {trap && <span className="font-mono text-[12.5px] tracking-wide text-red">{tr("card.trick")}</span>}
        <Markdown text={q} className="text-[16px] font-medium" />
        <div className="flex flex-wrap gap-x-4 gap-y-1 text-[14px]">
          <button type="button" className="link-quiet" onClick={() => setOpen((v) => !v)} aria-expanded={open}>
            {open ? tr("card.hide") : tr("card.show")}
          </button>
          {twists.length > 0 && (
            <button type="button" className="link-quiet" onClick={() => setAlt((v) => !v)} aria-expanded={alt}>
              {alt ? tr("card.hideOther") : tf(lang, "card.other", { n: twists.length })}
            </button>
          )}
        </div>
      </div>
      <div className="reveal" data-open={alt}>
        <div>
          <ul className="px-4 pb-3 space-y-1.5 text-[15px] text-ink-2">
            {twists.map((t, i) => (
              <li key={i} className="border-l-2 border-mustard pl-3">
                <Markdown text={t} />
              </li>
            ))}
          </ul>
        </div>
      </div>
      <div className="reveal" data-open={open}>
        <div>
          <div className="border-t border-rule bg-card px-4 pt-3 pb-1 text-[15.5px]">
            <Markdown text={a} />
          </div>
        </div>
      </div>
    </div>
  );
}

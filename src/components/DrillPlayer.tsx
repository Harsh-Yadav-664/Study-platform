"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import type { DrillView } from "@/server/views";
import type { SubmitResult } from "@/server/actions";
import { ItemRunner } from "./ItemRunner";
import { JudgeNotice, statusLabel, Swatch } from "./bits";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";

/** Runs a short list of solo questions (reviews, or "prove it" for a shaky skill). */
export function DrillPlayer({ view }: { view: DrillView }) {
  const tr = useT();
  const lang = useLang();
  const router = useRouter();
  const [i, setI] = useState(0);
  const [results, setResults] = useState<(SubmitResult | null)[]>(view.items.map(() => null));
  const done = i >= view.items.length;
  const current = view.items[i];

  if (view.items.length === 0) {
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14">
        <h1 className="display text-[40px]">
          {tr("drill.nothing")} <em>{tr("drill.onSchedule")}</em>
        </h1>
        <p className="mt-3 text-ink-2">{tr("drill.appearNote")}</p>
        <Link href="/today" className="btn mt-6">
          {tr("lesson.backToday")}
        </Link>
      </div>
    );
  }

  if (done) {
    const right = results.filter((r) => r?.grade.correct).length;
    const last = results[results.length - 1];
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14 enter">
        <span className="tag">{tr("drill.done")}</span>
        <h1 className="display text-[40px] mt-4">
          {tf(lang, "drill.rightOf", { right, n: view.items.length })} <em>{tr("drill.solvedAlone")}</em>
        </h1>
        {view.context === "prove" && last && (
          <p className="mt-4 flex items-center gap-2 text-[17px]">
            <Swatch status={last.skillStatus} lang={lang} /> {tr("drill.skillNow")} <b>{statusLabel(lang, last.skillStatus)}</b>.
            {last.skillStatus !== "known" && ` ${tr("drill.doLadder")}`}
          </p>
        )}
        <div className="mt-8 flex gap-4">
          <Link href="/today" className="btn" onClick={() => router.refresh()}>
            {tr("lesson.backToday")}
          </Link>
          <Link href="/map" className="btn btn-paper">
            {tr("drill.seeMap")}
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-[980px] px-5 md:px-8 py-10">
      <p className="kicker">
        {view.title} · {tf(lang, "drill.iOf", { i: i + 1, n: view.items.length })}
      </p>
      <p className="mt-2 text-[15px] text-ink-3 max-w-[70ch]">{view.subtitle}</p>
      <div className="mt-6 flex items-center gap-3">
        <span className="tag">{tr("drill.solo")} · {current.skillTitle.toUpperCase()}</span>
      </div>
      {current.item.kind === "code" && view.judge === "off" && (
        <div className="mt-5">
          <JudgeNotice judge={view.judge} lang={lang} />
        </div>
      )}
      <div className="mt-5" key={current.item.id}>
        <ItemRunner
          item={current.item}
          context={view.context}
          onResult={(r) => setResults((rs) => rs.map((x, j) => (j === i ? r : x)))}
        />
      </div>
      {results[i] && (
        <button className="btn btn-ink mt-8" onClick={() => setI(i + 1)}>
          {i + 1 < view.items.length ? `${tr("check.nextQuestion")} →` : tr("lesson.finish")}
        </button>
      )}
    </div>
  );
}

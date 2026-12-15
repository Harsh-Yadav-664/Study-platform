"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState } from "react";
import type { DrillView } from "@/server/views";
import type { SubmitResult } from "@/server/actions";
import { ItemRunner } from "./ItemRunner";
import { JudgeNotice, STATUS_LABEL, Swatch } from "./bits";

/** Runs a short list of solo questions (reviews, or "prove it" for a shaky skill). */
export function DrillPlayer({ view }: { view: DrillView }) {
  const router = useRouter();
  const [i, setI] = useState(0);
  const [results, setResults] = useState<(SubmitResult | null)[]>(view.items.map(() => null));
  const done = i >= view.items.length;
  const current = view.items[i];

  if (view.items.length === 0) {
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14">
        <h1 className="display text-[40px]">
          Nothing due. <em>Your memory is on schedule.</em>
        </h1>
        <p className="mt-3 text-ink-2">Reviews appear here the day you&apos;re about to forget something.</p>
        <Link href="/today" className="btn mt-6">
          Back to today
        </Link>
      </div>
    );
  }

  if (done) {
    const right = results.filter((r) => r?.grade.correct).length;
    const last = results[results.length - 1];
    return (
      <div className="mx-auto max-w-[760px] px-5 md:px-8 py-14 enter">
        <span className="tag">DONE</span>
        <h1 className="display text-[40px] mt-4">
          {right} of {view.items.length} <em>solved alone.</em>
        </h1>
        {view.context === "prove" && last && (
          <p className="mt-4 flex items-center gap-2 text-[17px]">
            <Swatch status={last.skillStatus} /> This skill is now <b>{STATUS_LABEL[last.skillStatus]}</b>.
            {last.skillStatus !== "known" && " Do its lesson ladder, and it'll come back for review."}
          </p>
        )}
        <div className="mt-8 flex gap-4">
          <Link href="/today" className="btn" onClick={() => router.refresh()}>
            Back to today
          </Link>
          <Link href="/map" className="btn btn-paper">
            See the map
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-[980px] px-5 md:px-8 py-10">
      <p className="kicker">
        {view.title} · {i + 1} of {view.items.length}
      </p>
      <p className="mt-2 text-[15px] text-ink-3 max-w-[70ch]">{view.subtitle}</p>
      <div className="mt-6 flex items-center gap-3">
        <span className="tag">SOLO · {current.skillTitle.toUpperCase()}</span>
      </div>
      {current.item.kind === "code" && view.judge === "off" && (
        <div className="mt-5">
          <JudgeNotice judge={view.judge} />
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
          {i + 1 < view.items.length ? "Next question →" : "Finish"}
        </button>
      )}
    </div>
  );
}

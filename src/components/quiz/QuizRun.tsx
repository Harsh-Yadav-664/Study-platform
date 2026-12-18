"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { CheckRunner } from "@/components/roadmap/CheckRunner";
import type { DictKey } from "@/lib/i18n";
import { useT } from "@/lib/i18n/client";
import type { PublicCheck } from "@/server/roadmap";

export type QuizRunNote = "widenedToStudied" | "widenedToAll" | "short";

interface Result {
  right: number;
  total: number;
  missed: string[];
}

const NOTE: Record<QuizRunNote, DictKey> = {
  widenedToStudied: "quiz.note.widenedToStudied",
  widenedToAll: "quiz.note.widenedToAll",
  short: "quiz.note.short",
};

function fill(text: string, vars: Record<string, string | number>): string {
  return text.replace(/\{(\w+)\}/g, (whole, k: string) => (k in vars ? String(vars[k]) : whole));
}

/**
 * Runs one drawn quiz with the shared CheckRunner (each answer graded on the server), then shows
 * the score, the topics worth another look, and ways to go again.
 */
export function QuizRun({
  checks,
  seed,
  note,
  changeHref,
}: {
  checks: PublicCheck[];
  seed: string;
  note?: QuizRunNote;
  /** The setup form, filled with this quiz's settings */
  changeHref: string;
}) {
  const t = useT();
  const router = useRouter();
  const [result, setResult] = useState<Result | null>(null);
  const [pending, start] = useTransition();
  const topics = new Map(checks.flatMap((c) => (c.topic ? [[c.topic.id, c.topic.title] as const] : [])));

  function again() {
    // The page draws on the server, so a refresh is a brand new random set.
    start(() => router.refresh());
  }

  if (result) {
    const ratio = result.right / Math.max(1, result.total);
    const tone = ratio >= 0.85 ? "text-moss" : ratio >= 0.6 ? "text-mustard" : "text-red";
    const line: DictKey = ratio >= 0.85 ? "quiz.result.great" : ratio >= 0.6 ? "quiz.result.ok" : "quiz.result.low";
    const missed = result.missed.filter((id) => topics.has(id));
    return (
      <section className="sheet p-6 md:p-8 max-w-[820px] enter" aria-live="polite">
        <span className={`stamp text-[18px] ${tone}`}>{fill(t("quiz.result"), { right: result.right, total: result.total })}</span>
        <p className="mt-4 display text-[28px]">{t(line)}</p>

        <h2 className="kicker mt-7">{t("quiz.revisit")}</h2>
        {missed.length > 0 ? (
          <ul className="mt-3 grid sm:grid-cols-2 gap-2.5 stagger">
            {missed.map((id, i) => (
              <li key={id} style={{ "--i": i } as React.CSSProperties}>
                <Link href={`/roadmap/${id}`} className="sheet-soft lift flex items-center justify-between gap-3 px-3.5 py-2.5 text-[15px]">
                  <span>{topics.get(id)}</span>
                  <span aria-hidden className="text-ink-3">→</span>
                </Link>
              </li>
            ))}
          </ul>
        ) : (
          <p className="mt-2 text-[15.5px] text-ink-2">{t("quiz.revisitNone")}</p>
        )}

        <div className="mt-8 flex flex-wrap items-center gap-4">
          <button type="button" onClick={again} disabled={pending} className="btn">
            {t("quiz.again")} →
          </button>
          <Link href={changeHref} className="link-quiet text-[15px]">
            {t("quiz.change")}
          </Link>
        </div>
      </section>
    );
  }

  if (checks.length === 0) {
    return (
      <div className="dashed p-6 max-w-[820px]">
        <p className="text-[16px] text-ink-2">{t("quiz.empty")}</p>
        <Link href={changeHref} className="btn btn-paper btn-sm mt-4">
          {t("quiz.change")}
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-[820px]">
      <div className="flex flex-wrap items-baseline justify-between gap-x-5 gap-y-2">
        <p className="text-[15px] text-ink-3">{fill(t("quiz.mix"), { n: checks.length, topics: topics.size })}</p>
        <Link href={changeHref} className="link-quiet text-[14px]">
          {t("quiz.change")}
        </Link>
      </div>
      {note && (
        <p className="mt-3 sheet-soft border-l-[3px] border-l-mustard px-4 py-2.5 text-[15px] text-ink-2" role="note">
          {t(NOTE[note])}
        </p>
      )}
      <div className="mt-4">
        <CheckRunner
          checks={checks}
          seed={seed}
          doneLabel={t("quiz.done")}
          onFinished={(r) => setResult({ right: r.right, total: r.total, missed: "missed" in r ? r.missed : [] })}
        />
      </div>
    </div>
  );
}

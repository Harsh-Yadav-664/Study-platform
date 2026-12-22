"use client";

import Link from "next/link";
import { useState, useTransition } from "react";
import { CheckRunner } from "@/components/roadmap/CheckRunner";
import { tf } from "@/lib/i18n";
import { useLang, useT } from "@/lib/i18n/client";
import { finishDailyChallenge } from "@/server/actions/habit";
import type { DailyFinish } from "@/server/habit/daily";
import type { PublicCheck } from "@/server/roadmap";
import { StreakBadge, type StreakInfo } from "./StreakBadge";

/**
 * Today's challenge: three questions graded on the server one by one, then the day is scored
 * from the server's own attempt rows. "Not sure, show me" still teaches, but that day won't count.
 */
export function DailyRun({ checks, seed, streak, track }: { checks: PublicCheck[]; seed: string; streak: StreakInfo; track: string }) {
  const t = useT();
  const lang = useLang();
  const [done, setDone] = useState<DailyFinish | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [pending, start] = useTransition();

  function finish(attemptIds: string[]) {
    start(async () => {
      const r = await finishDailyChallenge({ attemptIds });
      if (r.ok) setDone(r.data);
      else setError(r.error);
    });
  }

  if (done) {
    return (
      <section className="sheet p-6 md:p-8 enter" aria-live="polite">
        <span className={`stamp text-[18px] ${done.counted ? "text-moss" : "text-mustard"}`}>
          {tf(lang, "daily.score", { right: done.right, total: done.total })}
        </span>
        <p className="mt-4 display text-[26px]">
          {done.counted ? (done.update?.restarted ? t("daily.restarted") : t("daily.counted")) : t("daily.notCounted")}
        </p>
        {done.update?.spent ? <p className="mt-2 text-[15.5px] text-ink-2">{tf(lang, "daily.freezeSpent", { n: done.update.spent })}</p> : null}
        {done.update?.earned ? <p className="mt-2 text-[15.5px] text-moss">{t("daily.freezeEarned")}</p> : null}
        <div className="mt-5">
          <StreakBadge s={done.streak} lang={lang} href={null} />
        </div>
        <div className="mt-7 flex flex-wrap gap-4">
          <Link href="/today" className="btn">
            {t("daily.backToday")} →
          </Link>
          <Link href={`/quiz?track=${track}&scope=mixed&count=10`} className="link-quiet text-[15px] self-center">
            {t("daily.moreMixed")}
          </Link>
        </div>
      </section>
    );
  }

  return (
    <div>
      <div className="mb-4">
        <StreakBadge s={streak} lang={lang} href={null} />
      </div>
      <p className="mb-4 text-[15px] text-ink-3">{t("daily.rule")}</p>
      {error && (
        <p className="mb-3 text-red text-[15px]" role="alert">
          {error}
        </p>
      )}
      <CheckRunner
        checks={checks}
        seed={seed}
        doneLabel={t("daily.finish")}
        onFinished={(r) => ("attemptIds" in r ? finish(r.attemptIds) : undefined)}
      />
      {pending && (
        <p className="mt-3 text-[14.5px] text-ink-3" role="status">
          {t("daily.saving")}
        </p>
      )}
    </div>
  );
}

import Link from "next/link";
import { StreakBadge } from "@/components/habit/StreakBadge";
import { BAND_LABEL, KIND_LABEL } from "@/components/exam/ExamReportView";
import { t, tf } from "@/lib/i18n";
import type { CertBand } from "@/server/exams/engine";
import type { HabitData } from "@/server/profile/types";
import { shortDay, type PanelProps } from "./parts";

export function HabitPanel({ data, lang }: PanelProps<HabitData>) {
  return (
    <div className="space-y-4">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <StreakBadge s={data.streak} lang={lang} href={null} />
        <Link href="/daily" className="btn btn-sm btn-paper">
          {data.streak.doneToday ? t(lang, "daily.kicker") : t(lang, "daily.start")} →
        </Link>
      </div>
      <div>
        <p className="kicker">{t(lang, "cert.mine")}</p>
        {data.certificates.length === 0 ? (
          <p className="mt-1 text-[15px] text-ink-2">
            {t(lang, "cert.mineNone")}{" "}
            <Link href="/certificate" className="link-quiet">
              {t(lang, "profile.habit.seeCerts")}
            </Link>
          </p>
        ) : (
          <ul className="mt-1 space-y-1 text-[15px]">
            {data.certificates.map((c) => (
              <li key={c.id}>
                <Link href={`/verify/${c.id}`} className="link-quiet">
                  {c.track} · {t(lang, BAND_LABEL[c.band as CertBand] ?? "cert.band.pass")} · {shortDay(lang, c.issued)}
                </Link>
              </li>
            ))}
          </ul>
        )}
      </div>
      <div>
        <p className="kicker">{t(lang, "profile.habit.lastTest")}</p>
        {data.lastTest ? (
          <Link href={`/assess/${data.lastTest.id}`} className="mt-1 block text-[15px] link-quiet">
            {t(lang, KIND_LABEL[data.lastTest.kind] ?? "assess.campus.title")} · {data.lastTest.track} · {data.lastTest.pct}% · {shortDay(lang, data.lastTest.date)}
          </Link>
        ) : (
          <p className="mt-1 text-[15px] text-ink-2">
            {t(lang, "assess.pastNone")}{" "}
            <Link href="/assess" className="link-quiet">
              {t(lang, "profile.habit.takeTest")}
            </Link>
          </p>
        )}
      </div>
      <p className="text-[13.5px] text-ink-3">{tf(lang, "profile.habit.freezeNote", { n: data.streak.freezes })}</p>
    </div>
  );
}

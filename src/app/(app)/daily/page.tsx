import Link from "next/link";
import { DailyRun } from "@/components/habit/DailyRun";
import { StreakBadge } from "@/components/habit/StreakBadge";
import { PageIntro } from "@/components/PageIntro";
import { t, tf } from "@/lib/i18n";
import { getLang, inLang } from "@/lib/i18n/server";
import { getDailyView } from "@/server/habit/daily";
import { requirePageUser } from "@/server/page-auth";

async function DailyPageBody() {
  const user = await requirePageUser();
  const [v, lang] = await Promise.all([getDailyView(user.id), getLang()]);
  return (
    <div className="mx-auto max-w-[900px] px-5 md:px-12 py-10">
      <p className="kicker">{t(lang, "daily.kicker")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {t(lang, "daily.heading")} <em>{t(lang, "daily.headingEm")}</em>
      </h1>
      <PageIntro page="daily" className="mt-5" />
      <div className="mt-8">
        {!v ? (
          <div className="dashed p-6">
            <p className="text-[16px] text-ink-2">{t(lang, "daily.none")}</p>
            <Link href="/roadmap" className="btn btn-paper btn-sm mt-4">
              {t(lang, "nav.roadmap")} →
            </Link>
          </div>
        ) : v.done ? (
          <section className="sheet p-6 md:p-8">
            <span className={`stamp text-[18px] ${v.counted ? "text-moss" : "text-mustard"}`}>
              {tf(lang, "daily.score", { right: v.right, total: v.checks.length })}
            </span>
            <p className="mt-4 display text-[26px]">{v.counted ? t(lang, "daily.doneToday") : t(lang, "daily.notCounted")}</p>
            <div className="mt-5">
              <StreakBadge s={v.streak} lang={lang} href={null} />
            </div>
            <p className="mt-5 text-[15.5px] text-ink-2">{t(lang, "daily.comeBack")}</p>
            <Link href={`/quiz?track=${v.track}&scope=mixed&count=10`} className="btn btn-paper btn-sm mt-5">
              {t(lang, "daily.moreMixed")} →
            </Link>
          </section>
        ) : (
          <DailyRun checks={v.checks} seed={`${user.id}:${v.day}`} streak={v.streak} track={v.track} />
        )}
      </div>
    </div>
  );
}

export default async function DailyPage() {
  return inLang(() => DailyPageBody());
}

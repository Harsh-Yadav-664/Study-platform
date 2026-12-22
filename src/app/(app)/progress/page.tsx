import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { MapMeter } from "@/components/bits";
import { requireEnrolledUser } from "@/server/page-auth";
import { getTodayView } from "@/server/views";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function ProgressPageBody() {
  const { user } = await requireEnrolledUser("/progress");
  const v = (await getTodayView(user.id))!;
  const { lang, T, F } = pageT();

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{T("nav.progress")} · {v.pathTitle}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("pg.title")} <em>{T("pg.titleEm")}</em>
      </h1>
      <PageIntro page="progress" className="mt-5" />
      <div className="mt-8 grid md:grid-cols-2 gap-4 stagger">
        <Link href="/map" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">{T("pg.skillMap")}</span>
          <MapMeter known={v.counts.known} shaky={v.counts.shaky} total={v.counts.total} lang={lang} />
          <span className="font-mono text-[13px] text-ink-3">
            {F("today.proven", { n: v.counts.known })} · {F("today.shaky", { n: v.counts.shaky })} · {F("today.toLearn", { n: v.counts.notLearned })}
          </span>
          <span className="text-[15.5px] text-ink-2">{T("pg.mapNote")}</span>
        </Link>
        <Link href="/proof" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">{T("pg.proof")}</span>
          <span className="display text-[40px] leading-none">
            {v.solo.solvedAlone}
            <span className="text-[18px] text-ink-3 font-sans"> / {F("today.firstTries", { n: v.solo.attempted })}</span>
          </span>
          <span className="text-[15.5px] text-ink-2">{T("pg.proofNote")}</span>
        </Link>
        <Link href="/mistakes" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">{T("pr.mistakes")}</span>
          <span className="text-[15.5px] text-ink-2">
            {T("pg.mistakesNote")}
          </span>
        </Link>
        <Link href="/tracks" className="sheet p-5 flex flex-col gap-3 lift">
          <span className="display text-[24px]">{T("pg.rmProgress")}</span>
          <span className="text-[15.5px] text-ink-2">{T("pg.rmNote")}</span>
        </Link>
      </div>
    </div>
  );
}

export default async function ProgressPage() {
  return inLang(() => ProgressPageBody());
}

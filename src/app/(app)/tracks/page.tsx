import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { FocusButton } from "@/components/tracks/FocusButton";
import { requirePageUser } from "@/server/page-auth";
import { getTracksView } from "@/server/tracks";
import { pageT } from "@/lib/i18n/page";
import { inLang } from "@/lib/i18n/server";

async function TracksPageBody() {
  const user = await requirePageUser();
  const v = await getTracksView(user.id);
  const { T, F } = pageT();

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">{T("tk.tracks")}</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        {T("tk.title")} <em>{T("tk.titleEm")}</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        {T("tk.intro")}
      </p>
      <PageIntro page="tracks" className="mt-5" />

      <ul className="mt-8 grid md:grid-cols-2 gap-4 stagger">
        {v.tracks.map((t) => (
          <li key={t.id} className={`${t.focused ? "sheet" : "sheet-soft"} p-5 flex flex-col gap-3`}>
            <div className="flex items-baseline justify-between gap-3">
              <h2 className="display text-[26px]">{t.title}</h2>
              {t.focused && <span className="tag">{T("tk.focus")}</span>}
            </div>
            <p className="text-[15.5px] text-ink-2">{t.blurb}</p>
            {t.planned && t.roadmap && (
              <p className="text-[14.5px] text-red">{F("tk.writing", { n: t.roadmap.total, m: t.planned })}</p>
            )}

            {t.roadmap && (
              <div>
                <div className="meter">
                  <i style={{ width: `${t.roadmap.total ? Math.round((t.roadmap.done / t.roadmap.total) * 100) : 0}%` }} />
                </div>
                <p className="mt-1 font-mono text-[13px] text-ink-3">
                  {F("tk.rmDone", { done: t.roadmap.done, total: t.roadmap.total })}
                </p>
              </div>
            )}
            {t.skills.total > 0 && (
              <p className="font-mono text-[13px] text-ink-3">
                {F("tk.skills", { proven: t.skills.proven, total: t.skills.total })}
              </p>
            )}
            <p className="text-[14.5px] text-ink-3">
              {t.plan
                ? F("tk.plan", { left: t.plan.daysLeft, days: t.plan.days, min: t.plan.minutesPerDay })
                : t.roadmap
                  ? T("tk.noPlan")
                  : T("tk.coming")}
            </p>

            <div className="mt-auto flex flex-wrap items-center gap-3 pt-1">
              {!t.focused && t.canFocus && <FocusButton track={t.id} title={t.title} />}
              {t.roadmap && (
                <Link href={`/roadmap?track=${t.id}`} className="link-quiet text-[15px]">
                  {T("nav.roadmap")}
                </Link>
              )}
              {t.roadmap && (
                <Link href={`/plan?track=${t.id}`} className="link-quiet text-[15px]">
                  {t.plan ? T("nav.plan") : T("tk.makePlan")}
                </Link>
              )}
              {t.skills.total > 0 && (
                <Link href="/map" className="link-quiet text-[15px]">
                  {T("pg.skillMap")}
                </Link>
              )}
            </div>
          </li>
        ))}
      </ul>
    </div>
  );
}

export default async function TracksPage() {
  return inLang(() => TracksPageBody());
}

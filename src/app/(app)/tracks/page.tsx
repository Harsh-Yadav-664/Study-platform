import { PageIntro } from "@/components/PageIntro";
import Link from "next/link";
import { FocusButton } from "@/components/tracks/FocusButton";
import { requirePageUser } from "@/server/page-auth";
import { getTracksView } from "@/server/tracks";
import { inLang } from "@/lib/i18n/server";

async function TracksPageBody() {
  const user = await requirePageUser();
  const v = await getTracksView(user.id);

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Tracks</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        One subject at a time. <em>Switch whenever you like.</em>
      </h1>
      <p className="mt-3 text-[16.5px] text-ink-2 max-w-[62ch]">
        Your focus is the track that Roadmap and Plan open on. Today still shows every plan you&apos;ve made, and your
        progress on each track stays put when you switch.
      </p>
      <PageIntro page="tracks" className="mt-5" />

      <ul className="mt-8 grid md:grid-cols-2 gap-4 stagger">
        {v.tracks.map((t) => (
          <li key={t.id} className={`${t.focused ? "sheet" : "sheet-soft"} p-5 flex flex-col gap-3`}>
            <div className="flex items-baseline justify-between gap-3">
              <h2 className="display text-[26px]">{t.title}</h2>
              {t.focused && <span className="tag">Your focus</span>}
            </div>
            <p className="text-[15.5px] text-ink-2">{t.blurb}</p>

            {t.roadmap && (
              <div>
                <div className="meter">
                  <i style={{ width: `${t.roadmap.total ? Math.round((t.roadmap.done / t.roadmap.total) * 100) : 0}%` }} />
                </div>
                <p className="mt-1 font-mono text-[13px] text-ink-3">
                  {t.roadmap.done} of {t.roadmap.total} roadmap topics done
                </p>
              </div>
            )}
            {t.skills.total > 0 && (
              <p className="font-mono text-[13px] text-ink-3">
                {t.skills.proven} of {t.skills.total} practice skills proven
              </p>
            )}
            <p className="text-[14.5px] text-ink-3">
              {t.plan
                ? `Plan: ${t.plan.daysLeft} of ${t.plan.days} days left, ${t.plan.minutesPerDay} min a day.`
                : t.roadmap
                  ? "No plan yet."
                  : "Roadmap coming. Practice skills are ready now."}
            </p>

            <div className="mt-auto flex flex-wrap items-center gap-3 pt-1">
              {!t.focused && <FocusButton track={t.id} title={t.title} />}
              {t.roadmap && (
                <Link href={`/roadmap?track=${t.id}`} className="link-quiet text-[15px]">
                  Roadmap
                </Link>
              )}
              {t.roadmap && (
                <Link href={`/plan?track=${t.id}`} className="link-quiet text-[15px]">
                  {t.plan ? "Plan" : "Make a plan"}
                </Link>
              )}
              {t.skills.total > 0 && (
                <Link href="/map" className="link-quiet text-[15px]">
                  Skill map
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

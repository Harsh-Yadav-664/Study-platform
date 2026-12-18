import { t, tf } from "@/lib/i18n";
import type { SummaryData } from "@/server/profile/types";
import { Bar, EmptyState, percent, shortDay, Stat, type PanelProps } from "./parts";

export function SummaryPanel({ data, lang }: PanelProps<SummaryData>) {
  const isNew = data.answered === 0 && data.streak.activeDays === 0;
  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
        <p className="display text-[26px]">{data.name || t(lang, "profile.summary.guestName")}</p>
        {data.isGuest && <span className="tag">{t(lang, "profile.summary.guest")}</span>}
        <span className="text-[15px] text-ink-3">
          {data.memberSince && <>{tf(lang, "profile.summary.since", { date: shortDay(lang, data.memberSince) })} · </>}
          {tf(lang, "profile.summary.focus", { track: data.focusTrack.title })}
        </span>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-4 gap-x-6 gap-y-5">
        <Stat
          label={t(lang, "profile.summary.streak")}
          value={data.streak.current}
          note={tf(lang, "profile.summary.best", { n: data.streak.best })}
        />
        <Stat label={t(lang, "profile.summary.daysActive")} value={data.streak.activeDays} />
        <Stat label={t(lang, "profile.summary.answered")} value={data.answered} />
        <Stat
          label={t(lang, "profile.summary.firstTry")}
          value={percent(data.firstTry.right, data.firstTry.total)}
          note={tf(lang, "profile.summary.of", { right: data.firstTry.right, total: data.firstTry.total })}
        />
      </div>

      {isNew && <EmptyState lang={lang} />}

      <div>
        <p className="kicker">{t(lang, "profile.summary.tracks")}</p>
        <ul className="mt-3 grid md:grid-cols-3 gap-4">
          {data.tracks.map((tr) => {
            const roadmapLabel = tr.roadmap ? tf(lang, "profile.summary.topicsDone", { done: tr.roadmap.done, total: tr.roadmap.total }) : null;
            const skillsLabel = tf(lang, "profile.summary.skillsProven", { proven: tr.skills.proven, total: tr.skills.total });
            return (
              <li key={tr.id} className="sheet-soft p-4 space-y-2">
                <p className="flex items-center gap-2 font-semibold text-[16px]">
                  {tr.title}
                  {tr.focused && <span className="tag">{t(lang, "profile.summary.focusTag")}</span>}
                </p>
                {tr.roadmap && roadmapLabel ? (
                  <>
                    <Bar value={tr.roadmap.done} total={tr.roadmap.total} label={roadmapLabel} />
                    <p className="font-mono text-[13px] text-ink-3">{roadmapLabel}</p>
                  </>
                ) : (
                  <p className="text-[14px] text-ink-3">{t(lang, "profile.summary.noRoadmap")}</p>
                )}
                {tr.skills.total > 0 && <p className="font-mono text-[13px] text-ink-3">{skillsLabel}</p>}
              </li>
            );
          })}
        </ul>
        {data.solo.attempted > 0 && (
          <p className="mt-3 text-[14.5px] text-ink-2">
            {tf(lang, "profile.summary.solo", { alone: data.solo.alone, total: data.solo.attempted })}
          </p>
        )}
      </div>
    </div>
  );
}

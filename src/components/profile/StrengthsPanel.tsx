import Link from "next/link";
import { t, tf, type Lang } from "@/lib/i18n";
import type { AreaScore, StrengthsData } from "@/server/profile/types";
import { Bar, EmptyState, percent, type PanelProps } from "./parts";

function AreaList({ areas, lang, tone, empty }: { areas: AreaScore[]; lang: Lang; tone: "moss" | "red"; empty: string }) {
  if (areas.length === 0) return <p className="mt-2 text-[15px] text-ink-3">{empty}</p>;
  return (
    <ul className="mt-2 space-y-3">
      {areas.map((a) => (
        <li key={`${a.kind}:${a.id}`}>
          <Link href={a.href} className="group block">
            <span className="flex items-baseline justify-between gap-3">
              <span className="font-semibold text-[15.5px] group-hover:text-red transition-colors truncate">{a.title}</span>
              <span className="font-mono text-[13px] text-ink-3 shrink-0">
                {a.right}/{a.total} · {percent(a.right, a.total)}
              </span>
            </span>
            <span className="block mt-1">
              <Bar value={a.right} total={a.total} tone={tone} label={tf(lang, "profile.strengths.scoreLabel", { right: a.right, total: a.total })} />
            </span>
            <span className="block mt-1 text-[13px] text-ink-3">{a.where}</span>
          </Link>
        </li>
      ))}
    </ul>
  );
}

export function StrengthsPanel({ data, lang }: PanelProps<StrengthsData>) {
  const anyScore = data.strong.length > 0 || data.weak.length > 0;
  const startedStages = data.stages.filter((s) => s.done > 0);
  if (!anyScore && startedStages.length === 0) return <EmptyState lang={lang} />;
  return (
    <div className="space-y-7">
      <div className="grid md:grid-cols-2 gap-6 md:gap-8">
        <div>
          <p className="kicker text-moss">{t(lang, "profile.strengths.strong")}</p>
          <AreaList areas={data.strong} lang={lang} tone="moss" empty={t(lang, "profile.strengths.noneStrong")} />
        </div>
        <div>
          <p className="kicker text-red">{t(lang, "profile.strengths.weak")}</p>
          <AreaList areas={data.weak} lang={lang} tone="red" empty={t(lang, "profile.strengths.noneWeak")} />
        </div>
      </div>

      {data.stages.length > 0 && (
        <div>
          <p className="kicker">{tf(lang, "profile.strengths.stages", { track: data.stageTrackTitle })}</p>
          <ul className="mt-2 divide-y divide-rule border-y border-rule">
            {data.stages.map((s) => {
              const doneLabel = tf(lang, "profile.strengths.stageDone", { done: s.done, total: s.total });
              return (
                <li key={`${s.track}-${s.no}`} className="py-2.5 grid grid-cols-[minmax(0,1fr)_88px] sm:grid-cols-[minmax(0,1fr)_160px_96px] items-center gap-x-4 gap-y-1">
                  <span className="min-w-0">
                    <span className="font-mono text-[12.5px] text-ink-3 mr-2">{tf(lang, "profile.strengths.stageNo", { no: s.no })}</span>
                    <span className="text-[15px]">{s.title}</span>
                  </span>
                  <span className="hidden sm:block">
                    <Bar value={s.done} total={s.total} label={doneLabel} />
                  </span>
                  <span className="font-mono text-[13px] text-ink-3 text-right">
                    {s.done}/{s.total}
                    {s.answered > 0 && <> · {percent(s.right, s.answered)}</>}
                  </span>
                </li>
              );
            })}
          </ul>
          <p className="mt-2 text-[13.5px] text-ink-3">{t(lang, "profile.strengths.stagesNote")}</p>
        </div>
      )}
    </div>
  );
}

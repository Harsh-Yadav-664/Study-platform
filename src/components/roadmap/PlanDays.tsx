import Link from "next/link";
import { depthLabel, depthNote } from "@/components/roadmap/labels";
import { tf, t as tr, type Lang } from "@/lib/i18n";
import type { Depth } from "@/server/learner/studyPlan";
import type { StudyView } from "@/server/roadmap";

export function hours(min: number, lang: Lang = "en"): string {
  const M = lang === "hi" ? "मिनट" : "min";
  const H = lang === "hi" ? "घंटे" : "h";
  if (min < 60) return `${min} ${M}`;
  const h = Math.floor(min / 60);
  const m = min % 60;
  return m ? `${h} ${H} ${m} ${M}` : `${h} ${H}`;
}

const DEPTHS: Depth[] = ["deep", "brief", "skim", "glance"];

/** A built plan: how it fits, then each day's blocks. Shared by track plans and the job plan. */
export function PlanDays({ plan, lang = "en" }: { plan: NonNullable<StudyView["plan"]>; lang?: Lang }) {
  const p = plan;
  return (
    <>
      <section className="mt-12">
        <h2 className="display text-[26px]">
          {p.fits ? tr(lang, "plan.fits") : tr(lang, "plan.tight")}{" "}
          <em>{tf(lang, p.days.length > 1 ? "plan.topicsDays" : "plan.topicsDay", { topics: p.topics, days: p.days.length })}</em>
        </h2>
        <ul className="mt-4 grid sm:grid-cols-4 gap-3">
          {DEPTHS.map((d) => (
            <li key={d} className="sheet-soft p-4">
              <p className="display text-[30px]">{p.depth[d]}</p>
              <p className="font-semibold text-[15px]">{depthLabel(lang, d)}</p>
              <p className="text-[13.5px] text-ink-3 mt-1">{depthNote(lang, d)}</p>
            </li>
          ))}
        </ul>
        <p className="mt-3 text-[14.5px] text-ink-3">
          {tf(lang, "plan.budget", { planned: hours(p.plannedMinutes, lang), budget: hours(p.budgetMinutes, lang), all: hours(p.allDeepMinutes, lang) })}
          {p.beyond > 0 && ` ${tf(lang, "plan.beyond", { n: p.beyond })}`}
        </p>
      </section>

      <section className="mt-10">
        <ol className="space-y-4 stagger">
          {p.days.map((d, i) => (
            <li key={d.dayNumber} className="sheet p-5" style={{ ["--i" as string]: i } as React.CSSProperties}>
              <div className="flex items-baseline gap-3 flex-wrap">
                <h3 className="display text-[22px]">{d.label}</h3>
                <span className="font-mono text-[13px] text-ink-3">
                  {tf(lang, "plan.dayN", { n: d.dayNumber })} · {hours(d.minutes, lang)}
                </span>
              </div>
              {d.blocks.length > 0 && (
                <ul className="mt-3 divide-y divide-dashed divide-rule">
                  {d.blocks.map((b) => (
                    <li key={`${b.topicId}${b.practice ? "-p" : ""}`} className="py-2 grid grid-cols-[76px_1fr_auto] gap-3 items-baseline">
                      <span className="font-mono text-[12.5px] uppercase tracking-wide text-ink-3">{b.practice ? tr(lang, "plan.practice") : depthLabel(lang, b.depth)}</span>
                      {b.practice ? (
                        <Link href={`/learn/${b.practice.id}`} className="font-semibold hover:text-red transition-colors">
                          {b.practice.title}
                        </Link>
                      ) : (
                        <Link href={`/roadmap/${b.topicId}`} className="font-semibold hover:text-red transition-colors">
                          {b.title}
                        </Link>
                      )}
                      <span className="font-mono text-[13px] text-ink-3">{hours(b.minutes, lang)}</span>
                    </li>
                  ))}
                </ul>
              )}
              {d.reviewMinutes > 0 && (
                <p className="mt-3 text-[14.5px] text-ink-2">
                  {d.final ? tr(lang, "plan.lastDay") : ""}
                  {tf(lang, "plan.recall", { time: hours(d.reviewMinutes, lang) })}{" "}
                  <Link href="/questions" className="link-quiet">
                    {tr(lang, "plan.recallQs")}
                  </Link>{" "}
                  {tr(lang, "plan.recallTopics")}
                </p>
              )}
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}

import Link from "next/link";
import { PlanSetup } from "@/components/roadmap/PlanSetup";
import { DEPTH_LABEL, DEPTH_NOTE } from "@/components/roadmap/labels";
import { requirePageUser } from "@/server/page-auth";
import { getStudyView } from "@/server/roadmap";
import type { Depth } from "@/server/learner/studyPlan";

function hours(min: number): string {
  if (min < 60) return `${min} min`;
  const h = Math.floor(min / 60);
  const m = min % 60;
  return m ? `${h} h ${m} min` : `${h} h`;
}

const DEPTHS: Depth[] = ["deep", "brief", "skim", "glance"];

export default async function PlanPage() {
  const user = await requirePageUser();
  const v = await getStudyView(user.id);
  const p = v.plan;

  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-12 py-10">
      <p className="kicker">Your time, your plan</p>
      <h1 className="display text-[38px] md:text-[46px] mt-2">
        Three days or three months. <em>Both work.</em>
      </h1>
      <p className="mt-3 text-[15.5px] text-ink-2 max-w-[62ch]">
        Every topic in your goal stays in the plan. Less time means each one is briefer, never skipped. Fall behind and the
        rest of the plan re-fits to the days left.
      </p>

      <div className="mt-8">
        <PlanSetup initial={v.settings ? { goal: v.settings.goal, source: v.settings.source, days: v.settings.days, minutesPerDay: v.settings.minutesPerDay } : null} />
      </div>

      {p && v.settings && (
        <>
          <section className="mt-12">
            <h2 className="display text-[26px]">
              {p.fits ? "It fits." : "It's tight, and still complete."}{" "}
              <em>
                {p.topics} topics over {p.days.length} day{p.days.length > 1 ? "s" : ""}.
              </em>
            </h2>
            <ul className="mt-4 grid sm:grid-cols-4 gap-3">
              {DEPTHS.map((d) => (
                <li key={d} className="sheet-soft p-4">
                  <p className="display text-[30px]">{p.depth[d]}</p>
                  <p className="font-semibold text-[14px]">{DEPTH_LABEL[d]}</p>
                  <p className="text-[12.5px] text-ink-3 mt-1">{DEPTH_NOTE[d]}</p>
                </li>
              ))}
            </ul>
            <p className="mt-3 text-[13.5px] text-ink-3">
              {hours(p.plannedMinutes)} planned of {hours(p.budgetMinutes)} you have. Everything in depth would take{" "}
              {hours(p.allDeepMinutes)}.
              {p.beyond > 0 && ` ${p.beyond} more topics sit beyond this goal on the roadmap.`}
            </p>
          </section>

          <section className="mt-10">
            <ol className="space-y-4 stagger">
              {p.days.map((d, i) => (
                <li key={d.dayNumber} className="sheet p-5" style={{ ["--i" as string]: i } as React.CSSProperties}>
                  <div className="flex items-baseline gap-3 flex-wrap">
                    <h3 className="display text-[22px]">{d.label}</h3>
                    <span className="font-mono text-[12px] text-ink-3">
                      day {d.dayNumber} · {hours(d.minutes)}
                    </span>
                  </div>
                  {d.blocks.length > 0 && (
                    <ul className="mt-3 divide-y divide-dashed divide-rule">
                      {d.blocks.map((b) => (
                        <li key={`${b.topicId}${b.practice ? "-p" : ""}`} className="py-2 grid grid-cols-[76px_1fr_auto] gap-3 items-baseline">
                          <span className="font-mono text-[11.5px] uppercase tracking-wide text-ink-3">
                            {b.practice ? "Practice" : DEPTH_LABEL[b.depth]}
                          </span>
                          {b.practice ? (
                            <Link href={`/learn/${b.practice.id}`} className="font-semibold hover:text-red transition-colors">
                              {b.practice.title}
                            </Link>
                          ) : (
                            <Link href={`/roadmap/${b.topicId}`} className="font-semibold hover:text-red transition-colors">
                              {b.title}
                            </Link>
                          )}
                          <span className="font-mono text-[12px] text-ink-3">{b.minutes} min</span>
                        </li>
                      ))}
                    </ul>
                  )}
                  {d.reviewMinutes > 0 && (
                    <p className="mt-3 text-[13.5px] text-ink-2">
                      {d.final ? "Last day: " : ""}
                      {hours(d.reviewMinutes)} of recall: <Link href="/questions" className="link-quiet">interview questions</Link> and topics
                      that are due.
                    </p>
                  )}
                </li>
              ))}
            </ol>
          </section>
        </>
      )}
    </div>
  );
}

import Link from "next/link";
import { DEPTH_LABEL, DEPTH_NOTE } from "@/components/roadmap/labels";
import type { Depth } from "@/server/learner/studyPlan";
import type { StudyView } from "@/server/roadmap";

export function hours(min: number): string {
  if (min < 60) return `${min} min`;
  const h = Math.floor(min / 60);
  const m = min % 60;
  return m ? `${h} h ${m} min` : `${h} h`;
}

const DEPTHS: Depth[] = ["deep", "brief", "skim", "glance"];

/** A built plan: how it fits, then each day's blocks. Shared by track plans and the job plan. */
export function PlanDays({ plan }: { plan: NonNullable<StudyView["plan"]> }) {
  const p = plan;
  return (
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
              <p className="font-semibold text-[15px]">{DEPTH_LABEL[d]}</p>
              <p className="text-[13.5px] text-ink-3 mt-1">{DEPTH_NOTE[d]}</p>
            </li>
          ))}
        </ul>
        <p className="mt-3 text-[14.5px] text-ink-3">
          {hours(p.plannedMinutes)} planned of {hours(p.budgetMinutes)} you have. Everything in depth would take {hours(p.allDeepMinutes)}.
          {p.beyond > 0 && ` ${p.beyond} more topics sit beyond this goal on the roadmap.`}
        </p>
      </section>

      <section className="mt-10">
        <ol className="space-y-4 stagger">
          {p.days.map((d, i) => (
            <li key={d.dayNumber} className="sheet p-5" style={{ ["--i" as string]: i } as React.CSSProperties}>
              <div className="flex items-baseline gap-3 flex-wrap">
                <h3 className="display text-[22px]">{d.label}</h3>
                <span className="font-mono text-[13px] text-ink-3">
                  day {d.dayNumber} · {hours(d.minutes)}
                </span>
              </div>
              {d.blocks.length > 0 && (
                <ul className="mt-3 divide-y divide-dashed divide-rule">
                  {d.blocks.map((b) => (
                    <li key={`${b.topicId}${b.practice ? "-p" : ""}`} className="py-2 grid grid-cols-[76px_1fr_auto] gap-3 items-baseline">
                      <span className="font-mono text-[12.5px] uppercase tracking-wide text-ink-3">{b.practice ? "Practice" : DEPTH_LABEL[b.depth]}</span>
                      {b.practice ? (
                        <Link href={`/learn/${b.practice.id}`} className="font-semibold hover:text-red transition-colors">
                          {b.practice.title}
                        </Link>
                      ) : (
                        <Link href={`/roadmap/${b.topicId}`} className="font-semibold hover:text-red transition-colors">
                          {b.title}
                        </Link>
                      )}
                      <span className="font-mono text-[13px] text-ink-3">{b.minutes} min</span>
                    </li>
                  ))}
                </ul>
              )}
              {d.reviewMinutes > 0 && (
                <p className="mt-3 text-[14.5px] text-ink-2">
                  {d.final ? "Last day: " : ""}
                  {hours(d.reviewMinutes)} of recall: <Link href="/questions" className="link-quiet">interview questions</Link> and topics that are due.
                </p>
              )}
            </li>
          ))}
        </ol>
      </section>
    </>
  );
}

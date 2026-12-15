import Link from "next/link";

/** Every main thing a learner can do, in one place, so nothing hides behind a tab. */
export const PLAN_WAYS = [
  { href: "/roadmap", title: "My fitted roadmap", note: "Skims what you've proven" },
  { href: "/roadmap?view=all", title: "The full roadmap", note: "Every topic, in order" },
  { href: "/plan/job", title: "Plan from a job ad", note: "Paste it, see your gaps" },
  { href: "/plan", title: "Plan my time", note: "3 days to 3 months" },
] as const;

export const PRACTICE_WAYS = [
  { href: "/questions", title: "Interview questions", note: "Reworded each time" },
  { href: "/drills/ai-code", title: "Review AI code", note: "Spot the bug before it ships" },
  { href: "/interview", title: "Interview room", note: "30 min, no help" },
  { href: "/mistakes", title: "My mistakes", note: "Your repeat slips, with drills" },
] as const;

export function FeatureLinks({ title, items }: { title: string; items: readonly { href: string; title: string; note: string }[] }) {
  return (
    <div>
      <p className="kicker">{title}</p>
      <ul className="mt-3 border-t border-dashed border-rule">
        {items.map((it) => (
          <li key={it.href}>
            <Link href={it.href} className="group flex items-baseline justify-between gap-3 py-2.5 border-b border-dashed border-rule">
              <span className="font-semibold text-[15.5px] group-hover:text-red transition-colors">{it.title}</span>
              <span className="text-[13.5px] text-ink-3 text-right">{it.note}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

/** Three big doors into planning, for pages where a learner has no plan yet. */
export function PlanDoors() {
  return (
    <div className="grid sm:grid-cols-3 gap-3">
      {[
        { href: "/plan", title: "Fitted to me", body: "Your days and minutes. What you know becomes a skim." },
        { href: "/roadmap?view=all", title: "Everything, in order", body: "The whole syllabus, the same for everyone." },
        { href: "/plan/job", title: "From a job ad", body: "Paste the requirements and plan for the gaps." },
      ].map((d) => (
        <Link key={d.href} href={d.href} className="sheet p-4 lift block">
          <span className="block font-semibold text-[16.5px]">{d.title} →</span>
          <span className="block mt-1 text-[14.5px] text-ink-2">{d.body}</span>
        </Link>
      ))}
    </div>
  );
}

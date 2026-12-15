import Link from "next/link";
import type { TrackId } from "@/content/tracks";

/** The job-description plan, shown after the tracks on /plan. */
export const JOB_TAB = { href: "/plan/job", id: "jd", title: "From a job ad" };

/**
 * Links between tracks' roadmaps or plans. Hidden while there's only one, so it never adds clutter.
 * `extra` adds tabs after the tracks (the job-description plan on /plan).
 */
export function TrackSwitch({
  base,
  tabs,
  current,
  extra = [],
}: {
  base: string;
  tabs: { id: TrackId; title: string }[];
  current: string;
  extra?: { href: string; id: string; title: string }[];
}) {
  const all = [...tabs.map((t) => ({ href: `${base}?track=${t.id}`, id: t.id as string, title: t.title })), ...extra];
  if (all.length < 2) return null;
  return (
    <nav className="tabs !border-b-0 mt-6" role="tablist" aria-label="Subject">
      {all.map((t) => (
        <Link
          key={t.id}
          href={t.href}
          role="tab"
          aria-selected={t.id === current}
          className={t.id === current ? "border-b-[3px] border-red" : "hover:text-ink"}
        >
          {t.title}
        </Link>
      ))}
    </nav>
  );
}

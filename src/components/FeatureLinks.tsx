import Link from "next/link";

/** Every main thing a learner can do, in one place, so nothing hides behind a tab. */
export const PLAN_WAYS = [
  { href: "/roadmap?view=mine", title: "My fitted roadmap", note: "Skims what you've proven", hi: ["मेरे हिसाब का roadmap", "जो साबित है, उस पर बस नज़र"] },
  { href: "/roadmap?view=all", title: "The full roadmap", note: "Every topic, in order", hi: ["पूरा roadmap", "हर topic, क्रम से"] },
  { href: "/plan/job", title: "Plan from a job ad", note: "Paste it, see your gaps", hi: ["Job ad से plan", "Paste करें, कमियाँ देखें"] },
  { href: "/plan", title: "Plan my time", note: "3 days to 3 months", hi: ["मेरे समय का plan", "3 दिन से 3 महीने"] },
  { href: "/readiness", title: "Job readiness", note: "Score per role, what to do next", hi: ["Job readiness", "हर role का score, आगे क्या करें"] },
] as const;

export const PRACTICE_WAYS = [
  { href: "/questions", title: "Interview questions", note: "Reworded each time", hi: ["Interview के सवाल", "हर बार नए शब्दों में"] },
  { href: "/drills/ai-code", title: "Review AI code", note: "Spot the bug before it ships", hi: ["AI के code का review", "Ship होने से पहले bug पकड़ें"] },
  { href: "/interview", title: "Interview room", note: "30 min, no help", hi: ["Interview room", "30 मिनट, कोई मदद नहीं"] },
  { href: "/mistakes", title: "My mistakes", note: "Your repeat slips, with drills", hi: ["मेरी गलतियाँ", "बार-बार की गलतियाँ, drills के साथ"] },
  { href: "/daily", title: "Daily challenge", note: "3 questions, keeps your streak", hi: ["Daily challenge", "3 सवाल, streak बनी रहती है"] },
  { href: "/assess", title: "Timed online test", note: "Campus OA and product styles", hi: ["Timed online test", "Campus OA और product styles"] },
  { href: "/visualise", title: "Code visualiser", note: "Watch code run line by line", hi: ["Code visualiser", "Code को line by line चलते देखें"] },
] as const;

export function FeatureLinks({
  title,
  items,
  lang = "en",
}: {
  title: string;
  items: readonly { href: string; title: string; note: string; hi?: readonly [string, string] }[];
  lang?: "en" | "hi";
}) {
  return (
    <div>
      <p className="kicker">{title}</p>
      <ul className="mt-3 border-t border-dashed border-rule">
        {items.map((it) => (
          <li key={it.href}>
            <Link href={it.href} className="group flex items-baseline justify-between gap-3 py-2.5 border-b border-dashed border-rule">
              <span className="font-semibold text-[15.5px] group-hover:text-red transition-colors">{lang === "hi" && it.hi ? it.hi[0] : it.title}</span>
              <span className="text-[13.5px] text-ink-3 text-right">{lang === "hi" && it.hi ? it.hi[1] : it.note}</span>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}

/**
 * The one switch between "my path" and "the full roadmap". Big on purpose: it's the first
 * thing a learner looks for after the check, and the first thing a visitor wants without it.
 */
export function RoadmapSwitch({
  current,
  track,
  placed,
  lang = "en",
}: {
  lang?: "en" | "hi";
  /** Which view is showing, or null on pages that only link to the roadmap. */
  current: "mine" | "all" | null;
  /** Leave out to show the learner's own subject. */
  track?: string;
  /** False when the learner hasn't taken the check, so "my path" can't be fitted yet. */
  placed: boolean;
}) {
  const t = track ? `track=${track}&` : "";
  const hi = lang === "hi";
  const sides = [
    {
      key: "mine" as const,
      href: placed ? `/roadmap?${t}view=mine` : "/check",
      title: hi ? "मेरा path" : "My path",
      body: placed
        ? hi
          ? "आपके हिसाब से। जो साबित है, उस पर बस नज़र डालनी है।"
          : "Fitted to you. What you've proven is a skim."
        : hi
          ? "इसे अपने हिसाब का बनाने के लिए 5 मिनट का check दें"
          : "Take the 5-minute check to fit it to you",
    },
    {
      key: "all" as const,
      href: `/roadmap?${t}view=all`,
      title: hi ? "पूरा roadmap" : "Full roadmap",
      body: hi ? "हर topic क्रम से, किसी check की ज़रूरत नहीं" : "Every topic in order, no check needed",
    },
  ];
  return (
    <div className="grid grid-cols-2 border-[1.5px] border-ink bg-paper" role="tablist" aria-label={hi ? "कौन-सा roadmap" : "Which roadmap"}>
      {sides.map((s, k) => {
        const on = current === s.key;
        return (
          <Link
            key={s.key}
            href={s.href}
            role="tab"
            aria-selected={on}
            className={`block px-4 py-4 md:px-6 md:py-5 transition-colors ${k === 1 ? "border-l-[1.5px] border-ink" : ""} ${
              on ? "bg-ink text-paper" : "hover:bg-paper-2"
            }`}
          >
            <span className="flex items-center gap-2.5">
              <span
                aria-hidden
                className={`inline-block w-4 h-4 rounded-full border-[1.5px] ${on ? "border-paper bg-red" : "border-ink"}`}
              />
              <span className="display text-[21px] md:text-[26px] leading-tight">{s.title}</span>
            </span>
            <span className={`block mt-1.5 text-[14.5px] md:text-[16px] ${on ? "text-paper/80" : "text-ink-2"}`}>{s.body}</span>
          </Link>
        );
      })}
    </div>
  );
}

/** Three big doors into planning, for pages where a learner has no plan yet. */
export function PlanDoors({ withRoadmap = true, lang = "en" }: { withRoadmap?: boolean; lang?: "en" | "hi" }) {
  const hi = lang === "hi";
  const doors = [
    hi
      ? { href: "/roadmap?view=all", title: "पूरा roadmap", body: "Python का हर topic क्रम से। अभी खोलें, कोई check नहीं चाहिए।" }
      : { href: "/roadmap?view=all", title: "Full roadmap", body: "Every Python topic in order. Open it now, no check needed." },
    hi
      ? { href: "/plan", title: "मेरे दिनों का plan", body: "3 दिन या 3 महीने। जो आता है, उस पर बस नज़र डालनी होगी।" }
      : { href: "/plan", title: "Plan my days", body: "3 days or 3 months. What you know becomes a skim." },
    hi
      ? { href: "/plan/job", title: "Job ad से", body: "Requirements paste करें, अपनी कमियाँ देखें, उनके लिए plan बनाएँ।" }
      : { href: "/plan/job", title: "From a job ad", body: "Paste the requirements, see your gaps, plan for them." },
  ].filter((d) => withRoadmap || d.href !== "/roadmap?view=all");
  return (
    <div className={`grid gap-4 ${doors.length === 3 ? "sm:grid-cols-3" : "sm:grid-cols-2"}`}>
      {doors.map((d) => (
        <Link key={d.href} href={d.href} className="sheet p-5 lift block">
          <span className="block display text-[23px]">{d.title} →</span>
          <span className="block mt-2 text-[15.5px] text-ink-2">{d.body}</span>
        </Link>
      ))}
    </div>
  );
}

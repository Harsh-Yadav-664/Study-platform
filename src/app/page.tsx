import Link from "next/link";
import { Logo } from "@/components/Logo";
import { roadmapTotals } from "@/content/roadmap";
import { getServerSession } from "@/server/auth";
import { PUBLIC_PATHS } from "@/server/views";

export const dynamic = "force-dynamic";

const LADDER = [
  "Guess first",
  "The idea, in 3 minutes",
  "Predict the output",
  "Put the lines in order",
  "Fix the bug",
  "Review AI-written code",
  "Write it yourself",
  "Say it back",
  "Solo check",
];

const WHY = [
  {
    k: "01",
    title: "Hints first. The answer when you choose.",
    body: "Answers seen too early feel like learning and fade. The coach starts with a nudge and works up. If you want the answer, it's one tap away.",
  },
  {
    k: "02",
    title: "Small steps, not walls of text.",
    body: "Every idea is a 3-minute read with an analogy and a line-by-line trace. Then you do something with it straight away.",
  },
  {
    k: "03",
    title: "Patterns, not memorised answers.",
    body: "You predict, reorder, fix and review code before you write it. That's what makes a solution survive when the interviewer rewords the question.",
  },
  {
    k: "04",
    title: "One honest number: solved alone.",
    body: "No XP, no streak guilt. We count first tries with no hints. That's what an interview measures, so it's what we measure.",
  },
];

export default async function Landing() {
  const session = await getServerSession();
  const totals = roadmapTotals();
  const cta = session ? { href: "/today", label: "Continue where you left off" } : { href: "/start", label: "Start the 5-minute check" };

  return (
    <div className="min-h-screen">
      <header className="border-b-[1.5px] border-ink bg-paper">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 h-16 flex items-center">
          <Logo />
          <div className="ml-auto flex items-center gap-5 text-[14px]">
            {!session && (
              <Link href="/login" className="link-quiet">
                Sign in
              </Link>
            )}
            <Link href={cta.href} className="btn btn-sm">
              {session ? "Open my day" : "Start free"}
            </Link>
          </div>
        </div>
      </header>

      <section className="mx-auto max-w-[1200px] px-5 md:px-8 pt-14 md:pt-20 pb-16 grid lg:grid-cols-[1.15fr_1fr] gap-12 items-center">
        <div>
          <p className="kicker">Learning that fits you</p>
          <h1 className="display text-[44px] md:text-[64px] mt-4">
            Python that fits you. <em>Three days or three months.</em>
          </h1>
          <p className="mt-6 text-[18px] text-ink-2 max-w-[56ch] leading-relaxed">
            LogicForge finds what you already know, skips it, and sizes the rest to the time you have: from your first
            variable to interview questions to how Python works inside. Nothing skipped, only shortened.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-5">
            <Link href={cta.href} className="btn text-[16px] px-6 py-3">
              {cta.label}
            </Link>
            <span className="text-[14px] text-ink-3">No account needed. Nothing to install.</span>
          </div>
          <p className="mt-6 font-mono text-[12.5px] text-ink-3">
            {totals.topics} topics · {totals.cards} interview questions · {totals.twists} twisted wordings · {totals.checks} quick checks
          </p>
        </div>

        <figure className="sheet p-6 md:p-7 relative" aria-label="Example question">
          <span className="tag">RUNG 3 · PREDICT</span>
          <p className="display text-[26px] mt-4">
            What does this print? <em>Guess first.</em>
          </p>
          <pre className="codeblock mt-4 text-[14px]">
            <span className="block"><span className="ln">1</span>a = [1, 2]</span>
            <span className="hl"><span className="ln">2</span>b = a</span>
            <span className="block"><span className="ln">3</span>b.append(3)</span>
            <span className="block"><span className="ln">4</span>print(a)</span>
          </pre>
          <div className="mt-4 grid grid-cols-2 gap-2.5">
            {["[1, 2]", "[1, 2, 3]", "[3, 1, 2]", "Error"].map((o, i) => (
              <div key={o} className="choice" data-selected={i === 1}>
                <span className="letter">{"ABCD"[i]}</span>
                {o}
              </div>
            ))}
          </div>
          <figcaption className="margin-note mt-6 text-[16px]">
            Line 2 doesn&apos;t copy the list. It gives the same list a second name.
          </figcaption>
        </figure>
      </section>

      <section className="border-y-[1.5px] border-ink bg-paper-3">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-14 grid md:grid-cols-3 gap-10">
          {[
            ["1", "Check", "Ten quick questions find where you really are. Skipping counts as “don't know”, so you never start too far ahead."],
            ["2", "Plan your time", "Give it your days and minutes. Every topic stays in; what you know gets a skim, the rest gets the depth your time allows."],
            ["3", "Learn and prove it", "Brief or in-depth reading, hands-on ladders, spaced recall, and a timed interview room with no help."],
          ].map(([n, t, b]) => (
            <div key={n}>
              <span className="font-display text-[48px] leading-none text-red italic">{n}</span>
              <h2 className="display text-[26px] mt-2">{t}</h2>
              <p className="mt-2 text-ink-2">{b}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 grid lg:grid-cols-[1fr_1.3fr] gap-12">
        <div>
          <p className="kicker">Every skill, the same ladder</p>
          <ol className="mt-5">
            {LADDER.map((r, i) => (
              <li key={r} className="flex items-center gap-3 py-2.5 border-b border-dashed border-rule">
                <span className="w-7 h-7 rounded-full border-[1.5px] border-ink flex items-center justify-center font-mono text-[11px]">
                  {i + 1}
                </span>
                <span className={i === 5 ? "font-semibold" : ""}>
                  {r}
                  {i === 5 && <span className="ml-2 text-[12px] font-mono text-red">the skill nobody teaches</span>}
                </span>
              </li>
            ))}
          </ol>
        </div>
        <div className="grid sm:grid-cols-2 gap-5 content-start">
          {WHY.map((w) => (
            <div key={w.k} className="sheet p-5">
              <span className="font-mono text-[12px] text-ink-3">{w.k}</span>
              <h3 className="display text-[21px] mt-1">{w.title}</h3>
              <p className="mt-2 text-[14.5px] text-ink-2">{w.body}</p>
            </div>
          ))}
        </div>
      </section>

      <section className="mx-auto max-w-[1200px] px-5 md:px-8 pb-20">
        <p className="kicker">Pick a goal. Missing basics get added for you.</p>
        <div className="mt-5 grid sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {PUBLIC_PATHS.map((p) => (
            <div key={p.id} className="sheet-soft p-5 flex flex-col">
              <h3 className="display text-[22px]">{p.title}</h3>
              <p className="mt-2 text-[14px] text-ink-2 flex-1">{p.blurb}</p>
              <p className="mt-4 font-mono text-[12px] text-ink-3">{p.skills} skills on your map</p>
            </div>
          ))}
        </div>
        <div className="mt-12 dashed p-6 md:p-8 flex flex-col md:flex-row md:items-center gap-5">
          <p className="display text-[26px] flex-1">
            Five minutes from now you&apos;ll know exactly what you don&apos;t know. <em>That&apos;s the start.</em>
          </p>
          <Link href={cta.href} className="btn">
            {cta.label}
          </Link>
        </div>
      </section>

      <footer className="border-t-[1.5px] border-ink">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-6 flex flex-wrap gap-5 text-[13px] text-ink-3">
          <span>LogicForge</span>
          <Link href="/directions" className="link-quiet">
            Design directions
          </Link>
        </div>
      </footer>
    </div>
  );
}

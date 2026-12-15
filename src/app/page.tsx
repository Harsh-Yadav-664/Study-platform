import Link from "next/link";
import { GuessDemo } from "@/components/home/GuessDemo";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { roadmapTotals, stages } from "@/content/roadmap";
import { getServerSession } from "@/server/auth";

export const dynamic = "force-dynamic";

const QUIT_FIXES = [
  {
    why: "“I don't have time for a 40-hour course.”",
    fix: "Give it your days and minutes. Three days or three months, every topic stays in; only the depth changes.",
  },
  {
    why: "“It started too easy, then suddenly I was lost.”",
    fix: "A 5-minute check finds your level. When a step fights back, a slower route breaks it into smaller pieces.",
  },
  {
    why: "“I watched the answer and thought I'd learned it.”",
    fix: "Hints come one at a time, then the best approaches, then the answer only if you ask. We count what you solved alone.",
  },
];

const FAQ = [
  {
    q: "I've never written code. Is this for me?",
    a: "Yes. Press “start me at zero” on the check and the roadmap begins at installing Python and your first variable. Nothing is assumed.",
  },
  {
    q: "I build things with AI but don't understand the code. Will this help?",
    a: "That's who it was built for first. Every topic has “an AI wrote this” questions: you read realistic AI code and find the bug before it ships.",
  },
  {
    q: "Do I need to install anything?",
    a: "No. Code runs in your browser. Installing Python on your own machine is the first topic, for when you're ready.",
  },
  {
    q: "What happens to the job description I paste?",
    a: "It's matched against a fixed list of skills on our server and thrown away. It isn't stored and it isn't sent to an AI.",
  },
  {
    q: "Do I need an account?",
    a: "No. You start as a guest. Add an email whenever you want to keep your progress, and everything moves across.",
  },
];

const i = (n: number) => ({ ["--i" as string]: n });

export default async function Landing() {
  const session = await getServerSession();
  const py = roadmapTotals("python");
  const ml = roadmapTotals("ai-ml");
  const pyStages = stages("python");
  const start = session ? "/today" : "/start";
  const startJob = session ? "/plan/job" : "/start?next=/plan/job";

  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={Boolean(session)} />

      {/* ---------- hero ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 pt-12 md:pt-20 pb-14 grid lg:grid-cols-[1.1fr_1fr] gap-10 lg:gap-14 items-center">
        <div className="stagger">
          <p className="kicker" style={i(0)}>
            Python, from zero to interview-ready
          </p>
          <h1 className="display text-[42px] sm:text-[52px] md:text-[62px] mt-4" style={i(1)}>
            Skip what you know. <em>Learn the rest in the time you have.</em>
          </h1>
          <p className="mt-6 text-[19px] text-ink-2 max-w-[54ch] leading-relaxed" style={i(2)}>
            A 5-minute check finds your gaps. Then you get a roadmap fitted to you, to a job ad, or the full syllabus in order, sized to
            three days or three months.
          </p>
          <div className="mt-8 flex flex-wrap items-center gap-4" style={i(3)}>
            <Link href={start} className="btn text-[17px] px-6 py-3">
              {session ? "Continue where you left off" : "Find my level, free"}
            </Link>
            <Link href={startJob} className="btn btn-paper text-[17px] px-6 py-3">
              Plan from a job ad
            </Link>
          </div>
          <p className="mt-5 text-[15px] text-ink-3" style={i(4)}>
            {!session && "No account, nothing to install. "}
            <Link href="/syllabus" className="link-quiet">
              See the full syllabus
            </Link>
          </p>
        </div>
        <GuessDemo />
      </section>

      {/* ---------- numbers ---------- */}
      <section className="border-y-[1.5px] border-ink bg-ink text-paper">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-8 grid grid-cols-2 md:grid-cols-4 gap-6">
          {[
            [py.topics, "Python topics, each brief or in depth"],
            [py.cards, "interview questions"],
            [py.twists, "twisted rewordings of them"],
            [py.checks, `quick checks, ${py.reviews} on AI-written code`],
          ].map(([n, label]) => (
            <div key={String(label)}>
              <p className="font-display text-[40px] md:text-[48px] leading-none">{n}</p>
              <p className="mt-2 text-[15px] text-paper/75">{label}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ---------- three ways to plan ---------- */}
      <section id="plans" className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20 scroll-mt-20">
        <p className="kicker">Three ways to plan</p>
        <h2 className="display text-[34px] md:text-[44px] mt-3 max-w-[22ch]">
          Your roadmap, <em>your way.</em>
        </h2>
        <div className="mt-10 grid lg:grid-cols-3 gap-6">
          <PlanCard
            n="1"
            title="Fitted to you"
            body="The check marks what you already know. Your roadmap skims that and spends your time on the rest."
            href={start}
            cta="Take the 5-minute check"
          >
            <div className="space-y-2.5">
              {[
                ["Variables and types", "known", "skim"],
                ["Loops and range", "known", "skim"],
                ["Dictionaries", "shaky", "prove it"],
                ["Mutability and copying", "not_learned", "learn"],
                ["Decorators", "not_learned", "learn"],
              ].map(([t, s, note]) => (
                <div key={t} className="flex items-center gap-2.5 text-[15px]">
                  <span className={`sw sw-${s}`} />
                  <span className={s === "known" ? "text-ink-3 line-through decoration-ink-4" : ""}>{t}</span>
                  <span className="ml-auto font-mono text-[12.5px] text-ink-3">{note}</span>
                </div>
              ))}
            </div>
          </PlanCard>
          <PlanCard
            n="2"
            title="The full roadmap"
            body={`All ${py.topics} Python topics in ${py.stages} stages, in order, from installing Python to how it works inside.`}
            href="/syllabus"
            cta="Browse the syllabus"
          >
            <ol className="space-y-1.5">
              {pyStages.slice(0, 6).map((s) => (
                <li key={s.id} className="flex items-baseline gap-2.5 text-[15px]">
                  <span className="font-display italic text-red w-5">{s.no}</span>
                  <span>{s.title}</span>
                  <span className="ml-auto font-mono text-[12.5px] text-ink-3">{s.topics.length}</span>
                </li>
              ))}
              <li className="text-[14px] text-ink-3 pl-7">+ {pyStages.length - 6} more stages</li>
            </ol>
          </PlanCard>
          <PlanCard
            n="3"
            title="From a job ad"
            body="Paste the requirements. See what you already cover, what to study, and get a plan that ends before the interview."
            href={startJob}
            cta="Paste a job ad"
          >
            <p className="font-mono text-[13.5px] leading-relaxed text-ink-2">
              …strong <mark className="bg-moss-soft px-0.5">Python</mark>, <mark className="bg-moss-soft px-0.5">REST APIs</mark>,{" "}
              <mark className="bg-mustard-soft px-0.5">pytest</mark>, <mark className="bg-red-soft px-0.5">asyncio</mark> and{" "}
              <mark className="bg-mustard-soft px-0.5">type hints</mark>…
            </p>
            <div className="mt-4 flex flex-wrap gap-2 text-[13.5px]">
              <span className="border border-ink px-2 py-0.5 bg-moss-soft">2 covered</span>
              <span className="border border-ink px-2 py-0.5 bg-mustard-soft">2 to firm up</span>
              <span className="border border-ink px-2 py-0.5 bg-red-soft">1 new</span>
            </div>
          </PlanCard>
        </div>

        {/* time sizing */}
        <div className="mt-8 sheet p-6 md:p-8 grid md:grid-cols-[1fr_1.4fr] gap-8 items-center">
          <div>
            <h3 className="display text-[28px]">
              Three days or three months. <em>Same topics.</em>
            </h3>
            <p className="mt-3 text-[16.5px] text-ink-2">
              Less time makes each topic briefer, never skipped. Miss a day and the rest of the plan re-fits to the days left.
            </p>
          </div>
          <div className="space-y-4">
            {[
              ["3 days", "1 h a day", 18, "brief view, key checks"],
              ["3 weeks", "45 min a day", 55, "brief + interview questions"],
              ["3 months", "30 min a day", 100, "in depth, every check"],
            ].map(([d, m, w, note]) => (
              <div key={String(d)}>
                <div className="flex flex-wrap items-baseline justify-between gap-x-3 text-[15px]">
                  <span>
                    <b>{d}</b> <span className="text-ink-3">· {m}</span>
                  </span>
                  <span className="font-mono text-[13px] text-ink-3">{note}</span>
                </div>
                <div className="meter mt-1.5">
                  <i style={{ width: `${w}%`, background: "var(--color-red)" }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- inside every topic ---------- */}
      <section id="inside" className="border-t-[1.5px] border-ink bg-paper-3 scroll-mt-16">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
          <p className="kicker">How you learn</p>
          <h2 className="display text-[34px] md:text-[44px] mt-3 max-w-[24ch]">
            Not a wall of text. <em>Something to do every few minutes.</em>
          </h2>
          <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-3 gap-5">
            <Tile title="Brief or in depth" body="Every topic has a 5-minute version and a full one. Switch any time.">
              <div className="flex flex-wrap gap-2">
                <span className="pill" aria-pressed="true">
                  Brief · 5 min
                </span>
                <span className="pill">In depth · 22 min</span>
              </div>
            </Tile>
            <Tile title="Predict, reorder, fix" body="You guess the output, put lines in order and fix bugs before you write from scratch.">
              <pre className="codeblock text-[13.5px] !py-2.5">{"print(7 // 2, -7 // 2)\n# 3 -4   floor, not truncate"}</pre>
            </Tile>
            <Tile title="An AI wrote this" body="Read realistic AI-written code and spot the bug. The skill nobody teaches." accent>
              <pre className="codeblock text-[13.5px] !py-2.5">
                <span className="text-[#f2a65a]">{"# bug: every call shares one list\n"}</span>
                {"def add(item, items=[]):\n    items.append(item)\n    return items"}
              </pre>
            </Tile>
            <Tile title="Interview questions, reworded" body="Each question comes back worded differently, so you learn the idea, not the sentence.">
              <p className="text-[15px] font-semibold">Are dictionaries ordered?</p>
              <p className="mt-1.5 text-[14px] text-ink-3">Asked another way: “What could break if your code relies on dict order?”</p>
            </Tile>
            <Tile title="Hints before answers" body="A nudge, then the best approaches, then the answer only when you choose it.">
              <ol className="flex flex-wrap items-center gap-2 text-[14px]">
                {["Nudge", "Approaches", "Answer"].map((s, k) => (
                  <li key={s} className="flex items-center gap-2">
                    <span className={`border-[1.5px] border-ink px-2.5 py-0.5 ${k === 0 ? "bg-ink text-paper" : ""}`}>{s}</span>
                    {k < 2 && <span className="text-ink-3">→</span>}
                  </li>
                ))}
              </ol>
            </Tile>
            <Tile title="Interview room" body="30 minutes, three questions, no help. A report on what held up.">
              <p className="font-mono text-[30px] leading-none">
                29:41 <span className="text-[13px] text-ink-3 align-middle">no hints</span>
              </p>
            </Tile>
          </div>
          <div className="mt-5 grid md:grid-cols-2 gap-5">
            <Tile title="Your mistakes, named" body="We spot your repeat slips, like off-by-one slices, and give you exercises aimed at each one.">
              <p className="text-[15px]">
                <b>Off-by-one in range()</b> <span className="text-ink-3">· 4 times this week</span>
              </p>
            </Tile>
            <Tile title="Reviews before you forget" body="Proven skills come back as short checks, spaced out so they stick until the interview.">
              <div className="flex flex-wrap gap-1.5">
                {[1, 2, 4, 7, 15].map((d) => (
                  <span key={d} className="border border-ink px-2 py-0.5 font-mono text-[13px]">
                    day {d}
                  </span>
                ))}
              </div>
            </Tile>
          </div>
        </div>
      </section>

      {/* ---------- why people quit ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
        <p className="kicker">Why people give up on coding sites</p>
        <h2 className="display text-[34px] md:text-[44px] mt-3">
          Three reasons. <em>Three fixes.</em>
        </h2>
        <div className="mt-10 grid md:grid-cols-3 gap-6">
          {QUIT_FIXES.map((x) => (
            <div key={x.why} className="border-t-[3px] border-ink pt-5">
              <p className="font-display italic text-[22px] leading-snug">{x.why}</p>
              <p className="mt-3 text-[16.5px] text-ink-2">{x.fix}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ---------- syllabus preview ---------- */}
      <section className="border-y-[1.5px] border-ink bg-paper-2">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <div>
              <p className="kicker">The Python syllabus</p>
              <h2 className="display text-[34px] md:text-[44px] mt-3">
                Everything Python, <em>in one place.</em>
              </h2>
            </div>
            <Link href="/syllabus" className="btn btn-paper">
              See all {py.topics} topics
            </Link>
          </div>
          <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {pyStages.map((s) => (
              <Link key={s.id} href={`/syllabus#${s.id}`} className="sheet-soft p-4 lift block">
                <p className="flex items-baseline gap-2">
                  <span className="font-display italic text-red text-[20px]">{s.no}</span>
                  <span className="font-semibold text-[16px]">{s.title}</span>
                </p>
                <p className="mt-1.5 text-[14px] text-ink-3 line-clamp-2">{s.topics.map((t) => t.title).join(" · ")}</p>
                <p className="mt-2 font-mono text-[12.5px] text-ink-3">{s.topics.length} topics</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- tracks ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
        <p className="kicker">Subjects</p>
        <h2 className="display text-[34px] md:text-[44px] mt-3">
          Python first. <em>More on the way.</em>
        </h2>
        <div className="mt-10 grid md:grid-cols-3 gap-5">
          <TrackCard
            title="Python"
            state="Complete"
            body={`${py.topics} topics from zero through internals, coding rounds and real projects, plus hands-on lessons and an interview room.`}
            href="/syllabus"
          />
          <TrackCard
            title="AI and ML"
            state="Growing"
            body={`${ml.topics} topics: maths, NumPy, pandas, models, deep learning and LLM apps.`}
            href="/syllabus?track=ai-ml"
          />
          <TrackCard
            title="DSA in Python"
            state="Practice ready"
            body="Hands-on lessons on the patterns behind most coding rounds. Its full roadmap isn't written yet."
            href={start}
          />
        </div>
      </section>

      {/* ---------- FAQ ---------- */}
      <section id="faq" className="border-t-[1.5px] border-ink bg-paper-3 scroll-mt-16">
        <div className="mx-auto max-w-[900px] px-5 md:px-8 py-16 md:py-20">
          <p className="kicker">Questions</p>
          <h2 className="display text-[34px] md:text-[44px] mt-3">Before you start</h2>
          <div className="mt-8 border-t-[1.5px] border-ink">
            {FAQ.map((f) => (
              <details key={f.q} className="theory-item border-b border-dashed border-rule py-1">
                <summary className="py-3.5 text-[17.5px] font-semibold cursor-pointer">{f.q}</summary>
                <p className="pb-4 text-[16.5px] text-ink-2 max-w-[64ch]">{f.a}</p>
              </details>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- final CTA ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16">
        <div className="sheet p-7 md:p-10 flex flex-col md:flex-row md:items-center gap-6">
          <p className="display text-[28px] md:text-[34px] flex-1">
            Five minutes from now you&apos;ll know exactly what you don&apos;t know. <em>That&apos;s the start.</em>
          </p>
          <Link href={start} className="btn text-[17px] px-6 py-3">
            {session ? "Open my day" : "Find my level, free"}
          </Link>
        </div>
      </section>

      <SiteFooter />
    </div>
  );
}

function PlanCard({
  n,
  title,
  body,
  href,
  cta,
  children,
}: {
  n: string;
  title: string;
  body: string;
  href: string;
  cta: string;
  children: React.ReactNode;
}) {
  return (
    <div className="sheet p-6 flex flex-col">
      <p className="flex items-baseline gap-3">
        <span className="font-display italic text-red text-[40px] leading-none">{n}</span>
        <span className="display text-[26px]">{title}</span>
      </p>
      <p className="mt-3 text-[16.5px] text-ink-2">{body}</p>
      <div className="mt-5 flex-1 border-t border-dashed border-rule pt-5">{children}</div>
      <Link href={href} className="btn btn-ink mt-6 self-start">
        {cta} →
      </Link>
    </div>
  );
}

function Tile({ title, body, children, accent }: { title: string; body: string; children: React.ReactNode; accent?: boolean }) {
  return (
    <div className={`sheet p-5 flex flex-col gap-4 ${accent ? "outline outline-[3px] outline-red -outline-offset-[6px]" : ""}`}>
      <div>
        <h3 className="display text-[22px]">{title}</h3>
        <p className="mt-1.5 text-[15.5px] text-ink-2">{body}</p>
      </div>
      <div className="mt-auto">{children}</div>
    </div>
  );
}

function TrackCard({ title, state, body, href }: { title: string; state: string; body: string; href: string }) {
  return (
    <Link href={href} className="sheet p-6 lift block">
      <div className="flex items-center justify-between gap-3">
        <h3 className="display text-[26px]">{title}</h3>
        <span className={`font-mono text-[12.5px] px-2 py-0.5 border border-ink ${state === "Complete" ? "bg-moss-soft" : "bg-paper-3"}`}>
          {state}
        </span>
      </div>
      <p className="mt-3 text-[16px] text-ink-2">{body}</p>
    </Link>
  );
}

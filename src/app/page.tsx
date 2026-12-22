import Link from "next/link";
import { GuessDemo } from "@/components/home/GuessDemo";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { roadmapTotals, stages } from "@/content/roadmap";
import { getServerSession } from "@/server/auth";
import { inLang } from "@/lib/i18n/server";

export const dynamic = "force-dynamic";

const FAQ = [
  {
    q: "Can I see the roadmap without taking the check?",
    a: "Yes. Press “Open the Python roadmap” and every topic is there in order, no questions asked. Take the check later if you want the roadmap fitted to you.",
  },
  {
    q: "I've never written code. Is this for me?",
    a: "Yes. The roadmap begins at installing Python and your first variable. On the check, press “start me at zero” and nothing is assumed.",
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

async function LandingBody() {
  const session = await getServerSession();
  const signedIn = Boolean(session);
  const py = roadmapTotals("python");
  const ml = roadmapTotals("ai-ml");
  const pyStages = stages("python");
  const check = signedIn ? "/check" : "/start";
  const startJob = signedIn ? "/plan/job" : "/start?next=/plan/job";
  const startPlan = signedIn ? "/plan" : "/start?next=/plan";
  const practice = signedIn ? "/practice" : "/start";

  const FEATURES = [
    { id: "f-roadmap", title: "The full roadmap", note: "Open it now, no test" },
    { id: "f-fitted", title: "A path fitted to you", note: "5-minute check" },
    { id: "f-time", title: "3 days or 3 months", note: "Plans that fit your time" },
    { id: "f-job", title: "Plan from a job ad", note: "See your gaps" },
    { id: "f-hints", title: "Hints, then the answer", note: "You choose when" },
    { id: "f-theory", title: "Theory, diagrams, videos", note: "Inside every topic" },
    { id: "f-ai", title: "Find the bug in AI code", note: "The skill nobody teaches" },
    { id: "f-interview", title: "Interview practice", note: "Reworded, timed, no help" },
  ];

  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={signedIn} />

      {/* ---------- hero ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 pt-10 md:pt-16 pb-12 grid lg:grid-cols-[1.15fr_1fr] gap-10 lg:gap-14 items-center">
        <div className="stagger">
          <p className="text-[13px] sm:text-[15px] font-mono uppercase tracking-[0.12em] text-red" style={i(0)}>
            Python, from zero to interview-ready
          </p>
          <h1 className="display text-[42px] sm:text-[54px] md:text-[64px] mt-4" style={i(1)}>
            Every Python topic. <em>Fitted to you, or all of it.</em>
          </h1>
          <p className="mt-6 text-[19px] md:text-[20px] text-ink-2 max-w-[52ch] leading-relaxed" style={i(2)}>
            Open the full roadmap right now, or take a 5-minute check and skip what you already know. Then size it to three days or three
            months.
          </p>
          <div className="mt-8 grid sm:grid-cols-[auto_auto] gap-3 sm:gap-4 justify-start" style={i(3)}>
            <OpenRoadmap signedIn={signedIn} className="btn text-[18px] px-7 py-3.5 text-center">
              Open the Python roadmap
            </OpenRoadmap>
            <Link href={check} className="btn btn-paper text-[18px] px-7 py-3.5 text-center">
              Find my level in 5 min
            </Link>
          </div>
          <p className="mt-4 text-[15.5px] text-ink-3" style={i(4)}>
            No test needed to look around. No account, nothing to install.{" "}
            <Link href={startJob} className="link-quiet">
              Or plan from a job ad
            </Link>
          </p>
        </div>
        <GuessDemo />
      </section>

      {/* ---------- what you get: one glance at every feature ---------- */}
      <section className="border-y-[1.5px] border-ink bg-ink text-paper">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-10 md:py-12">
          <h2 className="display text-[30px] md:text-[38px]">
            What you get. <em className="!text-ember">All of it, one click away.</em>
          </h2>
          <div className="mt-7 grid grid-cols-2 lg:grid-cols-4 gap-3">
            {FEATURES.map((f, k) => (
              <a
                key={f.id}
                href={`#${f.id}`}
                className="group block border-[1.5px] border-paper/40 p-4 md:p-5 hover:bg-paper hover:text-ink transition-colors"
              >
                <span className="font-display italic text-ember group-hover:text-red text-[22px] leading-none">
                  {String(k + 1).padStart(2, "0")}
                </span>
                <span className="block mt-2 font-semibold text-[17px] md:text-[19px] leading-snug">{f.title}</span>
                <span className="block mt-1 text-[14px] md:text-[15px] opacity-75">{f.note}</span>
              </a>
            ))}
          </div>
          <p className="mt-7 font-mono text-[14.5px] text-paper/75">
            {py.topics} Python topics · {py.cards} interview questions · {py.twists} rewordings · {py.checks} quick checks ·{" "}
            {py.diagrams} diagrams · {py.videos} video clips
          </p>
        </div>
      </section>

      {/* ---------- 01 the full roadmap ---------- */}
      <Feature
        id="f-roadmap"
        n="01"
        label="The full roadmap"
        title={
          <>
            See everything. <em>No test first.</em>
          </>
        }
        body={`All ${py.topics} Python topics in ${py.stages} stages, in the order they build on each other: from installing Python to coding rounds, real projects and how Python works inside.`}
        points={["Open it in one click, as a guest", "Each topic has a 5-minute brief and an in-depth view", "Took the check? Switch between your path and the full list any time"]}
        cta={
          <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3">
            Open the Python roadmap →
          </OpenRoadmap>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <div className="grid grid-cols-2 border-[1.5px] border-ink text-[15px]">
              <span className="px-3 py-2.5 text-ink-2">My path</span>
              <span className="px-3 py-2.5 bg-ink text-paper border-l-[1.5px] border-ink font-semibold">Full roadmap</span>
            </div>
            <ol className="mt-4 divide-y divide-dashed divide-rule">
              {pyStages.slice(0, 8).map((s) => (
                <li key={s.id} className="flex items-baseline gap-3 py-2 text-[16px]">
                  <span className="font-display italic text-red w-6">{s.no}</span>
                  <span className="font-medium">{s.title}</span>
                  <span className="ml-auto font-mono text-[13px] text-ink-3 whitespace-nowrap">{s.topics.length} topics</span>
                </li>
              ))}
            </ol>
            <Link href="/syllabus" className="mt-3 inline-block text-[15px] link-quiet">
              + {pyStages.length - 8} more stages. See every topic
            </Link>
          </div>
        }
      />

      {/* ---------- 02 fitted ---------- */}
      <Feature
        id="f-fitted"
        n="02"
        flip
        band
        label="Your own path"
        title={
          <>
            Skip what you know. <em>Learn only the gaps.</em>
          </>
        }
        body="Ten quick questions that get harder when you're right and easier when you're not. What you already know turns into a quick skim, so your time goes to what you don't."
        points={["Familiar skills are proven with two solo questions, then skipped", "Never coded? Start at zero, nothing assumed", "A slower route kicks in when a step fights back"]}
        cta={
          <Link href={check} className="btn text-[17px] px-6 py-3">
            Take the 5-minute check →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">YOUR PATH AFTER THE CHECK</p>
            <div className="mt-4 space-y-3">
              {[
                ["Variables and types", "known", "skim · 2 min"],
                ["Loops and range", "known", "skim · 2 min"],
                ["Dictionaries", "shaky", "prove it"],
                ["Mutability and copying", "not_learned", "learn · 18 min"],
                ["Decorators", "not_learned", "learn · 22 min"],
              ].map(([t, s, note]) => (
                <div key={t} className="flex items-center gap-3 text-[16.5px]">
                  <span className={`sw sw-${s}`} />
                  <span className={s === "known" ? "text-ink-3 line-through decoration-ink-4" : "font-medium"}>{t}</span>
                  <span className="ml-auto font-mono text-[13px] text-ink-3">{note}</span>
                </div>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap gap-2 text-[14px]">
              <span className="border border-ink px-2.5 py-1 bg-moss-soft">2 proven</span>
              <span className="border border-ink px-2.5 py-1 bg-mustard-soft">1 to prove</span>
              <span className="border border-ink px-2.5 py-1 bg-red-soft">2 to learn</span>
            </div>
          </div>
        }
      />

      {/* ---------- 03 time ---------- */}
      <Feature
        id="f-time"
        n="03"
        label="Plans that fit your time"
        title={
          <>
            Three days or three months. <em>Same topics.</em>
          </>
        }
        body="Give it your days and minutes a day. Less time makes each topic briefer, never skipped. Miss a day and the rest of the plan re-fits to the days left."
        points={["Every day lists exactly what to read and practise", "Topics you proved come back as short recall", "Works with your own path, the full roadmap or a job ad"]}
        cta={
          <Link href={startPlan} className="btn text-[17px] px-6 py-3">
            Plan my days →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6 space-y-5">
            {[
              ["3 days", "1 h a day", 18, "brief view, key checks"],
              ["3 weeks", "45 min a day", 55, "brief + interview questions"],
              ["3 months", "30 min a day", 100, "in depth, every check"],
            ].map(([d, m, w, note]) => (
              <div key={String(d)}>
                <div className="flex flex-wrap items-baseline justify-between gap-x-3">
                  <span className="text-[18px]">
                    <b>{d}</b> <span className="text-ink-3 text-[15.5px]">· {m}</span>
                  </span>
                  <span className="font-mono text-[13px] text-ink-3">{note}</span>
                </div>
                <div className="meter mt-2">
                  <i style={{ width: `${w}%`, background: "var(--color-red)" }} />
                </div>
              </div>
            ))}
            <p className="border-t border-dashed border-rule pt-4 text-[15px] text-ink-2">
              <b className="text-ink">Day 4 of 21:</b> Dictionaries (brief, 6 min) · Sets (brief, 5 min) · 3 interview questions
            </p>
          </div>
        }
      />

      {/* ---------- 04 job ad ---------- */}
      <Feature
        id="f-job"
        n="04"
        flip
        band
        label="From a job ad"
        title={
          <>
            Paste the job ad. <em>Get the plan for it.</em>
          </>
        }
        body="See what you already cover, what to firm up and what's new, then get a day-by-day plan that ends before the interview. Skills we don't teach yet are named, not hidden."
        points={["Matched on our server against a fixed skill list", "Your text isn't stored or sent to an AI", "Pick how many days you have and it plans to fit"]}
        cta={
          <Link href={startJob} className="btn text-[17px] px-6 py-3">
            Paste a job ad →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">BACKEND DEVELOPER · REQUIREMENTS</p>
            <p className="mt-3 font-mono text-[15px] leading-relaxed text-ink-2">
              …strong <mark className="bg-moss-soft px-0.5">Python</mark>, <mark className="bg-moss-soft px-0.5">REST APIs</mark>,{" "}
              <mark className="bg-mustard-soft px-0.5">pytest</mark>, <mark className="bg-red-soft px-0.5">asyncio</mark>,{" "}
              <mark className="bg-mustard-soft px-0.5">SQL</mark> and <mark className="bg-red-soft px-0.5">Docker</mark>…
            </p>
            <div className="mt-5 grid grid-cols-3 gap-2 text-center">
              {[
                ["2", "covered", "bg-moss-soft"],
                ["2", "to firm up", "bg-mustard-soft"],
                ["2", "new", "bg-red-soft"],
              ].map(([n, l, bg]) => (
                <div key={l} className={`border-[1.5px] border-ink py-3 ${bg}`}>
                  <p className="font-display text-[30px] leading-none">{n}</p>
                  <p className="mt-1 text-[14px]">{l}</p>
                </div>
              ))}
            </div>
            <p className="mt-4 text-[15px] text-ink-2">
              <b className="text-ink">Plan:</b> 14 days, 45 min a day, the gaps first.
            </p>
          </div>
        }
      />

      {/* ---------- 05 hints ---------- */}
      <Feature
        id="f-hints"
        n="05"
        label="Stuck? You decide how much help"
        title={
          <>
            A nudge, then the approaches. <em>The answer only if you ask.</em>
          </>
        }
        body="Most sites show the solution and you feel like you learned it. Here help comes one step at a time, and we count what you solved on your own."
        points={["Hints arrive one at a time, smallest first", "Then the best ways to approach it, compared", "Then the full solution, only when you choose it"]}
        cta={
          <Link href={practice} className="btn text-[17px] px-6 py-3">
            Try a practice problem →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-semibold text-[17px]">Return the first number that appears twice.</p>
            <ol className="mt-4 space-y-3">
              {[
                ["Hint 1", "What do you need to remember about numbers you've already seen?", true],
                ["Hint 2", "A set answers “have I seen this?” in one step.", true],
                ["Approaches", "Nested loops, O(n²) · Sort first, O(n log n) · A set, O(n)", false],
                ["Solution", "Shown only when you choose it", false],
              ].map(([t, body, open], k) => (
                <li key={String(t)} className={`border-[1.5px] border-ink p-3 ${open ? "bg-paper-2" : "bg-paper-3 text-ink-3"}`}>
                  <p className="flex items-center gap-2 font-mono text-[13px] uppercase tracking-wide">
                    <span className={`w-5 h-5 grid place-items-center border border-ink text-[12px] ${open ? "bg-ink text-paper" : ""}`}>{k + 1}</span>
                    {t}
                  </p>
                  <p className="mt-1.5 text-[15.5px]">{body}</p>
                </li>
              ))}
            </ol>
          </div>
        }
      />

      {/* ---------- 06 theory ---------- */}
      <Feature
        id="f-theory"
        n="06"
        flip
        band
        label="Theory, diagrams and videos"
        title={
          <>
            Read it, see it, <em>watch it.</em>
          </>
        }
        body={`Every topic explains the idea in plain words, brief or in depth. ${py.diagrams} diagrams show what's happening in memory, and ${py.videos} short clips from well-known Python talks play right inside the lesson.`}
        points={["Theory sits beside the question. Open it when you want it", "Diagrams for the ideas that words make hard", "Video clips load only when you press play"]}
        cta={
          <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3">
            Open a topic →
          </OpenRoadmap>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <div className="flex flex-wrap gap-2">
              <span className="pill" aria-pressed="true">
                Brief · 5 min
              </span>
              <span className="pill">In depth · 22 min</span>
            </div>
            <p className="mt-4 text-[16px] text-ink-2">
              <b className="text-ink">Names point at objects.</b> <code className="font-mono text-[14.5px]">b = a</code> doesn&apos;t copy the list.
              It adds a second name for the same one.
            </p>
            <svg viewBox="0 0 320 110" fill="var(--color-ink)" className="mt-4 w-full max-w-[360px]" role="img" aria-label="Two names, a and b, pointing at one list">
              <rect x="8" y="14" width="44" height="30" fill="var(--color-paper-2)" stroke="var(--color-ink)" strokeWidth="1.5" />
              <text x="30" y="34" textAnchor="middle" fontFamily="var(--font-mono)" fontSize="15">a</text>
              <rect x="8" y="66" width="44" height="30" fill="var(--color-paper-2)" stroke="var(--color-ink)" strokeWidth="1.5" />
              <text x="30" y="86" textAnchor="middle" fontFamily="var(--font-mono)" fontSize="15">b</text>
              <path d="M52 29 L188 52" stroke="var(--color-red)" strokeWidth="2" />
              <path d="M52 81 L188 60" stroke="var(--color-red)" strokeWidth="2" />
              <rect x="190" y="38" width="122" height="36" fill="var(--color-mustard-soft)" stroke="var(--color-ink)" strokeWidth="1.5" />
              <text x="251" y="61" textAnchor="middle" fontFamily="var(--font-mono)" fontSize="15">[1, 2, 3]</text>
            </svg>
            <div className="mt-4 border-[1.5px] border-ink bg-ink text-paper flex items-center gap-4 p-3">
              <span className="w-11 h-11 shrink-0 grid place-items-center bg-red text-paper text-[18px]" aria-hidden>
                ▶
              </span>
              <span className="text-[15px]">
                <span className="block font-semibold">Facts and myths about Python names and values</span>
                <span className="block text-paper/70 text-[13.5px]">Talk clip · plays inside the lesson</span>
              </span>
            </div>
          </div>
        }
      />

      {/* ---------- 07 AI code ---------- */}
      <Feature
        id="f-ai"
        n="07"
        label="An AI wrote this"
        title={
          <>
            Read AI code. <em>Find the bug before it ships.</em>
          </>
        }
        body={`If you build with AI, this is the skill that matters most and the one nobody teaches. ${py.reviews} questions show realistic AI-written code with one quiet bug for you to catch.`}
        points={["Real slips: shared defaults, off-by-one, silent type changes", "Explained after you answer, never before", "A whole drill set when you want more"]}
        cta={
          <Link href={signedIn ? "/drills/ai-code" : "/start"} className="btn text-[17px] px-6 py-3">
            Review AI code →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">AN AI WROTE THIS. WHAT GOES WRONG?</p>
            <pre className="codeblock mt-3 text-[14.5px]">
              {"def add(item, items=[]):\n    items.append(item)\n    return items\n\nadd(1)\nprint(add(2))"}
            </pre>
            <div className="mt-4 grid gap-2">
              <span className="choice">
                <span className="letter">A</span>Prints [2]
              </span>
              <span className="choice" data-state="right">
                <span className="letter">B</span>Prints [1, 2]: every call shares one list
              </span>
            </div>
          </div>
        }
      />

      {/* ---------- 08 interview ---------- */}
      <Feature
        id="f-interview"
        n="08"
        flip
        band
        label="Interview practice"
        title={
          <>
            Questions reworded. <em>A room with no help.</em>
          </>
        }
        body={`${py.cards} interview questions and ${py.twists} other wordings of them, so you learn the idea and not the sentence. When you're ready, the interview room gives you 30 minutes and three questions with no hints.`}
        points={["Questions come back right before you'd forget them", "Your repeat mistakes are named, with drills for each", "A report on what held up after every interview"]}
        cta={
          <Link href={signedIn ? "/questions" : "/start"} className="btn text-[17px] px-6 py-3">
            Practise interview questions →
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-semibold text-[17px]">Are dictionaries ordered?</p>
            <p className="mt-2 text-[15.5px] text-ink-2">
              <span className="font-mono text-[13px] text-ink-3">ASKED ANOTHER WAY · </span>
              What could break if your code relies on dict order?
            </p>
            <div className="mt-5 border-[1.5px] border-ink bg-paper-3 p-4 flex items-center gap-4">
              <p className="font-mono text-[34px] leading-none">29:41</p>
              <p className="text-[15px] text-ink-2">
                <b className="text-ink">Interview room</b>
                <br />
                Question 1 of 3 · no hints
              </p>
            </div>
            <p className="mt-4 text-[15px]">
              <b>Off-by-one in range()</b> <span className="text-ink-3">· 4 times this week · 3 drills</span>
            </p>
          </div>
        }
      />

      {/* ---------- syllabus preview ---------- */}
      <section className="border-y-[1.5px] border-ink bg-paper-2">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <h2 className="display text-[34px] md:text-[46px]">
              Everything Python, <em>in one place.</em>
            </h2>
            <OpenRoadmap signedIn={signedIn} className="btn btn-paper text-[16.5px]">
              Open all {py.topics} topics →
            </OpenRoadmap>
          </div>
          <div className="mt-10 grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {pyStages.map((s) => (
              <Link key={s.id} href={`/syllabus#${s.id}`} className="sheet-soft p-4 lift block">
                <p className="flex items-baseline gap-2">
                  <span className="font-display italic text-red text-[20px]">{s.no}</span>
                  <span className="font-semibold text-[16.5px]">{s.title}</span>
                </p>
                <p className="mt-1.5 text-[14.5px] text-ink-3 line-clamp-2">{s.topics.map((t) => t.title).join(" · ")}</p>
                <p className="mt-2 font-mono text-[13px] text-ink-3">{s.topics.length} topics</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- tracks ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
        <h2 className="display text-[34px] md:text-[46px]">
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
            href={practice}
          />
        </div>
      </section>

      {/* ---------- FAQ ---------- */}
      <section id="faq" className="border-t-[1.5px] border-ink bg-paper-3 scroll-mt-16">
        <div className="mx-auto max-w-[900px] px-5 md:px-8 py-16 md:py-20">
          <h2 className="display text-[34px] md:text-[46px]">Before you start</h2>
          <div className="mt-8 border-t-[1.5px] border-ink">
            {FAQ.map((f) => (
              <details key={f.q} className="theory-item border-b border-dashed border-rule py-1">
                <summary className="py-4 text-[18px] font-semibold cursor-pointer">{f.q}</summary>
                <p className="pb-4 text-[17px] text-ink-2 max-w-[64ch]">{f.a}</p>
              </details>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- final CTA ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16">
        <div className="sheet p-7 md:p-10">
          <p className="display text-[30px] md:text-[40px] max-w-[24ch]">
            Look around first, <em>or find your level now.</em>
          </p>
          <div className="mt-7 flex flex-col sm:flex-row gap-3 sm:gap-4">
            <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3 text-center">
              Open the Python roadmap
            </OpenRoadmap>
            <Link href={check} className="btn btn-paper text-[17px] px-6 py-3 text-center">
              Find my level in 5 min
            </Link>
          </div>
        </div>
      </section>

      <SiteFooter />
    </div>
  );
}

/** One feature, big: a numbered label, a large heading, three plain points, a button and a picture of it. */
function Feature({
  id,
  n,
  label,
  title,
  body,
  points,
  cta,
  visual,
  flip,
  band,
}: {
  id: string;
  n: string;
  label: string;
  title: React.ReactNode;
  body: string;
  points: string[];
  cta: React.ReactNode;
  visual: React.ReactNode;
  flip?: boolean;
  band?: boolean;
}) {
  return (
    <section id={id} className={`scroll-mt-16 border-b-[1.5px] border-ink ${band ? "bg-paper-3" : ""}`}>
      <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-14 md:py-20 grid lg:grid-cols-2 gap-10 lg:gap-16 items-center">
        <div className={flip ? "lg:order-2" : ""}>
          <p className="flex items-center gap-3">
            <span className="font-display italic text-red text-[40px] md:text-[48px] leading-none">{n}</span>
            <span className="font-mono text-[14px] md:text-[15px] uppercase tracking-[0.1em] text-ink-2">{label}</span>
          </p>
          <h2 className="display text-[36px] md:text-[48px] mt-4">{title}</h2>
          <p className="mt-5 text-[18px] md:text-[19px] text-ink-2 leading-relaxed max-w-[54ch]">{body}</p>
          <ul className="mt-6 space-y-2.5">
            {points.map((p) => (
              <li key={p} className="flex gap-3 text-[17px]">
                <span className="text-moss font-bold" aria-hidden>
                  ✓
                </span>
                <span>{p}</span>
              </li>
            ))}
          </ul>
          <div className="mt-8">{cta}</div>
        </div>
        <div className={flip ? "lg:order-1" : ""}>{visual}</div>
      </div>
    </section>
  );
}

function TrackCard({ title, state, body, href }: { title: string; state: string; body: string; href: string }) {
  return (
    <Link href={href} className="sheet p-6 lift block">
      <div className="flex items-center justify-between gap-3">
        <h3 className="display text-[26px]">{title}</h3>
        <span className={`font-mono text-[13px] px-2 py-0.5 border border-ink ${state === "Complete" ? "bg-moss-soft" : "bg-paper-3"}`}>
          {state}
        </span>
      </div>
      <p className="mt-3 text-[16.5px] text-ink-2">{body}</p>
    </Link>
  );
}

export default async function Landing() {
  return inLang(() => LandingBody());
}

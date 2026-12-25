import Link from "next/link";
import { GuessDemo } from "@/components/home/GuessDemo";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { hasRoadmap, roadmapTotals } from "@/content/roadmap";
import { allProblems, problemTotals } from "@/content/problems";
import { DIFF_CLASS, DIFF_LABEL } from "@/components/problems/labels";
import { getTrack, TRACK_IDS } from "@/content/tracks";
import { getServerSession } from "@/server/auth";
import { inLang } from "@/lib/i18n/server";
import { contentLang } from "@/content/i18n/lang";
import { fill, homeCopy } from "@/components/home/copy";

export const dynamic = "force-dynamic";


const i = (n: number) => ({ ["--i" as string]: n });

async function LandingBody() {
  const session = await getServerSession();
  const signedIn = Boolean(session);
  const c = homeCopy(contentLang());
  const all = roadmapTotals();
  const lang = contentLang();
  const check = signedIn ? "/check" : "/start";
  const startJob = signedIn ? "/plan/job" : "/start?next=/plan/job";
  const startPlan = signedIn ? "/plan" : "/start?next=/plan";
  
  const go = (href: string) => (signedIn ? href : `/start?next=${encodeURIComponent(href)}`);
  const pt = problemTotals();
  const sampleIds = ["pair-with-target", "longest-password-run-no-repeat", "island-count-on-survey-map", "typo-fix-min-keystrokes", "largest-rectangle-under-skyline", "cp-lca-family-tree-distance"];
  const pool = allProblems();
  const sample = [...sampleIds.map((id) => pool.find((p) => p.id === id)).filter((p) => p !== undefined), ...pool.filter((p) => p.difficulty !== "easy")].filter((p, k, a) => a.indexOf(p) === k).slice(0, 6);
  const PILLAR_HREF = ["/syllabus", "/problems", go("/assess"), startPlan];
  const FEATURES = [
    { id: "f-roadmap", title: c.feat0t, note: c.feat0n, href: "/syllabus" },
    { id: "f-problems", title: c.featPt, note: c.featPn, href: "/problems" },
    { id: "f-fitted", title: c.feat1t, note: c.feat1n, href: check },
    { id: "f-time", title: c.feat2t, note: c.feat2n, href: startPlan },
    { id: "f-job", title: c.feat3t, note: c.feat3n, href: startJob },
    { id: "f-theory", title: c.feat5t, note: c.feat5n, href: "/syllabus" },
    { id: "f-ai", title: c.feat6t, note: c.feat6n, href: go("/drills/ai-code") },
    { id: "f-interview", title: c.feat7t, note: c.feat7n, href: go("/interview") },
    { id: "f-daily", title: c.feat8t, note: c.feat8n, href: go("/daily") },
    { id: "f-tests", title: c.feat9t, note: c.feat9n, href: go("/assess") },
    { id: "f-visual", title: c.feat10t, note: c.feat10n, href: go("/visualise") },
    { id: "f-hindi", title: c.feat11t, note: c.feat11n, href: go("/glossary") },
  ];

  return (
    <div className="min-h-screen">
      <SiteHeader signedIn={signedIn} />

      {/* ---------- hero ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 pt-10 md:pt-16 pb-12 grid lg:grid-cols-[1.15fr_1fr] gap-10 lg:gap-14 items-center">
        <div className="stagger">
          <p className="text-[13px] sm:text-[15px] font-mono uppercase tracking-[0.12em] text-red" style={i(0)}>
            {c.kicker}
          </p>
          <h1 className="display text-[42px] sm:text-[54px] md:text-[64px] mt-4" style={i(1)}>
            {c.h1a} <em>{c.h1b}</em>
          </h1>
          <p className="mt-6 text-[19px] md:text-[20px] text-ink-2 max-w-[52ch] leading-relaxed" style={i(2)}>
            {fill(c.lead, { problems: pt.problems })}
          </p>
          <div className="mt-8 grid sm:grid-cols-[auto_auto] gap-3 sm:gap-4 justify-start" style={i(3)}>
            <a href="#subjects" className="btn text-[18px] px-7 py-3.5 text-center">
              {c.openPy}
            </a>
            <Link href="/problems" className="btn btn-paper text-[18px] px-7 py-3.5 text-center">
              {c.tryProblem}
            </Link>
          </div>
          <p className="mt-4 text-[15.5px] text-ink-3" style={i(4)}>
            <Link href={check} className="link-quiet">
              {c.findLevel}
            </Link>{" "}
            ·{" "}
            <Link href={startJob} className="link-quiet">
              {c.orJob}
            </Link>
          </p>
        </div>
        <GuessDemo />
      </section>

      {/* ---------- four pillars: what LogicForge is, in one glance ---------- */}
      <section className="border-y-[1.5px] border-ink bg-paper-2">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-12 md:py-14">
          <h2 className="display text-[30px] md:text-[40px]">
            {c.pillarsA} <em>{c.pillarsB}</em>
          </h2>
          <div className="mt-7 grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {c.pillars.map((pl, k) => (
              <Link key={pl.t} href={PILLAR_HREF[k]} className={`sheet lift p-5 flex flex-col ${k === 1 ? "ring-2 ring-red" : ""}`}>
                <span className="font-display italic text-red text-[26px] leading-none">{String(k + 1).padStart(2, "0")}</span>
                <span className="mt-2 display text-[26px]">{pl.t}</span>
                <span className="mt-2 text-[15.5px] text-ink-2 flex-1">{fill(pl.b, { problems: pt.problems })}</span>
                <span className="mt-4 text-[15px] font-semibold text-red">{pl.link} →</span>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- subjects: every track, one click away ---------- */}
      <section id="subjects" className="mx-auto max-w-[1200px] px-5 md:px-8 pt-12 md:pt-14 pb-14 scroll-mt-16">
        <h2 className="display text-[30px] md:text-[40px]">
          {c.pyFirstA} <em>{c.pyFirstB}</em>
        </h2>
        <div className="mt-6 grid sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {TRACK_IDS.filter((id) => hasRoadmap(id)).map((id) => {
            const tr = getTrack(id);
            const body =
              id === "python" ? fill(c.tPyBody, { n: roadmapTotals(id).topics })
              : id === "ai-ml" ? fill(c.tMlBody, { n: roadmapTotals(id).topics })
              : id === "dsa" ? fill(c.tDsaBody, { n: roadmapTotals(id).topics })
              : lang === "hi" ? tr.hi.blurb : tr.blurb;
            return (
              <div key={id} className="sheet p-5 flex flex-col">
                <div className="flex items-baseline justify-between gap-3">
                  <h3 className="display text-[24px]">{lang === "hi" ? tr.hi.title : tr.title}</h3>
                  <span className="font-mono text-[13px] text-ink-3 whitespace-nowrap">
                    {fill(c.topicsN, { n: roadmapTotals(id).topics })}
                  </span>
                </div>
                <p className="mt-2 text-[15.5px] text-ink-2 flex-1">{body}</p>
                <OpenRoadmap signedIn={signedIn} track={id} className="btn btn-paper mt-4 self-start text-[15.5px] px-4 py-2">
                  {c.openIt}
                </OpenRoadmap>
              </div>
            );
          })}
        </div>
      </section>

      {/* ---------- the problem bank: the part to try first ---------- */}
      <section id="f-problems" className="scroll-mt-16 border-y-[1.5px] border-ink">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-14 md:py-20 grid lg:grid-cols-2 gap-10 lg:gap-16 items-center">
          <div>
            <p className="font-mono text-[14px] uppercase tracking-[0.1em] text-red">{c.probKicker}</p>
            <h2 className="display text-[36px] md:text-[48px] mt-3">
              {c.probA} <em>{c.probB}</em>
            </h2>
            <p className="mt-5 text-[18px] md:text-[19px] text-ink-2 leading-relaxed max-w-[54ch]">{c.probBody}</p>
            <ul className="mt-6 space-y-2.5">
              {c.probPoints.map((p) => (
                <li key={p} className="flex gap-3 text-[17px]">
                  <span className="text-moss font-bold" aria-hidden>
                    ✓
                  </span>
                  <span>{fill(p, { problems: pt.problems, easy: pt.easy, medium: pt.medium, hard: pt.hard })}</span>
                </li>
              ))}
            </ul>
            <Link href="/problems" className="btn mt-8 text-[17px] px-6 py-3">
              {c.probOpen} →
            </Link>
          </div>
          <ol className="sheet divide-y divide-dashed divide-rule">
            {sample.map((p) => (
              <li key={p.id}>
                <Link href={`/problems/${p.id}`} className="flex items-baseline gap-3 px-5 py-3.5 hover:bg-paper-2">
                  <span className="flex-1 text-[16.5px] font-medium">{p.title}</span>
                  <span className="hidden sm:inline text-[13px] text-ink-3">{p.patterns[0]}</span>
                  <span className={`font-mono text-[13.5px] ${DIFF_CLASS[p.difficulty]}`}>{DIFF_LABEL[p.difficulty]}</span>
                </Link>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* ---------- 05 hints ---------- */}
      <Feature
        id="f-hints"
        n="+"
        label={c.f5label}
        title={
          <>
            {c.f5a} <em>{c.f5b}</em>
          </>
        }
        body={c.f5body}
        points={c.f5p}
        cta={
          <Link href="/problems" className="btn text-[17px] px-6 py-3">
            {c.tryPractice}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-semibold text-[17px]">{c.dupQ}</p>
            <ol className="mt-4 space-y-3">
              {c.demoHints.map(([t, body, open], k) => (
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

      {/* ---------- what you get: one glance at every feature ---------- */}
      <section className="border-y-[1.5px] border-ink bg-ink text-paper">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-10 md:py-12">
          <h2 className="display text-[30px] md:text-[38px]">
            {c.boxA} <em className="!text-ember">{c.boxB}</em>
          </h2>
          <div className="mt-7 grid grid-cols-2 lg:grid-cols-4 gap-3">
            {FEATURES.map((f, k) => (
              <Link
                key={f.id}
                href={f.href}
                className="group block border-[1.5px] border-paper/40 p-4 md:p-5 hover:bg-paper hover:text-ink transition-colors"
              >
                <span className="font-display italic text-ember group-hover:text-red text-[22px] leading-none">
                  {String(k + 1).padStart(2, "0")}
                </span>
                <span className="block mt-2 font-semibold text-[17px] md:text-[19px] leading-snug">{f.title}</span>
                <span className="block mt-1 text-[14px] md:text-[15px] opacity-75">{f.note}</span>
              </Link>
            ))}
          </div>
          <p className="mt-7 font-mono text-[14.5px] text-paper/75">
            {fill(c.counts + " " + c.probCount, { problems: pt.problems,  topics: all.topics, cards: all.cards, twists: all.twists, checks: all.checks, diagrams: all.diagrams, videos: all.videos })}
          </p>
        </div>
      </section>

      {/* ---------- FAQ ---------- */}
      <section id="faq" className="border-t-[1.5px] border-ink bg-paper-3 scroll-mt-16">
        <div className="mx-auto max-w-[900px] px-5 md:px-8 py-16 md:py-20">
          <h2 className="display text-[34px] md:text-[46px]">{c.beforeStart}</h2>
          <div className="mt-8 border-t-[1.5px] border-ink">
            {c.faq.map((f) => (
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
            {c.lookA} <em>{c.lookB}</em>
          </p>
          <div className="mt-7 flex flex-col sm:flex-row gap-3 sm:gap-4">
            <a href="#subjects" className="btn text-[17px] px-6 py-3 text-center">
              {c.openPy}
            </a>
            <Link href={check} className="btn btn-paper text-[17px] px-6 py-3 text-center">
              {c.findLevel}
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

export default async function Landing() {
  return inLang(() => LandingBody());
}

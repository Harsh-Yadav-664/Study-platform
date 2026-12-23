import Link from "next/link";
import { GuessDemo } from "@/components/home/GuessDemo";
import { SiteFooter, SiteHeader } from "@/components/home/SiteHeader";
import { OpenRoadmap } from "@/components/OpenRoadmap";
import { hasRoadmap, roadmapTotals, stages } from "@/content/roadmap";
import { getTrack } from "@/content/tracks";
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
  const py = roadmapTotals("python");
  const ml = roadmapTotals("ai-ml");
  const pyStages = stages("python");
  const check = signedIn ? "/check" : "/start";
  const startJob = signedIn ? "/plan/job" : "/start?next=/plan/job";
  const startPlan = signedIn ? "/plan" : "/start?next=/plan";
  const practice = signedIn ? "/practice" : "/start";

  const FEATURES = [
    { id: "f-roadmap", title: c.feat0t, note: c.feat0n },
    { id: "f-fitted", title: c.feat1t, note: c.feat1n },
    { id: "f-time", title: c.feat2t, note: c.feat2n },
    { id: "f-job", title: c.feat3t, note: c.feat3n },
    { id: "f-hints", title: c.feat4t, note: c.feat4n },
    { id: "f-theory", title: c.feat5t, note: c.feat5n },
    { id: "f-ai", title: c.feat6t, note: c.feat6n },
    { id: "f-interview", title: c.feat7t, note: c.feat7n },
    { id: "f-daily", title: c.feat8t, note: c.feat8n },
    { id: "f-tests", title: c.feat9t, note: c.feat9n },
    { id: "f-visual", title: c.feat10t, note: c.feat10n },
    { id: "f-hindi", title: c.feat11t, note: c.feat11n },
  ];
  const go = (href: string) => (signedIn ? href : `/start?next=${encodeURIComponent(href)}`);
  const MORE = [
    { id: "f-daily", title: c.more0t, body: c.more0b, href: go("/daily") },
    { id: "f-tests", title: c.more1t, body: c.more1b, href: go("/assess") },
    { id: "f-visual", title: c.more2t, body: c.more2b, href: go("/visualise") },
    { id: "f-hindi", title: c.more3t, body: c.more3b, href: go("/glossary") },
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
            {c.lead}
          </p>
          <div className="mt-8 grid sm:grid-cols-[auto_auto] gap-3 sm:gap-4 justify-start" style={i(3)}>
            <OpenRoadmap signedIn={signedIn} className="btn text-[18px] px-7 py-3.5 text-center">
              {c.openPy}
            </OpenRoadmap>
            <Link href={check} className="btn btn-paper text-[18px] px-7 py-3.5 text-center">
              {c.findLevel}
            </Link>
          </div>
          <p className="mt-4 text-[15.5px] text-ink-3" style={i(4)}>
            {c.noTest}{" "}
            <Link href={startJob} className="link-quiet">
              {c.orJob}
            </Link>
          </p>
        </div>
        <GuessDemo />
      </section>

      {/* ---------- what you get: one glance at every feature ---------- */}
      <section className="border-y-[1.5px] border-ink bg-ink text-paper">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-10 md:py-12">
          <h2 className="display text-[30px] md:text-[38px]">
            {c.getA} <em className="!text-ember">{c.getB}</em>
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
            {fill(c.counts, { topics: py.topics, cards: py.cards, twists: py.twists, checks: py.checks, diagrams: py.diagrams, videos: py.videos })}
          </p>
        </div>
      </section>

      {/* ---------- 01 the full roadmap ---------- */}
      <Feature
        id="f-roadmap"
        n="01"
        label={c.f1label}
        title={
          <>
            {c.f1a} <em>{c.f1b}</em>
          </>
        }
        body={fill(c.f1body, { topics: py.topics, stages: py.stages })}
        points={c.f1p}
        cta={
          <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3">
            {c.openPyArrow}
          </OpenRoadmap>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <div className="grid grid-cols-2 border-[1.5px] border-ink text-[15px]">
              <span className="px-3 py-2.5 text-ink-2">{c.myPath}</span>
              <span className="px-3 py-2.5 bg-ink text-paper border-l-[1.5px] border-ink font-semibold">{c.fullRm}</span>
            </div>
            <ol className="mt-4 divide-y divide-dashed divide-rule">
              {pyStages.slice(0, 8).map((s) => (
                <li key={s.id} className="flex items-baseline gap-3 py-2 text-[16px]">
                  <span className="font-display italic text-red w-6">{s.no}</span>
                  <span className="font-medium">{s.title}</span>
                  <span className="ml-auto font-mono text-[13px] text-ink-3 whitespace-nowrap">{fill(c.nTopics, { n: s.topics.length })}</span>
                </li>
              ))}
            </ol>
            <Link href="/syllabus" className="mt-3 inline-block text-[15px] link-quiet">
              {fill(c.moreStages, { n: pyStages.length - 8 })}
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
        label={c.f2label}
        title={
          <>
            {c.f2a} <em>{c.f2b}</em>
          </>
        }
        body={c.f2body}
        points={c.f2p}
        cta={
          <Link href={check} className="btn text-[17px] px-6 py-3">
            {c.takeCheck}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">{c.pathAfter}</p>
            <div className="mt-4 space-y-3">
              {c.demoPath.map(([t, s, note]) => (
                <div key={t} className="flex items-center gap-3 text-[16.5px]">
                  <span className={`sw sw-${s}`} />
                  <span className={s === "known" ? "text-ink-3 line-through decoration-ink-4" : "font-medium"}>{t}</span>
                  <span className="ml-auto font-mono text-[13px] text-ink-3">{note}</span>
                </div>
              ))}
            </div>
            <div className="mt-5 flex flex-wrap gap-2 text-[14px]">
              <span className="border border-ink px-2.5 py-1 bg-moss-soft">{c.proven2}</span>
              <span className="border border-ink px-2.5 py-1 bg-mustard-soft">{c.toProve1}</span>
              <span className="border border-ink px-2.5 py-1 bg-red-soft">{c.toLearn2}</span>
            </div>
          </div>
        }
      />

      {/* ---------- 03 time ---------- */}
      <Feature
        id="f-time"
        n="03"
        label={c.f3label}
        title={
          <>
            {c.f3a} <em>{c.f3b}</em>
          </>
        }
        body={c.f3body}
        points={c.f3p}
        cta={
          <Link href={startPlan} className="btn text-[17px] px-6 py-3">
            {c.planDays}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6 space-y-5">
            {c.demoTime.map(([d, m, w, note]) => (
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
              <b className="text-ink">{c.day4}</b> {c.day4body}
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
        label={c.f4label}
        title={
          <>
            {c.f4a} <em>{c.f4b}</em>
          </>
        }
        body={c.f4body}
        points={c.f4p}
        cta={
          <Link href={startJob} className="btn text-[17px] px-6 py-3">
            {c.pasteJob}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">{c.jdHead}</p>
            <p className="mt-3 font-mono text-[15px] leading-relaxed text-ink-2">
              …strong <mark className="bg-moss-soft px-0.5">Python</mark>, <mark className="bg-moss-soft px-0.5">REST APIs</mark>,{" "}
              <mark className="bg-mustard-soft px-0.5">pytest</mark>, <mark className="bg-red-soft px-0.5">asyncio</mark>,{" "}
              <mark className="bg-mustard-soft px-0.5">SQL</mark> and <mark className="bg-red-soft px-0.5">Docker</mark>…
            </p>
            <div className="mt-5 grid grid-cols-3 gap-2 text-center">
              {c.demoJd.map(([n, l, bg]) => (
                <div key={l} className={`border-[1.5px] border-ink py-3 ${bg}`}>
                  <p className="font-display text-[30px] leading-none">{n}</p>
                  <p className="mt-1 text-[14px]">{l}</p>
                </div>
              ))}
            </div>
            <p className="mt-4 text-[15px] text-ink-2">
              <b className="text-ink">{c.planL}</b> {c.planBody}
            </p>
          </div>
        }
      />

      {/* ---------- 05 hints ---------- */}
      <Feature
        id="f-hints"
        n="05"
        label={c.f5label}
        title={
          <>
            {c.f5a} <em>{c.f5b}</em>
          </>
        }
        body={c.f5body}
        points={c.f5p}
        cta={
          <Link href={practice} className="btn text-[17px] px-6 py-3">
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

      {/* ---------- 06 theory ---------- */}
      <Feature
        id="f-theory"
        n="06"
        flip
        band
        label={c.f6label}
        title={
          <>
            {c.f6a} <em>{c.f6b}</em>
          </>
        }
        body={fill(c.f6body, { diagrams: py.diagrams, videos: py.videos })}
        points={c.f6p}
        cta={
          <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3">
            {c.openTopic}
          </OpenRoadmap>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <div className="flex flex-wrap gap-2">
              <span className="pill" aria-pressed="true">
                {c.brief5}
              </span>
              <span className="pill">{c.deep22}</span>
            </div>
            <p className="mt-4 text-[16px] text-ink-2">
              <b className="text-ink">{c.namesPoint}</b> <code className="font-mono text-[14.5px]">b = a</code> {c.namesBody}
            </p>
            <svg viewBox="0 0 320 110" fill="var(--color-ink)" className="mt-4 w-full max-w-[360px]" role="img" aria-label={c.svgLabel}>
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
                <span className="block font-semibold">{c.talkTitle}</span>
                <span className="block text-paper/70 text-[13.5px]">{c.talkNote}</span>
              </span>
            </div>
          </div>
        }
      />

      {/* ---------- 07 AI code ---------- */}
      <Feature
        id="f-ai"
        n="07"
        label={c.f7label}
        title={
          <>
            {c.f7a} <em>{c.f7b}</em>
          </>
        }
        body={fill(c.f7body, { reviews: py.reviews })}
        points={c.f7p}
        cta={
          <Link href={signedIn ? "/drills/ai-code" : "/start"} className="btn text-[17px] px-6 py-3">
            {c.reviewAi}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-mono text-[13px] text-ink-3">{c.aiHead}</p>
            <pre className="codeblock mt-3 text-[14.5px]">
              {"def add(item, items=[]):\n    items.append(item)\n    return items\n\nadd(1)\nprint(add(2))"}
            </pre>
            <div className="mt-4 grid gap-2">
              <span className="choice">
                <span className="letter">A</span>
                {c.optA}
              </span>
              <span className="choice" data-state="right">
                <span className="letter">B</span>
                {c.optB}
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
        label={c.f8label}
        title={
          <>
            {c.f8a} <em>{c.f8b}</em>
          </>
        }
        body={fill(c.f8body, { cards: py.cards, twists: py.twists })}
        points={c.f8p}
        cta={
          <Link href={signedIn ? "/questions" : "/start"} className="btn text-[17px] px-6 py-3">
            {c.practiseQs}
          </Link>
        }
        visual={
          <div className="sheet p-5 md:p-6">
            <p className="font-semibold text-[17px]">{c.dictQ}</p>
            <p className="mt-2 text-[15.5px] text-ink-2">
              <span className="font-mono text-[13px] text-ink-3">{c.askedOther}</span>
              {c.dictTwist}
            </p>
            <div className="mt-5 border-[1.5px] border-ink bg-paper-3 p-4 flex items-center gap-4">
              <p className="font-mono text-[34px] leading-none">29:41</p>
              <p className="text-[15px] text-ink-2">
                <b className="text-ink">{c.ivRoom}</b>
                <br />
                {c.q1of3}
              </p>
            </div>
            <p className="mt-4 text-[15px]">
              <b>{c.offByOne}</b> <span className="text-ink-3">{c.offByOneNote}</span>
            </p>
          </div>
        }
      />

      {/* ---------- 09-12: habits, tests, visualiser, Hindi ---------- */}
      <section className="border-b-[1.5px] border-ink">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-14 md:py-20">
          <p className="flex items-center gap-3">
            <span className="font-display italic text-red text-[40px] md:text-[48px] leading-none">09</span>
            <span className="font-mono text-[14px] md:text-[15px] uppercase tracking-[0.1em] text-ink-2">{c.moreLabel}</span>
          </p>
          <h2 className="display text-[36px] md:text-[48px] mt-4">
            {c.moreA} <em>{c.moreB}</em>
          </h2>
          <div className="mt-8 grid md:grid-cols-2 gap-5">
            {MORE.map((m) => (
              <article key={m.id} id={m.id} className="sheet p-6 md:p-7 scroll-mt-20 flex flex-col">
                <h3 className="display text-[26px]">{m.title}</h3>
                <p className="mt-3 text-[17px] text-ink-2 leading-relaxed flex-1">{m.body}</p>
                <Link href={m.href} className="btn btn-paper mt-5 self-start">
                  {c.moreGo} →
                </Link>
              </article>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- syllabus preview ---------- */}
      <section className="border-y-[1.5px] border-ink bg-paper-2">
        <div className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
          <div className="flex flex-wrap items-end justify-between gap-4">
            <h2 className="display text-[34px] md:text-[46px]">
              {c.everyA} <em>{c.everyB}</em>
            </h2>
            <OpenRoadmap signedIn={signedIn} className="btn btn-paper text-[16.5px]">
              {fill(c.openAll, { n: py.topics })}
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
                <p className="mt-2 font-mono text-[13px] text-ink-3">{fill(c.nTopics, { n: s.topics.length })}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* ---------- tracks ---------- */}
      <section className="mx-auto max-w-[1200px] px-5 md:px-8 py-16 md:py-20">
        <h2 className="display text-[34px] md:text-[46px]">
          {c.pyFirstA} <em>{c.pyFirstB}</em>
        </h2>
        <div className="mt-10 grid md:grid-cols-3 gap-5">
          <TrackCard
            title={c.tPy}
            state={c.complete}
            done
            body={fill(c.tPyBody, { n: py.topics })}
            href="/syllabus"
          />
          <TrackCard
            title={c.tMl}
            state={c.growing}
            body={fill(c.tMlBody, { n: ml.topics })}
            href="/syllabus?track=ai-ml"
          />
          <TrackCard
            title={c.tDsa}
            state={c.practiceReady}
            body={fill(c.tDsaBody, { n: roadmapTotals("dsa").topics })}
            href={hasRoadmap("dsa") ? "/syllabus?track=dsa" : practice}
          />
        </div>
        <div className="mt-5 grid md:grid-cols-3 gap-5">
          {(["cpp", "java", "cp"] as const)
            .filter((id) => hasRoadmap(id))
            .map((id) => {
              const tr = getTrack(id);
              return (
                <TrackCard
                  key={id}
                  title={tr.title}
                  state={c.beingWritten}
                  body={fill(c.tNewBody, { blurb: tr.blurb, n: roadmapTotals(id).topics })}
                  href={`/syllabus?track=${id}`}
                />
              );
            })}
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
            <OpenRoadmap signedIn={signedIn} className="btn text-[17px] px-6 py-3 text-center">
              {c.openPy}
            </OpenRoadmap>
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

function TrackCard({ title, state, body, href, done }: { title: string; state: string; body: string; href: string; done?: boolean }) {
  return (
    <Link href={href} className="sheet p-6 lift block">
      <div className="flex items-center justify-between gap-3">
        <h3 className="display text-[26px]">{title}</h3>
        <span className={`font-mono text-[13px] px-2 py-0.5 border border-ink ${done ? "bg-moss-soft" : "bg-paper-3"}`}>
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

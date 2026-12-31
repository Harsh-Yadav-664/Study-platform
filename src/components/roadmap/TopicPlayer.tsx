"use client";

import Link from "next/link";
import { DIFF_CLASS, DIFF_LABEL } from "@/components/problems/labels";
import { useRef, useState, useTransition } from "react";
import { markTopicRead } from "@/server/actions/roadmap";
import type { TopicView } from "@/server/roadmap";
import { InlineMd, Markdown, headings } from "../Markdown";
import { ReadAloud } from "../ReadAloud";
import { Diagram } from "../media/Diagram";
import { VideoClip } from "../media/VideoClip";
import { CheckRunner } from "./CheckRunner";
import { depthLabel, tierLabel } from "./labels";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";
import { speechLangFor } from "@/lib/speech";
import { QuestionCard } from "./QuestionCard";
import { Tabs } from "./Tabs";
import { TopicTranslate } from "./TopicTranslate";
import { ExplainAgain } from "../teaching/ExplainAgain";
import { GuessFirst } from "../teaching/GuessFirst";
import { TeachBack } from "../teaching/TeachBack";
import { UsesPanel } from "../teaching/UsesPanel";

type Tab = "brief" | "deep";

export function TopicPlayer({ t }: { t: TopicView }) {
  const tr = useT();
  const lang = useLang();
  const [tab, setTab] = useState<Tab>(t.planDepth === "deep" ? "deep" : "brief");
  const [checking, setChecking] = useState(t.state === "recall");
  const [focus, setFocus] = useState<{ point: number; n: number } | null>(null);
  const [, start] = useTransition();
  const center = useRef<HTMLDivElement>(null);
  const checkRef = useRef<HTMLDivElement>(null);
  const toc = headings(t.deep);
  const diagrams = t.media.filter((m) => m.kind === "diagram");
  // Hindi learners see the Hindi-language videos first.
  const videos = t.media
    .filter((m) => m.kind === "video")
    .sort((a, b) => (lang === "hi" ? Number(b.lang === "hi") - Number(a.lang === "hi") : 0));

  function switchTab(next: Tab) {
    setTab(next);
    center.current?.scrollTo({ top: 0 });
  }

  function openCheck() {
    start(async () => {
      await markTopicRead({ topicId: t.id, depth: tab });
    });
    setChecking(true);
    requestAnimationFrame(() => checkRef.current?.scrollIntoView({ block: "start" }));
  }

  return (
    <div className="workspace mx-auto max-w-[1480px] grid lg:grid-cols-[250px_minmax(0,1fr)_340px]">
      {/* left: where you are and what this covers */}
      <aside className="pane lg:border-r-[1.5px] border-ink px-5 py-6 lg:py-8 order-1">
        <Link href="/roadmap" className="link-quiet text-[14px]">
          ← {tr("topic.backRoadmap")}
        </Link>
        <p className="kicker mt-5">
          {t.trackTitle} · {tf(lang, "topic.stageNo", { no: t.stageNo })} · {t.stageTitle}
        </p>
        <div className="hidden lg:block">
          <p className="kicker mt-6">{tr("topic.covers")}</p>
          <CoversList covers={t.covers} />
        </div>
        <details className="lg:hidden mt-4">
          <summary className="kicker cursor-pointer">{tf(lang, "topic.whatCovers", { n: t.covers.length })}</summary>
          <CoversList covers={t.covers} />
        </details>
        {tab === "deep" && toc.length > 1 && (
          <nav className="hidden lg:block mt-7" aria-label={tr("topic.contents")}>
            <p className="kicker">{tr("topic.contents")}</p>
            <ul className="mt-2 space-y-1 text-[14.5px]">
              {toc.map((h) => (
                <li key={h.id}>
                  <button
                    type="button"
                    className="text-left text-ink-2 hover:text-red transition-colors"
                    onClick={() => document.getElementById(h.id)?.scrollIntoView({ block: "start" })}
                  >
                    {h.title}
                  </button>
                </li>
              ))}
            </ul>
          </nav>
        )}
      </aside>

      {/* center: read, then check */}
      <div ref={center} className="pane px-5 md:px-10 py-6 lg:py-8 order-2 lg:border-r-[1.5px] border-ink">
        <div className="max-w-[72ch]">
          <h1 className="display text-[32px] md:text-[38px]">{t.title}</h1>
          <p className="mt-2 font-mono text-[13px] text-ink-3">
            {tierLabel(lang, t.tier)}
            {t.state === "done" && t.score && <> · {tf(lang, "topic.checked", { score: t.score })}</>}
            {t.state === "recall" && <span className="text-red"> · {tr("topic.dueRecall")}</span>}
            {t.planDepth && <> · {tf(lang, "topic.yourPlan", { depth: depthLabel(lang, t.planDepth).toLowerCase() })}</>}
          </p>

          {t.hook && (
            <div className="sheet p-4 mt-6 grid gap-3 sm:grid-cols-2" aria-label={tr("topic.hook")}>
              <div>
                <p className="kicker">{tr("topic.pictureIt")}</p>
                <Markdown text={t.hook.picture} className="mt-1 text-[15.5px] text-ink-2 hook-md" />
              </div>
              <div>
                <p className="kicker text-red">{tr("topic.remember")}</p>
                <Markdown text={t.hook.remember} className="mt-1 text-[15.5px] font-semibold hook-md" />
              </div>
            </div>
          )}

          {t.guess && <GuessFirst check={t.guess} seed={t.seed} />}

          <div className="mt-6">
            <Tabs
              label={tr("topic.howDeep")}
              value={tab}
              onChange={switchTab}
              tabs={[
                { id: "brief", label: depthLabel(lang, "brief"), note: tf(lang, "topic.min", { n: t.briefMin }) },
                { id: "deep", label: depthLabel(lang, "deep"), note: tf(lang, "topic.min", { n: t.deepMin }) },
              ]}
            />
          </div>
          <div className="mt-4 flex flex-wrap items-start gap-x-5 gap-y-2">
            <div className="min-w-0 flex-1">
              <ReadAloud text={tab === "brief" ? t.brief : t.deep} lang={speechLangFor(tab === "brief" ? t.brief : t.deep, lang)} />
            </div>
            {t.offerAiTranslation && <TopicTranslate topicId={t.id} depth={tab} />}
          </div>
          <div key={tab} className="enter mt-6">
            {diagrams.map((d) => (
              <div key={d.title} className="mb-7">
                <Diagram d={d} />
              </div>
            ))}
            <Markdown
              text={tab === "brief" ? t.brief : t.deep}
              terms={t.terms}
              className="text-[17px] leading-relaxed"
              defaultLang={t.lang}
              run={t.track !== "ai-ml"}
            />
          </div>

          {t.uses && <UsesPanel uses={t.uses} />}

          <ExplainAgain topicId={t.id} covers={t.covers} exclude={t.checkSet.ids} seed={t.seed} focus={focus} />
          <TeachBack topicId={t.id} covers={t.covers} onExplainPoint={(point) => setFocus((f) => ({ point, n: (f?.n ?? 0) + 1 }))} />

          <div ref={checkRef} className="mt-10 scroll-mt-6">
            {checking ? (
              <CheckRunner checks={t.checks} topicId={t.id} checkSet={t.checkSet} seed={t.seed} doneLabel={tr("topic.seeScore")} />
            ) : (
              <div className="dashed p-5 flex flex-wrap items-center gap-4">
                <p className="flex-1 min-w-[220px] text-[15.5px]">
                  {tf(lang, "topic.checkIntro", { n: t.checks.length, total: t.checkTotal })}
                </p>
                <button type="button" className="btn btn-sm" onClick={openCheck}>
                  {t.state === "done" ? tr("topic.checkAgain") : tr("topic.quickCheck")}
                </button>
              </div>
            )}
          </div>

          <div className="mt-10 mb-4 flex justify-between gap-4 text-[15px]">
            {t.prev ? (
              <Link href={`/roadmap/${t.prev.id}`} className="link-quiet">
                ← {t.prev.title}
              </Link>
            ) : (
              <span />
            )}
            {t.next && (
              <Link href={`/roadmap/${t.next.id}`} className="link-quiet text-right">
                {t.next.title} →
              </Link>
            )}
          </div>
        </div>
      </div>

      {/* right: interview questions and practice */}
      <aside className="pane bg-paper-3/70 px-5 py-6 lg:py-8 order-3 border-t-[1.5px] lg:border-t-0 border-ink">
        {t.skill && (
          <Link href={`/learn/${t.skill.id}`} className="sheet p-4 block lift">
            <span className="kicker">{tr("topic.handsOn")}</span>
            <p className="font-semibold mt-1">{t.skill.title}</p>
            <p className="text-[14.5px] text-ink-2 mt-1">
              {t.skill.status === "known" ? tr("topic.handsOnKnown") : tr("topic.handsOnNew")}
            </p>
          </Link>
        )}
        {videos.length > 0 && (
          <>
            <p className="kicker mt-7">{tr("topic.watch")}</p>
            <div className="mt-3 space-y-4">
              {videos.map((v) => (
                <VideoClip key={v.youtube} v={v} />
              ))}
            </div>
          </>
        )}
        {t.problems.length > 0 && (
          <>
            <p className="kicker mt-7">Practise it: graded problems</p>
            <ul className="mt-3 sheet divide-y divide-dashed divide-rule">
              {t.problems.map((p) => (
                <li key={p.id}>
                  <Link href={`/problems/${p.id}`} className="flex gap-3 items-baseline px-4 py-2.5 hover:bg-paper-2 text-[15.5px]">
                    <span className="flex-1 font-medium">{p.title}</span>
                    <span className={`font-mono text-[13px] ${DIFF_CLASS[p.difficulty]}`}>{DIFF_LABEL[p.difficulty]}</span>
                  </Link>
                </li>
              ))}
            </ul>
          </>
        )}
        <p className="kicker mt-7">{tr("topic.interviewQs")}</p>
        <p className="text-[14px] text-ink-3 mt-1">{tr("topic.interviewQsNote")}</p>
        <div className="mt-3 space-y-3">
          {t.cards.map((c) => (
            <QuestionCard key={c.id} q={c.q} a={c.a} twists={c.twists} trap={c.trap} />
          ))}
        </div>
        <p className="mt-3 text-[14px]">
          <a href={`/cards?topic=${t.id}`} className="link-quiet">
            {tr("cards.takeAway")}
          </a>
        </p>
        {t.docs && (
          <a href={t.docs} target="_blank" rel="noreferrer" className="link-quiet text-[14px] mt-6 inline-block">
            {tr("topic.docs")} ↗
          </a>
        )}
      </aside>
    </div>
  );
}

function CoversList({ covers }: { covers: string[] }) {
  return (
    <ul className="mt-2 space-y-1.5 text-[14.5px] text-ink-2">
      {covers.map((c) => (
        <li key={c} className="flex gap-2">
          <span className="text-red" aria-hidden>
            ·
          </span>
          <span className="prose-inline">
            <InlineMd text={c} />
          </span>
        </li>
      ))}
    </ul>
  );
}

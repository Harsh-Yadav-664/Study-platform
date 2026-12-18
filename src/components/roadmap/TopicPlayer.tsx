"use client";

import Link from "next/link";
import { useRef, useState, useTransition } from "react";
import { markTopicRead } from "@/server/actions/roadmap";
import type { TopicView } from "@/server/roadmap";
import { Markdown, headings } from "../Markdown";
import { ReadAloud } from "../ReadAloud";
import { Diagram } from "../media/Diagram";
import { VideoClip } from "../media/VideoClip";
import { CheckRunner } from "./CheckRunner";
import { DEPTH_LABEL, TIER_LABEL } from "./labels";
import { QuestionCard } from "./QuestionCard";
import { Tabs } from "./Tabs";
import { TopicTranslate } from "./TopicTranslate";

type Tab = "brief" | "deep";

export function TopicPlayer({ t }: { t: TopicView }) {
  const [tab, setTab] = useState<Tab>(t.planDepth === "deep" ? "deep" : "brief");
  const [checking, setChecking] = useState(t.state === "recall");
  const [, start] = useTransition();
  const center = useRef<HTMLDivElement>(null);
  const checkRef = useRef<HTMLDivElement>(null);
  const toc = headings(t.deep);
  const diagrams = t.media.filter((m) => m.kind === "diagram");
  const videos = t.media.filter((m) => m.kind === "video");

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
          ← Roadmap
        </Link>
        <p className="kicker mt-5">
          {t.trackTitle} · stage {t.stageNo} · {t.stageTitle}
        </p>
        <div className="hidden lg:block">
          <p className="kicker mt-6">Covers</p>
          <CoversList covers={t.covers} />
        </div>
        <details className="lg:hidden mt-4">
          <summary className="kicker cursor-pointer">What this covers ({t.covers.length})</summary>
          <CoversList covers={t.covers} />
        </details>
        {tab === "deep" && toc.length > 1 && (
          <nav className="hidden lg:block mt-7" aria-label="Contents">
            <p className="kicker">Contents</p>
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
            {TIER_LABEL[t.tier]}
            {t.state === "done" && t.score && <> · checked {t.score}</>}
            {t.state === "recall" && <span className="text-red"> · due for a recall</span>}
            {t.planDepth && <> · your plan: {DEPTH_LABEL[t.planDepth].toLowerCase()}</>}
          </p>

          {t.hook && (
            <div className="sheet p-4 mt-6 grid gap-3 sm:grid-cols-2" aria-label="Memory hook">
              <div>
                <p className="kicker">Picture it</p>
                <p className="mt-1 text-[15.5px] text-ink-2">{t.hook.picture}</p>
              </div>
              <div>
                <p className="kicker text-red">Remember</p>
                <p className="mt-1 text-[15.5px] font-semibold">{t.hook.remember}</p>
              </div>
            </div>
          )}

          <div className="mt-6">
            <Tabs
              label="How deep"
              value={tab}
              onChange={switchTab}
              tabs={[
                { id: "brief", label: "Brief", note: `${t.briefMin} min` },
                { id: "deep", label: "In depth", note: `${t.deepMin} min` },
              ]}
            />
          </div>
          <div className="mt-4 flex flex-wrap items-start gap-x-5 gap-y-2">
            <div className="min-w-0 flex-1">
              <ReadAloud text={tab === "brief" ? t.brief : t.deep} lang="en" />
            </div>
            <TopicTranslate topicId={t.id} depth={tab} />
          </div>
          <div key={tab} className="enter mt-6">
            {diagrams.map((d) => (
              <div key={d.title} className="mb-7">
                <Diagram d={d} />
              </div>
            ))}
            <Markdown text={tab === "brief" ? t.brief : t.deep} className="text-[17px] leading-relaxed" />
          </div>

          <div ref={checkRef} className="mt-10 scroll-mt-6">
            {checking ? (
              <CheckRunner checks={t.checks} topicId={t.id} checkSet={t.checkSet} seed={t.seed} doneLabel="See my score" />
            ) : (
              <div className="dashed p-5 flex flex-wrap items-center gap-4">
                <p className="flex-1 min-w-[220px] text-[15.5px]">
                  {t.checks.length} quick questions, drawn from {t.checkTotal}. Each visit asks a different mix, so recalling it is what makes it stay.
                </p>
                <button type="button" className="btn btn-sm" onClick={openCheck}>
                  {t.state === "done" ? "Check again" : "Quick check"}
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
            <span className="kicker">Hands-on</span>
            <p className="font-semibold mt-1">{t.skill.title}</p>
            <p className="text-[14.5px] text-ink-2 mt-1">
              {t.skill.status === "known" ? "Already proven. Open it to practise anyway." : "Write real code for this, with the coach beside you."}
            </p>
          </Link>
        )}
        {videos.length > 0 && (
          <>
            <p className="kicker mt-7">Watch</p>
            <div className="mt-3 space-y-4">
              {videos.map((v) => (
                <VideoClip key={v.youtube} v={v} />
              ))}
            </div>
          </>
        )}
        <p className="kicker mt-7">Interview questions</p>
        <p className="text-[14px] text-ink-3 mt-1">Answer in your head first. They come back in Questions, worded differently.</p>
        <div className="mt-3 space-y-3">
          {t.cards.map((c) => (
            <QuestionCard key={c.id} q={c.q} a={c.a} twists={c.twists} trap={c.trap} />
          ))}
        </div>
        {t.docs && (
          <a href={t.docs} target="_blank" rel="noreferrer" className="link-quiet text-[14px] mt-6 inline-block">
            Official docs ↗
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
          <span>{c}</span>
        </li>
      ))}
    </ul>
  );
}

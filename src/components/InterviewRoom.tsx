"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useCallback, useEffect, useState, useTransition } from "react";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";
import { finishInterview, startInterview, type InterviewReport, type SubmitResult } from "@/server/actions";
import type { InterviewView } from "@/server/views";
import { ItemRunner } from "./ItemRunner";

export function StartInterviewButton() {
  const router = useRouter();
  const tr = useT();
  const lang = useLang();
  const [pending, start] = useTransition();
  const [error, setError] = useState<string | null>(null);
  return (
    <>
      <button
        className="btn text-[17px] px-6 py-3"
        disabled={pending}
        onClick={() =>
          start(async () => {
            const r = await startInterview();
            if (!r.ok) return setError(r.error);
            router.push(`/interview/${r.data.id}`);
          })
        }
      >
        {pending ? tr("iv.setting") : tr("iv.start")}
      </button>
      {error && <p className="mt-4 border-l-4 border-red pl-3">{error}</p>}
    </>
  );
}

function fmt(ms: number) {
  const s = Math.max(0, Math.floor(ms / 1000));
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
}

export function InterviewRoom({ view }: { view: InterviewView }) {
  const router = useRouter();
  const [tab, setTab] = useState(0);
  const [now, setNow] = useState(() => Date.now());
  const [report, setReport] = useState<InterviewReport | null>((view.report as unknown as InterviewReport) ?? null);
  const [status, setStatus] = useState<Record<string, boolean>>({});
  const [drafts, setDrafts] = useState<Record<string, string>>(() => {
    if (typeof window === "undefined") return {};
    try {
      return JSON.parse(localStorage.getItem(`lf-iv-${view.id}`) ?? "{}");
    } catch {
      return {};
    }
  });
  const tr = useT();
  const lang = useLang();
  const [pending, start] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const endsAt = new Date(view.endsAt).getTime();
  const left = endsAt - now;

  const finish = useCallback(
    () =>
      start(async () => {
        const r = await finishInterview({ id: view.id });
        if (!r.ok) return setError(r.error);
        setReport(r.data);
        localStorage.removeItem(`lf-iv-${view.id}`);
        router.refresh();
      }),
    [router, view.id]
  );

  useEffect(() => {
    if (report) return;
    const t = setInterval(() => setNow(Date.now()), 1000);
    return () => clearInterval(t);
  }, [report]);

  useEffect(() => {
    if (!report && left <= 0 && !pending) finish();
  }, [left, report, pending, finish]);

  if (report) {
    return (
      <div className="mx-auto max-w-[860px] px-5 md:px-12 py-10 enter">
        <span className="tag">{tr("iv.report")}</span>
        <h1 className="display text-[42px] mt-4">
          {tf(lang, "iv.solved", { passed: report.passed, total: report.total })} <em>{tf(lang, "iv.minutes", { n: report.minutesUsed })}</em>
        </h1>
        <ol className="mt-8 space-y-4">
          {report.results.map((r, i) => (
            <li key={r.itemId} className="sheet p-5">
              <div className="flex items-center gap-3">
                <span className="font-mono text-[13px] text-ink-3">Q{i + 1}</span>
                <span className="font-semibold">{r.title}</span>
                <span className={`ml-auto stamp text-[13px] ${r.passed ? "text-moss" : "text-red"}`}>
                  {r.passed ? tr("iv.ok") : r.submitted ? tr("iv.notOk") : tr("iv.none")}
                </span>
              </div>
              <p className="mt-3 text-[15.5px] text-ink-2">{r.explanation}</p>
              {!r.passed && (
                <Link href={`/learn/${r.skillId}`} className="link-quiet text-[14px] mt-3 inline-block">
                  {tr("iv.backSkill")}
                </Link>
              )}
            </li>
          ))}
        </ol>
        <div className="mt-8 flex gap-4">
          <Link href="/proof" className="btn">
            {tr("iv.proof")}
          </Link>
          <Link href="/today" className="btn btn-paper">
            {tr("lesson.backToday")}
          </Link>
        </div>
      </div>
    );
  }

  const current = view.items[tab];
  return (
    <div className="mx-auto max-w-[1100px] px-5 md:px-10 py-8">
      <div className="flex flex-wrap items-center gap-4 border-b-[1.5px] border-ink pb-4">
        <p className="kicker">{tr("iv.roomNoHelp")}</p>
        <div className="flex gap-2" role="tablist">
          {view.items.map((it, i) => (
            <button
              key={it.item.id}
              role="tab"
              aria-selected={tab === i}
              onClick={() => setTab(i)}
              className={`btn btn-sm ${tab === i ? "btn-ink" : "btn-paper"}`}
            >
              Q{i + 1}
              {status[it.item.id] !== undefined && <span>{status[it.item.id] ? " ✓" : " ·"}</span>}
            </button>
          ))}
        </div>
        <p className={`ml-auto font-mono text-[22px] ${left < 5 * 60_000 ? "text-red" : ""}`} aria-live="polite">
          {fmt(left)}
        </p>
        <button className="btn btn-sm" onClick={finish} disabled={pending}>
          {pending ? tr("iv.scoring") : tr("iv.finish")}
        </button>
      </div>
      <p className="mt-6 kicker">{current.skillTitle}</p>
      <div className="mt-3" key={current.item.id}>
        <ItemRunner
          item={current.item}
          context="interview"
          interviewId={view.id}
          codeDraft={drafts[current.item.id]}
          onCodeDraft={(c) =>
            setDrafts((d) => {
              const next = { ...d, [current.item.id]: c };
              localStorage.setItem(`lf-iv-${view.id}`, JSON.stringify(next));
              return next;
            })
          }
          onResult={(r: SubmitResult) => setStatus((s) => ({ ...s, [current.item.id]: r.grade.correct }))}
        />
      </div>
      {error && <p className="mt-4 border-l-4 border-red pl-3">{error}</p>}
    </div>
  );
}

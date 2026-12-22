"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import { createPortal } from "react-dom";
import type { PublicItem } from "@/server/content/public";
import type { SubmitResult } from "@/server/actions";
import type { Approach } from "@/content/schema";
import { coach, getApproaches, getHint, getRevealedHelp, revealSolution, submitAnswer } from "@/server/actions";
import { diagnose, type Diagnosis } from "@/lib/diagnosis";
import { errorMeanings } from "@/lib/errors";
import { useLang, useT } from "@/lib/i18n/client";
import { tf } from "@/lib/i18n";
import { runInBrowser, warmBrowserPython, type BrowserRunOutcome } from "@/lib/pyodideClient";
import { VIS_STORAGE_KEY } from "./visualise/CodeVisualiser";
import { CodeBlock } from "./Markdown";
import { CodeEditor } from "./CodeEditor";

export type RunnerContext = "lesson" | "review" | "prove" | "interview";

const LETTERS = ["A", "B", "C", "D", "E"];

function useTimer() {
  const start = useRef<number>(0);
  useEffect(() => {
    start.current = Date.now();
  }, []);
  return () => Date.now() - start.current;
}

function Verdict({ correct, held }: { correct: boolean; held?: boolean }) {
  const tr = useT();
  if (held) return <span className="stamp text-ink-2">{tr("run.saved")}</span>;
  return correct ? (
    <span className="stamp text-moss">{tr("run.gotIt")}</span>
  ) : (
    <span className="stamp text-red">{tr("run.notYet")}</span>
  );
}

export function ItemRunner({
  item,
  context,
  interviewId,
  onResult,
  codeDraft,
  onCodeDraft,
  helpTarget,
  onSolutionSeen,
}: {
  item: PublicItem;
  context: RunnerContext;
  interviewId?: string;
  onResult?: (r: SubmitResult) => void;
  codeDraft?: string;
  onCodeDraft?: (code: string) => void;
  /** Where the hints, solution and coach go. Without one they sit under the exercise. */
  helpTarget?: HTMLElement | null;
  /** Called when the learner reveals the answer, with the skill's "same idea, new problem" item if there is one */
  onSolutionSeen?: (transfer: PublicItem | null) => void;
}) {
  const tr = useT();
  const lang = useLang();
  const elapsed = useTimer();
  const [pending, start] = useTransition();
  const [result, setResult] = useState<SubmitResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [choice, setChoice] = useState<number | null>(null);
  const [order, setOrder] = useState(item.kind === "order" ? item.lines : []);
  const [text, setText] = useState("");
  const [code, setCode] = useState(item.kind === "code" ? codeDraft ?? item.starter : "");
  const [run, setRun] = useState<BrowserRunOutcome | null>(null);
  const [running, setRunning] = useState(false);
  const solo = item.role === "check" || context === "interview" || context === "prove" || context === "review";
  const locked = Boolean(result) && item.kind !== "code";

  useEffect(() => {
    if (item.kind === "code") warmBrowserPython();
  }, [item.kind]);

  const submit = () => {
    setError(null);
    let answer: Parameters<typeof submitAnswer>[0]["answer"];
    if (item.kind === "mcq") {
      if (choice === null) return;
      answer = { kind: "mcq", choice };
    } else if (item.kind === "order") answer = { kind: "order", ids: order.map((l) => l.id) };
    else if (item.kind === "code") answer = { kind: "code", code };
    else answer = { kind: "explain", text };
    start(async () => {
      const r = await submitAnswer({ itemId: item.id, answer, timeMs: elapsed(), context, interviewId });
      if (!r.ok) {
        setError(r.error);
        return;
      }
      setResult(r.data);
      onResult?.(r.data);
    });
  };

  const runVisible = async () => {
    if (item.kind !== "code") return;
    setRunning(true);
    setRun(await runInBrowser(code, item.visibleTests, item.needsNumpy));
    setRunning(false);
  };

  const g = result?.grade;

  return (
    <div className="enter">
      <p className="text-[17px] leading-relaxed text-ink max-w-[68ch] whitespace-pre-line">{item.prompt}</p>

      {item.kind === "mcq" && (
        <>
          {item.code && <CodeBlock code={item.code} className="mt-4 max-w-[720px]" />}
          <div className="mt-5 grid gap-3 sm:grid-cols-2 max-w-[720px]" role="radiogroup">
            {item.options.map((opt, i) => {
              const state = g
                ? i === g.correctChoice
                  ? "right"
                  : i === choice
                    ? "wrong"
                    : undefined
                : undefined;
              return (
                <button
                  key={i}
                  type="button"
                  role="radio"
                  aria-checked={choice === i}
                  className="choice"
                  data-selected={choice === i && !g}
                  data-state={state}
                  disabled={locked || pending}
                  onClick={() => setChoice(i)}
                >
                  <span className="letter">{LETTERS[i]}</span>
                  <span className="pt-0.5">{opt}</span>
                </button>
              );
            })}
          </div>
        </>
      )}

      {item.kind === "order" && (
        <ol className="mt-5 max-w-[720px] space-y-2">
          {order.map((line, i) => {
            const right = g?.correctOrder ? g.correctOrder[i] === line.id : undefined;
            return (
              <li
                key={line.id}
                className="flex items-stretch border-[1.5px] border-ink bg-paper-2"
                data-state={right === undefined ? undefined : right ? "right" : "wrong"}
                style={right === undefined ? undefined : { background: right ? "var(--color-moss-soft)" : "var(--color-red-soft)" }}
              >
                <span className="w-9 flex items-center justify-center border-r border-rule font-mono text-xs text-ink-3">{i + 1}</span>
                <code className="flex-1 px-3 py-2 font-mono text-[15px] whitespace-pre overflow-x-auto">{line.text}</code>
                {!locked && (
                  <span className="flex flex-col border-l border-rule">
                    <button
                      type="button"
                      aria-label={tf(lang, "checks.moveUp", { n: i + 1 })}
                      className="px-3 text-sm hover:bg-paper-3 disabled:opacity-30 flex-1"
                      disabled={i === 0}
                      onClick={() => setOrder((o) => swap(o, i, i - 1))}
                    >
                      ↑
                    </button>
                    <button
                      type="button"
                      aria-label={tf(lang, "checks.moveDown", { n: i + 1 })}
                      className="px-3 text-sm hover:bg-paper-3 border-t border-rule disabled:opacity-30 flex-1"
                      disabled={i === order.length - 1}
                      onClick={() => setOrder((o) => swap(o, i, i + 1))}
                    >
                      ↓
                    </button>
                  </span>
                )}
              </li>
            );
          })}
        </ol>
      )}

      {item.kind === "explain" && (
        <textarea
          className="field mt-5 max-w-[720px] min-h-[120px]"
          placeholder={tr("run.explainPlaceholder")}
          value={text}
          disabled={locked || pending}
          onChange={(e) => setText(e.target.value)}
          aria-label={tr("run.explainLabel")}
        />
      )}

      {item.kind === "code" && (
        <div className="mt-5 max-w-[860px]">
          <CodeEditor
            value={code}
            onChange={(v) => {
              setCode(v);
              onCodeDraft?.(v);
            }}
            height={300}
          />
          <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-[14px] text-ink-3 font-mono">
            <span>{tf(lang, item.visibleTests.length === 1 ? "run.visibleOne" : "run.visibleMany", { n: item.visibleTests.length })}</span>
            <span>{tf(lang, "run.hidden", { n: item.hiddenTestCount })}</span>
            {item.needsNumpy && <span>{tr("run.numpy")}</span>}
          </div>
          {run && <BrowserRunPanel run={run} />}
        </div>
      )}

      <div className="mt-6 flex flex-wrap items-center gap-3">
        {item.kind === "code" ? (
          <>
            <button type="button" className="btn btn-paper" onClick={runVisible} disabled={running || pending}>
              {running ? tr("run.running") : tr("run.runVisible")}
            </button>
            {!solo && (
              <button
                type="button"
                className="link-quiet text-[14.5px]"
                onClick={() => {
                  try {
                    window.sessionStorage.setItem(VIS_STORAGE_KEY, code);
                  } catch {
                    // storage off: the visualiser opens with its sample
                  }
                  window.open("/visualise", "_blank", "noopener");
                }}
              >
                {tr("vis.openMine")}
              </button>
            )}
            <button type="button" className="btn" onClick={submit} disabled={pending}>
              {pending ? tr("run.checking") : context === "interview" ? tr("run.submit") : tr("run.submitGrade")}
            </button>
          </>
        ) : (
          !locked && (
            <button
              type="button"
              className="btn"
              onClick={submit}
              disabled={pending || (item.kind === "mcq" && choice === null) || (item.kind === "explain" && text.trim().length < 5)}
            >
              {pending ? tr("run.checking") : item.kind === "mcq" && choice !== null ? tf(lang, "check.lockIn", { letter: LETTERS[choice] }) : tr("run.check")}
            </button>
          )
        )}
        {g && <Verdict correct={g.correct} held={result?.interviewHeld} />}
        {result?.soloCounted && <span className="font-mono text-xs text-moss">{tr("run.solvedAlone")}</span>}
      </div>

      {error && <p className="mt-4 border-l-4 border-red pl-3 text-[15px] text-ink-2">{error}</p>}

      {g && <Feedback result={result!} itemKind={item.kind} />}

      {!solo &&
        (() => {
          const panel = (
            <HelpPanel
              key={item.id}
              item={item}
              code={code}
              inPane={Boolean(helpTarget)}
              lastError={g?.error ?? (run?.kind === "result" ? run.result.error : null)}
              failedTests={(g?.tests ?? []).filter((t) => !t.passed).map((t) => t.name)}
              diagnosis={g?.diagnosis ?? (run?.kind === "result" ? diagnose(run.result, { lang }) : [])}
              onSolutionSeen={onSolutionSeen}
            />
          );
          return helpTarget ? createPortal(panel, helpTarget) : panel;
        })()}
      {solo && context !== "interview" && (
        <p className="mt-8 text-[14px] text-ink-3 font-mono">{tr("run.soloNote")}</p>
      )}
    </div>
  );
}

function swap<T>(arr: T[], a: number, b: number): T[] {
  const out = [...arr];
  [out[a], out[b]] = [out[b], out[a]];
  return out;
}

function ErrorExplain({ error }: { error: { type: string; message: string; line: number | null } }) {
  const lang = useLang();
  const meanings = errorMeanings(lang);
  return (
    <div className="border-l-4 border-red bg-red-soft/50 px-4 py-3">
      <p className="font-mono text-[14.5px]">
        {error.type}
        {error.line ? ` (${tf(lang, "run.line", { n: error.line })})` : ""}: {error.message}
      </p>
      {meanings[error.type] && <p className="mt-1 text-[15px] text-ink-2">{meanings[error.type]}</p>}
    </div>
  );
}

function BrowserRunPanel({ run }: { run: BrowserRunOutcome }) {
  const tr = useT();
  const lang = useLang();
  if (run.kind === "timeout") {
    return <p className="mt-3 border-l-4 border-red pl-3 text-sm">{tr("run.timeout")}</p>;
  }
  if (run.kind === "error") return <p className="mt-3 border-l-4 border-red pl-3 text-sm">{run.message}</p>;
  const r = run.result;
  return (
    <div className="mt-3 space-y-2">
      {r.error && <ErrorExplain error={r.error} />}
      {r.tests.length > 0 && (
        <ul className="font-mono text-[14px] space-y-1">
          {r.tests.map((t) => (
            <li key={t.name} className="flex gap-2">
              <span className={t.passed ? "text-moss" : "text-red"}>{t.passed ? "✓" : "✗"}</span>
              <span>{t.name}</span>
              {!t.passed && t.message && <span className="text-ink-3">· {t.message}</span>}
            </li>
          ))}
        </ul>
      )}
      {r.stdout && (
        <pre className="sheet-soft px-3 py-2 font-mono text-[14px] whitespace-pre-wrap max-h-40 overflow-auto">{r.stdout}</pre>
      )}
      <DiagnosisNotes items={diagnose(r, { lang })} />
      <p className="text-[13.5px] text-ink-3">{tr("run.practiceNote")}</p>
    </div>
  );
}

/** Patterns spotted in the code, asked as questions. They point; they never fix. */
function DiagnosisNotes({ items }: { items: Diagnosis[] }) {
  const tr = useT();
  const lang = useLang();
  if (items.length === 0) return null;
  return (
    <div className="border-l-2 border-ink pl-3 enter">
      <p className="kicker mb-1">{tr("run.worthLook")}</p>
      <ul className="space-y-1.5 text-[15.5px] text-ink-2">
        {items.slice(0, 2).map((d) => (
          <li key={d.tag}>
            {d.line ? <span className="font-mono text-[13px] text-ink-3 mr-1.5">{tf(lang, "run.line", { n: d.line })}</span> : null}
            {d.ask}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Feedback({ result, itemKind }: { result: SubmitResult; itemKind: PublicItem["kind"] }) {
  const tr = useT();
  const g = result.grade;
  return (
    <div className="mt-6 max-w-[760px] space-y-3 enter">
      {g.judgeMessage && <p className="border-l-4 border-red pl-3 text-[15px]">{g.judgeMessage}</p>}
      {g.error && <ErrorExplain error={g.error} />}
      {g.tests && g.tests.length > 0 && (
        <ul className="font-mono text-[14px] space-y-1">
          {g.tests.map((t, i) => (
            <li key={i} className="flex gap-2">
              <span className={t.passed ? "text-moss" : "text-red"}>{t.passed ? "✓" : "✗"}</span>
              <span>
                {t.name}
                {t.hidden ? ` (${tr("run.hiddenOne")})` : ""}
              </span>
              {!t.passed && (t.message || t.error) && <span className="text-ink-3">· {t.message || t.error}</span>}
            </li>
          ))}
        </ul>
      )}
      {g.stdout && itemKind === "code" && (
        <pre className="sheet-soft px-3 py-2 font-mono text-[14px] whitespace-pre-wrap max-h-40 overflow-auto">{g.stdout}</pre>
      )}
      {!result.interviewHeld && <DiagnosisNotes items={g.diagnosis ?? []} />}
      {g.feedback && <p className="text-[16px]">{g.feedback}</p>}
      {g.explanation && (
        <div className="sheet-soft px-4 py-3">
          <p className="kicker mb-1">{tr("run.why")}</p>
          <p className="text-[16px] text-ink-2">{g.explanation}</p>
        </div>
      )}
      {g.sample && (
        <div className="sheet-soft px-4 py-3">
          <p className="kicker mb-1">{tr("run.goodAnswer")}</p>
          <p className="text-[16px] text-ink-2 italic">{g.sample}</p>
        </div>
      )}
      {!result.firstTry && !result.interviewHeld && (
        <p className="text-[13.5px] text-ink-3">{tr("run.retries")}</p>
      )}
    </div>
  );
}

function HelpPanel({
  item,
  code,
  inPane,
  lastError,
  failedTests,
  diagnosis,
  onSolutionSeen,
}: {
  item: PublicItem;
  code: string;
  inPane: boolean;
  lastError: { type: string; message: string; line: number | null } | null | undefined;
  failedTests: string[];
  diagnosis: Diagnosis[];
  onSolutionSeen?: (transfer: PublicItem | null) => void;
}) {
  const tr = useT();
  const lang = useLang();
  const [hints, setHints] = useState<string[]>([]);
  const [approaches, setApproaches] = useState<Approach[] | null>(null);
  const [msg, setMsg] = useState<string | null>(null);
  const [q, setQ] = useState("");
  const [thread, setThread] = useState<{ who: "you" | "coach"; text: string }[]>([]);
  const [solution, setSolution] = useState<string | null>(null);
  const [transfer, setTransfer] = useState<PublicItem | null>(null);
  const [confirming, setConfirming] = useState(false);
  const [pending, start] = useTransition();
  const threadEnd = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!item.hasHints && !item.hasApproaches) return;
    let alive = true;
    void getRevealedHelp({ itemId: item.id }).then((r) => {
      if (!alive || !r.ok) return;
      setHints(r.data.hints);
      setApproaches(r.data.approaches);
    });
    return () => {
      alive = false;
    };
  }, [item.id, item.hasHints, item.hasApproaches]);

  useEffect(() => {
    threadEnd.current?.scrollIntoView({ block: "nearest" });
  }, [thread.length, hints.length, solution, approaches]);

  const nextHint = () =>
    start(async () => {
      const r = await getHint({ itemId: item.id });
      if (!r.ok) return setMsg(r.error);
      setHints((h) => (h.length >= r.data.level ? h : [...h, r.data.text]));
    });

  const showApproaches = () =>
    start(async () => {
      const r = await getApproaches({ itemId: item.id });
      if (!r.ok) return setMsg(r.error);
      setApproaches(r.data);
    });

  const ask = () => {
    const question = q.trim();
    if (!question) return;
    setQ("");
    setThread((t) => [...t, { who: "you", text: question }]);
    start(async () => {
      const r = await coach({
        itemId: item.id,
        question,
        code: item.kind === "code" ? code : undefined,
        lastError: lastError ?? null,
        failedTests,
        diagnosis: diagnosis.map((d) => ({ tag: d.tag, line: d.line, detail: d.detail })),
      });
      setThread((t) => [...t, { who: "coach", text: r.ok ? r.data.text : r.error }]);
    });
  };

  const showSolution = () =>
    start(async () => {
      setConfirming(false);
      const r = await revealSolution({ itemId: item.id });
      if (!r.ok) return setMsg(r.error);
      setSolution(r.data.solution);
      setTransfer(r.data.transfer);
      onSolutionSeen?.(r.data.transfer);
    });

  const labels = [tr("help.nudge"), tr("help.concept"), tr("help.pseudo"), tr("help.partCode")];
  const totalHints = item.hasHints ? 4 : 0;
  const hintsDone = hints.length >= totalHints;
  const approachesDue = item.hasApproaches && hintsDone && !approaches;
  const answerReady = hintsDone && (!item.hasApproaches || Boolean(approaches));

  // The order help comes in, shown as a small track so the next step is always obvious.
  const track = [
    ...Array.from({ length: totalHints }, (_, i) => ({ label: tf(lang, "help.hintN", { n: i + 1 }), done: i < hints.length })),
    ...(item.hasApproaches ? [{ label: tr("help.approaches"), done: Boolean(approaches) }] : []),
    { label: tr("help.answer"), done: Boolean(solution) },
  ];

  return (
    <div className={inPane ? "enter" : "mt-10 border-t-[1.5px] border-dashed border-ink pt-5 max-w-[760px]"}>
      {!inPane && <p className="kicker">{tr("help.coach")}</p>}
      <p className={`text-[14px] text-ink-3 ${inPane ? "" : "mt-1"}`}>
        {item.hasApproaches ? tr("help.introApproaches") : tr("help.intro")}
      </p>
      <ol className="help-track mt-3" aria-label={tr("help.track")}>
        {track.map((t, i) => (
          <li key={t.label} data-done={t.done} data-next={!t.done && (i === 0 || track[i - 1].done)}>
            {t.label}
          </li>
        ))}
      </ol>
      {hints.length > 0 && (
        <ol className="mt-4 space-y-3">
          {hints.map((h, i) => (
            <li key={i} className="margin-note text-[17px] enter">
              <span className="kicker not-italic block mb-0.5">{labels[i]}</span>
              {h}
            </li>
          ))}
        </ol>
      )}
      {approaches && (
        <div className="mt-5 enter">
          <p className="kicker mb-2">{tr("help.waysTitle")}</p>
          <ol className="space-y-2.5">
            {approaches.map((a, i) => (
              <li key={a.name} className="sheet-soft px-3 py-2.5">
                <p className="text-[15.5px] font-semibold">
                  {i + 1}. {a.name}
                  {a.cost && <span className="font-mono font-normal text-[13px] text-ink-3 ml-2">{a.cost}</span>}
                </p>
                <p className="mt-0.5 text-[15px] text-ink-2">{a.idea}</p>
              </li>
            ))}
          </ol>
          {!solution && <p className="mt-2 text-[13.5px] text-ink-3">{tr("help.pickOne")}</p>}
        </div>
      )}
      <div className="mt-4 flex flex-wrap gap-3 items-center">
        {!hintsDone && (
          <button type="button" className="btn btn-paper btn-sm" onClick={nextHint} disabled={pending}>
            {hints.length === 0 ? tr("help.giveNudge") : tf(lang, "help.nextHint", { n: hints.length + 1 })}
          </button>
        )}
        {approachesDue && (
          <button type="button" className="btn btn-paper btn-sm" onClick={showApproaches} disabled={pending}>
            {tr("help.showWays")}
          </button>
        )}
        {answerReady && !solution && !confirming && (
          <button type="button" className="link-quiet text-[14px]" onClick={() => setConfirming(true)} disabled={pending}>
            {tr("help.showAnswer")}
          </button>
        )}
      </div>
      <div className="reveal" data-open={confirming}>
        <div>
          <div className="mt-3 dashed p-3 text-[14.5px]">
            <p>
              {approaches
                ? tr("help.confirmApproaches")
                : tr("help.confirm")}
            </p>
            <div className="mt-2 flex gap-3">
              <button type="button" className="btn btn-sm" onClick={showSolution} disabled={pending}>
                {tr("help.showIt")}
              </button>
              <button type="button" className="btn btn-sm btn-paper" onClick={() => setConfirming(false)} disabled={pending}>
                {tr("help.tryFirst")}
              </button>
            </div>
          </div>
        </div>
      </div>
      {msg && <p className="mt-3 text-[15px] text-ink-2">{msg}</p>}
      {solution && (
        <div className="mt-4 enter">
          <p className="kicker mb-1">{tr("help.theAnswer")}</p>
          {item.kind === "code" || item.kind === "order" ? (
            <CodeBlock code={solution} className="text-[14px]" />
          ) : (
            <p className="sheet-soft px-3 py-2 text-[15.5px]">{solution}</p>
          )}
          <p className="mt-2 text-[13.5px] text-ink-3">
            {item.kind === "code" ? `${tr("help.readClose")} ` : ""}
            {tr("help.practiceNotProof")}
            {transfer && onSolutionSeen ? ` ${tr("help.nextTransfer")}` : ""}
          </p>
        </div>
      )}
      <div className="mt-6">
        <p className="kicker mb-2">{tr("help.askCoach")}</p>
        {thread.length > 0 && (
          <div className="mb-3 space-y-3">
            {thread.map((m, i) =>
              m.who === "you" ? (
                <p key={i} className="text-[15px] text-ink-3">
                  {tr("help.you")}: {m.text}
                </p>
              ) : (
                <p key={i} className="margin-note text-[17px] whitespace-pre-line enter">
                  {m.text}
                </p>
              )
            )}
          </div>
        )}
        <form
          className="flex gap-2"
          onSubmit={(e) => {
            e.preventDefault();
            ask();
          }}
        >
          <input
            className="field"
            placeholder={tr("help.placeholder")}
            value={q}
            maxLength={600}
            onChange={(e) => setQ(e.target.value)}
            aria-label={tr("help.qLabel")}
          />
          <button className="btn btn-ink btn-sm" disabled={pending || !q.trim()}>
            {tr("help.ask")}
          </button>
        </form>
        <div ref={threadEnd} />
      </div>
    </div>
  );
}

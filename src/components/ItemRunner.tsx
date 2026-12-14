"use client";

import { useEffect, useRef, useState, useTransition } from "react";
import { createPortal } from "react-dom";
import type { PublicItem } from "@/server/content/public";
import type { SubmitResult } from "@/server/actions";
import type { Approach } from "@/content/schema";
import { coach, getApproaches, getHint, getRevealedHelp, revealSolution, submitAnswer } from "@/server/actions";
import { diagnose, type Diagnosis } from "@/lib/diagnosis";
import { ERROR_MEANINGS } from "@/lib/errors";
import { runInBrowser, warmBrowserPython, type BrowserRunOutcome } from "@/lib/pyodideClient";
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
  if (held) return <span className="stamp text-ink-2">Saved</span>;
  return correct ? (
    <span className="stamp text-moss">Got it</span>
  ) : (
    <span className="stamp text-red">Not yet</span>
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
                <code className="flex-1 px-3 py-2 font-mono text-[14px] whitespace-pre overflow-x-auto">{line.text}</code>
                {!locked && (
                  <span className="flex flex-col border-l border-rule">
                    <button
                      type="button"
                      aria-label={`Move line ${i + 1} up`}
                      className="px-3 text-sm hover:bg-paper-3 disabled:opacity-30 flex-1"
                      disabled={i === 0}
                      onClick={() => setOrder((o) => swap(o, i, i - 1))}
                    >
                      ↑
                    </button>
                    <button
                      type="button"
                      aria-label={`Move line ${i + 1} down`}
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
          placeholder="In your own words, as if explaining to a friend…"
          value={text}
          disabled={locked || pending}
          onChange={(e) => setText(e.target.value)}
          aria-label="Your explanation"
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
          <div className="mt-2 flex flex-wrap items-center gap-x-4 gap-y-1 text-[13px] text-ink-3 font-mono">
            <span>{item.visibleTests.length} visible test{item.visibleTests.length === 1 ? "" : "s"}</span>
            <span>+ {item.hiddenTestCount} hidden</span>
            {item.needsNumpy && <span>uses numpy (first run downloads it)</span>}
          </div>
          {run && <BrowserRunPanel run={run} />}
        </div>
      )}

      <div className="mt-6 flex flex-wrap items-center gap-3">
        {item.kind === "code" ? (
          <>
            <button type="button" className="btn btn-paper" onClick={runVisible} disabled={running || pending}>
              {running ? "Running…" : "Run visible tests"}
            </button>
            <button type="button" className="btn" onClick={submit} disabled={pending}>
              {pending ? "Checking…" : context === "interview" ? "Submit" : "Submit for grading"}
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
              {pending ? "Checking…" : item.kind === "mcq" && choice !== null ? `Lock in ${LETTERS[choice]}` : "Check"}
            </button>
          )
        )}
        {g && <Verdict correct={g.correct} held={result?.interviewHeld} />}
        {result?.soloCounted && <span className="font-mono text-xs text-moss">+1 solved alone</span>}
      </div>

      {error && <p className="mt-4 border-l-4 border-red pl-3 text-[14px] text-ink-2">{error}</p>}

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
              diagnosis={g?.diagnosis ?? (run?.kind === "result" ? diagnose(run.result) : [])}
              onSolutionSeen={onSolutionSeen}
            />
          );
          return helpTarget ? createPortal(panel, helpTarget) : panel;
        })()}
      {solo && context !== "interview" && (
        <p className="mt-8 text-[13px] text-ink-3 font-mono">SOLO: no hints, no coach. That&apos;s what makes this count.</p>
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
  return (
    <div className="border-l-4 border-red bg-red-soft/50 px-4 py-3">
      <p className="font-mono text-[13.5px]">
        {error.type}
        {error.line ? ` (line ${error.line})` : ""}: {error.message}
      </p>
      {ERROR_MEANINGS[error.type] && <p className="mt-1 text-[14px] text-ink-2">{ERROR_MEANINGS[error.type]}</p>}
    </div>
  );
}

function BrowserRunPanel({ run }: { run: BrowserRunOutcome }) {
  if (run.kind === "timeout") {
    return <p className="mt-3 border-l-4 border-red pl-3 text-sm">Stopped after 5 seconds. Is there a loop that never ends?</p>;
  }
  if (run.kind === "error") return <p className="mt-3 border-l-4 border-red pl-3 text-sm">{run.message}</p>;
  const r = run.result;
  return (
    <div className="mt-3 space-y-2">
      {r.error && <ErrorExplain error={r.error} />}
      {r.tests.length > 0 && (
        <ul className="font-mono text-[13px] space-y-1">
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
        <pre className="sheet-soft px-3 py-2 font-mono text-[13px] whitespace-pre-wrap max-h-40 overflow-auto">{r.stdout}</pre>
      )}
      <DiagnosisNotes items={diagnose(r)} />
      <p className="text-[12.5px] text-ink-3">Practice run in your browser. Only &ldquo;Submit&rdquo; counts, and it also runs the hidden tests.</p>
    </div>
  );
}

/** Patterns spotted in the code, asked as questions. They point; they never fix. */
function DiagnosisNotes({ items }: { items: Diagnosis[] }) {
  if (items.length === 0) return null;
  return (
    <div className="border-l-2 border-ink pl-3 enter">
      <p className="kicker mb-1">Worth a look</p>
      <ul className="space-y-1.5 text-[14.5px] text-ink-2">
        {items.slice(0, 2).map((d) => (
          <li key={d.tag}>
            {d.line ? <span className="font-mono text-[12px] text-ink-3 mr-1.5">line {d.line}</span> : null}
            {d.ask}
          </li>
        ))}
      </ul>
    </div>
  );
}

function Feedback({ result, itemKind }: { result: SubmitResult; itemKind: PublicItem["kind"] }) {
  const g = result.grade;
  return (
    <div className="mt-6 max-w-[760px] space-y-3 enter">
      {g.judgeMessage && <p className="border-l-4 border-red pl-3 text-[14px]">{g.judgeMessage}</p>}
      {g.error && <ErrorExplain error={g.error} />}
      {g.tests && g.tests.length > 0 && (
        <ul className="font-mono text-[13px] space-y-1">
          {g.tests.map((t, i) => (
            <li key={i} className="flex gap-2">
              <span className={t.passed ? "text-moss" : "text-red"}>{t.passed ? "✓" : "✗"}</span>
              <span>
                {t.name}
                {t.hidden ? " (hidden)" : ""}
              </span>
              {!t.passed && (t.message || t.error) && <span className="text-ink-3">· {t.message || t.error}</span>}
            </li>
          ))}
        </ul>
      )}
      {g.stdout && itemKind === "code" && (
        <pre className="sheet-soft px-3 py-2 font-mono text-[13px] whitespace-pre-wrap max-h-40 overflow-auto">{g.stdout}</pre>
      )}
      {!result.interviewHeld && <DiagnosisNotes items={g.diagnosis ?? []} />}
      {g.feedback && <p className="text-[15px]">{g.feedback}</p>}
      {g.explanation && (
        <div className="sheet-soft px-4 py-3">
          <p className="kicker mb-1">Why</p>
          <p className="text-[15px] text-ink-2">{g.explanation}</p>
        </div>
      )}
      {g.sample && (
        <div className="sheet-soft px-4 py-3">
          <p className="kicker mb-1">One good answer</p>
          <p className="text-[15px] text-ink-2 italic">{g.sample}</p>
        </div>
      )}
      {!result.firstTry && !result.interviewHeld && (
        <p className="text-[12.5px] text-ink-3">Retries help you learn, but only your first try moves your map.</p>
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

  const labels = ["A nudge", "The concept", "Pseudocode", "Part of the code"];
  const totalHints = item.hasHints ? 4 : 0;
  const hintsDone = hints.length >= totalHints;
  const approachesDue = item.hasApproaches && hintsDone && !approaches;
  const answerReady = hintsDone && (!item.hasApproaches || Boolean(approaches));

  // The order help comes in, shown as a small track so the next step is always obvious.
  const track = [
    ...Array.from({ length: totalHints }, (_, i) => ({ label: `Hint ${i + 1}`, done: i < hints.length })),
    ...(item.hasApproaches ? [{ label: "Approaches", done: Boolean(approaches) }] : []),
    { label: "Answer", done: Boolean(solution) },
  ];

  return (
    <div className={inPane ? "enter" : "mt-10 border-t-[1.5px] border-dashed border-ink pt-5 max-w-[760px]"}>
      {!inPane && <p className="kicker">Coach</p>}
      <p className={`text-[13px] text-ink-3 ${inPane ? "" : "mt-1"}`}>
        Hints first, one at a time{item.hasApproaches ? ", then the ways to solve it" : ""}. The answer comes last, and it&apos;s your call.
      </p>
      <ol className="help-track mt-3" aria-label="Help so far">
        {track.map((t, i) => (
          <li key={t.label} data-done={t.done} data-next={!t.done && (i === 0 || track[i - 1].done)}>
            {t.label}
          </li>
        ))}
      </ol>
      {hints.length > 0 && (
        <ol className="mt-4 space-y-3">
          {hints.map((h, i) => (
            <li key={i} className="margin-note text-[16px] enter">
              <span className="kicker not-italic block mb-0.5">{labels[i]}</span>
              {h}
            </li>
          ))}
        </ol>
      )}
      {approaches && (
        <div className="mt-5 enter">
          <p className="kicker mb-2">Ways to solve it, best first</p>
          <ol className="space-y-2.5">
            {approaches.map((a, i) => (
              <li key={a.name} className="sheet-soft px-3 py-2.5">
                <p className="text-[14.5px] font-semibold">
                  {i + 1}. {a.name}
                  {a.cost && <span className="font-mono font-normal text-[12px] text-ink-3 ml-2">{a.cost}</span>}
                </p>
                <p className="mt-0.5 text-[14px] text-ink-2">{a.idea}</p>
              </li>
            ))}
          </ol>
          {!solution && <p className="mt-2 text-[12.5px] text-ink-3">Pick one and try coding it. The answer is still there if you need it.</p>}
        </div>
      )}
      <div className="mt-4 flex flex-wrap gap-3 items-center">
        {!hintsDone && (
          <button type="button" className="btn btn-paper btn-sm" onClick={nextHint} disabled={pending}>
            {hints.length === 0 ? "Give me a nudge" : `Next hint (${hints.length + 1} of 4)`}
          </button>
        )}
        {approachesDue && (
          <button type="button" className="btn btn-paper btn-sm" onClick={showApproaches} disabled={pending}>
            Show ways to solve it
          </button>
        )}
        {answerReady && !solution && !confirming && (
          <button type="button" className="link-quiet text-[13px]" onClick={() => setConfirming(true)} disabled={pending}>
            Show the answer
          </button>
        )}
      </div>
      <div className="reveal" data-open={confirming}>
        <div>
          <div className="mt-3 dashed p-3 text-[13.5px]">
            <p>
              {approaches
                ? "One of the approaches above may be enough to write it yourself, and that's what makes it stick. Your call."
                : "Solving it yourself is what makes it stick. Your call."}
            </p>
            <div className="mt-2 flex gap-3">
              <button type="button" className="btn btn-sm" onClick={showSolution} disabled={pending}>
                Show it
              </button>
              <button type="button" className="btn btn-sm btn-paper" onClick={() => setConfirming(false)} disabled={pending}>
                I&apos;ll try first
              </button>
            </div>
          </div>
        </div>
      </div>
      {msg && <p className="mt-3 text-[14px] text-ink-2">{msg}</p>}
      {solution && (
        <div className="mt-4 enter">
          <p className="kicker mb-1">The answer</p>
          {item.kind === "code" || item.kind === "order" ? (
            <CodeBlock code={solution} className="text-[13px]" />
          ) : (
            <p className="sheet-soft px-3 py-2 text-[14.5px]">{solution}</p>
          )}
          <p className="mt-2 text-[12.5px] text-ink-3">
            {item.kind === "code" ? "Read it, close it, then write it again from memory. " : ""}This one counts as practice, not proof.
            {transfer && onSolutionSeen ? " Next up: the same idea on a new problem, so it sticks." : ""}
          </p>
        </div>
      )}
      <div className="mt-6">
        <p className="kicker mb-2">Ask the coach</p>
        {thread.length > 0 && (
          <div className="mb-3 space-y-3">
            {thread.map((m, i) =>
              m.who === "you" ? (
                <p key={i} className="text-[14px] text-ink-3">
                  You: {m.text}
                </p>
              ) : (
                <p key={i} className="margin-note text-[16px] whitespace-pre-line enter">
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
            placeholder="Why does my loop stop early?"
            value={q}
            maxLength={600}
            onChange={(e) => setQ(e.target.value)}
            aria-label="Question for the coach"
          />
          <button className="btn btn-ink btn-sm" disabled={pending || !q.trim()}>
            Ask
          </button>
        </form>
        <div ref={threadEnd} />
      </div>
    </div>
  );
}

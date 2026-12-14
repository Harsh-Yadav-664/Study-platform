"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useMemo, useRef, useState } from "react";
import type { LessonView } from "@/server/views";
import type { SubmitResult } from "@/server/actions";
import { ItemRunner } from "./ItemRunner";
import { Markdown } from "./Markdown";
import { TraceStepper } from "./TraceStepper";
import { JudgeNotice, STATUS_LABEL, Swatch } from "./bits";
import { Diagram } from "./media/Diagram";
import { VideoClip } from "./media/VideoClip";

type Panel = "theory" | "coach" | null;

type Step = { type: "item"; index: number } | { type: "idea" };

const ROLE_INTRO: Record<string, { title: string; em: string; margin: string }> = {
  hook: {
    title: "Guess first.",
    em: "Before any teaching.",
    margin: "Being wrong now is the point. A guess makes your brain look for the answer in what comes next.",
  },
  predict: {
    title: "What happens here?",
    em: "Trace it in your head.",
    margin: "No running it. Read line by line and keep track of what each name holds.",
  },
  order: {
    title: "Put the lines in order.",
    em: "Structure before syntax.",
    margin: "Ask what has to exist before each line can run. Indentation is part of the answer.",
  },
  fix: {
    title: "Find the bug and fix it.",
    em: "Reading is half of coding.",
    margin: "Run the visible tests first. Read the failing one, then find the line that disagrees with it.",
  },
  ai_review: {
    title: "An AI wrote this.",
    em: "Is it right?",
    margin: "AI code often looks right and fails on edge cases. Judging it is the skill you'll use most at work.",
  },
  write: {
    title: "Write it yourself.",
    em: "From a blank-ish page.",
    margin: "Start with the simplest case that passes one test. Then grow it.",
  },
  explain: {
    title: "Say it back.",
    em: "In your own words.",
    margin: "If you can explain it to a friend, you understand it. If you can't, you've found the gap.",
  },
  check: {
    title: "Solo check.",
    em: "No hints, no coach.",
    margin: "Only first tries here move your map. This is what an interview feels like.",
  },
};

export function LessonPlayer({ view }: { view: LessonView }) {
  const router = useRouter();
  const steps: Step[] = useMemo(() => {
    const items = view.steps.map((_, index) => ({ type: "item" as const, index }));
    const hookCount = view.steps.filter((s) => s.item.role === "hook").length;
    return [...items.slice(0, hookCount), { type: "idea" as const }, ...items.slice(hookCount)];
  }, [view.steps]);

  const [passed, setPassed] = useState<Record<string, boolean>>(() =>
    Object.fromEntries(view.steps.map((s) => [s.item.id, s.passed]))
  );
  const [tried, setTried] = useState<Record<string, boolean>>(() =>
    Object.fromEntries(view.steps.map((s) => [s.item.id, s.tried]))
  );
  const [ideaSeen, setIdeaSeen] = useState(view.steps.some((s) => s.tried && s.item.role !== "hook"));
  const [status, setStatus] = useState(view.status);
  const [justAnswered, setJustAnswered] = useState<string | null>(null);
  const center = useRef<HTMLElement>(null);
  const [helpSlot, setHelpSlot] = useState<HTMLDivElement | null>(null);
  const needed = view.theory.filter((t) => t.reason === "needed");
  const [panel, setPanel] = useState<Panel>(null);
  const [theoryDismissed, setTheoryDismissed] = useState(false);
  const [stuck, setStuck] = useState<string | null>(null);

  const firstOpen = steps.findIndex((s) =>
    s.type === "idea" ? !ideaSeen : !(passed[view.steps[s.index].item.id] || (view.steps[s.index].item.role === "hook" && tried[view.steps[s.index].item.id]))
  );
  const [cursor, setCursor] = useState(firstOpen === -1 ? steps.length : Math.max(0, firstOpen));
  const done = cursor >= steps.length;
  const current = done ? null : steps[cursor];
  const currentItem = current?.type === "item" ? view.steps[current.index] : null;

  const isDone = (s: Step) =>
    s.type === "idea"
      ? ideaSeen
      : Boolean(passed[view.steps[s.index].item.id]) ||
        (view.steps[s.index].item.role === "hook" && Boolean(tried[view.steps[s.index].item.id]));

  const onResult = (itemId: string, r: SubmitResult) => {
    setTried((t) => ({ ...t, [itemId]: true }));
    if (r.grade.correct) setPassed((p) => ({ ...p, [itemId]: true }));
    setStatus(r.skillStatus);
    setJustAnswered(itemId);
    setStuck(r.grade.correct ? null : itemId);
  };

  const go = (i: number) => {
    setJustAnswered(null);
    setStuck(null);
    setCursor(i);
    // Hints belong to one question, so the coach closes when the question changes.
    setPanel((p) => (p === "coach" ? null : p));
    // Desktop: only the middle pane scrolls. Phone: the page does.
    const pane = center.current;
    if (pane && pane.scrollHeight > pane.clientHeight) pane.scrollTo({ top: 0, behavior: "smooth" });
    else window.scrollTo({ top: 0, behavior: "smooth" });
  };

  const roleCount: Record<string, number> = {};
  const labels = steps.map((s) => {
    if (s.type === "idea") return "The idea, in 3 minutes";
    const st = view.steps[s.index];
    const total = view.steps.filter((x) => x.item.role === st.item.role).length;
    roleCount[st.item.role] = (roleCount[st.item.role] ?? 0) + 1;
    return total > 1 ? `${st.label} (${roleCount[st.item.role]}/${total})` : st.label;
  });

  const intro = currentItem ? ROLE_INTRO[currentItem.item.role] : null;
  const canAdvance =
    currentItem &&
    (passed[currentItem.item.id] ||
      currentItem.item.role === "hook" ||
      (tried[currentItem.item.id] && currentItem.item.role === "check") ||
      justAnswered === currentItem.item.id);

  const solo = currentItem?.item.role === "check";
  const coachOk = Boolean(currentItem) && !solo;
  const shown: Panel =
    panel ?? (needed.length > 0 && !theoryDismissed && current?.type === "item" ? "theory" : null);
  const close = () => {
    if (shown === "theory") setTheoryDismissed(true);
    setPanel(null);
  };
  const open = (p: Exclude<Panel, null>) => (shown === p ? close() : setPanel(p));
  const ownMedia = view.theory.filter((t) => t.reason === "this").flatMap((t) => t.media);

  return (
    <div className="lesson-shell mx-auto max-w-[1480px]" data-panel={shown ? "open" : "closed"}>
      <aside className="pane lg:border-r-[1.5px] border-ink bg-paper-3/80 px-5 py-6 lg:py-8">
        <p className="kicker">{view.pathTitle}</p>
        <h1 className="display text-[23px] mt-2 leading-tight">{view.skill.title}</h1>
        <p className="mt-2 flex items-center gap-2 text-[13px] text-ink-2">
          <Swatch status={status} /> {STATUS_LABEL[status]}
        </p>
        <p className="mt-3 text-[13px] text-ink-3 hidden lg:block">
          <span className="text-ink-2">Goal:</span> {view.skill.outcome}
        </p>
        <ol className="mt-5 hidden lg:block">
          {steps.map((s, i) => {
            const d = isDone(s);
            const now = i === cursor;
            return (
              <li key={i}>
                <button
                  onClick={() => go(i)}
                  className={`w-full flex gap-3 items-center py-2 border-b border-dashed border-rule text-left text-[14px] transition-colors hover:text-red ${
                    now ? "font-semibold" : d ? "" : "text-ink-4"
                  }`}
                  aria-current={now ? "step" : undefined}
                >
                  <span
                    className={`w-6 h-6 rounded-full border-[1.5px] flex items-center justify-center font-mono text-[11px] flex-none transition-colors duration-300 ${
                      now ? "bg-red border-red text-white" : d ? "bg-ink border-ink text-paper" : "border-ink"
                    }`}
                  >
                    {d && !now ? "✓" : i + 1}
                  </span>
                  {labels[i]}
                </button>
              </li>
            );
          })}
        </ol>
        <p className="lg:hidden mt-3 font-mono text-[12px] text-ink-3">
          Step {Math.min(cursor + 1, steps.length)} of {steps.length}
        </p>
      </aside>

      <section ref={center} className="pane min-w-0">
        {!done && (
          <div className="lesson-bar">
            <span className="tag">
              STEP {cursor + 1} · {current?.type === "idea" ? "THE IDEA" : currentItem?.label.toUpperCase()}
            </span>
            <div className="flex items-center gap-2">
              {view.theory.length > 0 && (
                <button
                  type="button"
                  className="pill"
                  aria-pressed={shown === "theory"}
                  onClick={() => open("theory")}
                  title="Short explanations of what this step uses"
                >
                  Theory
                  {needed.length > 0 && <span className="pill-dot" aria-label="something here you haven't learned yet" />}
                </button>
              )}
              {coachOk && (
                <button
                  type="button"
                  className="pill"
                  aria-pressed={shown === "coach"}
                  onClick={() => open("coach")}
                  title="Hints one at a time, a coach to ask, and the answer if you choose"
                >
                  Hints &amp; coach
                </button>
              )}
              {solo && <span className="font-mono text-[11.5px] text-ink-3">Solo: no hints</span>}
            </div>
          </div>
        )}

        <div className="px-5 md:px-12 pt-6 pb-10">
          {current?.type === "idea" && (
            <div className="enter max-w-[760px]">
              <h2 className="display text-[34px] md:text-[40px]">
                {view.skill.title}. <em>In three minutes.</em>
              </h2>
              <p className="mt-3 text-[15px] text-ink-3">{view.skill.why}</p>
              <Markdown text={view.skill.idea} className="mt-6 text-[16.5px] leading-relaxed" />
              {ownMedia
                .filter((m) => m.kind === "diagram")
                .slice(0, 1)
                .map((d) => (
                  <div key={d.title} className="mt-7">
                    <Diagram d={d} />
                  </div>
                ))}
              <div className="mt-6 dashed p-4">
                <p className="kicker mb-1">Think of it like this</p>
                <p className="font-display italic text-[19px] leading-snug">{view.skill.analogy}</p>
              </div>
              <div className="mt-8">
                <p className="text-[13.5px] text-ink-3 mb-3">Step through it one line at a time. Say what each variable holds before you press Next.</p>
                <TraceStepper trace={view.skill.trace} />
              </div>
              <button
                className="btn mt-8"
                onClick={() => {
                  setIdeaSeen(true);
                  go(cursor + 1);
                }}
              >
                Got it. Let me try.
              </button>
            </div>
          )}

          {currentItem && intro && (
            <div key={currentItem.item.id} className="max-w-[860px]">
              <h2 className="display text-[28px] md:text-[34px]">
                {intro.title} <em>{intro.em}</em>
              </h2>
              <p className="mt-2 mb-6 text-[14px] text-ink-3 max-w-[64ch]">{intro.margin}</p>
              {currentItem.item.kind === "code" && view.judge === "off" && (
                <div className="mb-5">
                  <JudgeNotice judge={view.judge} />
                </div>
              )}
              <ItemRunner
                item={currentItem.item}
                context="lesson"
                onResult={(r) => onResult(currentItem.item.id, r)}
                helpTarget={helpSlot}
              />
              {stuck === currentItem.item.id && coachOk && shown !== "coach" && (
                <button type="button" className="link-quiet text-[14px] mt-4 enter" onClick={() => setPanel("coach")}>
                  Stuck? Get a hint →
                </button>
              )}
              {canAdvance && (
                <div className="mt-8 flex items-center gap-4">
                  <button className="btn btn-ink" onClick={() => go(cursor + 1)}>
                    {cursor + 1 < steps.length ? "Next step →" : "Finish"}
                  </button>
                  {!passed[currentItem.item.id] && currentItem.item.role !== "hook" && currentItem.item.role !== "check" && (
                    <span className="text-[13px] text-ink-3">You can come back to this one.</span>
                  )}
                </div>
              )}
            </div>
          )}

          {done && (
            <div className="enter max-w-[680px]">
              <span className="tag">LADDER DONE</span>
              <h2 className="display text-[38px] mt-4">
                {status === "known" ? (
                  <>
                    Proven. <em>You did that alone.</em>
                  </>
                ) : (
                  <>
                    Ladder finished. <em>Not proven yet.</em>
                  </>
                )}
              </h2>
              <p className="mt-4 text-[16px] text-ink-2">
                {status === "known"
                  ? "This skill is green on your map. It will come back as a short review before you'd forget it."
                  : "That's normal. It'll come back as a review soon, and you can prove it then. Every retry still counts as practice."}
              </p>
              <div className="mt-8 flex flex-wrap gap-4">
                {view.next ? (
                  <Link href={`/learn/${view.next.id}`} className="btn" onClick={() => router.refresh()}>
                    Next: {view.next.title}
                  </Link>
                ) : (
                  <Link href="/interview" className="btn">
                    Try the interview room
                  </Link>
                )}
                <Link href="/today" className="btn btn-paper" onClick={() => router.refresh()}>
                  Back to today
                </Link>
              </div>
            </div>
          )}
        </div>
      </section>

      {shown && <button type="button" className="side-backdrop lg:hidden" aria-label="Close panel" onClick={close} />}
      <aside className="side-panel" aria-hidden={!shown} inert={!shown}>
        <div className="side-head">
          <div className="flex gap-1" role="tablist" aria-label="Side panel">
            {view.theory.length > 0 && (
              <button type="button" role="tab" aria-selected={shown === "theory"} className="side-tab" onClick={() => setPanel("theory")}>
                Theory
              </button>
            )}
            {coachOk && (
              <button type="button" role="tab" aria-selected={shown === "coach"} className="side-tab" onClick={() => setPanel("coach")}>
                Hints &amp; coach
              </button>
            )}
          </div>
          <button type="button" className="side-close" onClick={close} aria-label="Close panel">
            ×
          </button>
        </div>

        <div className="side-body">
          <div hidden={shown !== "theory"}>
            {needed.length > 0 && (
              <p className="text-[13.5px] text-ink-2 mb-4">
                This step uses things you haven&apos;t learned here yet. Here&apos;s the short version.
              </p>
            )}
            <div className="space-y-6">
              {view.theory.map((t) => (
                <details key={t.id} className="theory-item" open={t.reason === "needed"}>
                  <summary>
                    <span className="kicker block">
                      {t.reason === "needed" ? "You'll need this" : t.reason === "refresh" ? "Worth a quick refresh" : "This lesson"}
                    </span>
                    <span className="font-semibold">{t.title}</span>
                  </summary>
                  <div className="mt-3">
                    {t.media
                      .filter((m) => m.kind === "diagram")
                      .slice(0, 1)
                      .map((d) => (
                        <div key={d.title} className="mb-4">
                          <Diagram d={d} />
                        </div>
                      ))}
                    <Markdown text={t.brief} className="text-[14.5px] leading-relaxed" />
                    {t.media
                      .filter((m) => m.kind === "video")
                      .slice(0, 1)
                      .map((v) => (
                        <div key={v.youtube} className="mt-4">
                          <VideoClip v={v} compact />
                        </div>
                      ))}
                    <Link href={`/roadmap/${t.id}`} className="link-quiet text-[13px] mt-3 inline-block">
                      Full topic, in depth →
                    </Link>
                  </div>
                </details>
              ))}
            </div>
            {view.prerequisites.length > 0 && (
              <div className="mt-8">
                <p className="kicker">Builds on</p>
                <ul className="mt-2 space-y-1.5">
                  {view.prerequisites.map((p) => (
                    <li key={p.id} className="flex items-center gap-2 text-[14px]">
                      <Swatch status={p.status} />
                      <Link href={`/learn/${p.id}`} className="hover:text-red">
                        {p.title}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
            )}
            <div className="mt-8">
              <p className="kicker">Interviewers ask</p>
              <ul className="mt-2 space-y-2 text-[14px] text-ink-2">
                {view.skill.interview.map((f) => (
                  <li key={f} className="border-l-2 border-rule pl-3">
                    {f}
                  </li>
                ))}
              </ul>
            </div>
          </div>

          <div hidden={shown !== "coach"}>
            <div ref={setHelpSlot} />
            <p className="mt-6 text-[12px] text-ink-3">
              {view.coachKind === "llm" ? "AI tutor. It gives hints, not answers, unless you ask for the answer." : "Built-in coach (no AI key set). It reads your error and failing tests and asks guiding questions."}
            </p>
          </div>
        </div>
      </aside>
    </div>
  );
}

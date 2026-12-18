"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useMemo, useRef, useState } from "react";
import type { LessonStep, LessonView } from "@/server/views";
import type { PublicItem } from "@/server/content/public";
import type { SubmitResult } from "@/server/actions";
import { ItemRunner } from "./ItemRunner";
import { Markdown } from "./Markdown";
import { ReadAloud } from "./ReadAloud";
import { TraceStepper } from "./TraceStepper";
import { JudgeNotice, STATUS_LABEL, Swatch } from "./bits";
import { Diagram } from "./media/Diagram";
import { VideoClip } from "./media/VideoClip";

type Panel = "theory" | "coach" | null;

type Step = { type: "item"; index: number } | { type: "idea" } | { type: "trace" };

const ROLE_INTRO: Record<string, { title: string; em: string; margin: string }> = {
  hook: {
    title: "Guess first.",
    em: "Before any teaching.",
    margin: "Being wrong here is fine. A guess makes the explanation stick.",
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
  modify: {
    title: "Change working code.",
    em: "Make it do something new.",
    margin: "Run it first and see what it does now. Then change as little as you can.",
  },
  transfer: {
    title: "Same idea, new problem.",
    em: "Different clothes.",
    margin: "Spot which part of the idea you just used applies here. The setting changed; the move didn't.",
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

export function LessonPlayer({ view: initial }: { view: LessonView }) {
  const router = useRouter();
  // Items can grow during the lesson: revealing an answer adds a "same idea, new problem" step.
  const [lessonSteps, setLessonSteps] = useState<LessonStep[]>(initial.steps);
  const view = useMemo(() => ({ ...initial, steps: lessonSteps }), [initial, lessonSteps]);
  const deep = view.route === "deep";
  const steps: Step[] = useMemo(() => {
    const items = lessonSteps.map((_, index) => ({ type: "item" as const, index }));
    const hookCount = lessonSteps.filter((s) => s.item.role === "hook").length;
    const ideas: Step[] = deep ? [{ type: "idea" }, { type: "trace" }] : [{ type: "idea" }];
    return [...items.slice(0, hookCount), ...ideas, ...items.slice(hookCount)];
  }, [lessonSteps, deep]);

  const [passed, setPassed] = useState<Record<string, boolean>>(() =>
    Object.fromEntries(view.steps.map((s) => [s.item.id, s.passed]))
  );
  const [tried, setTried] = useState<Record<string, boolean>>(() =>
    Object.fromEntries(view.steps.map((s) => [s.item.id, s.tried]))
  );
  const [ideaSeen, setIdeaSeen] = useState(initial.steps.some((s) => s.tried && s.item.role !== "hook"));
  const [traceSeen, setTraceSeen] = useState(initial.steps.some((s) => s.tried && !["hook", "predict"].includes(s.item.role)));
  const [suggestDeep, setSuggestDeep] = useState(false);
  const [status, setStatus] = useState(view.status);
  const [justAnswered, setJustAnswered] = useState<string | null>(null);
  const center = useRef<HTMLElement>(null);
  const [helpSlot, setHelpSlot] = useState<HTMLDivElement | null>(null);
  const needed = view.theory.filter((t) => t.reason === "needed");
  const [panel, setPanel] = useState<Panel>(null);
  const [theoryDismissed, setTheoryDismissed] = useState(false);
  // On a phone the panel is a sheet over the question, so it never opens by itself there.
  const [wide, setWide] = useState(false);
  useEffect(() => {
    const mq = window.matchMedia("(min-width: 1024px)");
    const sync = () => setWide(mq.matches);
    sync();
    mq.addEventListener("change", sync);
    return () => mq.removeEventListener("change", sync);
  }, []);
  const [stuck, setStuck] = useState<string | null>(null);

  const firstOpen = steps.findIndex((s) =>
    s.type === "idea"
      ? !ideaSeen
      : s.type === "trace"
        ? !traceSeen
        : !(passed[view.steps[s.index].item.id] || (view.steps[s.index].item.role === "hook" && tried[view.steps[s.index].item.id]))
  );
  const [cursor, setCursor] = useState(firstOpen === -1 ? steps.length : Math.max(0, firstOpen));
  const done = cursor >= steps.length;
  const current = done ? null : steps[cursor];
  const currentItem = current?.type === "item" ? view.steps[current.index] : null;

  const isDone = (s: Step) =>
    s.type === "idea"
      ? ideaSeen
      : s.type === "trace"
        ? traceSeen
        : Boolean(passed[view.steps[s.index].item.id]) ||
        (view.steps[s.index].item.role === "hook" && Boolean(tried[view.steps[s.index].item.id]));

  const onResult = (itemId: string, r: SubmitResult) => {
    setTried((t) => ({ ...t, [itemId]: true }));
    if (r.grade.correct) setPassed((p) => ({ ...p, [itemId]: true }));
    setStatus(r.skillStatus);
    setJustAnswered(itemId);
    setStuck(r.grade.correct ? null : itemId);
    if (r.suggestDeep && !deep) setSuggestDeep(true);
  };

  /** After a revealed answer: put the skill's "same idea, new problem" right after this step. */
  const onSolutionSeen = (transfer: PublicItem | null) => {
    if (!deep) setSuggestDeep(true);
    if (!transfer) return;
    setLessonSteps((list) => {
      if (list.some((x) => x.item.id === transfer.id)) return list;
      const at = currentItem ? list.findIndex((x) => x.item.id === currentItem.item.id) : -1;
      const extra: LessonStep = { item: transfer, label: "Same idea, new problem", passed: false, tried: false };
      return at === -1 ? [...list, extra] : [...list.slice(0, at + 1), extra, ...list.slice(at + 1)];
    });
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
    if (s.type === "idea") return deep ? "Understand the idea" : "The idea, in 3 minutes";
    if (s.type === "trace") return "See it run";
    const st = view.steps[s.index];
    const total = view.steps.filter((x) => x.item.role === st.item.role).length;
    roleCount[st.item.role] = (roleCount[st.item.role] ?? 0) + 1;
    return total > 1 ? `${st.label} (${roleCount[st.item.role]}/${total})` : st.label;
  });

  const intro = currentItem ? ROLE_INTRO[currentItem.item.role] : null;
  const canAdvance =
    currentItem &&
    (passed[currentItem.item.id] ||
      (tried[currentItem.item.id] && (currentItem.item.role === "hook" || currentItem.item.role === "check")) ||
      justAnswered === currentItem.item.id);

  const solo = currentItem?.item.role === "check";
  const coachOk = Boolean(currentItem) && !solo;
  const shown: Panel =
    panel ?? (wide && needed.length > 0 && !theoryDismissed && current?.type === "item" ? "theory" : null);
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
        <p className="mt-2 flex items-center gap-2 text-[14px] text-ink-2">
          <Swatch status={status} /> {STATUS_LABEL[status]}
        </p>
        <p className="mt-3 text-[14px] text-ink-3 hidden lg:block">
          <span className="text-ink-2">Goal:</span> {view.skill.outcome}
        </p>
        <div className="mt-4 text-[14px] border-t border-dashed border-rule pt-3">
          <p className="font-mono text-[12.5px] text-ink-3 uppercase tracking-wide">
            {deep ? "In-depth route" : "Quick route"} · {steps.length} steps
          </p>
          <p className="mt-1.5 flex flex-wrap gap-x-3 gap-y-1">
            {deep ? (
              <Link href={`/learn/${view.skill.id}`} className="link-quiet">
                Back to the quick route
              </Link>
            ) : (
              <>
                <Link href={`/learn/${view.skill.id}?route=deep`} className="link-quiet" title={`${view.otherRouteSteps} smaller steps`}>
                  Practise in depth
                </Link>
                {status !== "known" && (
                  <Link href={`/prove/${view.skill.id}`} className="link-quiet" title="Two solo questions. Pass them and the skill turns green.">
                    Know this? Skip to the solo check
                  </Link>
                )}
              </>
            )}
          </p>
        </div>
        <ol className="mt-5 hidden lg:block">
          {steps.map((s, i) => {
            const d = isDone(s);
            const now = i === cursor;
            return (
              <li key={i}>
                <button
                  onClick={() => go(i)}
                  className={`w-full flex gap-3 items-center py-2 border-b border-dashed border-rule text-left text-[15px] transition-colors hover:text-red ${
                    now ? "font-semibold" : d ? "" : "text-ink-4"
                  }`}
                  aria-current={now ? "step" : undefined}
                >
                  <span
                    className={`w-6 h-6 rounded-full border-[1.5px] flex items-center justify-center font-mono text-[12.5px] flex-none transition-colors duration-300 ${
                      now ? "bg-red border-red text-on-red" : d ? "bg-ink border-ink text-paper" : "border-ink"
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
        <p className="lg:hidden mt-3 font-mono text-[13px] text-ink-3">
          Step {Math.min(cursor + 1, steps.length)} of {steps.length}
        </p>
      </aside>

      <section ref={center} className="pane min-w-0">
        {!done && (
          <div className="lesson-bar">
            <span className="tag">
              STEP {cursor + 1} · {current?.type === "idea" ? "THE IDEA" : current?.type === "trace" ? "SEE IT RUN" : currentItem?.label.toUpperCase()}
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
              {solo && <span className="font-mono text-[12.5px] text-ink-3">Solo: no hints</span>}
            </div>
          </div>
        )}

        <div className="px-5 md:px-12 pt-6 pb-10">
          {!wide && !shown && needed.length > 0 && !theoryDismissed && current?.type === "item" && (
            <p className="lg:hidden mb-4 text-[14.5px] text-ink-2">
              This step uses something you haven&apos;t learned here yet.{" "}
              <button type="button" className="link-quiet" onClick={() => setPanel("theory")}>
                Read the short version
              </button>
            </p>
          )}
          {current?.type === "idea" && (
            <div className="enter max-w-[760px]">
              <h2 className="display text-[34px] md:text-[40px]">
                {view.skill.title}. <em>In three minutes.</em>
              </h2>
              <p className="mt-3 text-[16px] text-ink-3">{view.skill.why}</p>
              <div className="mt-5">
                <ReadAloud text={`${view.skill.idea}\n\nThink of it like this. ${view.skill.analogy}`} lang="en" />
              </div>
              <Markdown text={view.skill.idea} className="mt-4 text-[17.5px] leading-relaxed" />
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
              {!deep && (
                <div className="mt-8">
                  <p className="text-[14.5px] text-ink-3 mb-3">Step through it one line at a time. Say what each variable holds before you press Next.</p>
                  <TraceStepper trace={view.skill.trace} />
                </div>
              )}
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

          {current?.type === "trace" && (
            <div className="enter max-w-[860px]">
              <h2 className="display text-[34px] md:text-[40px]">
                See it run. <em>One line at a time.</em>
              </h2>
              <p className="mt-3 mb-6 text-[16px] text-ink-3 max-w-[64ch]">
                Before each Next, say out loud what every variable will hold. Tracing by hand is the skill that makes the rest easy.
              </p>
              <TraceStepper trace={view.skill.trace} />
              <button
                className="btn mt-8"
                onClick={() => {
                  setTraceSeen(true);
                  go(cursor + 1);
                }}
              >
                I can trace it. Next.
              </button>
            </div>
          )}

          {currentItem && intro && (
            <div key={currentItem.item.id} className="max-w-[860px]">
              <h2 className="display text-[28px] md:text-[34px]">
                {intro.title} <em>{intro.em}</em>
              </h2>
              <p className="mt-2 mb-6 text-[15px] text-ink-3 max-w-[64ch]">{intro.margin}</p>
              {currentItem.item.kind === "code" && view.judge === "off" && (
                <div className="mb-5">
                  <JudgeNotice judge={view.judge} />
                </div>
              )}
              <ItemRunner
                item={currentItem.item}
                context="lesson"
                onResult={(r) => onResult(currentItem.item.id, r)}
                onSolutionSeen={onSolutionSeen}
                helpTarget={helpSlot}
              />
              {stuck === currentItem.item.id && coachOk && shown !== "coach" && (
                <button type="button" className="link-quiet text-[15px] mt-4 enter" onClick={() => setPanel("coach")}>
                  Stuck? Get a hint →
                </button>
              )}
              {suggestDeep && !deep && (
                <div className="mt-6 dashed p-4 max-w-[680px] enter">
                  <p className="text-[15.5px]">
                    This one&apos;s putting up a fight. The in-depth route takes it in smaller steps: see it run, fix a bug, change working code, then build.
                  </p>
                  <Link href={`/learn/${view.skill.id}?route=deep`} className="btn btn-paper btn-sm mt-3">
                    Practise this in depth
                  </Link>
                </div>
              )}
              {!canAdvance && currentItem.item.role === "hook" && (
                <button type="button" className="link-quiet text-[15px] mt-6" onClick={() => go(cursor + 1)}>
                  Skip the guess
                </button>
              )}
              {canAdvance && (
                <div className="mt-8 flex items-center gap-4">
                  <button className="btn btn-ink" onClick={() => go(cursor + 1)}>
                    {cursor + 1 < steps.length ? "Next step →" : "Finish"}
                  </button>
                  {!passed[currentItem.item.id] && currentItem.item.role !== "hook" && currentItem.item.role !== "check" && (
                    <span className="text-[14px] text-ink-3">You can come back to this one.</span>
                  )}
                </div>
              )}
            </div>
          )}

          {done && (
            <div className="enter max-w-[680px]">
              <span className="tag">{deep ? "IN-DEPTH ROUTE DONE" : "LESSON DONE"}</span>
              <h2 className="display text-[38px] mt-4">
                {status === "known" ? (
                  <>
                    Proven. <em>You did that alone.</em>
                  </>
                ) : (
                  <>
                    Lesson finished. <em>Not proven yet.</em>
                  </>
                )}
              </h2>
              <p className="mt-4 text-[17px] text-ink-2">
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
                {!deep && status !== "known" && (
                  <Link href={`/learn/${view.skill.id}?route=deep`} className="btn btn-paper">
                    Practise in depth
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
              <p className="text-[14.5px] text-ink-2 mb-4">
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
                    <Markdown text={t.brief} className="text-[15.5px] leading-relaxed" />
                    {t.media
                      .filter((m) => m.kind === "video")
                      .slice(0, 1)
                      .map((v) => (
                        <div key={v.youtube} className="mt-4">
                          <VideoClip v={v} compact />
                        </div>
                      ))}
                    <Link href={`/roadmap/${t.id}`} className="link-quiet text-[14px] mt-3 inline-block">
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
                    <li key={p.id} className="flex items-center gap-2 text-[15px]">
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
              <ul className="mt-2 space-y-2 text-[15px] text-ink-2">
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
            <p className="mt-6 text-[13px] text-ink-3">
              {view.coachKind === "llm" ? "AI tutor. It gives hints, not answers, unless you ask for the answer." : "Built-in coach (no AI key set). It reads your error and failing tests and asks guiding questions."}
            </p>
          </div>
        </div>
      </aside>
    </div>
  );
}

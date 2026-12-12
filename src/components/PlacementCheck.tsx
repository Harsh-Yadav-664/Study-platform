"use client";

import React, { useMemo, useRef, useState } from "react";
import {
  ArrowRight,
  CheckCircle2,
  Compass,
  HelpCircle,
  SkipForward,
  Sparkles,
  XCircle,
} from "lucide-react";
import { PLACEMENT_QUESTIONS, SKILL_NODES } from "@/data";
import {
  buildPlacementDiagnosis,
  createPlacementSession,
  PlacementSessionState,
  selectNextPlacementQuestion,
  submitPlacementAnswer,
} from "@/server/learner/placement";
import { getOrderedSkillsForPath, PATH_META } from "@/server/learner/skillGraph";
import { BktState, PathId, PlacementQuestion, SelfRating, SkillNode } from "@/types/learning";
import { RichText } from "@/components/RichText";

interface PlacementCheckProps {
  initialPath: PathId;
  onComplete: (result: {
    pathId: PathId;
    masteryBySkill: Record<string, BktState>;
    summaryLines: [string, string];
    recommendedSkillId?: string;
  }) => void;
  onCancel: () => void;
}

export function PlacementCheck({
  initialPath,
  onComplete,
  onCancel,
}: PlacementCheckProps) {
  const [phase, setPhase] = useState<"intro" | "questions" | "result">("intro");
  const [pathId, setPathId] = useState<PathId>(initialPath);
  const [selfRatings, setSelfRatings] = useState<Record<string, SelfRating>>({});
  const [session, setSession] = useState<PlacementSessionState | null>(null);
  const [activeQuestion, setActiveQuestion] = useState<PlacementQuestion | null>(null);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [feedback, setFeedback] = useState<{
    correct: boolean;
    skipped: boolean;
    explanation: string;
  } | null>(null);

  const qStartRef = useRef<number>(Date.now());

  const orderedSkills = useMemo(
    () => getOrderedSkillsForPath(pathId, SKILL_NODES, {}),
    [pathId]
  );

  const questionsPool = useMemo(() => {
    const skillSet = new Set(orderedSkills.map((s) => s.id));
    return PLACEMENT_QUESTIONS.filter((q) => skillSet.has(q.skillId));
  }, [orderedSkills]);

  const startQuestions = () => {
    const sess = createPlacementSession({
      pathId,
      orderedSkills,
      questionsPool,
      selfRatings,
      maxQuestions: Math.min(12, Math.max(6, orderedSkills.length)),
    });
    const firstQ = selectNextPlacementQuestion(sess);
    setSession(sess);
    setActiveQuestion(firstQ);
    setSelectedOption(null);
    setFeedback(null);
    qStartRef.current = Date.now();
    setPhase(firstQ ? "questions" : "result");
  };

  const currentQuestion = activeQuestion;

  const handleRecordAnswer = (opts: { skipped: boolean; errorKind?: "syntax" | "logic" | "none" }) => {
    if (!session || !currentQuestion) return;
    const isCorrect =
      !opts.skipped &&
      selectedOption !== null &&
      selectedOption === currentQuestion.correctOptionIndex;
    const elapsedMs = Date.now() - qStartRef.current;

    const inferredErrorKind: "syntax" | "logic" | "none" = isCorrect
      ? "none"
      : opts.skipped
        ? "none"
        : opts.errorKind ??
          (currentQuestion.type === "predict_output" ? "logic" : "syntax");

    const nextSess = submitPlacementAnswer(session, {
      questionId: currentQuestion.id,
      skillId: currentQuestion.skillId,
      correct: isCorrect,
      skipped: opts.skipped,
      timeMs: elapsedMs,
      errorKind: inferredErrorKind,
    });

    setSession(nextSess);
    setFeedback({
      correct: isCorrect,
      skipped: opts.skipped,
      explanation: currentQuestion.explanation,
    });
  };

  const handleAdvance = () => {
    if (!session) return;
    const nextQ = selectNextPlacementQuestion(session);
    if (session.done || !nextQ) {
      setActiveQuestion(null);
      setPhase("result");
      return;
    }
    setActiveQuestion(nextQ);
    setSelectedOption(null);
    setFeedback(null);
    qStartRef.current = Date.now();
  };

  if (phase === "intro") {
    return (
      <div className="mx-auto max-w-4xl space-y-6 px-4 py-8">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/70 p-6">
          <div className="flex items-center justify-between gap-3">
            <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-300">
              <Compass className="h-3.5 w-3.5" />
              Adaptive Placement Check (~5–10 min)
            </span>
            <button
              type="button"
              onClick={onCancel}
              className="text-xs text-zinc-400 hover:text-zinc-200"
            >
              Skip for now
            </button>
          </div>

          <h1 className="mt-3 text-2xl font-bold text-zinc-50">
            Find your exact starting point—no guesswork
          </h1>
          <p className="mt-2 text-xs leading-relaxed text-zinc-300">
            Instead of grinding easy loops you already know—or jumping into NumPy while forgetting mutability—this adaptive check binary-searches your skill map.{" "}
            <strong>&ldquo;I don&apos;t know&rdquo; is normal evidence, not failure.</strong>
          </p>

          <div className="mt-5 space-y-2">
            <div className="text-xs font-semibold text-zinc-200">1. Choose your target path</div>
            <div className="grid gap-2.5 sm:grid-cols-2">
              {PATH_META.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => setPathId(p.id)}
                  className={`rounded-xl border p-3.5 text-left transition ${
                    pathId === p.id
                      ? "border-emerald-500/60 bg-emerald-500/10"
                      : "border-zinc-800 bg-zinc-950/60 hover:border-zinc-700"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-xs font-semibold text-zinc-100">{p.title}</span>
                    <span className="rounded bg-zinc-800 px-1.5 py-0.5 text-[10px] text-zinc-300">
                      {p.badge}
                    </span>
                  </div>
                  <p className="mt-1 text-[11px] text-zinc-400">{p.subtitle}</p>
                </button>
              ))}
            </div>
          </div>

          <div className="mt-5 space-y-2">
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold text-zinc-200">
                2. Optional quick self-rating (answers override this automatically)
              </span>
              <span className="text-[11px] text-zinc-500">
                {orderedSkills.length} skills on path
              </span>
            </div>
            <div className="max-h-56 space-y-2 overflow-y-auto rounded-xl border border-zinc-800 bg-zinc-950/60 p-3">
              {orderedSkills.map((sk: SkillNode) => {
                const cur = selfRatings[sk.id];
                return (
                  <div
                    key={sk.id}
                    className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-zinc-800/70 bg-zinc-900/50 px-3 py-2"
                  >
                    <span className="text-xs text-zinc-200">{sk.title}</span>
                    <div className="flex gap-1">
                      {(
                        [
                          ["never_seen", "Never seen"],
                          ["seen_it", "Seen it"],
                          ["comfortable", "Comfortable"],
                        ] as const
                      ).map(([val, label]) => (
                        <button
                          key={val}
                          type="button"
                          onClick={() => setSelfRatings((r) => ({ ...r, [sk.id]: val }))}
                          className={`rounded px-2 py-0.5 text-[10px] font-medium transition ${
                            cur === val
                              ? "bg-emerald-500 text-zinc-950"
                              : "bg-zinc-800 text-zinc-400 hover:text-zinc-200"
                          }`}
                        >
                          {label}
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          <div className="mt-6 flex items-center justify-end gap-3">
            <button
              type="button"
              onClick={startQuestions}
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
            >
              Start Adaptive Check
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    );
  }

  if (phase === "questions" && session && currentQuestion) {
    const skill = orderedSkills.find((s) => s.id === currentQuestion.skillId);

    return (
      <div className="mx-auto max-w-3xl space-y-5 px-4 py-8">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/75 p-6">
          <div className="flex items-center justify-between text-xs text-zinc-400">
            <span className="rounded bg-zinc-800 px-2 py-0.5 font-medium text-zinc-200">
              Topic: {skill?.title ?? currentQuestion.skillId}
            </span>
            <span>
              Question {feedback ? session.answered.length : session.answered.length + 1} (adaptive · max {session.maxQuestions})
            </span>
          </div>

          <div className="mt-2 h-1.5 overflow-hidden rounded-full bg-zinc-800">
            <div
              className="h-full bg-emerald-500 transition-all"
              style={{
                width: `${Math.min(100, Math.round(((session.answered.length + 1) / session.maxQuestions) * 100))}%`,
              }}
            />
          </div>

          <h2 className="mt-5 text-base font-semibold text-zinc-100">
            <RichText text={currentQuestion.prompt} />
          </h2>

          {currentQuestion.code && (
            <pre className="mt-3 overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-950 p-4 font-mono text-xs leading-relaxed text-emerald-200">
              {currentQuestion.code}
            </pre>
          )}

          {currentQuestion.options && (
            <div className="mt-4 space-y-2">
              {currentQuestion.options.map((opt, idx) => {
                const chosen = selectedOption === idx;
                const isRight = idx === currentQuestion.correctOptionIndex;
                let borderStyle =
                  "border-zinc-800 bg-zinc-950/70 text-zinc-200 hover:border-zinc-700";
                if (feedback) {
                  if (isRight) borderStyle = "border-emerald-500/60 bg-emerald-500/15 text-emerald-200";
                  else if (chosen) borderStyle = "border-rose-500/60 bg-rose-500/15 text-rose-200";
                } else if (chosen) {
                  borderStyle = "border-emerald-500/60 bg-emerald-500/10 text-zinc-100";
                }

                return (
                  <button
                    key={idx}
                    type="button"
                    disabled={Boolean(feedback)}
                    onClick={() => setSelectedOption(idx)}
                    className={`flex w-full items-start gap-2 rounded-xl border px-4 py-3 text-left text-xs transition ${borderStyle}`}
                  >
                    <span className="font-mono text-zinc-500">
                      {String.fromCharCode(65 + idx)}.
                    </span>
                    <RichText text={opt} className="flex-1" />
                  </button>
                );
              })}
            </div>
          )}

          {feedback && (
            <div
              className={`mt-4 rounded-xl border p-3.5 text-xs ${
                feedback.correct
                  ? "border-emerald-500/30 bg-emerald-500/10 text-emerald-200"
                  : "border-amber-500/30 bg-amber-500/10 text-amber-200"
              }`}
            >
              <div className="flex items-center gap-1.5 font-semibold">
                {feedback.correct ? (
                  <>
                    <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                    <span>Nice! Moving up to harder concepts.</span>
                  </>
                ) : feedback.skipped ? (
                  <>
                    <HelpCircle className="h-4 w-4 text-amber-400" />
                    <span>Marked as &ldquo;Need to learn&rdquo; — stepping to fundamentals.</span>
                  </>
                ) : (
                  <>
                    <XCircle className="h-4 w-4 text-rose-400" />
                    <span>Good signal! Adjusting map to reinforce this concept.</span>
                  </>
                )}
              </div>
              <RichText
                text={feedback.explanation}
                className="mt-1.5 text-[11px] leading-relaxed text-zinc-200"
              />
            </div>
          )}

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-zinc-800 pt-4">
            {!feedback ? (
              <>
                <button
                  type="button"
                  onClick={() => handleRecordAnswer({ skipped: true })}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-zinc-700 bg-zinc-950 px-3.5 py-2 text-xs font-medium text-zinc-300 hover:border-amber-500/40 hover:text-amber-200"
                >
                  <SkipForward className="h-3.5 w-3.5" />
                  I don&apos;t know (Skip)
                </button>
                <button
                  type="button"
                  disabled={selectedOption === null}
                  onClick={() => handleRecordAnswer({ skipped: false })}
                  className="rounded-xl bg-emerald-500 px-5 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400 disabled:opacity-40"
                >
                  Submit Answer
                </button>
              </>
            ) : (
              <div className="flex w-full justify-end">
                <button
                  type="button"
                  onClick={handleAdvance}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-5 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
                >
                  {session.done || !selectNextPlacementQuestion(session)
                    ? "See My Skill Map"
                    : "Next Question"}
                  <ArrowRight className="h-3.5 w-3.5" />
                </button>
              </div>
            )}
          </div>
        </div>
      </div>
    );
  }

  // Result Diagnosis Screen
  if (session) {
    const diag = buildPlacementDiagnosis(
      orderedSkills,
      session.masteryBySkill,
      session.answered
    );

    return (
      <div className="mx-auto max-w-4xl space-y-6 px-4 py-8">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/75 p-6">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-300">
            <Sparkles className="h-3.5 w-3.5" />
            Placement Complete ({session.answered.length} questions)
          </span>

          <h1 className="mt-3 text-xl font-bold text-zinc-50 sm:text-2xl">
            {diag.summaryLines[0]}
          </h1>
          <p className="mt-1.5 text-sm text-emerald-300">{diag.summaryLines[1]}</p>

          <div className="mt-5 grid gap-2.5 sm:grid-cols-2">
            {orderedSkills.map((sk) => {
              const st = session.masteryBySkill[sk.id];
              const badge =
                st?.status === "known"
                  ? "bg-emerald-500/15 text-emerald-300 border-emerald-500/30"
                  : st?.status === "shaky"
                    ? "bg-amber-500/15 text-amber-300 border-amber-500/30"
                    : "bg-zinc-900 text-zinc-400 border-zinc-800";
              const label =
                st?.status === "known"
                  ? "Known"
                  : st?.status === "shaky"
                    ? "Shaky"
                    : "Not Learned";

              return (
                <div
                  key={sk.id}
                  className={`flex items-center justify-between rounded-xl border px-3.5 py-2.5 text-xs ${badge}`}
                >
                  <span className="font-medium">{sk.title}</span>
                  <span className="font-semibold">
                    {label} ({Math.round((st?.pKnown ?? 0.25) * 100)}%)
                  </span>
                </div>
              );
            })}
          </div>

          <div className="mt-6 flex justify-end">
            <button
              type="button"
              onClick={() =>
                onComplete({
                  pathId,
                  masteryBySkill: session.masteryBySkill,
                  summaryLines: diag.summaryLines,
                  recommendedSkillId: diag.recommendedStartSkill?.id,
                })
              }
              className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-5 py-2.5 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
            >
              Open My Today Plan & Skill Map
              <ArrowRight className="h-3.5 w-3.5" />
            </button>
          </div>
        </div>
      </div>
    );
  }

  return null;
}

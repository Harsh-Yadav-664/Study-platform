"use client";

import React, { useMemo, useRef, useState } from "react";
import dynamic from "next/dynamic";
import {
  ArrowDown,
  ArrowLeft,
  ArrowRight,
  ArrowUp,
  BookOpen,
  Bot,
  CheckCircle2,
  FastForward,
  HelpCircle,
  Lightbulb,
  Play,
  ShieldCheck,
  Sparkles,
  StepForward,
  XCircle,
} from "lucide-react";
import { RUNG_ITEMS } from "@/data";
import { pyodideClient } from "@/lib/pyodideClient";
import {
  AiSettings,
  BktState,
  ExecutionResult,
  PublicChallenge,
  RungItem,
  SkillNode,
} from "@/types/learning";
import { RichText } from "@/components/RichText";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center bg-zinc-950 text-xs text-zinc-500">
      Loading Editor...
    </div>
  ),
});

interface SkillLadderProps {
  skill: SkillNode;
  mastery?: BktState;
  linkedChallenges: PublicChallenge[];
  aiSettings: AiSettings;
  topMistakeTags: string[];
  onBackToMap: () => void;
  onOpenChallengeInPractice: (ch: PublicChallenge) => void;
  onRecordSkillCheck: (params: {
    skillId: string;
    passed: boolean;
    hintsUsed: number;
    timeSeconds: number;
    errorKind?: "syntax" | "logic" | "none";
  }) => BktState;
}

const HINT_LEVEL_LABELS = ["1. Nudge", "2. Concept", "3. Pseudocode", "4. Partial Code"];

function deterministicShuffle(lines: string[], seedStr: string): string[] {
  const arr = [...lines];
  let seed = 0;
  for (let i = 0; i < seedStr.length; i++) seed = (seed * 31 + seedStr.charCodeAt(i)) >>> 0;
  for (let i = arr.length - 1; i > 0; i--) {
    seed = (seed * 1664525 + 1013904223) >>> 0;
    const j = seed % (i + 1);
    [arr[i], arr[j]] = [arr[j], arr[i]];
  }
  // Ensure order differs from exact answer if >= 2 lines
  if (arr.length >= 2 && arr.every((l, idx) => l === lines[idx])) {
    [arr[0], arr[1]] = [arr[1], arr[0]];
  }
  return arr;
}

export function SkillLadder({
  skill,
  mastery,
  linkedChallenges,
  aiSettings,
  topMistakeTags,
  onBackToMap,
  onOpenChallengeInPractice,
  onRecordSkillCheck,
}: SkillLadderProps) {
  const items = useMemo(
    () => RUNG_ITEMS.filter((r) => r.skillId === skill.id),
    [skill.id]
  );

  const predictItem = items.find((i) => i.type === "predict_output");
  const parsonsItem = items.find((i) => i.type === "parsons_reorder");
  const fixItem = items.find((i) => i.type === "fix_bug" || i.type === "fill_blank");
  const explainItem = items.find((i) => i.type === "explain_back");
  const checkItem = items.find((i) => i.type === "unaided_check");

  // Build ordered dynamic rungs sequentially (no skipped numbers)
  const rungs = useMemo(() => {
    const raw: { id: string; title: string }[] = [
      { id: "why", title: "Why & Facts" },
      { id: "explain", title: "Memory Model" },
      { id: "worked", title: "Worked Trace" },
    ];
    if (predictItem) raw.push({ id: "predict", title: "Predict Output" });
    if (parsonsItem) raw.push({ id: "parsons", title: "Reorder Lines" });
    if (fixItem) raw.push({ id: "fix", title: "Fix the Bug" });
    if (linkedChallenges.length > 0) raw.push({ id: "build", title: "Write It Yourself" });
    if (explainItem) raw.push({ id: "explain_back", title: "Explain Back" });
    if (checkItem) raw.push({ id: "check", title: "Unaided Check" });
    return raw.map((r, i) => ({ id: r.id, label: `${i + 1}. ${r.title}` }));
  }, [predictItem, parsonsItem, fixItem, linkedChallenges.length, explainItem, checkItem]);

  const [rungIdx, setRungIdx] = useState(0);
  const [workedStepIdx, setWorkedStepIdx] = useState(0);

  // Predict state
  const [predictChoice, setPredictChoice] = useState<number | null>(null);
  const [predictResult, setPredictResult] = useState<"pass" | "fail" | null>(null);

  // Parsons state
  const [parsonsLines, setParsonsLines] = useState<string[]>(() =>
    parsonsItem?.linesToOrder
      ? deterministicShuffle(parsonsItem.linesToOrder, parsonsItem.id)
      : []
  );
  const [parsonsStatus, setParsonsStatus] = useState<"pass" | "fail" | null>(null);

  // Fix-bug state (with 4-level hint ladder)
  const [fixCode, setFixCode] = useState(fixItem?.starterCode ?? "");
  const [fixHintsUsed, setFixHintsUsed] = useState(0);
  const [fixExecResult, setFixExecResult] = useState<ExecutionResult | null>(null);
  const [isRunningCode, setIsRunningCode] = useState(false);

  // Explain-back state
  const [explainText, setExplainText] = useState("");
  const [explainFeedback, setExplainFeedback] = useState<{
    passed: boolean;
    message: string;
  } | null>(null);
  const [isGradingExplain, setIsGradingExplain] = useState(false);

  // Unaided check state
  const [checkCode, setCheckCode] = useState(checkItem?.starterCode ?? "");
  const [checkExecResult, setCheckExecResult] = useState<ExecutionResult | null>(null);
  const [sessionDone, setSessionDone] = useState<{
    passed: boolean;
    updatedMastery: BktState;
    summaryText: string;
  } | null>(null);

  // Adaptive counters
  const [cleanAceCount, setCleanAceCount] = useState(0);
  const [failCountOnRung, setFailCountOnRung] = useState(0);
  const checkStartRef = useRef<number>(0);

  React.useEffect(() => {
    checkStartRef.current = Date.now();
  }, [skill.id]);

  const currentRung = rungs[rungIdx] ?? rungs[0];
  const workedExample = skill.workedExamples[0];

  const moveRung = (nextIdx: number) => {
    setRungIdx(Math.max(0, Math.min(rungs.length - 1, nextIdx)));
    setFailCountOnRung(0);
    if (rungs[nextIdx]?.id === "check") {
      checkStartRef.current = Date.now();
    }
  };

  const handleRunExecutable = async (
    targetItem: RungItem,
    userCode: string,
    isUnaidedCheck: boolean
  ) => {
    setIsRunningCode(true);
    try {
      const res = await pyodideClient.execute(
        userCode,
        targetItem.astRules,
        targetItem.tests ?? [],
        Boolean(targetItem.requiresNumpy)
      );
      if (isUnaidedCheck) {
        setCheckExecResult(res);
        const elapsed = Math.max(1, Math.round((Date.now() - checkStartRef.current) / 1000));
        const errKind: "syntax" | "logic" | "none" = res.ok
          ? "none"
          : res.syntaxError
            ? "syntax"
            : "logic";

        const updated = onRecordSkillCheck({
          skillId: skill.id,
          passed: res.ok,
          hintsUsed: 0,
          timeSeconds: elapsed,
          errorKind: errKind,
        });

        if (res.ok) {
          setSessionDone({
            passed: true,
            updatedMastery: updated,
            summaryText: `You nailed "${skill.title}" unaided (${elapsed}s)! Your BKT confidence rose to ${Math.round(updated.pKnown * 100)}% (${updated.status.replace("_", " ")}), and a spaced review is scheduled.`,
          });
        } else {
          setFailCountOnRung((c) => c + 1);
        }
      } else {
        setFixExecResult(res);
        if (res.ok) {
          if (fixHintsUsed === 0) setCleanAceCount((c) => c + 1);
        } else {
          setFailCountOnRung((c) => c + 1);
        }
      }
    } finally {
      setIsRunningCode(false);
    }
  };

  const handleGradeExplainBack = async () => {
    const text = explainText.trim();
    if (!text || !explainItem) return;
    setIsGradingExplain(true);

    try {
      if (aiSettings.provider !== "built-in") {
        const resp = await fetch("/api/coach", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            provider: aiSettings.provider,
            apiKey: aiSettings.apiKey,
            model: aiSettings.model,
            ollamaUrl: aiSettings.ollamaUrl,
            challengeTitle: `${skill.title} — Explain It Back`,
            challengePrompt: explainItem.prompt,
            userCode: text,
            question: `Grade this student explanation conceptually (not exact wording): "${text}"`,
            mode: "explain_back",
            topMistakeTags,
          }),
        });
        const data = await resp.json();
        if (data.reply) {
          const passed = !data.reply.trim().toUpperCase().startsWith("RETRY:");
          setExplainFeedback({ passed, message: data.reply });
          return;
        }
      }

      // Deterministic concept keyword check when offline/built-in
      const lower = text.toLowerCase();
      const keywords = explainItem.rubricKeywords ?? [];
      const matched = keywords.filter((kw) => lower.includes(kw.toLowerCase()));
      const passed = text.length >= 20 && matched.length >= Math.min(2, keywords.length);
      setExplainFeedback({
        passed,
        message: passed
          ? `Nice—you captured the core idea (${matched.join(", ")}). Sample phrasing: "${explainItem.sampleAnswer}"`
          : `Almost there! Try mentioning key ideas like ${keywords.slice(0, 3).join(", ")} in your own words.`,
      });
    } finally {
      setIsGradingExplain(false);
    }
  };

  const swapParsonsLine = (idx: number, dir: -1 | 1) => {
    const target = idx + dir;
    if (target < 0 || target >= parsonsLines.length) return;
    const copy = [...parsonsLines];
    [copy[idx], copy[target]] = [copy[target], copy[idx]];
    setParsonsLines(copy);
    setParsonsStatus(null);
  };

  const canSkipToUnaided =
    cleanAceCount >= 2 && currentRung.id !== "check" && checkItem !== undefined;

  return (
    <div className="mx-auto max-w-5xl space-y-5 px-4 py-6">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-3 rounded-2xl border border-zinc-800 bg-zinc-900/75 px-5 py-4">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onBackToMap}
            className="inline-flex items-center gap-1 rounded-lg border border-zinc-700 bg-zinc-950 px-2.5 py-1.5 text-xs text-zinc-300 hover:text-white"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Skill Map
          </button>
          <div>
            <h1 className="text-base font-bold text-zinc-100">{skill.title}</h1>
            <p className="text-[11px] text-zinc-400">
              Mastery:{" "}
              <strong className="text-emerald-300">
                {Math.round((mastery?.pKnown ?? 0.25) * 100)}% (
                {(mastery?.status ?? "not_learned").replace("_", " ")})
              </strong>
            </p>
          </div>
        </div>

        {canSkipToUnaided && (
          <button
            type="button"
            onClick={() => moveRung(rungs.findIndex((r) => r.id === "check"))}
            className="inline-flex items-center gap-1.5 rounded-xl border border-emerald-500/40 bg-emerald-500/15 px-3 py-1.5 text-xs font-semibold text-emerald-300 hover:bg-emerald-500/25"
          >
            <FastForward className="h-3.5 w-3.5" />
            Acing Rungs — Jump to Unaided Check
          </button>
        )}
      </div>

      {/* 9-Rung Progress Stepper */}
      <div className="flex gap-1.5 overflow-x-auto pb-1">
        {rungs.map((r, idx) => (
          <button
            key={r.id}
            type="button"
            onClick={() => moveRung(idx)}
            className={`shrink-0 rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
              idx === rungIdx
                ? "border-emerald-500/60 bg-emerald-500/15 text-emerald-200"
                : idx < rungIdx
                  ? "border-zinc-800 bg-zinc-900 text-zinc-300"
                  : "border-zinc-800/70 bg-zinc-950 text-zinc-500 hover:text-zinc-300"
            }`}
          >
            {r.label}
          </button>
        ))}
      </div>

      {/* Adaptive Extra Scaffold Warning on 2+ Failures */}
      {failCountOnRung >= 2 && workedExample && currentRung.id !== "worked" && (
        <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 text-xs">
          <div className="flex items-center justify-between gap-2">
            <span className="font-semibold text-amber-200">
              Stuck twice here — want a quick extra look at the Worked Trace?
            </span>
            <button
              type="button"
              onClick={() => moveRung(rungs.findIndex((r) => r.id === "worked"))}
              className="rounded-lg bg-amber-500/20 px-3 py-1 font-medium text-amber-200 hover:bg-amber-500/30"
            >
              Review Worked Trace
            </button>
          </div>
        </div>
      )}

      {/* Main Rung Content Card */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-6">
        {currentRung.id === "why" && (
          <div className="space-y-5">
            <div>
              <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                Rung {rungIdx + 1} · Why It Matters
              </span>
              <RichText text={skill.whyItMatters} className="mt-2 text-sm leading-relaxed text-zinc-200" />
            </div>

            <div className="rounded-xl border border-zinc-800 bg-zinc-950/70 p-4">
              <div className="flex items-center gap-2 text-xs font-semibold text-amber-300">
                <BookOpen className="h-4 w-4" />
                <span>Common Interview Facts (Zero Gaps)</span>
              </div>
              <ul className="mt-3 space-y-2 text-xs text-zinc-300">
                {skill.interviewFacts.map((fact, idx) => (
                  <li key={idx} className="flex items-start gap-2">
                    <span className="text-emerald-400">•</span>
                    <RichText text={fact} className="flex-1" />
                  </li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {currentRung.id === "explain" && (
          <div className="grid gap-6 lg:grid-cols-2">
            <div className="space-y-3">
              <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                Rung {rungIdx + 1} · Concept Breakdown
              </span>
              <RichText
                text={skill.explainMarkdown}
                className="text-xs leading-6 text-zinc-200"
              />
            </div>

            <div className="rounded-xl border border-emerald-500/25 bg-zinc-950/80 p-4">
              <div className="text-xs font-semibold text-emerald-300">
                Memory Diagram: {skill.memoryDiagram.title}
              </div>
              <div className="mt-3 space-y-2.5">
                {skill.memoryDiagram.variables.map((v) => (
                  <div
                    key={v.name}
                    className="flex flex-wrap items-center gap-2 rounded-lg border border-zinc-800 bg-zinc-900/70 p-2.5 text-xs"
                  >
                    <code className="rounded bg-zinc-800 px-2 py-0.5 font-mono text-amber-300">
                      {v.name}
                    </code>
                    <span className="text-zinc-500">→</span>
                    <code className="rounded bg-emerald-500/10 px-2 py-0.5 font-mono text-emerald-200">
                      {v.pointsTo}
                    </code>
                    {v.note && <span className="text-[11px] text-zinc-400">({v.note})</span>}
                  </div>
                ))}
              </div>
              <RichText text={skill.memoryDiagram.caption} className="mt-3 text-[11px] text-zinc-400" />
            </div>
          </div>
        )}

        {currentRung.id === "worked" && workedExample && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                  Rung {rungIdx + 1} · Line-by-Line Worked Trace
                </span>
                <h2 className="mt-1 text-sm font-semibold text-zinc-100">
                  {workedExample.title}
                </h2>
              </div>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={workedStepIdx === 0}
                  onClick={() => setWorkedStepIdx((i) => Math.max(0, i - 1))}
                  className="rounded-lg border border-zinc-700 px-2.5 py-1 text-xs text-zinc-300 disabled:opacity-40"
                >
                  Prev Line
                </button>
                <button
                  type="button"
                  disabled={workedStepIdx >= workedExample.steps.length - 1}
                  onClick={() =>
                    setWorkedStepIdx((i) => Math.min(workedExample.steps.length - 1, i + 1))
                  }
                  className="inline-flex items-center gap-1 rounded-lg bg-emerald-500 px-3 py-1 text-xs font-semibold text-zinc-950 disabled:opacity-40"
                >
                  <StepForward className="h-3.5 w-3.5" />
                  Step Line
                </button>
              </div>
            </div>

            <div className="grid gap-4 lg:grid-cols-2">
              <div className="rounded-xl border border-zinc-800 bg-zinc-950 p-3 font-mono text-xs">
                {workedExample.code.split("\n").map((lineText, idx) => {
                  const lineNo = idx + 1;
                  const active = workedExample.steps[workedStepIdx]?.line === lineNo;
                  return (
                    <div
                      key={lineNo}
                      className={`flex gap-3 rounded px-2 py-1 ${
                        active ? "bg-emerald-500/20 text-emerald-200" : "text-zinc-400"
                      }`}
                    >
                      <span className="w-5 text-right text-zinc-600">{lineNo}</span>
                      <span className="whitespace-pre">{lineText}</span>
                    </div>
                  );
                })}
              </div>

              <div className="space-y-3 rounded-xl border border-zinc-800 bg-zinc-950/70 p-4 text-xs">
                <div className="text-[11px] font-semibold uppercase text-zinc-400">
                  Step {workedStepIdx + 1} / {workedExample.steps.length} · Line{" "}
                  {workedExample.steps[workedStepIdx]?.line}
                </div>
                <div className="rounded-lg border border-emerald-500/30 bg-emerald-500/10 p-3 font-mono text-emerald-200">
                  {workedExample.steps[workedStepIdx]?.state}
                </div>
                <p className="text-zinc-300">{workedExample.steps[workedStepIdx]?.note}</p>
              </div>
            </div>
          </div>
        )}

        {currentRung.id === "predict" && predictItem && (
          <div className="space-y-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
              Rung {rungIdx + 1} · Predict the Output
            </span>
            <h2 className="text-sm font-semibold text-zinc-100">
              <RichText text={predictItem.prompt} />
            </h2>
            {predictItem.code && (
              <pre className="overflow-x-auto rounded-xl border border-zinc-800 bg-zinc-950 p-4 font-mono text-xs text-emerald-200">
                {predictItem.code}
              </pre>
            )}
            <div className="space-y-2">
              {predictItem.options?.map((opt, idx) => {
                const chosen = predictChoice === idx;
                const isRight = idx === predictItem.correctOptionIndex;
                let cls = "border-zinc-800 bg-zinc-950/70 text-zinc-200";
                if (predictResult) {
                  if (isRight) cls = "border-emerald-500/60 bg-emerald-500/15 text-emerald-200";
                  else if (chosen) cls = "border-rose-500/60 bg-rose-500/15 text-rose-200";
                } else if (chosen) {
                  cls = "border-emerald-500/60 bg-emerald-500/10 text-zinc-100";
                }
                return (
                  <button
                    key={idx}
                    type="button"
                    disabled={predictResult === "pass"}
                    onClick={() => {
                      setPredictChoice(idx);
                      if (idx === predictItem.correctOptionIndex) {
                        setPredictResult("pass");
                        setCleanAceCount((c) => c + 1);
                      } else {
                        setPredictResult("fail");
                        setFailCountOnRung((c) => c + 1);
                      }
                    }}
                    className={`w-full rounded-xl border px-4 py-2.5 text-left text-xs ${cls}`}
                  >
                    {opt}
                  </button>
                );
              })}
            </div>
            {predictResult && (
              <div className="rounded-xl border border-zinc-800 bg-zinc-950 p-3 text-xs text-zinc-300">
                <RichText text={predictItem.explanation} />
              </div>
            )}
          </div>
        )}

        {currentRung.id === "parsons" && parsonsItem && (
          <div className="space-y-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
              Rung {rungIdx + 1} · Reorder the Lines (Parsons Problem — Lowers Blank-Page Freeze)
            </span>
            <h2 className="text-sm font-semibold text-zinc-100">
              <RichText text={parsonsItem.prompt} />
            </h2>
            <div className="space-y-2">
              {parsonsLines.map((line, idx) => (
                <div
                  key={`${idx}-${line}`}
                  className="flex items-center justify-between gap-2 rounded-xl border border-zinc-800 bg-zinc-950 px-3 py-2"
                >
                  <code className="whitespace-pre font-mono text-xs text-emerald-200">{line}</code>
                  <div className="flex gap-1">
                    <button
                      type="button"
                      disabled={idx === 0}
                      onClick={() => swapParsonsLine(idx, -1)}
                      className="rounded border border-zinc-800 p-1 text-zinc-400 hover:text-white disabled:opacity-30"
                      title="Move up"
                    >
                      <ArrowUp className="h-3.5 w-3.5" />
                    </button>
                    <button
                      type="button"
                      disabled={idx === parsonsLines.length - 1}
                      onClick={() => swapParsonsLine(idx, 1)}
                      className="rounded border border-zinc-800 p-1 text-zinc-400 hover:text-white disabled:opacity-30"
                      title="Move down"
                    >
                      <ArrowDown className="h-3.5 w-3.5" />
                    </button>
                  </div>
                </div>
              ))}
            </div>
            <div className="flex items-center justify-between gap-3">
              <button
                type="button"
                onClick={() => {
                  const ok =
                    parsonsItem.linesToOrder?.every((l, i) => parsonsLines[i] === l) ?? false;
                  setParsonsStatus(ok ? "pass" : "fail");
                  if (ok) setCleanAceCount((c) => c + 1);
                  else setFailCountOnRung((c) => c + 1);
                }}
                className="rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
              >
                Check Order
              </button>
              {parsonsStatus === "pass" && (
                <span className="inline-flex items-center gap-1 text-xs font-semibold text-emerald-300">
                  <CheckCircle2 className="h-4 w-4" />
                  Exact order! {parsonsItem.explanation}
                </span>
              )}
              {parsonsStatus === "fail" && (
                <span className="inline-flex items-center gap-1 text-xs text-amber-300">
                  <XCircle className="h-4 w-4" />
                  Not quite—trace line dependencies top-to-bottom and try again!
                </span>
              )}
            </div>
          </div>
        )}

        {currentRung.id === "fix" && fixItem && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
                  Rung {rungIdx + 1} · Fix the Bug (With 4-Level Hint Ladder)
                </span>
                <h2 className="mt-1 text-sm font-semibold text-zinc-100">
                  <RichText text={fixItem.prompt} />
                </h2>
              </div>
              <button
                type="button"
                disabled={isRunningCode}
                onClick={() => handleRunExecutable(fixItem, fixCode, false)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400 disabled:opacity-50"
              >
                <Play className="h-3.5 w-3.5 fill-current" />
                {isRunningCode ? "Running..." : "Test Fix"}
              </button>
            </div>

            <div className="grid gap-4 lg:grid-cols-3">
              <div className="h-56 overflow-hidden rounded-xl border border-zinc-800 lg:col-span-2">
                <MonacoEditor
                  height="100%"
                  language="python"
                  theme="vs-dark"
                  value={fixCode}
                  onChange={(v) => setFixCode(v ?? "")}
                  options={{ minimap: { enabled: false }, fontSize: 13, tabSize: 4 }}
                />
              </div>

              <div className="space-y-2 rounded-xl border border-zinc-800 bg-zinc-950 p-3.5 text-xs">
                <div className="flex items-center justify-between">
                  <span className="flex items-center gap-1 font-semibold text-amber-300">
                    <Lightbulb className="h-3.5 w-3.5" />
                    4-Level Hint Ladder
                  </span>
                  {fixItem.hintLadder && fixHintsUsed < 4 && (
                    <button
                      type="button"
                      onClick={() => setFixHintsUsed((h) => Math.min(4, h + 1))}
                      className="rounded bg-amber-500/20 px-2 py-0.5 text-[10px] font-medium text-amber-300"
                    >
                      Next Hint ({fixHintsUsed}/4)
                    </button>
                  )}
                </div>
                {fixItem.hintLadder?.slice(0, fixHintsUsed).map((h, i) => (
                  <div key={i} className="rounded-lg border border-zinc-800 bg-zinc-900 p-2 text-[11px] text-zinc-200">
                    <strong className="text-amber-300">{HINT_LEVEL_LABELS[i]}:</strong>{" "}
                    <RichText text={h} className="mt-0.5 inline" />
                  </div>
                ))}
                {fixHintsUsed === 0 && (
                  <p className="text-[11px] text-zinc-500">
                    Try fixing the bug first! Hints unlock step-by-step: Nudge → Concept → Pseudocode → Partial Code.
                  </p>
                )}
              </div>
            </div>

            {fixExecResult && (
              <div
                className={`rounded-xl border p-3 text-xs ${
                  fixExecResult.ok
                    ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
                    : "border-rose-500/40 bg-rose-500/10 text-rose-200"
                }`}
              >
                {fixExecResult.ok
                  ? `Fixed cleanly! ${fixItem.explanation}`
                  : fixExecResult.runtimeError?.plainEnglish ||
                    fixExecResult.syntaxError?.plainEnglish ||
                    `Passed ${fixExecResult.passedCount}/${fixExecResult.totalCount} tests — check the edge case!`}
              </div>
            )}
          </div>
        )}

        {currentRung.id === "build" && (
          <div className="space-y-4">
            <span className="text-xs font-semibold uppercase tracking-wider text-emerald-400">
              Rung {rungIdx + 1} · Build From Scratch in Practice Lab
            </span>
            <p className="text-xs text-zinc-300">
              Put this skill to work in a real multi-test engineering build (with live AST Watchdog & Approach Selector), or proceed straight to Explain-Back & Unaided Check:
            </p>
            <div className="grid gap-3 md:grid-cols-2">
              {linkedChallenges.map((ch) => (
                <button
                  key={ch.id}
                  type="button"
                  onClick={() => onOpenChallengeInPractice(ch)}
                  className="flex items-center justify-between rounded-xl border border-zinc-800 bg-zinc-950 p-4 text-left transition hover:border-emerald-500/50"
                >
                  <div>
                    <div className="text-sm font-semibold text-zinc-100">{ch.title}</div>
                    <div className="mt-1 text-[11px] text-zinc-400">{ch.whyItMatters}</div>
                  </div>
                  <ArrowRight className="h-4 w-4 shrink-0 text-emerald-400" />
                </button>
              ))}
            </div>
          </div>
        )}

        {currentRung.id === "explain_back" && explainItem && (
          <div className="space-y-4">
            <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-emerald-400">
              <Bot className="h-4 w-4" />
              <span>Rung {rungIdx + 1} · Explain It Back in Your Own Words</span>
            </div>
            <h2 className="text-sm font-semibold text-zinc-100">
              <RichText text={explainItem.prompt} />
            </h2>
            <textarea
              rows={3}
              value={explainText}
              onChange={(e) => setExplainText(e.target.value)}
              placeholder="Write 1–2 plain sentences explaining the idea (no need for textbook wording)..."
              className="w-full rounded-xl border border-zinc-700 bg-zinc-950 p-3 text-xs text-zinc-100 placeholder-zinc-500 outline-none focus:border-emerald-500"
            />
            <div className="flex items-center gap-3">
              <button
                type="button"
                disabled={isGradingExplain || !explainText.trim()}
                onClick={handleGradeExplainBack}
                className="rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400 disabled:opacity-50"
              >
                {isGradingExplain ? "Checking Understanding..." : "Check Explanation"}
              </button>
            </div>
            {explainFeedback && (
              <div
                className={`rounded-xl border p-3.5 text-xs ${
                  explainFeedback.passed
                    ? "border-emerald-500/40 bg-emerald-500/10 text-emerald-200"
                    : "border-amber-500/40 bg-amber-500/10 text-amber-200"
                }`}
              >
                {explainFeedback.message}
              </div>
            )}
          </div>
        )}

        {currentRung.id === "check" && checkItem && (
          <div className="space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <span className="inline-flex items-center gap-1.5 rounded-full bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-rose-300">
                  <ShieldCheck className="h-3.5 w-3.5" />
                  Rung {rungIdx + 1} · Unaided Check (No Hints · Moves Your Skill Map!)
                </span>
                <h2 className="mt-2 text-sm font-semibold text-zinc-100">
                  <RichText text={checkItem.prompt} />
                </h2>
              </div>

              <button
                type="button"
                disabled={isRunningCode}
                onClick={() => handleRunExecutable(checkItem, checkCode, true)}
                className="inline-flex items-center gap-1.5 rounded-xl bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400 disabled:opacity-50"
              >
                <Play className="h-3.5 w-3.5 fill-current" />
                {isRunningCode ? "Verifying..." : "Submit Unaided Check"}
              </button>
            </div>

            <div className="h-60 overflow-hidden rounded-xl border border-zinc-800">
              <MonacoEditor
                height="100%"
                language="python"
                theme="vs-dark"
                value={checkCode}
                onChange={(v) => setCheckCode(v ?? "")}
                options={{ minimap: { enabled: false }, fontSize: 13, tabSize: 4 }}
              />
            </div>

            {checkExecResult && !sessionDone && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-3 text-xs text-rose-200">
                {checkExecResult.syntaxError?.plainEnglish ||
                  checkExecResult.runtimeError?.plainEnglish ||
                  `Passed ${checkExecResult.passedCount}/${checkExecResult.totalCount} checks — trace your edge cases carefully (no hints on checks!).`}
              </div>
            )}

            {sessionDone && (
              <div className="rounded-xl border border-emerald-500/40 bg-emerald-500/10 p-4 text-xs">
                <div className="flex items-center gap-2 font-semibold text-emerald-300">
                  <Sparkles className="h-4 w-4" />
                  <span>Skill Check Passed & Skill Map Updated!</span>
                </div>
                <p className="mt-1.5 text-zinc-200">{sessionDone.summaryText}</p>
                <div className="mt-3">
                  <button
                    type="button"
                    onClick={onBackToMap}
                    className="rounded-lg bg-emerald-500 px-3.5 py-1.5 font-semibold text-zinc-950 hover:bg-emerald-400"
                  >
                    Return to Today & Skill Map →
                  </button>
                </div>
              </div>
            )}
          </div>
        )}
      </div>

      {/* Bottom Rung Navigation */}
      <div className="flex items-center justify-between">
        <button
          type="button"
          disabled={rungIdx === 0}
          onClick={() => moveRung(rungIdx - 1)}
          className="inline-flex items-center gap-1 rounded-xl border border-zinc-800 bg-zinc-900 px-4 py-2 text-xs text-zinc-300 hover:bg-zinc-800 disabled:opacity-40"
        >
          <ArrowLeft className="h-3.5 w-3.5" />
          Previous Rung
        </button>

        {rungIdx < rungs.length - 1 ? (
          <button
            type="button"
            onClick={() => moveRung(rungIdx + 1)}
            className="inline-flex items-center gap-1 rounded-xl bg-zinc-100 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-white"
          >
            Next Rung
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        ) : (
          <span className="inline-flex items-center gap-1 text-xs text-zinc-400">
            <HelpCircle className="h-3.5 w-3.5" />
            Pass the Unaided Check above to advance your Skill Map!
          </span>
        )}
      </div>
    </div>
  );
}

"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import dynamic from "next/dynamic";
import {
  AlertTriangle,
  ArrowLeft,
  Bot,
  CheckCircle2,
  Compass,
  Eye,
  Lightbulb,
  Play,
  RotateCcw,
  Send,
  Sparkles,
  Square,
  Terminal,
  XCircle,
} from "lucide-react";
import { pyodideClient } from "@/lib/pyodideClient";
import {
  buildWatchdogSignals,
  extractMistakeTags,
  generateBuiltInMentorReply,
} from "@/lib/watchdog";
import {
  AstWarning,
  ChallengeAttempt,
  ExecutionResult,
  PublicChallenge,
  WatchdogSignal,
} from "@/types/learning";
import { RichText } from "@/components/RichText";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center bg-zinc-950 text-xs text-zinc-500">
      Loading VS Code Editor...
    </div>
  ),
});

interface WorkspaceProps {
  challenge: PublicChallenge;
  attempt?: ChallengeAttempt;
  topMistakeTags?: string[];
  onSaveAttempt: (attempt: ChallengeAttempt) => void;
  onBackToHub: () => void;
  onNextChallenge?: () => void;
}

interface ChatMessage {
  id: string;
  role: "prof" | "user";
  text: string;
  providerLabel?: string;
}

export function Workspace({
  challenge,
  attempt,
  topMistakeTags,
  onSaveAttempt,
  onBackToHub,
  onNextChallenge,
}: WorkspaceProps) {
  const [leftTab, setLeftTab] = useState<"brief" | "approach" | "hints">("brief");
  const [showConceptCard, setShowConceptCard] = useState(true);

  const [code, setCode] = useState(attempt?.lastCode || challenge.starterCode);
  const [selectedApproachId, setSelectedApproachId] = useState<string | undefined>(
    attempt?.selectedApproachId
  );
  const [hintsUsed, setHintsUsed] = useState<number>(attempt?.hintsUsed ?? 0);
  const [revealedSolution, setRevealedSolution] = useState<boolean>(
    attempt?.revealedSolution ?? false
  );
  const [solutionData, setSolutionData] = useState<{
    referenceSolution: string;
    solutionExplanation: string;
  } | null>(null);
  const [solutionError, setSolutionError] = useState<string | null>(null);
  const [loadingSolution, setLoadingSolution] = useState(false);

  const [isRunning, setIsRunning] = useState(false);
  const [result, setResult] = useState<ExecutionResult | null>(null);
  const [liveAstWarnings, setLiveAstWarnings] = useState<AstWarning[]>([]);
  const [consecutiveFailures, setConsecutiveFailures] = useState(0);
  const [editChurnCount, setEditChurnCount] = useState(0);

  const [chatInput, setChatInput] = useState("");
  const [isAskingProf, setIsAskingProf] = useState(false);
  const [chatMessages, setChatMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "prof",
      text: `Hey! For "${challenge.title}", try picking an approach in the Approach tab first, then write your draft. I'll watch your AST & test runs quietly and jump in if you hit a snag—never spoiling the full answer.`,
    },
  ]);

  const startTimeRef = useRef<number>(0);
  const prevLenRef = useRef<number>(code.length);
  const runLatestRef = useRef<() => void>(() => {});

  // Sync state when switching challenge
  useEffect(() => {
    setCode(attempt?.lastCode || challenge.starterCode);
    setSelectedApproachId(attempt?.selectedApproachId);
    setHintsUsed(attempt?.hintsUsed ?? 0);
    setRevealedSolution(attempt?.revealedSolution ?? false);
    setSolutionData(null);
    setResult(null);
    setLiveAstWarnings([]);
    setConsecutiveFailures(0);
    setEditChurnCount(0);
    setLeftTab("brief");
    startTimeRef.current = Date.now();
    prevLenRef.current = (attempt?.lastCode || challenge.starterCode).length;
    setChatMessages([
      {
        id: `welcome-${challenge.id}`,
        role: "prof",
        text: `Ready for "${challenge.title}"! Check the 60s Concept Card if you want a quick syntax refresher, pick your strategy in Approach First, and hit Run & Check whenever you want feedback.`,
      },
    ]);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [challenge.id]);

  // Real-time debounced static AST watchdog (zero LLM cost)
  useEffect(() => {
    if (code.trim() === challenge.starterCode.trim()) {
      setLiveAstWarnings([]);
      return;
    }
    const timer = setTimeout(async () => {
      try {
        const res = await pyodideClient.analyze(
          code,
          challenge.astRules,
          Boolean(challenge.requiresNumpy)
        );
        setLiveAstWarnings(res.warnings || []);
      } catch {
        // Ignore silent analysis errors while typing
      }
    }, 1100);
    return () => clearTimeout(timer);
  }, [code, challenge.astRules, challenge.requiresNumpy, challenge.starterCode]);

  // 3-minute idle stuck trigger (Spec trigger #1)
  useEffect(() => {
    if (result?.ok) return;
    const idleTimer = setTimeout(() => {
      setChatMessages((prev) => {
        if (prev.some((m) => m.id === `idle-${challenge.id}`)) return prev;
        return [
          ...prev,
          {
            id: `idle-${challenge.id}`,
            role: "prof",
            providerLabel: "Watchdog Check-In",
            text: `Been quiet for ~3 minutes on "${challenge.title}"! Need a quick nudge? Try running what you have so far—even broken code gives us useful traceback clues—or ask me what's blocking you.`,
          },
        ];
      });
    }, 180_000);
    return () => clearTimeout(idleTimer);
  }, [code, challenge.id, challenge.title, result?.ok]);

  const persistProgress = (
    overrides: Partial<ChallengeAttempt> & { solvedNow?: boolean; failedNow?: boolean; newTags?: string[] }
  ) => {
    const existing = attempt ?? {
      challengeId: challenge.id,
      solved: false,
      solvedSolo: false,
      hintsUsed,
      revealedSolution,
      selectedApproachId,
      runsCount: 0,
      failedRunsCount: 0,
      mistakeTags: [],
      lastCode: code,
      updatedAt: Date.now(),
    };

    const nextHints = overrides.hintsUsed ?? hintsUsed;
    const nextReveal = overrides.revealedSolution ?? revealedSolution;
    const solved = existing.solved || Boolean(overrides.solvedNow);
    const solvedThisRunSolo = Boolean(overrides.solvedNow) && nextHints === 0 && !nextReveal;
    const elapsedSec = Math.round((Date.now() - startTimeRef.current) / 1000);

    const mergedTags = Array.from(
      new Set([...(existing.mistakeTags || []), ...(overrides.newTags || [])])
    ).slice(0, 10);

    onSaveAttempt({
      ...existing,
      ...overrides,
      hintsUsed: nextHints,
      revealedSolution: nextReveal,
      selectedApproachId: overrides.selectedApproachId ?? selectedApproachId,
      solved,
      solvedSolo: existing.solvedSolo || solvedThisRunSolo,
      runsCount: existing.runsCount + (overrides.solvedNow !== undefined || overrides.failedNow ? 1 : 0),
      failedRunsCount: existing.failedRunsCount + (overrides.failedNow ? 1 : 0),
      mistakeTags: mergedTags,
      lastCode: overrides.lastCode ?? code,
      bestTimeSeconds:
        solvedThisRunSolo || overrides.solvedNow
          ? existing.bestTimeSeconds
            ? Math.min(existing.bestTimeSeconds, elapsedSec)
            : elapsedSec
          : existing.bestTimeSeconds,
      updatedAt: Date.now(),
    });
  };

  const handleCodeChange = (val: string | undefined) => {
    const next = val ?? "";
    const delta = Math.abs(next.length - prevLenRef.current);
    if (next.length < prevLenRef.current && delta > 8) {
      setEditChurnCount((c) => c + 1);
    }
    prevLenRef.current = next.length;
    setCode(next);
  };

  const handleRunCode = async () => {
    setIsRunning(true);
    try {
      let execRes = await pyodideClient.execute(
        code,
        challenge.astRules,
        challenge.tests,
        Boolean(challenge.requiresNumpy)
      );

      // If visible checks pass and hidden verification tests exist, grade on server
      if (execRes.ok && challenge.hiddenTestCount > 0) {
        try {
          const gradeResp = await fetch("/api/grade", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              challengeId: challenge.id,
              code,
              mode: "practice",
            }),
          });
          if (gradeResp.ok) {
            const serverGrade = await gradeResp.json();
            if (serverGrade.runner && serverGrade.runner !== "unavailable") {
              execRes = serverGrade;
            }
          }
        } catch {
          // Keep instant Pyodide result if server grader is unreachable
        }
      }

      setResult(execRes);
      setLiveAstWarnings(execRes.astWarnings);
      const tags = extractMistakeTags(execRes);

      if (execRes.ok) {
        setConsecutiveFailures(0);
        setEditChurnCount(0);
        persistProgress({ solvedNow: true, lastCode: code, newTags: tags });
      } else {
        setConsecutiveFailures((f) => f + 1);
        persistProgress({ failedNow: true, lastCode: code, newTags: tags });
      }
    } catch (err) {
      setConsecutiveFailures((f) => f + 1);
      setChatMessages((prev) => [
        ...prev,
        {
          id: `err-${Date.now()}`,
          role: "prof",
          text: `Sandbox hit an issue: ${err instanceof Error ? err.message : String(err)}. If your loop got stuck, click Stop/Reset Sandbox.`,
        },
      ]);
    } finally {
      setIsRunning(false);
    }
  };

  runLatestRef.current = handleRunCode;

  const handleAskProf = async (e: React.FormEvent) => {
    e.preventDefault();
    const q = chatInput.trim();
    if (!q || isAskingProf) return;

    setChatInput("");
    setChatMessages((prev) => [...prev, { id: `u-${Date.now()}`, role: "user", text: q }]);
    setIsAskingProf(true);

    try {
      const failedTests =
        result?.testResults.filter((t) => !t.passed).map((t) => t.name) ?? [];
      const errSummary = result?.syntaxError
        ? `${result.syntaxError.type} line ${result.syntaxError.line}: ${result.syntaxError.plainEnglish}`
        : result?.runtimeError
          ? `${result.runtimeError.type} line ${result.runtimeError.line}: ${result.runtimeError.plainEnglish}`
          : undefined;

      const resp = await fetch("/api/coach", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          challengeTitle: challenge.title,
          challengePrompt: challenge.prompt,
          userCode: code,
          question: q,
          selectedApproach: challenge.approaches.find((a) => a.id === selectedApproachId)?.title,
          lastError: errSummary,
          astWarnings: liveAstWarnings.map((w) => w.message),
          failedTests,
          topMistakeTags,
          localsSnapshot: result?.runtimeError?.localsSnapshot,
        }),
      });
      const data = await resp.json();

      if (data.reply) {
        setChatMessages((prev) => [
          ...prev,
          { id: `p-${Date.now()}`, role: "prof", text: data.reply, providerLabel: data.provider },
        ]);
      } else {
        const localReply = generateBuiltInMentorReply({
          question: q,
          challenge,
          code,
          lastResult: result,
          hintsUsed,
        });
        setChatMessages((prev) => [
          ...prev,
          {
            id: `p-${Date.now()}`,
            role: "prof",
            text: localReply,
            providerLabel: "AST Watchdog",
          },
        ]);
      }
    } catch {
      const localReply = generateBuiltInMentorReply({
        question: q,
        challenge,
        code,
        lastResult: result,
        hintsUsed,
      });
      setChatMessages((prev) => [
        ...prev,
        { id: `p-${Date.now()}`, role: "prof", text: localReply, providerLabel: "AST Watchdog" },
      ]);
    } finally {
      setIsAskingProf(false);
    }
  };

  const watchdogSignals: WatchdogSignal[] = useMemo(
    () =>
      buildWatchdogSignals({
        challenge,
        code,
        selectedApproachId,
        result: result ?? undefined,
        astWarningsOnly: liveAstWarnings,
        consecutiveFailures,
        editChurnCount,
      }),
    [challenge, code, selectedApproachId, result, liveAstWarnings, consecutiveFailures, editChurnCount]
  );

  const selectedApproach = challenge.approaches.find((a) => a.id === selectedApproachId);

  return (
    <div className="mx-auto flex min-h-[calc(100vh-61px)] max-w-[1600px] flex-col lg:h-[calc(100vh-61px)]">
      {/* Top Sub-bar */}
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-zinc-800 bg-zinc-950 px-4 py-2">
        <div className="flex items-center gap-3">
          <button
            type="button"
            onClick={onBackToHub}
            className="inline-flex items-center gap-1 rounded-lg border border-zinc-800 bg-zinc-900 px-2.5 py-1 text-xs text-zinc-300 hover:bg-zinc-800 hover:text-white"
          >
            <ArrowLeft className="h-3.5 w-3.5" />
            Curriculum
          </button>
          <div>
            <div className="flex items-center gap-2">
              <span className="text-sm font-semibold text-zinc-100">{challenge.title}</span>
              <span className="rounded bg-zinc-800 px-2 py-0.5 text-[10px] font-medium text-zinc-300">
                {challenge.difficulty}
              </span>
              {challenge.requiresNumpy && (
                <span className="rounded bg-violet-500/15 px-2 py-0.5 text-[10px] font-medium text-violet-300">
                  NumPy
                </span>
              )}
              {attempt?.solvedSolo && (
                <span className="rounded bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                  Solo Verified
                </span>
              )}
            </div>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => {
              setCode(challenge.starterCode);
              setResult(null);
            }}
            className="inline-flex items-center gap-1 rounded-lg border border-zinc-800 bg-zinc-900 px-2.5 py-1.5 text-xs text-zinc-300 hover:bg-zinc-800"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            Reset
          </button>

          {isRunning && (
            <button
              type="button"
              onClick={() => {
                pyodideClient.resetWorker();
                setIsRunning(false);
              }}
              className="inline-flex items-center gap-1 rounded-lg border border-rose-500/40 bg-rose-500/15 px-2.5 py-1.5 text-xs font-medium text-rose-200 hover:bg-rose-500/25"
            >
              <Square className="h-3 w-3 fill-current" />
              Stop Sandbox
            </button>
          )}

          <button
            type="button"
            disabled={isRunning}
            onClick={handleRunCode}
            className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-500 px-3.5 py-1.5 text-xs font-semibold text-zinc-950 shadow-sm shadow-emerald-500/20 transition hover:bg-emerald-400 disabled:opacity-60"
          >
            <Play className="h-3.5 w-3.5 fill-current" />
            {isRunning ? "Running Tests..." : "Run & Check"}
          </button>

          {result?.ok && onNextChallenge && (
            <button
              type="button"
              onClick={onNextChallenge}
              className="inline-flex items-center gap-1 rounded-lg border border-emerald-500/40 bg-emerald-500/15 px-3 py-1.5 text-xs font-semibold text-emerald-300 hover:bg-emerald-500/25"
            >
              Next Drill →
            </button>
          )}
        </div>
      </div>

      {/* 3-Column IDE Grid */}
      <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-12">
        {/* LEFT PANE: Prompt / Approach / Hints */}
        <div className="flex min-h-[280px] max-h-[420px] flex-col border-b border-zinc-800 bg-zinc-950 lg:col-span-4 lg:max-h-none lg:min-h-0 lg:border-b-0 lg:border-r">
          <div className="flex border-b border-zinc-800 bg-zinc-900/50 px-2 pt-2">
            {[
              { id: "brief", label: "Brief & Concept" },
              { id: "approach", label: "1. Approach First" },
              { id: "hints", label: `Hints (${hintsUsed}/3)` },
            ].map((t) => (
              <button
                key={t.id}
                type="button"
                onClick={() => setLeftTab(t.id as typeof leftTab)}
                className={`border-b-2 px-3 py-2 text-xs font-medium transition ${
                  leftTab === t.id
                    ? "border-emerald-400 text-emerald-300"
                    : "border-transparent text-zinc-400 hover:text-zinc-200"
                }`}
              >
                {t.label}
              </button>
            ))}
          </div>

          <div className="min-h-0 flex-1 space-y-4 overflow-y-auto p-4 text-xs leading-relaxed text-zinc-300">
            {leftTab === "brief" && (
              <>
                <div className="rounded-xl border border-zinc-800 bg-zinc-900/60 p-4 font-sans text-[13px] leading-6 text-zinc-200">
                  <RichText text={challenge.prompt} />
                </div>

                <div className="rounded-xl border border-amber-500/20 bg-amber-500/5 p-3.5">
                  <div className="text-[11px] font-semibold uppercase tracking-wider text-amber-400">
                    Why Jobs & Interviews Care
                  </div>
                  <RichText text={challenge.whyItMatters} className="mt-1 text-xs text-zinc-300" />
                </div>

                <div className="rounded-xl border border-zinc-800 bg-zinc-900/50">
                  <button
                    type="button"
                    onClick={() => setShowConceptCard((s) => !s)}
                    className="flex w-full items-center justify-between px-3.5 py-2.5 text-left text-xs font-semibold text-emerald-300"
                  >
                    <span className="flex items-center gap-1.5">
                      <Sparkles className="h-3.5 w-3.5" />
                      60-Second Python Concept Card
                    </span>
                    <span className="text-[10px] text-zinc-400">
                      {showConceptCard ? "Hide" : "Show"}
                    </span>
                  </button>
                  {showConceptCard && (
                    <div className="space-y-3 border-t border-zinc-800 p-3.5">
                      <RichText text={challenge.conceptCard.mentalModel} className="text-xs text-zinc-300" />
                      <div>
                        <div className="mb-1 text-[10px] font-semibold uppercase text-zinc-400">
                          {challenge.conceptCard.modernSnippetTitle}
                        </div>
                        <pre className="overflow-x-auto rounded-lg border border-zinc-800 bg-zinc-950 p-3 text-[11px] text-emerald-200">
                          {challenge.conceptCard.modernSnippet}
                        </pre>
                      </div>
                      <ul className="space-y-1 text-[11px] text-zinc-400">
                        {challenge.conceptCard.commonPitfalls.map((p, idx) => (
                          <li key={idx} className="flex items-start gap-1.5">
                            <span className="text-rose-400">•</span>
                            <RichText text={p} className="flex-1" />
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              </>
            )}

            {leftTab === "approach" && (
              <div className="space-y-3">
                <div className="flex items-start gap-2 rounded-xl border border-zinc-800 bg-zinc-900/70 p-3">
                  <Compass className="mt-0.5 h-4 w-4 shrink-0 text-emerald-400" />
                  <div>
                    <h3 className="font-semibold text-zinc-100">
                      Pick your strategy before writing code
                    </h3>
                    <p className="mt-0.5 text-[11px] text-zinc-400">
                      Practicing how to choose the right algorithm/data structure is how you break AI dependency.
                    </p>
                  </div>
                </div>

                {challenge.approaches.map((app) => {
                  const chosen = selectedApproachId === app.id;
                  return (
                    <button
                      key={app.id}
                      type="button"
                      onClick={() => {
                        setSelectedApproachId(app.id);
                        persistProgress({ selectedApproachId: app.id });
                      }}
                      className={`w-full rounded-xl border p-3.5 text-left transition ${
                        chosen
                          ? app.isOptimal
                            ? "border-emerald-500/60 bg-emerald-500/10"
                            : "border-amber-500/60 bg-amber-500/10"
                          : "border-zinc-800 bg-zinc-900/40 hover:border-zinc-700"
                      }`}
                    >
                      <div className="flex items-center justify-between gap-2">
                        <RichText text={app.title} className="font-semibold text-zinc-100" />
                        <span className="shrink-0 rounded bg-zinc-800 px-2 py-0.5 text-[10px] text-zinc-300">
                          {app.complexity}
                        </span>
                      </div>
                      <RichText text={app.summary} className="mt-1 text-[11px] text-zinc-400" />
                      {chosen && (
                        <div
                          className={`mt-2 rounded-lg p-2 text-[11px] font-medium ${
                            app.isOptimal
                              ? "bg-emerald-500/15 text-emerald-200"
                              : "bg-amber-500/15 text-amber-200"
                          }`}
                        >
                          <RichText text={app.feedback} />
                        </div>
                      )}
                    </button>
                  );
                })}
              </div>
            )}

            {leftTab === "hints" && (
              <div className="space-y-3">
                <div className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-3 text-[11px] text-zinc-400">
                  Unlocking hints helps you learn without ChatGPT—just note that{" "}
                  <strong className="text-emerald-300">Solo Verified</strong> requires solving with 0 hints and no solution reveal.
                </div>

                {challenge.hints.map((hintText, idx) => {
                  const unlocked = idx < hintsUsed;
                  return (
                    <div
                      key={idx}
                      className="rounded-xl border border-zinc-800 bg-zinc-900/50 p-3.5"
                    >
                      <div className="flex items-center justify-between">
                        <span className="flex items-center gap-1.5 font-semibold text-zinc-200">
                          <Lightbulb className="h-3.5 w-3.5 text-amber-400" />
                          Hint {idx + 1}
                        </span>
                        {!unlocked && idx === hintsUsed && (
                          <button
                            type="button"
                            onClick={() => {
                              const next = idx + 1;
                              setHintsUsed(next);
                              persistProgress({ hintsUsed: next });
                            }}
                            className="rounded-lg bg-amber-500/20 px-2.5 py-1 text-[11px] font-medium text-amber-300 hover:bg-amber-500/30"
                          >
                            Unlock Hint {idx + 1}
                          </button>
                        )}
                      </div>
                      {unlocked ? (
                        <p className="mt-2 text-xs text-zinc-300">{hintText}</p>
                      ) : (
                        <p className="mt-2 text-[11px] italic text-zinc-500">
                          Locked—try debugging with the Watchdog first!
                        </p>
                      )}
                    </div>
                  );
                })}

                <div className="border-t border-zinc-800 pt-3 space-y-2">
                  {solutionError && (
                    <p className="rounded-lg border border-amber-500/30 bg-amber-500/10 p-2 text-[11px] text-amber-200">
                      {solutionError}
                    </p>
                  )}
                  {!revealedSolution ? (
                    <button
                      type="button"
                      disabled={loadingSolution}
                      onClick={async () => {
                        setLoadingSolution(true);
                        setSolutionError(null);
                        try {
                          const resp = await fetch("/api/challenge/solution", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({ challengeId: challenge.id, mode: "practice" }),
                          });
                          if (resp.status === 401) {
                            setSolutionError("Sign in with Google to unlock reference solutions (logged as assisted in Postgres).");
                            return;
                          }
                          if (resp.ok) {
                            const data = await resp.json();
                            setSolutionData(data);
                            setRevealedSolution(true);
                            persistProgress({ revealedSolution: true });
                          } else {
                            setSolutionError("Could not load reference solution.");
                          }
                        } finally {
                          setLoadingSolution(false);
                        }
                      }}
                      className="inline-flex w-full items-center justify-center gap-1.5 rounded-xl border border-zinc-700 bg-zinc-900 py-2 text-xs font-medium text-zinc-300 hover:border-rose-500/40 hover:text-rose-200 disabled:opacity-50"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      {loadingSolution
                        ? "Fetching Reference Solution..."
                        : "Reveal Reference Solution (Marks Assisted)"}
                    </button>
                  ) : solutionData ? (
                    <div className="space-y-2 rounded-xl border border-zinc-800 bg-zinc-900/70 p-3.5">
                      <div className="flex items-center justify-between">
                        <span className="font-semibold text-zinc-100">Reference Solution</span>
                        <button
                          type="button"
                          onClick={() => setCode(solutionData.referenceSolution)}
                          className="rounded bg-zinc-800 px-2 py-0.5 text-[10px] text-zinc-300 hover:bg-zinc-700"
                        >
                          Load into Editor
                        </button>
                      </div>
                      <pre className="overflow-x-auto rounded-lg border border-zinc-800 bg-zinc-950 p-3 text-[11px] text-emerald-200">
                        {solutionData.referenceSolution}
                      </pre>
                      <p className="text-[11px] text-zinc-400">
                        {solutionData.solutionExplanation}
                      </p>
                    </div>
                  ) : (
                    <button
                      type="button"
                      onClick={async () => {
                        setLoadingSolution(true);
                        try {
                          const resp = await fetch("/api/challenge/solution", {
                            method: "POST",
                            headers: { "Content-Type": "application/json" },
                            body: JSON.stringify({ challengeId: challenge.id, mode: "practice" }),
                          });
                          if (resp.ok) setSolutionData(await resp.json());
                        } finally {
                          setLoadingSolution(false);
                        }
                      }}
                      className="inline-flex w-full items-center justify-center gap-1.5 rounded-xl border border-zinc-700 bg-zinc-900 py-2 text-xs text-zinc-300"
                    >
                      <Eye className="h-3.5 w-3.5" />
                      Load Reference Solution
                    </button>
                  )}
                </div>
              </div>
            )}
          </div>
        </div>

        {/* CENTER PANE: Monaco Editor + Test Runner Output */}
        <div className="flex min-h-[500px] flex-col border-b border-zinc-800 lg:col-span-5 lg:border-b-0 lg:border-r">
          <div className="min-h-[260px] flex-1 bg-zinc-950">
            <MonacoEditor
              height="100%"
              language="python"
              theme="vs-dark"
              value={code}
              onChange={handleCodeChange}
              onMount={(editor, monaco) => {
                editor.addCommand(monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter, () => {
                  runLatestRef.current();
                });
              }}
              options={{
                minimap: { enabled: false },
                fontSize: 13,
                lineNumbers: "on",
                scrollBeyondLastLine: false,
                automaticLayout: true,
                tabSize: 4,
                padding: { top: 12 },
              }}
            />
          </div>

          {/* Execution & Friendly Traceback Console */}
          <div className="flex h-64 flex-col border-t border-zinc-800 bg-zinc-950">
            <div className="flex items-center justify-between border-b border-zinc-800 bg-zinc-900/60 px-3 py-1.5">
              <div className="flex items-center gap-2 text-xs font-medium text-zinc-300">
                <Terminal className="h-3.5 w-3.5 text-emerald-400" />
                <span>Test Suite & Friendly Diagnostics</span>
              </div>
              {result && (
                <span
                  className={`rounded px-2 py-0.5 text-[11px] font-semibold ${
                    result.ok
                      ? "bg-emerald-500/15 text-emerald-300"
                      : "bg-rose-500/15 text-rose-300"
                  }`}
                >
                  {result.passedCount}/{result.totalCount} Passed · {result.durationMs}ms
                </span>
              )}
            </div>

            <div className="flex-1 space-y-2.5 overflow-y-auto p-3 text-xs">
              {!result && (
                <p className="text-zinc-500">
                  Click <strong className="text-zinc-300">Run & Check</strong> to execute your code inside the in-browser Python 3.13 sandbox.
                </p>
              )}

              {result?.syntaxError && (
                <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-3">
                  <div className="font-semibold text-rose-300">
                    {result.syntaxError.type} (Line {result.syntaxError.line ?? "?"})
                  </div>
                  <p className="mt-1 text-zinc-200">{result.syntaxError.plainEnglish}</p>
                  <p className="mt-1 text-[11px] text-rose-200/90">
                    Fix: {result.syntaxError.suggestion}
                  </p>
                </div>
              )}

              {result?.runtimeError && (
                <div className="rounded-lg border border-rose-500/40 bg-rose-500/10 p-3">
                  <div className="font-semibold text-rose-300">
                    {result.runtimeError.type} on Line {result.runtimeError.line ?? "?"}
                  </div>
                  <p className="mt-1 text-zinc-200">{result.runtimeError.plainEnglish}</p>
                  <p className="mt-1 text-[11px] text-rose-200/90">
                    Fix: {result.runtimeError.suggestion}
                  </p>
                  {result.runtimeError.localsSnapshot &&
                    Object.keys(result.runtimeError.localsSnapshot).length > 0 && (
                      <div className="mt-2 rounded bg-zinc-950/80 p-2 font-mono text-[11px] text-zinc-300">
                        Locals:{" "}
                        {Object.entries(result.runtimeError.localsSnapshot)
                          .map(([k, v]) => `${k}=${v}`)
                          .join(" | ")}
                      </div>
                    )}
                </div>
              )}

              {result?.stdout && (
                <div className="rounded-lg border border-zinc-800 bg-zinc-900/70 p-2.5">
                  <div className="text-[10px] font-semibold uppercase text-zinc-400">stdout</div>
                  <pre className="mt-1 whitespace-pre-wrap font-mono text-[11px] text-zinc-200">
                    {result.stdout}
                  </pre>
                </div>
              )}

              {result?.testResults.map((tc) => (
                <div
                  key={tc.id}
                  className={`rounded-lg border p-2.5 ${
                    tc.passed
                      ? "border-emerald-500/25 bg-emerald-500/5"
                      : "border-rose-500/30 bg-rose-500/5"
                  }`}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="flex items-center gap-1.5 font-medium text-zinc-100">
                      {tc.passed ? (
                        <CheckCircle2 className="h-3.5 w-3.5 text-emerald-400" />
                      ) : (
                        <XCircle className="h-3.5 w-3.5 text-rose-400" />
                      )}
                      {tc.name}
                      {tc.isHidden && (
                        <span className="rounded bg-zinc-800 px-1.5 py-0.5 text-[10px] text-zinc-400">
                          Hidden Edge Case
                        </span>
                      )}
                    </span>
                    <span className="text-[10px] text-zinc-500">{tc.durationMs}ms</span>
                  </div>
                  <p className="mt-0.5 text-[11px] text-zinc-400">{tc.description}</p>
                  {!tc.passed && tc.error && (
                    <div className="mt-1.5 space-y-1 text-[11px] text-rose-200">
                      <p>
                        <strong>{tc.error.type}:</strong> {tc.error.plainEnglish}
                      </p>
                      {tc.failureHint && (
                        <p className="text-amber-300">Tip: {tc.failureHint}</p>
                      )}
                    </div>
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* RIGHT PANE: Smart Watchdog + Friendly Prof Socratic Chat */}
        <div className="flex min-h-[320px] flex-col bg-zinc-950 lg:col-span-3 lg:min-h-0">
          <div className="flex items-center justify-between border-b border-zinc-800 bg-zinc-900/50 px-3.5 py-2.5">
            <div className="flex items-center gap-2 text-xs font-semibold text-zinc-100">
              <Bot className="h-4 w-4 text-emerald-400" />
              <span>Watchdog & Friendly Prof</span>
            </div>
            <span className="rounded bg-zinc-800 px-2 py-0.5 text-[10px] text-zinc-400">
              {selectedApproach ? "Strategy Set" : "Live AST"}
            </span>
          </div>

          <div className="min-h-0 flex-1 space-y-3 overflow-y-auto p-3.5">
            {/* Live Watchdog Signals */}
            {watchdogSignals.length > 0 && (
              <div className="space-y-2">
                <div className="text-[10px] font-semibold uppercase tracking-wider text-zinc-500">
                  Live Watchdog Observations
                </div>
                {watchdogSignals.map((sig) => {
                  const styleMap = {
                    praise: "border-emerald-500/40 bg-emerald-500/10 text-emerald-200",
                    nudge: "border-amber-500/40 bg-amber-500/10 text-amber-200",
                    warning: "border-orange-500/40 bg-orange-500/10 text-orange-200",
                    error: "border-rose-500/40 bg-rose-500/10 text-rose-200",
                  };
                  return (
                    <div
                      key={sig.id}
                      className={`rounded-xl border p-3 text-xs ${styleMap[sig.severity]}`}
                    >
                      <div className="flex items-center gap-1.5 font-semibold">
                        {sig.severity === "praise" ? (
                          <CheckCircle2 className="h-3.5 w-3.5 shrink-0" />
                        ) : (
                          <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                        )}
                        <span>{sig.title}</span>
                      </div>
                      <p className="mt-1 text-[11px] leading-relaxed opacity-95">{sig.message}</p>
                    </div>
                  );
                })}
              </div>
            )}

            {/* Chat Thread */}
            <div className="space-y-2.5">
              <div className="text-[10px] font-semibold uppercase tracking-wider text-zinc-500">
                Mentor Thread (Socratic)
              </div>
              {chatMessages.map((m) => (
                <div
                  key={m.id}
                  className={`rounded-xl p-3 text-xs leading-relaxed ${
                    m.role === "user"
                      ? "ml-4 border border-zinc-700 bg-zinc-800/80 text-zinc-100"
                      : "mr-2 border border-zinc-800 bg-zinc-900/90 text-zinc-200"
                  }`}
                >
                  <div className="mb-1 flex items-center justify-between text-[10px] font-semibold text-zinc-400">
                    <span>{m.role === "user" ? "You" : "Friendly Prof"}</span>
                    {m.providerLabel && (
                      <span className="text-emerald-400">{m.providerLabel}</span>
                    )}
                  </div>
                  <p className="whitespace-pre-wrap">{m.text}</p>
                </div>
              ))}
            </div>
          </div>

          <form
            onSubmit={handleAskProf}
            className="border-t border-zinc-800 bg-zinc-900/50 p-3"
          >
            <div className="flex gap-2">
              <input
                type="text"
                value={chatInput}
                onChange={(e) => setChatInput(e.target.value)}
                placeholder="Ask why it broke or check your logic..."
                className="flex-1 rounded-lg border border-zinc-700 bg-zinc-950 px-3 py-2 text-xs text-zinc-100 placeholder-zinc-500 outline-none focus:border-emerald-500"
              />
              <button
                type="submit"
                disabled={isAskingProf || !chatInput.trim()}
                className="inline-flex items-center justify-center rounded-lg bg-emerald-500 px-3 py-2 text-zinc-950 transition hover:bg-emerald-400 disabled:opacity-50"
              >
                <Send className="h-3.5 w-3.5" />
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  );
}

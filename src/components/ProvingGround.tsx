"use client";

import React, { useEffect, useMemo, useRef, useState } from "react";
import dynamic from "next/dynamic";
import {
  AlertOctagon,
  Award,
  CheckCircle2,
  Clock,
  Lock,
  Play,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  XCircle,
} from "lucide-react";
import { pyodideClient } from "@/lib/pyodideClient";
import { extractMistakeTags } from "@/lib/watchdog";
import {
  ChallengeAttempt,
  ExecutionResult,
  ProvingGroundSession,
  PublicChallenge,
} from "@/types/learning";
import { RichText } from "@/components/RichText";

const MonacoEditor = dynamic(() => import("@monaco-editor/react"), {
  ssr: false,
  loading: () => (
    <div className="flex h-full items-center justify-center bg-zinc-950 text-xs text-zinc-500">
      Loading Locked Exam Editor...
    </div>
  ),
});

interface ProvingGroundProps {
  challenges: PublicChallenge[];
  attempts: Record<string, ChallengeAttempt>;
  recommendedIds: string[];
  onCompleteSession: (
    session: ProvingGroundSession,
    soloUpdates: Record<string, { code: string; passed: boolean; mistakeTags: string[]; timeSec: number }>
  ) => void;
  onViewReport: () => void;
  onOpenChallengeInPractice: (ch: PublicChallenge) => void;
}

interface ExamPreset {
  id: string;
  name: string;
  subtitle: string;
  minutes: number;
  challengeIds: string[];
  badge: string;
}

export function ProvingGround({
  challenges,
  attempts,
  recommendedIds,
  onCompleteSession,
  onViewReport,
  onOpenChallengeInPractice,
}: ProvingGroundProps) {
  const challengeMap = useMemo(
    () => new Map(challenges.map((c) => [c.id, c])),
    [challenges]
  );

  const presets: ExamPreset[] = useMemo(() => {
    const adaptive =
      recommendedIds.length >= 3
        ? recommendedIds.slice(0, 3)
        : challenges.slice(0, 3).map((c) => c.id);

    return [
      {
        id: "adaptive",
        name: "Adaptive Weak-Spot Benchmark",
        subtitle:
          "Tailored from your current status—re-tests hint-assisted or next-tier challenges with zero AI.",
        minutes: 35,
        challengeIds: adaptive,
        badge: "Recommended for You",
      },
      {
        id: "python-oop",
        name: "Python & Practical OOP Screen",
        subtitle: "Mutability safety, log aggregation, and building the Car Showroom order engine.",
        minutes: 35,
        challengeIds: ["py-safe-config-merge", "py-log-aggregator", "py-car-showroom-oop"],
        badge: "Core Python",
      },
      {
        id: "aiml-screen",
        name: "AI / ML Engineer Technical Round",
        subtitle: "Vectorized NumPy scaling, Cosine semantic search, and LLM JSON schema guard.",
        minutes: 40,
        challengeIds: ["aiml-numpy-zscore", "aiml-cosine-search", "aiml-llm-json-guard"],
        badge: "AI/ML Role",
      },
      {
        id: "logic-gauntlet",
        name: "Logic & Systems Gauntlet",
        subtitle: "Single-pass hash lookup, sliding window rate limiter, and pipeline DAG order.",
        minutes: 40,
        challengeIds: ["logic-transaction-pair", "aiml-rate-limiter", "logic-dag-execution-order"],
        badge: "Systems + Logic",
      },
    ];
  }, [recommendedIds, challenges]);

  const [activeSession, setActiveSession] = useState<{
    preset: ExamPreset;
    challenges: PublicChallenge[];
    startedAt: number;
    secondsLeft: number;
  } | null>(null);

  const [currentIdx, setCurrentIdx] = useState(0);
  const [codes, setCodes] = useState<Record<string, string>>({});
  const [results, setResults] = useState<Record<string, ExecutionResult>>({});
  const [pasteCounts, setPasteCounts] = useState<Record<string, number>>({});
  const [timeSpent, setTimeSpent] = useState<Record<string, number>>({});
  const [isRunning, setIsRunning] = useState(false);
  const [gradeNotice, setGradeNotice] = useState<string | null>(null);
  const [finishedSummary, setFinishedSummary] = useState<ProvingGroundSession | null>(null);

  const prevCodeLenRef = useRef<Record<string, number>>({});

  // Exam countdown timer
  useEffect(() => {
    if (!activeSession) return;
    const interval = setInterval(() => {
      setActiveSession((prev) => {
        if (!prev) return null;
        if (prev.secondsLeft <= 1) return { ...prev, secondsLeft: 0 };
        return { ...prev, secondsLeft: prev.secondsLeft - 1 };
      });
      const currentCh = activeSession.challenges[currentIdx];
      if (currentCh) {
        setTimeSpent((t) => ({ ...t, [currentCh.id]: (t[currentCh.id] ?? 0) + 1 }));
      }
    }, 1000);
    return () => clearInterval(interval);
  }, [activeSession, currentIdx]);

  const handleStartExam = (preset: ExamPreset, startedAt: number) => {
    const chList = preset.challengeIds
      .map((id) => challengeMap.get(id))
      .filter((c): c is PublicChallenge => Boolean(c));

    const initialCodes: Record<string, string> = {};
    const initialLens: Record<string, number> = {};
    for (const c of chList) {
      initialCodes[c.id] = c.starterCode;
      initialLens[c.id] = c.starterCode.length;
    }

    prevCodeLenRef.current = initialLens;
    setCodes(initialCodes);
    setResults({});
    setPasteCounts({});
    setTimeSpent({});
    setCurrentIdx(0);
    setFinishedSummary(null);
    setActiveSession({
      preset,
      challenges: chList,
      startedAt,
      secondsLeft: preset.minutes * 60,
    });
  };

  const handleExamCodeChange = (chId: string, value: string | undefined) => {
    const next = value ?? "";
    const prevLen = prevCodeLenRef.current[chId] ?? 0;
    if (next.length - prevLen > 90) {
      setPasteCounts((p) => ({ ...p, [chId]: (p[chId] ?? 0) + 1 }));
    }
    prevCodeLenRef.current[chId] = next.length;
    setCodes((prev) => ({ ...prev, [chId]: next }));
  };

  const handleRunExamTest = async () => {
    if (!activeSession) return;
    const ch = activeSession.challenges[currentIdx];
    if (!ch) return;
    const userCode = codes[ch.id] ?? ch.starterCode;
    setIsRunning(true);
    setGradeNotice(null);
    try {
      const resp = await fetch("/api/grade", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          challengeId: ch.id,
          code: userCode,
          mode: "proving_ground",
        }),
      });
      if (resp.ok) {
        const serverRes = await resp.json();
        setResults((prev) => ({ ...prev, [ch.id]: serverRes }));
        return;
      }
      if (resp.status === 401) {
        setGradeNotice("Sign in with Google required for graded Proving Ground runs.");
        return;
      }
      if (resp.status === 503) {
        setGradeNotice(
          "Server grading (/api/grade) returned 503: Judge0 CE VM is scheduled for Phase 6. Running local Pyodide visible check preview."
        );
      }

      const res = await pyodideClient.execute(
        userCode,
        ch.astRules,
        ch.tests,
        Boolean(ch.requiresNumpy)
      );
      setResults((prev) => ({ ...prev, [ch.id]: res }));
    } finally {
      setIsRunning(false);
    }
  };

  const handleFinishExam = () => {
    if (!activeSession) return;
    const soloUpdates: Record<
      string,
      { code: string; passed: boolean; mistakeTags: string[]; timeSec: number }
    > = {};

    const sessionResults = activeSession.challenges.map((ch) => {
      const r = results[ch.id];
      const passed = Boolean(r?.ok);
      const tags = r ? extractMistakeTags(r) : [];
      const tSec = timeSpent[ch.id] ?? 0;
      const pastes = pasteCounts[ch.id] ?? 0;
      if (passed && pastes === 0) {
        soloUpdates[ch.id] = {
          code: codes[ch.id] ?? ch.starterCode,
          passed: true,
          mistakeTags: tags,
          timeSec: tSec,
        };
      }
      return {
        challengeId: ch.id,
        passed,
        passedTests: r?.passedCount ?? 0,
        totalTests: r?.totalCount ?? ch.tests.length,
        timeSpentSeconds: tSec,
        pasteFlags: pastes,
        mistakeTags: tags,
        codeSnapshot: codes[ch.id] ?? ch.starterCode,
      };
    });

    const session: ProvingGroundSession = {
      id: `pg-${Date.now()}`,
      createdAt: activeSession.startedAt,
      completedAt: Date.now(),
      presetName: activeSession.preset.name,
      challengeIds: activeSession.challenges.map((c) => c.id),
      timeLimitMinutes: activeSession.preset.minutes,
      results: sessionResults,
    };

    onCompleteSession(session, soloUpdates);
    setActiveSession(null);
    setFinishedSummary(session);
  };

  const formatTimer = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  // Post-Exam Summary Screen
  if (finishedSummary) {
    const passedCount = finishedSummary.results.filter((r) => r.passed).length;
    const total = finishedSummary.results.length;
    const totalPastes = finishedSummary.results.reduce((a, r) => a + r.pasteFlags, 0);

    return (
      <div className="mx-auto max-w-4xl space-y-6 px-4 py-8">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/70 p-6">
          <div className="flex flex-wrap items-center justify-between gap-4">
            <div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-300">
                <Award className="h-3.5 w-3.5" />
                Proving Ground Complete
              </span>
              <h1 className="mt-2 text-2xl font-bold text-zinc-50">
                {finishedSummary.presetName}
              </h1>
              <p className="mt-1 text-xs text-zinc-400">
                Zero hints, zero AI assistance—this reflects what you can build independently right now.
              </p>
            </div>
            <div className="text-right">
              <div className="text-3xl font-bold text-zinc-50">
                {passedCount}/{total}
              </div>
              <div className="text-xs text-zinc-400">
                {totalPastes === 0 ? "100% Clean Typing" : `${totalPastes} Large Paste Flag(s)`}
              </div>
            </div>
          </div>

          <div className="mt-6 space-y-3">
            {finishedSummary.results.map((r) => {
              const ch = challengeMap.get(r.challengeId);
              if (!ch) return null;
              return (
                <div
                  key={r.challengeId}
                  className={`flex flex-wrap items-center justify-between gap-4 rounded-xl border p-4 ${
                    r.passed
                      ? "border-emerald-500/30 bg-emerald-500/5"
                      : "border-rose-500/30 bg-rose-500/5"
                  }`}
                >
                  <div>
                    <div className="flex items-center gap-2">
                      {r.passed ? (
                        <CheckCircle2 className="h-4 w-4 text-emerald-400" />
                      ) : (
                        <XCircle className="h-4 w-4 text-rose-400" />
                      )}
                      <span className="text-sm font-semibold text-zinc-100">{ch.title}</span>
                      <span className="text-xs text-zinc-400">
                        ({r.passedTests}/{r.totalTests} tests · {Math.round(r.timeSpentSeconds / 60)}m{" "}
                        {r.timeSpentSeconds % 60}s)
                      </span>
                    </div>
                    {r.mistakeTags.length > 0 && (
                      <div className="mt-1.5 flex flex-wrap gap-1.5">
                        {r.mistakeTags.map((tag) => (
                          <span
                            key={tag}
                            className="rounded bg-zinc-800 px-2 py-0.5 text-[10px] text-amber-300"
                          >
                            {tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  {!r.passed && (
                    <button
                      type="button"
                      onClick={() => onOpenChallengeInPractice(ch)}
                      className="rounded-lg border border-zinc-700 bg-zinc-900 px-3 py-1.5 text-xs font-medium text-zinc-200 hover:border-emerald-500/40 hover:text-emerald-300"
                    >
                      Train with Watchdog →
                    </button>
                  )}
                </div>
              );
            })}
          </div>

          <div className="mt-6 flex flex-wrap items-center justify-between gap-3 border-t border-zinc-800 pt-4">
            <button
              type="button"
              onClick={() => setFinishedSummary(null)}
              className="rounded-lg border border-zinc-700 px-4 py-2 text-xs font-medium text-zinc-300 hover:bg-zinc-800"
            >
              Back to Exam Presets
            </button>
            <button
              type="button"
              onClick={onViewReport}
              className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-500 px-4 py-2 text-xs font-semibold text-zinc-950 hover:bg-emerald-400"
            >
              <Sparkles className="h-3.5 w-3.5" />
              View Full Solo Readiness Report
            </button>
          </div>
        </div>
      </div>
    );
  }

  // Active Locked Exam View
  if (activeSession) {
    const ch = activeSession.challenges[currentIdx];
    const currentRes = results[ch.id];
    const pastes = pasteCounts[ch.id] ?? 0;

    return (
      <div className="mx-auto flex min-h-[calc(100vh-61px)] max-w-[1600px] flex-col lg:h-[calc(100vh-61px)]">
        {/* Exam Top Bar */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-rose-500/30 bg-zinc-950 px-4 py-2">
          <div className="flex items-center gap-3">
            <span className="inline-flex items-center gap-1.5 rounded-lg bg-rose-500/15 px-2.5 py-1 text-xs font-semibold text-rose-300">
              <Lock className="h-3.5 w-3.5" />
              Proving Ground · Hints & AI Locked
            </span>
            <div className="flex items-center gap-1">
              {activeSession.challenges.map((item, idx) => {
                const res = results[item.id];
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => setCurrentIdx(idx)}
                    className={`rounded-md px-2.5 py-1 text-xs font-medium transition ${
                      idx === currentIdx
                        ? "bg-zinc-100 text-zinc-950"
                        : res?.ok
                          ? "bg-emerald-500/20 text-emerald-300"
                          : "bg-zinc-900 text-zinc-400 hover:bg-zinc-800"
                    }`}
                  >
                    Q{idx + 1}
                    {res?.ok ? " ✓" : ""}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="flex items-center gap-3">
            {pastes > 0 && (
              <span className="inline-flex items-center gap-1 rounded bg-amber-500/15 px-2 py-1 text-[11px] text-amber-300">
                <AlertOctagon className="h-3.5 w-3.5" />
                {pastes} paste(s) flagged
              </span>
            )}
            <span className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-800 bg-zinc-900 px-3 py-1 font-mono text-xs text-zinc-200">
              <Clock className="h-3.5 w-3.5 text-rose-400" />
              {formatTimer(activeSession.secondsLeft)}
            </span>
            <button
              type="button"
              disabled={isRunning}
              onClick={handleRunExamTest}
              className="inline-flex items-center gap-1.5 rounded-lg bg-emerald-500 px-3.5 py-1.5 text-xs font-semibold text-zinc-950 hover:bg-emerald-400 disabled:opacity-60"
            >
              <Play className="h-3.5 w-3.5 fill-current" />
              {isRunning ? "Running..." : "Run Tests"}
            </button>
            <button
              type="button"
              onClick={handleFinishExam}
              className="rounded-lg border border-rose-500/50 bg-rose-500/20 px-3.5 py-1.5 text-xs font-semibold text-rose-200 hover:bg-rose-500/30"
            >
              Submit Exam
            </button>
          </div>
        </div>

        <div className="grid min-h-0 flex-1 grid-cols-1 lg:grid-cols-12">
          {/* Prompt only (no hints/concept/AI!) */}
          <div className="overflow-y-auto border-b border-zinc-800 bg-zinc-950 p-5 lg:col-span-5 lg:border-b-0 lg:border-r">
            <div className="flex items-center justify-between">
              <span className="rounded bg-zinc-800 px-2 py-0.5 text-[10px] font-medium text-zinc-300">
                {ch.difficulty}
              </span>
              <span className="text-[11px] text-zinc-500">Closed-Book Verification</span>
            </div>
            <h2 className="mt-2 text-lg font-bold text-zinc-100">{ch.title}</h2>
            <div className="mt-4 rounded-xl border border-zinc-800 bg-zinc-900/50 p-4 text-[13px] leading-6 text-zinc-200">
              <RichText text={ch.prompt} />
            </div>
          </div>

          {/* Code + Raw Test Pass/Fail */}
          <div className="flex min-h-[500px] flex-col lg:col-span-7">
            <div className="min-h-[280px] flex-1 bg-zinc-950">
              <MonacoEditor
                height="100%"
                language="python"
                theme="vs-dark"
                value={codes[ch.id] ?? ch.starterCode}
                onChange={(val) => handleExamCodeChange(ch.id, val)}
                options={{
                  minimap: { enabled: false },
                  fontSize: 13,
                  automaticLayout: true,
                  tabSize: 4,
                  padding: { top: 12 },
                }}
              />
            </div>

            <div className="h-56 overflow-y-auto border-t border-zinc-800 bg-zinc-950 p-3.5 text-xs">
              {gradeNotice && (
                <div className="mb-2 rounded border border-amber-500/40 bg-amber-500/10 p-2 text-[11px] text-amber-200">
                  {gradeNotice}
                </div>
              )}
              {!currentRes ? (
                <p className="text-zinc-500">
                  Run tests to verify your solution. Hints and Socratic mentoring are locked in Proving Ground.
                </p>
              ) : (
                <div className="space-y-2">
                  <div className="flex items-center justify-between">
                    <span className="font-semibold text-zinc-200">Verification Output</span>
                    <span
                      className={`rounded px-2 py-0.5 text-[11px] font-semibold ${
                        currentRes.ok
                          ? "bg-emerald-500/15 text-emerald-300"
                          : "bg-rose-500/15 text-rose-300"
                      }`}
                    >
                      {currentRes.passedCount}/{currentRes.totalCount} Passed
                    </span>
                  </div>

                  {currentRes.syntaxError && (
                    <div className="rounded border border-rose-500/40 bg-rose-500/10 p-2.5 text-rose-200">
                      {currentRes.syntaxError.type} on line {currentRes.syntaxError.line}:{" "}
                      {currentRes.syntaxError.rawMessage}
                    </div>
                  )}
                  {currentRes.runtimeError && (
                    <div className="rounded border border-rose-500/40 bg-rose-500/10 p-2.5 text-rose-200">
                      {currentRes.runtimeError.type} on line {currentRes.runtimeError.line}:{" "}
                      {currentRes.runtimeError.rawMessage}
                    </div>
                  )}
                  {currentRes.testResults.map((tc) => (
                    <div
                      key={tc.id}
                      className={`flex items-center justify-between rounded border px-3 py-2 ${
                        tc.passed
                          ? "border-emerald-500/25 bg-emerald-500/5 text-emerald-200"
                          : "border-rose-500/25 bg-rose-500/5 text-rose-200"
                      }`}
                    >
                      <span>{tc.name}</span>
                      <span>{tc.passed ? "PASS" : tc.error?.type || "FAIL"}</span>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Lobby Screen
  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <div className="rounded-2xl border border-rose-500/30 bg-gradient-to-br from-zinc-900 via-zinc-900 to-rose-950/20 p-6">
        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold text-rose-300">
          <ShieldAlert className="h-4 w-4" />
          <span>ZERO-HELP BENCHMARK MODE</span>
        </div>
        <h1 className="mt-2 text-2xl font-bold text-zinc-50 sm:text-3xl">
          The Proving Ground: Can you solve it with zero AI?
        </h1>
        <p className="mt-2 max-w-2xl text-sm text-zinc-300">
          No hints, no concept cards, no Watchdog nudges, and paste-activity detection. Pass problems cleanly here to earn{" "}
          <strong className="text-emerald-300">Solo Verified</strong> status and generate an honest job-readiness report.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-2">
        {presets.map((p) => {
          const chs = p.challengeIds
            .map((id) => challengeMap.get(id))
            .filter((c): c is PublicChallenge => Boolean(c));
          const alreadySolo = chs.filter((c) => attempts[c.id]?.solvedSolo).length;

          return (
            <div
              key={p.id}
              className="flex flex-col justify-between rounded-2xl border border-zinc-800 bg-zinc-900/70 p-5"
            >
              <div>
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-full bg-rose-500/15 px-2.5 py-0.5 text-[11px] font-semibold text-rose-300">
                    {p.badge}
                  </span>
                  <span className="text-xs text-zinc-400">
                    {p.minutes} min · {chs.length} problems
                  </span>
                </div>
                <h2 className="mt-3 text-lg font-semibold text-zinc-100">{p.name}</h2>
                <p className="mt-1 text-xs leading-relaxed text-zinc-400">{p.subtitle}</p>

                <ul className="mt-4 space-y-1.5 border-t border-zinc-800 pt-3 text-xs text-zinc-300">
                  {chs.map((c) => (
                    <li key={c.id} className="flex items-center justify-between">
                      <span>• {c.title}</span>
                      {attempts[c.id]?.solvedSolo ? (
                        <span className="text-[10px] font-semibold text-emerald-400">
                          Solo ✓
                        </span>
                      ) : (
                        <span className="text-[10px] text-zinc-500">{c.difficulty}</span>
                      )}
                    </li>
                  ))}
                </ul>
              </div>

              <div className="mt-5 flex items-center justify-between border-t border-zinc-800 pt-4">
                <span className="flex items-center gap-1.5 text-xs text-zinc-400">
                  <ShieldCheck className="h-3.5 w-3.5 text-emerald-400" />
                  {alreadySolo}/{chs.length} solo verified
                </span>
                <button
                  type="button"
                  onClick={() => handleStartExam(p, Date.now())}
                  className="inline-flex items-center gap-1.5 rounded-xl bg-rose-500 px-4 py-2 text-xs font-semibold text-white transition hover:bg-rose-400"
                >
                  <Lock className="h-3.5 w-3.5" />
                  Start Locked Exam
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

"use client";

import React, { useState } from "react";
import {
  AlertTriangle,
  Award,
  CalendarCheck,
  Check,
  Copy,
  Flame,
  Play,
  ShieldAlert,
  TrendingUp,
} from "lucide-react";
import { TRACKS } from "@/data";
import { ReadinessSummary } from "@/lib/storage";
import { ProvingGroundSession, PublicChallenge, UserProfile } from "@/types/learning";

interface ReadinessReportProps {
  profile: UserProfile;
  report: ReadinessSummary;
  sessions: ProvingGroundSession[];
  onSelectChallenge: (ch: PublicChallenge) => void;
  onStartProvingGround: () => void;
}

export function ReadinessReport({
  profile,
  report,
  sessions,
  onSelectChallenge,
  onStartProvingGround,
}: ReadinessReportProps) {
  const [copied, setCopied] = useState(false);

  const exportMarkdown = () => {
    const lines = [
      `# LogicForge Solo Readiness Report`,
      `- Target Role: ${profile.targetRole}`,
      `- Sprint Plan: ${profile.timelineDays} days (${profile.dailyMinutes}m/day)`,
      `- Solo Confidence Score: ${report.soloConfidenceScore}%`,
      `- Solo Verified: ${report.soloSolvedCount}/${report.totalChallenges}`,
      `- Hint-Assisted Only: ${report.assistedOnlyCount}`,
      `- AI/Hint Dependency Ratio: ${report.aiDependencyPct}%`,
      ``,
      `## Track Mastery`,
      ...TRACKS.map((t) => {
        const s = report.trackScores[t.id];
        return `- ${t.name}: ${s.pct}% (${s.solo}/${s.total} solo verified)`;
      }),
      ``,
      `## Top Mistake Patterns Detected`,
      ...(report.topMistakes.length
        ? report.topMistakes.map((m) => `- ${m.tag} (${m.count}x)`)
        : [`- No recurring error patterns recorded yet.`]),
    ];

    navigator.clipboard.writeText(lines.join("\n"));
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="mx-auto max-w-6xl space-y-6 px-4 py-8">
      <div className="flex flex-wrap items-start justify-between gap-4 rounded-2xl border border-zinc-800 bg-zinc-900/70 p-6">
        <div>
          <span className="inline-flex items-center gap-1.5 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-300">
            <Award className="h-3.5 w-3.5" />
            Verified Solo Diagnostic
          </span>
          <h1 className="mt-2 text-2xl font-bold text-zinc-50">
            Your Real Coding Readiness (Without AI)
          </h1>
          <p className="mt-1 text-xs text-zinc-400">
            Target: {profile.targetRole} · {profile.timelineDays}-day roadmap · Measures independent problem solving vs hint reliance.
          </p>
        </div>

        <button
          type="button"
          onClick={exportMarkdown}
          className="inline-flex items-center gap-1.5 rounded-xl border border-zinc-700 bg-zinc-950 px-3.5 py-2 text-xs font-medium text-zinc-200 hover:border-emerald-500/40"
        >
          {copied ? <Check className="h-3.5 w-3.5 text-emerald-400" /> : <Copy className="h-3.5 w-3.5" />}
          {copied ? "Copied Report!" : "Copy Shareable Report"}
        </button>
      </div>

      {/* Top 4 KPI Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-4">
          <div className="flex items-center justify-between text-xs text-zinc-400">
            <span>Solo Confidence</span>
            <Flame className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-3xl font-bold text-emerald-400">
            {report.soloConfidenceScore}%
          </div>
          <p className="mt-1 text-[11px] text-zinc-500">
            Weighted toward zero-hint solves
          </p>
        </div>

        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-4">
          <div className="flex items-center justify-between text-xs text-zinc-400">
            <span>Hint / Solution Reliance</span>
            <AlertTriangle className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-2 text-3xl font-bold text-amber-300">
            {report.aiDependencyPct}%
          </div>
          <p className="mt-1 text-[11px] text-zinc-500">
            {report.assistedOnlyCount} solved challenge(s) needed help
          </p>
        </div>

        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-4">
          <div className="flex items-center justify-between text-xs text-zinc-400">
            <span>Solo Verified Drills</span>
            <TrendingUp className="h-4 w-4 text-sky-400" />
          </div>
          <div className="mt-2 text-3xl font-bold text-zinc-100">
            {report.soloSolvedCount}/{report.totalChallenges}
          </div>
          <p className="mt-1 text-[11px] text-zinc-500">
            {report.solvedCount} total solved across tracks
          </p>
        </div>

        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-4">
          <div className="flex items-center justify-between text-xs text-zinc-400">
            <span>Proving Ground Exams</span>
            <ShieldAlert className="h-4 w-4 text-rose-400" />
          </div>
          <div className="mt-2 text-3xl font-bold text-zinc-100">
            {report.pgExamsCompleted}
          </div>
          <p className="mt-1 text-[11px] text-zinc-500">
            {report.pgExamsCompleted > 0
              ? `${report.pgAveragePassRate}% avg no-help pass rate`
              : "Take an exam to benchmark solo skills"}
          </p>
        </div>
      </div>

      {/* Track Breakdown & Recurring Mistake Patterns */}
      <div className="grid gap-4 lg:grid-cols-2">
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
          <h2 className="text-sm font-semibold text-zinc-100">Track-by-Track Mastery</h2>
          <div className="mt-4 space-y-4">
            {TRACKS.map((t) => {
              const s = report.trackScores[t.id];
              return (
                <div key={t.id} className="space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-medium text-zinc-200">{t.name}</span>
                    <span className="text-zinc-400">
                      {s.solo} solo · {s.solved - s.solo} assisted / {s.total} total ({s.pct}%)
                    </span>
                  </div>
                  <div className="h-2 overflow-hidden rounded-full bg-zinc-800">
                    <div
                      className="h-full rounded-full bg-gradient-to-r from-emerald-500 to-teal-400"
                      style={{ width: `${s.pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
          <h2 className="text-sm font-semibold text-zinc-100">
            Detected Mistake Patterns (What Trips You Up)
          </h2>
          {report.topMistakes.length === 0 ? (
            <p className="mt-3 text-xs text-zinc-400">
              Complete a few challenges or a Proving Ground check—our AST & traceback analyzer will map your exact recurring traps here.
            </p>
          ) : (
            <div className="mt-4 flex flex-wrap gap-2">
              {report.topMistakes.map((m) => (
                <div
                  key={m.tag}
                  className="flex items-center gap-2 rounded-xl border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs"
                >
                  <span className="font-medium text-amber-200">{m.tag}</span>
                  <span className="rounded bg-amber-500/20 px-1.5 py-0.5 text-[10px] font-bold text-amber-300">
                    {m.count}x
                  </span>
                </div>
              ))}
            </div>
          )}

          {report.assistedOnlyCount > 0 && (
            <div className="mt-4 rounded-xl border border-rose-500/30 bg-rose-500/10 p-3 text-xs text-rose-200">
              <strong>Coach advice:</strong> You have {report.assistedOnlyCount} challenge(s) solved only with hints/solutions. Run the{" "}
              <button
                type="button"
                onClick={onStartProvingGround}
                className="underline hover:text-white"
              >
                Adaptive Weak-Spot Benchmark
              </button>{" "}
              in Proving Ground to verify you can write them cold!
            </div>
          )}
        </div>
      </div>

      {/* Personalized Sprint Plan */}
      <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <CalendarCheck className="h-4 w-4 text-emerald-400" />
            <h2 className="text-sm font-semibold text-zinc-100">
              Your {profile.timelineDays}-Day Custom Sprint ({profile.targetRole})
            </h2>
          </div>
          <span className="text-xs text-zinc-400">~{profile.dailyMinutes} min/day</span>
        </div>

        {report.sprintPlan.length === 0 ? (
          <p className="mt-3 text-xs text-emerald-300">
            Incredible! You verified all 18 v1 challenges solo. Hit the Proving Ground to maintain sharpness.
          </p>
        ) : (
          <div className="mt-4 grid gap-3 md:grid-cols-2">
            {report.sprintPlan.map((phase) => (
              <div
                key={phase.dayLabel}
                className="rounded-xl border border-zinc-800 bg-zinc-950/70 p-4"
              >
                <div className="text-xs font-semibold text-emerald-400">{phase.dayLabel}</div>
                <p className="mt-0.5 text-[11px] text-zinc-400">{phase.focus}</p>
                <div className="mt-3 space-y-1.5">
                  {phase.challenges.map((ch) => (
                    <button
                      key={ch.id}
                      type="button"
                      onClick={() => onSelectChallenge(ch)}
                      className="flex w-full items-center justify-between rounded-lg border border-zinc-800/80 bg-zinc-900/70 px-3 py-2 text-left text-xs text-zinc-200 transition hover:border-emerald-500/40 hover:text-emerald-300"
                    >
                      <span>{ch.title}</span>
                      <Play className="h-3 w-3 shrink-0 text-emerald-400" />
                    </button>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Recent Proving Ground History */}
      {sessions.length > 0 && (
        <div className="rounded-2xl border border-zinc-800 bg-zinc-900/60 p-5">
          <h2 className="text-sm font-semibold text-zinc-100">Recent No-Help Exam Runs</h2>
          <div className="mt-3 space-y-2">
            {sessions.slice(0, 5).map((s) => {
              const passed = s.results.filter((r) => r.passed).length;
              return (
                <div
                  key={s.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-zinc-800 bg-zinc-950/70 px-4 py-2.5 text-xs"
                >
                  <div>
                    <span className="font-semibold text-zinc-200">{s.presetName}</span>
                    <span className="ml-2 text-zinc-500">
                      {new Date(s.createdAt).toLocaleDateString()}
                    </span>
                  </div>
                  <span className="font-semibold text-emerald-400">
                    {passed}/{s.results.length} Passed Solo
                  </span>
                </div>
              );
            })}
          </div>
        </div>
      )}
    </div>
  );
}

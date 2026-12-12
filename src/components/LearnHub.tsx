"use client";

import React, { useMemo, useState } from "react";
import {
  ArrowRight,
  BookOpenCheck,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  Flame,
  Layers,
  Play,
  ShieldAlert,
  Sparkles,
  Target,
} from "lucide-react";
import { MODULES, TRACKS } from "@/data";
import { ReadinessSummary } from "@/lib/storage";
import { ChallengeAttempt, PublicChallenge, TrackId, UserProfile } from "@/types/learning";

interface LearnHubProps {
  challenges: PublicChallenge[];
  profile: UserProfile;
  attempts: Record<string, ChallengeAttempt>;
  report: ReadinessSummary;
  onSelectChallenge: (challenge: PublicChallenge) => void;
  onStartProvingGround: () => void;
  onOpenSettings: () => void;
}

export function LearnHub({
  challenges,
  profile,
  attempts,
  report,
  onSelectChallenge,
  onStartProvingGround,
  onOpenSettings,
}: LearnHubProps) {
  const [activeTrack, setActiveTrack] = useState<TrackId | "all">("all");
  const [expandedCheatsheet, setExpandedCheatsheet] = useState<string | null>("py-foundations");
  const [searchQuery, setSearchQuery] = useState("");

  const filteredModules = useMemo(() => {
    return MODULES.filter((m) => activeTrack === "all" || m.track === activeTrack);
  }, [activeTrack]);

  const nextDrill = report.recommendedNext[0] ?? challenges[0];

  const getChallengesForModule = (moduleId: string) => {
    const q = searchQuery.trim().toLowerCase();
    return challenges.filter((c) => {
      if (c.moduleId !== moduleId) return false;
      if (!q) return true;
      return (
        c.title.toLowerCase().includes(q) ||
        c.tags.some((t) => t.toLowerCase().includes(q)) ||
        c.prompt.toLowerCase().includes(q)
      );
    });
  };

  return (
    <div className="mx-auto max-w-[1440px] space-y-6 px-4 py-6">
      {/* Hero / Readiness Banner */}
      <section className="grid gap-4 lg:grid-cols-3">
        <div className="relative overflow-hidden rounded-2xl border border-zinc-800 bg-gradient-to-br from-zinc-900 via-zinc-900 to-emerald-950/30 p-6 lg:col-span-2">
          <div className="flex flex-wrap items-center gap-2 text-xs">
            <span className="inline-flex items-center gap-1 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 font-medium text-emerald-300">
              <Target className="h-3.5 w-3.5" />
              Goal: {profile.targetRole}
            </span>
            <button
              type="button"
              onClick={onOpenSettings}
              className="inline-flex items-center gap-1 rounded-full border border-zinc-700 bg-zinc-800/80 px-2.5 py-0.5 text-zinc-300 transition hover:border-zinc-600 hover:text-white"
            >
              <Clock className="h-3 w-3" />
              {profile.timelineDays}-Day Sprint · {profile.dailyMinutes}m/day (Edit)
            </button>
          </div>

          <h1 className="mt-3 text-2xl font-bold tracking-tight text-zinc-50 sm:text-3xl">
            Stop prompting for answers.{" "}
            <span className="text-emerald-400">Own your Python & AI/ML logic.</span>
          </h1>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed text-zinc-300">
            Revise classic-to-modern Python, build practical OOP & AI/ML engineering modules inside a live browser sandbox with AST mistake catching, then prove you can solve without AI in the locked Proving Ground.
          </p>

          <div className="mt-5 flex flex-wrap items-center gap-3">
            {nextDrill && (
              <button
                type="button"
                onClick={() => onSelectChallenge(nextDrill)}
                className="inline-flex items-center gap-2 rounded-xl bg-emerald-500 px-4 py-2.5 text-xs font-semibold text-zinc-950 shadow-lg shadow-emerald-500/20 transition hover:bg-emerald-400"
              >
                <Play className="h-3.5 w-3.5 fill-current" />
                Recommended Next: {nextDrill.title}
                <ArrowRight className="h-3.5 w-3.5" />
              </button>
            )}
            <button
              type="button"
              onClick={onStartProvingGround}
              className="inline-flex items-center gap-2 rounded-xl border border-rose-500/40 bg-rose-500/10 px-4 py-2.5 text-xs font-semibold text-rose-200 transition hover:bg-rose-500/20"
            >
              <ShieldAlert className="h-3.5 w-3.5" />
              Test Yourself Solo (No-Help Exam)
            </button>
          </div>
        </div>

        {/* Live Telemetry Snapshot */}
        <div className="flex flex-col justify-between rounded-2xl border border-zinc-800 bg-zinc-900/80 p-5">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
                Solo Readiness Score
              </span>
              <Flame className="h-4 w-4 text-amber-400" />
            </div>
            <div className="mt-2 flex items-baseline gap-2">
              <span className="text-4xl font-bold text-zinc-50">
                {report.soloConfidenceScore}%
              </span>
              <span className="text-xs text-zinc-400">
                ({report.soloSolvedCount} solo · {report.assistedOnlyCount} hint-assisted)
              </span>
            </div>
            <p className="mt-1.5 text-xs text-zinc-400">
              {report.solvedCount === 0
                ? "Start with Track 1's Mutability Guard or Car Showroom OOP—you'll get real-time AST guidance."
                : report.aiDependencyPct > 50
                  ? `${report.aiDependencyPct}% of your solves needed hints/solutions. Re-run those in Proving Ground!`
                  : "Strong independent momentum—keep verifying solo without hints!"}
            </p>
          </div>

          <div className="mt-4 space-y-2 border-t border-zinc-800 pt-3">
            {TRACKS.map((t) => {
              const s = report.trackScores[t.id];
              return (
                <div key={t.id} className="space-y-1">
                  <div className="flex justify-between text-[11px]">
                    <span className="font-medium text-zinc-300">{t.name}</span>
                    <span className="text-zinc-400">
                      {s.solo}/{s.total} solo
                    </span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
                    <div
                      className="h-full rounded-full bg-emerald-500 transition-all"
                      style={{ width: `${s.pct}%` }}
                    />
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Track Filters & Search */}
      <section className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setActiveTrack("all")}
            className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
              activeTrack === "all"
                ? "border-emerald-500/50 bg-emerald-500/15 text-emerald-300"
                : "border-zinc-800 bg-zinc-900 text-zinc-400 hover:text-zinc-200"
            }`}
          >
            All Tracks ({challenges.length})
          </button>
          {TRACKS.map((t) => (
            <button
              key={t.id}
              type="button"
              onClick={() => setActiveTrack(t.id)}
              className={`rounded-lg border px-3 py-1.5 text-xs font-medium transition ${
                activeTrack === t.id
                  ? "border-emerald-500/50 bg-emerald-500/15 text-emerald-300"
                  : "border-zinc-800 bg-zinc-900 text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {t.name}
            </button>
          ))}
        </div>

        <input
          type="text"
          value={searchQuery}
          onChange={(e) => setSearchQuery(e.target.value)}
          placeholder="Search topics (e.g. numpy, oop, rag, cache)..."
          className="w-full rounded-lg border border-zinc-800 bg-zinc-900 px-3 py-1.5 text-xs text-zinc-100 placeholder-zinc-500 outline-none focus:border-emerald-500 sm:w-72"
        />
      </section>

      {/* Modules + Rapid Revision Cards + Challenges */}
      <div className="space-y-6">
        {filteredModules.map((mod) => {
          const challenges = getChallengesForModule(mod.id);
          if (challenges.length === 0) return null;
          const track = TRACKS.find((t) => t.id === mod.track)!;
          const isOpen = expandedCheatsheet === mod.id;

          return (
            <div
              key={mod.id}
              className="overflow-hidden rounded-2xl border border-zinc-800/90 bg-zinc-900/50"
            >
              <div className="flex flex-wrap items-start justify-between gap-4 border-b border-zinc-800/80 bg-zinc-900/80 px-5 py-4">
                <div>
                  <span className="text-[11px] font-semibold uppercase tracking-wider text-emerald-400">
                    {track.badge}
                  </span>
                  <h2 className="mt-0.5 text-lg font-semibold text-zinc-100">{mod.title}</h2>
                  <p className="text-xs text-zinc-400">{mod.subtitle}</p>
                </div>

                <button
                  type="button"
                  onClick={() => setExpandedCheatsheet(isOpen ? null : mod.id)}
                  className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-700 bg-zinc-950/70 px-3 py-1.5 text-xs font-medium text-zinc-200 transition hover:border-emerald-500/40 hover:text-emerald-300"
                >
                  <BookOpenCheck className="h-3.5 w-3.5 text-emerald-400" />
                  <span>Old vs Modern Python Cheatsheet</span>
                  {isOpen ? (
                    <ChevronUp className="h-3.5 w-3.5" />
                  ) : (
                    <ChevronDown className="h-3.5 w-3.5" />
                  )}
                </button>
              </div>

              {isOpen && (
                <div className="grid gap-4 border-b border-zinc-800 bg-zinc-950/60 p-5 md:grid-cols-2">
                  {mod.classicVsModern.map((item) => (
                    <div
                      key={item.topic}
                      className="rounded-xl border border-zinc-800 bg-zinc-900/70 p-4"
                    >
                      <div className="flex items-center justify-between">
                        <h3 className="text-xs font-semibold text-zinc-100">{item.topic}</h3>
                        <span className="rounded bg-emerald-500/10 px-2 py-0.5 text-[10px] font-medium text-emerald-300">
                          Quick Revision
                        </span>
                      </div>
                      <div className="mt-3 grid gap-2 sm:grid-cols-2">
                        <div>
                          <div className="mb-1 text-[10px] font-semibold uppercase text-rose-400">
                            Old / Fragile Way
                          </div>
                          <pre className="overflow-x-auto rounded-lg border border-zinc-800 bg-zinc-950 p-2.5 text-[11px] leading-relaxed text-zinc-400">
                            {item.oldWay}
                          </pre>
                        </div>
                        <div>
                          <div className="mb-1 text-[10px] font-semibold uppercase text-emerald-400">
                            Modern Job-Ready Way
                          </div>
                          <pre className="overflow-x-auto rounded-lg border border-emerald-500/20 bg-zinc-950 p-2.5 text-[11px] leading-relaxed text-emerald-200">
                            {item.modernWay}
                          </pre>
                        </div>
                      </div>
                      <p className="mt-2.5 text-[11px] text-zinc-400">
                        <strong className="text-zinc-200">Why it matters:</strong> {item.whyModernWins}
                      </p>
                    </div>
                  ))}
                </div>
              )}

              <div className="grid gap-3 p-5 md:grid-cols-2 xl:grid-cols-3">
                {challenges.map((ch) => {
                  const att = attempts[ch.id];
                  const isSolo = att?.solved && att.solvedSolo;
                  const isAssisted = att?.solved && !att.solvedSolo;
                  return (
                    <button
                      key={ch.id}
                      type="button"
                      onClick={() => onSelectChallenge(ch)}
                      className="group flex flex-col justify-between rounded-xl border border-zinc-800 bg-zinc-950/70 p-4 text-left transition hover:border-emerald-500/40 hover:bg-zinc-900"
                    >
                      <div>
                        <div className="flex items-start justify-between gap-2">
                          <span className="inline-flex items-center gap-1 rounded bg-zinc-800 px-2 py-0.5 text-[10px] font-medium text-zinc-300">
                            #{ch.order} · {ch.difficulty}
                          </span>

                          {isSolo ? (
                            <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2 py-0.5 text-[10px] font-semibold text-emerald-300">
                              <CheckCircle2 className="h-3 w-3" />
                              Solved Solo
                            </span>
                          ) : isAssisted ? (
                            <span className="inline-flex items-center gap-1 rounded-full bg-amber-500/15 px-2 py-0.5 text-[10px] font-semibold text-amber-300">
                              <Sparkles className="h-3 w-3" />
                              Used Hints
                            </span>
                          ) : (
                            <span className="text-[11px] text-zinc-500">
                              ~{ch.estimatedMinutes}m
                            </span>
                          )}
                        </div>

                        <h3 className="mt-2.5 text-sm font-semibold text-zinc-100 group-hover:text-emerald-300">
                          {ch.title}
                        </h3>
                        <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-zinc-400">
                          {ch.whyItMatters}
                        </p>
                      </div>

                      <div className="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-zinc-800/80 pt-3">
                        <div className="flex flex-wrap gap-1">
                          {ch.requiresNumpy && (
                            <span className="rounded bg-violet-500/15 px-1.5 py-0.5 text-[10px] font-medium text-violet-300">
                              NumPy
                            </span>
                          )}
                          {ch.tags.slice(0, 2).map((tag) => (
                            <span
                              key={tag}
                              className="rounded bg-zinc-900 px-1.5 py-0.5 text-[10px] text-zinc-400"
                            >
                              {tag}
                            </span>
                          ))}
                        </div>
                        <span className="inline-flex items-center gap-1 text-[11px] font-medium text-emerald-400 opacity-80 group-hover:opacity-100">
                          <Layers className="h-3 w-3" />
                          Open Lab
                        </span>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

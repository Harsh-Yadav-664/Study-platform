"use client";

import React, { useMemo, useState } from "react";
import {
  ArrowRight,
  CalendarClock,
  CheckCircle2,
  Compass,
  GitBranch,
  Layers,
  Play,
  RefreshCw,
  Sparkles,
} from "lucide-react";
import { SKILL_NODES } from "@/data";
import { StoredPlacementDiagnosis } from "@/lib/report";
import { buildTodayPlan, getOrderedSkillsForPath, PATH_META } from "@/server/learner/skillGraph";
import {
  BktState,
  PathId,
  PublicChallenge,
  SerializedFsrsCard,
  SkillNode,
} from "@/types/learning";

interface SkillMapViewProps {
  selectedPath: PathId;
  onChangePath: (pathId: PathId) => void;
  challenges: PublicChallenge[];
  masteryBySkill: Record<string, BktState>;
  reviewCards: Record<string, SerializedFsrsCard>;
  placementDiag: StoredPlacementDiagnosis | null;
  onStartPlacement: () => void;
  onOpenSkillLadder: (skill: SkillNode) => void;
  onOpenChallenge: (challenge: PublicChallenge) => void;
}

export function SkillMapView({
  selectedPath,
  onChangePath,
  challenges,
  masteryBySkill,
  reviewCards,
  placementDiag,
  onStartPlacement,
  onOpenSkillLadder,
  onOpenChallenge,
}: SkillMapViewProps) {
  const [mountNow] = useState<number>(() => Date.now());

  const orderedSkills = useMemo(
    () => getOrderedSkillsForPath(selectedPath, SKILL_NODES, masteryBySkill),
    [selectedPath, masteryBySkill]
  );

  const todayPlan = useMemo(
    () =>
      buildTodayPlan({
        pathId: selectedPath,
        allSkills: SKILL_NODES,
        challenges,
        masteryBySkill,
        reviewCards,
      }),
    [selectedPath, challenges, masteryBySkill, reviewCards]
  );

  const pulledPrereqs = orderedSkills.filter((s) => s.path !== selectedPath);
  const totalMinutes = todayPlan.reduce((sum, item) => sum + item.estimatedMinutes, 0);

  const knownCount = orderedSkills.filter((s) => masteryBySkill[s.id]?.status === "known").length;
  const shakyCount = orderedSkills.filter((s) => masteryBySkill[s.id]?.status === "shaky").length;

  return (
    <div className="mx-auto max-w-[1440px] space-y-6 px-4 py-6">
      {/* Placement & Today Row */}
      <div className="grid gap-4 lg:grid-cols-12">
        {/* Today: Max 3 Things */}
        <section className="rounded-2xl border border-zinc-800 bg-gradient-to-br from-zinc-900 via-zinc-900 to-emerald-950/25 p-5 lg:col-span-8">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="flex items-center gap-2">
              <span className="inline-flex items-center gap-1 rounded-full bg-emerald-500/15 px-2.5 py-0.5 text-xs font-semibold text-emerald-300">
                <Sparkles className="h-3.5 w-3.5" />
                Today: {todayPlan.length} thing{todayPlan.length === 1 ? "" : "s"} · ~{totalMinutes} min
              </span>
              {pulledPrereqs.length > 0 && (
                <span className="rounded-full border border-violet-500/30 bg-violet-500/10 px-2.5 py-0.5 text-[11px] text-violet-300">
                  +{pulledPrereqs.length} Python prerequisite(s) auto-included
                </span>
              )}
            </div>

            <button
              type="button"
              onClick={onStartPlacement}
              className="inline-flex items-center gap-1.5 rounded-lg border border-zinc-700 bg-zinc-950/80 px-3 py-1.5 text-xs font-medium text-zinc-200 transition hover:border-emerald-500/50 hover:text-emerald-300"
            >
              <Compass className="h-3.5 w-3.5 text-emerald-400" />
              {placementDiag ? "Retake Placement Check" : "Take 10-min Placement Check"}
            </button>
          </div>

          {placementDiag && (
            <div className="mt-3 rounded-xl border border-emerald-500/20 bg-zinc-950/70 px-4 py-3 text-xs">
              <div className="font-semibold text-emerald-300">{placementDiag.summaryLines[0]}</div>
              <div className="mt-0.5 text-zinc-400">{placementDiag.summaryLines[1]}</div>
            </div>
          )}

          <div className="mt-4 grid gap-3 md:grid-cols-3">
            {todayPlan.map((task) => {
              const skill = SKILL_NODES.find((s) => s.id === task.skillId);
              const linkedChallenge = task.challengeId
                ? challenges.find((c) => c.id === task.challengeId)
                : undefined;
              const badgeColor =
                task.kind === "review"
                  ? "bg-amber-500/15 text-amber-300"
                  : task.kind === "lesson"
                    ? "bg-emerald-500/15 text-emerald-300"
                    : "bg-sky-500/15 text-sky-300";

              return (
                <button
                  key={task.id}
                  type="button"
                  onClick={() => {
                    if (task.kind === "mixed_practice" && linkedChallenge) {
                      onOpenChallenge(linkedChallenge);
                    } else if (skill) {
                      onOpenSkillLadder(skill);
                    }
                  }}
                  className="group flex flex-col justify-between rounded-xl border border-zinc-800 bg-zinc-950/75 p-4 text-left transition hover:border-emerald-500/40 hover:bg-zinc-900"
                >
                  <div>
                    <div className="flex items-center justify-between gap-2">
                      <span className={`rounded px-2 py-0.5 text-[10px] font-semibold uppercase ${badgeColor}`}>
                        {task.kind === "review"
                          ? "Spaced Review"
                          : task.kind === "lesson"
                            ? "Next Skill"
                            : "Mixed Recall"}
                      </span>
                      <span className="text-[11px] text-zinc-500">~{task.estimatedMinutes}m</span>
                    </div>
                    <h3 className="mt-2.5 text-sm font-semibold text-zinc-100 group-hover:text-emerald-300">
                      {task.title}
                    </h3>
                    <p className="mt-1 text-[11px] leading-relaxed text-zinc-400">
                      {task.subtitle}
                    </p>
                  </div>

                  <div className="mt-3 flex items-center gap-1 text-xs font-medium text-emerald-400">
                    <Play className="h-3 w-3 fill-current" />
                    <span>Start now</span>
                    <ArrowRight className="h-3 w-3" />
                  </div>
                </button>
              );
            })}
          </div>
        </section>

        {/* Path Selector + Map Summary */}
        <section className="flex flex-col justify-between rounded-2xl border border-zinc-800 bg-zinc-900/70 p-5 lg:col-span-4">
          <div>
            <div className="flex items-center justify-between">
              <span className="text-xs font-semibold uppercase tracking-wider text-zinc-400">
                Active Learning Path
              </span>
              <span className="text-xs text-zinc-400">
                {knownCount}/{orderedSkills.length} Known
              </span>
            </div>

            <div className="mt-3 space-y-2">
              {PATH_META.map((p) => (
                <button
                  key={p.id}
                  type="button"
                  onClick={() => onChangePath(p.id)}
                  className={`flex w-full items-center justify-between rounded-xl border px-3 py-2 text-left text-xs transition ${
                    selectedPath === p.id
                      ? "border-emerald-500/50 bg-emerald-500/10 text-emerald-200"
                      : "border-zinc-800 bg-zinc-950/60 text-zinc-300 hover:border-zinc-700"
                  }`}
                >
                  <span className="font-medium">{p.title}</span>
                  <span className="text-[10px] text-zinc-400">{p.badge}</span>
                </button>
              ))}
            </div>
          </div>

          <div className="mt-4 flex items-center justify-between border-t border-zinc-800 pt-3 text-xs text-zinc-400">
            <span>Map Status:</span>
            <div className="flex items-center gap-2">
              <span className="text-emerald-400">{knownCount} Known</span>
              <span>·</span>
              <span className="text-amber-300">{shakyCount} Shaky</span>
              <span>·</span>
              <span>{orderedSkills.length - knownCount - shakyCount} New</span>
            </div>
          </div>
        </section>
      </div>

      {/* Visual Skill Map */}
      <section className="rounded-2xl border border-zinc-800 bg-zinc-900/50 p-5">
        <div className="flex flex-wrap items-center justify-between gap-2 border-b border-zinc-800 pb-4">
          <div>
            <h2 className="flex items-center gap-2 text-base font-semibold text-zinc-100">
              <GitBranch className="h-4 w-4 text-emerald-400" />
              Your Live Skill Map ({PATH_META.find((p) => p.id === selectedPath)?.title})
            </h2>
            <p className="mt-0.5 text-xs text-zinc-400">
              Mastery updates via Bayesian Knowledge Tracing only on unaided checks (skips & hints never inflate scores).
            </p>
          </div>
        </div>

        <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {orderedSkills.map((sk, idx) => {
            const m = masteryBySkill[sk.id];
            const pPct = Math.round((m?.pKnown ?? 0.25) * 100);
            const status = m?.status ?? "not_learned";
            const reviewCard = reviewCards[sk.id];
            const isDue =
              reviewCard && new Date(reviewCard.due).getTime() <= mountNow;

            const cardBorder =
              status === "known"
                ? "border-emerald-500/40 bg-emerald-500/5"
                : status === "shaky"
                  ? "border-amber-500/40 bg-amber-500/5"
                  : "border-zinc-800 bg-zinc-950/70";

            const statusBadge =
              status === "known"
                ? "bg-emerald-500/20 text-emerald-300"
                : status === "shaky"
                  ? "bg-amber-500/20 text-amber-300"
                  : "bg-zinc-800 text-zinc-400";

            return (
              <button
                key={sk.id}
                type="button"
                onClick={() => onOpenSkillLadder(sk)}
                className={`group flex flex-col justify-between rounded-xl border p-4 text-left transition hover:border-emerald-400/60 ${cardBorder}`}
              >
                <div>
                  <div className="flex items-center justify-between gap-2">
                    <span className="text-[10px] font-semibold uppercase text-zinc-500">
                      Step {idx + 1}
                      {sk.path !== selectedPath ? " · Prereq" : ""}
                    </span>
                    <span className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${statusBadge}`}>
                      {status === "known"
                        ? "Known"
                        : status === "shaky"
                          ? "Shaky"
                          : "Not Learned"}
                    </span>
                  </div>

                  <h3 className="mt-2 text-sm font-semibold text-zinc-100 group-hover:text-emerald-300">
                    {sk.title}
                  </h3>
                  <p className="mt-1 line-clamp-2 text-[11px] text-zinc-400">
                    {sk.whyItMatters}
                  </p>
                </div>

                <div className="mt-3 space-y-2 border-t border-zinc-800/80 pt-3">
                  <div className="flex items-center justify-between text-[10px] text-zinc-400">
                    <span>BKT Confidence</span>
                    <span className="font-semibold text-zinc-200">{pPct}%</span>
                  </div>
                  <div className="h-1.5 overflow-hidden rounded-full bg-zinc-800">
                    <div
                      className={`h-full rounded-full ${
                        status === "known"
                          ? "bg-emerald-400"
                          : status === "shaky"
                            ? "bg-amber-400"
                            : "bg-zinc-600"
                      }`}
                      style={{ width: `${pPct}%` }}
                    />
                  </div>
                  <div className="flex items-center justify-between text-[10px] text-zinc-400">
                    <span className="inline-flex items-center gap-1">
                      <Layers className="h-3 w-3" />
                      9-Rung Ladder
                    </span>
                    {isDue ? (
                      <span className="inline-flex items-center gap-1 font-semibold text-amber-300">
                        <RefreshCw className="h-3 w-3" />
                        Review Due
                      </span>
                    ) : reviewCard ? (
                      <span className="inline-flex items-center gap-1 text-emerald-400">
                        <CalendarClock className="h-3 w-3" />
                        Next {new Date(reviewCard.due).toLocaleDateString()}
                      </span>
                    ) : (
                      <span className="inline-flex items-center gap-1 text-zinc-500">
                        <CheckCircle2 className="h-3 w-3" />
                        {sk.interviewFacts.length} interview facts
                      </span>
                    )}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </section>
    </div>
  );
}

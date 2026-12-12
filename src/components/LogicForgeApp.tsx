"use client";

import React, { useEffect, useMemo, useState } from "react";
import { SKILL_NODES } from "@/data";
import { createInitialBktState, updateBktState } from "@/server/learner/bkt";
import { pyodideClient, RuntimeStatus } from "@/lib/pyodideClient";
import { gradeFromOutcome, scheduleReviewCard } from "@/server/learner/reviews";
import {
  computeReadinessReport,
  DEFAULT_PROFILE,
  StoredPlacementDiagnosis,
} from "@/lib/report";
import {
  BktState,
  ChallengeAttempt,
  PathId,
  ProvingGroundSession,
  PublicChallenge,
  SerializedFsrsCard,
  SkillNode,
  UserProfile,
} from "@/types/learning";
import type { HydratedLearnerState } from "@/server/db/queries";
import { AppView, Navbar, SessionUser } from "@/components/Navbar";
import { LearnHub } from "@/components/LearnHub";
import { Workspace } from "@/components/Workspace";
import { ProvingGround } from "@/components/ProvingGround";
import { ReadinessReport } from "@/components/ReadinessReport";
import { SettingsModal } from "@/components/SettingsModal";
import { SkillMapView } from "@/components/SkillMapView";
import { PlacementCheck } from "@/components/PlacementCheck";
import { SkillLadder } from "@/components/SkillLadder";
import { authClient } from "@/lib/auth-client";

interface LogicForgeAppProps {
  initialChallenges: PublicChallenge[];
  initialUser: SessionUser | null;
  initialState: HydratedLearnerState | null;
  authConfigured: boolean;
}

async function persistToPostgres(payload: Record<string, unknown>): Promise<void> {
  try {
    await fetch("/api/learner/state", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
  } catch {
    // Ignore transient network errors in UI; authoritative state reloads from Postgres
  }
}

export function LogicForgeApp({
  initialChallenges,
  initialUser,
  initialState,
  authConfigured,
}: LogicForgeAppProps) {
  const [activeView, setActiveView] = useState<AppView>("today");
  const [selectedChallenge, setSelectedChallenge] = useState<PublicChallenge>(
    initialChallenges[0]
  );
  const [selectedSkill, setSelectedSkill] = useState<SkillNode | null>(null);
  const [selectedPath, setSelectedPath] = useState<PathId>(
    initialState?.selectedPath ?? "ml-python"
  );
  const [masteryBySkill, setMasteryBySkill] = useState<Record<string, BktState>>(
    initialState?.masteryBySkill ?? {}
  );
  const [reviewCards, setReviewCards] = useState<Record<string, SerializedFsrsCard>>(
    initialState?.reviewCards ?? {}
  );
  const [placementDiag, setPlacementDiag] = useState<StoredPlacementDiagnosis | null>(null);

  const [profile, setProfile] = useState<UserProfile>(
    initialState?.profile ?? DEFAULT_PROFILE
  );
  const [attempts, setAttempts] = useState<Record<string, ChallengeAttempt>>(
    initialState?.attempts ?? {}
  );
  const [sessions, setSessions] = useState<ProvingGroundSession[]>([]);
  const [runtimeStatus, setRuntimeStatus] = useState<RuntimeStatus>("idle");
  const [settingsOpen, setSettingsOpen] = useState(false);

  useEffect(() => {
    const unsub = pyodideClient.subscribeStatus((status) => {
      setRuntimeStatus(status);
    });
    return unsub;
  }, []);

  const report = useMemo(
    () => computeReadinessReport(initialChallenges, attempts, sessions, profile),
    [initialChallenges, attempts, sessions, profile]
  );

  const topMistakeTags = useMemo(
    () => report.topMistakes.slice(0, 3).map((m) => m.tag),
    [report.topMistakes]
  );

  const handleRecordSkillCheck = (params: {
    skillId: string;
    passed: boolean;
    hintsUsed: number;
    timeSeconds: number;
    errorKind?: "syntax" | "logic" | "none";
  }): BktState => {
    const prevState =
      masteryBySkill[params.skillId] ?? createInitialBktState(params.skillId);
    const updatedBkt = updateBktState(prevState, {
      correct: params.passed,
      hintsUsed: params.hintsUsed,
      mode: "check",
      errorKind: params.errorKind,
    });

    const nextMastery = { ...masteryBySkill, [params.skillId]: updatedBkt };
    setMasteryBySkill(nextMastery);

    const grade = gradeFromOutcome({
      passed: params.passed,
      hintsUsed: params.hintsUsed,
      timeSeconds: params.timeSeconds,
    });
    const nextCard = scheduleReviewCard(
      reviewCards[params.skillId],
      params.skillId,
      grade
    );
    const nextReviews = { ...reviewCards, [params.skillId]: nextCard };
    setReviewCards(nextReviews);

    if (initialUser) {
      void persistToPostgres({ kind: "mastery", state: updatedBkt });
      void persistToPostgres({ kind: "review", card: nextCard });
    }

    return updatedBkt;
  };

  const handleSaveAttempt = (nextAttempt: ChallengeAttempt) => {
    setAttempts((prev) => ({ ...prev, [nextAttempt.challengeId]: nextAttempt }));

    if (initialUser) {
      void persistToPostgres({
        kind: "attempt",
        itemId: nextAttempt.challengeId,
        mode: "practice",
        code: nextAttempt.lastCode,
        passed: nextAttempt.solved,
        timeMs: (nextAttempt.bestTimeSeconds ?? 0) * 1000,
        hintsUsed: nextAttempt.hintsUsed,
        solutionSeen: nextAttempt.revealedSolution,
        errorTags: nextAttempt.mistakeTags,
      });
    }

    if (nextAttempt.solved) {
      const linkedSkills = SKILL_NODES.filter((s) =>
        s.linkedChallengeIds.includes(nextAttempt.challengeId)
      );
      for (const sk of linkedSkills) {
        const prevBkt = masteryBySkill[sk.id] ?? createInitialBktState(sk.id);
        const updatedBkt = updateBktState(prevBkt, {
          correct: true,
          hintsUsed: nextAttempt.hintsUsed,
          solutionSeen: nextAttempt.revealedSolution,
          mode: "practice",
        });
        setMasteryBySkill((prev) => ({ ...prev, [sk.id]: updatedBkt }));
        if (initialUser) {
          void persistToPostgres({ kind: "mastery", state: updatedBkt });
        }
      }
    }
  };

  const handleCompleteProvingGround = (
    session: ProvingGroundSession,
    soloUpdates: Record<
      string,
      { code: string; passed: boolean; mistakeTags: string[]; timeSec: number }
    >
  ) => {
    setSessions((prev) => [session, ...prev]);

    if (Object.keys(soloUpdates).length > 0) {
      setAttempts((prev) => {
        const updated = { ...prev };
        for (const [chId, info] of Object.entries(soloUpdates)) {
          const existing = updated[chId] ?? {
            challengeId: chId,
            solved: false,
            solvedSolo: false,
            hintsUsed: 0,
            revealedSolution: false,
            runsCount: 0,
            failedRunsCount: 0,
            mistakeTags: [],
            lastCode: info.code,
            updatedAt: Date.now(),
          };
          updated[chId] = {
            ...existing,
            solved: true,
            solvedSolo: true,
            lastCode: info.code,
            mistakeTags: Array.from(new Set([...existing.mistakeTags, ...info.mistakeTags])),
            bestTimeSeconds: existing.bestTimeSeconds
              ? Math.min(existing.bestTimeSeconds, info.timeSec)
              : info.timeSec,
            updatedAt: Date.now(),
          };
        }
        return updated;
      });

      for (const [chId, info] of Object.entries(soloUpdates)) {
        if (initialUser) {
          void persistToPostgres({
            kind: "attempt",
            itemId: chId,
            mode: "proving_ground",
            code: info.code,
            passed: info.passed,
            timeMs: info.timeSec * 1000,
            hintsUsed: 0,
            solutionSeen: false,
            errorTags: info.mistakeTags,
          });
        }
        for (const sk of SKILL_NODES.filter((s) => s.linkedChallengeIds.includes(chId))) {
          handleRecordSkillCheck({
            skillId: sk.id,
            passed: info.passed,
            hintsUsed: 0,
            timeSeconds: info.timeSec,
          });
        }
      }
    }
  };

  const handleSelectChallenge = (ch: PublicChallenge) => {
    setSelectedSkill(null);
    setSelectedChallenge(ch);
    setActiveView("practice");
  };

  const handleOpenSkillFromMap = (skill: SkillNode) => {
    setSelectedSkill(skill);
  };

  const nextChallenge = useMemo(() => {
    const idx = initialChallenges.findIndex((c) => c.id === selectedChallenge.id);
    if (idx >= 0 && idx + 1 < initialChallenges.length) {
      return initialChallenges[idx + 1];
    }
    return undefined;
  }, [initialChallenges, selectedChallenge.id]);

  return (
    <div className="min-h-screen bg-zinc-950 text-zinc-100">
      <Navbar
        activeView={activeView}
        onChangeView={(view) => {
          setSelectedSkill(null);
          setActiveView(view);
        }}
        soloConfidenceScore={report.soloConfidenceScore}
        solvedSoloCount={report.soloSolvedCount}
        totalChallenges={report.totalChallenges}
        runtimeStatus={runtimeStatus}
        user={initialUser}
        authConfigured={authConfigured}
        onOpenSettings={() => setSettingsOpen(true)}
      />

      {!initialUser && (
        <div className="border-b border-amber-500/20 bg-amber-500/5 px-4 py-2 text-center text-xs text-amber-200">
          {authConfigured ? (
            <>
              Signed out —{" "}
              <button
                type="button"
                onClick={() =>
                  authClient.signIn.social({ provider: "google", callbackURL: "/" })
                }
                className="font-semibold underline hover:text-white"
              >
                Sign in with Google
              </button>{" "}
              to persist attempts, mastery, and spaced reviews in Postgres.
            </>
          ) : (
            <span>
              Phase 1 Setup: configure <code>DATABASE_URL</code>, <code>BETTER_AUTH_SECRET</code>,{" "}
              <code>GOOGLE_CLIENT_ID</code>, and <code>GOOGLE_CLIENT_SECRET</code> in{" "}
              <code>.env.local</code> to enable Google Sign-In & Postgres persistence.
            </span>
          )}
        </div>
      )}

      {selectedSkill ? (
        <SkillLadder
          key={selectedSkill.id}
          skill={selectedSkill}
          mastery={masteryBySkill[selectedSkill.id]}
          linkedChallenges={initialChallenges.filter((c) =>
            selectedSkill.linkedChallengeIds.includes(c.id)
          )}
          topMistakeTags={topMistakeTags}
          onBackToMap={() => {
            setSelectedSkill(null);
            setActiveView("today");
          }}
          onOpenChallengeInPractice={handleSelectChallenge}
          onRecordSkillCheck={handleRecordSkillCheck}
        />
      ) : (
        <>
          {activeView === "today" && (
            <SkillMapView
              selectedPath={selectedPath}
              onChangePath={(pathId) => {
                setSelectedPath(pathId);
                if (initialUser) {
                  void persistToPostgres({ kind: "enrollment", pathId, profile });
                }
              }}
              challenges={initialChallenges}
              masteryBySkill={masteryBySkill}
              reviewCards={reviewCards}
              placementDiag={placementDiag}
              onStartPlacement={() => setActiveView("placement")}
              onOpenSkillLadder={handleOpenSkillFromMap}
              onOpenChallenge={handleSelectChallenge}
            />
          )}

          {activeView === "placement" && (
            <PlacementCheck
              initialPath={selectedPath}
              onCancel={() => setActiveView("today")}
              onComplete={({
                pathId,
                masteryBySkill: nextMastery,
                summaryLines,
                recommendedSkillId,
              }) => {
                setSelectedPath(pathId);
                const merged = { ...masteryBySkill, ...nextMastery };
                setMasteryBySkill(merged);

                if (initialUser) {
                  void persistToPostgres({ kind: "enrollment", pathId, profile });
                  for (const st of Object.values(nextMastery)) {
                    void persistToPostgres({ kind: "mastery", state: st });
                  }
                }

                const diag: StoredPlacementDiagnosis = {
                  pathId,
                  summaryLines,
                  recommendedSkillId,
                  completedAt: Date.now(),
                };
                setPlacementDiag(diag);
                setActiveView("today");
              }}
            />
          )}

          {activeView === "hub" && (
            <LearnHub
              challenges={initialChallenges}
              profile={profile}
              attempts={attempts}
              report={report}
              onSelectChallenge={handleSelectChallenge}
              onStartProvingGround={() => setActiveView("proving")}
              onOpenSettings={() => setSettingsOpen(true)}
            />
          )}

          {activeView === "practice" && (
            <Workspace
              challenge={selectedChallenge}
              attempt={attempts[selectedChallenge.id]}
              topMistakeTags={topMistakeTags}
              onSaveAttempt={handleSaveAttempt}
              onBackToHub={() => setActiveView("today")}
              onNextChallenge={
                nextChallenge ? () => setSelectedChallenge(nextChallenge) : undefined
              }
            />
          )}

          {activeView === "proving" && (
            <ProvingGround
              challenges={initialChallenges}
              attempts={attempts}
              recommendedIds={report.recommendedNext.map((c) => c.id)}
              onCompleteSession={handleCompleteProvingGround}
              onViewReport={() => setActiveView("report")}
              onOpenChallengeInPractice={handleSelectChallenge}
            />
          )}

          {activeView === "report" && (
            <ReadinessReport
              profile={profile}
              report={report}
              sessions={sessions}
              onSelectChallenge={handleSelectChallenge}
              onStartProvingGround={() => setActiveView("proving")}
            />
          )}
        </>
      )}

      <SettingsModal
        open={settingsOpen}
        onClose={() => setSettingsOpen(false)}
        profile={profile}
        onSaveProfile={(p) => {
          setProfile(p);
          if (initialUser) {
            void persistToPostgres({ kind: "enrollment", pathId: selectedPath, profile: p });
          }
        }}
      />
    </div>
  );
}

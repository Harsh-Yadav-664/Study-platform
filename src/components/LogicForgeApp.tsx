"use client";

import React, { useEffect, useMemo, useState } from "react";
import { SKILL_NODES } from "@/data";
import { createInitialBktState, updateBktState } from "@/lib/bkt";
import { pyodideClient, RuntimeStatus } from "@/lib/pyodideClient";
import { gradeFromOutcome, scheduleReviewCard } from "@/lib/reviews";
import {
  computeReadinessReport,
  DEFAULT_AI_SETTINGS,
  DEFAULT_PROFILE,
  loadAiSettings,
  loadAttempts,
  loadMasteryMap,
  loadPgSessions,
  loadPlacementDiagnosis,
  loadProfile,
  loadReviewCards,
  loadSelectedPath,
  saveAiSettings,
  saveAttempts,
  saveMasteryMap,
  savePgSessions,
  savePlacementDiagnosis,
  saveProfile,
  saveReviewCards,
  saveSelectedPath,
  StoredPlacementDiagnosis,
} from "@/lib/storage";
import {
  AiSettings,
  BktState,
  ChallengeAttempt,
  PathId,
  ProvingGroundSession,
  PublicChallenge,
  SerializedFsrsCard,
  SkillNode,
  UserProfile,
} from "@/types/learning";
import { AppView, Navbar } from "@/components/Navbar";
import { LearnHub } from "@/components/LearnHub";
import { Workspace } from "@/components/Workspace";
import { ProvingGround } from "@/components/ProvingGround";
import { ReadinessReport } from "@/components/ReadinessReport";
import { SettingsModal } from "@/components/SettingsModal";
import { SkillMapView } from "@/components/SkillMapView";
import { PlacementCheck } from "@/components/PlacementCheck";
import { SkillLadder } from "@/components/SkillLadder";

interface LogicForgeAppProps {
  initialChallenges: PublicChallenge[];
}

export function LogicForgeApp({ initialChallenges }: LogicForgeAppProps) {
  const [activeView, setActiveView] = useState<AppView>("today");
  const [selectedChallenge, setSelectedChallenge] = useState<PublicChallenge>(
    initialChallenges[0]
  );
  const [selectedSkill, setSelectedSkill] = useState<SkillNode | null>(null);
  const [selectedPath, setSelectedPath] = useState<PathId>("ml-python");
  const [masteryBySkill, setMasteryBySkill] = useState<Record<string, BktState>>({});
  const [reviewCards, setReviewCards] = useState<Record<string, SerializedFsrsCard>>({});
  const [placementDiag, setPlacementDiag] = useState<StoredPlacementDiagnosis | null>(null);

  const [profile, setProfile] = useState<UserProfile>(DEFAULT_PROFILE);
  const [attempts, setAttempts] = useState<Record<string, ChallengeAttempt>>({});
  const [sessions, setSessions] = useState<ProvingGroundSession[]>([]);
  const [aiSettings, setAiSettings] = useState<AiSettings>(DEFAULT_AI_SETTINGS);
  const [runtimeStatus, setRuntimeStatus] = useState<RuntimeStatus>("idle");
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [hydrated, setHydrated] = useState(false);

  useEffect(() => {
    setProfile(loadProfile());
    setAttempts(loadAttempts());
    setSessions(loadPgSessions());
    setAiSettings(loadAiSettings());
    setSelectedPath(loadSelectedPath());
    setMasteryBySkill(loadMasteryMap());
    setReviewCards(loadReviewCards());
    setPlacementDiag(loadPlacementDiagnosis());
    setHydrated(true);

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
    saveMasteryMap(nextMastery);

    // Schedule next FSRS spaced review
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
    saveReviewCards(nextReviews);

    return updatedBkt;
  };

  const handleSaveAttempt = (nextAttempt: ChallengeAttempt) => {
    setAttempts((prev) => {
      const updated = { ...prev, [nextAttempt.challengeId]: nextAttempt };
      saveAttempts(updated);
      return updated;
    });

    // Also update linked BKT skill mastery when a challenge is solved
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
        setMasteryBySkill((prev) => {
          const next = { ...prev, [sk.id]: updatedBkt };
          saveMasteryMap(next);
          return next;
        });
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
    setSessions((prev) => {
      const updated = [session, ...prev];
      savePgSessions(updated);
      return updated;
    });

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
        saveAttempts(updated);
        return updated;
      });

      // Boost BKT & schedule FSRS reviews for any skills verified solo in Proving Ground
      for (const [chId, info] of Object.entries(soloUpdates)) {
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

  if (!hydrated) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-zinc-950 text-xs text-zinc-400">
        Loading LogicForge...
      </div>
    );
  }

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
        aiProvider={aiSettings.provider}
        onOpenSettings={() => setSettingsOpen(true)}
      />

      {selectedSkill ? (
        <SkillLadder
          key={selectedSkill.id}
          skill={selectedSkill}
          mastery={masteryBySkill[selectedSkill.id]}
          linkedChallenges={initialChallenges.filter((c) =>
            selectedSkill.linkedChallengeIds.includes(c.id)
          )}
          aiSettings={aiSettings}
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
                saveSelectedPath(pathId);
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
                saveSelectedPath(pathId);

                const merged = { ...masteryBySkill, ...nextMastery };
                setMasteryBySkill(merged);
                saveMasteryMap(merged);

                const diag: StoredPlacementDiagnosis = {
                  pathId,
                  summaryLines,
                  recommendedSkillId,
                  completedAt: Date.now(),
                };
                setPlacementDiag(diag);
                savePlacementDiagnosis(diag);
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
              aiSettings={aiSettings}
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
        aiSettings={aiSettings}
        onSaveProfile={(p) => {
          setProfile(p);
          saveProfile(p);
        }}
        onSaveAi={(a) => {
          setAiSettings(a);
          saveAiSettings(a);
        }}
      />
    </div>
  );
}

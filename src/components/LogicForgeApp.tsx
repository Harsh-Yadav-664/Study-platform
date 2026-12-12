"use client";

import React, { useEffect, useMemo, useState } from "react";
import { pyodideClient, RuntimeStatus } from "@/lib/pyodideClient";
import {
  computeReadinessReport,
  DEFAULT_AI_SETTINGS,
  DEFAULT_PROFILE,
  loadAiSettings,
  loadAttempts,
  loadPgSessions,
  loadProfile,
  saveAiSettings,
  saveAttempts,
  savePgSessions,
  saveProfile,
} from "@/lib/storage";
import {
  AiSettings,
  ChallengeAttempt,
  ProvingGroundSession,
  PublicChallenge,
  UserProfile,
} from "@/types/learning";
import { AppView, Navbar } from "@/components/Navbar";
import { LearnHub } from "@/components/LearnHub";
import { Workspace } from "@/components/Workspace";
import { ProvingGround } from "@/components/ProvingGround";
import { ReadinessReport } from "@/components/ReadinessReport";
import { SettingsModal } from "@/components/SettingsModal";

interface LogicForgeAppProps {
  initialChallenges: PublicChallenge[];
}

export function LogicForgeApp({ initialChallenges }: LogicForgeAppProps) {
  const [activeView, setActiveView] = useState<AppView>("hub");
  const [selectedChallenge, setSelectedChallenge] = useState<PublicChallenge>(
    initialChallenges[0]
  );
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

  const handleSaveAttempt = (nextAttempt: ChallengeAttempt) => {
    setAttempts((prev) => {
      const updated = { ...prev, [nextAttempt.challengeId]: nextAttempt };
      saveAttempts(updated);
      return updated;
    });
  };

  const handleCompleteProvingGround = (
    session: ProvingGroundSession,
    soloUpdates: Record<string, { code: string; passed: boolean; mistakeTags: string[]; timeSec: number }>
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
    }
  };

  const handleSelectChallenge = (ch: PublicChallenge) => {
    setSelectedChallenge(ch);
    setActiveView("practice");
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
        onChangeView={setActiveView}
        soloConfidenceScore={report.soloConfidenceScore}
        solvedSoloCount={report.soloSolvedCount}
        totalChallenges={report.totalChallenges}
        runtimeStatus={runtimeStatus}
        aiProvider={aiSettings.provider}
        onOpenSettings={() => setSettingsOpen(true)}
      />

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
          onSaveAttempt={handleSaveAttempt}
          onBackToHub={() => setActiveView("hub")}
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

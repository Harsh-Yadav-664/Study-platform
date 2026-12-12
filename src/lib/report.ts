import {
  ChallengeAttempt,
  PathId,
  ProvingGroundSession,
  PublicChallenge,
  TrackId,
  UserProfile,
} from "@/types/learning";

export const DEFAULT_PROFILE: UserProfile = {
  targetRole: "AI/ML Engineer",
  timelineDays: 14,
  dailyMinutes: 45,
  createdAt: 0,
};

export interface StoredPlacementDiagnosis {
  pathId: PathId;
  summaryLines: [string, string];
  recommendedSkillId?: string;
  completedAt: number;
}

export interface ReadinessSummary {
  totalChallenges: number;
  solvedCount: number;
  soloSolvedCount: number;
  assistedOnlyCount: number;
  soloConfidenceScore: number;
  aiDependencyPct: number;
  trackScores: Record<TrackId, { total: number; solved: number; solo: number; pct: number }>;
  topMistakes: { tag: string; count: number }[];
  recommendedNext: PublicChallenge[];
  sprintPlan: { dayLabel: string; focus: string; challenges: PublicChallenge[] }[];
  pgExamsCompleted: number;
  pgAveragePassRate: number;
}

export function computeReadinessReport(
  challenges: PublicChallenge[],
  attempts: Record<string, ChallengeAttempt>,
  sessions: ProvingGroundSession[],
  profile: UserProfile
): ReadinessSummary {
  const totalChallenges = challenges.length;
  const trackScores: Record<TrackId, { total: number; solved: number; solo: number; pct: number }> = {
    "python-core": { total: 0, solved: 0, solo: 0, pct: 0 },
    "aiml-eng": { total: 0, solved: 0, solo: 0, pct: 0 },
    "practical-logic": { total: 0, solved: 0, solo: 0, pct: 0 },
  };

  const mistakeFreq = new Map<string, number>();
  let solvedCount = 0;
  let soloSolvedCount = 0;

  for (const ch of challenges) {
    trackScores[ch.track].total += 1;
    const att = attempts[ch.id];
    if (att) {
      for (const m of att.mistakeTags) {
        mistakeFreq.set(m, (mistakeFreq.get(m) ?? 0) + 1);
      }
      if (att.solved) {
        solvedCount += 1;
        trackScores[ch.track].solved += 1;
        if (att.solvedSolo) {
          soloSolvedCount += 1;
          trackScores[ch.track].solo += 1;
        }
      }
    }
  }

  for (const track of Object.keys(trackScores) as TrackId[]) {
    const t = trackScores[track];
    const weighted = t.solo + (t.solved - t.solo) * 0.55;
    t.pct = t.total > 0 ? Math.round((weighted / t.total) * 100) : 0;
  }

  const assistedOnlyCount = Math.max(0, solvedCount - soloSolvedCount);
  const aiDependencyPct =
    solvedCount > 0 ? Math.round((assistedOnlyCount / solvedCount) * 100) : 0;

  const weightedTotal = soloSolvedCount + assistedOnlyCount * 0.55;
  const soloConfidenceScore =
    totalChallenges > 0 ? Math.round((weightedTotal / totalChallenges) * 100) : 0;

  const topMistakes = Array.from(mistakeFreq.entries())
    .map(([tag, count]) => ({ tag, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 6);

  const roleWeight = (c: PublicChallenge) => {
    if (profile.targetRole === "AI/ML Engineer") {
      return c.track === "aiml-eng" ? 0 : c.track === "python-core" ? 1 : 2;
    }
    if (profile.targetRole === "Python Backend Dev") {
      return c.track === "python-core" ? 0 : c.track === "practical-logic" ? 1 : 2;
    }
    return c.track === "practical-logic" ? 0 : c.track === "python-core" ? 1 : 2;
  };

  const priorityQueue = [...challenges]
    .filter((c) => {
      const a = attempts[c.id];
      return !a || !a.solved || !a.solvedSolo;
    })
    .sort((a, b) => {
      const aUnsolved = !attempts[a.id]?.solved ? 0 : 1;
      const bUnsolved = !attempts[b.id]?.solved ? 0 : 1;
      if (aUnsolved !== bUnsolved) return aUnsolved - bUnsolved;
      const rw = roleWeight(a) - roleWeight(b);
      if (rw !== 0) return rw;
      return a.order - b.order;
    });

  const recommendedNext = priorityQueue.slice(0, 4);

  const phases = profile.timelineDays === 7 ? 3 : profile.timelineDays === 14 ? 4 : 5;
  const perPhase = Math.max(2, Math.ceil(priorityQueue.length / phases));
  const sprintPlan: { dayLabel: string; focus: string; challenges: PublicChallenge[] }[] = [];
  const daysPerPhase = Math.max(1, Math.floor(profile.timelineDays / phases));

  for (let i = 0; i < phases; i++) {
    const slice = priorityQueue.slice(i * perPhase, (i + 1) * perPhase);
    if (slice.length === 0) break;
    const startDay = i * daysPerPhase + 1;
    const endDay = i === phases - 1 ? profile.timelineDays : (i + 1) * daysPerPhase;
    const needsRetest = slice.some((c) => attempts[c.id]?.solved && !attempts[c.id]?.solvedSolo);
    sprintPlan.push({
      dayLabel: startDay === endDay ? `Day ${startDay}` : `Days ${startDay}–${endDay}`,
      focus: needsRetest
        ? "New concepts + solo re-verification of hint-assisted tasks"
        : "Build core logic from scratch & pass all edge-case checks",
      challenges: slice,
    });
  }

  const completedSessions = sessions.filter((s) => s.completedAt);
  const pgAveragePassRate =
    completedSessions.length > 0
      ? Math.round(
          (completedSessions.reduce((acc, s) => {
            const passed = s.results.filter((r) => r.passed).length;
            return acc + (s.results.length > 0 ? passed / s.results.length : 0);
          }, 0) /
            completedSessions.length) *
            100
        )
      : 0;

  return {
    totalChallenges,
    solvedCount,
    soloSolvedCount,
    assistedOnlyCount,
    soloConfidenceScore,
    aiDependencyPct,
    trackScores,
    topMistakes,
    recommendedNext,
    sprintPlan,
    pgExamsCompleted: completedSessions.length,
    pgAveragePassRate,
  };
}

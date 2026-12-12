import { PYTHON_CHALLENGES } from "./python";
import { AIML_CHALLENGES } from "./aiml";
import { LOGIC_CHALLENGES } from "./logic";
import { Challenge, PublicChallenge, TrackId } from "@/types/learning";

export const ALL_SERVER_CHALLENGES: Challenge[] = [
  ...PYTHON_CHALLENGES,
  ...AIML_CHALLENGES,
  ...LOGIC_CHALLENGES,
].sort((a, b) => a.order - b.order);

export function getServerChallengeById(id: string): Challenge | undefined {
  return ALL_SERVER_CHALLENGES.find((c) => c.id === id);
}

export function sanitizeChallenge(ch: Challenge): PublicChallenge {
  const { referenceSolution: _ref, solutionExplanation: _exp, ...rest } = ch;
  const visibleTests = ch.tests.filter((t) => !t.isHidden);
  const hiddenTestCount = ch.tests.length - visibleTests.length;
  return {
    ...rest,
    tests: visibleTests,
    hiddenTestCount,
  };
}

export function getPublicChallenges(track?: TrackId): PublicChallenge[] {
  const filtered = track
    ? ALL_SERVER_CHALLENGES.filter((c) => c.track === track)
    : ALL_SERVER_CHALLENGES;
  return filtered.map(sanitizeChallenge);
}

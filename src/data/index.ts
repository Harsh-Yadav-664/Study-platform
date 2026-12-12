import { PYTHON_CHALLENGES } from "./challenges-python";
import { AIML_CHALLENGES } from "./challenges-aiml";
import { LOGIC_CHALLENGES } from "./challenges-logic";
import { Challenge, TrackId } from "@/types/learning";

export { TRACKS, MODULES } from "./modules";

export const ALL_CHALLENGES: Challenge[] = [
  ...PYTHON_CHALLENGES,
  ...AIML_CHALLENGES,
  ...LOGIC_CHALLENGES,
].sort((a, b) => a.order - b.order);

export function getChallengeById(id: string): Challenge | undefined {
  return ALL_CHALLENGES.find((c) => c.id === id);
}

export function getChallengesByTrack(track: TrackId): Challenge[] {
  return ALL_CHALLENGES.filter((c) => c.track === track);
}

import { ExecutionResult } from "@/types/learning";

export interface Judge0Result extends ExecutionResult {
  judgeAvailable: boolean;
}

/**
 * Graded code runs must execute exclusively on an isolated Judge0 CE VM (Phase 6).
 * Until Judge0 is provisioned, graded server requests fail closed with HTTP 503.
 */
export async function submitToJudge0(): Promise<Judge0Result | null> {
  // TODO(question): Provision separate Judge0 CE VM and implement client in Phase 6.
  return null;
}

import type { PathId } from "./schema";
import type { TrackId } from "./tracks";

/**
 * Job roles for the readiness score. Each role weighs roadmap stages (by stage id) and lesson
 * paths. Core and interview topics count; mastery topics don't (nice to have, not a bar).
 * Weights are relative inside a role. Titles are generic role names, not any company's ladder.
 */
export interface RoleDef {
  id: string;
  title: string;
  hi: string;
  stages: { track: TrackId; stage: string; weight: number }[];
  paths: { path: PathId; weight: number }[];
}

const py = (stage: string, weight = 1) => ({ track: "python" as const, stage, weight });
const ml = (stage: string, weight = 1) => ({ track: "ai-ml" as const, stage, weight });

export const ROLES: RoleDef[] = [
  {
    id: "sde-intern",
    title: "SDE intern or fresher",
    hi: "SDE intern या fresher",
    stages: [py("basics", 2), py("data", 2), py("functions", 2), py("errors-files"), py("oop", 1.5), py("coding-rounds", 4)],
    paths: [{ path: "dsa-python", weight: 4 }, { path: "python-foundations", weight: 1 }],
  },
  {
    id: "python-developer",
    title: "Python developer",
    hi: "Python developer",
    stages: [
      py("basics"),
      py("data", 1.5),
      py("functions", 1.5),
      py("errors-files"),
      py("modules"),
      py("oop", 1.5),
      py("iteration"),
      py("stdlib"),
      py("quality", 1.5),
      py("concurrency"),
      py("internals", 0.5),
      py("ecosystem", 1.5),
      py("projects", 1.5),
    ],
    paths: [{ path: "python-foundations", weight: 1 }, { path: "python-intermediate", weight: 1.5 }],
  },
  {
    id: "data-analyst",
    title: "Data analyst",
    hi: "Data analyst",
    stages: [py("basics"), py("data"), py("functions"), ml("ai-start", 0.5), ml("ai-maths", 1.5), ml("ai-numpy"), ml("ai-pandas", 3), ml("ai-eda", 3), ml("ai-prep", 1.5), ml("ai-eval", 0.5)],
    paths: [{ path: "ml-python", weight: 1 }],
  },
  {
    id: "ml-engineer",
    title: "ML engineer",
    hi: "ML engineer",
    stages: [
      py("basics", 0.5),
      py("data", 0.5),
      py("functions", 0.5),
      py("oop", 0.5),
      ml("ai-maths", 1.5),
      ml("ai-numpy"),
      ml("ai-pandas"),
      ml("ai-prep", 1.5),
      ml("ai-classical", 2.5),
      ml("ai-eval", 2.5),
      ml("ai-special"),
      ml("ai-deep", 2),
      ml("ai-nlp", 1.5),
      ml("ai-llm"),
      ml("ai-mlops", 1.5),
      ml("ai-interview", 1.5),
    ],
    paths: [{ path: "ml-python", weight: 2 }, { path: "dsa-python", weight: 0.5 }],
  },
  {
    id: "genai-developer",
    title: "GenAI and LLM app developer",
    hi: "GenAI और LLM app developer",
    stages: [py("basics", 0.5), py("data", 0.5), py("functions"), py("errors-files"), py("concurrency"), py("ecosystem", 2), ml("ai-start"), ml("ai-nlp", 2), ml("ai-llm", 4), ml("ai-mlops", 1.5)],
    paths: [],
  },
];

export function getRole(id: string): RoleDef | undefined {
  return ROLES.find((r) => r.id === id);
}

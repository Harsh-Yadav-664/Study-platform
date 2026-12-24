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
const dsa = (stage: string, weight = 1) => ({ track: "dsa" as const, stage, weight });
const cpp = (stage: string, weight = 1) => ({ track: "cpp" as const, stage, weight });
const java = (stage: string, weight = 1) => ({ track: "java" as const, stage, weight });
const cp = (stage: string, weight = 1) => ({ track: "cp" as const, stage, weight });

export const ROLES: RoleDef[] = [
  {
    id: "sde-intern",
    title: "SDE intern or fresher",
    hi: "SDE intern या fresher",
    // Coding rounds are language-neutral, so the DSA track carries most of the weight.
    stages: [
      py("basics"),
      py("data"),
      py("functions"),
      py("oop"),
      py("coding-rounds", 2),
      dsa("algo-start"),
      dsa("algo-arrays", 3),
      dsa("algo-hash", 2),
      dsa("algo-linked-lists", 1.5),
      dsa("algo-sq", 1.5),
      dsa("algo-search-sort", 2),
      dsa("algo-rec", 2),
      dsa("algo-tree", 2.5),
      dsa("algo-heaps", 1.5),
      dsa("algo-graphs", 2.5),
      dsa("algo-dp", 2.5),
      dsa("algo-greedy"),
      dsa("algo-iv", 2),
    ],
    paths: [{ path: "dsa-python", weight: 3 }, { path: "python-foundations", weight: 1 }],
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
  {
    id: "cpp-developer",
    title: "C++ developer",
    hi: "C++ developer",
    stages: [
      cpp("cpp-basics"),
      cpp("cpp-mem", 2.5),
      cpp("cpp-class", 2),
      cpp("cpp-modern", 2.5),
      cpp("cpp-templates", 1.5),
      cpp("cpp-stl", 2.5),
      cpp("cpp-oop", 1.5),
      cpp("cpp-errors"),
      cpp("cpp-conc", 2),
      cpp("cpp-int"),
      cpp("cpp-perf", 1.5),
      cpp("cpp-tool"),
      cpp("cpp-interview", 2),
      dsa("algo-arrays"),
      dsa("algo-hash"),
      dsa("algo-tree"),
      dsa("algo-graphs"),
    ],
    paths: [],
  },
  {
    id: "java-backend",
    title: "Java backend developer",
    hi: "Java backend developer",
    stages: [
      java("java-basics"),
      java("java-oop", 2),
      java("java-api"),
      java("java-exceptions", 1.5),
      java("java-gen"),
      java("java-col", 2.5),
      java("java-fn", 1.5),
      java("java-jvm", 2),
      java("java-conc", 2.5),
      java("java-io"),
      java("java-des", 2),
      java("java-eco", 2),
      java("java-iv", 2),
      dsa("algo-arrays"),
      dsa("algo-hash"),
      dsa("algo-sd", 1.5),
    ],
    paths: [],
  },
  {
    id: "quant-developer",
    title: "Quant or trading developer",
    hi: "Quant या trading developer",
    stages: [
      cpp("cpp-mem", 2),
      cpp("cpp-modern", 1.5),
      cpp("cpp-stl", 1.5),
      cpp("cpp-conc", 2),
      cpp("cpp-perf", 2.5),
      cpp("cpp-lowlatency", 3),
      cpp("cpp-interview", 1.5),
      dsa("algo-dp", 1.5),
      dsa("algo-math", 1.5),
      cp("cp-math", 1.5),
      cp("cp-quant", 3),
      cp("cp-ds"),
    ],
    paths: [],
  },
];

export function getRole(id: string): RoleDef | undefined {
  return ROLES.find((r) => r.id === id);
}

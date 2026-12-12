import { LearningModule, TrackId } from "@/types/learning";

export interface TrackMeta {
  id: TrackId;
  name: string;
  badge: string;
  tagline: string;
  description: string;
  accentClass: string;
}

export const TRACKS: TrackMeta[] = [
  {
    id: "python-core",
    name: "Python Rapid Revision",
    badge: "Track 1 · Zero -> Confident",
    tagline: "Break the AI crutch and own Python fundamentals & OOP",
    description:
      "Fast, practical revision from mutability traps, dicts, and decorators up to real-world OOP systems like a Car Showroom & JSON normalizer.",
    accentClass: "from-emerald-500/20 to-teal-500/10 border-emerald-500/30",
  },
  {
    id: "aiml-eng",
    name: "AI / ML Engineer Python",
    badge: "Track 2 · Modern AI Stack",
    tagline: "What AI & ML engineering interviews actually test",
    description:
      "NumPy vectorization & broadcasting, cosine similarity search, numerically stable softmax, RAG text chunking, LLM JSON guards, and rate limiters.",
    accentClass: "from-violet-500/20 to-indigo-500/10 border-violet-500/30",
  },
  {
    id: "practical-logic",
    name: "Practical Logic & Patterns",
    badge: "Track 3 · Anti-LeetCode",
    tagline: "Learn problem-solving patterns through real engineering tasks",
    description:
      "Master hash lookups, sliding windows, interval scheduling, LRU caches, stack parsers, and DAG dependency resolution without dry puzzle fatigue.",
    accentClass: "from-amber-500/20 to-orange-500/10 border-amber-500/30",
  },
];

export const MODULES: LearningModule[] = [
  {
    id: "py-foundations",
    track: "python-core",
    title: "Mutability, Collections & Defensive Python",
    subtitle: "Why code breaks silently when AI writes your helper functions",
    targetOutcome: "Spot reference aliasing, mutable defaults, and key lookup bugs on sight.",
    classicVsModern: [
      {
        topic: "Default Mutable Arguments",
        oldWay: "def add_item(x, items=[]):\n    items.append(x)\n    return items",
        modernWay: "def add_item(x: str, items: list[str] | None = None) -> list[str]:\n    items = [] if items is None else list(items)\n    items.append(x)\n    return items",
        whyModernWins: "Avoids shared state bugs across calls and prevents mutating the caller's original list.",
      },
      {
        topic: "Counting & Grouping Data",
        oldWay: "counts = {}\nfor k in keys:\n    if k in counts: counts[k] += 1\n    else: counts[k] = 1",
        modernWay: "from collections import Counter, defaultdict\ncounts = Counter(keys)",
        whyModernWins: "Cleaner, faster C-level counting, and zero KeyError risk.",
      },
    ],
  },
  {
    id: "py-oop-systems",
    track: "python-core",
    title: "Practical OOP, Decorators & Streaming",
    subtitle: "Write real stateful systems like showrooms, retry wrappers & log pipelines",
    targetOutcome: "Design clean classes, guard invariants, wrap functions, and stream data lazily.",
    classicVsModern: [
      {
        topic: "Structured Data Models",
        oldWay: "class Car:\n    def __init__(self, model, price, stock):\n        self.model = model\n        self.price = price\n        self.stock = stock",
        modernWay: "from dataclasses import dataclass\n\n@dataclass\nclass Car:\n    model: str\n    price: float\n    stock: int",
        whyModernWins: "Auto-generates __init__, __repr__, and __eq__ with explicit types.",
      },
      {
        topic: "Lazy Streaming vs Big Lists",
        oldWay: "def read_errors(lines):\n    out = []\n    for line in lines:\n        if 'ERROR' in line: out.append(line)\n    return out",
        modernWay: "def read_errors(lines):\n    for line in lines:\n        if 'ERROR' in line:\n            yield line.strip()",
        whyModernWins: "Uses O(1) memory on multi-GB logs instead of loading everything into RAM.",
      },
    ],
  },
  {
    id: "aiml-numpy",
    track: "aiml-eng",
    title: "Vectorized NumPy & Numerical Stability",
    subtitle: "Think in shapes, axes, and broadcasting—not nested Python loops",
    targetOutcome: "Implement feature scaling, cosine vector search, and stable softmax cleanly.",
    classicVsModern: [
      {
        topic: "Batch Normalization / Scaling",
        oldWay: "for r in range(len(X)):\n    for c in range(len(X[0])):\n        X[r][c] = (X[r][c] - mean[c]) / std[c]",
        modernWay: "mean = X.mean(axis=0)\nstd = np.where(X.std(axis=0) == 0, 1.0, X.std(axis=0))\nscaled = (X - mean) / std",
        whyModernWins: "50-100x faster via C/SIMD vectorization and broadcasts automatically along axis=0.",
      },
    ],
  },
  {
    id: "aiml-llm-infra",
    track: "aiml-eng",
    title: "LLM Pipelines, RAG & Guardrails",
    subtitle: "Real production skills for AI/ML Engineer roles in 2026",
    targetOutcome: "Build overlap text chunkers, resilient JSON schema validators, and API rate limiters.",
    classicVsModern: [
      {
        topic: "Resilient JSON Parsing from LLMs",
        oldWay: "data = json.loads(raw_llm_reply)",
        modernWay: "# Strip markdown fences, locate JSON object bounds, validate required keys & types\n# Never crash the pipeline on messy LLM formatting",
        whyModernWins: "LLMs routinely wrap JSON in ```json fences or add conversational text.",
      },
    ],
  },
  {
    id: "logic-patterns",
    track: "practical-logic",
    title: "Core Engineering Patterns (No Dry Grinding)",
    subtitle: "The 6 mental patterns behind 80% of coding interviews & systems bugs",
    targetOutcome: "Recognize when to reach for Hash Maps, Sliding Windows, Intervals, Stacks, Caches, and DAGs.",
    classicVsModern: [
      {
        topic: "Turning O(n²) Checks into O(n)",
        oldWay: "for i in range(len(nums)):\n    for j in range(i + 1, len(nums)): ...",
        modernWay: "seen = {}\nfor idx, val in enumerate(nums):\n    if target - val in seen: ...",
        whyModernWins: "Trading O(n) memory for O(1) lookups eliminates quadratic blowups.",
      },
    ],
  },
];

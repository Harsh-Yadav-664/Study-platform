/**
 * Job description → skill areas → roadmap topics. Deterministic: a keyword dictionary,
 * no AI. The raw text is only read here, on the server, and never stored.
 *
 * Areas name topics by id prefix and by words in their titles, scoped to a track, so they
 * pick up a track's topics as soon as its roadmap is built (the AI/ML topics included)
 * without listing every id. Pure: unit-tested in tests/jd.test.ts.
 */

export interface JdTopic {
  id: string;
  track: string;
  title: string;
  tier: "core" | "interview" | "mastery";
}

interface TopicRule {
  track: string;
  /** Topic ids starting with any of these (an exact id is a prefix of itself) */
  prefixes?: string[];
  /** Lowercase fragments; a topic in the track whose title contains one matches */
  titleHas?: string[];
}

export interface JdArea {
  id: string;
  label: string;
  /** Lowercase words or phrases, matched as whole words */
  keywords: string[];
  topics: TopicRule[];
  /** Practice skills that teach this area but have no roadmap topic (e.g. DSA) */
  skills?: string[];
}

export interface JdUntaught {
  id: string;
  label: string;
  keywords: string[];
}

const DSA_SKILLS = [
  "dsa-complexity",
  "dsa-hashing",
  "dsa-two-pointers",
  "dsa-sliding-window",
  "dsa-stacks-queues",
  "dsa-binary-search",
  "dsa-recursion",
  "dsa-linked-lists",
  "dsa-trees",
  "dsa-graphs",
  "dsa-heaps",
  "dsa-dp-basics",
];

export const JD_AREAS: JdArea[] = [
  {
    id: "cpp",
    label: "C++",
    keywords: ["c++", "cpp", "c++11", "c++14", "c++17", "c++20", "c++23", "modern c++", "stl", "raii", "smart pointers", "move semantics"],
    topics: [{ track: "cpp", prefixes: ["cpp-"] }],
  },
  {
    id: "low-latency",
    label: "Low-latency and high-performance systems",
    keywords: ["low latency", "low-latency", "high frequency", "high-frequency", "hft", "latency-sensitive", "lock-free", "real-time systems", "market data", "order book", "trading systems", "performance-critical"],
    topics: [
      { track: "cpp", prefixes: ["cpp-ll-", "cpp-perf-", "cpp-conc-atomics", "cpp-conc-patterns"] },
      { track: "java", prefixes: ["java-iv-fintech", "java-jvm-jit", "java-jvm-tuning", "java-conc-jmm"] },
    ],
  },
  {
    id: "java",
    label: "Java",
    keywords: ["java", "java 8", "java 11", "java 17", "java 21", "core java", "jvm", "j2ee", "jakarta ee", "collections framework", "multithreading in java"],
    topics: [{ track: "java", prefixes: ["java-"] }],
  },
  {
    id: "spring",
    label: "Spring Boot and Java backends",
    keywords: ["spring", "spring boot", "spring mvc", "hibernate", "jpa", "microservices", "kafka", "maven", "gradle", "junit", "mockito"],
    topics: [{ track: "java", prefixes: ["java-eco-", "java-des-architecture"] }],
  },
  {
    id: "competitive-programming",
    label: "Competitive programming",
    keywords: ["competitive programming", "codeforces", "codechef", "atcoder", "icpc", "acm icpc", "hackerrank", "topcoder", "contest rating"],
    topics: [{ track: "cp", prefixes: ["cp-"] }],
  },
  {
    id: "quant",
    label: "Quant puzzles, probability and trading coding",
    keywords: ["quantitative", "quant", "quant developer", "quantitative developer", "quantitative research", "probability puzzles", "brainteasers", "market making", "derivatives", "options pricing"],
    topics: [{ track: "cp", prefixes: ["cp-quant-", "cp-math-probability"] }],
  },
  {
    id: "system-design",
    label: "System design",
    keywords: ["system design", "distributed systems", "scalability", "high availability", "low-level design", "lld", "hld", "object-oriented design"],
    topics: [{ track: "dsa", prefixes: ["algo-sd-"] }],
  },
  {
    id: "python-core",
    label: "Core Python",
    keywords: ["python", "python3", "pythonic"],
    topics: [{ track: "python", prefixes: ["setup-", "basics-", "ds-", "fn-", "err-", "files-", "mod-imports"] }],
  },
  {
    id: "oop",
    label: "Object-oriented design",
    keywords: ["oop", "object-oriented", "object oriented", "design patterns", "solid principles"],
    topics: [{ track: "python", prefixes: ["oop-"] }],
  },
  {
    id: "python-advanced",
    label: "Advanced Python",
    keywords: ["decorators", "generators", "iterators", "context managers", "metaclasses", "advanced python", "python internals"],
    topics: [{ track: "python", prefixes: ["it-", "fn-decorators", "fn-closures", "err-context-managers", "adv-"] }],
  },
  {
    id: "concurrency",
    label: "Async and concurrency",
    keywords: ["asyncio", "async", "async/await", "concurrency", "concurrent", "multithreading", "multiprocessing", "threading", "parallelism"],
    topics: [{ track: "python", prefixes: ["conc-"] }],
  },
  {
    id: "testing",
    label: "Testing",
    keywords: ["pytest", "unittest", "unit tests", "unit testing", "tdd", "test-driven", "automated tests", "testing"],
    topics: [{ track: "python", prefixes: ["qa-pytest", "qa-mocking"] }],
  },
  {
    id: "code-quality",
    label: "Typing and code quality",
    keywords: ["type hints", "typing", "mypy", "ruff", "linting", "clean code", "code quality", "code reviews", "pep 8", "pep8"],
    topics: [{ track: "python", prefixes: ["qa-type-hints", "qa-typing-advanced", "eco-tooling", "basics-style"] }],
  },
  {
    id: "web-apis",
    label: "Web APIs and backends",
    keywords: ["fastapi", "flask", "django", "rest api", "rest apis", "restful", "api", "apis", "http", "microservices", "pydantic", "backend"],
    topics: [{ track: "python", prefixes: ["eco-http-apis", "eco-pydantic", "files-json-csv"] }],
  },
  {
    id: "packaging",
    label: "Environments and packaging",
    keywords: ["pip", "poetry", "uv", "virtualenv", "venv", "conda", "packaging", "pyproject"],
    topics: [{ track: "python", prefixes: ["setup-venv", "eco-packaging", "mod-packages"] }],
  },
  {
    id: "scripting",
    label: "Scripting and automation",
    keywords: ["scripting", "automation", "automate", "cli", "command line", "command-line", "logging", "regex", "regular expressions"],
    topics: [{ track: "python", prefixes: ["std-os-sys", "std-cli-logging", "std-re", "files-", "proj-cli", "proj-automation"] }],
  },
  {
    id: "performance",
    label: "Performance and debugging",
    keywords: ["performance", "optimization", "optimisation", "profiling", "memory management", "debugging", "scalable code"],
    topics: [{ track: "python", prefixes: ["qa-debug-profile", "adv-performance", "adv-memory", "ds-complexity"] }],
  },
  {
    id: "dsa",
    label: "Data structures and algorithms",
    keywords: ["data structures", "algorithms", "algorithmic", "dsa", "leetcode", "problem solving", "problem-solving", "big o", "big-o", "time complexity"],
    topics: [
      { track: "dsa", prefixes: ["algo-"] },
      { track: "python", prefixes: ["ds-complexity", "std-collections", "std-heapq-bisect", "fn-recursion", "cr-builtins", "cr-patterns", "cr-bitwise"] },
    ],
    skills: DSA_SKILLS,
  },
  {
    id: "coding-interviews",
    label: "Coding interviews",
    keywords: ["coding interview", "coding interviews", "coding round", "coding rounds", "technical interview", "technical interviews", "live coding", "whiteboard", "pair programming"],
    topics: [
      { track: "dsa", prefixes: ["algo-iv-", "algo-start-"] },
      { track: "python", prefixes: ["cr-"] },
    ],
  },
  {
    id: "databases",
    label: "Databases from Python",
    keywords: ["sql", "sqlite", "postgres", "postgresql", "mysql", "relational databases", "database", "databases", "sqlalchemy", "orm"],
    topics: [{ track: "python", prefixes: ["proj-databases", "std-data-formats"] }],
  },
  {
    id: "shipping",
    label: "Shipping: Docker, CI and deploys",
    keywords: ["docker", "containers", "containerization", "containerisation", "ci/cd", "ci cd", "continuous integration", "continuous delivery", "github actions", "jenkins", "deployment", "deploy", "12-factor"],
    topics: [{ track: "python", prefixes: ["proj-ship", "eco-tooling", "eco-packaging"] }],
  },
  {
    id: "security",
    label: "Secure coding",
    keywords: ["security", "secure coding", "owasp", "application security", "appsec", "vulnerabilities", "authentication"],
    topics: [{ track: "python", prefixes: ["proj-security"] }],
  },
  {
    id: "scraping",
    label: "Web scraping",
    keywords: ["web scraping", "scraping", "scraper", "beautifulsoup", "beautiful soup", "scrapy", "selenium", "playwright", "crawler", "crawling"],
    topics: [{ track: "python", prefixes: ["proj-scraping"] }],
  },
  {
    id: "maths",
    label: "Maths and statistics for ML",
    keywords: ["statistics", "statistical", "probability", "linear algebra", "calculus", "mathematics", "maths", "math", "hypothesis testing", "bayesian"],
    topics: [
      { track: "ai-ml", prefixes: ["ai-math-"], titleHas: ["probabilit", "statistic", "linear algebra", "vector", "matri", "derivative", "calculus", "distribution"] },
      { track: "python", prefixes: ["std-math", "adv-floats"] },
    ],
  },
  {
    id: "data-wrangling",
    label: "NumPy and pandas",
    keywords: ["numpy", "pandas", "dataframe", "dataframes", "data wrangling", "data manipulation", "data cleaning", "data analysis", "data processing", "polars"],
    topics: [
      { track: "ai-ml", prefixes: ["ai-np-", "ai-pd-"], titleHas: ["numpy", "pandas", "dataframe", "broadcasting"] },
      { track: "python", prefixes: ["eco-data"] },
    ],
  },
  {
    id: "eda",
    label: "Exploring and visualising data",
    keywords: ["data visualization", "data visualisation", "visualization", "visualisation", "matplotlib", "seaborn", "plotly", "eda", "exploratory data analysis"],
    topics: [{ track: "ai-ml", prefixes: ["ai-eda-"], titleHas: ["visualis", "visualiz", "plot", "exploratory", "outlier", "correlation"] }],
  },
  {
    id: "ml",
    label: "Machine learning models",
    keywords: [
      "machine learning",
      "ml",
      "scikit-learn",
      "sklearn",
      "supervised",
      "unsupervised",
      "regression",
      "classification",
      "clustering",
      "random forest",
      "xgboost",
      "lightgbm",
      "gradient boosting",
      "predictive modeling",
      "predictive modelling",
    ],
    topics: [
      {
        track: "ai-ml",
        prefixes: ["ai-model-"],
        titleHas: ["regression", "classif", "decision tree", "forest", "boosting", "cluster", "k-means", "neighbo", "svm", "support vector", "naive bayes", "pca", "dimensionality"],
      },
    ],
  },
  {
    id: "features",
    label: "Data prep and feature engineering",
    keywords: ["feature engineering", "feature selection", "data preprocessing", "preprocessing", "data pipelines", "data leakage", "imbalanced"],
    topics: [{ track: "ai-ml", prefixes: ["ai-prep-"], titleHas: ["feature", "scaling", "encoding", "missing", "pipeline", "split", "cross-validation", "leakage", "imbalance"] }],
  },
  {
    id: "evaluation",
    label: "Model evaluation",
    keywords: ["model evaluation", "evaluation metrics", "metrics", "precision", "recall", "f1", "roc", "auc", "a/b testing", "ab testing", "cross-validation", "overfitting", "hyperparameter tuning"],
    topics: [{ track: "ai-ml", prefixes: ["ai-eval-"], titleHas: ["metric", "precision", "recall", "roc", "overfit", "bias-variance", "regularis", "regulariz", "hyperparameter"] }],
  },
  {
    id: "deep-learning",
    label: "Deep learning",
    keywords: ["deep learning", "neural network", "neural networks", "pytorch", "tensorflow", "keras", "cnn", "cnns", "rnn", "lstm", "computer vision", "backpropagation"],
    topics: [
      {
        track: "ai-ml",
        prefixes: ["ai-dl-"],
        titleHas: ["neural", "backprop", "pytorch", "convolution", "recurrent", "lstm", "activation", "optimiser", "optimizer", "dropout", "transfer learning", "fine-tun"],
      },
    ],
  },
  {
    id: "nlp",
    label: "NLP and transformers",
    keywords: ["nlp", "natural language processing", "natural language", "transformers", "transformer", "bert", "hugging face", "huggingface", "tokenization", "tokenisation", "embeddings", "text classification"],
    topics: [{ track: "ai-ml", prefixes: ["ai-nlp-"], titleHas: ["token", "embedding", "attention", "transformer", "bert", "decoding"] }],
  },
  {
    id: "llm-apps",
    label: "LLM apps, RAG and agents",
    keywords: [
      "llm",
      "llms",
      "large language models",
      "generative ai",
      "genai",
      "gen ai",
      "openai",
      "gpt",
      "claude",
      "gemini",
      "prompt engineering",
      "langchain",
      "llamaindex",
      "rag",
      "retrieval-augmented",
      "retrieval augmented",
      "vector database",
      "vector databases",
      "vector search",
      "ai agents",
      "agents",
      "agentic",
    ],
    topics: [
      { track: "ai-ml", prefixes: ["ai-llm-"], titleHas: ["llm", "prompt", "rag", "retrieval", "vector", "agent", "tool use", "hallucinat"] },
      { track: "python", prefixes: ["eco-llm-apps"] },
    ],
  },
  {
    id: "mlops",
    label: "MLOps and deployment",
    keywords: ["mlops", "model deployment", "deploying models", "model serving", "mlflow", "weights & biases", "wandb", "model monitoring", "data drift", "experiment tracking", "ml pipelines", "productionize", "productionise"],
    topics: [{ track: "ai-ml", prefixes: ["ai-ops-"], titleHas: ["serving", "deploy", "monitor", "drift", "experiment", "reproducib"] }],
  },
];

/** Asked for often, not taught here (yet). Shown honestly so the learner knows to find them elsewhere. */
export const JD_UNTAUGHT: JdUntaught[] = [
  { id: "sql", label: "Advanced SQL and data modelling", keywords: ["sql server", "oracle", "pl/sql", "t-sql", "stored procedures", "query optimization", "query optimisation", "data modeling", "data modelling", "database design"] },
  { id: "nosql", label: "NoSQL stores", keywords: ["nosql", "mongodb", "redis", "cassandra", "dynamodb", "elasticsearch"] },
  { id: "containers", label: "Kubernetes and orchestration", keywords: ["kubernetes", "k8s", "helm", "openshift"] },
  { id: "cloud", label: "Cloud platforms", keywords: ["aws", "azure", "gcp", "google cloud", "sagemaker", "vertex ai", "bedrock", "cloud"] },
  { id: "big-data", label: "Big data and pipelines", keywords: ["spark", "pyspark", "hadoop", "kafka", "airflow", "dbt", "databricks", "snowflake", "big data", "etl"] },
  { id: "git", label: "Git and version control", keywords: ["git", "github", "gitlab", "bitbucket", "version control"] },
  { id: "linux", label: "Linux and the shell", keywords: ["linux", "unix", "bash", "shell scripting"] },
  { id: "frontend", label: "Front-end web", keywords: ["javascript", "typescript", "react", "html", "css", "node.js", "nodejs", "next.js"] },
  { id: "other-languages", label: "Other languages", keywords: ["c#", "golang", "rust", "scala", "kotlin"] },
  { id: "bi", label: "BI and spreadsheets", keywords: ["tableau", "power bi", "powerbi", "excel", "looker"] },
];

/** Longest pasted text we read. Longer pastes are refused, not trimmed, so nothing is silently ignored. */
export const JD_MAX_CHARS = 12_000;

function escape(s: string): string {
  return s.replace(/[.*+?^${}()|[\]\\/]/g, "\\$&");
}

/** Whole-word, case-insensitive matcher for a phrase ("c++" and "ci/cd" included). */
function phraseRe(phrase: string): RegExp {
  return new RegExp(`(?<![a-z0-9+#])${escape(phrase.toLowerCase())}(?![a-z0-9+#])`, "i");
}

const RE_CACHE = new Map<string, RegExp>();
function matches(text: string, phrase: string): boolean {
  let re = RE_CACHE.get(phrase);
  if (!re) {
    re = phraseRe(phrase);
    RE_CACHE.set(phrase, re);
  }
  return re.test(text);
}

function normalise(text: string): string {
  return text.toLowerCase().replace(/[‐-―]/g, "-").replace(/\s+/g, " ");
}

/** Topics an area points at, in the order given (tracks in rule order, then roadmap order). */
export function topicsForArea(area: JdArea, topics: JdTopic[]): string[] {
  const out: string[] = [];
  const seen = new Set<string>();
  for (const rule of area.topics) {
    for (const t of topics) {
      if (t.track !== rule.track || seen.has(t.id)) continue;
      const title = t.title.toLowerCase();
      const hit = (rule.prefixes ?? []).some((p) => t.id.startsWith(p)) || (rule.titleHas ?? []).some((w) => title.includes(w));
      if (hit) {
        seen.add(t.id);
        out.push(t.id);
      }
    }
  }
  return out;
}

export interface JdMatch {
  id: string;
  label: string;
  /** The words from the text that matched, as written in the dictionary */
  hits: string[];
  topicIds: string[];
  skills: string[];
}

export interface JdAnalysis {
  areas: JdMatch[];
  /** Areas the text asks for whose track has no topics built yet */
  pending: { id: string; label: string; hits: string[] }[];
  untaught: { id: string; label: string; hits: string[] }[];
}

/**
 * Read a job description. Areas are ordered by how many of their words the text uses,
 * then by dictionary order. An area that matches but has nothing built yet goes to `pending`.
 */
export function analyzeJd(text: string, topics: JdTopic[]): JdAnalysis {
  const t = normalise(text);
  const scored: (JdMatch & { order: number })[] = [];
  const pending: JdAnalysis["pending"] = [];
  JD_AREAS.forEach((area, order) => {
    const hits = area.keywords.filter((k) => matches(t, k));
    if (hits.length === 0) return;
    const topicIds = topicsForArea(area, topics);
    const skills = area.skills ?? [];
    if (topicIds.length === 0 && skills.length === 0) pending.push({ id: area.id, label: area.label, hits });
    else scored.push({ id: area.id, label: area.label, hits, topicIds, skills, order });
  });
  scored.sort((a, b) => b.hits.length - a.hits.length || a.order - b.order);
  const untaught = JD_UNTAUGHT.flatMap((u) => {
    const hits = u.keywords.filter((k) => matches(t, k));
    return hits.length ? [{ id: u.id, label: u.label, hits }] : [];
  });
  return { areas: scored.map(({ order: _order, ...m }) => m), pending, untaught };
}

/** Topic ids for a plan over the chosen areas, without repeats, keeping area order. */
export function planTopicIds(areaIds: string[], topics: JdTopic[]): string[] {
  const out: string[] = [];
  const seen = new Set<string>();
  for (const id of areaIds) {
    const area = JD_AREAS.find((a) => a.id === id);
    if (!area) continue;
    for (const tid of topicsForArea(area, topics)) {
      if (!seen.has(tid)) {
        seen.add(tid);
        out.push(tid);
      }
    }
  }
  return out;
}

import { Challenge } from "@/types/learning";

export const AIML_CHALLENGES: Challenge[] = [
  {
    id: "aiml-numpy-zscore",
    track: "aiml-eng",
    moduleId: "aiml-numpy",
    order: 7,
    title: "Vectorized Feature Scaling (Z-Score) with NumPy",
    difficulty: "Beginner",
    estimatedMinutes: 12,
    tags: ["numpy", "vectorization", "broadcasting", "ml-preprocessing"],
    requiresNumpy: true,
    prompt: `In ML pipelines, writing Python \`for\` loops over dataset rows is 50–100x too slow. You must use **NumPy vectorization & broadcasting**.

Write \`standardize_features(X: np.ndarray) -> np.ndarray\`:
- \`X\` is a 2D NumPy array of shape \`(num_samples, num_features)\`.
- Compute the mean and standard deviation **per feature (down axis=0)**.
- Return \`(X - mean) / std\` as a \`float64\` NumPy array.
- **Zero-variance edge case:** If a feature column is constant (\`std == 0\`), leave its scaled values as \`0.0\` instead of producing \`NaN\` or \`inf\`!
- **Rule:** No Python \`for\` or \`while\` loops allowed (our AST watchdog checks!).`,
    whyItMatters:
      "Every AI/ML coding round checks whether you actually understand NumPy `axis=0` vs `axis=1`, broadcasting shapes, and `NaN` prevention.",
    conceptCard: {
      mentalModel:
        "`axis=0` collapses rows to give one value per column (shape `(n_features,)`). NumPy automatically broadcasts `(N, D) - (D,)` across every row!",
      modernSnippetTitle: "Safe division with np.where",
      modernSnippet: `import numpy as np

mean = X.mean(axis=0)
std = X.std(axis=0)
safe_std = np.where(std == 0, 1.0, std)
scaled = (X - mean) / safe_std`,
      commonPitfalls: [
        "Using `X.mean()` without `axis=0` computes a single scalar across the whole matrix instead of per-column means!",
        "Dividing by `std` when a feature column has identical values yields `0 / 0 = nan`, poisoning gradient descent.",
      ],
    },
    approaches: [
      {
        id: "broadcast-where",
        title: "`axis=0` stats + `np.where(std == 0, 1.0, std)` broadcasting",
        complexity: "O(N·D) C-speed vectorized",
        summary: "Compute column mean & std along `axis=0`, replace zero std with `1.0` so `(x - mean) / 1.0 == 0.0`.",
        isOptimal: true,
        feedback: "Textbook production ML! Fast, vectorized, and NaN-safe.",
      },
      {
        id: "python-loops",
        title: "Loop over columns and rows manually in Python",
        complexity: "O(N·D) slow Python bytecode",
        summary: "Use nested `for` loops to normalize each cell.",
        isOptimal: false,
        feedback: "Too slow for ML tensors—and blocked by our AST vectorization check!",
      },
    ],
    starterCode: `import numpy as np

def standardize_features(X: np.ndarray) -> np.ndarray:
    # TODO: Vectorized z-score per column (axis=0) without any Python loops
    pass
`,
    astRules: {
      checks: ["no_loops_in_numpy"],
      requiredFunctions: ["standardize_features"],
    },
    tests: [
      {
        id: "t1",
        name: "Standardizes 2D feature matrix along axis=0",
        description: "Each column gets mean ~0 and std ~1.",
        testCode: `import numpy as np
X = np.array([[10.0, 100.0], [20.0, 200.0], [30.0, 300.0]])
out = standardize_features(X)
assert isinstance(out, np.ndarray)
assert out.shape == (3, 2)
assert np.allclose(out.mean(axis=0), [0.0, 0.0], atol=1e-7)
assert np.allclose(out.std(axis=0), [1.0, 1.0], atol=1e-7)`,
      },
      {
        id: "t2",
        name: "Constant column yields 0.0 without NaN",
        description: "Zero-variance column must not become NaN.",
        testCode: `import numpy as np
X = np.array([[5.0, 1.0], [5.0, 3.0], [5.0, 5.0]])
out = standardize_features(X)
assert not np.isnan(out).any(), f"Found NaN in {out}"
assert np.allclose(out[:, 0], [0.0, 0.0, 0.0])`,
        failureHint: "Use `np.where(std == 0, 1.0, std)` before dividing `(X - mean) / safe_std`.",
      },
      {
        id: "t3",
        name: "Works on integer input arrays",
        description: "Converts integer inputs cleanly to float output.",
        isHidden: true,
        testCode: `import numpy as np
X = np.array([[1, 2], [3, 4]])
out = standardize_features(X)
assert np.allclose(out, [[-1.0, -1.0], [1.0, 1.0]])`,
      },
    ],
    hints: [
      "Convert or ensure float math via `X = np.asarray(X, dtype=np.float64)`.",
      "Compute `mean = X.mean(axis=0)` and `std = X.std(axis=0)`.",
      "Guard zero-std columns with `safe_std = np.where(std == 0, 1.0, std)` and return `(X - mean) / safe_std`.",
    ],
    referenceSolution: `import numpy as np

def standardize_features(X: np.ndarray) -> np.ndarray:
    X = np.asarray(X, dtype=np.float64)
    mean = X.mean(axis=0)
    std = X.std(axis=0)
    safe_std = np.where(std == 0, 1.0, std)
    return (X - mean) / safe_std
`,
    solutionExplanation:
      "When `std == 0`, every value in that column equals `mean`, so `X - mean` is `0`. Dividing `0` by `1.0` cleanly produces `0.0` with zero branches or NaNs.",
  },
  {
    id: "aiml-cosine-search",
    track: "aiml-eng",
    moduleId: "aiml-numpy",
    order: 8,
    title: "Top-K Cosine Semantic Search (Vector DB Core)",
    difficulty: "Intermediate",
    estimatedMinutes: 15,
    tags: ["numpy", "embeddings", "rag", "cosine-similarity"],
    requiresNumpy: true,
    prompt: `Every RAG system and vector database finds the closest document embeddings to a query vector using **Cosine Similarity**:
$$\\text{sim}(q, d) = \\frac{q \\cdot d}{\\|q\\| \\cdot \\|d\\|}$$

Write \`top_k_similar(query: np.ndarray, docs: np.ndarray, k: int = 3) -> list[tuple[int, float]]\`:
- \`query\`: 1D array of shape \`(D,)\`.
- \`docs\`: 2D array of shape \`(N, D)\` (N document embeddings).
- Compute cosine similarity between \`query\` and ALL \`N\` documents using vectorized NumPy (no Python loops!).
- Handle zero-norm vectors safely (if \`||q|| == 0\` or a doc vector has \`||d|| == 0\`, its similarity should be \`0.0\`, never \`NaN\`).
- Return the top \`k\` matches as \`[(doc_index, round(score, 6)), ...]\` sorted by similarity **descending** (tie-break smaller index first).`,
    whyItMatters:
      "Understanding vector norms, matrix-vector dot products (`docs @ query`), and similarity ranking is fundamental for RAG, recommenders, and semantic search.",
    conceptCard: {
      mentalModel:
        "`docs @ query` computes all N dot products in one BLAS call! Divide by `(doc_norms * q_norm + eps)` and use `np.argsort(-scores)[:k]`.",
      modernSnippetTitle: "Matrix-vector cosine similarity",
      modernSnippet: `dots = docs @ query
doc_norms = np.linalg.norm(docs, axis=1)
q_norm = np.linalg.norm(query)
denom = doc_norms * q_norm
scores = np.where(denom == 0, 0.0, dots / np.where(denom == 0, 1.0, denom))`,
      commonPitfalls: [
        "Using `np.linalg.norm(docs)` without `axis=1` computes one giant scalar norm instead of one norm per document!",
        "`np.argsort(scores)` sorts ascending—negate scores `np.argsort(-scores, kind='stable')` to get highest similarity first while keeping tie order!",
      ],
    },
    approaches: [
      {
        id: "matmul-argsort",
        title: "`docs @ query` matrix product + `axis=1` norms + `argsort(-scores)`",
        complexity: "O(N·D + N log N) vectorized",
        summary: "Compute all dot products at once, guard zero-norms, and take top-k indices.",
        isOptimal: true,
        feedback: "Exact core engine of a mini in-memory vector store!",
      },
      {
        id: "loop-dot",
        title: "Loop over each row of `docs` and compute `np.dot` one by one",
        complexity: "Slow Python loop",
        summary: "Iterate `for i, doc in enumerate(docs): ...`.",
        isOptimal: false,
        feedback: "Works functionally, but fails vectorization discipline and crawls when N = 100k documents.",
      },
    ],
    starterCode: `import numpy as np

def top_k_similar(query: np.ndarray, docs: np.ndarray, k: int = 3) -> list[tuple[int, float]]:
    # TODO: Vectorized cosine similarity without loops, returning top k (index, rounded_score)
    pass
`,
    astRules: {
      checks: ["no_loops_in_numpy"],
      requiredFunctions: ["top_k_similar"],
    },
    tests: [
      {
        id: "t1",
        name: "Finds exact and nearest embedding matches",
        description: "Ranks identical/aligned vectors highest.",
        testCode: `import numpy as np
q = np.array([1.0, 0.0, 0.0])
docs = np.array([
    [0.0, 1.0, 0.0],    # sim 0.0
    [2.0, 0.0, 0.0],    # sim 1.0
    [1.0, 1.0, 0.0],    # sim ~0.707107
    [-1.0, 0.0, 0.0],   # sim -1.0
])
res = top_k_similar(q, docs, k=2)
assert res == [(1, 1.0), (2, 0.707107)], f"Got {res}"`,
      },
      {
        id: "t2",
        name: "Zero-norm vectors return 0.0 without NaN",
        description: "Handles zero document vector safely.",
        testCode: `import numpy as np
q = np.array([1.0, 2.0])
docs = np.array([[0.0, 0.0], [1.0, 2.0]])
res = top_k_similar(q, docs, k=2)
assert res == [(1, 1.0), (0, 0.0)], f"Got {res}"`,
        failureHint: "Use `np.where(denom == 0, 0.0, ...)` so zero vectors get similarity 0.0 rather than NaN.",
      },
      {
        id: "t3",
        name: "Respects k > len(docs) and empty edge cases",
        description: "Caps output to available documents.",
        isHidden: true,
        testCode: `import numpy as np
q = np.array([1.0, 1.0])
docs = np.array([[1.0, 0.0]])
assert top_k_similar(q, docs, k=5) == [(0, 0.707107)]`,
      },
    ],
    hints: [
      "Cast `query = np.asarray(query, dtype=np.float64)` and `docs = np.asarray(docs, dtype=np.float64)`.",
      "Compute `dots = docs @ query`, `doc_norms = np.linalg.norm(docs, axis=1)`, and `q_norm = np.linalg.norm(query)`.",
      "Safely divide where `denom = doc_norms * q_norm` is nonzero, then `top_idx = np.argsort(-scores, kind='stable')[:k]` and build `[(int(i), round(float(scores[i]), 6)) for i in top_idx]` (Wait: AST rule checks `ast.For`—use `list(zip(top_idx.tolist(), np.round(scores[top_idx], 6).tolist()))` so there is ZERO `for` loop in your code!).",
    ],
    referenceSolution: `import numpy as np

def top_k_similar(query: np.ndarray, docs: np.ndarray, k: int = 3) -> list[tuple[int, float]]:
    if len(docs) == 0 or k <= 0:
        return []
    q = np.asarray(query, dtype=np.float64)
    D = np.asarray(docs, dtype=np.float64)
    dots = D @ q
    denom = np.linalg.norm(D, axis=1) * np.linalg.norm(q)
    scores = np.where(denom == 0, 0.0, dots / np.where(denom == 0, 1.0, denom))
    top_idx = np.argsort(-scores, kind="stable")[:k]
    rounded = np.round(scores[top_idx], 6)
    return list(zip(map(int, top_idx.tolist()), map(float, rounded.tolist())))
`,
    solutionExplanation:
      "`D @ q` computes all dot products in one vectorized call, `np.argsort(-scores, kind='stable')` preserves tie-break ordering, and `zip(map(...))` formats output cleanly without any Python loops.",
  },
  {
    id: "aiml-stable-softmax",
    track: "aiml-eng",
    moduleId: "aiml-numpy",
    order: 9,
    title: "Numerically Stable Batch Softmax",
    difficulty: "Intermediate",
    estimatedMinutes: 14,
    tags: ["numpy", "deep-learning", "numerical-stability", "broadcasting"],
    requiresNumpy: true,
    prompt: `Naive softmax $\\frac{e^{x_i}}{\\sum_j e^{x_j}}$ overflows to \`inf\` / \`NaN\` as soon as logits hit ~710 (very common in neural networks and LLM sampling!).

Write \`stable_softmax(logits: np.ndarray) -> np.ndarray\`:
- \`logits\` can be **1D** \`(C,)\` OR **2D** \`(B, C)\` (a batch of B predictions over C classes).
- Apply the **max-subtraction stability trick** along the last axis (\`axis=-1, keepdims=True\`):
  subtract \`np.max(logits, axis=-1, keepdims=True)\` before \`np.exp(...)\`.
- Normalize so each row (or 1D vector) sums to \`1.0\`.
- Must work for both 1D and 2D inputs without Python loops!`,
    whyItMatters:
      "Implementing numerically stable softmax from scratch is one of the most frequent ML Engineer live-coding questions at AI startups.",
    conceptCard: {
      mentalModel:
        "Adding/subtracting a constant $c$ to logits leaves softmax mathematically identical, while setting $c = \\max(x)$ guarantees exponents are $\\le 0$, so $e^{x-c} \\in (0, 1]$ never overflows!",
      modernSnippetTitle: "keepdims=True for 1D & 2D broadcasting",
      modernSnippet: `shifted = logits - np.max(logits, axis=-1, keepdims=True)
exps = np.exp(shifted)
probs = exps / np.sum(exps, axis=-1, keepdims=True)`,
      commonPitfalls: [
        "Omitting `keepdims=True` produces shape `(B,)` instead of `(B, 1)`, causing a `ValueError` broadcast mismatch against `(B, C)`!",
        "Hardcoding `axis=1` breaks 1D inputs; `axis=-1` handles BOTH 1D and 2D automatically!",
      ],
    },
    approaches: [
      {
        id: "axis-minus-1-keepdims",
        title: "`axis=-1, keepdims=True` max-shift + `np.exp`",
        complexity: "O(B·C) vectorized",
        summary: "Subtract row-wise max with `axis=-1, keepdims=True`, exponentiate, divide by row-wise sum.",
        isOptimal: true,
        feedback: "Universal across 1D vectors, 2D batches, and even 3D attention tensors!",
      },
      {
        id: "naive-exp",
        title: "Direct `np.exp(logits) / np.sum(np.exp(logits))`",
        complexity: "Overflows to NaN!",
        summary: "Skip subtracting max and sum globally.",
        isOptimal: false,
        feedback: "Fails completely on large logits like `[1000, 1001]` (`exp(1000)` = `inf` -> `inf/inf` = `nan`).",
      },
    ],
    starterCode: `import numpy as np

def stable_softmax(logits: np.ndarray) -> np.ndarray:
    # TODO: Implement numerically stable softmax for 1D or 2D logits
    pass
`,
    astRules: {
      checks: ["no_loops_in_numpy"],
      requiredFunctions: ["stable_softmax"],
    },
    tests: [
      {
        id: "t1",
        name: "Handles huge logits without overflow",
        description: "Logits around 1000 produce exact probabilities, not NaN.",
        testCode: `import numpy as np
out = stable_softmax(np.array([1000.0, 1001.0, 1000.0]))
assert not np.isnan(out).any()
assert np.allclose(out.sum(), 1.0)
assert out[1] > out[0] and np.isclose(out[0], out[2])`,
        failureHint: "Subtract `np.max(logits, axis=-1, keepdims=True)` before calling `np.exp`.",
      },
      {
        id: "t2",
        name: "Supports 2D batch matrix along each row",
        description: "Each row in (B, C) sums independently to 1.0.",
        testCode: `import numpy as np
batch = np.array([[1.0, 2.0, 3.0], [10.0, 10.0, 10.0]])
probs = stable_softmax(batch)
assert probs.shape == (2, 3)
assert np.allclose(probs.sum(axis=1), [1.0, 1.0])
assert np.allclose(probs[1], [1/3, 1/3, 1/3])`,
      },
    ],
    hints: [
      "Convert `x = np.asarray(logits, dtype=np.float64)` first.",
      "Subtract the row max before exponentiating: `shifted = x - np.max(x, axis=-1, keepdims=True)`.",
      "Compute `exps = np.exp(shifted)` and divide by `np.sum(exps, axis=-1, keepdims=True)` so both 1D and 2D inputs broadcast cleanly.",
    ],
    referenceSolution: `import numpy as np

def stable_softmax(logits: np.ndarray) -> np.ndarray:
    x = np.asarray(logits, dtype=np.float64)
    shifted = x - np.max(x, axis=-1, keepdims=True)
    exps = np.exp(shifted)
    return exps / np.sum(exps, axis=-1, keepdims=True)
`,
    solutionExplanation:
      "`axis=-1` targets the class dimension for both 1D `(C,)` and 2D `(B, C)` tensors, while `keepdims=True` keeps the shape broadcast-compatible.",
  },
  {
    id: "aiml-rag-chunker",
    track: "aiml-eng",
    moduleId: "aiml-llm-infra",
    order: 10,
    title: "RAG Text Chunker with Sliding Overlap",
    difficulty: "Beginner",
    estimatedMinutes: 12,
    tags: ["rag", "llm-pipelines", "sliding-window", "strings"],
    prompt: `In Retrieval-Augmented Generation (RAG), splitting documents cleanly without cutting context across boundaries requires **overlapping word chunks**.

Write \`chunk_text(text: str, chunk_size: int, overlap: int = 0) -> list[str]\`:
- Split \`text\` into whitespace-normalized words (\`text.split()\`).
- Validate: \`chunk_size > 0\` and \`0 <= overlap < chunk_size\` (else raise \`ValueError\`).
- Return empty list \`[]\` if there are no words.
- Step forward by \`stride = chunk_size - overlap\`, joining each slice \`words[i : i + chunk_size]\` with \`" "\`.
- **Important tail rule:** Stop once a chunk reaches the end of \`words\` so you don't emit redundant subset tail chunks (e.g. for 5 words with \`chunk_size=3, overlap=1\`: chunks are indices \`[0:3]\`, \`[2:5]\` — done! Do NOT emit \`[4:5]\` because word 4 was already included at the end of \`[2:5]\`).`,
    whyItMatters:
      "Every RAG ingestion pipeline (LangChain/LlamaIndex text splitters) relies on exact stride + tail boundary logic without infinite loops or redundant fragments.",
    conceptCard: {
      mentalModel:
        "Stride = `chunk_size - overlap`. Check `if i + chunk_size >= len(words): break` right after appending the chunk that hit the end!",
      modernSnippetTitle: "Overlap stride with tail stop",
      modernSnippet: `step = chunk_size - overlap
for i in range(0, len(words), step):
    chunks.append(" ".join(words[i : i + chunk_size]))
    if i + chunk_size >= len(words):
        break`,
      commonPitfalls: [
        "Allowing `overlap >= chunk_size` makes `step <= 0` -> infinite loop or `ValueError` in `range()`.",
        "Forgetting `if i + chunk_size >= len(words): break` adds tiny duplicate trailing chunks already covered by the previous chunk.",
      ],
    },
    approaches: [
      {
        id: "stride-with-break",
        title: "`range(0, len(words), chunk_size - overlap)` + break when reaching end",
        complexity: "O(W) time & space",
        summary: "Step by `chunk_size - overlap`, slice `[i:i+chunk_size]`, and break once `i + chunk_size >= len(words)`.",
        isOptimal: true,
        feedback: "Clean, O(W), and avoids redundant micro-chunks at the tail.",
      },
      {
        id: "unbounded-range",
        title: "Just loop `range(0, len(words), step)` without checking end",
        complexity: "Emits redundant tail fragments",
        summary: "Append every slice until `i >= len(words)`.",
        isOptimal: false,
        feedback: "Emits extra tiny tail chunks whose tokens were already fully covered by the previous overlapping chunk!",
      },
    ],
    starterCode: `def chunk_text(text: str, chunk_size: int, overlap: int = 0) -> list[str]:
    # TODO: Validate params, split words, and slice overlapping chunks cleanly
    pass
`,
    astRules: {
      requiredFunctions: ["chunk_text"],
    },
    tests: [
      {
        id: "t1",
        name: "Overlapping chunks without redundant tail",
        description: "5 words, chunk_size=3, overlap=1 produces 2 chunks.",
        testCode: `res = chunk_text("one two three four five", chunk_size=3, overlap=1)
assert res == ["one two three", "three four five"], f"Got {res}"`,
        failureHint: "Break out of the loop as soon as `i + chunk_size >= len(words)`.",
      },
      {
        id: "t2",
        name: "Short text smaller than chunk_size",
        description: "Returns single chunk containing all words.",
        testCode: `assert chunk_text("  hello   world ", chunk_size=5, overlap=2) == ["hello world"]
assert chunk_text("   ", chunk_size=3, overlap=1) == []`,
      },
      {
        id: "t3",
        name: "Rejects invalid chunk_size or overlap >= chunk_size",
        description: "Raises ValueError on bad bounds.",
        isHidden: true,
        testCode: `for bad in [(0, 0), (3, 3), (3, -1), (3, 5)]:
    try:
        chunk_text("a b c d", *bad)
        assert False, f"Expected ValueError for {bad}"
    except ValueError:
        pass`,
      },
    ],
    hints: [
      "First check `if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size: raise ValueError(...)`.",
      "Get `words = text.split()`. If `not words: return []`.",
      "Loop `for i in range(0, len(words), chunk_size - overlap):`, append `' '.join(words[i:i + chunk_size])`, and `if i + chunk_size >= len(words): break`.",
    ],
    referenceSolution: `def chunk_text(text: str, chunk_size: int, overlap: int = 0) -> list[str]:
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap")
    words = text.split()
    if not words:
        return []
    step = chunk_size - overlap
    chunks = []
    for i in range(0, len(words), step):
        chunks.append(" ".join(words[i : i + chunk_size]))
        if i + chunk_size >= len(words):
            break
    return chunks
`,
    solutionExplanation:
      "Stepping by `chunk_size - overlap` and breaking once `i + chunk_size >= len(words)` ensures full coverage with zero redundant trailing fragments.",
  },
  {
    id: "aiml-llm-json-guard",
    track: "aiml-eng",
    moduleId: "aiml-llm-infra",
    order: 11,
    title: "LLM Structured JSON Output Guard",
    difficulty: "Intermediate",
    estimatedMinutes: 15,
    tags: ["llm-engineering", "json", "regex", "validation"],
    prompt: `LLMs often return JSON wrapped in markdown fences or extra chatter like:
\`"Sure! Here is the JSON:\\n\\\`\\\`\\\`json\\n{\\"intent\\": \\"refund\\", \\"confidence\\": 0.92, \\"tags\\": [\\"billing\\"]}\\n\\\`\\\`\\\`"\`

Write \`parse_agent_response(raw_text: str) -> dict\`:
- Extract and parse the JSON object from \`raw_text\` (handle leading/trailing prose or \`\`\`json fences).
- Validate the parsed object is a \`dict\` matching this exact schema (else raise \`ValueError\`):
  - \`"intent"\`: non-empty \`str\` (strip whitespace).
  - \`"confidence"\`: \`int\` or \`float\` (NOT \`bool\`!) between \`0.0\` and \`1.0\` inclusive (return as \`float\`).
  - \`"tags"\`: \`list\` of strings (must be a list, every item a \`str\`, default empty? No, key must exist and be \`list[str]\`).
- Return normalized \`{"intent": str, "confidence": float, "tags": list[str]}\`.`,
    whyItMatters:
      "Production AI agents break constantly when LLM outputs violate schemas—building resilient extraction + validation guards is a must-have AI engineering skill.",
    conceptCard: {
      mentalModel:
        "Locate the outermost `{ ... }` JSON block (or strip fences), run `json.loads`, then strictly verify types & value ranges.",
      modernSnippetTitle: "Extracting JSON object cleanly",
      modernSnippet: `start = raw_text.find("{")
end = raw_text.rfind("}")
if start == -1 or end == -1 or end < start:
    raise ValueError("No JSON object found")
data = json.loads(raw_text[start : end + 1])`,
      commonPitfalls: [
        "Just calling `.strip('```json')` fails when the model adds prose like `'Here is the answer:'` before the fence.",
        "Forgetting `isinstance(conf, bool)` lets `confidence: true` pass as `1.0` in Python!",
      ],
    },
    approaches: [
      {
        id: "brace-slice-validate",
        title: "Slice outermost `{...}` -> `json.loads` -> strict schema checks",
        complexity: "O(N) time",
        summary: "Find first `{` and last `}`, parse JSON, verify dict structure, types, and bounds.",
        isOptimal: true,
        feedback: "Simple, reliable, and immune to markdown fences or conversational preambles!",
      },
      {
        id: "raw-loads",
        title: "Call `json.loads(raw_text)` directly",
        complexity: "Fails on markdown fences",
        summary: "Assume LLM returned pure JSON.",
        isOptimal: false,
        feedback: "LLMs frequently prepend text or ```json fences, crashing `json.loads`.",
      },
    ],
    starterCode: `import json

def parse_agent_response(raw_text: str) -> dict:
    # TODO: Extract JSON object from raw LLM reply and validate schema
    pass
`,
    astRules: {
      requiredFunctions: ["parse_agent_response"],
    },
    tests: [
      {
        id: "t1",
        name: "Parses fenced JSON with surrounding prose",
        description: "Extracts JSON out of ```json markdown block.",
        testCode: `raw = """Sure! Here is the classification:
\`\`\`json
{"intent": "  cancel_order ", "confidence": 0.95, "tags": ["urgent", "billing"]}
\`\`\`
Hope that helps!"""
out = parse_agent_response(raw)
assert out == {"intent": "cancel_order", "confidence": 0.95, "tags": ["urgent", "billing"]}`,
      },
      {
        id: "t2",
        name: "Rejects invalid schema, bad confidence, or booleans",
        description: "Raises ValueError when fields violate schema.",
        testCode: `bad_samples = [
    "No json here",
    '{"intent": "", "confidence": 0.5, "tags": []}',
    '{"intent": "ok", "confidence": 1.5, "tags": []}',
    '{"intent": "ok", "confidence": true, "tags": []}',
    '{"intent": "ok", "confidence": 0.8, "tags": [123]}',
]
for sample in bad_samples:
    try:
        parse_agent_response(sample)
        assert False, f"Should have rejected: {sample}"
    except ValueError:
        pass`,
        failureHint: "Catch `json.JSONDecodeError` and re-raise as `ValueError`, and check `isinstance(conf, bool)`!",
      },
    ],
    hints: [
      "Find `start = raw_text.find('{')` and `end = raw_text.rfind('}')`. If missing, raise `ValueError`.",
      "Wrap `json.loads(raw_text[start:end+1])` in `try/except json.JSONDecodeError as e: raise ValueError(...) from e`.",
      "Validate `isinstance(data, dict)`, `intent` (non-empty `str`), `confidence` (`isinstance(c, (int, float)) and not isinstance(c, bool) and 0 <= c <= 1`), and `tags` (`isinstance(tags, list) and all(isinstance(t, str) for t in tags)`).",
    ],
    referenceSolution: `import json

def parse_agent_response(raw_text: str) -> dict:
    if not isinstance(raw_text, str):
        raise ValueError("Input must be a string")
    start = raw_text.find("{")
    end = raw_text.rfind("}")
    if start == -1 or end == -1 or end < start:
        raise ValueError("No JSON object found")
    try:
        data = json.loads(raw_text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise ValueError("Malformed JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Expected JSON object")

    intent = data.get("intent")
    if not isinstance(intent, str) or not intent.strip():
        raise ValueError("Invalid intent")

    conf = data.get("confidence")
    if isinstance(conf, bool) or not isinstance(conf, (int, float)) or not (0.0 <= float(conf) <= 1.0):
        raise ValueError("Invalid confidence")

    tags = data.get("tags")
    if not isinstance(tags, list) or not all(isinstance(t, str) for t in tags):
        raise ValueError("Invalid tags")

    return {
        "intent": intent.strip(),
        "confidence": float(conf),
        "tags": list(tags),
    }
`,
    solutionExplanation:
      "Extracting from `{` to `}` strips markdown noise, and explicit type/range validation mirrors what Pydantic does under the hood.",
  },
  {
    id: "aiml-rate-limiter",
    track: "aiml-eng",
    moduleId: "aiml-llm-infra",
    order: 12,
    title: "Sliding-Window API Rate Limiter (LLM Quota Guard)",
    difficulty: "Job-Ready",
    estimatedMinutes: 16,
    tags: ["oop", "deque", "sliding-window", "system-design"],
    prompt: `Every LLM API enforces strict Requests-Per-Minute (RPM) limits. Build a per-user **Sliding-Window Rate Limiter** class:

\`RateLimiter(max_requests: int, window_seconds: float)\`
- Raise \`ValueError\` if \`max_requests <= 0\` or \`window_seconds <= 0\`.
- \`allow(user_id: str, timestamp: float) -> bool\`:
  - Consider requests within the sliding window \`(timestamp - window_seconds, timestamp]\`.
  - Any recorded request with \`t <= timestamp - window_seconds\` has expired and should be evicted!
  - If the user currently has fewer than \`max_requests\` active requests in the window, record \`timestamp\` and return \`True\`.
  - Otherwise, do NOT record this rejected request and return \`False\`.
- \`remaining(user_id: str, timestamp: float) -> int\`:
  - Evict expired requests at \`timestamp\` and return how many requests remain available.`,
    whyItMatters:
      "Combines OOP state + `collections.deque` + sliding window eviction—one of the highest-signal backend & AI platform interview problems.",
    conceptCard: {
      mentalModel:
        "Maintain a `collections.deque` of timestamps per `user_id`. Before checking count, `popleft()` all timestamps `<= timestamp - window_seconds`!",
      modernSnippetTitle: "O(1) amortized eviction with deque",
      modernSnippet: `from collections import defaultdict, deque

buckets = defaultdict(deque)
q = buckets[user_id]
cutoff = timestamp - window_seconds
while q and q[0] <= cutoff:
    q.popleft()`,
      commonPitfalls: [
        "Using `list.pop(0)` takes O(N) time; `deque.popleft()` is O(1).",
        "Recording rejected requests into the deque unfairly blocks the user longer!",
      ],
    },
    approaches: [
      {
        id: "defaultdict-deque",
        title: "`defaultdict(deque)` per user with `popleft()` eviction",
        complexity: "O(1) amortized per call",
        summary: "Store sorted timestamps per user in a deque and pop expired entries from the left.",
        isOptimal: true,
        feedback: "Optimal! Clean, memory-bounded, and O(1) amortized.",
      },
      {
        id: "filter-list-every-call",
        title: "Rebuild list with comprehension `[t for t in history if t > cutoff]`",
        complexity: "O(R) every call",
        summary: "Scan the entire history list on every `allow` call.",
        isOptimal: false,
        feedback: "Works for small limits, but `deque.popleft()` avoids scanning already-valid timestamps.",
      },
    ],
    starterCode: `from collections import defaultdict, deque

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        # TODO: Validate args and initialize per-user deques
        pass

    def allow(self, user_id: str, timestamp: float) -> bool:
        pass

    def remaining(self, user_id: str, timestamp: float) -> int:
        pass
`,
    astRules: {
      requiredClasses: {
        RateLimiter: ["__init__", "allow", "remaining"],
      },
    },
    tests: [
      {
        id: "t1",
        name: "Enforces quota and rejects excess calls without recording them",
        description: "Allows 2 calls in window, rejects 3rd, and allows after expiry.",
        testCode: `rl = RateLimiter(max_requests=2, window_seconds=10.0)
assert rl.allow("u1", 1.0) is True
assert rl.allow("u1", 4.0) is True
assert rl.remaining("u1", 4.0) == 0
assert rl.allow("u1", 5.0) is False
# At t=11.0, request at t=1.0 expired (1.0 <= 11.0 - 10.0)
assert rl.allow("u1", 11.0) is True`,
        failureHint: "Make sure `cutoff = timestamp - window_seconds` evicts timestamps where `q[0] <= cutoff`, and do NOT append when returning `False`.",
      },
      {
        id: "t2",
        name: "Isolates quotas across different users",
        description: "User u2 has independent quota from u1.",
        testCode: `rl = RateLimiter(max_requests=1, window_seconds=5.0)
assert rl.allow("a", 1.0) is True
assert rl.allow("a", 2.0) is False
assert rl.allow("b", 2.0) is True
assert rl.remaining("b", 2.0) == 0`,
      },
      {
        id: "t3",
        name: "Validates constructor arguments",
        description: "Rejects non-positive limits.",
        isHidden: true,
        testCode: `try:
    RateLimiter(0, 10)
    assert False
except ValueError:
    pass`,
      },
    ],
    hints: [
      "Write a private helper `self._prune(self, user_id: str, timestamp: float) -> deque` that pops from `q` while `q and q[0] <= timestamp - self.window_seconds`.",
      "Both `allow` and `remaining` call `q = self._prune(user_id, timestamp)` first!",
      "In `allow`, if `len(q) < self.max_requests`: `q.append(timestamp); return True`, else `return False`.",
    ],
    referenceSolution: `from collections import defaultdict, deque

class RateLimiter:
    def __init__(self, max_requests: int, window_seconds: float):
        if max_requests <= 0 or window_seconds <= 0:
            raise ValueError("max_requests and window_seconds must be positive")
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def _prune(self, user_id: str, timestamp: float) -> deque[float]:
        q = self._buckets[user_id]
        cutoff = timestamp - self.window_seconds
        while q and q[0] <= cutoff:
            q.popleft()
        return q

    def allow(self, user_id: str, timestamp: float) -> bool:
        q = self._prune(user_id, timestamp)
        if len(q) < self.max_requests:
            q.append(timestamp)
            return True
        return False

    def remaining(self, user_id: str, timestamp: float) -> int:
        q = self._prune(user_id, timestamp)
        return max(0, self.max_requests - len(q))
`,
    solutionExplanation:
      "Sharing a single `_prune` helper keeps `allow` and `remaining` completely consistent, while `deque.popleft()` keeps evictions O(1) amortized.",
  },
];

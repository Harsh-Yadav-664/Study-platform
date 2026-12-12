import { Challenge } from "@/types/learning";

export const LOGIC_CHALLENGES: Challenge[] = [
  {
    id: "logic-transaction-pair",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 13,
    title: "Transaction Audit Pair Finder (Hash Lookup)",
    difficulty: "Beginner",
    estimatedMinutes: 10,
    tags: ["hash-map", "O(n)", "arrays", "interview-foundation"],
    prompt: `A payment audit tool needs to find two **distinct** transaction indices \`(i, j)\` with \`i < j\` whose amounts sum to a target refund amount \`target\`.

Write \`find_matching_pair(amounts: list[int], target: int) -> tuple[int, int] | None\`:
- Return the first valid pair \`(i, j)\` in left-to-right scan order (as soon as a second index \`j\` pairs with an earlier index \`i\`).
- Return \`None\` if no pair exists.
- Must run in **O(n) time** using a dictionary—avoid nested O(n²) loops!`,
    whyItMatters:
      "This teaches the #1 algorithmic instinct in software engineering: replacing an inner scan with an O(1) hash map lookup (`needed = target - x`).",
    conceptCard: {
      mentalModel:
        "At index `j` with value `x`, you don't need to look ahead—just ask: 'Have I already seen `target - x` at an earlier index?'",
      modernSnippetTitle: "Single-pass complement map",
      modernSnippet: `seen: dict[int, int] = {}
for idx, val in enumerate(amounts):
    need = target - val
    if need in seen:
        return (seen[need], idx)
    if val not in seen:
        seen[val] = idx`,
      commonPitfalls: [
        "Building the full map first and failing when `target == 2 * x` (reusing the same index twice!).",
        "Writing nested `for i ... for j ...` loops which time out on 100,000 transactions.",
      ],
    },
    approaches: [
      {
        id: "one-pass-hashmap",
        title: "Single-pass dictionary storing `value -> earliest index`",
        complexity: "O(N) time, O(N) space",
        summary: "Check `target - val in seen` before inserting `val` so an element never pairs with itself.",
        isOptimal: true,
        feedback: "Optimal O(N)! Clean and immune to reusing the same index twice.",
      },
      {
        id: "nested-bruteforce",
        title: "Nested loop checking every `(i, j)` pair",
        complexity: "O(N²) time",
        summary: "Loop `i` from `0..n` and `j` from `i+1..n`.",
        isOptimal: false,
        feedback: "Correct on tiny arrays, too slow in real data & interviews. Try trading memory for a dictionary lookup!",
      },
    ],
    starterCode: `def find_matching_pair(amounts: list[int], target: int) -> tuple[int, int] | None:
    # TODO: Single-pass O(n) lookup using a dictionary
    pass
`,
    astRules: {
      checks: ["warn_nested_loops"],
      requiredFunctions: ["find_matching_pair"],
    },
    tests: [
      {
        id: "t1",
        name: "Finds matching pair including negatives",
        description: "Works with positive and negative amounts.",
        testCode: `assert find_matching_pair([120, 45, 80, 55], 100) == (1, 3)
assert find_matching_pair([-10, 25, 40, 15], 30) == (0, 2)`,
      },
      {
        id: "t2",
        name: "Does not reuse same index on half-target",
        description: "[5, 2, 9] with target 10 must return None, not (0, 0).",
        testCode: `assert find_matching_pair([5, 2, 9], 10) is None
assert find_matching_pair([5, 5, 1], 10) == (0, 1)`,
        failureHint: "Check `if need in seen:` BEFORE adding the current `val` to `seen`.",
      },
    ],
    hints: [
      "Create `seen = {}` mapping amount -> index.",
      "Inside `for j, val in enumerate(amounts):`, check `need = target - val`. If `need in seen`, return `(seen[need], j)`.",
      "Otherwise store `seen.setdefault(val, j)` so the earliest index is preserved.",
    ],
    referenceSolution: `def find_matching_pair(amounts: list[int], target: int) -> tuple[int, int] | None:
    seen: dict[int, int] = {}
    for j, val in enumerate(amounts):
        need = target - val
        if need in seen:
            return (seen[need], j)
        seen.setdefault(val, j)
    return None
`,
    solutionExplanation:
      "Checking `need in seen` before inserting `val` guarantees two distinct indices `i < j` in one linear pass.",
  },
  {
    id: "logic-sliding-window-throughput",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 14,
    title: "Peak Token Burst Window (Sliding Window)",
    difficulty: "Beginner",
    estimatedMinutes: 12,
    tags: ["sliding-window", "streaming", "O(n)"],
    prompt: `You monitor an AI inference server's tokens-per-second log \`tps: list[int]\`. Find the **maximum average tokens/sec** over any contiguous window of length \`k\`.

Write \`max_window_average(tps: list[int], k: int) -> float\`:
- Raise \`ValueError\` if \`k <= 0\` or \`k > len(tps)\`.
- Maintain a running window sum in **O(n) time**: add the entering element, subtract the leaving element—don't re-sum \`sum(tps[i:i+k])\` on every step!
- Return the maximum average rounded to 4 decimal places.`,
    whyItMatters:
      "Sliding windows let you compute rolling latency, rate spikes, and signal averages over millions of telemetry points in O(n).",
    conceptCard: {
      mentalModel:
        "Instead of recalculating a whole slice sum from scratch, update `window_sum += tps[i] - tps[i - k]` in O(1) per step!",
      modernSnippetTitle: "Fixed-size sliding window sum",
      modernSnippet: `win = sum(nums[:k])
best = win
for i in range(k, len(nums)):
    win += nums[i] - nums[i - k]
    best = max(best, win)`,
      commonPitfalls: [
        "Calling `sum(tps[i:i+k])` inside a loop quietly degrades O(N) into O(N·k).",
        "Initializing `best = 0` fails if all numbers in `tps` are negative!",
      ],
    },
    approaches: [
      {
        id: "running-sum",
        title: "Initialize first `k` sum, then slide `+ entering - leaving`",
        complexity: "O(N) time, O(1) space",
        summary: "Compute initial sum of `tps[:k]`, slide across `range(k, len(tps))`, track `max_sum`.",
        isOptimal: true,
        feedback: "O(N) time and O(1) space—clean and rock-solid!",
      },
      {
        id: "slice-sum-loop",
        title: "Call `sum(tps[i:i+k])` at every position",
        complexity: "O(N·k) time",
        summary: "Slice and re-sum k elements on each shift.",
        isOptimal: false,
        feedback: "Redundant work on large `k`—slide the delta instead!",
      },
    ],
    starterCode: `def max_window_average(tps: list[int], k: int) -> float:
    # TODO: O(n) sliding window maximum average
    pass
`,
    astRules: {
      requiredFunctions: ["max_window_average"],
    },
    tests: [
      {
        id: "t1",
        name: "Finds peak contiguous average",
        description: "Identifies max sum window and divides by k.",
        testCode: `assert max_window_average([10, 50, 20, 40, 5], 2) == 35.0
assert max_window_average([1, 12, -5, -6, 50, 3], 4) == 12.75`,
      },
      {
        id: "t2",
        name: "Handles all-negative values & invalid k",
        description: "Does not falsely return 0 on negative inputs; validates k.",
        isHidden: true,
        testCode: `assert max_window_average([-5, -2, -8], 2) == -3.5
try:
    max_window_average([1, 2], 5)
    assert False
except ValueError:
    pass`,
      },
    ],
    hints: [
      "Validate `if k <= 0 or k > len(tps): raise ValueError(...)`.",
      "Set `window_sum = sum(tps[:k])` and `best_sum = window_sum`.",
      "Loop `for i in range(k, len(tps)): window_sum += tps[i] - tps[i - k]; best_sum = max(best_sum, window_sum)` and return `round(best_sum / k, 4)`.",
    ],
    referenceSolution: `def max_window_average(tps: list[int], k: int) -> float:
    if k <= 0 or k > len(tps):
        raise ValueError("Invalid window size k")
    window_sum = sum(tps[:k])
    best_sum = window_sum
    for i in range(k, len(tps)):
        window_sum += tps[i] - tps[i - k]
        if window_sum > best_sum:
            best_sum = window_sum
    return round(best_sum / k, 4)
`,
    solutionExplanation:
      "Initializing `best_sum = window_sum` avoids the negative-number zero trap, and adding/subtracting 1 element per step keeps total work strictly O(n).",
  },
  {
    id: "logic-merge-gpu-intervals",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 15,
    title: "GPU Cluster Busy-Interval Merger",
    difficulty: "Intermediate",
    estimatedMinutes: 14,
    tags: ["intervals", "sorting", "greedy", "scheduling"],
    prompt: `A cluster scheduler logs GPU reservation intervals \`[(start, end), ...]\` in arbitrary order. Merge all overlapping or touching intervals (e.g., \`(1, 5)\` and \`(5, 8)\` merge into \`(1, 8)\`).

Write \`merge_reservations(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]\`:
- Handle empty list \`[]\` cleanly -> return \`[]\`.
- Do NOT mutate the caller's list!
- Return sorted non-overlapping merged tuples \`[(start, end), ...]\`.`,
    whyItMatters:
      "Interval sorting & merging unlocks calendar availability, billing windows, time-series gap detection, and scheduling systems.",
    conceptCard: {
      mentalModel:
        "Sort intervals by start time first. Once sorted, a new interval can ONLY overlap the very last merged interval!",
      modernSnippetTitle: "Sort by start + greedy merge",
      modernSnippet: `ordered = sorted(intervals, key=lambda iv: (iv[0], iv[1]))
merged = [ordered[0]]
for start, end in ordered[1:]:
    prev_start, prev_end = merged[-1]
    if start <= prev_end:
        merged[-1] = (prev_start, max(prev_end, end))
    else:
        merged.append((start, end))`,
      commonPitfalls: [
        "Updating `merged[-1] = (prev_start, end)` instead of `max(prev_end, end)` shrinks an interval when a nested interval like `(2, 4)` follows `(1, 10)`!",
        "Forgetting to sort first.",
      ],
    },
    approaches: [
      {
        id: "sort-and-merge",
        title: "`sorted()` by start time -> single linear merge pass",
        complexity: "O(N log N) time",
        summary: "Sort a fresh copy, keep `merged[-1]`, extend `max(prev_end, end)` on overlap.",
        isOptimal: true,
        feedback: "Classic optimal interval pattern!",
      },
      {
        id: "pairwise-merge",
        title: "Repeatedly scan and merge overlapping pairs until stable",
        complexity: "O(N²) time",
        summary: "Compare all pairs in nested loops.",
        isOptimal: false,
        feedback: "Sorting once drops complexity from O(N²) down to O(N log N).",
      },
    ],
    starterCode: `def merge_reservations(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    # TODO: Sort without mutating input and merge overlapping/touching intervals
    pass
`,
    astRules: {
      requiredFunctions: ["merge_reservations"],
    },
    tests: [
      {
        id: "t1",
        name: "Merges unsorted overlapping and touching intervals",
        description: "Correctly combines touching and nested spans.",
        testCode: `raw = [(8, 10), (1, 5), (5, 7), (2, 4), (15, 18)]
snapshot = list(raw)
assert merge_reservations(raw) == [(1, 7), (8, 10), (15, 18)]
assert raw == snapshot, "Input list was mutated!"`,
        failureHint: "Use `max(prev_end, end)` when merging nested intervals like `(2, 4)` into `(1, 5)`!",
      },
      {
        id: "t2",
        name: "Handles empty and single interval",
        description: "Edge cases return cleanly.",
        isHidden: true,
        testCode: `assert merge_reservations([]) == []
assert merge_reservations([(3, 9)]) == [(3, 9)]`,
      },
    ],
    hints: [
      "If `not intervals: return []`.",
      "Sort into a new list: `ordered = sorted(intervals, key=lambda x: (x[0], x[1]))`.",
      "Check `if start <= merged[-1][1]: merged[-1] = (merged[-1][0], max(merged[-1][1], end))`.",
    ],
    referenceSolution: `def merge_reservations(intervals: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not intervals:
        return []
    ordered = sorted(intervals, key=lambda x: (x[0], x[1]))
    merged: list[tuple[int, int]] = [ordered[0]]
    for start, end in ordered[1:]:
        prev_start, prev_end = merged[-1]
        if start <= prev_end:
            merged[-1] = (prev_start, max(prev_end, end))
        else:
            merged.append((start, end))
    return merged
`,
    solutionExplanation:
      "Sorting by start guarantees you only ever compare against `merged[-1]`, and taking `max(prev_end, end)` preserves wide enclosing intervals.",
  },
  {
    id: "logic-lru-cache",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 16,
    title: "LRU Inference Cache (Systems + DSA)",
    difficulty: "Job-Ready",
    estimatedMinutes: 18,
    tags: ["lru-cache", "OrderedDict", "oop", "O(1)"],
    prompt: `Repeated LLM prompts waste huge latency and tokens. Build an **O(1) Least-Recently-Used (LRU) Cache**:

\`PromptCache(capacity: int)\`
- Raise \`ValueError\` if \`capacity <= 0\`.
- \`get(key: str)\`: Return cached value if present and mark it as **most recently used**; otherwise return \`None\`.
- \`put(key: str, value) -> None\`: Insert or update \`key\` and mark it **most recently used**. If inserting a new key exceeds \`capacity\`, evict the **least recently used** key!
- Bonus practical check: Python's \`collections.OrderedDict\` gives you \`move_to_end(key)\` and \`popitem(last=False)\` in O(1)—knowing standard library superpowers is huge in real Python engineering!`,
    whyItMatters:
      "LRU Cache is a top-5 engineering interview classic AND a real performance tool used everywhere in AI caching & web backends.",
    conceptCard: {
      mentalModel:
        "`OrderedDict` tracks insertion/access order like a built-in doubly linked list + hash map: `move_to_end(key)` promotes to MRU, `popitem(last=False)` evicts LRU!",
      modernSnippetTitle: "O(1) OrderedDict LRU primitives",
      modernSnippet: `from collections import OrderedDict

cache = OrderedDict()
cache[k] = v
cache.move_to_end(k)       # Mark most recent
evicted = cache.popitem(last=False)  # Evict oldest`,
      commonPitfalls: [
        "Forgetting to mark a key as recently used inside `get(key)` OR on an overwrite `put(existing_key, new_val)`!",
        "Evicting on `put` when updating an *existing* key even though total key count hasn't grown.",
      ],
    },
    approaches: [
      {
        id: "ordered-dict",
        title: "`collections.OrderedDict` with `move_to_end` & `popitem(last=False)`",
        complexity: "O(1) get & put",
        summary: "Leverage Python's C-optimized OrderedDict to track recency cleanly.",
        isOptimal: true,
        feedback: "Idiomatic Python! Shows you know both LRU mechanics and the standard library.",
      },
      {
        id: "list-tracking",
        title: "Store keys in a plain list and `.remove(k)` on every access",
        complexity: "O(capacity) per call",
        summary: "Maintain key order with a Python list.",
        isOptimal: false,
        feedback: "`list.remove(k)` takes O(N) time—use `OrderedDict` (or a doubly linked list) for true O(1).",
      },
    ],
    starterCode: `from collections import OrderedDict

class PromptCache:
    def __init__(self, capacity: int):
        # TODO: Initialize OrderedDict and capacity validation
        pass

    def get(self, key: str):
        pass

    def put(self, key: str, value) -> None:
        pass
`,
    astRules: {
      requiredClasses: {
        PromptCache: ["__init__", "get", "put"],
      },
    },
    tests: [
      {
        id: "t1",
        name: "Evicts least recently used after get() refreshes recency",
        description: "get('a') protects 'a' so 'b' is evicted instead.",
        testCode: `c = PromptCache(2)
c.put("a", "resp_a")
c.put("b", "resp_b")
assert c.get("a") == "resp_a"  # 'a' is now MRU, 'b' is LRU
c.put("c", "resp_c")           # should evict 'b'
assert c.get("b") is None
assert c.get("a") == "resp_a"
assert c.get("c") == "resp_c"`,
        failureHint: "Did you call `self._store.move_to_end(key)` inside `get()`?",
      },
      {
        id: "t2",
        name: "Updating existing key does not trigger false eviction",
        description: "Overwrite keeps capacity accurate and updates recency.",
        testCode: `c = PromptCache(2)
c.put("a", 1)
c.put("b", 2)
c.put("a", 10)  # 'a' updated & becomes MRU
c.put("c", 3)   # evicts 'b', keeps 'a'
assert c.get("a") == 10 and c.get("b") is None and c.get("c") == 3`,
      },
    ],
    hints: [
      "In `__init__`, validate `if capacity <= 0: raise ValueError(...)` and create `self._store = OrderedDict()`.",
      "In `get(key)`: if `key not in self._store: return None`. Call `self._store.move_to_end(key)` and return `self._store[key]`.",
      "In `put(key, val)`: set `self._store[key] = val`, call `self._store.move_to_end(key)`, and `if len(self._store) > self.capacity: self._store.popitem(last=False)`.",
    ],
    referenceSolution: `from collections import OrderedDict

class PromptCache:
    def __init__(self, capacity: int):
        if capacity <= 0:
            raise ValueError("Capacity must be positive")
        self.capacity = capacity
        self._store: OrderedDict[str, object] = OrderedDict()

    def get(self, key: str):
        if key not in self._store:
            return None
        self._store.move_to_end(key)
        return self._store[key]

    def put(self, key: str, value) -> None:
        self._store[key] = value
        self._store.move_to_end(key)
        if len(self._store) > self.capacity:
            self._store.popitem(last=False)
`,
    solutionExplanation:
      "Setting `self._store[key] = value` then `move_to_end(key)` handles both fresh inserts and key updates uniformly, and `popitem(last=False)` evicts the oldest item in O(1).",
  },
  {
    id: "logic-bracket-validator",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 17,
    title: "Config & JSON Bracket Validator (Stack)",
    difficulty: "Beginner",
    estimatedMinutes: 10,
    tags: ["stack", "parsing", "strings", "validation"],
    prompt: `Write a fast structural validator \`is_balanced_brackets(expr: str) -> bool\` that checks whether all brackets \`()\`, \`[]\`, \`{}\` in a template/JSON snippet are properly opened and closed in matching order (ignoring non-bracket characters like letters, spaces, quotes, or digits!).

Examples:
- \`"users[0].get('id', {k: (1 + 2)})"\` -> \`True\`
- \`"([)]"\` -> \`False\`
- \`"(abc"\` -> \`False\`
- \`""\` -> \`True\``,
    whyItMatters:
      "Stack LIFO matching is the core mechanic behind compilers, AST validators, XML/HTML tag checkers, and streaming JSON repairs.",
    conceptCard: {
      mentalModel:
        "Push opening brackets onto a stack. On a closing bracket, the stack MUST be non-empty AND its top must match the corresponding opener!",
      modernSnippetTitle: "Clean closing-to-opening dict map",
      modernSnippet: `pairs = {")": "(", "]": "[", "}": "{"}
stack = []
for ch in expr:
    if ch in "([{":
        stack.append(ch)
    elif ch in pairs:
        if not stack or stack.pop() != pairs[ch]:
            return False
return len(stack) == 0`,
      commonPitfalls: [
        "Returning `True` at the end without checking `len(stack) == 0` misses unclosed openers like `'((a)'`.",
        "Returning `False` on non-bracket characters like spaces or letters!",
      ],
    },
    approaches: [
      {
        id: "stack-pair-map",
        title: "Stack + closing->opening lookup map, ignoring other chars",
        complexity: "O(N) time, O(N) space",
        summary: "Push openers, verify & pop on closers, check `not stack` at the end.",
        isOptimal: true,
        feedback: "Crisp O(N) stack pattern!",
      },
      {
        id: "counter-only",
        title: "Count open/close totals with integer counters",
        complexity: "Fails nesting order!",
        summary: "Track `paren_count`, `brace_count`, etc.",
        isOptimal: false,
        feedback: "Counters can't detect crossed pairs like `'([)]'`!",
      },
    ],
    starterCode: `def is_balanced_brackets(expr: str) -> bool:
    # TODO: Validate nested brackets using a stack while ignoring non-bracket chars
    pass
`,
    astRules: {
      requiredFunctions: ["is_balanced_brackets"],
    },
    tests: [
      {
        id: "t1",
        name: "Valid nested code & JSON expressions",
        description: "Ignores regular text while validating nesting.",
        testCode: `assert is_balanced_brackets("users[0].get('id', {k: (1 + 2)})") is True
assert is_balanced_brackets("") is True`,
      },
      {
        id: "t2",
        name: "Catches crossed, unclosed, and orphan closing brackets",
        description: "Rejects mismatched and leftover brackets.",
        testCode: `assert is_balanced_brackets("([)]") is False
assert is_balanced_brackets("((a)") is False
assert is_balanced_brackets("a]") is False`,
        failureHint: "Verify `not stack` before returning `True` at the end, and check `stack.pop() != pairs[ch]`.",
      },
    ],
    hints: [
      "Map closers to openers: `pairs = {')': '(', ']': '[', '}': '{'}`.",
      "Push `ch` when `ch in '([{'`; when `ch in pairs`, return `False` if `not stack or stack.pop() != pairs[ch]`.",
      "At the end, return `len(stack) == 0`.",
    ],
    referenceSolution: `def is_balanced_brackets(expr: str) -> bool:
    pairs = {")": "(", "]": "[", "}": "{"}
    openers = set(pairs.values())
    stack: list[str] = []
    for ch in expr:
        if ch in openers:
            stack.append(ch)
        elif ch in pairs:
            if not stack or stack.pop() != pairs[ch]:
                return False
    return len(stack) == 0
`,
    solutionExplanation:
      "Ignoring non-bracket characters lets this work on real code/JSON strings, while `len(stack) == 0` catches unclosed openers.",
  },
  {
    id: "logic-dag-execution-order",
    track: "practical-logic",
    moduleId: "logic-patterns",
    order: 18,
    title: "AI Pipeline DAG Task Resolver (Topological Sort)",
    difficulty: "Job-Ready",
    estimatedMinutes: 18,
    tags: ["graphs", "topological-sort", "bfs", "ml-pipelines"],
    prompt: `Build runners like Airflow, LangGraph, and dbt execute steps in **dependency order**. Given \`tasks: list[str]\` and \`deps: list[tuple[str, str]]\` where \`(a, b)\` means **"task \`a\` must finish BEFORE task \`b\` starts"**:

Write \`resolve_execution_order(tasks: list[str], deps: list[tuple[str, str]]) -> list[str]\`:
- Return a valid execution order covering all tasks.
- **Deterministic tie-breaker:** Whenever multiple tasks are ready at the same time (in-degree 0), pick the **alphabetically smallest** task name first (use \`heapq\`!).
- **Cycle protection:** If a circular dependency exists (cycle), raise \`ValueError("Cycle detected")\`.`,
    whyItMatters:
      "Topological sorting with cycle detection is behind build tools, package managers, ML DAGs, and multi-agent task planners.",
    conceptCard: {
      mentalModel:
        "Kahn's Algorithm: track `in_degree` (how many prerequisites each node still waits on). Start with `in_degree == 0` nodes in a min-heap (`heapq`). Pop smallest, emit it, and decrement `in_degree` of its dependents!",
      modernSnippetTitle: "Kahn's BFS + heapq deterministic order",
      modernSnippet: `import heapq
from collections import defaultdict

ready = [t for t in tasks if in_degree[t] == 0]
heapq.heapify(ready)
while ready:
    cur = heapq.heappop(ready)
    order.append(cur)
    for nxt in adj[cur]:
        in_degree[nxt] -= 1
        if in_degree[nxt] == 0:
            heapq.heappush(ready, nxt)`,
      commonPitfalls: [
        "Using a plain `deque` instead of `heapq` fails deterministic alphabetical tie-breaking when multiple roots are ready.",
        "Forgetting `if len(order) != len(tasks): raise ValueError('Cycle detected')` lets cyclic graphs silently return incomplete plans!",
      ],
    },
    approaches: [
      {
        id: "kahn-heapq",
        title: "Kahn's Algorithm with `in_degree` + `heapq` min-heap",
        complexity: "O((V + E) log V)",
        summary: "Track prerequisite counts, pop ready tasks alphabetically via `heapq`, detect cycles via final count.",
        isOptimal: true,
        feedback: "Clean, deterministic, and naturally catches dependency cycles!",
      },
      {
        id: "naive-rescan",
        title: "Repeatedly scan all tasks for ready ones",
        complexity: "O(V² + E)",
        summary: "Search all remaining tasks each iteration to find one with satisfied dependencies.",
        isOptimal: false,
        feedback: "Works on 10 tasks, crawls on 10,000 tasks—Kahn's in-degree queue avoids rescanning.",
      },
    ],
    starterCode: `import heapq
from collections import defaultdict

def resolve_execution_order(tasks: list[str], deps: list[tuple[str, str]]) -> list[str]:
    # TODO: Return deterministic topological order or raise ValueError on cycle
    pass
`,
    astRules: {
      requiredFunctions: ["resolve_execution_order"],
    },
    tests: [
      {
        id: "t1",
        name: "Resolves ML pipeline DAG alphabetically on ties",
        description: "Respects dependencies and picks smallest ready task name.",
        testCode: `tasks = ["train", "load_data", "eval", "clean", "config"]
deps = [("load_data", "clean"), ("clean", "train"), ("config", "train"), ("train", "eval")]
out = resolve_execution_order(tasks, deps)
# Initially ready: config, load_data -> config first, then load_data -> clean -> train -> eval
assert out == ["config", "load_data", "clean", "train", "eval"], f"Got {out}"`,
        failureHint: "Use `heapq` instead of a plain list/deque so `'config'` is picked before `'load_data'` when both have in-degree 0.",
      },
      {
        id: "t2",
        name: "Detects dependency cycles",
        description: "Raises ValueError when circular dependency exists.",
        testCode: `tasks = ["a", "b", "c"]
deps = [("a", "b"), ("b", "c"), ("c", "a")]
try:
    resolve_execution_order(tasks, deps)
    assert False, "Expected ValueError on cycle"
except ValueError:
    pass`,
      },
      {
        id: "t3",
        name: "Handles isolated tasks and duplicate edges",
        description: "Deduplicates identical dependency edges cleanly.",
        isHidden: true,
        testCode: `tasks = ["b", "a", "c"]
deps = [("a", "b"), ("a", "b")]
assert resolve_execution_order(tasks, deps) == ["a", "b", "c"]`,
      },
    ],
    hints: [
      "Deduplicate `deps` into `set(deps)` so duplicate `(a, b)` edges don't double-count `in_degree[b]`!",
      "Build `adj = defaultdict(list)` and `in_degree = {t: 0 for t in tasks}`. For `u, v in set(deps)`: `adj[u].append(v); in_degree[v] += 1`.",
      "Push all tasks with `in_degree[t] == 0` into `heapq`, pop & decrement neighbors, and after the loop check `if len(order) != len(tasks): raise ValueError('Cycle detected')`.",
    ],
    referenceSolution: `import heapq
from collections import defaultdict

def resolve_execution_order(tasks: list[str], deps: list[tuple[str, str]]) -> list[str]:
    adj: dict[str, list[str]] = defaultdict(list)
    in_degree: dict[str, int] = {t: 0 for t in tasks}

    for prereq, dependent in set(deps):
        adj[prereq].append(dependent)
        in_degree[dependent] = in_degree.get(dependent, 0) + 1

    ready = [t for t in tasks if in_degree[t] == 0]
    heapq.heapify(ready)

    order: list[str] = []
    while ready:
        current = heapq.heappop(ready)
        order.append(current)
        for nxt in adj[current]:
            in_degree[nxt] -= 1
            if in_degree[nxt] == 0:
                heapq.heappush(ready, nxt)

    if len(order) != len(tasks):
        raise ValueError("Cycle detected in pipeline dependencies")
    return order
`,
    solutionExplanation:
      "Deduplicating edges handles repeated dependency declarations safely, `heapq` enforces deterministic ordering, and comparing `len(order) != len(tasks)` reliably detects any cycle.",
  },
];

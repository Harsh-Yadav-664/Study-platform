import { SkillNode } from "@/types/learning";

export const SKILL_NODES: SkillNode[] = [
  {
    id: "py-vars-identity",
    slug: "vars-identity",
    title: "Variables, Types & Object Identity",
    path: "python-fundamentals",
    order: 1,
    prerequisites: [],
    whyItMatters:
      "Python variables aren't C-style memory boxes—they are name tags pointing to objects. Confusing `is` with `==` or thinking assignment copies data causes subtle bugs.",
    explainMarkdown: `In Python, **values live as objects on the heap**, and **variables are labels bound to them**. When you write \`b = a\`, Python does NOT copy the value—it binds a second name tag \`b\` to the exact same object.

- Use \`==\` to check **value equality** (do these look equal?).
- Use \`is\` ONLY for **object identity** (are these the exact same object in memory? Mainly \`x is None\`).
- Watch out for Python's \`bool\` subclassing \`int\`: \`isinstance(True, int)\` is \`True\`!`,
    memoryDiagram: {
      title: "Labels pointing to objects",
      variables: [
        { name: "a", pointsTo: "list@0x7f1 -> [1, 2]", note: "Mutable heap object" },
        { name: "b = a", pointsTo: "list@0x7f1 -> [1, 2]", note: "Alias to SAME object" },
        { name: "c = list(a)", pointsTo: "list@0x9a4 -> [1, 2]", note: "New list object (c == a is True, c is a is False)" },
      ],
      caption: "`b` shares `0x7f1` with `a`; `c` has equal values (`c == a`) at a brand-new address (`c is not a`).",
    },
    workedExamples: [
      {
        title: "Tracing equality vs identity",
        code: `x = [1, 2]\ny = x\nz = [1, 2]\ny.append(3)\nprint(x == z, x is y, x is z)`,
        steps: [
          { line: 1, state: "x -> [1, 2] (id A)", note: "Creates list object A" },
          { line: 2, state: "x, y -> [1, 2] (id A)", note: "y aliases object A—no copy!" },
          { line: 3, state: "z -> [1, 2] (id B)", note: "Creates separate list object B" },
          { line: 4, state: "x, y -> [1, 2, 3] (id A)", note: "Mutating y updates x too" },
          { line: 5, state: "Output: False True False", note: "x!=z, x is y, x is not z" },
        ],
      },
    ],
    interviewFacts: [
      "`==` checks value equality (`__eq__`), while `is` checks memory identity (`id(a) == id(b)`).",
      "Always write `if val is None:` (not `== None`), because custom classes can override `__eq__`.",
      "Small ints (-5..256) may be interned by CPython—never rely on `is` for integer comparison.",
      "`bool` is a subclass of `int`: `isinstance(True, int)` evaluates to `True`.",
    ],
    linkedChallengeIds: [],
  },
  {
    id: "py-loops-flow",
    slug: "loops-flow",
    title: "Conditions, Loops, enumerate & zip",
    path: "python-fundamentals",
    order: 2,
    prerequisites: ["py-vars-identity"],
    whyItMatters:
      "Clean iteration prevents off-by-one bugs and makes your logic readable under interview pressure.",
    explainMarkdown: `Python iterates directly over **items**, not raw C-style indices. Whenever you catch yourself writing \`for i in range(len(items)):\`, stop and ask:

- Need both index and item? Use \`for idx, item in enumerate(items):\`
- Need to walk two sequences in lockstep? Use \`for a, b in zip(xs, ys):\`
- Need to break out early vs track an invariant? Remember \`for ... else:\` runs \`else\` only if the loop did NOT hit \`break\`.`,
    memoryDiagram: {
      title: "Loop variable binding",
      variables: [
        { name: "nums", pointsTo: "[10, 20, 30]" },
        { name: "idx, val (step 1)", pointsTo: "0, 10", note: "Unpacked from enumerate(nums)" },
        { name: "best", pointsTo: "10", note: "State accumulator across iterations" },
      ],
      caption: "Reassigning the loop variable `val = 99` does NOT mutate the list `nums`—it only rebinds the label `val`.",
    },
    workedExamples: [
      {
        title: "Tracking running peak without index bugs",
        code: `scores = [4, 9, 2]\nbest_idx, best_val = 0, scores[0]\nfor idx, s in enumerate(scores[1:], start=1):\n    if s > best_val:\n        best_idx, best_val = idx, s`,
        steps: [
          { line: 2, state: "best_idx=0, best_val=4", note: "Seed from first element (safe even for negatives)" },
          { line: 3, state: "idx=1, s=9", note: "start=1 keeps original index aligned" },
          { line: 5, state: "best_idx=1, best_val=9", note: "Updates both index and value atomically" },
          { line: 3, state: "idx=2, s=2", note: "2 > 9 is False; loop finishes cleanly" },
        ],
      },
    ],
    interviewFacts: [
      "`enumerate(seq, start=0)` avoids manual `i += 1` counters and off-by-one mistakes.",
      "`zip(a, b)` stops at the shortest iterable by default (`strict=True` in Python 3.10+ raises ValueError on mismatch).",
      "Rebinding a loop variable (`x = 0`) never updates the list element; mutate via `items[i] = ...` or build a new list.",
    ],
    linkedChallengeIds: [],
  },
  {
    id: "py-strings-slicing",
    slug: "strings-slicing",
    title: "Strings, Immutability & Slicing",
    path: "python-fundamentals",
    order: 3,
    prerequisites: ["py-loops-flow"],
    whyItMatters:
      "Text parsing, log extraction, and RAG chunking all depend on slicing `[start:stop:step]`, `.split()`, `.strip()`, and knowing strings cannot be mutated in place.",
    explainMarkdown: `Strings in Python are **immutable** sequences of Unicode characters. Calling \`.strip()\`, \`.lower()\`, or \`.replace()\` ALWAYS returns a **new string**—forgetting to assign the result is a classic beginner bug!

- **Slicing** \`s[a:b]\` includes \`a\` and excludes \`b\` (half-open interval, length is \`b - a\`, never raises \`IndexError\` on out-of-bounds slices).
- **Splitting:** \`text.split()\` (no args) collapses arbitrary whitespace and strips edges; \`text.split("|")\` splits strictly on \`"|"\`.
- **Joining:** Build large strings with \`" ".join(parts)\` in $O(n)$, never \`s += part\` in a loop ($O(n^2)$).`,
    memoryDiagram: {
      title: "String methods return new objects",
      variables: [
        { name: "raw", pointsTo: '"  PyTorch "', note: "Immutable str@0x10" },
        { name: "raw.strip()", pointsTo: '"PyTorch"', note: "New str@0x24 (discarded unless assigned!)" },
        { name: "clean = raw.strip().lower()", pointsTo: '"pytorch"', note: "Bound to clean" },
      ],
      caption: "`raw` remains unchanged after `raw.strip()`; always capture the returned string.",
    },
    workedExamples: [
      {
        title: "Safe slice & pipe parsing",
        code: `line = " 2026 | ERROR | auth "\nparts = [p.strip() for p in line.split("|")]\nlevel = parts[1].upper()`,
        steps: [
          { line: 1, state: 'line = " 2026 | ERROR | auth "', note: "Raw log line with padding" },
          { line: 2, state: 'parts = ["2026", "ERROR", "auth"]', note: "Split on '|' then strip each cell" },
          { line: 3, state: 'level = "ERROR"', note: "Normalized string ready for grouping" },
        ],
      },
    ],
    interviewFacts: [
      "Strings are immutable: `s[0] = 'x'` raises `TypeError`.",
      "Repeated `s += chunk` inside a loop can be $O(n^2)$; `' '.join(chunks)` is $O(n)$.",
      "`text.split()` splits on runs of whitespace and drops empty tokens; `text.split(' ')` preserves empty strings.",
    ],
    linkedChallengeIds: ["py-log-aggregator"],
  },
  {
    id: "py-lists-mutability",
    slug: "lists-mutability",
    title: "Lists, Mutability Traps & Deep Copy",
    path: "python-fundamentals",
    order: 4,
    prerequisites: ["py-strings-slicing"],
    whyItMatters:
      "Aliasing bugs and mutating a list while iterating over it are two of the fastest ways to fail a Python coding round.",
    explainMarkdown: `Lists are **mutable** dynamic arrays. That power creates three classic traps:

1. **Shallow copy trap:** \`b = a.copy()\` or \`a[:]\` only copies the outer list—nested lists inside still alias the original! Use \`copy.deepcopy(a)\` when nested containers exist.
2. **Mutating while looping:** Calling \`items.remove(x)\` inside \`for x in items:\` shifts indices mid-loop and silently skips elements! Instead, filter with a **list comprehension**: \`[x for x in items if keep(x)]\`.
3. **In-place methods return \`None\`:** \`items.sort()\` and \`items.append(x)\` mutate in place and return \`None\`. Use \`sorted(items)\` when you need a new sorted list.`,
    memoryDiagram: {
      title: "Shallow vs Deep Copy",
      variables: [
        { name: "orig", pointsTo: "[ ref -> [1, 2] ]", note: "Outer list -> Inner list@0x55" },
        { name: "shallow = orig.copy()", pointsTo: "[ ref -> [1, 2] ]", note: "New outer list, STILL points to Inner list@0x55!" },
        { name: "deep = copy.deepcopy(orig)", pointsTo: "[ ref -> [1, 2] ]", note: "Brand-new Inner list@0x99" },
      ],
      caption: "Shallow copy leaks nested list mutations back into `orig`; `deepcopy` isolates every level.",
    },
    workedExamples: [
      {
        title: "Filtering safely without skipping elements",
        code: `nums = [1, 2, 3, 4]\nevens = [n for n in nums if n % 2 == 0]`,
        steps: [
          { line: 1, state: "nums -> [1, 2, 3, 4]", note: "Original list untouched" },
          { line: 2, state: "evens -> [2, 4]", note: "Comprehension builds a clean new list in one O(n) pass" },
        ],
      },
    ],
    interviewFacts: [
      "`list.sort()` mutates in place and returns `None`; `sorted(iterable)` returns a new list.",
      "`a.copy()` / `a[:]` / `dict.copy()` are shallow—nested mutable values remain shared.",
      "Never remove/pop from a list while iterating forward over it; build a comprehension or iterate over a slice copy.",
    ],
    linkedChallengeIds: ["py-safe-config-merge"],
  },
  {
    id: "py-dicts-hashing",
    slug: "dicts-hashing",
    title: "Dictionaries, Sets, Counter & O(1) Lookups",
    path: "python-fundamentals",
    order: 5,
    prerequisites: ["py-lists-mutability"],
    whyItMatters:
      "Dictionaries and sets are the #1 weapon for turning slow $O(n^2)$ nested loops into fast $O(n)$ code.",
    explainMarkdown: `A \`dict\` maps **hashable** keys (strings, ints, tuples of immutables) to values in **$O(1)$ average time**.

- **Safe reads:** Never trust \`d[key]\` on dirty data—it raises \`KeyError\`. Use \`d.get(key, default)\` or \`collections.defaultdict(list)\` / \`Counter\`.
- **Sets (\`set\`):** Unordered unique elements with $O(1)$ membership check (\`if x in seen:\`), NOT $O(n)$ like \`if x in my_list:\`.
- **Multi-key sorting:** \`sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))\` sorts by count descending, then name A–Z on ties.`,
    memoryDiagram: {
      title: "Hash index vs Linear list scan",
      variables: [
        { name: "seen (set)", pointsTo: "hash table {'auth', 'db'}", note: "O(1) lookup via hash(key)" },
        { name: "counts (Counter)", pointsTo: "{'auth': 2, 'db': 1}", note: "Missing keys return 0 instead of KeyError" },
      ],
      caption: "`key in my_set` hashes once; `key in my_list` scans element by element.",
    },
    workedExamples: [
      {
        title: "Grouping errors cleanly with defaultdict & Counter",
        code: `from collections import Counter\nc = Counter(["auth", "db", "auth"])\nranked = sorted(c.items(), key=lambda x: (-x[1], x[0]))`,
        steps: [
          { line: 2, state: "c = {'auth': 2, 'db': 1}", note: "Counts in one O(n) pass" },
          { line: 3, state: "ranked = [('auth', 2), ('db', 1)]", note: "Negative count sorts desc, key sorts asc" },
        ],
      },
    ],
    interviewFacts: [
      "Dict/set keys must be hashable (immutable): `str`, `int`, `tuple` work; `list` and `dict` raise `TypeError: unhashable type`.",
      "Since Python 3.7+, `dict` preserves insertion order.",
      "`x in set` is $O(1)$ average vs `x in list` which is $O(n)$.",
    ],
    linkedChallengeIds: ["py-log-aggregator"],
  },
  {
    id: "py-functions-scope",
    slug: "functions-scope",
    title: "Functions, Scope (LEGB) & Mutable Default Traps",
    path: "python-fundamentals",
    order: 6,
    prerequisites: ["py-dicts-hashing"],
    whyItMatters:
      "Every Python interview asks about mutable default arguments, scope errors (`UnboundLocalError`), and forwarding `*args, **kwargs`.",
    explainMarkdown: `Python evaluates **default argument values ONCE when \`def\` runs—NOT each time you call the function!**

- Writing \`def add(x, box=[]):\` creates ONE shared list forever. Always write \`box: list | None = None\` and initialize \`if box is None: box = []\` inside!
- **Scope (LEGB):** Local -> Enclosing -> Global -> Built-in. Assigning \`count += 1\` inside a function when \`count\` is global causes \`UnboundLocalError\` unless \`count\` is local or passed in.
- **\`*args\` and \`**kwargs\`:** Collect arbitrary positional arguments into a tuple and keyword arguments into a dict.`,
    memoryDiagram: {
      title: "Function definition-time default trap",
      variables: [
        { name: "def f(x, acc=[])", pointsTo: "function.__defaults__ = ([],)", note: "Created ONCE at def time!" },
        { name: "def f(x, acc=None)", pointsTo: "Fresh [] allocated per call", note: "Safe isolation across calls" },
      ],
      caption: "Default `[]` lives on the function object across calls; `None` allocates a clean list per call.",
    },
    workedExamples: [
      {
        title: "Safe optional list parameter",
        code: `def register(tag: str, bucket: list[str] | None = None) -> list[str]:\n    if bucket is None:\n        bucket = []\n    bucket.append(tag.strip().lower())\n    return bucket`,
        steps: [
          { line: 1, state: "Call 1: bucket=None", note: "Default is immutable None" },
          { line: 3, state: "bucket -> [] (new list)", note: "Fresh object per call" },
          { line: 4, state: "bucket -> ['python']", note: "No cross-call contamination" },
        ],
      },
    ],
    interviewFacts: [
      "Default arguments are bound once at function definition time (`__defaults__`), not per invocation.",
      "LEGB lookup order: Local -> Enclosing -> Global -> Built-in.",
      "`*args` packs extra positional args as a `tuple`; `**kwargs` packs keyword args as a `dict`.",
    ],
    linkedChallengeIds: ["py-safe-config-merge"],
  },
  {
    id: "py-errors-files",
    slug: "errors-files",
    title: "Exceptions, Defensive Validation & Context Managers",
    path: "python-fundamentals",
    order: 7,
    prerequisites: ["py-functions-scope"],
    whyItMatters:
      "Production APIs and AI pipelines send messy data. Crashing silently or swallowing bugs with bare `except:` breaks systems.",
    explainMarkdown: `Defensive Python validates dirty external data at system boundaries:

- **Catch specific exceptions:** Write \`except (TypeError, ValueError) as exc:\`—never bare \`except:\`, which hides bugs like \`NameError\` or \`KeyboardInterrupt\`.
- **Watch \`bool\` in numeric casts:** \`int(True)\` evaluates to \`1\`! Always check \`if isinstance(val, bool): raise ValueError(...)\` first.
- **Context managers (\`with\`):** Guarantee files, locks, and DB connections close even if an exception occurs mid-block.`,
    memoryDiagram: {
      title: "Try / Except / Clean Resource Flow",
      variables: [
        { name: "raw_age = True", pointsTo: "bool (subclass of int!)", note: "Must reject before int()" },
        { name: "with open(...) as f", pointsTo: "__enter__() -> body -> __exit__()", note: "Always closes on error" },
      ],
      caption: "Guarding `bool` and catching narrow exceptions keeps dirty batches from crashing your server.",
    },
    workedExamples: [
      {
        title: "Separating valid vs rejected API records",
        code: `def parse_age(val) -> int:\n    if isinstance(val, bool):\n        raise ValueError("bool not allowed")\n    age = int(val)\n    if not (13 <= age <= 120):\n        raise ValueError("out of range")\n    return age`,
        steps: [
          { line: 2, state: "val=True -> caught!", note: "Rejects bool before int(True)==1" },
          { line: 4, state: "val='22' -> age=22", note: "Valid string numbers parse cleanly" },
          { line: 5, state: "val='10' -> ValueError", note: "Business rule enforced loudly" },
        ],
      },
    ],
    interviewFacts: [
      "Never use bare `except:`; catch explicit exception tuples and raise meaningful domain errors (`raise ValueError(...) from exc`).",
      "`with` invokes `__enter__` and `__exit__`—guaranteeing cleanup even when exceptions occur.",
      "`isinstance(True, int)` is `True` in Python because `bool` subclasses `int`.",
    ],
    linkedChallengeIds: ["py-payload-normalizer"],
  },
  {
    id: "py-oop-classes",
    slug: "oop-classes",
    title: "Practical OOP, Invariants & Low-Level Design",
    path: "python-intermediate",
    order: 8,
    prerequisites: ["py-errors-files"],
    whyItMatters:
      "Real interviews (Machine Coding / LLD) test whether you can model state cleanly—like a Car Showroom inventory & order engine—without corrupting data.",
    explainMarkdown: `Object-Oriented Programming isn't about memorizing abstract Animal->Dog slides; it's about **protecting invariants**:

- Store entity collections in a dictionary keyed by ID/VIN (\`self._cars: dict[str, Car]\`) for $O(1)$ lookups and duplicate prevention.
- **Validate BEFORE mutating:** In \`place_order\`, verify quantity, discount range, VIN existence, and available stock BEFORE deducting stock or adding revenue.
- Know \`@dataclass\` for clean data containers, and dunder methods (\`__repr__\`, \`__eq__\`) for debuggable objects.`,
    memoryDiagram: {
      title: "Encapsulated Showroom State",
      variables: [
        { name: "Showroom._cars", pointsTo: "{'VIN1': Car(stock=5, price=31000)}", note: "O(1) VIN index" },
        { name: "Showroom._revenue", pointsTo: "72000.0", note: "Updated atomically after validation" },
      ],
      caption: "Validating before mutation prevents half-finished orders from corrupting `_cars` or `_revenue`.",
    },
    workedExamples: [
      {
        title: "Atomic order validation",
        code: `if qty <= 0:\n    raise ValueError("bad qty")\nif vin not in self._cars:\n    raise KeyError(vin)\ncar = self._cars[vin]\nif car.stock < qty:\n    raise ValueError("low stock")\ncar.stock -= qty`,
        steps: [
          { line: 1, state: "All checks pass first", note: "Zero state modified if any guard raises" },
          { line: 8, state: "car.stock decremented", note: "Mutation happens only after every invariant holds" },
        ],
      },
    ],
    interviewFacts: [
      "`self` is passed explicitly as the first parameter to instance methods; `@classmethod` receives `cls`; `@staticmethod` receives neither.",
      "Method Resolution Order (MRO) uses C3 linearization (`ClassName.__mro__`) in multiple inheritance.",
      "`@dataclass` auto-generates `__init__`, `__repr__`, and `__eq__`; use `field(default_factory=list)` for mutable fields!",
    ],
    linkedChallengeIds: ["py-car-showroom-oop"],
  },
  {
    id: "py-iterators-generators",
    slug: "iterators-generators",
    title: "Iterators, Generators (yield) & Lazy Streaming",
    path: "python-intermediate",
    order: 9,
    prerequisites: ["py-oop-classes"],
    whyItMatters:
      "Training pipelines and log processors handle multi-GB files that crash if loaded into a Python list. Generators stream in $O(1)$ memory.",
    explainMarkdown: `Calling a function with \`yield\` doesn't run the body immediately—it returns a **generator object** that computes one item at a time when pulled by \`next()\` or a \`for\` loop.

- **Never materialize early:** Calling \`list(records)\` destroys laziness and explodes RAM on large or infinite streams.
- **Buffer reset trap:** When yielding batches (\`yield batch\`), create a fresh list (\`batch = []\`) instead of calling \`batch.clear()\`, otherwise consumers keeping yielded batches see empty lists!`,
    memoryDiagram: {
      title: "Generator Pause & Resume Frame",
      variables: [
        { name: "stream_batches(inf, 3)", pointsTo: "suspended frame @ yield batch", note: "Consumes only 3 items at a time" },
        { name: "batch = []", pointsTo: "new list@0x88", note: "Old yielded list stays intact for caller" },
      ],
      caption: "Each `next()` resumes from the `yield` line without holding past items in memory.",
    },
    workedExamples: [
      {
        title: "Streaming chunks lazily",
        code: `def chunked(stream, size):\n    buf = []\n    for x in stream:\n        buf.append(x)\n        if len(buf) == size:\n            yield buf\n            buf = []\n    if buf:\n        yield buf`,
        steps: [
          { line: 3, state: "Pulls 1 item at a time", note: "Works on infinite generators" },
          { line: 6, state: "Pauses & returns buf", note: "Only `size` items live in RAM" },
          { line: 7, state: "Rebinds buf = []", note: "Safe against caller mutation" },
        ],
      },
    ],
    interviewFacts: [
      "A generator implements the iterator protocol (`__iter__` and `__next__`) automatically and exhausts after one pass.",
      "Generator expressions `(x*x for x in nums)` use $O(1)$ memory vs list comprehensions `[x*x for x in nums]` ($O(n)$).",
      "Python's GIL (Global Interpreter Lock) serializes CPU-bound bytecode in one process; use multiprocessing or C-backed NumPy for CPU parallelism, and `asyncio`/threads for I/O.",
    ],
    linkedChallengeIds: ["py-lazy-log-generator"],
  },
  {
    id: "py-decorators-typing",
    slug: "decorators-typing",
    title: "Closures, Decorators (@wraps) & Modern Type Hints",
    path: "python-intermediate",
    order: 10,
    prerequisites: ["py-iterators-generators"],
    whyItMatters:
      "FastAPI endpoints, retry policies, caching, and pytest fixtures are all built on Python decorators and closures.",
    explainMarkdown: `Functions are first-class objects in Python—you can pass them into functions and return inner wrapper functions that remember enclosing config variables (**closures**).

- A **parameterized decorator** like \`@retry_on_error(max_attempts=3)\` needs **3 nested functions**: \`factory(cfg) -> decorator(fn) -> wrapper(*args, **kwargs)\`.
- Always decorate the inner \`wrapper\` with \`@functools.wraps(fn)\` so \`fn.__name__\` and \`fn.__doc__\` are preserved.
- Re-raise with bare \`raise\` on final failure to keep the original traceback intact.`,
    memoryDiagram: {
      title: "3-Layer Parameterized Decorator",
      variables: [
        { name: "retry_on_error(3)", pointsTo: "returns decorator(func)", note: "Captures max_attempts=3 in closure" },
        { name: "wrapper(*a, **kw)", pointsTo: "calls func(*a, **kw)", note: "@wraps(func) copies __name__ & __doc__" },
      ],
      caption: "`flaky = retry_on_error(3)(flaky)` replaces `flaky` with `wrapper` while keeping metadata intact.",
    },
    workedExamples: [
      {
        title: "Retry loop with narrow exception handling",
        code: `for attempt in range(max_attempts):\n    try:\n        return func(*args, **kwargs)\n    except exceptions:\n        if attempt == max_attempts - 1:\n            raise`,
        steps: [
          { line: 3, state: "Call succeeds -> returns immediately", note: "No extra retries needed" },
          { line: 4, state: "Matches allowed exceptions only", note: "Unlisted bugs fail fast!" },
          { line: 6, state: "Final attempt -> bare raise", note: "Preserves full stack trace" },
        ],
      },
    ],
    interviewFacts: [
      "Without `@functools.wraps(func)`, decorated functions lose `__name__`, `__doc__`, and type signatures.",
      "Closures capture variable references (late binding in loops can bite unless bound via default arg `lambda i=i: i`).",
      "Modern Python 3.10+ uses `list[str] | None` instead of `Optional[List[str]]`.",
    ],
    linkedChallengeIds: ["py-retry-decorator"],
  },
  {
    id: "ml-numpy-broadcasting",
    slug: "numpy-broadcasting",
    title: "NumPy Vectorization, Axes & Broadcasting",
    path: "ml-python",
    order: 11,
    prerequisites: ["py-lists-mutability", "py-functions-scope"],
    whyItMatters:
      "AI/ML interviews test whether you can replace slow Python loops with vectorized C/SIMD matrix operations and handle zero-variance `NaN`s.",
    explainMarkdown: `In NumPy, **shape awareness** replaces \`for\` loops:

- \`axis=0\` collapses **rows** (gives 1 value per column/feature, shape \`(D,)\`).
- \`axis=1\` collapses **columns** (gives 1 value per sample/row, shape \`(N,)\`).
- **Broadcasting:** Subtracting \`(N, D) - (D,)\` aligns trailing dimensions automatically! To subtract a row-wise vector from \`(N, D)\`, pass \`keepdims=True\` so its shape is \`(N, 1)\`, not \`(N,)\`.
- **Safe division:** Guard zero denominators with \`np.where(std == 0, 1.0, std)\` so you never produce \`NaN\`.`,
    memoryDiagram: {
      title: "Broadcasting (N, D) with axis=0 vs keepdims=True",
      variables: [
        { name: "X", pointsTo: "ndarray shape (3, 2)", note: "3 samples x 2 features" },
        { name: "X.mean(axis=0)", pointsTo: "ndarray shape (2,)", note: "Broadcasts across all 3 rows!" },
        { name: "X.max(axis=-1, keepdims=True)", pointsTo: "ndarray shape (3, 1)", note: "Broadcasts across columns per row" },
      ],
      caption: "Trailing dimensions must match or equal 1 for NumPy broadcasting to align cleanly.",
    },
    workedExamples: [
      {
        title: "NaN-safe Z-score scaling",
        code: `mean = X.mean(axis=0)\nstd = X.std(axis=0)\nsafe_std = np.where(std == 0, 1.0, std)\nscaled = (X - mean) / safe_std`,
        steps: [
          { line: 1, state: "mean shape (D,)", note: "Column-wise averages" },
          { line: 3, state: "0 std replaced by 1.0", note: "Since X - mean == 0 on constant cols, 0 / 1.0 == 0.0" },
          { line: 4, state: "scaled shape (N, D)", note: "Zero loops, zero NaNs" },
        ],
      },
    ],
    interviewFacts: [
      "NumPy arrays are contiguous typed memory buffers; Python loops pay per-element interpreter overhead.",
      "Broadcasting compares shapes right-to-left: dimensions are compatible if equal or one of them is 1.",
      "Always pass `keepdims=True` when normalizing 2D matrices along rows (`axis=-1` or `axis=1`).",
    ],
    linkedChallengeIds: ["aiml-numpy-zscore"],
  },
  {
    id: "ml-embeddings-math",
    slug: "embeddings-math",
    title: "Cosine Search & Numerically Stable Softmax",
    path: "ml-python",
    order: 12,
    prerequisites: ["ml-numpy-broadcasting"],
    whyItMatters:
      "Every semantic search / RAG retriever uses vectorized cosine similarity, and neural nets/LLMs rely on overflow-safe softmax.",
    explainMarkdown: `Two essential math-in-code patterns for AI engineers:

1. **Cosine Similarity:** \`dots = D @ q\` computes all $N$ dot products in one matrix-vector multiply. Divide by \`np.linalg.norm(D, axis=1) * np.linalg.norm(q)\`, guarding zero vectors with \`np.where\`, and rank with \`np.argsort(-scores, kind="stable")[:k]\`.
2. **Stable Softmax:** Raw \`np.exp(logits)\` overflows past ~710! Subtract \`np.max(logits, axis=-1, keepdims=True)\` first so the largest exponent is \`0\` ($e^0 = 1$) while probabilities stay mathematically identical.`,
    memoryDiagram: {
      title: "Matrix-Vector Similarity & Logit Shift",
      variables: [
        { name: "D @ q", pointsTo: "(N, D) @ (D,) -> (N,)", note: "All similarities computed in one BLAS call" },
        { name: "x - max(x)", pointsTo: "max exponent <= 0", note: "Eliminates exp() overflow completely" },
      ],
      caption: "Subtracting row max shifts exponents into `(-inf, 0]`, keeping `exp(shifted)` bounded in `(0, 1]`.",
    },
    workedExamples: [
      {
        title: "Stable softmax in 3 lines",
        code: `shifted = x - np.max(x, axis=-1, keepdims=True)\nexps = np.exp(shifted)\nprobs = exps / np.sum(exps, axis=-1, keepdims=True)`,
        steps: [
          { line: 1, state: "[1000, 1001, 1000] -> [-1, 0, -1]", note: "Prevents float64 overflow" },
          { line: 2, state: "[0.3679, 1.0, 0.3679]", note: "Safe finite exponentials" },
          { line: 3, state: "[0.212, 0.576, 0.212]", note: "Rows sum cleanly to 1.0" },
        ],
      },
    ],
    interviewFacts: [
      "Subtracting max(logits) leaves softmax mathematically unchanged because $e^{x_i - c} / \\sum e^{x_j - c} = e^{x_i} / \\sum e^{x_j}$.",
      "Using `axis=-1, keepdims=True` makes softmax work identically on 1D vectors, 2D batches, and 3D attention matrices.",
      "Zero-norm embeddings in cosine similarity cause `0/0 = NaN` unless explicitly masked to `0.0`.",
    ],
    linkedChallengeIds: ["aiml-cosine-search", "aiml-stable-softmax"],
  },
  {
    id: "ml-llm-pipelines",
    slug: "llm-pipelines",
    title: "RAG Chunking, JSON Schema Guards & Rate Limiters",
    path: "ml-python",
    order: 13,
    prerequisites: ["py-dicts-hashing", "py-errors-files", "py-oop-classes"],
    whyItMatters:
      "Production AI engineering is 80% reliable infrastructure around models: chunking documents without loops/redundancy, sanitizing LLM JSON, and enforcing RPM quotas.",
    explainMarkdown: `Real LLM pipelines fail on boundary conditions:

1. **RAG Overlap Chunking:** Step by \`stride = chunk_size - overlap\` (require \`0 <= overlap < chunk_size\`), and \`break\` as soon as \`i + chunk_size >= len(words)\` so you don't emit redundant subset tail chunks.
2. **LLM JSON Guard:** Models wrap JSON in \`\`\`json fences and chatter. Slice from first \`{\` to last \`}\`, parse with \`json.loads\`, then validate required keys, non-bool numeric types, and value bounds.
3. **Sliding-Window Rate Limiter:** Maintain a \`collections.deque\` of timestamps per user and \`popleft()\` expired timestamps \`<= timestamp - window_seconds\` in $O(1)$ amortized time.`,
    memoryDiagram: {
      title: "Sliding Deque & Stride Overlap",
      variables: [
        { name: "chunks stride", pointsTo: "step = size - overlap", note: "Break when i + size >= len(words)" },
        { name: "deque per user", pointsTo: "popleft() <= t - window", note: "Rejected calls are NOT appended!" },
      ],
      caption: "Evicting expired entries from the left keeps rate-limiter checks O(1) amortized.",
    },
    workedExamples: [
      {
        title: "Evicting expired RPM timestamps",
        code: `cutoff = ts - self.window\nwhile q and q[0] <= cutoff:\n    q.popleft()`,
        steps: [
          { line: 1, state: "ts=11.0, window=10.0 -> cutoff=1.0", note: "Requests <= 1.0 are outside (1.0, 11.0]" },
          { line: 3, state: "q.popleft() removes 1.0", note: "Slot freed for new API request" },
        ],
      },
    ],
    interviewFacts: [
      "`overlap >= chunk_size` causes infinite loops or negative steps—always validate bounds upfront.",
      "`deque.popleft()` is $O(1)$ vs `list.pop(0)` which is $O(n)$.",
      "Always validate parsed LLM JSON field-by-field and guard `isinstance(val, bool)` before treating ints/floats as valid scores.",
    ],
    linkedChallengeIds: ["aiml-rag-chunker", "aiml-llm-json-guard", "aiml-rate-limiter"],
  },
  {
    id: "dsa-hashing-window",
    slug: "hashing-window",
    title: "Hash Lookup & Sliding Window Patterns",
    path: "dsa-python",
    order: 14,
    prerequisites: ["py-dicts-hashing", "py-loops-flow"],
    whyItMatters:
      "Recognizing when to use a complement dictionary or a rolling window turns brute-force $O(n^2)$ solutions into instant $O(n)$ passes.",
    explainMarkdown: `Two high-ROI patterns that replace nested loops:

1. **Complement Hash Map (Two-Sum Pattern):** Instead of scanning forward with a second loop, walk left-to-right storing \`seen[val] = idx\`, and check \`if target - val in seen:\` **before** inserting \`val\` (so an item never pairs with itself!).
2. **Fixed Sliding Window:** Compute the first \`k\` elements once, then shift one step at a time: \`win += arr[i] - arr[i - k]\`. Never initialize \`best = 0\` when negative values can appear—initialize \`best = win\`!`,
    memoryDiagram: {
      title: "O(n) Window Shift vs O(n*k) Resum",
      variables: [
        { name: "window_sum", pointsTo: "+ arr[i] - arr[i-k]", note: "Constant 2 operations per step" },
        { name: "seen (dict)", pointsTo: "{amount: earliest_idx}", note: "Check complement BEFORE inserting!" },
      ],
      caption: "Trading O(1) incremental arithmetic or O(n) hash space eliminates nested passes.",
    },
    workedExamples: [
      {
        title: "Single-pass pair lookup",
        code: `seen = {}\nfor j, val in enumerate(amounts):\n    if target - val in seen:\n        return (seen[target - val], j)\n    seen.setdefault(val, j)`,
        steps: [
          { line: 3, state: "Checks earlier indices only", note: "Guarantees i < j and i != j" },
          { line: 5, state: "setdefault keeps earliest idx", note: "Preserves deterministic pair order" },
        ],
      },
    ],
    interviewFacts: [
      "Check `need in seen` BEFORE inserting current element to avoid self-pairing when `target == 2 * val`.",
      "Initialize sliding-window max from the first real window `best = win`, never `0` (breaks on all-negative inputs).",
    ],
    linkedChallengeIds: ["logic-transaction-pair", "logic-sliding-window-throughput"],
  },
  {
    id: "dsa-stacks-intervals",
    slug: "stacks-intervals",
    title: "Stacks, Interval Merging & O(1) LRU Cache",
    path: "dsa-python",
    order: 15,
    prerequisites: ["dsa-hashing-window", "py-oop-classes"],
    whyItMatters:
      "Parsers use stacks, schedulers merge sorted intervals, and high-throughput caches combine hash maps with recency order.",
    explainMarkdown: `Three practical structures every engineer reaches for:

1. **Stack (LIFO):** Push openers \`([{\`; on a closer, verify the stack is non-empty and \`stack.pop() == pairs[ch]\`. End with \`len(stack) == 0\`.
2. **Intervals:** Sort by \`(start, end)\` into a fresh copy, then compare each interval ONLY against \`merged[-1]\`, extending end via \`max(prev_end, end)\`.
3. **LRU Cache:** Python's \`OrderedDict\` gives \`move_to_end(key)\` (mark MRU) and \`popitem(last=False)\` (evict LRU) in $O(1)$ time—remember to refresh recency on BOTH \`get\` and overwrite \`put\`!`,
    memoryDiagram: {
      title: "OrderedDict LRU Recency Queue",
      variables: [
        { name: "LRU (oldest)", pointsTo: "popped by popitem(last=False)", note: "Left end = least recently used" },
        { name: "MRU (newest)", pointsTo: "promoted by move_to_end(k)", note: "Right end = most recently used" },
      ],
      caption: "Both `get(k)` and `put(k, v)` move `k` to the MRU tail in O(1).",
    },
    workedExamples: [
      {
        title: "Greedy interval overlap check",
        code: `if start <= merged[-1][1]:\n    merged[-1] = (merged[-1][0], max(merged[-1][1], end))`,
        steps: [
          { line: 1, state: "(1, 5) then (2, 4)", note: "2 <= 5 -> overlap!" },
          { line: 2, state: "max(5, 4) -> (1, 5)", note: "Doesn't accidentally shrink enclosing range!" },
        ],
      },
    ],
    interviewFacts: [
      "Counting open/close brackets fails nested order like `'([)]'`; a stack enforces LIFO nesting.",
      "When merging intervals, always take `max(prev_end, end)` in case an interval sits completely inside the previous one.",
      "Updating an existing key in an LRU cache must NOT evict another key—it only updates value and promotes recency.",
    ],
    linkedChallengeIds: [
      "logic-bracket-validator",
      "logic-merge-gpu-intervals",
      "logic-lru-cache",
    ],
  },
  {
    id: "dsa-graphs-dag",
    slug: "graphs-dag",
    title: "Graphs, Topological Sort (Kahn's BFS) & Cycles",
    path: "dsa-python",
    order: 16,
    prerequisites: ["dsa-stacks-intervals"],
    whyItMatters:
      "Airflow, LangGraph, build systems, and ML pipelines model task dependencies as Directed Acyclic Graphs (DAGs).",
    explainMarkdown: `Given directed prerequisite edges \`(u, v)\` meaning \`u\` must run before \`v\`, **Kahn's Algorithm** finds a valid execution order AND detects cycles automatically:

1. Deduplicate edges with \`set(deps)\` so duplicate dependencies don't inflate \`in_degree\`.
2. Compute \`in_degree[v]\` (count of prerequisites waiting before \`v\`).
3. Put all \`in_degree == 0\` tasks into a **min-heap (\`heapq\`)** if deterministic alphabetical order is needed.
4. Pop smallest ready task, append to \`order\`, decrement neighbors' \`in_degree\`, push newly-zero tasks.
5. **Cycle check:** If \`len(order) != len(tasks)\`, a cycle blocked remaining nodes—raise \`ValueError\`!`,
    memoryDiagram: {
      title: "Kahn's In-Degree & Ready Heap",
      variables: [
        { name: "in_degree", pointsTo: "{'config': 0, 'load_data': 0, 'train': 2}", note: "Ready when 0" },
        { name: "ready (heapq)", pointsTo: "['config', 'load_data']", note: "Pops 'config' first alphabetically" },
      ],
      caption: "Nodes caught in a cycle never hit `in_degree == 0`, so `len(order) < len(tasks)` catches every cycle.",
    },
    workedExamples: [
      {
        title: "Processing dependencies cleanly",
        code: `cur = heapq.heappop(ready)\norder.append(cur)\nfor nxt in adj[cur]:\n    in_degree[nxt] -= 1\n    if in_degree[nxt] == 0:\n        heapq.heappush(ready, nxt)`,
        steps: [
          { line: 1, state: "Pops lexicographically smallest", note: "heapq ensures deterministic order" },
          { line: 4, state: "Unlocks dependent step", note: "Pushed once all prerequisites finish" },
        ],
      },
    ],
    interviewFacts: [
      "Deduplicating `(u, v)` edges prevents double-counting `in_degree`, which otherwise looks like a false cycle.",
      "`len(order) != len(tasks)` is an exact cycle detector in Kahn's topological sort.",
      "Swapping a `deque` for `heapq` turns arbitrary topological order into lexicographically smallest order in $O((V + E) \\log V)$.",
    ],
    linkedChallengeIds: ["logic-dag-execution-order"],
  },
];

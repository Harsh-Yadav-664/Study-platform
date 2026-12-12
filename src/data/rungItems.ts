import { RungItem } from "@/types/learning";

export const RUNG_ITEMS: RungItem[] = [
  // --- Skill 1: Variables & Object Identity ---
  {
    id: "rung-vars-predict",
    skillId: "py-vars-identity",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What does this snippet print?",
    code: `a = [10, 20]\nb = a\nc = [10, 20]\nb.append(30)\nprint(a == c, a is b, a is c)`,
    options: [
      "False True False",
      "True False False",
      "False False False",
      "True True False",
    ],
    correctOptionIndex: 0,
    explanation:
      "`b = a` binds `b` to the same list object, so `b.append(30)` changes `a` to `[10, 20, 30]`. `c` is a separate list `[10, 20]`, so `a == c` is `False`, `a is b` is `True`, and `a is c` is `False`.",
  },
  {
    id: "rung-vars-parsons",
    skillId: "py-vars-identity",
    type: "parsons_reorder",
    difficulty: "Beginner",
    prompt:
      "Reorder these lines so `clone_and_tag` copies `tags` safely without mutating the caller's list, and rejects booleans passed as counts:",
    linesToOrder: [
      "def clone_and_tag(tags: list[str], count: int) -> list[str]:",
      "    if isinstance(count, bool) or count < 0:",
      "        raise ValueError('Invalid count')",
      "    copied = list(tags)",
      "    copied.append(f'n={count}')",
      "    return copied",
    ],
    explanation:
      "Validate `isinstance(count, bool)` first (remember `bool` subclasses `int`!), copy `tags` with `list(tags)` before appending, then return the copy.",
  },
  {
    id: "rung-vars-fix",
    skillId: "py-vars-identity",
    type: "fix_bug",
    difficulty: "Beginner",
    prompt:
      "Fix `safe_is_valid_count(val)` so `True` and `False` are NOT accepted as valid integers, and `None` returns `False` instead of crashing.",
    starterCode: `def safe_is_valid_count(val) -> bool:
    # Bug: True passes isinstance(val, int)!
    return isinstance(val, int) and val >= 0
`,
    tests: [
      {
        id: "t1",
        name: "Accepts ints >= 0, rejects bools & None",
        description: "Rejects True/False/None and negative ints.",
        testCode: `assert safe_is_valid_count(0) is True
assert safe_is_valid_count(5) is True
assert safe_is_valid_count(-1) is False
assert safe_is_valid_count(True) is False
assert safe_is_valid_count(False) is False
assert safe_is_valid_count(None) is False`,
      },
    ],
    hintLadder: [
      "What does `isinstance(True, int)` evaluate to in Python?",
      "`bool` is a subclass of `int`, so `isinstance(True, int)` is `True`!",
      "Check `not isinstance(val, bool)` BEFORE or alongside `isinstance(val, int)`.",
      "Use `return isinstance(val, int) and not isinstance(val, bool) and val >= 0`.",
    ],
    explanation:
      "Because `bool` inherits from `int`, always exclude `isinstance(val, bool)` when validating integer inputs.",
  },
  {
    id: "rung-vars-explain",
    skillId: "py-vars-identity",
    type: "explain_back",
    difficulty: "Beginner",
    prompt:
      "In 1–2 plain sentences, explain the difference between `==` and `is` in Python (and when to use `is`).",
    rubricKeywords: ["value", "identity", "memory", "object", "none"],
    sampleAnswer:
      "`==` checks whether two objects have equal values, while `is` checks whether two variables point to the exact same object in memory—so use `is` for checks like `x is None`.",
    explanation:
      "Understanding value equality (`==`) vs memory identity (`is`) prevents aliasing surprises and `None` comparison bugs.",
  },
  {
    id: "rung-vars-check",
    skillId: "py-vars-identity",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check (no hints!): Write `replace_if_alias(a: list[int], b: list[int], new_val: int) -> tuple[list[int], list[int]]`. If `a` and `b` point to the exact same object in memory, make `b` a separate copy first, append `new_val` ONLY to `b`, and return `(a, b)`.",
    starterCode: `def replace_if_alias(a: list[int], b: list[int], new_val: int) -> tuple[list[int], list[int]]:
    pass
`,
    tests: [
      {
        id: "c1",
        name: "Breaks alias before mutating b",
        description: "When a is b, mutating b leaves a untouched.",
        testCode: `x = [1, 2]
y = x
out_a, out_b = replace_if_alias(x, y, 99)
assert out_a == [1, 2] and out_b == [1, 2, 99]
assert out_a is x and out_b is not x`,
      },
      {
        id: "c2",
        name: "Keeps separate list intact",
        description: "When a is not b, appends to b normally.",
        testCode: `x = [1, 2]
y = [1, 2]
out_a, out_b = replace_if_alias(x, y, 5)
assert out_a == [1, 2] and out_b == [1, 2, 5] and out_b is y`,
      },
    ],
    explanation:
      "Checking `if b is a: b = list(b)` isolates the alias before calling `b.append(new_val)`.",
  },

  // --- Skill 2: Loops & Flow ---
  {
    id: "rung-loops-predict",
    skillId: "py-loops-flow",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What is printed after this loop finishes?",
    code: `nums = [1, 2, 3]\nfor x in nums:\n    x = x * 10\nprint(nums)`,
    options: ["[1, 2, 3]", "[10, 20, 30]", "[1, 2, 3, 10, 20, 30]", "TypeError"],
    correctOptionIndex: 0,
    explanation:
      "Reassigning `x = x * 10` only rebinds the temporary loop variable `x`—it never modifies elements inside `nums`.",
  },
  {
    id: "rung-loops-parsons",
    skillId: "py-loops-flow",
    type: "parsons_reorder",
    difficulty: "Beginner",
    prompt: "Order these lines to return the first index where `actual` differs from `expected` (or `-1` if identical):",
    linesToOrder: [
      "def first_mismatch(expected: list[str], actual: list[str]) -> int:",
      "    for idx, (e, a) in enumerate(zip(expected, actual)):",
      "        if e != a:",
      "            return idx",
      "    if len(expected) != len(actual):",
      "        return min(len(expected), len(actual))",
      "    return -1",
    ],
    explanation:
      "Pairing `enumerate(zip(...))` walks both lists with their index cleanly, then checking length handles prefix mismatches.",
  },
  {
    id: "rung-loops-check",
    skillId: "py-loops-flow",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `weighted_score(weights: list[float], values: list[float]) -> float` using `zip`. Raise `ValueError` if lengths differ, otherwise return the rounded sum (2 decimals) of `w * v`.",
    starterCode: `def weighted_score(weights: list[float], values: list[float]) -> float:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Computes dot sum with zip",
        description: "Multiplies paired items and rounds to 2 decimals.",
        testCode: `assert weighted_score([0.2, 0.8], [100, 50]) == 60.0
assert weighted_score([], []) == 0.0`,
      },
      {
        id: "t2",
        name: "Rejects mismatched lengths",
        description: "Raises ValueError when lengths differ.",
        testCode: `try:
    weighted_score([1.0], [1.0, 2.0])
    assert False
except ValueError:
    pass`,
      },
    ],
    explanation:
      "`zip(weights, values, strict=True)` or checking `len(weights) != len(values)` ensures silent truncation never happens.",
  },

  // --- Skill 3: Strings & Slicing ---
  {
    id: "rung-strings-predict",
    skillId: "py-strings-slicing",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What does this evaluate to?",
    code: `s = "  Model_v2  "\ns.strip().lower()\nprint(s[:4])`,
    options: ['"  Mo"', '"mode"', '"Mode"', "IndexError"],
    correctOptionIndex: 0,
    explanation:
      "`s.strip().lower()` returns a new string that was NOT assigned back to `s`, so `s` still starts with two spaces (`'  Mo'`).",
  },
  {
    id: "rung-strings-check",
    skillId: "py-strings-slicing",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `clean_csv_row(row: str) -> list[str]` that splits on `','`, strips whitespace on each field, lowercases each field, and drops empty fields.",
    starterCode: `def clean_csv_row(row: str) -> list[str]:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Cleans spacing, casing, and empty entries",
        description: "Returns normalized non-empty tokens.",
        testCode: `assert clean_csv_row(" Python , , AI , ML ") == ["python", "ai", "ml"]
assert clean_csv_row("  ,  ") == []`,
      },
    ],
    explanation:
      "`[cell.strip().lower() for cell in row.split(',') if cell.strip()]` parses and filters cleanly in one expression.",
  },

  // --- Skill 4: Lists & Mutability ---
  {
    id: "rung-lists-predict",
    skillId: "py-lists-mutability",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "Watch closely—what does `nums` contain after this buggy loop?",
    code: `nums = [2, 4, 5, 6]\nfor n in nums:\n    if n % 2 == 0:\n        nums.remove(n)\nprint(nums)`,
    options: ["[5]", "[4, 5]", "[4, 6]", "ValueError"],
    correctOptionIndex: 1,
    explanation:
      "Removing `2` at index 0 shifts `4` to index 0, so the loop advances to index 1 (`5`) and skips `4` completely! Always use a comprehension to filter.",
  },
  {
    id: "rung-lists-fix",
    skillId: "py-lists-mutability",
    type: "fix_bug",
    difficulty: "Beginner",
    prompt:
      "Fix `remove_negatives(nums)` so it returns a new list with only `>= 0` numbers without mutating the original list or skipping elements.",
    starterCode: `def remove_negatives(nums: list[int]) -> list[int]:
    for n in nums:
        if n < 0:
            nums.remove(n)
    return nums
`,
    tests: [
      {
        id: "t1",
        name: "Removes consecutive negatives without mutating input",
        description: "Handles consecutive negatives like [-1, -2, 3].",
        testCode: `orig = [-1, -2, 3, -4, 0]
out = remove_negatives(orig)
assert out == [3, 0], f"Got {out}"
assert orig == [-1, -2, 3, -4, 0], "Input list was mutated!"`,
      },
    ],
    hintLadder: [
      "What happens when two negative numbers sit next to each other (`[-1, -2]`)?",
      "Mutating a list while iterating skips the next element AND mutates the caller's list.",
      "Replace the loop with a list comprehension that keeps non-negative numbers.",
      "Write: `return [n for n in nums if n >= 0]`.",
    ],
    explanation: "List comprehensions allocate a fresh list and never skip elements.",
  },
  {
    id: "rung-lists-explain",
    skillId: "py-lists-mutability",
    type: "explain_back",
    difficulty: "Beginner",
    prompt:
      "Explain why `b = a.copy()` is still risky if `a = [[1, 2], [3, 4]]` and what to use instead.",
    rubricKeywords: ["shallow", "nested", "reference", "deepcopy"],
    sampleAnswer:
      "`a.copy()` only makes a shallow copy of the outer list, so the nested inner lists still share references with `a`; use `copy.deepcopy(a)` to clone nested lists independently.",
    explanation:
      "Shallow copies only duplicate top-level references; nested mutable objects require `copy.deepcopy`.",
  },

  // --- Skill 5: Dicts & Hashing ---
  {
    id: "rung-dicts-predict",
    skillId: "py-dicts-hashing",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What happens when this code runs?",
    code: `seen = set()\nseen.add(("auth", 200))\nseen.add(["db", 500])\nprint(len(seen))`,
    options: ["2", "1", "TypeError: unhashable type: 'list'", "KeyError"],
    correctOptionIndex: 2,
    explanation:
      "Tuples of immutables are hashable and work in sets/dict keys, whereas mutable `list`s are unhashable and raise `TypeError`.",
  },
  {
    id: "rung-dicts-parsons",
    skillId: "py-dicts-hashing",
    type: "parsons_reorder",
    difficulty: "Beginner",
    prompt:
      "Arrange these lines to group `(dept, name)` pairs into `{dept: [names...]}` safely without `KeyError`:",
    linesToOrder: [
      "from collections import defaultdict",
      "def group_by_dept(pairs: list[tuple[str, str]]) -> dict[str, list[str]]:",
      "    grouped: dict[str, list[str]] = defaultdict(list)",
      "    for dept, name in pairs:",
      "        grouped[dept].append(name)",
      "    return dict(grouped)",
    ],
    explanation: "`defaultdict(list)` initializes missing keys automatically on first access.",
  },
  {
    id: "rung-dicts-check",
    skillId: "py-dicts-hashing",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `has_duplicates(items: list[str]) -> bool` running in $O(n)$ time using a `set`.",
    starterCode: `def has_duplicates(items: list[str]) -> bool:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Detects duplicates in O(n)",
        description: "Returns True when any item repeats, False otherwise.",
        testCode: `assert has_duplicates(["a", "b", "a"]) is True
assert has_duplicates(["a", "b", "c"]) is False
assert has_duplicates([]) is False`,
      },
    ],
    explanation: "`len(set(items)) != len(items)` (or early return with a `seen = set()`) runs in $O(n)$.",
  },

  // --- Skill 6: Functions & Scope ---
  {
    id: "rung-fn-predict",
    skillId: "py-functions-scope",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What does the second call print?",
    code: `def add_tag(tag, box=[]):\n    box.append(tag)\n    return box\n\nadd_tag("a")\nprint(add_tag("b"))`,
    options: ["['b']", "['a', 'b']", "['a']", "TypeError"],
    correctOptionIndex: 1,
    explanation:
      "Default `box=[]` is evaluated ONCE when `def` executes, so both calls mutate the exact same list!",
  },
  {
    id: "rung-fn-fix",
    skillId: "py-functions-scope",
    type: "fix_bug",
    difficulty: "Beginner",
    prompt:
      "Fix `append_log(entry, history=[])` so calling `append_log('x')` followed by `append_log('y')` returns independent lists.",
    starterCode: `def append_log(entry: str, history: list[str] = []) -> list[str]:
    history.append(entry)
    return history
`,
    tests: [
      {
        id: "t1",
        name: "Isolates default calls",
        description: "Each omitted history gets its own list.",
        testCode: `a = append_log("start")
b = append_log("next")
assert a == ["start"] and b == ["next"]
c = ["init"]
assert append_log("done", c) == ["init", "done"]`,
      },
    ],
    hintLadder: [
      "Change the default parameter from `[]` to `None`.",
      "If `history is None`, assign a brand-new `[]` inside the function body.",
      "Signature: `def append_log(entry: str, history: list[str] | None = None) -> list[str]:`",
      "Inside: `if history is None: history = []` before `history.append(entry)`.",
    ],
    explanation: "Using `None` as sentinel allocates a fresh list per call when omitted.",
  },
  {
    id: "rung-fn-check",
    skillId: "py-functions-scope",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `format_summary(title: str, *items: str, **meta) -> dict` returning `{'title': title, 'items': list(items), 'meta': meta}`.",
    starterCode: `def format_summary(title: str, *items: str, **meta) -> dict:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Forwards *args and **kwargs cleanly",
        description: "Packs positional args into list and keyword args into dict.",
        testCode: `res = format_summary("Build", "lint", "test", env="prod", ok=True)
assert res == {"title": "Build", "items": ["lint", "test"], "meta": {"env": "prod", "ok": True}}`,
      },
    ],
    explanation: "`*items` captures positional arguments as a tuple and `**meta` captures keywords as a dict.",
  },

  // --- Skill 7: Errors & Defensive Parsing ---
  {
    id: "rung-err-predict",
    skillId: "py-errors-files",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "What happens when `parse('abc')` runs?",
    code: `def parse(s):\n    try:\n        return int(s)\n    except ValueError:\n        return -1\nprint(parse("abc"))`,
    options: ["-1", "ValueError", "None", "0"],
    correctOptionIndex: 0,
    explanation: "`int('abc')` raises `ValueError`, which is caught cleanly and returns `-1`.",
  },
  {
    id: "rung-err-check",
    skillId: "py-errors-files",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `safe_divide(a, b) -> float | None` that returns `a / b`, or `None` if `b == 0` or either value is a `bool` or non-numeric.",
    starterCode: `def safe_divide(a, b) -> float | None:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Divides safely and returns None on zero/bool/bad types",
        description: "Handles clean numbers, zero division, strings, and bools.",
        testCode: `assert safe_divide(10, 4) == 2.5
assert safe_divide(10, 0) is None
assert safe_divide(True, 2) is None
assert safe_divide("x", 2) is None`,
      },
    ],
    explanation: "Explicitly reject `bool` first, then catch `(TypeError, ZeroDivisionError)`.",
  },

  // --- Skill 8: OOP & Classes ---
  {
    id: "rung-oop-predict",
    skillId: "py-oop-classes",
    type: "predict_output",
    difficulty: "Intermediate",
    prompt: "What happens on line 6?",
    code: `class Wallet:\n    def __init__(self, bal=0):\n        self.bal = bal\n    def pay(self, amt):\n        if amt > self.bal: raise ValueError("low")\n        self.bal -= amt\nw = Wallet(10)\ntry:\n    w.pay(50)\nexcept ValueError:\n    pass\nprint(w.bal)`,
    options: ["10", "-40", "0", "None"],
    correctOptionIndex: 0,
    explanation:
      "Because `pay` validates `amt > self.bal` BEFORE subtracting `self.bal -= amt`, the failed payment leaves `w.bal` safely at `10`.",
  },
  {
    id: "rung-oop-parsons",
    skillId: "py-oop-classes",
    type: "parsons_reorder",
    difficulty: "Intermediate",
    prompt: "Order these `@dataclass` lines to create an immutable `OrderLine` with a safe default empty tags list:",
    linesToOrder: [
      "from dataclasses import dataclass, field",
      "@dataclass(frozen=True)",
      "class OrderLine:",
      "    sku: str",
      "    qty: int",
      "    tags: list[str] = field(default_factory=list)",
    ],
    explanation:
      "Dataclasses forbid `tags: list[str] = []` directly and require `field(default_factory=list)` for mutable defaults.",
  },
  {
    id: "rung-oop-check",
    skillId: "py-oop-classes",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    prompt:
      "Unaided Check: Implement `BankAccount(owner: str, balance: float = 0.0)` with `deposit(amt)` (reject `<= 0`) and `withdraw(amt)` (reject `<= 0` or `> balance` without changing balance).",
    starterCode: `class BankAccount:
    def __init__(self, owner: str, balance: float = 0.0):
        pass

    def deposit(self, amt: float) -> float:
        pass

    def withdraw(self, amt: float) -> float:
        pass
`,
    tests: [
      {
        id: "t1",
        name: "Enforces balance invariants",
        description: "Deposits and valid withdrawals update balance; invalid ones raise ValueError.",
        testCode: `acc = BankAccount("Harsh", 100)
assert acc.deposit(50) == 150
assert acc.withdraw(40) == 110
try:
    acc.withdraw(500)
    assert False
except ValueError:
    assert acc.balance == 110`,
      },
    ],
    explanation: "Validate every precondition before mutating `self.balance`.",
  },

  // --- Skill 9: Generators ---
  {
    id: "rung-gen-predict",
    skillId: "py-iterators-generators",
    type: "predict_output",
    difficulty: "Intermediate",
    prompt: "What does `print(list(g), list(g))` print?",
    code: `g = (x * 2 for x in [1, 2])\nprint(list(g), list(g))`,
    options: ["[2, 4] []", "[2, 4] [2, 4]", "[] []", "StopIteration"],
    correctOptionIndex: 0,
    explanation: "Generators exhaust after one full pass, so the second `list(g)` yields `[]`.",
  },
  {
    id: "rung-gen-check",
    skillId: "py-iterators-generators",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    prompt:
      "Unaided Check: Write a lazy generator `even_squares(nums)` using `yield` that produces `n * n` for even integers in `nums`.",
    starterCode: `def even_squares(nums):
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Yields lazily without consuming full iterable upfront",
        description: "Works on generator input and returns iterator.",
        testCode: `g = even_squares(i for i in range(6))
assert next(g) == 0
assert next(g) == 4
assert list(g) == [16]`,
      },
    ],
    explanation: "Using `if n % 2 == 0: yield n * n` keeps memory at O(1).",
  },

  // --- Skill 10: Decorators ---
  {
    id: "rung-dec-explain",
    skillId: "py-decorators-typing",
    type: "explain_back",
    difficulty: "Intermediate",
    prompt: "Why should you always put `@functools.wraps(func)` on a decorator's inner wrapper function?",
    rubricKeywords: ["name", "metadata", "doc", "preserve", "wrapper"],
    sampleAnswer:
      "`@wraps(func)` copies the original function's `__name__`, `__doc__`, and signature metadata onto the returned `wrapper`, preventing debugging and FastAPI reflection issues.",
    explanation: "Preserving function identity metadata avoids broken docs, logs, and FastAPI route names.",
  },
  {
    id: "rung-dec-check",
    skillId: "py-decorators-typing",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    prompt:
      "Unaided Check: Write a decorator `@ensure_non_empty_str` using `wraps` that raises `ValueError` if the first positional argument is not a non-empty stripped string, otherwise forwards `*args, **kwargs`.",
    starterCode: `from functools import wraps

def ensure_non_empty_str(func):
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Guards first argument and preserves __name__",
        description: "Allows valid strings and rejects blank strings.",
        testCode: `@ensure_non_empty_str
def greet(name: str, excited: bool = False) -> str:
    return f"Hi {name.strip()}" + ("!" if excited else "")

assert greet.__name__ == "greet"
assert greet(" Harsh ", excited=True) == "Hi Harsh!"
try:
    greet("   ")
    assert False
except ValueError:
    pass`,
      },
    ],
    explanation: "Check `if not args or not isinstance(args[0], str) or not args[0].strip(): raise ValueError(...)` inside the `@wraps(func)` wrapper.",
  },

  // --- Skill 11: NumPy Vectorization ---
  {
    id: "rung-np-predict",
    skillId: "ml-numpy-broadcasting",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "If `X` has shape `(4, 3)`, what is the shape of `X.mean(axis=0)`?",
    code: `import numpy as np\nX = np.zeros((4, 3))\nprint(X.mean(axis=0).shape)`,
    options: ["(3,)", "(4,)", "(4, 1)", "()"],
    correctOptionIndex: 0,
    explanation: "`axis=0` collapses the 4 rows, producing 1 column-mean per feature: shape `(3,)`.",
  },
  {
    id: "rung-np-fix",
    skillId: "ml-numpy-broadcasting",
    type: "fix_bug",
    difficulty: "Intermediate",
    requiresNumpy: true,
    prompt:
      "Fix `row_normalize(X)` so each row sums to `1.0`—right now `X.sum(axis=1)` produces shape `(B,)` instead of `(B, 1)`, causing a broadcast `ValueError`!",
    starterCode: `import numpy as np

def row_normalize(X: np.ndarray) -> np.ndarray:
    row_sums = X.sum(axis=1)
    return X / row_sums
`,
    tests: [
      {
        id: "t1",
        name: "Broadcasts row sums cleanly along (B, 1)",
        description: "Normalizes each row to sum to 1.0.",
        testCode: `import numpy as np
X = np.array([[2.0, 2.0, 4.0], [1.0, 3.0, 0.0]])
out = row_normalize(X)
assert np.allclose(out.sum(axis=1), [1.0, 1.0])`,
      },
    ],
    hintLadder: [
      "Compare shapes: `X` is `(2, 3)`, while `X.sum(axis=1)` is `(2,)`.",
      "NumPy aligns trailing dimensions right-to-left: `(2, 3)` cannot broadcast with `(2,)`!",
      "Pass `keepdims=True` to `X.sum(axis=1, keepdims=True)` so shape becomes `(2, 1)`.",
      "Write `row_sums = X.sum(axis=1, keepdims=True)`.",
    ],
    explanation: "`keepdims=True` turns `(B,)` into `(B, 1)` so division broadcasts across all columns.",
  },
  {
    id: "rung-np-check",
    skillId: "ml-numpy-broadcasting",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    requiresNumpy: true,
    prompt:
      "Unaided Check: Write vectorized `clip_and_scale(X: np.ndarray, low: float, high: float) -> np.ndarray` (no Python loops!) that clips values to `[low, high]` and scales them into `[0.0, 1.0]` via `(clipped - low) / (high - low)`.",
    starterCode: `import numpy as np

def clip_and_scale(X: np.ndarray, low: float, high: float) -> np.ndarray:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Clips and scales array cleanly",
        description: "Values outside [low, high] clamp to 0.0 and 1.0.",
        testCode: `import numpy as np
arr = np.array([[-5.0, 5.0, 15.0]])
out = clip_and_scale(arr, 0.0, 10.0)
assert np.allclose(out, [[0.0, 0.5, 1.0]])`,
      },
    ],
    explanation: "`np.clip(X, low, high)` followed by `(clipped - low) / (high - low)` runs in pure C speed.",
  },

  // --- Skill 12: Embeddings & Softmax ---
  {
    id: "rung-emb-explain",
    skillId: "ml-embeddings-math",
    type: "explain_back",
    difficulty: "Intermediate",
    prompt:
      "Why do we subtract `max(logits)` before computing `exp(logits)` in softmax, and why doesn't it change the final probabilities?",
    rubricKeywords: ["overflow", "inf", "constant", "cancel", "exponent"],
    sampleAnswer:
      "Subtracting `max(logits)` keeps all exponents <= 0 so `exp` never overflows to `inf`/`NaN`, and the common factor $e^{-c}$ cancels cleanly between numerator and denominator.",
    explanation: "The max-shift trick makes softmax numerically stable across arbitrary logit magnitudes.",
  },
  {
    id: "rung-emb-check",
    skillId: "ml-embeddings-math",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    requiresNumpy: true,
    prompt:
      "Unaided Check: Write vectorized `l2_normalize(M: np.ndarray) -> np.ndarray` for a 2D matrix `(N, D)` so each non-zero row has Euclidean norm `1.0` (and zero rows stay `0.0`, no `NaN`).",
    starterCode: `import numpy as np

def l2_normalize(M: np.ndarray) -> np.ndarray:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Unit-normalizes rows and guards zero rows",
        description: "Non-zero rows get norm 1.0; zero rows remain 0.0.",
        testCode: `import numpy as np
M = np.array([[3.0, 4.0], [0.0, 0.0]])
out = l2_normalize(M)
assert np.allclose(out[0], [0.6, 0.8])
assert np.allclose(out[1], [0.0, 0.0])`,
      },
    ],
    explanation: "Compute `norms = np.linalg.norm(M, axis=1, keepdims=True)` and divide by `np.where(norms == 0, 1.0, norms)`.",
  },

  // --- Skill 13: LLM Pipelines ---
  {
    id: "rung-llm-parsons",
    skillId: "ml-llm-pipelines",
    type: "parsons_reorder",
    difficulty: "Intermediate",
    prompt: "Order these steps to safely extract JSON from markdown-wrapped LLM text:",
    linesToOrder: [
      "import json",
      "def extract_json_dict(raw: str) -> dict:",
      "    start, end = raw.find('{'), raw.rfind('}')",
      "    if start == -1 or end < start:",
      "        raise ValueError('No JSON object found')",
      "    data = json.loads(raw[start : end + 1])",
      "    return data",
    ],
    explanation: "Locating `{` and `}` strips conversational prose and markdown fences reliably.",
  },
  {
    id: "rung-llm-check",
    skillId: "ml-llm-pipelines",
    type: "unaided_check",
    difficulty: "Job-Ready",
    isCheck: true,
    prompt:
      "Unaided Check: Write `backoff_delay(attempt: int, base: float = 0.5, cap: float = 8.0) -> float` computing exponential backoff `min(cap, base * (2 ** attempt))` (raise `ValueError` if `attempt < 0`).",
    starterCode: `def backoff_delay(attempt: int, base: float = 0.5, cap: float = 8.0) -> float:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Computes capped exponential backoff",
        description: "Grows 0.5 -> 1.0 -> 2.0 ... capped at 8.0.",
        testCode: `assert backoff_delay(0) == 0.5
assert backoff_delay(2) == 2.0
assert backoff_delay(10) == 8.0`,
      },
    ],
    explanation: "Capped exponential backoff prevents thundering-herd retries against rate-limited LLM APIs.",
  },

  // --- Skill 14: Hashing & Sliding Window ---
  {
    id: "rung-dsa-hw-predict",
    skillId: "dsa-hashing-window",
    type: "predict_output",
    difficulty: "Beginner",
    prompt: "Why does `find_pair([5, 2, 9], 10)` return `(0, 0)` in this buggy code?",
    code: `def find_pair(nums, target):\n    pos = {v: i for i, v in enumerate(nums)}\n    for i, v in enumerate(nums):\n        if target - v in pos:\n            return (i, pos[target - v])\nprint(find_pair([5, 2, 9], 10))`,
    options: [
      "Because 5 pairs with itself before checking i != pos[need]",
      "Because dict comprehension reverses order",
      "Because 10 is even",
      "KeyError",
    ],
    correctOptionIndex: 0,
    explanation:
      "Pre-filling `pos` lets `5` at index `0` match `10 - 5 = 5` at index `0`! Checking `need in seen` BEFORE inserting avoids self-pairing automatically.",
  },
  {
    id: "rung-dsa-hw-check",
    skillId: "dsa-hashing-window",
    type: "unaided_check",
    difficulty: "Beginner",
    isCheck: true,
    prompt:
      "Unaided Check: Write `max_k_sum(nums: list[int], k: int) -> int` in $O(n)$ sliding-window time (supporting negative values! Raise `ValueError` if `k <= 0 or k > len(nums)`).",
    starterCode: `def max_k_sum(nums: list[int], k: int) -> int:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Sliding window handles negatives",
        description: "Finds max subarray sum of exact length k.",
        testCode: `assert max_k_sum([-4, -1, -7], 2) == -5
assert max_k_sum([3, 1, 8, 2], 2) == 10`,
      },
    ],
    explanation: "Seed `best = win = sum(nums[:k])`, then slide with `win += nums[i] - nums[i - k]`.",
  },

  // --- Skill 15: Stacks, Intervals & LRU ---
  {
    id: "rung-dsa-si-predict",
    skillId: "dsa-stacks-intervals",
    type: "predict_output",
    difficulty: "Intermediate",
    prompt: "What happens if an interval merger sets `merged[-1] = (prev_start, end)` instead of `max(prev_end, end)` on `[(1, 10), (2, 4)]`?",
    code: `iv = [(1, 10), (2, 4)]\n# buggy: merged[-1] = (prev_start, end)`,
    options: [
      "Shrinks (1, 10) down to (1, 4)!",
      "Produces [(1, 10), (2, 4)]",
      "Raises IndexError",
      "Works identically",
    ],
    correctOptionIndex: 0,
    explanation: "Nested intervals require `max(prev_end, end)` so the outer bound isn't lost.",
  },
  {
    id: "rung-dsa-si-check",
    skillId: "dsa-stacks-intervals",
    type: "unaided_check",
    difficulty: "Intermediate",
    isCheck: true,
    prompt:
      "Unaided Check: Write `min_removals_to_balance(s: str) -> int` counting minimum unmatched `'('` or `')'` parentheses that would need removal to balance `s`.",
    starterCode: `def min_removals_to_balance(s: str) -> int:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Counts unmatched openers and closers",
        description: "Balances parens accurately.",
        testCode: `assert min_removals_to_balance("())(") == 2
assert min_removals_to_balance("(())") == 0
assert min_removals_to_balance(")))") == 3`,
      },
    ],
    explanation: "Track unmatched `open_count` and unmatched `close_count` in one pass—their sum is the exact minimum removals.",
  },

  // --- Skill 16: Graphs & DAGs ---
  {
    id: "rung-dsa-dag-explain",
    skillId: "dsa-graphs-dag",
    type: "explain_back",
    difficulty: "Job-Ready",
    prompt:
      "In Kahn's topological sort algorithm, how do you know for sure that the dependency graph contains a cycle?",
    rubricKeywords: ["len", "tasks", "in_degree", "zero", "cycle", "fewer"],
    sampleAnswer:
      "Nodes inside a cycle never drop to `in_degree == 0`, so the BFS stops early with `len(order) < len(tasks)`.",
    explanation: "Comparing emitted node count against total node count detects any cycle cleanly in $O(1)$.",
  },
  {
    id: "rung-dsa-dag-check",
    skillId: "dsa-graphs-dag",
    type: "unaided_check",
    difficulty: "Job-Ready",
    isCheck: true,
    prompt:
      "Unaided Check: Write `has_cycle(nodes: list[str], edges: list[tuple[str, str]]) -> bool` using Kahn's `in_degree` BFS to return `True` if any cycle exists.",
    starterCode: `from collections import defaultdict, deque

def has_cycle(nodes: list[str], edges: list[tuple[str, str]]) -> bool:
    pass
`,
    tests: [
      {
        id: "t1",
        name: "Detects cycles vs valid DAGs",
        description: "Returns True on cycle, False on acyclic graph.",
        testCode: `assert has_cycle(["a", "b", "c"], [("a", "b"), ("b", "c")]) is False
assert has_cycle(["a", "b", "c"], [("a", "b"), ("b", "c"), ("c", "a")]) is True`,
      },
    ],
    explanation: "Run Kahn's `in_degree == 0` queue and return `visited != len(nodes)`.",
  },
];

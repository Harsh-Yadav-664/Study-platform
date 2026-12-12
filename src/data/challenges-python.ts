import { Challenge } from "@/types/learning";

export const PYTHON_CHALLENGES: Challenge[] = [
  {
    id: "py-safe-config-merge",
    track: "python-core",
    moduleId: "py-foundations",
    order: 1,
    title: "Safe Config Merger & Mutability Guard",
    difficulty: "Beginner",
    estimatedMinutes: 10,
    tags: ["dicts", "mutability", "functions", "interview-classic"],
    prompt: `Build two functions for a deployment config service:

1. \`merge_configs(defaults: dict, overrides: dict | None = None) -> dict\`
   - Return a **brand-new** dictionary combining \`defaults\` and \`overrides\`.
   - Values in \`overrides\` overwrite keys in \`defaults\`.
   - **Critical rule:** Neither \`defaults\` nor \`overrides\` may be mutated! If a value in \`defaults\` is a list (e.g., \`"hosts": ["localhost"]\`) and is NOT overridden, mutating the returned dict's list must NOT mutate \`defaults\`.

2. \`register_tag(tag: str, bucket: list[str] | None = None) -> list[str]\`
   - Append \`tag\` (lowercased and stripped) to \`bucket\` if provided, or create a fresh list if \`bucket is None\`.
   - Do NOT fall into Python's mutable default argument bug!`,
    whyItMatters:
      "Mutable default arguments and shallow-copy aliasing are top-3 Python interview traps and cause real production config leaks.",
    conceptCard: {
      mentalModel:
        "In Python, variables are labels pointing to objects. `b = a` or `a.copy()` only copies the outer container—nested lists inside still point to the original memory!",
      modernSnippetTitle: "Safe cloning + None default idiom",
      modernSnippet: `import copy

def make_record(name: str, tags: list[str] | None = None) -> dict:
    clean_tags = [] if tags is None else list(tags)
    return {"name": name, "tags": clean_tags}`,
      commonPitfalls: [
        "Writing `def register_tag(tag, bucket=[]):` shares the same list across calls forever.",
        "Using `{**defaults, **overrides}` is shallow—nested lists inside `defaults` still share references unless `copy.deepcopy` is used.",
      ],
    },
    approaches: [
      {
        id: "shallow-assign",
        title: "Use `result = defaults` and update in place",
        complexity: "O(n) time, buggy aliasing",
        summary: "Assign `defaults` to a variable and loop over `overrides` to set keys.",
        isOptimal: false,
        feedback:
          "Watch out! `result = defaults` does NOT create a new dictionary—it mutates the caller's `defaults` dict directly.",
      },
      {
        id: "deepcopy-merge",
        title: "Deep copy defaults + apply overrides + `None` guard",
        complexity: "O(N) deep copy time & space",
        summary: "Use `copy.deepcopy(defaults)` so nested lists are isolated, merge `overrides or {}`, and default `bucket=None`.",
        isOptimal: true,
        feedback:
          "Spot on! `copy.deepcopy` isolates nested lists/dicts, and `bucket: list[str] | None = None` prevents shared state across calls.",
      },
      {
        id: "shallow-copy",
        title: "Use `defaults.copy()` and `bucket=[]`",
        complexity: "O(n) time, subtle bugs",
        summary: "Copy only top-level keys with `.copy()` and use `[]` as default parameter.",
        isOptimal: false,
        feedback:
          "Close, but `.copy()` leaves nested lists linked to `defaults`, and `bucket=[]` triggers Python's infamous mutable default trap.",
      },
    ],
    starterCode: `import copy

def merge_configs(defaults: dict, overrides: dict | None = None) -> dict:
    # TODO: Return a safe merged dictionary without mutating inputs or sharing nested lists
    pass

def register_tag(tag: str, bucket: list[str] | None = None) -> list[str]:
    # TODO: Normalize tag (strip + lower) and append safely
    pass
`,
    astRules: {
      checks: ["no_mutable_default"],
      requiredFunctions: ["merge_configs", "register_tag"],
    },
    tests: [
      {
        id: "t1",
        name: "Basic merge with overrides",
        description: "Overrides replace matching keys and keep untouched defaults.",
        testCode: `base = {"env": "dev", "retries": 3, "hosts": ["a"]}
res = merge_configs(base, {"env": "prod"})
assert res == {"env": "prod", "retries": 3, "hosts": ["a"]}, f"Got {res}"`,
      },
      {
        id: "t2",
        name: "Immutability of defaults & nested lists",
        description: "Mutating returned nested list must not alter defaults.",
        testCode: `base = {"hosts": ["127.0.0.1"], "port": 8000}
res = merge_configs(base, None)
res["hosts"].append("10.0.0.2")
res["port"] = 9000
assert base["hosts"] == ["127.0.0.1"], "Mutating res['hosts'] leaked into base!"
assert base["port"] == 8000, "Mutating res['port'] leaked into base!"`,
        failureHint: "Did you use `copy.deepcopy(defaults)` before merging `overrides`?",
      },
      {
        id: "t3",
        name: "No mutable default trap on register_tag",
        description: "Repeated calls without bucket argument must return independent lists.",
        testCode: `first = register_tag("  Python ")
second = register_tag("AI")
assert first == ["python"], f"Expected ['python'], got {first}"
assert second == ["ai"], f"Mutable default leak! Expected ['ai'], got {second}"`,
        failureHint: "Use `if bucket is None: bucket = []` instead of keeping a shared list.",
      },
      {
        id: "t4",
        name: "Appends cleanly to caller-provided bucket",
        description: "When a bucket list is passed, appends normalized tag to it.",
        isHidden: true,
        testCode: `existing = ["ml"]
out = register_tag("  NumPy\\n", existing)
assert out == ["ml", "numpy"] and out is existing`,
      },
    ],
    hints: [
      "Think about what `defaults.copy()` fails to copy: if `defaults['hosts']` is a list, a shallow copy shares that exact list.",
      "Import `copy` and start `merged = copy.deepcopy(defaults)`. If `overrides` is not None, update `merged` with `copy.deepcopy(overrides)`.",
      "For `register_tag`, set `if bucket is None: bucket = []`, then `bucket.append(tag.strip().lower())` and `return bucket`.",
    ],
    referenceSolution: `import copy

def merge_configs(defaults: dict, overrides: dict | None = None) -> dict:
    merged = copy.deepcopy(defaults)
    if overrides:
        for k, v in overrides.items():
            merged[k] = copy.deepcopy(v)
    return merged

def register_tag(tag: str, bucket: list[str] | None = None) -> list[str]:
    if bucket is None:
        bucket = []
    bucket.append(tag.strip().lower())
    return bucket
`,
    solutionExplanation:
      "`copy.deepcopy` ensures nested mutable structures like lists/dicts are completely detached from the inputs, while `bucket=None` avoids creating a single list shared across function calls.",
  },
  {
    id: "py-log-aggregator",
    track: "python-core",
    moduleId: "py-foundations",
    order: 2,
    title: "Service Log Parser & Error Ranker",
    difficulty: "Beginner",
    estimatedMinutes: 12,
    tags: ["strings", "collections", "sorting", "dict"],
    prompt: `You are given raw server log lines formatted like:
\`"2026-10-01 | ERROR | auth | Token expired"\`
(Note: some lines may have extra whitespace or be blank/malformed.)

Write \`summarize_logs(lines: list[str], top_k: int = 2) -> dict\`:
- Parse each non-empty line that has at least 3 \`|\`-separated parts: \`timestamp | level | service | message\`.
- Normalize \`level\` and \`service\` with \`.strip()\`.
- Count how many total valid entries exist per \`level\` (uppercased, e.g. \`"INFO"\`, \`"ERROR"\`).
- Track \`"ERROR"\` counts per \`service\` (lowercased) and return \`top_error_services\` as a list of \`(service, count)\` tuples:
  - Sorted by **highest count descending**, then **service name alphabetically ascending** on ties.
  - Truncated to at most \`top_k\` items.
- Return \`{"levels": dict, "top_error_services": list[tuple[str, int]]}\`.`,
    whyItMatters:
      "String parsing + grouping + multi-key sorting (`key=lambda x: (-x[1], x[0])`) appears in almost every Python backend & data screening round.",
    conceptCard: {
      mentalModel:
        "Break data pipelines into 3 clean steps: Filter/Parse -> Accumulate into Counters/defaultdict -> Sort with a tuple key.",
      modernSnippetTitle: "Multi-key tuple sorting in Python",
      modernSnippet: `from collections import Counter

counts = Counter(["auth", "db", "auth", "api"])
# Primary: count desc (-item[1]), Secondary: name asc (item[0])
ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))`,
      commonPitfalls: [
        "Using `reverse=True` flips BOTH count and alphabetical tie-breaker! Using `-count` in the tuple avoids reversing the string order.",
        "Forgetting to skip empty lines or malformed lines without crashing on unpacking.",
      ],
    },
    approaches: [
      {
        id: "counter-tuple-sort",
        title: "Split + validate parts -> `Counter` -> tuple-key `sorted()`",
        complexity: "O(N + S log S) time",
        summary: "Parse line parts safely, accumulate level & error-service Counters, and sort with `(-count, service)`.",
        isOptimal: true,
        feedback: "Clean, readable, and handles tie-breaking accurately without `reverse=True` mistakes.",
      },
      {
        id: "manual-bubble-sort",
        title: "Dict + manual selection sort for top K",
        complexity: "O(N + S²)",
        summary: "Count into plain dicts and write nested loops to find max K services.",
        isOptimal: false,
        feedback: "Works, but Python's built-in `sorted(..., key=...)` is faster (Timsort in C) and much less error-prone.",
      },
    ],
    starterCode: `from collections import Counter

def summarize_logs(lines: list[str], top_k: int = 2) -> dict:
    # TODO: Parse valid log lines, count levels, and rank top error services
    pass
`,
    astRules: {
      requiredFunctions: ["summarize_logs"],
    },
    tests: [
      {
        id: "t1",
        name: "Basic level counts and top error ranking",
        description: "Counts INFO/ERROR levels and returns top_k error services.",
        testCode: `logs = [
    "2026-01-01 | ERROR | auth | Bad token",
    "2026-01-01 | INFO  | billing | Paid",
    "2026-01-01 | ERROR | db | Timeout",
    "2026-01-01 | ERROR | auth | Missing header",
]
res = summarize_logs(logs, top_k=2)
assert res["levels"] == {"ERROR": 3, "INFO": 1}, f"Got levels={res['levels']}"
assert res["top_error_services"] == [("auth", 2), ("db", 1)], f"Got {res['top_error_services']}"`,
      },
      {
        id: "t2",
        name: "Alphabetical tie-breaking",
        description: "When two services have equal error counts, sort service name A-Z.",
        testCode: `logs = [
    "t1 | error | zeta | fail",
    "t2 | ERROR | alpha | fail",
    "t3 | error | beta | fail",
]
res = summarize_logs(logs, top_k=2)
assert res["top_error_services"] == [("alpha", 1), ("beta", 1)], f"Got {res['top_error_services']}"`,
        failureHint: "Use `key=lambda kv: (-kv[1], kv[0])` instead of `reverse=True`!",
      },
      {
        id: "t3",
        name: "Handles blank and malformed lines safely",
        description: "Ignores blank lines or lines with < 3 pipe parts.",
        isHidden: true,
        testCode: `logs = ["", "   ", "corrupt line without pipes", "t1 | WARN | cache | Low mem"]
res = summarize_logs(logs, top_k=3)
assert res == {"levels": {"WARN": 1}, "top_error_services": []}, f"Got {res}"`,
      },
    ],
    hints: [
      "Loop through `lines`, skip `if not line.strip(): continue`, and split with `parts = [p.strip() for p in line.split('|')]`. Skip if `len(parts) < 3`.",
      "Normalize `level = parts[1].upper()` and `service = parts[2].lower()`. Increment `level_counts[level] += 1`.",
      "When `level == 'ERROR'`, increment `err_counts[service] += 1`. At the end, slice `sorted(err_counts.items(), key=lambda x: (-x[1], x[0]))[:top_k]`.",
    ],
    referenceSolution: `from collections import Counter

def summarize_logs(lines: list[str], top_k: int = 2) -> dict:
    levels = Counter()
    error_services = Counter()

    for line in lines:
        if not line.strip():
            continue
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 3:
            continue
        level = parts[1].upper()
        service = parts[2].lower()
        levels[level] += 1
        if level == "ERROR":
            error_services[service] += 1

    ranked = sorted(error_services.items(), key=lambda item: (-item[1], item[0]))[:top_k]
    return {
        "levels": dict(levels),
        "top_error_services": ranked,
    }
`,
    solutionExplanation:
      "Splitting with `.strip()` per token prevents whitespace mismatches, while `(-count, name)` handles descending count with ascending alphabetical tie-breaking in a single expression.",
  },
  {
    id: "py-car-showroom-oop",
    track: "python-core",
    moduleId: "py-oop-systems",
    order: 3,
    title: "Car Showroom & Order Engine (Practical OOP)",
    difficulty: "Intermediate",
    estimatedMinutes: 18,
    tags: ["oop", "classes", "state", "business-logic"],
    prompt: `Build a practical **Car Showroom Management** system using clean OOP!

Implement two classes:

1. \`Car(vin: str, brand: str, model: str, price: float, stock: int = 1)\`
   - Store these attributes. Raise \`ValueError\` if \`price <= 0\` or \`stock < 0\`.

2. \`Showroom(name: str)\`
   - \`add_car(car: Car) -> None\`: Add a car to inventory. If a car with the same \`vin\` already exists, **increase its stock** by \`car.stock\` and update its \`price\` to \`car.price\`.
   - \`search_cars(brand: str | None = None, max_price: float | None = None, in_stock_only: bool = True) -> list[Car]\`:
     Return matching \`Car\` objects sorted by \`price\` ascending (brand comparison should be case-insensitive!).
   - \`place_order(vin: str, quantity: int = 1, vip_discount_pct: float = 0.0) -> dict\`:
     - Validate \`quantity > 0\` and \`0 <= vip_discount_pct <= 50\` (else raise \`ValueError\`).
     - If \`vin\` is not found, raise \`KeyError\`.
     - If \`car.stock < quantity\`, raise \`ValueError("Insufficient stock")\`.
     - Deduct \`quantity\` from \`car.stock\`, compute \`total = round(car.price * quantity * (1 - vip_discount_pct / 100), 2)\`, add \`total\` to showroom revenue, and return:
       \`{"vin": vin, "quantity": quantity, "total_paid": total, "remaining_stock": car.stock}\`.
   - \`total_revenue() -> float\`: Return rounded cumulative showroom revenue (2 decimals).`,
    whyItMatters:
      "LeetCode almost never tests stateful multi-method classes with invariant guards—yet real interviews (Machine Coding / LLD rounds) test this exact pattern.",
    conceptCard: {
      mentalModel:
        "Good OOP keeps state private/consistent: validate inputs BEFORE mutating state so a failed order never corrupts inventory or revenue.",
      modernSnippetTitle: "Dictionary-indexed inventory + defensive validation",
      modernSnippet: `class Inventory:
    def __init__(self) -> None:
        self._items: dict[str, Item] = {}
        self._revenue: float = 0.0

    def purchase(self, sku: str, qty: int) -> float:
        if qty <= 0:
            raise ValueError("Quantity must be positive")
        if sku not in self._items:
            raise KeyError(sku)
        ...`,
      commonPitfalls: [
        "Storing cars in a plain list causes O(n) scans and accidental duplicate VIN entries instead of merging stock.",
        "Deducting stock before checking discount bounds leaves inventory corrupted if an exception is raised.",
      ],
    },
    approaches: [
      {
        id: "dict-by-vin",
        title: "Index inventory by `vin` in a dict + validate-before-mutate",
        complexity: "O(1) order lookup, O(N log N) search",
        summary: "Store `self._cars: dict[str, Car]`, validate all inputs first, then deduct stock & record revenue.",
        isOptimal: true,
        feedback: "Ideal design! Instant VIN lookup, clean stock merging, and safe state transitions.",
      },
      {
        id: "list-scan",
        title: "Keep a list of Cars and loop on every add/order",
        complexity: "O(N) add & order",
        summary: "Append cars to `self.cars = []` and linearly search for matching VIN.",
        isOptimal: false,
        feedback: "Works for tiny catalogs, but indexing by `vin` in a `dict` is cleaner and prevents duplicate VIN records.",
      },
    ],
    starterCode: `class Car:
    def __init__(self, vin: str, brand: str, model: str, price: float, stock: int = 1):
        # TODO: Validate price > 0 and stock >= 0, then store attributes
        pass

class Showroom:
    def __init__(self, name: str):
        # TODO: Initialize inventory storage and revenue tracker
        pass

    def add_car(self, car: Car) -> None:
        pass

    def search_cars(
        self,
        brand: str | None = None,
        max_price: float | None = None,
        in_stock_only: bool = True,
    ) -> list[Car]:
        pass

    def place_order(self, vin: str, quantity: int = 1, vip_discount_pct: float = 0.0) -> dict:
        pass

    def total_revenue(self) -> float:
        pass
`,
    astRules: {
      requiredClasses: {
        Car: ["__init__"],
        Showroom: ["__init__", "add_car", "search_cars", "place_order", "total_revenue"],
      },
    },
    tests: [
      {
        id: "t1",
        name: "Add cars & merge stock on duplicate VIN",
        description: "Adding same VIN updates price and increments stock.",
        testCode: `s = Showroom("Apex Motors")
s.add_car(Car("VIN1", "Toyota", "Camry", 30000, 2))
s.add_car(Car("VIN1", "Toyota", "Camry", 31000, 3))
s.add_car(Car("VIN2", "Honda", "Civic", 25000, 0))
found = s.search_cars(brand="toyota")
assert len(found) == 1 and found[0].stock == 5 and found[0].price == 31000`,
      },
      {
        id: "t2",
        name: "Search filters & price sorting",
        description: "Case-insensitive brand filter, max_price, in_stock_only, sorted ascending by price.",
        testCode: `s = Showroom("Apex Motors")
s.add_car(Car("V1", "Tesla", "Model 3", 42000, 2))
s.add_car(Car("V2", "Tesla", "Model S", 85000, 1))
s.add_car(Car("V3", "BMW", "M3", 72000, 0))
res = s.search_cars(max_price=75000, in_stock_only=True)
assert [c.vin for c in res] == ["V1"]
all_tesla = s.search_cars(brand="tEsLa", in_stock_only=False)
assert [c.vin for c in all_tesla] == ["V1", "V2"]`,
      },
      {
        id: "t3",
        name: "Place order with VIP discount & revenue tracking",
        description: "Deducts stock, computes rounded discount total, and accumulates revenue.",
        testCode: `s = Showroom("Apex")
s.add_car(Car("V1", "Hyundai", "Ioniq 5", 40000, 3))
receipt = s.place_order("V1", quantity=2, vip_discount_pct=10)
assert receipt == {"vin": "V1", "quantity": 2, "total_paid": 72000.0, "remaining_stock": 1}, f"Got {receipt}"
assert s.total_revenue() == 72000.0`,
      },
      {
        id: "t4",
        name: "Error guards for bad VIN, insufficient stock, invalid discounts",
        description: "Raises KeyError for missing VIN and ValueError for bad inputs without corrupting state.",
        isHidden: true,
        testCode: `s = Showroom("Apex")
s.add_car(Car("V1", "Kia", "EV6", 45000, 1))
try:
    s.place_order("NOPE", 1)
    assert False, "Expected KeyError"
except KeyError:
    pass
try:
    s.place_order("V1", 2)
    assert False, "Expected ValueError on insufficient stock"
except ValueError:
    pass
try:
    s.place_order("V1", 1, vip_discount_pct=60)
    assert False, "Expected ValueError on invalid discount"
except ValueError:
    pass
assert s.search_cars()[0].stock == 1 and s.total_revenue() == 0.0`,
        failureHint: "Make sure you validate discount & stock BEFORE subtracting from `car.stock`!",
      },
    ],
    hints: [
      "Store cars in `self._cars = {}` keyed by `car.vin`. In `add_car`, if `car.vin in self._cars`, update `.stock += car.stock` and `.price = car.price`.",
      "In `search_cars`, start with `list(self._cars.values())`, filter step-by-step for `in_stock_only`, `brand.lower()`, and `max_price`, then `return sorted(results, key=lambda c: c.price)`.",
      "In `place_order`, validate `quantity`, `vip_discount_pct`, VIN existence (`KeyError`), and `car.stock < quantity` (`ValueError`) BEFORE modifying `car.stock` or `self._revenue`.",
    ],
    referenceSolution: `class Car:
    def __init__(self, vin: str, brand: str, model: str, price: float, stock: int = 1):
        if price <= 0:
            raise ValueError("Price must be positive")
        if stock < 0:
            raise ValueError("Stock cannot be negative")
        self.vin = vin
        self.brand = brand
        self.model = model
        self.price = price
        self.stock = stock

class Showroom:
    def __init__(self, name: str):
        self.name = name
        self._cars: dict[str, Car] = {}
        self._revenue: float = 0.0

    def add_car(self, car: Car) -> None:
        if car.vin in self._cars:
            existing = self._cars[car.vin]
            existing.stock += car.stock
            existing.price = car.price
        else:
            self._cars[car.vin] = car

    def search_cars(
        self,
        brand: str | None = None,
        max_price: float | None = None,
        in_stock_only: bool = True,
    ) -> list[Car]:
        results = []
        for car in self._cars.values():
            if in_stock_only and car.stock <= 0:
                continue
            if brand is not None and car.brand.lower() != brand.lower():
                continue
            if max_price is not None and car.price > max_price:
                continue
            results.append(car)
        return sorted(results, key=lambda c: c.price)

    def place_order(self, vin: str, quantity: int = 1, vip_discount_pct: float = 0.0) -> dict:
        if quantity <= 0:
            raise ValueError("Quantity must be positive")
        if not (0 <= vip_discount_pct <= 50):
            raise ValueError("Discount must be between 0 and 50")
        if vin not in self._cars:
            raise KeyError(f"Unknown VIN: {vin}")
        car = self._cars[vin]
        if car.stock < quantity:
            raise ValueError("Insufficient stock")

        car.stock -= quantity
        total = round(car.price * quantity * (1 - vip_discount_pct / 100), 2)
        self._revenue += total
        return {
            "vin": vin,
            "quantity": quantity,
            "total_paid": total,
            "remaining_stock": car.stock,
        }

    def total_revenue(self) -> float:
        return round(self._revenue, 2)
`,
    solutionExplanation:
      "Using a dictionary keyed by VIN avoids duplicates, and placing all validation checks at the top of `place_order` guarantees atomic state updates.",
  },
  {
    id: "py-payload-normalizer",
    track: "python-core",
    moduleId: "py-foundations",
    order: 4,
    title: "Defensive API Payload Normalizer",
    difficulty: "Beginner",
    estimatedMinutes: 12,
    tags: ["exceptions", "json", "validation", "defensive-coding"],
    prompt: `Real external APIs send messy records—missing fields, string numbers like \`"42"\`, or corrupt entries.

Write \`normalize_users(raw_records: list[dict]) -> tuple[list[dict], list[dict]]\`:
- Process each record in \`raw_records\` and separate valid normalized records from rejected ones:
  - \`name\`: must be a non-empty string after \`.strip()\`.
  - \`age\`: convert strings/numbers to \`int\`. Must satisfy \`13 <= age <= 120\`. (Note: \`bool\` like \`True\` must NOT be accepted as an int!)
  - \`email\`: strip + lowercase; must contain \`"@"\` and \`"."\` after \`"@"\`.
- Valid records go into \`valid\` list as \`{"name": str, "age": int, "email": str}\`.
- Invalid records go into \`rejected\` list as \`{"record": original_dict, "reason": str}\`.
- Return \`(valid, rejected)\`.`,
    whyItMatters:
      "Data cleaning and defensive parsing are daily bread-and-butter tasks for Python backend and ML data-pipeline engineers.",
    conceptCard: {
      mentalModel:
        "In Python, `isinstance(True, int)` is `True`! Always guard against booleans when converting numeric inputs, and isolate parsing with `try/except (TypeError, ValueError)`.",
      modernSnippetTitle: "Explicit validation + narrow except blocks",
      modernSnippet: `def parse_age(val) -> int:
    if isinstance(val, bool):
        raise ValueError("Boolean is not a valid age")
    age = int(val)
    if not (13 <= age <= 120):
        raise ValueError("Age out of range")
    return age`,
      commonPitfalls: [
        "Using bare `except:` hides unexpected bugs—always catch `(TypeError, ValueError, AttributeError)`.",
        "Forgetting that `int(True)` returns `1` in Python!",
      ],
    },
    approaches: [
      {
        id: "helper-try-except",
        title: "Validate field-by-field with `try/except` & collect errors",
        complexity: "O(N) time & space",
        summary: "Write clean validation steps per field, raise/catch ValueError or check conditions, and append to valid/rejected.",
        isOptimal: true,
        feedback: "Clean, debuggable, and separates healthy rows from bad data without crashing the batch.",
      },
      {
        id: "crash-fast",
        title: "Directly cast `int(r['age'])` without error handling",
        complexity: "Crashes on dirty data",
        summary: "Assume keys exist and match expected types.",
        isOptimal: false,
        feedback: "One corrupt row with `age: 'unknown'` or missing `email` will crash the whole pipeline.",
      },
    ],
    starterCode: `def normalize_users(raw_records: list[dict]) -> tuple[list[dict], list[dict]]:
    # TODO: Validate and normalize each record into (valid, rejected)
    pass
`,
    astRules: {
      requiredFunctions: ["normalize_users"],
    },
    tests: [
      {
        id: "t1",
        name: "Normalizes valid records cleanly",
        description: "Strips whitespace, casts string age, lowercases email.",
        testCode: `raw = [{"name": "  Aarav ", "age": "22", "email": "  AARAV@Example.COM "}]
valid, rejected = normalize_users(raw)
assert valid == [{"name": "Aarav", "age": 22, "email": "aarav@example.com"}]
assert rejected == []`,
      },
      {
        id: "t2",
        name: "Rejects invalid ages, booleans, and bad emails",
        description: "Routes corrupt rows to rejected with non-empty reason.",
        testCode: `raw = [
    {"name": "", "age": 20, "email": "a@b.com"},
    {"name": "Bot", "age": True, "email": "a@b.com"},
    {"name": "Kid", "age": 10, "email": "kid@b.com"},
    {"name": "BadMail", "age": 25, "email": "not-an-email"},
    {"name": "Good", "age": 30, "email": "good@domain.co"},
]
valid, rejected = normalize_users(raw)
assert len(valid) == 1 and valid[0]["name"] == "Good"
assert len(rejected) == 4
assert all(isinstance(r["reason"], str) and r["reason"] for r in rejected)`,
        failureHint: "Check `isinstance(raw_age, bool)` explicitly before `int(raw_age)`, and make sure `.` appears in the domain part after `@`.",
      },
      {
        id: "t3",
        name: "Handles missing keys & non-string email without crashing",
        description: "Missing or None fields go to rejected cleanly.",
        isHidden: true,
        testCode: `raw = [{"name": "NoAge"}, {"name": "NoneMail", "age": 21, "email": None}]
valid, rejected = normalize_users(raw)
assert valid == [] and len(rejected) == 2`,
      },
    ],
    hints: [
      "Use `.get()` for every field (`rec.get('name')`, `rec.get('age')`, `rec.get('email')`) so missing keys don't throw `KeyError`.",
      "Check `isinstance(name, str) and name.strip()`. For age: reject `isinstance(age_raw, bool)` and `age_raw is None`, then `try: age = int(age_raw)`.",
      "For email: ensure `isinstance(email, str)`, strip & lowercase, split on `'@'` into 2 parts (`len(parts) == 2`), and check `parts[0]` is non-empty and `'.' in parts[1]`.",
    ],
    referenceSolution: `def normalize_users(raw_records: list[dict]) -> tuple[list[dict], list[dict]]:
    valid = []
    rejected = []

    for rec in raw_records:
        raw_name = rec.get("name")
        if not isinstance(raw_name, str) or not raw_name.strip():
            rejected.append({"record": rec, "reason": "Invalid or empty name"})
            continue

        raw_age = rec.get("age")
        if isinstance(raw_age, bool) or raw_age is None:
            rejected.append({"record": rec, "reason": "Invalid age"})
            continue
        try:
            age = int(raw_age)
        except (TypeError, ValueError):
            rejected.append({"record": rec, "reason": "Age is not an integer"})
            continue
        if not (13 <= age <= 120):
            rejected.append({"record": rec, "reason": "Age out of range"})
            continue

        raw_email = rec.get("email")
        if not isinstance(raw_email, str):
            rejected.append({"record": rec, "reason": "Missing email"})
            continue
        email = raw_email.strip().lower()
        parts = email.split("@")
        if len(parts) != 2 or not parts[0] or "." not in parts[1]:
            rejected.append({"record": rec, "reason": "Invalid email format"})
            continue

        valid.append({"name": raw_name.strip(), "age": age, "email": email})

    return valid, rejected
`,
    solutionExplanation:
      "Using `.get()`, guarding against `bool` being a subclass of `int`, and splitting email around `@` handles dirty real-world JSON payloads cleanly.",
  },
  {
    id: "py-retry-decorator",
    track: "python-core",
    moduleId: "py-oop-systems",
    order: 5,
    title: "Resilient Retry Decorator (Closures & *args)",
    difficulty: "Intermediate",
    estimatedMinutes: 14,
    tags: ["decorators", "closures", "args-kwargs", "api-resilience"],
    prompt: `LLM and microservice APIs fail transiently all the time. Write a decorator factory \`retry_on_error(max_attempts: int = 3, exceptions: tuple = (Exception,))\`:
- Takes \`max_attempts\` (must be >= 1, else raise \`ValueError\`) and \`exceptions\` tuple.
- Wraps any function using \`@functools.wraps(func)\` so \`__name__\` and \`__doc__\` are preserved.
- Calls the wrapped function up to \`max_attempts\` times if it raises any exception in \`exceptions\`.
- If a call succeeds, immediately return its result.
- If all \`max_attempts\` fail, re-raise the **last exception** caught.
- Do NOT swallow exceptions not listed in \`exceptions\`!`,
    whyItMatters:
      "Understanding decorators, closures, and `*args, **kwargs` unlocks FastAPI routes, Pytest fixtures, caching (`@lru_cache`), and API retry wrappers.",
    conceptCard: {
      mentalModel:
        "A parameterized decorator is 3 nested layers: `decorator_factory(config)` -> `decorator(func)` -> `wrapper(*args, **kwargs)`.",
      modernSnippetTitle: "Parameterized decorator template",
      modernSnippet: `from functools import wraps

def log_calls(prefix: str):
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            print(f"{prefix}: {func.__name__}")
            return func(*args, **kwargs)
        return wrapper
    return decorator`,
      commonPitfalls: [
        "Forgetting `@wraps(func)` erases the wrapped function's `__name__` and docstring.",
        "Writing only 2 layers instead of 3 when the decorator takes arguments like `(max_attempts=3)`.",
      ],
    },
    approaches: [
      {
        id: "three-layer-wraps",
        title: "3-layer closure with `functools.wraps` & targeted `except exceptions`",
        complexity: "O(max_attempts) retries",
        summary: "Factory validates `max_attempts`, returns decorator, returns wrapper retrying on `exceptions`.",
        isOptimal: true,
        feedback: "Exact Pythonic pattern used in production libraries like `tenacity`!",
      },
      {
        id: "broad-except",
        title: "Catch `Exception` unconditionally inside a 2-layer wrapper",
        complexity: "Fails tests",
        summary: "Ignore the `exceptions` filter and catch everything.",
        isOptimal: false,
        feedback: "You must catch `exceptions` specifically so non-retryable bugs (e.g. `ValueError` when retrying `ConnectionError`) fail fast.",
      },
    ],
    starterCode: `from functools import wraps

def retry_on_error(max_attempts: int = 3, exceptions: tuple = (Exception,)):
    # TODO: Implement 3-layer retry decorator
    pass
`,
    astRules: {
      checks: ["require_decorator"],
      requiredFunctions: ["retry_on_error"],
    },
    tests: [
      {
        id: "t1",
        name: "Retries transient failures and succeeds",
        description: "Succeeds on the 3rd attempt when max_attempts=3.",
        testCode: `state = {"calls": 0}

@retry_on_error(max_attempts=3, exceptions=(RuntimeError,))
def flaky(val):
    """Flaky fn"""
    state["calls"] += 1
    if state["calls"] < 3:
        raise RuntimeError("temporary")
    return val * 2

assert flaky(21) == 42
assert state["calls"] == 3
assert flaky.__name__ == "flaky" and flaky.__doc__ == "Flaky fn"`,
      },
      {
        id: "t2",
        name: "Re-raises after exhausting attempts",
        description: "Raises the final exception when all attempts fail.",
        testCode: `count = {"n": 0}

@retry_on_error(max_attempts=2, exceptions=(ValueError,))
def always_bad():
    count["n"] += 1
    raise ValueError(f"fail-{count['n']}")

try:
    always_bad()
    assert False, "Expected ValueError"
except ValueError as e:
    assert str(e) == "fail-2" and count["n"] == 2`,
      },
      {
        id: "t3",
        name: "Does not catch unlisted exceptions",
        description: "Raises TypeError immediately without retrying when only ValueError is retried.",
        isHidden: true,
        testCode: `calls = {"n": 0}

@retry_on_error(max_attempts=4, exceptions=(ValueError,))
def wrong_type():
    calls["n"] += 1
    raise TypeError("bug")

try:
    wrong_type()
    assert False, "Expected TypeError"
except TypeError:
    assert calls["n"] == 1`,
      },
    ],
    hints: [
      "Validate `if max_attempts < 1: raise ValueError(...)` right inside `retry_on_error`.",
      "Define `def decorator(func):`, decorate `def wrapper(*args, **kwargs):` with `@wraps(func)`, and loop `for attempt in range(max_attempts):`.",
      "Inside `except exceptions as exc:`, if `attempt == max_attempts - 1: raise` (re-raises the last exception cleanly).",
    ],
    referenceSolution: `from functools import wraps

def retry_on_error(max_attempts: int = 3, exceptions: tuple = (Exception,)):
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            for attempt in range(max_attempts):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == max_attempts - 1:
                        raise
        return wrapper
    return decorator
`,
    solutionExplanation:
      "`@wraps(func)` preserves metadata, `*args, **kwargs` forwards any signature, and bare `raise` on the final attempt preserves the original exception & traceback.",
  },
  {
    id: "py-lazy-log-generator",
    track: "python-core",
    moduleId: "py-oop-systems",
    order: 6,
    title: "Memory-Safe Log Streamer (Generators)",
    difficulty: "Intermediate",
    estimatedMinutes: 12,
    tags: ["generators", "yield", "streaming", "ml-data-loading"],
    prompt: `When training ML models or reading production logs, datasets don't fit in RAM. You must process them lazily with **generators** (\`yield\`).

Write \`stream_batches(records, batch_size: int, min_score: float = 0.0)\`:
- \`records\` can be ANY iterable (even another generator!).
- Filter records where \`record.get("score", 0) >= min_score\`.
- Yield filtered records in **batches (lists)** of length \`batch_size\`.
- The final batch may contain fewer than \`batch_size\` items if records don't divide evenly (do NOT yield an empty list!).
- Raise \`ValueError\` immediately (even before iterating, or upon creation—wait: if it's a generator function, validate inside a wrapper or validate eagerly; let's verify \`batch_size <= 0\` raises \`ValueError\` when \`next()\` or \`list()\` is called, or better yet, validate in a helper/wrapper if called!). Wait—to keep it simple and standard: validate \`if batch_size <= 0: raise ValueError(...)\` inside the generator or wrapper!`,
    whyItMatters:
      "PyTorch DataLoaders, LLM tokenizers, and ETL pipelines all use Python generators (`yield`) to stream batches without blowing up memory.",
    conceptCard: {
      mentalModel:
        "A generator pauses at `yield` and remembers its local state. Keeping `batch = []` and resetting `batch = []` after `yield batch` uses only O(batch_size) RAM.",
      modernSnippetTitle: "Streaming batch generator",
      modernSnippet: `def chunked(iterable, size: int):
    buf = []
    for item in iterable:
        buf.append(item)
        if len(buf) == size:
            yield buf
            buf = []
    if buf:
        yield buf`,
      commonPitfalls: [
        "Calling `batch.clear()` after `yield batch` mutates the list you just yielded if the consumer stores batches!",
        "Converting `records = list(records)` defeats lazy streaming and crashes on infinite/huge iterables.",
      ],
    },
    approaches: [
      {
        id: "yield-buffer",
        title: "Maintain `batch = []`, `yield` when full, reassign `batch = []`",
        complexity: "O(batch_size) memory",
        summary: "Stream item by item, filter by score, yield filled batches, and yield leftover tail.",
        isOptimal: true,
        feedback: "True lazy streaming! Consumes almost zero RAM regardless of dataset size.",
      },
      {
        id: "materialize-slice",
        title: "Build full filtered list first, then slice in steps of `batch_size`",
        complexity: "O(N) memory",
        summary: "Collect all valid items into memory and slice `[i:i+batch_size]`.",
        isOptimal: false,
        feedback: "Fails on large/infinite iterables because it loads the entire dataset into RAM upfront.",
      },
    ],
    starterCode: `def stream_batches(records, batch_size: int, min_score: float = 0.0):
    # TODO: Validate batch_size > 0 and lazily yield filtered batches using yield
    pass
`,
    astRules: {
      checks: ["require_generator"],
      requiredFunctions: ["stream_batches"],
    },
    tests: [
      {
        id: "t1",
        name: "Streams filtered batches and trailing partial batch",
        description: "Filters by min_score and yields batches of size 2 then remainder 1.",
        testCode: `gen_input = ({"id": i, "score": i * 0.25} for i in range(6))
out = list(stream_batches(gen_input, batch_size=2, min_score=0.5))
# valid scores: id 2 (0.5), 3 (0.75), 4 (1.0), 5 (1.25) -> 2 batches
assert [[x["id"] for x in b] for b in out] == [[2, 3], [4, 5]], f"Got {out}"`,
      },
      {
        id: "t2",
        name: "Truly lazy execution on generator input",
        description: "Does not consume the entire source before yielding the first batch.",
        testCode: `consumed = {"count": 0}
def infinite_records():
    i = 0
    while True:
        consumed["count"] += 1
        yield {"id": i, "score": 1.0}
        i += 1

it = stream_batches(infinite_records(), batch_size=3)
first = next(it)
assert len(first) == 3 and consumed["count"] == 3, f"Consumed {consumed['count']} items instead of 3!"`,
        failureHint: "Do NOT call `list(records)`—iterate directly with `for rec in records:` and `yield`!",
      },
      {
        id: "t3",
        name: "Handles empty input without yielding empty batch",
        description: "Empty input produces [] when listed.",
        isHidden: true,
        testCode: `assert list(stream_batches([], batch_size=4, min_score=0.5)) == []`,
      },
    ],
    hints: [
      "Start with `if batch_size <= 0: raise ValueError('batch_size must be > 0')`. Remember: iterate `for rec in records:` without turning `records` into a list.",
      "Keep `batch = []`. If `rec.get('score', 0) >= min_score`, append `rec` to `batch`.",
      "When `len(batch) == batch_size`, `yield batch` and set `batch = []` (don't use `.clear()`). After the loop, `if batch: yield batch`.",
    ],
    referenceSolution: `def stream_batches(records, batch_size: int, min_score: float = 0.0):
    if batch_size <= 0:
        raise ValueError("batch_size must be positive")
    batch = []
    for rec in records:
        if rec.get("score", 0) >= min_score:
            batch.append(rec)
            if len(batch) == batch_size:
                yield batch
                batch = []
    if batch:
        yield batch
`,
    solutionExplanation:
      "Using `yield` directly on an iterator input makes it genuinely O(batch_size) memory—even on an infinite stream!",
  },
];

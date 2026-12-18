from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 8, "id": "stdlib", "title": "Standard library power tools", "goal": "Reach for the right standard module instead of reinventing it."}

TOPICS = [
    topic(
        "std-collections", "collections: Counter, defaultdict, deque, namedtuple, OrderedDict and ChainMap", "interview", 3, 6, 30,
        covers=[
            "Counter: counting, most_common, missing keys read as 0",
            "Counter arithmetic: + and - drop non-positive counts, subtract() keeps them",
            "defaultdict(factory) and how reading a missing key inserts it",
            "defaultdict vs dict.get and dict.setdefault",
            "deque: O(1) at both ends, O(n) in the middle",
            "deque(maxlen=n) as a sliding window, rotate()",
            "Why list.pop(0) is the wrong queue",
            "namedtuple: tuple with field names, _replace, _asdict, typing.NamedTuple",
            "namedtuple vs dataclass",
            "OrderedDict after 3.7: move_to_end, popitem(last=False), order-sensitive ==",
            "LRU cache built on OrderedDict",
            "ChainMap: layered lookups, writes go to the first map",
        ],
        brief=md("""
            - `Counter("banana")` counts items. `c.most_common(2)` gives the top 2; `c["z"]` is `0`, not a `KeyError`.
            - `Counter` `+`/`-` drop zero and negative counts; `c.subtract(other)` keeps them.
            - `defaultdict(list)` builds a value for a missing key: `d[k].append(x)` just works. Plain-dict alternatives: `d.get(k, 0)`, `d.setdefault(k, [])`.
            - `deque` appends and pops at both ends in O(1). `deque(maxlen=3)` drops the oldest item when full. Use it for BFS, never `list.pop(0)` (O(n)).
            - `namedtuple("Point", "x y")` is an immutable tuple with names; `p._replace(x=5)` copies, `p._asdict()` converts. Need mutability or methods? Use a dataclass.
            - `dict` keeps insertion order, but `OrderedDict` adds `move_to_end()`, `popitem(last=False)` and order-sensitive `==`: the pieces of an LRU cache.
            - `ChainMap(cli, env, defaults)` looks keys up left to right without copying; writes go to `cli` only.
            - **Trap:** merely reading `d[k]` on a `defaultdict` inserts `k`. Use `k in d` or `d.get(k)` to check.
        """),
        deep=md("""
            `collections` holds containers that replace the loops and `if key in d` checks people write by hand. Most of them are `dict` or `tuple` subclasses, so they work anywhere those do.

            ### Counter
            A `dict` from item to count. A missing key reads as `0` and is not inserted.

            ```python
            from collections import Counter
            c = Counter("mississippi")
            c.most_common(2)          # [('i', 4), ('s', 4)]  ties keep first-seen order
            c.update("ss")            # adds counts
            Counter(a=3) - Counter(a=5)   # Counter()  (negatives dropped)
            c2 = Counter(a=3); c2.subtract(a=5); c2   # Counter({'a': -2})
            ```

            `Counter(s) == Counter(t)` is the one-line anagram check. `c.total()` (3.10+) sums the counts. `most_common(k)` uses a heap, O(n log k); with no argument it sorts everything.

            ### defaultdict
            `defaultdict(factory)` calls `factory()` when a key is missing, stores the result and returns it.

            ```python
            from collections import defaultdict
            groups = defaultdict(list)
            for word in ["ant", "bee", "ape"]:
                groups[word[0]].append(word)
            dict(groups)   # {'a': ['ant', 'ape'], 'b': ['bee']}
            ```

            Any reading lookup with `[]` inserts, so `if d[k]:` quietly grows the dict. `.get()` and `in` never call the factory. Compare: `d.setdefault(k, []).append(x)` does the same on a plain dict but builds a new empty list on every call, even when the key exists. `dict.get(k, 0) + 1` is fine for one-off counts.

            ### deque
            A double-ended queue made of linked blocks. `append`, `appendleft`, `pop` and `popleft` are O(1). Indexing near the middle is O(n), so it is not a list replacement.

            ```python
            from collections import deque
            window = deque(maxlen=3)
            for x in [1, 2, 3, 4]:
                window.append(x)
            window            # deque([2, 3, 4], maxlen=3)
            window.rotate(1)  # deque([4, 2, 3], maxlen=3)
            ```

            `list.pop(0)` shifts every element left, so a BFS that uses it turns O(V+E) into O(V^2). `deque.popleft()` keeps it linear. `deque` is also thread-safe for single appends and pops, which is why `queue.Queue` is built on one.

            ### namedtuple
            `Point = namedtuple("Point", ["x", "y"])` creates a tuple subclass. Fields read by name or index, instances are immutable, hashable and as light as a tuple. `p._replace(x=1)` returns a new tuple; `p._asdict()` returns a dict. The typed form is `class Point(typing.NamedTuple): x: int; y: int = 0`.

            Pick a **dataclass** when you need mutability, methods with real logic, or don't want tuple behaviour: a namedtuple compares equal to any tuple with the same values and can be unpacked by accident.

            ### OrderedDict
            Plain dicts keep insertion order since 3.7. `OrderedDict` still earns its place:
            - `move_to_end(k)` and `popitem(last=False)` are O(1).
            - `==` between two OrderedDicts checks order too.

            That makes a compact LRU cache: on every hit `move_to_end(key)`, on insert past capacity `popitem(last=False)`. In real code `functools.lru_cache` does this for functions.

            ### ChainMap
            `ChainMap(m1, m2, m3)` searches each mapping in turn and copies nothing. Writes and deletes touch only `m1`. Typical use: CLI args over env vars over defaults. `new_child()` pushes a fresh scope on the front, like nested variable scopes.

            Use it when: you're counting, grouping, queueing or layering config. These cover a large share of hash-map interview problems in one import.
        """),
        interview=[
            card("How would you find the 3 most common words in a text?",
                 "`Counter(text.split()).most_common(3)`. It counts in O(n) and uses a heap for the top k, so O(n log k) overall.",
                 twists=["Do it without importing anything, then say what `Counter` saves you.",
                         "Two words tie for third place. Which one does `most_common` return?"]),
            card("What's the difference between `defaultdict` and `dict.get()`?",
                 "`defaultdict` creates and stores a value whenever a missing key is read with `[]`. `get()` returns a default but never inserts. That's why reading a `defaultdict` to test a key is a bug: the key now exists.",
                 twists=["After `d = defaultdict(int); print(d['x'])`, what is `len(d)`?"], trap=True),
            card("Why use `deque` for a queue instead of a list?",
                 "`list.pop(0)` and `list.insert(0, x)` shift every element, O(n). `deque.popleft()` and `appendleft()` are O(1). The catch: `deque[i]` in the middle is O(n).",
                 twists=["Your BFS times out on a 10^5-node graph and you used `queue.pop(0)`. Why?",
                         "Which is NOT O(1) on a deque: `append`, `popleft`, `q[len(q)//2]`, `appendleft`?"]),
            card("Dicts are ordered since 3.7. Is `OrderedDict` obsolete?",
                 "No. It adds O(1) `move_to_end` and `popitem(last=False)`, which an LRU cache needs, and its `==` is order-sensitive. A plain dict has no cheap way to move a key to the end.",
                 twists=["Implement an LRU cache's `get` and `put` in under 15 lines."]),
            card("namedtuple or dataclass?",
                 "namedtuple for small immutable records you want hashable and tuple-cheap, such as return values. dataclass for mutable objects, defaults with logic, or methods. A namedtuple also equals any plain tuple with the same values, which can hide bugs.",
                 twists=["Why might `Point(1, 2) == (1, 2)` be a problem?"]),
            card("What does `ChainMap` do with a write?",
                 "Lookups search each map left to right; assignments and deletes go only to the first map. Nothing is copied, so later changes to the underlying dicts show through.",
                 twists=["`cfg = ChainMap({}, defaults); cfg['debug'] = True`. Is `defaults` changed?"]),
        ],
        checks=[
            predict("""
                from collections import Counter
                c = Counter("banana")
                print(c.most_common(1), c["z"], "z" in c)
            """, ["[('a', 3)] 0 False", "[('a', 3)] 0 True", "[('a', 3)] None False", "Error: KeyError"], 0,
                    "`Counter` returns 0 for a missing key without inserting it, so `'z' in c` stays False."),
            predict("""
                from collections import defaultdict
                d = defaultdict(list)
                d["a"].append(1)
                print(d["b"], len(d))
            """, ["[] 2", "[] 1", "None 1", "Error: KeyError"], 0,
                    "Reading `d['b']` calls `list()` and stores the result, so the dict now has two keys."),
            predict("""
                from collections import deque
                q = deque([1, 2, 3], maxlen=3)
                q.append(4)
                q.appendleft(0)
                print(list(q))
            """, ["[0, 2, 3]", "[0, 1, 2]", "[0, 2, 3, 4]", "[2, 3, 4]"], 0,
                    "A full deque drops from the opposite end: `append(4)` evicts 1, then `appendleft(0)` evicts 4."),
            review("An AI wrote this LRU cache. What's wrong?",
                   """
                   from collections import OrderedDict

                   class LRU:
                       def __init__(self, cap):
                           self.cap, self.d = cap, OrderedDict()

                       def get(self, key):
                           return self.d.get(key, -1)

                       def put(self, key, value):
                           self.d[key] = value
                           self.d.move_to_end(key)
                           if len(self.d) > self.cap:
                               self.d.popitem(last=False)
                   """,
                   ["Line 8: a hit doesn't call `move_to_end`, so it evicts by insertion order, not recent use",
                    "Line 14: `popitem(last=False)` removes the newest item",
                    "Line 12: `move_to_end` is O(n)",
                    "Nothing is wrong"], 0,
                   "Reads must refresh recency too. Without `move_to_end` in `get`, a key read constantly is still evicted first."),
        ],
        skill="dsa-hashing",
        docs="https://docs.python.org/3/library/collections.html",
    ),
    topic(
        "std-heapq-bisect", "heapq and bisect", "interview", 2, 5, 25,
        covers=[
            "heapq is a min-heap stored in a plain list; heap[0] is the smallest",
            "heappush/heappop O(log n), heapify O(n)",
            "The list is not sorted, only heap-ordered",
            "Max-heap by negating keys (3.14 adds heappush_max and friends)",
            "Tuples as priorities and a tie-breaker counter",
            "heappushpop and heapreplace",
            "nlargest, nsmallest and merge",
            "Top-k with a size-k heap: O(n log k)",
            "bisect_left vs bisect_right on duplicates",
            "insort keeps a list sorted but insertion is O(n)",
            "key= parameter (3.10+) and binary search for 'first x >= target'",
        ],
        brief=md("""
            - `heapq` turns a plain list into a **min-heap**: `heap[0]` is the smallest.
            - `heappush`/`heappop` are O(log n); `heapify(list)` is O(n) in place. `heappushpop`/`heapreplace` do both in one step.
            - The list is heap-ordered, not sorted: `heapify([3, 2, 1, 0])` gives `[0, 2, 1, 3]`.
            - Max-heap: push `-x` and negate on the way out. 3.14 adds `heappush_max`, `heappop_max`.
            - Push `(priority, count, item)` so ties never compare the items.
            - `nlargest(k, it)` for small k; a size-k heap finds top-k in O(n log k). `merge(*sorted_lists)` merges lazily.
            - `bisect_left(a, x)` is the first index where `x` fits; `bisect_right` goes after equal items. The list must be sorted.
            - `insort(a, x)` finds the spot in O(log n) but inserts in O(n). `key=` (3.10+) searches records by a field.
            - **Trap:** `(priority, dict)` entries crash with `TypeError` when two priorities tie.
        """),
        deep=md("""
            ### heapq
            A binary heap stored in a list: the children of index `i` sit at `2i+1` and `2i+2`, and each parent is `<=` its children. Only `heap[0]` is guaranteed to be the minimum; the rest is partly ordered.

            ```python
            import heapq
            h = [5, 1, 4, 2]
            heapq.heapify(h)          # O(n), in place
            heapq.heappush(h, 0)
            heapq.heappop(h)          # 0
            h[0]                      # 1, peek without removing
            ```

            Calling `heapify` is O(n), cheaper than n pushes at O(n log n). `heappushpop(h, x)` pushes then pops in one step; `heapreplace(h, x)` pops then pushes. Both beat the two separate calls.

            **Max-heap.** Before 3.14 there is no public max-heap: push `-value` and negate when you pop. Python 3.14 adds `heapify_max`, `heappush_max`, `heappop_max` and related functions.

            **Priorities.** Entries are compared as whole values, so tuples sort by their first field, then the next. If two priorities tie and the next field is a dict or a custom object, comparison raises `TypeError`. Add a counter:

            ```python
            import heapq, itertools
            pq, tie = [], itertools.count()
            heapq.heappush(pq, (2, next(tie), {"job": "b"}))
            heapq.heappush(pq, (2, next(tie), {"job": "a"}))
            heapq.heappop(pq)[2]      # {'job': 'b'}  FIFO among equal priorities
            ```

            **Top-k.** Keep a min-heap of size k; for each new item bigger than `heap[0]`, `heapreplace`. That's O(n log k) time and O(k) memory, and it works on a stream. `heapq.nlargest(k, data, key=...)` does exactly this. For k=1 use `max()`; when k is close to n, sorting is simpler. `heapq.merge(*sorted_iters)` lazily merges sorted inputs, the core of k-way merge.

            Interview staples: Dijkstra, merge k sorted lists, kth largest, median of a stream (two heaps), task scheduling.

            ### bisect
            Binary search on an already sorted list.

            ```python
            from bisect import bisect_left, bisect_right, insort
            a = [10, 20, 20, 30]
            bisect_left(a, 20)    # 1   first 20
            bisect_right(a, 20)   # 3   just past the last 20
            bisect_right(a, 20) - bisect_left(a, 20)   # 2 copies of 20
            insort(a, 25)         # a == [10, 20, 20, 25, 30]
            ```

            `bisect_left(a, x)` answers "first index with `a[i] >= x`"; `bisect_right` answers "first index with `a[i] > x`". Membership test: `i = bisect_left(a, x); i < len(a) and a[i] == x`.

            Since 3.10, `key=` lets you search records: `bisect_left(rows, 30, key=lambda r: r.age)`. The key applies to list elements, not to `x`, so pass the key value you're looking for.

            `insort` searches in O(log n) but `list.insert` shifts elements, so building a sorted list with n insorts is O(n^2) worst case. If you insert a lot and query a lot, sort once or use a balanced structure (the third-party `sortedcontainers` is the usual choice).

            bisect also solves "binary search on the answer" when you can express the predicate as a sorted sequence, e.g. grades: `"FDCBA"[bisect_right([60, 70, 80, 90], score)]`.

            Use it when: you need repeated min/max extraction (heapq) or fast lookups into sorted data (bisect).
        """),
        interview=[
            card("How do you get a max-heap in Python?",
                 "`heapq` is min-only before 3.14, so push `-x` and negate when popping. For tuples, negate the priority field. Python 3.14 adds `heappush_max`/`heappop_max`.",
                 twists=["Your heap holds strings and you need the largest first. Why doesn't negation work, and what do you do?"]),
            card("Find the k largest of n numbers. Complexity?",
                 "Keep a min-heap of size k and replace its root when a bigger item arrives: O(n log k) time, O(k) space. `heapq.nlargest(k, nums)` does it. Sorting is O(n log n).",
                 twists=["The numbers arrive as an endless stream. Which approach still works?",
                         "When is plain `sorted()` the better choice?"]),
            card("After `heapify(h)`, is `h` sorted?",
                 "No. Only `h[0]` is guaranteed to be the minimum; each parent is `<=` its children. Printing the list shows a partial order. Pop repeatedly to get sorted output.",
                 trap=True, twists=["What's the time to build a heap from n items with heapify vs n pushes?"]),
            card("bisect_left vs bisect_right?",
                 "On a sorted list, `bisect_left` returns the index of the first element `>= x`; `bisect_right` the first `> x`. They differ only when `x` is present. The difference counts how many times `x` occurs.",
                 twists=["Count values in a sorted list that fall in `[lo, hi]` in O(log n)."]),
            card("Why does pushing `(priority, task)` sometimes raise `TypeError`?",
                 "Tuples compare field by field. When two priorities tie, Python compares the tasks, and dicts or custom objects without `<` can't be compared. Insert a counter as the second field.",
                 trap=True),
        ],
        checks=[
            predict("""
                import heapq
                h = [5, 1, 4, 2]
                heapq.heapify(h)
                print(h[0], heapq.heappop(h), h[0])
            """, ["1 1 2", "5 5 4", "1 1 4", "1 2 4"], 0,
                    "`h[0]` is the minimum. After popping 1, the next minimum, 2, moves to the root."),
            predict("""
                from bisect import bisect_left, bisect_right
                a = [1, 2, 2, 2, 5]
                print(bisect_left(a, 2), bisect_right(a, 2), bisect_left(a, 3))
            """, ["1 4 4", "1 3 4", "2 4 3", "1 4 3"], 0,
                    "Left lands before the first 2, right after the last 2. 3 isn't present, so it would go before 5, at index 4."),
            review("An AI wrote this job scheduler. What breaks first?",
                   """
                   import heapq

                   queue = []

                   def submit(priority, job: dict):
                       heapq.heappush(queue, (priority, job))

                   def next_job():
                       return heapq.heappop(queue)[1]
                   """,
                   ["Line 6: two jobs with equal priority make Python compare dicts, raising `TypeError`",
                    "Line 9: `heappop` returns the largest priority",
                    "Line 6: `heappush` is O(n)",
                    "Nothing is wrong"], 0,
                   "Tuple comparison falls through to the dicts on a tie. Push `(priority, next(counter), job)` instead."),
        ],
        skill="dsa-heaps",
        docs="https://docs.python.org/3/library/heapq.html",
    ),
    topic(
        "std-datetime", "Dates, times and time zones", "core", 2, 5, 25,
        covers=[
            "date, time, datetime and timedelta",
            "timedelta normalisation and total_seconds()",
            "Naive vs aware datetimes; comparing them raises TypeError",
            "datetime.now(timezone.utc); utcnow() is deprecated (3.12)",
            "zoneinfo.ZoneInfo (3.9+) and astimezone()",
            "Store and compute in UTC, convert only for display",
            "DST: wall-clock arithmetic and same-tzinfo subtraction",
            "strftime / strptime format codes",
            "isoformat / fromisoformat (full ISO 8601 since 3.11)",
            "timestamp() and fromtimestamp()",
            "time.perf_counter / time.monotonic for measuring durations",
        ],
        brief=md("""
            - `date` is a day, `time` a clock time, `datetime` both; `timedelta` is a duration.
            - **Naive** datetimes have no `tzinfo`; **aware** ones do. `naive < aware` raises `TypeError`.
            - Get now as `datetime.now(timezone.utc)`. `utcnow()` returns a naive value and is deprecated since 3.12.
            - Time zones: `ZoneInfo("Asia/Kolkata")`; convert with `dt.astimezone(tz)`.
            - Store and compute in UTC; convert to local only to show it.
            - `strftime("%Y-%m-%d")` formats, `strptime(s, fmt)` parses; `fromisoformat()` reads ISO 8601. `dt.timestamp()` gives Unix seconds (local time if naive).
            - `timedelta(hours=-1)` is stored as `days=-1, seconds=82800`; use `.total_seconds()`.
            - Time code with `time.perf_counter()`, not `datetime.now()`: the wall clock can jump.
            - **Trap:** adding `timedelta(days=1)` across a DST change keeps the wall time, so 23 or 25 real hours pass.
        """),
        deep=md("""
            ### The four types
            ```python
            from datetime import date, datetime, timedelta, timezone
            d = date(2024, 2, 28) + timedelta(days=1)    # 2024-02-29 (leap year)
            dt = datetime(2025, 1, 31, 9, 30)
            (datetime(2025, 3, 1) - dt).days              # 28
            d.weekday(), d.isoweekday()                   # (3, 4)  Monday is 0 / 1
            ```

            A `timedelta` stores only days, seconds (0 to 86399) and microseconds, and normalises everything else. Negative durations look odd: `timedelta(hours=-1)` is `-1 day, 23:00:00`. Read it with `.total_seconds()`; `.seconds` alone is almost never what you want. Month arithmetic doesn't exist in the stdlib because months vary in length (third-party `dateutil.relativedelta` handles it).

            ### Naive vs aware
            A naive datetime is a wall-clock reading with no zone; Python can't know which instant it means. An aware one carries `tzinfo`.

            - Ordering a naive against an aware value raises `TypeError`. `==` between them is simply `False`.
            - `datetime.now()` is naive local time. `datetime.now(timezone.utc)` is aware.
            - `datetime.utcnow()` and `utcfromtimestamp()` return naive values that many libraries then read as local time. Both are deprecated since 3.12.

            ```python
            from zoneinfo import ZoneInfo
            now = datetime.now(timezone.utc)
            now.astimezone(ZoneInfo("Asia/Kolkata"))   # same instant, +05:30
            datetime(2025, 6, 1, 9, tzinfo=ZoneInfo("Europe/London")).utcoffset()
            # datetime.timedelta(seconds=3600)  (BST)
            ```

            `zoneinfo` (3.9+) reads the system's IANA database. Windows has none, so install the `tzdata` package there. Never build zones from fixed offsets like `+05:30` when the place has DST.

            The rule that prevents most bugs: **store UTC, compute in UTC, convert at the edges** (display, user input).

            ### DST surprises
            Adding a `timedelta` to an aware datetime does wall-clock arithmetic and then picks the offset for the new time. Subtracting two datetimes that share the same `tzinfo` object also ignores the offsets.

            ```python
            ny = ZoneInfo("America/New_York")
            a = datetime(2025, 3, 8, 12, tzinfo=ny)
            b = a + timedelta(days=1)          # 2025-03-09 12:00 EDT
            b - a                              # 1 day, 0:00:00  (wall clock)
            b.astimezone(timezone.utc) - a.astimezone(timezone.utc)
            # 23:00:00  (real elapsed time)
            ```

            For elapsed time, convert to UTC first. For "same time tomorrow" the wall-clock behaviour is what you want.

            ### Text in and out
            - `dt.strftime("%Y-%m-%d %H:%M")` formats; `datetime.strptime("03/04/2025", "%d/%m/%Y")` parses. `%z` reads offsets like `+0530`.
            - `dt.isoformat()` writes `2025-01-31T09:30:00+00:00`. `datetime.fromisoformat()` reads it back, and since 3.11 accepts most ISO 8601, including a trailing `Z`.
            - `dt.timestamp()` gives Unix seconds. On a naive value it assumes local time, a quiet source of off-by-hours bugs. `datetime.fromtimestamp(ts, timezone.utc)` goes back.

            ### Measuring durations
            The system clock can be changed by NTP or a user. `time.monotonic()` never goes backwards, and `time.perf_counter()` is the highest-resolution monotonic clock; subtract two readings for elapsed seconds.

            Use it when: anything is scheduled, logged, expired or shown to users in different places.
        """),
        interview=[
            card("What's the difference between a naive and an aware datetime?",
                 "An aware datetime has a `tzinfo` and names an exact instant; a naive one is just a wall-clock reading. You can't order one against the other (`TypeError`), and a naive value means different instants on different servers.",
                 twists=["`a == b` where `a` is naive and `b` is aware: error or not?"]),
            card("How should a web app store timestamps?",
                 "As aware UTC values (or UTC epoch numbers), created with `datetime.now(timezone.utc)`. Convert to the user's `ZoneInfo` only for display, and parse user input in their zone before converting to UTC.",
                 twists=["Why is `datetime.utcnow()` a bad idea even though it returns UTC?"]),
            card("Add one day to 12:00 on the day before a DST change. How many real hours pass?",
                 "Aware arithmetic keeps the wall clock, so you land at 12:00 the next day, which is 23 or 25 real hours away. Convert both to UTC and subtract to see real elapsed time.",
                 trap=True, twists=["Two aware datetimes share the same `ZoneInfo`. Does `b - a` account for the DST shift?"]),
            card("How do you time a block of code?",
                 "`start = time.perf_counter()` before and subtract after. It's monotonic and high resolution. `datetime.now()` can jump when the system clock is adjusted. For micro-benchmarks use `timeit`.",
                 twists=["Your elapsed time came out negative. What clock were you using?"]),
        ],
        checks=[
            predict("""
                from datetime import datetime, timedelta
                d = datetime(2024, 2, 28) + timedelta(days=2)
                print(d.date())
            """, ["2024-03-01", "2024-03-02", "2024-02-30", "Error: ValueError"], 0,
                    "2024 is a leap year, so Feb 28 + 2 days passes Feb 29 and lands on March 1."),
            predict("""
                from datetime import timedelta
                t = timedelta(hours=-1)
                print(t.days, t.seconds, t.total_seconds())
            """, ["-1 82800 -3600.0", "0 -3600 -3600.0", "0 3600 -3600.0", "-1 3600 -3600.0"], 0,
                    "A timedelta keeps `seconds` between 0 and 86399, so -1 hour is stored as -1 day plus 23 hours."),
            predict("""
                from datetime import datetime, timezone
                a = datetime(2025, 1, 1)
                b = datetime(2025, 1, 1, tzinfo=timezone.utc)
                print(a == b)
                print(a < b)
            """, ["False\nError: TypeError", "True\nFalse", "False\nFalse", "Error: TypeError"], 0,
                    "Equality between naive and aware is just False, but ordering them raises `TypeError`."),
            review("An AI wrote this token check. The DB stores aware UTC datetimes. What's wrong?",
                   """
                   from datetime import datetime, timedelta

                   def is_expired(created_at):
                       age = datetime.utcnow() - created_at
                       return age > timedelta(hours=1)
                   """,
                   ["Line 4: `utcnow()` is naive, so subtracting an aware value raises `TypeError`",
                    "Line 5: comparing timedeltas with `>` is not allowed",
                    "Line 4: should be `created_at - datetime.utcnow()`",
                    "Nothing is wrong"], 0,
                   "Naive minus aware fails. Use `datetime.now(timezone.utc)`; `utcnow()` is also deprecated since 3.12."),
        ],
        docs="https://docs.python.org/3/library/datetime.html",
    ),
    topic(
        "std-re", "Regular expressions", "interview", 2, 6, 30,
        covers=[
            "Raw strings for patterns",
            "match vs search vs fullmatch",
            "findall (and how groups change its result), finditer",
            "Groups, named groups (?P<name>) and non-capturing (?:)",
            "sub with backreferences and a function; split",
            "Character classes, quantifiers and anchors (^ $ \\b \\A \\Z)",
            "Greedy vs lazy quantifiers",
            "Flags: IGNORECASE, MULTILINE, DOTALL, VERBOSE",
            "compile and the module cache",
            "Lookahead and lookbehind",
            "Catastrophic backtracking (ReDoS); atomic groups and possessive quantifiers (3.11)",
            "re.escape for user input, and when not to use regex",
        ],
        brief=md(r"""
            - Write patterns as raw strings: `r"\d+"`.
            - `match` anchors at the start, `search` scans anywhere, `fullmatch` must cover the whole string.
            - `findall` returns strings, or tuples if the pattern has groups; `finditer` yields match objects.
            - `(?P<year>\d{4})` names a group; `(?:...)` groups without capturing.
            - `re.sub(r"(\w+)@", r"\1 at ", s)`, or pass a function. `re.split` splits on a pattern.
            - `*`, `+` are greedy; `*?`, `+?` are lazy: `<.*?>` matches one tag.
            - Building blocks: `\d \w \s [^,]`, `{2,5}`, anchors `^ $ \A \Z \b`, lookarounds `(?=...)` `(?<=...)`.
            - Flags: `re.I`, `re.M` (`^`/`$` per line), `re.S` (`.` matches `\n`), `re.X`. `re.compile` is for reuse; `re` caches anyway.
            - Nested quantifiers like `(a+)+` can take exponential time (ReDoS); 3.11 adds atomic `(?>...)` and possessive `a++`.
            - `re.escape(user_text)` before embedding input. Fixed text or JSON/HTML: use string methods or a parser.
            - **Trap:** `$` also matches before a final `\n`, so `re.match(r"\d+$", "42\n")` succeeds. Validate with `fullmatch`.
        """),
        deep=md(r"""
            ### Matching functions
            ```python
            import re
            re.match(r"\d+", "ab12")        # None: must start at index 0
            re.search(r"\d+", "ab12")       # <re.Match ... match='12'>
            re.fullmatch(r"\d+", "12a")     # None: whole string must match
            ```

            A match object has `.group()`, `.group(1)`, `.groups()`, `.groupdict()`, `.start()`, `.end()` and `.span()`. Check for `None` before calling them, or you get `AttributeError`.

            `findall` changes shape with groups: no groups gives a list of whole matches, one group gives a list of that group, several give tuples. A repeated group keeps only its last repetition: `re.findall(r"(\d)+", "123")` is `['3']`. Use `finditer` when you need positions or both whole match and groups.

            ### Building blocks
            - Classes: `\d` digit, `\w` word char (Unicode letters too), `\s` whitespace, `[A-Za-z_]`, `[^,]` "not a comma".
            - Quantifiers: `?`, `*`, `+`, `{3}`, `{2,5}`.
            - Anchors: `^` and `$` (line ends with `re.M`), `\A` and `\Z` (always string ends), `\b` word boundary.
            - Lookarounds match without consuming: `(?=...)`, `(?!...)`, `(?<=...)`, `(?<!...)`. Python lookbehinds need a fixed width.

            ```python
            m = re.search(r"(?P<y>\d{4})-(?P<m>\d\d)", "due 2025-07-14")
            m.group("y"), m.groupdict()      # ('2025', {'y': '2025', 'm': '07'})
            re.sub(r"(?P<y>\d{4})-(?P<m>\d\d)", r"\g<m>/\g<y>", "2025-07")   # '07/2025'
            re.sub(r"\d+", lambda m: str(int(m.group()) * 2), "a1 b20")      # 'a2 b40'
            re.split(r"\s*,\s*", "a , b,c")     # ['a', 'b', 'c']
            re.split(r"(,)", "a,b")             # ['a', ',', 'b']  captured separators are kept
            re.findall(r"\d+(?= USD)", "5 USD, 7 EUR")   # ['5']
            ```

            ### Greedy vs lazy
            `.*` grabs as much as possible and backtracks; `.*?` grabs as little as possible. On `"<a><b>"`, `<.*>` matches the whole string and `<.*?>` matches each tag. A negated class like `<[^>]*>` is often clearer and faster than lazy matching.

            ### Flags and compile
            `re.I` ignores case, `re.M` makes `^`/`$` work per line, `re.S` lets `.` match `\n`, `re.X` allows whitespace and `#` comments in long patterns. Combine with `|`, or inline as `(?i)`.

            `re.compile(p)` returns a pattern object with the same methods. The module caches recently used patterns, so compiling is mainly for naming and reuse, not a big speed win.

            ### Performance and safety
            Python's engine backtracks. Patterns with nested or overlapping quantifiers, like `(a+)+$` or `(\w+\s?)*$`, can take exponential time on a near-miss string. That's **ReDoS** when the input comes from users. Fixes: rewrite to remove ambiguity, cap input length, or (3.11+) use atomic groups `(?>...)` and possessive quantifiers `a++` that refuse to backtrack.

            Always `re.escape()` user text you embed in a pattern; otherwise `.` or `(` in a search box changes the meaning or crashes.

            `$` matches at the end or just before a trailing newline. For validation use `fullmatch` or `\Z`.

            ### When not to use regex
            Fixed substrings: `in`, `startswith`, `split`, `str.replace`. Structured formats: `json`, `csv`, `urllib.parse`, `ipaddress`, an HTML parser. Regex is for patterns in text, not for nested structure.

            Use it when: extracting or validating patterns in logs, user input or text, where string methods aren't enough.
        """),
        interview=[
            card("What's the difference between `re.match`, `re.search` and `re.fullmatch`?",
                 "`match` only tries at index 0, `search` tries every position, `fullmatch` requires the pattern to consume the whole string. For validation, `fullmatch` is the right one.",
                 twists=["`re.match(r'\\d+$', '123\\n')` returns a match. Why, and how do you reject it?"], trap=True),
            card("Explain greedy vs lazy quantifiers.",
                 "Greedy (`*`, `+`) takes as much as it can and backs off; lazy (`*?`, `+?`) takes as little as it can and extends. `<.*>` on `<a><b>` matches everything, `<.*?>` matches `<a>`.",
                 twists=["Rewrite `<.*?>` without a lazy quantifier."]),
            card("Why might `re.findall` return tuples or the wrong text?",
                 "With capture groups, `findall` returns the groups instead of the whole match: one group gives strings of that group, several give tuples. Use `(?:...)` for grouping you don't want to capture, or `finditer`.",
                 twists=["`re.findall(r'(\\d)+', '123 45')` returns `['3', '5']`. Explain."]),
            card("What is catastrophic backtracking?",
                 "A pattern with ambiguous nested quantifiers, such as `(a+)+$`, makes a backtracking engine try exponentially many splits when the match fails. User-controlled input then freezes the server (ReDoS). Remove the ambiguity, limit input length, or use atomic groups/possessive quantifiers (3.11+).",
                 twists=["Which is dangerous on `'a' * 30 + 'b'`: `a+$`, `(a+)+$`, `[ab]+`?"]),
            card("Why use raw strings for patterns?",
                 "In a normal string `\\b` is a backspace character and `\\d` triggers an invalid-escape warning. A raw string passes backslashes through so `re` sees `\\b` as a word boundary.",
                 twists=["`re.search('\\bcat\\b', 'a cat')` returns None. Why?"]),
        ],
        checks=[
            predict(r"""
                import re
                print(re.findall(r"(\w)(\d)", "a1 b2 c"))
            """, ["[('a', '1'), ('b', '2')]", "['a1', 'b2']", "['a', '1', 'b', '2']", "[('a1',), ('b2',)]"], 0,
                    "With two groups, `findall` returns a tuple of the groups for each match, not the whole match."),
            predict(r"""
                import re
                s = "<a><b>"
                print(re.findall(r"<.*>", s), re.findall(r"<.*?>", s))
            """, ["['<a><b>'] ['<a>', '<b>']", "['<a>', '<b>'] ['<a>', '<b>']", "['<a><b>'] ['<a><b>']", "['<a>'] ['<a>', '<b>']"], 0,
                    "Greedy `.*` runs to the last `>`; lazy `.*?` stops at the first one."),
            predict(r"""
                import re
                print(bool(re.match(r"\d+$", "42\n")), bool(re.fullmatch(r"\d+", "42\n")))
            """, ["True False", "False False", "True True", "False True"], 0,
                    "`$` also matches right before a trailing newline. `fullmatch` needs the whole string, newline included."),
            review("An AI wrote this to validate a username. What's wrong?",
                   r"""
                   import re

                   def valid_username(name: str) -> bool:
                       return re.match(r"[a-z0-9_]{3,16}", name) is not None
                   """,
                   ["Line 4: `match` only anchors the start, so `'bob; DROP TABLE'` passes",
                    "Line 4: `{3,16}` should be `{3-16}`",
                    "Line 4: needs `re.IGNORECASE` or it crashes on capitals",
                    "Nothing is wrong"], 0,
                   "The pattern matches the first 3-16 valid characters and ignores the rest. Use `re.fullmatch`."),
        ],
        docs="https://docs.python.org/3/library/re.html",
    ),
    topic(
        "std-math", "math, decimal, fractions, random and statistics", "core", 2, 5, 25,
        covers=[
            "Float error: 0.1 + 0.2 != 0.3; math.isclose, math.fsum and compensated sum() (3.12)",
            "math: floor, ceil, sqrt, isqrt, gcd, lcm, prod, comb, perm, inf, nan",
            "nan is not equal to itself; math.isnan",
            "decimal: build from strings, precision context, quantize and rounding modes",
            "Never mix Decimal and float in arithmetic",
            "fractions.Fraction for exact rationals",
            "random: seed, randint (inclusive) vs randrange, choice, choices (weights), sample, shuffle",
            "random.Random instances for isolated, reproducible streams",
            "random is not for security: use secrets",
            "statistics: mean, median, mode/multimode, stdev vs pstdev, quantiles",
        ],
        brief=md("""
            - Floats are binary approximations: `0.1 + 0.2 == 0.3` is `False`. Compare with `math.isclose`; add many with `math.fsum` or `sum()` (compensated since 3.12).
            - `math.floor`/`ceil` return ints; `math.isqrt(17)` is `4`, exact for huge ints. Also `gcd`, `lcm`, `prod`, `comb(n, k)`, `perm`.
            - `float("nan") != float("nan")`; test with `math.isnan`.
            - Money: `Decimal("0.10")` from a **string**, then `.quantize(Decimal("0.01"), ROUND_HALF_UP)`. `Decimal + float` raises `TypeError`.
            - `Fraction(1, 3) + Fraction(1, 6)` is exactly `1/2`.
            - `random.seed(42)` or a `random.Random(42)` instance makes runs repeatable. `randint(1, 6)` includes 6; `randrange(6)` doesn't. Never use `random` for tokens: use `secrets`.
            - `choices` picks with replacement (`weights=`), `sample` without; `shuffle` works in place and returns `None`.
            - `statistics`: `mean`, `median([1, 3, 2, 4])` is `2.5`, `mode`/`multimode`, `quantiles`; `stdev` is sample, `pstdev` population.
            - **Trap:** `Decimal(0.1)` copies the float's error: `0.1000000000000000055511151231257827...`.
        """),
        deep=md("""
            ### Why floats drift
            A `float` is a 64-bit binary fraction with about 15-17 significant digits. Most decimals, like 0.1, have no exact binary form, so tiny errors appear and accumulate.

            ```python
            import math
            0.1 + 0.2                         # 0.30000000000000004
            math.isclose(0.1 + 0.2, 0.3)      # True (relative tolerance 1e-9)
            total = 0.0
            for _ in range(10):
                total += 0.1
            total                             # 0.9999999999999999
            ```

            `math.fsum` adds without accumulating error. Since 3.12 the built-in `sum()` of floats also uses compensated summation, so `sum([0.1] * 10)` is `1.0`, but a `+=` loop still drifts.

            `math.isclose(a, b, abs_tol=1e-9)` is needed when comparing to zero, because relative tolerance of zero is zero.

            ### math
            `floor`, `ceil` and `trunc` return `int`. `sqrt` returns a float; `isqrt(n)` returns the exact integer square root, safe for 100-digit numbers. `gcd` and `lcm` take any number of ints (3.9+). `prod(it)` multiplies, `comb(n, k)` and `perm(n, k)` count, `dist(p, q)` is Euclidean distance. `math.inf` beats every number, and `nan` compares unequal to everything including itself, so `x != x` is the classic nan test.

            ### decimal
            `Decimal` does base-10 arithmetic, so 0.1 is exact. Build from strings or ints; `Decimal(0.1)` faithfully copies the float's binary error.

            ```python
            from decimal import Decimal, ROUND_HALF_UP, localcontext
            price = Decimal("19.99") * 3              # Decimal('59.97')
            tax = (price * Decimal("0.18")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            tax                                       # Decimal('10.79')
            with localcontext() as ctx:
                ctx.prec = 5
                Decimal(1) / Decimal(7)               # Decimal('0.14286')
            ```

            Default precision is 28 significant digits. The default rounding mode is `ROUND_HALF_EVEN` (banker's), so money code usually sets `ROUND_HALF_UP` explicitly. `Decimal + float` raises `TypeError` on purpose. Trailing zeros are kept: `Decimal("1.10")` prints as `1.10`.

            ### fractions
            `Fraction(numerator, denominator)` stores exact ratios in lowest terms. `Fraction("0.1")` is `1/10`; `Fraction(0.1)` is a huge exact ratio of the float. `limit_denominator(100)` finds a close simple fraction. It's slower than float, so use it for exactness, not speed.

            ### random
            A Mersenne Twister generator: fast, reproducible, predictable.

            ```python
            import random
            random.seed(7)               # same sequence every run
            random.randint(1, 6)         # 1..6 inclusive
            random.randrange(0, 10, 2)   # 0, 2, 4, 6 or 8
            random.choices("ab", weights=[9, 1], k=5)   # with replacement
            random.sample(range(100), 3)  # 3 distinct values
            rng = random.Random(1)        # its own stream, unaffected by other code
            ```

            `shuffle(lst)` mutates and returns `None`. For tests and simulations prefer a `random.Random(seed)` instance over the global seed. Because the output can be predicted from earlier outputs, never use `random` for tokens, passwords or anything an attacker benefits from guessing: use `secrets`.

            ### statistics
            `mean`, `fmean` (faster, float), `median` (averages the middle two), `median_low`/`median_high`, `mode` (first of the most common since 3.8), `multimode` (all of them), `stdev`/`variance` (sample, divide by n-1) vs `pstdev`/`pvariance` (population, divide by n), `quantiles(data, n=4)` for quartiles, and `correlation`/`linear_regression` (3.10+). Use numpy or pandas for large arrays.

            Use it when: you need exact money (decimal), exact ratios (fractions), reproducible randomness (random with a seed) or quick summary stats without numpy.
        """),
        interview=[
            card("Why is `0.1 + 0.2 != 0.3`, and how do you compare floats?",
                 "Floats are binary fractions, and 0.1 and 0.2 can't be represented exactly, so the sum is `0.30000000000000004`. Compare with `math.isclose`, or use `Decimal` when exact decimal results matter.",
                 twists=["`math.isclose(x, 0.0)` returns False for `x = 1e-12`. Why?"]),
            card("How do you handle money in Python?",
                 "Use `Decimal` built from strings, or integer cents. Round with `quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)` at defined points. Never use float, and never build a Decimal from a float.",
                 twists=["What's wrong with `Decimal(19.99)`?", "What does `Decimal('1.5') + 1.5` do?"], trap=True),
            card("`randint` vs `randrange`?",
                 "`randint(a, b)` includes both ends. `randrange(a, b)` excludes `b`, like `range`, and accepts a step.",
                 twists=["Simulate a fair die with `randrange`."]),
            card("Is `random` safe for generating a password reset token?",
                 "No. Mersenne Twister output is predictable once enough values are observed. Use `secrets.token_urlsafe()`, which reads the OS's cryptographic generator.",
                 trap=True, twists=["Seeding `random` with the current time makes it unpredictable, right?"]),
            card("`statistics.stdev` vs `pstdev`?",
                 "`stdev` treats the data as a sample and divides by n-1; `pstdev` treats it as the whole population and divides by n. With small n the sample value is noticeably larger.",
                 twists=["Why does `stdev([5])` raise but `pstdev([5])` return 0?"]),
        ],
        checks=[
            predict("""
                import math
                print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3), math.isqrt(17))
            """, ["False True 4", "True True 4", "False True 4.123105625617661", "False False 4"], 0,
                    "The float sum is slightly off, `isclose` allows a relative tolerance, and `isqrt` returns the integer floor of the root."),
            predict("""
                from decimal import Decimal
                print(Decimal("0.1") + Decimal("0.2"), Decimal(0.1) == Decimal("0.1"))
            """, ["0.3 False", "0.3 True", "0.30000000000000004 False", "Error: TypeError"], 0,
                    "String-built Decimals are exact. `Decimal(0.1)` carries the float's binary error, so it isn't equal to `Decimal('0.1')`."),
            predict("""
                import random, statistics
                nums = [3, 1, 2, 4]
                print(random.shuffle(nums) is None, statistics.median(nums), statistics.mode([1, 2, 2, 3, 3]))
            """, ["True 2.5 2", "False 2.5 2", "True 2 2", "True 2.5 3"], 0,
                    "`shuffle` returns None. The median of four values averages the middle two whatever the order. `mode` returns the first most common value."),
            review("An AI wrote this password reset helper. What's wrong?",
                   """
                   import random
                   import string

                   def reset_token(n=32):
                       chars = string.ascii_letters + string.digits
                       return "".join(random.choice(chars) for _ in range(n))
                   """,
                   ["Line 6: `random` is predictable; use `secrets.choice` or `secrets.token_urlsafe`",
                    "Line 5: the alphabet is too small to be secure",
                    "Line 6: `random.choice` can't pick from a string",
                    "Nothing is wrong"], 0,
                   "Mersenne Twister isn't a cryptographic generator. An attacker who sees enough tokens can predict the next ones."),
        ],
        docs="https://docs.python.org/3/library/decimal.html",
    ),
    topic(
        "std-os-sys", "os, sys, subprocess, shutil and environment variables", "core", 2, 5, 25,
        covers=[
            "os.environ (strings only, KeyError) vs os.getenv with a default",
            "Environment changes reach the current process and its children only",
            "os.getcwd, chdir, listdir, scandir, walk, makedirs(exist_ok=True)",
            "os.path.join drops earlier parts when a later one is absolute; pathlib preferred",
            "sys.argv, sys.exit and exit codes (SystemExit is a BaseException)",
            "sys.path, sys.modules, sys.stdin/stdout/stderr, version_info, platform",
            "subprocess.run with a list, capture_output, text, check, timeout",
            "shell=True with user input is command injection; shlex.quote / shlex.split",
            "shutil: copy vs copy2, copytree, rmtree, move, which, disk_usage",
            "os.cpu_count and os.process_cpu_count (3.13)",
        ],
        brief=md("""
            - `os.environ["KEY"]` raises `KeyError` if missing; `os.getenv("KEY", "default")` doesn't. Values are always strings: `int(os.getenv("PORT", "8000"))`.
            - Setting `os.environ` affects this process and children it starts, never the parent shell.
            - `os.getcwd`/`chdir`, `os.listdir`, `os.scandir` (faster, gives file types), `os.walk` (recursive), `os.makedirs(p, exist_ok=True)`. Prefer `pathlib`.
            - `os.path.join("/srv", "/etc/passwd")` is `/etc/passwd`: an absolute part discards the rest.
            - `sys.argv[0]` is the script; args follow. `sys.exit(1)` raises `SystemExit`; nonzero means failure.
            - `sys.path` is the import search list, `sys.modules` the cache; `sys.stderr` for errors; `sys.version_info >= (3, 12)`, `sys.platform`.
            - `subprocess.run(["git", "status"], capture_output=True, text=True, check=True, timeout=10)`.
            - `shutil.copy2` keeps metadata, `copytree`/`rmtree` work recursively, `move`, `which("git")`, `disk_usage`. `os.process_cpu_count()` (3.13) counts usable CPUs.
            - **Trap:** `subprocess.run(f"ping {host}", shell=True)` lets `host = "x; rm -rf ~"` run commands. Pass a list (`shlex.split` builds one).
        """),
        deep=md("""
            ### Environment variables
            `os.environ` is a dict-like view of the process environment. Keys and values must be `str`; assigning an int raises `TypeError`. Reading a missing key raises `KeyError`, so use `os.getenv(name, default)` or `os.environ.get` for optional settings and convert types yourself.

            ```python
            import os
            port = int(os.getenv("PORT", "8000"))
            debug = os.getenv("DEBUG", "0") == "1"     # "False" would be truthy as a string
            os.environ["MODE"] = "test"                # visible to subprocesses started after this
            ```

            A child process inherits a copy; it can never change its parent's environment. That's why a Python script can't `export` into your shell.

            ### Files and directories with os
            - `os.getcwd()`, `os.chdir(p)` (process-wide, so it surprises other code and threads).
            - `os.listdir(p)` gives names; `os.scandir(p)` yields entries with cached `is_file()`/`is_dir()`, much faster on big folders.
            - `os.walk(top)` yields `(dirpath, dirnames, filenames)`; edit `dirnames` in place to skip folders.
            - `os.makedirs(p, exist_ok=True)`, `os.remove`, `os.replace(src, dst)` (atomic rename that overwrites).

            `os.path.join("/srv/uploads", name)` returns just `name` if `name` is absolute, so a filename like `/etc/passwd` escapes the folder. Resolve and check the result stays inside the base directory. `pathlib.Path` does the same work with nicer syntax and is the modern default.

            ### sys
            - `sys.argv`: list of strings; `argv[0]` is the script path.
            - `sys.exit(code)` raises `SystemExit`. `0` or `None` means success; an int is the exit status; a string is printed to stderr and exits with 1. Because it inherits from `BaseException`, `except Exception` doesn't swallow it, but a bare `except:` does.
            - `sys.path`: the script's directory first, then `PYTHONPATH`, then the standard library and site-packages. A local file named `random.py` shadows the real module.
            - `sys.modules` caches imported modules; `sys.stdin`, `sys.stdout`, `sys.stderr` are file objects (write errors to stderr so pipes stay clean).
            - `sys.version_info`, `sys.platform` (`"linux"`, `"win32"`, `"darwin"`), `sys.getrecursionlimit()`, `sys.getsizeof()` (shallow size only).

            ### subprocess
            ```python
            import subprocess
            r = subprocess.run(["git", "rev-parse", "HEAD"],
                               capture_output=True, text=True, check=True, timeout=10)
            r.stdout.strip()      # the commit hash
            ```

            - Pass a **list** of arguments. No shell is involved, so spaces and `;` in values are harmless.
            - `check=True` raises `CalledProcessError` on a nonzero exit; without it, check `r.returncode` yourself.
            - `text=True` decodes bytes to `str`; `timeout` raises `TimeoutExpired` and kills the child.
            - `shell=True` with any outside input is **command injection**. If you truly need a shell, quote each value with `shlex.quote`. `shlex.split` turns a command string into a safe list.
            - `Popen` is for streaming output or talking to a long-running child. `os.system` is legacy.

            ### shutil
            `copy` copies content and permissions; `copy2` also keeps timestamps. `copytree(src, dst, dirs_exist_ok=True)` and `rmtree(p)` work recursively (`rmtree` deletes without asking, so double-check the path). `move` works across filesystems. `which("ffmpeg")` returns a path or `None`. `disk_usage("/")` reports total, used and free bytes. `make_archive` builds zip or tar files.

            `os.cpu_count()` counts machine CPUs; `os.process_cpu_count()` (3.13) counts those this process may use, which matters in containers.

            Use it when: scripts read config, call other programs, or move files around.
        """),
        interview=[
            card("Why is `subprocess.run(cmd, shell=True)` risky?",
                 "With `shell=True` the string goes to `/bin/sh`, so any outside value containing `;`, `&&` or backticks runs extra commands. Pass a list of arguments with `shell=False` (the default); quote with `shlex.quote` only if a shell is unavoidable.",
                 twists=["The input is a filename from a form. What filename deletes the home directory?"]),
            card("How do you read an optional integer setting from the environment?",
                 "`int(os.getenv('WORKERS', '4'))`. Environment values are always strings, `os.environ[...]` raises on a missing key, and booleans need an explicit comparison since `'False'` is truthy.",
                 twists=["`if os.getenv('DEBUG'):` is True when `DEBUG=0`. Why?"], trap=True),
            card("Does `except Exception` catch `sys.exit()`?",
                 "No. `sys.exit` raises `SystemExit`, which inherits from `BaseException` along with `KeyboardInterrupt`, so `except Exception` lets it through. A bare `except:` or `except BaseException` would swallow it.",
                 twists=["A worker loop with `except: pass` ignores Ctrl+C. Why?"], trap=True),
            card("Can a Python script change an environment variable in the terminal that launched it?",
                 "No. A process gets a copy of its parent's environment; changes affect only itself and children started afterwards. Shells use `source` or `eval $(...)` for that.",
                 twists=["You set `os.environ['PATH']` and then call `subprocess.run`. Does the child see it?"]),
            card("How does Python decide where `import x` comes from?",
                 "It checks `sys.modules` first, then searches `sys.path` in order: the script's directory, `PYTHONPATH`, the stdlib, site-packages. A file in your project with a stdlib name shadows the real module.",
                 twists=["`import random` gives `AttributeError: module 'random' has no attribute 'randint'`. Likely cause?"]),
        ],
        checks=[
            predict("""
                import posixpath
                print(posixpath.join("/srv/uploads", "/etc/passwd"))
            """, ["/etc/passwd", "/srv/uploads/etc/passwd", "/srv/uploads//etc/passwd", "Error: ValueError"], 0,
                    "An absolute later component discards everything before it. `os.path` is `posixpath` on Linux and macOS, so uploads can escape the folder."),
            predict("""
                import os
                os.environ["LF_PORT"] = 8080
            """, ["Error: TypeError", "", "8080", "Error: ValueError"], 0,
                    "Environment values must be strings. Write `str(8080)`, and convert back with `int()` when reading."),
            predict("""
                import sys
                try:
                    try:
                        sys.exit(2)
                    except Exception:
                        print("Exception")
                except BaseException as e:
                    print(type(e).__name__, e.code)
            """, ["SystemExit 2", "Exception", "Exception\nSystemExit 2", "Error: SystemExit"], 0,
                    "`SystemExit` isn't an `Exception` subclass, so it skips the inner handler and is caught as a `BaseException`."),
            review("An AI wrote this health-check endpoint helper. What's wrong?",
                   """
                   import subprocess

                   def ping(host: str) -> bool:
                       result = subprocess.run(f"ping -c 1 {host}", shell=True,
                                               capture_output=True)
                       return result.returncode == 0
                   """,
                   ["Line 4: user-supplied `host` goes through a shell, so `x; rm -rf ~` runs commands",
                    "Line 6: return code 0 means failure",
                    "Line 5: `capture_output` needs `text=True` or it raises",
                    "Nothing is wrong"], 0,
                   "Pass `['ping', '-c', '1', host]` without `shell=True`, and add a `timeout`. Validating `host` is a good extra layer."),
        ],
        docs="https://docs.python.org/3/library/subprocess.html",
    ),
    topic(
        "std-cli-logging", "Command-line tools with argparse, and logging", "core", 2, 6, 30,
        covers=[
            "ArgumentParser, positional vs optional arguments, auto --help",
            "type=, default=, choices=, required=, nargs=",
            "Flags with action='store_true' and BooleanOptionalAction; dashes become underscores",
            "The type=bool trap",
            "Subcommands with add_subparsers; mutually exclusive groups",
            "main(argv=None) for testability; exit code 2 on bad arguments; console scripts",
            "Logging levels and the root logger's default WARNING",
            "basicConfig runs once (force=True), format strings",
            "getLogger(__name__), the logger hierarchy and propagation",
            "Handlers and formatters; logger level vs handler level",
            "Lazy %-style arguments and log.exception for tracebacks",
            "Libraries add NullHandler and never configure logging",
        ],
        brief=md("""
            - `p = argparse.ArgumentParser()`, then `p.add_argument("path")` (positional) and `p.add_argument("-n", "--count", type=int, default=1)` (optional). `--help` is generated.
            - `action="store_true"` makes a flag; `--dry-run` becomes `args.dry_run`. `choices=[...]`, `nargs="+"`, `required=True` validate input.
            - `BooleanOptionalAction` gives `--x/--no-x`; `add_subparsers` builds `git commit`-style commands. Bad arguments print usage and exit with code 2.
            - Write `def main(argv=None): args = p.parse_args(argv)` so tests can pass a list; expose it via `[project.scripts]`.
            - Logging levels: DEBUG < INFO < WARNING < ERROR < CRITICAL. The root logger shows WARNING and up until configured.
            - Configure once at program start: `logging.basicConfig(level=logging.INFO, format=...)` (ignored if handlers exist, unless `force=True`). In modules: `log = logging.getLogger(__name__)`.
            - Records pass the logger's level, then each handler's, then propagate to parent loggers. Libraries add only `NullHandler`.
            - `log.info("user %s", uid)` formats only if the record is emitted. In `except`, `log.exception("msg")` adds the traceback.
            - **Trap:** `type=bool` turns `--force False` into `True`, because `bool("False")` is `True`.
        """),
        deep=md("""
            ### argparse
            ```python
            import argparse

            def build_parser():
                p = argparse.ArgumentParser(description="Resize images")
                p.add_argument("paths", nargs="+", help="files to resize")
                p.add_argument("-w", "--width", type=int, default=800)
                p.add_argument("--format", choices=["png", "jpg"], default="png")
                p.add_argument("--dry-run", action="store_true")
                p.add_argument("--color", action=argparse.BooleanOptionalAction, default=True)
                return p

            def main(argv=None):
                args = build_parser().parse_args(argv)
                print(args.paths, args.width, args.dry_run, args.color)
                return 0

            if __name__ == "__main__":
                raise SystemExit(main())
            ```

            `main(["a.png", "--no-color"])` prints `['a.png'] 800 False False`.

            - Positional names have no dashes and are required. Options start with `-` or `--` and are optional unless `required=True`.
            - `type` is any callable that takes a string: `int`, `float`, `pathlib.Path`, or your own parser. Raise `argparse.ArgumentTypeError` in it for a clean message.
            - `type=bool` is wrong: every non-empty string is truthy. Use `store_true` or `BooleanOptionalAction` (3.9+), which generates `--color/--no-color`.
            - `nargs`: `"?"` (0 or 1), `"*"` (0+), `"+"` (1+), or a number. Dashes in option names become underscores in `args`.
            - Invalid input prints usage plus an error to stderr and exits with status 2. `parse_args` calls `sys.exit`, so tests catch `SystemExit`.
            - Subcommands like `git commit`: `sub = p.add_subparsers(dest="cmd", required=True)`, then `c = sub.add_parser("commit")` with its own arguments. `p.add_mutually_exclusive_group()` enforces "one of these".
            - `parse_args(argv)` with `argv=None` reads `sys.argv[1:]`; passing a list makes the CLI testable without a subprocess.

            To install a command, list `name = "pkg.cli:main"` under `[project.scripts]` in `pyproject.toml`. Third-party `click` and `typer` build on the same ideas with decorators or type hints.

            ### logging
            Messages go to a named **logger**, which passes records at or above its level to its **handlers**, then propagates them up to its parent. Names form a tree by dots: `app.db` is a child of `app`, and everything ends at the root logger.

            ```python
            import logging
            log = logging.getLogger(__name__)          # in every module

            # once, in the entry point only:
            logging.basicConfig(
                level=logging.INFO,
                format="%(asctime)s %(levelname)s %(name)s: %(message)s",
            )

            log.debug("hidden at INFO")
            log.info("loaded %d rows from %s", 120, "users.csv")
            try:
                1 / 0
            except ZeroDivisionError:
                log.exception("import failed")          # ERROR plus traceback
            ```

            Key rules:
            - Levels are numbers: DEBUG 10, INFO 20, WARNING 30, ERROR 40, CRITICAL 50. Unconfigured, the root level is WARNING, so `info` calls vanish.
            - `basicConfig` does nothing if the root logger already has handlers. Call it once at startup, or pass `force=True` (3.8+) to replace them.
            - A record must pass the logger's level, then each handler's level. A DEBUG logger with an INFO handler still hides DEBUG on that handler.
            - Pass arguments separately: `log.info("x=%s", x)`. Formatting is skipped when the level is off, and log aggregators can group identical templates. f-strings always format.
            - `log.exception()` belongs inside `except`; `log.error("failed")` there loses the traceback.
            - Handlers: `StreamHandler` (stderr by default), `FileHandler`, `RotatingFileHandler`, `TimedRotatingFileHandler`. `logging.config.dictConfig` sets up larger apps from a dict.
            - If you attach a handler to `app` and also to the root, each record prints twice through propagation. Set `propagate = False` or attach handlers only at the root.
            - Library code calls `getLogger(__name__)` and, at most, adds `logging.NullHandler()`. Calling `basicConfig` from a library hijacks the application's setup.

            `print` is for program output; logging is for diagnostics that need levels, timestamps and routing.

            Use it when: a script grows options, or anything runs unattended and you need to know what happened.
        """),
        interview=[
            card("Why might a `log.info()` call print nothing?",
                 "The root logger defaults to WARNING until something configures it. Call `logging.basicConfig(level=logging.INFO)` once at startup. Also check that `basicConfig` wasn't silently ignored because handlers already existed.",
                 twists=["You called `basicConfig(level=DEBUG)` but still see no debug lines. Name two causes."]),
            card("Why write `log.info('x=%s', x)` instead of an f-string?",
                 "The %-style arguments are only formatted if the record is actually emitted, so disabled debug logs cost almost nothing, and tools can group messages by template. An f-string is always built.",
                 twists=["When does that laziness not help?"]),
            card("Should a library call `logging.basicConfig`?",
                 "No. Configuration belongs to the application. A library uses `logging.getLogger(__name__)` and can add a `NullHandler`; the app decides levels, formats and destinations.",
                 twists=["A user says your package floods their logs with DEBUG lines. What did you probably do?"]),
            card("How do you accept a boolean option in argparse?",
                 "`action='store_true'` for an on/off flag, or `argparse.BooleanOptionalAction` for `--x/--no-x`. `type=bool` is a trap: `bool('False')` is True.",
                 trap=True),
            card("How do you unit-test an argparse CLI?",
                 "Give `main` an `argv` parameter, pass it to `parse_args(argv)`, and call `main(['--width', '10'])` in tests. Bad input raises `SystemExit` with code 2, which tests can assert.",
                 twists=["What exit code does argparse use for invalid arguments, and where does the message go?"]),
        ],
        checks=[
            predict("""
                import argparse
                p = argparse.ArgumentParser()
                p.add_argument("n", type=int)
                p.add_argument("--dry-run", action="store_true")
                a = p.parse_args(["5", "--dry-run"])
                print(a.n * 2, a.dry_run)
            """, ["10 True", "55 True", "10 False", "Error: AttributeError"], 0,
                    "`type=int` converts the string, and `--dry-run` is stored as `dry_run`."),
            predict("""
                import logging, sys
                log = logging.getLogger("lf.s08.levels")
                log.addHandler(logging.StreamHandler(sys.stdout))
                log.info("one")
                log.warning("two")
            """, ["two", "one\ntwo", "", "one"], 0,
                    "This logger has no level of its own, so it inherits the root's default WARNING. `info` is dropped."),
            predict("""
                import logging, sys
                log = logging.getLogger("lf.s08.fmt")
                h = logging.StreamHandler(sys.stdout)
                h.setFormatter(logging.Formatter("%(levelname)s:%(name)s:%(message)s"))
                log.addHandler(h)
                log.setLevel(logging.DEBUG)
                log.propagate = False
                log.debug("x=%s", 5)
            """, ["DEBUG:lf.s08.fmt:x=5", "DEBUG:root:x=5", "x=%s 5", ""], 0,
                    "The logger's own level is DEBUG and the handler has no level, so the record passes and is formatted with its arguments."),
            review("An AI wrote this CLI option. What's wrong?",
                   """
                   import argparse

                   p = argparse.ArgumentParser()
                   p.add_argument("--force", type=bool, default=False)
                   args = p.parse_args()
                   if args.force:
                       delete_everything()
                   """,
                   ["Line 4: `type=bool` makes `--force False` truthy, so it deletes anyway",
                    "Line 4: `default=False` must be a string",
                    "Line 6: `args.force` is a string, so the `if` always fails",
                    "Nothing is wrong"], 0,
                   "`bool('False')` is True because the string is non-empty. Use `action='store_true'`."),
        ],
        docs="https://docs.python.org/3/howto/logging.html",
    ),
    topic(
        "std-data-formats", "pickle, sqlite3, tomllib, hashlib and secrets", "interview", 1, 6, 30,
        covers=[
            "pickle dumps/loads any Python object, but only Python can read it",
            "Unpickling untrusted data runs arbitrary code (__reduce__); use JSON for interchange",
            "What pickle can't handle: lambdas, open files, sockets; class changes break old pickles",
            "sqlite3: connect, execute, fetch, executemany, :memory:",
            "Parameter placeholders (? and :name) vs string formatting (SQL injection)",
            "Transactions: `with con:` commits or rolls back but doesn't close; row_factory",
            "tomllib (3.11+): read-only, load needs a binary file",
            "hashlib: sha256, digest vs hexdigest, update() for streams, file_digest (3.11)",
            "md5/sha1 are not for security; passwords need a slow salted hash",
            "hmac and constant-time comparison",
            "secrets: token_hex, token_urlsafe, choice, compare_digest",
        ],
        brief=md("""
            - `pickle.dumps(obj)` / `loads(b)` round-trip almost any Python object except lambdas, files and sockets. Python-only, tied to your class definitions.
            - **Never unpickle untrusted data**: loading can run arbitrary code. Use JSON between systems.
            - `sqlite3.connect("app.db")` (or `":memory:"`) gives a full SQL database in one file. Always pass values as parameters: `con.execute("SELECT * FROM u WHERE id = ?", (uid,))`.
            - `with con:` commits on success and rolls back on error, but doesn't close the connection. `con.row_factory = sqlite3.Row` gives dict-like rows.
            - `tomllib.load(f)` (3.11+) reads TOML from a file opened in `"rb"`. It can't write.
            - `hashlib.sha256(data).hexdigest()` hashes bytes; `update()` in chunks or `file_digest` (3.11) for files. MD5/SHA-1 are checksums only. Sign messages with `hmac`.
            - Passwords: `hashlib.scrypt` or argon2/bcrypt with a salt, never plain SHA-256 or MD5.
            - `secrets.token_urlsafe(32)` for tokens; `secrets.compare_digest(a, b)` to compare them.
            - **Trap:** building SQL with f-strings is SQL injection, even in a "small internal script".
        """),
        deep=md("""
            ### pickle
            Serialises Python objects (dicts, tuples, sets, class instances) to bytes and back. Instances are saved by reference to their class's import path plus their state, so the class must be importable when loading, and renaming it breaks old pickles. Lambdas, nested functions, open files, locks and sockets can't be pickled.

            ```python
            import pickle
            blob = pickle.dumps({"a": (1, 2), "s": {3}})
            pickle.loads(blob)        # {'a': (1, 2), 's': {3}}  tuple and set survive (JSON can't)
            ```

            **Security:** a pickle stream is a small program. An object's `__reduce__` can tell the loader to call any function, such as `os.system`, with any arguments. Loading a pickle from a user upload, a network peer or a downloaded model file is remote code execution. There is no safe mode. For untrusted or cross-language data use JSON, MessagePack or Protocol Buffers; for ML weights, formats like safetensors. `shelve` and `multiprocessing` use pickle under the hood, so the same rule applies.

            ### sqlite3
            A serverless SQL database in a single file, built in.

            ```python
            import sqlite3
            con = sqlite3.connect(":memory:")
            con.row_factory = sqlite3.Row             # rows behave like dicts
            with con:                                 # one transaction
                con.execute("CREATE TABLE u (id INTEGER PRIMARY KEY, name TEXT)")
                con.executemany("INSERT INTO u (name) VALUES (?)", [("ann",), ("bo",)])
            row = con.execute("SELECT * FROM u WHERE name = :n", {"n": "bo"}).fetchone()
            row["id"], row["name"]                    # (2, 'bo')
            con.close()
            ```

            - Placeholders (`?` or `:name`) send values separately from the SQL, so quotes in data can't change the query. Formatting values into the string is SQL injection.
            - `with con:` commits or rolls back. It does not close; call `con.close()` or use `contextlib.closing`.
            - Without `with` or `commit()`, writes may be lost when the program ends.
            - SQLite allows one writer at a time. It's great for local apps, tests and prototypes; a multi-user web backend usually wants PostgreSQL.

            ### tomllib
            TOML is the config format of `pyproject.toml`. `tomllib` (3.11+) parses it into dicts, lists, ints, floats, bools and datetimes.

            ```python
            import tomllib
            with open("pyproject.toml", "rb") as f:     # binary mode is required
                cfg = tomllib.load(f)
            tomllib.loads('[db]\nport = 5432')          # {'db': {'port': 5432}}
            ```

            It's read-only; writing needs the third-party `tomli-w`.

            ### hashlib and hmac
            A hash maps bytes to a fixed-size fingerprint. `sha256` gives 32 bytes: `digest()` returns them, `hexdigest()` returns 64 hex characters. Hash text with `.encode()` first. For large files call `update()` with chunks, or `hashlib.file_digest(f, "sha256")` (3.11+); the result equals hashing everything at once.

            MD5 and SHA-1 are broken for security (collisions can be manufactured) but fine as non-security checksums. Fast hashes are wrong for passwords because attackers can test billions per second. Use a slow, salted function: `hashlib.scrypt`, `hashlib.pbkdf2_hmac` with a random salt and many iterations, or argon2/bcrypt packages.

            To prove a message came from someone sharing a secret key, use `hmac.new(key, msg, "sha256")`, not `sha256(key + msg)`. Compare signatures with `hmac.compare_digest`, which takes the same time whether the first or last byte differs.

            ### secrets
            Reads the OS's cryptographic random source. `token_bytes(n)`, `token_hex(n)` (2n hex chars), `token_urlsafe(n)` for links and API keys, `choice(seq)` and `randbelow(n)` for random picks, `compare_digest` for constant-time comparison. Use it for anything security-related; use `random` for simulations.

            Use it when: caching Python objects you created (pickle), storing local data (sqlite3), reading config (tomllib), verifying integrity (hashlib) or creating tokens (secrets).
        """),
        interview=[
            card("Why is `pickle.loads` on user data dangerous?",
                 "Unpickling can call arbitrary callables through `__reduce__`, so a crafted payload runs code like `os.system(...)` on your machine. There's no safe mode. Only load pickles you produced and stored where no one else can write.",
                 twists=["A teammate wants to accept uploaded `.pkl` model files. What do you say?",
                         "Which is NOT safe for untrusted input: `json.loads`, `tomllib.loads`, `pickle.loads`, `ast.literal_eval`?"], trap=True),
            card("How do you prevent SQL injection with sqlite3?",
                 "Pass values as parameters: `execute('... WHERE name = ?', (name,))`. The driver sends them separately from the SQL text, so they can't change the query. Never use f-strings, `%` or `+` to put values into SQL.",
                 twists=["Can you parameterise a table name the same way? What do you do instead?"]),
            card("How should passwords be stored?",
                 "As a slow, salted hash: argon2 or bcrypt, or stdlib `hashlib.scrypt`/`pbkdf2_hmac` with a random per-user salt. Plain SHA-256 is too fast and unsalted hashes fall to precomputed tables.",
                 twists=["Why is SHA-256 secure for file integrity but bad for passwords?"]),
            card("Why compare tokens with `secrets.compare_digest` instead of `==`?",
                 "`==` stops at the first differing byte, so response time leaks how much of a guess was right. `compare_digest` takes the same time regardless, closing that timing side channel.",
                 twists=["Where else in a web app does this matter besides login?"]),
            card("Does `with sqlite3.connect(...) as con:` close the connection?",
                 "No. The context manager wraps a transaction: it commits on success and rolls back on an exception, then leaves the connection open. Close it explicitly or wrap with `contextlib.closing`.",
                 trap=True),
        ],
        checks=[
            concept("A service loads user-uploaded `.pkl` files with `pickle.load`. What's the real risk?",
                    ["Remote code execution: unpickling can call any function the payload names",
                     "Only a crash on malformed files",
                     "Memory use, because pickles are large",
                     "None, if the file extension is checked"], 0,
                    "Pickle is a mini program that can invoke callables like `os.system`. Never unpickle data you didn't produce."),
            predict("""
                import hashlib, secrets
                h = hashlib.sha256(b"ab")
                g = hashlib.sha256()
                g.update(b"a")
                g.update(b"b")
                print(h.hexdigest() == g.hexdigest(), len(h.hexdigest()), len(h.digest()), len(secrets.token_hex(16)))
            """, ["True 64 32 32", "False 64 32 32", "True 32 32 16", "True 64 64 32"], 0,
                    "Chunked `update` calls equal one hash of the whole input. SHA-256 is 32 bytes, 64 hex characters, and `token_hex(16)` makes 16 random bytes into 32 hex characters."),
            predict("""
                import tomllib
                cfg = tomllib.loads('port = 8080\\nname = "api"\\n[db]\\nhost = "x"')
                print(cfg["port"] + 1, cfg["db"])
            """, ["8081 {'host': 'x'}", "80801 {'host': 'x'}", "8081 {'db': {'host': 'x'}}", "Error: TypeError"], 0,
                    "TOML integers parse to `int`, and a `[db]` table becomes a nested dict."),
            review("An AI wrote this login lookup. What's wrong?",
                   """
                   import sqlite3

                   def find_user(con: sqlite3.Connection, email: str):
                       sql = f"SELECT id, pw_hash FROM users WHERE email = '{email}'"
                       return con.execute(sql).fetchone()
                   """,
                   ["Line 4: f-string SQL is injectable; `' OR '1'='1` matches every user",
                    "Line 5: `fetchone` returns a list, not a row",
                    "Line 4: SQLite needs double quotes around strings",
                    "Nothing is wrong"], 0,
                   "Use `con.execute('SELECT id, pw_hash FROM users WHERE email = ?', (email,))`."),
        ],
        docs="https://docs.python.org/3/library/pickle.html",
    ),
    topic(
        "std-system-tools", "Running programs and moving files: subprocess, shutil, zipfile, env vars", "interview", 2, 5, 28,
        covers=[
            "subprocess.run with an argument list, check=True, capture_output, text and timeout",
            "Exit codes: 0 means success, returncode, CalledProcessError and TimeoutExpired; some tools use non-zero for normal answers",
            "FileNotFoundError when the program isn't installed; shutil.which to check first",
            "shell=True with outside input is command injection",
            "cwd= and env=: env replaces the whole environment, so merge with os.environ",
            "shutil: copy2, copytree, move, rmtree (onexc in 3.12), disk_usage, make_archive",
            "zipfile and tarfile: write, list, read, extract; tarfile filter='data' (3.12, default in 3.14)",
            "tempfile: TemporaryDirectory, NamedTemporaryFile, mkstemp",
            "os.environ and .env files with python-dotenv; secrets stay out of code and git",
        ],
        brief=md("""
            - `subprocess.run(["git", "pull"], check=True, capture_output=True, text=True, timeout=60)`: arguments as a list, raise on failure, output as `str`, never hang forever.
            - Exit code `0` means success. Without `check=True` a failure just sets `r.returncode`; with it you get `CalledProcessError` (`.returncode`, `.stderr`). `timeout` raises `TimeoutExpired`; a missing program raises `FileNotFoundError` (check with `shutil.which`).
            - Some tools use non-zero for normal answers: `grep` exits 1 when nothing matches.
            - `shell=True` plus outside text is command injection. Keep the list form.
            - `cwd="web"` runs it in a folder. `env={**os.environ, "CI": "1"}` adds a variable; a bare dict wipes `PATH` and everything else.
            - `shutil`: `copy2`, `copytree`, `move`, `rmtree`, `disk_usage`, `make_archive`.
            - `zipfile.ZipFile` and `tarfile.open` read and write archives; extract tars with `filter="data"`.
            - `tempfile.TemporaryDirectory()` deletes itself when the `with` block ends.
            - Secrets live in environment variables; locally a `.env` file loaded by `python-dotenv`, listed in `.gitignore`.
            - **Trap:** forgetting `check=True`. A failed command returns quietly and the script carries on with bad results.
        """),
        deep=md("""
            ### The plain idea
            A lot of real Python is glue: run a program, look at what it said, move its files, pack the result, and read settings from the environment. Each step can fail, and the usual bug is not a crash but a script that **keeps going after something failed**. Everything below is about making failure loud.

            ### Running a program
            Every program ends with an **exit code**: `0` for success, anything else for a problem. `subprocess.run` waits for it and hands you a `CompletedProcess`.

            ```python
            import subprocess

            r = subprocess.run(
                ["git", "log", "-1", "--format=%an"],
                capture_output=True, text=True, check=True, timeout=10, cwd="repo",
            )
            print(r.returncode, r.stdout.strip())   # 0 Asha
            ```

            - **List, not string.** Each item is one argument, passed straight to the program with no shell, so a filename like `notes; rm -rf ~` stays a filename. With `shell=True` the string is handed to `/bin/sh` (or `cmd.exe`) and any outside text becomes code: **command injection**.
            - `capture_output=True` collects stdout and stderr instead of printing them; `text=True` decodes them to `str`.
            - `check=True` raises `CalledProcessError` on a non-zero code. The exception carries `.returncode`, `.cmd`, `.stdout` and `.stderr`, which is what you log.
            - `timeout=` kills the child and raises `TimeoutExpired`. Add `stdin=subprocess.DEVNULL` for tools that might sit waiting for a password prompt.
            - If the program isn't installed you get `FileNotFoundError` before anything runs. `shutil.which("ffmpeg")` returns its path or `None`, so you can give a clear message up front.

            Handling all three outcomes:

            ```python
            try:
                subprocess.run(["pg_dump", "-f", "backup.sql", "shop"],
                               check=True, capture_output=True, text=True, timeout=600)
            except FileNotFoundError:
                sys.exit("pg_dump is not installed")
            except subprocess.TimeoutExpired:
                sys.exit("backup took over 10 minutes, giving up")
            except subprocess.CalledProcessError as e:
                sys.exit(f"backup failed ({e.returncode}): {e.stderr.strip()}")
            ```

            Not every non-zero code is a failure. `grep` returns 1 for "no match" and 2 for a real error; `diff` returns 1 for "files differ". For those, skip `check=True` and branch on `r.returncode`. On Linux and macOS a negative code `-N` means the child was killed by signal N.

            `env=` **replaces** the child's whole environment. `env={"API_KEY": key}` drops `PATH`, `HOME` and proxy settings, so tools installed outside the default system folders vanish and others misbehave. Merge instead: `env={**os.environ, "API_KEY": key}`.

            ### Files and folders with shutil
            `copy2` copies content plus timestamps, `copytree(src, dst, dirs_exist_ok=True)` copies a folder, `move` works across drives, `rmtree` deletes a folder tree with no undo (3.12 added an `onexc` hook in place of the deprecated `onerror`). `disk_usage("/")` returns total, used and free bytes; check it before writing a 4 GB export. `make_archive("backup", "zip", "reports")` zips a folder in one call.

            ### Archives
            `zipfile` works on any file-like object, including memory:

            ```python
            import io, zipfile

            buf = io.BytesIO()
            with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
                zf.writestr("results/sem5.csv", "roll,marks\\n21,88\\n")
            with zipfile.ZipFile(buf) as zf:
                print(zf.namelist())            # ['results/sem5.csv']
            ```

            Archives from outside are untrusted. A tar member can be named `../../home/you/.bashrc` or be a link pointing anywhere. Python 3.12 added `tar.extractall(dest, filter="data")`, which refuses those; 3.14 makes `"data"` the default. `zipfile` strips absolute paths and `..` parts itself, but neither module protects you from a zip bomb, so cap sizes from `infolist()` before extracting.

            ### Temporary files
            `with tempfile.TemporaryDirectory() as tmp:` gives a fresh folder that is deleted afterwards, even after an exception. `NamedTemporaryFile` gives a file with a real path; `mkstemp` gives a path you clean up yourself, handy for write-then-rename saves.

            ### Settings and secrets
            Code is shared and committed; secrets are not. Read them from the environment: `os.environ["DB_URL"]` for required values (a `KeyError` at startup is a good, early failure), `os.getenv("LOG_LEVEL", "INFO")` for optional ones. For local development, put them in a `.env` file, add it to `.gitignore`, and load it with **python-dotenv**: `from dotenv import load_dotenv; load_dotenv()`. It does **not** override variables already set unless you pass `override=True`, so a real environment value wins. Production platforms inject the same variables, so the code never changes.

            Use it when: a script calls other tools, ships files around or needs credentials. Make every failure raise or exit non-zero.
        """),
        interview=[
            card("What does `check=True` do in `subprocess.run`, and what happens without it?",
                 "With `check=True` a non-zero exit code raises `CalledProcessError`, carrying the code and captured output. Without it the call returns normally and you must check `returncode` yourself; if you don't, the script carries on after a failure.",
                 twists=["A backup script runs `pg_dump` without `check=True`, the disk fills up halfway, and the next line uploads the file. What gets uploaded?"]),
            card("How do you stop a subprocess from hanging your script forever?",
                 "Pass `timeout=`: Python kills the child and raises `TimeoutExpired`. Also pass `stdin=subprocess.DEVNULL` so a tool that unexpectedly prompts for input fails instead of waiting.",
                 twists=["With `shell=True` and a timeout, the shell is killed. Can the programs it started keep running?"]),
            card("You run `subprocess.run(['deploy'], env={'API_KEY': key})` and the tool can't find programs it uses or behaves strangely. Why?",
                 "`env=` replaces the entire environment, so the child loses `PATH`, `HOME` and everything else. Merge with the current one: `env={**os.environ, 'API_KEY': key}`.",
                 trap=True),
            card("Is a non-zero exit code always an error?",
                 "No. It's whatever the program defines. `grep` exits 1 when nothing matches and 2 on a real error; `diff` exits 1 when the files differ. For such tools check `returncode` yourself instead of `check=True`.",
                 twists=["`subprocess.run(['grep', '-q', 'TODO', 'app.py'], check=True)` raises on a clean file. Why, and how do you fix it?"]),
            card("Why is extracting an uploaded tar file risky, and what does Python 3.12 add?",
                 "Members can have absolute paths, `..` parts or links that write outside the target folder. 3.12 added `extractall(path, filter='data')`, which rejects those, and 3.14 makes it the default. `zipfile` already strips `..` and absolute paths, but you still need size limits against zip bombs.",
                 twists=["On Python 3.12, which is riskier to extract blindly from a student upload: a `.zip` or a `.tar.gz`?"]),
            card("Where should a database password live, and how does `.env` fit in?",
                 "In an environment variable set by the deploy platform or a secrets manager, never in code or git. Locally a `.env` file in `.gitignore` is loaded with `python-dotenv`; by default it doesn't override variables that are already set.",
                 twists=["Your shell exports an old `DB_URL` and `.env` has the new one. After `load_dotenv()`, which does the app use?"], trap=True),
        ],
        checks=[
            scenario(
                "A nightly job calls a vendor's export tool with `subprocess.run([...], check=True)`. After the vendor changed its login, the job has been \"running\" for three days: the tool is sitting at a password prompt nobody sees. What's the right change?",
                ["Add `shell=True` so the shell answers the prompt",
                 "Wrap the call in `try/except Exception: pass` so the job moves on",
                 "Switch to `os.system`, which never waits for input",
                 "Add `timeout=` and `stdin=subprocess.DEVNULL`, catch `TimeoutExpired`, log it and exit non-zero so the scheduler alerts someone"], 3,
                "With no stdin the prompt fails fast, and the timeout bounds any other hang; a non-zero exit makes the failure visible. A shell can't answer the prompt, `os.system` waits just the same, and swallowing exceptions hides the problem.",
            ),
            fill(
                "You need to run a command written as one string, with a quoted filename containing spaces, but without a shell. Fill the blank so this prints `5 class 5 lecture.mp4`.",
                """
                import shlex
                cmd = 'ffmpeg -i "class 5 lecture.mp4" -vn audio.mp3'
                args = ____
                print(len(args), args[2])
                """,
                ["cmd.split()", "shlex.split(cmd)", "shlex.quote(cmd)", "[cmd]"], 1,
                "`shlex.split` follows shell quoting rules, so the quoted filename stays one argument. `str.split` breaks it into three pieces with stray quotes, `shlex.quote` returns one string, and `[cmd]` is a single item.",
                expect="5 class 5 lecture.mp4",
            ),
            order(
                "Arrange the lines to build a zip of exam results in memory and read it back. It should print `['report/marks.csv', 'report/readme.txt'] Semester 5`.",
                ["import io, zipfile",
                 "buf = io.BytesIO()",
                 "with zipfile.ZipFile(buf, \"w\", zipfile.ZIP_DEFLATED) as zf:",
                 "    zf.writestr(\"report/marks.csv\", \"roll,marks\\n21,88\\n\")",
                 "    zf.writestr(\"report/readme.txt\", \"Semester 5\")",
                 "with zipfile.ZipFile(buf) as zf:",
                 "    print(zf.namelist(), zf.read(\"report/readme.txt\").decode())"],
                "The writing `with` block must close before reading, because the zip's index is written on close. `namelist` keeps the order members were added, and `read` returns bytes, hence `.decode()`.",
                expect="['report/marks.csv', 'report/readme.txt'] Semester 5",
            ),
            review(
                "An AI wrote this nightly database backup. One night `pg_dump` fails on a bad password. What happens, and what's the bug?",
                """
                import subprocess

                def nightly_backup(db, out):
                    with open(out, "w") as f:
                        subprocess.run(["pg_dump", db], stdout=f)
                    upload(out)
                    delete_old_backups(keep=3)
                """,
                ["Line 5: `stdout=f` isn't allowed; use `capture_output=True` and write the text afterwards",
                 "Line 5: `pg_dump` needs `shell=True` to be found on PATH",
                 "Line 5: there's no `check=True`, so an empty dump is uploaded and the old good backups are deleted",
                 "Line 4: the file must be opened in append mode"], 2,
                "The failure only sets `returncode`, which nobody reads, so the script uploads an empty file and prunes the real backups. Add `check=True` (and a timeout) so the later lines never run after a failure. Passing an open file as `stdout` is fine.",
            ),
            predict(
                """
                import subprocess
                r = subprocess.CompletedProcess(["grep", "-q", "TODO", "app.py"], returncode=1)
                try:
                    r.check_returncode()
                    print("clean")
                except subprocess.CalledProcessError as e:
                    print("failed with", e.returncode)
                """,
                ["clean", "failed with 1", "failed with 0", "Error: CalledProcessError"], 1,
                "`check_returncode` (what `check=True` uses) raises for any non-zero code. But `grep` exits 1 to mean \"no match\", which here means the file is clean, so for tools like this read `returncode` yourself.",
            ),
            concept(
                "Which call runs `npm test` inside the `web` folder with `CI=1` added, keeping every other environment variable?",
                ["`subprocess.run([\"npm\", \"test\"], cwd=\"web\", env={\"CI\": \"1\"}, check=True)`",
                 "`subprocess.run([\"cd\", \"web\", \"npm\", \"test\"], env={**os.environ, \"CI\": \"1\"})`",
                 "`subprocess.run([\"npm\", \"test\"], cwd=\"web\", env={**os.environ, \"CI\": \"1\"}, check=True)`",
                 "`os.environ[\"CI\"] = \"1\"` then `subprocess.run(\"npm test\", check=True)`"], 2,
                "`cwd` sets the folder and merging `os.environ` keeps PATH and the rest. A bare `env` dict wipes everything else, `cd` isn't a program you can chain like that, and a plain string without `shell=True` is treated as one program name on Linux.",
            ),
            concept(
                "Your marking service receives students' `.tar.gz` submissions and runs on Python 3.12. Which extraction is safe?",
                ["`tar.extractall(dest, filter=\"data\")`",
                 "`tar.extractall(dest)`, since tarfile checks paths by default",
                 "`tar.extractall(\"/\")` so relative paths resolve correctly",
                 "Rename the file to `.zip` and extract it with `zipfile`"], 0,
                "The `data` filter rejects absolute paths, `..` escapes, links outside the folder and device files. Before 3.14 the default is unfiltered (3.12 and 3.13 only warn), and renaming doesn't change the format.",
            ),
        ],
        docs="https://docs.python.org/3/library/subprocess.html#subprocess.run",
        hook=hook(
            picture="Running another program from Python is like sending a courier with a sealed instruction slip. You hand over exact items, not a note anyone can add to. You set a deadline. And when the courier comes back, you read the receipt code before telling anyone the parcel arrived: 0 means delivered, anything else means look closer.",
            remember="Pass a list, set a timeout, and check the exit code before the next step runs.",
        ),
    ),
]

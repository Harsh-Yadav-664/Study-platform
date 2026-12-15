from lib import card, concept, md, predict, review, topic

STAGE = {
    "no": 13,
    "id": "coding-rounds",
    "title": "Coding rounds in Python",
    "goal": "Use Python's strengths in a timed interview and explain your solution as you go.",
}

TOPICS = [
    # ------------------------------------------------------------------ built-ins
    topic(
        "cr-builtins", "Built-ins and idioms that save time in a coding round", "interview", 3, 5, 22,
        covers=[
            "sorted() and .sort() with key= and reverse=",
            "min()/max() with key= and default=",
            "Counter, defaultdict and deque in one line each",
            "enumerate, zip and zip(strict=True)",
            "divmod, abs, sum with a start value",
            "float('inf') as a starting best value",
            "string helpers: join, split, isalnum, ord and chr",
            "slicing tricks: [::-1], [k:] + [:k]",
            "heapq.nsmallest/nlargest and bisect",
            "when an idiom hides an O(n) cost",
        ],
        brief=md("""
            - `sorted(xs, key=len, reverse=True)` returns a new list; `xs.sort()` sorts in place and returns `None`.
            - `max(words, key=len)` gives the longest; `max([], default=0)` avoids a `ValueError`.
            - `Counter(s).most_common(2)`, `defaultdict(list)` for grouping, `deque` for O(1) pops from the left.
            - `for i, x in enumerate(xs)` and `for a, b in zip(xs, ys)`; `zip(..., strict=True)` (3.10+) catches length mismatches.
            - `q, r = divmod(17, 5)` gives `3, 2`. `best = float("inf")` is a safe starting minimum.
            - `"".join(parts)` builds strings; `ord("a")` is 97 and `chr(98)` is `"b"`.
            - `s[::-1]` reverses; `xs[k:] + xs[:k]` rotates left by `k`.
            - `heapq.nlargest(3, xs)` and `bisect.bisect_left(sorted_xs, x)` save writing your own.
            - **Trap:** `x in some_list` and `list.pop(0)` are O(n). Inside a loop they quietly make the solution O(n²).
        """),
        deep=md("""
            Interviewers judge correctness first, then whether you know the language well enough not to rebuild it. Python's built-ins let you write the core of most array and string problems in a few lines, so your time goes into the logic.

            ### Sorting with a key
            `key=` takes a function that maps each item to what should be compared. Tuples compare left to right, so you can sort by several things at once:

            ```python
            people = [("asha", 31), ("ben", 25), ("chen", 31)]
            people.sort(key=lambda p: (-p[1], p[0]))
            print(people)  # [('asha', 31), ('chen', 31), ('ben', 25)]
            ```

            The minus sign flips numbers to descending while names stay ascending. Python's sort is **stable**: items with equal keys keep their original order, which you can rely on for multi-pass sorts.

            ### Counting and grouping
            ```python
            from collections import Counter, defaultdict
            print(Counter("banana").most_common(1))  # [('a', 3)]

            groups = defaultdict(list)
            for w in ["eat", "tea", "tan", "ate"]:
                groups["".join(sorted(w))].append(w)
            print(list(groups.values()))  # [['eat', 'tea', 'ate'], ['tan']]
            ```

            Two Counters compare equal when they hold the same counts, so `Counter(a) == Counter(b)` is an anagram check in one line.

            ### Safe starting values
            `float("inf")` and `-float("inf")` compare correctly with any int or float, so `best = float("inf")` then `best = min(best, x)` needs no special case for the first item. `min()` and `max()` on an empty sequence raise `ValueError`; pass `default=` when the input can be empty.

            ### Strings
            Strings are immutable, so `s += ch` in a loop copies the string each time. Collect pieces in a list and `"".join()` once. `ch.isalnum()`, `ch.isdigit()` and `ch.lower()` handle most cleaning; `ord(ch) - ord("a")` maps a lowercase letter to 0-25 for array-indexed counting.

            ### Hidden costs
            Readable code can still be slow:

            - `x in lst` scans the list. Convert to a `set` first when you test many times.
            - `lst.pop(0)` and `lst.insert(0, x)` shift every element. Use `collections.deque`.
            - `sorted()` inside a loop is O(n log n) each time.
            - Slicing copies: `xs[1:]` in a recursive call adds O(n) per level. Pass an index instead.

            Say these costs out loud when you use the idiom. It shows you know what the one-liner does.

            Use it when: any array, string or counting problem. Reach for the built-in first and write a manual loop only when you need control the built-in can't give.
        """),
        interview=[
            card("How would you sort a list of (name, score) pairs by score descending, then name ascending?",
                 "`pairs.sort(key=lambda p: (-p[1], p[0]))`. Tuples compare element by element, and negating the score reverses only that part. For non-numeric keys you can sort twice, relying on stability: first by name, then by score with `reverse=True`.",
                 twists=["The score is a string like \"B+\". You can't negate it. How do you still get one descending and one ascending key?"]),
            card("Why is `list.pop(0)` a bad choice for a queue?",
                 "It shifts every remaining element left, so each pop is O(n) and a BFS becomes O(n²). `collections.deque.popleft()` is O(1).",
                 twists=["Your BFS passes on small inputs but times out on 10^5 nodes. Nothing else looks wrong. What do you check first?"], trap=True),
            card("What's the fastest way in Python to check if two strings are anagrams?",
                 "`Counter(a) == Counter(b)` is O(n). `sorted(a) == sorted(b)` is O(n log n) but also fine for short strings. For lowercase letters only, a 26-slot count array is the same O(n) with less overhead."),
            card("What does `max([])` do, and how do you avoid it?",
                 "It raises `ValueError` because there is no largest item. Pass `default=` (for example `max(xs, default=0)`) or check for an empty list first.",
                 twists=["`max(scores.values())` works in every test but crashes in production. What input causes it?"]),
            card("Why build a string with `''.join(parts)` instead of `+=` in a loop?",
                 "Strings are immutable, so `+=` may copy the whole string each time, which is O(n²) in the worst case. Appending to a list and joining once is O(n). CPython sometimes optimises `+=` in place, but you shouldn't rely on it."),
        ],
        checks=[
            predict(
                'words = ["pear", "fig", "apple", "kiwi"]\n'
                'print(sorted(words, key=len)[:2], max(words, key=len))',
                ["['fig', 'pear'] apple", "['fig', 'kiwi'] apple", "['apple', 'pear'] fig", "['fig', 'pear'] pear"], 0,
                "Sorting is stable, so the two 4-letter words keep their order (pear before kiwi). `max` with `key=len` returns the first longest item."),
            predict(
                'from collections import Counter\n'
                'c = Counter("mississippi")\n'
                'print(c.most_common(2), c["z"])',
                ["[('i', 4), ('s', 4)] 0", "[('s', 4), ('i', 4)] 0", "[('i', 4), ('s', 4)] None", "Error: KeyError"], 0,
                "Ties keep first-seen order, and a missing key in a Counter gives 0 instead of raising."),
            review("An AI wrote this to find the first non-repeating character. It's correct but times out on long inputs. Why?",
                   'def first_unique(s):\n    for ch in s:\n        if s.count(ch) == 1:\n            return ch\n    return None',
                   ["Line 3: `s.count` scans the whole string each time, making it O(n²)",
                    "Line 2: iterating over a string is slow; use indexes",
                    "Line 5: should return an empty string",
                    "Nothing is wrong: `count` is O(1)"], 0,
                   "Count once with `Counter(s)`, then loop and return the first character whose count is 1. That's O(n)."),
        ],
        skill="dsa-hashing",
        docs="https://docs.python.org/3/library/functions.html",
    ),
    # ------------------------------------------------------------------ patterns
    topic(
        "cr-patterns", "Common problem patterns, written the Python way", "interview", 3, 7, 35,
        covers=[
            "hash map lookups (two sum, seen sets)",
            "two pointers on a sorted list or string",
            "sliding window with a running count",
            "stack for matching brackets and next-greater problems",
            "binary search with bisect or by hand",
            "BFS with deque, DFS with recursion or a stack",
            "heap for top-k and merge problems",
            "prefix sums",
            "picking a pattern from the problem's wording",
        ],
        brief=md("""
            - **Hash map**: "find a pair", "seen before", "count" → a `dict` or `set` makes each lookup O(1).
            - **Two pointers**: sorted input or a palindrome check → `i` from the left, `j` from the right.
            - **Sliding window**: "longest/shortest substring or subarray with..." → grow `right`, shrink `left` while invalid.
            - **Stack**: brackets, undo, "next greater element" → a list with `append` and `pop`.
            - **Binary search**: sorted data or "minimum value that works" → `bisect` or a `lo`/`hi` loop.
            - **BFS** with `deque` for shortest steps in an unweighted graph; **DFS** for "explore everything".
            - **Heap**: "top k", "k-th largest", merging sorted lists → `heapq`.
            - **Prefix sums**: many range-sum questions → precompute running totals.
            - **Trap:** jumping to code before naming the pattern. Say which one fits and why, then write it.
        """),
        deep=md("""
            Most coding-round questions are a handful of patterns in different clothes. Spotting the pattern is the hard part; Python makes the code short once you have.

            ### Hash map: trade memory for speed
            ```python
            def two_sum(nums, target):
                seen = {}
                for i, x in enumerate(nums):
                    if target - x in seen:
                        return seen[target - x], i
                    seen[x] = i
            print(two_sum([3, 8, 4, 5], 9))  # (2, 3)
            ```
            Check before storing, so an element never pairs with itself.

            ### Two pointers
            Works when moving one end tells you something, which usually means the input is sorted:
            ```python
            def is_palindrome(s):
                s = [c.lower() for c in s if c.isalnum()]
                i, j = 0, len(s) - 1
                while i < j:
                    if s[i] != s[j]:
                        return False
                    i, j = i + 1, j - 1
                return True
            ```

            ### Sliding window
            "Longest substring without repeating characters":
            ```python
            def longest_unique(s):
                last, left, best = {}, 0, 0
                for right, ch in enumerate(s):
                    if last.get(ch, -1) >= left:
                        left = last[ch] + 1
                    last[ch] = right
                    best = max(best, right - left + 1)
                return best
            print(longest_unique("abcabcbb"))  # 3
            ```
            Each index enters and leaves the window once, so it's O(n) even though it looks like two loops.

            ### Stack
            Use a list. `stack[-1]` peeks, `stack.pop()` removes. For brackets, push openers and pop on a closer, checking they match. A "monotonic stack" keeps items in increasing or decreasing order to answer "next greater" in O(n).

            ### Binary search
            `bisect.bisect_left(xs, x)` finds where `x` would go in a sorted list. For "smallest capacity that works" problems, binary search on the answer itself: `lo, hi = min_possible, max_possible`, then test the middle with a helper `fits(mid)`.

            ### Graphs
            ```python
            from collections import deque
            def steps(graph, start, goal):
                q, seen = deque([(start, 0)]), {start}
                while q:
                    node, d = q.popleft()
                    if node == goal:
                        return d
                    for nxt in graph[node]:
                        if nxt not in seen:
                            seen.add(nxt)
                            q.append((nxt, d + 1))
                return -1
            ```
            Mark nodes as seen when you enqueue them, not when you pop them, or the same node can be queued many times.

            Recursive DFS is short but Python's default recursion limit is about 1000. For deep inputs, use an explicit stack.

            ### Heaps and prefix sums
            `heapq` is a min-heap. For the k largest, keep a heap of size k and `heappushpop`; or call `heapq.nlargest(k, xs)`. Prefix sums: `pre[i+1] = pre[i] + xs[i]`, then any range sum is `pre[j] - pre[i]` in O(1).

            ### Reading the wording
            "Sorted" suggests two pointers or binary search. "Contiguous" suggests a window or prefix sums. "Shortest path, unweighted" means BFS. "Top k" means a heap. "All combinations" means backtracking.

            Use it when: you've read the problem and listed the constraints. Name the pattern, state its complexity, then code it.
        """),
        interview=[
            card("How do you solve two-sum in O(n)?",
                 "Walk the list once with a dict from value to index. For each `x`, check whether `target - x` is already in the dict; if so, return both indexes, otherwise store `x`. Checking before storing stops an element pairing with itself.",
                 twists=["The input is already sorted and you must use O(1) extra space. What changes?"]),
            card("Why is the sliding-window solution O(n) when it has a loop inside a loop?",
                 "The left pointer only moves forward and never past the right one, so across the whole run it moves at most n times. Total work is about 2n, which is O(n).",
                 twists=["Name a case where the window's left edge must jump instead of stepping one at a time."]),
            card("In BFS, why mark a node as visited when you enqueue it rather than when you dequeue it?",
                 "If you mark on dequeue, the same node can be added to the queue many times by different neighbours before it's processed. That wastes time and memory and can blow up on dense graphs.",
                 trap=True),
            card("When would you use a heap instead of sorting?",
                 "When you need only the k smallest or largest items, or you keep adding items and need the current minimum. A size-k heap is O(n log k) versus O(n log n) for a full sort, and it works on streams."),
            card("Your recursive DFS crashes with RecursionError on a long chain. What do you do?",
                 "Rewrite it with an explicit stack (a list) so depth no longer uses the call stack. Raising the limit with `sys.setrecursionlimit` is a stopgap and can crash the interpreter on very deep inputs."),
        ],
        checks=[
            predict(
                'from collections import deque\n'
                'q = deque([1, 2, 3])\n'
                'q.append(4)\n'
                'q.appendleft(0)\n'
                'print(q.popleft(), q.pop(), list(q))',
                ["0 4 [1, 2, 3]", "1 4 [0, 2, 3]", "0 3 [1, 2, 4]", "4 0 [1, 2, 3]"], 0,
                "`appendleft` puts 0 at the front; `popleft` takes it back, and `pop` takes from the right end."),
            concept("The problem says: \"Given a sorted array, find two numbers that add up to the target, using O(1) extra space.\" Which pattern fits best?",
                    ["Two pointers from both ends", "Hash map of seen values", "Sliding window", "Breadth-first search"], 0,
                    "Sorted input plus O(1) space is the two-pointer signal: move the left pointer up if the sum is too small, the right one down if it's too big."),
            review("An AI wrote this BFS. It gives the right answer but is slow on big graphs. What's wrong?",
                   'def reachable(graph, start):\n    queue = [start]\n    seen = set()\n    while queue:\n        node = queue.pop(0)\n        seen.add(node)\n        for nxt in graph[node]:\n            if nxt not in seen:\n                queue.append(nxt)\n    return seen',
                   ["Lines 5-6: `pop(0)` is O(n) and nodes are marked seen too late, so they're queued repeatedly",
                    "Line 3: `seen` should be a list",
                    "Line 7: should iterate over `sorted(graph[node])`",
                    "Nothing is wrong"], 0,
                   "Use `deque.popleft()` and add to `seen` when you enqueue. Otherwise a node with many neighbours gets queued many times."),
        ],
        skill="dsa-two-pointers",
        docs="https://docs.python.org/3/library/collections.html#collections.deque",
    ),
    # ------------------------------------------------------------------ output traps
    topic(
        "cr-output-traps", "Output-prediction questions and how to work them out", "interview", 3, 5, 25,
        covers=[
            "[[0] * 3] * 3 shares one inner list",
            "default arguments evaluated once",
            "closures in a loop capture the variable, not the value",
            "is vs == on small ints and strings",
            "chained comparisons like 1 < 2 < 3 and False == False in [False]",
            "return inside finally overrides",
            "mutating a list while iterating over it",
            "+= on a list inside a tuple",
            "a method to trace any snippet step by step",
        ],
        brief=md("""
            - `[[0] * 3] * 3` makes three references to **one** row; changing `grid[0][0]` changes every row. Use `[[0] * 3 for _ in range(3)]`.
            - A default like `def f(x, acc=[])` is built once and shared by every call.
            - `[lambda: i for i in range(3)]`: every lambda sees the final `i`, so all return 2.
            - `is` checks identity. `256 is 256` may be `True` by caching; never rely on it. Use `==`.
            - `a < b < c` means `a < b and b < c`. So `False == False in [False]` is `True`.
            - `return` in `finally` replaces any earlier return or exception.
            - Removing items from a list while looping over it skips elements.
            - `t = ([1],); t[0] += [2]` raises `TypeError` **and** still changes the list.
            - **Trap:** guessing from what the code "means". Trace it line by line, writing each name's current object.
        """),
        deep=md("""
            "What does this print?" questions test whether you know Python's actual rules, not what the code looks like it should do. Most of them reuse the same few rules. Learn the rules and a way to trace, and you rarely get caught.

            ### A tracing method
            1. Write down each name and **which object** it points to, not just its value. Two names can point to one list.
            2. Note when expressions are evaluated: defaults at `def` time, loop variables at call time, comprehensions in their own scope.
            3. Step through line by line and update your notes. Don't skip "obvious" lines.

            ### Shared objects
            ```python
            grid = [[0] * 3] * 3
            grid[0][0] = 1
            print(grid)  # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
            ```
            The outer `* 3` copies references, not rows. `[0] * 3` is safe because ints are immutable; replacing an int rebinds a slot instead of changing a shared object.

            ### Late binding
            ```python
            fs = [lambda: i for i in range(3)]
            print([f() for f in fs])  # [2, 2, 2]
            ```
            Each lambda looks up `i` when it runs, and by then the loop has finished. Fix it by binding now: `lambda i=i: i`.

            ### Chained comparisons
            `x == y in z` is `x == y and y in z`. So `False == False in [False]` becomes `True and True`, which is `True`. With brackets, `(False == False) in [False]` asks whether `True` is in `[False]`, which is `False`. The same rule makes `1 < 3 > 2` `True`: it means `1 < 3 and 3 > 2`.

            ### finally wins
            ```python
            def f():
                try:
                    return "try"
                finally:
                    return "finally"
            print(f())  # finally
            ```
            A `return` in `finally` also swallows exceptions, which is why linters warn about it (and 3.14 adds a `SyntaxWarning`).

            ### The tuple that both fails and changes
            ```python
            t = ([1],)
            try:
                t[0] += [2]
            except TypeError:
                pass
            print(t)  # ([1, 2],)
            ```
            `+=` on a list calls `list.__iadd__`, which extends the list in place, then tries to store the result back into `t[0]`. The store fails because tuples are immutable, but the list was already changed.

            ### Mutating while iterating
            ```python
            xs = [1, 2, 2, 3]
            for x in xs:
                if x == 2:
                    xs.remove(x)
            print(xs)  # [1, 2, 3]
            ```
            Removing shifts the next item into the current index, and the loop's position moves past it. Build a new list instead: `[x for x in xs if x != 2]`.

            Use it when: any snippet question. Say the rule you're applying out loud; interviewers care about the reasoning as much as the answer.
        """),
        interview=[
            card("What does `[[0] * 3] * 3` create, and what's the bug?",
                 "A list holding three references to the same inner list. Changing one cell changes that column in every row. Use a comprehension, `[[0] * 3 for _ in range(3)]`, so each row is a new list.",
                 twists=["Why is `[0] * 3` safe when `[[0] * 3] * 3` isn't?"], trap=True),
            card("What does `[f() for f in [lambda: i for i in range(3)]]` return and why?",
                 "`[2, 2, 2]`. The lambdas close over the variable `i`, not its value at creation time. When they run, `i` is 2. Binding a default, `lambda i=i: i`, captures each value.",
                 twists=["Would the same happen with a generator expression that calls each lambda immediately?"], trap=True),
            card("What happens when `finally` contains a `return`?",
                 "It overrides the `try` block's return value and discards any exception in flight. That's why it's considered a bug and linters flag it.",
                 twists=["The `try` block raises `ValueError` and `finally` returns 0. What does the caller see?"]),
            card("Why does `t = ([1],); t[0] += [2]` both raise and change `t`?",
                 "`+=` first calls `list.__iadd__`, which extends the list in place, then assigns the result to `t[0]`. The assignment raises `TypeError` because tuples don't support item assignment, but the in-place change already happened.",
                 trap=True),
            card("Is `a is b` a reliable way to compare two numbers?",
                 "No. `is` compares identity. CPython caches small ints from -5 to 256 and some strings, so `is` can appear to work in tests and then fail for larger values. Always use `==` for values; keep `is` for `None` and sentinels."),
        ],
        checks=[
            predict(
                'grid = [[0] * 2] * 2\n'
                'grid[1][0] = 5\n'
                'print(grid)',
                ["[[5, 0], [5, 0]]", "[[0, 0], [5, 0]]", "[[5, 5], [0, 0]]", "Error: TypeError"], 0,
                "Both rows are the same list object, so the change shows in each."),
            predict(
                'def f():\n'
                '    try:\n'
                '        return 1\n'
                '    finally:\n'
                '        print("cleanup")\n'
                'print(f())',
                ["cleanup\n1", "1\ncleanup", "1", "cleanup"], 0,
                "`finally` runs before the function actually returns, so its print comes first. It has no `return` of its own, so 1 is kept."),
            predict(
                'print(1 < 3 > 2, (1 < 3) > 2)',
                ["True False", "False False", "True True", "Error: TypeError"], 0,
                "The first is chained: `1 < 3 and 3 > 2`. The second compares `True > 2`, and `True` is 1."),
            review("An AI wrote this to drop empty strings from a list in place. Which input breaks it?",
                   'def drop_empty(items):\n    for s in items:\n        if s == "":\n            items.remove(s)\n    return items',
                   ["Two empty strings in a row: the second one is skipped",
                    "A list with no empty strings: it raises ValueError",
                    "An empty list: it raises IndexError",
                    "Nothing breaks it"], 0,
                   "Removing shifts the next item into the current slot, and the loop moves past it. Use `items[:] = [s for s in items if s]`."),
        ],
        docs="https://docs.python.org/3/reference/expressions.html#comparisons",
    ),
    # ------------------------------------------------------------------ bitwise
    topic(
        "cr-bitwise", "Bitwise operators and bit tricks", "interview", 2, 4, 18,
        covers=[
            "&, |, ^, ~, << and >>",
            "bin(), int(s, 2) and int.bit_count()",
            "x & 1 for odd/even, x & (x - 1) clears the lowest set bit",
            "XOR to find the single unpaired number",
            "bitmasks for subsets",
            "~x is -x - 1 because Python ints are unbounded",
            "negative numbers and masking with & 0xFFFFFFFF",
        ],
        brief=md("""
            - `&` and, `|` or, `^` xor, `~` not, `<<` shift left (×2), `>>` shift right (floor ÷2).
            - `bin(10)` is `'0b1010'`; `int("1010", 2)` is 10; `(10).bit_count()` (3.10+) counts set bits: 2.
            - `x & 1` is 1 for odd numbers. `x & (x - 1)` drops the lowest set bit; it's 0 for powers of two (x > 0).
            - `a ^ a` is 0 and `a ^ 0` is `a`, so XOR-ing every number finds the one without a pair.
            - A mask from `0` to `2**n - 1` lists every subset of n items: bit i set means item i is in.
            - Python ints never overflow, so `~5` is `-6` and negatives have "infinite" leading 1s.
            - **Trap:** porting a 32-bit trick from C or Java. Mask with `& 0xFFFFFFFF` when you need fixed width.
        """),
        deep=md("""
            Bit questions come up less in Python interviews than in C++ ones, but a few classics appear often, and they test whether you understand how Python's integers differ.

            ### The operators
            ```python
            a, b = 0b1100, 0b1010
            print(a & b, a | b, a ^ b)    # 8 14 6
            print(1 << 4, 100 >> 2)        # 16 25
            ```
            `<<` multiplies by a power of two; `>>` floor-divides by one, so `-7 >> 1` is `-4`, matching `-7 // 2`.

            ### Classic tricks
            ```python
            def is_power_of_two(x):
                return x > 0 and x & (x - 1) == 0

            def single(nums):
                out = 0
                for n in nums:
                    out ^= n
                return out
            print(single([4, 1, 2, 1, 2]))  # 4
            ```
            Subtracting 1 flips the lowest set bit and every zero below it, so `x & (x - 1)` removes exactly that bit. XOR is its own inverse, and order doesn't matter, so pairs cancel.

            ### Subsets with masks
            ```python
            items = ["a", "b", "c"]
            for mask in range(1 << len(items)):
                print([items[i] for i in range(len(items)) if mask >> i & 1])
            ```
            This prints all 8 subsets. Precedence matters: `>>` binds tighter than `&`, so `mask >> i & 1` is `(mask >> i) & 1`. In Python, `&` also binds tighter than `==`, so `x & (x - 1) == 0` means `(x & (x - 1)) == 0`. C has it the other way round, a common bug when porting.

            ### Python ints are not 32-bit
            In C, `~5` is a fixed bit pattern. In Python, ints are arbitrary precision and act as if negatives had infinitely many leading 1s (two's complement, extended forever). So:

            - `~x == -x - 1` always.
            - `bin(-5)` is `'-0b101'`, not a 32-bit pattern.
            - A loop like `while x: x >>= 1` never ends for negative `x`, because `-1 >> 1` is still `-1`.

            When a problem says "treat as a 32-bit unsigned integer", mask: `x & 0xFFFFFFFF`. To turn a masked value back into a signed one: `x - (1 << 32) if x >= 1 << 31 else x`.

            ### Counting bits
            `int.bit_count()` (3.10+) counts ones; `int.bit_length()` gives how many bits the number needs. Before 3.10, `bin(x).count("1")` did the job.

            Use it when: flags and permissions, subset enumeration for small n (up to about 20), and the classic "single number" or "power of two" questions. For readable flag sets in real code, prefer `enum.Flag`.
        """),
        interview=[
            card("How do you check if a positive integer is a power of two?",
                 "`x > 0 and x & (x - 1) == 0`. A power of two has exactly one set bit, and subtracting 1 clears it while setting the bits below, so the AND is zero.",
                 twists=["Why is the `x > 0` part needed?"]),
            card("Every number appears twice except one. Find it in O(n) time and O(1) space.",
                 "XOR all the numbers together. `a ^ a` is 0 and XOR is commutative, so every pair cancels and the unpaired number is left.",
                 twists=["Now every number appears three times except one. Why doesn't plain XOR work any more?"]),
            card("What is `~5` in Python and why?",
                 "-6. Python ints act like two's complement with unlimited width, so `~x` is always `-x - 1`. There's no fixed 32-bit pattern unless you mask.",
                 trap=True),
            card("A C solution loops `while (x) x >>= 1;` to count bits. Why can this hang in Python?",
                 "For a negative `x`, right shift keeps the sign, so `-1 >> 1` is still `-1` and the loop never ends. Mask to a fixed width first or handle negatives separately."),
        ],
        checks=[
            predict("print(6 & 3, 6 | 3, 6 ^ 3, ~6)", ["2 7 5 -7", "2 7 5 -6", "3 7 4 -7", "2 9 5 249"], 0,
                    "110 & 011 = 010, | = 111, ^ = 101, and `~6` is `-6 - 1`."),
            predict("print((255).bit_count(), (8).bit_length(), -9 >> 1)", ["8 4 -5", "8 3 -4", "8 4 -4", "7 4 -5"], 0,
                    "255 has eight ones; 8 is 0b1000 (4 bits); right shift floors, so -9 >> 1 is -5."),
            review("An AI ported this from Java to count set bits. Which input makes it misbehave?",
                   'def count_bits(x):\n    n = 0\n    while x != 0:\n        n += x & 1\n        x >>= 1\n    return n',
                   ["Any negative number: the loop never ends",
                    "Zero: it returns 1",
                    "Powers of two: it's off by one",
                    "Nothing is wrong"], 0,
                   "Python ints keep their sign on shift, so a negative never reaches 0. Use `x.bit_count()` or mask with `& 0xFFFFFFFF` first."),
        ],
        docs="https://docs.python.org/3/reference/expressions.html#binary-bitwise-operations",
    ),
    # ------------------------------------------------------------------ python vs others
    topic(
        "cr-vs-other-languages", "Python compared with Java, C++ and JavaScript", "interview", 2, 4, 18,
        covers=[
            "dynamic but strong typing",
            "names refer to objects: 'pass by object reference'",
            "ints never overflow; / always gives a float",
            "no ++, no switch (but match), indentation is syntax",
            "interpreted to bytecode, with a GIL in CPython",
            "duck typing instead of interfaces",
            "when Python is the wrong choice",
        ],
        brief=md("""
            - Python is **dynamically** typed (types live on objects, not names) and **strongly** typed (`"3" + 4` raises, unlike JavaScript).
            - Arguments are passed by **object reference**: a function can mutate a list you pass, but rebinding the parameter doesn't affect the caller.
            - `int` has no size limit; `/` always returns a float; `//` floors toward negative infinity (Java and C truncate toward zero).
            - No `++` or `--`; use `+= 1`. `match` (3.10+) is pattern matching, not a C-style `switch`.
            - CPython compiles to bytecode and interprets it. The GIL limits CPU threads (a free-threaded build exists from 3.13).
            - Duck typing: if it has the method, it works. `Protocol` adds static checks.
            - **Trap:** saying Python is "pass by value" or "pass by reference". Neither describes it.
        """),
        deep=md("""
            Interviewers ask this to see whether you understand Python's model, not to start a language war. Anchor every answer in a concrete difference.

            ### Typing
            Python is dynamically typed: a name can point to an int now and a string later. It is also strongly typed: it won't silently convert between unrelated types.

            ```python
            x = 5
            x = "five"          # fine: names have no type
            print("3" + str(4))  # 34; "3" + 4 would raise TypeError
            ```
            JavaScript is dynamic and weak (`"3" + 4` is `"34"`). Java and C++ are static: the compiler checks types before the program runs. Type hints plus mypy give Python some of that checking without changing how it runs.

            ### Passing arguments
            Every value is an object, and names are references to objects. Calling a function binds parameter names to the same objects the caller passed:

            ```python
            def grow(xs):
                xs.append(4)    # mutates the caller's list
                xs = [0]        # rebinds the local name only
            nums = [1, 2, 3]
            grow(nums)
            print(nums)  # [1, 2, 3, 4]
            ```
            So "pass by object reference" (or "call by sharing") is the accurate phrase. It behaves like Java's object references, and unlike C++ references, where assigning to the parameter changes the caller's variable.

            ### Numbers
            Python ints grow as needed, so `2 ** 100` is exact and nothing overflows. That removes a class of bugs (like the mid-point overflow in binary search) but makes big-number work slower. Integer division differs too: `-7 // 2` is `-4` in Python, while `-7 / 2` in Java (ints) is `-3`.

            ### Syntax habits that don't carry over
            - Indentation defines blocks; there are no braces.
            - No `i++`. No `for (int i = 0; ...)`; use `for i in range(n)`.
            - No ternary `?:`; use `a if cond else b`.
            - `match` matches structure (types, sequences, mappings), not just constants.
            - `and`, `or`, `not` are words, and they return one of the operands rather than a bool.

            ### Execution and speed
            CPython compiles source to bytecode and runs it in a loop, so pure-Python number crunching is far slower than C++ or Java's JIT-compiled code. Teams get speed by pushing heavy work into C-backed libraries (NumPy, pandas), using PyPy, or rewriting hot spots in Rust or C. The GIL means one thread runs Python bytecode at a time, so threads help with I/O but not CPU work; multiprocessing or the free-threaded 3.13+ build lift that.

            ### When to choose something else
            Mobile apps, browser code, hard real-time or very low-latency systems, and places where a single static binary matters. Python wins on scripts, data and ML, back-end services and anything where developer time costs more than CPU time.

            Use it when: asked "why Python?" or "what surprised you coming from Java?". Give two or three concrete differences with a one-line example each.
        """),
        interview=[
            card("Is Python pass by value or pass by reference?",
                 "Neither. It passes object references: the parameter is a new name for the same object. Mutating that object is visible to the caller; rebinding the name is not.",
                 twists=["A function does `lst += [1]` on a parameter. Does the caller see it? What about `lst = lst + [1]`?"], trap=True),
            card("Python is dynamically typed. Is it weakly typed?",
                 "No, it's strongly typed. Types are checked at runtime and Python refuses implicit conversions between unrelated types, so `\"3\" + 4` raises `TypeError` instead of guessing."),
            card("What's `-7 // 2` in Python, and how does it differ from Java?",
                 "-4. Python's floor division rounds toward negative infinity; Java's integer division truncates toward zero and gives -3. `%` follows the same rule, so `-7 % 2` is 1 in Python and -1 in Java.",
                 twists=["You port a Java hash function that uses `%` on negative numbers. What changes?"]),
            card("Why is pure Python slower than Java for a tight numeric loop?",
                 "CPython interprets bytecode and every value is a heap object with dynamic dispatch, while Java's JIT compiles hot loops to machine code with primitive types. NumPy, PyPy or a compiled extension close the gap."),
        ],
        checks=[
            predict(
                'def f(xs):\n'
                '    xs += [3]\n'
                '    xs = [0]\n'
                'nums = [1, 2]\n'
                'f(nums)\n'
                'print(nums)',
                ["[1, 2, 3]", "[1, 2]", "[0]", "[0, 3]"], 0,
                "`+=` on a list mutates the shared object. The later rebinding only changes the local name."),
            predict("print(-7 // 2, -7 % 2, 2 ** 64)", ["-4 1 18446744073709551616", "-3 -1 18446744073709551616", "-4 -1 0", "-3 1 Error"], 0,
                    "Floor division goes down, the remainder takes the divisor's sign, and ints don't overflow."),
            concept("Which statement about Python is FALSE?",
                    ["Its ints can overflow at 2**63", "Names don't have types; objects do", "`\"3\" + 4` raises TypeError", "Indentation is part of the syntax"], 0,
                    "Python ints are arbitrary precision; they grow instead of overflowing."),
        ],
        docs="https://docs.python.org/3/faq/programming.html#how-do-i-write-a-function-with-output-parameters-call-by-reference",
    ),
    # ------------------------------------------------------------------ talking through
    topic(
        "cr-solution-walkthrough", "Solving out loud: from question to tested code", "interview", 3, 4, 16,
        covers=[
            "clarify inputs, outputs and constraints first",
            "work one example by hand",
            "state a brute force and its complexity",
            "improve, then say the new complexity",
            "write clean code with good names",
            "test with normal, edge and tricky cases",
            "what to say when you're stuck",
            "using AI-generated code in take-home tasks honestly",
        ],
        brief=md("""
            - **Clarify**: input size, empty input, duplicates, negatives, sorted or not, what to return if there's no answer.
            - **Example**: work one small case by hand before coding.
            - **Brute force**: say it and its Big-O, even if you won't write it. It proves you can solve it.
            - **Improve**: name the pattern (hash map, window, heap...) and the new time and space cost.
            - **Code**: clear names, small helpers, no clever one-liners you can't explain.
            - **Test**: run your example, then edge cases (empty, one item, all same) by tracing the code.
            - **Stuck?** Say what you're trying and why it fails. Interviewers often hint when they can see your thinking.
            - **Trap:** coding in silence for ten minutes. The interviewer grades the process, not just the final answer.
        """),
        deep=md("""
            A correct solution delivered in silence often scores lower than a near-correct one explained well. Interviewers are judging how you'd work on their team: do you ask about requirements, weigh trade-offs and check your work?

            ### 1. Clarify (2-3 minutes)
            Repeat the problem in your own words, then ask:
            - How big can the input be? (10^3 allows O(n²); 10^5 usually needs O(n log n) or better.)
            - Can it be empty? Can values be negative, repeated or `None`?
            - What should I return if there's no answer: `-1`, `None`, or raise?
            - Is the input sorted? May I modify it?

            Write the answers as a comment so you don't forget them.

            ### 2. Example and brute force
            Take a small input and solve it by hand. This often reveals the pattern. Then say the brute force: "Check every pair, O(n²) time, O(1) space." You don't have to code it, but naming it gives you a fallback.

            ### 3. Improve
            Ask what the brute force repeats. "I'm searching for `target - x` again and again; a set makes that O(1)." Then state the new costs: "O(n) time, O(n) space." If there's a trade-off (memory for speed), say which you'd choose and why.

            ### 4. Code
            ```python
            def longest_streak(nums: list[int]) -> int:
                values = set(nums)
                best = 0
                for n in values:
                    if n - 1 not in values:          # n starts a run
                        length = 1
                        while n + length in values:
                            length += 1
                        best = max(best, length)
                return best
            ```
            Narrate as you write: "I only start counting at the beginning of a run, so each number is visited at most twice." Use names like `values` and `length` instead of `s` and `c`. Type hints are a nice touch and cost seconds.

            ### 5. Test
            Trace your example through the code, then try:
            - empty input → 0
            - one element → 1
            - duplicates, like `[1, 2, 2, 3]` → 3
            - negatives or the largest allowed values

            Finding your own bug is a plus, not a minus. Say "Let me check the empty case" and fix it calmly.

            ### When you're stuck
            Say what you know: "Sorting would make this easy but costs n log n; can I do better?" Ask whether a hint is OK. Silence is the only truly bad move.

            ### Take-home tasks and AI tools
            Many companies now allow AI assistants in take-homes or ask how you used them. Be open about it, and make sure you can explain every line: expect follow-up questions on why the code works, its edge cases and how you'd change it. Reviewing AI output critically (like the "An AI wrote this" checks on this site) is exactly the skill they're looking for.

            Use it when: every live coding round. Practise out loud alone; it feels odd at first and becomes natural fast.
        """),
        interview=[
            card("What questions should you ask before coding?",
                 "Input size and limits, edge cases (empty, duplicates, negatives), whether input is sorted or can be modified, and what to return when there's no valid answer. The answers decide which approach is acceptable.",
                 twists=["The interviewer says \"assume whatever you like\". What do you do?"]),
            card("Why mention a brute-force solution you won't write?",
                 "It shows you can solve the problem at all, gives a baseline complexity to beat, and is a fallback if time runs out. It also makes the optimisation easier to explain: you're removing a specific repeated cost."),
            card("You realise mid-way that your approach is wrong. What now?",
                 "Say so plainly, explain what breaks it (ideally with an input), and propose the fix or a new approach. Catching your own mistake is a positive signal; hiding it isn't.",
                 twists=["You have five minutes left and the optimal solution half-written. Finish it, or switch to the brute force?"]),
            card("How would you test a function in an interview with no test runner?",
                 "Trace your worked example through the code line by line, then try edge cases: empty input, one element, all equal, the largest values. Say expected outputs before tracing so you can't fool yourself."),
        ],
        checks=[
            concept("The input can have up to 100,000 items. Which time complexity should you aim for?",
                    ["O(n log n) or better", "O(n²) is fine", "O(2^n)", "It doesn't matter in Python"], 0,
                    "10^5 squared is 10^10 operations, far too slow. O(n) or O(n log n) runs in well under a second."),
            concept("You've written a solution and the interviewer says nothing. What's the best next step?",
                    ["Trace your example and edge cases through it out loud", "Ask if you passed", "Start optimising the code style", "Wait for them to speak"], 0,
                    "Testing your own code is part of the round. It often finds a bug before they have to point it out."),
            review("An AI wrote this solution in a take-home. Before submitting, which check would catch its bug?",
                   'def average_rating(ratings):\n    return sum(ratings) / len(ratings)',
                   ["Calling it with an empty list: it raises ZeroDivisionError",
                    "Calling it with floats: `sum` only works on ints",
                    "Calling it with one item: it returns 0",
                    "Nothing is wrong"], 0,
                   "Edge-case testing catches this immediately. Decide with the interviewer what an empty input should return."),
        ],
        docs="https://docs.python.org/3/library/doctest.html",
    ),
]

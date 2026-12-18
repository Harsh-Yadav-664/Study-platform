from lib import concept, fill, hook, order, predict, scenario

EXTRAS = {
    "cr-builtins": {
        "hook": hook(
            picture="A coding round is a timed cooking contest in a fully stocked kitchen. Nobody grinds flour by hand when there's a mixer on the counter. But a good cook also knows which tools are slow: checking `x in some_list` is opening every jar on the shelf to find the salt.",
            remember="Reach for the built-in first, and know its cost: `in` on a list and `pop(0)` are O(n).",
        ),
        "checks": [
            scenario(
                "Your attendance script pairs roll numbers with names using `for roll, name in zip(rolls, names)`. The report for one section silently has 58 students instead of 60, and no error is raised. What's going on, and what would have caught it?",
                ["`zip` stops at the shorter list, so two rolls had no name; `zip(rolls, names, strict=True)` raises instead",
                 "`zip` drops duplicate roll numbers; convert `rolls` to a set first",
                 "`for` skips the last two items of any list; loop with `range(len(rolls) + 2)`",
                 "The names list is sorted differently; call `sorted` on both lists first"], 0,
                "`zip` ends quietly at the shorter input, so missing data looks like fewer students. `strict=True` (3.10+) turns the mismatch into a `ValueError`. Sorting wouldn't change the count, and `zip` never removes duplicates.",
            ),
            fill(
                "Find the student with the highest marks. Fill the blank so this prints `Ira`.",
                """
                marks = {"Kabir": 81, "Ira": 94, "Devansh": 77}
                top = max(marks, key=____)
                print(top)
                """,
                ["marks.get", "len", "marks.values", "lambda k: -marks[k]"], 0,
                "`max` over a dict loops over its keys, and `key=marks.get` compares each key by its marks. `len` picks the longest name, the negated lambda picks the lowest marks, and `marks.values` takes no argument, so it raises.",
                expect="Ira",
            ),
            predict(
                'xs = [1, 2, 3, 4, 5]\n'
                'k = 7 % len(xs)\n'
                'print(xs[k:] + xs[:k], divmod(-7, 3))',
                ["[3, 4, 5, 1, 2] (-3, 2)", "[3, 4, 5, 1, 2] (-2, -1)", "[1, 2, 3, 4, 5] (-3, 2)", "Error: IndexError"], 0,
                "Rotating by 7 on 5 items is the same as rotating by 2, which is why `k % len(xs)` comes first. `divmod` floors, so `-7` splits into `-3 * 3 + 2`, not `-2 * 3 - 1` as in C or Java.",
            ),
        ],
    },
    "cr-patterns": {
        "hook": hook(
            picture="A good doctor doesn't invent a new treatment for every patient. Fever plus rash points to a short list of known causes. Coding questions work the same way: 'sorted' plus 'pair' points to two pointers, 'contiguous' to a window, 'fewest steps' to BFS, 'top k' to a heap.",
            remember="Read the wording for the symptom, name the pattern and its cost, then code.",
        ),
        "checks": [
            scenario(
                "A shop's analytics page stores daily sales for three years. Managers fire thousands of questions like \"total sales from day 120 to day 410\" every hour, and each one currently loops over the range. What change helps most?",
                ["Build a prefix-sum list once; each question becomes `pre[j + 1] - pre[i]` in O(1)",
                 "Sort the sales list so the loop can stop early",
                 "Keep the sales in a heap so the biggest days come first",
                 "Use a sliding window that moves one day per question"], 0,
                "Many range-sum queries over data that doesn't change is the prefix-sum signal: O(n) once, then O(1) per query. Sorting would destroy the day order, and a window helps when the range slides step by step, not when questions jump around.",
            ),
            order(
                "Arrange the lines to find the busiest 2-hour stretch of food orders (a fixed-size sliding window). It should print `14`.",
                ["def best_window(xs, k):",
                 "    window = sum(xs[:k])",
                 "    best = window",
                 "    for i in range(k, len(xs)):",
                 "        window += xs[i] - xs[i - k]",
                 "        best = max(best, window)",
                 "    return best",
                 "print(best_window([3, 1, 4, 1, 5, 9], 2))"],
                "Slide by adding the new hour and dropping the oldest, then compare. If `best = max(...)` came before the update, the last window (5 + 9) would never be checked and you'd get 6.",
                expect="14",
            ),
            predict(
                'def next_greater(xs):\n'
                '    out = [-1] * len(xs)\n'
                '    stack = []\n'
                '    for i, x in enumerate(xs):\n'
                '        while stack and xs[stack[-1]] < x:\n'
                '            out[stack.pop()] = x\n'
                '        stack.append(i)\n'
                '    return out\n'
                'print(next_greater([2, 7, 3, 5, 4, 6, 1]))',
                ["[7, -1, 5, 6, 6, -1, -1]", "[7, -1, 5, 6, 6, 7, -1]", "[7, 7, 5, 6, 6, -1, -1]", "[7, -1, 7, 7, 6, -1, -1]"], 0,
                "The stack holds indexes still waiting for something bigger. A new value pops every smaller waiting item and becomes their answer; 7 and the last 1 never find one, so they stay -1. Each index is pushed and popped once: O(n).",
            ),
        ],
    },
    "cr-output-traps": {
        "hook": hook(
            picture="An output question is a magic trick. You watch the line that looks important while the trick happens somewhere else: two names holding one list, or an expression that ran earlier than you thought. Keep a notebook while you trace: each name, the box it points to, and when each value was worked out.",
            remember="Track objects, not values, and note when each expression is evaluated.",
        ),
        "checks": [
            scenario(
                "A quiz app builds one button per question with `for i, q in enumerate(questions): buttons.append(Button(on_click=lambda: show(i)))`. Every button opens the last question. What's the cause and the fix?",
                ["The lambdas look up `i` when clicked, after the loop ended; bind it now with `lambda i=i: show(i)`",
                 "`enumerate` restarts on each click; use `range(len(questions))` instead",
                 "Buttons can't store functions; store the question text instead",
                 "The loop runs too fast for the UI; add a short delay between buttons"], 0,
                "Closures capture the variable, not its value at creation. A default argument is evaluated when the lambda is made, so each button keeps its own `i`. Switching to `range` changes nothing: the late lookup is still the problem.",
            ),
            fill(
                "Each call should get a fresh tag list. Fill the default so this prints `['billing']`.",
                """
                def add_tag(tag, tags=____):
                    if tags is None:
                        tags = []
                    tags.append(tag)
                    return tags
                add_tag("urgent")
                print(add_tag("billing"))
                """,
                ["None", "[]", "()", "list"], 0,
                "A default is built once, when `def` runs. With `[]` every call shares one list, so you'd see `['urgent', 'billing']`. `None` as a marker lets the body make a new list per call. A tuple has no `append`.",
                expect="['billing']",
            ),
            predict(
                'count = 10\n'
                'def bump():\n'
                '    print(count)\n'
                '    count = 5\n'
                'bump()',
                ["10", "5", "Error: UnboundLocalError", "Error: NameError"], 2,
                "Because `count` is assigned somewhere inside `bump`, Python treats it as local for the whole function, so the `print` reads a local that has no value yet. The error is `UnboundLocalError` (a subclass of `NameError`). Add `global count` if you really mean the outer one.",
            ),
        ],
    },
    "cr-bitwise": {
        "hook": hook(
            picture="An int is a panel of light switches. `|` turns chosen switches on, `& ~` turns them off, `^` flips them, and `&` checks which are on. Shifting slides the whole row: one step left doubles the number. In Python the panel has no last switch, so negatives behave as if the 1s go on forever.",
            remember="| sets, & ~ clears, ^ toggles, & tests. Python ints have no fixed width.",
        ),
        "checks": [
            scenario(
                "A college portal stores permissions as bits: `READ = 1`, `WRITE = 2`, `ADMIN = 4`. To revoke write access, the code runs `perms ^= WRITE`. Support reports that some students suddenly *gained* write access. Why?",
                ["XOR toggles the bit, so anyone without WRITE gets it; clear it with `perms &= ~WRITE`",
                 "`^` means power in Python, so `perms` grew too large",
                 "Bit flags only work up to 3 permissions; use a list of strings",
                 "`WRITE` should be 3 so that it doesn't overlap READ"], 0,
                "XOR flips: on becomes off, off becomes on. Clearing means AND with every bit except WRITE, which is `~WRITE`. In Python `**` is power, not `^`.",
            ),
            order(
                "Arrange the lines to count how many combinations of items cost exactly the target, trying every subset with a bitmask. It should print `2`.",
                ["def count_subsets(prices, target):",
                 "    count = 0",
                 "    for mask in range(1 << len(prices)):",
                 "        total = sum(p for i, p in enumerate(prices) if mask >> i & 1)",
                 "        if total == target:",
                 "            count += 1",
                 "    return count",
                 "print(count_subsets([3, 5, 2], 5))"],
                "Masks 0 to 7 stand for the 8 subsets; bit i decides whether item i is in. Two subsets cost 5: `{5}` and `{3, 2}`. `>>` binds tighter than `&`, so `mask >> i & 1` needs no brackets.",
                expect="2",
            ),
            predict(
                'a, b = 6, 9\n'
                'a ^= b\n'
                'b ^= a\n'
                'a ^= b\n'
                'print(a, b, -1 & 0xFF)',
                ["9 6 255", "6 9 255", "9 6 -1", "15 6 255"], 0,
                "Three XORs swap two ints without a temp (in Python, `a, b = b, a` is clearer). Masking `-1` with eight 1-bits keeps the low byte of its endless 1s: 255.",
            ),
        ],
    },
    "cr-vs-other-languages": {
        "hook": hook(
            picture="Coming to Python from Java or C++ is like driving in a country that uses the other side of the road. Steering, braking and signals are the same. A few habits will cause accidents until you relearn them: `++`, integer division, `?:`, and what happens when you pass a list to a function.",
            remember="Names point to objects, types live on objects, ints never overflow, and // floors.",
        ),
        "checks": [
            scenario(
                "A teammate ported a Java binary search line by line. It now crashes with `TypeError: list indices must be integers or slices, not float` on the line `if arr[mid] == target`. What did the port miss?",
                ["`mid = (lo + hi) / 2` gives a float in Python; use `//`",
                 "Python lists can't be indexed inside a `while` loop",
                 "`target` must be converted with `int()` first",
                 "Java's overflow-safe `lo + (hi - lo) / 2` is required in Python"], 0,
                "In Java, int / int is integer division. In Python `/` always returns a float, even `8 / 2`, so the index is `4.0`. Python ints don't overflow, so `(lo + hi) // 2` is safe as written.",
            ),
            fill(
                "A Java developer writes their first Python loop. Fill the blank so the counter goes from 5 to 8.",
                """
                count = 5
                for _ in range(3):
                    count ____ 1
                print(count)
                """,
                ["+=", "=+", "++"], 0,
                "Python has no `++` operator. `count =+ 1` parses as `count = +1` and sets it to 1, and `count ++ 1` is the expression `count + (+1)` with nothing stored, so it stays 5. Only `+=` updates it.",
                expect="8",
            ),
            predict(
                'print(0 or "none", [] and 5, 3 and 4)',
                ["none [] 4", "True False True", "none False 4", "Error: TypeError"], 0,
                "Unlike Java's `||` and `&&`, Python's `or` and `and` return one of their operands, not a bool. `or` gives the first truthy one, `and` the first falsy one (or the last operand if none is falsy).",
            ),
        ],
    },
    "cr-solution-walkthrough": {
        "hook": hook(
            picture="A trustworthy cab driver confirms the address, says the route, and mentions traffic before setting off. Even after a wrong turn you stay calm, because you know what they're doing. A driver who sets off in silence makes every turn feel wrong. Interviewers are the passenger.",
            remember="Clarify, example, brute force, improve, code, test: say each step out loud.",
        ),
        "checks": [
            scenario(
                "In an online assessment, your solution passes all sample tests but fails the hidden ones with \"Time Limit Exceeded\". The constraints say n ≤ 2 × 10^5, and your code has a loop inside a loop over the input. What's the right move?",
                ["Find an O(n log n) or O(n) approach; n² here is about 4 × 10^10 steps",
                 "Rename variables to shorter names so Python runs faster",
                 "Raise the recursion limit with `sys.setrecursionlimit`",
                 "Add `try/except` around the loops so the judge stops timing out"], 0,
                "Constraints tell you the allowed complexity before you code. Micro-tweaks can't save a quadratic loop at this size: you need a better algorithm (sorting, a hash map, a window). Faster input reading helps only once the algorithm fits.",
            ),
            order(
                "You clarified with the interviewer: duplicates count once, and fewer than two distinct values returns `None`. Arrange the solution so the test line prints `4 None None`.",
                ["def second_largest(nums):",
                 "    distinct = sorted(set(nums))",
                 "    if len(distinct) < 2:",
                 "        return None",
                 "    return distinct[-2]",
                 "print(second_largest([4, 9, 9, 2]), second_largest([7, 7]), second_largest([]))"],
                "The guard must run before `distinct[-2]`, or `[7, 7]` and `[]` raise `IndexError`. Writing the clarified edge cases straight into the test line is exactly what interviewers want to see.",
                expect="4 None None",
            ),
            concept(
                "The constraints say n ≤ 20. What does that hint about the intended solution?",
                ["Trying every subset or order (O(2^n) or similar) is acceptable",
                 "You must find an O(n) solution",
                 "The input is too small to need any algorithm",
                 "Recursion is not allowed"], 0,
                "2^20 is about a million, which runs in well under a second, so tiny limits usually invite bitmasks or backtracking. Limits around 10^5 are the ones that demand O(n log n).",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.
from lib import fill, predict, scenario  # noqa: E402

_MORE = {
    "cr-builtins": [
        predict(
            """
            print(min([], default=0), min(["bb", "a", "ccc"], key=len))
            """,
            ["0 a", "Error: ValueError", "0 bb", "None a"], 0,
            """
            `min` of an empty list raises `ValueError`, unless you give `default=`, which is returned instead. With `key=len` it compares lengths but returns the original item, here the shortest string.
            """,
        ),
        predict(
            """
            data = [("Asha", 82), ("Ravi", 91), ("Meena", 82), ("Kabir", 91)]
            print([n for n, _ in sorted(data, key=lambda s: (-s[1], s[0]))])
            """,
            ["['Kabir', 'Ravi', 'Asha', 'Meena']", "['Ravi', 'Kabir', 'Asha', 'Meena']", "['Asha', 'Meena', 'Kabir', 'Ravi']", "['Meena', 'Asha', 'Ravi', 'Kabir']"], 0,
            """
            A tuple key sorts by the first item, then breaks ties with the next. Negating the marks gives highest first, and the name sorts A to Z within equal marks. This one-liner replaces a custom compare function in most leaderboard questions.
            """,
        ),
        scenario(
            "In a coding round, your solution normalises scores with `[s / max(scores) for s in scores]`. It's correct but times out at n = 100,000. What's the hidden cost?",
            ["`max(scores)` runs inside the comprehension, so it scans the whole list once per item, O(n²). Compute `top = max(scores)` once before the loop",
             "Division is slow in Python",
             "List comprehensions are slower than loops",
             "`max` sorts the list each time, O(n log n) per call"], 0,
            """
            Built-ins like `max`, `sum`, `in` and `.count` look like one step but walk the whole list. Inside a loop that multiplies the cost. Hoisting it out makes the whole thing O(n). `max` doesn't sort; it just scans.
            """,
        ),
        scenario(
            "A flight search keeps `cheapest = 0`, then loops `if price < cheapest: cheapest = price`. Every search says the cheapest fare is ₹0. What's the clean fix?",
            ["Start with `cheapest = float(\"inf\")` so any real price is smaller, or just use `min(prices, default=None)`",
             "Start with `cheapest = -1`",
             "Use `<=` instead of `<`",
             "Start with `cheapest = prices[1]`"], 0,
            """
            No price is below 0, so the starting value never gets replaced. Infinity is the natural 'nothing found yet' for a minimum (and `-inf` for a maximum). `min(..., default=...)` handles the empty case too, where `prices[0]` would crash.
            """,
        ),
        fill(
            "A Caesar cipher shifts each letter by 3, wrapping z back to a. Fill the blank so this prints `abc`.",
            """
            def shift(ch, k):
                return ____((ord(ch) - ord("a") + k) % 26 + ord("a"))

            print("".join(shift(c, 3) for c in "xyz"))
            """,
            ["chr", "str", "ord"], 0,
            """
            `ord` turns a character into its number and `chr` turns a number back into a character. The `% 26` wraps past z. `str` would give the digits of the number, like `'97'`, and `ord` needs a character, not a number.
            """,
            expect="abc",
        ),
    ],
    "cr-data-structures": [
        predict(
            """
            def insert(root, v):
                if root is None:
                    return {"v": v, "l": None, "r": None}
                side = "l" if v < root["v"] else "r"
                root[side] = insert(root[side], v)
                return root

            def inorder(n):
                return inorder(n["l"]) + [n["v"]] + inorder(n["r"]) if n else []

            root = None
            for v in [50, 30, 70, 20, 40]:
                root = insert(root, v)
            print(inorder(root), root["l"]["r"]["v"])
            """,
            ["[20, 30, 40, 50, 70] 40", "[50, 30, 70, 20, 40] 40", "[20, 30, 40, 50, 70] 70", "[50, 30, 20, 40, 70] 20"], 0,
            """
            In a binary search tree, smaller values go left and larger go right. An in-order walk (left, node, right) therefore visits values in sorted order. 40 is less than 50 but more than 30, so it sits at 50's left child's right.
            """,
        ),
        scenario(
            "A food-delivery app needs two things: orders must be dispatched first-come-first-served, and the cart needs an 'Undo last change' button. Which structures fit?",
            ["A `deque` as a queue for orders (`append` and `popleft`), and a list as a stack for undo (`append` and `pop`)",
             "A list with `pop(0)` for orders and a set for undo",
             "A heap for both",
             "A dict for orders and a deque used as a queue for undo"], 0,
            """
            First in, first out is a queue, and a deque makes both ends O(1). Undo is last in, first out, which is exactly a stack, and a list's `append`/`pop` at the end are O(1). `pop(0)` on a list is O(n), and a set has no order to undo.
            """,
        ),
        scenario(
            "You model a social app with 1 million users, each with about 100 friends, and must answer 'who are this user's friends?' quickly. A teammate proposes a 1M by 1M adjacency matrix. What's better?",
            ["An adjacency list: a dict mapping each user to a list or set of friends, using memory in proportion to the actual friendships",
             "The matrix, because lookups are O(1)",
             "One long list of all (user, friend) pairs, searched each time",
             "A heap of users sorted by friend count"], 0,
            """
            A matrix needs a trillion cells, almost all empty. An adjacency list stores only the ~100 million real links, and listing a user's friends is one dict lookup. Using a set of friends also makes 'are A and B friends?' O(1).
            """,
        ),
        fill(
            "An editor keeps a history of actions. Fill the blank so 'undo' removes the most recent action and this prints `bold ['type a', 'type b']`.",
            """
            history = []
            for action in ["type a", "type b", "bold"]:
                history.append(action)
            undone = history.____
            print(undone, history)
            """,
            ["pop()", "pop(0)", "popleft()", "copy()"], 0,
            """
            A list used as a stack adds and removes at the end, both O(1). `pop()` takes the last item, the newest action. `pop(0)` would undo the oldest action instead, and `popleft` only exists on `deque`.
            """,
            expect="bold ['type a', 'type b']",
        ),
    ],
    "cr-sorting-searching": [
        predict(
            """
            people = [("Ravi", "B"), ("Anu", "A"), ("Joy", "B"), ("Sam", "A")]
            people.sort(key=lambda p: p[0])
            people.sort(key=lambda p: p[1])
            print([p[0] for p in people])
            """,
            ["['Anu', 'Sam', 'Joy', 'Ravi']", "['Anu', 'Joy', 'Ravi', 'Sam']", "['Sam', 'Anu', 'Ravi', 'Joy']", "['Anu', 'Sam', 'Ravi', 'Joy']"], 0,
            """
            Python's sort is stable: equal keys keep their current order. Sorting by name first, then by section, gives sections in order with names alphabetical inside each. Sort by the least important key first.
            """,
        ),
        scenario(
            "Your hand-written quicksort always picks the first element as the pivot. It's fast on random test data, but on an already-sorted list of 100,000 items it crawls and then hits `RecursionError`. Why?",
            ["On sorted input the first element is the smallest, so each split leaves n-1 items on one side: O(n²) time and n levels of recursion. Pick a random pivot (or median of three)",
             "Quicksort can't sort lists that are already sorted",
             "The list is too big for Python",
             "Sorted lists need merge sort's merge step first"], 0,
            """
            Quicksort is fast only when pivots split the data roughly in half. A bad pivot on sorted or reversed data makes every split lopsided. A random pivot makes that worst case extremely unlikely. This is a favourite interview follow-up.
            """,
        ),
        scenario(
            "A cricket leaderboard of 50,000 players is re-sorted with `sorted()` after every match, though only about 20 scores change each time. A teammate wants to write a custom 'smart' sort. What should you say?",
            ["Python's sort (Timsort, and Powersort from 3.11) finds runs that are already in order, so nearly sorted data sorts close to O(n). Measure before replacing it",
             "`sorted()` is always O(n log n), so a custom sort will be much faster",
             "Use bubble sort, which is best on nearly sorted data",
             "Shuffle the list first so the sort runs at average speed"], 0,
            """
            Python's built-in sort detects ordered stretches and merges them, which is why it's so fast on real data that's mostly in order. A hand-written sort in Python would almost certainly be slower than the C one.
            """,
        ),
        fill(
            "This is the merge step of merge sort. Fill the blank so the leftover items are kept and this prints `[1, 2, 3, 4, 9, 10, 12]`.",
            """
            def merge(a, b):
                out, i, j = [], 0, 0
                while i < len(a) and j < len(b):
                    if a[i] <= b[j]:
                        out.append(a[i])
                        i += 1
                    else:
                        out.append(b[j])
                        j += 1
                return out + a[i:] + ____

            print(merge([1, 4, 9], [2, 3, 10, 12]))
            """,
            ["b[j:]", "b", "b[:j]", "[]"], 0,
            """
            The loop stops when one list runs out, so whatever is left in the other is already sorted and bigger than everything taken. Only one of `a[i:]` and `b[j:]` can be non-empty. Using `<=` takes from the left list on ties, which keeps the sort stable.
            """,
            expect="[1, 2, 3, 4, 9, 10, 12]",
        ),
    ],
    "cr-recursion-dp": [
        predict(
            """
            def perms(xs):
                out = []
                def go(path, rest):
                    if not rest:
                        out.append("".join(path))
                        return
                    for i, x in enumerate(rest):
                        go(path + [x], rest[:i] + rest[i + 1:])
                go([], xs)
                return out

            print(perms("abc"))
            """,
            ["['abc', 'acb', 'bac', 'bca', 'cab', 'cba']", "['abc', 'bca', 'cab']", "['abc', 'acb', 'bac']", "['a', 'ab', 'abc']"], 0,
            """
            Backtracking: choose one remaining letter, explore with the rest, then try the next choice. Each level picks from what's left, so you get all 3! = 6 orders. `path + [x]` makes a new list, so there's nothing to undo afterwards.
            """,
        ),
        scenario(
            "Interview question: 'A delivery rider moves 1, 2 or 3 blocks at a time. In how many ways can they reach block n?' n can be up to 10,000. What's the right plan?",
            ["It's a DP like climbing stairs: ways(n) = ways(n-1) + ways(n-2) + ways(n-3). Build it bottom-up keeping just the last three values, O(n) time, O(1) space",
             "Generate every possible path and count them",
             "Plain recursion with no memo, since the formula is simple",
             "It can't be solved for n above 1,000 because of the recursion limit"], 0,
            """
            'Count the ways' plus 'each step depends on smaller steps' signals DP. Plain recursion repeats work exponentially, and listing paths is even worse. Bottom-up avoids the recursion limit, and keeping three numbers is all the memory you need.
            """,
        ),
        scenario(
            "A Sudoku solver fills every empty cell with every digit and only checks the grid once it's full. It never finishes on hard puzzles. What's the key fix?",
            ["Check each digit as you place it and backtrack the moment it breaks a row, column or box rule, so dead branches are cut early (pruning)",
             "Use `functools.cache` on the solver",
             "Try digits in random order",
             "Switch the grid from lists to tuples"], 0,
            """
            Checking only at the end explores billions of grids that were already broken at the first wrong digit. Pruning stops a branch at the first conflict, which is the whole point of backtracking (the same idea makes N-queens fast).
            """,
        ),
        fill(
            "Count the ways to climb `n` stairs taking 1, 2 or 3 steps, keeping only the last three values. Fill the blank so `ways(5)` prints `13`.",
            """
            def ways(n):
                a, b, c = 1, 1, 2          # ways(0), ways(1), ways(2)
                for _ in range(n - 2):
                    a, b, c = ____
                return c

            print(ways(5))
            """,
            ["b, c, a + b + c", "a + b + c, b, c", "b, c, b + c", "c, b, a + b + c"], 0,
            """
            Each step slides the window forward: the old `b` and `c` move down, and the new value is the sum of the last three. `b, c, b + c` is the two-step (Fibonacci) rule, and the others put values in the wrong slots.
            """,
            expect="13",
        ),
    ],
    "cr-patterns": [
        scenario(
            "The question says: 'Find the length of the longest substring of a username with no repeated characters.' Which pattern should come to mind first?",
            ["Sliding window: move a right pointer forward, remember each character's last index in a dict, and jump the left pointer past a repeat",
             "Sort the string and scan it",
             "Binary search on the answer length",
             "Prefix sums of character codes"], 0,
            """
            'Longest/shortest contiguous substring with a condition' is the classic sliding-window signal. The window grows on the right and shrinks on the left, so each character is handled a couple of times: O(n). Sorting destroys the order the question depends on.
            """,
        ),
        scenario(
            "You need the 10 most-used hashtags from 50 million posts. What's a good approach in Python?",
            ["Count with `Counter`, then `most_common(10)`, which uses a heap to pick the top k without sorting every hashtag",
             "Sort all 50 million posts first",
             "Use a list and `.count()` for each hashtag",
             "Binary search the hashtags"], 0,
            """
            Counting is one pass with a hash map, and choosing the top k from the counts uses a heap (`heapq.nlargest`), about O(m log k). `.count()` per hashtag rescans everything each time.
            """,
        ),
        predict(
            """
            from itertools import accumulate
            sales = [5, 3, 8, 6]
            pre = [0, *accumulate(sales)]
            print(pre, pre[3] - pre[1])
            """,
            ["[0, 5, 8, 16, 22] 11", "[5, 8, 16, 22] 11", "[0, 5, 8, 16, 22] 8", "[0, 5, 3, 8, 6] 11"], 0,
            """
            `pre[i]` is the total of the first `i` items, with a 0 at the front. The sum of items `i` to `j - 1` is then `pre[j] - pre[i]`: here days 1 and 2, 3 + 8 = 11, in O(1) per question.
            """,
        ),
        predict(
            """
            def pair(xs, t):
                i, j = 0, len(xs) - 1
                while i < j:
                    s = xs[i] + xs[j]
                    if s == t:
                        return xs[i], xs[j]
                    if s < t:
                        i += 1
                    else:
                        j -= 1
                return None

            print(pair([1, 3, 4, 6, 9], 10), pair([1, 2], 7))
            """,
            ["(1, 9) None", "(4, 6) None", "(1, 9) (1, 2)", "Error: IndexError"], 0,
            """
            Two pointers on a sorted list: if the sum is too small, move the left one up; too big, move the right one down. The very first pair, 1 + 9, already hits 10. It's O(n) time and O(1) extra space.
            """,
        ),
        fill(
            "Fill the last line so leftover opening brackets also count as unbalanced. It should print `True False`.",
            """
            def balanced(s):
                pairs = {")": "(", "]": "[", "}": "{"}
                stack = []
                for ch in s:
                    if ch in "([{":
                        stack.append(ch)
                    elif not stack or stack.pop() != pairs[ch]:
                        return False
                return ____

            print(balanced("{[()]}"), balanced("(("))
            """,
            ["not stack", "True", "len(stack) > 0"], 0,
            """
            Every closer must match the latest opener, which the stack tracks. But `((` never meets a closer, so the loop finishes without complaint. Only an empty stack at the end means every opener was closed. Returning `True` there is the classic bug.
            """,
            expect="True False",
        ),
    ],
    "cr-output-traps": [
        predict(
            """
            print({1: "a", True: "b", 1.0: "c"})
            """,
            ["{1: 'c'}", "{1: 'a', True: 'b', 1.0: 'c'}", "{True: 'c'}", "{1: 'a'}"], 0,
            """
            `1`, `True` and `1.0` are equal and have the same hash, so they're the same dict key. The first key written is kept, and each later one only replaces the value. So one key, `1`, with the last value, `'c'`.
            """,
        ),
        predict(
            """
            x = [1, 2, 3]
            print(x[10:], x[-10:])
            """,
            ["[] [1, 2, 3]", "Error: IndexError", "[] []", "[3] [1]"], 0,
            """
            Indexing outside a list raises `IndexError`, but slicing never does: out-of-range bounds are clipped to the list's ends. So `x[10:]` is empty and `x[-10:]` is the whole list.
            """,
        ),
        scenario(
            "A cleanup job does `for sid in sessions:` and `del sessions[sid]` when a session has expired. It crashes with `RuntimeError: dictionary changed size during iteration`. What's the fix?",
            ["Loop over a snapshot of the keys, `for sid in list(sessions):`, or build a new dict of the sessions to keep",
             "Wrap the `del` in `try/except RuntimeError`",
             "Use `sessions.pop(sid)` instead of `del`",
             "Loop with `reversed(sessions)`"], 0,
            """
            Dicts and sets refuse to change size while being looped over. `list(sessions)` copies the keys first, so deleting from the dict is safe. `pop` is the same change as `del`, and catching the error would stop the cleanup halfway.
            """,
        ),
        scenario(
            "An app does `user_cfg = DEFAULTS` and then `user_cfg[\"theme\"] = \"dark\"` for one user. Suddenly every new user starts in dark mode. What went wrong?",
            ["Assignment doesn't copy: both names point to the same dict, so the change hit `DEFAULTS`. Make a copy (`dict(DEFAULTS)`, or `copy.deepcopy` if it holds lists or dicts)",
             "Dicts are cached between users by Python",
             "The key `\"theme\"` is special in dicts",
             "`DEFAULTS` should be written in lowercase"], 0,
            """
            `=` only gives the same object another name. Any change through one name shows through the other. A shallow copy is enough for flat settings; nested lists or dicts inside need a deep copy.
            """,
        ),
        fill(
            "Each new user profile starts from a template that holds a tags list. Fill the blank so adding a tag to one profile leaves the template alone, and this prints `[]`.",
            """
            import copy
            template = {"name": "", "tags": []}
            profile = ____(template)
            profile["tags"].append("vip")
            print(template["tags"])
            """,
            ["copy.deepcopy", "copy.copy", "dict"], 0,
            """
            A shallow copy (`copy.copy` or `dict(...)`) makes a new outer dict but shares the same inner list, so appending to it shows in the template. `deepcopy` copies the inner list too.
            """,
            expect="[]",
        ),
    ],
    "cr-bitwise": [
        predict(
            """
            nums = [1, 6, 8, 12, 16]
            print([n for n in nums if n & (n - 1) == 0])
            """,
            ["[1, 8, 16]", "[]", "[6, 12]", "[1, 6, 8, 12, 16]"], 0,
            """
            `n & (n - 1)` clears the lowest set bit, so it's 0 only when exactly one bit is set: a power of two. In Python, `&` binds tighter than `==`, so no extra brackets are needed (unlike C and Java, where this is a famous bug).
            """,
        ),
        predict(
            """
            from functools import reduce
            from operator import xor
            print(reduce(xor, [4, 1, 2, 1, 2]))
            """,
            ["4", "0", "2", "10"], 0,
            """
            `x ^ x` is 0 and `x ^ 0` is `x`, and order doesn't matter. So every pair cancels out and only the number without a partner is left. That's the O(n) time, O(1) space answer to 'find the single number'.
            """,
        ),
        scenario(
            "A combo-deal finder tries every subset of a restaurant's menu using a bitmask loop `for mask in range(1 << n)`. It's instant for 15 items but the chain's full menu has 60 items. What should you tell the team?",
            ["2**60 subsets is far too many. Bitmask brute force only fits small n (about 20 or less); for 60 items use DP over prices or another smarter method",
             "Bitmasks are slow in Python; use strings of 0s and 1s",
             "Use `range(1 << 60)` with threads to split the work",
             "Python ints can't hold 60 bits"], 0,
            """
            A bitmask loop visits every subset, which doubles with each item. About 1 million subsets (n = 20) is fine; 2**60 is over a quintillion. Python ints have no size limit, so storing the mask isn't the problem; the count is.
            """,
        ),
        scenario(
            "A sensor sends a 32-bit signed reading. Python reads the raw bits `0xFFFFFFFE` as `4294967294`, but the real value is -2. How do you convert it?",
            ["If the sign bit is set, subtract 2**32: `x - (1 << 32) if x & (1 << 31) else x`",
             "Use `~x`",
             "Use `-x`",
             "Use `x & 0xFFFFFFFF`"], 0,
            """
            Python ints are unbounded, so there's no built-in 32-bit wrap. In two's complement a set top bit means 'negative', and the value is the raw number minus 2**32. `& 0xFFFFFFFF` goes the other way, from a Python int to raw 32 bits.
            """,
        ),
        fill(
            "Permissions arrive as a bit string. Fill the base so this prints the number and how many permissions are on: `6 2`.",
            """
            mask = int("0110", ____)
            print(mask, mask.bit_count())
            """,
            ["2", "10", "16"], 0,
            """
            `int(text, 2)` reads the text as binary: 0110 is 4 + 2 = 6. `bit_count()` (3.10+) counts the 1 bits, here 2. Base 10 reads it as the number 110, and base 16 as hex.
            """,
            expect="6 2",
        ),
    ],
    "cr-vs-other-languages": [
        scenario(
            "A developer coming from Java writes `++count` inside a loop. There's no error, but `count` never goes up. What's happening?",
            ["Python has no `++`. `++count` is just two unary plus signs, which return the same value and change nothing. Write `count += 1`",
             "`++count` only works on floats",
             "Python runs `++count` lazily at the end of the loop",
             "The loop variable shadows `count`"], 0,
            """
            `count++` is a `SyntaxError`, but `++count` is legal and does nothing, which makes it a sneaky bug. Python has `+=` and no increment operator, partly to avoid exactly these surprises.
            """,
        ),
        scenario(
            "A C++ developer writes `def top3(scores): scores.sort(reverse=True); return scores[:3]`. After calling it, the main exam report is suddenly in a different order. Why?",
            ["Python passes references to the same object. `sort()` changes the caller's list in place. Use `sorted(scores, reverse=True)[:3]` to leave it alone",
             "Python copies the list but sort writes back to the original by design",
             "`return` sends the sorted list back into `scores`",
             "Lists are passed by value but `reverse=True` is global"], 0,
            """
            Names refer to objects, and a function gets the same object the caller has. Changing it (`sort`, `append`) is visible outside; rebinding the name inside (`scores = ...`) is not. `sorted` returns a new list.
            """,
        ),
        scenario(
            "Your team is choosing languages for three parts: a stock-exchange matching engine that must answer in microseconds, an ML model training pipeline, and an internal admin script. Where is Python the weak choice?",
            ["The microsecond matching engine: there C++, Rust or Java fit better. Python is a strong fit for the ML pipeline and the admin script",
             "The ML pipeline, since Python is slow at maths",
             "The admin script, since Python is too heavy for small tools",
             "None; Python fits all three equally"], 0,
            """
            Python's per-operation overhead and the GIL make tight, latency-critical loops a poor fit. ML is fast in Python because the heavy maths runs in C, CUDA and Fortran libraries. Quick scripts are where Python shines.
            """,
        ),
        predict(
            """
            print("3" * 3)
            print("3" + 3)
            """,
            ["333\nError: TypeError", "9\n6", "333\n33", "Error: TypeError"], 0,
            """
            Python is dynamically typed but strongly typed: a string times an int repeats the string, but adding a string and an int is a `TypeError`. JavaScript would quietly give `"33"`. Convert on purpose with `int()` or `str()`.
            """,
        ),
        fill(
            "In Java, `7 / 2` with ints gives 3. Fill the Python operator that does the same, so this prints `3 int`.",
            """
            total, n = 7, 2
            mid = total ____ n
            print(mid, type(mid).__name__)
            """,
            ["//", "/", "%"], 0,
            """
            In Python 3, `/` always gives a float (3.5), even for two ints. `//` is floor division and keeps an int. Careful with negatives: Python's `//` rounds down (-7 // 2 is -4), while Java truncates toward zero (-3).
            """,
            expect="3 int",
        ),
    ],
    "cr-theory-rapid-fire": [
        scenario(
            "To add a tracking header to its own API calls, a teammate monkey-patches `requests.Session.request` at import time. A week later, a payment SDK in the same app starts sending that header to the bank's API. What's the lesson?",
            ["Monkey patching changes the shared class for every user of it in the process. Prefer your own `Session` subclass or pass headers explicitly; keep patching for tests",
             "Monkey patching only affects the module that does it",
             "The payment SDK copied the header from the network",
             "Headers are global in HTTP, so this always happens"], 0,
            """
            Replacing an attribute on a class or module at runtime is visible everywhere that class is used. That's why it's handy in tests (and undone afterwards) and risky in production. A subclass or a wrapper keeps the change local.
            """,
        ),
        scenario(
            "A ride app wants to cache trip prices keyed by pickup coordinates. `cache[[28.61, 77.20]] = 240` crashes with `TypeError: unhashable type: 'list'`. Which type should hold the coordinates, and why?",
            ["A tuple `(28.61, 77.20)`: it's immutable and hashable, so it can be a dict key. Lists can change, so they can't be keys",
             "A set, since sets are hashable",
             "A string like \"[28.61, 77.20]\", which is the only option",
             "A dict with `lat` and `lng` keys"], 0,
            """
            Dict keys must stay the same once stored, so only hashable values work. Tuples (of hashable items) qualify; lists, sets and dicts don't. Rounding the floats first helps match nearby points.
            """,
        ),
        fill(
            "Fill the blank so the extras go into `*extras` and the options into `**opts`. It should print `dosa +2 ['size', 'spicy']`.",
            """
            def order(item, *extras, **opts):
                return f"{item} +{len(extras)} {sorted(opts)}"

            print(order("dosa", "chutney", "sambar", ____))
            """,
            ['spicy=True, size="L"', '{"spicy": True, "size": "L"}', '["spicy", "size"]'], 0,
            """
            Extra positional arguments are collected into the tuple `extras`, and extra keyword arguments into the dict `opts`. Passing a dict or list without `**` or `*` just makes it one more positional argument.
            """,
            expect="dosa +2 ['size', 'spicy']",
        ),
    ],
    "cr-solution-walkthrough": [
        scenario(
            "Interview question: 'Find duplicate phone numbers in a contact list.' Before writing code, which questions are most worth asking?",
            ["How are numbers formatted (+91, spaces, dashes)? Return each duplicate once or every copy? Does order matter? How big can the list be?",
             "Which Python version and which editor should I use?",
             "Can I skip the edge cases?",
             "None; start coding right away to save time"], 0,
            """
            Clarifying inputs and outputs prevents solving the wrong problem. Here '98765 43210' and '+91-9876543210' may be the same person, which changes the whole approach. Size tells you whether O(n²) is acceptable.
            """,
        ),
        scenario(
            "Halfway through a live interview you're stuck: your idea doesn't handle a case and you can't see the fix. What's the best move?",
            ["Say what you're thinking, walk a small example by hand, and fall back to a working brute force you can improve later",
             "Go quiet until you figure it out",
             "Start over in another language",
             "Tell the interviewer the question is unfair"], 0,
            """
            Interviewers grade your reasoning, not just the final answer. Talking through a tiny example often shows the missing case, and a correct brute force beats an unfinished clever solution. Silence gives them nothing to score.
            """,
        ),
        scenario(
            "For a take-home task you used an AI assistant for parts of the code. The company's instructions don't forbid it. What's the honest, professional approach?",
            ["Make sure you understand and can explain every line, test it yourself, and say plainly which parts the AI helped with if asked (or if the instructions ask you to declare it)",
             "Submit it as is; nobody will know",
             "Rewrite the variable names so it looks handwritten",
             "Avoid tests so the AI's style isn't obvious"], 0,
            """
            The follow-up interview usually asks you to change or explain the code, so you need to own it fully. Being open about tools builds trust, and disguising work you can't explain tends to fall apart in that follow-up.
            """,
        ),
        predict(
            """
            def best_streak(xs):
                best = cur = 0
                for x in xs:
                    cur = max(x, cur + x)
                    best = max(best, cur)
                return best

            print(best_streak([2, -1, 3]), best_streak([-5, -2, -8]))
            """,
            ["4 0", "4 -2", "5 -2", "4 -5"], 0,
            """
            This max-subarray code looks right and passes the normal case. But starting `best` at 0 means an all-negative list returns 0, a sum of nothing, instead of the best real value, -2. Always test the tricky case, not just the sample.
            """,
        ),
        fill(
            "Fix the edge case: fill the starting value so an all-negative list returns its best element. It should print `4 -2`.",
            """
            def best_streak(xs):
                best = cur = ____
                for x in xs:
                    cur = max(x, cur + x)
                    best = max(best, cur)
                return best

            print(best_streak([2, -1, 3]), best_streak([-5, -2, -8]))
            """,
            ['float("-inf")', "0", "xs[0]", 'float("inf")'], 0,
            """
            Starting at minus infinity means the first real number always takes over, so negatives are handled. Starting at `xs[0]` counts the first item twice here, since the loop sees it again. Then test the empty list and decide what it should return.
            """,
            expect="4 -2",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

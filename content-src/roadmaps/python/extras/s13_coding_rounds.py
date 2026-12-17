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

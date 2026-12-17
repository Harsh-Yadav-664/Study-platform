from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "it-iterators": {
        "hook": hook(
            picture="A playlist is an iterable: anyone can press play and start from song one. Pressing play gives you a listening session that remembers which song comes next; that session is the iterator. It only moves forward, and once the last song ends it's over. To hear the list again, you start a new session from the playlist.",
            remember="Iterables hand out fresh iterators. An iterator is used up after one pass.",
        ),
        "checks": [
            scenario(
                "A data-cleaning script does `rows = map(clean, raw_rows)`, then logs `print(len(list(rows)), \"rows cleaned\")`, then calls `save(rows)`. The log says `5000 rows cleaned`, but the saved file is empty. What happened?",
                ["`save` can't accept a `map` object and silently ignored it",
                 "`clean` returned `None` for every row",
                 "`map` is a one-shot iterator; `list(rows)` in the log line used it up, so `save` got nothing. Make `rows` a list once, or count while saving",
                 "`len` can't count a `map`, so the 5000 is a guess"], 2,
                "The logging line drained the iterator. A list can be walked many times; `map`, `filter`, `zip` and generators can't. `len` worked only because `list()` built a real list first.",
            ),
            order(
                "Arrange the lines to run a hospital token counter by hand with `iter` and `next`, the way a `for` loop works inside. It should serve three tokens and then print `counter closed`.",
                ['queue = iter(["T101", "T102", "T103"])',
                 "while True:",
                 "    token = next(queue, None)",
                 "    if token is None:",
                 "        break",
                 '    print("serving", token)',
                 'print("counter closed")'],
                "`next(it, None)` returns the default instead of raising `StopIteration` when the iterator runs out. The check must come before printing, or the last round would print `serving None`.",
                expect="serving T101\nserving T102\nserving T103\ncounter closed",
            ),
            predict(
                """
                nums = [2, 4, 5, 6]
                for n in nums:
                    if n % 2 == 0:
                        nums.remove(n)
                print(nums)
                """,
                ["[5]", "[4, 5]", "Error: RuntimeError", "[4, 5, 6]"], 1,
                "The loop walks by position. Removing 2 shifts 4 into slot 0, which was already visited, so 4 is skipped. Then 5 is kept and 6 is removed. Lists don't raise here (dicts and sets would); loop over a copy or build a new list.",
            ),
        ],
    },
    "it-generators": {
        "hook": hook(
            picture="A list comprehension is a caterer who cooks all 500 rotis before the first guest sits down. A generator is the tawa at a dhaba: one roti is made only when a plate is held out, and between rotis the dough just waits, ready. Nobody asks, nothing gets cooked.",
            remember="yield hands out one value and pauses. Nothing runs until someone asks for the next one.",
        ),
        "checks": [
            scenario(
                "You need the first 5 lines containing `OutOfMemory` from a 12 GB server log. An AI tool wrote `hits = [l for l in f if \"OutOfMemory\" in l][:5]`, and your 8 GB laptop freezes. What's the right rewrite?",
                ["`hits = list(itertools.islice((l for l in f if \"OutOfMemory\" in l), 5))`: lazy, and it stops reading after the fifth hit",
                 "`hits = [l for l in f.readlines() if \"OutOfMemory\" in l][:5]`",
                 "Add `del f` after the comprehension to free memory",
                 "Use `f.read().split(\"\\n\")` first so the search is faster"], 0,
                "The list comprehension keeps every match and reads the whole file before slicing. A generator plus `islice` holds one line at a time and stops early. `readlines()` and `read()` load all 12 GB at once, which is worse.",
            ),
            fill(
                "Fill the blank so the function streams the squares of even numbers. It should print `[4, 16] 20`.",
                """
                def evens_squared(nums):
                    for n in nums:
                        if n % 2 == 0:
                            ____ n * n

                print(list(evens_squared([1, 2, 3, 4])), sum(evens_squared(range(5))))
                """,
                ["return", "yield from", "yield"], 2,
                "`yield` hands out each square and carries on with the loop. `return` stops at the first even number and returns an int, which `list()` can't iterate; `yield from` needs an iterable, not an int.",
                expect="[4, 16] 20",
            ),
            predict(
                """
                xs = [1, 2]
                ys = [10]
                g = (x + y for x in xs for y in ys)
                xs = [100]
                ys = [20]
                print(list(g))
                """,
                ["[11, 12]", "[120]", "[21, 22]", "[110]"], 2,
                "Only the first `for` iterable is evaluated when the generator expression is created, so `xs` stays `[1, 2]`. The inner `ys` is looked up when values are produced, by which time it is `[20]`.",
            ),
        ],
    },
    "it-generators-advanced": {
        "hook": hook(
            picture="A plain generator is a vending machine: you press, it drops the next item. A `send` generator is a walkie-talkie call. It speaks (yields), then waits for your reply, and your reply becomes the value of `yield`. You can't reply before it has said anything, so the first move is always `next()`.",
            remember="value = yield makes a two-way channel. Prime with next() before you send().",
        ),
        "checks": [
            scenario(
                "You flatten an e-commerce category tree (each node has `name` and a `children` list, any depth). The generator below returns only the top-level names, with no error. Why?",
                ["Generators can't call themselves recursively",
                 "Calling `walk(child)` only creates a generator object and throws it away; it needs `yield from walk(child)`",
                 "The `children` list must be copied before recursing",
                 "`yield` must come after the loop, not before it"], 1,
                "A generator call runs no code until something iterates it. The recursive calls build generators that nobody consumes. `yield from` iterates each one and passes its values up.",
                code="def walk(node):\n    yield node[\"name\"]\n    for child in node[\"children\"]:\n        walk(child)",
            ),
            order(
                "Arrange a coroutine that flags duplicate UPI transaction IDs. Each `send` answers whether the ID is new. It should print `True True False`.",
                ["def dedupe():",
                 "    seen, is_new = set(), None",
                 "    while True:",
                 "        txn = yield is_new",
                 "        is_new = txn not in seen",
                 "        seen.add(txn)",
                 "d = dedupe()",
                 "next(d)",
                 'print(d.send("UPI-101"), d.send("UPI-102"), d.send("UPI-101"))'],
                "`next(d)` primes it up to the first `yield`. Each `send` sets `txn`, then the loop yields the answer. The check must run before `seen.add`, or every ID would look like a duplicate.",
                expect="True True False",
            ),
            predict(
                """
                def worker():
                    while True:
                        try:
                            job = yield
                            print("did", job)
                        except ValueError:
                            print("skipped bad job")

                w = worker()
                next(w)
                w.send("A")
                w.throw(ValueError)
                w.send("B")
                """,
                ["did A\nskipped bad job", "did A\nError: ValueError",
                 "did A\nskipped bad job\nError: StopIteration", "did A\nskipped bad job\ndid B"], 3,
                "`throw` raises the error at the paused `yield`. The generator catches it, loops back to `yield`, and is ready for the next job. Only an uncaught error would end it.",
            ),
        ],
    },
    "it-itertools": {
        "hook": hook(
            picture="`groupby` is a ticket checker counting passengers by coach as a queue walks past. A new count starts every time the coach number changes. If people from coach S3 are scattered through the queue, S3 gets counted in several separate pieces. Line them up by coach first.",
            remember="itertools tools are lazy. groupby only groups neighbours, so sort by the same key first.",
        ),
        "checks": [
            scenario(
                "You must send 10,350 exam-reminder SMS messages through an API that accepts at most 100 phone numbers per request. Which approach fits best (Python 3.12+)?",
                ["`for chunk in itertools.batched(numbers, 100): send(chunk)`",
                 "`send(list(itertools.islice(numbers, 100)))`",
                 "`for a, b in itertools.pairwise(numbers): send([a, b])`",
                 "`for chunk in itertools.combinations(numbers, 100): send(chunk)`"], 0,
                "`batched` yields tuples of up to 100, with a shorter last one (50 here). A single `islice` sends only the first 100, `pairwise` sends overlapping pairs, and `combinations` would produce an astronomical number of groups.",
            ),
            fill(
                "A scoreboard stores the team's total after each over. Fill the blank to get the runs scored in each over after the first. It should print `[7, 14, 4]`.",
                """
                from itertools import pairwise
                totals = [8, 15, 29, 33]
                per_over = [b - a for a, b in ____]
                print(per_over)
                """,
                ["zip(totals[1:], totals)", "pairwise(totals)", "enumerate(totals)", "zip(totals, totals)"], 1,
                "`pairwise` gives overlapping neighbours `(8, 15), (15, 29), (29, 33)`. `zip(totals[1:], totals)` pairs them the wrong way round, so every difference comes out negative.",
                expect="[7, 14, 4]",
            ),
            review(
                "An AI wrote this for a 'two numbers add up to a target' problem. It passes the sample tests but times out when `nums` has 100,000 items. What's the issue?",
                """
                from itertools import combinations

                def has_pair(nums, target):
                    return any(a + b == target for a, b in combinations(nums, 2))
                """,
                ["Line 4: `combinations` tries about n²/2 pairs, roughly 5 billion here; use a set of seen numbers for one O(n) pass",
                 "Line 4: `any` builds a full list before checking",
                 "Line 4: `combinations` skips pairs of equal values",
                 "Nothing is wrong"], 0,
                "The code is correct but quadratic. `any` does stop early, which is why small tests pass. With a set, check `target - x in seen` for each `x`, then add `x`.",
            ),
        ],
    },
    "it-functools": {
        "hook": hook(
            picture="`lru_cache` is a teacher's answer notebook. The first time a question comes up, the teacher works it out and writes down the answer; next time they just read it off. That only works if the same question always has the same answer, and if the question can be written as a fixed label (hashable).",
            remember="Cache only pure functions with hashable arguments, and decide when cached answers go stale.",
        ),
        "checks": [
            scenario(
                "A train-fare page uses `@functools.cache` on `fetch_fare(route)`, which calls the railway's live API. Fares change during the day, but the page keeps showing the morning's prices until the server restarts. What's going on?",
                ["`@cache` only works for integer arguments",
                 "`@cache` never expires entries; it's for pure functions. Use a cache with a time limit, or call `fetch_fare.cache_clear()` on a schedule",
                 "The route string is unhashable, so every call hits the API",
                 "`@cache` and `@lru_cache` both clear themselves every hour"], 1,
                "A function whose answer depends on the outside world isn't pure, so remembering its result forever serves stale data. Strings are hashable, so the cache works exactly as designed; the design just doesn't fit.",
            ),
            order(
                "Arrange the lines so `fmt` formats floats to two decimals and everything else with `str`. It should print `3 2.50 ok`.",
                ["from functools import singledispatch",
                 "@singledispatch",
                 "def fmt(x):",
                 "    return str(x)",
                 "@fmt.register",
                 "def _(x: float):",
                 '    return f"{x:.2f}"',
                 'print(fmt(3), fmt(2.5), fmt("ok"))'],
                "The base function handles any type; `@fmt.register` reads the `float` annotation and adds a handler for it. `fmt` must exist before `@fmt.register` can be used.",
                expect="3 2.50 ok",
            ),
            review(
                "An AI wrote this to merge config layers (defaults, then environment, then command-line flags), with later layers winning. What breaks?",
                """
                from functools import reduce

                def merge_layers(layers):
                    return reduce(lambda a, b: a | b, layers)
                """,
                ["Line 4: `a | b` changes `a` in place, corrupting the defaults dict",
                 "Line 4: with an empty `layers` list, `reduce` has no initial value and raises `TypeError`; pass `{}` as the third argument",
                 "Line 4: `reduce` can't take a lambda",
                 "Nothing is wrong"], 1,
                "`reduce` with no initial value needs at least one item. `dict | dict` builds a new dict (only `|=` mutates), and later keys win, which is the intended override.",
            ),
        ],
    },
}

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


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.

_MORE = {
    "it-iterators": [
        scenario(
            "You upload a 2 GB video to cloud storage in 4 KB chunks. The code is `while True: chunk = f.read(4096)` then `if not chunk: break` then `send(chunk)`. A reviewer says this can be one clean `for` loop. Which one?",
            ["`for chunk in iter(lambda: f.read(4096), b\"\"): send(chunk)`",
             "`for chunk in f.read(4096): send(chunk)`",
             "`for chunk in iter(f.read(4096)): send(chunk)`",
             "`for chunk in f: send(chunk[:4096])`"], 0,
            """
            `iter(callable, sentinel)` keeps calling the function and stops when it returns the sentinel, here the empty bytes `b""` that means end of file. `f.read(4096)` without the lambda reads once, and looping over those bytes gives single numbers, not chunks. Looping over `f` splits on newlines, which a video doesn't have.
            """,
        ),
        scenario(
            "A cricket app has a class `Innings` with `__iter__` returning `self` and `__next__` walking through the balls bowled. The page first loops over the innings to draw the ball-by-ball list, then loops again to work out the strike rate. The strike rate always shows 0. Why?",
            ["`__next__` must return a tuple, not a ball object",
             "`Innings` is an iterator, not an iterable: `__iter__` returns the same used-up object, so the second loop gets nothing. Make `__iter__` return a fresh iterator (for example `return iter(self.balls)`)",
             "Python caches the first loop's result and the second loop reads the cache",
             "The second loop needs `reversed()` to start again from the first ball"], 1,
            """
            An iterator remembers where it stopped, and returning `self` from `__iter__` hands that same worn-out position to every loop. A container should give out a new iterator each time, which is exactly what a list does. There's no caching and no rewinding in Python's `for`.
            """,
        ),
        predict(
            """
            it = iter([1, 2, 3, 4, 5])
            print(list(zip(it, it)))
            """,
            ["[(1, 2), (3, 4)]", "[(1, 1), (2, 2), (3, 3), (4, 4), (5, 5)]", "[(1, 2), (3, 4), (5, None)]", "Error: ValueError"], 0,
            """
            Both arguments are the same iterator, so `zip` takes one item for the left, then the next item for the right. That pairs neighbours: (1, 2), then (3, 4). For the third pair the left gets 5, the right finds nothing, and `zip` stops quietly, dropping the 5. It's a well-known trick for chunking, and a well-known interview trap.
            """,
        ),
        fill(
            "A ticket counter reads token numbers until it sees `END`. Fill the blank so this prints `T1` and `T2` only.",
            """
            tokens = iter(["T1", "T2", "END", "T3"])
            for t in iter(lambda: next(tokens), ____):
                print(t)
            """,
            ['"END"', "None", '"T3"', "StopIteration"], 0,
            """
            The two-argument `iter` calls the lambda again and again and stops the moment it returns the sentinel, `"END"`. With `None` as the sentinel nothing ever matches, so it prints all four tokens, END included, until the list runs out.
            """,
            expect="T1\nT2",
        ),
    ],
    "it-generators": [
        scenario(
            "A report generator does `with db.connect() as conn:` and then `yield`s rows from a query. The caller only needs the first 10 rows, so it `break`s out of the `for` loop. A teammate worries the connection stays open. What actually happens?",
            ["The connection stays open until the script ends, because generators can't run cleanup code",
             "When the paused generator is closed (CPython does it as soon as nothing refers to it, or you call `.close()`), `GeneratorExit` is raised at the `yield`, so the `with` block exits and closes the connection",
             "`break` raises an error inside the generator and the report crashes",
             "The connection closes only after the generator reads every remaining row"], 1,
            """
            Closing a paused generator throws `GeneratorExit` in at the `yield`, so `finally` blocks and `with` exits run. CPython closes it when the last reference goes away, which is right after the loop. On other Pythons that can be later, so code that must be prompt calls `.close()` or wraps it in `contextlib.closing`.
            """,
        ),
        scenario(
            "To 'save memory', an AI turned `get_orders(user)` from returning a list into a generator. The user usually has under 50 orders. Now the orders page crashes with `TypeError: object of type 'generator' has no len()` where it shows the count, and `orders[0]` fails for the latest order. What's the best fix?",
            ["Change it back to return a list: the data is small and the page needs `len`, indexing and more than one pass",
             "Keep the generator and call `len(list(orders))`, then use `orders[0]`",
             "Wrap the generator in `iter()` so it supports `len`",
             "Use `sys.getsizeof` to get the count instead"], 0,
            """
            Generators shine for big or endless streams read once. Here the list is tiny and the page needs its length, its first item and a second pass, which a generator can't give. Calling `list()` just to count also uses up the generator, so `orders[0]` would still fail.
            """,
        ),
        predict(
            """
            def g():
                try:
                    yield 1
                    yield 2
                finally:
                    print("cleanup")

            for x in g():
                print(x)
                break
            print("after")
            """,
            ["1\ncleanup\nafter", "1\nafter", "1\nafter\ncleanup", "1\n2\ncleanup\nafter"], 0,
            """
            After `break`, the loop drops the only reference to the generator. CPython closes it straight away, which raises `GeneratorExit` at the paused `yield`, so `finally` runs before `after` prints. `yield 2` never runs.
            """,
        ),
        order(
            "Arrange the lines to make an endless Fibonacci generator and take the first 7 numbers. It should print `[0, 1, 1, 2, 3, 5, 8]`.",
            ["def fib():",
             "    a, b = 0, 1",
             "    while True:",
             "        yield a",
             "        a, b = b, a + b",
             "g = fib()",
             "print([next(g) for _ in range(7)])"],
            """
            The `while True` loop never ends on its own, which is fine because the generator only does work when `next` asks. Yield first, then move forward; the other way round skips the opening 0. Calling `list(fib())` here would run forever.
            """,
            expect="[0, 1, 1, 2, 3, 5, 8]",
        ),
    ],
    "it-generators-advanced": [
        predict(
            """
            def g():
                try:
                    yield 1
                except GeneratorExit:
                    yield 2

            gen = g()
            next(gen)
            gen.close()
            """,
            ["Error: RuntimeError", "Error: GeneratorExit", "Nothing is printed", "2"], 0,
            """
            `close()` throws `GeneratorExit` in and expects the generator to finish. Yielding again instead means it ignored the request, so Python raises `RuntimeError: generator ignored GeneratorExit`. Catch it only to clean up, then let it end.
            """,
        ),
        predict(
            """
            import inspect

            def g():
                yield 1

            x = g()
            a = inspect.getgeneratorstate(x)
            next(x)
            b = inspect.getgeneratorstate(x)
            list(x)
            print(a, b, inspect.getgeneratorstate(x))
            """,
            ["GEN_CREATED GEN_SUSPENDED GEN_CLOSED", "GEN_RUNNING GEN_SUSPENDED GEN_CLOSED", "GEN_CREATED GEN_RUNNING GEN_CLOSED", "GEN_CREATED GEN_SUSPENDED GEN_SUSPENDED"], 0,
            """
            A new generator hasn't started, so it's CREATED. After one `next` it's paused at the `yield`: SUSPENDED. `list` runs it to the end: CLOSED. RUNNING only shows if you check from inside the generator while it's executing.
            """,
        ),
        scenario(
            "A seat-booking helper uses `@contextmanager` with `lock(seat)`, then `yield`, then `unlock(seat)`. When payment fails inside the `with` block, the seat stays locked forever and nobody else can book it. What's the fix?",
            ["Put `yield` inside `try:` and `unlock(seat)` inside `finally:`, so the unlock runs even when the block raises",
             "Add `return` after `unlock(seat)`",
             "Replace `yield` with `yield from`",
             "Call `unlock(seat)` before `yield`"], 0,
            """
            `@contextmanager` runs your function as a generator. If the `with` body raises, the error is thrown in at the `yield`, and without `try`/`finally` the line after `yield` is simply skipped. Unlocking before `yield` would release the seat before the booking even happens.
            """,
        ),
        scenario(
            "Your UPI payment worker is a generator. A scheduler resumes it with `send()`, and on a bank timeout calls `step = worker.throw(TimeoutError)`. Inside, the worker catches `TimeoutError` and does `yield \"retry\"`. What is `step`?",
            ["`None`, because `throw` never returns anything",
             "`\"retry\"`: `throw` raises the error at the paused `yield`, the generator handles it and runs to its next `yield`, and that value comes back from `throw`",
             "The `TimeoutError` object",
             "It raises `TimeoutError` in the scheduler, because errors can't go into a generator"], 1,
            """
            `throw` works like `send`, except that instead of handing in a value it raises an error at the paused point. If the generator catches it and yields again, that yielded value is what `throw` returns. Only if the generator doesn't catch it does the error come back out to the caller.
            """,
        ),
        fill(
            "An order can hold items and boxes of items, nested any depth. Fill the blank so this prints `[1, 2, 3, 4, 5]`.",
            """
            def flat(xs):
                for x in xs:
                    if isinstance(x, list):
                        ____ flat(x)
                    else:
                        yield x

            print(list(flat([1, [2, [3, 4]], 5])))
            """,
            ["yield from", "yield", "return", "await"], 0,
            """
            `yield from flat(x)` passes along every item of the inner generator. Plain `yield` hands out the generator object itself, so the list would hold a generator instead of 2, 3, 4. `return` stops at the first box.
            """,
            expect="[1, 2, 3, 4, 5]",
        ),
    ],
    "it-itertools": [
        predict(
            """
            from itertools import accumulate
            print(list(accumulate([3, 1, 4, 1, 5], max)))
            """,
            ["[3, 3, 4, 4, 5]", "[3, 4, 8, 9, 14]", "[5]", "[3, 1, 4, 1, 5]"], 0,
            """
            `accumulate` with `max` keeps a running best: each step is the max of the best so far and the next number. That's the 'highest score so far' line on a game chart. Without a function it would add, giving running totals.
            """,
        ),
        predict(
            """
            from itertools import groupby
            groups = [(k, g) for k, g in groupby("aabb")]
            print([list(g) for k, g in groups])
            """,
            ["[[], []]", "[['a', 'a'], ['b', 'b']]", "[['a'], ['b']]", "Error: RuntimeError"], 0,
            """
            Each group shares the one underlying iterator with `groupby`. Moving to the next key uses up the previous group, and finishing the loop uses up the last one. Saving groups for later gives empty lists; turn each group into a list inside the loop.
            """,
        ),
        scenario(
            "You pair a list of 120 roll numbers with a list of marks from another sheet using `zip(rolls, marks)`. The marks sheet has only 118 rows because two were deleted by mistake. The results upload says it worked. What should the code have used?",
            ["`zip(rolls, marks, strict=True)`, which raises `ValueError` when the lengths differ, so the missing rows can't slip through",
             "`zip_longest(rolls, marks)`, so missing marks become 0",
             "`dict(zip(rolls, marks))`, which checks the lengths",
             "Plain `zip` is fine; it raises when lengths differ"], 0,
            """
            Plain `zip` stops at the shorter input without a word, so two students silently got no result. `strict=True` (3.10+) turns that into a loud error. `zip_longest` fills with `None`, not 0, and would hide the problem in a different way.
            """,
        ),
        scenario(
            "An orders API returns pages, each a list of up to 500 orders, and a big seller has 4,000 pages. A script flattens them with `all_orders = sum(pages, [])` and it gets slower and slower. What's a better way to get one stream of orders?",
            ["`itertools.chain.from_iterable(pages)`: it walks through each page in turn without building new lists",
             "`itertools.chain(pages)`",
             "`itertools.product(*pages)`",
             "`sum(pages)` without the empty list"], 0,
            """
            `sum(pages, [])` builds a brand new, longer list at every step, so the copying grows with each page. `chain.from_iterable` just moves from one page to the next lazily. `chain(pages)` without `from_iterable` yields whole pages, not orders.
            """,
        ),
        fill(
            "A bus has rows A and B with seats 1 and 2. Fill the blank so this prints every seat code: `['A1', 'A2', 'B1', 'B2']`.",
            """
            from itertools import combinations, permutations, product
            print([f"{r}{n}" for r, n in ____("AB", range(1, 3))])
            """,
            ["product", "zip", "combinations", "permutations"], 0,
            """
            `product` gives every pairing of a row with a seat, like nested `for` loops. `zip` only pairs A with 1 and B with 2. `combinations` and `permutations` pick items from ONE collection, and their second argument must be a count.
            """,
            expect="['A1', 'A2', 'B1', 'B2']",
        ),
    ],
    "it-functools": [
        predict(
            """
            from functools import partial
            parse_bin = partial(int, base=2)
            print(parse_bin("101"), parse_bin("11", base=10))
            """,
            ["5 11", "5 3", "Error: TypeError", "101 11"], 0,
            """
            `partial` remembers `base=2`, so `parse_bin("101")` is `int("101", base=2)`, which is 5. Keyword arguments stored in a partial are only defaults: passing `base=10` at call time wins, giving 11.
            """,
        ),
        predict(
            """
            from functools import cached_property

            class Order:
                def __init__(self):
                    self.items = [100, 250]

                @cached_property
                def total(self):
                    print("summing")
                    return sum(self.items)

            o = Order()
            print(o.total)
            o.items.append(50)
            print(o.total)
            """,
            ["summing\n350\n350", "summing\n350\nsumming\n400", "summing\n350\n400", "Error: AttributeError"], 0,
            """
            `cached_property` runs once and saves the result on the object. Adding an item later doesn't clear it, so the total stays 350. That's a real bug when the data can change; delete the attribute (`del o.total`) to recompute, or use a normal `@property`.
            """,
        ),
        scenario(
            "A food app adds `@lru_cache` to `delivery_fee(cart)` where `cart` is a list of item IDs. The first call crashes with `TypeError: unhashable type: 'list'`. What's the right fix?",
            ["Pass the cart as a tuple (or `frozenset` if order doesn't matter), because the cache uses the arguments as dict keys",
             "Use `@lru_cache(maxsize=None)` so it accepts lists",
             "Use `@cache` instead, which handles lists",
             "Convert the list to a string with `str(cart)` inside the function"], 0,
            """
            The cache stores results in a dict keyed by the arguments, and dict keys must be hashable. Lists can change, so they aren't. `maxsize` and `@cache` don't change that. Converting inside the function is too late; the key is built before the function runs.
            """,
        ),
        scenario(
            "You write a `@timed` decorator and put it on two Flask routes, `home` and `menu`. The app crashes at startup: 'View function mapping is overwriting an existing endpoint function: wrapper'. What's missing?",
            ["`@functools.wraps(func)` on the inner `wrapper`, so each wrapped route keeps its own name",
             "A `return wrapper` at the end of the decorator",
             "`@staticmethod` on the decorator",
             "Flask doesn't allow decorators on routes"], 0,
            """
            Without `wraps`, every decorated function is called `wrapper`, and Flask uses the function name as the route's endpoint, so the two clash. `functools.wraps` copies the name, docstring and other details from the original function.
            """,
        ),
        fill(
            "Interview question: arrange numbers to form the largest number. Fill the blank so this prints `9534330`.",
            """
            from functools import cmp_to_key

            def by_concat(a, b):
                if a + b > b + a:
                    return -1
                if a + b < b + a:
                    return 1
                return 0

            nums = ["3", "30", "34", "5", "9"]
            print("".join(sorted(nums, key=____)))
            """,
            ["cmp_to_key(by_concat)", "by_concat", "int", "len"], 0,
            """
            `by_concat` compares two items at once, but `key=` wants a function of ONE item. `cmp_to_key` turns an old-style compare function into a key. Passing `by_concat` directly fails because it gets one argument. Sorting by `int` puts small numbers first.
            """,
            expect="9534330",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

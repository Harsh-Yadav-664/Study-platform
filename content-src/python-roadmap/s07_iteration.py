from lib import card, concept, md, predict, review, topic

STAGE = {"no": 7, "id": "iteration", "title": "Iterators and functional tools", "goal": "Process data lazily and expressively."}

TOPICS = [
    topic(
        "it-iterators", "Iterables, iterators and the iterator protocol", "interview", 3, 5, 22,
        covers=[
            "iterable vs iterator",
            "__iter__ and __next__, StopIteration",
            "iter() and next(), next() with a default",
            "what a for loop does under the hood",
            "iterators are single-pass and get exhausted",
            "iterators return self from __iter__",
            "writing an iterable class vs an iterator class",
            "the __getitem__ fallback for old-style sequences",
            "iter(callable, sentinel)",
            "lazy built-ins: map, filter, zip, enumerate, reversed, range is not an iterator",
            "consuming functions: list, sum, any, all, in, unpacking",
            "modifying a collection while iterating over it",
        ],
        brief=md("""
            - An **iterable** can hand out an iterator (`list`, `str`, `dict`, `range`, files). An **iterator** produces values one at a time with `next()`.
            - Protocol: `iter(x)` calls `x.__iter__()`; `next(it)` calls `it.__next__()`, which raises `StopIteration` when done.
            - `for x in obj` is `it = iter(obj)` then `next(it)` until `StopIteration`.
            - Iterators are **single-pass**: once exhausted they stay empty. Their `__iter__` returns `self`.
            - `next(it, default)` returns `default` instead of raising.
            - `map`, `filter`, `zip`, `enumerate`, `reversed` return lazy iterators. `range` is a lazy *iterable*, reusable and indexable.
            - `iter(func, sentinel)` calls `func()` until it returns `sentinel`.
            - `in`, `sum`, `any`, unpacking and `list()` all consume an iterator.
            - **Trap:** looping over the same `map`/`zip`/generator twice gives nothing the second time.
        """),
        deep=md("""
            ### Two roles
            An **iterable** is anything with `__iter__` (or an old-style `__getitem__` that accepts 0, 1, 2... and raises `IndexError` at the end). An **iterator** is an object with `__next__` that also has `__iter__` returning itself. Every iterator is iterable; not every iterable is an iterator.

            ```python
            nums = [10, 20]
            it = iter(nums)          # list_iterator
            print(next(it), next(it))  # 10 20
            print(next(it, "done"))    # done
            print(iter(it) is it)      # True
            ```

            A `for` loop is sugar for exactly this: call `iter()` once, then `next()` until `StopIteration`, which the loop swallows.

            ### Single-pass
            A list can be looped over many times because each `for` asks for a fresh iterator. An iterator has no "fresh" copy, so it drains:

            ```python
            pairs = zip("ab", [1, 2])
            print(list(pairs))  # [('a', 1), ('b', 2)]
            print(list(pairs))  # []
            ```

            Membership tests consume too: `3 in it` advances `it` past the 3 (or to the end). Store results in a list if you need them twice.

            ### Writing your own
            Separate the container from the cursor. The container's `__iter__` returns a new iterator each time, so it can be looped over repeatedly and in nested loops:

            ```python
            class Countdown:
                def __init__(self, start):
                    self.start = start
                def __iter__(self):
                    return CountdownIter(self.start)

            class CountdownIter:
                def __init__(self, n):
                    self.n = n
                def __iter__(self):
                    return self
                def __next__(self):
                    if self.n <= 0:
                        raise StopIteration
                    self.n -= 1
                    return self.n + 1

            c = Countdown(3)
            print(list(c), list(c))  # [3, 2, 1] [3, 2, 1]
            ```

            In practice you usually write `__iter__` as a generator function (`yield` inside it), which builds the iterator class for you. If a class returns `self` from `__iter__` and keeps the cursor on itself, it can only be looped once and nested loops over it interfere.

            ### iter with a sentinel
            `iter(callable, sentinel)` keeps calling a zero-argument function until it returns the sentinel. Handy for reading fixed-size chunks:

            ```python
            from functools import partial
            for block in iter(partial(f.read, 4096), b""):
                process(block)
            ```

            ### Lazy built-ins
            `map`, `filter`, `zip`, `enumerate`, `reversed`, `dict.items()` iteration, file objects and generator expressions produce values on demand. That saves memory on big inputs and allows infinite streams. `range` is different: it is a lazy **sequence**, so `len(range(10))`, `range(10)[3]` and `5 in range(10)` (O(1)) all work, and you can loop it again.

            ### Gotchas
            - Mutating a list while looping over it skips or repeats items; mutating a dict or set while iterating raises `RuntimeError`. Loop over a copy (`list(d)`) or build a new collection.
            - `StopIteration` that escapes inside a generator is turned into `RuntimeError` (PEP 479), so don't let a bare `next()` leak out of one; use `next(it, default)`.
            - `len()` does not work on iterators. Counting means consuming.

            Use it when: you want to stream large or infinite data, or give your own class `for`-loop support.
        """),
        interview=[
            card("What's the difference between an iterable and an iterator?",
                 "An iterable has `__iter__` and returns a new iterator each time it's asked. An iterator has `__next__` and returns itself from `__iter__`, so it remembers its position and can only be walked once.",
                 twists=["Is every iterator an iterable? Is every iterable an iterator?",
                         "Why can you loop over a list twice but not over the result of `zip()`?"]),
            card("What does a `for` loop actually do?",
                 "It calls `iter()` on the object once, then calls `next()` on that iterator repeatedly, binding each value, until `StopIteration` is raised, which it catches and ends the loop.",
                 twists=["Rewrite `for x in data: print(x)` using `while True`, `iter` and `next`."]),
            card("Is `range` an iterator?",
                 "No. `range` is a lazy, immutable sequence: it supports `len`, indexing, slicing and O(1) `in`, and you can iterate it many times. `iter(range(3))` gives a separate `range_iterator`.",
                 twists=["`r = range(3); list(r); list(r)` — what is the second result?"], trap=True),
            card("How do you make your own class iterable?",
                 "Define `__iter__` returning an iterator. The easiest way is to make `__iter__` a generator function with `yield`. Don't return `self` unless the object is meant to be a one-shot iterator.",
                 twists=["What breaks in nested loops if `__iter__` returns `self`?"]),
            card("What is the two-argument form of `iter()`?",
                 "`iter(func, sentinel)` calls `func()` with no arguments on each step and stops when the result equals `sentinel`. Common for reading chunks until `b\"\"` or lines until an empty string.",
                 twists=["How would you read a socket or file in 1 KB blocks without a `while True` loop?"]),
        ],
        checks=[
            predict("""
                it = iter([1, 2, 3, 4])
                print(2 in it)
                print(list(it))
            """, ["True\n[3, 4]", "True\n[1, 2, 3, 4]", "True\n[2, 3, 4]", "False\n[]"], 0,
                    "`in` consumes the iterator up to and including the match, so only 3 and 4 remain."),
            predict("""
                m = map(str.upper, ["a", "b"])
                print(list(m), list(m))
            """, ["['A', 'B'] []", "['A', 'B'] ['A', 'B']", "[] []", "Error: TypeError"], 0,
                    "`map` returns a one-shot iterator; the first `list()` drains it."),
            review("An AI wrote this to find users that appear in both batches. What's wrong?",
                   "def common(batch_a, batch_b):\n    ids_b = (u.id for u in batch_b)\n    return [u for u in batch_a if u.id in ids_b]",
                   ["Line 2: a generator is single-pass, so `in` drains it and later checks miss matches",
                    "Line 3: list comprehensions can't use `in`",
                    "Line 2: should be a list for O(1) lookups",
                    "Nothing is wrong"], 0,
                   "Each `in` advances the generator, so later users are compared against what's left. Use a set: `ids_b = {u.id for u in batch_b}` — correct and O(1) per lookup."),
            concept("Which of these is NOT an iterator?",
                    ["`range(5)`", "`zip('ab', 'cd')`", "`enumerate([1])`", "`open('f.txt')`"], 0,
                    "`range` is a reusable sequence. The others return themselves from `iter()` and drain."),
        ],
        skill="pyi-iterators-generators",
        docs="https://docs.python.org/3/library/stdtypes.html#iterator-types",
    ),
    topic(
        "it-generators", "Generators, yield and generator expressions", "interview", 3, 5, 24,
        covers=[
            "generator functions and yield",
            "calling a generator function runs nothing",
            "execution pauses and resumes at each yield",
            "return inside a generator ends it (StopIteration.value)",
            "generator expressions vs list comprehensions",
            "memory: lazy vs eager",
            "passing a genexp as the only argument without extra parentheses",
            "infinite generators",
            "generators are single-pass",
            "late binding: the iterable in the first for clause is evaluated eagerly, the rest lazily",
            "try/finally in generators and cleanup",
            "when not to use a generator (need len, indexing, reuse)",
        ],
        brief=md("""
            - A function containing `yield` is a **generator function**. Calling it runs no code; it returns a generator object.
            - Each `next()` runs until the next `yield`, hands back the value and freezes local state.
            - Falling off the end or `return` raises `StopIteration`; `return x` stores `x` in `StopIteration.value`.
            - **Generator expression**: `(x * x for x in data)`, lazy. `[x * x for x in data]` builds the whole list now.
            - As a sole argument the parens merge: `sum(x * x for x in data)`.
            - Generators are iterators: single-pass, no `len()`, no indexing.
            - They make infinite streams cheap: `def count(): n = 0; while True: yield n; n += 1`.
            - In a genexp only the first `for` iterable is evaluated immediately; everything else runs lazily.
            - **Trap:** a generator's body (including its argument checks) doesn't run until the first `next()`, so errors show up late.
        """),
        deep=md("""
            ### How a generator runs
            ```python
            def gen():
                print("start")
                yield 1
                print("middle")
                yield 2
                return "done"

            g = gen()          # nothing printed yet
            print(next(g))     # start / 1
            print(next(g))     # middle / 2
            try:
                next(g)
            except StopIteration as e:
                print(e.value)  # done
            ```

            The frame (locals, instruction pointer) is kept alive between calls. That makes generators the shortest way to write an iterator: no class, no manual state, and `StopIteration` is raised for you. A `for` loop ignores the `return` value; it is only visible via `StopIteration.value` or `yield from`.

            ### Generator expressions
            `(expr for x in it if cond)` is the lazy twin of a list comprehension. Use it when the result is consumed once, especially by `sum`, `any`, `all`, `max`, `min`, `"".join` or `dict()`:

            ```python
            total = sum(len(line) for line in open("log.txt"))
            has_error = any("ERROR" in line for line in lines)  # stops at first hit
            ```

            Memory stays flat regardless of input size; a list comprehension holds every element. The trade-off: you can't index, slice, take `len`, or iterate twice. `sys.getsizeof` of a genexp is a small constant; of a million-item list it is megabytes.

            One subtle rule: the iterable of the **first** `for` clause is evaluated immediately, everything else when values are requested.

            ```python
            data = [1, 2, 3]
            g = (x * 10 for x in data)
            data = [99]            # rebinding doesn't affect g
            print(list(g))         # [10, 20, 30]
            ```

            But `data.append(4)` before consuming *would* show up, since `g` holds the same list object.

            ### Pipelines
            Chaining generators streams data stage by stage with one item in flight:

            ```python
            def read(path):
                with open(path) as f:
                    yield from f
            lines = read("access.log")
            hits = (l for l in lines if " 404 " in l)
            urls = (l.split()[6] for l in hits)
            print(next(urls))
            ```

            ### Cleanup
            A `try/finally` or `with` inside a generator runs its cleanup when the generator finishes, when `.close()` is called, or when it's garbage-collected. If you stop early (`break`), cleanup waits until the generator is closed or collected. Use `contextlib.closing(gen)` or call `gen.close()` when timing matters.

            ### Delayed errors
            Argument validation inside a generator function runs only on the first `next()`:

            ```python
            def chunks(seq, n):
                if n <= 0:
                    raise ValueError("n must be positive")
                for i in range(0, len(seq), n):
                    yield seq[i:i + n]
            c = chunks([1, 2], 0)   # no error yet
            ```

            For eager validation, write a normal function that checks and then returns an inner generator.

            Use it when: data is large, streamed or infinite, or consumed once; reach for a list when you need length, indexing or multiple passes.
        """),
        interview=[
            card("What is a generator and how is it different from a normal function?",
                 "A function with `yield`. Calling it returns a generator object without running the body; each `next()` resumes from the last `yield` with locals preserved. A normal function runs to completion and returns once.",
                 twists=["What prints when you call a generator function that starts with `print('hi')` but never iterate it?"], trap=True),
            card("Generator expression vs list comprehension?",
                 "A list comprehension builds the full list in memory now. A generator expression yields items lazily, using constant memory, but can only be consumed once and has no `len` or indexing.",
                 twists=["Why is `sum([x*x for x in range(10**8)])` worse than `sum(x*x for x in range(10**8))`?",
                         "When would you deliberately pick the list comprehension?"]),
            card("What happens to a `return value` inside a generator?",
                 "It ends the generator by raising `StopIteration(value)`. A `for` loop discards it; `yield from` returns it to the delegating generator.",
                 twists=["How can the caller read that value?"]),
            card("Why might argument validation in a generator function surprise users?",
                 "The body doesn't run until the first `next()`, so a bad argument raises far from the call site. Validate in an outer regular function and return an inner generator.",
                 twists=["`g = chunks(data, 0)` raises nothing. Why, and how do you fix the API?"]),
            card("How would you produce an infinite sequence of IDs?",
                 "A generator with `while True: yield n; n += 1`, or `itertools.count()`. Consumers take what they need with `next()` or `islice`.",
                 twists=["What happens if you call `list()` on it?"]),
        ],
        checks=[
            predict("""
                def gen():
                    print("A")
                    yield 1
                    print("B")
                g = gen()
                print("C")
                print(next(g))
            """, ["C\nA\n1", "A\nC\n1", "A\n1\nC", "C\nA\n1\nB"], 0,
                    "Calling `gen()` runs nothing. The body starts at the first `next()` and pauses at `yield 1`, so B never prints."),
            predict("""
                def g():
                    yield 1
                    return 5
                print(list(g()))
            """, ["[1]", "[1, 5]", "[5]", "Error: StopIteration"], 0,
                    "`list` stops on `StopIteration` and ignores its value; the returned 5 is not yielded."),
            predict("""
                nums = [1, 2, 3]
                g = (n * 2 for n in nums)
                nums.append(4)
                print(sum(g))
            """, ["20", "12", "8", "Error: RuntimeError"], 0,
                    "The genexp holds a reference to the same list object, and appending to a list while iterating it is allowed; all four items are doubled: 2+4+6+8 = 20."),
            review("An AI wrote this to check the log is non-empty and then count errors. What's wrong?",
                   "def report(path):\n    lines = (l for l in open(path))\n    if not any(lines):\n        return 0\n    return sum(1 for l in lines if 'ERROR' in l)",
                   ["Line 3: `any` consumes the first line, so it's never counted, and the file is never closed",
                    "Line 2: generator expressions can't read files",
                    "Line 5: `sum` needs a list",
                    "Nothing is wrong"], 0,
                   "`any` pulls items until one is truthy, so the first line is gone before counting. The file is also left open. Use `with open(path) as f:` and a single pass."),
        ],
        skill="pyi-iterators-generators",
        docs="https://docs.python.org/3/howto/functional.html#generators",
    ),
    topic(
        "it-generators-advanced", "yield from, send, close and generator pipelines", "mastery", 1, 5, 25,
        covers=[
            "yield from to delegate to a sub-iterator",
            "yield from returns the sub-generator's return value",
            "yield as an expression: value = yield",
            "send() and priming with next() or send(None)",
            "throw() to raise inside a generator",
            "close() and GeneratorExit",
            "never yield inside a GeneratorExit handler",
            "PEP 479: StopIteration inside a generator becomes RuntimeError",
            "generator states via inspect.getgeneratorstate",
            "coroutine-style accumulators",
            "pipelines with yield from (flatten, tree walk)",
            "contextlib.contextmanager is built on generators",
            "generators vs async def coroutines",
        ],
        brief=md("""
            - `yield from it` yields every item of `it` and evaluates to the sub-generator's `return` value.
            - It also forwards `send()`, `throw()` and `close()` to the sub-generator.
            - `x = yield v` makes `yield` an expression: `gen.send(val)` resumes it with `x = val`.
            - Prime a generator before sending: `next(g)` or `g.send(None)`. Sending a non-None value to a fresh generator raises `TypeError`.
            - `g.throw(exc)` raises `exc` at the paused `yield`; `g.close()` raises `GeneratorExit` there so `finally` blocks run.
            - A generator that yields after catching `GeneratorExit` makes `close()` raise `RuntimeError`.
            - A `StopIteration` leaking out of a generator body becomes `RuntimeError` (PEP 479).
            - `@contextmanager` turns a one-`yield` generator into a `with` block.
            - **Trap:** forgetting to prime, then calling `send(x)` on a just-created generator.
        """),
        deep=md("""
            ### yield from
            `yield from sub` does three jobs: yields each item of `sub`, passes `send`/`throw`/`close` straight through to it, and evaluates to whatever `sub` returned.

            ```python
            def flatten(items):
                for x in items:
                    if isinstance(x, list):
                        yield from flatten(x)
                    else:
                        yield x

            print(list(flatten([1, [2, [3, 4]], 5])))  # [1, 2, 3, 4, 5]
            ```

            Capturing a return value:

            ```python
            def tally():
                count = 0
                while (x := (yield)) is not None:
                    count += x
                return count

            def outer():
                total = yield from tally()
                print("total", total)

            g = outer(); next(g)
            g.send(3); g.send(4)
            try: g.send(None)
            except StopIteration: pass   # prints: total 7
            ```

            ### send and priming
            `yield` is an expression. The value the caller passes to `send()` becomes the result of the paused `yield`. A brand-new generator isn't paused at any `yield` yet, so the first call must be `next(g)` or `g.send(None)`; anything else raises `TypeError: can't send non-None value to a just-started generator`.

            ```python
            def averager():
                total = n = 0
                avg = None
                while True:
                    x = yield avg
                    total += x; n += 1
                    avg = total / n

            a = averager(); next(a)
            print(a.send(10), a.send(20))  # 10.0 15.0
            ```

            ### throw and close
            - `g.throw(exc)` raises `exc` at the paused `yield`. If the generator handles it and yields again, `throw` returns that value; otherwise it propagates to the caller.
            - `g.close()` raises `GeneratorExit` at the paused `yield`. The generator should let it propagate (or return); `finally` and `with` cleanup run. Yielding a value in response makes `close()` raise `RuntimeError`.
            - Generators are closed automatically when garbage-collected.

            `inspect.getgeneratorstate(g)` reports `GEN_CREATED`, `GEN_RUNNING`, `GEN_SUSPENDED` or `GEN_CLOSED`, useful when debugging pipelines.

            ### PEP 479
            Before 3.7, a stray `StopIteration` inside a generator silently ended it. Now it is converted to `RuntimeError`, so a bare `next(other)` in a generator that hits the end fails loudly:

            ```python
            def first_of_each(*its):
                for it in its:
                    yield next(iter(it))    # empty input -> RuntimeError
            ```

            Use `next(it, default)` or catch `StopIteration` and `return`.

            ### Where you meet these in real code
            - `contextlib.contextmanager`: code before `yield` is `__enter__`, after it is `__exit__`; exceptions from the `with` body are thrown in with `throw()`.
            - Recursive walkers (trees, nested JSON, directories) via `yield from`.
            - `async def` coroutines grew out of generator-based coroutines (`yield from` was how asyncio worked before 3.5). Today use `async`/`await` for concurrency; `send()`-style coroutines are rare in new code.

            Use it when: writing recursive or delegating iterators, context managers, or understanding how `asyncio` and `@contextmanager` work underneath.
        """),
        interview=[
            card("What does `yield from` do beyond a `for` loop with `yield`?",
                 "Besides yielding each item, it forwards `send()`, `throw()` and `close()` to the sub-generator and evaluates to the sub-generator's return value.",
                 twists=["What's the value of `r` in `r = yield from sub()` and where does it come from?"]),
            card("Why must you prime a generator before calling `send()` with a value?",
                 "A new generator hasn't reached a `yield`, so there's nothing to receive the value. Call `next(g)` or `g.send(None)` first; otherwise `TypeError`.",
                 twists=["What exactly does `g.send(5)` raise on a fresh generator?"], trap=True),
            card("What happens when you call `close()` on a suspended generator?",
                 "`GeneratorExit` is raised at the paused `yield`; `finally` blocks run. If the generator then yields instead of exiting, `close()` raises `RuntimeError`.",
                 twists=["Your generator catches `Exception` around a `yield`. Does that swallow `GeneratorExit`?"]),
            card("What did PEP 479 change?",
                 "A `StopIteration` raised inside a generator body is converted into `RuntimeError` instead of silently ending the generator, so bugs like an unguarded `next()` surface.",
                 twists=["A generator calls `next(it)` on an empty iterator. Before and after 3.7, what happens?"]),
        ],
        checks=[
            predict("""
                def acc():
                    total = 0
                    while True:
                        x = yield total
                        total += x
                g = acc()
                print(next(g), g.send(5), g.send(2))
            """, ["0 5 7", "5 7 7", "0 0 5", "Error: TypeError"], 0,
                    "`next` runs to the first `yield total` (0). Each `send` resumes with `x`, updates `total`, and yields the new total."),
            predict("""
                def inner():
                    yield 1
                    return "r"
                def outer():
                    v = yield from inner()
                    yield v
                print(list(outer()))
            """, ["[1, 'r']", "[1]", "['r']", "[1, None]"], 0,
                    "`yield from` yields 1, then evaluates to inner's return value, which outer yields."),
            predict("""
                def g():
                    yield 1
                print(g().send(1))
            """, ["Error: TypeError", "1", "None", "Error: StopIteration"], 0,
                    "A just-started generator can only receive `None`; prime it with `next()` first."),
            review("An AI wrote this generator that reads first items. What's wrong?",
                   "def heads(lists):\n    for lst in lists:\n        it = iter(lst)\n        yield next(it)",
                   ["Line 4: an empty list raises StopIteration inside the generator, which becomes RuntimeError",
                    "Line 3: `iter` on a list returns the list",
                    "Line 4: `yield` can't be combined with a call",
                    "Nothing is wrong"], 0,
                   "Since PEP 479, `StopIteration` escaping a generator body is turned into `RuntimeError`. Use `next(it, None)` and skip, or `if lst: yield lst[0]`."),
        ],
        docs="https://peps.python.org/pep-0380/",
    ),
    topic(
        "it-itertools", "itertools essentials", "interview", 2, 6, 25,
        covers=[
            "count, cycle, repeat (infinite iterators)",
            "islice for slicing any iterator",
            "chain and chain.from_iterable",
            "accumulate with running totals and custom functions",
            "groupby needs sorted input and shares the underlying iterator",
            "zip_longest and zip(strict=True)",
            "product, permutations, combinations, combinations_with_replacement",
            "takewhile, dropwhile, filterfalse, compress, starmap",
            "tee and its memory cost",
            "pairwise (3.10) and batched (3.12)",
            "all return lazy iterators",
        ],
        brief=md("""
            - Everything in `itertools` returns a lazy iterator.
            - Infinite: `count(10, 2)`, `cycle("ab")`, `repeat(x, n)`. Bound them with `islice` or `zip`.
            - `islice(it, start, stop, step)` slices any iterator (no negative indices).
            - `chain(a, b)` joins; `chain.from_iterable(lists)` flattens one level.
            - `accumulate([1, 2, 3])` gives running sums `1 3 6`; pass `max` or `operator.mul` for others.
            - `groupby` groups **consecutive** equal keys: sort by the same key first.
            - Combinatorics: `product`, `permutations`, `combinations`, `combinations_with_replacement`.
            - `takewhile`/`dropwhile` cut at the first failing/passing item; `filterfalse`, `compress`, `starmap`.
            - `pairwise("abc")` gives `ab`, `bc` (3.10). `batched(range(5), 2)` gives `(0, 1) (2, 3) (4,)` (3.12).
            - `zip_longest` pads; `zip(..., strict=True)` raises on length mismatch.
            - **Trap:** `groupby` on unsorted data splits the same key into several groups.
        """),
        deep=md("""
            ### Infinite and slicing
            ```python
            from itertools import count, cycle, islice, repeat
            print(list(islice(count(5, 5), 3)))        # [5, 10, 15]
            print(list(zip("abc", cycle([0, 1]))))     # [('a', 0), ('b', 1), ('c', 0)]
            print(list(repeat("x", 3)))                # ['x', 'x', 'x']
            ```
            `islice` is how you take "the first N" from a generator or file without materialising it. It doesn't support negative indices because the end isn't known.

            ### Joining and running totals
            `chain.from_iterable(rows)` flattens one level lazily (faster and clearer than `sum(rows, [])`, which is quadratic). `accumulate(data, func, initial=0)` yields running results:

            ```python
            from itertools import accumulate
            import operator
            print(list(accumulate([3, 1, 4, 1, 5], max)))      # [3, 3, 4, 4, 5]
            print(list(accumulate([1, 2, 3, 4], operator.mul)))  # [1, 2, 6, 24]
            ```

            ### groupby
            `groupby(iterable, key)` yields `(key, group_iterator)` pairs for each run of consecutive items with the same key. Two rules:
            1. Sort by the same key first if you want one group per key.
            2. Each group shares the underlying iterator. Advancing to the next key invalidates the previous group, so consume it (e.g. `list(group)`) before moving on.

            ```python
            from itertools import groupby
            words = sorted(["apple", "bob", "avocado", "cat"], key=lambda w: w[0])
            print({k: list(g) for k, g in groupby(words, key=lambda w: w[0])})
            # {'a': ['apple', 'avocado'], 'b': ['bob'], 'c': ['cat']}
            ```

            For "count per key" on unsorted data, `collections.Counter` or a `defaultdict(list)` is usually simpler and O(n).

            ### Combinatorics
            For `"abc"` with `r=2`:
            - `product("ab", repeat=2)`: all ordered pairs with replacement (4). Also replaces nested loops: `product(xs, ys)`.
            - `permutations("abc", 2)`: ordered, no repeats (6).
            - `combinations("abc", 2)`: unordered, no repeats (3).
            - `combinations_with_replacement("abc", 2)`: unordered, repeats allowed (6).

            Outputs come in lexicographic order of input positions. Counts explode fast, so stream them; don't `list()` 10! permutations.

            ### Filtering
            - `takewhile(pred, it)` yields while `pred` is true, then stops for good. `dropwhile` skips while true, then yields everything after (even later items that match).
            - `filterfalse(pred, it)` is the complement of `filter`.
            - `compress(data, selectors)` keeps items whose selector is truthy.
            - `starmap(pow, [(2, 3), (3, 2)])` unpacks each tuple as arguments: `8, 9`.

            ### Windows and batches
            ```python
            from itertools import pairwise, batched
            print(list(pairwise([1, 4, 9])))     # [(1, 4), (4, 9)]
            print(list(batched("abcde", 2)))     # [('a', 'b'), ('c', 'd'), ('e',)]
            ```
            `batched` arrived in 3.12; 3.13 added `strict=True` to raise if the last batch is short.

            ### tee and zip variants
            `tee(it, n)` returns n independent iterators, buffering items that one has seen and another hasn't. If one copy runs far ahead, memory grows to hold the gap; at that point `list()` is simpler. Don't use the original iterator after teeing.

            `zip` stops at the shortest input. `zip_longest(a, b, fillvalue=0)` pads to the longest. `zip(a, b, strict=True)` (3.10) raises `ValueError` on mismatched lengths, a cheap guard against silent data loss.

            Use it when: you'd otherwise write nested loops, manual counters, sliding windows or chunking by hand.
        """),
        interview=[
            card("What does `itertools.groupby` require from its input?",
                 "Items with equal keys must be adjacent, so sort by the same key first. It groups consecutive runs only, and each group must be consumed before advancing to the next.",
                 twists=["`groupby('aabaa')` — how many groups, and why?",
                         "Why does `[(k, g) for k, g in groupby(...)]` then `list(g)` give empty groups?"], trap=True),
            card("How do you take the first 10 items of a generator?",
                 "`itertools.islice(gen, 10)`. Generators don't support `[:10]`, and `islice` stays lazy.",
                 twists=["Why can't `islice` accept `-1` as a stop?"]),
            card("permutations vs combinations vs product?",
                 "`permutations` are ordered selections without repeats, `combinations` are unordered without repeats, `product` is the Cartesian product (ordered, repeats allowed).",
                 twists=["How many items do `permutations('abcd', 2)` and `combinations('abcd', 2)` give?"]),
            card("How do you split a list into chunks of size n?",
                 "In 3.12+, `itertools.batched(data, n)`, which yields tuples and a shorter last batch. Before that, slice in steps: `[data[i:i+n] for i in range(0, len(data), n)]`, or `zip(*[iter(data)]*n)` which drops the remainder.",
                 twists=["What does `list(zip(*[iter(range(5))]*2))` return, and why is the 4 missing?"]),
            card("Why prefer `chain.from_iterable` over `sum(lists, [])` to flatten?",
                 "`sum` builds a new list on each addition, so it's O(n²) in total size. `chain.from_iterable` is lazy and linear.",
                 twists=[]),
        ],
        checks=[
            predict("""
                from itertools import groupby
                print([k for k, _ in groupby("aabbbac")])
            """, ["['a', 'b', 'a', 'c']", "['a', 'b', 'c']", "['a', 'a', 'b', 'b', 'b', 'a', 'c']", "['a', 'c']"], 0,
                    "`groupby` splits on every change of key, so the second run of 'a' is a new group."),
            predict("""
                from itertools import takewhile, dropwhile
                d = [1, 3, 6, 2, 7]
                print(list(takewhile(lambda x: x < 5, d)), list(dropwhile(lambda x: x < 5, d)))
            """, ["[1, 3] [6, 2, 7]", "[1, 3, 2] [6, 7]", "[1, 3] [6, 7]", "[1, 3, 2] [6, 2, 7]"], 0,
                    "Both decide once: `takewhile` stops at 6 for good, and `dropwhile` yields everything from 6 on, including 2."),
            predict("""
                from itertools import combinations, permutations
                print(len(list(combinations(range(4), 2))), len(list(permutations(range(4), 2))))
            """, ["6 12", "12 6", "6 16", "16 12"], 0,
                    "C(4,2) = 6 unordered pairs; P(4,2) = 4·3 = 12 ordered pairs."),
            review("An AI wrote this to total sales per region. What's wrong?",
                   "from itertools import groupby\n\ndef totals(sales):\n    return {region: sum(s.amount for s in group)\n            for region, group in groupby(sales, key=lambda s: s.region)}",
                   ["Line 5: `sales` isn't sorted by region, so repeated regions overwrite earlier totals",
                    "Line 4: `sum` can't take a generator",
                    "Line 5: `groupby` needs a list, not an iterable",
                    "Nothing is wrong"], 0,
                   "Unsorted input makes several groups per region and the dict keeps only the last. Sort with the same key, or accumulate into a `defaultdict(float)`."),
        ],
        docs="https://docs.python.org/3/library/itertools.html",
    ),
    topic(
        "it-functools", "functools and operator: partial, reduce, caching, singledispatch", "interview", 2, 6, 28,
        covers=[
            "partial and partialmethod",
            "reduce and why a loop or sum is usually clearer",
            "lru_cache and cache, cache_info, cache_clear",
            "cache arguments must be hashable",
            "lru_cache on methods keeps self alive",
            "cached_property",
            "wraps for decorators",
            "singledispatch and singledispatchmethod",
            "total_ordering",
            "cmp_to_key",
            "operator.itemgetter, attrgetter, methodcaller",
            "operator functions instead of lambdas (add, mul)",
            "map/filter vs comprehensions",
        ],
        brief=md("""
            - `partial(f, *args, **kw)` freezes some arguments: `int_base2 = partial(int, base=2)`.
            - `reduce(f, it, initial)` folds a sequence to one value. Prefer `sum`, `math.prod`, `max`, or a loop for readability. Always pass `initial` if the input may be empty.
            - `@lru_cache(maxsize=128)` memoises; `@cache` is unbounded. Arguments must be hashable. Inspect with `.cache_info()`, reset with `.cache_clear()`.
            - `@cached_property` computes once per instance and stores the result on it.
            - `@wraps(func)` copies name, docstring and `__wrapped__` onto a decorator's wrapper.
            - `@singledispatch` picks an implementation by the first argument's type.
            - `@total_ordering` fills in `<=`, `>`, `>=` from `__eq__` plus one of them.
            - `cmp_to_key` adapts an old two-argument comparator for `sorted`.
            - `operator.itemgetter(1)`, `attrgetter("age")`, `methodcaller("strip")` replace small lambdas and are faster.
            - **Trap:** `@lru_cache` on an instance method caches `self` too, keeping every instance alive.
        """),
        deep=md("""
            ### partial
            ```python
            from functools import partial
            parse_hex = partial(int, base=16)
            print(parse_hex("ff"))   # 255
            ```
            Keyword arguments in a partial can be overridden at call time; positional ones are prepended. Unlike a lambda, a partial is picklable (if the function is) and shows its frozen arguments in its repr. `partialmethod` does the same for methods defined in a class body.

            ### reduce
            `reduce(f, [a, b, c], init)` computes `f(f(f(init, a), b), c)`. Without `init`, an empty input raises `TypeError`. Most real uses have a clearer built-in: `sum`, `math.prod`, `max`, `"".join`, `any`/`all`, or `set.union(*sets)`. Keep `reduce` for genuinely custom folds such as merging dicts: `reduce(operator.or_, dicts, {})`.

            ### Caching
            ```python
            from functools import cache
            @cache
            def fib(n):
                return n if n < 2 else fib(n - 1) + fib(n - 2)
            print(fib(80), fib.cache_info().hits)
            ```
            - `lru_cache(maxsize=N)` evicts the least recently used entry; `maxsize=None` or `@cache` never evicts (watch memory).
            - The key is built from the arguments, so they must be hashable: passing a list raises `TypeError`. `f(1)` and `f(x=1)` are cached as different keys. `typed=True` keeps `1` and `1.0` separate.
            - Only cache pure functions. Returning a mutable object from a cache means callers share and can corrupt it.
            - On methods, `self` is part of the key. The cache holds a reference to every instance it has seen, so they're never freed. Prefer `cached_property`, a module-level cached function keyed on plain values, or a per-instance dict.

            `@cached_property` runs the method once, then stores the result in the instance `__dict__`, so later access is a plain attribute lookup. Delete the attribute to recompute. It needs a writable `__dict__` (no `__slots__` without it).

            ### wraps
            A decorator that returns a bare wrapper hides the original's `__name__`, `__doc__`, `__qualname__` and signature. `@functools.wraps(func)` on the wrapper copies them and sets `__wrapped__`, which `inspect.signature`, debuggers and test tools rely on.

            ### singledispatch
            Function overloading by the type of the first argument:

            ```python
            from functools import singledispatch
            @singledispatch
            def show(x):
                return f"obj {x!r}"
            @show.register
            def _(x: int):
                return f"int {x}"
            @show.register
            def _(x: list):
                return f"list of {len(x)}"
            print(show(3), show([1, 2]), show("a"))  # int 3 list of 2 obj 'a'
            ```
            Dispatch follows the MRO, so `bool` uses the `int` handler unless registered. `singledispatchmethod` dispatches on the first argument after `self`.

            ### Ordering helpers
            `@total_ordering` needs `__eq__` and one of `__lt__`, `__le__`, `__gt__`, `__ge__`; it derives the rest (a bit slower than writing them). `cmp_to_key(cmp)` converts a function returning negative/zero/positive into a `key=` for `sorted`, useful for rules like "largest number from digits": `sorted(strs, key=cmp_to_key(lambda a, b: (a + b < b + a) - (a + b > b + a)))`.

            ### operator
            ```python
            from operator import itemgetter, attrgetter, methodcaller
            rows = [("bob", 30), ("amy", 25)]
            print(sorted(rows, key=itemgetter(1)))   # [('amy', 25), ('bob', 30)]
            print(list(map(methodcaller("upper"), ["a", "b"])))  # ['A', 'B']
            ```
            `itemgetter(0, 2)` returns tuples, handy for multi-key sorts; `attrgetter("addr.city")` follows dotted paths. `operator.add`, `mul`, `or_` replace `lambda a, b: a + b`.

            ### map/filter or comprehensions?
            `map(f, xs)` is fine when `f` already exists (`map(str, nums)`). With a lambda, a comprehension is clearer and usually as fast.

            Use it when: you need memoisation, decorator hygiene, type-based dispatch or clean sort keys.
        """),
        interview=[
            card("How does `lru_cache` work and what are its limits?",
                 "It stores results in a dict keyed by the call's arguments and evicts least-recently-used entries past `maxsize`. Arguments must be hashable, it should only wrap pure functions, and positional vs keyword calls are cached separately.",
                 twists=["Why does `@lru_cache` on a function that takes a list raise `TypeError`?",
                         "What's the memory problem with `@lru_cache` on an instance method?"], trap=True),
            card("Why use `functools.wraps` in a decorator?",
                 "It copies `__name__`, `__doc__`, `__qualname__`, `__module__` and adds `__wrapped__` to the wrapper, so introspection, logging, docs and signatures still show the original function.",
                 twists=["After decorating `add` without `wraps`, what does `add.__name__` return?"]),
            card("When is `reduce` the right tool?",
                 "Rarely: for custom folds with no built-in equivalent. For sums, products, max or joins use `sum`, `math.prod`, `max`, `join`. Always give an initial value if the input can be empty.",
                 twists=["What does `reduce(operator.add, [])` do?"]),
            card("`partial` vs `lambda`?",
                 "`partial` freezes arguments of an existing callable, is introspectable (`.func`, `.args`, `.keywords`) and picklable. A lambda is more flexible but opaque and not picklable.",
                 twists=["Why does `[lambda: i for i in range(3)]` misbehave while `partial(print, i)` doesn't?"]),
            card("What is `singledispatch`?",
                 "A decorator that turns a function into a generic function dispatching on the type of its first argument, with implementations added via `.register` (type hints or explicit type).",
                 twists=["Which implementation handles `True` if only `int` and `object` are registered?"]),
        ],
        checks=[
            predict("""
                from functools import reduce
                print(reduce(lambda a, b: a * 10 + b, [1, 2, 3], 0))
            """, ["123", "6", "60", "321"], 0,
                    "Folds left: ((0*10+1)*10+2)*10+3 = 123."),
            predict("""
                from functools import lru_cache
                @lru_cache
                def f(x):
                    print("run", x)
                    return x
                f(1); f(1); f(x=1)
                print(f.cache_info().hits)
            """, ["run 1\nrun 1\n1", "run 1\n2", "run 1\nrun 1\nrun 1\n0", "run 1\n1"], 0,
                    "`f(1)` and `f(x=1)` produce different cache keys, so the keyword call misses and runs again; only the second `f(1)` hits."),
            predict("""
                from operator import itemgetter
                data = [("b", 2), ("a", 2), ("c", 1)]
                print(sorted(data, key=itemgetter(1, 0)))
            """, ["[('c', 1), ('a', 2), ('b', 2)]", "[('c', 1), ('b', 2), ('a', 2)]", "[('a', 2), ('b', 2), ('c', 1)]", "Error: TypeError"], 0,
                    "`itemgetter(1, 0)` returns `(number, letter)` tuples, so it sorts by number, then letter."),
            review("An AI wrote this to speed up a repository class. What's wrong?",
                   "from functools import lru_cache\n\nclass UserRepo:\n    def __init__(self, db):\n        self.db = db\n\n    @lru_cache(maxsize=None)\n    def get(self, user_id):\n        return self.db.fetch_user(user_id)",
                   ["Line 7: the class-level cache holds every `self` forever and returns stale users after updates",
                    "Line 8: methods can't be decorated",
                    "Line 7: `maxsize=None` is invalid",
                    "Nothing is wrong"], 0,
                   "The cache lives on the function, keyed by `(self, user_id)`, so repo instances and their DB handles are never freed, and nothing invalidates entries when data changes. Use a bounded, per-instance cache with explicit invalidation."),
        ],
        docs="https://docs.python.org/3/library/functools.html",
    ),
]

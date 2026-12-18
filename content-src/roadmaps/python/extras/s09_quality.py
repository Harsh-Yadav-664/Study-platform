from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "qa-type-hints": {
        "hook": hook(
            picture="Type hints are labels on warehouse shelves: 'glass only', 'books only'. The shelves don't stop anyone putting a brick on the glass shelf. An inspector (mypy) walks the aisles before opening day and lists every mismatch. Once the warehouse is running, Python itself never reads the labels.",
            remember="Hints are checked by tools like mypy before the code runs, never by Python while it runs.",
        ),
        "checks": [
            scenario(
                "A team adds hints to most of a 40-file billing project, and `mypy` reports 0 errors. Yet a `None` crash inside `send_invoice` keeps reaching production. `send_invoice` and its helpers have no annotations at all. Why didn't mypy catch it?",
                ["mypy only checks files that import `typing`",
                 "By default mypy skips the bodies of unannotated functions; annotate them or turn on `--check-untyped-defs` / `--strict`",
                 "mypy can't detect `None` errors; only tests can",
                 "The project needs `from __future__ import annotations` in every file"], 1,
                "Gradual typing means an unannotated function is treated as all `Any`, and its body isn't checked unless you ask. `None` handling is exactly what mypy is good at once it looks.",
            ),
            fill(
                "Fill the guard so mypy knows `name` is a `str` after it, and both `None` and an empty name give `?`.",
                """
                def initials(name: str | None) -> str:
                    if ____:
                        return "?"
                    return "".join(part[0] for part in name.split())
                print(initials(None), initials("Asha Rao"), initials(""))
                """,
                ["name is None", "not name", "len(name) == 0", "name"], 1,
                "`not name` catches `None` and `\"\"`, and mypy narrows `name` to `str` below it. `name is None` lets the empty string through, returning an empty result; `len(None)` raises.",
                expect="? AR ?",
            ),
            predict(
                """
                from __future__ import annotations
                def area(r: float) -> float:
                    return 3 * r * r
                print(area.__annotations__["r"], type(area.__annotations__["r"]).__name__)
                """,
                ["<class 'float'> type", "float type", "float str", "Error: NameError"], 2,
                "With the future import, annotations are stored as unevaluated strings. `typing.get_type_hints(area)` would turn them back into real types.",
            ),
        ],
    },
    "qa-typing-advanced": {
        "hook": hook(
            picture="A TypeVar is the 'same as above' box on a refund form: 'refund currency: same as the currency paid'. The form doesn't fix the currency, but whatever goes in comes back out. A Protocol is a job ad that says 'must be able to drive', not 'must have studied at one driving school': anyone with the skill qualifies.",
            remember="A TypeVar ties the output type to the input type. A Protocol checks what an object can do, not its parents.",
        ),
        "checks": [
            scenario(
                "Your checkout accepts payment providers through `class Provider(ABC)` with an abstract `charge(amount)`. Two vendor SDK classes you can't edit already have a matching `charge` method but don't inherit from `Provider`, so mypy rejects them. What's the clean fix?",
                ["Wrap each SDK class in a subclass of both the SDK class and `Provider`",
                 "Annotate the parameter as `Any`",
                 "Replace the ABC with a `Protocol` that declares `charge(self, amount: int) -> None`",
                 "Add `# type: ignore` at each call site"], 2,
                "A Protocol is structural: any class with a matching `charge` satisfies it, no inheritance needed. `Any` and ignores switch checking off, and wrapper subclasses add code for nothing.",
            ),
            order(
                "Arrange the lines (the import comes first) for a generic helper that returns the first item of any iterable, or a default.",
                ["from collections.abc import Iterable",
                 "def first_or[T](items: Iterable[T], default: T) -> T:",
                 "    for item in items:",
                 "        return item",
                 "    return default",
                 "print(first_or((x for x in [3, 9] if x > 5), 0), first_or([], \"none\"))"],
                "The loop returns on its first item; only an empty iterable reaches `return default`. `[T]` (3.12 syntax) ties the item type to the return type, and `Iterable` accepts the generator.",
                expect="9 none",
            ),
            review(
                "mypy flags line 5 of this AI-written code. The AI suggests adding `# type: ignore`. Who is right?",
                """
                def add_placeholder(names: list[str | None]) -> None:
                    names.append(None)

                students: list[str] = ["Asha", "Ravi"]
                add_placeholder(students)
                print(students[-1].upper())
                """,
                ["mypy: `list` is invariant, because the function may put `None` into a `list[str]`, and line 6 then crashes",
                 "The AI: `str` is a subtype of `str | None`, so `list[str]` is a `list[str | None]`",
                 "Neither: line 1 must say `Optional[str]` for mypy to accept it",
                 "The AI: hints aren't enforced at runtime, so the error doesn't matter"], 0,
                "A mutable list can be written to, so accepting `list[str]` as `list[str | None]` would let `None` sneak in. Use `Sequence[str | None]` for a read-only parameter; this function writes, so the error is real.",
            ),
        ],
    },
    "qa-pytest": {
        "hook": hook(
            picture="A good test is a driving test on a fixed route: same car, same road, same examiner's checklist every time. A fixture is the car the test centre hands you, cleaned fresh for each candidate, unless the centre deliberately shares one car all day. An assert is a tick box that either passes or says exactly what failed.",
            remember="Arrange, act, assert. Every test gets fresh state, runs alone and gives the same result every run.",
        ),
        "checks": [
            scenario(
                "`test_weekend_discount` passes all week and fails every Saturday and Sunday on CI. The function under test calls `date.today()` inside. What's the best fix?",
                ["Mark the test `xfail` on weekends",
                 "Let the function take `today` as a parameter (or monkeypatch the clock) so the test controls the date",
                 "Run CI only on weekdays",
                 "Add `@pytest.mark.flaky` so it retries until it passes"], 1,
                "A test that reads the real clock isn't deterministic. Inject the date and write two tests, one weekday and one weekend. Retries and skips only hide that the result depends on the calendar.",
            ),
            fill(
                "Fill the test's parameters so pytest runs it once per row of data.",
                """
                import pytest

                @pytest.mark.parametrize("marks, expected", [(95, "A"), (60, "C"), (39, "F")])
                def test_grade(____):
                    assert grade(marks) == expected
                """,
                ["case", "*args", "marks, expected", "self, marks, expected"], 2,
                "pytest injects arguments by name, so the function must have parameters named exactly as in the argnames string. `*args` and `case` have no matching names, and `self` belongs only to methods.",
            ),
            review(
                "An AI wrote this test for a refund rule. It passes, but a reviewer says half of it never runs. Which half?",
                """
                import pytest

                def test_refund_rejects_negative():
                    with pytest.raises(ValueError):
                        refund(order_id=7, amount=-50)
                        assert get_balance(7) == 1000
                """,
                ["Line 4: `pytest.raises` needs `match=` or it checks nothing",
                 "Line 6: the exception on line 5 leaves the `with` block, so the balance assert is dead code",
                 "Line 5: negative amounts should raise `TypeError`",
                 "Nothing is wrong"], 1,
                "Once `refund` raises, control jumps to the end of the `with`. Move the balance check after the block. `match=` is optional and only narrows the message.",
            ),
        ],
    },
    "qa-mocking": {
        "hook": hook(
            picture="A mock is a stunt double. For the risky scene (charging a card, calling an API, waiting till tomorrow) the double stands in, does exactly the moves you scripted, and the crew writes down every move so you can check later. But the double has to stand where the camera points: in the module that uses the name.",
            remember="Patch the name where it's looked up. Script it with return_value or side_effect, then assert the calls.",
        ),
        "checks": [
            scenario(
                "Your weather-widget test mocks the HTTP response with a plain `Mock()` and passes. In production the code crashes with `AttributeError: 'Response' object has no attribute 'jsn'`. Why did the test miss it?",
                ["`Mock` raises only on attributes that start with `j`",
                 "The test should have used `MagicMock`",
                 "The response needed a `return_value` set",
                 "A plain `Mock` invents any attribute you touch, typos included; build it with `spec=`/`create_autospec` so unknown names raise"], 3,
                "A plain Mock happily returns a child mock for `resp.jsn()`. With a spec, the mock only has the real object's attributes. `MagicMock` adds magic methods but invents attributes the same way.",
            ),
            order(
                "Arrange the lines to test a retry: the first charge times out, the retry succeeds.",
                ["from unittest.mock import Mock",
                 "gateway = Mock()",
                 "gateway.charge.side_effect = [TimeoutError(\"slow\"), {\"status\": \"ok\"}]",
                 "try:",
                 "    result = gateway.charge(499)",
                 "except TimeoutError:",
                 "    result = gateway.charge(amount=499)",
                 "print(result[\"status\"], gateway.charge.call_count, gateway.charge.call_args)"],
                "A list `side_effect` serves one item per call and raises exceptions in it. The first call raises, the retry in `except` gets the dict, and `call_args` shows the last call.",
                expect="ok 2 call(amount=499)",
            ),
            review(
                "An AI wrote this checkout test. It fails with 'charge_card was never called', yet checkout clearly charges the card. What's wrong?",
                """
                from unittest.mock import patch

                @patch("shop.send_email")
                @patch("shop.charge_card")
                def test_checkout(mock_email, mock_charge):
                    shop.checkout(cart_id=3)
                    mock_charge.assert_called_once()
                """,
                ["Line 3: `send_email` should be patched in its own module, not `shop`",
                 "Line 7: `assert_called_once` doesn't exist",
                 "Lines 3-5: decorators apply bottom-up, so the first argument is the `charge_card` mock; the names are swapped",
                 "Line 6: patched functions only record calls inside a `with` block"], 2,
                "The decorator nearest the function passes the first mock argument. `mock_charge` actually holds the `send_email` mock. Patching `shop.*` is right if `shop` imported those names.",
            ),
        ],
    },
    "qa-debug-profile": {
        "hook": hook(
            picture="Debugging is detective work: the traceback is the witness statement, read from the last line (what happened) up to the first (how it got there). Profiling is the dashcam: before you blame the slow driver, watch the footage and see where the minutes actually went.",
            remember="Read tracebacks from the bottom. Measure with a profiler or timeit before changing code for speed.",
        ),
        "checks": [
            scenario(
                "A `/report` endpoint takes 9 seconds. A teammate wants to rewrite the JSON encoding in Rust because 'JSON is always the slow part'. What should come first?",
                ["Rewrite it; JSON encoding is the usual bottleneck",
                 "Add `print(time.time())` at random lines and compare",
                 "Cache the whole response for every user",
                 "Profile one real request with cProfile or py-spy and look at where the cumulative time goes"], 3,
                "Guesses about bottlenecks are usually wrong; the time often hides in a database query or a loop doing repeated work. A profile shows it before anything gets rewritten. Caching may help later, once you know what's slow.",
            ),
            fill(
                "Time a block for a benchmark. Both readings must come from the same high-resolution clock. Fill the blank so this prints `4999950000 True float`.",
                """
                import time
                start = time.____()
                total = sum(range(100_000))
                elapsed = time.perf_counter() - start
                print(total, elapsed >= 0, type(elapsed).__name__)
                """,
                ["time", "perf_counter_ns", "sleep", "perf_counter"], 3,
                "`perf_counter` values only mean something relative to each other, so both ends must use it. Subtracting a perf_counter reading from `time.time()` or from nanoseconds mixes different clocks and units.",
                expect="4999950000 True float",
            ),
            predict(
                """
                try:
                    try:
                        int("12a")
                    except ValueError:
                        raise KeyError("roll") from None
                except KeyError as e:
                    print(e.__cause__, e.__context__ is not None, e.__suppress_context__)
                """,
                ["None True True", "None False True", "None True False", "12a True True"], 0,
                "`from None` sets no cause and hides the context in the traceback, but `__context__` still records the ValueError for anyone who looks. That's why a debugger can still find it.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.
from lib import fill, order, predict, scenario  # noqa: E402

_MORE = {
    "qa-type-hints": [
        scenario(
            "An analytics helper is typed `def track(event: Any) -> None` and inside does `event.lenght`. mypy says nothing, and it crashes in production. A reviewer suggests `event: object` instead. Why does that help?",
            ["With `object`, mypy only allows what every object supports, so `event.lenght` is flagged. `Any` switches checking off completely",
             "`object` makes Python check the type at runtime",
             "`Any` and `object` mean the same thing to mypy",
             "`object` lets mypy guess the type from the callers"], 0,
            """
            `Any` says 'trust me, anything goes', so mypy stops checking. `object` says 'this could be anything, so prove what it is before using it', which forces an `isinstance` check before you touch special attributes. Neither changes what happens at runtime.
            """,
        ),
        scenario(
            "A helper is typed `def active_users() -> Iterable[str]` but actually returns a list. Callers want `len(users)` and `users[0]`, and mypy rejects both. What's the cleanest fix?",
            ["Return the concrete type you really give back: `-> list[str]`. Accept broad types as parameters, return specific ones",
             "Add `# type: ignore` on every caller",
             "Keep `Iterable[str]` and have callers wrap it in `list()` each time",
             "Change the return type to `Any`"], 0,
            """
            A broad parameter type helps callers, since they can pass more things. A broad return type hurts them, because they can only use what the broad type promises. Saying `list[str]` tells callers exactly what they can do with it.
            """,
        ),
        predict(
            """
            from typing import get_type_hints

            def fare(km: "int") -> "float":
                return km * 1.5

            print(type(fare.__annotations__["km"]).__name__, get_type_hints(fare)["km"])
            """,
            ["str <class 'int'>", "type <class 'int'>", "str str", "Error: NameError"], 0,
            """
            Quoted annotations stay as plain strings in `__annotations__`, so their type is `str`. `typing.get_type_hints` evaluates them into real objects, which is what tools like Pydantic and dataclass helpers do. That's why forward references in quotes work.
            """,
        ),
        fill(
            "Python 3.12 added the `type` statement for aliases. Fill the blank so this prints what the alias stands for: `dict[str, int]`.",
            """
            type Marks = dict[str, int]
            print(Marks.____)
            """,
            ["__value__", "__name__", "__class__", "__module__"], 0,
            """
            `type Marks = ...` creates a `TypeAliasType` object, and its target is stored lazily in `__value__`. `__name__` is just `Marks`. Because it's lazy, the alias can refer to names defined later in the file.
            """,
            expect="dict[str, int]",
        ),
    ],
    "qa-typing-advanced": [
        scenario(
            "A deploy script has `def deploy(env: str)`. Someone calls `deploy(\"prod \")` with a trailing space, and it quietly deploys nowhere. How can typing catch this before it runs?",
            ["Type it as `env: Literal[\"dev\", \"staging\", \"prod\"]`, so mypy rejects any other string",
             "Use `env: Final[str]`",
             "Use `env: Annotated[str, \"prod\"]`",
             "Type hints can't help with string values"], 0,
            """
            `Literal` lists the exact allowed values, so a typo or stray space is a type error. `Final` means 'don't reassign', and `Annotated` attaches extra info that mypy ignores. Still validate at runtime if the value comes from users.
            """,
        ),
        scenario(
            "In a food delivery codebase, `assign(order_id: int, rider_id: int)` was called as `assign(rider.id, order.id)` and riders got wrong orders. Both IDs are plain ints. What typing tool would have caught the swap?",
            ["`NewType`: `OrderId = NewType(\"OrderId\", int)` and `RiderId = NewType(\"RiderId\", int)`, so mypy treats them as different types at no runtime cost",
             "A `TypeVar` bound to `int`",
             "`Literal[int]`",
             "`Annotated[int, \"order\"]`, which mypy checks"], 0,
            """
            `NewType` makes mypy treat the IDs as different types, so passing a rider ID where an order ID is expected is an error. At runtime they're still plain ints. A `TypeVar` would accept both, and mypy ignores `Annotated` extras.
            """,
        ),
        predict(
            """
            from typing import NewType
            UserId = NewType("UserId", int)
            u = UserId(42)
            print(type(u).__name__, u + 1)
            """,
            ["int 43", "UserId 43", "UserId UserId(43)", "Error: TypeError"], 0,
            """
            `NewType` exists only for the type checker. At runtime `UserId(42)` just returns the int 42, so its type is `int` and maths works as usual. Zero cost, but also zero runtime checking.
            """,
        ),
        fill(
            "Every ticket class must be handled. Fill the `else` branch so mypy flags a missing class at check time, and an unknown class fails loudly at runtime. It should print `unknown class`.",
            """
            from typing import Literal, assert_never

            def fare(cls: Literal["SL", "3A"]) -> int:
                if cls == "SL":
                    return 500
                elif cls == "3A":
                    return 1300
                else:
                    ____

            try:
                print(fare("SL"), fare("1A"))
            except AssertionError:
                print("unknown class")
            """,
            ["assert_never(cls)", "return 0", "pass", "raise NotImplemented"], 0,
            """
            In the `else`, mypy has narrowed `cls` to `Never`. If someone adds `"2A"` to the Literal and forgets a branch, `assert_never` becomes a type error; at runtime it raises `AssertionError`. `raise NotImplemented` is a trap: that's a value, not an exception, so it raises `TypeError`.
            """,
            expect="unknown class",
        ),
    ],
    "qa-pytest": [
        scenario(
            "The refund function checks `assert amount > 0, \"bad amount\"`. Tests pass. In production the service runs with `python -O`, and negative refunds start going through. Why?",
            ["`-O` removes every `assert` statement. Use `if amount <= 0: raise ValueError(...)` for checks that must always run",
             "`-O` turns assertion errors into warnings",
             "Asserts only run inside pytest",
             "The message string makes the assert always true"], 0,
            """
            Asserts are for things that should never happen in your own code, and Python is allowed to strip them with `-O`. Input checks need a real `if` and `raise`. The message string is fine here; the tuple trap is `assert (cond, msg)` with brackets.
            """,
        ),
        scenario(
            "`test_price_in_usd` sets `os.environ[\"CURRENCY\"] = \"USD\"`. Every test passes alone, but when the whole suite runs, `test_price_in_inr` fails. What's the fix?",
            ["Use pytest's `monkeypatch.setenv(\"CURRENCY\", \"USD\")`, which undoes the change after the test, so tests stay isolated",
             "Run the tests in alphabetical order",
             "Add `time.sleep` between the tests",
             "Mark the INR test `xfail`"], 0,
            """
            The first test changed global state and never put it back, so later tests ran in the wrong currency. `monkeypatch` records the change and restores it when the test ends. Relying on order or hiding the failure leaves the leak in place.
            """,
        ),
        predict(
            """
            import unittest

            class T(unittest.TestCase):
                def runTest(self):
                    self.assertTrue(0.1 + 0.2, 0.3)
                    print("passed")

            T().runTest()
            """,
            ["passed", "Error: AssertionError", "Error: TypeError", "(nothing)"], 0,
            """
            `assertTrue(x, msg)` only checks that `x` is truthy; the second argument is the failure message. `0.30000000000000004` is truthy, so it passes and tests nothing. The right call is `assertAlmostEqual(0.1 + 0.2, 0.3)`, or `pytest.approx`.
            """,
        ),
        order(
            "A coupon `SAVE50` works only on orders of ₹200 or more. Arrange a test of the edge case (arrange, act, assert) and run it. It should print `ok`.",
            ["def apply_coupon(total, code):",
             '    return total - 50 if code == "SAVE50" and total >= 200 else total',
             "def test_coupon_needs_min_order():",
             "    cart_total = 199",
             '    result = apply_coupon(cart_total, "SAVE50")',
             "    assert result == 199",
             "test_coupon_needs_min_order()",
             'print("ok")'],
            """
            Good tests sit right at the boundary: 199 must not get the discount, which catches a `>` vs `>=` mix-up. Arrange the data, act once, then assert. Testing only 500 would pass even with the wrong comparison.
            """,
            expect="ok",
        ),
    ],
    "qa-mocking": [
        predict(
            """
            from unittest.mock import Mock
            m = Mock()
            try:
                m.assert_caled_once()
            except AttributeError:
                print("caught typo")
            """,
            ["caught typo", "(nothing)", "Error: AssertionError", "Error: TypeError"], 0,
            """
            A Mock makes up any attribute you touch, so a misspelled assert used to pass silently. Python now refuses names that start like `assert` but aren't real assert methods, and raises `AttributeError`. Using `autospec` catches other typos too.
            """,
        ),
        predict(
            """
            from unittest.mock import Mock, MagicMock
            print(len(MagicMock()))
            print(len(Mock()))
            """,
            ["0\nError: TypeError", "0\n0", "Error: TypeError", "1\nError: TypeError"], 0,
            """
            `MagicMock` sets up the special methods like `__len__` (which returns 0), `__iter__` and `__enter__`. A plain `Mock` doesn't, so `len()` raises `TypeError`. That's why patching a context manager or something you loop over needs a MagicMock.
            """,
        ),
        scenario(
            "You test a service whose HTTP client is async. You set `client = Mock()` and `client.get.return_value = {\"ok\": True}`. The test crashes: `TypeError: object Mock can't be used in 'await' expression`. What's the fix?",
            ["Use `AsyncMock` for the async method, so calling it returns something you can await that gives the `return_value`",
             "Wrap the call in `asyncio.run` inside the code",
             "Use `MagicMock`, which supports `await`",
             "Remove `await` from the code under test"], 0,
            """
            Calling an async method gives an awaitable, and a plain Mock returns a plain value. `AsyncMock` returns an awaitable whose result is your `return_value`. `patch` picks `AsyncMock` automatically when the real target is `async def`.
            """,
        ),
        scenario(
            "A test for `calculate_bill(order)` patches `apply_discount`, `add_tax` and `round_total`, all functions inside the same module, and asserts each was called. Someone breaks the tax maths and the test still passes. What's the lesson?",
            ["Over-mocking: mock only the edges (network, disk, time, randomness) and check real outputs, so the logic under test actually runs",
             "Use `autospec=True` on each patch",
             "Add `assert_called_once_with` to every mock",
             "Mock `calculate_bill` too, for full isolation"], 0,
            """
            When everything inside is mocked, the test only checks that some functions were called, not that the bill is right. Let the real logic run and assert the final amount. Stricter call checks just pin down the internals, so tests break on harmless refactors.
            """,
        ),
        fill(
            "Fill the blank so the mock acts like a currency lookup and this prints `173`.",
            """
            from unittest.mock import Mock
            rates = Mock(____=lambda cur: {"USD": 83, "EUR": 90}[cur])
            print(rates("USD") + rates("EUR"))
            """,
            ["side_effect", "return_value", "spec", "name"], 0,
            """
            When `side_effect` is a function, the mock calls it with the same arguments and returns its result, so it can answer differently per input. `return_value` would hand back the lambda itself, and adding two lambdas fails.
            """,
            expect="173",
        ),
    ],
    "qa-debug-profile": [
        predict(
            """
            try:
                try:
                    1 / 0
                except ZeroDivisionError:
                    raise ValueError("bad fare")
            except ValueError as e:
                print(type(e.__context__).__name__, e.__cause__)
            """,
            ["ZeroDivisionError None", "None ZeroDivisionError", "ZeroDivisionError ZeroDivisionError", "NoneType None"], 0,
            """
            Raising inside an `except` block chains the errors on its own: the original goes in `__context__`, and the traceback says 'During handling of the above exception'. `__cause__` is set only by `raise ... from e`, which reads 'The above exception was the direct cause'.
            """,
        ),
        scenario(
            "A background worker's memory grows from 300 MB to 6 GB over a day, then it's killed. There's no obvious leak in the code review. What's a good first step to find it?",
            ["Use `tracemalloc`: take a snapshot, let it run, take another, and `compare_to` to see which lines allocated the growth",
             "Call `gc.collect()` every second",
             "Check `sys.getsizeof` on a few big objects",
             "Restart the worker every hour and move on"], 0,
            """
            `tracemalloc` records where memory was allocated, so comparing two snapshots points at the exact lines that keep growing, often a cache or list that never shrinks. `getsizeof` is shallow and misses contents. Forcing GC won't free things that are still referenced.
            """,
        ),
        scenario(
            "A live web worker is stuck at 100% CPU in production. You can't restart it or add print statements. How do you see what it's doing right now?",
            ["Attach a sampling profiler like `py-spy dump --pid` (or `py-spy top`), which reads the stack from outside without stopping the process",
             "Run `cProfile` on the stuck process",
             "Add `breakpoint()` to the code and wait",
             "Read the last traceback in the logs"], 0,
            """
            `py-spy` attaches to a running process from outside and shows the current Python stack, safely, in production. `cProfile` must be started with the program, and new `breakpoint()` lines need a restart. A stuck loop hasn't raised, so there's no traceback yet.
            """,
        ),
        fill(
            "Read a traceback bottom-up: the last frame is where it actually broke. Fill the index so this prints `parse`.",
            """
            import traceback

            def parse(row):
                return int(row)

            def load(rows):
                return [parse(r) for r in rows]

            try:
                load(["1", "x"])
            except ValueError as e:
                frames = traceback.extract_tb(e.__traceback__)
                print(frames[____].name)
            """,
            ["-1", "0", "1"], 0,
            """
            Frames go from the outermost call to the innermost. The last one, `-1`, is the line that raised: `int(row)` inside `parse`. Index 0 is the top-level script and 1 is `load`, which only passed the bad row along.
            """,
            expect="parse",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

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

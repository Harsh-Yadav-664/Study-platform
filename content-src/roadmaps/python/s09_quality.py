from lib import card, concept, md, predict, review, topic

STAGE = {"no": 9, "id": "quality", "title": "Typing, testing and debugging", "goal": "Write code you can trust and change safely."}

TOPICS = [
    topic(
        "qa-type-hints", "Type hints and checking them with mypy", "interview", 2, 5, 22,
        covers=[
            "annotation syntax for variables, parameters and returns",
            "hints are not enforced at runtime",
            "built-in generics: list[int], dict[str, int], tuple[int, ...]",
            "X | None and Optional, unions with |",
            "Any vs object",
            "Callable and collections.abc types (Iterable, Sequence, Mapping)",
            "accept abstract, return concrete",
            "running mypy, strict mode, reveal_type",
            "gradual typing: unannotated functions are not checked by default",
            "type: ignore and cast",
            "__annotations__ and typing.get_type_hints",
            "forward references and from __future__ import annotations",
            "the type statement for aliases (3.12)",
        ],
        brief=md("""
            - Syntax: `def greet(name: str, times: int = 1) -> str:` and `count: int = 0`.
            - Python **ignores hints at runtime**; a checker like **mypy** or pyright reads them. `greet(5)` still runs.
            - Use built-in generics: `list[int]`, `dict[str, float]`, `tuple[int, ...]`, `set[str]`.
            - `int | None` (3.10+) is the same as `Optional[int]`. `str | bytes` is a union.
            - `Any` switches checking off; `object` accepts anything but allows only `object` operations.
            - Parameters: accept broad types from `collections.abc` (`Iterable`, `Sequence`, `Mapping`, `Callable[[int], str]`). Returns: be concrete.
            - `mypy app.py`; `mypy --strict` also flags unannotated code. `reveal_type(x)` prints what mypy inferred.
            - Escape hatches: `cast(T, x)` and `# type: ignore[code]`, both unchecked promises.
            - 3.12 aliases: `type Vector = list[float]`.
            - **Trap:** mypy skips the bodies of unannotated functions by default, so "no errors" can mean "not checked".
        """),
        deep=md("""
            ### What hints do and don't do
            Annotations are stored metadata. The interpreter evaluates them (unless postponed) and puts them in `__annotations__`, then ignores them:

            ```python
            def double(x: int) -> int:
                return x * 2
            print(double("ab"))           # abab, no error
            print(double.__annotations__)  # {'x': <class 'int'>, 'return': <class 'int'>}
            ```

            A static checker (mypy, pyright, the one in your IDE) catches `double("ab")` before you run it. Runtime validation is a separate job for libraries like pydantic, which read the same annotations.

            ### Everyday vocabulary
            ```python
            from collections.abc import Callable, Iterable, Mapping

            def total(prices: Mapping[str, float], skus: Iterable[str]) -> float: ...
            def retry(fn: Callable[[], bytes], tries: int = 3) -> bytes | None: ...
            pair: tuple[str, int] = ("a", 1)
            row: tuple[int, ...] = (1, 2, 3)     # any length
            ```
            - Since 3.9, use `list[int]` rather than `typing.List`. Since 3.10, `X | Y` rather than `Union`.
            - Accept the most general type that works (`Iterable` so callers can pass a list, set or generator), return the specific one (`list[str]`) so callers get its full API.
            - `Sequence` is read-only and covariant, so a `list[bool]` is accepted where `Sequence[int]` is expected; `list[int]` is invariant and would reject it.

            ### Optional and narrowing
            `X | None` means you must handle `None` before using it. mypy narrows the type after a check:

            ```python
            def length(s: str | None) -> int:
                if s is None:
                    return 0
                return len(s)    # s is str here
            ```
            `isinstance`, `is None`, truthiness and early returns all narrow. Writing `s.upper()` without the check is a mypy error, which is the whole point: it catches the `AttributeError: 'NoneType'` class of bugs.

            ### Any vs object
            `Any` is compatible with everything in both directions and silences errors; it spreads quietly. `object` is the top type: anything can be passed, but you can only do what every object supports until you narrow it. Prefer `object` for "truly anything".

            ### Running mypy
            - `mypy src/` checks a package; configure in `pyproject.toml` under `[tool.mypy]`.
            - By default, functions without any annotations aren't checked inside. `--strict` (or `disallow_untyped_defs`, `check_untyped_defs`) closes that gap.
            - `reveal_type(expr)` makes mypy print the inferred type. Since 3.11 `typing.reveal_type` also works at runtime, printing the runtime type to stderr.
            - Third-party packages need inline hints (`py.typed`) or stub packages like `types-requests`.
            - `# type: ignore[arg-type]` silences one error code on one line; `cast(int, x)` tells the checker to trust you. Both are unchecked, so keep them rare.

            ### Forward references and aliases
            A class can't name itself in its own body before it exists. Quote it (`-> "Node"`), use `typing.Self` for methods returning their own class (3.11), or add `from __future__ import annotations` to keep all annotations as strings. Use `typing.get_type_hints(obj)` to resolve them. (3.14 evaluates annotations lazily by default, PEP 649.)

            Python 3.12 added the `type` statement for aliases, lazily evaluated and allowed to be generic:
            ```python
            type JSON = dict[str, "JSON"] | list["JSON"] | str | int | float | bool | None
            type Pair[T] = tuple[T, T]
            ```

            Use it when: code is shared, long-lived or refactored often; hints turn a class of runtime crashes into editor squiggles.
        """),
        interview=[
            card("Does Python enforce type hints at runtime?",
                 "No. Hints are stored in `__annotations__` and ignored by the interpreter. Static checkers like mypy or pyright use them; runtime validation needs a library such as pydantic.",
                 twists=["`def f(x: int): return x` — what does `f('hi')` return?"], trap=True),
            card("`Any` vs `object`?",
                 "`Any` disables checking: every operation is allowed and it's assignable to every type. `object` accepts every value but only allows operations defined on `object` until you narrow it.",
                 twists=["Which one would let `x.foo()` pass mypy without a check?"]),
            card("Why type a parameter as `Iterable[str]` instead of `list[str]`?",
                 "It accepts any iterable (lists, tuples, sets, generators) and documents that you only loop over it. Return concrete types so callers get the full API.",
                 twists=["A function takes `list[int]` and you pass `list[bool]`. Why does mypy complain, and what type fixes it?"]),
            card("Your mypy run is clean but the code has obvious type bugs. Why?",
                 "mypy doesn't check inside functions with no annotations by default, and `Any` (from untyped libraries or `cast`) silences errors. Use `--strict` or `check_untyped_defs`, and add stubs.",
                 twists=[]),
            card("How do you annotate a method that returns an instance of its own class?",
                 "Use `typing.Self` (3.11+), so subclasses get the right type. Before that, a quoted forward reference or a bound `TypeVar`.",
                 twists=["Why is `-> \"Shape\"` subtly wrong for `Circle.scaled()`?"]),
        ],
        checks=[
            predict("""
                def add(a: int, b: int) -> int:
                    return a + b
                print(add("4", "2"))
            """, ["42", "6", "Error: TypeError", "None"], 0,
                    "Hints aren't enforced at runtime, so the strings are concatenated. mypy would flag the call."),
            predict("""
                def f(x: "int | None" = None) -> list[int]:
                    return []
                print(sorted(f.__annotations__))
            """, ["['return', 'x']", "['x']", "['x', 'return']", "[]"], 0,
                    "Annotations live in a dict that includes `'return'`; sorted alphabetically it's `return`, `x`."),
            review("An AI wrote this typed helper. mypy reports no error. What's wrong?",
                   "def first_word(text: str | None) -> str:\n    words = text.split()  # type: ignore\n    return words[0]",
                   ["Lines 2-3: the ignore hides the None case, and empty text raises IndexError",
                    "Line 1: `str | None` needs `Optional`",
                    "Line 3: should return `words[1]`",
                    "Nothing is wrong"], 0,
                   "`# type: ignore` silenced the exact bug mypy found: `None.split()` fails at runtime. `''.split()` is `[]`, so `[0]` also fails. Handle both and return `str | None` or raise."),
            concept("Which parameter type lets callers pass a list, tuple or generator of strings?",
                    ["`Iterable[str]`", "`list[str]`", "`Sequence[str]`", "`tuple[str, ...]`"], 0,
                    "Only `Iterable` covers generators; `Sequence` requires indexing and `len`."),
        ],
        docs="https://docs.python.org/3/library/typing.html",
    ),
    topic(
        "qa-typing-advanced", "Generics, TypeVar, Protocol, TypedDict, Literal and overload", "mastery", 1, 7, 32,
        covers=[
            "TypeVar: linking input and output types",
            "bounds and constraints",
            "3.12 type parameter syntax: def f[T](x: T) -> T, class Box[T], [T: bound], [T: (A, B)]",
            "generic type aliases with the type statement",
            "generic classes (Generic[T] and class Box[T]), 3.13 type parameter defaults",
            "variance: invariant list, covariant Sequence, contravariant Callable parameters",
            "Protocol for structural typing, runtime_checkable limits",
            "TypedDict, total, Required/NotRequired, ReadOnly; runtime is a plain dict",
            "Literal and Final",
            "@overload signatures and the implementation",
            "ParamSpec and Concatenate for typing decorators",
            "NewType, TypeGuard/TypeIs, Never and assert_never",
            "Self and Annotated",
        ],
        brief=md("""
            - A **type variable** ties types together: `def first[T](xs: list[T]) -> T` returns whatever element type it got (3.12 syntax).
            - Pre-3.12 spelling: `T = TypeVar("T")` at module level. Bound: `[T: Hashable]`; constraints: `[S: (str, bytes)]`.
            - Generic class: `class Stack[T]:`; generic alias: `type Pair[T] = tuple[T, T]`.
            - `list` is **invariant**: `list[bool]` isn't a `list[int]`. Read-only `Sequence` is covariant.
            - `Protocol` = structural typing: any class with the right methods matches, no inheritance needed.
            - `TypedDict` types dict keys; it's a plain `dict` at runtime. `NotRequired[...]` marks optional keys.
            - `Literal["r", "w"]` restricts to exact values; `Final` forbids reassignment.
            - `@overload` declares several call signatures, followed by one untyped implementation.
            - `ParamSpec` (`[**P, R]`) keeps a decorated function's signature.
            - `NewType`, `TypeIs` (3.13), `Never`/`assert_never` for exhaustive matches.
            - **Trap:** `@runtime_checkable` `isinstance` checks only that the attributes exist, not their signatures or types.
        """),
        deep=md("""
            ### Type variables and the 3.12 syntax
            `def first(xs: list) -> object` loses information. A type variable keeps it:

            ```python
            from collections.abc import Sequence, Hashable

            def first[T](xs: Sequence[T]) -> T:      # 3.12+
                return xs[0]

            def dedupe[K: Hashable](items: list[K]) -> list[K]:      # bound
                return list(dict.fromkeys(items))

            def concat[S: (str, bytes)](a: S, b: S) -> S:          # constraints
                return a + b
            ```
            `first([1, 2])` is `int` to the checker. A **bound** allows `K` to be any subtype of `Hashable`. **Constraints** pick exactly one of the listed types, so `concat("a", b"b")` is an error.

            The old spelling still works and is common in existing code:
            ```python
            from typing import TypeVar, Generic
            T = TypeVar("T")
            class Stack(Generic[T]): ...
            ```
            The new syntax scopes `T` to the function or class, infers variance, and needs no import. Python 3.13 added defaults: `class Box[T = int]`.

            ### Generic classes and aliases
            ```python
            class Stack[T]:
                def __init__(self) -> None:
                    self._items: list[T] = []
                def push(self, item: T) -> None:
                    self._items.append(item)
                def pop(self) -> T:
                    return self._items.pop()

            s = Stack[int]()
            s.push("x")       # mypy: incompatible type "str"
            type Pair[T] = tuple[T, T]
            ```

            ### Variance
            - **Invariant** (`list[T]`, `dict[K, V]`): a `list[bool]` isn't a `list[int]`, because the callee could append a plain `int` to your bool list.
            - **Covariant** (`Sequence[T]`, `tuple`, `frozenset`, return types): read-only, so subtypes are safe.
            - **Contravariant** (`Callable` parameters): a `Callable[[object], None]` can stand in for `Callable[[int], None]`.

            ### Protocol
            Duck typing, checked statically:
            ```python
            from typing import Protocol
            class SupportsClose(Protocol):
                def close(self) -> None: ...

            def shutdown(things: list[SupportsClose]) -> None:
                for t in things: t.close()
            ```
            Files, sockets and your own classes all match without inheriting. `@runtime_checkable` enables `isinstance`, but it only checks that the names exist.

            ### TypedDict, Literal, Final
            ```python
            from typing import TypedDict, NotRequired, Literal, Final
            class Movie(TypedDict):
                title: str
                year: NotRequired[int]
            type Mode = Literal["r", "w", "a"]
            MAX_RETRIES: Final = 3
            ```
            `TypedDict` suits JSON-shaped data: the checker validates keys and value types, but at runtime it's an ordinary dict with no validation. `total=False` makes every key optional; `Required[...]` flips one back; `ReadOnly` (3.13) forbids writes.

            ### overload
            ```python
            from typing import overload
            @overload
            def parse(x: str) -> int: ...
            @overload
            def parse(x: bytes) -> bytes: ...
            def parse(x):
                return int(x) if isinstance(x, str) else x
            ```
            Callers see only the overloads; the final implementation is what runs. Use it when the return type depends on the argument type or a `Literal` flag, like `open(mode="rb")` returning a binary file.

            ### Decorators with ParamSpec
            ```python
            from collections.abc import Callable
            def logged[**P, R](fn: Callable[P, R]) -> Callable[P, R]:
                def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
                    return fn(*args, **kwargs)
                return wrapper
            ```
            Without `ParamSpec` the wrapper erases argument checking. `Concatenate` adds or removes leading parameters.

            ### Smaller tools
            - `UserId = NewType("UserId", int)`: a distinct type to the checker, a plain `int` at runtime.
            - `TypeIs[str]` (3.13) / `TypeGuard[str]` as a return type mark user-defined narrowing functions.
            - `assert_never(x)` in a `match` default makes the checker flag unhandled enum or literal cases.
            - `Self` for fluent methods and alternative constructors; `Annotated[int, "meta"]` attaches metadata that libraries like pydantic and FastAPI read.

            Use it when: writing libraries, shared utilities, decorators or data-heavy code where the checker should catch mismatches for you.
        """),
        interview=[
            card("What problem does a `TypeVar` solve?",
                 "It links types across a signature, so the checker knows `first(list_of_str)` returns `str`. In 3.12+ write `def first[T](xs: Sequence[T]) -> T` with no import.",
                 twists=["How is `def f(x: object) -> object` weaker than `def f[T](x: T) -> T`?"]),
            card("What's the difference between a bound and constraints on a type variable?",
                 "A bound (`[T: Number]`) allows any subtype of the bound. Constraints (`[T: (str, bytes)]`) allow exactly one of the listed types per call, so mixing them is an error.",
                 twists=["Which one rejects `concat('a', b'b')`?"]),
            card("Protocol vs ABC?",
                 "An ABC requires explicit inheritance or registration (nominal). A Protocol matches any class with the right methods (structural), so third-party classes fit without changes.",
                 twists=["A class has `close = 5`. Is it an instance of a `@runtime_checkable` `SupportsClose` protocol?"], trap=True),
            card("Why is `list[bool]` not accepted where `list[int]` is expected?",
                 "`list` is invariant because it's mutable: the function could append an `int` that isn't a `bool`. Use `Sequence[int]`, which is read-only and covariant.",
                 twists=["Which of `list`, `tuple`, `Sequence`, `dict` are covariant?"]),
            card("How do you type a decorator so the wrapped function keeps its signature?",
                 "Use `ParamSpec`: `def deco[**P, R](fn: Callable[P, R]) -> Callable[P, R]` and type the wrapper's `*args: P.args, **kwargs: P.kwargs`.",
                 twists=[]),
            card("Does a `TypedDict` validate data at runtime?",
                 "No. It's a plain dict at runtime; only static checkers enforce the keys and types. Use pydantic or manual checks for untrusted input.",
                 twists=["`Movie(title='x', rating=5)` with no `rating` key declared: what happens when it runs?"], trap=True),
        ],
        checks=[
            predict("""
                from typing import Protocol, runtime_checkable
                @runtime_checkable
                class Closer(Protocol):
                    def close(self) -> None: ...
                class Weird:
                    close = 5
                print(isinstance(Weird(), Closer))
            """, ["True", "False", "Error: TypeError", "None"], 0,
                    "`runtime_checkable` only checks the attribute exists; it doesn't check it's callable or its signature."),
            predict("""
                from typing import TypedDict
                class Point(TypedDict):
                    x: int
                p = Point(x="1", z=3)
                print(type(p).__name__, p)
            """, ["dict {'x': '1', 'z': 3}", "Point {'x': '1', 'z': 3}", "Error: TypeError", "dict {'x': 1}"], 0,
                    "A TypedDict call builds a plain dict with no runtime validation; mypy would flag both the str and the extra key."),
            predict("""
                def pick[T: (str, bytes)](a: T) -> T:
                    return a
                print(pick.__type_params__[0].__name__, pick(3))
            """, ["T 3", "Error: TypeError", "T None", "Error: NameError"], 0,
                    "3.12 type parameters exist at runtime as `__type_params__`, but constraints are only enforced by a checker; `pick(3)` runs."),
            review("An AI typed this caching decorator. What's the problem?",
                   "from collections.abc import Callable\nfrom typing import Any\n\ndef cached(fn: Callable[..., Any]) -> Callable[..., Any]:\n    memo = {}\n    def wrapper(*args):\n        if args not in memo:\n            memo[args] = fn(*args)\n        return memo[args]\n    return wrapper",
                   ["Line 4: `...` and `Any` erase the signature, so callers of decorated functions lose all type checking",
                    "Line 5: dicts can't be used as caches",
                    "Line 6: `*args` must be annotated as a tuple",
                    "Nothing is wrong"], 0,
                   "Every decorated function becomes `(...) -> Any` to the checker. Use `def cached[**P, R](fn: Callable[P, R]) -> Callable[P, R]`. Note the wrapper also drops keyword arguments."),
        ],
        docs="https://docs.python.org/3/reference/compound_stmts.html#type-params",
    ),
    topic(
        "qa-pytest", "Testing with pytest and unittest", "interview", 3, 6, 30,
        covers=[
            "test discovery: test_*.py files, test_ functions, Test classes",
            "plain assert and pytest's assertion rewriting",
            "the assert-tuple trap and asserts stripped by -O",
            "pytest.raises with match, and pytest.warns",
            "pytest.approx for floats",
            "fixtures: injection by name, yield teardown, scopes, autouse, conftest.py",
            "built-in fixtures: tmp_path, monkeypatch, capsys, caplog",
            "parametrize, ids and parametrized fixtures",
            "markers: skip, skipif, xfail, custom marks, -m and -k",
            "useful CLI flags: -x, -q, -v, --lf, -s, --pdb",
            "unittest.TestCase, setUp/tearDown, assert methods, subTest; pytest runs them",
            "test design: arrange-act-assert, edge cases, isolation, deterministic tests",
            "coverage with pytest-cov and what it doesn't tell you",
        ],
        brief=md("""
            - pytest finds `test_*.py` files, `test_*` functions and `Test*` classes (no `__init__`).
            - Use plain `assert x == y`; pytest rewrites it to show both values on failure.
            - Exceptions: `with pytest.raises(ValueError, match="negative"):`. Floats: `assert total == pytest.approx(0.3)`.
            - **Fixtures** are functions decorated with `@pytest.fixture`, injected by parameter name. Code after `yield` is teardown. `scope="session"` shares one instance. Put shared ones in `conftest.py`.
            - Built-ins: `tmp_path`, `monkeypatch`, `capsys`, `caplog`.
            - `@pytest.mark.parametrize("a,b,out", [(1, 2, 3), (0, 0, 0)])` runs one test per row.
            - Markers: `skip`, `skipif(cond, reason=...)`, `xfail`. Select with `-k name` or `-m mark`.
            - Flags: `-x` stop on first failure, `--lf` rerun failures, `-s` show prints, `--pdb` debug on failure.
            - `unittest.TestCase` uses `setUp`/`tearDown` and `self.assertEqual`; pytest runs those too.
            - Good tests are independent, deterministic and cover edges; coverage shows what ran, not what was checked.
            - **Trap:** `assert (x == y, "msg")` asserts a non-empty tuple and always passes.
        """),
        deep=md("""
            ### The basic test
            ```python
            # test_pricing.py
            import pytest
            from pricing import apply_discount

            def test_discount_reduces_price():
                assert apply_discount(100, 0.2) == 80

            def test_negative_discount_rejected():
                with pytest.raises(ValueError, match="between 0 and 1"):
                    apply_discount(100, -0.1)
            ```
            Run `pytest -q`. On failure, assertion rewriting prints the compared values and sub-expressions, so you rarely need custom messages. `match` is a regex searched in `str(exc)`; `excinfo.value` gives the exception for more checks. `pytest.warns(DeprecationWarning)` works the same way.

            Two assert gotchas: `assert (cond, "message")` is a tuple, always truthy (Python warns); write `assert cond, "message"`. And `python -O` strips asserts, so never use `assert` for validation in production code.

            Floats: `0.1 + 0.2 == 0.3` is `False`. Use `pytest.approx(0.3)` (relative tolerance 1e-6 by default) or `math.isclose`.

            ### Fixtures
            ```python
            # conftest.py
            import pytest, sqlite3

            @pytest.fixture
            def db(tmp_path):
                conn = sqlite3.connect(tmp_path / "test.db")
                conn.execute("create table users(name text)")
                yield conn          # the test runs here
                conn.close()        # teardown, even if the test failed
            ```
            Any test that names `db` as a parameter gets a fresh connection. Fixtures can depend on other fixtures. `scope` (`function` default, `class`, `module`, `package`, `session`) controls reuse: expensive setup like a server goes in `session`, anything mutable stays `function` so tests don't leak state into each other. `autouse=True` applies a fixture without naming it; use sparingly.

            Built-ins worth knowing:
            - `tmp_path`: a unique `pathlib.Path` directory per test.
            - `monkeypatch`: `setattr`, `setenv`, `delenv`, `chdir`, all undone after the test.
            - `capsys`: `capsys.readouterr().out` captures printed output. `caplog` captures log records.

            ### Parametrize
            ```python
            @pytest.mark.parametrize("text, expected", [
                ("racecar", True),
                ("", True),
                ("ab", False),
            ], ids=["odd", "empty", "mismatch"])
            def test_is_palindrome(text, expected):
                assert is_palindrome(text) == expected
            ```
            Each row is a separate test with its own pass/fail. Stack two `parametrize` decorators to get the cross product. Fixtures can be parametrized too (`params=[...]`, read via `request.param`).

            ### Markers and selection
            `@pytest.mark.skip(reason=...)`, `@pytest.mark.skipif(sys.platform == "win32", reason=...)`, `@pytest.mark.xfail(reason="bug #12")` (expected to fail; `strict=True` makes an unexpected pass fail). Register custom marks like `slow` in `pyproject.toml` and select with `-m "not slow"`. `-k "discount and not negative"` matches test names. `-v` lists each test, `-q` trims output.

            ### unittest
            ```python
            import unittest
            class TestStack(unittest.TestCase):
                def setUp(self):
                    self.s = []
                def test_push(self):
                    self.s.append(1)
                    self.assertEqual(self.s, [1])
                def test_pop_empty(self):
                    with self.assertRaises(IndexError):
                        self.s.pop()
            ```
            Run with `python -m unittest` or simply `pytest`, which collects `TestCase` classes. `setUpClass`, `addCleanup` and `subTest` are unittest's counterparts to scoped fixtures, teardown and parametrize.

            ### Writing good tests
            - **Arrange, act, assert**, one behaviour per test, a name that states it.
            - Cover edges: empty input, one item, duplicates, boundaries, invalid types, unicode.
            - Tests must be independent and deterministic: no order dependence, no real network, inject or freeze time and randomness.
            - Test behaviour through the public API, not private details, so refactors don't break tests.
            - `pytest --cov=pkg` (pytest-cov) shows unexecuted lines. 100% coverage proves code ran, not that results were checked.

            Use it when: always. Write a failing test before fixing a bug so it can't come back.
        """),
        interview=[
            card("How do pytest fixtures work?",
                 "A fixture is a function marked `@pytest.fixture`; tests receive its value by naming it as a parameter. Code before `yield` is setup, after is teardown. Scope controls how often it's rebuilt, and `conftest.py` shares fixtures across files.",
                 twists=["A `session`-scoped fixture returns a list that one test appends to. What happens to the other tests?",
                         "How would you guarantee a temp server shuts down even when the test fails?"]),
            card("How do you test that a function raises an exception?",
                 "`with pytest.raises(ValueError, match='pattern'):` around the call; in unittest `with self.assertRaises(ValueError):`. Keep only the raising call inside the block.",
                 twists=["Why is putting three statements inside `pytest.raises` risky?"]),
            card("Why does `assert (result == expected, 'mismatch')` never fail?",
                 "The parentheses build a two-element tuple, which is always truthy. Python emits a SyntaxWarning. Write `assert result == expected, 'mismatch'`.",
                 twists=["Which interpreter flag makes every `assert` silently disappear?"], trap=True),
            card("How do you run the same test with many inputs?",
                 "`@pytest.mark.parametrize` with argument names and a list of tuples; each row runs and reports separately. In unittest, `self.subTest(...)` inside a loop.",
                 twists=[]),
            card("What does 100% code coverage guarantee?",
                 "Only that every line ran during tests. It says nothing about whether outputs were asserted, about untested input combinations or branch logic. Use branch coverage and meaningful assertions.",
                 twists=["Write a test that gets 100% line coverage of a function but checks nothing."], trap=True),
            card("pytest vs unittest?",
                 "unittest is in the standard library, class-based with `self.assert*` methods. pytest uses plain functions and `assert`, has fixtures, parametrize and a plugin ecosystem, and also runs unittest tests.",
                 twists=[]),
        ],
        checks=[
            predict("""
                assert (1 == 2, "values differ")
                print("passed")
            """, ["passed", "Error: AssertionError", "values differ\npassed", "Error: SyntaxError"], 0,
                    "The parentheses make a non-empty tuple, which is truthy, so the assert never fails (Python only warns)."),
            predict("""
                import math
                print(0.1 + 0.2 == 0.3, math.isclose(0.1 + 0.2, 0.3))
            """, ["False True", "True True", "False False", "True False"], 0,
                    "Binary floats can't store 0.1 exactly; compare with a tolerance (`math.isclose`, `pytest.approx`)."),
            review("An AI wrote these tests. What's wrong?",
                   "import pytest\n\n@pytest.fixture(scope=\"session\")\ndef cart():\n    return []\n\ndef test_add(cart):\n    cart.append(\"apple\")\n    assert len(cart) == 1\n\ndef test_starts_empty(cart):\n    assert cart == []",
                   ["Line 3: a session-scoped mutable fixture leaks state, so the tests depend on run order",
                    "Line 5: fixtures must use `yield`",
                    "Line 9: should be `assert len(cart) is 1`",
                    "Nothing is wrong"], 0,
                   "Both tests share one list, so `test_starts_empty` fails after `test_add`. Mutable fixtures should be function-scoped (the default)."),
            review("An AI wrote this test. Why is it weak?",
                   "def test_parse_date():\n    try:\n        parse_date(\"2026-13-01\")\n    except ValueError:\n        pass",
                   ["Lines 2-5: the test passes whether or not ValueError is raised",
                    "Line 3: dates can't be strings",
                    "Line 4: should catch Exception",
                    "Nothing is wrong"], 0,
                   "If `parse_date` wrongly accepts month 13, nothing fails. Use `with pytest.raises(ValueError):`."),
        ],
        docs="https://docs.pytest.org/en/stable/how-to/index.html",
    ),
    topic(
        "qa-mocking", "Mocking and patching", "interview", 2, 6, 26,
        covers=[
            "why mock: isolate from network, disk, time, randomness",
            "Mock vs MagicMock (magic methods)",
            "attributes and calls auto-created on access",
            "return_value and side_effect (exception, iterable, function)",
            "call assertions: assert_called_once_with, call_args, call_args_list, assert_not_called",
            "misspelled assert methods raise AttributeError",
            "patch where the name is looked up, not where it's defined",
            "patch as decorator and context manager, argument order",
            "patch.object and patch.dict",
            "spec, autospec and create_autospec",
            "pytest monkeypatch as a lighter alternative",
            "AsyncMock for coroutines",
            "over-mocking and dependency injection",
        ],
        brief=md("""
            - Mock the edges you don't control: HTTP calls, databases, the clock, randomness, email.
            - `Mock()` creates attributes and child mocks on access and records every call. `MagicMock` also supports `len`, `iter`, `with` and other magic methods.
            - `m.return_value = 5` fixes the result. `side_effect` raises an exception, returns items from an iterable one per call, or calls a function.
            - Verify: `m.assert_called_once_with(1, x=2)`, `m.call_args`, `m.call_args_list`, `m.assert_not_called()`.
            - **Patch where it's looked up**: if `app.py` does `from requests import get`, patch `"app.get"`, not `"requests.get"`.
            - `with patch("app.get") as fake:` or as a decorator; stacked decorators pass mocks bottom-up.
            - `patch.object(obj, "attr")`, `patch.dict(os.environ, {...})`.
            - `autospec=True` makes the mock reject attributes and calls that don't match the real object.
            - `monkeypatch` in pytest is a lighter alternative; `AsyncMock` handles `async def`.
            - **Trap:** an unspecced mock accepts any misspelled method, so tests pass against APIs that don't exist.
        """),
        deep=md("""
            ### Why and what to mock
            Unit tests should be fast and deterministic. A test that calls a real payment API is slow, flaky and may charge someone. Replace that boundary with a test double and check how your code used it. Don't mock the code under test or simple value objects; mock at the edges.

            ### Mock basics
            ```python
            from unittest.mock import Mock
            api = Mock()
            api.get_user.return_value = {"id": 1, "name": "Ana"}

            print(api.get_user(1)["name"])               # Ana
            api.get_user.assert_called_once_with(1)
            print(api.anything_else)                     # <Mock name='mock.anything_else' ...>
            ```
            Every attribute access creates and remembers a child mock, and every call is recorded in `call_args` / `call_args_list` (compare with `unittest.mock.call(...)`). That flexibility is also the risk: a mock happily accepts methods your real object doesn't have.

            `side_effect` wins over `return_value` when set:
            ```python
            fetch = Mock(side_effect=[TimeoutError, {"ok": True}])
            # first call raises TimeoutError, second returns the dict: ideal for retry logic
            ```
            A function as `side_effect` is called with the same arguments and its result returned (unless it returns `mock.DEFAULT`, which falls back to `return_value`).

            Assertion-looking typos (`assret_called`, `asert_called_once`, `assert_called_onec`) raise `AttributeError` instead of silently passing, but only for names with those prefixes. Any other misspelling just creates a new child mock.

            ### patch: where to aim
            `patch` temporarily replaces a name in a module's namespace and restores it afterwards. It must replace the name **your code looks up**:

            ```python
            # weather.py
            from requests import get
            def temp(city):
                return get(f"https://api/{city}").json()["t"]

            # test_weather.py
            from unittest.mock import patch
            import weather

            @patch("weather.get")              # not "requests.get"
            def test_temp(fake_get):
                fake_get.return_value.json.return_value = {"t": 21}
                assert weather.temp("pune") == 21
                fake_get.assert_called_once_with("https://api/pune")
            ```
            `weather` imported `get` into its own namespace, so patching `requests.get` changes a different reference. If the code did `import requests` and called `requests.get`, then patching `"requests.get"` works because the lookup happens at call time.

            Stacked decorators inject mocks bottom-up: the decorator closest to the function is the first argument. `patch.object(SomeClass, "method")` patches an attribute on an object you hold; `patch.dict("os.environ", {"MODE": "test"})` adds keys and restores the dict after.

            ### spec and autospec
            ```python
            from unittest.mock import create_autospec
            class Mailer:
                def send(self, to: str, body: str) -> bool: ...

            m = create_autospec(Mailer, instance=True)
            m.send("a@x.io")          # TypeError: missing 'body'
            m.sned("a@x.io", "hi")    # AttributeError
            ```
            `spec=` limits attributes to the real ones; `autospec=True` / `create_autospec` also checks call signatures. Use them by default for anything with a real class behind it.

            ### pytest's monkeypatch and async
            `monkeypatch.setattr(weather, "get", fake)` or `monkeypatch.setenv("TOKEN", "x")` is often simpler than `patch` and auto-undoes after the test. For coroutines, `AsyncMock` returns awaitables; `patch` picks it automatically for `async def` targets.

            ### Don't over-mock
            Tests that assert every internal call break on every refactor and can pass while the real integration is broken. Prefer:
            - passing dependencies in (a `clock` or `client` parameter), so tests hand in a simple fake;
            - in-memory fakes (a dict-backed repository) over deep `Mock` chains;
            - a few integration tests against real components (a test database, a local HTTP stub).

            Use it when: the real dependency is slow, external, non-deterministic or has side effects you can't allow in tests.
        """),
        interview=[
            card("Where should you patch: where a function is defined or where it's used?",
                 "Where it's looked up. `patch` replaces a name in a namespace; if `app` did `from requests import get`, the code uses `app.get`, so patch `'app.get'`.",
                 twists=["You patched `requests.get` but the real HTTP call still happens. Why?",
                         "Would the answer change if the module did `import requests`?"], trap=True),
            card("`return_value` vs `side_effect`?",
                 "`return_value` is a fixed result. `side_effect` can raise an exception, return successive items from an iterable, or call a function with the same arguments; when set, it takes precedence.",
                 twists=["How do you make a mock fail twice with `ConnectionError` and then succeed?"]),
            card("Mock vs MagicMock?",
                 "`MagicMock` is a `Mock` with magic methods preconfigured (`__len__`, `__iter__`, `__enter__`/`__exit__` and so on), so it works with `len()`, loops and `with`. Plain `Mock` raises `TypeError` there.",
                 twists=["What does `len(MagicMock())` return?"]),
            card("What is autospec and why use it?",
                 "`autospec=True` or `create_autospec` builds a mock from the real object, so missing attributes raise `AttributeError` and wrong call signatures raise `TypeError`. It stops tests passing against an API that doesn't exist.",
                 twists=["The real method was renamed but your mock-based test still passes. What setting would have caught it?"]),
            card("What's the downside of heavy mocking?",
                 "Tests couple to implementation details and break on refactors, and they can pass while real components disagree. Mock only boundaries, use fakes and dependency injection, and keep some integration tests.",
                 twists=[]),
        ],
        checks=[
            predict("""
                import math
                from math import sqrt
                from unittest import mock
                with mock.patch("math.sqrt", return_value=0):
                    print(math.sqrt(4), sqrt(4))
            """, ["0 2.0", "0 0", "2.0 2.0", "2.0 0"], 0,
                    "`patch` replaced the attribute on the `math` module. The name `sqrt` imported earlier still points at the original function."),
            predict("""
                from unittest.mock import Mock
                m = Mock(side_effect=[1, ValueError("boom"), 3])
                print(m())
                try:
                    m()
                except ValueError:
                    print("raised")
                print(m(), m.call_count)
            """, ["1\nraised\n3 3", "1\nraised\n3 2", "1\nError: ValueError", "1\nraised\n1 3"], 0,
                    "An iterable `side_effect` serves one item per call and raises any item that is an exception. All three calls are counted."),
            predict("""
                from unittest.mock import Mock
                m = Mock()
                m.save("a")
                print(m.save.call_count, m.load.called)
            """, ["1 False", "1 True", "0 False", "Error: AttributeError"], 0,
                    "Calls are recorded per child mock. Accessing `m.load` creates it, but it hasn't been called."),
            review("An AI wrote this test. Why does it hit the real payment API?",
                   "# billing.py\nfrom stripe_client import charge\n\ndef bill(user):\n    return charge(user.card, 500)\n\n# test_billing.py\n@patch(\"stripe_client.charge\")\ndef test_bill(fake_charge):\n    bill(user)\n    fake_charge.assert_called_once()",
                   ["Line 8: it patches `stripe_client.charge`, but `billing` already holds its own reference; patch `billing.charge`",
                    "Line 9: the mock argument must be named `mock_charge`",
                    "Line 11: `assert_called_once` doesn't exist",
                    "Nothing is wrong"], 0,
                   "`from stripe_client import charge` copied the reference into `billing`. Patching the source module leaves that name untouched."),
        ],
        docs="https://docs.python.org/3/library/unittest.mock.html",
    ),
    topic(
        "qa-debug-profile", "Debugging and profiling: pdb, timeit, cProfile and tracemalloc", "interview", 2, 6, 28,
        covers=[
            "reading a traceback bottom-up; chained exceptions (from vs during handling)",
            "breakpoint() and PYTHONBREAKPOINT",
            "pdb commands: n, s, c, r, unt, l, ll, p, pp, w, u, d, b, interact, q",
            "post-mortem debugging: python -m pdb, pdb.pm(), pytest --pdb",
            "logging instead of print for diagnostics",
            "measure before optimising",
            "timeit: number, repeat, take the min, python -m timeit, perf_counter",
            "cProfile and pstats: tottime vs cumtime, sorting",
            "sampling and line profilers: py-spy, line_profiler",
            "tracemalloc snapshots and comparisons",
            "sys.getsizeof is shallow",
            "faulthandler for hangs and crashes",
            "3.14 remote attach: python -m pdb -p PID",
        ],
        brief=md("""
            - Read tracebacks from the bottom: the last line is the exception, the frame above it is where it happened. "The above exception was the direct cause" means `raise ... from`.
            - Stop in the debugger with `breakpoint()`; `PYTHONBREAKPOINT=0` disables them all.
            - pdb: `n` next, `s` step in, `c` continue, `r` to return, `l`/`ll` list, `p`/`pp` print, `w` stack, `u`/`d` frames, `b file:line` breakpoint, `q` quit.
            - Post-mortem: `python -m pdb script.py`, `pdb.pm()` after a crash in the REPL, `pytest --pdb`. 3.14 adds `python -m pdb -p PID`.
            - Keep diagnostics in `logging`, not print.
            - Timing: `python -m timeit "expr"` or `timeit.repeat(...)`; take the min. Ad hoc: `time.perf_counter()`.
            - Whole program: `python -m cProfile -s cumtime app.py`. `tottime` excludes sub-calls, `cumtime` includes them. py-spy samples live processes.
            - Memory: `tracemalloc.start()`, then compare snapshots. `sys.getsizeof` is shallow.
            - `faulthandler` dumps stacks on hangs or crashes.
            - **Trap:** optimising without profiling; the slow part is rarely where you guess.
        """),
        deep=md("""
            ### Tracebacks
            Start at the bottom: the exception type and message, then the innermost frame. Walk up until you reach your own code. With chained exceptions, "During handling of the above exception, another exception occurred" means a bug in an `except` block; "The above exception was the direct cause" means a deliberate `raise New(...) from err`. Since 3.11 tracebacks underline the exact sub-expression, and 3.13 colours them in the terminal.

            ### pdb
            Put `breakpoint()` where you want to stop. Then:
            - `n` next line, `s` step into a call, `c` continue, `r` run until the function returns, `unt 42` run until line 42.
            - `l` list around the current line, `ll` the whole function.
            - `p expr` / `pp expr` print / pretty-print; any Python expression works, prefix `!` if it clashes with a command (`!n = 3`).
            - `w` shows the stack; `u` / `d` move up and down frames to inspect callers.
            - `b app.py:42, user is None` sets a conditional breakpoint.
            - `interact` opens a full REPL in the current frame; `q` quits.

            `PYTHONBREAKPOINT=0` turns every `breakpoint()` into a no-op; `PYTHONBREAKPOINT=ipdb.set_trace` swaps debuggers.

            **Post-mortem** is often faster than stepping: `python -m pdb app.py` stops at the crash with the failing frame live; in a REPL, `import pdb; pdb.pm()` after a traceback; with tests, `pytest -x --pdb`. In 3.14, `python -m pdb -p PID` attaches to a running process.

            For services, use `logging` instead of print: levels, timestamps, module names, and you can turn detail up without changing code. `logger.exception("msg")` inside `except` logs the full traceback.

            ### Measure first
            Optimise only what a profiler shows is slow. Then measure again to prove the change helped.

            ### timeit for small snippets
            ```python
            import timeit
            best = min(timeit.repeat("sorted(data)", setup="data = list(range(1000))[::-1]",
                                     number=1000, repeat=5))
            print(f"{best / 1000 * 1e6:.1f} µs per sort")
            ```
            `timeit` runs the statement `number` times and returns the **total** seconds. Take the minimum of several repeats: higher numbers come from noise, not your code. CLI: `python -m timeit -s "import math" "math.sqrt(2)"`. For one-off timing in code, use `time.perf_counter()` (monotonic, high resolution), not `time.time()`. Pass `globals=globals()` to time functions defined in your module.

            ### cProfile for whole programs
            ```bash
            python -m cProfile -s cumtime app.py | head -20
            python -m cProfile -o out.prof app.py
            ```
            ```python
            import pstats
            pstats.Stats("out.prof").sort_stats("tottime").print_stats(10)
            ```
            - `ncalls`: how often. `tottime`: time in the function itself. `cumtime`: including everything it called.
            - High `cumtime`, low `tottime`: the cost is in its callees; drill down. High `tottime`: the body itself is hot.
            - cProfile adds overhead per call, so tiny functions look slower than they are. For production or long runs, a sampling profiler like **py-spy** (attaches to a PID, near-zero overhead) is better; **line_profiler** gives per-line times; `snakeviz` visualises `.prof` files.

            ### tracemalloc for memory
            ```python
            import tracemalloc
            tracemalloc.start()
            before = tracemalloc.take_snapshot()
            cache = [str(i) * 10 for i in range(100_000)]
            after = tracemalloc.take_snapshot()
            for stat in after.compare_to(before, "lineno")[:3]:
                print(stat)          # file:line, size diff, count diff
            ```
            It records the line that allocated each block, so diffs between snapshots point at leaks (a growing cache, a list that's never cleared). `tracemalloc.get_traced_memory()` gives current and peak bytes.

            `sys.getsizeof(obj)` counts only the object itself, not what it references: a list of a thousand big strings reports roughly the size of its pointer array. Use tracemalloc or a tool like `pympler` for deep sizes.

            ### Hangs and crashes
            `python -X faulthandler app.py` (or `faulthandler.enable()`) prints every thread's stack on a segfault; `faulthandler.dump_traceback_later(30)` dumps stacks if the program is still running after 30 seconds, ideal for finding where it's stuck.

            Use it when: something is wrong (tracebacks, pdb, logging) or slow or memory-hungry (profile, then fix the top item).
        """),
        interview=[
            card("How do you find why a Python program is slow?",
                 "Profile first: `python -m cProfile -s cumtime` (or py-spy on a live process) to find hot functions, then line_profiler or `timeit` to compare alternatives for that spot. Re-measure after changing it.",
                 twists=["In cProfile output a function has `cumtime` 9s but `tottime` 0.1s. Where is the time going?"]),
            card("What's the difference between `tottime` and `cumtime`?",
                 "`tottime` is time spent in the function's own body. `cumtime` adds time in everything it called. Big `cumtime` with small `tottime` means look at its callees.",
                 twists=[]),
            card("Why take the minimum of `timeit.repeat` results rather than the mean?",
                 "Variation comes from other processes, caches and GC, which only add time. The minimum is the best estimate of the code's own cost.",
                 twists=["What does `timeit.timeit(stmt, number=1000)` return: per-call time or total?"], trap=True),
            card("How would you debug a crash that only happens deep in a long run?",
                 "Post-mortem: run under `python -m pdb` or call `pdb.pm()` after the exception to inspect the failing frame's variables; with pytest, `--pdb`. Add `logging` around the suspect path for runs you can't attach to.",
                 twists=["How do you disable every `breakpoint()` call left in the code without editing it?"]),
            card("How do you find a memory leak?",
                 "Start `tracemalloc`, take snapshots before and after the suspected operation, and `compare_to` them grouped by line to see which allocations grew. Watch for caches, global lists and reference cycles holding objects.",
                 twists=["Why doesn't `sys.getsizeof(big_dict)` show the memory of its values?"], trap=True),
        ],
        checks=[
            predict("""
                import sys
                print(sys.getsizeof([[0] * 1000]) == sys.getsizeof([[]]))
            """, ["True", "False", "Error: TypeError", "None"], 0,
                    "`getsizeof` is shallow: both outer lists hold one pointer, regardless of how big the inner list is."),
            predict("""
                try:
                    try:
                        {}["k"]
                    except KeyError as e:
                        raise ValueError("bad config") from e
                except ValueError as err:
                    print(type(err.__cause__).__name__, err.__suppress_context__)
            """, ["KeyError True", "KeyError False", "NoneType True", "ValueError False"], 0,
                    "`raise ... from e` sets `__cause__` and suppresses the implicit context, so the traceback reports a direct cause."),
            concept("In cProfile output, `load_data` has `tottime` 0.2s and `cumtime` 8.5s. What does that tell you?",
                    ["The time is in functions `load_data` calls", "`load_data`'s own loop is the bottleneck",
                     "The profiler overhead is 8.3s", "It was called 8 times"], 0,
                    "`cumtime` includes callees; the function body itself is cheap. Drill into what it calls."),
            review("An AI wrote this to benchmark two approaches. What's wrong?",
                   "import time\n\ndef bench(fn):\n    start = time.time()\n    fn()\n    return time.time() - start\n\nprint(bench(version_a), bench(version_b))",
                   ["Lines 4-6: one run timed with `time.time()` is noisy and low-resolution; use timeit repeats or `perf_counter`",
                    "Line 5: `fn()` should be awaited",
                    "Line 8: functions can't be passed as arguments",
                    "Nothing is wrong"], 0,
                   "A single wall-clock sample is dominated by noise and warm-up, and `time.time()` can jump. Use `timeit.repeat` with many runs and take the min."),
        ],
        docs="https://docs.python.org/3/library/debug.html",
    ),
]

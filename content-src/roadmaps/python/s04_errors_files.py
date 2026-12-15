from lib import card, concept, md, predict, review, topic

STAGE = {"no": 4, "id": "errors-files", "title": "Errors and files", "goal": "Handle failures cleanly and work with files and data formats."}

TOPICS = [
    topic(
        "err-exceptions", "Exceptions: try, except, else and finally", "core", 3, 5, 22,
        covers=[
            "try / except: catching one specific exception class",
            "Several except clauses, a tuple of types, first match wins",
            "except ... as e, and e being deleted after the clause",
            "else: runs only when the try body raised nothing",
            "finally: runs on return, break, continue and uncaught errors",
            "return inside finally discards the exception (SyntaxWarning in 3.14)",
            "The hierarchy: BaseException, Exception, LookupError, ArithmeticError, OSError",
            "Why bare except and except BaseException are dangerous",
            "Bare raise to re-raise with the original traceback",
            "Exception objects: e.args, str(e), repr(e)",
            "Reading a traceback bottom-up",
            "EAFP vs LBYL",
            "Cost: entering try is free when nothing is raised (3.11+)",
            "Keeping the try body small",
        ],
        brief=md(r"""
            - `except ValueError:` handles that class and its subclasses. Parents catch children: `LookupError` covers `KeyError` and `IndexError`, `OSError` covers `FileNotFoundError`.
            - Clauses are tried top to bottom and the first match wins, so put subclasses first. `except (KeyError, IndexError):` catches either.
            - `except ValueError as e:` binds the error (`e.args`, `str(e)`); `e` is deleted when the clause ends.
            - `else:` runs only if `try` raised nothing, so success-only code isn't guarded by mistake.
            - `finally:` always runs: after `return`, `break` or an unhandled error. Use it for cleanup.
            - `except Exception` lets `KeyboardInterrupt` and `SystemExit` through. A bare `except:` swallows them too.
            - A bare `raise` inside `except` re-raises the same error with its traceback.
            - Read a traceback bottom-up: message last, failing line just above.
            - EAFP (try, then handle) is idiomatic; LBYL (check first) can go stale. Entering `try` is free since 3.11; keep its body to the one risky line.
            - **Trap:** `return` inside `finally` silently throws away an exception in flight.
"""),
        deep=md(r"""
            ### The four clauses
            ```python
            def read_port(text):
                try:
                    port = int(text)               # may raise ValueError
                except ValueError as e:
                    print("bad:", e)
                    return None
                else:
                    print("parsed")                # only if int() succeeded
                    return port
                finally:
                    print("checked", repr(text))   # always, even after return

            read_port("80")   # parsed / checked '80'          -> 80
            read_port("x")    # bad: invalid literal for int() with base 10: 'x' / checked 'x' -> None
            ```
            When the body raises, Python walks the `except` clauses top to bottom and runs the first one whose class matches with `isinstance` rules. If none match, `finally` runs and the exception keeps travelling up the call stack. `else` keeps success-only code outside the protected region: if `print("parsed")` raised a `ValueError`, the handler written for `int()` would not hide it.

            Keep the `try` body to the one risky operation. A wide body catches an identical error from a line you never meant to guard.

            ### Matching follows the class tree
            A parent class catches all its children:
            - `Exception` is the parent of nearly everything you handle.
            - `LookupError` covers `KeyError` and `IndexError`.
            - `ArithmeticError` covers `ZeroDivisionError` and `OverflowError`.
            - `OSError` covers `FileNotFoundError`, `PermissionError`, `TimeoutError` and friends.
            - `KeyboardInterrupt`, `SystemExit` and `GeneratorExit` sit directly under `BaseException`, outside `Exception`.

            With `except Exception:` followed by `except ValueError:`, the second clause can never run. A bare `except:` means `except BaseException:`: it eats Ctrl+C, `sys.exit()` and typos like `NameError`. For a last-resort handler at the top of a program, catch `Exception`, log the traceback (`logging.exception(...)`) and exit or re-raise.

            ### The bound name disappears
            ```python
            try:
                1 / 0
            except ZeroDivisionError as e:
                saved = e        # copy it if you need it later
            print(saved)         # division by zero
            print(e)             # NameError: name 'e' is not defined
            ```
            Python deletes `e` at the end of the clause to break the cycle exception -> traceback -> frame -> `e`.

            ### finally always wins
            `finally` runs however the block is left. If `finally` itself returns, that value replaces any pending return and discards an in-flight exception:
            ```python
            def f():
                try:
                    raise ValueError("lost")
                finally:
                    return "ok"
            print(f())   # ok   (the ValueError is gone)
            ```
            Python 3.14 warns about `return`, `break` or `continue` in `finally` (PEP 765). Only a killed process, `os._exit()` or a hard crash skips `finally`.

            ### Re-raising and the exception object
            Inside `except`, bare `raise` re-raises the current error untouched; use it after logging. The object carries `e.args` (constructor arguments), `str(e)` (the message) and `repr(e)` (`ValueError('bad')`). Common built-ins worth recognising on sight: `ValueError`, `TypeError`, `KeyError`, `IndexError`, `AttributeError`, `ZeroDivisionError`, `FileNotFoundError`.

            ### Reading a traceback
            Start at the last line: `Type: message`. The frame just above is the exact file and line that raised. Everything above that is the call chain that led there, outermost first. Since 3.11 the failing expression is underlined with `^^^`.

            ### EAFP vs LBYL
            ```python
            # LBYL: look, then leap. Two lookups, and the state can change in between.
            if key in cache:
                value = cache[key]
            # EAFP: try it and handle the failure.
            try:
                value = cache[key]
            except KeyError:
                value = load(key)
            ```
            EAFP is the Python default, and the only safe choice when the check can go stale (files, network, threads). Prefer a plain `if` when failure is the common path: entering `try` is free since 3.11, but actually raising is much slower than a comparison.

            Use it when: you can do something useful about a specific failure (retry, fall back, add context). Otherwise let it propagate.
        """),
        interview=[
            card("What's the difference between `else` and `finally` in a `try` statement?",
                 "`else` runs only when the `try` body raised nothing; `finally` runs every time, error or not. `else` is for success-only follow-up code whose own errors should not be caught by the handlers above.",
                 twists=["Why not just put the `else` code at the end of the `try` body?"]),
            card("Why is a bare `except:` considered bad practice?",
                 "It catches `BaseException`, so it swallows `KeyboardInterrupt`, `SystemExit` and programming bugs like `NameError`. Catch the specific error; if you need a catch-all, use `except Exception`, log the traceback and re-raise or exit.",
                 twists=["`except:` vs `except Exception:` - which one still lets Ctrl+C stop the program, and why?"]),
            card("What does `f()` return?\n```python\ndef f():\n    try:\n        return 1\n    finally:\n        return 2\n```",
                 "`2`. `finally` runs after the `return 1` is scheduled and its own `return` replaces it. The same `return` would also discard an exception raised in `try`.",
                 twists=["The `try` body raises `KeyError` and `finally` contains `return None`. What does the caller see?"],
                 trap=True),
            card("Does `finally` always run?",
                 "It runs on normal exit, `return`, `break`, `continue` and any exception, including `KeyboardInterrupt`. It does not run if the process is killed, `os._exit()` is called, or the `try` body never finishes.",
                 twists=["Name a way to leave a `try` block where `finally` does not run."]),
            card("Explain EAFP vs LBYL with an example.",
                 "LBYL checks before acting (`if key in d: d[key]`); EAFP acts and handles failure (`try: d[key] except KeyError: ...`). EAFP avoids race conditions and double lookups and is idiomatic in Python; LBYL is better when failure is frequent, because raising is costly.",
                 twists=["Why is `if os.path.exists(p): open(p)` not a safe guard?"]),
            card("After an `except ValueError as e:` clause finishes, can you still use `e`?",
                 "No. Python deletes the name at the end of the clause to break a reference cycle through the traceback. Assign it to another name inside the clause if you need it later.",
                 trap=True),
        ],
        checks=[
            predict(r"""
                def f(x):
                    try:
                        r = 10 // x
                    except ZeroDivisionError:
                        print("zero")
                        return -1
                    else:
                        print("ok")
                        return r
                    finally:
                        print("done")
                print(f(0))
            """, ["zero\ndone\n-1", "zero\n-1\ndone", "zero\n-1", "zero\nok\ndone\n-1"], 0,
                "The handler schedules `return -1`, then `finally` prints before the function actually returns. `else` is skipped because the body raised."),
            predict(r"""
                try:
                    int("x")
                except ValueError as e:
                    msg = str(e)
                print(msg[:7])
                print(e)
            """, ["invalid\ninvalid literal for int() with base 10: 'x'", "invalid\nError: NameError", "Error: NameError", "invalid\nNone"], 1,
                "`msg` survives, but `e` is deleted when the `except` clause ends, so `print(e)` raises `NameError`."),
            concept("Which clause runs for `int('abc')`?",
                    ["The first one, `except Exception`", "The second one, `except ValueError`", "Both, in order", "Neither; this is a SyntaxError"], 0,
                    "The first matching clause wins and `ValueError` is an `Exception`, so the second clause is dead code. List specific types first.",
                    code="try:\n    int('abc')\nexcept Exception:\n    print('general')\nexcept ValueError:\n    print('value')"),
            review("An AI wrote this to load settings with a safe fallback. What's the real problem?",
                   "import json\n\ndef load_settings(path):\n    try:\n        with open(path, encoding=\"utf-8\") as f:\n            return json.load(f)\n    except:\n        return {}",
                   ["Line 7: bare `except` hides broken JSON, permission errors and even Ctrl+C behind an empty dict",
                    "Line 5: the file is never closed",
                    "Line 6: `json.load` should be `json.loads`",
                    "Nothing is wrong"], 0,
                   "Only a missing file deserves the fallback: catch `FileNotFoundError`. A corrupt or unreadable settings file should fail loudly instead of silently running with defaults."),
        ],
        skill="py-errors",
        docs="https://docs.python.org/3/tutorial/errors.html",
    ),
    topic(
        "err-raise-custom", "Raising, custom exceptions, chaining and exception groups", "interview", 2, 5, 25,
        covers=[
            "raise with an instance or a class",
            "Picking the right built-in: ValueError, TypeError, KeyError, NotImplementedError",
            "Custom exceptions: subclass Exception, name ends in Error",
            "One package base exception with specific subclasses",
            "Extra attributes plus super().__init__(message) so str() and args work",
            "Subclassing a built-in (class BadEmailError(ValueError)) so existing handlers catch it",
            "Implicit chaining: __context__ and 'During handling of the above exception'",
            "Explicit chaining: raise X from e sets __cause__",
            "raise X from None hides the original (__suppress_context__)",
            "Wrapping low-level errors at module boundaries",
            "add_note() and __notes__ (3.11+)",
            "ExceptionGroup and except* (3.11+), and how it differs from except",
            "assert is for invariants only; python -O removes it",
            "Never subclass BaseException for application errors",
        ],
        brief=md(r"""
            - `raise ValueError("port must be 1-65535")`. Raising the bare class also works.
            - Use the built-in that fits: `ValueError` (bad value), `TypeError` (wrong type), `KeyError`/`IndexError` (missing), `NotImplementedError` (override me).
            - Custom: `class PaymentError(Exception): ...`, or `class BadEmailError(ValueError)` so existing `ValueError` handlers still catch it. One package base class plus specific subclasses lets callers catch broadly or narrowly.
            - Store data as attributes and call `super().__init__(message)` so `str(e)` and `e.args` work.
            - Raising inside `except` chains automatically (`__context__`). `raise New(...) from e` marks a deliberate cause (`__cause__`) when you wrap low-level errors; `from None` hides the original.
            - `e.add_note("row 42")` adds context without changing the type (3.11+).
            - `ExceptionGroup` carries several errors; every matching `except*` clause handles its part (3.11+).
            - `assert` is for "can't happen" checks; `python -O` strips it, so never validate input with it.
            - **Trap:** subclassing `BaseException` makes `except Exception` handlers miss your error.
"""),
        deep=md(r"""
            ### Raising the right thing
            `raise` takes an instance (`raise KeyError(k)`) or a class (`raise StopIteration`, instantiated with no arguments). Pick the type that tells the caller what went wrong, and put the offending value in the message:
            - `ValueError`: right type, unacceptable value (`int("abc")`, a negative age).
            - `TypeError`: wrong type entirely (`len(5)`).
            - `KeyError` / `IndexError`: a lookup missed.
            - `NotImplementedError`: an abstract method a subclass must override.
            - `RuntimeError`: nothing more specific fits.

            ### Custom exceptions
            ```python
            class ShopError(Exception):
                pass                      # base for everything this package raises

            class OutOfStockError(ShopError):
                def __init__(self, sku, wanted, left):
                    super().__init__(f"{sku}: wanted {wanted}, only {left} left")
                    self.sku, self.wanted, self.left = sku, wanted, left

            try:
                raise OutOfStockError("A12", 5, 2)
            except ShopError as e:        # catches every ShopError subclass
                print(e)                  # A12: wanted 5, only 2 left
                print(e.left)             # 2
            ```
            Inherit from `Exception`, or from a built-in when yours is a kind of it: `class BadEmailError(ValueError)` is still caught by code that handles `ValueError`. End the name in `Error`. Passing the message to `super().__init__` fills `args`, which `str()`, `repr()` and pickling use. Keep the class to data; no behaviour.

            Never inherit from `BaseException`. `KeyboardInterrupt` and `SystemExit` live there precisely so that `except Exception` lets them through; your error would slip past every generic handler and logging middleware and kill the process.

            ### Chaining
            Raising while another exception is being handled links the two.
            ```python
            def port_from(cfg):
                try:
                    return int(cfg["port"])
                except KeyError as e:
                    raise ConfigError("missing 'port'") from e
            ```
            - **Implicit** (no `from`): `new.__context__` is the original. The traceback says *During handling of the above exception, another exception occurred*, which reads like your handler crashed.
            - **Explicit** (`from e`): `new.__cause__` is the original and `__suppress_context__` is `True`. The traceback says *The above exception was the direct cause of the following exception*: a deliberate translation.
            - **`from None`**: hides the original. Use it only when it is pure noise, such as a `KeyError` from your own lookup table behind a clearer `ValueError`.

            Translating low-level errors (`KeyError`, `sqlite3.Error`) into your own types at a module boundary keeps callers independent of your internals; `from e` keeps the debugging trail.

            ### Notes (3.11+)
            ```python
            for i, row in enumerate(rows):
                try:
                    handle(row)
                except ValueError as e:
                    e.add_note(f"while handling row {i}")
                    raise
            ```
            The note prints under the message and is stored in `e.__notes__`. The type is unchanged, so callers' handlers still match.

            ### Exception groups (3.11+)
            When several independent operations fail (concurrent tasks, validating a whole form), one exception can't report them all. `ExceptionGroup` holds a list, and `except*` splits it:
            ```python
            try:
                raise ExceptionGroup("form", [ValueError("age"), TypeError("name"), ValueError("email")])
            except* ValueError as g:
                print([str(x) for x in g.exceptions])   # ['age', 'email']
            except* TypeError as g:
                print(len(g.exceptions))                # 1
            ```
            Unlike `except`, every matching `except*` clause runs, each receiving a sub-group. Unmatched members are re-raised as a group. `asyncio.TaskGroup` raises these. A single `try` can't mix `except` and `except*`.

            ### assert
            `assert cond, "message"` raises `AssertionError` when `cond` is false. It documents internal invariants and powers pytest. Running with `python -O` removes every assert, so never use it to validate input or check permissions. `assert (x > 0, "msg")` is always true because a non-empty tuple is truthy; Python emits a `SyntaxWarning` for it.

            Use it when: your code detects a situation it can't sensibly handle and the caller must decide. Raise early, with a message naming the bad value.
        """),
        interview=[
            card("How do you define a custom exception, and what should it inherit from?",
                 "Subclass `Exception` (or a fitting built-in like `ValueError`), name it with an `Error` suffix, and call `super().__init__(message)` so `str()` and `args` work. Extra data goes in attributes. A package usually has one base exception with specific subclasses.",
                 twists=["Why might `InvalidEmailError` subclass `ValueError` instead of `Exception`?",
                         "What goes wrong if your exception class inherits from `BaseException`?"]),
            card("What's the difference between `raise B from A` and raising `B` inside an `except` without `from`?",
                 "Without `from`, `B.__context__` is `A` and the traceback says the second error happened while handling the first. With `from A`, `B.__cause__` is `A` and the traceback calls `A` the direct cause, signalling an intentional translation.",
                 twists=["What does `raise ... from None` do, and when is it justified?",
                         "Which attribute holds the original exception in each case?"]),
            card("When would you use `ExceptionGroup` and `except*`?",
                 "When several independent failures must be reported together, such as concurrent tasks in an `asyncio.TaskGroup` or validating many fields. `except*` handles the matching subset of the group; every matching clause runs, and the rest re-raises.",
                 twists=["How does `except*` behave differently from a chain of `except` clauses?"]),
            card("Is `assert user.is_admin, \"forbidden\"` a reasonable permission check?",
                 "No. `python -O` strips asserts, so the check vanishes in optimised runs. Raise an explicit exception such as `PermissionError` instead; keep `assert` for internal invariants and tests.",
                 twists=["What does `assert (x > 0, \"x must be positive\")` do?"],
                 trap=True),
            card("How do you add context to an exception without changing its type?",
                 "Call `e.add_note(\"...\")` (3.11+) and re-raise with bare `raise`. The note shows in the traceback and lives in `e.__notes__`; handlers upstream still match the original type."),
        ],
        checks=[
            predict(r"""
                try:
                    try:
                        {}["port"]
                    except KeyError as e:
                        raise ValueError("bad config") from e
                except ValueError as err:
                    print(type(err.__cause__).__name__, err.__suppress_context__)
            """, ["KeyError True", "KeyError False", "NoneType True", "ValueError False"], 0,
                "`from e` stores the original in `__cause__` and sets `__suppress_context__` to `True` so the traceback shows only the cause chain."),
            predict(r"""
                try:
                    raise ExceptionGroup("batch", [ValueError("a"), TypeError("b"), ValueError("c")])
                except* ValueError as g:
                    print("V", len(g.exceptions))
                except* TypeError as g:
                    print("T", len(g.exceptions))
            """, ["V 2\nT 1", "V 2", "V 1\nT 1\nV 1", "Error: ExceptionGroup"], 0,
                "Every matching `except*` clause runs once with a sub-group: both `ValueError`s go to the first, the `TypeError` to the second."),
            review("An AI wrote this for a job runner's retry logic. Why does a failing job crash the whole worker?",
                   "class RetryableError(BaseException):\n    \"\"\"Raise to ask the runner to retry the job.\"\"\"\n\ndef run(job):\n    try:\n        job()\n    except Exception as e:\n        log_and_retry(job, e)",
                   ["Line 1: inherits from `BaseException`, so `except Exception` never catches it",
                    "Line 2: docstrings aren't allowed in exception classes",
                    "Line 7: should be `except Exception, e:`",
                    "Nothing is wrong"], 0,
                   "`except Exception` deliberately skips `BaseException`-only classes. Inherit from `Exception`."),
            review("An AI wrote this bank helper. What breaks in production?",
                   "def withdraw(account, amount):\n    assert amount > 0, \"amount must be positive\"\n    assert account.balance >= amount, \"insufficient funds\"\n    account.balance -= amount",
                   ["Lines 2-3: `python -O` removes asserts, so negative or excessive withdrawals go through",
                    "Line 4: `-=` is not atomic in Python",
                    "Line 2: the message must be an exception instance",
                    "Nothing is wrong"], 0,
                   "Asserts are a debugging aid, not validation. Raise `ValueError` or a custom `InsufficientFundsError` explicitly."),
        ],
        skill="py-errors",
        docs="https://docs.python.org/3/tutorial/errors.html#raising-exceptions",
    ),
    topic(
        "err-context-managers", "with and context managers", "interview", 3, 5, 22,
        covers=[
            "What with does: __enter__ on entry, __exit__ on every exit",
            "as binds the return value of __enter__, not the manager",
            "__exit__(exc_type, exc, tb) and returning a truthy value to suppress",
            "If __enter__ raises, __exit__ is not called",
            "Writing a class-based context manager",
            "@contextlib.contextmanager with try/finally around yield",
            "Several managers in one with, exiting in reverse; parenthesised form (3.10+)",
            "contextlib helpers: suppress, nullcontext, closing, redirect_stdout, chdir (3.11+)",
            "ExitStack for a variable number of resources",
            "Typical uses: files, locks, transactions, temporary state, timing",
            "The as-name stays bound after the block (a closed file is still an object)",
            "async with, __aenter__/__aexit__ and asynccontextmanager",
        ],
        brief=md(r"""
            - `with mgr as x:` calls `mgr.__enter__()` and binds its **return value** to `x`; `mgr.__exit__()` runs however the block ends. `x` stays bound afterwards (a closed file).
            - `__exit__(exc_type, exc, tb)` gets the error (or three `None`s). Returning a truthy value suppresses it. If `__enter__` raises, `__exit__` is not called.
            - Write one as a class with those two methods, or with `@contextmanager`: code before `yield` is setup, the yielded value is `x`, code after is cleanup. Wrap `yield` in `try/finally`.
            - `with open(a) as f, open(b) as g:` exits in reverse order; since 3.10 the list can go in parentheses.
            - `contextlib` gives `suppress`, `nullcontext`, `closing`, `redirect_stdout`, `chdir` and `ExitStack` (any number of resources).
            - Uses: files, locks, transactions, temporary settings, timers. `async with` calls `__aenter__`/`__aexit__`.
            - **Trap:** an `__exit__` that returns `self` (or anything truthy) silently swallows every exception.
"""),
        deep=md(r"""
            ### What the statement does
            `with EXPR as NAME: BODY` behaves roughly like:
            ```python
            mgr = EXPR
            value = type(mgr).__enter__(mgr)
            try:
                NAME = value
                BODY
            except BaseException as e:
                if not type(mgr).__exit__(mgr, type(e), e, e.__traceback__):
                    raise
            else:
                type(mgr).__exit__(mgr, None, None, None)
            ```
            So cleanup runs on success, on exceptions and on `return`/`break` from inside the body. `NAME` is whatever `__enter__` returned: `open()` returns the file itself, but `lock.__enter__()` returns `True`, and many managers return a different helper object. `__enter__` runs before the `try`, so if it raises, `__exit__` is never called: the resource was never acquired. After the block, `NAME` is still bound; a file is simply closed.

            ### A class-based manager
            ```python
            import time

            class Timer:
                def __enter__(self):
                    self.start = time.perf_counter()
                    return self
                def __exit__(self, exc_type, exc, tb):
                    self.elapsed = time.perf_counter() - self.start
                    return False          # never hide errors

            with Timer() as t:
                sum(range(1_000_000))
            print(f"{t.elapsed:.3f}s")    # e.g. 0.015s
            ```
            A truthy return from `__exit__` suppresses the exception; the program continues after the `with`. Suppress only specific, expected types, and return `None`/`False` otherwise.

            ### Generator-based with contextlib
            ```python
            from contextlib import contextmanager

            @contextmanager
            def override(obj, name, value):
                old = getattr(obj, name)
                setattr(obj, name, value)       # setup
                try:
                    yield obj                   # body runs here
                finally:
                    setattr(obj, name, old)     # cleanup, even on error
            ```
            An exception in the body is re-thrown at the `yield`. Without `try/finally` the lines after `yield` are skipped and the state leaks. To suppress, catch the exception around `yield` and don't re-raise. The generator must yield exactly once.

            ### Several resources
            ```python
            with (
                open("in.txt", encoding="utf-8") as src,
                open("out.txt", "w", encoding="utf-8") as dst,
            ):
                dst.write(src.read())
            ```
            Managers enter left to right and exit right to left. If opening `out.txt` fails, `in.txt` is still closed. When the count is only known at runtime, use `ExitStack`:
            ```python
            from contextlib import ExitStack

            with ExitStack() as stack:
                files = [stack.enter_context(open(p, encoding="utf-8")) for p in paths]
                merge(files)
            # every file opened so far is closed, even if the 5th open() failed
            ```
            `stack.callback(fn, *args)` registers any cleanup function too.

            ### The standard toolbox
            - `suppress(FileNotFoundError)`: ignore one expected error type.
            - `nullcontext(value)`: a do-nothing manager for "maybe use a lock" code.
            - `closing(obj)`: calls `obj.close()` for objects that have `close` but no `__exit__`.
            - `redirect_stdout(buf)`: capture `print` output.
            - `chdir(path)` (3.11+): temporarily change the working directory (not thread-safe).
            - Locks (`threading.Lock`), `decimal.localcontext()`, `unittest.mock.patch`, database transactions and `tempfile.TemporaryDirectory()` are all managers.

            ### Async
            `async with` awaits `__aenter__` and `__aexit__`; write one with `@contextlib.asynccontextmanager`. Used for HTTP sessions, DB pools and `asyncio.TaskGroup`.

            Use it when: something must be undone no matter how a block ends: close, release, roll back, restore.
        """),
        interview=[
            card("What happens under the hood when you write `with open(p) as f:`?",
                 "Python calls `__enter__` on the file object and binds its return value to `f`. When the block ends, by finishing, returning or raising, it calls `__exit__` with the exception details (or `None`s), which closes the file. If `__exit__` returns a truthy value the exception is suppressed.",
                 twists=["Does `as` bind the manager or something else? Give an example where they differ."]),
            card("How can a context manager suppress an exception?",
                 "Return a truthy value from `__exit__`; with `@contextmanager`, catch the exception around `yield` without re-raising. `contextlib.suppress(SomeError)` does this for listed types.",
                 twists=["A teammate's `__exit__` ends with `return self`. What breaks?"],
                 trap=True),
            card("Write a context manager with `@contextmanager`. What happens if the body raises?",
                 "Setup goes before `yield`, cleanup after it. The exception is re-raised at the `yield`, so cleanup must sit in a `finally` block or it is skipped.",
                 twists=["Why must the `yield` be inside `try/finally`?"]),
            card("How do you open a list of files, of unknown length, so that all of them get closed?",
                 "Use `contextlib.ExitStack` and call `stack.enter_context(open(p))` for each. On exit, or if a later `open` fails, every file opened so far is closed in reverse order."),
            card("If `__enter__` raises, is `__exit__` called?",
                 "No. `__enter__` runs before the protected region starts, so the manager is treated as never entered. Any partial setup inside `__enter__` must clean itself up.",
                 trap=True),
        ],
        checks=[
            predict(r"""
                class Quiet:
                    def __enter__(self):
                        print("enter")
                        return "res"
                    def __exit__(self, et, ev, tb):
                        print("exit", et.__name__ if et else None)
                        return True

                with Quiet() as r:
                    print(r)
                    1 / 0
                    print("unreached")
                print("after")
            """, ["enter\nres\nexit ZeroDivisionError\nafter", "enter\nres\nexit ZeroDivisionError\nError: ZeroDivisionError",
                  "enter\n<__main__.Quiet object>\nexit ZeroDivisionError\nafter", "enter\nres\nunreached\nexit None\nafter"], 0,
                "`r` is what `__enter__` returned. `__exit__` returns `True`, so the `ZeroDivisionError` is swallowed and execution continues after the block."),
            predict(r"""
                from contextlib import contextmanager

                @contextmanager
                def tag(name):
                    print(f"<{name}>")
                    yield
                    print(f"</{name}>")

                try:
                    with tag("b"):
                        raise ValueError
                except ValueError:
                    print("caught")
            """, ["<b>\ncaught", "<b>\n</b>\ncaught", "<b>\n</b>", "caught"], 0,
                "The error is re-raised at `yield`, so the closing line never runs. Put cleanup in `finally`."),
            review("An AI wrote this helper to guard a shared resource. What's the bug?",
                   "from contextlib import contextmanager\n\n@contextmanager\ndef locked(lock):\n    lock.acquire()\n    yield\n    lock.release()",
                   ["Lines 6-7: if the body raises, `release()` never runs and the lock stays held forever",
                    "Line 5: `acquire()` must be called after `yield`",
                    "Line 6: a context manager must `yield` a value",
                    "Nothing is wrong"], 0,
                   "Wrap `yield` in `try/finally`, or just use `with lock:` since locks are already context managers."),
            concept("In `with open('a.txt') as f, open('missing.txt') as g:`, the second `open` raises `FileNotFoundError`. What happens to `f`?",
                    ["`f` is closed before the error propagates", "`f` stays open until garbage collection", "Neither file is opened, because Python checks both first", "The error is suppressed"], 0,
                    "Multiple managers nest: the first is fully entered, so its `__exit__` runs when the second fails to enter."),
        ],
        skill="py-files-modules",
        docs="https://docs.python.org/3/library/contextlib.html",
    ),
    topic(
        "files-text", "Reading and writing files", "core", 3, 5, 22,
        covers=[
            "open(path, mode, encoding=...) and always passing encoding='utf-8' for text",
            "Modes: r, w (truncates), a (appends), x (fails if the file exists), b, +",
            "Text mode gives str; binary mode gives bytes",
            "with closes the file; unclosed files leak handles and lose buffered data",
            "read(), read(n), readline(), readlines()",
            "Iterating line by line for large files; lines keep their newline",
            "write() returns a count and adds no newline; writelines() adds none either; print(..., file=f)",
            "Buffering, flush() and os.fsync()",
            "The file position: seek() and tell(); a second read() returns ''",
            "Universal newlines and newline=''",
            "errors= for undecodable bytes",
            "Exceptions: FileNotFoundError, PermissionError, IsADirectoryError, FileExistsError, UnicodeDecodeError",
            "Reading big binary files in chunks",
            "Atomic writes with a temp file and os.replace()",
            "io.StringIO and io.BytesIO as in-memory files",
        ],
        brief=md(r"""
            - `with open(path, "r", encoding="utf-8") as f:` closes the file even on error. Always pass `encoding`: the default depends on the OS. `errors="replace"` tolerates bad bytes.
            - Modes: `r` read, `w` **truncates** then writes, `a` appends, `x` fails if the file exists. `b` gives `bytes`, `+` read and write.
            - `read()` everything, `read(n)` n characters, `readline()` one line, `readlines()` a list.
            - `for line in f:` streams in constant memory. Lines keep their `"\n"`; text mode turns `\r\n` into `\n` unless `newline=""`.
            - `write(s)` returns the count and adds no newline; nor does `writelines()`. `print(x, file=f)` does.
            - Writes are buffered: `flush()` hands them to the OS, `os.fsync()` to the disk.
            - Reading moves a cursor: a second `read()` returns `""`; `seek(0)` rewinds, `tell()` reports.
            - Read binary in chunks; write important files to a temp file, then `os.replace()`. `io.StringIO`/`BytesIO` are in-memory files.
            - Errors: `FileNotFoundError`, `PermissionError`, `IsADirectoryError`, `FileExistsError`, `UnicodeDecodeError`.
            - **Trap:** opening with `"w"` to add a line wipes the file. Use `"a"`.
"""),
        deep=md(r"""
            ### Opening
            `open()` returns a file object. The mode decides what you can do and what happens to an existing file:
            - `r` (default): read; `FileNotFoundError` if missing.
            - `w`: write; creates the file or **empties** it first.
            - `a`: write at the end; creates if missing.
            - `x`: create; `FileExistsError` if it already exists. Good for "never overwrite".
            - `b`: binary, reads and writes `bytes`. `t` (text, `str`) is the default.
            - `+`: both read and write (`r+` keeps content, `w+` truncates).

            Text mode decodes bytes with an encoding. Without `encoding=`, Python uses the locale's encoding, often `cp1252` on Windows, so a UTF-8 file that works on Linux raises `UnicodeDecodeError` there. Always pass `encoding="utf-8"` (UTF-8 becomes the default in 3.15, PEP 686). `errors="replace"` swaps bad bytes for `\ufffd` instead of raising.

            ### Reading
            ```python
            with open("app.log", encoding="utf-8") as f:
                for n, line in enumerate(f, 1):          # one line in memory at a time
                    if "ERROR" in line:
                        print(n, line.rstrip("\n"))
            ```
            Iterating the file object is the right way to read anything large. `read()` and `readlines()` load the whole file, which is fine for small configs and fatal for a 20 GB log. Lines keep their trailing `"\n"` (the last line may not have one).

            Every read advances a position. After `read()` the cursor is at the end and another `read()` returns `""`. `tell()` reports the position and `seek(0)` rewinds. In text mode only use `seek` with values that `tell()` gave you or `0`.

            ### Writing
            ```python
            rows = ["alice,3", "bob,5"]
            with open("out.csv", "w", encoding="utf-8") as f:
                n = f.write("name,score\n")      # returns 11, the characters written
                f.writelines(r + "\n" for r in rows)
                print("total,8", file=f)         # print adds the newline
            ```
            `write()` writes exactly the string you give it; `writelines()` is just repeated `write()`.

            ### Buffering and closing
            Writes collect in a memory buffer and reach the OS when the buffer fills, on `flush()`, or on `close()`. If a program crashes before closing, the tail of the file can be lost; `with` guarantees the close. `flush()` hands data to the OS; `os.fsync(f.fileno())` asks the OS to put it on disk (for logs and databases that must survive power loss). Unclosed files also hold OS handles, which run out in long-running programs.

            ### Newlines
            Reading in text mode translates `\r\n` and `\r` to `\n` (universal newlines). Writing translates `\n` to the platform's line ending. `newline=""` turns translation off, which the `csv` module needs.

            ### Binary and big files
            ```python
            import hashlib

            def sha256(path):
                h = hashlib.sha256()
                with open(path, "rb") as f:
                    while chunk := f.read(1 << 16):     # 64 KiB at a time
                        h.update(chunk)
                return h.hexdigest()
            ```
            Constant memory for any file size. (3.11 also has `hashlib.file_digest(f, "sha256")`.)

            ### Atomic writes
            Writing straight over a file leaves it half-written if the program dies mid-way. Write a temp file in the same directory, then swap it in:
            ```python
            import os, tempfile

            def write_atomic(path, text):
                folder = os.path.dirname(os.path.abspath(path))
                with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=folder, delete=False) as tmp:
                    tmp.write(text)
                os.replace(tmp.name, path)    # atomic on the same file system
            ```

            ### Errors you'll meet
            `FileNotFoundError`, `PermissionError`, `IsADirectoryError` and `FileExistsError` are all `OSError` subclasses; `UnicodeDecodeError` means a wrong encoding. Catch the one you can handle.

            ### In-memory files
            `io.StringIO` and `io.BytesIO` behave like open text and binary files. Use them in tests and for APIs that want a file object.

            Use it when: the data lives on disk. For paths, see `pathlib`; for structured data, use `json` or `csv` rather than hand-parsing lines.
        """),
        interview=[
            card("What's the difference between the modes `w`, `a`, `x` and `r+`?",
                 "`w` creates or truncates then writes; `a` appends to the end; `x` creates and raises `FileExistsError` if the file exists; `r+` reads and writes an existing file without truncating it.",
                 twists=["Which mode guarantees you never overwrite an existing report?"]),
            card("How would you process a 20 GB log file in Python?",
                 "Open it with `with` and iterate the file object, `for line in f:`, which reads one buffered line at a time in constant memory. For binary data, loop over `f.read(chunk_size)`.",
                 twists=["What's wrong with `for line in f.readlines():` on a huge file?"]),
            card("Why should you pass `encoding` to `open()`?",
                 "Without it Python uses the platform's locale encoding, so the same code reads files differently on Windows and Linux and may raise `UnicodeDecodeError`. `encoding=\"utf-8\"` makes behaviour portable.",
                 twists=["The script works on your Mac but crashes reading the same file on a Windows server. Likely cause?"]),
            card("Why use `with` when working with files?",
                 "It guarantees `close()` even when an exception happens, which flushes buffered writes and frees the OS handle. Without it, data can be lost on a crash and long-running programs can run out of file handles.",
                 twists=["You wrote to a file, the program crashed before exit, and the file is empty. Why?"]),
            card("Does `f.write(\"a\")` followed by `f.write(\"b\")` write two lines?",
                 "No. `write()` adds nothing, so the file contains `ab`. Add `\"\\n\"` yourself or use `print(..., file=f)`.",
                 trap=True),
        ],
        checks=[
            predict(r"""
                import io
                f = io.StringIO("a\nb\n\nc")
                print([line for line in f])
            """, [r"['a\n', 'b\n', '\n', 'c']", "['a', 'b', '', 'c']", r"['a\n', 'b\n', 'c']", "['a', 'b', 'c']"], 0,
                "Iterating a file yields lines with their newline kept; a blank line is `'\\n'` and the last line has none."),
            predict(r"""
                import io
                f = io.StringIO()
                n = f.write("hi")
                f.writelines(["a", "b"])
                print(n, repr(f.getvalue()))
            """, ["2 'hiab'", r"2 'hi\na\nb\n'", "None 'hiab'", r"3 'hi\nab'"], 0,
                "`write()` returns the number of characters written; neither it nor `writelines()` adds newlines."),
            predict(r"""
                import io
                f = io.StringIO("data")
                print(f.read(), repr(f.read()))
                f.seek(0)
                print(f.read(2))
            """, ["data ''\nda", "data data\nda", "data ''\nta", "data None\nda"], 0,
                "The first `read()` moves the cursor to the end, so the second returns an empty string until `seek(0)` rewinds."),
            review("An AI wrote this logger. Why does the log only ever hold one line?",
                   "def log(msg):\n    with open(\"app.log\", \"w\", encoding=\"utf-8\") as f:\n        f.write(msg + \"\\n\")",
                   ["Line 2: mode `\"w\"` truncates the file on every call; use `\"a\"`",
                    "Line 3: `write()` needs `flush()` before the block ends",
                    "Line 2: the encoding argument resets the file",
                    "Nothing is wrong"], 0,
                   "`\"w\"` empties the file each time it opens, so each call replaces the previous message."),
        ],
        skill="py-files-modules",
        docs="https://docs.python.org/3/library/functions.html#open",
    ),
    topic(
        "files-pathlib", "pathlib and the file system", "core", 2, 4, 18,
        covers=[
            "Path objects and joining with /",
            "Parts: name, stem, suffix, suffixes, parent, parents, parts, anchor",
            "with_name, with_stem, with_suffix",
            "Joining an absolute path throws away the left side",
            "Relative paths resolve against the working directory, not the script",
            "Path(__file__).resolve().parent for files next to your code",
            "Path.cwd(), Path.home(), expanduser()",
            "resolve() vs absolute()",
            "exists(), is_file(), is_dir(), stat()",
            "read_text, write_text, read_bytes, write_bytes and path.open()",
            "iterdir, glob, rglob and Path.walk (3.12+)",
            "mkdir(parents=True, exist_ok=True), touch, unlink(missing_ok=True), rmdir, rename vs replace",
            "shutil for copying, moving and deleting trees; Path.copy/move (3.14+)",
            "PurePath classes do no I/O",
            "is_relative_to() to block path traversal",
            "os.path equivalents; most APIs accept Path (os.PathLike)",
        ],
        brief=md(r"""
            - `Path("data") / "raw" / "a.csv"` joins portably; `open()`, `shutil` and `os.path` all accept `Path`.
            - Parts: `name` `"a.csv"`, `stem` `"a"`, `suffix` `".csv"`, `suffixes`, `parent`, `parents[1]`, `parts`, `anchor`. Swap with `with_suffix`, `with_stem`, `with_name`.
            - An absolute right side wins: `Path("/app") / "/etc"` is `/etc`.
            - Relative paths follow the working directory. Anchor on `Path(__file__).resolve().parent`; also `Path.cwd()`, `Path.home()`, `expanduser()`.
            - `resolve()` collapses `..` and symlinks; `absolute()` only prepends the cwd.
            - `exists()`, `is_file()`, `is_dir()`, `stat()`. I/O: `read_text(encoding="utf-8")`, `write_text`, `read_bytes`, `path.open()`.
            - List: `iterdir()`, `glob("*.py")`, `rglob("*.py")`, `Path.walk()` (3.12+).
            - Change: `mkdir(parents=True, exist_ok=True)`, `touch()`, `unlink(missing_ok=True)`, `rmdir()` (empty only), `replace()` (overwrites; `rename()` may not). `shutil` copies and deletes trees.
            - `PurePath` classes do string work only, no I/O.
            - **Trap:** user input like `../x` escapes your folder; require `resolved.is_relative_to(base)`.
"""),
        deep=md(r"""
            ### Building paths
            ```python
            from pathlib import Path

            p = Path("/srv/data") / "2024" / "report.tar.gz"
            p.name        # 'report.tar.gz'
            p.stem        # 'report.tar'
            p.suffix      # '.gz'
            p.suffixes    # ['.tar', '.gz']
            p.parent      # Path('/srv/data/2024')
            p.parents[1]  # Path('/srv/data')
            p.parts       # ('/', 'srv', 'data', '2024', 'report.tar.gz')
            p.anchor      # '/'
            p.with_suffix(".zip")   # /srv/data/2024/report.tar.zip
            p.with_name("x.txt")    # /srv/data/2024/x.txt
            ```
            `/` uses the right separator for the OS. If the right-hand side is absolute it replaces everything before it, which matters when the right side comes from a user. A dotfile has no suffix: `Path(".bashrc").suffix` is `""`.

            `Path` is `PosixPath` or `WindowsPath` depending on the OS. `PurePath`, `PurePosixPath` and `PureWindowsPath` only manipulate strings and never touch the disk, handy for tests or for handling Windows paths on Linux.

            ### Where relative paths point
            `Path("config.json")` means "config.json in the **current working directory**", the folder the program was launched from, not the folder of the script. Running `python tools/run.py` from the repo root and from inside `tools/` gives different results. Anchor on the source file instead:
            ```python
            HERE = Path(__file__).resolve().parent
            settings = HERE / "settings.json"
            ```
            `Path.cwd()` and `Path.home()` give the two common anchors; `Path("~/notes").expanduser()` expands `~`. `resolve()` makes a path absolute, collapses `..` and follows symlinks; `absolute()` only prepends the working directory.

            ### Asking about and reading files
            `exists()`, `is_file()` and `is_dir()` return booleans; `stat().st_size` and `stat().st_mtime` give size and modification time. For whole-file I/O:
            ```python
            text = path.read_text(encoding="utf-8")
            path.write_text(text.upper(), encoding="utf-8")   # creates or overwrites
            blob = path.read_bytes()
            with path.open("a", encoding="utf-8") as f:       # same as open(path, "a", ...)
                f.write("more\n")
            ```
            Checking `exists()` before reading is a race (the file can vanish); prefer reading and catching `FileNotFoundError`.

            ### Listing and walking
            ```python
            src = Path("src")
            [p.name for p in src.iterdir()]          # direct children, arbitrary order
            sorted(src.glob("*.py"))                 # this folder only
            sorted(src.rglob("*.py"))                # every subfolder too
            for root, dirs, files in src.walk():     # 3.12+
                dirs[:] = [d for d in dirs if d != ".venv"]   # prune in place
            ```
            `glob` results come in no guaranteed order; sort them if order matters.

            ### Changing the file system
            - `mkdir(parents=True, exist_ok=True)`: create the whole chain, no error if present.
            - `touch()`: create an empty file or bump its timestamp.
            - `unlink(missing_ok=True)`: delete a file. `rmdir()` deletes only an **empty** folder.
            - `rename(target)` may fail on Windows if the target exists; `replace(target)` overwrites everywhere.
            - `shutil.copy2(src, dst)` copies with metadata, `shutil.copytree` copies folders, `shutil.move` moves across drives, `shutil.rmtree` deletes a tree. 3.14 adds `Path.copy()` and `Path.move()`.

            ### Untrusted names
            ```python
            BASE = Path("/srv/uploads").resolve()

            def safe_target(name):
                target = (BASE / name).resolve()
                if not target.is_relative_to(BASE):
                    raise ValueError(f"unsafe path: {name!r}")
                return target
            ```
            `"../../etc/passwd"` and `"/etc/passwd"` both resolve outside `BASE` and are rejected.

            ### os.path
            Older code uses `os.path.join`, `os.path.basename`, `os.path.splitext` and `os.listdir`. They still work and take `Path` objects too (`os.fspath(p)` converts to `str`). Prefer `pathlib` in new code.

            Use it when: any code builds, inspects or walks file paths.
        """),
        interview=[
            card("Why prefer `pathlib` over `os.path` string handling?",
                 "Paths become objects with readable attributes (`name`, `suffix`, `parent`), joining with `/` uses the right separator per OS, and common file operations are methods. Standard library functions accept `Path`, so there's no downside.",
                 twists=["What does `Path('/app/uploads') / '/etc/passwd'` evaluate to, and why is that dangerous?"]),
            card("A script opens `data/input.csv` and works from the repo root but fails when run from elsewhere. Why, and how do you fix it?",
                 "Relative paths resolve against the current working directory, not the script's location. Build the path from `Path(__file__).resolve().parent / \"data\" / \"input.csv\"`.",
                 twists=["Does `Path('x.txt').resolve()` depend on where the script file lives?"]),
            card("How do you find every `.py` file under a folder?",
                 "`Path(root).rglob(\"*.py\")`, or `glob(\"**/*.py\")`. To skip folders such as `.venv`, use `Path.walk()` (3.12+) or `os.walk` and prune the `dirs` list in place.",
                 twists=["Why must you modify `dirs` in place (`dirs[:] = ...`) rather than reassigning it?"]),
            card("What's the difference between `resolve()` and `absolute()`?",
                 "`absolute()` just prepends the working directory. `resolve()` also collapses `..` and follows symlinks, giving the canonical path, which is what you need for security checks."),
            card("How do you stop a user-supplied filename from escaping an upload folder?",
                 "Join it to the base, call `resolve()`, and reject the result unless `resolved.is_relative_to(base.resolve())`. That catches `../` sequences, absolute paths and symlink tricks.",
                 twists=["Is checking `'..' not in filename` enough? What does it miss?"],
                 trap=True),
        ],
        checks=[
            predict(r"""
                from pathlib import PurePosixPath as P
                p = P("/srv/data/report.tar.gz")
                print(p.name, p.stem, p.suffix, p.suffixes)
                print(p.parent.name, p.with_suffix(".zip").name)
            """, ["report.tar.gz report.tar .gz ['.tar', '.gz']\ndata report.tar.zip",
                  "report.tar.gz report .tar.gz ['.tar', '.gz']\ndata report.zip",
                  "report.tar.gz report.tar .gz ['.gz']\nsrv report.tar.zip",
                  "report.tar.gz report .gz ['.tar', '.gz']\ndata report.zip"], 0,
                "`suffix` and `stem` split at the last dot only, and `with_suffix` replaces just that last suffix."),
            predict(r"""
                from pathlib import PurePosixPath as P
                base = P("/app/uploads")
                print(base / "img" / "a.png")
                print(base / "/etc/passwd")
            """, ["/app/uploads/img/a.png\n/etc/passwd", "/app/uploads/img/a.png\n/app/uploads/etc/passwd",
                  "/app/uploads/img/a.png\nError: ValueError", "app/uploads/img/a.png\n/app/uploads//etc/passwd"], 0,
                "An absolute right-hand side replaces the whole left side when joining."),
            review("An AI wrote this upload handler. What's the most serious problem?",
                   "from pathlib import Path\n\nUPLOADS = Path(\"/srv/uploads\")\n\ndef save(filename: str, data: bytes) -> None:\n    (UPLOADS / filename).write_bytes(data)",
                   ["Line 6: a name like `../../etc/cron.d/job` or `/etc/passwd` writes outside the uploads folder",
                    "Line 6: `write_bytes` needs an `encoding` argument",
                    "Line 3: `Path` can't hold an absolute path",
                    "Nothing is wrong"], 0,
                   "This is path traversal. Resolve the joined path and refuse it unless it `is_relative_to` the resolved base folder."),
            concept("`Path(\"config.json\").read_text()` is called inside `/home/me/app/main.py`, launched as `python app/main.py` from `/home/me`. Which file is read?",
                    ["/home/me/config.json", "/home/me/app/config.json", "Whichever exists of the two", "It raises, because relative paths aren't allowed"], 0,
                    "Relative paths resolve against the working directory (`/home/me`), not the script's folder."),
        ],
        docs="https://docs.python.org/3/library/pathlib.html",
    ),
    topic(
        "files-json-csv", "JSON and CSV", "core", 3, 5, 22,
        covers=[
            "json.dumps/loads work on strings; json.dump/load work on files",
            "Type mapping: dict, list, str, int, float, True/False, None to object, array, string, number, true/false, null",
            "Round-trip losses: tuples become lists, non-string keys become strings",
            "indent, sort_keys, separators and ensure_ascii=False",
            "default= for datetime, Decimal, set and dataclasses; TypeError otherwise",
            "object_hook and parse_float=Decimal when decoding",
            "JSONDecodeError is a ValueError with line and column",
            "NaN and Infinity are written by default but aren't valid JSON; allow_nan=False",
            "JSON Lines for streaming records",
            "csv.reader/writer and DictReader/DictWriter",
            "Open CSV files with newline='' and an explicit encoding (utf-8-sig for Excel)",
            "Every CSV field is a str; convert types yourself",
            "Quoting: commas, quotes and newlines inside fields; never split(',')",
            "delimiter='\\t' for TSV, writeheader(), extrasaction",
            "json is safe on untrusted input; pickle is not",
        ],
        brief=md(r"""
            - `dumps`/`loads` work on strings, `dump`/`load` on files. The `s` means string.
            - `None` becomes `null`, `True` `true`; tuples come back as lists and keys as strings: `{1: 2}` returns as `{"1": 2}`.
            - Output: `indent=2`, `sort_keys=True`, `separators=(",", ":")`, `ensure_ascii=False` (keep `é`).
            - Sets, `datetime` and `Decimal` raise `TypeError`; pass `default=`. Decode with `object_hook=` or `parse_float=Decimal`.
            - Bad input raises `json.JSONDecodeError` (a `ValueError`). `NaN` is written unless `allow_nan=False`. Stream records as JSON Lines.
            - `json.loads` is safe on untrusted input; `pickle.loads` is not.
            - CSV: open with `newline=""` and `encoding="utf-8"` (`utf-8-sig` for Excel); use `reader`/`writer` or `DictReader`/`DictWriter` (`writeheader()`, `extrasaction`, `delimiter="\t"`).
            - Every CSV value is a `str`; convert with `int()`/`float()`. The module quotes commas, quotes and newlines.
            - **Trap:** `line.split(",")` breaks on `"Lee, Ann"`; use the `csv` module.
"""),
        deep=md(r"""
            ### JSON basics
            ```python
            import json

            order = {"id": 7, "items": ("pen", "ink"), "paid": True, "note": None, 3: "x"}
            text = json.dumps(order)
            # '{"id": 7, "items": ["pen", "ink"], "paid": true, "note": null, "3": "x"}'
            back = json.loads(text)
            back == order      # False: the tuple became a list and the key 3 became "3"
            ```
            JSON has objects, arrays, strings, numbers, `true`/`false` and `null`. Python maps `dict`, `list`/`tuple`, `str`, `int`/`float`, `bool` and `None` onto them. Keys must be strings: `int`, `float`, `bool` and `None` keys are converted, anything else raises `TypeError`. The round trip is lossy for tuples and non-string keys.

            For files, use `json.dump(obj, f)` and `json.load(f)` with a file opened with `encoding="utf-8"`.

            ### Formatting output
            - `indent=2`: human-readable.
            - `sort_keys=True`: stable output for diffs and hashing.
            - `separators=(",", ":")`: most compact.
            - `ensure_ascii=False`: write `"José"` instead of `"Jos\u00e9"`. The default escapes all non-ASCII.

            ### Types JSON doesn't know
            ```python
            from datetime import date
            from decimal import Decimal

            def encode(o):
                if isinstance(o, (date, Decimal)):
                    return str(o)
                if isinstance(o, set):
                    return sorted(o)
                raise TypeError(f"can't serialise {type(o).__name__}")

            json.dumps({"on": date(2024, 5, 1), "tags": {"b", "a"}}, default=encode)
            # '{"on": "2024-05-01", "tags": ["a", "b"]}'
            ```
            `default` is called for any object the encoder can't handle; return something it can. Dataclasses can go through `dataclasses.asdict()` first. Decoding is the mirror: `object_hook=fn` receives every decoded dict and can turn it into your own type, and `parse_float=Decimal` keeps money exact.

            ### Decoding errors and quirks
            `json.loads("{'a': 1}")` raises `json.JSONDecodeError` (single quotes aren't JSON); it subclasses `ValueError` and has `.lineno` and `.colno`. Python writes `NaN` and `Infinity` by default, which strict parsers in other languages reject; `allow_nan=False` makes that an error. Python ints are exact on both sides, but other languages may read big integers as 64-bit floats.

            For large or streaming data, use **JSON Lines**: one JSON object per line, written with `f.write(json.dumps(rec) + "\n")` and read with `for line in f: json.loads(line)`.

            `json.loads` on untrusted text is safe: it only builds plain data. `pickle.loads` can run arbitrary code and must never see untrusted bytes.

            ### CSV
            ```python
            import csv

            with open("people.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["name", "age"])
                w.writeheader()
                w.writerow({"name": "Lee, Ann", "age": 30})     # written as "Lee, Ann",30

            with open("people.csv", newline="", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    print(row["name"], int(row["age"]) + 1)      # Lee, Ann 31
            ```
            Rules that prevent most CSV bugs:
            - Open with `newline=""`. The module handles line endings itself, including newlines inside quoted fields; without it you get blank rows on Windows.
            - Every value read is a `str`, even `"30"`. Convert explicitly.
            - Let the module quote. Fields containing the delimiter, a quote or a newline get wrapped in quotes and each inner quote is doubled. Splitting on commas can't handle this.
            - `csv.reader` gives lists; `DictReader` uses the header row as keys. `DictWriter` needs `fieldnames`; extra keys raise `ValueError` unless `extrasaction="ignore"`.
            - `delimiter="\t"` reads TSV. Excel-friendly UTF-8 files often want `encoding="utf-8-sig"`, which adds or strips the byte-order mark.
            - Readers stream row by row, so large files use little memory.

            For heavy analysis, `pandas.read_csv` is faster to write, but the `csv` module has no dependencies and gives exact control.

            Use it when: exchanging data with APIs and config (JSON) or spreadsheets and exports (CSV).
        """),
        interview=[
            card("What's the difference between `json.dump` and `json.dumps`?",
                 "`dumps` returns a JSON string; `dump` writes JSON to a file object. Likewise `loads` parses a string and `load` reads from a file.",
                 twists=["You call `json.load(text)` on a string. What happens?"]),
            card("What changes when you round-trip `{1: (2, 3)}` through `json.dumps` and `json.loads`?",
                 "You get `{'1': [2, 3]}`: JSON object keys are always strings and arrays come back as lists. Code comparing the result to the original fails.",
                 twists=["Why might a cache keyed by integer IDs suddenly miss every lookup after being saved to JSON?"],
                 trap=True),
            card("How do you serialise a `datetime` or a `set` to JSON?",
                 "Pass `default=fn` to `json.dumps`, where `fn` returns a JSON-friendly value (an ISO string, a sorted list) and raises `TypeError` for anything else. Or subclass `json.JSONEncoder` and override `default`.",
                 twists=["`json.dumps({'tags': {'a'}})` fails. What's the error type and why?"]),
            card("Why shouldn't you parse CSV with `line.split(',')`?",
                 "Fields can contain commas, quotes and even newlines inside quotes. The `csv` module implements the quoting rules; splitting corrupts such rows.",
                 twists=["Why must you open the file with `newline=''` when using the `csv` module?"]),
            card("Is it safe to load JSON or pickle from an untrusted source?",
                 "`json.loads` only creates dicts, lists, strings, numbers, booleans and `None`, so it is safe (watch memory on huge input). `pickle.loads` can execute arbitrary code and must never touch untrusted data."),
        ],
        checks=[
            predict(r"""
                import json
                data = {1: (2, 3), "ok": None, "x": True}
                print(json.loads(json.dumps(data)))
            """, ["{'1': [2, 3], 'ok': None, 'x': True}", "{1: (2, 3), 'ok': None, 'x': True}",
                  "{'1': [2, 3], 'ok': 'null', 'x': 'true'}", "{1: [2, 3], 'ok': None, 'x': True}"], 0,
                "JSON keys are strings and arrays decode as lists; `null` and `true` map back to `None` and `True`."),
            predict(r"""
                import json
                print(json.dumps({"name": "José", "n": 1.0, "t": (1,)}))
            """, [r'{"name": "Jos\u00e9", "n": 1.0, "t": [1]}', '{"name": "José", "n": 1.0, "t": [1]}',
                  r'{"name": "Jos\u00e9", "n": 1, "t": [1]}', "{'name': 'José', 'n': 1.0, 't': (1,)}"], 0,
                "`ensure_ascii` defaults to `True`, so `é` is escaped. Floats stay floats and tuples become arrays."),
            predict(r"""
                import csv, io
                f = io.StringIO('name,age\n"Lee, Ann",30\n')
                for row in csv.DictReader(f):
                    print(row["name"], row["age"] + "1")
            """, ["Lee, Ann 301", "Lee, Ann 31", "\"Lee Ann\" 301", "Error: TypeError"], 0,
                "The quoted comma stays in the field, and CSV values are strings, so `+ \"1\"` concatenates."),
            review("An AI wrote this to export rows for a spreadsheet. What goes wrong with real data?",
                   "def to_csv(rows, path):\n    with open(path, \"w\", encoding=\"utf-8\") as f:\n        for row in rows:\n            f.write(\",\".join(str(v) for v in row) + \"\\n\")",
                   ["Line 4: values containing commas, quotes or newlines corrupt the file; use `csv.writer`",
                    "Line 2: CSV files must be opened in binary mode",
                    "Line 4: `str()` fails on numbers",
                    "Nothing is wrong"], 0,
                   "A name like `Lee, Ann` becomes two columns. `csv.writer(f).writerows(rows)` with `newline=\"\"` quotes such fields correctly."),
        ],
        skill="py-files-modules",
        docs="https://docs.python.org/3/library/json.html",
    ),
]

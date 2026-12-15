from lib import card, concept, md, predict, review, topic

STAGE = {"no": 3, "id": "functions", "title": "Functions", "goal": "Write reusable functions and know how Python finds names."}

TOPICS = [
    # ------------------------------------------------------------------ fn-basics
    topic(
        "fn-basics", "Defining functions, return values and docstrings", "core", 3, 5, 18,
        covers=[
            "`def` runs at runtime: builds a function object and binds a name",
            "Calling a name before its `def` has run raises NameError",
            "Parameters vs arguments",
            "`f` (the object) vs `f()` (the call)",
            "`return` ends the call; no `return` or a bare `return` gives `None`",
            "Returning several values really returns one tuple",
            "`print` is not `return`",
            "Guard clauses and early return",
            "Docstrings: first statement, `__doc__`, `help()`, PEP 257 shape",
            "Type hints are stored, not enforced",
            "No overloading: a second `def` with the same name replaces the first",
            "Empty bodies with `pass` or `...`",
        ],
        brief=md("""
            - `def name(params):` is a statement. When Python reaches it, it builds a function object and binds `name`. Calling `name` above that line raises `NameError`.
            - Parameters are the names in the `def`; arguments are the values in the call.
            - `f` is the function object; `f()` calls it.
            - `return` leaves immediately. No `return`, or a bare `return`, gives `None`.
            - `return a, b` returns one tuple: `lo, hi = min_max(xs)`.
            - Use early `return`s (guard clauses) to handle bad input first and keep the main path flat.
            - The first statement, if it's a string, is the **docstring**: `f.__doc__`, `help(f)`.
            - Hints like `def f(x: int) -> str` are not checked at runtime; tools such as mypy check them.
            - No overloading: a second `def f` replaces the first.
            - Empty body: `pass` or `...`.
            - **Trap:** a function that only `print`s returns `None`, so `total = f()` is `None`.
        """),
        deep=md('''
            A `def` is ordinary code that runs top to bottom with the rest of the module. Running it creates a **function object** (holding the compiled body, defaults and name) and binds it to a variable. Nothing in the body runs until you call it.

            ```python
            print(greet("Ada"))      # NameError: name 'greet' is not defined

            def greet(name):
                return f"Hi {name}"
            ```

            Because `def` is just assignment, defining the same name twice keeps only the last one. Python has **no overloading** by signature; use default values, `*args`, or `functools.singledispatch` for type-based dispatch.

            ### Return values

            `return expr` ends the call and hands back one object. If execution falls off the end, or hits a bare `return`, the result is `None`. Every path matters: a `return` inside an `if` with no `else` quietly gives `None` on the other path.

            ```python
            def divide(a, b):
                """Return a / b, or None when b is 0."""
                if b == 0:
                    return None          # guard clause: handle the bad case first
                return a / b

            print(divide(6, 3))          # 2.0
            print(divide(1, 0))          # None
            print(divide.__doc__)        # Return a / b, or None when b is 0.
            ```

            "Multiple return values" is a tuple built by the commas, then unpacked by the caller:

            ```python
            def min_max(nums):
                return min(nums), max(nums)

            lo, hi = min_max([3, 1, 4])
            print(lo, hi)                # 1 4
            pair = min_max([3, 1, 4])
            print(pair)                  # (1, 4)
            a, b, c = min_max([3, 1])    # ValueError: not enough values to unpack
            ```

            **`print` vs `return`.** `print` writes text for a human and returns `None`. `return` gives a value to the calling code. The REPL echoes return values, which hides the difference until the function is used inside a bigger expression.

            ### Docstrings

            A docstring is a string literal that is the **first statement** of a function, class or module. Comments are not statements, so a comment line above it doesn't stop it being the docstring. It lives on the object (`f.__doc__`) and powers `help(f)`, IDE tooltips and doc generators. PEP 257 shape: a one-line summary ending in a period; for longer ones, a blank line and then details (arguments, return value, exceptions raised). Comments, by contrast, are thrown away by the compiler.

            ### Type hints

            ```python
            def double(x: int) -> int:
                return x * 2

            print(double("ab"))          # abab  (no error: hints aren't checked)
            print(double.__annotations__)  # {'x': <class 'int'>, 'return': <class 'int'>}
            ```

            Hints are metadata for readers, IDEs and type checkers. Since 3.14 they are evaluated lazily (PEP 649), so a hint can name a class defined later in the file.

            ### Edge cases

            - `x = [3, 1].sort()` makes `x` `None`: in-place methods return `None`.
            - Passing `f()` where a function is expected (`sorted(xs, key=len())`) calls it too early.
            - An empty body is a syntax error; write `pass` or `...` while sketching.

            **Use it when** the same steps appear twice, or a block deserves a name that explains it. Keep functions small, with one job and a clear return value.
        '''),
        interview=[
            card("What does a function return if it has no `return` statement?",
                 "`None`. The same is true for a bare `return` and for any path that falls off the end of the body.",
                 twists=["`x = [3, 1, 2].sort()`. What is `x`, and why?",
                         "A function's only `return` sits inside an `if`. What comes back when the condition is false, and why won't Python warn you?"]),
            card("Can a Python function return multiple values?",
                 "It returns one object. `return a, b` builds a tuple, and the caller unpacks it with `x, y = f()`. The unpacking must match the tuple's length or you get a `ValueError`.",
                 twists=["`def f(): return 1, 2`. What do `a = f()` and `a, b, c = f()` each do?"]),
            card("Does Python support function overloading?",
                 "No. `def` binds a name, so a second `def` with the same name replaces the first. Use default arguments or `*args`, or `functools.singledispatch` to dispatch on the type of the first argument.",
                 twists=["A module defines `area(r)` and later `area(w, h)`. What happens on `area(2)`?"],
                 trap=True),
            card("What is a docstring, and how is it different from a comment?",
                 "A string literal that is the first statement of a function, class or module. It is stored on the object as `__doc__` and used by `help()` and tools. Comments are discarded at compile time.",
                 twists=["If a function's first line is a `#` comment and its second is a string literal, is that string the docstring?",
                         "If the first statement is `x = 1` and the second is a string, what is `f.__doc__`?"]),
            card("Are type hints enforced at runtime?",
                 "No. They're stored in `__annotations__` and checked only by external tools such as mypy or pyright, or by libraries that choose to read them (pydantic, FastAPI).",
                 twists=["`def f(x: int) -> int: return x * 2`. What does `f('ab')` return?"],
                 trap=True),
        ],
        checks=[
            predict("""
                def sign(x):
                    if x > 0:
                        return "pos"
                print(sign(1), sign(-1))
            """, ["pos None", "pos", "pos neg", "Error: TypeError"], 0,
                    "The negative path falls off the end of the function, so it returns `None`."),
            predict("""
                def show(x):
                    print(x * 2)
                r = show(3)
                print(r)
            """, ["6\nNone", "6\n6", "None", "6"], 0,
                    "`show` prints 6 and returns `None`, so `r` is `None`."),
            predict("""
                def double(x: int) -> int:
                    return x * 2
                print(double("ab"))
            """, ["abab", "Error: TypeError", "4", "ab2"], 0,
                    "Type hints aren't checked at runtime. `\"ab\" * 2` is string repetition."),
            review("An AI wrote this to check that every number is positive. What's wrong?",
                   """
                   def all_positive(nums):
                       for n in nums:
                           if n > 0:
                               return True
                           return False
                   """,
                   ["Line 5: `return False` sits inside the loop, so only the first number is checked",
                    "Line 3: should be `n >= 0`",
                    "Line 1: needs type hints to work",
                    "Nothing is wrong"], 0,
                   "Both returns run on the first iteration. Also, an empty list returns `None`. Use `return all(n > 0 for n in nums)`."),
        ],
        skill="py-functions",
        docs="https://docs.python.org/3/tutorial/controlflow.html#defining-functions",
    ),

    # ------------------------------------------------------------------ fn-arguments
    topic(
        "fn-arguments", "Positional, keyword and default arguments, / and *", "core", 3, 5, 22,
        covers=[
            "Positional arguments match by order",
            "Keyword arguments match by name; positional ones must come first in a call",
            "Default values make a parameter optional",
            "A parameter without a default can't follow one with a default",
            "Positional-only parameters before `/`",
            "Keyword-only parameters after `*`",
            "Full order: positional-only, `/`, normal, `*`, keyword-only",
            "Binding errors: missing, too many, multiple values, unexpected keyword",
            "Pass-by-object-reference: mutating vs rebinding a parameter",
            "Defaults are evaluated once, at `def` time",
            "Why `/` exists: renaming freedom and name clashes with `**kwargs`",
            "Keyword-only flags for booleans and options",
        ],
        brief=md("""
            - Positional arguments fill parameters left to right; keyword ones match by name. In a call, positional come first: `f(1, b=2)`, never `f(b=2, 1)`.
            - `def f(a, b=2)` makes `b` optional. `def f(a=1, b)` is a `SyntaxError`.
            - Before `/`: **positional-only**. After `*`: **keyword-only**. Full order: `def f(p, /, n, *, k)`.
            - Mismatches raise `TypeError`: missing argument, too many positional, "multiple values for argument", unexpected keyword.
            - Python passes **references to objects**. Mutating a parameter (`lst.append`) changes the caller's object; rebinding it (`lst = []`) does not.
            - Defaults are evaluated once, when `def` runs (see the mutable default trap).
            - Make boolean flags keyword-only so calls read `save(doc, overwrite=True)`.
            - **Trap:** `def f(a, b)` then `f(1, a=2)` is a `TypeError`: `a` gets two values.
        """),
        deep=md("""
            When you call a function, Python binds arguments to parameters in a fixed order:

            1. Positional arguments fill parameters left to right.
            2. Keyword arguments fill parameters by name.
            3. Anything still empty takes its default.
            4. Anything still empty after that, or filled twice, or unknown, raises `TypeError`.

            ```python
            def connect(host, port=5432, *, timeout=10, ssl=True):
                return f"{host}:{port} t={timeout} ssl={ssl}"

            connect("db")                    # 'db:5432 t=10 ssl=True'
            connect("db", 6543, timeout=3)   # 'db:6543 t=3 ssl=True'
            connect(port=1, host="db")       # 'db:1 t=10 ssl=True'  (order doesn't matter by name)
            connect("db", 6543, 3)           # TypeError: takes from 1 to 2 positional arguments but 3 were given
            connect("db", host="x")          # TypeError: got multiple values for argument 'host'
            ```

            A parameter without a default can't come after one with a default (`def f(a=1, b)`), because positional filling could never leave `a` empty while setting `b`. After a bare `*` the rule is lifted: `def f(a=1, *, b)` is legal and `b` is required by name.

            ### `/` and `*`

            - **Keyword-only** (after `*`) forces callers to name the argument. Use it for options and boolean flags, where `resize(img, 200, 100, True)` would be unreadable.
            - **Positional-only** (before `/`, Python 3.8+) forbids naming the argument. You can rename it later without breaking callers, and the name stays free for `**kwargs`. Many built-ins work this way: `len(obj=[1])` is a `TypeError`.

            ```python
            def clamp(x, /, lo=0, hi=1):
                return max(lo, min(x, hi))

            clamp(5, hi=3)        # 3
            clamp(x=5)            # TypeError: positional-only argument passed as keyword

            def record(name, /, **fields):
                return name, fields

            record("ann", name="x")   # ('ann', {'name': 'x'}): no clash, thanks to /
            ```

            ### Pass-by-object-reference

            Python is neither "by value" nor "by reference" in the C++ sense. A parameter is a new local name bound to the **same object** the caller passed (often called call by sharing). What you do with the name decides what the caller sees:

            ```python
            def add_item(items, x):
                items.append(x)      # mutates the shared list: caller sees it

            def reset(items):
                items = []           # rebinds the local name only

            nums = [1]
            add_item(nums, 2)
            reset(nums)
            print(nums)              # [1, 2]
            ```

            Ints, strings and tuples are immutable, so a function can never change the caller's `int`; `n += 1` just rebinds the local `n`. Watch `+=` on a list: it extends **in place**, so the caller sees it, while `items = items + [x]` builds a new list and the caller doesn't.

            ### Gotchas

            - Defaults are evaluated once at definition time, not per call. That's what makes `def f(x=[])` dangerous.
            - Positional booleans are a bug magnet: inserting a new parameter in the middle silently shifts every positional call. Keyword-only prevents that.
            - Error messages name the problem: "missing 1 required positional argument", "got an unexpected keyword argument", "got multiple values for argument".

            **Use it when** designing any function others will call: required inputs positional, options keyword-only, and `/` for parameters whose names are an implementation detail.
        """),
        interview=[
            card("Is Python pass-by-value or pass-by-reference?",
                 "Neither: it passes object references (call by sharing). The parameter is a new name for the caller's object. Mutating that object is visible to the caller; rebinding the parameter is not.",
                 twists=["A function runs `lst += [4]` on its parameter. Does the caller's list change? What if it runs `lst = lst + [4]` instead?",
                         "Why can no function increment an `int` variable the caller passed in?"],
                 trap=True),
            card("What do `/` and `*` mean in a parameter list?",
                 "Parameters before `/` are positional-only; parameters after `*` are keyword-only. Between them, either style works.",
                 twists=["In `def f(a, /, **kw)`, is `f(1, a=2)` legal? What is `kw`?",
                         "Why would a library author make a parameter positional-only?"]),
            card("Why is `def f(a=1, b):` a SyntaxError?",
                 "Positional arguments fill left to right, so there'd be no way to pass `b` positionally while leaving `a` at its default. Parameters with defaults must come after those without, unless the later ones are keyword-only.",
                 twists=["Is `def f(a=1, *, b):` legal? Is `b` required?"]),
            card("What errors can a call raise when arguments don't fit the signature?",
                 "All `TypeError`: missing required argument, too many positional arguments, multiple values for one argument, or an unexpected keyword.",
                 twists=["`def f(a, b): ...`. What does `f(1, a=2)` raise, and why isn't it a 'missing b' error?"]),
        ],
        checks=[
            predict("""
                def f(a, b=2, *, c=3):
                    return a + b + c
                print(f(1, c=10), f(1, 1))
            """, ["13 5", "13 4", "14 5", "Error: TypeError"], 0,
                    "`f(1, c=10)` is 1+2+10. `f(1, 1)` is 1+1+3."),
            predict("""
                def f(a, b):
                    return a - b
                print(f(b=1, a=5))
                print(f(5, a=1))
            """, ["4\nError: TypeError", "4\n4", "-4\nError: TypeError", "4\n-4"], 0,
                    "Keywords can come in any order. In the second call `5` already fills `a`, so `a=1` gives it a second value."),
            predict("""
                def change(nums, n):
                    nums += [n]
                    n += 1
                a, x = [1], 1
                change(a, x)
                print(a, x)
            """, ["[1, 1] 1", "[1] 1", "[1, 1] 2", "[1] 2"], 0,
                    "`+=` extends the shared list in place. `n += 1` rebinds a local name to a new int; the caller's `x` is untouched."),
            review("An AI wrote this thumbnail call. What's wrong?",
                   """
                   def resize(img, width, height=None, keep_ratio=True):
                       ...

                   thumb = resize(photo, 200, False)
                   """,
                   ["Line 4: `False` lands in `height`, not `keep_ratio`; make `keep_ratio` keyword-only",
                    "Line 1: `None` can't be a default",
                    "Line 4: positional arguments must be named",
                    "Nothing is wrong"], 0,
                   "Positional filling puts `False` into `height`, and `keep_ratio` stays `True`. Adding `*` before `keep_ratio` would have turned this into a loud `TypeError`."),
        ],
        skill="py-functions",
        docs="https://docs.python.org/3/tutorial/controlflow.html#special-parameters",
    ),

    # ------------------------------------------------------------------ fn-varargs
    topic(
        "fn-varargs", "*args, **kwargs and argument unpacking", "interview", 3, 5, 20,
        covers=[
            "`*args` packs extra positional arguments into a tuple",
            "`**kwargs` packs extra keyword arguments into a dict (insertion-ordered)",
            "The names are convention; the stars do the work",
            "Parameters after `*args` are keyword-only",
            "Full order: positional, defaults, `*args`, keyword-only, `**kwargs`",
            "Unpacking in a call: `f(*seq)` and `f(**mapping)`",
            "Several unpackings in one call",
            "Duplicate keys from `**` in a call raise TypeError",
            "`**` in a call needs string keys",
            "Forwarding arguments through wrappers",
            "Unpacking in literals: `[*a, *b]`, `{**d1, **d2}` (last wins)",
            "Starred assignment: `first, *rest = seq`",
        ],
        brief=md("""
            - `def f(*args)` collects extra positional arguments into a **tuple**; `def f(**kwargs)` collects extra keywords into a **dict**.
            - Only the stars matter: `*parts` and `**opts` work the same.
            - Anything after `*args` is keyword-only: `def log(*msgs, sep=" ")`.
            - Order: `def f(a, b=1, *args, c, d=2, **kwargs)`.
            - In a call the stars **unpack**: `f(*[1, 2])` is `f(1, 2)`; `f(**{"x": 1})` is `f(x=1)`. Several are allowed: `f(*a, *b, **c, **d)`.
            - Wrappers forward everything with `fn(*args, **kwargs)`.
            - Literals unpack too: `[*a, *b]`, `{**base, **override}` (later keys win).
            - `first, *rest = [1, 2, 3]` gives `rest == [2, 3]` (a list).
            - **Trap:** `f(**d1, **d2)` with a shared key is a `TypeError`, while `{**d1, **d2}` silently keeps the last value.
        """),
        deep=md("""
            ### Packing in a definition

            ```python
            def log(level, *parts, sep=" ", **meta):
                print(level, sep.join(map(str, parts)), meta)

            log("INFO", "user", 42, "logged in", ip="10.0.0.1")
            # INFO user 42 logged in {'ip': '10.0.0.1'}
            ```

            After positional parameters are filled, leftover positional arguments go into `parts` as a tuple (empty if none). Leftover keyword arguments that match no parameter go into `meta` as a dict, in the order they were passed. `sep` comes after `*parts`, so it can only be passed by name: there's no way for a positional argument to reach it. That's the same rule as a bare `*`, which is just `*args` without a name.

            The full order of parameter kinds is fixed:

            ```text
            def f(pos_only, /, normal, default=1, *args, kw_only, kw_default=2, **kwargs)
            ```

            ### Unpacking in a call

            ```python
            point = (3, 4)
            opts = {"sep": "-"}
            print(*point, **opts)          # 3-4

            def area(w, h):
                return w * h
            area(*point)                   # 12
            area(**{"w": 2, "h": 5})       # 10
            area(*[1], **{"h": 9})         # 9
            ```

            `*` accepts any iterable (a string unpacks into characters, a dict into its keys); `**` needs a mapping with string keys. You can use several of each in one call. Keys must not repeat, and must not collide with arguments given another way:

            ```python
            a = {"x": 1, "y": 2}
            b = {"y": 3}
            {**a, **b}        # {'x': 1, 'y': 3}   literal: last wins
            dict(**a, **b)    # TypeError: got multiple values for keyword argument 'y'
            ```

            ### Forwarding through a wrapper

            `*args, **kwargs` lets a wrapper pass along whatever the caller gave, which is the core of every decorator:

            ```python
            def retry(fn, *args, times=3, **kwargs):
                for attempt in range(times):
                    try:
                        return fn(*args, **kwargs)
                    except ConnectionError:
                        if attempt == times - 1:
                            raise
            ```

            Gotcha: `times` is consumed by `retry`. If `fn` also takes a `times` keyword, the caller can never pass it through. Pick distinctive names for wrapper options, or accept them as a separate dict.

            ### Starred assignment

            ```python
            first, *middle, last = range(5)
            print(first, middle, last)     # 0 [1, 2, 3] 4
            head, *tail = "a"              # tail == []
            ```

            The starred target always becomes a list, possibly empty. Only one star per assignment.

            ### Edge cases

            - `args` is a tuple: `args.append(...)` fails. Convert with `list(args)`.
            - `def average(*nums)` called as `average(scores)` receives one argument, a list. Call `average(*scores)`.
            - `**kwargs` hides typos: `connect(tiemout=5)` is accepted silently. Prefer explicit keyword-only parameters when the options are known.
            - Since 3.12, `**kwargs: Unpack[TypedDict]` lets type checkers check the keys (PEP 692).

            **Use it when** writing wrappers, decorators and APIs that take a variable number of items, like `print`. For fixed options, explicit parameters are clearer and catch mistakes.
        """),
        interview=[
            card("What are `*args` and `**kwargs`?",
                 "`*args` collects extra positional arguments into a tuple; `**kwargs` collects extra keyword arguments into a dict. The names are convention; the `*` and `**` do the work.",
                 twists=["Inside `def f(*args)`, can you call `args.append(1)`?",
                         "What is `kwargs` when the caller passes no keywords: `None` or something else?"]),
            card("What's the difference between `*` in a `def` and `*` in a call?",
                 "In a `def` it packs leftover positional arguments into a tuple (or, bare, marks the start of keyword-only parameters). In a call it unpacks an iterable into separate positional arguments.",
                 twists=["`def f(*, a)` vs `def f(*a)`: what does each accept?",
                         "What does `print(*'abc')` print, and what does `f(*{'x': 1})` pass?"]),
            card("Merging two dicts with `{**a, **b}` works. Why does `f(**a, **b)` sometimes fail?",
                 "In a literal, later keys overwrite earlier ones. In a call, each keyword can only be given once, so a key present in both raises `TypeError: got multiple values for keyword argument`.",
                 trap=True),
            card("Why do wrappers and decorators use `*args, **kwargs`?",
                 "So they accept any signature and forward the call unchanged with `fn(*args, **kwargs)`.",
                 twists=["A wrapper is `def wrapper(*args, timeout=5, **kwargs)` and calls `fn(*args, **kwargs)`. What silently breaks if `fn` itself takes `timeout`?"]),
        ],
        checks=[
            predict("""
                def f(a, *args, b=0, **kw):
                    print(a, args, b, kw)
                f(1, 2, 3, b=4, c=5)
            """, ["1 (2, 3) 4 {'c': 5}", "1 [2, 3] 4 {'c': 5}", "1 (2, 3, 4) 0 {'c': 5}", "1 (2, 3) 4 {'b': 4, 'c': 5}"], 0,
                    "Extra positionals become a tuple. `b` is keyword-only and matches by name, so it's not in `kw`."),
            predict("""
                a = {"x": 1, "y": 2}
                b = {"y": 3}
                print({**a, **b})
                print(dict(**a, **b))
            """, ["{'x': 1, 'y': 3}\nError: TypeError", "{'x': 1, 'y': 3}\n{'x': 1, 'y': 3}", "{'x': 1, 'y': 2}\nError: TypeError", "Error: TypeError"], 0,
                    "A dict literal lets the later key win. A call can't receive the keyword `y` twice."),
            predict("""
                def f(*args):
                    return len(args)
                print(f([1, 2, 3]), f(*[1, 2, 3]), f(*"hi"))
            """, ["1 3 2", "3 3 2", "1 3 1", "3 3 1"], 0,
                    "A list is one argument unless unpacked. `*\"hi\"` unpacks into two characters."),
            review("An AI wrote this helper. What's wrong?",
                   """
                   def average(*nums):
                       return sum(nums) / len(nums)

                   scores = [80, 90, 70]
                   print(average(scores))
                   """,
                   ["Line 5: `scores` arrives as one argument, so `nums` is `([80, 90, 70],)`; call `average(*scores)`",
                    "Line 2: `nums` is a list, so `len` is wrong",
                    "Line 1: `*nums` must be called `*args`",
                    "Nothing is wrong"], 0,
                   "`sum` then tries `0 + [80, 90, 70]` and raises `TypeError`. Also `average()` divides by zero; either take a list parameter or guard the empty case."),
        ],
        skill="py-functions",
        docs="https://docs.python.org/3/tutorial/controlflow.html#arbitrary-argument-lists",
    ),

    # ------------------------------------------------------------------ fn-mutable-default
    topic(
        "fn-mutable-default", "The mutable default argument trap", "interview", 3, 4, 15,
        covers=[
            "Defaults are evaluated once, when `def` runs",
            "Every call that uses the default shares the same object",
            "Defaults live in `f.__defaults__` and `f.__kwdefaults__`",
            "Lists, dicts, sets and any mutable object are affected",
            "Fix: `None` default, create the object inside",
            "Custom sentinel when `None` is a valid value",
            "Why `x = x or []` is subtly wrong",
            "Immutable but stale defaults: `datetime.now()`, `time.time()`",
            "Deliberate use as a cache, and why `functools.cache` is better",
            "Same root cause: class attributes, `[[]] * n`",
            "Dataclasses reject mutable defaults: use `field(default_factory=list)`",
            "Linters flag it (Ruff / flake8-bugbear B006)",
        ],
        brief=md("""
            - Default values are evaluated **once**, when `def` runs, and stored in `f.__defaults__`.
            - So `def add(x, items=[])` hands the **same list** to every call that omits `items`; it keeps growing.
            - Fix: `items=None`, then `if items is None: items = []`.
            - If `None` is a meaningful value, use a private sentinel: `_MISSING = object()`.
            - Don't write `items = items or []`: a caller's empty list gets replaced and never filled.
            - Immutable defaults go stale too: `def log(at=datetime.now())` stamps every call with import time.
            - Same root cause: `class Cart: items = []` shares one list across instances. Dataclasses refuse it: use `field(default_factory=list)`.
            - **Trap:** the bug hides in tests that call the function once, and appears in production on the second call.
        """),
        deep=md("""
            ### Why it happens

            The default expression runs when Python executes the `def` statement, not when you call the function. The resulting object is stored on the function and reused whenever the argument is omitted.

            ```python
            def add_tag(tag, tags=[]):
                tags.append(tag)
                return tags

            print(add_tag("a"))            # ['a']
            print(add_tag("b"))            # ['a', 'b']   same list again
            print(add_tag("c", []))        # ['c']        caller's own list: fine
            print(add_tag.__defaults__)    # (['a', 'b'],)
            ```

            Nothing is wrong with lists themselves; the problem is one object shared across calls, combined with mutation. An immutable default (`0`, `""`, `()`, `None`) can't be changed in place, so sharing it is harmless.

            ### The standard fix

            ```python
            def add_tag(tag, tags=None):
                if tags is None:
                    tags = []
                tags.append(tag)
                return tags
            ```

            Test with `is None`, not truthiness. `tags = tags or []` looks shorter but replaces any falsy argument: a caller who passes their own empty list expecting it to be filled gets a fresh list instead, and theirs stays empty.

            When `None` is itself a valid value, use a sentinel that no caller can pass by accident:

            ```python
            _MISSING = object()

            def get(d, key, default=_MISSING):
                if key in d:
                    return d[key]
                if default is _MISSING:
                    raise KeyError(key)
                return default
            ```

            ### Stale defaults

            The once-only rule applies to any expression:

            ```python
            from datetime import datetime

            def make_event(name, created=datetime.now()):   # runs once, at import
                return {"name": name, "created": created}
            ```

            Every event gets the same timestamp. Use `created=None` and compute it inside.

            ### Same bug, other places

            - **Class attributes**: `class Cart: items = []` creates one list on the class, shared by every instance that appends to `self.items`. Create it in `__init__`.
            - **`[[]] * 3`** makes three references to one inner list.
            - **Dataclasses** raise `ValueError` at class creation for a list, dict or set default; write `tags: list = field(default_factory=list)`.

            ### Deliberate use

            Old code sometimes uses `def fib(n, _memo={})` as a cache. It works, but the cache is unbounded, can't be cleared from outside, and confuses readers. `functools.cache` or `lru_cache(maxsize=...)` says the same thing clearly.

            Linters catch this: Ruff and flake8-bugbear report it as B006 (and B008 for function calls in defaults). Turn those rules on.

            **Use it when** you read any signature: a `[]`, `{}`, `set()` or function call after `=` in a `def` is worth a second look.
        """),
        interview=[
            card("Why is `def f(x, lst=[])` a bug?",
                 "The default list is created once, when `def` runs, and the same object is reused by every call that omits `lst`. Mutations accumulate across calls.",
                 twists=["`def f(n, acc=[]): acc.append(n); return acc`. What does `print(f(1), f(2, []), f(3))` print? (Careful: when does `print` see the lists?)"],
                 trap=True),
            card("How do you fix it, and when is `None` not enough?",
                 "Default to `None` and create the object inside with `if lst is None: lst = []`. If `None` is a legitimate input, use a private sentinel like `_MISSING = object()` and compare with `is`.",
                 twists=["Why is `lst = lst or []` subtly worse than `if lst is None`?"]),
            card("Is the problem the list, or when the default is evaluated?",
                 "When it's evaluated. Any default is computed once; mutable ones show it by accumulating, and computed ones like `datetime.now()` show it by going stale.",
                 twists=["`def stamp(t=time.time()): return t`. Floats are immutable, so what's wrong?"]),
            card("Where else does 'one object created once, shared by everyone' bite?",
                 "Class attributes like `items = []` shared by all instances, `[[]] * n` grids, and dataclass fields, which is why dataclasses demand `field(default_factory=list)`.",
                 twists=["Why does `@dataclass class C: tags: list = []` fail when the class is created, while a plain class with `tags = []` doesn't?"]),
        ],
        checks=[
            predict("""
                def f(n, acc=[]):
                    acc.append(n)
                    return acc
                print(f(1), f(2, []), f(3))
            """, ["[1, 3] [2] [1, 3]", "[1] [2] [1, 3]", "[1] [2] [3]", "[1] [2, 1] [1, 2, 3]"], 0,
                    "`f(1)` and `f(3)` return the same default list object. All arguments are evaluated before `print` runs, so both show `[1, 3]`."),
            predict("""
                def fill(items=None):
                    items = items or []
                    items.append(1)
                    return items
                mine = []
                fill(mine)
                print(mine)
            """, ["[]", "[1]", "None", "Error: AttributeError"], 0,
                    "`[]` is falsy, so `or` swaps in a new list. The caller's list is never touched. Use `if items is None`."),
            review("An AI wrote this to cache user lookups. What's wrong?",
                   """
                   def get_user(user_id, cache={}):
                       if user_id not in cache:
                           cache[user_id] = db.fetch(user_id)
                       return cache[user_id]
                   """,
                   ["Line 1: the dict lives for the whole process, so it grows forever and serves stale users",
                    "Line 2: `not in` on a dict is O(n)",
                    "Line 3: `db.fetch` runs on every call",
                    "Nothing is wrong"], 0,
                   "The shared default is a hidden global cache with no size limit or invalidation. Use `functools.lru_cache(maxsize=...)` or a real cache with expiry."),
            review("An AI wrote this event factory. What's wrong?",
                   """
                   from datetime import datetime

                   def make_event(name, created=datetime.now()):
                       return {"name": name, "created": created}
                   """,
                   ["Line 3: `datetime.now()` runs once at import, so every event gets the same time",
                    "Line 3: `datetime` objects are mutable, so events share and change one timestamp",
                    "Line 4: should return a tuple",
                    "Nothing is wrong"], 0,
                   "The default is computed once when `def` runs. `datetime` is immutable, so the problem is staleness, not mutation. Default to `None` and call `now()` inside."),
        ],
        skill="pyi-mutability",
        docs="https://docs.python.org/3/reference/compound_stmts.html#function-definitions",
    ),

    # ------------------------------------------------------------------ fn-scope
    topic(
        "fn-scope", "Scope, LEGB, global and nonlocal", "interview", 3, 5, 22,
        covers=[
            "LEGB lookup order: Local, Enclosing, Global, Built-in",
            "Names are looked up when the code runs, not when the function is defined",
            "Scopes come from functions, modules, classes and comprehensions; `if`/`for`/`while`/`with` make none",
            "Any assignment in a function makes that name local for the whole body (decided at compile time)",
            "UnboundLocalError, including assignments that never run",
            "`x += 1`, `for x in`, `import x`, `def x` and `del x` all count as assignment",
            "`global` rebinds a module-level name",
            "`nonlocal` rebinds an enclosing function's name and needs an existing binding",
            "Mutating a global object needs no declaration",
            "'Global' means module-level, not program-wide",
            "Shadowing built-ins like `list`, `id`, `sum`",
            "Class bodies are not enclosing scopes for methods or comprehensions",
            "Comprehension variables don't leak; `for` loop variables do",
            "`except E as e` deletes `e` when the block ends",
        ],
        brief=md("""
            - Python looks a name up in **L**ocal, **E**nclosing functions, **G**lobal (the module), then **B**uilt-ins. First hit wins, checked at call time.
            - Only functions, modules, classes and comprehensions create scopes. A variable set inside `if` or `for` is visible after it.
            - If a function assigns a name **anywhere** (`=`, `+=`, `for`, `import`, `def`), that name is local for the whole body. Reading it before the assignment raises **UnboundLocalError**.
            - `global x` lets a function rebind a module-level `x`; `nonlocal x` rebinds `x` in the nearest enclosing function.
            - Mutating is not rebinding: `cache.append(1)` on a global list needs no `global`.
            - Naming a variable `list` or `sum` shadows the built-in in that scope.
            - Methods can't see class attributes by bare name; use `self.attr` or `Cls.attr`.
            - **Trap:** `x = 1; def f(): print(x); x = 2` fails on the `print` line, even though the assignment comes later.
        """),
        deep=md("""
            ### How Python decides where a name lives

            The compiler looks at each function body before it runs. Every name that is **assigned** anywhere in the body becomes local to that function, for the whole body. Everything else is looked up through the enclosing functions, then the module's globals, then `builtins`.

            ```python
            x = 10

            def f():
                print(x)     # UnboundLocalError: cannot access local variable 'x'
                x = 5        # this line makes x local everywhere in f

            def g():
                if False:
                    x = 5    # never runs, but still makes x local
                return x     # UnboundLocalError
            ```

            Assignment includes `=`, augmented assignment (`x += 1`), `for x in ...`, `with ... as x`, `import x`, `def x` / `class x`, and `del x`. That's why a counter written as `count += 1` inside a function fails: `+=` reads then writes, and the write makes `count` local.

            ### `global` and `nonlocal`

            ```python
            hits = 0
            def record():
                global hits
                hits += 1               # rebinds the module-level name

            def make_counter():
                n = 0
                def inc():
                    nonlocal n          # rebinds n in make_counter's scope
                    n += 1
                    return n
                return inc
            ```

            `nonlocal` only searches enclosing **functions**. If none of them binds the name, it's a `SyntaxError` ("no binding for nonlocal 'n' found"); it never reaches module globals. "Global" itself means one module: another module's `hits` is a different variable, reached as `othermod.hits`.

            You need neither keyword to **mutate** an object: `registry.append(x)` or `config["debug"] = True` only reads the name `registry`. Prefer passing values in and returning results over `global`; shared mutable state is hard to test.

            ### Lookup happens at call time

            ```python
            def outer():
                x = "first"
                def inner():
                    return x
                x = "second"
                return inner()

            print(outer())    # second
            ```

            `inner` remembers the variable, not the value it had when `inner` was defined.

            ### Blocks, comprehensions and classes

            - `for i in range(3): pass` leaves `i == 2` afterwards. A comprehension's `i` stays inside the comprehension.
            - A class body is a scope, but **not** an enclosing scope for functions or comprehensions defined in it:

            ```python
            class Config:
                base = 10
                ok = [i for i in range(base)]       # fine: the first iterable is evaluated in class scope
                bad = [base * i for i in range(3)]  # NameError: name 'base' is not defined
            ```

            Methods hit the same wall, which is why you write `self.base`.

            - `except ValueError as e:` deletes `e` when the block ends (to avoid a reference cycle through the traceback). If `e` existed before, it's gone afterwards. Copy it to another name if you need it later.

            ### Shadowing built-ins

            `list = [1, 2]` at module level hides the built-in `list` for the entire module, and the later `list("abc")` fails with `TypeError: 'list' object is not callable`. Built-in names are just the last stop in LEGB; nothing protects them.

            **Use it when** you see `UnboundLocalError`, a "not callable" error on a built-in name, or a function that seems to ignore a variable you changed.
        """),
        interview=[
            card("What is LEGB?",
                 "The order Python searches for a name: Local, Enclosing function scopes, Global (module), Built-in. The search happens each time the name is used.",
                 twists=["`def f(): return len`. After `f` is defined, the module runs `len = 5`. What does `f()` return?",
                         "Does `if` or `for` create a new scope? After `[i for i in range(3)]`, is `i` defined? After `for i in range(3): pass`?"]),
            card("Why does this raise UnboundLocalError: `x = 1` then `def f(): print(x); x = 2`?",
                 "Because `x` is assigned in `f`, the compiler makes `x` local for the whole function. The `print` reads the local `x` before it has a value.",
                 twists=["Move `x = 2` into an `if False:` block that never runs. Does the error go away?",
                         "`total = 0; def add(n): total += n`. Which line fails, and is it a NameError?"],
                 trap=True),
            card("What's the difference between `global` and `nonlocal`?",
                 "`global x` binds `x` in the module namespace. `nonlocal x` binds `x` in the nearest enclosing function that already defines it. Both are needed only to rebind, not to mutate.",
                 twists=["Can `nonlocal` refer to a module-level variable?",
                         "Does `items.append(1)` on a module-level list inside a function need `global items`?"]),
            card("Why can't a method or a comprehension in a class body see class attributes by bare name?",
                 "Class bodies don't act as enclosing scopes for nested functions, and comprehensions are function scopes. Access the attribute through `self` or the class.",
                 twists=["In a class body, `base = 2; out = [base * i for i in range(3)]` raises NameError, but `[i for i in range(base)]` works. Why?"]),
            card("What happens to `e` after `except Exception as e:` finishes?",
                 "Python deletes it at the end of the handler, even if a variable named `e` existed before. Save it to another name if you need it later.",
                 trap=True),
        ],
        checks=[
            predict("""
                x = 1
                def f():
                    if False:
                        x = 2
                    return x
                print(f())
            """, ["Error: UnboundLocalError", "1", "2", "None"], 0,
                    "Locality is decided at compile time. The assignment never runs, but `x` is still local, so reading it fails."),
            predict("""
                x = "g"
                def outer():
                    x = "e"
                    def inner():
                        return x
                    x = "e2"
                    return inner()
                print(outer())
            """, ["e2", "e", "g", "Error: NameError"], 0,
                    "`inner` finds `x` in the enclosing scope when it's called, and by then it's `e2`."),
            predict("""
                e = "before"
                try:
                    1 / 0
                except ZeroDivisionError as e:
                    pass
                print(e)
            """, ["Error: NameError", "before", "division by zero", "None"], 0,
                    "The handler rebinds `e` and then deletes it when the block ends. The old value is gone too."),
            review("An AI wrote this running total. What's wrong?",
                   """
                   total = 0

                   def add(n):
                       total = total + n
                       return total
                   """,
                   ["Line 4: `total` is local in `add`, so it's read before assignment (UnboundLocalError)",
                    "Line 1: module variables must be declared with `global` first",
                    "Line 5: returns the old total",
                    "Nothing is wrong"], 0,
                   "Assigning `total` makes it local. `global total` fixes it, but returning a new value or using a small class is cleaner than shared state."),
        ],
        skill="py-scope",
        docs="https://docs.python.org/3/reference/executionmodel.html#resolution-of-names",
    ),

    # ------------------------------------------------------------------ fn-closures
    topic(
        "fn-closures", "Closures and late binding", "interview", 3, 5, 20,
        covers=[
            "A closure is an inner function that keeps access to its enclosing function's variables after it returns",
            "Captured variables live in cells: `__closure__`, `cell_contents`, `__code__.co_freevars`",
            "Closures capture variables, not values",
            "Late binding: functions made in a loop all see the loop variable's final value",
            "Comprehensions have the same late binding",
            "Fix with a default argument `lambda i=i: i`",
            "Fix with a factory function or `functools.partial`",
            "`nonlocal` to update captured state",
            "Functions created in the same call share the same cells",
            "Module-level loops create no closure at all: lambdas read the global",
            "Closures keep captured objects alive",
            "Closure vs class: when to switch",
        ],
        brief=md("""
            - A **closure** is an inner function that still uses variables of the function that created it, after that function has returned: `def mul(k): return lambda x: x * k`.
            - Captured names live in **cells** (`f.__closure__[0].cell_contents`). The closure holds the variable, not a snapshot of its value.
            - **Late binding:** `[lambda: i for i in range(3)]` all return `2`, because each reads `i` when called.
            - Fixes: `lambda i=i: i` (default evaluated now), a factory `make(i)`, or `functools.partial`.
            - Use `nonlocal` to rebind captured state (counters, accumulators).
            - Inner functions from the same call share cells, so they see each other's updates.
            - Closures keep captured objects alive as long as the function exists.
            - **Trap:** loops at module level create no closure: those lambdas read the global `i`, which you may reassign later.
        """),
        deep=md("""
            ### What gets captured

            ```python
            def make_multiplier(k):
                def mul(x):
                    return x * k
                return mul

            triple = make_multiplier(3)
            print(triple(5))                             # 15
            print(triple.__code__.co_freevars)           # ('k',)
            print(triple.__closure__[0].cell_contents)   # 3
            ```

            When an inner function uses a name from an enclosing function, the compiler stores that variable in a **cell** shared by both. The outer frame can finish; the cell survives because the inner function references it. That's the closure.

            The cell holds the **variable**. Whoever reads it gets its current value:

            ```python
            def outer():
                msg = "hi"
                def show():
                    return msg
                msg = "bye"
                return show

            print(outer()())     # bye
            ```

            ### Late binding in loops

            ```python
            def build():
                return [lambda: i for i in range(3)]

            print([f() for f in build()])      # [2, 2, 2]
            ```

            All three lambdas close over the **same** `i`, and they run after the loop has finished. A plain `for` loop that appends lambdas behaves identically.

            Three fixes, each giving `[0, 1, 2]`:

            ```python
            [lambda i=i: i for i in range(3)]          # default evaluated at creation

            def const(v):
                return lambda: v                       # factory: new scope per call
            [const(i) for i in range(3)]

            from functools import partial
            [partial(lambda v: v, i) for i in range(3)]
            ```

            The default-argument trick is the shortest, but it adds a parameter a caller could override by mistake (`f(99)`). The factory or `partial` keeps the signature clean.

            Real-world shape: registering button callbacks, route handlers or scheduled tasks in a loop with a lambda that mentions the loop variable. Every handler ends up acting on the last item.

            At module level there is no enclosing function, so nothing is captured: the lambdas read the global `i`, and reassigning `i` later changes what they return.

            ### State with `nonlocal`

            ```python
            def make_counter():
                n = 0
                def inc():
                    nonlocal n
                    n += 1
                    return n
                def peek():
                    return n
                return inc, peek

            inc, peek = make_counter()
            inc(); inc()
            print(peek())      # 2: both functions share n's cell
            ```

            Without `nonlocal`, `n += 1` would make `n` local and raise `UnboundLocalError`. Mutating a captured container (`box[0] += 1`) needs no declaration because it never rebinds the name.

            ### Closure or class?

            A closure is a lightweight object with one method. Once you need several operations, inspection, or state that callers can see, a small class (or a dataclass with `__call__`) reads better. Remember that captured objects stay alive while the closure exists; capturing a large DataFrame in a long-lived callback keeps it in memory.

            **Use it when** you need a configured function (`make_validator(min_len=8)`), a callback that carries context, or a decorator, which is a closure around the wrapped function.
        """),
        interview=[
            card("What is a closure?",
                 "An inner function that keeps access to variables from the enclosing function's scope after that function returns. The variables are stored in cells referenced by `__closure__`.",
                 twists=["After `make_multiplier(3)` returns, its frame is gone. Where does `k` live now, and how can you read it from outside?"]),
            card("Why does `[lambda: i for i in range(3)]` produce functions that all return 2?",
                 "Late binding: each lambda looks up `i` when it is called, not when it is created. They all share one `i`, which is 2 after the loop. Fix with `lambda i=i: i`, a factory function, or `functools.partial`.",
                 twists=["Comprehensions have their own scope. Does that give each lambda its own `i`?",
                         "Which of these fix it: `lambda i=i: i`, `lambda: (i)`, `partial(lambda v: v, i)`?"],
                 trap=True),
            card("How do you write a counter with a closure?",
                 "Keep the count in the outer function and declare `nonlocal count` in the inner one before `count += 1`. Without it, the augmented assignment makes `count` local and raises `UnboundLocalError`.",
                 twists=["Why does storing the count as `n = [0]` and doing `n[0] += 1` work without `nonlocal`?"]),
            card("Are closures snapshots of values?",
                 "No. They share the variable itself. If the outer function changes it after the inner function is created, or another inner function rebinds it via `nonlocal`, the closure sees the new value.",
                 twists=["Two inner functions made in the same call both use `n`. One rebinds it with `nonlocal`. Does the other see the change?"]),
        ],
        checks=[
            predict("""
                fns = []
                for i in range(3):
                    fns.append(lambda: i * 10)
                i = 7
                print([f() for f in fns])
            """, ["[70, 70, 70]", "[20, 20, 20]", "[0, 10, 20]", "Error: NameError"], 0,
                    "At module level the lambdas read the global `i` when called, and it's 7 by then."),
            predict("""
                def pair():
                    n = 0
                    def inc():
                        nonlocal n
                        n += 1
                    def get():
                        return n
                    return inc, get
                inc, get = pair()
                inc(); inc()
                print(get())
            """, ["2", "0", "1", "Error: UnboundLocalError"], 0,
                    "Both inner functions share the same cell for `n`."),
            predict("""
                fns = [lambda x, i=i: x + i for i in range(3)]
                print([f(10) for f in fns], fns[0](10, 5))
            """, ["[10, 11, 12] 15", "[12, 12, 12] 15", "[10, 11, 12] 10", "Error: TypeError"], 0,
                    "The default freezes each `i` at creation. It's still a parameter, so a caller can override it."),
            review("An AI wrote these menu handlers. What's wrong?",
                   """
                   handlers = {}
                   for name in ["save", "open", "quit"]:
                       handlers[name] = lambda: print("clicked", name)

                   handlers["save"]()
                   """,
                   ["Line 3: every lambda reads `name` when called, so all of them print 'quit'",
                    "Line 3: a lambda can't call `print`",
                    "Line 2: the list should be a tuple",
                    "Nothing is wrong"], 0,
                   "The lambdas look up `name` at call time. Bind it at creation: `lambda name=name: ...`, or use `functools.partial(print, \"clicked\", name)`."),
        ],
        skill="py-scope",
        docs="https://docs.python.org/3/reference/executionmodel.html#binding-of-names",
    ),

    # ------------------------------------------------------------------ fn-lambda-hof
    topic(
        "fn-lambda-hof", "Lambdas, first-class and higher-order functions", "core", 2, 5, 18,
        covers=[
            "Functions are objects: assign, pass, return, store in containers",
            "Higher-order functions take or return functions",
            "`lambda args: expr` is one expression: no statements, annotations or docstring",
            "Lambdas are named `<lambda>`; PEP 8 says use `def` if you'd assign it to a name",
            "`key=` functions for `sorted`, `min`, `max`; tuple keys for multi-level sorts",
            "Sort stability and `reverse=True`; descending on strings with two passes",
            "`map` and `filter` return lazy, single-use iterators",
            "Comprehensions usually read better than `map`/`filter` with a lambda",
            "`functools.reduce` and its clearer alternatives (`sum`, `math.prod`, `any`, `all`)",
            "`operator.itemgetter`, `attrgetter`, `methodcaller` and operator functions",
            "`functools.partial` pre-fills arguments",
            "Dispatch tables: a dict of functions instead of if/elif",
            "`callable()`",
        ],
        brief=md("""
            - Functions are objects: store them in variables, lists and dicts, pass them, return them.
            - A **higher-order function** takes or returns a function: `sorted`, `map`, decorators.
            - `lambda x: x * 2` is a one-expression function. No statements, no annotations. If you'd name it, use `def`.
            - `sorted(people, key=lambda p: (-p.age, p.name))`: tuple keys sort by several fields.
            - Python's sort is **stable**, even with `reverse=True`.
            - `map` and `filter` return **lazy iterators** that run out after one pass. A comprehension is usually clearer.
            - `operator.itemgetter(1)`, `attrgetter("name")` and `functools.partial(int, base=2)` replace many lambdas.
            - A dict of functions replaces long `if/elif` chains: `ops[op](a, b)`.
            - **Trap:** `key=len()` calls `len` immediately. Pass `key=len`.
        """),
        deep=md("""
            ### Functions as values

            ```python
            import operator

            ops = {"+": operator.add, "-": operator.sub, "*": operator.mul}
            print(ops["*"](6, 7))          # 42

            def apply_twice(f, x):
                return f(f(x))
            print(apply_twice(str.upper, "hi"))   # HI
            ```

            A **dispatch table** like `ops` swaps a chain of `if/elif` for one lookup, and new operations are one line. `callable(obj)` tells you whether something can be called.

            ### Lambdas

            `lambda params: expression` builds the same kind of function object as `def`, limited to one expression and named `<lambda>` in tracebacks. You can't use `return`, `raise`, `try`, loops or `=`; a conditional expression (`a if c else b`) and the walrus (`(y := x + 1)`) are allowed. PEP 8 says `f = lambda x: ...` should be a `def`; lambdas are for short, inline arguments.

            ### Key functions and sorting

            ```python
            people = [("asha", 31), ("ben", 25), ("chen", 31)]
            sorted(people, key=lambda p: (-p[1], p[0]))
            # [('asha', 31), ('chen', 31), ('ben', 25)]

            from operator import itemgetter
            max(people, key=itemgetter(1))      # ('asha', 31): first maximum wins
            ```

            Tuples compare field by field, so a tuple key sorts by several fields. Negate numbers to flip one field. You can't negate a string, so use stability instead: sort by the secondary key first, then by the primary key with `reverse=True`. Equal items keep their previous relative order, including when `reverse=True`.

            ### `map`, `filter`, `reduce`

            ```python
            squares = map(lambda x: x * x, [1, 2, 3])
            print(list(squares))   # [1, 4, 9]
            print(list(squares))   # []   iterator already consumed
            ```

            They are lazy: nothing runs until you iterate, and each can be iterated once. A `map` or `filter` object is always truthy, even when it would yield nothing. With a lambda, a comprehension is clearer and usually as fast; `map(str, nums)` with an existing function is fine.

            `functools.reduce(f, items, start)` folds a sequence into one value. Most uses have a clearer built-in: `sum`, `math.prod`, `max`, `any`, `all`, `"".join`.

            ### `partial` and the `operator` module

            ```python
            from functools import partial
            from operator import attrgetter, methodcaller

            parse_bin = partial(int, base=2)
            parse_bin("1010")                       # 10
            sorted(users, key=attrgetter("last", "first"))
            list(map(methodcaller("strip"), ["a ", " b"]))   # ['a', 'b']
            ```

            `partial` fixes some arguments now and leaves the rest for later. It's picklable and has a readable repr, which lambdas don't.

            **Use it when** you pass behaviour into a function (sort order, callbacks, strategies) or want to replace branching with a lookup table.
        """),
        interview=[
            card("What does it mean that functions are first-class in Python?",
                 "Functions are ordinary objects: you can assign them to names, store them in data structures, pass them as arguments and return them from other functions.",
                 twists=["What's the difference between `sorted(words, key=len)` and `sorted(words, key=len())`?"]),
            card("What can't a lambda do that `def` can?",
                 "A lambda is a single expression: no statements (`return`, `raise`, `try`, loops, `=`), no annotations, no docstring. Its `__name__` is `<lambda>`, which makes tracebacks less helpful.",
                 twists=["Is `lambda x: x = 1` valid? What about `lambda x: (y := x + 1)`?"]),
            card("`map`/`filter` or a comprehension?",
                 "Prefer a comprehension when you'd need a lambda; it's clearer and similar in speed. `map(func, items)` with an existing function is fine. Remember `map`/`filter` return single-use lazy iterators.",
                 twists=["You call `list(m)` twice on the same `map` object. Why is the second list empty?",
                         "`if filter(is_bad, rows):` always runs its body. Why?"],
                 trap=True),
            card("How do you sort by one field descending and another ascending?",
                 "Use a tuple key and negate the numeric field: `key=lambda p: (-p.age, p.name)`. If the descending field is a string, sort twice: by the secondary key first, then by the primary with `reverse=True`, relying on stability.",
                 twists=["Does `sorted(..., reverse=True)` keep equal items in their original order, or reverse them too?"]),
        ],
        checks=[
            predict("""
                m = map(str.upper, ["a", "b"])
                print(list(m), list(m))
            """, ["['A', 'B'] []", "['A', 'B'] ['A', 'B']", "[] []", "Error: TypeError"], 0,
                    "A `map` object is an iterator. The first `list` consumes it."),
            predict("""
                words = ["bb", "a", "ccc", "dd"]
                print(sorted(words, key=len, reverse=True))
            """, ["['ccc', 'bb', 'dd', 'a']", "['ccc', 'dd', 'bb', 'a']", "['a', 'bb', 'dd', 'ccc']", "['dd', 'ccc', 'bb', 'a']"], 0,
                    "The sort is stable even with `reverse=True`: `bb` and `dd` keep their original order."),
            concept("Which lambda is a SyntaxError?",
                    ["`lambda x: x = 1`", "`lambda x: (y := x + 1)`", "`lambda x: 'big' if x > 9 else 'small'`", "`lambda *a, **k: (a, k)`"], 0,
                    "Assignment with `=` is a statement. The walrus, conditional expressions and `*args`/`**kwargs` are all allowed."),
            review("An AI wrote this log check. What's wrong?",
                   """
                   def has_errors(lines):
                       errors = filter(lambda l: l.startswith("ERROR"), lines)
                       return bool(errors)
                   """,
                   ["Line 3: a `filter` object is always truthy, so this always returns True",
                    "Line 2: `startswith` needs a tuple argument",
                    "Line 2: a lambda can't call methods",
                    "Nothing is wrong"], 0,
                   "`filter` returns a lazy iterator, and iterator objects are truthy. Use `any(l.startswith(\"ERROR\") for l in lines)`, which also stops at the first match."),
        ],
        skill="py-comprehensions",
        docs="https://docs.python.org/3/howto/functional.html",
    ),

    # ------------------------------------------------------------------ fn-recursion
    topic(
        "fn-recursion", "Recursion, the call stack and memoisation", "interview", 3, 6, 25,
        covers=[
            "Base case and recursive case; every call must move toward the base",
            "Each call gets its own frame on the call stack, with its own locals",
            "Recursion limit (default 1000) and RecursionError",
            "`sys.setrecursionlimit` can crash the interpreter",
            "No tail-call optimisation in CPython",
            "Stack space is O(depth)",
            "Overlapping subproblems: naive Fibonacci is exponential",
            "Memoisation with `functools.cache` / `lru_cache(maxsize)`",
            "Cached arguments must be hashable; `cache_info()`, `cache_clear()`",
            "`lru_cache` on methods keeps `self` alive",
            "A cold cache can still hit the recursion limit",
            "Converting recursion to iteration with an explicit stack",
            "Backtracking with shared mutable state: copy before saving",
            "Where recursion fits: trees, nested data, divide and conquer",
        ],
        brief=md("""
            - A recursive function needs a **base case** that returns directly and a **recursive case** that moves toward it.
            - Each call gets its own **frame** on the call stack, so locals don't clash. Space is O(depth).
            - CPython stops at about 1000 frames with **RecursionError** (`sys.getrecursionlimit()`). Raising the limit can crash the process.
            - There's **no tail-call optimisation**: an accumulator parameter doesn't save stack.
            - Naive `fib(n)` repeats work exponentially. `@functools.cache` makes it O(n).
            - Cached arguments must be **hashable**: pass tuples, not lists.
            - Deep inputs (long linked lists, degenerate trees): use a loop with an explicit stack.
            - Backtracking shares one `path` list: save `path[:]`, not `path`.
            - **Trap:** `@cache` doesn't fix depth. `fib(5000)` on a cold cache still recurses 5000 deep.
        """),
        deep=md("""
            ### How a recursive call runs

            ```python
            def fact(n):
                if n <= 1:          # base case
                    return 1
                return n * fact(n - 1)
            ```

            `fact(4)` pushes frames for 4, 3, 2, 1. The base case returns, then each frame multiplies on the way back. Every frame has its own `n`. Stack use is O(depth), on top of whatever the function does.

            CPython caps Python-level depth with a recursion limit (default 1000). Past it you get `RecursionError`, a subclass of `RuntimeError`. `sys.setrecursionlimit(10**6)` only moves the check; a deep enough recursion can then overflow the real C stack and kill the process with no traceback. CPython also does **not** eliminate tail calls, by design, to keep full tracebacks. Rewriting `fact(n)` as `fact(n, acc)` changes nothing about depth.

            ### Memoisation

            ```python
            from functools import cache

            @cache
            def fib(n):
                return n if n < 2 else fib(n - 1) + fib(n - 2)

            print(fib(80))             # 23416728348467685
            print(fib.cache_info())    # CacheInfo(hits=78, misses=81, maxsize=None, currsize=81)
            ```

            Without the cache, `fib(30)` makes about 2.7 million calls, because the same subproblems are solved again and again (about O(1.6^n)). With it, each `n` is computed once: O(n) time and O(n) memory.

            - `@cache` is `@lru_cache(maxsize=None)`: unbounded. Use `lru_cache(maxsize=1024)` when inputs are unbounded.
            - Arguments become dictionary keys, so they must be hashable: `list` arguments raise `TypeError`. Convert to tuples, or cache an inner helper that closes over the data and takes only indices.
            - `cache_clear()` empties the cache, e.g. between tests.
            - On instance methods, the cache holds a reference to `self`, so instances are never freed. Prefer `functools.cached_property` or a module-level helper.
            - The cache doesn't reduce depth on the first call: `fib(5000)` still recurses 5000 frames. Warm it bottom-up (`for i in range(n): fib(i)`) or write the loop.

            ### Explicit stack instead of recursion

            ```python
            def flatten(nested):
                out, stack = [], [iter(nested)]
                while stack:
                    for item in stack[-1]:
                        if isinstance(item, list):
                            stack.append(iter(item))
                            break
                        out.append(item)
                    else:
                        stack.pop()
                return out

            print(flatten([1, [2, [3, [4]]], 5]))   # [1, 2, 3, 4, 5]
            ```

            Any recursion can be turned into a loop over a list used as a stack. Depth is then limited by memory, not by the recursion limit.

            ### Backtracking and shared state

            ```python
            def subsets(nums):
                res, path = [], []
                def go(i):
                    if i == len(nums):
                        res.append(path[:])     # copy: path keeps changing
                        return
                    go(i + 1)                   # skip nums[i]
                    path.append(nums[i])
                    go(i + 1)                   # take nums[i]
                    path.pop()
                go(0)
                return res
            ```

            Appending `path` itself would store the same list many times, and it's empty when the search ends.

            **Use it when** the data is recursive (trees, nested JSON, file systems) or the problem splits into smaller copies of itself (merge sort, DFS). For linear chains thousands deep, loop instead.
        """),
        interview=[
            card("What happens when a recursive function has no reachable base case?",
                 "It keeps pushing frames until CPython's recursion limit (default 1000) is hit and raises `RecursionError`.",
                 twists=["Your recursive DFS works on test graphs and crashes on a 5,000-node path graph. The logic is correct. What's happening, and what are two fixes?"]),
            card("Does Python optimise tail calls?",
                 "No. CPython keeps every frame so tracebacks stay complete. An accumulator-style tail call uses the same depth as plain recursion; convert it to a loop instead.",
                 twists=["You rewrite `fact(n)` as `fact(n, acc=1)` with the recursive call last. Does it now handle `n=10_000`?"],
                 trap=True),
            card("What is memoisation, and how do you add it in Python?",
                 "Caching results by argument so repeated subproblems are computed once. Decorate with `functools.cache` or `lru_cache(maxsize=...)`.",
                 twists=["Why does `@cache` on `def best(nums: list, i: int)` raise TypeError when called?",
                         "Why can `@lru_cache` on an instance method cause a memory leak?"]),
            card("What's the time complexity of naive vs memoised Fibonacci?",
                 "Naive is exponential, roughly O(1.6^n), because subproblems repeat. Memoised is O(n) time and O(n) space, including O(n) stack depth on a cold cache.",
                 twists=["With `@cache`, `fib(5000)` still raises RecursionError on the first call. Why, and how do you get around it without raising the limit?"]),
            card("In a backtracking solution, why append `path[:]` instead of `path`?",
                 "There's one shared `path` list that keeps being modified. Appending it stores references to that same list, which ends up empty after all the pops. A copy freezes the current state.",
                 trap=True),
        ],
        checks=[
            predict("""
                def count(n):
                    return 0 if n == 0 else 1 + count(n - 1)
                print(count(100))
                print(count(10**5))
            """, ["100\nError: RecursionError", "100\n100000", "Error: RecursionError", "100\nError: MemoryError"], 0,
                    "100 frames is fine. 100,000 is far past the default limit of 1000."),
            predict("""
                res, path = [], []
                def walk(i):
                    if i == 2:
                        res.append(path)
                        return
                    path.append(i)
                    walk(i + 1)
                    path.pop()
                walk(0)
                print(res)
            """, ["[[]]", "[[0, 1]]", "[]", "[[0], [0, 1]]"], 0,
                    "`res` holds the shared `path` list itself, which is empty after the pops. Append `path[:]` to save a copy."),
            predict("""
                from functools import cache
                calls = 0
                @cache
                def fib(n):
                    global calls
                    calls += 1
                    return n if n < 2 else fib(n - 1) + fib(n - 2)
                fib(30)
                print(calls)
            """, ["31", "30", "2692537", "60"], 0,
                    "With the cache, each `n` from 0 to 30 runs once. Without it, `fib(30)` would make 2,692,537 calls."),
            review("An AI wrote this memoised grid path counter. What's wrong?",
                   """
                   from functools import lru_cache

                   @lru_cache(maxsize=None)
                   def paths(grid, r, c):
                       if r >= len(grid) or c >= len(grid[0]) or grid[r][c]:
                           return 0
                       if r == len(grid) - 1 and c == len(grid[0]) - 1:
                           return 1
                       return paths(grid, r + 1, c) + paths(grid, r, c + 1)

                   print(paths([[0, 0], [0, 0]], 0, 0))
                   """,
                   ["Line 11: the grid is a list, so `lru_cache` raises TypeError (unhashable)",
                    "Line 3: `maxsize=None` makes every call slow",
                    "Line 5: `grid[r][c]` is read before the bounds are checked",
                    "Nothing is wrong"], 0,
                   "Cache keys must be hashable. Pass a tuple of tuples, or cache an inner function that closes over the grid and takes only `r, c`."),
        ],
        skill="dsa-recursion",
        docs="https://docs.python.org/3/library/functools.html#functools.cache",
    ),

    # ------------------------------------------------------------------ fn-decorators
    topic(
        "fn-decorators", "Decorators, functools.wraps and decorators with arguments", "interview", 3, 6, 25,
        covers=[
            "A decorator takes a function and returns a replacement callable",
            "`@deco` is sugar for `f = deco(f)` and runs once, at definition time",
            "Wrapper pattern: accept `*args, **kwargs`, call, return the result",
            "Forgetting to return the result makes every call return None",
            "`functools.wraps` copies `__name__`, `__doc__`, `__qualname__`, `__module__` and sets `__wrapped__`",
            "Decorators with arguments: a factory that returns a decorator (three levels)",
            "`@deco` vs `@deco()` mix-ups",
            "Stacking: applied bottom-up, the top one runs first on each call",
            "State between calls: closure variables, wrapper attributes",
            "Decorating methods: `self` arrives in `args`",
            "Built-in decorators: `@property`, `@staticmethod`, `@classmethod`, `@functools.cache`",
            "Registration decorators that return the original function",
            "Class-based decorators with `__call__`",
            "Typical uses: timing, logging, retry, auth, caching",
        ],
        brief=md("""
            - A decorator is a callable that takes a function and returns a replacement. `@deco` above `def f` means `f = deco(f)`.
            - The decorator runs **once, when `def` runs** (usually at import). The wrapper runs on every call.
            - Wrapper shape: `def wrapper(*args, **kwargs): return fn(*args, **kwargs)`. Forget `return` and every call gives `None`.
            - Put `@functools.wraps(fn)` on the wrapper so `__name__`, `__doc__` and `__wrapped__` survive.
            - With arguments, add a level: `@retry(times=3)` calls `retry(times=3)`, which returns the real decorator.
            - Stacked decorators apply **bottom-up** and run **top-down**: `@a @b def f` is `f = a(b(f))`.
            - Built-ins: `@property`, `@staticmethod`, `@classmethod`, `@functools.cache`.
            - **Trap:** writing `@retry` instead of `@retry()` passes the function in as `times`, and calls return a function instead of a result.
        """),
        deep=md("""
            ### The pattern

            ```python
            import functools
            import time

            def timed(fn):
                @functools.wraps(fn)
                def wrapper(*args, **kwargs):
                    start = time.perf_counter()
                    try:
                        return fn(*args, **kwargs)
                    finally:
                        print(f"{fn.__name__} took {time.perf_counter() - start:.3f}s")
                return wrapper

            @timed
            def load(path):
                ...
            ```

            `@timed` runs `load = timed(load)`. `wrapper` is a closure over `fn`; it accepts any arguments, forwards them, and returns the result. `try/finally` logs the time even when `fn` raises.

            Without `functools.wraps`, `load.__name__` is `"wrapper"` and its docstring is gone. That breaks `help()`, logging, and frameworks that use the function name as an ID (two Flask views wrapped this way both register as `wrapper` and collide). `wraps` also sets `load.__wrapped__ = original`, which `inspect.signature` follows and tests can use to reach the undecorated function.

            ### Decorators with arguments

            ```python
            def retry(times=3, on=(ConnectionError,)):
                def decorator(fn):
                    @functools.wraps(fn)
                    def wrapper(*args, **kwargs):
                        for attempt in range(1, times + 1):
                            try:
                                return fn(*args, **kwargs)
                            except on:
                                if attempt == times:
                                    raise
                    return wrapper
                return decorator

            @retry(times=5)
            def fetch(url): ...
            ```

            `@retry(times=5)` first calls `retry(5)`, which returns `decorator`; then `fetch = decorator(fetch)`. Writing `@retry` without parentheses passes `fetch` in as `times`, so `fetch` becomes `decorator`, and `fetch(url)` silently returns a function. If you want both spellings, check `if callable(arg)` in the outer function.

            ### Stacking order

            ```python
            def tag(name):
                def deco(fn):
                    @functools.wraps(fn)
                    def wrapper():
                        return f"<{name}>{fn()}</{name}>"
                    return wrapper
                return deco

            @tag("b")
            @tag("i")
            def hi():
                return "hi"

            print(hi())    # <b><i>hi</i></b>
            ```

            That's `hi = tag("b")(tag("i")(hi))`: the decorator nearest `def` wraps first; the top one is outermost and runs first on each call. Order changes behaviour: with `@cache` above `@login_required`, the cache answers before the auth check runs, so a cached response can reach a user who never passed it. Put checks outermost.

            ### State, methods, registration

            - State lives in the closure (`nonlocal count`) or on the wrapper (`wrapper.calls = 0`).
            - On methods, `self` is just the first item of `args`, so `*args, **kwargs` wrappers work unchanged.
            - A decorator can return the original function after recording it:

            ```python
            HANDLERS = {}
            def on(event):
                def deco(fn):
                    HANDLERS[event] = fn
                    return fn
                return deco
            ```

            - A class with `__call__` can be a decorator too, handy when the state is complex. Its instances don't bind as methods (no `self` is passed) unless the class also defines `__get__`.

            **Use it when** the same before/after logic (timing, logging, retries, permission checks, caching) wraps many functions. If it applies to one function, just write it inline.
        """),
        interview=[
            card("What is a decorator, and when does it run?",
                 "A callable that takes a function and returns a replacement; `@deco` is shorthand for `f = deco(f)`. The decorator itself runs once when the `def` executes, usually at import time; its wrapper runs on every call.",
                 twists=["A decorator prints 'registered'. You import the module but never call the function. Does anything print?"]),
            card("Why use `functools.wraps`?",
                 "It copies the wrapped function's `__name__`, `__qualname__`, `__doc__`, `__module__` and `__dict__`, and sets `__wrapped__`. Without it, debugging, `help()`, `inspect.signature` and name-based frameworks see `wrapper`.",
                 twists=["Two Flask views share a decorator written without `wraps`. Why does the app fail at startup?"]),
            card("How do you write a decorator that takes arguments?",
                 "Add an outer factory: `def retry(times): def decorator(fn): def wrapper(*a, **k): ... return wrapper; return decorator`. `@retry(3)` calls the factory, then applies the returned decorator.",
                 twists=["A factory `retry(times=3)` is used as `@retry` without parentheses. What does calling the decorated function return?"],
                 trap=True),
            card("In what order do stacked decorators apply and run?",
                 "`@a` over `@b` over `def f` means `f = a(b(f))`. `b` wraps first; on each call `a`'s wrapper runs first and calls into `b`'s.",
                 twists=["`@cache` above `@login_required`, or below it: which order can serve one user's page to someone who isn't logged in?",
                         "`@add(1)` is stacked over `@mul(10)` on the identity function. What is `f(2)`?"],
                 trap=True),
            card("How can a decorator keep state between calls?",
                 "Store it in the closure and rebind with `nonlocal`, attach it to the wrapper (`wrapper.calls += 1`), or use a class with `__call__`.",
                 twists=["Each decorated function gets its own counter. Why don't two functions decorated with the same `count_calls` share one?"]),
        ],
        checks=[
            predict("""
                def deco(fn):
                    print("decorating", fn.__name__)
                    def wrapper():
                        print("before")
                        return fn()
                    return wrapper

                @deco
                def hello():
                    print("hello")

                print("start")
                hello()
            """, ["decorating hello\nstart\nbefore\nhello", "start\ndecorating hello\nbefore\nhello", "start\nbefore\nhello", "decorating hello\nstart\nhello\nbefore"], 0,
                    "The decorator body runs when `def` executes, before `start`. The wrapper runs at call time."),
            predict("""
                def add(n):
                    def deco(fn):
                        def wrapper(x):
                            return fn(x) + n
                        return wrapper
                    return deco

                def mul(n):
                    def deco(fn):
                        def wrapper(x):
                            return fn(x) * n
                        return wrapper
                    return deco

                @add(1)
                @mul(10)
                def ident(x):
                    return x

                print(ident(2))
            """, ["21", "30", "12", "20"], 0,
                    "`ident = add(1)(mul(10)(ident))`: multiply first (inner), then add (outer): 2 * 10 + 1."),
            predict('''
                def deco(fn):
                    def wrapper(*a, **k):
                        return fn(*a, **k)
                    return wrapper

                @deco
                def area(r):
                    """Circle area."""
                    return 3 * r * r

                print(area.__name__, area.__doc__)
            ''', ["wrapper None", "area Circle area.", "area None", "wrapper Circle area."], 0,
                    "Without `functools.wraps`, the name and docstring are the wrapper's."),
            review("An AI wrote this timing decorator. What's the most serious problem?",
                   """
                   import time

                   def timed(fn):
                       def wrapper(*args, **kwargs):
                           start = time.perf_counter()
                           fn(*args, **kwargs)
                           print(fn.__name__, time.perf_counter() - start)
                       return wrapper
                   """,
                   ["Line 6: the result of `fn` is discarded, so every decorated function returns None",
                    "Line 4: should accept only `*args`",
                    "Line 5: `perf_counter` isn't meant for timing",
                    "Nothing is wrong"], 0,
                   "Return the result (ideally in `try/finally` so the time prints even on errors), and add `@functools.wraps(fn)`."),
        ],
        skill="pyi-decorators",
        docs="https://docs.python.org/3/glossary.html#term-decorator",
    ),
]

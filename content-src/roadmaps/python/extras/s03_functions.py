from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "fn-basics": {
        "hook": hook(
            picture="A function is a recipe card. Writing the card (`def`) cooks nothing; it just files the card under a name. Cooking happens only when someone calls the name with brackets. The plate passed back over the counter is the `return` value. Shouting \"it's ready!\" into the kitchen (`print`) puts nothing on anyone's plate.",
            remember="`def` files the recipe, `f()` cooks it, and only `return` hands something back.",
        ),
        "checks": [
            scenario(
                "In a college portal, `Student` has a method `def has_paid_fees(self): ...`. The download page checks `if student.has_paid_fees:`. Students who haven't paid can still download their hall ticket. What's going on?",
                ["The method raises an error that the page silently ignores",
                 "`has_paid_fees` without `()` is the method object, which is always truthy; it must be `has_paid_fees()`",
                 "Methods can't be used inside an `if`; store the result in a variable first",
                 "The method has no `return`, so it returns True by default"], 1,
                "Without brackets nothing is called: you test the function object itself, and every function is truthy. A function with no `return` gives `None`, which is falsy, so that option would block everyone instead.",
            ),
            fill(
                "A weather app's `stats` returns three values. Fill the blank so this prints `8 30.0`.",
                """
                def stats(temps):
                    return min(temps), max(temps), sum(temps) / len(temps)

                ____ = stats([30, 34, 26])
                print(hi - lo, avg)
                """,
                ["lo, avg, hi", "(lo, hi), avg", "lo, hi, avg", "lo, hi, *avg"], 2,
                "`return a, b, c` sends back one tuple, and unpacking matches by position: min, max, average. `lo, hi, *avg` also runs, but the starred name collects a list, so it prints `[30.0]`.",
                expect="8 30.0",
            ),
            review(
                "An AI wrote these area helpers for a flooring estimate. `area(5)` crashes. Why?",
                """
                def area(radius):
                    return 3.14159 * radius ** 2

                def area(length, width):
                    return length * width

                print(area(5))
                """,
                ["Line 2: `**` binds weaker than `*`, so the formula is wrong",
                 "Line 4: Python has no overloading; the second `def` replaces the first, so `area` now needs two arguments",
                 "Line 7: `area` must be called with keyword arguments when it has two definitions",
                 "Nothing is wrong; Python picks the version that matches one argument"], 1,
                "A `def` just rebinds the name, so only the last `area` exists and `area(5)` raises `TypeError` for a missing `width`. Use two names, or one function with a default parameter.",
            ),
        ],
    },
    "fn-arguments": {
        "hook": hook(
            picture="Calling a function is filling a railway reservation form. Positional arguments go into the boxes in printed order. Keyword arguments write the box's label next to the value, so order stops mattering. A default is a box that's already pre-filled. Boxes before `/` can't be labelled; boxes after `*` must be.",
            remember="Positional matches by place, keyword by name. Before `/` you can't name it; after `*` you must.",
        ),
        "checks": [
            scenario(
                "A shared helper `def send_sms(phone, message, retry=False)` is called in 40 places as `send_sms(p, msg, True)`. A teammate adds `priority=\"normal\"` between `message` and `retry`. Nothing crashes, but SMS retries stop and some messages go out with priority `True`. Which original signature would have prevented this silent break?",
                ["`def send_sms(phone, message, /, retry=False)`",
                 "`def send_sms(*args)` so any order works",
                 "`def send_sms(phone, message, retry=None)`",
                 "`def send_sms(phone, message, *, retry=False)` so every call must write `retry=True`"], 3,
                "With `*`, `retry` is keyword-only, so calls read `retry=True` and adding a parameter can't shift values into the wrong slot. A `/` makes the earlier ones positional-only, which does nothing to protect `retry`.",
            ),
            order(
                "Arrange the lines to split a restaurant bill with a keyword-only tip and print `315.0`.",
                ["def split_bill(total, people, /, *, tip_pct=10):",
                 "    with_tip = total * (100 + tip_pct) / 100",
                 "    share = with_tip / people",
                 "    return round(share, 2)",
                 "print(split_bill(1200, 4, tip_pct=5))"],
                "Each line needs the one before it: `share` uses `with_tip`, the `return` uses `share`. The tip must be passed by name because it sits after `*`.",
                expect="315.0",
            ),
            predict(
                """
                def connect(host, port=5432, /, *, timeout=5):
                    return f"{host}:{port} t={timeout}"
                print(connect("db", timeout=1))
                print(connect("db", port=6543))
                """,
                ["db:5432 t=1\ndb:6543 t=5", "Error: TypeError", "db:5432 t=1\nError: TypeError", "db:5432 t=1\ndb:5432 t=5"], 2,
                "The first call is fine. `port` sits before `/`, so it's positional-only and `port=6543` raises `TypeError`. It isn't silently ignored either: with no `**kwargs`, there's nowhere for that keyword to go.",
            ),
        ],
    },
    "fn-varargs": {
        "hook": hook(
            picture="In a `def`, `*args` is a carry bag at a grocery till: every loose item handed over without a label goes into one bag (a tuple). `**kwargs` is a tray of labelled items (a dict). In a call, the stars work backwards: `f(*bag)` tips the bag out onto the counter, one item per slot.",
            remember="Stars pack in a `def` and unpack in a call. One star for positions, two for names.",
        ),
        "checks": [
            scenario(
                "Your app builds DB settings from a defaults dict and a user's overrides, then calls `connect(**defaults, **user_cfg)`. It works until a user sets their own `timeout`, then it crashes with `TypeError: got multiple values for keyword argument 'timeout'`. What's the fix that lets user values win?",
                ["Merge first: `connect(**{**defaults, **user_cfg})`",
                 "Swap the order: `connect(**user_cfg, **defaults)`",
                 "Use one star: `connect(*defaults, *user_cfg)`",
                 "Catch the `TypeError` and call `connect(**defaults)` instead"], 0,
                "Two `**` in a call may not supply the same key, whatever the order. A dict literal allows duplicates and keeps the last one, so merge there. One star would pass only the keys, as positional strings.",
            ),
            fill(
                "A logging wrapper should forward every argument untouched. Fill the blank so this prints `calling price` then `315`.",
                """
                def log_call(fn, *args, **kwargs):
                    print("calling", fn.__name__)
                    return fn(____)

                def price(base, qty, *, gst=18):
                    return base * qty * (100 + gst) // 100

                print(log_call(price, 100, 3, gst=5))
                """,
                ["args, kwargs", "*args, **kwargs", "*args, kwargs", "*args, *kwargs"], 1,
                "Inside the wrapper `args` is a tuple and `kwargs` a dict; the stars unpack them back into separate arguments. Without them, `price` receives one tuple and one dict as its two positional arguments.",
                expect="calling price\n315",
            ),
            review(
                "An AI wrote this URL builder. `build_url(\"/search\", q=\"python\", page=2)` crashes. Why?",
                """
                def build_url(base, **params):
                    query = "&".join(f"{k}={v}" for k, v in params)
                    return f"{base}?{query}"
                """,
                ["Line 1: `**params` must come before `base`",
                 "Line 2: `page=2` is an int, and `join` only accepts strings",
                 "Line 2: looping over a dict gives only keys, so `k, v` tries to unpack `\"q\"`; use `params.items()`",
                 "Nothing is wrong"], 2,
                "`params` is a plain dict, and iterating it yields keys. Unpacking the one-letter key `\"q\"` into two names raises `ValueError`. The f-string already turns `2` into text, so `join` is fine.",
            ),
        ],
    },
    "fn-mutable-default": {
        "hook": hook(
            picture="A default list is the notepad chained to a bank counter. Anyone who doesn't bring their own paper writes on that same pad, so each new customer sees what everyone before them wrote. A `None` default means: no paper given, tear off a fresh sheet for this customer.",
            remember="Defaults are made once, when `def` runs. For lists and dicts, default to `None` and build a new one inside.",
        ),
        "checks": [
            scenario(
                "You turn an `Order` class into a dataclass: `items: list = []`. Importing the module now raises `ValueError: mutable default <class 'list'> for field items is not allowed`. What should the field be?",
                ["`items: list = list()`",
                 "`items: list = None`, and append to it directly",
                 "`items: tuple = []`",
                 "`items: list = field(default_factory=list)`"], 3,
                "`default_factory` calls `list()` for each new object, so no two orders share a list. `list()` at class level still builds one shared list and is rejected the same way; a bare `None` would crash on the first `append`.",
            ),
            order(
                "Arrange the lines so `get_setting` can tell \"no default given\" apart from a default of `None`, and prints `None None`.",
                ["_MISSING = object()",
                 "def get_setting(settings, key, default=_MISSING):",
                 "    if key in settings:",
                 "        return settings[key]",
                 "    if default is _MISSING:",
                 "        raise KeyError(key)",
                 "    return default",
                 "print(get_setting({\"theme\": None}, \"theme\"), get_setting({}, \"lang\", None))"],
                "The sentinel must exist before the `def`, because defaults are evaluated when `def` runs. A stored value is returned first; only a truly missing key with no default raises.",
                expect="None None",
            ),
            predict(
                """
                def add(x, acc=()):
                    acc += (x,)
                    return acc
                print(add(1), add(2))
                """,
                ["(1,) (1, 2)", "(1,) (2,)", "(1, 2) (1, 2)", "Error: TypeError"], 1,
                "The default tuple is still created once, but tuples can't change: `acc += (x,)` builds a new tuple and rebinds only the local name. The shared-default trap needs a mutable object.",
            ),
        ],
    },
    "fn-scope": {
        "hook": hook(
            picture="Looking up a name is finding a phone number. First you check your own phone (Local), then the family diary at home (Enclosing), then the notice board of your building (Global), and last the city directory (Built-in). You stop at the first place that has the name.",
            remember="Local, Enclosing, Global, Built-in. Assign a name anywhere in a function and it's local everywhere in it.",
        ),
        "checks": [
            scenario(
                "In a Jupyter notebook you wrote `sum = 0` in an early cell to total some marks. Twenty cells later, `sum(marks)` fails with `TypeError: 'int' object is not callable`. What's the quickest correct fix?",
                ["Re-import Python's built-ins with `import builtins as sum`",
                 "Run `del sum` (and rename your variable), so lookup falls through to the built-in again",
                 "Restart the computer; the built-in is corrupted",
                 "Call it as `sum.__call__(marks)`"], 1,
                "Your global `sum` shadows the built-in, because Global is checked before Built-in. Deleting the global lets lookup reach the real `sum`. The built-in itself was never changed.",
            ),
            fill(
                "Fill the blank so `inner` updates `outer`'s counter, not the module-level one, and this prints `101 0`.",
                """
                calls = 0
                def outer():
                    calls = 100
                    def inner():
                        ____
                        calls += 1
                    inner()
                    return calls
                print(outer(), calls)
                """,
                ["global calls", "pass", "nonlocal calls", "calls = calls"], 2,
                "`nonlocal` rebinds the nearest enclosing function's name. `global` would change the module's `calls` and print `100 1`; without a declaration, `calls += 1` makes `calls` local to `inner` and raises `UnboundLocalError`.",
                expect="101 0",
            ),
            review(
                "An AI wrote this grading class. `Grader().result(72)` crashes. Why?",
                """
                class Grader:
                    PASS = 40

                    def result(self, marks):
                        return "pass" if marks >= PASS else "fail"
                """,
                ["Line 2: class attributes must be set inside `__init__`",
                 "Line 4: `self` must be the last parameter",
                 "Line 5: the conditional expression needs brackets around it",
                 "Line 5: a class body isn't an enclosing scope, so `PASS` is a `NameError`; use `self.PASS`"], 3,
                "Methods skip the class body when looking up bare names: they go from local straight to global. Reach class attributes through `self.PASS` or `Grader.PASS`. Class-level constants are perfectly valid.",
            ),
        ],
    },
    "fn-closures": {
        "hook": hook(
            picture="A closure is a tiffin box that an inner function carries out of its parent's kitchen. The parent can finish and lock up, but the box still holds the parent's variables. It holds the box itself, not a photo of the food: if someone swaps the food before lunch, the function eats whatever is inside when it opens it.",
            remember="Closures capture variables, not values. The value is read when the inner function runs.",
        ),
        "checks": [
            scenario(
                "A data team writes `def make_normaliser(df): return lambda v: (v - df[\"x\"].mean()) / df[\"x\"].std()` and keeps 50 normalisers, one per 1 GB DataFrame. Memory never drops, and each call is slow. What's going on?",
                ["Lambdas can't be garbage-collected, so any lambda leaks",
                 "The lambda captures `df` itself, keeping every DataFrame alive and recomputing mean and std on each call; compute them first and capture only the two numbers",
                 "Closures copy their variables, so each normaliser holds a second copy of the DataFrame",
                 "`df` is global inside the lambda, so all 50 read the last DataFrame"], 1,
                "A closure keeps whatever variables it uses alive. Here that's the whole DataFrame. Closures hold a reference, not a copy, so computing `m, s` in the outer function and capturing those frees the data.",
            ),
            order(
                "Arrange the lines to build a discount closure and print `400 20` (the price and the captured percentage).",
                ["def make_discount(pct):",
                 "    def apply(price):",
                 "        return price - price * pct // 100",
                 "    return apply",
                 "festive = make_discount(20)",
                 "print(festive(500), festive.__closure__[0].cell_contents)"],
                "`apply` must be defined before `make_discount` returns it. After the outer call ends, `pct` lives on in a cell that `__closure__` exposes.",
                expect="400 20",
            ),
            predict(
                """
                def scaled(values):
                    factor = 2
                    out = (v * factor for v in values)
                    factor = 10
                    return list(out)
                print(scaled([1, 2, 3]))
                """,
                ["[2, 4, 6]", "[10, 20, 30]", "[2, 20, 30]", "Error: UnboundLocalError"], 1,
                "A generator expression is a closure that runs lazily. Nothing is computed until `list(out)`, and by then `factor` is 10. A list comprehension there would have used 2.",
            ),
        ],
    },
    "fn-lambda-hof": {
        "hook": hook(
            picture="Passing a function is like telling a food delivery app \"sort by distance\" instead of sorting the list yourself. You hand over a rule, and the app applies it to every restaurant. `key=len` hands over the rule; `key=len()` tries to use the rule right now, with nothing to measure.",
            remember="Functions are values. Pass the function (`key=len`), not its result (`key=len()`).",
        ),
        "checks": [
            scenario(
                "A cricket leaderboard must show most runs first, and players tied on runs in A-Z order. A teammate wrote `sorted(players, key=lambda p: (p.runs, p.name), reverse=True)`. What happens?",
                ["It's correct: `reverse` only applies to the first item of the tuple",
                 "It raises `TypeError`, because a tuple key can't mix ints and strings",
                 "Runs come out highest first, but tied players come out Z-A; use `key=lambda p: (-p.runs, p.name)` without `reverse`",
                 "Tied players come out in random order, because sorting isn't stable with `reverse=True`"], 2,
                "`reverse=True` flips the whole tuple comparison, names included. Negating only the number reverses just that field. Comparing ints with ints and strings with strings inside tuples is fine.",
            ),
            fill(
                "A calculator uses a dict of functions instead of `if/elif`. Fill the blank so this prints `42 5`.",
                """
                import operator
                ops = {"+": operator.add, "-": operator.sub, "*": operator.mul}

                def calc(a, op, b):
                    return ____

                print(calc(6, "*", 7), calc(9, "-", 4))
                """,
                ["ops[op](a)(b)", "op(a, b)", "ops(op)(a, b)", "ops[op](a, b)"], 3,
                "`ops[op]` looks up the function and `(a, b)` calls it. `op` is just the string `\"*\"`, and a dict isn't callable, so `ops(op)` fails.",
                expect="42 5",
            ),
            predict(
                """
                nums = [3, 8, 1, 9]
                big = filter(lambda n: n > 2, nums)
                print(8 in big, list(big))
                """,
                ["True [3, 8, 9]", "True [9]", "True []", "True [1, 9]"], 1,
                "`in` on an iterator consumes it until it finds a match: it takes 3, then 8, and stops. `list(big)` gets only what's left after the filter, which is 9.",
            ),
        ],
    },
    "fn-recursion": {
        "hook": hook(
            picture="You're in a long cinema queue and want your position. You ask the person in front, who asks the person in front of them, and so on. The first person in line just says \"1\" (the base case). Answers pass back, each person adding one. Everyone waiting is a stack frame holding their question.",
            remember="Every recursion needs a base case that answers directly, and each call must move closer to it.",
        ),
        "checks": [
            scenario(
                "You export a forum's comment threads as nested JSON. A spam bot replied to itself 3,000 times, and your recursive `count_replies(comment)` crashes with `RecursionError` on that thread. What's the robust fix?",
                ["Add `@functools.cache` so repeated calls are skipped",
                 "Rewrite it as a loop with an explicit stack (a list of comments still to visit)",
                 "Call `sys.setrecursionlimit(10**6)` at the top of the script",
                 "Wrap it in `try/except RecursionError` and return 0 for that thread"], 1,
                "An explicit stack lives on the heap, so depth no longer matters. A huge recursion limit can crash the interpreter outright, and caching doesn't reduce depth.",
            ),
            order(
                "Arrange the lines to flatten nested lists and print `[1, 2, 3, 4, 5]`.",
                ["def flatten(items):",
                 "    out = []",
                 "    for x in items:",
                 "        if isinstance(x, list):",
                 "            out.extend(flatten(x))",
                 "        else:",
                 "            out.append(x)",
                 "    return out",
                 "print(flatten([1, [2, [3, 4]], 5]))"],
                "A nested list is the recursive case and is flattened first; a plain value is the base case and is appended. Each call gets its own `out`, so the levels don't clash.",
                expect="[1, 2, 3, 4, 5]",
            ),
            predict(
                """
                def build(n, acc=[]):
                    if n == 0:
                        return acc
                    acc.append(n)
                    return build(n - 1, acc)
                print(build(2), build(1))
                """,
                ["[2, 1] [1]", "[2, 1] [2, 1, 1]", "[2, 1, 1] [1]", "[2, 1, 1] [2, 1, 1]"], 3,
                "Both top-level calls use the same default list, and both return that one list. `print` evaluates both calls before printing, so the same `[2, 1, 1]` shows twice.",
            ),
        ],
    },
    "fn-decorators": {
        "hook": hook(
            picture="A decorator is gift-wrapping at a shop counter. You hand over the gift (your function) and get back a wrapped box under the same name. Anyone who opens it later goes through the wrapping first, which can check an ID, log a note or time things, before reaching the gift. The wrapping happens once; the opening happens on every call.",
            remember="`@deco` means `f = deco(f)`, once, at `def` time. The wrapper runs on every call and must return the result.",
        ),
        "checks": [
            scenario(
                "In a Flask app you put a custom `@login_required` under `@app.route` on two views, `dashboard` and `settings`. The app won't start: `AssertionError: View function mapping is overwriting an existing endpoint function: wrapper`. What's the fix?",
                ["Put `@login_required` above `@app.route`",
                 "Rename the two views so their names differ more",
                 "Add `@functools.wraps(fn)` to the wrapper inside `login_required`",
                 "Make `login_required` a class instead of a function"], 2,
                "Flask names each route after the function's `__name__`. Without `wraps`, both views are now called `wrapper`, so they clash. `wraps` copies the real name over. Moving the decorator above the route would register the unprotected function.",
            ),
            fill(
                "Fill the blank so `@repeat(2)` works and this prints `['hi Ravi', 'hi Ravi'] greet`.",
                """
                import functools

                def repeat(times):
                    def deco(fn):
                        @functools.wraps(fn)
                        def wrapper(*args, **kwargs):
                            return [fn(*args, **kwargs) for _ in range(times)]
                        return wrapper
                    return ____

                @repeat(2)
                def greet(name):
                    return "hi " + name

                print(greet("Ravi"), greet.__name__)
                """,
                ["deco(fn)", "wrapper", "deco", "deco()"], 2,
                "`repeat(2)` must return the decorator itself; Python then calls it with `greet`. `fn` and `wrapper` don't exist yet at that level, and `deco()` calls it with no function.",
                expect="['hi Ravi', 'hi Ravi'] greet",
            ),
            review(
                "An AI wrote this retry decorator for a payment call. The gateway is down for all three attempts. What does `charge(order)` do?",
                """
                import time

                def retry(times=3):
                    def deco(fn):
                        def wrapper(*args, **kwargs):
                            for attempt in range(times):
                                try:
                                    return fn(*args, **kwargs)
                                except Exception:
                                    time.sleep(1)
                        return wrapper
                    return deco

                @retry()
                def charge(order): ...
                """,
                ["It raises the last exception after the third try",
                 "It returns `None` after the loop ends, so the caller can't tell the payment failed",
                 "It retries forever, because `return` inside `try` restarts the loop",
                 "It fails at import, because `@retry()` needs a `times` argument"], 1,
                "When every attempt fails, the loop just ends and the wrapper falls off the bottom, returning `None`. Re-raise after the last attempt (and catch only network errors). `@retry()` is fine: it uses the default `times=3`.",
            ),
        ],
    },
}

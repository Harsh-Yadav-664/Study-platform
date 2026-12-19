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


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.

_MORE = {
    "fn-basics": [
        scenario(
            "A billing helper is `def gst(amount): print(amount * 0.18)`. The invoice code `total = amount + gst(amount)` shows the tax on screen, then crashes with `TypeError: unsupported operand type(s) for +: 'int' and 'NoneType'`. What's wrong?",
            ["`gst` must be called with a keyword argument",
             "`gst` prints the tax but returns nothing, so the call gives `None`. It should `return amount * 0.18`",
             "Floats and ints can't be added",
             "`print` inside a function returns the printed text"], 1,
            "`print` shows a value to a person. `return` hands it back to the code that called you. A function without `return` gives `None`.",
        ),
        scenario(
            "A script calls `main()` on line 3, but `def main():` is on line 20. Running it gives `NameError: name 'main' is not defined`. Why?",
            ["Functions must be defined in a separate file",
             "`def` is a statement that runs top to bottom. On line 3, it hasn't run yet, so the name doesn't exist. Call `main()` at the bottom",
             "`main` is a reserved name in Python",
             "Python reads functions only after the first call"], 1,
            "`def` creates the function object when Python reaches that line. Put calls after the definitions, usually at the end under `if __name__ == \"__main__\":`.",
        ),
        predict(
            """
            def check(n):
                if n < 0:
                    return
                return n * 2
                print("never")
            print(check(-1), check(3))
            """,
            ["None 6", "0 6", "never\nNone 6", "Error: SyntaxError"], 0,
            "A bare `return` ends the call and gives `None`. Code after a `return` never runs, but it isn't an error. Linters just warn that it's unreachable.",
        ),
        fill(
            "Read the first word of a function's docstring. Fill the blank so this prints `Return 60`.",
            '''
            def fare(km):
                """Return the auto fare for a trip of km kilometres."""
                return 30 + 15 * km
            print(fare.____.split()[0], fare(2))
            ''',
            ["__doc__", "__name__", "doc", "help"], 0,
            "The first string in a function body becomes its `__doc__`, which `help()` shows. `__name__` is `fare`, and plain `doc` or `help` aren't attributes of a function.",
            expect="Return 60",
        ),
    ],
    "fn-arguments": [
        scenario(
            "Calls like `send_report(data, True, False)` keep getting the two flags swapped. How do you make every caller write the flag names?",
            ["Add a docstring that explains the order",
             "Make them keyword-only: `def send_report(data, *, email=False, archive=False)`",
             "Put the flags before `data`",
             "Use `/` after the flags"], 1,
            "Everything after a bare `*` must be passed by name, so `send_report(data, email=True)` is the only way in. Mixed-up positional booleans become a TypeError instead of a silent bug.",
        ),
        scenario(
            "You write `def book(seat=None, passenger):` and get `SyntaxError: parameter without a default follows parameter with a default`. What's the fix?",
            ["Put required parameters first: `def book(passenger, seat=None):`",
             "Give `passenger` the default `None` too, and change nothing else",
             "Call it only with keywords, the error goes away",
             "Swap `=None` for `:None`"], 0,
            "Positional arguments fill from the left, so Python can't skip a defaulted one and fill a required one after it. Required parameters go first. Giving `passenger` a default would hide a missing value.",
        ),
        predict(
            """
            def ticket(name, age, coach="SL"):
                return f"{name}/{age}/{coach}"
            print(ticket("Anu", coach="3A", age=20))
            print(ticket("Anu", 20, "2A", "x"))
            """,
            ["Anu/20/3A\nError: TypeError", "Anu/3A/20\nError: TypeError", "Anu/20/3A\nAnu/20/2A", "Error: SyntaxError"], 0,
            "Keyword arguments match by name, in any order, after the positional ones. The second call passes four values to a function that takes at most three, so it raises TypeError.",
        ),
        fill(
            "`area` takes positional-only parameters. Fill the blank so this prints `12`.",
            """
            def area(w, h, /):
                return w * h
            print(area(____))
            """,
            ["3, 4", "w=3, h=4", "3, h=4"], 0,
            "Parameters before `/` can only be passed by position. Passing them by name raises TypeError. That rule lets the author rename `w` and `h` later without breaking anyone.",
            expect="12",
        ),
    ],
    "fn-varargs": [
        scenario(
            "A logging wrapper is `def wrapper(*args, **kwargs): return fn(args, kwargs)`. Calling the wrapped `price(100, gst=0.18)` crashes with a TypeError. What's wrong?",
            ["`**kwargs` can't be used with `*args`",
             "It passes the tuple and the dict as two plain arguments. It must unpack them again: `fn(*args, **kwargs)`",
             "Wrappers can only take keyword arguments",
             "`args` must be converted to a list first"], 1,
            "In the signature, the stars pack. In a call, the stars unpack. Without them, `price` gets `((100,), {'gst': 0.18})` as two positional values.",
        ),
        scenario(
            "`def log(*parts, sep):` is called as `log(\"a\", \"b\", \"-\")` and fails with `missing 1 required keyword-only argument: 'sep'`. Why?",
            ["`sep` is a reserved word",
             "Every parameter after `*parts` is keyword-only, so `\"-\"` was swallowed into `parts`. Call `log(\"a\", \"b\", sep=\"-\")` or give `sep` a default",
             "`*parts` only accepts numbers",
             "There must be a `/` before `*parts`"], 1,
            "`*parts` collects all remaining positional arguments, so nothing positional can reach `sep`. That's why `print(*objects, sep=...)` needs `sep=` written out.",
        ),
        predict(
            """
            def total(*nums, tax=0):
                return sum(nums) + tax
            a, b = [100, 200], (50,)
            print(total(*a, *b, tax=10), [*a, *b, *"hi"])
            """,
            ["360 [100, 200, 50, 'h', 'i']", "350 [100, 200, 50, 'hi']", "360 [[100, 200], (50,), 'hi']", "Error: TypeError"], 0,
            "You can unpack several iterables in one call or literal, and they're joined in order. `*\"hi\"` unpacks a string into its characters.",
        ),
        fill(
            "Settings live in a dict. Fill the blank so this prints `ravi@db:5432`.",
            """
            def connect(host, port, user):
                return f"{user}@{host}:{port}"
            cfg = {"host": "db", "port": 5432}
            print(connect(____, user="ravi"))
            """,
            ["**cfg", "*cfg", "cfg"], 0,
            "`**cfg` passes each key as a keyword argument. `*cfg` unpacks only the keys as positional values, so you'd get `host` and `port` as text. Plain `cfg` is one argument and leaves `port` missing.",
            expect="ravi@db:5432",
        ),
    ],
    "fn-mutable-default": [
        scenario(
            "Every new `Cart()` already holds items from other users' carts. The class is `class Cart: items = []` with `def add(self, x): self.items.append(x)`. What's the fix?",
            ["Call `self.items.clear()` before each add",
             "Create the list per object in `__init__`: `self.items = []`",
             "Rename `items` to `_items`",
             "Make `add` a static method"], 1,
            "Same root cause as a mutable default: the list is made once, when the class body runs, and every object shares it. Making it in `__init__` gives each cart its own.",
        ),
        scenario(
            "Ruff flags B006 on `def notify(users, sent=set()):`. What is it warning about?",
            ["Sets can't be default values at all",
             "The default set is created once and shared by every call that doesn't pass `sent`. Use `sent=None` and make a new set inside",
             "The parameter name `sent` shadows a built-in",
             "Default values must be written in capitals"], 1,
            "B006 catches mutable defaults. Anything added to `sent` in one call is still there in the next. The `None` default plus `if sent is None: sent = set()` fixes it.",
        ),
        predict(
            """
            def add(item, bag=[]):
                bag.append(item)
                return bag
            add("pen")
            add("ink")
            print(add.__defaults__, len(add("cap", [])))
            """,
            ["(['pen', 'ink'],) 1", "([],) 1", "(['pen', 'ink'],) 3", "(['pen', 'ink', 'cap'],) 1"], 0,
            "The default list lives in `add.__defaults__`, and the first two calls grew it. Passing your own `[]` uses that list instead, so the default isn't touched.",
        ),
        fill(
            "Fix the tag helper so each call gets a fresh list. Fill the blank so this prints `['a'] ['b']`.",
            """
            def add_tag(tag, tags=None):
                if tags is None:
                    tags = ____
                tags.append(tag)
                return tags
            print(add_tag("a"), add_tag("b"))
            """,
            ["[]", "tags", "()"], 0,
            "`[]` inside the body runs on every call, so each call gets a brand-new list. Leaving `tags` as `None`, or using a tuple, fails because neither has `append`.",
            expect="['a'] ['b']",
        ),
    ],
    "fn-scope": [
        scenario(
            "`app.py` does `from config import DEBUG`, and a function there runs `global DEBUG; DEBUG = True`. Code in `report.py` that reads `config.DEBUG` still sees False. Why?",
            ["`global` only works inside classes",
             "'Global' means this module's own names. It rebound `app.DEBUG`, not `config.DEBUG`. Set `config.DEBUG = True` instead",
             "Booleans can't be changed after import",
             "`report.py` needs its own `global DEBUG`"], 1,
            "Each module has its own global namespace. `from config import DEBUG` copied the reference into `app`. To change the shared setting, assign to the attribute on the `config` module.",
        ),
        scenario(
            "Why does `cache[key] = value` work inside a function without `global cache`, while `cache = {}` inside the same function creates a new local?",
            ["Dicts are always global",
             "`cache[key] = value` only reads the name `cache` and changes the object. `cache = {}` assigns to the name, which makes it local",
             "Python adds `global` automatically for dicts",
             "It doesn't work, it raises UnboundLocalError"], 1,
            "Scope rules are about names, not objects. Changing an object through a name you only read needs no declaration. Assigning to the name is what makes it local.",
        ),
        predict(
            """
            for i in range(3):
                pass
            squares = [j * j for j in range(3)]
            print(i, "j" in dir())
            """,
            ["2 False", "2 True", "3 False", "Error: NameError"], 0,
            "A `for` loop variable stays after the loop with its last value, 2. A comprehension's variable lives in its own scope, so `j` never reaches the module.",
        ),
        fill(
            "A page counter must update the module-level total. Fill the blank so this prints `2`.",
            """
            visits = 0
            def visit():
                ____
                visits += 1
            visit()
            visit()
            print(visits)
            """,
            ["global visits", "nonlocal visits", "visits = visits", "pass"], 0,
            "`+=` assigns, so without a declaration `visits` would be local and unbound. `global` points it at the module's name. `nonlocal` only works for an enclosing function's variable.",
            expect="2",
        ),
    ],
    "fn-closures": [
        scenario(
            "A closure-based rate limiter started with one `nonlocal` counter. Now it also needs reset, a history and a way to read the current state from tests. What's the sensible move?",
            ["Add more `nonlocal` variables and nested functions",
             "Switch to a small class: state as attributes, one method per action",
             "Store the state in global variables instead",
             "Use a lambda for each action"], 1,
            "Closures are great for one function with a little private state. When you need several operations on the same state, a class names things and is easier to test.",
        ),
        scenario(
            "In a notebook, a top-level cell does `for k in keys: funcs.append(lambda: k)`. Later, another cell sets `k = \"x\"`, and every function now returns `\"x\"`. Why?",
            ["Lambdas copy the value when they're created",
             "At module level there's no closure: the lambdas read the global `k` when called. Bind it now with `lambda k=k: k`",
             "Notebooks reset closures between cells",
             "`funcs` was overwritten by the new cell"], 1,
            "A lambda made at the top level looks up `k` in the module's globals each time it runs. A default argument captures the value at creation time.",
        ),
        predict(
            """
            def make(n):
                step = 2
                def f():
                    return n + step
                return f
            g = make(5)
            print(g.__code__.co_freevars, [c.cell_contents for c in g.__closure__])
            """,
            ["('n', 'step') [5, 2]", "() []", "('n',) [5]", "Error: TypeError"], 0,
            "The inner function uses `n` and `step` from the enclosing call, so they're kept in cells. `co_freevars` lists their names and `__closure__` holds the cells with the current values.",
        ),
        fill(
            "Pre-fill the GST rate for food orders. Fill the blank so this prints `210 1050`.",
            """
            from functools import partial
            def price(base, gst):
                return round(base * (1 + gst))
            food = ____(price, gst=0.05)
            print(food(200), food(1000))
            """,
            ["partial", "map", "filter"], 0,
            "`partial` returns a new callable with some arguments already filled in, and it captures the value now, not later. `map` and `filter` don't take keyword arguments like that.",
            expect="210 1050",
        ),
    ],
    "fn-lambda-hof": [
        scenario(
            "A teammate writes `square = lambda x: x * x` at the top of a module. A reviewer asks for a change. Why?",
            ["Lambdas are slower than `def` functions",
             "PEP 8 says: if you give it a name, use `def`. A `def` has a real name in tracebacks and can have a docstring",
             "Lambdas can't take parameters",
             "`square` is a reserved name"], 1,
            "A lambda's name is always `<lambda>`, which makes errors harder to trace. Lambdas are best used inline, like a short `key=` function.",
        ),
        scenario(
            "Daily totals are computed with `reduce(lambda a, b: a + b, amounts)`. On a day with no orders it crashes with `TypeError: reduce() of empty iterable with no initial value`. What's the cleaner fix?",
            ["Wrap it in `try/except` and return None",
             "Use `sum(amounts)`, which returns 0 for an empty list",
             "Add a dummy 0 to every list",
             "Use `map` instead of `reduce`"], 1,
            "`sum` says what you mean and handles empty input. `reduce` needs an explicit start value for that. For products, `math.prod` plays the same role.",
        ),
        predict(
            """
            def shout(s):
                return s.upper() + "!"
            actions = {"loud": shout, "quiet": str.lower}
            f = actions["loud"]
            print(f("hi"), actions["quiet"]("OK"), callable(f), callable(f("x")), (lambda: 0).__name__)
            """,
            ["HI! ok True False <lambda>", "HI! OK True True lambda", "hi! ok True False <lambda>", "Error: TypeError"], 0,
            "Functions are objects, so a dict can hold them and you call them later. `callable` is True for the function, but False for the string it returns. Every lambda is named `<lambda>`.",
        ),
        fill(
            "Find the top scorer. Fill the blank so this prints `Rohit`.",
            """
            players = [("Virat", 45), ("Rohit", 82), ("Gill", 12)]
            best = max(players, key=____)
            print(best[0])
            """,
            ["lambda p: p[1]", "lambda p: p[0]", "len"], 0,
            "`key` tells `max` what to compare, here the runs. `p[0]` compares names, and `Virat` is last alphabetically. Every tuple has length 2, so `len` just returns the first one.",
            expect="Rohit",
        ),
    ],
    "fn-recursion": [
        scenario(
            "To parse very deep JSON, someone added `sys.setrecursionlimit(10**6)`. Now the process sometimes dies with a segmentation fault and no Python traceback. What's going on?",
            ["The JSON file is corrupted",
             "The limit protects the real C stack. Raising it lets recursion overflow that stack and crash the interpreter. Rewrite with an explicit stack",
             "`setrecursionlimit` only accepts values up to 5000",
             "It's a memory leak in the json module"], 1,
            "The recursion limit is a safety net. Past it, a RecursionError is a clean failure, but a C stack overflow kills the process. For unknown depth, loop with your own list as a stack.",
        ),
        scenario(
            "`Report.compute(self)` is decorated with `@lru_cache`. The service creates thousands of reports a day, and memory keeps growing even after reports are discarded. Why?",
            ["`lru_cache` copies the whole class",
             "The cache key includes `self`, so the cache holds a reference to every report and none can be freed",
             "Methods can't be cached at all",
             "`lru_cache` stores results on disk"], 1,
            "A cache on a method keeps every `self` it has seen alive. Use `cached_property` for per-object caching, or cache a module-level function keyed on plain values.",
        ),
        predict(
            """
            from functools import lru_cache
            @lru_cache(maxsize=None)
            def sq(n):
                return n * n
            for n in [2, 3, 2, 2]:
                sq(n)
            info = sq.cache_info()
            print(info.hits, info.misses)
            """,
            ["2 2", "3 1", "1 3", "0 4"], 0,
            "The first 2 and the first 3 are misses, so they compute and get stored. The two later calls with 2 are hits. `cache_info()` counts both.",
        ),
        fill(
            "Find the depth of a comment tree (a comment with no replies has depth 1). Fill the blank so this prints `3`.",
            """
            def depth(node):
                if not node["kids"]:
                    return 1
                return 1 + ____(depth(k) for k in node["kids"])
            tree = {"kids": [{"kids": []}, {"kids": [{"kids": []}]}]}
            print(depth(tree))
            """,
            ["max", "sum", "min"], 0,
            "Depth follows the deepest branch, so take the `max` over the children. `sum` adds branches together (gives 4), and `min` follows the shallowest one (gives 2).",
            expect="3",
        ),
    ],
    "fn-decorators": [
        scenario(
            "`retry` is a factory: `def retry(times=3): def deco(fn): ...`. Someone wrote `@retry` without brackets on `charge(order)`. Now `charge(order)` returns a function object and nothing gets charged. Why?",
            ["`retry` only works on methods",
             "Without brackets, `retry` received `charge` as `times` and returned `deco`. So calling `charge(order)` just builds a wrapper. Use `@retry()`",
             "Decorators can't take default arguments",
             "The function needs `return` added"], 1,
            "A decorator with arguments has three levels. `@retry()` calls the factory first and gets the real decorator. `@retry` skips that step, so every layer is off by one.",
        ),
        scenario(
            "A plugin system uses `def register(fn): HANDLERS[fn.__name__] = fn` as a decorator. Registration works, but calling `export_csv(data)` directly gives `TypeError: 'NoneType' object is not callable`. What's missing?",
            ["`register` must `return fn` so the name keeps pointing to the function",
             "`HANDLERS` must be a list",
             "Use `@functools.wraps(fn)` inside `register`",
             "Decorated functions can only be called through `HANDLERS`"], 0,
            "`@register` means `export_csv = register(export_csv)`. A function without `return` gives `None`, so the name now holds `None`. Registration decorators return the original function unchanged.",
        ),
        predict(
            """
            import functools
            def counted(fn):
                @functools.wraps(fn)
                def wrapper(*args):
                    wrapper.calls += 1
                    return fn(*args)
                wrapper.calls = 0
                return wrapper
            @counted
            def ping():
                return "pong"
            ping()
            ping()
            print(ping.calls, ping.__name__, ping.__wrapped__())
            """,
            ["2 ping pong", "2 wrapper pong", "0 ping pong", "3 ping pong"], 0,
            "Functions can carry attributes, so the wrapper keeps its own count. `wraps` copies the name and sets `__wrapped__` to the original. Calling the original directly doesn't touch the counter.",
        ),
        fill(
            "A logging decorator must keep the function's result. Fill the blank so this prints `call add` then `5`.",
            """
            def logged(fn):
                def wrapper(*args, **kwargs):
                    print("call", fn.__name__)
                    ____ fn(*args, **kwargs)
                return wrapper
            @logged
            def add(a, b):
                return a + b
            print(add(2, 3))
            """,
            ["return", "yield", "assert"], 0,
            "The wrapper replaces the function, so it must return the result itself. Without `return`, every call gives `None`. `yield` turns the wrapper into a generator, so the body doesn't even run.",
            expect="call add\n5",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

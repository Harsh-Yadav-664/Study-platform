from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "adv-object-model": {
        "hook": hook(
            picture="Python finds `obj.attr` the way you hunt for a charger at home: your own bag first (the instance), then the family drawer (the class), then the grandparents' cupboard (the base classes), always in that order. Built-in operations like `len(obj)` or `a + b` skip your bag and go straight to the family drawer: they only ask the class.",
            remember="Normal lookup: instance, then class, then bases. Special methods are looked up on the class only.",
        ),
        "checks": [
            scenario(
                "Your API validator does `if type(payload) == dict:` and rejects anything else. Another team's service builds payloads with `collections.defaultdict`, and every one of their requests is now rejected. What's the right fix?",
                ["Change it to `type(payload) is dict`",
                 "Ask the other team to stop using `defaultdict`, because it isn't JSON-serialisable",
                 "Check with `isinstance(payload, dict)` (or `collections.abc.Mapping`), which accepts subclasses",
                 "Wrap every payload in `dict(payload)` before the check and keep `type() ==`"], 2,
                "`type()` gives the exact class, and `defaultdict` is a subclass of `dict`, so the check fails. `isinstance` respects inheritance. `type(...) is dict` has the same bug, and a `defaultdict` serialises to JSON fine.",
            ),
            order(
                "Arrange the class so `Money + Money` works and `Money + 3` raises `TypeError` instead of giving a wrong answer.",
                ["from collections import namedtuple",
                 "class Money(namedtuple(\"Money\", \"paise\")):",
                 "    def __add__(self, other):",
                 "        if not isinstance(other, Money):",
                 "            return NotImplemented",
                 "        return Money(self.paise + other.paise)",
                 "print(Money(150) + Money(75))",
                 "print(Money(150) + 3)"],
                "Returning `NotImplemented` tells Python to try `int.__radd__`, which also declines, so Python raises `TypeError`. The successful print must come first, because the error stops the program.",
                expect="Money(paise=225)\nError: TypeError",
            ),
            predict(
                """
                class Basket:
                    def __init__(self, items):
                        self.items = items
                    def __len__(self):
                        return len(self.items)
                    def __iter__(self):
                        return iter(self.items)
                print(bool(Basket([])), "dal" in Basket(["rice", "dal"]), bool(Basket([0])))
                """,
                ["True True False", "False True True", "False Error: TypeError", "False True False"], 1,
                "With no `__bool__`, truthiness falls back to `__len__`, and with no `__contains__`, `in` falls back to `__iter__`. `Basket([0])` has length 1, so it's truthy even though its only item is falsy.",
            ),
        ],
    },
    "adv-descriptors": {
        "hook": hook(
            picture="A descriptor is a security guard posted at one door of a building (the class). Anyone reading or writing that attribute on any instance passes the guard, who can check ID, log the visit or work out an answer. A guard who also checks people going in (`__set__`) can't be bypassed. A guard who only watches the way out (`__get__`) is skipped once the instance keeps its own copy.",
            remember="Descriptors live on the class. With __set__ they beat the instance dict; with only __get__ they don't.",
        ),
        "checks": [
            scenario(
                "An `Order` class has `@functools.cached_property def total(self)` that sums its line items. After the app adds an item, `order.total` still shows the old amount. What's happening?",
                ["`cached_property` caches one value per class, so all orders share a total",
                 "The first read stored the result in the instance's `__dict__`; later reads never call the function. Delete it (`del order.total`) after changes, or use a plain `property`",
                 "`cached_property` is a data descriptor, so it ignores new items",
                 "The list of items was copied when the order was created"], 1,
                "`cached_property` is a non-data descriptor: after the first call the instance attribute shadows it. The cache is per instance, not per class, so other orders aren't affected.",
            ),
            fill(
                "Fill the blank so each `Item` keeps its own validated `qty` and `price`.",
                """
                class Positive:
                    def __set_name__(self, owner, name):
                        self.key = "_" + name
                    def __get__(self, obj, owner):
                        return getattr(obj, self.key)
                    def __set__(self, obj, value):
                        if value <= 0:
                            raise ValueError(f"{self.key[1:]} must be > 0")
                        setattr(obj, ____, value)
                class Item:
                    qty = Positive()
                    price = Positive()
                    def __init__(self, qty, price):
                        self.qty, self.price = qty, price
                a, b = Item(2, 50), Item(5, 10)
                print(a.qty * a.price, b.qty * b.price)
                """,
                ['"qty"', '"_value"', "self.key", "self"], 2,
                "`self.key` is `_qty` or `_price`, a private slot on each instance. Writing `\"qty\"` would call the descriptor's own `__set__` again and recurse forever, and one shared `\"_value\"` name doesn't match what `__get__` reads.",
                expect="100 50",
            ),
            review(
                "An AI wrote this reusable field for a student portal. What's wrong?",
                """
                class Percent:
                    def __get__(self, obj, owner):
                        return self.value
                    def __set__(self, obj, value):
                        if not 0 <= value <= 100:
                            raise ValueError("0-100 only")
                        self.value = value

                class Student:
                    attendance = Percent()
                """,
                ["Line 5: the chained comparison only checks the upper bound",
                 "Line 10: descriptors must be created in `__init__`, not in the class body",
                 "Line 4: `__set__` should return the value",
                 "Line 7: the value is stored on the one shared descriptor, so every student shows the last attendance set"], 3,
                "There's one `Percent` object for the whole class. Store per-instance data on `obj`, for example under a name from `__set_name__`. `0 <= value <= 100` checks both bounds.",
            ),
        ],
    },
    "adv-metaclasses": {
        "hook": hook(
            picture="A `class` statement is an application form. Python first fills the form in by running the class body, then hands it to the registrar, the metaclass (`type` unless you say otherwise), who stamps it and issues the class. A custom metaclass is a fussy registrar who can check or change every form before stamping it.",
            remember="The body runs first, then the metaclass builds the class. Try __init_subclass__ or a decorator before a metaclass.",
        ),
        "checks": [
            scenario(
                "Every exporter class in your project should auto-register under its `name` when it's defined. A teammate wrote a 40-line metaclass for it, and now a class that also inherits from `abc.ABC` fails with a metaclass conflict. What's the simplest fix?",
                ["Use `__init_subclass__` on the base class to register each subclass; no custom metaclass needed",
                 "Put a class decorator on the base class; decorators are inherited by subclasses",
                 "Register each exporter inside its `__init__`",
                 "Drop `abc.ABC`, since metaclasses and abstract classes can't be combined"], 0,
                "`__init_subclass__` runs for every subclass at definition time and works alongside `ABCMeta`. A decorator applies only to the class it decorates, and `__init__` runs only when an instance is created.",
            ),
            order(
                "Arrange the lines so `Token` can't be subclassed: the program prints `Final` and then fails with `TypeError`.",
                ["class Final(type):",
                 "    def __new__(mcls, name, bases, ns):",
                 "        for base in bases:",
                 "            if isinstance(base, Final):",
                 "                raise TypeError(f\"{base.__name__} is final\")",
                 "        return super().__new__(mcls, name, bases, ns)",
                 "class Token(metaclass=Final): pass",
                 "print(type(Token).__name__)",
                 "class Fake(Token): pass"],
                "A subclass of `Token` gets `Final` as its metaclass too, so `Final.__new__` runs for it and sees a base that `Final` built. The return must come after the loop, or the check never runs.",
                expect="Final\nError: TypeError",
            ),
            predict(
                """
                class Meta(type):
                    def describe(cls):
                        return f"class {cls.__name__}"
                class Report(metaclass=Meta):
                    pass
                print(Report.describe())
                print(Report().describe())
                """,
                ["class Report\nclass Report", "class Report\nError: AttributeError",
                 "Error: AttributeError", "class Meta\nError: AttributeError"], 1,
                "`Report` is an instance of `Meta`, so it gets `Meta`'s methods. An instance of `Report` looks only in `Report` and its bases, never in the metaclass.",
            ),
        ],
    },
    "adv-memory": {
        "hook": hook(
            picture="Reference counting is a library book's borrower list: when the last borrower returns it, the book goes back on the shelf at once. A cycle is two books each listed as borrowed by the other. Nobody wants them, yet neither list ever empties. The garbage collector is the librarian who now and then spots such groups and shelves them.",
            remember="An object dies when its last reference goes. Only cycles wait for the garbage collector.",
        ),
        "checks": [
            scenario(
                "An access check reads `if order.user_id is current_user.id:`. It passes for every test account, but the first real customers (ids above 1000) get 'access denied' on their own orders. Why?",
                ["`is` compares identity; CPython pre-creates ints only from -5 to 256, so small test ids share one object and big ids usually don't. Use `==`",
                 "Ids above 1000 overflow and wrap around",
                 "Database ids arrive as strings, so `is` can never match",
                 "`is` is slower than `==`, so the check times out under load"], 0,
                "Two equal large ints made separately are two objects, so `is` returns False. Small ints are cached, which hid the bug in tests. Value checks always use `==`; keep `is` for `None` and sentinels.",
            ),
            fill(
                "An image editor caches decoded images by name, but the cache must not keep an image alive once the editor closes it. Fill the blank.",
                """
                import weakref
                class Image:
                    def __init__(self, name):
                        self.name = name
                cache = weakref.____()
                img = Image("logo.png")
                cache["logo"] = img
                print(len(cache), end=" ")
                del img
                print(len(cache))
                """,
                ["WeakKeyDictionary", "WeakSet", "WeakValueDictionary", "ref"], 2,
                "A `WeakValueDictionary` drops an entry once nothing else refers to its value. A `WeakKeyDictionary` holds its keys weakly, and a `str` key can't be weakly referenced; a `WeakSet` has no `cache[key] = ...`.",
                expect="1 0",
            ),
            scenario(
                "A web server loads a 3 GB model, then forks 8 worker processes that only read it. Memory per worker keeps climbing even though no code changes the model, because pages shared with the parent get copied. Which `gc` call is designed for this?",
                ["`gc.collect()` in each worker right after it starts",
                 "`gc.set_threshold(0)` in the parent after forking",
                 "`gc.freeze()` in the parent just before forking, so collector passes stop touching those objects",
                 "`gc.disable()` in each worker, then `del model` in the parent"], 2,
                "A collection pass writes to every tracked object it scans, which forces copy-on-write pages to be copied. `gc.freeze()` moves everything into a permanent generation the collector ignores. Forcing `gc.collect()` in each worker touches every object straight away, the opposite of what you want.",
            ),
        ],
    },
    "adv-pattern-matching": {
        "hook": hook(
            picture="`match` is a parcel-sorting desk with labelled trays in a row. Each parcel is checked against tray 1, then tray 2, and drops into the first tray whose label fits, never more than one. A label can describe a shape, like 'a box with two stickers', not just an exact address, and it can copy details off the parcel as it sorts.",
            remember="First matching case wins. Bare names capture; literals and dotted names compare.",
        ),
        "checks": [
            scenario(
                "To tidy up, you replace `case 404:` with `case NOT_FOUND:` using a module constant `NOT_FOUND = 404`. Now the file won't even import: `SyntaxError: name capture 'NOT_FOUND' makes remaining patterns unreachable`. What's the fix?",
                ["Move that case to the end of the `match`",
                 "Declare `global NOT_FOUND` inside the function",
                 "Write it as `case \"NOT_FOUND\":`",
                 "Use a dotted name such as `case HTTPStatus.NOT_FOUND:` (or an Enum member), which is compared, not captured"], 3,
                "A bare name in a pattern captures anything, so it would swallow every later case. Dotted names are value patterns. Moving it to the end compiles, but then it catches everything that reaches it, silently.",
            ),
            order(
                "Arrange the chat-event handler so it prints `say hi empty message ignored`.",
                ["def handle(event):",
                 "    match event:",
                 "        case {\"type\": \"msg\", \"text\": str(text)} if text.strip():",
                 "            return f\"say {text}\"",
                 "        case {\"type\": \"msg\"}:",
                 "            return \"empty message\"",
                 "        case _:",
                 "            return \"ignored\"",
                 "print(handle({\"type\": \"msg\", \"text\": \"hi\"}), handle({\"type\": \"msg\", \"text\": \" \"}), handle([1]))"],
                "The specific case with the guard must come first; the broad `{\"type\": \"msg\"}` would otherwise catch both messages. `case _` must be last, or Python refuses to compile the unreachable cases after it.",
                expect="say hi empty message ignored",
            ),
            predict(
                """
                def route(req):
                    match req:
                        case {"path": "/login", **rest}:
                            return f"login {sorted(rest)}"
                        case {"path": p}:
                            return f"page {p}"
                print(route({"path": "/login", "user": "ria", "ip": "10.0.0.1"}),
                      route({"path": "/home", "lang": "hi"}), route({"url": "/"}))
                """,
                ["login ['ip', 'user'] page /home None", "login [] page /home None",
                 "login ['ip', 'user'] Error: TypeError", "login ['ip', 'user'] page /home Error: MatchError"], 0,
                "Mapping patterns allow extra keys, and `**rest` collects them. When no case matches, `match` does nothing, so the function falls off the end and returns `None`.",
            ),
        ],
    },
    "adv-operators": {
        "hook": hook(
            picture="A chained comparison is a height check at a ride: 'taller than 120 cm and shorter than 190 cm' is written `120 < h < 190`, and both checks look at the same `h`. Python never compares the result of the first check with 190. Every operator in a chain works this way, including `==`, `in` and `is`.",
            remember="`a < b < c` means `a < b and b < c`. When precedence isn't obvious, add brackets.",
        ),
        "checks": [
            scenario(
                "In a pandas notebook, `df[df.age > 18 & df.marks > 60]` raises `ValueError: The truth value of a Series is ambiguous`. What's the fix?",
                ["Replace `&` with `and`",
                 "Wrap each comparison in brackets: `df[(df.age > 18) & (df.marks > 60)]`",
                 "Convert both columns to `float` first",
                 "Use `df.query` only; boolean indexing can't combine conditions"], 1,
                "`&` binds tighter than `>`, so Python reads `df.age > (18 & df.marks) > 60`, a chained comparison that needs the truth value of a Series. `and` fails the same way, because it also asks for one True or False.",
            ),
            fill(
                "Fill the blank so the loop prints the Fibonacci numbers `1 1 2 3 5 8` with no temporary variable.",
                """
                a, b = 0, 1
                for _ in range(6):
                    a, b = ____
                    print(a, end=" ")
                """,
                ["a + b, b", "b, a", "b, a + b", "b + a, a + b"], 2,
                "The whole right side is evaluated with the old `a` and `b` before either name is rebound. `a + b, b` never changes `b`, and `b, a` just swaps the two values back and forth.",
                expect="1 1 2 3 5 8",
            ),
            predict(
                """
                calls = []
                def check(name, result):
                    calls.append(name)
                    return result
                ok = check("stock", 0) and check("payment", True) or check("fallback", "manual")
                print(ok, calls)
                """,
                ["False ['stock', 'payment', 'fallback']", "manual ['stock', 'fallback']",
                 "0 ['stock']", "manual ['stock', 'payment', 'fallback']"], 1,
                "`and` binds tighter than `or`. `0` is falsy, so `and` stops without calling the payment check, and `or` moves on to the fallback. Both return an operand, not a bool, so `ok` is the string `'manual'`.",
            ),
        ],
    },
    "adv-floats": {
        "hook": hook(
            picture="Write 1/3 as a decimal and you get 0.3333... and must stop somewhere. Binary has the same problem with 0.1: it becomes an endless pattern, and Python keeps only the first 53 bits. So 0.1 is stored as the nearest binary fraction, a hair off, and those hairs add up.",
            remember="Floats are close binary approximations. Compare with math.isclose; keep money in integer paise or Decimal.",
        ),
        "checks": [
            scenario(
                "Your billing code switched from floats to `Decimal`, but an invoice line `Decimal(19.99) * 3` still prints `59.96999999999999531041794398`. What's the fix?",
                ["Set `decimal.getcontext().prec = 2`",
                 "Switch back to floats and call `round(x, 2)` at the end",
                 "Multiply by `Decimal(3)` instead of the plain int `3`",
                 "Build the price from a string: `Decimal(\"19.99\")`"], 3,
                "`Decimal(19.99)` copies the float's exact binary value, error included. From the string it's exactly 19.99. `prec` counts significant digits, not decimal places, so `prec = 2` would give `60`.",
            ),
            order(
                "Arrange the lines to add 10% tax to a price and round the bill half-up to paise, printing `1.0150 11.17`.",
                ["from decimal import Decimal, ROUND_HALF_UP",
                 "price = Decimal(\"10.15\")",
                 "tax = price * Decimal(\"0.10\")",
                 "total = (price + tax).quantize(Decimal(\"0.01\"), rounding=ROUND_HALF_UP)",
                 "print(tax, total)"],
                "Decimal keeps the trailing zeros of exact arithmetic, so the tax shows as `1.0150`. The total is exactly 11.165: `ROUND_HALF_UP` gives 11.17, while the default half-even mode would give 11.16.",
                expect="1.0150 11.17",
            ),
            predict(
                """
                t = 0.0
                for _ in range(10):
                    t += 0.1
                print(t == 1.0, sum([0.1] * 10) == 1.0, 2**53 + 1.0 == 2**53)
                """,
                ["False False False", "True True False", "False True True", "False False True"], 2,
                "The loop adds the error ten times and ends at 0.9999999999999999. Since 3.12, `sum()` of floats compensates for rounding error and lands on 1.0. Above 2**53 a float can't hold every integer, so adding 1.0 rounds straight back.",
            ),
        ],
    },
    "adv-bytecode": {
        "hook": hook(
            picture="Python runs a script like a restaurant runs an order. The waiter (the compiler) first rewrites what you said into a short kitchen ticket (bytecode), and the cooks (the interpreter loop) follow the ticket one instruction at a time. Tickets are kept in `__pycache__`, so a repeat order skips the rewriting.",
            remember="Source is compiled to bytecode before it runs. Scope and constants are fixed then; one line can be many instructions.",
        ),
        "checks": [
            scenario(
                "You're building a small bot framework. Command handlers may declare any of the parameters `user`, `args` and `db`, and you want to pass each handler only the ones it asks for. What's the reliable way to find them?",
                ["Read `handler.__code__.co_varnames`; it lists exactly the parameters",
                 "Read the handler's source with a regex for `def`",
                 "Use `inspect.signature(handler).parameters` and pass the matching keyword arguments",
                 "Call it with all three and retry with fewer on `TypeError`"], 2,
                "`inspect.signature` understands defaults, keyword-only parameters and decorated functions. `co_varnames` also lists every local variable after the parameters, so a handler with a local named `db` would get one by mistake.",
            ),
            fill(
                "Fill the blank so this prints only the function's parameter names.",
                """
                def bill(amount, rate=0.18):
                    tax = amount * rate
                    return amount + tax
                code = bill.__code__
                print(code.co_varnames[:____])
                """,
                ["len(code.co_varnames)", "1", "code.co_argcount", "code.co_nlocals"], 2,
                "`co_varnames` lists parameters first, then other locals like `tax`. `co_argcount` counts the positional parameters, so slicing by it keeps just those. `co_nlocals` counts every local, `tax` included.",
                expect="('amount', 'rate')",
            ),
            predict(
                """
                import ast
                print(ast.literal_eval("[1, (2, 3), {'a': None}]"))
                print(ast.literal_eval("2 ** 10"))
                """,
                ["[1, (2, 3), {'a': None}]\nError: ValueError", "[1, (2, 3), {'a': None}]\n1024",
                 "Error: ValueError", "[1, (2, 3), {'a': None}]\nError: SyntaxError"], 0,
                "`literal_eval` accepts only literals and containers of them. `2 ** 10` parses fine but is an operation, so it raises `ValueError`. That's the point: it is a safe parser, not a calculator.",
            ),
        ],
    },
    "adv-performance": {
        "hook": hook(
            picture="Speeding up Python is like cutting a commute. Driving a little faster on the same route (micro-tweaks) saves a minute; taking the metro instead of three buses (a better algorithm or data structure) saves an hour. And you time the trip first, because the slow stretch is rarely where you guessed.",
            remember="Measure first, then fix the algorithm or data structure before tweaking lines.",
        ),
        "checks": [
            scenario(
                "A report endpoint takes 4 seconds. A teammate rewrote every loop as a comprehension and got it to 3.9 seconds. What should come next?",
                ["Rewrite the hot functions in Cython",
                 "Replace all lists with tuples",
                 "Add `@lru_cache` to every function in the module",
                 "Profile the request with `cProfile` (or a sampling profiler) to see where the time actually goes"], 3,
                "Guessing gave a 2.5% gain. A profile often shows the real cost elsewhere, such as hundreds of database queries in a loop. Caching everything can return stale data and hold memory without touching the slow part.",
            ),
            order(
                "Arrange the lines to compute a 3-reading moving average from a sensor, printing `[20, 30, 40]`.",
                ["from collections import deque",
                 "window, averages = deque(maxlen=3), []",
                 "for reading in [10, 20, 30, 40, 50]:",
                 "    window.append(reading)",
                 "    if len(window) == 3:",
                 "        averages.append(sum(window) // 3)",
                 "print(averages)"],
                "A `deque` with `maxlen` drops the oldest item in O(1) when a new one arrives, so there is no `pop(0)` shifting a list. Append before checking the length, or the first full window is missed.",
                expect="[20, 30, 40]",
            ),
            predict(
                """
                from functools import cache
                calls = 0
                @cache
                def fib(n):
                    global calls
                    calls += 1
                    return n if n < 2 else fib(n - 1) + fib(n - 2)
                print(fib(30), calls)
                fib(30)
                print(calls)
                """,
                ["832040 31\n31", "832040 31\n62", "832040 2692537\n5385074", "832040 30\n30"], 0,
                "With the cache, each `n` from 0 to 30 is computed once: 31 calls instead of about 2.7 million. The second `fib(30)` is a cache hit, so the body doesn't run again.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.
from lib import fill, order, predict, scenario  # noqa: E402

_MORE = {
    "adv-object-model": [
        predict(
            """
            class Ticket:
                def __init__(self, pnr):
                    self.pnr = pnr
                def __repr__(self):
                    return f"Ticket({self.pnr!r})"
                def __str__(self):
                    return f"PNR {self.pnr}"

            t = Ticket("4521")
            print(t, [t], f"{t!r}")
            """,
            ["PNR 4521 [Ticket('4521')] Ticket('4521')", "PNR 4521 [PNR 4521] Ticket('4521')", "Ticket('4521') [Ticket('4521')] Ticket('4521')", "PNR 4521 [PNR 4521] PNR 4521"], 0,
            """
            `print` uses `__str__`, the friendly form. A list shows its items with `__repr__`, the developer form, and `!r` asks for `__repr__` too. If you write only one, write `__repr__`: `str()` falls back to it.
            """,
        ),
        scenario(
            "Every customer in a food app sees the same items in their cart. The class starts with `class Cart:` then `items = []` at class level, and `add` does `self.items.append(item)`. What's wrong?",
            ["`items` lives on the class, so every cart shares one list. Create it per object in `__init__` with `self.items = []`",
             "`append` should be `self.items = self.items + [item]` to be safe",
             "Lists can't be attributes; use a tuple",
             "The class needs `__slots__`"], 0,
            """
            `self.items` isn't on the object, so lookup finds the class attribute and `append` changes that shared list. Setting `self.items = []` in `__init__` puts a separate list in each object's own `__dict__`. Rebinding with `+` would hide the bug for some carts but not fix the design.
            """,
        ),
        scenario(
            "A `Money` class has `def __eq__(self, other): return self.paise == other.paise`. The line `if price == None:` now crashes with `AttributeError: 'NoneType' object has no attribute 'paise'`. What's the correct `__eq__`?",
            ["Return `NotImplemented` when `other` isn't a `Money`, so Python tries the other side and then falls back to identity, giving False",
             "Wrap the comparison in `try/except` and return True on error",
             "Return False only for `None` and keep the rest",
             "Delete `__eq__`; Python compares fields on its own"], 0,
            """
            `NotImplemented` tells Python 'I don't know how to compare with that', so it asks the other object, then falls back to `is`. That keeps `== None` and comparisons with other types working. Without `__eq__`, objects compare by identity, not by fields. (Also, write `is None`.)
            """,
        ),
        fill(
            "Fill the method name so a `Discount` object can be called like a function and this prints `400`.",
            """
            class Discount:
                def __init__(self, pct):
                    self.pct = pct
                def ____(self, price):
                    return price * (100 - self.pct) // 100

            festive = Discount(20)
            print(festive(500))
            """,
            ["__call__", "__get__", "__repr__"], 0,
            """
            Writing `festive(500)` runs `type(festive).__call__(festive, 500)`. Objects with `__call__` act like functions that also carry settings, here the percentage. Without it you get `TypeError: 'Discount' object is not callable`.
            """,
            expect="400",
        ),
    ],
    "adv-descriptors": [
        predict(
            """
            class Bus:
                def honk(self):
                    return "poo"

            b = Bus()
            print(Bus.honk.__get__(b)(), b.honk == Bus.honk.__get__(b), b.honk is b.honk)
            """,
            ["poo True False", "poo True True", "poo False False", "Error: AttributeError"], 0,
            """
            Functions are descriptors: reading `b.honk` calls `Bus.honk.__get__(b)`, which builds a bound method that remembers `b`. A new bound method is made on every access, so two of them are equal but not the same object.
            """,
        ),
        predict(
            """
            import types
            cfg = types.ModuleType("config")
            cfg.timeout = 30
            cfg.__getattr__ = lambda name: f"default-{name}"
            print(cfg.timeout, cfg.retries)
            """,
            ["30 default-retries", "30 default-timeout", "Error: AttributeError", "default-timeout default-retries"], 0,
            """
            Since Python 3.7 a module can define `__getattr__` (PEP 562). It runs only when normal lookup fails, so `timeout` is found as usual and only the missing `retries` reaches the hook. It's handy for deprecation warnings and lazy imports.
            """,
        ),
        scenario(
            "A student profile class validates names with `def __setattr__(self, key, value):` that checks `value`, then does `self.name = value`. Creating any profile crashes with `RecursionError`. What's the fix?",
            ["Store the value with `super().__setattr__(key, value)` (or `object.__setattr__`), because `self.name = ...` calls `__setattr__` again",
             "Use `self.__dict__.name = value`",
             "Raise the recursion limit with `sys.setrecursionlimit`",
             "Rename the method to `__set__`"], 0,
            """
            Every assignment on the object goes through `__setattr__`, including the one inside it, so it calls itself forever. Handing off to the parent's `__setattr__` does the actual store. `__set__` is the descriptor method and belongs on a different class.
            """,
        ),
        scenario(
            "`Account.balance` is a read-only `@property` computed from transactions. To 'fix' a test, a teammate writes `acct.__dict__[\"balance\"] = 0`, then reads `acct.balance`. What do they get?",
            ["Still the computed balance: a property defines `__set__`, so it's a data descriptor and wins over the instance dict",
             "0, because the instance dict is always checked first",
             "`AttributeError: can't set attribute`",
             "0 the first time, then the computed value"], 0,
            """
            Data descriptors (those with `__set__` or `__delete__`) sit above the instance dict in lookup order, so the dict entry is ignored. Non-data descriptors like plain methods and `cached_property` are the ones an instance value can shadow.
            """,
        ),
        fill(
            "This is how `cached_property` works inside. Fill the key so the first read stores the value on the object and later reads skip the descriptor. It should print `loading` once.",
            """
            class lazy:
                def __init__(self, fn):
                    self.fn = fn
                def __get__(self, obj, owner):
                    value = self.fn(obj)
                    obj.__dict__[____] = value
                    return value

            class Report:
                @lazy
                def rows(self):
                    print("loading")
                    return [1, 2]

            r = Report()
            print(r.rows, r.rows)
            """,
            ["self.fn.__name__", '"value"', "owner"], 0,
            """
            `lazy` only has `__get__`, so it's a non-data descriptor, and an entry with the same name in the instance dict wins on the next read. Storing it under `rows` means the second `r.rows` never calls the descriptor. Any other key leaves `rows` missing, so it loads again.
            """,
            expect="loading\n[1, 2] [1, 2]",
        ),
    ],
    "adv-metaclasses": [
        predict(
            """
            class Field:
                def __set_name__(self, owner, name):
                    print("set_name", name)

            class Base:
                def __init_subclass__(cls, **kw):
                    super().__init_subclass__(**kw)
                    print("init_subclass", cls.__name__)

            class User(Base):
                print("body")
                email = Field()
            """,
            ["body\nset_name email\ninit_subclass User", "body\ninit_subclass User\nset_name email", "set_name email\nbody\ninit_subclass User", "init_subclass User\nbody\nset_name email"], 0,
            """
            The class body runs first, collecting names. Then `type.__new__` builds the class, which calls `__set_name__` on each descriptor, and then the parent's `__init_subclass__`. So descriptors are ready by the time `__init_subclass__` looks at the class.
            """,
        ),
        predict(
            """
            class MA(type): pass
            class MB(type): pass
            class A(metaclass=MA): pass
            class B(metaclass=MB): pass
            class C(A, B): pass
            print("created")
            """,
            ["Error: TypeError", "created", "Error: AttributeError", "Error: MetaclassError"], 0,
            """
            A class has exactly one metaclass, and it must be a subclass of every parent's metaclass. MA and MB are unrelated, so Python can't choose and raises a metaclass conflict `TypeError`. The fix is a metaclass that inherits from both, or not using metaclasses at all.
            """,
        ),
        scenario(
            "A teammate wrote a metaclass so every model class gets a `to_dict()` method. New hires find it confusing, and it clashes with a library's own metaclass. What's the simpler design?",
            ["A normal base class (or a class decorator, or `dataclasses.asdict`) that provides `to_dict`. Metaclasses are for changing how classes are built, not for sharing methods",
             "A second metaclass that inherits from the first",
             "Copy `to_dict` into every model",
             "Use `__init_subclass__` to add `to_dict` at runtime with `setattr`"], 0,
            """
            Sharing a method is exactly what inheritance does. A metaclass adds a hidden layer and causes conflicts when combined with other metaclasses (ORMs, ABCs). Reach for one only when simpler hooks like `__init_subclass__` or decorators can't do the job.
            """,
        ),
        scenario(
            "Each payment provider subclass must set a `fee_percent`. Today a missing value only shows up when the first customer pays. How can you catch it when the class is defined instead?",
            ["In the base class's `__init_subclass__`, check `hasattr(cls, \"fee_percent\")` and raise `TypeError` if it's missing, so the import fails right away",
             "Check it in `__init__` of every provider",
             "Add `fee_percent = None` to the base class",
             "Write a comment in the base class reminding people"], 0,
            """
            `__init_subclass__` runs once per subclass, right when the `class` statement finishes, so a missing setting breaks at import or test time instead of in front of a customer. A default of `None` hides the mistake, and `__init__` checks only run when an object is made.
            """,
        ),
        fill(
            "Plugins register themselves with a class keyword. Fill the parameter so this prints `['card', 'upi']`.",
            """
            class Plugin:
                registry = {}
                def __init_subclass__(cls, ____, **kw):
                    super().__init_subclass__(**kw)
                    Plugin.registry[key] = cls

            class Upi(Plugin, key="upi"): pass
            class Card(Plugin, key="card"): pass
            print(sorted(Plugin.registry))
            """,
            ["key", "name", "*args"], 0,
            """
            Keywords written in the class header, like `key="upi"`, are passed to `__init_subclass__`. Naming the parameter `key` captures it. Any other name leaves `key` in `**kw`, which then goes to `object.__init_subclass__`, and that rejects unknown keywords.
            """,
            expect="['card', 'upi']",
        ),
    ],
    "adv-memory": [
        predict(
            """
            import weakref

            class Point:
                __slots__ = ("x",)

            try:
                weakref.ref(Point())
            except TypeError:
                print("no weakref")
            """,
            ["no weakref", "(nothing)", "Error: AttributeError", "None"], 0,
            """
            Normal objects keep a hidden slot for weak references. With `__slots__` that slot is gone unless you list `"__weakref__"` among the slots. So a slots class saves memory but can't go in a `WeakValueDictionary` by default.
            """,
        ),
        scenario(
            "A database wrapper closes its connection in `__del__`. Sometimes connections stay open for minutes, and at shutdown Python prints 'Exception ignored in __del__'. What's the better pattern?",
            ["Close it explicitly with a context manager (`with` and `__exit__`), or register cleanup with `weakref.finalize`. `__del__` timing isn't guaranteed",
             "Call `gc.collect()` after every query",
             "Make `__del__` call `sys.exit()`",
             "Increase the GC threshold"], 0,
            """
            `__del__` runs only when the object is finally freed: late if it's in a reference cycle, and sometimes during shutdown when modules are half gone. A `with` block closes at a known moment. `weakref.finalize` is a safer backup when you can't use `with`.
            """,
        ),
        scenario(
            "A Flask app stores every request in a module-level dict `seen[request_id] = request` to spot duplicate submissions. Memory climbs all day until the server is restarted. What's going on?",
            ["The dict keeps a reference to every request forever, so nothing is ever freed. Bound the cache (size limit or time-to-live) and store only the IDs",
             "Python's garbage collector is broken for dicts",
             "Flask leaks memory; switch frameworks",
             "Call `del request` at the end of each handler"], 0,
            """
            Objects are freed when nothing refers to them anymore, and a global dict is a reference that never goes away. That's the most common real-world 'leak' in Python. `del request` only removes a local name; the dict still holds the object.
            """,
        ),
        order(
            "Arrange the lines so a cleanup message prints the moment the last reference to a connection goes away. It should print `connection closed` then `after`.",
            ["import weakref",
             "class Conn: pass",
             "c = Conn()",
             'weakref.finalize(c, print, "connection closed")',
             "del c",
             'print("after")'],
            """
            `weakref.finalize` registers a callback without keeping the object alive. `del c` removes the only reference, so CPython frees the object at once and runs the callback before the next line. Unlike `__del__`, a finalizer also runs at exit if the object is still alive.
            """,
            expect="connection closed\nafter",
        ),
    ],
    "adv-pattern-matching": [
        predict(
            """
            def fare(age):
                match age:
                    case 0 | 1 | 2 as a:
                        return f"free ({a})"
                    case n if n >= 60:
                        return "senior"
                    case _:
                        return "full"

            print(fare(2), fare(65), fare(30))
            """,
            ["free (2) senior full", "free (2) full full", "free (0) senior full", "full senior full"], 0,
            """
            `0 | 1 | 2` matches any of those values, and `as a` captures whichever matched. `case n if n >= 60` captures first, then checks the guard; if the guard is false, matching moves on. `_` catches the rest.
            """,
        ),
        predict(
            """
            def label(code):
                match code:
                    case 200:
                        return "ok"
                    case 404:
                        return "missing"

            print(label(500))
            """,
            ["None", "Error: MatchError", "Error: ValueError", "missing"], 0,
            """
            Unlike some languages, Python's `match` doesn't complain when no case fits. It just does nothing, so the function falls off the end and returns `None`. Add `case _:` if every value must be handled.
            """,
        ),
        scenario(
            "Your UPI webhook handler uses `case {\"event\": \"payment\", \"status\": \"SUCCESS\", \"amount\": int(amt)}:`. The gateway announces it will add `\"device\"` and `\"geo\"` fields to every event. A teammate wants to rewrite the matcher first. What happens if you don't?",
            ["Nothing breaks: mapping patterns check only the keys they list and ignore extra keys",
             "Every event stops matching, because the dict has keys the pattern doesn't list",
             "Python raises `KeyError` for the unknown keys",
             "It matches only if you add `**rest` to the pattern"], 0,
            """
            Mapping patterns are open by design: the listed keys must be there and match, and extras are fine. `**rest` is only for capturing the extra keys if you want them. Sequence patterns are the strict ones: their length must match.
            """,
        ),
        scenario(
            "A bot maps 30 one-word commands (`/start`, `/help`, `/menu`...) each straight to a handler function. A teammate rewrote it as a 30-case `match`. Which design is simpler here, and when would `match` win?",
            ["A dict from command to function is simpler for a flat lookup. `match` wins when the input has structure to take apart, like `[\"/order\", item, qty]` with guards",
             "`match` is always faster than a dict, so keep it",
             "Use 30 `if/elif` branches, which are clearer than both",
             "`match` can't match strings, so the dict is required"], 0,
            """
            A dict lookup is one line, easy to extend and fast. `match` earns its place when you need to destructure lists, dicts or objects, bind parts to names and add guards in one go. It handles strings fine; it's just overkill for a flat table.
            """,
        ),
        fill(
            "Fill the class attribute so positional class patterns like `Train(n, \"express\")` work. It should print `12951 is fast`.",
            """
            class Train:
                ____ = ("number", "kind")
                def __init__(self, number, kind):
                    self.number, self.kind = number, kind

            def label(t):
                match t:
                    case Train(n, "express"):
                        return f"{n} is fast"
                    case Train(n, _):
                        return f"{n} stops everywhere"

            print(label(Train(12951, "express")))
            """,
            ["__match_args__", "__slots__", "__fields__"], 0,
            """
            `__match_args__` tells `match` which attributes the positional sub-patterns stand for, in order. Without it, `Train(n, ...)` raises `TypeError` because Python doesn't know what the first position means. Dataclasses write `__match_args__` for you.
            """,
            expect="12951 is fast",
        ),
    ],
    "adv-operators": [
        predict(
            """
            t = ([1], 2)
            try:
                t[0] += [3]
            except TypeError:
                print("error")
            print(t)
            """,
            ["error\n([1, 3], 2)", "error\n([1], 2)", "([1, 3], 2)", "Error: TypeError"], 0,
            """
            `t[0] += [3]` does two steps: extend the list in place (which works), then store it back into `t[0]` (which fails, since tuples can't be assigned to). So you get the error AND the changed list. A famous interview puzzle.
            """,
        ),
        predict(
            """
            data = [3, 8, 12]
            big = [y for x in data if (y := x * 2) > 10]
            print(big, y)
            """,
            ["[16, 24] 24", "[16, 24]\nError: NameError", "[6, 16, 24] 24", "[16, 24] 16"], 0,
            """
            A walrus inside a comprehension binds the name in the surrounding scope, not the comprehension's private one, so `y` exists afterwards with the last value computed, 24. The loop variable `x` stays private.
            """,
        ),
        scenario(
            "An order form does `qty = form_qty or 1` so a blank field defaults to 1. A shop owner sets the stock adjustment to 0 and it saves as 1. What's the bug?",
            ["`or` treats 0 as false, so a real 0 gets replaced. Use `qty = 1 if form_qty is None else form_qty`",
             "`or` always returns a bool, so `qty` becomes True, which is 1",
             "The form sends `\"0\"` as text, which `or` turns into 1",
             "Use `and` instead of `or`"], 0,
            """
            `a or b` returns `a` if it's truthy, else `b`, and 0, `\"\"` and `[]` are all falsy. That's fine for 'missing' but wrong when 0 is a valid answer. Test for the missing case directly with `is None`. Note that `or` returns an operand, not a bool, and the text `\"0\"` would actually be truthy.
            """,
        ),
        scenario(
            "An AI wrote `while chunk := f.read(4096) != b\"\":` to upload a file in pieces. The uploaded file ends up holding just the word `True` over and over. What happened?",
            ["The walrus has the lowest precedence, so `chunk` gets the result of the comparison, a bool. Write `while (chunk := f.read(4096)) != b\"\":` or just `while chunk := f.read(4096):`",
             "`f.read` returns a bool in binary mode",
             "The walrus can't be used in `while` loops",
             "`!=` compares bytes as text"], 0,
            """
            Without brackets Python reads it as `chunk := (f.read(4096) != b\"\")`. Brackets around the walrus fix it, and since empty bytes are falsy, the simplest version drops the comparison completely.
            """,
        ),
        fill(
            "Fill the blank so `b`, another name for the same list, also sees the new item. It should print `[1, 2, 3]`.",
            """
            a = [1, 2]
            b = a
            a ____ [3]
            print(b)
            """,
            ["+=", "= a +", "= [*a] +"], 0,
            """
            For lists, `+=` extends the same list in place, so every name pointing at it sees the change. `a = a + [3]` builds a new list and points only `a` at it, leaving `b` with the old one. For tuples and strings `+=` always makes a new object.
            """,
            expect="[1, 2, 3]",
        ),
    ],
    "adv-floats": [
        predict(
            """
            import math
            z = -0.0
            print(z == 0.0, z, math.copysign(1, z))
            """,
            ["True -0.0 -1.0", "False -0.0 -1.0", "True 0.0 1.0", "True -0.0 1.0"], 0,
            """
            Floats have a sign bit even for zero. `-0.0 == 0.0` is True, but it still prints as `-0.0`, and `copysign` reveals the sign. It shows up in results like rounding a tiny negative number, so format money before showing it.
            """,
        ),
        predict(
            """
            big = 10 ** 400
            print(10.0 ** 308 * 10)
            print(float(big))
            """,
            ["inf\nError: OverflowError", "inf\ninf", "Error: OverflowError", "1e+309\ninf"], 0,
            """
            Float multiplication past the largest float quietly becomes `inf`. But turning a huge Python int into a float can't give a sensible value, so it raises `OverflowError`. Python ints have no size limit; floats top out near 1.8e308.
            """,
        ),
        scenario(
            "A wallet app stores balances as float rupees. The nightly reconciliation against the bank is off by a few paise every day, though every single transaction looks right. What's the fix?",
            ["Store money as whole paise in integers (or as `Decimal`), so adding thousands of transactions stays exact",
             "Round the total to 2 places at the end",
             "Use `math.fsum` for the daily total",
             "Switch to `float64` in NumPy"], 0,
            """
            Most amounts like 0.10 can't be stored exactly in binary floats, and tiny errors pile up over thousands of additions. Integer paise are exact. Rounding at the end or better summing reduces the drift but doesn't remove the root cause, and NumPy's float64 is the same kind of float.
            """,
        ),
        scenario(
            "A data job reads orders from CSV with pandas. The `order_id` column has a few blanks, and IDs like `9007199254740993` come out as `9007199254740992`, so some orders can't be matched. Why?",
            ["Blanks made pandas load the column as float64, and floats can't hold every integer above 2**53. Read IDs as strings or a nullable integer type like `Int64`",
             "CSV files can't store numbers that large",
             "pandas rounds big numbers to save memory",
             "The ID needs `Decimal` to be printed correctly"], 0,
            """
            A float has 53 bits for digits, so above 2**53 (about 9 quadrillion) not every integer fits, and odd ones get rounded. IDs are labels, not quantities, so text is the safest type. `Int64` (capital I) supports blanks without turning to float.
            """,
        ),
        fill(
            "Fill the blank so three thirds add up to exactly 1 and this prints `True`.",
            """
            from fractions import Fraction
            total = sum([____(1, 3)] * 3)
            print(total == 1)
            """,
            ["Fraction", "round", "divmod"], 0,
            """
            `Fraction(1, 3)` stores exactly one third as a ratio of integers, so three of them make exactly 1. Floats can't store 1/3 exactly. `round(1, 3)` is just 1, so the sum is 3, and `divmod` gives tuples that `sum` can't add to 0.
            """,
            expect="True",
        ),
    ],
    "adv-bytecode": [
        predict(
            """
            ns = {}
            print(exec("x = 6 * 7", ns), ns["x"])
            try:
                eval("y = 1")
            except SyntaxError:
                print("eval takes expressions only")
            """,
            ["None 42\neval takes expressions only", "42 42\neval takes expressions only", "None 42", "Error: KeyError"], 0,
            """
            `exec` runs statements and always returns `None`; results land in the namespace dict you pass. `eval` only accepts a single expression and returns its value, so an assignment is a `SyntaxError`. Never use either on text from users.
            """,
        ),
        predict(
            """
            import inspect

            def book(train, seat, *, quota="GN"):
                pass

            b = inspect.signature(book).bind("12951", 42)
            b.apply_defaults()
            print(b.arguments)
            """,
            ["{'train': '12951', 'seat': 42, 'quota': 'GN'}", "{'train': '12951', 'seat': 42}", "('12951', 42, 'GN')", "Error: TypeError"], 0,
            """
            `bind` matches arguments to parameters exactly as a real call would, without calling the function, and raises `TypeError` if they don't fit. `apply_defaults` fills in the rest. Frameworks use this to check and route arguments.
            """,
        ),
        scenario(
            "Four threads each run `views += 1` 100,000 times on a shared counter. The final count is sometimes below 400,000. A teammate says 'one line can't be interrupted, the GIL protects it'. What does `dis` show?",
            ["`views += 1` is several bytecode steps (load, add, store), and a thread switch can happen between them, so two threads can store the same value. Use a `Lock`",
             "One line is one bytecode, so the bug must be elsewhere",
             "The GIL is released only during `print`",
             "`+=` on ints is atomic but slow"], 0,
            """
            The GIL makes single bytecodes safe, not whole lines. Between loading the old value and storing the new one, another thread can do the same, and one increment is lost. Guard the read-modify-write with a lock.
            """,
        ),
        scenario(
            "You must stop `print(` calls from reaching production code. A teammate's check greps for the text `print(`, but it also flags comments, strings like `\"print(receipt)\"`, and a method `printer.print(...)`. What's more reliable?",
            ["Parse each file with `ast` and walk it for `ast.Call` nodes whose `func` is an `ast.Name` with id `print`",
             "Use a regex with word boundaries `\\bprint\\(`",
             "Run the code and capture stdout",
             "Compile each file and search `co_names` for `print`"], 0,
            """
            The AST knows what's code and what's a comment or string, and it tells a plain `print` name apart from an attribute like `printer.print`. Regex can't understand Python's grammar. Running code is unsafe and misses unused branches.
            """,
        ),
        fill(
            "A refactoring tool renames a variable in code. Fill the blank so it prints the changed source: `total = amount * 2`.",
            """
            import ast

            class Rename(ast.NodeTransformer):
                def visit_Name(self, node):
                    if node.id == "amt":
                        node.id = "amount"
                    return node

            tree = Rename().visit(ast.parse("total = amt * 2"))
            print(ast.____(tree))
            """,
            ["unparse", "dump", "literal_eval"], 0,
            """
            `ast.unparse` (3.9+) turns a tree back into source code. `ast.dump` prints the tree's structure, which is useful for debugging but isn't code. `literal_eval` only evaluates simple literals from a string.
            """,
            expect="total = amount * 2",
        ),
    ],
    "adv-performance": [
        scenario(
            "A CSV export builds its output with `out += line` for 200,000 lines and takes 40 seconds on the production server. What's the usual fix?",
            ["Collect the lines in a list and `\"\".join(lines)` once, or write each line straight to the file",
             "Use `out = out + line` instead",
             "Use f-strings for each line",
             "Increase the server's memory"], 0,
            """
            Strings can't change, so each `+=` may copy everything built so far, which gets slower as the text grows. `join` works out the total size and copies once. CPython sometimes optimises `+=` in place, but you can't rely on it.
            """,
        ),
        scenario(
            "A tracking service keeps 5 million GPS points as objects of a small class with `lat`, `lng` and `ts`. It uses 1.2 GB of RAM. What's a quick way to cut memory a lot without changing the rest of the code?",
            ["Add `__slots__ = (\"lat\", \"lng\", \"ts\")`, which removes each object's `__dict__`",
             "Convert the class to inherit from `dict`",
             "Call `gc.collect()` after loading",
             "Use `sys.getsizeof` to shrink the objects"], 0,
            """
            Every normal object carries its own dict, which is a big overhead for tiny objects. `__slots__` stores attributes in fixed slots instead, often cutting memory roughly in half. For millions of numbers, a NumPy array is even smaller.
            """,
        ),
        scenario(
            "Adding 18% GST to 10 million prices with a Python `for` loop takes 6 seconds. With NumPy, `prices * 1.18` takes 30 milliseconds. A teammate now wants NumPy for a 12-item shopping cart too. What's the sensible view?",
            ["NumPy shines on big arrays of numbers because the loop runs in C. For 12 items a plain list is simpler, and converting to an array costs more than it saves",
             "NumPy is always faster, so use it everywhere",
             "NumPy is only faster for integers",
             "Python loops are as fast as NumPy since 3.11"], 0,
            """
            Vectorised NumPy runs one C loop over the whole array, avoiding Python's per-item work. But creating arrays has a fixed cost, and tiny data gains nothing. Newer CPython is faster, but nowhere near C loops on millions of numbers.
            """,
        ),
        predict(
            """
            d = {"apple": 3}
            print("apple" in d, 3 in d, 3 in d.values())
            """,
            ["True False True", "True True True", "True False False", "False False True"], 0,
            """
            `in` on a dict checks keys, using the hash table, which is fast. Searching values with `in d.values()` walks every value one by one, O(n). If you search by value often, build a reverse dict.
            """,
        ),
        fill(
            "Remove duplicate payment methods in O(n) while keeping the first-seen order. Fill the blank so this prints `['upi', 'card', 'cash']`.",
            """
            items = ["upi", "card", "upi", "cash", "card"]
            print(list(____(items)))
            """,
            ["dict.fromkeys", "sorted", "reversed"], 0,
            """
            Dict keys are unique and keep insertion order, so `dict.fromkeys` drops repeats in one fast pass. A `set` would also dedupe but forget the order. `sorted` and `reversed` keep every duplicate.
            """,
            expect="['upi', 'card', 'cash']",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

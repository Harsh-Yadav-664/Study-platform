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

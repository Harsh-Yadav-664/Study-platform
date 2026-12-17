from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "oop-classes": {
        "hook": hook(
            picture="A class is the printed template of a college admission form. Each object is one filled-in copy with its own answers. The instructions printed on the back (the methods) are the same for every copy, and `self` simply means 'the copy you are writing on right now'.",
            remember="A class is the template, each object a filled copy, and self means 'this copy'.",
        ),
        "checks": [
            scenario(
                "A shop's checkout builds `actions = [order.confirm for order in pending]` and later runs `for act in actions: act()`. A reviewer warns this will confirm the *last* order three times, like the lambda-in-a-loop bug. Are they right?",
                ["Yes: the loop variable `order` is looked up again when each `act()` runs",
                 "Yes, unless `confirm` is turned into a static method",
                 "No: each `order.confirm` is a bound method that already holds its own order",
                 "No, but only because the comprehension copies each order object"], 2,
                "Reading `order.confirm` builds a bound method right then, with `__self__` set to that order. The lambda bug happens when a function body reads the loop variable later; a bound method never reads it. Nothing is copied either.",
            ),
            fill(
                "A library fine wallet. Fill the blank so the method is called through the class and this prints `150`.",
                """
                class Wallet:
                    def __init__(self, owner):
                        self.owner = owner
                        self.balance = 0
                    def add(self, amount):
                        self.balance += amount
                        return self.balance
                w = Wallet("Kabir")
                w.add(100)
                print(____(w, 50))
                """,
                ["w.add", "Wallet.add", "Wallet(w).add", "add"], 1,
                "`Wallet.add(w, 50)` is the spelled-out form of `w.add(50)`. `w.add(w, 50)` passes the instance twice (TypeError), and a bare `add` isn't a name outside the class.",
                expect="150",
            ),
            review(
                "An AI wrote this so reports can be built in one chained line. What happens on `Report([1, 2]).titled(\"Q3\")`?",
                """
                class Report:
                    def __init__(self, rows):
                        self.rows = rows
                        self.title = ""
                        return self

                    def titled(self, title):
                        self.title = title
                        return self
                """,
                ["Line 9: a regular method isn't allowed to return `self`",
                 "It works; `return self` in `__init__` is what makes chaining possible",
                 "Line 3: `rows` must be copied first or creation fails",
                 "Line 5: `__init__` must return `None`, so creating the object raises TypeError"], 3,
                "`__init__` only initialises an object that already exists, and returning anything but `None` raises `TypeError: __init__() should return None`. Chaining needs only `titled` to return `self`, which is fine.",
            ),
        ],
    },
    "oop-attributes": {
        "hook": hook(
            picture="A class attribute is the notice board in a classroom; an instance attribute is each student's own notebook. To find something you check your notebook first, then the board. Writing in your notebook never changes the board. But pinning a new sheet onto the board (mutating a shared list) changes it for the whole class.",
            remember="Reads fall back to the class. Writes through self go to the instance. Mutating a shared object changes it for everyone.",
        ),
        "checks": [
            scenario(
                "In a test suite, one test sets `PaymentClient.timeout = 0.01` to make a failure case fast. Later tests in the same run start timing out against a healthy mock server, yet each passes when run alone. What's going on?",
                ["Each test re-imports the module, so the timeout resets to a random value",
                 "The class attribute change lasts for the whole process, so every later client reads 0.01; use pytest's `monkeypatch.setattr` (undone after the test) or set it on one instance",
                 "The mock server slows down after the first test; add retries",
                 "Class attributes are copied into instances at import time, so only old clients see 0.01"], 1,
                "Modules are imported once per process, and `PaymentClient.timeout` is one shared value that every client without its own override reads. Nothing copies class attributes into instances; lookup falls back to the class each time.",
            ),
            order(
                "A subscription plan class. Arrange the lines so a festival discount applies only to `p`, then a price rise based on it reaches every other plan. It should print `149 249 {}`.",
                ["class Plan:",
                 "    price = 199",
                 "p, q = Plan(), Plan()",
                 "p.price = 149",
                 "Plan.price = p.price + 100",
                 "print(p.price, q.price, vars(q))"],
                "`p.price = 149` creates an instance attribute that shadows the class. The rise is computed from it (249) and set on the class, which `q` reads through. Swap those two lines and the class gets 299.",
                expect="149 249 {}",
            ),
            predict(
                """
                class Base:
                    tags = []
                    limit = 5
                class Child(Base):
                    pass
                Child.limit += 1
                Child.tags += ["x"]
                print(Base.limit, Base.tags, "tags" in vars(Child))
                """,
                ["6 ['x'] True", "5 [] True", "5 ['x'] True", "5 ['x'] False"], 2,
                "`Child.limit += 1` reads 5 from `Base` and writes 6 onto `Child` only. `Child.tags += [\"x\"]` mutates the one list in place (so `Base` sees it) and also binds `tags` on `Child`.",
            ),
        ],
    },
    "oop-methods": {
        "hook": hook(
            picture="Think of a restaurant chain. A waiter serves one specific table (instance method: needs the object). A branch manager opens new tables for whichever branch they're standing in (class method: gets the class it was called on). The bill calculator at the counter works the same for anyone (static method: needs nothing).",
            remember="self for one object, cls to build objects of whichever class was called, static for a plain helper.",
        ),
        "checks": [
            scenario(
                "`Invoice` has `@staticmethod def tax_rate(): return 0.18` and `def total(self): return self.amount * (1 + Invoice.tax_rate())`. For exports you add `ExportInvoice(Invoice)` that overrides `tax_rate` to return `0`. Export invoices still include 18% tax. Why?",
                ["Static methods can't be overridden in subclasses",
                 "The override must also be a `@classmethod` to take effect",
                 "`ExportInvoice` needs its own copy of `total` before overrides apply",
                 "`total` calls `Invoice.tax_rate()` by name; calling `self.tax_rate()` would use the subclass version"], 3,
                "Static methods override like any attribute, but only if the lookup goes through the object or its type. Naming `Invoice` hard-codes the base class version.",
            ),
            fill(
                "A health app converts a temperature in Fahrenheit. Fill the decorator so `Body.from_f` builds a `Body` and this prints `Body 37`.",
                """
                class Temp:
                    def __init__(self, c):
                        self.c = c
                    ____
                    def from_f(cls, f):
                        return cls(round((f - 32) * 5 / 9))
                class Body(Temp):
                    pass
                t = Body.from_f(98.6)
                print(type(t).__name__, t.c)
                """,
                ["@staticmethod", "@property", "@classmethod"], 2,
                "`@classmethod` passes `Body` as `cls`, so `cls(...)` builds a `Body`. As a static method, `98.6` would land in `cls` and `f` would be missing (TypeError).",
                expect="Body 37",
            ),
            predict(
                """
                class Order:
                    made = 0
                    @classmethod
                    def create(cls):
                        cls.made += 1
                        return cls()
                class Return(Order):
                    pass
                Order.create()
                Return.create()
                Return.create()
                print(Order.made, Return.made)
                """,
                ["3 3", "1 3", "1 2", "3 2"], 1,
                "On `Return`, `cls.made += 1` reads 1 from `Order` and writes 2 onto `Return`; the next call makes it 3. `Order.made` stays 1. Each subclass that writes through `cls` gets its own counter.",
            ),
        ],
    },
    "oop-properties": {
        "hook": hook(
            picture="A property is a bank's enquiry counter. From outside you just ask 'balance?' and get an answer, as if reading a notice board. Behind the glass, a clerk checks the rules before handing out or taking in money. The vault (`_balance`) is in the back room behind a 'Staff only' sign, and the sign is a request, not a lock.",
            remember="A property looks like an attribute but runs code. Underscores are signs, not locks.",
        ),
        "checks": [
            scenario(
                "`ApiClient.__init__` stores `self.__token = token`. A teammate's `RetryClient(ApiClient)` refreshes on a 401 using `self.__token` and crashes with `AttributeError: 'RetryClient' object has no attribute '_RetryClient__token'`. What's the cleanest fix?",
                ["Call `super().__init__()` in `RetryClient`; the token was never set",
                 "Read it as `self.__dict__[\"__token\"]`",
                 "Rename it to `self._token`: double underscores are mangled with the class whose code writes them, so the subclass looks up a different name",
                 "Make `__token` a class attribute so subclasses inherit it"], 2,
                "`__token` written inside `ApiClient` is stored as `_ApiClient__token`; written inside `RetryClient` it means `_RetryClient__token`. A single underscore says 'internal' without mangling, which is what an attribute shared with subclasses needs.",
            ),
            fill(
                "A phone battery level must stay between 0 and 100. Fill the blank so this prints `70`.",
                """
                class Battery:
                    def __init__(self, level):
                        self.level = level
                    @property
                    def level(self):
                        return self._level
                    @level.setter
                    def level(self, value):
                        ____ = max(0, min(100, value))
                b = Battery(140)
                b.level -= 30
                print(b.level)
                """,
                ["self.level", "self._level", "self.__level", "level"], 1,
                "The setter must store under a different name. `self.level` calls the setter again (RecursionError); `self.__level` is mangled to `_Battery__level`, which the getter never reads. The 140 is clamped to 100, then 100 - 30 is 70.",
                expect="70",
            ),
            review(
                "An AI used `cached_property` to speed up a cart total that's shown after every click. Users report the total stops updating. Why?",
                """
                from functools import cached_property

                class Cart:
                    def __init__(self):
                        self.items = []

                    def add(self, price):
                        self.items.append(price)

                    @cached_property
                    def total(self):
                        return sum(self.items)
                """,
                ["Line 5: `items` must be a class attribute for caching to work",
                 "`cached_property` recomputes on every access, so it's slow, not stale",
                 "Line 12: `sum` gives a wrong total for floats",
                 "Line 10: the first result is stored on the instance, so later `add` calls are ignored; use `@property` or delete the cached value in `add`"], 3,
                "`cached_property` runs once and saves the value in the instance `__dict__`. It suits values that never change. Here `add` should `self.__dict__.pop(\"total\", None)`, or `total` should be a plain property.",
            ),
        ],
    },
    "oop-inheritance": {
        "hook": hook(
            picture="A new franchise branch of a restaurant chain gets the full menu and recipes from head office automatically. It can swap a dish for a local version (override) or serve the original with an extra topping (`super()`). But if the branch writes its own opening checklist and skips head office's, the kitchen is never set up (a missing `super().__init__()`).",
            remember="A child gets everything from the parent. Override to replace, super() to extend, and let the parent's __init__ run.",
        ),
        "checks": [
            scenario(
                "Your base view has `def get_context(self): return {\"user\": self.user, \"theme\": \"dark\"}`. In `CartView(BaseView)` you write `def get_context(self): return {\"cart\": self.cart}`. The cart page now crashes in the template on `user`. What's the fix?",
                ["Python merges the dicts from parent and child methods, so the bug must be in the template",
                 "Extend instead of replace: `ctx = super().get_context()`, add `ctx[\"cart\"] = self.cart`, return `ctx`",
                 "Rename the child method to `get_context2` so both run",
                 "Add `super().__init__()` to `CartView`"], 1,
                "Overriding replaces the parent's method completely; nothing is merged. Calling `super().get_context()` keeps `user` and `theme` and adds the cart. `__init__` is unrelated here.",
            ),
            order(
                "A team app. Arrange the lines so the captain's badge is built from the name the parent class cleaned up. It should print `IND-C-Smriti`.",
                ["class Member:",
                 "    def __init__(self, name):",
                 "        self.name = name.title()",
                 "class Captain(Member):",
                 "    def __init__(self, name, team):",
                 "        super().__init__(name)",
                 "        self.badge = f\"{team}-C-{self.name}\"",
                 "print(Captain(\"smriti\", \"IND\").badge)"],
                "`Captain` can only subclass `Member` after it exists, and `super().__init__(name)` must run before the badge line reads `self.name`. In the other order you'd get `AttributeError`.",
                expect="IND-C-Smriti",
            ),
            predict(
                """
                class Report:
                    def render(self):
                        return self.header() + "|body"
                    def header(self):
                        return "REPORT"
                class SalesReport(Report):
                    def header(self):
                        return "SALES"
                print(SalesReport().render(), Report.render(SalesReport()))
                """,
                ["SALES|body REPORT|body", "REPORT|body REPORT|body", "SALES|body SALES|body", "Error: TypeError"], 2,
                "`render` lives only in `Report`, but `self.header()` is looked up on the actual object, a `SalesReport`. Calling through `Report.render` changes nothing: `self` is still a `SalesReport`.",
            ),
        ],
    },
    "oop-mro": {
        "hook": hook(
            picture="A relay race. Before the start, the team (the object's class) fixes one running order: D, B, C, A. A runner who calls `super()` hands the baton to whoever is next on that sheet, not to their own coach. B doesn't choose C; the team sheet does. Every runner runs exactly once, and the shared coach A runs last.",
            remember="super() means next in the object's MRO, not my parent. When unsure, print Class.__mro__.",
        ),
        "checks": [
            scenario(
                "A web app has `class ReportView(CacheMixin, LoginRequiredMixin, View)`. `CacheMixin.dispatch` returns the cached page if there is one, else calls `super().dispatch()`. Logged-out users are seeing cached reports. What's wrong?",
                ["Mixins can't be combined with `View`; merge them into one class",
                 "`LoginRequiredMixin` must be listed last so it wraps everything",
                 "The cache needs a shorter expiry time",
                 "`CacheMixin` comes first in the MRO and returns early without calling `super()`, so the login check never runs; list `LoginRequiredMixin` first"], 3,
                "The MRO is ReportView, CacheMixin, LoginRequiredMixin, View. A cache hit returns before `super().dispatch()`, so the login mixin is skipped. Leftmost runs first, so the check that must always happen goes leftmost.",
            ),
            fill(
                "An order model records which layers ran when saving. Fill the bases so it prints `['cache', 'audit', 'base']`.",
                """
                class Base:
                    def tags(self):
                        return ["base"]
                class Audit(Base):
                    def tags(self):
                        return ["audit"] + super().tags()
                class Cache(Base):
                    def tags(self):
                        return ["cache"] + super().tags()
                class Order(____):
                    pass
                print(Order().tags())
                """,
                ["Audit, Cache", "Cache, Audit", "Cache", "Base, Cache, Audit"], 1,
                "With `Cache, Audit` the MRO is Order, Cache, Audit, Base, and each `super()` moves one step. `Audit, Cache` reverses the first two, `Cache` alone skips audit, and putting `Base` first is an inconsistent MRO (TypeError).",
                expect="['cache', 'audit', 'base']",
            ),
            review(
                "An AI wrote these cooperative classes, and `Doc(created=\"2026-01-01\", owner=\"ria\")` works today. What's the hidden problem?",
                """
                class Base:
                    def __init__(self, **kwargs):
                        super().__init__(**kwargs)

                class Timestamped(Base):
                    def __init__(self, created, **kwargs):
                        self.created = created
                        super().__init__(**kwargs)

                class Owned(Base):
                    def __init__(self, owner):
                        self.owner = owner
                        super().__init__()

                class Doc(Timestamped, Owned):
                    pass
                """,
                ["Line 15: `Timestamped, Owned` is an inconsistent MRO",
                 "Lines 11-13: `Owned` takes no `**kwargs` and forwards nothing, so it only works while it's last before `Base`; `Doc(Owned, Timestamped)` raises TypeError",
                 "`Base.__init__` runs twice because two classes inherit it",
                 "Nothing is wrong"], 1,
                "Cooperative classes must accept and pass on `**kwargs`. Here `Owned` happens to sit last, so it receives only `owner`. Reorder the bases and `Owned` receives `created` too and fails.",
            ),
        ],
    },
    "oop-dunder": {
        "hook": hook(
            picture="Dunder methods are sockets on a wall. Python's built-ins and operators are plugs with fixed shapes: `len()` only fits a `__len__` socket, `+` fits `__add__`, `print` fits `__str__`. Fit the right socket into your class and every plug in the house works with it, no adapter needed.",
            remember="Syntax calls dunders for you: len(x) runs type(x).__len__(x). Write __repr__ first.",
        ),
        "checks": [
            scenario(
                "Your `Inbox` class defines `__len__` to return the number of *unread* messages. The view does `if inbox: show_list() else: show_empty()`. Users with 40 read messages and 0 unread see 'You have no mail'. Why?",
                ["`if inbox` falls back to `__len__` when there's no `__bool__`, so 0 unread makes it falsy; define `__bool__` or test a clear condition",
                 "Objects are always truthy, so the bug must be in `show_empty`",
                 "`__len__` must return the total count or Python raises",
                 "`if` calls `__iter__` and the iterator is already used up"], 0,
                "Truthiness checks `__bool__`, then `__len__() != 0`. Letting `len` mean 'unread' made an inbox full of read mail count as empty. Make `len` mean the obvious thing, and say what you test.",
            ),
            fill(
                "A race leaderboard sorts runners by time. Fill the method name so this prints `[Zoya, Raj, Om]`.",
                """
                class Runner:
                    def __init__(self, name, secs):
                        self.name, self.secs = name, secs
                    def ____(self, other):
                        return self.secs < other.secs
                    def __repr__(self):
                        return self.name
                print(sorted([Runner("Om", 62), Runner("Zoya", 58), Runner("Raj", 60)]))
                """,
                ["__le__", "__gt__", "__lt__", "__cmp__"], 2,
                "`sorted` only uses `<`, which is `__lt__`. With `__gt__`, Python reflects `a < b` into `b > a`, which runs `b.secs < a.secs` and sorts backwards. `__le__` is never tried, and `__cmp__` is Python 2 only, so both raise TypeError.",
                expect="[Zoya, Raj, Om]",
            ),
            predict(
                """
                class Score:
                    def __init__(self, n):
                        self.n = n
                    def __add__(self, other):
                        return Score(self.n + other)
                a = Score(10)
                b = a
                a += 5
                print(a.n, b.n, a is b)
                """,
                ["15 15 True", "15 10 True", "Error: TypeError", "15 10 False"], 3,
                "With no `__iadd__`, `a += 5` falls back to `a = a + 5`, which builds a new `Score` and rebinds `a`. `b` still points to the old object.",
            ),
        ],
    },
    "oop-dataclasses-enum": {
        "hook": hook(
            picture="A dataclass is a pre-printed form with labelled boxes. You list the boxes (fields) and Python prints the rest: how to fill it in (`__init__`), how a copy is labelled (`__repr__`) and how two forms are compared (`__eq__`). An Enum is a dropdown with a fixed list of options: you can only pick what's listed, and each option exists exactly once.",
            remember="dataclass: list fields, get __init__, __repr__ and __eq__; default_factory for mutables. Enum: fixed named singletons.",
        ),
        "checks": [
            scenario(
                "Order statuses arrive from the mobile app as strings, go into Postgres and back out as JSON. Last month `\"shiped\"` and `\"Shipped\"` slipped in and broke reports. You want bad values rejected at the API boundary, and members that still serialise as plain strings. What do you use?",
                ["A frozen dataclass with one `str` field",
                 "A plain `Enum` with `auto()` values",
                 "A `StrEnum`: `OrderStatus(value)` raises `ValueError` for unknown strings, and members are real strings for JSON and the database",
                 "Module-level constants like `SHIPPED = \"shipped\"`"], 2,
                "`StrEnum` members are `str` instances, so `json.dumps` and database drivers accept them, and lookup by value rejects typos. A plain `Enum` member isn't JSON-serialisable, `auto()` gives ints, and constants don't stop a typo.",
            ),
            order(
                "A train booking record. Arrange the lines so this prints `Ticket(passenger='Anu', seats=['S4-21'], fare=450)`.",
                ["from dataclasses import dataclass, field",
                 "@dataclass",
                 "class Ticket:",
                 "    passenger: str",
                 "    seats: list = field(default_factory=list)",
                 "    fare: int = 0",
                 "t = Ticket(\"Anu\", fare=450)",
                 "t.seats.append(\"S4-21\")",
                 "print(t)"],
                "Fields appear in `__repr__` in the order they're declared, and a field without a default (`passenger`) can't follow ones with defaults. The seat must be added before printing.",
                expect="Ticket(passenger='Anu', seats=['S4-21'], fare=450)",
            ),
            review(
                "An AI made this route class frozen so it can be a cache key. What happens on the last line?",
                """
                from dataclasses import dataclass

                @dataclass(frozen=True)
                class Route:
                    origin: str
                    stops: list[str]

                fares = {}
                r = Route("DEL", ["AGR", "JHS"])
                fares[r] = 1200
                """,
                ["It works; `frozen=True` makes every field immutable, the list included",
                 "Line 10: the generated `__hash__` hashes the fields, and a list is unhashable, so it raises TypeError; store `stops` as a tuple",
                 "Line 6: `list[str]` annotations aren't allowed in frozen dataclasses",
                 "Line 10: frozen instances can't be dict keys"], 1,
                "`frozen=True` only blocks reassigning fields; `r.stops.append(...)` would still work. The hash is built from a tuple of the field values, so a list inside makes it fail. Tuples keep it hashable and truly fixed.",
            ),
        ],
    },
    "oop-abc-protocols": {
        "hook": hook(
            picture="An ABC is a job contract: to be hired as a `Notifier`, you sign that you can `send`. Turn up without that skill and HR refuses to hire you (TypeError when the object is created), long before your first task. A Protocol is a skills test with no contract: anyone who can do the task passes. Duck typing just hands you the task and sees.",
            remember="ABC: inherit and implement or you can't be created. Protocol: match the methods, no inheritance. Duck typing: just call it.",
        ),
        "checks": [
            scenario(
                "Your app loads exporter plugins at startup. A contributor's `PdfExporter` forgot to implement `export()`, and the app crashed only when a user clicked Export in production. How do you make this fail at startup instead?",
                ["Make `Exporter` an `ABC` with `@abstractmethod def export(...)`, so creating an incomplete plugin at startup raises TypeError",
                 "Add `export = None` to the base class so the attribute always exists",
                 "Wrap every `export()` call in `try/except AttributeError`",
                 "Use a `Protocol` without `@runtime_checkable`; Python checks it on import"], 0,
                "Abstract methods are enforced when an instance is created, so instantiating plugins at startup surfaces the gap immediately. A plain Protocol does nothing at runtime; it helps type checkers only.",
            ),
            order(
                "A notification system. Arrange the lines so the interface is defined, implemented and used, printing `SMS: OTP 4821`.",
                ["from abc import ABC, abstractmethod",
                 "class Notifier(ABC):",
                 "    @abstractmethod",
                 "    def send(self, msg): ...",
                 "class Sms(Notifier):",
                 "    def send(self, text):",
                 "        return f\"SMS: {text}\"",
                 "print(Sms().send(\"OTP 4821\"))"],
                "The import must come first, the decorator sits right above the abstract method, and `Sms` can only subclass `Notifier` once it exists. Because `Sms` implements `send`, it can be instantiated.",
                expect="SMS: OTP 4821",
            ),
            predict(
                """
                from abc import ABC, abstractmethod
                class Shape(ABC):
                    @abstractmethod
                    def area(self): ...
                class Blob:
                    pass
                Shape.register(Blob)
                print(isinstance(Blob(), Shape), hasattr(Blob(), "area"))
                """,
                ["True True", "False False", "Error: TypeError", "True False"], 3,
                "`register` makes `Blob` a virtual subclass without checking anything, so `isinstance` says True even though `Blob` has no `area`. Abstract methods are enforced only on real subclasses.",
            ),
        ],
    },
    "oop-slots": {
        "hook": hook(
            picture="A normal object is a backpack: you can stuff in any new item at any time, but the bag itself takes room. A slotted object is a pill organiser with labelled boxes for Mon to Sun and nothing else. It's smaller and quicker to find things in, and there's simply nowhere to put an eighth item.",
            remember="__slots__ trades flexibility for memory: fixed names, no __dict__, and every class in the chain must declare them.",
        ),
        "checks": [
            scenario(
                "To cut memory you added `__slots__` to `Customer`. Now `@cached_property def lifetime_value(self)` raises `TypeError: No '__dict__' attribute on 'Customer' instance`. What's the sensible fix?",
                ["Move `__slots__` below the method so the property is created first",
                 "Call `super().__init__()` so the dict gets created",
                 "Add a `_ltv` slot and cache the value yourself inside a plain `@property` (or drop slots for this class)",
                 "Replace `cached_property` with `staticmethod`"], 2,
                "`cached_property` stores its result in the instance `__dict__`, which slots remove. A dedicated slot gives you the cache without bringing the dict back. Order inside the class body doesn't matter.",
            ),
            fill(
                "An analytics event extends a slotted base. Fill the blank so events stay dict-free and this prints `click False`.",
                """
                class Base:
                    __slots__ = ("id",)
                class Event(Base):
                    __slots__ = ____
                    def __init__(self, id, kind):
                        self.id, self.kind = id, kind
                e = Event(1, "click")
                print(e.kind, hasattr(e, "__dict__"))
                """,
                ["()", "(\"kind\",)", "(\"kind\", \"__dict__\")", "None"], 1,
                "The subclass lists only its new name. `()` gives no room for `kind` (AttributeError), adding `\"__dict__\"` brings the dict back (prints True), and `None` isn't a valid slots value (TypeError).",
                expect="click False",
            ),
            predict(
                """
                class Located:
                    __slots__ = ("lat",)
                class Timed:
                    __slots__ = ("ts",)
                class Ping(Located, Timed):
                    pass
                print("ok")
                """,
                ["ok", "Error: AttributeError", "Error: TypeError", "Error: ValueError"], 2,
                "Two bases that each have non-empty slots need different memory layouts, so combining them fails with `TypeError: multiple bases have instance lay-out conflict`. Mixins meant for slotted classes use `__slots__ = ()`.",
            ),
        ],
    },
}

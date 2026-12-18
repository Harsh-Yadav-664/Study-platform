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


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.
from lib import concept  # noqa: E402

_MORE = {
    "oop-classes": [
        scenario(
            "A college app keeps students as dicts, and five different functions check the marks are between 0 and 100. A typo like `s[\"makrs\"]` slipped into production. When does a class beat the dict here?",
            ["Never, dicts are always faster to write",
             "Now: a `Student` class validates once in `__init__`, and a misspelled attribute fails loudly instead of quietly making a new key",
             "Only when there are more than 100 students",
             "Only if you also switch to a database"], 1,
            "A class bundles the data with the rules that guard it, so validation lives in one place. With a dict, a typo in a key is silently accepted, or gives a confusing KeyError far from the cause.",
        ),
        scenario(
            "A test does `assert Ticket(\"S4\", 21) == Ticket(\"S4\", 21)` and fails, though both tickets have the same coach and seat. Why?",
            ["The constructor ran twice with different seats",
             "Without `__eq__`, `==` compares identity, and these are two different objects. Define `__eq__` or make it a dataclass",
             "Strings can't be compared inside objects",
             "`assert` doesn't work with objects"], 1,
            "Every class inherits `__eq__` from `object`, which just checks `is`. Two separately created objects are never the same object. `@dataclass` writes a field-by-field `__eq__` for you.",
        ),
        scenario(
            "A bug report says a `Booking` object has an unexpected extra field. In the REPL, what's the quickest way to see all of its instance attributes and their values?",
            ["`print(b)`", "`vars(b)` (the same as `b.__dict__`)", "`type(b)`", "`help(Booking)`"], 1,
            "`vars(obj)` shows the dict of attributes stored on that one object. `print` shows the default repr like `<Booking object at 0x...>`, and `help` documents the class, not this object's state.",
        ),
        predict(
            """
            class Light:
                def __init__(self):
                    self.on = False
                def toggle(self):
                    self.on = not self.on
            l = Light()
            press = l.toggle
            press()
            press()
            press()
            print(l.on, press.__self__ is l)
            """,
            ["True True", "False True", "True False", "Error: TypeError"], 0,
            "`l.toggle` without brackets is a bound method: the function plus the object it belongs to. Each `press()` passes `l` as `self`, so three toggles leave it on.",
        ),
        order(
            "Arrange a small wallet class so this prints `500 750`.",
            ["class Account:",
             "    def __init__(self, owner):",
             "        self.owner, self.balance = owner, 0",
             "    def deposit(self, amount):",
             "        self.balance += amount",
             "        return self.balance",
             'acct = Account("Ravi")',
             "print(acct.deposit(500), acct.deposit(250))"],
            "`__init__` sets each new object's starting state, and methods change it through `self`. The object must exist before you call its methods.",
            expect="500 750",
        ),
    ],
    "oop-attributes": [
        scenario(
            "In a dataclass, you write `TAX: float = 0.18` to share one rate. It shows up as an `__init__` parameter, and someone creates an invoice with `TAX=0`. How do you mark it as class-level?",
            ["Write it in capitals, which dataclasses skip",
             "Annotate it as `TAX: ClassVar[float] = 0.18`",
             "Put it in `__post_init__`",
             "Use `TAX: float = field(default=0.18)`"], 1,
            "`typing.ClassVar` tells dataclasses and type checkers this belongs to the class, not each object, so it isn't a field. Capital letters are only a naming habit.",
        ),
        scenario(
            "A test does `client.timeout = 0.01` on one `ApiClient` object. Will other `ApiClient` objects in later tests get the short timeout too?",
            ["Yes, attributes are always shared across a class",
             "No, assigning through an instance creates an attribute on that object only, hiding the class value for it",
             "Yes, but only after the garbage collector runs",
             "No, assigning to an instance raises AttributeError"], 1,
            "Reading falls back from the object to the class, but assigning through the object always writes to the object. Only `ApiClient.timeout = ...` changes it for everyone.",
        ),
        predict(
            """
            class Plan:
                price = 199
            p = Plan()
            p.price = 149
            Plan.price = 249
            print(p.price, Plan().price)
            del p.price
            print(p.price)
            """,
            ["149 249\n249", "249 249\n249", "149 249\nError: AttributeError", "149 199\n199"], 0,
            "`p` has its own `price`, so it ignores the class change. New objects read the class value. After `del p.price`, the lookup falls back to the class again.",
        ),
        fill(
            "Count every order created, keeping the count on the class. Fill the blank so this prints `2 {}`.",
            """
            class Order:
                count = 0
                def __init__(self):
                    ____ += 1
            a, b = Order(), Order()
            print(Order.count, vars(a))
            """,
            ["Order.count", "self.count", "count"], 0,
            "Shared state must be written through the class. `self.count += 1` reads 0 from the class, then stores 1 on the object, so the class count never moves.",
            expect="2 {}",
        ),
        concept(
            "Which is a good use of a class attribute?",
            ["A constant every object shares, like `MAX_SEATS = 72`",
             "Each user's shopping cart list",
             "The current user's login token",
             "A list of the items in one order"], 0,
            "Class attributes are shared by every object. That's right for constants and defaults, and wrong for anything that differs per object, especially mutable things like lists.",
        ),
    ],
    "oop-methods": [
        scenario(
            "Your `Money` class must be created from strings like `\"₹450.50\"` and from paise ints, and `Rupees(Money)` must get the same options. What's the cleanest design?",
            ["Two `@staticmethod` factories that call `Money(...)`",
             "Two `@classmethod` constructors, `from_string(cls, s)` and `from_paise(cls, n)`, that return `cls(...)`",
             "One `__init__` that checks the type of its argument",
             "Two module-level functions returning `Money`"], 1,
            "Classmethods receive the class they're called on, so `Rupees.from_string(...)` builds a `Rupees`. That's how `dict.fromkeys` and `datetime.fromisoformat` work.",
        ),
        scenario(
            "`slugify(text)` is a `@staticmethod` on `BlogPost`. Now `Product` and `Category` also call `BlogPost.slugify(...)`. What would a reviewer suggest?",
            ["Make it a classmethod",
             "Move it to a module-level function, since it doesn't belong to `BlogPost` any more",
             "Copy it into each class",
             "Make `Product` inherit from `BlogPost`"], 1,
            "A staticmethod is just a function stored in a class for grouping. Once other classes depend on it, it no longer belongs to that class, so a plain function in a utils module is clearer.",
        ),
        predict(
            r"""
            print(int.from_bytes(b"\x01\x00", "big"), dict.fromkeys("ab", 0), type(dict.fromkeys([])).__name__)
            """,
            ["256 {'a': 0, 'b': 0} dict", "1 {'a': 0, 'b': 0} dict", "256 {'ab': 0} dict", "Error: TypeError"], 0,
            "Both are classmethod constructors from the standard library. Big-endian means the first byte is the high one, so `01 00` is 256. `fromkeys` uses each character of `\"ab\"` as a key.",
        ),
        predict(
            """
            class A:
                def f(self):
                    return "hi"
            a = A()
            print(A.f(a), type(a.f).__name__, type(A.f).__name__, a.f == a.f, a.f is a.f)
            """,
            ["hi method function True False", "hi function function True True", "hi method method True True", "Error: TypeError"], 0,
            "Functions are descriptors: reading `a.f` makes a new bound method each time, which is why `is` is False but `==` is True. Through the class you get the plain function.",
        ),
        fill(
            "A factory on the base class should build whichever class it's called on. Fill the blank so this prints `ThinCrust`.",
            """
            class Pizza:
                def __init__(self, toppings):
                    self.toppings = toppings
                @classmethod
                def margherita(cls):
                    return ____(["cheese", "tomato"])
            class ThinCrust(Pizza):
                pass
            print(type(ThinCrust.margherita()).__name__)
            """,
            ["cls", "Pizza", "self"], 0,
            "`cls` is the class the method was called on, here `ThinCrust`. Hard-coding `Pizza` always builds a plain Pizza, and there is no `self` in a classmethod.",
            expect="ThinCrust",
        ),
    ],
    "oop-properties": [
        scenario(
            "A teammate writes `get_name()` and `set_name()` for every field of a new class, 'like in Java'. What's the usual Python advice?",
            ["Keep them, getters and setters are required in Python",
             "Start with plain attributes. If you later need checks, switch to a `@property` and callers don't change",
             "Make every attribute start with `__` instead",
             "Use a dict instead of a class"], 1,
            "A property looks like a plain attribute to callers, so you can add validation later without touching any code that uses it. Writing getters up front just adds noise.",
        ),
        scenario(
            "A `Cart` stores `self.total`, updated in `add()`. A new `remove()` forgot to update it, and totals are now wrong. What's the cleanest fix?",
            ["Update `total` in every method, carefully",
             "Make `total` a read-only `@property` that sums the items each time it's read",
             "Recalculate the total in `__init__` only",
             "Store the total in a global variable"], 1,
            "A computed property can't get out of sync because it isn't stored. With no setter, `cart.total = 0` raises AttributeError, which blocks accidental overwrites too.",
        ),
        predict(
            """
            class Temp:
                @property
                def c(self):
                    return 25
            t = Temp()
            t.__dict__["c"] = 99
            print(t.c, type(Temp.c).__name__)
            try:
                t.c = 30
            except AttributeError:
                print("read-only")
            """,
            ["25 property\nread-only", "99 property\nread-only", "25 int\nread-only", "99 int"], 0,
            "A property lives on the class and wins over the object's own `__dict__` (it's a data descriptor). With no setter, assigning raises AttributeError.",
        ),
        predict(
            """
            class Box:
                def __init__(self):
                    self._size = 1
                    self.__secret = 2
                    self.__tag__ = 3
            print(sorted(vars(Box())))
            """,
            ["['_Box__secret', '__tag__', '_size']", "['__secret', '__tag__', '_size']", "['_size']", "['_Box__secret', '_Box__tag__', '_size']"], 0,
            "Only names with two leading underscores and at most one trailing underscore get mangled to `_ClassName__name`. One underscore is just a convention, and `__dunder__` names are left alone.",
        ),
        order(
            "Arrange a cart whose total is always worked out from its items, printing `20`.",
            ["class Cart:",
             "    def __init__(self):",
             "        self.items = []",
             "    @property",
             "    def total(self):",
             "        return sum(price for _, price in self.items)",
             "cart = Cart()",
             'cart.items.append(("chai", 20))',
             "print(cart.total)"],
            "`@property` goes right above the method it turns into an attribute. Read it as `cart.total`, without brackets, and it's computed fresh each time.",
            expect="20",
        ),
    ],
    "oop-inheritance": [
        scenario(
            "Old code calls `super(CartView, self).get_context()`. After someone renames the class to `BasketView`, it crashes with NameError. What's the modern fix?",
            ["Rename the class back",
             "Use zero-argument `super().get_context()`, which finds the class and instance by itself",
             "Call `BaseView.get_context(self)` directly",
             "Make `get_context` a staticmethod"], 1,
            "In Python 3, `super()` with no arguments works inside methods. It survives renames, and unlike calling the parent by name, it also follows the MRO when there are several bases.",
        ),
        scenario(
            "`class Coupon: pass` has no methods, yet `Coupon()` already has `__repr__`, `__eq__` and `__hash__`. Where do they come from?",
            ["Python adds them only in debug mode",
             "Every class inherits from `object`, which provides default versions",
             "They come from the `__init__` method",
             "The class statement copies them from `dict`"], 1,
            "In Python 3, `class Coupon:` means `class Coupon(object):`. The defaults are basic: the repr shows the address, and `==` and `hash` use identity.",
        ),
        predict(
            """
            class Notifier:
                def send(self, msg):
                    return [f"log:{msg}"]
            class SmsNotifier(Notifier):
                def send(self, msg):
                    out = super().send(msg)
                    out.append(f"sms:{msg}")
                    return out
            print(SmsNotifier().send("OTP"), issubclass(SmsNotifier, object))
            """,
            ["['log:OTP', 'sms:OTP'] True", "['sms:OTP'] True", "['sms:OTP', 'log:OTP'] True", "['log:OTP', 'sms:OTP'] False"], 0,
            "The override extends the parent: it calls `super().send` first, then adds its own step. Overriding without calling `super()` would drop the log line.",
        ),
        fill(
            "An auto-rickshaw is a vehicle with 3 wheels. Fill the blank so the parent sets up its part and this prints `3 30`.",
            """
            class Vehicle:
                def __init__(self, wheels):
                    self.wheels = wheels
            class Auto(Vehicle):
                def __init__(self, fare):
                    ____(3)
                    self.fare = fare
            a = Auto(30)
            print(a.wheels, a.fare)
            """,
            ["super().__init__", "Vehicle", "super.__init__", "self.__init__"], 0,
            "`super().__init__(3)` runs the parent's setup on this same object. `Vehicle(3)` builds a separate vehicle and throws it away, and `self.__init__` calls `Auto.__init__` again forever.",
            expect="3 30",
        ),
    ],
    "oop-pillars": [
        scenario(
            "In an interview: 'What's the difference between abstraction and encapsulation?' Which answer is best?",
            ["They're the same thing with two names",
             "Abstraction shows what an object does and hides how (a simple interface). Encapsulation keeps data together with the methods that guard it",
             "Abstraction means using `__private` names, encapsulation means using ABCs",
             "Encapsulation is only possible in Java"], 1,
            "A `pay(amount)` method is abstraction: callers don't see the gateway calls. Keeping `_balance` behind methods that check it is encapsulation. They work together but aren't the same.",
        ),
        scenario(
            "You want `invoice.add(x)` to accept either one `Product` or a list of products. A teammate writes two `def add` methods with different parameters. What happens, and what's the Python way?",
            ["Python picks the right `add` by argument type",
             "The second `def` replaces the first. Use one method that checks the type, or `functools.singledispatchmethod`",
             "It's a SyntaxError",
             "Both run, one after the other"], 1,
            "Python has no method overloading: a class body is like a dict, and the last `def` wins. `singledispatchmethod` picks an implementation based on the first argument's type.",
        ),
        predict(
            """
            items = ["ab", [1, 2, 3], {"k": 1}, (4,)]
            print([len(x) for x in items], "ab" * 2, [0] * 2, 3 + 4.5)
            """,
            ["[2, 3, 1, 1] abab [0, 0] 7.5", "[2, 3, 2, 1] abab [0, 0] 7.5", "[2, 3, 1, 1] ab2 [0, 0] 7.5", "Error: TypeError"], 0,
            "Built-in polymorphism: `len` and `*` work on many types, each type deciding what they mean. A dict's length counts keys, so `{\"k\": 1}` has length 1.",
        ),
        fill(
            "Make `len()` work on a playlist object. Fill the blank so this prints `3`.",
            """
            class Playlist:
                def __init__(self, songs):
                    self.songs = songs
                def ____(self):
                    return len(self.songs)
            print(len(Playlist(["a", "b", "c"])))
            """,
            ["__len__", "len", "size", "__size__"], 0,
            "`len(obj)` calls `type(obj).__len__`. That's how one built-in works on lists, strings and your own classes. A method named `len` or `size` is never called by `len()`.",
            expect="3",
        ),
    ],
    "oop-mro": [
        scenario(
            "`class LoggedCache(LogMixin, Cache)`. `LogMixin.save` logs, then calls `super().save()`, but `LogMixin` doesn't inherit from `Cache`. Will `LoggedCache().save()` reach `Cache.save`?",
            ["No, `super()` in LogMixin goes to `object`",
             "Yes, `super()` means the next class in the object's MRO, which is `Cache`",
             "Only if LogMixin also inherits from Cache",
             "No, mixins can't call `super()`"], 1,
            "`super()` doesn't mean 'my parent'. It means the next class after this one in `type(self).__mro__`, here `LoggedCache, LogMixin, Cache, object`. That's what makes mixins combine.",
        ),
        scenario(
            "`class ReportView(View, JsonMixin)`. `JsonMixin.render` never runs, and plain HTML comes back. Both classes define `render`. What's the fix?",
            ["Put the mixin on the left: `class ReportView(JsonMixin, View)`",
             "Rename `render` in JsonMixin",
             "Call `JsonMixin.render` from `View`",
             "Make JsonMixin inherit from View"], 0,
            "Python searches the bases left to right, so `View.render` is found first. Mixins go to the left so their methods run first and pass on with `super()`.",
        ),
        predict(
            """
            class Base: pass
            class A(Base): pass
            class B(Base): pass
            class C(A, B): pass
            print([k.__name__ for k in C.__mro__])
            """,
            ["['C', 'A', 'B', 'Base', 'object']", "['C', 'A', 'Base', 'B', 'Base', 'object']", "['C', 'A', 'Base', 'B', 'object']", "['C', 'B', 'A', 'Base', 'object']"], 0,
            "C3 linearization visits the shared base only once, and only after every class that inherits from it. `object` is always last.",
        ),
        predict(
            """
            class Base:
                def __init__(self, **kw):
                    self.parts = []
            class Named(Base):
                def __init__(self, name, **kw):
                    super().__init__(**kw)
                    self.parts.append(name)
            class Priced(Base):
                def __init__(self, price, **kw):
                    super().__init__(**kw)
                    self.parts.append(price)
            class Item(Named, Priced):
                pass
            print(Item(name="chai", price=20).parts)
            """,
            ["[20, 'chai']", "['chai', 20]", "['chai']", "Error: TypeError"], 0,
            "The MRO is Item, Named, Priced, Base. Each `super().__init__` runs before its own append, so the deepest one (Priced) appends first. Passing `**kw` along is what lets `price` reach Priced.",
        ),
        fill(
            "Check the last class in a lookup order. Fill the blank so this prints `object`.",
            """
            class Mixin: pass
            class Shop(Mixin): pass
            print(Shop.____()[-1].__name__)
            """,
            ["mro", "__mro__", "__bases__"], 0,
            "`mro()` is a method that returns the order as a list. `__mro__` is the same order as a tuple attribute, so calling it with `()` raises TypeError. `__bases__` lists only direct parents.",
            expect="object",
        ),
    ],
    "oop-dunder": [
        scenario(
            "`Money.__eq__` is `return self.paise == other.paise`. A check `if price == None:` crashes with `AttributeError: 'NoneType' object has no attribute 'paise'`. What should `__eq__` do?",
            ["Wrap it in try/except and return False",
             "Return `NotImplemented` when `other` isn't a Money, so Python tries the other side and then falls back to identity",
             "Raise TypeError for any non-Money",
             "Compare `str(self) == str(other)`"], 1,
            "`NotImplemented` tells Python 'I don't know this type'. Python then tries the reflected comparison, and finally falls back to `is`, which gives a clean False. (And use `is None` anyway.)",
        ),
        scenario(
            "Your `Version` class needs `<`, `<=`, `>` and `>=` so release lists can be sorted and compared. Writing all four by hand is repetitive and easy to get wrong. What helps?",
            ["Define only `__lt__`, Python makes the rest",
             "Define `__eq__` and `__lt__`, then decorate the class with `@functools.total_ordering`",
             "Define `__cmp__` like in Python 2",
             "Convert versions to floats before comparing"], 1,
            "`total_ordering` fills in the missing comparisons from `__eq__` plus one ordering method. Python 3 has no `__cmp__`, and floats break on versions like `1.10` vs `1.9`.",
        ),
        predict(
            """
            class Paise:
                def __init__(self, n):
                    self.n = n
                def __add__(self, other):
                    return Paise(self.n + (other.n if isinstance(other, Paise) else other))
                __radd__ = __add__
                def __call__(self):
                    return f"₹{self.n / 100:.2f}"
            total = sum([Paise(150), Paise(250)])
            print(total())
            """,
            ["₹4.00", "₹400.00", "Error: TypeError", "₹1.50"], 0,
            "`sum` starts with 0, and `0 + Paise(150)` only works because `__radd__` handles it. `__call__` makes the object callable like a function.",
        ),
        fill(
            "Make the `in` check work on a blocklist object. Fill the blank so this prints `True False`.",
            """
            class Blocklist:
                def __init__(self, nums):
                    self._nums = set(nums)
                def ____(self, num):
                    return num in self._nums
            b = Blocklist(["98xx01"])
            print("98xx01" in b, "77xx02" in b)
            """,
            ["__contains__", "__in__", "__has__", "contains"], 0,
            "`x in obj` calls `__contains__`. Without it, Python tries iterating the object, and this class isn't iterable, so the other names give a TypeError.",
            expect="True False",
        ),
    ],
    "oop-dataclasses-enum": [
        scenario(
            "A `Booking` dataclass has `seats: int`. Bookings with `seats=-2` keep slipping in from a buggy client. Where should the check go?",
            ["In a `__post_init__` method that raises ValueError for bad values",
             "In the type hint: `seats: PositiveInt`",
             "In `__repr__`",
             "Nowhere, dataclasses check types automatically"], 0,
            "`__post_init__` runs right after the generated `__init__`, so it's the place for validation and derived fields. Type hints aren't enforced at runtime.",
        ),
        scenario(
            "`Status` is an Enum with `PAID = \"PAID\"`. The code checks `if order.status == \"PAID\":` and it's never True, though the order is paid. Why?",
            ["Enum values must be ints",
             "A plain Enum member isn't equal to its raw value. Compare with `Status.PAID` (or use `StrEnum`)",
             "Strings in enums are stored lowercase",
             "You must call `order.status()` first"], 1,
            "`Status.PAID == \"PAID\"` is False for a plain Enum. Compare members with `is` or `==` against the member. `StrEnum` (3.11) members also equal their string value.",
        ),
        predict(
            """
            from dataclasses import dataclass, field, replace, asdict
            @dataclass
            class User:
                name: str
                token: str = field(repr=False, default="x")
            u = User("Asha", "secret")
            v = replace(u, name="Ravi")
            print(u, v.token, asdict(v))
            """,
            ["User(name='Asha') secret {'name': 'Ravi', 'token': 'secret'}",
             "User(name='Asha', token='secret') secret {'name': 'Ravi', 'token': 'secret'}",
             "User(name='Asha') x {'name': 'Ravi', 'token': 'x'}",
             "User(name='Asha') secret {'name': 'Ravi'}"], 0,
            "`repr=False` keeps the token out of the repr (handy for secrets in logs), but it's still a real field. `replace` copies every field except the ones you change.",
        ),
        fill(
            "List the coach types by name. Fill the blank so this prints `['SLEEPER', 'AC3'] 2`.",
            """
            from enum import Enum, auto
            class Coach(Enum):
                SLEEPER = auto()
                AC3 = auto()
            print([c.____ for c in Coach], Coach.AC3.value)
            """,
            ["name", "value", "__name__"], 0,
            "Each member has a `.name` (its label in the code) and a `.value`. `auto()` numbers them from 1, so AC3 is 2. Iterating the Enum class gives members in order.",
            expect="['SLEEPER', 'AC3'] 2",
        ),
    ],
    "oop-abc-protocols": [
        scenario(
            "A function accepts anything with a `.read()` method: files, `io.StringIO`, and a wrapper from a third-party library you can't edit. You want a type checker to verify callers. What fits best?",
            ["An ABC that every class must inherit from",
             "A `typing.Protocol` with `def read(self) -> str: ...`",
             "`isinstance(x, io.IOBase)` checks",
             "A docstring that says 'must have read()'"], 1,
            "A Protocol is structural: any class with a matching `read` fits, with no inheritance needed. You can't make third-party classes inherit your ABC.",
        ),
        scenario(
            "Every exporter does the same steps: open, write a header, write rows, close. Only 'write rows' differs between CSV and PDF. How do you avoid copying the steps into each class?",
            ["Copy and paste carefully",
             "An ABC with a concrete `export()` that runs the steps and calls an abstract `write_rows()` each subclass fills in",
             "Put all formats in one class with if/elif",
             "Use `register()` to add each exporter"], 1,
            "That's the template method pattern. ABCs can hold normal methods too, and the abstract one forces each subclass to supply its own step.",
        ),
        predict(
            """
            from abc import ABC, abstractmethod
            class Shape(ABC):
                @property
                @abstractmethod
                def area(self): ...
                def describe(self):
                    return f"area={self.area}"
            class Sq(Shape):
                def __init__(self, s):
                    self.s = s
                @property
                def area(self):
                    return self.s ** 2
            print(Sq(3).describe())
            Shape()
            """,
            ["area=9\nError: TypeError", "area=9\narea=None", "Error: TypeError", "area=None\nError: TypeError"], 0,
            "The subclass fills in the abstract property, so it can be created, and it uses the base's normal `describe` method. The ABC itself still has an abstract member, so creating it raises TypeError.",
        ),
        fill(
            "A read-only price list gets `get`, `in` and `keys` for free from `Mapping`. Fill the missing method so this prints `0 True ['coffee', 'tea']`.",
            """
            from collections.abc import Mapping
            class Prices(Mapping):
                def __init__(self, d):
                    self._d = d
                def __getitem__(self, k):
                    return self._d[k]
                def __len__(self):
                    return len(self._d)
                def ____(self):
                    return iter(self._d)
            p = Prices({"tea": 10, "coffee": 25})
            print(p.get("milk", 0), "tea" in p, sorted(p.keys()))
            """,
            ["__iter__", "__next__", "keys"], 0,
            "`Mapping` needs three abstract methods: `__getitem__`, `__len__` and `__iter__`. Give it those and it builds `get`, `__contains__`, `keys`, `items` and more. Missing `__iter__` means TypeError on creation.",
            expect="0 True ['coffee', 'tea']",
        ),
    ],
    "oop-slots": [
        scenario(
            "You added `__slots__` to `Reading`, but `sys.getsizeof(r)` barely changed, and a teammate says slots don't help. What's the better way to measure?",
            ["Trust `getsizeof`, slots don't save memory",
             "Use `tracemalloc` (or check process memory) while creating many objects. `getsizeof` doesn't count the separate `__dict__`",
             "Use `len(vars(r))`",
             "Time the program with `time.perf_counter`"], 1,
            "`getsizeof` reports only the object itself, not the dict it points to, which is where the savings are. Measure many real objects with tracemalloc to see the difference.",
        ),
        scenario(
            "Which case is the best fit for `__slots__`?",
            ["A settings class with 20 objects that gain new fields from plugins",
             "50 million small sensor readings with fixed fields `ts`, `device` and `value`",
             "A class that uses `@cached_property` heavily",
             "A class whose objects get new attributes at runtime"], 1,
            "Slots pay off with huge numbers of small objects with fixed fields. They remove `__dict__`, so dynamic attributes and `cached_property` stop working, which hurts in the other cases.",
        ),
        predict(
            """
            from dataclasses import dataclass
            @dataclass(slots=True)
            class Point:
                x: int
                y: int = 0
            p = Point(1)
            print(p, hasattr(p, "__dict__"))
            p.z = 5
            """,
            ["Point(x=1, y=0) False\nError: AttributeError", "Point(x=1, y=0) True", "Error: ValueError", "Point(x=1) False\nError: AttributeError"], 0,
            "`slots=True` makes the dataclass use slots, and it handles defaults for you (writing `y = 0` next to a hand-written slot would clash). With no `__dict__`, a new attribute raises AttributeError.",
        ),
        fill(
            "A graph node uses slots but must still support weak references. Fill the blank so this prints `7`.",
            """
            import weakref
            class Node:
                __slots__ = ("val", ____)
                def __init__(self, val):
                    self.val = val
            n = Node(7)
            r = weakref.ref(n)
            print(r().val)
            """,
            ['"__weakref__"', '"__dict__"', '"ref"'], 0,
            "Slotted classes drop the hidden `__weakref__` slot too, so `weakref.ref` raises TypeError until you list it. Adding `\"__dict__\"` brings the dict back but still no weak references.",
            expect="7",
        ),
    ],
    "oop-design": [
        scenario(
            "When an order is placed, the app must send an SMS, update stock and log analytics, and next month a loyalty-points step joins. `place_order` keeps growing. Which pattern keeps it open for new steps?",
            ["A singleton for each step",
             "Observer: keep a list of handler functions and call each on 'order placed'. New steps just subscribe",
             "Make `place_order` a staticmethod",
             "One deep inheritance chain, one subclass per step"], 1,
            "Observer is a list of callables notified on an event. Adding loyalty points means adding a handler, not editing `place_order` (open/closed).",
        ),
        scenario(
            "`billing.py` does `from requests import get`. A test patches `requests.get` with a fake, but the real API still gets called. Why?",
            ["Patching doesn't work on third-party modules",
             "`billing` holds its own name `get`, bound at import. Patch where it's looked up: `billing.get`",
             "The test must patch before installing requests",
             "`from` imports always copy the code"], 1,
            "Patch the name the code under test actually uses. `from requests import get` binds `billing.get` to the original function, so changing `requests.get` later doesn't reach it.",
        ),
        predict(
            """
            class OldPrinter:
                def print_text(self, s):
                    return f"[old] {s}"
            class Adapter:
                def __init__(self, old):
                    self.old = old
                def write(self, s):
                    return self.old.print_text(s.upper())
            def report(out):
                return out.write("done")
            print(report(Adapter(OldPrinter())))
            """,
            ["[old] DONE", "[old] done", "DONE", "Error: AttributeError"], 0,
            "`report` expects something with `write`. The adapter wraps the old object and turns the call into `print_text`, so neither side has to change.",
        ),
        fill(
            "A factory picks the payment class from a dict. Fill the blank so this prints `Card 0`.",
            """
            class Upi:
                fee = 0
            class Card:
                fee = 2
            METHODS = {"upi": Upi, "card": Card}
            def make(kind):
                return ____
            print(type(make("card")).__name__, make("upi").fee)
            """,
            ["METHODS[kind]()", "METHODS[kind]", "METHODS(kind)()"], 0,
            "Classes are objects, so a dict can map names to them, and calling the class makes an instance. Returning `METHODS[kind]` without brackets gives the class itself, whose type is `type`.",
            expect="Card 0",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

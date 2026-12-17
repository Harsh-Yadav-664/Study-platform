from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 6, "id": "oop", "title": "Object-oriented Python", "goal": "Design classes that are easy to use and behave like built-ins."}

TOPICS = [
    # ------------------------------------------------------------------ classes
    topic(
        "oop-classes", "Classes, objects, self and __init__", "core", 3, 4, 18,
        covers=[
            "class statement creates a class object",
            "instantiation: Class() calls __new__ then __init__",
            "__init__ initialises, it does not construct, and must return None",
            "self is the instance, passed explicitly as the first parameter",
            "instance attributes are created by assignment (self.x = ...)",
            "methods are functions; obj.method is a bound method",
            "Class.method(obj) is the same call as obj.method()",
            "forgetting self in a def or in an assignment",
            "attribute lookup: instance __dict__, then class",
            "vars(obj) / obj.__dict__ to inspect state",
            "default == compares identity until you define __eq__",
            "when a class beats a dict or plain functions",
        ],
        brief=md("""
            - `class Point:` builds a **class object**; `Point(1, 2)` makes an **instance**.
            - `Point(1, 2)` runs `__new__` (creates the object), then `__init__(self, 1, 2)` (fills it in). `__init__` must return `None`.
            - `self` is just the first parameter: the instance the method was called on. Python passes it for you.
            - `self.x = x` creates an instance attribute. A bare `x = x` only sets a local variable.
            - `p.move(1)` is shorthand for `Point.move(p, 1)`; `p.move` is a **bound method** with `p` baked in.
            - Lookup checks the instance's `__dict__` first, then the class. `vars(p)` shows instance state.
            - Without `__eq__`, `Point(1, 2) == Point(1, 2)` is `False`: it compares identity.
            - **Trap:** `def move(dx):` without `self` fails on call with "takes 1 positional argument but 2 were given".
        """),
        deep=md("""
            A class bundles data with the functions that work on that data. Executing a `class` block runs its body once and stores the resulting names (methods, constants) in a **class object**. Calling that object creates instances.

            ```python
            class Account:
                def __init__(self, owner, balance=0):
                    self.owner = owner          # instance attribute
                    self.balance = balance

                def deposit(self, amount):
                    self.balance += amount
                    return self.balance

            a = Account("Asha")
            print(a.deposit(50))              # 50
            print(Account.deposit(a, 25))     # 75  (same call, spelled out)
            print(vars(a))                    # {'owner': 'Asha', 'balance': 75}
            ```

            ### What `Account("Asha")` actually does
            1. `Account.__new__(Account)` allocates an empty object. You almost never override this (only for immutable subclasses like `int` or `tuple`, or singletons).
            2. `Account.__init__(obj, "Asha")` initialises it.
            3. The object is returned. Whatever `__init__` returns is ignored, except that returning anything other than `None` raises `TypeError`.

            So `__init__` is an initialiser, not a constructor. That's why it can't "return a different object".

            ### `self` is not magic
            A method is a plain function stored on the class. Accessing it through an instance (`a.deposit`) produces a **bound method** that remembers `a` and passes it as the first argument. The name `self` is only a convention; `this` would work, but don't.

            ```python
            m = a.deposit
            print(m.__self__ is a)            # True
            print(m(5))                       # 80
            ```

            Two mistakes come from forgetting this:
            - Leaving `self` out of the `def`: calling `a.deposit(5)` passes two arguments to a one-parameter function, so `TypeError`.
            - Leaving `self.` off an assignment: `balance = balance + amount` creates a local and the object never changes.

            ### Where attributes live
            Each instance has its own `__dict__`. Reading `a.owner` checks that dict first, then the class (and its parents). Methods are found on the class, which is why every instance shares one copy of each method. You can add attributes to an instance at any time (`a.nickname = "A"`), but creating all of them in `__init__` keeps the shape of every object predictable and readable.

            ### Default behaviour you get for free
            Every class inherits from `object`, which gives you:
            - `repr(a)` like `<__main__.Account object at 0x...>`: useful only for debugging until you write `__repr__`.
            - `==` that compares identity (`a == b` only if `a is b`).
            - Hashability by identity, so instances work as dict keys out of the box.

            ### Edge cases
            - Calling a method on the class without an instance (`Account.deposit(5)`) fails: `5` becomes `self` and `amount` is missing.
            - `isinstance(a, Account)` checks type; `type(a).__name__` gives `'Account'`.
            - Methods can return `self` to allow chaining (`q.add(1).add(2)`), a common builder pattern.

            **Use it when** several functions keep passing the same group of values around, or the data has rules (a balance can't go negative) that should be enforced in one place. For a fixed bundle of fields with no behaviour, a `dataclass` or `NamedTuple` is shorter.
        """),
        interview=[
            card("What is `self` in Python?",
                 "The instance the method was called on. Python passes it automatically as the first argument when you call `obj.method()`, so `obj.method(x)` equals `Class.method(obj, x)`. The name is a convention, not a keyword.",
                 twists=["If `self` isn't a keyword, why can't you just leave it out of a method definition?",
                         "What is the difference between `obj.method` and `Class.method`?"]),
            card("Is `__init__` a constructor?",
                 "Not strictly. `__new__` creates the object and `__init__` initialises the already-created instance. `__init__` must return `None`; returning anything else raises `TypeError`.",
                 twists=["Can `__init__` return a cached instance instead of a new one? What would you use instead?"],
                 trap=True),
            card("Why does `Point(1, 2) == Point(1, 2)` return `False`?",
                 "The default `__eq__` from `object` compares identity, and those are two different objects. Define `__eq__` (or use a dataclass) to compare by value.",
                 twists=["Two instances print the same values but `==` says `False`. What's missing?"]),
            card("Where does Python look when you read `obj.attr`?",
                 "In the instance's `__dict__` first, then the class, then its base classes in MRO order. (Data descriptors like properties on the class take priority over the instance dict.)",
                 twists=["Why do all instances share one copy of each method?"]),
        ],
        checks=[
            predict("""
                class Counter:
                    def __init__(self):
                        self.n = 0
                    def inc(self):
                        self.n += 1
                        return self
                c = Counter()
                c.inc().inc()
                print(c.n, Counter.inc(c).n)
            """, ["2 3", "2 2", "1 2", "Error: TypeError"], 0,
                "`inc` returns `self`, so chaining works. `Counter.inc(c)` is the same call as `c.inc()`, taking `n` to 3."),
            predict("""
                class A:
                    def hello():
                        return "hi"
                print(A.hello())
                print(A().hello())
            """, ["hi\nError: TypeError", "hi\nhi", "Error: TypeError", "hi\nNone"], 0,
                "Through the class, `hello` is a plain function with zero arguments, so it works. Through an instance, Python passes the instance as an argument that `hello` doesn't accept."),
            review("An AI wrote this. What's wrong?", """
                class User:
                    def __init__(self, name, email):
                        self.name = name
                        email = email.strip().lower()

                    def domain(self):
                        return self.email.split("@")[1]
            """, [
                "Line 4: assigns a local, so `self.email` never exists and `domain()` raises AttributeError",
                "Line 4: `strip()` must come after `lower()`",
                "Line 7: `split` returns a tuple, so indexing fails",
                "Nothing is wrong",
            ], 0,
                "Without `self.`, the cleaned email is a local variable that vanishes when `__init__` returns."),
        ],
        skill="py-classes",
        docs="https://docs.python.org/3/tutorial/classes.html",
    ),

    # --------------------------------------------------------------- attributes
    topic(
        "oop-attributes", "Class attributes vs instance attributes", "interview", 3, 4, 16,
        covers=[
            "class attributes are defined in the class body and shared",
            "instance attributes live in each object's __dict__",
            "reading falls back from instance to class",
            "assigning through an instance creates a shadowing instance attribute",
            "mutable class attribute shared by all instances (the classic trap)",
            "self.count += 1 on an int class attribute creates an instance attribute",
            "+= on a list class attribute mutates the shared list",
            "changing Class.attr affects instances that don't shadow it",
            "use cases: constants, defaults, per-class counters",
            "write shared state through the class (type(self).count or Class.count)",
            "typing.ClassVar to mark class-level fields",
        ],
        brief=md("""
            - Names assigned in the class body are **class attributes**, shared by every instance. `self.x = ...` creates an **instance attribute**, one per object.
            - Reading `obj.x` checks the instance first, then the class.
            - Assigning `obj.x = 5` never touches the class; it creates an instance attribute that **shadows** it.
            - `Class.x = 5` changes what every non-shadowing instance sees.
            - Good uses: constants (`MAX = 3`), defaults, counters updated via `type(self).count += 1`.
            - `self.count += 1` on an int class attribute reads the class value and writes an instance attribute. The class counter stays put.
            - **Trap:** `items = []` in the class body is one list for all instances. `self.items.append(x)` changes everyone's list. Create mutable state in `__init__`.
        """),
        deep=md("""
            Python stores attributes in dictionaries: one for the class (`Class.__dict__`) and one per instance (`obj.__dict__`). Reading `obj.x` looks in the instance dict, then the class, then base classes. Writing `obj.x = v` always goes into the instance dict.

            That asymmetry explains every class-attribute surprise.

            ### Shadowing
            ```python
            class Config:
                retries = 3

            a, b = Config(), Config()
            a.retries = 10
            Config.retries = 5
            print(a.retries, b.retries)   # 10 5
            print(vars(a), vars(b))       # {'retries': 10} {}
            ```
            `a` got its own `retries`; `b` still reads through to the class, so it sees the change to 5.

            ### The mutable class attribute trap
            ```python
            class Cart:
                items = []                # one list, created once
                def add(self, x):
                    self.items.append(x)  # reads the class list, mutates it

            c1, c2 = Cart(), Cart()
            c1.add("pen")
            print(c2.items)               # ['pen']
            ```
            `self.items.append` is a read followed by a method call, not an assignment, so no instance attribute is ever created. All carts share one list. Fix: `self.items = []` in `__init__`.

            ### `+=` behaves differently for ints and lists
            `self.n += 1` expands to `self.n = self.n + 1`. The right side reads the class value; the assignment creates an instance attribute. The class value never changes.

            For a list, `self.items += [x]` calls `list.__iadd__`, which **mutates the shared list in place**, and then also assigns the same list to an instance attribute. Both effects happen.

            ```python
            class C:
                n = 0
                items = []
            x = C()
            x.n += 1
            x.items += [1]
            print(C.n, C.items)           # 0 [1]
            ```

            ### Writing shared state correctly
            For a per-class counter, assign through the class:
            ```python
            class Order:
                created = 0
                def __init__(self):
                    type(self).created += 1   # or Order.created += 1
            ```
            `type(self)` gives each subclass its own counter once it has assigned one; `Order.created` always updates the base. Pick the one you mean.

            ### Good uses
            - Constants and settings that rarely change: `TIMEOUT = 30`.
            - Defaults for immutable values: instances only get their own copy when they override.
            - Type hints: annotate class-level fields with `typing.ClassVar[int]` so type checkers and `dataclass` know they aren't per-instance fields.

            **Use it when** the value truly belongs to the type, not to any single object. Anything mutable and per-object goes in `__init__`.
        """),
        interview=[
            card("What's the difference between a class attribute and an instance attribute?",
                 "A class attribute is defined in the class body and shared by all instances. An instance attribute is set on `self` and belongs to one object. Reads fall back from the instance to the class; writes through an instance always create an instance attribute.",
                 twists=["If you set `obj.x = 1` and `x` is also a class attribute, which one does `Class.x` return afterwards?"]),
            card("Why do all my objects share the same list?",
                 "The list was created once as a class attribute (`items = []` in the class body). `self.items.append(...)` mutates that one list. Create it in `__init__` with `self.items = []`.",
                 twists=["Two `Team` objects are created and adding a player to one adds it to both. Nothing is a global. Why?"],
                 trap=True),
            card("A class has `count = 0` and `__init__` does `self.count += 1`. After three instances, what is `Class.count`?",
                 "Still 0. Each `self.count += 1` reads the class value and writes a new instance attribute equal to 1. Use `Class.count += 1` or `type(self).count += 1`.",
                 trap=True),
            card("When is a class attribute the right choice?",
                 "For values that belong to the type: constants, immutable defaults, registries or counters that are deliberately shared. Mark them `ClassVar` in type hints.",
                 twists=["Is it safe to use a class attribute as a default for an instance value? When isn't it?"]),
        ],
        checks=[
            predict("""
                class Dog:
                    tricks = []
                    def __init__(self, name):
                        self.name = name
                    def add(self, t):
                        self.tricks.append(t)
                a, b = Dog("a"), Dog("b")
                a.add("sit")
                print(b.tricks)
            """, ["['sit']", "[]", "Error: AttributeError", "None"], 0,
                "`tricks` is one list on the class. `append` mutates it, so every dog sees `'sit'`."),
            predict("""
                class C:
                    n = 0
                    items = []
                x = C()
                x.n += 1
                x.items += [1]
                print(C.n, C.items, "n" in vars(x), "items" in vars(x))
            """, ["0 [1] True True", "0 [] True True", "1 [1] False False", "0 [1] True False"], 0,
                "`x.n += 1` rebinds on the instance. `x.items += [1]` mutates the shared list in place and also rebinds it on the instance."),
            review("An AI wrote this to count orders. What's wrong?", """
                class Order:
                    count = 0

                    def __init__(self, item):
                        self.item = item
                        self.count += 1

                print(Order("a").count, Order("b").count, Order.count)
            """, [
                "Line 6: creates an instance attribute each time, so `Order.count` stays 0",
                "Line 2: class attributes can't be integers",
                "Line 6: `+=` on a class attribute raises AttributeError",
                "Nothing is wrong",
            ], 0,
                "It prints `1 1 0`. Assign through the class (`Order.count += 1`) to update the shared counter."),
        ],
        skill="py-classes",
        docs="https://docs.python.org/3/tutorial/classes.html#class-and-instance-variables",
    ),

    # ------------------------------------------------------------------ methods
    topic(
        "oop-methods", "Instance, class and static methods", "interview", 3, 4, 16,
        covers=[
            "instance methods receive self",
            "@classmethod receives cls (the class it was called on)",
            "@staticmethod receives nothing implicit",
            "all three are callable on the class or an instance",
            "classmethod as an alternative constructor (from_string, fromkeys)",
            "classmethod constructors return the right subclass; staticmethod ones hard-code the class",
            "staticmethod vs a module-level function",
            "how binding works: functions are descriptors",
            "stdlib examples: dict.fromkeys, datetime.fromisoformat, int.from_bytes",
        ],
        brief=md("""
            - **Instance method**: `def area(self)`. Needs an object; reads and changes its state.
            - **Class method**: `@classmethod def from_str(cls, s)`. Gets the class it was called on, even through an instance.
            - **Static method**: `@staticmethod def is_valid(s)`. Gets nothing extra; it's a plain function kept in the class namespace.
            - The main job of `@classmethod` is **alternative constructors**: `dict.fromkeys`, `datetime.fromisoformat`, `int.from_bytes`.
            - `return cls(...)` builds the subclass when called on a subclass. `return Date(...)` in a static method always builds the base class.
            - A helper that never touches the class can just be a module-level function.
            - **Trap:** writing a factory as `@staticmethod` with the class name hard-coded. Subclasses then get base-class objects.
        """),
        deep=md("""
            All three kinds are defined with `def` inside the class. They differ only in what Python passes as the first argument.

            ```python
            class Temp:
                def __init__(self, c):
                    self.c = c

                def to_f(self):                    # instance method
                    return self.c * 9 / 5 + 32

                @classmethod
                def from_f(cls, f):                # class method
                    return cls((f - 32) * 5 / 9)

                @staticmethod
                def valid(c):                      # static method
                    return c >= -273.15

            t = Temp.from_f(212)
            print(t.c, t.to_f(), Temp.valid(-300))   # 100.0 212.0 False
            ```

            ### Why `cls` matters
            A class method receives the class that was actually used, so subclasses get their own type back without overriding anything:

            ```python
            class Kelvin(Temp):
                pass

            print(type(Kelvin.from_f(32)).__name__)   # Kelvin
            ```
            If `from_f` were a static method returning `Temp(...)`, `Kelvin.from_f` would return a `Temp`. That's the classic interview contrast: **classmethod for factories, staticmethod for helpers**.

            ### Calling them
            - Instance methods: `obj.m()`, or `Class.m(obj)`.
            - Class methods: `Class.m()` or `obj.m()`; either way `cls` is the class (`type(obj)` for the instance case).
            - Static methods: `Class.m()` or `obj.m()`; no implicit argument in either case.

            ### How it works underneath
            Functions are **descriptors**: when you read a function off an instance, its `__get__` returns a bound method carrying the instance. `classmethod` wraps the function so `__get__` binds the class instead; `staticmethod` makes `__get__` return the raw function. Nothing else is special.

            ### Choosing
            - Reads or changes one object's state: instance method.
            - Builds objects in another way, or works with class-level data (a registry, a counter): class method.
            - Logically related but needs neither: static method, or simply a module-level function. Static methods are mainly for grouping and for letting subclasses override a helper (`self.valid(x)` dispatches through the class).

            ### Edge cases
            - A class method can't see instance attributes: it has no instance.
            - Stacking `@classmethod` on `@property` was deprecated in 3.11 and removed in 3.13. Use a plain class attribute or a metaclass property instead.
            - Calling a static helper from inside the class: prefer `self.valid(...)` or `type(self).valid(...)` over `Temp.valid(...)` so subclasses can override it.

            **Use it when** you need more than one way to create an object (`from_json`, `from_row`): that's the textbook `@classmethod`.
        """),
        interview=[
            card("What's the difference between `@classmethod` and `@staticmethod`?",
                 "A class method gets the class as its first argument (`cls`), so it can create instances and respects subclassing. A static method gets nothing implicit; it's a regular function namespaced inside the class.",
                 twists=["You have `Date.from_string`. Should it be a static or class method, and what breaks if you pick the wrong one?",
                         "Which of the three method types can be called without creating an instance?"]),
            card("What is an alternative constructor?",
                 "A class method that builds an instance from a different input, such as `dict.fromkeys`, `datetime.fromisoformat` or your own `User.from_json`. It returns `cls(...)` so subclasses get their own type.",
                 twists=["Python has no constructor overloading. How do you offer several ways to create an object?"]),
            card("If you call a class method on an instance, what is `cls`?",
                 "The instance's class, `type(obj)`. Class methods never receive the instance.",
                 trap=True),
            card("When would you use a static method rather than a module-level function?",
                 "When the helper is tightly tied to the class's concept and you want subclasses to be able to override it via `self.helper()`. Otherwise a module-level function is simpler and easier to test.",
                 twists=["Is a static method faster than an instance method? Does it matter?"]),
        ],
        checks=[
            predict("""
                class Shape:
                    def __init__(self, n):
                        self.n = n
                    @classmethod
                    def make(cls, n):
                        return cls(n)
                    @staticmethod
                    def make2(n):
                        return Shape(n)
                class Square(Shape):
                    pass
                print(type(Square.make(4)).__name__, type(Square.make2(4)).__name__)
            """, ["Square Shape", "Square Square", "Shape Shape", "Shape Square"], 0,
                "`cls` is `Square` when called on `Square`. The static method hard-codes `Shape`."),
            predict("""
                class A:
                    @staticmethod
                    def s(x):
                        return x
                    @classmethod
                    def c(cls, x):
                        return cls.__name__, x
                a = A()
                print(a.s(1), a.c(2))
            """, ["1 ('A', 2)", "Error: TypeError", "1 ('a', 2)", "(a, 1) ('A', 2)"], 0,
                "Static methods get no implicit argument even on an instance; class methods get the class, not the instance."),
            review("An AI wrote this factory. What's the problem?", """
                class Money:
                    def __init__(self, cents):
                        self.cents = cents

                    @staticmethod
                    def from_str(s):
                        return Money(round(float(s) * 100))

                class Rupees(Money):
                    symbol = "Rs"
            """, [
                "Line 6-7: `Rupees.from_str` returns a `Money`, not a `Rupees`; use `@classmethod` and `cls(...)`",
                "Line 7: `round` returns a float, so `cents` is a float",
                "Line 5: static methods can't be called on subclasses",
                "Nothing is wrong",
            ], 0,
                "Hard-coding the class in a factory breaks subclasses. `@classmethod` with `cls(...)` fixes it. (`round` with one argument returns an `int`.)"),
        ],
        skill="pyi-oop-deeper",
        docs="https://docs.python.org/3/library/functions.html#classmethod",
    ),

    # --------------------------------------------------------------- properties
    topic(
        "oop-properties", "Properties, encapsulation and name mangling", "interview", 2, 4, 16,
        covers=[
            "@property for computed and validated attributes",
            "@x.setter and @x.deleter",
            "read-only property (no setter) raises AttributeError on assignment",
            "start with plain attributes; switch to a property later without changing callers",
            "setter runs in __init__ too when __init__ assigns self.x",
            "infinite recursion when a setter assigns to its own name",
            "_single_underscore: internal by convention only",
            "__double_underscore: name mangling to _ClassName__attr",
            "mangling exists to avoid subclass name clashes, not for privacy",
            "__dunder__ names are not mangled",
            "functools.cached_property for expensive computed values",
            "properties are descriptors on the class",
        ],
        brief=md("""
            - `@property` makes a method read like an attribute: `circle.area`, no parentheses.
            - Add `@area.setter` for validated writes and `@area.deleter` for `del`. No setter means read-only: assigning raises `AttributeError`.
            - Python style: expose plain attributes first. If you later need validation, swap in a property; callers don't change.
            - `self.x = x` in `__init__` goes through the setter, so validation covers construction too.
            - Store the value under another name (`self._x`). Assigning `self.x` inside the `x` setter recurses forever.
            - `_name` means "internal, please don't touch". Nothing enforces it.
            - `__name` becomes `_ClassName__name` (**name mangling**) to avoid clashes with subclasses. Still reachable.
            - `functools.cached_property` computes once, then stores the result on the instance.
            - **Trap:** thinking `__secret` is private. `obj._Account__secret` reads it fine.
        """),
        deep=md("""
            Python has no `private` keyword. Encapsulation is done by convention plus **properties**, which let attribute access run code.

            ### Properties
            ```python
            class Temperature:
                def __init__(self, celsius):
                    self.celsius = celsius          # goes through the setter

                @property
                def celsius(self):
                    return self._celsius

                @celsius.setter
                def celsius(self, value):
                    if value < -273.15:
                        raise ValueError("below absolute zero")
                    self._celsius = value

                @property
                def fahrenheit(self):               # computed, read-only
                    return self._celsius * 9 / 5 + 32

            t = Temperature(25)
            t.celsius = 30
            print(t.fahrenheit)                    # 86.0
            t.fahrenheit = 0                       # AttributeError: property ... has no setter
            ```

            Key points:
            - The getter, setter and deleter must share the property's name; `@celsius.setter` builds a new property that adds the setter.
            - Real data lives under `_celsius`. If the setter did `self.celsius = value`, it would call itself until `RecursionError`.
            - Because `__init__` assigns `self.celsius`, invalid values are rejected at construction as well.

            ### Why Python code starts with public attributes
            In Java you write getters "in case". In Python you write `self.celsius = c` and move on. If rules appear later, turn it into a property; `t.celsius` still works for every caller. That's the **uniform access** idea, and it's why `get_x()`/`set_x()` methods look un-Pythonic.

            ### Underscores
            - `_cache`: internal by convention. Tools and readers respect it; the interpreter doesn't. `from module import *` skips module-level `_names`.
            - `__balance` inside `class Account` is rewritten at compile time to `_Account__balance`. That's **name mangling**.

            ```python
            class Account:
                def __init__(self):
                    self.__balance = 100

            a = Account()
            print(a._Account__balance)   # 100
            print(a.__balance)           # AttributeError
            ```

            Mangling exists so a subclass can use `__balance` for its own purposes without overwriting the parent's (`_Savings__balance` vs `_Account__balance`). It is not security. Names with two trailing underscores, like `__init__`, are never mangled.

            ### `cached_property`
            `functools.cached_property` runs the getter once and stores the result in the instance `__dict__`, so later reads are plain attribute lookups. Good for expensive derived values on objects that don't change. Delete the attribute to force a recompute. It needs an instance `__dict__`, so it won't work with `__slots__`.

            ### Under the hood
            `property` is a **data descriptor** on the class. Data descriptors take priority over the instance dict, which is why `t.celsius = 5` calls the setter instead of creating an instance attribute.

            **Use it when** reading or writing an attribute needs validation, conversion or computation. Don't wrap every attribute in a property just in case.
        """),
        interview=[
            card("How do you make an attribute private in Python?",
                 "You can't, strictly. A single underscore marks it internal by convention. A double underscore triggers name mangling (`_Class__name`), which prevents accidental clashes in subclasses but is still accessible. Use properties to control access.",
                 twists=["Does `__secret` stop other code from reading the value? How would you read it anyway?"],
                 trap=True),
            card("What does `@property` give you over getter/setter methods?",
                 "Attribute syntax with method behaviour, so you can start with a plain attribute and add validation or computation later without changing any caller.",
                 twists=["Your class has a public `price` attribute used in 200 places and now prices must be non-negative. How do you add that without touching callers?"]),
            card("What happens if a property setter assigns to the property's own name?",
                 "It calls the setter again, forever, until `RecursionError`. Store the value under a different name such as `self._x`.",
                 trap=True),
            card("What is name mangling for?",
                 "To avoid accidental attribute clashes between a class and its subclasses. `__x` inside `class A` becomes `_A__x`, so a subclass's `__x` becomes `_B__x` and both coexist.",
                 twists=["Is `__init__` name-mangled? Why not?"]),
            card("How is `cached_property` different from `property`?",
                 "`cached_property` computes once and stores the result in the instance dict; later reads skip the function. `property` runs the getter on every access and can have a setter.",
                 twists=["Why doesn't `cached_property` work on a class with `__slots__`?"]),
        ],
        checks=[
            predict("""
                class Acct:
                    def __init__(self):
                        self.__bal = 10
                a = Acct()
                print(a._Acct__bal)
                print(a.__bal)
            """, ["10\nError: AttributeError", "Error: AttributeError", "10\n10", "None\n10"], 0,
                "`__bal` is stored as `_Acct__bal`. Outside the class, `a.__bal` isn't mangled, so it's not found."),
            predict("""
                class T:
                    def __init__(self, c):
                        self.c = c
                    @property
                    def c(self):
                        return self._c
                    @c.setter
                    def c(self, v):
                        if v < -273:
                            raise ValueError("too cold")
                        self._c = v
                t = T(20)
                t.c = 25
                print(t.c, vars(t))
            """, ["25 {'_c': 25}", "25 {'c': 25}", "25 {'c': 25, '_c': 25}", "20 {'_c': 20}"], 0,
                "Both `__init__` and the later assignment go through the setter, which stores only `_c`."),
            review("An AI wrote this validated property. What happens when you run `Product(10)`?", """
                class Product:
                    def __init__(self, price):
                        self.price = price

                    @property
                    def price(self):
                        return self._price

                    @price.setter
                    def price(self, value):
                        if value < 0:
                            raise ValueError("negative price")
                        self.price = value
            """, [
                "Line 13: the setter assigns to itself, causing RecursionError",
                "Line 3: `__init__` bypasses the setter, so validation never runs",
                "Line 7: `_price` is never set, so the getter raises AttributeError on first read",
                "Nothing is wrong",
            ], 0,
                "`self.price = value` calls the setter again. It must write `self._price = value`."),
        ],
        skill="pyi-oop-deeper",
        docs="https://docs.python.org/3/library/functions.html#property",
    ),

    # -------------------------------------------------------------- inheritance
    topic(
        "oop-inheritance", "Inheritance, overriding and super()", "core", 3, 4, 18,
        covers=[
            "class Child(Parent) and the is-a relationship",
            "inherited methods and attributes",
            "overriding a method",
            "extending a method with super().method()",
            "calling super().__init__ so the parent sets up its state",
            "zero-argument super() in Python 3",
            "isinstance vs type() == and issubclass",
            "every class inherits from object",
            "subclassing built-ins: dict.update/__init__ skip your __setitem__",
            "collections.UserDict / UserList for safe built-in subclasses",
            "composition over inheritance",
        ],
        brief=md("""
            - `class Dog(Animal):` makes `Dog` inherit every method and class attribute of `Animal`. Every class ultimately inherits from `object`.
            - Defining a method with the same name **overrides** it. To extend rather than replace, call `super().speak()` inside.
            - If the child defines `__init__`, the parent's doesn't run unless you call `super().__init__(...)`.
            - `isinstance(d, Animal)` is `True` for subclasses; `type(d) == Animal` is not. Prefer `isinstance`.
            - Subclassing `dict` or `list` is fragile: `update()` and the constructor don't call your overridden `__setitem__`. Use `collections.UserDict`.
            - Inherit for a true is-a with shared behaviour. For has-a, store an object as an attribute (**composition**).
            - **Trap:** a child `__init__` that forgets `super().__init__()` leaves the parent's attributes missing; the error shows up later as an `AttributeError`.
        """),
        deep=md("""
            Inheritance lets a class reuse and specialise another class. Lookup of `obj.attr` walks the instance, its class, then the parent classes; the first match wins. That's all overriding is.

            ```python
            class Animal:
                def __init__(self, name):
                    self.name = name

                def speak(self):
                    return f"{self.name} makes a sound"

            class Dog(Animal):
                def __init__(self, name, breed):
                    super().__init__(name)        # let Animal set self.name
                    self.breed = breed

                def speak(self):                  # override, then extend
                    return super().speak() + " (woof)"

            print(Dog("Rex", "lab").speak())     # Rex makes a sound (woof)
            ```

            ### `super()`
            `super()` returns a proxy that finds the next class in the method resolution order (MRO) after the current one. In Python 3 the zero-argument form works inside any method defined in a class body; the old `super(Dog, self)` spelling is equivalent. With single inheritance "next" is simply the parent; with multiple inheritance it may not be (next topic).

            Calling `Animal.__init__(self, name)` directly also works for single inheritance, but it hard-codes the parent and breaks cooperative multiple inheritance. Prefer `super()`.

            ### The missing `super().__init__()` bug
            If `Dog.__init__` skips the parent call, `self.name` never exists. Construction succeeds; the crash comes later when any inherited method reads `self.name`. Linters flag this; reviewers should too.

            ### Type checks
            ```python
            d = Dog("Rex", "lab")
            isinstance(d, Animal)      # True: respects inheritance
            type(d) == Animal          # False: exact type only
            issubclass(Dog, Animal)    # True
            isinstance(d, (int, Dog))  # True: a tuple means "any of"
            ```
            `type(x) == C` rejects subclasses, which usually breaks code that uses your class. Use `isinstance`, or better, don't check types at all and rely on duck typing.

            ### Subclassing built-ins
            Built-in types are written in C, and their methods don't call each other through your overrides:

            ```python
            class Upper(dict):
                def __setitem__(self, k, v):
                    super().__setitem__(k.upper(), v)

            d = Upper(a=1)          # __init__ ignores the override
            d["b"] = 2              # uses it
            d.update(c=3)           # ignores it
            print(d)                # {'a': 1, 'B': 2, 'c': 3}
            ```
            `collections.UserDict`, `UserList` and `UserString` are pure-Python wrappers whose methods route through `__setitem__` and friends, so one override covers everything.

            ### Composition over inheritance
            Inheritance couples the child to every detail of the parent. A `Stack(list)` inherits `insert`, `sort` and slicing, so callers can break its last-in-first-out rule. A `Stack` that holds a list and exposes only `push`, `pop` and `peek` can't be misused. Ask "is a" (inherit) vs "has a" (compose). Shallow hierarchies (one or two levels) age best.

            **Use it when** several classes share real behaviour and a subclass can stand in anywhere the parent is expected (the Liskov substitution principle).
        """),
        interview=[
            card("What does `super()` do?",
                 "It returns a proxy that calls the next class in the method resolution order, letting you extend an inherited method instead of replacing it. With single inheritance that's the parent class.",
                 twists=["Is `super()` always the parent class? When isn't it?"]),
            card("What happens if a subclass defines `__init__` but doesn't call `super().__init__()`?",
                 "The parent's initialiser never runs, so its attributes are never set. The object is created fine, and methods that use those attributes later raise `AttributeError`.",
                 twists=["`Dog` inherits `speak()` from `Animal`, but calling it raises `AttributeError: 'Dog' object has no attribute 'name'`. What's the likely cause?"],
                 trap=True),
            card("`isinstance(x, C)` vs `type(x) == C`?",
                 "`isinstance` returns `True` for subclasses too; `type(x) == C` requires the exact class. Prefer `isinstance` so subclasses keep working.",
                 twists=["Which check would wrongly reject a `bool` if you test for `int`? Which accepts it?"]),
            card("Why is subclassing `dict` to override `__setitem__` risky?",
                 "C-implemented methods like `update`, `setdefault` and the constructor don't call your override, so behaviour is inconsistent. Subclass `collections.UserDict` instead.",
                 trap=True),
            card("Composition or inheritance?",
                 "Inherit when the child truly is a kind of the parent and can replace it anywhere. Otherwise hold the other object as an attribute and delegate; it exposes less and couples less.",
                 twists=["Why is `class Stack(list)` usually a worse design than a `Stack` that holds a list?"]),
        ],
        checks=[
            predict("""
                class Animal:
                    def __init__(self, name):
                        self.name = name
                    def speak(self):
                        return f"{self.name} makes a sound"
                class Dog(Animal):
                    def __init__(self, name, breed):
                        self.breed = breed
                    def speak(self):
                        return super().speak() + " (woof)"
                print(Dog("Rex", "lab").speak())
            """, ["Error: AttributeError", "Rex makes a sound (woof)", "Error: TypeError", " makes a sound (woof)"], 0,
                "`Dog.__init__` never calls `super().__init__`, so `self.name` doesn't exist when the inherited `speak` reads it."),
            predict("""
                class Upper(dict):
                    def __setitem__(self, k, v):
                        super().__setitem__(k.upper(), v)
                d = Upper(a=1)
                d["b"] = 2
                d.update(c=3)
                print(sorted(d))
            """, ["['B', 'a', 'c']", "['A', 'B', 'C']", "['a', 'b', 'c']", "['B', 'C', 'a']"], 0,
                "Only `d['b'] = 2` uses the override. The `dict` constructor and `update` bypass it."),
            predict("""
                class A: pass
                class B(A): pass
                b = B()
                print(isinstance(b, A), type(b) == A, issubclass(B, object))
            """, ["True False True", "True True True", "False False True", "True False False"], 0,
                "`isinstance` respects inheritance, `type() ==` doesn't, and every class is a subclass of `object`."),
            review("An AI wrote this stack. What's the design problem?", """
                class Stack(list):
                    def push(self, x):
                        self.append(x)

                    def peek(self):
                        return self[-1]
            """, [
                "Line 1: inherits `insert`, `sort`, `del s[0]` etc., so callers can break LIFO order; hold a list instead",
                "Line 3: `append` is not available on subclasses of `list`",
                "Line 6: `self[-1]` returns the first item",
                "Nothing is wrong",
            ], 0,
                "Inheriting from `list` exposes every list method. Composition (`self._items = []`) exposes only what a stack should do. `peek` on an empty stack also raises `IndexError`, which you may want to handle."),
        ],
        skill="py-classes",
        docs="https://docs.python.org/3/tutorial/classes.html#inheritance",
    ),

    # ------------------------------------------------------------------ pillars
    topic(
        "oop-pillars", "The four pillars: encapsulation, abstraction, inheritance, polymorphism", "core", 3, 4, 18,
        covers=[
            "the four pillars as exams and interviewers frame them, mapped to Python features",
            "encapsulation: bundling data with the methods that guard it",
            "Python access levels are conventions: name, _name, __name (name mangling)",
            "why Python has no real private, and how a mangled name is still reachable",
            "properties as Python's getters and setters",
            "abstraction: expose what, hide how; ABCs and Protocols as interfaces",
            "abstraction vs encapsulation",
            "inheritance: reuse through is-a (full detail in the Inheritance topic)",
            "polymorphism: one call, many behaviours",
            "method overriding as runtime polymorphism",
            "duck typing: polymorphism without a shared parent",
            "operator overloading via dunder methods; len() and + as built-in polymorphism",
            "no method overloading: the last def wins; defaults, *args, functools.singledispatchmethod",
            "answering 'compile-time vs run-time polymorphism' for Python",
        ],
        brief=md("""
            - **Encapsulation**: a class keeps data and the methods that guard it together. Access is by convention: `name` public, `_name` internal, `__name` name-mangled to `_Class__name`.
            - Python has **no real private**: `obj._Wallet__pin` still works. Guard state with methods and `@property`.
            - **Abstraction**: expose *what* an object does, hide *how*. Define the interface with an `ABC` (`@abstractmethod`) or a `Protocol`.
            - **Inheritance**: `class Upi(Gateway)` reuses and specialises a parent (is-a).
            - **Polymorphism**: one call, many behaviours. Python does it with method overriding, duck typing (no shared parent needed) and operator overloading (`+`, `len()` via dunders).
            - No method **overloading**: a second `def` with the same name replaces the first. Use defaults, `*args` or `functools.singledispatchmethod`.
            - **Trap:** saying `__x` makes an attribute private. It only renames it.
        """),
        deep=md("""
            Exams and interviewers frame OOP as four pillars. Python supports all four, usually with a lighter tool than Java or C++. For each one, know the name, the Python mechanism and a two-line example.

            ### 1. Encapsulation: keep data and its rules together
            A class bundles state with the methods allowed to change it, so the rules live in one place.

            ```python
            class Wallet:
                def __init__(self):
                    self._balance = 0            # internal by convention

                @property
                def balance(self):               # readable, no setter
                    return self._balance

                def spend(self, amount):
                    if amount > self._balance:
                        raise ValueError("insufficient balance")
                    self._balance -= amount
            ```
            Access levels are conventions, not rules the interpreter enforces:
            - `name`: public.
            - `_name`: internal. Readers and linters respect it; Python doesn't stop anyone.
            - `__name`: rewritten to `_Wallet__name` so subclasses can't clash with it by accident. Still reachable under that name.

            Python has **no real private**. The language trusts callers ("we're all consenting adults"), and debuggers, tests and serialisers all rely on looking inside objects. The guard is the method or property that every normal caller goes through. (Details in the Properties topic.)

            ### 2. Abstraction: show what, hide how
            Callers should only need to know *what* an object does. `open()` hides file descriptors and buffering; you just call `read()`. In your own code, abstraction means a small, stable interface:

            ```python
            from abc import ABC, abstractmethod

            class Gateway(ABC):
                @abstractmethod
                def charge(self, paise): ...
            ```
            Checkout code depends on `charge()`, not on how each gateway talks to its bank. An `ABC` enforces the interface; a `Protocol` describes it without inheritance (see the ABC topic).

            Abstraction and encapsulation are often confused. Abstraction decides *what to expose*; encapsulation *protects the state* behind it. A good class does both.

            ### 3. Inheritance: reuse through is-a
            `class Upi(Gateway)` reuses and specialises its parent. The pillar-level rule: a subclass must work anywhere the parent is expected. The Inheritance topic covers `super()`, overriding and the pitfalls.

            ### 4. Polymorphism: one call, many behaviours
            The same call does the right thing for different types:

            ```python
            class Upi(Gateway):
                def charge(self, paise): return f"UPI {paise // 100}"

            class CardPay(Gateway):
                def charge(self, paise): return f"Card {paise // 100}"

            for g in [Upi(), CardPay()]:
                print(g.charge(49900))
            # UPI 499
            # Card 499
            ```
            Python gets polymorphism three ways:
            - **Method overriding**: a subclass replaces a parent method, and the call picks the version from the object's type at runtime.
            - **Duck typing**: no shared parent needed. Any object with a `charge` method works in that loop.
            - **Operator overloading**: `+` adds ints, joins strings and concatenates lists because each type defines `__add__`; `len()` works on anything with `__len__`. Your classes join in through dunder methods (see Special methods).

            ### Overloading: the exam trap
            Java has method **overloading**: same name, different parameters, picked at compile time. Python doesn't. A second `def` with the same name simply replaces the first:

            ```python
            class Area:
                def calc(self, r): return 3.14 * r * r
                def calc(self, l, w): return l * w     # replaces the one above

            print(Area().calc(2, 3))   # 6
            Area().calc(5)             # TypeError: Area.calc() missing 1 required positional argument: 'w'
            ```
            Use default arguments, `*args`, or `functools.singledispatchmethod`, which picks an implementation by the type of the first argument. If an exam asks for "compile-time and run-time polymorphism in Python", say that Python resolves every call at runtime: overriding and duck typing are the run-time kind, and default arguments or `singledispatch` stand in for overloading.

            **Use it when** someone says "explain OOP": name each pillar, give the Python mechanism with a two-line example, and add one Python-specific twist (no real private, no overloading, duck typing).
        """),
        interview=[
            card("What are the four pillars of OOP? Give a Python example of each.",
                 "Encapsulation: a class keeps `_balance` behind methods and properties. Abstraction: an `ABC` exposes `charge()` and hides how each gateway works. Inheritance: `class Admin(User)`. Polymorphism: `len()` works on strings, lists and dicts, and overridden methods run the right version for each object.",
                 twists=["`len(\"abc\")`, `len([1, 2])` and `len({})` all work. Which pillar is that, and what makes it possible?",
                         "Which pillar is a `Protocol` closest to, and why isn't it inheritance?"]),
            card("Does Python support private members? Why or why not?",
                 "No. `_name` marks something internal by convention and `__name` is only renamed to `_Class__name`. Python trusts callers ('consenting adults'), and tools like debuggers, tests and serialisers need to look inside objects. Access is guarded by methods and properties instead.",
                 twists=["Java has `private`. What does Python give you instead, and what happens if a caller ignores it?"],
                 trap=True),
            card("Does Python support method overloading?",
                 "Not by signature. A second `def` with the same name replaces the first, so only the last one exists. Use default arguments, `*args`/`**kwargs`, or `functools.singledispatch`/`singledispatchmethod` to choose behaviour by argument type.",
                 twists=["A class defines `area(self, r)` and then `area(self, l, w)`. What happens when you call `obj.area(5)`?",
                         "How would you give one method different behaviour for an `int` argument and a `str` argument?"],
                 trap=True),
            card("What's the difference between abstraction and encapsulation?",
                 "Abstraction is about the interface: show what an object does and hide how. Encapsulation is about protecting state: keep the data and the code that changes it together, and route access through methods. An `ABC` is mainly abstraction; `_balance` behind a property is mainly encapsulation.",
                 twists=["Is `open()` returning a file object you can just `.read()` an example of abstraction or encapsulation?"]),
            card("How do you get polymorphism in Python without inheritance?",
                 "Duck typing: any object with the right method works, whatever its class. Type checkers can describe that with a `Protocol`. Operator overloading through dunder methods is another form.",
                 twists=["Is operator overloading polymorphism? Give an example from the built-in types."]),
        ],
        checks=[
            predict("""
                class Calc:
                    def add(self, a, b):
                        return a + b
                    def add(self, a, b, c):
                        return a + b + c
                print(Calc().add(1, 2, 3))
                print(Calc().add(1, 2))
            """, ["6\n3", "6\nError: TypeError", "Error: TypeError", "3\n6"], 1,
                "The second `add` replaces the first, so only the three-argument version exists. Python has no overloading by signature."),
            predict("""
                class Upi:
                    def pay(self, amt):
                        return f"UPI {amt}"
                class Card:
                    def pay(self, amt):
                        return f"Card {amt + 2}"
                class Cash:
                    pass
                for m in [Upi(), Card(), Cash()]:
                    print(m.pay(100))
            """, ["UPI 100\nCard 102\nCash 100", "Error: AttributeError", "UPI 100\nCard 102\nError: AttributeError", "UPI 100\nCard 100\nError: AttributeError"], 2,
                "Duck typing needs no shared parent: each object's own `pay` runs. It fails only when the loop reaches an object without `pay`, after the first two lines are printed."),
            scenario(
                "A payments module has `if method == \"upi\": ... elif method == \"card\": ... elif method == \"netbanking\": ...` inside `charge`, `refund` and `receipt`. Adding wallets means editing all three, and last release one `elif` was missed. Which redesign fixes this?",
                ["Encapsulation: rename the variable to `_method` so nobody else changes it",
                 "Inheritance: make `refund` and `receipt` subclasses of `charge`",
                 "Polymorphism: one class per method with `charge`, `refund` and `receipt`; callers just call `method.charge(amount)`",
                 "Abstraction: move all three if/elif chains into one big helper function"], 2,
                "With one class per payment method, adding wallets means adding one class and nothing else is edited. A single big helper still holds every `elif`, so the missed-branch risk stays."),
            fill(
                "A bank wallet exposes its balance read-only. Fill the decorator so this prints `380`.",
                """
                class Account:
                    def __init__(self, balance):
                        self._balance = balance
                    ____
                    def balance(self):
                        return self._balance
                    def withdraw(self, amt):
                        if amt > self._balance:
                            raise ValueError("insufficient")
                        self._balance -= amt
                a = Account(500)
                a.withdraw(120)
                print(a.balance)
                """,
                ["@staticmethod", "@classmethod", "@property", "@balance.setter"], 2,
                "`@property` lets callers read `a.balance` with no parentheses while the data stays in `_balance`. With `@staticmethod` or `@classmethod`, `a.balance` is a function object, and `@balance.setter` fails because no `balance` property exists yet.",
                expect="380",
            ),
            order(
                "One loop, two behaviours. Arrange the lines so it prints `LOG hi` and then `EMAIL LOG hi`.",
                ["class Notifier:",
                 "    def send(self, msg):",
                 "        return \"LOG \" + msg",
                 "class Email(Notifier):",
                 "    def send(self, text):",
                 "        return \"EMAIL \" + super().send(text)",
                 "for n in [Notifier(), Email()]:",
                 "    print(n.send(\"hi\"))"],
                "`Email` can only subclass `Notifier` after it's defined, and the loop must come last. The same `n.send(\"hi\")` call runs a different method for each object: that's polymorphism by overriding.",
                expect="LOG hi\nEMAIL LOG hi",
            ),
            review("An AI wrote this class for a hostel's room list and says it's fully encapsulated. What's the real problem?", """
                class Room:
                    def __init__(self):
                        self._students = []

                    def add(self, name):
                        if name in self._students:
                            raise ValueError("already in room")
                        self._students.append(name)

                    def students(self):
                        return self._students
            """, [
                "Line 3: the list should be named `__students` to make it private",
                "Line 6: `in` on a list is too slow for a room",
                "Nothing is wrong",
                "Line 11: it returns the internal list itself, so `room.students().append(...)` skips the duplicate check; return a copy or a tuple",
            ], 3,
                "Encapsulation leaks when you hand out a reference to mutable internal state. Returning `tuple(self._students)` keeps every change going through `add`. Renaming to `__students` wouldn't help, since the method still returns the same list."),
            concept(
                "A university exam asks: 'Give examples of compile-time and run-time polymorphism in Python.' Which answer is most accurate?",
                ["Compile-time: two `def`s with the same name and different parameters; run-time: overriding",
                 "Python resolves every call at runtime: overriding and duck typing are run-time polymorphism, and default arguments or `singledispatch` stand in for overloading",
                 "Python has only compile-time polymorphism, because `.py` files are compiled to bytecode",
                 "Python has no polymorphism unless classes inherit from an `ABC`"], 1,
                "Two same-named `def`s don't overload in Python; the second replaces the first. Bytecode compilation doesn't choose which method runs; lookup happens when the call executes."),
        ],
        hook=hook(
            picture="At an ATM you press Withdraw without knowing how it counts notes (abstraction). The cash sits behind a panel marked 'staff only', and the machine's own steps are the normal way to touch it; in Python that panel has a sign, not a lock (encapsulation). A newer model keeps every old feature and adds more (inheritance). And Withdraw works on every bank's machine, though each does it differently inside (polymorphism).",
            remember="Encapsulation guards data, abstraction hides how, inheritance reuses, polymorphism lets one call fit many types.",
        ),
        skill="py-classes",
        docs="https://docs.python.org/3/tutorial/classes.html",
    ),

    # ---------------------------------------------------------------------- mro
    topic(
        "oop-mro", "Multiple inheritance, MRO and mixins", "interview", 2, 5, 20,
        covers=[
            "class C(A, B) inherits from several bases; base order matters",
            "method resolution order (MRO) via C3 linearization",
            "Class.__mro__ and Class.mro()",
            "the diamond problem and how C3 visits the shared base once",
            "super() means next in the MRO, not 'my parent'",
            "cooperative super(): every class calls super() and accepts **kwargs",
            "calling Base.__init__(self) directly in a diamond runs it twice",
            "inconsistent MRO raises TypeError at class creation",
            "mixins: small, stateless classes that add one capability",
            "put mixins left of the main base class",
            "object is always last",
        ],
        brief=md("""
            - `class D(B, C):` searches classes in one fixed order, the **MRO**: see `D.__mro__`.
            - Python computes it with **C3 linearization**: children before parents, base order kept, every class once, `object` last.
            - In a diamond (`B` and `C` both inherit `A`), the MRO is `D, B, C, A, object`: `A` runs once, after both.
            - `super()` calls the **next class in the MRO of the object**, which may be a sibling, not the parent. In `B`, `super()` can lead to `C`.
            - For this to work, every class must call `super()` and pass extra arguments through with `**kwargs`.
            - **Mixins** add one capability (`JsonMixin`, `ReprMixin`), hold no state of their own, and go left of the main base: `class User(JsonMixin, Model)`.
            - Bases ordered so no valid MRO exists raise `TypeError` when the class is defined.
            - **Trap:** calling `A.__init__(self)` by name from both `B` and `C` runs `A.__init__` twice in a diamond.
        """),
        deep=md("""
            With several bases, Python needs one linear order to search. That order is the **method resolution order**, stored in `Class.__mro__`.

            ### The diamond
            ```python
            class A:
                def hi(self): print("A")
            class B(A):
                def hi(self): print("B"); super().hi()
            class C(A):
                def hi(self): print("C"); super().hi()
            class D(B, C):
                def hi(self): print("D"); super().hi()

            D().hi()                                   # D B C A (one per line)
            print([k.__name__ for k in D.__mro__])     # ['D', 'B', 'C', 'A', 'object']
            ```

            `B` has no idea `C` exists, yet `super()` inside `B` called `C`. That's because `super()` looks at the MRO of the **instance's** class (`D`) and moves one step past the class where the method was defined (`B`). For a plain `B()` object, the same `super()` call would go straight to `A`.

            ### C3 linearization in one paragraph
            The MRO of `D(B, C)` is `D` followed by a merge of `B`'s MRO, `C`'s MRO and the list `[B, C]`. The merge repeatedly takes the first head that doesn't appear in the tail of any other list. Result: each class appears before its parents, bases keep the order you wrote, and a shared ancestor appears once, after everything that inherits from it. If no such order exists, class creation fails:

            ```python
            class A: pass
            class B(A): pass
            class C(A, B): pass   # TypeError: Cannot create a consistent method resolution order
            ```
            `C(A, B)` says "A before B", but `B` is a subclass of `A`, so `B` must come first. Writing `C(B, A)` works (and `C(B)` alone is cleaner).

            ### Cooperative `__init__`
            Each class in a hierarchy takes the arguments it needs and forwards the rest:

            ```python
            class Base:
                def __init__(self, **kwargs):
                    super().__init__(**kwargs)        # reaches object eventually

            class Named(Base):
                def __init__(self, name, **kwargs):
                    self.name = name
                    super().__init__(**kwargs)

            class Aged(Base):
                def __init__(self, age, **kwargs):
                    self.age = age
                    super().__init__(**kwargs)

            class Person(Named, Aged):
                pass

            p = Person(name="Ria", age=30)
            print(p.name, p.age)                     # Ria 30
            ```
            Rules: every `__init__` calls `super().__init__`, uses keyword arguments, and nothing reaches `object.__init__` with leftover arguments (it accepts none).

            If instead `Named` and `Aged` each called `Base.__init__(self)` by name, `Base.__init__` would run twice, and any class between them in the MRO would be skipped. That's the bug in most hand-written diamond code.

            ### Mixins
            A mixin is a small class that adds behaviour through methods and expects the host class to supply state:

            ```python
            import json
            class JsonMixin:
                def to_json(self):
                    return json.dumps(vars(self))

            class Point(JsonMixin):
                def __init__(self, x, y):
                    self.x, self.y = x, y

            print(Point(1, 2).to_json())             # {"x": 1, "y": 2}
            ```
            Conventions: name them `...Mixin`, avoid `__init__` and instance state, put them **left** of the main base so their methods win and their `super()` calls reach the main class. `socketserver.ThreadingMixIn` is a stdlib example.

            ### Advice
            Keep diamonds rare. Mixins and abstract bases are the safe uses of multiple inheritance; deep hierarchies with stateful parents on several branches are hard to reason about. When in doubt, print `__mro__`.

            **Use it when** you want to bolt the same small capability (serialisation, comparison, logging) onto unrelated classes.
        """),
        interview=[
            card("What is the MRO and how is it computed?",
                 "The method resolution order is the linear list of classes Python searches for attributes, available as `Class.__mro__`. It's computed with C3 linearization: children before parents, the order of bases preserved, each class exactly once.",
                 twists=["For `class D(B, C)` where `B` and `C` both inherit from `A`, list `D.__mro__`."]),
            card("In a diamond, does `super()` in `B` call `A`?",
                 "Not necessarily. `super()` goes to the next class in the MRO of the actual object. For a `D(B, C)` instance, `super()` in `B` calls `C`, and only `C`'s `super()` reaches `A`.",
                 twists=["`B` never mentions `C`. How can a method in `B` end up running `C`'s code?"],
                 trap=True),
            card("What is cooperative multiple inheritance?",
                 "A pattern where every class in the hierarchy calls `super()` with the same signature, usually taking its own keyword arguments and forwarding `**kwargs`. That way each class's method runs exactly once in MRO order.",
                 twists=["What goes wrong if one class in the chain calls `Parent.__init__(self)` by name instead of `super()`?"]),
            card("What is a mixin?",
                 "A small class that adds one reusable behaviour, has no state or `__init__` of its own, and is combined with a main base class through multiple inheritance, listed to the left of it.",
                 twists=["Why are mixins listed before the main base class and not after?"]),
            card("Why does `class C(A, B)` fail when `B` inherits from `A`?",
                 "It asks for `A` before `B`, but `B` must come before its parent `A`. No order satisfies both, so Python raises `TypeError: Cannot create a consistent method resolution order`.",
                 trap=True),
        ],
        checks=[
            predict("""
                class A:
                    def hi(self): print("A")
                class B(A):
                    def hi(self): print("B"); super().hi()
                class C(A):
                    def hi(self): print("C"); super().hi()
                class D(B, C):
                    def hi(self): print("D"); super().hi()
                D().hi()
            """, ["D\nB\nC\nA", "D\nB\nA", "D\nB\nA\nC\nA", "D\nC\nB\nA"], 0,
                "The MRO is D, B, C, A. Each `super()` moves one step along it, so `A` runs once, at the end."),
            predict("""
                class A: pass
                class B(A): pass
                class C(A, B): pass
                print("ok")
            """, ["Error: TypeError", "ok", "Error: RecursionError", "Error: NameError"], 0,
                "`C(A, B)` demands A before B while `B(A)` demands B before A. No consistent MRO exists, so the class statement raises."),
            review("An AI wrote this service class. What's wrong?", """
                class Base:
                    def __init__(self):
                        print("opening connection")

                class Logged(Base):
                    def __init__(self):
                        Base.__init__(self)

                class Cached(Base):
                    def __init__(self):
                        Base.__init__(self)

                class Service(Logged, Cached):
                    def __init__(self):
                        Logged.__init__(self)
                        Cached.__init__(self)
            """, [
                "`Base.__init__` runs twice, opening two connections; use cooperative `super().__init__()`",
                "Line 13: `Logged, Cached` is an inconsistent MRO and raises TypeError",
                "`Cached.__init__` is skipped because of the MRO",
                "Nothing is wrong",
            ], 0,
                "Calling parents by name ignores the MRO, so the shared base is initialised once per branch. With `super()` in every class, `Base.__init__` runs once."),
        ],
        skill="pyi-oop-deeper",
        docs="https://docs.python.org/3/howto/mro.html",
    ),

    # ------------------------------------------------------------------- dunder
    topic(
        "oop-dunder", "Special methods: __repr__, __eq__, __hash__, operators and containers", "interview", 3, 6, 25,
        covers=[
            "special methods are called by syntax and built-ins, not by you",
            "__repr__ (unambiguous, for developers) vs __str__ (readable, for users)",
            "str() falls back to __repr__; containers show their items' repr",
            "__eq__ should return NotImplemented for unknown types",
            "defining __eq__ without __hash__ sets __hash__ to None (unhashable)",
            "hash/eq contract: equal objects must have equal hashes; hash only immutable fields",
            "ordering: __lt__ etc. and functools.total_ordering",
            "arithmetic: __add__, reflected __radd__, in-place __iadd__",
            "sum() starts at 0, so it needs __radd__",
            "truthiness: __bool__, then __len__, then True",
            "container protocol: __len__, __getitem__, __setitem__, __contains__, __iter__",
            "__call__ makes instances callable",
            "special methods are looked up on the type, not the instance",
        ],
        brief=md("""
            - Special ("dunder") methods hook your class into syntax: `len(x)` calls `x.__len__()`, `a + b` calls `a.__add__(b)`.
            - `__repr__` is for developers and should look like code: `Point(x=1, y=2)`. `__str__` is for users. `print` uses `__str__`, falling back to `__repr__`; lists show items with `repr`. Always write `__repr__`.
            - `__eq__` should `return NotImplemented` for foreign types so Python can try the other side.
            - Defining `__eq__` sets `__hash__` to `None`: instances can't go in sets or be dict keys until you add `__hash__`.
            - Equal objects must hash equal. Hash only fields that never change.
            - `@functools.total_ordering` fills in the rest from `__eq__` and `__lt__`.
            - `__radd__` handles `0 + obj`, which `sum()` needs.
            - Truthiness uses `__bool__`, else `__len__`.
            - **Trap:** adding `__eq__` breaks `{obj}` with `TypeError: unhashable type`.
        """),
        deep=md("""
            Python's syntax is a set of protocols. Implement the right special method and your object works with operators, built-ins and `for` loops like a native type.

            ### `__repr__` and `__str__`
            ```python
            class Money:
                def __init__(self, cents):
                    self.cents = cents
                def __repr__(self):
                    return f"Money({self.cents!r})"
                def __str__(self):
                    return f"Rs {self.cents / 100:.2f}"

            m = Money(1250)
            print(m)        # Rs 12.50
            print([m])      # [Money(1250)]
            ```
            `repr` should be unambiguous, ideally valid code that recreates the object. `str` defaults to `repr`, so if you write only one, write `__repr__`. f-strings use `str`; `{m!r}` forces `repr`. Debuggers, logs and containers all show `repr`.

            ### Equality and hashing
            ```python
            class Point:
                def __init__(self, x, y):
                    self.x, self.y = x, y
                def __eq__(self, other):
                    if not isinstance(other, Point):
                        return NotImplemented
                    return (self.x, self.y) == (other.x, other.y)
                def __hash__(self):
                    return hash((self.x, self.y))
            ```
            - Returning `NotImplemented` (not raising, not `False`) lets Python try `other.__eq__(self)`, and if both decline, `==` falls back to identity. `!=` is derived from `__eq__` automatically.
            - Defining `__eq__` implicitly sets `__hash__ = None`, because the inherited identity hash would break the rule **a == b implies hash(a) == hash(b)**. Add `__hash__` back only if instances are effectively immutable.
            - If `x` changes after the point is in a set, its hash changes and the set can no longer find it. That's why mutable built-ins (`list`, `dict`) are unhashable. A frozen dataclass handles all of this for you.

            ### Ordering
            Implement `__lt__` (and `__eq__`), then decorate with `@functools.total_ordering` to get `<=`, `>`, `>=`. Sorting only needs `__lt__`. Reflected comparisons are automatic: `a > b` falls back to `b < a`.

            ### Arithmetic
            For `a + b`, Python calls `a.__add__(b)`; if that returns `NotImplemented`, it calls `b.__radd__(a)`. `a += b` tries `__iadd__` first (mutate in place) and falls back to `__add__`.

            ```python
            def __add__(self, other):
                if isinstance(other, Money):
                    return Money(self.cents + other.cents)
                return NotImplemented
            def __radd__(self, other):          # makes sum() work
                return self if other == 0 else self.__add__(other)
            ```
            `sum(items)` computes `0 + items[0] + ...`, so without `__radd__` it raises `TypeError`. (Alternatively, `sum(items, Money(0))`.)

            ### Truthiness and containers
            - `bool(x)` calls `__bool__`; if missing, `__len__() != 0`; if both missing, `True`.
            - `len` needs `__len__` (must return a non-negative int).
            - `x[i]` calls `__getitem__`, which receives a `slice` object for `x[1:3]`. `__setitem__` and `__delitem__` handle assignment and `del`.
            - `in` calls `__contains__`, else iterates.
            - `for` calls `__iter__`; if absent, it falls back to `__getitem__(0)`, `(1)`, ... until `IndexError`.
            - `__call__` lets an instance be called like a function: handy for configurable callables and decorators with state.

            ### Lookup happens on the type
            Implicit calls skip the instance dict: setting `obj.__len__ = lambda: 3` does nothing for `len(obj)`. Define special methods in the class body.

            **Use it when** your object models a value (money, vectors, intervals) or a collection. Always add `__repr__`; add the rest only when the operation has one obvious meaning.
        """),
        interview=[
            card("What's the difference between `__str__` and `__repr__`?",
                 "`__repr__` is the unambiguous developer view, ideally code that recreates the object; `__str__` is the readable user view. `str()` and `print` fall back to `__repr__`, and containers always show elements with `repr`.",
                 twists=["You defined only `__str__`. Why does printing a list of your objects still show `<__main__.X object at 0x...>`?",
                         "If you can only implement one, which should it be and why?"]),
            card("Why did my objects become unhashable after I added `__eq__`?",
                 "Defining `__eq__` sets `__hash__` to `None`, because the default identity hash would let equal objects have different hashes. Implement `__hash__` from the same immutable fields used in `__eq__`, or use a frozen dataclass.",
                 twists=["Your class worked as a dict key until you added `__eq__`. Explain the `TypeError`."],
                 trap=True),
            card("What is the contract between `__eq__` and `__hash__`?",
                 "If `a == b`, then `hash(a) == hash(b)`. The reverse needn't hold. And the hash must not change while the object is in a set or dict, so hash only immutable fields.",
                 twists=["An object is added to a set, then one of its fields changes. Why does `obj in s` now return `False`?"]),
            card("Why should `__eq__` return `NotImplemented` instead of `False` for unknown types?",
                 "`NotImplemented` tells Python to try the other operand's method, and to fall back to identity if both decline. Returning `False` blocks the other type from deciding.",
                 twists=["Is `NotImplemented` the same as `NotImplementedError`?"]),
            card("Why does `sum()` fail on objects that support `+`?",
                 "`sum` starts from `0`, so the first step is `0 + obj`. `int` can't add your type, so Python needs `obj.__radd__(0)`. Implement `__radd__` or pass a start value.",
                 trap=True),
            card("How does Python decide if an object is truthy?",
                 "It calls `__bool__`; if not defined, it checks `__len__() != 0`; if neither exists, the object is truthy.",
                 twists=["A container class defines `__len__` but not `__bool__`. What does `if obj:` do when it's empty?"]),
        ],
        checks=[
            predict("""
                class P:
                    def __init__(self, x):
                        self.x = x
                    def __eq__(self, o):
                        return isinstance(o, P) and self.x == o.x
                print(P(1) == P(1))
                print({P(1)})
            """, ["True\nError: TypeError", "True\n{<P>}", "False\nError: TypeError", "Error: TypeError"], 0,
                "Equality works, but defining `__eq__` set `__hash__` to `None`, so the instance can't go in a set."),
            predict("""
                class M:
                    def __str__(self):
                        return "str"
                    def __repr__(self):
                        return "repr"
                m = M()
                print(m, [m], f"{m!r}")
            """, ["str [repr] repr", "str [str] repr", "repr [repr] repr", "str [str] str"], 0,
                "`print` uses `str` for `m`, the list uses `repr` for its items, and `!r` forces `repr`."),
            predict("""
                class Money:
                    def __init__(self, c):
                        self.c = c
                    def __add__(self, o):
                        return Money(self.c + o.c)
                print((Money(1) + Money(2)).c)
                print(sum([Money(1), Money(2)]).c)
            """, ["3\nError: TypeError", "3\n3", "3\nError: AttributeError", "Error: TypeError"], 0,
                "`sum` begins with `0 + Money(1)`. `int` can't add it and `Money` has no `__radd__`, so `TypeError`."),
            review("An AI wrote this to dedupe points with a set. What's wrong?", """
                class Point:
                    def __init__(self, x, y):
                        self.x, self.y = x, y
                    def __eq__(self, other):
                        if not isinstance(other, Point):
                            return NotImplemented
                        return (self.x, self.y) == (other.x, other.y)
                    def __hash__(self):
                        return hash((self.x, self.y))

                seen = {Point(1, 2)}
                for p in seen:
                    p.x += 10
            """, [
                "Hash depends on mutable fields: after `p.x += 10`, the set holds an object stored under a stale hash",
                "Line 6: should return `False`, not `NotImplemented`",
                "Line 9: hashing a tuple raises TypeError",
                "Nothing is wrong",
            ], 0,
                "Mutating a hashed field after insertion corrupts the set: lookups use the new hash and miss the object. Make the class immutable (e.g. `@dataclass(frozen=True)`)."),
        ],
        skill="pyi-oop-deeper",
        docs="https://docs.python.org/3/reference/datamodel.html#special-method-names",
    ),

    # ------------------------------------------------------- dataclasses / enum
    topic(
        "oop-dataclasses-enum", "dataclasses and enum", "core", 2, 5, 22,
        covers=[
            "@dataclass generates __init__, __repr__ and __eq__ from annotated fields",
            "type hints are required to make a field but are not enforced",
            "fields with defaults must come after fields without (or use kw_only)",
            "mutable default raises ValueError: use field(default_factory=list)",
            "defaults are evaluated once at class definition (datetime.now() trap)",
            "field options: init, repr, compare, default_factory",
            "__post_init__ for validation and derived fields",
            "frozen=True: immutable and hashable; eq without frozen makes it unhashable",
            "order=True, slots=True, kw_only=True",
            "asdict, astuple, replace (copy.replace in 3.13)",
            "ClassVar annotations are not fields",
            "Enum members: name, value, lookup by value and by name, iteration",
            "members are singletons; compare with `is`; plain Enum != its raw value",
            "auto(), @unique, aliases",
            "IntEnum, StrEnum (3.11) and Flag",
        ],
        brief=md("""
            - `@dataclass` writes `__init__`, `__repr__` and `__eq__` from annotated class fields: `x: int = 0`. Annotations are required but not checked at runtime.
            - Fields with defaults go after fields without, unless you use `kw_only=True`.
            - A `list`/`dict`/`set` default raises `ValueError`. Use `field(default_factory=list)`.
            - `__post_init__` runs after the generated `__init__`: validate or compute fields there.
            - `frozen=True` blocks assignment and makes instances hashable. Plain `@dataclass` (eq on, not frozen) is unhashable.
            - Also: `order=True`, `slots=True`, `field(repr=False, compare=False)`, `asdict`, `replace`.
            - `Enum` gives named constants: `Color.RED.name`, `.value`, `Color(1)`, `Color["RED"]`. Members are singletons, so `is` works.
            - `Color.RED == 1` is `False`; `IntEnum`/`StrEnum` compare equal to raw values.
            - **Trap:** `created: datetime = datetime.now()` runs once, so every instance gets the same time. Use `default_factory=datetime.now`.
        """),
        deep=md("""
            ### dataclasses
            A dataclass turns annotated class attributes into fields and generates the boilerplate:

            ```python
            from dataclasses import dataclass, field, asdict, replace

            @dataclass
            class Item:
                name: str
                price: float
                tags: list[str] = field(default_factory=list)
                qty: int = 1

            a = Item("pen", 10.0)
            print(a)                       # Item(name='pen', price=10.0, tags=[], qty=1)
            print(a == Item("pen", 10.0))  # True
            print(asdict(replace(a, qty=3)))
            # {'name': 'pen', 'price': 10.0, 'tags': [], 'qty': 3}
            ```

            Rules that catch people:
            - **Annotations make fields.** `count = 0` without a type is an ordinary class attribute. `total: ClassVar[int] = 0` is explicitly excluded. Types are documentation for type checkers; `Item(1, "x")` runs fine.
            - **Order.** A field without a default can't follow one with a default (`TypeError` at class creation), because the generated `__init__` would be invalid. Use `@dataclass(kw_only=True)` or a `KW_ONLY` marker to make fields keyword-only and lift the rule.
            - **Mutable defaults.** `tags: list = []` raises `ValueError` (since 3.11, any unhashable default does). `default_factory` calls the factory per instance.
            - **Defaults run once.** `created: datetime = datetime.now()` is evaluated when the class is defined. It's hashable, so no error: every object silently shares one timestamp. `field(default_factory=datetime.now)` fixes it.

            Field options: `field(init=False)` (not an `__init__` parameter, usually set in `__post_init__`), `repr=False` (hide secrets), `compare=False` (exclude from `==` and ordering).

            ```python
            @dataclass(frozen=True, order=True)
            class Version:
                major: int
                minor: int = 0
                def __post_init__(self):
                    if self.major < 0:
                        raise ValueError("major must be >= 0")

            print(Version(1, 2) < Version(1, 10))   # True: compared as tuples
            v = Version(1)
            # v.major = 2  -> dataclasses.FrozenInstanceError
            ```

            Hashing follows the `__eq__` rule from the previous topic: with `eq=True` (default) and `frozen=False`, `__hash__` is set to `None`. `frozen=True` generates a hash from the fields. In a frozen class, `__post_init__` that needs to set a field must use `object.__setattr__(self, "f", value)`.

            Other options: `slots=True` (3.10) for lower memory, `kw_only=True`, `match_args` for pattern matching (on by default). `replace()` returns a modified copy, handy for frozen objects; 3.13 adds the general `copy.replace()`. `asdict` recurses into nested dataclasses, lists and dicts.

            ### enum
            ```python
            from enum import Enum, IntEnum, StrEnum, auto, unique

            @unique
            class Status(Enum):
                ACTIVE = auto()      # 1
                BLOCKED = auto()     # 2

            print(Status.ACTIVE, Status.ACTIVE.name, Status.ACTIVE.value)  # Status.ACTIVE ACTIVE 1
            print(Status(2), Status["BLOCKED"])   # lookup by value, by name
            print(list(Status))                   # definition order
            ```
            - Members are created once, so `status is Status.ACTIVE` is the idiomatic comparison. They're hashable and work as dict keys and in `match` statements.
            - A plain `Enum` member never equals its raw value: `Status.ACTIVE == 1` is `False`. Convert at the boundary with `Status(row["status"])`.
            - Duplicate values make the second name an **alias** of the first (not listed when iterating). `@unique` turns that into a `ValueError`.
            - `IntEnum` and `StrEnum` (3.11) members *are* ints/strings, so they compare equal to raw values and drop into APIs that expect them. Handy, but you lose some type safety.
            - `Flag`/`IntFlag` members combine with `|`: `Perm.READ | Perm.WRITE`.
            - Enums can define methods and properties like any class; members can't be reassigned.

            **Use it when** a class is mostly data (dataclass) or a variable may only hold one of a fixed set of values (enum) instead of magic strings.
        """),
        interview=[
            card("What does `@dataclass` generate?",
                 "By default `__init__`, `__repr__` and `__eq__`, built from the annotated fields in definition order. With options it can add ordering methods, `__hash__` (frozen), `__slots__` and keyword-only parameters.",
                 twists=["A `@dataclass` instance can't be used as a dict key. Why, and what's the one-word fix?"]),
            card("How do you give a dataclass field an empty list as default?",
                 "`field(default_factory=list)`. A literal `[]` raises `ValueError` because it would be shared by every instance.",
                 twists=["Why does `created: datetime = datetime.now()` not raise an error but still behave wrongly?"],
                 trap=True),
            card("Does a dataclass enforce its type annotations?",
                 "No. Annotations only mark fields and help type checkers. Validate in `__post_init__` or use a library like Pydantic if you need runtime checks.",
                 trap=True),
            card("What does `frozen=True` change?",
                 "Assigning to fields raises `FrozenInstanceError`, and a `__hash__` is generated from the fields, so instances can go in sets and be dict keys.",
                 twists=["How do you set a derived field inside `__post_init__` of a frozen dataclass?"]),
            card("Why use `Enum` instead of string constants?",
                 "Typos fail loudly, the set of valid values is explicit and iterable, members are singletons that compare with `is`, and tools can autocomplete and type-check them.",
                 twists=["`Color.RED == 1` is `False` even though `RED = 1`. When would you pick `IntEnum` instead, and what do you give up?"]),
        ],
        checks=[
            predict("""
                from dataclasses import dataclass
                @dataclass
                class Cart:
                    items: list = []
                print("ok")
            """, ["Error: ValueError", "ok", "Error: TypeError", "Error: AttributeError"], 0,
                "Dataclasses reject unhashable defaults like `[]` at class creation. Use `field(default_factory=list)`."),
            predict("""
                from enum import Enum
                class Color(Enum):
                    RED = 1
                    GREEN = 2
                print(Color(1), Color.RED == 1, Color["GREEN"].value)
            """, ["Color.RED False 2", "RED True 2", "Color.RED True GREEN", "1 False 2"], 0,
                "`Color(1)` looks up by value, a plain `Enum` member never equals its raw value, and `Color['GREEN']` looks up by name."),
            predict("""
                from dataclasses import dataclass
                @dataclass(frozen=True)
                class P:
                    x: int
                    y: int = 0
                print(P(1) == P(1, 0), len({P(1), P(1, 0)}))
            """, ["True 1", "True 2", "False 2", "Error: TypeError"], 0,
                "Generated `__eq__` compares fields, and `frozen=True` adds a matching `__hash__`, so the set keeps one."),
            review("An AI wrote this config class. What's wrong?", """
                from dataclasses import dataclass
                from datetime import datetime

                @dataclass
                class Job:
                    name: str
                    retries: int = 3
                    created: datetime = datetime.now()
            """, [
                "Line 8: `datetime.now()` runs once at class definition, so every job shares one timestamp",
                "Line 8: datetime defaults raise ValueError in dataclasses",
                "Line 7: a field with a default can't follow `name`",
                "Nothing is wrong",
            ], 0,
                "Default values are evaluated once. Use `field(default_factory=datetime.now)` so each instance gets its own time."),
        ],
        docs="https://docs.python.org/3/library/dataclasses.html",
    ),

    # -------------------------------------------------------- abc / protocols
    topic(
        "oop-abc-protocols", "Duck typing, abstract base classes and Protocols", "interview", 2, 5, 20,
        covers=[
            "duck typing: depend on behaviour, not type",
            "EAFP (try/except) vs LBYL (hasattr/isinstance checks)",
            "abc.ABC and @abstractmethod",
            "instantiating a class with unimplemented abstract methods raises TypeError",
            "ABCs can provide concrete methods (template method pattern)",
            "abstract properties (@property over @abstractmethod)",
            "collections.abc: Iterable, Sized, Sequence, Mapping and mixin methods",
            "structural isinstance via __subclasshook__ for one-method ABCs",
            "register() for virtual subclasses",
            "typing.Protocol: structural typing checked by type checkers",
            "@runtime_checkable only checks that methods exist, not signatures",
            "choosing between duck typing, ABC and Protocol",
        ],
        brief=md("""
            - **Duck typing**: if it has `.read()`, treat it as readable. Don't check types; call the method and let errors surface (EAFP).
            - `class Store(ABC)` with `@abstractmethod def get(...)` defines a required interface. Instantiating a subclass that hasn't implemented every abstract method raises `TypeError`.
            - ABCs can also ship concrete helper methods built on the abstract ones.
            - `collections.abc` has ready-made ABCs. Inherit `Mapping`, implement `__getitem__`, `__iter__`, `__len__`, and you get `get`, `keys`, `items`, `in` and `==` free.
            - `isinstance(x, Iterable)` checks for `__iter__` structurally; no inheritance needed.
            - `typing.Protocol` describes "anything with these methods" for type checkers. No inheritance required.
            - `@runtime_checkable` allows `isinstance` with a Protocol, but it only checks that names exist.
            - **Trap:** an object with only `__getitem__` is iterable, yet `isinstance(obj, Iterable)` is `False`. The reliable test is `iter(obj)`.
        """),
        deep=md("""
            Python cares what an object can do, not what it is. There are three levels of formality.

            ### 1. Duck typing
            ```python
            def total_size(files):
                return sum(len(f.read()) for f in files)
            ```
            Works with real files, `io.StringIO`, or any test double with `read()`. Adding `if not isinstance(f, io.TextIOBase): raise` would only reject valid inputs. Python style favours **EAFP** ("easier to ask forgiveness than permission"): try it and catch the specific exception, rather than **LBYL** checks with `hasattr` that can race or drift from reality.

            ### 2. Abstract base classes
            When you own a family of implementations and want the interface enforced, use `abc`:

            ```python
            from abc import ABC, abstractmethod

            class Storage(ABC):
                @abstractmethod
                def get(self, key): ...

                @abstractmethod
                def put(self, key, value): ...

                def get_or(self, key, default):          # concrete helper
                    try:
                        return self.get(key)
                    except KeyError:
                        return default

            class Memory(Storage):
                def __init__(self):
                    self._d = {}
                def get(self, key):
                    return self._d[key]
                def put(self, key, value):
                    self._d[key] = value

            m = Memory()
            print(m.get_or("x", 0))     # 0
            ```
            - A subclass missing `put` can be *defined* but not *instantiated*: `TypeError: Can't instantiate abstract class ...`. The error comes at object creation, not when the method is called.
            - Abstract methods may have a body; subclasses can call it with `super()`.
            - Abstract property: stack `@property` on top of `@abstractmethod`.
            - The concrete `get_or` is the **template method** pattern: the base defines the algorithm, subclasses fill in the steps.

            ### `collections.abc`
            The standard library defines ABCs for its protocols. Two useful behaviours:
            - **Mixin methods.** Subclass `collections.abc.Mapping`, implement three methods, and get the rest of the read-only dict API. `MutableSequence`, `Set` and others work the same way.
            - **Structural checks.** Small ABCs (`Iterable`, `Sized`, `Container`, `Hashable`, `Callable`) define `__subclasshook__`, so `isinstance(obj, Sized)` is `True` for any class with `__len__`, no inheritance needed. Bigger ones like `Sequence` and `Mapping` require inheriting or `Sequence.register(MyClass)`. `register` makes a **virtual subclass** with no checking at all.

            Gotcha: the old iteration protocol (`__getitem__` with integer indexes) makes an object iterable, but `Iterable` doesn't detect it. `iter(obj)` inside `try` is the only complete test.

            ### 3. Protocols (structural typing)
            ```python
            from typing import Protocol, runtime_checkable

            @runtime_checkable
            class SupportsClose(Protocol):
                def close(self) -> None: ...

            def shutdown(items: list[SupportsClose]) -> None:
                for it in items:
                    it.close()
            ```
            Any class with a `close` method satisfies `SupportsClose` for mypy or pyright, including third-party classes you can't modify. That's the key difference from ABCs: no inheritance, no registration. At runtime a Protocol does nothing unless you add `@runtime_checkable`, and then `isinstance` only checks that the attribute names exist. Arguments and return types are ignored, so a `close(self, force)` method still passes.

            ### Choosing
            - Small code, internal helpers: plain duck typing.
            - Describing what a function accepts, especially from code you don't control: `Protocol`.
            - A family of your own implementations that should share code and fail fast when incomplete: `ABC`.

            **Use it when** several implementations must be swappable (storage backends, payment providers, notifiers): define the interface once, then code against it.
        """),
        interview=[
            card("What is duck typing?",
                 "Using an object based on the methods it has rather than its declared type: if it has `read()`, you can read from it. It makes code work with any compatible object, including test doubles.",
                 twists=["Why is `if type(x) == list:` considered un-Pythonic? What breaks?"]),
            card("When does Python complain about an unimplemented abstract method?",
                 "When you try to create an instance. Defining the incomplete subclass is allowed; `Sub()` raises `TypeError: Can't instantiate abstract class`.",
                 twists=["Can an abstract method have an implementation? How would a subclass use it?"],
                 trap=True),
            card("ABC vs Protocol?",
                 "An ABC is nominal: classes must inherit from it (or be registered), and it can provide shared code and enforce implementation at instantiation. A Protocol is structural: any class with matching methods satisfies it for type checkers, without inheriting.",
                 twists=["You need to accept objects from a third-party library you can't modify. Which one fits, and why?"]),
            card("What does `@runtime_checkable` actually check?",
                 "Only that the object has attributes with the Protocol's member names. It doesn't check signatures or types, so a method with the wrong parameters still passes `isinstance`.",
                 trap=True),
            card("How can `isinstance(obj, collections.abc.Iterable)` be `True` for a class that doesn't inherit from it?",
                 "`Iterable` defines `__subclasshook__`, which returns `True` for any class with `__iter__`. Larger ABCs like `Sequence` don't do this; they need inheritance or `register`.",
                 twists=["Name an object you can loop over for which `isinstance(obj, Iterable)` is `False`."]),
        ],
        checks=[
            predict("""
                from abc import ABC, abstractmethod
                class Store(ABC):
                    @abstractmethod
                    def get(self, k): ...
                class Mem(Store):
                    def put(self, k, v): pass
                print(issubclass(Mem, Store))
                Mem()
            """, ["True\nError: TypeError", "Error: TypeError", "True", "False\nError: TypeError"], 0,
                "Defining `Mem` is fine; creating an instance fails because `get` is still abstract."),
            predict("""
                from collections.abc import Iterable
                class Bag:
                    def __iter__(self):
                        return iter([1, 2])
                class Sq:
                    def __getitem__(self, i):
                        if i > 2:
                            raise IndexError
                        return i
                print(isinstance(Bag(), Iterable), list(Sq()), isinstance(Sq(), Iterable))
            """, ["True [0, 1, 2] False", "True [0, 1, 2] True", "False [0, 1, 2] False", "True [0, 1, 2, 3] False"], 0,
                "`Iterable` detects `__iter__` structurally, but not the older `__getitem__` protocol, even though `Sq` iterates fine."),
            predict("""
                from typing import Protocol, runtime_checkable
                @runtime_checkable
                class Closer(Protocol):
                    def close(self) -> None: ...
                class File:
                    def close(self, force):
                        pass
                print(isinstance(File(), Closer))
            """, ["True", "False", "Error: TypeError", "None"], 0,
                "Runtime checks only look for a `close` attribute. The extra `force` parameter isn't noticed; a type checker would catch it."),
            review("An AI wrote this helper. What's the main problem?", """
                def average(values):
                    if not isinstance(values, list):
                        raise TypeError("values must be a list")
                    if not values:
                        return 0.0
                    return sum(values) / len(values)
            """, [
                "Line 2: rejects tuples, ranges and other sequences that would work fine",
                "Line 5: should raise instead of returning 0.0 for empty input",
                "Line 6: integer division loses precision",
                "Nothing is wrong",
            ], 0,
                "The type check adds nothing but rejects valid inputs. Drop it, or accept `collections.abc.Sequence` (or `Collection`) if you must check. Returning `0.0` for empty input is a design choice, not the main bug."),
        ],
        docs="https://docs.python.org/3/library/abc.html",
    ),

    # -------------------------------------------------------------------- slots
    topic(
        "oop-slots", "__slots__ and object memory", "mastery", 1, 4, 15,
        covers=[
            "instances normally store attributes in a per-object __dict__",
            "__slots__ declares a fixed set of attributes and removes __dict__",
            "assigning an undeclared attribute raises AttributeError",
            "memory saving and slightly faster attribute access",
            "slots are descriptors created on the class",
            "a class attribute with the same name as a slot raises ValueError (no class-level defaults)",
            "subclasses without __slots__ get a __dict__ back",
            "subclasses should list only their new attributes",
            "two bases with non-empty slots: layout conflict TypeError",
            "add '__weakref__' to support weak references",
            "cached_property and dynamic attributes need __dict__",
            "@dataclass(slots=True)",
            "measure with tracemalloc, not sys.getsizeof",
        ],
        brief=md("""
            - Normally each instance carries a `__dict__` for its attributes. `__slots__ = ("x", "y")` replaces it with fixed storage for just those names.
            - Saves memory per object and makes attribute access slightly faster. Matters with hundreds of thousands of small objects.
            - Assigning an undeclared attribute raises `AttributeError`, which also catches typos.
            - No class attribute may share a slot's name (`ValueError`), so set defaults in `__init__`.
            - A subclass without its own `__slots__` gets a `__dict__` again. Subclasses should list only new names.
            - Add `"__weakref__"` if you need weak references; `cached_property` won't work at all.
            - `@dataclass(slots=True)` does it for you.
            - **Trap:** `sys.getsizeof(obj)` doesn't count the `__dict__`, so it hides the savings. Measure with `tracemalloc`.
        """),
        deep=md("""
            ### What changes
            ```python
            class Point:
                __slots__ = ("x", "y")
                def __init__(self, x, y):
                    self.x = x
                    self.y = y

            p = Point(1, 2)
            print(hasattr(p, "__dict__"))   # False
            p.z = 3                          # AttributeError: 'Point' object has no attribute 'z'
            ```
            For each name in `__slots__`, Python creates a **member descriptor** on the class (`Point.x`) that reads and writes a fixed position inside the object. No per-instance dict is created.

            ### Why bother
            - **Memory.** A dict per object costs far more than a few fixed fields. CPython 3.11+ already shares keys and lays out instance dicts lazily, so the gap is smaller than older articles claim, but with millions of objects slots still save a noticeable amount.
            - **Speed.** Attribute access is a little faster (a fixed offset instead of a dict lookup).
            - **Safety.** A misspelled `self.vlaue = 1` fails immediately instead of creating a stray attribute.

            ### The rules
            - **No class-level defaults with the same name.** `x = 0` alongside `__slots__ = ("x",)` raises `ValueError` at class creation, because both would live on the class under `x`. Set defaults in `__init__` (or use a dataclass, which handles it).
            - **Inheritance.** If the parent uses slots and the child doesn't declare `__slots__`, the child gets a `__dict__` and the savings vanish for child instances. The child should declare only its new attributes: `__slots__ = ("z",)`. Repeating the parent's names wastes space.
            - **Multiple inheritance.** Two bases that each have non-empty `__slots__` can't be combined: `TypeError: multiple bases have instance lay-out conflict`. Mixins should use `__slots__ = ()`.
            - **Weak references** need `"__weakref__"` in the slots. `__dict__` can be listed too, restoring dynamic attributes while keeping the named slots fast.
            - **Things that need `__dict__`**: `functools.cached_property`, `vars(obj)`, and code that sets arbitrary attributes (some mocking and serialisation tools).
            - Pickling and `copy` work with slotted classes.

            ### With dataclasses
            ```python
            from dataclasses import dataclass

            @dataclass(slots=True)
            class Pixel:
                x: int
                y: int
                color: str = "black"
            ```
            Available since 3.10. Defaults are fine here because the decorator moves them into `__init__` before building the slotted class.

            ### Measuring
            `sys.getsizeof(obj)` reports only the object itself, not its `__dict__` or the values, so it can't show the difference. Compare peak usage while creating many objects:

            ```python
            import tracemalloc
            tracemalloc.start()
            points = [Point(i, i) for i in range(100_000)]
            print(tracemalloc.get_traced_memory()[1])   # peak bytes
            ```
            Run it with and without `__slots__` on your Python version before claiming a number.

            **Use it when** you create very large numbers of small objects with a fixed set of fields (records, nodes, events). For ordinary classes the restrictions aren't worth it.
        """),
        interview=[
            card("What does `__slots__` do?",
                 "It declares a fixed set of attribute names. Instances store those in fixed slots instead of a per-instance `__dict__`, which saves memory, speeds access slightly, and makes assigning any other attribute raise `AttributeError`.",
                 twists=["Why can't you add a new attribute to an instance of a slotted class at runtime?"]),
            card("A slotted base class has a subclass without `__slots__`. Do subclass instances save memory?",
                 "No. The subclass gets a `__dict__` again. It must declare its own `__slots__`, listing only the attributes it adds.",
                 trap=True),
            card("Why does `__slots__ = ('x',)` together with `x = 0` in the class body fail?",
                 "The slot is implemented as a descriptor stored on the class under `x`; a class attribute with the same name would replace it, so Python raises `ValueError`. Put defaults in `__init__`.",
                 twists=["How do you give a slotted attribute a default value?"]),
            card("When would you use `__slots__`?",
                 "When a program creates huge numbers of small objects with fixed fields and memory matters. Not by default: it breaks dynamic attributes, `cached_property` and multiple inheritance between slotted bases.",
                 twists=["Your service holds 5 million event objects and RAM is the bottleneck. What change would you try first, and how would you prove it helped?"]),
        ],
        checks=[
            predict("""
                class P:
                    __slots__ = ("x", "y")
                    def __init__(self, x, y):
                        self.x, self.y = x, y
                p = P(1, 2)
                print(hasattr(p, "__dict__"))
                p.z = 3
            """, ["False\nError: AttributeError", "True", "False", "True\nError: AttributeError"], 0,
                "Slotted instances have no `__dict__`, so an undeclared attribute can't be stored."),
            predict("""
                class A:
                    __slots__ = ("x",)
                class B(A):
                    pass
                b = B()
                b.z = 1
                print(b.z, hasattr(b, "__dict__"))
            """, ["1 True", "Error: AttributeError", "1 False", "None True"], 0,
                "`B` doesn't declare `__slots__`, so its instances get a `__dict__` and accept any attribute."),
            predict("""
                class P:
                    __slots__ = ("x",)
                    x = 0
                print(P().x)
            """, ["Error: ValueError", "0", "Error: AttributeError", "None"], 0,
                "A class attribute can't share a slot's name; the class statement itself raises."),
            review("An AI added `__slots__` to save memory on 10 million points. Why won't it help?", """
                class Point:
                    __slots__ = ("x", "y")
                    def __init__(self, x, y):
                        self.x = x
                        self.y = y

                class Point3D(Point):
                    def __init__(self, x, y, z):
                        super().__init__(x, y)
                        self.z = z

                points = [Point3D(i, i, i) for i in range(10_000_000)]
            """, [
                "Line 7: `Point3D` has no `__slots__`, so every instance gets a `__dict__` again; add `__slots__ = (\"z\",)`",
                "Line 9: `super().__init__` can't be used with slotted parents",
                "Line 10: `self.z` raises AttributeError because `z` isn't in the parent's slots",
                "Nothing is wrong",
            ], 0,
                "Slots only help if every class in the chain declares them. `Point3D` should declare just its new attribute `z`."),
        ],
        docs="https://docs.python.org/3/reference/datamodel.html#slots",
    ),

    # ------------------------------------------------------------------- design
    topic(
        "oop-design", "Composition, SOLID and design patterns in Python", "interview", 2, 6, 30,
        covers=[
            "composition: has-a, build from parts and delegate; prefer it to deep inheritance",
            "S: single responsibility, one reason to change",
            "O: open/closed, add behaviour without editing working code",
            "L: Liskov substitution, a subclass must work wherever the parent does",
            "I: interface segregation, small interfaces and Protocols",
            "D: dependency inversion, depend on abstractions you are handed",
            "dependency injection for testability, no framework needed",
            "singleton: a module already is one; the __new__ singleton trap",
            "factory: a function, dict or classmethod that picks the class",
            "strategy: pass a function (key=, callbacks)",
            "observer: a list of callables notified on an event",
            "adapter: wrap an object to fit the interface you need",
            "decorator pattern (wrapping an object) vs @decorator syntax (wrapping a function)",
            "monkey patching: what it is, why it's risky, patch where the name is looked up",
            "patterns are vocabulary, not goals",
        ],
        brief=md("""
            - **Composition**: build objects from parts (`self.engine = engine`) and delegate to them. Prefer it to deep inheritance trees.
            - **SOLID**: one reason to change per class; extend by adding code, not editing it; a subclass must work wherever its parent does; keep interfaces small; depend on abstractions you're handed.
            - **Dependency injection**: pass collaborators in (`OtpService(sms=FakeSms())`) instead of creating them inside, so tests can swap in fakes.
            - Python shrinks many patterns: a **module** is a singleton, a **function** is a strategy, a list of callables is an **observer**, a dict or `@classmethod` is a **factory**, a small wrapper class is an **adapter**.
            - The **decorator pattern** wraps an object; `@decorator` wraps a function. Same idea, different tools.
            - **Monkey patching** replaces module or class attributes at runtime. Fine in tests through `unittest.mock.patch`; risky in production.
            - **Trap:** a `__new__` singleton still reruns `__init__` on every call and can wipe its own state.
        """),
        deep=md("""
            Design is about how objects fit together so the code stays easy to change and to test. Python needs fewer classes than Java for this, because functions and modules are first-class objects.

            ### Composition over inheritance
            Inheritance says "is a"; composition says "has a" and **delegates** to its parts.

            ```python
            class Notifier:
                def __init__(self, channels):
                    self.channels = channels                 # parts, passed in
                def notify(self, msg):
                    return [send(msg) for send in self.channels]

            sms = lambda m: f"SMS:{m}"
            email = lambda m: f"EMAIL:{m}"
            print(Notifier([sms, email]).notify("hi"))   # ['SMS:hi', 'EMAIL:hi']
            ```
            With inheritance you'd write `SmsNotifier`, `EmailNotifier`, `SmsEmailNotifier`: one class per combination. Composition picks the parts at runtime.

            ### SOLID in plain words
            - **S**ingle responsibility: one reason to change. An `Invoice` that computes totals, renders PDFs and sends email changes whenever any of three teams asks; split it.
            - **O**pen/closed: add behaviour by adding code. A new payment method should be a new class or function registered in a dict, not one more `elif` in working code.
            - **L**iskov substitution: a subclass must work anywhere the parent does. A `Square(Rectangle)` that forces `width == height` breaks code that sets the width and expects the height to stay. If substitution fails, don't inherit.
            - **I**nterface segregation: a `Protocol` with one `read()` method is easier to satisfy, and to fake, than a 12-method base class.
            - **D**ependency inversion: high-level code depends on an abstraction it receives, not on a concrete class it constructs.

            ### Dependency injection
            ```python
            class OtpService:
                def __init__(self, sms):              # injected
                    self.sms = sms
                def request(self, phone):
                    self.sms.send(phone, "OTP 4821")
            ```
            Production passes a real SMS client; tests pass a fake that records calls. A constructor parameter is all the "framework" Python needs.

            ### Patterns, the Python way
            - **Singleton**: modules are imported once and cached in `sys.modules`, so `settings = load()` in `config.py` is already a single shared object. Overriding `__new__` to return one cached instance is a trap: `__init__` still runs on every `Config()` call.
            - **Factory**: a function, dict or `@classmethod` that decides what to build.
              ```python
              GATEWAYS = {"upi": UpiGateway, "card": CardGateway}
              def make_gateway(kind): return GATEWAYS[kind]()
              ```
            - **Strategy**: pass the behaviour in. `sorted(items, key=by_price)` is the strategy pattern with a plain function.
            - **Observer**: keep a list of callables and call each one on an event.
              ```python
              listeners = [lambda p: print("alert", p)]
              for fn in listeners: fn(101)                  # alert 101
              ```
            - **Adapter**: wrap an object so it fits the interface your code expects.
              ```python
              class LegacySmsAdapter:
                  def __init__(self, old): self.old = old
                  def send(self, to, text): return self.old.push_message(text, number=to)
              ```

            ### Decorator pattern vs `@decorator`
            The **decorator pattern** wraps an *object* with the same interface and adds behaviour: `CachedStore(DbStore())` answers `get()` from a cache first, then delegates. `io.BufferedReader` wrapping a raw file is the pattern in the standard library. Python's `@decorator` syntax wraps a *function* or class when it's defined. Both add behaviour without editing the original; they apply it to different things.

            ### Monkey patching
            Monkey patching means assigning over a module or class attribute at runtime: `requests.get = my_get`. Every caller in the process is affected, including libraries you don't own, and it breaks silently when the library changes. Names imported earlier with `from x import f` still point to the old function, which is why `mock.patch` must target *where the name is looked up*. In tests, use `unittest.mock.patch` or pytest's `monkeypatch`, which undo the change. In production, prefer injection or an explicit wrapper function.

            ### Patterns are vocabulary
            Naming a pattern helps a team talk; forcing one in adds classes for nothing. Reach for one when its problem actually shows up: an `elif` chain that grows every sprint, code you can't test without real services, two interfaces that don't fit.

            **Use it when** a class keeps growing, tests need real services, or every new feature edits the same function: those are the signals that one of these ideas will pay off.
        """),
        interview=[
            card("What does 'favour composition over inheritance' mean in practice?",
                 "Build an object from parts it holds and delegates to, rather than inheriting behaviour from a parent. Parts can be swapped at runtime and combined freely, and the object exposes only what it chooses, while inheritance couples the child to every detail of the parent.",
                 twists=["You need a logger that writes to file, console or both, with or without timestamps. Why does an inheritance tree explode here, and what replaces it?"]),
            card("Explain SOLID briefly with Python examples.",
                 "Single responsibility: split an `Invoice` that also emails. Open/closed: add a payment class to a registry instead of another `elif`. Liskov: a subclass must work wherever its parent does. Interface segregation: small `Protocol`s. Dependency inversion: receive collaborators instead of constructing them.",
                 twists=["Which SOLID principle does `class Square(Rectangle)` usually break, and what goes wrong?",
                         "Which principle is violated by a function that must be edited every time a new file format is supported?"]),
            card("How do you implement a singleton in Python?",
                 "Usually you don't write a class for it: a module is imported once, so a module-level object is already shared. If you must use a class, return a cached instance from `__new__` (and remember `__init__` reruns) or expose a `functools.cache`-decorated getter.",
                 twists=["Your `__new__`-based `Config` singleton keeps losing its settings after a second `Config()` call. Why?"],
                 trap=True),
            card("What's the difference between the decorator pattern and Python decorators?",
                 "The decorator pattern wraps an object behind the same interface to add behaviour, like a caching store around a database store. Python's `@decorator` syntax wraps a function or class at definition time. Both add behaviour without changing the original.",
                 twists=["Is `@functools.lru_cache` an example of the decorator pattern, the `@` syntax, or both?"]),
            card("What is monkey patching and when is it acceptable?",
                 "Replacing a module or class attribute at runtime, such as `module.func = fake`. It's acceptable in tests through `unittest.mock.patch` or `monkeypatch`, which restore the original. In production it affects every caller and breaks silently on upgrades.",
                 twists=["Your test patches `payments.gateway.charge`, but the code under test did `from payments.gateway import charge`. Why does the real function still run?"],
                 trap=True),
            card("What is dependency injection and why does it help testing?",
                 "Passing an object's collaborators in (usually through `__init__`) instead of creating them inside. Tests can then pass fakes, such as an SMS client that records messages, with no patching.",
                 twists=["Do you need a DI framework in Python? What's the simplest form of DI?"]),
        ],
        checks=[
            predict("""
                class Config:
                    _instance = None
                    def __new__(cls):
                        if cls._instance is None:
                            cls._instance = super().__new__(cls)
                        return cls._instance
                    def __init__(self):
                        self.settings = {}
                a = Config()
                a.settings["debug"] = True
                b = Config()
                print(a is b, a.settings)
            """, ["True {'debug': True}", "False {'debug': True}", "True {}", "False {}"], 2,
                "`__new__` returns the same object, but Python still calls `__init__` on it for every `Config()`, which replaces `settings` with a fresh empty dict."),
            predict("""
                def by_name(item):
                    return item[0]
                def by_price(item):
                    return item[1]
                class Catalog:
                    def __init__(self, items, sort_key=by_name):
                        self.items, self.sort_key = items, sort_key
                    def listing(self):
                        return [n for n, _ in sorted(self.items, key=self.sort_key)]
                items = [("pen", 20), ("bag", 900), ("ink", 45)]
                print(Catalog(items).listing(), Catalog(items, by_price).listing())
            """, ["['bag', 'ink', 'pen'] ['pen', 'ink', 'bag']", "['pen', 'bag', 'ink'] ['pen', 'ink', 'bag']",
                  "['bag', 'ink', 'pen'] ['bag', 'ink', 'pen']", "Error: TypeError"], 0,
                "The sorting rule is a strategy passed in as a plain function. The default sorts by name; passing `by_price` changes the behaviour without touching `Catalog`."),
            fill(
                "An OTP service gets its SMS sender injected so tests never send real messages. Fill the blank so this prints `1 98xxxx1234`.",
                """
                class FakeSms:
                    def __init__(self):
                        self.sent = []
                    def send(self, to, text):
                        self.sent.append((to, text))
                class OtpService:
                    def __init__(self, sms):
                        self.sms = sms
                    def request(self, phone):
                        self.sms.send(phone, "Your OTP is 4821")
                fake = FakeSms()
                svc = OtpService(____)
                svc.request("98xxxx1234")
                print(len(fake.sent), fake.sent[0][0])
                """,
                ["FakeSms()", "fake", "FakeSms", "fake.send"], 1,
                "The test must inject the same fake it later inspects. `FakeSms()` injects a different object, so `fake.sent` stays empty (IndexError); the bare class or the bound method doesn't have the right shape.",
                expect="1 98xxxx1234",
            ),
            order(
                "Arrange the lines to monkey patch `math.sqrt` safely for one check and always restore it. It should print `patched: 42` and then `3.0`.",
                ["import math",
                 "original = math.sqrt",
                 "math.sqrt = lambda x: 42",
                 "try:",
                 "    print(\"patched:\", math.sqrt(9))",
                 "finally:",
                 "    math.sqrt = original",
                 "print(math.sqrt(9))"],
                "Save the original before patching, patch, and restore in `finally` so even a failing check can't leak the fake into the rest of the program. `unittest.mock.patch` does exactly this for you.",
                expect="patched: 42\n3.0",
            ),
            scenario(
                "`ReadOnlyCart(Cart)` overrides `add()` to raise `PermissionError` for archived orders. `apply_shipping(cart)` accepts any `Cart` and calls `cart.add(shipping_fee)`, and now it crashes on archived orders. What's the design problem?",
                ["Missing `super().__init__()` in `ReadOnlyCart`",
                 "Liskov substitution is broken: a `ReadOnlyCart` can't stand in for a `Cart`. Make read-only carts a separate type (or have `Cart` expose a read-only view) instead of a subclass",
                 "`apply_shipping` should check `type(cart) == Cart` before adding",
                 "`PermissionError` is the wrong exception; raise `ValueError`"], 1,
                "Code written against `Cart` assumes `add` works. A subclass that refuses the parent's core operation isn't a true is-a. Type checks in every caller would only spread the problem."),
            review("An AI added retries to every HTTP call in the project with this helper module. What's the biggest problem?", """
                # utils/http.py
                import requests

                _original_get = requests.get

                def get_with_retry(url, **kwargs):
                    for _ in range(3):
                        try:
                            return _original_get(url, timeout=5, **kwargs)
                        except requests.ConnectionError:
                            pass
                    raise ConnectionError(url)

                requests.get = get_with_retry
            """, [
                "Line 4: `_original_get` ends up pointing at the patched function, so calls recurse forever",
                "Line 14: importing this module silently changes `requests.get` for every library in the process; export `get_with_retry` and call it explicitly",
                "Line 10: catching `ConnectionError` hides bugs; it must catch `Exception`",
                "Nothing is wrong",
            ], 1,
                "The global monkey patch changes behaviour for code that never asked for retries, and a caller passing its own `timeout` now gets a TypeError. `_original_get` was saved before the patch, so there's no recursion."),
            concept(
                "Which of these is the decorator *pattern*, rather than just Python's `@decorator` syntax?",
                ["`@staticmethod` placed above a method",
                 "`CachedStore(DbStore())`, where `CachedStore` has the same `get()`/`put()` interface, answers from a cache and delegates misses to the store it wraps",
                 "A subclass that overrides `get()` and calls `super().get()`",
                 "A module-level function registered in a dict by name"], 1,
                "The pattern wraps an object at runtime behind the same interface. `@staticmethod` is the syntax applied to a function, a subclass is inheritance, and a dict of functions is a factory or strategy registry."),
        ],
        hook=hook(
            picture="A well-designed kitchen has appliances plugged into standard sockets. You can swap the toaster without rewiring the house, the mixer doesn't care which power company supplies it, and a travel adapter lets a foreign plug fit. Inheritance is like welding the toaster into the wall: it works until the day you want a different one.",
            remember="Build from parts you pass in, keep each part to one job, and inherit only for a true is-a.",
        ),
        skill="pyi-oop-deeper",
        docs="https://docs.python.org/3/library/unittest.mock.html#where-to-patch",
    ),
]

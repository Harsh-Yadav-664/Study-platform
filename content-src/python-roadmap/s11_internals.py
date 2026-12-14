from lib import card, concept, md, predict, review, topic

STAGE = {"no": 11, "id": "internals", "title": "Internals and mastery", "goal": "Understand what Python does under the hood."}

TOPICS = [
    # ------------------------------------------------------------------ object model
    topic(
        "adv-object-model", "Everything is an object: types, attribute lookup and the data model", "mastery", 2, 5, 25,
        covers=[
            "Identity, type and value of every object",
            "Classes, functions and modules are objects too",
            "type() vs isinstance()",
            "type(type) is type; object is the root of inheritance",
            "Instance and class __dict__",
            "The full attribute lookup order for obj.attr",
            "Special methods are looked up on the type, not the instance",
            "Truthiness, iteration and membership fallbacks (__bool__/__len__, __iter__/__getitem__, __contains__)",
            "__repr__ vs __str__, __call__",
            "__eq__ without __hash__ makes objects unhashable",
            "Binary operators, NotImplemented and reflected methods like __radd__",
            "is vs ==",
        ],
        brief=md("""
            - Every value is an object with an **identity** (`id(x)`), a **type** and a value. Classes, functions and modules are objects too.
            - `type(x)` is the exact class; `isinstance(x, C)` also accepts subclasses, so prefer it.
            - `type(type) is type`, `type` subclasses `object`, and every class is an instance of `type`.
            - Attributes live in `obj.__dict__` and `Cls.__dict__`. `obj.attr` checks data descriptors on the class (like `property`), then the instance dict, then class attributes along the MRO, then `__getattr__`.
            - Special methods are looked up on the type: `len(x)` runs `type(x).__len__(x)`, so patching `x.__len__` does nothing.
            - Fallbacks: `bool()` tries `__bool__` then `__len__`; iteration and `in` fall back to `__getitem__(0, 1, ...)`.
            - `str()` falls back to `__repr__`; `__call__` makes instances callable.
            - `__add__` returns `NotImplemented` so Python can try the other side's `__radd__`.
            - `==` asks `__eq__`; `is` compares identity. Use `is` only for `None` and sentinels.
            - **Trap:** defining `__eq__` sets `__hash__ = None`, so instances can't go in sets or be dict keys.
        """),
        deep=md("""
            ### Three things every object has
            An object has an **identity** that never changes while it lives (`id(x)`, compared with `is`), a **type** that decides what it can do, and a **value**. A name is only a label pointing at an object. Classes are objects as well: you can pass `int` to a function, store it in a list or add attributes to your own classes at runtime.

            ### type and object
            Two roots hold the system together. `object` is the root of **inheritance**: every class subclasses it. `type` is the root of **instantiation**: every class is an instance of it. They point at each other, a loop wired into the interpreter:

            ```python
            print(type(42), type(int), type(type))   # <class 'int'> <class 'type'> <class 'type'>
            print(issubclass(type, object), isinstance(object, type))   # True True
            ```

            ### How obj.attr is found
            `obj.attr` calls `type(obj).__getattribute__(obj, "attr")`. The default version, `object.__getattribute__`, does this:

            1. Search the MRO of `type(obj)` for `attr`. If it's a **data descriptor** (defines `__set__` or `__delete__`, like `property`), call its `__get__` and stop.
            2. Otherwise look in `obj.__dict__`. Found: return it.
            3. Otherwise, if step 1 found something: a **non-data descriptor** (a plain function, `classmethod`) is bound through `__get__`; any other value is returned as is.
            4. Otherwise raise `AttributeError`, and if the class defines `__getattr__`, Python calls it as a last resort.

            Assignment is simpler: `obj.x = v` writes to `obj.__dict__` unless a data descriptor on the class intercepts it. That's why setting `obj.method = 1` shadows a method but `obj.prop = 1` hits the property.

            ### The data model
            Operators and built-ins call dunder methods, always looked up on the **type**, skipping the instance dict:

            ```python
            class Bag:
                def __init__(self, items): self.items = list(items)
                def __len__(self): return len(self.items)
                def __getitem__(self, i): return self.items[i]

            b = Bag("ab")
            print(len(b), bool(Bag("")), list(b), "a" in b)   # 2 False ['a', 'b'] True
            ```

            `Bag` defines no `__bool__`, `__iter__` or `__contains__`. `bool()` fell back to `__len__`, `list()` and `in` fell back to calling `__getitem__` with 0, 1, 2... until `IndexError`. Patching `b.__len__ = lambda: 9` changes nothing for `len(b)`, because lookup skips the instance. A proxy class with `__getattr__` hits the same wall: `len(proxy)` fails even though `proxy.__len__` works.

            `__repr__` is for developers (ideally valid code), `__str__` for users; `str()` falls back to `__repr__`, never the other way round. `__call__` turns instances into callables.

            ### Equality, hashing and operators
            `==` calls `__eq__`; `is` compares identity and can't be overridden. If you define `__eq__`, Python sets `__hash__` to `None`, because equal objects must have equal hashes and the default identity hash would break that. Define `__hash__` from the same immutable fields, or use `@dataclass(frozen=True)`.

            For `a + b`, Python calls `a.__add__(b)`. If that returns `NotImplemented` (a constant, not the `NotImplementedError` exception), it tries `b.__radd__(a)`, and raises `TypeError` only if both decline. Two details: the reflected method is skipped when both operands have the same type, and if `b`'s type is a subclass of `a`'s that overrides `__radd__`, it gets the first try.

            ```python
            class Money:
                def __init__(self, cents): self.cents = cents
                def __add__(self, other):
                    if not isinstance(other, Money):
                        return NotImplemented
                    return Money(self.cents + other.cents)
                def __radd__(self, other):
                    return self if other == 0 else NotImplemented   # lets sum() start from 0

            print(sum([Money(150), Money(250)]).cents)   # 400
            ```

            Use it when: building classes that should feel built-in (containers, numbers, proxies), or debugging why an attribute or operator behaves unexpectedly.
        """),
        interview=[
            card("What does `type(type)` return, and how can that be?",
                 "It returns `type` itself. `type` is an instance of itself and a subclass of `object`, while `object` is an instance of `type`. That loop can't be built in Python code; the interpreter wires it up at startup.",
                 twists=["Is `object` an instance of `type`, and is `type` a subclass of `object`? Can both be true at once?",
                         "What are `type(42)`, `type(int)` and `type(type(int))`?"],
                 trap=True),
            card("Walk through how Python resolves `obj.x`.",
                 "Data descriptors found on the class (via the MRO) win first. Then the instance `__dict__`. Then non-data descriptors (functions become bound methods) or plain class attributes. If all fail, `AttributeError`, and `__getattr__` runs if defined.",
                 twists=["Why does `obj.x = 5` hide a method named `x` but not a `property` named `x`?"]),
            card("Why does `len(obj)` ignore `obj.__len__ = lambda: 5`?",
                 "Implicit special-method lookup goes straight to `type(obj)` and skips the instance dict. It's faster and keeps things like `hash(SomeClass)` from picking up the instance-level `__hash__` meant for its instances.",
                 twists=["A `__getattr__` proxy forwards `proxy.__len__()` fine, but `len(proxy)` raises `TypeError`. Why?"]),
            card("What happens if a class defines `__eq__` but not `__hash__`?",
                 "Python sets `__hash__` to `None`, so instances are unhashable: they can't be set members or dict keys. Equal objects must hash equal, so define `__hash__` from the same immutable fields or use a frozen dataclass.",
                 twists=["Two objects compare equal yet show up as two entries in a set. Which rule did the class break?"]),
            card("Why should `__add__` return `NotImplemented` instead of raising `TypeError`?",
                 "`NotImplemented` tells Python to try the other operand's reflected method (`__radd__`). Python raises `TypeError` itself if both sides decline. Raising early blocks other types from cooperating.",
                 twists=["`M.__add__` returns `NotImplemented` and `M` defines `__radd__`. Why does `M(1) + M(2)` still raise `TypeError`?",
                         "What's the difference between `NotImplemented` and `NotImplementedError`?"]),
        ],
        checks=[
            predict("""
                print(type(type), type(object))
                print(isinstance(type, object), isinstance(object, type))
            """, ["<class 'type'> <class 'type'>\nTrue True", "<class 'type'> <class 'object'>\nTrue False",
                  "<class 'object'> <class 'type'>\nFalse True", "<class 'type'> <class 'type'>\nTrue False"], 0,
                    "`type` is its own type and `object`'s type. `type` subclasses `object`, so it's an instance of `object`; `object` is an instance of `type`."),
            predict("""
                class A:
                    def __len__(self):
                        return 1

                a = A()
                a.__len__ = lambda: 5
                print(len(a), a.__len__())
            """, ["1 5", "5 5", "1 1", "Error: TypeError"], 0,
                    "`len()` looks `__len__` up on the type and skips the instance dict. Explicit `a.__len__()` is a normal attribute lookup, which finds the instance's lambda."),
            predict("""
                class M:
                    def __add__(self, other):
                        return NotImplemented
                    def __radd__(self, other):
                        return "radd"

                print(1 + M())
                print(M() + M())
            """, ["radd\nError: TypeError", "radd\nradd", "Error: TypeError", "radd\nNone"], 0,
                    "`int.__add__` returns `NotImplemented`, so `M.__radd__` runs. With two `M` operands the reflected method is never tried, so Python raises `TypeError`."),
            review("An AI wrote this to track visited grid points. What's wrong?",
                   """
                   class Point:
                       def __init__(self, x, y):
                           self.x, self.y = x, y

                       def __eq__(self, other):
                           return (self.x, self.y) == (other.x, other.y)

                   visited = {Point(0, 0)}
                   """,
                   ["Line 8: `Point` is unhashable because defining `__eq__` set `__hash__` to None",
                    "Line 6: tuples can't be compared with `==`",
                    "Line 3: tuple unpacking can't assign attributes",
                    "Nothing is wrong"], 0,
                   "Defining `__eq__` without `__hash__` makes the class unhashable, so building the set raises `TypeError`. Add `__hash__` returning `hash((self.x, self.y))` or use `@dataclass(frozen=True)`."),
        ],
        docs="https://docs.python.org/3/reference/datamodel.html",
    ),

    # ------------------------------------------------------------------ descriptors
    topic(
        "adv-descriptors", "Descriptors, __getattr__ and __getattribute__", "mastery", 1, 5, 25,
        covers=[
            "Descriptor protocol: __get__, __set__, __delete__",
            "__set_name__ tells a descriptor its attribute name",
            "Data vs non-data descriptors and their precedence over the instance dict",
            "Functions are non-data descriptors: how methods get bound",
            "property, classmethod and staticmethod are descriptors",
            "A reusable validated field, storing data per instance",
            "functools.cached_property as a non-data descriptor",
            "__getattribute__ runs on every access, __getattr__ only on a miss",
            "Avoiding recursion with object.__getattribute__ and super().__setattr__",
            "__setattr__ and __delattr__ hooks",
            "An AttributeError inside a property falls through to __getattr__",
            "Module-level __getattr__ (PEP 562)",
        ],
        brief=md("""
            - A **descriptor** is a class attribute whose type defines `__get__`, `__set__` or `__delete__`. `__set_name__(owner, name)` tells it its attribute name.
            - **Data descriptor** (has `__set__` or `__delete__`) beats the instance `__dict__`; a **non-data** one (only `__get__`) loses to it.
            - Functions are non-data descriptors: `obj.f` calls `f.__get__(obj, type(obj))` and gets a fresh bound method.
            - `property`, `classmethod`, `staticmethod` and `__slots__` members are descriptors. `cached_property` is non-data: it saves the result in the instance dict.
            - One descriptor serves every instance, so store values on the instance, not on the descriptor.
            - `__getattribute__` runs on **every** read; `__getattr__` only after normal lookup raises `AttributeError`. `__setattr__`/`__delattr__` intercept every write and delete.
            - Inside these hooks use `object.__getattribute__(self, name)` and `super().__setattr__(name, value)`, or you recurse forever.
            - A module can define `__getattr__(name)` for lazy or deprecated names.
            - **Trap:** an `AttributeError` inside a property getter is swallowed and `__getattr__` runs instead, hiding the bug.
        """),
        deep=md("""
            ### The protocol
            A descriptor lives on a **class** and controls access to one attribute name:

            - `__get__(self, obj, owner)`: called on read. `obj` is `None` when accessed on the class itself.
            - `__set__(self, obj, value)` and `__delete__(self, obj)`: called on write and `del`.
            - `__set_name__(self, owner, name)`: called once when the class is created.

            Having `__set__` or `__delete__` makes it a **data descriptor**, which takes priority over the instance `__dict__`. With only `__get__` it's **non-data**, and an instance value of the same name shadows it. A `property` without a setter is still a data descriptor (its `__set__` raises `AttributeError`), which is why you can't shadow it.

            ### A validated field
            ```python
            class Positive:
                def __set_name__(self, owner, name):
                    self.name = name
                    self.private = "_" + name
                def __get__(self, obj, owner=None):
                    if obj is None:
                        return self                  # Order.qty returns the descriptor
                    return getattr(obj, self.private)
                def __set__(self, obj, value):
                    if value <= 0:
                        raise ValueError(f"{self.name} must be > 0")
                    setattr(obj, self.private, value)

            class Order:
                qty = Positive()
                price = Positive()
                def __init__(self, qty, price):
                    self.qty, self.price = qty, price   # goes through __set__

            o = Order(2, 9.5)
            o.qty = 0          # ValueError: qty must be > 0
            ```

            One `Positive` object serves every `Order`, so the value must live on the instance. Storing it as `self.value` on the descriptor would make all orders share one quantity. ORM columns, `dataclasses` fields with defaults and `__slots__` entries all use this machinery.

            ### Methods are descriptors
            Functions define `__get__`, so `o.method` returns `Order.method.__get__(o, Order)`, a **bound method** wrapping the function and `o`. A new one is built on each access, so `o.method is o.method` is `False`. `staticmethod.__get__` returns the plain function; `classmethod.__get__` binds the class instead of the instance.

            `functools.cached_property` has only `__get__`. On first access it computes the value and writes it into `obj.__dict__`; afterwards the instance dict wins and the descriptor never runs again. It needs a `__dict__`, so it fails on classes with `__slots__` that lack one. Delete the attribute to force a recompute.

            ### __getattribute__ vs __getattr__
            `__getattribute__` intercepts every attribute read, including methods and `__dict__` itself. `__getattr__` is only a fallback after normal lookup fails. Most code wants `__getattr__`:

            ```python
            class Proxy:
                def __init__(self, target):
                    self._target = target
                def __getattr__(self, name):        # only for names Proxy lacks
                    return getattr(self._target, name)

            p = Proxy([3, 1])
            p.append(2)
            print(p._target)     # [3, 1, 2]
            ```

            Recursion is the classic failure. Inside `__getattribute__`, `self.anything` calls `__getattribute__` again; use `object.__getattribute__(self, name)` or `super().__getattribute__(name)`. Inside `__setattr__`, `self.x = v` re-enters `__setattr__`; use `super().__setattr__("x", v)`. The proxy above also recurses forever under `copy.copy` or `pickle`: they create the object without `__init__`, `_target` is missing, so `self._target` inside `__getattr__` calls `__getattr__("_target")` again. Guard with `if name.startswith("_"): raise AttributeError(name)`.

            ### Swallowed errors
            If a property getter accidentally raises `AttributeError` (a typo like `self.prces`), Python treats the property as missing and calls `__getattr__("total")`. A permissive `__getattr__` then returns a default and the typo vanishes. Keep `__getattr__` strict and raise `AttributeError` for names you don't handle.

            ### Module __getattr__
            Since Python 3.7 (PEP 562) a module can define `__getattr__(name)` and `__dir__()`. Use it to warn on deprecated names or to import heavy submodules lazily.

            Use it when: you need the same validation or computed behaviour on many attributes (descriptor), or you're wrapping another object (`__getattr__`). Reach for `__getattribute__` only for tracing or strict access control.
        """),
        interview=[
            card("What's the difference between a data and a non-data descriptor?",
                 "A data descriptor defines `__set__` or `__delete__` and takes priority over the instance `__dict__`. A non-data descriptor defines only `__get__`, so an instance attribute with the same name shadows it. Functions and `cached_property` are non-data; `property` is data.",
                 twists=["Why can you overwrite a method on one instance but not a `property`, even one with no setter?"]),
            card("How does `obj.method` become a bound method?",
                 "Functions are non-data descriptors. Attribute lookup finds the function on the class and calls `function.__get__(obj, type(obj))`, which returns a bound method holding both the function and `obj`, so the call passes `obj` as `self`.",
                 twists=["Why is `obj.f is obj.f` `False` while `obj.f == obj.f` is `True`?",
                         "What does `Cls.f.__get__(obj)` return, and how does it compare to `obj.f`?"],
                 trap=True),
            card("What's the difference between `__getattr__` and `__getattribute__`?",
                 "`__getattribute__` runs on every attribute access. `__getattr__` runs only when normal lookup raises `AttributeError`. If the name exists on the instance or class, or a custom `__getattribute__` returns a value or raises something other than `AttributeError`, `__getattr__` is never reached.",
                 twists=["Why can a class define `__getattr__` but still never reach it for a name you're sure is 'missing'?"]),
            card("How do you avoid infinite recursion in `__getattribute__` and `__setattr__`?",
                 "Never use `self.attr` inside them. Read through `object.__getattribute__(self, name)` or `super().__getattribute__(name)`, and write through `super().__setattr__(name, value)`.",
                 twists=["A forwarding proxy with `__getattr__` crashes with `RecursionError` only after `copy.copy(proxy)`. Why?"]),
            card("A property's getter has a typo and the class also defines `__getattr__`. What happens?",
                 "The typo raises `AttributeError` inside the getter. Python takes that as 'attribute not found' and calls `__getattr__` with the property's name, so a lenient `__getattr__` returns a default and the bug disappears silently.",
                 twists=["`obj.total` is a property that never returns `None`, yet you get `None`. What's the likely cause?"],
                 trap=True),
        ],
        checks=[
            predict("""
                class NonData:
                    def __get__(self, obj, owner):
                        return "descriptor"

                class Data(NonData):
                    def __set__(self, obj, value):
                        raise AttributeError("read-only")

                class C:
                    a = NonData()
                    b = Data()

                c = C()
                c.__dict__["a"] = "instance"
                c.__dict__["b"] = "instance"
                print(c.a, c.b)
            """, ["instance descriptor", "descriptor descriptor", "instance instance", "descriptor instance"], 0,
                    "The instance dict beats a non-data descriptor, but a data descriptor beats the instance dict."),
            predict("""
                class C:
                    x = 1
                    def f(self):
                        pass
                    def __getattr__(self, name):
                        return f"missing {name}"

                c = C()
                print(c.x, c.y, c.f is c.f)
            """, ["1 missing y False", "missing x missing y False", "1 missing y True", "1 Error: AttributeError"], 0,
                    "`__getattr__` only runs for `y`, which normal lookup can't find. Each `c.f` builds a new bound method, so `is` is `False`."),
            predict("""
                class Cart:
                    @property
                    def total(self):
                        return self.prices_sum      # typo: no such attribute
                    def __getattr__(self, name):
                        return 0

                print(Cart().total)
            """, ["0", "Error: AttributeError", "None", "Error: RecursionError"], 0,
                    "The `AttributeError` from the typo makes Python fall back to `__getattr__('total')`, which returns 0. The bug is hidden."),
            review("An AI wrote this to log every attribute read. What's wrong?",
                   """
                   class Logged:
                       def __init__(self, **fields):
                           self.__dict__.update(fields)

                       def __getattribute__(self, name):
                           print("get", name)
                           return self.__dict__[name]
                   """,
                   ["Line 7: `self.__dict__` calls `__getattribute__` again, recursing until `RecursionError`",
                    "Line 3: `__dict__.update` bypasses `__init__`",
                    "Line 5: it should be named `__getattr__`",
                    "Nothing is wrong"], 0,
                   "Every attribute read, including `__dict__`, goes through `__getattribute__`. Use `object.__getattribute__(self, name)`, which also handles methods and descriptors."),
        ],
        docs="https://docs.python.org/3/howto/descriptor.html",
    ),

    # ------------------------------------------------------------------ metaclasses
    topic(
        "adv-metaclasses", "Metaclasses, __init_subclass__ and how classes are created", "mastery", 1, 5, 25,
        covers=[
            "Classes are objects created by a metaclass (type by default)",
            "type(name, bases, namespace) builds a class at runtime",
            "Steps of a class statement: pick metaclass, __prepare__, run body, call metaclass",
            "Hook order: body, metaclass __new__/__init__, __set_name__, __init_subclass__",
            "Writing a metaclass by subclassing type",
            "Metaclass __call__ controls instance creation (__new__ then __init__)",
            "Methods on a metaclass work on the class, not its instances",
            "__init_subclass__ and class keyword arguments",
            "Class decorators as the other lightweight option",
            "Metaclass conflicts with multiple bases",
            "Real metaclasses: ABCMeta and EnumType",
            "When a metaclass is overkill",
        ],
        brief=md("""
            - A **metaclass** is the class of a class. The default is `type`. Write one by subclassing `type` and overriding `__new__` or `__init__`.
            - `type("P", (Base,), {"x": 1})` builds a class at runtime, like a `class` statement.
            - A `class` statement picks the metaclass, gets a namespace from `__prepare__`, runs the body in it, then calls `meta(name, bases, ns)`. During that, `__set_name__` runs on attributes, then the parent's `__init_subclass__`.
            - `Cls()` calls `type(Cls).__call__`, which runs `__new__` then `__init__`. Override it for singletons or caching.
            - Metaclass methods work on the class, not instances: `EnumType` gives `len(Color)` and `Color["RED"]`; `ABCMeta` powers abstract classes and `register()`.
            - `__init_subclass__(cls, **kw)` runs for each subclass and receives class keywords (`class A(Base, tag="a")`). With **class decorators**, it covers registries and validation.
            - Bases with unrelated metaclasses raise a **metaclass conflict**.
            - **Trap:** using a metaclass where `__init_subclass__` or a decorator would do. Metaclasses don't compose well.
        """),
        deep=md("""
            ### Classes are made at runtime
            A `class` statement is executable code that builds an object. These two are equivalent:

            ```python
            class Point:
                x = 1
                def show(self): return self.x * 10

            Point = type("Point", (), {"x": 1, "show": lambda self: self.x * 10})
            ```

            The class that builds classes is the **metaclass**. For ordinary classes it's `type`; `type(Point)` returns it.

            ### What a class statement does
            1. Evaluate the bases and keywords.
            2. Pick the metaclass: `metaclass=` if given, else the most derived `type()` of the bases.
            3. Call `meta.__prepare__(name, bases, **kw)` to get the namespace (a plain dict by default).
            4. Execute the body inside that namespace. Every `def` and assignment becomes a key.
            5. Call `meta(name, bases, namespace, **kw)`: `meta.__new__` builds the class, `meta.__init__` initializes it. Inside `type.__new__`, each attribute's `__set_name__` is called, then the parent's `__init_subclass__`.
            6. Apply class decorators and bind the name.

            Creating an instance is a call on the class, so it goes through the **metaclass's** `__call__`, which runs `cls.__new__` and then, if that returned an instance of `cls`, `__init__`.

            ```python
            class Meta(type):
                def __new__(mcls, name, bases, ns):
                    print("meta new", name)
                    return super().__new__(mcls, name, bases, ns)
                def __call__(cls, *args):
                    print("meta call")
                    return super().__call__(*args)

            class A(metaclass=Meta):
                print("body")
                def __init__(self): print("init")

            A()
            # body / meta new A / meta call / init
            ```

            ### Prefer __init_subclass__
            Most metaclasses in the wild either register subclasses or validate them. `__init_subclass__` (an implicit classmethod on the parent) does both with plain inheritance:

            ```python
            class Exporter:
                formats = {}
                def __init_subclass__(cls, fmt, **kw):
                    super().__init_subclass__(**kw)
                    if "export" not in cls.__dict__:
                        raise TypeError(f"{cls.__name__} must define export()")
                    Exporter.formats[fmt] = cls

            class CsvExporter(Exporter, fmt="csv"):
                def export(self, rows): ...

            print(Exporter.formats)   # {'csv': <class '__main__.CsvExporter'>}
            ```

            Keywords in the class line (`fmt="csv"`) are passed to the hook. Always forward `**kw` to `super()`: `object.__init_subclass__` rejects leftovers with `TypeError`, which catches typos. The hook runs for subclasses, not for the class that defines it.

            A **class decorator** is the other light tool. It receives the finished class and can modify or register it, but it isn't inherited.

            ### When a metaclass is the right tool
            - You need to control the namespace before the body runs (`__prepare__`), like `Enum` rejecting duplicate member names.
            - You want behaviour on the class object itself: `Enum`'s metaclass `EnumType` defines `__iter__`, `__len__` and `__getitem__`, so `list(Color)` and `Color["RED"]` work. Those methods aren't visible on members.
            - You need to change how instances are created (`__call__`), like caching or singletons.

            `ABCMeta` is the other one you meet daily: its `register()` and `__subclasshook__` support make `isinstance(x, Iterable)` work for classes that never inherited from it.

            ### Metaclass conflicts
            A class has exactly one metaclass, and it must be a subclass of every base's metaclass. If `A` uses `M1` and `B` uses `M2` and neither derives from the other, `class C(A, B)` raises `TypeError: metaclass conflict`. The fix is a combined `class M3(M1, M2)`, which is why libraries avoid custom metaclasses when they can.

            Use it when: building frameworks (ORMs, plugin systems, enums, validation layers). In application code, `__init_subclass__`, decorators or dataclasses almost always win.
        """),
        interview=[
            card("What is a metaclass?",
                 "The class of a class. Calling a metaclass creates a class, just as calling a class creates an instance. The default is `type`; a custom one subclasses `type` and overrides `__new__`, `__init__`, `__prepare__` or `__call__`.",
                 twists=["If every class is an instance of `type`, what is `type` an instance of?",
                         "You never wrote `metaclass=`, yet `type(MyModel)` is `ABCMeta`. How?"]),
            card("Walk through what Python does when it executes a `class` statement.",
                 "It evaluates the bases, picks the metaclass, calls `__prepare__` for a namespace, executes the body in it, then calls the metaclass with name, bases and namespace. During creation `__set_name__` runs on attributes, then the parent's `__init_subclass__`; decorators come last.",
                 twists=["Order these: class body, metaclass `__new__`, `__set_name__`, parent's `__init_subclass__`, class decorator."]),
            card("What does `__init_subclass__` give you, and why is it usually preferred over a metaclass?",
                 "A hook on the parent that runs for each new subclass and receives class keywords. It handles registries and validation through normal inheritance, so it composes with other bases instead of risking metaclass conflicts.",
                 twists=["In `class A(Base, tag='x')`, how does `tag` reach your code, and what happens to a misspelled keyword?"]),
            card("How does a metaclass's `__call__` relate to the class's `__new__` and `__init__`?",
                 "`Cls(...)` is `type(Cls).__call__(Cls, ...)`. The default `type.__call__` runs `Cls.__new__`, then `__init__` if the result is an instance of `Cls`. Overriding the metaclass `__call__` lets you skip both, for example to return a cached instance.",
                 twists=["`__new__` returns an object of a different class. Does `__init__` still run?"]),
            card("What is a metaclass conflict and how do you fix it?",
                 "A class's metaclass must derive from all of its bases' metaclasses. Combining bases with unrelated metaclasses raises `TypeError`. Fix it by defining a metaclass that inherits from both, or avoid custom metaclasses.",
                 twists=[]),
        ],
        checks=[
            predict("""
                class Base:
                    registry = []
                    def __init_subclass__(cls, tag="none", **kw):
                        super().__init_subclass__(**kw)
                        Base.registry.append((cls.__name__, tag))

                class A(Base, tag="a"):
                    pass

                class B(A):
                    pass

                print(Base.registry)
            """, ["[('A', 'a'), ('B', 'none')]", "[('A', 'a'), ('B', 'a')]", "[('Base', 'none'), ('A', 'a'), ('B', 'none')]", "[('A', 'a')]"], 0,
                    "The hook runs for every subclass, including grandchildren, but not for `Base` itself. Class keywords aren't inherited, so `B` gets the default."),
            predict("""
                Point = type("Point", (), {"x": 1, "show": lambda self: self.x * 10})
                p = Point()
                print(type(p).__name__, p.show(), type(Point).__name__)
            """, ["Point 10 type", "Point 10 Point", "type 10 type", "Error: TypeError"], 0,
                    "Three-argument `type()` builds a class like a `class` statement. Its instances are `Point`s and the class itself is an instance of `type`."),
            predict("""
                class Meta(type):
                    def __new__(mcls, name, bases, ns):
                        print("meta new", name)
                        return super().__new__(mcls, name, bases, ns)
                    def __call__(cls, *args):
                        print("meta call")
                        return super().__call__(*args)

                class A(metaclass=Meta):
                    print("body")
                    def __init__(self):
                        print("init")

                A()
            """, ["body\nmeta new A\nmeta call\ninit", "meta new A\nbody\nmeta call\ninit",
                  "body\nmeta new A\ninit", "meta call\nmeta new A\nbody\ninit"], 0,
                    "The body runs first to fill the namespace, then the metaclass builds the class. `A()` goes through the metaclass `__call__`, which runs `__init__`."),
            review("An AI wrote this singleton metaclass. What's wrong?",
                   """
                   class Singleton(type):
                       _instance = None

                       def __call__(cls, *args, **kwargs):
                           if cls._instance is None:
                               cls._instance = super().__call__(*args, **kwargs)
                           return cls._instance

                   class Config(metaclass=Singleton): ...
                   class DevConfig(Config): ...
                   """,
                   ["Line 5: once `Config()` exists, `DevConfig()` finds `Config._instance` by inheritance and returns the parent's object",
                    "Line 2: `_instance` is shared by every class using the metaclass, so `Config` and unrelated classes collide",
                    "Line 6: `super().__call__` recurses forever",
                    "Nothing is wrong"], 0,
                   "Line 6 stores `_instance` on each class, so unrelated classes are fine, but attribute lookup on `DevConfig` walks up to `Config`. Key a dict by class instead: `if cls not in instances: instances[cls] = ...`."),
        ],
        docs="https://docs.python.org/3/reference/datamodel.html#metaclasses",
    ),

    # ------------------------------------------------------------------ memory
    topic(
        "adv-memory", "Memory: reference counting, garbage collection and weakref", "interview", 2, 5, 22,
        covers=[
            "Names are references; objects live on the heap",
            "Reference counting frees objects the moment the count hits zero",
            "del removes a name, not an object",
            "sys.getrefcount and immortal objects (3.12+)",
            "Reference cycles and the cyclic garbage collector",
            "Generations and thresholds; incremental GC in 3.14",
            "gc.collect, gc.disable, gc.freeze",
            "__del__: timing, cycles and why to prefer context managers",
            "weakref.ref, WeakValueDictionary, WeakKeyDictionary, WeakSet, finalize",
            "Which objects can't be weakly referenced (__slots__ needs __weakref__)",
            "Small int caching and interning: why `is` on values is unreliable",
            "How real Python programs leak memory",
            "sys.getsizeof is shallow; tracemalloc for finding leaks",
            "pymalloc keeps freed memory for reuse",
        ],
        brief=md("""
            - Variables are references to heap objects. CPython keeps a **reference count** and frees an object the moment it hits 0.
            - `del x` removes the name, not the object. `sys.getrefcount` reads one high, and since 3.12 **immortal** objects (`None`, small ints) have fixed counts: never build logic on it.
            - Cycles never reach 0, so a **cyclic GC** finds unreachable groups. It's generational (incremental since 3.14). `gc.collect()` forces a pass, `gc.disable()` stops only the cycle collector, `gc.freeze()` helps before `fork`.
            - `__del__` may run late, or never at exit; use `with` or `weakref.finalize`.
            - **Weak references** don't keep objects alive: `weakref.ref(obj)()` gives the object or `None`. `WeakValueDictionary`, `WeakKeyDictionary` and `WeakSet` build leak-free caches.
            - Plain `int`, `str`, `tuple`, `list`, `dict` can't be weakly referenced; `__slots__` classes need `"__weakref__"`.
            - Ints -5 to 256 are cached, so `is` on numbers is unreliable. Use `==`.
            - Leaks are reachable objects: growing caches, `lru_cache` on methods, stored tracebacks. Find them with `tracemalloc`. Memory kept in pymalloc pools for reuse isn't a leak.
            - **Trap:** `sys.getsizeof` is shallow: it ignores what a container holds.
        """),
        deep=md("""
            ### Reference counting
            Every CPython object carries a count of references to it: names, list slots, attributes, arguments on the stack. Binding a name increments it; rebinding, `del` or leaving a scope decrements it. At zero the object is freed **immediately**, which is why a file opened in a function and never closed usually gets closed at return in CPython. PyPy and other implementations don't promise this, so don't depend on it.

            `sys.getrefcount(x)` reports one more than you expect (its own argument). Since 3.12, `None`, `True`, small ints and some strings are **immortal** (PEP 683): their count is pinned to a huge value and never changes. Treat refcount numbers as a debugging aid, never as logic.

            ### Cycles and the garbage collector
            ```python
            import gc, weakref

            class Node: pass
            a, b = Node(), Node()
            a.other, b.other = b, a          # a -> b -> a
            r = weakref.ref(a)
            del a, b
            print(r() is None)               # False: the cycle keeps both alive
            gc.collect()
            print(r() is None)               # True
            ```

            The **cyclic GC** tracks container objects (lists, dicts, instances, closures). It subtracts references that come from inside the tracked set; anything left with no outside references is garbage. In 3.12 and 3.13 it's generational: new objects start in generation 0, which is scanned often, and survivors move to older, rarely scanned generations (`gc.get_threshold()` shows the triggers). 3.14 made the collector **incremental**, with young and old generations, so long pauses shrink. Either way the API is the same:

            - `gc.collect()` runs a full pass and returns how many unreachable objects it found.
            - `gc.disable()` turns off automatic cycle collection. Refcounting still frees acyclic objects.
            - `gc.freeze()` moves everything into a permanent generation, useful before `fork()` so children don't touch (and copy) the parent's pages.

            ### __del__
            `__del__` runs when the object is freed: at refcount zero, or when the GC breaks its cycle (allowed since 3.4, PEP 442). It may run late, in another thread, or not at all at interpreter exit, and exceptions inside it are printed and ignored. Use a context manager for deterministic cleanup and `weakref.finalize(obj, func, *args)` for a reliable "when this object dies" callback.

            ### Weak references
            A weak reference points at an object without counting toward its refcount:

            - `weakref.ref(obj)` returns a callable that gives the object back, or `None` once it's gone.
            - `WeakValueDictionary`: a cache whose entries vanish when nothing else uses the value.
            - `WeakKeyDictionary`: attach data to objects you don't own without keeping them alive.
            - `WeakSet`: track listeners or live instances.

            Built-in `int`, `str`, `tuple`, `list` and `dict` instances don't support weak references (subclasses of `list` and `dict` do). A class with `__slots__` needs `"__weakref__"` in its slots.

            ### How Python programs leak
            Garbage collection only frees unreachable objects. Real leaks are reachable objects nobody needs:

            - a module-level dict or list used as a cache that only grows
            - `@lru_cache` on a method: the cache lives on the class and keys include `self`, so every instance stays alive
            - callbacks or observers registered and never removed
            - saved exceptions: a traceback references every frame and their locals (this is why `except E as e` deletes `e` at the end of the block)

            To find them, compare `tracemalloc` snapshots taken before and after the suspect code, or inspect `gc.get_referrers(obj)`. Remember `sys.getsizeof` counts only the container itself: `sys.getsizeof([big_list])` is tiny.

            ### Identity quirks
            CPython caches ints from -5 to 256 and interns many strings, and the compiler shares equal constants within one code object. So `x is y` on numbers or strings can be `True` or `False` depending on how they were created. Use `is` for `None` and sentinels only.

            Freed small objects return to **pymalloc** pools for reuse, so a process's resident memory often doesn't drop after a big structure is deleted. That's reuse, not a leak.

            Use it when: debugging growing memory, building caches or observer lists (weakrefs), or answering "how does Python manage memory?"
        """),
        interview=[
            card("How does CPython manage memory?",
                 "Reference counting frees most objects the moment nothing refers to them. A cyclic garbage collector periodically finds groups of objects that only reference each other. Small objects come from the pymalloc allocator, which keeps freed blocks for reuse.",
                 twists=["If CPython has reference counting, why does it need a garbage collector at all?",
                         "Does `gc.disable()` stop Python from freeing memory?"]),
            card("What does `del x` actually do?",
                 "It unbinds the name `x` and decrements the object's refcount. The object is freed only when the count reaches zero; `del` never calls `__del__` directly.",
                 twists=["You run `del obj` but `obj.__del__` never prints. Give two possible reasons."],
                 trap=True),
            card("What is a weak reference and when would you use one?",
                 "A reference that doesn't keep the object alive; calling it returns the object or `None`. Use it for caches (`WeakValueDictionary`), attaching metadata to objects you don't own (`WeakKeyDictionary`) and observer lists, so those structures don't cause leaks.",
                 twists=["Why does `weakref.ref([1, 2])` raise `TypeError`?",
                         "How would you build a cache that never keeps its objects alive?"]),
            card("Can a garbage-collected Python program leak memory?",
                 "Yes. The GC frees unreachable objects only, so anything still referenced stays: ever-growing caches, `lru_cache` on methods, unremoved callbacks, saved tracebacks. Find them with `tracemalloc` snapshot diffs.",
                 twists=["Why does putting `@lru_cache` on an instance method keep every instance alive?"]),
            card("Why is `a is b` `True` for 256 but not reliably for 257?",
                 "CPython pre-creates ints from -5 to 256, so every 256 is the same object. Larger ints may or may not be shared, depending on whether they came from the same compiled constant. It's an implementation detail; compare values with `==`.",
                 twists=["`x = 1000; y = 1000; print(x is y)` prints `True` in a script but `False` when typed line by line in the REPL. Why?"],
                 trap=True),
        ],
        checks=[
            predict("""
                import weakref

                class Node:
                    pass

                n = Node()
                r = weakref.ref(n)
                print(r() is n)
                del n
                print(r())
            """, ["True\nNone", "True\n<__main__.Node object>", "False\nNone", "Error: TypeError"], 0,
                    "The weak reference doesn't count. After `del n` the refcount hits zero, CPython frees the object immediately and the weakref returns `None`."),
            predict("""
                import gc, weakref
                gc.disable()

                class Node:
                    pass

                a, b = Node(), Node()
                a.other, b.other = b, a
                r = weakref.ref(a)
                del a, b
                print(r() is None)
                gc.collect()
                print(r() is None)
                gc.enable()
            """, ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
                    "The cycle keeps both refcounts above zero, so `del` frees nothing. The cyclic collector finds the unreachable pair and frees it."),
            predict("""
                import sys
                inner = [0] * 1000
                print(sys.getsizeof([inner]) < sys.getsizeof(inner))
            """, ["True", "False", "Error: TypeError"], 0,
                    "`getsizeof` measures only the outer list: one pointer slot versus a thousand. It never follows references."),
            review("An AI added caching to speed up reports. What's wrong?",
                   """
                   from functools import lru_cache

                   class Report:
                       def __init__(self, rows):
                           self.rows = rows

                       @lru_cache(maxsize=None)
                       def total(self):
                           return sum(r["amount"] for r in self.rows)
                   """,
                   ["Line 7: the class-level cache keys on `self`, so every `Report` and its rows stay alive forever",
                    "Line 9: a generator inside `sum` leaks memory",
                    "Line 7: `lru_cache` can't decorate methods",
                    "Nothing is wrong"], 0,
                   "The cache belongs to the function on the class and holds strong references to each `self`. Use `functools.cached_property` to store the result on the instance instead."),
        ],
        docs="https://docs.python.org/3/library/gc.html",
    ),

    # ------------------------------------------------------------------ pattern matching
    topic(
        "adv-pattern-matching", "Structural pattern matching with match", "interview", 1, 4, 20,
        covers=[
            "match/case syntax (3.10+) and soft keywords",
            "First matching case wins; no fall-through; no error if nothing matches",
            "Literal patterns and the wildcard _",
            "Capture patterns vs value patterns: bare names capture, dotted names compare",
            "OR patterns with | and as-patterns",
            "Guards with if",
            "Sequence patterns, *rest, and why str/bytes don't match them",
            "Mapping patterns: extra keys allowed, **rest",
            "Class patterns: keyword sub-patterns, __match_args__ for positional ones",
            "Built-in type patterns like int(x) and str()",
            "Dataclasses generate __match_args__",
            "When match beats if/elif or a dict dispatch",
        ],
        brief=md("""
            - `match subject:` with `case pattern:` blocks (3.10+; `match`/`case` are soft keywords). The first matching case runs; no fall-through, no error if none match.
            - Literals compare by value: `case 0:`, `case "quit":`. `case _:` matches anything.
            - A **bare name captures**: `case x:` matches everything and binds `x`. Compare to constants with dotted names: `case Color.RED:`.
            - `case "y" | "yes":` is an OR pattern; `as` binds a matched part; `case n if n < 0:` adds a guard.
            - `case [first, *rest]:` matches lists and tuples, never `str` or `bytes`.
            - `case {"type": "click", "x": x}:` matches dicts with **at least** those keys; `**rest` captures the others.
            - `case Point(x=0, y=y):` checks `isinstance`, then attributes. Positional `Point(0, y)` needs `__match_args__`, which dataclasses generate. `case int(n):` matches and binds a whole int.
            - Use `match` for branching on data shape; a dict is better for plain value-to-action lookups.
            - **Trap:** with `RED = "red"` defined, `case RED:` captures the subject and overwrites `RED`.
        """),
        deep=md("""
            ### More than a switch
            `match` checks the **shape** of a value and pulls parts out in one step. Cases are tried top to bottom; the first match runs and the statement ends. If nothing matches, nothing happens. `match` and `case` are soft keywords, so they still work as variable names elsewhere.

            ### Pattern kinds
            ```python
            def describe(cmd):
                match cmd.split():
                    case []:
                        return "empty"
                    case ["quit" | "exit"]:
                        return "bye"
                    case ["go", ("north" | "south") as d]:
                        return f"going {d}"
                    case ["drop", *items] if items:
                        return f"dropping {len(items)}"
                    case [verb, *_]:
                        return f"unknown verb {verb}"

            print(describe("go north"), describe("drop key map"))   # going north dropping 2
            ```

            - **Literal**: numbers, strings, `None`, `True`, `False`. `None` and booleans compare with `is`, others with `==`.
            - **Capture**: a bare name binds whatever is there. `_` matches without binding.
            - **Value**: a dotted name (`Color.RED`, `http.HTTPStatus.OK`) is looked up and compared with `==`.
            - **OR** `p1 | p2`: each alternative must bind the same names.
            - **as**: `pattern as name` binds the matched piece.
            - **Guard** `if cond`: checked after the pattern matches and binds; if false, the next case is tried.

            ### Sequences and mappings
            Sequence patterns match any `collections.abc.Sequence` (list, tuple, range, deque) **except** `str`, `bytes` and `bytearray`. They never match iterators or generators, because those can't be measured without being consumed. `[a, b]` requires exactly two items, `[a, *rest]` at least one. List and tuple syntax in patterns mean the same thing.

            Mapping patterns check that the listed keys exist and their values match; extra keys are ignored. Add `**rest` to capture the others, or a guard `if not rest` to forbid them.

            ```python
            match {"type": "click", "x": 3, "y": 4, "button": "left"}:
                case {"type": "click", "x": x, "y": y}:
                    print(x, y)      # 3 4 (extra key ignored)
            ```

            ### Class patterns
            `case Point(x=0, y=y)` checks `isinstance(subject, Point)`, then reads `subject.x` and `subject.y`. Positional sub-patterns need the class to declare `__match_args__ = ("x", "y")`; dataclasses and named tuples generate it. Without it, `case Point(0, y)` raises `TypeError`. `Point()` alone is a pure type check.

            Built-ins like `int`, `str`, `float`, `list` and `dict` take one positional pattern that matches the whole subject: `case int(n) if n > 0:` or just `case str():`. Note `case int():` also matches `True`, because `bool` subclasses `int`.

            ```python
            from dataclasses import dataclass

            @dataclass
            class Point:
                x: int
                y: int

            def where(p):
                match p:
                    case Point(0, 0): return "origin"
                    case Point(x=0, y=y): return f"y-axis at {y}"
                    case Point(x, y) if x == y: return "diagonal"
                    case _: return "elsewhere"
            ```

            ### The capture trap
            ```python
            RED = "red"
            match "blue":
                case RED:              # captures, doesn't compare
                    print(RED)         # blue
            ```

            A bare `RED` is a capture pattern, so it matches anything and rebinds the global. If another case follows, Python raises `SyntaxError` ("name capture makes remaining patterns unreachable"), but a lone or last case slips through. Use `Color.RED`, a literal, or `case c if c == RED`. Names bound in a `case` stay bound after the statement, like loop variables.

            Use it when: branching on the structure of parsed data (JSON events, ASTs, command tokens, tuples from APIs). For a plain value-to-action table, a dict lookup is shorter and faster.
        """),
        interview=[
            card("How is `match` different from a C-style `switch`?",
                 "It matches structure, not just values: it can destructure sequences, mappings and objects and bind their parts. The first matching case wins, there's no fall-through or `break`, and if no case matches nothing happens.",
                 twists=["What happens when no case matches and there's no `case _`?"]),
            card("Why does `case RED:` match every value when `RED = 'red'` is defined above?",
                 "A bare name in a pattern is a capture pattern: it always matches and binds the subject to `RED`, overwriting it. Only dotted names are looked up and compared. Use `Color.RED`, a literal, or a guard.",
                 twists=["How do you match against a constant held in a plain variable?"],
                 trap=True),
            card("What does `case [first, *rest]` match?",
                 "Any sequence with at least one element, such as a list, tuple or range, binding the first item and a list of the remainder. It doesn't match `str`, `bytes` or `bytearray`, and never matches iterators or generators.",
                 twists=["Why doesn't `case [a, b]:` match `'hi'` even though `a, b = 'hi'` works?"]),
            card("How do positional class patterns like `case Point(0, y)` work?",
                 "Python checks `isinstance(subject, Point)`, then maps positions to attribute names through `Point.__match_args__`. Dataclasses and named tuples generate it; a hand-written class without it raises `TypeError` for positional sub-patterns.",
                 twists=["`case Point(x=0)` works on your class but `case Point(0)` raises `TypeError`. What's missing?"]),
            card("Does `case {'type': 'click'}:` match `{'type': 'click', 'x': 1}`?",
                 "Yes. Mapping patterns require the listed keys and ignore extras. Capture the rest with `**rest` and add `if not rest` to demand an exact key set.",
                 twists=[]),
        ],
        checks=[
            predict("""
                RED = "red"
                color = "blue"
                match color:
                    case RED:
                        print("matched", RED)
                print(RED)
            """, ["matched blue\nblue", "red", "matched red\nred", "Error: SyntaxError"], 0,
                    "`RED` is a capture pattern: it matches anything and rebinds `RED` to the subject. No later case exists, so there's no `SyntaxError`."),
            predict("""
                def kind(x):
                    match x:
                        case [a, b]:
                            return "pair"
                        case str():
                            return "text"
                        case _:
                            return "other"

                print(kind("ab"), kind((1, 2)), kind({1: 2}))
            """, ["text pair other", "pair pair other", "pair pair pair", "text other other"], 0,
                    "Strings are excluded from sequence patterns, so `'ab'` falls to `str()`. A tuple is a sequence. A dict is neither."),
            predict("""
                from dataclasses import dataclass

                @dataclass
                class Point:
                    x: int
                    y: int

                def where(p):
                    match p:
                        case Point(0, 0):
                            return "origin"
                        case Point(x=0, y=y):
                            return f"y-axis {y}"
                        case Point(x, y) if x == y:
                            return "diagonal"
                        case _:
                            return "elsewhere"

                print(where(Point(0, 5)), where(Point(3, 3)), where(Point(1, 2)))
            """, ["y-axis 5 diagonal elsewhere", "origin diagonal elsewhere", "y-axis 5 diagonal diagonal", "Error: TypeError"], 0,
                    "The dataclass provides `__match_args__`, so positional patterns work. `Point(1, 2)` matches the third pattern but fails its guard."),
            review("An AI wrote this command parser. What's wrong?",
                   """
                   def run(line):
                       match line.split():
                           case [action]:
                               return f"do {action}"
                           case [action, *args]:
                               return f"do {action} with {args}"
                           case ["go", direction]:
                               return f"walk {direction}"
                   """,
                   ["Line 7: unreachable, because `[action, *args]` above already matches every list with 1+ items",
                    "Line 3: `[action]` also matches strings",
                    "Line 2: `match` can't take a method call as subject",
                    "Nothing is wrong"], 0,
                   "Cases are tried in order and the starred pattern is broader. Put specific patterns like `['go', direction]` first."),
        ],
        docs="https://peps.python.org/pep-0636/",
    ),

    # ------------------------------------------------------------------ operators
    topic(
        "adv-operators", "Walrus, evaluation order, precedence and chained comparisons", "interview", 2, 5, 22,
        covers=[
            "Walrus := : where it's allowed and common uses",
            "Walrus has the lowest precedence: `n := len(a) > 10` binds a bool",
            "Walrus inside comprehensions binds in the enclosing scope",
            "Left-to-right evaluation of operands, call arguments and dict displays",
            "Assignment evaluates the right side first, then targets left to right",
            "a, b = b, a + b and swap gotchas with indexed targets",
            "Precedence highlights: ** vs unary minus, right-associative **",
            "Bitwise &, |, ^ bind tighter than comparisons",
            "not, and, or precedence",
            "Chained comparisons, including in, is and ==",
            "and/or return an operand, not a bool, and short-circuit",
            "Augmented assignment: += mutates lists; the tuple += surprise",
        ],
        brief=md("""
            - `:=` assigns inside an expression: `while (line := f.readline()):`. Names only; parenthesize it. In a comprehension it binds in the enclosing scope.
            - `:=` binds loosest: `if n := len(a) > 10:` sets `n` to `True`.
            - Operands, arguments and dict displays (key, then value) evaluate left to right. Assignment builds the right side first, then assigns targets left to right: `a, b = b, a + b` uses old values.
            - `-2 ** 2` is `-4`; `2 ** 3 ** 2` is `512`.
            - `&`, `|`, `^` bind tighter than comparisons: `x > 0 & y > 0` is `x > (0 & y) > 0`. `not` > `and` > `or`.
            - `a < b < c` means `a < b and b < c`; `in`, `is` and `==` chain too.
            - `and`/`or` return an operand: `0 or "x"` is `"x"`.
            - `lst += x` extends in place; `t[0] += [1]` on a tuple raises **and** mutates the list.
            - **Trap:** `False == False in [False]` is `True`: it's `(False == False) and (False in [False])`.
        """),
        deep=md("""
            ### The walrus operator
            `name := expr` evaluates `expr`, binds it and yields it, so a value can be tested and reused in one place:

            ```python
            while (chunk := f.read(8192)):
                process(chunk)

            if (m := pattern.search(line)) is not None:
                print(m.group(1))

            scores = [s for x in data if (s := score(x)) > 50]   # score() called once per x
            ```

            Rules: a bare `x := 1` statement is a `SyntaxError` (use `=`); targets must be plain names; and `:=` has the **lowest precedence** of any operator, so parenthesize. In a comprehension the walrus target binds in the **enclosing** scope, so `s` above survives the comprehension, unlike the loop variable `x`.

            ### Evaluation order
            Python evaluates left to right: operands of a binary operator, call arguments, list items, and dict displays key before value. Assignment is the exception: the **right side runs first**, then targets are assigned one by one, left to right.

            ```python
            a, b = 0, 1
            a, b = b, a + b      # builds (1, 1) from old values, then a=1, b=1

            x = [0, 1, 2]
            i = 0
            i, x[i] = 2, 9       # i = 2 first, so x[2] = 9
            print(x)             # [0, 1, 9]
            ```

            The second case bites in "swap" code like `nums[i], nums[nums[i] - 1] = nums[nums[i] - 1], nums[i]`: the second target's index is computed **after** `nums[i]` was already overwritten. Store the index in a variable first.

            ### Precedence that trips people
            From tight to loose, the parts that matter: calls, indexing and attributes; `await`; `**`; unary `-x`, `+x`, `~x`; `* / // % @`; `+ -`; shifts; `&`; `^`; `|`; comparisons (`<`, `==`, `in`, `is` and friends); `not`; `and`; `or`; `x if c else y`; `lambda`; `:=`.

            - `-2 ** 2` is `-(2 ** 2)` = `-4`, while `2 ** -1` is `0.5` (a unary operator on the right binds first).
            - `**` is right-associative: `2 ** 3 ** 2` is `2 ** 9`.
            - Unlike C, bitwise operators bind tighter than comparisons: `n & 1 == 0` is `(n & 1) == 0`. But `x > 0 & y > 0` becomes `x > (0 & y) > 0`, which is always `False`. In pandas the same mistake raises "truth value of a Series is ambiguous". Parenthesize each comparison.
            - `not a == b` is `not (a == b)`, and `a or b and c` is `a or (b and c)`.

            ### Chained comparisons
            All comparison operators share one level and chain: `a op1 b op2 c` means `a op1 b and b op2 c`, with `b` evaluated once and short-circuiting. Readable for ranges (`0 <= i < n`), surprising elsewhere:

            ```python
            print(1 < 3 > 2)                 # True: 1 < 3 and 3 > 2
            print(False == False in [False]) # True: (False == False) and (False in [False])
            print(1 in [1] == True)          # False: (1 in [1]) and ([1] == True)
            ```

            ### and, or and augmented assignment
            `and` returns the first falsy operand or the last one; `or` returns the first truthy operand or the last one. Evaluation stops as soon as the result is known, so `user and user.name` is a safe guard and `name = given or "anon"` is a default (which also replaces `0` and `""`).

            `a += b` calls `__iadd__` if it exists. For lists that's an in-place `extend`, so other names sharing the list see the change; `a = a + b` builds a new list. With a list inside a tuple, `t[0] += [1]` first extends the list, then fails to store it back into the tuple: you get a `TypeError` **and** a mutated list.

            Use it when: reading dense one-liners, reviewing swap and index-juggling code, and answering "what does this print" questions.
        """),
        interview=[
            card("In `a, b = b, a + b`, what is evaluated when?",
                 "The right side is evaluated completely first, left to right, using the old `a` and `b`, producing a tuple. Then the tuple is unpacked into the targets from left to right. That's why it advances Fibonacci without a temp variable.",
                 twists=["`i, x[i] = 2, 9` with `i = 0`: which index of `x` gets 9?",
                         "Why does `nums[i], nums[nums[i]-1] = nums[nums[i]-1], nums[i]` corrupt the array?"],
                 trap=True),
            card("How do chained comparisons work?",
                 "`a < b < c` means `a < b and b < c`, with `b` evaluated once and short-circuiting. Every comparison operator chains, including `==`, `in`, `is` and `not in`.",
                 twists=["Why is `False == False in [False]` `True` while `1 in [1] == True` is `False`?"],
                 trap=True),
            card("What does `if n := len(items) > 10:` assign to `n`?",
                 "`True` or `False`. The walrus has the lowest precedence, so the comparison runs first. Write `if (n := len(items)) > 10:`.",
                 twists=["After `[y for x in data if (y := f(x))]`, is `y` defined outside the comprehension? Is `x`?"]),
            card("What is `-2 ** 2`, and what is `2 ** 3 ** 2`?",
                 "`-4` and `512`. `**` binds tighter than a unary minus on its left, and it's right-associative, so the second is `2 ** 9`.",
                 twists=["Why does `x > 0 & y > 0` return `False` even when both are 5?"]),
            card("What do `and` and `or` return?",
                 "One of their operands, not necessarily a bool. `or` returns the first truthy operand or the last; `and` the first falsy operand or the last. Both short-circuit.",
                 twists=["`count = given or 10` with `given = 0`: what's `count`, and why is that a bug?"]),
            card("What happens with `t = ([1],); t[0] += [2]`?",
                 "It raises `TypeError` because tuples don't support item assignment, but the list was already extended in place by `__iadd__`, so `t` is now `([1, 2],)`.",
                 twists=[],
                 trap=True),
        ],
        checks=[
            predict("""
                a = [1] * 12
                if n := len(a) > 10:
                    print(n, -2 ** 2, 2 ** 3 ** 2)
            """, ["True -4 512", "12 4 64", "True 4 512", "12 -4 64"], 0,
                    "`:=` binds loosest, so `n` gets the comparison's `True`. `**` beats unary minus and groups right to left."),
            predict("""
                print(False == False in [False], 1 in [1] == True, 1 < 3 > 2)
            """, ["True False True", "False False True", "True True True", "False True False"], 0,
                    "Each is a chain: `(False == False) and (False in [False])`, `(1 in [1]) and ([1] == True)`, `(1 < 3) and (3 > 2)`."),
            predict("""
                x = [0, 1, 2]
                i = 0
                i, x[i] = 2, 9
                print(i, x)
            """, ["2 [0, 1, 9]", "2 [9, 1, 2]", "0 [9, 1, 2]", "Error: IndexError"], 0,
                    "The right side is built first, then targets are assigned left to right. `i` is already 2 when `x[i]` is assigned."),
            review("An AI wrote this check. What's wrong?",
                   """
                   def both_positive(x, y):
                       return x > 0 & y > 0
                   """,
                   ["Line 2: `&` binds tighter than `>`, so this is the chain `x > (0 & y) > 0`, which is always False",
                    "Line 2: `&` raises `TypeError` on ints",
                    "Line 2: it should be `x and y > 0`",
                    "Nothing is wrong"], 0,
                   "`0 & y` is 0, and the chain ends in `0 > 0`. Use `x > 0 and y > 0`, or parenthesize each comparison when using `&` on arrays."),
        ],
        docs="https://docs.python.org/3/reference/expressions.html#operator-precedence",
    ),

    # ------------------------------------------------------------------ floats
    topic(
        "adv-floats", "Floating point and why 0.1 + 0.2 != 0.3", "interview", 2, 4, 18,
        covers=[
            "IEEE 754 binary64: 53-bit significand, about 15-17 significant digits",
            "Why 0.1 can't be stored exactly in binary",
            "repr shows the shortest round-tripping string; Decimal(x), as_integer_ratio and hex show the true value",
            "Comparing with math.isclose, and abs_tol near zero",
            "round(): ties to even, plus representation error (round(2.675, 2))",
            "Accumulated error; sum() uses compensated summation since 3.12; math.fsum",
            "Integers above 2**53 lose precision; huge ints overflow float()",
            "inf and nan: nan != nan, math.isnan, nan in containers",
            "Signed zero: -0.0 == 0.0",
            "decimal.Decimal from strings, quantize and rounding modes",
            "fractions.Fraction for exact rationals",
            "Money as integer cents or Decimal",
            "Never loop or branch on exact float equality",
        ],
        brief=md("""
            - `float` is an IEEE 754 double: 53 bits of precision, about 15-17 significant digits.
            - 0.1 is a repeating fraction in binary, so it's stored slightly off. `0.1 + 0.2` is `0.30000000000000004`.
            - `repr` prints the shortest string that round-trips; `Decimal(0.1)`, `(0.1).as_integer_ratio()` or `(0.1).hex()` show the real value.
            - Compare with `math.isclose(a, b)`; near zero add `abs_tol`, since `isclose(1e-12, 0)` is `False`.
            - `round()` ties to even (`round(2.5)` is `2`), and `round(2.675, 2)` is `2.67` because 2.675 is stored as 2.67499...
            - Errors accumulate. Since 3.12 `sum()` compensates for floats; `math.fsum` is correctly rounded.
            - Beyond `2**53` floats skip integers; `float(2**1024)` raises `OverflowError`.
            - `nan != nan` (test with `math.isnan`), yet `nan in [nan]` is `True`. `-0.0 == 0.0`.
            - Exact maths: `Decimal("0.1")` (from strings) with `quantize`, or `Fraction(1, 10)`. Store money as integer cents or `Decimal`.
            - **Trap:** `while x != 1.0: x += 0.1` never stops.
        """),
        deep=md("""
            ### What a float is
            A Python `float` is a 64-bit IEEE 754 double: a sign, an 11-bit exponent and a 52-bit fraction (53 bits of precision with the hidden bit). It stores numbers of the form `m × 2**e`. Anything that isn't a sum of powers of two gets rounded to the nearest representable value. 0.5, 0.25 and 0.75 are exact; 0.1 is `0.000110011001100...` in binary, repeating forever, so it's cut off.

            ```python
            print(0.1 + 0.2)              # 0.30000000000000004
            print(0.5 + 0.25 == 0.75)     # True: all exact in binary
            from decimal import Decimal
            print(Decimal(0.1))           # 0.1000000000000000055511151231257827...
            print((0.1).as_integer_ratio())   # (3602879701896397, 36028797018963968)
            ```

            `print(0.1)` shows `0.1` because `repr` picks the **shortest** decimal string that converts back to the same double. The stored value was never 0.1. Adding two slightly-off numbers can land on a neighbour of 0.3, whose shortest string is `0.30000000000000004`.

            ### Comparing
            Exact `==` on computed floats is a bug waiting to happen. `math.isclose(a, b)` uses a relative tolerance of `1e-09` by default. Relative tolerance scales with the inputs, so comparing against zero always fails unless you pass `abs_tol`:

            ```python
            import math
            print(math.isclose(0.1 + 0.2, 0.3))           # True
            print(math.isclose(1e-12, 0))                 # False
            print(math.isclose(1e-12, 0, abs_tol=1e-9))   # True
            ```

            Loops that wait for an exact value (`while t != 1.0: t += 0.1`) skip past it and run forever. Loop over integers and compute `t = i / 10`, or compare with `<`.

            ### Rounding
            `round()` rounds half to even, so `round(0.5)`, `round(1.5)`, `round(2.5)` give `0, 2, 2`. That avoids an upward bias when rounding many values. On top of that, `round(2.675, 2)` gives `2.67`: the stored double is just below 2.675, so it isn't a tie at all. For decimal rounding rules, use `Decimal`:

            ```python
            from decimal import Decimal, ROUND_HALF_UP
            print(Decimal("2.675").quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))   # 2.68
            ```

            ### Accumulated error and big integers
            Every operation can add up to half a unit of rounding error, and long sums drift. Since 3.12, `sum()` on floats uses compensated summation, so `sum([0.1] * 10) == 1.0`; `math.fsum` gives the correctly rounded total in every version. Older Pythons and plain `+=` loops still drift.

            Floats hold every integer up to `2**53` exactly. Above that they skip: `float(2**53 + 1) == 2**53` is `True`. Long numeric IDs parsed through `float` (a JSON tool, a spreadsheet, pandas with missing values) get silently changed. `float(2**1024)` raises `OverflowError`, while float arithmetic that overflows gives `inf`.

            ### inf, nan and -0.0
            `float("inf")` compares above every number. `nan` (from `inf - inf` or `float("nan")`) is unequal to everything, itself included: use `math.isnan`. Containers check identity before equality, so `nan in [nan]` is `True` for the same object. A list containing `nan` sorts unpredictably. `-0.0 == 0.0` is `True`, but `math.copysign(1, -0.0)` is `-1.0`.

            ### Exact alternatives
            - `Decimal`: base-10 arithmetic with configurable precision and rounding. Build from strings, not floats: `Decimal(19.99)` copies the binary error.
            - `Fraction`: exact rationals, `Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10)`. Slow when denominators grow.
            - Money: integer cents (`1999`) or `Decimal`. Never float.

            Use it when: comparing computed numbers, rounding for display or billing, parsing large IDs, or explaining that floating point is approximate in every language, not a Python bug.
        """),
        interview=[
            card("Why is `0.1 + 0.2 != 0.3` in Python?",
                 "Floats are binary IEEE 754 doubles. 0.1, 0.2 and 0.3 have infinite binary expansions, so each is stored slightly off, and the rounded sum lands on a different double than the one nearest 0.3. Every language using doubles behaves the same.",
                 twists=["If 0.1 isn't stored exactly, why does `print(0.1)` show `0.1`?",
                         "Is `0.5 + 0.25 == 0.75` `True`? Why is that one exact?"],
                 trap=True),
            card("How should you compare two floats?",
                 "Use `math.isclose(a, b)`, which uses a relative tolerance (default `1e-09`). Near zero, relative tolerance shrinks to nothing, so pass `abs_tol` too.",
                 twists=["Why does `math.isclose(1e-12, 0)` return `False`?"],
                 trap=True),
            card("Why does `round(2.675, 2)` return `2.67`?",
                 "2.675 is stored as 2.67499999..., so it rounds down. Separately, `round` breaks exact ties toward the even digit. Use `Decimal('2.675').quantize(Decimal('0.01'), ROUND_HALF_UP)` for school-style rounding.",
                 twists=["What do `round(0.5)`, `round(1.5)` and `round(2.5)` return?"]),
            card("How do you represent money in Python?",
                 "Integer minor units (cents/paise) or `decimal.Decimal` built from strings, rounded with `quantize`. Never `float`, whose errors show up in totals and comparisons.",
                 twists=["What's wrong with `Decimal(19.99)`?"]),
            card("What's special about `nan`?",
                 "It's unequal to everything, including itself, so test it with `math.isnan`. Containers check identity first, so `nan in [nan]` is `True` for the same object, and sorting a list with `nan` gives an unreliable order.",
                 twists=["Why is `x != x` a valid NaN test, and why is `nan in [nan]` `True` while `nan == nan` is `False`?"]),
            card("When do floats stop representing integers exactly?",
                 "Above `2**53`. From there doubles can't represent every integer, so `float(2**53 + 1) == 2**53`. Keep large IDs as `int` or `str`.",
                 twists=["Why might a 17-digit order ID change after a round trip through `float`?"]),
        ],
        checks=[
            predict("""
                print(0.1 + 0.2 == 0.3, round(0.1 + 0.2, 10) == 0.3)
                print(0.1 + 0.2)
            """, ["False True\n0.30000000000000004", "False False\n0.30000000000000004", "True True\n0.3", "False True\n0.3"], 0,
                    "The sum is the double just above 0.3. Rounding to 10 places lands back on the double nearest 0.3."),
            predict("""
                print(round(0.5), round(1.5), round(2.5), round(2.675, 2))
            """, ["0 2 2 2.67", "1 2 3 2.68", "0 2 2 2.68", "1 2 3 2.67"], 0,
                    "Ties go to the even number. 2.675 is stored as 2.67499..., so it isn't a tie and rounds down."),
            predict("""
                import math
                nan = float("nan")
                print(nan == nan, nan in [nan], math.isclose(1e-12, 0))
            """, ["False True False", "False False False", "True True True", "False True True"], 0,
                    "`nan` never equals itself, but `in` checks identity before `==`. Relative tolerance against 0 is 0, so `isclose` needs `abs_tol` there."),
            review("An AI wrote this to step an animation from 0 to 1. What's wrong?",
                   """
                   def frames():
                       t = 0.0
                       out = []
                       while t != 1.0:
                           out.append(t)
                           t += 0.1
                       return out
                   """,
                   ["Line 4: accumulated error means `t` never equals exactly 1.0, so the loop never ends",
                    "Line 6: `+=` on floats raises `TypeError`",
                    "Line 2: `t` should start at 0, not 0.0",
                    "Nothing is wrong"], 0,
                   "After ten additions `t` is 0.9999999999999999, then it skips past 1.0. Loop over integers (`for i in range(11): t = i / 10`) or use `<`."),
        ],
        docs="https://docs.python.org/3/tutorial/floatingpoint.html",
    ),

    # ------------------------------------------------------------------ bytecode
    topic(
        "adv-bytecode", "Bytecode, dis, ast and inspect", "mastery", 1, 5, 22,
        covers=[
            "Pipeline: source, tokens, AST, bytecode, interpreter loop",
            ".pyc caching in __pycache__",
            "Code objects: __code__, co_varnames, co_consts, co_names, co_argcount",
            "Reading dis output; opcodes change between versions",
            "Scope is decided at compile time: fast locals, globals, UnboundLocalError",
            "Constant folding",
            "Specializing adaptive interpreter (3.11+) and experimental JIT (3.13+)",
            "One line isn't atomic: x += 1 is several instructions",
            "ast.parse, ast.dump, ast.walk, NodeVisitor/NodeTransformer, ast.unparse",
            "ast.literal_eval vs eval",
            "compile(), eval() and exec()",
            "inspect: signature and bind, getsource, getmembers, stack frames",
        ],
        brief=md("""
            - CPython turns source into tokens, an **AST**, then **bytecode** in a code object, which its interpreter loop runs. Compiled modules are cached as `.pyc` in `__pycache__`.
            - `f.__code__` holds `co_varnames` (args then locals), `co_consts`, `co_names` and `co_argcount`.
            - `dis.dis(f)` shows instructions like `LOAD_FAST` and `BINARY_OP`. Names change between versions, so never depend on them.
            - The compiler decides scope: assigning `x` anywhere in a function makes it local throughout, so reading it first raises `UnboundLocalError`. Locals are array slots, faster than globals.
            - Constant expressions like `60 * 60 * 24` are folded at compile time.
            - 3.11+ specializes hot instructions; 3.13 added an experimental JIT.
            - `x += 1` is load, add, store: threads can interleave between them.
            - `ast.parse`, `ast.dump`, `ast.walk`, `NodeVisitor`/`NodeTransformer` and `ast.unparse` analyse or rewrite code. `compile()` makes a code object for `exec`/`eval`.
            - `inspect.signature(f).bind(...)` checks call arguments; `getsource`, `getmembers` and `stack()` introspect live objects.
            - **Trap:** `eval()` on untrusted text runs arbitrary code. Use `ast.literal_eval` for literals.
        """),
        deep=md("""
            ### From source to execution
            Running a module goes through: **tokenizer** → **parser** (builds an AST) → **compiler** (AST to bytecode, with some optimisation) → **interpreter loop** (executes bytecode against a value stack). Imported modules are cached as `.pyc` files in `__pycache__`, keyed by the source's timestamp or hash and the Python version, so the next import skips compiling. A `.pyc` is not faster to run, only faster to load.

            ### Code objects and dis
            Every function carries a code object:

            ```python
            n = 5
            def f(x):
                return x * 2 + n

            print(f.__code__.co_varnames, f.__code__.co_names)   # ('x',) ('n',)
            import dis
            dis.dis(f)
            ```

            On 3.13 the listing reads roughly:

            ```
            RESUME        0
            LOAD_FAST     0 (x)
            LOAD_CONST    1 (2)
            BINARY_OP     5 (*)
            LOAD_GLOBAL   0 (n)
            BINARY_OP     0 (+)
            RETURN_VALUE
            ```

            Each line is one instruction operating on a stack: push `x`, push `2`, multiply, push the global `n`, add, return. Opcode names and arguments change in almost every release (3.14 renamed and merged several), so use `dis` to understand code, never to assert on it. `dis.get_instructions(f)` gives the same data as objects.

            ### Decisions made at compile time
            **Scope.** The compiler decides each name's scope per function. Any assignment to `x` in the body makes `x` local for the entire function, stored in a fixed array slot (`LOAD_FAST`). Globals and built-ins need dictionary lookups (`LOAD_GLOBAL`), which is why hot loops sometimes copy a global into a local. It's also where this classic comes from:

            ```python
            x = 10
            def show():
                print(x)     # UnboundLocalError: x is local here because of the next line
                x = 5
            ```

            **Constant folding.** `SECONDS = 60 * 60 * 24` compiles to the constant `86400`; the multiplication never runs at runtime.

            ### How CPython got faster
            3.11 added the **specializing adaptive interpreter**: after a few runs an instruction like `BINARY_OP` is swapped for a specialised one (such as an int-only add) guarded by a quick type check. That's why code that keeps seeing the same types runs faster. 3.13 added an experimental copy-and-patch **JIT**, off by default.

            Bytecode also explains thread safety. `counter += 1` is a load, an add and a store. The interpreter can switch threads between them, so two threads incrementing a shared counter can lose updates. Use a `threading.Lock`.

            ### Working with the AST
            ```python
            import ast
            tree = ast.parse("total = price * 2 + tax")
            print(sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)}))
            # ['price', 'tax', 'total']
            ```

            `ast.dump` prints the tree. Subclass `ast.NodeVisitor` to analyse code (linters, finding every call to a function) and `ast.NodeTransformer` to rewrite it; `ast.unparse` turns a tree back into source. `compile(tree_or_source, filename, mode)` produces a code object that `exec` (statements) or `eval` (one expression) runs. pytest uses exactly this to rewrite `assert` statements into rich failure messages.

            `ast.literal_eval` accepts only literals (numbers, strings, bytes, tuples, lists, dicts, sets, booleans, `None`) and raises `ValueError` otherwise. It's the safe way to parse a Python-literal string. `eval` executes anything, including `__import__("os").system(...)`.

            ### inspect
            - `inspect.signature(f)` describes parameters and their kinds; `.bind(*args, **kwargs)` validates a call without making it (useful in decorators).
            - `inspect.getsource(obj)` reads source from disk; it fails for code typed in a REPL or created by `exec`.
            - `inspect.getmembers(obj, predicate)`, `isfunction`, `isclass`, `iscoroutinefunction` introspect objects.
            - `inspect.stack()` and `currentframe()` reach caller frames. Drop frame references when done; they keep every local alive.

            Use it when: debugging scope errors, explaining performance or thread safety, writing linters, codemods, argument-checking decorators, or safe literal parsers.
        """),
        interview=[
            card("What happens between writing a `.py` file and it running?",
                 "The source is tokenized, parsed into an AST, compiled to bytecode inside code objects, and executed by CPython's interpreter loop. For imported modules the bytecode is cached as `.pyc` in `__pycache__` so later imports skip compiling.",
                 twists=["Does a `.pyc` file make your program run faster?"],
                 trap=True),
            card("Why does reading a global inside a function sometimes raise `UnboundLocalError`?",
                 "Scope is fixed at compile time: if the function assigns the name anywhere, it's local for the whole body. Reading it before the assignment hits an empty local slot. Fix with `global`/`nonlocal` or a different name.",
                 twists=["`print(x); x = 5` fails inside a function, but delete the second line and it works. Why does a line that hasn't run yet matter?"]),
            card("Is `counter += 1` thread-safe in CPython?",
                 "No. It compiles to a load, an add and a store; another thread can run between them, so updates get lost. Protect it with a lock or use a thread-safe structure.",
                 twists=["The GIL allows only one thread to run bytecode at a time. Why doesn't that make `+=` atomic?"],
                 trap=True),
            card("What's the difference between `eval` and `ast.literal_eval`?",
                 "`eval` runs any expression, so untrusted input can execute code. `ast.literal_eval` only accepts literals such as numbers, strings, containers, booleans and `None`, and raises `ValueError` for anything else.",
                 twists=["A config value arrives in a query string as `'[1, 2, 3]'`. How do you parse it safely?"]),
            card("How would you check that arguments fit a function's signature without calling it?",
                 "`inspect.signature(func).bind(*args, **kwargs)` raises `TypeError` if they don't fit. The result's `.arguments` maps parameter names to values; call `.apply_defaults()` to fill in defaults.",
                 twists=["Inside a decorator, how do you read a parameter named `user_id` whether it was passed positionally or by keyword?"]),
            card("Why did Python 3.11 get noticeably faster?",
                 "The specializing adaptive interpreter rewrites hot generic instructions into type-specialised versions with cheap guards, alongside cheaper frames and zero-cost `try`. Code that keeps using the same types benefits most.",
                 twists=[]),
        ],
        checks=[
            predict("""
                x = 10

                def f():
                    print(x)
                    x = 5

                f()
            """, ["Error: UnboundLocalError", "10", "5", "10\n5"], 0,
                    "The assignment makes `x` local for the whole function at compile time, so the `print` reads an unassigned local."),
            predict("""
                def day():
                    return 60 * 60 * 24

                print(86400 in day.__code__.co_consts)
            """, ["True", "False", "Error: AttributeError"], 0,
                    "The compiler folds the constant expression, so the code object stores 86400 directly."),
            predict("""
                import ast
                tree = ast.parse("total = price * 2 + tax")
                names = sorted({n.id for n in ast.walk(tree) if isinstance(n, ast.Name)})
                print(names, type(tree.body[0]).__name__)
            """, ["['price', 'tax', 'total'] Assign", "['price', 'tax'] Assign", "['total'] Expr", "['price', 'tax', 'total'] BinOp"], 0,
                    "`ast.walk` visits every node, including the assignment target. The statement node is `Assign`; `BinOp` is its value."),
            review("An AI wrote this to read list settings from a query string. What's wrong?",
                   """
                   def parse_setting(text):
                       # text comes from the URL, e.g. "[1, 2, 3]"
                       return eval(text)
                   """,
                   ["Line 3: `eval` executes arbitrary code from the request; use `ast.literal_eval`",
                    "Line 3: `eval` can't parse lists",
                    "Line 1: should use `exec` instead",
                    "Nothing is wrong"], 0,
                   "A request containing `__import__('os').system(...)` would run. `ast.literal_eval` parses literals and rejects everything else."),
        ],
        docs="https://docs.python.org/3/library/dis.html",
    ),

    # ------------------------------------------------------------------ performance
    topic(
        "adv-performance", "Writing fast Python", "interview", 2, 5, 25,
        covers=[
            "Measure first: timeit, cProfile, perf_counter, sampling profilers",
            "Algorithm and data structure beat micro-tuning; Big-O of common list/dict/set operations",
            "Membership: set/dict are O(1) average, list is O(n)",
            "deque for queues: list.pop(0) and insert(0) are O(n)",
            "heapq, bisect, Counter and defaultdict",
            "Build strings with ''.join, not += in a loop",
            "Built-ins and comprehensions run loops in C",
            "Local names are faster than globals and attribute lookups in hot loops",
            "Caching with functools.cache / lru_cache",
            "Generators to save memory; __slots__ for many small objects",
            "try/except is cheap when nothing is raised",
            "NumPy vectorisation for numeric arrays",
            "GIL: threads for I/O, processes for CPU; free-threaded builds (3.13+)",
            "Newer CPython versions are faster (3.11+)",
        ],
        brief=md("""
            - Measure first: `python -m timeit` for snippets, `cProfile` (sort by `cumtime`) or `py-spy` for programs, `time.perf_counter` for spans.
            - Fix the algorithm before the code. `x in list` is O(n); `x in set` or `dict` is O(1) average. `pop(0)` and `insert(0, x)` on a list are O(n): use `collections.deque`.
            - Reach for `heapq` (top-k), `bisect` (sorted search), `Counter` and `defaultdict`.
            - Build strings with `"".join(parts)`; repeated `+=` can copy every time.
            - Built-ins (`sum`, `sorted`, `any`) and comprehensions loop in C and beat hand-written loops.
            - In hot loops, local names beat globals and `obj.attr` lookups.
            - Cache pure functions with `functools.cache`. Generators save memory; `__slots__` shrinks millions of objects.
            - `try` costs almost nothing when nothing is raised.
            - For numeric arrays, NumPy vectorisation beats any Python loop.
            - The GIL lets threads speed up I/O, not CPU work: use processes, or the free-threaded build (3.13+). Newer CPython (3.11+) is faster for free.
            - **Trap:** optimising without profiling, then speeding up code that wasn't the bottleneck.
        """),
        deep=md("""
            ### Measure, then fix the biggest thing
            Intuition about Python speed is often wrong. Profile the real workload:

            ```
            python -m cProfile -s cumtime app.py
            python -m timeit -s "data = list(range(1000))" "sum(data)"
            ```

            `cProfile` adds overhead to every call; sampling profilers like `py-spy` attach to a running process with almost none. To time a span inside code, use `time.perf_counter()`, not `time.time()`.

            ### Complexity first
            Most real wins come from removing an O(n²) pattern. Costs to know:

            - O(1): `lst.append(x)` (amortized), `lst.pop()`, `lst[i]`, `d[k]`, `x in s`, `s.add(x)` (average for dict and set), `deque.append`/`popleft`
            - O(log n): `heapq.heappush`/`heappop`, `bisect.bisect_left`
            - O(n): `x in lst`, `lst.index(x)`, `lst.pop(0)`, `lst.insert(0, x)`, slicing or copying
            - O(n log n): `sorted(lst)`, `lst.sort()`

            ```python
            # O(n * m): scans the list for every word
            stop = ["a", "the", "of"]
            kept = [w for w in words if w not in stop]

            # O(n + m): one hash lookup per word
            stop = {"a", "the", "of"}
            kept = [w for w in words if w not in stop]
            ```

            Dedupe while keeping order with `list(dict.fromkeys(items))`, count with `Counter`, group with `defaultdict(list)`, take the top k with `heapq.nlargest(k, items)` (O(n log k)), and search sorted data with `bisect`.

            ### Let C do the looping
            Every bytecode instruction has a cost, so moving the loop into C wins:

            ```python
            total = 0
            for x in nums:                     # slowest: interpreted loop
                total += x * x
            total = sum(x * x for x in nums)   # faster
            squares = [x * x for x in nums]    # beats append in a loop
            ```

            Comprehensions avoid looking up `.append` on every iteration. In a very hot loop you can also hoist lookups: `push = out.append`, or copy a global or `self.attr` into a local, because local reads are array slots while globals and attributes are dictionary lookups.

            Strings are immutable, so `s += piece` in a loop may copy the whole string each time (O(n²)). CPython sometimes resizes in place, but don't rely on it: collect parts in a list and `"".join` once.

            ### Do less work
            - `@functools.cache` memoises pure functions (recursive DP, repeated lookups). The cache keeps every argument alive, so bound it with `lru_cache(maxsize=...)` when inputs vary.
            - Generators process streams in constant memory: `sum(len(line) for line in f)` never holds the whole file.
            - `__slots__` removes the per-instance `__dict__`, cutting memory for millions of small objects.
            - `try`/`except` is nearly free when nothing raises (zero-cost since 3.11), so EAFP is fine on the happy path; raising is the expensive part.
            - NumPy runs whole-array operations in C: `(a * b).sum()` instead of a Python loop is often 50-100x faster.

            ### Concurrency and the GIL
            The standard CPython build has a **Global Interpreter Lock**: one thread runs Python bytecode at a time. Threads still help with I/O (network, disk), because the lock is released while waiting. CPU-bound pure Python needs `multiprocessing` or `concurrent.futures.ProcessPoolExecutor`, or C extensions that release the GIL (NumPy does). 3.13 introduced an optional **free-threaded** build without the GIL, and 3.14 made it officially supported; it runs threads in parallel, though single-threaded code is somewhat slower and some extensions aren't ready.

            Newer CPython is also faster: 3.11 averaged about 25% over 3.10, and later releases keep improving.

            Use it when: a profiler shows a hotspot, data grows past toy sizes, or an interviewer asks "can you make this faster?" (state the complexity first).
        """),
        interview=[
            card("How do you find out why a Python program is slow?",
                 "Profile the real workload: `cProfile` sorted by cumulative time, or a sampling profiler like `py-spy` in production. Fix the hottest path, usually the algorithm or data structure, then confirm with `timeit` or a re-profile.",
                 twists=["Your change made a `timeit` micro-benchmark 30% faster but the endpoint didn't speed up. What step did you skip?"]),
            card("Why is `x in my_list` slow, and what do you use instead?",
                 "A list membership test scans every element: O(n). A `set` or `dict` hashes the key: O(1) on average. Building the set costs O(n), so it pays off when you test membership more than a few times.",
                 twists=["Is `key in d.keys()` O(n)?",
                         "A loop checks `if word in stopwords` a million times against a 500-word list. What's the fix and the new cost?"],
                 trap=True),
            card("Why is `list.pop(0)` a problem in BFS, and what's the fix?",
                 "Removing the first element shifts every other element left, so each pop is O(n) and the BFS can degrade to quadratic. `collections.deque.popleft()` is O(1).",
                 twists=["What's the total cost of calling `list.insert(0, x)` n times?"]),
            card("Why are built-ins and comprehensions faster than explicit loops?",
                 "Their looping runs in C with fewer bytecode instructions per item, and a comprehension doesn't look up `.append` each iteration. Hand-written loops pay interpreter overhead on every step.",
                 twists=["Why does `append = out.append` before a hot loop make it faster?"]),
            card("Threads or processes for CPU-bound Python code?",
                 "Processes. In the standard build the GIL lets only one thread run bytecode at a time, so threads only help I/O-bound work. Alternatives are C extensions that release the GIL, or the free-threaded build (3.13+, officially supported in 3.14).",
                 twists=["Why can eight threads running a pure-Python loop be slower than one?"],
                 trap=True),
            card("Why prefer `''.join(parts)` over `s += part` in a loop?",
                 "Strings are immutable, so each `+=` may allocate a new string and copy everything so far, making the loop O(n²). `join` computes the total size once and copies each part once.",
                 twists=[]),
        ],
        checks=[
            predict("""
                import sys
                lazy = (x * x for x in range(100_000))
                eager = [x * x for x in range(100_000)]
                print(sys.getsizeof(lazy) < 1_000, sys.getsizeof(eager) > 100_000)
            """, ["True True", "False True", "True False", "False False"], 0,
                    "A generator stores only its paused state, whatever the range size. The list holds 100,000 pointers of 8 bytes each."),
            review("An AI wrote this to dedupe a large list while keeping order. What's wrong?",
                   """
                   def unique(items):
                       seen = []
                       out = []
                       for x in items:
                           if x not in seen:
                               seen.append(x)
                               out.append(x)
                       return out
                   """,
                   ["Line 5: `in` on a list is O(n), making the function O(n²); use a set or `dict.fromkeys`",
                    "Line 7: appending to `out` inside the loop is O(n²)",
                    "Line 2: `seen` should be a tuple for speed",
                    "Nothing is wrong"], 0,
                   "Membership in a list scans it. With `seen = set()` each check is O(1) average; `list(dict.fromkeys(items))` does the whole job in one line."),
            review("An AI wrote this BFS. What's the performance problem?",
                   """
                   def bfs(graph, start):
                       queue = [start]
                       seen = {start}
                       while queue:
                           node = queue.pop(0)
                           for nxt in graph[node]:
                               if nxt not in seen:
                                   seen.add(nxt)
                                   queue.append(nxt)
                       return seen
                   """,
                   ["Line 5: `pop(0)` shifts the whole list each time; use `collections.deque` and `popleft()`",
                    "Line 7: `not in seen` is O(n)",
                    "Line 3: `seen` should be a list to keep order",
                    "Nothing is wrong"], 0,
                   "Each `pop(0)` is O(n), so large graphs become quadratic. `deque.popleft()` is O(1); the set lookup is already O(1)."),
            concept("A job resizes 10,000 images in pure Python (no C library). On the standard CPython build, what speeds it up on an 8-core machine?",
                    ["A `ProcessPoolExecutor` with 8 workers", "A `ThreadPoolExecutor` with 8 workers", "Running it with `asyncio`", "Adding `gc.disable()`"], 0,
                    "The GIL serializes CPU-bound Python in threads, and asyncio runs on one thread. Separate processes each have their own interpreter and run in parallel."),
        ],
        skill="dsa-complexity",
        docs="https://docs.python.org/3/library/profile.html",
    ),
]

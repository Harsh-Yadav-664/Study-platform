from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {"no": 1, "id": "basics", "title": "Basics", "goal": "Write small programs with values, decisions and loops."}

TOPICS = [
    topic(
        "basics-variables", "Variables, names and assignment", "core", 3, 4, 18,
        covers=[
            "A variable is a name bound to an object, not a box",
            "Assignment evaluates the right side first, then binds",
            "Dynamic typing: rebinding to another type, type()",
            "Naming rules: letters, digits, _, no leading digit, case-sensitive, no keywords",
            "Soft keywords (match, case, type, _) can still be names",
            "Don't shadow built-ins like list, str, sum, input, id",
            "Chained assignment a = b = 0",
            "Tuple unpacking, swapping with a, b = b, a",
            "Starred unpacking first, *rest = ...",
            "Augmented assignment +=, -=, *=",
            "Aliasing: two names, one object; mutating vs rebinding",
            "id(), `is` vs `==`, small-int caching is an implementation detail",
            "NameError for unbound names; del removes a name",
            "Type hints (age: int = 30) are not enforced",
        ],
        brief=md(r"""
            - `x = 5` makes the **name** `x` refer to the object `5`. Names are labels, not boxes.
            - The right side runs first: `count = count + 1` reads the old value, then rebinds.
            - A name can later point to any type: `x = "five"` is fine. `type(x)` tells you what it holds now.
            - Names: letters, digits, `_`; no leading digit; case matters (`total` and `Total` differ); keywords like `if` are banned.
            - Don't reuse built-in names: `list = [1, 2]` breaks `list()` for the rest of the scope.
            - Unpack: `x, y = 3, 4`. Swap: `a, b = b, a`. Grab the rest: `first, *rest = [1, 2, 3]`.
            - `b = a` doesn't copy. If the object is mutable, changes through `b` show through `a`.
            - `==` compares values; `is` checks it's the same object.
            - **Trap:** `a = b = []` gives two names for *one* list.
        """),
        deep=md(r"""
            ### Names point at objects
            Every value in Python is an **object** living in memory. A **variable** is just a name that refers to one. Assignment never copies data; it attaches a name.

            ```python
            a = [1, 2]
            b = a            # b now refers to the same list
            b.append(3)      # mutate the shared list
            print(a)         # [1, 2, 3]
            a = [9]          # rebind a to a new list; b is untouched
            print(a, b)      # [9] [1, 2, 3]
            ```

            Two different operations hide here. **Mutating** (`b.append`) changes the object, so every name sees it. **Rebinding** (`a = [9]`) moves one label and affects nobody else. Numbers and strings can't be mutated, which is why `x += 1` on an int never surprises you.

            ### Assignment order
            The right-hand side is evaluated completely, then names are bound left to right. That's why the swap works without a temporary:

            ```python
            a, b = 1, 2
            a, b = b, a + b    # right side becomes (2, 3) first
            print(a, b)        # 2 3
            ```

            ### Dynamic typing
            Types belong to objects, not names. `x = 3` then `x = "three"` is legal; `type(x)` reports `str`. This is flexible but means typos and wrong types show up only when that line runs. **Type hints** like `age: int = 30` document intent and power editors and checkers such as mypy, but Python does not enforce them at runtime: `age: int = "old"` runs fine.

            ### Naming rules
            - Letters (including Unicode letters), digits and `_`; can't start with a digit: `2nd` is invalid, `second` is fine.
            - Case-sensitive: `Total` and `total` are two names.
            - Hard keywords (`if`, `for`, `class`, `None`, `True`...) are forbidden; `import keyword; keyword.kwlist` lists them.
            - **Soft keywords** `match`, `case`, `type` and `_` are only special in certain statements, so `type = 3` is legal (but shadows the built-in).
            - Avoid built-in names: `list`, `dict`, `str`, `sum`, `max`, `input`, `id`, `file`. Shadowing doesn't error until you call the built-in later.

            ### More assignment forms
            ```python
            x = y = 0               # both names -> the same 0
            width, height = 1920, 1080
            first, *middle, last = [1, 2, 3, 4, 5]
            print(middle)           # [2, 3, 4]  (always a list)
            total = 10
            total += 5              # total = total + 5 -> 15
            ```

            Unpacking needs the counts to match: `a, b = [1, 2, 3]` raises `ValueError: too many values to unpack`. With mutable values, `x = y = []` creates one list with two names; write `x, y = [], []` for two lists. On a list, `+=` mutates in place (like `.extend`), so aliases see it, while `x = x + [4]` builds a new list.

            ### Identity
            `id(obj)` gives an object's identity (its address in CPython). `a is b` is `id(a) == id(b)`. Use `is` only for singletons like `None`. CPython caches small ints (-5 to 256) and some strings, so `x is y` may be `True` for equal numbers and `False` for others. That's an implementation detail; for values always use `==`.

            ### Unbinding
            Using a name before assigning it raises `NameError`. `del x` removes the name (not necessarily the object; it's freed when no names refer to it).

            Use it when: always. Read every `=` as "this name now points to that object" and aliasing bugs stop being mysterious.
        """),
        interview=[
            card("Are Python variables boxes or labels?",
                 "Labels. A variable is a name bound to an object; assignment attaches the name and never copies. Several names can refer to one object, which matters when the object is mutable.",
                 twists=["After `a = [1]; b = a; a = a + [2]`, what is `b`? What if the last statement were `a += [2]`?"]),
            card("What's the difference between `is` and `==`?",
                 "`==` asks whether values are equal (calls `__eq__`). `is` asks whether both names refer to the same object. Use `is` for `None` and other singletons, `==` for everything else.",
                 twists=["`a = 256; b = 256; a is b` is `True`. Why might the same test with 1000 give `False`, and why shouldn't you care?"],
                 trap=True),
            card("How do you swap two variables in Python, and why does it work?",
                 "`a, b = b, a`. The right side is evaluated first into a tuple `(b, a)`, then unpacked into the names, so no temporary variable is needed.",
                 twists=["What does `a, b = b, a + b` compute when `a, b = 1, 2`?"]),
            card("What does `first, *rest = \"abc\"` give?",
                 "`first` is `'a'` and `rest` is `['b', 'c']`. The starred target always collects into a list, even from a string or tuple, and can be empty.",
                 twists=["What does `*a, = range(3)` do?", "Can you have two starred names in one assignment?"]),
            card("Does Python enforce type hints?",
                 "No. Annotations are stored (in `__annotations__`) and used by editors and checkers like mypy or pyright, but the interpreter doesn't check them when assigning or calling.",
                 trap=True),
        ],
        checks=[
            predict(
                """
                a = [1, 2]
                b = a
                b.append(3)
                a = [9]
                print(a, b)
                """,
                ["[9] [1, 2, 3]", "[9] [9]", "[9] [1, 2]", "[1, 2, 3] [1, 2, 3]"], 0,
                "`append` mutates the shared list, so `b` sees `3`. Then `a = [9]` rebinds only `a`.",
            ),
            predict(
                """
                a, b = 1, 2
                a, b = b, a + b
                print(a, b)
                """,
                ["2 3", "2 4", "1 3", "2 2"], 0,
                "The right side `(b, a + b)` is `(2, 3)` before any name changes.",
            ),
            predict(
                """
                x = y = []
                x.append("hi")
                print(y)
                """,
                ["['hi']", "[]", "Error: NameError", "None"], 0,
                "Chained assignment binds both names to the same list.",
            ),
            review(
                "An AI wrote this helper. What goes wrong when it runs?",
                """
                def unique_words(text):
                    list = text.split()
                    seen = set(list)
                    return list(seen)
                """,
                ["Line 2: naming a variable `list` shadows the built-in, so line 4 raises TypeError",
                 "Line 3: `set()` can't take a list",
                 "Line 2: `split()` needs a separator argument",
                 "Nothing is wrong"], 0,
                "Inside the function `list` now means the local list, and calling a list raises `TypeError: 'list' object is not callable`. Rename it `words`.",
            ),
        ],
        skill="py-basics",
        docs="https://docs.python.org/3/reference/simple_stmts.html#assignment-statements",
    ),
    topic(
        "basics-numbers", "Numbers and arithmetic", "core", 3, 4, 20,
        covers=[
            "int is exact and unbounded; float is a 64-bit binary approximation",
            "Literals: 1_000_000, 0b/0o/0x, 1e3; bin(), hex()",
            "Operators + - * / // % ** and that / always returns float",
            "Mixing int and float gives float",
            "Precedence: ** binds tighter than unary minus; ** is right-associative",
            "Floor division and modulo with negatives; divmod()",
            "int() truncates toward zero; math.floor/ceil",
            "round() uses banker's rounding; round(2.675, 2) and float representation",
            "0.1 + 0.2 != 0.3; math.isclose()",
            "inf and nan; nan != nan",
            "ZeroDivisionError",
            "abs(), pow(base, exp, mod), math module",
            "decimal.Decimal and fractions.Fraction for exact work; money in integer cents",
            "int/str conversion limit of 4300 digits (3.11+)",
        ],
        brief=md(r"""
            - `int` is exact and never overflows: `2 ** 100` just works. `float` is approximate: `0.1 + 0.2` is `0.30000000000000004`.
            - `/` always gives a float (`6 / 3` is `2.0`). `//` floors, `%` is the remainder, `**` is power.
            - Floor goes toward minus infinity: `-7 // 2` is `-4`, and `-7 % 2` is `1`.
            - `-2 ** 2` is `-4` (power first); `2 ** 3 ** 2` is `512` (right to left).
            - `int(-3.9)` is `-3`: it truncates. `round(2.5)` is `2`: ties go to even.
            - Compare floats with `math.isclose(a, b)`, not `==`.
            - Write big numbers as `1_000_000`; `0b1010`, `0x1F` for binary and hex.
            - For money use integer cents or `Decimal`.
            - **Trap:** expecting `round(2.5)` to be `3`.
        """),
        deep=md(r"""
            ### Two main number types
            - **int**: whole numbers of any size. Python grows them as needed, so there's no overflow: `2 ** 200` is exact.
            - **float**: an IEEE 754 double (about 15-17 significant digits). It stores binary fractions, and most decimals (0.1, 0.2) have no exact binary form.
            - `complex` exists too (`3 + 4j`), mostly for science work.

            Mixing them promotes to float: `3 + 1.0` is `4.0`. Literals: `1_000_000` (underscores are ignored), `1e3` (a float, `1000.0`), `0b101`, `0o17`, `0xff`. `bin(10)` is `'0b1010'`, `hex(255)` is `'0xff'`.

            ### Operators
            - `/` true division, always a float: `7 / 2` is `3.5`, `6 / 3` is `2.0`
            - `//` floor division: `7 // 2` is `3`
            - `%` remainder: `7 % 2` is `1`
            - `**` power: `2 ** 10` is `1024`

            Precedence, high to low: `**`, then unary `-`, then `* / // %`, then `+ -`. Two surprises follow: `-2 ** 2` is `-(2 ** 2)` = `-4`, and `**` groups right to left, so `2 ** 3 ** 2` is `2 ** 9` = `512`. Use parentheses when in doubt.

            ### Negative numbers
            `//` rounds **down** (toward minus infinity), and `%` takes the **sign of the divisor**. They always satisfy `a == (a // b) * b + a % b`.

            ```python
            print(-7 // 2, -7 % 2)    # -4 1
            print(7 // -2, 7 % -2)    # -4 -1
            print(divmod(-7, 2))      # (-4, 1)
            ```

            This differs from C and Java (which truncate), and it's why `n % 2 == 1` correctly detects odd negatives in Python.

            `int()` on a float **truncates toward zero**: `int(-3.9)` is `-3`. For floor and ceiling use `math.floor` and `math.ceil`.

            ### Rounding
            `round(x)` uses **round half to even** ("banker's rounding") so ties don't bias totals upward: `round(0.5)` is `0`, `round(1.5)` is `2`, `round(2.5)` is `2`. With digits, the float's real value matters: `round(2.675, 2)` is `2.67` because 2.675 is stored as 2.67499999...

            ### Float comparison and special values
            ```python
            import math
            print(0.1 + 0.2 == 0.3)               # False
            print(math.isclose(0.1 + 0.2, 0.3))   # True
            ```

            `float("inf")` is larger than every number; `float("nan")` (not a number) is not equal even to itself, so test it with `math.isnan`. Dividing by zero (`1 / 0`, `1 // 0`, `1 % 0`) raises `ZeroDivisionError`; floats don't silently produce `inf`.

            ### Useful built-ins
            `abs(-4)` is `4`; `pow(2, 10, 1000)` computes `2 ** 10 % 1000` efficiently (modular power, used in hashing and crypto); `max`, `min`, `sum` work on numbers; `math.sqrt`, `math.gcd`, `math.pi`.

            ### Exact arithmetic
            For money, floats drift. Store **integer cents**, or use `decimal.Decimal("0.10")` (build from a string, not a float). `fractions.Fraction(1, 3)` keeps exact ratios.

            Since 3.11, converting a huge int to or from `str` beyond 4300 digits raises `ValueError` (a denial-of-service guard); `sys.set_int_max_str_digits` changes it.

            Use it when: any arithmetic. Pick `//` and `%` for counting and indexing, `/` for measurements, `Decimal` or cents for money.
        """),
        interview=[
            card("Why is `0.1 + 0.2 != 0.3`?",
                 "Floats are binary fractions, and 0.1 and 0.2 have no exact binary form, so each is stored slightly off and the sum is `0.30000000000000004`. Compare with `math.isclose` and use `Decimal` or integer cents when exactness matters.",
                 twists=["Would `Decimal(0.1) + Decimal(0.2) == Decimal(0.3)` be True? Why not?"]),
            card("What do `-7 // 2` and `-7 % 2` return?",
                 "`-4` and `1`. Floor division rounds toward minus infinity, and the remainder takes the divisor's sign so that `(a // b) * b + a % b == a` holds.",
                 twists=["Does `n % 2 == 1` work for negative odd numbers in Python? Would it in Java?"], trap=True),
            card("What does `round(2.5)` return, and why?",
                 "`2`. Python rounds ties to the nearest even number (banker's rounding) to avoid upward bias. `round(3.5)` is `4`.",
                 twists=["Why is `round(2.675, 2)` `2.67` and not `2.68`?"], trap=True),
            card("How is `int(-3.7)` different from `math.floor(-3.7)` and `-3.7 // 1`?",
                 "`int` truncates toward zero, giving `-3`. `math.floor` gives `-4` (an int). `-3.7 // 1` also floors but returns a float, `-4.0`."),
            card("Can a Python int overflow?",
                 "No. `int` has arbitrary precision and grows as needed; only memory limits it. Floats can overflow to `inf` or raise `OverflowError` (e.g. `2.0 ** 10000`).",
                 twists=["What does `-2 ** 2` evaluate to?"]),
        ],
        checks=[
            predict(
                "print(-7 // 2, int(-3.5), round(2.5), round(3.5))",
                ["-4 -3 2 4", "-3 -3 3 4", "-4 -4 2 4", "-4 -3 3 4"], 0,
                "`//` floors to -4, `int` truncates to -3, and `round` sends ties to even: 2 and 4.",
            ),
            predict(
                "print(0.1 + 0.2 == 0.3, -2 ** 2, 2 ** 3 ** 2)",
                ["False -4 512", "True 4 64", "False 4 512", "False -4 64"], 0,
                "Float error makes the first False; `**` binds tighter than unary minus and groups right to left.",
            ),
            review(
                "An AI wrote this to test for odd numbers. Is there a bug?",
                """
                def is_odd(n):
                    return n % 2 == 1
                """,
                ["Fails for negative numbers like -3",
                 "Fails for 0",
                 "Should use `//` instead of `%`",
                 "Nothing is wrong"], 3,
                "In Python `%` takes the divisor's sign, so `-3 % 2` is `1`. The same code in C or Java would fail for negatives.",
            ),
            review(
                "An AI wrote this to average quiz scores. What's wrong?",
                """
                def average(scores):
                    return sum(scores) // len(scores)
                """,
                ["Line 2: `//` floors, so `average([1, 2])` returns 1 instead of 1.5",
                 "Line 2: `sum` only works on floats",
                 "Line 2: `len` counts characters, not items",
                 "Nothing is wrong"], 0,
                "Use `/` for an average. It also raises `ZeroDivisionError` for an empty list, which needs a decision.",
            ),
        ],
        skill="py-basics",
        docs="https://docs.python.org/3/library/stdtypes.html#numeric-types-int-float-complex",
    ),
    topic(
        "basics-bool-none", "Booleans, None, truthiness and logic operators", "core", 3, 4, 20,
        covers=[
            "True and False; bool is a subclass of int (True == 1)",
            "Comparison operators return bools: == != < > <= >=",
            "Chained comparisons: 1 < x < 10 and their hidden `and`",
            "Comparing across types: 1 == 1.0, 1 != '1', 1 < 'a' raises TypeError",
            "None: the single 'no value' object, default return of functions",
            "Test None with `is None`, not `== None`",
            "Truthiness: the falsy values; everything else is truthy",
            "bool() conversion; bool('False') is True",
            "not, and, or and their precedence (not > and > or)",
            "Short-circuit evaluation",
            "and/or return one of their operands, not necessarily a bool",
            "`x or default` pitfall when 0 or '' is valid",
            "any() and all(), including on empty input",
            "Custom objects decide truthiness via __bool__ / __len__",
        ],
        brief=md(r"""
            - `True` and `False` are a kind of int: `True + True` is `2`, so `sum(flags)` counts the `True`s.
            - Comparisons give bools. They chain: `0 < x < 10` means `0 < x and x < 10`.
            - `None` means "no value". Functions without `return` give `None`. Test it with `x is None`.
            - **Falsy:** `False`, `None`, `0`, `0.0`, `""`, `[]`, `{}`, `set()`, `range(0)`. Everything else is truthy, including `"0"`, `"False"`, `[0]`.
            - Priority: `not`, then `and`, then `or`.
            - `and`/`or` stop early (short-circuit) and return an **operand**: `"" or "guest"` is `"guest"`; `0 and 5` is `0`.
            - `any([])` is `False`; `all([])` is `True`.
            - **Trap:** `count = count or 10` replaces a valid `0` with `10`.
        """),
        deep=md(r"""
            ### Booleans are numbers
            `bool` has two values, `True` and `False`, and is a subclass of `int`: `True == 1`, `False == 0`. Handy: `sum(x > 0 for x in nums)` counts positives. Odd: `{1: "a", True: "b"}` is a one-key dict, because `1` and `True` are equal and hash the same.

            ### Comparisons
            `==`, `!=`, `<`, `>`, `<=`, `>=` return bools. They **chain**: `a < b < c` means `a < b and b < c`, with `b` evaluated once. Any operator chains, which gives puzzles:

            ```python
            print(1 < 3 > 2)                  # True: 1 < 3 and 3 > 2
            print(False == False in [False])  # True: (False == False) and (False in [False])
            ```

            Across types: `1 == 1.0` is `True`, `1 == "1"` is `False` (no error), but ordering unrelated types fails: `1 < "a"` raises `TypeError`, as does `None < 1`.

            ### None
            `None` is the one object of type `NoneType`, used for "nothing here": a missing optional argument, a function that returns nothing, a lookup that found nothing (`d.get("k")`). Check it with **`is None`**. `== None` usually works, but a class can override `==`, and `is` is faster and states intent.

            A very common crash: `AttributeError: 'NoneType' object has no attribute ...`. Some function you trusted returned `None`, often because it forgot `return`, or you used a method like `list.sort()` that returns `None`.

            ### Truthiness
            Any object can stand in a condition. Python calls `bool(obj)`:
            - Falsy: `False`, `None`, zero of any number type, empty strings and containers, `range(0)`.
            - Truthy: everything else. `bool("False")`, `bool("0")`, `bool([0])`, `bool(" ")` are all `True`.

            Your own classes are truthy unless they define `__bool__`, or `__len__` returning 0. So `if items:` reads "if the list isn't empty", the idiomatic form.

            ### Logic operators
            Precedence is `not` > `and` > `or`, so `a or b and c` means `a or (b and c)`.

            They **short-circuit**: `and` stops at the first falsy operand, `or` at the first truthy one. Whatever they stop on is **returned as is**:

            ```python
            print(0 or "" or [] or "x")   # x   (first truthy)
            print(3 and 0 and 5)          # 0   (first falsy)
            print(3 and 5)                # 5   (all truthy: last one)
            print(not "")                 # True (not always returns a bool)
            ```

            Short-circuiting guards risky checks: `if user and user.is_admin:` never touches `.is_admin` on `None`. `if n != 0 and total / n > 2:` never divides by zero.

            `name = name or "guest"` is a neat default, but it treats every falsy value as missing. For `retries = retries or 3`, a deliberate `0` becomes `3`. When `0`, `""` or `[]` are valid, write `retries = 3 if retries is None else retries`.

            ### any and all
            `any(it)` is `True` if some element is truthy; `all(it)` if every element is. Both short-circuit. On empty input `any` is `False` and `all` is `True` (nothing violates the rule), which surprises people validating empty forms.

            Use it when: writing any condition. Rely on truthiness for "empty or not", `is None` for "missing", and remember `and`/`or` return operands.
        """),
        interview=[
            card("What do `and` and `or` return?",
                 "One of their operands, not necessarily a bool. `or` returns the first truthy operand or the last one; `and` returns the first falsy operand or the last one. Only `not` always returns `True`/`False`.",
                 twists=["What is `[] or {} or 0`?", "What does `print(None and 1/0)` do?"], trap=True),
            card("List Python's falsy values.",
                 "`False`, `None`, numeric zeros (`0`, `0.0`, `0j`, `Decimal(0)`), empty sequences and collections (`''`, `[]`, `()`, `{}`, `set()`, `range(0)`), and objects whose `__bool__` returns False or `__len__` returns 0.",
                 twists=["Which is truthy: `\"0\"`, `0.0`, `[[]]`, `\" \"`?"]),
            card("Why write `x is None` instead of `x == None`?",
                 "`None` is a singleton, so identity is the exact test. `==` can be overridden by a class (NumPy arrays return arrays from `==`), and `is` is faster and clearer."),
            card("How does `1 < x < 10` evaluate?",
                 "As `1 < x and x < 10`, with `x` evaluated once, short-circuiting if the first part is False. Every comparison operator chains this way, including `==`, `in` and `is`.",
                 twists=["What does `False == False in [False]` return and why?"], trap=True),
            card("What do `any([])` and `all([])` return?",
                 "`False` and `True`. `any` needs at least one truthy element; `all` is vacuously true when there is nothing to fail.",
                 twists=["A validator does `if all(field.strip() for field in fields): save()`. What happens if `fields` is empty?"]),
        ],
        checks=[
            predict(
                'print(0 or "" or [] or "x", 3 and 0 and 5, not "")',
                ["x 0 True", "True False True", "x 5 True", "x 0 False"], 0,
                "`or` returns the first truthy operand, `and` the first falsy one; `not` always returns a bool.",
            ),
            predict(
                "print(1 < 2 < 3, 3 > 2 > 2, 1 == 1.0 == True)",
                ["True False True", "True True True", "True False False", "Error: TypeError"], 0,
                "Chains expand with `and`: `3 > 2 and 2 > 2` is False. `1`, `1.0` and `True` are all equal.",
            ),
            predict(
                "print(True + True, sum([3 > 1, 2 > 5, 0 == 0]))",
                ["2 2", "True 2", "2 3", "Error: TypeError"], 0,
                "`bool` is a subclass of `int`, so `True + True` is 2 and summing bools counts the Trues.",
            ),
            review(
                "An AI wrote this setter for a media player. What's the bug?",
                """
                def set_volume(level=None):
                    level = level or 50
                    return level
                """,
                ["Line 2: `set_volume(0)` returns 50 because 0 is falsy",
                 "Line 1: default must not be `None`",
                 "Line 2: `or` returns a bool, not a number",
                 "Nothing is wrong"], 0,
                "Muting is impossible. Use `50 if level is None else level` so only a missing value gets the default.",
            ),
        ],
        skill="py-conditions",
        docs="https://docs.python.org/3/library/stdtypes.html#truth-value-testing",
    ),
    topic(
        "basics-operators", "Operators and precedence", "core", 3, 4, 20,
        covers=[
            "The precedence ladder: brackets and calls, **, unary, * / // % @, + -, shifts, &, ^, |, comparisons, not, and, or, if-else, lambda, :=",
            "Maths before comparisons before logic; brackets whenever a reader would pause",
            "All comparisons (including in, is) share one level and chain",
            "not binds looser than comparisons: not a == b; prefer != and not in",
            "and/or short-circuit and return operands (detail in Booleans)",
            "in / not in on str, list, tuple, set and dict (keys), and their speed",
            "is / is not vs ==; SyntaxWarning for is with a literal",
            "Augmented assignment: right side first, in place for mutables, no ++ or --",
            "The tuple += trap: TypeError after the list already changed",
            "Walrus := in if, while and comprehensions; parentheses; the precedence trap",
            "Conditional expressions: low precedence, chains group right",
            "Bitwise & | ^ ~ << >> on ints and sets; pandas masks need brackets",
        ],
        brief=md(r"""
            - Python applies operators by a fixed ladder, high to low: brackets and calls, `**`, unary `-`, `* / // %`, `+ -`, bitwise, comparisons, `not`, `and`, `or`, `x if c else y`, `:=`.
            - Maths before comparing, comparing before logic: `a + 1 > b and ok` needs no brackets.
            - `not a == b` means `not (a == b)`. Write `a != b` and `x not in items` instead.
            - `in` checks substrings in `str`, keys in `dict`. Instant on sets and dicts, a scan on lists.
            - `is` checks identity. Use it for `None`, `==` for values.
            - `x += 1` is the only way to increment; Python has no `++`.
            - `:=` assigns inside an expression: `if (n := len(items)) > 10:`.
            - `&` and `|` bind tighter than `==`, so pandas filters need `(a > 1) & (b < 2)`.
            - **Trap:** `if n := len(items) > 10:` stores `True` in `n`, not the length.
        """),
        deep=md(r"""
            ### Why there's a ladder
            A line like `price * qty + 40 > budget or qty == 0` could be read several ways. Python settles it with a fixed precedence order, so the same line always means the same thing. You don't need to memorise every rung, just the shape:

            1. Brackets, calls, indexing, attributes: `f(x)`, `a[i]`, `obj.name`
            2. `**` (see *Numbers* for why `-2 ** 2` is `-4`)
            3. Unary `-x`, `+x`, `~x`
            4. `*`, `/`, `//`, `%`, and `@` (matrix multiply, used by NumPy)
            5. `+`, `-`
            6. Shifts `<<` `>>`, then `&`, then `^`, then `|`
            7. Comparisons: `<` `<=` `==` `!=` `>` `>=` `in` `not in` `is` `is not`
            8. `not`, then `and`, then `or`
            9. `x if cond else y`, then `lambda`, then `:=` (lowest)

            ```python
            price, qty, budget = 120, 3, 400
            print(price * qty + 40 > budget or qty == 0)   # False
            # read as: (((price * qty) + 40) > budget) or (qty == 0)
            ```

            Maths, then comparisons, then logic: that's the order you'd say it aloud, so most lines need no brackets. Add them anyway when you mix `and` with `or`, or when a reader would stop to think.

            ### Comparisons and not
            Every comparison operator sits on the same rung, and they **chain**: `a < b == c` means `a < b and b == c` (*Booleans, None and truthiness* covers chaining, short-circuiting and how `and`/`or` return operands). Since `in` and `is` are comparisons too, they chain in odd ways: `1 in [1] == True` is `(1 in [1]) and ([1] == True)`, which is `False`.

            `not` is *below* comparisons, so `not a == b` is `not (a == b)`, while `a == not b` is a `SyntaxError`. Prefer `a != b` and `x not in items`; they give the same results as `not a == b` and `not x in items` and read better.

            ### in and is
            `x in container` asks the container to decide:
            - `str`: substring test, so `"" in "abc"` is `True`.
            - `list`, `tuple`: compares with every item, O(n).
            - `set`, `dict`: a hash lookup, O(1) on average. A dict checks **keys**: `3 in {"a": 3}` is `False`.

            `is` compares identity, `==` compares value (see *Variables*). Keep `is` for `None`. Since 3.8, writing `x is 5` compiles with a `SyntaxWarning` that suggests `==`.

            ### Augmented assignment
            Every binary operator has an `op=` form: `+=`, `-=`, `*=`, `//=`, `%=`, `**=`, `|=` and so on. The right side is evaluated first, as a whole: `x *= 2 + 3` multiplies by 5. On mutable objects it works **in place**, so `items += [4]` extends the same list and every alias sees it.

            There's no `++` or `--`. `count++` is a `SyntaxError`, and `++count` is legal but does nothing: it's unary plus applied twice.

            A classic interview trap:

            ```python
            t = ([1, 2], "x")
            t[0] += [3]     # TypeError: 'tuple' object does not support item assignment
            print(t[0])     # [1, 2, 3]  (the list changed anyway)
            ```

            `+=` first extends the list in place, then tries to store the result back into slot 0 of the tuple, and that store fails.

            ### The walrus operator
            `name := expr` (3.8+) assigns **and** gives back the value, so you can test a result and keep it in one step:

            ```python
            words = ["chai", "samosa", "jalebi", "vada"]
            if (n := len(words)) > 3:
                print(n, "items")                     # 4 items

            long = [k for w in words if (k := len(w)) > 4]
            print(long, k)                            # [6, 6] 4
            ```

            Rules: it needs brackets in most places (`x := 5` alone is a `SyntaxError`), it binds only a plain name, and inside a comprehension the name leaks into the surrounding scope (`k` above keeps the last value). Because `:=` is the lowest rung, `if n := len(words) > 3:` stores `True` in `n`.

            ### Conditional expressions and bitwise operators
            `a if cond else b` sits just above `lambda` (*if, elif, else* has the details). Chains group to the right: `"A" if m > 80 else "B" if m > 60 else "C"`.

            `&`, `|`, `^`, `~`, `<<`, `>>` work on the bits of ints (`6 & 3` is `2`, `~6` is `-7`, `1 << 4` is `16`) and on sets (`&` intersection, `|` union). They bind **tighter** than comparisons, which bites in pandas, where boolean columns are combined with `&` and `|` because `and`/`or` can't work on whole columns:

            ```python
            # df[df.age > 18 & df.city == "Pune"]      wrong: computes 18 & df.city first
            # df[(df.age > 18) & (df.city == "Pune")]  right
            ```

            Use it when: you read or write any expression with more than one operator. If a line makes you pause, add brackets; they cost nothing.
        """),
        interview=[
            card("What does `not x == y` mean, and is `x == not y` valid?",
                 "`not` has lower precedence than comparisons, so `not x == y` is `not (x == y)`. `x == not y` is a `SyntaxError`; write `x == (not y)`.",
                 twists=["`not x in y` and `x not in y` give the same result. Why does PEP 8 prefer the second?"]),
            card("Python has no `++`. What do `++x` and `x++` do?",
                 "`++x` is unary plus applied twice, so it evaluates to `x` and changes nothing. `x++` is a `SyntaxError`. Use `x += 1`.",
                 twists=["A C programmer's loop uses `while i < n: ... ++i`. What happens when it runs?"], trap=True),
            card("What is the walrus operator and when is it useful?",
                 "`:=` assigns a value to a name inside an expression and returns it. It avoids computing something twice, as in `while (line := f.readline()):` or `[y for x in data if (y := clean(x))]`.",
                 twists=["What does `n` hold after `if n := len(data) > 10:`?",
                         "Why is a bare `x := 5` on its own line a `SyntaxError`?"]),
            card("`t = ([1, 2],)` and then `t[0] += [3]`. What happens?",
                 "It raises `TypeError` because tuples don't support item assignment, yet `t[0]` is now `[1, 2, 3]`. `+=` extends the list in place first, then fails storing it back into the tuple.",
                 twists=["Would `t[0].extend([3])` raise?", "Would `t[0] = t[0] + [3]` change the list?"], trap=True),
            card("Why does `df[df.age > 18 & df.marks > 60]` fail in pandas?",
                 "`&` binds tighter than `>`, so Python computes `18 & df.marks` and then a chained comparison over whole columns, which errors. Bracket each condition: `(df.age > 18) & (df.marks > 60)`.",
                 twists=["Why can't you use `and` between the two conditions instead of `&`?"]),
            card("How does `in` decide membership for a list, a set, a dict and a string?",
                 "A list or tuple compares with each item in turn (O(n)). A set or dict hashes the value and looks it up (O(1) average); a dict checks keys only. A string checks for a substring.",
                 twists=["Is `\"\" in \"abc\"` True?", "Why is `3 in {\"a\": 3}` False?"]),
        ],
        checks=[
            predict(
                "print(1 in [1] == True, not 1 == 2, 2 + 3 * 4 > 10 and 0)",
                ["True True False", "True False 0", "False True 0", "False True False"], 2,
                "`in` is a comparison, so it chains: `(1 in [1]) and ([1] == True)` is False. `not` applies to the whole `1 == 2`. `and` returns its last operand, `0`, when the first is true.",
            ),
            predict(
                """
                x = 10
                x *= 2 + 3
                x //= 4
                y = 5
                y = ++y
                print(x, y)
                """,
                ["12 6", "6 5", "Error: SyntaxError", "12 5"], 3,
                "The right side of `*=` is evaluated first, so `x` becomes 50, then 12. `++y` is unary plus twice, so `y` stays 5.",
            ),
            predict(
                """
                t = ([1, 2], "x")
                try:
                    t[0] += [3]
                except TypeError:
                    print("TypeError")
                print(t[0])
                """,
                ["TypeError\n[1, 2]", "TypeError\n[1, 2, 3]", "[1, 2, 3]", "Error: TypeError"], 1,
                "The list is extended in place before Python tries to store it back into the tuple. The store fails, but the list already changed.",
            ),
            fill(
                "A sensor feed needs each reading doubled once, then only the doubled values above 30 kept. Fill the blank.",
                """
                readings = [3, 18, 7, 25, 11]
                high = [d for r in readings if (d ____ r * 2) > 30]
                print(high, d)
                """,
                ["=", "==", ":=", "+="], 2,
                "Only `:=` can assign inside an expression. The name also leaks out of the comprehension, so `d` keeps the last value computed, 22. `=` and `+=` are syntax errors there, and `==` compares a name that doesn't exist.",
                expect="[36, 50] 22",
            ),
            order(
                "Arrange the lines to apply a 10% discount on orders of ₹500 or more, then print the total and two membership checks.",
                ['items = {"pen": 20, "book": 150, "bag": 600}',
                 "total = sum(items.values())",
                 "discount = 0.1 if total >= 500 else 0",
                 "total -= total * discount",
                 'print(f"{total:.2f}", "bag" in items, "pencil" not in items)'],
                "Each line needs the one before it. `in` on a dict checks keys, so both membership tests are True.",
                expect="693.00 True True",
            ),
            review(
                "An AI wrote this rule for a warehouse dashboard. Discontinued items with zero stock keep getting reordered. Why?",
                """
                def needs_restock(stock, reorder_level, is_discontinued):
                    return not is_discontinued and stock < reorder_level or stock == 0
                """,
                ["Line 2: `not` applies to the whole expression, so every result is flipped",
                 "Line 2: `<` is evaluated after `and`",
                 "Line 2: `and` binds tighter than `or`, so `or stock == 0` escapes the discontinued check",
                 "Nothing is wrong"], 2,
                "It reads as `(not discontinued and stock < level) or stock == 0`. Bracket the intent: `not is_discontinued and (stock < reorder_level or stock == 0)`. `not` binds only to `is_discontinued` here.",
            ),
            scenario(
                "In a notebook, `df[df.age > 18 & df.city == \"Pune\"]` raises an error instead of filtering adults from Pune. What's the fix?",
                ["Replace `&` with `and`",
                 "Bracket each condition: `df[(df.age > 18) & (df.city == \"Pune\")]`",
                 "pandas can't filter on two columns at once, so filter twice",
                 "Convert `city` to a category column first"], 1,
                "`&` binds tighter than `>` and `==`, so `18 & df.city` is computed first. Swapping in `and` fails too, because `and` needs one True/False, not a whole column.",
            ),
            predict(
                "print({1, 2, 3} & {2, 3, 4}, 6 & 3, 6 | 3, ~6)",
                ["{2, 3} 2 7 -7", "{1, 2, 3, 4} 2 7 -6", "{2, 3} 18 63 -7", "Error: TypeError"], 0,
                "On sets `&` is intersection. On ints it works bit by bit: 110 & 011 is 010 (2), 110 | 011 is 111 (7), and `~n` is `-n - 1`.",
            ),
        ],
        hook=hook(
            picture="Precedence is BODMAS from school maths, extended. Python does brackets, then powers, then multiply and divide, then add and subtract, then comparisons, then not, and, or. Just like in school, brackets beat everything, so you can always force the order you mean.",
            remember="Maths before comparisons, comparisons before not, and, or. When unsure, add brackets.",
        ),
        skill="py-basics",
        docs="https://docs.python.org/3/reference/expressions.html#operator-precedence",
    ),
    topic(
        "basics-strings", "Strings: indexing, slicing and immutability", "core", 3, 4, 20,
        covers=[
            "str is an immutable sequence of Unicode characters; no separate char type",
            "Quotes: single, double, triple-quoted multi-line strings",
            "Escape sequences \\n, \\t, \\\\, \\' and raw strings r'...'",
            "len() counts characters (code points), not bytes",
            "Indexing from 0 and negative indexes; IndexError",
            "Slicing [start:stop:step]: stop excluded, defaults, negative step, s[::-1]",
            "Out-of-range slices return '' instead of raising",
            "Immutability: item assignment fails; methods return new strings",
            "Concatenation +, repetition *, adjacent literal joining",
            "Building strings in a loop: += can be quadratic, use ''.join",
            "in for substring checks; iterating over characters",
            "Comparison is by code point: 'Z' < 'a', '10' < '9'; ord() and chr()",
            "encode() to bytes; len of text vs bytes",
            "Strings are hashable, so they work as dict keys",
        ],
        brief=md(r"""
            - A string is an ordered, **immutable** sequence of characters. `'hi'` and `"hi"` are the same; triple quotes (`'''...'''`) span lines.
            - Escapes: `\n` newline, `\t` tab, `\\` backslash. A raw string `r"C:\new"` keeps backslashes as typed.
            - Index from 0: `s[0]` is the first character, `s[-1]` the last. Past the end raises `IndexError`.
            - Slice with `s[start:stop:step]`; `stop` is **excluded**. `s[:3]` first three, `s[-2:]` last two, `s[::-1]` reversed.
            - Slices never raise: `"abc"[5:]` is `""`.
            - You can't change a string in place: `s[0] = "J"` is a `TypeError`. Build a new one.
            - `+` joins, `*` repeats, `"py" in "python"` checks substrings.
            - To build from many pieces, collect them and `"".join(parts)`.
            - **Trap:** `"10" < "9"` is `True`: strings compare character by character.
        """),
        deep=md(r"""
            ### What a string is
            `str` holds Unicode text: an ordered sequence of **code points** (characters). There's no separate "char" type; `s[0]` is just a string of length 1. `len("héllo")` is `5` characters, while `"héllo".encode("utf-8")` is 6 **bytes**, because `é` takes two bytes in UTF-8. Text is `str`; raw data from files and networks is `bytes`.

            Quotes: `'single'` and `"double"` are identical, so pick the one that avoids escaping (`"it's"`). Triple quotes keep line breaks. Adjacent literals merge at compile time: `"ab" "cd"` is `"abcd"`, handy for long strings inside brackets, and a classic bug when a comma is missing in a list of strings.

            Escapes start with a backslash: `\n`, `\t`, `\\`, `\'`, `\u00e9`. A **raw string** `r"..."` turns escapes off, which you want for Windows paths and regular expressions: `r"C:\new\table"`. A raw string can't end in a single backslash.

            ### Indexing and slicing
            ```python
            s = "python"
            #    012345      positive
            #   -6....-1     negative
            print(s[0], s[-1])        # p n
            print(s[1:4])             # yth   (indexes 1, 2, 3)
            print(s[:2], s[4:])       # py on
            print(s[::2], s[::-1])    # pto nohtyp
            ```

            - `stop` is excluded, so `s[a:b]` has `b - a` characters and `s[:k] + s[k:] == s` always.
            - Omitted `start`/`stop` mean "from the beginning"/"to the end" (reversed when `step` is negative).
            - Indexing out of range raises `IndexError`; slicing clamps silently: `s[10:]` is `""`, `s[-100:2]` is `"py"`.

            ### Immutability
            Once created, a string never changes:

            ```python
            s = "hello"
            s[0] = "J"            # TypeError: 'str' object does not support item assignment
            s = "J" + s[1:]       # build a new string and rebind the name
            ```

            Every method (`upper`, `replace`, `strip`) returns a **new** string. Why immutable? Strings can be dict keys and set members (their hash can't change), can be shared safely between names, and identical literals can be reused (interning).

            The cost: `+=` in a loop may copy the growing string every time, which is O(n²) in the worst case. CPython sometimes optimizes it in place, but don't rely on that (other Pythons don't). Collect pieces and join once:

            ```python
            parts = []
            for n in range(5):
                parts.append(str(n))
            print(",".join(parts))   # 0,1,2,3,4
            ```

            ### Operators and comparisons
            `"ab" + "cd"`, `"-" * 10`, `"th" in "python"` (substring check), `for ch in s:` (each character). `len(s)` is O(1).

            Comparison goes character by character by **code point**: `ord("A")` is 65, `ord("a")` is 97, `chr(97)` is `"a"`. So uppercase sorts before lowercase (`"Zebra" < "apple"`) and digit strings don't compare as numbers (`"10" < "9"`, because `"1" < "9"`). Convert to `int` first, or sort with `key=str.lower` for case-insensitive order.

            Use it when: any text work. Slice for parts, build new strings instead of editing, and `join` when assembling many pieces.
        """),
        interview=[
            card("Why are Python strings immutable, and what does it cost?",
                 "Immutability lets strings be hashed (dict keys, set members), shared between names safely and interned. The cost is that every change creates a new string, so repeated `+=` in a loop can be O(n²); use `''.join(parts)`.",
                 twists=["A function receives a string and calls `s.upper()`. Why doesn't the caller's string change?"]),
            card("How do you reverse a string?",
                 "`s[::-1]`: a slice with step -1 walks from the end to the start. `''.join(reversed(s))` also works.",
                 twists=["What does `s[::-2]` give for `\"python\"`?", "What is `s[-1:0:-1]` missing compared to `s[::-1]`?"]),
            card("Why does `s[10]` raise but `s[10:]` doesn't?",
                 "Indexing asks for one specific element, so a missing position is an error. Slicing describes a range and is clamped to the string's bounds, returning `''` when nothing is in range."),
            card("Why is `\"10\" < \"9\"` True?",
                 "Strings compare lexicographically by code point. The first characters differ (`'1'` < `'9'`), so the comparison is decided there. Convert to numbers to compare numerically.",
                 trap=True),
            card("`len(\"naïve\")` vs `len(\"naïve\".encode())`?",
                 "5 and 6. `len` on `str` counts code points; encoded to UTF-8, `ï` takes two bytes.",
                 twists=["Your API limits a field to 255 bytes. Is `len(text) <= 255` a safe check?"]),
        ],
        checks=[
            predict(
                """
                s = "python"
                print(s[1:4], s[-2:], s[::-2], len(s[10:]))
                """,
                ["yth on nhy 0", "yth on nhy Error", "pyth on nhy 0", "yth ho nhy 0"], 0,
                "Stop is excluded, `[-2:]` is the last two, step -2 walks back from the end, and an out-of-range slice is empty.",
            ),
            predict(
                """
                s = "hello"
                print(s.upper())
                s[0] = "J"
                print(s)
                """,
                ["HELLO\nError: TypeError", "HELLO\nJello", "HELLO\nhello", "Error: TypeError"], 0,
                "`upper()` returns a new string; item assignment on a string raises `TypeError`.",
            ),
            predict(
                'print("10" < "9", "Zebra" < "apple", "ab" "cd")',
                ["True True abcd", "False True abcd", "True False abcd", "True True ab cd"], 0,
                "Strings compare by code point, uppercase comes first, and adjacent literals join.",
            ),
            review(
                "An AI wrote this to turn values into a CSV row. What's wrong?",
                """
                def to_csv_row(values):
                    row = ""
                    for v in values:
                        row += str(v) + ","
                    return row
                """,
                ["It leaves a trailing comma; use `\",\".join(map(str, values))`",
                 "Line 4: `str(v)` fails on numbers",
                 "Line 2: strings must start as `None`",
                 "Nothing is wrong"], 0,
                "`to_csv_row([1, 2])` gives `'1,2,'`. `join` puts separators only between items and avoids repeated string copies. For real CSV with commas in values, use the `csv` module.",
            ),
        ],
        skill="py-strings",
        docs="https://docs.python.org/3/library/stdtypes.html#text-sequence-type-str",
    ),
    topic(
        "basics-string-methods", "String methods and f-string formatting", "core", 3, 5, 22,
        covers=[
            "Methods return new strings; the original never changes",
            "Case: lower, upper, title, capitalize, swapcase, casefold for caseless compare",
            "strip/lstrip/rstrip remove a set of characters; removeprefix/removesuffix (3.9+) remove an exact string",
            "split() vs split(sep), maxsplit, rsplit, splitlines, partition",
            "sep.join(iterable) and that items must be strings",
            "replace(old, new, count)",
            "find/rfind (-1) vs index (ValueError), count, startswith/endswith with a tuple",
            "Checks: isdigit, isalpha, isalnum, isspace, isupper; isdecimal vs isdigit vs isnumeric",
            "Padding: ljust, rjust, center, zfill",
            "f-strings: expressions, format spec width, alignment, fill, precision",
            "Format codes: .2f, thousands , and _, %, e, d, b, x, padding zeros",
            "!r, !s conversions and the = debug specifier",
            "Escaping braces {{ }}; 3.12 f-strings allow reused quotes, backslashes and comments (PEP 701)",
            "Older styles: str.format() and % formatting",
        ],
        brief=md(r"""
            - String methods **return a new string**; write `name = name.strip()`, not just `name.strip()`.
            - `lower()`, `upper()`, `title()`; `casefold()` for case-insensitive comparisons.
            - `strip()` trims whitespace. `strip("xy")` removes any of those **characters** from both ends. To remove an exact piece use `removeprefix`/`removesuffix`.
            - `split()` splits on runs of whitespace; `split(",")` on each comma (keeps empty pieces). `",".join(words)` reverses it.
            - `find` returns `-1` when missing; `index` raises `ValueError`. Also `count`, `replace`, `startswith(("http", "ftp"))`.
            - f-strings: `f"{price:,.2f}"` gives `1,234.50`; `f"{n:>5}"` right-aligns; `f"{x:.1%}"` percent; `f"{x=}"` for debugging.
            - **Trap:** `"www.cocoa.com".strip("w.com")` is `"a"`, not `"cocoa"`.
        """),
        deep=md(r"""
            Every method below leaves the original alone and returns a new string. Forgetting to assign the result is the most common string bug.

            ### Case
            `upper()`, `lower()`, `title()` ("hello world" -> "Hello World"), `capitalize()` (only the first letter), `swapcase()`. For comparing user input ignoring case, `casefold()` is stronger than `lower()`: `"Straße".casefold() == "strasse".casefold()` is `True`.

            ### Trimming
            `strip()`, `lstrip()`, `rstrip()` remove whitespace (spaces, tabs, newlines) from the ends. With an argument they remove **any character in that set**, not a substring:

            ```python
            url = "www.cocoa.com"
            print(url.strip("w.com"))                              # a
            print(url.removeprefix("www.").removesuffix(".com"))  # cocoa
            ```

            `removeprefix`/`removesuffix` (3.9+) remove an exact string once, if present.

            ### Splitting and joining
            ```python
            print(" a  b ".split())         # ['a', 'b']        runs of whitespace, ends ignored
            print("a,,b".split(","))        # ['a', '', 'b']    every comma counts
            print("k=v=w".split("=", 1))    # ['k', 'v=w']      maxsplit
            print("a.b.c".rsplit(".", 1))   # ['a.b', 'c']
            print("x: 1".partition(": "))   # ('x', ': ', '1')
            ```

            `splitlines()` splits on line endings (handles `\r\n`). `sep.join(items)` needs every item to be a `str`: `",".join([1, 2])` raises `TypeError`; use `",".join(map(str, nums))`.

            ### Searching and replacing
            - `s.find(sub)` returns the first index or `-1`; `s.index(sub)` raises `ValueError` instead. `rfind` searches from the right.
            - `s.count("an")` counts non-overlapping matches: `"banana".count("ana")` is `1`.
            - `s.replace("a", "o", 1)` replaces at most once.
            - `startswith` and `endswith` accept a tuple: `name.endswith((".jpg", ".png"))`.
            - `sub in s` is the readable way to ask "is it there?".

            ### Checks
            `isalpha()`, `isalnum()`, `isspace()`, `isupper()`, `islower()` return `False` on an empty string. Digits come in three widths: `isdecimal()` (0-9 and other scripts' decimal digits; what `int()` accepts), `isdigit()` (also superscripts like `²`), `isnumeric()` (also `½`, `五`). None of them accept `"-5"` or `"3.14"`, so to validate a number, try `int()` or `float()` and catch `ValueError`.

            ### Padding
            `"7".zfill(3)` is `'007'`; `"hi".center(6, "*")` is `'**hi**'`; `ljust`, `rjust` pad to a width.

            ### f-strings
            Prefix with `f` and put any expression in braces: `f"{name.title()} owes {total * 1.18:.2f}"`. After a colon comes the **format spec**: `[fill][align][width][,][.precision][type]`.

            ```python
            n = 1234567.891
            print(f"{n:,.2f}")       # 1,234,567.89
            print(f"{n:_.0f}")       # 1_234_568
            print(f"{42:>6}|")       # '    42|'   right-align in 6
            print(f"{'hi':*^6}")     # **hi**     fill with *, centre
            print(f"{7:03d}")        # 007
            print(f"{0.256:.1%}")    # 25.6%
            print(f"{255:b} {255:x}") # 11111111 ff
            print(f"{12345.678:.2e}") # 1.23e+04
            ```

            `!r` uses `repr()` (`f"{s!r}"` shows quotes and escapes); `f"{x=}"` prints `x=` plus the repr, for debugging. Literal braces are doubled: `f"{{id}}"` gives `{id}`. Since 3.12 (PEP 701) you can reuse the same quote type inside, use backslashes, and split expressions over lines: `f"{", ".join(names)}"` is valid.

            Older styles still appear in existing code: `"{} is {}".format(a, b)` and `"%s is %d" % (name, age)`. The `%` style is still the norm in `logging` calls.

            Use it when: cleaning input (`strip`, `casefold`), parsing simple text (`split`, `partition`) and producing output (f-strings).
        """),
        interview=[
            card("`strip(\"abc\")` vs `removeprefix(\"abc\")`?",
                 "`strip(\"abc\")` removes any of the characters a, b, c from both ends, repeatedly. `removeprefix(\"abc\")` removes the exact string `abc` once, only at the start.",
                 twists=["Why does `\"ending.txt\".rstrip(\".txt\")` return `'ending'` but `\"report.txt\".rstrip(\".txt\")` return `'repor'`?"], trap=True),
            card("`str.find` vs `str.index`?",
                 "Both return the first position of a substring. `find` returns `-1` if it's missing; `index` raises `ValueError`. `-1` is a valid index in Python, so an unchecked `find` result can silently pick the last character.",
                 twists=["`s[s.find(\":\") + 1:]` is used to take text after a colon. What happens when there's no colon?"]),
            card("What's the difference between `split()` and `split(\" \")`?",
                 "`split()` splits on runs of any whitespace and drops empty strings at the ends. `split(\" \")` splits on every single space, so double spaces and leading spaces create empty strings.",
                 twists=["What is `\"\".split()` vs `\"\".split(\",\")`?"]),
            card("Format 1234.5 as `1,234.50` and as a 10-wide right-aligned field.",
                 "`f\"{x:,.2f}\"` and `f\"{x:>10,.2f}\"`. The spec order is fill, align, width, grouping, precision, type.",
                 twists=["What does `f\"{x!r:>10}\"` do differently from `f\"{x:>10}\"` for a string?"]),
            card("What changed for f-strings in Python 3.12?",
                 "PEP 701 made them part of the real grammar: you can reuse the enclosing quote type inside braces, use backslashes and comments in expressions, nest arbitrarily and split expressions across lines."),
        ],
        checks=[
            predict(
                """
                url = "www.cocoa.com"
                print(url.strip("w.com"))
                print(url.removeprefix("www.").removesuffix(".com"))
                """,
                ["a\ncocoa", "cocoa\ncocoa", "coca\ncocoa", "a\nwww.cocoa"], 0,
                "`strip` removes any of the characters w . c o m from both ends until it hits `a`. The `remove*` methods cut exact text.",
            ),
            predict(
                """
                n = 1234567.891
                print(f"{n:,.2f}|{42:>5}|{0.256:.1%}|{'hi':*^6}")
                """,
                ["1,234,567.89|   42|25.6%|**hi**", "1234567.89|42   |25.6%|**hi**", "1,234,567.89|42|0.3%|hi****", "1,234,567.891|   42|25.6%|**hi**"], 0,
                "`,` groups thousands, `>5` right-aligns, `%` multiplies by 100, `*^6` centres with stars.",
            ),
            predict(
                'print("banana".find("x"), "banana".count("an"), "banana".index("x"))',
                ["Error: ValueError", "-1 2 -1", "-1 2\nError: ValueError", "-1 1\nError: ValueError"], 0,
                "All arguments are evaluated before `print` runs, and `index` raises `ValueError`, so nothing is printed.",
            ),
            review(
                "An AI wrote this to normalise tags. Users report tags still have spaces and capitals.",
                """
                def clean_tag(tag):
                    tag.strip().lower()
                    return tag
                """,
                ["Line 2: the new string is thrown away; it must be `tag = tag.strip().lower()`",
                 "Line 2: `lower()` must come before `strip()`",
                 "Line 2: `strip()` only removes newlines",
                 "Nothing is wrong"], 0,
                "Strings are immutable, so methods return new strings. Without assignment the result is discarded and the original is returned.",
            ),
        ],
        skill="py-strings",
        docs="https://docs.python.org/3/library/stdtypes.html#string-methods",
    ),
    topic(
        "basics-io", "input(), print() and type conversion", "core", 2, 4, 16,
        covers=[
            "print(*objects, sep, end, file, flush) and that print returns None",
            "Printing several values, empty print(), suppressing the newline",
            "input(prompt) always returns a str without the newline",
            "Converting with int(), float(), str(), bool()",
            "int() accepts surrounding whitespace but not '4.5'; int(float(s)); int(s, base)",
            "bool('False') is True",
            "ValueError on bad conversions and a retry loop with try/except",
            "Reading several values: input().split() and map(int, ...)",
            "EOFError when input runs out",
            "Fast input with sys.stdin for large data",
            "Printing to stderr",
            "Never eval() user input",
        ],
        brief=md(r"""
            - `print(a, b)` writes values separated by a space, then a newline. Change them with `sep=` and `end=`: `print(1, 2, sep="-", end="")`.
            - `input("Name: ")` shows a prompt and returns what was typed as a **string**, without the Enter.
            - Convert it: `int("42")`, `float("3.5")`. Bad text raises `ValueError`.
            - `int(" 42 ")` works (whitespace ignored); `int("4.5")` fails: use `int(float("4.5"))`. `int("ff", 16)` reads hex.
            - Several numbers on one line: `a, b = map(int, input().split())`.
            - `print` returns `None`: `x = print("hi")` stores nothing useful.
            - Never `eval(input())`: it runs whatever the user types.
            - **Trap:** `input()` gives `"18"`, so `age >= 18` is a `TypeError` until you convert.
        """),
        deep=md(r"""
            ### print
            The signature is `print(*objects, sep=" ", end="\n", file=sys.stdout, flush=False)`.

            ```python
            print("a", "b", 3)                 # a b 3
            print("a", "b", sep="-", end="!")  # a-b!   (no newline)
            print()                            # just a newline
            print("loading", end="", flush=True)  # show now, before a slow step
            ```

            `print` converts each object with `str()`. It writes to standard output and returns `None`. To report problems, write to standard error: `print("bad row", file=sys.stderr)` (after `import sys`). Errors then stay visible even when output is redirected to a file.

            ### input
            `input(prompt)` prints the prompt, waits for a line, and returns it as a `str` with the trailing newline removed. It never returns a number. If input ends (Ctrl-D, or a piped file runs out) it raises `EOFError`.

            ### Converting types
            - `int("42")` is `42`; leading/trailing whitespace is allowed (`int(" 42\n")`), as are underscores (`int("1_000")`).
            - `int("4.5")` raises `ValueError`. Go through float: `int(float("4.5"))` is `4`.
            - `int("ff", 16)` is `255`; `int("0b101", 0)` infers the base from the prefix.
            - `float("1e3")` is `1000.0`; `float("nan")` and `float("inf")` work.
            - `str(3.0)` is `"3.0"`; `repr` shows the developer view.
            - `bool(s)` is about emptiness, not meaning: `bool("False")` and `bool("0")` are `True`. Compare text instead: `s.strip().lower() in ("yes", "y", "true")`.

            ### Validating input
            Don't pre-check with `isdigit()` (it rejects `-5`). Try the conversion:

            ```python
            while True:
                text = input("Age: ")
                try:
                    age = int(text)
                    break
                except ValueError:
                    print("Please enter a whole number.")
            ```

            ### Several values per line
            ```python
            # user types: 3 4 5
            nums = list(map(int, input().split()))   # [3, 4, 5]
            a, b = input().split(",")                # needs exactly one comma
            ```

            ### Fast input
            In coding tests with large inputs, `input()` is slow line by line. Use `import sys` and `sys.stdin.readline()` (keeps the `\n`; strip it), or read everything at once with `data = sys.stdin.read().split()`.

            ### Never eval input
            `eval(input())` executes arbitrary Python: a user can type `__import__("os").system("rm -rf ~")`. To parse numbers use `int`/`float`; to parse literal lists or dicts safely use `ast.literal_eval`; for structured data use `json.loads`.

            Use it when: building small command-line programs and test harnesses. Convert at the boundary, validate with `try`, and keep the rest of the program working with real numbers.
        """),
        interview=[
            card("What type does `input()` return?",
                 "Always `str`, with the trailing newline stripped. Convert explicitly with `int()`, `float()` and so on, handling `ValueError` for bad input.",
                 twists=["`x = input(); print(x * 2)` and the user types 5. What's printed?"]),
            card("Why is `eval(input())` dangerous, and what do you use instead?",
                 "`eval` runs any expression, so a user can execute arbitrary code (delete files, read secrets). Use `int`/`float` for numbers, `ast.literal_eval` for Python literals, `json.loads` for JSON.",
                 trap=True),
            card("What does `print` return, and what do `sep` and `end` control?",
                 "`None`. `sep` is the string placed between arguments (default space); `end` is written after the last one (default newline).",
                 twists=["What does `print(print(\"a\"))` output?"]),
            card("Which of these raise: `int(\" 7 \")`, `int(\"7.0\")`, `int(7.9)`, `int(\"seven\")`?",
                 "`int(\"7.0\")` and `int(\"seven\")` raise `ValueError`. `int(\" 7 \")` is 7 (whitespace is allowed) and `int(7.9)` is 7 (truncation of a float).",
                 trap=True),
            card("How do you read many integers quickly in a coding test?",
                 "Read everything at once: `data = sys.stdin.read().split()` then `map(int, data)`, or use `sys.stdin.readline` per line. Line-by-line `input()` is noticeably slower for large inputs."),
        ],
        checks=[
            predict(
                """
                print("a", "b", sep="-", end="!")
                print("c")
                x = print("d")
                print(x)
                """,
                ["a-b!c\nd\nNone", "a-b!\nc\nd\nNone", "a b!c\nd\nd", "a-b!c\nd"], 0,
                "`end=\"!\"` replaces the newline, so `c` follows on the same line; `print` returns `None`.",
            ),
            predict(
                'print(int(" 42 ") + 1, float("1e3"), int("ff", 16), bool("False"))',
                ["43 1000.0 255 True", "Error: ValueError", "43 1000 255 False", "43 1e3 ff True"], 0,
                "`int` ignores surrounding whitespace, `float` reads scientific notation, base 16 reads hex, and any non-empty string is truthy.",
            ),
            review(
                "An AI wrote this age gate. What happens when it runs?",
                """
                age = input("Age: ")
                if age >= 18:
                    print("Welcome")
                """,
                ["Line 2: `input` returns a str, so comparing it to 18 raises TypeError",
                 "Line 2: should be `>` not `>=`",
                 "Line 1: `input` needs `int=True`",
                 "Nothing is wrong"], 0,
                "Convert at the boundary: `age = int(input(\"Age: \"))`, ideally in a `try` that handles `ValueError`.",
            ),
            review(
                "An AI wrote this calculator helper. What's the serious problem?",
                """
                text = input("Numbers, comma separated: ")
                nums = eval("[" + text + "]")
                print(sum(nums))
                """,
                ["Line 2: `eval` runs any code the user types",
                 "Line 3: `sum` can't add a list",
                 "Line 1: `input` can't read commas",
                 "Nothing is wrong"], 0,
                "Input like `__import__('os').system(...)` would execute. Parse instead: `[float(p) for p in text.split(\",\")]`.",
            ),
        ],
        skill="py-basics",
        docs="https://docs.python.org/3/library/functions.html#input",
    ),
    topic(
        "basics-conditions", "if, elif, else and conditional expressions", "core", 3, 4, 18,
        covers=[
            "if / elif / else syntax: colon and an indented block",
            "Indentation defines blocks; 4 spaces; empty block needs pass",
            "Only the first true branch runs; order of elif matters",
            "Conditions use truthiness: if items:, if not name:",
            "Combining with and / or / not, and parentheses for clarity",
            "The `x == 1 or 2` bug and membership tests with in",
            "Nested if vs combined conditions; guard clauses and early return",
            "Covering every case: missing else and boundary values",
            "Conditional expression: a if cond else b, and its low precedence",
            "Dict lookup instead of a long elif chain",
            "match/case exists (3.10+) for structural matching",
        ],
        brief=md(r"""
            - `if cond:` then an indented block (4 spaces). Add `elif other:` and `else:` as needed.
            - Python checks branches top to bottom and runs **only the first** true one.
            - So order matters: test `score >= 90` before `score >= 60`.
            - Any value works as a condition: `if items:` means "not empty", `if not name:` means "empty or None".
            - Compare against several values with `in`: `if day in ("Sat", "Sun"):`.
            - One-line choice: `label = "even" if n % 2 == 0 else "odd"`.
            - An empty block is a syntax error; write `pass` as a placeholder.
            - **Trap:** `if x == 1 or 2:` is always true. It means `(x == 1) or 2`.
        """),
        deep=md(r"""
            ### The shape
            ```python
            temp = 31
            if temp > 35:
                print("stay inside")
            elif temp > 25:
                print("t-shirt weather")    # this one runs
            elif temp > 15:
                print("light jacket")       # true too, but skipped
            else:
                print("coat")
            ```

            - The colon starts a block; the block is everything indented under it. Python uses indentation instead of braces, so it must be consistent (4 spaces, never mixed with tabs).
            - Branches are tested in order and the first true one wins; the rest are skipped even if also true. Put the narrowest or highest thresholds first.
            - `elif` and `else` are optional. Without `else`, nothing happens when no branch matches.
            - A block can't be empty. `pass` does nothing and keeps the parser happy while you sketch code.

            ### What counts as true
            The condition doesn't need to be a bool; Python uses truthiness. Idiomatic forms:

            ```python
            if cart:                 # cart is non-empty
            if not username:         # "" or None
            if user is None:         # specifically missing
            ```

            Use the explicit `is None` when `0` or `""` is a legitimate value.

            ### Combining conditions
            `and`, `or`, `not` combine tests. Add parentheses whenever mixing `and` with `or`; readers shouldn't need to recall precedence.

            The classic bug:

            ```python
            color = "blue"
            if color == "red" or "green":   # (color == "red") or "green" -> "green" is truthy
                print("warm")               # always prints
            if color in ("red", "green"):   # correct
                print("warm")
            ```

            ### Flattening nested ifs
            Deep nesting hides logic. Combine conditions, or return early (a **guard clause**):

            ```python
            def discount(user, total):
                if user is None:
                    return 0
                if not user.is_member:
                    return 0
                return 0.1 * total if total > 1000 else 0.05 * total
            ```

            Each guard handles one exit, and the main rule sits at the bottom, unindented.

            ### Boundaries
            Most `if` bugs are at the edges. With `if w < 1 ... elif w < 5 ... elif w > 5`, the value `5` matches nothing. Check every boundary value and make sure the last branch is a plain `else` when every input must be handled.

            ### Conditional expressions
            `value_if_true if condition else value_if_false` is an expression, so it can sit inside assignments, f-strings and arguments: `print(f"{n} item{'s' if n != 1 else ''}")`. It has very low precedence: `"a" + "b" if flag else "c"` means `("a" + "b") if flag else "c"`. Keep it to simple choices; nesting them is hard to read.

            ### Replacing long chains
            When each branch just maps a key to a value, a dict is clearer and faster:

            ```python
            prices = {"S": 199, "M": 249, "L": 299}
            price = prices.get(size, 0)      # default for unknown sizes
            ```

            Python 3.10+ also has `match`/`case` for matching the shape of data (covered later); for plain comparisons, `if`/`elif` is still the tool.

            Use it when: any decision. Order branches from most specific to least, test the boundaries, and prefer guards over nesting.
        """),
        interview=[
            card("Why does `if x == 1 or 2:` always run?",
                 "It parses as `(x == 1) or 2`. When the comparison is False, `or` returns `2`, which is truthy. Write `x in (1, 2)` or `x == 1 or x == 2`.",
                 twists=["What does `if name == \"admin\" or \"root\":` do for `name = \"guest\"`?"], trap=True),
            card("What does `\"a\" + \"b\" if False else \"c\"` evaluate to?",
                 "`'c'`. The conditional expression has lower precedence than `+`, so the true branch is the whole `\"a\" + \"b\"`.",
                 trap=True),
            card("What's a guard clause and why use it?",
                 "An early `return` (or `continue`/`raise`) that handles an invalid or trivial case at the top of a function. It removes nesting so the main logic reads straight down.",
                 twists=["Rewrite three nested `if`s that each check one precondition."]),
            card("When would you replace an `if/elif` chain with a dict?",
                 "When each branch maps an input to a value or a function with no other logic. `table.get(key, default)` is shorter, O(1), and the data can be changed without touching control flow.",
                 twists=["How would you handle 'unknown key' with a dict dispatch?"]),
            card("Python has no `switch`. What do you use?",
                 "`if/elif` chains, a dict lookup, or since 3.10 the `match` statement, which matches literals and also the structure of sequences, mappings and objects."),
        ],
        checks=[
            predict(
                """
                score = 85
                if score >= 60:
                    grade = "C"
                elif score >= 80:
                    grade = "A"
                else:
                    grade = "F"
                print(grade)
                """,
                ["C", "A", "F", "CA"], 0,
                "The first true branch wins. `85 >= 60` is true, so the `elif` is never checked. Test higher thresholds first.",
            ),
            predict(
                """
                x = 0
                print("yes" if x == 1 or 2 else "no")
                print("a" + "b" if x else "c")
                """,
                ["yes\nc", "no\nc", "yes\nabc", "no\nab"], 0,
                "`x == 1 or 2` returns 2, which is truthy. The conditional expression covers the whole `\"a\" + \"b\"`, and `x` is 0, so `c`.",
            ),
            review(
                "An AI wrote this shipping calculator. Which input breaks it?",
                """
                def shipping_cost(weight_kg):
                    if weight_kg < 1:
                        return 50
                    elif weight_kg < 5:
                        return 80
                    elif weight_kg > 5:
                        return 120
                """,
                ["Exactly 5 kg: no branch matches, so it returns None",
                 "0 kg: the first branch fails",
                 "Weights over 100 kg: they return 80",
                 "Nothing is wrong"], 0,
                "`< 5` and `> 5` both skip 5. Make the last branch a plain `else` so every input is handled.",
            ),
        ],
        skill="py-conditions",
        docs="https://docs.python.org/3/reference/compound_stmts.html#the-if-statement",
    ),
    topic(
        "basics-loops", "for, while, range, break, continue and loop else", "core", 3, 5, 24,
        covers=[
            "for iterates over any iterable directly (strings, lists, dicts, files)",
            "range(stop), range(start, stop, step): stop excluded, negative step, lazy and O(1) memory",
            "enumerate(start=) instead of range(len(...))",
            "zip to walk sequences together; stops at the shortest; strict=True (3.10+)",
            "Iterating dicts: keys, .values(), .items()",
            "reversed() and sorted() in loops",
            "while for unknown repeat counts; while True with break",
            "Walrus operator := in while conditions (3.8+)",
            "break and continue; continue before an update causes infinite loops",
            "Loop else runs only if the loop wasn't broken",
            "Breaking out of nested loops: flag, function return",
            "Don't add/remove items in a list while iterating over it",
            "The loop variable survives after the loop; _ for unused values",
            "Accumulator patterns and preferring built-ins (sum, max, any)",
        ],
        brief=md(r"""
            - `for item in collection:` visits each element; no index needed. Works on strings, lists, dicts (keys), files (lines).
            - `range(5)` is 0-4; `range(2, 10, 3)` is 2, 5, 8; `range(5, 0, -1)` counts down. Stop is excluded.
            - Need the index too? `for i, x in enumerate(items, start=1):`. Two lists side by side? `for a, b in zip(xs, ys):`.
            - `while cond:` repeats until the condition is false. `while True:` plus `break` for "until something happens".
            - `break` exits the loop; `continue` jumps to the next round.
            - `for ... else:` the `else` runs only if the loop finished **without** `break`. Perfect for searches.
            - Don't remove items from a list while looping over it; loop over a copy or build a new list.
            - **Trap:** in a `while` loop, a `continue` placed before the counter update loops forever.
        """),
        deep=md(r"""
            ### for loops
            Python's `for` is a "for each": it pulls items from any **iterable** until it runs out.

            ```python
            for ch in "hey":
                print(ch)                 # h, e, y on separate lines
            for line in open("log.txt"):
                print(line.rstrip())      # one line at a time
            ```

            Over a dict you get keys; use `.values()` or `.items()` for the rest: `for city, temp in temps.items():`. `reversed(seq)` walks backwards and `sorted(seq)` in order, without changing the original.

            ### range
            `range(start, stop, step)` produces integers from `start` up to but **not including** `stop`. `range(5)` is 0..4, `range(1, 11)` is 1..10, `range(10, 0, -3)` is 10, 7, 4, 1. It's lazy: `range(10**12)` costs almost no memory, and `len` and `in` are instant.

            ### Indexes and parallel lists
            Avoid `for i in range(len(items))`. Ask for what you need:

            ```python
            names = ["Ana", "Bo", "Cy"]
            scores = [91, 78]
            for rank, name in enumerate(names, start=1):
                print(rank, name)             # 1 Ana / 2 Bo / 3 Cy
            for name, score in zip(names, scores):
                print(name, score)            # Ana 91 / Bo 78   (Cy dropped)
            ```

            `zip` stops at the shortest input silently. Pass `strict=True` (3.10+) to get a `ValueError` when lengths differ.

            ### while loops
            Use `while` when you don't know the number of rounds in advance.

            ```python
            balance, years = 1000, 0
            while balance < 2000:
                balance *= 1.07
                years += 1
            print(years)                      # 11
            ```

            `while True:` with a `break` handles "repeat until valid input". The walrus operator `:=` (3.8+) assigns inside the condition: `while (chunk := f.read(1024)):` reads until an empty chunk.

            ### break, continue, else
            - `break` leaves the innermost loop immediately.
            - `continue` skips the rest of this round. In a `while` loop, make sure the counter still advances, or the loop never ends.
            - A loop's `else` block runs when the loop ends **normally** (the iterable is exhausted or the `while` condition turns false), and is skipped on `break`. Read it as "no break":

            ```python
            for n in [9, 15, 21]:
                if n % 2 == 0:
                    print("found", n)
                    break
            else:
                print("no even number")       # this runs
            ```

            `break` only exits one level. To leave nested loops, put them in a function and `return`, or set a flag and check it in the outer loop.

            ### Changing a list while looping
            Removing items shifts later ones left, so the loop skips elements:

            ```python
            nums = [1, 2, 2, 3]
            for n in nums:
                if n == 2:
                    nums.remove(n)
            print(nums)                       # [1, 2, 3]  one 2 survived
            ```

            Build a new list instead (`[n for n in nums if n != 2]`) or loop over a copy (`for n in nums[:]`). Changing a dict's size while iterating raises `RuntimeError`.

            ### Small details
            The loop variable keeps its last value after the loop (`i` is `2` after `for i in range(3)`); if the loop never ran it may not exist at all. Use `_` for a value you don't need: `for _ in range(3):`. Accumulate with a variable initialised before the loop, but prefer built-ins when one exists: `sum`, `max`, `min`, `any`, `all` are shorter and run in C.

            Use it when: repeating work. `for` when you have the items, `while` when you have a condition, and `else` when you need "searched and didn't find".
        """),
        interview=[
            card("When does a loop's `else` block run?",
                 "When the loop finishes without hitting `break`: the `for` exhausted its iterable or the `while` condition became false. It's skipped on `break` (and on `return` or an exception).",
                 twists=["Does the `else` of `for x in []:` run?", "Rewrite a 'found' flag search using `for/else`."], trap=True),
            card("Why is `for i in range(len(items))` considered unpythonic?",
                 "It indexes manually when you can iterate directly. Use `for x in items`, `enumerate(items)` when you need the index, and `zip` for parallel sequences.",
                 twists=["What does `zip([1, 2, 3], \"ab\")` produce, and how do you make a length mismatch an error?"]),
            card("What happens if you remove items from a list while iterating over it?",
                 "The list shifts left under the loop's position, so the item after each removed one is skipped. Iterate over a copy or build a new filtered list. Dicts and sets raise `RuntimeError` if their size changes during iteration.",
                 trap=True),
            card("How do you break out of two nested loops?",
                 "Python has no labelled break. Move the loops into a function and `return`, set a flag checked by the outer loop, or use `for/else` with `continue` and `break` in the outer loop."),
            card("What is `range(10, 0, -3)` and why is `range` cheap?",
                 "10, 7, 4, 1. A range stores only start, stop and step and computes items on demand, so memory is constant and `len()` and `in` (for ints) are O(1).",
                 twists=["Is `10**12 in range(10**13)` slow?"]),
        ],
        checks=[
            predict(
                """
                for n in [3, 5, 7]:
                    if n % 2 == 0:
                        print("even", n)
                        break
                else:
                    print("none even")
                """,
                ["none even", "even 3", "Nothing is printed", "even 3\nnone even"], 0,
                "No `break` happens, so the loop's `else` runs.",
            ),
            predict(
                "print(list(range(10, 0, -3)), len(range(0, 10, 3)))",
                ["[10, 7, 4, 1] 4", "[10, 7, 4, 1, -2] 3", "[10, 7, 4] 4", "[] 4"], 0,
                "Counting down stops before 0; `range(0, 10, 3)` is 0, 3, 6, 9.",
            ),
            predict(
                """
                nums = [1, 2, 2, 3]
                for n in nums:
                    if n == 2:
                        nums.remove(n)
                print(nums)
                """,
                ["[1, 2, 3]", "[1, 3]", "[1, 2, 2, 3]", "Error: RuntimeError"], 0,
                "Removing the first 2 shifts the second 2 into the slot the loop just visited, so it's skipped.",
            ),
            review(
                "An AI wrote this to count non-empty entries. What happens with `[\"a\", None, \"b\"]`?",
                """
                def count_present(items):
                    i = 0
                    count = 0
                    while i < len(items):
                        if items[i] is None:
                            continue
                        count += 1
                        i += 1
                    return count
                """,
                ["It hangs: `continue` skips `i += 1`, so the loop sticks on the None",
                 "It returns 3 because None is counted",
                 "Line 5: `is None` should be `== None`",
                 "Nothing is wrong"], 0,
                "Advance before `continue`, or better: `sum(1 for x in items if x is not None)`.",
            ),
        ],
        skill="py-loops",
        docs="https://docs.python.org/3/tutorial/controlflow.html",
    ),
    topic(
        "basics-control-extras", "pass, break, continue and the loop else", "core", 2, 4, 18,
        covers=[
            "Why they exist: stop early, skip a round, report 'searched everything', and fill a block that must exist",
            "pass vs continue: pass does nothing, continue skips the rest of the round",
            "Placeholders: pass, ... (Ellipsis), raise NotImplementedError",
            "break and continue outside a loop are SyntaxErrors",
            "break and continue affect only the innermost loop",
            "while-else: runs when the condition turns false, including false at the start",
            "for-else on an empty iterable runs the else",
            "else is skipped on break, return and exceptions; without break it always runs",
            "Leaving nested loops: return, the else-continue-break idiom, itertools.product, any()",
            "finally still runs when break or continue leaves a try",
            "break/continue/return inside finally swallow exceptions; 3.14 warns (PEP 765)",
            "Tracing exam output questions with nested loops",
        ],
        brief=md(r"""
            - `pass` does nothing and the next line still runs. `continue` skips the rest of this round. `...` works like `pass` in stubs.
            - For a function that will be called before it's written, `raise NotImplementedError` beats `pass`: it fails loudly instead of returning `None`.
            - `break` and `continue` affect only the **innermost** loop.
            - A loop's `else` runs when the loop **ran out**: the list ended (even an empty one) or the `while` condition was false (even at the start). It's skipped on `break`, `return` or an exception.
            - No `break` in the body means the `else` always runs.
            - To leave nested loops: `return` from a function, `else: continue` then `break`, `itertools.product`, or `any()`.
            - A `finally` block still runs when `break` leaves its `try`.
            - **Trap:** writing `pass` where you meant `continue`; the rest of the loop body still runs.
        """),
        deep=md(r"""
            ### Why these exist
            Loops sometimes need to stop early (`break`), skip one round (`continue`), or report "I went through everything and never stopped early" (the loop `else`). Separately, Python's grammar needs at least one statement in every block, so `pass` exists to say "nothing here, on purpose". *for, while, range* introduced `break`, `continue` and `else`; this topic covers the parts that trip people up in code and in exams.

            ### pass, continue and ...
            `pass` is a do-nothing statement; execution carries on with the next line. `continue` jumps straight to the next round, skipping everything below it in the body.

            ```python
            for n in [1, 2, 3]:
                if n == 2:
                    pass                # no effect at all
                print(n, end=" ")       # 1 2 3

            for n in [1, 2, 3]:
                if n == 2:
                    continue            # skip the print for 2
                print(n, end=" ")       # 1 3
            ```

            Placeholders while you sketch code:
            - `pass`: a block that should stay empty, like `except FileNotFoundError: pass` or a class with no body yet.
            - `...` (the `Ellipsis` object) is an expression, so it also works as a statement and behaves exactly like `pass`. You'll see it in type stubs and protocol classes.
            - `raise NotImplementedError("refund not built yet")`: for a function someone may call before it exists. A `pass` body would quietly return `None`, which a caller might treat as success.

            `break` or `continue` outside a loop is a `SyntaxError`, even inside an `if`.

            ### The loop else, precisely
            The `else` block runs when the loop ends because it **ran out**: the iterable is exhausted or the `while` condition is false. It's skipped when the loop is left by `break`, `return` or an exception. Two consequences people miss:

            - A `for` over an empty list runs its `else` immediately, and so does a `while` whose condition is false the first time.
            - If the body has no `break`, the `else` always runs, so it's just ordinary code after the loop.

            `while ... else` suits retry loops:

            ```python
            pins = ["1111", "2580", "0000"]
            tries = 0
            while tries < len(pins):
                tries += 1
                if pins[tries - 1] == "2580":
                    print("unlocked on try", tries)
                    break
            else:
                print("card blocked")
            # unlocked on try 2
            ```

            ### Leaving nested loops
            `break` and `continue` act on the **innermost** loop only. Ways out of two levels:

            1. Put the loops in a function and `return`. Usually the clearest.
            2. The `else: continue` / `break` idiom:

            ```python
            grid = [[3, 8], [5, 0], [7, 2]]
            for r, row in enumerate(grid):
                for c, val in enumerate(row):
                    if val == 0:
                        break
                else:
                    continue            # inner loop ran out: try the next row
                break                   # inner loop broke: stop the outer one too
            print(r, c)                 # 1 1
            ```

            3. Flatten both loops into one with `itertools.product(range(rows), range(cols))`, so a single `break` is enough.
            4. If you only need yes or no: `any(val == 0 for row in grid for val in row)`.

            ### break, continue and finally
            A `finally` block runs even when `break` or `continue` jumps out of its `try`:

            ```python
            for i in range(3):
                try:
                    if i == 1:
                        break
                finally:
                    print("cleanup", i)
            # cleanup 0
            # cleanup 1
            ```

            The reverse is dangerous: a `break`, `continue` or `return` *inside* `finally` silently throws away any exception that was in flight. Python 3.14 emits a `SyntaxWarning` for it (PEP 765).

            ### Tracing exam output questions
            These questions test whether you know which loop each statement belongs to. Trace with a small table of `i`, `j` and the counter:

            ```python
            count = 0
            for i in range(3):
                for j in range(3):
                    if j == i:
                        break
                    count += 1
            print(count)    # 3   (i=0 adds 0, i=1 adds 1, i=2 adds 2)
            ```

            Ask three things every time: which loop does the `else` line up with, does a `continue` skip an update, and what value is each loop variable left holding?

            Use it when: a search should stop at the first hit and report a miss (`break` plus `else`), one round should be skipped (`continue`), or a block must exist but do nothing yet (`pass`, or `NotImplementedError` if it will be called).
        """),
        interview=[
            card("What's the difference between `pass` and `continue` inside a loop?",
                 "`pass` does nothing, so the rest of the loop body still runs. `continue` skips the rest of the body and starts the next round.",
                 twists=["Can you write `continue` inside an `if` at the top level of a function, outside any loop?"], trap=True),
            card("When does the `else` of a `while` loop run?",
                 "When the condition is found false, including on the very first check. It's skipped if the loop exits with `break`, `return` or an exception.",
                 twists=["A `while` loop's condition is false from the start. Does its `else` run?",
                         "How would you print 'all retries failed' with `while ... else` instead of a flag?"]),
            card("Walk through the `else: continue` then `break` idiom for nested loops. Why does it work?",
                 "If the inner loop ends normally, its `else` runs `continue`, moving the outer loop on. If the inner loop hit `break`, the `else` is skipped and the next statement, a `break`, stops the outer loop too.",
                 twists=["Rewrite it with `itertools.product` so a single `break` is enough."]),
            card("`pass`, `...` or `raise NotImplementedError`: which placeholder when?",
                 "`pass` for a block that should genuinely do nothing; `...` is equivalent and common in stubs and protocols; `raise NotImplementedError` for code that will be called before it's written, so the call fails loudly.",
                 twists=["Why is `pass` a risky stub for a function that should return a value?"]),
            card("Does `finally` run when you `break` out of a `try` inside a loop?",
                 "Yes. `finally` runs however the `try` is left. The opposite is the trap: `break`, `continue` or `return` inside `finally` discards any exception in flight, and Python 3.14 warns about it.",
                 twists=["An exception is raised in the `try`, and the `finally` block contains `break`. What does the caller see?"], trap=True),
        ],
        checks=[
            predict(
                """
                stock = 0
                while stock > 0:
                    print("selling")
                    stock -= 1
                else:
                    print("sold out")
                print("closed")
                """,
                ["closed", "selling\nsold out\nclosed", "sold out\nclosed", "Nothing is printed"], 2,
                "The condition is false on the first check, so the body never runs, but the loop still ended without `break`, so its `else` runs.",
            ),
            predict(
                """
                out = []
                for ch in "a1b2":
                    if ch.isdigit():
                        pass
                    out.append(ch)
                for ch in "a1b2":
                    if ch.isdigit():
                        continue
                    out.append(ch.upper())
                print("".join(out))
                """,
                ["abAB", "a1b2A1B2", "abab", "a1b2AB"], 3,
                "`pass` changes nothing, so every character is appended in the first loop. `continue` skips the append for digits in the second.",
            ),
            predict(
                """
                count = 0
                for i in range(3):
                    for j in range(3):
                        if j == i:
                            break
                        count += 1
                print(count, i, j)
                """,
                ["3 2 2", "6 2 2", "3 2 1", "9 2 2"], 0,
                "`break` leaves only the inner loop, after adding 0, 1 and 2 for the three values of `i`. In the last round the inner loop broke at `j == 2`.",
            ),
            fill(
                "Fill the blank so the code stops at the first row of seats containing a broken seat `X` and prints that row.",
                """
                seats = [["A1", "A2"], ["B1", "X"], ["C1", "C2"]]
                for row in seats:
                    for seat in row:
                        if seat == "X":
                            break
                    else:
                        ____
                    break
                print(row)
                """,
                ["break", "pass", "continue", "..."], 2,
                "When a row has no `X`, the inner `else` must move the outer loop on with `continue`. With `pass`, `...` or `break`, the outer `break` runs after the first row and prints `['A1', 'A2']`.",
                expect="['B1', 'X']",
            ),
            order(
                "Arrange the lines to search a roll list and print where 121 is, or `absent` if it isn't there.",
                ["rolls, target = [104, 117, 121, 130], 121",
                 "for pos, roll in enumerate(rolls):",
                 "    if roll == target:",
                 '        print("found at", pos)',
                 "        break",
                 "else:",
                 '    print("absent")'],
                "Print before `break`, or the message never runs. The `else` lines up with the `for`, not the `if`, so it only runs when the search finds nothing.",
                expect="found at 2",
            ),
            review(
                "An AI wrote this library helper. It prints the overdue book but still returns False. Why?",
                """
                def has_overdue(books):
                    for book in books:
                        if book["days_out"] > 14:
                            print("overdue:", book["title"])
                    else:
                        return False
                    return True
                """,
                ["Line 5: `else` can't follow a `for` loop",
                 "Line 3: should be `>= 14`",
                 "There's no `break`, so the loop's `else` always runs and returns False",
                 "Nothing is wrong"], 2,
                "A loop `else` is skipped only by `break`. Add `break` (or `return True`) after the print. `for ... else` is valid syntax, and the day count isn't the reported bug.",
            ),
            scenario(
                "You're building a payment module. `refund()` isn't designed yet, but teammates will start calling it this week. What should its body be for now?",
                ["`pass`, so callers get `None` and carry on",
                 "`raise NotImplementedError(\"refund not built yet\")`, so any call fails loudly",
                 "`...`, because it runs faster than `pass`",
                 "`continue`, to skip the refund"], 1,
                "A silent `None` could be read as a successful refund. `...` behaves exactly like `pass`, and `continue` outside a loop is a `SyntaxError`.",
            ),
            predict(
                """
                for attempt in range(1, 4):
                    try:
                        if attempt == 2:
                            break
                        print("try", attempt)
                    finally:
                        print("log", attempt)
                """,
                ["try 1\nlog 1", "try 1\nlog 1\ntry 2\nlog 2", "try 1\nlog 1\nlog 2\nlog 3", "try 1\nlog 1\nlog 2"], 3,
                "On attempt 2 the `break` skips the print, but `finally` still runs before the loop ends. Attempt 3 never starts.",
            ),
        ],
        hook=hook(
            picture="You're searching a bookshelf for one title. `break` is finding it and walking away. `continue` is skipping a shelf of magazines without reading the spines. The loop's `else` is the note you leave only after checking every shelf without finding it. `pass` is a sticky note on an empty shelf saying 'left empty on purpose': you read it and carry on exactly as before.",
            remember="A loop's else means 'no break happened'. continue skips a round; pass skips nothing.",
        ),
        skill="py-loops",
        docs="https://docs.python.org/3/tutorial/controlflow.html#break-and-continue-statements-and-else-clauses-on-loops",
    ),
    topic(
        "basics-style", "Comments, naming and PEP 8", "core", 1, 3, 12,
        covers=[
            "# comments: explain why, not what; keep them true",
            "Docstrings: first string in a module/function/class, read by help()",
            "PEP 8 indentation: 4 spaces; mixing tabs and spaces raises TabError",
            "Naming: snake_case, PascalCase classes, UPPER_CASE constants",
            "_internal, name_ to dodge keywords, __dunder__ names belong to Python",
            "Descriptive names; avoid l, O, I and single letters outside tiny scopes",
            "Spacing around operators and after commas; none inside brackets",
            "Blank lines: 2 around top-level definitions, 1 between methods",
            "Line length (79 per PEP 8, 88 common with formatters) and wrapping inside brackets",
            "Imports at the top, one per line, grouped stdlib / third-party / local",
            "Idioms PEP 8 asks for: is None, if not seq, isinstance",
            "Tools: ruff (lint + format), black; formatters end style debates",
            "The Zen of Python: import this",
        ],
        brief=md(r"""
            - `#` starts a comment. Explain **why** the code does something; the code already says what.
            - A **docstring** is a string on the first line of a function, class or module; `help()` shows it.
            - **PEP 8** is Python's style guide. Indent with 4 spaces, never tabs mixed with spaces.
            - Names: `snake_case` for variables and functions, `PascalCase` for classes, `UPPER_CASE` for constants, `_name` for internal use.
            - Spaces around `=` and operators, after commas: `total = price * qty`. But `f(x=1)` for keyword arguments.
            - Imports at the top, grouped: standard library, third-party, your own.
            - Let a tool do it: `ruff format` and `ruff check` fix and flag most issues.
            - **Trap:** a comment that no longer matches the code is worse than no comment.
        """),
        deep=md(r'''
            Code is read far more often than it's written, including by you next month and by interviewers in the first ten seconds. Consistent style makes bugs stand out.

            ### Comments and docstrings
            ```python
            MAX_RETRIES = 3   # the payment API rate-limits after 3 quick calls

            def net_price(price, tax_rate):
                """Return price including tax, rounded to 2 decimals."""
                return round(price * (1 + tax_rate), 2)

            print(net_price.__doc__)   # Return price including tax, rounded to 2 decimals.
            ```

            - A `#` comment runs to the end of the line. Inside a string, `#` is just a character.
            - Good comments explain intent, constraints and surprises. `i += 1  # add one to i` is noise.
            - A **docstring** is the first statement of a module, function or class when it's a string literal. It's stored in `__doc__` and shown by `help()` and editors. One line for simple functions; for complex ones, a summary line, a blank line, then details on arguments and return value.
            - Python has no block comment. Use several `#` lines; a stray triple-quoted string isn't a comment, just an unused expression.

            ### Layout
            - **4 spaces** per indent level. Mixing tabs and spaces inconsistently raises `TabError` in Python 3.
            - Lines: PEP 8 says 79 characters; many teams use 88 (black and ruff default) or 99. Wrap long expressions inside parentheses, brackets or braces rather than with a trailing `\`.
            - Two blank lines around top-level functions and classes, one between methods.
            - Spaces around assignment and binary operators, after commas, none just inside brackets: `items[1:3]`, `print(a, b)`. No spaces around `=` for keyword arguments: `sorted(xs, key=len)`.

            ### Naming
            - `snake_case`: variables, functions, modules (`order_total`, `load_users`).
            - `PascalCase`: classes (`OrderItem`). `UPPER_CASE`: module-level constants (`TIMEOUT_S = 30`); Python won't stop you changing them, it's a promise.
            - `_helper`: internal, not part of the public interface. `class_`, `type_`: trailing underscore to avoid a keyword or built-in. `__init__`-style **dunder** names are reserved for Python's protocols; don't invent new ones.
            - Be specific: `seconds_elapsed` beats `t`. Never use `l`, `O` or `I` alone (they look like 1 and 0). Short names are fine in tiny scopes: `for i in range(3)`.

            ### Idioms PEP 8 recommends
            - `if x is None`, not `== None`.
            - `if not items:` rather than `if len(items) == 0:`.
            - `isinstance(x, int)` rather than `type(x) == int`.
            - Imports on separate lines at the top, in three groups (standard library, third-party, local) separated by blank lines. Avoid `from module import *`.

            ### Let tools enforce it
            Arguing about spacing wastes time. **ruff** (`ruff format` and `ruff check --fix`) or **black** reformat code automatically and flag unused imports, undefined names and risky patterns. Run them on save or in CI. PEP 8 itself says consistency within a project beats the guide.

            `import this` prints the **Zen of Python**: "Readability counts", "Explicit is better than implicit", "There should be one obvious way to do it". It's a good tie-breaker when two styles both work.

            Use it when: always, but cheaply. Set up a formatter once, then spend your attention on names and comments, which tools can't write for you.
        '''),
        interview=[
            card("What is PEP 8?",
                 "Python's official style guide: 4-space indentation, naming conventions (snake_case, PascalCase, UPPER_CASE), spacing, line length, import order and idioms like `is None`. Teams usually enforce it with a formatter and linter such as ruff or black.",
                 twists=["PEP 8 says one thing and your project's existing code does another. Which wins?"]),
            card("Comment vs docstring?",
                 "A `#` comment is ignored by Python and explains code to readers. A docstring is a string literal as the first statement of a module, class or function; it's kept at runtime in `__doc__` and used by `help()`, IDEs and documentation tools.",
                 twists=["Is a triple-quoted string in the middle of a function a comment?"]),
            card("What do `_x`, `x_` and `__x__` signal?",
                 "`_x`: internal by convention (and skipped by `from m import *`). `x_`: avoids clashing with a keyword or built-in, like `class_`. `__x__`: special methods and attributes defined by Python; don't make up your own.",
                 twists=["What does a double leading underscore `__x` inside a class do that `_x` doesn't?"]),
            card("Why prefer `if not items:` over `if len(items) == 0:`?",
                 "It's the idiom PEP 8 recommends, reads as 'if empty', and works for any container, including ones without a cheap `len`.",
                 twists=["When is `if not value:` the wrong check?"]),
        ],
        checks=[
            predict(
                "def area(r):\n    \"\"\"Return the area of a circle of radius r.\"\"\"\n    return 3.14159 * r * r\n\nprint(area.__doc__)\nprint(\"# not a comment\")  # a comment",
                ["Return the area of a circle of radius r.\n# not a comment", "None\n# not a comment", "Return the area of a circle of radius r.", "None"], 0,
                "The first string in a function body becomes its docstring. A `#` inside quotes is part of the string; the trailing comment is ignored.",
            ),
            concept(
                "Which set of names follows PEP 8?",
                ["`max_retries`, `OrderItem`, `TIMEOUT_S`", "`maxRetries`, `orderItem`, `timeout_s`", "`MaxRetries`, `order_item`, `TimeoutS`", "`max-retries`, `Order_Item`, `TIMEOUTS`"], 0,
                "snake_case for variables and functions, PascalCase for classes, UPPER_CASE for constants. Hyphens aren't even legal in names.",
            ),
            review(
                "An AI wrote this. It works. What would a reviewer flag first?",
                """
                def CalcTotal(Items,discount = 0):
                    # loop over items
                    Total=0
                    for i in Items : Total+=i
                    return Total*(1-discount)
                """,
                ["Naming and spacing break PEP 8, and the comment repeats the code",
                 "Line 4: a `for` body can't be on the same line",
                 "Line 1: default arguments must be None",
                 "Nothing is wrong"], 0,
                "It runs, but `calc_total(items, discount=0)`, `total`, normal spacing and no redundant comment make it readable. `ruff format` fixes the spacing automatically.",
            ),
        ],
        docs="https://peps.python.org/pep-0008/",
    ),
]

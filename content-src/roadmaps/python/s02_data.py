from lib import card, concept, md, predict, review, topic

STAGE = {"no": 2, "id": "data", "title": "Built-in data structures", "goal": "Pick and use the right container: list, tuple, dict or set."}

TOPICS = [
    # ------------------------------------------------------------------ lists
    topic(
        "ds-lists", "Lists and list methods", "core", 3, 4, 20,
        covers=[
            "creating lists: literal, list(iterable), list(range())",
            "indexing, negative indexing and IndexError",
            "lists are ordered, mutable and can mix types",
            "append vs extend vs += vs +",
            "insert, remove (first match, ValueError), pop (index, IndexError on empty), del, clear",
            "index() and count()",
            "in, len, min, max, sum on lists",
            "repetition with * and nested lists",
            "mutating methods return None",
            "list as a stack (append/pop)",
            "never remove items from a list while looping over it",
        ],
        brief=md(r"""
            - A **list** is an ordered, mutable sequence: `[1, "a", 2.5]` or `list("abc")` gives `['a', 'b', 'c']`.
            - Index from 0; `a[-1]` is the last item. Reading past the end raises `IndexError`.
            - `append(x)` adds one item, `extend(it)` adds every item of an iterable. `a += it` is `extend`; `a + b` builds a new list.
            - `insert(i, x)` puts `x` before index `i`. `remove(x)` deletes the first match or raises `ValueError`.
            - `pop()` removes and returns the last item, `pop(i)` the item at `i`. `del a[i]` deletes without returning; `clear()` empties it.
            - `index(x)` finds the first position, `count(x)` counts matches, `x in a` tests membership.
            - Methods that change the list in place return `None`.
            - `append` + `pop()` make a fast stack.
            - **Trap:** `a = a.append(4)` sets `a` to `None`.
        """),
        deep=md(r"""
            A list stores **references** to objects in a resizable array. That is why it can hold any mix of types, why indexing is instant, and why adding at the end is cheap while adding at the front is not.

            ```python
            nums = [3, 1, 4]
            nums[0]       # 3
            nums[-1]      # 4  (negative indexes count from the end)
            nums[5]       # IndexError: list index out of range
            nums[1] = 10  # lists are mutable: [3, 10, 4]
            ```

            ### Adding items
            ```python
            a = [1, 2]
            a.append([3, 4])   # one item, a list: [1, 2, [3, 4]]
            a.extend([5, 6])   # each item:        [1, 2, [3, 4], 5, 6]
            a.extend("hi")     # strings are iterables: ... 'h', 'i'
            a.insert(0, 0)     # before index 0:   [0, 1, 2, ...]
            b = a + [7]        # new list; a is unchanged
            a += [7]           # same as a.extend([7]); changes a in place
            ```
            `a + b` needs two lists (`[1] + (2,)` is a `TypeError`), but `a += (2,)` works because `+=` calls `extend`, which takes any iterable. `insert` with an index past the end just appends.

            ### Removing items
            ```python
            a = [5, 3, 5, 8]
            a.remove(5)   # first 5 only: [3, 5, 8]
            a.pop()       # returns 8:    [3, 5]
            a.pop(0)      # returns 3:    [5]
            del a[0]      # []
            a.pop()       # IndexError: pop from empty list
            a.remove(99)  # ValueError: list.remove(x): x not in list
            ```
            `del` also works on slices: `del a[1:3]`. `clear()` empties the list in place, which matters when other names point to the same list.

            ### Searching and counting
            ```python
            a = ["x", "y", "x"]
            "y" in a         # True (scans the list)
            a.index("x")     # 0; raises ValueError if absent
            a.index("x", 1)  # 2: search starts at index 1
            a.count("x")     # 2
            len(a), min([4, 2]), max([4, 2]), sum([4, 2])  # 3 2 4 6
            ```
            `min` and `max` raise `ValueError` on an empty list unless you pass `default=`.

            ### Mutating methods return None
            `append`, `extend`, `insert`, `remove`, `sort`, `reverse` and `clear` change the list and return `None`. This is deliberate: it tells you no new list was made. So `x = a.append(1)` leaves `x` as `None`, and chaining `a.append(1).append(2)` fails with `AttributeError`.

            ### Repetition and nested lists
            `[0] * 3` gives `[0, 0, 0]`. For a grid, `[[0] * 3 for _ in range(3)]` builds three separate rows; `[[0] * 3] * 3` repeats one row three times (see *Mutability, aliasing and copying*).

            ### Stack
            `append` pushes, `pop()` pops, `a[-1]` peeks. All three are O(1). For a queue (removing from the front) use `collections.deque`, since `pop(0)` shifts every remaining item.

            ### Gotcha: removing while looping
            ```python
            nums = [-1, -2, 3]
            for n in nums:
                if n < 0:
                    nums.remove(n)
            print(nums)  # [-2, 3]  (the loop skipped -2)
            ```
            Removing shifts later items left, so the loop's position jumps past one. Build a new list instead: `nums = [n for n in nums if n >= 0]`, or loop over a copy (`for n in nums[:]`).

            **Use it when** you need an ordered collection you will change, index by position, or push and pop at the end.
        """),
        interview=[
            card("What's the difference between `append` and `extend`?",
                 "`append(x)` adds `x` as a single item, even if `x` is a list. `extend(it)` iterates `it` and adds each element. `a.append([1, 2])` grows `a` by one; `a.extend([1, 2])` grows it by two.",
                 twists=["What is `a` after `a = [1]; a.extend('hi')`?",
                         "Why does `a += (2, 3)` work but `a = a + (2, 3)` raise `TypeError`?"]),
            card("What does `list.append` return, and why?",
                 "`None`. Methods that mutate a list in place return `None` so you don't mistake them for functions that build a new list. Use `sorted()` or `a + [x]` when you want a new list back.",
                 twists=["A colleague wrote `names = names.sort()`. What's in `names` now?"], trap=True),
            card("`remove`, `pop` and `del`: when do you use each?",
                 "`remove(x)` deletes by value (first match) and raises `ValueError` if missing. `pop(i)` deletes by index and returns the item (last item by default). `del a[i]` or `del a[i:j]` deletes by index or slice and returns nothing.",
                 twists=["Which of the three can delete several items in one statement?"]),
            card("Why is removing items from a list while iterating over it a bug?",
                 "The loop tracks an index. Removing an item shifts the rest left, so the next item slides into the current position and gets skipped. Filter into a new list with a comprehension, or iterate over a copy.",
                 twists=["`for x in a: if x == 0: a.remove(x)` on `[0, 0, 1]`: what's left?"], trap=True),
        ],
        checks=[
            predict(r"""
                a = [1, 2, 3]
                b = a.append(4)
                print(a, b)
            """, ["[1, 2, 3, 4] None", "[1, 2, 3, 4] [1, 2, 3, 4]", "[1, 2, 3] [1, 2, 3, 4]", "Error: AttributeError"], 0,
                    "`append` changes `a` in place and returns `None`."),
            predict(r"""
                a = [1, 2]
                a.append([3, 4])
                a.extend("hi")
                print(a, len(a))
            """, ["[1, 2, [3, 4], 'h', 'i'] 5", "[1, 2, 3, 4, 'hi'] 5", "[1, 2, [3, 4], 'hi'] 4", "[1, 2, 3, 4, 'h', 'i'] 6"], 0,
                    "`append` adds the list as one item; `extend` iterates the string and adds each character."),
            review("An AI wrote this to drop negative numbers. What's wrong?",
                   r"""
                   def drop_negatives(nums):
                       for n in nums:
                           if n < 0:
                               nums.remove(n)
                       return nums
                   """,
                   ["Line 4: removing while iterating skips items, e.g. [-1, -2, 3] gives [-2, 3]",
                    "Line 4: `remove` deletes every match, not just one",
                    "Line 5: returns None because remove returns None",
                    "Nothing is wrong"], 0,
                   "Each removal shifts the list left under the loop, so the next item is skipped. It also mutates the caller's list. Return `[n for n in nums if n >= 0]`."),
            concept("Which call raises `ValueError` on `a = [1, 2, 3]`?",
                    ["a.remove(4)", "a.pop(1)", "a.insert(10, 4)", "del a[0]"], 0,
                    "`remove` raises `ValueError` when the value is missing. `insert` past the end just appends."),
        ],
        skill="py-lists",
        docs="https://docs.python.org/3/tutorial/datastructures.html#more-on-lists",
    ),

    # ------------------------------------------------------------------ sorting and slicing
    topic(
        "ds-sorting", "Sorting and slicing lists", "core", 3, 4, 20,
        covers=[
            "list.sort() (in place, returns None) vs sorted() (new list, any iterable)",
            "key= functions, including str.lower, len and lambdas",
            "reverse=True",
            "sorting is stable; multi-key sorts with tuple keys or two passes",
            "mixed types raise TypeError",
            "operator.itemgetter and attrgetter",
            "min/max with key=",
            "slice syntax [start:stop:step], stop is exclusive",
            "negative indexes and negative step, [::-1]",
            "slices never raise IndexError and return a shallow copy",
            "slice assignment and deletion",
            "reverse() vs reversed() vs [::-1]",
        ],
        brief=md(r"""
            - `a.sort()` sorts in place and returns `None`. `sorted(it)` returns a new list from any iterable.
            - `key=` maps each item to what's compared: `sorted(words, key=str.lower)`, `key=len`.
            - `reverse=True` sorts descending. The sort is **stable**: equal keys keep their original order.
            - Multi-key: `key=lambda p: (p.age, p.name)`. Negate a number to mix directions: `(-score, name)`.
            - Comparing incompatible types (`[1, "a"]`) raises `TypeError`.
            - `min`/`max` also take `key=`: `max(users, key=len)`.
            - Slicing: `a[start:stop:step]`, `stop` excluded. `a[-2:]` is the last two, `a[::-1]` is reversed.
            - Slices never raise `IndexError` and return a new (shallow) list. `a[1:3] = [9]` replaces a range.
            - **Trap:** `a = a.sort()` leaves `a` as `None`.
        """),
        deep=md(r"""
            ### sort vs sorted
            ```python
            nums = [3, 1, 2]
            nums.sort()               # nums is now [1, 2, 3]; returns None
            new = sorted((3, 1, 2))   # works on tuples, sets, dicts, generators
            sorted({"b": 1, "a": 2})  # ['a', 'b']  (keys)
            ```
            Use `sort()` when you own the list and don't need the old order. Use `sorted()` when you need a new list or have a non-list iterable.

            ### key= and reverse=
            The `key` function runs **once per item**, and its results are compared instead of the items.
            ```python
            words = ["pear", "Fig", "apple"]
            sorted(words)                  # ['Fig', 'apple', 'pear']  (uppercase sorts first)
            sorted(words, key=str.lower)   # ['apple', 'Fig', 'pear']
            sorted(words, key=len, reverse=True)  # ['apple', 'pear', 'Fig']
            ```
            For records, `operator.itemgetter(1)` replaces `lambda r: r[1]`, and `attrgetter("age")` replaces `lambda u: u.age`. Both are slightly faster and accept several fields: `itemgetter(2, 0)` returns a tuple key.

            ### Stability and multi-key sorts
            Python's sort (Timsort) is guaranteed **stable**: items with equal keys stay in their input order. That makes two-pass sorts work: sort by the secondary key first, then by the primary.
            ```python
            rows = [("ann", 90), ("bob", 85), ("cy", 90)]
            sorted(rows, key=lambda r: (-r[1], r[0]))
            # [('ann', 90), ('cy', 90), ('bob', 85)]   score desc, then name asc
            ```
            Negation only works for numbers. To sort strings descending and numbers ascending, do two stable passes: `rows.sort(key=name); rows.sort(key=score)` with `reverse` set on whichever pass needs it. `reverse=True` keeps stability too: equal items are not flipped.

            Tuples compare item by item, so a tuple key compares the first field and falls back to the next only on a tie. If the tie reaches a field that can't be compared (like two dicts), you get `TypeError`. Mixed types fail the same way: `sorted([3, "2"])` raises `TypeError: '<' not supported`. `None` values need handling, for example `key=lambda x: (x is None, x)` puts them last.

            `min(a, key=f)` and `max(a, key=f)` take the same `key`. They are O(n); `sorted(a)[0]` is O(n log n) for the same answer.

            ### Slicing
            `a[start:stop:step]` takes items from `start` up to but **not including** `stop`. Missing values default to the whole range.
            ```python
            s = [0, 1, 2, 3, 4, 5]
            s[1:4]    # [1, 2, 3]
            s[:2]     # [0, 1]   first two
            s[-2:]    # [4, 5]   last two
            s[::2]    # [0, 2, 4]
            s[4:1:-1] # [4, 3, 2]  negative step walks backwards; start > stop
            s[::-1]   # [5, 4, 3, 2, 1, 0]
            s[10:]    # []  slices clamp to the bounds, never IndexError
            ```
            A slice is a **new list** holding the same objects: `b = a[:]` is a shallow copy. The same syntax works on strings and tuples, returning a string or tuple.

            ### Slice assignment and deletion
            ```python
            a = [1, 2, 3, 4]
            a[1:3] = [9]       # [1, 9, 4]   lengths may differ
            a[:0] = [0]        # [0, 1, 9, 4] insert at front
            a[::2] = [7, 7]    # extended slices need the exact same length
            del a[::2]         # delete every other item
            a[:] = []          # empty in place (other references see it)
            ```

            ### Three ways to reverse
            `a.reverse()` reverses in place and returns `None`. `reversed(a)` returns a lazy iterator, good for looping. `a[::-1]` builds a reversed copy.

            **Use it when** you need ordered output, top-k by a field, or a sub-range of a sequence. For only the top few of a huge list, `heapq.nlargest(k, a, key=...)` avoids a full sort.
        """),
        interview=[
            card("What's the difference between `list.sort()` and `sorted()`?",
                 "`sort()` is a list method that sorts in place and returns `None`. `sorted()` is a built-in that accepts any iterable and returns a new list, leaving the input untouched. Both take `key=` and `reverse=` and both are stable.",
                 twists=["Why does `sorted(d)` on a dict give a list of keys, and how do you sort its items by value?"]),
            card("Is Python's sort stable, and why does that matter?",
                 "Yes, stability is guaranteed. Equal keys keep their input order, so you can sort by a secondary key first and then by the primary key, and ties stay ordered by the secondary.",
                 twists=["Sort employees by department ascending, then salary descending, without negating anything.",
                         "Does `reverse=True` reverse the order of items with equal keys?"]),
            card("Sort a list of `(name, score)` tuples by score descending, then name ascending.",
                 "`sorted(rows, key=lambda r: (-r[1], r[0]))`. Tuples compare field by field, and negating the score flips its direction while the name stays ascending.",
                 twists=["What changes if the score is a string like `'90'`?"]),
            card("What does `a[::-1]` do, and how is it different from `a.reverse()`?",
                 "`a[::-1]` returns a new reversed list (a copy). `a.reverse()` reverses the original in place and returns `None`. `reversed(a)` gives a lazy iterator without copying.",
                 twists=["What is `[0, 1, 2, 3, 4][4:1:-1]`?",
                         "Does `a[100:]` raise on a 3-item list?"], trap=True),
            card("Does slicing copy the list?",
                 "Yes, a slice is a new list, but it's shallow: it holds references to the same objects. Mutating a nested list through the copy is visible in the original.",
                 twists=["After `b = a[:]`, `b[0].append(1)` where `a = [[]]`: what's `a`?"]),
        ],
        checks=[
            predict(r"""
                pairs = [("b", 2), ("a", 2), ("c", 1)]
                print(sorted(pairs, key=lambda p: p[1]))
            """, ["[('c', 1), ('b', 2), ('a', 2)]", "[('c', 1), ('a', 2), ('b', 2)]", "[('a', 2), ('b', 2), ('c', 1)]", "[('b', 2), ('a', 2), ('c', 1)]"], 0,
                    "The sort is stable: `('b', 2)` came before `('a', 2)` in the input, so it stays first among the ties."),
            predict(r"""
                s = [0, 1, 2, 3, 4, 5]
                print(s[::2], s[-2:], s[4:1:-1], s[10:])
            """, ["[0, 2, 4] [4, 5] [4, 3, 2] []", "[0, 2, 4] [4, 5] [4, 3, 2, 1] []", "[0, 2, 4] [5] [4, 3, 2] Error", "[1, 3, 5] [4, 5] [4, 3, 2] []"], 0,
                    "`stop` is exclusive, a negative step walks backwards, and out-of-range slices return an empty list."),
            review("An AI wrote this to return the three highest scores. What's wrong?",
                   r"""
                   def top_three(scores):
                       ranked = scores.sort(reverse=True)
                       return ranked[:3]
                   """,
                   ["Line 2: `sort()` returns None, so line 3 raises TypeError (and it reorders the caller's list)",
                    "Line 2: `reverse=True` sorts ascending",
                    "Line 3: should be `ranked[-3:]`",
                    "Nothing is wrong"], 0,
                   "Use `sorted(scores, reverse=True)[:3]`, or `heapq.nlargest(3, scores)`, which also leaves the input alone."),
            predict(r"""
                a = [1, 2, 3, 4]
                a[1:3] = [9]
                print(a)
            """, ["[1, 9, 4]", "[1, 9, 3, 4]", "[1, [9], 4]", "Error: ValueError"], 0,
                    "A plain slice assignment replaces the whole range, and the new part can have a different length."),
        ],
        skill="py-comprehensions",
        docs="https://docs.python.org/3/howto/sorting.html",
    ),

    # ------------------------------------------------------------------ tuples
    topic(
        "ds-tuples", "Tuples, packing and unpacking", "core", 3, 4, 18,
        covers=[
            "creating tuples; the comma makes the tuple, (x,) for one item, () for empty",
            "tuples are immutable, but the objects inside can be mutable",
            "count() and index(); slicing and concatenation make new tuples",
            "packing and unpacking, including the a, b = b, a swap",
            "star unpacking: first, *rest = ...",
            "nested unpacking and unpacking in for loops",
            "returning several values from a function",
            "hashable only if every element is hashable (dict keys, set members)",
            "lexicographic comparison",
            "t[i] += [x] on a list inside a tuple: raises TypeError and still mutates",
            "tuple vs list: when to pick which; namedtuple preview",
        ],
        brief=md(r"""
            - The **comma** makes a tuple: `t = 1, 2`. One item needs a trailing comma: `(5,)`; `(5)` is just `5`. Empty is `()`.
            - Tuples are **immutable**: no `append`, and `t[0] = 1` raises `TypeError`. Only `count` and `index` exist.
            - The objects inside can still be mutable: `([], 1)` holds a list you can change.
            - **Unpacking**: `x, y = point`; swap with `a, b = b, a`; `first, *rest = items` collects the leftovers into a list.
            - Functions "return several values" by returning one tuple: `return lo, hi`.
            - A tuple is hashable (usable as a dict key) only if every item is hashable.
            - Tuples compare item by item: `(1, 9) < (2, 0)`.
            - **Trap:** `t = (1, [2]); t[1] += [3]` raises `TypeError` and still changes the list to `[2, 3]`.
        """),
        deep=md(r"""
            A tuple is a fixed-size, immutable sequence. Use it for a group of values that belong together and won't change: a coordinate, an RGB colour, a database row, a function's several results.

            ### Creating
            ```python
            point = 3, 4         # parentheses are optional
            single = (5,)        # the comma is what counts
            not_tuple = (5)      # int 5
            empty = ()
            from_list = tuple([1, 2])
            ```
            Indexing, slicing, `len`, `in`, `+` and `*` all work and always produce **new** tuples. `t.count(x)` and `t.index(x)` are the only methods.

            ### Immutable container, possibly mutable contents
            A tuple fixes **which objects** it holds, not what those objects contain:
            ```python
            t = (1, [2, 3])
            t[1].append(4)   # fine: (1, [2, 3, 4])
            t[1] = [9]       # TypeError: 'tuple' object does not support item assignment
            ```
            The classic interview puzzle combines both:
            ```python
            t = (1, [2, 3])
            try:
                t[1] += [4]
            except TypeError:
                print("TypeError")
            print(t)   # (1, [2, 3, 4])
            ```
            `t[1] += [4]` runs in two steps: `list.__iadd__` extends the list in place (succeeds), then Python stores the result back into `t[1]` (fails). The error is raised after the mutation already happened. `t[1].extend([4])` does the same change without the error.

            `t += (5,)` on a whole tuple works but builds a new tuple and rebinds `t`; any other name pointing to the old tuple still sees the old one.

            ### Packing and unpacking
            ```python
            name, age = ("Ana", 31)          # counts must match, else ValueError
            a, b = b, a                       # swap: right side is packed first
            first, *middle, last = [1, 2, 3, 4]   # 1, [2, 3], 4
            head, *tail = "a"                # 'a', []
            (x, y), z = (1, 2), 3            # nested
            for i, (k, v) in enumerate({"a": 1}.items()):
                print(i, k, v)               # 0 a 1
            ```
            Only one starred name is allowed per target, and it always becomes a **list**, even when unpacking a tuple or string. Unpacking works on any iterable, so `a, b = "hi"` gives `'h'` and `'i'`. Use `_` for values you ignore: `_, ext = name.rsplit(".", 1)`.

            Functions return several values as one tuple: `def bounds(xs): return min(xs), max(xs)` and the caller writes `lo, hi = bounds(data)`.

            ### Hashability and comparison
            A tuple's hash is built from its items, so `(1, "a")` can be a dict key or set member, while `(1, [2])` raises `TypeError: unhashable type: 'list'` the moment you try. Tuples compare **lexicographically**: the first differing item decides, and a shorter tuple that is a prefix is smaller: `(1, 2) < (1, 2, 0)` is `True`. This is why tuple keys work for multi-field sorting.

            ### Tuple or list?
            Pick a tuple for a fixed record (position has meaning, like `(lat, lon)`), for dict keys, and for data that must not be changed by accident. Pick a list for a variable number of similar items you will add to or remove from. Tuples are slightly smaller in memory, and tuples of constants are built once when the code is compiled.

            When positions get confusing, `collections.namedtuple("Point", "x y")` or a `typing.NamedTuple` class keeps tuple behaviour but adds field names: `p.x` instead of `p[0]`.

            **Use it when** the size and meaning of each slot are fixed, or you need a hashable compound key.
        """),
        interview=[
            card("What's the difference between a list and a tuple?",
                 "Lists are mutable and meant for a variable number of similar items; tuples are immutable and suit fixed records. Tuples can be dict keys or set members when all their items are hashable, and they use a bit less memory.",
                 twists=["If tuples are immutable, how can a tuple's value appear to change?",
                         "Which is NOT true: tuples can be dict keys / tuples have `append` / tuples support slicing / tuples support `+`?"]),
            card("What happens with `t = (1, [2, 3]); t[1] += [4]`?",
                 "It raises `TypeError`, but `t` is now `(1, [2, 3, 4])`. The list's `__iadd__` mutates it in place first, then the assignment back into the tuple slot fails.",
                 twists=["Why doesn't `t[1].append(4)` raise, when `t[1] += [4]` does?"], trap=True),
            card("How do you create a one-element tuple?",
                 "With a trailing comma: `(5,)` or `5,`. Parentheses alone just group an expression, so `(5)` is the integer 5.",
                 twists=["What is `type(('a'))` and `type(('a',))`?"], trap=True),
            card("Explain `a, b = b, a`.",
                 "The right side is evaluated first and packed into a tuple `(b, a)`; then that tuple is unpacked into `a` and `b`. No temporary variable is needed because the old values are already saved in the tuple.",
                 twists=["What does `first, *rest = 'python'` bind `rest` to: a string, tuple or list?"]),
            card("Can a tuple be used as a dictionary key?",
                 "Only if every element is hashable. `(1, 'a')` works; `(1, [2])` raises `TypeError: unhashable type: 'list'`. Hashability is checked recursively through nested tuples.",
                 twists=["Is `((1, 2), frozenset({3}))` a valid key?"]),
        ],
        checks=[
            predict(r"""
                t = (1, [2, 3])
                try:
                    t[1] += [4]
                except TypeError:
                    print("TypeError")
                print(t)
            """, ["TypeError\n(1, [2, 3, 4])", "TypeError\n(1, [2, 3])", "(1, [2, 3, 4])", "Error: TypeError"], 0,
                    "The list is extended in place first; only storing it back into the tuple slot fails. The exception is caught, so `t` prints with the change."),
            predict(r"""
                first, *rest = [1, 2, 3, 4]
                *init, last = "abc"
                print(first, rest, init, last)
            """, ["1 [2, 3, 4] ['a', 'b'] c", "1 (2, 3, 4) ab c", "1 [2, 3, 4] ab c", "Error: ValueError"], 0,
                    "A starred target always collects into a list, whatever type is being unpacked."),
            predict(r"""
                x = (5)
                y = (5,)
                print(type(x).__name__, type(y).__name__, len(y))
            """, ["int tuple 1", "tuple tuple 1", "int tuple 5", "tuple int 1"], 0,
                    "Parentheses group; the comma makes the tuple."),
            review("An AI wrote this cache keyed by query parameters. What's wrong?",
                   r"""
                   cache = {}

                   def search(term, filters):
                       key = (term, filters)      # filters is a list like ["new", "cheap"]
                       if key not in cache:
                           cache[key] = run_query(term, filters)
                       return cache[key]
                   """,
                   ["Line 5: a tuple holding a list is unhashable, so this raises TypeError",
                    "Line 4: tuples can't be built from variables",
                    "Line 6: dicts can't store query results",
                    "Nothing is wrong"], 0,
                   "A tuple is hashable only if its items are. Use `(term, tuple(filters))`, or `frozenset(filters)` if order doesn't matter."),
        ],
        skill="py-tuples-sets",
        docs="https://docs.python.org/3/tutorial/datastructures.html#tuples-and-sequences",
    ),

    # ------------------------------------------------------------------ dicts
    topic(
        "ds-dicts", "Dictionaries", "core", 3, 5, 22,
        covers=[
            "creating dicts: literal, dict(), dict(zip(k, v)), keyword form, dict.fromkeys",
            "d[k] raises KeyError; get(k, default) does not",
            "in tests keys, not values",
            "adding, updating, pop(k, default), popitem (LIFO), del, clear",
            "setdefault and collections.defaultdict for grouping",
            "iterating keys(), values(), items(); views are live",
            "insertion order is guaranteed (3.7+); updating a value keeps its position",
            "merging with update(), | and |= (3.9+), and {**a, **b}",
            "keys must be hashable; equal keys collide (1, 1.0 and True)",
            "changing a dict's size while iterating raises RuntimeError",
            "dict.fromkeys with a mutable default shares one object",
            "Counter preview for counting",
        ],
        brief=md(r"""
            - A **dict** maps hashable keys to values: `{"a": 1}`, `dict(a=1)`, `dict(zip(keys, vals))`.
            - `d[k]` raises `KeyError` if missing; `d.get(k)` returns `None`, `d.get(k, 0)` returns `0`.
            - `k in d` checks **keys**, in O(1) on average.
            - `pop(k, default)` removes a key; `popitem()` removes the newest pair; `del d[k]` deletes.
            - Loop with `for k, v in d.items()`. `keys()`, `values()`, `items()` are live views.
            - Dicts keep **insertion order** (guaranteed since 3.7). Updating a value doesn't move the key.
            - Merge: `a | b` (new dict, 3.9+), `a |= b` or `a.update(b)` (in place). Right side wins.
            - Grouping: `d.setdefault(k, []).append(x)` or `defaultdict(list)`.
            - Keys must be hashable: no lists. `1`, `1.0` and `True` are the same key.
            - **Trap:** adding or deleting keys while looping over the dict raises `RuntimeError`.
        """),
        deep=md(r"""
            A dict is a **hash table**. Python hashes the key to find a slot, then checks equality to confirm. Lookups, inserts and deletes are O(1) on average, whatever the size.

            ### Creating and reading
            ```python
            user = {"name": "Ana", "age": 31}
            dict(name="Ana", age=31)          # keyword form: keys must be valid names
            dict(zip(["a", "b"], [1, 2]))     # {'a': 1, 'b': 2}
            user["name"]          # 'Ana'
            user["email"]         # KeyError: 'email'
            user.get("email")     # None
            user.get("email", "")  # ''
            "age" in user         # True  (keys only)
            31 in user.values()   # True, but O(n)
            ```

            ### Changing
            ```python
            user["email"] = "a@x.io"     # add or overwrite
            user.pop("age")              # 31; KeyError if missing
            user.pop("age", None)        # no error
            user.popitem()               # ('email', 'a@x.io'): last inserted
            del user["name"]
            user.clear()
            ```
            Prefer `get` when a missing key is normal, and `d[k]` when it's a bug you want to hear about. Watch `d.get("timeout") or 30`: a stored `0` is falsy and becomes `30`. Use `d.get("timeout", 30)`.

            ### Grouping and counting
            ```python
            groups = {}
            for word in ["ant", "bee", "ape"]:
                groups.setdefault(word[0], []).append(word)
            # {'a': ['ant', 'ape'], 'b': ['bee']}

            from collections import defaultdict, Counter
            g = defaultdict(list)          # missing keys start as []
            g["a"].append("ant")
            Counter("banana").most_common(1)   # [('a', 3)]
            ```
            `setdefault` evaluates its default every call (a new `[]` each time, mostly thrown away); `defaultdict` calls its factory only for missing keys. Note that merely reading `g["z"]` on a defaultdict inserts `"z"`.

            ### Iteration and views
            Iterating a dict yields keys. `keys()`, `values()` and `items()` return **views** that reflect later changes. Key and item views support set operations: `a.keys() & b.keys()` gives shared keys.

            Since Python 3.7 the language guarantees insertion order. Overwriting an existing key keeps its original position; deleting and re-adding moves it to the end. Two dicts are `==` when they hold the same pairs, whatever the order.

            Changing the **size** of a dict while iterating it raises `RuntimeError: dictionary changed size during iteration`. Iterate over a snapshot instead: `for k in list(d):`, or build a new dict with a comprehension. Changing values of existing keys during the loop is fine.

            ### Merging
            ```python
            defaults = {"color": "red", "size": 1}
            custom = {"size": 3}
            defaults | custom       # {'color': 'red', 'size': 3}  new dict (3.9+)
            {**defaults, **custom}  # same, older syntax
            defaults |= custom      # in place, like update()
            ```
            On a clash the right-hand value wins.

            ### Keys: hashable and equality-based
            A key must be **hashable**: its hash must never change. Strings, numbers, tuples of hashables and frozensets work; lists, dicts and sets raise `TypeError: unhashable type`. Keys that are equal and hash equal are the **same key**:
            ```python
            d = {1: "int", 1.0: "float", True: "bool"}
            print(d)   # {1: 'bool'}  first key kept, last value kept
            ```

            ### Gotcha: fromkeys with a mutable value
            ```python
            d = dict.fromkeys(["a", "b"], [])
            d["a"].append(1)
            print(d)   # {'a': [1], 'b': [1]}  one list shared by every key
            ```
            Use `{k: [] for k in keys}` to get a separate list per key.

            **Use it when** you look things up by a key, count, group, cache or deduplicate by some field.
        """),
        interview=[
            card("Are Python dictionaries ordered?",
                 "Yes. Since Python 3.7 the language guarantees that dicts preserve insertion order (CPython 3.6 did it as an implementation detail). Updating an existing key keeps its position; deleting and reinserting moves it to the end.",
                 twists=["Are `{'a': 1, 'b': 2}` and `{'b': 2, 'a': 1}` equal?",
                         "Which pair does `popitem()` remove?"]),
            card("What can be a dictionary key?",
                 "Any hashable object: one whose hash never changes and that compares by `==` consistently. Immutable built-ins (str, int, float, tuple of hashables, frozenset) qualify; list, dict and set don't. Instances of your own classes are hashable by identity unless you define `__eq__` without `__hash__`.",
                 twists=["Why is `{[1, 2]: 'x'}` an error but `{(1, 2): 'x'}` fine?",
                         "How many keys does `{1: 'a', 1.0: 'b', True: 'c'}` have, and what's the value?"], trap=True),
            card("What's the difference between `d[k]`, `d.get(k)` and `d.setdefault(k, v)`?",
                 "`d[k]` raises `KeyError` when missing. `get(k, default)` returns the default and leaves the dict alone. `setdefault(k, v)` returns the existing value, or inserts `v` and returns it.",
                 twists=["Why is `d.get('n') or 10` wrong when `n` might be `0`?"]),
            card("How does a dict lookup work, and what's its complexity?",
                 "Python hashes the key, uses the hash to jump to a slot in the table, then compares with `==` to confirm. Average O(1); worst case O(n) if many keys collide. The table resizes as it fills to keep collisions rare.",
                 twists=["What breaks if an object's hash changes after it's used as a key?"]),
            card("How do you merge two dicts?",
                 "`a | b` returns a new dict (3.9+); `a |= b` or `a.update(b)` change `a` in place; `{**a, **b}` works everywhere. When keys clash, the right-hand value wins.",
                 twists=["Which of these merges mutates `a`: `a | b`, `a |= b`, `{**a, **b}`?"]),
            card("Why does deleting keys inside `for k in d:` fail?",
                 "The dict raises `RuntimeError: dictionary changed size during iteration` because its internal table may be rebuilt. Loop over `list(d)` or rebuild with a comprehension like `{k: v for k, v in d.items() if v}`.",
                 twists=["Is assigning `d[k] = v * 2` for an existing key inside the loop also an error?"], trap=True),
        ],
        checks=[
            predict(r"""
                d = {1: "int", 1.0: "float", True: "bool"}
                print(d)
            """, ["{1: 'bool'}", "{1: 'int', 1.0: 'float', True: 'bool'}", "{True: 'bool'}", "{1: 'int'}"], 0,
                    "`1 == 1.0 == True` and they hash equally, so they are one key. The first key object stays; each assignment replaces the value."),
            predict(r"""
                d = {"a": 1, "b": 2}
                d["c"] = 3
                d["a"] = 9
                print(list(d), d.popitem())
            """, ["['a', 'b', 'c'] ('c', 3)", "['b', 'c', 'a'] ('a', 9)", "['a', 'b', 'c'] ('a', 9)", "['b', 'c', 'a'] ('c', 3)"], 0,
                    "Overwriting a key keeps its position, and `popitem` removes the most recently inserted key."),
            predict(r"""
                d = dict.fromkeys(["a", "b"], [])
                d["a"].append(1)
                print(d)
            """, ["{'a': [1], 'b': [1]}", "{'a': [1], 'b': []}", "{'a': 1, 'b': []}", "Error: TypeError"], 0,
                    "`fromkeys` stores the same list object under every key."),
            review("An AI wrote this to drop settings with empty values. What's wrong?",
                   r"""
                   def drop_empty(settings):
                       for key in settings:
                           if not settings[key]:
                               del settings[key]
                       return settings
                   """,
                   ["Line 4: deleting while iterating raises RuntimeError: dictionary changed size during iteration",
                    "Line 3: `not` doesn't work on dict values",
                    "Line 2: iterating a dict yields values, not keys",
                    "Nothing is wrong"], 0,
                   "A dict can't change size during iteration. Return `{k: v for k, v in settings.items() if v}`, or loop over `list(settings)`."),
        ],
        skill="py-dicts",
        docs="https://docs.python.org/3/library/stdtypes.html#mapping-types-dict",
    ),

    # ------------------------------------------------------------------ sets
    topic(
        "ds-sets", "Sets and frozensets", "core", 2, 3, 15,
        covers=[
            "creating sets; {} is an empty dict, use set()",
            "elements are unique and must be hashable",
            "sets are unordered: no indexing, iteration order not guaranteed",
            "add, update, remove (KeyError), discard, pop, clear",
            "union |, intersection &, difference -, symmetric difference ^ and the method forms",
            "subset/superset (<=, <, >=) and isdisjoint",
            "O(1) average membership tests",
            "deduplicating: set() loses order, dict.fromkeys keeps it",
            "frozenset: immutable and hashable, usable as a dict key or set element",
        ],
        brief=md(r"""
            - A **set** holds unique, hashable items with no order: `{1, 2, 3}` or `set("hello")`.
            - `{}` is an empty **dict**. An empty set is `set()`.
            - `x in s` is O(1) on average, versus O(n) for a list.
            - `add(x)`, `update(it)`; `remove(x)` raises `KeyError` if missing, `discard(x)` doesn't; `pop()` removes an arbitrary item.
            - Algebra: `a | b` union, `a & b` intersection, `a - b` difference, `a ^ b` in exactly one.
            - `a <= b` is subset, `a < b` proper subset; `a.isdisjoint(b)` checks for no overlap.
            - No indexing, and iteration order is not guaranteed. Sort before printing.
            - `frozenset` is immutable and hashable, so it can be a dict key or a set member.
            - **Trap:** `list(set(items))` dedupes but loses the order; `list(dict.fromkeys(items))` keeps it.
        """),
        deep=md(r"""
            A set is a hash table with keys and no values. It gives you uniqueness and fast membership, and it gives up order and indexing.

            ```python
            tags = {"py", "web", "py"}    # duplicate dropped: 2 items
            letters = set("banana")       # {'a', 'b', 'n'} in some order
            empty = set()                 # {} would be a dict
            {[1, 2]}                      # TypeError: unhashable type: 'list'
            ```
            Like dict keys, equal values collide: `{1, 1.0, True}` has one element.

            ### Adding and removing
            ```python
            s = {1, 2}
            s.add(3)          # {1, 2, 3}
            s.update([4, 5])  # adds every item from an iterable
            s.discard(99)     # silently does nothing
            s.remove(99)      # KeyError: 99
            s.pop()           # removes and returns some item; KeyError if empty
            ```
            `s.add("abc")` adds one string; `s.update("abc")` adds three characters.

            ### Set algebra
            ```python
            a, b = {1, 2, 3}, {3, 4}
            a | b    # {1, 2, 3, 4}   union
            a & b    # {3}            intersection
            a - b    # {1, 2}         in a, not in b
            a ^ b    # {1, 2, 4}      in exactly one
            ```
            Operators need sets on both sides. The method forms accept any iterable: `a.union([7, 8])`, `a.intersection(range(3))`. The in-place versions are `|=`, `&=`, `-=`, `^=` or `update`, `intersection_update` and so on.

            Comparison operators test containment: `{1} <= {1, 2}` (subset) and `{1} < {1, 2}` (proper subset) are both `True`; `{1, 2} >= {2}` is a superset test. `a.isdisjoint(b)` is `True` when they share nothing, and stops at the first common item.

            ### Order
            A set's iteration order depends on hash values and insertion history. It can change between runs for strings (hash randomization) and is never something to rely on. When output must be stable, use `sorted(s)`.

            ### Deduplicating
            ```python
            emails = ["b@x", "a@x", "b@x"]
            list(set(emails))            # unique, order lost
            list(dict.fromkeys(emails))  # ['b@x', 'a@x']  unique, first-seen order kept
            ```
            Both are O(n). To dedupe unhashable items (like dicts), track a hashable key in a `seen` set while you build the result list.

            ### Fast membership
            Turning a list into a set once makes repeated lookups O(1):
            ```python
            banned = set(load_banned_ids())
            clean = [u for u in users if u.id not in banned]
            ```
            Building the set is O(n), so it only pays off when you check more than a handful of items.

            ### frozenset
            `frozenset` is the immutable version. It has the same query methods and algebra but no `add` or `remove`, and it is hashable:
            ```python
            seen_pairs = {frozenset({"ana", "bo"})}
            frozenset({"bo", "ana"}) in seen_pairs   # True: order doesn't matter
            ```
            Use it for unordered compound keys (like an undirected edge), constant lookup tables, or sets of sets.

            **Use it when** you need uniqueness, fast `in` checks, or overlap questions like "which users are in both groups?".
        """),
        interview=[
            card("Why is `x in some_set` faster than `x in some_list`?",
                 "A set is a hash table: it hashes `x` and checks one slot, O(1) on average. A list compares `x` with each element in turn, O(n). The trade-off is that sets need hashable items and keep no order.",
                 twists=["You check 10,000 IDs against a 1,000,000-item list. What one-line change speeds this up the most?"]),
            card("How do you remove duplicates from a list while keeping the order?",
                 "`list(dict.fromkeys(items))`. Dicts keep insertion order and ignore repeated keys, so the first occurrence of each item survives. `list(set(items))` also dedupes but loses the order.",
                 twists=["How would you dedupe a list of dicts by their `'id'` field, keeping first occurrences?"], trap=True),
            card("What's the difference between `remove` and `discard` on a set?",
                 "Both delete an element. `remove` raises `KeyError` if it's missing; `discard` does nothing.",
                 twists=["Which set method can raise `KeyError` even though you passed no argument?"]),
            card("What is a frozenset, and when do you need one?",
                 "An immutable, hashable set. Use it when a set must be a dict key or an element of another set, for example storing unordered pairs like `frozenset({a, b})` so `(a, b)` and `(b, a)` count once.",
                 twists=["Why can't a regular set contain another set?"]),
            card("What does `{}` create?",
                 "An empty dict. Set literals need at least one element; the empty set is `set()`.",
                 twists=["What is `type({1})` vs `type({1: 2})` vs `type({})`?"], trap=True),
        ],
        checks=[
            predict(r"""
                a = {1, 2, 3}
                b = {3, 4}
                print(sorted(a | b), sorted(a & b), sorted(a - b), sorted(a ^ b))
            """, ["[1, 2, 3, 4] [3] [1, 2] [1, 2, 4]", "[1, 2, 3, 4] [3] [1, 2, 4] [1, 2]", "[1, 2, 3, 3, 4] [3] [1, 2] [1, 2, 4]", "[1, 2, 3, 4] [3] [4] [1, 2, 4]"], 0,
                    "`-` keeps what's only in the left set; `^` keeps what's in exactly one set."),
            predict(r"""
                s = {}
                print(type(s).__name__, len({1, 1.0, True}))
            """, ["dict 1", "set 1", "dict 3", "set 3"], 0,
                    "`{}` is an empty dict. `1`, `1.0` and `True` are equal with equal hashes, so the set keeps one."),
            predict(r"""
                s = {1, 2}
                s.discard(5)
                print(len(s))
                s.remove(5)
            """, ["2\nError: KeyError", "2", "Error: KeyError", "2\nError: ValueError"], 0,
                    "`discard` ignores a missing item; `remove` raises `KeyError`."),
            review("An AI wrote this to clean a mailing list for a newsletter in signup order. What's wrong?",
                   r"""
                   def unique_emails(emails):
                       return list(set(e.strip().lower() for e in emails))
                   """,
                   ["Line 2: a set loses the signup order; use dict.fromkeys to keep it",
                    "Line 2: sets can't hold strings",
                    "Line 2: lower() makes it miss duplicates",
                    "Nothing is wrong"], 0,
                   "The dedupe is right but the order becomes arbitrary. `list(dict.fromkeys(e.strip().lower() for e in emails))` keeps first-seen order."),
        ],
        skill="py-tuples-sets",
        docs="https://docs.python.org/3/library/stdtypes.html#set-types-set-frozenset",
    ),

    # ------------------------------------------------------------------ comprehensions
    topic(
        "ds-comprehensions", "List, dict and set comprehensions", "core", 3, 4, 20,
        covers=[
            "list comprehension syntax [expr for x in it]",
            "filtering with a trailing if",
            "if/else expression in the output vs if filter at the end",
            "several for clauses: order matches nested loops; flattening",
            "nested comprehensions for matrices (transpose)",
            "dict comprehensions, including inverting a dict",
            "set comprehensions",
            "generator expressions; there is no tuple comprehension",
            "generators are lazy and single-use",
            "the loop variable doesn't leak (3.12 inlining keeps this)",
            "walrus := inside a comprehension binds in the enclosing scope",
            "lambdas created in a comprehension bind late",
            "when not to use one: side effects and unreadable nesting",
        ],
        brief=md(r"""
            - `[x * 2 for x in nums]` builds a list; add a filter at the end: `[x for x in nums if x > 0]`.
            - A choice per item goes **before** `for`: `[x if x > 0 else 0 for x in nums]`.
            - Several `for` clauses run in the same order as nested loops: `[c for row in grid for c in row]` flattens.
            - Dict: `{k: v for k, v in pairs}`. Set: `{w.lower() for w in words}`.
            - `(x for x in nums)` is a lazy **generator**, not a tuple; `tuple(...)` makes a tuple. `sum(x * x for x in nums)` needs no extra brackets.
            - A generator can be consumed only once.
            - The loop variable stays inside the comprehension.
            - Don't use a comprehension just for side effects, and stop at two `for` clauses.
            - **Trap:** `[lambda: i for i in range(3)]` makes three functions that all return `2`.
        """),
        deep=md(r"""
            A comprehension builds a container from an iterable in one expression. It reads left to right as "give me *this*, for each item, if *condition*".

            ```python
            nums = [3, -1, 4, -5]
            [n * n for n in nums]              # [9, 1, 16, 25]
            [n for n in nums if n > 0]         # [3, 4]        filter: keeps or drops
            [n if n > 0 else 0 for n in nums]  # [3, 0, 4, 0]  choice: maps every item
            ```
            The two `if`s are different things. A trailing `if` filters and has no `else`. An `a if cond else b` before `for` is a normal conditional expression that picks a value for every item. `[n for n in nums if n > 0 else 0]` is a `SyntaxError`.

            ### Several for clauses
            Clauses nest left to right, exactly like the loops you'd write:
            ```python
            pairs = [(x, y) for x in "ab" for y in (1, 2)]
            # [('a', 1), ('a', 2), ('b', 1), ('b', 2)]
            grid = [[1, 2], [3, 4]]
            flat = [c for row in grid for c in row]        # [1, 2, 3, 4]
            transposed = [[row[i] for row in grid] for i in range(2)]  # [[1, 3], [2, 4]]
            ```
            A comprehension *inside* the output expression builds nested lists; extra `for` clauses build one flat list. For transposing, `list(zip(*grid))` is shorter but gives tuples.

            ### Dict and set comprehensions
            ```python
            prices = {"tea": 2, "cake": 5}
            {k: v * 1.1 for k, v in prices.items()}      # adjust values
            {v: k for k, v in prices.items()}            # invert: duplicate values collapse, last wins
            {w.lower() for w in ["Hi", "hi", "HEY"]}     # {'hi', 'hey'} in some order
            ```

            ### Generator expressions
            Round brackets give a **generator**: it produces items on demand and holds only one at a time. That's ideal for feeding `sum`, `max`, `any`, `"".join` or a `for` loop over a huge input.
            ```python
            total = sum(len(line) for line in open_file)   # no list built
            g = (n * n for n in range(3))
            list(g)   # [0, 1, 4]
            list(g)   # []  exhausted
            ```
            There is no tuple comprehension; write `tuple(x for x in it)`. A generator has no `len()` and no indexing.

            ### Scope
            In Python 3 the loop variable belongs to the comprehension:
            ```python
            x = "outer"
            squares = [x * x for x in range(3)]
            print(x)   # outer
            ```
            Python 3.12 (PEP 709) inlines list, dict and set comprehensions for speed, but keeps this isolation. The exception is the walrus operator: `[y for x in data if (y := f(x)) > 0]` computes `f(x)` once per item, and `y` is bound in the enclosing function after the comprehension ends.

            ### Late binding
            ```python
            funcs = [lambda: i for i in range(3)]
            print([f() for f in funcs])   # [2, 2, 2]
            ```
            Each lambda looks up `i` when it is *called*, and by then the loop has finished at `2`. Capture the value now with a default argument: `[lambda i=i: i for i in range(3)]` returns `[0, 1, 2]`.

            ### When not to
            `[print(x) for x in items]` builds a useless list of `None`s; use a plain `for` loop for side effects. If a comprehension needs three loops, several conditions, or a `try`, a loop (or a helper function) is clearer.

            **Use it when** you transform or filter one iterable into a new list, dict or set, and the logic fits on a line or two.
        """),
        interview=[
            card("What's the difference between a list comprehension and a generator expression?",
                 "A list comprehension `[...]` builds the whole list in memory immediately. A generator expression `(...)` is lazy: it yields one item at a time, uses constant memory, and can be iterated only once.",
                 twists=["What does `(x for x in range(3))` return, a tuple?",
                         "You computed `g = (x * x for x in nums)`, then `sum(g)` and `max(g)`. Why does `max` fail?"], trap=True),
            card("Where does `if` go in a comprehension?",
                 "A filter goes at the end with no `else`: `[x for x in a if x > 0]`. A per-item choice uses a conditional expression before `for`: `[x if x > 0 else 0 for x in a]`.",
                 twists=["Why is `[x for x in a if x > 0 else 0]` a syntax error?"]),
            card("Flatten `[[1, 2], [3], [4, 5]]` with a comprehension.",
                 "`[x for sub in nested for x in sub]`. The `for` clauses go in the same order as nested loops: outer first.",
                 twists=["What does `[[x for x in sub] for sub in nested]` give instead?"]),
            card("Does a comprehension's loop variable leak into the surrounding scope?",
                 "Not in Python 3: the loop variable is local to the comprehension. Only a name bound with `:=` inside it leaks to the enclosing scope.",
                 twists=["After `[i for i in range(5)]` at module level with no prior `i`, what does `print(i)` do?"]),
            card("Why does `[lambda: i for i in range(3)]` return 2 from every function?",
                 "Closures capture the variable, not its value. All three lambdas read `i` when called, after the loop ended at 2. Bind it early with `lambda i=i: i` or use `functools.partial`.",
                 twists=["Does the same thing happen with a plain `for` loop that appends lambdas?"], trap=True),
        ],
        checks=[
            predict(r"""
                print([x * y for x in range(1, 3) for y in range(3)])
            """, ["[0, 1, 2, 0, 2, 4]", "[0, 0, 1, 2, 2, 4]", "[[0, 1, 2], [0, 2, 4]]", "[1, 2, 2, 4]"], 0,
                    "The first `for` is the outer loop: x=1 gives 0, 1, 2, then x=2 gives 0, 2, 4, all in one flat list."),
            predict(r"""
                x = "outer"
                squares = [x * x for x in range(3)]
                print(x, squares)
            """, ["outer [0, 1, 4]", "2 [0, 1, 4]", "outer [0, 1, 2]", "Error: TypeError"], 0,
                    "The comprehension's `x` is its own variable; the outer `x` is untouched."),
            predict(r"""
                funcs = [lambda: i for i in range(3)]
                print([f() for f in funcs])
            """, ["[2, 2, 2]", "[0, 1, 2]", "[0, 0, 0]", "Error: NameError"], 0,
                    "Each lambda reads `i` when called, and the comprehension's `i` ended at 2."),
            review("An AI wrote this to compute the mean of squares. What's wrong?",
                   r"""
                   def mean_square(nums):
                       squares = (n * n for n in nums)
                       total = sum(squares)
                       count = len(list(squares))
                       return total / count
                   """,
                   ["Line 4: the generator is already exhausted, so count is 0 and line 5 raises ZeroDivisionError",
                    "Line 2: round brackets make a tuple, which is slow",
                    "Line 3: sum() can't take a generator",
                    "Nothing is wrong"], 0,
                   "`sum` consumed the generator; `list(squares)` is then empty. Use `len(nums)` for the count, or build a list once if you need two passes."),
        ],
        skill="py-comprehensions",
        docs="https://docs.python.org/3/tutorial/datastructures.html#list-comprehensions",
    ),

    # ------------------------------------------------------------------ looping tools
    topic(
        "ds-looping", "Looping tools: enumerate, zip, reversed, any and all", "core", 3, 4, 16,
        covers=[
            "enumerate(it, start=) instead of range(len(...))",
            "zip pairs items and stops at the shortest input",
            "zip(strict=True) (3.10+) and itertools.zip_longest",
            "unzipping with zip(*pairs); building dicts with dict(zip(keys, values))",
            "reversed() needs a sequence or __reversed__ (works on dicts 3.8+, not sets or generators)",
            "sorted() to loop in order without changing the source",
            "looping over dicts with items()",
            "any() and all(): short-circuit, and their results on empty input",
            "enumerate, zip and reversed return lazy, single-use iterators",
            "itertools.pairwise (3.10+) for neighbours",
        ],
        brief=md(r"""
            - `for i, x in enumerate(items, start=1)` gives index and item; avoid `range(len(items))`.
            - `zip(a, b)` pairs items and **stops at the shortest** input silently.
            - `zip(a, b, strict=True)` (3.10+) raises `ValueError` on a length mismatch; `itertools.zip_longest` pads instead.
            - `zip(*pairs)` unzips; `dict(zip(keys, values))` builds a dict.
            - `reversed(seq)` walks backwards without copying. It needs a sequence (list, str, range, dict 3.8+), not a set or generator.
            - `for k, v in d.items()` loops over a dict's pairs; `sorted(it)` loops in order.
            - `any(it)` is True if one item is truthy, `all(it)` if every item is. Both stop early.
            - `all([])` is `True`, `any([])` is `False`.
            - **Trap:** these tools return one-shot iterators: a second `list(z)` is empty.
        """),
        deep=md(r"""
            Python's `for` loops over items, not indexes. These built-ins cover the cases where you need a bit more.

            ### enumerate
            ```python
            for i, name in enumerate(["ana", "bo"], start=1):
                print(i, name)   # 1 ana / 2 bo
            ```
            `start` only changes the numbers you get, not which items are visited. Reach for `range(len(a))` only when you need the index without the item, or are stepping through two positions at once.

            ### zip
            ```python
            names = ["ana", "bo", "cy"]
            ages = [31, 25]
            list(zip(names, ages))    # [('ana', 31), ('bo', 25)]  cy is silently dropped
            list(zip(names, ages, strict=True))   # ValueError (3.10+)

            from itertools import zip_longest
            list(zip_longest(names, ages, fillvalue=0))  # [..., ('cy', 0)]
            ```
            Silent truncation hides bugs when the inputs *should* match, such as labels and predictions. Use `strict=True` there. Other uses:
            ```python
            dict(zip(["a", "b"], [1, 2]))       # {'a': 1, 'b': 2}
            pairs = [(1, "a"), (2, "b")]
            nums, letters = zip(*pairs)        # (1, 2) ('a', 'b')  unzip
            ```
            `zip(*pairs)` passes each pair as a separate argument, so zip regroups the first items together and the second items together.

            ### reversed and sorted
            `reversed(x)` returns an iterator that walks a sequence backwards in O(1) extra memory. It works on lists, tuples, strings, ranges, and dicts and their views (3.8+). On a set or a generator it raises `TypeError` because neither has an order to reverse; wrap it in `list()` or `sorted()` first.

            `sorted(x)` gives an ordered copy; the original stays as it was. `sorted(d.items(), key=lambda kv: kv[1])` loops over a dict by value.

            ### any and all
            ```python
            any(n < 0 for n in nums)     # is there a negative?
            all(s.isdigit() for s in parts)   # are they all numeric?
            all([])    # True: no item fails
            any([])    # False: no item passes
            ```
            Both return as soon as the answer is known, so with a generator expression they skip the rest of the input. Passing a list comprehension (`any([...])`) builds the whole list first and loses that benefit. They return `True`/`False`, not the item; use `next((x for x in it if cond), None)` to get the first match itself.

            The empty-input results follow logic: "every item is valid" is true when there are no items. That can surprise validation code: `all(checks)` on an empty list passes, so test for emptiness separately when "nothing" should fail.

            ### Lazy, single-use iterators
            `enumerate`, `zip`, `reversed` and `map` produce values on demand and can be consumed once:
            ```python
            z = zip([1, 2], "ab")
            list(z)   # [(1, 'a'), (2, 'b')]
            list(z)   # []
            ```
            Convert to a list if you need two passes.

            ### Neighbours
            `itertools.pairwise([1, 4, 9])` (3.10+) yields `(1, 4), (4, 9)`, handy for differences between consecutive items without index juggling.

            **Use it when** a loop needs positions, parallel sequences, backward order, or a yes/no answer about a collection.
        """),
        interview=[
            card("What does `zip` do with inputs of different lengths?",
                 "It stops at the shortest one and silently drops the rest. Pass `strict=True` (3.10+) to raise `ValueError` on a mismatch, or use `itertools.zip_longest` to pad with a fill value.",
                 twists=["`dict(zip(cols, row))` loses a column in production. What's the likely cause and the one-word fix?"], trap=True),
            card("What do `all([])` and `any([])` return?",
                 "`all([])` is `True` (no item is falsy) and `any([])` is `False` (no item is truthy). This is the logical convention for empty collections.",
                 twists=["Why can `if all(r.ok for r in results):` wrongly pass when the request list is empty?"], trap=True),
            card("Why prefer `enumerate` over `range(len(x))`?",
                 "It gives both index and item directly, works on any iterable (not just sequences), and avoids off-by-one and double-indexing mistakes.",
                 twists=["How do you number lines starting at 1?"]),
            card("How do you unzip a list of pairs?",
                 "`a, b = zip(*pairs)`. The star spreads the pairs as separate arguments, so zip groups all first items and all second items. You get tuples, and it fails to unpack if `pairs` is empty.",
                 twists=["What does `list(zip(*[[1, 2, 3], [4, 5, 6]]))` return?"]),
            card("Can you call `reversed()` on a set or a generator?",
                 "No, `TypeError`. `reversed` needs a sequence with `len` and indexing, or a `__reversed__` method. Dicts support it since 3.8 because they're ordered. Use `reversed(list(x))` or `sorted(x, reverse=True)`.",
                 twists=["Is `reversed(d)` on a dict an error in Python 3.12?"]),
        ],
        checks=[
            predict(r"""
                print(list(zip([1, 2, 3], "ab")))
            """, ["[(1, 'a'), (2, 'b')]", "[(1, 'a'), (2, 'b'), (3, None)]", "[(1, 'a'), (2, 'b'), 3]", "Error: ValueError"], 0,
                    "Plain `zip` stops at the shortest input without complaint."),
            predict(r"""
                print(all([]), any([]), all([0, 1]), any([0, ""]))
            """, ["True False False False", "False False False False", "True False True False", "False True False True"], 0,
                    "`all` of nothing is True, `any` of nothing is False; `0` and `''` are falsy."),
            predict(r"""
                z = zip([1, 2], "ab")
                print(list(z), list(z))
            """, ["[(1, 'a'), (2, 'b')] []", "[(1, 'a'), (2, 'b')] [(1, 'a'), (2, 'b')]", "[] []", "Error: TypeError"], 0,
                    "`zip` returns an iterator; the first `list` drains it."),
            review("An AI wrote this to label model predictions. What's wrong?",
                   r"""
                   def label(ids, predictions):
                       return {i: p for i, p in zip(ids, predictions)}
                   """,
                   ["Line 2: if the lists differ in length, zip silently drops items; use strict=True",
                    "Line 2: zip returns lists, so the dict keys are unhashable",
                    "Line 2: a dict comprehension can't unpack tuples",
                    "Nothing is wrong"], 0,
                   "A length mismatch means the data is misaligned, and plain `zip` hides it. `zip(ids, predictions, strict=True)` raises instead."),
        ],
        skill="py-comprehensions",
        docs="https://docs.python.org/3/tutorial/datastructures.html#looping-techniques",
    ),

    # ------------------------------------------------------------------ mutability
    topic(
        "ds-mutability", "Mutability, aliasing and copying", "interview", 3, 5, 25,
        covers=[
            "mutable (list, dict, set, bytearray) vs immutable (int, float, str, tuple, frozenset, bytes) types",
            "names are references; assignment never copies",
            "aliasing: two names, one object",
            "mutating an object vs rebinding a name",
            "+= mutates lists in place but creates new ints, strings and tuples",
            "argument passing is by object reference (call by sharing)",
            "[[0] * 3] * 3 shares one row; build rows with a comprehension",
            "shallow copy: a[:], list(a), a.copy(), dict.copy(), copy.copy",
            "deep copy: copy.deepcopy, its memo for shared and cyclic references",
            "mutable default arguments are created once",
            "defensive copies at function boundaries",
        ],
        brief=md(r"""
            - Mutable: `list`, `dict`, `set`, `bytearray`. Immutable: `int`, `float`, `str`, `tuple`, `frozenset`, `bytes`.
            - A variable is a **name bound to an object**. `b = a` makes a second name for the same object, not a copy.
            - Mutating (`a.append(1)`) is seen through every name; rebinding (`a = [1]`) only moves one name.
            - `a += [1]` mutates a list in place; `n += 1` or `s += "x"` makes a new object.
            - Functions receive references: they can mutate your list but can't rebind your variable.
            - **Shallow copy** (`a[:]`, `list(a)`, `a.copy()`, `copy.copy(a)`) makes a new outer container sharing the inner objects. `copy.deepcopy(a)` copies everything recursively.
            - Default arguments are evaluated once: use `None`, not `[]`.
            - **Trap:** `[[0] * 3] * 3` is three references to one row; use `[[0] * 3 for _ in range(3)]`.
        """),
        deep=md(r"""
            Python variables don't hold values; they are **names that refer to objects**. Assignment binds a name. It never copies. Most surprises in this area come from forgetting that.

            ### Aliasing, mutation and rebinding
            ```python
            a = [1, 2]
            b = a          # alias: one list, two names
            b.append(3)    # mutation: visible through a
            print(a)       # [1, 2, 3]
            b = [9]        # rebinding: b now names a new list
            print(a)       # [1, 2, 3]  unaffected
            ```
            Immutable objects can't be mutated, so aliasing them is harmless: every "change" to an int or string builds a new object and rebinds the name.

            ### += depends on the type
            ```python
            a = [1]; b = a
            a += [2]       # list.__iadd__ extends in place: b sees [1, 2]
            a = a + [3]    # builds a new list: b stays [1, 2]

            s = "hi"; t = s
            s += "!"       # str has no in-place add: new string; t is still 'hi'
            ```

            ### Passing arguments
            Python passes **object references** by value (often called call by sharing). The function gets a new name for the same object:
            ```python
            def f(items):
                items.append(1)   # caller sees this
                items = [99]      # only rebinds the local name

            data = []
            f(data)
            print(data)   # [1]
            ```
            So it's neither pass-by-value (no copy is made) nor pass-by-reference (the function can't make `data` point elsewhere).

            ### The grid trap
            ```python
            grid = [[0] * 3] * 3
            grid[0][0] = 1
            print(grid)   # [[1, 0, 0], [1, 0, 0], [1, 0, 0]]
            ```
            `* 3` copies the **reference** to the inner list three times. `[0] * 3` is safe because ints are immutable: you replace them, never mutate them. Build independent rows with `[[0] * 3 for _ in range(3)]`.

            ### Shallow vs deep copy
            ```python
            import copy
            a = [[1], [2]]
            shallow = a.copy()          # same as a[:], list(a), copy.copy(a)
            deep = copy.deepcopy(a)
            a[0].append(9)
            a.append([3])
            print(shallow)   # [[1, 9], [2]]  new outer list, shared inner lists
            print(deep)      # [[1], [2]]     fully independent
            ```
            A shallow copy protects you against changes to the *container* (adding, removing, reordering) but not against mutation of the objects inside. `dict.copy()` and `set.copy()` are shallow too.

            `deepcopy` walks the structure recursively. It keeps a **memo** of objects already copied, so an object referenced twice is copied once and stays shared within the copy, and self-referencing structures don't loop forever. Immutable atoms like ints and strings are reused, not duplicated. Classes can customise it with `__deepcopy__`. It's much slower than a shallow copy and can copy far more than you meant (an object holding a big cache or a connection), so reach for it deliberately.

            ### Mutable default arguments
            ```python
            def add(tag, tags=[]):    # the list is created once, at def time
                tags.append(tag)
                return tags
            add("a"); add("b")        # second call returns ['a', 'b']
            ```
            Use `tags=None` and `if tags is None: tags = []`.

            ### Defensive copies
            If a function stores or returns a list it was given, decide who owns it. `self.items = list(items)` stops a caller's later changes from leaking in. Returning `tuple(self.items)` stops callers mutating your internal state.

            **Use it when** you share data between functions, build nested structures, or need a snapshot that later changes must not touch.
        """),
        interview=[
            card("What's the difference between a shallow copy and a deep copy?",
                 "A shallow copy creates a new outer container that holds references to the same inner objects; `copy.deepcopy` recursively copies the inner objects too. With nested lists, mutating an inner list shows through a shallow copy but not a deep copy.",
                 twists=["`b = a[:]` where `a = [[1, 2]]`. After `b[0][0] = 9`, what is `a`?",
                         "Which is NOT a deep copy: `copy.deepcopy(a)`, `a.copy()`, `[row[:] for row in a]` for a 2-D list of ints?"]),
            card("Why does `grid = [[0] * 3] * 3; grid[0][0] = 1` change every row?",
                 "Multiplying the outer list repeats the reference to one inner list, so all three rows are the same object. Build independent rows with `[[0] * 3 for _ in range(3)]`.",
                 twists=["Why is `[0] * 3` safe when `[[]] * 3` isn't?"], trap=True),
            card("Is Python pass-by-value or pass-by-reference?",
                 "Neither exactly: it passes object references by value (call by sharing). A function can mutate a mutable argument and the caller sees it, but rebinding the parameter inside the function doesn't affect the caller's variable.",
                 twists=["A function does `lst = lst + [1]` and another does `lst += [1]`. Which one changes the caller's list?"], trap=True),
            card("What's wrong with `def f(x, items=[])`?",
                 "Default values are evaluated once when the function is defined, so every call that omits `items` shares and keeps mutating the same list. Use `items=None` and create a new list inside.",
                 twists=["Why is `def f(n=0)` fine while `def f(d={})` is a bug?"], trap=True),
            card("After `a = [1]; b = a; a += [2]; a = a + [3]`, what are `a` and `b`?",
                 "`a` is `[1, 2, 3]` and `b` is `[1, 2]`. `+=` extended the shared list in place; `a + [3]` built a new list and only `a` was rebound to it.",
                 twists=["Repeat it with strings: `s = 'x'; t = s; s += 'y'`. What's `t`?"]),
            card("How does `copy.deepcopy` handle objects that reference themselves?",
                 "It keeps a memo dict from original ids to copies. Before copying an object it checks the memo, so cycles terminate and an object shared in two places stays shared (once) in the copy.",
                 twists=["`a = [1]; b = [a, a]; c = copy.deepcopy(b)`: is `c[0] is c[1]`?"]),
        ],
        checks=[
            predict(r"""
                grid = [[0] * 3] * 3
                grid[0][0] = 1
                print(grid)
            """, ["[[1, 0, 0], [1, 0, 0], [1, 0, 0]]", "[[1, 0, 0], [0, 0, 0], [0, 0, 0]]", "[[1, 1, 1], [0, 0, 0], [0, 0, 0]]", "Error: TypeError"], 0,
                    "All three rows are the same list object, so one change shows in every row."),
            predict(r"""
                import copy
                a = [[1], [2]]
                b = a.copy()
                c = copy.deepcopy(a)
                a[0].append(9)
                print(b, c)
            """, ["[[1, 9], [2]] [[1], [2]]", "[[1], [2]] [[1], [2]]", "[[1, 9], [2]] [[1, 9], [2]]", "[[1], [2]] [[1, 9], [2]]"], 0,
                    "The shallow copy shares the inner lists; the deep copy has its own."),
            predict(r"""
                a = [1]
                b = a
                a += [2]
                a = a + [3]
                print(a, b)
            """, ["[1, 2, 3] [1, 2]", "[1, 2, 3] [1, 2, 3]", "[1, 2, 3] [1]", "[1, 3] [1, 2]"], 0,
                    "`+=` mutated the shared list; `a + [3]` made a new list and rebound only `a`."),
            review("An AI wrote this helper for collecting tags. What's wrong?",
                   r"""
                   def add_tag(tag, tags=[]):
                       tags.append(tag)
                       return tags

                   post_a = add_tag("python")
                   post_b = add_tag("rust")
                   """,
                   ["Line 1: the default list is shared across calls, so post_b is ['python', 'rust']",
                    "Line 2: append returns None, so add_tag returns None",
                    "Line 5: post_a and post_b need copy.deepcopy",
                    "Nothing is wrong"], 0,
                   "The default `[]` is built once at definition time. Worse, `post_a` and `post_b` are the same list. Use `tags=None` and create the list inside."),
        ],
        skill="pyi-mutability",
        docs="https://docs.python.org/3/library/copy.html",
    ),

    # ------------------------------------------------------------------ identity
    topic(
        "ds-identity", "is vs ==, identity and interning", "interview", 3, 4, 18,
        covers=[
            "== compares values via __eq__; is compares identity",
            "id() and object lifetime; ids can be reused after an object is freed",
            "use is for singletons: None, True/False, Ellipsis, sentinels",
            "is can't be overridden; __eq__ can return anything",
            "small int cache (-5 to 256) is a CPython implementation detail",
            "string interning is an implementation detail; sys.intern",
            "SyntaxWarning for is with a literal (3.8+)",
            "NaN is not equal to itself; containment checks identity first",
            "== True vs is True vs plain truthiness",
            "type(x) is T vs isinstance",
        ],
        brief=md(r"""
            - `a == b`: do they have equal **values**? Calls `__eq__`. `a is b`: are they the **same object**? Compares identity.
            - `id(x)` is an object's identity, unique only while it's alive.
            - Use `is` for singletons: `if x is None:`. Use `==` for everything else.
            - `is` can't be overridden; `__eq__` can, so `x == None` may lie.
            - `a = 256; b = 256; a is b` may be `True` because CPython caches small ints. Strings may be interned. Both are implementation details, never logic.
            - Python 3.8+ warns `SyntaxWarning: "is" with 'int' literal`.
            - `float("nan") == float("nan")` is `False`, yet `x in [x]` is `True`: containers check identity first.
            - **Trap:** `if name is "admin":` can be `False` for a string built at runtime.
        """),
        deep=md(r"""
            Every object has an **identity** (where it lives; `id()` returns it), a **type**, and a **value**. `is` compares identities: it's a pointer comparison, always fast, and can't be customised. `==` compares values by calling `__eq__`, which each type defines.

            ```python
            a = [1, 2]
            b = a
            c = [1, 2]
            a == c, a is c, a is b    # (True, False, True)
            ```
            `id` values are only unique among objects alive at the same time. In `id([]) == id([])` the first list is freed before the second is created, so CPython may reuse the address and the result may be `True`. Don't store ids of short-lived objects.

            ### When to use is
            For singletons, where there is exactly one object of its kind: `None`, `True`, `False`, `Ellipsis`, `NotImplemented`, and your own sentinels like `MISSING = object()`.
            ```python
            class Weird:
                def __eq__(self, other):
                    return True
            w = Weird()
            w == None, w is None      # (True, False)
            ```
            `x is None` can't be fooled by a strange `__eq__` (NumPy arrays and pandas objects compare element-wise and don't return a plain bool), and it's faster. PEP 8 asks for `is None` / `is not None`.

            For booleans, prefer plain truthiness: `if flag:`. `flag is True` rejects truthy values like `1`, and `flag == True` accepts `1` and `1.0` because `True == 1`. Use `is True` only when you must distinguish `True` from other truthy values.

            ### Caching and interning: implementation details
            CPython pre-creates the integers from -5 to 256 and reuses them, so any two names holding `100` point to the same object. Larger ints computed at runtime are usually separate objects. Similarly, CPython **interns** some strings (identifier-like literals, names) so equal ones share an object, and the compiler may merge equal constants within one code unit. None of this is guaranteed by the language, and results change between the REPL and a script, between versions, and between implementations like PyPy. `sys.intern(s)` interns a string on purpose, which can save memory and speed up dict lookups when you have many repeated keys.

            Because `x is 300` sometimes "works", Python 3.8+ emits `SyntaxWarning: "is" with 'int' literal. Did you mean "=="?` when you compare with a literal. Treat it as a bug report.

            ### NaN
            ```python
            x = float("nan")
            x == x          # False: IEEE 754 says NaN equals nothing
            x in [x]        # True
            ```
            Container membership, `list.index`, `list.count` and dict lookups test `is` first and `==` second. That shortcut makes `x in [x]` true even though `x == x` is false. A *different* NaN object (`float("nan") in [x]`) is not found. Use `math.isnan` to test for NaN.

            ### Types
            `type(x) is int` is an exact type check; it rejects subclasses (`type(True) is int` is `False`). `isinstance(x, int)` accepts subclasses (`isinstance(True, int)` is `True`) and is usually what you want.

            **Use it when** `is` checks for `None` and sentinels; `==` for comparing numbers, strings, lists and every other value.
        """),
        interview=[
            card("What's the difference between `is` and `==`?",
                 "`==` checks whether two objects have equal values by calling `__eq__`. `is` checks whether two names refer to the very same object (same identity) and can't be overridden. Two separate lists `[1] == [1]` is True, `[1] is [1]` is False.",
                 twists=["Give a case where `a == b` is False but `a is b` is True.",
                         "Which of these is guaranteed: `[] is []`, `None is None`, `256 is 256`?"]),
            card("Why does `a = 256; b = 256; a is b` give True but it can be False for 257?",
                 "CPython caches small integers from -5 to 256, so they're shared objects. Larger ints are often separate objects, though constants in the same code block may be merged. It's an implementation detail: never use `is` to compare numbers.",
                 twists=["Why does Python 3.8+ print a SyntaxWarning for `if x is 5:`?"], trap=True),
            card("Why write `if x is None` instead of `if x == None`?",
                 "`None` is a singleton, so identity is the correct test. `==` calls `__eq__`, which a class can override to return True or an array, while `is` can't be fooled and is faster. PEP 8 recommends `is None`.",
                 twists=["A NumPy array `arr == None` returns what, and why does `if arr == None:` then fail?"]),
            card("Is string identity reliable for comparing strings?",
                 "No. CPython interns some strings, so `'abc' is 'abc'` may be True, but strings built at runtime (concatenation, input, file reads) are usually separate objects. Always compare strings with `==`.",
                 twists=["When would you call `sys.intern` deliberately?"], trap=True),
            card("`x = float('nan')`. What are `x == x` and `x in [x]`?",
                 "`False` and `True`. NaN never equals anything, but `in` checks identity before equality, and it's the same object. Use `math.isnan(x)` to detect NaN.",
                 twists=["What does `[float('nan')].count(float('nan'))` return?"], trap=True),
        ],
        checks=[
            predict(r"""
                a = [1, 2]
                b = a
                c = [1, 2]
                print(a == c, a is c, a is b)
            """, ["True False True", "True True True", "False False True", "True False False"], 0,
                    "`c` has equal contents but is a different object; `b` is the same object as `a`."),
            predict(r"""
                x = float("nan")
                print(x == x, x is x, x in [x])
            """, ["False True True", "False True False", "True True True", "False False False"], 0,
                    "NaN is unequal to itself, but list membership checks identity first."),
            predict(r"""
                class Agreeable:
                    def __eq__(self, other):
                        return True

                a = Agreeable()
                print(a == None, a is None)
            """, ["True False", "False False", "True True", "Error: TypeError"], 0,
                    "`__eq__` can say anything; `is` checks identity and can't be overridden. That's why `is None` is the idiom."),
            review("An AI wrote this permission check. What's wrong?",
                   r"""
                   def is_admin(user):
                       role = user.get("role", "").strip().lower()
                       return role is "admin"
                   """,
                   ["Line 3: `is` compares identity; a runtime-built string is usually a different object, so this can be False for 'admin'",
                    "Line 2: strip() must come after lower()",
                    "Line 3: should be `role in 'admin'`",
                    "Nothing is wrong"], 0,
                   "`strip().lower()` builds a new string, which is rarely the same object as the literal. Use `==`. Python also emits a SyntaxWarning for `is` with a literal."),
        ],
        skill="pyi-mutability",
        docs="https://docs.python.org/3/reference/expressions.html#is-not",
    ),

    # ------------------------------------------------------------------ complexity
    topic(
        "ds-complexity", "Time complexity of built-in operations", "interview", 3, 4, 22,
        covers=[
            "Big-O in one line, and amortized cost",
            "list: index, assign, len, append, pop() are O(1); append is amortized",
            "list: insert(0)/pop(0), in, remove, index, count are O(n)",
            "slicing and copying are O(k)/O(n); extend is O(k)",
            "sort is O(n log n) (Timsort, O(n) on already-sorted runs); min/max/sum are O(n)",
            "dict/set get, set, delete and in: O(1) average, O(n) worst case",
            "x in d.values() is O(n)",
            "collections.deque for O(1) at both ends (but O(n) indexing in the middle)",
            "string building: join instead of += in a loop",
            "hidden quadratic loops: list membership inside a loop",
            "heapq for top-k and priority queues; bisect on sorted lists",
            "space cost: lists vs generators",
        ],
        brief=md(r"""
            - **List**: `a[i]`, `a[i] = x`, `len`, `append`, `pop()` are O(1). `append` is amortized: an occasional resize, averaged out.
            - **List** O(n): `insert(0, x)`, `pop(0)`, `x in a`, `remove`, `index`, `count`, `min`, `max`, `sum`, `copy`.
            - Slicing `a[i:j]` is O(j - i). `sort`/`sorted` is O(n log n).
            - **Dict and set**: get, set, delete and `in` are O(1) on average, O(n) in the rare worst case. `x in d.values()` is O(n).
            - Need a queue? `collections.deque` gives O(1) `append`, `appendleft`, `pop` and `popleft`.
            - Build strings with `"".join(parts)`, not `+=` in a loop.
            - `heapq` gives O(log n) push and pop; `heapq.nlargest(k, a)` beats a full sort for small k.
            - **Trap:** `[x for x in a if x in b]` with a list `b` is O(n·m). Make `b` a set first.
        """),
        deep=md(r"""
            Big-O describes how the work grows with input size `n`. You don't need exact numbers in interviews, but you do need to know which built-in calls are constant time and which quietly scan everything.

            ### Lists: a dynamic array
            A list is a contiguous array of references with spare room at the end.
            - O(1): `a[i]`, `a[i] = x`, `len(a)`, `a[-1]`.
            - O(1) amortized: `a.append(x)`, `a.pop()`.
            - O(n), shifts every item: `a.insert(0, x)`, `a.pop(0)`, `del a[0]`.
            - O(n), linear scan: `x in a`, `a.index(x)`, `a.count(x)`, `a.remove(x)`, `min`, `max`, `sum`.
            - O(length of the result): `a[i:j]`, `a.copy()`, `a + b`. `a.extend(b)` is O(len(b)).
            - O(n log n): `a.sort()`, `sorted(a)`.

            **Amortized** O(1) means most appends are instant, and when the array fills up Python allocates a bigger one and moves everything. Because the size grows by a proportion each time, the total work for n appends stays O(n).

            Python's sort is Timsort (with a smarter merge policy since 3.11). It finds runs that are already in order, so sorted or nearly sorted input takes close to O(n).

            ### Dicts and sets: hash tables
            Lookup, insert, delete and `in` cost O(1) on average: hash the key, jump to a slot, confirm with `==`. Worst case is O(n), when many keys land in the same slots (badly written `__hash__`, or a deliberate collision attack). Iterating is O(n). `x in d` checks keys; `x in d.values()` scans every value.

            ### The classic hidden O(n²)
            ```python
            def common(a, b):
                return [x for x in a if x in b]          # O(len(a) * len(b)) with a list b

            def common(a, b):
                lookup = set(b)                          # O(len(b)) once
                return [x for x in a if x in lookup]     # O(len(a))
            ```
            With 100,000 items each, the first version does up to 10 billion comparisons; the second does about 200,000 operations.

            ### Queues
            `list.pop(0)` shifts the whole list, so a BFS using it is O(n²) overall.
            ```python
            from collections import deque
            q = deque([start])
            q.append(x)      # O(1)
            q.popleft()      # O(1)
            ```
            A deque is a linked list of blocks: both ends are O(1), but `q[i]` in the middle is O(n).

            ### Strings
            Strings are immutable, so `s += piece` may copy everything built so far each time, giving O(n²) for n pieces. CPython sometimes optimises this in place, but it's not guaranteed (and fails when another reference exists). Collect pieces in a list and `"".join(parts)` once: O(total length).

            ### Heaps and sorted lists
            `heapq.heappush` and `heappop` are O(log n), and `heapify` is O(n). Use them for priority queues, and `heapq.nlargest(k, a)` (O(n log k)) instead of `sorted(a)[-k:]`. On a sorted list, `bisect.bisect_left` finds a position in O(log n), but `bisect.insort` is still O(n) because the insert shifts items.

            ### Space
            A list comprehension stores every result; a generator expression stores one at a time. `sum(x * x for x in range(10**8))` runs in constant memory; the list version needs gigabytes.

            **Use it when** you pick a container or spot why code is slow. Rule of thumb: membership tests belong in sets and dicts, queues belong in deques, and nothing that runs inside a loop should scan a list.
        """),
        interview=[
            card("What's the time complexity of `x in list` vs `x in set`?",
                 "O(n) for a list, because it compares each element in turn. O(1) on average for a set, because it hashes `x` and checks one slot (O(n) only in pathological collision cases).",
                 twists=["Is `key in d.values()` O(1)?",
                         "Converting the list to a set first costs O(n). When is that worth it?"], trap=True),
            card("Why is `list.append` O(1) amortized and not just O(1)?",
                 "The list over-allocates spare slots. When they run out it allocates a bigger array and copies all items, an O(n) step. Because the capacity grows proportionally, these copies are rare and n appends cost O(n) in total, so O(1) each on average.",
                 twists=["Which is O(n): `a.append(x)`, `a.pop()`, `a.pop(0)` or `a[-1]`?"]),
            card("How would you implement a queue in Python, and why not with a list?",
                 "`collections.deque` with `append` and `popleft`, both O(1). `list.pop(0)` and `insert(0, x)` shift every element, so a list-based queue is O(n) per dequeue.",
                 twists=["Your BFS on a 1M-node graph is slow and uses `queue.pop(0)`. What's the fix and new complexity?"]),
            card("What's the complexity of Python's `sort`?",
                 "O(n log n) worst and average, O(n) best on already-sorted data, using Timsort, a stable merge/insertion hybrid that exploits existing runs. Extra space is O(n).",
                 twists=["Is `sorted(a)[0]` a good way to find the minimum?"]),
            card("Why is building a string with `+=` in a loop discouraged?",
                 "Strings are immutable, so each `+=` can copy the whole string built so far: O(n²) for n pieces. CPython sometimes optimises it, but not reliably. `''.join(pieces)` is O(total length).",
                 twists=["Why does the CPython `+=` optimisation stop working when another variable refers to the same string?"]),
            card("What's the worst-case complexity of a dict lookup, and when does it happen?",
                 "O(n), when many keys hash to colliding slots, for example a class whose `__hash__` returns a constant, or crafted inputs. Python randomises `str` and `bytes` hashes per process to make such attacks on web inputs hard.",
                 twists=["What happens to dict performance if every key's `__hash__` returns 1?"]),
        ],
        checks=[
            concept("On a list of n items, which operation is O(n)?",
                    ["a.insert(0, x)", "a.append(x)", "a[-1]", "len(a)"], 0,
                    "Inserting at the front shifts every existing item one place right."),
            review("An AI wrote this to find customers who also appear in a blocklist. Both lists have ~200,000 entries. What's wrong?",
                   r"""
                   def flagged(customers, blocklist):
                       return [c for c in customers if c in blocklist]
                   """,
                   ["Line 2: `in` on a list is O(n), so this is O(n*m); convert blocklist to a set first",
                    "Line 2: comprehensions are slower than loops",
                    "Line 2: `in` doesn't work on strings",
                    "Nothing is wrong"], 0,
                   "Each `in blocklist` scans the list: about 4e10 comparisons. `blocked = set(blocklist)` makes each check O(1) and the whole function O(n + m)."),
            review("An AI wrote this breadth-first search. What's the main problem at scale?",
                   r"""
                   def bfs(graph, start):
                       seen = {start}
                       queue = [start]
                       while queue:
                           node = queue.pop(0)
                           for nxt in graph[node]:
                               if nxt not in seen:
                                   seen.add(nxt)
                                   queue.append(nxt)
                       return seen
                   """,
                   ["Line 5: `pop(0)` shifts the list each time, making BFS O(V²); use deque.popleft()",
                    "Line 7: `not in seen` is O(n) on a set",
                    "Line 2: `{start}` creates a dict",
                    "Nothing is wrong"], 0,
                   "`list.pop(0)` is O(n). With `collections.deque` and `popleft()` the search is O(V + E)."),
            concept("Which lookup is O(n) on a dict `d` with n entries?",
                    ["v in d.values()", "k in d", "d.get(k)", "d.keys() & {k}"], 0,
                    "Values aren't hashed for lookup, so `in d.values()` scans them. Key views are set-like, so the `&` with a one-item set costs O(1)."),
        ],
        skill="dsa-complexity",
        docs="https://docs.python.org/3/faq/design.html#how-are-lists-implemented-in-cpython",
    ),

    # ------------------------------------------------------------------ unicode and bytes
    topic(
        "ds-unicode-bytes", "Unicode, bytes and encodings", "interview", 2, 4, 20,
        covers=[
            "str is a sequence of Unicode code points; len counts code points",
            "ord, chr and escapes (\\x, \\u, \\U, \\N{...})",
            "bytes is an immutable sequence of ints 0-255; indexing gives an int",
            "b'' literals allow only ASCII characters",
            "bytearray is the mutable version",
            "encode (str to bytes) and decode (bytes to str); UTF-8 is the default",
            "UTF-8 uses 1-4 bytes per code point",
            "errors= strict, replace, ignore, backslashreplace; UnicodeDecodeError and UnicodeEncodeError",
            "mixing str and bytes raises TypeError",
            "open() text mode uses the locale encoding by default: pass encoding='utf-8' (PEP 686)",
            "decode at the edges: multi-byte characters split across chunks",
            "normalization (NFC/NFD) and casefold for comparison",
            "bytes.hex() and bytes.fromhex()",
        ],
        brief=md(r"""
            - `str` holds Unicode **code points**; `bytes` holds raw **ints 0-255**. They never mix: `"a" + b"a"` is a `TypeError`.
            - `s.encode("utf-8")` makes bytes; `b.decode("utf-8")` makes a str. UTF-8 is the default for both methods.
            - UTF-8 uses 1-4 bytes per character: `len("é")` is 1, `len("é".encode())` is 2.
            - `b[0]` is an `int`, not a byte string. `bytearray` is the mutable version.
            - Bad input raises `UnicodeDecodeError`; `errors="replace"` swaps it for `�` instead.
            - `ord("A")` is `65`, `chr(65)` is `'A'`.
            - Always pass `encoding="utf-8"` to `open()` for text; the default depends on the OS locale.
            - Compare user text with `unicodedata.normalize("NFC", s)` and `s.casefold()`.
            - **Trap:** decoding a byte stream chunk by chunk can split a multi-byte character and crash.
        """),
        deep=md(r"""
            Text and binary data are separate types in Python 3. Programs read **bytes** from files, sockets and subprocesses, **decode** them into `str` at the edge, work with `str` inside, and **encode** back to bytes on the way out.

            ### str: code points
            A `str` is a sequence of Unicode code points (numbers up to 0x10FFFF). `len` counts code points, not bytes or what the eye sees as characters.
            ```python
            ord("€"), chr(8364)       # (8364, '€')
            "é" == "é"           # True: \u takes 4 hex digits, \U takes 8, \x takes 2
            "\N{SNAKE}"               # '🐍' by Unicode name
            ```

            ### bytes and bytearray
            ```python
            b = b"hi\x00\xff"
            b[0]          # 104: indexing gives an int
            b[:2]         # b'hi': slicing gives bytes
            b"é"          # SyntaxError: bytes literals allow only ASCII characters
            ba = bytearray(b"abc"); ba[0] = 65   # bytearray(b'Abc')
            b.hex(), bytes.fromhex("6869")       # ('686900ff', b'hi')
            ```

            ### Encoding and decoding
            An **encoding** maps code points to bytes. UTF-8 is the standard: ASCII characters take 1 byte, most European and Middle Eastern scripts 2, most Asian scripts 3, emoji 4.
            ```python
            s = "café"
            data = s.encode("utf-8")   # b'caf\xc3\xa9'
            len(s), len(data)          # (4, 5)
            data.decode("utf-8")       # 'café'
            data.decode("latin-1")     # 'cafÃ©'  wrong codec: mojibake, no error
            ```
            Not every byte sequence is valid UTF-8. `b"\xff".decode("utf-8")` raises `UnicodeDecodeError`. Encoding can fail too: `"é".encode("ascii")` raises `UnicodeEncodeError`. The `errors=` argument picks a policy:
            ```python
            b"ok\xff".decode("utf-8", errors="replace")           # 'ok�' (shows as �)
            b"ok\xff".decode("utf-8", errors="ignore")            # 'ok'  (silently loses data)
            "é".encode("ascii", errors="backslashreplace")        # b'\\xe9'
            ```
            Default to `strict` so bad data is loud; use `replace` for logs and display.

            ### Files
            `open(path)` in text mode decodes with the locale's preferred encoding, which is often cp1252 on Windows and UTF-8 elsewhere. The same script can then work on your laptop and crash on a colleague's machine. Write `open(path, encoding="utf-8")` every time, and use `"rb"`/`"wb"` for binary data. PEP 686 makes UTF-8 mode the default from Python 3.15; explicit encodings keep older versions safe too.

            ### Streams: decode once, or incrementally
            A UTF-8 character can straddle two network or file chunks. Decoding each chunk alone then fails on the half character. Join the bytes first, read in text mode, or use an incremental decoder:
            ```python
            import codecs
            dec = codecs.getincrementaldecoder("utf-8")()
            text = dec.decode(chunk1) + dec.decode(chunk2, final=True)
            ```

            ### Comparing text
            The same visible text can have different code points. `"é"` can be one code point (U+00E9) or `e` plus a combining accent (U+0301), so they compare unequal and have different lengths. `unicodedata.normalize("NFC", s)` composes them into one canonical form. For case-insensitive matching use `casefold()`, which handles cases `lower()` misses: `"Straße".casefold() == "STRASSE".casefold()` is `True`.

            **Use it when** you read files or network data, hash or sign text (hash the encoded bytes), count storage size, or compare user-entered names.
        """),
        interview=[
            card("What's the difference between `str` and `bytes` in Python 3?",
                 "`str` is a sequence of Unicode code points (text); `bytes` is an immutable sequence of integers 0-255 (binary data). You convert with `str.encode()` and `bytes.decode()`, and mixing them raises `TypeError`.",
                 twists=["What type is `b'abc'[0]`?",
                         "Why does `hashlib.sha256('hello')` fail?"]),
            card("Why can `len(s)` differ from `len(s.encode())`?",
                 "`len(s)` counts code points; the encoded length counts bytes. In UTF-8 a code point takes 1 to 4 bytes, so `'é'` is 1 code point but 2 bytes, and an emoji is 4 bytes.",
                 twists=["A database column holds 255 bytes. Is `len(name) <= 255` a safe check?"], trap=True),
            card("What is a `UnicodeDecodeError` and how do you handle it?",
                 "It's raised when bytes aren't valid in the chosen encoding, often because the data is in a different encoding than assumed. Find and pass the right encoding; for display-only paths use `errors='replace'`. Avoid `errors='ignore'`, which silently loses data.",
                 twists=["Why does decoding with 'latin-1' never raise, and why is that not a fix?"]),
            card("Why should you always pass `encoding=` to `open()`?",
                 "Without it, text mode uses the platform's locale encoding (often cp1252 on Windows), so the same code can produce garbled text or crash on another machine. `encoding='utf-8'` makes it portable. PEP 686 makes UTF-8 the default from Python 3.15.",
                 twists=["A script reads a UTF-8 CSV fine on Linux but crashes on Windows. What's the likely one-argument fix?"]),
            card("Two strings both display as 'café' but `a == b` is False. Why?",
                 "One likely uses the precomposed `é` (U+00E9) and the other `e` plus a combining acute accent (U+0301). Normalize both with `unicodedata.normalize('NFC', s)` before comparing.",
                 twists=["Why is `casefold()` better than `lower()` for case-insensitive comparison?"]),
        ],
        checks=[
            predict(r"""
                s = "café"
                b = s.encode("utf-8")
                print(len(s), len(b), b[3])
            """, ["4 5 195", "4 4 233", "5 5 195", "4 5 b'\\xc3'"], 0,
                    "`é` encodes to two bytes, `0xC3 0xA9`. Indexing bytes returns an int, so `b[3]` is 195."),
            predict(r"""
                import unicodedata
                a = "é"
                b = "é"
                print(a == b, len(b), unicodedata.normalize("NFC", b) == a)
            """, ["False 2 True", "True 1 True", "False 1 False", "True 2 True"], 0,
                    "The combining form is two code points; NFC composes it into the single `é`."),
            predict(r"""
                print("ß".upper(), "ß".casefold() == "SS".casefold())
            """, ["SS True", "ß False", "SS False", "ß True"], 0,
                    "`ß` uppercases to `SS`, and `casefold` maps both sides to `ss`."),
            review("An AI wrote this to read text from a socket. What's wrong?",
                   r"""
                   def read_text(sock):
                       parts = []
                       while chunk := sock.recv(1024):
                           parts.append(chunk.decode("utf-8"))
                       return "".join(parts)
                   """,
                   ["Line 4: a multi-byte character can be split across chunks, so decode raises UnicodeDecodeError",
                    "Line 3: the walrus operator can't be used in a while condition",
                    "Line 5: join only works on bytes",
                    "Nothing is wrong"], 0,
                   "Collect the bytes and decode once (`b''.join(chunks).decode()`), or use `codecs.getincrementaldecoder('utf-8')`."),
        ],
        docs="https://docs.python.org/3/howto/unicode.html",
    ),
]

from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "ds-lists": {
        "hook": hook(
            picture="A list is a row of numbered boxes on a godown shelf, counted from 0. Adding a box at the end is quick. Pulling one out of the middle makes every box after it slide one place left and take a new number.",
            remember="A list changes in place. Its methods return None, and positions shift when items go in or out.",
        ),
        "checks": [
            scenario(
                "An order service builds the invoice like this: `items = []`, then for each of three warehouses `items.append(warehouse_items)`. The warehouses sent 4, 5 and 2 products, but the invoice shows only 3 line items. What's going on?",
                ["`append` adds each warehouse's whole list as one item; use `items.extend(warehouse_items)`",
                 "`append` overwrites the previous warehouse, so only the last three items remain",
                 "Lists can't hold more than one list, so Python kept the first item of each",
                 "The invoice counts unique products, and three of them repeat"], 0,
                "`append` adds exactly one item, even when that item is a list, so `items` ends up as three nested lists. `extend` (or `+=`) adds each element. Nothing is overwritten: all 11 products are there, just nested.",
            ),
            fill(
                "A text editor keeps actions in a list and Undo removes the most recent one. Fill the blank so this prints `type c 3`.",
                """
                history = []
                for action in ["type a", "type b", "bold", "type c"]:
                    history.append(action)
                undone = history.____
                print(undone, len(history))
                """,
                ["pop(0)", "pop()", "remove()", "clear()"], 1,
                "A list used as a stack adds and removes at the end: `pop()` takes the last item and returns it. `pop(0)` would undo the oldest action, `remove()` needs a value, and `clear()` empties everything and returns None.",
                expect="type c 3",
            ),
            predict(
                """
                row = [0] * 3
                row.insert(10, 7)
                row.insert(-1, 5)
                print(row, row.index(0), row.count(0))
                """,
                ["[0, 0, 0, 7, 5] 0 3", "Error: IndexError", "[0, 0, 0, 5, 7] 0 3", "[5, 0, 0, 0, 7] 1 3"], 2,
                "`insert` never raises for a far-off index: position 10 just means the end. `insert(-1, x)` puts `x` before the current last item, not after it, so 5 lands before 7.",
            ),
        ],
    },
    "ds-sorting": {
        "hook": hook(
            picture="Sorting with `key=` is arranging answer sheets by the roll number in the corner: you look only at the corner, never the whole sheet. Python's sort is also polite: two sheets with the same roll number stay in the order they were handed in.",
            remember="`sorted()` gives a new list; `.sort()` changes this one and returns None. Equal keys keep their original order.",
        ),
        "checks": [
            scenario(
                "A coding contest's rows arrive in submission order. The leaderboard uses `sorted(rows, key=lambda r: r.score, reverse=True)`. Two students tie on 450 points. The rule says the earlier submission ranks higher. Does this code follow the rule?",
                ["No: `reverse=True` flips the ties too, so the later submitter ranks higher",
                 "Only if you write `key=lambda r: -r.score` instead of `reverse=True`",
                 "Yes: the sort is stable even with `reverse=True`, so tied rows keep submission order",
                 "No: rows with equal keys come out in an unpredictable order"], 2,
                "Python's sort is stable, and `reverse=True` keeps that: equal keys stay in their input order rather than being flipped. `-r.score` gives the same result here; it's just not needed.",
            ),
            order(
                "Arrange the lines to print students grouped by section, and alphabetically within each section, using two stable sorts.",
                ["students = [(\"Zoya\", \"A\"), (\"Meera\", \"B\"), (\"Anu\", \"A\"), (\"Bala\", \"B\")]",
                 "students.sort(key=lambda s: s[0])",
                 "students.sort(key=lambda s: s[1])",
                 "for name, section in students:",
                 "    print(section, name)"],
                "With stable sorts, sort by the minor key (name) first and the major key (section) last. The last sort decides the main order, and stability keeps the names sorted inside each section. In the other order you get one list by name.",
                expect="A Anu\nA Zoya\nB Bala\nB Meera",
            ),
            review(
                "An AI wrote this to find the newest release for an update checker. With `[\"1.9.2\", \"1.10.0\", \"1.2.11\"]` it says `1.9.2` is newest. What's wrong?",
                """
                def latest_version(versions):
                    # versions look like "1.9.2", "1.10.0", "1.2.11"
                    return sorted(versions)[-1]
                """,
                ["Line 3: `[-1]` should be `[0]`, because sorted() puts the biggest first",
                 "Line 3: it compares text character by character, so \"1.9\" beats \"1.10\"; sort with `key=lambda v: tuple(map(int, v.split(\".\")))`",
                 "Line 3: sorted() can't compare strings that contain dots",
                 "Nothing is wrong: \"1.9.2\" is the newest"], 1,
                "Strings compare one character at a time, and `\"9\" > \"1\"`, so `\"1.9.2\"` sorts after `\"1.10.0\"`. Turning each version into a tuple of ints compares 9 with 10 as numbers. `sorted()` is ascending, so `[-1]` is the right end.",
            ),
        ],
    },
    "ds-tuples": {
        "hook": hook(
            picture="A tuple is a printed boarding pass: flight, seat and bag tag are fixed once it's issued. The pass can't swap your bag for another, but you can still stuff more clothes into that bag. A list is your packing checklist, which you keep editing.",
            remember="A tuple's slots can't change, but a mutable object inside one can. The comma makes a tuple, not the brackets.",
        ),
        "checks": [
            scenario(
                "A scraper's settings file has `DELAY = 2,` (the comma was left over from copying a dict entry). `time.sleep(DELAY)` now raises a `TypeError` that mentions a tuple. What happened?",
                ["`time.sleep` only accepts floats, so write `2.0`",
                 "The settings module was imported twice, so `DELAY` holds both values",
                 "Constants in capitals are read-only, so `sleep` can't use them",
                 "The trailing comma made `DELAY` the tuple `(2,)`; delete the comma"], 3,
                "The comma, not the brackets, creates a tuple, so `DELAY = 2,` is `(2,)`. `time.sleep` accepts ints and floats alike; it's the tuple it rejects.",
            ),
            fill(
                "Each order holds an id and a (city, PIN) pair. Fill the blank so the loop unpacks the city directly and prints `ORD1 Pune` and `ORD2 Delhi`.",
                """
                orders = [("ORD1", ("Pune", 411001)), ("ORD2", ("Delhi", 110001))]
                for order_id, ____ in orders:
                    print(order_id, city)
                """,
                ["(city, pin)", "city, pin", "city", "*city"], 0,
                "Nested unpacking mirrors the data's shape: each item is `(id, (city, pin))`. Without the brackets Python expects three values per item and raises `ValueError`. A bare `city` gets the whole pair, and `*city` collects it into a list.",
                expect="ORD1 Pune\nORD2 Delhi",
            ),
            predict(
                "print((2, \"a\") < (2, \"b\"), (1, 99) < (2,), (3,) < (3, 0), max([(5, 1), (5, 0, 9)]))",
                ["True False True (5, 0, 9)", "True True True (5, 1)", "True False False (5, 1)", "Error: TypeError"], 1,
                "Tuples compare item by item and stop at the first difference: `1 < 2` settles the second one whatever follows. A tuple that's a prefix of another is smaller. For `max`, `1 > 0` decides it before length matters.",
            ),
        ],
    },
    "ds-dicts": {
        "hook": hook(
            picture="A dict is your phone's contact list. Type a name and the number appears instantly, however many contacts you have. Finding who owns a number means scrolling through everyone. And one name can't be saved twice: saving it again replaces the old number.",
            remember="Keys are unique and found instantly. `d[k]` crashes on a missing key; `d.get(k, default)` doesn't.",
        ),
        "checks": [
            scenario(
                "A food delivery app merges settings with `final = user_settings | DEFAULTS`. Users say their dark mode keeps switching back to light after every login. What's the bug?",
                ["`|` only works on sets, so the merge silently fails",
                 "With `|`, the right-hand dict wins on shared keys, so defaults overwrite the user's choices; use `DEFAULTS | user_settings`",
                 "`|` keeps the first value it sees, so it needs `update()` to overwrite",
                 "Dicts lose insertion order when merged, so the keys get mixed up"], 1,
                "In `a | b` (3.9+), keys from `b` overwrite those from `a`, the same as `{**a, **b}` and `a.update(b)`. Put the defaults on the left and the user's values on the right.",
            ),
            order(
                "Arrange the lines to group exam results by grade, so it prints `{'A': ['Asha', 'Neel'], 'B': ['Kabir']}`.",
                ["from collections import defaultdict",
                 "by_grade = defaultdict(list)",
                 "for name, grade in [(\"Asha\", \"A\"), (\"Kabir\", \"B\"), (\"Neel\", \"A\")]:",
                 "    by_grade[grade].append(name)",
                 "print(dict(by_grade))"],
                "`defaultdict(list)` creates an empty list the first time a grade is seen, so `append` never hits a `KeyError`. Keys keep the order they were first added, so `A` comes before `B`.",
                expect="{'A': ['Asha', 'Neel'], 'B': ['Kabir']}",
            ),
            review(
                "An AI wrote this to read a retry setting. An admin sets `\"retries\": 0` to turn retries off, but the job still retries 3 times. What's wrong?",
                """
                def get_retries(config):
                    return config.get("retries") or 3
                """,
                ["Line 2: `get` raises `KeyError` when \"retries\" is missing",
                 "Line 2: it should be `config[\"retries\"]` so the 0 is read correctly",
                 "Line 2: `or 3` replaces any falsy value, including a real 0; use `config.get(\"retries\", 3)`",
                 "Nothing is wrong: 0 retries isn't a valid setting"], 2,
                "`get` returns the 0 correctly, but `0 or 3` is 3. `get(key, default)` uses the default only when the key is missing. `config[\"retries\"]` would read the 0 but crash when the key is absent.",
            ),
        ],
    },
    "ds-sets": {
        "hook": hook(
            picture="A set is the guest list a guard holds at a wedding gate. Each name appears once, and the guard answers 'is this name on it?' instantly, without caring what order names were written in. Put two families' lists side by side and you can read off who's on both, on either, or on just one.",
            remember="Sets hold unique, hashable items with instant `in`. They have no order and no positions.",
        ),
        "checks": [
            scenario(
                "You deduplicate product IDs like `\"SKU-0042\"` with `ids = list(set(ids))`, then do a seeded train/test split. The ML team says the split changes on every run, even though the seed never changes. Why?",
                ["`set()` drops a few IDs at random when the list is large",
                 "The seed has to be set before calling `set()`",
                 "String hashes are randomised per process, so the set's order (and the list's) differs each run; use `sorted(set(ids))` or `list(dict.fromkeys(ids))`",
                 "Train/test splits ignore the seed for lists built from sets"], 2,
                "A seeded split is only repeatable if its input arrives in the same order. Python randomises string hashes in each new process, so iterating a set of strings can give a different order every run. Sorting, or `dict.fromkeys`, makes the order fixed.",
            ),
            fill(
                "An app checks whether a user's granted permissions cover everything a page needs. Fill the blank so this prints `True`.",
                """
                granted = {"read", "write", "comment"}
                needed = {"read", "comment"}
                print(needed ____ granted)
                """,
                ["in", ">=", "<=", "-"], 2,
                "`needed <= granted` asks 'is every needed permission granted?' (subset). `>=` asks the reverse. `in` looks for the whole set as one element, which fails because a set isn't hashable. `-` returns the missing ones, here `set()`.",
                expect="True",
            ),
            predict(
                """
                s = {3, 1, 2}
                s.add(2)
                s.update("21")
                print(len(s), 2 in s, "2" in s)
                """,
                ["3 True False", "4 True True", "Error: TypeError", "5 True True"], 3,
                "Adding 2 again changes nothing. `update` loops over its argument, so the string adds the characters `\"2\"` and `\"1\"`, which are different from the ints 2 and 1. That makes 5 items.",
            ),
        ],
    },
    "ds-comprehensions": {
        "hook": hook(
            picture="A comprehension reads like an order slip at a gift shop: 'a gift box for each customer on today's list, if they spent over 500'. What you make comes first, then where it comes from, then who qualifies. Read it in that order and it sounds like a sentence.",
            remember="`[make for item in source if keep]`. An if/else before `for` changes items; an `if` after it filters them.",
        ),
        "checks": [
            scenario(
                "You must count error lines in an 8 GB server log on a laptop with 8 GB of RAM. Your first try, `len([ln for ln in f if \"ERROR\" in ln])`, runs out of memory. What's the best change?",
                ["Use a set comprehension to drop repeated lines first",
                 "Read with `f.read().splitlines()` and filter that",
                 "Wrap the list comprehension in `tuple()` to save memory",
                 "Use `sum(1 for ln in f if \"ERROR\" in ln)`, which handles one line at a time"], 3,
                "The brackets build a list holding every matching line before `len` runs. A generator expression hands lines to `sum` one at a time, so memory stays flat. `f.read()` loads the whole file at once, which is even worse.",
            ),
            order(
                "This comprehension lists cinema seats, skipping seat 2 in every row: `[f\"{row}{n}\" for row in \"AB\" for n in range(1, 4) if n != 2]`. Arrange the loop version so it prints the same list.",
                ["seats = []",
                 "for row in \"AB\":",
                 "    for n in range(1, 4):",
                 "        if n != 2:",
                 "            seats.append(f\"{row}{n}\")",
                 "print(seats)"],
                "Read a comprehension's `for` and `if` clauses left to right and they become nested blocks in that same order, with the output expression in the innermost one.",
                expect="['A1', 'A3', 'B1', 'B3']",
            ),
            predict(
                """
                words = ["apple", "avocado", "banana", "blueberry"]
                by_letter = {w[0]: w for w in words}
                print(by_letter)
                """,
                ["{'a': 'apple', 'b': 'banana'}", "{'a': ['apple', 'avocado'], 'b': ['banana', 'blueberry']}",
                 "{'a': 'avocado', 'b': 'blueberry'}", "Error: KeyError"], 2,
                "A dict comprehension assigns key by key, so a repeated key is overwritten and the last word wins. It never groups values into lists; for that, use `setdefault` or `defaultdict(list)` in a loop.",
            ),
        ],
    },
    "ds-looping": {
        "hook": hook(
            picture="`zip` works like a jacket zipper: it joins one tooth from each side at a time and stops the moment either side runs out. `enumerate` is the token machine at a bank counter, stamping 1, 2, 3 on people as they walk past.",
            remember="`zip` stops at the shortest input and `enumerate` gives (count, item). Both are used up after one pass.",
        ),
        "checks": [
            scenario(
                "In a stock dashboard script, `pairs = zip(dates, prices)` is created once at the top. `best_day(pairs)` runs first and works. Then `plot(pairs)` draws an empty chart, with no error. What's going on?",
                ["`zip` is an iterator, and `best_day` used it up; build `list(zip(...))` once or call `zip` again",
                 "`plot` needs `strict=True` on the `zip`",
                 "`best_day` sorted the pairs in place and emptied them",
                 "`zip` stops at the shortest input, and `prices` was empty"], 0,
                "`zip` returns a lazy, single-use iterator. After one full pass it yields nothing, and looping over an empty iterator raises no error. The data didn't change: `best_day` worked on the same inputs.",
            ),
            fill(
                "A fitness app shows the change in steps from each day to the next. Fill the blank so this prints `[2500, -500, 3000]`.",
                """
                from itertools import pairwise
                steps = [4000, 6500, 6000, 9000]
                changes = [b - a for a, b in ____]
                print(changes)
                """,
                ["zip(steps[1:], steps)", "enumerate(steps)", "zip(steps, steps)", "pairwise(steps)"], 3,
                "`pairwise` (3.10+) yields neighbours `(s0, s1), (s1, s2), ...`. `zip(steps[1:], steps)` makes the same pairs with the two sides swapped, so every sign flips. `enumerate` pairs each index with its value.",
                expect="[2500, -500, 3000]",
            ),
            review(
                "An AI wrote this for a results portal. For `[55, 38, 70]` it should return 2 (the second student failed) but returns 1. What's wrong?",
                """
                def first_failing(scores, pass_mark=40):
                    \"\"\"Return the 1-based position of the first failing score, or None.\"\"\"
                    for pos, s in enumerate(scores):
                        if s < pass_mark:
                            return pos
                    return None
                """,
                ["Line 3: `enumerate` yields (item, index), so the names are swapped",
                 "Line 3: positions start at 0; use `enumerate(scores, start=1)`",
                 "Line 6: returning None makes callers crash",
                 "Nothing is wrong"], 1,
                "`enumerate` counts from 0 unless you pass `start=`. The order is (index, item), so the names are right. Starting at 1 also avoids a nasty bug: position 0 is falsy, so `if first_failing(...)` would ignore a failing first student.",
            ),
        ],
    },
    "ds-mutability": {
        "hook": hook(
            picture="Passing a list around is like sharing a link to an online document, not emailing a copy: whatever anyone types, everyone sees. A shallow copy is a new document whose attachments are still links to the same files. Only a deep copy duplicates the attachments too.",
            remember="Assignment and function calls share the object. Copy on purpose, and deep-copy when things are nested.",
        ),
        "checks": [
            scenario(
                "A chess app saves undo history with `history.append(state)` after each move, where `state` is one dict it updates in place. Undo always jumps to the current position. Every entry in `history` shows the latest board. What's the fix?",
                ["Use a tuple for `history` so entries can't change",
                 "Append a snapshot: `copy.deepcopy(state)` (the board inside is nested)",
                 "Call `history.sort()` after each move so entries stay in order",
                 "Use `history += state` instead of `append`"], 1,
                "Every `append` stored a reference to the same dict, so all entries are one object. A snapshot copy fixes it, and since the board is nested, `state.copy()` would still share the inner board. A tuple of references would share it too.",
            ),
            order(
                "Arrange the lines so each row of a game board is its own list. It should print `[[1, 0], [0, 0]]`.",
                ["def fresh_board(size):",
                 "    board = []",
                 "    for _ in range(size):",
                 "        board.append([0] * size)",
                 "    return board",
                 "b = fresh_board(2)",
                 "b[0][0] = 1",
                 "print(b)"],
                "`[0] * size` runs again on every loop pass, so each row is a new list and changing one cell touches one row. `[[0] * size] * size` would repeat one row object, and all rows would show the 1.",
                expect="[[1, 0], [0, 0]]",
            ),
            predict(
                """
                def update(cart, extra):
                    cart.append(extra)
                    cart = cart + ["gift"]
                    cart.append("bag")
                    return cart

                mine = ["pen"]
                out = update(mine, "ink")
                print(mine, out)
                """,
                ["['pen', 'ink', 'gift', 'bag'] ['pen', 'ink', 'gift', 'bag']", "['pen'] ['pen', 'ink', 'gift', 'bag']",
                 "['pen', 'ink'] ['pen', 'ink', 'gift', 'bag']", "['pen', 'ink', 'bag'] ['pen', 'ink', 'gift', 'bag']"], 2,
                "The first `append` mutates the caller's list. `cart + [\"gift\"]` builds a new list and rebinds only the local name, so the later `append` changes that new list, not `mine`.",
            ),
        ],
    },
    "ds-identity": {
        "hook": hook(
            picture="Two ₹500 notes are equal: they buy the same things. But they're different notes with different serial numbers. `==` asks 'same value?'. `is` asks 'same note, same serial number?'.",
            remember="Use `==` to compare values. Use `is` only for None and other one-of-a-kind objects.",
        ),
        "checks": [
            scenario(
                "An API client retries when `code is 404`. The unit test (with a literal `404`) passes. In production the code comes from `int(header_value)`, and the retry never fires. Why?",
                ["`int()` returns a float for header values, so it can't match",
                 "404 is reserved in Python's int cache, so it can't be compared",
                 "The header must be decoded from bytes before `is` works",
                 "`is` checks identity; `int(...)` makes a new object that equals 404 but isn't the literal's object. Use `==`"], 3,
                "CPython caches only small ints (-5 to 256), and even that is an implementation detail. In the test both 404s were one shared constant, so `is` happened to work. Python 3.8+ also warns about `is` with a literal for this reason.",
            ),
            fill(
                "This lookup must tell 'key missing' apart from 'key stored with value None'. Fill the blank so it prints `None 0`.",
                """
                _MISSING = object()

                def lookup(d, key, default=_MISSING):
                    value = d.get(key, _MISSING)
                    if value ____ _MISSING:
                        return value
                    if default is _MISSING:
                        raise KeyError(key)
                    return default

                print(lookup({"a": None}, "a"), lookup({}, "b", 0))
                """,
                ["is", "==", "is not", "in"], 2,
                "A sentinel is a unique object compared by identity: `is not _MISSING` means a real value was found, even `None`. With `is` or `==` the found `None` is treated as missing and the first call raises `KeyError`. `in` fails because a plain object isn't a container.",
                expect="None 0",
            ),
            review(
                "An AI wrote this cache for a slow config parser. Weeks later, a service sometimes gets another file's settings. What's wrong?",
                """
                _cache = {}

                def parse(config_text):
                    key = id(config_text)
                    if key not in _cache:
                        _cache[key] = expensive_parse(config_text)
                    return _cache[key]
                """,
                ["Line 6: `in` on a dict scans every key, so it's too slow for a cache",
                 "Line 4: `id()` is unique only while the object lives; a new string can reuse a freed id and get stale results. Key on the text itself",
                 "Line 7: it should return a copy of the cached value",
                 "Nothing is wrong: `id()` is unique for every object"], 1,
                "Once an old string is freed, CPython can give the same id to a new object, so a different config can hit an old entry. It also misses for equal texts that are separate objects. Strings are hashable, so use `config_text` as the key.",
            ),
        ],
    },
    "ds-complexity": {
        "hook": hook(
            picture="Finding a name in an unsorted attendance register means reading every line: double the students, double the time. A register with an index tab for each roll number is one flip, however thick it gets. A register sorted by name lets you open the middle and halve the search each time.",
            remember="Ask how the work grows when the data doubles. A list search grows with it; a dict or set lookup doesn't.",
        ),
        "checks": [
            scenario(
                "Every minute, a shopping site must show the 10 best-rated products out of 5 million. What's the best approach?",
                ["`sorted(products, key=rating)[-10:]`, because sorting is always the fastest way",
                 "Add each product to a sorted list with `bisect.insort`, then slice the end",
                 "`heapq.nlargest(10, products, key=rating)`: one pass, holding only 10 items",
                 "Convert the products to a set first so each lookup is O(1)"], 2,
                "`nlargest` keeps a heap of 10, so it's about O(n log 10) with tiny memory. A full sort is O(n log n) and orders 5 million items you'll never show. `insort` finds the spot fast, but each insert shifts the list, which adds up to O(n^2).",
            ),
            order(
                "Arrange the lines to find two order amounts that exactly use up a ₹16 voucher, in a single pass with a dict. It should print `(2, 3)`.",
                ["def pair_for(amounts, target):",
                 "    seen = {}",
                 "    for i, amt in enumerate(amounts):",
                 "        if target - amt in seen:",
                 "            return seen[target - amt], i",
                 "        seen[amt] = i",
                 "print(pair_for([3, 8, 11, 5], 16))"],
                "Each dict lookup is O(1) on average, so the whole search is O(n) instead of comparing every pair (O(n^2)). Check before you store: storing 8 first would match 8 with itself and return `(1, 1)`.",
                expect="(2, 3)",
            ),
            review(
                "An AI wrote this login helper. `users` maps user id to email and has a million entries. Logins are slow. What's wrong?",
                """
                def find_user_by_email(users, email):
                    for user_id in users:
                        if users[user_id] == email:
                            return user_id
                    return None
                """,
                ["Line 3: `users[user_id]` is slow; use `users.get(user_id)`",
                 "Line 2: looping over a dict is O(n log n)",
                 "Lines 2-3: searching by value scans every user on each login, O(n); keep a second dict from email to user id",
                 "Nothing is wrong: dict lookups are O(1)"], 2,
                "Dicts are O(1) only for lookups by key; finding a key from a value means checking every entry. Build an email-to-id dict once (and keep it updated) so each login is a single O(1) lookup.",
            ),
        ],
    },
    "ds-unicode-bytes": {
        "hook": hook(
            picture="A str is a message; bytes are that message written in a code for sending, like Morse. `encode` writes it in a code, `decode` reads it back, and both sides need the same code book. Read UTF-8 bytes with the wrong book and 'café' comes out as 'cafÃ©'.",
            remember="Decode bytes into str when they arrive, work in str, encode when they leave. Always name the encoding.",
        ),
        "checks": [
            scenario(
                "Your Python script writes a CSV of student names in Hindi with `encoding=\"utf-8\"`. It looks right in a code editor, but when the college office opens it in Excel on Windows, the names show as garbage like `à¤…`. What's the usual fix?",
                ["Write it with `encoding=\"utf-8-sig\"`, which adds a byte-order mark so Excel knows it's UTF-8",
                 "Encode the names with `errors=\"ignore\"` so Excel skips bad bytes",
                 "Write it with `encoding=\"ascii\"`, which every program reads",
                 "Normalize the names to NFD before writing"], 0,
                "Without a BOM, Excel often guesses a legacy Windows encoding and reads each UTF-8 byte as its own character. `utf-8-sig` adds the BOM. ASCII can't store Devanagari at all, and `ignore` would delete the names.",
            ),
            fill(
                "An old sensor sends a byte that isn't valid UTF-8. The log must not crash and must keep the bad byte visible for debugging. Fill the blank so it prints `Temp: 23\\xb0C`.",
                """
                raw = b"Temp: 23\\xb0C"
                text = raw.decode("utf-8", errors=____)
                print(text)
                """,
                ["\"ignore\"", "\"strict\"", "\"backslashreplace\"", "\"replace\""], 2,
                "`backslashreplace` writes the bad byte as `\\xb0`, so nothing is lost. `ignore` silently drops it, `replace` shows `�` without the value, and `strict` raises `UnicodeDecodeError`. If you know the device sends Latin-1, decode with that instead and get `°`.",
                expect="Temp: 23\\xb0C",
            ),
            predict(
                """
                data = "₹5".encode()
                print(len(data), data[0], data[-1:], list(b"A1"))
                """,
                ["4 226 b'5' [65, 49]", "2 ₹ b'5' ['A', '1']", "4 226 53 [65, 49]", "2 8377 b'5' [65, 49]"], 0,
                "`₹` takes 3 bytes in UTF-8, plus 1 for `5`. Indexing bytes gives an int (226), but slicing gives bytes, so `data[-1:]` is `b'5'`, not 53. `list` of bytes gives the byte values.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.
from lib import concept  # noqa: E402

_MORE = {
    "ds-lists": [
        scenario(
            "A shopping cart helper does `cart = cart.append(item)`. Adding the first item works, but the second crashes with `AttributeError: 'NoneType' object has no attribute 'append'`. Why?",
            ["`append` can only be called once per list",
             "`append` changes the list in place and returns `None`, so `cart` now points to `None`",
             "Lists can't hold more than one string",
             "`append` returns a new list, but it's empty"], 1,
            "Methods that change a list (`append`, `sort`, `extend`, `insert`) return `None`. Just call `cart.append(item)` on its own line, with no assignment.",
        ),
        scenario(
            "A booking app frees a seat with `seats.remove(seat_no)`. When a user double-taps Cancel, the second tap crashes with `ValueError: list.remove(x): x not in list`. What's a good fix?",
            ["Use `seats.pop(seat_no)` instead",
             "Check `if seat_no in seats:` first (or catch ValueError) so a repeat cancel is harmless",
             "Use `del seats[seat_no]`",
             "Call `seats.clear()` and rebuild the list"], 1,
            "`remove` raises when the value isn't there. Making the cancel safe to repeat is the real fix. `pop` and `del` take a position, not a value, so they'd remove the wrong seat.",
        ),
        predict(
            """
            nums = [10, 20, 30, 40]
            x = nums.pop(1)
            del nums[-1]
            print(x, nums, nums.pop() + len(nums))
            """,
            ["20 [10, 30] 31", "20 [10] 31", "20 [10, 30] 32", "30 [10] 31"], 1,
            "Trap: Python works out all print arguments before printing. `nums.pop()` removes 30 while the arguments are being built, so by the time the list is shown, it's `[10]`. 30 + 1 = 31.",
        ),
        fill(
            "A token queue at a clinic. Fill the blank so this prints `1 2`: where `B07` first appears, and how many times.",
            """
            queue = ["A12", "B07", "C33", "B07"]
            print(queue.____("B07"), queue.count("B07"))
            """,
            ["index", "find", "count", "search"], 0,
            "`index` gives the position of the first match. `find` is a string method, not a list method, so it raises AttributeError. `count` would print `2 2`.",
            expect="1 2",
        ),
    ],
    "ds-sorting": [
        scenario(
            "A class list sorted with `sorted(names)` shows `Zoya` before `anu`. The teacher wants plain A-Z regardless of capitals. What's the fix?",
            ["`sorted(names, reverse=True)`",
             "`sorted(names, key=str.lower)`",
             "`sorted(names).lower()`",
             "`sorted(map(str.upper, names))`, and display those"], 1,
            "Uppercase letters have smaller code points than lowercase, so 'Z' < 'a'. A key compares the lowercase version but keeps the original names. Uppercasing the output changes what users see.",
        ),
        scenario(
            "Sorting a column of exam marks fails with `TypeError: '<' not supported between instances of 'NoneType' and 'int'`, because absent students have `None`. You want absentees at the end. What works?",
            ["`sorted(marks, key=lambda m: (m is None, m))`",
             "`sorted(marks, reverse=True)`",
             "`sorted(str(m) for m in marks)`",
             "`marks.sort(key=None)`"], 0,
            "The tuple key puts `False` (real marks) before `True` (None). Two Nones then compare their second parts, and `None == None` is fine. Turning numbers into strings sorts `\"100\"` before `\"35\"`.",
        ),
        predict(
            """
            from operator import itemgetter
            rows = [("Asha", 82), ("Ravi", 91), ("Neel", 82)]
            by_mark = itemgetter(1)
            print(max(rows, key=by_mark)[0], min(rows, key=by_mark)[0], sorted(rows, key=by_mark)[0][0])
            """,
            ["Ravi Asha Asha", "Ravi Neel Neel", "Ravi Asha Neel", "Neel Asha Asha"], 0,
            "On a tie, `min` and `max` return the first one they meet, and `sorted` is stable, so Asha (who comes first) stays ahead of Neel.",
        ),
        fill(
            "Play a playlist backwards without changing the list itself. Fill the blank so this prints `outro song intro intro`.",
            """
            playlist = ["intro", "song", "outro"]
            for track in ____:
                print(track, end=" ")
            print(playlist[0])
            """,
            ["reversed(playlist)", "playlist.reverse()", "sorted(playlist)", "playlist[::1]"], 0,
            "`reversed()` walks the list backwards without touching it, so `playlist[0]` is still `intro`. `playlist.reverse()` returns `None`, and looping over `None` raises TypeError.",
            expect="outro song intro intro",
        ),
    ],
    "ds-tuples": [
        scenario(
            "`def price_range(items): return min(items), max(items)`. A teammate writes `low = price_range(menu)` and then `low + 10` crashes with `TypeError: can only concatenate tuple (not \"int\") to tuple`. What's the fix?",
            ["`low, high = price_range(menu)`",
             "`low = int(price_range(menu))`",
             "Change the function to `return [min(items), max(items)]`",
             "`low = price_range(menu) + 0`"], 0,
            "Returning two values really returns one tuple. Unpack it into two names. Switching to a list still gives one object, and `int()` can't convert a tuple.",
        ),
        scenario(
            "A results function returns tuples like `(\"Asha\", 42, 88)`, and the code is full of `r[1]` and `r[2]`. Nobody remembers which is the roll number. What's the lightest fix?",
            ["Switch to lists, which are easier to read",
             "Use a `namedtuple` (or a small dataclass) so you write `r.roll` and `r.marks`",
             "Add a comment above every `r[2]`",
             "Convert each tuple to a string"], 1,
            "A namedtuple is still a tuple (unpacking and indexing keep working), but fields get names. Lists have the same unreadable indexes and are mutable.",
        ),
        predict(
            """
            t = (1, 2, 2, 3)
            u = t + (4,)
            print(t.count(2), u.index(3), len(t * 2), t)
            """,
            ["2 3 8 (1, 2, 2, 3)", "2 3 8 (1, 2, 2, 3, 4)", "2 2 4 (1, 2, 2, 3)", "Error: AttributeError"], 0,
            "`+` and `*` build new tuples and leave `t` alone, so `t` still has 4 items and `t * 2` has 8. Tuples have only two methods, `count` and `index`. In `u`, the 3 sits at position 3.",
        ),
        order(
            "A train seat map uses `(coach, seat)` tuples as dict keys. Arrange the lines so it looks up the seat after the smallest key and prints `Ravi 2`.",
            ['booked = {("S4", 21): "Anu", ("S4", 22): "Ravi"}',
             "coach, seat = min(booked)",
             "seat += 1",
             "print(booked[(coach, seat)], len(booked))"],
            "Tuples are hashable, so they work as keys, and they compare item by item, so `min` gives `(\"S4\", 21)`. Unpack, move to the next seat, then look it up.",
            expect="Ravi 2",
        ),
    ],
    "ds-dicts": [
        scenario(
            "In a food delivery app, a cart page does `menu[item_id][\"price\"]`. When a restaurant removes a dish, every cart holding it crashes with KeyError. What's the sensible fix?",
            ["Wrap the whole page in `try/except Exception`",
             "Use `menu.get(item_id)` and show 'no longer available' when it's `None`",
             "Never let restaurants remove dishes",
             "Use `menu.setdefault(item_id, {})[\"price\"]`"], 1,
            "`.get` returns `None` for a missing key instead of crashing, so you can handle the case on purpose. `setdefault` would quietly add an empty dish to the menu, and then still crash on `\"price\"`.",
        ),
        scenario(
            "A college election has 50,000 votes as a list of candidate names. You need the top 3 with their counts. What's the cleanest tool?",
            ["`Counter(votes).most_common(3)` from `collections`",
             "`sorted(set(votes))[:3]`",
             "`max(votes)` called three times",
             "`dict.fromkeys(votes, 0)` and then `sorted` on keys"], 0,
            "`Counter` counts in one pass and `most_common(n)` returns the top n as `(name, count)` pairs. A set loses the counts, and `max` on strings just finds the alphabetically last name.",
        ),
        predict(
            """
            stock = {"pen": 5, "ink": 0}
            names = stock.keys()
            stock["pad"] = 2
            del stock["ink"]
            print(list(names), stock.pop("cap", "none"))
            """,
            ["['pen', 'pad'] none", "['pen', 'ink'] none", "['pen', 'pad'] Error", "Error: KeyError"], 0,
            "`keys()` is a live view, not a copy, so it shows later changes. `pop` with a default returns the default when the key is missing, instead of raising.",
        ),
        fill(
            "Group order ids by city using a plain dict. Fill the blank so this prints `{'Pune': ['A1', 'C3'], 'Delhi': ['B2']}`.",
            """
            orders = [("Pune", "A1"), ("Delhi", "B2"), ("Pune", "C3")]
            by_city = {}
            for city, oid in orders:
                by_city.____(city, []).append(oid)
            print(by_city)
            """,
            ["setdefault", "get", "update", "fromkeys"], 0,
            "`setdefault` returns the existing list, or stores the new `[]` and returns it. `get` hands back a temporary list that's never saved, so the dict stays empty.",
            expect="{'Pune': ['A1', 'C3'], 'Delhi': ['B2']}",
        ),
    ],
    "ds-sets": [
        scenario(
            "You try to remove duplicate orders with `set(orders)`, where each order is a dict. It fails with `TypeError: unhashable type: 'dict'`. What's a good fix?",
            ["Use `frozenset(orders)` instead",
             "Dedupe on a hashable key, like a set of seen order ids, and keep the first dict for each",
             "Convert each dict to a list first",
             "Sort the dicts, then call `set`"], 1,
            "Set members must be hashable, and dicts are mutable, so they aren't. Track something hashable that identifies an order, like its id. Lists aren't hashable either, and frozenset has the same rule for its members.",
        ),
        scenario(
            "You have roll numbers for Monday and Tuesday attendance. The teacher wants students who came on exactly one of the two days. Which set operation is it?",
            ["`mon & tue`", "`mon | tue`", "`mon ^ tue`", "`mon - tue`"], 2,
            "`^` (symmetric difference) keeps items in one set or the other, but not both. `&` is both days, `|` is any day, and `-` is Monday only.",
        ),
        predict(
            """
            a = {1, 2}
            b = {1, 2, 3}
            print(a < b, b <= b, b < b, a.isdisjoint({3}), {1, 2} == {2, 1})
            """,
            ["True True False True True", "True True True True True", "True False False False True", "False True False True False"], 0,
            "`<` means a strict subset, so a set is never `<` itself, but it is `<=` itself. `isdisjoint` is True when they share nothing. Sets have no order, so `{1, 2} == {2, 1}`.",
        ),
        fill(
            "A pizza app prices topping combos no matter which order they were picked in. Fill the blank so this prints `120`.",
            """
            prices = {frozenset({"cheese", "olive"}): 120}
            order = ["olive", "cheese"]
            print(prices[____(order)])
            """,
            ["frozenset", "set", "tuple", "list"], 0,
            "A frozenset ignores order and is hashable, so it matches the stored key. A plain set or list can't be a dict key, and a tuple keeps order, so `(\"olive\", \"cheese\")` isn't found.",
            expect="120",
        ),
    ],
    "ds-comprehensions": [
        scenario(
            "A reviewer flags `[print(row) for row in rows]` in your report script, even though it prints correctly. What's the issue?",
            ["Comprehensions can't call functions",
             "It builds a throwaway list of `None`s just for side effects. A plain `for` loop says what you mean",
             "`print` inside a comprehension runs twice",
             "It should be a set comprehension"], 1,
            "Comprehensions are for building a collection. Here the list of `None`s is wasted and readers expect it to be used. Use a `for` loop for actions.",
        ),
        scenario(
            "You want failing marks (below 40) replaced with 0 and wrote `[m for m in marks if m >= 40 else 0]`. It's a SyntaxError. What's right?",
            ["`[m if m >= 40 else 0 for m in marks]`",
             "`[m for m in marks if m >= 40 or 0]`",
             "`[m for m in marks if (m >= 40 else 0)]`",
             "`[if m >= 40: m else: 0 for m in marks]`"], 0,
            "A trailing `if` filters items out and can't have an `else`. To change each value, put a conditional expression at the front, before `for`.",
        ),
        predict(
            """
            m = [[1, 2, 3], [4, 5, 6]]
            t = [[row[i] for row in m] for i in range(3)]
            print(t, sum(len(r) for r in t))
            """,
            ["[[1, 4], [2, 5], [3, 6]] 6", "[[1, 2, 3], [4, 5, 6]] 6", "[[1, 4, 2], [5, 3, 6]] 6", "[[1, 2], [3, 4], [5, 6]] 6"], 0,
            "The outer comprehension picks a column number `i`, and the inner one collects that column from every row. That's a transpose: 2 rows of 3 become 3 rows of 2.",
        ),
        fill(
            "Flatten a day's orders into one list of items. Fill the blank so this prints `['dosa', 'chai', 'idli', 'vada', 'chai']`.",
            """
            orders = [["dosa", "chai"], ["idli"], ["vada", "chai"]]
            items = [item ____]
            print(items)
            """,
            ["for order in orders for item in order",
             "for item in order for order in orders",
             "for order in orders"], 0,
            "The `for` clauses go in the same order as nested loops: outer list first, then each inner list. Flipping them uses `order` before it exists, so Python raises NameError.",
            expect="['dosa', 'chai', 'idli', 'vada', 'chai']",
        ),
    ],
    "ds-looping": [
        scenario(
            "Payroll pairs employee ids with salaries using `zip(ids, salaries)`. Last month one list had an extra row and someone went unpaid with no error. You want a loud failure next time. What do you change?",
            ["`zip(ids, salaries, strict=True)`",
             "`zip_longest(ids, salaries)`",
             "`enumerate(zip(ids, salaries))`",
             "`zip(sorted(ids), sorted(salaries))`"], 0,
            "With `strict=True` (3.10+), zip raises ValueError if the lengths differ. `zip_longest` silently fills gaps with `None`, which hides the problem in a different way.",
        ),
        scenario(
            "To show the latest notifications first, you write `for n in reversed(fetch_notifications()):`. It fails with `TypeError: 'generator' object is not reversible`. What's going on?",
            ["`reversed` only works on strings",
             "`reversed` needs a sequence (or `__reversed__`). A generator can only go forward, so make a list first or ask for newest-first",
             "Notifications must be sorted before reversing",
             "You need `reversed(list)` with the word list"], 1,
            "A generator makes values one at a time and doesn't know its end in advance, so it can't go backwards. `list(...)` then `reversed` works, or sort newest-first where the data comes from.",
        ),
        predict(
            """
            pairs = [("a", 1), ("b", 2), ("c", 3)]
            names, nums = zip(*pairs)
            print(names, sum(nums))
            """,
            ["('a', 'b', 'c') 6", "['a', 'b', 'c'] 6", "('a', 1) 3", "Error: ValueError"], 0,
            "`zip(*pairs)` passes each pair as a separate argument, so zip groups all first items together and all second items together. That 'unzips' the list. zip gives tuples, not lists.",
        ),
        fill(
            "Show two cricket batting line-ups side by side, with `-` when one team runs out. Fill the blank so the last line is `Virat -`.",
            """
            from itertools import zip_longest
            team_a = ["Rohit", "Gill", "Virat"]
            team_b = ["Smith", "Head"]
            for a, b in ____(team_a, team_b, fillvalue="-"):
                print(a, b)
            """,
            ["zip_longest", "zip", "enumerate", "map"], 0,
            "`zip_longest` keeps going until the longest input ends and fills gaps with `fillvalue`. Plain `zip` has no `fillvalue` option and would stop at the shorter list anyway.",
            expect="Rohit Smith\nGill Head\nVirat -",
        ),
    ],
    "ds-mutability": [
        scenario(
            "`def normalise(scores): scores = [s / 100 for s in scores]`. The caller passes its list and expects it changed, but it's untouched. Why, and what's a clean fix?",
            ["Lists are copied when passed to functions",
             "The function rebinds its own local name to a new list. Return the new list (or assign `scores[:] = ...` if you really must change it in place)",
             "Comprehensions can't use function parameters",
             "You must declare `global scores` first"], 1,
            "Arguments are passed by object reference: the function gets the same list, but `scores = ...` just points the local name elsewhere. Returning a new list is usually clearest.",
        ),
        scenario(
            "`class Team: def __init__(self, players): self.players = players`. A caller builds a team from its list, then calls `players.clear()` to reuse the list. The team is now empty. What's the fix?",
            ["Store a copy: `self.players = list(players)`",
             "Make `players` a class attribute",
             "Ask callers never to clear lists",
             "Use `self.players = players[0]`"], 0,
            "Without a copy, the team and the caller share one list. A defensive copy at the boundary means outside changes can't reach inside the object.",
        ),
        predict(
            """
            s = "ab"
            t = s
            s += "c"
            nums = (1, 2)
            m = nums
            nums += (3,)
            print(t, m, s is t, nums is m)
            """,
            ["ab (1, 2) False False", "abc (1, 2, 3) True True", "ab (1, 2, 3) False True", "abc (1, 2) True False"], 0,
            "Strings and tuples can't change, so `+=` builds a new object and moves only the left name. The other names still point to the old values. Lists are the case where `+=` changes in place.",
        ),
        fill(
            "Rank scores without changing the original list. Fill the blank so this prints `[3, 1, 2] [1, 2, 3]`.",
            """
            original = [3, 1, 2]
            ranked = ____
            ranked.sort()
            print(original, ranked)
            """,
            ["original[:]", "original", "[original]"], 0,
            "A full slice makes a new (shallow) copy, so sorting it leaves `original` alone. Plain `original` is the same list under a second name, so both would show sorted.",
            expect="[3, 1, 2] [1, 2, 3]",
        ),
    ],
    "ds-identity": [
        scenario(
            "A config loader checks `if type(cfg) is dict:` and rejects a teammate's `defaultdict`, even though it works as a dict. What should the check be?",
            ["`if type(cfg) == dict:`",
             "`if isinstance(cfg, dict):`, which accepts subclasses too",
             "`if cfg is dict:`",
             "`if str(type(cfg)) == \"dict\":`"], 1,
            "`type(x) is T` matches only that exact class. `isinstance` also accepts subclasses like `defaultdict` and `OrderedDict`. `cfg is dict` compares the object with the class itself.",
        ),
        scenario(
            "Interview question: 'In CPython, `a = 256; b = 256; a is b` is True, but with two separately computed 1000s, `a is b` can be False. Why?'",
            ["Numbers above 256 are stored as floats",
             "CPython keeps one shared object for small ints (-5 to 256). Bigger ints may be separate objects, so use `==` for values",
             "`is` rounds numbers before comparing",
             "It's a bug fixed in Python 3.13"], 1,
            "The small int cache is a CPython detail. `is` checks whether two names point to the same object, and that isn't guaranteed for equal values. Compare numbers with `==`.",
        ),
        predict(
            """
            class Row:
                def __eq__(self, other):
                    return False
            r = Row()
            print(r == r, r in [r], [r] == [r])
            """,
            ["False True True", "False False False", "True True True", "False True False"], 0,
            "`==` calls `__eq__`, which says False. But `in` and list equality check identity first: if it's the very same object, they count it as equal without asking `__eq__`.",
        ),
        fill(
            "A settings file mixes `1`, `True` and `\"yes\"`. Fill the blank so the code finds which value is exactly the bool `True`, printing `[False, True, False]`.",
            """
            flags = [1, True, "yes"]
            print([f ____ True for f in flags])
            """,
            ["is", "==", "and", "is not"], 0,
            "`True` is a single object, so `is` matches only it. `==` also matches `1`, because `True == 1`. That's why `== True` is a trap.",
            expect="[False, True, False]",
        ),
    ],
    "ds-complexity": [
        scenario(
            "A quiz app keeps 10 lakh scores in a sorted list and must answer 'how many players scored below X?' thousands of times a second. What's the best approach?",
            ["Loop through the list and count each time",
             "`bisect.bisect_left(scores, x)` gives the count in O(log n)",
             "Convert to a set and use `in`",
             "Sort the list again before each query"], 1,
            "On a sorted list, binary search finds the position in about 20 steps for a million items, and that position is the count of smaller scores. A set can't answer 'how many below'.",
        ),
        scenario(
            "A nightly job appends 100 new rows to a sorted list of 1 million and calls `.sort()` again. A teammate says that's a full O(n log n) sort each night. Is that right?",
            ["Yes, every sort is always O(n log n)",
             "Not quite: Timsort spots already-sorted runs, so mostly sorted data sorts close to O(n)",
             "No, `.sort()` is O(1) on sorted data",
             "Yes, and it's O(n²) for lists over a million"], 1,
            "Timsort merges existing sorted runs, so a list that's sorted except for a few new items sorts in near-linear time. O(n log n) is the worst case, not every case.",
        ),
        fill(
            "A food app shows the two best ratings. Fill the blank so this prints `[4.9, 4.8]`.",
            """
            import heapq
            ratings = [4.1, 3.9, 4.8, 4.5, 2.0, 4.9]
            print(heapq.____(2, ratings))
            """,
            ["nlargest", "nsmallest", "heappush", "heapify"], 0,
            "`heapq.nlargest(k, items)` finds the top k in O(n log k), without sorting everything. `nsmallest` gives the lowest, and the other two don't take a count.",
            expect="[4.9, 4.8]",
        ),
        concept(
            "Which operation is O(1) on a `collections.deque` with n items?",
            ["`d.appendleft(x)`", "`d[len(d) // 2]`", "`d.remove(x)`", "`d.insert(len(d) // 2, x)`"], 0,
            "A deque is fast at both ends: `append`, `appendleft`, `pop` and `popleft`. Reaching the middle means walking from an end, so indexing, inserting or removing there is O(n).",
        ),
    ],
    "ds-unicode-bytes": [
        scenario(
            "A tiny chat server does `conn.send(\"OK\\n\")` and gets `TypeError: a bytes-like object is required, not 'str'`. What's the fix?",
            ["`conn.send(str(\"OK\\n\"))`",
             "`conn.send(\"OK\\n\".encode(\"utf-8\"))`",
             "`conn.send(b\"OK\\n\".decode())`",
             "`conn.send(list(\"OK\\n\"))`"], 1,
            "Sockets carry bytes, not text. Encode text into bytes at the edge before sending, and decode when receiving. `decode` goes the other way, back to a str.",
        ),
        scenario(
            "`open(\"names.txt\").read()` works on your Mac but crashes on a college lab's Windows PC with `UnicodeDecodeError` on a Hindi name. What's the fix?",
            ["Remove the Hindi names from the file",
             "Pass `encoding=\"utf-8\"` to `open` so it doesn't depend on the computer's default",
             "Open the file in binary mode and print the bytes",
             "Use `errors=\"ignore\"` so it never crashes"], 1,
            "Without `encoding`, text mode uses the system's locale setting, which on many Windows PCs isn't UTF-8. Always pass it. `errors=\"ignore\"` would silently delete letters from names.",
        ),
        predict(
            """
            b = bytearray(b"cat")
            b[0] = ord("b")
            print(b, b[1], bytes(b).hex())
            """,
            ["bytearray(b'bat') 97 626174", "bytearray(b'bat') a 626174", "Error: TypeError", "b'bat' 97 bat"], 0,
            "A bytearray is the mutable version of bytes, and each item is an int from 0 to 255, so `b[1]` is 97, not `'a'`. `.hex()` writes each byte as two hex digits.",
        ),
        fill(
            "A device sends its payload as a hex string. Fill the blank so this prints `Hello`.",
            """
            payload = "48656c6c6f"
            print(bytes.____(payload).decode())
            """,
            ["fromhex", "hex", "decode"], 0,
            "`bytes.fromhex` turns hex text into bytes, and `.decode()` turns those bytes into a str. `hex` goes the other way, and it needs bytes, not a str.",
            expect="Hello",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

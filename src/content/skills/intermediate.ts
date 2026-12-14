import type { SkillPack } from "../schema";

const PATH = "python-intermediate" as const;

const mutId = "pyi-mutability";
const genId = "pyi-iterators-generators";
const decoId = "pyi-decorators";
const oopId = "pyi-oop-deeper";

export const packs: SkillPack[] = [
  // ---------------------------------------------------------------------------
  // 1. Mutability, identity and copies
  // ---------------------------------------------------------------------------
  {
    skill: {
      id: mutId,
      path: PATH,
      order: 1,
      title: "Mutability: who else is holding your data?",
      outcome: "Spot when a change in one place leaks into another, and copy the right way when it matters.",
      prerequisites: ["py-lists", "py-dicts", "py-functions"],
      why: "Shared, changeable data causes the bugs that eat a whole afternoon: a config edited by one function, a cart shared by every user. Interviewers ask is vs ==, shallow vs deep copy and mutable default arguments in almost every Python round.",
      analogy:
        "A mutable object is a whiteboard: anyone with the room key can rewrite it. An immutable one is a printed page: to change it, you print a new page.",
      idea: `**Mutable** types can change in place: list, dict, set. **Immutable** types can't: int, float, str, tuple, bool, None. \`name.upper()\` gives you a new string; \`cart.append("pen")\` changes the list itself.

\`==\` asks "same value?" \`is\` asks "same object in memory?" Two separate lists \`[1, 2]\` are \`==\` but not \`is\`. Use \`is\` for \`None\` checks (\`if user is None:\`) and not for numbers or strings: it can look right for small values and then break.

A **shallow copy** (\`a.copy()\`, \`list(a)\`, \`dict(d)\`) makes a new outer container but shares whatever is inside it. A **deep copy** (\`copy.deepcopy(a)\`, after \`import copy\`) copies everything, all the way down. Nested data needs a deep copy.

When you pass a list or dict into a function, the function gets the **same object**, not a copy. If it appends, the caller sees it. If it does \`cart = []\`, that only moves the function's own name.

The classic trap is a **mutable default argument**: \`def add_tag(tag, tags=[])\`. The default list is made **once**, when Python reads the \`def\`, and reused on every call. So tags pile up across calls. The fix:
- write \`tags=None\` in the signature
- inside, \`if tags is None: tags = []\` gives each call a fresh list`,
      trace: {
        title: "The default list that never resets",
        code: 'def add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags\nprint(add_tag("new"))\nprint(add_tag("sale"))',
        steps: [
          { line: 1, vars: { "default tags": "[]" }, note: "Python reads the def once and makes ONE default list right now." },
          { line: 2, vars: { tag: "'new'", tags: "['new']" }, note: "First call: no list passed, so tags is that default list. append changes it in place." },
          { line: 4, vars: { "default tags": "['new']" }, out: "['new']", note: "The default list now holds 'new', and it keeps it after the call ends." },
          { line: 2, vars: { tag: "'sale'", tags: "['new', 'sale']" }, out: "['new']", note: "Second call reuses the same default list, which already has 'new' in it." },
          { line: 5, vars: { "default tags": "['new', 'sale']" }, out: "['new']\n['new', 'sale']", note: "The old tag leaked into the new call. Default to None and make the list inside." },
        ],
      },
      interview: [
        "`==` compares values; `is` compares identity (same object). Use `is` for `None`, not for numbers or strings.",
        "CPython caches small ints from -5 to 256, so `a is b` can be True for 5 and False for 1000. Never rely on it.",
        "A shallow copy copies only the outer container; `copy.deepcopy` copies nested objects too.",
        "Python passes object references ('pass by assignment'): mutating a passed list is visible to the caller, rebinding the parameter name is not.",
        "Default argument values are evaluated once, at function definition, so a mutable default is shared by every call.",
        "The GIL means only one thread runs Python bytecode at a time, so threads don't speed up CPU-heavy work; shared mutable data across threads still needs a lock.",
      ],
      minutes: 25,
    },
    items: [
      {
        id: "mut-hook",
        skillId: mutId,
        role: "hook",
        kind: "mcq",
        level: 1,
        placement: true,
        mistakeTag: "mutable-default",
        prompt: "Guess before we explain anything. What does this print?",
        code: 'def add_tag(tag, tags=[]):\n    tags.append(tag)\n    return tags\n\nadd_tag("new")\nprint(add_tag("sale"))',
        options: ["['sale']", "['new', 'sale']", "['new']", "Error: tags is already used"],
        answer: 1,
        explanation: "The default list is made once, when the def runs, and every call that doesn't pass tags shares it. So 'new' from the first call is still there.",
        optionFeedback: [
          "That's what most people expect: a fresh empty list each call. Python doesn't work that way for defaults.",
          "Right. One default list, shared by every call.",
          "The second call appends 'sale', so the list has at least that.",
          "No error. Reusing a default is legal, which is what makes this bug sneaky.",
        ],
      },
      {
        id: "mut-predict-is",
        skillId: mutId,
        role: "predict",
        kind: "mcq",
        level: 1,
        placement: true,
        mistakeTag: "is-vs-equals",
        prompt: "What does this print?",
        code: "a = [1, 2, 3]\nb = [1, 2, 3]\nc = a\nprint(a == b, a is b, a is c)",
        options: ["True True True", "False False True", "True False True", "True False False"],
        answer: 2,
        explanation: "a and b hold equal values, so == is True. They are two separate lists, so `a is b` is False. c is another name for a's list, so `a is c` is True.",
      },
      {
        id: "mut-predict-func",
        skillId: mutId,
        role: "predict",
        kind: "mcq",
        level: 2,
        mistakeTag: "alias-vs-copy",
        prompt: "What does this print?",
        code: 'def update(cart):\n    cart.append("pen")\n    cart = ["book"]\n    cart.append("bag")\n\nitems = ["mug"]\nupdate(items)\nprint(items)',
        options: ["['mug']", "['book', 'bag']", "['mug', 'pen', 'bag']", "['mug', 'pen']"],
        answer: 3,
        explanation: "The first append changes the caller's list. Then `cart = [\"book\"]` points the local name at a brand new list, so 'bag' goes there and the caller never sees it.",
      },
      {
        id: "mut-predict-deepcopy",
        skillId: mutId,
        role: "predict",
        kind: "mcq",
        level: 2,
        mistakeTag: "shallow-vs-deep",
        prompt: "What does this print?",
        code: 'import copy\n\nconfig = {"env": "prod", "ports": [80, 443]}\na = config.copy()\nb = copy.deepcopy(config)\na["ports"].append(8080)\nb["ports"].append(9000)\nprint(config["ports"])',
        options: ["[80, 443]", "[80, 443, 8080]", "[80, 443, 8080, 9000]", "[80, 443, 9000]"],
        answer: 1,
        explanation: "config.copy() is shallow: a new outer dict, but the ports list is shared, so 8080 lands in config too. deepcopy made a separate ports list, so 9000 stays in b.",
      },
      {
        id: "mut-order-default",
        skillId: mutId,
        role: "order",
        kind: "order",
        level: 1,
        mistakeTag: "mutable-default",
        prompt: "Put the lines in order so `add_tag` gives every call its own fresh list when no list is passed.",
        lines: [
          "def add_tag(tag, tags=None):",
          "    if tags is None:",
          "        tags = []",
          "    tags.append(tag)",
          "    return tags",
        ],
        explanation: "Default to None, then make a new list inside the function. That line runs on every call, so no two calls share a list.",
      },
      {
        id: "mut-fix-discount",
        skillId: mutId,
        role: "fix",
        kind: "code",
        level: 2,
        mistakeTag: "shallow-vs-deep",
        prompt: "`apply_discount(order, pct)` should return a NEW order with every item's price cut by pct percent, and leave the caller's order untouched. Right now it also changes the original prices. Fix it.",
        starter:
          'def apply_discount(order, pct):\n    new_order = order.copy()\n    for item in new_order["items"]:\n        item["price"] = item["price"] * (100 - pct) // 100\n    return new_order\n',
        entry: "apply_discount",
        tests: [
          {
            name: "New order has discounted prices",
            code: 'order = {"id": 7, "items": [{"name": "mug", "price": 200}, {"name": "pen", "price": 50}]}\nnew = apply_discount(order, 10)\nassert [i["price"] for i in new["items"]] == [180, 45]',
            hidden: false,
          },
          {
            name: "Caller's order keeps its old prices",
            code: 'order = {"id": 7, "items": [{"name": "mug", "price": 200}, {"name": "pen", "price": 50}]}\napply_discount(order, 10)\nassert order["items"][0]["price"] == 200\nassert order["items"][1]["price"] == 50',
            hidden: false,
          },
          {
            name: "Returns a different dict with the same id",
            code: 'order = {"id": 7, "items": [{"name": "mug", "price": 200}]}\nnew = apply_discount(order, 50)\nassert new is not order\nassert new["id"] == 7',
            hidden: true,
          },
          {
            name: "Order with no items",
            code: 'assert apply_discount({"id": 1, "items": []}, 50) == {"id": 1, "items": []}',
            hidden: true,
          },
        ],
        solution:
          'import copy\n\ndef apply_discount(order, pct):\n    new_order = copy.deepcopy(order)\n    for item in new_order["items"]:\n        item["price"] = item["price"] * (100 - pct) // 100\n    return new_order\n',
        hints: [
          "After the function runs, print the caller's order. Which part of it changed, and why would a 'copy' let that happen?",
          "order.copy() is a shallow copy: the outer dict is new, but the items list and each item dict inside it are still shared with the caller.",
          "Make a deep copy of the whole order first. Change prices only inside that copy. Return the copy.",
          "import copy\n\ndef apply_discount(order, pct):\n    new_order = copy.deepcopy(order)\n    ...",
        ],
        explanation: "A shallow copy only protects the top level. The item dicts were shared, so changing a price changed the caller's data too. copy.deepcopy copies the nested dicts as well.",
      },
      {
        id: "mut-ai-review",
        skillId: mutId,
        role: "ai_review",
        kind: "mcq",
        level: 2,
        mistakeTag: "mutable-default",
        prompt: "An AI assistant wrote this to collect the problems in ONE signup form. It's called once per signup. After a few hundred signups, perfectly valid forms get rejected. Why?",
        code: 'def validate(form, errors=[]):\n    if not form.get("email"):\n        errors.append("email missing")\n    if len(form.get("password", "")) < 8:\n        errors.append("password too short")\n    return errors',
        options: [
          "form.get returns None for a missing key, which crashes len().",
          "len() doesn't work on strings, so the password check is wrong.",
          "The default errors list is shared across calls, so errors from earlier signups stay in it.",
          "errors should be a tuple so it can't be changed by mistake.",
        ],
        answer: 2,
        explanation: "errors=[] is created once and reused. Every bad form adds to the same list, so later good forms come back with old errors. Use errors=None and make a new list inside.",
        optionFeedback: [
          "The password line passes a default of \"\", so len() gets a string, not None.",
          "len() works fine on strings; it counts characters.",
          "Right. The mutable default remembers every old error.",
          "A tuple couldn't be appended to at all, so the function would crash instead of fixing the leak.",
        ],
      },
      {
        id: "mut-write-merge",
        skillId: mutId,
        role: "write",
        kind: "code",
        level: 3,
        mistakeTag: "shallow-vs-deep",
        prompt: "Write `merge_settings(defaults, overrides)` that returns a NEW dict: everything in defaults, with keys from overrides replacing them. Neither input may change, and the result must not share any list with either input. `merge_settings({'theme': 'light', 'plugins': ['git']}, {'theme': 'dark'})` is `{'theme': 'dark', 'plugins': ['git']}`.",
        starter: "def merge_settings(defaults, overrides):\n    # your code here\n    pass\n",
        entry: "merge_settings",
        tests: [
          {
            name: "Example from the prompt",
            code: 'd = {"theme": "light", "plugins": ["git"]}\nassert merge_settings(d, {"theme": "dark"}) == {"theme": "dark", "plugins": ["git"]}',
            hidden: false,
          },
          {
            name: "Inputs are not changed",
            code: 'd = {"theme": "light", "plugins": ["git"]}\no = {"theme": "dark"}\nmerge_settings(d, o)\nassert d == {"theme": "light", "plugins": ["git"]}\nassert o == {"theme": "dark"}',
            hidden: false,
          },
          {
            name: "Result doesn't share lists with defaults",
            code: 'd = {"plugins": ["git"]}\nr = merge_settings(d, {})\nr["plugins"].append("lint")\nassert d["plugins"] == ["git"]',
            hidden: true,
          },
          {
            name: "Result doesn't share lists with overrides",
            code: 'o = {"plugins": ["a"]}\nr = merge_settings({"plugins": ["git"]}, o)\no["plugins"].append("b")\nassert r["plugins"] == ["a"]',
            hidden: true,
          },
          {
            name: "Empty overrides gives an equal but separate dict",
            code: 'd = {"theme": "light"}\nr = merge_settings(d, {})\nassert r == d and r is not d',
            hidden: true,
          },
        ],
        solution:
          "import copy\n\ndef merge_settings(defaults, overrides):\n    result = copy.deepcopy(defaults)\n    for key, value in overrides.items():\n        result[key] = copy.deepcopy(value)\n    return result\n",
        hints: [
          "If you start with `result = defaults`, how many dicts do you have?",
          "Assignment never copies. copy.deepcopy(x) gives you a fully separate copy, nested lists included.",
          "Deep copy defaults into result. Loop over overrides; for each key, store a deep copy of its value in result. Return result.",
          "import copy\n\ndef merge_settings(defaults, overrides):\n    result = copy.deepcopy(defaults)\n    for key, value in overrides.items():\n        ...",
        ],
        explanation: "Deep copying both sides means nothing in the result points back at the inputs. Later changes to either side can't leak across.",
      },
      {
        id: "mut-explain-default",
        skillId: mutId,
        role: "explain",
        kind: "explain",
        level: 2,
        prompt: "In one or two sentences: why is `def log(msg, history=[])` a bug, and how do you fix it?",
        rubric: [
          ["once", "one time", "when the function is defined", "at definition", "shared", "same list", "reused", "every call", "persists", "remembers"],
          ["none", "new list inside", "fresh list", "create the list inside", "make the list inside"],
        ],
        need: 2,
        sample: "The default list is created once when the function is defined, so every call shares and keeps adding to the same list. Use history=None and create a new list inside the function when it is None.",
        explanation: "Defaults are evaluated once. Anything mutable there is shared by every call, so you default to None and build the list per call.",
      },
      {
        id: "mut-check-visits",
        skillId: mutId,
        role: "check",
        kind: "code",
        level: 2,
        mistakeTag: "mutable-default",
        prompt: "Write `count_visits(pages, counts=None)` that counts how many times each page appears and returns a dict. If a counts dict is passed, add to it and return that same dict. If not, start fresh, and separate calls must not share counts. `count_visits(['/home', '/cart', '/home'])` is `{'/home': 2, '/cart': 1}`.",
        starter: "def count_visits(pages, counts=None):\n    pass\n",
        entry: "count_visits",
        tests: [
          {
            name: "Example",
            code: 'assert count_visits(["/home", "/cart", "/home"]) == {"/home": 2, "/cart": 1}',
            hidden: false,
          },
          {
            name: "Separate calls don't share counts",
            code: 'count_visits(["/a"])\nassert count_visits(["/b"]) == {"/b": 1}',
            hidden: true,
          },
          {
            name: "Adds to a passed dict and returns that same dict",
            code: 'd = {"/a": 1}\nr = count_visits(["/a", "/b"], d)\nassert r is d\nassert d == {"/a": 2, "/b": 1}',
            hidden: true,
          },
          { name: "No pages", code: "assert count_visits([]) == {}", hidden: true },
        ],
        solution:
          "def count_visits(pages, counts=None):\n    if counts is None:\n        counts = {}\n    for page in pages:\n        counts[page] = counts.get(page, 0) + 1\n    return counts\n",
        explanation: "None as the default plus a fresh dict inside the function gives each call its own counts, while still letting a caller pass a dict to keep adding to.",
      },
      {
        id: "mut-check-none",
        skillId: mutId,
        role: "check",
        kind: "mcq",
        level: 2,
        mistakeTag: "truthiness",
        prompt: "`find_user(id)` returns a user dict, or None if no user has that id. A brand-new user can be an empty dict `{}`. Which check correctly means 'no such user'?",
        options: ["if not user:", "if user == {}:", "if user is None:", "if user is False:"],
        answer: 2,
        explanation: "`not user` is also True for an empty dict, so a real new user would look missing. `is None` checks for exactly the 'not found' value.",
      },
      {
        id: "mut-check-grid",
        skillId: mutId,
        role: "check",
        kind: "code",
        level: 2,
        mistakeTag: "shallow-vs-deep",
        prompt: "Write `copy_grid(grid)` that returns a copy of a list of lists (like a game board), so changing a cell in the copy never changes the original. Don't import anything. `copy_grid([[1, 2], [3, 4]])` is `[[1, 2], [3, 4]]`.",
        starter: "def copy_grid(grid):\n    pass\n",
        entry: "copy_grid",
        tests: [
          { name: "Same values", code: "assert copy_grid([[1, 2], [3, 4]]) == [[1, 2], [3, 4]]", hidden: false },
          {
            name: "Changing the copy leaves the original alone",
            code: "g = [[1, 2], [3, 4]]\nc = copy_grid(g)\nc[0][0] = 9\nassert g[0][0] == 1",
            hidden: true,
          },
          { name: "Outer list is new too", code: "g = [[1]]\nassert copy_grid(g) is not g", hidden: true },
          { name: "Empty board", code: "assert copy_grid([]) == []", hidden: true },
        ],
        solution: "def copy_grid(grid):\n    result = []\n    for row in grid:\n        result.append(row.copy())\n    return result\n",
        explanation: "grid.copy() alone would share the rows. Copying each row gives you a new outer list and new inner lists.",
      },
    ],
  },

  // ---------------------------------------------------------------------------
  // 2. Iterators and generators
  // ---------------------------------------------------------------------------
  {
    skill: {
      id: genId,
      path: PATH,
      order: 2,
      title: "Generators: data on demand, one item at a time",
      outcome: "Stream through big data with generators so memory stays flat, and know why a generator runs dry after one pass.",
      prerequisites: ["py-comprehensions", "py-functions"],
      why: "Reading a 5 GB log, paging through API results or streaming database rows all use generators so the program doesn't run out of memory. Interviewers ask generators vs lists for memory, what yield does, and why a generator can't be reused.",
      analogy:
        "A list is a full plate served all at once. A generator is a waiter who brings one dish each time you ask, and once the menu is done, there's nothing left to bring.",
      idea: `An **iterable** is anything you can loop over: a list, string, dict or file. An **iterator** is the thing that actually hands out items, one per request. \`iter(x)\` gets an iterator from an iterable, and \`next(it)\` asks it for the next item. When nothing is left, \`next\` raises **StopIteration**. A \`for\` loop does all of this for you and stops quietly at StopIteration.

A **generator function** is a function with \`yield\` in it. Calling it does not run the body; it gives you a generator. Each \`next()\` runs the body up to the next \`yield\`, hands out that value, and **pauses** there, keeping its local variables for later.

A **generator expression** is a comprehension with round brackets: \`(x * x for x in nums)\`.

Why bother? **Laziness.** A list of a million squares holds a million numbers in memory. A generator holds one at a time, so memory stays tiny however big the input is.

The catch: a generator can be **consumed only once**. After one full pass it's empty, and looping again gives nothing, with no error.

The \`itertools\` module has helpers:
- \`islice(gen, 5)\` takes the first 5 items, even from an endless generator.
- \`chain(a, b)\` walks through \`a\` and then \`b\` as one stream.`,
      trace: {
        title: "A generator pauses at every yield",
        code: "def countdown(n):\n    while n > 0:\n        yield n\n        n -= 1\ngen = countdown(2)\nprint(next(gen))\nprint(next(gen))",
        steps: [
          { line: 5, vars: { gen: "<generator object countdown at 0x...>" }, note: "Calling countdown runs none of its body. You get a paused generator." },
          { line: 3, vars: { n: "2" }, note: "The first next() runs the body until the first yield. It hands out 2 and pauses right here." },
          { line: 6, vars: { gen: "paused at yield, n = 2" }, out: "2", note: "print shows the 2 that next() returned." },
          { line: 4, vars: { n: "1" }, out: "2", note: "The second next() resumes just after the yield, so n -= 1 runs. Local n was remembered." },
          { line: 3, vars: { n: "1" }, out: "2", note: "Back at the loop: 1 > 0, so it yields 1 and pauses again." },
          { line: 7, vars: { gen: "paused at yield, n = 1" }, out: "2\n1", note: "A third next() would make n 0, end the loop and raise StopIteration." },
        ],
      },
      interview: [
        "An iterable can give you an iterator with `iter(x)`; an iterator hands out items with `next()` and raises `StopIteration` when done.",
        "`yield` pauses the function and keeps its local state; `return` ends it for good.",
        "A generator expression `(x for x in data)` uses O(1) extra memory; a list comprehension `[x for x in data]` builds all n items, O(n).",
        "Generators are single-use: once exhausted, looping again yields nothing and raises no error.",
        "`range` is lazy but not a generator: you can loop over it many times, and it supports `len()` and indexing.",
      ],
      minutes: 25,
    },
    items: [
      {
        id: "gen-hook",
        skillId: genId,
        role: "hook",
        kind: "mcq",
        level: 1,
        placement: true,
        mistakeTag: "generator-exhausted",
        prompt: "Guess before we explain anything. What do the two prints show?",
        code: "squares = (n * n for n in [1, 2, 3])\nprint(sum(squares))\nprint(sum(squares))",
        options: ["14 and 14", "14, then an error", "14 and 0", "6 and 6"],
        answer: 2,
        explanation: "Round brackets make a generator. The first sum uses up every item. The second sum gets an empty stream, and the sum of nothing is 0.",
        optionFeedback: [
          "That's what a list would do. Round brackets make a generator, which can only be walked once.",
          "Reading an empty generator isn't an error; it just gives no items.",
          "Right. The first sum used the generator up.",
          "1 + 2 + 3 is 6, but these are the squares: 1 + 4 + 9.",
        ],
      },
      {
        id: "gen-predict-next",
        skillId: genId,
        role: "predict",
        kind: "mcq",
        level: 1,
        placement: true,
        prompt: "What happens when this runs?",
        code: 'it = iter(["a", "b"])\nprint(next(it))\nprint(next(it))\nprint(next(it))',
        options: [
          "It prints a, b, a (it starts over)",
          "It prints a, b, then raises StopIteration",
          "It prints a, b, None",
          "It prints a three times",
        ],
        answer: 1,
        explanation: "Each next() moves forward one step. After the last item, next() raises StopIteration. A for loop catches that for you; a bare next() call doesn't.",
      },
      {
        id: "gen-predict-pause",
        skillId: genId,
        role: "predict",
        kind: "mcq",
        level: 2,
        prompt: "Which lines are printed, in order?",
        code: 'def steps():\n    print("start")\n    yield 1\n    print("middle")\n    yield 2\n\ng = steps()\nprint("made")\nprint(next(g))',
        options: ["made, start, 1", "start, made, 1", "made, 1", "start, middle, made, 1"],
        answer: 0,
        explanation: "Calling steps() runs nothing, so 'made' comes first. next(g) runs the body up to the first yield: it prints 'start' and hands out 1. 'middle' never runs because nobody asked for a second item.",
      },
      {
        id: "gen-predict-islice",
        skillId: genId,
        role: "predict",
        kind: "mcq",
        level: 2,
        prompt: "What does this print?",
        code: "from itertools import islice\n\ndef evens():\n    n = 0\n    while True:\n        yield n\n        n += 2\n\nprint(list(islice(evens(), 4)))",
        options: ["It runs forever", "[2, 4, 6, 8]", "[0, 2, 4, 6, 8]", "[0, 2, 4, 6]"],
        answer: 3,
        explanation: "evens() is endless, but it's lazy: it only makes a value when asked. islice asks for exactly 4 and stops, starting from 0.",
      },
      {
        id: "gen-order-errors",
        skillId: genId,
        role: "order",
        kind: "order",
        level: 1,
        prompt: "Put the lines in order so `error_lines` lazily hands out each log line that starts with ERROR, with spaces trimmed.",
        lines: [
          "def error_lines(lines):",
          "    for line in lines:",
          "        clean = line.strip()",
          '        if clean.startswith("ERROR"):',
          "            yield clean",
        ],
        explanation: "Loop, clean the line, test it, and yield the ones that pass. No result list is needed, so a huge log never sits in memory at once.",
      },
      {
        id: "gen-fix-unique",
        skillId: genId,
        role: "fix",
        kind: "code",
        level: 2,
        mistakeTag: "return-vs-yield",
        prompt: "`unique_ids(ids)` should be a generator that hands out each id the first time it appears, in order. Right now it only ever gives back one id. Fix it.",
        starter:
          "def unique_ids(ids):\n    seen = []\n    for i in ids:\n        if i not in seen:\n            seen.append(i)\n            return i\n",
        entry: "unique_ids",
        tests: [
          { name: "Keeps first appearances in order", code: "assert list(unique_ids([3, 1, 3, 2])) == [3, 1, 2]", hidden: false },
          { name: "Works with next()", code: 'g = unique_ids(["a", "b"])\nassert next(g) == "a"\nassert next(g) == "b"', hidden: false },
          { name: "Empty input", code: "assert list(unique_ids([])) == []", hidden: true },
          {
            name: "Works on an endless stream",
            code: "from itertools import islice\n\ndef endless():\n    n = 0\n    while True:\n        yield n % 3\n        n += 1\n\nassert list(islice(unique_ids(endless()), 3)) == [0, 1, 2]",
            hidden: true,
          },
        ],
        solution:
          "def unique_ids(ids):\n    seen = []\n    for i in ids:\n        if i not in seen:\n            seen.append(i)\n            yield i\n",
        hints: [
          "What does `return` do to the loop the moment it runs?",
          "`return` ends the function for good. `yield` hands out one value and pauses, so the loop can carry on next time.",
          "Keep the same loop and the same seen list. Swap the line that ends the function for one that hands out the id and pauses.",
          "        if i not in seen:\n            seen.append(i)\n            ...  # hand out i without ending the function",
        ],
        explanation: "return stops the whole function after the first id. yield sends the id out and pauses, so the loop continues when the next item is asked for.",
      },
      {
        id: "gen-ai-review",
        skillId: genId,
        role: "ai_review",
        kind: "mcq",
        level: 2,
        mistakeTag: "generator-exhausted",
        prompt: "An AI assistant wrote this to get the average amount of paid orders. `orders` is a non-empty list of order dicts, and some are paid. It crashes with ZeroDivisionError. Why?",
        code: 'paid = (o for o in orders if o["status"] == "paid")\ntotal = sum(o["amount"] for o in paid)\ncount = len(list(paid))\nprint(total / count)',
        options: [
          "sum() can't take a generator, so total is wrong.",
          "paid is a generator. sum() used it up, so list(paid) is empty and count is 0.",
          "The filter is wrong: no order is ever counted as paid.",
          "len() doesn't work on lists made from generators.",
        ],
        answer: 1,
        explanation: "A generator can be walked once. The sum consumed every paid order, so the second pass finds nothing. Use a list (square brackets) if you need two passes, or count while summing.",
        optionFeedback: [
          "sum() happily takes any iterable, generators included.",
          "Right. The generator ran dry after the first pass.",
          "If no order were paid, total would also be 0. The real issue is the second pass.",
          "len() works on any list. The list is just empty.",
        ],
      },
      {
        id: "gen-write-batches",
        skillId: genId,
        role: "write",
        kind: "code",
        level: 3,
        prompt: "Write a generator `batches(items, size)` that hands out lists of up to `size` items, in order, the way an uploader sends rows in chunks. `list(batches([1, 2, 3, 4, 5], 2))` is `[[1, 2], [3, 4], [5]]`. It must also work when `items` is itself a generator, so don't use len() or slicing on it.",
        starter: "def batches(items, size):\n    # your code here\n    pass\n",
        entry: "batches",
        tests: [
          { name: "Example from the prompt", code: "assert list(batches([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]", hidden: false },
          { name: "Is a generator", code: "g = batches([1, 2, 3], 2)\nassert next(g) == [1, 2]", hidden: false },
          { name: "Empty input", code: "assert list(batches([], 3)) == []", hidden: true },
          { name: "Size bigger than input", code: "assert list(batches([1, 2], 10)) == [[1, 2]]", hidden: true },
          { name: "Works on a generator", code: "assert list(batches((n for n in [10, 20, 30]), 2)) == [[10, 20], [30]]", hidden: true },
        ],
        solution:
          "def batches(items, size):\n    batch = []\n    for item in items:\n        batch.append(item)\n        if len(batch) == size:\n            yield batch\n            batch = []\n    if batch:\n        yield batch\n",
        hints: [
          "What do you need to remember between one item and the next?",
          "Keep a current batch list. yield it when it's full, then start a new one. After the loop, anything left over is a last, smaller batch.",
          "batch = []. For each item: append it; if the batch has size items, yield it and set batch = []. After the loop: if batch isn't empty, yield it.",
          "batch = []\nfor item in items:\n    batch.append(item)\n    if len(batch) == size:\n        ...",
        ],
        explanation: "Only one batch lives in memory at a time. The final check catches the leftover items that didn't fill a whole batch.",
      },
      {
        id: "gen-explain-why",
        skillId: genId,
        role: "explain",
        kind: "explain",
        level: 2,
        prompt: "In one or two sentences: why use a generator instead of a list to process a 10 GB log file, and what's one catch?",
        rubric: [
          ["one at a time", "one item at a time", "one line at a time", "lazy", "lazily", "on demand", "memory", "not all at once", "doesn't store", "does not store"],
          ["once", "one time", "used up", "exhausted", "consumed", "single use", "can't reuse", "cannot reuse", "empty", "can't go back", "no len", "can't index"],
        ],
        need: 2,
        sample: "A generator hands out one line at a time, so the whole 10 GB never sits in memory. The catch is that it can only be consumed once; a second loop finds it empty.",
        explanation: "Laziness saves memory, and the price is that you only get one pass and no len() or indexing.",
      },
      {
        id: "gen-check-fib",
        skillId: genId,
        role: "check",
        kind: "code",
        level: 2,
        prompt: "Write an endless generator `fibonacci()` that hands out 0, 1, 1, 2, 3, 5, 8, ... forever (each number is the sum of the two before it). `list(islice(fibonacci(), 6))` is `[0, 1, 1, 2, 3, 5]`.",
        starter: "def fibonacci():\n    pass\n",
        entry: "fibonacci",
        tests: [
          { name: "First six", code: "from itertools import islice\nassert list(islice(fibonacci(), 6)) == [0, 1, 1, 2, 3, 5]", hidden: false },
          { name: "First one only", code: "from itertools import islice\nassert list(islice(fibonacci(), 1)) == [0]", hidden: true },
          { name: "Tenth number", code: "g = fibonacci()\nfor _ in range(9):\n    next(g)\nassert next(g) == 34", hidden: true },
          { name: "Fresh generators start over", code: "a = fibonacci()\nnext(a)\nnext(a)\nb = fibonacci()\nassert next(b) == 0", hidden: true },
        ],
        solution: "def fibonacci():\n    a, b = 0, 1\n    while True:\n        yield a\n        a, b = b, a + b\n",
        explanation: "An endless while loop is fine in a generator: it only runs when someone asks for the next value.",
      },
      {
        id: "gen-check-flatten",
        skillId: genId,
        role: "check",
        kind: "code",
        level: 1,
        prompt: "Write a generator `flatten(groups)` that hands out every item from each inner list, in order. `list(flatten([[1, 2], [3], []]))` is `[1, 2, 3]`.",
        starter: "def flatten(groups):\n    pass\n",
        entry: "flatten",
        tests: [
          { name: "Example", code: "assert list(flatten([[1, 2], [3], []])) == [1, 2, 3]", hidden: false },
          { name: "No groups", code: "assert list(flatten([])) == []", hidden: true },
          { name: "Groups come from a generator", code: "assert list(flatten(([n, n] for n in [1, 2]))) == [1, 1, 2, 2]", hidden: true },
          { name: "Is lazy", code: 'g = flatten([["a"], ["b"]])\nassert next(g) == "a"', hidden: true },
        ],
        solution: "def flatten(groups):\n    for group in groups:\n        for item in group:\n            yield item\n",
        explanation: "Two loops, one yield. Nothing is collected, so it works for any number of groups.",
      },
      {
        id: "gen-check-memory",
        skillId: genId,
        role: "check",
        kind: "mcq",
        level: 2,
        mistakeTag: "wrong-complexity",
        prompt: "You need the sum of squares of the numbers from 0 to N - 1, where N is 100 million. Which one uses the least memory?",
        options: [
          "sum([n * n for n in range(N)])",
          "sum(list(n * n for n in range(N)))",
          "sum(n * n for n in range(N))",
          "squares = [] then a loop that appends each square, then sum(squares)",
        ],
        answer: 2,
        explanation: "Only the generator expression hands squares to sum one at a time. Every other option builds a 100-million-item list first.",
      },
    ],
  },

  // ---------------------------------------------------------------------------
  // 3. Decorators
  // ---------------------------------------------------------------------------
  {
    skill: {
      id: decoId,
      path: PATH,
      order: 3,
      title: "Decorators: add behaviour without touching the function",
      outcome: "Read and write decorators like @timer, @retry and @lru_cache, and explain what the @ line really does.",
      prerequisites: ["py-scope", "pyi-iterators-generators"],
      why: "Web frameworks, test tools and caching all run on decorators: @app.get, @login_required, @lru_cache. Interviewers ask you to write a timing or logging decorator on the spot and explain functools.wraps.",
      analogy:
        "A decorator is gift wrapping. The gift (your function) stays the same, but anyone who opens it goes through the wrapping first, which can add a note, check a name or start a timer.",
      idea: `In Python, **functions are values**. You can store one in a variable, pass it into another function, and return one from a function.

A **decorator** is a function that takes a function and returns a new one, usually a **wrapper** that runs extra code before or after calling the original:

\`\`\`python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print("calling", func.__name__)
        return func(*args, **kwargs)
    return wrapper
\`\`\`

\`*args, **kwargs\` means "accept any arguments and pass them all along". The inner wrapper still remembers \`func\` after \`log_calls\` has finished. That remembered variable is a **closure**.

Writing \`@log_calls\` on the line above \`def save(user):\` is shorthand for \`save = log_calls(save)\`. It runs once, when the function is defined.

Put **\`@functools.wraps(func)\`** on the wrapper. Without it, the decorated function loses its real name and docstring: \`save.__name__\` becomes \`"wrapper"\`.

A **decorator with arguments**, like \`@retry(3)\`, has one more layer: \`retry(3)\` returns the actual decorator.

Real uses:
- \`@functools.lru_cache\` remembers results, so a repeat call with the same arguments is instant.
- retrying a flaky network call, checking a user is an admin, timing slow code.`,
      trace: {
        title: "What @ really does",
        code: 'def shout(func):\n    def wrapper(name):\n        return func(name).upper()\n    return wrapper\n@shout\ndef greet(name): return "hi " + name\nprint(greet("asha"))',
        steps: [
          { line: 1, vars: { shout: "<function shout>" }, note: "Defining shout only stores it. Nothing inside runs yet." },
          { line: 6, vars: { greet: "<function greet> (the original)" }, note: "Python defines greet, then the @shout line runs: greet = shout(greet)." },
          { line: 4, vars: { func: "<function greet>", greet: "<function shout.<locals>.wrapper>" }, note: "shout returns wrapper. The name greet now points at wrapper, which remembers the original as func." },
          { line: 3, vars: { name: "'asha'", "func(name)": "'hi asha'" }, note: "Calling greet really calls wrapper. It calls the original greet and gets 'hi asha'." },
          { line: 7, vars: { "greet('asha')": "'HI ASHA'" }, out: "HI ASHA", note: "wrapper uppercases the result before handing it back." },
        ],
      },
      interview: [
        "`@deco` above `def f` is the same as `f = deco(f)`, and it runs once, at definition time.",
        "Decorators rely on closures: the inner wrapper remembers `func` from the enclosing scope.",
        "`functools.wraps(func)` copies `__name__`, `__doc__` and other metadata onto the wrapper; without it, logs and docs show 'wrapper'.",
        "A decorator that takes arguments is a function that returns a decorator: three levels of `def`.",
        "`functools.lru_cache` memoizes results keyed by the arguments, so the arguments must be hashable.",
        "Stacked decorators apply bottom-up: `@a` over `@b` over `def f` means `f = a(b(f))`.",
      ],
      minutes: 30,
    },
    items: [
      {
        id: "deco-hook",
        skillId: decoId,
        role: "hook",
        kind: "mcq",
        level: 1,
        placement: true,
        prompt: "Guess before we explain anything. What does this print?",
        code: 'def twice(func):\n    def wrapper():\n        func()\n        func()\n    return wrapper\n\n@twice\ndef ping():\n    print("ping")\n\nping()',
        options: ["ping (once)", "Nothing is printed", "An error", "ping (twice)"],
        answer: 3,
        explanation: "@twice replaced ping with wrapper. Calling ping() now runs wrapper, which calls the original ping two times.",
        optionFeedback: [
          "That would be true without the @twice line. The decorator swapped ping for wrapper.",
          "wrapper does call the original function, twice in fact.",
          "This is valid code. wrapper takes no arguments and ping is called with none.",
          "Right. ping now means wrapper, and wrapper calls the original twice.",
        ],
      },
      {
        id: "deco-predict-equivalent",
        skillId: decoId,
        role: "predict",
        kind: "mcq",
        level: 1,
        placement: true,
        prompt: "`@cache_it` is written on the line above `def load(user_id):`. Which line does exactly the same thing?",
        options: ["load = cache_it", "load = cache_it(load)", "cache_it = load(cache_it)", "load = cache_it(load())"],
        answer: 1,
        explanation: "The @ line passes the function itself (no brackets after load) to the decorator and stores whatever comes back under the same name.",
      },
      {
        id: "deco-predict-wraps",
        skillId: decoId,
        role: "predict",
        kind: "mcq",
        level: 2,
        mistakeTag: "missing-wraps",
        prompt: "What does this print?",
        code: "def log_calls(func):\n    def wrapper(*args):\n        return func(*args)\n    return wrapper\n\n@log_calls\ndef checkout(cart):\n    return len(cart)\n\nprint(checkout.__name__)",
        options: ["checkout", "log_calls", "func", "wrapper"],
        answer: 3,
        explanation: "The name checkout now points at the wrapper function, so its __name__ is 'wrapper'. Adding @functools.wraps(func) on the wrapper copies the real name over.",
      },
      {
        id: "deco-predict-cache",
        skillId: decoId,
        role: "predict",
        kind: "mcq",
        level: 2,
        prompt: "What does this print?",
        code: 'from functools import lru_cache\n\nlog = []\n\n@lru_cache\ndef fetch_price(item):\n    log.append(item)\n    return len(item) * 10\n\nfetch_price("pen")\nfetch_price("mug")\nfetch_price("pen")\nprint(len(log))',
        options: ["3", "1", "2", "0"],
        answer: 2,
        explanation: "The second call with 'pen' is answered from the cache, so the function body doesn't run again. The body ran for 'pen' and 'mug' only.",
      },
      {
        id: "deco-order-logged",
        skillId: decoId,
        role: "order",
        kind: "order",
        level: 2,
        prompt: "Put the lines in order to build a `logged` decorator that prints the function's name, keeps that name, and returns the original result.",
        lines: [
          "import functools",
          "def logged(func):",
          "    @functools.wraps(func)",
          "    def wrapper(*args, **kwargs):",
          '        print("calling", func.__name__)',
          "        return func(*args, **kwargs)",
          "    return wrapper",
        ],
        explanation: "The decorator defines wrapper inside it, marks it with wraps, and returns it. The wrapper does its extra work, then returns whatever the original returns.",
      },
      {
        id: "deco-fix-return",
        skillId: decoId,
        role: "fix",
        kind: "code",
        level: 2,
        mistakeTag: "missing-return",
        prompt: "`log_calls` should record each call's function name in `call_log` and leave the function working as before. But every decorated function now returns None. Fix it.",
        starter:
          "import functools\n\ncall_log = []\n\ndef log_calls(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        call_log.append(func.__name__)\n        func(*args, **kwargs)\n    return wrapper\n",
        entry: "log_calls",
        tests: [
          { name: "Decorated function still returns its result", code: "@log_calls\ndef add(a, b):\n    return a + b\n\nassert add(2, 3) == 5", hidden: false },
          { name: "Records the call", code: "@log_calls\ndef total(prices):\n    return sum(prices)\n\ntotal([1, 2])\nassert call_log[-1] == 'total'", hidden: false },
          {
            name: "Keyword arguments still work",
            code: "@log_calls\ndef greet(name, punct='!'):\n    return 'hi ' + name + punct\n\nassert greet('li', punct='?') == 'hi li?'",
            hidden: true,
          },
          {
            name: "Keeps the real name",
            code: "@log_calls\ndef area(w, h):\n    return w * h\n\nassert area.__name__ == 'area'\nassert area(2, 3) == 6",
            hidden: true,
          },
        ],
        solution:
          "import functools\n\ncall_log = []\n\ndef log_calls(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        call_log.append(func.__name__)\n        return func(*args, **kwargs)\n    return wrapper\n",
        hints: [
          "When someone calls add(2, 3), which function actually runs, and what does it give back?",
          "The caller gets whatever wrapper returns. A function with no return statement returns None.",
          "In wrapper: record the name, call the original with the same arguments, and hand its result back to the caller.",
          "    def wrapper(*args, **kwargs):\n        call_log.append(func.__name__)\n        result = func(*args, **kwargs)\n        ...",
        ],
        explanation: "wrapper called the original but threw its result away. A wrapper must return func(...)'s result, or every decorated function silently returns None.",
      },
      {
        id: "deco-ai-review",
        skillId: decoId,
        role: "ai_review",
        kind: "mcq",
        level: 3,
        mistakeTag: "exception-swallowed",
        prompt: "An AI assistant wrote this `retry` decorator for a flaky payment API call. What's the real problem?",
        code: "def retry(func):\n    def wrapper(*args, **kwargs):\n        for attempt in range(3):\n            try:\n                return func(*args, **kwargs)\n            except Exception:\n                pass\n    return wrapper\n\n@retry\ndef charge(user_id, amount):\n    ...",
        options: [
          "It retries forever because the loop never ends.",
          "If all 3 tries fail, wrapper returns None and hides the error, so the caller never learns the payment failed.",
          "`return` inside a for loop is a syntax error.",
          "It only ever tries once because of the return.",
        ],
        answer: 1,
        explanation: "When every attempt fails, the loop ends and wrapper falls off the bottom, returning None. The error is swallowed. A good retry re-raises the last error after the final attempt (and should also keep functools.wraps).",
        optionFeedback: [
          "range(3) gives exactly three attempts, then the loop ends.",
          "Right. A failed payment turns into a silent None.",
          "return is allowed anywhere inside a function, loops included.",
          "return only runs when a call succeeds. Failures go to except and the loop tries again.",
        ],
      },
      {
        id: "deco-write-count",
        skillId: decoId,
        role: "write",
        kind: "code",
        level: 2,
        prompt: "Write a decorator `count_calls` that counts how many times the decorated function has been called. Store the count on the wrapper as `wrapper.calls` (functions can carry attributes like this), starting at 0. The function must still return its normal result and keep its real name.",
        starter: "import functools\n\ndef count_calls(func):\n    # your code here\n    pass\n",
        entry: "count_calls",
        tests: [
          {
            name: "Counts calls and keeps the result",
            code: "@count_calls\ndef double(x):\n    return x * 2\n\nassert double(4) == 8\ndouble(1)\nassert double.calls == 2",
            hidden: false,
          },
          { name: "Starts at 0", code: "@count_calls\ndef ping():\n    return 'pong'\n\nassert ping.calls == 0", hidden: false },
          { name: "Keeps the real name", code: "@count_calls\ndef save(user):\n    return user\n\nassert save.__name__ == 'save'", hidden: true },
          {
            name: "Each decorated function has its own count",
            code: "@count_calls\ndef a():\n    return 1\n\n@count_calls\ndef b():\n    return 2\n\na()\na()\nb()\nassert a.calls == 2 and b.calls == 1",
            hidden: true,
          },
          {
            name: "Passes keyword arguments through",
            code: "@count_calls\ndef price(amount, tax=0):\n    return amount + tax\n\nassert price(100, tax=18) == 118",
            hidden: true,
          },
        ],
        solution:
          "import functools\n\ndef count_calls(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        wrapper.calls += 1\n        return func(*args, **kwargs)\n    wrapper.calls = 0\n    return wrapper\n",
        hints: [
          "A decorator returns a new function. What should that new function do each time it's called?",
          "Define wrapper inside count_calls, give it @functools.wraps(func), and return it. Set wrapper.calls = 0 before returning.",
          "Inside wrapper: add 1 to wrapper.calls, then return func(*args, **kwargs). After defining wrapper: set its calls to 0, return wrapper.",
          "def count_calls(func):\n    @functools.wraps(func)\n    def wrapper(*args, **kwargs):\n        wrapper.calls += 1\n        ...\n    wrapper.calls = 0\n    ...",
        ],
        explanation: "Each call to count_calls makes a new wrapper with its own calls counter, which is why two decorated functions don't share a count.",
      },
      {
        id: "deco-explain-at",
        skillId: decoId,
        role: "explain",
        kind: "explain",
        level: 2,
        prompt: "In one or two sentences: what does putting `@timer` above `def build_report():` actually do?",
        rubric: [
          ["timer(build_report)", "passes the function", "pass the function", "passed to timer", "takes the function", "build_report = timer", "replaces", "replace", "reassign"],
          ["wrapper", "new function", "returns a function", "wrapped", "wraps", "extra code", "before and after", "around"],
        ],
        need: 2,
        sample: "It runs build_report = timer(build_report) once, when the function is defined. timer returns a wrapper function that runs extra code around the original, and the name now points at that wrapper.",
        explanation: "The @ line is only shorthand for passing the function to the decorator and keeping what it returns under the same name.",
      },
      {
        id: "deco-check-repeat",
        skillId: decoId,
        role: "check",
        kind: "code",
        level: 3,
        prompt: "Write a decorator with an argument, `repeat(times)`, that calls the decorated function `times` times with the same arguments and returns a list of the results. Keep the real name with functools.wraps. With `@repeat(3)` on `def roll(): return 6`, `roll()` is `[6, 6, 6]`.",
        starter: "def repeat(times):\n    pass\n",
        entry: "repeat",
        tests: [
          { name: "Example", code: "@repeat(3)\ndef roll():\n    return 6\n\nassert roll() == [6, 6, 6]", hidden: false },
          { name: "Passes arguments", code: "@repeat(2)\ndef greet(name):\n    return 'hi ' + name\n\nassert greet('li') == ['hi li', 'hi li']", hidden: true },
          { name: "Zero times", code: "@repeat(0)\ndef roll():\n    return 6\n\nassert roll() == []", hidden: true },
          { name: "Keeps the real name", code: "@repeat(1)\ndef roll():\n    return 6\n\nassert roll.__name__ == 'roll'", hidden: true },
        ],
        solution:
          "import functools\n\ndef repeat(times):\n    def decorator(func):\n        @functools.wraps(func)\n        def wrapper(*args, **kwargs):\n            results = []\n            for _ in range(times):\n                results.append(func(*args, **kwargs))\n            return results\n        return wrapper\n    return decorator\n",
        explanation: "repeat(3) runs first and returns the real decorator, which then wraps roll. Three levels: settings, function, call.",
      },
      {
        id: "deco-check-admin",
        skillId: decoId,
        role: "check",
        kind: "code",
        level: 2,
        prompt: "Write a decorator `require_admin`. The decorated function's first argument is always a user dict. If `user.get('role')` isn't `'admin'`, raise `PermissionError('admin only')` without calling the function. Otherwise call it and return its result. Keep the real name.",
        starter: "def require_admin(func):\n    pass\n",
        entry: "require_admin",
        tests: [
          {
            name: "Admin gets through",
            code: "@require_admin\ndef delete_post(user, post_id):\n    return 'deleted ' + str(post_id)\n\nassert delete_post({'name': 'asha', 'role': 'admin'}, 7) == 'deleted 7'",
            hidden: false,
          },
          {
            name: "Viewer is blocked and the function never runs",
            code: "ran = []\n\n@require_admin\ndef delete_post(user, post_id):\n    ran.append(post_id)\n\nblocked = False\ntry:\n    delete_post({'name': 'ben', 'role': 'viewer'}, 7)\nexcept PermissionError:\n    blocked = True\nassert blocked and ran == []",
            hidden: true,
          },
          {
            name: "User with no role is blocked",
            code: "@require_admin\ndef ban(user, other):\n    return 'banned'\n\nblocked = False\ntry:\n    ban({'name': 'cy'}, 'x')\nexcept PermissionError:\n    blocked = True\nassert blocked",
            hidden: true,
          },
          { name: "Keeps the real name", code: "@require_admin\ndef ban(user, other):\n    return 'banned'\n\nassert ban.__name__ == 'ban'", hidden: true },
        ],
        solution:
          "import functools\n\ndef require_admin(func):\n    @functools.wraps(func)\n    def wrapper(user, *args, **kwargs):\n        if user.get('role') != 'admin':\n            raise PermissionError('admin only')\n        return func(user, *args, **kwargs)\n    return wrapper\n",
        explanation: "The check lives in one place instead of being copied into every function. This is how @login_required style decorators work in web frameworks.",
      },
      {
        id: "deco-check-stack",
        skillId: decoId,
        role: "check",
        kind: "mcq",
        level: 3,
        prompt: "What does this print?",
        code: 'def bold(func):\n    def wrapper():\n        return "<b>" + func() + "</b>"\n    return wrapper\n\ndef italic(func):\n    def wrapper():\n        return "<i>" + func() + "</i>"\n    return wrapper\n\n@bold\n@italic\ndef title():\n    return "Sale"\n\nprint(title())',
        options: ["<b><i>Sale</i></b>", "<i><b>Sale</b></i>", "<b>Sale</b><i>Sale</i>", "Sale"],
        answer: 0,
        explanation: "Decorators apply bottom-up: title = bold(italic(title)). italic wraps first, then bold wraps that, so bold is the outer layer.",
      },
    ],
  },

  // ---------------------------------------------------------------------------
  // 4. OOP, one level deeper
  // ---------------------------------------------------------------------------
  {
    skill: {
      id: oopId,
      path: PATH,
      order: 4,
      title: "Classes that behave like built-ins",
      outcome: "Make your own classes compare, print, sort and measure like Python's built-in types, and choose inheritance or composition on purpose.",
      prerequisites: ["py-classes"],
      why: "Database models, API response objects and game entities are all classes, and dunder methods and dataclasses are how real codebases keep them short. Interviewers ask __str__ vs __repr__, classmethod vs staticmethod, MRO and composition vs inheritance.",
      analogy:
        "Dunder methods are sockets on a wall. If your class has the right socket (__len__, __eq__), Python's own tools (len, ==, sorted, print) plug straight in.",
      idea: `**Dunder methods** (double underscore, like \`__eq__\`) let your class work with Python's normal syntax:
- \`__eq__(self, other)\` runs for \`a == b\`. Without it, \`==\` falls back to \`is\`.
- \`__lt__\` runs for \`a < b\`, and \`sorted()\` uses it.
- \`__len__\` runs for \`len(x)\`.
- \`__repr__\` is the developer view (the shell, items inside a list); \`__str__\` is the friendly view \`print\` uses. If you write only one, write \`__repr__\`.

**@property** makes a method read like a field: \`cart.total\` instead of \`cart.total()\`. It's worked out fresh each time, so it never goes stale.

**@classmethod** receives the class (\`cls\`) instead of an object. It's often used as another way to build one: \`User.from_dict(data)\`. **@staticmethod** receives neither; it's a plain helper that lives in the class.

**Inheritance**: \`class Admin(User)\` reuses User's code, and \`super().__init__(...)\` runs the parent's version. With several parents, Python searches them in the **MRO** (method resolution order), which you can see in \`Admin.__mro__\`.

**Composition** means a class *has* another object (an Order has a Cart) instead of *being* one. Prefer it when "is a" sounds wrong out loud.

**\`@dataclass\`** (from \`dataclasses\`) writes \`__init__\`, \`__repr__\` and \`__eq__\` for you from a list of fields.`,
      trace: {
        title: "Teaching == what equal means",
        code: "class Money:\n    def __init__(self, paise):\n        self.paise = paise\n    def __eq__(self, other):\n        return self.paise == other.paise\na, b = Money(500), Money(500)\nprint(a == b, a is b)",
        steps: [
          { line: 1, vars: { Money: "<class 'Money'>" }, note: "Defining the class stores its methods. Nothing inside them runs yet." },
          { line: 6, vars: { a: "<Money object at 0x1>", b: "<Money object at 0x2>" }, note: "Two separate Money objects, each holding 500 paise." },
          { line: 5, vars: { "self.paise": "500", "other.paise": "500" }, note: "a == b calls a.__eq__(b). Your method compares the paise values: 500 == 500." },
          { line: 7, vars: { "a == b": "True", "a is b": "False" }, out: "True False", note: "== used your __eq__, so they're equal. is still checks identity: two different objects." },
        ],
      },
      interview: [
        "`__repr__` is for developers (unambiguous, ideally looks like code that rebuilds the object); `__str__` is for users. `print` uses `__str__` and falls back to `__repr__`.",
        "Defining `__eq__` without `__hash__` makes instances unhashable, so they can't go in a set or be dict keys.",
        "`@classmethod` receives `cls` and is the usual way to write alternative constructors; `@staticmethod` receives nothing automatically.",
        "Python orders parent classes with C3 linearization (the MRO); `super()` follows the MRO, not simply 'the parent'.",
        "Prefer composition over inheritance when the relationship is 'has a' rather than 'is a'.",
        "`@dataclass` generates `__init__`, `__repr__` and `__eq__`; `frozen=True` makes instances immutable and `order=True` adds comparisons.",
      ],
      minutes: 30,
    },
    items: [
      {
        id: "oop-hook",
        skillId: oopId,
        role: "hook",
        kind: "mcq",
        level: 1,
        placement: true,
        mistakeTag: "is-vs-equals",
        prompt: "Guess before we explain anything. What does this print?",
        code: "class Point:\n    def __init__(self, x, y):\n        self.x = x\n        self.y = y\n\nprint(Point(1, 2) == Point(1, 2))",
        options: ["True", "Error: Python can't compare objects", "False", "None"],
        answer: 2,
        explanation: "Without an __eq__ method, == checks whether both sides are the very same object. These are two different objects, so the answer is False.",
        optionFeedback: [
          "Same values, so it feels equal. But Python doesn't know which fields matter until you write __eq__.",
          "Python can always run ==. It just falls back to checking identity.",
          "Right. No __eq__, so == means 'same object', and these are two objects.",
          "== always gives True or False here, never None.",
        ],
      },
      {
        id: "oop-predict-repr",
        skillId: oopId,
        role: "predict",
        kind: "mcq",
        level: 2,
        placement: true,
        mistakeTag: "str-vs-repr",
        prompt: "What do the two prints show?",
        code: "class User:\n    def __init__(self, name):\n        self.name = name\n    def __str__(self):\n        return \"User \" + self.name\n    def __repr__(self):\n        return \"User('\" + self.name + \"')\"\n\nu = User(\"asha\")\nprint(u)\nprint([u])",
        options: [
          "User asha, then [User asha]",
          "User asha, then [User('asha')]",
          "User('asha'), then [User('asha')]",
          "User('asha'), then [User asha]",
        ],
        answer: 1,
        explanation: "print(u) uses __str__. A list shows its items with __repr__, so inside the brackets you get the developer view.",
      },
      {
        id: "oop-predict-mro",
        skillId: oopId,
        role: "predict",
        kind: "mcq",
        level: 3,
        prompt: "What does this print?",
        code: 'class Base:\n    def hello(self):\n        return "base"\n\nclass Left(Base):\n    def hello(self):\n        return "left"\n\nclass Right(Base):\n    def hello(self):\n        return "right"\n\nclass Child(Left, Right):\n    pass\n\nprint(Child().hello())',
        options: ["base", "right", "left", "Error: two parents define hello"],
        answer: 2,
        explanation: "Python searches the MRO: Child, Left, Right, Base, object. Left is listed first and has hello, so that one wins.",
      },
      {
        id: "oop-predict-property",
        skillId: oopId,
        role: "predict",
        kind: "mcq",
        level: 2,
        prompt: "What does this print?",
        code: "class Cart:\n    def __init__(self, prices):\n        self.prices = prices\n\n    @property\n    def total(self):\n        return sum(self.prices)\n\nc = Cart([100, 250])\nc.prices.append(50)\nprint(c.total)",
        options: ["400", "350", "<bound method Cart.total ...>", "Error: total must be called as c.total()"],
        answer: 0,
        explanation: "A property runs its method every time you read it, without brackets. It sums the prices as they are now, including the 50 added later.",
      },
      {
        id: "oop-order-classmethod",
        skillId: oopId,
        role: "order",
        kind: "order",
        level: 2,
        prompt: "Put the lines in order so `User` can be built either normally or from an API dict with `User.from_dict(data)`.",
        lines: [
          "class User:",
          "    def __init__(self, name, email):",
          "        self.name = name",
          "        self.email = email",
          "    @classmethod",
          "    def from_dict(cls, data):",
          '        return cls(data["name"], data["email"])',
        ],
        explanation: "A classmethod gets the class as cls, so cls(...) builds a new User. This is the standard 'alternative constructor' pattern.",
      },
      {
        id: "oop-fix-version",
        skillId: oopId,
        role: "fix",
        kind: "code",
        level: 2,
        mistakeTag: "type-conversion",
        prompt: "`Version` should sort app versions the way humans expect: 1.2 < 1.9 < 1.10. Right now `sorted()` puts 1.10 first. Fix it.",
        starter:
          'class Version:\n    def __init__(self, text):\n        self.text = text\n        self.parts = text.split(".")\n\n    def __lt__(self, other):\n        return self.parts < other.parts\n\n    def __repr__(self):\n        return "Version(\'" + self.text + "\')"\n',
        entry: "Version",
        tests: [
          { name: "1.9 comes before 1.10", code: 'assert Version("1.9") < Version("1.10")', hidden: false },
          {
            name: "sorted() puts them in human order",
            code: 'vs = sorted([Version("1.10"), Version("1.2"), Version("1.9")])\nassert [v.text for v in vs] == ["1.2", "1.9", "1.10"]',
            hidden: false,
          },
          { name: "Major versions", code: 'assert Version("2.0") < Version("10.0")', hidden: true },
          { name: "Equal versions are not less", code: 'assert not (Version("1.2") < Version("1.2"))', hidden: true },
          { name: "Extra part is newer", code: 'assert Version("1.2") < Version("1.2.1")', hidden: true },
        ],
        solution:
          'class Version:\n    def __init__(self, text):\n        self.text = text\n        self.parts = [int(p) for p in text.split(".")]\n\n    def __lt__(self, other):\n        return self.parts < other.parts\n\n    def __repr__(self):\n        return "Version(\'" + self.text + "\')"\n',
        hints: [
          "What type are the items in self.parts after split()? How does Python compare '10' and '9' as that type?",
          "Strings compare letter by letter, so '10' < '9' because '1' comes before '9'. Numbers compare by size.",
          "When you split the text, turn every part into an int. Keep __lt__ as it is: lists of ints compare item by item.",
          "self.parts = [... for p in text.split(\".\")]",
        ],
        explanation: "The comparison logic was fine; the data type was wrong. Comparing strings gives dictionary order, so convert each part to int.",
      },
      {
        id: "oop-ai-review",
        skillId: oopId,
        role: "ai_review",
        kind: "mcq",
        level: 3,
        mistakeTag: "unhashable-eq",
        prompt: "An AI assistant added `__eq__` to Product so two products with the same SKU count as duplicates, then removed duplicates with a set. `products` is a list of Product objects. What happens?",
        code: "class Product:\n    def __init__(self, sku, name):\n        self.sku = sku\n        self.name = name\n\n    def __eq__(self, other):\n        return self.sku == other.sku\n\nunique = set(products)",
        options: [
          "It works: products with the same SKU collapse into one.",
          "It runs but keeps every duplicate, because sets compare with is.",
          "It crashes with TypeError: unhashable type: 'Product', because defining __eq__ without __hash__ makes the objects unhashable.",
          "It crashes because __eq__ must return a string.",
        ],
        answer: 2,
        explanation: "When you define __eq__, Python sets __hash__ to None, and sets need a hash. Add `def __hash__(self): return hash(self.sku)` so equal objects also hash the same.",
        optionFeedback: [
          "That's the intent, but sets need a hash for every item, and this class lost its hash.",
          "Sets use hash first, then ==. Here there's no hash at all.",
          "Right. Writing __eq__ alone removes the default __hash__.",
          "__eq__ returns True or False; that part is fine.",
        ],
      },
      {
        id: "oop-write-playlist",
        skillId: oopId,
        role: "write",
        kind: "code",
        level: 2,
        prompt: "Finish `Playlist`: `len(p)` gives the number of songs, `p.total_seconds` (a property) gives the total length, `repr(p)` looks like `Playlist('Chill', 2 songs)`, and two playlists are `==` when their name and songs match.",
        starter:
          "class Playlist:\n    def __init__(self, name):\n        self.name = name\n        self.songs = []\n\n    def add(self, title, seconds):\n        self.songs.append((title, seconds))\n\n    # add __len__, __repr__, __eq__ and a total_seconds property\n",
        entry: "Playlist",
        tests: [
          {
            name: "len and total_seconds",
            code: 'p = Playlist("Chill")\np.add("a", 200)\np.add("b", 100)\nassert len(p) == 2\nassert p.total_seconds == 300',
            hidden: false,
          },
          { name: "repr", code: 'p = Playlist("Chill")\np.add("a", 200)\np.add("b", 100)\nassert repr(p) == "Playlist(\'Chill\', 2 songs)"', hidden: false },
          {
            name: "Equal when name and songs match",
            code: 'a = Playlist("Gym")\nb = Playlist("Gym")\na.add("x", 60)\nb.add("x", 60)\nassert a == b\nb.add("y", 30)\nassert not (a == b)',
            hidden: true,
          },
          { name: "Empty playlist", code: 'p = Playlist("Empty")\nassert len(p) == 0\nassert p.total_seconds == 0\nassert repr(p) == "Playlist(\'Empty\', 0 songs)"', hidden: true },
          { name: "Different names are not equal", code: 'assert not (Playlist("A") == Playlist("B"))', hidden: true },
        ],
        solution:
          "class Playlist:\n    def __init__(self, name):\n        self.name = name\n        self.songs = []\n\n    def add(self, title, seconds):\n        self.songs.append((title, seconds))\n\n    def __len__(self):\n        return len(self.songs)\n\n    def __repr__(self):\n        return f\"Playlist('{self.name}', {len(self.songs)} songs)\"\n\n    def __eq__(self, other):\n        return self.name == other.name and self.songs == other.songs\n\n    @property\n    def total_seconds(self):\n        total = 0\n        for title, seconds in self.songs:\n            total += seconds\n        return total\n",
        hints: [
          "Which special method does len() look for? Which one does == look for?",
          "__len__ returns an int, __repr__ returns a string, __eq__ returns True or False. @property goes on the line above a method so it's read without brackets.",
          "__len__: length of self.songs. __repr__: build the text with the name and song count. __eq__: compare name and songs. total_seconds: add up the seconds part of every song.",
          "    def __len__(self):\n        return len(self.songs)\n\n    @property\n    def total_seconds(self):\n        ...",
        ],
        explanation: "With four short methods, your class works with len(), ==, the shell and attribute-style access, the same as a built-in type.",
      },
      {
        id: "oop-explain-classmethod",
        skillId: oopId,
        role: "explain",
        kind: "explain",
        level: 2,
        prompt: "In one or two sentences: what's the difference between @classmethod and @staticmethod, and when would you use each?",
        rubric: [
          ["cls", "the class", "class itself", "alternative constructor", "another way to create", "another way to build", "factory", "from_dict"],
          ["no self", "neither", "no cls", "nothing", "helper", "utility", "doesn't get", "does not get", "doesn't need", "does not need", "plain function"],
        ],
        need: 2,
        sample: "A classmethod receives the class as cls, so it's good for alternative constructors like User.from_dict. A staticmethod receives neither self nor cls; it's a plain helper function that lives inside the class.",
        explanation: "The difference is what Python passes in automatically: the class, or nothing at all.",
      },
      {
        id: "oop-check-dataclass",
        skillId: oopId,
        role: "check",
        kind: "code",
        level: 2,
        prompt: "Use `@dataclass` to define `Task` with fields `title` (str), `priority` (int) and `done` (bool, default False). Then write `next_task(tasks)` that returns the not-done task with the lowest priority number (first one wins a tie), or None if there isn't one.",
        starter: "from dataclasses import dataclass\n\n@dataclass\nclass Task:\n    pass\n\ndef next_task(tasks):\n    pass\n",
        entry: "next_task",
        tests: [
          { name: "Dataclass fields and equality", code: 'assert Task("write", 2) == Task("write", 2)\nassert Task("x", 1).done is False', hidden: false },
          { name: "Lowest priority wins", code: 'assert next_task([Task("a", 3), Task("b", 1), Task("c", 2)]) == Task("b", 1)', hidden: false },
          { name: "Done tasks are skipped", code: 'assert next_task([Task("a", 1, True), Task("b", 5)]) == Task("b", 5)', hidden: true },
          { name: "Nothing left to do", code: 'assert next_task([Task("a", 1, True)]) is None\nassert next_task([]) is None', hidden: true },
          { name: "First one wins a tie", code: 'assert next_task([Task("a", 2), Task("b", 2)]).title == "a"', hidden: true },
        ],
        solution:
          "from dataclasses import dataclass\n\n@dataclass\nclass Task:\n    title: str\n    priority: int\n    done: bool = False\n\ndef next_task(tasks):\n    best = None\n    for t in tasks:\n        if t.done:\n            continue\n        if best is None or t.priority < best.priority:\n            best = t\n    return best\n",
        explanation: "The dataclass gives you __init__, __repr__ and __eq__ for free, which is why Task('b', 1) == Task('b', 1) works without any extra code.",
      },
      {
        id: "oop-check-super",
        skillId: oopId,
        role: "check",
        kind: "code",
        level: 2,
        prompt: "Write `Employee(name, monthly)` with `annual()` returning monthly * 12. Then write `Manager(Employee)` that also takes `bonus`, sets up name and monthly with `super().__init__`, and whose `annual()` is the employee annual pay plus the bonus.",
        starter: "class Employee:\n    pass\n\nclass Manager(Employee):\n    pass\n",
        entry: "Manager",
        tests: [
          { name: "Employee annual pay", code: 'e = Employee("asha", 50000)\nassert e.annual() == 600000', hidden: false },
          { name: "Manager adds the bonus", code: 'm = Manager("ravi", 100000, 200000)\nassert m.annual() == 1400000\nassert m.name == "ravi"', hidden: true },
          { name: "A manager is an employee", code: 'assert isinstance(Manager("x", 1, 0), Employee)', hidden: true },
          { name: "Zero bonus", code: 'assert Manager("li", 30000, 0).annual() == 360000', hidden: true },
        ],
        solution:
          "class Employee:\n    def __init__(self, name, monthly):\n        self.name = name\n        self.monthly = monthly\n\n    def annual(self):\n        return self.monthly * 12\n\nclass Manager(Employee):\n    def __init__(self, name, monthly, bonus):\n        super().__init__(name, monthly)\n        self.bonus = bonus\n\n    def annual(self):\n        return super().annual() + self.bonus\n",
        explanation: "super() reuses the parent's setup and the parent's pay rule, so a change to Employee flows into Manager automatically.",
      },
      {
        id: "oop-check-composition",
        skillId: oopId,
        role: "check",
        kind: "mcq",
        level: 2,
        mistakeTag: "inheritance-misuse",
        prompt: "You're modelling an online Order. It holds a list of items and a shipping Address. Which design fits best?",
        options: [
          "class Order(list, Address): so it can use list and address methods directly",
          "class Address(Order): because every order needs an address",
          "class Order(Address): an order is a kind of address",
          "class Order: with self.items = [] and self.address = Address(...)",
        ],
        answer: 3,
        explanation: "An order HAS items and HAS an address; it isn't a list or an address. Composition keeps each class small and avoids inheriting methods that make no sense, like order.upper_city().",
      },
    ],
  },
];

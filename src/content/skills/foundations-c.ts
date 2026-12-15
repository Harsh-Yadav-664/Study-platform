import type { SkillPack } from "../schema";

const PATH = "python-foundations" as const;

/* ------------------------------------------------------------------ */
/* py-errors                                                           */
/* ------------------------------------------------------------------ */

const errorsId = "py-errors";

const errorsPack: SkillPack = {
  skill: {
    id: errorsId,
    path: PATH,
    order: 10,
    title: "Errors: read the traceback, then handle it",
    outcome: "Read a traceback in seconds, catch only the error you expect, and raise clear errors for bad input.",
    prerequisites: ["py-functions"],
    why: "Real programs meet bad input, missing keys and empty lists every day, and reading a traceback is most of debugging. Interviewers ask about try/except/else/finally and why a bare except is a bad idea.",
    analogy:
      "A traceback is like a parcel tracking log read from the bottom: the last line says what went wrong, and the lines above show every stop the parcel passed through to get there.",
    idea: `When Python hits a problem, it stops and prints a **traceback**. Read it **bottom-up**. The **last line** names the error and the reason, like \`KeyError: 'email'\`. The lines above show the chain of function calls that led there, with a line number for each.

Errors you will meet all the time:
- \`TypeError\`: wrong type, like \`"5" + 1\`
- \`ValueError\`: right type, bad value, like \`int("abc")\`
- \`KeyError\` and \`IndexError\`: a missing dict key or list position
- \`NameError\`: a name that was never defined (often a typo)
- \`ZeroDivisionError\`, and \`AttributeError\` (like calling \`.upper()\` on \`None\`)

To handle an error, put the risky line inside **\`try:\`** and catch the **specific** error with **\`except ValueError:\`**. Two optional parts: **\`else:\`** runs only if nothing failed, and **\`finally:\`** always runs.

Never write a bare \`except:\` or \`except Exception: pass\`. It catches every error, including your own typos, and the program carries on with wrong data. That is a **swallowed error**, and it is much harder to find than a crash.

When your own function gets bad input, **raise** an error with a clear message: \`raise ValueError("age must be 0 or more")\`. Failing loudly beats quietly returning a wrong answer.`,
    trace: {
      title: "One call works, one call is caught",
      code: 'def parse_age(text):\n    try:\n        age = int(text)\n    except ValueError:\n        return None\n    return age\nprint(parse_age("21"), parse_age("abc"))',
      steps: [
        { line: 3, vars: { text: "'21'", age: "21" }, note: "int('21') works, so age is 21. The except block is skipped." },
        { line: 6, vars: { text: "'21'", age: "21" }, note: "The function returns 21." },
        { line: 3, vars: { text: "'abc'" }, note: "int('abc') raises ValueError. Python stops this line, so age is never set." },
        { line: 4, vars: { text: "'abc'" }, note: "Python looks for a matching except. ValueError matches, so it jumps here." },
        { line: 5, vars: { text: "'abc'" }, note: "The handler returns None instead of crashing the whole program." },
        { line: 7, vars: {}, out: "21 None", note: "Both calls finished. Only the error we expected was caught." },
      ],
    },
    interview: [
      "Read a traceback bottom-up: the last line is the exception type and message; the lines above are the call stack.",
      "`else` runs only when the try block raised nothing; `finally` runs every time, even after a `return`.",
      "Catch specific exceptions; a bare `except:` also catches KeyboardInterrupt and SystemExit and hides real bugs.",
      "`ValueError` means the right type with a bad value; `TypeError` means the wrong type entirely.",
      "`raise ValueError('message')` rejects bad input; a bare `raise` inside an except block re-raises the current error.",
      "EAFP (try it, handle the failure) vs LBYL (check first): idiomatic Python usually prefers EAFP.",
    ],
    minutes: 20,
  },
  items: [
    {
      id: "errors-hook",
      skillId: errorsId,
      role: "hook",
      kind: "mcq",
      level: 1,
      placement: true,
      prompt: "Guess before we explain anything. This program crashed. Which part tells you what actually went wrong?",
      code: 'Traceback (most recent call last):\n  File "shop.py", line 9, in <module>\n    total = order_total(cart)\n  File "shop.py", line 4, in order_total\n    return price * qty\nTypeError: can\'t multiply sequence by non-int of type \'str\'',
      options: [
        "The first line: 'Traceback (most recent call last)'",
        "Line 9, because that is where the program started the call",
        "The last line: the TypeError and its message",
        "None of it. You need to add print statements first.",
      ],
      answer: 2,
      explanation:
        "Read tracebacks from the bottom. The last line says a str was multiplied by a str (qty is text, not a number). The line above it, line 4, is where it happened.",
      optionFeedback: [
        "That line only says a traceback follows. It is the same for every crash.",
        "Line 9 is where the chain started, not where it broke. The bottom of the trace is closer to the problem.",
        "Right. Last line first: the error type and message. Then the line just above it shows where.",
        "Prints help sometimes, but the traceback already names the error and the line. Read it first.",
      ],
    },
    {
      id: "errors-predict-key",
      skillId: errorsId,
      role: "predict",
      kind: "mcq",
      level: 1,
      placement: true,
      mistakeTag: "key-error",
      prompt: "What happens when this runs?",
      code: 'scores = {"asha": 90, "ravi": 72}\nprint(scores["ben"])',
      options: ["It prints None", "KeyError: 'ben'", "IndexError: list index out of range", "NameError: name 'ben' is not defined"],
      answer: 1,
      explanation:
        "Looking up a key that isn't in a dict raises KeyError. If missing is normal, use scores.get('ben') or catch KeyError.",
    },
    {
      id: "errors-predict-flow",
      skillId: errorsId,
      role: "predict",
      kind: "mcq",
      level: 2,
      prompt: "In what order are things printed?",
      code: 'def load(x):\n    try:\n        n = int(x)\n    except ValueError:\n        print("bad")\n        return -1\n    else:\n        print("ok")\n        return n\n    finally:\n        print("done")\n\nprint(load("7"))',
      options: ["ok, 7", "ok, 7, done", "bad, done, -1", "ok, done, 7"],
      answer: 3,
      explanation:
        "int('7') works, so else runs and prints ok. finally runs before the function actually hands back its value, so done comes next. Then the outer print shows 7.",
    },
    {
      id: "errors-order-ratio",
      skillId: errorsId,
      role: "order",
      kind: "order",
      level: 1,
      prompt: "Put the lines in order so `safe_ratio` returns None when b is 0, and otherwise the result rounded to 2 places.",
      lines: [
        "def safe_ratio(a, b):",
        "    try:",
        "        result = a / b",
        "    except ZeroDivisionError:",
        "        return None",
        "    else:",
        "        return round(result, 2)",
      ],
      explanation:
        "The risky division goes inside try. The except names the exact error. else runs only when the division worked.",
    },
    {
      id: "errors-fix-swallowed",
      skillId: errorsId,
      role: "fix",
      kind: "code",
      level: 2,
      mistakeTag: "exception-swallowed",
      prompt:
        "`get_price` should return 0 when an item isn't on the menu. But one day the menu failed to load (`prices` was `None`), and this function quietly returned 0 for everything. The shop sold items for free all day. Fix it so only a missing item gives 0, and any other problem still crashes.",
      starter:
        "def get_price(prices, item):\n    try:\n        return prices[item]\n    except:\n        return 0\n",
      entry: "get_price",
      tests: [
        { name: "Finds a price", code: 'assert get_price({"tea": 20, "samosa": 15}, "tea") == 20', hidden: false },
        { name: "Missing item gives 0", code: 'assert get_price({"tea": 20}, "coffee") == 0', hidden: false },
        {
          name: "A menu that failed to load still crashes",
          code: 'try:\n    get_price(None, "tea")\n    crashed = False\nexcept TypeError:\n    crashed = True\nassert crashed, "prices=None should raise TypeError, not return 0"',
          hidden: true,
        },
        { name: "A free item still works", code: 'assert get_price({"water": 0}, "water") == 0', hidden: true },
      ],
      solution:
        "def get_price(prices, item):\n    try:\n        return prices[item]\n    except KeyError:\n        return 0\n",
      hints: [
        "Which exact error does a dict raise when the key is missing?",
        "A bare `except:` catches every error, including ones you never planned for. Name only the one you expect.",
        "Try to return prices[item]. If a KeyError happens, return 0. Let any other error pass through untouched.",
        "try:\n    return prices[item]\nexcept ...:\n    return 0",
      ],
      explanation:
        "`except KeyError:` handles the one case you expected. `None['tea']` raises TypeError, which now crashes loudly so someone notices the menu is broken.",
    },
    {
      id: "errors-ai-review",
      skillId: errorsId,
      role: "ai_review",
      kind: "mcq",
      level: 2,
      mistakeTag: "exception-swallowed",
      prompt:
        "An AI assistant wrote this to total the day's sales from rows of a CSV export. The report showed 120.5. What's the real problem?",
      code: 'def total_sales(rows):\n    total = 0\n    for row in rows:\n        try:\n            total += float(row["amount"])\n        except Exception:\n            pass\n    return total\n\ntotal_sales([{"amount": "120.50"}, {"amont": "80"}, {"amount": "1,200"}])',
      options: [
        "Nothing. Skipping bad rows is exactly what a report should do.",
        "It crashes on the second row with a KeyError.",
        "float('1,200') works, so it returns 1400.5.",
        "Two rows were dropped silently (a typo'd key and '1,200'), so the total is wrong and nobody is told.",
      ],
      answer: 3,
      explanation:
        "`except Exception: pass` swallows the KeyError and the ValueError. The report looks fine but is missing 1,280. Catch only what you expect and log or count the rows you skip.",
      optionFeedback: [
        "Skipping might be fine, but doing it silently is not. Nobody knows 2 of 3 rows vanished.",
        "It would raise a KeyError, but the except Exception catches it, so nothing crashes. That's the problem.",
        "float('1,200') raises ValueError because of the comma. It gets swallowed too.",
        "Right. A swallowed error turns a loud crash into a quiet wrong number, which is worse.",
      ],
    },
    {
      id: "errors-write-quantity",
      skillId: errorsId,
      role: "write",
      kind: "code",
      level: 2,
      mistakeTag: "boundary-condition",
      prompt:
        "Write `parse_quantity(text)` for a shopping cart. It turns text like `' 3 '` into the int `3`. If the text isn't a whole number, or the number is below 1 or above 99, raise `ValueError` with a short message.",
      starter: "def parse_quantity(text):\n    # your code here\n    pass\n",
      entry: "parse_quantity",
      tests: [
        { name: "Turns text into a number", code: 'assert parse_quantity("3") == 3\nassert parse_quantity(" 12 ") == 12', hidden: false },
        {
          name: "Rejects text that isn't a number",
          code: 'def rejects(text):\n    try:\n        parse_quantity(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("abc")',
          hidden: false,
        },
        {
          name: "Rejects 0, 100 and negatives",
          code: 'def rejects(text):\n    try:\n        parse_quantity(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("0")\nassert rejects("100")\nassert rejects("-2")',
          hidden: true,
        },
        { name: "Accepts the edges 1 and 99", code: 'assert parse_quantity("1") == 1\nassert parse_quantity("99") == 99', hidden: true },
        {
          name: "Rejects decimals and empty text",
          code: 'def rejects(text):\n    try:\n        parse_quantity(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("2.5")\nassert rejects("")',
          hidden: true,
        },
      ],
      solution:
        'def parse_quantity(text):\n    try:\n        qty = int(text)\n    except ValueError:\n        raise ValueError("quantity must be a whole number")\n    if qty < 1 or qty > 99:\n        raise ValueError("quantity must be between 1 and 99")\n    return qty\n',
      hints: [
        "What does int() do when it gets text like 'abc'? And what about '0', which converts fine but is still not allowed?",
        "int() already raises ValueError for bad text and ignores spaces around the number. You still need your own `raise` for numbers out of range.",
        "Convert with int inside try. On ValueError, raise ValueError with your message. Then if the number is below 1 or above 99, raise ValueError. Otherwise return it.",
        'try:\n    qty = int(text)\nexcept ValueError:\n    raise ValueError("quantity must be a whole number")\nif ...:\n    ...',
      ],
      explanation:
        "Two kinds of bad input: text that isn't a number, and numbers outside the allowed range. Both get a clear ValueError, so the caller knows exactly what went wrong.",
      approaches: [
        {
          name: "Convert in try, then check the range",
          idea: "Call int() inside try and turn its ValueError into one with your own message. After the try block, check the range and raise your own ValueError if the number is below 1 or above 99.",
          cost: "Clear messages for both cases; the range check stays outside the try",
        },
        {
          name: "Let int() fail on its own",
          idea: "Call int() with no try at all, since it already raises ValueError for bad text. Then do the same range check and raise for numbers out of range.",
          cost: "Shortest, but the caller sees Python's message instead of yours",
        },
        {
          name: "Check the text before converting",
          idea: "Strip the text, check that it is made only of digits, raise if not, and only then convert and check the range.",
          cost: "Works, but you must think of every odd input by hand (look before you leap)",
        },
      ],
    },
    {
      id: "errors-modify-report",
      skillId: errorsId,
      role: "modify",
      kind: "code",
      level: 2,
      mistakeTag: "exception-swallowed",
      prompt:
        "`parse_all(texts)` turns a list of strings into ints and silently skips any that aren't whole numbers. Change it so nothing vanishes quietly: return a tuple `(numbers, bad)` where `bad` lists the original texts that failed, in order. Example: `parse_all([\"3\", \"x\", \"5\"])` returns `([3, 5], [\"x\"])`.",
      starter:
        "def parse_all(texts):\n    numbers = []\n    for text in texts:\n        try:\n            numbers.append(int(text))\n        except ValueError:\n            continue\n    return numbers\n",
      entry: "parse_all",
      tests: [
        { name: "Good and bad texts", code: 'assert parse_all(["3", "x", "5"]) == ([3, 5], ["x"])', hidden: false },
        { name: "Empty list", code: "assert parse_all([]) == ([], [])", hidden: true },
        { name: "All good means nothing is bad", code: 'assert parse_all(["1", " 7 "]) == ([1, 7], [])', hidden: true },
        { name: "Bad texts keep their order and exact form", code: 'assert parse_all(["2.5", "", "4", "ten"]) == ([4], ["2.5", "", "ten"])', hidden: true },
      ],
      solution:
        "def parse_all(texts):\n    numbers = []\n    bad = []\n    for text in texts:\n        try:\n            numbers.append(int(text))\n        except ValueError:\n            bad.append(text)\n    return numbers, bad\n",
      hints: [
        "Right now the except block throws the failed text away. Where could it go instead?",
        "A function can return two things at once as a tuple: `return a, b`.",
        "Make a second empty list called bad. In the except block, append the text to bad. At the end, return numbers and bad together.",
        "    except ValueError:\n        bad.append(text)\nreturn numbers, bad",
      ],
      explanation:
        "Skipping bad input can be fine, but the caller should be able to see what was skipped. Collecting the failures turns a silent drop into something you can log or show.",
    },
    {
      id: "errors-transfer-time",
      skillId: errorsId,
      role: "transfer",
      kind: "code",
      level: 2,
      mistakeTag: "boundary-condition",
      prompt:
        "A booking form sends times as text like `\"09:30\"`. Write `parse_time(text)` that returns a tuple `(hour, minute)` of ints, like `(9, 30)`. Raise `ValueError` if the text isn't two numbers joined by one `:`, if the hour isn't 0 to 23, or if the minute isn't 0 to 59.",
      starter: "def parse_time(text):\n    # your code here\n    pass\n",
      entry: "parse_time",
      tests: [
        { name: "Turns text into hour and minute", code: 'assert parse_time("09:30") == (9, 30)\nassert parse_time("23:59") == (23, 59)', hidden: false },
        {
          name: "Rejects text that isn't a time",
          code: 'def rejects(text):\n    try:\n        parse_time(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("noon")',
          hidden: false,
        },
        { name: "Midnight is allowed", code: 'assert parse_time("00:00") == (0, 0)', hidden: true },
        {
          name: "Rejects out-of-range hours and minutes",
          code: 'def rejects(text):\n    try:\n        parse_time(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("24:00")\nassert rejects("12:60")\nassert rejects("-1:30")',
          hidden: true,
        },
        {
          name: "Rejects the wrong number of parts",
          code: 'def rejects(text):\n    try:\n        parse_time(text)\n    except ValueError:\n        return True\n    return False\nassert rejects("12")\nassert rejects("12:30:00")\nassert rejects("")',
          hidden: true,
        },
      ],
      solution:
        'def parse_time(text):\n    parts = text.split(":")\n    if len(parts) != 2:\n        raise ValueError("time must look like HH:MM")\n    try:\n        hour = int(parts[0])\n        minute = int(parts[1])\n    except ValueError:\n        raise ValueError("hour and minute must be whole numbers")\n    if not 0 <= hour <= 23:\n        raise ValueError("hour must be 0 to 23")\n    if not 0 <= minute <= 59:\n        raise ValueError("minute must be 0 to 59")\n    return (hour, minute)\n',
      hints: [
        "There are three ways the text can be wrong. What are they, and which one should you check first?",
        "text.split(':') gives a list of parts. int() raises ValueError for text that isn't a number. Your own range checks need `raise ValueError(...)`.",
        "Split on ':'. If there aren't exactly 2 parts, raise. Convert both parts with int inside try, raising your own ValueError on failure. Check hour is 0-23 and minute is 0-59, raising if not. Return the tuple.",
        'parts = text.split(":")\nif len(parts) != 2:\n    raise ValueError("time must look like HH:MM")\ntry:\n    hour = int(parts[0])\n    ...',
      ],
      approaches: [
        {
          name: "Split, convert, then check ranges",
          idea: "Split on the colon and raise if there aren't exactly two parts. Convert both with int() inside try, then check each number against its allowed range and raise a clear ValueError for each problem.",
          cost: "A specific message for every kind of bad input",
        },
        {
          name: "Unpack straight from split",
          idea: "Write the split as two names on the left, inside the same try as the int() calls. Unpacking the wrong number of parts also raises ValueError, so one except covers both problems. Range checks come after.",
          cost: "Shorter, but one message has to cover two different mistakes",
        },
        {
          name: "Use datetime.strptime",
          idea: "Let datetime.strptime parse the text with the format for hours and minutes. It raises ValueError for bad text and impossible times, and you read the hour and minute off the result.",
          cost: "Least code, but the rules and messages are hidden inside the library",
        },
      ],
      explanation:
        "Same pattern as parse_quantity: convert inside try, then add your own checks that raise ValueError. Failing loudly on '24:00' beats booking a slot that doesn't exist.",
    },
    {
      id: "errors-explain-bare",
      skillId: errorsId,
      role: "explain",
      kind: "explain",
      level: 1,
      prompt: "In one or two sentences: why is `except: pass` dangerous, and what should you write instead?",
      rubric: [
        ["hide", "hides", "hidden", "swallow", "silent", "silently", "every error", "all errors", "any error", "bugs", "typo"],
        ["specific", "keyerror", "valueerror", "typeerror", "name the", "particular", "expected error", "exact error", "only the error"],
      ],
      need: 2,
      sample:
        "except: pass catches every error, so real bugs like typos get hidden and the program keeps going with wrong data. Catch only the specific error you expect, like except KeyError.",
      explanation: "A crash tells you where the bug is. A swallowed error hides it. Name the exact error you plan to handle.",
    },
    {
      id: "errors-check-attr",
      skillId: errorsId,
      role: "check",
      kind: "mcq",
      level: 1,
      mistakeTag: "missing-return",
      prompt: "`find_user` forgot a return in one branch, so it gave back None. Which error does the last line raise?",
      code: 'name = find_user(42)   # returned None\nprint(name.upper())',
      options: ["TypeError", "NameError", "ValueError", "AttributeError"],
      answer: 3,
      explanation:
        "None has no .upper() method, so Python raises AttributeError: 'NoneType' object has no attribute 'upper'. Seeing 'NoneType' usually means a function returned None somewhere.",
    },
    {
      id: "errors-check-average",
      skillId: errorsId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "empty-input",
      prompt:
        "Write `average_score(scores)` that returns the average of a list of numbers. For an empty list, raise `ValueError` with a clear message instead of letting a ZeroDivisionError escape.",
      starter: "def average_score(scores):\n    pass\n",
      entry: "average_score",
      tests: [
        { name: "Average of two scores", code: "assert average_score([80, 90]) == 85", hidden: false },
        {
          name: "Empty list raises ValueError",
          code: 'try:\n    average_score([])\n    kind = None\nexcept ValueError:\n    kind = "ValueError"\nexcept ZeroDivisionError:\n    kind = "ZeroDivisionError"\nassert kind == "ValueError", "an empty list should raise ValueError"',
          hidden: true,
        },
        { name: "Single score", code: "assert average_score([70]) == 70", hidden: true },
        { name: "Doesn't change the list", code: "s = [3, 5]\naverage_score(s)\nassert s == [3, 5]", hidden: true },
      ],
      solution:
        'def average_score(scores):\n    if len(scores) == 0:\n        raise ValueError("no scores to average")\n    return sum(scores) / len(scores)\n',
      explanation: "Check for the empty case first and raise a ValueError that explains it. The caller gets a message they can act on.",
    },
    {
      id: "errors-check-split",
      skillId: errorsId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "type-conversion",
      prompt:
        "Write `split_valid(items)` that takes a list of strings and returns a tuple `(numbers, bad)`: `numbers` holds the ints from strings that `int()` accepts, `bad` holds the strings it rejects, both in the original order. `split_valid(['10', 'x', ' 7', '3.5'])` is `([10, 7], ['x', '3.5'])`.",
      starter: "def split_valid(items):\n    pass\n",
      entry: "split_valid",
      tests: [
        { name: "Example", code: 'assert split_valid(["10", "x", " 7", "3.5"]) == ([10, 7], ["x", "3.5"])', hidden: false },
        { name: "Empty list", code: "assert split_valid([]) == ([], [])", hidden: true },
        { name: "Negative numbers are valid", code: 'assert split_valid(["-4", "5"]) == ([-4, 5], [])', hidden: true },
        { name: "Input untouched", code: 'x = ["1", "a"]\nsplit_valid(x)\nassert x == ["1", "a"]', hidden: true },
      ],
      solution:
        "def split_valid(items):\n    numbers = []\n    bad = []\n    for text in items:\n        try:\n            numbers.append(int(text))\n        except ValueError:\n            bad.append(text)\n    return numbers, bad\n",
      explanation: "Put the try inside the loop, so one bad string only affects itself and the loop keeps going.",
    },
  ],
};

/* ------------------------------------------------------------------ */
/* py-comprehensions                                                   */
/* ------------------------------------------------------------------ */

const compId = "py-comprehensions";

const comprehensionsPack: SkillPack = {
  skill: {
    id: compId,
    path: PATH,
    order: 11,
    title: "Comprehensions, sorting by a key, and any/all",
    outcome: "Turn a short filter-and-change loop into one clear line, and sort or pick items by any field.",
    prerequisites: ["py-dicts", "py-functions"],
    why: "Data cleanup is full of 'keep these, change those, sort by that', and comprehensions plus sorted(key=...) do it in one readable line. Interviewers expect you to read and write them fluently, and to know when a plain loop is clearer.",
    analogy:
      "A comprehension is an order form: 'from this list, take each item, keep it if it passes this check, and give me this version of it.'",
    idea: `A **list comprehension** builds a new list in one line:

\`[expression for item in items if condition]\`

\`[p * 2 for p in prices if p > 100]\` reads as "double each price, for every price, if it's over 100". The \`if\` part is optional. The same shape makes a **dict comprehension**, \`{name: len(name) for name in names}\`, and a **set comprehension**, \`{w.lower() for w in words}\`.

It is only a loop that builds a new list. If the work needs several steps, a print, or a try/except, a **plain loop is clearer**. Don't cram.

To sort by something other than the item itself, pass **\`key=\`**: a function that returns the value to compare. \`sorted(names, key=len)\` sorts by length. A **lambda** is a tiny unnamed function written inline: \`key=lambda u: u["age"]\`. \`min\` and \`max\` take \`key=\` too.

One-liners that replace whole loops:
- \`any(...)\` is True if at least one item is true; \`all(...)\` is True if every item is
- \`sum(o["total"] for o in orders)\` adds up without building a list first (a **generator expression**)
- \`sorted(..., reverse=True)\` puts the biggest first`,
    trace: {
      title: "A comprehension is a loop in one line",
      code: "prices = [50, 120, 300]\nbig = [p * 2 for p in prices if p > 100]\nprint(big)",
      steps: [
        { line: 1, vars: { prices: "[50, 120, 300]" }, note: "A plain list of prices." },
        { line: 2, vars: { p: "50", big: "[] (being built)" }, note: "50 > 100 is False, so 50 is skipped." },
        { line: 2, vars: { p: "120", big: "[240] (being built)" }, note: "120 passes the check, so 120 * 2 is added." },
        { line: 2, vars: { p: "300", big: "[240, 600] (being built)" }, note: "300 passes too. The loop is done." },
        { line: 3, vars: { prices: "[50, 120, 300]", big: "[240, 600]" }, out: "[240, 600]", note: "prices is unchanged. p only lived inside the comprehension." },
      ],
    },
    interview: [
      "`[f(x) for x in xs if cond(x)]` filters with `if` at the end; `[a if cond else b for x in xs]` picks a value for every item.",
      "Dict comprehension: `{k: v for k, v in d.items()}`; a set comprehension uses `{}` with no colon.",
      "`sorted(xs, key=...)` returns a new list and is stable; `list.sort()` sorts in place and returns None.",
      "`key` takes a function of one item; `lambda x: x[1]` is a common inline key.",
      "`any` and `all` short-circuit (stop as soon as the answer is known); `all([])` is True.",
      "A generator expression `(x for x in xs)` produces items one at a time without building a list.",
    ],
    minutes: 20,
  },
  items: [
    {
      id: "comp-hook",
      skillId: compId,
      role: "hook",
      kind: "mcq",
      level: 1,
      placement: true,
      prompt: "Guess before we explain anything. What does this print?",
      code: "nums = [1, 2, 3, 4, 5]\nprint([n * 10 for n in nums if n % 2 == 1])",
      options: ["[10, 20, 30, 40, 50]", "[20, 40]", "[10, 30, 50]", "[1, 3, 5]"],
      answer: 2,
      explanation:
        "Read it as: for each n in nums, if n is odd, keep n * 10. The odd numbers are 1, 3, 5, so you get [10, 30, 50].",
      optionFeedback: [
        "That ignores the `if` at the end. It filters which items are kept.",
        "Close, but n % 2 == 1 keeps the odd numbers, not the even ones.",
        "Right. Filter first (odd only), then the expression n * 10 runs on each kept item.",
        "The `if` picks which items to keep, but the front part, n * 10, is what goes into the list.",
      ],
    },
    {
      id: "comp-predict-dict",
      skillId: compId,
      role: "predict",
      kind: "mcq",
      level: 1,
      placement: true,
      prompt: "What does this print?",
      code: 'names = ["asha", "ben", "li"]\nlengths = {n: len(n) for n in names}\nprint(lengths["ben"])',
      options: ["3", "'ben'", "{'ben': 3}", "KeyError: 'ben'"],
      answer: 0,
      explanation: "The dict comprehension makes {'asha': 4, 'ben': 3, 'li': 2}. Looking up 'ben' gives 3.",
    },
    {
      id: "comp-predict-min",
      skillId: compId,
      role: "predict",
      kind: "mcq",
      level: 2,
      prompt: "What does this print?",
      code: 'users = [("asha", 31), ("ben", 24), ("li", 28)]\nyoungest = min(users, key=lambda u: u[1])\nprint(youngest[0])',
      options: ["asha", "24", "li", "ben"],
      answer: 3,
      explanation:
        "key=lambda u: u[1] tells min to compare the ages. The smallest age is 24, so min returns the whole tuple ('ben', 24), and [0] is 'ben'.",
    },
    {
      id: "comp-order-top",
      skillId: compId,
      role: "order",
      kind: "order",
      level: 2,
      prompt: "Put the lines in order so `top_names` returns the names of the n highest-scoring active players, best first.",
      lines: [
        "def top_names(players, n):",
        "    active = [p for p in players if p['active']]",
        "    ranked = sorted(active, key=lambda p: p['score'], reverse=True)",
        "    top = ranked[:n]",
        "    return [p['name'] for p in top]",
      ],
      explanation: "Filter, then sort, then slice, then pick the field you need. Each line does one job, which is easier to read than one giant line.",
    },
    {
      id: "comp-fix-sort",
      skillId: compId,
      role: "fix",
      kind: "code",
      level: 2,
      mistakeTag: "type-conversion",
      prompt:
        "`cheapest_first` should return products sorted by price, lowest first. The prices came from a CSV, so they are strings like `'1200'` and `'999'`. Right now a 1200 TV shows up before a 45.5 pen. Fix it.",
      starter: "def cheapest_first(products):\n    return sorted(products, key=lambda p: p['price'])\n",
      entry: "cheapest_first",
      tests: [
        {
          name: "Sorts by the number, not the text",
          code: 'items = [{"name": "tv", "price": "1200"}, {"name": "pen", "price": "45.5"}, {"name": "mug", "price": "999"}]\nassert [p["name"] for p in cheapest_first(items)] == ["pen", "mug", "tv"]',
          hidden: false,
        },
        { name: "Empty list", code: "assert cheapest_first([]) == []", hidden: false },
        {
          name: "Doesn't reorder the caller's list",
          code: 'items = [{"name": "a", "price": "20"}, {"name": "b", "price": "3"}]\ncheapest_first(items)\nassert items[0]["name"] == "a"',
          hidden: true,
        },
        {
          name: "Prices stay as they were",
          code: 'out = cheapest_first([{"name": "a", "price": "10"}])\nassert out[0]["price"] == "10"',
          hidden: true,
        },
      ],
      solution: "def cheapest_first(products):\n    return sorted(products, key=lambda p: float(p['price']))\n",
      hints: [
        "How does Python compare the strings '1200' and '999'? Character by character, or as numbers?",
        "Strings compare letter by letter, so '1' < '9' decides it. The key function can return a number instead.",
        "Keep sorted. Change the key so it turns each price into a float before comparing.",
        "sorted(products, key=lambda p: ...(p['price']))",
      ],
      explanation:
        "Text sorts letter by letter, so '1200' comes before '45.5'. Converting inside the key compares real numbers, and the products themselves are left unchanged.",
    },
    {
      id: "comp-ai-review",
      skillId: compId,
      role: "ai_review",
      kind: "mcq",
      level: 2,
      prompt: "An AI assistant wrote this line to list the names of products that are in stock. What happens when it runs?",
      code: 'in_stock = [p["name"] if p["stock"] > 0 for p in products]',
      options: [
        "SyntaxError. A filter-only `if` goes at the end: `[p['name'] for p in products if p['stock'] > 0]`.",
        "It works and lists the in-stock names.",
        "It lists every name, with None for out-of-stock ones.",
        "TypeError, because you can't compare stock inside a list.",
      ],
      answer: 0,
      explanation:
        "An `if` before `for` must be a full `a if cond else b` that picks a value for every item. To filter items out, put the `if` after the `for`.",
      optionFeedback: [
        "Right. Filter `if` at the end. An `if` at the front needs an `else`, because it chooses a value rather than dropping items.",
        "Python refuses to run it. An `if` before the `for` must have an `else`.",
        "That would need `p['name'] if p['stock'] > 0 else None`. Without the else, it doesn't even run.",
        "Comparisons are fine inside comprehensions. The problem is where the `if` sits.",
      ],
    },
    {
      id: "comp-write-prices",
      skillId: compId,
      role: "write",
      kind: "code",
      level: 2,
      prompt:
        "Write `in_stock_prices(products)` that returns a dict of name to price, only for products whose `stock` is more than 0. Use a dict comprehension.",
      starter: "def in_stock_prices(products):\n    # your code here\n    pass\n",
      entry: "in_stock_prices",
      tests: [
        {
          name: "Keeps only in-stock items",
          code: 'items = [{"name": "pen", "price": 20, "stock": 5}, {"name": "bag", "price": 500, "stock": 0}]\nassert in_stock_prices(items) == {"pen": 20}',
          hidden: false,
        },
        { name: "Empty list gives empty dict", code: "assert in_stock_prices([]) == {}", hidden: false },
        {
          name: "Negative stock counts as out of stock",
          code: 'assert in_stock_prices([{"name": "cap", "price": 99, "stock": -1}]) == {}',
          hidden: true,
        },
        {
          name: "Doesn't change the input",
          code: 'items = [{"name": "pen", "price": 20, "stock": 1}]\nin_stock_prices(items)\nassert items == [{"name": "pen", "price": 20, "stock": 1}]',
          hidden: true,
        },
      ],
      solution: "def in_stock_prices(products):\n    return {p['name']: p['price'] for p in products if p['stock'] > 0}\n",
      hints: [
        "What goes before the colon, what goes after it, and which items should be dropped?",
        "A dict comprehension looks like {key: value for item in items if condition}.",
        "For each product p: if p's stock is above 0, use p's name as the key and p's price as the value.",
        "return {p['name']: ... for p in products if ...}",
      ],
      explanation: "Key and value before the `for`, the filter after it. One line, and it reads like the task description.",
      approaches: [
        {
          name: "Dict comprehension with a filter",
          idea: "Build the dict in one expression: name as the key, price as the value, looping over the products and keeping only those whose stock is above 0.",
          cost: "O(n), one line, reads like the task",
        },
        {
          name: "Loop and fill a dict",
          idea: "Start with an empty dict. Loop over the products, and when a product's stock is above 0, set its name to its price in the dict.",
          cost: "Same speed, just more lines",
        },
        {
          name: "Filter first, then build",
          idea: "First make a list of only the in-stock products, then turn that list into a dict of name to price.",
          cost: "Two passes and an extra list; fine for small data",
        },
      ],
    },
    {
      id: "comp-modify-tags",
      skillId: compId,
      role: "modify",
      kind: "code",
      level: 2,
      prompt:
        "`clean_tags(tags)` lowercases every tag a user typed. Change it so it also strips spaces from each tag and drops tags that are empty after stripping. Example: `clean_tags([\" Python\", \"\", \"AI \", \"  \"])` returns `[\"python\", \"ai\"]`.",
      starter: "def clean_tags(tags):\n    return [t.lower() for t in tags]\n",
      entry: "clean_tags",
      tests: [
        { name: "Strips and drops blanks", code: 'assert clean_tags([" Python", "", "AI ", "  "]) == ["python", "ai"]', hidden: false },
        { name: "Empty list", code: "assert clean_tags([]) == []", hidden: true },
        { name: "Only blanks gives empty list", code: 'assert clean_tags(["", "   ", "\\t"]) == []', hidden: true },
        { name: "Keeps order and inner spaces", code: 'assert clean_tags(["Deep Learning ", "nlp"]) == ["deep learning", "nlp"]', hidden: true },
        {
          name: "Doesn't change the input",
          code: 'tags = [" A", "b"]\nclean_tags(tags)\nassert tags == [" A", "b"]',
          hidden: true,
        },
      ],
      solution: "def clean_tags(tags):\n    return [t.strip().lower() for t in tags if t.strip()]\n",
      hints: [
        "Two changes: one to what each tag becomes, one to which tags are kept. Which part of the comprehension handles each?",
        "In [expr for x in items if cond], expr changes each item and cond decides which items stay. An empty string counts as False.",
        "Make the expression strip and then lowercase the tag. Add a filter that keeps the tag only if it is non-empty after stripping.",
        "return [t.strip().lower() for t in tags if ...]",
      ],
      explanation:
        "The part before `for` transforms each tag; the `if` at the end filters. Testing `t.strip()` works because an empty string is falsy.",
    },
    {
      id: "comp-transfer-grid",
      skillId: compId,
      role: "transfer",
      kind: "code",
      level: 3,
      prompt:
        "A heat sensor grid is a list of rows, each a list of temperatures. Write `hot_cells(grid, limit)` that returns a list of `(row, col)` positions where the temperature is above `limit`, scanning row by row, left to right. Example: `hot_cells([[20, 41], [39, 45]], 40)` returns `[(0, 1), (1, 1)]`.",
      starter: "def hot_cells(grid, limit):\n    # your code here\n    pass\n",
      entry: "hot_cells",
      tests: [
        { name: "Example", code: "assert hot_cells([[20, 41], [39, 45]], 40) == [(0, 1), (1, 1)]", hidden: false },
        { name: "Empty grid", code: "assert hot_cells([], 30) == []", hidden: true },
        { name: "Equal to the limit is not hot", code: "assert hot_cells([[40, 40]], 40) == []", hidden: true },
        { name: "Rows can have different lengths", code: "assert hot_cells([[50], [10, 60, 70]], 45) == [(0, 0), (1, 1), (1, 2)]", hidden: true },
        { name: "Empty rows are fine", code: "assert hot_cells([[], [99]], 0) == [(1, 0)]", hidden: true },
      ],
      solution:
        "def hot_cells(grid, limit):\n    return [(r, c) for r, row in enumerate(grid) for c, temp in enumerate(row) if temp > limit]\n",
      hints: [
        "You need two loops, one over rows and one over the values in a row. How do you get each position number as well as the value?",
        "enumerate(items) gives (index, value) pairs. A comprehension can have two `for` parts, written in the same order as nested loops.",
        "For each row number r and row: for each column number c and temperature: if the temperature is above limit, keep the tuple (r, c).",
        "return [(r, c) for r, row in enumerate(grid) for c, temp in ... if ...]",
      ],
      approaches: [
        {
          name: "Nested comprehension with enumerate",
          idea: "Use two for parts in one list comprehension, outer over enumerate(grid) and inner over enumerate(row), with a filter on the temperature at the end.",
          cost: "O(cells), one line; read the fors left to right like nested loops",
        },
        {
          name: "Nested loops that append",
          idea: "Start with an empty list. Loop over the rows with enumerate, loop over each row with enumerate, and append (r, c) when the value is above the limit.",
          cost: "Same speed, easier to read when you are new to nested comprehensions",
        },
        {
          name: "Loop over index ranges",
          idea: "Loop r over range(len(grid)) and c over range(len(grid[r])), and look up grid[r][c] to compare with the limit.",
          cost: "Works, but indexing by hand is noisier than enumerate",
        },
      ],
      explanation:
        "Same comprehension idea, now with two `for` parts: transform each cell into its position and filter by the condition. The `for`s go in the same order as nested loops.",
    },
    {
      id: "comp-explain-loop",
      skillId: compId,
      role: "explain",
      kind: "explain",
      level: 2,
      prompt: "In one or two sentences: when should you write a plain `for` loop instead of a comprehension?",
      rubric: [
        ["several steps", "many steps", "multiple steps", "more than one step", "complex", "complicated", "hard to read", "readable", "readability", "clearer", "nested", "long"],
        ["print", "try", "except", "side effect", "error handling", "debug", "update", "change something", "not building", "doesn't build", "no new list"],
        ["new list", "build a list", "building a list", "making a list", "make a list", "one line", "only for building", "transform", "filter"],
      ],
      need: 2,
      sample:
        "A comprehension is only for building a new list by filtering or changing items. If the loop has several steps, prints, or needs try/except, a plain loop is easier to read and debug.",
      explanation: "Comprehensions are for building a collection. Anything with side effects or many steps reads better as a loop.",
    },
    {
      id: "comp-check-any",
      skillId: compId,
      role: "check",
      kind: "mcq",
      level: 2,
      mistakeTag: "truthiness",
      prompt: "What does this print?",
      code: 'orders = [{"paid": True}, {"paid": False}, {"paid": True}]\nprint(any(o["paid"] for o in orders), all(o["paid"] for o in orders))',
      options: ["True True", "False False", "True False", "False True"],
      answer: 2,
      explanation: "At least one order is paid, so any gives True. Not every order is paid, so all gives False.",
    },
    {
      id: "comp-check-domains",
      skillId: compId,
      role: "check",
      kind: "code",
      level: 2,
      prompt:
        "Write `unique_domains(emails)` that returns a sorted list of the distinct email domains, in lowercase. `unique_domains(['a@Gmail.com', 'b@gmail.com', 'c@college.edu'])` is `['college.edu', 'gmail.com']`.",
      starter: "def unique_domains(emails):\n    pass\n",
      entry: "unique_domains",
      tests: [
        {
          name: "Example",
          code: 'assert unique_domains(["a@Gmail.com", "b@gmail.com", "c@college.edu"]) == ["college.edu", "gmail.com"]',
          hidden: false,
        },
        { name: "Empty list", code: "assert unique_domains([]) == []", hidden: true },
        { name: "One email", code: 'assert unique_domains(["x@Work.IO"]) == ["work.io"]', hidden: true },
        { name: "Returns a list", code: 'assert isinstance(unique_domains(["a@b.com"]), list)', hidden: true },
      ],
      solution: "def unique_domains(emails):\n    return sorted({e.split('@')[1].lower() for e in emails})\n",
      explanation: "A set comprehension drops duplicates, and sorted turns the set into a sorted list.",
    },
    {
      id: "comp-check-best",
      skillId: compId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "empty-input",
      prompt:
        "Write `best_student(scores)` where `scores` is a dict of name to score. Return the name with the highest score, or `None` if the dict is empty. `best_student({'asha': 82, 'ben': 91})` is `'ben'`.",
      starter: "def best_student(scores):\n    pass\n",
      entry: "best_student",
      tests: [
        { name: "Example", code: 'assert best_student({"asha": 82, "ben": 91, "li": 77}) == "ben"', hidden: false },
        { name: "Empty dict", code: "assert best_student({}) is None", hidden: true },
        { name: "Negative scores", code: 'assert best_student({"a": -5, "b": -2}) == "b"', hidden: true },
        { name: "Single student", code: 'assert best_student({"zoe": 0}) == "zoe"', hidden: true },
      ],
      solution:
        "def best_student(scores):\n    if not scores:\n        return None\n    return max(scores, key=lambda name: scores[name])\n",
      explanation: "max over a dict loops over its keys. key= tells it to compare each name's score instead of the names themselves.",
    },
    {
      id: "comp-check-total",
      skillId: compId,
      role: "check",
      kind: "code",
      level: 1,
      prompt:
        "Write `total_paid(orders)` that returns the sum of `amount` for orders whose `status` is `'paid'`. Use `sum` with a generator expression.",
      starter: "def total_paid(orders):\n    pass\n",
      entry: "total_paid",
      tests: [
        {
          name: "Example",
          code: 'orders = [{"amount": 250, "status": "paid"}, {"amount": 90, "status": "refunded"}, {"amount": 40, "status": "paid"}]\nassert total_paid(orders) == 290',
          hidden: false,
        },
        { name: "No orders", code: "assert total_paid([]) == 0", hidden: true },
        { name: "Nothing paid", code: 'assert total_paid([{"amount": 10, "status": "pending"}]) == 0', hidden: true },
      ],
      solution: "def total_paid(orders):\n    return sum(o['amount'] for o in orders if o['status'] == 'paid')\n",
      explanation: "sum(... for ... if ...) filters and adds in one pass, and gives 0 when nothing matches.",
    },
  ],
};

/* ------------------------------------------------------------------ */
/* py-classes                                                          */
/* ------------------------------------------------------------------ */

const classesId = "py-classes";

const classesPack: SkillPack = {
  skill: {
    id: classesId,
    path: PATH,
    order: 12,
    title: "Classes: keep data and the actions on it together",
    outcome: "Write a small class with __init__, methods and __repr__, and avoid the shared class-attribute trap.",
    prerequisites: ["py-functions", "py-dicts"],
    why: "Real codebases model users, orders and carts as classes, and frameworks like Django and PyTorch ask you to write or extend them. Interviews often open with 'design a BankAccount class' and then probe self, inheritance and class vs instance attributes.",
    analogy:
      "A class is a blank form template; each object is one filled-in copy. `self` means 'this particular copy'.",
    idea: `A **class** is a blueprint for objects that carry their own data and their own actions.

\`\`\`python
class Account:
    def __init__(self, owner):
        self.owner = owner
        self.balance = 0

    def deposit(self, amount):
        self.balance += amount
\`\`\`

\`acc = Account("asha")\` makes an **object** (also called an **instance**). Python calls **\`__init__\`** for you and passes the new object in as **\`self\`**. So \`self\` is the object itself, and \`self.balance = 0\` stores an **attribute** on that object.

A **method** is a function inside the class. \`acc.deposit(50)\` runs \`deposit\` with \`self\` set to \`acc\`. That is why every method's first parameter is \`self\`.

Why bother? A \`Cart\` keeps its items and the rules for them (add, remove, total) in one place, instead of passing a loose dict to ten different functions.

Two extras:
- **\`__repr__\`** returns the text Python shows for the object, in print and in the console. Great for debugging.
- **Inheritance**: \`class Savings(Account):\` gets every method of \`Account\`. If it has its own \`__init__\`, call **\`super().__init__(owner)\`** to run the parent's setup too.

The trap: a list written directly under \`class\` (not inside \`__init__\`) is a **class attribute**, shared by every object. Put per-object data on \`self\` inside \`__init__\`.`,
    trace: {
      title: "What self really is",
      code: "class Counter:\n    def __init__(self, start):\n        self.count = start\n    def add(self, n):\n        self.count += n\nc = Counter(5)\nc.add(2)",
      steps: [
        { line: 6, vars: { self: "a new, empty Counter object", start: "5" }, note: "Counter(5) makes a new object and calls __init__ with self set to it." },
        { line: 3, vars: { "self.count": "5" }, note: "self.count = start stores 5 on this object." },
        { line: 6, vars: { c: "the Counter object", "c.count": "5" }, note: "__init__ finishes. The name c now points at the object." },
        { line: 7, vars: { self: "same object as c", n: "2" }, note: "c.add(2) is really Counter.add(c, 2). self is c." },
        { line: 5, vars: { "c.count": "7" }, note: "self.count += n changes this object's own count." },
      ],
    },
    interview: [
      "`self` is the instance the method was called on; `obj.method(x)` is the same as `Class.method(obj, x)`.",
      "`__init__` initializes an object that already exists; `__new__` is what actually creates it.",
      "`__repr__` is for developers (unambiguous), `__str__` is for users; print falls back to `__repr__` if there's no `__str__`.",
      "Class attributes are shared by all instances; a mutable class attribute like a list is a classic bug.",
      "In a subclass, `super().__init__(...)` runs the parent's setup; forgetting it leaves attributes missing.",
      "Inheritance models 'is-a'; composition (an object holding another object) models 'has-a'.",
    ],
    minutes: 25,
  },
  items: [
    {
      id: "classes-hook",
      skillId: classesId,
      role: "hook",
      kind: "mcq",
      level: 2,
      placement: true,
      mistakeTag: "class-attribute-shared",
      prompt: "Guess before we explain anything. Two shoppers each get their own cart. What does this print?",
      code: 'class Cart:\n    items = []\n    def add(self, x):\n        self.items.append(x)\n\na = Cart()\nb = Cart()\na.add("milk")\nprint(b.items)',
      options: ["[]", "['milk']", "AttributeError", "None"],
      answer: 1,
      explanation:
        "items = [] sits directly under class, so it is one list shared by every Cart. Adding milk to a's cart puts it in b's too. Per-cart data belongs in __init__ as self.items = [].",
      optionFeedback: [
        "That's what most people expect, and what you'd get if items were created in __init__. Here it's shared.",
        "Right, and it surprises almost everyone. One list on the class, shared by all carts.",
        "self.items finds the list on the class, so no error. That's exactly the trap.",
        "items starts as [], not None, and append adds to it.",
      ],
    },
    {
      id: "classes-predict-self",
      skillId: classesId,
      role: "predict",
      kind: "mcq",
      level: 1,
      placement: true,
      prompt: "What does this print?",
      code: 'class Account:\n    def __init__(self, owner):\n        self.owner = owner\n        self.balance = 0\n\n    def deposit(self, amount):\n        self.balance += amount\n\na = Account("asha")\nb = Account("ben")\na.deposit(100)\nprint(a.balance, b.balance)',
      options: ["100 100", "0 0", "100 0", "Error: deposit was called with one argument but takes two"],
      answer: 2,
      explanation:
        "balance is set on self inside __init__, so each account has its own. a.deposit(100) passes a as self, so only a changes.",
    },
    {
      id: "classes-predict-repr",
      skillId: classesId,
      role: "predict",
      kind: "mcq",
      level: 1,
      prompt: "What does this print?",
      code: 'class Song:\n    def __init__(self, title):\n        self.title = title\n\n    def __repr__(self):\n        return "Song: " + self.title\n\nprint(Song("Kesariya"))',
      options: ["Kesariya", "<__main__.Song object at 0x7f3a...>", "None", "Song: Kesariya"],
      answer: 3,
      explanation:
        "print uses the text __repr__ returns. Without __repr__ you'd see the unhelpful <__main__.Song object at 0x...> line.",
    },
    {
      id: "classes-order-wallet",
      skillId: classesId,
      role: "order",
      kind: "order",
      level: 1,
      prompt: "Put the lines in order so a `Wallet` starts with a balance, and `pay` refuses (returns False) when there isn't enough money.",
      lines: [
        "class Wallet:",
        "    def __init__(self, balance):",
        "        self.balance = balance",
        "    def pay(self, amount):",
        "        if amount > self.balance:",
        "            return False",
        "        self.balance -= amount",
        "        return True",
      ],
      explanation: "__init__ stores the starting data on self. pay checks first, and only changes self.balance when the payment is allowed.",
    },
    {
      id: "classes-fix-self",
      skillId: classesId,
      role: "fix",
      kind: "code",
      level: 2,
      mistakeTag: "missing-self",
      prompt: "Adding a song to a `Playlist` crashes with `AttributeError: 'Playlist' object has no attribute 'songs'`. Fix the class.",
      starter:
        "class Playlist:\n    def __init__(self, name):\n        self.name = name\n        songs = []\n\n    def add(self, song):\n        self.songs.append(song)\n\n    def count(self):\n        return len(self.songs)\n",
      entry: "Playlist",
      tests: [
        { name: "Add one song", code: 'p = Playlist("gym")\np.add("Believer")\nassert p.count() == 1', hidden: false },
        { name: "New playlist is empty", code: 'assert Playlist("new").count() == 0', hidden: true },
        {
          name: "Two playlists don't share songs",
          code: 'a = Playlist("gym")\nb = Playlist("study")\na.add("x")\nassert b.count() == 0',
          hidden: true,
        },
      ],
      solution:
        "class Playlist:\n    def __init__(self, name):\n        self.name = name\n        self.songs = []\n\n    def add(self, song):\n        self.songs.append(song)\n\n    def count(self):\n        return len(self.songs)\n",
      hints: [
        "Inside __init__, where does `songs = []` actually go: onto the object, or somewhere else?",
        "A plain name inside a method is a local variable. It disappears when the method ends. Only `self.something` is stored on the object.",
        "Store the empty list on the object in __init__, the same way name is stored.",
        "self.name = name\n... = []",
      ],
      explanation:
        "`songs = []` made a local variable that vanished when __init__ ended. `self.songs = []` stores a new list on each playlist.",
    },
    {
      id: "classes-ai-review",
      skillId: classesId,
      role: "ai_review",
      kind: "mcq",
      level: 2,
      mistakeTag: "missing-super-init",
      prompt: "An AI assistant added a savings account type to a banking app. The first deposit crashes. Why?",
      code: 'class Account:\n    def __init__(self, owner):\n        self.owner = owner\n        self.balance = 0\n\n    def deposit(self, amount):\n        self.balance += amount\n\nclass SavingsAccount(Account):\n    def __init__(self, owner, rate):\n        self.rate = rate\n\ns = SavingsAccount("asha", 0.04)\ns.deposit(1000)',
      options: [
        "SavingsAccount's own __init__ replaced the parent's, so balance was never set. It needs super().__init__(owner).",
        "deposit isn't inherited because SavingsAccount doesn't define it.",
        "It doesn't crash. Inheritance runs both __init__ methods automatically.",
        "SavingsAccount('asha', 0.04) passes too many arguments to Account.",
      ],
      answer: 0,
      explanation:
        "Defining __init__ in the child replaces the parent's. Without super().__init__(owner), self.owner and self.balance never get set, so self.balance += amount raises AttributeError.",
      optionFeedback: [
        "Right. Call super().__init__(owner) first, then set self.rate.",
        "Methods are inherited. deposit is found on Account. The problem is the missing balance.",
        "Python runs only the child's __init__. The parent's runs only if you call it with super().",
        "The child's __init__ takes owner and rate, so the call is fine. The problem is inside that __init__.",
      ],
    },
    {
      id: "classes-write-bank",
      skillId: classesId,
      role: "write",
      kind: "code",
      level: 2,
      prompt:
        "Write a `BankAccount` class. `BankAccount('asha')` starts with `owner` set and `balance` 0. `deposit(amount)` adds money but ignores amounts of 0 or less. `withdraw(amount)` subtracts and returns True if there's enough money, otherwise changes nothing and returns False. `repr(acc)` should look like `BankAccount(asha, 300)`.",
      starter:
        "class BankAccount:\n    def __init__(self, owner):\n        pass\n\n    def deposit(self, amount):\n        pass\n\n    def withdraw(self, amount):\n        pass\n\n    def __repr__(self):\n        pass\n",
      entry: "BankAccount",
      tests: [
        { name: "Starts at 0 and deposits", code: 'a = BankAccount("asha")\nassert a.owner == "asha"\nassert a.balance == 0\na.deposit(500)\nassert a.balance == 500', hidden: false },
        {
          name: "Withdraw with and without enough money",
          code: 'a = BankAccount("asha")\na.deposit(500)\nassert a.withdraw(200) is True\nassert a.balance == 300\nassert a.withdraw(1000) is False\nassert a.balance == 300',
          hidden: false,
        },
        { name: "repr shows owner and balance", code: 'a = BankAccount("asha")\na.deposit(300)\nassert repr(a) == "BankAccount(asha, 300)"', hidden: true },
        { name: "Ignores zero and negative deposits", code: 'a = BankAccount("li")\na.deposit(0)\na.deposit(-50)\nassert a.balance == 0', hidden: true },
        { name: "Two accounts are separate", code: 'a = BankAccount("a")\nb = BankAccount("b")\na.deposit(10)\nassert b.balance == 0', hidden: true },
        { name: "Withdrawing the exact balance works", code: 'a = BankAccount("z")\na.deposit(50)\nassert a.withdraw(50) is True\nassert a.balance == 0', hidden: true },
      ],
      solution:
        'class BankAccount:\n    def __init__(self, owner):\n        self.owner = owner\n        self.balance = 0\n\n    def deposit(self, amount):\n        if amount > 0:\n            self.balance += amount\n\n    def withdraw(self, amount):\n        if amount > self.balance:\n            return False\n        self.balance -= amount\n        return True\n\n    def __repr__(self):\n        return f"BankAccount({self.owner}, {self.balance})"\n',
      hints: [
        "What two pieces of data does every account need to remember, and where should they be stored?",
        "Data goes on self inside __init__. Methods read and change self.balance. __repr__ must return a string, not print one.",
        "__init__: save owner, set balance to 0. deposit: only add if amount > 0. withdraw: if amount is more than balance return False, else subtract and return True. __repr__: build the text from owner and balance.",
        "def __init__(self, owner):\n    self.owner = owner\n    self.balance = 0\n\ndef withdraw(self, amount):\n    if amount > self.balance:\n        ...",
      ],
      explanation:
        "Each method reads and changes the object's own data through self. The rules (no negative deposits, no overdraft) live inside the class, so no caller can skip them by accident.",
      approaches: [
        {
          name: "Check first, then change",
          idea: "In each method, test the rule before touching self.balance: deposit adds only when the amount is above 0, and withdraw returns False straight away if the amount is more than the balance, otherwise subtracts and returns True.",
          cost: "O(1) per call; the object is never in a wrong state",
        },
        {
          name: "Change, then undo if wrong",
          idea: "In withdraw, subtract first. If the balance went below 0, add the amount back and return False; otherwise return True.",
          cost: "Works, but the balance is briefly wrong in between",
        },
      ],
    },
    {
      id: "classes-modify-thermostat",
      skillId: classesId,
      role: "modify",
      kind: "code",
      level: 2,
      mistakeTag: "boundary-condition",
      prompt:
        "`Thermostat` stores whatever target you give it. Change `set_target` so the target always stays between 16 and 30: anything lower becomes 16, anything higher becomes 30. It should also return the target it actually stored. Example: `t.set_target(35)` returns `30`, and then `t.target` is `30`.",
      starter:
        "class Thermostat:\n    def __init__(self):\n        self.target = 24\n\n    def set_target(self, temp):\n        self.target = temp\n",
      entry: "Thermostat",
      tests: [
        { name: "Too high is capped at 30", code: "t = Thermostat()\nassert t.set_target(35) == 30\nassert t.target == 30", hidden: false },
        { name: "Too low is raised to 16", code: "t = Thermostat()\nassert t.set_target(5) == 16\nassert t.target == 16", hidden: true },
        { name: "In-range values are kept", code: "t = Thermostat()\nassert t.set_target(22) == 22\nassert t.target == 22", hidden: true },
        { name: "The edges 16 and 30 are allowed", code: "t = Thermostat()\nassert t.set_target(16) == 16\nassert t.set_target(30) == 30", hidden: true },
        { name: "Two thermostats are separate", code: "a = Thermostat()\nb = Thermostat()\na.set_target(18)\nassert b.target == 24", hidden: true },
      ],
      solution:
        "class Thermostat:\n    def __init__(self):\n        self.target = 24\n\n    def set_target(self, temp):\n        if temp < 16:\n            temp = 16\n        elif temp > 30:\n            temp = 30\n        self.target = temp\n        return self.target\n",
      hints: [
        "Where should the 16-to-30 rule live so that no caller can forget it?",
        "A method can fix up its input before saving it on self, and `return` sends a value back to the caller.",
        "If temp is below 16, use 16. If it is above 30, use 30. Save it on self.target, then return self.target.",
        "def set_target(self, temp):\n    if temp < 16:\n        temp = 16\n    ...\n    self.target = temp\n    return ...",
      ],
      explanation:
        "The class guards its own data: every path that sets the target goes through the same check. `max(16, min(30, temp))` is a one-line way to write the same clamp.",
    },
    {
      id: "classes-transfer-parking",
      skillId: classesId,
      role: "transfer",
      kind: "code",
      level: 3,
      prompt:
        "Write a `ParkingLot` class. `ParkingLot(2)` has 2 spaces. `park(plate)` returns True and parks the car if there's a free space and that plate isn't already parked; otherwise it changes nothing and returns False. `leave(plate)` returns True if the car was parked and removes it, else False. `free_spaces()` returns how many spaces are empty.",
      starter: "class ParkingLot:\n    # your code here\n    pass\n",
      entry: "ParkingLot",
      tests: [
        {
          name: "Fills up and refuses the next car",
          code: 'lot = ParkingLot(2)\nassert lot.park("DL1") is True\nassert lot.park("HR2") is True\nassert lot.park("UP3") is False\nassert lot.free_spaces() == 0',
          hidden: false,
        },
        { name: "Leaving frees a space", code: 'lot = ParkingLot(1)\nlot.park("DL1")\nassert lot.leave("DL1") is True\nassert lot.free_spaces() == 1\nassert lot.park("HR2") is True', hidden: true },
        { name: "Leaving a car that isn't there", code: 'lot = ParkingLot(3)\nassert lot.leave("XX9") is False\nassert lot.free_spaces() == 3', hidden: true },
        { name: "The same plate can't park twice", code: 'lot = ParkingLot(3)\nlot.park("DL1")\nassert lot.park("DL1") is False\nassert lot.free_spaces() == 2', hidden: true },
        { name: "A lot with 0 spaces", code: 'lot = ParkingLot(0)\nassert lot.park("DL1") is False\nassert lot.free_spaces() == 0', hidden: true },
        { name: "Two lots are separate", code: 'a = ParkingLot(1)\nb = ParkingLot(1)\na.park("DL1")\nassert b.free_spaces() == 1', hidden: true },
      ],
      solution:
        "class ParkingLot:\n    def __init__(self, capacity):\n        self.capacity = capacity\n        self.cars = set()\n\n    def park(self, plate):\n        if plate in self.cars or len(self.cars) >= self.capacity:\n            return False\n        self.cars.add(plate)\n        return True\n\n    def leave(self, plate):\n        if plate not in self.cars:\n            return False\n        self.cars.remove(plate)\n        return True\n\n    def free_spaces(self):\n        return self.capacity - len(self.cars)\n",
      hints: [
        "What does each lot need to remember, and where should that live so two lots don't share it?",
        "Store data on self in __init__. A set is good for 'is this plate here?' checks and has add() and remove().",
        "__init__: save capacity, make an empty set of plates. park: if the plate is already in or the lot is full, return False; else add and return True. leave: if not in, return False; else remove and return True. free_spaces: capacity minus how many are parked.",
        "def __init__(self, capacity):\n    self.capacity = capacity\n    self.cars = set()\n\ndef park(self, plate):\n    if plate in self.cars or ...:\n        return False",
      ],
      approaches: [
        {
          name: "A set of plates plus the capacity",
          idea: "Keep the capacity and a set of parked plates on self. Each method checks its rule against the set before changing it, and free spaces is the capacity minus the set's size.",
          cost: "O(1) for every method",
        },
        {
          name: "A list of plates",
          idea: "Same plan, but keep the plates in a list. Checking whether a plate is parked and removing it both scan the list.",
          cost: "Works, but those checks are O(n) in the number of parked cars",
        },
        {
          name: "Count spaces and keep a set",
          idea: "Store the number of free spaces directly and change it by one on every successful park or leave, alongside a set of plates for the duplicate check.",
          cost: "O(1), but two pieces of state must always be kept in step",
        },
      ],
      explanation:
        "Same idea as BankAccount in a new setting: the object keeps its own state on self, and each method checks the rule before it changes anything, so the lot can never go over capacity.",
    },
    {
      id: "classes-explain-self",
      skillId: classesId,
      role: "explain",
      kind: "explain",
      level: 1,
      prompt: "In one or two sentences: what is `self`, and why is it the first parameter of every method?",
      rubric: [
        ["the object", "the instance", "this object", "current object", "object itself", "specific object", "that object", "which object", "the account", "itself"],
        ["called on", "passed", "automatically", "python passes", "gets passed", "own data", "its data", "attributes", "access", "store", "change"],
      ],
      need: 2,
      sample:
        "self is the object the method was called on. Python passes it in automatically, so the method can read and change that object's own attributes, like self.balance.",
      explanation: "acc.deposit(50) becomes Account.deposit(acc, 50). self is how a method knows which object's data to use.",
    },
    {
      id: "classes-check-counter",
      skillId: classesId,
      role: "check",
      kind: "mcq",
      level: 2,
      prompt: "Here a class attribute is used on purpose, to number orders. What does this print?",
      code: "class Order:\n    count = 0\n    def __init__(self):\n        Order.count += 1\n        self.id = Order.count\n\na = Order()\nb = Order()\nprint(a.id, b.id, Order.count)",
      options: ["1 1 1", "2 2 2", "1 2 2", "0 1 2"],
      answer: 2,
      explanation:
        "Order.count is one shared number. Each new order bumps it and copies the current value into its own self.id. So a gets 1, b gets 2, and the shared count ends at 2.",
    },
    {
      id: "classes-check-inherit",
      skillId: classesId,
      role: "check",
      kind: "mcq",
      level: 2,
      prompt: "What does this print?",
      code: 'class Item:\n    def __init__(self, name, price):\n        self.name = name\n        self.price = price\n    def final_price(self):\n        return self.price\n\nclass SaleItem(Item):\n    def __init__(self, name, price, off):\n        super().__init__(name, price)\n        self.off = off\n    def final_price(self):\n        return self.price - self.off\n\nfor t in [Item("pen", 20), SaleItem("bag", 500, 100)]:\n    print(t.final_price())',
      options: ["20 then 400", "20 then 500", "AttributeError: 'SaleItem' object has no attribute 'price'", "400 then 400"],
      answer: 0,
      explanation:
        "super().__init__ sets name and price on the sale item. Each object uses its own class's final_price, so the bag returns 500 - 100.",
    },
    {
      id: "classes-check-team",
      skillId: classesId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "class-attribute-shared",
      prompt:
        "Write a `Team` class. `Team('blue')` stores `name` and starts with an empty `members` list. `add(player)` adds a player unless they're already on the team. `size()` returns how many members there are. Each team must have its own members.",
      starter: "class Team:\n    pass\n",
      entry: "Team",
      tests: [
        {
          name: "Add two players",
          code: 't = Team("blue")\nt.add("asha")\nt.add("ben")\nassert t.size() == 2\nassert t.members == ["asha", "ben"]',
          hidden: false,
        },
        { name: "Ignores duplicates", code: 't = Team("red")\nt.add("li")\nt.add("li")\nassert t.size() == 1', hidden: true },
        { name: "Teams don't share members", code: 'a = Team("a")\nb = Team("b")\na.add("x")\nassert b.members == []', hidden: true },
        { name: "Stores the name", code: 'assert Team("green").name == "green"', hidden: true },
      ],
      solution:
        "class Team:\n    def __init__(self, name):\n        self.name = name\n        self.members = []\n\n    def add(self, player):\n        if player not in self.members:\n            self.members.append(player)\n\n    def size(self):\n        return len(self.members)\n",
      explanation: "Creating self.members inside __init__ gives each team a fresh list, so teams never share players.",
    },
    {
      id: "classes-check-stack",
      skillId: classesId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "empty-input",
      prompt:
        "Write a `Stack` class (last in, first out). `push(x)` adds to the top. `pop()` removes and returns the top item, or returns `None` if the stack is empty. `peek()` returns the top item without removing it (or `None`). `size()` returns the count.",
      starter: "class Stack:\n    pass\n",
      entry: "Stack",
      tests: [
        { name: "Last in, first out", code: "s = Stack()\ns.push(1)\ns.push(2)\nassert s.pop() == 2\nassert s.pop() == 1", hidden: false },
        { name: "Pop on empty gives None", code: "assert Stack().pop() is None", hidden: true },
        { name: "Peek doesn't remove", code: 's = Stack()\ns.push("a")\nassert s.peek() == "a"\nassert s.size() == 1', hidden: true },
        { name: "Stacks are separate", code: "a = Stack()\nb = Stack()\na.push(1)\nassert b.size() == 0\nassert b.peek() is None", hidden: true },
      ],
      solution:
        "class Stack:\n    def __init__(self):\n        self.items = []\n\n    def push(self, x):\n        self.items.append(x)\n\n    def pop(self):\n        if not self.items:\n            return None\n        return self.items.pop()\n\n    def peek(self):\n        if not self.items:\n            return None\n        return self.items[-1]\n\n    def size(self):\n        return len(self.items)\n",
      explanation: "A list on self does the storage. The end of the list is the top, so append and pop are both fast.",
    },
  ],
};

/* ------------------------------------------------------------------ */
/* py-files-modules                                                    */
/* ------------------------------------------------------------------ */

const filesId = "py-files-modules";

const filesPack: SkillPack = {
  skill: {
    id: filesId,
    path: PATH,
    order: 13,
    title: "Files, JSON and modules: data outside your code",
    outcome: "Read and write text and JSON safely with `with`, and split code into modules you can import.",
    prerequisites: ["py-errors"],
    why: "Configs, logs, CSV exports and API responses all arrive as files or JSON text, so this is daily work. Interviewers ask why `with open` is preferred and what `if __name__ == \"__main__\":` does.",
    analogy:
      "`with open(...)` is like borrowing a library book with automatic return: whatever happens inside the block, the book goes back on the shelf when you leave.",
    idea: `To read a file, write **\`with open(path) as f:\`**. Inside the block, \`f\` is a **file object**. When the block ends, even because of an error, Python **closes the file** for you. A file left open can lose what you wrote or stay locked.

**Reading**: \`for line in f:\` gives one line at a time, and each line **still ends with \`"\\n"\`**. Call \`line.strip()\` before you compare or split it. \`f.read()\` gives the whole file as one string.

**Writing**: \`open(path, "w")\` **wipes** the file and starts fresh; \`"a"\` adds to the end. \`f.write(text)\` does not add a newline, so add \`"\\n"\` yourself.

**JSON** is the text format APIs and config files use. \`json.loads(text)\` turns JSON text into dicts and lists; \`json.dumps(data)\` turns them back into text. Bad JSON raises \`json.JSONDecodeError\`, a kind of \`ValueError\`.

**Modules**: every \`.py\` file is a module. \`import json\` lets you write \`json.loads\`; \`from json import loads\` lets you write \`loads\` directly.

Code under **\`if __name__ == "__main__":\`** runs only when you run that file directly, not when another file imports it. Put your "start here" code there.

Testing tip: \`io.StringIO("a\\nb\\n")\` acts like an open file made from a string. That's why functions here take a file object \`f\` instead of a path.`,
    trace: {
      title: "Reading lines from a file",
      code: 'import io\nf = io.StringIO("asha,90\\nben,75\\n")\nscores = {}\nfor line in f:\n    name, score = line.strip().split(",")\n    scores[name] = int(score)\nprint(scores)',
      steps: [
        { line: 2, vars: { f: "a file-like object" }, note: "StringIO acts like an open file holding two lines of text." },
        { line: 4, vars: { line: "'asha,90\\n'" }, note: "The first line comes with its newline still attached." },
        { line: 5, vars: { line: "'asha,90\\n'", name: "'asha'", score: "'90'" }, note: "strip() removes the \\n and split(',') cuts at the comma. score is still text." },
        { line: 6, vars: { scores: "{'asha': 90}" }, note: "int() turns '90' into the number 90." },
        { line: 6, vars: { line: "'ben,75\\n'", scores: "{'asha': 90, 'ben': 75}" }, note: "Same steps for the second line." },
        { line: 7, vars: { scores: "{'asha': 90, 'ben': 75}" }, out: "{'asha': 90, 'ben': 75}", note: "The loop stops at the end of the file." },
      ],
    },
    interview: [
      "`with open(...)` uses a context manager: the file is closed when the block exits, even if an exception is raised.",
      "Mode `'r'` (default) reads, `'w'` truncates then writes, `'a'` appends; pass `encoding='utf-8'` for text you share.",
      "Lines read from a file keep their trailing `\\n`; strip it before comparing.",
      "`json.loads`/`json.dumps` work with strings; `json.load`/`json.dump` work with file objects.",
      "JSON object keys are always strings: `json.loads(json.dumps({1: 'a'}))` gives `{'1': 'a'}`.",
      "`if __name__ == '__main__':` runs only when the file is executed directly, not when it is imported.",
    ],
    minutes: 25,
  },
  items: [
    {
      id: "files-hook",
      skillId: filesId,
      role: "hook",
      kind: "mcq",
      level: 1,
      placement: true,
      mistakeTag: "trailing-newline",
      prompt: "Guess before we explain anything. `fruits.txt` has two lines: `apple` and `banana`. What does this print?",
      code: 'with open("fruits.txt") as f:\n    for line in f:\n        print(line == "apple")',
      options: ["True, then False", "False, then False", "True, then True", "Error: the file was closed"],
      answer: 1,
      explanation:
        "Each line from a file keeps its newline, so the first line is 'apple\\n', which is not equal to 'apple'. Use line.strip() before comparing.",
      optionFeedback: [
        "That's what the file looks like, but the line Python gives you is 'apple\\n', with the newline still on it.",
        "Right. The invisible \\n at the end makes the comparison fail.",
        "Even 'banana\\n' isn't 'apple'. And the first line fails too, because of the newline.",
        "The loop is inside the with block, so the file is still open while it reads.",
      ],
    },
    {
      id: "files-predict-json",
      skillId: filesId,
      role: "predict",
      kind: "mcq",
      level: 1,
      placement: true,
      prompt: "What does this print?",
      code: 'import json\ntext = \'{"name": "asha", "scores": [90, 75]}\'\ndata = json.loads(text)\nprint(data["scores"][1])',
      options: ["75", "'[90, 75]'", "TypeError: string indices must be integers", "90"],
      answer: 0,
      explanation:
        "json.loads turns the text into a real dict with a real list inside. data['scores'] is [90, 75], and position 1 is 75.",
    },
    {
      id: "files-predict-keys",
      skillId: filesId,
      role: "predict",
      kind: "mcq",
      level: 3,
      mistakeTag: "type-conversion",
      prompt: "What does this print?",
      code: 'import json\ncounts = {1: "one", 2: "two"}\nback = json.loads(json.dumps(counts))\nprint(back == counts, list(back))',
      options: ["True [1, 2]", "True ['1', '2']", "False [1, 2]", "False ['1', '2']"],
      answer: 3,
      explanation:
        "JSON keys are always strings, so the int keys come back as '1' and '2'. The round trip doesn't give you the same dict.",
    },
    {
      id: "files-order-errors",
      skillId: filesId,
      role: "order",
      kind: "order",
      level: 1,
      prompt: "Put the lines in order so `count_errors` returns how many lines of a log file start with `ERROR`.",
      lines: [
        "def count_errors(path):",
        "    count = 0",
        "    with open(path) as f:",
        "        for line in f:",
        "            if line.startswith('ERROR'):",
        "                count += 1",
        "    return count",
      ],
      explanation: "The loop lives inside the with block, while the file is open. The return sits outside it, after the file is closed.",
    },
    {
      id: "files-fix-names",
      skillId: filesId,
      role: "fix",
      kind: "code",
      level: 2,
      mistakeTag: "trailing-newline",
      prompt:
        "`read_names(f)` reads one username per line from a file object and returns them as a list. Every name comes back with `\\n` stuck to it, and blank lines show up as names. Fix it so names are clean and blank lines are skipped.",
      starter: "def read_names(f):\n    names = []\n    for line in f:\n        names.append(line)\n    return names\n",
      entry: "read_names",
      tests: [
        { name: "Two names", code: String.raw`import io
assert read_names(io.StringIO("asha\nben\n")) == ["asha", "ben"]`, hidden: false },
        { name: "Last line without a newline", code: String.raw`import io
assert read_names(io.StringIO("asha\nben")) == ["asha", "ben"]`, hidden: false },
        { name: "Skips blank lines", code: String.raw`import io
assert read_names(io.StringIO("asha\n\n   \nben\n")) == ["asha", "ben"]`, hidden: true },
        { name: "Strips spaces around names", code: String.raw`import io
assert read_names(io.StringIO("  li  \n")) == ["li"]`, hidden: true },
        { name: "Empty file", code: 'import io\nassert read_names(io.StringIO("")) == []', hidden: true },
      ],
      solution:
        "def read_names(f):\n    names = []\n    for line in f:\n        name = line.strip()\n        if name:\n            names.append(name)\n    return names\n",
      hints: [
        "What invisible character is at the end of every line you read from a file?",
        "strip() removes spaces and newlines from both ends. An empty string is falsy, so `if name:` skips it.",
        "For each line: strip it. If anything is left, add it to the list. Return the list.",
        "for line in f:\n    name = line.strip()\n    ...",
      ],
      explanation: "strip() cleans the newline and spaces, and the `if name:` check drops lines that were blank.",
    },
    {
      id: "files-ai-review",
      skillId: filesId,
      role: "ai_review",
      kind: "mcq",
      level: 2,
      prompt:
        "An AI assistant wrote this to add each new order to `orders.log` while keeping the old ones. After a day of orders, the file has one line. Why?",
      code: 'def log_order(order_id, total):\n    with open("orders.log", "w") as f:\n        f.write(f"{order_id},{total}")',
      options: [
        "The with block closes the file before the text is saved.",
        "It crashes the first time because orders.log doesn't exist yet.",
        "Mode 'w' wipes the file on every call, so only the last order survives. Use 'a', and add '\\n' so lines don't run together.",
        "f.write only saves text if you also call print().",
      ],
      answer: 2,
      explanation:
        "'w' truncates the file each time it opens. 'a' appends. f.write also adds no newline, so even with 'a' the orders would run into one line without '\\n'.",
      optionFeedback: [
        "with closes the file after the write, and closing is what makes sure the text is saved.",
        "'w' and 'a' both create the file if it's missing. No crash here.",
        "Right. Two bugs: the mode wipes old data, and the missing \\n would glue lines together.",
        "write saves the text by itself. print only shows text on the screen.",
      ],
    },
    {
      id: "files-write-settings",
      skillId: filesId,
      role: "write",
      kind: "code",
      level: 2,
      mistakeTag: "alias-vs-copy",
      prompt:
        "Write `load_settings(text, defaults)`. `text` is JSON from a user's config file, like `'{\"theme\": \"dark\"}'`. Return a new dict that starts from `defaults` and is overwritten by the user's values. If the text isn't valid JSON, return a copy of `defaults`. Never change `defaults` itself.",
      starter: "import json\n\ndef load_settings(text, defaults):\n    # your code here\n    pass\n",
      entry: "load_settings",
      tests: [
        {
          name: "User values win",
          code: 'd = {"theme": "light", "size": 12}\nassert load_settings(\'{"theme": "dark"}\', d) == {"theme": "dark", "size": 12}',
          hidden: false,
        },
        {
          name: "Broken JSON falls back to defaults",
          code: 'd = {"theme": "light"}\nassert load_settings("{theme: dark", d) == {"theme": "light"}',
          hidden: false,
        },
        {
          name: "Defaults are never changed",
          code: 'd = {"theme": "light", "size": 12}\nload_settings(\'{"size": 16}\', d)\nassert d == {"theme": "light", "size": 12}',
          hidden: true,
        },
        { name: "Empty text falls back", code: 'd = {"a": 1}\nassert load_settings("", d) == {"a": 1}', hidden: true },
        { name: "Returns a new dict even on bad JSON", code: 'd = {"a": 1}\nassert load_settings("oops", d) is not d', hidden: true },
      ],
      solution:
        "import json\n\ndef load_settings(text, defaults):\n    settings = defaults.copy()\n    try:\n        user = json.loads(text)\n    except json.JSONDecodeError:\n        return settings\n    for key in user:\n        settings[key] = user[key]\n    return settings\n",
      hints: [
        "What should happen first, so that nothing you do later can touch the caller's defaults?",
        "dict.copy() gives a separate dict. json.loads raises json.JSONDecodeError (a kind of ValueError) on bad text.",
        "Copy defaults. Try json.loads on the text; if it fails, return the copy. Otherwise put each user key and value into the copy, then return it.",
        "settings = defaults.copy()\ntry:\n    user = json.loads(text)\nexcept ...:\n    return settings",
      ],
      explanation:
        "Copy first, then change the copy, so the defaults stay safe. Catching only JSONDecodeError means a broken config falls back cleanly while real bugs still surface.",
      approaches: [
        {
          name: "Copy, parse, then update the copy",
          idea: "Make a copy of defaults first. Try json.loads on the text and return the copy if it raises JSONDecodeError. Otherwise write each user key and value into the copy and return it.",
          cost: "O(number of keys); defaults are never touched",
        },
        {
          name: "Merge with dict unpacking",
          idea: "Try json.loads; on JSONDecodeError return dict(defaults). Otherwise build a new dict that unpacks defaults first and the user's dict second, so the user's values win.",
          cost: "Shortest; builds a fresh dict either way",
        },
      ],
    },
    {
      id: "files-modify-config",
      skillId: filesId,
      role: "modify",
      kind: "code",
      level: 2,
      prompt:
        "`load_config(text)` parses JSON and returns `{}` if the text is broken. But a config file that holds valid JSON like `[1, 2]` comes back as a list, and later code crashes on it. Change it so it also returns `{}` when the parsed value isn't a dict. Example: `load_config(\"[1, 2]\")` returns `{}`.",
      starter:
        "import json\n\ndef load_config(text):\n    try:\n        return json.loads(text)\n    except json.JSONDecodeError:\n        return {}\n",
      entry: "load_config",
      tests: [
        { name: "A JSON object comes back as a dict", code: "assert load_config('{\"debug\": true}') == {\"debug\": True}", hidden: false },
        { name: "A JSON list gives {}", code: 'assert load_config("[1, 2]") == {}', hidden: false },
        { name: "Broken JSON gives {}", code: 'assert load_config("{oops") == {}', hidden: true },
        { name: "Other JSON values give {}", code: "assert load_config('\"text\"') == {}\nassert load_config(\"null\") == {}\nassert load_config(\"42\") == {}", hidden: true },
        { name: "An empty object is fine", code: 'assert load_config("{}") == {}', hidden: true },
      ],
      solution:
        "import json\n\ndef load_config(text):\n    try:\n        data = json.loads(text)\n    except json.JSONDecodeError:\n        return {}\n    if not isinstance(data, dict):\n        return {}\n    return data\n",
      hints: [
        "json.loads can return a dict, a list, a string, a number, True/False or None. How do you check which one you got?",
        "isinstance(value, dict) is True only for dicts.",
        "Save the parsed value in a variable instead of returning it straight away. If it isn't a dict, return {}. Otherwise return it.",
        "try:\n    data = json.loads(text)\nexcept json.JSONDecodeError:\n    return {}\nif not isinstance(...):\n    return {}",
      ],
      explanation:
        "Valid JSON is not the same as the shape you expect. Checking the type right after parsing stops a surprise list or null from crashing code far away.",
    },
    {
      id: "files-transfer-env",
      skillId: filesId,
      role: "transfer",
      kind: "code",
      level: 3,
      prompt:
        "Write `parse_env(f)` that reads a `.env` style file object, one `KEY=value` per line. Strip spaces around keys and values, skip blank lines and lines starting with `#`, and split only on the first `=` (values may contain `=`). A later line with the same key wins. If a non-blank, non-comment line has no `=`, raise `ValueError`. Return a dict of strings.",
      starter: "def parse_env(f):\n    # your code here\n    pass\n",
      entry: "parse_env",
      tests: [
        {
          name: "Example",
          code: String.raw`import io
assert parse_env(io.StringIO("DEBUG=true\nPORT = 8000\n")) == {"DEBUG": "true", "PORT": "8000"}`,
          hidden: false,
        },
        { name: "Empty file", code: 'import io\nassert parse_env(io.StringIO("")) == {}', hidden: true },
        {
          name: "Skips blanks and comments",
          code: String.raw`import io
assert parse_env(io.StringIO("# settings\n\n  # indented comment\nMODE=dev\n")) == {"MODE": "dev"}`,
          hidden: true,
        },
        {
          name: "Values can contain =",
          code: String.raw`import io
assert parse_env(io.StringIO("URL=https://x.test/?a=1\n")) == {"URL": "https://x.test/?a=1"}`,
          hidden: true,
        },
        {
          name: "The last value wins",
          code: String.raw`import io
assert parse_env(io.StringIO("MODE=dev\nMODE=prod")) == {"MODE": "prod"}`,
          hidden: true,
        },
        {
          name: "A line without = raises ValueError",
          code: String.raw`import io
try:
    parse_env(io.StringIO("MODE=dev\nbroken line\n"))
    raised = False
except ValueError:
    raised = True
assert raised`,
          hidden: true,
        },
      ],
      solution:
        'def parse_env(f):\n    settings = {}\n    for number, line in enumerate(f, start=1):\n        line = line.strip()\n        if not line or line.startswith("#"):\n            continue\n        if "=" not in line:\n            raise ValueError(f"line {number}: expected KEY=value")\n        key, value = line.split("=", 1)\n        settings[key.strip()] = value.strip()\n    return settings\n',
      hints: [
        "A file object can be looped over line by line. What should happen to each line before you decide whether to keep it?",
        "line.strip() removes spaces and the newline. line.split('=', 1) splits only on the first '='. An empty string counts as False.",
        "Start an empty dict. For each line: strip it; skip it if empty or it starts with '#'; raise ValueError if it has no '='; otherwise split once on '=', strip both parts and store them.",
        "for line in f:\n    line = line.strip()\n    if not line or line.startswith('#'):\n        continue\n    if '=' not in line:\n        raise ValueError(...)\n    key, value = ...",
      ],
      approaches: [
        {
          name: "Loop over lines, split once",
          idea: "Loop over the file object, strip each line, skip blanks and comments, raise if there is no equals sign, then split on the first equals sign only and store the stripped key and value.",
          cost: "O(lines); reads one line at a time, so big files are fine",
        },
        {
          name: "Use str.partition",
          idea: "Same loop, but partition each line on the equals sign. It always gives three parts, and the middle one is empty when the sign is missing, which is your cue to raise.",
          cost: "Same speed; no need for a separate 'is = in the line' check",
        },
        {
          name: "Read everything, then split into lines",
          idea: "Read the whole file into one string, split it into lines, and run the same per-line rules on that list.",
          cost: "Simple, but holds the whole file in memory at once",
        },
      ],
      explanation:
        "Same file skills as before, with a new format: loop over the file object, clean each line, skip what doesn't count, and fail loudly on a line you can't understand.",
    },
    {
      id: "files-explain-with",
      skillId: filesId,
      role: "explain",
      kind: "explain",
      level: 1,
      prompt: "In one or two sentences: why use `with open(...) as f:` instead of `f = open(...)`?",
      rubric: [
        ["close", "closes", "closed", "closing"],
        ["automatic", "automatically", "even if", "error", "exception", "crash", "forget", "always", "for you", "end of the block", "block ends", "leave the block", "leaves the block"],
      ],
      need: 2,
      sample:
        "with closes the file automatically when the block ends, even if an error happens inside it. With a plain open you have to remember to close it yourself.",
      explanation: "with guarantees the file is closed, which saves your writes and frees the file, no matter how the block ends.",
    },
    {
      id: "files-check-main",
      skillId: filesId,
      role: "check",
      kind: "mcq",
      level: 2,
      prompt: "You run `python app.py`. What gets printed, in order?",
      code: '# prices.py\ndef with_gst(amount):\n    return round(amount * 1.18, 2)\n\nprint("testing:", with_gst(100))\n\nif __name__ == "__main__":\n    print("main:", with_gst(200))\n\n# app.py\nfrom prices import with_gst\nprint(with_gst(50))',
      options: [
        "59.0",
        "testing: 118.0, then main: 236.0, then 59.0",
        "ImportError, because prices.py runs code when imported",
        "testing: 118.0, then 59.0",
      ],
      answer: 3,
      explanation:
        "Importing a module runs its top-level code, so the testing line prints. Inside prices.py, __name__ is 'prices', not '__main__', so the main block is skipped.",
    },
    {
      id: "files-check-scores",
      skillId: filesId,
      role: "check",
      kind: "code",
      level: 2,
      mistakeTag: "trailing-newline",
      prompt:
        "Write `load_scores(f)` that reads a CSV file object. The first line is a header (`name,score`) and must be skipped. Every other non-blank line is `name,score`. Return a dict of name to int score.",
      starter: "def load_scores(f):\n    pass\n",
      entry: "load_scores",
      tests: [
        {
          name: "Example",
          code: String.raw`import io
assert load_scores(io.StringIO("name,score\nasha,90\nben,75\n")) == {"asha": 90, "ben": 75}`,
          hidden: false,
        },
        { name: "Only a header", code: String.raw`import io
assert load_scores(io.StringIO("name,score\n")) == {}`, hidden: true },
        { name: "Empty file", code: 'import io\nassert load_scores(io.StringIO("")) == {}', hidden: true },
        { name: "Blank lines are skipped", code: String.raw`import io
assert load_scores(io.StringIO("name,score\n\nli,60\n\n")) == {"li": 60}`, hidden: true },
        {
          name: "Works with a real file",
          code: String.raw`import os, tempfile
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "scores.csv")
    with open(path, "w") as out:
        out.write("name,score\nzoe,88\n")
    with open(path) as f:
        assert load_scores(f) == {"zoe": 88}`,
          hidden: true,
        },
      ],
      solution:
        "def load_scores(f):\n    scores = {}\n    first = True\n    for line in f:\n        if first:\n            first = False\n            continue\n        line = line.strip()\n        if not line:\n            continue\n        name, score = line.split(',')\n        scores[name] = int(score)\n    return scores\n",
      explanation: "Skip the header once, strip each line, skip blanks, then split and convert. The same code works on a real file or a StringIO.",
    },
    {
      id: "files-check-status",
      skillId: filesId,
      role: "check",
      kind: "code",
      level: 2,
      prompt:
        "Orders are exported as JSON Lines: one JSON object per line. Write `count_by_status(text)` that returns a dict of status to how many orders have it. Skip blank lines.",
      starter: "import json\n\ndef count_by_status(text):\n    pass\n",
      entry: "count_by_status",
      tests: [
        {
          name: "Example",
          code: String.raw`text = '{"id": 1, "status": "paid"}\n{"id": 2, "status": "refunded"}\n{"id": 3, "status": "paid"}\n'
assert count_by_status(text) == {"paid": 2, "refunded": 1}`,
          hidden: false,
        },
        { name: "Empty text", code: 'assert count_by_status("") == {}', hidden: true },
        {
          name: "Blank lines in the middle",
          code: String.raw`text = '{"id": 1, "status": "pending"}\n\n{"id": 2, "status": "pending"}'
assert count_by_status(text) == {"pending": 2}`,
          hidden: true,
        },
      ],
      solution:
        "import json\n\ndef count_by_status(text):\n    counts = {}\n    for line in text.split('\\n'):\n        if line.strip() == '':\n            continue\n        order = json.loads(line)\n        status = order['status']\n        counts[status] = counts.get(status, 0) + 1\n    return counts\n",
      explanation: "Split into lines, parse each non-blank line with json.loads, and count with dict.get(status, 0) + 1.",
    },
    {
      id: "files-check-report",
      skillId: filesId,
      role: "check",
      kind: "code",
      level: 2,
      prompt:
        "Write `write_report(f, totals)` that writes one line per name to the file object `f`, sorted by name, like `asha: 120`. Every line ends with a newline. `totals` is a dict of name to total.",
      starter: "def write_report(f, totals):\n    pass\n",
      entry: "write_report",
      tests: [
        {
          name: "Sorted lines with newlines",
          code: String.raw`import io
buf = io.StringIO()
write_report(buf, {"ben": 300, "asha": 120})
assert buf.getvalue() == "asha: 120\nben: 300\n"`,
          hidden: false,
        },
        { name: "Nothing to write", code: 'import io\nbuf = io.StringIO()\nwrite_report(buf, {})\nassert buf.getvalue() == ""', hidden: true },
        {
          name: "Works with a real file",
          code: String.raw`import os, tempfile
with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "report.txt")
    with open(path, "w") as out:
        write_report(out, {"li": 5})
    with open(path) as f:
        assert f.read() == "li: 5\n"`,
          hidden: true,
        },
        {
          name: "Doesn't change totals",
          code: 'import io\nt = {"b": 1, "a": 2}\nwrite_report(io.StringIO(), t)\nassert t == {"b": 1, "a": 2}',
          hidden: true,
        },
      ],
      solution: "def write_report(f, totals):\n    for name in sorted(totals):\n        f.write(f'{name}: {totals[name]}\\n')\n",
      explanation: "sorted(totals) gives the names in order. f.write adds no newline by itself, so put '\\n' at the end of each line.",
    },
  ],
};

export const packs: SkillPack[] = [errorsPack, comprehensionsPack, classesPack, filesPack];

from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "basics-variables": {
        "hook": hook(
            picture="A variable is a name tag tied to a suitcase at the airport, not the suitcase itself. Two tags can hang on one bag: open it through either tag and you see the same clothes. Moving a tag to another bag changes nothing inside the first one.",
            remember="Assignment moves a name tag. It never copies the object.",
        ),
        "checks": [
            scenario(
                "In a clinic booking app, the code does `today = default_slots` and then `today.remove(\"10:00\")` when a patient books. Next morning the 10:00 slot is missing from every new day too. What's the cause?",
                ["`remove` deletes the value from every list in the program that contains it",
                 "`today` and `default_slots` are two names for one list; copy it with `default_slots.copy()`",
                 "Lists can't be shared between days, so Python merged them",
                 "The bug is in how tomorrow's date is computed, not in this line"], 1,
                "Assignment never copies. Removing through `today` changes the one shared list, so the template loses the slot. `list.remove` only touches the list it's called on.",
            ),
            order(
                "Arrange the lines to unpack exam marks, swap the first and last, and print `61 [88, 95] 72`.",
                ["marks = [72, 88, 95, 61]",
                 "first, *middle, last = marks",
                 "first, last = last, first",
                 "print(first, middle, last)"],
                "The starred name collects the middle into a list. The swap must come after unpacking, because before that `first` and `last` don't exist.",
                expect="61 [88, 95] 72",
            ),
            predict(
                """
                a = [1, 2]
                b = a
                a += [3]
                c = a
                c = c + [4]
                print(a, b, c)
                """,
                ["[1, 2, 3] [1, 2] [1, 2, 3, 4]", "[1, 2, 3, 4] [1, 2, 3, 4] [1, 2, 3, 4]",
                 "[1, 2, 3] [1, 2, 3] [1, 2, 3]", "[1, 2, 3] [1, 2, 3] [1, 2, 3, 4]"], 3,
                "On a list, `+=` mutates in place, so `b` sees the 3. But `c + [4]` builds a new list and rebinds only `c`.",
            ),
        ],
    },
    "basics-numbers": {
        "hook": hook(
            picture="An int is counting coins: however many you have, the count is exact. A float is measuring with a ruler marked in binary. Most decimal marks like 0.1 fall between two lines on that ruler, so you get the nearest line, not the exact spot.",
            remember="ints are exact, floats are close. Never use == on floats, and never use floats for money.",
        ),
        "checks": [
            scenario(
                "An online store computes discounts with floats (`price * 0.9`) and adds up thousands of orders a day. The monthly total is a few paise off from the payment gateway's report. What's the fix?",
                ["Call `round(x, 2)` after every multiplication and keep using floats",
                 "Use `//` instead of `*` so results stay whole",
                 "Store amounts as integer paise (or `Decimal`) and round once, at defined points",
                 "Switch to a 32-bit float type to save memory"], 2,
                "Floats can't store most decimal amounts exactly, and tiny errors add up across thousands of rows. Rounding floats each step still rounds approximations, and `round` sends ties to even. Integer paise or `Decimal` are exact.",
            ),
            fill(
                "A roll-number checker needs the last digit of a number that may be negative. Fill the blank so this prints `4`.",
                """
                n = -1234
                last_digit = ____ % 10
                print(last_digit)
                """,
                ["n", "abs(n)", "int(n)", "n // 10"], 1,
                "In Python `%` takes the sign of the divisor, so `-1234 % 10` is `6`, not `4`. Take `abs(n)` first to work with the digits.",
                expect="4",
            ),
            predict(
                "print(10 / 5, 2 ** -1, 7 // 2.0, 1_0 + 0b1)",
                ["2 0.5 3 11", "2.0 0.5 3.0 11", "2.0 -2 3.5 101", "2.0 0.5 3 3"], 1,
                "`/` always gives a float; a negative power gives a fraction; `//` returns a float when either side is a float; `1_0` is 10 and `0b1` is 1.",
            ),
        ],
    },
    "basics-bool-none": {
        "hook": hook(
            picture="`or` is a list of backup phone numbers: you try each one and keep the first that answers. `and` is a security checklist at a gate: the first check that fails is what you're told, and nobody looks at the rest.",
            remember="`or` gives the first truthy value, `and` the first falsy one, and both stop early.",
        ),
        "checks": [
            scenario(
                "A release script runs `if all(check() for check in checks): deploy()`. A config mistake leaves `checks` as an empty list. What happens on the next run?",
                ["It raises `ValueError` because `all` needs at least one item",
                 "It skips the deploy because there's nothing to confirm",
                 "It deploys only if `checks` is `None`",
                 "It deploys without running a single check, because `all` of nothing is True"], 3,
                "`all` returns True when no element is falsy, and an empty list has none. Guard it: `if checks and all(...)`.",
            ),
            order(
                "Arrange the lines so the function counts readings that are present. A reading of `0` is real data, so it must count; only `None` means missing.",
                ["def count_present(values):",
                 "    present = 0",
                 "    for v in values:",
                 "        if v is not None:",
                 "            present += 1",
                 "    return present",
                 "print(count_present([12, None, 0, 7, None]))"],
                "`is not None` counts `0` as present, giving 3. Writing `if v:` would also drop the `0` and give 2.",
                expect="3",
            ),
            predict(
                "print(None == False, not None, bool([[]]), None or 0)",
                ["True True True 0", "False True False None", "False True True None", "False True True 0"], 3,
                "`None` is falsy but not equal to `False`. A list holding an empty list isn't empty, so it's truthy. `or` returns its last operand when none is truthy, which is `0`.",
            ),
        ],
    },
    "basics-strings": {
        "hook": hook(
            picture="A string is a printed train ticket. You can read any single character by its position, or photocopy a section of it (a slice), but you can't change the ink. To fix a typo, the counter prints you a brand new ticket.",
            remember="Strings never change. Every 'edit' builds a new string, and a slice stops before its end index.",
        ),
        "checks": [
            scenario(
                "Your database column allows usernames up to 20 bytes. The API checks `len(name) <= 20`. A user registering as `प्रियंका` passes the check, but the insert fails as too long. Why?",
                ["`len` counts characters; each Devanagari character takes 3 bytes in UTF-8, so check `len(name.encode(\"utf-8\"))`",
                 "Hindi text must be written as a raw string",
                 "`len` counts bytes, so the database must be wrong",
                 "The name has trailing spaces; call `strip()` first"], 0,
                "The name is 8 characters but 24 bytes in UTF-8. When a limit is in bytes, measure the encoded bytes.",
            ),
            fill(
                "Mask a phone number so only the last four digits show. Fill the slice.",
                """
                phone = "9876543210"
                masked = "*" * (len(phone) - 4) + phone[____]
                print(masked)
                """,
                [":-4", "-4", "-4:", "4:"], 2,
                "`[-4:]` is the last four characters. `[:-4]` is everything except them, `[-4]` is one character, and `[4:]` starts at index 4.",
                expect="******3210",
            ),
            review(
                "An AI wrote this palindrome check for a word game. `is_palindrome(\"racecar\")` returns False. Why?",
                """
                def is_palindrome(word):
                    for i in range(len(word) // 2):
                        if word[i] != word[-i]:
                            return False
                    return True
                """,
                ["Line 2: the loop must cover the whole word, not half",
                 "Line 3: `word[-i]` is off by one; `-0` is index 0, so it should be `word[-1 - i]`",
                 "Line 3: strings can't use negative indexes inside a loop",
                 "Nothing is wrong"], 1,
                "At `i = 1` it compares `word[1]` with `word[-1]`, the second letter against the last. The mirror of index `i` is `-1 - i`. Or just test `word == word[::-1]`.",
            ),
        ],
    },
    "basics-string-methods": {
        "hook": hook(
            picture="String methods are a photocopier with settings: trim edges, all caps, replace a word. The original sheet stays on the glass exactly as it was, and a new copy comes out of the tray. If you don't pick up the copy, it's lost.",
            remember="A string method returns a new string. Assign the result or the work is gone.",
        ),
        "checks": [
            scenario(
                "A user signed up as `Asha@Mail.com ` (a trailing space from copy-paste). Now logging in as `asha@mail.com` gives 'user not found'. What's the right fix?",
                ["Compare the emails with `is` instead of `==`",
                 "Normalise both at sign-up and login: `email.strip().casefold()`",
                 "Call `email.replace(\" \", \"\")` at login only",
                 "Store emails with `.title()` so they look consistent"], 1,
                "Both the stored and the typed value need the same cleaning, or they'll never match. Fixing only the login side leaves the stored `Asha@Mail.com ` unchanged.",
            ),
            order(
                "Arrange the lines to parse a log line and print `[2026-03-14]   error: disk 98% full`.",
                ['line = "  2026-03-14 | ERROR | disk 98% full  "',
                 'date, level, msg = line.strip().split(" | ")',
                 "level = level.lower()",
                 'print(f"[{date}] {level:>7}: {msg}")'],
                "Strip the outer spaces, split on the exact separator, then lower-case the level. `{level:>7}` right-aligns `error` in 7 characters.",
                expect="[2026-03-14]   error: disk 98% full",
            ),
            predict(
                'print("-".join("2026"), "banana".replace("a", "o", 2), "Hello".center(9, "."))',
                ["2026 bonono ..Hello..", "2-0-2-6 bonana .Hello...", "Error: TypeError", "2-0-2-6 bonona ..Hello.."], 3,
                "A string is an iterable of characters, so `join` puts `-` between them. `replace` with a count of 2 changes only the first two `a`s. `center` splits the padding evenly.",
            ),
        ],
    },
    "basics-io": {
        "hook": hook(
            picture="`input()` is a receptionist who writes everything down as text. Your age, your PIN code, your phone number: it all arrives on paper as characters. Before doing any maths, you have to turn it into a number yourself.",
            remember="input() always returns a str. Convert at the door with int() or float(), inside a try.",
        ),
        "checks": [
            scenario(
                "Your solution on a coding platform passes the small tests but gets Time Limit Exceeded on a test with 2 lakh lines. You read each line with `input()` in a loop. What's the usual fix?",
                ["Read everything at once with `sys.stdin.read().split()`, or use `sys.stdin.readline`",
                 "Use `eval(input())` because it parses faster",
                 "Add `flush=True` to every `print`",
                 "Convert with `float` instead of `int`"], 0,
                "Line-by-line `input()` has overhead per call. Reading the whole input in one go is much faster. `flush=True` would make output slower, not faster.",
            ),
            fill(
                "Fill the blank so the date prints as `5/8/2026`.",
                """
                d, m, y = 5, 8, 2026
                print(d, m, y, ____)
                """,
                ['end="/"', '"/"', 'sep="/ "', 'sep="/"'], 3,
                "`sep` goes between the values. `end` only replaces the final newline, and a plain `\"/\"` is printed as a fourth value.",
                expect="5/8/2026",
            ),
            predict(
                """
                x = "5"
                print(x * 3, int(x) * 3, float(x) * 2, str(3) + x)
                """,
                ["15 15 10.0 8", "555 15 10 35", "555 15 10.0 35", "Error: TypeError"], 2,
                "A string times an int repeats it. Once converted, `*` is arithmetic. `float` keeps the `.0`, and `+` on two strings joins them.",
            ),
        ],
    },
    "basics-conditions": {
        "hook": hook(
            picture="An if/elif chain is a row of doors in a corridor. You walk along and go through the first door that opens; you never even try the doors after it. So the most specific door has to come first.",
            remember="Only the first true branch runs. Order branches from most specific to most general.",
        ),
        "checks": [
            scenario(
                "Your API maps 15 HTTP status codes to user messages in a long `if/elif` chain. The product team wants to edit the messages without touching logic. What's the cleanest change?",
                ["Turn each branch into its own nested `if`",
                 "Wrap each branch in `try/except`",
                 "Use a dict from code to message and look up with `.get(code, default)`",
                 "Replace the chain with a `while` loop over the codes"], 2,
                "When every branch just maps a key to a value, a dict is data, not logic: anyone can edit it, lookup is O(1), and `.get` handles unknown codes.",
            ),
            order(
                "Arrange the function so it prints `0 50 100`: children under 5 ride free, students pay 50, everyone else 100.",
                ["def ticket_price(age, is_student):",
                 "    if age < 5:",
                 "        return 0",
                 "    if is_student:",
                 "        return 50",
                 "    return 100",
                 "print(ticket_price(4, True), ticket_price(20, True), ticket_price(20, False))"],
                "Guard clauses run in order. If the student check came first, a 4-year-old student would pay 50, so the free-ride rule must lead.",
                expect="0 50 100",
            ),
            review(
                "An AI wrote this leap-year check. Which year does it get wrong?",
                """
                def is_leap(year):
                    if year % 4 == 0:
                        return True
                    elif year % 100 == 0:
                        return False
                    elif year % 400 == 0:
                        return True
                    return False
                """,
                ["2000: it returns False", "2024: it returns False",
                 "1900: it returns True, because the `% 4` branch wins before the `% 100` rule is checked",
                 "2023: it returns True"], 2,
                "1900 is divisible by 4, so the first branch returns before the century rule runs. Test the most specific rule first: `% 400`, then `% 100`, then `% 4`.",
            ),
        ],
    },
    "basics-loops": {
        "hook": hook(
            picture="A `for` loop is a ticket checker walking a train coach by coach: one pass, in order, stopping when the coaches run out. A `while` loop is a guard at a hall door asking one question each time: is the hall full yet? People go in until the answer is yes.",
            remember="Use for when you have the items, while when you only have a condition.",
        ),
        "checks": [
            scenario(
                "You upload results with `for sid, mark in zip(student_ids, marks):`. The class has 60 students but only 58 rows reach the server, and there's no error. What happened?",
                ["`zip` skips duplicate IDs automatically",
                 "`marks` has only 58 items and `zip` silently stops at the shorter list; use `strict=True` to catch it",
                 "The loop hit a hidden `break` after 58 rounds",
                 "`zip` drops pairs where the mark is 0"], 1,
                "`zip` ends with the shortest input and says nothing. With `strict=True` (3.10+) a length mismatch raises `ValueError`, so missing marks can't vanish quietly.",
            ),
            fill(
                "Print the toppers with ranks starting at 1.",
                """
                toppers = ["Meera", "Arjun", "Kabir"]
                for rank, name in ____:
                    print(rank, name)
                """,
                ["enumerate(toppers)", "range(1, len(toppers) + 1)", "zip(toppers, range(1, 4))", "enumerate(toppers, start=1)"], 3,
                "`enumerate` pairs each item with a counter, and `start=1` sets the first rank. Plain `enumerate` starts at 0; `zip` here gives `(name, rank)`, the wrong way round.",
                expect="1 Meera\n2 Arjun\n3 Kabir",
            ),
            predict(
                """
                total = 0
                for i in range(1, 10, 3):
                    total += i
                print(i, total)
                """,
                ["10 12", "7 12", "9 22", "7 22"], 1,
                "`range(1, 10, 3)` gives 1, 4, 7; the stop value 10 is never produced. The loop variable keeps its last value, 7.",
            ),
        ],
    },
    "basics-style": {
        "hook": hook(
            picture="PEP 8 is like a shared standard for road signs. You could paint a stop sign purple and it would still be a sign, but every driver would slow down to work out what it means. Shared style lets readers spend their attention on the real problems.",
            remember="Let a formatter handle spacing. Spend your effort on clear names and comments that explain why.",
        ),
        "checks": [
            scenario(
                "Your team's pull requests get dozens of review comments about spacing and quote style, and real bugs slip past. What's the most effective change?",
                ["Write a longer style document and ask reviewers to enforce it",
                 "Let each developer keep their own style inside their own files",
                 "Stop writing comments so there is less to review",
                 "Run a formatter and linter such as ruff in pre-commit and CI, and stop reviewing style by hand"], 3,
                "A tool applies the same style every time in seconds, so review can focus on logic. Per-file styles make every file read differently.",
            ),
            order(
                "Arrange this module in PEP 8 order: docstring, imports, constants, functions, main guard. It should print `Present: Asha, Ravi`.",
                ['"""Attendance report helpers."""',
                 "import sys",
                 "MAX_NAMES = 2",
                 "def report(names):",
                 '    shown = ", ".join(names[:MAX_NAMES])',
                 '    return f"Present: {shown}"',
                 'if __name__ == "__main__":',
                 '    print(report(["Asha", "Ravi", "Iqbal"]), file=sys.stdout)'],
                "The docstring must be the first statement to count as one. Imports come next, then module constants, then definitions, and the main guard last.",
                expect="Present: Asha, Ravi",
            ),
            review(
                "An AI wrote this billing helper. What would a reviewer flag?",
                """
                TAX_RATE = 0.18  # 12% tax on the bill
                def bill_total(amount):
                    return amount * (1 + TAX_RATE)
                """,
                ["Line 1: constants must be lower case",
                 "Line 1: the comment says 12% but the code uses 18%, so one of them is wrong",
                 "Line 2: a function can't run without a docstring",
                 "Nothing is wrong"], 1,
                "A comment that disagrees with the code is worse than none: the next reader can't tell which is the bug. Upper-case constants are correct PEP 8, and docstrings are optional.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.

_MORE = {
    "basics-variables": [
        scenario(
            "A quiz script starts with `input = input(\"Your name: \")`. Later, `age = input(\"Your age: \")` crashes with `TypeError: 'str' object is not callable`. What happened?",
            ["`input()` can only be called once per program",
             "The first line rebound the name `input` to a string, hiding the built-in function",
             "Python needs `import input` before using it twice",
             "The second prompt has a typo in the quotes"], 1,
            "Names are just labels. After the first line, `input` points to the user's name, not the function. Use a different name like `name`, and never reuse built-in names such as `input`, `list` or `sum`.",
        ),
        scenario(
            "Your API has `def set_age(age: int):` and stores what it gets. A mobile app sends `\"25\"` as a string. Later `age + 1` crashes somewhere else. Why didn't the type hint stop it?",
            ["Type hints only work after you run `pip install typing`",
             "Python checks hints only for built-in types like int",
             "Hints are notes for people and tools. Python doesn't check them at runtime, so validate or convert input yourself",
             "The hint should be `age: int = 0`, then Python enforces it"], 2,
            "Type hints are stored, not enforced. A checker like mypy can catch mistakes in your own code, but data from outside still needs `int(...)` or a validator at the edge.",
        ),
        predict(
            """
            a = b = 5
            a += 1
            print(a, b)
            del a
            print(b, a)
            """,
            ["6 5\nError: NameError", "6 6\nError: NameError", "6 5\n5 None", "6 6\n6 6"], 0,
            "Both names start on the same int, but `a += 1` makes a new int and moves only `a`. `del a` removes the name, so the second print raises NameError. Python builds all the print arguments first, so nothing from that line shows.",
        ),
        fill(
            "A refund flips who paid whom. Fill the blank so this prints `Ravi <- Asha`.",
            """
            sender, receiver = "Asha", "Ravi"
            ____ = receiver, sender
            print(sender, "<-", receiver)
            """,
            ["sender, receiver", "receiver, sender", "(sender)", "sender"], 0,
            "The right side is built first as a tuple `(\"Ravi\", \"Asha\")`, then unpacked into the names on the left. That's the one-line swap. With `receiver, sender` on the left, nothing changes.",
            expect="Ravi <- Asha",
        ),
    ],
    "basics-numbers": [
        scenario(
            "A billing app shows `round(2.675, 2)` as `2.67`, and a customer says it should be `2.68`. What's really going on?",
            ["`round` has a bug for numbers ending in 5",
             "2.675 is stored as a float just below 2.675, so it rounds down. Use `Decimal(\"2.675\")` with ROUND_HALF_UP for money",
             "`round` always rounds down when given 2 digits",
             "The value must be converted to a string first"], 1,
            "Floats are binary approximations, and the closest one to 2.675 is 2.67499999... The rounding is right for the number Python actually holds. `Decimal` built from a string keeps the exact value and lets you choose the rounding rule.",
        ),
        scenario(
            "A cleaning step does `if value == float(\"nan\"): continue` to skip missing strike rates. Missing values still reach the model. Why?",
            ["`float(\"nan\")` raises an error, so the check never runs",
             "NaN never equals anything, not even another NaN. Use `math.isnan(value)`",
             "You must write `value is nan` with a lowercase constant",
             "NaN is only equal to itself inside a list"], 1,
            "By the floating-point rules, any comparison with NaN using `==` is False. `math.isnan()` is the reliable test. `is` won't work either, because each `float(\"nan\")` call can make a new object.",
        ),
        predict(
            "print(divmod(-7, 3), pow(3, 4, 5), 0x1F, abs(-2.5))",
            ["(-2, -1) 1 31 2.5", "(-3, 2) 1 31 2.5", "(-3, 2) 81 31 2.5", "(-2, -1) 1 1F 2.5"], 1,
            "`divmod` uses floor division, so -7 // 3 is -3 and the remainder is 2 (since -3 * 3 + 2 = -7). `pow(3, 4, 5)` is 81 % 5 = 1. `0x1F` is just 31 written in hex.",
        ),
        fill(
            "An order system stores prices in integer paise to avoid float errors. Fill the blank so this prints `₹599.97`.",
            """
            price_paise = 19999
            total = price_paise * 3
            rupees, paise = ____
            print(f"₹{rupees}.{paise:02d}")
            """,
            ["divmod(total, 100)", "total / 100, total % 100", "total // 100, total / 100", "divmod(total, 10)"], 0,
            "`divmod(59997, 100)` gives `(599, 97)` in one step, both exact ints. Using `/` brings back floats, which breaks the `:02d` format or prints the wrong digits.",
            expect="₹599.97",
        ),
    ],
    "basics-bool-none": [
        scenario(
            "A settings API returns `{\"is_active\": \"false\"}` (a string). Your code does `if data[\"is_active\"]: send_reminders()`. Inactive users keep getting reminders. Why?",
            ["JSON strings are always converted to booleans automatically",
             "Any non-empty string is truthy, including \"false\". Compare it explicitly or parse it to a real bool",
             "`if` treats the word \"false\" specially only in lowercase",
             "The dict lookup returns None, which is truthy"], 1,
            "Truthiness only looks at emptiness for strings. `\"false\"` has 5 characters, so it's True. Check `data[\"is_active\"] == \"true\"`, or better, fix the API to send a real JSON `false`.",
        ),
        scenario(
            "A teammate writes `if scores == None:` where `scores` is sometimes a NumPy array. It crashes with 'The truth value of an array ... is ambiguous'. What should it be?",
            ["`if scores == None == True:`",
             "`if not scores:`",
             "`if scores is None:`",
             "`if bool(scores) == None:`"], 2,
            "`==` asks the object how to compare, and an array answers with another array, not a bool. `is None` checks identity, which can't be overridden and is always a plain True or False.",
        ),
        predict(
            'print(any([0, None, "0"]), all(["a", 0]), bool(" "), [] or None)',
            ["True False True None", "False False False []", "True False False None", "False True True []"], 0,
            "`\"0\"` is a non-empty string, so it's truthy and `any` is True. `all` hits `0` and gives False. A single space is still a character. `[] or None` returns the last value it checked, `None`.",
        ),
        order(
            "An order-return report must flag orders where more than 20% of items came back. Some orders have 0 items. Arrange the lines so it prints `A1 ok` then `B2 flag` without dividing by zero.",
            ['orders = [("A1", 0, 0), ("B2", 4, 1)]',
             "for oid, total, returned in orders:",
             "    if total and returned / total > 0.2:",
             '        print(oid, "flag")',
             "    else:",
             '        print(oid, "ok")'],
            "`and` stops as soon as it sees a falsy value. When `total` is 0, the division never runs. Put the zero check first, or it's too late.",
            expect="A1 ok\nB2 flag",
        ),
    ],
    "basics-operators": [
        scenario(
            "An uploader reads a file with `while chunk := f.read(4096) != b\"\":` and sends `chunk`. The server receives `True` again and again instead of file data. What's wrong?",
            ["`f.read` returns booleans in binary mode",
             "`:=` has the lowest precedence, so `chunk` gets the result of the `!=` comparison. Write `while (chunk := f.read(4096)) != b\"\":`",
             "The walrus operator can't be used in a while loop",
             "4096 is too large a chunk size"], 1,
            "Python groups the comparison first, then assigns its result. Brackets around the walrus part fix it. Even simpler: `while chunk := f.read(4096):`, since an empty bytes object is falsy.",
        ),
        scenario(
            "An SMS service checks `if number in blocked` for 1 lakh messages, where `blocked` is a list of 1 lakh numbers. It takes minutes. What's the fix?",
            ["Sort the list first, `in` then becomes instant",
             "Use `blocked.count(number) > 0` instead",
             "Convert `blocked` to a set once, before the loop",
             "Use `is` instead of `in`, it's faster"], 2,
            "`in` on a list checks items one by one, so this is about 10 billion comparisons. A set uses hashing, so each check is about one step. Sorting alone doesn't change how `in` works on a list.",
        ),
        fill(
            "An app stores permissions as bit flags. Fill the blank so this prints `False True` (the user can read and share, but not write).",
            """
            READ, WRITE, SHARE = 1, 2, 4
            perms = READ | SHARE
            print(bool(perms ____ WRITE), bool(perms & SHARE))
            """,
            ["&", "|", "^", "and"], 0,
            "`&` keeps only the bits both numbers share. 5 & 2 is 0, so WRITE isn't set. `|` and `^` add bits, and `and` just returns 2. All three wrongly print True.",
            expect="False True",
        ),
    ],
    "basics-strings": [
        scenario(
            "An app lists invoices sorted by file name: `invoice_1.pdf`, `invoice_10.pdf`, `invoice_2.pdf`. The accountant wants 1, 2, ..., 10. What's going on?",
            ["Python's sort is broken for file names",
             "Strings compare character by character, and '1' comes before '2'. Sort with a key that pulls out the number",
             "The files must be renamed to uppercase",
             "`sorted` needs `reverse=True` for numbers"], 1,
            "String comparison is by code point, one character at a time, so `\"10\"` < `\"2\"`. A key like `int(name.split(\"_\")[1].split(\".\")[0])` sorts by the real number. Zero-padded names (`invoice_02`) also work.",
        ),
        scenario(
            "On Windows, `open(\"C:\\new\\test.txt\")` fails, and the error shows a strange path with a line break in it. Why?",
            ["Windows paths can't be used in Python",
             "`\\n` and `\\t` are escape sequences, so the string holds a newline and a tab. Use a raw string `r\"C:\\new\\test.txt\"` or forward slashes",
             "The path needs double quotes inside single quotes",
             "`open` only accepts relative paths"], 1,
            "In a normal string, a backslash starts an escape. A raw string keeps backslashes as typed. Forward slashes also work on Windows, and pathlib avoids the problem completely.",
        ),
        predict(
            """
            s = "UPI-2026"
            print(s[-4:], s[:3].lower(), repr(s[4:2]), "-" in s, ord("A"), chr(98))
            """,
            ["2026 upi '' True 65 b", "2026 upi '0' True 65 b", "-2026 upi '' True 65 b", "Error: IndexError"], 0,
            "`s[-4:]` is the last four characters. A slice whose start is after its stop is just empty, never an error. `ord` gives a character's code number and `chr` goes back: 98 is `b`.",
        ),
        fill(
            "An OTP arrives as a list of digit strings. Fill the blank so this prints `9876 4`.",
            """
            digits = ["9", "8", "7", "6"]
            pin = ____
            print(pin, len(pin))
            """,
            ['"".join(digits)', '" ".join(digits)', "str(digits)", 'digits.join("")'], 0,
            "`sep.join(items)` glues strings together with `sep` between them, and an empty separator means nothing between. `str(digits)` gives the list's text with brackets and quotes. `join` is a string method, not a list method.",
            expect="9876 4",
        ),
    ],
    "basics-string-methods": [
        scenario(
            "You parse log headers like `Time: 10:30` with `key, value = line.split(\":\")`. It crashes with `ValueError: too many values to unpack`. What's the fix?",
            ["Use `line.split(\":\", 1)` or `line.partition(\":\")` so only the first colon splits",
             "Use `line.strip(\":\")` before splitting",
             "Use `line.replace(\":\", \"\")` first",
             "Wrap it in `try` and skip lines with a time"], 0,
            "`split(\":\")` cuts at every colon, giving three parts here. `maxsplit=1` stops after the first cut, and `partition` always gives exactly three parts: before, separator, after.",
        ),
        scenario(
            "An OTP form checks `code.isdigit()` and then calls `int(code)`. A user pastes `²³⁴⁵` and the server crashes with ValueError. What should the check be?",
            ["`code.isnumeric()`",
             "`code.isdecimal()`, which only accepts the digits `int()` can read",
             "`code.isalnum()`",
             "`code.isdigit() and code.isalpha()`"], 1,
            "Superscripts count as digits for `isdigit`, but `int()` can't read them. `isdecimal` is the strict one. `isnumeric` is even looser: it accepts things like `½`.",
        ),
        predict(
            'print("ab,cd,,ef".split(","), "  a  b ".split(), "x".zfill(3), f"{7:03d}")',
            ["['ab', 'cd', '', 'ef'] ['a', 'b'] 00x 007",
             "['ab', 'cd', 'ef'] ['a', 'b'] 00x 007",
             "['ab', 'cd', '', 'ef'] ['', 'a', '', 'b', ''] x00 007",
             "['ab', 'cd', 'ef'] ['a', 'b'] x00 700"], 0,
            "With a separator, `split` keeps empty pieces between two commas. With no argument, it splits on runs of whitespace and drops empties. `zfill` pads on the left with zeros.",
        ),
        fill(
            "A train booking page shows the fare with a thousands comma and two decimals. Fill the blank so this prints `Fare: ₹1,234.50`.",
            """
            fare = 1234.5
            print(f"Fare: ₹{fare____}")
            """,
            [":,.2f", ":.2", ":,", ":2f"], 0,
            "`,` adds the thousands separator and `.2f` means two digits after the point. `:.2` alone means 2 significant digits, giving `1.2e+03`. `:2f` is a width of 2, not a precision.",
            expect="Fare: ₹1,234.50",
        ),
    ],
    "basics-io": [
        scenario(
            "A coding problem gives two numbers on one line, like `3 4`. Your solution does `a = int(input())` and crashes with `ValueError: invalid literal for int() with base 10: '3 4'`. What's the fix?",
            ["`a, b = map(int, input().split())`",
             "`a, b = int(input()), int(input())`",
             "`a = int(input().strip())`",
             "`a = float(input())`"], 0,
            "`input()` returns the whole line as one string. `split()` breaks it into pieces and `map(int, ...)` converts each. Reading twice would wait for a second line that never comes.",
        ),
        scenario(
            "A long job prints progress dots with `print(\".\", end=\"\")`. Users see nothing for minutes, then all the dots at once. What's happening?",
            ["`end=\"\"` stops print from writing anything",
             "Output is buffered until a newline. Add `flush=True` to show each dot right away",
             "Dots are hidden characters in most terminals",
             "print needs `sep=\"\"` as well"], 1,
            "The terminal output is usually flushed at each newline. With no newline, the dots wait in a buffer. `flush=True` pushes them out immediately.",
        ),
        predict(
            'print(int(float(" 4.9 ")), str(4.0), int("4.5"))',
            ["4 4.0 4", "5 4.0 4", "Error: ValueError", "4 4.0\nError: ValueError"], 2,
            "`int(\"4.5\")` can't read a decimal string, so it raises. Python works out every argument before print runs, so nothing is printed at all. `int(float(...))` is the two-step way, and it cuts toward zero, giving 4.",
        ),
        order(
            "Arrange a retry loop that keeps asking until it gets a positive whole number. (Input is simulated with an iterator.) It should print `age 21`.",
            ['answers = iter(["abc", "-2", "21"])',
             "while True:",
             "    try:",
             "        age = int(next(answers))",
             "    except ValueError:",
             "        continue",
             "    if age > 0:",
             "        break",
             'print("age", age)'],
            "Bad text raises ValueError, so `continue` asks again. A number that converts still has to pass the range check before `break` ends the loop. `-2` converts fine but fails the check.",
            expect="age 21",
        ),
    ],
    "basics-conditions": [
        scenario(
            "A refund function is five `if` levels deep: order exists, then paid, then not shipped, then within 7 days, then refund. Reviewers find it hard to read. What's the cleanest rewrite?",
            ["Combine all five checks into one long `if` with `and`",
             "Guard clauses: check each failing case first and `return` early, then do the refund at the end",
             "Replace each `if` with a `while` loop",
             "Wrap the whole thing in `try/except`"], 1,
            "Guard clauses deal with each 'no' case up front and leave the happy path flat at the bottom. One giant `and` hides which check failed, so you can't give a clear message.",
        ),
        scenario(
            "An exam portal shows 'Result pending' for a student who scored 0. The code is `if not marks: show_pending()`. What's the fix?",
            ["`if marks == False:`",
             "`if marks is None:` because only a missing result should be pending",
             "`if not marks and marks != 0:`, and keep the rest",
             "`if len(marks) == 0:`"], 1,
            "`not marks` is True for 0, because 0 is falsy. A real score of zero isn't missing. Test exactly the case you mean: `is None`.",
        ),
        scenario(
            "A chat bot handles commands like `[\"move\", x, y]`, `[\"say\", text]` and `[\"quit\"]` with a long chain of `if cmd[0] == ... and len(cmd) == ...`. Which Python 3.10+ feature fits best?",
            ["`match cmd:` with `case [\"move\", x, y]:` patterns",
             "A `while` loop over the command",
             "A conditional expression on one line",
             "`try/except IndexError` around each branch"], 0,
            "`match/case` checks the shape and pulls out the parts in one go: `case [\"move\", x, y]` only matches a 3-item list starting with \"move\" and binds `x` and `y`.",
        ),
        predict(
            """
            x = 5
            y = x * 2 if x > 3 else 0 + 1
            print(y)
            print("big" if x > 10 else "mid" if x > 3 else "small")
            """,
            ["10\nmid", "11\nmid", "10\nsmall", "1\nbig"], 0,
            "The conditional expression has very low precedence, so `0 + 1` is the whole else part, not added to the result. Chained ones group from the right: `\"big\" if ... else (\"mid\" if ... else \"small\")`.",
        ),
        fill(
            "A ticket counter uses a dict instead of an elif chain. Unknown coaches cost 0. Fill the blank so this prints `0`.",
            """
            fares = {"sleeper": 450, "3A": 1200, "2A": 1750}
            coach = "general"
            print(fares____)
            """,
            [".get(coach, 0)", "[coach]", ".get(coach)", ".get(0, coach)"], 0,
            "`.get(key, default)` returns the default when the key is missing. Square brackets raise KeyError, and `.get` without a default gives `None`.",
            expect="0",
        ),
    ],
    "basics-loops": [
        scenario(
            "A teammate worries that `for i in range(1_000_000_000):` will build a list of a billion numbers and run out of memory. Are they right?",
            ["Yes, `range` builds the full list first",
             "No, `range` is lazy: it stores start, stop and step and makes each number when needed",
             "Yes, unless you wrap it in `list()`",
             "No, because Python caps range at one million"], 1,
            "In Python 3, `range` is a small object that works out each value on demand, so its memory size is tiny. Wrapping it in `list()` is what would actually build the billion items.",
        ),
        scenario(
            "A paginated API returns a list of orders for each page, and an empty list when there are no more. You don't know how many pages there are. Which loop fits?",
            ["`for page in range(100):`, and hope it's enough",
             "`while batch := fetch(page):` process it, then `page += 1`",
             "`for batch in fetch(page):`",
             "`while True:` with no exit, the API stops it"], 1,
            "`while` is for an unknown number of rounds. The walrus fetches and tests in one line, and an empty list is falsy, so the loop ends by itself. A fixed `range` either stops early or wastes calls.",
        ),
        predict(
            """
            for i, ch in enumerate(reversed("abc")):
                pass
            print(i, ch)
            """,
            ["2 a", "2 c", "3 a", "Error: NameError"], 0,
            "The loop variables stay alive after the loop and keep their last values. `reversed(\"abc\")` gives c, b, a, so the last pair is `(2, \"a\")`.",
        ),
        fill(
            "Print players who scored a fifty. Fill the blank so this prints `Virat 82`.",
            """
            runs = {"Rohit": 45, "Virat": 82, "Gill": 12}
            for name, r in ____:
                if r >= 50:
                    print(name, r)
            """,
            ["runs.items()", "runs", "runs.values()", "enumerate(runs)"], 0,
            "`.items()` gives `(key, value)` pairs, so both names unpack. Looping over the dict itself gives only keys, and unpacking \"Rohit\" into two names fails.",
            expect="Virat 82",
        ),
    ],
    "basics-control-extras": [
        scenario(
            "A health check runs `for s in servers: if not ping(s): break` with `else: print(\"all healthy\")`. A config bug leaves `servers` empty, and the dashboard says 'all healthy'. Why?",
            ["`for-else` runs the else only when the loop body runs at least once",
             "A `for` loop's else runs whenever no `break` happened, and an empty loop never breaks",
             "`ping` returns True for empty input",
             "The else belongs to the `if`, not the `for`"], 1,
            "The loop's else means 'finished without break'. Zero rounds still counts as finished. Check `if not servers:` first and treat that as an error.",
        ),
        scenario(
            "A cleanup helper has `return` inside its `finally:` block. A database error inside `try` never shows up in the logs, and the function just returns normally. What's going on?",
            ["`finally` doesn't run when an exception happens",
             "A `return` (or `break`/`continue`) inside `finally` throws away the exception that was in flight. Move the return out of `finally`",
             "Database errors are always silent in Python",
             "The exception is saved and raised on the next call"], 1,
            "When `finally` leaves with return, break or continue, the pending exception is dropped silently. Python 3.14 warns about this (PEP 765). Keep `finally` for cleanup only.",
        ),
        fill(
            "A loader skips a file it can't read but must always close each file. Fill the blank so the output shows `load` for the two good files and `close` for all three.",
            """
            for f in ["a.csv", "bad", "c.csv"]:
                try:
                    if f == "bad":
                        ____
                    print("load", f)
                finally:
                    print("close", f)
            """,
            ["continue", "break", "pass"], 0,
            "`continue` skips the rest of that round, but `finally` still runs on the way out. `break` would stop the whole loop after `bad`, and `pass` does nothing, so `bad` would be loaded.",
            expect="load a.csv\nclose a.csv\nclose bad\nload c.csv\nclose c.csv",
        ),
    ],
    "basics-style": [
        scenario(
            "You paste a function from a website into your file. Running it gives `TabError: inconsistent use of tabs and spaces in indentation`, though it looks fine. What's the fix?",
            ["Add more spaces until it lines up",
             "Convert the indentation to 4 spaces (your editor or a formatter like ruff can do it)",
             "Wrap the function in `try/except TabError`",
             "Change the file extension to `.pyw`"], 1,
            "A tab and some spaces can look the same but mean different things to Python. PEP 8 says use spaces only. Let the editor or formatter convert everything at once.",
        ),
        scenario(
            "In a timetable app you want a parameter for a school class like `10B`, and you try `def schedule(class):`. It's a SyntaxError. What does PEP 8 suggest?",
            ["`def schedule(Class):`",
             "`def schedule(class_):`, with a trailing underscore to dodge the keyword",
             "`def schedule(__class__):`",
             "`def schedule(_class):`"], 1,
            "`class` is a keyword, so it can't be a name. PEP 8's rule is a trailing underscore. A leading underscore means 'internal', and double-underscore names belong to Python. `school_class` is also a fine choice.",
        ),
        scenario(
            "A CSV reader has `next(reader)` on line 12. Which comment above it helps a future reader most?",
            ["`# call next on reader`",
             "`# skip the header row, the export always has one`",
             "`# line 12`",
             "`# TODO`"], 1,
            "The code already says *what* it does. A good comment says *why*, which the code can't. Comments that repeat the code just get stale.",
        ),
        predict(
            '''
            def f():
                x = 1
                """Not a docstring."""
                return x
            print(f.__doc__, f())
            ''',
            ["None 1", "Not a docstring. 1", "Error: SyntaxError", " 1"], 0,
            "A docstring must be the first statement in the body. A string anywhere else is just an expression that does nothing, so `__doc__` stays `None`.",
        ),
        fill(
            "A greeting helper should use 'guest' only when no name was passed, and keep an empty string as given. Fill in the PEP 8 way so this prints `Hi guest 'Hi '`.",
            """
            def greet(name=None):
                if name ____:
                    name = "guest"
                return f"Hi {name}"
            print(greet(), repr(greet("")))
            """,
            ["is None", "in (None, '')", "is not None", "== False"], 0,
            "PEP 8 says compare to `None` with `is`. It catches only the missing case, so `\"\"` stays as given. `in (None, '')` also replaces the empty string, and `== False` never matches None.",
            expect="Hi guest 'Hi '",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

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

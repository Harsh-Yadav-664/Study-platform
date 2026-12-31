from lib import use

USES = {
    "setup-run": use(
        where=[
            "First day of an internship: the team hands you a repo with a `scripts/` folder, and you need to run `python3 report.py` from the right folder so its relative paths find the data.",
            "College lab exam on a shared Windows machine where `python` opens the Store: knowing the `py -3` launcher and `--version` saves the first ten minutes.",
            "Sharing a folder of files with a friend on the same Wi-Fi: `python -m http.server` serves it in one command, no install needed.",
        ],
        try_it="Install Python (tick 'Add to PATH' on Windows), check `python --version`, then use the REPL as a calculator for this month's phone and food bills. Save the same sums in `bills.py`, add `print()` calls and a `__main__` guard, and run it from the terminal.",
    ),
    "setup-venv": use(
        where=[
            "Two college projects need different versions of Django or pandas: one `.venv` per project stops one install from breaking the other.",
            "A teammate clones your repo and it fails with ModuleNotFoundError: a committed `requirements.txt` or `uv.lock` lets them rebuild the exact environment in one command.",
            "On a Linux server or new Ubuntu laptop, `pip install` hits the 'externally-managed-environment' error; a venv is the proper fix instead of forcing system packages.",
        ],
        try_it="Pick one script you already have that uses a library. Create `.venv` in its folder, activate it, install only what it needs, run `pip freeze > requirements.txt`, then delete `.venv` and rebuild it from the file to prove it works. Add `.venv` to `.gitignore`.",
    ),
    "setup-tracebacks": use(
        where=[
            "A Flask or FastAPI route returns a 500 at your internship: the last traceback line names the error, and the lowest frame in your own files shows the exact line to fix.",
            "A data script dies on row 4,000 of a CSV with ValueError: `breakpoint()` inside the loop lets you inspect that one bad row instead of guessing.",
            "In a coding round, reading 'IndexError: list index out of range' and pointing straight at the off-by-one shows the interviewer you can debug calmly.",
        ],
        try_it="Take a script that once crashed for you, or break one on purpose by reading a missing key. Run it, read the traceback bottom-up, then add `breakpoint()` before the failing line and use `p`, `n` and `c` to inspect the values. Write one line on what the cause was.",
    ),
    "basics-variables": use(
        where=[
            "Cleaning a messy marks sheet: naming values like `total_marks` and `pass_cutoff` instead of `x` and `y` keeps a 50-line script readable a week later.",
            "Swapping two columns or rotating players in a cricket batting order with `a, b = b, a` avoids a temporary variable and the bugs it brings.",
            "A function that changes a list you passed in surprises you in a backend job; knowing assignment shares the object explains why both names changed.",
        ],
        try_it="Write a short script for your monthly budget: name variables for salary or pocket money, rent, food and travel, compute what's left, and unpack a tuple like `month, spent = 'Dec', 8200`. Then make `b = a` on a list, append to `b` and print `a` to see aliasing for yourself.",
    ),
    "basics-numbers": use(
        where=[
            "Splitting a group trip bill among friends: `divmod(total, people)` gives each share and the leftover rupees, and `//` versus `/` decides whether you get paise.",
            "Payments code at a fintech internship stores amounts in integer paise or `Decimal`, because `0.1 + 0.2` float errors would put wrong totals on invoices.",
            "Exam and interview output questions love `-7 // 2`, `round(2.5)` and `2 ** -1`; knowing floor division and banker's rounding gets them right.",
        ],
        try_it="Write `emi.py` that takes a loan or phone EMI amount, interest rate and months, and prints the monthly payment and total interest. Do it once with floats and once with `Decimal`, compare the last digits, and round the final answer to two places.",
    ),
    "basics-bool-none": use(
        where=[
            "A signup API gets an optional phone number: checking `if phone is None` instead of `if not phone` keeps an intentional empty value from being treated as missing.",
            "Filtering attendance rows where a student is below 75 percent and has no medical note: combining conditions with `and`, `or` and `not` in the right order decides who gets flagged.",
            "`count = user_count or 10` silently replaces a real 0 with 10 in a dashboard; knowing `or` returns operands helps you spot it in code review.",
        ],
        try_it="Write a function that decides if you can skip a class: given your attendance percent, whether the class is a lab, and an optional note (None or text). Use `is None`, `and`/`or`, and `any()` over a list of reasons. Test it on five real days from your timetable.",
    ),
    "basics-operators": use(
        where=[
            "A pandas filter like `df[df.age > 18 & df.city == 'Pune']` throws an error; brackets around each comparison fix the precedence of `&`.",
            "Checking whether a train seat number falls in a coach range with `1 <= seat <= 72` reads cleanly because comparisons chain.",
            "Reading lines in a loop with `while (line := f.readline())` uses the walrus operator, and forgetting the brackets binds the wrong value.",
        ],
        try_it="Write ten one-line expressions from things you'd check daily, like whether a UPI amount is between 100 and 500 or a date is a weekend. Predict each result on paper, run them in the REPL, and add brackets wherever your guess was wrong.",
    ),
    "basics-strings": use(
        where=[
            "Pulling the last four digits of a card or account from a bank SMS with `msg[-4:]`, or the year from a roll number like '2021CSE045' with a slice.",
            "Building a big CSV row or HTML report line by line: `''.join(parts)` is much faster than `+=` inside a loop of thousands of rows.",
            "Interview questions such as 'check if a string is a palindrome' are a one-liner with `s == s[::-1]` once slicing is clear.",
        ],
        try_it="Copy ten file names from your Downloads folder into a list. Use slicing and `in` to print each name without its extension, the last three characters of the extension, and whether 'invoice' or 'resume' appears in it. Then reverse each name with `[::-1]` just to see it.",
    ),
    "basics-string-methods": use(
        where=[
            "Cleaning names typed into a Google Form: `strip()`, `title()` and `casefold()` make 'rahul  ', 'RAHUL' and 'Rahul' match before you count registrations.",
            "Printing a neat expense table at an internship with f-strings like `f'{name:<15}{amount:>10,.2f}'` instead of ragged columns.",
            "Parsing log lines such as 'ERROR 2026-12-01 timeout' with `split(maxsplit=2)` and `startswith(('ERROR', 'WARN'))` to filter problems quickly.",
        ],
        try_it="Export one WhatsApp group chat as text. Read a few lines, use `partition(' - ')` and `split(':', 1)` to separate time, sender and message, `strip()` the parts, and print a table of who sent the first twenty messages using f-string alignment.",
    ),
    "basics-io": use(
        where=[
            "Competitive programming on Codeforces or CodeChef: reading a line of numbers with `map(int, input().split())`, and `sys.stdin` when input has a lakh lines.",
            "A small CLI that asks for marks or a price must survive someone typing '45.5' or 'abc'; a `try` around `int()` with a retry loop keeps it from crashing.",
            "Printing progress to stderr while a data script writes clean output to stdout, so `python clean.py > out.csv` keeps the file free of messages.",
        ],
        try_it="Write a script that asks for today's expenses one by one until you press Enter on an empty line, converts each to `float` inside `try`/`except ValueError`, re-asks on bad input, and prints the total and count with `sep` and `end` set the way you like.",
    ),
    "basics-conditions": use(
        where=[
            "Calculating a grade from marks for a college result sheet: ordering the `elif` branches from 90 down to 40 is what makes 85 land in A, not C.",
            "Validating a form in a backend: guard clauses that return early for a missing email or short password keep the happy path unindented and easy to read.",
            "Choosing a delivery charge by city tier or cart value, where a dict lookup can replace a ten-branch `elif` chain.",
        ],
        try_it="Write a script that reads your electricity units for the month and prints the bill using your state's slab rates (look at your last bill). Use `if`/`elif`/`else`, test the exact boundary units of each slab, and add a guard for negative input.",
    ),
    "basics-loops": use(
        where=[
            "Going through every row of an exported attendance sheet with `for row in rows` and `enumerate` to report line numbers of students below 75 percent.",
            "Retrying a flaky API call at work with `while attempts < 3` and `break` on success, instead of copy-pasting the call.",
            "Walking two lists together with `zip`, like matching player names with their scores from a cricket scorecard, without index errors.",
        ],
        try_it="List the files in your Downloads folder, loop over them with `enumerate`, and print each name with its size. Use `continue` to skip hidden files and a `while` loop that keeps asking for a file extension until you type one that exists, then count matching files.",
    ),
    "basics-control-extras": use(
        where=[
            "Searching a list of PNR records for one booking: a `for`-`else` prints 'not found' only when the loop finished without `break`, with no flag variable.",
            "Sketching a new module at work with function bodies of `pass` or `raise NotImplementedError` so the file imports and tests run while you fill them in.",
            "University exams ask output-tracing questions with nested loops, `break` and `else`; knowing that `break` leaves only the inner loop gets full marks.",
        ],
        try_it="Write a script that searches your Documents folder for a file whose name contains a word you type. Use `for`-`else` to print 'not found', `continue` to skip folders, and `break` on the first match. Then stub a second function with `raise NotImplementedError` for later.",
    ),
    "basics-style": use(
        where=[
            "Code review at an internship: a reviewer asks you to rename `d2` to `daily_totals` and move imports to the top; following PEP 8 up front saves rounds of comments.",
            "Running `ruff format` and `ruff check` in a team repo ends arguments about spacing and catches unused imports before CI does.",
            "A project you return to after exams: docstrings and comments that explain why a hack exists save you an hour of re-reading.",
        ],
        try_it="Open the oldest Python file you've written. Rename unclear variables, add a docstring to each function, group the imports, and run `ruff format` and `ruff check` on it (install ruff in a venv). Note how many issues it found.",
    ),
    "ds-lists": use(
        where=[
            "Keeping a to-buy grocery list in a small script: `append` new items, `remove` bought ones and `pop` the last added when you change your mind.",
            "Collecting failed test names or bad CSV rows during a data job into a list, then printing `len(errors)` and the first few at the end.",
            "Interview stack questions like 'undo last action' or 'valid brackets' use a list with `append` and `pop` as the stack.",
        ],
        try_it="Write a script that keeps your week's tasks in a list saved to a text file. Add commands to append a task, remove one by name (handle ValueError), pop the latest, and show the count. Use it for your actual tasks today.",
    ),
    "ds-sorting": use(
        where=[
            "Ranking students in a class result sheet by marks descending, then by name for ties, with `sorted(rows, key=lambda r: (-r['marks'], r['name']))`.",
            "Showing the five most recent orders or log entries on a dashboard: sort by timestamp and slice `[:5]` instead of looping.",
            "Interview questions like 'merge intervals' or 'meeting rooms' start with sorting by start time using `key=`.",
        ],
        try_it="Export your UPI or bank statement as CSV. Read the rows, sort them by amount descending and print the top ten, then sort by merchant name case-insensitively with `key=str.lower`. Use a slice to show only the last week's payments.",
    ),
    "ds-tuples": use(
        where=[
            "Returning several values from one function, like `min_marks, max_marks, average = stats(scores)`, instead of building a dict for three numbers.",
            "Using a `(station, date)` tuple as a dict key to cache train availability results, which a list can't do because it isn't hashable.",
            "Reading coordinates or RGB colours from a data file as tuples so nothing in the pipeline changes them by mistake.",
        ],
        try_it="Write a function that takes your exam marks for one semester and returns `(lowest, highest, average)`. Unpack the result into three names, then build a dict keyed by `(subject, semester)` tuples for two semesters and print a lookup.",
    ),
    "ds-dicts": use(
        where=[
            "Counting how many times each word, error code or product shows up in a log or sales sheet: one pass with a dict instead of nested loops.",
            "Caching results of slow API calls by their input, so the second request for the same city's weather or the same user is instant.",
            "Loading a JSON response from an API at work and reading fields safely with `get('phone', '')` so a missing key doesn't crash the job.",
        ],
        try_it="Export your phone's or bank's last month of transactions as CSV, read it with Python and use a dict to total your spending per merchant. Print the top 5.",
    ),
    "ds-sets": use(
        where=[
            "Finding which students filled the feedback form: `set(all_roll_numbers) - set(submitted)` gives the defaulters in one line.",
            "Removing duplicate email addresses before sending an event mailer, or checking `if user_id in banned` instantly even for lakhs of IDs.",
            "Comparing skills on two job descriptions with `&` and `-` to see what you already have and what to learn.",
        ],
        try_it="Export the member list of two WhatsApp groups or copy two class lists into text files. Load each as a set and print who is in both, who is only in one, and how many unique people there are in total.",
    ),
    "ds-comprehensions": use(
        where=[
            "Turning a list of raw prices from a scraped page into cleaned floats with `[float(p.strip('₹ ').replace(',', '')) for p in prices]` in one readable line.",
            "Building a lookup like `{u['id']: u for u in users}` from an API response so later code can fetch a user by id instantly.",
            "Interviewers ask to flatten a matrix or filter even numbers; a clean comprehension shows you know idiomatic Python.",
        ],
        try_it="Point Python at your Downloads folder. Use one comprehension to list every PDF name, a dict comprehension mapping file name to size in MB rounded to one place, and a set comprehension of all extensions present. Print each result.",
    ),
    "ds-looping": use(
        where=[
            "Writing a numbered report of failed checks with `enumerate(failures, start=1)` instead of managing a counter by hand.",
            "Pairing a column of names with a column of marks from two lists using `zip(..., strict=True)`, so a missing row raises instead of silently misaligning.",
            "Validating a form: `all(field for field in required)` or `any(word in msg for word in spam_words)` in one line.",
        ],
        try_it="Take two lists from your own life, such as this week's dates and your daily screen time from phone settings. `zip` them, number the days with `enumerate`, use `pairwise` to print the change between days, and `any()` to check if any day crossed five hours.",
    ),
    "ds-mutability": use(
        where=[
            "Building a seating grid for an exam hall with `[[0] * 6] * 10` puts every student in every row; a comprehension fixes the shared-row bug.",
            "A backend function that edits the config dict passed to it changes it for every other request; a copy at the function boundary prevents that.",
            "Game state or undo history in a side project needs `copy.deepcopy` so saved snapshots don't change when the live board does.",
        ],
        try_it="Write a small timetable as a nested list or dict for your week. Copy it with `copy()`, change one class in the copy and print the original. Then repeat with `copy.deepcopy` and note the difference. Also build a 3x3 grid both wrong and right ways.",
    ),
    "ds-identity": use(
        where=[
            "Checking optional results from a database query with `if row is None`, because a row object might define `==` in surprising ways.",
            "A code review flags `if x == None` or `if flag == True`; knowing why `is None` and plain truthiness are preferred makes the fix obvious.",
            "Interview trick questions about `a is b` for small ints versus large ints test whether you know caching is an implementation detail.",
        ],
        try_it="In the REPL, try `is` and `==` on small and large ints, on two equal lists, and on a string you build with `+` versus a literal. Write a function that uses a custom sentinel object with `is` to tell 'not passed' from `None`, and test it.",
    ),
    "ds-complexity": use(
        where=[
            "A script checking each of 50,000 transactions against a list of known merchants takes minutes; turning the list into a set makes it seconds.",
            "Choosing `deque` for a job queue in a background worker, because `list.pop(0)` gets slower as the queue grows.",
            "Every DSA interview ends with 'what's the time complexity?'; knowing built-in costs lets you answer for your own code.",
        ],
        try_it="Make a list and a set of one million numbers. Time `999_999 in data` for each with `time.perf_counter()`, then time `pop(0)` on a list versus `popleft()` on a deque for 10,000 items. Write the timings down and explain each in one sentence.",
    ),
    "ds-unicode-bytes": use(
        where=[
            "Opening a CSV exported from Excel or a government site and getting UnicodeDecodeError on Windows; passing `encoding='utf-8'` or 'utf-8-sig' fixes it.",
            "Hindi or Tamil names in a student database look broken in a report; decoding at input and encoding at output keeps them correct.",
            "Hashing a password or file needs bytes, so `text.encode()` comes before `hashlib.sha256` in backend code.",
        ],
        try_it="Write a Hindi or other non-English sentence to a file with `encoding='utf-8'`, then read it back as bytes and print `len` of the text versus the bytes. Try decoding it as 'ascii' to see the error, then with `errors='replace'`.",
    ),
    "fn-basics": use(
        where=[
            "A notebook full of copy-pasted cells for cleaning each month's sales sheet becomes one `clean_sheet(path)` function you call twelve times.",
            "Writing helper functions with docstrings in a team repo so `help()` and editor hovers explain them to the next person.",
            "Interview code reads better with small functions like `is_valid(row)` that `return` early, and the interviewer can follow your logic.",
        ],
        try_it="Find a script or notebook where you repeated the same steps twice. Pull those steps into a function with parameters, a docstring and a `return` value (not a `print`), and call it for both cases. Check `help(your_function)` shows the docstring.",
    ),
    "fn-arguments": use(
        where=[
            "A report function called as `make_report(data, True, False)` is unreadable; keyword-only flags after `*` force `make_report(data, pdf=True)`.",
            "Adding a new optional parameter with a default to a widely used helper at work, so none of the old calls break.",
            "Library code uses `/` to keep parameter names private, so renaming them later doesn't break anyone's calls.",
        ],
        try_it="Write `send_reminder(name, /, message, *, urgent=False, channel='sms')` that just prints what it would send. Call it in four ways for real reminders you need this week, then try calls that should fail and read each TypeError.",
    ),
    "fn-varargs": use(
        where=[
            "Writing a logging or timing wrapper that forwards `*args, **kwargs` to any function it wraps, without knowing its parameters.",
            "A `total(*amounts)` helper that adds any number of bills from a trip, or `build_url(base, **params)` that turns keywords into query parameters.",
            "Merging default settings with user settings in a config loader using `{**defaults, **user}`, where the user's values win.",
        ],
        try_it="Write `split_bill(*amounts, **people_paid)` for a recent outing with friends: amounts are the bills, keywords are what each person paid. Print what each person owes or gets back, and call it by unpacking a list and a dict you built.",
    ),
    "fn-mutable-default": use(
        where=[
            "A Flask helper `def add_item(item, cart=[])` makes every user share one cart in production; switching to `None` and creating the list inside fixes it.",
            "A function with `created=datetime.now()` stamps every record with the server start time; reading the default once explains the bug.",
            "Output-prediction interview questions almost always include the list default trap, and linters like Ruff flag it as B006.",
        ],
        try_it="Write `log_expense(item, log=[])`, call it three times and print the result to see the shared list. Fix it with a `None` default, then write a dataclass for an expense that uses `field(default_factory=list)` for tags.",
    ),
    "fn-scope": use(
        where=[
            "A script that changes a global counter inside a function crashes with UnboundLocalError; knowing that assignment makes a name local explains the error.",
            "Naming a variable `list` or `sum` in a notebook breaks later cells that call the built-in; recognising shadowing saves a confused restart.",
            "Exam questions ask what LEGB stands for and what a nested function prints with `nonlocal`.",
        ],
        try_it="Write a small study timer script with a module-level `total_minutes`. Update it once with `global` and once by returning the new value instead, and compare which is cleaner. Then write a counter using a nested function and `nonlocal`, and call it five times.",
    ),
    "fn-closures": use(
        where=[
            "Making a set of price formatters like `make_discount(10)` and `make_discount(25)` for a shop backend, each remembering its own rate without a class.",
            "Creating Tkinter buttons in a loop where every button prints the last label; binding with `lambda i=i:` fixes the late-binding bug.",
            "Writing a rate limiter or counter that keeps private state between calls using `nonlocal`, which comes up in interview design questions.",
        ],
        try_it="Write `make_tracker(limit)` that returns a function you call with each day's spend; it keeps a running total with `nonlocal` and warns when you cross the limit. Make two trackers, one for food and one for travel, and feed them this week's real numbers.",
    ),
    "fn-lambda-hof": use(
        where=[
            "Sorting a list of product dicts by price then rating with `sorted(products, key=lambda p: (p['price'], -p['rating']))` on an e-commerce page.",
            "Passing a function as a callback, like a retry helper that takes `fetch_page` and tries it three times, keeps the retry logic in one place.",
            "A dispatch dict mapping commands to functions, such as `{'add': add_task, 'done': mark_done}`, replaces a long `if`-`elif` in a CLI tool.",
        ],
        try_it="Load your contacts or a class list as tuples of name and city. Sort it with `key=lambda` by city then name, find the longest name with `max(key=len)`, and build a small dict of command names to functions that print different summaries.",
    ),
    "fn-recursion": use(
        where=[
            "Walking a nested folder tree or a nested JSON config, where each level looks like the whole thing, is naturally a recursive function.",
            "Counting ways to climb stairs or make change in a DP interview: plain recursion times out, and `@functools.cache` makes it instant.",
            "A recursive script on a deep comment thread hits RecursionError; knowing the 1000-frame limit tells you to switch to a loop with a stack.",
        ],
        try_it="Write a recursive function that totals the size of every file under a folder you choose, such as Documents, using `Path.iterdir()`. Print the five biggest subfolders. Then write naive Fibonacci, time `fib(32)`, add `@cache` and time it again.",
    ),
    "fn-decorators": use(
        where=[
            "Flask and FastAPI routes are decorators: `@app.get('/users')` registers a function, so reading backend code needs this.",
            "Adding timing or logging to slow functions in a data pipeline with one `@timed` line instead of editing every function body.",
            "Writing `@retry(times=3)` for flaky network calls at work, a decorator with arguments that interviewers also like to ask about.",
        ],
        try_it="Write a `@timed` decorator using `functools.wraps` that prints how long a function took, and a `@retry(times=3)` decorator. Apply them to a function that reads a big file from your laptop or fetches a page, and check `__name__` still shows the original name.",
    ),
    "err-exceptions": use(
        where=[
            "Processing a folder of student CSVs where one file is corrupt: `try`/`except` around each file logs the bad one and keeps the rest going.",
            "Closing a database connection or temporary file in `finally` so a crash halfway through a backend request doesn't leak resources.",
            "Catching `KeyError` and `ValueError` separately when parsing an API response, so a missing field and a bad number get different messages.",
        ],
        try_it="Write a script that reads every `.txt` or `.csv` file in a folder you own and counts lines. Wrap each file in `try`/`except` for `UnicodeDecodeError` and `PermissionError`, use `else` to print the count and `finally` to print 'done' with the file name.",
    ),
    "err-raise-custom": use(
        where=[
            "A payment service raises `InsufficientBalanceError` with the amount attached, so the API layer can return a clear message instead of a generic 500.",
            "Library code raises `ValueError('email must contain @')` early so callers find the bug at the source, not three functions later.",
            "Wrapping a low-level `requests` error with `raise ApiError(...) from e` keeps the original cause visible in logs during an incident.",
        ],
        try_it="For a small script you use, such as a marks or expense calculator, create `class BadInputError(ValueError)` with an extra field for the bad value. Raise it on invalid rows, catch it in `main`, and also try `raise ... from e` around a `float()` conversion.",
    ),
    "err-context-managers": use(
        where=[
            "Opening files with `with open(...)` in every data script so they close even when parsing fails halfway.",
            "A `with timer('load data'):` context manager in a notebook or pipeline prints how long each stage took without cluttering the code.",
            "Database transactions at work use `with conn:` so a failed insert rolls back instead of leaving half-written orders.",
        ],
        try_it="Write a `@contextmanager` called `working_in(folder)` that changes into a folder and always changes back in `finally`. Use it to list files in your Downloads folder, and write another `timer(label)` manager to time reading a large file on your laptop.",
    ),
    "files-text": use(
        where=[
            "Reading a 2 GB server log line by line with `for line in f` instead of `read()`, so the script doesn't run out of memory.",
            "Appending one line per run to a `history.txt` with mode `a` in an automation script, so you keep a record of every run.",
            "Saving generated reports with `encoding='utf-8'` so names with ₹ symbols or Hindi characters don't break on Windows.",
        ],
        try_it="Keep a daily journal from the terminal: a script that appends today's date and a line you type to `journal.txt` with mode `a`, and a `--show` option that reads the file line by line and prints the last seven entries. Use it today.",
    ),
    "files-pathlib": use(
        where=[
            "A script that works on your laptop but fails on a teammate's because of hard-coded `C:\\Users` paths; `Path.home()` and `/` joining fix it on every OS.",
            "Loading a config file that sits next to your code with `Path(__file__).resolve().parent / 'config.toml'`, no matter where the script is run from.",
            "Finding every screenshot older than a month with `rglob('*.png')` and `stat().st_mtime` before cleaning up a full disk.",
        ],
        try_it="Write a script that scans your Downloads folder with `Path.iterdir()`, groups files by `suffix`, and prints the count and total size per type. Add a list of files older than 90 days using `stat().st_mtime`, without deleting anything.",
    ),
    "files-json-csv": use(
        where=[
            "Converting an Excel-exported CSV of internship applicants into JSON for a web app's seed data with `csv.DictReader` and `json.dump`.",
            "Saving a bot's settings or scraped results to JSON with `indent=2` and `ensure_ascii=False`, so Hindi text stays readable in the file.",
            "Reading an API response that includes dates and decimals, and using `default=` to write them back out without a TypeError.",
        ],
        try_it="Export a sheet you use, such as attendance, a budget or a cricket fantasy team, as CSV. Read it with `csv.DictReader`, compute one total per row, write the result to a new CSV with `DictWriter`, and also dump a summary dict to `summary.json` with `indent=2`.",
    ),
    "mod-imports": use(
        where=[
            "Splitting a 600-line script into `parsing.py`, `report.py` and `main.py` so each part can be read and tested on its own.",
            "A helper module that runs its demo code every time it's imported; adding the `__main__` guard stops it running inside your app.",
            "Debugging 'ModuleNotFoundError: requests' on a new machine means knowing the difference between the standard library and pip packages.",
        ],
        try_it="Take one of your longer scripts and move its helper functions into `utils.py`. Import them with `from utils import ...`, add an `if __name__ == '__main__':` block with a small self-test to `utils.py`, and run both files to see which code runs when.",
    ),
    "mod-packages": use(
        where=[
            "Organising a Django or FastAPI project into `app/models`, `app/routes` and `app/services` packages so imports like `from app.models import User` stay clear.",
            "Fixing 'attempted relative import with no known parent package' when you run a file inside a package directly instead of with `python -m`.",
            "Breaking a circular import between `models.py` and `utils.py` at work by moving shared code into a third module.",
        ],
        try_it="Turn a project of yours into a small package: create a folder with `__init__.py`, move two modules into it, switch to relative imports, and run it with `python -m yourpackage.main`. Re-export one function from `__init__.py` and import it from outside.",
    ),
    "mod-import-system": use(
        where=[
            "A file named `random.py` or `json.py` in your project silently replaces the standard module; printing `module.__file__` shows which file loaded.",
            "A plugin system for a bot loads command modules by name from a folder with `importlib.import_module`, so new commands need no code changes.",
            "Code that changes while a notebook is open doesn't update until you use `importlib.reload`, because modules are cached in `sys.modules`.",
        ],
        try_it="Create `math.py` in a test folder with a print inside, then run a script there that imports `math` and see which loads. Print `sys.path` and `math.__file__`, rename the file, and write a tiny loader that imports every module in a `plugins/` folder by name.",
    ),
    "oop-classes": use(
        where=[
            "Modelling a library or hostel system in a college project with `Book` or `Room` classes that keep their data and methods together.",
            "An API client class at work stores the base URL and token in `__init__`, so every method call doesn't need them passed again.",
            "Low-level design interviews ask you to write classes like `ParkingLot` or `Elevator` with clear `__init__` and methods.",
        ],
        try_it="Write a `Subject` class for your current semester with name, credits and a list of marks, plus methods to add a mark and return the average. Create objects for your real subjects and print a report, then compute your SGPA across them.",
    ),
    "oop-attributes": use(
        where=[
            "A `tax_rate` shared by every `Invoice` lives as a class attribute, while each invoice's amount is an instance attribute.",
            "A bug where every `Team` object shares one `players = []` list defined in the class body, so adding to one team adds to all.",
            "Counting how many objects were created, like `User.total`, needs `User.total += 1`, not `self.total += 1`, which creates a separate copy.",
        ],
        try_it="Write an `Expense` class with a class attribute `currency = 'INR'` and a class-level counter of how many expenses you created, plus instance attributes for amount and note. Add a few real expenses, change `Expense.currency` and see which objects follow it.",
    ),
    "oop-methods": use(
        where=[
            "Building objects from different inputs, like `Student.from_csv_row(row)` or `Date.from_string('2026-12-30')`, with a `@classmethod` constructor.",
            "A helper such as `is_valid_pan(text)` that belongs with a `Customer` class but needs no instance is a natural `@staticmethod`.",
            "Pydantic and Django models use classmethods like `model_validate` and `objects.create`, so reading framework code needs this.",
        ],
        try_it="Write a `Transaction` class with an instance method `is_debit`, a `@classmethod` `from_csv_row` that parses one row of your bank or UPI export, and a `@staticmethod` that cleans the amount text. Load ten real rows with it.",
    ),
    "oop-properties": use(
        where=[
            "A `BankAccount.balance` that must never go negative: a property setter validates every assignment, including the one in `__init__`.",
            "Showing a derived value like `full_name` or `bmi` as a property, so callers write `user.full_name` and it always stays up to date.",
            "Library code marks internals with `_cache` so users know not to depend on them, without needing real private fields.",
        ],
        try_it="Write a `Goal` class for a savings target with `target` and `saved` attributes, a read-only `percent_done` property, and a `saved` setter that rejects negative values. Track one real goal you have, and try assigning a bad value to see your error.",
    ),
    "oop-inheritance": use(
        where=[
            "A notification system with a base `Notifier` and subclasses `EmailNotifier` and `SmsNotifier` that override `send`, so the rest of the code doesn't care which.",
            "Extending a framework class like Django's `View` or `unittest.TestCase` and calling `super().__init__()` so the parent's setup still runs.",
            "Custom exceptions at work inherit from `ValueError` so existing `except ValueError` blocks still catch them.",
        ],
        try_it="Model files on your laptop: a base `FileItem` with name and size, and subclasses `ImageFile` and `PdfFile` that override a `describe()` method and call `super().__init__()`. Build objects from real files in a folder and print each description.",
    ),
    "oop-pillars": use(
        where=[
            "Campus placement technical rounds ask 'explain the four pillars with an example'; a clear Python example like a payment system answers it well.",
            "A college exam question on abstraction versus encapsulation needs the difference in two sentences, with Python's name mangling as the detail.",
            "At work, a `PaymentGateway` abstraction with `UpiGateway` and `CardGateway` lets checkout code call `pay()` without knowing which one runs.",
        ],
        try_it="Pick one system you use daily, such as a food delivery app or college ERP. Write a small Python model showing each pillar in one class or method, and write a four-line answer to 'explain OOP pillars' using your own example. Say it out loud once.",
    ),
    "oop-mro": use(
        where=[
            "Django class-based views combine mixins like `LoginRequiredMixin` with `ListView`, and base order decides which method runs first.",
            "A logging mixin added to several service classes needs cooperative `super()` so every parent's `__init__` runs exactly once.",
            "Interviewers draw the diamond problem and ask what `D.__mro__` prints, which C3 linearisation answers.",
        ],
        try_it="Write a `JsonMixin` with a `to_json()` method and a `TimestampMixin` that sets a created time in `__init__`, then combine them with a `Note` class using cooperative `super()`. Print `Note.__mro__` and save a few of your real notes as JSON.",
    ),
    "oop-dunder": use(
        where=[
            "Giving a `Money` class `__add__` and `__eq__` so `price + tax` and comparisons work naturally in a billing script.",
            "A good `__repr__` on model objects makes logs and debugger output readable instead of `<Order object at 0x...>`.",
            "Defining `__eq__` and `__hash__` together so custom objects work as dict keys and in sets for deduplication.",
        ],
        try_it="Write a `Duration` class for your study or gym time with `__repr__`, `__add__`, `__lt__` and `__eq__`. Record a week of real sessions as `Duration` objects, add them with `sum(..., Duration(0))`, and sort them to find your longest day.",
    ),
    "oop-dataclasses-enum": use(
        where=[
            "Representing rows from an orders CSV as a `@dataclass` gives you `__init__`, `__repr__` and `__eq__` for free, with type hints as documentation.",
            "Using an `Enum` for order status like PENDING, SHIPPED and DELIVERED in a backend so a typo can't create a fourth status.",
            "A `frozen=True` dataclass works as a dict key for caching results by settings in a data pipeline.",
        ],
        try_it="Model your current assignments or job applications as a `@dataclass` with a `Status` enum (APPLIED, INTERVIEW, OFFER, REJECTED) and a `field(default_factory=list)` for notes. Load your real list, sort by date, and count how many are in each status.",
    ),
    "oop-abc-protocols": use(
        where=[
            "A storage layer where `LocalStorage` and `S3Storage` both implement an abstract `save` method, so the app switches backends with one line of config.",
            "Writing functions that accept anything with a `.read()` method, a file or a `StringIO`, through duck typing or a Protocol, which makes testing easy.",
            "An ABC with `@abstractmethod` stops a teammate from creating a half-finished exporter that forgets to implement `export`.",
        ],
        try_it="Define an abstract `Exporter` with an abstract `export(rows, path)` method, then write `CsvExporter` and `JsonExporter`. Run both on a list of your real expenses or contacts, and try to create an `Exporter` subclass that skips `export` to see the TypeError.",
    ),
    "oop-slots": use(
        where=[
            "A simulation or game with a million particle or tile objects uses `__slots__` to cut memory use noticeably.",
            "Loading lakhs of rows as small objects in a data tool: slots stop typos like `obj.prise = 10` from silently adding a new attribute.",
            "Library authors add `__slots__` to small value classes, which comes up when reading the source of popular packages.",
        ],
        try_it="Write a `Point` class with and without `__slots__`, create 500,000 of each, and compare memory with `tracemalloc`. Then try assigning a misspelled attribute to the slotted version and read the AttributeError.",
    ),
    "oop-design": use(
        where=[
            "Low-level design rounds for SDE roles ask you to design a parking lot or splitwise; SOLID and composition give your answer structure.",
            "Passing a fake email sender into a `SignupService` through its constructor lets you unit test signups without sending real mail.",
            "Replacing a deep `AdminUser(PremiumUser(User))` chain at work with a `User` that has a list of roles, which is easier to change.",
        ],
        try_it="Sketch a tiny Splitwise for your friend group: a `Group` that has members and expenses, and a separate `Settler` class that computes who owes whom, injected into `Group`. Run it on a real recent outing, then swap in a different settling strategy without editing `Group`.",
    ),
    "it-iterators": use(
        where=[
            "Reading a huge file or a paginated API one item at a time through an iterator, so memory stays flat no matter how big the data is.",
            "A bug where a `zip` or `map` result looks empty the second time you loop over it, because the iterator was already used up.",
            "Writing a custom class that works in `for` loops, like a `DateRange` from start to end, by implementing `__iter__`.",
        ],
        try_it="Write a `DateRange` iterable class that yields each day between two dates. Use it to print every day left until your next exam or salary date, marking weekends. Then call `iter()` and `next()` on it by hand until StopIteration.",
    ),
    "it-generators": use(
        where=[
            "Streaming rows from a multi-GB CSV with a generator function so a data cleaning script runs on an 8 GB laptop.",
            "FastAPI and Django can stream a large export to the browser from a generator, so the server never builds the whole file in memory.",
            "Summing a column with `sum(row['amount'] for row in rows)` uses a generator expression with no temporary list.",
        ],
        try_it="Write a generator that yields every line containing a word you choose from all text files in a folder, one file at a time. Run it on your notes or code folder, and use a generator expression to count matches without building a list.",
    ),
    "it-generators-advanced": use(
        where=[
            "Building a log processing pipeline of small generators, read then parse then filter, chained so each stage handles one line at a time.",
            "Recursively yielding files from nested folders with `yield from` instead of building and merging lists at each level.",
            "Understanding how older asyncio and frameworks like Scrapy used `send()` helps when reading their source or debugging.",
        ],
        try_it="Build a three-stage pipeline on your own files: one generator walks a folder with `yield from` for subfolders, the next opens each `.py` or `.txt` file and yields lines, the last filters lines with 'TODO'. Print the results with file names.",
    ),
    "it-itertools": use(
        where=[
            "Grouping sorted sales rows by date with `groupby` to print a daily total in a report script.",
            "Generating every combination of test settings, such as browser times OS, with `product` for a test matrix.",
            "Interview questions on subsets, permutations and pairs are often solved in one line with `combinations` or `permutations` before you optimise.",
        ],
        try_it="Export your UPI or bank transactions as CSV, sort by date, and use `groupby` to print each day's total. Then use `accumulate` for a running balance, and `combinations` to find two expenses that add up closest to a number you pick.",
    ),
    "it-functools": use(
        where=[
            "Caching a slow function that fetches exchange rates or geocodes a city with `@lru_cache`, so repeated calls in one run are free.",
            "Creating `partial(round, ndigits=2)` or a preset `send_email` for one template, so callbacks don't need extra lambdas.",
            "Using `singledispatch` to format different data types in a report generator without a long chain of `isinstance` checks.",
        ],
        try_it="Write a function that counts words in a file and slow it with `time.sleep(1)`. Add `@lru_cache`, call it on the same file from your laptop three times and check `cache_info()`. Then use `partial` to make a `count_in_notes` that always points at one folder.",
    ),
    "std-collections": use(
        where=[
            "Finding the most common complaint words in a support ticket export with `Counter(words).most_common(10)` in one line.",
            "Grouping orders by customer with `defaultdict(list)` in an analytics script, with no 'if key not in dict' checks.",
            "A BFS in a graph interview question or a sliding-window rate limiter at work uses `deque` for O(1) pops from the left.",
        ],
        try_it="Export a WhatsApp group chat as text. Use `Counter` to find the top five senders and the ten most used words, `defaultdict(list)` to group messages by date, and a `deque(maxlen=5)` to print the last five messages of each sender.",
    ),
    "std-heapq-bisect": use(
        where=[
            "Keeping only the top ten scorers from a long cricket stats file with `heapq.nlargest`, without sorting everything.",
            "A task scheduler or Dijkstra's shortest path in an interview uses `heapq` as a priority queue of `(priority, count, item)` tuples.",
            "Mapping a marks value to a grade band or a salary to a tax slab with `bisect` on a sorted list of cut-offs.",
        ],
        try_it="Take your bank or UPI statement CSV and use `heapq.nlargest(5, ...)` to find your five biggest payments. Then write your state's income tax or electricity slabs as a sorted list and use `bisect` to find which slab a few real amounts fall into.",
    ),
    "std-datetime": use(
        where=[
            "Scheduling reminders for users in India and the US: storing times in UTC and converting with `ZoneInfo('Asia/Kolkata')` only for display avoids off-by-hours bugs.",
            "Parsing dates from a bank statement with `strptime('%d/%m/%Y')` and computing days until a bill is due with `timedelta`.",
            "Calculating an employee's notice period end date or an IRCTC booking window, 60 days ahead, in a backend.",
        ],
        try_it="Write a countdown script for real dates in your life, such as exams, a trip or a bill. Parse them with `strptime`, print days and hours left from `datetime.now(ZoneInfo('Asia/Kolkata'))`, and show the date in another time zone where a friend or relative lives.",
    ),
    "std-re": use(
        where=[
            "Pulling amounts and merchant names out of bank SMS or email alerts with a pattern like `r'Rs\\.?\\s?([\\d,]+\\.\\d{2})'` and named groups.",
            "Validating a PAN, IFSC code or Indian mobile number on a signup form with `fullmatch`, so partial matches don't slip through.",
            "Searching server logs for every request slower than one second with `finditer` and extracting the path and time.",
        ],
        try_it="Copy fifteen real bank or UPI SMS messages into a text file. Write a regex with named groups to pull out the amount, debit or credit, and merchant, test it with `finditer`, and print a small table. Fix the pattern for any message it misses.",
    ),
    "std-math": use(
        where=[
            "A GST or invoice calculator at an internship uses `Decimal` with `quantize` so totals match the accountant's numbers to the paisa.",
            "Picking a random sample of survey responses or quiz questions with `random.sample` and a fixed seed so results can be reproduced.",
            "Finding the median and standard deviation of delivery times with `statistics` for a quick report, no pandas needed.",
        ],
        try_it="Write a quiz shuffler for your exam revision: put twenty questions in a list, use `random.Random(seed)` to pick ten without repeats, and record your scores over a few days. Use `statistics.mean` and `median` on the scores and `Decimal` to compute a percentage.",
    ),
    "std-os-sys": use(
        where=[
            "Reading an API key with `os.getenv('API_KEY')` instead of hard-coding it, so the same script runs on your laptop and on a server.",
            "A CLI that takes a folder name from `sys.argv` and exits with `sys.exit(1)` on error, so shell scripts and CI can tell it failed.",
            "Running `git` or `ffmpeg` from Python with `subprocess.run([...], check=True)` to automate a release step or video conversion.",
        ],
        try_it="Write a script that takes a folder path from `sys.argv`, uses `os.walk` to count files and total size per subfolder, and reads a size limit from an environment variable with a default. Exit with code 1 if any subfolder is over the limit, and check `echo $?` or `$LASTEXITCODE`.",
    ),
    "std-cli-logging": use(
        where=[
            "Turning a one-off cleanup script into a tool teammates can run with `--input`, `--dry-run` and `--help`, using argparse.",
            "Replacing `print` with `logging` in a background job, so production shows only warnings while you can turn on DEBUG when something breaks.",
            "A cron job that writes timestamped log lines to a file, so you can see exactly when last night's run failed.",
        ],
        try_it="Take a script you already run by hand and add argparse with a positional input path, a `--dry-run` flag and a `--verbose` flag that sets logging to DEBUG. Log to a file with timestamps, run it twice with different options, and read the log.",
    ),
    "std-data-formats": use(
        where=[
            "A small expense or attendance app keeps data in a single `sqlite3` file with parameterised queries, no database server needed.",
            "Checking that a downloaded ISO or dataset isn't corrupted by comparing its `hashlib.sha256` digest with the published one.",
            "Generating password reset tokens with `secrets.token_urlsafe` in a backend, because `random` is predictable.",
        ],
        try_it="Load your bank or UPI CSV into a `sqlite3` file with `executemany` and `?` placeholders, then query your spending per month with SQL. Also compute the SHA-256 of a large file in your Downloads folder by reading it in chunks.",
    ),
    "std-system-tools": use(
        where=[
            "A backup script that zips your project folder with today's date and copies it to an external drive with `shutil`.",
            "Build scripts at work that run tests with `subprocess.run(check=True)` and stop the release if the return code isn't 0.",
            "Processing uploaded files safely in a `tempfile.TemporaryDirectory()` so nothing is left behind if the job crashes.",
        ],
        try_it="Write a backup script for one folder you care about, such as college notes: zip it with `shutil.make_archive` into a dated file, list the zip's contents with `zipfile`, and print free disk space with `shutil.disk_usage`. Run it and open the zip to check.",
    ),
    "qa-type-hints": use(
        where=[
            "In a growing FastAPI project, type hints let mypy catch a function returning `str | None` where the caller expects `str`, before production does.",
            "Editors like VS Code use hints to autocomplete fields and show the right methods, which speeds up work in an unfamiliar codebase.",
            "Code reviewers at product companies expect hints on public functions, so `def total(items: list[Item]) -> Decimal` reads as documentation.",
        ],
        try_it="Add type hints to every function in one of your own scripts, install mypy in its venv, and run `mypy --strict` on it. Fix at least three real issues it reports, and use `reveal_type` once to see what mypy thinks a variable is.",
    ),
    "qa-typing-advanced": use(
        where=[
            "Typing a generic `Cache[K, V]` or `Repository[T]` class at work so callers get the right type back for users, orders or products.",
            "Using `TypedDict` to describe the JSON shape an external API returns, so mypy flags a misspelled key like `'adress'`.",
            "`Literal['asc', 'desc']` on a sort parameter stops a typo like 'ascending' at type-check time instead of in production.",
        ],
        try_it="Pick a JSON file you have, such as a config or an API response you saved. Describe it with `TypedDict`, write a generic `first[T](items: list[T]) -> T | None` helper, and add a `Literal` parameter to one function. Run mypy and fix what it reports.",
    ),
    "qa-pytest": use(
        where=[
            "Adding tests to a GST or grading calculator with `pytest.mark.parametrize` so every slab boundary is checked on each change.",
            "CI at most companies runs `pytest` on every pull request; a failing test blocks the merge before a bug reaches users.",
            "Using the `tmp_path` fixture to test a file-cleaning script without touching your real Downloads folder.",
        ],
        try_it="Choose one function you've written, such as a marks or bill calculator. Write a `test_` file with three plain asserts, one `pytest.raises` for bad input, one `parametrize` over five real cases, and one test using `tmp_path`. Run `pytest -v` in your venv.",
    ),
    "qa-mocking": use(
        where=[
            "Testing a weather or payment function without calling the real API by patching `requests.get` to return a fake response.",
            "Freezing 'now' with a mock so a test for 'subscription expires in 3 days' passes on any day of the year.",
            "Checking that a signup flow called `send_email` once with the right address using `assert_called_once_with`, without sending mail.",
        ],
        try_it="Write a function that fetches something with `httpx` or `requests` and returns one field. Write a pytest test that patches the call where your module looks it up, uses `return_value` for a fake JSON, and `side_effect` to simulate a timeout. Check the call arguments.",
    ),
    "qa-debug-profile": use(
        where=[
            "A report script at your internship takes ten minutes; `cProfile` shows that 90 percent of the time is one function doing a list lookup inside a loop.",
            "Comparing two ways to build a string or filter rows with `timeit` before arguing about which is faster in code review.",
            "Finding a memory leak in a long-running bot with `tracemalloc` snapshots taken an hour apart.",
        ],
        try_it="Run `python -m cProfile -s cumtime` on the slowest script you have, find the top function, and improve it. Time the before and after with `timeit` or `perf_counter`, and use `tracemalloc` to print the peak memory of one run.",
    ),
    "conc-gil": use(
        where=[
            "Deciding whether to use threads to download 200 images (I/O-bound, threads help) or processes to resize them (CPU-bound, threads don't).",
            "Backend interviews ask 'what is the GIL and does Python have real threads?'; a clear answer with free-threading in 3.13 stands out.",
            "Explaining why a data job didn't get faster with eight threads, and choosing `multiprocessing` or NumPy instead.",
        ],
        try_it="Write a CPU-heavy function, like counting primes below two million, and a slow I/O-like function using `time.sleep(1)`. Run each four times in a row, then with four threads, and time all runs. Write two lines on why one sped up and one didn't.",
    ),
    "conc-threading": use(
        where=[
            "Downloading a list of lecture PDFs or images in parallel with a few threads, since each one waits on the network.",
            "A counter updated by several worker threads loses increments; a `Lock` around the read-modify-write fixes the race.",
            "A producer-consumer setup at work where one thread reads files and others process them through a `queue.Queue`.",
        ],
        try_it="Write a script that checks a list of ten websites you use and prints how long each takes to respond, first one by one and then with threads and a `queue.Queue`. Add a shared counter of successes protected by a `Lock`.",
    ),
    "conc-processes": use(
        where=[
            "Resizing or compressing hundreds of photos from a trip with `ProcessPoolExecutor`, using every CPU core instead of one.",
            "Running feature extraction on many files in an ML pipeline in parallel, where each file is independent work.",
            "A script that spawns processes endlessly on Windows because it lacks the `if __name__ == '__main__':` guard.",
        ],
        try_it="Pick a folder of photos or large text files. Write a function that does real CPU work on one file, such as hashing it or counting words, and run it over all files with a plain loop and then with `ProcessPoolExecutor`. Compare times and print results as they finish with `as_completed`.",
    ),
    "conc-asyncio": use(
        where=[
            "A FastAPI endpoint that calls three slow services awaits them together with `asyncio.gather`, so the response takes as long as the slowest, not the sum.",
            "A Discord or Telegram bot built on asyncio handles many users at once on one thread, as long as nothing blocks the event loop.",
            "Checking prices on fifty product pages with `httpx.AsyncClient` finishes in seconds instead of a minute.",
        ],
        try_it="Write an async script with `httpx.AsyncClient` that fetches ten pages you visit often and prints each status code and response time. Run it awaiting one by one, then with `asyncio.gather`, and compare the total time.",
    ),
    "conc-asyncio-advanced": use(
        where=[
            "A scraping job uses `TaskGroup` so if one task fails, the others are cancelled cleanly instead of running on with broken data.",
            "Wrapping each external API call in `asyncio.timeout(5)` so one slow partner service can't hang a whole request at work.",
            "Calling a blocking library such as an old database driver from async code with `asyncio.to_thread`, so the event loop stays responsive.",
        ],
        try_it="Extend an async fetch script to use `asyncio.TaskGroup`, give each request `asyncio.timeout(3)`, and include one address that will fail. Catch the ExceptionGroup, print which ones failed, and use `asyncio.to_thread` to save results to a file without blocking.",
    ),
    "adv-object-model": use(
        where=[
            "Debugging why setting an attribute on one object affects another means knowing the lookup order: instance dict, class, then parents.",
            "Senior Python interviews ask what `type(type)` is or why special methods are looked up on the class, not the instance.",
            "Writing generic tools like a serializer that walks any object's `__dict__` and its class attributes.",
        ],
        try_it="Take a class you wrote earlier and explore it in the REPL: print `vars(obj)`, `type(obj).__dict__.keys()`, `type(obj).__mro__` and `isinstance` checks. Then attach a `__len__` to one instance only and see whether `len(obj)` uses it.",
    ),
    "adv-descriptors": use(
        where=[
            "ORMs like Django and SQLAlchemy use descriptors for model fields, so `user.email` reads from the row and validates on assignment.",
            "A reusable `Positive()` field that validates price, quantity and age across many classes instead of writing a property in each.",
            "A proxy or wrapper class that forwards unknown attributes to the wrapped object with `__getattr__`, such as a logging wrapper around an API client.",
        ],
        try_it="Write a `Range(low, high)` descriptor using `__set_name__` that validates assignments. Use it on a `HealthLog` class for your real sleep hours and steps, and try setting an impossible value. Then write a wrapper class with `__getattr__` that logs every method called on a list.",
    ),
    "adv-metaclasses": use(
        where=[
            "Auto-registering every plugin or command subclass in a dict with `__init_subclass__`, so adding a bot command is just writing a class.",
            "Understanding how Django models and Pydantic build fields from class bodies when you read or debug framework internals.",
            "Enforcing that every subclass in a team codebase defines a required attribute, raising at class creation instead of at runtime.",
        ],
        try_it="Write a base `Command` class whose `__init_subclass__` registers each subclass by a `name` keyword. Create three commands for chores you do on your laptop, such as listing downloads or showing disk space, and run one by name from the registry.",
    ),
    "adv-memory": use(
        where=[
            "A long-running bot or server slowly eats RAM because objects in a reference cycle or a global cache never get freed.",
            "A cache of images keyed by id uses `weakref.WeakValueDictionary` so entries disappear when nothing else uses them.",
            "Interviews ask how Python frees memory; reference counting plus the cyclic collector is the expected answer.",
        ],
        try_it="Create two objects that reference each other, delete both names, and use `gc.collect()` and a `weakref.ref` to watch when they're freed. Then build a `WeakValueDictionary` cache for some objects in a script of yours and check `len` before and after you drop them.",
    ),
    "adv-pattern-matching": use(
        where=[
            "Handling webhook events from a payment gateway with `match event` and mapping patterns for 'payment.success', 'refund' and unknown types.",
            "Writing a small command parser for a CLI or chat bot where `case ['add', item]` and `case ['done', number]` read like the commands themselves.",
            "Walking an AST or nested JSON config by its shape, with guards for special cases, instead of nested `isinstance` checks.",
        ],
        try_it="Write a tiny command loop for your to-do list that reads a line, splits it, and uses `match` with sequence patterns for `add`, `done`, `list` and a wildcard for errors. Add a guard that rejects task numbers that don't exist.",
    ),
    "adv-operators": use(
        where=[
            "Reading chunks from a file with `while (chunk := f.read(8192))` in an upload handler keeps the loop short and correct.",
            "An output question like `a, b = b, a + b` or `-2 ** 2` in a placement test needs evaluation order and precedence to get right.",
            "A filter inside a comprehension like `[y for x in data if (y := clean(x))]` calls the cleaning function only once per item.",
        ],
        try_it="Write a script that reads a large file from your laptop in 4 KB chunks with a walrus `while` loop and counts the bytes. Then predict, on paper, ten tricky expressions such as `-2 ** 2` and `1 < 2 == 2`, and check each in the REPL.",
    ),
    "adv-floats": use(
        where=[
            "A test that checks `total == 0.3` fails in CI; using `math.isclose` or `pytest.approx` fixes it.",
            "Splitting a restaurant bill three ways prints 333.33333333333331; formatting and `Decimal` give the amounts people expect.",
            "ML metrics and loss values differ in the last digits between runs or machines, and knowing float error tells you that's normal.",
        ],
        try_it="Add up your last twenty UPI payments as floats with a loop, with `sum`, with `math.fsum` and with `Decimal` built from strings. Print all four totals with many decimal places, and compare one pair with `==` and `math.isclose`.",
    ),
    "adv-bytecode": use(
        where=[
            "Explaining why `x += 1` from two threads can lose updates: `dis` shows it's several bytecode instructions, not one.",
            "Understanding UnboundLocalError by reading `dis` output that shows the name was compiled as a local.",
            "Tools such as linters and code formatters parse code with `ast`, and you can write a small check for your team the same way.",
        ],
        try_it="Use `ast` to scan every `.py` file in one of your projects and list each function's name, line number and whether it has a docstring. Then run `dis.dis` on a function with `x += 1` and count the instructions.",
    ),
    "adv-performance": use(
        where=[
            "A script that matches 1 lakh orders against customers with nested loops takes an hour; a dict lookup brings it under a second.",
            "Replacing a Python loop over a numeric column with a NumPy or pandas operation makes a report run in seconds.",
            "Senior interviews ask how you'd speed up slow Python; 'measure first, then fix the algorithm' is the answer they want.",
        ],
        try_it="Pick your slowest script or notebook cell. Profile it, then apply one fix from this lesson, such as a set for membership, `''.join` or a comprehension. Time before and after with `perf_counter` and write down the speed-up.",
    ),
    "eco-packaging": use(
        where=[
            "Turning a useful script into a package with a `pyproject.toml` and a `[project.scripts]` entry, so friends install it and run it as a command.",
            "An app at work locks exact versions in `uv.lock` so the server installs what you tested, while a shared library declares version ranges.",
            "Keeping pytest and ruff in a dev dependency group so the production Docker image stays small.",
        ],
        try_it="Take one script you use often and run `uv init` in its folder, `uv add` its libraries and `uv add --dev pytest`. Add a `[project.scripts]` entry, install it with `uv tool install .` or `uv run`, and run it by name from any folder.",
    ),
    "eco-http-apis": use(
        where=[
            "A backend internship task to call a partner's REST API: `requests` with `timeout=`, `raise_for_status()` and retries on 429 keeps the job from hanging.",
            "Building a small FastAPI service for a college project that returns attendance or results as JSON for a mobile app.",
            "Using a shared `httpx.Client` to reuse connections when fetching hundreds of records, which is far faster than a new connection each time.",
        ],
        try_it="Pick a free public API that needs no key, such as a weather or holiday API. Fetch data for your city with `httpx` using `params=` and a timeout, handle a bad status code, then wrap it in a tiny FastAPI endpoint and open it in your browser on your laptop.",
    ),
    "eco-pydantic": use(
        where=[
            "FastAPI uses Pydantic models for request bodies, so a signup with an invalid email or age returns a clear 422 error listing every bad field.",
            "Validating rows from a vendor's CSV or an LLM's JSON output against a model before saving them, so bad data stops at the door.",
            "Loading app settings from environment variables into a typed model so a missing database URL fails at startup, not at 2 am.",
        ],
        try_it="Write a Pydantic model for one row of a CSV you have, such as transactions or contacts, with constraints like positive amounts. Validate every row with `model_validate`, collect the `ValidationError` messages for bad rows, and print a summary of how many passed.",
    ),
    "eco-data": use(
        where=[
            "An analyst internship task to clean an Excel sales report, group by region and month, and export a summary is a few lines of pandas.",
            "Feature preparation for an ML model uses NumPy broadcasting and boolean masks to scale and filter thousands of rows without loops.",
            "Analysing IPL or cricket stats from a downloaded CSV, such as strike rate per player per season, with `groupby` and `agg`.",
        ],
        try_it="Load your bank or UPI statement CSV with pandas, convert the date and amount columns, and use `groupby` to get spending per month and per merchant. Filter rows above a threshold with a boolean mask and save the summary with `to_csv`.",
    ),
    "eco-tooling": use(
        where=[
            "A team repo runs ruff and mypy in pre-commit, so unused imports and wrong types are caught on your laptop, not in review.",
            "Cleaning up a messy old project with `ruff check --fix` and `ruff format` in one command instead of fixing style by hand.",
            "Open-source projects you want to contribute to expect their lint and format config to pass before they review a pull request.",
        ],
        try_it="In one of your own projects, add a `[tool.ruff]` section to `pyproject.toml` selecting rules F, E, I, B and UP. Run `ruff check --fix` and `ruff format`, set up pre-commit with ruff, and make a commit to see the hook run.",
    ),
    "eco-llm-apps": use(
        where=[
            "Building a resume or notes summariser for a side project that keeps the API key in an environment variable, never in the GitHub repo.",
            "An internship task to classify support tickets with an LLM, with timeouts, retries only on transient errors, and a token limit to control cost.",
            "Validating the model's JSON reply with Pydantic before saving it, because LLM output can be missing fields or malformed.",
        ],
        try_it="Use any LLM API with a free tier. Store the key in a `.env` or environment variable, add `.env` to `.gitignore`, and write a script that summarises one of your own notes files with a timeout and a max token limit. Print the token usage it reports.",
    ),
    "eco-whats-new": use(
        where=[
            "Choosing the Python version for a new project at work: knowing which releases are supported and what each added avoids picking one near end of life.",
            "Reading code that uses `def f[T]` or `except*` in a modern repo makes sense only if you know they arrived in 3.12 and 3.11.",
            "Interviewers sometimes ask what's new in recent Python, and mentioning free-threading or the faster interpreter shows you keep up.",
        ],
        try_it="Check which Python versions are installed on your laptop and which one each of your projects uses. Read the summary of one What's New release, try two new features in the REPL, such as the 3.13 REPL or better error messages, and note one you'll use.",
    ),
    "cr-builtins": use(
        where=[
            "In a timed online assessment on HackerRank or CodeSignal, `Counter`, `sorted(key=)` and `enumerate` turn a 20-line solution into five lines.",
            "Starting a 'minimum so far' with `float('inf')` and using `max(..., default=0)` avoids edge-case bugs on empty input.",
            "Character problems like anagrams and Caesar ciphers become simple with `ord`, `chr` and `Counter` comparisons.",
        ],
        try_it="Solve three easy problems from any free practice site in Python using only built-ins: one with `Counter`, one with `sorted(key=)` and one with `zip` or `enumerate`. Time yourself, then rewrite one solution shorter using a built-in you skipped.",
    ),
    "cr-data-structures": use(
        where=[
            "Interview rounds at product companies ask you to reverse a linked list or do a level-order traversal, written by hand in Python.",
            "Modelling a metro or bus route map as an adjacency list to find the fewest stops between two stations with BFS.",
            "A browser-style back button or undo feature in a side project is a stack, and a print job or task queue is a `deque`.",
        ],
        try_it="Write your city's metro or bus stops you use as a graph in a dict of lists, then find the fewest stops between home and college or office with BFS using `deque`. Also write a linked list class and reverse a list of five of your favourite songs.",
    ),
    "cr-sorting-searching": use(
        where=[
            "Interviewers often ask you to write merge sort or binary search without libraries, then explain the complexity.",
            "Finding the first day your savings crossed a target in a sorted list of balances is a `bisect_left` call.",
            "Searching for the smallest valid answer, such as the minimum speed to finish chapters before an exam, uses binary search on the answer.",
        ],
        try_it="Write binary search by hand and test it against `bisect_left` on a sorted list of your exam marks or transaction amounts. Then implement merge sort, sort your contacts by name with it, and check it matches `sorted()`.",
    ),
    "cr-recursion-dp": use(
        where=[
            "DP questions like coin change, longest common subsequence and climbing stairs appear in most SDE interview loops at product companies.",
            "Finding the fewest notes and coins to pay an exact amount, or the number of ways to do it, is coin change in real life.",
            "Backtracking generates every valid timetable or team selection under constraints, useful in a college scheduling project.",
        ],
        try_it="Use coin change on real Indian denominations: write the fewest-notes solution for a few amounts you've paid recently, first with memoised recursion and then bottom-up. Then count the number of ways to make 100 rupees and compare the run times.",
    ),
    "cr-patterns": use(
        where=[
            "Recognising 'two sum' or 'longest substring without repeating characters' as hash map and sliding window problems is half the work in an interview.",
            "Finding the busiest 30-minute window in a log file at work is the same sliding window pattern used in interview problems.",
            "Checking that brackets match in a formula or config file uses the stack pattern from 'valid parentheses'.",
        ],
        try_it="Take your daily step counts or screen time for a month from your phone. Use a sliding window to find your best seven-day stretch, a hash map to find two days that sum to a target, and a heap for your top three days.",
    ),
    "cr-output-traps": use(
        where=[
            "Campus placement tests from service companies and many MCQ rounds ask 'what is the output' on mutable defaults, closures and `is` versus `==`.",
            "A real bug at work, a grid where every row changes together, is the same `[[0] * 3] * 3` trap from those questions.",
            "University theory exams include tracing questions with `finally`, loops and list mutation that are easy marks if you know the traps.",
        ],
        try_it="Write ten output-prediction snippets, one for each trap in this lesson, in a file. Predict each output on paper, run them, and for each one you got wrong write one line on why. Keep the file for revision before your next test.",
    ),
    "cr-bitwise": use(
        where=[
            "Storing user permissions like read, write and admin as bit flags in one integer, and checking them with `&`, as many backends do.",
            "Generating every subset of a small list with bitmasks in an interview, such as picking toppings or team members.",
            "Quant and competitive programming rounds ask for the single non-repeated number using XOR or counting set bits.",
        ],
        try_it="Write a permissions helper with flags READ, WRITE and SHARE as powers of two for files on your laptop. Combine them with `|`, check with `&`, remove with `& ~`, and print the binary with `bin()`. Then list all subsets of four snacks you like using bitmasks.",
    ),
    "cr-vs-other-languages": use(
        where=[
            "Interviewers ask 'why Python over Java for this?' or 'how is Python's memory model different?', and comparisons answer both clearly.",
            "Moving from a C++ competitive programming habit to Python means knowing ints don't overflow and `/` always gives a float.",
            "Choosing a language for a project: Python for scripts and ML, but Java or Go when a team needs strict types and heavy concurrency.",
        ],
        try_it="Take one small program you wrote in C, C++, Java or JavaScript for a college lab and rewrite it in Python. List five differences you hit, such as integer division, no `++` or indentation, and note which version is shorter and why.",
    ),
    "cr-theory-rapid-fire": use(
        where=[
            "The first ten minutes of many campus interviews are quick theory questions: list versus tuple, mutable versus immutable, what LEGB means.",
            "Viva in a Python lab exam where the examiner asks why indentation matters or what a namespace is.",
            "Written MCQ rounds at service companies test keywords, identifier rules and type behaviour that this lesson covers.",
        ],
        try_it="Write twenty flashcards from this lesson's questions, answer each out loud in under thirty seconds, and record yourself on your phone for five of them. Replay, note where you hesitated, and rewrite those answers in one clear sentence each.",
    ),
    "cr-solution-walkthrough": use(
        where=[
            "Live coding rounds score how you clarify, explain a brute force and test edge cases, not just whether the code runs.",
            "Explaining your approach to a senior in a pull request or a design discussion at work uses the same structure.",
            "When stuck in an interview, saying what you've tried and asking a focused question keeps the interviewer helping instead of judging.",
        ],
        try_it="Pick one medium problem you haven't solved. Set a 25-minute timer, record yourself on your phone, and say each step out loud: clarify, one example by hand, brute force with its complexity, improvement, code, then three test cases. Replay it and note one thing to improve.",
    ),
    "proj-cli": use(
        where=[
            "A to-do or habit tracker that you actually use from the terminal is a strong first project on a resume, with tests and a proper install.",
            "Internal tools at companies are often small CLIs with subcommands, so building one teaches structure that transfers to real work.",
            "Storing data as JSON with an atomic write means a crash or power cut never leaves you with a half-written file.",
        ],
        try_it="Build the to-do app with `add`, `list` and `done` subcommands and use it for your real tasks this week. Save to a JSON file using a write-to-temp-then-rename step, and write two pytest tests for the logic.",
    ),
    "proj-automation": use(
        where=[
            "A cluttered Downloads folder full of PDFs, installers and screenshots sorted into folders by type and month with one script.",
            "Renaming hundreds of photos from a trip by their date taken, with a dry-run mode first so nothing is lost.",
            "At an internship, moving daily report files into dated archive folders on a schedule instead of doing it by hand every morning.",
        ],
        try_it="Write a script that sorts your Downloads folder into subfolders by file type. Run it with `--dry-run` first and read the plan, handle name clashes by adding a number, log every move to a file so you can undo it, then run it for real.",
    ),
    "proj-gui-tkinter": use(
        where=[
            "A college mini project that needs a simple window, like a library manager or quiz app, built with tkinter, which ships with Python.",
            "A small desktop tool for family or a shop, such as a bill calculator or stock counter, for someone who won't use the terminal.",
            "A long download freezes the window until it finishes; moving the work off `mainloop` with `after` or a thread fixes it.",
        ],
        try_it="Build a small tkinter window for a chore you do, such as a daily expense entry form with an Entry for amount, a dropdown for category and a Listbox showing today's entries. Save entries to a CSV when you click the button.",
    ),
    "proj-scraping": use(
        where=[
            "Tracking the price of a laptop or phone you want across a few days, after checking the site's terms and robots.txt allow it.",
            "Collecting public notices or results from a college website into a spreadsheet, with polite delays between requests.",
            "A data internship task where you first check for an official API or download before writing any scraper.",
        ],
        try_it="Choose a public page that allows scraping, such as your college's notice board. Check its robots.txt, fetch it with `httpx` with a timeout and a delay, parse titles and dates with BeautifulSoup, and save them to a CSV. Run it again tomorrow and list new notices.",
    ),
    "proj-databases": use(
        where=[
            "A backend for a college fest registration site stores participants in a database with parameterised queries, so a name like O'Brien or an injection attempt can't break it.",
            "A slow dashboard query at work gets fast after adding an index on the column it filters by.",
            "Moving a project from raw SQL to SQLAlchemy when the number of tables and relationships grows.",
        ],
        try_it="Create a `sqlite3` database for your job or internship applications with columns for company, role, date and status. Insert your real list with `executemany`, query by status, add an index on company, and use `row_factory` to print rows as dicts.",
    ),
    "proj-security": use(
        where=[
            "A GitHub repo with an API key in the code gets scraped within minutes; moving secrets to environment variables and rotating the key is the fix.",
            "A file download endpoint that joins user input into a path lets attackers read other files unless you resolve and check the path.",
            "Storing user passwords in a college project with a slow key derivation function, not plain SHA-256 or plain text.",
        ],
        try_it="Audit one of your own projects: search it for hard-coded keys or passwords and move them to environment variables, replace any `eval` or `shell=True`, and run `ruff check --select S` to find more issues. Fix at least two.",
    ),
    "proj-ship": use(
        where=[
            "Deploying a FastAPI project for a hackathon or portfolio with a small Dockerfile, environment-based config and a health check endpoint.",
            "A GitHub Actions workflow that runs lint, type checks and tests on every push, so teammates can't merge broken code.",
            "Choosing between a free PaaS tier, a container host or serverless based on cost and how often the app is used.",
        ],
        try_it="Take a small web app or API you've built and add config from environment variables, a `/health` endpoint and logging. Write a Dockerfile, build and run it locally with Docker, and add a GitHub Actions workflow that runs your tests on push.",
    ),
}

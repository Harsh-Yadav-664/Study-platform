from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "std-collections": {
        "hook": hook(
            picture="A school canteen keeps three registers. On the tally sheet, a snack nobody bought simply reads zero (Counter). In the class register, looking up a new student's name opens a blank page for them on the spot (defaultdict). And the tray rack is open at both ends, so trays go in and come out from either side in a moment (deque).",
            remember="Counter counts, defaultdict creates a key the moment you read it, deque is the real queue.",
        ),
        "checks": [
            scenario(
                "An attendance report keeps `absences = defaultdict(int)`. To flag students, it loops over the full university roster and checks `if absences[name] > 3`. Afterwards, the report of 'students with absence records' lists hundreds of people who were never in this class, all with 0. What happened?",
                ["`defaultdict(int)` starts every count at 1, so the numbers are off by one",
                 "Reading `absences[name]` for a missing key inserted it with 0; use `absences.get(name, 0)` for the check",
                 "The roster loop ran twice, so every name was added twice",
                 "`> 3` on a defaultdict compares keys, not values"], 1,
                "With a defaultdict, even a read of a missing key calls the factory and stores the result. `.get()` reads without inserting. The counts start at `int()`, which is 0, not 1.",
            ),
            fill(
                "A shop audit must flag oversold items, so a negative stock count has to stay visible. Fill the method name so this prints `{'pens': 3, 'books': -1}`.",
                """
                from collections import Counter
                stock = Counter(pens=5, books=2)
                sold = Counter(pens=2, books=3)
                left = stock.copy()
                left.____(sold)
                print(dict(left))
                """,
                ["subtract", "update", "__sub__", "pop"], 0,
                "`subtract()` changes the Counter in place and keeps zero and negative counts. The `-` operator (`__sub__`) returns a new Counter that drops them, and here its result is thrown away; `update()` adds the counts.",
                expect="{'pens': 3, 'books': -1}",
            ),
            predict(
                """
                from collections import ChainMap
                defaults = {"theme": "light", "lang": "en"}
                user = {"lang": "hi"}
                cfg = ChainMap(user, defaults)
                cfg["theme"] = "dark"
                del cfg["lang"]
                print(cfg["lang"], defaults["theme"], user)
                """,
                ["hi dark {'lang': 'hi', 'theme': 'dark'}", "en dark {'theme': 'dark'}",
                 "en light {'theme': 'dark'}", "Error: KeyError"], 2,
                "A ChainMap reads through all its maps but writes and deletes only in the first one. So `theme` lands in `user`, deleting `lang` removes the user's override, and the lookup falls back to `defaults`, which never changes.",
            ),
        ],
    },
    "std-heapq-bisect": {
        "hook": hook(
            picture="A hospital emergency desk always knows who is most urgent: that patient sits at the top of the heap. The rest of the waiting room is only roughly arranged, never fully sorted. bisect is a teacher slotting a late answer sheet into a pile already sorted by roll number: check the middle, go left or right, repeat.",
            remember="heap[0] is the smallest and the rest is not sorted. bisect finds a slot in a sorted list in O(log n).",
        ),
        "checks": [
            scenario(
                "A college result portal maps marks to grades with `\"FDCBA\"[bisect_left([40, 60, 75, 90], marks)]`. Students who scored exactly 60, 75 or 90 complain they got the lower grade. What's the fix?",
                ["Sort the cutoffs in descending order",
                 "Use `insort` so each student's mark is added to the cutoffs",
                 "Use `bisect_right`, which places a value equal to a cutoff after it",
                 "Add 1 to every student's marks before the lookup"], 2,
                "On a tie, `bisect_left` returns the position before the equal cutoff, so 60 lands in the D band. `bisect_right` returns the position after it. Adding 1 to marks would also push 59 into C.",
            ),
            order(
                "A clinic's triage desk must call the most severe patient first, but `heapq` is a min-heap. Arrange the lines (the import comes first) to print patients from most to least severe.",
                ["import heapq",
                 "triage = []",
                 "for name, sev in [(\"Asha\", 3), (\"Ravi\", 9), (\"Meena\", 6)]:",
                 "    heapq.heappush(triage, (-sev, name))",
                 "while triage:",
                 "    sev, name = heapq.heappop(triage)",
                 "    print(name, -sev)"],
                "Pushing `-sev` turns the min-heap into a max-heap: severity 9 becomes -9, the smallest key. Negate again when printing to show the real severity.",
                expect="Ravi 9\nMeena 6\nAsha 3",
            ),
            predict(
                """
                import heapq
                h = [3, 5, 8]
                a = heapq.heappushpop(h, 1)
                b = heapq.heapreplace(h, 1)
                print(a, b, h)
                """,
                ["3 3 [1, 5, 8]", "1 1 [1, 3, 5, 8]", "1 3 [1, 5, 8]", "3 1 [1, 5, 8]"], 2,
                "`heappushpop` pushes first, so a new value smaller than the root comes straight back and the heap is untouched. `heapreplace` pops first, returning 3, then pushes 1.",
            ),
        ],
    },
    "std-datetime": {
        "hook": hook(
            picture="An airline ticket shows departure in the departure city's local time and arrival in the arrival city's, but the airline's computers plan every flight on one world clock, UTC. A naive datetime is a time scribbled on a sticky note with no city written on it: nobody can tell which clock it belongs to.",
            remember="Store and compute in aware UTC datetimes. Convert to local time only when showing it to a person.",
        ),
        "checks": [
            scenario(
                "A reminder service schedules a daily 9:00 AM call for London users by taking an aware UTC datetime and adding `timedelta(days=1)` each day. From the end of March, users say the call comes at 10:00 AM. What's going on?",
                ["`timedelta(days=1)` is 23 hours on DST days, so the time drifts by a few minutes",
                 "UTC itself moves forward an hour in summer",
                 "Adding a timedelta to an aware datetime always raises during DST",
                 "UK clocks move to UTC+1 in summer, so the same UTC time is an hour later locally; do the daily step in `ZoneInfo(\"Europe/London\")` and convert to UTC"], 3,
                "UTC never changes, so 09:00 UTC stays 09:00 UTC, which is 10:00 in British Summer Time. Arithmetic on a datetime with a ZoneInfo tzinfo moves the wall clock, so 9:00 stays 9:00 local.",
            ),
            fill(
                "A college form sends dates as `07/12/2026 18:45` (day first, 24-hour clock). Fill the format so this prints `12 18`.",
                """
                from datetime import datetime
                d = datetime.strptime("07/12/2026 18:45", "____")
                print(d.month, d.hour)
                """,
                ["%m/%d/%Y %H:%M", "%d/%m/%Y %H:%M", "%d/%m/%y %H:%M", "%d/%m/%Y %I:%M"], 1,
                "`%d/%m` reads day first, `%Y` takes four digits and `%H` is the 24-hour clock. The US order `%m/%d` silently parses this as 12 July, `%y` expects two digits, and `%I` rejects 18.",
                expect="12 18",
            ),
            predict(
                """
                from datetime import datetime, timedelta
                a = datetime.fromisoformat("2026-12-17T10:00:00+05:30")
                b = datetime.fromisoformat("2026-12-17T04:30:00Z")
                print(a == b, a - b == timedelta(0), a.hour)
                """,
                ["True True 10", "False False 10", "True True 4", "Error: ValueError"], 0,
                "Both are aware, so they're compared as instants: 10:00 in India is 04:30 UTC. `.hour` still reads the stored wall clock, 10. `fromisoformat` accepts the `Z` suffix since 3.11.",
            ),
        ],
    },
    "std-re": {
        "hook": hook(
            picture="A regex is a stencil you slide along a line of text. The engine holds it at the first character; if it doesn't fit, it slides one step right and tries again. `match` only tries at the very first position, `search` keeps sliding, and `fullmatch` needs the stencil to cover the whole line exactly.",
            remember="search slides, match starts at 0, fullmatch covers everything. Raw strings always, fullmatch for validation.",
        ),
        "checks": [
            scenario(
                "A course site's search box runs `re.search(query, title, re.IGNORECASE)` on what the user typed. It works for `python`, but typing `C++` crashes the page with `re.error: multiple repeat`. What's the right fix?",
                ["Wrap the call in `try/except re.error` and show no results",
                 "Add `re.VERBOSE` so special characters are ignored",
                 "Pass `re.escape(query)` (or use plain `in` with `.lower()`), since user text isn't a pattern",
                 "Strip every non-letter from the query before searching"], 2,
                "`+` is a quantifier, so `C++` is an invalid pattern. Catching the error hides the bug and still fails on `C++`, and stripping symbols turns `C++` into `C`. `re.escape` makes every character literal.",
            ),
            order(
                "Arrange the lines (the import comes first) to parse a log line like `WARN 30ms`, returning None when the line doesn't fit the format.",
                ["import re",
                 "def parse(line):",
                 "    m = re.fullmatch(r\"(?P<level>[A-Z]+) (?P<ms>\\d+)ms\", line)",
                 "    if m is None:",
                 "        return None",
                 "    return m[\"level\"], int(m[\"ms\"])",
                 "print(parse(\"WARN 30ms\"), parse(\"oops\"))"],
                "Check for a failed match before using it: indexing `None` would raise `TypeError`. Named groups read like dictionary keys, and `fullmatch` rejects any line with extra text.",
                expect="('WARN', 30) None",
            ),
            review(
                "An AI wrote this to turn `17/12/2026` into `2026-12-17` in exported reports. The output has strange invisible characters. Why?",
                r"""
                import re

                def to_iso(text):
                    return re.sub(r"(\d{2})/(\d{2})/(\d{4})", "\3-\2-\1", text)
                """,
                ["Line 4: groups are numbered from 0, so it should be `\\2-\\1-\\0`",
                 "Line 4: `re.sub` only replaces the first date",
                 "Line 4: the replacement isn't a raw string, so `\\3` is a control character, not a backreference",
                 "Line 4: `\\d{2}` also matches letters"], 2,
                "In a normal string `\"\\3\"` is the octal escape for character 3, so the group numbers never reach `re`. Write `r\"\\3-\\2-\\1\"`. Group 0 is the whole match, and `sub` replaces every match by default.",
            ),
        ],
    },
    "std-math": {
        "hook": hook(
            picture="A kitchen has three measuring tools. The digital scale is quick but off by a hair (float). The jeweller's balance weighs exactly what you write on the slip (Decimal from a string). The recipe card says 'one third of a cup' and means exactly a third (Fraction). And the dice cup, shaken from the same seed, rolls the same numbers every time.",
            remember="float for measurements, Decimal from strings for money, a seeded Random for repeatable runs, secrets for security.",
        ),
        "checks": [
            scenario(
                "Your train/test split does `random.seed(42)` at the top and later `random.shuffle(rows)`. Between those lines, a data-cleaning library you call also uses the global `random`. After upgrading that library, your accuracy changes even though your code didn't. What's the robust fix?",
                ["Call `random.seed(42)` again right before every `random` call in your code",
                 "Use `secrets.SystemRandom()` so the shuffle is truly random",
                 "Pin the library forever so its random calls never change",
                 "Give your split its own generator, `rng = random.Random(42)`, and call `rng.shuffle(rows)`"], 3,
                "A `random.Random` instance has its own state, so nobody else's calls can shift your stream. Re-seeding everywhere is fragile, and `SystemRandom` can't be seeded at all, so results stop being reproducible.",
            ),
            fill(
                "A GST invoice must round half a paisa up, as the tax rules say. Fill the rounding mode so this prints `2.67`.",
                """
                import decimal
                from decimal import Decimal
                tax = Decimal("2.665")
                print(tax.quantize(Decimal("0.01"), rounding=____))
                """,
                ["decimal.ROUND_HALF_EVEN", "decimal.ROUND_DOWN", "decimal.ROUND_HALF_UP", "decimal.ROUND_FLOOR"], 2,
                "`ROUND_HALF_UP` sends an exact half away from zero, giving 2.67. The default, `ROUND_HALF_EVEN`, sends ties to the even digit and gives 2.66; `ROUND_DOWN` and `ROUND_FLOOR` just cut it.",
                expect="2.67",
            ),
            predict(
                """
                import random
                r1, r2 = random.Random(2026), random.Random(2026)
                same = r1.sample(range(100), 3) == r2.sample(range(100), 3)
                print(same, random.randint(5, 5), len(set(random.Random(1).sample(range(10), 10))))
                """,
                ["True 5 10", "False 5 10", "True 5 9", "Error: ValueError"], 0,
                "Two generators with the same seed give the same stream. `randint` includes both ends, so `randint(5, 5)` is always 5 (unlike `randrange(5, 5)`, which raises). `sample` never repeats a position, so all 10 values are distinct.",
            ),
        ],
    },
    "std-os-sys": {
        "hook": hook(
            picture="Your program is a guest in a hotel room. `os.environ` is the note the front desk slipped under the door at check-in: you can scribble on your copy, and anyone you invite in (a child process) gets a copy of your scribbled note. The front desk's original and the other rooms never see your changes. The exit code is the rating you leave at checkout.",
            remember="Environment changes flow down to child processes, never up. Run commands as a list, check the exit code.",
        ),
        "checks": [
            scenario(
                "A deploy script runs `subprocess.run([\"python\", \"migrate.py\"])` and then restarts the web server. One day the migration fails with a traceback, the script carries on, and the site goes live on a half-migrated database. What's the fix?",
                ["Add `shell=True` so errors from the child reach the parent",
                 "Pass `check=True` so a non-zero exit raises `CalledProcessError` and the deploy stops",
                 "Add `capture_output=True`; it raises when the child prints to stderr",
                 "Wrap the call in `try/except Exception`"], 1,
                "`subprocess.run` reports failure only through `returncode`, which nobody checked. Capturing output doesn't raise, and a try/except catches nothing because no exception was raised in the parent.",
            ),
            order(
                "Arrange the lines to run a child Python process with a list of arguments (no shell) and report its exit code.",
                ["import subprocess, sys",
                 "cmd = [sys.executable, \"-c\", \"import sys; print(len(sys.argv[1:])); sys.exit(3)\", \"a b\", \"c\"]",
                 "result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)",
                 "if result.returncode != 0:",
                 "    print(\"exit\", result.returncode, \"args\", result.stdout.strip())"],
                "With a list, each item reaches the child as one argument, so `\"a b\"` stays a single argument and the child counts 2. Its `sys.exit(3)` becomes `returncode` 3 in the parent.",
                expect="exit 3 args 2",
            ),
            review(
                "An AI wrote this settings module. On the production server `DEBUG=False` is set, yet the debug toolbar shows up for real users. Why?",
                """
                import os

                DEBUG = os.getenv("DEBUG", False)
                MAX_UPLOAD_MB = os.getenv("MAX_UPLOAD_MB", 10)

                if DEBUG:
                    enable_debug_toolbar()
                """,
                ["Line 3: `os.getenv` raises `KeyError` when DEBUG is missing",
                 "Line 4: the default 10 makes the module crash when the variable is unset",
                 "Line 6: `if` can't test a value read from the environment",
                 "Line 3: environment values are strings, and `\"False\"` is a non-empty string, so it's truthy"], 3,
                "Set variables always come back as strings. Parse explicitly, e.g. `os.getenv(\"DEBUG\", \"0\").lower() in {\"1\", \"true\"}`. Line 4 has the same problem in reverse: it's an `int` when unset and a `str` when set.",
            ),
        ],
    },
    "std-cli-logging": {
        "hook": hook(
            picture="Logging levels work like a hospital's paging system: DEBUG is a nurse's private notes, INFO the shift handover, WARNING a yellow alert, ERROR a red alert, CRITICAL a code blue. Each ward (logger) decides the lowest alert it passes on, and each loudspeaker (handler) decides the lowest it announces. Out of the box, only yellow alerts and above get announced.",
            remember="A record must pass the logger's level, then the handler's. Unconfigured, only WARNING and above show.",
        ),
        "checks": [
            scenario(
                "You publish a small PDF-parsing package. Its `__init__.py` calls `logging.basicConfig(level=logging.DEBUG)`. Users report their console floods with your debug lines and their own `basicConfig(format=...)` call has no effect. What should the package do?",
                ["Use `getLogger(__name__)`, add a `NullHandler`, and never configure logging; the app decides",
                 "Call `basicConfig(force=True)` so the package's setting always wins",
                 "Switch every log call to `print` so it can't clash with the app",
                 "Set the level to WARNING in `basicConfig` instead of DEBUG"], 0,
                "`basicConfig` configures the root logger once, so the package's call made the app's later call a no-op. Libraries only create named loggers; handlers, levels and formats belong to the application.",
            ),
            fill(
                "A grading script takes `--marks 72,88,95`. Fill the `type=` so `a.marks` arrives as a list of ints and this prints `255`.",
                """
                import argparse
                p = argparse.ArgumentParser()
                p.add_argument("--marks", type=____)
                a = p.parse_args(["--marks", "72,88,95"])
                print(sum(a.marks))
                """,
                ["list", "str.split", "lambda s: [int(x) for x in s.split(\",\")]", "bool"], 2,
                "`type=` accepts any callable that takes one string. `list` splits it into characters and `str.split` gives strings, so `sum` fails on both. `bool` would turn any non-empty text into True.",
                expect="255",
            ),
            predict(
                """
                import logging, sys
                parent = logging.getLogger("lfx.app")
                child = logging.getLogger("lfx.app.db")
                h = logging.StreamHandler(sys.stdout)
                h.setLevel(logging.ERROR)
                parent.addHandler(h)
                parent.setLevel(logging.DEBUG)
                child.warning("slow query")
                child.error("lost connection")
                """,
                ["slow query\nlost connection", "", "lost connection", "slow query"], 2,
                "The child has no level, so it uses the parent's DEBUG and both records pass, then propagate to the parent's handler. That handler's own ERROR level drops the warning.",
            ),
        ],
    },
    "std-data-formats": {
        "hook": hook(
            picture="Pickle is a frozen meal packed in your own kitchen: perfect to reheat at home, but you'd never eat a box a stranger left at your door, because opening it runs whatever instructions are inside. JSON is a printed recipe anyone can read. A hash is a fingerprint: the same hand always leaves the same print, but you can't rebuild the hand from it.",
            remember="Pickle only your own data, JSON to share, ? placeholders in SQL, slow salted hashes for passwords.",
        ),
        "checks": [
            scenario(
                "A payment gateway calls your webhook with a header holding the HMAC-SHA256 of the request body, keyed with a shared secret. A teammate's draft checks `hashlib.sha256(secret + body).hexdigest() == header`. What should the check be?",
                ["`hashlib.md5(body).hexdigest() == header`, since it's faster",
                 "`hmac.compare_digest(hmac.new(secret, body, \"sha256\").hexdigest(), header)`",
                 "`hmac.new(secret, body, \"sha256\").hexdigest() == header`",
                 "`secrets.token_hex(32) == header`"], 1,
                "A plain hash of `secret + body` isn't an HMAC, so it won't match the gateway's signature. Compute a real HMAC and compare in constant time; `==` can leak how many leading characters matched.",
            ),
            order(
                "Arrange the lines to store exam marks in SQLite safely and fetch the top scorer above 70.",
                ["import sqlite3",
                 "con = sqlite3.connect(\":memory:\")",
                 "con.execute(\"CREATE TABLE marks (roll TEXT, score INTEGER)\")",
                 "with con:",
                 "    con.executemany(\"INSERT INTO marks VALUES (?, ?)\", [(\"A1\", 72), (\"A2\", 95), (\"A3\", 64)])",
                 "row = con.execute(\"SELECT roll, score FROM marks WHERE score > ? ORDER BY score DESC\", (70,)).fetchone()",
                 "print(row, con.total_changes)",
                 "con.close()"],
                "The table must exist before the inserts, and `with con:` commits them as one transaction. `?` placeholders keep values out of the SQL text. Closing comes last because `total_changes` still needs the open connection.",
                expect="('A2', 95) 3",
            ),
            review(
                "An AI wrote this config loader for a project that keeps settings in `pyproject.toml`. It crashes on the first run. Why?",
                """
                import tomllib

                def load_config(path="pyproject.toml"):
                    with open(path) as f:
                        return tomllib.load(f)
                """,
                ["Line 1: `tomllib` must be installed with pip first",
                 "Line 4: `tomllib.load` needs a binary file, so open it with `\"rb\"`",
                 "Line 5: `tomllib` can only parse strings, so the file can't be used at all",
                 "Nothing is wrong"], 1,
                "`tomllib.load` raises `TypeError` on a text-mode file; it decodes the bytes itself. It's built in since 3.11, and `tomllib.loads` is the version for strings.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.

_MORE = {
    "std-collections": [
        predict(
            """
            from collections import Counter
            have = Counter(apples=3, mangoes=1)
            sold = Counter(apples=1, mangoes=2)
            print(have - sold)
            """,
            ["Counter({'apples': 2})", "Counter({'apples': 2, 'mangoes': -1})", "Counter({'apples': 2, 'mangoes': 0})", "Error: TypeError"], 0,
            """
            The `-` operator on Counters drops anything that ends up zero or below, so mangoes disappear. If you need to see the -1 (say, to catch overselling), use `have.subtract(sold)`, which keeps negative counts.
            """,
        ),
        scenario(
            "A railway enquiry bot keeps waiting requests in a list: `queue.append(req)` to add and `queue.pop(0)` to serve. At peak there are 200,000 requests waiting and the server's CPU is pinned. What's the fix?",
            ["Use `collections.deque`: `append` to add and `popleft()` to serve, both O(1)",
             "Use `queue.pop()` instead, since popping from the end is fast",
             "Sort the list before every `pop(0)`",
             "Use a `set`, which is faster than a list"], 0,
            """
            `list.pop(0)` shifts every remaining item one slot left, so each serve costs time in proportion to the queue length. A deque is built for fast adds and removes at both ends. `pop()` is fast but serves the newest request first, which isn't fair. A set has no order at all.
            """,
        ),
        scenario(
            "Train tickets are stored as `Ticket = namedtuple(\"Ticket\", \"pnr seat status\")`. When a waitlisted ticket is confirmed, the code does `t.status = \"CNF\"` and crashes with `AttributeError: can't set attribute`. What's the right move?",
            ["Namedtuples are immutable: write `t = t._replace(status=\"CNF\")`, or switch to a `dataclass` if tickets change often",
             "Call `t._asdict()[\"status\"] = \"CNF\"` to update it in place",
             "Add `mutable=True` to the `namedtuple` call",
             "Use `setattr(t, \"status\", \"CNF\")`, which skips the check"], 0,
            """
            A namedtuple is a tuple with names, and tuples can't change. `_replace` builds a new one with the changed field. `_asdict()` makes a separate dict, so editing it leaves `t` alone, and `setattr` hits the same wall. There's no `mutable` option.
            """,
        ),
        order(
            "A shopping app shows 'recently viewed' items, oldest first, and keeps only the latest few. Arrange the lines (the import comes first) so viewing `phone` again moves it to the end, then the oldest item is dropped. It should print `['watch', 'phone']`.",
            ["from collections import OrderedDict",
             'seen = OrderedDict.fromkeys(["phone", "shoes", "watch"])',
             'seen.move_to_end("phone")',
             "seen.popitem(last=False)",
             "print(list(seen))"],
            """
            `move_to_end` marks `phone` as the newest. `popitem(last=False)` removes from the front, the oldest one, which is now `shoes`. Doing the pop first would remove `phone` and then `move_to_end` would fail with `KeyError`.
            """,
            expect="['watch', 'phone']",
        ),
    ],
    "std-heapq-bisect": [
        predict(
            """
            import heapq
            h = []
            for x in [5, 3, 8, 1, 9, 2]:
                heapq.heappush(h, x)
            print(h)
            """,
            ["[1, 3, 2, 5, 9, 8]", "[1, 2, 3, 5, 8, 9]", "[9, 8, 5, 3, 2, 1]", "[5, 3, 8, 1, 9, 2]"], 0,
            """
            A heap is only partly ordered: each parent is smaller than its children, and `h[0]` is the smallest. The list as a whole is not sorted, a classic trap. To get sorted output, pop items one by one or use `sorted`.
            """,
        ),
        predict(
            """
            import heapq
            print(list(heapq.merge([1, 5, 9], [2, 3])), heapq.nlargest(2, [4, 1, 7, 7]))
            """,
            ["[1, 2, 3, 5, 9] [7, 7]", "[1, 5, 9, 2, 3] [7, 4]", "[1, 2, 3, 5, 9] [7, 4]", "[9, 5, 3, 2, 1] [7, 7]"], 0,
            """
            `merge` walks already-sorted inputs together and gives one sorted stream, without sorting everything again. `nlargest` keeps duplicates, so both 7s come back.
            """,
        ),
        scenario(
            "A fantasy cricket app has 10 million users' scores and must show the top 10 on the home page every minute. Sorting all scores takes too long. What's the better tool?",
            ["`heapq.nlargest(10, scores)`: it keeps a heap of only 10 items, about O(n log 10)",
             "`sorted(scores)[-10:]`, which is the same speed",
             "`bisect.insort` each score into a sorted list",
             "`max(scores)` called 10 times"], 0,
            """
            A size-10 heap only ever compares each score against 10 others, which is far cheaper than sorting 10 million. Calling `max` ten times scans everything ten times and needs care to skip earlier winners. `insort` shifts items on every insert.
            """,
        ),
        scenario(
            "A stock-tick service keeps prices in a sorted list using `bisect.insort` for each new tick. It handles 2,000 ticks a second fine at first, but once the list holds 5 million prices it falls behind. Why?",
            ["Finding the spot is O(log n), but inserting into a Python list shifts every item after it, which is O(n). Use a heap if you only need the min or max, or batch the ticks and sort",
             "`bisect` gets slower because it does a linear search on big lists",
             "`insort` sorts the whole list again on every call",
             "Python lists can't hold more than a million items efficiently"], 0,
            """
            Binary search finds the place fast, but a list is one block of memory, so putting something in the middle moves everything after it. On 5 million items that shifting is the real cost. `insort` doesn't re-sort, and `bisect` never searches linearly.
            """,
        ),
        fill(
            "Trains are sorted by departure time. Fill the `key=` so this prints the first train leaving at or after 10:00: `Duronto`.",
            """
            from bisect import bisect_left
            trains = [("06:10", "Shatabdi"), ("09:45", "Rajdhani"), ("10:30", "Duronto"), ("13:00", "Garib Rath")]
            i = bisect_left(trains, "10:00", key=____)
            print(trains[i][1])
            """,
            ["lambda t: t[0]", "lambda t: t[1]", "str", "len"], 0,
            """
            Since Python 3.10, `key=` lets bisect search a list of records by one field, and the value you search for is compared with that field. The departure time is `t[0]`. Searching by name compares `"10:00"` with train names, which aren't in order.
            """,
            expect="Duronto",
        ),
    ],
    "std-datetime": [
        predict(
            """
            from datetime import timedelta
            td = timedelta(minutes=90, seconds=3600)
            print(td, td.seconds, timedelta(days=1).seconds)
            """,
            ["2:30:00 9000 0", "2:30:00 9000 86400", "1:30:00 5400 0", "2:30:00 150 0"], 0,
            """
            A timedelta stores days, seconds and microseconds and tidies the rest, so 90 minutes plus an hour becomes 2:30:00. `.seconds` is only the seconds part after whole days are taken out, so one day has `.seconds == 0`. Use `.total_seconds()` for the full length.
            """,
        ),
        scenario(
            "Your API logs request time as `datetime.now() - start`. Some log lines show negative durations, and on-call can't explain them. What's going on?",
            ["The wall clock can jump (the server syncs its time over the network), so `now()` differences can go backwards. Measure durations with `time.perf_counter()` or `time.monotonic()`",
             "`datetime.now()` has a bug in Python that rounds microseconds",
             "The timedelta overflows after 24 hours",
             "Negative values mean the request was cached"], 0,
            """
            `datetime.now()` reads the wall clock, which the system can move forward or back at any moment. `perf_counter` and `monotonic` only ever go forward, which is what you want for 'how long did this take'.
            """,
        ),
        scenario(
            "A movie booking is stored in UTC as 18 Dec 2026, 20:00. The Indian user's e-ticket shows '18 Dec, 20:00', but the show is at 1:30 AM on 19 Dec their time. The code does `t.replace(tzinfo=ZoneInfo(\"Asia/Kolkata\"))` before printing. What's wrong?",
            ["`replace` only swaps the label and keeps 20:00. `t.astimezone(ZoneInfo(\"Asia/Kolkata\"))` converts the moment, giving 19 Dec 01:30",
             "India needs `pytz`, not `zoneinfo`",
             "The database should store local times instead of UTC",
             "`strftime` ignores time zones, so the format string is the bug"], 0,
            """
            `replace(tzinfo=...)` says 'this same clock reading, but in India', which is a different moment. `astimezone` keeps the moment and changes the clock reading. Storing in UTC is right; just convert for display.
            """,
        ),
        fill(
            "Fill the blank so the UTC booking time is shown in Indian time: `19 Dec 01:30`.",
            """
            from datetime import datetime, timezone
            from zoneinfo import ZoneInfo
            utc = datetime(2026, 12, 18, 20, 0, tzinfo=timezone.utc)
            ist = utc.____
            print(ist.strftime("%d %b %H:%M"))
            """,
            ['astimezone(ZoneInfo("Asia/Kolkata"))', 'replace(tzinfo=ZoneInfo("Asia/Kolkata"))', "astimezone(timezone.utc)", "replace(hour=1, minute=30)"], 0,
            """
            `astimezone` converts the same moment to India's clock, which is 5 hours 30 minutes ahead, rolling over to the next day. `replace(tzinfo=...)` keeps 20:00 and just relabels it. Setting the hour by hand keeps the wrong date.
            """,
            expect="19 Dec 01:30",
        ),
    ],
    "std-re": [
        predict(
            r"""
            import re
            print(re.split(r"(,)", "a,b"), re.split(r"\s*,\s*", "a , b,c"))
            """,
            ["['a', ',', 'b'] ['a', 'b', 'c']", "['a', 'b'] ['a', 'b', 'c']", "['a', ',', 'b'] ['a ', ' b', 'c']", "['a', 'b'] ['a ', ' b', 'c']"], 0,
            """
            When the split pattern has a capturing group, `re.split` keeps the separators in the result. Use `(?:...)` or no group if you don't want them. `\\s*` around the comma swallows the spaces, so the pieces come out clean.
            """,
        ),
        scenario(
            "A sign-up form checks names with `re.fullmatch(r\"(\\w+\\s?)*\", name)`. Someone pastes 40 letters followed by `!` and the web server hangs at 100% CPU. What happened?",
            ["Catastrophic backtracking: the nested repeats can split the letters in a huge number of ways, and the engine tries them all before failing. Use a simpler pattern like `\\w+(\\s\\w+)*`, limit the input length, or use an atomic group",
             "`fullmatch` is slow; switching to `match` fixes it",
             "The `!` character crashes the regex engine",
             "Python compiles the pattern on every call, which is the slow part"], 0,
            """
            `(\\w+\\s?)*` lets each letter belong to many different repeats, so a failing match tries an exponential number of splits. That's a ReDoS. Fix the pattern so each character can be matched only one way, and cap input length. Compiling is cached and cheap.
            """,
        ),
        scenario(
            "A teammate parses a cricket stats CSV with `re.split(\",\", line)`. Rows like `\"Dhoni, MS\",183,10773` come out with 4 fields instead of 3. What should they do?",
            ["Use the `csv` module, which understands quoted fields with commas inside",
             "Use `re.split(\", \", line)` with a space",
             "Use `line.split(\",\", 2)`",
             "Add `re.MULTILINE`"], 0,
            """
            CSV has quoting rules, and a regex split doesn't know them. `csv.reader` handles quotes, escaped quotes and newlines inside fields. Splitting on `", "` or limiting splits only works by luck on some rows.
            """,
        ),
        fill(
            "Fill the blank to pull the bank handle out of a UPI ID. It should print `okaxis`.",
            r"""
            import re
            m = re.fullmatch(r"(?P<user>[\w.]+)@(?P<bank>\w+)", "ravi.k@okaxis")
            print(m.____)
            """,
            ['group("bank")', "group(1)", "groups()", "group(0)"], 0,
            """
            Named groups can be read by name, which stays right even if you add groups later. `group(1)` is the first group, the user part. `group(0)` is the whole match, and `groups()` returns all groups as a tuple.
            """,
            expect="okaxis",
        ),
    ],
    "std-math": [
        predict(
            """
            import math
            x = float("nan")
            print(x == x, x in [x], math.isnan(x))
            """,
            ["False True True", "False False True", "True True True", "False False False"], 0,
            """
            NaN is never equal to anything, itself included, so `x == x` is False. But `in` checks identity first, and it's the very same object, so it's found. Always use `math.isnan` to test for NaN.
            """,
        ),
        scenario(
            "A bill-splitting app divides ₹1000 among 3 friends with floats and shows `333.33` each. The group total then reads ₹999.99 and users report a missing paisa. What's the right approach?",
            ["Work in `Decimal` (or whole paise as ints), round each share to 2 places, and give the leftover paisa to one person so the shares add up exactly",
             "Use `round(1000 / 3, 2)`, which fixes float error",
             "Show 3 decimal places so nothing is lost",
             "Use `math.fsum` to add the shares"], 0,
            """
            ₹1000 can't split into three equal paise amounts, so someone must pay 1 paisa more. Exact money types make that leftover visible and let you assign it on purpose. Rounding floats or adding them carefully still can't make three equal shares sum to 1000.00.
            """,
        ),
        scenario(
            "A delivery app reports average delivery time. Most orders take 25-40 minutes, but a few stuck in rain took 3 hours. The `mean` says 52 minutes, which looks wrong to the ops team. Which number better shows a typical order?",
            ["`statistics.median`, which isn't pulled up by a few extreme values",
             "`statistics.mean` with more decimal places",
             "`statistics.pstdev`, the population spread",
             "`max(times) / 2`"], 0,
            """
            The mean gets dragged by outliers; the median is the middle value and ignores how extreme the far ones are. Standard deviation measures spread, not a typical value. Report both median and a high percentile if you also care about the slow tail.
            """,
        ),
        fill(
            "A board game rolls a die 1000 times. Fill the blank so every face from 1 to 6 can come up and this prints `1 6`.",
            """
            import random
            rng = random.Random(7)
            rolls = [rng.____(1, 6) for _ in range(1000)]
            print(min(rolls), max(rolls))
            """,
            ["randint", "randrange", "uniform", "choice"], 0,
            """
            `randint(a, b)` includes both ends, so 6 can appear. `randrange(1, 6)` works like `range` and stops before 6, so the top face never shows. `uniform` gives decimals, and `choice` wants one sequence, not two numbers.
            """,
            expect="1 6",
        ),
    ],
    "std-os-sys": [
        predict(
            """
            import os, tempfile
            p = os.path.join(tempfile.mkdtemp(), "a", "b")
            os.makedirs(p)
            try:
                os.makedirs(p)
            except FileExistsError:
                print("exists")
            os.makedirs(p, exist_ok=True)
            print("ok")
            """,
            ["exists\nok", "ok", "exists\nError: FileExistsError", "Error: FileNotFoundError"], 0,
            """
            `makedirs` creates all the missing folders, but by default it complains if the last one already exists. `exist_ok=True` makes it safe to run again, which is what setup scripts usually want.
            """,
        ),
        scenario(
            "A student writes `setup.py` that does `os.environ[\"API_KEY\"] = key` and asks you to run it once 'so the key is saved'. Afterwards `echo $API_KEY` in the same terminal prints nothing. Why?",
            ["A process can only change its own environment and pass it to programs it starts. The terminal is the parent, so it never sees the change. Put the key in the shell profile or a `.env` file instead",
             "`os.environ` changes need `os.environ.save()`",
             "The key was saved but `echo` needs a restart of the computer",
             "Only `os.putenv` changes the parent shell"], 0,
            """
            Environment variables flow down, from parent to child, never back up. The Python process got a copy, changed it, and the copy vanished when it exited. `putenv` has the same limit, and there's no `save()`.
            """,
        ),
        scenario(
            "A CI step runs `python check_marks.py`. When it finds bad data it prints `ERROR: 3 invalid rows` and the function returns. The CI pipeline still shows green and deploys. What's missing?",
            ["A non-zero exit code: end with `sys.exit(1)` on failure, since CI only looks at the exit code, not the printed text",
             "Printing the error to `stderr` instead of `stdout` makes CI fail",
             "CI needs the word FAILED in capitals",
             "Raising a warning with `warnings.warn`"], 0,
            """
            CI decides pass or fail from the exit code: 0 is success, anything else is failure. A script that finishes normally exits with 0, whatever it printed. Writing to stderr or warning doesn't change the code.
            """,
        ),
        fill(
            "A server sets `LF_WORKERS=4` in its environment. Fill the blank so this prints `8`.",
            """
            import os
            os.environ["LF_WORKERS"] = "4"
            workers = ____
            print(workers * 2)
            """,
            ['int(os.getenv("LF_WORKERS", "1"))', 'os.getenv("LF_WORKERS", 1)', 'os.environ["LF_WORKERS"]', 'os.getenv("LF_WORKERS") or 1'], 0,
            """
            Environment variables are always strings, so without `int()` you get `"4" * 2`, which is `"44"`. A number as the default doesn't help when the variable is set, because the string value comes back.
            """,
            expect="8",
        ),
    ],
    "std-cli-logging": [
        predict(
            """
            import argparse
            p = argparse.ArgumentParser(prog="report")
            p.add_argument("--env", choices=["dev", "prod"])
            try:
                p.parse_args(["--env", "test"])
            except SystemExit as e:
                print("exit", e.code)
            """,
            ["exit 2", "exit 1", "Error: ValueError", "exit 0"], 0,
            """
            On bad arguments argparse prints a usage message to stderr and exits with code 2, the usual code for 'wrong usage'. It raises `SystemExit`, not `ValueError`, which is why tests catch `SystemExit`.
            """,
        ),
        predict(
            """
            import logging
            log = logging.getLogger("lf.s08.lazy")
            log.setLevel(logging.WARNING)

            class Big:
                def __str__(self):
                    print("formatted!")
                    return "big"

            log.debug("value %s", Big())
            log.debug(f"value {Big()}")
            """,
            ["formatted!", "formatted!\nformatted!", "(nothing)", "value big"], 0,
            """
            With `%s` and a separate argument, logging only builds the message if the level is enabled, so the first call skips the work. An f-string is built before `debug` is even called, so the second call formats it anyway, then throws it away.
            """,
        ),
        scenario(
            "You add `handler.setLevel(logging.DEBUG)` so a payment service shows debug logs, but still only warnings and errors appear. The logger was made with `logging.getLogger(\"payments\")` and nothing else was set. Why?",
            ["The logger itself is still at the default WARNING, so DEBUG messages are dropped before they reach the handler. Set `logger.setLevel(logging.DEBUG)` too",
             "Handlers ignore their own level",
             "DEBUG logs only show when Python runs with `-O`",
             "You must call `logging.basicConfig` after setting the handler level"], 0,
            """
            A message passes two gates: the logger's level first, then each handler's level. The logger (through the root) is at WARNING, so debug never gets as far as the handler.
            """,
        ),
        scenario(
            "An order-processing job catches errors with `except Exception as e: log.error(e)`. The log says only `'NoneType' object is not subscriptable`, and nobody can find which line failed. What should it use?",
            ["`log.exception(\"order failed\")` inside the `except`, which logs the message plus the full traceback",
             "`log.error(str(e))`",
             "`log.critical(e)`, which adds the traceback",
             "`print(e)` before logging"], 0,
            """
            `log.exception` is `log.error` with the traceback attached, so you see the file and line. Logging just `e` keeps only the message. A higher level like `critical` doesn't add a traceback; `exc_info=True` would.
            """,
        ),
        fill(
            "Fill the `action=` so the tool accepts both `--color` and `--no-color`, and this prints `False`.",
            """
            import argparse
            p = argparse.ArgumentParser()
            p.add_argument("--color", action=____, default=True)
            try:
                print(p.parse_args(["--no-color"]).color)
            except SystemExit:
                print("bad args")
            """,
            ["argparse.BooleanOptionalAction", '"store_true"', '"store_false"', '"store"'], 0,
            """
            `BooleanOptionalAction` (3.9+) creates the matching `--no-...` flag for you. With `store_true` or `store_false` only `--color` exists, so `--no-color` is an unknown argument and argparse exits.
            """,
            expect="False",
        ),
    ],
    "std-data-formats": [
        predict(
            """
            import sqlite3
            con = sqlite3.connect(":memory:")
            con.execute("CREATE TABLE pay (id TEXT PRIMARY KEY, amt INT)")
            try:
                with con:
                    con.execute("INSERT INTO pay VALUES ('T1', 100)")
                    con.execute("INSERT INTO pay VALUES ('T1', 200)")
            except sqlite3.IntegrityError:
                print("duplicate")
            print(con.execute("SELECT COUNT(*) FROM pay").fetchone()[0])
            """,
            ["duplicate\n0", "duplicate\n1", "1", "duplicate\n2"], 0,
            """
            `with con:` wraps the block in a transaction. The second insert breaks the primary key, so the whole block rolls back, the first insert included. That's what you want for payments: all or nothing.
            """,
        ),
        scenario(
            "A college portal stores passwords as `hashlib.sha256(pw.encode()).hexdigest()`. A security audit flags it. What should it do instead?",
            ["Use a slow, salted password hash such as `hashlib.scrypt`, bcrypt or Argon2, with a random salt per user",
             "Switch to `sha512`, which is longer",
             "Hash twice with sha256",
             "Store the passwords encrypted with a key in the code"], 0,
            """
            SHA-256 is built to be fast, so attackers can try billions of guesses per second, and with no salt the same password always gives the same hash. Password hashes are deliberately slow and salted. A longer or doubled fast hash is still fast, and a key in the code leaks with the code.
            """,
        ),
        scenario(
            "A Python service caches restaurant menus in Redis using `pickle.dumps`. A new team builds the order page in Node.js and can't read the cache. What's the sensible fix?",
            ["Store the menus as JSON, which every language can read. Pickle is a Python-only format",
             "Install a pickle reader in Node.js",
             "Use `pickle` protocol 0, which is plain text",
             "Base64-encode the pickle"], 0,
            """
            Pickle stores Python objects for Python, and loading it means trusting it fully. JSON is the shared format for data moving between services. Protocol 0 is readable text but still a Python pickle, and base64 only changes how the bytes look.
            """,
        ),
        fill(
            "Fill the placeholder so the query uses the named parameter safely and prints `Ravi`.",
            """
            import sqlite3
            con = sqlite3.connect(":memory:")
            con.execute("CREATE TABLE s (roll INT, name TEXT)")
            con.executemany("INSERT INTO s VALUES (?, ?)", [(7, "Asha"), (9, "Ravi")])
            row = con.execute("SELECT name FROM s WHERE roll = ____", {"roll": 9}).fetchone()
            print(row[0])
            """,
            [":roll", "'roll'", "{roll}", "%(roll)s"], 0,
            """
            sqlite3 uses `:name` for named parameters, and the value comes from the dict. `'roll'` is just the text roll, so no row matches. `{roll}` and `%(roll)s` are Python string formats that SQLite doesn't understand.
            """,
            expect="Ravi",
        ),
    ],
    "std-system-tools": [
        scenario(
            "A thumbnail service calls `subprocess.run([\"ffmpeg\", ...], check=True)`. On a fresh server it crashes with `FileNotFoundError: [Errno 2] No such file or directory: 'ffmpeg'`, and the team first thinks the video file is missing. What's really going on, and what helps?",
            ["`ffmpeg` isn't installed or isn't on PATH. Check with `shutil.which(\"ffmpeg\")` at startup and fail with a clear message",
             "The input video path is wrong; `check=True` reports it as FileNotFoundError",
             "`subprocess.run` needs `shell=True` to find programs",
             "The error means ffmpeg returned exit code 2"], 0,
            """
            When the program itself can't be found, Python raises `FileNotFoundError` before anything runs. A bad input file would make ffmpeg run and return a non-zero code, giving `CalledProcessError`. `shutil.which` finds the program the same way the OS does, so check it early.
            """,
        ),
        scenario(
            "Two CI jobs run the test suite at the same time on one machine. Both write to `/tmp/report.csv`, and tests fail at random with half-written files. What's the clean fix?",
            ["Use `tempfile.TemporaryDirectory()` (or pytest's `tmp_path`) so every run gets its own unique folder that's deleted afterwards",
             "Add `time.sleep(1)` before writing",
             "Name the file `/tmp/report2.csv` in the second job",
             "Open the file with mode `\"a\"` so both can write"], 0,
            """
            A fixed path is shared by everyone, so parallel runs trample each other. `tempfile` makes a fresh, private name each time and cleans it up. Sleeping just makes the clash rarer, and appending mixes both jobs' rows.
            """,
        ),
        predict(
            """
            import subprocess, sys
            try:
                subprocess.run([sys.executable, "-c", "import time; time.sleep(5)"], timeout=0.5)
            except subprocess.TimeoutExpired as e:
                print("timed out:", type(e).__name__)
            """,
            ["timed out: TimeoutExpired", "timed out: TimeoutError", "Error: TimeoutError", "(nothing)"], 0,
            """
            `timeout=` kills the child process when time runs out and raises `subprocess.TimeoutExpired`. It's not the built-in `TimeoutError`, so `except TimeoutError` would miss it. Always set a timeout when calling tools that could hang.
            """,
        ),
        order(
            "Arrange the lines (the import comes first) to write a file inside a temporary folder and show that the folder is cleaned up afterwards. It should print `True` then `after: False`.",
            ["import pathlib, tempfile",
             "with tempfile.TemporaryDirectory() as d:",
             '    p = pathlib.Path(d) / "notes.txt"',
             '    p.write_text("hi")',
             "    print(p.exists())",
             'print("after:", p.exists())'],
            """
            Inside the `with` block the folder and the file exist. When the block ends, `TemporaryDirectory` deletes the folder and everything in it, so the same path no longer exists. The path object `p` is still usable; it just points at nothing.
            """,
            expect="True\nafter: False",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

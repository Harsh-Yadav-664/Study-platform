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

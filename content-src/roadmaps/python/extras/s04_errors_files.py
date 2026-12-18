from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "err-exceptions": {
        "hook": hook(
            picture="An exception is a complaint passed up an office. The clerk can't fix it, so it goes to the manager, then the branch head. The first desk whose sign says it handles that kind of complaint deals with it. If no desk does, it reaches head office and the program stops. `finally` is locking the office at closing time, whatever happened that day.",
            remember="Catch only the errors you can actually fix. Let the rest travel up, and clean up in finally.",
        ),
        "checks": [
            scenario(
                "A payment webhook wraps its whole 40-line body in `try: ... except Exception: pass`. Customers now see orders marked paid, but stock is never reduced, and the logs show no errors at all. What's the most likely cause and the right fix?",
                ["The webhook is too slow; move the stock update to a background job",
                 "A bug in the stock-update lines raises, and the blanket `except` silently eats it; shrink the `try` to the risky call, catch specific errors and log with `logging.exception`",
                 "`except Exception` misses database errors; change it to a bare `except:`",
                 "Payment gateways send webhooks twice, so the second call undoes the stock change"], 1,
                "A wide `try` with `pass` turns every bug into silence: a `KeyError` in the stock code looks exactly like success. A bare `except:` would hide even more, including Ctrl+C.",
            ),
            order(
                "Arrange the lines to total an exam marks sheet where `AB` means absent. It should print `skip AB` and then `169`.",
                ['raw, total = ["78", "AB", "91"], 0',
                 "for r in raw:",
                 "    try:",
                 "        mark = int(r)",
                 "    except ValueError:",
                 '        print("skip", r)',
                 "    else:",
                 "        total += mark",
                 "print(total)"],
                "The `try` guards only `int(r)`. `else` adds the mark only when parsing worked, so a bug in the adding line could never be mistaken for a bad mark. `else` must come after `except`, or it's a syntax error.",
                expect="skip AB\n169",
            ),
            predict(
                """
                def fetch(items, i):
                    try:
                        return items[i]
                    except LookupError as e:
                        return type(e).__name__
                    finally:
                        print("checked", i)

                print(fetch([1], 5), fetch({}, "k"))
                """,
                ["IndexError KeyError\nchecked 5\nchecked k",
                 "checked 5\nchecked k\nLookupError LookupError",
                 "checked 5\nIndexError\nchecked k\nKeyError",
                 "checked 5\nchecked k\nIndexError KeyError"], 3,
                "`LookupError` catches both `IndexError` and `KeyError`, but `e` keeps its real class. Both calls finish (and run `finally`) before the outer `print` can print their results.",
            ),
        ],
    },
    "err-raise-custom": {
        "hook": hook(
            picture="A custom exception is a hospital using its own form, 'Insufficient balance', instead of a vague 'something failed'. When a low-level error gets translated into your form, `raise ... from e` staples the original lab report behind it. Whoever opens the file later sees both. `from None` throws the lab report in the bin.",
            remember="Raise a specific, clearly named error. Use `from e` to keep the original attached.",
        ),
        "checks": [
            scenario(
                "In a train-booking service, `book()` catches `sqlite3.IntegrityError` and does `raise SeatTakenError(f\"seat {seat} taken\") from None`. A week later on-call sees `SeatTakenError` for a seat that was free. The real failure was a duplicate booking ID, a different constraint. Why was this so hard to debug?",
                ["`from None` threw away the original `IntegrityError` and its message; `from e` would have shown which constraint failed",
                 "`SeatTakenError` should inherit from `BaseException` so it's logged",
                 "`IntegrityError` can't be caught; the database driver handles it",
                 "f-strings inside `raise` hide the traceback"], 0,
                "`from None` sets `__suppress_context__`, so the traceback shows only your translated error. `from e` keeps the cause chain, and the original message names the constraint. Translating the error is right; erasing the cause is the mistake.",
            ),
            fill(
                "Fill the blank so the config error keeps the parsing error as its direct cause, and this prints `bad port <- ValueError`.",
                """
                class ConfigError(Exception):
                    pass

                def read_port(cfg):
                    try:
                        return int(cfg["port"])
                    except (KeyError, ValueError) as e:
                        raise ConfigError("bad port") ____

                try:
                    read_port({"port": "80a"})
                except ConfigError as err:
                    print(err, "<-", type(err.__cause__).__name__)
                """,
                ["from None", "from KeyError", "from e", "from err"], 2,
                "`from e` stores the caught `ValueError` in `__cause__`. `from None` leaves `__cause__` as `None`, `from KeyError` blames the wrong error, and `err` doesn't exist yet inside `read_port`, so it raises `NameError`.",
                expect="bad port <- ValueError",
            ),
            predict(
                """
                try:
                    try:
                        {}["k"]
                    except KeyError:
                        raise ValueError("bad")
                except ValueError as e:
                    print(type(e.__context__).__name__, e.__cause__, e.__suppress_context__)
                """,
                ["KeyError KeyError True", "KeyError None False", "NoneType None False", "KeyError None True"], 1,
                "Raising inside `except` without `from` chains implicitly: `__context__` is the `KeyError`, but `__cause__` stays `None` and nothing is suppressed. Only `from` sets `__cause__` and `__suppress_context__`.",
            ),
        ],
    },
    "err-context-managers": {
        "hook": hook(
            picture="A `with` block is a library visit. At the counter the book is issued to you (`__enter__`). However you leave the building, by the main door, the fire exit or running out mid-sentence, you pass the returns desk and the book is taken back (`__exit__`). Nobody walks out still holding it.",
            remember="Whatever a with block opens, locks or changes is undone when the block ends, however it ends.",
        ),
        "checks": [
            scenario(
                "A report merger does `files = [open(p, encoding=\"utf-8\") for p in paths]`, where the user picks 1 to 200 paths. When path 57 doesn't exist, the script crashes and files 1 to 56 stay open. On the server this slowly leads to 'Too many open files'. What's the clean fix?",
                ["Add `encoding=\"utf-8\"` so `open` can't fail",
                 "Wrap the list comprehension in `try/except FileNotFoundError: pass`",
                 "Use `contextlib.ExitStack` and `stack.enter_context(open(p, ...))` for each path, so every file opened so far is closed on any failure",
                 "Call `gc.collect()` after the crash to close the files"], 2,
                "`ExitStack` is a `with` for a number of resources known only at runtime. Swallowing the error leaves the earlier files open and hides the missing path; garbage collection closes files at some unknown later time.",
            ),
            order(
                "Arrange a context manager that wraps printed output in a header and footer, so the footer prints even if the body fails. It should print the three lines `== Invoice ==`, `Total: 450`, `== end ==`.",
                ["from contextlib import contextmanager",
                 "@contextmanager",
                 "def section(title):",
                 '    print(f"== {title} ==")',
                 "    try:",
                 "        yield",
                 "    finally:",
                 '        print("== end ==")',
                 'with section("Invoice"): print("Total: 450")'],
                "Setup goes before `yield`, the body runs at `yield`, and cleanup sits in `finally` so it runs even when the body raises.",
                expect="== Invoice ==\nTotal: 450\n== end ==",
            ),
            predict(
                """
                from contextlib import ExitStack, contextmanager

                @contextmanager
                def conn(name):
                    print("open", name)
                    try:
                        yield name
                    finally:
                        print("close", name)

                with ExitStack() as stack:
                    names = [stack.enter_context(conn(n)) for n in "ab"]
                    print(names)
                """,
                ["open a\nopen b\n['a', 'b']\nclose a\nclose b",
                 "open a\nopen b\n['a', 'b']\nclose b\nclose a",
                 "open a\nclose a\nopen b\nclose b\n['a', 'b']",
                 "open a\nopen b\n[None, None]\nclose b\nclose a"], 1,
                "`enter_context` returns what the manager yields, so `names` holds the names. Like nested `with` blocks, `ExitStack` cleans up in reverse order: last opened, first closed.",
            ),
        ],
    },
    "files-text": {
        "hook": hook(
            picture="An open file is a notebook with a bookmark. Every read moves the bookmark forward, so after reading to the end a second read finds nothing until you flip back with `seek(0)`. The mode is what happens when you pick it up: `w` tears out every page first, `a` opens at the last page, `x` refuses if the notebook already exists.",
            remember="w wipes, a adds, x refuses to overwrite, b means bytes. Always use with and encoding='utf-8'.",
        ),
        "checks": [
            scenario(
                "A nightly job writes `report_2026-12-17.pdf` (binary data). If someone re-runs it by mistake in the morning, the finished report gets replaced by a half-written one. Which `open` call makes the re-run fail loudly instead?",
                ['`open(path, "wb")`', '`open(path, "ab")`', '`open(path, "xb")`', '`open(path, "r+b")`'], 2,
                "`x` creates the file and raises `FileExistsError` if it already exists; `b` is needed because a PDF is bytes. `wb` truncates the old report, `ab` tacks a second PDF onto the end, and `r+b` overwrites it from the start.",
            ),
            fill(
                "You wrote two rows into an in-memory file (it behaves like a file opened with `\"w+\"`) and now want to read the header back. Fill the blank so this prints `roll,mark`.",
                """
                import io
                f = io.StringIO()
                f.write("roll,mark\\n")
                f.write("21,88\\n")
                f.____
                print(f.readline().strip())
                """,
                ["flush()", "seek(0)", "read()", "tell()"], 1,
                "Writing leaves the position at the end, so any read returns `''` until you rewind. `flush()` only pushes buffered data out; it doesn't move the position.",
                expect="roll,mark",
            ),
            review(
                "An AI wrote this to bump the version in a config file. After one run, the file is completely empty. Why?",
                """
                def bump_version(path):
                    with open(path, "w+", encoding="utf-8") as f:
                        text = f.read()
                        f.seek(0)
                        f.write(text.replace("v1", "v2"))
                """,
                ["Line 4: `seek(0)` should be `seek(-1)` to write after the text",
                 "Line 5: you can't `write()` on a handle you've already read from",
                 "Line 2: `\"w+\"` empties the file the moment it opens, so `read()` gets `''`; use `\"r+\"` (and `f.truncate()` after writing)",
                 "Nothing is wrong"], 2,
                "`+` adds the other direction but keeps the base mode's behaviour: `w+` still truncates. `r+` keeps the contents. Call `truncate()` after writing in case the new text is shorter than the old.",
            ),
        ],
    },
    "files-pathlib": {
        "hook": hook(
            picture="A relative path is directions like 'second left, then the third house'. They only work from where you are standing (the working directory), not from where the directions were written (the script's folder). `Path(__file__).resolve().parent` is writing the directions from a fixed landmark instead.",
            remember="Relative paths start from where the program was launched. Anchor files on Path(__file__).resolve().parent.",
        ),
        "checks": [
            scenario(
                "When a user deletes their account on a photo app, cleanup must remove `uploads/u123/`, which holds thumbnails and subfolders. `Path(\"uploads/u123\").rmdir()` raises `OSError: Directory not empty`. What should the code use?",
                ["`folder.unlink(missing_ok=True)`",
                 "`folder.rmdir(parents=True)`",
                 "A loop over `folder.iterdir()` calling `unlink()` on each entry, then `rmdir()`",
                 "`shutil.rmtree(folder)`, after checking the resolved folder is inside the uploads base"], 3,
                "`rmdir()` only removes empty folders and `unlink()` only files. A flat `iterdir()` loop fails on the subfolders. `shutil.rmtree` deletes the whole tree, which is exactly why you confirm the path first.",
            ),
            order(
                "Arrange the lines to build the output path for an export: same file name, `.json` suffix, in a `reports` folder next to `exports`. It should print `/data/reports/sales_2026.json sales_2026`.",
                ["from pathlib import PurePosixPath as P",
                 'raw = P("/data/exports/sales_2026.csv")',
                 'out_dir = raw.parent.parent / "reports"',
                 'out = out_dir / raw.with_suffix(".json").name',
                 "print(out, out.stem)"],
                "`raw.parent` is `/data/exports`, so `parent.parent` is `/data`. `with_suffix` swaps only the last suffix and `.name` keeps just the file name to join onto the new folder.",
                expect="/data/reports/sales_2026.json sales_2026",
            ),
            review(
                "An AI added a path-traversal check to an upload handler. An attacker still writes to `/etc/cron.d/job` with the name `../../etc/cron.d/job`. Why?",
                """
                from pathlib import Path

                BASE = Path("/srv/uploads")

                def save(name: str, data: bytes) -> None:
                    target = BASE / name
                    if not target.is_relative_to(BASE):
                        raise ValueError("unsafe path")
                    target.write_bytes(data)
                """,
                ["Line 9: `write_bytes` follows symlinks; use `write_text`",
                 "Line 7: `is_relative_to` compares text only; `/srv/uploads/../../etc/...` starts with the base, so it passes. Call `.resolve()` on both paths first",
                 "Line 3: `BASE` must be a string, not a `Path`",
                 "Nothing is wrong"], 1,
                "`is_relative_to` is a pure string-level check and doesn't collapse `..`. Resolving turns the target into `/etc/cron.d/job`, which then fails the check.",
            ),
        ],
    },
    "files-json-csv": {
        "hook": hook(
            picture="JSON is a form with only a few kinds of boxes: text, number, yes/no, blank, list and labelled section. Anything else (a tuple, a set, a date) must be rewritten to fit a box, and every label is written as text. CSV is a spreadsheet printed as plain text: every cell comes back as text, and a comma inside a cell needs quotes around it.",
            remember="JSON keys come back as strings and tuples as lists. Every CSV value comes back as a string.",
        ),
        "checks": [
            scenario(
                "Your college attendance export writes student names in Hindi to a CSV with `encoding=\"utf-8\"`. Opened in Excel on Windows, the names show as `à¤°à¤¾à¤®`. In VS Code they look fine. What's the fix?",
                ['Pass `ensure_ascii=False` to `csv.writer`',
                 'Open the output file with `encoding="utf-8-sig"` so Excel sees a byte-order mark and reads it as UTF-8',
                 'Open the output file with `newline=""`',
                 'Write the file with `encoding="latin-1"`, which Excel uses by default'], 1,
                "The bytes are correct UTF-8; Excel just guesses a legacy encoding without a BOM. `utf-8-sig` adds one. `ensure_ascii` belongs to `json`, and `latin-1` can't encode Devanagari at all.",
            ),
            fill(
                "An API log is stored as JSON Lines: one JSON object per line. Fill the blank so this prints the total response time, `460`.",
                """
                import io, json
                log = io.StringIO('{"user": "asha", "ms": 120}\\n{"user": "ravi", "ms": 340}\\n')
                total = sum(json.____(line)["ms"] for line in log)
                print(total)
                """,
                ["load", "loads", "dumps", "JSONDecoder"], 1,
                "Each `line` is a string, so it needs `loads`. `load` expects a file object and calls `.read()` on it, and `dumps` goes the other way, from object to text.",
                expect="460",
            ),
            predict(
                """
                import csv, io
                buf = io.StringIO()
                w = csv.writer(buf, lineterminator="\\n")
                w.writerow(["Rao, K", 'said "hi"', 5])
                print(buf.getvalue().strip())
                """,
                ['Rao, K,said "hi",5',
                 '"Rao, K",said "hi",5',
                 '"Rao, K","said ""hi""",5',
                 '"Rao, K","said \\"hi\\"",5'], 2,
                "The writer quotes any field holding a comma or a quote, and escapes an inner quote by doubling it, not with a backslash. The number is written as-is.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.

_MORE = {
    "err-exceptions": [
        scenario(
            "A worker does `if os.path.exists(path): data = open(path).read()`. Another process cleans that folder, and the worker still crashes now and then with FileNotFoundError. What's the better pattern?",
            ["Check `exists` twice before opening",
             "Just try to open it and catch FileNotFoundError (EAFP), because the file can vanish between the check and the open",
             "Add `time.sleep(1)` after the check",
             "Use `os.path.isfile` instead of `exists`"], 1,
            "Look-before-you-leap leaves a gap between the check and the action, and another process can act in that gap. Trying and handling the error has no gap.",
        ),
        scenario(
            "A `try` block wraps 30 lines and ends in `except KeyError: return \"user not found\"`. A typo in a different dict key on line 25 now also shows 'user not found'. What's the fix?",
            ["Catch `Exception` instead",
             "Keep the try body small: wrap only the one lookup that can legitimately miss",
             "Add `else: raise` after the except",
             "Use `except KeyError as e: pass`"], 1,
            "A wide `try` catches errors you never meant to handle and gives them the wrong meaning. Put only the risky line inside, so other bugs still crash loudly.",
        ),
        predict(
            """
            def pay(amount):
                try:
                    if amount <= 0:
                        raise ValueError("bad amount")
                except ValueError as e:
                    return f"rejected: {e}"
                else:
                    return "paid"
                finally:
                    print("audit", amount)
            print(pay(0))
            print(pay(50))
            """,
            ["audit 0\nrejected: bad amount\naudit 50\npaid",
             "rejected: bad amount\naudit 0\npaid\naudit 50",
             "audit 0\nrejected: bad amount\npaid",
             "rejected: bad amount\npaid"], 0,
            "`finally` runs on the way out, even when the block returns, and before the caller gets the value. So `audit` prints before the outer `print` shows the result. `else` runs only when nothing was raised.",
        ),
        fill(
            "A parser must return None for bad text and for missing values. Fill the blank so this prints `[7, None, None]`.",
            """
            def parse(v):
                try:
                    return int(v)
                except ____:
                    return None
            print([parse(x) for x in ["7", "x", None]])
            """,
            ["(ValueError, TypeError)", "ValueError", "ValueError or TypeError", "TypeError"], 0,
            "To catch several types, give a tuple. Trap: `ValueError or TypeError` is just an expression that evaluates to `ValueError`, so the TypeError from `int(None)` escapes.",
            expect="[7, None, None]",
        ),
    ],
    "err-raise-custom": [
        scenario(
            "Your validation library raises `class BadEmailError(Exception)`. Apps that already handle bad input with `except ValueError:` don't catch it and crash. What's the best change?",
            ["Ask every app to add `except BadEmailError`",
             "Subclass the built-in: `class BadEmailError(ValueError)`, so old handlers catch it and new code can be specific",
             "Raise a plain `ValueError` and drop the custom class",
             "Subclass `BaseException` so nothing misses it"], 1,
            "A custom error that's a kind of ValueError works with both old and new handlers. `BaseException` is for things like Ctrl+C and would slip past normal `except Exception` handlers.",
        ),
        scenario(
            "A CSV import crashes with `ValueError: invalid literal for int() with base 10: 'NA'`, but there are 40,000 rows and no hint which one. You want to keep the original error and add the row number. What fits?",
            ["`e.add_note(f\"row {n}\")` in an except block, then a bare `raise`",
             "`raise ValueError(f\"row {n}\") from None`",
             "`print(n)` before every row",
             "Catch it and return an empty list"], 0,
            "`add_note` (3.11+) attaches extra lines that show up in the traceback, and bare `raise` keeps the original type and traceback. `from None` would hide the real cause.",
        ),
        predict(
            """
            class PaymentError(Exception):
                def __init__(self, order_id, reason):
                    super().__init__(f"{order_id}: {reason}")
                    self.order_id = order_id
            try:
                raise PaymentError("ORD7", "card declined")
            except PaymentError as e:
                print(e, e.order_id, e.args)
            """,
            ["ORD7: card declined ORD7 ('ORD7: card declined',)",
             "ORD7 card declined ORD7 ('ORD7', 'card declined')",
             "PaymentError ORD7 ()",
             "Error: TypeError"], 0,
            "Passing the message to `super().__init__` is what makes `str(e)` and `e.args` work. The extra attribute keeps the order id handy for code that handles it.",
        ),
        fill(
            "A base exporter says subclasses must write their own `export`. Fill the blank so this prints `todo: subclasses must implement export`.",
            """
            class Exporter:
                def export(self, rows):
                    raise ____("subclasses must implement export")
            try:
                Exporter().export([])
            except NotImplementedError as e:
                print("todo:", e)
            """,
            ["NotImplementedError", "NotImplemented", "ValueError"], 0,
            "`NotImplementedError` is the exception for 'not written yet'. Trap: `NotImplemented` is a special value for operator methods, not an exception, so calling it raises TypeError.",
            expect="todo: subclasses must implement export",
        ),
    ],
    "err-context-managers": [
        scenario(
            "Cleanup code removes a temp file that may already be gone: `try: os.remove(p)` / `except FileNotFoundError: pass`. A reviewer suggests a one-line `with`. Which one?",
            ["`with open(p): os.remove(p)`",
             "`with contextlib.suppress(FileNotFoundError): os.remove(p)`",
             "`with contextlib.nullcontext(): os.remove(p)`",
             "`with contextlib.closing(p): os.remove(p)`"], 1,
            "`suppress` ignores just the listed exception types inside the block, which says exactly what you mean. `nullcontext` does nothing and wouldn't stop the error.",
        ),
        scenario(
            "A unit test needs to check what `print_receipt()` prints, without changing that function. Which tool fits?",
            ["`with contextlib.redirect_stdout(io.StringIO()) as buf:` then read `buf.getvalue()`",
             "`with open(\"/dev/stdout\") as f:`",
             "`with contextlib.suppress(print):`",
             "Edit `print_receipt` to return its text instead"], 0,
            "`redirect_stdout` swaps `sys.stdout` for the block and puts it back after, even if the test fails. That's the 'temporary state' use of a context manager.",
        ),
        predict(
            """
            class Swallow:
                def __enter__(self):
                    return 42
                def __exit__(self, et, ev, tb):
                    print("cleanup")
                    return True
            with Swallow() as v:
                print(v)
                1 / 0
                print("after error")
            print("still running")
            """,
            ["42\ncleanup\nstill running",
             "42\ncleanup\nError: ZeroDivisionError",
             "<__main__.Swallow object>\ncleanup\nstill running",
             "42\nafter error\ncleanup\nstill running"], 0,
            "`as` gets whatever `__enter__` returns, here 42. The error skips the rest of the block, `__exit__` runs, and because it returns True, the error is swallowed.",
        ),
        fill(
            "`update` takes an optional lock. Fill the blank so a missing lock means 'no locking' and this prints `1 2`.",
            """
            from contextlib import nullcontext
            import threading
            def update(data, lock=None):
                with lock or ____:
                    data.append(1)
                return len(data)
            print(update([]), update([5], threading.Lock()))
            """,
            ["nullcontext()", "None", "nullcontext"], 0,
            "`nullcontext()` is a context manager that does nothing, perfect for 'optional' cases. `None` isn't a context manager, and the class itself without brackets isn't one either.",
            expect="1 2",
        ),
    ],
    "files-text": [
        scenario(
            "The app saves `config.json` by opening it with `\"w\"` and writing. A power cut mid-write left a half file, and now the app won't start. What's the safer way to save?",
            ["Write with `\"a\"` instead of `\"w\"`",
             "Write to a temp file in the same folder, then `os.replace(tmp, target)`",
             "Call `f.flush()` after each line",
             "Save the file twice in a row"], 1,
            "`os.replace` swaps the file in one step, so readers see either the old file or the new one, never half of one. Flushing doesn't help if the crash happens between flushes.",
        ),
        scenario(
            "A long-running bot appends to `bot.log`. In another terminal, `tail -f bot.log` shows nothing for minutes, then a big burst. Why?",
            ["`tail` only refreshes every few minutes",
             "Writes are buffered in memory first. Call `f.flush()` after important lines, or open with `buffering=1` for line buffering in text mode",
             "Appending is slower than writing",
             "The log file needs `encoding=\"ascii\"`"], 1,
            "Python collects small writes in a buffer and writes them in chunks. Flushing pushes them to the OS now. `os.fsync` goes further and forces them onto the disk.",
        ),
        predict(
            r"""
            import io
            f = io.StringIO("roll,mark\n101,88\n102,91\n")
            header = f.readline()
            pos = f.tell()
            rows = f.readlines()
            f.seek(pos)
            print(repr(header), len(rows), f.readline().strip())
            """,
            [r"'roll,mark\n' 2 101,88", "'roll,mark' 2 101,88", r"'roll,mark\n' 3 roll,mark", r"'roll,mark\n' 2 "], 0,
            "`readline` keeps the newline. `tell` saves the position after the header, `readlines` reads to the end, and `seek` jumps back so the next `readline` gives the first data row again.",
        ),
        order(
            "Save a config safely with an atomic replace. Arrange the lines so it prints `['config.json']` (only the final file is left in the folder).",
            ["import os, tempfile",
             "folder = tempfile.mkdtemp()",
             'target = os.path.join(folder, "config.json")',
             'tmp = target + ".tmp"',
             'with open(tmp, "w", encoding="utf-8") as f:',
             """    f.write('{"theme": "dark"}')""",
             "os.replace(tmp, target)",
             "print(sorted(os.listdir(folder)))"],
            "Write everything to the temp file and let `with` close it, then swap it into place. `os.replace` moves the temp file, so only `config.json` remains.",
            expect="['config.json']",
        ),
    ],
    "files-pathlib": [
        scenario(
            "`invoice.py` reads `Path(\"templates/invoice.html\")`. It works when you run it from the project folder, but the cron job (which starts in your home folder) fails with FileNotFoundError. What's the fix?",
            ["Tell cron to run as root",
             "Build the path from the script's own location: `Path(__file__).resolve().parent / \"templates\" / \"invoice.html\"`",
             "Use `os.path.join(\"templates\", \"invoice.html\")`",
             "Copy the templates folder into your home folder"], 1,
            "Relative paths are resolved against the working directory, which depends on how the program was started. Anchoring on `__file__` makes it point next to your code every time.",
        ),
        scenario(
            "A nightly export does `Path(\"exports/2026/dec\").mkdir()`. The first night it fails with FileNotFoundError (no `exports/2026`), and after a manual fix, the next night fails with FileExistsError. What's the right call?",
            ["`mkdir(parents=True, exist_ok=True)`",
             "`mkdir(mode=0o777)`",
             "`touch()` instead of `mkdir()`",
             "Wrap it in `try/except OSError: pass`"], 0,
            "`parents=True` creates missing parent folders and `exist_ok=True` makes a re-run harmless. Catching every OSError would also hide real problems like a full disk.",
        ),
        predict(
            """
            from pathlib import PurePosixPath as P
            p = P("/home/asha/photos/trip.jpg")
            print(p.parts[1], p.parents[1], p.with_stem("trip_small").name, p.anchor)
            """,
            ["home /home/asha trip_small.jpg /", "/ /home/asha/photos trip_small.jpg /", "home /home/asha/photos trip_small /home", "home /home trip_small.jpg /"], 0,
            "`parts` starts with the root `/`, so index 1 is `home`. `parents[0]` is the folder holding the file, and `parents[1]` is one level up. `with_stem` swaps the name and keeps `.jpg`.",
        ),
        fill(
            "Find every CSV under a reports folder, including subfolders. Fill the blank so this prints `['a.csv', 'b.csv']`.",
            """
            import tempfile
            from pathlib import Path
            root = Path(tempfile.mkdtemp())
            (root / "2026" / "dec").mkdir(parents=True)
            for name in ["2026/a.csv", "2026/dec/b.csv", "notes.txt"]:
                (root / name).write_text("x", encoding="utf-8")
            print(sorted(p.name for p in root.____("*.csv")))
            """,
            ["rglob", "glob", "iterdir"], 0,
            "`rglob` searches every subfolder. `glob(\"*.csv\")` only looks at the top level, where there are no CSVs. `iterdir` takes no pattern.",
            expect="['a.csv', 'b.csv']",
        ),
    ],
    "files-json-csv": [
        scenario(
            "An API does `json.dumps(order)` and crashes with `TypeError: Object of type datetime is not JSON serializable`. What's a clean fix?",
            ["Remove all dates from orders",
             "Pass `default=` a function that turns datetimes into ISO strings, like `lambda o: o.isoformat()`",
             "Use `pickle.dumps` instead",
             "Wrap the dict in `str()` before dumping"], 1,
            "JSON only knows a few types. `default=` is called for anything else, so you decide how it's written. ISO 8601 strings are the usual choice for dates.",
        ),
        scenario(
            "A teammate wants users to upload their saved settings as pickle files, because 'it handles any Python object'. What's the problem?",
            ["Pickle files are too large",
             "Loading a pickle can run arbitrary code, so an uploaded file could take over the server. Use JSON for anything from users",
             "Pickle doesn't support dicts",
             "Nothing, pickle is the standard for settings"], 1,
            "Unpickling can call any function the file asks for. Only unpickle data you created and trust. `json.loads` only builds plain data and is safe on untrusted input.",
        ),
        predict(
            r"""
            import csv, io
            data = io.StringIO("item,qty\npen,3\nink,2\n")
            rows = list(csv.DictReader(data))
            print(rows[0]["qty"] * 2, sum(int(r["qty"]) for r in rows))
            """,
            ["33 5", "6 5", "33 32", "Error: TypeError"], 0,
            "Every CSV field comes back as a string, so `\"3\" * 2` repeats it to `\"33\"`. Convert types yourself, like `int(r[\"qty\"])`, before doing maths.",
        ),
        fill(
            "Save a Hindi city name so the JSON file stays readable. Fill the blank so this prints `{\"city\": \"पुणे\"}`.",
            """
            import json
            print(json.dumps({"city": "पुणे"}, ____))
            """,
            ["ensure_ascii=False", "indent=0", "sort_keys=True"], 0,
            "By default, `json.dumps` escapes every non-ASCII character as `\\uXXXX`. `ensure_ascii=False` keeps the real letters. Still write the file with `encoding=\"utf-8\"`.",
            expect='{"city": "पुणे"}',
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

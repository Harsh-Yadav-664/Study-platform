from lib import concept, fill, hook, order, predict, review, scenario

EXTRAS = {
    "proj-cli": {
        "hook": hook(
            picture="A good command-line tool is a canteen counter. The counter (argparse) takes the order and checks it makes sense. The kitchen (your logic functions) cooks without ever talking to customers. The token you get back, 0 or not, tells the next person in the queue whether your order went through.",
            remember="Parse at the edge, keep the logic pure, and exit 0 only when it really worked.",
        ),
        "checks": [
            scenario(
                "Your `todo import tasks.csv` command prints `Error: bad row 14` but still exits with code 0. A teammate's script runs `todo import tasks.csv && notify-team \"tasks imported\"`. What happens, and what's the fix?",
                ["The `&&` stops the script because an error was printed; nothing to fix",
                 "The shell sees exit code 0, so it announces success; print errors to stderr and return a non-zero code like 1",
                 "`notify-team` runs only if the output is empty; print less",
                 "The script crashes because `&&` needs `shell=True`"], 1,
                "Shells, CI and schedulers judge success only by the exit code, not by what you print. Write the error to `sys.stderr` and `return 1` from `main` (via `raise SystemExit(main())`).",
            ),
            order(
                "Arrange the lines of `save` so a crash or power cut mid-write can never leave a half-written `tasks.json`.",
                ["def save(tasks, path):",
                 "    folder = os.path.dirname(path) or \".\"",
                 "    fd, tmp = tempfile.mkstemp(dir=folder, suffix=\".tmp\")",
                 "    with os.fdopen(fd, \"w\", encoding=\"utf-8\") as f:",
                 "        json.dump(tasks, f, indent=2)",
                 "    os.replace(tmp, path)"],
                "Write the whole file under a temporary name in the same folder, close it, then `os.replace` swaps it in one atomic step. Readers see either the old file or the new one, never half. The temp file must be on the same drive for the swap to be atomic.",
            ),
            review(
                "An AI wrote this logic function for the to-do app. You now want to reuse it in a small desktop version, where a wrong id should show a message, not close the window. What's the design problem?",
                """
                import sys

                def complete(tasks, task_id):
                    for t in tasks:
                        if t["id"] == task_id:
                            t["done"] = True
                            return t
                    print("No such task")
                    sys.exit(1)
                """,
                ["Line 6: dicts can't be changed inside a loop",
                 "Lines 8-9: logic code prints and exits; raise an exception (say `LookupError`) and let `main` print to stderr and return 1",
                 "Line 4: it should use `tasks.index(task_id)` instead of a loop",
                 "Nothing is wrong: exit code 1 is correct for a missing task"], 1,
                "Exiting from deep inside the logic means no caller, test or GUI can recover or reuse it. Raise, and keep printing and exit codes in the thin `main` layer; tests can then use `pytest.raises(LookupError)`.",
            ),
        ],
    },
    "proj-automation": {
        "hook": hook(
            picture="A careful moving crew walks through your house with a clipboard first, writing where every box will go, before lifting anything. They never stack a box on top of one with the same label, and they leave you the inventory so you can unpack or send things back.",
            remember="Preview first, never overwrite, log every move. Only then apply.",
        ),
        "checks": [
            fill(
                "`free_name` must never reuse a taken name. Fill the blank so this prints `bill (2).pdf notes.txt`.",
                """
                from pathlib import PurePath
                taken = {"bill.pdf", "bill (1).pdf"}
                def free_name(name):
                    p, n = PurePath(name), 1
                    candidate = name
                    while candidate in taken:
                        candidate = f"{p.stem} ({n}){____}"
                        n += 1
                    return candidate
                print(free_name("bill.pdf"), free_name("notes.txt"))
                """,
                ["p.name", "p.stem", "p.suffix", "p.parent"], 2,
                "`stem` plus a counter plus `suffix` rebuilds `bill (2).pdf`, keeping the extension last so the file still opens. Using `name` gives `bill (1)bill.pdf`, and `stem` drops the extension entirely.",
                expect="bill (2).pdf notes.txt",
            ),
            scenario(
                "Your script sorts 3,000 photos into `YYYY-MM` folders using `p.stat().st_mtime`. The photos were copied from an old phone to the laptop yesterday, and now every single photo lands in this month's folder. What's going on?",
                ["`st_mtime` is in milliseconds, so the year is computed wrong",
                 "The copy gave every file a fresh modification time; read the date taken from the photo's EXIF data instead (for example with Pillow)",
                 "Python caches `stat()` results, so all files share one time",
                 "Folders named `YYYY-MM` can't be created on Windows"], 1,
                "Modification time is when the file's bytes last changed on this disk, and many copy tools reset it. The camera stores the real capture date inside the file. `st_mtime` is in seconds, and `stat()` is not cached.",
            ),
            review(
                "An AI wrote this to sort a messy `Downloads` folder into one subfolder per extension. Which problem is real?",
                """
                import shutil
                from pathlib import Path

                def organise(root: Path):
                    for p in root.rglob("*"):
                        if p.is_file():
                            dest = root / p.suffix.lstrip(".").lower() / p.name
                            dest.parent.mkdir(exist_ok=True)
                            shutil.move(p, dest)
                """,
                ["Line 8: `mkdir` fails if the folder already exists",
                 "Line 9: `shutil.move` can't take `Path` objects",
                 "Line 7: `lstrip(\".\")` removes every dot from the name",
                 "Line 5: it moves files while `rglob` is still walking the tree, and two `report.pdf` files from different subfolders silently overwrite each other"], 3,
                "Collect `list(root.rglob(\"*\"))` before moving, and check `dest.exists()` with a free-name helper, because `shutil.move` replaces an existing file without asking. `exist_ok=True` handles existing folders and `shutil` accepts paths.",
            ),
        ],
    },
    "proj-scraping": {
        "hook": hook(
            picture="Scraping is reading a shop's price tags through its window. First ask whether they hand out a printed price list (an API). Don't press your nose to the glass five hundred times a minute. And remember the window display can be rearranged any morning, so your notes about where the tags sit will go stale.",
            remember="API first. Respect robots.txt and the terms. Then slow, cached, polite requests that expect the page to change.",
        ),
        "checks": [
            order(
                "Arrange the lines to follow \"next page\" links until there are none and collect every book title. It should print `['Godan', 'Gitanjali', 'Malgudi Days']`.",
                ["pages = {\"/books?p=1\": ([\"Godan\", \"Gitanjali\"], \"/books?p=2\"), \"/books?p=2\": ([\"Malgudi Days\"], None)}",
                 "url, titles = next(iter(pages)), []",
                 "while url:",
                 "    found, url = pages[url]",
                 "    titles.extend(found)",
                 "print(titles)"],
                "Real paginated sites work the same way: fetch a page, keep its items, and move to its next link until there isn't one. Start from the first page (dicts keep insertion order), fetch before `extend`, and let the loop stop on `None`.",
                expect="['Godan', 'Gitanjali', 'Malgudi Days']",
            ),
            scenario(
                "Your price tracker worked for six weeks. Today `soup.select_one(\".price\")` returns `None` for every product, but the status code is 200. What do you do first?",
                ["Switch the whole project to Playwright straight away",
                 "Add five retries with a longer timeout",
                 "Save the HTML your script received and open it: it may be a consent or bot-check page, or the site renamed its classes",
                 "Change the parser from `html.parser` to `lxml`"], 2,
                "You can't fix a selector without seeing what came back. A 200 can still be a cookie wall or block page, and redesigns rename classes. Retries fetch the same page again, and the parser choice doesn't change which classes exist.",
            ),
            predict(
                """
                from urllib.robotparser import RobotFileParser
                rp = RobotFileParser()
                rp.parse(["User-agent: *", "Disallow: /cart", "Crawl-delay: 2"])
                print(rp.can_fetch("pricebot", "https://shop.example/cart/42"),
                      rp.can_fetch("pricebot", "https://shop.example/products/42"),
                      rp.crawl_delay("pricebot"))
                """,
                ["True True None", "False False 2", "False True 2", "True False 2"], 2,
                "`Disallow: /cart` matches any path starting with `/cart`, product pages are allowed, and `Crawl-delay` asks for 2 seconds between requests. The `*` group applies to any bot without its own section, so `pricebot` gets these rules.",
            ),
        ],
    },
    "proj-databases": {
        "hook": hook(
            picture="A parameterised query is a bank deposit slip with fixed boxes. Whatever someone writes in the \"name\" box is read as a name, even if they write \"and also open the vault\". Building SQL with an f-string is letting the customer write the cashier's instructions themselves.",
            remember="Values go into ? placeholders, never into the SQL text.",
        ),
        "checks": [
            fill(
                "Count students from one city. Fill the blank so this prints `2`.",
                """
                import sqlite3
                con = sqlite3.connect(":memory:")
                con.execute("CREATE TABLE students (name TEXT, city TEXT)")
                con.executemany("INSERT INTO students VALUES (?, ?)",
                                [("Meera", "Pune"), ("Kabir", "Pune"), ("Tanvi", "Agra")])
                city = "Pune"
                n = con.execute("SELECT count(*) FROM students WHERE city = ?", ____).fetchone()[0]
                print(n)
                """,
                ["(city)", "city", "{city}", "(city,)"], 3,
                "Parameters must be a sequence of values: `(city,)` is a one-item tuple. `(city)` is just the string, which sqlite3 treats as four separate values (`P`, `u`, `n`, `e`) and raises `ProgrammingError`; a set isn't accepted at all.",
                expect="2",
            ),
            scenario(
                "A college portal lists 50 fee receipts per page with each student's name. The page takes 3 seconds, and the query log shows 51 queries per page load: one for the receipts, then one per receipt for its student. What's the fix?",
                ["Add an index on the receipts table's primary key",
                 "Load the students together with the receipts: a JOIN, or the ORM's eager loading (`select_related` in Django, `selectinload` in SQLAlchemy)",
                 "Cache each student lookup for one second",
                 "Show 10 receipts per page instead of 50"], 1,
                "That's the N+1 query problem: lazy loading fires one query per row. One JOIN (or one extra `IN` query) replaces 50 round trips. Smaller pages only shrink the symptom, and the primary key is already indexed.",
            ),
            predict(
                """
                import sqlite3
                con = sqlite3.connect(":memory:")
                con.execute("CREATE TABLE fees (amount INTEGER)")
                print(con.execute("SELECT SUM(amount), COUNT(*) FROM fees").fetchone())
                """,
                ["(0, 0)", "(None, None)", "(None, 0)", "None"], 2,
                "On an empty table `SUM` returns `NULL` (Python `None`) while `COUNT` returns 0. A dashboard doing `total + 100` would crash; write `COALESCE(SUM(amount), 0)` when you need a number.",
            ),
        ],
    },
    "proj-security": {
        "hook": hook(
            picture="Treat every outside input like a parcel from a stranger. You can read the label and weigh it (parse it as data), but you never plug it into the wall and switch it on (eval, pickle, a shell). And you don't tape your house key to the front door (secrets in code).",
            remember="Outside data is only ever data: parse it, check it, never run it.",
        ),
        "checks": [
            order(
                "Arrange the lines so `safe_path` refuses any upload name that escapes the uploads folder. It should print `/srv/uploads/cv.pdf`.",
                ["import posixpath",
                 "def safe_path(name, base=\"/srv/uploads\"):",
                 "    full = posixpath.normpath(posixpath.join(base, name))",
                 "    if not full.startswith(base + \"/\"):",
                 "        raise PermissionError(name)",
                 "    return full",
                 "print(safe_path(\"cv.pdf\"))"],
                "Normalise first so `..` is resolved, then check the prefix. Comparing with `base + \"/\"` matters: a plain `startswith(base)` would accept `/srv/uploads_old/secret`.",
                expect="/srv/uploads/cv.pdf",
            ),
            scenario(
                "The day before a release, `pip-audit` in CI fails: a library your app uses indirectly has a published vulnerability, and a fixed version exists. What's the right move?",
                ["Add `--ignore-vuln` for that ID so the release isn't delayed",
                 "Remove `pip-audit` from CI until after the release",
                 "Pin the current vulnerable version so nothing changes",
                 "Upgrade that package to the fixed version in your lock file, run the tests, and ship"], 3,
                "A fix exists, so take it: update the lock (for example `uv lock --upgrade-package NAME`) and let the tests prove nothing broke. Ignoring is only for when no fix exists and you've checked the vulnerable code path isn't reachable, written down with an expiry date.",
            ),
            review(
                "An AI wrote this password-reset token generator for a student portal. What's the problem?",
                """
                import random
                import string

                def reset_token(n=32):
                    chars = string.ascii_letters + string.digits
                    return "".join(random.choice(chars) for _ in range(n))
                """,
                ["Line 6: 32 characters is too short to be safe",
                 "Line 5: tokens must include punctuation to be secure",
                 "Line 6: the `random` module is predictable; an attacker who sees enough outputs can work out future tokens. Use `secrets.token_urlsafe(32)`",
                 "Nothing is wrong: the token is long and random"], 2,
                "`random` is a fast simulation generator whose internal state can be reconstructed from its outputs. `secrets` uses the operating system's cryptographic randomness, which is what security tokens need. Length and alphabet are fine here.",
            ),
        ],
    },
    "proj-ship": {
        "hook": hook(
            picture="Shipping an app is opening branches of a restaurant. The recipe book (your code and image) is identical in every branch. The address, supplier numbers and safe combination differ per branch and live in the manager's folder, not printed on the menu. An inspector can knock any time (the health check), and the kitchen keeps a logbook, not sticky notes.",
            remember="One image everywhere; config and secrets come from the environment; log, don't print.",
        ),
        "checks": [
            fill(
                "Your FastAPI container starts and its logs say \"Uvicorn running\", yet nothing outside the container can reach it. Fill the host in the Dockerfile's last line.",
                """
                CMD ["uvicorn", "main:app", "--host", ____, "--port", "8000"]
                """,
                ["\"127.0.0.1\"", "\"localhost\"", "\"0.0.0.0\"", "\"main\""], 2,
                "`127.0.0.1` and `localhost` accept connections only from inside the container itself. `0.0.0.0` listens on every interface, so the published port can reach the app. Uvicorn binds to `127.0.0.1` by default, which is why the app works on your laptop but not from outside a container.",
            ),
            scenario(
                "After deploying to a container platform, your app restarts every few minutes. The platform says the `/health` check timed out. Your `/health` handler queries the database and calls the payment gateway, which is slow today. What's the fix?",
                ["Make the liveness check cheap (the process is up and responding), and check dependencies in a separate readiness check with short timeouts",
                 "Remove the health check from the platform settings",
                 "Raise the health check timeout to five minutes",
                 "Restart the payment gateway from inside `/health`"], 0,
                "If liveness depends on a slow third party, the platform kills a healthy app and makes things worse. Keep liveness trivial; readiness can stop traffic while a dependency is down without restarts. Huge timeouts just hide a dead app longer.",
            ),
            predict(
                """
                import logging, io
                buf = io.StringIO()
                parent = logging.getLogger("lf14ship")
                parent.addHandler(logging.StreamHandler(buf))
                parent.setLevel(logging.INFO)
                child = logging.getLogger("lf14ship.payments")
                child.info("paid %s", 499)
                child.debug("raw gateway response")
                print(buf.getvalue().strip())
                """,
                ["", "paid 499\nraw gateway response", "INFO:lf14ship.payments:paid 499", "paid 499"], 3,
                "The child has no level, so it uses its parent's INFO and drops the debug line. Records propagate up to the parent's handler, which without a formatter prints just the message. This is why apps configure handlers once near the top and modules only call `getLogger(__name__)`.",
            ),
        ],
    },
}

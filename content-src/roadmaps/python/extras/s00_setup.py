from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "setup-run": {
        "hook": hook(
            picture="Python is a cook and your file is a recipe card. Hand over the whole card (a script) and the cook works quietly, serving only the dishes you asked to plate with `print`. Stand at the counter instead (the REPL) and every line you say gets an answer straight back.",
            remember="A script shows only what you print. The REPL echoes every expression.",
        ),
        "checks": [
            scenario(
                "A friend installed Python from python.org on Windows. Typing `python` in PowerShell opens the Microsoft Store, but `py --version` prints `Python 3.12.4`. What's going on?",
                ["The install is broken; uninstall and install Python from the Microsoft Store instead",
                 "PowerShell can't run Python; switch to Command Prompt",
                 "Python is installed but not on PATH; use `py`, or re-run the installer and tick Add python.exe to PATH",
                 "Python needs `pip install python` before the `python` command works"], 2,
                "The `py` launcher finds installed versions on its own, while `python` depends on PATH. When PATH has no Python, Windows falls back to a Store shortcut. Nothing is broken; the install just wasn't added to PATH.",
            ),
            fill(
                "A logging helper wants to print which module it lives in. When `json` is imported, which attribute holds the text `json`?",
                """
                import json
                print(json.____)
                """,
                ["__name__", "__file__", "__main__", "__doc__"], 0,
                "An imported module's `__name__` is its own name; only the file you run directly gets `\"__main__\"`. `__file__` is a path, and there's no `__main__` attribute at all.",
                expect="json",
            ),
            predict(
                """
                total = 5 * 4
                total + 1
                print(_)
                """,
                ["21", "20", "None", "Error: NameError"], 3,
                "`_` holding the last result is a REPL convenience. In a script, `total + 1` is computed and thrown away, and `_` was never assigned, so it's a `NameError`.",
                prompt="This is saved in `calc.py` and run with `python3 calc.py`. What happens?",
            ),
        ],
    },
    "setup-venv": {
        "hook": hook(
            picture="A virtual environment is a separate pencil box for each subject. Maths keeps its own compass, art keeps its own paints. If every subject borrowed from one shared drawer at home (the system Python), one sibling swapping a pen would ruin someone else's homework.",
            remember="One project, one environment. Rebuild it from the dependency files; never copy or commit it.",
        ),
        "checks": [
            scenario(
                "Your app works on your laptop. In CI it fails with `ImportError` from a library, because `requirements.txt` says `somelib>=2.0` and CI picked up a new release that removed a function you use. What would have prevented this?",
                ["Commit the `.venv` folder so CI uses the same files",
                 "Install from a lockfile (`uv.lock` or a fully pinned requirements file) in CI and locally",
                 "Run `pip install --upgrade -r requirements.txt` in CI",
                 "Remove the version and write just `somelib`"], 1,
                "A range lets every new install pick a different version. A lockfile records the exact versions that worked, so every machine installs the same set. A committed `.venv` won't even run on another OS.",
            ),
            order(
                "You just cloned a project on Linux. Arrange the commands to get it running in its own environment.",
                ["cd attendance-app",
                 "python3 -m venv .venv",
                 "source .venv/bin/activate",
                 "python -m pip install -r requirements.txt",
                 "python app.py"],
                "Enter the project, create the venv, switch to it, install into it, then run. Installing before activating would put packages in the wrong Python.",
            ),
            review(
                "An AI generated this `requirements.txt` for a data project. `pip install -r` fails. Why?",
                """
                requests
                numpy==1.26.4
                pandas>=2.0
                python==3.12
                """,
                ["Line 1: every line must pin a version",
                 "Line 3: `>=` isn't allowed in a requirements file",
                 "Line 4: Python isn't a pip package; the version belongs in `requires-python` in pyproject.toml",
                 "Nothing is wrong"], 2,
                "pip looks for a package called `python` and finds none. Unpinned names and ranges are legal (if risky). The interpreter version is chosen when you create the environment.",
            ),
        ],
    },
    "setup-tracebacks": {
        "hook": hook(
            picture="A traceback is a call-transfer log at a customer care centre. Your call went from reception to sales to billing, and billing hung up. The bottom line says why the call ended; the lines above only show who passed it along.",
            remember="Read the last line first, then the lowest frame in your own code.",
        ),
        "checks": [
            scenario(
                "A script that extracts the release year from movie titles works for most titles but sometimes crashes with `AttributeError: 'NoneType' object has no attribute 'group'` on this line. What's happening?",
                ["The `re` module isn't installed in this environment",
                 "The regex is invalid and Python can't compile it",
                 "`group` was renamed to `groups` in Python 3.12",
                 "For some titles the pattern finds no match, `re.search` returns None, and `.group()` is called on None"], 3,
                "An invalid regex or a missing module would fail on every title, not some. `'NoneType' object has no attribute` means a value you assumed existed is None; check the match before using it.",
                code='year = re.search(r"\\d{4}", title).group()',
            ),
            fill(
                "A shop form sends quantity as text. Fill the blank so a typo like `12a` shows a friendly message instead of crashing.",
                """
                form_value = "12a"
                try:
                    qty = int(form_value)
                except ____:
                    print("Please enter a whole number")
                """,
                ["TypeError", "ValueError", "KeyError", "SyntaxError"], 1,
                "`int` accepts strings, so the type is fine; it's the value `12a` that's bad, which is a `ValueError`. Catching `TypeError` lets the crash through.",
                expect="Please enter a whole number",
            ),
            predict(
                """
                def parse(row):
                    print("parsing", row)
                    return int(row)

                def total(rows):
                    s = 0
                    for r in rows:
                        s += parse(r)
                    return s

                print(total(["4", "x", "5"]))
                """,
                ["parsing 4\nparsing x\nparsing 5\nError: ValueError", "parsing 4\nError: ValueError",
                 "parsing 4\nparsing x\nError: ValueError", "Error: ValueError"], 2,
                "Everything before the failure really happens. `parse(\"x\")` prints first, then `int(\"x\")` raises, so `\"5\"` is never reached and `total` never returns.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks (Dec 2026)
# Appended AFTER every existing check of each topic, so saved check ids (<topic>#c<n>) never move.
from lib import concept  # noqa: E402

_MORE = {
    "setup-run": [
        scenario(
            "On Linux you add `#!/usr/bin/env python3` as the first line of `backup.py`. Running `./backup.py` says `Permission denied`, but `python3 backup.py` works. What's missing?",
            ["The file isn't executable yet: run `chmod +x backup.py` once",
             "The shebang must point at `/usr/bin/python`, not `env`",
             "Scripts with a shebang must be renamed to `backup.sh`",
             "It needs `sudo ./backup.py` because shebang scripts need root"], 0,
            "The shebang tells the system which interpreter to use, but the file also needs the execute bit. `chmod +x` sets it. `env python3` is the usual, portable shebang, and root has nothing to do with it.",
        ),
        scenario(
            "In VS Code, `import requests` is underlined with 'could not be resolved'. In the terminal, `.venv/bin/python app.py` runs fine. What's the fix?",
            ["Reinstall `requests` globally with `pip install requests`",
             "Pick the project's `.venv` interpreter with 'Python: Select Interpreter'",
             "Add `import sys; sys.path.append('.venv')` at the top of the file",
             "Delete `.venv` because VS Code can't use virtual environments"], 1,
            "VS Code checks imports with whichever interpreter it has selected, and it's looking at one without `requests`. Point it at `.venv`. Installing globally or hacking `sys.path` hides the real mismatch.",
        ),
        scenario(
            "You want to share a folder of PDF notes with a classmate on the same Wi-Fi for ten minutes, with nothing to install. Which command, run inside the folder, does it?",
            ["`python3 http.server 8000`",
             "`pip install http.server` then `http.server 8000`",
             "`python3 -m http.server 8000`",
             "`python3 -i http.server 8000`"], 2,
            "`-m` runs a standard library module as a script, and `http.server` serves the current folder. Without `-m`, Python looks for a file literally named `http.server`. It's built in, so there's nothing to pip install.",
        ),
        fill(
            "A report script should run `main()` only when started directly, not when a test imports it. Fill the blank so running it prints `report ready`.",
            """
            def main():
                print("report ready")

            if __name__ == ____:
                main()
            """,
            ['"__main__"', '"main"', "__main__", '"__name__"'], 0,
            "When you run a file directly, Python sets its `__name__` to the string `\"__main__\"`. Without quotes, `__main__` is just an unknown name, so you get a NameError.",
            expect="report ready",
        ),
        concept(
            "You're in the Python 3.13 REPL and type `exit` (no brackets), then press Enter. What happens?",
            ["It prints a hint telling you to type `exit()` instead",
             "The REPL closes, because 3.13's new REPL accepts `exit` and `quit` without brackets",
             "It raises `NameError: name 'exit' is not defined`",
             "Nothing, the REPL only closes on Ctrl+Z or Ctrl+D"], 1,
            "Up to 3.12, `exit` alone just printed a hint. The new REPL in 3.13 treats `exit` and `quit` as commands, so it closes. Ctrl+D (or Ctrl+Z then Enter on Windows) still works too.",
        ),
    ],
    "setup-venv": [
        scenario(
            "On a fresh Ubuntu 24.04 laptop, `pip install requests` fails with `error: externally-managed-environment`. What's the right move?",
            ["Add `--break-system-packages` so pip stops complaining",
             "Run `sudo pip install requests` to get past the permission check",
             "Make a project venv (`python3 -m venv .venv`) and install there",
             "Uninstall the system Python and install a new one"], 2,
            "The OS uses its own Python for system tools, so it blocks pip from changing it (PEP 668). A venv gives your project its own space. Forcing it with sudo or the break flag can break apt-managed tools.",
        ),
        scenario(
            "You clone a teammate's project. It has `pyproject.toml` and `uv.lock`, and no `requirements.txt`. What's the quickest way to run it with the exact locked versions?",
            ["`pip install -r uv.lock`",
             "`uv run python app.py`, which builds `.venv` from the lockfile and runs inside it",
             "`uv init`, then `uv add` each package again",
             "`python -m venv .venv` and guess the versions from `pyproject.toml`"], 1,
            "`uv run` syncs the environment to `uv.lock` before running, so you get the same versions your teammate tested. A lockfile isn't a requirements file, and re-adding packages would resolve fresh, newer versions.",
        ),
        scenario(
            "You want the `httpie` command-line tool available in every terminal, without adding it to any project's dependencies or to system Python. What fits best?",
            ["`pipx install httpie` (or `uv tool install httpie`)",
             "Add `httpie` to every project's `requirements.txt`",
             "`sudo pip install httpie` into system Python",
             "Copy `httpie` into your `.venv/bin` folder by hand"], 0,
            "pipx and `uv tool` give each CLI tool its own hidden venv and put the command on your PATH. Your projects stay clean and system Python stays untouched.",
        ),
        order(
            "Arrange the lines to read `pip freeze` output into a dict of pinned versions, printing `3 2.2.2`.",
            ['freeze = "numpy==1.26.4\\npandas==2.2.2\\nrequests==2.32.3"',
             'pairs = [line.split("==") for line in freeze.splitlines()]',
             "pins = dict(pairs)",
             'print(len(pins), pins["pandas"])'],
            "`pip freeze` writes one `name==version` line per package. Split into lines, split each on `==`, then turn the pairs into a dict. Each line needs the one before it.",
            expect="3 2.2.2",
        ),
    ],
    "setup-tracebacks": [
        scenario(
            "A cleaning script crashes. The traceback's last frames are deep inside `pandas/core/indexes/base.py`, ending in `KeyError: 'Price'`. One frame above them is your `clean.py`, line 14: `df[\"Price\"]`. Where do you start?",
            ["Report a bug to pandas, since the error was raised inside pandas",
             "Your line 14: the deepest frame in your own code. The column is probably named differently, like `price`",
             "The first frame at the top of the traceback",
             "Reinstall pandas, because its files show up in the traceback"], 1,
            "Library frames show where the error surfaced, not who made the mistake. Read bottom-up and stop at the deepest frame you wrote. A KeyError on a column almost always means the name or case doesn't match.",
        ),
        scenario(
            "A traceback shows a `KeyError`, then 'During handling of the above exception, another exception occurred:', then `AttributeError: 'NoneType' object has no attribute 'email'`. What does that tell you?",
            ["Python retried the code and it failed twice",
             "Only the AttributeError matters, so ignore the KeyError",
             "The code inside your `except` block crashed while handling the KeyError, so there are two bugs",
             "The two errors happened in two different threads"], 2,
            "That line means a second error was raised inside the handler for the first. Fix the handler (here it used a `None` user) and the original KeyError. Ignoring the first one hides the real cause.",
        ),
        predict(
            """
            stock = {"pen": 4}
            orders = ["pen"]
            print(stock.get("ink"))
            print(orders[1])
            print("done")
            """,
            ["None\nError: IndexError", "Error: KeyError", "None\nError: KeyError", "None\nNone\ndone"], 0,
            "`.get` returns `None` for a missing key instead of raising. Indexing a 1-item list at position 1 raises IndexError, so `done` never prints. KeyError would only come from `stock[\"ink\"]`.",
        ),
        fill(
            "You want a quick debug print that shows both the variable's name and its value. Fill the blank so this prints `gst=45.0`.",
            """
            total = 250
            gst = total * 0.18
            print(f"{gst____}")
            """,
            ["=", "!r", ":r", "=="], 0,
            "`=` inside an f-string is the debug specifier: it prints the expression text, `=`, then the value. `!r` gives just `45.0`, and `:r` isn't a valid float format, so it raises.",
            expect="gst=45.0",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

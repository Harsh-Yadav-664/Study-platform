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

from lib import card, concept, md, predict, review, topic

STAGE = {"no": 0, "id": "setup", "title": "Set up and run Python", "goal": "Run Python code, scripts and tools on your own machine."}

TOPICS = [
    topic(
        "setup-run", "Installing Python, the REPL and running scripts", "core", 2, 4, 15,
        covers=[
            "What the interpreter is (CPython) and that code is compiled to bytecode first",
            "Installing per OS: python.org, Windows 'Add to PATH' and the py launcher, macOS, Linux system Python",
            "Checking the version: python3 --version, py -3.13",
            "The REPL: >>> prompt, echoed values, _ for the last result, leaving it",
            "Python 3.13's new REPL: colours, multi-line editing, exit without parentheses",
            "Running a script: python3 file.py and the current working directory",
            "Scripts only show what you print",
            "python -m to run a module (pip, venv, http.server)",
            "-i, -c flags",
            "if __name__ == \"__main__\": guard",
            "Shebang line and chmod +x on macOS/Linux",
            "Choosing the interpreter in an editor (VS Code)",
        ],
        brief=md("""
            - Python code is run by an **interpreter**, usually **CPython**. It compiles your file to bytecode, then executes it.
            - Install from python.org. On Windows tick **Add python.exe to PATH**; the `py` launcher picks versions (`py -3.13`). On Linux, leave the system Python alone and install your own.
            - Check it: `python3 --version` (`python --version` on Windows).
            - Type `python3` alone to open the **REPL** (`>>>`). It echoes each expression's value; `_` holds the last one. Leave with `exit()` or Ctrl-D (Ctrl-Z, Enter on Windows). Since 3.13 plain `exit` works too.
            - Run a file: `python3 hello.py`. A script shows only what you `print`.
            - `python3 -m pip ...` runs a module as a program; `-i` drops into the REPL after the script ends.
            - `if __name__ == "__main__":` runs code only when the file is executed directly, not imported.
            - **Trap:** `2 + 3` shows `5` in the REPL but prints nothing in a script.
        """),
        deep=md("""
            ### What actually runs your code
            "Python" is a language; the program that runs it is the **interpreter**. The standard one is **CPython**, written in C. When you run a file, CPython first compiles it to **bytecode** (a compact instruction list), then a loop executes those instructions. Imported modules get their bytecode cached as `.pyc` files in `__pycache__/` so the next import skips compiling. So "interpreted vs compiled" is a false choice: Python compiles to bytecode, then interprets it.

            ### Installing
            - **Windows:** installer from python.org. Tick *Add python.exe to PATH*. You also get the `py` launcher: `py -3.13 script.py` picks a version, `py -0` lists installed ones.
            - **macOS:** the python.org installer or Homebrew (`brew install python`). The command is `python3`.
            - **Linux:** a system Python already exists and the OS depends on it. Don't upgrade or `sudo pip install` into it. Use your package manager's extra versions, or let `uv python install 3.13` manage one for you (next topic).

            Confirm with `python3 --version`. If it says "command not found", PATH is the problem, not Python.

            ### The REPL
            Running `python3` with no file opens the interactive prompt (Read-Eval-Print Loop):

            ```python
            >>> 7 * 6
            42
            >>> _ + 1          # _ is the last echoed value
            43
            >>> name = "Ada"   # assignments echo nothing
            >>> name
            'Ada'
            ```

            The REPL shows the **repr** of the value (note the quotes on `'Ada'`), which is not what `print` shows. Python 3.13 replaced the REPL: colour, editing a whole multi-line block with the arrow keys, and `exit`, `quit` and `help` work without parentheses. Use the REPL to try one idea in seconds; use a file for anything you want to keep.

            ### Running a script
            Save code in `hello.py` and run `python3 hello.py`. Paths inside the script, like `open("data.txt")`, are relative to the **current working directory** (where you ran the command), not to where the file lives. That is the usual cause of "it works in my editor but not in the terminal".

            ```python
            # hello.py
            price = 120
            price * 2            # evaluated, then thrown away
            print(price * 2)     # 240
            ```

            Useful flags:
            - `python3 -m module` runs an installed module as a program: `python3 -m pip install requests`, `python3 -m venv .venv`, `python3 -m http.server 8000`.
            - `python3 -i hello.py` runs the file, then opens the REPL with its variables still alive. Great for poking at a result.
            - `python3 -c "print(2**100)"` runs a one-liner.

            ### The main guard
            Every module has a `__name__`. Run directly, it is `"__main__"`; imported, it is the module's name. So:

            ```python
            def main():
                print("report built")

            if __name__ == "__main__":
                main()
            ```

            runs `main()` from the command line but not when another file does `import report`. Without the guard, importing a file to reuse one function would also run all its top-level code.

            ### Making a script executable (macOS/Linux)
            Put `#!/usr/bin/env python3` on line 1, run `chmod +x tool.py`, then `./tool.py` works. Windows ignores the shebang except through the `py` launcher.

            ### Editors
            In VS Code, install the Python extension and pick the interpreter (Command Palette, *Python: Select Interpreter*). Choosing the wrong one is why a package "is installed" yet `import` fails.

            Use it when: you start any new machine or project. Check the version, confirm the interpreter your editor uses, and keep the REPL open for quick experiments.
        """),
        interview=[
            card("Is Python compiled or interpreted?",
                 "Both. CPython compiles source to bytecode, caching it as `.pyc` files for imported modules, and then its virtual machine interprets that bytecode. It isn't compiled to native machine code ahead of time.",
                 twists=["You delete every `__pycache__` folder in a project. What breaks?",
                         "Why does the first import of a big module feel slower than the second run?"]),
            card("What does `if __name__ == \"__main__\":` do?",
                 "It runs the block only when the file is executed directly. Python sets `__name__` to `\"__main__\"` for the entry script and to the module's own name when it's imported, so the guard stops top-level work from running on import.",
                 twists=["`utils.py` has `print(__name__)` at the top. What does it print when run directly, and when imported by `app.py`?"]),
            card("Why prefer `python -m pip install x` over `pip install x`?",
                 "`python -m pip` uses the pip that belongs to that exact interpreter, so the package lands where that Python will find it. A bare `pip` is whichever one comes first on PATH, which may belong to another Python.",
                 twists=["`pip install requests` succeeds but `import requests` fails. Most likely cause?"], trap=True),
            card("Why does an expression show a value in the REPL but nothing in a script?",
                 "The REPL echoes the repr of every expression statement's result. A script evaluates the expression and discards it; only `print` (or other output calls) writes anything.",
                 twists=["The REPL shows `'hi'` but `print` shows `hi`. Why the quotes?"]),
        ],
        checks=[
            predict(
                """
                def main():
                    print("running main")

                if __name__ == "__main__":
                    main()
                print(__name__)
                """,
                ["running main\n__main__", "__main__", "running main\nmain", "Nothing"], 0,
                "Run directly, a module's `__name__` is `\"__main__\"`, so the guard calls `main()` and the last line prints `__main__`.",
            ),
            concept(
                "You run `python3 report.py` from your home folder. The script is in `~/work/` and calls `open(\"data.csv\")`. Where does Python look for `data.csv`?",
                ["In your home folder (the current working directory)", "In `~/work/`, next to the script", "In Python's install folder", "In every folder on PATH"], 0,
                "Relative paths resolve against the current working directory. Use `pathlib.Path(__file__).parent / \"data.csv\"` to anchor it to the script.",
            ),
            review(
                "An AI wrote `textutils.py`. Another file does `from textutils import slugify` and suddenly prints junk on startup. Why?",
                """
                import sys

                def slugify(text):
                    return text.lower().strip().replace(" ", "-")

                for arg in sys.argv[1:]:
                    print(slugify(arg))
                """,
                ["Line 6: the loop runs on import because there's no `if __name__ == \"__main__\":` guard",
                 "Line 1: `sys` must be imported inside the function",
                 "Line 4: `strip()` should come before `lower()`",
                 "Nothing is wrong"], 0,
                "Importing executes every top-level statement. Move the loop under the main guard so it only runs as a script.",
            ),
        ],
        docs="https://docs.python.org/3/using/cmdline.html",
    ),
    topic(
        "setup-venv", "Virtual environments, pip and uv", "core", 2, 5, 18,
        covers=[
            "Why isolate: per-project versions, no system pollution",
            "PEP 668 'externally-managed-environment' error",
            "python -m venv .venv, activate on macOS/Linux and Windows, deactivate",
            "Using .venv/bin/python without activating",
            "How a venv works: pyvenv.cfg, sys.prefix vs sys.base_prefix",
            "pip install / uninstall / list / show, version specifiers ==, >=, ~=",
            "pip freeze > requirements.txt and pip install -r",
            "Don't commit .venv; recreate it instead",
            "pyproject.toml as the project's dependency list",
            "uv: uv init, uv add, uv run, uv.lock, uv venv, uv pip, uv python install",
            "Lockfiles vs loose requirements: reproducible installs",
            "CLI tools in isolation: pipx / uv tool install",
        ],
        brief=md("""
            - A **virtual environment** is a private folder of packages for one project, so projects can't clash.
            - Create and use: `python3 -m venv .venv`, then `source .venv/bin/activate` (Windows: `.venv\\Scripts\\activate`). `deactivate` leaves.
            - Or skip activation: `.venv/bin/python app.py`.
            - Install: `python -m pip install requests==2.32.3`. `pip list`, `pip show`, `pip uninstall`.
            - Save and restore: `pip freeze > requirements.txt`, `pip install -r requirements.txt`.
            - Never commit `.venv`; it's rebuilt from the requirements.
            - Modern projects list dependencies in `pyproject.toml`. **uv** manages it fast: `uv init`, `uv add requests`, `uv run app.py`; `uv.lock` pins exact versions.
            - "externally-managed-environment" means you tried to install into the OS Python. Use a venv.
            - **Trap:** creating `.venv` but never activating it, so `pip` installs somewhere else.
        """),
        deep=md("""
            ### Why bother
            Project A needs `django==4.2`, project B needs `django==5.1`. One global install can't hold both. A **virtual environment** gives each project its own `site-packages` folder while sharing one Python install. Linux distros and Homebrew now mark their Python as **externally managed** (PEP 668), so `pip install` outside a venv fails with `error: externally-managed-environment`. That error is a nudge, not something to override with `--break-system-packages`.

            ### The standard way: venv + pip
            ```bash
            python3 -m venv .venv               # create
            source .venv/bin/activate           # macOS/Linux
            .venv\\Scripts\\activate              # Windows (PowerShell or cmd)
            python -m pip install requests      # installs into .venv
            deactivate                          # back to normal
            ```

            Activation only edits your shell's PATH so `python` and `pip` point into `.venv`. You can skip it by calling the interpreter directly: `.venv/bin/python app.py` (Windows: `.venv\\Scripts\\python app.py`). Scripts, cron jobs and Dockerfiles usually do this.

            How it works: the folder holds a `pyvenv.cfg` pointing at the base Python, plus a `bin/` (or `Scripts\\`) with a `python` link. When that python starts, it sees `pyvenv.cfg` and sets `sys.prefix` to the venv. Inside a venv, `sys.prefix != sys.base_prefix`:

            ```python
            import sys
            print(sys.prefix != sys.base_prefix)   # True inside a venv
            ```

            ### pip essentials
            - `pip install "pkg==1.2.3"` exact, `"pkg>=1.2"` minimum, `"pkg~=1.2"` compatible (>=1.2, <2.0).
            - `pip list` shows what's installed; `pip show pkg` shows version and location.
            - `pip uninstall pkg` removes it but not the things it pulled in.
            - `pip freeze > requirements.txt` writes every installed package with an exact version; `pip install -r requirements.txt` rebuilds it elsewhere.

            Always prefer `python -m pip` so pip matches the interpreter you mean.

            Add `.venv/` to `.gitignore`. A venv contains absolute paths and OS-specific binaries; it's cheap to recreate and useless on another machine.

            ### pyproject.toml and lockfiles
            `pyproject.toml` is the standard project file. Its `[project]` table has `dependencies = ["requests>=2.31"]`: the ranges your code accepts. A **lockfile** records the exact versions (and hashes) that were resolved, so every machine and CI run installs the same thing. `requirements.txt` from `pip freeze` is a crude lockfile.

            ### uv: the fast modern tool
            **uv** (by Astral, written in Rust) replaces pip, venv, pip-tools and pyenv in one binary and is many times faster.

            ```bash
            uv init myapp && cd myapp     # creates pyproject.toml
            uv add requests               # adds dependency, updates uv.lock, syncs .venv
            uv run main.py                # runs inside the project's .venv, creating it if needed
            uv python install 3.13        # downloads a managed Python
            uv venv && uv pip install x   # pip-style workflow if you prefer it
            ```

            Commit `pyproject.toml` and `uv.lock`; a teammate runs `uv sync` and gets the identical environment.

            ### Command-line tools
            Tools like `ruff` or `black` shouldn't live inside each project's dependencies unless the project needs them. `pipx install ruff` or `uv tool install ruff` gives each tool its own hidden venv and puts the command on PATH. `uvx ruff check .` runs one without installing.

            Use it when: always. Every project, even a weekend script, gets its own environment.
        """),
        interview=[
            card("What is a virtual environment and how does it work?",
                 "An isolated set of installed packages for one project. The `.venv` folder has a `pyvenv.cfg` and its own `python`; when that interpreter starts it sets `sys.prefix` to the venv, so imports look in the venv's `site-packages`. Activation just puts its `bin` first on PATH.",
                 twists=["Is activating a venv required to use it?",
                         "How can code tell at runtime that it's running inside a venv?"]),
            card("`requirements.txt`, `pyproject.toml`, lockfile: what's the difference?",
                 "`pyproject.toml` declares what the project needs, usually as ranges. A lockfile (`uv.lock`, or a fully pinned requirements file) records the exact resolved versions so installs are reproducible. A `requirements.txt` can be either, depending on whether it's pinned.",
                 twists=["Your app works locally but breaks in CI with the same `pyproject.toml`. What would have prevented it?"]),
            card("Why shouldn't you commit `.venv` to Git?",
                 "It's large, holds absolute paths and platform-specific binaries, and can be rebuilt exactly from the dependency files. Commit `pyproject.toml` and the lockfile instead.",
                 twists=["A teammate copies your `.venv` folder to their laptop and it fails. Why?"]),
            card("What does `~=1.4` mean in a version specifier?",
                 "Compatible release: `>=1.4, ==1.*`, so 1.4 up to but not including 2.0. `~=1.4.2` means `>=1.4.2, <1.5`.",
                 trap=True),
            card("What does `error: externally-managed-environment` mean and how do you fix it?",
                 "PEP 668: the OS or Homebrew owns that Python and blocks pip from changing it. Create a venv (or use `uv`/`pipx`) and install there; don't force it with `--break-system-packages`.",
                 twists=["Why is `sudo pip install` on Linux a bad idea even when it works?"]),
        ],
        checks=[
            review(
                "An AI wrote this setup script for a new teammate. What's wrong?",
                """
                python3 -m venv .venv
                pip install -r requirements.txt
                python app.py
                """,
                ["Line 2: the venv is never activated, so `pip` and `python` aren't the venv's",
                 "Line 1: the folder must be named `venv`, not `.venv`",
                 "Line 2: `-r` should be `-f`",
                 "Nothing is wrong"], 0,
                "Creating a venv doesn't switch to it. Activate it, or call `.venv/bin/python -m pip ...` and `.venv/bin/python app.py`.",
            ),
            concept(
                "Which file should you NOT commit to Git?",
                ["`.venv/`", "`pyproject.toml`", "`uv.lock`", "`requirements.txt`"], 0,
                "The venv is a build product. The other three describe how to rebuild it.",
            ),
            concept(
                "A dependency is written as `numpy~=1.26`. Which version can pip install?",
                ["1.26.4 or 1.30.0, but not 2.0", "Only 1.26.0", "Any version from 1.26 upward, including 2.x", "Anything below 1.26"], 0,
                "`~=1.26` means `>=1.26, <2.0`. Pin to the patch level (`~=1.26.4`) to stay within 1.26.x.",
            ),
            predict(
                """
                import sys
                inside = sys.prefix != sys.base_prefix
                print(type(inside).__name__)
                """,
                ["bool", "str", "NoneType", "Error: AttributeError"], 0,
                "`sys.prefix` and `sys.base_prefix` always exist; comparing them gives a `bool` that is `True` inside a venv.",
            ),
        ],
        docs="https://docs.python.org/3/library/venv.html",
    ),
    topic(
        "setup-tracebacks", "Reading tracebacks and debugging with print and breakpoint()", "core", 3, 5, 20,
        covers=[
            "Traceback anatomy: most recent call last, frames, final line is type and message",
            "Read bottom-up; find the deepest frame in your own code",
            "SyntaxError/IndentationError happen before any code runs",
            "Common exceptions: NameError, TypeError, ValueError, IndexError, KeyError, AttributeError, ZeroDivisionError, ModuleNotFoundError",
            "3.11+ carets pointing at the exact expression; 'Did you mean' suggestions; 3.13 coloured tracebacks",
            "Chained exceptions: 'During handling...' vs 'The above exception was the direct cause'",
            "print debugging with f\"{x=}\" and repr() to see hidden whitespace and types",
            "breakpoint() and pdb commands: n, s, c, p, l, w, q",
            "python -m pdb, post-mortem with pdb.pm(), PYTHONBREAKPOINT=0",
            "Debugging method: reproduce, read, hypothesise, shrink to a minimal case",
            "Don't hide errors with bare except",
        ],
        brief=md("""
            - A **traceback** lists the calls that led to an error, oldest first. The **last line** is the exception type and message: read it first.
            - Then go up to the deepest line that's in *your* code. That's usually where to fix it.
            - `SyntaxError` and `IndentationError` stop the file before anything runs.
            - Know the usual suspects: `NameError` (unknown name), `TypeError` (wrong type), `ValueError` (right type, bad value), `IndexError`, `KeyError`, `AttributeError`.
            - Since 3.11, `^^^^` marks the exact failing expression; Python also suggests "Did you mean ...?".
            - Print debugging: `print(f"{total=}")` prints `total=42`. Use `repr()` to see spaces and quotes.
            - `breakpoint()` pauses in the **pdb** debugger: `n` next, `s` step in, `p x` print, `c` continue, `q` quit.
            - **Trap:** wrapping code in `try: ... except: pass` hides the traceback you need.
        """),
        deep=md("""
            ### Anatomy
            ```text
            Traceback (most recent call last):
              File "shop.py", line 9, in <module>
                print(total_price(cart))
                      ^^^^^^^^^^^^^^^^^
              File "shop.py", line 5, in total_price
                return sum(item["price"] * item["qty"] for item in items)
                                           ~~~~^^^^^^^
            KeyError: 'qty'
            ```

            - Each `File ... line ... in ...` block is a **frame**: one function call in progress. The top is where the program started; the bottom is where it died.
            - The last line is the **exception type** and **message**. `KeyError: 'qty'` says some dict has no `'qty'` key.
            - The carets (3.11+) point at the exact sub-expression, so you know it's `item["qty"]`, not `item["price"]`.

            Read bottom-up: message, then the lowest frame in a file you wrote. Frames inside libraries are usually where your bad value *arrived*, not where it was created.

            ### What the common ones mean
            - `SyntaxError` / `IndentationError`: Python couldn't parse the file, so nothing ran. Look at the line shown *and the one above it* (an unclosed bracket often reports on the next line).
            - `NameError: name 'totl' is not defined. Did you mean: 'total'?`: typo or used before assignment.
            - `TypeError`: wrong type for the operation, e.g. `"3" + 4`, or calling a function with the wrong number of arguments.
            - `ValueError`: right type, unacceptable value, e.g. `int("abc")`.
            - `IndexError` / `KeyError`: missing position in a sequence / missing key in a dict.
            - `AttributeError: 'NoneType' object has no attribute 'strip'`: something you expected to be a value is `None`, often a function that forgot to `return`.
            - `ZeroDivisionError`, `ModuleNotFoundError` (wrong environment or a typo in the import).

            ### Chained tracebacks
            If an error happens while handling another, you get two tracebacks joined by *"During handling of the above exception, another exception occurred"*. If code did `raise NewError(...) from err`, the joiner says *"The above exception was the direct cause"*. The first traceback is usually the root cause.

            ### Print debugging, done well
            ```python
            name = "Ada "
            count = "3"
            print(f"{name=} {count=}")    # name='Ada ' count='3'
            ```

            The `=` specifier prints the expression and its **repr**, which exposes trailing spaces and the fact that `count` is a string, not a number. Plain `print(name)` would hide both. Print at the boundaries: what a function receives and what it returns.

            ### The debugger
            Put `breakpoint()` on a line and run normally. Execution pauses in **pdb**:

            - `p expr` print a value, `pp` pretty-print, `l` list surrounding code, `w` show the stack
            - `n` run the next line, `s` step into a call, `r` run until this function returns
            - `c` continue to the next breakpoint, `b 42` set one at line 42, `q` quit

            `python3 -m pdb script.py` starts under the debugger. After a crash in `python3 -i script.py`, run `import pdb; pdb.pm()` to inspect the frame that failed (post-mortem). `PYTHONBREAKPOINT=0` disables every `breakpoint()` without editing code. Editors (VS Code) give the same with clickable breakpoints.

            ### A method that works
            1. Reproduce it reliably.
            2. Read the last line and your deepest frame.
            3. Guess one cause, check one value (print or `p`).
            4. If still lost, shrink the input until the bug is a few lines.

            Never "fix" it with a bare `except:`. It hides this bug and the next one, and even swallows Ctrl-C.

            Use it when: anything goes wrong. Reading the traceback properly solves most bugs before you touch the debugger.
        """),
        interview=[
            card("How do you read a Python traceback?",
                 "Start at the last line for the exception type and message, then move up to the deepest frame in your own code; that's where the bad value is used. Frames above it show how you got there.",
                 twists=["The deepest frame is inside `pandas`. Is the bug in pandas?"]),
            card("`ValueError` vs `TypeError`?",
                 "`TypeError`: the operation doesn't support that type at all (`len(5)`, `\"a\" + 1`). `ValueError`: the type is fine but the value isn't (`int(\"abc\")`, `math.sqrt(-1)`).",
                 twists=["Which does `int([1, 2])` raise, and which does `int(\"1.5\")` raise?"], trap=True),
            card("Why does a missing closing bracket on line 10 report an error on line 11?",
                 "The parser keeps reading, expecting the bracket to close; it only fails when it reaches something that can't continue the expression. Modern Python often says `'(' was never closed` and points at the opener.",
                 twists=["Why does a `SyntaxError` on line 50 stop the `print` on line 1 from running?"]),
            card("What does `breakpoint()` do and how do you turn all of them off?",
                 "It calls `sys.breakpointhook()`, which starts pdb at that line by default. Setting the environment variable `PYTHONBREAKPOINT=0` makes every call a no-op; you can also point it at another debugger.",
                 twists=["You crash with no breakpoint set. How do you inspect the variables at the crash site?"]),
            card("What's the difference between 'During handling of the above exception' and 'The above exception was the direct cause'?",
                 "The first means a new error happened accidentally inside an `except` block (implicit chaining, `__context__`). The second means code deliberately wrote `raise New(...) from old` (`__cause__`).",
                 twists=["How do you hide the original exception from the traceback on purpose?"]),
        ],
        checks=[
            predict(
                """
                name = "Ada "
                count = "3"
                print(f"{name=} {count=}")
                """,
                ["name='Ada ' count='3'", "name=Ada  count=3", "Ada  3", "name='Ada' count=3"], 0,
                "The `=` specifier prints the expression text and the value's repr, so you can see the trailing space and that `count` is a string.",
            ),
            predict(
                """
                print("start")
                total = 10
                print(total + "5")
                print("end")
                """,
                ["start\nError: TypeError", "start\n105\nend", "start\n15\nend", "Error: TypeError"], 0,
                "Lines run in order until the error. `int + str` raises `TypeError`, so `start` is printed and `end` never is.",
            ),
            concept(
                "Which error is raised before a single line of the file runs?",
                ["`IndentationError`", "`NameError`", "`ZeroDivisionError`", "`KeyError`"], 0,
                "`IndentationError` is a kind of `SyntaxError`, found while parsing. The others happen while the code executes.",
            ),
            review(
                "An AI 'fixed' a crash in a report job like this. What's the real problem?",
                """
                def build_report(rows):
                    try:
                        total = sum(r["amount"] for r in rows)
                    except:
                        total = 0
                    return {"total": total}
                """,
                ["Line 4: bare `except` hides the real error and reports a wrong total of 0",
                 "Line 3: `sum` can't take a generator",
                 "Line 6: must return a tuple",
                 "Nothing is wrong"], 0,
                "Any bad row now silently turns the total into 0, and even Ctrl-C is swallowed. Catch the specific error you expect, or let it crash and read the traceback.",
            ),
        ],
        skill="py-errors",
        docs="https://docs.python.org/3/library/pdb.html",
    ),
]

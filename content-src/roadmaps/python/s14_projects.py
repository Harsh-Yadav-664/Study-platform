from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic

STAGE = {
    "no": 14,
    "id": "projects",
    "title": "Build real things",
    "goal": "Turn what you know into small, working programs other people can use.",
}

TOPICS = [
    # ------------------------------------------------------------------ CLI app
    topic(
        "proj-cli", "Project: a command-line to-do app, end to end", "core", 2, 6, 40,
        covers=[
            "plan the commands before writing code",
            "argparse with subcommands",
            "keep logic separate from input and output",
            "save data as JSON with an atomic write",
            "exit codes and error messages on stderr",
            "tests for the logic with pytest",
            "a [project.scripts] entry so it installs as a command",
        ],
        brief=md("""
            - Write the commands first: `todo add "buy milk"`, `todo list`, `todo done 2`.
            - Use `argparse` subparsers, one per command. `--help` comes free.
            - Put the rules (add, complete, list) in plain functions that take and return data. `main()` only parses arguments, calls them and prints.
            - Store tasks in a JSON file. Write to a temporary file, then `os.replace()` it over the old one so a crash never leaves half a file.
            - Errors go to `sys.stderr` with a non-zero exit code: `sys.exit(1)`.
            - Test the plain functions with pytest; they need no files or terminal.
            - Add `[project.scripts] todo = "todo.cli:main"` so `uv tool install .` gives a real `todo` command.
            - **Trap:** mixing `print` and `input` into your logic. It makes every function hard to test.
        """),
        deep=md("""
            A small CLI is the best first project: it uses files, data structures, functions, errors and tests, and you'll actually use it.

            ### Design the interface
            Write how you'll call it before any code:
            ```text
            todo add "Renew passport" --due 2026-12-20
            todo list            # open tasks
            todo list --all      # including done
            todo done 3
            ```

            ### Separate the core from the shell
            ```python
            # todo/core.py
            from dataclasses import dataclass, asdict

            @dataclass
            class Task:
                id: int
                text: str
                done: bool = False

            def add(tasks: list[Task], text: str) -> Task:
                if not text.strip():
                    raise ValueError("task text is empty")
                task = Task(id=max((t.id for t in tasks), default=0) + 1, text=text.strip())
                tasks.append(task)
                return task

            def complete(tasks: list[Task], task_id: int) -> Task:
                for t in tasks:
                    if t.id == task_id:
                        t.done = True
                        return t
                raise KeyError(task_id)
            ```
            These functions never touch the terminal or disk, so tests are one-liners. Note `max(..., default=0)`: ids stay unique even after deletions, which `len(tasks) + 1` wouldn't guarantee.

            ### Save safely
            ```python
            import json, os, tempfile
            from pathlib import Path

            def save(path: Path, tasks: list[Task]) -> None:
                fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    json.dump([asdict(t) for t in tasks], f, indent=2)
                os.replace(tmp, path)   # atomic on the same file system
            ```
            Writing straight to the real file risks an empty or truncated file if the program dies mid-write.

            ### The shell
            ```python
            # todo/cli.py
            import argparse, sys

            def main(argv: list[str] | None = None) -> int:
                p = argparse.ArgumentParser(prog="todo")
                sub = p.add_subparsers(dest="cmd", required=True)
                a = sub.add_parser("add"); a.add_argument("text")
                d = sub.add_parser("done"); d.add_argument("id", type=int)
                sub.add_parser("list").add_argument("--all", action="store_true")
                args = p.parse_args(argv)
                tasks = load(DATA)
                try:
                    if args.cmd == "add":
                        print(f"Added #{add(tasks, args.text).id}")
                    elif args.cmd == "done":
                        complete(tasks, args.id)
                    else:
                        for t in tasks:
                            if args.all or not t.done:
                                print(f"{t.id:>3} [{'x' if t.done else ' '}] {t.text}")
                except (ValueError, KeyError) as e:
                    print(f"todo: {e}", file=sys.stderr)
                    return 1
                save(DATA, tasks)
                return 0
            ```
            Passing `argv` makes `main` testable too: `main(["add", "x"])`. Returning an int and calling `sys.exit(main())` lets shells and scripts check success.

            ### Test it
            ```python
            def test_ids_stay_unique():
                tasks = []
                add(tasks, "a"); add(tasks, "b")
                tasks.pop(0)
                assert add(tasks, "c").id == 3
            ```

            ### Stretch goals
            Due dates with `datetime.date.fromisoformat`, colour output, a `--json` flag, storing data in the user's config folder (`platformdirs`), or switching storage to `sqlite3`.

            Use it when: you want a portfolio project that shows clean structure. Put it on GitHub with a README showing the commands.
        """),
        interview=[
            card("Why separate a CLI's core logic from argument parsing and printing?",
                 "The core can then be tested with plain inputs and outputs, reused from a web app or another script, and changed without touching the interface. The CLI layer becomes thin and boring, which is what you want.",
                 twists=["Your `add_task()` calls `input()` to confirm. What does that do to your tests?"]),
            card("How do you save a file so a crash can't corrupt it?",
                 "Write to a temporary file in the same directory, flush and close it, then `os.replace()` it over the original. The rename is atomic on the same file system, so readers see either the old file or the new one, never half of each."),
            card("Why should a CLI return non-zero exit codes on failure?",
                 "Shells, CI and other scripts check the exit code to know whether a command worked. `0` means success; anything else is failure. Printing an error but exiting 0 makes failures invisible to automation.",
                 twists=["A cron job runs your tool every night and \"never fails\", but the data is stale. What might be wrong?"]),
            card("How would you generate ids for new items?",
                 "Use one more than the current largest id (`max(..., default=0) + 1`) or a UUID. `len(items) + 1` breaks after a deletion, because it can reuse an id that still exists.",
                 trap=True),
        ],
        checks=[
            predict(
                'import argparse\n'
                'p = argparse.ArgumentParser(prog="todo")\n'
                'sub = p.add_subparsers(dest="cmd", required=True)\n'
                'd = sub.add_parser("done")\n'
                'd.add_argument("id", type=int)\n'
                'args = p.parse_args(["done", "7"])\n'
                'print(args.cmd, args.id + 1)',
                ["done 8", "done 71", "done 7", "Error: TypeError"], 0,
                "`type=int` converts the argument, so arithmetic works. Without it, `args.id` would be the string \"7\"."),
            review("An AI wrote the id logic for a to-do app. What goes wrong?",
                   'def add(tasks, text):\n    task = {"id": len(tasks) + 1, "text": text}\n    tasks.append(task)\n    return task',
                   ["Line 2: after deleting a task, a new task can reuse an id that still exists",
                    "Line 3: `append` is O(n)",
                    "Line 2: dict keys must be quoted differently",
                    "Nothing is wrong"], 0,
                   "With ids 1, 2, 3, deleting 1 leaves two tasks, so the next id is 3 again. Use `max(ids, default=0) + 1`."),
            concept("Why does `main()` take an `argv` parameter instead of reading `sys.argv` directly?",
                    ["So tests can call it with a list of arguments", "argparse requires it", "It makes the program faster", "So it works on Windows"], 0,
                    "`parse_args(None)` falls back to `sys.argv`, so real runs work, while tests pass their own list."),
        ],
        docs="https://docs.python.org/3/library/argparse.html",
    ),
    # ------------------------------------------------------------------ automation
    topic(
        "proj-automation", "Project: automate files and folders safely", "core", 2, 5, 30,
        covers=[
            "walk folders with pathlib (iterdir, rglob)",
            "sort files by extension or date into folders",
            "a --dry-run mode that only prints",
            "never overwrite: handle name clashes",
            "shutil.move/copy2 and Path.rename",
            "log what you changed so it can be undone",
            "schedule it with cron or Task Scheduler",
        ],
        brief=md("""
            - `Path("~/Downloads").expanduser()` then `.iterdir()` for one level or `.rglob("*")` for all.
            - Decide a destination per file, e.g. by `p.suffix.lower()` or the modified date from `p.stat().st_mtime`.
            - Always build a **dry run** first: print what would move, change nothing.
            - Before moving, check `dest.exists()`; add a counter like `report (1).pdf` instead of overwriting.
            - `shutil.move` works across drives; `copy2` keeps timestamps.
            - Write each move to a log (CSV or JSON) so you can undo it.
            - Run on a schedule with cron (Linux/macOS) or Task Scheduler (Windows).
            - **Trap:** testing on your real folder first. Run against a copy until the dry run looks right.
        """),
        deep=md("""
            Automation scripts are where Python saves most people the most time, and where a small bug can delete or scramble real files. The rule is: look before you touch.

            ### Plan the rules
            ```python
            from pathlib import Path

            RULES = {
                ".pdf": "Documents", ".docx": "Documents",
                ".jpg": "Images", ".png": "Images",
                ".zip": "Archives", ".csv": "Data",
            }

            def destination(src: Path, root: Path) -> Path | None:
                folder = RULES.get(src.suffix.lower())
                return root / folder / src.name if folder else None
            ```
            Lower-casing the suffix catches `PHOTO.JPG`. Returning `None` means "leave it alone"; unknown files are safer left in place.

            ### Never overwrite
            ```python
            def free_name(path: Path) -> Path:
                n, candidate = 1, path
                while candidate.exists():
                    candidate = path.with_name(f"{path.stem} ({n}){path.suffix}")
                    n += 1
                return candidate
            ```

            ### Dry run first
            ```python
            import shutil, csv, sys

            def organise(root: Path, apply: bool) -> None:
                moves = []
                for src in sorted(root.iterdir()):
                    if not src.is_file():
                        continue
                    dest = destination(src, root)
                    if dest is None:
                        continue
                    dest = free_name(dest)
                    moves.append((src, dest))
                    print(("MOVE " if apply else "would move ") + f"{src.name} -> {dest.relative_to(root)}")
                    if apply:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.move(src, dest)
                if apply:
                    with open(root / "moves.csv", "a", newline="") as f:
                        csv.writer(f).writerows((str(s), str(d)) for s, d in moves)

            organise(Path(sys.argv[1]).expanduser(), apply="--apply" in sys.argv)
            ```
            The default does nothing harmful; you opt in with `--apply`. The CSV log lets an undo script move each file back.

            ### Gotchas
            - `iterdir()` order isn't guaranteed; `sorted()` makes output repeatable.
            - Don't change a folder while iterating it with `rglob`; collect the list first.
            - Hidden and system files (`.DS_Store`, `desktop.ini`) should usually be skipped.
            - Paths with spaces and non-English names are fine with `pathlib`; don't build paths with string `+`.
            - On Windows, a file open in another program can't be moved; catch `PermissionError` and carry on.

            ### Scheduling
            On Linux or macOS, `crontab -e` and a line like `0 9 * * * /path/to/.venv/bin/python /path/organise.py ~/Downloads --apply`. On Windows, Task Scheduler runs the same command. Use full paths: scheduled jobs don't load your shell's settings.

            ### Other ideas with the same shape
            Rename photos by date taken, merge CSV exports into one report, back up a folder to a dated zip (`shutil.make_archive`), or clean files older than 30 days (with a dry run).

            Use it when: you do the same file chore every week. Start with dry runs and keep the log.
        """),
        interview=[
            card("Why give an automation script a dry-run mode?",
                 "It shows exactly what would change without changing anything, so you can catch a wrong rule before it moves or deletes real files. Making dry run the default and requiring `--apply` is safer still.",
                 twists=["Your organiser ran on the wrong folder. What two features would have limited the damage?"]),
            card("How do you avoid overwriting files when moving them?",
                 "Check whether the destination exists and pick a new name (like adding `(1)`) until it doesn't. Never rely on `shutil.move` to refuse; on most systems it silently replaces an existing file."),
            card("Why use `shutil.move` instead of `Path.rename`?",
                 "`rename` fails when source and destination are on different drives or file systems. `shutil.move` falls back to copy-and-delete in that case.",
                 twists=["The script works on your laptop but fails moving files to a USB drive. Why?"]),
            card("Why use absolute paths in a cron job?",
                 "Cron runs with a minimal environment and a different working directory, so relative paths, your virtual environment and shell aliases aren't there. Use the full path to the venv's Python and to every file."),
        ],
        checks=[
            predict(
                'from pathlib import Path\n'
                'p = Path("/home/asha/Downloads/Report.Final.PDF")\n'
                'print(p.suffix.lower(), p.stem, p.with_name(p.stem + " (1)" + p.suffix).name)',
                [".pdf Report.Final Report.Final (1).PDF", ".final.pdf Report Report (1).Final.PDF", ".pdf Report Report (1).PDF", "PDF Report.Final Report.Final (1)PDF"], 0,
                "`suffix` is only the last extension, `stem` is everything before it, and `with_name` keeps the folder."),
            review("An AI wrote this cleanup script. What's the most dangerous problem?",
                   'import os, time\n\ndef clean(folder, days=30):\n    cutoff = time.time() - days * 86400\n    for name in os.listdir(folder):\n        path = os.path.join(folder, name)\n        if os.path.getmtime(path) < cutoff:\n            os.remove(path)',
                   ["It deletes immediately with no dry run or log, and crashes on subfolders",
                    "Line 4: 86400 is the wrong number of seconds in a day",
                    "Line 5: `listdir` returns full paths, so `join` doubles them",
                    "Nothing is wrong"], 0,
                   "There's no preview and no record of what was removed, and `os.remove` raises on a directory. Add a dry run, skip non-files and log deletions."),
            concept("Your script should move files from `C:` to a USB drive `E:`. Which call works?",
                    ["shutil.move(src, dest)", "Path(src).rename(dest)", "os.rename(src, dest)", "Path(src).replace(dest)"], 0,
                    "The others are renames, which fail across drives. `shutil.move` copies then deletes when needed."),
        ],
        docs="https://docs.python.org/3/library/pathlib.html",
    ),

    # ------------------------------------------------------------------ desktop GUI
    topic(
        "proj-gui-tkinter", "Desktop apps with tkinter", "mastery", 1, 5, 28,
        covers=[
            "Tk() window, title, geometry and mainloop",
            "widgets: Label, Button, Entry, Text, Listbox, Checkbutton, Frame; ttk themed widgets",
            "layout: pack, grid (row, column, sticky, weight) and place; never mix pack and grid in one container",
            "callbacks: command=func without brackets, lambda for arguments, bind() with an event",
            "StringVar, IntVar and BooleanVar with textvariable, get() and set()",
            "messagebox dialogs",
            "why the window freezes: long work blocks mainloop; after(), threads and a queue",
            "tkinter isn't thread-safe: touch widgets only from the main thread",
            "when to build a web app instead; packaging with PyInstaller",
        ],
        brief=md("""
            - `root = tk.Tk()` makes the window; `root.title(...)`, `root.geometry("360x240")`; `root.mainloop()` runs it until closed.
            - Widgets: `Label`, `Button`, `Entry` (one line), `Text` (many lines), `Listbox`, `Checkbutton`, `Frame` (a container). `tkinter.ttk` has themed versions that look native.
            - Layout: `pack(side=..., fill=...)` stacks, `grid(row=, column=, sticky="ew")` makes tables, `place` uses coordinates. Use one manager per container.
            - `command=save` passes the function; `command=lambda: save(entry)` passes arguments. `widget.bind("<Return>", handler)` calls `handler(event)`.
            - `StringVar`/`IntVar`/`BooleanVar` link a value to widgets via `textvariable=`; read with `.get()`, write with `.set()`.
            - `messagebox.showinfo`, `showerror`, `askyesno` (returns `True`/`False`).
            - Long work inside a callback freezes the window. Use `root.after(ms, func)` for timers and a thread plus `queue.Queue` for slow jobs, updating widgets only from the main thread.
            - **Trap:** `command=save()` calls `save` once while building the window and gives the button its return value, `None`.
        """),
        deep=md("""
            ### The plain idea
            A tkinter program doesn't run top to bottom like a script. You build the window, then hand control to `mainloop()`, which waits for **events** (a click, a key, a timer) and calls the function you attached to each one. Your code only runs inside those callbacks, and while one is running, nothing else happens: no redraws, no clicks.

            ### A complete small app
            ```python
            import tkinter as tk
            from tkinter import messagebox

            def calculate():
                try:
                    marks = [float(x) for x in entry.get().split(",")]
                except ValueError:
                    messagebox.showerror("Marks", "Type numbers separated by commas")
                    return
                result.set(f"Average: {sum(marks) / len(marks):.1f}")

            root = tk.Tk()
            root.title("Marks average")

            tk.Label(root, text="Marks:").grid(row=0, column=0, padx=6, pady=6)
            entry = tk.Entry(root, width=30)
            entry.grid(row=0, column=1, padx=6, sticky="ew")
            tk.Button(root, text="Calculate", command=calculate).grid(row=1, column=1, sticky="e", padx=6)

            result = tk.StringVar(value="Average: -")
            tk.Label(root, textvariable=result).grid(row=2, column=0, columnspan=2, pady=6)

            root.columnconfigure(1, weight=1)   # column 1 stretches when the window is resized
            entry.bind("<Return>", lambda event: calculate())
            root.mainloop()
            ```

            - `Entry.get()` always returns a string, so convert and catch `ValueError`.
            - `grid` places widgets in rows and columns; `sticky="ew"` stretches one across its cell, and `columnconfigure(..., weight=1)` decides which column grows.
            - A `StringVar` linked through `textvariable` updates the label whenever you call `.set()`.
            - `bind` handlers receive an `event` argument; `command` callbacks receive none. That's why the lambda above takes `event`.

            ### Why windows freeze
            If `calculate` downloaded a file for 20 seconds, the window would turn grey and show "Not Responding", because `mainloop` can't process events until the callback returns. `time.sleep` inside a callback does the same. Two fixes:

            ```python
            import queue, threading

            results = queue.Queue()

            def start_sync():
                button.config(state="disabled")
                threading.Thread(target=lambda: results.put(upload_all()), daemon=True).start()
                root.after(100, check_done)

            def check_done():
                try:
                    msg = results.get_nowait()
                except queue.Empty:
                    root.after(100, check_done)    # look again in 100 ms
                    return
                status.set(msg)
                button.config(state="normal")
            ```

            - `root.after(ms, func)` schedules `func` on the event loop. Use it for clocks, countdowns and polling, never a `while True` loop with `sleep`.
            - Slow I/O goes in a **thread**, but tkinter is **not thread-safe**: only the main thread may touch widgets. The worker puts results in a `queue.Queue`, and an `after` loop on the main thread reads them.
            - Disabling the button stops impatient double clicks from starting a second upload.

            ### Gotchas you'll meet in labs
            - Mixing `pack` and `grid` in the same container raises a `TclError`. Mixing across different frames is fine.
            - `command=lambda: pick(i)` in a loop makes every button use the last `i`; write `lambda i=i: pick(i)`.
            - A `PhotoImage` created inside a function vanishes when the function returns, because only a local variable referred to it. Keep a reference, such as `label.image = img`.
            - `Text.get("1.0", "end")` includes a trailing newline; use `"end-1c"`. Text positions are `"line.column"`, lines from 1, columns from 0.
            - Create one `Tk()`; extra windows are `tk.Toplevel(root)`.
            - On Linux, `ModuleNotFoundError: No module named 'tkinter'` usually means the system package (for example `python3-tk`) isn't installed.
            - PyInstaller (`pyinstaller --onefile --windowed app.py`) bundles the app into one executable for people without Python.

            ### tkinter or a web app?
            tkinter ships with Python, starts instantly and suits small single-user tools: a file renamer, a lab calculator, a front end for your script. Choose a web app (Flask, FastAPI, Django) when several people share data, users are on phones, or you don't want to install anything on their machines. For large, polished desktop apps, teams often pick PySide6 (Qt).

            Use it when: you need a quick offline window for one user, or an exam or lab asks for a GUI in plain Python.
        """),
        interview=[
            card("Why does a tkinter window show \"Not Responding\" while a button's task runs?",
                 "The callback runs on the same thread as `mainloop`, so until it returns no events are processed and nothing redraws. Split the work with `root.after`, or run slow I/O in a thread that sends results back through a queue the main thread polls.",
                 twists=["Would calling `root.update()` inside the long loop be a proper fix?",
                         "Your countdown uses `while n: label.config(text=n); time.sleep(1)`. What does the user see?"]),
            card("What's wrong with `tk.Button(root, text=\"Save\", command=save())`?",
                 "The brackets call `save` immediately while the window is being built, and `command` gets its return value, usually `None`, so clicking does nothing. Pass `command=save`, or `command=lambda: save(doc)` when it needs arguments.",
                 twists=["Five buttons made in a loop with `command=lambda: pick(i)` all pick 4. Why, and what's the one-word fix?"], trap=True),
            card("`pack`, `grid` or `place`: when do you use each?",
                 "`pack` stacks widgets along a side, good for toolbars and simple columns. `grid` places them in rows and columns, good for forms. `place` uses exact coordinates and rarely survives resizing. One container uses one manager.",
                 twists=["A form raises `TclError` the moment it opens. The label uses `pack()` and the entry next to it uses `grid()`. Why?"]),
            card("Can a background thread update a tkinter `Label` directly?",
                 "It shouldn't: Tk is not thread-safe, and touching widgets from another thread can crash or corrupt the interface at random. The worker puts results on a `queue.Queue`, and the main thread reads it with a `root.after` polling loop.",
                 twists=["Why does code that updates a label from a thread sometimes work fine in testing and then crash for a user?"]),
            card("What is `StringVar` for?",
                 "It holds a value that widgets can share through `textvariable=`. Calling `.set()` updates every linked widget, and `.get()` reads what the user typed. `IntVar` and `BooleanVar` do the same for numbers and checkboxes.",
                 twists=["Why does `tk.StringVar()` raise `RuntimeError` when created before `tk.Tk()`?"]),
            card("When would you build a web app instead of a tkinter app?",
                 "When several users share data, people are on phones or different machines, or you can't install software for them. tkinter fits single-user offline tools and lab programs.",
                 twists=["A coaching centre wants 30 teachers to enter marks from laptops and phones into one record. Is tkinter a good choice?"]),
        ],
        checks=[
            scenario(
                "Your attendance app's \"Sync\" button uploads 400 records with `requests`, which takes about 20 seconds. The window turns grey, and impatient teachers click again, creating duplicate uploads. What's the right design?",
                ["Call `root.update_idletasks()` once before the upload starts",
                 "Disable the button, run the upload in a worker thread that puts its result on a `queue.Queue`, and poll the queue with `root.after` to update the label and re-enable the button",
                 "Run the upload in a thread that sets the status label's text itself when it finishes",
                 "Add `time.sleep(0)` inside the upload loop so the window can breathe"], 1,
                "The thread keeps the event loop free, the queue plus `after` keeps all widget changes on the main thread, and disabling the button blocks double uploads. Updating the label from the worker thread is the tempting shortcut, but tkinter isn't thread-safe.",
            ),
            fill(
                "Each \"Submit\" button should call `submit_marks(entry)` with its own entry when clicked. Fill the blank.",
                """
                entry = tk.Entry(form)
                entry.pack()
                tk.Button(form, text="Submit", command=____).pack()
                """,
                ["submit_marks(entry)", "submit_marks", "lambda entry: submit_marks(entry)", "lambda: submit_marks(entry)"], 3,
                "`command` needs a function to call later with no arguments. `submit_marks(entry)` runs once immediately, `submit_marks` alone would be called without its argument, and `lambda entry: ...` expects an argument the button never passes, so clicking raises `TypeError`.",
            ),
            order(
                "Arrange the lines so the window shows a status label above a Save button, and clicking Save changes the label to \"Saved\".",
                ["import tkinter as tk",
                 "root = tk.Tk()",
                 "status = tk.StringVar(value=\"Not saved\")",
                 "tk.Label(root, textvariable=status).pack()",
                 "tk.Button(root, text=\"Save\", command=lambda: status.set(\"Saved\")).pack()",
                 "root.mainloop()"],
                "The `Tk` root must exist before any `StringVar`, the variable before the label that shows it, and `pack` stacks widgets top to bottom in call order. `mainloop()` comes last because it doesn't return until the window closes.",
            ),
            review(
                "An AI wrote this to show a college logo in a lab assignment. The window opens with an empty space where the logo should be, and no error. Why?",
                """
                import tkinter as tk

                def show_logo(parent):
                    img = tk.PhotoImage(file="logo.png")
                    tk.Label(parent, image=img).pack()

                root = tk.Tk()
                show_logo(root)
                root.mainloop()
                """,
                ["Line 4: `PhotoImage` can't read PNG files",
                 "Line 5: images need `grid`, not `pack`",
                 "Line 4: `img` is a local variable, so the image is garbage-collected when `show_logo` returns; keep a reference such as `label.image = img`",
                 "Line 8: `show_logo` must be called after `mainloop()`"], 2,
                "Tk only borrows the image; when Python's last reference goes away, the picture data is freed and the label goes blank. `PhotoImage` reads PNG since Tk 8.6, and code after `mainloop()` runs only once the window closes.",
            ),
            concept(
                "What happens when this runs?",
                ["The label and the entry appear side by side",
                 "The entry is silently ignored",
                 "A `TclError` saying grid can't be used where pack already manages widgets",
                 "The label moves into row 0, column 0 automatically"], 2,
                "Within one container, pack and grid would fight over sizes, so Tk refuses. Put the label and entry in the same manager, or give each group its own `Frame`.",
                code="""
                import tkinter as tk
                root = tk.Tk()
                tk.Label(root, text="Name").pack()
                tk.Entry(root).grid(row=0, column=1)
                """,
            ),
            scenario(
                "In your notepad lab program, every time the user clicks Save and reopens the file, there's one more blank line at the end. Save does `f.write(text.get(\"1.0\", tk.END))`. What's the fix?",
                ["Use `text.get(\"0.0\", tk.END)` so lines start at zero",
                 "Use `text.get(\"1.0\", \"end-1c\")`, because the Text widget always adds a newline at the end",
                 "Open the file with `newline=\"\"`",
                 "Call `text.strip()` on the widget before saving"], 1,
                "A Text widget always ends with a newline, and `\"end\"` includes it. `\"end-1c\"` stops one character earlier. Lines are numbered from 1, so `\"0.0\"` isn't the fix, and the widget itself has no `strip` method.",
            ),
            concept(
                "A coaching institute wants 30 teachers to enter marks from their laptops and phones into one shared record that parents can view. What should you build?",
                ["A tkinter app copied onto every laptop, each saving to a local CSV",
                 "A tkinter app packaged with PyInstaller for phones",
                 "A web app (Flask, FastAPI or Django) with a database and logins",
                 "A tkinter app that emails the CSV to the admin after each change"], 2,
                "Many users, phones and shared data are exactly what web apps are for: one server, one database, any browser. tkinter doesn't run on phones, and local CSVs on 30 laptops drift apart.",
            ),
        ],
        docs="https://docs.python.org/3/library/tkinter.html",
        hook=hook(
            picture="A tkinter app is a shop with one shopkeeper. Customers (clicks, key presses, timers) queue at the counter, and the shopkeeper serves them one at a time. If one customer's order takes twenty minutes, everyone else waits and the shop looks closed. So long jobs go to a helper in the back room, who leaves a note on the counter when done.",
            remember="One thread runs the window. Keep callbacks short, use after() and a worker thread for slow work.",
        ),
    ),

    # ------------------------------------------------------------------ scraping
    topic(
        "proj-scraping", "Project: collect data from websites responsibly", "interview", 2, 6, 35,
        covers=[
            "check for an official API or data download first",
            "robots.txt, terms of use and personal data",
            "fetch with httpx: timeouts, headers, status codes",
            "parse HTML with BeautifulSoup and CSS selectors",
            "rate limiting and caching",
            "pagination",
            "pages built by JavaScript need a browser tool (Playwright)",
            "save results to CSV",
        ],
        brief=md("""
            - First look for an **API** or a download link; it's faster, more stable and clearly allowed.
            - Read `robots.txt` and the site's terms. Don't collect personal data you have no right to.
            - Fetch with `httpx.get(url, timeout=10)`, check `r.raise_for_status()`, and send a real `User-Agent` that says who you are.
            - Parse with BeautifulSoup: `soup.select("article h2 a")` uses CSS selectors.
            - Wait between requests (`time.sleep(1)`) and cache pages while developing so you don't fetch them repeatedly.
            - Follow "next page" links until there are none.
            - If the HTML you fetch is empty but the browser shows data, the page uses JavaScript: find its JSON API or use Playwright.
            - **Trap:** firing hundreds of requests in a tight loop. It can overload a small site and get you blocked.
        """),
        deep=md("""
            Scraping is useful for research, price tracking and personal datasets. It's also easy to do rudely or against a site's rules, so the order of steps matters.

            ### 1. Is there a better source?
            Many sites offer an API, RSS feed or CSV export. Check the page footer, developer docs, or the browser's network tab: the data often arrives as JSON you can request directly, which is far easier than parsing HTML.

            ### 2. Are you allowed?
            - `robots.txt` (at the site root) says which paths automated clients should avoid. `urllib.robotparser` reads it.
            - The terms of service may forbid scraping or commercial reuse.
            - Personal data (names, emails, profiles) has legal protections in many places (GDPR in the EU, India's DPDP Act). Avoid collecting it unless you clearly have a basis to.
            - Copyrighted content can't just be republished.

            ### 3. Fetch politely
            ```python
            import time, httpx

            client = httpx.Client(
                headers={"User-Agent": "price-notes/0.1 (personal project)"},
                timeout=10,
                follow_redirects=True,
            )

            def get(url: str) -> str:
                r = client.get(url)
                r.raise_for_status()
                time.sleep(1)          # one request per second at most
                return r.text
            ```
            A timeout stops one slow page from hanging your script forever. `raise_for_status()` turns 404 and 500 responses into exceptions instead of silently parsing an error page.

            ### 4. Parse
            ```python
            from bs4 import BeautifulSoup

            def parse_books(html: str) -> list[dict]:
                soup = BeautifulSoup(html, "html.parser")
                rows = []
                for card in soup.select("article.book"):
                    title = card.select_one("h3 a")
                    price = card.select_one(".price")
                    if title and price:
                        rows.append({"title": title["title"], "price": price.get_text(strip=True)})
                return rows
            ```
            `select_one` returns `None` when nothing matches, so check before using it: real pages are messy and layouts change.

            ### 5. Pagination and saving
            ```python
            import csv
            from urllib.parse import urljoin

            url, rows = START_URL, []
            while url:
                html = get(url)
                rows += parse_books(html)
                nxt = BeautifulSoup(html, "html.parser").select_one("li.next a")
                url = urljoin(url, nxt["href"]) if nxt else None

            with open("books.csv", "w", newline="", encoding="utf-8") as f:
                w = csv.DictWriter(f, fieldnames=["title", "price"])
                w.writeheader(); w.writerows(rows)
            ```
            `urljoin` turns relative links like `page-2.html` into full URLs.

            ### JavaScript-heavy pages
            If `r.text` lacks the data you see in the browser, it's rendered by JavaScript. Look for the JSON request in the network tab first. Otherwise Playwright drives a real browser: slower and heavier, so use it only when needed.

            ### Practise legally
            Sites built for practice, such as books.toscrape.com and quotes.toscrape.com, exist so you can try all of this without worrying.

            Use it when: no API exists, the site allows it, and you'll run it gently. Keep scrapers small and expect to fix selectors when the site changes.
        """),
        interview=[
            card("What do you check before scraping a website?",
                 "Whether there's an API or export, what `robots.txt` and the terms of service allow, and whether the data includes personal or copyrighted content. Then plan a polite request rate.",
                 twists=["The data is public and robots.txt allows it, but each item has a person's email. Any concerns?"]),
            card("Your scraper gets the page but the data isn't in the HTML. Why?",
                 "The page builds its content with JavaScript after loading. Check the browser's network tab for the JSON request it makes and call that, or use a browser automation tool like Playwright.",
                 twists=["`r.status_code` is 200 and `r.text` is long, yet `select()` finds nothing. List two possible causes."]),
            card("Why set a timeout and call `raise_for_status()`?",
                 "Without a timeout, one stalled connection can hang the script forever. Without `raise_for_status()`, a 404 or 500 error page gets parsed as if it were data, giving silent wrong results."),
            card("How do you avoid being blocked or causing harm while scraping?",
                 "Limit the request rate, identify your client honestly, cache responses during development, back off on 429 or 503 responses, and only fetch what you need. Never try to get around blocks, logins or CAPTCHAs.",
                 trap=True),
        ],
        checks=[
            predict(
                'from urllib.parse import urljoin\n'
                'print(urljoin("https://books.example/catalogue/page-1.html", "page-2.html"))\n'
                'print(urljoin("https://books.example/catalogue/page-1.html", "/about"))',
                ["https://books.example/catalogue/page-2.html\nhttps://books.example/about",
                 "https://books.example/page-2.html\nhttps://books.example/catalogue/about",
                 "page-2.html\n/about",
                 "https://books.example/catalogue/page-1.html/page-2.html\nhttps://books.example/about"], 0,
                "A relative link replaces the last path part; a link starting with `/` starts from the site root."),
            predict(
                'from html.parser import HTMLParser\n'
                'class Links(HTMLParser):\n'
                '    def __init__(self):\n'
                '        super().__init__()\n'
                '        self.found = []\n'
                '    def handle_starttag(self, tag, attrs):\n'
                '        if tag == "a":\n'
                '            self.found.append(dict(attrs).get("href"))\n'
                'p = Links()\n'
                'p.feed(\'<p><a href="/a">A</a> <a>no link</a> <a href="/b">B</a></p>\')\n'
                'print(p.found)',
                ["['/a', None, '/b']", "['/a', '/b']", "['A', 'no link', 'B']", "Error: KeyError"], 0,
                "Every `<a>` tag is seen, and `.get` returns None for the one without an href. Real scrapers must handle missing attributes."),
            review("An AI wrote this price tracker. Which problem should you fix first?",
                   'import httpx\nfrom bs4 import BeautifulSoup\n\nfor page in range(1, 500):\n    html = httpx.get(f"https://shop.example/p/{page}").text\n    soup = BeautifulSoup(html, "html.parser")\n    print(soup.select_one(".price").text)',
                   ["No delay, timeout or status check: 500 rapid requests, and a missing price crashes it",
                    "Line 6: BeautifulSoup needs the lxml parser",
                    "Line 4: range should start at 0",
                    "Nothing is wrong"], 0,
                   "Add a rate limit, a timeout, `raise_for_status()`, and handle `select_one` returning None. Check the site's rules too."),
        ],
        docs="https://docs.python.org/3/library/urllib.robotparser.html",
    ),
    # ------------------------------------------------------------------ databases
    topic(
        "proj-databases", "Databases from Python: sqlite3, SQL and an ORM", "core", 3, 6, 35,
        covers=[
            "connect, cursor, execute, fetchone/fetchall",
            "parameterised queries with ? or :name (never f-strings)",
            "commit, rollback and the connection as a context manager",
            "row_factory for dict-like rows",
            "executemany for bulk inserts",
            "indexes and why queries get slow",
            "SQLAlchemy or an ORM: when and why",
            "N+1 query problem",
            "connection pooling and PostgreSQL in production",
        ],
        brief=md("""
            - `sqlite3` is built in: `con = sqlite3.connect("app.db")`, then `con.execute(sql, params)`.
            - Always pass values separately: `con.execute("SELECT * FROM users WHERE email = ?", (email,))`. Never build SQL with f-strings.
            - Changes need `con.commit()`. `with con:` commits on success and rolls back on error (it doesn't close the connection).
            - `con.row_factory = sqlite3.Row` lets you read `row["email"]`.
            - `executemany` inserts many rows in one call.
            - Slow lookups on a column usually need an index: `CREATE INDEX ... ON users(email)`.
            - ORMs like SQLAlchemy map tables to classes; watch for the **N+1** problem (one query per row in a loop).
            - Production apps usually use PostgreSQL with a connection pool.
            - **Trap:** `f"... WHERE name = '{name}'"`. That's SQL injection.
        """),
        deep=md("""
            Almost every real app stores data in a database. Python's built-in `sqlite3` is perfect for learning, scripts and small apps, and the same ideas carry over to PostgreSQL.

            ### The basics
            ```python
            import sqlite3

            con = sqlite3.connect(":memory:")       # or a file path
            con.row_factory = sqlite3.Row
            con.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, name TEXT)")
            with con:
                con.executemany("INSERT INTO users (email, name) VALUES (?, ?)",
                                [("a@x.io", "Asha"), ("b@x.io", "Ben")])
            row = con.execute("SELECT name FROM users WHERE email = ?", ("b@x.io",)).fetchone()
            print(row["name"])  # Ben
            ```
            `INTEGER PRIMARY KEY` gives auto-increment ids. `fetchone()` returns `None` when nothing matches, so check before indexing.

            ### Parameters, always
            ```python
            name = "x' OR '1'='1"
            con.execute(f"SELECT * FROM users WHERE name = '{name}'")    # returns every user
            con.execute("SELECT * FROM users WHERE name = ?", (name,))   # safe: treated as data
            ```
            Placeholders send values separately from the SQL, so input can never change the query's structure. Note `(name,)`: a one-item tuple needs the comma. Placeholders work for values only, not table or column names; if those must vary, pick from a fixed allowlist.

            ### Transactions
            Writes happen inside a transaction until you commit. `with con:` commits when the block succeeds and rolls back if it raises, so a transfer either fully happens or not at all:

            ```python
            with con:
                con.execute("UPDATE accounts SET balance = balance - ? WHERE id = ?", (50, 1))
                con.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (50, 2))
            ```
            The `with` block doesn't close the connection; call `con.close()` or use `contextlib.closing`.

            ### Speed: indexes
            Without an index, `WHERE email = ?` scans every row. An index makes it a fast lookup, at the cost of slightly slower writes. `EXPLAIN QUERY PLAN SELECT ...` shows whether SQLite uses one. Columns you filter, join or sort on often are candidates.

            ### ORMs
            SQLAlchemy (and Django's ORM, or SQLModel) map tables to Python classes:
            ```python
            stmt = select(User).where(User.email == email)
            user = session.scalars(stmt).first()
            ```
            Benefits: less SQL boilerplate, safe parameters by default, migrations (Alembic) and portability between databases. Costs: another layer to learn and hidden queries. The classic hidden cost is **N+1**: loading 100 orders, then touching `order.customer` in a loop runs 100 extra queries. Fix it with eager loading (`selectinload`) or a join.

            ### Production
            SQLite allows one writer at a time and lives in a file, which suits desktop apps, tests and low-traffic sites. Web apps with many users usually run PostgreSQL. Opening a connection is slow, so apps keep a **pool** of open connections and reuse them. Async apps use drivers like `asyncpg` or `psycopg` 3.

            Use it when: your data has structure, relationships, or needs safe concurrent updates. Start with sqlite3 and plain SQL so you understand what an ORM does for you.
        """),
        interview=[
            card("How do you prevent SQL injection in Python?",
                 "Use parameterised queries: put placeholders (`?`, `%s` or `:name`, depending on the driver) in the SQL and pass values separately. The driver sends values as data, so they can't change the query. Never build SQL with f-strings or `+`.",
                 twists=["Can you use a `?` placeholder for a table name? What do you do instead?"], trap=True),
            card("What does `with con:` do for a sqlite3 connection?",
                 "It wraps the block in a transaction: commit if it finishes, roll back if it raises. It does not close the connection.",
                 twists=["After the `with` block, is the connection still usable?"]),
            card("What is the N+1 query problem?",
                 "Loading a list with one query, then running one more query per item to fetch related data, often hidden by an ORM's lazy loading. 100 rows become 101 queries. Fix it with a join or eager loading."),
            card("When is SQLite a good choice and when isn't it?",
                 "Good for local apps, tests, prototypes and read-heavy sites with modest traffic: zero setup, one file. Less suitable for many concurrent writers or several app servers sharing one database, where PostgreSQL fits better."),
            card("A query filtering on `email` got slow as the table grew. What do you check?",
                 "Whether there's an index on `email`. Without one the database scans every row. `EXPLAIN` (or `EXPLAIN QUERY PLAN` in SQLite) shows the plan; add an index if it's a full scan."),
        ],
        checks=[
            predict(
                'import sqlite3\n'
                'con = sqlite3.connect(":memory:")\n'
                'con.execute("CREATE TABLE t (name TEXT)")\n'
                'con.executemany("INSERT INTO t VALUES (?)", [("ann",), ("bo",)])\n'
                'evil = "x\' OR \'1\'=\'1"\n'
                'safe = con.execute("SELECT count(*) FROM t WHERE name = ?", (evil,)).fetchone()[0]\n'
                'unsafe = con.execute(f"SELECT count(*) FROM t WHERE name = \'{evil}\'").fetchone()[0]\n'
                'print(safe, unsafe)',
                ["0 2", "2 2", "0 0", "Error: OperationalError"], 0,
                "With a placeholder the input is just a strange name that matches nothing. In the f-string it rewrites the WHERE clause to match every row."),
            predict(
                'import sqlite3\n'
                'con = sqlite3.connect(":memory:")\n'
                'con.execute("CREATE TABLE a (n INTEGER)")\n'
                'try:\n'
                '    with con:\n'
                '        con.execute("INSERT INTO a VALUES (1)")\n'
                '        raise ValueError\n'
                'except ValueError:\n'
                '    pass\n'
                'print(con.execute("SELECT count(*) FROM a").fetchone()[0])',
                ["0", "1", "Error: ValueError", "None"], 0,
                "The exception inside `with con:` rolls the transaction back, so the insert is undone."),
            review("An AI wrote this login lookup. What's the serious problem?",
                   'def find_user(con, email):\n    sql = f"SELECT id, name FROM users WHERE email = \'{email}\'"\n    return con.execute(sql).fetchone()',
                   ["Line 2: building SQL from input allows SQL injection",
                    "Line 3: `fetchone` should be `fetchall`",
                    "Line 2: emails need to be lower-cased",
                    "Nothing is wrong: sqlite3 escapes f-strings"], 0,
                   "Use `con.execute(\"... WHERE email = ?\", (email,))`. Drivers never escape f-strings; they can't tell input from SQL."),
        ],
        docs="https://docs.python.org/3/library/sqlite3.html",
    ),
    # ------------------------------------------------------------------ security
    topic(
        "proj-security", "Writing secure Python", "interview", 2, 5, 28,
        covers=[
            "never eval() or exec() untrusted input; ast.literal_eval for literals",
            "pickle and yaml.load run code: use json or yaml.safe_load",
            "subprocess with a list, not shell=True",
            "path traversal: resolve and check paths",
            "secrets for tokens, hashlib plus a slow KDF for passwords",
            "hmac.compare_digest for comparing secrets",
            "keep secrets in environment variables, not in code",
            "check dependencies with pip-audit",
        ],
        brief=md("""
            - `eval(user_text)` runs any code. To read literals like `"[1, 2]"`, use `ast.literal_eval` or `json.loads`.
            - `pickle.loads` and `yaml.load` on untrusted data can run code. Use JSON, or `yaml.safe_load`.
            - `subprocess.run(["convert", name])` with a list; `shell=True` plus user input invites command injection.
            - User-supplied file names can contain `../`. Resolve the path and check it stays inside your folder.
            - Tokens: `secrets.token_urlsafe()`, never `random`. Passwords: a slow hash like `hashlib.scrypt` or argon2, with a salt.
            - Compare tokens with `hmac.compare_digest` to avoid timing leaks.
            - Secrets go in environment variables or a secret manager, never in the repo.
            - **Trap:** "it's an internal tool". Internal tools get exposed, copied and reused.
        """),
        deep=md("""
            Most Python security bugs come from a short list of mistakes: running data as code, building commands or queries from strings, trusting paths, and weak handling of secrets. Learn the safe version of each.

            ### Data is not code
            ```python
            import ast, json
            ast.literal_eval("[1, 2, {'a': 3}]")   # literals only: safe
            json.loads('{"a": 1}')                  # safe
            eval("__import__('os').remove('x')")    # runs anything: never on input
            ```
            The same goes for deserialisers. `pickle` can construct arbitrary objects and call functions while loading, so only unpickle data you wrote yourself. `yaml.load` without a safe loader is similar; use `yaml.safe_load`.

            ### Commands
            ```python
            import subprocess
            subprocess.run(["zip", "-r", out_name, folder], check=True)     # args passed as-is
            subprocess.run(f"zip -r {out_name} {folder}", shell=True)       # out_name = "x; rm -rf ~"
            ```
            With a list, each argument goes straight to the program and the shell never interprets `;` or `$(...)`. If you truly need a shell, quote each value with `shlex.quote`.

            ### SQL
            Use placeholders (see the databases topic). It's the same lesson as commands: keep data separate from the instructions.

            ### Paths
            A download endpoint that does `open(BASE / filename)` with `filename = "../../etc/passwd"` serves any file. Resolve and check:
            ```python
            from pathlib import Path
            BASE = Path("/srv/files").resolve()

            def safe_path(name: str) -> Path:
                p = (BASE / name).resolve()
                if not p.is_relative_to(BASE):
                    raise PermissionError(name)
                return p
            ```
            `resolve()` removes `..` and follows symlinks before the check.

            ### Randomness and passwords
            The `random` module is predictable by design; anyone who sees enough outputs can predict the rest. Use `secrets.token_urlsafe(32)` for reset links, API keys and session ids.

            Never store passwords, or fast hashes of them. Use a deliberately slow, salted key-derivation function: `argon2-cffi` or `bcrypt`, or the built-in `hashlib.scrypt`. Then compare with `hmac.compare_digest(a, b)`, which takes the same time whether the first or last character differs, so attackers can't learn a secret by timing responses.

            ### Secrets and configuration
            API keys and passwords belong in environment variables (`os.environ["API_KEY"]`) or a secret manager. Keep `.env` files out of git with `.gitignore`. If a key was ever committed, assume it leaked: rotate it, because deleting the commit doesn't remove it from history or forks.

            ### Dependencies and tools
            `pip-audit` checks installed packages against known vulnerabilities. Ruff's `S` rules (from Bandit) flag `eval`, `shell=True`, `pickle` and hard-coded passwords. Pin versions in apps and update regularly. Watch for typosquatted package names (`requets` instead of `requests`).

            Use it when: any code touches user input, files, commands, databases or secrets, which is nearly all code.
        """),
        interview=[
            card("Why is `eval()` on user input dangerous, and what do you use instead?",
                 "`eval` executes any Python expression, including `__import__('os').system(...)`. For literal data use `ast.literal_eval` or `json.loads`; for maths, parse it with a small parser or a library.",
                 twists=["Someone suggests `eval(text, {'__builtins__': {}})` makes it safe. Does it?"], trap=True),
            card("Why is `pickle` considered unsafe?",
                 "Unpickling can call arbitrary callables (via `__reduce__`), so a crafted pickle runs code on load. Only load pickles you created and trust; use JSON or another data-only format for anything from outside."),
            card("What's wrong with `subprocess.run(f\"convert {name} out.png\", shell=True)`?",
                 "The shell interprets the whole string, so a file name like `x; rm -rf ~` runs extra commands. Pass a list (`[\"convert\", name, \"out.png\"]`) without `shell=True`, or `shlex.quote` each value."),
            card("How should you generate a password-reset token?",
                 "With `secrets.token_urlsafe()`, which uses the operating system's secure random source. `random` is predictable and must never be used for security. Store only a hash of the token and give it an expiry.",
                 twists=["The token is compared with `==`. What's the subtle risk?"]),
            card("An API key was committed to a public repo and removed in the next commit. Is that enough?",
                 "No. It's still in git history and possibly in forks, caches and scrapers that watch for keys. Revoke and rotate the key immediately, then remove it from history if needed.",
                 trap=True),
        ],
        checks=[
            predict(
                'import ast\n'
                'print(ast.literal_eval("{\'a\': [1, 2]}")["a"][1])\n'
                'try:\n'
                '    ast.literal_eval("__import__(\'os\')")\n'
                'except ValueError:\n'
                '    print("refused")',
                ["2\nrefused", "2\n<module 'os'>", "[1, 2]\nrefused", "Error: ValueError"], 0,
                "`literal_eval` accepts plain literals like dicts and lists but refuses function calls with ValueError."),
            predict(
                'from pathlib import PurePosixPath\n'
                'import os.path\n'
                'base = "/srv/files"\n'
                'p = os.path.normpath(os.path.join(base, "../../etc/passwd"))\n'
                'print(p, PurePosixPath(p).is_relative_to(base))',
                ["/etc/passwd False", "/srv/files/etc/passwd True", "/srv/etc/passwd False", "/srv/files/../../etc/passwd True"], 0,
                "Normalising removes the `..` parts and the path escapes the base folder. That's the check that catches path traversal."),
            review("An AI wrote this password check for a login form. What's the main issue?",
                   'import hashlib\n\ndef check(password, stored_hash):\n    return hashlib.md5(password.encode()).hexdigest() == stored_hash',
                   ["MD5 is fast and unsalted, so leaked hashes are easy to crack; use a slow salted KDF and compare_digest",
                    "Line 4: `.encode()` should be `.decode()`",
                    "Line 4: `hexdigest` should be `digest`",
                    "Nothing is wrong: hashing makes it safe"], 0,
                   "Fast hashes let attackers try billions of guesses per second. Use argon2, bcrypt or `hashlib.scrypt` with a per-user salt."),
        ],
        docs="https://docs.python.org/3/library/secrets.html",
    ),
    # ------------------------------------------------------------------ ship it
    topic(
        "proj-ship", "Shipping a Python app: config, logs, Docker and deploys", "interview", 2, 5, 30,
        covers=[
            "configuration from environment variables (12-factor style)",
            "logging instead of print, with levels",
            "a health check endpoint",
            "a small Dockerfile with uv and a slim image",
            "running with a production server (uvicorn/gunicorn)",
            "CI: lint, type-check and test on every push",
            "where to host: PaaS, containers, serverless",
        ],
        brief=md("""
            - Read settings from environment variables (`os.environ`, or pydantic-settings). The same image runs in dev and production with different values.
            - Use `logging` with levels (`INFO`, `WARNING`, `ERROR`), not `print`. In containers, log to stdout.
            - Add `/health` so the platform knows your app is alive.
            - A Dockerfile: slim Python base, install locked deps with `uv sync --locked`, copy code, run as a non-root user.
            - Serve web apps with a production server: `uvicorn` (often under `gunicorn` workers for FastAPI) or `gunicorn` for Flask/Django.
            - CI (GitHub Actions) runs ruff, mypy and pytest on every push.
            - Start on a PaaS (Render, Railway, Fly.io); move to containers on a cloud when you need control.
            - **Trap:** `app.run(debug=True)` in production. The debugger can run code from the browser.
        """),
        deep=md("""
            Code that runs on your laptop is half the job. Shipping means it runs the same way somewhere else, tells you when it breaks, and can be updated safely.

            ### Configuration
            Keep anything that changes between environments out of the code: database URLs, API keys, debug flags.
            ```python
            from pydantic_settings import BaseSettings

            class Settings(BaseSettings):
                database_url: str
                debug: bool = False
                log_level: str = "INFO"

            settings = Settings()   # reads DATABASE_URL, DEBUG, LOG_LEVEL; fails fast if one is missing
            ```
            Failing at startup when a required setting is missing beats failing on the first request at 2 a.m. For local development, a `.env` file (git-ignored) fills the same variables.

            ### Logging
            ```python
            import logging
            logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s %(message)s")
            log = logging.getLogger(__name__)

            log.info("order placed", extra={"order_id": order.id})
            log.exception("payment failed")   # inside except: includes the traceback
            ```
            Levels let you turn detail up or down without code changes. Platforms collect stdout, so containers shouldn't write log files. Never log passwords, tokens or full card numbers.

            ### Docker
            ```dockerfile
            FROM python:3.13-slim
            COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv
            WORKDIR /app
            COPY pyproject.toml uv.lock ./
            RUN uv sync --locked --no-dev
            COPY . .
            RUN useradd --create-home app
            USER app
            CMD ["/app/.venv/bin/uvicorn", "shop.main:app", "--host", "0.0.0.0", "--port", "8000"]
            ```
            Copying the lock file before the code lets Docker reuse the dependency layer when only code changes, making rebuilds fast. `--no-dev` keeps test tools out of the image. Running as a non-root user limits damage if the app is compromised. Pin the uv version in real projects.

            ### Production servers
            Flask's and Django's built-in servers are for development. In production, Flask and Django run under `gunicorn`; FastAPI runs on `uvicorn`, often with several worker processes. Never enable debug mode publicly: Werkzeug's debugger page can execute code.

            ### Health checks and CI
            A `/health` route returning 200 (optionally checking the database) lets the platform restart a stuck app and route traffic only to healthy instances. CI runs on every push:
            ```yaml
            - run: uv sync --locked
            - run: uv run ruff check .
            - run: uv run mypy .
            - run: uv run pytest
            ```
            A red build blocks the merge, so broken code doesn't reach users.

            ### Where to host
            - **PaaS** (Render, Railway, Fly.io, Heroku): push code or an image, they run it. Best for a first deploy.
            - **Containers on a cloud** (AWS ECS, Google Cloud Run, Azure Container Apps): more control, more setup.
            - **Serverless functions** (AWS Lambda): pay per request; good for spiky, short jobs, with cold-start delays.

            Use it when: a project should run for someone other than you. Config from the environment, logs to stdout, one container, tests in CI.
        """),
        interview=[
            card("Why read configuration from environment variables?",
                 "The same code and image can run in development, staging and production with different settings, and secrets stay out of the repository. It's the config rule from the twelve-factor app approach.",
                 twists=["A teammate hard-codes the production database URL \"just for now\". Name two risks."]),
            card("Why use `logging` instead of `print`?",
                 "Logging has levels you can filter, timestamps and logger names, can send output anywhere, and records tracebacks with `log.exception`. You can turn on debug detail in production without changing code.",
                 twists=["Your library prints debug messages to stdout. Why do its users dislike that?"]),
            card("In a Dockerfile, why copy the lock file and install dependencies before copying the source code?",
                 "Docker caches each layer. Dependencies change rarely; code changes often. Installing deps in an earlier layer means most rebuilds reuse it and only redo the cheap copy of your code."),
            card("Why shouldn't you run Flask with `debug=True` in production?",
                 "Debug mode serves an interactive debugger on errors that can execute Python code from the browser, and it reloads on file changes. Use a production server like gunicorn with debug off.",
                 trap=True),
        ],
        checks=[
            predict(
                'import logging, io\n'
                'buf = io.StringIO()\n'
                'log = logging.getLogger("shop")\n'
                'h = logging.StreamHandler(buf)\n'
                'h.setFormatter(logging.Formatter("%(levelname)s:%(message)s"))\n'
                'log.addHandler(h)\n'
                'log.setLevel(logging.WARNING)\n'
                'log.info("started")\n'
                'log.warning("low stock")\n'
                'log.error("payment failed")\n'
                'print(buf.getvalue().strip())',
                ["WARNING:low stock\nERROR:payment failed", "INFO:started\nWARNING:low stock\nERROR:payment failed", "ERROR:payment failed", ""], 0,
                "With the level at WARNING, INFO messages are dropped; WARNING and above are written."),
            concept("Which belongs in an environment variable rather than in the code?",
                    ["The database password", "The list of URL routes", "A function's default argument", "The app's name in the page title"], 0,
                    "Secrets and anything that differs between environments go in the environment, so they never enter the repo."),
            review("An AI wrote this Dockerfile for a FastAPI app. What's the main problem?",
                   'FROM python:3.13\nWORKDIR /app\nCOPY . .\nRUN pip install -r requirements.txt\nENV API_KEY=sk-live-1234\nCMD ["uvicorn", "main:app", "--reload"]',
                   ["Line 5 bakes a secret into the image, and line 6 uses dev-only `--reload`",
                    "Line 1: `python:3.13` doesn't exist",
                    "Line 2: WORKDIR must be /usr/src",
                    "Nothing is wrong"], 0,
                   "Anyone with the image can read `API_KEY`. Pass secrets at run time, drop `--reload` and copy dependency files before the code for faster builds."),
        ],
        docs="https://docs.python.org/3/howto/logging.html",
    ),
]

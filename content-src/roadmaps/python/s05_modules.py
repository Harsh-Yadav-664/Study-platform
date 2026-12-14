from lib import card, concept, md, predict, review, topic

STAGE = {"no": 5, "id": "modules", "title": "Modules and packages", "goal": "Split code across files and understand how import works."}

TOPICS = [
    topic(
        "mod-imports", "Modules, import styles and __name__ == \"__main__\"", "core", 3, 4, 18,
        covers=[
            "A module is a .py file; the first import runs its top-level code once",
            "Module objects as namespaces: dir(), __file__, __doc__, help()",
            "import x, import x as y, from x import y, from x import y as z",
            "from x import *, __all__ and underscore names; why to avoid it",
            "from-import binds the current object; later rebinding in the module isn't seen",
            "__name__ and the if __name__ == \"__main__\": guard with a main() function",
            "python file.py vs python -m module",
            "Standard library vs third-party packages, pip and virtual environments",
            "Shadowing the standard library with your own random.py or json.py",
            "ModuleNotFoundError vs ImportError",
            "PEP 8 import order and placement",
            "Imports inside functions for heavy or optional dependencies",
        ],
        brief=md(r"""
            - Every `.py` file is a module. The first `import` runs its top-level code and caches it. `dir(json)` lists its names, `json.__file__` its source.
            - `import json`, `import numpy as np`, `from math import sqrt`, `from x import y as z`.
            - `from x import *` takes `__all__`, or every name without a leading `_`. Avoid it outside the REPL.
            - `from cfg import DEBUG` copies the binding; a later `cfg.DEBUG = True` isn't seen. Use `cfg.DEBUG` for values that change.
            - `__name__` is `"__main__"` when a file runs directly, else the module name. Guard script work: `if __name__ == "__main__": main()`.
            - `python -m pkg.mod` runs a module from the import path (`python -m venv .venv`, `python -m pip`).
            - Install third-party code with `pip` inside a virtual environment. Imports go at the top (stdlib, third party, local); a heavy optional one can sit inside a function.
            - Missing module: `ModuleNotFoundError`; missing name inside one: `ImportError`.
            - **Trap:** naming your file `random.py` shadows the standard `random`.
        """),
        deep=md(r"""
            ### What a module is
            Any `.py` file is a module named after the file. The first `import` in a process finds the file, runs its top-level code from top to bottom, and stores the module object in `sys.modules`. Every later import, from any file, gets that same object without re-running anything. So top-level code should mostly *define* things (functions, classes, constants), not *do* things.

            A module object is a namespace: `dir(json)` lists its names, `json.__file__` shows which file was loaded, `json.__doc__` and `help(json)` show its docstring.

            ### Import styles
            ```python
            import json                        # json.dumps(...)
            import numpy as np                 # alias
            from collections import Counter    # bind one name; `collections` itself is not bound
            from math import sqrt as root      # bind under another name
            from os.path import *              # all public names: avoid
            ```
            `from x import *` brings in the names listed in `x.__all__`, or, without `__all__`, every name not starting with `_`. It hides where names come from and can silently overwrite your own; keep it to the REPL.

            ### from-import binds the object, not the variable
            ```python
            # settings.py
            DEBUG = False

            # app.py
            import settings
            from settings import DEBUG
            settings.DEBUG = True
            print(DEBUG, settings.DEBUG)       # False True
            ```
            `from settings import DEBUG` creates a new name in `app` that points at whatever object `settings.DEBUG` held at that moment. Rebinding `settings.DEBUG` afterwards doesn't move it. Mutating a shared object (appending to a list) is visible through both names, because it's one object. For values that change at runtime, go through the module. The same rule explains `unittest.mock.patch`: patch the name where it's looked up, not where it was defined.

            ### The main guard
            `__name__` is the module's name when imported (`"report"`) and `"__main__"` when the file is run directly.
            ```python
            # report.py
            import sys

            def build(rows):
                return "\n".join(sorted(rows))

            def main():
                with open(sys.argv[1], encoding="utf-8") as f:
                    print(build(f.read().splitlines()))

            if __name__ == "__main__":
                main()
            ```
            Tests can now `from report import build` without triggering the script, and `python report.py data.txt` still works. Putting the work in `main()` also keeps its variables out of module globals. A file that is run directly *and* imported elsewhere is loaded twice, as `__main__` and as `report`, each with its own globals.

            `python -m name` finds a module on the import path and runs it as `__main__`. That's how you run tools (`python -m pip`, `python -m venv .venv`, `python -m http.server`) and modules inside packages.

            ### Where modules come from
            - **Standard library:** ships with Python (`json`, `pathlib`, `itertools`).
            - **Third party:** `pip install requests` puts it in the active environment's `site-packages`. Make one virtual environment per project (`python -m venv .venv`) so projects don't fight over versions.
            - **Your own files:** found because the running script's folder is searched first.

            That folder-first rule is why a file called `random.py`, `json.py` or `email.py` breaks code: `import random` loads *your* file, and you get `AttributeError: module 'random' has no attribute 'randint'` or a circular-import error.

            No module found raises `ModuleNotFoundError`. Plain `ImportError` (its parent) means the module loaded but the requested name isn't in it: `from math import sqroot`.

            ### Style
            PEP 8: imports at the top of the file, one module per line, grouped standard library / third party / local with a blank line between groups, absolute imports preferred. Import inside a function only for a heavy or optional dependency that most calls don't need; the first call pays the cost and later calls hit the cache.

            Use it when: a program grows past one file, or code must work both as a script and as an importable library.
        """),
        interview=[
            card("What does `if __name__ == \"__main__\":` do?",
                 "`__name__` is `\"__main__\"` only when the file is run directly; when imported it's the module's name. The guard lets a file act as a script without running that code when other modules or tests import it.",
                 twists=["A test imports one function from your script and the whole script runs, reading `sys.argv`. What's missing?"]),
            card("What's the difference between `import x` and `from x import y`?",
                 "Both load and cache `x`. `import x` binds the module, so `x.y` is looked up each time; `from x import y` binds `y` to the object it had at import time and doesn't bind `x`.",
                 twists=["After `from config import TIMEOUT`, another module runs `config.TIMEOUT = 5`. What does your `TIMEOUT` hold?"],
                 trap=True),
            card("Why is `from module import *` discouraged, and what controls what it imports?",
                 "It hides where names come from and can overwrite existing names. It imports the names in the module's `__all__`, or every name without a leading underscore if `__all__` is missing.",
                 twists=["Which names does `import *` bring in when the module defines no `__all__`?"]),
            card("If two modules both import `utils`, does `utils` run twice?",
                 "No. The first import executes it and caches the module in `sys.modules`; every later import returns the cached object.",
                 twists=["How can a module's top-level code still run twice in one process?"]),
            card("You create `random.py` to try out `random.randint` and get `AttributeError`. Why?",
                 "The running script's folder is first on the search path, so `import random` loads your own file instead of the standard library module. Rename the file (and delete its `__pycache__` entry).",
                 trap=True),
            card("What's the difference between `ModuleNotFoundError` and `ImportError`?",
                 "`ModuleNotFoundError` (a subclass of `ImportError`) means no module with that name was found. A plain `ImportError` means the module was found but the requested name couldn't be imported from it, often a typo or a circular import."),
        ],
        checks=[
            predict(r"""
                import types
                src = '''
                print("top-level:", __name__)
                if __name__ == "__main__":
                    print("main block")
                '''
                mod = types.ModuleType("helpers")
                exec(src, mod.__dict__)              # like `import helpers`
                exec(src, {"__name__": "__main__"})  # like `python helpers.py`
            """, ["top-level: helpers\ntop-level: __main__\nmain block", "top-level: helpers\nmain block\ntop-level: __main__\nmain block",
                  "top-level: __main__\ntop-level: __main__\nmain block", "top-level: helpers\ntop-level: __main__"], 0,
                "Top-level code runs in both cases, but the guarded block only runs when `__name__` is `\"__main__\"`."),
            predict(r"""
                import sys, types
                cfg = types.ModuleType("cfg")
                cfg.DEBUG = False
                sys.modules["cfg"] = cfg        # pretend cfg.py was imported

                from cfg import DEBUG
                import cfg as c
                c.DEBUG = True
                print(DEBUG, c.DEBUG)
                del sys.modules["cfg"]
            """, ["False True", "True True", "False False", "Error: ImportError"], 0,
                "`from cfg import DEBUG` binds a local name to the value at import time. Rebinding the module attribute later doesn't affect it."),
            review("An AI wrote `report.py`. Why does `from report import build` in the test suite crash?",
                   "import sys\n\ndef build(rows):\n    return \"\\n\".join(sorted(rows))\n\nrows = open(sys.argv[1]).read().splitlines()\nprint(build(rows))",
                   ["Lines 6-7: top-level script code runs on import; move it into `main()` under `if __name__ == \"__main__\":`",
                    "Line 4: `sorted` can't sort strings",
                    "Line 3: functions can't be imported from a file that reads `sys.argv`",
                    "Nothing is wrong"], 0,
                   "Importing executes top-level code, so the test runs `open(sys.argv[1])` with the test runner's arguments. Guard it."),
            concept("Your project has `json.py` next to `main.py`. `main.py` does `import json` then `json.loads('{}')`. What most likely happens?",
                    ["Your `json.py` is imported, so `json.loads` is missing or wrong", "The standard library wins because it's built in", "Python raises a name-clash error at startup", "Both modules are merged"], 0,
                    "The script's directory comes first on `sys.path`, so local files shadow standard library modules with the same name."),
        ],
        skill="py-files-modules",
        docs="https://docs.python.org/3/tutorial/modules.html",
    ),
    topic(
        "mod-packages", "Packages, relative imports and circular imports", "interview", 2, 5, 22,
        covers=[
            "A package is a folder of modules; import a.b.c imports a, a.b, a.b.c and binds a",
            "__init__.py runs on first import; keep it light",
            "import pkg does not import its submodules unless __init__ does",
            "Re-exporting a public API from __init__.py with __all__",
            "Namespace packages without __init__.py (PEP 420)",
            "Absolute imports: from shop.models import Order",
            "Relative imports: from . import x, from .models import Order, from ..utils import y",
            "Relative imports need a parent package: the 'no known parent package' error",
            "Running package code with python -m pkg.module; __main__.py for python -m pkg",
            "Circular imports: partially initialised modules and 'cannot import name'",
            "Fixes: restructure, import the module not the name, import inside the function, TYPE_CHECKING",
            "src layout, pyproject.toml and pip install -e . instead of sys.path hacks",
        ],
        brief=md(r"""
            - A package is a folder of modules. `import shop.services.billing` imports `shop`, then `shop.services`, then `billing`, and binds only `shop`.
            - `__init__.py` runs once on first import; it can re-export an API (`from .models import Order`, `__all__`). `import shop` alone doesn't load `shop.models` unless `__init__` does.
                        - A folder without `__init__.py` imports as a namespace package (PEP 420).
            - Absolute: `from shop.models import Order`. Relative: `from . import tax`, `from ..models import Order`. One dot is this package, two its parent.
            - Relative imports fail when the file runs as a script. Run `python -m shop.services.billing`; a `__main__.py` enables `python -m shop`.
            - Circular imports fail because the first module is still half-executed. Fix: move shared code out, `import mod` instead of `from mod import name`, import inside a function, or `TYPE_CHECKING`.
            - Make the project importable with `pyproject.toml` and `pip install -e .`, not `sys.path` edits.
            - **Trap:** `python app/cli.py` raises "attempted relative import with no known parent package".
        """),
        deep=md(r"""
            ### Layout
            ```text
            shop/
                __init__.py
                models.py
                services/
                    __init__.py
                    billing.py
                    tax.py
            ```
            A **package** is a module that contains modules; on disk it's a folder. `import shop.services.billing` imports `shop`, then `shop.services`, then `shop.services.billing`, running each `__init__.py` once, and binds only the name `shop`, so you call `shop.services.billing.charge()`. Each imported submodule becomes an attribute of its parent. The reverse doesn't hold: `import shop` alone does not load `shop.models`, so `shop.models` raises `AttributeError` unless `shop/__init__.py`, or some earlier import anywhere in the process, loaded it.

            ### __init__.py
            It runs on the package's first import. Keep it fast: everything it imports is paid for by every user of the package. Its most common job is a flat public API:
            ```python
            # shop/__init__.py
            from .models import Order, Customer
            from .services.billing import charge

            __all__ = ["Order", "Customer", "charge"]
            ```
            Callers write `from shop import Order` and you can reorganise files without breaking them.

            A folder *without* `__init__.py` still imports, as a **namespace package** (PEP 420). Its parts can live in several directories on `sys.path`, which suits plugin ecosystems. For ordinary code, add `__init__.py` so the folder is unambiguously a regular package.

            ### Absolute and relative imports
            Inside `shop/services/billing.py`:
            ```python
            from shop.models import Order     # absolute: from the top-level package
            from ..models import Order        # relative: up from shop.services to shop
            from . import tax                 # sibling module shop/services/tax.py
            from .tax import rate
            ```
            One dot means the current package, each extra dot one level up. Python resolves dots from the module's `__package__`, so relative imports only work in a module imported *as part of a package*. Running the file directly makes it `__main__` with no package:
            ```text
            $ python shop/services/billing.py
            ImportError: attempted relative import with no known parent package
            $ python -m shop.services.billing     # from the project root: works
            ```
            Add `shop/__main__.py` and `python -m shop` runs it. PEP 8 prefers absolute imports; relative ones are fine for internal references within a package. Python 2's implicit relative imports (`import models` meaning the sibling) no longer exist.

            ### Circular imports
            ```python
            # models.py
            from services import notify
            class Order: ...

            # services.py
            from models import Order
            def notify(order): ...
            ```
            Running `import models`: Python creates an empty `models` module, puts it in `sys.modules`, and starts executing it. Line 1 imports `services`, whose first line asks `models` for `Order`. `models` is in the cache but hasn't reached `class Order` yet, so:
            ```text
            ImportError: cannot import name 'Order' from partially initialized module 'models'
            (most likely due to a circular import)
            ```
            Fixes, best first:
            - **Restructure.** Move what both need into a third module, or merge them. A cycle usually means responsibilities are tangled.
            - **Import the module, not the name.** `import models` succeeds on a half-built module; `models.Order` is looked up later, at call time, when both have finished loading.
            - **Import inside the function** that needs it.
            - **Type hints only:** `from typing import TYPE_CHECKING` and `if TYPE_CHECKING: from models import Order`. Type checkers see the import; at runtime it never runs. Write the hint as `"Order"`, or rely on lazily evaluated annotations, the default since 3.14.

            ### Making imports work from anywhere
            Scripts that import project code break when run from another folder or from the test runner. Don't patch `sys.path`. Put the package under `src/`, describe it in `pyproject.toml`, and run `pip install -e .` once inside your virtual environment. `import shop` then works from any directory, tests use exactly what users get, and edits apply without reinstalling.

            Use it when: a project outgrows a handful of modules in one folder.
        """),
        interview=[
            card("What is `__init__.py` for?",
                 "It marks a folder as a regular package and runs on the package's first import. It's commonly used to re-export a public API and set `__all__`, so users import from the package without knowing its file layout.",
                 twists=["Can you import a folder that has no `__init__.py`? What do you get?"]),
            card("Explain absolute vs relative imports.",
                 "Absolute imports name the full path from the top-level package (`from shop.models import Order`). Relative imports use dots from the current package (`from .models import Order`, `from ..utils import slug`). Relative imports only work in modules loaded as part of a package.",
                 twists=["What does `from ..utils import slugify` mean, and when does it fail?"]),
            card("`python app/cli.py` fails with \"attempted relative import with no known parent package\". Why, and how do you fix it?",
                 "Run directly, the file is `__main__` with no package, so dots have nothing to resolve against. Run it as a module from the project root, `python -m app.cli`, or switch to absolute imports and install the project.",
                 trap=True),
            card("What is a circular import and how do you fix it?",
                 "Two modules import each other, so one tries to read a name from a module that is still half-executed and gets `ImportError: cannot import name ... partially initialized module`. Fix by moving shared code to a third module, importing the module instead of the name, importing inside a function, or using `TYPE_CHECKING` for hint-only imports.",
                 twists=["Why does replacing `from a import X` with `import a` often make the error go away?",
                         "Why does the module exist in `sys.modules` before it has finished running?"]),
            card("After `import shop`, can you use `shop.models`?",
                 "Only if something loaded it: `shop/__init__.py` importing it, or an earlier `import shop.models` anywhere in the process. Importing a package doesn't import its submodules automatically.",
                 trap=True),
            card("How do you make your project importable from tests and other folders?",
                 "Give it a `pyproject.toml` (ideally with a `src/` layout) and run `pip install -e .` in the virtual environment. The package is then on the import path everywhere, with no `sys.path` manipulation."),
        ],
        checks=[
            predict(r"""
                # what `python billing.py` does with a relative import
                try:
                    exec("from .models import Order", {"__name__": "__main__"})
                except ImportError as e:
                    print(type(e).__name__, e)
            """, ["ImportError attempted relative import with no known parent package",
                  "ModuleNotFoundError No module named 'models'",
                  "SyntaxError invalid syntax",
                  "ImportError cannot import name 'Order'"], 0,
                "A module run as `__main__` has no parent package, so relative imports fail before any file is searched."),
            review("An AI split a project into two files and now `import models` fails. What's the cause?",
                   "# models.py\nfrom services import send_receipt\n\nclass Order:\n    def checkout(self):\n        send_receipt(self)\n\n# services.py\nfrom models import Order\n\ndef send_receipt(order: Order):\n    print(\"receipt for\", order)",
                   ["Circular import: `services` asks for `Order` while `models` is only half-executed",
                    "Line 4: classes can't be defined after an import",
                    "`send_receipt` must be defined before `Order` in the same file",
                    "Nothing is wrong"], 0,
                   "`services` only needs `Order` for a type hint: use `if TYPE_CHECKING:` there, or `import models` and refer to `models.Order`."),
            concept("Inside `shop/services/billing.py`, what does `from ..models import Order` import?",
                    ["`Order` from `shop/models.py`", "`Order` from `shop/services/models.py`", "`Order` from a top-level `models.py`", "Nothing: `..` isn't valid syntax"], 0,
                    "One dot is `shop.services`; two dots go up to `shop`, so `..models` is `shop.models`."),
            concept("`shop/__init__.py` is empty. Fresh interpreter: `import shop; shop.models.Order`. What happens?",
                    ["`AttributeError`: `shop.models` was never imported", "It works: packages load all submodules", "`ModuleNotFoundError` for `shop`", "It works only if `models.py` has `__all__`"], 0,
                    "Submodules are loaded on demand. `import shop.models` (or an import in `__init__.py`) is what sets the `models` attribute."),
        ],
        docs="https://docs.python.org/3/reference/import.html#packages",
    ),
    topic(
        "mod-import-system", "How import works: sys.path, module cache, reload and .pyc", "mastery", 1, 5, 25,
        covers=[
            "The steps: check sys.modules, find a spec, create the module, cache it, execute it, bind the name",
            "sys.modules makes code run once per process; a module is cached before its code runs",
            "A failed import is removed from sys.modules",
            "Finders, loaders and specs: sys.meta_path, ModuleSpec, importlib.util.find_spec",
            "sys.path order: script folder (or cwd for -m, -c and the REPL), PYTHONPATH, standard library, site-packages",
            "Shadowing and -P / PYTHONSAFEPATH (3.11+)",
            "Finding which file loaded: module.__file__, __spec__, __path__",
            "importlib.import_module for dynamic and plugin imports",
            "importlib.reload: re-executes in place; old references stay old",
            "__pycache__ and .pyc: cache tag, mtime validation, PEP 552 hash-based",
            ".pyc speeds loading, not running; the main script isn't cached; -B",
            "Module-level __getattr__ (PEP 562) for lazy or deprecated names",
            "python -X importtime for slow startup",
            "Why sys.path hacks are fragile",
        ],
        brief=md(r"""
            - `import x`: return `sys.modules["x"]` if cached; else ask the finders in `sys.meta_path` for a spec, create the module, **cache it, then run it**, bind `x`. A failed import is uncached.
            - The cache is why code runs once per process and why circular imports see half-built modules.
            - `sys.path` order: script folder (cwd for `-m`, `-c`, the REPL), `PYTHONPATH`, standard library, `site-packages`. First match wins, so local files shadow; `-P` (3.11+) drops the first entry.
            - `mod.__file__` and `mod.__spec__` show what loaded; `importlib.util.find_spec("pkg")` checks without importing.
            - `importlib.import_module("plugins." + name)` imports by string.
            - `importlib.reload(mod)` re-runs the code in place; `from mod import f` names and old instances keep the old objects.
            - `__pycache__/*.cpython-3XX.pyc` caches bytecode, checked against source mtime. It speeds loading, not running; the main script isn't cached; `-B` disables it.
            - Module `__getattr__` (PEP 562) serves lazy or deprecated names. `python -X importtime` profiles imports.
            - **Trap:** editing `sys.path` in code instead of installing the project.
        """),
        deep=md(r"""
            ### What `import x` actually does
            1. Look up `sys.modules["x"]`. If present, bind it and stop. This cache is why a module runs once per process.
            2. Otherwise ask each **finder** in `sys.meta_path` for a **spec** (`ModuleSpec`): where the module lives and which **loader** can load it. The defaults handle built-in modules such as `sys`, frozen modules, and files on `sys.path` (the `PathFinder`).
            3. Create the module object and set `__name__`, `__spec__`, `__loader__`, `__file__`, `__package__`, and `__path__` for packages.
            4. Put it in `sys.modules`, **then** execute its code in the module's namespace.
            5. If execution raises, remove it from `sys.modules` and propagate, so a later import retries from scratch.
            6. Bind the name in the importer's namespace. For `a.b`, also set `b` as an attribute of `a`.

            Step 4's order explains circular imports: a second module importing the first during step 4 receives the half-built object.
            ```python
            import sys, types

            m = types.ModuleType("boot")
            sys.modules["boot"] = m                  # cached first...
            exec("import sys\nprint(hasattr(sys.modules['boot'], 'x'))\nx = 1", m.__dict__)
            print(m.x)                               # ...then executed
            # False
            # 1
            ```
            `importlib.util.find_spec("yaml")` runs step 2 alone and returns `None` if nothing matches: a clean way to test for an optional dependency.

            ### sys.path
            The `PathFinder` tries each `sys.path` entry in order; first match wins.
            - The script's directory for `python app/main.py`; the current directory for `python -m`, `python -c` and the REPL.
            - `PYTHONPATH` entries.
            - The standard library.
            - The active environment's `site-packages`, where `pip` installs.

            Because your own folder comes first, a local `json.py` or `requests.py` shadows the real one. Python 3.11's `-P` flag or `PYTHONSAFEPATH=1` (also implied by `-I`) stops the script folder being added. When the wrong module loads, print `module.__file__` or `module.__spec__.origin`; a package's `__path__` lists the folders searched for its submodules.

            Inserting into `sys.path` at runtime works but ties the code to one folder layout and breaks in tests and deployment; install the project (`pip install -e .`) instead.

            ### Dynamic imports
            ```python
            import importlib

            ALLOWED = {"csv_export", "pdf_export"}

            def load_plugin(name):
                if name not in ALLOWED:
                    raise ValueError(f"unknown plugin {name!r}")
                return importlib.import_module(f"myapp.plugins.{name}")
            ```
            `import_module` takes a string, so plugin names can come from config. Importing executes code, so never pass unchecked user input. `__import__` is the low-level function behind the statement; don't call it directly.

            ### reload
            `importlib.reload(mod)` re-executes the module's current source **inside the same module object** and returns it. Useful in a REPL or notebook, unreliable as a hot-reload mechanism:
            - Names bound elsewhere with `from mod import f` still point at the old `f`.
            - Instances created earlier keep the old class, so `isinstance(old, mod.Cls)` becomes `False`.
            - Names removed from the source stay on the module.
            - Modules that `mod` imports are not reloaded.

            ### The bytecode cache
            On import, Python compiles source to bytecode and writes `__pycache__/name.cpython-313.pyc`; the tag keeps different interpreter versions apart. The next import compares the source's modification time and size, stored in the `.pyc` header, and reuses the bytecode if they match. PEP 552 adds hash-based validation for reproducible builds. A `.pyc` makes **loading** faster, not **running**: the bytecode is identical. The script you run directly is compiled every time and never cached. `python -B` or `PYTHONDONTWRITEBYTECODE=1` stops writing; add `__pycache__/` to `.gitignore`.

            ### Module hooks and diagnostics
            A module can define `__getattr__(name)` (PEP 562), called only for names it doesn't have, to load heavy pieces lazily or warn about renamed APIs:
            ```python
            # compat.py
            import warnings
            from .core import new_api

            def __getattr__(name):
                if name == "old_api":
                    warnings.warn("old_api is deprecated; use new_api", DeprecationWarning, stacklevel=2)
                    return new_api
                raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
            ```
            `python -X importtime app.py` prints the time each import took; sort by the cumulative column to find what slows startup.

            Use it when: the wrong module loads, edits aren't picked up, startup is slow, or you're building a plugin system.
        """),
        interview=[
            card("What happens, step by step, when Python executes `import x`?",
                 "It checks `sys.modules`; on a miss, the finders in `sys.meta_path` locate a spec, a module object is created and inserted into `sys.modules`, the loader executes its code, and the name is bound. If execution fails, the entry is removed.",
                 twists=["Why is the module inserted into `sys.modules` before its code runs?"]),
            card("How does Python decide which file to load for `import requests`?",
                 "The `PathFinder` walks `sys.path` in order: script folder (or cwd for `-m`/`-c`/REPL), `PYTHONPATH`, standard library, `site-packages`. The first match wins, which is why a local `requests.py` shadows the installed library.",
                 twists=["How do you prove which file actually got imported?",
                         "What does `python -P` change?"]),
            card("What does `importlib.reload` do, and why is it unreliable for hot-reloading?",
                 "It re-executes the module's source in the same module object. References taken earlier (`from mod import f`, existing instances, other modules' imports) still point to the old objects, and removed names linger.",
                 twists=["After a reload, `isinstance(obj, mod.Cls)` is `False` for an object created before it. Why?"],
                 trap=True),
            card("What are `.pyc` files, and do they make programs run faster?",
                 "They're cached bytecode in `__pycache__`, validated against the source's mtime and size (or a hash). They skip recompiling on import, so startup is faster; execution speed is unchanged.",
                 twists=["Is the script you run directly cached in `__pycache__`?"],
                 trap=True),
            card("How do you import a module whose name you only know at runtime?",
                 "`importlib.import_module(\"pkg.\" + name)`, after validating `name` against an allow-list because importing executes code.",
                 twists=["How can you check whether an optional package is installed without importing it?"]),
            card("Can a module customise attribute access like a class?",
                 "Yes. A module-level `__getattr__(name)` (PEP 562) runs for missing attributes, which enables lazy imports and deprecation warnings for renamed names. A module-level `__dir__` customises `dir()`."),
        ],
        checks=[
            predict(r"""
                import sys, types
                m = types.ModuleType("shared")
                m.items = []
                sys.modules["shared"] = m       # as if shared.py was already imported

                import shared
                import shared as again
                shared.items.append(1)
                print(again.items, shared is again)
                del sys.modules["shared"]
            """, ["[1] True", "[] False", "[1] False", "[] True"], 0,
                "Both imports return the cached object from `sys.modules`, so there's one module and one list."),
            predict(r"""
                import sys, types
                m = types.ModuleType("boot")
                sys.modules["boot"] = m
                exec('''
                import sys
                print("x" in vars(sys.modules["boot"]))
                x = 1
                print("x" in vars(sys.modules["boot"]))
                ''', m.__dict__)
                del sys.modules["boot"]
            """, ["False\nTrue", "True\nTrue", "False\nFalse", "Error: KeyError"], 0,
                "Import caches the module before running its code, so anyone looking mid-import sees a partly filled namespace. This is exactly what a circular import hits."),
            predict(r"""
                import types
                m = types.ModuleType("compat")
                exec('''
                def __getattr__(name):
                    if name == "old_name":
                        return "new value"
                    raise AttributeError(name)
                ''', m.__dict__)
                print(m.old_name)
                print(hasattr(m, "other"))
            """, ["new value\nFalse", "new value\nTrue", "Error: AttributeError", "None\nFalse"], 0,
                "A module-level `__getattr__` (PEP 562) runs for missing attributes; raising `AttributeError` makes `hasattr` return `False`."),
            review("An AI added config hot-reloading. Why does `allowed()` keep using the old limit after `refresh()`?",
                   "import importlib\nimport config\nfrom config import RATE_LIMIT\n\ndef refresh():\n    importlib.reload(config)\n\ndef allowed(count):\n    return count < RATE_LIMIT",
                   ["Line 3: `RATE_LIMIT` was bound at import; reload updates `config.RATE_LIMIT`, not this name",
                    "Line 6: `reload` needs the module name as a string",
                    "Line 2: `config` must be imported after `RATE_LIMIT`",
                    "Nothing is wrong"], 0,
                   "Reload re-runs `config` in place, but this module's own `RATE_LIMIT` still points at the old value. Read `config.RATE_LIMIT` at call time."),
        ],
        docs="https://docs.python.org/3/reference/import.html",
    ),
]

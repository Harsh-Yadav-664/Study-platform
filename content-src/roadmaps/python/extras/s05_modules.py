from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "mod-imports": {
        "hook": hook(
            picture="A module is a toolbox. When you run the file yourself, you're the owner opening it, and `__name__` is `\"__main__\"`. When another file imports it, the box is on loan, and `__name__` is the file's name. `if __name__ == \"__main__\":` is the owner-only drawer: borrowers get the tools, not your test run.",
            remember="Import runs a file once and caches it. Put script-only work under `if __name__ == \"__main__\":`.",
        ),
        "checks": [
            scenario(
                "You import a teammate's `scraper.py` in your notebook only to reuse its `parse_price()` function. The import takes four minutes and hits the shop's website 500 times. What's the cause, and the fix in `scraper.py`?",
                ["Notebooks import every module twice; use `%run scraper.py` instead",
                 "`from scraper import parse_price` loads only that function, so the slowness must be in the network library",
                 "Python recompiles the `.pyc` on every import; delete `__pycache__`",
                 "The crawl loop sits at the top level, so importing runs it; move it into `main()` under `if __name__ == \"__main__\":`"], 3,
                "Importing executes the whole file top to bottom, even for a `from ... import` of one name. With the guard, `python scraper.py` still crawls, but an import only defines the functions.",
            ),
            order(
                "Arrange the lines into a script with a `main()` and a `__main__` guard that prints `hello Asha, Ravi` then `exit 0`. (Here the argument list is written out; a real script passes `sys.argv`.)",
                ["def main(argv):",
                 "    names = argv[1:] or [\"world\"]",
                 "    print(\"hello\", \", \".join(names))",
                 "    return 0",
                 "if __name__ == \"__main__\":",
                 "    status = main([\"greet.py\", \"Asha\", \"Ravi\"])",
                 "    print(\"exit\", status)"],
                "`main` must be defined before the guard calls it, and the guard comes last so importing the file runs nothing. In a real script the last line is usually `sys.exit(main(sys.argv))`.",
                expect="hello Asha, Ravi\nexit 0",
            ),
            predict(
                """
                import sys, types
                m = types.ModuleType("units")
                exec('__all__ = ["km"]\\nkm = 1000\\ncm = 0.01\\n_secret = 7', m.__dict__)
                sys.modules["units"] = m          # as if units.py was imported

                from units import *
                print(km, "cm" in dir(), "_secret" in dir())
                del sys.modules["units"]
                """,
                ["1000 True False", "1000 True True", "1000 False False", "Error: ImportError"], 2,
                "When a module defines `__all__`, `import *` takes exactly those names, so even the public `cm` is left out. Without `__all__`, it would take every name not starting with `_`.",
            ),
        ],
    },
    "mod-packages": {
        "hook": hook(
            picture="A package is an apartment building. `import shop.models` is an address: building `shop`, flat `models`. `__init__.py` is the reception desk, which runs the first time anyone enters. A relative import (\"the flat next door\") only makes sense if you came in through the building, not if you were dropped straight into one flat.",
            remember="Run package code with `python -m pkg.module`. Relative imports need a parent package, and `__init__.py` should stay light.",
        ),
        "checks": [
            scenario(
                "Your repo has `src/shop/` and `tests/`. Tests pass on your laptop, but in CI `pytest` fails with `ModuleNotFoundError: No module named 'shop'`. A teammate proposes `sys.path.insert(0, \"../src\")` at the top of every test file. What's the better fix?",
                ["Add a `pyproject.toml` and run `pip install -e .` in CI, so `shop` is installed like any package",
                 "Copy `src/shop` into `tests/` so the import finds it locally",
                 "Rename the folder to `src/__init__.py`",
                 "Switch every test to relative imports like `from ..src.shop import cart`"], 0,
                "An editable install puts the project on the import path for every tool, from any folder. The `sys.path` hack depends on where the command is run, and `tests/` isn't a package inside `src`, so relative imports can't reach it.",
            ),
            fill(
                "`shop/__init__.py` re-exports a small public API so users write `from shop import Cart`. Fill in `__all__` so `from shop import *` gives exactly `Cart` and `Order`.",
                """
                # shop/__init__.py
                from .cart import Cart
                from .orders import Order

                __all__ = ____
                """,
                ["[Cart, Order]", "\"Cart, Order\"", "[\"Cart\", \"Order\"]", "[\"cart\", \"orders\"]"], 2,
                "`__all__` is a list of name strings. Listing the classes themselves makes `import *` raise `TypeError`, a single string is read one character at a time, and the lowercase names are submodules, not the classes.",
            ),
            review(
                "An AI refactored `analytics/__init__.py`. Now every script that does `from analytics.reports import monthly_report`, even `--help`, takes 25 seconds to start. Why?",
                """
                # analytics/__init__.py
                from .reports import monthly_report
                from .model import predictor   # loads a 1.2 GB model at import
                __all__ = ["monthly_report", "predictor"]
                """,
                ["Line 4: `__all__` forces every listed name to load on any import",
                 "Line 3: importing any submodule runs `analytics/__init__.py` first, which loads the model; import it lazily instead",
                 "Line 2: relative imports are slower than absolute ones",
                 "Nothing is wrong; `from analytics.reports import ...` skips `__init__.py`, so the delay is elsewhere"], 1,
                "`import analytics.reports` imports `analytics` first, which executes its `__init__.py`. Keep `__init__` light: load the model inside a function, or serve `predictor` lazily with a module `__getattr__`. `__all__` only matters for `import *`.",
            ),
        ],
    },
    "mod-import-system": {
        "hook": hook(
            picture="`sys.modules` is a hostel's admission register. Before admitting anyone, the warden checks it: if your name is there, you go straight to your old room. A newcomer is written in before they finish unpacking, so a visitor who arrives mid-unpack finds a half-empty room. `sys.path` is the list of towns searched, in order.",
            remember="Import checks `sys.modules` first, then searches `sys.path` in order. First match wins, and the code runs once.",
        ),
        "checks": [
            scenario(
                "Your CLI reads plugin names from a config file, like `[\"csv_export\", \"slack_notify\"]`, and each lives in `plugins/<name>.py`. How should it load the plugin's module object?",
                ["`__import__(\"plugins.\" + name)`, which returns the plugin module",
                 "`exec(f\"import plugins.{name}\")` and then look it up in `globals()`",
                 "`importlib.reload(\"plugins.\" + name)` so each run gets fresh code",
                 "`importlib.import_module(\"plugins.\" + name)` (after checking the name against the allowed list)"], 3,
                "`import_module` imports by string and returns the submodule itself. `__import__(\"plugins.csv_export\")` returns the top package `plugins`, and building code strings for `exec` is fragile and unsafe with config input.",
            ),
            order(
                "Arrange the lines into a tiny version of the import cache. The second call must reuse the cached module, so this prints `1 1`.",
                ["import sys, types",
                 "def load(name, source):",
                 "    if name in sys.modules:",
                 "        return sys.modules[name]",
                 "    sys.modules[name] = mod = types.ModuleType(name)",
                 "    exec(source, mod.__dict__)",
                 "    return mod",
                 "print(load(\"lf_cfg_demo\", \"X = 1\").X, load(\"lf_cfg_demo\", \"X = 2\").X)"],
                "The cache check comes first, so the second source never runs. The module is registered before its code executes, as real imports do, which is why circular imports find a half-built module.",
                expect="1 1",
            ),
            predict(
                """
                import importlib
                a = __import__("json.decoder")
                b = importlib.import_module("json.decoder")
                print(a.__name__, b.__name__)
                """,
                ["json.decoder json.decoder", "json json.decoder", "json json", "Error: ImportError"], 1,
                "Both import `json.decoder`, but `__import__` returns the top-level package, the same object `import json.decoder` binds. `import_module` returns the module you named.",
            ),
        ],
    },
}

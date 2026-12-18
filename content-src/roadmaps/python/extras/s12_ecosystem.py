from lib import concept, fill, hook, order, predict, review, scenario

EXTRAS = {
    "eco-packaging": {
        "hook": hook(
            picture="A library's dependency list is a recipe that says \"basmati rice, any brand\", because it has to cook in strangers' kitchens. An app's lock file is a restaurant's purchase order: this brand, this batch, every branch, so every plate tastes the same. The virtual environment is each kitchen's own pantry.",
            remember="Libraries state ranges, apps lock exact versions, and every project gets its own environment.",
        ),
        "checks": [
            scenario(
                "Your FastAPI app's tests pass on your laptop. On Monday CI fails inside a library you never installed directly: a sub-dependency released a new major version over the weekend. The repo has `pyproject.toml` with ranges but `uv.lock` is in `.gitignore`. What's the lasting fix?",
                ["Add every sub-dependency to `dependencies` with `>=` ranges",
                 "Downgrade Python in CI to match your laptop",
                 "Commit `uv.lock` and run `uv sync --locked` in CI, so CI installs exactly what you tested",
                 "Delete the virtual environment on your laptop so it matches CI"], 2,
                "An app's reproducibility comes from a committed lock file that pins every transitive version. Adding more ranges still lets the resolver pick the new release, and rebuilding your venv would just break your laptop too.",
            ),
            fill(
                "Your package `gradebook` has `def main():` in `src/gradebook/cli.py`. Fill the entry point so `pip install gradebook` gives users a `gradebook` command.",
                """
                [project.scripts]
                gradebook = "____"
                """,
                ["gradebook/cli.py:main()", "gradebook.cli:main", "python -m gradebook.cli", "gradebook.cli.main()"], 1,
                "Entry points use `module.path:function`, with dots for packages and a colon before the function, no brackets. The installer generates a small launcher that imports the module and calls it. A file path or a shell command isn't accepted there.",
            ),
            predict(
                """
                import tomllib
                doc = tomllib.loads('[project]\\nname = "gradebook"\\nversion = 1.10\\n')
                v = doc["project"]["version"]
                print(v, type(v).__name__)
                """,
                ["1.10 str", "1.10 float", "1.1 float", "Error: TOMLDecodeError"], 2,
                "Unquoted, `1.10` is a valid TOML float, so it becomes `1.1` and the trailing zero is gone. PEP 621 requires `version` to be a quoted string, and build tools reject a float. Always write `version = \"1.10\"`.",
            ),
        ],
    },
    "eco-http-apis": {
        "hook": hook(
            picture="An HTTP call is ordering at a canteen counter. The method says what you want: GET to look at the menu, POST to place an order. The status code is the counter's answer: 2xx \"here you go\", 4xx \"your order slip is wrong\", 5xx \"the kitchen broke\". And you don't stand there forever: that's the timeout.",
            remember="4xx means fix the request. 5xx means the server failed; retry only calls that are safe to repeat.",
        ),
        "checks": [
            scenario(
                "You're writing a FastAPI orders service. Which status codes fit these four outcomes, in order: (a) a new order was created, (b) the request has no auth token, (c) the token is valid but the order belongs to another shop, (d) the client sent 300 requests this minute against a limit of 100?",
                ["200, 403, 401, 503", "201, 403, 404, 400", "200, 401, 401, 500", "201, 401, 403, 429"], 3,
                "201 Created, 401 for missing or bad credentials, 403 when you know who it is but they aren't allowed, 429 Too Many Requests (ideally with `Retry-After`). Swapping 401 and 403 is the classic slip; 5xx would wrongly tell clients the server is broken.",
            ),
            order(
                "Arrange this Flask endpoint so `GET /marks?roll=21` returns the marks, and a request without `roll` gets a 400 with an error message.",
                ["from flask import Flask, request",
                 "app = Flask(__name__)",
                 "@app.get(\"/marks\")",
                 "def marks():",
                 "    roll = request.args.get(\"roll\")",
                 "    if roll is None:",
                 "        return {\"error\": \"roll is required\"}, 400",
                 "    return {\"roll\": roll, \"marks\": 87}"],
                "The decorator registers the function below it, so it sits directly above `def`. Flask turns a returned dict into JSON, and a `(body, status)` tuple sets the status code; `request.args` holds query parameters.",
            ),
            review(
                "An AI wrote this FastAPI endpoint. The mobile app shows a blank order screen instead of its \"Order not found\" message. What's wrong?",
                """
                from fastapi import FastAPI

                app = FastAPI()

                @app.get("/orders/{order_id}")
                def get_order(order_id: int):
                    order = db.get(order_id)
                    if order is None:
                        return {"error": "not found"}
                    return order
                """,
                ["Line 6: the endpoint must be `async def` or FastAPI won't call it",
                 "Line 6: `order_id` must be `str` because URLs are text",
                 "Nothing is wrong: the client can check for the `error` key",
                 "Line 9: a missing order comes back as 200 OK; raise `HTTPException(status_code=404)` instead"], 3,
                "Clients decide success from the status code, so a 200 with an error body looks like a valid but empty order. Plain `def` endpoints are fine (FastAPI runs them in a threadpool), and the `int` hint makes FastAPI convert and validate the path value.",
            ),
        ],
    },
    "eco-pydantic": {
        "hook": hook(
            picture="Pydantic is the clerk at a bank counter checking your form. Harmless things it fixes for you, like writing \"31\" as the number 31. Anything wrong it hands back with every bad box circled at once, not one per visit. Once the form is accepted, nobody inside the bank checks it again.",
            remember="Validate once at the door, get every error together, and trust the typed object inside.",
        ),
        "checks": [
            fill(
                "An endpoint receives the raw request body as a JSON string in `body`. Fill the blank to parse and validate it into an `Order` in one step with Pydantic v2.",
                """
                from pydantic import BaseModel

                class Order(BaseModel):
                    sku: str
                    qty: int

                order = Order.____(body)
                """,
                ["model_validate", "model_validate_json", "parse_raw", "model_dump_json"], 1,
                "`model_validate_json` takes JSON text and validates it directly. `model_validate` expects a dict (a string would fail), `parse_raw` is the removed v1 name, and `model_dump_json` goes the other way.",
            ),
            scenario(
                "You ask an LLM to rate support replies and parse its answer into `class Rating(BaseModel): score: int = Field(ge=1, le=5)` in default (lax) mode. Over a week the model returns `\"4\"`, `4.5` and `\"four\"`. What does Pydantic do with each?",
                ["Accepts all three, converting to 4, 4 and 4",
                 "`\"4\"` becomes 4; `4.5` and `\"four\"` raise `ValidationError`",
                 "Rejects all three because none is a plain int",
                 "`\"4\"` and `4.5` become 4; `\"four\"` raises `ValidationError`"], 1,
                "Lax mode converts only when nothing is lost: a numeric string is fine, but `4.5` would lose the fraction and `\"four\"` isn't a number. Catch the `ValidationError` and re-ask or log it rather than guessing.",
            ),
            review(
                "An AI wrote this model for a coupon form. `Coupon(code=\"DIWALI\", percent=10)` works, but clients sending `{\"code\": \"DIWALI\", \"percnt\": 50}` get a 10% discount, never an error. What's the problem?",
                """
                from pydantic import BaseModel, Field

                class Coupon(BaseModel):
                    code: str = Field(min_length=3)
                    percent: int = Field(default=10, ge=1, le=90)
                """,
                ["Line 5: `ge` and `le` can't be combined with a default",
                 "Line 4: `min_length` only works on lists",
                 "Unknown keys are ignored by default, so the typo `percnt` silently falls back to the default; add `model_config = ConfigDict(extra=\"forbid\")`",
                 "Nothing is wrong: the default protects the shop"], 2,
                "Pydantic drops extra keys unless told otherwise, so a misspelt field quietly uses the default. `extra=\"forbid\"` turns the typo into a clear 422 for the client. Constraints and defaults combine fine.",
            ),
        ],
    },
    "eco-data": {
        "hook": hook(
            picture="A NumPy array is an egg tray: every slot the same size, all packed side by side, so a machine can wash the whole tray in one pass. A Python list is a shopping bag of mixed items, and a loop picks each one up by hand.",
            remember="One dtype, packed together, one operation for the whole column. A Python loop over rows is the slow path.",
        ),
        "checks": [
            scenario(
                "A weather-station team has 2 million rows of sensor readings in a DataFrame. This line takes four minutes: `df[\"alert\"] = df.apply(lambda r: r.temp > 45 and r.humidity < 15, axis=1)`. What's the best fix?",
                ["`df[\"alert\"] = (df[\"temp\"] > 45) & (df[\"humidity\"] < 15)`",
                 "Replace `apply` with `iterrows()`, which is faster",
                 "Convert the DataFrame to a list of dicts and loop over it",
                 "Split the DataFrame into chunks and `apply` on each with `multiprocessing`"], 0,
                "Comparing whole columns runs in compiled code over packed arrays, typically hundreds of times faster than a Python function per row. `iterrows` is slower than `apply`, and multiprocessing just spreads the slow per-row approach over cores.",
            ),
            order(
                "Arrange the lines to print the top three cities by revenue from paid orders only.",
                ["import pandas as pd",
                 "df = pd.read_csv(\"sales.csv\")",
                 "paid = df[df[\"status\"] == \"paid\"]",
                 "revenue = paid[\"price\"] * paid[\"qty\"]",
                 "by_city = revenue.groupby(paid[\"city\"]).sum()",
                 "print(by_city.sort_values(ascending=False).head(3))"],
                "Filter first so unpaid rows never count, then compute revenue as a vectorised column product, group it by the matching city column, and sort descending before taking the head.",
            ),
            concept(
                "What does this print?",
                ["[0, 1, 2, 3, 4] for both", "`a` is [0, 99, 2, 3, 4], the list `x` is unchanged",
                 "`a` is unchanged, the list `x` is [0, 99, 2, 3, 4]", "Both become [0, 99, 2, 3, 4]"], 1,
                "A NumPy slice is a **view** onto the same memory, so writing through `b` changes `a`. A list slice is a new list, so `y` is a copy. Use `a[1:3].copy()` when you need independent data.",
                code="""
                import numpy as np
                a = np.arange(5)
                b = a[1:3]
                b[0] = 99
                x = [0, 1, 2, 3, 4]
                y = x[1:3]
                y[0] = 99
                print(a.tolist(), x)
                """,
            ),
        ],
    },
    "eco-tooling": {
        "hook": hook(
            picture="Type hints are labels on spice jars. Python never reads the labels while cooking: it will happily pour salt from the jar marked sugar. mypy is the friend who reads every label before you start and says \"that jar says sugar, but you're putting it in the dal\". ruff is the one who tidies the shelf.",
            remember="Hints are checked by tools before the code runs, never by Python while it runs.",
        ),
        "checks": [
            fill(
                "mypy reports `Item \"None\" of \"str | None\" has no attribute \"split\"` on line 3. Fill line 2 so mypy is satisfied AND the last line prints `['', 'chai']`.",
                """
                def first_word(text: str | None) -> str:
                    ____
                    return text.split()[0]
                print([first_word(t) for t in (None, "chai time")])
                """,
                ["assert text is not None", "if text is None: return \"\"", "text = str(text)",
                 "# type: ignore[union-attr]"], 1,
                "A real `None` check narrows the type for mypy and handles the case at runtime. `assert` also satisfies mypy but crashes on `None`, `str(None)` gives `'None'`, and the ignore comment only hides the warning.",
                expect="['', 'chai']",
            ),
            scenario(
                "Your team turns on `mypy --strict` for a 60,000-line Django codebase and gets 4,200 errors. The lead wants type checking without stopping feature work. What's the sensible plan?",
                ["Add `# type: ignore` to every reported line so CI goes green today",
                 "Start with default mypy, enforce strict settings per module for new and touched code, and tighten module by module",
                 "Drop mypy and rely on hints being checked at runtime",
                 "Freeze features for a month and fix all 4,200 errors first"], 1,
                "Gradual typing is designed for this: mypy's per-module config lets new code meet the strict bar while old modules catch up. Blanket ignores hide real bugs forever, and Python never checks hints at runtime.",
            ),
            review(
                "An AI added this to `pyproject.toml` and says it \"enables strict linting\". `ruff check .` still passes on a file with a bare `except:` and an unused import. What's wrong?",
                """
                [tool.ruff]
                line-length = 100

                [tool.ruff.lint]
                select = ["E", "F", "B"]
                ignore = ["F", "E722"]
                """,
                ["Line 2: a line length over 88 disables linting",
                 "Line 5: rule families must be lowercase",
                 "Nothing is wrong: E722 only covers `except Exception`",
                 "Line 6: ignoring all of `F` turns off unused-import checks (F401), and E722 is the bare-except rule"], 3,
                "`ignore` wins over `select` for the codes it matches, so `\"F\"` silences every Pyflakes rule, including F401, and `E722` is exactly the bare `except:` check. Ignore single codes only when you have a reason.",
            ),
        ],
    },
    "eco-llm-apps": {
        "hook": hook(
            picture="Calling an LLM is hiring a brilliant contractor you pay by the word. Sometimes their line is busy, so you call back later, waiting longer each time. You never give them the keys to the safe, and you check their work before using it, because letters from strangers on their desk may contain instructions of their own.",
            remember="Model output is untrusted input: cap it, validate it, and never let it act alone.",
        ),
        "checks": [
            scenario(
                "A nightly job summarises 10,000 support tickets with an LLM. The first bill is ten times your estimate. The logs show a few tickets are 300-message email threads pasted in whole, and no output limit is set. What do you change first?",
                ["Switch to streaming responses, which are billed at a lower rate",
                 "Retry each failed call more times so fewer tickets are skipped",
                 "Count tokens before sending, trim or chunk long threads, set a max output tokens limit, and add a spend alert",
                 "Run the job with more concurrency so it finishes sooner"], 2,
                "You pay per input and output token, so a few huge prompts and unbounded replies dominate the bill. Streaming changes when you see text, not what you pay, and more concurrency only spends the money faster.",
            ),
            order(
                "Arrange the lines to compute exponential backoff delays: start at `base`, double each attempt, never exceed `cap`. It should print `[0.5, 1.0, 2.0, 4.0, 4.0]`.",
                ["def delays(base, cap, tries):",
                 "    out = []",
                 "    for attempt in range(tries):",
                 "        wait = min(cap, base * 2 ** attempt)",
                 "        out.append(wait)",
                 "    return out",
                 "print(delays(0.5, 4.0, 5))"],
                "Each retry waits twice as long as the last, and `min` caps it so a long outage doesn't mean hour-long sleeps. In real code, add random jitter and prefer the server's `Retry-After` header when it sends one.",
                expect="[0.5, 1.0, 2.0, 4.0, 4.0]",
            ),
            review(
                "An AI wrote this to tag 5,000 product descriptions. Within seconds almost every call fails with 429 errors. What's the fix?",
                """
                import asyncio

                async def tag_all(client, texts):
                    tasks = [client.tag(t) for t in texts]
                    return await asyncio.gather(*tasks)
                """,
                ["Line 4: list comprehensions can't hold coroutines",
                 "Line 5: `gather` fires all 5,000 requests at once; limit concurrency with an `asyncio.Semaphore` (say 10 at a time)",
                 "Line 5: `gather` runs the calls one by one, so it's too slow",
                 "Nothing is wrong: 429 means the provider is down"], 1,
                "`gather` starts every coroutine together, which blows straight through the provider's rate limit. Wrap each call in `async with sem:` so only a fixed number run at once. 429 means slow down, not that the service is down.",
            ),
        ],
    },
    "eco-whats-new": {
        "hook": hook(
            picture="Python ships a new version every October, like a new edition of a textbook. Each edition gets about two years of corrections and three more of urgent fixes only, then it's taken off the shelf. Old copies still open, but nobody patches their holes any more.",
            remember="A new version each October, about five years of support each. Build on one that's still supported.",
        ),
        "checks": [
            scenario(
                "A client's billing server runs Python 3.9 and their vendor wants to keep it \"because it works\". Python 3.9 reached end of life in October 2025. What's the real risk you explain to them?",
                ["The interpreter stops running after its end-of-life date",
                 "It still runs, but security holes found in Python itself won't be fixed, and libraries are dropping 3.9, so patched versions of dependencies won't install",
                 "Python 3.9 code can't import modules written for 3.12",
                 "Nothing changes as long as no new features are needed"], 1,
                "End of life means no more fixes, not a shutdown. The bigger trap is the ecosystem: new releases of libraries, including security fixes, require newer Pythons, so the server gets stuck on vulnerable versions.",
            ),
            fill(
                "A CSV import fails with three errors grouped together. Fill the blank so this prints `2` and then `missing column`.",
                """
                errors = ExceptionGroup("upload", [ValueError("row 3"), ValueError("row 9"), KeyError("email")])
                try:
                    raise errors
                except* ValueError as eg:
                    print(____)
                except* KeyError:
                    print("missing column")
                """,
                ["len(errors.exceptions)", "len(eg.exceptions)", "eg.exceptions", "len(eg)"], 1,
                "Inside `except*`, `eg` is a new group holding only the matching exceptions, here the two `ValueError`s, and both handlers run. `errors.exceptions` is the original group of three, and an exception group has no `len()`.",
                expect="2\nmissing column",
            ),
            predict(
                """
                names = ["Asha", "Ravi"]
                print(f"{'\\n'.join(names)}")
                """,
                ["Asha\\nRavi", "Asha\nRavi", "Error: SyntaxError", "['Asha', 'Ravi']"], 1,
                "Since Python 3.12 (PEP 701), f-string expressions may contain backslashes and reuse quotes, so the join with a real newline works. Before 3.12 this line was a `SyntaxError`.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.
# CI runs Python 3.12 with numpy and pandas but not pydantic, so executed code
# here sticks to those.
from lib import concept, fill, predict, scenario  # noqa: E402

_MORE = {
    "eco-packaging": [
        scenario(
            "On a fresh Ubuntu laptop, `pip install requests` fails with `error: externally-managed-environment`. A forum post says to add `--break-system-packages`. What should you do?",
            ["Make a virtual environment for the project (`uv venv` or `python -m venv .venv`) and install there. The system Python belongs to the OS and its own tools",
             "Use `--break-system-packages`; the warning is just noise",
             "Run `sudo pip install requests`",
             "Uninstall the system Python and install your own over it"], 0,
            """
            Modern Linux distros protect their Python because OS tools depend on exactly those package versions. Installing over them can break the system. A per-project environment keeps every project's packages separate and safe to delete.
            """,
        ),
        scenario(
            "Your library `shopkit` can export reports to Excel using `openpyxl`, but most users never need it. You also use `pytest` while developing. Where does each belong in `pyproject.toml`?",
            ["`openpyxl` in `[project.optional-dependencies]` as an `excel` extra (users run `pip install shopkit[excel]`), and `pytest` in `[dependency-groups]` under `dev`, which is never published",
             "Both in `[project] dependencies`",
             "Both in `[dependency-groups]`",
             "`openpyxl` in `[dependency-groups]` and `pytest` as an extra"], 0,
            """
            Extras are optional features your users can choose to install, so they ship with the package's metadata. Dependency groups are for your own development tools and aren't part of what users install. Putting everything in `dependencies` makes every user download Excel and test tools.
            """,
        ),
        scenario(
            "You move your code into `src/gradebook/`. Now running `pytest` fails with `ModuleNotFoundError: No module named 'gradebook'`, though the files are right there. What's the fix?",
            ["Install the project into its environment in editable mode (`uv sync`, or `pip install -e .`), so `gradebook` is importable from anywhere",
             "Move the tests inside `src/gradebook/`",
             "Add `sys.path.append(\"src\")` at the top of every test",
             "Rename the folder back; the src layout doesn't work with pytest"], 0,
            """
            The src layout deliberately stops Python from importing your code just because it's in the current folder. Tests then run against the installed package, the same way users get it, which catches packaging mistakes early. An editable install points at your source, so edits show up without reinstalling.
            """,
        ),
        predict(
            """
            print("3.10" > "3.9", (3, 10) > (3, 9))
            """,
            ["False True", "True True", "True False", "False False"], 0,
            """
            Strings compare character by character, and `"1"` comes before `"9"`, so `"3.10"` looks smaller. Tuples of numbers compare correctly. That's why version checks use `sys.version_info >= (3, 10)` or the `packaging` library, never plain strings.
            """,
        ),
        fill(
            "Tools keep their settings under `[tool.*]` in `pyproject.toml`. Fill the blank so this prints `['E', 'F']`.",
            """
            import tomllib
            doc = tomllib.loads('[tool.ruff]\\nline-length = 100\\n[tool.ruff.lint]\\nselect = ["E", "F"]\\n')
            print(doc____)
            """,
            ['["tool"]["ruff"]["lint"]["select"]', '["tool.ruff.lint"]["select"]', '["ruff"]["lint"]["select"]', '["tool"]["ruff"]["select"]'], 0,
            """
            In TOML, a dotted table name like `[tool.ruff.lint]` means nested tables, so the data is a dict inside a dict inside a dict. There's no key literally called `"tool.ruff.lint"`.
            """,
            expect="['E', 'F']",
        ),
    ],
    "eco-http-apis": [
        scenario(
            "Your checkout calls a payment API with `POST /charges`. On a timeout, your retry helper sends the same request again. Some customers get charged twice. What's the right approach?",
            ["Don't blindly retry non-idempotent requests. Send an idempotency key with the POST (most payment APIs support one) so a repeat is recognised as the same charge",
             "Increase the timeout to 5 minutes so retries never happen",
             "Retry with PUT instead of POST",
             "Retry only twice instead of three times"], 0,
            """
            A timeout doesn't mean the charge failed; the server may have done it and the reply got lost. GET, PUT and DELETE can be repeated safely, POST can't. An idempotency key lets the server spot the repeat and return the first result.
            """,
        ),
        scenario(
            "A script calls a cricket stats API 5,000 times with `requests.get(url)` in a loop. It takes 20 minutes, mostly in connecting. What's the easy speed-up?",
            ["Use one `requests.Session()` (or an `httpx.Client`) for all calls, so connections are reused instead of opened fresh each time",
             "Add `stream=True` to every request",
             "Use `urllib` instead of `requests`",
             "Set `timeout=0` so requests don't wait"], 0,
            """
            Each bare `requests.get` opens a new connection, which for HTTPS means a fresh TLS handshake every time. A Session keeps connections open and reuses them, often several times faster. `timeout=0` would just make every call fail.
            """,
        ),
        scenario(
            "On the office network, your script fails with `SSLError: certificate verify failed`. An AI suggests `requests.get(url, verify=False)`. What should you do instead?",
            ["Point requests at the company's CA certificate (for example `verify=\"/path/corp-ca.pem\"` or the `REQUESTS_CA_BUNDLE` variable). Turning verification off lets anyone in the middle read and change the traffic",
             "Use `verify=False` but only for GET requests",
             "Switch the URL from https to http",
             "Catch `SSLError` and retry until it works"], 0,
            """
            Corporate networks often inspect traffic with their own certificate authority, which your Python doesn't trust yet. Trusting that specific CA fixes the error safely. `verify=False` and plain http both remove the protection that stops attackers reading tokens and data.
            """,
        ),
        fill(
            "A tracking link arrives as `https://shop.io/track?order=A17&lang=hi`. Fill the blank so this prints the order code `A17`.",
            """
            from urllib.parse import urlparse, parse_qs
            u = urlparse("https://shop.io/track?order=A17&lang=hi")
            print(____)
            """,
            ['parse_qs(u.query)["order"][0]', 'parse_qs(u.query)["order"]', 'u.query["order"]', "u.path"], 0,
            """
            `parse_qs` returns a list for every key, because a query string can repeat a key (`?tag=a&tag=b`). So you take `[0]` for a single value. `u.query` is just the raw text, and `u.path` is `/track`.
            """,
            expect="A17",
        ),
    ],
    "eco-pydantic": [
        scenario(
            "Clients of your order API sometimes send `quantity` misspelled as `qty`. The model has `quantity: int = 1`, so those orders quietly go through with quantity 1. How do you make the mistake visible?",
            ["Set `model_config = ConfigDict(extra=\"forbid\")`, so unknown fields like `qty` cause a validation error (FastAPI returns 422)",
             "Make `quantity` an `Optional[int]`",
             "Use `strict=True`, which also rejects unknown keys",
             "Add `qty: int` as a second field"], 0,
            """
            By default Pydantic ignores extra keys, so a typo just falls back to the default. `extra=\"forbid\"` rejects them and tells the client exactly which field is wrong. Strict mode is about type coercion, not unknown keys.
            """,
        ),
        scenario(
            "A service reads settings with `os.getenv`. `DEBUG=false` in the environment still turns debug on, and `PORT` arrives as a string. A teammate suggests `pydantic-settings`. What does it give you?",
            ["A `BaseSettings` class reads environment variables and validates them by type, so `\"false\"` becomes `False` and `PORT` becomes an int, with a clear error at startup if something is wrong",
             "It encrypts environment variables",
             "It stores settings in a database",
             "It's the same as `os.getenv`, just shorter"], 0,
            """
            Environment variables are always text, and `bool(\"false\")` is True. `pydantic-settings` applies the same validation as models, so settings get real types and bad values fail at startup instead of deep inside a request.
            """,
        ),
        scenario(
            "After adding Pydantic, a teammate validates every dict through a model inside a tight loop that processes 2 million internal records already checked at the API. The job got 5x slower. What's the better rule?",
            ["Validate at the boundaries, where outside data comes in (requests, files, LLM output). Inside, pass the validated objects around or use plain dataclasses",
             "Validate twice to be extra safe",
             "Turn on strict mode to make validation faster",
             "Replace Pydantic with `eval` for speed"], 0,
            """
            Validation has a cost, and internal data that's already been checked doesn't need it again. Check untrusted input once at the edge, then trust your own typed objects. Strict mode changes coercion rules, not the per-record cost.
            """,
        ),
        concept(
            "Which pick fits best for each: (1) a request body from a public API, (2) a fast internal record type with no validation, (3) describing the shape of JSON dicts so mypy can check them, with no runtime cost?",
            ["(1) Pydantic model, (2) dataclass, (3) TypedDict",
             "(1) TypedDict, (2) Pydantic model, (3) dataclass",
             "(1) dataclass, (2) TypedDict, (3) Pydantic model",
             "Pydantic model for all three"], 0,
            """
            Pydantic checks and converts untrusted data at runtime. Dataclasses are light classes with no validation. TypedDict only tells the type checker what keys a plain dict has; at runtime it's just a dict.
            """,
        ),
        fill(
            "A Pydantic model copies a `[]` default for every object, but a dataclass refuses a plain list default. Fill the blank so each cart gets its own list and this prints `[]`.",
            """
            from dataclasses import dataclass, field

            @dataclass
            class Cart:
                items: list = ____

            a, b = Cart(), Cart()
            a.items.append("chai")
            print(b.items)
            """,
            ["field(default_factory=list)", "[]", "field(default=[])", "list"], 0,
            """
            `default_factory` calls `list()` for each new object. A bare `[]` (or `default=[]`) would be shared by every cart, so dataclasses raise `ValueError` to stop that bug. Pydantic is safe here because it copies defaults for you.
            """,
            expect="[]",
        ),
    ],
    "eco-data": [
        predict(
            """
            import numpy as np
            a = np.array([200, 100], dtype=np.uint8)
            print(a + a)
            """,
            ["[144 200]", "[400 200]", "[255 200]", "Error: OverflowError"], 0,
            """
            NumPy integers have a fixed size. `uint8` holds 0 to 255, so 400 wraps around to 400 - 256 = 144 with no error. Python ints never overflow, which is why this surprises people. Pick a wide enough dtype, especially when loading images or sensor data.
            """,
        ),
        predict(
            """
            import pandas as pd
            df = pd.DataFrame({"city": ["Pune", "Delhi", "Pune"], "amt": [100, 50, 30]})
            s = df.groupby("city")["amt"].sum()
            print(s.index.tolist(), s.tolist())
            """,
            ["['Delhi', 'Pune'] [50, 130]", "['Pune', 'Delhi'] [130, 50]", "['Pune', 'Delhi', 'Pune'] [100, 50, 30]", "['Delhi', 'Pune'] [50, 100]"], 0,
            """
            `groupby` gathers rows by city and `sum` adds each group's amounts. The groups come out sorted by key by default, so Delhi is first. Pass `sort=False` to keep first-seen order.
            """,
        ),
        scenario(
            "A revenue report joins orders to customers with `orders.merge(customers, on=\"customer_id\")`. Finance says the total is ₹2 lakh lower than the orders table alone. Some orders came from guest checkouts with no customer row. What happened?",
            ["The default merge is an inner join, which drops orders with no matching customer. Use `how=\"left\"` to keep every order, then look at the rows where customer fields are missing",
             "`merge` rounds the amounts",
             "Guest orders have negative amounts",
             "Use `pd.concat` instead of `merge`"], 0,
            """
            An inner join keeps only keys found on both sides, so unmatched orders silently disappear. A left join keeps all rows from the left table and fills missing customer data with NaN. Always compare row counts before and after a merge.
            """,
        ),
        scenario(
            "To give Pune customers a discount, a notebook runs `df[df.city == \"Pune\"][\"discount\"] = 10`. Pandas shows a warning (or nothing, with Copy-on-Write) and `df` is unchanged. What's the right way?",
            ["`df.loc[df.city == \"Pune\", \"discount\"] = 10`, which selects rows and column in one step and writes to `df` itself",
             "Add `inplace=True` to the line",
             "Run the same line twice",
             "Use `df.iloc[df.city == \"Pune\"][\"discount\"] = 10`"], 0,
            """
            The first `[...]` makes a new filtered DataFrame, and the second assignment changes that temporary copy, not `df`. With Copy-on-Write (the default in pandas 3), chained assignment never works. One `.loc[rows, column]` writes straight into the original.
            """,
        ),
        fill(
            "Rows are students and columns are subjects. Fill the axis so this prints the average per subject: `[70.0, 80.0]`.",
            """
            import numpy as np
            marks = np.array([[70, 80], [90, 60], [50, 100]])
            print(marks.mean(axis=____).tolist())
            """,
            ["0", "1", "None"], 0,
            """
            `axis=0` collapses down the rows, giving one value per column (per subject). `axis=1` collapses across columns, giving one value per student. `None` averages everything into one number.
            """,
            expect="[70.0, 80.0]",
        ),
    ],
    "eco-tooling": [
        scenario(
            "Your team uses pre-commit hooks for ruff and mypy, but badly formatted code with unused imports still lands on `main`. Some people commit with `--no-verify`, and one never installed the hooks. What closes the gap?",
            ["Run the same checks in CI on every pull request and block merging when they fail. Local hooks are a convenience, CI is the gate",
             "Ask everyone to promise not to use `--no-verify`",
             "Delete the pre-commit config and rely on code review",
             "Run ruff only once a month"], 0,
            """
            Hooks only run on machines where they're installed, and anyone can skip them. CI runs for every change no matter who made it. Keep the versions the same in both so a pass locally means a pass in CI.
            """,
        ),
        scenario(
            "A file has `user = get_user(id)  # type: ignore` to silence one mypy error. Months later someone breaks that line in a new way, and mypy stays quiet. What would have prevented it?",
            ["A narrow suppression with the error code, like `# type: ignore[attr-defined]`, so only that one kind of error is hidden (and `warn_unused_ignores` flags stale ones)",
             "Putting `# type: ignore` at the top of the file",
             "Switching to `# noqa`",
             "Running mypy without `--strict`"], 0,
            """
            A bare `# type: ignore` hides every error on that line, today's and tomorrow's. Adding the code hides only the known issue. `# noqa` is for linters like ruff, not mypy, and a file-level ignore hides even more.
            """,
        ),
        scenario(
            "Code review keeps missing `def add(item, cart=[])` bugs, where items leak between calls. Which ruff rule family would flag this automatically?",
            ["`B` (flake8-bugbear), whose rule B006 flags mutable default arguments",
             "`E` (pycodestyle) style errors",
             "`I` (isort) import order",
             "`UP` (pyupgrade) modern syntax"], 0,
            """
            Bugbear (`B`) catches likely bugs and design problems, like mutable defaults and `except:` with no type. `E` is mostly style, `I` sorts imports and `UP` rewrites old syntax. Add `B` to `select` in `[tool.ruff.lint]`.
            """,
        ),
        concept(
            "You want ruff to flag `eval(user_text)`, `subprocess.run(cmd, shell=True)` and hard-coded passwords. Which rule family do you turn on?",
            ["`S` (flake8-bandit security checks)",
             "`F` (pyflakes)",
             "`SIM` (simplify)",
             "`E` (pycodestyle)"], 0,
            """
            The `S` rules come from Bandit and look for risky calls and secrets in code. `F` finds things like unused names and undefined variables, `SIM` suggests simpler code, and `E` is formatting style.
            """,
        ),
        fill(
            "This is the fix ruff's B006 rule asks for. Fill the default so each call gets a fresh cart and this prints `['milk']`.",
            """
            def add(item, cart=____):
                cart = [] if cart is None else cart
                cart.append(item)
                return cart

            add("tea")
            print(add("milk"))
            """,
            ["None", "[]", "list()"], 0,
            """
            Defaults are evaluated once, when `def` runs, so a `[]` default is one list shared by every call, and the second call sees `tea`. Using `None` and creating the list inside the function gives a new one each time.
            """,
            expect="['milk']",
        ),
    ],
    "eco-llm-apps": [
        scenario(
            "A student pushes a project to a public GitHub repo with an LLM API key in `config.py`. They notice an hour later, delete the file and push again. Is that enough?",
            ["No. The key is still in git history and bots scan GitHub within minutes. Revoke and rotate the key at the provider first, then remove it from history and load keys from environment variables",
             "Yes, deleting the file removes the key",
             "Yes, as long as the repo is made private now",
             "No, but making a new commit that changes one letter of the key is enough"], 0,
            """
            Anything ever pushed can already be copied, and old commits still contain it. Only revoking the key makes the leaked copy useless. Then keep keys in env vars or a secrets manager, and add a secret scanner to CI.
            """,
        ),
        scenario(
            "Your study-helper chat UI shows a blank screen for 40 seconds while the model writes a long answer, and users think it's broken. The API call itself is fine. What improves this most?",
            ["Stream the response and show text as it arrives, so the first words appear in a second or two",
             "Raise the timeout to 120 seconds",
             "Ask for a shorter `max_tokens` so every answer is cut off early",
             "Send the same request twice and use whichever finishes first"], 0,
            """
            Streaming doesn't make the total faster, but people see progress almost at once, which is what feels fast. Cutting `max_tokens` truncates answers, and duplicate requests double the cost.
            """,
        ),
        scenario(
            "A support bot logs every full prompt and reply for debugging. Customers paste phone numbers, addresses and order IDs into chats. A security review flags the logs. What should change?",
            ["Redact or mask personal data before logging (and before sending to the model if it isn't needed), keep logs short-lived, and log IDs instead of full text",
             "Encrypt the log file name",
             "Log only during office hours",
             "Nothing; logs are internal"], 0,
            """
            Logs get copied, searched and kept for a long time, so personal data in them is a leak waiting to happen. Strip what you don't need, store references instead of raw text, and limit who can read logs and for how long.
            """,
        ),
        fill(
            "Model output is untrusted, even when you asked for JSON. Fill the type check so only whole-number scores from 1 to 10 are accepted. It should print `7`, `rejected`, `rejected`.",
            """
            import json

            def parse_score(reply):
                score = json.loads(reply).get("score")
                if not isinstance(score, ____) or not 1 <= score <= 10:
                    raise ValueError("bad score")
                return score

            for r in ['{"score": 7}', '{"score": "7; DROP"}', '{"score": 42}']:
                try:
                    print(parse_score(r))
                except ValueError:
                    print("rejected")
            """,
            ["int", "str", "object"], 0,
            """
            The model can return any type and any value, so check both. With `int`, the text answer fails the type check and 42 fails the range check. With `str` or `object`, the text slips past the type check and comparing it with numbers crashes with `TypeError`.
            """,
            expect="7\nrejected\nrejected",
        ),
    ],
    "eco-whats-new": [
        predict(
            """
            print(0.1 + 0.2 + 0.3 == 0.6, sum([0.1, 0.2, 0.3]) == 0.6)
            """,
            ["False True", "False False", "True True", "True False"], 0,
            """
            Since Python 3.12, the built-in `sum()` adds floats with extra care (compensated summation), so small rounding errors don't pile up. Plain `+` still rounds after each step. On 3.11 or older, both would be False.
            """,
            prompt="On Python 3.12 or newer, what does this print?",
        ),
        scenario(
            "It's December 2026 and you're starting a new FastAPI project. A teammate suggests Python 3.10 'because it's stable'. What's the better choice?",
            ["The newest release your key libraries support (3.14, or 3.13 if a dependency lags). 3.10 reached end of life in October 2026 and gets no security fixes",
             "3.10, since older versions are always safer",
             "The 3.15 alpha, to get new features early",
             "Python 2.7, since it never changes"], 0,
            """
            Each version gets about five years of support, and new projects should start near the front of that window. Check your dependencies' support first, then pick the newest that works. Alphas aren't for production, and end-of-life versions stop getting security patches.
            """,
        ),
        scenario(
            "After upgrading an old attendance script from Python 3.11 to 3.13, it crashes with `ModuleNotFoundError: No module named 'imghdr'`. The code hasn't changed. What happened?",
            ["Python 3.13 removed a set of old 'dead battery' modules (like `imghdr`, `cgi` and `telnetlib`). Replace it with a maintained alternative, such as checking the file signature or using Pillow",
             "The virtual environment is broken; reinstall Python",
             "`imghdr` was renamed to `imagehdr`",
             "Modules can't be imported on 3.13 without `pip install`"], 0,
            """
            PEP 594 deprecated about 19 rarely used modules in 3.11 and removed them in 3.13. The 'What's New' page lists removals, so read it before upgrading, and run your tests with warnings turned on to catch deprecations early.
            """,
        ),
        scenario(
            "Code written on your laptop runs fine on Python 3.14, but the shared college server on 3.12 refuses to start it with `SyntaxError` on the line `except ValueError, TypeError:`. Why?",
            ["Catching several exceptions without brackets is new in 3.14. Write `except (ValueError, TypeError):` to support older versions, and set `requires-python` to match what you use",
             "The server's Python is broken",
             "That syntax was removed in 3.12",
             "The line needs `from __future__ import annotations`"], 0,
            """
            New syntax only parses on the version that introduced it. The bracket form works on every Python 3. Declaring `requires-python` in `pyproject.toml` stops installers from putting your code on a Python too old to run it.
            """,
        ),
        fill(
            "Python 3.11 lets you attach extra context to an error without changing its message. Fill the blank so this prints `['while reading row 7 of marks.csv']`.",
            """
            try:
                try:
                    int("12a")
                except ValueError as e:
                    e.____("while reading row 7 of marks.csv")
                    raise
            except ValueError as e:
                print(e.__notes__)
            """,
            ["add_note", "with_traceback", "__init__"], 0,
            """
            `add_note` (PEP 678) stores extra lines in `__notes__`, and tracebacks print them under the error. The original type and message stay the same, so `except ValueError` still works. The other methods add no notes, so `__notes__` doesn't exist.
            """,
            expect="['while reading row 7 of marks.csv']",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

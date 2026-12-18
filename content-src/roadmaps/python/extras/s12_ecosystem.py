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

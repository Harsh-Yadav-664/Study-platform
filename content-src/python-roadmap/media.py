"""Diagrams and videos for roadmap topics.

Diagrams are our own: boxes on a small grid, joined by arrows. The site draws them as SVG.
Videos are embedded with YouTube's own player (privacy-enhanced mode), never downloaded or re-hosted.
Add `start` / `end` (seconds) only after watching the part you mean, so the clip is exactly that part.

    box(id, label, col, row, sub=None, tone="plain")      tone: plain | name | object | accent | muted
    arrow(a, b, label=None, dashed=False)
    diagram(title, caption, boxes, arrows)
    video(youtube_id, title, by, why, start=None, end=None)
"""

from __future__ import annotations


def box(id: str, label: str, col: int, row: int, sub: str | None = None, tone: str = "plain") -> dict:
    return {"id": id, "label": label, "sub": sub, "col": col, "row": row, "tone": tone}


def arrow(a: str, b: str, label: str | None = None, dashed: bool = False) -> dict:
    return {"from": a, "to": b, "label": label, "dashed": dashed}


def diagram(title: str, caption: str, boxes: list[dict], arrows: list[dict]) -> dict:
    return {"kind": "diagram", "title": title, "caption": caption, "boxes": boxes, "arrows": arrows}


def video(youtube_id: str, title: str, by: str, why: str, start: int | None = None, end: int | None = None) -> dict:
    return {"kind": "video", "youtube": youtube_id, "title": title, "by": by, "why": why, "start": start, "end": end}


# ---------------------------------------------------------------- videos (IDs checked against YouTube search results)

V_NAMES = video("_AEJHKGk9ns", "Facts and myths about Python names and values", "Ned Batchelder, PyCon 2015",
                "The clearest explanation of names, objects and aliasing there is.")
V_LOOP = video("EnSu9hHGq5o", "Loop like a native", "Ned Batchelder, PyCon 2013",
               "How for loops really work, and how to stop writing index loops.")
V_DICTS = video("npw4s1QTmPg", "Modern Python dictionaries", "Raymond Hettinger, PyCon 2017",
                "How dicts got fast and compact, from the person who explains it best.")
V_DECORATORS = video("FsAPt_9Bf3U", "Decorators", "Corey Schafer",
                     "Builds a decorator step by step, from closures to real use.")
V_SUPER = video("EiOglTERPEo", "Super considered super!", "Raymond Hettinger, PyCon 2015",
                "What super() actually does, and why the MRO makes it powerful.")
V_CONCURRENCY = video("MCs5OvhV9S4", "Python concurrency from the ground up: LIVE!", "David Beazley, PyCon 2015",
                      "Threads, processes and coroutines built live from scratch.")
V_ASYNC_KEYNOTE = video("ZzfHjytDceU", "Topics of interest (Python asyncio)", "David Beazley, keynote",
                        "A frank look at how async works and where it gets hard.")
V_MODULES = video("0oTh1CXRaQ0", "Modules and packages: live and let die!", "David Beazley, PyCon 2015",
                  "Everything about import, packages and the module cache.")
V_CLASS_TOOLKIT = video("HTLu2DFOdTg", "Python's class development toolkit", "Raymond Hettinger, PyCon 2013",
                        "Instance, class and static methods and properties, shown on one evolving class.")
V_DATACLASSES = video("T-TwcmT6Rcw", "Dataclasses: the code generator to end all code generators", "Raymond Hettinger, PyCon 2018",
                      "What @dataclass writes for you, and when to use it.")
V_STOP_CLASSES = video("o9pEzgHorH0", "Stop writing classes", "Jack Diederich, PyCon 2012",
                       "When a function beats a class. A good check on over-engineering.")
V_MEMORY = video("F6u5rhUQ6dU", "Memory management in Python: the basics", "Nina Zakharenko, PyCon 2016",
                 "Reference counting, garbage collection and the GIL, with drawings.")
V_LEGB = video("QVdf0LgmICw", "Variable scope: the LEGB rule, global and nonlocal", "Corey Schafer",
               "Walks through each scope with small examples.")
V_CONTEXT = video("-aKFBoZpiqA", "Context managers", "Corey Schafer",
                  "Writes a context manager as a class and with contextlib.")
V_PEP8 = video("wf-BqAjZb8M", "Beyond PEP 8: best practices for beautiful, intelligible code", "Raymond Hettinger, PyCon 2015",
               "Why style rules matter less than clear code, with a real refactor.")
V_IDIOMATIC = video("OSGv2VnC0go", "Transforming code into beautiful, idiomatic Python", "Raymond Hettinger, PyCon 2013",
                    "Dozens of small rewrites: enumerate, zip, dict tricks and more.")
V_BIGO = video("duvZ-2UK0fc", "Big-O: how code slows as data grows", "Ned Batchelder, PyCon 2018",
               "Big-O explained without maths jargon, with Python examples.")
V_UNICODE = video("sgHbC6udIqc", "Pragmatic Unicode, or, how do I stop the pain?", "Ned Batchelder, PyCon 2012",
                  "Bytes vs text, and the rules that end encoding errors.")
V_TESTING = video("FxSsnHeWQBY", "Getting started testing", "Ned Batchelder, PyCon 2014",
                  "Why and how to write tests, from zero.")
V_FUNCTIONS = video("rrBJVMyD-Gs", "HOWTO write a function", "Jack Diederich, PyCon 2018",
                    "What makes a function easy to read, call and change.")


# ---------------------------------------------------------------- diagrams

D_NAMES = diagram(
    "Names point at objects",
    "Assignment attaches a name. b = a adds a second name to the same list; it copies nothing.",
    [
        box("a", "a", 0, 0, tone="name"),
        box("b", "b", 0, 1, tone="name"),
        box("lst", "[1, 2, 3]", 2, 0, "list object", tone="object"),
        box("x", "x", 0, 2, tone="name"),
        box("five", "5", 2, 2, "int object", tone="object"),
    ],
    [arrow("a", "lst"), arrow("b", "lst", "b = a"), arrow("x", "five")],
)

D_COPY = diagram(
    "Alias, shallow copy, deep copy",
    "A shallow copy makes a new outer list but shares the inner ones. Only deepcopy copies all the way down.",
    [
        box("a", "a", 0, 0, tone="name"),
        box("alias", "alias = a", 0, 1, tone="name"),
        box("shallow", "s = a.copy()", 0, 2, tone="name"),
        box("outer", "outer list", 2, 0, "[ •, • ]", tone="object"),
        box("outer2", "new outer list", 2, 2, "[ •, • ]", tone="object"),
        box("inner", "inner lists", 4, 1, "[1, 2]  [3, 4]", tone="accent"),
    ],
    [arrow("a", "outer"), arrow("alias", "outer"), arrow("shallow", "outer2"),
     arrow("outer", "inner"), arrow("outer2", "inner", "shared")],
)

D_DICT = diagram(
    "How a dict finds a key",
    "The key is hashed, the hash picks a slot, then == confirms it is really the same key. That's why lookups are O(1) on average.",
    [
        box("key", "'apple'", 0, 0, "key", tone="name"),
        box("hash", "hash('apple')", 1, 0, "big integer"),
        box("slot", "slot 5", 2, 0, "hash % table size"),
        box("eq", "key == 'apple'?", 3, 0, "check for a collision"),
        box("val", "value", 4, 0, tone="object"),
    ],
    [arrow("key", "hash"), arrow("hash", "slot"), arrow("slot", "eq"), arrow("eq", "val", "yes")],
)

D_LEGB = diagram(
    "Where Python looks up a name",
    "Local first, then any enclosing functions, then the module's globals, then built-ins. First match wins.",
    [
        box("l", "Local", 0, 0, "inside this function", tone="accent"),
        box("e", "Enclosing", 1, 0, "outer functions"),
        box("g", "Global", 2, 0, "the module"),
        box("b", "Built-in", 3, 0, "len, print, list ..."),
        box("err", "NameError", 4, 0, tone="muted"),
    ],
    [arrow("l", "e", "not found"), arrow("e", "g"), arrow("g", "b"), arrow("b", "err")],
)

D_CLOSURE = diagram(
    "A closure keeps its variables",
    "make_counter returns inner. inner still reaches count through a cell, after make_counter has finished.",
    [
        box("outer", "make_counter()", 0, 0, "has finished"),
        box("inner", "inner", 0, 1, "the returned function", tone="name"),
        box("cell", "cell", 2, 1, "shared box"),
        box("count", "count = 3", 4, 1, tone="object"),
    ],
    [arrow("outer", "inner", "returns", dashed=True), arrow("inner", "cell", "__closure__"), arrow("cell", "count")],
)

D_STACK = diagram(
    "The call stack for fact(3)",
    "Each call gets its own frame on top. Frames return in reverse order. Too many frames: RecursionError.",
    [
        box("f1", "fact(1)", 0, 0, "returns 1", tone="accent"),
        box("f2", "fact(2)", 0, 1, "waits, then 2 * 1"),
        box("f3", "fact(3)", 0, 2, "waits, then 3 * 2"),
        box("main", "<module>", 0, 3, "print(fact(3))", tone="muted"),
        box("r", "6", 2, 3, "printed", tone="object"),
    ],
    [arrow("f1", "f2", "1"), arrow("f2", "f3", "2"), arrow("f3", "main", "6"), arrow("main", "r")],
)

D_DECORATOR = diagram(
    "@timer is just f = timer(f)",
    "The decorator takes your function and returns a wrapper. Calls now go to the wrapper, which calls the original.",
    [
        box("call", "f(x)", 0, 0, "your call", tone="name"),
        box("wrapper", "wrapper(*args)", 2, 0, "before / after code", tone="accent"),
        box("orig", "original f", 4, 0, "the real work", tone="object"),
    ],
    [arrow("call", "wrapper"), arrow("wrapper", "orig", "calls")],
)

D_EXCEPT = diagram(
    "try, except, else, finally",
    "else runs only when nothing was raised. finally runs no matter what, even after return.",
    [
        box("try", "try:", 0, 1, "risky code"),
        box("exc", "except E:", 2, 0, "if E was raised", tone="accent"),
        box("els", "else:", 2, 2, "if nothing was raised"),
        box("fin", "finally:", 4, 1, "always runs", tone="object"),
    ],
    [arrow("try", "exc", "raised"), arrow("try", "els", "ok"), arrow("exc", "fin"), arrow("els", "fin")],
)

D_WITH = diagram(
    "What with does",
    "__exit__ always runs, even if the body raises. It gets the exception and can choose to swallow it.",
    [
        box("enter", "__enter__()", 0, 0, "open, lock, connect"),
        box("body", "with block", 2, 0, "your code", tone="accent"),
        box("exit", "__exit__(exc)", 4, 0, "close, unlock", tone="object"),
    ],
    [arrow("enter", "body", "as f"), arrow("body", "exit", "done or raised")],
)

D_ITER = diagram(
    "The iterator protocol",
    "for x in items calls iter() once, then next() until StopIteration. A list can be looped again; an iterator is used up.",
    [
        box("it", "iterable", 0, 0, "list, str, dict, file", tone="object"),
        box("iter", "iterator", 2, 0, "remembers position", tone="accent"),
        box("val", "next value", 4, 0),
        box("stop", "StopIteration", 4, 1, "loop ends", tone="muted"),
    ],
    [arrow("it", "iter", "iter()"), arrow("iter", "val", "next()"), arrow("iter", "stop", "nothing left", dashed=True)],
)

D_GEN = diagram(
    "A generator pauses at yield",
    "Calling the function runs nothing. Each next() resumes it until the next yield, keeping its local variables.",
    [
        box("call", "gen = count_up()", 0, 0, "no code runs yet", tone="name"),
        box("run", "runs to yield", 2, 0, tone="accent"),
        box("paused", "paused", 4, 0, "locals kept"),
        box("done", "StopIteration", 4, 1, "function returned", tone="muted"),
    ],
    [arrow("call", "run", "next()"), arrow("run", "paused", "yield value"), arrow("paused", "run", "next()", dashed=True),
     arrow("paused", "done", "return", dashed=True)],
)

D_MRO = diagram(
    "The diamond and the MRO",
    "class D(B, C). Python looks in D, B, C, then A, each once. super() follows this order, not just the parent.",
    [
        box("a", "A", 1, 0, tone="muted"),
        box("b", "B(A)", 0, 1),
        box("c", "C(A)", 2, 1),
        box("d", "D(B, C)", 1, 2, tone="accent"),
        box("mro", "D → B → C → A → object", 3, 2, "D.__mro__", tone="object"),
    ],
    [arrow("d", "b"), arrow("d", "c"), arrow("b", "a"), arrow("c", "a")],
)

D_ATTRS = diagram(
    "Instance first, then class",
    "obj.x looks in the instance's __dict__, then the class, then the parents. Assigning obj.x always writes to the instance.",
    [
        box("obj", "obj.x", 0, 0, tone="name"),
        box("inst", "obj.__dict__", 1, 0, "instance attributes", tone="accent"),
        box("cls", "Dog.__dict__", 2, 0, "class attributes, methods"),
        box("base", "Animal ... object", 3, 0, "parents, by MRO"),
        box("err", "AttributeError", 4, 0, tone="muted"),
    ],
    [arrow("obj", "inst"), arrow("inst", "cls", "not found"), arrow("cls", "base"), arrow("base", "err")],
)

D_GIL = diagram(
    "Threads, processes, asyncio",
    "Threads share one interpreter and (usually) one GIL: good for waiting on I/O. Processes each get their own: good for CPU work.",
    [
        box("io", "Waiting on I/O", 0, 0, "network, disk"),
        box("cpu", "Heavy CPU work", 0, 1, "maths, parsing"),
        box("thr", "threads or asyncio", 2, 0, "one process", tone="accent"),
        box("proc", "processes", 2, 1, "one GIL each", tone="object"),
    ],
    [arrow("io", "thr", "use"), arrow("cpu", "proc", "use")],
)

D_LOOP = diagram(
    "The event loop",
    "One thread runs one task at a time. At each await the task hands control back, and the loop runs whatever is ready.",
    [
        box("loop", "event loop", 2, 0, "one thread", tone="accent"),
        box("t1", "task A", 0, 1, "await fetch()"),
        box("t2", "task B", 2, 1, "running now", tone="object"),
        box("t3", "task C", 4, 1, "await sleep(1)"),
    ],
    [arrow("loop", "t1", dashed=True), arrow("loop", "t2"), arrow("loop", "t3", dashed=True), arrow("t2", "loop", "await")],
)

D_IMPORT = diagram(
    "What import does",
    "The first import runs the module once and caches it in sys.modules. Every later import gets the cached module.",
    [
        box("imp", "import shop", 0, 0, tone="name"),
        box("cache", "sys.modules", 2, 0, "already loaded?"),
        box("find", "search sys.path", 2, 1, "find shop.py"),
        box("run", "run the file once", 4, 1, tone="accent"),
        box("mod", "module object", 4, 0, tone="object"),
    ],
    [arrow("imp", "cache"), arrow("cache", "mod", "yes"), arrow("cache", "find", "no"), arrow("find", "run"), arrow("run", "mod", "store")],
)

D_REFCOUNT = diagram(
    "Reference counting",
    "Each object counts the names and containers that point at it. At zero it is freed at once; the cycle collector handles loops.",
    [
        box("a", "a", 0, 0, tone="name"),
        box("lst", "items[0]", 0, 1, tone="name"),
        box("obj", "object", 2, 0, "refcount = 2", tone="object"),
        box("freed", "freed", 4, 0, "when count hits 0", tone="muted"),
    ],
    [arrow("a", "obj"), arrow("lst", "obj"), arrow("obj", "freed", "del a; items.clear()", dashed=True)],
)

D_FLOAT = diagram(
    "Why 0.1 + 0.2 != 0.3",
    "Floats are stored in binary. 0.1 has no exact binary form, so tiny errors appear. Compare with math.isclose.",
    [
        box("dec", "0.1", 0, 0, "decimal", tone="name"),
        box("bin", "0.000110011001100...", 2, 0, "binary, cut off"),
        box("sum", "0.30000000000000004", 4, 0, "0.1 + 0.2", tone="accent"),
    ],
    [arrow("dec", "bin", "stored as"), arrow("bin", "sum", "rounding adds up")],
)

D_VENV = diagram(
    "One virtual environment per project",
    "Each project gets its own folder of packages, so upgrading one project never breaks another.",
    [
        box("p1", "project A", 0, 0, tone="name"),
        box("p2", "project B", 0, 1, tone="name"),
        box("v1", "A/.venv", 2, 0, "requests 2.31", tone="object"),
        box("v2", "B/.venv", 2, 1, "requests 2.20", tone="object"),
        box("py", "Python itself", 4, 0, "shared", tone="muted"),
    ],
    [arrow("p1", "v1"), arrow("p2", "v2"), arrow("v1", "py", dashed=True), arrow("v2", "py", dashed=True)],
)

D_BIGO = diagram(
    "Common costs",
    "Membership in a set or dict is O(1) on average. In a list it is O(n): Python checks each item.",
    [
        box("set", "x in set / dict", 0, 0, "O(1)", tone="accent"),
        box("app", "list.append", 0, 1, "O(1)"),
        box("lin", "x in list", 2, 0, "O(n)", tone="object"),
        box("ins", "list.insert(0, x)", 2, 1, "O(n)", tone="object"),
        box("sort", "sorted(items)", 4, 0, "O(n log n)"),
    ],
    [],
)


MEDIA: dict[str, list[dict]] = {
    "setup-venv": [D_VENV],
    "basics-variables": [D_NAMES, V_NAMES],
    "basics-loops": [V_LOOP],
    "basics-style": [V_PEP8],
    "ds-dicts": [D_DICT, V_DICTS],
    "ds-looping": [V_IDIOMATIC],
    "ds-mutability": [D_COPY, V_NAMES],
    "ds-complexity": [D_BIGO, V_BIGO],
    "ds-unicode-bytes": [V_UNICODE],
    "fn-basics": [V_FUNCTIONS],
    "fn-scope": [D_LEGB, V_LEGB],
    "fn-closures": [D_CLOSURE],
    "fn-recursion": [D_STACK],
    "fn-decorators": [D_DECORATOR, V_DECORATORS],
    "err-exceptions": [D_EXCEPT],
    "err-context-managers": [D_WITH, V_CONTEXT],
    "mod-imports": [D_IMPORT],
    "mod-packages": [V_MODULES],
    "mod-import-system": [D_IMPORT, V_MODULES],
    "oop-classes": [V_CLASS_TOOLKIT, V_STOP_CLASSES],
    "oop-attributes": [D_ATTRS],
    "oop-methods": [V_CLASS_TOOLKIT],
    "oop-inheritance": [V_SUPER],
    "oop-mro": [D_MRO, V_SUPER],
    "oop-dataclasses-enum": [V_DATACLASSES],
    "it-iterators": [D_ITER, V_LOOP],
    "it-generators": [D_GEN],
    "qa-pytest": [V_TESTING],
    "conc-gil": [D_GIL, V_CONCURRENCY],
    "conc-threading": [V_CONCURRENCY],
    "conc-asyncio": [D_LOOP, V_CONCURRENCY],
    "conc-asyncio-advanced": [V_ASYNC_KEYNOTE],
    "adv-object-model": [D_ATTRS],
    "adv-memory": [D_REFCOUNT, V_MEMORY],
    "adv-floats": [D_FLOAT],
}

TONES = {"plain", "name", "object", "accent", "muted"}


def validate(topic_ids: set[str], errors: list[str]) -> None:
    for tid, items in MEDIA.items():
        if tid not in topic_ids:
            errors.append(f"media: unknown topic {tid}")
        for m in items:
            where = f"media[{tid}] {m.get('title')!r}"
            if m["kind"] == "video":
                if len(m["youtube"]) != 11:
                    errors.append(f"{where}: YouTube id must be 11 characters")
                s, e = m["start"], m["end"]
                if s is not None and s < 0 or e is not None and (e <= (s or 0)):
                    errors.append(f"{where}: clip end must come after start")
            else:
                ids = [b["id"] for b in m["boxes"]]
                if len(ids) != len(set(ids)):
                    errors.append(f"{where}: duplicate box id")
                cells = [(b["col"], b["row"]) for b in m["boxes"]]
                if len(cells) != len(set(cells)):
                    errors.append(f"{where}: two boxes in one cell")
                for b in m["boxes"]:
                    if b["tone"] not in TONES:
                        errors.append(f"{where}: unknown tone {b['tone']}")
                    if not (0 <= b["col"] <= 4 and 0 <= b["row"] <= 4):
                        errors.append(f"{where}: box {b['id']} outside the 5x5 grid")
                    if len(b["label"]) > 24 or (b["sub"] and len(b["sub"]) > 26):
                        errors.append(f"{where}: box {b['id']} text too long")
                for a in m["arrows"]:
                    if a["from"] not in ids or a["to"] not in ids:
                        errors.append(f"{where}: arrow {a['from']} -> {a['to']} names a missing box")

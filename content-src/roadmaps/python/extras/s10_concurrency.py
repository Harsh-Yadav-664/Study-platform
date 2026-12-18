from lib import fill, hook, order, predict, review, scenario

EXTRAS = {
    "conc-gil": {
        "hook": hook(
            picture="A restaurant kitchen has one stove and several cooks. Only one cook can stir at the stove at a time. While a cook waits for the milk delivery, they step away and someone else cooks, so extra cooks help when the job is mostly waiting. If every dish needs constant stirring, extra cooks just queue at the stove. For that you need a second kitchen: a separate process.",
            remember="Threads help when the work waits, not when it computes. Pure-Python CPU work needs processes.",
        ),
        "checks": [
            scenario(
                "A nightly job sends 5,000 refund requests to a payment gateway's API one by one with `requests`. It takes 40 minutes and CPU usage sits at 3%. A teammate says threads are useless 'because of the GIL' and wants 8 processes. What do you say?",
                ["Agree: the GIL stops threads from making network calls at the same time",
                 "Nothing will help: the gateway's network speed is the only limit",
                 "Only the free-threaded 3.14 build can overlap these calls",
                 "The job is I/O-bound; waiting on the network releases the GIL, so a thread pool (or asyncio) overlaps the waits without process overhead"], 3,
                "Low CPU and long waits mean I/O-bound. A blocked thread releases the GIL, so 20 threads can each wait on their own request. Processes would also work, but they cost memory and start-up for no extra gain here.",
            ),
            fill(
                "A results job checks 40 large numbers for primality with a pure-Python loop on an 8-core laptop running standard CPython. Fill the blank so it actually uses all the cores.",
                """
                import concurrent.futures as cf
                from mathlib import is_prime, load_numbers   # pure-Python trial division

                if __name__ == "__main__":
                    numbers = load_numbers()
                    with ____(max_workers=8) as ex:
                        flags = list(ex.map(is_prime, numbers))
                """,
                ["cf.ThreadPoolExecutor", "cf.ProcessPoolExecutor", "cf.Executor"], 1,
                "Each process has its own interpreter and GIL, so 8 processes compute on 8 cores. Threads would take turns on one GIL and finish no faster. `Executor` is the abstract base and can't be used directly.",
            ),
            review(
                "An AI wrote this page-hit counter for a threaded web server. What's wrong?",
                """
                import threading

                hits = {}

                def record(page):
                    hits[page] = hits.get(page, 0) + 1   # the GIL makes this safe
                """,
                ["Line 3: a dict can't be shared between threads at all",
                 "Line 6: `get` should be replaced with `setdefault` to make it atomic",
                 "Line 6: reading and writing are separate steps; a thread switch in between loses hits, so guard it with one shared `Lock`",
                 "Nothing is wrong: the GIL runs each line atomically"], 2,
                "The GIL keeps single bytecodes from overlapping, not whole lines. Two threads can both read 41 and both write 42. `setdefault` alone doesn't help, because the `+ 1` and the store are still separate steps.",
            ),
        ],
    },
    "conc-threading": {
        "hook": hook(
            picture="Two cashiers share one stock register. Both read 'pens: 5', each sells one, and each writes 'pens: 4'. One sale has vanished. The fix is a rule: only the cashier holding the register's pen may read or write it, and they hand the pen over only after writing. That pen is a lock.",
            remember="Any read-then-write on shared data needs one shared lock held across both steps.",
        ),
        "checks": [
            scenario(
                "A command-line backup tool starts `threading.Thread(target=upload_logs, daemon=True).start()`, prints 'Done' and returns from `main()`. Users say the logs often never reach the server, and no traceback ever appears. What's going on?",
                ["`upload_logs` raised an exception, and thread exceptions are silently discarded",
                 "Daemon threads are killed when the main program ends, so the upload is cut off; drop `daemon=True` or `join()` the thread before exiting",
                 "Threads can't do network I/O while the main thread is printing",
                 "`start()` only schedules the thread; it never runs unless you also call `run()`"], 1,
                "Python doesn't wait for daemon threads at exit; they just stop mid-work. An exception wouldn't be silent: `threading.excepthook` prints a traceback to stderr.",
            ),
            order(
                "A cinema app runs bookings in several threads. Arrange the function so two people can never get the same seat, and the slow logging happens outside the lock. `seats`, `seats_lock` and `log` already exist.",
                ["def book_seat(seat, name):",
                 "    with seats_lock:",
                 "        if seats[seat] is not None:",
                 "            return False",
                 "        seats[seat] = name",
                 "    log.info(\"booked %s for %s\", seat, name)",
                 "    return True"],
                "The check and the write must both sit inside the same `with` block, or two threads can pass the check before either writes. Leaving the `with` releases the lock, so logging after it doesn't make other bookings wait.",
            ),
            predict(
                """
                import threading
                slots = threading.BoundedSemaphore(2)    # at most 2 downloads at once
                print(slots.acquire(blocking=False), slots.acquire(blocking=False), slots.acquire(blocking=False))
                slots.release()
                slots.release()
                slots.release()
                """,
                ["True True True", "True True False\nError: ValueError", "True True False",
                 "True False False\nError: ValueError"], 1,
                "Two slots can be taken, so the third non-blocking acquire returns False. A `BoundedSemaphore` raises `ValueError` when released more times than it was acquired, which catches a common bookkeeping bug. A plain `Semaphore` would silently grow to 3.",
            ),
        ],
    },
    "conc-processes": {
        "hook": hook(
            picture="Threads are cooks sharing one kitchen. Processes are separate branches of a restaurant chain: each has its own kitchen and stove, so they really cook at the same time. But one branch can't open another's fridge. Anything shared travels by courier in a sealed box, and every box costs time to pack, ship and unpack.",
            remember="Processes run truly in parallel but share nothing; every argument and result is pickled and shipped.",
        ),
        "checks": [
            scenario(
                "You split a 2 GB pandas DataFrame into 8 jobs with `ex.map(process_part, [df] * 8, range(8))`, where each job handles one eighth of the rows. RAM usage explodes and the run is slower than doing it serially. What's the fix?",
                ["Raise `max_workers` to 16 so each job finishes sooner",
                 "Switch the start method to `fork`; then arguments passed to `map` are shared copy-on-write",
                 "Send each worker only what it needs, such as a file path and a row range, and let it load its own slice",
                 "Use `as_completed` instead of `map` so results come back sooner"], 2,
                "Every task pickles its arguments, so the whole 2 GB frame is copied to every worker. Arguments to `map` are pickled whatever the start method, so `fork` doesn't help here. Small inputs and small outputs are the rule.",
            ),
            fill(
                "Some rows in an upload are bad. Fill the blank so you keep only the rows that parsed, without crashing on the bad one.",
                """
                from concurrent.futures import ThreadPoolExecutor
                def parse(row):
                    return int(row)
                rows = ["12", "x", "7"]
                with ThreadPoolExecutor() as ex:
                    futs = [ex.submit(parse, r) for r in rows]
                good = [f.result() for f in futs if f.____ is None]
                print(good)
                """,
                ["result()", "done()", "exception()", "cancelled()"], 2,
                "`exception()` waits for the call and returns the error it raised, or `None` if it succeeded. `result()` would re-raise the `ValueError` for `\"x\"`. `done()` and `cancelled()` return booleans, which are never `None`.",
                expect="[12, 7]",
            ),
            review(
                "An AI 'parallelised' a sum of squares to use all cores. It runs far slower than one plain line. What's the problem?",
                """
                from concurrent.futures import ProcessPoolExecutor

                def square(n):
                    return n * n

                if __name__ == "__main__":
                    with ProcessPoolExecutor() as ex:
                        total = sum(ex.map(square, range(1_000_000)))
                """,
                ["Line 8: a million tiny tasks each make a pickled round trip; the overhead dwarfs the work, so compute it serially or batch with `chunksize`",
                 "Line 8: `map` returns results out of order, so the sum is wrong",
                 "Line 3: `square` must be a lambda to be sent to workers",
                 "Line 6: the main guard stops the workers from running"], 0,
                "Each call does nanoseconds of work but costs a message to and from a worker. `sum(n * n for n in range(1_000_000))` is faster. `map` keeps input order, and module-level functions pickle fine.",
            ),
        ],
    },
    "conc-asyncio": {
        "hook": hook(
            picture="A chess master plays thirty boards at once. She makes a move at board 1 and, while that opponent thinks, walks to board 2. One person, many games, all moving forward. But if she stops at one board to take a ten-minute phone call, every other game freezes. That call is a blocking function in a coroutine.",
            remember="One thread switches tasks only at await. Anything that doesn't await freezes every task.",
        ),
        "checks": [
            scenario(
                "Your asyncio Telegram bot stops replying to everyone for about 8 seconds whenever one user asks for a PDF report. `build_pdf()` uses a synchronous PDF library. What's the right fix?",
                ["Schedule it with `asyncio.create_task(build_pdf(data))`",
                 "Change `def build_pdf` to `async def build_pdf` and leave its body as is",
                 "Run it off the loop with `await asyncio.to_thread(build_pdf, data)` (or a process pool if it's CPU-heavy)",
                 "Add `await asyncio.sleep(0)` before calling `build_pdf`"], 2,
                "The sync call holds the loop's only thread for 8 seconds. Marking it `async` changes nothing, because its body still never awaits. `create_task(build_pdf(data))` runs the slow call first, then fails because its result isn't a coroutine.",
            ),
            order(
                "`asyncio` is already imported. Arrange the lines so the program prints `waiting: False` and then `paid True`.",
                ["async def main():",
                 "    task = asyncio.create_task(asyncio.sleep(0.01, result=\"paid\"))",
                 "    print(\"waiting:\", task.done())",
                 "    status = await task",
                 "    print(status, task.done())",
                 "asyncio.run(main())"],
                "`create_task` schedules the work but returns at once, so the task isn't done yet. `await` suspends `main` until the task finishes and hands back its result. `asyncio.sleep` returns its `result` argument.",
            ),
            predict(
                """
                import asyncio
                log = []
                async def job():
                    log.append("task")
                async def main():
                    t = asyncio.create_task(job())
                    log.append("main")
                    await asyncio.sleep(0)
                    log.append("after")
                    await t
                asyncio.run(main())
                print(log)
                """,
                ["['task', 'main', 'after']", "['main', 'after', 'task']",
                 "['main', 'task', 'after']", "['task', 'after', 'main']"], 2,
                "`create_task` doesn't run the coroutine on the spot; it waits for the loop. The task gets its turn only when `main` yields at `await asyncio.sleep(0)`.",
            ),
        ],
    },
    "conc-asyncio-advanced": {
        "hook": hook(
            picture="A TaskGroup is a trek leader: nobody leaves base camp until the whole group is back, and if one member gets hurt the leader calls everyone else back and reports every injury together. `gather` is a guide who tells you about the first injury and lets the rest keep walking on their own.",
            remember="TaskGroup: all children finish or all are cancelled, and every error is reported.",
        ),
        "checks": [
            scenario(
                "An async checkout endpoint calls three services with `asyncio.gather(reserve_stock(), charge_card(), send_invoice())`. When the card is declined the endpoint returns an error, but logs show stock still gets reserved and an invoice still goes out after the error response. What's the fix?",
                ["Add `return_exceptions=True` to `gather`",
                 "Wrap each call in `asyncio.shield`",
                 "Put the `gather` inside `asyncio.wait_for` with a short timeout",
                 "Run the calls in an `asyncio.TaskGroup`, so a failure cancels the siblings before the endpoint returns"], 3,
                "`gather` raises the first error but leaves the other tasks running. A TaskGroup cancels them and waits for them to stop. `return_exceptions=True` still runs everything to the end, and `shield` protects tasks from cancellation, the opposite of what you need.",
            ),
            fill(
                "A health check runs three probes in a TaskGroup. Fill the blank so it prints every failed probe instead of crashing.",
                """
                import asyncio
                async def probe(name, ok):
                    if not ok:
                        raise ConnectionError(name)
                    await asyncio.sleep(1)
                async def main():
                    try:
                        async with asyncio.TaskGroup() as tg:
                            tg.create_task(probe("db", False))
                            tg.create_task(probe("cache", False))
                            tg.create_task(probe("queue", True))
                    ____ ConnectionError as eg:
                        print(sorted(str(e) for e in eg.exceptions))
                asyncio.run(main())
                """,
                ["except", "except*", "finally"], 1,
                "A TaskGroup raises an `ExceptionGroup`, and `except*` matches the `ConnectionError`s inside it. Plain `except ConnectionError` doesn't match a group, so the error escapes. The `queue` probe is cancelled while it sleeps.",
                expect="['cache', 'db']",
            ),
            predict(
                """
                import asyncio
                async def stubborn():
                    try:
                        await asyncio.sleep(10)
                    except asyncio.CancelledError:
                        return "ignored"
                async def main():
                    t = asyncio.create_task(stubborn())
                    await asyncio.sleep(0)
                    t.cancel()
                    print(await t, t.cancelled())
                asyncio.run(main())
                """,
                ["Error: CancelledError", "ignored True", "None True", "ignored False"], 3,
                "`cancel()` only throws `CancelledError` into the task. This one catches it and returns normally, so the task ends with a result and `cancelled()` is False. That's why swallowing `CancelledError` breaks timeouts and shutdown.",
            ),
        ],
    },
}


# ---------------------------------------------------------------- more checks
# Appended so every topic has 11-12 checks. They go AFTER the checks above, so
# existing check ids (<topic>#c<n>) never move. Only ever add to the end.
from lib import fill, order, predict, scenario  # noqa: E402

_MORE = {
    "conc-gil": [
        scenario(
            "In an interview you're asked: 'We resize 10,000 photos with pure-Python code on an 8-core server. Will rewriting it with asyncio make it faster?' What's the best answer?",
            ["No. asyncio is concurrency on one thread: it helps when tasks wait on I/O. Resizing keeps the CPU busy, so use processes (or a library that does the work in C) to use all cores",
             "Yes, asyncio runs coroutines on all 8 cores",
             "Yes, because `await` releases the GIL",
             "No, Python can never use more than one core"], 0,
            """
            Concurrency is juggling many tasks; parallelism is doing several at the same instant. asyncio juggles on one thread, which is great while waiting on the network but useless for number crunching. Processes each have their own GIL, so they do run in parallel.
            """,
        ),
        scenario(
            "A daily report job takes 10 minutes. While it runs, `top` shows the Python process at about 3% CPU. A teammate wants to move it to 8 processes. What does the 3% tell you?",
            ["The job is I/O-bound: it mostly waits on the network or disk. Threads or asyncio, overlapping the waits, will help more cheaply than processes",
             "It's CPU-bound, so processes are right",
             "The GIL is stuck, so restart the server",
             "3% means the job is already fully parallel"], 0,
            """
            A CPU-bound job keeps a core near 100%. Low CPU means the program is mostly waiting, and while it waits on I/O the GIL is released, so threads or asyncio can overlap the waits. Extra processes would add cost without fixing the waiting.
            """,
        ),
        scenario(
            "Your team plans to switch a web service to the free-threaded build (3.14t) 'to make it faster'. The service is mostly single-threaded request handling plus some C extensions. What's the honest warning?",
            ["Free-threading only helps code that runs Python threads in parallel. Single-threaded code gets a bit slower, and C extensions must support it or the GIL may be turned back on",
             "It doubles speed for all Python code with no changes",
             "It removes the need for locks in your code",
             "It is the default build in 3.14, so there's nothing to switch"], 0,
            """
            Removing the GIL costs some single-thread speed and needs extensions that are marked safe for it. The gain comes only from CPU work spread across threads. You still need locks for shared data, and the GIL build is still the default.
            """,
        ),
        predict(
            """
            import sys
            print(sys.getswitchinterval())
            """,
            ["0.005", "0.001", "0.1", "100"], 0,
            """
            With the GIL, a running thread is asked to give it up roughly every 5 milliseconds so other threads get a turn. That's why threads seem to run together, but only one runs Python code at any instant.
            """,
        ),
        order(
            "Checking PNR status is waiting on a server, not CPU work, so threads help. Arrange the lines to check three PNRs in parallel and print results in input order. It should print `['P1: CNF', 'P2: CNF', 'P3: CNF']`.",
            ["import time, concurrent.futures as cf",
             "def check(pnr):",
             "    time.sleep(0.05)",
             '    return f"{pnr}: CNF"',
             "with cf.ThreadPoolExecutor(max_workers=3) as ex:",
             '    print(list(ex.map(check, ["P1", "P2", "P3"])))'],
            """
            `time.sleep` (like a network call) releases the GIL, so the three waits overlap and the whole thing takes about 0.05s, not 0.15s. `ex.map` returns results in input order, even if they finish in a different order.
            """,
            expect="['P1: CNF', 'P2: CNF', 'P3: CNF']",
        ),
    ],
    "conc-threading": [
        predict(
            """
            import threading

            def boom():
                raise ValueError("bad row")

            threading.excepthook = lambda args: print("hook:", args.exc_type.__name__)
            t = threading.Thread(target=boom)
            t.start()
            t.join()
            print("main continues")
            threading.excepthook = threading.__excepthook__
            """,
            ["hook: ValueError\nmain continues", "Error: ValueError", "main continues", "hook: ValueError\nError: ValueError"], 0,
            """
            An error inside a thread never reaches the code that started it. `join()` just waits, it doesn't re-raise. The thread's error goes to `threading.excepthook` (by default it prints a traceback), and the main thread carries on. Use futures if you need the error back.
            """,
        ),
        predict(
            """
            import threading
            t = threading.Thread(target=lambda: print(threading.current_thread().name), name="worker")
            t.run()
            """,
            ["MainThread", "worker", "Thread-1", "Error: RuntimeError"], 0,
            """
            `run()` is just the method that calls the target, and calling it directly runs it right here in the main thread. Only `start()` creates a new thread, which then calls `run()` inside it. A classic interview question.
            """,
        ),
        scenario(
            "A wallet app's `transfer(a, b, amt)` does `with a.lock:` then `with b.lock:`. Under load the app sometimes freezes completely, always when Asha pays Ravi at the same moment Ravi pays Asha. What's happening and how do you fix it?",
            ["A deadlock: each thread holds one lock and waits for the other. Always take locks in the same order, for example by account id",
             "The GIL is stuck; restart the threads",
             "Use `RLock` instead, which can't deadlock",
             "Add `time.sleep(0.1)` between the two `with` lines"], 0,
            """
            Thread 1 holds Asha's lock and wants Ravi's; thread 2 holds Ravi's and wants Asha's. Neither can move. If everyone locks the lower id first, that circle can't form. An `RLock` only lets the SAME thread lock twice, and sleeping just changes the timing.
            """,
        ),
        scenario(
            "A threaded web server keeps the logged-in user in a module-level variable `current_user`, set at the start of each request. Users report seeing other people's names on their dashboard. What's the right fix?",
            ["Store per-request state per thread with `threading.local()` (or `contextvars`), since a global is shared by all threads",
             "Wrap the assignment in a `Lock`",
             "Make `current_user` a constant",
             "Use a daemon thread for each request"], 0,
            """
            All threads see the same global, so one request overwrites another's user mid-way. A `threading.local()` object gives each thread its own copy of its attributes. A lock only stops two writes clashing; the value still leaks between requests.
            """,
        ),
        fill(
            "The main thread must wait until the menu loads. Fill the blank so the loader signals it and this prints `True ['menu']`.",
            """
            import threading
            ready = threading.Event()
            data = []

            def loader():
                data.append("menu")
                ready.____()

            threading.Thread(target=loader, daemon=True).start()
            print(ready.wait(timeout=1), data)
            """,
            ["set", "clear", "is_set"], 0,
            """
            `Event.set()` flips the flag and wakes everyone waiting on it, and `wait` returns True. With `clear` or `is_set` nobody signals, so `wait` gives up after the timeout and returns False.
            """,
            expect="True ['menu']",
        ),
    ],
    "conc-processes": [
        scenario(
            "A tool converts 500 PDFs with `ex.map(convert, files)` and updates a progress bar as results come in. The bar sits at 0% for minutes, then jumps. The first file is a 900-page book. Why, and what helps?",
            ["`map` gives results in input order, so everything waits behind the slow first file. Use `submit` plus `as_completed` to handle each result as soon as it finishes",
             "The pool is too small; set `max_workers=500`",
             "Progress bars don't work with processes",
             "`map` runs jobs one by one"], 0,
            """
            The work does run in parallel, but `map` holds back later results until earlier ones are ready, to keep the order. `as_completed` yields futures in the order they finish, which is what a progress bar wants. 500 workers would just overload the machine.
            """,
        ),
        scenario(
            "A script loads a `PRICES` dict inside `if __name__ == \"__main__\":` and then uses a process pool whose workers read `PRICES`. It works on a Linux server but crashes with `NameError: PRICES` on a teammate's Mac. Why?",
            ["Linux has long started workers by forking, which copies the parent's memory. macOS and Windows use spawn, which starts fresh and re-imports the module, skipping the `__main__` block. Pass the data to workers or load it at module level",
             "macOS doesn't support process pools",
             "Dicts can't be shared between processes on any system",
             "The Mac has an older Python with a different `__name__`"], 0,
            """
            Fork copies everything the parent had, so it 'just worked'. Spawn imports your module again in the child, where `__name__` isn't `"__main__"`, so that block never runs. Code that's explicit about passing data works the same under every start method.
            """,
        ),
        scenario(
            "Workers in a `ProcessPoolExecutor` append their results to a global list `results`. After the pool finishes, `results` in the main program is empty, though every worker ran. What's wrong?",
            ["Each process has its own memory, so they appended to their own copies. Return results from the worker function and collect them from `map` or the futures",
             "The list needs a lock",
             "`append` is not thread-safe",
             "The pool must be shut down with `wait=False`"], 0,
            """
            Processes don't share variables. Changes inside a worker stay in that worker. Returning values (which get pickled back to the parent) is the simple, reliable way; shared `Value`, `Array` or a `Manager` exist for rare cases.
            """,
        ),
        predict(
            """
            from concurrent.futures import ThreadPoolExecutor
            with ThreadPoolExecutor() as ex:
                f = ex.submit(int, "12a")
                print(type(f.exception()).__name__, f.done())
            """,
            ["ValueError True", "NoneType True", "Error: ValueError", "ValueError False"], 0,
            """
            A failed job doesn't crash the pool. The error is stored in the future. `exception()` waits for the job and returns the error object instead of raising it, while `result()` would raise it. By then the future is done.
            """,
        ),
        order(
            "Arrange the lines to work out three train fares at the same time and add them up as each finishes. It should print `780`.",
            ["from concurrent.futures import ThreadPoolExecutor, as_completed",
             "def fare(km):",
             "    return km * 2",
             "with ThreadPoolExecutor(max_workers=2) as ex:",
             "    futures = [ex.submit(fare, km) for km in (100, 250, 40)]",
             "    total = sum(f.result() for f in as_completed(futures))",
             "print(total)"],
            """
            `submit` returns a future at once for each job. `as_completed` hands them back as they finish, in any order, which is fine for a sum. Leaving the `with` block waits for all jobs and shuts the pool down.
            """,
            expect="780",
        ),
    ],
    "conc-asyncio": [
        predict(
            """
            import asyncio

            async def ok():
                return "ok"

            async def bad():
                raise ValueError("x")

            async def main():
                print(await asyncio.gather(ok(), bad(), return_exceptions=True))

            asyncio.run(main())
            """,
            ["['ok', ValueError('x')]", "Error: ValueError", "['ok']", "['ok', None]"], 0,
            """
            With `return_exceptions=True`, `gather` puts each error in the results list in its place instead of raising, so you can see which call failed. Without it, the first error is raised from `gather`, though the other tasks keep running.
            """,
        ),
        scenario(
            "Your async scraper fires `gather` on 10,000 product pages at once. The site starts returning 429 'Too Many Requests', and your machine hits 'Too many open files'. What's the fix?",
            ["Limit how many run at once with `asyncio.Semaphore(20)`, wrapping each fetch in `async with sem:`",
             "Use `time.sleep(0.1)` before each fetch",
             "Switch to threads with 10,000 workers",
             "Call `gather` twice with 5,000 each"], 0,
            """
            asyncio makes starting thousands of requests easy, so you need to cap it yourself. A semaphore lets only 20 fetches in at a time while the rest wait. `time.sleep` would block the whole event loop, and two batches of 5,000 still flood the site.
            """,
        ),
        scenario(
            "After checkout, the code runs `asyncio.create_task(send_receipt(order))` and doesn't keep the result. Most receipts go out, but a few silently never do. What's a likely cause?",
            ["The event loop keeps only a weak reference to tasks, so an unreferenced task can be garbage-collected before it finishes. Keep tasks in a set and remove them when done",
             "`create_task` runs the coroutine synchronously and skips slow ones",
             "Receipts need `await asyncio.sleep(0)` first",
             "Tasks can't send email"], 0,
            """
            Python's docs warn about this: hold a strong reference to fire-and-forget tasks, for example `tasks.add(t)` plus `t.add_done_callback(tasks.discard)`. A `TaskGroup` is another safe way. `create_task` doesn't run anything right away; it schedules.
            """,
        ),
        fill(
            "Fill the body of `main` so both fetches run at the same time. It should print `['start A', 'start B', 'end A', 'end B']`.",
            """
            import asyncio
            log = []

            async def fetch(name):
                log.append(f"start {name}")
                await asyncio.sleep(0)
                log.append(f"end {name}")

            async def main():
                ____

            asyncio.run(main())
            print(log)
            """,
            ['await asyncio.gather(fetch("A"), fetch("B"))', 'await fetch("A"); await fetch("B")', 'fetch("A"); fetch("B")'], 0,
            """
            `gather` turns both coroutines into tasks, so while A waits, B gets to start. Awaiting one after the other is sequential: B starts only after A ends. Calling without `await` creates coroutine objects that never run at all.
            """,
            expect="['start A', 'start B', 'end A', 'end B']",
        ),
    ],
    "conc-asyncio-advanced": [
        predict(
            """
            import asyncio

            async def inner():
                return 1

            async def main():
                coro = inner()
                try:
                    asyncio.run(coro)
                except RuntimeError:
                    print("nested run refused")
                finally:
                    coro.close()

            asyncio.run(main())
            """,
            ["nested run refused", "1", "Error: RuntimeError", "(nothing)"], 0,
            """
            `asyncio.run` starts a new event loop, and you can't start one while another is already running in the same thread. Inside async code, just `await inner()`. This is the error people hit when calling async code from Jupyter, which already runs a loop.
            """,
        ),
        predict(
            """
            import asyncio

            async def save():
                await asyncio.sleep(0.02)
                print("saved")
                return "id-7"

            async def main():
                t = asyncio.ensure_future(save())
                try:
                    async with asyncio.timeout(0.001):
                        await asyncio.shield(t)
                except TimeoutError:
                    print("timed out")
                print(await t)

            asyncio.run(main())
            """,
            ["timed out\nsaved\nid-7", "timed out\nError: CancelledError", "saved\nid-7", "timed out"], 0,
            """
            The timeout cancels the `shield` wrapper, not the task inside it, so the save keeps going. The caller stops waiting ('timed out'), then awaits the same task later and gets the result. Use `shield` for work that must finish, like writing a payment record.
            """,
        ),
        scenario(
            "A FastAPI `async def` endpoint uploads files with `boto3`'s normal, blocking `upload_file`. When one user uploads a big file, every other request on that worker freezes. What's the smallest fix?",
            ["Run the blocking call in a thread with `await asyncio.to_thread(s3.upload_file, path, bucket, key)`, so the event loop stays free",
             "Add `await asyncio.sleep(0)` just before the upload",
             "Wrap the call in `asyncio.shield`",
             "Call it with `asyncio.run(s3.upload_file(...))`"], 0,
            """
            A blocking call inside `async def` holds the single event-loop thread, so nothing else runs. `to_thread` moves it to a worker thread and lets you await the result. `shield` and `asyncio.run` don't make blocking code non-blocking, and `upload_file` isn't a coroutine anyway.
            """,
        ),
        scenario(
            "A Telegram bot runs its asyncio loop in the main thread. A separate thread watches a folder and must send a message through the bot when a file appears. What's the safe way to do that from the watcher thread?",
            ["`asyncio.run_coroutine_threadsafe(bot.send(msg), loop)`, which hands the coroutine to the bot's running loop and returns a future",
             "`asyncio.run(bot.send(msg))` in the watcher thread",
             "`loop.create_task(bot.send(msg))` from the watcher thread",
             "`await bot.send(msg)` in the watcher thread"], 0,
            """
            Event loops aren't thread-safe, so other threads must use the `...threadsafe` methods. `asyncio.run` would make a second loop, while the bot's connection belongs to the first. `create_task` from another thread can corrupt the loop, and `await` isn't allowed in a normal function.
            """,
        ),
        fill(
            "Fill the blank so the call gives up after 10 ms and this prints `gave up`.",
            """
            import asyncio

            async def slow():
                await asyncio.sleep(1)

            async def main():
                try:
                    await asyncio.____(slow(), 0.01)
                except TimeoutError:
                    print("gave up")

            asyncio.run(main())
            """,
            ["wait_for", "shield", "gather"], 0,
            """
            `wait_for(aw, timeout)` cancels the work and raises `TimeoutError` when time runs out (since 3.11 that's the built-in `TimeoutError`). `shield` takes only one argument, and `gather` treats `0.01` as something to await, which fails.
            """,
            expect="gave up",
        ),
    ],
}

for _tid, _checks in _MORE.items():
    EXTRAS.setdefault(_tid, {}).setdefault("checks", []).extend(_checks)

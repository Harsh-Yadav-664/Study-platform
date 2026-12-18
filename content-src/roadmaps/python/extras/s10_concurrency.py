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

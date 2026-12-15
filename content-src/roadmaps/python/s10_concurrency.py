from lib import card, concept, md, predict, review, topic

STAGE = {"no": 10, "id": "concurrency", "title": "Concurrency", "goal": "Do several things at once and know which tool fits."}

TOPICS = [
    topic(
        "conc-gil", "The GIL, CPU-bound vs I/O-bound work and free-threading", "interview", 3, 5, 25,
        covers=[
            "Concurrency vs parallelism",
            "What the GIL is: one thread runs Python bytecode at a time per interpreter",
            "Why it exists: reference counting and simple C extensions",
            "The GIL is released during blocking I/O and by many C extensions",
            "CPU-bound vs I/O-bound work and how to tell",
            "Choosing threads, asyncio or processes",
            "The GIL does not make your code thread-safe",
            "Switch interval (5 ms) and how threads take turns",
            "Free-threaded CPython: PEP 703, 3.13 experimental, 3.14 supported but not default",
            "Free-threading costs: single-thread slowdown, extension compatibility, PYTHON_GIL",
            "Subinterpreters in 3.14 (concurrent.interpreters, InterpreterPoolExecutor)",
        ],
        brief=md("""
            - **Concurrency** interleaves tasks; **parallelism** runs them at the same instant on several cores.
            - The **GIL** lets only one thread per interpreter run Python bytecode at a time. It keeps reference counting safe and C extensions simple.
            - It's released during blocking I/O (network, disk, `time.sleep`) and inside many C libraries (NumPy, zlib).
            - **I/O-bound** work (waiting) speeds up with threads or `asyncio`. **CPU-bound** pure-Python work needs processes, or C code that releases the GIL.
            - Threads take turns every 5 ms (`sys.getswitchinterval()`), so a switch can land between any two bytecodes.
            - **Free-threaded** CPython (PEP 703) has no GIL: experimental in 3.13 (`python3.13t`), officially supported in 3.14, but a separate build, not the default. Single-threaded code runs a bit slower, and an unsupported C extension re-enables the GIL.
            - 3.14 also adds subinterpreters (`InterpreterPoolExecutor`), each with its own GIL.
            - **Trap:** the GIL doesn't make `count += 1` atomic. You still need locks.
        """),
        deep=md("""
            ### What the GIL does
            CPython tracks object lifetimes with reference counts. If two threads changed a count at once, objects could be freed while in use. The simplest fix, chosen in the 1990s, was one **Global Interpreter Lock**: a thread must hold it to execute Python bytecode. One interpreter, one running thread at any moment.

            The lock is handed over in two ways:
            - **Blocking calls** release it. While one thread waits on a socket, file read or `time.sleep`, others run Python code.
            - **Periodic switching.** A thread that keeps computing is asked to drop the GIL every switch interval, 5 ms by default (`sys.setswitchinterval` changes it).

            C extensions can release the GIL around heavy native work. NumPy, hashlib on large buffers, zlib and many image libraries do, so threads calling them can run in parallel.

            ### CPU-bound vs I/O-bound
            Ask where the time goes. If a profile shows most time waiting on the network, database or disk, the work is **I/O-bound**. If the CPU sits at 100% running your loops, it's **CPU-bound**.

            - Many network calls with async libraries: `asyncio`.
            - Blocking I/O libraries (requests, DB drivers): threads via `ThreadPoolExecutor`.
            - Pure-Python number crunching: processes via `ProcessPoolExecutor`.
            - Heavy NumPy or other GIL-releasing C code: threads often scale.

            ```python
            # CPU-bound: 4 threads take about as long as 1 on a GIL build
            def burn(n):
                return sum(i * i for i in range(n))
            # ThreadPoolExecutor(4).map(burn, [10**7] * 4)   ~ serial time
            # ProcessPoolExecutor(4).map(burn, [10**7] * 4)  ~ 1/4 of serial time on 4 cores
            ```

            ### The GIL is not a thread-safety guarantee
            `count += 1` compiles to several bytecodes: load, add, store. A switch between load and store makes two threads write the same value, losing an update. Single operations on built-ins, like one `list.append`, happen to be atomic in CPython, but anything read-modify-write needs a `Lock`. Code that relied on the GIL for correctness is already buggy and becomes more visibly so without it.

            ### Free-threaded Python
            **PEP 703** makes the GIL optional:
            - **3.13**: an experimental separate build (often installed as `python3.13t`).
            - **3.14**: officially supported (PEP 779) but still a separate build, not the default.

            It uses biased reference counting, immortal objects and per-object locks on built-in containers, so threads run Python code on all cores at once. The costs: single-threaded code runs somewhat slower, memory use rises, and C extensions must declare support. Importing one that hasn't re-enables the GIL with a warning (`PYTHON_GIL=0` or `-X gil=0` forces it off). `sys._is_gil_enabled()` (3.13+) tells you which mode you're in.

            ### Other ways around it
            - **Processes** each have their own interpreter and GIL; the price is pickling data between them and higher memory.
            - **Subinterpreters** (3.14): `concurrent.interpreters` and `concurrent.futures.InterpreterPoolExecutor` run isolated interpreters, each with its own GIL, inside one process.
            - Native code: write the hot loop with NumPy, Cython or Rust and release the GIL there.

            Use it when: you're choosing between threads, asyncio and processes, or explaining why adding threads didn't speed anything up.
        """),
        interview=[
            card("What is the GIL and why does CPython have it?",
                 "A mutex that lets only one thread per interpreter execute Python bytecode at a time. It protects reference counts and interpreter state cheaply and keeps C extensions simple, at the cost of parallel CPU-bound threads.",
                 twists=["If the GIL exists, why do threads speed up a web scraper?",
                         "Which of these releases the GIL: `time.sleep`, `socket.recv`, a pure-Python `for` loop, `numpy.dot`?"]),
            card("Does the GIL make Python code thread-safe?",
                 "No. It guarantees bytecodes don't interleave mid-instruction, not that your operations are atomic. `x += 1` is several bytecodes, so updates can be lost. Shared mutable state still needs a `Lock`.",
                 trap=True, twists=["Two threads each run `counter += 1` a million times. Is the result always 2,000,000?"]),
            card("When do you pick threads, asyncio or multiprocessing?",
                 "Threads for blocking I/O with ordinary libraries; asyncio for very many concurrent I/O tasks with async libraries; processes for CPU-bound pure-Python work. Match the tool to where the time is spent.",
                 twists=["Image resizing with Pillow (which releases the GIL) in 8 threads: will it scale?"]),
            card("What's the state of removing the GIL?",
                 "PEP 703 added a free-threaded build: experimental in 3.13, officially supported in 3.14, but still a separate build and not the default. It costs some single-thread speed, and C extensions must declare compatibility or the GIL turns back on.",
                 twists=["Is Python 3.14 GIL-free by default?", "How can code check whether the GIL is active at runtime?"], trap=True),
            card("Concurrency vs parallelism?",
                 "Concurrency is structuring a program to make progress on several tasks by interleaving them; parallelism is literally executing at the same time on multiple cores. asyncio gives concurrency on one thread; processes give parallelism.",
                 twists=["Can a single-core machine run threads concurrently? In parallel?"]),
        ],
        checks=[
            concept("Which job speeds up the most by moving from 1 thread to 8 threads on a standard (GIL) CPython build?",
                    ["Downloading 200 web pages with `requests`",
                     "Computing primes below 10^7 in a pure-Python loop",
                     "Sorting a 10^6-element list with `sorted()`",
                     "Parsing a large JSON string once"], 0,
                    "Downloads spend their time waiting on the network, which releases the GIL. The other jobs are CPU-bound in one interpreter."),
            concept("Which statement about free-threaded CPython is true?",
                    ["3.14 supports it officially, but the standard build still has the GIL",
                     "3.13 removed the GIL for everyone",
                     "It makes single-threaded code faster",
                     "It makes locks unnecessary"], 0,
                    "PEP 703's build was experimental in 3.13 and officially supported in 3.14, yet it remains opt-in. Shared state still needs synchronisation."),
            review("An AI wrote this to speed up a CPU-heavy scoring loop on 8 cores. What's the problem?",
                   """
                   from concurrent.futures import ThreadPoolExecutor

                   def score(doc):
                       return sum(ord(c) * i for i, c in enumerate(doc))

                   def score_all(docs):
                       with ThreadPoolExecutor(max_workers=8) as ex:
                           return list(ex.map(score, docs))
                   """,
                   ["Line 7: pure-Python CPU work is serialised by the GIL; use `ProcessPoolExecutor`",
                    "Line 8: `ex.map` returns results out of order",
                    "Line 4: `enumerate` isn't thread-safe",
                    "Nothing is wrong"], 0,
                   "Only one thread runs bytecode at a time, so 8 threads take about as long as 1 plus switching overhead."),
        ],
        docs="https://docs.python.org/3/howto/free-threading-python.html",
    ),
    topic(
        "conc-threading", "Threads, locks and race conditions", "interview", 2, 6, 30,
        covers=[
            "threading.Thread(target, args), start() vs run(), join()",
            "Daemon threads",
            "Race conditions: read-modify-write and check-then-act",
            "Lock and the `with lock:` pattern",
            "RLock (re-entrant) vs Lock",
            "Deadlock and consistent lock ordering",
            "Event, Semaphore and Condition",
            "queue.Queue for producer-consumer",
            "threading.local for per-thread state",
            "Exceptions in threads don't reach the caller (threading.excepthook)",
            "Prefer ThreadPoolExecutor over raw threads",
        ],
        brief=md("""
            - `t = threading.Thread(target=f, args=(x,))`; `t.start()` runs `f` in a new thread (`t.run()` wouldn't); `t.join()` waits.
            - `daemon=True` threads are killed when the program exits, mid-work.
            - A **race condition** is a timing-dependent result: `count += 1` or `if k not in d: d[k] = ...` from two threads.
            - Guard shared state with one shared `lock = threading.Lock()` and `with lock:`.
            - `RLock` can be re-acquired by the thread that holds it; a `Lock` can't.
            - **Deadlock**: two threads each hold a lock the other needs. Always acquire locks in the same order.
            - `Event` signals, `Semaphore(n)` caps concurrency, `Condition` waits for state; `threading.local()` holds per-thread values.
            - `queue.Queue` is thread-safe; it's the easy way to pass work between threads.
            - A thread's exception is printed by `threading.excepthook`, not raised in `join()`. Prefer `ThreadPoolExecutor`: `future.result()` re-raises it.
            - **Trap:** creating the `Lock` inside the function gives every call its own lock, which protects nothing.
        """),
        deep=md("""
            ### Starting and waiting
            ```python
            import threading

            def download(url, out):
                out.append(len(url))        # pretend work

            results = []
            threads = [threading.Thread(target=download, args=(u, results)) for u in ["a", "bb"]]
            for t in threads: t.start()
            for t in threads: t.join()      # wait for all
            sorted(results)                 # [1, 2]
            ```

            `start()` creates the OS thread and calls `run()` in it; calling `run()` yourself just runs it in the current thread. `join(timeout)` waits; check `is_alive()` afterwards. A **daemon** thread doesn't keep the process alive; it's killed abruptly at exit, so never use one for work that must finish, like writing a file.

            ### Race conditions
            ```python
            count = 0
            def bump():
                global count
                for _ in range(100_000):
                    count += 1       # load, add, store: a switch can land in between
            ```

            Run four threads and the total can come out below 400,000. Two patterns cause most bugs:
            - **Read-modify-write**: `x += 1`, `d[k] = d.get(k, 0) + 1`.
            - **Check-then-act**: `if k not in cache: cache[k] = load(k)`; two threads both see "missing".

            ### Locks
            ```python
            lock = threading.Lock()          # one lock, shared by every thread
            def bump():
                global count
                for _ in range(100_000):
                    with lock:               # acquire, always released even on error
                        count += 1
            ```

            Keep critical sections short and never do slow I/O while holding a lock. `RLock` lets the same thread acquire again (needed when a locked method calls another locked method); a plain `Lock` would deadlock on itself. `lock.acquire(timeout=1)` returns `False` instead of waiting forever.

            **Deadlock**: thread A holds lock 1 and waits for lock 2, thread B holds lock 2 and waits for lock 1. Fix it by acquiring locks in one global order, holding fewer locks, or using timeouts.

            ### Other primitives
            - `Event`: one thread calls `set()`, others `wait()`. Good for "stop now" signals.
            - `Semaphore(n)`: at most n threads inside at once, e.g. limit concurrent connections.
            - `Condition`: wait until some state changes, with `wait_for(predicate)`.
            - `threading.local()`: an object whose attributes are separate per thread (per-thread DB connection).

            ### Queues
            `queue.Queue` does its own locking. Producers `put()`, consumers `get()` (blocks until an item arrives), and a sentinel like `None` or `q.shutdown()` (3.13+) tells consumers to stop. `Queue(maxsize=n)` applies back-pressure: `put` blocks when full.

            ### Errors and pools
            An uncaught exception in a thread goes to `threading.excepthook`, which prints a traceback; `join()` returns normally and the main thread never learns. `concurrent.futures.ThreadPoolExecutor` fixes that: `future.result()` re-raises the exception, and the pool reuses threads. Prefer it to hand-made threads for most jobs.

            On the free-threaded build, threads truly run in parallel, so races that rarely showed up before become frequent. Correct locking works the same on both builds.

            Use it when: work is I/O-bound and uses blocking libraries, or a background job must run alongside the main program.
        """),
        interview=[
            card("What's a race condition? Give an example in Python.",
                 "A bug where the result depends on how threads interleave. `counter += 1` from several threads loses updates because load, add and store can be split by a switch. Fix it with a shared `Lock` around the update.",
                 twists=["Why might the bug never appear on your laptop but show up in production?"]),
            card("Lock vs RLock?",
                 "A `Lock` can be acquired once; acquiring it again in the same thread blocks forever. An `RLock` counts acquisitions by the owning thread, so nested locked calls work, and it must be released as many times.",
                 twists=["A locked method `deposit` calls locked method `log_balance` with a plain `Lock`. What happens?"]),
            card("How do you prevent deadlock?",
                 "Acquire multiple locks in one consistent global order, hold locks briefly, avoid calling unknown code while holding one, and use `acquire(timeout=...)` to detect it. Fewer shared locks, or a queue, is often the real fix.",
                 twists=["Transfer between two accounts locks `a` then `b`. Two opposite transfers run at once. What happens and how do you fix it?"]),
            card("What happens to an exception raised inside a `threading.Thread`?",
                 "It's passed to `threading.excepthook`, which prints it to stderr. The thread dies, `join()` returns normally, and the main thread isn't told. `ThreadPoolExecutor` futures re-raise it from `result()`.",
                 trap=True),
            card("Why use `queue.Queue` between threads?",
                 "It's a thread-safe FIFO with blocking `get` and optional bounded `put`, so producers and consumers need no explicit locks and back-pressure comes for free.",
                 twists=["How do you tell 4 consumer threads to stop cleanly?"]),
        ],
        checks=[
            predict("""
                import threading
                out = []
                t = threading.Thread(target=out.append, args=(1,))
                print(len(out), end=" ")
                t.start()
                t.join()
                print(len(out))
            """, ["0 1", "1 1", "0 0", "1 0"], 0,
                    "Creating a Thread runs nothing. `start()` runs the target, and `join()` waits for it to finish."),
            predict("""
                import threading
                lock = threading.Lock()
                lock.acquire()
                print(lock.acquire(blocking=False))
                r = threading.RLock()
                r.acquire()
                print(r.acquire(blocking=False))
            """, ["False\nTrue", "True\nTrue", "False\nFalse", "True\nFalse"], 0,
                    "A plain Lock can't be re-acquired, even by its owner. An RLock can be re-acquired by the same thread."),
            predict("""
                import threading, queue
                q = queue.Queue()
                results = []
                def worker():
                    while (item := q.get()) is not None:
                        results.append(item * 10)
                t = threading.Thread(target=worker)
                t.start()
                for i in range(3):
                    q.put(i)
                q.put(None)
                t.join()
                print(results)
            """, ["[0, 10, 20]", "[]", "[0, 10, 20, None]", "[20, 10, 0]"], 0,
                    "One consumer reads a FIFO queue in order and stops at the `None` sentinel."),
            review("An AI wrote this thread-safe deposit. What's wrong?",
                   """
                   import threading

                   def deposit(account, amount):
                       lock = threading.Lock()
                       with lock:
                           account.balance += amount
                   """,
                   ["Line 4: each call makes its own lock, so threads never wait for each other",
                    "Line 5: `with` doesn't work on locks",
                    "Line 6: `+=` on a float is already atomic",
                    "Nothing is wrong"], 0,
                   "A lock protects only code that shares the same lock object. Create it once, for example on the account or at module level."),
        ],
        docs="https://docs.python.org/3/library/threading.html",
    ),
    topic(
        "conc-processes", "multiprocessing and concurrent.futures", "interview", 2, 6, 30,
        covers=[
            "Processes: separate memory and their own GIL, true CPU parallelism",
            "multiprocessing.Process and Pool",
            "Arguments and results are pickled: no lambdas, large data is costly",
            "Start methods: spawn, fork, forkserver; defaults per platform (forkserver on Linux in 3.14)",
            "The `if __name__ == '__main__':` guard",
            "concurrent.futures: Executor, submit, Future, result() re-raises",
            "map keeps input order; as_completed yields in finish order",
            "max_workers defaults and chunksize",
            "Sharing state: Queue, Value/Array, Manager; prefer returning results",
            "Overhead: when processes make things slower",
        ],
        brief=md("""
            - Each process has its own memory, interpreter and GIL, so CPU-bound Python runs on all cores.
            - Arguments and return values are **pickled**: lambdas and open files can't cross, and big data costs time.
            - Start methods: `spawn` (Windows, macOS), `forkserver` (Linux default since 3.14), `fork` (old Linux default).
            - With spawn, children re-import your module, so pool code must sit under `if __name__ == "__main__":`.
            - `multiprocessing.Process`/`Pool` are the lower-level API. Share via `Queue`, `Value`/`Array` or `Manager`, but returning results is simplest.
            - `concurrent.futures` gives one API for threads and processes: `ex.submit(f, x)` returns a `Future`; `future.result()` waits and re-raises errors.
            - `ex.map(f, items)` returns results in input order; `as_completed(futures)` yields them as they finish.
            - Default workers: one per CPU for processes, `min(32, cpus + 4)` for threads. Pass `chunksize` to `ProcessPoolExecutor.map` for many tiny tasks.
            - **Trap:** small tasks can run slower in processes than serially, because start-up and pickling dominate.
        """),
        deep=md("""
            ### Why processes
            A process is a separate interpreter with its own memory and its own GIL. Four processes on four cores really compute four things at once. The price: they don't share Python objects, so data moves between them by pickling through pipes, and each one costs memory and start-up time.

            ### concurrent.futures first
            ```python
            from concurrent.futures import ProcessPoolExecutor, as_completed

            def is_prime(n):
                return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))

            if __name__ == "__main__":
                nums = [10**12 + 39, 10**12 + 61, 15]
                with ProcessPoolExecutor() as ex:
                    print(list(ex.map(is_prime, nums)))   # [True, True, False] in input order
                    futs = {ex.submit(is_prime, n): n for n in nums}
                    for f in as_completed(futs):          # finish order
                        print(futs[f], f.result())
            ```

            - `submit` returns a `Future`. `result(timeout)` blocks and re-raises any exception from the worker; `exception()` returns it instead.
            - `map` yields results in input order; if one call fails, the exception is raised when you reach that result while iterating.
            - `as_completed` lets you handle fast results first. `wait(futs, return_when=FIRST_EXCEPTION)` is the lower-level option.
            - The `with` block calls `shutdown(wait=True)`. `cancel_futures=True` (3.9+) drops queued work.
            - Defaults: `ProcessPoolExecutor` uses one worker per usable CPU; `ThreadPoolExecutor` uses `min(32, cpus + 4)`.
            - `chunksize` batches items per round trip in `ProcessPoolExecutor.map`, which matters for thousands of tiny calls.

            Switching between threads and processes is often a one-word change, which is the main reason to prefer this API.

            ### multiprocessing
            The lower-level module has `Process(target=..., args=...)` with `start()`/`join()`, `Pool` with `map`, `imap_unordered` and `starmap`, plus sharing tools: `Queue` and `Pipe` for messages, `Value`/`Array` for shared C-typed memory, `Manager` for proxied dicts and lists (slow), and `shared_memory` for large buffers. The simplest design is still: send inputs, return results, share nothing.

            ### Start methods and the main guard
            - **spawn** starts a fresh interpreter and re-imports your main module. Default on Windows and macOS. Safe, slower to start.
            - **fork** copies the parent instantly (Unix only), but forking a process that has threads can deadlock on locks copied mid-use. Python 3.12+ warns about it.
            - **forkserver** forks children from a clean helper process. Default on Linux since 3.14.

            Under spawn and forkserver, the child imports your script. Code at module top level runs again in every child, so a pool created there would spawn children endlessly; Python stops it with a `RuntimeError`. Put the entry point under `if __name__ == "__main__":`. Also define worker functions at module level: lambdas and nested functions can't be pickled.

            ### When it backfires
            Start-up is tens of milliseconds per process. Pickling a 500 MB DataFrame to each worker can cost more than the computation. Rules of thumb: give each task real work (milliseconds or more), send small inputs (file paths, not file contents), and return small outputs. For NumPy-heavy work, threads may already scale because NumPy releases the GIL.

            Use it when: pure-Python CPU work is the bottleneck and it splits into independent pieces.
        """),
        interview=[
            card("Threads vs processes in Python?",
                 "Threads share memory and are cheap but, on a GIL build, run Python bytecode one at a time, so they suit I/O-bound work. Processes have separate memory and their own GIL, so they run CPU-bound work in parallel, at the cost of pickling data and start-up time.",
                 twists=["Your process pool made the job 3x slower. Name two likely reasons."]),
            card("Why is `if __name__ == '__main__':` required with multiprocessing?",
                 "With spawn and forkserver, each child imports the main module. Without the guard, the top-level code that creates the pool runs again in every child, which Python detects and rejects with a `RuntimeError`.",
                 twists=["The script works on Linux under Python 3.12 but crashes on a teammate's Mac. Why?"], trap=True),
            card("`executor.map` vs `submit` + `as_completed`?",
                 "`map` returns results in input order and raises a failed call's exception when you reach it. `submit` gives individual Futures; `as_completed` yields them in finish order, so you can process fast results first and handle each error separately.",
                 twists=["The first task takes 10 s and the rest 1 s. Which approach shows progress sooner?"]),
            card("Why can't you pass a lambda to `ProcessPoolExecutor.submit`?",
                 "Work items are pickled to send to the worker, and pickle stores functions by importable name. A lambda or nested function has no such name, so pickling fails with `PicklingError`. Define the function at module level, or use `functools.partial` on one.",
                 twists=["Does the same restriction apply to `ThreadPoolExecutor`?"]),
            card("How do processes share data?",
                 "Prefer passing inputs and returning results. When needed: `Queue`/`Pipe` for messages, `Value`/`Array` or `shared_memory` for raw shared memory, and `Manager` for shared dicts and lists via a server process, which is convenient but slow.",
                 twists=["A worker appends to a global list. Why is the list empty in the parent afterwards?"]),
        ],
        checks=[
            predict("""
                from concurrent.futures import ThreadPoolExecutor
                with ThreadPoolExecutor(max_workers=4) as ex:
                    print(list(ex.map(lambda x: x * x, [3, 1, 2])))
            """, ["[9, 1, 4]", "[1, 4, 9]", "Order varies by run", "Error: PicklingError"], 0,
                    "`map` returns results in input order no matter which finishes first. Threads don't pickle, so a lambda is fine here."),
            predict("""
                from concurrent.futures import ThreadPoolExecutor
                def f(x):
                    return 10 // x
                with ThreadPoolExecutor() as ex:
                    fut = ex.submit(f, 0)
                    print(type(fut.exception()).__name__)
                    print(fut.result())
            """, ["ZeroDivisionError\nError: ZeroDivisionError", "ZeroDivisionError\nNone", "None\nError: ZeroDivisionError", "Error: ZeroDivisionError"], 0,
                    "The worker's exception is stored in the Future. `exception()` returns it; `result()` re-raises it in the caller."),
            predict("""
                import pickle
                try:
                    pickle.dumps(lambda x: x)
                except Exception as e:
                    print(type(e).__name__)
            """, ["PicklingError", "TypeError", "AttributeError", ""], 0,
                    "Functions are pickled by name, and a lambda has no importable name. That's why process pools reject lambdas."),
            review("An AI wrote this script to resize photos in parallel. It crashes on Windows and macOS. Why?",
                   """
                   from concurrent.futures import ProcessPoolExecutor
                   from pathlib import Path
                   from photos import resize

                   files = list(Path("photos").glob("*.jpg"))
                   with ProcessPoolExecutor() as ex:
                       list(ex.map(resize, files))
                   """,
                   ["Lines 6-7: no `if __name__ == '__main__':` guard, so spawned children re-run the pool code",
                    "Line 7: `map` can't take `Path` objects",
                    "Line 3: imported functions can't be pickled",
                    "Nothing is wrong"], 0,
                   "Under spawn each child imports this script and would start its own pool. Python raises `RuntimeError`. Wrap lines 5-7 in a main guard."),
        ],
        docs="https://docs.python.org/3/library/concurrent.futures.html",
    ),
    topic(
        "conc-asyncio", "asyncio: coroutines, await, tasks and gather", "interview", 3, 6, 35,
        covers=[
            "The event loop: one thread, cooperative multitasking",
            "async def makes a coroutine function; calling it runs nothing",
            "'coroutine was never awaited' warnings",
            "asyncio.run() as the single entry point",
            "await suspends the current coroutine until the awaitable finishes",
            "Awaiting one by one is sequential; concurrency needs tasks",
            "asyncio.create_task and keeping a reference to tasks",
            "asyncio.gather: argument order, return_exceptions, failures don't cancel the rest",
            "asyncio.as_completed",
            "Blocking calls (time.sleep, requests, CPU loops) freeze the loop; asyncio.sleep(0) yields",
            "Limiting concurrency with asyncio.Semaphore; asyncio.Queue",
            "async with and async for",
            "When asyncio fits and when it doesn't",
        ],
        brief=md("""
            - One thread runs an **event loop**; coroutines take turns, switching only at `await`.
            - `async def f()` defines a coroutine function. `f()` returns a coroutine object and runs nothing; never awaiting it triggers a "never awaited" warning.
            - Start everything with `asyncio.run(main())`, once.
            - `await a(); await b()` runs them one after the other. For concurrency: `await asyncio.gather(a(), b())` or `asyncio.create_task(a())`.
            - `gather` returns results in argument order. A failure propagates but doesn't cancel the others; `return_exceptions=True` collects errors instead.
            - Keep a reference to every `create_task` result, or it can be garbage-collected mid-run.
            - `asyncio.Semaphore(10)` caps how many run at once; `as_completed` yields results as they finish; `asyncio.Queue` feeds worker tasks.
            - `async with` / `async for` work with async resources like HTTP sessions.
            - Best for many concurrent network waits; no help for CPU-bound work.
            - **Trap:** `time.sleep()` or `requests.get()` inside a coroutine blocks every task. Use `await asyncio.sleep()` (`sleep(0)` just yields) and async libraries.
        """),
        deep=md("""
            ### The model
            asyncio is **cooperative**: a single thread runs an event loop that resumes one coroutine at a time. A coroutine runs until it hits an `await` on something not ready yet (a socket, a timer), then hands control back so the loop can resume another. No switch happens anywhere else, which is why asyncio code rarely needs locks, and why one blocking call stalls everything.

            ```python
            import asyncio

            async def fetch(name, delay):
                await asyncio.sleep(delay)      # pretend network I/O
                return f"{name} done"

            async def main():
                print(await fetch("a", 1))      # ~1 s
                print(await fetch("b", 1))      # ~1 s more: sequential, 2 s total
                print(await asyncio.gather(fetch("c", 1), fetch("d", 1)))   # ~1 s for both
                # ['c done', 'd done']

            asyncio.run(main())
            ```

            - `async def` defines a coroutine function; calling it creates a coroutine object. If you never await it, nothing runs and Python warns "coroutine ... was never awaited".
            - `await` is only legal inside `async def` (the `python -m asyncio` REPL allows it at top level).
            - `asyncio.run()` creates a loop, runs `main()` to completion, then closes the loop. Call it once at the program's entry point.

            ### Tasks
            `asyncio.create_task(coro)` wraps a coroutine in a **Task** and schedules it to start at the next switch, without waiting for it. You `await` the task later to get its result.

            ```python
            async def main():
                t1 = asyncio.create_task(fetch("a", 1))
                t2 = asyncio.create_task(fetch("b", 1))
                print(await t1, await t2)       # both ran during the same ~1 s
            ```

            The loop holds only weak references to tasks. A fire-and-forget `create_task(...)` with no saved reference can be garbage-collected before it finishes. Store tasks in a set and remove them in a done callback, or use a `TaskGroup` (next topic).

            ### gather and as_completed
            `gather(*aws)` runs awaitables concurrently and returns a list in **argument order**, regardless of finish order. If one raises, `gather` raises that exception right away, but the other tasks keep running in the background. With `return_exceptions=True` the exceptions come back as list items instead.

            `asyncio.as_completed(aws)` yields results in finish order, useful for showing progress.

            ### Limiting concurrency
            ```python
            sem = asyncio.Semaphore(10)
            async def polite_fetch(session, url):
                async with sem:                 # at most 10 requests in flight
                    async with session.get(url) as r:
                        return await r.text()
            ```

            `asyncio.Queue` gives producer-consumer pipelines with a fixed number of worker tasks. `async with` calls `__aenter__`/`__aexit__` (opening sessions, acquiring locks); `async for` iterates an async iterator or async generator, such as streamed responses.

            ### Blocking the loop
            Anything that doesn't `await` holds the only thread: `time.sleep`, `requests`, a synchronous DB driver, a long CPU loop, even a huge `json.loads`. Every other task freezes, timeouts fire late and servers stop responding. Use async libraries (`httpx`, `aiohttp`, `asyncpg`), `await asyncio.sleep(0)` to yield inside long loops, or push blocking work to a thread (`asyncio.to_thread`, next topic).

            ### Fit
            asyncio shines with thousands of concurrent network connections: crawlers, chat servers, API gateways, bots. It adds nothing for CPU-bound work and forces the whole call chain to be async. For a handful of blocking calls, a thread pool is simpler.

            Use it when: the program mostly waits on many sockets at once and async libraries exist for what you call.
        """),
        interview=[
            card("What happens when you call an `async def` function without `await`?",
                 "You get a coroutine object and none of the body runs. When it's garbage-collected Python emits `RuntimeWarning: coroutine ... was never awaited`. Await it, or schedule it with `create_task`.",
                 trap=True, twists=["`send_email(user)` inside an async view 'does nothing'. What's missing?"]),
            card("Explain how asyncio achieves concurrency on one thread.",
                 "An event loop runs one coroutine at a time. At each `await` on something not ready, the coroutine yields control and the loop resumes another whose I/O or timer is ready. Concurrency comes from overlapping the waiting, not from parallel execution.",
                 twists=["Why does asyncio usually need fewer locks than threading?",
                         "If one coroutine runs a 2-second CPU loop, what happens to the others?"]),
            card("`await a(); await b()` vs `await asyncio.gather(a(), b())`?",
                 "The first runs `a` to completion before `b` starts, so the waits add up. `gather` schedules both as tasks so their waits overlap, and returns results in argument order.",
                 twists=["Two 1-second sleeps: total time for each form?"]),
            card("What does `gather` do when one awaitable raises?",
                 "By default it raises the first exception to the caller immediately, but the remaining tasks are not cancelled and keep running. With `return_exceptions=True` it waits for all and returns exceptions as values. `TaskGroup` instead cancels the siblings.",
                 trap=True),
            card("Why must you keep a reference to a task from `create_task`?",
                 "The event loop keeps only weak references, so an unreferenced task can be garbage-collected before it completes. Save it (for example in a set with a done-callback that removes it) or use a `TaskGroup`.",
                 twists=["A background `create_task(log_event())` silently never finishes sometimes. Why?"]),
        ],
        checks=[
            predict("""
                import asyncio
                async def f():
                    return 1
                c = f()
                print(type(c).__name__)
                c.close()
            """, ["coroutine", "int", "function", "Task"], 0,
                    "Calling a coroutine function just creates a coroutine object; the body hasn't run. `close()` discards it without a warning."),
            predict("""
                import asyncio
                order = []
                async def step(n):
                    order.append(f"s{n}")
                    await asyncio.sleep(0)
                    order.append(f"e{n}")
                async def main():
                    await step(1)
                    await step(2)
                    await asyncio.gather(step(3), step(4))
                asyncio.run(main())
                print(" ".join(order))
            """, ["s1 e1 s2 e2 s3 s4 e3 e4", "s1 s2 e1 e2 s3 s4 e3 e4", "s1 e1 s2 e2 s3 e3 s4 e4", "s1 s2 s3 s4 e1 e2 e3 e4"], 0,
                    "Plain awaits run one coroutine to completion. `gather` makes tasks, so step 3 yields at its sleep and step 4 starts before either finishes."),
            predict("""
                import asyncio
                async def work(name, hops):
                    for _ in range(hops):
                        await asyncio.sleep(0)
                    print("done", name)
                    return name.upper()
                async def main():
                    print(await asyncio.gather(work("a", 3), work("b", 1)))
                asyncio.run(main())
            """, ["done b\ndone a\n['A', 'B']", "done a\ndone b\n['A', 'B']", "done b\ndone a\n['B', 'A']", "done a\ndone b\n['B', 'A']"], 0,
                    "`b` needs fewer switches so it finishes first, but `gather` returns results in argument order."),
            review("An AI wrote this async crawler. It's no faster than a plain loop. Why?",
                   """
                   import asyncio, time
                   import requests

                   async def fetch(url):
                       time.sleep(0.5)                 # be polite to the server
                       return requests.get(url, timeout=10).text

                   async def crawl(urls):
                       return await asyncio.gather(*(fetch(u) for u in urls))
                   """,
                   ["Lines 5-6: `time.sleep` and `requests.get` block the event loop, so fetches run one at a time",
                    "Line 9: `gather` runs coroutines sequentially",
                    "Line 9: a generator can't be unpacked with `*`",
                    "Nothing is wrong"], 0,
                   "Neither call awaits, so each fetch holds the only thread. Use `await asyncio.sleep` and an async client such as httpx or aiohttp."),
        ],
        docs="https://docs.python.org/3/library/asyncio-task.html",
    ),
    topic(
        "conc-asyncio-advanced", "TaskGroup, timeouts, cancellation and mixing sync with async", "mastery", 1, 7, 35,
        covers=[
            "TaskGroup (3.11): structured concurrency, waits for all children",
            "TaskGroup cancels siblings on failure and raises ExceptionGroup; except*",
            "TaskGroup vs gather",
            "asyncio.timeout / timeout_at (3.11) and wait_for; TimeoutError",
            "Cancellation: cancel() raises CancelledError at the next await",
            "Clean up in finally and re-raise CancelledError; it is a BaseException",
            "asyncio.shield",
            "asyncio.to_thread (3.9) and run_in_executor for blocking or CPU work",
            "run_coroutine_threadsafe and call_soon_threadsafe from other threads",
            "asyncio.run can't be nested inside a running loop; asyncio.Runner (3.11)",
            "Function colouring: sync code can't await",
            "Debugging: debug mode and 3.14's `python -m asyncio ps`",
        ],
        brief=md("""
            - `async with asyncio.TaskGroup() as tg: tg.create_task(...)` (3.11) waits for all children. If one fails, the rest are cancelled and errors arrive as an `ExceptionGroup`; catch with `except* ValueError`. Unlike `gather`, no task is orphaned.
            - `async with asyncio.timeout(5):` cancels the block after 5 s and raises `TimeoutError`. `wait_for(aw, 5)` times out one awaitable.
            - `task.cancel()` raises `CancelledError` inside the task at its next `await`. Clean up in `finally` and let it propagate.
            - `CancelledError` is a `BaseException`: `except Exception` won't catch it, a bare `except:` will. `asyncio.shield(aw)` guards an inner operation.
            - `await asyncio.to_thread(blocking_fn, x)` runs blocking code in a thread; CPU work goes to a `ProcessPoolExecutor` via `loop.run_in_executor`.
            - Sync code can't `await`. From another thread, submit to the loop with `asyncio.run_coroutine_threadsafe(coro, loop)`.
            - Find blocking code with `asyncio.run(main(), debug=True)`; 3.14 adds `python -m asyncio ps PID`.
            - **Trap:** `asyncio.run()` inside a running loop (Jupyter) raises `RuntimeError`. Just `await`. `asyncio.Runner` (3.11) reuses one loop from sync code.
        """),
        deep=md("""
            ### TaskGroup: structured concurrency
            ```python
            import asyncio

            async def main():
                async with asyncio.TaskGroup() as tg:
                    users = tg.create_task(get_users())
                    orders = tg.create_task(get_orders())
                # leaving the block means both finished
                return users.result(), orders.result()
            ```

            Rules (3.11+):
            - The block exits only when every child task is done, so no task outlives its scope.
            - When a child raises (anything but `CancelledError`), the group cancels the other children and the body, waits for them, then raises an `ExceptionGroup` of the real errors.
            - Handle it with `except* ValueError as eg:`; `eg.exceptions` holds the matches. Several handlers can each take their own type.

            Compared with `gather`: `gather` leaves the other tasks running when one fails and reports only the first error. Use `gather(..., return_exceptions=True)` only when you really want every outcome regardless of failures.

            ### Timeouts
            ```python
            async def main():
                try:
                    async with asyncio.timeout(2):          # whole block
                        data = await fetch()
                        await save(data)
                except TimeoutError:
                    log.warning("gave up")
            ```

            `asyncio.timeout(delay)` and `timeout_at(when)` (3.11) cancel the current task when time runs out and turn the cancellation into `TimeoutError` (`asyncio.TimeoutError` is the same class since 3.11). `cm.reschedule(new)` moves the deadline. `asyncio.wait_for(aw, timeout)` is the older one-awaitable form. A timeout can only act at an `await`: a blocking call inside it still runs to the end.

            ### Cancellation
            `task.cancel()` requests cancellation; `CancelledError` is raised inside the task at its current or next `await`.

            ```python
            async def worker(q):
                conn = await open_conn()
                try:
                    while True:
                        await handle(conn, await q.get())
                finally:
                    await conn.close()      # runs on cancel too
            ```

            - Do cleanup in `finally` or `except CancelledError:` followed by `raise`. Swallowing it breaks `TaskGroup`, `timeout` and shutdown, which all rely on cancelled tasks actually ending.
            - Since 3.8 `CancelledError` inherits from `BaseException`, so `except Exception` is safe; a bare `except:` or `except BaseException:` is not.
            - `asyncio.shield(aw)` protects an inner operation from the caller's cancellation (the caller still gets `CancelledError`); use it sparingly, for things like finishing a payment write.

            ### Mixing sync and async
            Async functions "colour" their callers: only async code can `await`. The bridges:

            ```python
            import asyncio, hashlib
            from concurrent.futures import ProcessPoolExecutor

            async def handler(path, big_bytes):
                text = await asyncio.to_thread(read_file, path)          # blocking I/O
                loop = asyncio.get_running_loop()
                with ProcessPoolExecutor() as pool:
                    digest = await loop.run_in_executor(pool, cpu_heavy, big_bytes)
            ```

            - `asyncio.to_thread(fn, *args)` (3.9) runs blocking code in the default thread pool and awaits the result.
            - `loop.run_in_executor(pool, fn, *args)` takes any executor; use a process pool for CPU-bound work.
            - From a plain thread, `asyncio.run_coroutine_threadsafe(coro, loop)` returns a `concurrent.futures.Future`; `loop.call_soon_threadsafe(cb)` schedules a callback. Never call loop methods directly from another thread.
            - From sync code with no loop running, `asyncio.run(coro)` is the bridge. Inside a running loop it raises `RuntimeError`, so in Jupyter or an async framework just `await`. `asyncio.Runner` (3.11) reuses one loop across several calls.

            ### Debugging
            `asyncio.run(main(), debug=True)` or `PYTHONASYNCIODEBUG=1` logs slow callbacks (blocking code) and never-awaited coroutines. Python 3.14 adds `python -m asyncio ps PID` and `pstree PID` to inspect the tasks of a running process.

            Use it when: an async service needs clean failure handling, deadlines, graceful shutdown or has to call blocking code.
        """),
        interview=[
            card("TaskGroup vs gather?",
                 "A TaskGroup waits for all its tasks, cancels the rest when one fails, and raises every error in an `ExceptionGroup`. `gather` raises only the first error and leaves the other tasks running. TaskGroup (3.11+) is the safer default.",
                 twists=["With `gather`, one of three tasks fails. What happens to the other two?"]),
            card("How does cancellation work in asyncio?",
                 "`task.cancel()` makes `CancelledError` appear at the task's next `await`. The task should clean up in `finally` and let the error propagate. Timeouts and TaskGroups are built on this mechanism.",
                 twists=["What breaks if a task catches `CancelledError` and continues its loop?"], trap=True),
            card("How do you call a blocking library function from async code?",
                 "`await asyncio.to_thread(fn, *args)` runs it in a worker thread so the loop keeps serving other tasks. For CPU-heavy functions, use `loop.run_in_executor` with a `ProcessPoolExecutor`.",
                 twists=["Why doesn't `to_thread` help a pure-Python CPU loop on a GIL build?"]),
            card("Why does `asyncio.run()` fail in a Jupyter notebook?",
                 "Jupyter already runs an event loop, and `asyncio.run` refuses to start a loop while one is running (`RuntimeError`). Use top-level `await` there instead.",
                 trap=True, twists=["A sync helper called from an async FastAPI route uses `asyncio.run`. What happens?"]),
            card("How do you set a deadline on a group of async operations?",
                 "`async with asyncio.timeout(seconds):` around them. When time runs out the task is cancelled at its current await, and `TimeoutError` is raised at the block's exit. `wait_for` does the same for a single awaitable.",
                 twists=["A `timeout(1)` block contains `time.sleep(5)`. When does the timeout fire?"]),
        ],
        checks=[
            predict("""
                import asyncio
                async def main():
                    try:
                        async with asyncio.timeout(0.001):
                            await asyncio.sleep(10)
                        print("finished")
                    except TimeoutError:
                        print("timed out")
                asyncio.run(main())
            """, ["timed out", "finished", "finished\ntimed out", "Error: CancelledError"], 0,
                    "The deadline cancels the sleep at its await and `timeout` converts the cancellation into `TimeoutError`."),
            predict("""
                import asyncio
                async def ok():
                    try:
                        await asyncio.sleep(10)
                    except asyncio.CancelledError:
                        print("ok cancelled")
                        raise
                async def bad():
                    await asyncio.sleep(0)
                    raise ValueError("boom")
                async def main():
                    try:
                        async with asyncio.TaskGroup() as tg:
                            tg.create_task(ok())
                            tg.create_task(bad())
                    except* ValueError as eg:
                        print("caught", len(eg.exceptions))
                asyncio.run(main())
            """, ["ok cancelled\ncaught 1", "caught 1", "caught 1\nok cancelled", "ok cancelled\ncaught 2"], 0,
                    "The failure in `bad` makes the group cancel `ok`, which cleans up and re-raises. Cancellations aren't errors, so the group holds only the ValueError."),
            predict("""
                import asyncio, threading
                def on_main():
                    return threading.current_thread() is threading.main_thread()
                async def main():
                    print(on_main(), await asyncio.to_thread(on_main))
                asyncio.run(main())
            """, ["True False", "True True", "False False", "False True"], 0,
                    "The event loop runs in the main thread; `to_thread` runs the function in a worker thread."),
            review("An AI wrote this queue worker. Shutdown hangs. Why?",
                   """
                   async def worker(q):
                       while True:
                           try:
                               item = await q.get()
                               await process(item)
                           except:                  # never let one bad item kill the worker
                               log.exception("failed")
                           finally:
                               q.task_done()
                   """,
                   ["Line 6: bare `except` also catches `CancelledError`, so `cancel()` never stops the loop",
                    "Line 4: `q.get()` needs a timeout",
                    "Line 9: `task_done` must not be in `finally`",
                    "Nothing is wrong"], 0,
                   "Catch `Exception` instead; `CancelledError` is a `BaseException` and must propagate. (Calling `task_done` when `get` itself was cancelled is a second bug.)"),
        ],
        docs="https://docs.python.org/3/library/asyncio-task.html#task-groups",
    ),
]

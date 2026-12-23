from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 9,
    "id": "java-conc",
    "title": "Concurrency",
    "goal": "Write thread-safe Java and explain the memory model, locks, executors and virtual threads.",
}

TOPICS = [
    topic(
        "java-conc-threads", "Threads and their lifecycle", "core", 3, 5, 26,
        covers=[
            "Thread vs Runnable vs Callable: the worker, a task with no result, a task with a result and checked exceptions",
            "Thread states: NEW, RUNNABLE, BLOCKED, WAITING, TIMED_WAITING, TERMINATED",
            "start vs run: start makes a new thread; run is a plain method call; start twice throws",
            "join, sleep and interrupt (cooperative cancellation, InterruptedException clears the flag)",
            "Daemon threads: don't keep the JVM alive; set before start",
            "Thread names, Thread.Builder (Java 21) and uncaught exception handlers",
        ],
        brief=md("""
            - A **thread** is one path of execution. All threads in a JVM share the heap; each has its own stack.
            - `Runnable`: `void run()`, no result. `Callable<V>`: `V call() throws Exception`. `Thread` is the worker that runs a `Runnable`.
            - `t.start()` creates a new thread that calls `run()`. Calling `t.run()` yourself just runs it on the current thread. Starting twice throws `IllegalThreadStateException`.
            - States: `NEW`, `RUNNABLE`, `BLOCKED` (waiting for a monitor), `WAITING` (`join()`, `wait()`), `TIMED_WAITING` (`sleep`, `join(ms)`), `TERMINATED`.
            - `join()` waits for a thread to end. `sleep(ms)` pauses but keeps any locks held.
            - `interrupt()` only sets a flag. Blocking calls react by throwing `InterruptedException` and clearing the flag.
            - **Daemon** threads don't keep the JVM alive. Call `setDaemon(true)` before `start()`.
            - Name your threads and set an `UncaughtExceptionHandler`: an exception kills only its own thread.
            - **Trap:** `catch (InterruptedException e) {}` swallows the cancel request. Restore it with `Thread.currentThread().interrupt()`.
        """),
        deep=md("""
            ### Three types, three jobs
            - `Runnable` is a task: `void run()`. No result, no checked exceptions.
            - `Callable<V>` is a task with a result: `V call() throws Exception`. Executors accept it; `new Thread(...)` does not, so wrap it in a `FutureTask` if you must.
            - `Thread` is the worker. You rarely subclass it; you hand it a `Runnable`.

            ```java
            Runnable sync = () -> System.out.println("syncing UPI ledger");
            Thread t = new Thread(sync, "ledger-sync");
            t.start();
            t.join();

            FutureTask<Integer> f = new FutureTask<>(() -> 6 * 7);   // Callable inside
            new Thread(f).start();
            System.out.println(f.get());   // 42
            ```

            Java 21 adds builders: `Thread.ofPlatform().name("worker-", 0).start(task)` names threads `worker-0`, `worker-1`, and `Thread.ofVirtual()` makes virtual threads (later in this stage).

            ### start vs run
            `start()` asks the JVM for a new thread, which then calls `run()`. `run()` is an ordinary method: call it directly and the code runs on *your* thread, one line after another, with no concurrency at all. A `Thread` object can be started once; a second `start()` throws `IllegalThreadStateException`, even after the first run has finished.

            ### The six states
            | State | Means | Typical cause |
            |---|---|---|
            | `NEW` | created, not started | `new Thread(r)` |
            | `RUNNABLE` | running or ready to run | after `start()`; also blocking socket I/O |
            | `BLOCKED` | waiting to enter a `synchronized` block | another thread holds the monitor |
            | `WAITING` | waiting with no timeout | `join()`, `wait()`, `LockSupport.park()` |
            | `TIMED_WAITING` | waiting with a timeout | `sleep(ms)`, `join(ms)`, `wait(ms)` |
            | `TERMINATED` | `run()` returned or threw | |

            `RUNNABLE` does not mean "on a CPU right now"; the OS scheduler decides that. A thread stuck in native socket reads also shows `RUNNABLE`, which confuses people reading thread dumps.

            ### join, sleep and interrupt
            `join()` blocks until the other thread ends; it also guarantees you see everything that thread wrote. `sleep(ms)` pauses the current thread and does **not** release locks it holds.

            Java has no safe way to kill a thread. `Thread.stop()` was deprecated because it released every lock mid-update, and since Java 20 it just throws `UnsupportedOperationException`. Cancellation is **cooperative**: you call `t.interrupt()`, which sets a flag, and the thread checks it.

            ```java
            Thread poller = new Thread(() -> {
                while (!Thread.currentThread().isInterrupted()) {
                    try {
                        checkPaymentStatus();
                        Thread.sleep(500);
                    } catch (InterruptedException e) {
                        Thread.currentThread().interrupt();  // flag was cleared; set it again
                    }
                }
                System.out.println("poller stopped");
            });
            poller.start();
            // later
            poller.interrupt();
            ```

            `sleep`, `wait`, `join` and `BlockingQueue.take` respond to an interrupt by throwing `InterruptedException` and **clearing** the flag. If you catch it and do nothing, the loop above never ends. Either rethrow it, or restore the flag. `Thread.interrupted()` (static) reads *and clears* the flag; `isInterrupted()` only reads it.

            ### Daemon threads
            The JVM exits when the last **non-daemon** thread ends. Daemon threads (GC helpers, a metrics flusher) are killed abruptly at that point: no `finally` blocks run. A new thread inherits daemon status from the thread that created it, so threads made from `main` are non-daemon. `setDaemon` after `start()` throws `IllegalThreadStateException`. A forgotten non-daemon worker, or an executor never shut down, is the usual reason a program "finishes" but doesn't exit.

            ### Names and uncaught exceptions
            An exception that escapes `run()` ends only that thread. By default the JVM prints `Exception in thread "Thread-3" ...` to stderr and the rest of the program carries on, often silently broken. Name threads (`"irctc-booking-7"` beats `"Thread-7"` in a dump) and install a handler:

            ```java
            Thread t = new Thread(() -> { throw new IllegalStateException("boom"); }, "pay-1");
            t.setUncaughtExceptionHandler((th, e) ->
                System.out.println(th.getName() + " died: " + e.getMessage()));
            t.start(); t.join();          // pay-1 died: boom
            ```

            `Thread.setDefaultUncaughtExceptionHandler` sets one for every thread. Note that tasks submitted to an executor with `submit` never reach the handler: the exception is stored in the `Future`.

            Use it when: you need to understand or debug threads. In real code, prefer executors and virtual threads over creating `Thread` objects by hand.
        """),
        interview=[
            card("What is the difference between calling `start()` and `run()` on a Thread?",
                 "`start()` creates a new thread of execution, which then calls `run()`. Calling `run()` directly is a normal method call on the current thread, so nothing runs concurrently. `start()` can be called only once per Thread object.",
                 twists=["Inside `run()` called directly, what does `Thread.currentThread().getName()` return?", "What happens if you call `start()` on a thread that has already finished?"]),
            card("Runnable vs Callable: when do you use each?",
                 "`Runnable.run()` returns nothing and can't throw checked exceptions; `Callable.call()` returns a value and may throw `Exception`. Use Callable when you need a result or failure back, through an executor's `Future`.",
                 twists=["Can you pass a Callable to `new Thread(...)`? How would you run one anyway?"]),
            card("How do you stop a running thread in Java?",
                 "Cooperatively: call `interrupt()` and have the thread check `isInterrupted()` or handle `InterruptedException` from blocking calls, then clean up and return. `Thread.stop()` is unsafe because it released locks mid-update, and since Java 20 it throws `UnsupportedOperationException`.",
                 twists=["Why is swallowing InterruptedException a bug?", "What's the difference between `Thread.interrupted()` and `t.isInterrupted()`?"], trap=True),
            card("What is the difference between the BLOCKED and WAITING states?",
                 "BLOCKED means waiting to acquire a monitor to enter `synchronized`. WAITING means the thread chose to wait with no timeout (`join()`, `wait()`, `park()`) until another thread acts. Sleeping or waiting with a timeout is TIMED_WAITING.",
                 twists=["What state is a thread in while reading from a slow socket?", "Which state does `Thread.sleep(100)` put a thread in?"], trap=True),
            card("A worker thread throws a RuntimeException. What happens to the program?",
                 "Only that thread dies. Its uncaught exception handler runs (by default it prints the stack trace to stderr) and other threads, including main, continue. With `executor.submit`, the exception is captured in the Future and appears only when you call `get()`.",
                 twists=["Why might a background job fail and nobody notice?"]),
            card("What is a daemon thread?",
                 "A thread that doesn't keep the JVM alive: when only daemon threads remain, the JVM exits and kills them without running `finally` blocks. Set it with `setDaemon(true)` before `start()`; threads inherit the flag from their creator.",
                 twists=["Your program prints its last line but never exits. What do you check first?"]),
        ],
        checks=[
            predict("""
                Thread t = new Thread(() -> System.out.println(Thread.currentThread().getName()), "worker");
                t.run();
                t.start();
                t.join();
                """, ["main\nworker", "worker\nworker", "worker\nmain", "main\nmain"], 0,
                    "`run()` is a plain method call, so the first line runs on main. `start()` runs the same code on the new thread named worker."),
            predict("""
                Thread t = new Thread(() -> {});
                System.out.print(t.getState() + " ");
                t.start();
                t.join();
                System.out.println(t.getState());
                """, ["NEW TERMINATED", "NEW RUNNABLE", "RUNNABLE TERMINATED", "CREATED DEAD"], 0,
                    "A thread is NEW until started. After `join()` returns, the thread has finished, so it is TERMINATED."),
            predict("""
                Thread t = new Thread(() -> {});
                t.start();
                t.join();
                t.start();
                """, ["Error: IllegalThreadStateException", "", "Error: InterruptedException", "Error: CompileError"], 0,
                    "A Thread object runs once. Restarting a finished thread throws IllegalThreadStateException; make a new Thread instead."),
            predict("""
                Thread t = new Thread(() -> {
                    try {
                        Thread.sleep(10_000);
                    } catch (InterruptedException e) {
                        System.out.println("woke " + Thread.currentThread().isInterrupted());
                    }
                });
                t.start();
                t.interrupt();
                t.join();
                """, ["woke false", "woke true", "Error: InterruptedException", ""], 0,
                    "The interrupt makes sleep throw (immediately, even if it arrived before sleep began). Throwing InterruptedException clears the flag, so isInterrupted() is false."),
            predict("""
                Thread t = new Thread(() -> { throw new IllegalStateException("boom"); }, "pay-1");
                t.setUncaughtExceptionHandler((th, e) -> System.out.println(th.getName() + " died: " + e.getMessage()));
                t.start();
                t.join();
                System.out.println("main still alive");
                """, ["pay-1 died: boom\nmain still alive", "Error: IllegalStateException", "main still alive", "pay-1 died: boom"], 0,
                    "The exception ends only the worker; its handler prints. main is unaffected and carries on."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Callable<Integer> fare = () -> 450 + 45;
                        FutureTask<Integer> task = new FutureTask<>(fare);
                        new Thread(task).start();
                        System.out.println(task.get());
                    }
                }
                """, ["495", "null", "Error: CompileError", "0"], 0,
                    "FutureTask is a Runnable that wraps a Callable, so a plain Thread can run it. get() blocks until the result is ready."),
            concept("main() returns, but the program keeps running. Only one other thread exists, a log flusher in a `while (true)` loop. What explains it?",
                    ["The flusher is a non-daemon thread, and the JVM waits for all non-daemon threads", "main() never really returned",
                     "The JVM always waits 30 seconds before exit", "The flusher holds a lock on System.out"], 0,
                    "The JVM exits when the last non-daemon thread ends. Make the flusher a daemon, or stop it on shutdown."),
            review("An AI wrote this retry loop for a background job. What's wrong?", """
                while (!Thread.currentThread().isInterrupted()) {
                    try {
                        callBank();
                        Thread.sleep(1000);
                    } catch (InterruptedException e) {
                        log.warn("interrupted, retrying");
                    }
                }
                """, ["Line 6: the catch swallows the interrupt; the flag is cleared, so the loop never stops",
                      "Line 4: sleep releases locks, which is unsafe", "Line 1: isInterrupted() clears the flag", "Nothing is wrong"], 0,
                   "Throwing InterruptedException clears the flag. Restore it with Thread.currentThread().interrupt() or break out of the loop."),
            review("An AI wrote this to send 3 SMS reminders in parallel. Each send takes 2 seconds. Why does it take 6 seconds?", """
                for (String phone : phones) {
                    Thread t = new Thread(() -> sendSms(phone));
                    t.run();
                }
                """, ["Line 3: run() executes on the current thread, one after another; use start()",
                      "Line 2: lambdas can't capture phone", "Line 1: the for-each loop is sequential by nature", "Nothing is wrong; threads are slow"], 0,
                   "run() is a normal call. start() creates the thread. Then join them, or better, use an executor."),
            scenario("A support engineer pastes a thread dump from a stuck checkout service. Every thread is named `Thread-12`, `Thread-37`, and so on. What change would make the next dump most useful?",
                     ["Name threads by role (or use a ThreadFactory / Thread.Builder that names them) and add an uncaught exception handler", "Raise the thread priority",
                      "Make every thread a daemon", "Call System.gc() before taking the dump"], 0,
                     "Names like `checkout-db-3` tell you at a glance which pool is stuck. A handler makes silent thread deaths visible."),
            fill("Fill in the blank so it always prints `worker main`.", """
                Thread t = new Thread(() -> System.out.print("worker "));
                t.start();
                t.____();
                System.out.println("main");
                """, ["join", "run", "start"], 0,
                 "join() waits for the thread to finish. run() would print worker twice, and start() on a started thread throws.", expect="worker main"),
            order("Put the lines in order so it prints `sync done` then `main done`.", [
                "Runnable job = () -> System.out.println(Thread.currentThread().getName() + \" done\");",
                "Thread t = new Thread(job, \"sync\");",
                "t.start();",
                "t.join();",
                "System.out.println(\"main done\");",
            ], "Make the task, give it to a named thread, start it, wait for it, then print from main.", expect="sync done\nmain done"),
        ],
        hook=hook(
            "A Thread is a delivery rider and a Runnable is the order slip. Handing the slip to the rider and saying go (start) sends a second person out; reading the slip aloud yourself (run) means you're still the one doing the delivery.",
            "start() makes a new thread; run() is just a method call.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/Thread.html",
    ),
    topic(
        "java-conc-sync", "synchronized, volatile and the memory model", "interview", 3, 6, 32,
        covers=[
            "Race conditions: read-modify-write and check-then-act on shared state",
            "synchronized methods and blocks, intrinsic locks (this, the Class object, a private lock), reentrancy",
            "volatile: visibility and ordering, not atomicity (count++ is still a race)",
            "Happens-before rules: program order, unlock/lock, volatile write/read, start, join, transitivity",
            "Double-checked locking needs a volatile field",
            "wait, notify and notifyAll: hold the monitor, wait in a while loop, and why they are low-level",
        ],
        brief=md("""
            - A **race condition** is when the result depends on thread timing. `count++` is read, add, write: two threads can both read 5 and both write 6.
            - `synchronized` gives **mutual exclusion** and **visibility**. An instance method locks `this`; a static one locks the `Class` object; a block locks whatever you name.
            - Intrinsic locks are **reentrant**: a thread holding a lock can enter it again.
            - `volatile` makes every read see the latest write and stops reordering around it. It does **not** make `count++` atomic.
            - **Happens-before**: an unlock is seen by the next lock of the same monitor; a volatile write by later reads; `start()` and `join()` publish data too.
            - Double-checked locking is only correct if the field is `volatile`.
            - `wait()`/`notify()` need the monitor held (else `IllegalMonitorStateException`). Always `wait()` in a `while` loop.
            - **Trap:** marking a counter `volatile` does not fix lost updates. Use `synchronized` or `AtomicInteger`.
        """),
        deep=md("""
            ### Two kinds of race
            - **Read-modify-write**: `balance += amount` is load, add, store. Two UPI credits arriving together can both load ₹500 and both store ₹600, losing one credit.
            - **Check-then-act**: `if (!map.containsKey(k)) map.put(k, v)`. Between the check and the act, another thread can insert. Two IRCTC users both "see" berth 23 free and both book it.

            Both need the check and the update to happen as one indivisible step.

            ### synchronized
            Every Java object has an **intrinsic lock** (monitor). Entering a `synchronized` region acquires it; leaving, normally or by exception, releases it.

            ```java
            class Wallet {
                private final Object lock = new Object();
                private long paise;

                synchronized long balance() { return paise; }       // locks this
                void credit(long p) {
                    synchronized (lock) { paise += p; }              // locks a private object
                }
                static synchronized void audit() { }                 // locks Wallet.class
            }
            ```

            That example has a bug on purpose: `balance()` locks `this` but `credit` locks `lock`, so they don't exclude each other. **Every access to the same state must use the same lock.** A private final lock object is the safest choice because outside code can't grab it and cause a deadlock.

            Intrinsic locks are **reentrant**: a `synchronized` method can call another `synchronized` method on the same object without blocking itself. The JVM keeps a hold count per thread.

            Don't lock on `String` literals or boxed `Integer`s: literals are interned and shared across the whole JVM, and `count++` on an `Integer` field swaps in a new object, so threads end up locking different things.

            ### volatile
            Without help, the JIT may keep a field in a register and never re-read it. This loop can spin forever:

            ```java
            static boolean stop;          // add volatile to fix
            // worker: while (!stop) { work(); }
            // main:   stop = true;
            ```

            `volatile` guarantees **visibility** (reads see the latest write) and **ordering** (writes before a volatile write can't move after it). It also makes `long`/`double` reads and writes atomic. It does not make compound actions atomic: `volatile int hits; hits++` still loses updates. Use `volatile` for flags and published references, a lock or an atomic for counters.

            ### Happens-before
            The Java Memory Model promises that if action A **happens-before** B, then B sees A's effects. The main rules:

            | Rule | Edge |
            |---|---|
            | Program order | each action before the next one in the same thread |
            | Monitor | unlock of M before every later lock of M |
            | Volatile | write of v before every later read of v |
            | Thread start | `t.start()` before anything in `t` |
            | Thread end | everything in `t` before another thread's `t.join()` returns |
            | Transitivity | A hb B and B hb C gives A hb C |

            Writes to plain fields made before a volatile write become visible to a thread that reads that volatile and sees the new value. That "piggybacking" is how safe publication works.

            ### Double-checked locking
            ```java
            private static volatile Config instance;
            static Config get() {
                Config c = instance;
                if (c == null) {
                    synchronized (Config.class) {
                        c = instance;
                        if (c == null) instance = c = new Config();
                    }
                }
                return c;
            }
            ```

            Without `volatile`, the write of the reference can be reordered before the constructor's field writes, so another thread may see a non-null but half-built `Config`. In practice, prefer the holder-class idiom or an `enum` (covered in the classic-problems topic).

            ### wait and notify
            `wait()` releases the monitor and sleeps until notified; it re-acquires the monitor before returning. Rules:
            - Call `wait`/`notify` only while holding that object's monitor, or you get `IllegalMonitorStateException`.
            - Always wait in a loop: `while (!ready) lock.wait();`. Threads can wake **spuriously**, or another thread can consume the condition first.
            - Prefer `notifyAll()`: `notify()` wakes one arbitrary waiter, which may be the wrong kind.

            These are low-level and easy to get wrong. `BlockingQueue`, `CountDownLatch`, `Semaphore` and `CompletableFuture` cover nearly every real use.

            Use it when: a small piece of shared mutable state needs protecting. For anything bigger, reach for `java.util.concurrent`.
        """),
        interview=[
            card("Does `volatile` make `count++` thread-safe?",
                 "No. `volatile` guarantees visibility and ordering, but `count++` is three steps (read, add, write), so two threads can still interleave and lose an update. Use `synchronized`, `AtomicInteger.incrementAndGet()` or `LongAdder`.",
                 twists=["Which is NOT guaranteed by volatile: visibility, ordering, atomicity of `x++`, atomic 64-bit writes?", "When is a volatile field enough on its own?"], trap=True),
            card("What does `synchronized` on an instance method lock, and on a static method?",
                 "An instance method locks `this`; a static method locks the `Class` object (`Wallet.class`). They are different locks, so a static and an instance synchronized method can run at the same time.",
                 twists=["Two threads call `a.inc()` and `b.inc()` on different objects of the same class. Do they block each other?"]),
            card("Explain happens-before.",
                 "It is the JMM's visibility promise: if A happens-before B, B sees A's writes. Edges come from program order, unlocking then locking the same monitor, a volatile write then a read of it, `Thread.start`, `Thread.join`, and transitivity.",
                 twists=["A worker sets a plain field, then the main thread calls `join()` and reads it. Is the read guaranteed to see the write? Why?"]),
            card("Why does double-checked locking need `volatile`?",
                 "Creating an object is allocate, initialise fields, assign reference, and the last two can be reordered. Without volatile, another thread can see the reference before the fields are written. A volatile write forbids that reordering and publishes the object safely.",
                 twists=["What simpler idiom gives a lazy, thread-safe singleton with no volatile and no lock in your code?"]),
            card("Why must `wait()` be called in a loop?",
                 "Because of spurious wakeups and because another thread may change the condition between the notify and this thread re-acquiring the lock. The loop re-checks the condition after every wake-up.",
                 twists=["What exception do you get calling `wait()` without holding the lock?", "notify vs notifyAll: when can notify cause a hang?"], trap=True),
            card("Is `synchronized` reentrant? Why does it matter?",
                 "Yes. A thread holding a monitor can acquire it again, and the lock counts holds. Without reentrancy, a synchronized method calling another synchronized method on the same object, or an overriding method calling `super`, would deadlock with itself.",
                 twists=["What happens to the lock if a synchronized block throws an exception?"]),
        ],
        checks=[
            predict("""
                import java.util.*;

                public class Main {
                    static int count = 0;
                    static synchronized void inc() { count++; }

                    public static void main(String[] args) throws Exception {
                        Runnable r = () -> { for (int i = 0; i < 10_000; i++) inc(); };
                        Thread a = new Thread(r), b = new Thread(r);
                        a.start(); b.start();
                        a.join(); b.join();
                        System.out.println(count);
                    }
                }
                """, ["20000", "10000", "A value below 20000 that varies", "Error: IllegalMonitorStateException"], 0,
                    "inc() is a static synchronized method, so both threads take the same lock on Main.class. No increment is lost, and join() makes the final value visible."),
            predict("""
                Object lock = new Object();
                lock.wait();
                """, ["Error: IllegalMonitorStateException", "Error: InterruptedException", "Error: CompileError", ""], 0,
                    "wait() needs the caller to hold the object's monitor. Without a synchronized (lock) block it throws IllegalMonitorStateException at once."),
            predict("""
                public class Main {
                    synchronized void outer() { System.out.println("outer"); inner(); }
                    synchronized void inner() { System.out.println("inner"); }

                    public static void main(String[] args) {
                        new Main().outer();
                    }
                }
                """, ["outer\ninner", "outer", "Error: IllegalMonitorStateException", "It hangs (deadlock)"], 0,
                    "Intrinsic locks are reentrant. The thread already holds the lock on this, so inner() enters at once."),
            predict("""
                public class Main {
                    static final Object lock = new Object();
                    static boolean ready = false;
                    static int fare = 0;

                    public static void main(String[] args) throws Exception {
                        Thread waiter = new Thread(() -> {
                            synchronized (lock) {
                                while (!ready) {
                                    try { lock.wait(); } catch (InterruptedException e) { return; }
                                }
                                System.out.println("fare " + fare);
                            }
                        });
                        waiter.start();
                        synchronized (lock) {
                            fare = 1250;
                            ready = true;
                            lock.notifyAll();
                        }
                        waiter.join();
                    }
                }
                """, ["fare 1250", "fare 0", "It hangs if notifyAll runs before wait", "Error: IllegalMonitorStateException"], 0,
                    "The while loop checks ready first. If the notify came earlier, the waiter never waits; if later, it wakes. Both writes happen under the lock, so the waiter sees 1250."),
            concept("A field is declared `volatile long total;` and four threads run `total += amount;`. What is guaranteed?",
                    ["Each read sees the latest write, but concurrent += can still lose updates", "No updates are lost",
                     "Reads may see a torn half-written long", "Nothing: volatile only works on booleans"], 0,
                    "volatile gives visibility and atomic 64-bit reads and writes, but += is a read then a write, so two threads can interleave."),
            concept("Thread T writes `data = 42;` then `ready = true;` where only `ready` is volatile. Thread U reads `ready == true`, then reads `data`. What does U see?",
                    ["42, because the volatile write/read creates a happens-before edge covering the earlier write", "0 or 42, it's a race",
                     "Always 0, data is not volatile", "It doesn't compile"], 0,
                    "Program order puts data = 42 before the volatile write; the volatile write happens-before U's read that sees true. By transitivity U sees 42."),
            review("An AI wrote this lazy singleton. What's wrong?", """
                class Registry {
                    private static Registry instance;
                    static Registry get() {
                        if (instance == null) {
                            synchronized (Registry.class) {
                                if (instance == null) instance = new Registry();
                            }
                        }
                        return instance;
                    }
                }
                """, ["Line 2: instance must be volatile, or a thread can see a half-built object",
                      "Line 5: should lock on this", "Line 6: the second null check is redundant", "Nothing is wrong"], 0,
                   "The first unsynchronized read can see the reference before the constructor's writes are visible. volatile on the field fixes it; a holder class is simpler."),
            review("An AI wrote this to protect a seat counter. Why are bookings still lost?", """
                class Show {
                    private int seatsLeft = 100;
                    boolean book() {
                        synchronized (new Object()) {
                            if (seatsLeft == 0) return false;
                            seatsLeft--;
                            return true;
                        }
                    }
                }
                """, ["Line 4: each call locks a brand-new object, so nothing is excluded",
                      "Line 5: the check must be outside the lock", "Line 2: seatsLeft must be static", "Nothing is wrong"], 0,
                   "A lock only works if every thread uses the same object. Lock on a shared private final field or make the method synchronized."),
            review("An AI wrote this consumer. What's the bug?", """
                synchronized (queue) {
                    if (queue.isEmpty()) {
                        queue.wait();
                    }
                    return queue.remove();
                }
                """, ["Line 2: must be `while`; after a spurious or stolen wake-up the queue can still be empty",
                      "Line 3: wait() should be notify()", "Line 1: you can't synchronize on a collection", "Nothing is wrong"], 0,
                   "Re-check the condition after waking. With two consumers, one can take the item before the other re-acquires the lock."),
            scenario("A batch job checks `while (!shutdownRequested) { processNext(); }`. An admin endpoint sets `shutdownRequested = true`, but the loop keeps running in production. It stops fine in the debugger. What is the likely fix?",
                     ["Declare shutdownRequested volatile (or use an AtomicBoolean)", "Call System.gc() in the loop",
                      "Make processNext() faster", "Set the thread priority to MAX"], 0,
                     "Without a happens-before edge, the JIT can hoist the read out of the loop. volatile forces a fresh read each time."),
            fill("Fill in the blank so it prints `ok`.", """
                Object lock = new Object();
                synchronized (____) {
                    lock.notifyAll();
                }
                System.out.println("ok");
                """, ["lock", "new Object()", "this"], 0,
                 "notifyAll needs the monitor of the same object. Locking a different object throws IllegalMonitorStateException, and `this` doesn't exist in a static main.", expect="ok"),
            order("Put the lines in order so a worker and main each add to the shared total under one lock, and it prints `150`.", [
                "int[] paid = {0};",
                "Thread t = new Thread(() -> { synchronized (paid) { paid[0] += 100; } });",
                "t.start();",
                "synchronized (paid) { paid[0] += 50; }",
                "t.join();",
                "System.out.println(paid[0]);",
            ], "Declare the shared array, start the worker, add from main under the same lock, then join before reading so the worker's write is visible.", expect="150"),
        ],
        hook=hook(
            "A synchronized block is the single key to a railway station washroom: whoever holds it is alone inside. volatile is the departure board: everyone sees the latest platform number, but it can't stop two people grabbing the same seat.",
            "synchronized = one at a time plus visibility; volatile = visibility only.",
        ),
        docs="https://docs.oracle.com/javase/specs/jls/se21/html/jls-17.html",
    ),
    topic(
        "java-conc-locks", "Locks, atomics and concurrent collections", "interview", 3, 6, 34,
        covers=[
            "ReentrantLock: lock/unlock in finally, tryLock (with timeout), lockInterruptibly, fairness, Condition",
            "ReadWriteLock (many readers or one writer, no upgrade) and StampedLock optimistic reads",
            "AtomicInteger, compare-and-set, the ABA problem, and LongAdder for hot counters",
            "ConcurrentHashMap internals: CAS into empty bins, per-bin locking, no global lock, no nulls, atomic compute/merge",
            "CopyOnWriteArrayList: copy on every write, snapshot iterators, for read-mostly lists",
            "BlockingQueue types and the producer-consumer pattern (put/take, offer/poll, add)",
        ],
        brief=md("""
            - `ReentrantLock` does what `synchronized` does plus `tryLock()`, timeouts, interruptible waits, fairness and several `Condition`s. Always `unlock()` in `finally`.
            - `ReentrantReadWriteLock`: many readers or one writer. You can't upgrade a read lock to a write lock.
            - `StampedLock` adds **optimistic reads**: read without locking, then `validate(stamp)`.
            - `AtomicInteger.compareAndSet(expected, new)` is a lock-free CAS. `LongAdder` beats it for counters hit by many threads.
            - `ConcurrentHashMap`: CAS into empty bins, locks only one bin on collision, lock-free reads, no `null` keys or values. Use `merge`/`compute` for atomic updates.
            - `CopyOnWriteArrayList`: every write copies the array; iterators never throw `ConcurrentModificationException`.
            - `BlockingQueue`: `put`/`take` block, `offer`/`poll` don't, `add` throws when full.
            - **Trap:** `if (!map.containsKey(k)) map.put(k, v)` on a ConcurrentHashMap is still a race. Use `putIfAbsent` or `computeIfAbsent`.
        """),
        deep=md("""
            ### ReentrantLock
            ```java
            private final ReentrantLock lock = new ReentrantLock();
            void transfer(long paise) {
                lock.lock();
                try {
                    debit(paise); credit(paise);
                } finally {
                    lock.unlock();                 // always, even on exception
                }
            }
            ```
            What it adds over `synchronized`:
            - `tryLock()` returns `false` instead of waiting; `tryLock(50, MILLISECONDS)` waits a bounded time. Both help avoid deadlock.
            - `lockInterruptibly()` lets a waiting thread be cancelled.
            - `new ReentrantLock(true)` is **fair**: the longest waiter goes next. Fairness prevents starvation but costs throughput. (Untimed `tryLock()` ignores fairness.)
            - `lock.newCondition()` gives separate wait sets, e.g. `notFull` and `notEmpty`, with `await()`/`signal()`.

            Forgetting `unlock()` leaves the lock held forever; `synchronized` can't make that mistake. Use `ReentrantLock` only when you need one of its extras.

            ### Read-write and stamped locks
            `ReentrantReadWriteLock` lets any number of readers in together, or one writer alone. It suits caches that are read far more than written. A thread holding the read lock that asks for the write lock deadlocks: the writer waits for all readers, including itself. Downgrading (take read while holding write, then release write) is allowed.

            `StampedLock` (not reentrant, no conditions) adds optimistic reading:
            ```java
            long st = sl.tryOptimisticRead();
            double x = this.x, y = this.y;          // read without locking
            if (!sl.validate(st)) {                 // a writer came in: retry under a real lock
                st = sl.readLock();
                try { x = this.x; y = this.y; } finally { sl.unlockRead(st); }
            }
            ```

            ### Atomics and CAS
            `compareAndSet(expected, update)` is one CPU instruction (`CMPXCHG` on x86): "if the value is still what I saw, replace it". Atomics build on it with a retry loop:
            ```java
            AtomicInteger seats = new AtomicInteger(5);
            seats.updateAndGet(s -> s > 0 ? s - 1 : s);   // retries until its CAS wins
            ```
            The function may run more than once, so keep it free of side effects. **ABA**: a value goes A to B and back to A, and a CAS can't tell. `AtomicStampedReference` pairs the value with a version number.

            Under heavy contention every thread fights over one memory location. `LongAdder` spreads increments over per-thread cells and adds them in `sum()`. It is faster for metrics counters, but `sum()` is not an atomic snapshot and there is no `compareAndSet`.

            ### ConcurrentHashMap inside (Java 8+)
            The map is an array of bins.
            - Inserting into an **empty bin** is a CAS, no lock.
            - On collision, the thread `synchronized`s on that bin's first node only. Other bins stay free.
            - Reads take no lock; they read volatile fields.
            - A bin that grows past 8 nodes becomes a red-black tree (once the table has at least 64 bins).
            - Resizing is done cooperatively: threads that arrive help move bins.
            - `size()` uses LongAdder-style counter cells, so it is an estimate while writers are active.

            Java 7 used 16 lock "segments" instead; interviewers still ask about them. Other rules: `null` keys and values throw `NullPointerException` (a `null` from `get` must mean "absent"), iterators are weakly consistent and never throw `ConcurrentModificationException`, and `compute`, `computeIfAbsent` and `merge` are atomic per key. `map.put(k, map.get(k) + 1)` is not.

            ### CopyOnWriteArrayList
            Each `add` or `set` copies the whole array, so writes cost O(n). Readers and iterators work on the array as it was when they started, with no locks and no `ConcurrentModificationException`. Ideal for listener lists and config read thousands of times per write; terrible for a list that changes often.

            ### BlockingQueue and producer-consumer
            | Call | Full/empty queue |
            |---|---|
            | `put` / `take` | blocks |
            | `offer` / `poll` | returns `false` / `null` (or waits a timeout) |
            | `add` / `remove` | throws |

            `ArrayBlockingQueue` is bounded; `LinkedBlockingQueue` is unbounded by default (`Integer.MAX_VALUE`), so give it a capacity or a slow consumer becomes an OutOfMemoryError. `SynchronousQueue` hands off directly with no storage. A bounded queue gives **back-pressure**: fast producers block instead of flooding memory. A "poison pill" value tells consumers to stop.

            Use it when: `synchronized` isn't enough. Reach for a concurrent collection first, an atomic second, and an explicit lock last.
        """),
        interview=[
            card("When would you use `ReentrantLock` over `synchronized`?",
                 "When you need `tryLock` or a timeout (to avoid deadlock), interruptible lock waits, fairness, or more than one condition queue. Otherwise `synchronized` is simpler and can't leak a held lock.",
                 twists=["What is the danger with ReentrantLock that synchronized doesn't have?"]),
            card("How does `ConcurrentHashMap` achieve thread safety without a global lock?",
                 "In Java 8+, empty bins are filled with CAS, collisions lock only the first node of that bin, and reads use volatile reads with no lock. Resizing is shared among threads. Java 7 used 16 segment locks instead.",
                 twists=["Why can't ConcurrentHashMap store null values?", "Is `map.put(k, map.get(k) + 1)` atomic on a ConcurrentHashMap?"], trap=True),
            card("What is compare-and-set and what is the ABA problem?",
                 "CAS atomically replaces a value only if it still equals the expected value, the base of lock-free code. ABA: the value changes from A to B and back to A, so the CAS succeeds even though the state changed underneath. A version stamp (`AtomicStampedReference`) fixes it.",
                 twists=["Why must the function passed to `updateAndGet` be side-effect free?"]),
            card("AtomicLong vs LongAdder?",
                 "AtomicLong keeps one value, so under heavy contention threads keep retrying CAS on the same cache line. LongAdder spreads updates over cells and sums them on read: much faster for hot counters, but `sum()` isn't an atomic snapshot and there's no CAS.",
                 twists=["Which would you use for a request counter on a busy API, and which for an ID generator?"]),
            card("When is CopyOnWriteArrayList a good choice?",
                 "When reads and iterations vastly outnumber writes, like a list of event listeners. Writes copy the whole array (O(n)), but iteration needs no locking and never throws ConcurrentModificationException.",
                 twists=["Does an iterator over a CopyOnWriteArrayList see elements added after it was created?"]),
            card("Can you upgrade a read lock to a write lock in ReentrantReadWriteLock?",
                 "No. The write lock waits until all read locks are released, including the one the thread holds, so it deadlocks. You can downgrade: acquire the read lock while holding the write lock, then release the write lock.",
                 twists=["What does StampedLock's optimistic read give you that a read lock doesn't?"], trap=True),
        ],
        checks=[
            predict("""
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) {
                        AtomicInteger a = new AtomicInteger(5);
                        boolean first = a.compareAndSet(5, 7);
                        boolean second = a.compareAndSet(5, 9);
                        System.out.println(first + " " + second + " " + a.get());
                    }
                }
                """, ["true false 7", "true true 9", "false false 5", "true false 9"], 0,
                    "The first CAS sees 5 and sets 7. The second expects 5 but finds 7, so it fails and changes nothing."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        ConcurrentHashMap<String, Integer> m = new ConcurrentHashMap<>();
                        m.put("upi", 1);
                        System.out.println(m.get("upi"));
                        m.put("card", null);
                    }
                }
                """, ["1\nError: NullPointerException", "1", "1\nnull", "Error: CompileError"], 0,
                    "ConcurrentHashMap rejects null keys and values at runtime, so a null from get() can only mean absent."),
            predict("""
                import java.util.*;
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        List<Integer> list = new CopyOnWriteArrayList<>(List.of(1, 2));
                        for (int x : list) list.add(x * 10);
                        System.out.println(list);
                    }
                }
                """, ["[1, 2, 10, 20]", "Error: ConcurrentModificationException", "[1, 2, 10, 20, 100, 200]", "[1, 2]"], 0,
                    "The loop iterates over the snapshot taken when it began, so it sees only 1 and 2. An ArrayList would throw ConcurrentModificationException."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        BlockingQueue<Integer> q = new ArrayBlockingQueue<>(2);
                        System.out.println(q.offer(1) + " " + q.offer(2) + " " + q.offer(3));
                        q.add(4);
                    }
                }
                """, ["true true false\nError: IllegalStateException", "true true false", "true true true", "true true false\nError: InterruptedException"], 0,
                    "offer returns false when the queue is full; add throws IllegalStateException (\"Queue full\"). put would block instead."),
            predict("""
                import java.util.concurrent.locks.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        ReentrantLock lock = new ReentrantLock();
                        lock.lock();
                        try {
                            Thread t = new Thread(() -> System.out.println("got it: " + lock.tryLock()));
                            t.start();
                            t.join();
                        } finally {
                            lock.unlock();
                        }
                    }
                }
                """, ["got it: false", "got it: true", "It hangs", "Error: IllegalMonitorStateException"], 0,
                    "main holds the lock until after join(), so the other thread's tryLock() fails at once and returns false instead of waiting."),
            concept("Two threads call `get` on a ConcurrentHashMap while a third calls `put` on a different key. What happens?",
                    ["The gets don't lock at all and the put locks at most one bin, so all three proceed in parallel", "The put locks the whole map, so the gets wait",
                     "The gets lock their bins, so the put waits", "It throws ConcurrentModificationException"], 0,
                    "Reads are lock-free volatile reads. A write CASes into an empty bin or synchronizes on just one bin's head node."),
            concept("A thread holds the read lock of a ReentrantReadWriteLock and calls `writeLock().lock()`. What happens?",
                    ["It blocks forever: the writer waits for every reader, including itself", "The read lock is upgraded",
                     "It throws IllegalMonitorStateException", "It gets the write lock because locks are reentrant"], 0,
                    "Read-to-write upgrade isn't supported. Release the read lock first, then take the write lock and re-check the state."),
            review("An AI wrote this cache lookup on a ConcurrentHashMap. What's wrong?", """
                Price get(String sku) {
                    if (!cache.containsKey(sku)) {
                        cache.put(sku, fetchFromDb(sku));
                    }
                    return cache.get(sku);
                }
                """, ["Lines 2-3: check-then-act race; two threads can both fetch. Use computeIfAbsent",
                      "Line 5: get() on ConcurrentHashMap needs a lock", "Line 3: put() is not thread-safe", "Nothing is wrong; the map is thread-safe"], 0,
                   "Each call is atomic, but the pair isn't. computeIfAbsent runs the loader at most once per key."),
            review("An AI wrote this transfer with a ReentrantLock. What's the risk?", """
                void transfer(Account a, Account b, long paise) {
                    lock.lock();
                    a.debit(paise);
                    b.credit(paise);
                    lock.unlock();
                }
                """, ["If debit or credit throws, unlock() never runs and every later caller blocks forever",
                      "Line 2: lock() should be tryLock()", "ReentrantLock can't protect two objects", "Nothing is wrong"], 0,
                   "Put the work in try and unlock() in finally. synchronized releases on exceptions automatically; explicit locks don't."),
            scenario("Your payment gateway counts requests per second in one counter that 200 threads bump. Profiling shows threads spinning in `AtomicLong.incrementAndGet`. What do you change?",
                     ["Switch to LongAdder and read it with sum() once a second", "Wrap the AtomicLong in synchronized",
                      "Make the counter volatile long", "Use a CopyOnWriteArrayList of counts"], 0,
                     "LongAdder spreads increments over cells, removing the CAS contention. A small inaccuracy in a live sum is fine for metrics."),
            fill("Fill in the blank so the order count for `upi` becomes 2 atomically.", """
                Map<String, Integer> counts = new java.util.concurrent.ConcurrentHashMap<>();
                for (int i = 0; i < 2; i++) counts.____("upi", 1, Integer::sum);
                System.out.println(counts.get("upi"));
                """,
                 ["merge", "compute", "put"], 0,
                 "merge(key, value, fn) inserts the value if absent, else combines with fn, atomically per key. compute takes a BiFunction of (key, old) and put takes two arguments.", expect="2"),
            order("Put the lines in order: a producer puts 1, 2, 3 and a -1 poison pill into a bounded queue, and main sums until the pill. It prints `6`.", [
                "var q = new java.util.concurrent.ArrayBlockingQueue<Integer>(2);",
                "Thread producer = new Thread(() -> { try { for (int i = 1; i <= 3; i++) q.put(i); q.put(-1); } catch (InterruptedException e) { } });",
                "producer.start();",
                "int sum = 0;",
                "for (int x = q.take(); x != -1; x = q.take()) sum += x;",
                "producer.join();",
                "System.out.println(sum);",
            ], "Create the queue, start the producer, then take until the poison pill. The capacity of 2 makes the producer block until main catches up.", expect="6"),
        ],
        hook=hook(
            "ConcurrentHashMap is a post office with a locker per pin code: two clerks only queue if they need the same locker. A Hashtable is a post office with one clerk for every customer.",
            "Lock the smallest thing for the shortest time, and prefer a ready-made concurrent tool.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/package-summary.html",
    ),
    topic(
        "java-conc-executors", "Executors, futures and CompletableFuture", "interview", 3, 6, 34,
        covers=[
            "Why thread pools: reuse threads, bound concurrency, queue work, separate submitting from running",
            "ExecutorService types (fixed, cached, single, scheduled, work-stealing, virtual), ThreadPoolExecutor settings and rejection, shutdown vs shutdownNow vs close",
            "Future and its blocking get: ExecutionException, timeouts, cancel; execute vs submit",
            "CompletableFuture chaining: supplyAsync, thenApply, thenCompose, thenCombine, allOf, exceptionally, join vs get",
            "ForkJoinPool, RecursiveTask and work stealing; the common pool behind parallel streams",
            "Sizing a pool: about the core count for CPU work, cores x (1 + wait/compute) for I/O work",
        ],
        brief=md("""
            - Creating a thread per task is slow and unbounded. A **pool** reuses a fixed set of threads and queues the rest.
            - `Executors.newFixedThreadPool(n)`, `newCachedThreadPool()`, `newSingleThreadExecutor()`, `newScheduledThreadPool(n)`, `newVirtualThreadPerTaskExecutor()` (Java 21).
            - `shutdown()` stops new work and lets queued tasks finish; `shutdownNow()` interrupts and returns unstarted tasks. Since Java 19, `try (var ex = ...)` calls `close()`, which waits.
            - `submit` returns a `Future`; `get()` blocks and wraps failures in `ExecutionException`.
            - `CompletableFuture`: `thenApply` maps a value, `thenCompose` chains another async call, `allOf` waits for many, `exceptionally` recovers.
            - `ForkJoinPool` splits work and idle threads **steal** tasks; parallel streams use its common pool.
            - Pool size: about the core count for CPU work; much bigger for I/O work.
            - **Trap:** forgetting `shutdown()` keeps the JVM alive, because pool threads are non-daemon.
        """),
        deep=md("""
            ### Why pools
            A platform thread costs about 1 MB of stack and a system call to create. Spawning one per request falls over under load. An **executor** separates *what* to run from *how*: you submit tasks, it decides which thread runs them, and its queue absorbs bursts.

            ### The executor zoo
            | Factory | Threads | Queue | Danger |
            |---|---|---|---|
            | `newFixedThreadPool(n)` | n | unbounded | queue grows until OOM |
            | `newCachedThreadPool()` | unbounded, idle ones die after 60 s | direct hand-off | thousands of threads under load |
            | `newSingleThreadExecutor()` | 1 | unbounded | ordered, but one slow task blocks all |
            | `newScheduledThreadPool(n)` | n | delay queue | periodic jobs |
            | `newWorkStealingPool()` | ForkJoinPool | per-thread deques | |
            | `newVirtualThreadPerTaskExecutor()` | one virtual thread per task | none | (Java 21) |

            In production, build a `ThreadPoolExecutor` yourself so every limit is visible:
            ```java
            var pool = new ThreadPoolExecutor(
                8, 32, 60, TimeUnit.SECONDS,            // core, max, idle keep-alive
                new ArrayBlockingQueue<>(1_000),        // bounded queue
                Thread.ofPlatform().name("pay-", 0).factory(),
                new ThreadPoolExecutor.CallerRunsPolicy());
            ```
            A new task goes to a core thread, then the queue, and only when the **queue is full** does the pool grow towards max. When max threads are busy and the queue is full, the **rejection policy** runs: `AbortPolicy` (default) throws `RejectedExecutionException`, `CallerRunsPolicy` runs the task on the submitter (natural back-pressure), and the two discard policies drop work.

            **Shutting down**: `shutdown()` refuses new tasks and finishes queued ones; `awaitTermination` waits; `shutdownNow()` interrupts running tasks and returns the queued ones. Pool threads are non-daemon, so a pool never shut down keeps the JVM alive.

            ### Future
            ```java
            Future<Integer> f = pool.submit(() -> fetchFare("NDLS", "BCT"));
            int fare = f.get(2, TimeUnit.SECONDS);   // blocks; TimeoutException if slow
            ```
            `get()` blocks the caller. If the task threw, `get` throws `ExecutionException` with the real exception as its cause. `cancel(true)` interrupts the task if running. With `execute(runnable)` an exception goes to the thread's uncaught handler instead; with `submit` it hides in the Future until someone calls `get`.

            ### CompletableFuture
            A `CompletableFuture` is a Future you can attach callbacks to, so nothing blocks until you choose.
            ```java
            CompletableFuture<User> user   = CompletableFuture.supplyAsync(() -> loadUser(id), io);
            CompletableFuture<Cart> cart   = user.thenCompose(u -> loadCartAsync(u));       // async -> async
            CompletableFuture<Long> total  = cart.thenApply(Cart::totalPaise);              // value -> value
            CompletableFuture<Long> payable = total.thenCombine(couponAsync(id), (t, c) -> t - c)
                                                   .exceptionally(ex -> -1L);
            ```
            - `thenApply` is `map`; `thenCompose` is `flatMap`. Using `thenApply` with a function that returns a future gives `CompletableFuture<CompletableFuture<T>>`.
            - `thenCombine` joins two independent futures. `allOf(a, b, c)` returns `CompletableFuture<Void>` that completes when all do; read each result with `join()` afterwards. `anyOf` takes the first.
            - `exceptionally`, `handle` and `whenComplete` deal with failure. A failure skips the `thenApply` stages after it.
            - `join()` throws unchecked `CompletionException`; `get()` throws checked `ExecutionException`.
            - `orTimeout` and `completeOnTimeout` (Java 9) add deadlines.
            - Without an executor argument, `*Async` methods use `ForkJoinPool.commonPool()`. Pass your own pool for blocking I/O so you don't starve parallel streams.

            ### ForkJoinPool and work stealing
            Each worker has a double-ended queue. It pushes and pops its own subtasks at one end (LIFO, cache-friendly); an idle worker steals from the other end of someone else's deque. `RecursiveTask` splits until the piece is small, `fork()`s one half and computes the other:
            ```java
            protected Long compute() {
                if (hi - lo <= 10_000) return sumDirect();
                var left = new Sum(a, lo, mid); left.fork();
                return new Sum(a, mid, hi).compute() + left.join();
            }
            ```
            The common pool has `availableProcessors() - 1` threads and is shared by parallel streams and async `CompletableFuture` stages. Blocking inside it stalls everyone.

            ### Sizing
            - **CPU-bound** (image resize, hashing): threads ≈ cores (maybe +1). More only adds context switches.
            - **I/O-bound** (DB, HTTP): threads ≈ cores × (1 + wait time / compute time). 8 cores, 90 ms waiting per 10 ms computing gives about 80 threads.
            - Then measure; the database's connection limit is often the real cap. For mostly-waiting work, Java 21's virtual threads remove the sizing question.

            Use it when: you have many independent tasks. Choose CompletableFuture to compose async steps, ForkJoin to split one big computation.
        """),
        interview=[
            card("What is the difference between `shutdown()` and `shutdownNow()`?",
                 "`shutdown()` stops accepting tasks and lets queued and running ones finish. `shutdownNow()` also interrupts running tasks and returns the list of tasks that never started. Neither waits; call `awaitTermination` (or `close()` in Java 19+) to wait.",
                 twists=["Your main method finishes but the JVM doesn't exit. Which line did you forget?"]),
            card("Explain `thenApply` vs `thenCompose`.",
                 "`thenApply` transforms the result with a plain function (map). `thenCompose` takes a function that returns another CompletableFuture and flattens it (flatMap). Using `thenApply` there leaves you with a nested `CompletableFuture<CompletableFuture<T>>`.",
                 twists=["Which one would you use to call an async `fetchOrders(user)` after an async `fetchUser(id)`?"]),
            card("When does a ThreadPoolExecutor create threads beyond its core size?",
                 "Only when the queue is full. Tasks go to core threads first, then the queue, then extra threads up to max. With an unbounded queue (as in `newFixedThreadPool`) the pool never grows past core.",
                 twists=["Core 2, max 10, unbounded LinkedBlockingQueue: how many threads run under heavy load?", "What happens when max threads are busy and the queue is full?"], trap=True),
            card("What happens to an exception thrown inside a task submitted with `submit()`?",
                 "It is caught and stored in the Future. Nothing is printed; it surfaces only when `get()` throws `ExecutionException` with the original as its cause. With `execute()`, it reaches the thread's uncaught exception handler instead.",
                 twists=["A scheduled job silently stopped running after its first failure. Why?"], trap=True),
            card("How do you size a thread pool?",
                 "For CPU-bound work, about the number of cores. For I/O-bound work, cores × (1 + wait/compute), then load-test, and respect downstream limits like the DB connection pool. For I/O-heavy code on Java 21, virtual threads often remove the need.",
                 twists=["Why can a pool of 200 threads be slower than 8 for image processing?"]),
            card("How does work stealing in ForkJoinPool work?",
                 "Each worker has its own deque of tasks and works LIFO at its own end. An idle worker steals from the opposite end of another worker's deque, which tends to take the biggest unsplit chunks and keeps all cores busy with little contention.",
                 twists=["Why is calling a blocking HTTP client inside a parallel stream a bad idea?"]),
        ],
        checks=[
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        ExecutorService ex = Executors.newFixedThreadPool(2);
                        Future<Integer> f = ex.submit(() -> 10 / 0);
                        try {
                            f.get();
                        } catch (ExecutionException e) {
                            System.out.println("wrapped " + e.getCause().getClass().getSimpleName());
                        }
                        ex.shutdown();
                    }
                }
                """, ["wrapped ArithmeticException", "Error: ArithmeticException", "wrapped ExecutionException", "0"], 0,
                    "The task's exception is stored in the Future. get() rethrows it wrapped in ExecutionException; getCause() is the original."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        var a = CompletableFuture.supplyAsync(() -> 10);
                        var b = CompletableFuture.supplyAsync(() -> 20);
                        var c = CompletableFuture.supplyAsync(() -> 30);
                        CompletableFuture<Void> all = CompletableFuture.allOf(a, b, c);
                        all.join();
                        System.out.println(a.join() + b.join() + c.join());
                    }
                }
                """, ["60", "102030", "null", "Error: CompileError"], 0,
                    "allOf returns CompletableFuture<Void>, so read each result with join() after it completes. The three Integers are added before printing."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        int v = CompletableFuture.supplyAsync(() -> Integer.parseInt("12a"))
                            .thenApply(x -> x * 2)
                            .exceptionally(e -> -1)
                            .join();
                        System.out.println(v);
                    }
                }
                """, ["-1", "Error: NumberFormatException", "24", "-2"], 0,
                    "parseInt fails, so thenApply is skipped and exceptionally supplies -1. join() then returns normally."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        CompletableFuture<Integer> f = CompletableFuture.supplyAsync(() -> 1 / 0);
                        f.join();
                    }
                }
                """, ["Error: CompletionException", "Error: ArithmeticException", "Error: ExecutionException", ""], 0,
                    "join() throws the unchecked CompletionException wrapping the ArithmeticException. get() would throw ExecutionException."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        try (ExecutorService ex = Executors.newFixedThreadPool(2)) {
                            ex.submit(() -> System.out.println("report built"));
                        }
                        System.out.println("after");
                    }
                }
                """, ["report built\nafter", "after\nreport built", "after", "Error: CompileError"], 0,
                    "Since Java 19, ExecutorService is AutoCloseable. close() shuts the pool down and waits for submitted tasks, so the task prints first."),
            concept("A service on 8 cores spends about 90 ms waiting on a database and 10 ms computing per request. Roughly how big should a platform-thread pool be?",
                    ["About 80", "8", "9", "10,000"], 0,
                    "cores × (1 + wait/compute) = 8 × (1 + 9) = 80. Then load-test and respect the DB's own connection limit."),
            concept("`fetchUser(id)` returns `CompletableFuture<User>` and `fetchOrders(user)` returns `CompletableFuture<List<Order>>`. Which call gives `CompletableFuture<List<Order>>`?",
                    ["fetchUser(id).thenCompose(u -> fetchOrders(u))", "fetchUser(id).thenApply(u -> fetchOrders(u))",
                     "fetchUser(id).thenAccept(u -> fetchOrders(u))", "fetchUser(id).allOf(fetchOrders)"], 0,
                    "thenCompose flattens the inner future. thenApply would give a nested future and thenAccept gives CompletableFuture<Void>."),
            review("An AI wrote this to fetch 50 prices in parallel. Why is it as slow as a plain loop?", """
                List<Integer> prices = new ArrayList<>();
                for (String sku : skus) {
                    prices.add(CompletableFuture.supplyAsync(() -> fetchPrice(sku)).join());
                }
                """, ["Line 3: join() right after each supplyAsync waits for it before starting the next",
                      "Line 1: ArrayList isn't thread-safe here", "Line 3: supplyAsync always runs on the caller", "Nothing is wrong"], 0,
                   "Start all futures first, collect them in a list, then join (or use allOf). Also pass an I/O executor rather than the common pool for blocking calls."),
            review("An AI wrote this handler for a web endpoint. What problem shows up after a few hours?", """
                @GetMapping("/report")
                String report() throws Exception {
                    ExecutorService ex = Executors.newFixedThreadPool(4);
                    Future<String> f = ex.submit(this::buildReport);
                    return f.get();
                }
                """, ["Line 3: a new pool per request is never shut down, so threads pile up until the JVM runs out",
                      "Line 5: get() can't be used in a controller", "Line 4: method references can't be submitted", "Nothing is wrong"], 0,
                   "Each request leaks 4 non-daemon threads. Create one shared executor as a bean, or call buildReport directly."),
            scenario("A ThreadPoolExecutor has core 4, max 50 and an unbounded LinkedBlockingQueue. Under a traffic spike, latency climbs and you see only 4 threads busy and 20,000 queued tasks. What's going on?",
                     ["Threads above core are created only when the queue is full; an unbounded queue is never full. Use a bounded queue", "The OS caps the JVM at 4 threads",
                      "The pool is deadlocked", "keepAlive is too short"], 0,
                     "With an unbounded queue, max is meaningless. Bound the queue and pick a rejection policy such as CallerRunsPolicy."),
            fill("Fill in the blank so it prints `order-7`.", """
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        CompletableFuture<String> r = CompletableFuture.supplyAsync(() -> 7)
                            .____(id -> CompletableFuture.supplyAsync(() -> "order-" + id));
                        System.out.println(r.join());
                    }
                }
                """, ["thenCompose", "thenApply", "thenAccept"], 0,
                 "The function returns a future, so thenCompose flattens it into CompletableFuture<String>. thenApply would make a nested future and thenAccept a CompletableFuture<Void>; neither compiles here.", expect="order-7"),
            order("Put the lines in order: submit a task, read its result, then shut the pool down and wait. It prints `42` then `true`.", [
                "var ex = java.util.concurrent.Executors.newFixedThreadPool(2);",
                "java.util.concurrent.Future<Integer> f = ex.submit(() -> 21 * 2);",
                "System.out.println(f.get());",
                "ex.shutdown();",
                "System.out.println(ex.awaitTermination(1, java.util.concurrent.TimeUnit.SECONDS));",
            ], "Submit returns a Future; get() blocks for 42. shutdown() then lets the pool finish, and awaitTermination returns true once it has.", expect="42\ntrue"),
        ],
        hook=hook(
            "A thread pool is a dabba service with a fixed team of delivery men: orders queue at the depot, and the team keeps cycling instead of hiring a new person for every tiffin. A CompletableFuture is the order tracking: when lunch is picked up, then delivered, then paid, each step triggers the next.",
            "Pool the workers, bound the queue, always shut it down.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/CompletableFuture.html",
    ),
    topic(
        "java-conc-virtual", "Virtual threads and structured concurrency (Java 21)", "interview", 3, 6, 32,
        covers=[
            "Platform vs virtual threads: carrier threads, mounting and unmounting, cheap creation, always daemon",
            "Thread-per-request again: blocking code that scales, newVirtualThreadPerTaskExecutor, never pool virtual threads",
            "Pinning with synchronized and native frames in Java 21 (synchronized fixed in Java 24) and how to detect it",
            "Structured concurrency (preview): StructuredTaskScope, subtasks that start and end together, failure cancels siblings",
            "Scoped values (preview in 21, final in 25) as an immutable, bounded replacement for ThreadLocal",
            "When virtual threads don't help: CPU-bound work, limited downstream resources, heavy ThreadLocals",
        ],
        brief=md("""
            - A **platform thread** wraps one OS thread (about 1 MB stack). A **virtual thread** is a JVM object scheduled onto a few **carrier** threads.
            - When a virtual thread blocks on I/O, `sleep` or a `java.util.concurrent` lock, it **unmounts** and the carrier runs another one. You can have millions.
            - Create with `Thread.ofVirtual().start(r)`, `Thread.startVirtualThread(r)` or `Executors.newVirtualThreadPerTaskExecutor()`. Never pool them.
            - Simple blocking thread-per-request code now scales like async code.
            - **Pinning**: in Java 21, blocking inside `synchronized` keeps the carrier busy. Java 24 fixed that for `synchronized`.
            - `StructuredTaskScope` (preview) runs subtasks as one unit; `ScopedValue` (final in Java 25) replaces many `ThreadLocal`s.
            - They add throughput for waiting work, not speed for CPU work.
            - **Trap:** virtual threads don't make a 20-connection database serve more queries. Limit access with a `Semaphore`.
        """),
        deep=md("""
            ### How they work
            A virtual thread is a `Thread` whose stack lives on the heap as a chain of small frames. The JVM runs it on a **carrier**: a platform thread from a ForkJoinPool with one thread per core by default. When the virtual thread calls a blocking operation that the JDK has made virtual-aware (socket reads, `Thread.sleep`, `BlockingQueue.take`, `ReentrantLock.lock`), the JVM copies its frames off the carrier (**unmounts**) and the carrier picks up another virtual thread. When the I/O completes, the thread is mounted again, maybe on a different carrier.

            | | Platform thread | Virtual thread |
            |---|---|---|
            | Backed by | one OS thread | a carrier while running |
            | Memory | ~1 MB reserved stack | a few hundred bytes to KBs, grows on heap |
            | Creation | expensive, so pool them | cheap, create one per task |
            | How many | thousands | millions |
            | Daemon | your choice | always |

            ```java
            try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
                for (int i = 0; i < 10_000; i++) {
                    int pnr = i;
                    ex.submit(() -> checkPnrStatus(pnr));   // each blocks on HTTP; fine
                }
            }   // close() waits for all
            ```
            10,000 platform threads would need gigabytes of stack; 10,000 virtual threads are routine.

            ### Thread-per-request is back
            Before Java 21, a server with 200 threads could hold 200 requests in flight, so teams moved to callbacks and reactive libraries to handle more. Little's law says in-flight requests = throughput × latency: 5,000 requests/s at 200 ms needs 1,000 concurrent requests. Virtual threads give each request its own thread again, written as plain blocking code that is easy to read, debug and profile. Spring Boot 3.2+ turns this on with `spring.threads.virtual.enabled=true`.

            Don't pool virtual threads. Pools exist because threads are expensive; virtual threads aren't. To cap concurrency, use a `Semaphore`.

            ### Pinning
            In Java 21 a virtual thread is **pinned** to its carrier while it runs inside a `synchronized` block or a native method. If it blocks there, the carrier blocks too. With only 8 carriers, 8 pinned threads stall the whole application.
            ```java
            synchronized (this) {
                httpClient.send(req, ofString());   // Java 21: pins the carrier
            }
            ```
            Fixes in Java 21: replace that `synchronized` with a `ReentrantLock`, or move the blocking call outside it. Detect it with the JFR event `jdk.VirtualThreadPinned`. **Java 24 (JEP 491)** lets virtual threads unmount inside `synchronized`, so that cause is gone; native and foreign calls still pin.

            ### Structured concurrency (preview)
            When a request fans out to three services, the subtasks should start together, end together and fail together. `StructuredTaskScope` (a preview API, so it needs `--enable-preview`) ties their lifetime to a block:
            ```java
            // Java 21 preview API
            try (var scope = new StructuredTaskScope.ShutdownOnFailure()) {
                Subtask<User> user   = scope.fork(() -> findUser(id));
                Subtask<Order> order = scope.fork(() -> lastOrder(id));
                scope.join().throwIfFailed();          // wait; rethrow first failure
                return new Summary(user.get(), order.get());
            }
            ```
            If `findUser` fails, the scope cancels `lastOrder`. No subtask outlives the block, and thread dumps show the parent-child tree. The API was redesigned in Java 25 (`StructuredTaskScope.open()` with `Joiner`s) and is still in preview there, so expect names to change.

            ### Scoped values
            `ThreadLocal` is mutable, lives as long as the thread, and is copied into child threads by `InheritableThreadLocal`. With a million virtual threads, per-thread caches in ThreadLocals waste memory. A `ScopedValue` is set for the duration of a call and is read-only inside it:
            ```java
            static final ScopedValue<String> TENANT = ScopedValue.newInstance();
            ScopedValue.where(TENANT, "acme").run(() -> handle());   // TENANT.get() is "acme" inside
            ```
            Preview in Java 21, final in Java 25 (JEP 506). Structured-concurrency subtasks inherit scoped values.

            ### When they don't help
            - **CPU-bound** work: there are still only as many carriers as cores. Use a sized pool or ForkJoin.
            - **A scarce downstream**: a DB pool of 20 connections stays at 20. More threads only queue for connections. Use a `Semaphore` or the pool's own limit.
            - **Code that's already non-blocking** (reactive, async): little gain.
            - **Heavy ThreadLocal caches**: one copy per thread times a million threads.
            - Hot code that blocks inside `synchronized` on Java 21 (pinning).

            Use it when: a service spends most of its time waiting on networks, databases or files.
        """),
        interview=[
            card("What is a virtual thread and how does it differ from a platform thread?",
                 "A virtual thread is a lightweight `Thread` managed by the JVM and run on a small pool of carrier threads. When it blocks, it unmounts so the carrier can run others. Platform threads map 1:1 to OS threads and are expensive, so you pool them; virtual threads are cheap enough to create one per task.",
                 twists=["Do virtual threads run your code faster?", "Why shouldn't you put virtual threads in a fixed-size pool?"], trap=True),
            card("What is pinning?",
                 "A virtual thread pinned to its carrier can't unmount when it blocks. In Java 21 that happens inside `synchronized` blocks and native methods, so blocking I/O there ties up a carrier. Replace the `synchronized` with `ReentrantLock` or upgrade to Java 24, which removed pinning for `synchronized`.",
                 twists=["How would you find pinning in a running Java 21 service?"]),
            card("Your service calls a DB whose pool has 20 connections. Will switching to virtual threads raise throughput?",
                 "Not past the DB's limit. You can hold many more waiting requests cheaply, but only 20 queries run at once. Throughput gains come from removing thread limits, not downstream limits; cap DB access with the pool or a Semaphore.",
                 twists=["What's the right way to limit concurrency to an external API when using virtual threads?"], trap=True),
            card("What problem does structured concurrency solve?",
                 "It makes concurrent subtasks behave like a code block: they start inside a scope, the scope waits for all of them, a failure cancels the siblings, and none leaks past the block. That fixes orphaned tasks and lost errors common with raw executors and futures.",
                 twists=["With two plain Futures, findUser fails fast but lastOrder keeps running for 10 seconds. What does a ShutdownOnFailure scope do differently?"]),
            card("Why are scoped values preferred over ThreadLocal with virtual threads?",
                 "ScopedValues are immutable, bound only for a call's duration, and cheap to share with child subtasks. ThreadLocals are mutable, live as long as the thread and get copied per thread, which wastes memory with millions of virtual threads and invites leaks.",
                 twists=["Name one case where a ThreadLocal used as a per-thread object cache becomes a problem after moving to virtual threads."]),
        ],
        checks=[
            predict("""
                Thread vt = Thread.ofVirtual().unstarted(() -> {});
                System.out.println(vt.isVirtual() + " " + vt.isDaemon() + " [" + vt.getName() + "]");
                """, ["true true []", "true false [Thread-0]", "true true [VirtualThread-0]", "false true []"], 0,
                    "Virtual threads are always daemon threads and, unless you name them, their name is the empty string."),
            predict("""
                Thread vt = Thread.ofVirtual().unstarted(() -> {});
                vt.setDaemon(false);
                """, ["Error: IllegalArgumentException", "Error: IllegalThreadStateException", "", "Error: UnsupportedOperationException"], 0,
                    "A virtual thread can't be made non-daemon; setDaemon(false) throws IllegalArgumentException."),
            predict("""
                Thread.Builder b = Thread.ofVirtual().name("upi-", 1);
                Thread a = b.unstarted(() -> {});
                Thread c = b.unstarted(() -> {});
                System.out.println(a.getName() + " " + c.getName());
                """, ["upi-1 upi-2", "upi-1 upi-1", "upi-0 upi-1", "upi- upi-"], 0,
                    "name(prefix, start) gives each thread the prefix plus a counter that starts at 1 here and goes up per thread created."),
            predict("""
                System.out.println("main " + Thread.currentThread().isVirtual());
                Thread vt = Thread.startVirtualThread(() ->
                    System.out.println("task " + Thread.currentThread().isVirtual()));
                vt.join();
                """, ["main false\ntask true", "main true\ntask true", "main false\ntask false", "task true\nmain false"], 0,
                    "main runs on a platform thread. startVirtualThread creates and starts a virtual thread; join waits for its line."),
            predict("""
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) {
                        AtomicInteger done = new AtomicInteger();
                        try (var ex = Executors.newVirtualThreadPerTaskExecutor()) {
                            for (int i = 0; i < 10_000; i++) {
                                ex.submit(() -> {
                                    Thread.sleep(10);
                                    return done.incrementAndGet();
                                });
                            }
                        }
                        System.out.println(done.get());
                    }
                }
                """, ["10000", "Fewer than 10000, the rest are still sleeping", "Error: OutOfMemoryError", "0"], 0,
                    "10,000 sleeping virtual threads are cheap. close() at the end of try waits for all of them, so the count is complete."),
            concept("A Java 21 service runs on 8 cores with virtual threads. Each request enters a `synchronized` method that makes a 2-second HTTP call. Under load, throughput collapses to about 8 requests every 2 seconds. Why?",
                    ["Blocking inside synchronized pins each virtual thread to its carrier, and there are about 8 carriers", "Virtual threads can't do HTTP",
                     "The JVM limits virtual threads to the core count", "synchronized is not allowed in virtual threads"], 0,
                    "Pinned threads hold their carriers while blocked. Use ReentrantLock around the shared state, move the call outside the lock, or run on Java 24+."),
            concept("Which workload gains the least from switching to virtual threads?",
                    ["Resizing thousands of images in memory", "A gateway calling three slow REST services per request",
                     "A crawler fetching 100,000 pages", "A chat server holding 50,000 idle connections"], 0,
                    "Image resizing is CPU-bound; the number of carriers is still the number of cores. The others spend most of their time waiting."),
            review("An AI migrated a service to virtual threads like this. What's wrong?", """
                ExecutorService pool =
                    Executors.newFixedThreadPool(200, Thread.ofVirtual().factory());
                for (Request r : requests) {
                    pool.submit(() -> handle(r));
                }
                """, ["Line 2: pooling virtual threads caps concurrency at 200 for no reason; use newVirtualThreadPerTaskExecutor (and a Semaphore if you need a limit)",
                      "Line 2: Thread.ofVirtual().factory() doesn't exist", "Line 4: lambdas can't run on virtual threads", "Nothing is wrong"], 0,
                   "Virtual threads are cheap; pooling them keeps the old bottleneck. If the point is to limit load on something, a Semaphore says so explicitly."),
            review("An AI wrote this for Java 21 with virtual threads. What will hurt under load?", """
                class RateCache {
                    private final Map<String, BigDecimal> rates = new HashMap<>();
                    synchronized BigDecimal rate(String pair) {
                        return rates.computeIfAbsent(pair, p -> fetchFromForexApi(p));
                    }
                }
                """, ["Line 3: the blocking API call inside synchronized pins carriers on Java 21; use a ReentrantLock or a ConcurrentHashMap with per-key loading",
                      "Line 2: HashMap can't hold BigDecimal", "Line 4: computeIfAbsent never calls the function", "Nothing is wrong"], 0,
                   "Every caller also waits for one global lock while a slow network call runs. Narrow the lock and avoid blocking inside synchronized on 21."),
            scenario("After moving a Spring Boot app to virtual threads, requests no longer fail with 'thread pool exhausted', but p99 latency doubled and logs show 'Connection is not available, request timed out' from the DB pool (max 20). What's the best next step?",
                     ["Accept the DB as the bottleneck: tune queries or the pool size, and shed or queue load deliberately", "Switch back to 200 platform threads to fix the database",
                      "Raise the DB pool to 10,000 connections", "Disable connection timeouts"], 0,
                     "Virtual threads removed the thread limit, so the next limit showed up. The database can't serve unlimited parallel queries."),
            fill("Fill in the blank so the task runs on a virtual thread and prints `true`.", """
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        try (ExecutorService ex = Executors.____()) {
                            ex.submit(() -> System.out.println(Thread.currentThread().isVirtual()));
                        }
                    }
                }
                """, ["newVirtualThreadPerTaskExecutor", "newCachedThreadPool", "newFixedThreadPool"], 0,
                 "Only the virtual-thread-per-task executor runs tasks on virtual threads. A cached pool uses platform threads (prints false) and newFixedThreadPool needs a size.", expect="true"),
            order("Put the lines in order: build a named virtual thread, start it, wait for it, then print from main. It prints `pnr-1 checked` then `done`.", [
                "Thread.Builder builder = Thread.ofVirtual().name(\"pnr-\", 1);",
                "Thread t = builder.unstarted(() -> System.out.println(Thread.currentThread().getName() + \" checked\"));",
                "t.start();",
                "t.join();",
                "System.out.println(\"done\");",
            ], "Make the builder, create the unstarted thread, start it, join, then print from main.", expect="pnr-1 checked\ndone"),
        ],
        hook=hook(
            "Platform threads are dedicated drivers, one per car, sitting idle at every red light. Virtual threads are passengers in an Ola pool: when one waits at a stop, the driver carries others, so a few drivers move thousands of people.",
            "Virtual threads make waiting cheap, not computing faster.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/core/virtual-threads.html",
    ),
    topic(
        "java-conc-problems", "Deadlock, livelock and classic problems", "interview", 3, 6, 34,
        covers=[
            "Deadlock: the four Coffman conditions and prevention by global lock ordering, tryLock with timeout, or fewer locks",
            "Livelock (busy but no progress) and starvation (unfair scheduling); random back-off and fair locks",
            "Dining philosophers: why naive picking deadlocks and three fixes",
            "Printing odd/even (alternating output) with two threads using semaphores or wait/notify",
            "Thread-safe singleton: eager, holder class, enum, double-checked locking",
            "Detecting deadlocks: jstack / jcmd Thread.print, 'Found one Java-level deadlock', ThreadMXBean.findDeadlockedThreads",
        ],
        brief=md("""
            - **Deadlock** needs all four: mutual exclusion, hold-and-wait, no preemption, **circular wait**. Break one.
            - Easiest fix: always take locks in one global order (e.g. by account id). Or use `tryLock(timeout)` and back off.
            - **Livelock**: threads keep reacting to each other and make no progress. Fix with random back-off.
            - **Starvation**: a thread never gets the lock or CPU. Fair locks help.
            - Dining philosophers: pick the lower-numbered fork first, or let only N-1 sit down.
            - Odd/even printing: two semaphores passing a single permit back and forth.
            - Singleton: holder class or `enum`. Double-checked locking only with `volatile`.
            - Find deadlocks with `jstack <pid>` or `jcmd <pid> Thread.print`, or `ThreadMXBean.findDeadlockedThreads()`.
            - **Trap:** locking `from` then `to` deadlocks when two transfers go in opposite directions.
        """),
        deep=md("""
            ### Deadlock
            Two threads each hold a lock the other needs, and wait forever. Coffman's four conditions must **all** hold:
            1. **Mutual exclusion**: a lock has one owner.
            2. **Hold and wait**: a thread holds one lock while asking for another.
            3. **No preemption**: nobody can take a lock away.
            4. **Circular wait**: A waits for B, B waits for A.

            The classic bug:
            ```java
            void transfer(Account from, Account to, long paise) {
                synchronized (from) {
                    synchronized (to) { from.debit(paise); to.credit(paise); }
                }
            }
            // T1: transfer(ravi, priya, 100)   T2: transfer(priya, ravi, 50)  -> deadlock
            ```
            **Break circular wait** with a global order:
            ```java
            Account first  = from.id() < to.id() ? from : to;
            Account second = first == from ? to : from;
            synchronized (first) { synchronized (second) { /* move money */ } }
            ```
            **Break hold-and-wait or no-preemption** with `tryLock(50, MILLISECONDS)` on both locks; if the second fails, release the first, sleep a random moment, retry. Other habits: hold locks briefly, never call unknown code (listeners, callbacks) while holding a lock, and prefer one coarse lock or a concurrent collection over many fine ones.

            ### Livelock and starvation
            **Livelock**: two people in a corridor both step left, then both step right, forever. In code, two threads that each `tryLock`, fail, release and retry on the same schedule can spin without progress. Random back-off (jitter) breaks the symmetry.

            **Starvation**: a thread is always passed over, for example on an unfair lock under heavy contention or a long-running task hogging a single-thread executor. `new ReentrantLock(true)` gives FIFO ordering at a throughput cost.

            ### Dining philosophers
            Five philosophers, five forks, each needs both neighbours' forks. If all pick up their left fork at once, everyone waits for the right one forever. Fixes:
            - **Ordering**: number the forks; always take the lower number first. The last philosopher then reaches right first and the cycle breaks.
            - **Limit seats**: a `Semaphore(4)` lets at most four try at once, so one always gets both forks.
            - **Arbitrator**: a waiter (one lock) hands out forks in pairs.

            ### Odd and even with two threads
            A favourite machine-coding question. Two semaphores pass one permit back and forth:
            ```java
            Semaphore oddTurn = new Semaphore(1), evenTurn = new Semaphore(0);
            Thread odd = new Thread(() -> {
                for (int i = 1; i <= 9; i += 2) { oddTurn.acquireUninterruptibly(); System.out.print(i + " "); evenTurn.release(); }
            });
            Thread even = new Thread(() -> {
                for (int i = 2; i <= 10; i += 2) { evenTurn.acquireUninterruptibly(); System.out.print(i + " "); oddTurn.release(); }
            });
            ```
            With `wait`/`notifyAll`, keep a shared `turn` variable and `while (turn != mine) lock.wait();`. The same idea prints "ping pong" or cycles three threads A-B-C.

            ### Thread-safe singletons
            | Style | Lazy | Notes |
            |---|---|---|
            | `static final X INSTANCE = new X();` | no | simplest; class init is thread-safe |
            | Holder class | yes | no locks in your code |
            | `enum X { INSTANCE; }` | no | also safe against reflection and serialization |
            | Double-checked locking | yes | needs `volatile` |
            | `synchronized getInstance()` | yes | correct but locks on every call |

            ```java
            class Registry {
                private Registry() { }
                private static class Holder { static final Registry INSTANCE = new Registry(); }
                static Registry get() { return Holder.INSTANCE; }
            }
            ```
            The JVM initialises `Holder` on first use, under its own class-init lock, and publishes the result safely to every thread.

            ### Finding deadlocks
            - `jstack <pid>` or `jcmd <pid> Thread.print` prints every thread. At the end, the JVM reports **"Found one Java-level deadlock"** with each thread, the lock it holds and the lock it wants. Explicit `ReentrantLock`s are reported too.
            - In code: `ManagementFactory.getThreadMXBean().findDeadlockedThreads()` returns the ids, or `null` when there are none. Health checks can call it.
            - JDK Mission Control, VisualVM and IntelliJ's debugger show the same graph.
            - Threads stuck in `BLOCKED` on each other's monitors across several dumps a few seconds apart are the sign.

            Use it when: an interviewer says "two threads" or "bank transfer". Say "lock ordering" before they ask.
        """),
        interview=[
            card("What are the four conditions for deadlock, and how do you prevent it?",
                 "Mutual exclusion, hold-and-wait, no preemption and circular wait, all at once. Break one: usually circular wait with a global lock order, or hold-and-wait/no-preemption with `tryLock` and a timeout plus back-off.",
                 twists=["Which of the four does acquiring locks in a fixed order break?", "Which is NOT a Coffman condition: starvation, circular wait, hold-and-wait?"], trap=True),
            card("Two threads run `transfer(a, b)` and `transfer(b, a)`, each locking from then to. Fix it.",
                 "Lock both accounts in a fixed order independent of direction, e.g. lower id first (with a tie-breaker lock if ids can collide). Then both threads try the same lock first and no cycle can form.",
                 twists=["What if accounts don't have ids? (Hint: `System.identityHashCode` plus a tie lock.)"]),
            card("What's the difference between deadlock, livelock and starvation?",
                 "Deadlock: threads are blocked forever waiting for each other. Livelock: threads stay active, changing state in response to each other, but make no progress. Starvation: one thread rarely or never gets the resource while others do.",
                 twists=["Which one shows threads as RUNNABLE with high CPU but nothing done?"], trap=True),
            card("Write a thread-safe lazy singleton without using volatile or synchronized.",
                 "Use the holder idiom: a private static nested class holds `static final INSTANCE`. The JVM initialises it on first access to `get()`, and class initialisation is thread-safe and safely published. An `enum` with one constant also works but isn't lazy in the same way.",
                 twists=["Why is enum the most robust singleton against reflection and serialization?"]),
            card("How do you print 1 to 10 with two threads, one printing odd and one even, in order?",
                 "Give each thread a semaphore: odd starts with 1 permit, even with 0. Each thread acquires its own, prints, then releases the other's. Or share a lock and a turn flag, with each thread waiting in a while loop until it's its turn and calling notifyAll after printing.",
                 twists=["How would you extend it to three threads printing A, B, C in turn?"]),
            card("Production is hung. How do you confirm a deadlock?",
                 "Take a thread dump with `jcmd <pid> Thread.print` or `jstack <pid>` (a few seconds apart). The JVM's deadlock detector prints 'Found one Java-level deadlock' with the cycle of threads and locks. Programmatically, `ThreadMXBean.findDeadlockedThreads()` returns their ids.",
                 twists=["The dump shows no deadlock but every request thread is WAITING on a connection pool. What is that?"]),
        ],
        checks=[
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Semaphore oddTurn = new Semaphore(1), evenTurn = new Semaphore(0);
                        Thread odd = new Thread(() -> {
                            for (int i = 1; i <= 5; i += 2) { oddTurn.acquireUninterruptibly(); System.out.print(i + " "); evenTurn.release(); }
                        });
                        Thread even = new Thread(() -> {
                            for (int i = 2; i <= 6; i += 2) { evenTurn.acquireUninterruptibly(); System.out.print(i + " "); oddTurn.release(); }
                        });
                        even.start(); odd.start();
                        odd.join(); even.join();
                        System.out.println();
                    }
                }
                """, ["1 2 3 4 5 6", "2 1 4 3 6 5", "1 3 5 2 4 6", "It varies from run to run"], 0,
                    "Only one permit exists between the two semaphores, and it starts with odd. Starting even first doesn't matter: it waits for a permit."),
            predict("""
                public class Main {
                    static class Holder {
                        static final Main INSTANCE = new Main();
                        static { System.out.println("holder ready"); }
                    }
                    Main() { System.out.println("created"); }

                    public static void main(String[] args) {
                        System.out.println("start");
                        Main a = Holder.INSTANCE;
                        Main b = Holder.INSTANCE;
                        System.out.println(a == b);
                    }
                }
                """, ["start\ncreated\nholder ready\ntrue", "created\nholder ready\nstart\ntrue", "start\nholder ready\ncreated\ntrue", "start\ncreated\nholder ready\ncreated\nfalse"], 0,
                    "Holder is initialised on first use, after start. Static initialisers run in source order, so the field (created) comes before the static block. It runs once, so both references are equal."),
            predict("""
                import java.lang.management.*;
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        Object a = new Object(), b = new Object();
                        CountDownLatch bothHoldOne = new CountDownLatch(2);
                        Thread t1 = new Thread(() -> { synchronized (a) { bothHoldOne.countDown(); await(bothHoldOne); synchronized (b) { } } });
                        Thread t2 = new Thread(() -> { synchronized (b) { bothHoldOne.countDown(); await(bothHoldOne); synchronized (a) { } } });
                        t1.setDaemon(true); t2.setDaemon(true);
                        t1.start(); t2.start();
                        ThreadMXBean mx = ManagementFactory.getThreadMXBean();
                        long[] ids = null;
                        for (int i = 0; i < 200 && ids == null; i++) { Thread.sleep(25); ids = mx.findDeadlockedThreads(); }
                        System.out.println("deadlocked: " + (ids == null ? 0 : ids.length));
                    }

                    static void await(CountDownLatch l) {
                        try { l.await(); } catch (InterruptedException e) { }
                    }
                }
                """, ["deadlocked: 2", "deadlocked: 0", "It hangs forever", "deadlocked: 1"], 0,
                    "The latch makes sure each thread holds its first lock before reaching for the other: a cycle. The MXBean finds both. They are daemon threads, so the JVM can still exit."),
            predict("""
                public class Main {
                    static class Account {
                        final int id; long paise;
                        Account(int id, long paise) { this.id = id; this.paise = paise; }
                    }

                    static void transfer(Account from, Account to, long p) {
                        Account first = from.id < to.id ? from : to;
                        Account second = first == from ? to : from;
                        synchronized (first) {
                            synchronized (second) { from.paise -= p; to.paise += p; }
                        }
                    }

                    public static void main(String[] args) throws Exception {
                        Account ravi = new Account(1, 1000), priya = new Account(2, 1000);
                        Thread t1 = new Thread(() -> { for (int i = 0; i < 10_000; i++) transfer(ravi, priya, 1); });
                        Thread t2 = new Thread(() -> { for (int i = 0; i < 10_000; i++) transfer(priya, ravi, 1); });
                        t1.start(); t2.start();
                        t1.join(); t2.join();
                        System.out.println(ravi.paise + " " + priya.paise);
                    }
                }
                """, ["1000 1000", "It deadlocks", "A different split each run", "0 2000"], 0,
                    "Both threads lock the lower id first, so no cycle is possible, and every update is under both locks. Equal transfers each way leave both at 1000."),
            concept("Which of these is NOT one of the four Coffman conditions for deadlock?",
                    ["Starvation", "Circular wait", "Hold and wait", "No preemption"], 0,
                    "The four are mutual exclusion, hold-and-wait, no preemption and circular wait. Starvation is a separate liveness problem."),
            concept("Two worker threads each grab lock A or B with tryLock, release on failure and immediately retry. CPU is at 100% but no transfer completes. What is this?",
                    ["Livelock; add a random back-off before retrying", "Deadlock; take a thread dump", "Starvation; make the locks fair", "A memory leak"], 0,
                    "Threads keep running and yielding to each other in lockstep. Jitter breaks the symmetry."),
            review("An AI wrote this money transfer. What can happen in production?", """
                void transfer(Account from, Account to, long paise) {
                    synchronized (from) {
                        synchronized (to) {
                            from.debit(paise);
                            to.credit(paise);
                        }
                    }
                }
                """, ["Lines 2-3: transfer(a, b) and transfer(b, a) at the same time lock in opposite orders and deadlock",
                      "Line 4: debit must come after credit", "Nested synchronized blocks don't compile", "Nothing is wrong"], 0,
                   "Order the locks by a stable key, such as account id, so every transfer takes them in the same order."),
            review("An AI wrote this lazy singleton for a config loader used by many threads. What's wrong?", """
                class AppConfig {
                    private static AppConfig instance;
                    private AppConfig() { load(); }
                    static AppConfig get() {
                        if (instance == null) instance = new AppConfig();
                        return instance;
                    }
                }
                """, ["Line 5: two threads can both see null and build two instances, and others may see a half-built one",
                      "Line 3: constructors can't be private", "Line 2: static fields aren't shared between threads", "Nothing is wrong"], 0,
                   "Unsynchronized lazy init races. Use the holder idiom or an enum; or make it eager."),
            scenario("An order service stops responding. `jcmd <pid> Thread.print` ends with 'Found one Java-level deadlock': `pool-1-thread-3` holds the Inventory lock and waits for Payment; `pool-1-thread-7` holds Payment and waits for Inventory. What is the lasting fix?",
                     ["Make every code path take Inventory and Payment locks in the same order (or use one lock / tryLock with back-off)", "Restart the service every night",
                      "Increase the thread pool size", "Mark the threads as daemon"], 0,
                     "A circular wait between two locks is broken by a single global acquisition order. More threads or restarts only hide it."),
            fill("Fill in the blank so it reports no deadlock.", """
                import java.lang.management.*;

                public class Main {
                    public static void main(String[] args) {
                        ThreadMXBean mx = ManagementFactory.getThreadMXBean();
                        long[] ids = mx.____();
                        System.out.println(ids == null ? "no deadlock" : "found " + ids.length);
                    }
                }
                """, ["findDeadlockedThreads", "getAllThreadIds", "dumpAllThreads"], 0,
                 "findDeadlockedThreads returns null when no threads are deadlocked. getAllThreadIds lists every live thread, and dumpAllThreads needs arguments and returns ThreadInfo[].", expect="no deadlock"),
            order("Put the lines in order: pick the lock order for a transfer between account 42 and account 17. It prints `lock 17` then `then 42`.", [
                "int fromId = 42, toId = 17;",
                "int first = Math.min(fromId, toId);",
                "int second = Math.max(fromId, toId);",
                "System.out.println(\"lock \" + first);",
                "System.out.println(\"then \" + second);",
            ], "Whatever the direction, always lock the lower id first. That global order is what prevents the circular wait.", expect="lock 17\nthen 42"),
        ],
        hook=hook(
            "Two cars meet on a one-lane bridge from opposite ends, each refusing to reverse: that's deadlock. Two people in a narrow gali who keep stepping aside the same way at the same time: that's livelock.",
            "Take locks in one fixed order, and deadlock can't form.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/specs/man/jcmd.html",
    ),
    topic(
        "java-conc-jmm", "The Java Memory Model in depth", "mastery", 2, 7, 40,
        covers=[
            "Safe publication: static init, volatile or atomic reference, final fields, a lock, a concurrent collection; never let this escape a constructor",
            "Final field semantics: correctly constructed objects show their final fields to every thread, even through a data race",
            "VarHandles and memory order modes: plain, opaque, acquire/release, volatile, CAS and fences",
            "False sharing: hot fields on one cache line, padding and @Contended",
            "Lock-free algorithms with CAS: Treiber stack, lock-free vs wait-free, ABA",
            "Why most code should use higher-level tools: x86 hides bugs that ARM exposes, and testing can't prove absence",
        ],
        brief=md("""
            - The JMM says which writes a read may see. Without a **happens-before** edge, another thread may see stale or half-built data.
            - **Safely publish** shared objects: static initialiser, `volatile` or `AtomicReference` field, a `final` field, a lock, or a concurrent collection.
            - Don't let `this` escape the constructor (starting a thread, registering a listener).
            - **Final fields** of a correctly built object are visible to every thread, even if the reference was shared without sync.
            - `VarHandle` (Java 9) gives per-access modes: plain, opaque, acquire/release, volatile, plus CAS.
            - **False sharing**: two threads writing different fields on one 64-byte cache line slow each other down. `LongAdder` pads with `@Contended`.
            - Lock-free code loops on CAS (Treiber stack). Hard to get right.
            - **Trap:** code that "works" on x86 can break on ARM servers, which reorder more.
        """),
        deep=md("""
            ### What the model promises
            CPUs and the JIT reorder and cache memory operations for speed. The Java Memory Model (JLS chapter 17) says reordering is allowed unless a **happens-before** edge forbids it. A correctly synchronized program, one with no data races, behaves as if threads took turns (sequential consistency). Once there is a race, a read may see an older value.

            ### Safe publication
            Publishing means making an object reachable by another thread. It is safe when the reference is handed over with a happens-before edge, so the reader also sees the constructor's writes:
            - initialise it in a static initialiser (`static final Map<...> RATES = load();`);
            - store it in a `volatile` field or an `AtomicReference`;
            - store it in a `final` field of a properly constructed object;
            - store it in a field guarded by a lock that readers also take;
            - put it in a concurrent collection, a `BlockingQueue` or a `CompletableFuture`.

            **`this` escape** breaks everything: a constructor that starts a thread, registers `this` as a listener, or stores `this` in a static field lets others see the object before its fields, even `final` ones, are set.

            ### Final field semantics
            When a constructor finishes, the JVM "freezes" the object's `final` fields. Any thread that later obtains the reference sees them correctly set, along with everything reachable through them as of that moment, even if the reference itself was shared through a race. That is why `String` and records are safe to share. Non-final fields get no such promise, and a mutable object reached through a final field can still change later without sync.

            ### VarHandles and access modes
            `VarHandle` (Java 9) replaced `sun.misc.Unsafe` for fine-grained access to fields and array elements:
            ```java
            private volatile int state;
            private static final VarHandle STATE;
            static {
                try { STATE = MethodHandles.lookup().findVarHandle(Conn.class, "state", int.class); }
                catch (ReflectiveOperationException e) { throw new ExceptionInInitializerError(e); }
            }
            boolean open() { return STATE.compareAndSet(this, 0, 1); }
            ```
            Modes, weakest to strongest:
            | Mode | Methods | Guarantee |
            |---|---|---|
            | Plain | `get`, `set` | none beyond a normal field |
            | Opaque | `getOpaque`, `setOpaque` | eventually seen, per-variable order, no ordering of other variables |
            | Acquire/Release | `getAcquire`, `setRelease` | writes before a release are seen by a thread that acquires the value |
            | Volatile | `getVolatile`, `setVolatile` | total order, like a `volatile` field |
            Plus `compareAndSet`, `weakCompareAndSet*` (may fail spuriously, cheaper in loops), `getAndAdd`, `getAndSet`, and the static fences `VarHandle.acquireFence()`, `releaseFence()`, `fullFence()`. Release/acquire is enough for a single-producer hand-off and is cheaper than volatile on ARM.

            ### False sharing
            Caches move memory in **lines** of 64 bytes (128 on some ARM chips). If core 1 writes field `a` and core 2 writes field `b` on the same line, each write invalidates the other core's copy and the line bounces between them. Both threads slow down, sometimes by 10x, even though they share no data.
            ```java
            long[] perThreadHits = new long[8];   // thread i writes [i]: adjacent longs, same line
            ```
            Fixes: pad (space hot fields 64+ bytes apart), keep per-thread state local and combine at the end, or use the JDK's `@jdk.internal.vm.annotation.Contended`, which `LongAdder`'s cells, `ConcurrentHashMap`'s counter cells and `Thread` use. Outside the JDK it needs `-XX:-RestrictContended` and an `--add-exports`, so most applications use padding or `LongAdder` instead.

            ### Lock-free with CAS
            A **Treiber stack** keeps an `AtomicReference` to the top node:
            ```java
            void push(T v) {
                Node<T> n = new Node<>(v);
                do { n.next = top.get(); } while (!top.compareAndSet(n.next, n));
            }
            T pop() {
                Node<T> old;
                do { old = top.get(); if (old == null) return null; }
                while (!top.compareAndSet(old, old.next));
                return old.value;
            }
            ```
            **Lock-free** means some thread always makes progress; **wait-free** means every thread finishes in bounded steps. Java's garbage collector protects the stack above from ABA, because a node can't be reused while a thread still references it; in C++ the same code needs hazard pointers or tagged pointers. `ConcurrentLinkedQueue` (Michael-Scott queue) is the JDK's lock-free queue.

            Another trap: `AtomicReference.compareAndSet` compares **references** with `==`, not `equals`. With boxed values above 127, `compareAndSet(1000, 2000)` boxes a new `Integer` that is never `==` the stored one.

            ### Why stay high-level
            x86 has a strong memory model (only store-load reordering), so racy code often works there by luck. ARM (AWS Graviton, Apple silicon) reorders far more, and the same code fails in production. Tests rarely hit the bad interleaving; tools like **jcstress** exist because ordinary tests can't. Use `java.util.concurrent` (written and stress-tested by experts), immutable objects and message passing. Write VarHandle code only after profiling proves you need it.

            Use it when: you're building a library, explaining why a racy bug appears only on some machines, or answering a quant/HFT interviewer.
        """),
        interview=[
            card("What does 'safe publication' mean? Give four ways to do it.",
                 "Making an object visible to other threads such that they also see its fully initialised state. Ways: a static initialiser, a volatile or AtomicReference field, a final field of a properly constructed object, a lock-guarded field, or handing it over through a concurrent collection or BlockingQueue.",
                 twists=["Why is starting a thread inside a constructor dangerous even if all fields are final?"]),
            card("What guarantee do final fields give across threads?",
                 "Once the constructor completes, any thread that sees the object reference sees the final fields (and what they referenced at that time) correctly initialised, even without synchronization, as long as `this` didn't escape during construction. Non-final fields have no such guarantee.",
                 twists=["An immutable class has a `final List<String>` field built from a mutable ArrayList that the caller keeps changing. Is it safe?"], trap=True),
            card("Explain the VarHandle access modes.",
                 "Plain: normal field access. Opaque: the write will eventually be seen and per-variable order holds, but nothing else is ordered. Release/acquire: writes before a setRelease are visible to a thread whose getAcquire sees that value. Volatile: full sequential consistency like a volatile field. CAS and getAndAdd are atomic read-modify-writes.",
                 twists=["Why might release/acquire be measurably faster than volatile on ARM but not on x86?"]),
            card("What is false sharing and how do you fix it?",
                 "Independent variables written by different cores sit on the same cache line, so each write invalidates the other core's line and it ping-pongs. Fix by padding hot fields onto separate lines, keeping per-thread state local, or using LongAdder-style padded cells (@Contended inside the JDK).",
                 twists=["Eight threads each increment their own slot in a `long[8]`. Why is it slower than one thread?"], trap=True),
            card("What's the difference between lock-free and wait-free? Is a CAS loop wait-free?",
                 "Lock-free guarantees that some thread makes progress in a finite number of steps; wait-free guarantees every thread does. A CAS retry loop is lock-free but not wait-free: one unlucky thread can keep losing the race.",
                 twists=["Why does the Treiber stack need extra care against ABA in C++ but usually not in Java?"]),
            card("Why does a racy program work on a developer's laptop and fail on the ARM servers?",
                 "x86 uses a strong memory model (total store order) that reorders very little, so missing synchronization is often harmless by accident. ARM permits much more reordering, so the missing happens-before edge actually shows. The code was always wrong per the JMM.",
                 twists=["Which tool would you use to test a lock-free class for memory-model bugs?"]),
        ],
        checks=[
            predict("""
                public class Main {
                    static class Order {
                        final int amount;
                        Order() {
                            show(this);          // this escapes before amount is set
                            amount = 500;
                            show(this);
                        }
                    }
                    static void show(Order o) { System.out.println(o.amount); }

                    public static void main(String[] args) {
                        new Order();
                    }
                }
                """, ["0\n500", "500\n500", "Error: CompileError", "Error: NullPointerException"], 0,
                    "Reading a final field through an escaped this before assignment sees the default 0. Final-field guarantees apply only after the constructor finishes without this escaping."),
            predict("""
                import java.lang.invoke.*;

                public class Main {
                    volatile int count;
                    static final VarHandle COUNT;
                    static {
                        try { COUNT = MethodHandles.lookup().findVarHandle(Main.class, "count", int.class); }
                        catch (ReflectiveOperationException e) { throw new ExceptionInInitializerError(e); }
                    }

                    public static void main(String[] args) {
                        Main m = new Main();
                        boolean ok = COUNT.compareAndSet(m, 0, 10);
                        int before = (int) COUNT.getAndAdd(m, 5);
                        System.out.println(ok + " " + before + " " + m.count);
                    }
                }
                """, ["true 10 15", "true 15 15", "false 0 5", "true 10 10"], 0,
                    "CAS succeeds (0 to 10). getAndAdd returns the old value, 10, and stores 15."),
            predict("""
                import java.lang.invoke.*;

                public class Main {
                    volatile int count;

                    public static void main(String[] args) throws Exception {
                        VarHandle vh = MethodHandles.lookup().findVarHandle(Main.class, "cnt", int.class);
                        System.out.println("found");
                    }
                }
                """, ["Error: NoSuchFieldException", "found", "Error: CompileError", "Error: NullPointerException"], 0,
                    "Field names are resolved at runtime, so a typo compiles and then throws NoSuchFieldException when the handle is looked up."),
            predict("""
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) {
                        AtomicReference<Integer> big = new AtomicReference<>(1000);
                        AtomicReference<Integer> small = new AtomicReference<>(100);
                        System.out.println(big.compareAndSet(1000, 1) + " " + small.compareAndSet(100, 1));
                    }
                }
                """, ["false true", "true true", "false false", "true false"], 0,
                    "compareAndSet compares references with ==. Integers from -128 to 127 are cached, so 100 boxes to the same object; 1000 boxes to a new one."),
            predict("""
                import java.util.concurrent.atomic.*;

                public class Main {
                    static final class Node { final int v; Node next; Node(int v) { this.v = v; } }
                    static final AtomicReference<Node> top = new AtomicReference<>();

                    static void push(int v) {
                        Node n = new Node(v);
                        do { n.next = top.get(); } while (!top.compareAndSet(n.next, n));
                    }

                    public static void main(String[] args) throws Exception {
                        Runnable r = () -> { for (int i = 0; i < 5_000; i++) push(i); };
                        Thread a = new Thread(r), b = new Thread(r);
                        a.start(); b.start(); a.join(); b.join();
                        int size = 0;
                        for (Node n = top.get(); n != null; n = n.next) size++;
                        System.out.println(size);
                    }
                }
                """, ["10000", "5000", "A number below 10000 that varies", "It deadlocks"], 0,
                    "Each push retries until its CAS installs the node on the top it read, so no push is lost and no lock is needed."),
            concept("Thread A does `data = 42; READY.setRelease(this, true);`. Thread B loops on `READY.getAcquire(this)` until it is true, then reads `data`. What does B see?",
                    ["42: a release write and an acquire read that sees it order the earlier write", "0 or 42: only volatile mode orders writes",
                     "0: plain fields are never visible", "It doesn't compile"], 0,
                    "Release/acquire gives exactly this one-way hand-off. Volatile mode adds a total order across all volatile accesses, which this pattern doesn't need."),
            concept("Which statement about final fields is true?",
                    ["A thread that sees a correctly constructed object sees its final fields set, even if the reference was published racily", "Final fields make the whole object graph immutable",
                     "Final fields are visible only after a synchronized block", "Final fields guarantee visibility even if this escaped in the constructor"], 0,
                    "The freeze at the end of the constructor is the guarantee. It doesn't make referenced objects immutable and is void if this escaped."),
            review("An AI wrote this event-driven component. What's the memory-model problem?", """
                class PriceTicker implements Listener {
                    private final Map<String, Long> last;
                    PriceTicker(EventBus bus) {
                        bus.register(this);
                        last = new HashMap<>();
                    }
                    public void onEvent(Tick t) { last.put(t.symbol(), t.paise()); }
                }
                """, ["Line 4: registering this before the constructor finishes lets the bus thread call onEvent while last is still null",
                      "Line 2: final fields can't hold a Map", "Line 7: onEvent must be static", "Nothing is wrong; last is final"], 0,
                   "this escapes, so final-field guarantees don't apply. Register from a static factory after construction, and use a ConcurrentHashMap if several threads deliver events."),
            review("An AI wrote this per-thread counter to avoid locking. Each of 8 threads increments only its own slot. Why is it slow?", """
                class Hits {
                    final long[] perThread = new long[8];
                    void hit(int threadIndex) { perThread[threadIndex]++; }
                    long total() { long s = 0; for (long x : perThread) s += x; return s; }
                }
                """, ["Line 2: adjacent longs share a cache line, so the cores keep invalidating each other (false sharing)",
                      "Line 3: ++ on an array is O(n)", "Line 4: the sum must be synchronized to be fast", "Nothing is wrong"], 0,
                   "Eight longs fit in one 64-byte line. Pad the slots apart or use LongAdder, which pads its cells. (total() also has no visibility guarantee.)"),
            scenario("A trading system's latency doubles when two market-data threads run on different cores, even though each updates only its own `long` field in a shared `Stats` object. CPU profiles show cache misses on those writes. What's the likely cause and fix?",
                     ["False sharing: the two fields share a cache line; pad them apart or split them into separate objects", "GC pauses; raise the heap",
                      "The fields need to be volatile", "Thread priority; pin threads to one core"], 0,
                     "Independent writes to one cache line cause coherence traffic. Padding (or @Contended in JDK code) puts each field on its own line."),
            fill("Fill in the blank to complete the lock-free push so the stack ends with 3 nodes.", """
                import java.util.concurrent.atomic.*;

                public class Main {
                    static final class Node { final int v; Node next; Node(int v) { this.v = v; } }

                    public static void main(String[] args) {
                        AtomicReference<Node> top = new AtomicReference<>();
                        for (int v = 1; v <= 3; v++) {
                            Node n = new Node(v);
                            do { n.next = top.get(); } while (!top.____(n.next, n));
                        }
                        int size = 0;
                        for (Node x = top.get(); x != null; x = x.next) size++;
                        System.out.println(size);
                    }
                }
                """, ["compareAndSet", "getAndSet", "set"], 0,
                 "compareAndSet(expected, new) installs the node only if top is still what we read. getAndSet and set take a single argument, so they don't compile here.", expect="3"),
            order("Put the lines in order: use an array-element VarHandle to publish with release, read with acquire, then CAS. It prints `7 true 9`.", [
                "int[] slots = new int[4];",
                "java.lang.invoke.VarHandle vh = java.lang.invoke.MethodHandles.arrayElementVarHandle(int[].class);",
                "vh.setRelease(slots, 2, 7);",
                "int seen = (int) vh.getAcquire(slots, 2);",
                "System.out.println(seen + \" \" + vh.compareAndSet(slots, 2, 7, 9) + \" \" + slots[2]);",
            ], "Get the handle for int[] elements, write slot 2 with release semantics, read it back with acquire, then CAS 7 to 9.", expect="7 true 9"),
        ],
        hook=hook(
            "Each CPU core keeps its own notebook copy of memory and writes there first. The memory model is the rule for when one core must copy its notes to the shared whiteboard and when another must re-read the board instead of trusting its old notes.",
            "No happens-before edge, no guarantee you see the write.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/lang/invoke/VarHandle.html",
    ),
    topic(
        "java-conc-patterns", "Concurrency patterns for interviews", "interview", 3, 6, 36,
        covers=[
            "Bounded buffer: BlockingQueue in practice, and by hand with ReentrantLock and two Conditions",
            "Rate limiter (token bucket) with lazy refill and an injectable clock; Semaphore limits concurrency, not rate",
            "Scheduled executors for periodic jobs: fixed rate vs fixed delay, and an exception stops future runs",
            "Read-heavy caches: computeIfAbsent (no slow or recursive work inside), read-write lock, volatile snapshot swap",
            "Parallel aggregation with CompletableFuture: fan out, timeouts with fallbacks, combine, own executor",
            "Testing concurrent code: start gates, many iterations, invariants, fake clocks, no sleeps, jcstress",
        ],
        brief=md("""
            - **Bounded buffer**: use `ArrayBlockingQueue`. By hand: one `ReentrantLock`, conditions `notFull` and `notEmpty`, and `while` loops around `await()`.
            - **Token bucket**: tokens refill at a fixed rate up to a capacity; each request spends one. Refill lazily from elapsed time, under a lock.
            - `Semaphore` caps how many run **at once**; a rate limiter caps how many start **per second**.
            - `scheduleAtFixedRate` keeps a steady start rhythm; `scheduleWithFixedDelay` waits after each finish. A thrown exception cancels all future runs.
            - Caches: `ConcurrentHashMap.computeIfAbsent` for loaders; never update the same map inside it.
            - Fan-out: start every `CompletableFuture` first, add `completeOnTimeout` fallbacks, then combine.
            - Tests: release threads together with a latch, repeat many times, check invariants, inject the clock.
            - **Trap:** `Thread.sleep(100)` in a test "to let the threads finish" makes it flaky. Wait on a latch or `join()`.
        """),
        deep=md("""
            ### Bounded buffer
            In real code, `new ArrayBlockingQueue<>(100)` is the whole answer. Interviewers often want it by hand:
            ```java
            class Buffer<T> {
                private final Object[] items; private int head, tail, count;
                private final ReentrantLock lock = new ReentrantLock();
                private final Condition notFull = lock.newCondition(), notEmpty = lock.newCondition();
                Buffer(int cap) { items = new Object[cap]; }

                void put(T x) throws InterruptedException {
                    lock.lock();
                    try {
                        while (count == items.length) notFull.await();
                        items[tail] = x; tail = (tail + 1) % items.length; count++;
                        notEmpty.signal();
                    } finally { lock.unlock(); }
                }
                // take() mirrors it: wait on notEmpty, remove at head, signal notFull
            }
            ```
            Two conditions mean a producer wakes only consumers and vice versa, unlike a single `notifyAll`.

            ### Rate limiter: token bucket
            A bucket holds up to `capacity` tokens and gains `ratePerSec` tokens per second. A request takes one token or is refused. Bursts up to capacity are allowed; the long-run rate is capped. Refill lazily from the elapsed time instead of running a timer thread, and inject the clock so tests control time:
            ```java
            class TokenBucket {
                private final long capacity; private final double perNano; private final LongSupplier clock;
                private double tokens; private long last;
                TokenBucket(long capacity, double perSec, LongSupplier nanoClock) {
                    this.capacity = capacity; this.perNano = perSec / 1e9; this.clock = nanoClock;
                    this.tokens = capacity; this.last = nanoClock.getAsLong();
                }
                synchronized boolean tryAcquire() {
                    long now = clock.getAsLong();
                    tokens = Math.min(capacity, tokens + (now - last) * perNano);
                    last = now;
                    if (tokens < 1) return false;
                    tokens--; return true;
                }
            }
            ```
            Alternatives: fixed window (simple, but allows 2x at window edges), sliding window log or counter (more exact), leaky bucket (smooth output). Across many servers, keep the counter in Redis. `Semaphore(10)` is not a rate limiter: it limits concurrent calls, and a fast service can still get thousands per second.

            ### Periodic jobs
            ```java
            ScheduledExecutorService ses = Executors.newScheduledThreadPool(1);
            ses.scheduleAtFixedRate(this::syncSettlements, 0, 5, TimeUnit.MINUTES);
            ses.scheduleWithFixedDelay(this::pollBank, 0, 30, TimeUnit.SECONDS);
            ```
            Fixed rate aims for starts at 0, 5, 10 minutes; if a run overruns, the next starts late, but the same task never overlaps itself. Fixed delay waits 30 s after each run *ends*. If a run throws, **all later runs are silently cancelled**; the exception sits in the returned `ScheduledFuture`. Wrap the body in `try/catch` and log. Avoid the old `java.util.Timer`: one thread, and one exception kills it.

            ### Read-heavy caches
            - `ConcurrentHashMap.computeIfAbsent(key, loader)` loads each key once. The loader runs while holding that bin's lock, so keep it fast; a slow network call there blocks other keys that hash to the same bin. Modifying the same map from inside the loader is not allowed (Java 9+ often throws `IllegalStateException: Recursive update`).
            - An LRU built on `LinkedHashMap` in access order can't use a read lock for `get`: every `get` reorders the list, so it is a write. Guard it with a plain lock, or use a library like Caffeine.
            - Config read millions of times, updated once a minute: build a new immutable `Map` and swap a `volatile` reference. Readers never lock.

            ### Parallel aggregation
            A flight-search page asks three airlines at once and shows what comes back in 800 ms:
            ```java
            var io = Executors.newVirtualThreadPerTaskExecutor();
            List<CompletableFuture<List<Fare>>> calls = airlines.stream()
                .map(a -> CompletableFuture.supplyAsync(() -> a.search(q), io)
                        .completeOnTimeout(List.of(), 800, TimeUnit.MILLISECONDS)
                        .exceptionally(e -> List.of()))
                .toList();
            List<Fare> all = calls.stream().flatMap(f -> f.join().stream()).toList();
            ```
            Start everything first, give each call its own timeout and fallback, and use your own executor for blocking calls. One slow airline no longer slows the page.

            ### Testing concurrent code
            - Use a **start gate**: a `CountDownLatch(1)` that all workers await, so they really run together.
            - Run the scenario thousands of times and check **invariants** (total money conserved, no duplicate booking), not timings.
            - Wait with `join()`, latches or `awaitTermination`, never `sleep`.
            - Inject time (`LongSupplier`, `java.time.Clock`) so rate limiters and expiry are deterministic.
            - **jcstress** explores memory-model outcomes; thread dumps and JFR find hangs. A passing test doesn't prove thread safety; reason about happens-before too.

            Use it when: a machine-coding round says "design a rate limiter / job scheduler / cache that's thread-safe".
        """),
        interview=[
            card("Design a thread-safe rate limiter allowing 100 requests per second with bursts.",
                 "A token bucket: capacity = burst size, refill 100 tokens/s. On each call, under a lock (or CAS), add `elapsed × rate` tokens capped at capacity, then spend one if available. Refill lazily from a monotonic clock (`System.nanoTime`) and inject the clock for tests; use Redis or a gateway for a cluster-wide limit.",
                 twists=["Why is a fixed one-second window weaker than a token bucket?", "Is `Semaphore(100)` a rate limiter?"], trap=True),
            card("scheduleAtFixedRate vs scheduleWithFixedDelay?",
                 "Fixed rate schedules starts at regular intervals from the first start (late runs start right after the previous finishes, never overlapping). Fixed delay waits the given delay after each run ends. Use fixed delay for polling where runs vary in length.",
                 twists=["A periodic job stopped running after it hit one bad record. Why, and how do you guard against it?"], trap=True),
            card("Implement a bounded blocking buffer without java.util.concurrent queues.",
                 "Use a circular array guarded by one `ReentrantLock` with two Conditions. `put` waits in a while loop on `notFull` while full, inserts, then signals `notEmpty`; `take` mirrors it. Unlock in finally. With intrinsic locks, use one monitor, while loops and notifyAll.",
                 twists=["Why two Conditions instead of notifyAll on one monitor?"]),
            card("How would you build a read-heavy in-memory cache?",
                 "For load-once entries, `ConcurrentHashMap.computeIfAbsent` with a fast loader. For rarely-changing config, an immutable map swapped through a volatile reference so readers never lock. For size limits and expiry, a library such as Caffeine rather than a hand-made LRU.",
                 twists=["What goes wrong if the loader passed to computeIfAbsent calls computeIfAbsent on the same map?"]),
            card("How do you test that a class is thread-safe?",
                 "Release many threads together with a latch, repeat the scenario many times, and assert invariants afterwards; wait with join or latches, not sleep. Inject clocks for time-based logic. Use jcstress for memory-model questions, and still reason about happens-before, because tests can't prove absence of races.",
                 twists=["Your concurrency test passes on your laptop and fails 1 in 50 runs in CI. What do you look for first?"]),
        ],
        checks=[
            predict("""
                import java.util.function.*;

                public class Main {
                    static class TokenBucket {
                        final long capacity; final double perMs; final LongSupplier clock;
                        double tokens; long last;
                        TokenBucket(long capacity, double perSec, LongSupplier msClock) {
                            this.capacity = capacity; this.perMs = perSec / 1000.0; this.clock = msClock;
                            tokens = capacity; last = msClock.getAsLong();
                        }
                        synchronized boolean tryAcquire() {
                            long now = clock.getAsLong();
                            tokens = Math.min(capacity, tokens + (now - last) * perMs);
                            last = now;
                            if (tokens < 1) return false;
                            tokens--;
                            return true;
                        }
                    }

                    public static void main(String[] args) {
                        long[] now = {0};
                        TokenBucket b = new TokenBucket(3, 1, () -> now[0]);
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < 4; i++) sb.append(b.tryAcquire() ? "T" : "F");
                        now[0] = 1000;
                        sb.append(b.tryAcquire() ? "T" : "F");
                        sb.append(b.tryAcquire() ? "T" : "F");
                        System.out.println(sb);
                    }
                }
                """, ["TTTFTF", "TTTFTT", "TTTTTF", "TTTFFF"], 0,
                    "The burst of 3 is allowed, the 4th is refused. One second later exactly one token has refilled, so one more passes and the next fails."),
            predict("""
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        ScheduledExecutorService ses = Executors.newScheduledThreadPool(1);
                        AtomicInteger runs = new AtomicInteger();
                        ScheduledFuture<?> f = ses.scheduleAtFixedRate(() -> {
                            if (runs.incrementAndGet() == 2) throw new IllegalStateException("bad record");
                        }, 0, 10, TimeUnit.MILLISECONDS);
                        try {
                            f.get();
                        } catch (ExecutionException e) {
                            System.out.println("stopped after " + runs.get() + ": " + e.getCause().getMessage());
                        }
                        ses.shutdown();
                    }
                }
                """, ["stopped after 2: bad record", "It keeps running forever", "stopped after 1: bad record", "Error: IllegalStateException"], 0,
                    "An exception in a periodic task cancels all later runs and completes its future exceptionally. Nothing is printed unless you call get() or catch inside the task."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) {
                        var cache = new ConcurrentHashMap<String, Integer>();
                        cache.computeIfAbsent("fare", k -> cache.computeIfAbsent("fare", k2 -> 450));
                        System.out.println(cache);
                    }
                }
                """, ["Error: IllegalStateException", "{fare=450}", "It deadlocks", "Error: ConcurrentModificationException"], 0,
                    "The loader updates the same key of the same map while that bin is reserved. ConcurrentHashMap detects it and throws IllegalStateException: Recursive update."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    static int fetch(int fare, long ms) {
                        try { Thread.sleep(ms); } catch (InterruptedException e) { }
                        return fare;
                    }

                    public static void main(String[] args) {
                        var a = CompletableFuture.supplyAsync(() -> fetch(100, 10)).completeOnTimeout(0, 1, TimeUnit.SECONDS);
                        var b = CompletableFuture.supplyAsync(() -> fetch(200, 10)).completeOnTimeout(0, 1, TimeUnit.SECONDS);
                        var c = CompletableFuture.supplyAsync(() -> fetch(999, 5_000)).completeOnTimeout(0, 200, TimeUnit.MILLISECONDS);
                        System.out.println(a.join() + b.join() + c.join());
                    }
                }
                """, ["300", "1299", "Error: TimeoutException", "0"], 0,
                    "The slow call misses its 200 ms deadline, so completeOnTimeout fills in 0. The two fast calls finish well within their 1 s deadline."),
            predict("""
                import java.util.concurrent.*;
                import java.util.concurrent.locks.*;

                public class Main {
                    static final int[] items = new int[2];
                    static int head, tail, count;
                    static final ReentrantLock lock = new ReentrantLock();
                    static final Condition notFull = lock.newCondition(), notEmpty = lock.newCondition();

                    static void put(int x) throws InterruptedException {
                        lock.lock();
                        try {
                            while (count == items.length) notFull.await();
                            items[tail] = x; tail = (tail + 1) % items.length; count++;
                            notEmpty.signal();
                        } finally { lock.unlock(); }
                    }

                    static int take() throws InterruptedException {
                        lock.lock();
                        try {
                            while (count == 0) notEmpty.await();
                            int x = items[head]; head = (head + 1) % items.length; count--;
                            notFull.signal();
                            return x;
                        } finally { lock.unlock(); }
                    }

                    public static void main(String[] args) throws Exception {
                        Thread producer = new Thread(() -> {
                            try { for (int i = 1; i <= 5; i++) put(i); } catch (InterruptedException e) { }
                        });
                        producer.start();
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < 5; i++) sb.append(take());
                        producer.join();
                        System.out.println(sb);
                    }
                }
                """, ["12345", "15", "It varies, e.g. 21435", "It deadlocks once the buffer is full"], 0,
                    "A single producer and a FIFO circular buffer keep order. When the 2-slot buffer is full, put waits on notFull until take signals it."),
            concept("Which statement about `Semaphore(10)` guarding calls to a partner API is true?",
                    ["It limits calls in flight to 10, but not calls per second", "It limits calls to 10 per second",
                     "It queues calls in strict FIFO order by default", "It replaces the need for timeouts"], 0,
                    "A semaphore bounds concurrency. If each call takes 10 ms, 10 permits still allow about 1,000 calls per second. A rate limit needs a token bucket or window."),
            concept("A report job takes 3 to 7 minutes and should run again 5 minutes after each run finishes. Which call fits?",
                    ["scheduleWithFixedDelay(job, 0, 5, MINUTES)", "scheduleAtFixedRate(job, 0, 5, MINUTES)", "schedule(job, 5, MINUTES)", "new Timer().schedule(job, 5 * 60_000)"], 0,
                    "Fixed delay measures from the end of each run. Fixed rate would start the next run right after a slow one finishes; schedule runs only once."),
            review("An AI wrote this rate limiter for a multi-threaded API gateway. What's wrong?", """
                class Limiter {
                    private int tokens = 100;
                    private long last = System.nanoTime();
                    boolean allow() {
                        refill();
                        if (tokens > 0) { tokens--; return true; }
                        return false;
                    }
                    private void refill() { /* adds tokens based on elapsed time */ }
                }
                """, ["Line 4: allow() isn't synchronized, so concurrent calls race on tokens and last and can over-admit",
                      "Line 3: nanoTime can't measure elapsed time", "Line 6: tokens should start at 0", "Nothing is wrong"], 0,
                   "Check-then-act on shared fields needs a lock (or an AtomicLong CAS loop). Two threads can both see tokens == 1 and both pass."),
            review("An AI wrote this test for a thread-safe counter. Why is it flaky?", """
                @Test void countsAll() throws Exception {
                    Counter c = new Counter();
                    for (int i = 0; i < 8; i++)
                        new Thread(() -> { for (int j = 0; j < 1000; j++) c.inc(); }).start();
                    Thread.sleep(100);
                    assertEquals(8000, c.get());
                }
                """, ["Line 5: sleep doesn't guarantee the threads finished (or that their writes are visible); join them or use a latch",
                      "Line 6: assertEquals can't compare ints", "Line 3: 8 threads is too many for a test", "Nothing is wrong"], 0,
                   "On a slow CI machine 100 ms isn't enough. join() or a latch waits exactly as long as needed and creates the happens-before edge."),
            scenario("A nightly settlement sync scheduled with `scheduleAtFixedRate` ran fine for weeks, then stopped. No errors in the logs, and the JVM is still up. What happened most likely?",
                     ["One run threw an exception, which cancelled all later runs; the error sits unread in the ScheduledFuture", "The scheduler thread got garbage collected",
                      "Fixed-rate tasks expire after 30 days", "The system clock changed and the job paused"], 0,
                     "Periodic tasks stop for good after an uncaught exception, silently. Catch and log inside the task body."),
            fill("Fill in the blank so refill never overflows the bucket. It prints `TTF`.", """
                long capacity = 2;
                double tokens = 0;
                double refill = 5;
                tokens = Math.____(capacity, tokens + refill);
                StringBuilder sb = new StringBuilder();
                for (int i = 0; i < 3; i++) {
                    if (tokens >= 1) { tokens--; sb.append("T"); } else sb.append("F");
                }
                System.out.println(sb);
                """, ["min", "max", "abs"], 0,
                 "Tokens are capped at capacity, so take the smaller value. max would give 5 tokens (TTT); Math.abs takes one argument.", expect="TTF"),
            order("Put the lines in order: a start gate releases 4 threads at once, main waits for all, then checks the count. It prints `4000`.", [
                "var start = new java.util.concurrent.CountDownLatch(1);",
                "var hits = new java.util.concurrent.atomic.AtomicInteger();",
                "List<Thread> ts = IntStream.range(0, 4).mapToObj(i -> new Thread(() -> { try { start.await(); } catch (InterruptedException e) { } for (int j = 0; j < 1000; j++) hits.incrementAndGet(); })).toList();",
                "ts.forEach(Thread::start);",
                "start.countDown();",
                "for (Thread t : ts) t.join();",
                "System.out.println(hits.get());",
            ], "Create the gate and counter, build and start the workers (they wait at the gate), open the gate, join them all, then assert.", expect="4000"),
        ],
        hook=hook(
            "A token bucket is a toll plaza that issues passes: a pass drops into the box every second, the box holds only a few, and each car needs one to cross. A rush of cars uses up the stored passes, then has to wait for new ones.",
            "Concurrency limits say how many at once; rate limits say how many per second.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/ScheduledExecutorService.html",
    ),
    topic(
        "java-conc-reactive", "Reactive streams and non-blocking services", "mastery", 2, 6, 34,
        covers=[
            "The Reactive Streams interfaces (Publisher, Subscriber, Subscription, Processor; java.util.concurrent.Flow) and back-pressure with request(n)",
            "Project Reactor: Mono (0..1) and Flux (0..N), nothing happens until subscribe, map vs flatMap vs concatMap, publishOn vs subscribeOn",
            "Spring WebFlux (event loop, non-blocking end to end) vs Spring MVC (thread per request)",
            "When virtual threads make reactive unnecessary, and where reactive still wins (streaming, back-pressure, fan-out)",
            "Debugging reactive chains: checkpoint, log, Hooks.onOperatorDebug, the debug agent, BlockHound",
            "Interview questions on blocking vs non-blocking and sync vs async, including block() on an event loop",
        ],
        brief=md("""
            - **Reactive Streams** (in the JDK as `java.util.concurrent.Flow`): `Publisher`, `Subscriber`, `Subscription`, `Processor`.
            - **Back-pressure**: the subscriber calls `request(n)` and the publisher never sends more than requested.
            - Reactor's `Mono` emits 0 or 1 item, `Flux` 0 to N. Nothing runs until someone **subscribes**.
            - `map` is synchronous, `flatMap` runs inner publishers concurrently (order not kept), `concatMap` keeps order.
            - **WebFlux** runs on a few event-loop threads, so every call must be non-blocking (WebClient, R2DBC). **MVC** gives each request a thread.
            - With Java 21 virtual threads, plain blocking MVC code scales for most CRUD services. Reactive still shines for streams and back-pressure.
            - Debug with `checkpoint()`, `log()` and BlockHound.
            - **Trap:** `Mono.just(callBank())` calls the bank right away, even if nobody subscribes. Use `Mono.fromCallable(() -> callBank())`.
        """),
        deep=md("""
            ### The four interfaces
            Reactive Streams (2015) is a tiny standard so libraries (Reactor, RxJava, Akka Streams) can interoperate. Java 9 copied it into `java.util.concurrent.Flow`:
            ```java
            interface Publisher<T>   { void subscribe(Subscriber<? super T> s); }
            interface Subscriber<T>  { void onSubscribe(Subscription s); void onNext(T item);
                                       void onError(Throwable t); void onComplete(); }
            interface Subscription   { void request(long n); void cancel(); }
            interface Processor<T,R> extends Subscriber<T>, Publisher<R> { }
            ```
            The flow: `subscribe` → the publisher calls `onSubscribe(subscription)` → the subscriber calls `request(n)` → up to n `onNext` calls → at most one terminal `onError` or `onComplete`. Signals to one subscriber are serial, never concurrent. `request(0)` or a negative number is a spec violation and ends in `onError(IllegalArgumentException)`.

            **Back-pressure** is the point: a slow consumer (writing to a database) pulls at its own pace instead of being flooded by a fast producer (a Kafka topic). Without it, buffers grow until OutOfMemoryError. The JDK ships `SubmissionPublisher` as a simple buffered implementation.

            ### Project Reactor
            Spring's reactive library. `Mono<T>` is 0 or 1 value (like an async `Optional`), `Flux<T>` 0 to N values.
            ```java
            Flux.fromIterable(pnrs)
                .flatMap(pnr -> irctc.status(pnr), 16)      // up to 16 calls at once, results in any order
                .filter(s -> s.confirmed())
                .map(BookingStatus::summary)
                .timeout(Duration.ofSeconds(2))
                .onErrorResume(e -> Flux.empty())
                .subscribe(System.out::println);
            ```
            - A chain is a recipe. **Nothing happens until `subscribe()`** (or a framework subscribes for you). Each subscription reruns a cold publisher.
            - `Mono.just(x)` takes an already-computed value; `Mono.fromCallable(...)` or `Mono.defer(...)` delays the work until subscription.
            - `map` transforms each item synchronously; `flatMap` maps to a publisher and merges results as they arrive; `concatMap` does one at a time, keeping order.
            - `subscribeOn(scheduler)` decides where the source starts; `publishOn(scheduler)` moves everything **after** it to another scheduler. Wrap unavoidable blocking calls with `subscribeOn(Schedulers.boundedElastic())`.

            ### WebFlux vs MVC
            | | Spring MVC | Spring WebFlux |
            |---|---|---|
            | Model | thread per request (servlet) | event loop (Netty), few threads |
            | Code style | plain blocking | `Mono`/`Flux` chains |
            | Drivers | JDBC, RestClient | R2DBC, WebClient, reactive Mongo/Redis |
            | One blocking call | ties up one request thread | stalls an event loop and every request on it |
            | Debugging | normal stack traces | operator-heavy traces |

            In WebFlux, calling `.block()` on a Netty event-loop thread throws `IllegalStateException` ("block()/blockFirst()/blockLast() are blocking, which is not supported in thread reactor-http-nio-2"). A JDBC call inside `map` won't throw, but it freezes that event loop.

            ### Virtual threads changed the trade-off
            Reactive was adopted mainly to escape thread limits: handle 10,000 slow requests with 8 threads. Java 21 virtual threads give the same scalability for I/O-bound work while you keep blocking code, normal stack traces, try/catch and debuggers. For a typical REST + database service, **MVC on virtual threads** is now the simpler default.

            Reactive still wins for:
            - true **streams**: server-sent events, WebSockets, Kafka pipelines;
            - **back-pressure** between producer and consumer;
            - rich time and stream operators (`window`, `buffer`, `sample`, `retryWhen`, `zip`);
            - code bases already reactive end to end.

            ### Debugging reactive chains
            An exception's stack trace shows Reactor internals, not the line that built the chain. Tools:
            - `.checkpoint("after fare lookup")` adds a marker to error traces cheaply.
            - `.log()` prints every signal: `onSubscribe`, `request(n)`, `onNext`, `onError`.
            - `Hooks.onOperatorDebug()` records assembly stack traces for every operator. It's slow, so use it in development only; `ReactorDebugAgent` (reactor-tools) does it with less overhead.
            - **BlockHound** fails fast when blocking code runs on a non-blocking thread.

            ### Vocabulary interviewers test
            - **Synchronous vs asynchronous**: does the caller wait for the result, or get it later (callback, future)?
            - **Blocking vs non-blocking**: does the *thread* sit idle while waiting? An async API can still block a thread internally.
            - **Hot vs cold**: a cold publisher starts fresh per subscriber (an HTTP call); a hot one broadcasts whatever is happening now (stock ticks).

            Use it when: the data is a stream, or a team is already reactive. For request/response CRUD on Java 21, prefer MVC with virtual threads.
        """),
        interview=[
            card("What is back-pressure and how does Reactive Streams implement it?",
                 "It lets a slow consumer control how fast a producer sends. The subscriber calls `Subscription.request(n)`; the publisher may emit at most n items until more are requested, and `cancel()` stops it. Without it, a fast producer fills buffers until memory runs out.",
                 twists=["What should a publisher do if a subscriber calls `request(0)`?", "How does a Kafka consumer naturally get back-pressure?"]),
            card("Mono vs Flux, and what happens if you never subscribe?",
                 "Mono emits 0 or 1 item then completes; Flux emits 0 to N. A chain is only a description: if nothing subscribes, no source runs and no side effect happens, so a Mono returned from a method and ignored is a silent bug.",
                 twists=["Why does `Mono.just(sendSms())` send the SMS even if nobody subscribes?"], trap=True),
            card("flatMap vs concatMap in Reactor?",
                 "`flatMap` subscribes to inner publishers eagerly (up to a concurrency limit) and merges results as they arrive, so order isn't preserved. `concatMap` subscribes to one inner publisher at a time, preserving order at the cost of concurrency.",
                 twists=["You must process ledger entries for one account strictly in order. Which do you use?"]),
            card("What happens if you call a blocking JDBC method inside a WebFlux handler?",
                 "It runs on a Netty event-loop thread and blocks it, so every other request served by that loop stalls; with a handful of loops, throughput collapses. Use R2DBC, or move the call to `Schedulers.boundedElastic()` with `subscribeOn`. Calling `.block()` there throws IllegalStateException.",
                 twists=["Which tool can fail your tests when blocking code runs on a non-blocking thread?"], trap=True),
            card("With Java 21 virtual threads, is reactive programming still needed?",
                 "For typical request/response services, MVC on virtual threads gives similar scalability with simpler, debuggable code. Reactive still pays off for streaming (SSE, WebSockets, Kafka), back-pressure and rich stream operators, or when the stack is already reactive end to end.",
                 twists=["Name one thing a Flux pipeline gives you that a virtual thread doesn't."]),
            card("Explain synchronous vs asynchronous and blocking vs non-blocking.",
                 "Sync/async is about the caller: does it wait for the result or receive it later? Blocking/non-blocking is about the thread: does it sit idle while waiting? A Future obtained asynchronously becomes blocking the moment you call get().",
                 twists=["Is `CompletableFuture.supplyAsync(() -> jdbcQuery())` non-blocking?"]),
        ],
        checks=[
            predict("""
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) {
                        AtomicInteger sum = new AtomicInteger();
                        SubmissionPublisher<Integer> pub = new SubmissionPublisher<>();
                        CompletableFuture<Void> done = pub.consume(sum::addAndGet);
                        for (int i = 1; i <= 5; i++) pub.submit(i);
                        pub.close();
                        done.join();
                        System.out.println("sum " + sum.get());
                    }
                }
                """, ["sum 15", "sum 0", "A value up to 15 that varies", "Error: IllegalStateException"], 0,
                    "consume subscribes and requests everything. close() signals onComplete after the buffered items, and join() waits for that, so all five were added."),
            predict("""
                import java.util.*;
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        List<Integer> got = Collections.synchronizedList(new ArrayList<>());
                        CountDownLatch two = new CountDownLatch(2);
                        try (var pub = new SubmissionPublisher<Integer>()) {
                            pub.subscribe(new Flow.Subscriber<Integer>() {
                                public void onSubscribe(Flow.Subscription s) { s.request(2); }
                                public void onNext(Integer x) { got.add(x); two.countDown(); }
                                public void onError(Throwable e) { }
                                public void onComplete() { }
                            });
                            for (int i = 1; i <= 5; i++) pub.submit(i);
                            two.await();
                            Thread.sleep(100);
                            System.out.println("got " + got);
                        }
                    }
                }
                """, ["got [1, 2]", "got [1, 2, 3, 4, 5]", "got []", "Error: IllegalStateException"], 0,
                    "The subscriber asked for 2 items, so the publisher delivers exactly 2 and buffers the rest. That is back-pressure."),
            predict("""
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        CountDownLatch end = new CountDownLatch(1);
                        try (var pub = new SubmissionPublisher<Integer>()) {
                            pub.subscribe(new Flow.Subscriber<Integer>() {
                                public void onSubscribe(Flow.Subscription s) { s.request(0); }
                                public void onNext(Integer x) { System.out.println("item " + x); }
                                public void onError(Throwable e) { System.out.println(e.getClass().getSimpleName()); end.countDown(); }
                                public void onComplete() { System.out.println("complete"); end.countDown(); }
                            });
                            pub.submit(1);
                            end.await();
                        }
                    }
                }
                """, ["IllegalArgumentException", "item 1", "complete", "Nothing; it waits forever"], 0,
                    "The spec says request(n) with n <= 0 must end the stream with onError(IllegalArgumentException)."),
            predict("""
                import java.util.*;
                import java.util.concurrent.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        StringBuffer log = new StringBuffer();
                        CountDownLatch end = new CountDownLatch(1);
                        try (var pub = new SubmissionPublisher<String>()) {
                            pub.subscribe(new Flow.Subscriber<String>() {
                                Flow.Subscription sub;
                                public void onSubscribe(Flow.Subscription s) { sub = s; s.request(1); }
                                public void onNext(String x) { log.append(x).append(' '); sub.request(1); }
                                public void onError(Throwable e) { }
                                public void onComplete() { log.append("done"); end.countDown(); }
                            });
                            for (String s : List.of("UPI", "CARD", "NEFT")) pub.submit(s);
                        }
                        end.await();
                        System.out.println(log);
                    }
                }
                """, ["UPI CARD NEFT done", "UPI done", "done", "NEFT CARD UPI done"], 0,
                    "Requesting one more after each item is a pull loop. Signals to one subscriber arrive in order; closing the publisher (end of try) sends onComplete after the buffered items."),
            concept("In Reactor, what does this method do when called, if the caller ignores the returned Mono?",
                    ["Nothing at all: no subscription, so the HTTP call never happens", "Sends the audit event in the background",
                     "Throws because the Mono was not subscribed", "Blocks until the event is sent"], 0,
                    "Reactive chains are lazy. A Mono that nobody subscribes to does no work, which is why ignored return values are a common reactive bug.",
                    code="Mono<Void> audit(Event e) {\n    return webClient.post().uri(\"/audit\").bodyValue(e).retrieve().bodyToMono(Void.class);\n}"),
            concept("You need to call a rate-limited partner API for 1,000 items, at most 10 at a time, and the output order doesn't matter. Which Reactor operator fits?",
                    ["flatMap(item -> callPartner(item), 10)", "concatMap(item -> callPartner(item))", "map(item -> callPartner(item).block())", "Flux.just(callPartner(item))"], 0,
                    "flatMap with a concurrency argument keeps up to 10 inner calls in flight. concatMap runs one at a time, and block() inside map blocks the thread."),
            review("An AI wrote this WebFlux endpoint. What's the problem?", """
                @GetMapping("/fare/{pnr}")
                Mono<Fare> fare(@PathVariable String pnr) {
                    return Mono.just(pnr)
                        .map(p -> jdbcTemplate.queryForObject(SQL, Fare.class, p));
                }
                """, ["Line 4: a blocking JDBC call runs on the Netty event loop and stalls every request on it",
                      "Line 3: Mono.just can't hold a String", "Line 1: WebFlux doesn't support @GetMapping", "Nothing is wrong"], 0,
                   "Use a reactive driver (R2DBC), or wrap the call in Mono.fromCallable(...).subscribeOn(Schedulers.boundedElastic()). Or use MVC on virtual threads."),
            review("An AI wrote this to send an OTP only when the user exists. What's wrong?", """
                Mono<Void> sendOtpIfUser(String phone) {
                    return users.findByPhone(phone)
                        .flatMap(u -> Mono.just(sms.send(phone, otp())))
                        .then();
                }
                """, ["Line 3: Mono.just evaluates sms.send right away when the lambda runs, outside the reactive flow; use Mono.fromCallable or a reactive send",
                      "Line 2: findByPhone must return a Flux", "Line 4: then() discards the user and should be removed", "Nothing is wrong"], 0,
                   "Here sms.send runs eagerly inside flatMap and, if it blocks, it blocks the calling thread. fromCallable defers and isolates it, and retries resubscribe properly."),
            scenario("A team of four is building a new REST + PostgreSQL order service on Java 21 and Spring Boot 3. Nobody has used Reactor. Peak load is 3,000 concurrent requests, mostly waiting on the database. What do you recommend?",
                     ["Spring MVC with virtual threads enabled, JDBC, and a sized connection pool", "Spring WebFlux with R2DBC everywhere, since reactive is always faster",
                      "Spring MVC with a 3,000-thread platform pool", "Write a custom Netty server"], 0,
                     "Virtual threads handle thousands of waiting requests with plain blocking code the team already knows. WebFlux adds a learning curve for little gain here."),
            fill("Fill in the blank so the subscriber receives everything and it prints `sum 15`.", """
                import java.util.concurrent.*;
                import java.util.concurrent.atomic.*;

                public class Main {
                    public static void main(String[] args) throws Exception {
                        AtomicInteger sum = new AtomicInteger();
                        CountDownLatch end = new CountDownLatch(1);
                        try (var pub = new SubmissionPublisher<Integer>()) {
                            pub.subscribe(new Flow.Subscriber<Integer>() {
                                public void onSubscribe(Flow.Subscription s) { s.____(Long.MAX_VALUE); }
                                public void onNext(Integer x) { sum.addAndGet(x); }
                                public void onError(Throwable e) { }
                                public void onComplete() { end.countDown(); }
                            });
                            for (int i = 1; i <= 5; i++) pub.submit(i);
                        }
                        end.await();
                        System.out.println("sum " + sum.get());
                    }
                }
                """, ["request", "cancel", "onNext"], 0,
                 "request(Long.MAX_VALUE) means unbounded demand. cancel() takes no argument and Subscription has no onNext, so neither compiles.", expect="sum 15"),
            order("Put the lines in order: publish 1 to 4 to a consumer, close the stream, wait for completion and print the total `10`.", [
                "var sum = new java.util.concurrent.atomic.AtomicInteger();",
                "var pub = new java.util.concurrent.SubmissionPublisher<Integer>();",
                "var done = pub.consume(sum::addAndGet);",
                "for (int i = 1; i <= 4; i++) pub.submit(i);",
                "pub.close();",
                "done.join();",
                "System.out.println(sum.get());",
            ], "Subscribe the consumer before submitting, close to signal completion, then join the consume future so all items are counted before printing.", expect="10"),
        ],
        hook=hook(
            "Back-pressure is a chai stall with a token system: the counter brews only as many cups as tokens handed in. Without tokens, the stall keeps pouring until cups overflow the counter.",
            "The subscriber asks for n; the publisher sends at most n.",
        ),
        docs="https://docs.oracle.com/en/java/javase/21/docs/api/java.base/java/util/concurrent/Flow.html",
    ),
]

MEDIA = {
    "java-conc-threads": [
        diagram(
            "A thread's life",
            "start() moves a thread from NEW to RUNNABLE. It may block on a monitor, wait without or with a timeout, "
            "and returns to RUNNABLE before it can finish. TERMINATED is final: a thread never restarts.",
            [
                box("new", "NEW", 0, 1, "new Thread(r)", "muted"),
                box("run", "RUNNABLE", 2, 1, "running or ready", "accent"),
                box("blk", "BLOCKED", 2, 0, "waiting for a monitor", "object"),
                box("wait", "WAITING", 1, 2, "join(), wait(), park()", "object"),
                box("tw", "TIMED_WAITING", 3, 2, "sleep(ms), join(ms)", "object"),
                box("end", "TERMINATED", 4, 1, "run() returned", "name"),
            ],
            [
                arrow("new", "run", "start()"), arrow("run", "blk", "enter synchronized"), arrow("blk", "run", "lock free", True),
                arrow("run", "wait"), arrow("wait", "run", "notify / done", True),
                arrow("run", "tw"), arrow("tw", "run", "time up", True), arrow("run", "end"),
            ],
        ),
    ],
    "java-conc-locks": [
        diagram(
            "ConcurrentHashMap writes",
            "An insert into an empty bin is a single CAS. A collision locks only that bin's first node, "
            "so writers to other bins and all readers carry on.",
            [
                box("put", "put(k, v)", 0, 1, "hash picks a bin", "name"),
                box("empty", "bin empty?", 1, 1, None, "plain"),
                box("cas", "CAS new node", 2, 0, "no lock", "accent"),
                box("sync", "lock bin head", 2, 2, "synchronized(first)", "object"),
                box("list", "append or replace", 3, 2, "list or tree", "plain"),
                box("tree", "treeify at 8", 4, 2, "if table >= 64", "muted"),
                box("get", "get(k)", 3, 0, "volatile read, no lock", "accent"),
            ],
            [
                arrow("put", "empty"), arrow("empty", "cas", "yes"), arrow("empty", "sync", "no"),
                arrow("sync", "list"), arrow("list", "tree", None, True),
            ],
        ),
    ],
    "java-conc-executors": [
        diagram(
            "Where a submitted task goes",
            "ThreadPoolExecutor fills core threads first, then the queue, and grows towards max only when the queue is full. "
            "With max busy and the queue full, the rejection policy decides.",
            [
                box("sub", "submit(task)", 0, 1, None, "name"),
                box("core", "core thread free?", 1, 1, "or below core size", "plain"),
                box("run1", "run on a thread", 1, 0, None, "accent"),
                box("q", "queue has room?", 2, 1, None, "plain"),
                box("enq", "wait in queue", 2, 0, None, "object"),
                box("max", "below max threads?", 3, 1, None, "plain"),
                box("grow", "start extra thread", 3, 0, None, "accent"),
                box("rej", "rejection policy", 4, 1, "Abort, CallerRuns...", "muted"),
            ],
            [
                arrow("sub", "core"), arrow("core", "run1", "yes"), arrow("core", "q", "no"),
                arrow("q", "enq", "yes"), arrow("q", "max", "no"), arrow("max", "grow", "yes"), arrow("max", "rej", "no"),
            ],
        ),
    ],
    "java-conc-virtual": [
        diagram(
            "Virtual threads on carriers",
            "Many virtual threads share a few carrier threads. A virtual thread that blocks on I/O unmounts and waits on the heap, "
            "so its carrier runs another one. In Java 21, blocking inside synchronized pins the carrier instead.",
            [
                box("v1", "virtual thread 1", 0, 0, "running", "accent"),
                box("v2", "virtual thread 2", 0, 1, "running", "accent"),
                box("v3", "virtual thread 3", 0, 2, "waiting on HTTP", "muted"),
                box("v4", "virtual thread 4", 0, 3, "waiting on DB", "muted"),
                box("c1", "carrier 1", 2, 0, "platform thread", "object"),
                box("c2", "carrier 2", 2, 1, "platform thread", "object"),
                box("heap", "heap", 2, 3, "parked stacks", "plain"),
                box("os", "OS threads", 4, 1, "one per carrier", "name"),
            ],
            [
                arrow("v1", "c1", "mounted"), arrow("v2", "c2", "mounted"),
                arrow("v3", "heap", "unmounted", True), arrow("v4", "heap", "unmounted", True),
                arrow("c1", "os"), arrow("c2", "os"),
            ],
        ),
    ],
    "java-conc-problems": [
        diagram(
            "A deadlock cycle",
            "Each thread holds one lock and waits for the other's. Taking locks in one global order (lower id first) "
            "makes this cycle impossible.",
            [
                box("t1", "Thread 1", 0, 1, "transfer(ravi, priya)", "name"),
                box("l1", "lock: ravi", 2, 0, None, "object"),
                box("l2", "lock: priya", 2, 2, None, "object"),
                box("t2", "Thread 2", 4, 1, "transfer(priya, ravi)", "name"),
            ],
            [
                arrow("t1", "l1", "holds"), arrow("t1", "l2", "waits for", True),
                arrow("t2", "l2", "holds"), arrow("t2", "l1", "waits for", True),
            ],
        ),
    ],
    "java-conc-reactive": [
        diagram(
            "Back-pressure in Reactive Streams",
            "The subscriber pulls: it asks for n items through its Subscription, and the publisher sends at most n onNext signals, "
            "then one onComplete or onError.",
            [
                box("pub", "Publisher", 0, 1, "fast source", "name"),
                box("subn", "Subscription", 2, 0, "request(n), cancel()", "accent"),
                box("subr", "Subscriber", 4, 1, "slow consumer", "object"),
                box("sig", "onNext x n", 2, 2, "then onComplete", "plain"),
            ],
            [
                arrow("pub", "subn", "onSubscribe"), arrow("subr", "subn", "request(2)"),
                arrow("pub", "sig"), arrow("sig", "subr"),
            ],
        ),
    ],
}

from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 9,
    "id": "cpp-conc",
    "title": "Concurrency and the memory model",
    "goal": "Write correct multithreaded C++ and explain atomics, memory ordering and data races.",
}

# A small hand-written generator (std::generator is C++23), reused by the coroutine checks.
GEN = r"""
#include <coroutine>
#include <exception>
#include <iostream>
#include <utility>
template <class T>
class Generator {
public:
    struct promise_type {
        T current{};
        Generator get_return_object() { return Generator{std::coroutine_handle<promise_type>::from_promise(*this)}; }
        std::suspend_always initial_suspend() noexcept { return {}; }
        std::suspend_always final_suspend() noexcept { return {}; }
        std::suspend_always yield_value(T v) { current = std::move(v); return {}; }
        void return_void() {}
        void unhandled_exception() { std::terminate(); }
    };
    explicit Generator(std::coroutine_handle<promise_type> h) : h_(h) {}
    Generator(Generator&& o) noexcept : h_(std::exchange(o.h_, {})) {}
    ~Generator() { if (h_) h_.destroy(); }
    bool next() { h_.resume(); return !h_.done(); }
    T value() const { return h_.promise().current; }
private:
    std::coroutine_handle<promise_type> h_;
};
""".strip("\n")


def with_gen(body: str) -> str:
    return GEN + "\n" + md(body)


TOPICS = [
    # ------------------------------------------------------------------ threads
    topic(
        "cpp-conc-threads", "std::thread, join and detach", "core", 3, 5, 24,
        covers=[
            "creating threads and passing arguments (copied by default, std::ref for references)",
            "join vs detach, and std::jthread (C++20) with stop tokens",
            "thread lifetime and exceptions: a joinable thread's destructor calls std::terminate",
            "an exception escaping the thread function terminates the program",
            "std::thread::hardware_concurrency is a hint and may be 0",
            "thread_local storage",
            "why threads are expensive to create",
        ],
        brief=md(r"""
            - `std::thread t(f, a, b);` starts `f(a, b)` on a new OS thread right away.
            - Arguments are **copied** into the thread. To pass a reference, wrap it: `std::thread t(add, std::ref(total));`.
            - Before a `std::thread` object dies you must call `join()` (wait for it) or `detach()` (let it run alone). Otherwise its destructor calls **`std::terminate`**.
            - `std::jthread` (C++20) joins in its destructor and can be asked to stop through a `std::stop_token`. Prefer it.
            - An exception that escapes the thread function also calls `std::terminate`. Catch inside and hand it over with `std::exception_ptr` or a `std::future`.
            - `std::thread::hardware_concurrency()` is a hint and may return `0`.
            - `thread_local int n;` gives every thread its own `n`.
            - Creating a thread costs a system call, a stack and scheduler work: reuse threads, don't spawn one per tiny job.
            - **Trap:** `detach()` plus a lambda that captures a local by reference: the function returns, the local dies, the thread reads garbage.
        """),
        deep=md(r"""
            ### Starting a thread
            A `std::thread` takes any callable plus its arguments and starts running it immediately on a new operating-system thread.

            ```cpp
            #include <iostream>
            #include <thread>
            #include <vector>

            void add(int& total, int amount) { total += amount; }

            int main() {
                int total = 0;
                std::thread t(add, std::ref(total), 50);   // without std::ref: compile error
                t.join();                                  // wait; now t's writes are visible
                std::cout << total << "\n";                // 50
            }
            ```

            The constructor **decay-copies** every argument into storage owned by the new thread, then calls the function with those copies. That is why a plain `int&` parameter refuses to bind: the copy is a temporary. `std::ref` wraps the reference so the copy is a reference wrapper. Move-only arguments work: `std::thread t(consume, std::move(buffer));`.

            A subtle copy trap: `std::thread t(log_line, buf);` where `buf` is a `char[]` and `log_line` takes `std::string`. The pointer is copied, and the conversion to `std::string` happens later **inside the new thread**. If the caller's buffer is gone by then, the thread reads freed memory. Convert first: `std::thread t(log_line, std::string(buf));`.

            ### join, detach and terminate
            A `std::thread` object is **joinable** while it represents a running (or finished but not joined) thread. Its destructor checks this: destroying a joinable thread calls `std::terminate`. The committee chose a crash over a silent implicit join or detach, both of which hide bugs.

            - `join()` blocks until the thread finishes. Everything the thread did **happens before** `join()` returns, so reading its results afterwards is safe.
            - `detach()` cuts the link; the thread keeps running on its own and nobody can wait for it. Detached threads must not touch anything that can die before them, and they are still killed when `main` returns. In practice, avoid `detach`.

            The danger shows up with exceptions: if code between creating `t` and calling `t.join()` throws, `t` is destroyed while joinable and the program dies. RAII fixes it.

            ### std::jthread (C++20)
            `std::jthread` is a `std::thread` that **joins in its destructor** and carries a stop source. If the callable takes a `std::stop_token` as its first parameter, the jthread passes one in:

            ```cpp
            std::jthread worker([](std::stop_token st) {
                while (!st.stop_requested()) { poll_prices(); }
            });
            // ... later, or automatically in ~jthread():
            worker.request_stop();   // then the destructor joins
            ```

            Stopping is cooperative: the thread must check the token. `std::stop_callback` runs a function when stop is requested, and `std::condition_variable_any::wait` has an overload that wakes on a stop request.

            ### Exceptions inside a thread
            An exception that leaves the thread's top-level function calls `std::terminate`; it never reaches the code that created the thread. To report failure, catch inside and store `std::current_exception()` into a `std::exception_ptr`, then `std::rethrow_exception` it in the joining thread after `join()`. `std::async` and `std::promise` do exactly this for you.

            ### How many threads?
            `std::thread::hardware_concurrency()` returns the number of hardware threads (cores times SMT) as a **hint**; it may be `0` when unknown, so write `std::max(1u, std::thread::hardware_concurrency())`. In containers it may report the host's cores, not your CPU quota. CPU-bound work gains nothing beyond that count; I/O-bound work is better served by async I/O than by thousands of threads.

            ### thread_local
            `thread_local` gives each thread its own instance of a variable, created on first use in that thread (for block-scope variables) and destroyed when the thread exits. Uses: per-thread random generators, scratch buffers, error codes like `errno`, per-thread counters merged at the end.

            ### Why threads are expensive
            Creating a thread asks the kernel for a new schedulable task (`clone` on Linux), reserves a stack (8 MB of virtual memory by default with glibc), and sets up thread-local storage. That costs on the order of tens of microseconds, and every running thread adds context-switch and cache pressure. A server that spawns a thread per request falls over under load; a fixed **thread pool** sized near the core count, fed by a queue, does not.

            Use it when: you have a few long-lived, independent jobs (a market-data reader, a logger, a worker per core). For many small jobs, use a pool or `std::async`.
        """),
        interview=[
            card("What happens if a `std::thread` object is destroyed without `join()` or `detach()`?",
                 "Its destructor sees that it is still joinable and calls `std::terminate`, killing the program. The same happens if you move-assign a new thread into one that is still joinable. `std::jthread` avoids this by joining in its destructor.",
                 twists=["An exception is thrown between creating `t` and `t.join()`. What happens and how do you fix it?",
                         "Why didn't the committee make `~thread()` just join automatically?"], trap=True),
            card("How do you pass a variable by reference to a thread function?",
                 "Wrap it in `std::ref` (or `std::cref`). The thread constructor copies its arguments, so without the wrapper the function would get a temporary copy, and a non-const `T&` parameter won't even compile.",
                 twists=["`std::thread t(f, buf);` where `buf` is a `char[]` and `f` takes `std::string`. What can go wrong?"]),
            card("What does `std::jthread` add over `std::thread`?",
                 "It joins automatically in its destructor and owns a `std::stop_source`. If the callable's first parameter is a `std::stop_token`, it gets one, so the thread can check `stop_requested()` and exit cleanly when `request_stop()` is called.",
                 twists=["Does `request_stop()` interrupt a thread blocked in `sleep_for`?"]),
            card("How do you get an exception from a worker thread back to the caller?",
                 "Catch it inside the thread, store `std::current_exception()` in a `std::exception_ptr`, join, then `std::rethrow_exception` in the caller. `std::promise::set_exception` and `std::async` wrap this pattern in a future.",
                 twists=["What happens if you don't catch it inside the thread?"]),
            card("Why not create one thread per incoming request?",
                 "Each thread costs a kernel task, a stack reservation and scheduler time, typically tens of microseconds to create, and thousands of them thrash the scheduler and caches. Use a fixed pool near the core count with a work queue, or async I/O for many idle connections.",
                 twists=["`hardware_concurrency()` returns 0. Is that a bug?"]),
        ],
        checks=[
            predict(r"""
                #include <iostream>
                #include <thread>
                void add(int& total, int amount) { total += amount; }
                int main() {
                    int total = 0;
                    std::thread t(add, total, 50);
                    t.join();
                    std::cout << total << "\n";
                }
                """, ["Error: CompileError", "50", "0"], 0,
                    "The thread stores a copy of `total`, which is passed as an rvalue; a non-const `int&` can't bind to it, so this fails to compile. Use `std::ref(total)`."),
            fill("Fill in the blank so the program prints `60`.", r"""
                #include <iostream>
                #include <thread>
                void add(int& total, int amount) { total += amount; }
                int main() {
                    int total = 10;
                    std::thread t(add, ____, 50);
                    t.join();
                    std::cout << total << "\n";
                }
                """, ["std::ref(total)", "total", "&total"], 0,
                 "`std::ref` makes the thread hold a reference wrapper, so `add` writes the caller's variable. A plain copy won't bind to `int&` and a pointer is the wrong type.", expect="60"),
            predict(r"""
                #include <iostream>
                #include <thread>
                int main() {
                    std::thread t([] {});
                }
                """, ["Error: RuntimeError", "", "Error: CompileError"], 0,
                    "`t` is still joinable when it goes out of scope, so its destructor calls `std::terminate` and the program aborts."),
            predict(r"""
                #include <iostream>
                #include <thread>
                int main() {
                    int fare = 0;
                    {
                        std::jthread t([&] { fare = 120; });
                    }
                    std::cout << fare << "\n";
                }
                """, ["120", "0", "Error: RuntimeError"], 0,
                    "`std::jthread` joins in its destructor at the closing brace, and the join makes the write visible to `main`."),
            predict(r"""
                #include <iostream>
                #include <thread>
                #include <atomic>
                int main() {
                    std::atomic<int> ticks{0};
                    std::jthread t([&](std::stop_token st) {
                        while (!st.stop_requested()) { ticks = 1; }
                    });
                    while (ticks == 0) {}
                    t.request_stop();
                    t.join();
                    std::cout << "stopped " << ticks << "\n";
                }
                """, ["stopped 1", "stopped 0", "Error: Timeout"], 0,
                    "The jthread passes its stop token to the lambda. After `request_stop()` the loop sees it and exits, so `join()` returns."),
            predict(r"""
                #include <exception>
                #include <iostream>
                #include <stdexcept>
                #include <thread>
                int main() {
                    std::exception_ptr err;
                    std::thread t([&] {
                        try { throw std::runtime_error("bank timeout"); }
                        catch (...) { err = std::current_exception(); }
                    });
                    t.join();
                    try { if (err) std::rethrow_exception(err); }
                    catch (const std::exception& e) { std::cout << e.what() << "\n"; }
                }
                """, ["bank timeout", "Error: std::runtime_error", "Error: RuntimeError"], 0,
                    "The thread catches its own exception and parks it in an `exception_ptr`. After `join()` the main thread rethrows and handles it."),
            predict(r"""
                #include <iostream>
                #include <thread>
                thread_local int calls = 0;
                void work(int& out) {
                    for (int i = 0; i < 3; ++i) ++calls;
                    out = calls;
                }
                int main() {
                    int a = 0, b = 0;
                    std::thread t1(work, std::ref(a));
                    std::thread t2(work, std::ref(b));
                    t1.join();
                    t2.join();
                    std::cout << a << " " << b << " " << calls << "\n";
                }
                """, ["3 3 0", "6 6 0", "3 6 6", "3 3 6"], 0,
                    "Each thread has its own `calls`, starting at 0. Both count to 3; the main thread's copy was never touched."),
            review("An AI wrote this to score four exam sections in parallel. What's wrong?", r"""
                #include <thread>
                #include <vector>
                int score(int section);
                std::vector<int> score_all() {
                    std::vector<int> results(4);
                    std::vector<std::thread> pool;
                    for (int i = 0; i < 4; ++i)
                        pool.emplace_back([&] { results[i] = score(i); });
                    for (auto& t : pool) t.join();
                    return results;
                }
                """, ["Line 8: `[&]` captures the loop counter `i` by reference, so threads race on it and may read 4 (out of bounds); capture `i` by value",
                      "Line 5: results must be a std::array", "Line 9: join must be called inside the first loop", "Nothing is wrong"], 0,
                     "All four lambdas share one `i` that the loop keeps changing. Write `[&results, i]` so each thread gets its own index."),
            review("An AI wrote this to send a receipt in the background. What's the bug?", r"""
                #include <string>
                #include <thread>
                void send_sms(const std::string& to, const std::string& text);
                void on_payment(const std::string& phone) {
                    std::string text = "Paid Rs 450 to Sharma Kirana";
                    std::thread([&] { send_sms(phone, text); }).detach();
                }
                """, ["Line 6: the detached thread uses `phone` and `text` by reference after on_payment returns and they are destroyed",
                      "Line 6: detach() is not allowed on a temporary thread", "Line 5: the string should be const", "Nothing is wrong"], 0,
                     "Once `on_payment` returns, `text` is destroyed and `phone` may be too, but the thread may still be running. Capture copies (`[phone, text]`) or, better, hand the job to a long-lived worker."),
            scenario("A payments API spawns a new `std::thread` for every incoming request and detaches it. At 20,000 requests per second, latency spikes and memory climbs. What's the fix?",
                     ["Use a fixed pool of worker threads (about the core count) pulling requests from a queue",
                      "Call join() instead of detach() in the request handler",
                      "Mark the handler thread_local", "Raise the thread stack size"], 0,
                     "Thread creation and scheduling are the bottleneck. A pool reuses a few threads; joining in the handler would just make every request synchronous."),
            concept("`std::thread::hardware_concurrency()` returns `0`. What does that mean?",
                    ["The count couldn't be determined; fall back to a sensible default such as 1 or 2",
                     "The machine has no free cores right now", "Threads are disabled in this build", "Every thread will run on core 0"], 0,
                    "The value is only a hint and 0 means unknown. Code that divides work by it must guard against 0."),
            order("Put the lines in order so the program prints `sum 15`.", [
                "int sum = 0;",
                "std::thread t([&sum] { for (int i = 1; i <= 5; ++i) sum += i; });",
                "t.join();",
                "std::cout << \"sum \" << sum << \"\\n\";",
            ], "The thread must be joined before `main` reads `sum`: the join both waits and makes the thread's writes visible.", expect="sum 15"),
        ],
        hook=hook(
            "Hiring a delivery rider for one parcel is slow: paperwork, a bike, a phone. A thread is that rider. And before the shop closes you must either wait for every rider to return (join) or let them go off the books (detach); forgetting both is how the shop gets shut down (terminate).",
            "Every std::thread must be joined or detached; prefer jthread, which joins for you.",
        ),
        docs="https://en.cppreference.com/w/cpp/thread/thread",
    ),
    # ------------------------------------------------------------------ mutex
    topic(
        "cpp-conc-mutex", "Mutexes, locks and deadlocks", "interview", 3, 5, 28,
        covers=[
            "a data race (two threads, same memory, at least one write, no synchronisation) is undefined behaviour",
            "std::mutex with lock_guard, unique_lock and scoped_lock (RAII locking)",
            "deadlock: the four conditions, lock ordering, and std::scoped_lock / std::lock for several mutexes",
            "shared_mutex with shared_lock for many readers and one writer",
            "recursive_mutex and why it is a design smell",
            "lock granularity: short critical sections, never block or call unknown code while holding a lock",
            "never let a reference or pointer to protected data escape the lock",
        ],
        brief=md(r"""
            - A **data race** is two threads touching the same memory, at least one writing, with no synchronisation. It is **undefined behaviour**, not just a wrong number.
            - Guard shared data with a `std::mutex`, and lock it through RAII so an exception can't leave it locked:
              - `std::lock_guard` locks for the whole scope.
              - `std::unique_lock` can unlock early, defer, try, move, and works with condition variables.
              - `std::scoped_lock` (C++17) locks **several** mutexes at once without deadlock.
            - **Deadlock**: thread A holds X and wants Y, thread B holds Y and wants X. Fix with a fixed global lock order or `std::scoped_lock(x, y)`.
            - `std::shared_mutex`: many readers (`std::shared_lock`) or one writer (`std::unique_lock`).
            - `std::recursive_mutex` lets one thread relock; needing it usually means the locking design is muddled.
            - Keep critical sections short: no I/O, sleeps or callbacks inside.
            - **Trap:** returning a reference to guarded data. The lock ends at `return`; the caller then reads unprotected memory.
        """),
        deep=md(r"""
            ### Why a race is UB, not just a wrong total
            The C++ memory model says: if two threads access the same memory location, at least one writes, and neither access **happens before** the other, the program has a data race and its behaviour is undefined. The compiler is allowed to assume your code is race-free. It may keep a variable in a register across a loop, split a 64-bit store into two halves, or invent a temporary store. So `++count` from two threads can lose updates, but a plain `bool done` flag polled in a loop can also spin forever because the load was hoisted out of the loop.

            ### Mutex plus RAII
            A `std::mutex` lets one thread at a time into a **critical section**. Unlocking it makes everything written inside visible to the next thread that locks it. Never call `lock()`/`unlock()` by hand: an early `return` or exception skips the unlock and the next thread waits forever.

            ```cpp
            #include <iostream>
            #include <mutex>
            #include <thread>
            #include <vector>

            int main() {
                std::mutex m;
                long upi_count = 0;
                std::vector<std::jthread> workers;
                for (int w = 0; w < 4; ++w)
                    workers.emplace_back([&] {
                        for (int i = 0; i < 100000; ++i) {
                            std::lock_guard<std::mutex> lk(m);   // unlocks at the brace
                            ++upi_count;
                        }
                    });
                workers.clear();                 // jthreads join here
                std::cout << upi_count << "\n";  // always 400000
            }
            ```

            | Lock type | Use it for |
            |---|---|
            | `lock_guard` | one mutex, locked for the whole scope, zero overhead |
            | `unique_lock` | unlock early, `std::defer_lock`, `std::try_to_lock`, timed locks, moving the lock, condition variables |
            | `scoped_lock` | one or more mutexes; with several it uses a deadlock-avoidance algorithm |
            | `shared_lock` | the reader side of a `shared_mutex` |

            ### Deadlock
            A deadlock needs four things at once: mutual exclusion, **hold and wait** (holding one lock while waiting for another), no preemption, and a **circular wait**. Break any one and it can't happen. In practice you break the circle:

            ```cpp
            void transfer(Account& from, Account& to, int amount) {
                std::scoped_lock lk(from.m, to.m);   // locks both, in a safe way
                from.balance -= amount;
                to.balance   += amount;
            }
            ```

            Locking `from.m` then `to.m` by hand deadlocks when one thread runs `transfer(a, b)` while another runs `transfer(b, a)`. Alternatives: always lock in one global order (for example by account id), or use `std::lock(m1, m2)` and then adopt them with `std::lock_guard<std::mutex>(m1, std::adopt_lock)`. Also watch for a thread waiting on itself: locking a `std::mutex` it already owns is undefined behaviour (in practice, a hang).

            Other deadlock sources: calling a callback or virtual function while holding a lock (the callee may take another lock), and joining a thread while holding a lock that thread needs.

            ### Readers and writers
            A price table read on every order but updated once a second suits `std::shared_mutex`:

            ```cpp
            mutable std::shared_mutex m;
            std::unordered_map<std::string, double> prices;

            double get(const std::string& s) const {
                std::shared_lock lk(m);            // many readers at once
                return prices.at(s);               // copy out, then unlock
            }
            void set(const std::string& s, double p) {
                std::unique_lock lk(m);            // one writer, no readers
                prices[s] = p;
            }
            ```

            A shared mutex is heavier than a plain one; with short critical sections and few cores a plain `std::mutex` often wins. Measure before switching.

            ### recursive_mutex
            `std::recursive_mutex` counts how many times the owning thread locked it, so a public method can call another public method that also locks. It hides the real problem: you lost track of which code holds which lock, and the invariant may be half-updated when the inner call runs. The clean fix is a private `_unlocked` helper that assumes the lock is held, called by public methods that lock once.

            ### Granularity
            - **Too coarse** (one global lock for everything): threads queue up and you get one core's worth of throughput.
            - **Too fine** (a lock per field): more lock/unlock cost, and invariants spanning fields break.
            - Do the slow work outside: build the message, then lock only to push it into the queue. Never hold a lock across I/O, `sleep`, a network call or user callbacks.
            - Return copies, not references, from guarded getters.

            Use it when: shared mutable state is touched by more than one thread and an atomic can't express the whole invariant.
        """),
        interview=[
            card("What is a data race and why is it worse than a wrong answer?",
                 "Two threads access the same memory location without synchronisation and at least one writes. The standard makes that undefined behaviour, so the optimiser may cache, tear or reorder accesses: you can get torn values, infinite loops or code that only breaks at `-O2`.",
                 twists=["Two threads only read a shared `std::vector` that nobody writes. Is that a race?",
                         "Is `++x` on a `volatile int` from two threads safe?"], trap=True),
            card("Compare `lock_guard`, `unique_lock` and `scoped_lock`.",
                 "`lock_guard` locks one mutex for its scope and nothing else. `unique_lock` is movable and can defer, try, time out and unlock early; condition variables need it. `scoped_lock` (C++17) takes any number of mutexes and locks them all without deadlock; with one mutex it behaves like `lock_guard`.",
                 twists=["Why does `std::condition_variable::wait` take a `unique_lock` and not a `lock_guard`?"]),
            card("How do you prevent deadlock when a function needs two locks?",
                 "Remove the circular wait: lock both with `std::scoped_lock(a, b)` (or `std::lock`), or always acquire locks in one global order, for example by id. Also never call unknown code or block on another thread while holding a lock.",
                 twists=["`transfer(a, b)` and `transfer(b, a)` run at once and the program hangs. Explain exactly why.",
                         "Name the four conditions for deadlock and which one lock ordering breaks."]),
            card("When would you use `std::shared_mutex`?",
                 "When reads vastly outnumber writes and the read section is long enough to benefit from running in parallel: readers take `std::shared_lock`, writers `std::unique_lock`. It costs more per lock than `std::mutex`, so for tiny sections a plain mutex can be faster.",
                 twists=["Can a reader upgrade its `shared_lock` to a write lock in place?"]),
            card("Why is `std::recursive_mutex` considered a smell?",
                 "It hides that you have lost track of who holds the lock, and the inner call may run while the invariant is half-updated. Split the code into public methods that lock once and private helpers that assume the lock is held.",
                 twists=["What happens if a thread locks a plain `std::mutex` twice?"]),
            card("This getter locks a mutex and returns `const std::vector<Order>&`. What's wrong?",
                 "The lock is released when the function returns, but the caller keeps reading the vector through the reference while other threads may modify it: a data race. Return a copy, or take a callback that runs under the lock (and keep that callback short).",
                 twists=["Is returning a `std::string_view` into guarded data any better?"], trap=True),
        ],
        checks=[
            predict(r"""
                #include <iostream>
                #include <mutex>
                #include <thread>
                #include <vector>
                int main() {
                    std::mutex m;
                    long count = 0;
                    {
                        std::vector<std::jthread> ws;
                        for (int w = 0; w < 4; ++w)
                            ws.emplace_back([&] {
                                for (int i = 0; i < 50000; ++i) {
                                    std::lock_guard<std::mutex> lk(m);
                                    ++count;
                                }
                            });
                    }
                    std::cout << count << "\n";
                }
                """, ["200000", "A different number below 200000 each run", "50000", "Error: RuntimeError"], 0,
                    "Every increment happens under the lock and the jthreads join when the vector is destroyed, so no update is lost."),
            predict(r"""
                #include <iostream>
                #include <mutex>
                #include <thread>
                struct Account { std::mutex m; int balance; };
                void transfer(Account& from, Account& to, int amt) {
                    std::scoped_lock lk(from.m, to.m);
                    from.balance -= amt;
                    to.balance += amt;
                }
                int main() {
                    Account a{{}, 1000}, b{{}, 1000};
                    {
                        std::jthread t1([&] { for (int i = 0; i < 500; ++i) transfer(a, b, 1); });
                        std::jthread t2([&] { for (int i = 0; i < 300; ++i) transfer(b, a, 1); });
                    }
                    std::cout << a.balance << " " << b.balance << "\n";
                }
                """, ["800 1200", "500 1500", "It may hang forever", "1000 1000"], 0,
                    "`std::scoped_lock` locks both mutexes without deadlock even when the two threads name them in opposite orders. Net flow is 200 from a to b."),
            predict(r"""
                #include <iostream>
                #include <mutex>
                struct Wallet { std::mutex m; int paise = 0; };
                int main() {
                    Wallet w;
                    Wallet copy = w;
                    std::cout << copy.paise << "\n";
                }
                """, ["Error: CompileError", "0", "Error: RuntimeError"], 0,
                    "`std::mutex` is neither copyable nor movable, so a struct holding one loses its implicit copy constructor."),
            predict(r"""
                #include <iostream>
                #include <mutex>
                int main() {
                    std::mutex m;
                    std::unique_lock<std::mutex> lk(m, std::defer_lock);
                    std::cout << lk.owns_lock();
                    lk.lock();
                    std::cout << lk.owns_lock();
                    lk.unlock();
                    std::cout << lk.owns_lock() << "\n";
                }
                """, ["010", "111", "011", "Error: CompileError"], 0,
                    "`std::defer_lock` builds the lock without locking. `lock()` and `unlock()` change ownership; the destructor only unlocks if it still owns."),
            predict(r"""
                #include <iostream>
                #include <mutex>
                std::recursive_mutex m;
                int depth(int n) {
                    std::lock_guard<std::recursive_mutex> lk(m);
                    return n == 0 ? 0 : 1 + depth(n - 1);
                }
                int main() { std::cout << depth(3) << "\n"; }
                """, ["3", "It deadlocks", "0", "Error: CompileError"], 0,
                    "A `recursive_mutex` lets the owning thread lock again; it unlocks fully only after the matching number of unlocks. With `std::mutex` this would be UB."),
            fill("Fill in the blank so both mutexes are locked safely and the program prints `ok`.", r"""
                #include <iostream>
                #include <mutex>
                int main() {
                    std::mutex seats, payments;
                    {
                        std::____ lk(seats, payments);
                        std::cout << "ok\n";
                    }
                }
                """, ["scoped_lock", "lock_guard<std::mutex>", "unique_lock<std::mutex>"], 0,
                 "Only `std::scoped_lock` takes several mutexes. `lock_guard` and `unique_lock` take one mutex (plus an optional tag), so the other two don't compile.", expect="ok"),
            review("An AI wrote this thread-safe cache. What's wrong?", r"""
                #include <map>
                #include <mutex>
                #include <string>
                class PnrCache {
                    std::map<std::string, std::string> data;
                    std::mutex m;
                public:
                    void put(const std::string& k, const std::string& v) {
                        std::lock_guard<std::mutex> lk(m);
                        data[k] = v;
                    }
                    bool has(const std::string& k) const { return data.count(k) > 0; }
                };
                """, ["Line 12: `has` reads the map without the lock while `put` may be inserting: a data race",
                      "Line 9: lock_guard should be unique_lock", "Line 5: std::map is not allowed with threads", "Nothing is wrong"], 0,
                     "Readers need the lock too. A concurrent insert can rebalance the tree under the reader. Lock in `has` (make the mutex `mutable`), or use a `shared_mutex` with `shared_lock` for reads."),
            review("An AI wrote this money transfer. Two threads call `transfer(a, b, 10)` and `transfer(b, a, 5)` and the app freezes. Why?", r"""
                #include <mutex>
                struct Account { std::mutex m; long balance; };
                void transfer(Account& from, Account& to, long amt) {
                    std::lock_guard<std::mutex> l1(from.m);
                    std::lock_guard<std::mutex> l2(to.m);
                    from.balance -= amt;
                    to.balance += amt;
                }
                """, ["Lines 4-5: each thread holds one account's lock and waits for the other's: lock ordering deadlock; use std::scoped_lock(from.m, to.m)",
                      "Line 6: balance should be atomic", "Line 2: the mutex must be static", "Nothing is wrong"], 0,
                     "Thread 1 holds a.m and wants b.m; thread 2 holds b.m and wants a.m: a circular wait. `std::scoped_lock` acquires both without that risk."),
            review("An AI wrote this order logger used by every trading thread. Throughput collapses. Why?", r"""
                #include <mutex>
                #include <string>
                void upload_to_s3(const std::string& line);   // network call, ~40 ms
                std::mutex log_m;
                void log_order(const std::string& id, double px) {
                    std::lock_guard<std::mutex> lk(log_m);
                    std::string line = id + "," + std::to_string(px);
                    upload_to_s3(line);
                }
                """, ["Line 6-8: the lock is held across a slow network call, so all threads queue behind each upload",
                      "Line 7: std::to_string is not thread-safe", "Line 4: the mutex should be thread_local", "Nothing is wrong"], 0,
                     "Critical sections must be short. Build the line outside, push it to a queue under the lock, and let one background thread do the uploads."),
            concept("Which of these is a data race (undefined behaviour)?",
                    ["Thread A writes a plain `int` while thread B reads it, with no lock or atomic",
                     "Two threads read the same `const std::string` and nobody writes",
                     "Two threads increment a `std::atomic<int>`",
                     "Two threads write to different elements of a pre-sized `std::vector<int>`"], 0,
                    "A race needs the same memory location, at least one write and no ordering. Different vector elements are different locations, so option 4 is fine."),
            scenario("An IRCTC-style seat map is read on every search (thousands per second) and updated only when a booking completes. Profiling shows threads waiting on the map's `std::mutex`. What's a reasonable first change?",
                     ["Guard it with `std::shared_mutex`: searches take `shared_lock`, bookings take `unique_lock`, then measure",
                      "Remove the lock, because reads are safe", "Switch to `std::recursive_mutex`", "Give each thread its own copy of the map and never sync"], 0,
                    "Reads can run in parallel as long as no writer is active. Removing the lock is a data race whenever a booking writes."),
            order("Put the lines in order so the counter is guarded with RAII and the program prints `2`.", [
                "std::mutex m; int hits = 0;",
                "auto hit = [&] { std::lock_guard<std::mutex> lk(m); ++hits; };",
                "hit(); hit();",
                "std::cout << hits << \"\\n\";",
            ], "The mutex and counter must exist before the lambda captures them, and the lambda before it is called. The lock is released at the end of each call.", expect="2"),
        ],
        hook=hook(
            "A mutex is the single key to a railway station washroom. Whoever holds the key goes in; everyone else waits. A deadlock is two people each holding one of two keys and refusing to hand theirs over until they get the other.",
            "Lock with RAII, lock several at once with scoped_lock, and keep the door shut for as little time as possible.",
        ),
        docs="https://en.cppreference.com/w/cpp/thread/mutex",
    ),
    # ------------------------------------------------------------------ condvar
    topic(
        "cpp-conc-condvar", "Condition variables and producer-consumer", "interview", 3, 5, 28,
        covers=[
            "waiting with a predicate: cv.wait(lock, pred) is a loop around wait",
            "spurious wakeups and lost wakeups",
            "notify_one vs notify_all, and changing shared state under the mutex before notifying",
            "a bounded blocking queue with two conditions (not empty, not full) and shutdown",
            "C++20 counting_semaphore, latch and barrier",
            "futures, promises, packaged_task and std::async (launch policies, a blocking destructor)",
        ],
        brief=md(r"""
            - A `std::condition_variable` lets a thread sleep until another thread says "state changed". It always works with a `std::mutex` and a `std::unique_lock`.
            - Always wait **with a predicate**: `cv.wait(lk, [&] { return !q.empty(); });`. It rechecks after every wakeup.
            - **Spurious wakeups** happen: `wait` can return with nothing changed. A **lost wakeup** happens when you notify before the waiter starts waiting and it doesn't check state first.
            - Change the shared state **while holding the mutex**, then `notify_one()` (one waiter can proceed) or `notify_all()` (shutdown, or waiters wait for different things).
            - A bounded queue blocks producers when full and consumers when empty.
            - C++20: `std::counting_semaphore` limits concurrency, `std::latch` is a one-shot countdown, `std::barrier` is reusable per phase.
            - `std::promise`/`std::future` pass one value or exception; `std::async` runs a function and gives you its future.
            - **Trap:** the future from `std::async` blocks in its destructor, so ignoring it makes the call synchronous.
        """),
        deep=md(r"""
            ### The pattern
            A condition variable is a waiting room, not a flag. The real condition lives in your shared state (a queue, a `bool ready`), protected by a mutex. The waiter locks, checks the state, and if it must wait, `wait` **atomically unlocks and sleeps**; when woken it relocks before returning. That atomic unlock-and-sleep is why `wait` needs a `std::unique_lock`: it has to unlock and relock the mutex.

            ```cpp
            std::unique_lock<std::mutex> lk(m);
            cv.wait(lk, [&] { return !q.empty() || closed; });
            // same as: while (!(!q.empty() || closed)) cv.wait(lk);
            ```

            ### Spurious and lost wakeups
            - **Spurious wakeup**: `wait` may return though nobody notified (allowed by the standard because some OS primitives behave this way). Also, between the notify and the waiter relocking, another consumer may grab the item. The predicate loop handles both.
            - **Lost wakeup**: the producer notifies before the consumer starts waiting. A notify is not stored; if the consumer then waits without checking state, it sleeps forever. With a predicate, the consumer sees the state is already true and never sleeps.

            The producer must change the state **under the same mutex**, even if the state is an atomic. Otherwise this can happen: the consumer checks the predicate (false), the producer sets the flag and notifies, and only then does the consumer go to sleep, missing the notify for good.

            Notifying after unlocking is fine and slightly faster (the woken thread doesn't immediately block on the mutex you still hold).

            ### notify_one or notify_all
            `notify_one` wakes one waiter; use it when any single waiter can make progress, such as one item pushed into a queue. `notify_all` wakes everybody; use it for shutdown, for a state change every waiter cares about, or when waiters on one condition variable wait for different predicates (a woken thread whose predicate is still false goes back to sleep, and with `notify_one` the right thread may never wake).

            ### A bounded blocking queue
            ```cpp
            template <class T>
            class BoundedQueue {
                std::mutex m;
                std::condition_variable not_empty, not_full;
                std::deque<T> q;
                std::size_t cap;
                bool closed = false;
            public:
                explicit BoundedQueue(std::size_t c) : cap(c) {}
                bool push(T v) {
                    std::unique_lock lk(m);
                    not_full.wait(lk, [&] { return q.size() < cap || closed; });
                    if (closed) return false;
                    q.push_back(std::move(v));
                    lk.unlock();
                    not_empty.notify_one();
                    return true;
                }
                std::optional<T> pop() {
                    std::unique_lock lk(m);
                    not_empty.wait(lk, [&] { return !q.empty() || closed; });
                    if (q.empty()) return std::nullopt;        // closed and drained
                    T v = std::move(q.front()); q.pop_front();
                    lk.unlock();
                    not_full.notify_one();
                    return v;
                }
                void close() {
                    { std::lock_guard lk(m); closed = true; }
                    not_empty.notify_all(); not_full.notify_all();
                }
            };
            ```

            The cap gives **backpressure**: if the SMS gateway is slow, producers block instead of growing memory without limit. `close()` uses `notify_all` so every sleeper wakes and exits. `pop` returning `std::optional` avoids the classic `front()` then `pop()` race of a two-call API.

            ### C++20 primitives
            | Type | What it does | Example |
            |---|---|---|
            | `std::counting_semaphore<N>` | at most N holders; `acquire()` / `release()` | cap 8 parallel calls to a payment gateway |
            | `std::binary_semaphore` | semaphore with max 1, can be released by another thread | one-shot signal |
            | `std::latch` | count down once to zero; `wait()` until then | wait until all 4 loaders are ready |
            | `std::barrier` | reusable; all threads meet at the end of each phase, optional completion step | simulation steps |

            ### Futures and async
            A `std::promise<T>` is the write end and `std::future<T>` the read end of a one-shot channel. `set_value` or `set_exception` once; `future::get()` blocks, then returns the value or rethrows the exception, and can be called **once** (`valid()` becomes false; use `std::shared_future` for many readers).

            `std::async(std::launch::async, f)` runs `f` on a new thread. With the default policy the library may instead run it **deferred**, lazily inside `get()` on the calling thread, so always pass `std::launch::async` when you need parallelism. The future returned by `std::async` is special: its destructor **waits** for the task. So `std::async(std::launch::async, send_otp);` on its own line, result discarded, blocks right there. `std::packaged_task` wraps a callable so you can run it later (for example in a pool) and collect its future.

            Use it when: threads must wait for a state change (work available, space free, ready signal). For pure counting, prefer a semaphore or latch; for one result, a future.
        """),
        interview=[
            card("Why must you wait on a condition variable with a predicate?",
                 "Because `wait` can return spuriously and because another thread may consume the state between the notify and your relock. The predicate form rechecks in a loop. It also prevents lost wakeups: if the state is already true, you never sleep.",
                 twists=["A consumer calls `cv.wait(lk)` with no predicate and sometimes hangs forever. Give two reasons.",
                         "Is it safe to set an atomic flag without the mutex and then notify?"], trap=True),
            card("When do you use `notify_all` instead of `notify_one`?",
                 "On shutdown or a state change every waiter must see, and when waiters on one condition variable wait for different predicates. `notify_one` suffices when any one waiter can use the change, like one pushed item.",
                 twists=["A queue uses one condition variable for both 'not empty' and 'not full' with `notify_one`. What can go wrong?"]),
            card("Design a bounded blocking queue.",
                 "A deque, a mutex, two condition variables (`not_full`, `not_empty`), a capacity and a `closed` flag. `push` waits for space, `pop` waits for an item, each notifies the other side after changing the deque, and `close` sets the flag and calls `notify_all` on both. `pop` returns `std::optional` so check-and-remove is one atomic step.",
                 twists=["Why is a separate `empty()` then `front()` then `pop()` API broken under concurrency?",
                         "What should `push` do after `close()`?"]),
            card("What's the difference between a latch, a barrier and a semaphore?",
                 "A `latch` counts down once and lets waiters pass at zero; it can't be reset. A `barrier` makes a fixed group meet at the end of every phase and resets itself. A `counting_semaphore` limits how many threads hold a permit at a time.",
                 twists=["Which would you use to cap a scraper at 5 concurrent requests?"]),
            card("What does `std::async` do, and what are its traps?",
                 "It runs a callable and returns a future for the result or exception. Without `std::launch::async` it may be deferred and run lazily on `get()` in the calling thread. The returned future's destructor blocks until the task finishes, so discarding it serialises the call.",
                 twists=["`for (auto& u : users) std::async(std::launch::async, notify, u);` Why is this not parallel?"], trap=True),
            card("How do a promise and future differ from a condition variable?",
                 "A promise/future pair is a one-shot channel for exactly one value or exception, with the synchronisation built in. A condition variable is a reusable wake-up mechanism around state you manage yourself.",
                 twists=["What happens if a `std::promise` is destroyed without setting a value?"]),
        ],
        checks=[
            predict(r"""
                #include <condition_variable>
                #include <deque>
                #include <iostream>
                #include <mutex>
                #include <thread>
                int main() {
                    std::mutex m;
                    std::condition_variable cv;
                    std::deque<int> q;
                    bool done = false;
                    long sum = 0;
                    std::jthread consumer([&] {
                        while (true) {
                            std::unique_lock<std::mutex> lk(m);
                            cv.wait(lk, [&] { return !q.empty() || done; });
                            if (q.empty()) break;
                            sum += q.front();
                            q.pop_front();
                        }
                    });
                    for (int i = 1; i <= 100; ++i) {
                        { std::lock_guard<std::mutex> lk(m); q.push_back(i); }
                        cv.notify_one();
                    }
                    { std::lock_guard<std::mutex> lk(m); done = true; }
                    cv.notify_one();
                    consumer.join();
                    std::cout << sum << "\n";
                }
                """, ["5050", "A number below 5050 that varies", "It may hang", "0"], 0,
                    "The predicate loop handles every wakeup, and the consumer drains the queue before it honours `done`, so every item is summed exactly once."),
            concept("Two kinds of waiter sleep on one condition variable: cashiers wait for 'queue not empty', and a supervisor waits for 'queue empty'. A cashier pops the last item and calls `notify_one()`. What can go wrong?",
                    ["The notify may wake another cashier, whose predicate is false, so it sleeps again and the supervisor is never woken",
                     "Nothing: notify_one always wakes the longest waiter",
                     "notify_one wakes every waiter anyway",
                     "The cashier deadlocks because it notified while holding the lock"], 0,
                    "With different predicates on one condition variable, use `notify_all` or give each condition its own condition variable."),
            predict(r"""
                #include <future>
                #include <iostream>
                int main() {
                    std::future<int> f = std::async(std::launch::async, [] { return 7; });
                    std::cout << f.valid() << " ";
                    std::cout << f.get() << " ";
                    std::cout << f.valid() << "\n";
                }
                """, ["1 7 0", "1 7 1", "0 7 0", "Error: std::future_error"], 0,
                    "A future can be read once. After `get()` it no longer refers to a shared state, so `valid()` is false. Use `std::shared_future` for repeated reads."),
            predict(r"""
                #include <future>
                #include <iostream>
                #include <stdexcept>
                int main() {
                    std::promise<int> p;
                    std::future<int> f = p.get_future();
                    p.set_exception(std::make_exception_ptr(std::runtime_error("seat gone")));
                    try { std::cout << f.get() << "\n"; }
                    catch (const std::exception& e) { std::cout << "caught " << e.what() << "\n"; }
                }
                """, ["caught seat gone", "0", "Error: std::runtime_error", "caught std::future_error"], 0,
                    "`get()` rethrows the stored exception in the reading thread, where it can be caught like any other."),
            predict(r"""
                #include <future>
                #include <iostream>
                #include <stdexcept>
                int main() {
                    std::future<int> f;
                    {
                        std::promise<int> p;
                        f = p.get_future();
                    }
                    try { f.get(); }
                    catch (const std::future_error& e) {
                        std::cout << (e.code() == std::future_errc::broken_promise) << "\n";
                    }
                }
                """, ["1", "0", "It blocks forever", "Error: CompileError"], 0,
                    "Destroying a promise that was never fulfilled stores a `future_error` with code `broken_promise`, so the reader wakes instead of hanging."),
            predict(r"""
                #include <future>
                #include <iostream>
                #include <thread>
                #include <chrono>
                int main() {
                    int sent = 0;
                    std::async(std::launch::async, [&] {
                        std::this_thread::sleep_for(std::chrono::milliseconds(50));
                        sent = 1;
                    });
                    std::cout << sent << "\n";
                }
                """, ["1", "0", "Either 0 or 1", "Error: RuntimeError"], 0,
                    "The discarded future from `std::async` is a temporary destroyed at the end of the statement, and that destructor waits for the task. So `sent` is already 1."),
            predict(r"""
                #include <iostream>
                #include <latch>
                #include <thread>
                #include <vector>
                #include <atomic>
                int main() {
                    std::atomic<int> loaded{0};
                    std::latch ready(3);
                    std::vector<std::jthread> loaders;
                    for (int i = 0; i < 3; ++i)
                        loaders.emplace_back([&] { ++loaded; ready.count_down(); });
                    ready.wait();
                    std::cout << "loaded " << loaded << "\n";
                }
                """, ["loaded 3", "loaded 0", "A number from 0 to 3", "Error: CompileError"], 0,
                    "`wait()` returns only when the count reaches zero, and each `count_down` happens after that loader's increment, so all three are visible."),
            fill("Fill in the blank so the program compiles and prints `42`.", r"""
                #include <condition_variable>
                #include <iostream>
                #include <mutex>
                #include <thread>
                int main() {
                    std::mutex m;
                    std::condition_variable cv;
                    int data = 0;
                    bool ready = false;
                    std::jthread producer([&] {
                        { std::lock_guard<std::mutex> lk(m); data = 42; ready = true; }
                        cv.notify_one();
                    });
                    ____ lk(m);
                    cv.wait(lk, [&] { return ready; });
                    std::cout << data << "\n";
                }
                """, ["std::unique_lock<std::mutex>", "std::lock_guard<std::mutex>", "std::scoped_lock<std::mutex>"], 0,
                 "`condition_variable::wait` needs a `std::unique_lock<std::mutex>` because it must unlock while sleeping and relock on wakeup. The other two can't be unlocked, so they don't compile.", expect="42"),
            review("An AI wrote this job queue's pop. Workers occasionally crash or hang. What's wrong?", r"""
                #include <condition_variable>
                #include <mutex>
                #include <queue>
                std::mutex m;
                std::condition_variable cv;
                std::queue<int> jobs;
                int next_job() {
                    std::unique_lock<std::mutex> lk(m);
                    cv.wait(lk);
                    int j = jobs.front();
                    jobs.pop();
                    return j;
                }
                """, ["Line 9: waits with no predicate, so a spurious wakeup or a consumer that lost the race reads an empty queue, and a job pushed before the wait is never noticed",
                      "Line 8: should be lock_guard", "Line 11: pop() must come before front()", "Nothing is wrong"], 0,
                     "Use `cv.wait(lk, [] { return !jobs.empty(); });`. It skips the wait if work is already there and rechecks after every wakeup."),
            review("An AI wrote this start signal. Sometimes the worker never starts. Why?", r"""
                #include <atomic>
                #include <condition_variable>
                #include <mutex>
                std::mutex m;
                std::condition_variable cv;
                std::atomic<bool> go{false};
                void worker() {
                    std::unique_lock<std::mutex> lk(m);
                    cv.wait(lk, [] { return go.load(); });
                }
                void start() {
                    go = true;
                    cv.notify_one();
                }
                """, ["Line 12: the flag is set without holding the mutex, so it can flip between the worker's check and its sleep, and the notify is lost",
                      "Line 6: the flag must be a plain bool", "Line 13: must be notify_all", "Nothing is wrong"], 0,
                     "Being atomic stops the data race but not the lost wakeup. Set the flag under `m` (`{ std::lock_guard lk(m); go = true; }`), then notify."),
            scenario("An OTP service has request threads that push SMS jobs into an unbounded queue and two sender threads that drain it. During an exam-result rush the gateway slows down and the process runs out of memory. What's the right design fix?",
                     ["Bound the queue: producers wait on a not-full condition (or get an error and retry later)",
                      "Use notify_all instead of notify_one", "Add more sender threads without limit", "Make the queue a std::vector"], 0,
                    "A bounded queue gives backpressure, so memory stays capped while the slow consumer catches up. More threads don't fix a slow downstream."),
            order("Put the lines in order so the main thread waits for the producer and prints `42`.", [
                "std::mutex m; std::condition_variable cv; bool ready = false; int data = 0;",
                "std::jthread producer([&] { { std::lock_guard<std::mutex> lk(m); data = 42; ready = true; } cv.notify_one(); });",
                "std::unique_lock<std::mutex> lk(m); cv.wait(lk, [&] { return ready; });",
                "std::cout << data << \"\\n\";",
            ], "Shared state first, then start the producer, then wait for `ready` under the lock, and only then read `data`. Waiting before starting the producer would block forever.", expect="42"),
        ],
        hook=hook(
            "A condition variable is the token display at a hospital counter. You don't stand at the window asking every second; you sit down. When the display changes you look up and check whether it is really your number, because sometimes it flickers or someone else's number came up.",
            "Change the state under the lock, notify, and always wait with a predicate.",
        ),
        docs="https://en.cppreference.com/w/cpp/thread/condition_variable",
    ),
    # ------------------------------------------------------------------ atomics
    topic(
        "cpp-conc-atomics", "Atomics and memory ordering", "mastery", 3, 6, 40,
        covers=[
            "std::atomic<T>: indivisible operations, is_lock_free / is_always_lock_free, atomic_flag, T must be trivially copyable",
            "memory orders: seq_cst (default) vs acquire/release vs relaxed",
            "happens-before in plain words: sequenced-before plus synchronizes-with",
            "compare_exchange_weak/strong, CAS loops and the ABA problem",
            "false sharing and alignas(64) / hardware_destructive_interference_size",
            "double-checked locking done right, and why a function-local static is usually better",
            "volatile is not a threading tool; C++20 atomic wait/notify and atomic_ref",
        ],
        brief=md(r"""
            - `std::atomic<T>` makes each load, store and read-modify-write (`fetch_add`, `exchange`, CAS) **indivisible** and race-free. `T` must be trivially copyable.
            - It may still use a hidden lock for big types: check `is_always_lock_free`. Only `std::atomic_flag` (and C++20's `std::atomic_signed_lock_free`) is guaranteed lock-free.
            - Memory orders:
              - `seq_cst` (default): one global order everyone agrees on. Simplest, a bit slower.
              - `release` store + `acquire` load that sees it: everything written before the store is visible after the load.
              - `relaxed`: atomic, but orders nothing else. Fine for counters.
            - `compare_exchange_weak(expected, desired)` in a loop is the building block of lock-free code. Watch for **ABA**.
            - Two hot atomics on one 64-byte cache line slow each other down (**false sharing**): pad with `alignas(64)`.
            - For lazy init, prefer a function-local `static` (thread-safe since C++11) over hand-written double-checked locking.
            - **Trap:** `volatile` gives no atomicity and no ordering between threads.
        """),
        deep=md(r"""
            ### What atomic buys you
            An operation on a `std::atomic` can't be seen half-done, and concurrent atomic operations on the same object are never a data race. Read-modify-write operations like `fetch_add`, `exchange` and `compare_exchange_*` act on the latest value in that object's **modification order**, so increments are never lost. `std::atomic<T>` needs a trivially copyable `T` (so `std::atomic<std::string>` doesn't compile) and is itself neither copyable nor movable. `std::atomic<Big>` may be implemented with an internal lock; `is_always_lock_free` tells you at compile time. C++20 adds `wait`/`notify_one` on atomics (block until the value changes), `std::atomic_ref` for atomic access to a plain object, and `std::atomic<std::shared_ptr<T>>`.

            ### Happens-before, in plain words
            If A **happens before** B, B is guaranteed to see A's effects. Inside one thread, earlier statements happen before later ones. Across threads you need a **synchronizes-with** edge: a release store read by an acquire load, an unlock followed by a lock of the same mutex, starting a thread, or joining it. Chain those edges and happens-before is transitive. Without such a chain, a plain variable written by one thread and read by another is a data race.

            ### The three orders you'll use
            **Release/acquire** is message passing:

            ```cpp
            int payload = 0;                    // plain data
            std::atomic<bool> ready{false};

            // producer
            payload = 42;
            ready.store(true, std::memory_order_release);

            // consumer
            while (!ready.load(std::memory_order_acquire)) {}
            std::cout << payload;               // guaranteed 42
            ```

            The release store "publishes" every write before it; the acquire load that reads `true` "subscribes" to them. With `relaxed` on either side the consumer can see `ready == true` and still read a stale `payload` (on ARM this really happens; on x86 the compiler can still reorder).

            **seq_cst** adds a single total order over all seq_cst operations. The classic difference is store buffering:

            ```cpp
            // x = y = 0, both std::atomic<int>
            // T1: x.store(1); r1 = y.load();
            // T2: y.store(1); r2 = x.load();
            ```

            With `seq_cst`, `r1 == 0 && r2 == 0` is impossible. With release/acquire it is allowed, because each thread's store can sit in a store buffer while its later load runs. Algorithms like Dekker/Peterson locks need seq_cst.

            **Relaxed** guarantees only atomicity and that all threads see one order of changes to that one variable. Good for statistics counters and reference-count increments; not for publishing data.

            | Order | Guarantees | Typical use | Cost on x86 / ARM |
            |---|---|---|---|
            | `relaxed` | atomicity only | hit counters | free / free |
            | `acquire` / `release` | pairs publish data | flags, queues, locks | free / ldar, stlr |
            | `seq_cst` | plus one global order | default, Dekker-style logic | stores use xchg / ldar, stlr on ARMv8 |

            Start with the default `seq_cst`. Weaken only with a reason, a comment, and ideally a model checker or ThreadSanitizer run.

            ### compare_exchange and ABA
            `compare_exchange_weak(expected, desired)` does: if the value equals `expected`, store `desired` and return `true`; otherwise copy the current value into `expected` and return `false`. The weak form may fail spuriously (on LL/SC CPUs such as ARM), so it belongs in a loop; the strong form is for one-off attempts.

            ```cpp
            // atomic max: record the highest bid seen
            void bid(std::atomic<int>& best, int v) {
                int cur = best.load();
                while (cur < v && !best.compare_exchange_weak(cur, v)) {}
            }
            ```

            **ABA**: a lock-free stack thread reads `head == A` and `A->next == B`, then is paused. Others pop A, pop B, free B, and push A back (the allocator reused the address). The paused thread's CAS sees `head == A`, succeeds, and installs the freed B as the new head. Fixes: pair the pointer with a version counter (a double-width CAS), safe memory reclamation (hazard pointers, standardised in C++26, or epoch-based schemes), or simply use a mutex.

            ### False sharing
            Caches move memory in lines, usually 64 bytes (128 on Apple M-series). Two atomics written by different threads but sharing a line force that line to bounce between cores, and a counter that should scale gets slower with more threads. Separate them:

            ```cpp
            struct alignas(64) PerThread { std::atomic<long> trades{0}; };
            PerThread counters[8];     // each on its own line
            ```

            `std::hardware_destructive_interference_size` (C++17, `<new>`) names the value, but GCC warns that it can differ between compiler flags, so many codebases hard-code 64.

            ### Double-checked locking done right
            The broken version reads a plain pointer outside the lock: a data race, and the reader may see the pointer before the object's fields. The correct version uses an atomic with acquire/release:

            ```cpp
            std::atomic<Config*> inst{nullptr};
            std::mutex m;
            Config* get() {
                Config* p = inst.load(std::memory_order_acquire);
                if (!p) {
                    std::lock_guard lk(m);
                    p = inst.load(std::memory_order_relaxed);
                    if (!p) { p = new Config(); inst.store(p, std::memory_order_release); }
                }
                return p;
            }
            ```

            Simpler and just as fast: `Config& get() { static Config c; return c; }`. The compiler emits exactly this pattern, and the standard guarantees one initialisation. `std::call_once` is the other option.

            ### volatile
            `volatile` stops the compiler from removing accesses, which matters for memory-mapped hardware registers. It gives no atomicity and no inter-thread ordering. A `volatile int` incremented by two threads is still a data race.

            Use it when: a single variable or a small lock-free structure needs no lock, and you can state exactly which writes each acquire must see. Otherwise, a mutex is easier to get right.
        """),
        interview=[
            card("Explain acquire and release in one minute.",
                 "A release store publishes every write the thread made before it. An acquire load that reads that value sees all of those writes. Together they create a happens-before edge, which is how a flag can safely hand plain data from one thread to another.",
                 twists=["The producer uses `store(true, relaxed)` and the consumer `load(acquire)`. Is the payload guaranteed visible?",
                         "Why does release/acquire code often work on x86 even when it's wrong?"]),
            card("What does `seq_cst` give you that acquire/release doesn't?",
                 "A single total order of all seq_cst operations that every thread agrees on. In the store-buffering test (each thread stores one flag then loads the other), seq_cst forbids both loads seeing 0; release/acquire allows it.",
                 twists=["Name an algorithm that breaks if you weaken its atomics to acquire/release."]),
            card("When is `memory_order_relaxed` safe?",
                 "When the atomic's own value is all that matters and no other data is published through it: event counters, statistics, generating unique ids with `fetch_add`. It still guarantees atomicity and a single modification order for that variable.",
                 twists=["A `shared_ptr` increments its count with relaxed but decrements with acq_rel. Why the difference?"], trap=True),
            card("What is the ABA problem?",
                 "A CAS checks only that the value equals what you read, not that nothing happened in between. In a lock-free stack, a node can be popped, freed and its address reused, so a stale thread's CAS succeeds and corrupts the list. Fix with version-tagged pointers, hazard pointers or epoch reclamation.",
                 twists=["Why doesn't ABA happen in a garbage-collected language as easily?"]),
            card("What is false sharing and how do you fix it?",
                 "Independent variables written by different threads share one cache line, so the line ping-pongs between cores and performance drops. Align or pad each hot variable to its own line with `alignas(64)` or `std::hardware_destructive_interference_size`.",
                 twists=["Per-thread counters in a `std::array<std::atomic<long>, 8>` scale worse with more threads. Why?"]),
            card("Write thread-safe lazy initialisation of a singleton.",
                 "Use a function-local static: `static Config c; return c;`. Since C++11 the compiler guarantees exactly one initialisation even with concurrent callers. Hand-written double-checked locking needs an atomic pointer with acquire/release to be correct.",
                 twists=["What exactly is broken in double-checked locking with a plain `Config*`?",
                         "Is `volatile Config*` enough to fix it?"], trap=True),
        ],
        checks=[
            predict(r"""
                #include <atomic>
                #include <iostream>
                #include <thread>
                #include <vector>
                int main() {
                    std::atomic<long> taps{0};
                    {
                        std::vector<std::jthread> ws;
                        for (int w = 0; w < 4; ++w)
                            ws.emplace_back([&] {
                                for (int i = 0; i < 100000; ++i) taps.fetch_add(1, std::memory_order_relaxed);
                            });
                    }
                    std::cout << taps << "\n";
                }
                """, ["400000", "Less than 400000, varies by run", "100000", "Error: CompileError"], 0,
                    "Relaxed still means atomic: each `fetch_add` is indivisible, so none is lost. The joins make the final value visible to `main`."),
            predict(r"""
                #include <atomic>
                #include <iostream>
                int main() {
                    std::atomic<int> seat{5};
                    int expected = 4;
                    bool ok = seat.compare_exchange_strong(expected, 10);
                    std::cout << ok << " " << expected << " " << seat << "\n";
                    ok = seat.compare_exchange_strong(expected, 10);
                    std::cout << ok << " " << expected << " " << seat << "\n";
                }
                """, ["0 5 5\n1 5 10", "0 4 5\n0 4 5", "1 4 10\n1 4 10", "0 5 5\n0 5 5"], 0,
                    "A failed CAS writes the current value (5) into `expected`. The retry then matches and stores 10. This is why CAS loops don't need to reload by hand."),
            predict(r"""
                #include <atomic>
                #include <iostream>
                int main() {
                    std::atomic<int> runs{10};
                    std::cout << runs.fetch_add(5) << " ";
                    std::cout << runs << " ";
                    std::cout << ++runs << "\n";
                }
                """, ["10 15 16", "15 15 16", "10 10 11", "15 16 16"], 0,
                    "`fetch_add` returns the value before the addition. Prefix `++` on an atomic returns the new value."),
            predict(r"""
                #include <atomic>
                #include <iostream>
                int main() {
                    std::atomic_flag busy;
                    std::cout << busy.test_and_set();
                    std::cout << busy.test_and_set();
                    busy.clear();
                    std::cout << busy.test() << "\n";
                }
                """, ["010", "011", "110", "000"], 0,
                    "Since C++20 a default-constructed `atomic_flag` starts clear. `test_and_set` returns the old value and sets it; `clear` resets it; `test` (C++20) only reads."),
            predict(r"""
                #include <atomic>
                #include <iostream>
                #include <thread>
                int main() {
                    int payload = 0;
                    std::atomic<bool> ready{false};
                    std::jthread producer([&] {
                        payload = 42;
                        ready.store(true, std::memory_order_release);
                    });
                    while (!ready.load(std::memory_order_acquire)) {}
                    std::cout << payload << "\n";
                }
                """, ["42", "0", "Either 0 or 42", "Error: RuntimeError"], 0,
                    "The acquire load that reads `true` synchronizes with the release store, so the write to `payload` happens before the read. This is guaranteed by the standard, not luck."),
            fill("A worker fills `report` and then sets `done` so another thread can read the report. Fill in the memory order for the store.", r"""
                std::string report;
                std::atomic<bool> done{false};
                void worker() {
                    report = build_report();
                    done.store(true, std::memory_order_____);
                }
                // reader: while (!done.load(std::memory_order_acquire)) {} use(report);
                """, ["release", "relaxed", "acquire"], 0,
                 "A store that publishes data needs `release` to pair with the reader's `acquire`. `relaxed` publishes nothing, and `acquire` is not a valid order for a store at all."),
            review("An AI wrote this lazy config loader for a multithreaded server. What's wrong?", r"""
                #include <mutex>
                struct Config { int max_upi_per_day = 20; };
                Config* g_cfg = nullptr;
                std::mutex g_m;
                Config* config() {
                    if (g_cfg == nullptr) {
                        std::lock_guard<std::mutex> lk(g_m);
                        if (g_cfg == nullptr) g_cfg = new Config();
                    }
                    return g_cfg;
                }
                """, ["Line 6: the first check reads a plain pointer without the lock while another thread writes it: a data race, and a reader may see the pointer before the Config is fully built",
                      "Line 8: the second check is redundant", "Line 7: should be unique_lock", "Nothing is wrong"], 0,
                     "Make the pointer `std::atomic<Config*>` with acquire/release, or better, write `static Config c; return &c;` and let the compiler do it."),
            review("An AI wrote this to hand a price snapshot to the strategy thread. Sometimes the strategy reads old prices. Why?", r"""
                #include <atomic>
                #include <array>
                std::array<double, 64> prices;
                std::atomic<bool> fresh{false};
                void feed(const std::array<double, 64>& p) {
                    prices = p;
                    fresh.store(true, std::memory_order_relaxed);
                }
                bool poll(std::array<double, 64>& out) {
                    if (!fresh.load(std::memory_order_relaxed)) return false;
                    out = prices;
                    fresh.store(false, std::memory_order_relaxed);
                    return true;
                }
                """, ["Lines 7 and 10: relaxed orders nothing, so the reader can see `fresh == true` before the price writes; use release on the store and acquire on the load (and note the feed can still overwrite prices mid-read)",
                      "Line 3: std::array is not thread-safe, use std::vector", "Line 12: the flag should never be reset", "Nothing is wrong"], 0,
                     "Relaxed atomics give atomicity of the flag only. Publishing data needs a release store paired with an acquire load. A real feed also needs a seqlock or double buffer so the writer can't overwrite `prices` while the reader copies."),
            review("An AI wrote per-core trade counters. With 8 threads it is slower than with 1. Why?", r"""
                #include <atomic>
                #include <array>
                std::array<std::atomic<long>, 8> trades{};
                void on_trade(int core) {
                    trades[core].fetch_add(1, std::memory_order_relaxed);
                }
                long total() {
                    long s = 0;
                    for (auto& t : trades) s += t.load(std::memory_order_relaxed);
                    return s;
                }
                """, ["Line 3: the eight counters share one or two cache lines, so cores fight over the line (false sharing); pad each to 64 bytes",
                      "Line 5: relaxed makes the counts wrong", "Line 9: total must hold a mutex", "Nothing is wrong"], 0,
                     "Eight 8-byte atomics fit in one 64-byte line. Wrap each in `struct alignas(64) { std::atomic<long> v; }` so every core writes its own line."),
            concept("A lock-free stack pops with `head.compare_exchange_weak(old, old->next)`. Thread 1 reads `old = A`, `A->next = B`, then sleeps. Thread 2 pops A, pops B, deletes B, and pushes A back. Thread 1 wakes and its CAS succeeds. What is this, and what happened?",
                    ["The ABA problem: head is A again, so the CAS passes, but it installs the deleted node B as head",
                     "A spurious failure of compare_exchange_weak", "False sharing between head and A->next", "Nothing, because CAS is atomic"], 0,
                    "CAS compares values, not history. Version-tagged pointers or safe memory reclamation (hazard pointers, epochs) prevent it."),
            scenario("A team reviewing a market-data handler asks you to change every atomic from the default ordering to `relaxed` 'for speed', on x86 servers. What do you say?",
                     ["Only counters that publish nothing can be relaxed; flags and indices that hand data to another thread need release/acquire, and on x86 those are already nearly free",
                      "Do it: x86 is strongly ordered, so relaxed behaves like seq_cst there",
                      "Replace them with volatile instead", "Use relaxed everywhere and add sleeps"], 0,
                    "x86 hardware is strongly ordered, but the compiler still reorders around relaxed operations, and the code would break on ARM. Acquire loads and release stores cost nothing extra on x86."),
            order("Put the lines in order so the atomic records the higher bid and prints `75`.", [
                "std::atomic<int> best{40};",
                "int v = 75, cur = best.load();",
                "while (cur < v && !best.compare_exchange_weak(cur, v)) {}",
                "std::cout << best << \"\\n\";",
            ], "Read the current value, then loop: if ours is higher, try to swap it in; a failed CAS refreshes `cur` for the next check.", expect="75"),
        ],
        hook=hook(
            "Release/acquire is a cricket scoreboard operator. They first update runs, wickets and overs, then flip the big 'UPDATED' light (release). A spectator who sees the light on (acquire) is sure to read the new score. Relaxed is a light wired to nothing: it may come on before the numbers change.",
            "Atomic is indivisible; release publishes, acquire subscribes; relaxed orders nothing.",
        ),
        docs="https://en.cppreference.com/w/cpp/atomic/memory_order",
    ),
    # ------------------------------------------------------------------ patterns
    topic(
        "cpp-conc-patterns", "Thread pools and lock-free patterns", "mastery", 2, 6, 40,
        covers=[
            "thread pool design: workers, task queue, submit returning a future, shutdown, sizing",
            "pool starvation deadlock when tasks block on other tasks in the same pool",
            "work stealing: per-worker deques, owner LIFO, thieves FIFO",
            "SPSC ring buffers and MPMC queues",
            "spin locks: test-and-test-and-set, and when they make sense",
            "parallel algorithms with execution policies (seq, par, par_unseq, unseq)",
            "coroutines (C++20) for async I/O instead of a thread per connection",
        ],
        brief=md(r"""
            - A **thread pool** keeps N workers alive and feeds them tasks from a queue. `submit` wraps the task in a `std::packaged_task` and returns its `std::future`.
            - Size it near the core count for CPU work. Never let a pool task block waiting for another task in the same pool: with every worker waiting, nothing runs (**starvation deadlock**).
            - **Work stealing**: each worker has its own deque, pops its newest task, and idle workers steal the oldest task from others.
            - **SPSC ring buffer**: one producer, one consumer, two atomic indices, no locks. **MPMC** queues are much harder; use a tested library or a mutex.
            - **Spin locks** burn CPU while waiting. Only for tiny critical sections on dedicated cores.
            - `std::reduce(std::execution::par, ...)` parallelises standard algorithms.
            - For thousands of mostly idle connections, use async I/O with coroutines, not thousands of threads.
            - **Trap:** a lambda under `std::execution::par` that pushes into a shared vector is a data race.
        """),
        deep=md(r"""
            ### A thread pool you can explain on a whiteboard
            ```cpp
            class ThreadPool {
                std::mutex m;
                std::condition_variable cv;
                std::queue<std::function<void()>> jobs;
                bool stop = false;
                std::vector<std::jthread> workers;          // declared last: joined first
            public:
                explicit ThreadPool(unsigned n) {
                    for (unsigned i = 0; i < n; ++i)
                        workers.emplace_back([this] {
                            for (;;) {
                                std::function<void()> job;
                                {
                                    std::unique_lock lk(m);
                                    cv.wait(lk, [this] { return stop || !jobs.empty(); });
                                    if (stop && jobs.empty()) return;
                                    job = std::move(jobs.front()); jobs.pop();
                                }
                                job();                          // run outside the lock
                            }
                        });
                }
                template <class F> auto submit(F f) {
                    using R = decltype(f());
                    auto task = std::make_shared<std::packaged_task<R()>>(std::move(f));
                    auto fut = task->get_future();
                    { std::lock_guard lk(m); jobs.push([task] { (*task)(); }); }
                    cv.notify_one();
                    return fut;
                }
                ~ThreadPool() {
                    { std::lock_guard lk(m); stop = true; }
                    cv.notify_all();
                }
            };
            ```

            Points an interviewer probes:
            - **Shared pointer around the packaged_task**: `std::function` needs a copyable callable and `packaged_task` is move-only. C++23's `std::move_only_function` removes this workaround.
            - **Exceptions** thrown by a task are captured by the `packaged_task` and rethrown from `future::get()`, so a worker never dies.
            - **Member order**: `workers` is last, so it is destroyed first; the jthreads join while the mutex and queue are still alive. Put it first and workers would touch destroyed members.
            - **Shutdown policy**: this version drains the queue before exiting. Some pools drop pending jobs instead; pick one and document it.
            - **Sizing**: about `hardware_concurrency()` workers for CPU-bound jobs. Blocking I/O jobs need more threads or, better, async I/O.
            - **Starvation deadlock**: a task that submits subtasks and calls `get()` on them holds a worker while it waits. Enough of them and every worker is waiting on work that has no worker. Fork-join pools avoid this by running other tasks while they wait.

            ### Work stealing
            One shared queue becomes a hot lock at high core counts. In a work-stealing pool every worker owns a deque. It pushes and pops at the **bottom** (LIFO: the newest task's data is still in cache), and an idle worker steals from the **top** of a random victim (FIFO: the oldest task, usually the biggest chunk of remaining work). Contention happens only during steals. The Chase-Lev deque is the classic lock-free design.

            ### SPSC and MPMC queues
            With exactly one producer and one consumer, a ring buffer needs no lock:

            ```cpp
            template <class T, std::size_t N>
            class Spsc {
                std::array<T, N> buf{};
                alignas(64) std::atomic<std::size_t> head{0};   // written only by producer
                alignas(64) std::atomic<std::size_t> tail{0};   // written only by consumer
            public:
                bool push(const T& v) {
                    auto h = head.load(std::memory_order_relaxed);
                    auto next = (h + 1) % N;
                    if (next == tail.load(std::memory_order_acquire)) return false;   // full
                    buf[h] = v;
                    head.store(next, std::memory_order_release);                    // publish
                    return true;
                }
                bool pop(T& out) {
                    auto t = tail.load(std::memory_order_relaxed);
                    if (t == head.load(std::memory_order_acquire)) return false;    // empty
                    out = buf[t];
                    tail.store((t + 1) % N, std::memory_order_release);
                    return true;
                }
            };
            ```

            One slot stays empty so "full" and "empty" look different, so capacity is `N - 1`. Each index lives on its own cache line to avoid false sharing. Production versions make `N` a power of two (mask instead of `%`) and cache the other side's index. This is the queue between a feed handler and a strategy thread in trading systems.

            **MPMC** queues need every slot to carry a sequence number (Dmitry Vyukov's bounded queue is the well-known design) or a linked list with safe memory reclamation. Use a tested implementation such as `boost::lockfree::queue` or moodycamel's ConcurrentQueue, or a mutex-protected queue, which is fast enough far more often than people expect.

            ### Spin locks
            A spin lock loops instead of sleeping. Good version: **test-and-test-and-set**, so waiters spin on a plain load that stays in their cache and only try the expensive `exchange` when the lock looks free; add a CPU pause or `yield` in the loop. It makes sense only when the critical section is a few dozen nanoseconds and threads run on dedicated, pinned cores. On an oversubscribed machine, the OS can preempt the holder and every waiter burns its whole time slice. `std::mutex` already spins briefly before sleeping on most platforms.

            ### Parallel algorithms
            C++17 gave most `<algorithm>` and `<numeric>` functions an execution-policy overload: `std::execution::seq`, `par` (threads), `par_unseq` (threads plus vectorisation; no locks allowed inside), and C++20's `unseq`. Use `std::reduce` or `std::transform_reduce`, not `std::accumulate`, which is strictly left-to-right. Your lambda must be free of data races, and an exception escaping it calls `std::terminate`. GCC uses Intel TBB when it is installed (link with `-ltbb`) and otherwise runs serially; MSVC has its own backend.

            ### Coroutines for I/O
            A chat or payments server with 50,000 open connections, each idle most of the time, can't afford 50,000 threads. An event loop (epoll, io_uring, IOCP) on a few threads plus C++20 coroutines lets each connection's handler read like blocking code while suspending at every `co_await` on a socket. The next topic covers how they work.

            Use it when: you have many small tasks (pool), uneven recursive work (work stealing), one hot producer-consumer pair (SPSC), or bulk data transforms (parallel algorithms).
        """),
        interview=[
            card("Design a thread pool. What are the key parts?",
                 "A fixed set of workers, a queue of type-erased tasks guarded by a mutex and a condition variable, a `submit` that wraps the callable in a `packaged_task` and returns its future, and a shutdown that sets a stop flag, calls `notify_all` and joins. Decide whether shutdown drains or drops pending tasks.",
                 twists=["Why does `submit` put the `packaged_task` in a `shared_ptr`?",
                         "What happens to an exception thrown inside a submitted task?"]),
            card("How can a thread pool deadlock with no mutex ever held in the wrong order?",
                 "Tasks that submit subtasks to the same pool and block on their futures. Once every worker is blocked waiting, the subtasks sit in the queue with no worker to run them. Avoid blocking inside pool tasks, or use a fork-join pool whose waiting threads run other work.",
                 twists=["A 4-thread pool runs fine in tests and hangs under load. What would you look for first?"], trap=True),
            card("What is work stealing and why do owners pop LIFO while thieves steal FIFO?",
                 "Each worker owns a deque. Popping its newest task keeps hot data in cache; thieves take the oldest task, which in divide-and-conquer work is usually the largest remaining chunk, so steals are rare and worthwhile. Contention only occurs on steals, not on every push and pop.",
                 twists=["Why does a single shared queue stop scaling at 64 cores?"]),
            card("Why is an SPSC queue so much simpler than an MPMC one?",
                 "In SPSC each index has exactly one writer: the producer owns `head`, the consumer owns `tail`, so a release store and an acquire load are enough. With several producers or consumers, slots must be claimed with CAS and freed safely, which brings ABA and memory-reclamation problems.",
                 twists=["Why is the capacity of the classic ring buffer `N - 1`?",
                         "Why put `head` and `tail` on different cache lines?"]),
            card("When does a spin lock beat a mutex?",
                 "When critical sections are tiny, contention is low, and threads run on dedicated cores so the holder isn't preempted, as in low-latency trading. Elsewhere a mutex wins: it sleeps instead of burning CPU, and typical implementations already spin briefly first.",
                 twists=["What goes wrong with a spin lock on a machine running more threads than cores?"]),
            card("What do execution policies give you, and what are the rules?",
                 "`std::execution::par` and `par_unseq` let the library run an algorithm across threads (and vector lanes). The element function must not race and, for `par_unseq`, must not take locks; an escaping exception calls `std::terminate`. Use `std::reduce` instead of `std::accumulate` because it may reorder operations.",
                 twists=["Why might `std::reduce` on floating-point values give a slightly different sum each run under `par`?"]),
        ],
        checks=[
            predict(r"""
                #include <condition_variable>
                #include <functional>
                #include <future>
                #include <iostream>
                #include <memory>
                #include <mutex>
                #include <queue>
                #include <thread>
                #include <vector>
                class ThreadPool {
                    std::mutex m;
                    std::condition_variable cv;
                    std::queue<std::function<void()>> jobs;
                    bool stop = false;
                    std::vector<std::jthread> workers;
                public:
                    explicit ThreadPool(int n) {
                        for (int i = 0; i < n; ++i)
                            workers.emplace_back([this] {
                                for (;;) {
                                    std::function<void()> job;
                                    {
                                        std::unique_lock<std::mutex> lk(m);
                                        cv.wait(lk, [this] { return stop || !jobs.empty(); });
                                        if (stop && jobs.empty()) return;
                                        job = std::move(jobs.front());
                                        jobs.pop();
                                    }
                                    job();
                                }
                            });
                    }
                    template <class F> auto submit(F f) {
                        using R = decltype(f());
                        auto task = std::make_shared<std::packaged_task<R()>>(std::move(f));
                        auto fut = task->get_future();
                        { std::lock_guard<std::mutex> lk(m); jobs.push([task] { (*task)(); }); }
                        cv.notify_one();
                        return fut;
                    }
                    ~ThreadPool() {
                        { std::lock_guard<std::mutex> lk(m); stop = true; }
                        cv.notify_all();
                    }
                };
                int main() {
                    ThreadPool pool(3);
                    std::vector<std::future<int>> fs;
                    for (int i = 1; i <= 10; ++i) fs.push_back(pool.submit([i] { return i * i; }));
                    int total = 0;
                    for (auto& f : fs) total += f.get();
                    std::cout << total << "\n";
                }
                """, ["385", "55", "A value that varies by run", "Error: RuntimeError"], 0,
                    "Each future delivers its own task's result, so the sum of squares 1..10 is always 385, whichever worker ran which task."),
            predict(r"""
                #include <array>
                #include <atomic>
                #include <cstddef>
                #include <iostream>
                template <class T, std::size_t N>
                class Spsc {
                    std::array<T, N> buf{};
                    std::atomic<std::size_t> head{0}, tail{0};
                public:
                    bool push(const T& v) {
                        auto h = head.load(std::memory_order_relaxed);
                        auto next = (h + 1) % N;
                        if (next == tail.load(std::memory_order_acquire)) return false;
                        buf[h] = v;
                        head.store(next, std::memory_order_release);
                        return true;
                    }
                    bool pop(T& out) {
                        auto t = tail.load(std::memory_order_relaxed);
                        if (t == head.load(std::memory_order_acquire)) return false;
                        out = buf[t];
                        tail.store((t + 1) % N, std::memory_order_release);
                        return true;
                    }
                };
                int main() {
                    Spsc<int, 4> q;
                    int pushed = 0;
                    for (int i = 1; i <= 5; ++i) pushed += q.push(i);
                    std::cout << pushed << ":";
                    int x;
                    while (q.pop(x)) std::cout << " " << x;
                    std::cout << "\n";
                }
                """, ["3: 1 2 3", "4: 1 2 3 4", "5: 1 2 3 4 5", "3: 3 2 1"], 0,
                    "One slot is kept empty so a full ring looks different from an empty one, so a 4-slot buffer holds 3 items. Items come out in FIFO order."),
            predict(r"""
                #include <algorithm>
                #include <execution>
                #include <iostream>
                #include <numeric>
                #include <vector>
                int main() {
                    std::vector<long> runs(100);
                    std::iota(runs.begin(), runs.end(), 1);
                    long total = std::reduce(std::execution::par, runs.begin(), runs.end(), 0L);
                    long big = std::count_if(std::execution::par, runs.begin(), runs.end(), [](long r) { return r > 90; });
                    std::cout << total << " " << big << "\n";
                }
                """, ["5050 10", "5050 9", "A total that varies by run", "Error: CompileError"], 0,
                    "Integer addition is associative, so the parallel reduction always gives 5050, and `count_if` has no shared state to race on. 91..100 is ten values."),
            predict(r"""
                #include <atomic>
                #include <iostream>
                #include <mutex>
                #include <thread>
                #include <vector>
                class SpinLock {
                    std::atomic<bool> locked{false};
                public:
                    void lock() {
                        for (;;) {
                            if (!locked.exchange(true, std::memory_order_acquire)) return;
                            while (locked.load(std::memory_order_relaxed)) std::this_thread::yield();
                        }
                    }
                    void unlock() { locked.store(false, std::memory_order_release); }
                };
                int main() {
                    SpinLock sl;
                    int orders = 0;
                    {
                        std::vector<std::jthread> ws;
                        for (int w = 0; w < 4; ++w)
                            ws.emplace_back([&] {
                                for (int i = 0; i < 20000; ++i) { std::lock_guard<SpinLock> g(sl); ++orders; }
                            });
                    }
                    std::cout << orders << "\n";
                }
                """, ["80000", "Less than 80000, varies", "Error: CompileError", "20000"], 0,
                    "`exchange` sets the flag and returns the old value in one atomic step, so only one thread wins. Acquire on lock and release on unlock make the protected writes visible. `lock_guard` works with any type that has `lock()` and `unlock()`."),
            fill("In the SPSC queue's `push`, which memory order must the store that publishes the new item use?", r"""
                bool push(const T& v) {
                    auto h = head.load(std::memory_order_relaxed);
                    auto next = (h + 1) % N;
                    if (next == tail.load(std::memory_order_acquire)) return false;
                    buf[h] = v;
                    head.store(next, std::memory_order_____);
                    return true;
                }
                """, ["release", "relaxed", "consume"], 0,
                 "The consumer's acquire load of `head` must see `buf[h] = v`. Only a release store creates that edge; relaxed would let the consumer read the slot before the item is written."),
            review("An AI wrote this pool worker. Jobs submitted after start-up never run. Why?", r"""
                #include <functional>
                #include <mutex>
                #include <queue>
                std::mutex m;
                std::queue<std::function<void()>> jobs;
                void worker() {
                    while (true) {
                        std::unique_lock<std::mutex> lk(m);
                        if (jobs.empty()) return;
                        auto job = std::move(jobs.front());
                        jobs.pop();
                        lk.unlock();
                        job();
                    }
                }
                """, ["Line 9: a worker that finds the queue empty exits instead of waiting on a condition variable, so workers started before any job die at once",
                      "Line 12: unlocking before running the job is a race", "Line 10: moving out of front() is undefined", "Nothing is wrong"], 0,
                     "Workers must sleep until there is work or shutdown: `cv.wait(lk, [] { return stop || !jobs.empty(); });` and exit only when `stop` is set and the queue is empty."),
            review("An AI wrote this spin lock. Two threads sometimes end up inside the critical section together. Why?", r"""
                #include <atomic>
                std::atomic<bool> busy{false};
                void lock()   { while (busy.load()) {} busy.store(true); }
                void unlock() { busy.store(false); }
                """, ["Line 3: the check and the set are two separate operations, so two threads can both see false and both store true; use `exchange(true)` or `atomic_flag::test_and_set`",
                      "Line 2: the flag must be volatile", "Line 4: unlock needs a compare_exchange", "Nothing is wrong"], 0,
                     "Each operation is atomic, but the pair is not. The lock must test and set in one read-modify-write."),
            review("An AI wrote this to collect passing marks in parallel for a results portal. What's wrong?", r"""
                #include <algorithm>
                #include <execution>
                #include <vector>
                std::vector<int> passing(const std::vector<int>& marks) {
                    std::vector<int> pass;
                    std::for_each(std::execution::par, marks.begin(), marks.end(), [&](int m) {
                        if (m >= 33) pass.push_back(m);
                    });
                    return pass;
                }
                """, ["Line 7: several threads call push_back on the same vector at once: a data race",
                      "Line 6: for_each has no parallel overload", "Line 4: marks must be passed by value", "Nothing is wrong"], 0,
                     "The algorithm runs the lambda on many threads. Use `std::copy_if(std::execution::par, ...)` into a pre-sized output, or a sequential loop, which is fast enough for exam-sized data."),
            concept("In a work-stealing scheduler, why does a worker take its own newest task while thieves take the oldest?",
                    ["The newest task's data is still in the owner's cache, and the oldest task is usually the biggest chunk, so steals are rare and worth it",
                     "Because stacks are faster than queues", "So that tasks finish in submission order", "To avoid needing any atomics"], 0,
                    "LIFO for the owner gives locality; FIFO for thieves moves large units of work and keeps the two ends of the deque apart, so they rarely contend."),
            concept("A 2-worker pool runs task A, which submits subtasks B and C to the same pool and calls `get()` on their futures. Two copies of A are submitted at once. What happens?",
                    ["Both workers block inside A waiting for B and C, which sit in the queue with no free worker: a starvation deadlock",
                     "The pool adds workers automatically", "B and C run on the calling thread", "`get()` throws because the future isn't ready"], 0,
                    "Blocking on work queued to your own pool can use up every worker. Restructure with continuations, or use a fork-join pool that runs queued tasks while waiting."),
            scenario("A trading system's feed handler thread decodes exchange packets and passes each tick to one strategy thread through a `std::mutex` + `std::condition_variable` queue. The p99 handoff is 15 µs, mostly wakeup cost. Both threads run on dedicated cores. What's the standard fix?",
                     ["A preallocated SPSC ring buffer with acquire/release indices, and a strategy thread that busy-polls it",
                      "A bigger std::deque", "Switch to std::recursive_mutex", "Spawn a new thread per tick"], 0,
                    "With one producer and one consumer on pinned cores, a lock-free ring buffer and polling avoid both the lock and the sleep/wake path, bringing handoff to well under a microsecond."),
            order("Put the lines in order so four tasks run in parallel and the program prints `100`.", [
                "std::vector<std::future<int>> fs;",
                "for (int i = 1; i <= 4; ++i) fs.push_back(std::async(std::launch::async, [i] { return i * 10; }));",
                "int total = 0; for (auto& f : fs) total += f.get();",
                "std::cout << total << \"\\n\";",
            ], "Start all tasks first and only then collect results; calling `get()` inside the first loop would run them one by one.", expect="100"),
        ],
        hook=hook(
            "A thread pool is a dabbawala team: a fixed crew collects tiffins from one pile and delivers them, instead of hiring a new person for each tiffin. Work stealing is a crew member who finishes early and grabs from the far end of a colleague's pile.",
            "Reuse threads, never block a pool task on its own pool, and use SPSC rings for one hot producer-consumer pair.",
        ),
        docs="https://en.cppreference.com/w/cpp/algorithm/execution_policy_tag_t",
    ),
    # ------------------------------------------------------------------ coroutines
    topic(
        "cpp-conc-coroutines", "Coroutines (C++20)", "mastery", 2, 6, 40,
        covers=[
            "co_await, co_yield, co_return: any function using one is a coroutine",
            "promise types, the coroutine frame, std::coroutine_handle (resume, done, destroy)",
            "the awaiter protocol: await_ready, await_suspend, await_resume",
            "generators: a hand-written one, and std::generator (C++23)",
            "coroutines for async I/O: one thread, many suspended handlers",
            "lifetime traps: reference parameters, lambda captures, leaked frames",
            "libraries: cppcoro, asio, folly::coro; std::execution (C++26)",
        ],
        brief=md(r"""
            - A function becomes a **coroutine** as soon as it uses `co_await`, `co_yield` or `co_return`. It can pause and later resume where it left off.
            - C++20 coroutines are **stackless**: locals live in a heap-allocated **coroutine frame**, not on the thread's stack.
            - The return type must name a **`promise_type`** that controls the coroutine: what the caller gets back, whether it starts suspended, what `co_yield` and `co_return` do.
            - `std::coroutine_handle<P>` is a raw pointer to the frame: `resume()`, `done()`, `destroy()`.
            - `co_await x` uses the awaiter protocol: `await_ready()`, `await_suspend(handle)`, `await_resume()`.
            - C++20 ships only the machinery; use a library (asio, cppcoro, folly) or C++23 `std::generator`.
            - For async I/O, each connection's handler `co_await`s reads and writes, and a few threads serve thousands of connections.
            - **Trap:** a coroutine that takes `const std::string&` keeps the reference, not the object, in its frame; pass a temporary and it dangles by the time the coroutine resumes.
        """),
        deep=md(r"""
            ### What the compiler does
            When you call a coroutine, the compiler: allocates a **frame** (usually on the heap; the optimiser can elide it when the coroutine's lifetime is nested in the caller), copies or moves the parameters into it, constructs the **promise** object, calls `promise.get_return_object()` to make the value the caller receives, and then does `co_await promise.initial_suspend()`. If that suspends, control goes straight back to the caller. Later `handle.resume()` continues the body from where it stopped. At the end comes `co_await promise.final_suspend()`.

            | Keyword | Meaning | Promise hook |
            |---|---|---|
            | `co_await e` | suspend until `e` is ready, then take its result | `await_transform` (optional) |
            | `co_yield v` | hand out a value and suspend | `yield_value(v)` |
            | `co_return v` | finish with a value (or none) | `return_value(v)` / `return_void()` |

            An uncaught exception in the body goes to `promise.unhandled_exception()`. `final_suspend` must be `noexcept`.

            ### A generator from scratch
            ```cpp
            template <class T>
            class Generator {
            public:
                struct promise_type {
                    T current{};
                    Generator get_return_object() {
                        return Generator{std::coroutine_handle<promise_type>::from_promise(*this)};
                    }
                    std::suspend_always initial_suspend() noexcept { return {}; }  // lazy start
                    std::suspend_always final_suspend() noexcept { return {}; }    // keep frame for done()
                    std::suspend_always yield_value(T v) { current = std::move(v); return {}; }
                    void return_void() {}
                    void unhandled_exception() { std::terminate(); }
                };
                explicit Generator(std::coroutine_handle<promise_type> h) : h_(h) {}
                Generator(Generator&& o) noexcept : h_(std::exchange(o.h_, {})) {}
                ~Generator() { if (h_) h_.destroy(); }                 // free the frame
                bool next() { h_.resume(); return !h_.done(); }
                T value() const { return h_.promise().current; }
            private:
                std::coroutine_handle<promise_type> h_;
            };

            Generator<long> fib() {
                long a = 0, b = 1;
                for (;;) { co_yield a; a = std::exchange(b, a + b); }   // infinite, but lazy
            }
            ```

            The generator owns the handle, so it is move-only and destroys the frame in its destructor. Destroying a suspended coroutine runs the destructors of its live locals, so RAII still works. C++23's `std::generator<T>` (in `<generator>`; GCC 14 and recent MSVC ship it) is a ready-made version that is also a range: `for (long x : fib() | std::views::take(10))`.

            ### The awaiter protocol
            `co_await expr` turns `expr` into an **awaiter** and calls:
            1. `await_ready()`: if `true`, don't suspend at all (the result is already there).
            2. `await_suspend(handle)`: the coroutine is now suspended; store the handle somewhere (an I/O completion, a timer queue, a thread pool) so someone resumes it later. It can return `void`, `bool` (false means "resume me right away") or another handle to resume instead (**symmetric transfer**, which avoids stack growth when chaining coroutines).
            3. `await_resume()`: runs when resumed; its return value is the result of `co_await`.

            `std::suspend_always` and `std::suspend_never` are the two trivial awaiters.

            ### Why async I/O wants coroutines
            The callback style splits one request handler into many tiny functions and loses local variables between them. Coroutines keep the handler straight-line:

            ```cpp
            asio::awaitable<void> session(tcp::socket sock) {
                char buf[1024];
                for (;;) {
                    std::size_t n = co_await sock.async_read_some(asio::buffer(buf), asio::use_awaitable);
                    co_await asio::async_write(sock, asio::buffer(buf, n), asio::use_awaitable);
                }
            }
            ```

            While a read is pending, the coroutine is just a frame of a few hundred bytes, not a thread with a megabytes-sized stack, so one event-loop thread can juggle tens of thousands of sessions. Coroutines are not threads: nothing runs in parallel unless the resumer is on another thread.

            ### Lifetime traps
            - **Reference parameters**: the frame stores the reference, not the object. `Task process(const std::string& s)` called as `process(read_line())` dangles once the temporary dies at the end of the full expression, which is before the coroutine resumes. Take parameters **by value** in coroutines.
            - **Lambda captures**: captures live in the lambda object, not in the frame. `[id]() -> Task { co_await fetch(); use(id); }()` destroys the temporary lambda right after the first suspension; `id` then dangles. Pass data as parameters instead (C++23's deducing `this` offers another fix).
            - **Leaked frames**: a handle is a raw pointer. If no one calls `destroy()` on a coroutine that suspends at its final point, its frame leaks.
            - **Resuming twice or after `done()`** is undefined behaviour.

            ### Libraries and the road ahead
            C++20 gives only the language machinery. Practical choices: **asio** (standalone or Boost) for networking with `awaitable` and `co_spawn`; **cppcoro** (task, generator, sync_wait; influential but no longer maintained); **folly::coro** at Meta; libunifex. C++26 adds **`std::execution`** (senders and receivers), a standard model for async work that coroutines plug into.

            Use it when: you need lazy sequences (generators) or many concurrent I/O operations without a thread each. For CPU-parallel work, use threads or a pool.
        """),
        interview=[
            card("What makes a C++ function a coroutine, and what are stackless coroutines?",
                 "Using `co_await`, `co_yield` or `co_return` anywhere in its body. Stackless means suspension saves only that function's locals in a heap frame; it can suspend only at its own `co_` points, not from inside a normal function it calls.",
                 twists=["Can a coroutine use a plain `return` statement?",
                         "Why can't a normal helper function called by a coroutine suspend it?"]),
            card("What is the promise type responsible for?",
                 "It customises the coroutine: `get_return_object` builds what the caller receives, `initial_suspend` decides eager vs lazy start, `final_suspend` decides whether the frame stays alive at the end, `yield_value`/`return_value`/`return_void` handle results, and `unhandled_exception` handles errors.",
                 twists=["Why must `final_suspend` be `noexcept`?",
                         "What changes if `initial_suspend` returns `suspend_never`?"]),
            card("Walk through what `co_await x` does.",
                 "It gets an awaiter from `x` and calls `await_ready()`; if false, the coroutine suspends and `await_suspend(handle)` runs, which typically registers the handle with an event loop. When someone resumes the handle, `await_resume()` runs and its value is the result of the expression.",
                 twists=["What does it mean when `await_suspend` returns a `coroutine_handle`?"]),
            card("Why are coroutines better than threads for 50,000 open sockets?",
                 "A suspended coroutine is a small heap frame, while a thread needs a kernel task and a large stack reservation and costs context switches. An event loop on a few threads resumes whichever coroutine's I/O completed.",
                 twists=["Do coroutines make CPU-bound code faster?"], trap=True),
            card("What lifetime bugs are specific to coroutines?",
                 "Reference parameters bound to temporaries dangle after the first suspension; captures of a temporary coroutine lambda die with the lambda; handles that are never destroyed leak frames; resuming a finished coroutine is UB. Take coroutine parameters by value.",
                 twists=["`auto t = [x]() -> Task { co_await io(); log(x); }();` What can go wrong?"], trap=True),
        ],
        checks=[
            predict(with_gen(r"""
                Generator<int> seats() {
                    std::cout << "body ";
                    co_yield 1;
                    co_yield 2;
                }
                int main() {
                    auto g = seats();
                    std::cout << "made ";
                    while (g.next()) std::cout << g.value() << " ";
                    std::cout << "\n";
                }
                """), ["made body 1 2", "body made 1 2", "made 1 2 body", "body 1 2 made"], 0,
                    "`initial_suspend` returns `suspend_always`, so calling `seats()` only builds the frame. The body starts on the first `next()`, which resumes it."),
            predict(with_gen(r"""
                Generator<long> fib() {
                    long a = 0, b = 1;
                    for (;;) { co_yield a; a = std::exchange(b, a + b); }
                }
                int main() {
                    auto g = fib();
                    for (int i = 0; i < 8 && g.next(); ++i) std::cout << g.value() << " ";
                    std::cout << "\n";
                }
                """), ["0 1 1 2 3 5 8 13", "1 1 2 3 5 8 13 21", "It never finishes", "0 1 2 3 5 8 13 21"], 0,
                    "The loop is infinite, but the generator is lazy: each `next()` runs only until the next `co_yield`, so taking 8 values is fine."),
            predict(with_gen(r"""
                struct Guard { ~Guard() { std::cout << "cleanup\n"; } };
                Generator<int> tickets() {
                    Guard g;
                    for (int i = 1;; ++i) co_yield i;
                }
                int main() {
                    {
                        auto t = tickets();
                        t.next();
                        std::cout << t.value() << "\n";
                    }
                    std::cout << "done\n";
                }
                """), ["1\ncleanup\ndone", "1\ndone", "1\ndone\ncleanup", "cleanup\n1\ndone"], 0,
                    "When the generator dies it calls `destroy()` on the suspended coroutine, which runs destructors of locals still alive in the frame. RAII works inside coroutines."),
            predict(r"""
                #include <coroutine>
                #include <iostream>
                struct Fire {
                    struct promise_type {
                        Fire get_return_object() { return {}; }
                        std::suspend_never initial_suspend() noexcept { return {}; }
                        std::suspend_never final_suspend() noexcept { return {}; }
                        void return_void() {}
                        void unhandled_exception() {}
                    };
                };
                std::coroutine_handle<> pending;
                struct WaitForBank {
                    bool await_ready() const noexcept { return false; }
                    void await_suspend(std::coroutine_handle<> h) noexcept { pending = h; }
                    int await_resume() const noexcept { return 200; }
                };
                Fire pay() {
                    std::cout << "A ";
                    int status = co_await WaitForBank{};
                    std::cout << "C" << status << "\n";
                }
                int main() {
                    pay();
                    std::cout << "B ";
                    pending.resume();
                }
                """, ["A B C200", "A C200 B", "B A C200", "A B"], 0,
                    "The coroutine starts eagerly, prints A, then suspends at `co_await` and returns to `main`. Resuming the stored handle continues after the `co_await`, and `await_resume` supplies 200."),
            predict(r"""
                #include <coroutine>
                #include <iostream>
                int answer() { co_return 42; }
                int main() { std::cout << answer() << "\n"; }
                """, ["Error: CompileError", "42", "0", "Error: RuntimeError"], 0,
                    "`co_return` makes `answer` a coroutine, so its return type must provide a `promise_type`. `int` doesn't, so it won't compile."),
            fill("Fill in the blank so the generator prints `1 2 3`.", with_gen(r"""
                Generator<int> count(int n) {
                    for (int i = 1; i <= n; ++i) ____ i;
                }
                int main() {
                    auto g = count(3);
                    while (g.next()) std::cout << g.value() << " ";
                    std::cout << "\n";
                }
                """), ["co_yield", "co_return", "co_await"], 0,
                 "`co_yield i` calls `yield_value(i)` and suspends. `co_return i` needs a `return_value` the promise doesn't have, and an `int` is not awaitable, so the other two fail to compile.", expect="1 2 3"),
            review("An AI wrote this coroutine to process each line of a booking file. It crashes randomly. Why?", r"""
                asio::awaitable<void> handle(const std::string& line) {
                    auto pnr = co_await lookup_pnr(line.substr(0, 10));
                    co_await save(pnr, line);
                }
                // caller:
                asio::co_spawn(ctx, handle(read_next_line()), asio::detached);
                """, ["Line 1: the coroutine keeps a reference to the temporary returned by read_next_line(), which dies before the coroutine resumes; take the string by value",
                      "Line 2: substr is not allowed in a coroutine", "Line 6: co_spawn must be awaited", "Nothing is wrong"], 0,
                     "The frame stores the reference, not the string. The temporary is destroyed at the end of the full expression on line 6, so after the first suspension `line` dangles."),
            review("An AI wrote this to fetch a user's balance asynchronously. Sometimes it logs garbage ids. Why?", r"""
                Task<void> start(int user_id) {
                    auto job = [user_id]() -> Task<void> {
                        co_await fetch_balance(user_id);
                        log_done(user_id);
                    }();
                    co_await job;
                }
                """, ["Lines 2-5: the coroutine lambda is a temporary; its capture `user_id` lives in the lambda object, which is destroyed right after the call while the coroutine still uses it",
                      "Line 6: you can't co_await a Task", "Line 1: user_id must be a reference", "Nothing is wrong"], 0,
                     "Captures are not copied into the coroutine frame. Make `user_id` a parameter of the lambda (`[](int id) -> Task<void> {...}(user_id)`), since parameters are copied into the frame."),
            review("An AI wrote this generator wrapper. Memory grows steadily in a long-running service. Why?", r"""
                template <class T>
                struct Gen {
                    struct promise_type;
                    std::coroutine_handle<promise_type> h;
                    explicit Gen(std::coroutine_handle<promise_type> hh) : h(hh) {}
                    bool next() { h.resume(); return !h.done(); }
                    ~Gen() {}
                };
                """, ["Line 7: the destructor never calls `h.destroy()`, so every coroutine frame leaks (and copying Gen would double-own the handle)",
                      "Line 6: resume() must be called before done() is checked", "Line 4: handle must be a shared_ptr", "Nothing is wrong"], 0,
                     "A `coroutine_handle` is a raw pointer. The owning wrapper must `destroy()` it, and be move-only so two wrappers never destroy the same frame."),
            concept("Calling a coroutine whose `initial_suspend()` returns `std::suspend_always` does what before control returns to the caller?",
                    ["Allocates the frame, copies the parameters, constructs the promise and calls get_return_object; none of the body runs",
                     "Runs the body up to the first co_yield", "Runs the whole body and caches the results", "Starts a new thread for the body"], 0,
                    "A lazy coroutine sets everything up and then suspends at its initial suspend point. The body starts on the first `resume()`."),
            scenario("You are building a UPI notification gateway that keeps 40,000 long-lived TCP connections open, each mostly idle. The current design uses one `std::thread` per connection and the box runs out of memory. What's the best redesign?",
                     ["An event loop (asio) on a few threads, with each connection's handler written as a coroutine that co_awaits its reads and writes",
                      "Detach the threads so they use less memory", "A thread pool of 40,000 threads", "Use std::generator for each socket"], 0,
                    "Suspended coroutines cost a small frame each, not a thread stack. Asio resumes whichever handler's I/O completed."),
            order("Put the steps in the order the compiler performs them when a coroutine is called.", [
                "Allocate the coroutine frame",
                "Copy or move the parameters into the frame",
                "Construct the promise object",
                "Call promise.get_return_object() to build the caller's result",
                "co_await promise.initial_suspend()",
                "Run the body until the first suspension point",
            ], "The frame and parameters come first because the promise may be built from them. The return object is made before the initial suspend, so the caller has something to hold even if the coroutine never runs."),
        ],
        hook=hook(
            "A coroutine is a cricket match stopped for rain. The umpires note the score, the batsmen and the overs (the frame), everyone leaves the field, and when the rain stops the game resumes from the exact ball, not from the start. Nobody had to stand on the pitch holding the state.",
            "A coroutine saves its locals in a frame and resumes where it paused; take its parameters by value.",
        ),
        docs="https://en.cppreference.com/w/cpp/language/coroutines",
    ),
]


MEDIA = {
    "cpp-conc-threads": [
        diagram(
            "Every std::thread must be joined or detached",
            "Once started, a std::thread stays joinable until you call join() or detach(). Destroying it while still joinable calls std::terminate. std::jthread joins in its destructor for you.",
            [
                box("c", "std::thread t(f)", 0, 1, "starts running now", "name"),
                box("j", "t.join()", 2, 0, "wait, then see its writes", "object"),
                box("d", "t.detach()", 2, 2, "runs alone, unowned", "muted"),
                box("ok", "safe to destroy t", 4, 0, "not joinable any more", "object"),
                box("tr", "~thread(): terminate", 4, 1, "destroyed while joinable", "accent"),
            ],
            [
                arrow("c", "j"), arrow("c", "d"), arrow("c", "tr", "neither", True),
                arrow("j", "ok"), arrow("d", "ok"),
            ],
        ),
    ],
    "cpp-conc-mutex": [
        diagram(
            "Deadlock is a circular wait",
            "Thread 1 runs transfer(a, b) and holds a.m; thread 2 runs transfer(b, a) and holds b.m. Each waits for the lock the other holds, forever. std::scoped_lock takes both locks without this risk.",
            [
                box("t1", "Thread 1", 0, 0, "transfer(a, b)", "name"),
                box("am", "mutex a.m", 2, 0, "locked", "object"),
                box("t2", "Thread 2", 2, 2, "transfer(b, a)", "name"),
                box("bm", "mutex b.m", 0, 2, "locked", "object"),
                box("fx", "scoped_lock(a.m, b.m)", 4, 1, "locks both safely", "accent"),
            ],
            [
                arrow("t1", "am", "holds"), arrow("t1", "bm", "waits for", True),
                arrow("t2", "bm", "holds"), arrow("t2", "am", "waits for", True),
            ],
        ),
    ],
    "cpp-conc-condvar": [
        diagram(
            "A bounded blocking queue",
            "Producers wait while the queue is full, consumers wait while it is empty. Each side changes the deque under the mutex and then notifies the other side's condition variable.",
            [
                box("p", "Producers", 0, 1, "push(): wait not_full", "name"),
                box("q", "Bounded queue", 2, 1, "mutex + deque, cap N", "object"),
                box("c", "Consumers", 4, 1, "pop(): wait not_empty", "name"),
                box("nf", "not_full.notify_one()", 2, 0, "after a pop", "muted"),
                box("ne", "not_empty.notify_one()", 2, 2, "after a push", "muted"),
            ],
            [
                arrow("p", "q", "push"), arrow("q", "c", "pop"),
                arrow("c", "nf", "signals", True), arrow("nf", "p", "wakes", True),
                arrow("p", "ne", "signals", True), arrow("ne", "c", "wakes", True),
            ],
        ),
    ],
    "cpp-conc-atomics": [
        diagram(
            "Release/acquire message passing",
            "Inside each thread, earlier statements happen before later ones. The acquire load that reads true synchronizes with the release store, so the plain write of payload happens before the read.",
            [
                box("w", "payload = 42", 0, 0, "producer: plain write", "object"),
                box("r", "ready.store(true)", 0, 1, "memory_order_release", "accent"),
                box("a", "ready.load() == true", 2, 1, "memory_order_acquire", "accent"),
                box("u", "read payload", 2, 2, "consumer: sees 42", "object"),
            ],
            [
                arrow("w", "r", "sequenced before"), arrow("r", "a", "synchronizes with"),
                arrow("a", "u", "sequenced before"),
            ],
        ),
    ],
    "cpp-conc-patterns": [
        diagram(
            "SPSC ring buffer",
            "The producer alone writes head and the consumer alone writes tail. Writing a slot and then release-storing head publishes the item; the consumer acquire-loads head before reading the slot. One slot stays empty, so capacity is N - 1.",
            [
                box("p", "Producer thread", 0, 1, "owns head", "name"),
                box("ring", "Ring of N slots", 2, 1, "one slot kept empty", "object"),
                box("c", "Consumer thread", 4, 1, "owns tail", "name"),
                box("h", "head (alignas 64)", 1, 0, "release store", "accent"),
                box("t", "tail (alignas 64)", 3, 0, "release store", "accent"),
            ],
            [
                arrow("p", "ring", "write slot"), arrow("p", "h", "publish"),
                arrow("ring", "c", "read slot"), arrow("c", "t", "free slot"),
                arrow("h", "c", "acquire load", True), arrow("t", "p", "acquire load", True),
            ],
        ),
    ],
    "cpp-conc-coroutines": [
        diagram(
            "Life of a lazy coroutine",
            "Calling it builds the frame and promise, hands the caller its object and suspends. Each resume() runs the body to the next co_yield or co_await. At the end it parks at final_suspend until its owner calls destroy().",
            [
                box("call", "Call the coroutine", 0, 0, "frame + promise built", "name"),
                box("gro", "get_return_object()", 1, 0, "caller gets its object", "object"),
                box("init", "initial_suspend", 2, 0, "suspend_always: lazy", "muted"),
                box("res", "resume()", 2, 1, "body runs", "accent"),
                box("yld", "co_yield / co_await", 1, 1, "suspends, back to caller", "object"),
                box("fin", "final_suspend", 0, 1, "body finished", "muted"),
                box("des", "destroy()", 0, 2, "locals destroyed, freed", "object"),
            ],
            [
                arrow("call", "gro"), arrow("gro", "init"), arrow("init", "res", "first resume"),
                arrow("res", "yld"), arrow("yld", "res", "resume again", True),
                arrow("res", "fin", "body ends"), arrow("fin", "des"),
            ],
        ),
    ],
}

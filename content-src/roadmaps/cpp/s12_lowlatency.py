from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 12,
    "id": "cpp-lowlatency",
    "title": "Low-latency C++ for trading and real-time systems",
    "goal": "Answer what HFT and quant firms ask about latency, determinism and the hot path.",
}

TOPICS = [
    topic(
        "cpp-ll-principles", "What low latency means and how it is measured", "mastery", 3, 6, 35,
        covers=[
            "Latency vs throughput, and tail latency (p50, p99, p99.9, max)",
            "The hot path and the cold path",
            "Measuring with rdtsc and std::chrono::steady_clock (and why not system_clock)",
            "Warm-up, jitter and determinism",
            "No allocation, no locks, no system calls on the hot path",
            "Inlining and avoiding virtual calls: final, templates, CRTP",
            "Coordinated omission and histograms instead of averages",
        ],
        brief=md("""
            - **Latency** is how long one event takes (tick in, order out). **Throughput** is how many events per second. Batching raises throughput and hurts latency.
            - Report **percentiles**, not averages: p50, p99, p99.9 and max. The **tail** is where money is lost.
            - The **hot path** is the code that runs between a market-data packet and the order it causes. Everything else (config, logging, risk reload, reporting) is the **cold path**.
            - On the hot path: **no heap allocation, no locks, no system calls, no exceptions thrown**. Preallocate at startup.
            - Measure with `std::chrono::steady_clock` (monotonic) or the CPU's **TSC** via `__rdtsc()`. Never with `system_clock`: it can jump.
            - **Warm up** before measuring: caches, branch predictors and pages start cold.
            - Make calls cheap: `final`, templates and CRTP let the compiler inline what a `virtual` call would hide.
            - **Trap:** "Our average is 2 µs, so we're fast." One 5 ms stall per thousand messages hides inside that average.
        """),
        deep=md("""
            ### Latency, throughput and the tail
            A trading system cares about **tick-to-trade**: the time from a market-data packet arriving to the order leaving. Throughput (messages per second) still matters, but a design that batches 64 messages to process them faster makes the first one wait for the other 63.

            Latency is a distribution, not a number. Sort every measurement and read the **percentiles**: p50 (the median), p99 (1 in 100 is slower), p99.9, and the **max**. At one million messages a second, a bad p99.9 still means a thousand slow messages every second, and the slow ones tend to arrive exactly when the market moves and traffic bursts. Store samples in a **histogram** (HdrHistogram is the usual tool) rather than a mean.

            ```cpp
            std::vector<int> ns{5, 5, 5, 6, 6, 6, 7, 7, 8, 500};    // sorted samples
            // mean = 55, but p50 = 6 and p90 = 8: the mean describes nobody
            auto pct = [&](int p) { return ns[(p * ns.size() + 99) / 100 - 1]; };  // nearest rank
            ```

            **Coordinated omission** is the classic measurement bug: a load generator that waits for each reply before sending the next request stops sending while the system is stalled, so the stall is recorded once instead of for every request that should have been sent during it. Measure against the intended send schedule.

            ### Hot path and cold path
            Draw a line around the code that runs per event on the critical path: parse packet, update book, run strategy, risk check, encode order, send. That is the hot path, and it gets different rules:

            | On the hot path | Why it hurts | Instead |
            |---|---|---|
            | `new`, `malloc`, growing a `std::vector`, `std::string` building | the allocator may lock, touch new pages, or call `mmap` | pools and buffers sized at startup |
            | `std::mutex` | a contended lock sleeps in the kernel | single-writer design, lock-free queues |
            | `write`, `printf`, `std::endl` | a system call, possibly a disk wait | binary log records to a queue |
            | throwing an exception | the throw path is slow and allocates | error codes; exceptions only on the cold path |
            | `virtual` call per message | indirect branch, blocks inlining | `final`, templates, CRTP |

            Cold-path code can be ordinary, readable C++. Keeping the two apart lets you spend effort only where it pays.

            ### Measuring
            `std::chrono::steady_clock` is monotonic: it never goes backwards. On Linux it reads `CLOCK_MONOTONIC` through the vDSO, so it costs tens of nanoseconds and makes no real system call. `system_clock` is wall time and can jump when NTP adjusts it. Note that in libstdc++ `high_resolution_clock` is an alias of `system_clock`, so don't use it for intervals.

            For the finest timing, read the CPU's time-stamp counter with `__rdtsc()` (from `<x86intrin.h>`). On modern x86 CPUs with an **invariant TSC** it ticks at a constant rate regardless of frequency scaling. Two cautions: `rdtsc` is not serialising, so the CPU may reorder it around the code you time (use `__rdtscp` or an `lfence`), and cycles must be converted to nanoseconds with a calibrated rate. Timing itself costs something, so time stages, not single instructions.

            ```cpp
            auto t0 = std::chrono::steady_clock::now();
            on_packet(pkt);
            auto t1 = std::chrono::steady_clock::now();
            hist.record(std::chrono::duration_cast<std::chrono::nanoseconds>(t1 - t0).count());
            ```

            ### Warm-up, jitter and determinism
            The first messages after start are slow: instruction and data caches are cold, branch predictors are untrained, pages are not yet mapped, and lazily bound library calls go through the dynamic linker once. Firms run **warm-up** traffic through the real path (orders built but never sent) and keep running it in quiet periods so the code stays in cache. **Jitter** is variation from outside your code: interrupts, the scheduler moving your thread, CPU frequency changes, other processes, transparent huge page compaction. **Determinism** means the same input takes the same time; the next topics (pinning, isolated cores, prefaulting) are how you buy it.

            ### Making calls free
            A `virtual` call through a base pointer is an indirect jump the compiler usually can't inline, and inlining is what unlocks most other optimisations. Options: mark classes `final` so calls through the concrete type devirtualise; make the strategy a template parameter; or use **CRTP**, where the base calls `static_cast<Derived&>(*this).impl()` and everything is resolved at compile time. Profile first: a well-predicted virtual call costs only a few cycles, so the bigger win is usually the inlining it blocks.

            Use it when: you're asked "how would you make this faster?" in a trading interview. Start with "what's the p99 and where is it measured", not with micro-optimisations.
        """),
        interview=[
            card("What's the difference between latency and throughput, and can you trade one for the other?",
                 "Latency is the time for one event; throughput is events per unit time. Batching, buffering and Nagle-style coalescing raise throughput but add waiting time to each event, so latency-critical systems process each event as soon as it arrives.",
                 twists=["A colleague doubles throughput by processing packets in batches of 32. Why might the trading desk be unhappy?",
                         "Can a system have great throughput and terrible latency? Give an example."]),
            card("Why do trading firms report p99 and p99.9 rather than the average?",
                 "Averages hide rare long stalls, and those stalls cluster at busy moments when being fast matters most. Percentiles from a histogram show the tail; the max shows the worst case.",
                 twists=["Your mean went down and your p99.9 went up after a change. Is that an improvement?",
                         "What is coordinated omission, and how does it make a tail look better than it is?"], trap=True),
            card("What must not happen on the hot path, and why?",
                 "No heap allocation (the allocator can lock or fault in pages), no locks (contention sleeps in the kernel), no system calls (a mode switch, possibly blocking), no throwing exceptions, and no unbounded work. Preallocate, use single-writer designs and lock-free queues, and push logging to another thread.",
                 twists=["Which line here allocates: `std::string id = \"ORD\" + std::to_string(n);`?",
                         "Is `std::vector::push_back` allowed on the hot path?"]),
            card("How would you time a function that takes about 100 ns?",
                 "Use `steady_clock` or `rdtscp`/`rdtsc` with fencing, measure many runs after warm-up, record into a histogram and report percentiles. Subtract the timer's own overhead and look at the stage, not one instruction.",
                 twists=["Why not `std::chrono::system_clock`?", "Why can `rdtsc` give a misleading number without a fence?"]),
            card("How do you avoid the cost of virtual functions on the hot path?",
                 "Resolve the call at compile time: mark the concrete class `final` so the compiler can devirtualise, pass the strategy as a template parameter, or use CRTP. The real win is that the call can then be inlined.",
                 twists=["Is a virtual call slow because of the vtable lookup or because of what it prevents?",
                         "What does `final` let the compiler do?"]),
        ],
        checks=[
            predict("""
                std::vector<int> ns{5, 5, 5, 6, 6, 6, 7, 7, 8, 500};
                long sum = 0;
                for (int x : ns) sum += x;
                auto pct = [&](std::size_t p) { return ns[(p * ns.size() + 99) / 100 - 1]; };
                std::cout << "mean " << sum / (long)ns.size() << " p50 " << pct(50) << " p90 " << pct(90) << "\\n";
                """, ["mean 55 p50 6 p90 8", "mean 55 p50 6 p90 500", "mean 6 p50 6 p90 8", "mean 55 p50 5 p90 7"], 0,
                    "One 500 ns outlier drags the mean to 55, which matches no real sample. Nearest-rank p50 is the 5th value (6) and p90 the 9th (8)."),
            predict("""
                auto d = std::chrono::nanoseconds(1'500'000);
                std::cout << std::chrono::duration_cast<std::chrono::microseconds>(d).count() << " "
                          << std::chrono::duration_cast<std::chrono::milliseconds>(d).count() << "\\n";
                """, ["1500 1", "1500 2", "1500 1.5", "1500000 1500"], 0,
                    "`duration_cast` truncates toward zero: 1,500,000 ns is 1500 µs and 1 ms, not 1.5 or 2."),
            concept("Which clock should you use to time an interval on the hot path?",
                    ["std::chrono::steady_clock", "std::chrono::system_clock", "std::time(nullptr)", "std::chrono::utc_clock"], 0,
                    "steady_clock is monotonic. system_clock and utc_clock follow wall time and can jump; time() has one-second resolution."),
            review("An AI wrote this per-order handler for the hot path. What's the biggest problem?", """
                void on_fill(const Fill& f) {
                    std::string msg = "FILL " + f.symbol + " " + std::to_string(f.qty);
                    std::cout << msg << std::endl;
                    positions[f.symbol] += f.qty;   // std::map<std::string, long>
                }
                """, ["Lines 2-3: it allocates strings and makes a flushing system call on every fill",
                      "Line 4: `+=` on a map is undefined behaviour",
                      "Line 1: Fill should be passed by value",
                      "Nothing is wrong"], 0,
                     "String building allocates, `std::endl` flushes with a `write` system call, and even the map lookup compares strings. Push a small binary record to a logging thread and key positions by an integer symbol id."),
            scenario("Your p50 is 1.8 µs and steady, but every few seconds a single message takes 300 µs. What's the most likely kind of cause?",
                     ["Something occasionally blocks or interrupts the thread: a lock, a page fault, a syscall, or preemption",
                      "The CPU is too slow on average", "The compiler didn't use -O3", "The p50 measurement is wrong"], 0,
                     "Rare, large spikes on a fast median point to events, not to slow code: page faults, contended locks, log flushes, interrupts or the scheduler moving the thread."),
            concept("What does warm-up before measuring (and between bursts) fix?",
                    ["Cold caches, untrained branch predictors and not-yet-mapped pages", "Integer overflow in the timer",
                     "The need for -O2", "Network packet loss"], 0,
                    "The first passes through code are slow for hardware reasons. Firms keep the path warm with traffic that never leaves the box."),
            fill("Fill in the blank so the CRTP base calls the strategy without a virtual call and prints `buy`.", """
                #include <iostream>
                template <class D>
                struct Strategy {
                    const char* on_tick(int px) { return static_cast<____&>(*this).decide(px); }
                };
                struct MeanRevert : Strategy<MeanRevert> {
                    const char* decide(int px) { return px < 100 ? "buy" : "hold"; }
                };
                int main() {
                    MeanRevert s;
                    std::cout << s.on_tick(98) << "\\n";
                }
                """, ["D", "Strategy<D>", "int"], 0,
                 "The base knows its derived type as `D`, so the cast resolves `decide` at compile time and it can be inlined. `Strategy<D>` has no `decide`, so it doesn't compile.", expect="buy"),
            concept("Why can a raw `rdtsc` read give a misleading timing?",
                    ["It isn't serialising, so the CPU can execute it before the code you meant to time finishes",
                     "It counts milliseconds, which is too coarse", "It always makes a system call", "It only works in debug builds"], 0,
                    "Out-of-order execution can move the read. Use `rdtscp` or an `lfence`, and calibrate cycles to nanoseconds."),
            review("An AI wrote this to measure latency. What's wrong?", """
                auto start = std::chrono::system_clock::now();
                handle(msg);
                auto end = std::chrono::system_clock::now();
                record((end - start).count());
                """, ["Lines 1 and 3: system_clock is wall time and can jump; use steady_clock",
                      "Line 4: `.count()` returns seconds", "Line 2: handle must be inlined to be timed", "Nothing is wrong"], 0,
                     "An NTP adjustment between the two reads makes the interval wrong, even negative. steady_clock never goes backwards."),
            concept("Which of these is fine to do on the hot path?",
                    ["Write into a buffer that was allocated at startup", "Call `push_back` on a vector that may need to grow",
                     "Lock a `std::mutex` shared with the GUI thread", "Throw an exception for a rejected order"], 0,
                    "Preallocated memory costs nothing to reuse. Growth can allocate and fault pages, a shared mutex can block, and throwing is slow."),
            order("Put the lines in order so the program prints the median latency `p50 5`.", [
                "std::vector<int> lat{9, 3, 7, 1, 5};",
                "std::sort(lat.begin(), lat.end());",
                "const int p50 = lat[(50 * lat.size() + 99) / 100 - 1];",
                "std::cout << \"p50 \" << p50 << \"\\n\";",
            ], "Percentiles are read from sorted samples: sort first, then take the nearest-rank index (here index 2).", expect="p50 5"),
            scenario("A teammate says: 'Our strategy interface is virtual; that's why we're slow.' What do you do first?",
                     ["Profile the hot path and check whether the calls are actually hot and blocking inlining",
                      "Rewrite every class with CRTP immediately", "Switch the build to -O0 to compare", "Move the strategy to Python"], 0,
                     "Measure before rewriting. If the virtual call is hot, `final`, templates or CRTP make it inlinable; often the real cost is elsewhere."),
        ],
        hook=hook(
            "A pit crew changing tyres has every tool laid out before the car arrives. Nobody walks to the store room mid-stop. The hot path is the pit stop; allocation, locks and system calls are trips to the store room.",
            "Measure the tail, keep the hot path free of allocation, locks and syscalls, and prepare everything before the event.",
        ),
    ),
    topic(
        "cpp-ll-queues", "Lock-free ring buffers and message passing", "mastery", 3, 6, 40,
        covers=[
            "SPSC ring buffer design: one producer, one consumer, fixed array, head and tail indices",
            "Power-of-two capacity and masking with `& (N - 1)` instead of `%`",
            "Free-running unsigned counters and why wrap-around is safe",
            "Memory ordering in the ring buffer: release on publish, acquire on read",
            "Cache-line padding (alignas(64)) to stop false sharing, and cached copies of the other index",
            "Busy polling vs blocking, and spin-then-park",
            "Disruptor-style designs: sequences, preallocated events, multiple consumers",
            "MPSC and MPMC queues and why they cost more",
        ],
        brief=md("""
            - An **SPSC ring buffer** links one producer thread to one consumer through a fixed array. The producer alone writes `tail`, the consumer alone writes `head`: no lock, no CAS.
            - Use a **power-of-two** capacity and index with `i & (N - 1)`, one AND instead of a division.
            - Let both counters run up forever as `std::size_t`; `tail - head` is the fill level even after they wrap.
            - Write the slot, then store `tail` with **release**; the consumer loads `tail` with **acquire**, then reads. The same pair on `head` protects slot reuse.
            - Put `head` and `tail` on separate cache lines (`alignas(64)`) to avoid **false sharing**.
            - **Busy polling** is fastest but burns a core; blocking adds microseconds of wake-up.
            - The **Disruptor** adds preallocated events, sequence numbers and many consumers per event.
            - **Trap:** a `relaxed` store of `tail`. It passes tests on x86 and breaks on ARM or after a compiler reorder.
        """),
        deep=md("""
            ### Why a ring buffer
            Trading systems split work across pinned threads: a feed handler parses packets, a strategy thread decides, a gateway thread sends orders, a logger writes to disk. They talk through queues, and a `std::queue` guarded by a `std::mutex` is the wrong tool: the lock can put a thread to sleep in the kernel, and `std::deque` allocates as it grows. A **single-producer single-consumer (SPSC)** ring buffer needs neither. Each index has exactly one writer, so plain atomic loads and stores are enough; no compare-and-swap, no lock.

            ### The design
            ```cpp
            template <class T, std::size_t N>
            class Spsc {
                static_assert(N && (N & (N - 1)) == 0, "N must be a power of two");
                alignas(64) std::atomic<std::size_t> head_{0};  // written by consumer
                std::size_t tail_cache_ = 0;                    // consumer's last view of tail
                alignas(64) std::atomic<std::size_t> tail_{0};  // written by producer
                std::size_t head_cache_ = 0;                    // producer's last view of head
                alignas(64) std::array<T, N> buf_{};
            public:
                bool push(const T& v) {
                    const std::size_t t = tail_.load(std::memory_order_relaxed);  // we own tail
                    if (t - head_cache_ == N) {                                    // looks full
                        head_cache_ = head_.load(std::memory_order_acquire);
                        if (t - head_cache_ == N) return false;                    // is full
                    }
                    buf_[t & (N - 1)] = v;
                    tail_.store(t + 1, std::memory_order_release);                 // publish
                    return true;
                }
                bool pop(T& out) {
                    const std::size_t h = head_.load(std::memory_order_relaxed);   // we own head
                    if (h == tail_cache_) {                                         // looks empty
                        tail_cache_ = tail_.load(std::memory_order_acquire);
                        if (h == tail_cache_) return false;                         // is empty
                    }
                    out = buf_[h & (N - 1)];
                    head_.store(h + 1, std::memory_order_release);                  // slot is free
                    return true;
                }
            };
            ```

            **Power of two and masking.** With `N = 1024`, `t & 1023` equals `t % 1024` but costs one cycle; a division by a value the compiler can't see costs tens. It also makes the free-running counters safe: `std::size_t` wraps modulo 2^64, and because N divides 2^64, slot `t & (N - 1)` stays correct across the wrap and `tail - head` still gives the fill level. Counting up forever also removes the classic "is `head == tail` empty or full?" ambiguity without wasting a slot.

            **Memory ordering.** The producer writes `buf_[slot]` and then stores `tail` with `release`. The consumer loads `tail` with `acquire`. If it sees the new value, the release-acquire pair guarantees it also sees the slot's contents. The mirror pair on `head` guarantees that the consumer has finished reading a slot before the producer reuses it. Loading your *own* index can be `relaxed`, since no other thread writes it. With `relaxed` on the publishing store, both the compiler and a weakly ordered CPU (ARM, POWER) may make the new `tail` visible before the data. On x86 ordinary stores are not reordered with other stores, so the bug often hides until the compiler moves something or the code runs on ARM.

            **False sharing.** A cache line is 64 bytes on mainstream x86. If `head_` and `tail_` share one, every push invalidates the consumer's copy and every pop invalidates the producer's, even though they touch different variables. `alignas(64)` puts each on its own line. (`std::hardware_destructive_interference_size` in `<new>` names this constant; GCC warns when it's used in a header because its value can differ between builds.) The **cached index** (`head_cache_`, `tail_cache_`) is the second trick: the producer re-reads the consumer's line only when the queue looks full, so in steady state each side mostly reads its own line.

            ### Polling or blocking
            A **busy-polling** consumer loops on `pop` forever. It reacts within nanoseconds, but it occupies a whole core at 100%; HFT firms accept that on isolated cores (add `_mm_pause()` in the loop to be kinder to a hyperthread sibling and save power). **Blocking** (condition variable, futex, `std::atomic::wait` in C++20) frees the core but costs several microseconds to wake the thread. A common middle path is **spin-then-park**: spin for a few microseconds, then sleep until notified.

            ### Disruptor-style designs
            The **LMAX Disruptor** (Java, 2011) made these ideas famous. A ring of preallocated event objects is reused forever, so nothing is allocated per message. Producers claim **sequence numbers**; each consumer tracks its own sequence, and consumers can depend on one another (journal and replicate before business logic) while all reading the same slot, so one event is processed by several stages without copying. Consumers that fall behind can process a whole run of available events in one batch.

            ### More than one producer
            With several producers, claiming a slot needs an atomic read-modify-write (`fetch_add` or a CAS loop) on `tail`, and a consumer must know when each claimed slot is actually written (a per-slot sequence number). That shared counter is contended, so **MPSC** and **MPMC** queues are slower. A common answer in interviews: give each producer its own SPSC queue and have the consumer poll them in turn.

            Use it when: two pinned threads must pass messages at nanosecond cost. Reach for an existing, tested queue (Boost.Lockfree `spsc_queue`, `rigtorp::SPSCQueue`) in production unless you can test your own under a race detector.
        """),
        interview=[
            card("Design a lock-free single-producer single-consumer queue.",
                 "A fixed power-of-two array with two free-running `size_t` counters. The producer writes the slot then stores `tail` with release; the consumer loads `tail` with acquire then reads the slot, and stores `head` with release after reading. Each counter has one writer, so no CAS is needed; pad the counters to separate cache lines.",
                 twists=["Why doesn't an SPSC queue need compare-and-swap at all?",
                         "What changes if a second producer appears?"]),
            card("Why use a power-of-two capacity?",
                 "So the slot index is `counter & (N - 1)`, a single AND, instead of `counter % N`, which is a division. It also lets free-running counters wrap at 2^64 without corrupting the slot index.",
                 twists=["With N = 1000 and counters that wrap at 2^64, what goes wrong with `counter % N`?"]),
            card("Which memory orders does the ring buffer need, and where?",
                 "Release on the store that publishes the new index (tail after writing data, head after reading data) and acquire on the load of the other side's index. A thread's own index can be loaded relaxed. Release-acquire makes the slot contents visible together with the index.",
                 twists=["The code uses relaxed everywhere and passes all tests on your x86 laptop. Is it correct?",
                         "Is `seq_cst` everywhere wrong or just slower?"], trap=True),
            card("What is false sharing and how do you prevent it in a queue?",
                 "Two threads writing different variables on the same cache line force the line to bounce between cores, so each write costs a cache-coherence round trip. Align `head` and `tail` (and anything else hot and written by different threads) to separate 64-byte lines.",
                 twists=["Your per-thread counters live in `std::array<std::atomic<long>, 8>`. Why does adding threads make each one slower?",
                         "Why cache the other side's index locally?"]),
            card("Busy polling or blocking for the consumer?",
                 "Polling gives the lowest and most predictable latency but burns a core; it fits pinned threads on isolated cores. Blocking saves CPU but adds microseconds of wake-up. Spin-then-park is the compromise when cores are shared.",
                 twists=["Your queue runs on a 2-vCPU cloud VM next to other services. Should the consumer spin?"]),
            card("What did the LMAX Disruptor add beyond a plain ring buffer?",
                 "Preallocated, reused event objects, sequence numbers claimed by producers and tracked per consumer, a dependency graph so several consumers process the same event in stages without copying, and batching for consumers that fall behind.",
                 twists=["How can three consumers each handle every event without three copies?"]),
        ],
        checks=[
            predict("""
                for (std::size_t i : {5, 8, 13, 1031}) std::cout << (i & 7) << " ";
                std::cout << "\\n";
                """, ["5 0 5 7", "5 8 5 7", "5 0 5 1", "0 0 5 7"], 0,
                    "`i & 7` keeps the low three bits, which is `i % 8` for unsigned values: 13 % 8 = 5 and 1031 % 8 = 7."),
            predict("""
                std::size_t head = SIZE_MAX - 1;   // consumer counter, about to wrap
                std::size_t tail = head + 3;       // producer pushed three more: wraps past zero
                std::cout << tail << " " << tail - head << "\\n";
                """, ["1 3", "1 -3", "0 3", "Error: RuntimeError"], 0,
                    "Unsigned arithmetic wraps modulo 2^64, so `tail` becomes 1 and `tail - head` is still 3. This is why free-running counters are safe."),
            predict("""
                #include <array>
                #include <atomic>
                #include <cstddef>
                #include <iostream>
                template <class T, std::size_t N>
                struct Ring {
                    std::atomic<std::size_t> head{0}, tail{0};
                    std::array<T, N> buf{};
                    bool push(T v) {
                        auto t = tail.load(std::memory_order_relaxed);
                        if (t - head.load(std::memory_order_acquire) == N) return false;
                        buf[t & (N - 1)] = v;
                        tail.store(t + 1, std::memory_order_release);
                        return true;
                    }
                    bool pop(T& v) {
                        auto h = head.load(std::memory_order_relaxed);
                        if (h == tail.load(std::memory_order_acquire)) return false;
                        v = buf[h & (N - 1)];
                        head.store(h + 1, std::memory_order_release);
                        return true;
                    }
                };
                int main() {
                    Ring<int, 4> r;
                    int ok = 0;
                    for (int i = 1; i <= 6; ++i) ok += r.push(i * 10);
                    std::cout << "pushed " << ok << "\\n";
                    int v;
                    while (r.pop(v)) std::cout << v << " ";
                    std::cout << "\\n";
                }
                """, ["pushed 4\n10 20 30 40", "pushed 6\n30 40 50 60", "pushed 3\n10 20 30", "pushed 4\n30 40 50 60"], 0,
                    "A capacity-4 ring holds four items, so pushes 5 and 6 return false (full) instead of overwriting. Popping returns them in FIFO order."),
            predict("""
                #include <array>
                #include <atomic>
                #include <cstddef>
                #include <iostream>
                #include <thread>
                template <class T, std::size_t N>
                struct Ring {
                    alignas(64) std::atomic<std::size_t> head{0};
                    alignas(64) std::atomic<std::size_t> tail{0};
                    alignas(64) std::array<T, N> buf{};
                    bool push(T v) {
                        auto t = tail.load(std::memory_order_relaxed);
                        if (t - head.load(std::memory_order_acquire) == N) return false;
                        buf[t & (N - 1)] = v;
                        tail.store(t + 1, std::memory_order_release);
                        return true;
                    }
                    bool pop(T& v) {
                        auto h = head.load(std::memory_order_relaxed);
                        if (h == tail.load(std::memory_order_acquire)) return false;
                        v = buf[h & (N - 1)];
                        head.store(h + 1, std::memory_order_release);
                        return true;
                    }
                };
                int main() {
                    static Ring<long, 256> q;
                    long sum = 0;
                    std::thread consumer([&] {
                        long v;
                        for (int got = 0; got < 100000;) if (q.pop(v)) { sum += v; ++got; }
                    });
                    for (long i = 1; i <= 100000; ++i) while (!q.push(i)) {}
                    consumer.join();
                    std::cout << sum << "\\n";
                }
                """, ["5000050000", "It varies from run to run", "Less than 5000050000: full pushes drop items", "Error: RuntimeError"], 0,
                    "The producer retries while the ring is full, and release/acquire make each slot visible with its index, so every value 1..100000 arrives exactly once. `join` makes `sum` safe to read.",
                    prompt="Two threads share this queue. What does it print?"),
            concept("In the SPSC queue, why must the producer store `tail` with `memory_order_release`?",
                    ["So the consumer that acquires the new tail is guaranteed to see the slot's data",
                     "So two producers can't both write tail", "Because relaxed stores are slower", "To flush the cache line to RAM"], 0,
                    "Release-acquire orders the slot write before the index becomes visible. It is about visibility between threads, not about RAM or speed."),
            review("An AI wrote the producer side of an SPSC queue. What's wrong?", """
                bool push(const Msg& m) {
                    auto t = tail_.load(std::memory_order_relaxed);
                    if (t - head_.load(std::memory_order_acquire) == N) return false;
                    tail_.store(t + 1, std::memory_order_release);
                    buf_[t & (N - 1)] = m;
                    return true;
                }
                """, ["Lines 4-5: tail is published before the slot is written, so the consumer can read stale data",
                      "Line 2: the producer's own tail must be loaded with acquire",
                      "Line 3: the full check should use `>` instead of `==`",
                      "Nothing is wrong"], 0,
                     "The release store must come after the data write. Here the consumer can see the new tail, read the slot, and get the old message."),
            review("An AI wrote this queue for a feed thread and a strategy thread. What will hurt latency most?", """
                struct Queue {
                    std::atomic<std::size_t> head{0};
                    std::atomic<std::size_t> tail{0};
                    Msg buf[1000];
                    // push: buf[tail % 1000] = m; tail.store(..., release);
                };
                """, ["Lines 2-3: head and tail share a cache line (false sharing), and `% 1000` is a division per operation",
                      "Line 4: a C array can't be used from two threads",
                      "Line 2: head must be a plain size_t",
                      "Nothing is wrong"], 0,
                     "The two counters bounce one cache line between cores on every push and pop. A capacity of 1000 also forces `%`; use 1024 and `& 1023`, and `alignas(64)` each counter."),
            fill("Fill in the blank so the ring indexes its four slots correctly and prints `10 20 30 40`.", """
                std::array<int, 4> buf{};
                const std::size_t N = 4;
                for (std::size_t t = 0; t < 4; ++t) buf.at(t & (____)) = int(t + 1) * 10;
                for (std::size_t h = 0; h < 4; ++h) std::cout << buf.at(h & (N - 1)) << " ";
                std::cout << "\\n";
                """, ["N - 1", "N + 1", "N"], 0,
                 "For a power-of-two N, `& (N - 1)` keeps the index in 0..N-1. `& (N + 1)` maps two counters to the same slot, and `& N` gives 0 or 4, so `.at(4)` throws.",
                 expect="10 20 30 40"),
            order("Put the producer's steps in order (one push into an SPSC ring).", [
                "auto t = tail_.load(std::memory_order_relaxed);",
                "if (t - head_.load(std::memory_order_acquire) == N) return false;",
                "buf_[t & (N - 1)] = msg;",
                "tail_.store(t + 1, std::memory_order_release);",
                "return true;",
            ], "Read your own index, check for space against the consumer's index, write the data, and only then publish the new tail with release."),
            scenario("Your consumer thread spins on `pop()` and you now must run on a shared 4-vCPU cloud VM with other services. Latency of a few microseconds is fine. What do you change?",
                     ["Spin briefly, then block (spin-then-park) so the thread doesn't burn a shared core",
                      "Keep spinning at 100%: polling is always best", "Add a mutex around pop", "Make the ring bigger"], 0,
                     "Busy polling only pays when you own the core. On shared vCPUs it steals CPU from neighbours and can even be preempted, which makes latency worse."),
            concept("Three strategy threads must send orders to one gateway thread. What's the usual low-latency design?",
                    ["One SPSC queue per strategy thread; the gateway polls them in turn",
                     "One SPSC queue shared by all three producers", "A std::queue with a mutex", "Each strategy writes to the socket itself"], 0,
                    "An SPSC queue is only correct with one producer. Separate SPSC queues avoid a contended shared counter that an MPSC queue would need."),
            concept("What does the Disruptor's sequence-per-consumer design allow that a plain SPSC queue doesn't?",
                    ["Several consumers process the same preallocated event in stages without copying it",
                     "Unlimited capacity without allocation", "Lock-free use from any number of threads with no atomics", "Ordering guarantees without memory barriers"], 0,
                    "Each consumer tracks how far it has read, and a stage can wait on another stage's sequence, so one ring feeds a pipeline."),
        ],
        hook=hook(
            "A railway parcel counter with a rotating shelf of numbered pigeonholes. The clerk on one side only ever moves the 'next to fill' marker; the clerk on the other only moves the 'next to collect' marker. They never need to talk, and the shelf never grows.",
            "One writer per index, write the data before you publish the index, and pad the indices apart.",
        ),
    ),
    topic(
        "cpp-ll-systems", "CPU pinning, NUMA and the network path", "mastery", 2, 6, 35,
        covers=[
            "Thread affinity (pthread_setaffinity_np, taskset) and isolated cores (isolcpus, nohz_full, IRQ affinity)",
            "Hyperthreads, frequency scaling and C-states as sources of jitter",
            "NUMA awareness: local vs remote memory, first-touch, numactl, NIC locality",
            "Huge pages and TLB misses: 2 MiB/1 GiB pages, hugetlbfs vs transparent huge pages",
            "Kernel bypass (overview): DPDK, Solarflare/AMD OpenOnload and ef_vi, FPGAs",
            "Avoiding page faults: prefaulting, MAP_POPULATE, mlockall",
            "Logging off the hot path: binary records, a background thread, deferred formatting",
        ],
        brief=md("""
            - **Pin** hot threads to cores (`pthread_setaffinity_np`, `taskset`) so caches stay warm.
            - **Isolate** those cores: `isolcpus` or cpusets, `nohz_full` for the timer tick, interrupts routed elsewhere, hyperthread sibling idle, frequency fixed.
            - **NUMA**: remote-socket memory is slower, and Linux places a page where it is **first touched**. Pin first, then allocate; keep network threads on the NIC's socket.
            - **Huge pages** (2 MiB, 1 GiB) cut **TLB misses**: one entry covers 512 times a 4 KiB page.
            - **Kernel bypass** (DPDK, OpenOnload, ef_vi) lets user space poll the NIC: no syscalls, interrupts or copies.
            - **Prefault** at startup (touch every page, `MAP_POPULATE`) and `mlockall` so the hot path never faults.
            - **Log** by queueing a binary record; another thread formats and writes it.
            - **Trap:** `vector::reserve` touches no pages, so first writes still fault on the hot path.
        """),
        deep=md("""
            The previous topics removed slow work from your code. This one removes interference from everything around it: the scheduler, other cores, the memory system and the kernel's network stack.

            ### Pinning and isolated cores
            Left alone, Linux migrates threads between cores; each move throws away warm L1/L2 caches and branch history. Pin each hot thread:

            ```cpp
            #include <pthread.h>
            #include <sched.h>
            void pin_to(int core) {
                cpu_set_t set;
                CPU_ZERO(&set);
                CPU_SET(core, &set);
                pthread_setaffinity_np(pthread_self(), sizeof(set), &set);  // returns 0 on success
            }
            ```

            Pinning alone isn't enough: other processes and kernel work can still run on that core. Typical tuning on a trading box:

            - `isolcpus=4-7` (or a cpuset) on the kernel command line so the scheduler puts nothing else there.
            - `nohz_full=4-7` to stop the periodic timer tick on a core running a single task, and `rcu_nocbs=4-7` to move RCU callbacks off it.
            - Route device interrupts away (`/proc/irq/<n>/smp_affinity`, stop `irqbalance`), except perhaps the NIC queue you want close by.
            - Keep the hyperthread sibling of a hot core idle (or disable SMT): siblings share L1, L2 and execution units.
            - Fix frequency (performance governor, turbo policy chosen deliberately) and limit deep **C-states**, since waking a sleeping core takes microseconds.

            A `taskset` mask is a bitmask of cores: cores 2, 3 and 5 are `1<<2 | 1<<3 | 1<<5 = 0x2c`.

            ### NUMA
            A two-socket server has two **NUMA nodes**: each socket has its own memory controllers and RAM, and reaching the other socket's RAM crosses an interconnect, typically costing noticeably more latency and bandwidth. Linux's default policy is **first touch**: a page is placed on the node of the thread that first writes it. So pin a thread, then allocate and touch its memory from that thread. `numactl --cpunodebind=0 --membind=0 ./engine` binds a whole process; libnuma (`numa_alloc_onnode`) does it per allocation. The NIC hangs off one socket's PCIe lanes, so the feed and order threads belong on that node too. Check the layout with `lscpu` or `numactl --hardware`.

            ### Huge pages and the TLB
            Every virtual address is translated through page tables; the **TLB** caches recent translations. It has on the order of a thousand or two entries, so with 4 KiB pages it covers only a few MiB. An order book or a big lookup table spread over hundreds of MiB keeps missing, and each miss walks the page table (up to four or five dependent memory reads on x86-64). A 2 MiB page needs one entry where 4 KiB pages need 512.

            Two ways to get them on Linux: **explicit** huge pages (reserve with `vm.nr_hugepages`, then `mmap` with `MAP_HUGETLB` or a hugetlbfs file), which are predictable; or **transparent huge pages** (THP), where the kernel promotes regions itself (`madvise(p, len, MADV_HUGEPAGE)`). THP's background compaction (`khugepaged`) can itself cause stalls, so latency-sensitive shops often set THP to `madvise` or `never` and use explicit pages.

            ### No page faults on the hot path
            `mmap` and `malloc` of large blocks only reserve address space. The first write to each page takes a **page fault**: the kernel zeroes a page and maps it, which costs microseconds. Pay that at startup:

            ```cpp
            char* p = static_cast<char*>(std::malloc(len));
            for (std::size_t i = 0; i < len; i += 4096) p[i] = 0;   // touch every 4 KiB page
            ```

            Or pass `MAP_POPULATE` to `mmap`. Then call `mlockall(MCL_CURRENT | MCL_FUTURE)` so nothing is swapped out later; locking also faults pages in. Pre-touch the thread's stack the same way. Remember `std::vector::reserve` allocates but doesn't write, so it doesn't prefault anything.

            ### Kernel bypass
            The normal receive path is: NIC raises an interrupt, the kernel driver and TCP/IP stack process the packet, it waits in a socket buffer, and your `recv` system call copies it out. Each step adds time and jitter. **Kernel bypass** maps the NIC's descriptor rings into user space and the application polls them:

            | Option | What it is |
            |---|---|
            | DPDK | user-space poll-mode drivers for many NICs; you bring or build the protocol stack |
            | OpenOnload (Solarflare, now AMD) | a user-space TCP/UDP stack behind the normal sockets API; run an unchanged app with `onload ./app` |
            | ef_vi, TCPDirect | lower-level Solarflare APIs for raw frames or a minimal TCP, for the last few hundred nanoseconds |
            | FPGA / smart NIC | the strategy's simplest decisions in hardware, for nanosecond tick-to-trade |

            ### Logging off the hot path
            Formatting text and calling `write` per event is far too slow for the hot path, but you still need logs. The hot thread writes a small fixed-size **binary record** (TSC timestamp, a pointer or id for a static format string, raw arguments) into an SPSC ring. A logger thread on a non-isolated core does the formatting and the disk I/O. If the ring is full, count a dropped record rather than block. NanoLog and Quill are open-source loggers built this way.

            Use it when: an interviewer asks "your code is optimal, but p99.9 still spikes. What now?" The answers are in the machine, not the algorithm.
        """),
        interview=[
            card("Why pin a latency-critical thread to a core, and is pinning enough?",
                 "Pinning stops migrations that flush warm caches and branch predictors. It isn't enough on its own: the core must also be isolated from other tasks (isolcpus or cpusets), the timer tick (nohz_full) and device interrupts, with its hyperthread sibling idle.",
                 twists=["The thread is pinned but still shows 20 µs stalls every few milliseconds. What else runs on that core?"]),
            card("What is NUMA and how does it affect a trading engine?",
                 "On multi-socket servers each socket has local RAM; accessing the other socket's RAM is slower. Linux places pages by first touch, so pin threads first, allocate and touch memory from them, and keep network threads on the socket the NIC is attached to.",
                 twists=["Your main thread allocates all pools, then starts pinned workers on the other socket. What did you just do?",
                         "How would you check which node a NIC is on?"], trap=True),
            card("Why do huge pages help low-latency code?",
                 "The TLB holds a limited number of translations. With 2 MiB pages each entry covers 512 times more memory than with 4 KiB pages, so large working sets stop missing the TLB and paying page-table walks.",
                 twists=["Why might a firm disable transparent huge pages but still use huge pages?"]),
            card("What does kernel bypass remove from the receive path?",
                 "Interrupts, the kernel's protocol stack processing, the socket buffer copy and the `recv` system call. The NIC's rings are mapped into user space and a pinned thread polls them.",
                 twists=["What's the practical difference between DPDK and OpenOnload for an existing sockets application?"]),
            card("How do you guarantee the hot path never takes a page fault?",
                 "Allocate everything at startup, write to every page (or `mmap` with `MAP_POPULATE`), pre-touch thread stacks, and call `mlockall(MCL_CURRENT | MCL_FUTURE)` so pages stay resident. Then allocate nothing new on the hot path.",
                 twists=["Does `std::vector::reserve(1'000'000)` prefault memory?"], trap=True),
            card("How do you log from the hot path?",
                 "Don't format or write there. Push a fixed-size binary record (timestamp, format id, raw arguments) into a lock-free queue and let a background thread on another core format and write it; on overflow, drop and count rather than block.",
                 twists=["Why is `std::cout << ... << std::endl` doubly bad on the hot path?"]),
        ],
        checks=[
            predict("""
                std::cout << (1ull << 30) / (4ull << 10) << " " << (1ull << 30) / (2ull << 20) << "\\n";
                """, ["262144 512", "262144 2048", "512 262144", "1048576 512"], 0,
                    "One GiB needs 262,144 pages of 4 KiB but only 512 pages of 2 MiB, so 512 times fewer TLB entries.",
                    prompt="How many pages does 1 GiB take with 4 KiB pages and with 2 MiB pages?"),
            predict("""
                const long entries = 1536;
                std::cout << entries * 4 / 1024 << " MiB vs " << entries * 2 << " MiB\\n";
                """, ["6 MiB vs 3072 MiB", "6144 MiB vs 3072 MiB", "6 MiB vs 1536 MiB", "1 MiB vs 3 MiB"], 0,
                    "TLB reach is entries times page size: 1536 x 4 KiB = 6 MiB, but 1536 x 2 MiB = 3072 MiB.",
                    prompt="A TLB has 1536 entries. How much memory can it cover with 4 KiB pages vs 2 MiB pages?"),
            predict("""
                unsigned mask = 0;
                for (int core : {2, 3, 5}) mask |= 1u << core;
                std::cout << mask << " 0x" << std::hex << mask << "\\n";
                """, ["44 0x2c", "10 0xa", "44 0x235", "235 0xeb"], 0,
                    "Each core is one bit: 4 + 8 + 32 = 44 = 0x2c, the mask you'd give `taskset 0x2c`."),
            predict("""
                #include <cstdio>
                #include <vector>
                struct Rec { const char* fmt; long a; long b; };   // what the hot thread pushes
                int main() {
                    std::vector<Rec> ring;
                    ring.reserve(8);                     // done at startup
                    ring.push_back({"fill qty=%ld px=%ld\\n", 75, 10125});
                    ring.push_back({"cancel id=%ld lvl=%ld\\n", 9001, 3});
                    for (const Rec& r : ring) std::printf(r.fmt, r.a, r.b);  // logger thread formats
                }
                """, ["fill qty=75 px=10125\ncancel id=9001 lvl=3", "fill qty=%ld px=%ld\ncancel id=%ld lvl=%ld", "fill qty=75 px=10125", "Error: CompileError"], 0,
                    "The hot side stores only a pointer to a static format string and raw numbers; the formatting happens later, on the logger's side."),
            fill("Fill in the blank so the loop touches each 4 KiB page of a 1 MiB block exactly once and prints `touched 256`.", """
                const std::size_t len = 1 << 20;
                std::vector<char> raw(len);
                std::size_t touched = 0;
                for (std::size_t i = 0; i < len; i += ____) { raw[i] = 1; ++touched; }
                std::cout << "touched " << touched << "\\n";
                """, ["4096", "8192", "64"], 0,
                 "1 MiB / 4 KiB = 256 pages. A stride of 8192 skips every other page (128), and 64 touches each cache line, 16384 writes for the same effect.",
                 expect="touched 256"),
            review("An AI wrote this startup code for a pinned strategy thread. What's the latency problem?", """
                std::vector<Order> pool;
                pool.reserve(1'000'000);          // "prefault the order pool"
                pin_to(5);
                run_hot_loop(pool);               // push_back into pool per order
                """, ["Line 2: reserve allocates but writes nothing, so pages fault on first use in the hot loop",
                      "Line 3: pinning must happen after the hot loop starts",
                      "Line 2: reserve throws if the memory isn't free",
                      "Nothing is wrong"], 0,
                     "Untouched pages are mapped lazily. Write every page at startup (or use MAP_POPULATE) and lock memory so first use isn't on the hot path."),
            review("An AI wrote this for a dual-socket server where the NIC and core 20 are on node 1. What's wrong?", """
                int main() {
                    auto* book = new OrderBook[64];   // constructed (first touched) here, on node 0
                    std::thread t([&] { pin_to(20); run_feed(book); });
                    t.join();
                }
                """, ["Line 2: the main thread first-touches the books on node 0, so the node-1 thread reads remote memory",
                      "Line 3: threads can't be pinned from a lambda",
                      "Line 2: new[] can't allocate on a NUMA machine",
                      "Nothing is wrong"], 0,
                     "Under first-touch, pages live where they were first written. Allocate and initialise the books inside the pinned thread, or bind memory with libnuma."),
            review("An AI added this to the order-sending function. What's the problem?", """
                void send_order(const Order& o) {
                    gateway.send(o);
                    std::fprintf(log_file, "sent %s %d@%ld\\n", o.symbol, o.qty, o.px);
                    std::fflush(log_file);
                }
                """, ["Lines 3-4: formatting and a flushing write system call run on the hot path after every order",
                      "Line 2: send must come after logging",
                      "Line 3: fprintf is not thread-safe",
                      "Nothing is wrong"], 0,
                     "fprintf formats text and fflush calls write, which can block on disk. Push a binary record to a logger thread instead."),
            scenario("A pinned thread on an isolated core shows a 10-30 µs stall at a steady rhythm, many times a second. Your code does no I/O. What do you check first?",
                     ["Interrupts and the kernel timer tick on that core (IRQ affinity, nohz_full)",
                      "Whether the compiler unrolled the loop", "The size of the order struct", "Whether std::sort is stable"], 0,
                     "Regular stalls with no I/O point to the kernel: the scheduler tick, device interrupts or RCU work landing on your core."),
            concept("What does kernel bypass remove from the packet receive path?",
                    ["Interrupts, the kernel protocol stack, the socket copy and the recv system call",
                     "The need for a network card", "TCP's congestion control on the exchange's side", "The physical wire latency"], 0,
                    "The NIC's rings are mapped into user space and polled. Light in fibre and the switch hops are unchanged."),
            concept("Why does OpenOnload appeal to a team with an existing sockets-based gateway?",
                    ["It runs the unchanged sockets code on a user-space stack (for example with `onload ./app`)",
                     "It removes the need for a NIC", "It replaces TCP with a proprietary protocol at the exchange", "It is part of the C++ standard library"], 0,
                    "OpenOnload intercepts the sockets API. DPDK gives raw packet access and you bring the protocol stack yourself."),
            order("Put the startup of a hot thread in order.", [
                "pin_this_thread(core);                 // first: decides the NUMA node",
                "Pool* pool = allocate_pool(64 << 20);  // address space only",
                "prefault(pool);                        // write every page from this thread",
                "warm_up(pool);                         // run fake events through the real path",
                "run_hot_loop(pool);",
            ], "Pin first so first-touch places memory on the local node, allocate, write every page, warm caches with fake traffic, then start the real loop."),
        ],
        hook=hook(
            "A cricket team sets its field before the bowler runs in. Each fielder stands in a fixed spot (pinned), the umpire keeps spectators off the pitch (isolated cores), and the kit is unpacked before play (prefaulted memory). Nobody is moved mid-over.",
            "Pin it, isolate it, keep memory local and prefaulted, and keep the kernel out of the way.",
        ),
    ),
    topic(
        "cpp-ll-orderbook", "Building an order book in C++", "mastery", 3, 7, 45,
        covers=[
            "Limit order book structure: bids, asks, best bid/ask, spread, price-time priority",
            "Price levels and FIFO queues of orders at each level",
            "Choosing containers for speed: std::map vs a flat array of levels vs a sorted vector, plus an id index",
            "Add, cancel, modify and match operations and their complexity",
            "Integer prices (ticks) instead of floating point",
            "Testing for correctness (replay, invariants, a reference model) and for latency",
        ],
        brief=md("""
            - A **limit order book** holds resting **bids** and **asks**. Best bid is the highest bid, best ask the lowest ask; the gap is the **spread**.
            - Matching uses **price-time priority**: better price first, then the oldest order at that price.
            - Each **price level** is a FIFO queue. A crossing order trades at resting prices; the remainder rests.
            - Textbook containers: `std::map` per side plus a hash index from order id to position. Fast books use a **flat array of levels indexed by tick**.
            - Targets: best price O(1), add O(1) at an existing level, cancel O(1) via the index, each fill O(1).
            - Prices are **integer ticks** (`int64_t`), never `double`.
            - Test with exchange replays, invariants and a slow reference book.
            - **Trap:** cancelling by scanning the queue: O(n) exactly when the level is busy.
        """),
        deep=md("""
            "Build an order book" is the signature quant/HFT coding question. Interviewers want a correct matcher first, then a discussion of containers, complexity and what a production book does differently.

            ### The structure
            Two sides. **Bids** sorted from highest price down, **asks** from lowest up, so the best of each is at the front. At every price, orders wait in arrival order. An incoming buy at price P trades while the best ask is at or below P, oldest order first, at the *resting* order's price; whatever is left rests on the bid side. Cancels remove an order by id; a quantity reduction usually keeps time priority, while a price change or quantity increase usually loses it (cancel plus new add). Exact rules vary by exchange.

            ### A clear version
            ```cpp
            using Price = std::int64_t;                        // ticks, not rupees
            struct Order { std::uint64_t id; Price px; std::int64_t qty; bool buy; };

            std::map<Price, std::list<Order>, std::greater<Price>> bids;  // begin() = best bid
            std::map<Price, std::list<Order>> asks;                        // begin() = best ask
            struct Loc { bool buy; Price px; std::list<Order>::iterator it; };
            std::unordered_map<std::uint64_t, Loc> where;                  // id -> position

            // match an incoming buy against asks
            while (in.qty > 0 && !asks.empty() && asks.begin()->first <= in.px) {
                auto lvl = asks.begin();
                Order& rest = lvl->second.front();             // oldest at the best price
                std::int64_t q = std::min(in.qty, rest.qty);
                report_trade(q, lvl->first);                   // trades at the resting price
                in.qty -= q; rest.qty -= q;
                if (rest.qty == 0) { where.erase(rest.id); lvl->second.pop_front(); }
                if (lvl->second.empty()) asks.erase(lvl);
            }
            ```

            `std::list` iterators stay valid when other elements are inserted or erased, so the id index can store one and cancel in O(1): look up the id, erase from the list, drop the level if it emptied.

            | Operation | map + list + hash index | flat array of levels |
            |---|---|---|
            | best bid/ask | O(1) (`begin()`) | O(1) (tracked index) |
            | add at existing level | O(log L) find, O(1) append | O(1) |
            | add at new level | O(log L) | O(1), plus moving the best index |
            | cancel by id | O(1) average | O(1) average |
            | each fill | O(1) | O(1) |

            L is the number of price levels. The main cost of the clear version isn't the big-O; it's the memory: every `std::map` node and `std::list` node is a separate heap allocation scattered across memory, so walking them misses the cache, and `new` on the hot path is banned anyway.

            ### What fast books do
            - **Flat array of levels.** Prices live on a tick grid and nearly all activity is within a few hundred ticks of the touch. Index an array by `price - base` and track the best index. Moving the best after a level empties means scanning to the next non-empty slot, which is short in practice; a bitmap of non-empty levels with `std::countr_zero` makes it a few instructions. A sorted `std::vector` of levels with the best at the **back** is another option: inserts near the top move few elements.
            - **Pooled, intrusive orders.** Orders come from a preallocated pool and carry their own `prev`/`next` links, so the FIFO queue is an intrusive doubly linked list with no allocation.
            - **Dense order ids.** If the exchange's ids are sequential, index a vector instead of hashing. Otherwise use an open-addressing hash map reserved up front.
            - **Market-data books.** A feed handler often only needs aggregated quantity per level (a market-by-price book); full per-order queues are needed for matching engines and for feeds that publish every order.

            ### Integer prices
            Binary floating point can't represent most decimal prices exactly:

            ```cpp
            double px = 4.35;
            std::cout << (long)(px * 100) << " " << std::llround(px * 100);   // 434 435
            ```

            Truncation turns 4.35 into 434 paise, equality tests fail, and two `double` prices that should be the same level become two map keys. Convert once at the edge with rounding (`llround(px / tick)`) and keep `int64_t` ticks everywhere inside. Quantities stay integers too.

            ### Testing
            - **Replay**: run a day of recorded exchange messages through the book and compare against the exchange's published snapshots or top-of-book after each message.
            - **Invariants** after every event: best bid < best ask once matching is done, no empty levels, level totals equal the sum of their orders, every indexed id points to a live order.
            - **Reference model**: a slow, obviously correct book (sorted vectors, linear scans) and randomized operation sequences fed to both; any difference is a bug.
            - **Latency**: time each operation on realistic replay traffic, record percentiles in a histogram, and watch p99.9, not the mean. Include bursts, where levels empty and the best price moves.

            Use it when: asked to design a matching engine, a market-data handler, or "a data structure for the top of the book".
        """),
        interview=[
            card("Design a limit order book. What data structures do you use and what are the complexities?",
                 "Per side, price levels sorted best-first, each holding a FIFO queue of orders, plus a hash map from order id to the order's position. With `std::map` + `std::list` + `unordered_map`: best price O(1), new level O(log L), cancel O(1), each fill O(1). A production book replaces the map with an array of levels indexed by tick and the lists with pooled intrusive lists.",
                 twists=["Why might a sorted vector beat `std::map` for price levels despite O(n) inserts?",
                         "Where exactly does the hash map from order id point to, and why must that pointer stay valid?"]),
            card("How do you make cancel O(1)?",
                 "Keep a map from order id to the order's location (level and list iterator, or a pointer into an intrusive list). Erasing from a doubly linked list given the node is O(1), and other inserts and erases don't invalidate it.",
                 twists=["Your queue at each level is a `std::vector<Order>`. What happens to cancel cost and to stored indices?"], trap=True),
            card("Why not use `double` for prices?",
                 "Most decimal prices aren't exactly representable in binary, so arithmetic drifts, equality and map lookups fail, and truncation can be off by a tick. Use integer ticks (`int64_t`), converting once at the boundary with rounding.",
                 twists=["`(long)(4.35 * 100)` prints what, and why?"]),
            card("What is price-time priority, and at what price does a crossing order trade?",
                 "Better-priced orders fill first; among equal prices, the earliest. An aggressive order trades at each resting order's price, walking levels until its limit or its quantity runs out, and any remainder rests.",
                 twists=["A buy for 10 at 102 meets asks of 5 at 101 and 10 at 102. List the trades."]),
            card("How would you test an order book you just wrote?",
                 "Replay recorded market data and compare against exchange snapshots, check invariants after every event, fuzz random operations against a slow reference book, and measure per-operation latency percentiles on realistic bursts.",
                 twists=["Which invariant catches a matcher that forgets to remove an emptied level?"]),
        ],
        checks=[
            predict("""
                #include <cstdint>
                #include <deque>
                #include <iostream>
                #include <map>
                struct Ord { int id; std::int64_t qty; };
                int main() {
                    std::map<std::int64_t, std::deque<Ord>> asks;   // price in ticks -> FIFO
                    asks[101].push_back({1, 5});
                    asks[101].push_back({2, 3});
                    asks[102].push_back({3, 10});
                    std::int64_t want = 10, limit = 102;             // incoming buy 10 @ 102
                    while (want > 0 && !asks.empty() && asks.begin()->first <= limit) {
                        auto lvl = asks.begin();
                        Ord& o = lvl->second.front();
                        std::int64_t q = std::min(want, o.qty);
                        std::cout << "id" << o.id << " " << q << "@" << lvl->first << "\\n";
                        want -= q; o.qty -= q;
                        if (o.qty == 0) lvl->second.pop_front();
                        if (lvl->second.empty()) asks.erase(lvl);
                    }
                    std::cout << "best ask " << asks.begin()->first << " qty " << asks.begin()->second.front().qty << "\\n";
                }
                """, ["id1 5@101\nid2 3@101\nid3 2@102\nbest ask 102 qty 8",
                      "id1 5@101\nid2 3@101\nid3 2@102\nbest ask 102 qty 10",
                      "id3 10@102\nbest ask 101 qty 5",
                      "id1 5@102\nid2 3@102\nid3 2@102\nbest ask 102 qty 8"], 0,
                    "The buy takes the best price first and the oldest order there (id1, then id2), each at the resting price 101, then 2 from 102. Eight remain at 102."),
            predict("""
                double px = 4.35;                    // rupees
                std::cout << (long)(px * 100) << " " << std::llround(px * 100) << "\\n";
                """, ["434 435", "435 435", "434 434", "435 434"], 0,
                    "4.35 is stored as 4.34999..., so `px * 100` is just under 435 and the cast truncates to 434. Round when converting, then keep integers."),
            predict("""
                std::map<long, int, std::greater<long>> bids{{9950, 3}, {10000, 7}, {9975, 1}};
                std::map<long, int> asks{{10050, 2}, {10025, 4}};
                std::cout << bids.begin()->first << " " << asks.begin()->first << " "
                          << asks.begin()->first - bids.begin()->first << "\\n";
                """, ["10000 10025 25", "9950 10025 75", "10000 10050 50", "9950 10050 100"], 0,
                    "With `std::greater` the bid map's begin() is the highest bid; the ask map's begin() is the lowest ask. The spread is 25 ticks."),
            predict("""
                std::list<int> level{1, 2, 3};
                auto it = std::next(level.begin());   // the index stores this for order 2
                level.push_back(4);
                level.push_front(0);
                level.erase(it);                      // cancel order 2 in O(1)
                for (int id : level) std::cout << id << " ";
                std::cout << "\\n";
                """, ["0 1 3 4", "0 2 3 4", "1 3 4", "Error: RuntimeError"], 0,
                    "List iterators survive other inserts, so the stored iterator still names order 2 and erasing it is O(1)."),
            fill("Fill in the comparator so `begin()` is the best (highest) bid and the program prints `best 10000`.", """
                std::map<long, int, ____> bids;
                bids[9950] = 3;
                bids[10000] = 7;
                bids[9975] = 1;
                std::cout << "best " << bids.begin()->first << "\\n";
                """, ["std::greater<long>", "std::less<long>", "std::less_equal<long>"], 0,
                 "Bids are sorted high to low so the best is at the front. `std::less` puts the lowest bid first, and `less_equal` isn't a valid strict ordering.",
                 expect="best 10000"),
            review("An AI wrote cancel for a book whose levels are `std::map<long, std::vector<Order>>`. What's the main problem?", """
                bool cancel(std::uint64_t id) {
                    for (auto& [px, orders] : bids)
                        for (auto it = orders.begin(); it != orders.end(); ++it)
                            if (it->id == id) { orders.erase(it); return true; }
                    return false;
                }
                """, ["Lines 2-4: it scans every level and order, O(n), and vector erase shifts the queue",
                      "Line 4: erase invalidates `it`, so this is undefined behaviour",
                      "Line 2: structured bindings can't be used on a map",
                      "Nothing is wrong"], 0,
                     "It returns right after the erase, so the invalidated iterator is never used. The cost is the problem: keep an id index and a structure with O(1) removal."),
            review("An AI wrote this to keep a book keyed by price. What will go wrong?", """
                std::map<double, Level> asks;
                void on_add(double px, long qty) {
                    asks[px].total += qty;         // px parsed from "101.15"
                }
                void on_cancel(double px, long qty) {
                    asks[px].total -= qty;         // px computed as base + 3 * tick
                }
                """, ["Lines 1, 3, 6: double keys from different computations may differ slightly, creating phantom levels",
                      "Line 3: operator[] can't be used with double keys",
                      "Line 6: total can go negative, which std::map forbids",
                      "Nothing is wrong"], 0,
                     "A price parsed from text and one computed by arithmetic can differ in the last bit, so the cancel lands on a new key. Use integer ticks."),
            concept("Prices of one stock cluster within a few hundred ticks of the touch. Which level structure is usually fastest?",
                    ["An array of levels indexed by (price - base) in ticks, with the best index tracked",
                     "std::map with a custom allocator", "std::unordered_map from price to level, scanned for the best", "A std::list of levels kept sorted"], 0,
                    "Direct indexing is O(1) with contiguous memory. The best price must be tracked separately; an unordered_map can't give you the best without a scan."),
            concept("What does the order-id index in a book usually map to?",
                    ["The order's location: its level and a stable iterator or pointer into that level's queue",
                     "The order's price only", "The order's index in a vector that gets compacted", "The trade history of the order"], 0,
                    "Cancel and modify arrive by id. A stable location lets you unlink the order in O(1) without searching the level."),
            order("Put the lines in order to fill one resting order and print `filled 5 left 3 next 6`.", [
                "long incoming = 8; std::deque<long> level{5, 6};",
                "long fill = std::min(incoming, level.front());",
                "incoming -= fill; level.front() -= fill;",
                "if (level.front() == 0) level.pop_front();",
                "std::cout << \"filled \" << fill << \" left \" << incoming << \" next \" << level.front() << \"\\n\";",
            ], "Take the smaller of the two quantities, reduce both, drop the resting order when it reaches zero, and the next order moves to the front.",
                  expect="filled 5 left 3 next 6"),
            scenario("Your book passes unit tests but disagrees with the exchange's top-of-book after a few hours of replay. What's the most useful next step?",
                     ["Check invariants after every message and diff against a simple reference book to find the first divergent event",
                      "Switch std::map to unordered_map", "Increase the compiler optimisation level", "Ignore it: the exchange feed is probably wrong"], 0,
                     "Find the first message where states differ; invariant checks and a reference model point straight at the bad operation, often a modify or an emptied level."),
            scenario("An interviewer asks: 'Your book uses std::map and std::list. What's slow about it on the hot path even though the big-O is fine?'",
                     ["Every node is a separate heap allocation, so adds allocate and traversals miss the cache",
                      "std::map lookups are O(n)", "std::list can't erase from the middle", "begin() on a map is O(log n)"], 0,
                     "Node-based containers scatter memory and call the allocator. Pools, intrusive lists and flat arrays fix the constant factors."),
        ],
        hook=hook(
            "A mandi where onion sellers stand in lines by asking price. A buyer goes to the cheapest line first, and in each line the seller who arrived earliest sells first. A seller who leaves just steps out: everyone knows exactly where they stand.",
            "Best price first, then oldest; integer ticks; an id index so cancel never searches.",
        ),
    ),
    topic(
        "cpp-ll-networking", "Sockets, epoll and the network path", "mastery", 2, 6, 40,
        covers=[
            "TCP vs UDP for market data and orders: reliability, ordering, head-of-line blocking",
            "Sockets API basics: socket, bind, connect, listen/accept, send/recv, setsockopt",
            "Non-blocking I/O (O_NONBLOCK, EAGAIN) and epoll: level- vs edge-triggered, busy polling",
            "Multicast market data: IGMP joins, sequence numbers, gap detection, A/B feed arbitration, recovery",
            "Nagle's algorithm, delayed ACKs and TCP_NODELAY",
            "Serialisation formats for speed: FIX tag=value vs binary (ITCH/OUCH, SBE), varints, byte order",
        ],
        brief=md("""
            - **Market data** comes over **UDP multicast**: one send reaches every subscriber, and a lost packet doesn't stall newer ones.
            - **Orders** go over **TCP**: reliable and ordered, at the cost of **head-of-line blocking** after a loss.
            - Sockets API: `socket`, `bind`, `connect` or `listen`/`accept`, `send`/`recv`, `setsockopt`.
            - **Non-blocking** calls return `EAGAIN` instead of sleeping. **epoll** reports ready sockets; in **edge-triggered** mode, read until `EAGAIN`. Hot threads often busy-poll `recv`.
            - Feeds carry **sequence numbers**: detect gaps, arbitrate **A/B feeds**, recover from snapshots or retransmission.
            - Set **`TCP_NODELAY`** so **Nagle's algorithm** doesn't hold small orders back.
            - Prefer **fixed-layout binary** formats (ITCH, OUCH, SBE) over text, and handle **byte order** explicitly.
            - **Trap:** reading once per edge-triggered event; leftover bytes wait for the next packet.
        """),
        deep=md("""
            ### TCP or UDP
            | | TCP | UDP |
            |---|---|---|
            | delivery | reliable, ordered byte stream | datagrams, may be lost, duplicated or reordered |
            | a lost packet | retransmitted; later data waits (head-of-line blocking) | gone; later packets arrive on time |
            | one-to-many | one connection per receiver | multicast: the network copies packets |
            | used for | order entry, drop copies, recovery | market data |

            A market-data feed sends the same packets to hundreds of firms. With multicast the exchange sends once and switches replicate packets to every port that joined the group. Stale prices are worthless, so waiting for a retransmission is worse than skipping ahead and repairing the gap separately. Orders are the opposite: a lost or duplicated order is a real financial event, so they go over TCP sessions with the exchange's own sequence numbers on top.

            ### Sockets in brief
            ```cpp
            int fd = socket(AF_INET, SOCK_STREAM | SOCK_NONBLOCK, 0);    // TCP, non-blocking
            int one = 1;
            setsockopt(fd, IPPROTO_TCP, TCP_NODELAY, &one, sizeof one);  // send small writes now
            connect(fd, reinterpret_cast<sockaddr*>(&addr), sizeof addr); // EINPROGRESS: finishes later
            ssize_t n = recv(fd, buf, sizeof buf, 0);
            if (n < 0 && (errno == EAGAIN || errno == EWOULDBLOCK)) { /* nothing yet */ }
            ```
            A server calls `bind`, `listen` and then `accept` for each client. UDP uses `SOCK_DGRAM` with `sendto`/`recvfrom`. Every call is a system call, so on the hot path the number of calls matters as much as what they do; `recvmmsg` reads several datagrams per call.

            Remember that TCP is a **byte stream**: one `recv` can return half a message or two and a half. Frame messages with a length prefix or a fixed size and keep a reassembly buffer per connection.

            ### Non-blocking I/O and epoll
            A blocking `recv` puts the thread to sleep until data arrives, and waking it costs microseconds. A non-blocking socket returns at once. To watch many sockets, **epoll** registers them once and `epoll_wait` returns only the ready ones, so the cost scales with activity, not with the number of sockets (unlike `select` and `poll`).

            - **Level-triggered** (default): `epoll_wait` keeps reporting the socket while unread data remains.
            - **Edge-triggered** (`EPOLLET`): it reports only when new data arrives, so you must drain the socket until `EAGAIN`, or the rest waits for the next packet.

            A pinned hot thread often skips `epoll_wait` entirely and spins on non-blocking `recv` of one or two sockets (or uses kernel bypass, previous topic); epoll fits gateways and tools that juggle many connections.

            ### Multicast market data
            A receiver joins a group with `setsockopt(fd, IPPROTO_IP, IP_ADD_MEMBERSHIP, ...)`, which sends an IGMP join so the network starts forwarding that group. Every packet carries a **sequence number** (Nasdaq's ITCH over MoldUDP64 is the textbook example):

            ```cpp
            std::uint64_t expected = 1;
            for (std::uint64_t s : {1, 2, 3, 6, 7, 7, 8}) {
                if (s < expected) { std::cout << "dup " << s << "\\n"; continue; }   // already seen
                if (s > expected) std::cout << "gap " << expected << "-" << s - 1 << "\\n";
                expected = s + 1;
            }   // gap 4-5, dup 7
            ```

            Exchanges usually publish two identical feeds, **A and B**, on separate paths. The handler takes whichever copy of each sequence number arrives first (**arbitration**) and drops the duplicate. If both lose a packet, it requests the range from a retransmission service or rebuilds from a snapshot, and the strategy stops quoting on that instrument until the book is trustworthy again.

            ### Nagle and delayed ACK
            **Nagle's algorithm** holds back a small segment while earlier data is still unacknowledged, hoping to merge writes. The receiver's **delayed ACK** waits before acknowledging, hoping to piggyback. Together they can stall a small order for tens of milliseconds. `TCP_NODELAY` turns Nagle off; build each message in one buffer and send it with one call, so you don't put many tiny segments on the wire.

            ### Formats built for speed
            **FIX** tag=value text (`35=D|55=INFY|38=100|44=150525|`, with SOH bytes instead of `|` on the wire) is the industry's lingua franca but costs parsing and number conversion. Exchanges' native protocols are **binary with fixed offsets**: ITCH for data, OUCH for orders, and **SBE** (Simple Binary Encoding) from the FIX community. A field is read straight from a known offset, with no parsing loop. Protobuf uses **varints** (7 bits per byte, top bit means "more"), which are compact but must be decoded byte by byte; FlatBuffers and Cap'n Proto avoid decoding by reading in place.

            Read binary fields with `std::memcpy` or explicit shifts, not by casting the buffer to a struct pointer (alignment and strict aliasing). Mind **byte order**: ITCH is big-endian ("network order", `ntohl`), SBE usually little-endian. C++23 adds `std::byteswap`; C++20 has `std::endian` to ask the platform.

            ```cpp
            std::uint8_t in[4] = {0x00, 0x00, 0x27, 0x10};    // big-endian on the wire
            std::uint32_t qty = 0;
            for (auto b : in) qty = (qty << 8) | b;            // 10000
            ```

            Use it when: designing a feed handler or gateway, or answering "why UDP for data and TCP for orders?"
        """),
        interview=[
            card("Why do exchanges send market data over UDP multicast but take orders over TCP?",
                 "Data goes to many receivers and goes stale fast: multicast sends once to all, and a lost packet doesn't block newer ones; gaps are repaired separately. Orders must arrive reliably, in order and once, which TCP plus the exchange's session sequence numbers provide.",
                 twists=["What is head-of-line blocking, and why is it deadly for market data but acceptable for orders?",
                         "A packet is lost on both the A and B feeds. What does your handler do?"]),
            card("What does Nagle's algorithm do and why do trading systems disable it?",
                 "It delays small segments while earlier data is unacknowledged so it can merge them. Combined with delayed ACKs it can hold an order for milliseconds, so order sockets set `TCP_NODELAY` and send each message with one write.",
                 twists=["After setting TCP_NODELAY, why should you still avoid writing an order in three separate `send` calls?"]),
            card("Explain level-triggered vs edge-triggered epoll.",
                 "Level-triggered reports a socket as long as unread data remains. Edge-triggered reports only on new arrivals, so the reader must loop until `recv` returns `EAGAIN`; otherwise leftover data waits for the next packet.",
                 twists=["Your edge-triggered server sometimes 'freezes' until the client sends more. Why?",
                         "Why does edge-triggered mode require non-blocking sockets?"], trap=True),
            card("One `recv` on a TCP socket returned 37 bytes. Your messages are 32 bytes each. What happened?",
                 "Nothing unusual: TCP is a byte stream with no message boundaries. You got one message and 5 bytes of the next; keep a per-connection buffer and frame messages by length or fixed size.",
                 twists=["Can a single `recv` on a UDP socket return half a datagram?"], trap=True),
            card("How do you detect and handle gaps in a multicast feed?",
                 "Track the next expected sequence number. Lower numbers are duplicates (drop them, which also arbitrates A/B feeds); higher numbers mean a gap. Mark the book stale, request the missing range from the retransmission service or rebuild from a snapshot, then resume.",
                 twists=["Why not simply keep processing after a gap?"]),
            card("Why are binary fixed-layout protocols faster than FIX tag=value?",
                 "Fields sit at known offsets in native integer form, so decoding is a few loads with no scanning for delimiters or converting text to numbers. Varint formats sit in between: compact but decoded byte by byte.",
                 twists=["Is it safe to `reinterpret_cast` the receive buffer to a packed message struct?"]),
        ],
        checks=[
            predict("""
                std::uint64_t expected = 1;
                for (std::uint64_t s : {1, 2, 3, 6, 7, 7, 8}) {
                    if (s < expected) { std::cout << "dup " << s << "\\n"; continue; }
                    if (s > expected) std::cout << "gap " << expected << "-" << s - 1 << "\\n";
                    expected = s + 1;
                }
                std::cout << "next " << expected << "\\n";
                """, ["gap 4-5\ndup 7\nnext 9", "gap 4-6\ndup 7\nnext 9", "gap 4-5\nnext 9", "gap 3-6\ndup 7\nnext 8"], 0,
                    "After 3 the handler expects 4 but sees 6: packets 4 and 5 are missing. The second 7 is lower than the expected 8, so it's a duplicate."),
            predict("""
                std::uint32_t v = 0x01020304;
                std::uint8_t wire[4];
                for (int i = 0; i < 4; ++i) wire[i] = std::uint8_t(v >> (24 - 8 * i));
                for (auto b : wire) std::cout << int(b) << " ";
                std::cout << "\\n";
                """, ["1 2 3 4", "4 3 2 1", "16909060 0 0 0", "0 0 0 1"], 0,
                    "Shifting the high byte out first writes big-endian (network order) regardless of the machine's own byte order."),
            predict("""
                std::vector<std::uint8_t> out;
                std::uint64_t v = 300;
                while (v >= 0x80) { out.push_back(std::uint8_t((v & 0x7F) | 0x80)); v >>= 7; }
                out.push_back(std::uint8_t(v));
                for (auto b : out) std::cout << int(b) << " ";
                std::cout << "\\n";
                """, ["172 2", "44 2", "2 172", "300"], 0,
                    "A varint stores 7 bits per byte, low bits first, with the top bit set when more bytes follow: 300 = 2*128 + 44, so 44|128 = 172, then 2."),
            predict("""
                std::string_view msg = "35=D|55=INFY|38=100|44=150525|";
                std::map<int, std::string_view> f;
                while (!msg.empty()) {
                    auto bar = msg.find('|');
                    auto field = msg.substr(0, bar);
                    auto eq = field.find('=');
                    int tag = 0;
                    std::from_chars(field.data(), field.data() + eq, tag);
                    f[tag] = field.substr(eq + 1);
                    msg.remove_prefix(bar + 1);
                }
                std::cout << f[35] << " " << f[55] << " " << f[38] << " @ " << f[44] << "\\n";
                """, ["D INFY 100 @ 150525", "35 55 38 @ 44", "D INFY 100 @ 1505.25", "INFY D 100 @ 150525"], 0,
                    "Each `tag=value` field is split at `=`; tag 35 is the message type (D = new order), 55 the symbol, 38 the quantity, 44 the price, here sent as integer ticks."),
            fill("Fill in the shift so the big-endian bytes decode to `100000`.", """
                std::uint8_t wire[4] = {0x00, 0x01, 0x86, 0xA0};
                std::uint32_t v = 0;
                for (auto b : wire) v = (v << ____) | b;
                std::cout << v << "\\n";
                """, ["8", "4", "16"], 0,
                 "Each byte is 8 bits, so shift left by 8 before adding the next byte: 0x000186A0 = 100000.",
                 expect="100000"),
            review("An AI wrote this edge-triggered epoll reader. What's the bug?", """
                ev.events = EPOLLIN | EPOLLET;
                epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);   // fd is non-blocking
                for (;;) {
                    int n = epoll_wait(ep, events, 64, -1);
                    for (int i = 0; i < n; ++i) {
                        ssize_t got = recv(events[i].data.fd, buf, sizeof buf, 0);
                        if (got > 0) handle(buf, got);
                    }
                }
                """, ["Line 6: with EPOLLET it must loop until recv returns EAGAIN, or leftover data waits for the next packet",
                      "Line 4: a timeout of -1 makes epoll_wait return immediately",
                      "Line 2: non-blocking sockets can't be added to epoll",
                      "Nothing is wrong"], 0,
                     "Edge-triggered epoll only signals new arrivals. If more than one buffer's worth is waiting, the rest stays unread until something new arrives."),
            review("An AI wrote this order gateway. Orders sometimes leave tens of milliseconds late. Why?", """
                int fd = socket(AF_INET, SOCK_STREAM, 0);
                connect(fd, (sockaddr*)&exch, sizeof exch);
                void send_order(const NewOrder& o) {
                    send(fd, &o.header, sizeof o.header, 0);
                    send(fd, &o.body, sizeof o.body, 0);
                }
                """, ["Lines 1, 4-5: no TCP_NODELAY, so Nagle holds the second small write until the first is acknowledged",
                      "Line 2: connect must be called after send",
                      "Line 1: orders must use UDP",
                      "Nothing is wrong"], 0,
                     "Two small writes with Nagle on is the classic stall, made worse by delayed ACKs. Set TCP_NODELAY and send the whole message in one call."),
            scenario("Your multicast handler sees sequence 1041 right after 1037 on feed A, and feed B hasn't delivered 1038-1040 either. What should happen?",
                     ["Mark the book stale, stop quoting that instrument, and recover 1038-1040 from retransmission or a snapshot",
                      "Carry on from 1041; missing packets don't matter", "Close the socket and reconnect over TCP", "Wait for feed A to resend them automatically"], 0,
                     "UDP feeds never resend on their own. Trading on a book that missed updates is trading on wrong prices, so recover first."),
            concept("Why is UDP multicast preferred for market data?",
                    ["One send reaches every subscriber, and a lost packet doesn't delay newer ones",
                     "UDP guarantees delivery faster than TCP", "Multicast encrypts the data", "UDP packets are always delivered in order"], 0,
                    "Multicast replicates in the network and avoids head-of-line blocking. Reliability is added with sequence numbers, A/B feeds and recovery services."),
            concept("A single `recv` on a TCP socket returned 1.5 messages. What should the code do?",
                    ["Keep the extra bytes in a per-connection buffer and complete the message on the next recv",
                     "Drop the partial message: TCP corrupted it", "Switch to a bigger buffer so it never happens", "Call recv again with MSG_TRUNC"], 0,
                    "TCP has no message boundaries. Framing (length prefix or fixed size) and a reassembly buffer are always needed."),
            concept("Why read a binary message field with `std::memcpy` instead of `*reinterpret_cast<const std::uint32_t*>(buf + 7)`?",
                    ["The cast breaks alignment and strict-aliasing rules (undefined behaviour); memcpy compiles to the same single load",
                     "memcpy converts big-endian to little-endian automatically", "reinterpret_cast is slower than memcpy", "The cast doesn't compile"], 0,
                    "Offset 7 is misaligned for a 4-byte integer and the buffer isn't a uint32_t object. Compilers turn a small memcpy into one move instruction. memcpy doesn't swap bytes."),
            order("Put the edge-triggered epoll loop in order.", [
                "int ep = epoll_create1(0);",
                "epoll_ctl(ep, EPOLL_CTL_ADD, fd, &ev);    // ev.events = EPOLLIN | EPOLLET",
                "int n = epoll_wait(ep, events, 64, -1);",
                "for (int i = 0; i < n; ++i)",
                "    while (recv(events[i].data.fd, buf, sizeof buf, 0) > 0) handle(buf);",
            ], "Create the epoll instance, register the socket, wait for readiness, then for each ready socket drain it until recv stops returning data."),
        ],
        hook=hook(
            "Cricket scores on a stadium screen versus a registered post. The screen (UDP multicast) shows everyone the latest ball at once; if you blinked, you check the scorecard later. A registered post (TCP) must arrive, in order, signed for, even if it takes longer.",
            "Data: multicast, sequence numbers, recover gaps. Orders: TCP, NODELAY, one write. Binary formats, explicit byte order.",
        ),
    ),
]


MEDIA = {
    "cpp-ll-queues": [
        diagram(
            "An SPSC ring buffer with capacity 8",
            "head and tail count up forever; the slot is counter & 7. The producer writes slot tail & 7 and then publishes tail with release. "
            "The consumer reads slot head & 7 and then publishes head with release. Each counter sits on its own cache line.",
            [
                box("prod", "producer thread", 0, 0, "only writer of tail", "name"),
                box("tail", "tail = 13", 1, 0, "alignas(64)", "accent"),
                box("cons", "consumer thread", 4, 0, "only writer of head", "name"),
                box("head", "head = 10", 3, 0, "alignas(64)", "accent"),
                box("s2", "slot 2: msg 10", 1, 2, "next to read", "object"),
                box("s3", "slot 3: msg 11", 2, 2, "filled", "object"),
                box("s4", "slot 4: msg 12", 3, 2, "filled", "object"),
                box("s5", "slot 5: free", 2, 3, "13 & 7 = 5, next write", "muted"),
                box("lvl", "tail - head = 3", 0, 3, "items in the ring", "plain"),
            ],
            [
                arrow("prod", "tail", "store release"), arrow("tail", "s5", "writes here", True),
                arrow("cons", "head", "store release"), arrow("head", "s2", "reads here", True),
                arrow("s2", "s3"), arrow("s3", "s4"),
            ],
        ),
    ],
    "cpp-ll-systems": [
        diagram(
            "Kernel path vs kernel bypass",
            "Top row: the normal path, with an interrupt, the kernel's protocol stack, a socket buffer and a recv system call that copies the data out. "
            "Bottom row: with kernel bypass the NIC's rings are mapped into user space and a pinned thread polls them directly.",
            [
                box("nic", "NIC", 0, 1, "packet arrives", "object"),
                box("irq", "interrupt", 1, 0, "wakes the kernel", "muted"),
                box("stack", "kernel TCP/IP", 2, 0, "driver + stack", "muted"),
                box("sockbuf", "socket buffer", 3, 0, "waits for recv", "muted"),
                box("app1", "your thread", 4, 0, "recv(): syscall + copy", "name"),
                box("ring", "rings in user space", 2, 2, "DPDK, ef_vi, Onload", "accent"),
                box("app2", "pinned thread", 4, 2, "busy-polls the ring", "name"),
            ],
            [
                arrow("nic", "irq"), arrow("irq", "stack"), arrow("stack", "sockbuf"), arrow("sockbuf", "app1", "copy"),
                arrow("nic", "ring", "DMA"), arrow("ring", "app2", "poll, no syscall"),
            ],
        ),
    ],
    "cpp-ll-orderbook": [
        diagram(
            "A limit order book",
            "Asks sorted low to high, bids high to low, so each side's best price is at the front. Each price level is a FIFO queue. "
            "The id index points straight at an order, so cancel never searches.",
            [
                box("a2", "ask 10050", 0, 0, "qty 2", "muted"),
                box("a1", "ask 10025 (best)", 0, 1, "queue: id7 4, id9 6", "object"),
                box("b1", "bid 10000 (best)", 0, 2, "queue: id3 7, id5 1", "object"),
                box("b2", "bid 9975", 0, 3, "qty 1", "muted"),
                box("spread", "spread = 25 ticks", 1, 1, "best ask - best bid", "accent"),
                box("o3", "order id3", 2, 2, "oldest at best bid", "name"),
                box("o5", "order id5", 3, 2, "next in line", "name"),
                box("idx", "id -> location", 3, 3, "hash index", "plain"),
            ],
            [
                arrow("a2", "a1"), arrow("b1", "b2"), arrow("a1", "spread", None, True), arrow("b1", "spread", None, True),
                arrow("b1", "o3"), arrow("o3", "o5", "FIFO"), arrow("idx", "o5", "cancel O(1)"),
            ],
        ),
    ],
}

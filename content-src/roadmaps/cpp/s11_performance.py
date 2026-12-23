from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 11,
    "id": "cpp-perf",
    "title": "Performance engineering",
    "goal": "Make C++ fast for real: caches, allocation, profiling and measurement.",
}

TOPICS = [
    # ------------------------------------------------------------------ caches
    topic(
        "cpp-perf-cache", "CPU caches and data-oriented design", "interview", 3, 5, 32,
        covers=[
            "cache lines, spatial and temporal locality, hardware prefetching",
            "the memory hierarchy and rough latencies (L1, L2, L3, RAM)",
            "arrays of structs (AoS) vs structs of arrays (SoA), hot/cold splitting",
            "why linked lists are slow: pointer chasing",
            "branch prediction, mispredictions and branchless code",
            "measuring cache and branch misses with perf",
            "big-O vs constant factors",
        ],
        brief=md(r"""
            - Memory moves in **cache lines** (64 bytes on most x86). Touch one byte and you load the whole line.
            - Rough load cost: L1 ~1 ns, L2 ~4 ns, L3 ~10-20 ns, RAM ~80-100 ns, which is hundreds of instructions.
            - **Spatial locality** (use neighbours) and **temporal locality** (reuse soon) keep data in cache. The **prefetcher** fetches ahead when you walk memory in a straight line.
            - **AoS** (`vector<Order>`) is fine when you use every field; **SoA** (one vector per field) wins when a loop reads one field of many objects.
            - A **linked list** makes every step a dependent load to a random address: no prefetch, a likely miss per node.
            - A **mispredicted branch** wastes about 15-20 cycles. Random data hurts; sorted data is cheap.
            - Measure with `perf stat -e cache-misses,branch-misses ./app`.
            - **Trap:** "same big-O means same speed." An O(n) scan of a vector often beats O(log n) on a `std::map` for small n.
        """),
        deep=md(r"""
            ### Why memory, not arithmetic, is usually the bottleneck
            A modern core can retire several instructions per cycle, but a load that misses every cache waits on DRAM for roughly 80-100 ns, which is a few hundred cycles. So CPUs keep small, fast copies of recently used memory:

            | level | typical size | rough latency |
            |---|---|---|
            | L1 data | 32-64 KB per core | ~4 cycles (~1 ns) |
            | L2 | 0.5-2 MB per core | ~12-15 cycles |
            | L3 | tens of MB, shared | ~40-60 cycles |
            | DRAM | GBs | ~80-100 ns |

            The numbers vary by chip; the ratios are what to remember. Data moves between levels in **cache lines**, 64 bytes on mainstream x86. Reading `a[0]` of an `int` array brings `a[0]` to `a[15]` along with it. That is **spatial locality**. Reusing data while it is still cached is **temporal locality**. The **hardware prefetcher** watches your access pattern and pulls lines in before you ask, but only for simple patterns: sequential or a fixed stride.

            ### Layout decides speed
            A 2D grid stored row-major (`a[r * cols + c]`) should be walked row by row. Swapping the loops makes each step jump `cols * sizeof(T)` bytes, so every access may land on a new line:

            ```cpp
            for (int r = 0; r < rows; ++r)          // fast: consecutive addresses
                for (int c = 0; c < cols; ++c) sum += a[r * cols + c];
            for (int c = 0; c < cols; ++c)          // slow on big grids: stride = cols
                for (int r = 0; r < rows; ++r) sum += a[r * cols + c];
            ```

            Both give the same sum; on a large grid the second can be several times slower.

            ### AoS vs SoA
            ```cpp
            struct Order { long id; double price; int qty; char side; char note[40]; };
            std::vector<Order> book;               // AoS: one line holds ~1 order

            struct Orders {                        // SoA
                std::vector<long> id;
                std::vector<double> price;
                std::vector<int> qty;
            };
            ```

            Summing prices over AoS drags `id`, `qty` and the 40-byte note through the cache for every 8 bytes you need. With SoA, each 64-byte line holds 8 prices, and the loop is also easy for the compiler to vectorise. The middle ground is **hot/cold splitting**: keep fields read in the hot loop together and move rarely used ones (notes, timestamps for audit) to a side table. Game engines (entity-component systems) and columnar databases are built on this idea.

            ### Why linked lists are slow
            Each `std::list` node is a separate heap allocation, scattered in memory, with two 8-byte pointers of overhead. Walking it is **pointer chasing**: you can't load node k+1 until node k arrives, so misses happen one after another and the prefetcher can't help. A well-known demonstration by Bjarne Stroustrup showed `std::vector` beating `std::list` even for "insert in the middle", because finding the position (a linear walk) dominated and the vector walk was far faster. Lists still win when you hold iterators and splice or erase without searching.

            ### Branch prediction
            The CPU guesses which way each branch goes and runs ahead. A wrong guess flushes the pipeline, roughly 15-20 cycles. A branch on random data is wrong about half the time; on sorted data the same branch is almost free. When a branch is unpredictable, make it **branchless**:

            ```cpp
            int count = 0;
            for (int x : marks) count += (x >= 40);     // bool converts to 0 or 1, no jump
            int lo = std::min(a, b);                     // usually compiled to cmov
            ```

            Compilers often do this themselves (conditional moves, masks, vector compares). Branchless code always does both sides' work, so it loses when the branch was predictable anyway. Measure.

            ### Measure it
            ```text
            perf stat -e cycles,instructions,cache-misses,branch-misses ./app
            ```

            Low instructions per cycle (IPC well below 1) with many cache misses means you're memory-bound; many branch misses point at unpredictable branches. `perf record` then `perf report` shows which functions are responsible; `valgrind --tool=cachegrind` simulates caches when you can't use hardware counters.

            ### Big-O vs constant factors
            Big-O tells you how cost grows; it hides the constant. For a few dozen elements, a linear scan of a contiguous array often beats a hash lookup (hashing, a likely miss) and a tree walk (several dependent misses). A sorted `std::vector` with `std::lower_bound` usually beats `std::map` for read-heavy data. For large n, the better big-O wins eventually; the crossover is found by measuring, not guessing.

            Use it when: a hot loop touches many objects. Lay data out the way the loop reads it.
        """),
        interview=[
            card("What is a cache line and why does it matter for performance?",
                 "The unit of transfer between memory and cache, 64 bytes on most x86 CPUs. Reading one byte loads the whole line, so code that uses neighbouring data gets the rest nearly free, and code that touches one field per object wastes most of every line.",
                 twists=["Two loops do the same additions; one is 5x slower on a 4000x4000 grid. What differs?",
                         "Why can adding an unused 48-byte field to a struct slow a loop that never reads it?"]),
            card("Why is iterating a std::list so much slower than a std::vector of the same size?",
                 "Vector elements are contiguous, so the prefetcher streams them in and each line serves many elements. List nodes are separate allocations scattered in memory; each step is a dependent load to an unknown address, so you pay a cache miss per node and can't overlap them.",
                 twists=["Is insertion in the middle faster with a list if you first have to find the position?",
                         "When does a list genuinely beat a vector?"], trap=True),
            card("Explain arrays of structs vs structs of arrays.",
                 "AoS stores whole objects side by side; SoA stores one array per field. If a hot loop reads one or two fields of many objects, SoA packs exactly those fields into each cache line and vectorises easily. If you use the whole object each time, AoS is fine or better.",
                 twists=["You only sometimes read a 200-byte `description` field. What layout change helps without full SoA?"]),
            card("What is a branch misprediction and how do you avoid one?",
                 "The CPU speculatively runs down the guessed side of a branch; a wrong guess discards that work, costing roughly 15-20 cycles. Avoid them by making data predictable (sort, partition), or by computing the result without a jump (arithmetic on booleans, `std::min`, conditional moves).",
                 twists=["Why can the same loop run several times faster after you sort its input?",
                         "When is branchless code slower than the branchy version?"]),
            card("Is an O(log n) structure always faster than an O(n) scan?",
                 "No. Big-O hides constants. For small n a contiguous scan avoids cache misses and branches and is often faster than a tree or hash lookup. Crossovers depend on the hardware and data, so measure.",
                 twists=["Why might `std::flat_map` (C++23) beat `std::map` for a read-heavy config table?"], trap=True),
        ],
        checks=[
            predict(r"""
                std::vector<int> g{1, 2, 3, 4, 5, 6};   // 2 rows x 3 columns, row-major
                const int rows = 2, cols = 3;
                for (int c = 0; c < cols; ++c)
                    for (int r = 0; r < rows; ++r) std::cout << g[r * cols + c];
                std::cout << "\n";
                """, ["142536", "123456", "135246", "654321"], 0,
                    "The outer loop is columns, so it reads 1 then 4 (one row down, 3 slots later), then 2, 5, 3, 6. In memory each step jumps by `cols`: on a big grid that stride is what wrecks the cache."),
            predict(r"""
                int a = 7, b = 3;
                int m = b ^ ((a ^ b) & -(a < b));
                std::cout << m << "\n";
                """, ["3", "7", "0", "-4"], 0,
                    "`a < b` is false, so `-(0)` is 0, the mask clears `a ^ b`, and `b ^ 0` is `b`: the minimum, 3. If it were true the mask would be all ones and `b ^ a ^ b` gives `a`."),
            predict(r"""
                std::vector<int> marks{35, 72, 40, 18, 90};
                int passed = 0;
                for (int x : marks) passed += (x >= 40);
                std::cout << passed << "\n";
                """, ["3", "2", "4", "Error: CompileError"], 0,
                    "`x >= 40` is a bool that converts to 1 or 0, so the loop adds without a branch. 72, 40 and 90 pass."),
            concept("A loop reads only the `price` field of a million `Order` objects, each 64 bytes, from a `std::vector<Order>`. Roughly how much of each loaded cache line is useful?",
                    ["About 8 of 64 bytes", "All 64 bytes", "None: prices are kept in registers", "It depends only on the CPU clock speed"], 0,
                    "Each 64-byte order fills one line and the loop uses its 8-byte double. Moving prices into their own array makes every byte loaded useful."),
            concept("Why can't the hardware prefetcher help much when walking a linked list?",
                    ["The next address is only known after the current node arrives", "Linked lists are stored on the stack", "Prefetching only works for `char` data", "The compiler disables prefetching for pointers"], 0,
                    "Prefetchers predict simple patterns like sequential or fixed-stride access. A list's next address is in the node itself, so each load depends on the previous one."),
            concept("Which statement about branchless code is true?",
                    ["It helps unpredictable branches but can be slower when the branch is predictable", "It is always faster than an if", "It makes code immune to cache misses", "Compilers never produce it themselves"], 0,
                    "A predicted branch is almost free; branchless code computes both outcomes every time. Compilers already emit conditional moves where they judge it worthwhile."),
            review("An AI wrote this to total a 4096 x 4096 matrix. What's the performance problem?", r"""
                double total(const std::vector<std::vector<double>>& m) {
                    double s = 0;
                    for (std::size_t c = 0; c < m[0].size(); ++c)
                        for (std::size_t r = 0; r < m.size(); ++r)
                            s += m[r][c];
                    return s;
                }
                """, ["Lines 3-5: it walks down columns, so each access hits a different row's buffer and a new cache line",
                      "Line 2: `double` should be `float` to be correct", "Line 5: `+=` on doubles is undefined behaviour", "Nothing is wrong"], 0,
                   "Each row is a separate heap buffer. Swapping the loops (rows outside) makes the inner loop walk one contiguous row; a single flat vector is better still."),
            review("An AI wrote this particle type for a game loop that only updates positions. What would you change first?", r"""
                struct Particle {
                    bool alive;
                    double x;
                    bool visible;
                    double y;
                    std::string debugName;
                };
                std::vector<Particle> ps;   // the hot loop does ps[i].x += vx; ps[i].y += vy;
                """, ["Move cold data (debugName, flags) out and group x and y together, or use one array per field",
                      "Make `x` and `y` `long double` for speed", "Replace the vector with a std::list", "Nothing is wrong"], 0,
                   "The loop reads 16 bytes per particle but drags padding, flags and a whole std::string object through the cache. Interleaving bools with doubles also adds padding on typical 64-bit ABIs."),
            scenario("Your cricket-stats service checks if a player id is in a set of about 20 ids, millions of times a second. `std::unordered_set` profiles as the hot spot. What's a sensible first experiment?",
                     ["Try a small sorted or unsorted std::vector scanned linearly, and measure", "Switch to std::set because O(log n) is smaller", "Add more hash buckets until it's fast", "Rewrite it in assembly"], 0,
                     "For about 20 ints, a linear scan of one or two cache lines often beats hashing. Big-O doesn't decide at this size; a benchmark does."),
            scenario("`perf stat` on your log parser shows IPC of 0.4 and very many cache misses, but few branch misses. Where should you look?",
                     ["Data layout and access patterns: the code is waiting on memory", "Branch-heavy code that needs to be branchless", "The compiler flags, since -O2 never uses caches", "Nothing: IPC 0.4 is ideal"], 0,
                     "Low IPC with many cache misses means the core is stalled on loads. Make access sequential, shrink the data, or split hot and cold fields."),
            fill("Fill in the blank so the code reads the element at row 1, column 1 of a row-major grid and prints `40`.", r"""
                const int ROWS = 2, COLS = 3;
                std::vector<int> a{0, 10, 20, 30, 40, 50};
                int r = 1, c = 1;
                std::cout << a[____] << "\n";
                """, ["r * COLS + c", "c * ROWS + r", "r + c", "r * c"], 0,
                 "Row-major means each row is COLS consecutive slots, so row 1 starts at index 3 and column 1 is index 4.", expect="40"),
            order("Put the lines in order: store prices as their own array (SoA) and print their total, `600`.", [
                "struct Orders { std::vector<long> id; std::vector<int> price; };",
                "Orders book{{1, 2, 3}, {100, 200, 300}};",
                "int total = 0;",
                "for (int p : book.price) total += p;",
                "std::cout << total << '\\n';",
            ], "Declare the SoA type, fill it, then the hot loop touches only the contiguous price array.", expect="600"),
        ],
        hook=hook(
            "A kirana shopkeeper keeps the fast-selling items on the counter, the rest on shelves, and spare stock in the godown across the road. A good shop layout puts what you need together on the counter; a bad one sends him across the road for every packet.",
            "Speed is mostly where your data lives: keep what the loop needs together and walk it in a line.",
        ),
        docs="https://en.cppreference.com/w/cpp/thread/hardware_destructive_interference_size",
    ),
    # ------------------------------------------------------------------ allocation
    topic(
        "cpp-perf-alloc", "Allocation costs, pools and arenas", "mastery", 2, 5, 34,
        covers=[
            "why malloc/new is slow and unpredictable on the hot path",
            "object pools (free lists) and arenas (bump allocators)",
            "std::pmr: memory_resource, monotonic_buffer_resource, pool resources, polymorphic_allocator",
            "small buffer optimisation (SSO in std::string, small vectors, std::inplace_vector in C++26)",
            "reserve and reuse: clear() keeps capacity, scratch buffers",
            "fragmentation: internal vs external, and alternative allocators",
        ],
        brief=md(r"""
            - `new`/`malloc` serves any size from any thread. Usually tens of ns, but sometimes it locks, calls the OS or page-faults: latency is **unpredictable**.
            - **Object pool:** preallocate N same-sized slots and keep a free list. Acquire and release are a few instructions.
            - **Arena (bump allocator):** move a pointer forward per allocation; free everything at once at the end of a request or frame.
            - **`std::pmr`** (C++17): containers take a `memory_resource*` at runtime, e.g. `monotonic_buffer_resource` over a stack buffer.
            - **SSO:** short `std::string`s live inside the object (about 15 chars in libstdc++ and MSVC, 22 in libc++). Not guaranteed by the standard.
            - **Reserve and reuse:** `reserve` once; `clear()` keeps capacity, so a reused buffer stops allocating.
            - **Fragmentation:** free memory split into holes too small to use; long-running servers grow even with constant live data.
            - **Trap:** copying a `pmr::vector` does not copy its arena: the copy uses the default resource (plain `new`/`delete`).
        """),
        deep=md(r"""
            ### What a heap allocation really costs
            `new T` calls `operator new`, which usually calls `malloc`. A general-purpose allocator must handle any size from any thread and return memory to the system sometimes. Modern ones (glibc with its per-thread cache, jemalloc, tcmalloc, mimalloc) make the common case quick, roughly 20-50 ns. The problems are the rare cases:

            - the per-thread cache is empty, so it takes a lock or refills from a shared arena;
            - the heap must grow, so it makes a system call, and the first touch of each new page is a **page fault**;
            - `free` merges neighbouring blocks or returns memory to the OS.

            Those cost microseconds, and you can't predict when. For throughput code that averages out; for a trading engine or a game frame it shows up as **tail latency** (p99, p99.9). Fresh memory may also be cold in cache, and every allocation adds bookkeeping bytes. The rule on a hot path: **allocate at startup, not per event**.

            ### Object pools
            When you create and destroy many objects of one type (orders, packets, bullets), keep them in a preallocated block and hand out slots from a free list:

            ```cpp
            class SlotPool {
                std::vector<Order> slots_;
                std::vector<int> free_;            // indices of unused slots
            public:
                explicit SlotPool(int n) : slots_(n) {
                    for (int i = n - 1; i >= 0; --i) free_.push_back(i);
                }
                Order* acquire() { int i = free_.back(); free_.pop_back(); return &slots_[i]; }
                void release(Order* o) { free_.push_back(int(o - slots_.data())); }
            };
            ```

            Acquire and release are a pop and a push. LIFO reuse hands back the slot freed most recently, which is probably still in cache. Real pools also decide what happens when they run dry (grow in chunks, or reject) and often thread the free list through the unused slots themselves so it costs no extra memory.

            ### Arenas
            An **arena** (bump or monotonic allocator) owns one big buffer and an offset. Allocating rounds the offset up to the alignment and moves it forward; individual frees do nothing; the whole arena is reset at once. That fits work with a clear lifetime: one HTTP request, one game frame, one compiler pass, one parsed JSON document.

            ```cpp
            std::size_t start = (off + align - 1) & ~(align - 1);   // align must be a power of two
            off = start + bytes;
            ```

            The catch: memory freed early isn't reused until the reset, so an arena behind a long-lived container that grows and shrinks just keeps growing.

            ### std::pmr
            C++17's `<memory_resource>` makes this standard. A `std::pmr::memory_resource` is an abstract class with `allocate`, `deallocate` and `is_equal`. `std::pmr::polymorphic_allocator<T>` holds a pointer to one, and `std::pmr::vector<T>`, `pmr::string`, `pmr::unordered_map` and friends use it. Because the resource is chosen at runtime, every `pmr::vector<int>` is the same type whatever memory it uses.

            ```cpp
            std::array<std::byte, 4096> buf;                       // on the stack
            std::pmr::monotonic_buffer_resource arena(buf.data(), buf.size());
            std::pmr::vector<std::pmr::string> names(&arena);       // the inner strings use the arena too
            names.emplace_back("Rohit");
            ```

            | resource | behaviour |
            |---|---|
            | `monotonic_buffer_resource` | bump allocator; frees all on destruction or `release()`; asks its upstream when full |
            | `unsynchronized_pool_resource` | pools per block size, single thread |
            | `synchronized_pool_resource` | same, thread-safe |
            | `new_delete_resource()` | plain `new`/`delete` |
            | `null_memory_resource()` | throws `std::bad_alloc`: use as upstream to prove nothing hits the heap |

            Gotchas: the resource must outlive every container using it; a copy-constructed `pmr` container gets the **default** resource, not the source's; and the virtual call per allocation is cheap next to `malloc`, but not free.

            ### Small buffer optimisation
            Many types keep small payloads inside the object to skip the heap. `std::string` stores short strings inline: up to 15 chars in libstdc++ and MSVC, 22 in libc++. That is an implementation detail, not a promise. `std::function` keeps small callables inline in most libraries. For containers, `boost::small_vector`, `absl::InlinedVector` and `llvm::SmallVector` hold the first N elements inline, and C++26 adds `std::inplace_vector<T, N>` with fixed capacity and no heap at all. One surprise: moving a short string copies its bytes, since there is no heap pointer to steal.

            ### Reserve and reuse
            ```cpp
            std::string line;
            std::vector<Trade> batch;
            batch.reserve(512);
            while (read_batch(batch)) {   // fills batch
                process(batch);
                batch.clear();            // size 0, capacity kept: no new allocation next time
            }
            ```

            `reserve` turns about log2(n) reallocations into one. `clear()` keeps capacity; `shrink_to_fit()` is only a request. A `thread_local` scratch buffer reused across calls is a common trick for formatting and parsing.

            ### Fragmentation
            **Internal** fragmentation is waste inside a block (a 33-byte request rounded to a 48-byte size class). **External** fragmentation is free memory split into scattered holes, so a large request can't be met even though enough bytes are free in total. In long-running servers this appears as resident memory creeping up with constant live data. Fixes: fewer, larger, longer-lived allocations; pools per size; per-request arenas; or switching allocator (jemalloc, tcmalloc, mimalloc) and measuring.

            Use it when: profiling shows allocation on a hot path, or latency spikes line up with allocation. Otherwise the default allocator is fine.
        """),
        interview=[
            card("Why avoid heap allocation on a latency-critical path?",
                 "The fast path is quick, but occasionally the allocator takes a lock, grows the heap with a system call, or page-faults on new memory, costing microseconds at unpredictable times. That hurts tail latency, so hot paths preallocate and reuse.",
                 twists=["Your median latency is 3 us but p99.9 is 80 us, and the spikes line up with order bursts. What's your first suspect?",
                         "Is `std::make_shared` one allocation or two, and why does it matter here?"]),
            card("What is an arena allocator, and when is it a bad fit?",
                 "A buffer plus an offset: each allocation bumps the offset, individual frees are no-ops, and everything is released at once. Great for request- or frame-scoped data; bad for long-lived structures with churn, because freed memory isn't reused until the reset.",
                 twists=["A queue that pushes and pops forever uses a `monotonic_buffer_resource`. What happens to memory?"], trap=True),
            card("What problem does std::pmr solve compared to classic allocators?",
                 "A classic allocator is a template parameter, so `vector<int, A>` and `vector<int, B>` are different types and the choice is fixed at compile time. `pmr` containers hold a `memory_resource*`, so the memory source is chosen at runtime and all `pmr::vector<int>`s share one type.",
                 twists=["What resource does a copy of a `pmr::vector` use?",
                         "How would you prove a function makes no heap allocations at all?"]),
            card("What is the small string optimisation?",
                 "`std::string` stores short strings in a buffer inside the object instead of on the heap: up to 15 chars in libstdc++ and MSVC, 22 in libc++. Creating and copying short strings then never allocates. The standard doesn't require it.",
                 twists=["Why is moving a short `std::string` not cheaper than copying it?",
                         "A struct holds a `std::string`. Why does `sizeof` stay the same however long the string is?"]),
            card("Your service's memory keeps growing for days though live data is constant, and there's no leak. What could it be?",
                 "Heap fragmentation: freed blocks are scattered, so the allocator can't reuse them for new sizes or return pages to the OS. Reduce churn, pool same-sized objects, use per-request arenas, or try jemalloc/tcmalloc/mimalloc and measure resident memory.",
                 twists=["Which is internal fragmentation and which is external: a 33-byte request using a 48-byte block, or 1 GB free in small holes?"]),
        ],
        checks=[
            predict(r"""
                std::vector<int> v;
                v.reserve(100);
                for (int i = 0; i < 10; ++i) v.push_back(i);
                v.clear();
                std::cout << v.size() << " " << (v.capacity() >= 100) << "\n";
                """, ["0 1", "0 0", "10 1", "0 100"], 0,
                    "`clear()` destroys the elements but keeps the buffer, so a vector reused in a loop doesn't allocate again."),
            predict(r"""
                #include <bits/stdc++.h>
                struct Counting : std::pmr::memory_resource {
                    int calls = 0;
                    void* do_allocate(std::size_t bytes, std::size_t align) override {
                        ++calls;
                        return std::pmr::new_delete_resource()->allocate(bytes, align);
                    }
                    void do_deallocate(void* p, std::size_t bytes, std::size_t align) override {
                        std::pmr::new_delete_resource()->deallocate(p, bytes, align);
                    }
                    bool do_is_equal(const std::pmr::memory_resource& o) const noexcept override { return this == &o; }
                };
                int main() {
                    Counting c;
                    std::pmr::vector<int> v(&c);
                    v.reserve(1000);
                    for (int i = 0; i < 1000; ++i) v.push_back(i);
                    std::cout << c.calls << "\n";
                }
                """, ["1", "1000", "10", "11"], 0,
                    "`reserve(1000)` allocates once and the pushes fit in that buffer. A counting resource like this is a handy way to prove what a piece of code allocates."),
            predict(r"""
                std::array<std::byte, 64> buf;
                std::pmr::monotonic_buffer_resource pool(buf.data(), buf.size(), std::pmr::null_memory_resource());
                std::pmr::vector<int> v(&pool);
                try {
                    for (int i = 0; i < 100; ++i) v.push_back(i);
                    std::cout << "fit\n";
                } catch (const std::bad_alloc&) {
                    std::cout << "out of arena\n";
                }
                """, ["out of arena", "fit", "Error: std::bad_alloc", "Error: CompileError"], 0,
                    "100 ints need 400 bytes, more than the 64-byte buffer. With `null_memory_resource()` as upstream, the arena throws `bad_alloc` instead of falling back to the heap, which the code catches."),
            predict(r"""
                #include <bits/stdc++.h>
                class SlotPool {
                    std::vector<int> free_;
                public:
                    explicit SlotPool(int n) { for (int i = n - 1; i >= 0; --i) free_.push_back(i); }
                    int acquire() { int s = free_.back(); free_.pop_back(); return s; }
                    void release(int s) { free_.push_back(s); }
                };
                int main() {
                    SlotPool pool(4);
                    int a = pool.acquire(), b = pool.acquire(), c = pool.acquire();
                    pool.release(b);
                    int d = pool.acquire();
                    std::cout << a << b << c << d << "\n";
                }
                """, ["0121", "0123", "0120", "0122"], 0,
                    "The free list is a stack: slots 0, 1, 2 go out, slot 1 comes back on top, and the next acquire reuses it. LIFO reuse hands out memory that is probably still in cache."),
            predict(r"""
                std::array<std::byte, 256> buf;
                std::pmr::monotonic_buffer_resource arena(buf.data(), buf.size());
                std::pmr::vector<int> a(&arena);
                a.push_back(1);
                std::pmr::vector<int> b = a;
                std::cout << (b.get_allocator().resource() == &arena) << " "
                          << (b.get_allocator().resource() == std::pmr::get_default_resource()) << "\n";
                """, ["0 1", "1 0", "1 1", "0 0"], 0,
                    "`polymorphic_allocator` is not copied on container copy construction: the copy gets the default resource. Pass the resource explicitly, `std::pmr::vector<int> b(a, &arena);`, to keep it in the arena."),
            concept("Which statement about `std::pmr::monotonic_buffer_resource` is true?",
                    ["deallocate does nothing; memory comes back only on release() or destruction",
                     "It reuses freed blocks like a pool", "It is thread-safe by default", "It never asks its upstream for memory"], 0,
                    "It's a bump allocator. That makes it very fast but a poor fit for containers that keep freeing and allocating."),
            concept("Which is guaranteed by the C++ standard?",
                    ["None of these: SSO, its size and std::function's inline buffer are implementation details",
                     "std::string holds 15 chars without allocating", "std::function never allocates for lambdas",
                     "std::vector<T>::shrink_to_fit always frees spare capacity"], 0,
                    "SSO capacity differs (15 in libstdc++ and MSVC, 22 in libc++), `std::function` may allocate for large callables, and `shrink_to_fit` is a non-binding request."),
            review("An AI wrote this for a market-data handler that runs millions of times a second. What's the main performance problem?", r"""
                void on_tick(const Tick& t) {
                    auto msg = std::make_unique<Update>();
                    msg->symbol = std::string(t.symbol) + "." + t.exchange;
                    msg->price = t.price;
                    queue.push(std::move(msg));
                }
                """, ["Lines 2-3: a heap allocation per tick plus possible string allocations: use a preallocated pool and fixed-size symbol buffers",
                      "Line 4: copying a double is slow", "Line 5: std::move makes a copy", "Nothing is wrong"], 0,
                   "Every tick allocates an `Update` and may allocate for the concatenated string once it exceeds the SSO buffer. On a hot path that adds unpredictable allocator latency."),
            review("An AI wrote this helper. What's the bug?", r"""
                std::pmr::vector<int> make_ids() {
                    std::array<std::byte, 1024> buf;
                    std::pmr::monotonic_buffer_resource arena(buf.data(), buf.size());
                    std::pmr::vector<int> ids(&arena);
                    for (int i = 0; i < 10; ++i) ids.push_back(i);
                    return ids;
                }
                """, ["The returned vector still points at `arena` and `buf`, which die when the function returns",
                      "Line 4: pmr vectors can't take a pointer", "Line 5: push_back on a pmr vector always throws", "Nothing is wrong"], 0,
                   "Moving a container moves its allocator with it, so the caller gets a vector whose memory and resource are dead: use-after-return. The resource must outlive the container."),
            scenario("Your IRCTC-style booking service shows p99.9 latency spikes during Tatkal rush. A profile shows `malloc` and page faults inside request handling. What's the best first fix?",
                     ["Preallocate per-request arenas or pools at startup and reuse them", "Add more threads so allocations overlap",
                      "Switch to -O3", "Call shrink_to_fit after every request"], 0,
                     "The spikes come from allocator slow paths and first-touch page faults. Allocating up front and reusing memory removes them from the request path."),
            fill("Fill in the blank so this bump allocator rounds the offset up to the alignment and prints `0 8 16`.", r"""
                #include <bits/stdc++.h>
                struct Arena {
                    std::size_t off = 0;
                    std::size_t take(std::size_t n, std::size_t a) {
                        std::size_t start = ____;
                        off = start + n;
                        return start;
                    }
                };
                int main() {
                    Arena ar;
                    std::size_t p = ar.take(1, 1);
                    std::size_t q = ar.take(8, 8);
                    std::size_t r = ar.take(4, 4);
                    std::cout << p << " " << q << " " << r << "\n";
                }
                """, ["(off + a - 1) & ~(a - 1)", "off & ~(a - 1)", "(off + a) & ~(a - 1)", "off"], 0,
                 "Adding `a - 1` then clearing the low bits rounds up to a multiple of a power-of-two alignment. Rounding down would overlap the previous allocation.", expect="0 8 16"),
            order("Put the lines in order: keep a vector of marks in a stack buffer through std::pmr and print their total, `245`.", [
                "std::array<std::byte, 256> buf;",
                "std::pmr::monotonic_buffer_resource arena(buf.data(), buf.size());",
                "std::pmr::vector<int> marks(&arena);",
                "for (int m : {70, 85, 90}) marks.push_back(m);",
                "std::cout << std::accumulate(marks.begin(), marks.end(), 0) << '\\n';",
            ], "Buffer first, then the resource over it, then the container that uses the resource. Destruction runs in reverse, so the vector dies before its arena.", expect="245"),
        ],
        hook=hook(
            "A dhaba at lunch rush doesn't buy a new plate for every customer. It keeps a stack of clean plates by the counter and washes the whole pile after the rush.",
            "Get memory once, before the rush; hand it out and take it back cheaply; clean up all at once.",
        ),
        docs="https://en.cppreference.com/w/cpp/memory/memory_resource",
    ),
    # ------------------------------------------------------------------ tools
    topic(
        "cpp-perf-tools", "Profiling, benchmarking and sanitizers", "interview", 3, 5, 34,
        covers=[
            "profilers: perf, gprof, VTune (and flame graphs)",
            "Google Benchmark, DoNotOptimize and ClobberMemory",
            "optimisation flags: -O2 vs -O3, -march=native, LTO, NDEBUG",
            "AddressSanitizer, UBSan, ThreadSanitizer (and what can't be combined)",
            "micro-benchmark pitfalls: dead code, constant folding, warm caches, noise, median vs mean",
            "reading assembly on Compiler Explorer",
        ],
        brief=md(r"""
            - **Profile before optimising.** `perf record -g ./app` then `perf report` shows where time goes; **gprof** (`-pg`) is older and coarse; Intel **VTune** explains *why* (cache, branch, port stalls).
            - **Google Benchmark** runs your code enough times to time it; `benchmark::DoNotOptimize(x)` stops the compiler deleting work whose result you never use.
            - `-O2` is the usual release level; `-O3` inlines and vectorises harder but isn't always faster. `-march=native` uses your CPU's instructions, so the binary may crash on older CPUs. `-flto` optimises across files.
            - Sanitizers: `-fsanitize=address` (out-of-bounds, use-after-free), `undefined` (UB like signed overflow), `thread` (data races). ASan and TSan can't be combined.
            - Benchmark pitfalls: dead code, constants folded at compile time, warm caches, CPU frequency changes. Repeat and report the **median**.
            - **Compiler Explorer** (godbolt.org) shows the assembly your code becomes.
            - **Trap:** timing a debug (`-O0`) build, or a loop whose result is unused, measures nothing real.
        """),
        deep=md(r"""
            ### Profilers: find the hot spot first
            Programmers guess hot spots badly. A **sampling profiler** interrupts the program thousands of times a second and records where it was; functions that show up often are where time goes.

            ```text
            g++ -O2 -g -fno-omit-frame-pointer app.cpp -o app
            perf record -g ./app        # sample with call stacks
            perf report                 # hottest functions first
            perf stat -e cycles,instructions,cache-misses,branch-misses ./app
            ```

            Profile an optimised build with debug info (`-g` doesn't slow the code). Frame pointers make call stacks reliable. Brendan Gregg's **flame graphs** turn `perf` stacks into a picture where width is time.

            | tool | how it works | good for |
            |---|---|---|
            | `perf` (Linux) | sampling + hardware counters | first look at any Linux program |
            | gprof | compiler instrumentation (`-pg`) | old single-threaded code; misses shared libraries |
            | Intel VTune | sampling + microarchitecture analysis | why a loop stalls: memory, branches, ports |
            | Valgrind callgrind/cachegrind | simulation, 20-50x slower | exact counts when hardware counters aren't available |

            Tracy (frame profiler for games), AMD uProf and Apple Instruments fill the same roles elsewhere.

            ### Google Benchmark
            ```cpp
            static void BM_SumMarks(benchmark::State& state) {
                std::vector<int> marks(state.range(0), 50);     // setup: not timed
                for (auto _ : state) {
                    int s = std::accumulate(marks.begin(), marks.end(), 0);
                    benchmark::DoNotOptimize(s);                  // the result "escapes"
                }
            }
            BENCHMARK(BM_SumMarks)->Range(1 << 10, 1 << 20);
            BENCHMARK_MAIN();
            ```

            The library chooses the iteration count, reports time per iteration, and with `--benchmark_repetitions=10` prints mean, median and standard deviation. `DoNotOptimize(v)` forces `v` to be computed as if something read it; `benchmark::ClobberMemory()` forces pending writes to memory. Without them, a compiler at `-O2` can see that `s` is unused and delete the whole loop, giving a "0.3 ns" result. Quick Bench (quick-bench.com) runs Google Benchmark in the browser for quick comparisons.

            ### Flags that change speed
            - `-O0`: for debugging only; never time it.
            - `-O2`: the normal release level. GCC 12+ also does cheap auto-vectorisation here.
            - `-O3`: more inlining, unrolling and vectorisation. Bigger code; sometimes slower. Measure.
            - `-Ofast`: `-O3` plus `-ffast-math`; breaks strict IEEE floating point.
            - `-march=native`: uses every instruction your build machine has (AVX2, AVX-512). A binary built that way can die with an illegal-instruction signal on an older CPU; to ship, target a level such as `-march=x86-64-v3`.
            - `-flto`: link-time optimisation, inlining across `.cpp` files.
            - `-DNDEBUG`: turns `assert` off. CMake's `Release` uses `-O3 -DNDEBUG` with GCC.

            ### Sanitizers: let the compiler catch bugs
            | flag | catches | cost |
            |---|---|---|
            | `-fsanitize=address` | out-of-bounds, use-after-free, double free, leaks | ~2x time, ~3x memory |
            | `-fsanitize=undefined` | signed overflow, bad shifts, null deref, misaligned access | small |
            | `-fsanitize=thread` | data races | ~5-15x time, 5-10x memory |
            | `-fsanitize=memory` (Clang) | reads of uninitialised memory | ~3x |

            Build with `-g -O1 -fno-omit-frame-pointer` for readable reports. ASan and UBSan combine well; TSan can't be combined with ASan or MSan, so CI runs separate jobs. A sanitizer only finds bugs on paths your tests run, so pair it with good tests or fuzzing (libFuzzer, AFL++).

            ### Micro-benchmark pitfalls
            - **Dead code:** the result isn't used, so the work disappears.
            - **Constant folding:** inputs known at compile time get computed by the compiler. Read inputs at runtime or pass them through `DoNotOptimize`.
            - **Warm vs cold:** a 4 KB array timed a million times lives in L1; the real program may miss to RAM every time.
            - **Predictable input:** the branch predictor learns a fixed pattern; real data may be random.
            - **Noise:** turbo boost, thermal throttling, other processes. Pin to a core (`taskset`), repeat, and compare medians. One outlier wrecks a mean.
            - **Wrong thing timed:** setup or printing inside the timed loop, `-O0` builds, or comparing runs from different machines.
            - **Clock:** use `std::chrono::steady_clock`; `system_clock` can jump when the time is adjusted.

            ### Reading assembly on Compiler Explorer
            Matt Godbolt's Compiler Explorer shows the assembly for any compiler and flag set, with each source line colour-matched. Quick things to look for:

            - a `call` to your helper means it wasn't inlined;
            - `ymm`/`zmm` registers and instructions like `vpaddd` mean the loop was vectorised (AVX2/AVX-512); `xmm` with `addss` is scalar float;
            - `cmov` instead of a jump means a branchless select;
            - a whole loop missing means the compiler proved it useless.

            Use it when: you need to know where time goes (profile), whether a change helps (benchmark), or whether code is correct (sanitizers). In that order of suspicion.
        """),
        interview=[
            card("How would you find why a C++ service got 30% slower after a release?",
                 "Reproduce with a realistic load, then compare profiles of both versions: `perf record -g` and `perf report` (or a flame graph diff) to find which functions grew, and `perf stat` counters to see if it's cache misses, branches or just more instructions. Then benchmark the suspect code in isolation.",
                 twists=["Why profile an -O2 build with -g rather than a debug build?",
                         "The profile is flat: no function above 3%. What does that suggest?"]),
            card("Your benchmark says a function takes 0.3 ns per call. What went wrong?",
                 "Almost certainly the compiler removed or hoisted the work, because the result was unused or the input was a compile-time constant. Feed inputs at runtime and pass the result to `benchmark::DoNotOptimize`.",
                 twists=["What does `benchmark::ClobberMemory()` add on top of `DoNotOptimize`?"], trap=True),
            card("What do AddressSanitizer, UBSan and ThreadSanitizer each find?",
                 "ASan: memory errors such as out-of-bounds access, use-after-free, double free and leaks. UBSan: undefined behaviour such as signed overflow, invalid shifts and null dereference. TSan: data races between threads. ASan and TSan can't be in the same build.",
                 twists=["A test passes locally but crashes once a week in production. Which sanitizer do you try first and why?",
                         "Can a sanitizer prove your program has no memory bugs?"]),
            card("Is -O3 always faster than -O2?",
                 "No. `-O3` inlines, unrolls and vectorises more aggressively, which can grow code past the instruction cache and slow it down. Many projects ship `-O2`; pick by benchmarking your workload.",
                 twists=["What's the risk of shipping a binary built with `-march=native`?"], trap=True),
            card("Why report the median of benchmark runs rather than the mean?",
                 "Timings have a long right tail: interrupts, page faults and frequency changes add occasional big outliers. One outlier drags the mean far up, while the median shows the typical run. Report spread too.",
                 twists=["Samples are 101, 99, 100, 102, 950 ns. What are the median and the integer mean?"]),
            card("What would you look for in Compiler Explorer to check a loop was vectorised?",
                 "Packed SIMD instructions on wide registers, like `vpaddd ymm0, ...` or `vaddps`, and a loop stepping by 8 or 16 elements, usually with a scalar tail loop for leftovers.",
                 twists=["The assembly has `call std::sqrt` inside the loop. What does that tell you?"]),
        ],
        checks=[
            predict(r"""
                std::vector<long> ns{101, 99, 100, 102, 950};
                long mean = std::accumulate(ns.begin(), ns.end(), 0L) / long(ns.size());
                std::sort(ns.begin(), ns.end());
                std::cout << ns[ns.size() / 2] << " " << mean << "\n";
                """, ["101 270", "100 270", "101 101", "100 1352"], 0,
                    "Sorted: 99, 100, 101, 102, 950, so the median is 101. The sum is 1352, and 1352 / 5 is 270 in integer division. One slow run nearly triples the mean."),
            predict(r"""
                auto t = std::chrono::microseconds(2999);
                std::cout << std::chrono::duration_cast<std::chrono::milliseconds>(t).count() << "\n";
                """, ["2", "3", "2999", "2.999"], 0,
                    "`duration_cast` truncates toward zero, so 2999 us becomes 2 ms. Keep benchmark timings in ns or use `std::chrono::round` when you convert."),
            predict(r"""
                std::cout << std::boolalpha << std::chrono::steady_clock::is_steady << "\n";
                """, ["true", "false", "1", "Error: CompileError"], 0,
                    "The standard requires `steady_clock` to be monotonic, so it never jumps back. That's why timing code uses it rather than `system_clock`."),
            concept("You want one CI job that catches both use-after-free and data races. What's the problem?",
                    ["ASan and TSan can't be enabled in the same build; run two jobs", "UBSan catches both, so one flag is enough",
                     "Sanitizers only work at -O0", "Nothing: -fsanitize=address,thread works fine"], 0,
                    "AddressSanitizer and ThreadSanitizer use incompatible memory layouts. ASan pairs well with UBSan; TSan needs its own build."),
            concept("Which statement about `-march=native` is true?",
                    ["It lets the compiler use every instruction set of the build machine, so the binary may not run on older CPUs",
                     "It makes the binary portable to every x86-64 CPU", "It only changes instruction scheduling, never the instructions",
                     "It turns on -ffast-math"], 0,
                    "On a machine with AVX-512, the binary may contain AVX-512 instructions and crash on a CPU without them. `-mtune` changes scheduling only."),
            concept("Which tool would best tell you *why* a hot loop is slow (cache misses, branch mispredictions, port pressure) rather than only *where* time goes?",
                    ["Intel VTune or perf with hardware counters", "gprof", "AddressSanitizer", "-DNDEBUG"], 0,
                    "gprof gives a function-level time breakdown. VTune and `perf stat`/`perf record -e` read CPU counters that explain stalls."),
            review("An AI wrote this micro-benchmark. Why is the number it prints meaningless?", r"""
                auto t0 = std::chrono::steady_clock::now();
                for (int i = 0; i < 1'000'000; ++i) {
                    int s = 0;
                    for (int k = 0; k < 100; ++k) s += k * k;
                }
                auto t1 = std::chrono::steady_clock::now();
                std::cout << (t1 - t0).count() << " ticks\n";
                """, ["Lines 3-4: `s` is never used and depends only on constants, so -O2 can delete the loops entirely",
                      "Line 1: steady_clock is not allowed for timing", "Line 2: the digit separator `'` doesn't compile", "Nothing is wrong"], 0,
                   "The compiler sees that the work has no observable effect and removes it. Use runtime inputs and keep the result alive, for example with `benchmark::DoNotOptimize(s)`."),
            review("An AI wrote this Google Benchmark to time sorting exam results. What's wrong?", r"""
                static void BM_SortResults(benchmark::State& state) {
                    for (auto _ : state) {
                        std::vector<int> marks = load_marks_from_disk("results.csv");
                        std::sort(marks.begin(), marks.end());
                        benchmark::DoNotOptimize(marks.data());
                    }
                }
                BENCHMARK(BM_SortResults);
                """, ["Line 3: file reading runs inside the timed loop, so it measures disk I/O more than sorting",
                      "Line 5: DoNotOptimize can't take a pointer", "Line 8: BENCHMARK needs a template argument", "Nothing is wrong"], 0,
                   "Load once before the loop, then copy the data each iteration (with `state.PauseTiming()` or by including a cheap copy you account for). Otherwise disk time swamps the sort."),
            scenario("A UPI payments backend crashes about once a week in production with a corrupted heap. Tests pass. What do you do first?",
                     ["Build the test suite and a load-replay with -fsanitize=address,undefined and run it", "Switch to -O0 in production",
                      "Add try/catch around main", "Increase the stack size"], 0,
                     "Heap corruption usually comes from out-of-bounds writes or use-after-free. ASan reports the exact bad access and where the memory was freed; UBSan catches undefined behaviour in the same run."),
            scenario("Two engineers benchmark the same change: one sees 12% faster, the other 4% slower. Both ran it once on their laptops. What's the best next step?",
                     ["Run repeated benchmarks on one quiet, pinned machine and compare medians and spread", "Average the two results: 4% faster",
                      "Trust the faster result", "Switch to -O3 and rerun once"], 0,
                     "Single runs on different laptops mix in turbo, thermal and background noise. Repeat on one controlled machine and look at the distribution."),
            fill("For these 100 latency samples, fill in the index of the 99th percentile (nearest rank) so it prints `p99 = 99`.", r"""
                std::vector<int> lat(100);
                std::iota(lat.begin(), lat.end(), 1);   // 1..100 microseconds
                std::sort(lat.begin(), lat.end());
                std::size_t idx = ____;
                std::cout << "p99 = " << lat[idx] << "\n";
                """, ["lat.size() * 99 / 100 - 1", "lat.size() * 99 / 100", "99 / 100 * lat.size()", "lat.size() / 2"], 0,
                 "The 99th value by rank sits at index 98. `99 / 100` is 0 in integer division, so multiply first.", expect="p99 = 99"),
            order("Put the lines of this Google Benchmark in order: setup outside the timed loop, result kept alive inside it.", [
                "static void BM_SumMarks(benchmark::State& state) {",
                "    std::vector<int> marks(state.range(0), 50);",
                "    for (auto _ : state) {",
                "        int s = std::accumulate(marks.begin(), marks.end(), 0);",
                "        benchmark::DoNotOptimize(s);",
                "    }  // end of the timed loop",
                "}",
                "BENCHMARK(BM_SumMarks)->Arg(1 << 10);",
            ], "Only the body of `for (auto _ : state)` is timed, so the vector is built before it. `DoNotOptimize(s)` comes after `s` exists and stops the sum being deleted."),
        ],
        hook=hook(
            "A doctor doesn't operate because a patient says it hurts somewhere. They take an X-ray first, then operate, then check the result with a second scan.",
            "Profile to find it, benchmark to prove the fix, sanitize to prove it's correct.",
        ),
        docs="https://github.com/google/benchmark/blob/main/docs/user_guide.md",
    ),
    # ------------------------------------------------------------------ simd
    topic(
        "cpp-perf-simd", "SIMD and auto-vectorisation", "mastery", 2, 5, 34,
        covers=[
            "what SIMD does: lanes, SSE/AVX2/AVX-512/NEON register widths",
            "helping the compiler vectorise: contiguous data, no aliasing, no loop-carried dependencies, float reductions",
            "checking vectorisation with -fopt-info-vec and -Rpass",
            "intrinsics overview (<immintrin.h>, naming, runtime dispatch)",
            "alignment for SIMD: alignas, aligned vs unaligned loads",
            "std::experimental::simd today, std::simd in C++26",
            "when SIMD pays off and when it doesn't",
        ],
        brief=md(r"""
            - **SIMD** = one instruction works on several values (**lanes**) at once. A 256-bit AVX2 register holds 8 `float`s or 8 `int`s; SSE and ARM NEON hold 4; AVX-512 holds 16.
            - The compiler **auto-vectorises** simple loops: contiguous arrays, a known trip count, no dependency between iterations, no calls it can't inline.
            - Blockers: possible **aliasing** between pointers, `a[i] += a[i-1]` style dependencies, and **float reductions** (reordering a sum changes the result, so it needs `-ffast-math` or an explicit `omp simd reduction`).
            - Check with `-fopt-info-vec-missed` (GCC) or `-Rpass-missed=loop-vectorize` (Clang).
            - **Intrinsics** (`_mm256_add_ps`) give full control but tie code to one CPU family.
            - Aligned loads (`_mm256_load_ps`) need 32-byte alignment; use `alignas(32)` or unaligned loads.
            - `std::experimental::simd` ships in libstdc++; `std::simd` is in C++26.
            - **Trap:** SIMD speeds up compute-bound loops. A loop waiting on RAM barely gets faster.
        """),
        deep=md(r"""
            ### What SIMD does
            A scalar add handles one pair of numbers. A **SIMD** add handles a whole register of them in the same time:

            ```text
            scalar:  a0+b0                      (1 result per instruction)
            AVX2:    a0..a7 + b0..b7            (8 float results per instruction)
            ```

            | instruction set | register width | 32-bit lanes |
            |---|---|---|
            | SSE2 (every x86-64) | 128 bits | 4 |
            | AVX / AVX2 | 256 bits | 8 |
            | AVX-512 | 512 bits | 16 |
            | ARM NEON | 128 bits | 4 |
            | ARM SVE | 128-2048 bits, chosen by the chip | varies |

            Image filters, audio, matrix maths, ML inference, checksums and fast parsers live on this. simdjson parses JSON at gigabytes per second by classifying 32 or 64 bytes per instruction.

            ### Auto-vectorisation
            You rarely write SIMD by hand. Clang vectorises at `-O2`; GCC vectorises fully at `-O3` and does a cheaper version at `-O2` since GCC 12. Add `-march=` to allow wider instructions. A loop vectorises well when:

            - it walks **contiguous** memory with stride 1 (SoA layouts help);
            - the trip count is known when the loop starts (no `break` on data);
            - iteration i doesn't need the result of iteration i-1;
            - the body has no calls the compiler can't inline, and simple `if`s it can turn into masks and blends.

            ```cpp
            void add(float* __restrict out, const float* __restrict a, const float* __restrict b, int n) {
                for (int i = 0; i < n; ++i) out[i] = a[i] + b[i];   // vectorises cleanly
            }
            ```

            **Aliasing.** Without `__restrict` (a GCC/Clang/MSVC extension; `restrict` is C only), `out` might overlap `a` or `b`. The compiler then adds a runtime overlap check with a scalar fallback, or gives up. Sometimes overlap really happens:

            ```cpp
            void scale(int* out, const int* k, int n) { for (int i = 0; i < n; ++i) out[i] *= *k; }
            int a[3] = {2, 3, 4};
            scale(a, &a[1], 3);   // a becomes 6 9 36: *k changes mid-loop
            ```

            Copying `*k` into a local before the loop tells the compiler (and the reader) it's constant.

            **Loop-carried dependencies.** `p[i] += p[i-1]` (a prefix sum) can't be split into independent lanes directly; it needs a different algorithm.

            **Float reductions.** `for (float x : v) s += x;` adds in a fixed order. Vectorising keeps 8 partial sums and adds them at the end, which changes rounding. Since IEEE addition isn't associative (`(1e20 + 1) - 1e20` is 0 but `(1e20 - 1e20) + 1` is 1), the compiler won't reorder unless allowed: `-ffast-math`, `-fassociative-math`, or `#pragma omp simd reduction(+:s)` with `-fopenmp-simd`. Integer sums have no such issue.

            Ask the compiler what happened: GCC `-fopt-info-vec-optimized` / `-fopt-info-vec-missed`, Clang `-Rpass=loop-vectorize` / `-Rpass-missed=loop-vectorize`. Or look for `ymm` registers on Compiler Explorer.

            ### Intrinsics
            Intrinsics are functions that map one-to-one onto SIMD instructions:

            ```cpp
            #include <immintrin.h>
            __m256 x = _mm256_loadu_ps(a + i);   // load 8 floats, any alignment
            __m256 y = _mm256_loadu_ps(b + i);
            _mm256_storeu_ps(out + i, _mm256_add_ps(x, y));
            ```

            Names read as `_mm256_<operation>_<type>`: `ps` packed single float, `pd` packed double, `epi32` packed 32-bit ints. You handle the leftover elements (a **scalar tail**) yourself. Code using AVX2 crashes on a CPU without it, so shipped software uses **runtime dispatch**: check `__builtin_cpu_supports("avx2")`, or let GCC/Clang build several versions with `[[gnu::target_clones("avx2", "default")]]`. ARM has its own set (`<arm_neon.h>`, `vaddq_f32`). Portable wrappers such as Google Highway, xsimd and Eigen hide the differences.

            ### Alignment
            `_mm256_load_ps` requires a 32-byte-aligned address and faults otherwise; `_mm256_loadu_ps` accepts any address. On recent CPUs unaligned loads are nearly as fast unless they cross a cache line. Get alignment with `alignas(32)` on a type or array, `std::aligned_alloc`, or C++17 aligned `new` for over-aligned types. `alignas` also rounds `sizeof` up: a 36-byte `alignas(32)` struct takes 64 bytes.

            ### std::simd
            The Parallelism TS v2 type is available today in GCC's library:

            ```cpp
            #include <experimental/simd>
            namespace stdx = std::experimental;
            alignas(16) int a[4] = {1, 2, 3, 4}, b[4] = {10, 20, 30, 40};
            stdx::fixed_size_simd<int, 4> x(a, stdx::element_aligned), y(b, stdx::element_aligned);
            auto z = x + y;                      // 11 22 33 44
            std::cout << stdx::reduce(z);        // 110
            ```

            A standardised `std::simd` in `<simd>` was voted into C++26, so portable SIMD without intrinsics is coming to every compiler.

            ### When it pays off
            SIMD helps most when the loop is **compute-bound** over large arrays of plain numbers. It helps little when:

            - the loop is **memory-bound**: the core already computes faster than RAM delivers, so wider math just waits;
            - n is tiny, so setup and the scalar tail dominate;
            - the code is branchy, chases pointers, or needs gathers from random addresses;
            - older Intel server chips lower their clock under heavy AVX-512 use, which can slow surrounding scalar code.

            Use it when: a profiled hot loop does the same arithmetic on many numbers. Help the compiler first; reach for intrinsics only after measuring.
        """),
        interview=[
            card("What is SIMD and how many floats does an AVX2 instruction process?",
                 "Single Instruction, Multiple Data: one instruction operates on every lane of a wide register. AVX2 registers are 256 bits, so 8 floats (or 4 doubles) per instruction; SSE and NEON are 128 bits (4 floats); AVX-512 is 16 floats.",
                 twists=["Why might a loop over `double` gain half the speed-up of the same loop over `float`?"]),
            card("Why might the compiler refuse to vectorise `void f(float* a, float* b, int n) { for (...) a[i] += b[i]; }`?",
                 "`a` and `b` might overlap, so writing `a[i]` could change a later `b[j]`. The compiler must either prove they don't alias, add a runtime overlap check, or stay scalar. `__restrict` or a clearer API removes the doubt.",
                 twists=["What happens if you mark pointers `__restrict` and the caller passes overlapping arrays?"]),
            card("Why doesn't GCC vectorise a simple float sum at -O3 by default?",
                 "Vectorising keeps several partial sums and combines them at the end, which changes the order of additions. Floating-point addition isn't associative, so results could differ. The compiler needs permission: `-ffast-math`/`-fassociative-math` or an OpenMP `simd reduction` pragma.",
                 twists=["Would the same loop over `int` vectorise? Why?",
                         "Give two doubles where `(a + b) - a` is not `b`."], trap=True),
            card("When would you write intrinsics instead of relying on the compiler?",
                 "When the hot loop doesn't auto-vectorise well (shuffles, table lookups, byte-level parsing, horizontal operations) and profiling shows it matters. You then own portability: scalar tails, runtime dispatch for different CPUs, and an ARM version.",
                 twists=["Your binary uses AVX2 intrinsics and crashes on a customer's older server. How should it have been built?"]),
            card("Will SIMD make a memory-bandwidth-bound loop much faster?",
                 "Usually not. If the loop already waits on RAM, doing the arithmetic 8 lanes at a time just waits faster. Gains come from compute-bound loops on cache-resident or streamed data; reducing bytes moved (smaller types, SoA) helps memory-bound loops more.",
                 twists=["A loop adds two 1 GB float arrays. Roughly what limits it, the ALU or memory?"], trap=True),
        ],
        checks=[
            predict(r"""
                #include <bits/stdc++.h>
                void scale(int* out, const int* k, int n) {
                    for (int i = 0; i < n; ++i) out[i] *= *k;
                }
                int main() {
                    int a[3] = {2, 3, 4};
                    scale(a, &a[1], 3);
                    std::cout << a[0] << " " << a[1] << " " << a[2] << "\n";
                }
                """, ["6 9 36", "6 9 12", "4 6 8", "6 3 4"], 0,
                    "`k` points into `out`. After `out[1]` becomes 9, `*k` is 9, so `out[2]` is 36. This possible aliasing is exactly why the compiler must reload `*k` or check for overlap before vectorising."),
            predict(r"""
                double big = 1e20;
                std::cout << (big + 1) - big << " " << (big - big) + 1 << "\n";
                """, ["0 1", "1 1", "0 0", "1 0"], 0,
                    "A double has about 16 significant digits, so `1e20 + 1` rounds back to `1e20`. The same numbers in a different order give a different answer, which is why the compiler won't reorder a float sum to vectorise it without permission."),
            predict(r"""
                struct alignas(32) Lane9 { float v[9]; };
                std::cout << alignof(Lane9) << " " << sizeof(Lane9) << "\n";
                """, ["32 64", "32 36", "4 36", "32 32"], 0,
                    "`alignas(32)` sets the alignment, and `sizeof` is rounded up to a multiple of it so arrays of the type stay aligned: 36 bytes become 64."),
            predict(r"""
                std::vector<int> p{1, 2, 3, 4};
                for (std::size_t i = 1; i < p.size(); ++i) p[i] += p[i - 1];
                std::cout << p[0] << " " << p[1] << " " << p[2] << " " << p[3] << "\n";
                """, ["1 3 6 10", "1 3 5 7", "1 2 3 4", "3 5 7 4"], 0,
                    "Each step uses the value just written: a loop-carried dependency. Adding all lanes at once would give `1 3 5 7`, so this loop can't be naively vectorised."),
            predict(r"""
                #include <experimental/simd>
                #include <iostream>
                namespace stdx = std::experimental;
                int main() {
                    alignas(16) int a[4] = {1, 2, 3, 4};
                    alignas(16) int b[4] = {10, 20, 30, 40};
                    stdx::fixed_size_simd<int, 4> x(a, stdx::element_aligned);
                    stdx::fixed_size_simd<int, 4> y(b, stdx::element_aligned);
                    auto z = x + y;
                    std::cout << z[0] << " " << z[3] << " " << stdx::reduce(z) << "\n";
                }
                """, ["11 44 110", "11 44 100", "1 4 10", "11 22 110"], 0,
                    "`x + y` adds lane by lane (11, 22, 33, 44) and `reduce` sums the lanes: 110. The same code compiles to SSE, AVX or NEON depending on the target."),
            concept("Which loop is the compiler LEAST likely to auto-vectorise?",
                    ["while (node) { sum += node->val; node = node->next; }",
                     "for (int i = 0; i < n; ++i) c[i] = a[i] * b[i];",
                     "for (int i = 0; i < n; ++i) m[i] = a[i] > 0 ? a[i] : 0;",
                     "for (int i = 0; i < n; ++i) total += ids[i];   // int"], 0,
                    "A linked-list walk has an unknown trip count and each address depends on the last load. The others are contiguous, independent and simple; the conditional becomes a mask or max."),
            review("An AI wrote this AVX2 sum for a sensor feed. What's the bug?", r"""
                float sum8(const std::vector<float>& v) {      // v.size() is a multiple of 8
                    __m256 acc = _mm256_setzero_ps();
                    for (std::size_t i = 0; i < v.size(); i += 8)
                        acc = _mm256_add_ps(acc, _mm256_load_ps(v.data() + i));
                    alignas(32) float lanes[8];
                    _mm256_store_ps(lanes, acc);
                    return lanes[0] + lanes[1] + lanes[2] + lanes[3] + lanes[4] + lanes[5] + lanes[6] + lanes[7];
                }
                """, ["Line 4: `_mm256_load_ps` needs 32-byte alignment, but vector data is only guaranteed the default (16 bytes on x86-64)",
                      "Line 2: the accumulator must start at 1", "Line 6: storing to a local array is undefined behaviour", "Nothing is wrong"], 0,
                   "The default allocator aligns to `__STDCPP_DEFAULT_NEW_ALIGNMENT__`, usually 16, so the aligned load may fault. Use `_mm256_loadu_ps` or an aligned allocator."),
            review("An AI says this loop will be vectorised by GCC at -O3. Why isn't it?", r"""
                float total(const float* x, int n) {
                    float s = 0.0f;
                    for (int i = 0; i < n; ++i) s += x[i];
                    return s;
                }
                """, ["Line 3: vectorising would reorder float additions, which GCC won't do without -ffast-math or a simd reduction pragma",
                      "Line 2: `0.0f` must be `0.0`", "Line 3: the loop has an unknown trip count", "Nothing is wrong: it vectorises at -O3"], 0,
                   "Float addition isn't associative, so splitting into partial sums could change the result. Integer sums or explicit permission (`-fassociative-math`, `#pragma omp simd reduction(+:s)`) remove the obstacle."),
            scenario("Your photo-filter loop over 4K frames isn't vectorised. `-fopt-info-vec-missed` says the pointers may alias. The input and output buffers never overlap. What do you do?",
                     ["Mark the pointer parameters `__restrict` (or copy invariants to locals) and recheck the report", "Switch the pixels to std::list",
                      "Add -O0 so the compiler stops guessing", "Wrap the loop in try/catch"], 0,
                     "Telling the compiler the buffers don't overlap removes the runtime check or the scalar fallback. Only promise it if it's true: overlapping `__restrict` pointers are undefined behaviour."),
            scenario("You ship a video app to millions of laptops of unknown age, and an AVX2 path makes your encoder 3x faster. How should you build it?",
                     ["Keep a baseline build and choose the AVX2 version at runtime (`target_clones` or a CPU-feature check)", "Build everything with -march=native on your dev box",
                      "Only support AVX-512 machines", "Drop the AVX2 path"], 0,
                     "Runtime dispatch gives the fast path where it exists and a safe fallback elsewhere. `-march=native` would crash on older CPUs."),
            fill("Fill in the scalar tail so leftovers after the 4-wide chunks are added and it prints `55`.", r"""
                std::vector<int> a{1, 2, 3, 4, 5, 6, 7, 8, 9, 10};
                std::size_t n = a.size(), i = 0;
                int lane[4] = {0, 0, 0, 0};
                for (; i + 4 <= n; i += 4)
                    for (int l = 0; l < 4; ++l) lane[l] += a[i + l];
                int total = lane[0] + lane[1] + lane[2] + lane[3];
                for (; ____; ++i) total += a[i];
                std::cout << total << "\n";
                """, ["i < n", "i + 4 <= n", "i < n - 1", "i < 4"], 0,
                 "The chunked loop stops at i = 8, leaving 9 and 10. The tail loop must run until `i < n`; vector code always needs this leftover step.", expect="55"),
            order("Put the lines in order: a loop the compiler can vectorise (contiguous arrays, independent iterations) that prints `2000`.", [
                "std::vector<float> price{100, 200, 300, 400};",
                "std::vector<float> qty(price.size(), 2);",
                "std::vector<float> value(qty.size());",
                "for (std::size_t i = 0; i < value.size(); ++i) value[i] = price[i] * qty[i];",
                "std::cout << std::accumulate(value.begin(), value.end(), 0.0f) << '\\n';",
            ], "Each vector is sized from the one before it. The multiply loop has no dependency between iterations, so it maps straight onto SIMD lanes.", expect="2000"),
        ],
        hook=hook(
            "A school teacher can mark one answer sheet at a time, or lay eight sheets side by side and tick question 1 on all eight with one sweep of the pen.",
            "One instruction, many lanes: keep data side by side and iterations independent.",
        ),
        docs="https://en.cppreference.com/w/cpp/experimental/simd",
    ),
    # ------------------------------------------------------------------ inlining
    topic(
        "cpp-perf-inlining", "Inlining, LTO and profile-guided optimisation", "mastery", 2, 5, 34,
        covers=[
            "what inlining buys (call overhead, further optimisation) and costs (code size, i-cache)",
            "the inline keyword is about the ODR; always_inline, noinline, cold",
            "devirtualisation and final",
            "[[likely]] and [[unlikely]] (C++20)",
            "link-time optimisation (-flto, ThinLTO)",
            "profile-guided optimisation (-fprofile-generate / -fprofile-use, AutoFDO, BOLT)",
            "-ffast-math and its risks",
            "reading compiler optimisation reports",
        ],
        brief=md(r"""
            - **Inlining** pastes a function's body at the call site. The saved call is small; the big win is that the compiler can then constant-fold, drop dead code and vectorise across the old boundary.
            - Cost: bigger code, more instruction-cache misses, slower builds.
            - The `inline` keyword means "may be defined in several files" (ODR). Force or forbid with `[[gnu::always_inline]]` / `[[gnu::noinline]]`.
            - `[[likely]]` / `[[unlikely]]` (C++20) tell the compiler which path is hot, so it lays the hot path out straight.
            - **LTO** (`-flto`) optimises at link time, so calls across `.cpp` files can be inlined.
            - **PGO**: build with `-fprofile-generate`, run a typical workload, rebuild with `-fprofile-use`. The compiler then knows real branch and call frequencies.
            - `-ffast-math` allows reordering and assumes no NaN or infinity: faster, but results change and `std::isnan` can stop working.
            - **Trap:** marking a function `inline` doesn't make the compiler inline it.
        """),
        deep=md(r"""
            ### What inlining buys and costs
            A call costs a few cycles: move arguments, jump, set up a frame, return. The bigger cost is that the compiler optimising the caller can't see inside the callee. After inlining it can:

            ```cpp
            int gst(int paise, int rate) { return paise * rate / 100; }
            int bill() { return gst(10000, 18); }   // after inlining: return 1800; no call, no maths
            ```

            Constant propagation, dead-branch removal, keeping values in registers and vectorising a loop that calls a small helper all depend on it. That's why tiny functions such as getters, `operator[]` and comparators passed to `std::sort` are free in C++, while a C-style `qsort` with a function pointer pays for every comparison.

            The costs: each inlined copy adds code. Too much and the hot loop no longer fits the instruction cache, builds get slower, and binaries grow. Compilers weigh this with size heuristics.

            ### inline, always_inline, noinline
            The `inline` keyword lets a function (or, since C++17, a variable) be defined in several translation units, as header-only code needs. Functions defined inside a class body are implicitly inline. For the optimiser it's at most a weak hint. To override the heuristics:

            - `[[gnu::always_inline]]` (GCC/Clang) or `__forceinline` (MSVC) for a tiny function the compiler wrongly refuses;
            - `[[gnu::noinline]]` and `[[gnu::cold]]` on rare paths such as error formatting, so they don't bloat the hot function.

            Virtual calls can't be inlined unless the compiler knows the dynamic type. Marking a class or function `final`, using a concrete object, or whole-program knowledge from LTO lets it **devirtualise** the call and then inline it.

            ### [[likely]] and [[unlikely]]
            ```cpp
            if (order.qty <= 0) [[unlikely]] return reject(order);
            switch (msg.type) {
                [[likely]] case MsgType::Quote: on_quote(msg); break;
                case MsgType::Admin: on_admin(msg); break;
            }
            ```

            These C++20 attributes change code layout: the hot path falls straight through and the cold path moves out of the way. Modern x86 CPUs ignore static hints, so this is about layout and inlining decisions, not about the branch predictor. A wrong hint makes code slower, and data changes over time. `__builtin_expect` is the older GCC/Clang form. PGO measures what these attributes guess.

            ### Link-time optimisation
            Normally each `.cpp` is optimised alone, so `price()` defined in `book.cpp` can't be inlined into `engine.cpp`. With `-flto` the compiler stores its intermediate form in the object files and runs the optimiser again at link time over the whole program: cross-file inlining, removal of unused functions, interprocedural constant propagation and devirtualisation. GCC's `-flto=auto` parallelises; Clang's **ThinLTO** (`-flto=thin`) scales to huge codebases. In CMake, set `INTERPROCEDURAL_OPTIMIZATION`. Cost: longer, more memory-hungry links.

            ### Profile-guided optimisation
            ```text
            g++ -O2 -fprofile-generate app.cpp -o app    # instrumented build
            ./app < typical_day.log                       # writes .gcda profile data
            g++ -O2 -fprofile-use app.cpp -o app          # optimised with real frequencies
            ```

            With real counts the compiler inlines the hot calls and not the cold ones, puts hot blocks together, orders `switch` cases, and speculatively devirtualises the common target of a virtual call. Large branchy programs often gain around 10%, sometimes more. Chrome, Firefox, Clang itself and CPython's `--enable-optimizations` build use it. The profile must match production: train on unusual input and you optimise the wrong paths. **AutoFDO** builds the profile from `perf` samples of the production binary, and **BOLT** (LLVM) rearranges an already linked binary using a profile.

            ### -ffast-math and its risks
            `-ffast-math` turns on several unsafe assumptions:

            | part | effect |
            |---|---|
            | reassociation | `(a + b) + c` may become `a + (b + c)`: enables vectorised sums, changes rounding |
            | finite-math-only | assumes no NaN or infinity: `std::isnan(x)` and `x != x` may fold to false |
            | no signed zeros, reciprocals | `x / y` may become `x * (1 / y)` |
            | flush-to-zero (x86, GCC executables) | tiny subnormal numbers become 0 for the whole process |

            In our test with GCC 13, `std::isnan(NaN)` printed 1 normally and 0 with `-ffast-math`. Validation code that rejects NaN input can silently vanish, and older GCC releases set flush-to-zero even when a shared library was built with it, changing maths in the program that loaded it. Prefer narrower flags (`-fno-math-errno`, `-fassociative-math`) or a local `#pragma omp simd reduction`, and test numerics with the exact flags you ship. Quant pricing code and scientific code that rely on reproducible results usually avoid it.

            ### Reading optimisation reports
            - GCC: `-fopt-info-inline-missed`, `-fopt-info-vec-missed`, or `-fopt-info-all=report.txt`.
            - Clang: `-Rpass=inline`, `-Rpass-missed=inline`, `-Rpass-analysis=loop-vectorize`; `-fsave-optimization-record` writes YAML you can browse with `opt-viewer`.
            - MSVC: `/Qvec-report:2`.
            - Compiler Explorer has an "Opt Remarks" view.

            Typical messages tell you a call wasn't inlined because the callee is too big or defined in another file, or a loop wasn't vectorised because of aliasing or an unknown trip count.

            Use it when: profiling shows call overhead or missed optimisations across boundaries. LTO and PGO are build-system switches that speed up almost any large program without code changes.
        """),
        interview=[
            card("What does the `inline` keyword actually do in modern C++?",
                 "It allows the same function or variable definition to appear in several translation units without breaking the one-definition rule, which header-only code needs. Whether a call is actually inlined is the optimiser's decision; `inline` is at most a weak hint.",
                 twists=["A function is defined in a header without `inline` and included in two .cpp files. What happens at link time?",
                         "Are member functions defined inside the class body inline?"], trap=True),
            card("Why can inlining make code slower?",
                 "Each inlined copy grows the code. If a hot loop or function stops fitting in the instruction cache, i-cache and iTLB misses can cost more than the calls saved. That's why compilers limit inlining and why rare paths are marked `noinline`/`cold`.",
                 twists=["Why might you deliberately mark an error-logging helper `[[gnu::noinline]]`?"]),
            card("What is LTO and what does it enable?",
                 "Link-time optimisation keeps the compiler's intermediate code in object files and optimises the whole program at link time. That allows inlining and constant propagation across translation units, devirtualisation, and removing unused functions.",
                 twists=["A one-line getter defined in `account.cpp` shows up as a `call` in a hot loop in `ledger.cpp`. Name two fixes."]),
            card("Walk me through profile-guided optimisation. What can go wrong?",
                 "Build an instrumented binary, run it on representative input to record branch and call counts, then rebuild using the profile so the compiler inlines, lays out and devirtualises according to real frequencies. If the training input doesn't match production, it optimises the wrong paths.",
                 twists=["How does AutoFDO avoid running a separate instrumented build?",
                         "Would you train the profile on your unit tests? Why not?"]),
            card("Your teammate wants `-ffast-math` on the pricing library for speed. What do you say?",
                 "It allows reordering float operations, which changes results, and assumes no NaN or infinity, so NaN checks can be optimised away. With GCC on x86 it can also flush subnormals to zero for the whole process. Use narrower flags or local pragmas and test results with the exact build.",
                 twists=["Why might `if (std::isnan(price)) reject();` stop rejecting anything?"], trap=True),
            card("Do [[likely]] and [[unlikely]] make the CPU predict branches better?",
                 "No. Modern CPUs predict dynamically and ignore static hints. The attributes change how the compiler lays out code and weighs inlining, keeping the hot path straight. A wrong hint can slow code down; PGO gives measured frequencies instead.",
                 twists=["Where is a `[[likely]]` attribute allowed: on an `if` condition, or on the statement after it?"]),
        ],
        checks=[
            predict(r"""
                double x = std::numeric_limits<double>::quiet_NaN();
                std::cout << std::isnan(x) << (x != x) << (x == x) << "\n";
                """, ["110", "001", "100", "111"], 0,
                    "A NaN compares unequal to everything, itself included. Built with `-ffast-math`, GCC 13 printed `001` for the same code: it assumed NaN can't exist and folded the checks."),
            predict(r"""
                std::cout << ((0.1 + 0.2) + 0.3 == 0.1 + (0.2 + 0.3)) << "\n";
                """, ["0", "1", "Error: CompileError", "0.6"], 0,
                    "The two groupings round differently (0.6000000000000001 vs 0.6). Reassociation under `-ffast-math` is exactly this kind of change."),
            predict(r"""
                #include <bits/stdc++.h>
                int classify(int amount) {
                    if (amount <= 0) [[unlikely]] return -1;
                    if (amount > 100000) [[unlikely]] return 2;
                    return 1;
                }
                int main() {
                    std::cout << classify(0) << " " << classify(500) << " " << classify(200000) << "\n";
                }
                """, ["-1 1 2", "1 1 1", "-1 1 1", "Error: CompileError"], 0,
                    "The attributes only guide code layout; they never change behaviour. The rare paths still run when their conditions hold."),
            predict(r"""
                double tiny = std::numeric_limits<double>::min() / 4;
                std::cout << (tiny > 0) << "\n";
                """, ["1", "0", "Error: RuntimeError", "Error: CompileError"], 0,
                    "Below the smallest normal double, IEEE uses subnormal numbers, so the value is tiny but positive. Flush-to-zero modes set by `-ffast-math` at runtime can turn such values into 0."),
            concept("What are the three steps of profile-guided optimisation with GCC?",
                    ["Build with -fprofile-generate, run a representative workload, rebuild with -fprofile-use",
                     "Build with -pg, run gprof, add [[likely]] by hand", "Build with -flto, then run perf",
                     "Build with -O3, then -Ofast, then -march=native"], 0,
                    "The instrumented run records real branch and call counts; the second build uses them to guide inlining, layout and devirtualisation."),
            concept("A small virtual function is called in a hot loop through `Base&`. Which change most directly lets the compiler inline it?",
                    ["Make the compiler know the concrete type, e.g. mark the derived class `final` and call through it", "Add the `inline` keyword to the virtual function",
                     "Compile with -O0", "Add [[likely]] before the call"], 0,
                    "Inlining a virtual call needs devirtualisation: the compiler must know the dynamic type. `final`, a concrete object, LTO or PGO's speculative devirtualisation provide it."),
            review("An AI added this to the build of an order-validation service. What's the risk?", r"""
                // CMakeLists.txt: target_compile_options(validator PRIVATE -O3 -ffast-math)
                bool valid_price(double p) {
                    if (std::isnan(p)) return false;
                    if (p <= 0.0 || p > 1e7) return false;
                    return true;
                }
                """, ["-ffast-math assumes no NaN, so line 3 may be optimised away and a NaN price accepted",
                      "-O3 makes std::isnan throw", "Line 4: comparing doubles with <= is undefined behaviour", "Nothing is wrong"], 0,
                   "`-ffinite-math-only`, part of `-ffast-math`, lets the compiler fold `isnan` to false. A NaN then fails both range comparisons (every comparison with NaN is false) and the function returns true."),
            review("An AI marked this function to speed up a hot path. What's wrong?", r"""
                [[gnu::always_inline]] inline void log_rejection(const Order& o, const std::string& why) {
                    std::ostringstream msg;
                    msg << "rejected " << o.id << " qty=" << o.qty << " reason=" << why;
                    logger.write(msg.str());
                }
                // called from on_order() only when an order is invalid (about 1 in 10,000)
                """, ["A big, rarely called function is forced inline, bloating the hot caller; it should be noinline/cold instead",
                      "Line 2: ostringstream can't be used in inline functions", "always_inline makes the function run twice", "Nothing is wrong"], 0,
                   "Forcing cold code into the hot function grows it and hurts the instruction cache. Rare paths belong out of line, marked `[[gnu::cold]]` or `[[gnu::noinline]]`."),
            scenario("Profiling shows a tiny `Account::balance()` getter, defined in `account.cpp`, being called (not inlined) millions of times from `ledger.cpp`. What fixes it without changing behaviour?",
                     ["Enable LTO (-flto), or move the definition into the header", "Mark the call site [[likely]]",
                      "Add -ffast-math", "Make balance() virtual"], 0,
                     "Without LTO the compiler of `ledger.cpp` can't see the body. LTO optimises across files at link time; a header definition makes the body visible everywhere."),
            scenario("You build PGO for a cricket-score API using a profile recorded while running only the unit tests. Production got slightly slower. Why?",
                     ["The profile doesn't represent production traffic, so hot and cold paths were chosen wrongly", "PGO always makes code slower",
                      "Unit tests can't produce profile data", "PGO disables inlining"], 0,
                     "Unit tests exercise edge cases evenly, not the real mix. Train with a replay of real requests, or use AutoFDO from production samples."),
            fill("Fill in the check so a NaN from bad input is caught and it prints `bad input` (built without -ffast-math).", r"""
                double r = std::sqrt(-1.0);
                if (____) std::cout << "bad input\n";
                else std::cout << r << "\n";
                """, ["std::isnan(r)", "r == NAN", "r < 0", "r == r"], 0,
                 "Every comparison with NaN is false, including `r == NAN`. Only `std::isnan` (or `r != r`) detects it, and only while finite-math assumptions are off.", expect="bad input"),
            order("Put the steps of a GCC profile-guided build in order.", [
                "g++ -O2 -fprofile-generate app.cpp -o app",
                "./app < typical_day.log    # writes .gcda profile files",
                "g++ -O2 -fprofile-use app.cpp -o app",
                "perf stat ./app < typical_day.log    # compare with the old build",
            ], "Instrument, train on representative input, rebuild with the profile, then measure to confirm the gain."),
        ],
        hook=hook(
            "A Mumbai dabbawala who has done the same route for years doesn't stop to check the map at every lane. He knows which turns he takes every day and keeps those moves smooth; the rare detour gets looked up.",
            "Let the compiler see across calls and files, and tell it what's really hot by measuring.",
        ),
        docs="https://gcc.gnu.org/onlinedocs/gcc/Optimize-Options.html",
    ),
]

MEDIA = {
    "cpp-perf-cache": [
        diagram(
            "The memory hierarchy a load walks through",
            "Each level is bigger and slower than the one above. Data moves in 64-byte cache lines, so a miss in L1 brings a whole line up from wherever it is found. Latencies are rough and vary by chip.",
            [
                box("core", "CPU core", 0, 0, "registers", "name"),
                box("l1", "L1 data cache", 1, 0, "32-64 KB, ~1 ns", "accent"),
                box("l2", "L2 cache", 2, 0, "0.5-2 MB, ~4 ns", "object"),
                box("l3", "L3 cache (shared)", 3, 0, "tens of MB, ~10-20 ns", "object"),
                box("ram", "DRAM", 4, 0, "GBs, ~80-100 ns", "muted"),
                box("line", "one 64-byte line", 2, 2, "16 ints arrive together", "plain"),
            ],
            [
                arrow("core", "l1", "load"), arrow("l1", "l2", "miss"), arrow("l2", "l3", "miss"),
                arrow("l3", "ram", "miss"), arrow("ram", "line", "fills a line", True),
            ],
        ),
    ],
    "cpp-perf-alloc": [
        diagram(
            "An arena: allocation is a pointer bump",
            "The arena owns one buffer and an offset. Each allocation rounds the offset up to its alignment and moves it forward. Nothing is freed one by one; reset() moves the offset back to 0.",
            [
                box("buf", "buffer (4 KB)", 0, 1, "allocated once", "name"),
                box("a", "char  [0]", 1, 1, "1 byte, align 1", "object"),
                box("pad", "padding", 2, 1, "bytes 1-7", "muted"),
                box("b", "double [8]", 3, 1, "8 bytes, align 8", "object"),
                box("free", "free space", 4, 1, "offset = 16", "plain"),
                box("reset", "reset()", 2, 3, "offset back to 0", "accent"),
            ],
            [
                arrow("buf", "a"), arrow("a", "pad"), arrow("pad", "b"), arrow("b", "free"),
                arrow("free", "reset", "end of request", True),
            ],
        ),
    ],
    "cpp-perf-simd": [
        diagram(
            "Scalar vs SIMD addition",
            "A scalar add produces one result per instruction. One AVX2 add takes two 256-bit registers of 8 floats each and produces 8 sums at once. Lanes are independent, so iterations must not depend on each other.",
            [
                box("sa", "a[i] + b[i]", 0, 0, "scalar: 1 result", "muted"),
                box("va", "a[i..i+7]", 1, 1, "ymm0: 8 floats", "object"),
                box("vb", "b[i..i+7]", 3, 1, "ymm1: 8 floats", "object"),
                box("add", "vaddps", 2, 2, "one instruction", "accent"),
                box("out", "out[i..i+7]", 2, 3, "8 results", "name"),
            ],
            [
                arrow("va", "add"), arrow("vb", "add"), arrow("add", "out"),
            ],
        ),
    ],
    "cpp-perf-inlining": [
        diagram(
            "Profile-guided optimisation",
            "An instrumented build records how often each branch and call runs on a representative workload. The second build uses those counts to decide what to inline, how to lay out code and which virtual call targets to speculate on.",
            [
                box("src", "source code", 0, 1, None, "name"),
                box("inst", "instrumented build", 1, 1, "-fprofile-generate", "plain"),
                box("run", "typical workload", 2, 1, "real traffic replay", "object"),
                box("prof", "profile data", 3, 1, ".gcda counts", "muted"),
                box("opt", "optimised build", 4, 1, "-fprofile-use", "accent"),
            ],
            [
                arrow("src", "inst"), arrow("inst", "run"), arrow("run", "prof"), arrow("prof", "opt"),
                arrow("src", "opt", "same source", True),
            ],
        ),
    ],
}

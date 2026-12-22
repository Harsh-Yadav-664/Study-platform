from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 6,
    "id": "cpp-stl",
    "title": "The STL inside out",
    "goal": "Pick the right container, know its complexity and internals, and use algorithms instead of hand loops.",
}

TOPICS = [
    # ------------------------------------------------------------------ vector internals
    topic(
        "cpp-stl-vector-internals", "std::vector internals", "interview", 3, 5, 30,
        covers=[
            "size vs capacity, growth factor and amortised O(1) push_back",
            "reallocation invalidates pointers and iterators",
            "reallocation moves elements only if the move constructor is noexcept",
            "reserve, shrink_to_fit, clear keeps capacity",
            "emplace_back vs push_back",
            "erase-remove idiom and std::erase / std::erase_if (C++20)",
            "vector<bool> quirks",
            "operator[] is unchecked, at() throws std::out_of_range",
        ],
        brief=md(r"""
            - A vector is three pointers: start, end of the elements, end of the buffer. `size()` counts elements, `capacity()` counts slots.
            - When `size == capacity`, `push_back` allocates a bigger buffer (about 2x in libstdc++/libc++, 1.5x in MSVC), moves everything over and frees the old one. Geometric growth makes `push_back` **amortised O(1)**.
            - Reallocation **invalidates every pointer, reference and iterator** into the vector.
            - `reserve(n)` allocates once up front; `shrink_to_fit()` is only a request; `clear()` keeps the capacity.
            - `emplace_back(args...)` builds the element in place; `push_back(x)` copies or moves an existing object.
            - Removing by value: `std::erase(v, x)` / `std::erase_if(v, pred)` in C++20, or `v.erase(std::remove(...), v.end())` before.
            - `vector<bool>` packs bits and returns a proxy, not a `bool&`.
            - **Trap:** keeping `int& first = v[0];` and then calling `push_back`: after a reallocation `first` dangles.
        """),
        deep=md(r"""
            ### Three pointers and a buffer
            Every mainstream implementation stores a vector as three pointers: `begin` (first element), `end` (one past the last element) and `end_of_storage` (one past the last slot). `size()` is `end - begin`, `capacity()` is `end_of_storage - begin`. The elements are **contiguous**, so `v.data()` is a plain array you can pass to C APIs, and walking the vector is as cache friendly as memory gets.

            ### Growth and amortised O(1)
            When `push_back` finds `size() == capacity()`, it allocates a new buffer a constant factor larger, moves or copies the elements across, destroys the old ones and frees the old buffer. libstdc++ and libc++ double; MSVC grows by 1.5x. The exact factor is not in the standard; what is guaranteed is **amortised constant** `push_back`.

            Why it averages out: with doubling, filling a vector to n elements moves at most n/2 + n/4 + ... < n elements in total during reallocations, so the cost per `push_back` is bounded by a constant. A growth step of "+10 slots" would make the total O(n²). A smaller factor like 1.5 wastes less memory and lets the allocator reuse freed blocks; 2 reallocates less often.

            ```cpp
            std::vector<int> v;
            v.reserve(1000);             // one allocation; capacity() >= 1000
            for (int i = 0; i < 1000; ++i) v.push_back(i);   // no reallocation at all
            v.clear();                   // size 0, capacity still >= 1000
            v.shrink_to_fit();           // asks to drop the spare memory; may be ignored
            ```

            `reserve` never shrinks and never changes `size()`. `resize(n)` is different: it creates or destroys elements so that `size() == n`.

            ### Invalidation
            A reallocation moves the elements to new addresses. Any pointer, reference or iterator you held into the old buffer now dangles, and using it is undefined behaviour:

            ```cpp
            std::vector<int> fares{120, 80};
            int& cheapest = fares[1];
            fares.push_back(60);         // may reallocate
            // cheapest may now refer to freed memory: UB to read it
            ```

            Without a reallocation, `push_back` invalidates only `end()`. `insert` and `erase` invalidate everything from the changed position onwards. Store **indices** if you need stable handles into a growing vector.

            ### Move or copy on reallocation: noexcept matters
            `push_back` gives the **strong exception guarantee**: if it throws, the vector is unchanged. While copying elements to the new buffer that's easy, because the old buffer is still intact. Moving is faster but destroys the source, so a move that throws halfway could not be undone. So the vector moves elements only when the move constructor is `noexcept` (or the type can't be copied at all); otherwise it copies. A class with a hand-written move constructor that forgets `noexcept` silently gets copied on every growth. Defaulted move constructors are `noexcept` when their members' moves are.

            ### emplace_back vs push_back
            `push_back(x)` takes an object and copies (lvalue) or moves (rvalue) it in. `emplace_back(args...)` forwards the arguments to the constructor and builds the element directly in the slot; since C++17 it also returns a reference to it.

            ```cpp
            std::vector<std::string> names;
            names.push_back("Asha");          // builds a temporary string, then moves it
            names.emplace_back(5, '*');       // constructs "*****" in place
            ```

            For an object you already have, they're the same. `emplace_back` can call **explicit** constructors, which `push_back` would refuse; that's a reason to prefer `push_back` when you want the compiler's type checking.

            ### Removing elements
            `std::remove` can't change a vector's size (it only sees iterators). It shifts the kept elements to the front and returns the new logical end; the tail holds leftover values. Then `erase` chops it off: the **erase-remove idiom**. C++20 wraps it up:

            ```cpp
            std::vector<int> v{3, 1, 3, 2, 3};
            auto n = std::erase(v, 3);                         // n == 3, v == {1, 2}
            std::erase_if(v, [](int x) { return x % 2 == 0; }); // v == {1}
            ```

            Erasing in the middle is O(n) because everything after shifts left. If order doesn't matter, swap the element with `back()` and `pop_back()` for O(1).

            ### vector<bool>
            `std::vector<bool>` is a specialisation that stores one bit per element. `v[i]` returns a proxy object, not `bool&`, so `bool& b = v[0];` doesn't compile, `auto x = v[0];` is a proxy that still writes through to the vector, there is no `data()`, and elements can't be shared safely between threads even at different indices. Use `std::vector<char>`, `std::deque<bool>` or `std::bitset` when this bites.

            ### Checked access
            `v[i]` does no bounds check: out of range is UB. `v.at(i)` checks and throws `std::out_of_range`. `front()` and `back()` on an empty vector are UB.

            Use it when: you need a sequence. A vector is the default container; reach for anything else only with a reason.
        """),
        interview=[
            card("Why is `push_back` amortised O(1) and not O(1)?",
                 "Most calls just construct into a spare slot, but when the buffer is full the vector allocates a larger one (geometric growth, e.g. 2x) and moves every element. Because capacity grows by a factor, the total moving work over n pushes is O(n), so each push costs O(1) on average while a single push can be O(n).",
                 twists=["What would happen to the complexity if the vector grew by a fixed 100 slots each time?",
                         "A latency-critical trading loop sees an occasional 2 ms spike on push_back. Why, and how do you remove it?"]),
            card("What does reallocation invalidate?",
                 "Every pointer, reference and iterator to the elements, because they all move to a new buffer. Without reallocation, `push_back` invalidates only `end()`, and `insert`/`erase` invalidate from the change point onward.",
                 twists=["You hold `auto it = v.begin();` and call `v.reserve(v.size())`. Is `it` still valid?",
                         "Why do some codebases store indices into a vector instead of pointers?"], trap=True),
            card("Why should a move constructor be `noexcept`?",
                 "Because `vector` reallocation uses `std::move_if_noexcept`: to keep the strong exception guarantee it moves elements only if moving can't throw, otherwise it copies them. Forgetting `noexcept` turns every growth into a full copy.",
                 twists=["Your class has a `std::string` member and a user-written move constructor without noexcept. What does the vector do when it grows?"]),
            card("`emplace_back` or `push_back`?",
                 "`emplace_back` constructs in place from constructor arguments, avoiding a temporary; `push_back` takes an existing object. For an object you already have they're equivalent. `emplace_back` also allows explicit constructors, which can hide mistakes, so `push_back` is fine and clearer for existing values.",
                 twists=["`std::vector<std::vector<int>> g; g.emplace_back(1000000);` compiles. What did it do, and would `push_back(1000000)` compile?"], trap=True),
            card("How do you remove all values equal to x from a vector?",
                 "C++20: `std::erase(v, x)`. Before that, the erase-remove idiom `v.erase(std::remove(v.begin(), v.end(), x), v.end());`. `std::remove` alone only shifts kept elements forward and returns the new end; the size doesn't change.",
                 twists=["Why can't `std::remove` shrink the vector itself?", "Order doesn't matter and you remove one element by index. How do you make it O(1)?"]),
            card("What's odd about `std::vector<bool>`?",
                 "It packs bits, so `operator[]` returns a proxy instead of `bool&`. You can't bind `bool&` to an element, there's no `data()`, generic code written for `vector<T>` can break, and writes to different elements aren't thread-safe.",
                 twists=["`auto x = flags[0]; x = true;` Did `flags[0]` change?"], trap=True),
        ],
        checks=[
            predict(r"""
                std::vector<int> v;
                v.reserve(4);
                const int* p = v.data();
                for (int i = 0; i < 4; ++i) v.push_back(i);
                std::cout << (p == v.data()) << ' ' << v.size() << '\n';
                """, ["1 4", "0 4", "1 0", "0 0"], 0,
                    "`reserve(4)` guarantees room for 4 elements, so four pushes never reallocate and the buffer stays where it was."),
            predict(r"""
                std::vector<bool> flags{false, false};
                auto x = flags[0];
                x = true;
                std::cout << flags[0] << '\n';
                """, ["1", "0", "Error: CompileError", "true"], 0,
                    "`vector<bool>::operator[]` returns a proxy. `auto` copies the proxy, which still refers to the bit, so assigning to `x` writes into the vector."),
            predict(r"""
                std::vector<int> v{1, 2, 1, 3};
                auto it = std::remove(v.begin(), v.end(), 1);
                std::cout << v.size() << ' ' << (it - v.begin()) << '\n';
                """, ["4 2", "2 2", "4 4", "2 4"], 0,
                    "`std::remove` moves the kept values (2, 3) to the front and returns the new logical end. The size is unchanged until you call `erase`."),
            predict(r"""
                std::vector<int> v{3, 1, 3, 2, 3};
                auto n = std::erase(v, 3);
                std::cout << n << ' ' << v.size() << ' ' << v[0] << v[1] << '\n';
                """, ["3 2 12", "1 4 13", "3 5 12", "Error: CompileError"], 0,
                    "C++20 `std::erase` removes every match, shrinks the vector and returns how many it removed."),
            predict(r"""
                std::vector<int> v;
                v.reserve(100);
                v.push_back(7);
                v.clear();
                std::cout << v.size() << ' ' << (v.capacity() >= 100) << '\n';
                """, ["0 1", "0 0", "1 1", "1 0"], 0,
                    "`clear` destroys the elements but keeps the buffer, so the capacity stays at least 100."),
            predict(r"""
                std::vector<int> v{10, 20, 30};
                std::cout << v.at(3) << '\n';
                """, ["Error: std::out_of_range", "0", "30", "Error: CompileError"], 0,
                    "`at(3)` checks the index, finds it past the end (valid ones are 0-2) and throws `std::out_of_range`, which nobody catches. `v[3]` would be unchecked UB instead."),
            fill("Fill in the blank so the program prints `3 7`.", r"""
                std::vector<std::vector<int>> rows;
                rows.____(3, 7);
                std::cout << rows[0].size() << ' ' << rows[0][0] << '\n';
                """, ["emplace_back", "push_back", "resize", "assign"], 0,
                 "`emplace_back(3, 7)` forwards both arguments to `vector<int>(3, 7)`, building three 7s in place. `push_back` takes one object, and `resize`/`assign` mean something else here.",
                 expect="3 7"),
            review("An AI wrote this to keep a reference to the best bid while adding orders. What's wrong?", r"""
                std::vector<Order> book = load_orders();
                Order& best = book[0];
                book.push_back(incoming);
                std::cout << best.price << '\n';
                """, ["Line 3: push_back may reallocate, so `best` can dangle and line 4 is UB",
                      "Line 2: you can't take a reference to a vector element",
                      "Line 4: `price` must be read with `at()`",
                      "Nothing is wrong"], 0,
                     "If the vector was full, `push_back` moves every order to a new buffer. Keep an index (`std::size_t best = 0;`) or reserve first."),
            review("An AI wrote this to drop the even readings. What's wrong?", r"""
                for (auto it = v.begin(); it != v.end(); ++it) {
                    if (*it % 2 == 0) {
                        v.erase(it);
                    }
                }
                """, ["Line 3: `erase` invalidates `it`, and the loop then increments a dead iterator",
                      "Line 2: `%` doesn't work on iterators",
                      "Line 1: should start at `v.end()`",
                      "Nothing is wrong"], 0,
                     "Use `it = v.erase(it);` and only `++it` when nothing was erased, or simply `std::erase_if(v, [](int x) { return x % 2 == 0; });`."),
            concept("A class has a user-written move constructor without `noexcept`. What happens when a `std::vector` of it grows?",
                    ["It copies the elements to keep the strong exception guarantee", "It moves them anyway",
                     "It fails to compile", "It calls std::terminate"], 0,
                    "Reallocation uses `std::move_if_noexcept`. If the move could throw and a copy constructor exists, the vector copies."),
            scenario("You know a UPI settlement file holds about 2 million transactions and you push each into a vector. Profiling shows time spent in memory allocation and copying. What is the simplest fix?",
                     ["Call `reserve(2'000'000)` before the loop", "Switch to `std::list`", "Call `shrink_to_fit()` after every push", "Use `std::vector<bool>`"], 0,
                     "Reserving the known size removes all reallocations. A list would add one allocation per element and lose cache locality."),
            order("Put the lines in order to remove every 0 from the vector (pre-C++20 style) and print its new size, `3`.", [
                "std::vector<int> v{0, 5, 0, 6, 7};",
                "auto new_end = std::remove(v.begin(), v.end(), 0);",
                "v.erase(new_end, v.end());",
                "std::cout << v.size() << '\\n';",
            ], "First `remove` compacts the kept values and returns the new end, then `erase` cuts off the leftovers, and only then is the size 3.", expect="3"),
        ],
        hook=hook(
            "A vector is a row of reserved seats in a cinema. When your group outgrows the row, everyone moves to a bigger row at once, and the ticket stubs that said 'row F, seat 3' now point at empty seats.",
            "Growth moves everything: never hold a pointer across a push_back.",
        ),
        docs="https://en.cppreference.com/w/cpp/container/vector",
    ),
    # ------------------------------------------------------------------ other sequences
    topic(
        "cpp-stl-sequence", "deque, list, forward_list, array", "interview", 2, 5, 25,
        covers=[
            "deque's chunked layout and its iterator rules",
            "list: O(1) insert, erase and splice, poor cache use",
            "list member algorithms: sort, unique, remove, merge",
            "forward_list for minimal overhead: insert_after, before_begin, no size()",
            "std::array: fixed size, no heap allocation, stored inside the object",
            "when a vector still wins",
            "iterator invalidation table",
        ],
        brief=md(r"""
            - `std::deque`: a table of pointers to fixed-size blocks. O(1) `push_front`/`push_back` and O(1) indexing, but not contiguous (no `data()`, no `reserve`).
            - Inserting at either end of a deque invalidates **iterators** but keeps **references and pointers** valid.
            - `std::list`: doubly linked. O(1) insert, erase and `splice` at a known position; other iterators stay valid. Each node is a separate allocation, so walking it misses the cache.
            - `std::list` can't use `std::sort` (no random access): call `l.sort()`.
            - `std::forward_list`: singly linked, one pointer per node, no `size()`. You insert with `insert_after`, starting from `before_begin()`.
            - `std::array<T, N>`: a fixed C array with value semantics. No allocation; it lives wherever the object lives.
            - **Trap:** choosing `list` "because inserts are O(1)". Finding the spot is O(n), and a vector usually wins anyway.
        """),
        deep=md(r"""
            ### std::deque: blocks plus a map
            A deque keeps its elements in fixed-size blocks (libstdc++ uses 512-byte blocks) and a small array of pointers to those blocks, often called the **map**. Indexing `d[i]` finds the block and the offset: two memory reads, still O(1). Adding at the front or back fills the first or last block, or allocates one new block and records it in the map, so `push_front` and `push_back` are O(1) and never move existing elements.

            That gives deque its unusual invalidation rule: **inserting at either end invalidates all iterators but no references or pointers**. The elements didn't move, but the map may have been reallocated, and iterators point into it. Inserting or erasing in the middle shifts elements and invalidates everything. There's no `capacity()` or `reserve()` and no contiguous `data()`.

            ```cpp
            std::deque<int> window{1, 2, 3};
            int& first = window.front();
            window.push_front(0);      // first still refers to the 1
            window.pop_back();         // only the erased element's references die
            ```

            Use a deque for a queue that grows at both ends, a sliding window, or a big sequence of objects you never want moved. `std::queue` and `std::stack` use it by default.

            ### std::list: nodes linked both ways
            Each element sits in its own heap node with `prev` and `next` pointers. Insert or erase at an iterator is O(1), and it never invalidates iterators to other elements. `splice` relinks nodes from one list into another without copying or allocating anything:

            ```cpp
            std::list<int> a{1, 2, 3}, b{10, 20};
            a.splice(std::next(a.begin()), b);   // a: 1 10 20 2 3, b: empty
            ```

            Splicing one element or a whole list is O(1); splicing a range out of a *different* list is linear in the range length, because both lists must keep `size()` O(1) (required since C++11).

            Lists have no random access, so `std::sort` won't compile on them. Use the member functions instead: `sort()` (a stable merge sort), `unique()`, `remove(x)`, `remove_if(pred)`, `merge(other)` and `reverse()`. They relink nodes rather than moving values.

            The cost: every node is a separate allocation (two pointers of overhead plus allocator bookkeeping), and nodes are scattered in memory, so traversal pays a cache miss per element. The classic interview use is an **LRU cache**: a list ordered by recency plus an `unordered_map` from key to list iterator, so "move to front" is one `splice`.

            ### std::forward_list: one link per node
            A singly linked list with no `size()` and no way to step backwards. Because you can only reach a node's successor, every modifier works **after** a position: `insert_after`, `erase_after`, `emplace_after`, `splice_after`. To insert at the very front, use `before_begin()`. Pick it only when per-node memory truly matters (millions of tiny lists, embedded systems).

            ### std::array: a C array that behaves
            `std::array<int, 5>` is a struct wrapping `int[5]`. Its size is part of the type and known at compile time; it does no heap allocation and lives wherever the object lives (on the stack for a local variable, inside the enclosing object for a member). Unlike a C array it doesn't decay to a pointer, can be copied and assigned, compared with `==`, returned from functions, and has `.size()`, `.at()`, iterators and `std::to_array` (C++20). Its iterators are never invalidated, although `swap` is O(n) because it swaps the elements themselves.

            ### When a vector still wins
            Inserting into the middle of a vector is O(n), but it shifts contiguous memory, which modern CPUs do extremely fast. A list's O(1) insert first needs an O(n) walk to the position, with a cache miss per node. Benchmarks of "insert n random values into a sorted sequence" show vector beating list for any realistic n. Use list or forward_list when you need stable iterators, cheap splicing between lists, or elements that are expensive or impossible to move.

            ### Iterator invalidation at a glance
            - **vector:** reallocation invalidates everything; otherwise insert/erase invalidate from the position onward; `push_back` without reallocation invalidates only `end()`.
            - **deque:** insert at either end invalidates iterators, not references; erase at either end invalidates only the erased elements (plus `end()` for the back); anything in the middle invalidates all.
            - **list / forward_list:** only iterators to erased elements are invalidated; splicing keeps iterators valid (they now point into the other list).
            - **array:** never.

            Use it when: you need fast inserts at both ends (deque), splicing or never-moving nodes (list), the smallest node (forward_list), or a fixed-size buffer with no allocation (array).
        """),
        interview=[
            card("How is std::deque laid out, and why does that matter?",
                 "As fixed-size blocks plus an array of block pointers. Indexing is O(1) through two lookups, and pushing at either end never moves existing elements, so references stay valid; but it isn't contiguous, so no `data()` and slightly slower iteration than vector.",
                 twists=["After `d.push_back(x)`, which survives: an iterator to `d[0]` or a reference to `d[0]`?",
                         "Why can't you pass a deque's contents to a C function that takes `int*` and a length?"], trap=True),
            card("When would you actually use std::list?",
                 "When you need iterators that stay valid while other elements are inserted and erased, or O(1) splicing of nodes between lists, as in an LRU cache with an unordered_map of list iterators. For plain sequences a vector is almost always faster because of cache locality.",
                 twists=["Design an LRU cache with O(1) get and put. Which two containers, and which list operation moves an entry to the front?",
                         "Your teammate says list insertion is O(1) so it beats vector for a sorted insert. What's missing from that argument?"]),
            card("Why can't you call std::sort on a std::list?",
                 "`std::sort` needs random-access iterators and a list only has bidirectional ones, so it doesn't compile. `list::sort()` is a member that sorts by relinking nodes (a stable merge sort, O(n log n)).",
                 twists=["Is `list::sort` stable? Is `std::sort`?"]),
            card("What's different about forward_list's interface?",
                 "It's singly linked, so you can only modify after a known node: `insert_after`, `erase_after`, `splice_after`, with `before_begin()` for the front. It has no `size()`, saving a counter, and no backward iteration.",
                 twists=["How do you erase the first element of a forward_list using erase_after?"]),
            card("std::array vs a C array vs std::vector?",
                 "`std::array` has a compile-time size and no allocation like a C array, but behaves as a value: it copies, compares, returns from functions and doesn't decay to a pointer. A vector has a run-time size and lives on the heap.",
                 twists=["Is `std::array<int, 1000000>` as a local variable a good idea? Why not?"], trap=True),
        ],
        checks=[
            predict(r"""
                std::list<int> a{1, 2, 3}, b{10, 20};
                auto pos = std::next(a.begin());
                a.splice(pos, b);
                for (int x : a) std::cout << x << ' ';
                std::cout << b.size() << '\n';
                """, ["1 10 20 2 3 0", "1 2 10 20 3 0", "10 20 1 2 3 2", "1 10 20 2 3 2"], 0,
                    "`splice` moves b's nodes in front of `pos` (the 2) without copying, and b ends up empty."),
            predict(r"""
                std::list<int> a{1, 2, 3}, b{10, 20};
                auto it = b.begin();
                a.splice(a.end(), b);
                std::cout << *it << ' ' << a.size() << ' ' << b.size() << '\n';
                """, ["10 5 0", "Error: RuntimeError", "10 3 2", "1 5 0"], 0,
                    "Splicing relinks nodes, so `it` still points at the 10, which now lives in `a`."),
            predict(r"""
                std::deque<int> d{1, 2, 3};
                int& second = d[1];
                for (int i = 0; i < 1000; ++i) d.push_front(-i);
                second = 99;
                std::cout << d[1001] << '\n';
                """, ["99", "2", "-999", "Error: RuntimeError"], 0,
                    "Pushing at the ends of a deque never moves existing elements, so the reference stays valid. The old index 1 is now index 1001."),
            predict(r"""
                std::forward_list<int> f{2, 3};
                f.push_front(1);
                f.insert_after(f.begin(), 9);
                for (int x : f) std::cout << x;
                std::cout << '\n';
                """, ["1923", "9123", "1293", "1239"], 0,
                    "`insert_after(f.begin(), 9)` puts 9 right after the first node, the 1."),
            predict(r"""
                std::forward_list<int> f{1, 2, 3};
                std::cout << f.size() << '\n';
                """, ["Error: CompileError", "3", "0", "Error: RuntimeError"], 0,
                    "forward_list deliberately has no `size()` member. Use `std::distance(f.begin(), f.end())` if you must count."),
            predict(r"""
                std::array<int, 4> a{};
                a[0] = 5;
                auto b = a;
                b[0] = 1;
                std::cout << a.size() << ' ' << a[0] << ' ' << a[3] << '\n';
                """, ["4 5 0", "4 1 0", "1 5 0", "Error: CompileError"], 0,
                    "`{}` zero-initialises all four elements, and copying a std::array copies its elements, so changing `b` leaves `a` alone."),
            predict(r"""
                std::list<int> l{3, 1, 3, 2, 1};
                l.sort();
                l.unique();
                for (int x : l) std::cout << x;
                std::cout << '\n';
                """, ["123", "11233", "312", "Error: CompileError"], 0,
                    "The member `sort` orders the nodes (1 1 2 3 3), then `unique` drops consecutive duplicates."),
            review("An AI wrote this to total the last 100 prices kept in a std::list. What's the problem?", r"""
                double total = 0;
                for (std::size_t i = prices.size() - 100; i < prices.size(); ++i) {
                    total += *std::next(prices.begin(), i);
                }
                """, ["Line 3: `std::next` walks from the start every time, so the loop is O(n * 100) instead of O(100)",
                      "Line 3: `std::next` doesn't work on lists",
                      "Line 1: total should be an int",
                      "Nothing is wrong"], 0,
                     "List iterators step one node at a time. Iterate backwards from `prices.rbegin()` 100 times, or store prices in a vector or deque."),
            review("An AI wrote this to process a work queue stored in a deque. What's wrong?", r"""
                auto it = jobs.begin();
                while (it != jobs.end()) {
                    if (needs_retry(*it)) jobs.push_back(*it);
                    ++it;
                }
                """, ["Line 3: push_back on a deque invalidates every iterator, including `it` and `end()`",
                      "Line 3: deque has no push_back",
                      "Line 4: should be `it++`",
                      "Nothing is wrong"], 0,
                     "References survive, iterators don't. Loop by index over the original size, or collect retries in a second container."),
            scenario("You're designing an LRU cache for an app's recently viewed restaurants: O(1) lookup and O(1) 'move this to most recent'. Which pair of containers fits?",
                     ["`std::list` of entries plus `std::unordered_map` from key to list iterator", "Two `std::vector`s",
                      "`std::map` from timestamp to key", "`std::forward_list` alone"], 0,
                     "The map finds the node in O(1), and `list::splice` moves it to the front in O(1) without invalidating the stored iterators."),
            concept("Where does the data of a local `std::array<int, 8> buf;` live?",
                    ["Inside the object itself, here on the stack", "Always on the heap", "In static storage", "Wherever the allocator decides"], 0,
                    "std::array holds its elements inline and never allocates. A local one is on the stack; a member one is inside its owner."),
            order("Put the lines in order to move the most recently used item, 3, to the front of the list and print `312`.", [
                "std::list<int> recent{1, 2, 3};",
                "auto it = std::find(recent.begin(), recent.end(), 3);",
                "recent.splice(recent.begin(), recent, it);",
                "for (int x : recent) std::cout << x;",
            ], "Find the node, splice that single node to the front (O(1), no copy), then print.", expect="312"),
        ],
        hook=hook(
            "A vector is a train with one long carriage; a list is a string of separate autorickshaws holding hands; a deque is a row of rented minibuses with a clipboard listing them. Adding a bus at either end never makes anyone change seats.",
            "deque keeps references on end inserts, list keeps iterators always, vector keeps nothing on growth.",
        ),
        docs="https://en.cppreference.com/w/cpp/container",
    ),
    # ------------------------------------------------------------------ map / set
    topic(
        "cpp-stl-associative", "map, set and their red-black trees", "interview", 3, 5, 30,
        covers=[
            "ordered containers as balanced BSTs (red-black trees in practice)",
            "O(log n) operations, ordered iteration, stable iterators",
            "lower_bound, upper_bound, equal_range (members, not std:: versions)",
            "multimap and multiset; erase(key) removes all",
            "custom comparators, strict weak ordering and equivalence",
            "operator[] inserts on a miss; find, contains, at",
            "insert vs insert_or_assign vs try_emplace; keys are const",
        ],
        brief=md(r"""
            - `std::map<K, V>` and `std::set<K>` are balanced binary search trees (red-black trees in every major library). Find, insert and erase are **O(log n)**; iteration is in sorted key order.
            - Iterators and references stay valid on insert; erase invalidates only the erased element.
            - `lower_bound(k)`: first key `>= k`. `upper_bound(k)`: first key `> k`. `equal_range(k)`: both. Use the **member** versions.
            - `multimap`/`multiset` allow duplicates. `ms.erase(k)` removes **all** copies; `ms.erase(ms.find(k))` removes one.
            - A comparator must be a **strict weak ordering**: use `<`, never `<=`. Two keys are "the same" when neither is less than the other.
            - `m[k]` inserts a default value when `k` is missing; use `find`, `contains` (C++20) or `at` just to look.
            - **Trap:** `std::lower_bound(s.begin(), s.end(), x)` on a set is O(n); `s.lower_bound(x)` is O(log n).
        """),
        deep=md(r"""
            ### What's inside
            The standard only demands the complexity (logarithmic search, insert and erase, sorted iteration), but libstdc++, libc++ and MSVC all use a **red-black tree**: a binary search tree whose nodes are coloured so that no path from the root is more than twice as long as any other. That keeps the height under about 2 log2(n), so every operation is O(log n) even for sorted input, which would turn a plain BST into a linked list.

            Each element lives in its own heap node with three pointers (parent, left, right) and a colour bit. Consequences:
            - **Stable iterators:** inserting never moves existing nodes; erasing invalidates only the erased one.
            - **Ordered iteration:** `++it` walks the tree in order; a full pass is O(n).
            - **Memory and cache cost:** roughly 32 bytes of overhead per node on 64-bit systems, plus allocator bookkeeping, and pointer chasing on every lookup.
            - **Keys are const:** a map stores `std::pair<const K, V>`; set elements can't be modified in place. To change a key, erase and reinsert, or use C++17 `extract` to take the node out, edit its key and insert it back without reallocating.

            ### Lookups that don't insert
            ```cpp
            std::map<std::string, int> price{{"dosa", 40}};
            price["idli"];                 // inserts {"idli", 0}! size is now 2
            if (price.contains("vada")) {} // C++20, no insert
            auto it = price.find("dosa");  // end() if missing
            int p = price.at("dosa");      // throws std::out_of_range if missing
            ```

            `operator[]` needs a default-constructible value and can't be called on a `const` map. For writing, prefer the C++17 helpers: `try_emplace(k, args...)` constructs only if `k` is absent, `insert_or_assign(k, v)` overwrites. Plain `insert` **does not overwrite**: it returns `{iterator, false}` when the key exists.

            ### Range queries
            Sorted order is the reason to choose a tree over a hash table. The member functions run in O(log n):

            ```cpp
            std::map<int, std::string> trains{{930, "Shatabdi"}, {1415, "Rajdhani"}, {1800, "Duronto"}};
            auto it = trains.lower_bound(1400);      // first departure at or after 14:00 -> Rajdhani
            auto [lo, hi] = trains.equal_range(1415);
            ```

            Counting keys in `[a, b)` is `std::distance(m.lower_bound(a), m.lower_bound(b))`, which is O(log n + k) because tree iterators step one node at a time. The free `std::lower_bound` works on any sorted range, but on tree iterators each step is a single `++`, so it does O(n) work. Always use the member.

            ### multiset and multimap
            Duplicates are kept in insertion order among equals. `count(k)` is O(log n + count). Two erase calls look alike but differ:

            ```cpp
            std::multiset<int> ms{5, 5, 5, 7};
            ms.erase(ms.find(5));   // removes one 5
            ms.erase(5);            // removes all remaining 5s
            ```

            `multimap` has no `operator[]` (which value would it return?). A multiset is a handy sorted bag for sliding-window medians or "remove one occurrence" problems.

            ### Comparators and strict weak ordering
            The third template argument decides the order: `std::map<int, int, std::greater<>>` iterates from largest to smallest, which is exactly how an order book stores bids (best bid at `begin()`) while asks use the default `std::less`. A custom comparator must behave like `<`:
            - irreflexive: `comp(a, a)` is false;
            - transitive: `a < b` and `b < c` imply `a < c`;
            - equivalence (`!comp(a, b) && !comp(b, a)`) is transitive too.

            The container never uses `==`. Two keys are the same key when they are **equivalent**, so a case-insensitive comparator makes "Delhi" and "DELHI" one key. A comparator written with `<=` breaks irreflexivity: duplicates sneak into a `set`, `find` stops finding things, and the behaviour is undefined.

            `std::less<>` (the transparent comparator) also enables **heterogeneous lookup**: a `std::set<std::string, std::less<>>` can `find` a `std::string_view` or `const char*` without building a temporary `std::string`.

            ### map vs unordered_map
            Pick a tree when you need order: range queries, nearest key, min/max, iterating sorted output, or a guaranteed O(log n) worst case. Pick a hash map when you only need lookup by exact key.

            Use it when: you need sorted keys, ordered iteration or "first key at or after x" queries with stable iterators.
        """),
        interview=[
            card("How is std::map implemented, and what are its complexities?",
                 "As a self-balancing binary search tree, a red-black tree in all major libraries. Find, insert and erase are O(log n) worst case, iteration is in sorted order, and iterators stay valid except for erased elements.",
                 twists=["Why does inserting already-sorted keys not degrade std::map to O(n) per insert?",
                         "Which is faster for 10 million int lookups, std::map or a sorted std::vector with binary search, and why?"]),
            card("What does `m[key]` do if the key is missing?",
                 "It inserts `key` with a value-initialised mapped value (0 for int, empty string) and returns a reference to it. So it can't be used on a const map, needs a default-constructible value, and checking `if (m[k])` silently grows the map.",
                 twists=["A function takes `const std::map<std::string, int>&` and uses `m[name]`. What does the compiler say?"], trap=True),
            card("lower_bound vs upper_bound?",
                 "`lower_bound(k)` returns the first element not less than k (>= k); `upper_bound(k)` returns the first element greater than k. Together they bracket all elements equal to k, which is what `equal_range` returns.",
                 twists=["How do you find the largest key strictly less than k in a std::set?",
                         "Why is `std::lower_bound(s.begin(), s.end(), k)` on a set a performance bug?"], trap=True),
            card("What's a strict weak ordering and why does it matter?",
                 "The rule a comparator must follow: it acts like `<` (irreflexive, transitive, with transitive equivalence). Sets and maps decide that two keys are the same when neither compares less than the other. A comparator using `<=` violates this and gives undefined behaviour: duplicates, failed finds or crashes.",
                 twists=["You store points in a set with a comparator that compares only x. What happens to two points with the same x?"]),
            card("How do you remove just one copy of a value from a multiset?",
                 "`auto it = ms.find(v); if (it != ms.end()) ms.erase(it);`. `ms.erase(v)` removes every copy.",
                 twists=["Your sliding-window median code shrinks the window by more than one element sometimes. What's the likely bug?"], trap=True),
            card("How would you store an exchange order book's price levels?",
                 "Bids in `std::map<Price, Level, std::greater<>>` and asks in `std::map<Price, Level>`, so the best bid and best ask are both at `begin()` in O(1) and levels insert in O(log n). Latency-focused firms often replace this with arrays indexed by price tick or sorted vectors for cache locality.",
                 twists=["Why might an HFT firm avoid std::map for this despite its good complexity?"]),
        ],
        checks=[
            predict(r"""
                std::map<std::string, int> menu{{"dosa", 40}};
                if (menu["idli"] == 0) std::cout << "missing ";
                std::cout << menu.size() << '\n';
                """, ["missing 2", "missing 1", "1", "Error: std::out_of_range"], 0,
                    "Reading `menu[\"idli\"]` inserted `{\"idli\", 0}`, so the size grew to 2."),
            predict(r"""
                std::set<int> s{10, 20, 30, 40};
                std::cout << *s.lower_bound(20) << ' ' << *s.upper_bound(20) << ' ' << *s.lower_bound(25) << '\n';
                """, ["20 30 30", "20 20 30", "10 30 20", "20 30 20"], 0,
                    "lower_bound is the first key >= k, upper_bound the first key > k. For 25, the first key >= 25 is 30."),
            predict(r"""
                std::multiset<int> ms{5, 5, 5, 7};
                ms.erase(ms.find(5));
                std::cout << ms.size() << ' ';
                ms.erase(5);
                std::cout << ms.size() << '\n';
                """, ["3 1", "3 2", "1 1", "2 1"], 0,
                    "Erasing an iterator removes one element; erasing a value removes every equal element."),
            predict(r"""
                std::map<int, int, std::greater<>> bids{{101, 5}, {103, 2}, {102, 7}};
                std::cout << bids.begin()->first << ' ' << bids.rbegin()->first << '\n';
                """, ["103 101", "101 103", "101 102", "Error: CompileError"], 0,
                    "With `std::greater<>` the map is ordered high to low, so the best bid is at `begin()`."),
            predict(r"""
                std::map<std::string, int> stock{{"atta", 1}};
                auto [it, inserted] = stock.insert({"atta", 2});
                std::cout << inserted << ' ' << it->second << ' ';
                stock.insert_or_assign("atta", 3);
                std::cout << stock["atta"] << '\n';
                """, ["0 1 3", "1 2 3", "0 2 3", "1 1 1"], 0,
                    "`insert` leaves an existing key alone and returns false; `insert_or_assign` overwrites."),
            predict(r"""
                #include <iostream>
                #include <set>
                #include <string>
                #include <cctype>

                struct NoCase {
                    bool operator()(const std::string& a, const std::string& b) const {
                        return std::lexicographical_compare(a.begin(), a.end(), b.begin(), b.end(),
                            [](char x, char y) { return std::tolower(x) < std::tolower(y); });
                    }
                };

                int main() {
                    std::set<std::string, NoCase> cities{"Delhi", "DELHI", "Pune"};
                    std::cout << cities.size() << ' ' << *cities.begin() << '\n';
                }
                """, ["2 Delhi", "3 DELHI", "2 DELHI", "3 Delhi"], 0,
                    "Neither \"Delhi\" nor \"DELHI\" is less than the other under this comparator, so they're equivalent: the second is not inserted. The first one inserted stays."),
            predict(r"""
                const std::map<int, int> m{{1, 2}};
                std::cout << m[1] << '\n';
                """, ["Error: CompileError", "2", "0", "Error: std::out_of_range"], 0,
                    "`operator[]` may insert, so it isn't available on a const map. Use `m.at(1)` or `m.find(1)`."),
            fill("Fill in the blank so the program prints `30`.", r"""
                std::set<int> s{10, 20, 30};
                std::cout << *s.____(20) << '\n';
                """, ["upper_bound", "lower_bound", "find"], 0,
                 "`upper_bound(20)` is the first key strictly greater than 20; `lower_bound` and `find` both land on 20 itself.",
                 expect="30"),
            review("An AI wrote this comparator for a set of delivery slots. What's wrong?", r"""
                struct BySlot {
                    bool operator()(const Slot& a, const Slot& b) const {
                        return a.start <= b.start;
                    }
                };
                std::set<Slot, BySlot> booked;
                """, ["Line 3: `<=` is not a strict weak ordering; equal starts break the set (UB)",
                      "Line 2: the operator must not be const",
                      "Line 6: a set can't take a custom comparator",
                      "Nothing is wrong"], 0,
                     "With `<=`, `comp(a, a)` is true. The set can't tell equal keys apart, so duplicates get in and `find` fails. Use `<`, or compare a tuple with `std::tie`."),
            review("An AI wrote this to find the first exam score at or above the cut-off. What's the issue?", r"""
                std::set<int> scores = load_scores();      // a million entries
                auto it = std::lower_bound(scores.begin(), scores.end(), cutoff);
                """, ["Line 2: free std::lower_bound on set iterators walks node by node, O(n); use scores.lower_bound(cutoff)",
                      "Line 2: lower_bound doesn't work on a set at all",
                      "Line 1: sets can't hold a million entries",
                      "Nothing is wrong"], 0,
                     "The free function needs random-access iterators to jump; with bidirectional ones it does O(log n) comparisons but O(n) increments. The member is O(log n)."),
            scenario("An IRCTC-style app keeps today's departures in a `std::map<int, Train>` keyed by time (HHMM). A user asks for the first train leaving at or after 14:00. What's the right call?",
                     ["`departures.lower_bound(1400)`", "`departures.find(1400)`", "`departures[1400]`", "Loop from `begin()` until time >= 1400"], 0,
                     "`lower_bound` gives the first key >= 1400 in O(log n). `find` only matches exactly, and `[]` would insert a fake train."),
            order("Put the lines in order to print the first train at or after 14:00, `Rajdhani`.", [
                "std::map<int, std::string> trains{{930, \"Shatabdi\"}, {1415, \"Rajdhani\"}, {1800, \"Duronto\"}};",
                "auto it = trains.lower_bound(1400);",
                "if (it == trains.end()) std::cout << \"none\\n\";",
                "else std::cout << it->second << '\\n';",
            ], "Build the map, look up the first key >= 1400, then handle the 'nothing left today' case before dereferencing.", expect="Rajdhani"),
        ],
        hook=hook(
            "A std::map is a library's card catalogue kept in alphabetical drawers: you find any title by halving the drawers, and you can always ask for 'the first title after Ramayana'. A hash map is a coat check: instant, but the coats hang in no useful order.",
            "Tree means order and O(log n); use the member lower_bound.",
        ),
        docs="https://en.cppreference.com/w/cpp/container/map",
    ),
    # ------------------------------------------------------------------ unordered
    topic(
        "cpp-stl-unordered", "unordered_map and hashing", "interview", 3, 5, 30,
        covers=[
            "buckets, separate chaining, load factor, rehashing",
            "average O(1), worst-case O(n)",
            "rehash invalidates iterators, not references",
            "custom hash functions, operator==, and hashing pairs",
            "anti-hash tests in contests and splitmix64 with a random seed",
            "iteration order is unspecified",
            "reserve to avoid rehashes",
            "why open-addressing tables (absl, boost) are faster",
        ],
        brief=md(r"""
            - `std::unordered_map` is a hash table: `hash(key) % bucket_count` picks a **bucket**, and each bucket chains the nodes that landed there.
            - Lookup, insert and erase are **O(1) on average, O(n) worst case** when many keys share a bucket.
            - **Load factor** = `size() / bucket_count()`. Past `max_load_factor()` (default 1.0) the table **rehashes**: more buckets, every node redistributed.
            - Rehashing invalidates **iterators**, but references and pointers to elements stay valid.
            - `reserve(n)` sizes the buckets for n elements up front, so no rehash happens while you fill it.
            - A key type needs a hash and `==`. There is no `std::hash` for `std::pair`: write one.
            - Iteration order is unspecified and can change after any insert.
            - **Trap:** in contests, `std::hash<long long>` is the identity, so crafted inputs force every key into one bucket and your O(n) solution times out.
        """),
        deep=md(r"""
            ### How the table is built
            The standard's interface (buckets you can inspect, `local_iterator`s, references that survive a rehash) effectively requires **separate chaining**: each element is a heap node, and each bucket leads to the nodes whose hash maps to it. libstdc++ links all nodes in one singly linked list and keeps, per bucket, a pointer to the node just before that bucket's first node, which makes whole-table iteration fast.

            To find a key: compute `std::hash<K>{}(key)`, reduce it to a bucket index (libstdc++ uses `hash % bucket_count` with a prime bucket count), then walk that bucket comparing keys with `==`. If the hash spreads keys evenly, each bucket holds about `load_factor` nodes, so the walk is O(1) on average.

            ### Load factor and rehashing
            ```cpp
            std::unordered_map<std::string, int> m;
            m.max_load_factor();      // 1.0 by default
            m.reserve(100'000);       // enough buckets for 100k elements at that load factor
            ```

            When an insert would push `size() / bucket_count()` above `max_load_factor()`, the table allocates a larger bucket array (roughly double, then the next prime) and relinks every node into its new bucket: O(n) for that insert, amortised O(1) overall, like `vector` growth. Nodes don't move in memory, so **references and pointers stay valid**, but iterators are invalidated and the iteration order changes. `reserve(n)` (equivalent to `rehash(ceil(n / max_load_factor()))`) removes the rehashes entirely when you know the size, which often speeds up loading by 2x or more.

            ### Worst case and why it's real
            If every key lands in the same bucket, each operation scans a chain of n nodes: O(n) per lookup, O(n²) to insert n keys. That happens when the hash is poor (`return 0;`, or `x ^ y` for pairs) or when someone picks keys deliberately.

            ### Anti-hash tests in contests
            libstdc++'s `std::hash` for integers returns the value itself, and its bucket counts come from a fixed table of primes. On platforms like Codeforces, where other contestants can submit tests against your solution, an attacker inserts many multiples of one of those primes. They all land in bucket 0, and an `unordered_map` solution that looked O(n) becomes O(n²) and times out. The fix is a hash the attacker can't predict: mix the bits with **splitmix64** and add a seed chosen at run time.

            ```cpp
            struct SplitMix64 {
                static std::uint64_t mix(std::uint64_t x) {
                    x += 0x9e3779b97f4a7c15ULL;
                    x = (x ^ (x >> 30)) * 0xbf58476d1ce4e5b9ULL;
                    x = (x ^ (x >> 27)) * 0x94d049bb133111ebULL;
                    return x ^ (x >> 31);
                }
                std::size_t operator()(std::uint64_t x) const {
                    static const std::uint64_t seed =
                        std::chrono::steady_clock::now().time_since_epoch().count();
                    return mix(x + seed);
                }
            };
            std::unordered_map<long long, int, SplitMix64> freq;
            ```

            The same idea protects servers: a web framework that hashes user-supplied keys with a predictable function can be knocked over by "hash flooding", which is why many languages randomise string hashing per process.

            ### Custom keys
            A key needs a hash function object and equality. For a struct, default `==` (C++20) and write a hasher whose `operator()` is `const`:

            ```cpp
            struct Point {
                int x, y;
                bool operator==(const Point&) const = default;
            };
            struct PointHash {
                std::size_t operator()(const Point& p) const {
                    std::uint64_t packed = (std::uint64_t(std::uint32_t(p.x)) << 32) | std::uint32_t(p.y);
                    return std::hash<std::uint64_t>{}(packed);
                }
            };
            std::unordered_set<Point, PointHash> visited;
            ```

            Packing two 32-bit ints into one 64-bit value is collision-free. For general fields, combine hashes with a mixing step (for example `seed ^= h + 0x9e3779b9 + (seed << 6) + (seed >> 2)`), never plain `h1 ^ h2`: that maps `(a, b)` and `(b, a)` to the same value and every `(x, x)` to 0. Hash must agree with equality: equal keys must give equal hashes.

            ### Order and performance
            Never rely on iteration order, even if a test run looks sorted for small ints (identity hash plus small keys often does). If you need sorted output, copy the keys into a vector and sort, or use `std::map`.

            Each element is its own node, so the standard table pays an allocation per insert and a pointer chase per lookup. Open-addressing tables such as `absl::flat_hash_map` and `boost::unordered_flat_map` store elements in one flat array and are often 2-3x faster; they can do this because they give up the reference stability the standard promises. In contests, `__gnu_pbds::gp_hash_table` is a similar fast option.

            Use it when: you need lookup by exact key, don't care about order, and have a good hash.
        """),
        interview=[
            card("How does std::unordered_map work internally?",
                 "It hashes the key, reduces the hash to a bucket index, and keeps a chain of nodes per bucket. When size/bucket_count exceeds max_load_factor (1.0 by default) it rehashes into more buckets. Average O(1), worst case O(n) when keys collide.",
                 twists=["What exactly makes the worst case O(n), and how could an attacker trigger it?",
                         "After 1 million inserts, how many rehashes happened, roughly, if you didn't call reserve?"]),
            card("What does a rehash invalidate?",
                 "All iterators, and it changes the iteration order. References and pointers to elements stay valid because nodes aren't moved, only relinked into new buckets.",
                 twists=["You stored `int* p = &m[42];` and then inserted a million keys. Is `*p` still safe?"], trap=True),
            card("How do you use a pair or struct as a key?",
                 "Provide a hash functor with a const `operator()` and equality (`operator==`, which C++20 can default). For two ints, pack them into one 64-bit value and hash that; otherwise combine field hashes with a mixing formula, not plain XOR.",
                 twists=["Why is `hash(a) ^ hash(b)` a bad hash for `pair<int, int>`?",
                         "`std::unordered_set<std::pair<int, int>> s;` What does the compiler say?"], trap=True),
            card("Your Codeforces solution with unordered_map got hacked with TLE. Why, and how do you fix it?",
                 "Integer keys hash to themselves and the bucket counts are known primes, so a hacker chose keys that all collide and every operation went O(n). Use a custom hash (splitmix64 plus a run-time seed), or switch to std::map for a guaranteed O(log n).",
                 twists=["Would calling `reserve` beforehand stop the hack?"]),
            card("map or unordered_map?",
                 "unordered_map for pure key lookups with a good hash: average O(1). map when you need ordered iteration, range or nearest-key queries, or guaranteed O(log n) worst case. For small sizes or read-heavy data a sorted vector often beats both.",
                 twists=["Your leaderboard must print the top 10 after every update. Which container, and why not unordered_map?"]),
            card("Why are absl::flat_hash_map and similar tables faster than std::unordered_map?",
                 "They use open addressing in one contiguous array, so there's no allocation per element and lookups touch fewer cache lines. The standard container can't do that because it guarantees reference stability across rehashes and exposes a bucket interface.",
                 twists=["What do you lose when switching a codebase to flat_hash_map?"]),
        ],
        checks=[
            predict(r"""
                std::unordered_set<std::pair<int, int>> seen;
                seen.insert({1, 2});
                std::cout << seen.size() << '\n';
                """, ["Error: CompileError", "1", "0", "Error: RuntimeError"], 0,
                    "The standard library has no `std::hash<std::pair<int, int>>`, so the set can't be instantiated. Supply your own hasher."),
            predict(r"""
                std::unordered_map<int, int> m;
                m.reserve(100);
                std::cout << (m.bucket_count() >= 100) << ' ' << m.size() << '\n';
                """, ["1 0", "0 0", "1 100", "0 100"], 0,
                    "`reserve(100)` makes enough buckets for 100 elements at the max load factor of 1.0; it doesn't add elements."),
            predict(r"""
                std::unordered_map<int, int> m;
                m[1] = 100;
                int& r = m[1];
                for (int i = 2; i <= 1000; ++i) m[i] = i;
                r += 1;
                std::cout << m[1] << '\n';
                """, ["101", "100", "1", "Error: RuntimeError"], 0,
                    "Many rehashes happened, but nodes are only relinked, never moved, so the reference is still valid."),
            predict(r"""
                std::unordered_map<std::string, int> m{{"chai", 10}};
                std::cout << (m.find("lassi") == m.end()) << ' ' << m.size() << ' ';
                std::cout << m["lassi"] << ' ' << m.size() << '\n';
                """, ["1 1 0 2", "1 1 0 1", "0 1 0 2", "1 2 0 2"], 0,
                    "`find` only looks; `operator[]` inserts the missing key with value 0, so the size becomes 2. Since C++17 the operands of `<<` are evaluated left to right."),
            predict(r"""
                std::unordered_map<int, int> m;
                std::cout << m.max_load_factor() << ' ' << m.load_factor() << '\n';
                """, ["1 0", "0.75 0", "1 1", "0.5 0"], 0,
                    "The default maximum load factor is 1.0 (printed as 1), and an empty table has load factor 0. 0.75 is Java's HashMap default, not C++'s."),
            predict(r"""
                #include <cstdint>
                #include <iostream>
                #include <string>
                #include <unordered_map>

                struct Point {
                    int x, y;
                    bool operator==(const Point&) const = default;
                };
                struct PointHash {
                    std::size_t operator()(const Point& p) const {
                        std::uint64_t packed = (std::uint64_t(std::uint32_t(p.x)) << 32) | std::uint32_t(p.y);
                        return std::hash<std::uint64_t>{}(packed);
                    }
                };

                int main() {
                    std::unordered_map<Point, std::string, PointHash> shops{{{2, 3}, "kirana"}};
                    std::cout << shops.at({2, 3}) << ' ' << shops.count({3, 2}) << '\n';
                }
                """, ["kirana 0", "kirana 1", "Error: CompileError", "Error: std::out_of_range"], 0,
                    "Packing x and y into one 64-bit value keeps (2, 3) and (3, 2) distinct, and the defaulted `==` compares both fields."),
            fill("Fill in the blank so the program compiles and prints `2`.", r"""
                #include <cstdint>
                #include <iostream>
                #include <unordered_set>
                #include <utility>

                struct PairHash {
                    std::size_t operator()(const std::pair<int, int>& p) const {
                        return std::hash<std::uint64_t>{}((std::uint64_t(std::uint32_t(p.first)) << 32) | std::uint32_t(p.second));
                    }
                };

                int main() {
                    std::unordered_set<std::pair<int, int>, ____> seen{{1, 2}, {2, 1}, {1, 2}};
                    std::cout << seen.size() << '\n';
                }
                """, ["PairHash", "std::hash<std::pair<int, int>>", "std::less<std::pair<int, int>>"], 0,
                 "Only the custom `PairHash` exists. There's no standard hash for pairs, and `std::less` is a comparator, not a hasher. (1, 2) and (2, 1) are different keys, so the size is 2.",
                 expect="2"),
            review("An AI wrote this hash for grid cells (row, col). What's the problem?", r"""
                struct CellHash {
                    std::size_t operator()(const std::pair<int, int>& c) const {
                        return std::hash<int>{}(c.first) ^ std::hash<int>{}(c.second);
                    }
                };
                """, ["Line 3: XOR makes (a, b) and (b, a) collide and every (x, x) hash to 0",
                      "Line 2: operator() must not be const",
                      "Line 3: std::hash<int> doesn't exist",
                      "Nothing is wrong"], 0,
                     "On a square grid this piles the whole diagonal into one bucket and pairs up mirrored cells. Pack both ints into 64 bits, or mix with a proper combine step."),
            review("An AI submitted this to a contest where other players can add hack tests. Which risk is real?", r"""
                std::unordered_map<long long, int> cnt;
                for (long long x : a) ++cnt[x];
                long long pairs = 0;
                for (auto& [v, c] : cnt) pairs += 1LL * c * (c - 1) / 2;
                """, ["Line 1: the default integer hash is predictable, so crafted keys can make it O(n²) and time out",
                      "Line 4: structured bindings don't work on maps",
                      "Line 2: `++cnt[x]` throws if x is missing",
                      "Nothing is wrong"], 0,
                     "`std::hash<long long>` is the identity in libstdc++. Use a splitmix64-based hash with a random seed, or `std::map`."),
            concept("Which statement about iterating a `std::unordered_map` is true?",
                    ["The order is unspecified and may change after inserts", "Keys come out sorted", "Keys come out in insertion order", "The order is fixed for a given set of keys on every compiler"], 0,
                    "Order depends on hash values, bucket count and insertion history. Small integer keys can look sorted by accident; never rely on it."),
            scenario("A Zomato-style service loads 5 million restaurant ids into an unordered_map at startup, and profiling shows a third of the load time in rehashing. What's the first fix?",
                     ["Call `reserve(5'000'000)` before inserting", "Switch to `std::map`", "Lower `max_load_factor` to 0.1", "Insert keys in sorted order"], 0,
                     "Reserving once creates all the buckets up front, so no rehash happens during the load. A tiny load factor would waste memory."),
            order("Put the lines in order to count team votes and print the winner, `MI 3`.", [
                "std::unordered_map<std::string, int> votes;",
                "for (const char* team : {\"MI\", \"CSK\", \"MI\", \"RCB\", \"MI\"}) ++votes[team];",
                "auto best = std::max_element(votes.begin(), votes.end(), [](const auto& a, const auto& b) { return a.second < b.second; });",
                "std::cout << best->first << ' ' << best->second << '\\n';",
            ], "Declare the map, count with `operator[]` (missing keys start at 0), find the entry with the largest count, then print it. The unique maximum makes the result independent of iteration order.", expect="MI 3"),
        ],
        hook=hook(
            "An unordered_map is a railway parcel office with numbered shelves. A clerk turns your parcel's label into a shelf number, so fetching is instant, unless a prankster labels a thousand parcels to land on the same shelf.",
            "Hashing is O(1) only while keys spread out: reserve, and never trust a predictable hash with hostile input.",
        ),
        docs="https://en.cppreference.com/w/cpp/container/unordered_map",
    ),
    # ------------------------------------------------------------------ adapters
    topic(
        "cpp-stl-adapters", "stack, queue, priority_queue", "core", 3, 4, 25,
        covers=[
            "adapters over underlying containers (deque, vector, list)",
            "push, pop, top/front; pop returns void",
            "priority_queue is a max-heap by default",
            "min-heap with greater<>",
            "custom comparators for structs: true means lower priority",
            "heap algorithms: make_heap, push_heap, pop_heap, sort_heap",
            "no iteration or decrease-key; lazy deletion in Dijkstra",
        ],
        brief=md(r"""
            - Adapters wrap a container and expose a narrow interface. `stack` and `queue` use `deque` by default; `priority_queue` uses `vector`.
            - `stack`: `push`, `top`, `pop` (LIFO). `queue`: `push` at the back, `front`, `pop` from the front (FIFO).
            - `pop()` returns `void`. Read `top()`/`front()` first. Calling them on an empty adapter is UB.
            - `priority_queue<int>` is a **max-heap**: `top()` is the largest. Push and pop are O(log n), `top` is O(1).
            - Min-heap: `std::priority_queue<int, std::vector<int>, std::greater<int>>`.
            - The comparator returns true when its first argument has **lower** priority (sits below).
            - `<algorithm>` has the same heap on a plain vector: `make_heap` (O(n)), `push_heap`, `pop_heap`.
            - **Trap:** there's no iteration and no decrease-key. Dijkstra pushes a new entry and skips stale ones when popped.
        """),
        deep=md(r"""
            ### Adapters, not containers
            `std::stack<T, C>`, `std::queue<T, C>` and `std::priority_queue<T, C, Compare>` hold an underlying container `C` (a protected member named `c`) and forward a few operations to it. That restriction is the point: a `stack` can't be indexed, so nobody accidentally treats it as a vector.

            - `stack` needs `back`, `push_back`, `pop_back`: `deque` (default), `vector` or `list` all work.
            - `queue` needs `front`, `push_back`, `pop_front`: `deque` (default) or `list`, not `vector`.
            - `priority_queue` needs random access: `vector` (default) or `deque`.

            ```cpp
            std::stack<int> s;  s.push(1); s.push(2);
            std::queue<int> q;  q.push(1); q.push(2);
            std::cout << s.top() << q.front();     // 21
            s.pop();                                // returns void
            ```

            `pop` returns `void` for exception safety: returning the removed element by value could throw while copying it, after it was already removed, losing it. So the pattern is always "read, then pop". There's no `clear()`; assign an empty adapter (`q = {};`).

            ### priority_queue is a binary heap
            Inside is a vector arranged as an implicit binary tree: the children of index i sit at 2i+1 and 2i+2, and every parent is at least as large as its children. `top()` reads index 0 in O(1); `push` appends and sifts up, `pop` swaps the root with the last element, removes it and sifts down, each O(log n). Building from a range with the constructor is O(n).

            ```cpp
            std::priority_queue<int> pq;
            for (int x : {3, 1, 4, 1, 5}) pq.push(x);
            while (!pq.empty()) { std::cout << pq.top() << ' '; pq.pop(); }   // 5 4 3 1 1
            ```

            ### Min-heaps and custom priorities
            The comparator answers "should `a` sit below `b`?" With the default `std::less`, smaller values sink and the largest is on top. Flip it with `std::greater` for a min-heap:

            ```cpp
            std::priority_queue<int, std::vector<int>, std::greater<int>> minq;
            ```

            For structs, write the comparator in terms of "lower priority":

            ```cpp
            struct Cab { int eta_min; std::string driver; };
            auto later = [](const Cab& a, const Cab& b) { return a.eta_min > b.eta_min; };
            std::priority_queue<Cab, std::vector<Cab>, decltype(later)> nearest(later);
            ```

            Here a cab with a larger ETA ranks lower, so the nearest cab is on top. Pairs and tuples compare lexicographically, so `priority_queue<std::pair<int, int>>` orders by `first`, then `second`, and pushing `{-dist, node}` is a common contest trick for a min-heap without writing `greater`. The heap isn't stable: equal-priority elements come out in no guaranteed order. Add a sequence number as a tie-breaker when order matters (order matching by price, then time).

            ### Heap algorithms on a vector
            The same operations exist as free functions, useful when you also need to see all elements or reuse the buffer:

            ```cpp
            std::vector<int> v{3, 1, 4, 1, 5};
            std::make_heap(v.begin(), v.end());   // O(n); v.front() == 5
            v.push_back(9); std::push_heap(v.begin(), v.end());
            std::pop_heap(v.begin(), v.end());    // largest moved to v.back()
            v.pop_back();
            std::sort_heap(v.begin(), v.end());   // ascending: heapsort
            ```

            ### What's missing: iteration, erase and decrease-key
            You can't iterate, search, erase an arbitrary element or lower an element's key. Workarounds:
            - **Lazy deletion:** push the updated entry and, when popping, skip entries that are out of date. This is how Dijkstra is written with `priority_queue`:

            ```cpp
            while (!pq.empty()) {
                auto [d, u] = pq.top(); pq.pop();
                if (d > dist[u]) continue;        // stale entry
                for (auto [v, w] : adj[u])
                    if (dist[u] + w < dist[v]) { dist[v] = dist[u] + w; pq.push({dist[v], v}); }
            }
            ```

            The heap can hold up to E entries, so the run time is O(E log E), which is O(E log V).
            - **`std::set` as a heap:** `begin()` is the minimum, `erase` any element in O(log n), so decrease-key is erase plus insert.
            - **Indexed heap:** a hand-written heap that tracks each item's position, when memory and constants matter.

            Use it when: you need "next by priority" (scheduling, Dijkstra, top-k, merging k sorted lists), LIFO (undo, matching brackets, DFS) or FIFO (BFS, task queues).
        """),
        interview=[
            card("Is std::priority_queue a min-heap or a max-heap? How do you get the other one?",
                 "Max-heap by default: `top()` is the largest, because the default comparator is `std::less`. For a min-heap pass `std::greater<T>` as the third template argument (with the container as the second), or push negated values.",
                 twists=["Why does passing `std::greater` produce a *min*-heap when greater sounds like 'biggest first'?"], trap=True),
            card("Why does `pop()` return void?",
                 "For exception safety. If `pop` removed the element and then returned it by value, a copy that throws would lose the element for good. Splitting it into `top()` and `pop()` lets you copy first and remove only after the copy succeeded.",
                 twists=["Write the two lines that take the front of a queue into a variable and remove it."]),
            card("How do you do decrease-key with std::priority_queue?",
                 "You can't directly. Push a new entry with the new key and skip outdated entries when they're popped (lazy deletion), or use a `std::set` of (key, item) where you erase and reinsert, or write an indexed heap.",
                 twists=["Dijkstra with lazy deletion: what's the maximum size the heap can reach, and the resulting complexity?"]),
            card("Find the k largest elements of a stream of n numbers.",
                 "Keep a min-heap of size k: push each element, and pop when the size exceeds k. The heap's top is the k-th largest. O(n log k) time, O(k) memory, and it works on a stream you can't store.",
                 twists=["Why a min-heap for the k largest and not a max-heap?",
                         "If all n numbers are already in memory, what's faster than a heap?"]),
            card("What's the complexity of building a heap from n elements?",
                 "O(n) with `std::make_heap` or the range constructor, because sifting down from the middle does little work on most nodes. Pushing n elements one by one is O(n log n).",
                 twists=["Prove roughly why bottom-up heap construction is linear."]),
        ],
        checks=[
            predict(r"""
                std::priority_queue<int> pq;
                for (int x : {3, 1, 4, 1, 5}) pq.push(x);
                while (!pq.empty()) { std::cout << pq.top() << ' '; pq.pop(); }
                std::cout << '\n';
                """, ["5 4 3 1 1", "1 1 3 4 5", "3 1 4 1 5", "5 1 4 1 3"], 0,
                    "The default priority_queue is a max-heap, so it pops from largest to smallest."),
            predict(r"""
                std::priority_queue<int, std::vector<int>, std::greater<int>> pq;
                for (int x : {3, 1, 4, 1}) pq.push(x);
                std::cout << pq.top() << ' ';
                pq.pop();
                std::cout << pq.top() << ' ' << pq.size() << '\n';
                """, ["1 1 3", "4 3 3", "1 3 3", "3 1 3"], 0,
                    "With `std::greater` the smallest is on top. Both 1s are kept, so after one pop the top is still 1."),
            predict(r"""
                #include <iostream>
                #include <queue>
                #include <string>
                #include <vector>

                struct Cab { int eta_min; std::string driver; };

                int main() {
                    auto later = [](const Cab& a, const Cab& b) { return a.eta_min > b.eta_min; };
                    std::priority_queue<Cab, std::vector<Cab>, decltype(later)> nearest(later);
                    nearest.push({7, "Ravi"});
                    nearest.push({2, "Meena"});
                    nearest.push({5, "Arjun"});
                    std::cout << nearest.top().driver << '\n';
                }
                """, ["Meena", "Ravi", "Arjun", "Error: CompileError"], 0,
                    "The comparator says a cab with a bigger ETA has lower priority, so the 2-minute cab is on top."),
            predict(r"""
                std::stack<int> s;
                std::queue<int> q;
                for (int x : {1, 2, 3}) { s.push(x); q.push(x); }
                std::cout << s.top() << ' ' << q.front() << ' ' << q.back() << '\n';
                """, ["3 1 3", "1 3 3", "3 3 1", "1 1 3"], 0,
                    "A stack hands back the last thing pushed (LIFO); a queue's front is the first (FIFO) and its back the last."),
            predict(r"""
                std::stack<int> s;
                s.push(4);
                int x = s.pop();
                std::cout << x << '\n';
                """, ["Error: CompileError", "4", "0", "Error: RuntimeError"], 0,
                    "`pop()` returns void, so it can't initialise an int. Read `s.top()` first, then call `pop()`."),
            predict(r"""
                std::vector<int> v{3, 1, 4, 1, 5};
                std::make_heap(v.begin(), v.end());
                std::cout << v.front() << ' ';
                std::pop_heap(v.begin(), v.end());
                std::cout << v.back() << ' ';
                v.pop_back();
                std::cout << v.front() << '\n';
                """, ["5 5 4", "5 1 4", "3 5 1", "5 4 3"], 0,
                    "`make_heap` puts the max at the front; `pop_heap` swaps it to the back and re-heaps the rest, so the new front is 4."),
            predict(r"""
                std::priority_queue<std::pair<int, std::string>> pq;
                pq.push({2, "b"});
                pq.push({2, "a"});
                pq.push({1, "z"});
                std::cout << pq.top().first << ' ' << pq.top().second << '\n';
                """, ["2 b", "2 a", "1 z", "Error: CompileError"], 0,
                    "Pairs compare by `first`, then `second`. Among the two with priority 2, \"b\" > \"a\", so it is on top of a max-heap."),
            fill("Fill in the blank so the program prints the smallest fare first: `60`.", r"""
                std::priority_queue<int, std::vector<int>, ____> fares;
                for (int f : {120, 60, 90}) fares.push(f);
                std::cout << fares.top() << '\n';
                """, ["std::greater<int>", "std::less<int>", "std::deque<int>"], 0,
                 "`std::greater` turns the heap into a min-heap. `std::less` is the default max-heap (120), and a container isn't a comparator.",
                 expect="60"),
            review("An AI wrote this to always assign the nearest delivery partner. What's wrong?", r"""
                auto cmp = [](const Rider& a, const Rider& b) { return a.distance_km < b.distance_km; };
                std::priority_queue<Rider, std::vector<Rider>, decltype(cmp)> riders(cmp);
                // ... push riders ...
                Rider chosen = riders.top();
                """, ["Line 1: with `<` the farthest rider is on top; use `>` for nearest first",
                      "Line 2: a lambda can't be a comparator",
                      "Line 4: top() returns void",
                      "Nothing is wrong"], 0,
                     "priority_queue puts the element that is NOT less than the others on top. `<` gives a max-heap on distance, which is the farthest rider."),
            review("An AI wrote this BFS over a metro map. What happens?", r"""
                std::queue<int> q;
                q.push(start);
                seen[start] = true;
                while (!q.empty()) {
                    int u = q.front();
                    for (int v : adj[u]) if (!seen[v]) { seen[v] = true; q.push(v); }
                }
                """, ["Line 5: the front is never popped, so the loop never ends",
                      "Line 3: seen must be set when popping, not pushing",
                      "Line 1: BFS needs a stack",
                      "Nothing is wrong"], 0,
                     "Without `q.pop()` after reading the front, `u` is the start station forever. Marking `seen` when pushing (line 3, line 6) is correct and avoids duplicates."),
            scenario("Your Dijkstra on a city road graph finds a shorter path to a junction that's already in the priority_queue with an old distance. What do you do?",
                     ["Push the new (distance, junction) pair and skip stale entries when they're popped", "Search the heap and edit the old entry",
                      "Rebuild the whole heap from scratch", "Ignore the shorter path"], 0,
                     "priority_queue has no decrease-key. Lazy deletion keeps O(E log V): when popped, an entry whose distance is larger than `dist[u]` is skipped."),
            order("Put the lines in order to keep the top 3 scores in a min-heap and print the 3rd highest, `88`.", [
                "std::priority_queue<int, std::vector<int>, std::greater<int>> top3;",
                "for (int s : {70, 95, 60, 88, 99}) {",
                "    top3.push(s);",
                "    if (top3.size() > 3) top3.pop();",
                "}",
                "std::cout << top3.top() << '\\n';",
            ], "Push each score, and when the heap holds 4, drop the smallest. What's left is the top 3, with the 3rd highest on top.", expect="88"),
        ],
        hook=hook(
            "A stack is a pile of plates, a queue is the line at a ticket counter, and a priority_queue is a hospital emergency room: the most urgent patient goes next, whoever arrived first.",
            "pop returns nothing; priority_queue is max-first; greater makes it min-first.",
        ),
        docs="https://en.cppreference.com/w/cpp/container/priority_queue",
    ),
    # ------------------------------------------------------------------ iterators
    topic(
        "cpp-stl-iterators", "Iterators and iterator invalidation", "interview", 3, 5, 30,
        covers=[
            "iterator categories: input, output, forward, bidirectional, random access, contiguous",
            "which container gives which category, and which algorithms need which",
            "begin/end, rbegin/rend and base(), cbegin/cend",
            "std::next, prev, advance, distance and their cost",
            "invalidation rules per container",
            "inserters and stream iterators",
            "writing a simple custom iterator",
            "ranges, views and sentinels (C++20)",
        ],
        brief=md(r"""
            - An iterator is a generalised pointer: `*it` reads, `++it` moves. Algorithms take iterator pairs `[first, last)`, where `last` is one past the end.
            - Categories, weakest to strongest: **input/output** (one pass), **forward** (multi-pass), **bidirectional** (`--`), **random access** (`it + n`, `<`), **contiguous** (adjacent in memory, C++20).
            - vector/array/string: contiguous. deque: random access. list, map, set: bidirectional. forward_list, unordered containers: forward.
            - `std::sort` needs random access, so it won't compile on a list. `std::next`/`distance` are O(1) only for random access.
            - `rbegin()` walks backwards; `r.base()` points one element after `r`.
            - `back_inserter(v)` turns writes into `push_back`; `istream_iterator`/`ostream_iterator` read and write streams.
            - C++20 ranges let `end` be a different type (a **sentinel**) and views compose lazily.
            - **Trap:** using an iterator after the container was modified in a way that invalidates it.
        """),
        deep=md(r"""
            ### One interface for every container
            Algorithms don't know about containers; they know about iterators. `std::find(first, last, x)` works on a vector, a list, a set or a stream because each provides iterators with the operations `find` needs. Ranges are half-open, `[first, last)`: `last` is never dereferenced, an empty range has `first == last`, and the length is `last - first`.

            ### Categories
            - **Input:** read once, move forward (`std::istream_iterator`). Copying it doesn't let you replay the input.
            - **Output:** write once, move forward (`std::ostream_iterator`, `std::back_inserter`).
            - **Forward:** multi-pass reading (`forward_list`, `unordered_map`).
            - **Bidirectional:** also `--it` (`list`, `map`, `set`).
            - **Random access:** `it + n`, `it[n]`, `it2 - it1`, `<`, all O(1) (`deque`).
            - **Contiguous (C++20):** random access with elements adjacent in memory, so `&*it` is a real pointer (`vector`, `array`, `string`, C arrays).

            Each algorithm names the weakest category it accepts. `std::sort`, `std::nth_element` and the heap functions need random access; `std::reverse` needs bidirectional; `std::find` takes input iterators. That's why lists have member `sort` and why maps have member `lower_bound`.

            `std::advance(it, n)`, `std::next(it, n)`, `std::prev(it, n)` and `std::distance(a, b)` are O(1) for random-access iterators and O(n) for the rest, which quietly turns innocent loops quadratic.

            ### Reverse and const iterators
            `rbegin()` refers to the last element, `rend()` to one before the first. A reverse iterator stores the forward iterator one position to its right, which `base()` returns: `*r` is `*(r.base() - 1)`. That matters when you erase via a reverse iterator: `v.erase(std::next(r).base())` removes the element `r` refers to. `cbegin()`/`cend()` give `const_iterator`s, which can't modify elements; prefer them in read-only code.

            ### Invalidation, summarised
            - **vector / string:** growth invalidates all; insert/erase invalidate from the position onward.
            - **deque:** end insertions invalidate iterators (not references); middle changes invalidate all.
            - **list, forward_list, map, set, multimap, multiset:** only iterators to erased elements.
            - **unordered containers:** a rehash invalidates all iterators (not references); erase invalidates only the erased element.

            The erase loop that works for every container uses the iterator `erase` returns:

            ```cpp
            for (auto it = m.begin(); it != m.end(); ) {
                if (it->second == 0) it = m.erase(it);
                else ++it;
            }
            ```

            ### Inserters and stream iterators
            Algorithms write through iterators but never grow a container. Writing to `out.begin()` of an empty vector is UB; an **insert iterator** turns each assignment into an insertion:

            ```cpp
            std::vector<int> evens;
            std::copy_if(v.begin(), v.end(), std::back_inserter(evens), [](int x) { return x % 2 == 0; });
            ```

            `std::front_inserter` calls `push_front` (deque, list), and `std::inserter(c, pos)` calls `insert` (also works for sets). Stream iterators connect algorithms to I/O:

            ```cpp
            std::istringstream in("10 20 30");
            int total = std::accumulate(std::istream_iterator<int>(in), std::istream_iterator<int>(), 0);   // 60
            std::copy(v.begin(), v.end(), std::ostream_iterator<int>(std::cout, " "));
            ```

            A default-constructed `istream_iterator` is the end-of-stream marker. Beware the **most vexing parse**: `std::vector<int> v(std::istream_iterator<int>(in), std::istream_iterator<int>());` declares a function named `v`. Name the iterators first or use braces.

            ### A custom iterator
            For range-for you need `begin()`/`end()` returning something with `*`, prefix `++` and `!=`. To work with standard algorithms, also give it the member types and both increments:

            ```cpp
            struct Countdown {
                int from;
                struct iterator {
                    using value_type = int;
                    using difference_type = std::ptrdiff_t;
                    int n;
                    int operator*() const { return n; }
                    iterator& operator++() { --n; return *this; }
                    iterator operator++(int) { iterator t = *this; --n; return t; }
                    bool operator==(const iterator&) const = default;
                };
                iterator begin() const { return {from}; }
                iterator end() const { return {0}; }
            };
            for (int x : Countdown{3}) std::cout << x;   // 321
            ```

            That type satisfies `std::forward_iterator`; generators, tree walkers and paginated API readers are written the same way.

            ### Ranges and sentinels (C++20)
            `std::ranges::sort(v)` takes the container itself, checks iterator requirements with concepts (clearer errors), and supports **projections**: `std::ranges::sort(people, {}, &Person::age)` sorts by age. The end of a range may be a **sentinel** of a different type, such as `std::unreachable_sentinel` or "stop at the null character", so algorithms no longer need a real end iterator. **Views** are lazy, cheap-to-copy ranges that compose with `|`:

            ```cpp
            for (int x : std::views::iota(1) | std::views::filter([](int x) { return x % 3 == 0; }) | std::views::take(3))
                std::cout << x << ' ';   // 3 6 9
            ```

            Nothing is computed until the loop pulls values, so an infinite `iota` is fine. A view doesn't own its data: a view over a destroyed vector dangles.

            Use it when: you write generic code, pass ranges to algorithms, or debug "works until I insert something" crashes.
        """),
        interview=[
            card("What are the iterator categories, and which does each container provide?",
                 "Input and output (single pass), forward, bidirectional, random access and contiguous (C++20). vector, array and string are contiguous; deque is random access; list, map and set are bidirectional; forward_list and the unordered containers are forward.",
                 twists=["Why does `std::sort(l.begin(), l.end())` fail to compile for a std::list?",
                         "Is a deque iterator contiguous? What would break if you assumed it was?"], trap=True),
            card("Which operations invalidate iterators for vector, deque, list and unordered_map?",
                 "vector: reallocation invalidates all, otherwise insert/erase invalidate from the point onward. deque: any insert invalidates iterators (end inserts keep references). list: only erased elements. unordered_map: rehash invalidates all iterators but not references; erase only the erased element.",
                 twists=["Which containers let you keep an iterator to element A while inserting a million other elements?"]),
            card("How do you erase elements while iterating?",
                 "Use the iterator `erase` returns: `it = c.erase(it);` and only increment when you didn't erase. For vectors and other sequences prefer C++20 `std::erase_if(c, pred)`, which also works for maps and sets.",
                 twists=["Is `m.erase(it++);` correct for a std::map? For a std::vector?"]),
            card("What does `reverse_iterator::base()` return?",
                 "The underlying forward iterator, which points one element to the right of the reverse iterator's element: `&*r == &*(r.base() - 1)`. To erase the element a reverse iterator refers to, erase `std::next(r).base()`.",
                 twists=["`auto r = v.rbegin();` Which element does `r.base()` refer to?"], trap=True),
            card("What's a sentinel in C++20 ranges, and why is it useful?",
                 "An end marker whose type differs from the iterator's, compared with `==`. It lets algorithms stop on a condition (null terminator, unbounded sequence) without computing an end iterator first, and enables infinite views like `views::iota(1)`.",
                 twists=["Why is `std::ranges::find(get_vector(), 5)` safe to write, while the iterator it returns is not usable?"]),
            card("What does `std::back_inserter` solve?",
                 "Algorithms write through output iterators but can't grow a container. A back_insert_iterator converts each assignment into `push_back`, so `std::copy(a.begin(), a.end(), std::back_inserter(b))` appends safely to an empty `b`.",
                 twists=["`std::vector<int> out; std::copy(v.begin(), v.end(), out.begin());` What happens?"], trap=True),
        ],
        checks=[
            predict(r"""
                std::list<int> l{3, 1, 2};
                std::sort(l.begin(), l.end());
                std::cout << l.front() << '\n';
                """, ["Error: CompileError", "1", "3", "Error: RuntimeError"], 0,
                    "`std::sort` needs random-access iterators (it computes `last - first`); list iterators are only bidirectional. Use `l.sort()`."),
            predict(r"""
                std::vector<int> v{1, 2, 3, 4};
                auto r = v.rbegin() + 1;
                std::cout << *r << ' ' << *r.base() << '\n';
                """, ["3 4", "3 3", "2 3", "4 3"], 0,
                    "`rbegin()` is the 4, so `r` is the 3. Its `base()` sits one position to the right in forward order: the 4."),
            predict(r"""
                std::vector<int> v{1, 2, 3, 4, 5, 6};
                std::vector<int> evens;
                std::copy_if(v.begin(), v.end(), std::back_inserter(evens), [](int x) { return x % 2 == 0; });
                for (int x : evens) std::cout << x;
                std::cout << ' ' << evens.size() << '\n';
                """, ["246 3", "135 3", "246 6", "Error: RuntimeError"], 0,
                    "`back_inserter` calls `push_back` for each value `copy_if` writes, so `evens` grows to hold 2, 4, 6."),
            predict(r"""
                std::istringstream in("10 20 30");
                int total = std::accumulate(std::istream_iterator<int>(in), std::istream_iterator<int>(), 0);
                std::cout << total << '\n';
                """, ["60", "10", "0", "Error: CompileError"], 0,
                    "The istream_iterator reads ints until the stream ends; the default-constructed one marks the end."),
            predict(r"""
                std::vector<int> v{1, 2, 3};
                std::copy(v.begin(), v.end(), std::ostream_iterator<int>(std::cout, ","));
                std::cout << '\n';
                """, ["1,2,3,", "1,2,3", ",1,2,3", "123"], 0,
                    "ostream_iterator writes the delimiter after every element, including the last."),
            predict(r"""
                #include <cstddef>
                #include <iostream>

                struct Countdown {
                    int from;
                    struct iterator {
                        using value_type = int;
                        using difference_type = std::ptrdiff_t;
                        int n;
                        int operator*() const { return n; }
                        iterator& operator++() { --n; return *this; }
                        iterator operator++(int) { iterator t = *this; --n; return t; }
                        bool operator==(const iterator&) const = default;
                    };
                    iterator begin() const { return {from}; }
                    iterator end() const { return {0}; }
                };

                int main() {
                    for (int x : Countdown{3}) std::cout << x;
                    std::cout << '\n';
                }
                """, ["321", "3210", "123", "Error: CompileError"], 0,
                    "Range-for calls begin(), then `*`, `++` and `!=` (rewritten from the defaulted `==`) until it reaches end(), which holds 0."),
            predict(r"""
                auto multiples = std::views::iota(1)
                               | std::views::filter([](int x) { return x % 3 == 0; })
                               | std::views::take(3);
                for (int x : multiples) std::cout << x << ' ';
                std::cout << '\n';
                """, ["3 6 9", "1 2 3", "3 6 9 12", "Error: Timeout"], 0,
                    "Views are lazy: iota produces values only as the loop asks, filter keeps multiples of 3, and take stops after three, so the infinite range is fine."),
            predict(r"""
                std::set<int> s{5, 1, 9};
                std::cout << *std::next(s.begin(), 2) << ' ' << std::distance(s.begin(), s.end()) << '\n';
                """, ["9 3", "5 3", "9 2", "Error: CompileError"], 0,
                    "Set iteration is sorted (1, 5, 9). `std::next` works on bidirectional iterators by stepping twice, O(n) in general."),
            fill("Fill in the blank so the program prints `123`.", r"""
                std::vector<int> v{1, 2, 3};
                std::deque<int> out;
                std::copy(v.begin(), v.end(), ____(out));
                for (int x : out) std::cout << x;
                std::cout << '\n';
                """, ["std::back_inserter", "std::front_inserter"], 0,
                 "`back_inserter` appends in order. `front_inserter` would `push_front` each value and reverse them to 321.",
                 expect="123"),
            review("An AI wrote this to find the top score from a function that returns a vector by value. What's wrong?", r"""
                std::vector<int> get_scores();
                auto it = std::max_element(get_scores().begin(), get_scores().end());
                std::cout << *it << '\n';
                """, ["Line 2: the two calls return two different temporaries, so begin and end belong to different vectors (UB), and both die at the semicolon",
                      "Line 2: max_element needs a sorted range",
                      "Line 3: *it is the index, not the value",
                      "Nothing is wrong"], 0,
                     "Store the result first: `auto scores = get_scores();`, then pass `scores.begin(), scores.end()`. Or call `std::ranges::max(get_scores())`, which returns a value."),
            review("An AI wrote this to delete sold-out items from a `std::map<std::string, int> stock`. Is there a bug?", r"""
                for (auto it = stock.begin(); it != stock.end(); ) {
                    if (it->second == 0) it = stock.erase(it);
                    else ++it;
                }
                """, ["Nothing is wrong: erase returns the next valid iterator",
                      "Line 2: erase invalidates every iterator in a map",
                      "Line 1: the loop needs `++it` in its header",
                      "Line 3: maps can't be modified while iterating"], 0,
                     "Map erase invalidates only the erased node and returns its successor. C++20's `std::erase_if(stock, pred)` is a shorter way to say the same."),
            order("Put the lines in order to read numbers from a string into a vector and print `4 16`.", [
                "std::istringstream in(\"4 8 15 16\");",
                "std::istream_iterator<int> first(in), last;",
                "std::vector<int> nums(first, last);",
                "std::cout << nums.size() << ' ' << nums.back() << '\\n';",
            ], "Make the stream, then the iterator pair (a default-constructed one is end-of-stream), then build the vector from the range. Naming the iterators avoids the most vexing parse.", expect="4 16"),
        ],
        hook=hook(
            "Iterators are bookmarks. Some books let you jump to any page (random access), some are scrolls you can roll both ways (bidirectional), and a live cricket commentary can only be followed forward, once (input). Tear pages out and some bookmarks fall to the floor.",
            "Know your iterator's category and what invalidates it.",
        ),
        docs="https://en.cppreference.com/w/cpp/iterator",
    ),
    # ------------------------------------------------------------------ algorithms
    topic(
        "cpp-stl-algorithms", "Algorithms: sort, search, transform, accumulate", "core", 3, 5, 30,
        covers=[
            "std::sort (introsort), O(n log n) worst case, and its comparator rules",
            "stable_sort, partial_sort, nth_element",
            "binary search family: binary_search, lower_bound, upper_bound, equal_range, partition_point",
            "transform, accumulate (init type trap), reduce, partial_sum, iota",
            "count_if, find_if, any_of, all_of, none_of, min/max_element",
            "unique, reverse, rotate, next_permutation",
            "ranges:: versions with projections",
        ],
        brief=md(r"""
            - `std::sort` is introsort: quicksort that falls back to heapsort, O(n log n) worst case, **not stable**. The comparator must be a strict weak ordering (`<`, never `<=`).
            - `stable_sort` keeps equal elements in order; `partial_sort` sorts just the first k (O(n log k)); `nth_element` puts the k-th element in place in average O(n).
            - On sorted data: `binary_search` (bool), `lower_bound` (first `>=`), `upper_bound` (first `>`), `equal_range`.
            - `std::accumulate(first, last, init)` returns the **type of `init`**: `0` sums doubles as ints, `0` sums long longs as ints.
            - `count_if`, `find_if`, `any_of`, `all_of`, `none_of` replace hand loops; `all_of` on an empty range is true.
            - `unique` removes only **adjacent** duplicates and doesn't shrink; sort first, then erase.
            - `next_permutation` returns false once it wraps to the smallest order.
            - **Trap:** `std::sort(v.begin(), v.end(), [](int a, int b) { return a <= b; })` is undefined behaviour and can crash.
        """),
        deep=md(r"""
            ### Sorting
            `std::sort` in libstdc++ and libc++ is **introsort**: quicksort with a median-of-three pivot, switching to heapsort if recursion gets too deep (so a bad pivot sequence can't make it O(n²)), and insertion sort for small pieces. Since C++11 the standard requires O(n log n) comparisons in the worst case. It needs random-access iterators and isn't stable.

            The comparator must be a **strict weak ordering**. `<=` breaks it (`comp(a, a)` is true), and with many equal elements libstdc++'s inner loop can run past the end of the array and crash. Compare several keys with `std::tie` or by returning a tuple:

            ```cpp
            std::sort(students.begin(), students.end(), [](const Student& a, const Student& b) {
                return std::tie(b.marks, a.name) < std::tie(a.marks, b.name);   // marks desc, then name asc
            });
            ```

            The rest of the family:
            - `std::stable_sort`: merge sort, equal elements keep their order; O(n log n) with a buffer, O(n log² n) without.
            - `std::partial_sort(first, mid, last)`: the smallest `mid - first` elements, sorted, in O(n log k). Ideal for "top 10".
            - `std::nth_element(first, nth, last)`: puts the element that belongs at `nth` there, smaller-or-equal ones before it and larger-or-equal after (unsorted), in average O(n). Medians, percentiles, k-th largest.
            - `std::is_sorted`, `std::sort_heap` and the C++20 `std::ranges::sort(v, comp, projection)`.

            ### Binary search family
            These need a range **partitioned** with respect to the value, which a sorted range is:

            ```cpp
            std::vector<int> v{1, 2, 2, 2, 5};
            auto lo = std::lower_bound(v.begin(), v.end(), 2);   // first >= 2, index 1
            auto hi = std::upper_bound(v.begin(), v.end(), 2);   // first > 2, index 4
            std::cout << hi - lo;                                // 3 copies of 2
            ```

            `binary_search` only answers yes or no; you usually want `lower_bound` because it also tells you where. `std::partition_point(first, last, pred)` finds the first element where a predicate turns false, which is how "binary search on the answer" looks with the STL. On non-random-access iterators these do O(log n) comparisons but O(n) steps. On unsorted data the result is meaningless.

            ### Transforming and folding
            ```cpp
            std::transform(s.begin(), s.end(), s.begin(), [](unsigned char c) { return std::toupper(c); });
            std::vector<double> amounts{1.5, 2.5};
            double wrong = std::accumulate(amounts.begin(), amounts.end(), 0);    // 3: int accumulator
            double right = std::accumulate(amounts.begin(), amounts.end(), 0.0);  // 4
            ```

            `accumulate` (in `<numeric>`) is a strict left fold, and its accumulator has the type of `init`, so `0` truncates every partial sum to int, and `0` with large `long long` values overflows. Write `0.0` or `0LL`. `std::reduce` (C++17) may group and reorder operations, which allows `std::execution::par` and SIMD, so the operation must be associative and commutative (floating-point sums can differ slightly between runs). Related tools: `transform_reduce` (dot products), `partial_sum` and `inclusive_scan` (prefix sums), `std::iota` (fill 0, 1, 2, ...), `adjacent_difference`.

            The `std::toupper` lambda takes `unsigned char` because passing a negative `char` (non-ASCII bytes) to `toupper` is undefined behaviour.

            ### Queries
            `count`, `count_if`, `find`, `find_if`, `find_if_not`, `any_of`, `all_of`, `none_of`, `min_element`, `max_element`, `minmax_element`, `std::clamp`. Their names say what a hand loop only implies, and they return iterators so you know where the match is. On an empty range `all_of` and `none_of` are true and `any_of` is false (vacuous truth). `max_element` returns the **first** of several equal maxima.

            ### Rearranging
            - `std::unique` collapses runs of equal **adjacent** elements and returns the new logical end; the container keeps its size. Deduplicate with sort, then `erase(unique(...), end)`.
            - `std::reverse`, `std::rotate(first, middle, last)` (makes `middle` the new first; returns where the old first element ended up), `std::shuffle(first, last, rng)`.
            - `std::next_permutation` rearranges into the next lexicographic order and returns false when it wraps around to the smallest. Start from sorted data to visit every distinct permutation once; duplicates are skipped automatically.

            ```cpp
            std::string s = "aab";
            int count = 0;
            do { ++count; } while (std::next_permutation(s.begin(), s.end()));   // 3: aab, aba, baa
            ```

            ### Why algorithms beat hand loops
            They are tested, name the intent, avoid off-by-one errors, and are often faster (`std::sort` beats nearly every hand-written sort). Interviewers at product companies ask you to reach for them; quant firms ask their complexity and when each one's guarantee fails.

            Use it when: you're about to write a loop that searches, counts, sorts, sums or rearranges. There's probably a named algorithm for it.
        """),
        interview=[
            card("How does std::sort work, and what does it guarantee?",
                 "It's introsort: quicksort, switching to heapsort when recursion depth exceeds about 2 log n, and insertion sort for small partitions. It guarantees O(n log n) comparisons in the worst case (since C++11), needs random-access iterators, and is not stable.",
                 twists=["Can an adversary make std::sort quadratic like a naive quicksort? Why not?",
                         "You need equal elements to keep their input order. Which algorithm, and what does it cost?"]),
            card("What happens if the sort comparator uses `<=`?",
                 "It's undefined behaviour because the comparator isn't a strict weak ordering (`comp(a, a)` must be false). In practice std::sort can read past the end of the range and crash, especially with many equal elements.",
                 twists=["A sort crashes only when the input has many duplicate prices. What do you look at first?"], trap=True),
            card("partial_sort vs nth_element: when do you use each?",
                 "`partial_sort` gives the k smallest elements in sorted order, O(n log k). `nth_element` only places the k-th element correctly with the others partitioned around it, average O(n): ideal for medians or 'k-th largest' when the rest's order doesn't matter.",
                 twists=["Find the median of 10 million latencies as fast as possible.",
                         "Print the top 10 scores, sorted, from a million. Which is better, and why not a full sort?"]),
            card("What's the difference between accumulate and reduce?",
                 "`accumulate` is a sequential left fold whose result type is the init value's type. `reduce` (C++17) may reorder and regroup, which allows parallel execution, so the operation must be associative and commutative; floating-point results can differ in the last bits.",
                 twists=["Why does `std::accumulate(prices.begin(), prices.end(), 0)` give a wrong answer for doubles?"], trap=True),
            card("How do you remove duplicates from a vector?",
                 "Sort it, then `v.erase(std::unique(v.begin(), v.end()), v.end());`. `unique` only removes adjacent duplicates and returns the new logical end without changing the size.",
                 twists=["What does `std::unique` do to `{1, 2, 1}` and why?", "How would you dedupe while keeping the first-seen order?"]),
            card("How do you count occurrences of x in a sorted vector in O(log n)?",
                 "`std::upper_bound(v.begin(), v.end(), x) - std::lower_bound(v.begin(), v.end(), x)`, or the size of `std::equal_range`. Both are binary searches.",
                 twists=["Count values in the range [a, b] of a sorted vector."]),
        ],
        checks=[
            predict(r"""
                std::vector<double> amounts{1.5, 2.5};
                std::cout << std::accumulate(amounts.begin(), amounts.end(), 0) << '\n';
                """, ["3", "4", "4.0", "Error: CompileError"], 0,
                    "The accumulator has the type of `init`, an int: 0 + 1.5 is stored as 1, then 1 + 2.5 is stored as 3."),
            predict(r"""
                std::vector<int> v{1, 1, 2, 1};
                v.erase(std::unique(v.begin(), v.end()), v.end());
                for (int x : v) std::cout << x;
                std::cout << '\n';
                """, ["121", "12", "1121", "21"], 0,
                    "`unique` only collapses adjacent duplicates: the first two 1s merge, but the last 1 isn't next to them."),
            predict(r"""
                std::string s = "aab";
                int count = 0;
                do { ++count; } while (std::next_permutation(s.begin(), s.end()));
                std::cout << count << ' ' << s << '\n';
                """, ["3 aab", "6 aab", "3 baa", "6 baa"], 0,
                    "From sorted input, next_permutation visits each distinct order once (aab, aba, baa), and when it returns false the string has wrapped back to the smallest order."),
            predict(r"""
                std::vector<int> v{9, 1, 8, 2, 7};
                std::nth_element(v.begin(), v.begin() + 2, v.end());
                std::cout << v[2] << '\n';
                """, ["7", "8", "2", "1"], 0,
                    "Sorted, the array would be 1 2 7 8 9; nth_element guarantees the element at index 2 is the one that belongs there: the median, 7."),
            predict(r"""
                std::vector<int> v{1, 2, 3, 4, 5};
                auto it = std::rotate(v.begin(), v.begin() + 2, v.end());
                for (int x : v) std::cout << x;
                std::cout << ' ' << *it << '\n';
                """, ["34512 1", "34512 3", "45123 1", "12345 3"], 0,
                    "rotate makes the element at `begin() + 2` (the 3) the new first element and returns where the old first element (the 1) ended up."),
            predict(r"""
                std::vector<int> none;
                std::cout << std::boolalpha << std::all_of(none.begin(), none.end(), [](int x) { return x > 0; })
                          << ' ' << std::any_of(none.begin(), none.end(), [](int x) { return x > 0; }) << '\n';
                """, ["true false", "false false", "false true", "true true"], 0,
                    "On an empty range 'all elements satisfy it' is vacuously true and 'some element does' is false."),
            predict(r"""
                std::vector<int> v{1, 2, 2, 2, 5};
                auto lo = std::lower_bound(v.begin(), v.end(), 2);
                auto hi = std::upper_bound(v.begin(), v.end(), 2);
                std::cout << (hi - lo) << ' ' << (std::lower_bound(v.begin(), v.end(), 3) - v.begin()) << '\n';
                """, ["3 4", "3 3", "2 4", "4 4"], 0,
                    "lower_bound(2) is index 1 and upper_bound(2) index 4, so three 2s. The first element >= 3 is the 5 at index 4."),
            fill("Fill in the blank so the program prints `4`.", r"""
                std::vector<double> amounts{1.5, 2.5};
                std::cout << std::accumulate(amounts.begin(), amounts.end(), ____) << '\n';
                """, ["0.0", "0", "0.5"], 0,
                 "A double init gives a double accumulator starting at zero: 1.5 + 2.5 = 4. With `0` each partial sum is truncated to an int (3), and `0.5` starts from the wrong value (4.5).",
                 expect="4"),
            review("An AI wrote this to rank UPI merchants by revenue. What's the problem?", r"""
                std::sort(merchants.begin(), merchants.end(), [](const Merchant& a, const Merchant& b) {
                    return a.revenue >= b.revenue;
                });
                """, ["Line 2: `>=` isn't a strict weak ordering; equal revenues make this UB and it can crash",
                      "Line 1: std::sort can't take a lambda",
                      "Line 2: sorting descending needs std::greater",
                      "Nothing is wrong"], 0,
                     "Use `>` (strictly greater). If ties need a fixed order, compare a second key with `std::tie`, or use stable_sort."),
            review("An AI wrote this to total the day's transaction amounts (in paise) for a large shop. What's wrong?", r"""
                std::vector<long long> paise = load_today();   // up to 10^6 values, each up to 10^9
                long long total = std::accumulate(paise.begin(), paise.end(), 0);
                """, ["Line 2: the init `0` makes the accumulator an int, which overflows (UB) long before 10^15",
                      "Line 2: accumulate can't sum long long",
                      "Line 1: amounts should be double",
                      "Nothing is wrong"], 0,
                     "The result type follows the init argument. Write `0LL` (or `std::int64_t{0}`) so the running sum is 64-bit."),
            scenario("A Swiggy-style analytics job has 50 million delivery times and needs the 95th-percentile value only. Which approach is fastest?",
                     ["`std::nth_element` at index 0.95 * n", "Full `std::sort`, then index", "`std::partial_sort` of the whole range", "Insert all values into a std::set"], 0,
                     "nth_element runs in average O(n) and places exactly the value you need; the others do O(n log n) work you don't need."),
            order("Put the lines in order to deduplicate the readings and print `123`.", [
                "std::vector<int> v{3, 1, 3, 2, 1};",
                "std::sort(v.begin(), v.end());",
                "v.erase(std::unique(v.begin(), v.end()), v.end());",
                "for (int x : v) std::cout << x;",
            ], "Sort first so duplicates are adjacent, then unique-and-erase, then print. Erasing before sorting would leave every duplicate in place.", expect="123"),
        ],
        hook=hook(
            "The STL algorithms are a kitchen full of specialised tools. You can peel a mango with a hammer, but there's a peeler right there. Before writing a loop, look for the tool that already has a name.",
            "Sort with `<`, fold with the right init type, and unique only after sort.",
        ),
        docs="https://en.cppreference.com/w/cpp/algorithm",
    ),
    # ------------------------------------------------------------------ strings and streams
    topic(
        "cpp-stl-strings-streams", "Strings, streams and formatting in depth", "interview", 2, 5, 30,
        covers=[
            "small string optimisation and what it means for moves and pointers",
            "stringstream parsing, getline with a delimiter, stream error states",
            "std::format (C++20) and std::print (C++23)",
            "to_string, stoi and their exceptions; from_chars and to_chars",
            "char_traits, wide and UTF strings briefly; size() counts bytes",
            "performance of string concatenation",
            "string literal pitfalls: \"a\" + \"b\", \"text\" + 1",
        ],
        brief=md(r"""
            - **SSO:** short strings live inside the `std::string` object itself, no heap allocation (up to 15 chars in libstdc++ and MSVC, 22 in libc++).
            - `std::istringstream` parses with `>>`; a failed read sets **failbit** and stops the loop. `std::getline(in, field, ',')` splits on a delimiter.
            - `std::format("{:>6.2f}", x)` (C++20) is type-safe and checked at compile time; `std::print` (C++23) writes it straight out.
            - `std::stoi("42abc")` gives 42; `std::stoi("abc")` throws `std::invalid_argument`; too big throws `std::out_of_range`. `std::to_string(3.14)` is `"3.140000"`.
            - `std::from_chars`/`to_chars` (C++17): fastest conversions, no exceptions, no locale.
            - `std::string` holds bytes: `size()` of `"₹"` in UTF-8 is 3.
            - Build strings with `+=` (amortised O(1) per char), not `s = s + x` (copies every time).
            - **Trap:** `"a" + "b"` doesn't compile, and `"hello" + 1` is pointer arithmetic: `"ello"`.
        """),
        deep=md(r"""
            ### Small string optimisation
            A `std::string` is a pointer, a size and a capacity, plus a small inline buffer. libstdc++ makes the object 32 bytes with room for 15 characters inline; libc++ packs 22 characters into 24 bytes. Short strings (names, ticker symbols, PNR codes) never touch the heap, which is a big part of why `std::string` is fast in practice.

            Two consequences worth knowing for interviews:
            - **Moving a short string copies its characters**, because there's no heap buffer to steal. Moves are still cheap, but not "three pointer swaps".
            - **Pointers into a short string live inside the object.** After `std::string t = std::move(s);`, a `const char*` you took from `s.c_str()` points into `s`, not `t`. Never keep pointers or `string_view`s across a move or a modification.

            ### Parsing with streams
            ```cpp
            std::istringstream in("10 20 x 30");
            int x, sum = 0;
            while (in >> x) sum += x;      // stops at "x": sum is 30
            ```

            `>>` skips whitespace, reads one value and, on failure, sets **failbit**, stores 0 (since C++11), and makes every later read fail until you call `in.clear()` and skip the bad token. `eof()` becomes true when reading hits the end. Splitting on a delimiter uses `getline`:

            ```cpp
            std::istringstream row("upi,,irctc,");
            for (std::string field; std::getline(row, field, ','); ) std::cout << '[' << field << ']';
            // [upi][][irctc]   (empty middle field kept, no field after the trailing comma)
            ```

            Streams are convenient and locale-aware, which also makes them slow. For millions of numbers use `std::from_chars`.

            ### Formatting: std::format and std::print
            C++20 brought Python-style formatting in `<format>`:

            ```cpp
            std::string line = std::format("{:<8}|{:>6.2f}|{:#x}", "chai", 12.5, 255);
            // "chai    | 12.50|0xff"
            ```

            The spec reads fill, align (`<` `>` `^`), width, precision and type. Arguments can be numbered (`{1} {0}`). The format string is checked at **compile time**: `std::format("{:d}", "hi")` doesn't compile. For a format string known only at run time use `std::vformat`. C++23 adds `std::print` and `std::println` in `<print>`, which format straight to stdout without building a string (GCC 14 and newer). Compared to `printf`, these are type-safe; compared to `<iomanip>`, they don't leave sticky state like `std::setprecision` on the stream.

            ### Number conversions
            - `std::to_string(x)`: simple, but doubles use `%f`, so `to_string(3.14)` is `"3.140000"`. Use `std::format("{}", x)` for the shortest round-trip form.
            - `std::stoi`, `stol`, `stoll`, `stod`: skip leading whitespace, parse as much as they can, and report where they stopped through an optional `size_t*`. They throw `std::invalid_argument` when nothing converts and `std::out_of_range` when the value doesn't fit. Catch both around user input.
            - `atoi` and friends report nothing: `atoi("abc")` is 0 and an out-of-range value is UB. Avoid them.
            - `std::from_chars(first, last, value)` and `std::to_chars` (C++17, `<charconv>`): no allocation, no locale, no exceptions; they return a pointer to where parsing stopped and an error code. They're the fastest standard conversions and the right tool for parsers and market-data feeds.

            ```cpp
            const char* s = "123xyz";
            int v = 0;
            auto [ptr, ec] = std::from_chars(s, s + 6, v);   // v == 123, ptr == s + 3, ec == std::errc{}
            ```

            ### Character types and encodings
            `std::string` is `std::basic_string<char, std::char_traits<char>>`. The traits class defines how characters compare and copy, which is how a case-insensitive string type could be built (rarely worth it). Other instances: `std::wstring` (`wchar_t`: 2 bytes on Windows, 4 on Linux), `std::u8string` (`char8_t`, C++20), `std::u16string`, `std::u32string`. None of them understands Unicode: `size()` counts code units, so a UTF-8 `"₹50"` has size 5, and `s[0]` is one byte of the rupee sign. Reverse or truncate UTF-8 text with a Unicode-aware library, not by index.

            ### Concatenation cost
            `s += piece` appends in place, amortised O(length of piece), like `vector::push_back`. `s = s + piece` builds a brand-new string copying all of `s` each time, so a loop of n appends becomes O(n²). Call `reserve` when you know the final size. Literals are arrays of `char`, not `std::string`: `"a" + "b"` tries to add two pointers and doesn't compile, `"hello" + 1` is a pointer one character in (`"ello"`), and `"Total: " + 5` is the pointer `"l: "`, not `"Total: 5"`. Make one side a `std::string` (`std::string("a") + "b"`) or use the `s` suffix (`using namespace std::literals; "a"s + "b"`).

            Take read-only string parameters as `std::string_view` to avoid copies, but never return a view of a local string.

            Use it when: parsing input, building output, converting numbers, or explaining where a "simple" string operation spends its time.
        """),
        interview=[
            card("What is the small string optimisation?",
                 "Storing short strings inside the std::string object's own bytes instead of on the heap: up to 15 chars in libstdc++/MSVC, 22 in libc++. It avoids allocations for the many short strings programs use, at the cost of a slightly larger object and moves that copy characters.",
                 twists=["Why can a pointer from `s.c_str()` be invalid after `std::string t = std::move(s);` even though no reallocation happened?",
                         "Is moving a std::string always O(1)?"], trap=True),
            card("How do stoi, atoi and from_chars differ in error handling?",
                 "`stoi` throws `std::invalid_argument` or `std::out_of_range` and can report how much it parsed. `atoi` silently returns 0 on garbage and is UB on overflow. `from_chars` returns an error code and the stop position, with no exceptions, allocation or locale, which makes it the fastest.",
                 twists=["What does `std::stoi(\"  42abc\")` return?", "Which would you use in a parser for a 10 GB market-data file, and why?"]),
            card("Why is `s = s + piece` in a loop slow?",
                 "Each `s + piece` creates a new string containing a copy of all of `s`, so n appends cost O(n²). `s += piece` appends in place with amortised O(1) growth per character, and `reserve` removes reallocations entirely.",
                 twists=["Does `s = std::move(s) + piece;` fix it? Why?"]),
            card("What does std::format give you over printf and iostream manipulators?",
                 "Type safety and compile-time checking of the format string (unlike printf), a compact spec for width, precision, alignment and base, and no sticky stream state (unlike `std::setprecision`). C++23's `std::print` writes formatted output directly.",
                 twists=["What happens if you write `std::format(\"{:d}\", name)` with a std::string?"]),
            card("Does `std::string::size()` count characters?",
                 "It counts `char` code units (bytes). For UTF-8 text, one visible character can be 1-4 bytes, so `\"₹\"` has size 3 and indexing can split a character.",
                 twists=["Your app truncates Hindi names to 10 'characters' with `substr(0, 10)` and some names show garbage at the end. Why?"], trap=True),
        ],
        checks=[
            predict(r"""
                std::size_t used = 0;
                int n = std::stoi("42abc", &used);
                std::cout << n << ' ' << used << '\n';
                """, ["42 2", "42 5", "0 0", "Error: std::invalid_argument"], 0,
                    "stoi parses the leading digits, stops at 'a', and reports that it used 2 characters."),
            predict(r"""
                int n = std::stoi("abc");
                std::cout << n << '\n';
                """, ["Error: std::invalid_argument", "0", "Error: std::out_of_range", "Error: CompileError"], 0,
                    "No digits could be converted, so stoi throws std::invalid_argument. `atoi` would have returned 0 silently."),
            predict(r"""
                std::cout << std::format("{:>5}|{:.2f}|{:x}", 42, 3.14159, 255) << '\n';
                """, ["   42|3.14|ff", "42   |3.14|ff", "   42|3.14159|255", "   42|3.1|FF"], 0,
                    "`>5` right-aligns in width 5, `.2f` gives two decimals, `x` prints lowercase hex."),
            predict(r"""
                std::istringstream in("10 20 x 30");
                int x = 0, sum = 0;
                while (in >> x) sum += x;
                std::cout << sum << ' ' << in.fail() << '\n';
                """, ["30 1", "60 0", "60 1", "30 0"], 0,
                    "Reading `x` as an int fails, which sets failbit and ends the loop; the 30 is never read."),
            predict(r"""
                std::istringstream in("upi,,irctc,");
                int n = 0;
                for (std::string f; std::getline(in, f, ','); ++n) std::cout << '[' << f << ']';
                std::cout << ' ' << n << '\n';
                """, ["[upi][][irctc] 3", "[upi][irctc] 2", "[upi][][irctc][] 4", "[upi,,irctc,] 1"], 0,
                    "The empty field between the two commas is kept, but there's no field after a trailing comma: getline hits the end with nothing read."),
            predict(r"""
                std::string s = "hello" + 1;
                std::cout << s << '\n';
                """, ["ello", "hello1", "Error: CompileError", "h"], 0,
                    "`\"hello\"` is a `const char[6]` that decays to a pointer; adding 1 moves it to the 'e'. No std::string is involved until the result is copied into `s`."),
            fill("Fill in the blank so the program prints `0042`.", r"""
                std::cout << std::format("{:____}", 42) << '\n';
                """, ["04", "4", ">4", "x"], 0,
                 "A leading 0 in the width pads with zeros: `{:04}`. Plain width pads with spaces, and `x` prints hex (2a).",
                 expect="0042"),
            concept("With g++'s default UTF-8 encoding, what is `std::string(\"₹50\").size()`?",
                    ["5", "3", "1", "It depends on the locale at run time"], 0,
                    "The rupee sign is 3 bytes in UTF-8 and the digits 1 byte each. `size()` counts bytes, not characters."),
            review("An AI wrote this to build a CSV line from 100,000 fields. What's the issue?", r"""
                std::string line;
                for (const auto& f : fields) {
                    line = line + f + ",";
                }
                """, ["Line 3: `line + f` copies the whole line each time, so the loop is O(n²); use `line += f; line += ',';`",
                      "Line 3: you can't add a char* to a std::string",
                      "Line 1: line must be reserved or it won't grow",
                      "Nothing is wrong"], 0,
                     "Appending with `+=` reuses the buffer and grows geometrically. Also consider `reserve` and a final `pop_back()` for the trailing comma."),
            review("An AI wrote this helper. What's wrong?", r"""
                std::string_view display_name(const User& u) {
                    std::string full = u.first + " " + u.last;
                    return full;
                }
                """, ["Line 3: the view points into `full`, which is destroyed when the function returns",
                      "Line 2: strings can't be concatenated with +",
                      "Line 1: string_view can't be a return type",
                      "Nothing is wrong"], 0,
                     "A string_view doesn't own its characters. Return `std::string` here; take `string_view` only as a parameter or into data that outlives it."),
            scenario("A trading firm's feed handler parses 50 million price fields per second from text and profiling shows `std::stod` and stringstreams on top. What do you switch to?",
                     ["`std::from_chars` on the raw buffer", "`std::to_string` in a loop", "`atof`, because it's C", "A bigger stringstream buffer"], 0,
                     "from_chars does no allocation, no locale lookups and throws nothing; it parses straight from the bytes you already have."),
            order("Put the lines in order to build a ticket label with a string stream and print `8 PNR 4521`.", [
                "std::ostringstream out;",
                "out << \"PNR \" << 4521;",
                "std::string ticket = out.str();",
                "std::cout << ticket.size() << ' ' << ticket << '\\n';",
            ], "Create the stream, write into it, copy out the string, then use it. Calling `str()` before writing would give an empty label.", expect="8 PNR 4521"),
        ],
        hook=hook(
            "A std::string is a wallet with a small coin pocket. Short amounts fit in the pocket and never need the bank (the heap); only big sums go to the bank, and a wallet handed to a friend takes its coins with it.",
            "Short strings stay inside; parse with from_chars; append with +=.",
        ),
        docs="https://en.cppreference.com/w/cpp/string/basic_string",
    ),
    # ------------------------------------------------------------------ choosing
    topic(
        "cpp-stl-choosing", "Choosing a container", "core", 3, 4, 25,
        covers=[
            "complexity table for every container",
            "vector by default, and why (contiguity and the cache)",
            "ordered vs unordered lookups; sorted vector for read-mostly data",
            "when to use deque, list or std::array",
            "memory overhead per element",
            "C++23 flat_map and flat_set as sorted vectors",
            "worked choices: order book, leaderboard, LRU, sliding window",
        ],
        brief=md(r"""
            - Start with **`std::vector`**. Contiguous memory and prefetching make it fastest for most workloads, even some with middle inserts.
            - Need lookup by key only? **`unordered_map`/`unordered_set`**, average O(1).
            - Need sorted order, ranges or nearest key? **`map`/`set`**, O(log n).
            - Built once, read many times? A **sorted vector** with `lower_bound` beats both on speed and memory.
            - Both ends: `deque`. Stable iterators or splicing: `list`. Fixed size known at compile time: `std::array`.
            - Node containers (list, map, unordered_map) pay one heap allocation and about 16-40 bytes of overhead per element.
            - C++23 **`flat_map`/`flat_set`** are sorted vectors with a map interface: fast lookups and iteration, O(n) inserts.
            - **Trap:** choosing by big-O alone. Constants and cache misses often decide.
        """),
        deep=md(r"""
            ### The complexity table
            - **vector:** index O(1); push/pop back amortised O(1); insert/erase in the middle O(n); find unsorted O(n).
            - **deque:** index O(1); push/pop at both ends O(1); middle insert/erase O(n).
            - **list / forward_list:** insert/erase/splice at an iterator O(1); find O(n); no indexing.
            - **array:** index O(1); fixed size; nothing to insert.
            - **map / set / multimap / multiset:** find, insert, erase O(log n); lower_bound O(log n); ordered iteration.
            - **unordered_map / unordered_set:** find, insert, erase average O(1), worst O(n); no order.
            - **priority_queue:** top O(1); push/pop O(log n).
            - **sorted vector:** find O(log n) by binary search; insert/erase O(n); ordered iteration.
            - **flat_map / flat_set (C++23):** like a sorted vector: find O(log n), insert/erase O(n).

            ### Why vector is the default
            Modern CPUs fetch memory in 64-byte cache lines and prefetch the next ones when you walk forward. A vector of ints puts 16 elements in each line, and the prefetcher keeps them coming. A list or map node is a separate allocation somewhere on the heap: each step is a likely cache miss costing around 100 CPU cycles. That's why a linear scan of a 1,000-element vector can beat a `std::set` lookup, and why inserting into the middle of a sorted vector (a fast `memmove`) often beats `std::list` (an O(n) pointer-chasing walk to find the spot).

            ### Lookups: ordered, unordered or sorted vector
            - **Exact-key lookups, data changes often:** `unordered_map`. Call `reserve`, and use a hardened hash if keys come from users.
            - **Need order:** `map` for range queries (`lower_bound`), "next event after t", top-k by key, ordered printing.
            - **Read-mostly:** fill a vector, sort it once, then answer every lookup with `std::lower_bound`. Half the memory of a map or less, and lookups touch a few contiguous cache lines. Config tables, pincode lists, symbol directories.
            - **Tiny (under ~50 elements):** a plain unsorted vector with linear search is often fastest of all.

            ```cpp
            std::vector<int> pincodes{560001, 110001, 400001, 122001};
            std::sort(pincodes.begin(), pincodes.end());
            bool served = std::binary_search(pincodes.begin(), pincodes.end(), 122001);   // true
            ```

            ### When the others win
            - **deque:** a queue or sliding window that grows at both ends; very large sequences where vector's reallocation spike hurts; elements that must not move when you push at the ends.
            - **list:** iterators that must stay valid through inserts and erases elsewhere, O(1) splicing between lists (LRU caches, free lists), or elements that can't be moved at all.
            - **std::array:** a fixed small buffer (26 letter counts, a 3x3 board, an RGB pixel) with zero allocation.
            - **priority_queue:** repeatedly taking the smallest or largest (schedulers, Dijkstra, merging k streams).

            ### Memory overhead per element
            Rough numbers for a typical 64-bit libstdc++ build, before allocator bookkeeping (usually another 8-16 bytes per allocation):
            - `vector<int>`: 4 bytes per element, plus spare capacity of up to the same again right after growth.
            - `list<int>`: 24 bytes per node (two pointers plus the int, padded).
            - `map<int, int>`: about 40 bytes per node (three pointers, colour, the pair).
            - `unordered_map<int, int>`: about 16 bytes per node plus 8 bytes per bucket.

            For 10 million ints that is roughly 40 MB as a vector versus 400 MB or more as a `std::map`.

            ### flat_map and flat_set (C++23)
            `std::flat_map` keeps keys and values in two sorted sequence containers (vectors by default) and gives them the familiar map interface: `find`, `lower_bound`, `operator[]`, ordered iteration. Lookups are binary searches over contiguous keys and iteration is a linear scan, so both are much faster than a tree. The price: insert and erase are O(n), and any insert or erase invalidates iterators. Use them for data built once and read often. They ship in recent standard libraries (for example GCC 15); on older toolchains a sorted vector or Boost's `flat_map` does the same job.

            ### Worked choices
            - **Exchange order book:** price levels in `map<Price, Level, std::greater<>>` for bids and `map<Price, Level>` for asks to start; latency-critical engines move to arrays indexed by price tick.
            - **Live cricket leaderboard, top 10 after every update:** `std::set<std::pair<int, PlayerId>>` (score, id) plus `unordered_map<PlayerId, int>` to find a player's current entry, not a hash map sorted on every request.
            - **LRU cache:** `list` plus `unordered_map` of list iterators.
            - **Sliding-window maximum:** `deque` of indices kept in decreasing order of value.
            - **Visited cells in a grid:** `vector<char>` sized rows x cols, not a set of pairs.

            Use it when: designing any data path. Name the operations you need, their frequencies, whether order matters, and how big n gets, then pick.
        """),
        interview=[
            card("Why is std::vector the default container?",
                 "Contiguous storage means cache-line and prefetcher friendly access, no per-element allocation, minimal memory overhead and O(1) indexing. Even operations with worse big-O, like a middle insert, are often faster than node-based alternatives for realistic sizes.",
                 twists=["Name a case where vector is the wrong choice and say what you'd use instead.",
                         "A colleague replaced a vector with a list to speed up inserts and it got slower. Explain."]),
            card("map, unordered_map or sorted vector: how do you choose?",
                 "unordered_map for frequent exact-key lookups and updates without order; map when you need order, range or nearest-key queries, or a guaranteed O(log n); a sorted vector (or C++23 flat_map) when the data is built once and read many times, for the best lookup speed and memory use.",
                 twists=["You have 200 config keys read millions of times per second and changed once a day. Which, and why?"]),
            card("What does each element cost in memory for vector, list and map?",
                 "vector<int>: the element itself plus some spare capacity. list<int>: a node with two pointers (about 24 bytes on 64-bit) plus allocator overhead. map<int, int>: a tree node with three pointers and a colour (about 40 bytes) plus allocator overhead. Node containers can use 10x the memory of a vector.",
                 twists=["Estimate the memory for 10 million ints in a std::set versus a sorted std::vector."]),
            card("What are std::flat_map and std::flat_set?",
                 "C++23 adapters that store sorted keys (and values) in contiguous containers, vectors by default, with a map/set interface. Lookups and iteration are faster and smaller than a red-black tree; inserts and erases are O(n) and invalidate iterators.",
                 twists=["Your flat_map gets one insert for every lookup. Is it still a good choice?"], trap=True),
            card("Design the data structures for a top-10 live leaderboard with frequent score updates.",
                 "A `std::set<std::pair<int, PlayerId>>` ordered by score for the ranking, plus an `unordered_map<PlayerId, int>` with each player's current score so an update erases the old pair and inserts the new one in O(log n). The top 10 are the last 10 elements of the set.",
                 twists=["Why not keep scores in an unordered_map and sort them on each request?"]),
        ],
        checks=[
            predict(r"""
                std::vector<int> pincodes{110001, 122001, 400001, 560001};
                auto it = std::lower_bound(pincodes.begin(), pincodes.end(), 122001);
                std::cout << (it != pincodes.end() && *it == 122001) << ' ' << (it - pincodes.begin()) << '\n';
                """, ["1 1", "1 0", "0 1", "1 2"], 0,
                    "A sorted vector answers membership with a binary search: lower_bound lands on 122001 at index 1."),
            predict(r"""
                std::map<int, std::string> by_price{{80, "tea"}, {150, "thali"}, {199, "biryani"}, {250, "pizza"}};
                auto first = by_price.lower_bound(100), last = by_price.upper_bound(200);
                std::cout << std::distance(first, last) << ' ' << first->second << '\n';
                """, ["2 thali", "3 tea", "2 biryani", "4 tea"], 0,
                    "Items priced in [100, 200] start at lower_bound(100) and end before upper_bound(200): thali and biryani."),
            predict(r"""
                std::vector<int> v{1, 3, 2, 5, 4};
                std::deque<int> dq;   // indices, values decreasing
                for (int i = 0; i < 5; ++i) {
                    while (!dq.empty() && v[dq.back()] <= v[i]) dq.pop_back();
                    dq.push_back(i);
                    if (dq.front() <= i - 3) dq.pop_front();
                    if (i >= 2) std::cout << v[dq.front()] << ' ';
                }
                std::cout << '\n';
                """, ["3 5 5", "3 3 5", "5 5 5", "2 5 4"], 0,
                    "Windows of size 3 are {1,3,2}, {3,2,5}, {2,5,4}. The deque keeps candidate maxima at the front, popping from both ends: a job only a deque does in O(1) per step."),
            fill("Fill in the blank so the program prints `123` (sorted, without duplicates).", r"""
                ____<int> c{3, 1, 3, 2};
                for (int x : c) std::cout << x;
                std::cout << '\n';
                """, ["std::set", "std::multiset", "std::vector", "std::deque"], 0,
                 "A set keeps keys sorted and unique. A multiset keeps the duplicate (1233); vector and deque keep input order (3132).",
                 expect="123"),
            concept("Roughly how much memory does a `std::map<int, int>` node take on a 64-bit libstdc++ build, before allocator overhead?",
                    ["About 40 bytes", "8 bytes", "About 400 bytes", "Exactly sizeof(int) * 2"], 0,
                    "Three pointers (24 bytes), the colour (padded to 8) and the 8-byte pair. A vector would store the same pair in 8 bytes."),
            concept("Which is true of C++23 `std::flat_map`?",
                    ["Lookups are binary searches over contiguous keys; inserts are O(n)", "Inserts are O(1) like a hash map",
                     "It is a red-black tree with a smaller node", "Its iterators stay valid across inserts"], 0,
                    "flat_map is a sorted-vector design: great for read-mostly data, poor for frequent inserts, and inserts invalidate iterators."),
            review("An AI wrote this to check which of today's 100,000 orders are from flagged accounts (50,000 flagged ids). What's the problem?", r"""
                std::vector<long long> flagged = load_flagged();
                int hits = 0;
                for (const Order& o : orders)
                    if (std::find(flagged.begin(), flagged.end(), o.account) != flagged.end()) ++hits;
                """, ["Line 4: a linear search per order makes this O(n * m), billions of steps; sort once and binary_search, or use an unordered_set",
                      "Line 1: vectors can't hold long long",
                      "Line 4: std::find needs a sorted range",
                      "Nothing is wrong"], 0,
                     "100,000 x 50,000 is 5 billion comparisons. Sorting `flagged` once and using `std::binary_search` makes it O((n + m) log m)."),
            review("An AI wrote this live leaderboard. What's the design problem?", r"""
                std::unordered_map<std::string, int> score;
                std::vector<std::pair<int, std::string>> top10() {
                    std::vector<std::pair<int, std::string>> all;
                    for (auto& [name, s] : score) all.push_back({s, name});
                    std::sort(all.rbegin(), all.rend());
                    all.resize(std::min<std::size_t>(10, all.size()));
                    return all;
                }
                """, ["Line 5: every request copies and sorts all players, O(n log n) per call; keep a std::set of (score, name) updated on each change",
                      "Line 5: you can't sort with reverse iterators",
                      "Line 6: resize can't shrink a vector",
                      "Nothing is wrong"], 0,
                     "Sorting via reverse iterators is legal (it sorts descending), but doing it on every request doesn't scale. An ordered set gives the top 10 by walking from the end."),
            scenario("You need to count how often each lowercase letter appears in millions of short messages. Which container fits best?",
                     ["`std::array<int, 26>` indexed by `c - 'a'`", "`std::map<char, int>`", "`std::unordered_map<char, int>`", "`std::list<std::pair<char, int>>`"], 0,
                     "The key space is tiny and fixed. An array has no hashing, no allocation and fits in two cache lines."),
            scenario("A ride-hailing service must answer 'which drivers' locations were updated between 10:05 and 10:10?' over a day of updates that keep arriving. Which structure fits?",
                     ["`std::map` (or multimap) keyed by timestamp, queried with lower_bound/upper_bound", "`std::unordered_map` keyed by timestamp",
                      "`std::priority_queue` of timestamps", "`std::stack` of updates"], 0,
                     "A time-range query needs ordered keys. Hash maps can't answer ranges, and heaps only give the minimum or maximum."),
            scenario("A config service loads 300 feature flags once a day and the hot path looks them up millions of times per second. What's the leanest choice?",
                     ["A sorted vector of (name, value) pairs searched with lower_bound, or flat_map", "`std::list` of pairs", "`std::map` rebuilt per request", "`std::deque` searched linearly from the back"], 0,
                     "Read-mostly data loves contiguous sorted storage: small, cache friendly and O(log n) per lookup."),
            order("Put the lines in order to insert 30 into a sorted vector, keeping it sorted, and print `10 20 30 40`.", [
                "std::vector<int> v{10, 20, 40};",
                "auto pos = std::upper_bound(v.begin(), v.end(), 30);",
                "v.insert(pos, 30);",
                "for (int x : v) std::cout << x << ' ';",
            ], "Find the insertion point by binary search, insert there (O(n) shift, but contiguous), then print.", expect="10 20 30 40"),
        ],
        hook=hook(
            "Choosing a container is choosing a vehicle. A vector is a train on fixed rails: unbeatable when you go in a straight line. A map is a city bus that stops at every sorted stop. A hash map is a taxi to one exact address. Most trips are train trips.",
            "Default to vector; change only for a named operation it does badly.",
        ),
        docs="https://en.cppreference.com/w/cpp/container",
    ),
]

MEDIA = {
    "cpp-stl-vector-internals": [
        diagram(
            "size vs capacity",
            "A vector is three pointers into one buffer. push_back fills spare slots; when none are left it allocates a bigger buffer, moves every element and frees the old one, which is why old pointers dangle.",
            [
                box("begin", "begin", 0, 0, "first element", "name"),
                box("end", "end", 2, 0, "size() = end - begin", "name"),
                box("cap", "end_of_storage", 4, 0, "capacity()", "name"),
                box("e0", "10 20 30", 0, 1, "elements", "object"),
                box("spare", "_ _", 3, 1, "spare capacity", "muted"),
                box("grow", "new buffer x2", 2, 2, "on push_back when full", "accent"),
            ],
            [arrow("begin", "e0"), arrow("end", "spare", "next slot"), arrow("cap", "spare"),
             arrow("spare", "grow", "full", True)],
        ),
    ],
    "cpp-stl-sequence": [
        diagram(
            "Inside a std::deque",
            "A small map of pointers leads to fixed-size blocks. Adding at either end fills the edge block or adds a new one, so elements never move, but iterators into the map can go stale.",
            [
                box("map", "block map", 0, 1, "array of pointers", "name"),
                box("b0", "block 0", 2, 0, "front grows here", "object"),
                box("b1", "block 1", 2, 1, "full block", "object"),
                box("b2", "block 2", 2, 2, "back grows here", "object"),
                box("idx", "d[i]", 4, 1, "block, then offset", "accent"),
            ],
            [arrow("map", "b0"), arrow("map", "b1"), arrow("map", "b2"), arrow("idx", "b1", "two lookups", True)],
        ),
    ],
    "cpp-stl-associative": [
        diagram(
            "std::set<int> as a red-black tree",
            "Each element is a heap node with parent, left and right pointers and a colour. Balancing keeps the height near log n; in-order traversal gives sorted iteration.",
            [
                box("r", "20", 2, 0, "black root", "name"),
                box("a", "10", 1, 1, "black", "object"),
                box("b", "30", 3, 1, "red", "accent"),
                box("c", "25", 2, 2, "black", "object"),
                box("d", "40", 4, 2, "black", "object"),
                box("lb", "lower_bound(22)", 0, 3, "-> 25", "muted"),
            ],
            [arrow("r", "a"), arrow("r", "b"), arrow("b", "c"), arrow("b", "d"), arrow("lb", "c", None, True)],
        ),
    ],
    "cpp-stl-unordered": [
        diagram(
            "Buckets and chains",
            "hash(key) % bucket_count picks a bucket; colliding keys chain in that bucket. When size / bucket_count passes max_load_factor, the table rehashes into more buckets.",
            [
                box("key", "key \"chai\"", 0, 1, "hash -> 7341", "name"),
                box("b0", "bucket 0", 2, 0, "empty", "muted"),
                box("b1", "bucket 1", 2, 1, "7341 % 5 = 1", "object"),
                box("b2", "bucket 2", 2, 2, "empty", "muted"),
                box("n1", "chai : 10", 3, 1, "node", "accent"),
                box("n2", "lassi : 30", 4, 1, "collision", "accent"),
            ],
            [arrow("key", "b1"), arrow("b1", "n1"), arrow("n1", "n2", "next")],
        ),
    ],
    "cpp-stl-adapters": [
        diagram(
            "A max-heap stored in a vector",
            "priority_queue keeps a vector where the children of index i are at 2i+1 and 2i+2 and every parent is at least as large. top() is index 0.",
            [
                box("i0", "9", 2, 0, "index 0 = top()", "accent"),
                box("i1", "7", 1, 1, "index 1", "object"),
                box("i2", "8", 3, 1, "index 2", "object"),
                box("i3", "3", 0, 2, "index 3", "object"),
                box("i4", "5", 2, 2, "index 4", "object"),
                box("arr", "[9, 7, 8, 3, 5]", 4, 2, "the real storage", "name"),
            ],
            [arrow("i0", "i1"), arrow("i0", "i2"), arrow("i1", "i3"), arrow("i1", "i4")],
        ),
    ],
    "cpp-stl-iterators": [
        diagram(
            "Iterator categories",
            "Each category adds operations to the one before. Algorithms ask for the weakest category they need: std::sort wants random access, so a list can't use it.",
            [
                box("in", "input", 0, 0, "read once, ++", "muted"),
                box("fw", "forward", 1, 1, "forward_list, unordered", "plain"),
                box("bi", "bidirectional", 2, 2, "list, map, set: --", "object"),
                box("ra", "random access", 3, 3, "deque: it + n, <", "name"),
                box("ct", "contiguous", 4, 4, "vector, array, string", "accent"),
            ],
            [arrow("in", "fw"), arrow("fw", "bi"), arrow("bi", "ra"), arrow("ra", "ct")],
        ),
    ],
    "cpp-stl-choosing": [
        diagram(
            "Picking a container",
            "Start with vector and move only when an operation you need is one vector does badly.",
            [
                box("start", "need a container", 0, 1, "start here", "name"),
                box("vec", "std::vector", 2, 0, "default choice", "accent"),
                box("order", "need sorted keys?", 2, 1, "ranges, nearest key", "plain"),
                box("map", "map / set", 4, 1, "or flat_map", "object"),
                box("hash", "unordered_map", 4, 2, "exact-key lookups", "object"),
                box("ends", "both ends?", 2, 2, "or stable iterators", "plain"),
                box("dq", "deque / list", 2, 3, "deque first", "object"),
            ],
            [arrow("start", "vec", "usually"), arrow("start", "order", "lookup by key"), arrow("order", "map", "yes"),
             arrow("order", "hash", "no"), arrow("start", "ends", "inserts at front"), arrow("ends", "dq")],
        ),
    ],
}

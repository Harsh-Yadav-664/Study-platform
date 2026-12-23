from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 8,
    "id": "algo-heaps",
    "title": "Heaps and priority queues",
    "goal": "Use heaps for top-k, scheduling and merging problems.",
}

TOPICS = [
    topic(
        "algo-heap-basics", "Binary heaps", "core", 3, 4, 18,
        covers=[
            "The heap property and the array layout (children at 2i+1 and 2i+2)",
            "Push and pop in O(log n), peek in O(1), heapify in O(n)",
            "Min-heaps and max-heaps in Python, C++ and Java",
            "Heap of tuples and custom ordering, with a tie-breaker",
            "Heap sort: O(n log n), in place, not stable",
            "Why there's no fast search in a heap",
        ],
        brief=md("""
            - A **binary heap** is a complete binary tree where every parent is ≤ its children (**min-heap**) or ≥ them (**max-heap**).
            - It lives in an array: children of `i` are `2i+1` and `2i+2`, parent is `(i-1)//2`.
            - **Peek** O(1), **push** and **pop** O(log n), **heapify** a whole array O(n).
            - Python `heapq` is a min-heap on a list; negate keys for a max-heap. C++ `priority_queue` is a **max**-heap; use `greater<>` for min. Java `PriorityQueue` is a **min**-heap; pass `Comparator.reverseOrder()` for max.
            - Push tuples `(priority, tie_breaker, item)` so equal priorities never compare the items.
            - **Heap sort**: heapify, then swap the root to the end n times. O(n log n), O(1) extra, not stable.
            - Searching for a value is O(n): the heap only orders parents against children.
            - **Trap:** the heap's list is not sorted. `h[-1]` is not the maximum, and printing a Java `PriorityQueue` doesn't show sorted order.
        """),
        deep=md("""
            ### The shape and the rule
            A heap is a **complete** binary tree (every level full except possibly the last, filled left to right) with one ordering rule: in a min-heap each parent is ≤ both children. That rule is weak on purpose. It says nothing about left vs right or about cousins, which is exactly why updates are cheap.

            Because the tree is complete, it packs into an array with no gaps:

            ```
            index:  0  1  2  3  4  5
            value: [1, 3, 2, 7, 4, 5]
            children of i: 2i+1, 2i+2    parent of i: (i-1)//2
            ```

            Root 1 has children 3 and 2; node 3 (index 1) has children 7 and 4. The height is ⌊log₂ n⌋.

            ### The three operations
            - **Push:** put the new value at the end, then **sift up**: swap with the parent while it's smaller. At most one swap per level: O(log n).
            - **Pop:** take the root, move the last element to the root, then **sift down**: swap with the smaller child while a child is smaller. O(log n).
            - **Heapify:** sift down every non-leaf from the last one (`n//2 - 1`) back to 0. Half the nodes are leaves and do nothing, a quarter move at most one level, an eighth two levels... the sum is under 2n, so **O(n)**, not O(n log n). Pushing n items one by one is O(n log n) in the worst case.

            ### In each language
            ```python
            import heapq
            h = [5, 1, 4, 2]
            heapq.heapify(h)           # O(n), in place
            heapq.heappush(h, 3)
            print(heapq.heappop(h), h[0])   # 1 2  (pop, then peek)

            mx = []                    # max-heap: store negatives
            for x in [5, 1, 4]:
                heapq.heappush(mx, -x)
            print(-mx[0])              # 5
            ```

            ```cpp
            priority_queue<int> mx;                              // max-heap by default
            priority_queue<int, vector<int>, greater<int>> mn;   // min-heap
            for (int x : {5, 1, 4}) { mx.push(x); mn.push(x); }
            cout << mx.top() << " " << mn.top() << "\\n";        // 5 1
            ```

            ```java
            PriorityQueue<Integer> mn = new PriorityQueue<>();                          // min-heap
            PriorityQueue<Integer> mx = new PriorityQueue<>(Comparator.reverseOrder()); // max-heap
            for (int x : new int[]{5, 1, 4}) { mn.add(x); mx.add(x); }
            System.out.println(mn.peek() + " " + mx.peek());                            // 1 5
            ```

            Python also has `heappushpop` (push then pop, one sift) and `heapreplace` (pop then push), `nlargest`/`nsmallest`, and `merge` for sorted streams. Python 3.14 adds `heappush_max`, `heappop_max` and friends, so negation is no longer the only option there.

            ### Custom ordering
            Heaps compare whole elements. Put the key first and a **tie-breaker** second:

            ```python
            import heapq, itertools
            tick = itertools.count()
            jobs = []
            heapq.heappush(jobs, (2, next(tick), {"id": "refund"}))
            heapq.heappush(jobs, (2, next(tick), {"id": "upi-retry"}))
            print(heapq.heappop(jobs)[2]["id"])   # refund (same priority, came first)
            ```

            Without the counter, two jobs with priority 2 would compare the dicts and raise `TypeError`. The counter also makes equal priorities first-in, first-out, which a heap alone does not guarantee.

            In C++ the comparator answers "does `a` have **lower** priority than `b`?", so `a.pri < b.pri` gives the largest on top. That's the reverse of what `sort` does with the same lambda, a classic slip. In Java, compare with `Integer.compare(a, b)` or `Comparator.comparingInt(...)`, never `a - b`, which overflows for large or negative values.

            ### Heap sort
            Build a max-heap in place, then repeatedly swap the root (largest) with the last unsorted slot and sift down over the shrinking prefix:

            ```python
            def heap_sort(a):
                def sift(i, n):
                    while 2 * i + 1 < n:
                        c = 2 * i + 1
                        if c + 1 < n and a[c + 1] > a[c]:
                            c += 1
                        if a[i] >= a[c]:
                            return
                        a[i], a[c] = a[c], a[i]
                        i = c
                for i in range(len(a) // 2 - 1, -1, -1):
                    sift(i, len(a))
                for end in range(len(a) - 1, 0, -1):
                    a[0], a[end] = a[end], a[0]
                    sift(0, end)
            ```

            O(n log n) in every case and O(1) extra memory, which beats quick sort's O(n²) worst case. It isn't stable and jumps around memory, so in practice it's slower than quick sort; C++'s `std::sort` (introsort) falls back to heap sort only when quick sort's recursion gets too deep.

            ### No fast search
            Ask a min-heap "is 7 in here?" and the rule gives no direction: 7 could sit under any subtree whose root is ≤ 7. Finding a value, or deleting an arbitrary one, is O(n). Even the **maximum** of a min-heap is only known to be one of the leaves (the last ⌈n/2⌉ slots). If you need search, ordered iteration or arbitrary deletes, use a balanced BST (`std::set`, `TreeMap`) or a heap with lazy deletion.

            Use it when: you repeatedly need the smallest or largest item of a changing collection: schedulers, top-k, merging streams, Dijkstra.
        """),
        interview=[
            card("What is a binary heap and how is it stored?",
                 "A complete binary tree where each parent is ≤ its children (min-heap) or ≥ them (max-heap). It's stored in an array: children of index i are 2i+1 and 2i+2, the parent is (i-1)//2, so no pointers are needed.",
                 twists=["With 1-based indexing, where are the children and parent of i?", "Why does a heap have to be a *complete* tree for the array trick to work?"]),
            card("Why is heapify O(n) and not O(n log n)?",
                 "Heapify sifts down from the bottom up. Most nodes are near the bottom and move little: n/4 nodes move at most 1 level, n/8 at most 2, and so on. The sum of n·h/2^(h+1) is bounded by about n, so the total is O(n).",
                 twists=["Is building a heap by n separate pushes also O(n)?"], trap=True),
            card("Which is the default: min-heap or max-heap, in Python, C++ and Java?",
                 "Python `heapq` and Java `PriorityQueue` are min-heaps. C++ `std::priority_queue` is a max-heap; pass `std::greater<T>` as the third template argument for a min-heap.",
                 twists=["Your C++ comparator is `return a.cost < b.cost;`. Which task comes out first?"], trap=True),
            card("How do you find a given value, or the maximum, in a min-heap?",
                 "Both are O(n). The heap property only orders parents against children, so a value could be in any subtree. The maximum must be a leaf, so you can scan just the last ⌈n/2⌉ slots, which is still O(n).",
                 twists=["Your scheduler must cancel arbitrary jobs. What do you change?"]),
            card("Is heap sort stable? Why do libraries rarely use it as the main sort?",
                 "Not stable: swapping the root to the end reorders equal keys. It's O(n log n) worst case with O(1) extra space, but it has poor cache locality and more comparisons than quick sort, so it's used as a fallback (as in introsort).",
                 twists=["Which sort gives O(n log n) worst case, O(1) extra space, and is stable?"]),
        ],
        checks=[
            predict("""
                import heapq
                h = []
                for x in [5, 1, 4, 2]:
                    heapq.heappush(h, x)
                print(*[heapq.heappop(h) for _ in range(4)])
                """, ["1 2 4 5", "5 4 2 1", "5 1 4 2", "1 5 4 2"], 0,
                    "`heapq` is a min-heap: each pop returns the current smallest."),
            predict("""
                import heapq
                h = [5, 3, 8, 1]
                heapq.heapify(h)
                print(h, h[-1])
                """, ["[1, 3, 8, 5] 5", "[1, 3, 5, 8] 8", "[8, 5, 3, 1] 1", "[1, 5, 3, 8] 8"], 0,
                    "Heapify only guarantees parent ≤ children. The list isn't sorted, and the last slot isn't the maximum."),
            predict("""
                priority_queue<int> a;
                priority_queue<int, vector<int>, greater<int>> b;
                for (int x : {3, 1, 4, 1, 5}) { a.push(x); b.push(x); }
                cout << a.top() << " " << b.top() << "\\n";
                """, ["5 1", "1 5", "3 3", "5 5"], 0,
                    "C++ `priority_queue` is a max-heap; `greater<int>` turns it into a min-heap.", lang="cpp"),
            predict("""
                PriorityQueue<Integer> pq = new PriorityQueue<>();
                pq.add(3); pq.add(1); pq.add(2);
                System.out.println(pq + " " + pq.poll());
                """, ["[1, 3, 2] 1", "[1, 2, 3] 1", "[3, 1, 2] 3", "[1, 3, 2] 3"], 0,
                    "`toString` shows the internal array, which is heap-ordered, not sorted. `poll` still returns the minimum.", lang="java"),
            predict("""
                import heapq
                h = []
                heapq.heappush(h, (1, {"id": "a"}))
                heapq.heappush(h, (1, {"id": "b"}))
                print(len(h))
                """, ["Error: TypeError", "2", "1", "Error: KeyError"], 0,
                    "Equal priorities make Python compare the second elements, and dicts don't support `<`. Add a counter as a tie-breaker."),
            review("An AI wrote a Java max-heap of wallet balance changes (they can be large and negative). What's wrong?", """
                PriorityQueue<Integer> richest =
                    new PriorityQueue<>((a, b) -> b - a);
                richest.add(2_000_000_000);
                richest.add(-2_000_000_000);
                System.out.println(richest.peek());
                """, ["Line 2: `b - a` overflows for values far apart, so the order is wrong; use `Integer.compare(b, a)`",
                      "Line 1: PriorityQueue can't be a max-heap", "Line 5: `peek` removes the element", "Nothing is wrong"], 0,
                    "−2·10⁹ − 2·10⁹ overflows int and flips sign, so the comparator lies. Here it prints −2000000000.", lang="java"),
            review("An AI wrote this to get the highest score from a heap of exam marks. What's wrong?", """
                import heapq
                def top_score(marks):
                    h = list(marks)
                    heapq.heapify(h)
                    return h[-1]
                """, ["Line 5: the last slot of a min-heap is not the maximum; use max() or a max-heap", "Line 4: heapify is O(n log n)",
                      "Line 3: copying the list is a bug", "Nothing is wrong"], 0,
                    "A heap only orders parents and children. For one maximum, `max(marks)` is O(n) and simplest."),
            concept("In an array-based heap, where is the parent of index 9 (0-based)?", ["4", "3", "5", "8"], 0,
                    "Parent is (i − 1) // 2 = 8 // 2 = 4."),
            concept("Which operation is NOT O(log n) or better on a binary heap of n items?",
                    ["Checking whether a given value is present", "Push", "Pop the minimum", "Peek the minimum"], 0,
                    "The heap property gives no direction for search, so membership is O(n)."),
            scenario("A hospital triage desk serves the most urgent patient first, and patients with equal urgency in arrival order. What do you push onto Python's heap?",
                     ["(-urgency, arrival_number, patient)", "(urgency, patient)", "(patient, urgency)", "(-urgency, patient)"], 0,
                     "Negate for a max-heap on urgency; the arrival number breaks ties first-come first-served and stops patients from being compared."),
            fill("Fill in the comparator so the C++ queue pops the cheapest delivery first (prints `40 70 90`).", """
                auto cmp = [](int a, int b) { return ____; };
                priority_queue<int, vector<int>, decltype(cmp)> pq(cmp);
                for (int c : {70, 40, 90}) pq.push(c);
                while (!pq.empty()) { cout << pq.top() << (pq.size() > 1 ? " " : "\\n"); pq.pop(); }
                """, ["a > b", "a < b", "a == b", "b > a"], 0,
                 "The comparator says 'a has lower priority than b'. `a > b` means bigger costs sink, so the smallest is on top.",
                 expect="40 70 90", lang="cpp"),
            order("Put the heap-sort steps in order (it prints the sorted list).", [
                "import heapq; a = [9, 4, 7, 1]",
                "heapq.heapify(a)",
                "out = [heapq.heappop(a) for _ in range(len(a))]",
                "print(out)",
            ], "Heapify once in O(n), then n pops of O(log n) each. (This version uses extra space; the in-place one uses a max-heap.)",
                  expect="[1, 4, 7, 9]"),
        ],
        hook=hook(
            "A heap is a company org chart where every manager earns less than their team. You instantly know who earns least (the CEO at the top), but to find a particular salary you'd have to ask around every department.",
            "Root is the extreme, the rest is only loosely ordered: O(1) peek, O(log n) change, O(n) search.",
        ),
    ),
    topic(
        "algo-heap-patterns", "Heap patterns: top-k, two heaps, k-way merge", "interview", 3, 5, 25,
        covers=[
            "k largest or k most frequent elements: a min-heap of size k, O(n log k)",
            "Running median with two heaps",
            "Merging k sorted lists in O(N log k)",
            "Task scheduling and meeting rooms: a heap of end times",
            "k closest points: a max-heap of size k on squared distance",
            "Lazy deletion: skip stale entries when they reach the top",
        ],
        brief=md("""
            - **k largest:** a **min**-heap of size k; pop when it grows past k. The root is the k-th largest. O(n log k), works on a stream.
            - **k most frequent:** count in a hash map, then the same heap on `(count, item)`. Bucket sort by count is O(n).
            - **k closest points:** a **max**-heap of size k on squared distance (no `sqrt`).
            - **Running median:** max-heap for the lower half, min-heap for the upper half, sizes within one. Add O(log n), median O(1).
            - **Merge k sorted lists:** push each head with its list index, pop the smallest, push its successor. O(N log k).
            - **Meeting rooms:** sort by start, min-heap of end times; reuse a room when the earliest end ≤ the new start.
            - **Lazy deletion:** mark removed items and discard them only when they reach the top.
            - **Trap:** a max-heap of all n items for "k largest" works but needs O(n) memory instead of O(k).
        """),
        deep=md("""
            ### Top-k: the heap holds the answer so far
            For the k largest values, keep the k best seen so far in a **min**-heap. Its root is the weakest of the champions, so a new value only matters if it beats the root.

            ```python
            import heapq
            def top_k(nums, k):
                h = []
                for x in nums:
                    if len(h) < k:
                        heapq.heappush(h, x)
                    elif x > h[0]:
                        heapq.heapreplace(h, x)   # pop root, push x, one sift
                return sorted(h, reverse=True)
            ```

            ```cpp
            vector<int> topK(const vector<int>& nums, int k) {
                priority_queue<int, vector<int>, greater<int>> h;   // min-heap
                for (int x : nums) {
                    h.push(x);
                    if ((int)h.size() > k) h.pop();
                }
                vector<int> out;
                while (!h.empty()) { out.push_back(h.top()); h.pop(); }
                reverse(out.begin(), out.end());
                return out;
            }
            ```

            ```java
            List<Integer> topK(int[] nums, int k) {
                PriorityQueue<Integer> h = new PriorityQueue<>();   // min-heap
                for (int x : nums) {
                    h.add(x);
                    if (h.size() > k) h.poll();
                }
                List<Integer> out = new ArrayList<>(h);
                out.sort(Comparator.reverseOrder());
                return out;
            }
            ```

            O(n log k) time and O(k) space, and it works on a stream you can't store (the top 100 UPI payments of the day). Alternatives: sorting is O(n log n); `heapq.nlargest(k, nums)` does the heap for you; **quickselect** is O(n) on average but needs all data in memory and is O(n²) worst case.

            **k most frequent** is the same pattern after counting: heap on `(count, item)` of size k. If counts are bounded by n, bucket sort (index = count) gives O(n). Say how ties are broken; interviewers often add "return ties alphabetically".

            **k closest points** flips it: keep a **max**-heap of size k on distance, so the farthest of the current best is on top and gets evicted. Compare x² + y², never `sqrt`: it's slower and introduces floating-point error. In C++ and Java use `long long`/`long` for the squares if coordinates reach 10⁵ or more.

            ### Two heaps: the running median
            Split the numbers seen so far into a lower half (max-heap) and an upper half (min-heap), keeping `len(lo) == len(hi)` or `len(lo) == len(hi) + 1`. The median is `lo`'s top, or the average of both tops.

            ```python
            lo, hi = [], []          # lo stores negatives (max-heap)
            def add(x):
                heapq.heappush(lo, -x)
                heapq.heappush(hi, -heapq.heappop(lo))   # biggest of lo moves up
                if len(hi) > len(lo):
                    heapq.heappush(lo, -heapq.heappop(hi))
            def median():
                return -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
            ```

            Routing every number through `lo` then `hi` keeps every element of `lo` ≤ every element of `hi` without special cases. The same two-heap idea finds any running percentile (keep the split at 90/10 for p90 latency) and solves "maximise capital" problems where one heap holds what's affordable and the other what isn't yet.

            ### k-way merge
            With k sorted lists and N total items, push `(value, list_index, position)` for each head. Pop the smallest, output it, push the next item from the same list. The heap never holds more than k items: **O(N log k)** time, O(k) extra space. The list index matters twice: it breaks ties so Python never compares the payloads (two linked-list nodes, say), and it tells you where the successor comes from. This is how external sorting merges sorted chunks of a file too big for RAM, and how databases merge sorted runs.

            ### Scheduling with end times
            Minimum meeting rooms: sort meetings by start; keep a min-heap of end times of rooms in use. For each meeting, if the earliest end is ≤ its start, that room is free: pop it. Push the new end. The heap's final size is the answer. Whether a meeting ending at 10:00 frees the room for one starting at 10:00 is a question to ask; `<=` says yes.

            The general shape is a simulation with two heaps: **free** resources (by id or cost) and **busy** ones (by the time they free up). Before each new job, move everything from busy whose time has come into free. Ride allocation, CPU servers and IRCTC tatkal booking workers all fit this pattern. The "task scheduler with cooldown" problem uses a max-heap of remaining counts per task, or a counting formula.

            ### Lazy deletion
            Heaps can't delete an arbitrary item quickly, so don't. Record that it's gone (a counter of removed values, or an index you can test), and when a dead entry reaches the top, pop it and keep going:

            ```python
            def window_max(temps, k):
                h, out = [], []
                for i, t in enumerate(temps):
                    heapq.heappush(h, (-t, i))
                    while h[0][1] <= i - k:       # top fell out of the window
                        heapq.heappop(h)
                    if i >= k - 1:
                        out.append(-h[0][0])
                return out
            ```

            Dead entries below the top are harmless; they cost memory until they surface. Keep your own count of **live** items, because `len(heap)` includes the dead ones. Sliding-window median uses two heaps plus lazy deletion; cancelled orders in a trading engine and cancelled timers in an event loop use the same trick. For window max, a monotonic deque is O(n), but the heap version is easier to get right under pressure.

            Use it when: the problem says "k largest/smallest/closest", "median of a stream", "merge sorted", or "minimum number of rooms/servers at once".
        """),
        interview=[
            card("Why use a min-heap, not a max-heap, to find the k largest elements?",
                 "The min-heap of size k holds the best k so far with the weakest on top, so each new element is compared with the k-th largest and evicts it if bigger. That's O(n log k) time and O(k) space, and it works on a stream. A max-heap of everything needs O(n) memory.",
                 twists=["The data is 10⁹ transaction amounts arriving one by one. What changes?", "When is quickselect better, and what's its worst case?"]),
            card("How do you maintain the median of a stream?",
                 "Two heaps: a max-heap with the lower half and a min-heap with the upper half, sizes equal or the lower one bigger by one. Insert in O(log n) by passing each value through both heaps and rebalancing; the median is the lower top or the average of the two tops in O(1).",
                 twists=["Now numbers also leave the window after k steps. What do you add?", "How would you track the 90th percentile instead?"]),
            card("What's the complexity of merging k sorted lists with N elements in total?",
                 "O(N log k) time with a heap holding one head per list, and O(k) extra space. Merging lists pairwise in rounds is also O(N log k); merging them one after another into a growing result is O(N·k).",
                 twists=["Why do you push the list index along with the value?"]),
            card("How do you find the minimum number of meeting rooms?",
                 "Sort by start time and keep a min-heap of end times. If the earliest end is ≤ the next start, reuse that room (pop); always push the new end. The heap size at the end is the answer: O(n log n).",
                 twists=["Do it without a heap.", "Now also return which room each meeting gets."]),
            card("How do you find the k closest points to the origin?",
                 "A max-heap of size k keyed by squared distance: push each point and pop when the size exceeds k. O(n log k). Use x² + y² instead of the square root, and a wide integer type in C++/Java.",
                 twists=["What breaks if you compare `sqrt` values instead?"], trap=True),
            card("What is lazy deletion in a heap?",
                 "Instead of finding and removing an item (O(n)), mark it as deleted and discard it only when it reaches the top. Each item is pushed and popped once, so the total stays O(n log n), but you must track the live count yourself.",
                 twists=["Your heap keeps growing in a long-running service with many cancellations. What do you do?"]),
        ],
        checks=[
            predict("""
                import heapq
                scores = [42, 17, 88, 63, 91, 5, 77]
                h = []
                for x in scores:
                    heapq.heappush(h, x)
                    if len(h) > 3:
                        heapq.heappop(h)
                print(h[0], sorted(h, reverse=True))
                """, ["77 [91, 88, 77]", "91 [91, 88, 77]", "5 [5, 17, 42]", "77 [77, 88, 91]"], 0,
                    "The size-3 min-heap keeps the three largest; its root is the 3rd largest."),
            predict("""
                import heapq
                lo, hi, out = [], [], []
                for x in [5, 15, 1, 3]:
                    heapq.heappush(lo, -x)
                    heapq.heappush(hi, -heapq.heappop(lo))
                    if len(hi) > len(lo):
                        heapq.heappush(lo, -heapq.heappop(hi))
                    out.append(-lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2)
                print(*out)
                """, ["5 10.0 5 4.0", "5 10 5 4", "5 15 5 3", "5 10.0 1 3.0"], 0,
                    "After 5, 15, 1, 3 the medians are 5, (5+15)/2, 5 and (3+5)/2. Even counts average, giving floats."),
            predict("""
                auto rooms = [](vector<pair<int, int>> m) {
                    sort(m.begin(), m.end());
                    priority_queue<int, vector<int>, greater<int>> ends;
                    for (auto [s, e] : m) {
                        if (!ends.empty() && ends.top() <= s) ends.pop();
                        ends.push(e);
                    }
                    return (int)ends.size();
                };
                cout << rooms({{0, 30}, {5, 10}, {15, 20}}) << " " << rooms({{10, 20}, {20, 30}}) << "\\n";
                """, ["2 1", "3 2", "2 2", "1 1"], 0,
                    "The 15-20 meeting reuses the room freed at 10. With `<=`, a meeting ending at 20 frees the room for one starting at 20.", lang="cpp"),
            predict("""
                Map<String, Integer> cnt = new TreeMap<>();
                for (String w : "upi card upi cash upi card".split(" ")) cnt.merge(w, 1, Integer::sum);
                PriorityQueue<String> pq = new PriorityQueue<>((a, b) -> Integer.compare(cnt.get(a), cnt.get(b)));
                for (String w : cnt.keySet()) {
                    pq.add(w);
                    if (pq.size() > 2) pq.poll();
                }
                List<String> out = new ArrayList<>();
                while (!pq.isEmpty()) out.add(pq.poll());
                Collections.reverse(out);
                System.out.println(out);
                """, ["[upi, card]", "[card, upi]", "[upi, card, cash]", "[cash, card]"], 0,
                    "Counts are upi 3, card 2, cash 1. The size-2 min-heap evicts cash; reversing puts the most frequent first.", lang="java"),
            predict("""
                import heapq
                shops = [(3, 4), (1, 1), (-2, 2), (5, 0), (0, -1)]
                h = []
                for x, y in shops:
                    heapq.heappush(h, (-(x * x + y * y), x, y))
                    if len(h) > 2:
                        heapq.heappop(h)
                print(sorted((x, y) for _, x, y in h))
                """, ["[(0, -1), (1, 1)]", "[(3, 4), (5, 0)]", "[(-2, 2), (1, 1)]", "[(0, -1), (-2, 2)]"], 0,
                    "Negated squared distance makes a max-heap of size 2; the farthest is evicted each time. Squared distances: 25, 2, 8, 25, 1."),
            predict("""
                import heapq
                temps = [31, 29, 35, 33, 28, 30, 36]
                k, h, out = 3, [], []
                for i, t in enumerate(temps):
                    heapq.heappush(h, (-t, i))
                    while h[0][1] <= i - k:
                        heapq.heappop(h)
                    if i >= k - 1:
                        out.append(-h[0][0])
                print(out)
                """, ["[35, 35, 35, 33, 36]", "[35, 35, 35, 35, 36]", "[31, 35, 35, 33, 36]", "[35, 33, 33, 30, 36]"], 0,
                    "35 stays on top until index 5, when it leaves the window and is lazily popped; 33 is next."),
            review("An AI wrote a k-way merge of sorted linked lists. Which input crashes it?", """
                import heapq
                def merge(lists):
                    h = [(node.val, node) for node in lists if node]
                    heapq.heapify(h)
                    out = []
                    while h:
                        val, node = heapq.heappop(h)
                        out.append(val)
                        if node.next:
                            heapq.heappush(h, (node.next.val, node.next))
                    return out
                """, ["Two lists whose current nodes have equal values: Python compares the nodes and raises TypeError",
                      "An empty list of lists", "Lists of different lengths", "Nothing crashes it"], 0,
                    "On equal values the tuple comparison falls through to the nodes. Push (val, list_index, node) so ties stop at the index."),
            review("An AI wrote a running median. What's wrong?", """
                import heapq
                lo, hi = [], []      # lo is a max-heap via negatives
                def add(x):
                    if lo and x > -lo[0]:
                        heapq.heappush(hi, x)
                    else:
                        heapq.heappush(lo, -x)
                def median():
                    return -lo[0] if len(lo) > len(hi) else (-lo[0] + hi[0]) / 2
                """, ["It never rebalances: after 1, 2, 3, 4, 5 the upper heap holds four values and the median is wrong",
                      "Line 2: Python has no max-heap, so lo can't work", "Line 9: the median should always be an int", "Nothing is wrong"], 0,
                    "The halves must stay within one element of each other. After each add, move a top across if the sizes differ by more than one."),
            concept("You merge k sorted lists holding N numbers in total with a heap. What's the time complexity?",
                    ["O(N log k)", "O(N log N)", "O(N·k)", "O(k log N)"], 0,
                    "Each of the N numbers is pushed and popped once on a heap that never exceeds k entries."),
            scenario("A payments dashboard must show the 100 largest UPI transactions of the day. About 10⁹ transactions stream past and can't all be stored. What do you keep?",
                     ["A min-heap of size 100; replace the root when a bigger amount arrives", "A max-heap of every transaction",
                      "A sorted list of everything, sorted at midnight", "A hash map from amount to count"], 0,
                     "O(log 100) per transaction and 100 items of memory. The root is the current 100th largest, the bar to beat."),
            fill("Fill in the line that keeps only the k largest (prints `[91, 88, 77]`).", """
                import heapq
                def top_k(nums, k):
                    h = []
                    for x in nums:
                        heapq.heappush(h, x)
                        if len(h) > k:
                            ____
                    return sorted(h, reverse=True)
                print(top_k([42, 17, 88, 63, 91, 5, 77], 3))
                """, ["heapq.heappop(h)", "h.pop()", "h.remove(max(h))"], 0,
                 "`heappop` removes the smallest and keeps the heap valid. `h.pop()` removes whatever sits in the last slot.",
                 expect="[91, 88, 77]"),
            order("Put the lines in order: minimum meeting rooms (prints 2).", [
                "import heapq",
                "def rooms(meetings):",
                "    ends = []",
                "    for s, e in sorted(meetings):",
                "        if ends and ends[0] <= s:",
                "            heapq.heappop(ends)",
                "        heapq.heappush(ends, e)",
                "    return len(ends)",
                "print(rooms([(9, 10), (9, 12), (11, 13)]))",
            ], "Sort by start, free the earliest-ending room if it's done, then take a room for the new meeting.", expect="2"),
        ],
        hook=hook(
            "Selecting a cricket squad of 11 from thousands of trial players: you keep the current 11 and only watch the weakest of them. A new player either beats that weakest one and takes the spot, or goes home. You never need to rank everyone.",
            "Top-k keeps k and watches the weakest; median keeps two halves; merge keeps one head per list.",
        ),
    ),
    topic(
        "algo-heap-design", "Heaps in depth: indexed heaps and decrease-key", "mastery", 2, 6, 35,
        covers=[
            "Implementing a binary heap from scratch: push, pop, peek",
            "Sift up and sift down, and their classic bugs",
            "Indexed priority queues: a position map for decrease-key and delete in O(log n)",
            "Why Dijkstra uses lazy deletion instead: stale entries, O(E log V)",
            "d-ary heaps: shallower trees, cheaper push and decrease-key, costlier pop",
            "Heap vs balanced BST (std::set, TreeMap) for schedulers and order books",
        ],
        brief=md("""
            - **Sift up** (after push): swap with the parent while smaller. **Sift down** (after pop): swap with the **smaller** child while bigger. Both O(log n).
            - Pop = save the root, move the last element to the root, sift down. Handle the one-element heap first.
            - **Indexed heap:** keep `pos[item]` = its slot and update it on every swap. Then **decrease-key** is "change key, sift up from `pos[item]`" and deleting any item is O(log n).
            - Library heaps (`heapq`, `priority_queue`, `PriorityQueue`) have no decrease-key, so Dijkstra pushes duplicates and **skips stale pops**: O(E log V), simpler and usually as fast.
            - **d-ary heap:** children `d·i+1 … d·i+d`. Height log_d n makes push and decrease-key cheaper; pop compares d children per level.
            - **Balanced BST** (`std::set`, `TreeMap`): O(log n) delete-anything, both ends, ordered walk. A heap is leaner when you only need push and pop-min.
            - **Trap:** sifting down by always swapping with the left child. It must be the smaller child.
        """),
        deep=md("""
            ### A heap from scratch
            Interviewers at product and quant firms sometimes ban `heapq` and ask for the structure itself. Keep it small:

            ```python
            class MinHeap:
                def __init__(self):
                    self.a = []
                def push(self, x):
                    self.a.append(x)
                    self._up(len(self.a) - 1)
                def peek(self):
                    return self.a[0]
                def pop(self):
                    a = self.a
                    last = a.pop()            # remove the last slot first
                    if not a:
                        return last           # it was the only item
                    top, a[0] = a[0], last
                    self._down(0)
                    return top
                def _up(self, i):
                    a = self.a
                    while i > 0 and a[i] < a[(i - 1) // 2]:
                        p = (i - 1) // 2
                        a[i], a[p] = a[p], a[i]
                        i = p
                def _down(self, i):
                    a, n = self.a, len(self.a)
                    while (c := 2 * i + 1) < n:
                        if c + 1 < n and a[c + 1] < a[c]:
                            c += 1                # pick the smaller child
                        if a[i] <= a[c]:
                            return
                        a[i], a[c] = a[c], a[i]
                        i = c
            ```

            The same sift-down in C++ and Java:

            ```cpp
            void siftDown(vector<int>& a, int i, int n) {
                while (2 * i + 1 < n) {
                    int c = 2 * i + 1;
                    if (c + 1 < n && a[c + 1] < a[c]) c++;
                    if (a[i] <= a[c]) return;
                    swap(a[i], a[c]);
                    i = c;
                }
            }
            ```

            ```java
            static void siftDown(int[] a, int i, int n) {
                while (2 * i + 1 < n) {
                    int c = 2 * i + 1;
                    if (c + 1 < n && a[c + 1] < a[c]) c++;
                    if (a[i] <= a[c]) return;
                    int t = a[i]; a[i] = a[c]; a[c] = t;
                    i = c;
                }
            }
            ```

            The bugs interviewers watch for: swapping with the left child instead of the smaller one; checking `c + 1 <= n`; writing `a[0] = a.pop()`, which crashes on a one-element heap; and recursion where a loop is simpler. C++ also ships the building blocks: `std::make_heap`, `std::push_heap` and `std::pop_heap` turn any vector into a max-heap in place.

            ### Indexed priority queue
            To change the priority of an item already inside, you must find it. Add a map `pos[item] → slot` and update it inside the swap function, the one place slots change:

            ```python
            def _swap(self, i, j):
                h = self.heap
                h[i], h[j] = h[j], h[i]
                self.pos[h[i]], self.pos[h[j]] = i, j

            def decrease_key(self, item, new_key):
                self.key[item] = new_key
                self._up(self.pos[item])        # smaller key can only move up
            ```

            Delete an arbitrary item by swapping it with the last slot, popping, and sifting the moved element both up and down (it could need either). All O(log n). Java's `ScheduledThreadPoolExecutor` does exactly this: each scheduled task stores its own heap index, so `cancel` removes it in O(log n) instead of `PriorityQueue.remove(Object)`'s O(n) scan.

            ### Why Dijkstra uses lazy deletion instead
            Textbook Dijkstra calls decrease-key when it finds a shorter path. With a library heap you push a **second** entry `(new_dist, v)` and ignore the old one when it surfaces:

            ```python
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue        # stale: u was already settled with a shorter distance
            ```

            The heap can hold one entry per edge relaxation, so up to E entries: O(E log E), which is O(E log V) because E ≤ V². You pay O(E) memory instead of O(V), but skip the position map, and in practice it's as fast or faster thanks to simpler code and better cache behaviour. Removing the stale check doesn't make answers wrong (a stale entry can't improve anything) but re-scans edges needlessly. Fibonacci heaps give O(1) amortised decrease-key and O(E + V log V) Dijkstra in theory; their constants make them slower in real code.

            ### d-ary heaps
            Give each node d children: children of i are `d·i + 1` to `d·i + d`, parent is `(i − 1) // d`. Height drops to log_d n, so push and decrease-key (sift up) get cheaper. Pop gets costlier: each level of sift down compares d children, O(d · log_d n). That trade suits graphs with many more relaxations than pops; choosing d ≈ E/V balances Dijkstra on dense graphs. A 4-ary heap also keeps siblings in one cache line, which is why it often beats a binary heap even on pops; Go's runtime keeps timers in a 4-ary heap.

            ### Heap vs balanced BST
            | Need | Binary heap | Balanced BST (`std::set`, `TreeMap`) |
            |---|---|---|
            | Min (or max) | O(1) peek | O(log n); `std::set::begin()` is O(1) |
            | Both min and max | No | Yes |
            | Insert | O(log n), no allocation | O(log n), one node each |
            | Delete any item | O(n), or O(log n) indexed | O(log n) |
            | Search, ordered walk | O(n) | O(log n), in order |
            | Build from n items | O(n) | O(n log n) |

            For a pure "next event" loop (simulations, timers) a heap wins on memory and speed. When jobs are cancelled or re-prioritised all the time, or you need both ends, a BST is cleaner: Linux's CFS scheduler kept runnable tasks in a red-black tree keyed by virtual runtime because tasks leave the queue at arbitrary moments. Exchange order books need the best bid and ask plus O(1)-ish cancel by order id, so they use maps or arrays of price levels with per-order handles, not a plain heap. A heap with lazy deletion is the quick interview answer; know its limit: dead entries pile up unless you rebuild when they outnumber the live ones.

            Use it when: an interviewer asks you to build the heap, a priority must change after insertion, or you must justify a heap over a tree.
        """),
        interview=[
            card("Implement push and pop for a min-heap. What do sift up and sift down do?",
                 "Push appends and sifts up: swap with the parent while smaller. Pop saves the root, moves the last element to the root and sifts down: swap with the smaller child while bigger. Both walk one root-to-leaf path, so O(log n).",
                 twists=["Your pop works in tests but crashes when the heap has one element. Why?", "Why must sift down pick the smaller child?"]),
            card("How do you support decrease-key in a heap?",
                 "Keep a position map from item to its index, updated on every swap. Decrease-key sets the new key and sifts up from the item's index in O(log n). The same map allows deleting any item in O(log n).",
                 twists=["A swap function forgets to update the map. What fails, and when?", "Which part of the JDK stores a heap index inside each element?"]),
            card("Why can Dijkstra work with a heap that has no decrease-key?",
                 "Push a new (distance, node) entry whenever a shorter path is found and, on pop, skip entries whose distance is larger than the best known. The heap holds at most E entries, giving O(E log V) time and O(E) space.",
                 twists=["What happens if you delete the `if d > dist[u]: continue` line?", "When would a Fibonacci heap's better bound actually matter?"], trap=True),
            card("What's a d-ary heap and when is it better?",
                 "Each node has d children, so the height is log_d n: push and decrease-key do fewer swaps, but pop compares d children per level. It suits workloads with many pushes or decrease-keys, like Dijkstra on dense graphs, and d = 4 is cache-friendly.",
                 twists=["In a 0-based 4-ary heap, what are the children of index 2?"]),
            card("A scheduler needs the earliest deadline, and jobs get cancelled often. Heap or balanced BST?",
                 "A balanced BST (or ordered map) supports cancel, re-prioritise and both ends in O(log n). A heap needs an index map or lazy deletion for cancels; it's better when you only push and pop the earliest.",
                 twists=["Isn't a BST always better, since it does everything a heap does?"], trap=True),
        ],
        checks=[
            predict("""
                class MinHeap:
                    def __init__(self):
                        self.a = []
                    def push(self, x):
                        a = self.a
                        a.append(x)
                        i = len(a) - 1
                        while i > 0 and a[i] < a[(i - 1) // 2]:
                            a[i], a[(i - 1) // 2] = a[(i - 1) // 2], a[i]
                            i = (i - 1) // 2
                h = MinHeap()
                for x in [8, 6, 7, 2]:
                    h.push(x)
                print(h.a)
                """, ["[2, 6, 7, 8]", "[2, 8, 7, 6]", "[8, 6, 7, 2]", "[6, 2, 7, 8]"], 0,
                    "8; 6 swaps above 8; 7 stays under 6; 2 sifts up past 8 and then 6 to the root, giving [2, 6, 7, 8]."),
            predict("""
                key = {"a": 5, "b": 3, "c": 8}
                heap = sorted(key, key=key.get)          # ['b', 'a', 'c'] is a valid heap
                pos = {item: i for i, item in enumerate(heap)}
                def up(i):
                    while i and key[heap[i]] < key[heap[(i - 1) // 2]]:
                        p = (i - 1) // 2
                        heap[i], heap[p] = heap[p], heap[i]
                        pos[heap[i]], pos[heap[p]] = i, p
                        i = p
                key["c"] = 1                             # decrease-key
                up(pos["c"])
                print(heap, pos["b"])
                """, ["['c', 'a', 'b'] 2", "['b', 'a', 'c'] 0", "['c', 'b', 'a'] 1", "['c', 'a', 'b'] 0"], 0,
                    "c sits at index 2, its parent is b at 0; after the swap c is the root and the position map says b moved to 2."),
            predict("""
                import heapq
                adj = {0: [(1, 4), (2, 1)], 1: [(3, 1)], 2: [(1, 2), (3, 5)], 3: []}
                dist = {0: 0}
                pq = [(0, 0)]
                stale = 0
                while pq:
                    d, u = heapq.heappop(pq)
                    if d > dist[u]:
                        stale += 1
                        continue
                    for v, w in adj[u]:
                        if d + w < dist.get(v, float("inf")):
                            dist[v] = d + w
                            heapq.heappush(pq, (d + w, v))
                print([dist[v] for v in range(4)], stale)
                """, ["[0, 3, 1, 4] 2", "[0, 4, 1, 5] 0", "[0, 3, 1, 4] 0", "[0, 3, 1, 6] 1"], 0,
                    "Node 1 is pushed at 4 then 3, node 3 at 6 then 4. The two older entries surface later and are skipped."),
            predict("""
                vector<int> v{3, 1, 4, 1, 5};
                make_heap(v.begin(), v.end());
                cout << v.front() << " ";
                pop_heap(v.begin(), v.end());
                cout << v.back() << " ";
                v.pop_back();
                cout << v.front() << "\\n";
                """, ["5 5 4", "1 1 3", "5 1 4", "3 5 4"], 0,
                    "`make_heap` builds a max-heap; `pop_heap` moves the max to the back and re-heaps the rest, so 4 becomes the front.", lang="cpp"),
            predict("""
                TreeMap<Integer, String> jobs = new TreeMap<>();
                jobs.put(30, "backup");
                jobs.put(10, "otp-sms");
                jobs.put(20, "report");
                jobs.remove(20);
                System.out.println(jobs.firstKey() + " " + jobs.lastEntry().getValue() + " " + jobs.size());
                """, ["10 backup 2", "10 report 2", "30 otp-sms 2", "10 backup 3"], 0,
                    "A balanced BST cancels any job in O(log n) and reads both the earliest and the latest; a heap gives only one end.", lang="java"),
            review("An AI wrote pop for a hand-made min-heap. Which call crashes?", """
                def pop(self):
                    top = self.a[0]
                    self.a[0] = self.a.pop()
                    self._down(0)
                    return top
                """, ["Popping the last remaining item: `a.pop()` empties the list, then `a[0] = ...` raises IndexError",
                      "Popping from a heap of two items", "Popping when two items are equal", "Nothing crashes"], 0,
                    "Remove the last element first; if the list is now empty, return it. Only otherwise place it at the root and sift down."),
            review("An AI wrote sift down for a min-heap. What's wrong?", """
                def sift_down(a, i):
                    n = len(a)
                    while 2 * i + 1 < n:
                        c = 2 * i + 1
                        if a[i] <= a[c]:
                            break
                        a[i], a[c] = a[c], a[i]
                        i = c
                """, ["It ignores the right child: on [9, 5, 1] it puts 5 above 1, breaking the heap", "Line 3: should be `<=`",
                      "Line 6: the swap should use the parent", "Nothing is wrong"], 0,
                    "Sift down must swap with the smaller child; otherwise the larger child becomes the parent of the smaller one."),
            concept("Dijkstra with a library heap and lazy deletion: how big can the heap get, and what's the running time?",
                    ["Up to E entries; O(E log V)", "Up to V entries; O(V log V)", "Up to V² entries; O(V² log V)", "Up to E entries; O(E·V)"], 0,
                    "Each successful relaxation pushes one entry. log E ≤ 2 log V, so O(E log E) = O(E log V)."),
            concept("In a 0-based 4-ary heap, what is the parent of index 9?", ["2", "4", "1", "3"], 0,
                    "Parent is (i − 1) // d = 8 // 4 = 2. Index 2's children are 9, 10, 11 and 12."),
            scenario("A matching engine keeps resting buy orders in a max-heap by price. Most orders are cancelled before they trade, and the heap fills with millions of dead entries. What's the better design?",
                     ["An ordered map (or array by price tick) of price levels plus a map from order id to its order, so cancels are cheap",
                      "Call `remove(order)` on the heap for every cancel", "Re-heapify the whole heap after each cancel", "Switch to a min-heap"], 0,
                     "Order books need the best price and fast cancel by id. Lazy deletion helps only until dead entries dominate; price levels with handles avoid it."),
            fill("Fill in the stale check so each node is expanded once (prints `4 [(0, 0), (1, 3), (2, 1), (3, 4)]`).", """
                import heapq
                adj = {0: [(1, 4), (2, 1)], 1: [(3, 1)], 2: [(1, 2), (3, 5)], 3: []}
                dist, pq, expanded = {0: 0}, [(0, 0)], 0
                while pq:
                    d, u = heapq.heappop(pq)
                    if ____:
                        continue
                    expanded += 1
                    for v, w in adj[u]:
                        if d + w < dist.get(v, float("inf")):
                            dist[v] = d + w
                            heapq.heappush(pq, (d + w, v))
                print(expanded, sorted(dist.items()))
                """, ["d > dist[u]", "d >= dist[u]", "d < dist[u]"], 0,
                 "Only entries worse than the best known distance are stale. `>=` skips even the valid ones; `<` never skips, so stale entries re-scan edges (6 expansions).",
                 expect="4 [(0, 0), (1, 3), (2, 1), (3, 4)]"),
            order("Put sift up in order (it prints `[0, 3, 1, 7, 4, 5, 2]`).", [
                "def sift_up(a, i):",
                "    while i > 0:",
                "        p = (i - 1) // 2",
                "        if a[p] <= a[i]:",
                "            break",
                "        a[p], a[i] = a[i], a[p]",
                "        i = p",
                "a = [1, 3, 2, 7, 4, 5, 0]; sift_up(a, 6)",
                "print(a)",
            ], "Find the parent, stop if it's already smaller, otherwise swap and continue from the parent's slot.",
                  expect="[0, 3, 1, 7, 4, 5, 2]"),
        ],
        hook=hook(
            "An indexed heap is a hospital ward with a bed chart at the nurses' desk. When a patient's condition worsens, the nurse doesn't search every bed; the chart says bed 7, and the patient is moved up the queue from there. Every time beds change, the chart is updated.",
            "Lazy deletion skips the dead; an index map finds the living; a tree handles both ends.",
        ),
    ),
]


MEDIA = {
    "algo-heap-basics": [
        diagram(
            "A min-heap as a tree and as an array",
            "Every parent is ≤ its children. The tree packs into an array with no gaps: children of i at 2i+1 and 2i+2, parent at (i-1)//2.",
            [
                box("r", "1", 2, 0, "index 0 (root)", "accent"),
                box("l", "3", 1, 1, "index 1", "plain"),
                box("rr", "2", 3, 1, "index 2", "plain"),
                box("ll", "7", 0, 2, "index 3", "plain"),
                box("lr", "4", 1, 2, "index 4", "plain"),
                box("rl", "5", 3, 2, "index 5", "plain"),
                box("arr", "[1, 3, 2, 7, 4, 5]", 2, 3, "the list in memory", "object"),
            ],
            [arrow("r", "l"), arrow("r", "rr"), arrow("l", "ll"), arrow("l", "lr"), arrow("rr", "rl")],
        ),
    ],
    "algo-heap-patterns": [
        diagram(
            "Running median with two heaps",
            "The lower half sits in a max-heap, the upper half in a min-heap. Their tops meet in the middle, so the median is one or two peeks away.",
            [
                box("in", "next number", 2, 0, "push into lower first", "name"),
                box("lo", "lower half", 1, 1, "max-heap, top = largest", "object"),
                box("hi", "upper half", 3, 1, "min-heap, top = smallest", "object"),
                box("bal", "rebalance", 2, 2, "sizes differ by ≤ 1", "plain"),
                box("med", "median", 2, 3, "lower top, or mean of tops", "accent"),
            ],
            [arrow("in", "lo"), arrow("lo", "hi", "move its top"), arrow("hi", "bal", dashed=True), arrow("lo", "bal", dashed=True), arrow("bal", "med")],
        ),
    ],
    "algo-heap-design": [
        diagram(
            "Indexed heap: decrease-key",
            "The position map says where each item sits, so decrease-key starts sifting up from that slot instead of searching. Every swap updates the map.",
            [
                box("call", "decrease_key(c, 1)", 0, 0, "c had key 8", "name"),
                box("pos", "pos[c] = 2", 1, 0, "look up the slot, O(1)", "object"),
                box("key", "key[c] = 1", 2, 0, "store the new key", "plain"),
                box("up", "sift up from slot 2", 3, 0, "swap with parent b", "plain"),
                box("fix", "pos[c]=0, pos[b]=2", 3, 1, "map updated in the swap", "accent"),
                box("done", "heap [c, a, b]", 2, 1, "O(log n) in total", "object"),
            ],
            [arrow("call", "pos"), arrow("pos", "key"), arrow("key", "up"), arrow("up", "fix"), arrow("fix", "done")],
        ),
    ],
}

from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 5,
    "id": "algo-search-sort",
    "title": "Searching and sorting",
    "goal": "Binary search anything monotonic and know sorting algorithms well enough to adapt them.",
}

TOPICS = [
    topic(
        "algo-bs-basics", "Binary search done right", "core", 3, 4, 18,
        covers=[
            "The invariant and the loop bounds (half-open vs closed range)",
            "Lower bound and upper bound",
            "First and last occurrence, and counting a value",
            "Searching a rotated sorted array",
            "Avoiding overflow in mid",
            "Library versions: bisect, lower_bound/upper_bound, Arrays.binarySearch",
        ],
        brief=md("""
            - Binary search halves a **sorted** (or monotonic) range each step: O(log n).
            - Keep one **invariant**: "before `lo` is too small, from `hi` on qualifies". Then `while lo < hi`, set `hi = mid` or `lo = mid + 1`, never `lo = mid`.
            - **Lower bound:** first index with `a[i] >= x`. **Upper bound:** first index with `a[i] > x`. Both may return `n`.
            - First occurrence = lower bound (if `a[lb] == x`); last = upper bound − 1; count = upper − lower.
            - **Rotated array:** one half around `mid` is always sorted; check if x lies in it.
            - In C++/Java write `mid = lo + (hi - lo) / 2` (or `(lo + hi) >>> 1` in Java) so `lo + hi` can't overflow.
            - Libraries: `bisect_left`/`bisect_right`, C++ `lower_bound`/`upper_bound`, Java `Arrays.binarySearch` (any match, or `-(insertion point) - 1`).
            - **Trap:** mixing bounds styles: `while lo <= hi` with `hi = mid` loops forever.
        """),
        deep=md("""
            ### The invariant decides everything
            Most binary-search bugs come from changing the meaning of `lo` and `hi` halfway. Choose one meaning and every line follows from it. The safest style for interviews is the **half-open** one: everything before `lo` is known to be too small, everything from `hi` onward is known to qualify, and `[lo, hi)` is still unknown. When the unknown part is empty, `lo == hi` is the answer (and `n` means nothing qualifies).

            Lower bound (first index with `a[i] >= x`):

            ```python
            def lower_bound(a, x):
                lo, hi = 0, len(a)          # [lo, hi) is still unknown
                while lo < hi:              # stop when the range is one point
                    mid = (lo + hi) // 2    # mid < hi, so a[mid] is valid
                    if a[mid] < x:
                        lo = mid + 1        # mid and everything left are too small
                    else:
                        hi = mid            # mid could be the answer; keep it
                return lo
            ```

            ```cpp
            int lowerBound(const vector<int>& a, int x) {
                int lo = 0, hi = (int)a.size();
                while (lo < hi) {
                    int mid = lo + (hi - lo) / 2;
                    if (a[mid] < x) lo = mid + 1;
                    else hi = mid;
                }
                return lo;
            }
            ```

            ```java
            static int lowerBound(int[] a, int x) {
                int lo = 0, hi = a.length;
                while (lo < hi) {
                    int mid = (lo + hi) >>> 1;
                    if (a[mid] < x) lo = mid + 1;
                    else hi = mid;
                }
                return lo;
            }
            ```

            Why it ends: the range shrinks every step because `mid < hi` and `mid + 1 > lo`. Why `lo = mid` is fatal: when `hi = lo + 1`, `mid == lo`, so nothing moves.

            The **closed** style (`[lo, hi]`, `while lo <= hi`, `hi = mid - 1`) is fine for "find x or report missing". Just never mix the two.

            ### Upper bound, first, last, count
            Change `<` to `<=` and the same loop returns the **upper bound**, the first index with `a[i] > x`. For `a = [1, 2, 2, 2, 5]` and `x = 2`: lower bound 1, upper bound 4.

            - First occurrence: `lb` if `lb < n and a[lb] == x`, else missing.
            - Last occurrence: `ub - 1` if that index holds x.
            - Count of x: `ub - lb`, in O(log n). That's how a results portal can answer "how many students scored 87?" from a sorted marks list without scanning it.

            ### Rotated sorted array
            `[40, 50, 60, 10, 20, 30]` is a sorted array rotated. Split at any `mid` and **at least one half is sorted**. If `a[lo] <= a[mid]` the left half is sorted: if x lies between `a[lo]` and `a[mid]`, go left, else go right. Otherwise the right half is sorted and you test it the same way.

            ```python
            def search_rotated(a, x):
                lo, hi = 0, len(a) - 1
                while lo <= hi:
                    mid = (lo + hi) // 2
                    if a[mid] == x:
                        return mid
                    if a[lo] <= a[mid]:              # left half sorted
                        if a[lo] <= x < a[mid]: hi = mid - 1
                        else: lo = mid + 1
                    else:                            # right half sorted
                        if a[mid] < x <= a[hi]: lo = mid + 1
                        else: hi = mid - 1
                return -1
            ```

            With **duplicates** (`[2, 2, 2, 3, 2]`) you can't tell which half is sorted when `a[lo] == a[mid] == a[hi]`; shrink both ends by one, which makes the worst case O(n).

            ### The overflow bug that lived for years
            `mid = (lo + hi) / 2` overflows a 32-bit `int` once `lo + hi` passes about 2.1 billion. Java's own `Arrays.binarySearch` had this bug until it was reported in 2006; it only shows on arrays above about 2³⁰ elements, or when you binary search over a value range like `[0, 2·10⁹]`. Write `lo + (hi - lo) / 2` in C++ and Java, or `(lo + hi) >>> 1` in Java. Python's integers never overflow.

            ### Library versions
            | Need | Python | C++ | Java |
            |---|---|---|---|
            | first `>= x` | `bisect_left(a, x)` | `lower_bound(b, e, x)` | write your own |
            | first `> x` | `bisect_right(a, x)` | `upper_bound(b, e, x)` | write your own |
            | is x present | `i < n and a[i] == x` | `binary_search(b, e, x)` | `Arrays.binarySearch(a, x) >= 0` |

            Gotchas: Java's `Arrays.binarySearch` returns **any** matching index when there are duplicates, and `-(insertion point) - 1` when missing. On a C++ `std::set` call the member `s.lower_bound(x)`; the free function walks set iterators one by one, which is O(n). Python 3.10+ accepts `key=` in `bisect`, applied to the list items only.

            Use it when: the data is sorted, or any yes/no question flips once as the index grows.
        """),
        interview=[
            card("How do you write binary search without off-by-one bugs?",
                 "Fix an invariant first, such as 'everything before lo is too small, everything from hi on qualifies'. Then the loop is `while lo < hi`, `mid = lo + (hi - lo) / 2`, and each branch either keeps mid (`hi = mid`) or discards it (`lo = mid + 1`), so the range always shrinks.",
                 twists=["Your loop is `while lo <= hi` and the branch is `hi = mid`. What happens on a two-element range?"]),
            card("Find the first and last position of a target in a sorted array with duplicates.",
                 "Run lower bound (first `>= x`) and upper bound (first `> x`). If `lb == n` or `a[lb] != x` it's missing; otherwise the answer is `[lb, ub - 1]`. Both are O(log n), and `ub - lb` is the count.",
                 twists=["Do it with a single library call in C++.", "What if the target is larger than every element?"]),
            card("Search for a value in a rotated sorted array of distinct values in O(log n).",
                 "At each mid one half is sorted: if `a[lo] <= a[mid]` the left half is. Check whether x falls inside that sorted half's range and discard the other half; otherwise do the opposite.",
                 twists=["What changes if duplicates are allowed, and what is the worst case then?"], trap=True),
            card("Why write `lo + (hi - lo) / 2` instead of `(lo + hi) / 2`?",
                 "`lo + hi` can exceed the 32-bit int range and wrap to a negative number, giving a negative index. `lo + (hi - lo) / 2` never exceeds hi. Java's own library had this bug until 2006.",
                 twists=["Does Python need this?", "Is `(lo + hi) >>> 1` safe in Java? Why?"], trap=True),
            card("What does Java's `Arrays.binarySearch` return?",
                 "The index of some element equal to the key (not necessarily the first if there are duplicates), or `-(insertionPoint) - 1` if it's absent, so the result is negative exactly when the key is missing.",
                 twists=["Why `- 1` and not just `-insertionPoint`?"], trap=True),
        ],
        checks=[
            predict("""
                from bisect import bisect_left, bisect_right
                a = [1, 2, 2, 2, 5]
                print(bisect_left(a, 2), bisect_right(a, 2), bisect_left(a, 9))
                """, ["1 4 5", "1 3 4", "2 4 5", "1 4 -1"], 0,
                    "`bisect_left` gives the first index with a value >= 2, `bisect_right` the first > 2, and a value above everything gives n."),
            predict("""
                vector<int> v{10, 20, 20, 30};
                auto lo = lower_bound(v.begin(), v.end(), 20) - v.begin();
                auto up = upper_bound(v.begin(), v.end(), 20) - v.begin();
                auto miss = lower_bound(v.begin(), v.end(), 25) - v.begin();
                cout << lo << " " << up << " " << miss << "\\n";
                """, ["1 3 3", "1 2 3", "1 3 -1", "0 3 3"], 0,
                    "Two 20s sit at indices 1 and 2, so upper bound is 3. 25 would be inserted before 30, at index 3.", lang="cpp"),
            predict("""
                int[] a = {1, 3, 5, 7};
                System.out.println(Arrays.binarySearch(a, 7) + " " + Arrays.binarySearch(a, 4));
                """, ["3 -3", "3 -2", "3 2", "3 -1"], 0,
                    "4 would be inserted at index 2, so Java returns -(2) - 1 = -3.", lang="java"),
            review("An AI wrote this lower bound. What goes wrong?", """
                def first_at_least(a, x):
                    lo, hi = 0, len(a)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] >= x:
                            hi = mid
                        else:
                            lo = mid
                    return lo
                """, ["Line 8: `lo = mid` never moves when hi = lo + 1, so it can loop forever",
                      "Line 2: `hi` must be `len(a) - 1`", "Line 4: `(lo + hi) // 2` overflows", "Nothing is wrong"], 0,
                     "When the range has two items, mid equals lo. If `a[mid] < x`, lo stays put. Discard mid with `lo = mid + 1`."),
            review("An AI wrote this to find the largest capacity in [0, 2·10⁹] that passes `ok`. What breaks?", """
                static int largestOk(java.util.function.IntPredicate ok) {
                    int lo = 0, hi = 2_000_000_000;
                    while (lo < hi) {
                        int mid = (lo + hi + 1) / 2;
                        if (ok.test(mid)) lo = mid;
                        else hi = mid - 1;
                    }
                    return lo;
                }
                """, ["Line 4: `lo + hi + 1` overflows int once lo passes about 1.5·10⁸", "Line 5: `lo = mid` loops forever here",
                      "Line 6: should be `hi = mid`", "Nothing is wrong"], 0,
                     "With hi = 2·10⁹, the sum wraps negative. `lo = mid` is fine here because mid rounds up. Use `lo + (hi - lo + 1) / 2`.", lang="java"),
            predict("""
                def search_rotated(a, x):
                    lo, hi = 0, len(a) - 1
                    while lo <= hi:
                        mid = (lo + hi) // 2
                        if a[mid] == x:
                            return mid
                        if a[lo] <= a[mid]:
                            if a[lo] <= x < a[mid]: hi = mid - 1
                            else: lo = mid + 1
                        else:
                            if a[mid] < x <= a[hi]: lo = mid + 1
                            else: hi = mid - 1
                    return -1

                a = [40, 50, 60, 10, 20, 30]
                print(search_rotated(a, 20), search_rotated(a, 45))
                """, ["4 -1", "4 1", "1 -1", "-1 -1"], 0,
                    "20 is at index 4; 45 would sit between 40 and 50 but isn't there."),
            fill("Fill in the condition so this returns the upper bound (first index with a value > x). It should print 4.", """
                a = [1, 2, 2, 2, 5]
                x = 2
                lo, hi = 0, len(a)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if ____:
                        lo = mid + 1
                    else:
                        hi = mid
                print(lo)
                """, ["a[mid] <= x", "a[mid] < x", "a[mid] >= x", "a[mid] > x"], 0,
                 "Skip every value <= x, so lo lands on the first value strictly greater. `<` gives the lower bound, 1.", expect="4"),
            scenario("An IRCTC-style service keeps a day's 50,000 train departures sorted by time. A user asks for the first train leaving at or after 18:30. What do you use?",
                     ["Lower bound on the sorted times: O(log n)", "Upper bound on the sorted times", "A linear scan from the start", "Sort the list again on every query"], 0,
                     "'At or after' means the first time >= 18:30: that's the lower bound. Upper bound would skip a train leaving exactly at 18:30."),
            concept("How do you count how many times x appears in a sorted array of n items in O(log n)?",
                    ["upper_bound(x) − lower_bound(x)", "Find x, then walk left and right", "lower_bound(x) − 1", "Binary search for x twice and add 1"], 0,
                    "Walking from a match is O(count), which is O(n) if every item equals x."),
            concept("Why is `std::lower_bound(s.begin(), s.end(), x)` slow on a `std::set`, and what should you call instead?",
                    ["Set iterators aren't random access, so each jump walks node by node (O(n)); call `s.lower_bound(x)`",
                     "Sets aren't sorted; sort first", "It's fine: both are O(log n)", "It doesn't compile on a set"], 0,
                    "The member function uses the tree's structure for O(log n). The free function only works well with random-access iterators."),
            order("Put the lines in order to build a lower bound function that prints 2.", [
                "def lower_bound(a, x):",
                "    lo, hi = 0, len(a)",
                "    while lo < hi:",
                "        mid = (lo + hi) // 2",
                "        if a[mid] < x: lo = mid + 1",
                "        else: hi = mid",
                "    return lo",
                "print(lower_bound([3, 8, 15, 15, 21], 15))",
            ], "Initialise the half-open range, loop while it's non-empty, and keep mid only when it might be the answer.", expect="2"),
        ],
        hook=hook(
            "Results are pinned on the notice board, sorted by roll number. You don't read from the top: you jump to the middle sheet, see 2300 when you're 1745, and ignore everything to the right. Three or four jumps and you've found your row.",
            "Fix what lo and hi mean, keep it true, and the range must shrink every step.",
        ),
    ),
    topic(
        "algo-bs-answer", "Binary search on the answer", "interview", 3, 5, 22,
        covers=[
            "Monotonic predicates: false, false, ..., true, true",
            "Minimum capacity and minimum speed problems (ship within D days, eat within H hours)",
            "Splitting an array into k parts to minimise the largest sum",
            "Searching on real numbers with a fixed number of iterations",
            "Median of two sorted arrays by binary searching a partition",
            "Proving the predicate is monotonic, and picking lo and hi",
        ],
        brief=md("""
            - If a yes/no question `ok(v)` flips **once** as v grows (no, no, ..., yes, yes), binary search finds the first yes, even with no array in sight.
            - Shape: "find the **minimum** v such that it's possible" or "the **maximum** v such that it still works".
            - Write `ok(v)` as a greedy O(n) check, then search v over `[lo, hi]`: total O(n log(range)).
            - Bounds matter: min capacity starts at `max(w)` (one item must fit), ends at `sum(w)`.
            - Split into k contiguous parts minimising the largest sum is the same problem with k days.
            - Real numbers: run a fixed 60-100 iterations instead of `while hi - lo > eps`.
            - Median of two sorted arrays: binary search how many items the smaller array puts in the left half: O(log min(m, n)).
            - **Trap:** a predicate that isn't monotonic ("exactly D days") makes the search silently wrong.
        """),
        deep=md("""
            ### The idea
            Binary search doesn't need an array. It needs a yes/no question whose answers look like `F F F F T T T` as the value grows. Then "first T" is a lower bound over values instead of indices.

            ```python
            def first_true(lo, hi, ok):      # assumes ok(hi) is True
                while lo < hi:
                    mid = (lo + hi) // 2
                    if ok(mid):
                        hi = mid             # mid works; maybe something smaller does too
                    else:
                        lo = mid + 1         # mid fails, so everything below fails
                return lo
            ```

            For "largest v that still works" flip it: search for the first v that fails and subtract one, or round mid up (`(lo + hi + 1) // 2`) with `lo = mid` on success.

            ### Worked example: minimum truck capacity
            A warehouse ships parcels of weights `w` **in order**; each day one truck leaves carrying a prefix of what's left without exceeding capacity c. What's the smallest c that finishes in D days?

            - `ok(c)`: greedily fill each day; count days; return `days <= D`. O(n).
            - Monotonic: if c finishes in D days, c + 1 can copy the same plan. So answers go F...F T...T.
            - Bounds: `lo = max(w)` (the heaviest parcel must fit), `hi = sum(w)` (one day).

            ```python
            def days_needed(w, cap):
                days, load = 1, 0
                for x in w:
                    if load + x > cap:
                        days, load = days + 1, 0
                    load += x
                return days

            def min_capacity(w, d):
                lo, hi = max(w), sum(w)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if days_needed(w, mid) <= d: hi = mid
                    else: lo = mid + 1
                return lo

            print(min_capacity([4, 8, 2, 7, 3, 6], 3))   # 12
            ```

            ```cpp
            long long minCapacity(const vector<int>& w, int d) {
                long long lo = *max_element(w.begin(), w.end());
                long long hi = accumulate(w.begin(), w.end(), 0LL);
                auto days = [&](long long cap) {
                    int used = 1; long long load = 0;
                    for (int x : w) { if (load + x > cap) { used++; load = 0; } load += x; }
                    return used;
                };
                while (lo < hi) {
                    long long mid = lo + (hi - lo) / 2;
                    if (days(mid) <= d) hi = mid; else lo = mid + 1;
                }
                return lo;
            }
            ```

            ```java
            static long minCapacity(int[] w, int d) {
                long lo = 0, hi = 0;
                for (int x : w) { lo = Math.max(lo, x); hi += x; }
                while (lo < hi) {
                    long mid = lo + (hi - lo) / 2;
                    int used = 1; long load = 0;
                    for (int x : w) { if (load + x > mid) { used++; load = 0; } load += x; }
                    if (used <= d) hi = mid; else lo = mid + 1;
                }
                return lo;
            }
            ```

            Cost: O(n log(sum)). With n = 10⁵ and weights up to 10⁴, that's about 10⁵ × 30 steps. Note the sums in `long long`/`long`.

            **Same skeleton, different story:** a student reading chapters of `p[i]` pages at k pages an hour (one chapter at a time, leftover hour wasted) needs `sum(ceil(p[i] / k))` hours; find the smallest k within H hours. **Split an array into k contiguous parts minimising the largest part sum** is the truck problem with k days.

            ### Proving monotonicity, and the trap
            Before coding, say one sentence: "if v works then v + 1 also works, because ...". If you can't, the search may be wrong. "Finish in **exactly** D days" isn't monotonic (a huge capacity finishes in 1 day); "at most D days" is. Also check that `ok(hi)` is really true, or handle "impossible".

            ### Real numbers
            For a real-valued answer (a square root, a maximum average, a time when two trains meet), keep floats and loop a fixed number of times:

            ```python
            lo, hi = 1.0, 2.0
            for _ in range(60):          # each pass halves the gap
                mid = (lo + hi) / 2
                if mid * mid < 2: lo = mid
                else: hi = mid
            print(f"{lo:.4f}")           # 1.4142
            ```

            `while hi - lo > 1e-9` can loop forever when the gap can't shrink below the float spacing at large values. 100 iterations shrink any range by 2¹⁰⁰.

            ### Median of two sorted arrays
            A FAANG favourite. Split both arrays so the combined left side has `half = (m + n + 1) // 2` items: take `i` from the smaller array `a` and `j = half - i` from `b`. The split is right when `a[i-1] <= b[j]` and `b[j-1] <= a[i]` (treat missing sides as ±infinity). If `a[i-1] > b[j]`, `i` is too big; otherwise too small. Then the median is `max(left sides)` for odd totals, or the average of `max(left sides)` and `min(right sides)`. Searching i over `[0, m]` on the smaller array gives O(log min(m, n)), and keeps j in range.

            Use it when: the question asks for a minimum or maximum value, the input is large, and checking one candidate value is easy.
        """),
        interview=[
            card("How do you recognise a binary-search-on-the-answer problem?",
                 "It asks for the minimum (or maximum) value that makes something feasible, checking one candidate is easy (often a greedy O(n) pass), and feasibility is monotonic in the value. Then binary search over the value range.",
                 twists=["The problem says 'maximise the minimum distance between chosen points'. Is this the same pattern?"]),
            card("Minimum capacity to ship parcels in order within D days: approach and complexity?",
                 "Binary search capacity in `[max(w), sum(w)]`; for each candidate, greedily count days in O(n). Total O(n log(sum w)).",
                 twists=["Why can't `lo` start at 1?", "What changes if parcels can go in any order?"], trap=True),
            card("Why is it valid to binary search here? Prove it.",
                 "Show monotonicity: any plan that works with capacity c also works with c + 1, so once feasible, every larger value is feasible. The answers form F...F T...T and the first T is the answer.",
                 twists=["Give a predicate in a similar problem that is NOT monotonic."]),
            card("How do you binary search on real numbers?",
                 "Keep lo and hi as floats, set lo or hi to mid each step, and run a fixed number of iterations (60-100) rather than looping until `hi - lo < eps`, which may never happen for large values.",
                 twists=["How many iterations shrink a range of 10⁹ to 10⁻⁶?"]),
            card("Median of two sorted arrays in O(log(min(m, n))): explain.",
                 "Binary search how many elements i the smaller array contributes to the left half; j = half − i come from the other. The partition is valid when `a[i-1] <= b[j]` and `b[j-1] <= a[i]`; move i left or right based on which inequality fails, using ±infinity at the edges.",
                 twists=["Why search on the smaller array?", "How do you get the k-th smallest of two sorted arrays instead?"]),
        ],
        checks=[
            predict("""
                def days_needed(w, cap):
                    days, load = 1, 0
                    for x in w:
                        if load + x > cap:
                            days, load = days + 1, 0
                        load += x
                    return days

                def min_capacity(w, d):
                    lo, hi = max(w), sum(w)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if days_needed(w, mid) <= d: hi = mid
                        else: lo = mid + 1
                    return lo

                print(min_capacity([4, 8, 2, 7, 3, 6], 3))
                """, ["12", "10", "15", "30"], 0,
                    "With 12: [4, 8], [2, 7, 3], [6]. With 11 the greedy needs four days."),
            predict("""
                vector<int> pages{30, 11, 23, 4, 20};
                int H = 6;
                auto hours = [&](int k) {
                    long long h = 0;
                    for (int p : pages) h += (p + k - 1) / k;
                    return h;
                };
                int lo = 1, hi = *max_element(pages.begin(), pages.end());
                while (lo < hi) {
                    int mid = lo + (hi - lo) / 2;
                    if (hours(mid) <= H) hi = mid; else lo = mid + 1;
                }
                cout << lo << "\\n";
                """, ["23", "20", "30", "22"], 0,
                    "At 23 pages an hour the chapters take 2+1+1+1+1 = 6 hours; at 22 they take 7.", lang="cpp"),
            predict("""
                int[] a = {5, 1, 9, 3, 6, 2};
                int k = 3;
                int lo = 0, hi = 0;
                for (int x : a) { lo = Math.max(lo, x); hi += x; }
                while (lo < hi) {
                    int mid = lo + (hi - lo) / 2, parts = 1, sum = 0;
                    for (int x : a) {
                        if (sum + x > mid) { parts++; sum = 0; }
                        sum += x;
                    }
                    if (parts <= k) hi = mid; else lo = mid + 1;
                }
                System.out.println(lo);
                """, ["11", "9", "10", "12"], 0,
                    "With a limit of 11 the parts are [5, 1], [9], [3, 6, 2]. With 10 the greedy needs four parts.", lang="java"),
            predict("""
                lo, hi = 1.0, 2.0
                for _ in range(60):
                    mid = (lo + hi) / 2
                    if mid * mid < 2:
                        lo = mid
                    else:
                        hi = mid
                print(f"{lo:.4f}")
                """, ["1.4142", "1.5000", "1.4143", "1.0000"], 0,
                    "Sixty halvings pin down √2 far beyond four decimals."),
            predict("""
                def median_two(a, b):
                    if len(a) > len(b):
                        a, b = b, a
                    m, n = len(a), len(b)
                    half = (m + n + 1) // 2
                    lo, hi = 0, m
                    while lo <= hi:
                        i = (lo + hi) // 2
                        j = half - i
                        al = a[i - 1] if i > 0 else float("-inf")
                        ar = a[i] if i < m else float("inf")
                        bl = b[j - 1] if j > 0 else float("-inf")
                        br = b[j] if j < n else float("inf")
                        if al <= br and bl <= ar:
                            if (m + n) % 2:
                                return max(al, bl)
                            return (max(al, bl) + min(ar, br)) / 2
                        if al > br:
                            hi = i - 1
                        else:
                            lo = i + 1

                print(median_two([1, 3], [2]), median_two([1, 2], [3, 4]), median_two([], [5]))
                """, ["2 2.5 5", "2 2 5", "2.0 2.5 5.0", "Error: IndexError"], 0,
                    "Odd totals return the larger left side (an int here); even totals average the middle two. The empty array is handled by the ±infinity guards."),
            review("An AI wrote this minimum-capacity search. On which input does it give a wrong answer?", """
                def days_needed(w, cap):
                    days, load = 1, 0
                    for x in w:
                        if load + x > cap:
                            days, load = days + 1, 0
                        load += x
                    return days

                def min_capacity(w, d):
                    lo, hi = 1, sum(w)
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if days_needed(w, mid) <= d: hi = mid
                        else: lo = mid + 1
                    return lo
                """, ["w = [9, 1, 1], d = 3: it returns 2, but a 9 can't fit in a 2-tonne truck",
                      "w = [4, 8, 2, 7, 3, 6], d = 3", "Any input where d = 1", "Nothing is wrong"], 0,
                     "`days_needed` never rejects a parcel heavier than cap, so tiny capacities look feasible. Start lo at max(w)."),
            concept("Which predicate is monotonic in capacity c, so binary search is safe?",
                    ["'All parcels ship in at most D days'", "'All parcels ship in exactly D days'",
                     "'The number of days used is even'", "'The last day carries less than c / 2'"], 0,
                    "More capacity never needs more days, so 'at most D' flips once. 'Exactly D' is true only for a band of values."),
            scenario("A coaching centre must hand n answer scripts, in roll-number order, to k teachers. Each teacher gets a contiguous block and the slowest teacher's page count decides when results come out. n = 10⁵. What do you do?",
                     ["Binary search the max pages per teacher; check each guess with a greedy O(n) pass",
                      "Try every way to place k − 1 cuts", "Sort the scripts by pages first", "Give each teacher n / k scripts"], 0,
                    "It's 'minimise the largest part sum'. Sorting would break the required order; equal counts ignore page sizes."),
            fill("Fill in the starting `lo` so the answer is correct. It should print 9.", """
                def days_needed(w, cap):
                    days, load = 1, 0
                    for x in w:
                        if load + x > cap:
                            days, load = days + 1, 0
                        load += x
                    return days

                w, d = [9, 1, 1], 3
                lo, hi = ____, sum(w)
                while lo < hi:
                    mid = (lo + hi) // 2
                    if days_needed(w, mid) <= d: hi = mid
                    else: lo = mid + 1
                print(lo)
                """, ["max(w)", "1", "min(w)", "0"], 0,
                 "Every capacity below the heaviest parcel is impossible, but this greedy can't tell, so the search must not look there.", expect="9"),
            concept("n = 10⁵ items with values up to 10⁹, and an O(n) feasibility check. What does binary search on the answer cost?",
                    ["About O(n log(sum)) ≈ 10⁵ × 47 steps", "O(n²)", "O(n log n) for a sort, then O(1)", "O(sum) ≈ 10¹⁴ steps"], 0,
                    "The value range is up to 10¹⁴, so about 47 halvings, each an O(n) check."),
            concept("In median of two sorted arrays, why binary search over the smaller array?",
                    ["It makes the search O(log min(m, n)) and keeps j = half − i inside the larger array",
                     "The larger array may be unsorted", "It avoids floating-point division", "It doesn't matter"], 0,
                    "If i ranged over the larger array, j could go negative or past the end of the smaller one."),
            order("Put the generic 'first value where ok is true' search in order (prints 7: the first v with v² ≥ 40).", [
                "def first_true(lo, hi, ok):",
                "    while lo < hi:",
                "        mid = (lo + hi) // 2",
                "        if ok(mid): hi = mid",
                "        else: lo = mid + 1",
                "    return lo",
                "print(first_true(0, 40, lambda v: v * v >= 40))",
            ], "Keep mid when it works, skip past it when it doesn't.", expect="7"),
        ],
        hook=hook(
            "Buying a power bank for a trip, you don't test every capacity. 20,000 mAh lasts the trip, so bigger ones do too; 5,000 doesn't, so smaller ones don't either. You only need the boundary.",
            "If 'it works' flips once as the value grows, binary search the value.",
        ),
    ),
    topic(
        "algo-sort-algorithms", "Sorting algorithms and their trade-offs", "core", 3, 5, 24,
        covers=[
            "Bubble, insertion and selection sort, and why they are O(n²)",
            "Merge sort and its stability",
            "Quick sort: partitioning, pivot choice and the O(n²) worst case",
            "Heap sort",
            "Counting, radix and bucket sort, and the Ω(n log n) comparison bound",
            "What the built-in sorts use: Timsort, introsort, dual-pivot quicksort",
        ],
        brief=md("""
            - **Bubble, selection, insertion:** O(n²) because they fix one element per pass. Insertion sort is O(n + inversions), so it's fast on nearly sorted data and tiny arrays.
            - **Merge sort:** split, sort halves, merge. Always O(n log n), O(n) extra space, **stable** if ties take from the left.
            - **Quick sort:** partition around a pivot. O(n log n) on average, **O(n²)** when pivots are always extremes (sorted input, first-element pivot). In place, not stable.
            - **Heap sort:** O(n log n) worst case, O(1) extra space, not stable, cache-unfriendly.
            - Comparison sorts need Ω(n log n) comparisons. **Counting** (O(n + k)), **radix** and **bucket** sort beat it by not comparing.
            - Built-ins: Python Timsort (stable), C++ `std::sort` introsort (not stable), Java primitives dual-pivot quicksort, Java objects TimSort (stable).
            - **Trap:** calling `std::sort` when equal keys must keep their order: use `std::stable_sort`.
        """),
        deep=md("""
            ### The quadratic three
            - **Bubble sort** swaps neighbours that are out of order; each pass bubbles the largest to the end. With an early exit when a pass makes no swap, the best case is O(n). Stable.
            - **Selection sort** picks the minimum of the rest and swaps it into place. Always O(n²) comparisons but at most n − 1 swaps (useful when writes are expensive). Not stable in its swap form.
            - **Insertion sort** grows a sorted prefix, shifting bigger items right. Each shift fixes exactly one **inversion** (a pair out of order), so it costs O(n + inversions). That's why real libraries use it for runs under a few dozen items.

            All three are O(n²) in the worst case because a reversed array has n(n − 1)/2 inversions and each step removes at most one.

            ### Merge sort
            Split in half, sort each half, merge two sorted lists by repeatedly taking the smaller head.

            ```python
            def merge_sort(a):
                if len(a) <= 1:
                    return a
                mid = len(a) // 2
                left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
                out, i, j = [], 0, 0
                while i < len(left) and j < len(right):
                    if left[i] <= right[j]:          # <= keeps it stable
                        out.append(left[i]); i += 1
                    else:
                        out.append(right[j]); j += 1
                return out + left[i:] + right[j:]
            ```

            ```cpp
            void mergeSort(vector<int>& a, int lo, int hi, vector<int>& tmp) {   // sorts [lo, hi)
                if (hi - lo <= 1) return;
                int mid = lo + (hi - lo) / 2;
                mergeSort(a, lo, mid, tmp); mergeSort(a, mid, hi, tmp);
                int i = lo, j = mid, k = lo;
                while (i < mid && j < hi) tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
                while (i < mid) tmp[k++] = a[i++];
                while (j < hi) tmp[k++] = a[j++];
                copy(tmp.begin() + lo, tmp.begin() + hi, a.begin() + lo);
            }
            ```

            ```java
            static void mergeSort(int[] a, int lo, int hi, int[] tmp) {          // sorts [lo, hi)
                if (hi - lo <= 1) return;
                int mid = (lo + hi) >>> 1;
                mergeSort(a, lo, mid, tmp); mergeSort(a, mid, hi, tmp);
                int i = lo, j = mid, k = lo;
                while (i < mid && j < hi) tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
                while (i < mid) tmp[k++] = a[i++];
                while (j < hi) tmp[k++] = a[j++];
                System.arraycopy(tmp, lo, a, lo, hi - lo);
            }
            ```

            log n levels × O(n) merging per level = O(n log n) in every case. It needs O(n) scratch space for arrays, but sorts linked lists with no extra array, and it's the basis of **external sorting** (sorting files bigger than RAM in sorted chunks, then merging).

            **Stability** means equal keys keep their original order. Sort Swiggy orders by time, then stably by restaurant, and each restaurant's orders stay in time order. Using `<` instead of `<=` in the merge silently breaks this.

            ### Quick sort
            Choose a pivot, **partition** so smaller items go left and larger go right, then recurse on both sides. Lomuto partition (pivot = last element) is easiest to write; Hoare's does fewer swaps.

            ```python
            def partition(a, lo, hi):            # Lomuto, pivot a[hi]
                pivot, i = a[hi], lo
                for j in range(lo, hi):
                    if a[j] < pivot:
                        a[i], a[j] = a[j], a[i]
                        i += 1
                a[i], a[hi] = a[hi], a[i]
                return i                         # pivot's final index
            ```

            Balanced splits give O(n log n). If the pivot is always the smallest or largest (already sorted input with a first- or last-element pivot), each level removes one item: **O(n²)** time and O(n) recursion depth. Defences: random pivot or median-of-three, recurse into the smaller side first (stack O(log n)), and **three-way partitioning** (`< p`, `== p`, `> p`) when there are many duplicates. Quick sort wins in practice through cache-friendly in-place scanning.

            ### Heap sort
            Build a max-heap in O(n) (heapify), then swap the root to the end and sift down, n times. O(n log n) worst case and O(1) extra space, but it jumps around memory and isn't stable, so it's usually slower than quick sort.

            ### Beating n log n
            A comparison sort is a decision tree with n! leaves, so its height is at least log₂(n!) ≈ n log₂ n. To go faster you must use the values themselves:

            - **Counting sort:** count each value in `[0, k]`, then output in order: O(n + k). Perfect for exam marks out of 100.
            - **Radix sort (LSD):** stable counting sort by each digit, least significant first: O(d·(n + b)) for d digits in base b. Sorts 10⁷ six-digit PIN codes quickly.
            - **Bucket sort:** spread values that are roughly uniform over buckets, sort each: O(n) on average.

            ### What the libraries really do
            | Language | Call | Algorithm | Stable |
            |---|---|---|---|
            | Python | `list.sort`, `sorted` | Timsort (3.11+ uses Powersort's merge rule) | yes |
            | C++ | `std::sort` | introsort: quick sort, heap sort if recursion gets deep, insertion sort for small parts | no |
            | C++ | `std::stable_sort` | merge sort | yes |
            | Java | `Arrays.sort(int[])` | dual-pivot quicksort | n/a for primitives |
            | Java | `Arrays.sort(T[])`, `List.sort` | TimSort | yes |

            Timsort finds already-sorted runs and merges them, so sorted or nearly sorted data takes O(n). Introsort's heap sort fallback is why C++ guarantees O(n log n) comparisons since C++11.

            Use it when: you need to explain or adapt a sort (custom merge, partition tricks); otherwise call the library sort.
        """),
        interview=[
            card("Compare merge sort and quick sort.",
                 "Both average O(n log n). Merge sort is O(n log n) worst case and stable but needs O(n) extra space for arrays. Quick sort is in place and faster in practice thanks to cache locality, but is O(n²) in the worst case and not stable.",
                 twists=["Which would you use for a linked list, and why?", "Which for sorting a 50 GB log file on a laptop with 8 GB of RAM?"]),
            card("When does quick sort hit O(n²), and how do you prevent it?",
                 "When every pivot is the smallest or largest element, e.g. a sorted array with a first- or last-element pivot, or all-equal values with a two-way partition. Use a random or median-of-three pivot, three-way partitioning for duplicates, and recurse on the smaller side to bound the stack.",
                 twists=["An attacker can choose your input. What's the safest choice?"], trap=True),
            card("What is a stable sort and when does it matter?",
                 "A stable sort keeps equal keys in their original order. It matters when sorting by several keys in passes (sort by secondary key, then stably by primary) or when the existing order means something, such as arrival time.",
                 twists=["Is `std::sort` stable? Is Java's `Arrays.sort(int[])`? Does it matter for ints?"], trap=True),
            card("Why can't comparison sorts beat O(n log n)?",
                 "Each comparison has two outcomes, so k comparisons distinguish at most 2ᵏ orderings. There are n! orderings, so you need k ≥ log₂(n!) = Θ(n log n).",
                 twists=["Then how does counting sort run in O(n)?"]),
            card("Which sort is best for nearly sorted data?",
                 "Insertion sort, at O(n + inversions), and Timsort, which detects existing runs and does O(n) work on sorted input. That's why Python and Java object sorts are so fast on almost-sorted lists.",
                 twists=["Each element is at most k positions from its final place. What's the best bound you can get?"]),
            card("What do Python, C++ and Java use for their built-in sorts?",
                 "Python: Timsort, stable. C++ `std::sort`: introsort (quick sort with heap sort fallback and insertion sort for small ranges), not stable; `std::stable_sort` is merge-based. Java: dual-pivot quicksort for primitive arrays and TimSort, stable, for objects.",
                 twists=["Why might Java use different algorithms for `int[]` and `Integer[]`?"]),
        ],
        checks=[
            predict("""
                def merge_sort(a):
                    if len(a) <= 1:
                        return a
                    mid = len(a) // 2
                    left, right = merge_sort(a[:mid]), merge_sort(a[mid:])
                    out, i, j = [], 0, 0
                    while i < len(left) and j < len(right):
                        if left[i] <= right[j]:
                            out.append(left[i]); i += 1
                        else:
                            out.append(right[j]); j += 1
                    return out + left[i:] + right[j:]

                print(merge_sort([52, 17, 64, 8, 33, 17, 90]))
                """, ["[8, 17, 17, 33, 52, 64, 90]", "[8, 17, 33, 52, 64, 90]", "[90, 64, 52, 33, 17, 17, 8]", "[17, 52, 8, 64, 17, 33, 90]"], 0,
                    "Merge sort keeps duplicates and returns ascending order."),
            predict("""
                def insertion_shifts(a):
                    a, shifts = a[:], 0
                    for i in range(1, len(a)):
                        key, j = a[i], i - 1
                        while j >= 0 and a[j] > key:
                            a[j + 1] = a[j]
                            j -= 1
                            shifts += 1
                        a[j + 1] = key
                    return shifts

                print(insertion_shifts([4, 2, 5, 1, 3]))
                """, ["6", "4", "10", "5"], 0,
                    "Each shift fixes one inversion. The pairs out of order are (4,2), (4,1), (4,3), (2,1), (5,1), (5,3)."),
            predict("""
                def partition(a, lo, hi):
                    pivot, i = a[hi], lo
                    for j in range(lo, hi):
                        if a[j] < pivot:
                            a[i], a[j] = a[j], a[i]
                            i += 1
                    a[i], a[hi] = a[hi], a[i]
                    return i

                a = [7, 2, 9, 4, 5]
                p = partition(a, 0, 4)
                print(p, a)
                """, ["2 [2, 4, 5, 7, 9]", "4 [2, 4, 5, 7, 9]", "2 [2, 4, 5, 9, 7]", "1 [2, 5, 4, 7, 9]"], 0,
                    "2 and 4 are smaller than the pivot 5, so 5 lands at index 2. Here the rest happens to end sorted; in general it only ends partitioned."),
            predict("""
                vector<pair<int, char>> v{{2, 'a'}, {1, 'b'}, {2, 'c'}, {1, 'd'}};
                stable_sort(v.begin(), v.end(), [](const auto& x, const auto& y) { return x.first < y.first; });
                for (auto& [k, c] : v) cout << c;
                cout << "\\n";
                """, ["bdac", "dbca", "bdca", "abcd"], 0,
                    "Sorted by number only; stable_sort keeps b before d and a before c.", lang="cpp"),
            predict("""
                String[] names = {"Ravi", "Asha", "Meera", "Om", "Kiran", "Jai"};
                Arrays.sort(names, Comparator.comparingInt(String::length));
                System.out.println(String.join(",", names));
                """, ["Om,Jai,Ravi,Asha,Meera,Kiran", "Om,Jai,Asha,Ravi,Kiran,Meera", "Jai,Om,Asha,Ravi,Kiran,Meera", "Ravi,Asha,Meera,Om,Kiran,Jai"], 0,
                    "Object arrays use TimSort, which is stable: equal lengths keep their input order.", lang="java"),
            review("An AI wrote this quick sort for sorting 10⁵ transaction IDs that usually arrive already sorted. What's the problem?", """
                def quick_sort(a):
                    if len(a) <= 1:
                        return a
                    pivot = a[0]
                    smaller = [x for x in a[1:] if x < pivot]
                    larger = [x for x in a[1:] if x >= pivot]
                    return quick_sort(smaller) + [pivot] + quick_sort(larger)
                """, ["Line 4: on sorted input the first element is always the minimum, so it's O(n²) and the recursion goes 10⁵ deep",
                      "Line 6: `>=` loses duplicates", "Line 7: concatenation makes it unstable", "Nothing is wrong"], 0,
                     "Each call peels off one item. Python hits RecursionError near depth 1000. Use a random pivot, or just call sorted()."),
            review("An AI wrote this merge step to sort orders by delivery slot, keeping earlier orders first within a slot. What's wrong?", """
                def merge(left, right):          # items are (order_id, slot)
                    out, i, j = [], 0, 0
                    while i < len(left) and j < len(right):
                        if left[i][1] < right[j][1]:
                            out.append(left[i]); i += 1
                        else:
                            out.append(right[j]); j += 1
                    return out + left[i:] + right[j:]
                """, ["Line 4: on equal slots it takes from the right first, so the sort isn't stable",
                      "Line 8: leftovers are added in the wrong order", "Line 3: should be `or`", "Nothing is wrong"], 0,
                     "With `<`, a tie picks the right-hand (later) item. Use `<=` so equal keys keep their original order."),
            fill("Fill in the comparison so the merge is stable. It should print `A1 B1 A2 B2`.", """
                def merge(left, right):
                    out, i, j = [], 0, 0
                    while i < len(left) and j < len(right):
                        if left[i][1] ____ right[j][1]:
                            out.append(left[i]); i += 1
                        else:
                            out.append(right[j]); j += 1
                    return out + left[i:] + right[j:]

                res = merge([("A1", 1), ("A2", 2)], [("B1", 1), ("B2", 2)])
                print(" ".join(name for name, _ in res))
                """, ["<=", "<", ">="], 0,
                 "On ties, take the left item: it came first in the input. `<` prints B1 A1 B2 A2.", expect="A1 B1 A2 B2"),
            concept("Counting sort runs in O(n + k). Why doesn't that contradict the Ω(n log n) lower bound?",
                    ["The bound only applies to sorts that learn the order by comparing elements", "Counting sort is secretly O(n log n)",
                     "The bound only applies to unstable sorts", "The bound is for linked lists only"], 0,
                    "Counting sort reads values as array indices, which comparison sorts can't do. It needs a small value range k."),
            scenario("A board exam portal must sort 10⁷ marks, each an integer from 0 to 100, as fast as possible. What do you pick?",
                     ["Counting sort: O(n + 101)", "Quick sort with a random pivot", "Merge sort, for stability", "Heap sort, for O(1) space"], 0,
                     "With only 101 possible values, counting beats any O(n log n) comparison sort, and a prefix-sum version is stable too."),
            concept("Which of these is NOT stable?",
                    ["C++ `std::sort`", "Python `sorted`", "Java `Collections.sort`", "C++ `std::stable_sort`"], 0,
                    "`std::sort` is introsort; equal elements may be reordered."),
            order("Put insertion sort in order so it prints `[1, 2, 3, 5, 8]`.", [
                "a = [5, 2, 8, 1, 3]",
                "for i in range(1, len(a)):",
                "    key, j = a[i], i - 1",
                "    while j >= 0 and a[j] > key:",
                "        a[j + 1] = a[j]",
                "        j -= 1",
                "    a[j + 1] = key",
                "print(a)",
            ], "Take the next item, shift bigger items in the sorted prefix right, and drop the item into the gap.", expect="[1, 2, 3, 5, 8]"),
        ],
        hook=hook(
            "Sorting exam papers alone, you pick each paper and slide it into place in your pile (insertion). With friends, everyone sorts a stack and you merge the stacks (merge sort). Or you pick a pivot mark like 50 and split into two heaps first (quick sort).",
            "Merge is safe and stable, quick is fast but needs good pivots, and counting wins when values are few.",
        ),
    ),
    topic(
        "algo-sort-applications", "Sorting as a tool: custom orders, quickselect, inversions", "interview", 3, 5, 24,
        covers=[
            "Sorting with custom keys and comparators (and the contract they must obey)",
            "Sorting pairs and intervals, then merging overlaps",
            "Quickselect for the k-th element (and nth_element, heaps)",
            "Counting inversions with merge sort",
            "Largest number formed from an array",
            "Sort then sweep: events, overlaps and two pointers",
        ],
        brief=md("""
            - Sort by a **key** when you can: Python `key=lambda p: (-p.runs, p.name)` sorts runs descending, then names ascending.
            - A comparator must be consistent: C++ needs a strict `<` (never `<=`); in Java use `Integer.compare`, never `a - b` (overflow).
            - Tuples, pairs and arrays compare **lexicographically**, so sorting intervals sorts by start, then end.
            - **Merge intervals:** sort by start; extend the last interval while the next one starts before it ends.
            - **Quickselect** finds the k-th smallest in O(n) average (O(n²) worst) without a full sort. C++: `nth_element`.
            - **Inversions:** merge sort counts them in O(n log n); when a right item wins, add the items left in the left half.
            - **Largest number:** order strings so `a + b > b + a`; all zeros gives `"0"`.
            - **Sort then sweep:** turn intervals into +1/−1 events, sort, and scan.
            - **Trap:** at equal times, process ends before starts for half-open slots, or you over-count.
        """),
        deep=md("""
            Half of all "medium" interview problems are "sort, then do something linear". Sorting costs O(n log n) and buys you order: equal items become neighbours, overlaps become adjacent, and greedy choices become safe.

            ### Keys and comparators
            Prefer a **key** (computed once per item) over a comparator (called O(n log n) times). Sort a cricket squad by runs descending, ties by name:

            ```python
            players = [("Rohit", 88), ("Virat", 92), ("Gill", 88), ("Jadeja", 92)]
            players.sort(key=lambda p: (-p[1], p[0]))
            # [('Jadeja', 92), ('Virat', 92), ('Gill', 88), ('Rohit', 88)]
            ```

            ```cpp
            vector<pair<string, int>> players{{"Rohit", 88}, {"Virat", 92}, {"Gill", 88}, {"Jadeja", 92}};
            sort(players.begin(), players.end(), [](const auto& a, const auto& b) {
                if (a.second != b.second) return a.second > b.second;   // strict: never >=
                return a.first < b.first;
            });
            ```

            ```java
            record Player(String name, int runs) {}
            List<Player> players = new ArrayList<>(List.of(new Player("Rohit", 88), new Player("Virat", 92),
                    new Player("Gill", 88), new Player("Jadeja", 92)));
            players.sort(Comparator.comparingInt(Player::runs).reversed().thenComparing(Player::name));
            ```

            When the order isn't a simple key, Python needs `functools.cmp_to_key`. Every comparator must behave like a strict ordering: irreflexive (`cmp(a, a)` says "not less"), consistent and transitive. Break this and the results are wrong at best; in C++ a `<=` comparator is undefined behaviour and `std::sort` can run off the end of the array; Java's TimSort may throw "Comparison method violates its general contract!". Java's `(a, b) -> a - b` overflows for values far apart (5 − Integer.MIN_VALUE wraps negative): use `Integer.compare(a, b)`.

            ### Pairs and intervals
            Pairs sort lexicographically, which is exactly "by start, then by end" for intervals. Merging overlapping intervals (meeting slots, IRCTC seat reservations by station range) is sort + one pass:

            ```python
            def merge(iv):
                iv.sort()
                out = []
                for s, e in iv:
                    if out and s <= out[-1][1]:          # overlaps or touches the last one
                        out[-1][1] = max(out[-1][1], e)
                    else:
                        out.append([s, e])
                return out
            # merge([[9, 11], [1, 4], [3, 6], [6, 8]]) -> [[1, 8], [9, 11]]
            ```

            Decide with the interviewer whether touching intervals (`[1, 4]` and `[4, 5]`) merge; that's `<=` versus `<`. To pick the **most non-overlapping** intervals, sort by **end** instead and greedily keep each one that starts after the last kept end.

            ### Quickselect
            To find the k-th smallest you don't need full order. Partition (as in quick sort), then recurse only into the side containing index k. Average work n + n/2 + n/4 + ... = O(n); worst case O(n²) with bad pivots, so pick a random pivot. Median of medians guarantees O(n) but is slower in practice. C++ has `std::nth_element(v.begin(), v.begin() + k, v.end())`: afterwards `v[k]` is what a full sort would put there, smaller items are before it, larger after. For k-th largest in a stream, a size-k heap is O(n log k).

            ### Counting inversions
            An inversion is a pair `i < j` with `a[i] > a[j]`; it measures how far from sorted an array is (how different two rankings are, how many swaps bubble sort makes). Brute force is O(n²). During merge sort's merge, when an item from the right half is taken before the left half's remaining items, it forms an inversion with **every** item still in the left half:

            ```python
            def count_inv(a):
                if len(a) <= 1:
                    return a, 0
                m = len(a) // 2
                left, x = count_inv(a[:m])
                right, y = count_inv(a[m:])
                out, i, j, inv = [], 0, 0, x + y
                while i < len(left) and j < len(right):
                    if left[i] <= right[j]:
                        out.append(left[i]); i += 1
                    else:
                        out.append(right[j]); j += 1
                        inv += len(left) - i            # all remaining left items are bigger
                return out + left[i:] + right[j:], inv
            ```

            Use `<=` so equal values don't count, and a 64-bit counter in C++/Java: n = 10⁵ can give about 5·10⁹ inversions.

            ### Largest number from an array
            Given `[4, 42, 9, 407]`, arrange them to form the largest number. Sorting numerically fails (42 before 9), and so does plain string order (`"4"` vs `"42"`: should 4 or 42 go first? `"442" > "424"`, so 4). Order strings by `a + b > b + a`; this comparison is transitive, so sorting works. Result `"9442407"`. Edge case: `[0, 0]` must return `"0"`, not `"00"`.

            ### Sort then sweep
            "How many cricket nets are busy at once?" Turn each booking `[s, e)` into events `(s, +1)` and `(e, −1)`, sort, and keep a running total. Tuples sort `−1` before `+1` at the same time, so a net freed at 11:00 can be reused by an 11:00 booking. The same shape answers peak UPI transactions in flight, minimum rooms or platforms, and the "sort then two pointers" family (pair sums, 3-sum, closest pair).

            Use it when: the problem talks about order, overlaps, ranks or the k-th item, and n log n fits the limits.
        """),
        interview=[
            card("Merge overlapping intervals. Approach and complexity?",
                 "Sort by start, then scan: if the next interval starts at or before the last merged end, extend that end with `max`; otherwise start a new interval. O(n log n) for the sort, O(n) for the scan.",
                 twists=["The intervals arrive already sorted by start. What's the cost now?", "Should [1, 4] and [4, 5] merge? Who decides?"]),
            card("Find the k-th largest element without sorting the whole array.",
                 "Quickselect: partition around a random pivot and recurse only into the side holding the target index, O(n) average, O(n²) worst. Or keep a min-heap of size k, O(n log k), which also works on a stream.",
                 twists=["Which would you choose if the data arrives as a stream?", "How does `std::nth_element` leave the rest of the array?"]),
            card("Count inversions in an array of 10⁵ numbers.",
                 "Modified merge sort: when an element from the right half is placed before the remaining left-half elements, add the number of elements left in the left half. O(n log n). Use a 64-bit counter because the count can reach about n²/2.",
                 twists=["What does the inversion count tell you about insertion sort on that array?"], trap=True),
            card("Arrange numbers to form the largest possible number.",
                 "Convert to strings and sort with the comparator 'a before b if a + b > b + a', then join; if the result starts with '0', return '0'.",
                 twists=["Why does plain descending string order fail?", "Why is this comparator safe to sort with?"], trap=True),
            card("What's wrong with `(a, b) -> a - b` as a Java comparator, or `<=` in a C++ comparator?",
                 "`a - b` overflows when the values are far apart, giving the wrong sign. `<=` breaks the strict weak ordering `std::sort` requires (it says `a < a`), which is undefined behaviour and can crash. Use `Integer.compare` and a strict `<`.",
                 twists=["Which of these can make Java throw 'Comparison method violates its general contract'?"], trap=True),
        ],
        checks=[
            predict("""
                players = [("Rohit", 88), ("Virat", 92), ("Gill", 88), ("Jadeja", 92)]
                players.sort(key=lambda p: (-p[1], p[0]))
                print([name for name, _ in players])
                """, ["['Jadeja', 'Virat', 'Gill', 'Rohit']", "['Virat', 'Jadeja', 'Rohit', 'Gill']", "['Gill', 'Rohit', 'Jadeja', 'Virat']", "['Jadeja', 'Virat', 'Rohit', 'Gill']"], 0,
                    "Negating runs sorts them descending; ties fall back to the name, ascending."),
            predict("""
                from functools import cmp_to_key
                def largest(nums):
                    s = [str(x) for x in nums]
                    s.sort(key=cmp_to_key(lambda a, b: -1 if a + b > b + a else (1 if a + b < b + a else 0)))
                    out = "".join(s)
                    return "0" if out[0] == "0" else out

                print(largest([4, 42, 9, 407]), largest([0, 0]))
                """, ["9442407 0", "9424074 0", "9442407 00", "9407424 0"], 0,
                    "4 beats 42 because '442' > '424', and 42 beats 407 because '42407' > '40742'. All zeros collapse to '0'."),
            predict("""
                def count_inv(a):
                    if len(a) <= 1:
                        return a, 0
                    m = len(a) // 2
                    left, x = count_inv(a[:m])
                    right, y = count_inv(a[m:])
                    out, i, j, inv = [], 0, 0, x + y
                    while i < len(left) and j < len(right):
                        if left[i] <= right[j]:
                            out.append(left[i]); i += 1
                        else:
                            out.append(right[j]); j += 1
                            inv += len(left) - i
                    return out + left[i:] + right[j:], inv

                print(count_inv([3, 5, 1, 4, 2])[1])
                """, ["6", "5", "4", "10"], 0,
                    "The pairs out of order are (3,1), (3,2), (5,1), (5,4), (5,2) and (4,2)."),
            predict("""
                def quickselect(a, k):
                    a = a[:]
                    lo, hi = 0, len(a) - 1
                    while True:
                        pivot, i = a[hi], lo
                        for j in range(lo, hi):
                            if a[j] < pivot:
                                a[i], a[j] = a[j], a[i]
                                i += 1
                        a[i], a[hi] = a[hi], a[i]
                        if i == k:
                            return a[i]
                        if i < k:
                            lo = i + 1
                        else:
                            hi = i - 1

                print(quickselect([12, 3, 19, 7, 25, 1], 2), quickselect([12, 3, 19, 7, 25, 1], 5))
                """, ["7 25", "19 1", "3 19", "7 19"], 0,
                    "k is 0-based: sorted order is 1, 3, 7, 12, 19, 25, so index 2 is 7 and index 5 is 25."),
            predict("""
                vector<int> v{12, 3, 19, 7, 25, 1};
                nth_element(v.begin(), v.begin() + 3, v.end());
                cout << v[3] << "\\n";
                """, ["12", "7", "19", "3"], 0,
                    "After nth_element, v[3] holds what a full sort would put at index 3. The other positions are only partitioned.", lang="cpp"),
            predict("""
                Integer[] a = {5, Integer.MIN_VALUE, -3};
                Arrays.sort(a, (x, y) -> x - y);
                System.out.println(Arrays.toString(a));
                """, ["[5, -2147483648, -3]", "[-2147483648, -3, 5]", "[5, -3, -2147483648]", "Error: IllegalArgumentException"], 0,
                    "5 − Integer.MIN_VALUE overflows to a negative number, so the comparator claims 5 < MIN_VALUE. `Integer::compare` gives the right order.", lang="java"),
            review("An AI wrote this comparator to sort UPI transactions by amount. What's the real problem?", """
                struct Txn { long long amount; int id; };
                void sortTxns(vector<Txn>& t) {
                    sort(t.begin(), t.end(), [](const Txn& a, const Txn& b) {
                        return a.amount <= b.amount;
                    });
                }
                """, ["Line 4: `<=` breaks strict weak ordering; with equal amounts std::sort has undefined behaviour and can crash",
                      "Line 1: amount should be double", "Line 3: the lambda must take values, not references", "Nothing is wrong"], 0,
                     "A comparator must say `comp(a, a)` is false. Use `<`; if ties need an order, compare id next.", lang="cpp"),
            review("An AI wrote 'largest number from an array'. Which input breaks it?", """
                from functools import cmp_to_key
                def largest(nums):
                    s = [str(x) for x in nums]
                    s.sort(key=cmp_to_key(lambda a, b: (a + b < b + a) - (a + b > b + a)))
                    return "".join(s)
                """, ["[0, 0, 0]: it returns '000' instead of '0'", "[3, 30, 34]: wrong order", "[10, 2]: returns '102'", "Nothing breaks it"], 0,
                     "The comparator puts 'a' first when a + b is bigger, which is right, but leading zeros are never collapsed. Check `out[0] == '0'`."),
            scenario("A sports complex records net bookings as [start, end) hours, like [9, 11) and [11, 13). You must report the most nets in use at once. What do you do?",
                     ["Make (start, +1) and (end, −1) events, sort them with ends before starts at equal times, and track a running sum",
                      "Count bookings per hour with a nested loop over all pairs", "Sort by start and count how many share a start",
                      "Sort by length and take the longest"], 0,
                     "Sort then sweep is O(n log n). Processing an end before a start at 11:00 lets one net serve both bookings."),
            fill("Fill in the overlap test so touching intervals merge. It should print `[[1, 5], [7, 9]]`.", """
                def merge(iv):
                    iv.sort()
                    out = []
                    for s, e in iv:
                        if out and ____:
                            out[-1][1] = max(out[-1][1], e)
                        else:
                            out.append([s, e])
                    return out

                print(merge([[4, 5], [7, 9], [1, 4]]))
                """, ["s <= out[-1][1]", "s < out[-1][1]", "s >= out[-1][1]", "e <= out[-1][1]"], 0,
                 "After sorting, an interval overlaps or touches the last one when it starts at or before that one's end.", expect="[[1, 5], [7, 9]]"),
            concept("Quickselect's average and worst-case time for the k-th smallest of n items?",
                    ["O(n) average, O(n²) worst", "O(n log n) always", "O(log n) average, O(n) worst", "O(k log n) always"], 0,
                    "Each round keeps one side, so the work is n + n/2 + ... on average. Always-bad pivots keep almost everything."),
            order("Put the sweep in order so it prints 3, the peak number of overlapping bookings.", [
                "bookings = [(9, 11), (10, 12), (11, 13), (10, 11)]",
                "events = sorted([(s, 1) for s, _ in bookings] + [(e, -1) for _, e in bookings])",
                "cur = best = 0",
                "for _, d in events:",
                "    cur += d",
                "    best = max(best, cur)",
                "print(best)",
            ], "Build events, sort (ends sort before starts at the same time), then keep a running count and its maximum.", expect="3"),
        ],
        hook=hook(
            "A wedding caterer gets a pile of booking slips. Sorted by start time, overlapping events sit next to each other and clashes jump out in one pass. Unsorted, every slip has to be compared with every other.",
            "Sort first, and many problems become a single linear sweep.",
        ),
    ),
    topic(
        "algo-bs-variants", "Binary search variants: peaks, matrices, nearest values", "interview", 2, 5, 22,
        covers=[
            "Finding a peak element in an unsorted array",
            "Searching a 2D matrix: fully sorted (flatten) vs rows and columns sorted (staircase)",
            "K closest elements by binary searching the window start",
            "Searching an infinite or unknown-size array with exponential search",
            "Integer square root and nth root without overflow",
            "Minimum in a rotated sorted array, with and without duplicates",
        ],
        brief=md("""
            - Binary search works whenever one comparison can **throw away half**, sorted or not.
            - **Peak:** if `a[mid] < a[mid + 1]` a peak lies to the right, else at mid or left. O(log n), no sorting.
            - **Row-major sorted matrix:** treat it as one array: `m[mid // cols][mid % cols]`.
            - **Rows and columns sorted:** start top-right; go left if too big, down if too small: O(m + n).
            - **K closest to x:** binary search the window start in `[0, n − k]`.
            - **Unknown size:** double `hi` until `a[hi] >= x`, then search `[hi/2, hi]`: O(log p).
            - **isqrt:** largest m with `m * m <= n`; in C++/Java test `m <= n / m`.
            - **Rotated minimum:** compare `a[mid]` with `a[hi]`; on duplicates, `hi -= 1`.
            - **Trap:** comparing with `a[lo]` for the rotated minimum fails on an unrotated array.
        """),
        deep=md("""
            The real skill is spotting **what one comparison tells you**. If looking at `mid` lets you discard one side for sure, you have a binary search.

            ### Peak element
            A peak is bigger than its neighbours (treat outside the array as −∞). If `a[mid] < a[mid + 1]`, walking uphill to the right must hit a peak before the edge, so discard the left. Otherwise mid itself or something left of it is a peak.

            ```python
            def find_peak(a):
                lo, hi = 0, len(a) - 1
                while lo < hi:
                    mid = (lo + hi) // 2
                    if a[mid] < a[mid + 1]:
                        lo = mid + 1        # uphill to the right
                    else:
                        hi = mid            # mid or something left is a peak
                return lo
            # find_peak([1, 3, 8, 12, 9, 4, 2]) -> 3
            ```

            ```cpp
            int findPeak(const vector<int>& a) {
                int lo = 0, hi = (int)a.size() - 1;
                while (lo < hi) {
                    int mid = lo + (hi - lo) / 2;
                    if (a[mid] < a[mid + 1]) lo = mid + 1; else hi = mid;
                }
                return lo;
            }
            ```

            ```java
            static int findPeak(int[] a) {
                int lo = 0, hi = a.length - 1;
                while (lo < hi) {
                    int mid = (lo + hi) >>> 1;
                    if (a[mid] < a[mid + 1]) lo = mid + 1; else hi = mid;
                }
                return lo;
            }
            ```

            `mid + 1` is safe because `mid < hi`. This needs neighbours to differ; with plateaus (`[1, 2, 2, 2, 1]`) the halving argument breaks. Real use: finding the best setting of a unimodal function, such as the price that maximises revenue (ternary search does the same on real values).

            ### Two kinds of sorted matrix
            1. **Row-major sorted** (every row sorted, each row's first value bigger than the previous row's last): it's one sorted array of `rows × cols` cells. Binary search index `mid` and read `m[mid // cols][mid % cols]`: O(log(mn)).
            2. **Rows and columns each sorted**, but rows overlap: binary search doesn't split it cleanly. Start at the **top-right** corner: if the value is bigger than x, the whole column below is bigger, so go left; if smaller, the whole row to the left is smaller, so go down. Each step removes a row or column: O(m + n). The bottom-left corner works too; the top-left doesn't (both moves increase).

            ### K closest elements
            For a sorted array, the answer is a window `a[s : s + k]` with `s` in `[0, n − k]`. Compare the two candidates just outside a window starting at mid: if `x − a[mid] > a[mid + k] − x`, the left end is farther than the element just past the right end, so the window should start later. Otherwise start at mid or earlier. Ties keep the smaller elements.

            ```python
            def k_closest(a, k, x):
                lo, hi = 0, len(a) - k
                while lo < hi:
                    mid = (lo + hi) // 2
                    if x - a[mid] > a[mid + k] - x:
                        lo = mid + 1
                    else:
                        hi = mid
                return a[lo:lo + k]
            # k_closest([1, 3, 7, 8, 9, 15, 20], 3, 10) -> [7, 8, 9]
            ```

            O(log(n − k) + k), better than sorting by distance (O(n log n)) or a heap (O(n log k)).

            ### Infinite or unknown size
            A sorted log you can only read through `get(i)` (returning a sentinel past the end) has no `len`. **Exponential search:** check indices 1, 2, 4, 8, ... until `get(hi) >= x`, then binary search `[hi // 2, hi]`. If x sits at position p, both phases take O(log p). The same doubling trick finds an upper bound for binary search on the answer when you don't know how big the answer can get.

            ### Integer square root and nth root
            `isqrt(n)` is the largest m with `m² <= n`: a "last true" search, so round mid **up** to avoid an infinite loop.

            ```cpp
            long long isqrtLL(long long n) {
                long long lo = 0, hi = min(n, 3037000499LL);   // 3037000499² still fits in long long
                while (lo < hi) {
                    long long mid = lo + (hi - lo + 1) / 2;
                    if (mid <= n / mid) lo = mid; else hi = mid - 1;
                }
                return lo;
            }
            ```

            `mid * mid` overflows a 64-bit integer for n near 10¹⁸, so test `mid <= n / mid` (mid ≥ 1 here because it rounds up). Python has `math.isqrt` and never overflows. For an nth root, multiply step by step and stop as soon as the product exceeds n. Avoid `(long long)sqrt(n)`: double rounding can be off by one for large n.

            ### Minimum of a rotated array
            In `[30, 40, 50, 10, 20]`, compare `a[mid]` with `a[hi]`. If `a[mid] > a[hi]`, the drop is to the right of mid: `lo = mid + 1`. Otherwise the minimum is mid or left: `hi = mid`. Comparing with `a[hi]` works even when the array isn't rotated at all. With **duplicates** (`[2, 2, 2, 0, 2]`), `a[mid] == a[hi]` tells you nothing, so drop one: `hi -= 1`. The worst case becomes O(n), and saying so is part of the expected answer. The minimum's index is also the rotation count.

            Use it when: one probe can tell you which side cannot contain the answer.
        """),
        interview=[
            card("Find a peak element in O(log n). Why does binary search work on an unsorted array?",
                 "Compare `a[mid]` with `a[mid + 1]`. If the right neighbour is bigger, a peak must exist to the right (keep climbing and you either find a drop or hit the edge, which counts as −∞); otherwise mid or the left side has one. Each step halves the range.",
                 twists=["Does it find the global maximum?", "What breaks if equal neighbours are allowed?"], trap=True),
            card("Search a matrix whose rows and columns are both sorted.",
                 "Start at the top-right. If the value is greater than x, move left (the column below is larger); if smaller, move down (the row to the left is smaller). O(m + n). Flattening only works when each row starts after the previous row ends.",
                 twists=["Why not start at the top-left?", "Which version allows O(log(mn))?"]),
            card("Return the k elements closest to x in a sorted array.",
                 "Binary search the left edge s of the window in `[0, n − k]`: if `x − a[mid] > a[mid + k] − x`, move right, else left. Return `a[s : s + k]`. O(log(n − k) + k).",
                 twists=["How are ties broken, and how would you change that?"]),
            card("Search a sorted array whose length you don't know.",
                 "Exponential search: double an index until the value there is at least x (or past the end), then binary search between the previous and current index. O(log p), where p is the target's position.",
                 twists=["Why double instead of adding a fixed step?"]),
            card("Compute the integer square root of a 64-bit number without floating point.",
                 "Binary search the largest m with `m <= n / m` (avoids `m * m` overflow), rounding mid up because it's a 'last true' search.",
                 twists=["Why can `(long long)sqrt(n)` be wrong for n near 10¹⁸?"], trap=True),
            card("Find the minimum in a rotated sorted array, then handle duplicates.",
                 "Compare `a[mid]` with `a[hi]`: greater means the minimum is right of mid, otherwise it's at mid or left. With duplicates, if they're equal, do `hi -= 1`, which makes the worst case O(n).",
                 twists=["How many times was the array rotated?", "Why does comparing with `a[lo]` fail?"]),
        ],
        checks=[
            predict("""
                def find_peak(a):
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] < a[mid + 1]:
                            lo = mid + 1
                        else:
                            hi = mid
                    return lo

                print(find_peak([1, 3, 8, 12, 9, 4, 2]), find_peak([5, 4, 3]))
                """, ["3 0", "3 2", "4 0", "2 0"], 0,
                    "12 at index 3 is the peak. In a falling array the first element is a peak (its left side counts as −∞)."),
            predict("""
                def search_matrix(m, x):
                    rows, cols = len(m), len(m[0])
                    lo, hi = 0, rows * cols
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if m[mid // cols][mid % cols] < x:
                            lo = mid + 1
                        else:
                            hi = mid
                    return lo < rows * cols and m[lo // cols][lo % cols] == x

                M = [[2, 5, 9], [12, 15, 20], [23, 30, 41]]
                print(search_matrix(M, 15), search_matrix(M, 16))
                """, ["True False", "True True", "False False", "Error: IndexError"], 0,
                    "A row-major sorted matrix is one sorted array of 9 cells; index 4 maps to row 1, column 1."),
            predict("""
                def k_closest(a, k, x):
                    lo, hi = 0, len(a) - k
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if x - a[mid] > a[mid + k] - x:
                            lo = mid + 1
                        else:
                            hi = mid
                    return a[lo:lo + k]

                print(k_closest([1, 3, 7, 8, 9, 15, 20], 3, 10), k_closest([1, 2, 3, 4, 5], 2, -5))
                """, ["[7, 8, 9] [1, 2]", "[8, 9, 15] [1, 2]", "[7, 8, 9] [4, 5]", "[9, 15, 20] [1, 2]"], 0,
                    "Distances from 10: 9→1, 8→2, 7→3, 15→5. For x below everything, the window stays at the start."),
            predict("""
                auto isqrtLL = [](long long n) {
                    long long lo = 0, hi = min(n, 3037000499LL);
                    while (lo < hi) {
                        long long mid = lo + (hi - lo + 1) / 2;
                        if (mid <= n / mid) lo = mid; else hi = mid - 1;
                    }
                    return lo;
                };
                cout << isqrtLL(99) << " " << isqrtLL(1000000000000000000LL) << "\\n";
                """, ["9 1000000000", "10 1000000000", "9 999999999", "9 3037000499"], 0,
                    "9² = 81 ≤ 99 < 100. 10⁹ squared is exactly 10¹⁸. Dividing instead of multiplying never overflows.", lang="cpp"),
            predict("""
                int[] a = {2, 9, 14, 11, 6};
                int lo = 0, hi = a.length - 1;
                while (lo < hi) {
                    int mid = (lo + hi) >>> 1;
                    if (a[mid] < a[mid + 1]) lo = mid + 1; else hi = mid;
                }
                System.out.println(lo + " " + a[lo]);
                """, ["2 14", "1 9", "3 11", "4 6"], 0,
                    "mid = 2: 14 > 11, so hi = 2; mid = 1: 9 < 14, so lo = 2. The peak is 14 at index 2.", lang="java"),
            predict("""
                def find_min(a):
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] > a[hi]:
                            lo = mid + 1
                        elif a[mid] < a[hi]:
                            hi = mid
                        else:
                            hi -= 1
                    return a[lo]

                print(find_min([30, 40, 50, 10, 20]), find_min([10, 20, 30]), find_min([2, 2, 2, 0, 2]))
                """, ["10 10 0", "10 30 0", "10 10 2", "20 10 0"], 0,
                    "Comparing with a[hi] handles the unrotated case, and `hi -= 1` handles equal values safely."),
            review("An AI wrote this to find the minimum of a rotated sorted array (distinct values). Which input breaks it?", """
                def find_min(a):
                    lo, hi = 0, len(a) - 1
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if a[mid] >= a[lo]:
                            lo = mid + 1
                        else:
                            hi = mid
                    return a[lo]
                """, ["[10, 20, 30]: an unrotated array returns 30", "[30, 10, 20]: returns 30", "[2]: crashes", "Nothing breaks it"], 0,
                     "When the array isn't rotated, a[mid] >= a[lo] always holds, so lo races to the end. Compare with a[hi] instead."),
            review("An AI wrote a search over a row-major sorted matrix of `rows × cols` cells. What's wrong?", """
                def search_matrix(m, x):
                    rows, cols = len(m), len(m[0])
                    lo, hi = 0, rows * cols - 1
                    while lo <= hi:
                        mid = (lo + hi) // 2
                        v = m[mid // rows][mid % rows]
                        if v == x: return True
                        if v < x: lo = mid + 1
                        else: hi = mid - 1
                    return False
                """, ["Line 6: it must divide by cols, not rows; non-square matrices read the wrong cell or crash",
                      "Line 4: should be `lo < hi`", "Line 3: hi should be rows * cols", "Nothing is wrong"], 0,
                     "Cell i is at row i // cols, column i % cols. It only works by luck when rows == cols."),
            scenario("A payments API lets you read a sorted stream of settlement IDs only by position, returning a huge sentinel past the end, and gives no length. You must find one ID. What do you do?",
                     ["Double the probe index until the value is at least the target, then binary search that last range",
                      "Read every position until the sentinel", "Binary search [0, 2³¹ − 1] directly", "Ask the API to sort the data"], 0,
                     "Exponential search costs O(log p). Searching the full 32-bit range also works but makes ~31 calls even for an ID near the start."),
            fill("Fill in the comparison for k closest elements. It should print `[3, 5]`.", """
                def k_closest(a, k, x):
                    lo, hi = 0, len(a) - k
                    while lo < hi:
                        mid = (lo + hi) // 2
                        if ____:
                            lo = mid + 1
                        else:
                            hi = mid
                    return a[lo:lo + k]

                print(k_closest([1, 3, 5, 9, 12], 2, 4))
                """, ["x - a[mid] > a[mid + k] - x", "a[mid] > x", "x - a[mid] < a[mid + k] - x", "a[mid + k] > x"], 0,
                 "Move the window right only when its left end is strictly farther from x than the element just past its right end.", expect="[3, 5]"),
            concept("For a matrix whose rows and columns are each sorted (rows may overlap), why start the search at the top-right?",
                    ["From there, one comparison rules out a whole row or a whole column: O(m + n)",
                     "It's the largest value, so you can stop early", "Binary search on the diagonal needs it", "Any corner works the same"], 0,
                    "Moving left decreases and moving down increases, so each step has exactly one sensible direction. At top-left both moves increase."),
            order("Put the integer square root in order so it prints 7 (√50 rounded down).", [
                "def isqrt(n):",
                "    lo, hi = 0, n",
                "    while lo < hi:",
                "        mid = (lo + hi + 1) // 2",
                "        if mid * mid <= n: lo = mid",
                "        else: hi = mid - 1",
                "    return lo",
                "print(isqrt(50))",
            ], "A 'last true' search rounds mid up so `lo = mid` always makes progress.", expect="7"),
        ],
        hook=hook(
            "Climbing a hill in fog, you can only feel the ground under your feet. If it rises to the right, a top must be somewhere right; you never need to see the whole hill.",
            "If one look tells you which side can't hold the answer, binary search it.",
        ),
    ),
]

MEDIA = {
    "algo-bs-basics": [
        diagram(
            "The lower-bound invariant",
            "Everything before lo is known to be too small, everything from hi on is known to qualify. Each step looks at mid and moves one edge, so the unknown middle shrinks until lo == hi.",
            [
                box("small", "[0, lo)", 0, 0, "a[i] < x, discarded", "muted"),
                box("unknown", "[lo, hi)", 2, 0, "still unknown", "accent"),
                box("big", "[hi, n)", 4, 0, "a[i] >= x, kept", "object"),
                box("mid", "mid", 2, 1, "(lo + hi) / 2", "name"),
                box("lo", "lo = mid + 1", 1, 2, "if a[mid] < x", "plain"),
                box("hi", "hi = mid", 3, 2, "if a[mid] >= x", "plain"),
            ],
            [arrow("unknown", "mid", "probe"), arrow("mid", "lo", "too small"), arrow("mid", "hi", "big enough"),
             arrow("lo", "small", "grows", True), arrow("hi", "big", "grows", True)],
        ),
        diagram(
            "One half is always sorted",
            "Split a rotated array at mid: here the left half 40..60 is sorted. If x lies between its ends, search there; otherwise go right.",
            [
                box("arr", "40 50 60 | 10 20 30", 1, 0, "rotated sorted array", "object"),
                box("left", "40 50 60", 0, 1, "a[lo] <= a[mid]: sorted", "accent"),
                box("right", "10 20 30", 2, 1, "the other half", "plain"),
                box("in", "x in [40, 60)?", 0, 2, "yes: hi = mid - 1", "name"),
                box("out", "otherwise", 2, 2, "lo = mid + 1", "name"),
            ],
            [arrow("arr", "left"), arrow("arr", "right"), arrow("left", "in"), arrow("in", "out", "no")],
        ),
    ],
    "algo-bs-answer": [
        diagram(
            "Search the value, not the index",
            "For the truck problem with D = 3, every capacity below 12 needs too many days and every capacity from 12 up works. Binary search finds the first 'yes'.",
            [
                box("c10", "cap 10", 0, 0, "4 days: no", "muted"),
                box("c11", "cap 11", 1, 0, "4 days: no", "muted"),
                box("c12", "cap 12", 2, 0, "3 days: yes", "accent"),
                box("c13", "cap 13", 3, 0, "3 days: yes", "object"),
                box("c30", "cap 30", 4, 0, "1 day: yes", "object"),
                box("ok", "ok(cap)", 2, 2, "greedy O(n) check", "name"),
            ],
            [arrow("ok", "c12", "first true"), arrow("c11", "c12"), arrow("c12", "c13")],
        ),
    ],
    "algo-sort-algorithms": [
        diagram(
            "Merge sort: split, then merge",
            "Halving gives log n levels; each level merges n items in total, so the work is O(n log n). Taking the left item on ties keeps it stable.",
            [
                box("all", "52 17 64 8", 1, 0, "split", "object"),
                box("l", "52 17", 0, 1, "split", "plain"),
                box("r", "64 8", 2, 1, "split", "plain"),
                box("ls", "17 52", 0, 2, "merged", "name"),
                box("rs", "8 64", 2, 2, "merged", "name"),
                box("out", "8 17 52 64", 1, 3, "merge two sorted runs", "accent"),
            ],
            [arrow("all", "l"), arrow("all", "r"), arrow("l", "ls"), arrow("r", "rs"), arrow("ls", "out"), arrow("rs", "out")],
        ),
    ],
    "algo-sort-applications": [
        diagram(
            "Quickselect keeps one side",
            "After a partition the pivot sits at its final index p. Compare p with k and recurse into only one side: n + n/2 + n/4 + ... is O(n) on average.",
            [
                box("arr", "12 3 19 7 25 1", 1, 0, "find k = 2 (0-based)", "object"),
                box("less", "< pivot", 0, 1, "indices before p", "plain"),
                box("piv", "pivot at p", 1, 1, "final position", "accent"),
                box("more", "> pivot", 2, 1, "indices after p", "plain"),
                box("go", "k < p: go left", 0, 2, "k > p: go right", "name"),
                box("done", "k == p: done", 2, 2, "answer is a[p]", "name"),
            ],
            [arrow("arr", "piv", "partition"), arrow("piv", "less"), arrow("piv", "more"), arrow("less", "go"), arrow("more", "done", None, True)],
        ),
    ],
    "algo-bs-variants": [
        diagram(
            "Staircase search in a sorted grid",
            "Rows and columns are sorted. From the top-right, a value bigger than x rules out its column, a smaller one rules out its row. At most m + n steps.",
            [
                box("start", "top-right", 3, 0, "start here", "accent"),
                box("left", "move left", 1, 0, "value > x: drop column", "name"),
                box("down", "move down", 3, 2, "value < x: drop row", "name"),
                box("found", "found or off grid", 1, 2, "stop", "object"),
            ],
            [arrow("start", "left", "too big"), arrow("start", "down", "too small"), arrow("left", "found", None, True), arrow("down", "found", None, True)],
        ),
    ],
}

from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 1,
    "id": "algo-arrays",
    "title": "Arrays and strings",
    "goal": "Solve the array and string problems that open most interviews.",
}

TOPICS = []

# ---------------------------------------------------------------- array fundamentals
TOPICS.append(topic(
    "algo-arr-basics", "Array fundamentals and in-place tricks", "core", 3, 4, 18,
    covers=[
        "Indexing, traversal and in-place swaps",
        "Reversing and rotating an array (the three-reversal trick)",
        "Removing duplicates in place with a read and a write pointer",
        "Matrix traversal: rows, columns, diagonals and spiral order",
        "Rotating a matrix 90 degrees: transpose, then reverse each row",
        "Off-by-one discipline: half-open ranges and tiny test cases",
    ],
    brief=md("""
        - An array is one block of memory, so `a[i]` is O(1): address = start + i × element size. Inserting or deleting in the middle shifts everything after it: O(n).
        - **In place** means O(1) extra memory: swap with two indices instead of building a new array.
        - **Reverse:** swap `a[l]` and `a[r]`, move both inward until they meet.
        - **Rotate right by k:** `k %= n`, reverse all, reverse the first k, reverse the rest. O(n) time, O(1) space.
        - **Remove duplicates from a sorted array:** a write pointer keeps the next free slot; copy a value only when it differs from the last kept one.
        - **Matrix:** main diagonal is `i == j`, anti-diagonal is `i + j == n - 1`. Spiral order shrinks four boundaries.
        - **Rotate an n×n matrix 90° clockwise:** transpose, then reverse every row.
        - **Trap:** forgetting `k %= n`. Rotating by k = n + 2 must equal rotating by 2.
    """),
    deep=md("""
        ### Why indexing is O(1) and inserting isn't
        Elements sit side by side, so the machine computes where `a[i]` lives with one multiplication and one addition. C++ `vector<int>` and Java `int[]` store the numbers themselves in that block; a Python `list` stores references to objects, but the reference slots are still contiguous, so indexing is still O(1). Putting a value at the front means moving every other element one step right: O(n). That is why "insert at index 0 in a loop" is a classic hidden O(n²).

        ### Rotating by k with three reversals
        Rotating `[1, 2, 3, 4, 5]` right by 2 gives `[4, 5, 1, 2, 3]`. Reverse the whole array (`5 4 3 2 1`), then the first k (`4 5 | 3 2 1`), then the rest (`4 5 | 1 2 3`). Every element moves a constant number of times, and nothing extra is allocated.

        ```python
        def rotate_right(a, k):
            n = len(a)
            if n == 0:
                return
            k %= n
            def rev(l, r):              # reverse a[l..r] inclusive
                while l < r:
                    a[l], a[r] = a[r], a[l]
                    l += 1; r -= 1
            rev(0, n - 1); rev(0, k - 1); rev(k, n - 1)
        ```

        ```cpp
        void rotateRight(std::vector<int>& a, int k) {
            int n = a.size();
            if (n == 0) return;
            k %= n;
            std::reverse(a.begin(), a.end());
            std::reverse(a.begin(), a.begin() + k);
            std::reverse(a.begin() + k, a.end());
        }
        ```

        ```java
        void rotateRight(int[] a, int k) {
            int n = a.length;
            if (n == 0) return;
            k %= n;
            reverse(a, 0, n - 1); reverse(a, 0, k - 1); reverse(a, k, n - 1);
        }
        void reverse(int[] a, int l, int r) {
            while (l < r) { int t = a[l]; a[l++] = a[r]; a[r--] = t; }
        }
        ```

        In Python, `a[-k:] + a[:-k]` is shorter but allocates O(n). C++ also has `std::rotate`, which rotates **left** so that a chosen element becomes the first.

        ### Read pointer, write pointer
        To remove duplicates from a sorted array without extra memory, one index reads every element and another marks where the next kept value goes:

        ```python
        def dedupe(a):
            w = 0
            for x in a:
                if w == 0 or a[w - 1] != x:
                    a[w] = x
                    w += 1
            return w                    # a[:w] holds the unique values
        ```

        The same shape solves "move zeros to the end", "remove every 7" and "keep at most two copies" (compare with `a[w - 2]`).

        ### Walking a matrix
        - Row by row is cache-friendly in C++ and Java (row-major storage); column by column jumps across memory.
        - Main diagonal: `i == j`. Anti-diagonal: `i + j == n - 1`.
        - **Spiral:** keep `top`, `bottom`, `left`, `right`. Walk the top row, then the right column, then (if a row is left) the bottom row backwards, then (if a column is left) the left column upwards, shrinking a boundary after each side. The two "if left" checks stop single rows or columns from being printed twice.

        ### Rotating a square matrix
        Clockwise 90°: transpose (swap `m[i][j]` with `m[j][i]` for `j > i`), then reverse each row. Anticlockwise: transpose, then reverse each column (or reverse rows first, then transpose). Both are in place and O(n²), which is optimal because every cell moves.

        ### Off-by-one discipline
        - Prefer **half-open** ranges `[lo, hi)`: the length is `hi - lo`, and an empty range is `lo == hi`.
        - Write down what each pointer means ("everything before `w` is kept") and check it holds after each step.
        - Test with n = 0, 1 and 2 before anything bigger. Most index bugs show up there.

        Use it when: a problem says "in place", "O(1) extra space", "rotate" or "spiral", or as the warm-up round before the real question.
    """),
    interview=[
        card("Rotate an array right by k in O(1) extra space.",
             "Set `k %= n`, reverse the whole array, then reverse the first k elements and the remaining n − k. Each element moves a constant number of times: O(n) time, O(1) space.",
             twists=["What does your code do when k is larger than n, or when the array is empty?",
                     "How would you rotate left instead?"]),
        card("Remove duplicates from a sorted array in place and return the new length.",
             "Keep a write index w. For each value, copy it to `a[w]` only if it differs from `a[w - 1]`, then advance w. Return w. O(n) time, O(1) space.",
             twists=["Now allow each value at most twice. What single comparison changes?"]),
        card("Rotate an n×n image 90 degrees clockwise in place.",
             "Transpose (swap across the main diagonal), then reverse each row. O(n²) time, O(1) extra space.",
             twists=["Which order of the two steps gives an anticlockwise rotation?",
                     "Why can't you rotate a non-square matrix in place this way?"]),
        card("Why is inserting at the front of a dynamic array slow?",
             "Every existing element must shift one position right, so each front insert is O(n), and n of them is O(n²). Use a deque, or build in reverse and flip once.",
             twists=["Is `list.insert(0, x)` in a loop faster in Python than in Java's `ArrayList.add(0, x)`?"], trap=True),
        card("How do you print a matrix in spiral order without printing any cell twice?",
             "Track four boundaries. After the top row and right column, only walk the bottom row if `top <= bottom` and the left column if `left <= right`; those guards stop a single remaining row or column being printed twice.",
             twists=["Which input breaks a spiral that has no guards: 3×3, 1×4 or 4×1?"]),
    ],
    checks=[
        predict("""
            def rotate_right(a, k):
                n = len(a)
                k %= n
                a[:] = a[n - k:] + a[:n - k]
                return a

            print(rotate_right([1, 2, 3, 4, 5], 2), rotate_right([1, 2, 3, 4, 5], 7))
            """, ["[4, 5, 1, 2, 3] [4, 5, 1, 2, 3]", "[4, 5, 1, 2, 3] [1, 2, 3, 4, 5]", "[3, 4, 5, 1, 2] [3, 4, 5, 1, 2]", "Error: IndexError"], 0,
                "7 % 5 is 2, so both calls rotate by 2."),
        predict("""
            def dedupe(a):
                w = 0
                for x in a:
                    if w == 0 or a[w - 1] != x:
                        a[w] = x
                        w += 1
                return w

            a = [1, 1, 2, 3, 3, 3, 4]
            k = dedupe(a)
            print(k, a[:k])
            """, ["4 [1, 2, 3, 4]", "7 [1, 1, 2, 3, 3, 3, 4]", "4 [1, 1, 2, 3]", "3 [1, 2, 3]"], 0,
                "The write pointer only advances for a new value; the tail after index 4 is leftover junk."),
        predict("""
            vector<int> a{1, 2, 3, 4, 5};
            rotate(a.begin(), a.begin() + 2, a.end());
            for (int x : a) cout << x << " ";
            cout << "\\n";
            """, ["3 4 5 1 2", "4 5 1 2 3", "2 1 5 4 3", "1 2 3 4 5"], 0,
                "`std::rotate(first, middle, last)` rotates left so that `middle` becomes the first element.", lang="cpp"),
        review("An AI wrote this rotate. Which input gives a wrong answer?", """
            def rotate_right(nums, k):
                return nums[-k:] + nums[:-k]
            """, ["k = 7 with 5 elements: it returns the list unchanged instead of rotating by 2", "k = 0: it raises an error",
                  "An empty list: it raises IndexError", "Nothing is wrong"], 0,
                 "`nums[-7:]` is the whole list and `nums[:-7]` is empty, so k > n silently does nothing. Add `k %= len(nums)` (after checking for empty). k = 0 happens to work because `nums[-0:]` is the whole list."),
        predict("""
            def spiral(m):
                out = []
                top, bottom, left, right = 0, len(m) - 1, 0, len(m[0]) - 1
                while top <= bottom and left <= right:
                    for j in range(left, right + 1): out.append(m[top][j])
                    top += 1
                    for i in range(top, bottom + 1): out.append(m[i][right])
                    right -= 1
                    if top <= bottom:
                        for j in range(right, left - 1, -1): out.append(m[bottom][j])
                        bottom -= 1
                    if left <= right:
                        for i in range(bottom, top - 1, -1): out.append(m[i][left])
                        left += 1
                return out

            print(*spiral([[1, 2, 3], [4, 5, 6], [7, 8, 9]]))
            """, ["1 2 3 6 9 8 7 4 5", "1 2 3 4 5 6 7 8 9", "1 4 7 8 9 6 3 2 5", "1 2 3 6 9 8 7 4"], 0,
                "Top row, right column, bottom row backwards, left column upwards, then the centre."),
        fill("Fill in the second step so the matrix rotates 90° clockwise.", """
            m = [[1, 2], [3, 4]]
            n = len(m)
            for i in range(n):
                for j in range(i + 1, n):
                    m[i][j], m[j][i] = m[j][i], m[i][j]
            for row in m:
                ____
            print(m)
            """, ["row.reverse()", "row.sort()", "pass", "row.pop()"], 0,
             "Transpose, then reverse each row: [[3, 1], [4, 2]].", expect="[[3, 1], [4, 2]]"),
        concept("You insert n values one by one at index 0 of a Python list, a C++ vector or a Java ArrayList. Total cost?",
                ["O(n²): each insert shifts every existing element", "O(n): inserts are amortised O(1)", "O(n log n)", "O(1)"], 0,
                "Amortised O(1) is only for appending at the end. Front inserts shift everything."),
        predict("""
            int[] a = {1, 2, 3};
            int[] b = a;
            b[0] = 9;
            System.out.println(a[0] + " " + b.length);
            """, ["9 3", "1 3", "9 1", "Error: CompileError"], 0,
                "Java arrays are objects; `b = a` copies the reference, so both names see the change. Use `a.clone()` for a copy.", lang="java"),
        concept("In an n×n matrix, which cells lie on the anti-diagonal (top-right to bottom-left)?",
                ["Cells where i + j == n - 1", "Cells where i == j", "Cells where i - j == 1", "Cells where i + j == n"], 0,
                "Row 0 pairs with column n − 1, row 1 with n − 2, and so on."),
        scenario("A photo-editing feature must rotate a 4000×4000 greyscale image 90° clockwise on a phone with little spare memory. What do you do?",
                 ["Transpose in place, then reverse each row: O(1) extra memory", "Copy into a new 4000×4000 array and write rotated", "Sort each row",
                  "Rotate each row right by one"], 0,
                 "The two in-place passes avoid a second 16 MB buffer and still touch each pixel a constant number of times."),
        order("Put the lines in order: reverse a list in place with two pointers (prints `[5, 4, 3, 2, 1]`).", [
            "a = [1, 2, 3, 4, 5]",
            "l, r = 0, len(a) - 1",
            "while l < r:",
            "    a[l], a[r] = a[r], a[l]",
            "    l, r = l + 1, r - 1",
            "print(a)",
        ], "Swap the ends and move both pointers inward until they meet.", expect="[5, 4, 3, 2, 1]"),
        review("An AI wrote 'move all zeros to the end, keep order'. What's wrong?", """
            def move_zeros(a):
                for i in range(len(a)):
                    if a[i] == 0:
                        a.remove(0)
                        a.append(0)
                return a
            """, ["Line 4: `remove` scans and shifts the list each time, so the whole thing is O(n²)", "Two zeros in a row end up in the wrong order",
                  "Line 5: append is O(n)", "Nothing is wrong"], 0,
             "The output is actually correct, because `remove(0)` always deletes the first zero left, but each call is O(n). With 10⁵ elements that is ~10¹⁰ steps. Use a write pointer: copy non-zeros forward, then fill the tail with zeros, O(n)."),
    ],
    hook=hook(
        "An array is a row of numbered lockers in a school corridor. Opening locker 37 is instant because you walk straight to it. But squeezing a new locker in at the front means every student shifts their stuff one locker down.",
        "Index is O(1), shifting is O(n); reverse three times to rotate.",
    ),
))

# ---------------------------------------------------------------- prefix sums
TOPICS.append(topic(
    "algo-arr-prefix", "Prefix sums and difference arrays", "core", 3, 4, 20,
    covers=[
        "Building a prefix sum and answering range-sum queries in O(1)",
        "Subarray sum equals k with a hash map of prefix counts (works with negatives)",
        "2D prefix sums and the inclusion-exclusion query",
        "Difference arrays for many range updates",
        "Prefix XOR and prefix products",
        "Product of array except self, without division",
        "Overflow: use 64-bit sums in C++ and Java",
    ],
    brief=md("""
        - **Prefix sum:** `p[0] = 0`, `p[i + 1] = p[i] + a[i]`. Then `sum(a[l..r]) = p[r + 1] - p[l]` in O(1) after O(n) setup.
        - **Subarray sum = k:** count earlier prefixes equal to `p - k` in a hash map that starts as `{0: 1}`. O(n), negatives fine.
        - **2D:** `P[i+1][j+1] = a[i][j] + P[i][j+1] + P[i+1][j] - P[i][j]`; any rectangle sum is four lookups.
        - **Difference array:** to add v to `a[l..r]`, do `d[l] += v; d[r + 1] -= v`. One prefix pass at the end gives the final array.
        - XOR works the same way (`x ^ x = 0`). Products break on zeros, so "product except self" uses left and right passes.
        - Use `long long` / `long` for sums in C++ and Java.
        - **Trap:** starting the map empty instead of `{0: 1}` misses every subarray that begins at index 0.
    """),
    deep=md("""
        ### Pay once, answer forever
        A UPI app stores your daily spends and must answer "how much between day l and day r?" a hundred thousand times. Adding up each range is O(n) per query. A prefix array stores running totals once, then every query is a subtraction.

        ```python
        a = [120, 40, 0, 300, 60]          # spend per day
        p = [0]
        for x in a:
            p.append(p[-1] + x)            # p = [0, 120, 160, 160, 460, 520]
        print(p[4] - p[1])                 # days 1..3 -> 340
        ```

        The extra leading 0 removes the special case for ranges that start at day 0.

        ### Subarray sum equals k
        A subarray `a[i..j]` sums to k exactly when `p[j + 1] - p[i] = k`, that is when some earlier prefix equals `current - k`. Walk once, keeping a count of every prefix seen so far:

        ```python
        def count_k(a, k):
            seen = {0: 1}                  # the empty prefix
            cur = total = 0
            for x in a:
                cur += x
                total += seen.get(cur - k, 0)
                seen[cur] = seen.get(cur, 0) + 1
            return total
        ```

        ```cpp
        long long countK(const std::vector<int>& a, long long k) {
            std::unordered_map<long long, long long> seen{{0, 1}};
            long long cur = 0, total = 0;
            for (int x : a) {
                cur += x;
                auto it = seen.find(cur - k);
                if (it != seen.end()) total += it->second;
                seen[cur]++;
            }
            return total;
        }
        ```

        ```java
        long countK(int[] a, long k) {
            Map<Long, Long> seen = new HashMap<>();
            seen.put(0L, 1L);
            long cur = 0, total = 0;
            for (int x : a) {
                cur += x;
                total += seen.getOrDefault(cur - k, 0L);
                seen.merge(cur, 1L, Long::sum);
            }
            return total;
        }
        ```

        This works with negative numbers, where a sliding window fails. Variants: "longest subarray with sum k" (store the **first** index of each prefix instead of a count), "subarrays divisible by k" (key on `cur % k`, normalised to be non-negative), "equal 0s and 1s" (treat 0 as −1, look for sum 0).

        ### 2D prefix sums
        For a grid, `P[i][j]` is the sum of the rectangle from (0, 0) to (i − 1, j − 1). The rectangle with corners (r1, c1) and (r2, c2) is
        `P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]`: take the big block, cut the strip above and the strip to the left, and add back the corner you cut twice.

        ### Difference arrays: many updates, one read
        IRCTC adds a booking for coach seats from station l to station r. With 10⁵ bookings, updating every station each time is O(n·q). Instead mark only the edges: `d[l] += v`, `d[r + 1] -= v`. After all updates, a prefix sum over `d` rebuilds the real counts in O(n + q). It is the inverse of a prefix sum, and works in 2D with four corner marks.

        ### XOR, products and "except self"
        XOR is its own inverse, so `xor(a[l..r]) = px[r + 1] ^ px[l]`. Products have no safe inverse (dividing by zero), so for "product of every element except `a[i]`" do two passes: `left[i]` is the product before i, then multiply by a running product from the right. O(n) time, O(1) extra besides the output, and zeros need no special case.

        ### Overflow
        Prefix sums grow. Three values of 10⁹ already overflow a 32-bit `int`. In C++ signed overflow is undefined behaviour; in Java it silently wraps. Use `long long` / `long` for the prefix array and the map keys.

        Use it when: many range queries on data that doesn't change, "count subarrays with sum/XOR k", or many range updates followed by one read.
    """),
    interview=[
        card("Count subarrays whose sum is exactly k. The array can contain negatives.",
             "Keep a running prefix sum and a hash map of how many times each prefix has appeared, starting with `{0: 1}`. At each step add the count of `prefix - k`, then record the current prefix. O(n) time and space.",
             twists=["Why does a sliding window fail on `[1, -1, 1]` with k = 1?",
                     "Change it to return the length of the longest such subarray. What do you store instead of counts?"]),
        card("Answer 10⁵ queries for the sum of a sub-rectangle of a fixed grid.",
             "Build a 2D prefix array with one row and column of padding in O(rows·cols), then answer each query with four lookups by inclusion-exclusion: O(1) per query.",
             twists=["The grid also receives point updates between queries. What breaks, and what structure would you reach for?"]),
        card("Apply many 'add v to a[l..r]' updates, then print the final array.",
             "Use a difference array: `d[l] += v`, `d[r + 1] -= v` per update, then one prefix pass. O(n + q) instead of O(n·q).",
             twists=["What's the 2D version, and how many cells does each update touch?"]),
        card("Product of array except self, without division.",
             "First pass stores the product of everything to the left of each index; a second pass from the right multiplies in a running product of everything to the right. O(n) time, O(1) extra space besides the output.",
             twists=["Why is 'total product divided by a[i]' wrong even when division is allowed?"], trap=True),
        card("Why initialise the prefix-count map with {0: 1}?",
             "It represents the empty prefix before index 0. Without it, a subarray that starts at index 0 and sums to k is never counted.",
             twists=["Input [3], k = 3. What does the code return without the initial entry?"], trap=True),
    ],
    checks=[
        predict("""
            a = [4, -2, 7, 1, 5]
            p = [0]
            for x in a:
                p.append(p[-1] + x)
            print(p[3] - p[0], p[5] - p[2])
            """, ["9 13", "11 13", "9 6", "7 13"], 0,
                "Sum of a[0..2] is 4 − 2 + 7 = 9; sum of a[2..4] is 7 + 1 + 5 = 13."),
        predict("""
            def count_k(a, k):
                seen = {0: 1}
                cur = total = 0
                for x in a:
                    cur += x
                    total += seen.get(cur - k, 0)
                    seen[cur] = seen.get(cur, 0) + 1
                return total

            print(count_k([1, 1, 1], 2), count_k([1, -1, 0], 0))
            """, ["2 3", "2 1", "3 3", "2 2"], 0,
                "[1, -1], [0] and [1, -1, 0] all sum to 0. Negatives are fine with prefix counting."),
        review("An AI wrote this 'count subarrays with sum k'. Which input does it get wrong?", """
            def count_k(a, k):
                seen = {}
                cur = total = 0
                for x in a:
                    cur += x
                    total += seen.get(cur - k, 0)
                    seen[cur] = seen.get(cur, 0) + 1
                return total
            """, ["[3] with k = 3: returns 0 instead of 1", "[1, 2] with k = 5", "An empty list", "Nothing is wrong"], 0,
             "The map must start with `{0: 1}` for the empty prefix, or subarrays starting at index 0 are never counted."),
        predict("""
            n = 5
            d = [0] * (n + 1)
            for l, r, v in [(0, 2, 3), (1, 4, 2)]:
                d[l] += v
                d[r + 1] -= v
            out, run = [], 0
            for i in range(n):
                run += d[i]
                out.append(run)
            print(out)
            """, ["[3, 5, 5, 2, 2]", "[3, 2, 0, -3, 0]", "[3, 5, 5, 5, 2]", "[5, 5, 5, 2, 2]"], 0,
                "Each update marks only its two edges; the prefix pass spreads them over the range."),
        predict("""
            vector<int> a{1, 2, 3, 4};
            int n = a.size();
            vector<int> out(n, 1);
            for (int i = 1; i < n; i++) out[i] = out[i - 1] * a[i - 1];
            int right = 1;
            for (int i = n - 1; i >= 0; i--) { out[i] *= right; right *= a[i]; }
            for (int x : out) cout << x << " ";
            cout << "\\n";
            """, ["24 12 8 6", "1 1 2 6", "24 12 4 1", "6 8 12 24"], 0,
                "Left products times right products, no division.", lang="cpp"),
        fill("Fill in the 2D prefix query for the rectangle rows 1..2, cols 1..2 (prints 28).", """
            g = [[1, 2, 3],
                 [4, 5, 6],
                 [7, 8, 9]]
            R, C = 3, 3
            P = [[0] * (C + 1) for _ in range(R + 1)]
            for i in range(R):
                for j in range(C):
                    P[i + 1][j + 1] = g[i][j] + P[i][j + 1] + P[i + 1][j] - P[i][j]
            r1, c1, r2, c2 = 1, 1, 2, 2
            print(____)
            """, ["P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1] + P[r1][c1]",
                  "P[r2+1][c2+1] - P[r1][c2+1] - P[r2+1][c1]",
                  "P[r2][c2] - P[r1][c2] - P[r2][c1] + P[r1][c1]",
                  "P[r2+1][c2+1] - P[r1][c1]"], 0,
             "Big block minus the strip above and the strip to the left, plus the corner removed twice: 5 + 6 + 8 + 9 = 28.", expect="28"),
        predict("""
            int s = 0;
            for (int i = 0; i < 3; i++) s += 1_000_000_000;
            long t = 0;
            for (int i = 0; i < 3; i++) t += 1_000_000_000;
            System.out.println(s + " " + t);
            """, ["-1294967296 3000000000", "3000000000 3000000000", "Error: ArithmeticException", "2147483647 3000000000"], 0,
                "Java `int` silently wraps past 2³¹ − 1. Prefix sums need `long`. In C++ the same overflow is undefined behaviour.", lang="java"),
        predict("""
            a = [3, 5, 6, 2]
            px = [0]
            for x in a:
                px.append(px[-1] ^ x)
            print(px[3] ^ px[1], px[4] ^ px[0])
            """, ["3 2", "11 16", "3 16", "6 2"], 0,
                "XOR of a[1..2] is 5 ^ 6 = 3; XOR of everything is 3 ^ 5 ^ 6 ^ 2 = 2."),
        scenario("A cricket stats page shows a batter's runs per match for 300 matches and must answer 'runs between match l and match r' thousands of times per second. Data changes once a day. What do you build?",
                 ["A prefix-sum array rebuilt once a day; each query is one subtraction", "Sum the range on every request", "A sorted copy of the runs",
                  "A hash map from match to runs"], 0,
                 "Static data with many range queries is the textbook case for prefix sums."),
        concept("Why does 'product except self' avoid dividing the total product by a[i]?",
                ["A zero in the array makes the total 0 and division impossible", "Division is O(n)", "Integers can't be divided", "It needs a sorted array"], 0,
                "With one zero, every answer but one is 0, and the one at the zero can't be recovered by division."),
        order("Put the lines in order: count subarrays that sum to 0 (prints 3).", [
            "def count_k(a, k):",
            "    seen, cur, total = {0: 1}, 0, 0",
            "    for x in a:",
            "        cur += x",
            "        total += seen.get(cur - k, 0)",
            "        seen[cur] = seen.get(cur, 0) + 1",
            "    return total",
            "print(count_k([3, -3, 2, -2, 1], 0))",
        ], "Look up `cur - k` before recording `cur`; the other way round, with k = 0, every position would also count an empty subarray.", expect="3"),
        concept("Which problem should NOT use a prefix sum array?",
                ["Range sums on an array that gets a point update between every query", "Range sums on a fixed array",
                 "Counting subarrays with sum k", "Many range additions followed by one final read"], 0,
                "Each point update would force an O(n) rebuild. Use a Fenwick tree or segment tree for mixed updates and queries."),
    ],
    hook=hook(
        "A car's odometer never tells you one trip, but subtract the reading at Delhi from the reading at Jaipur and you have that leg's distance instantly. A prefix sum is an odometer for your array.",
        "Range sum = p[r + 1] − p[l]; start the prefix map at {0: 1}.",
    ),
))

# ---------------------------------------------------------------- two pointers
TOPICS.append(topic(
    "algo-arr-two-pointers", "Two pointers", "core", 3, 4, 20,
    covers=[
        "Opposite ends on a sorted array (pair sum) and why it's correct",
        "Slow and fast (read/write) pointers in one array",
        "Three sum and k-sum reductions, skipping duplicates",
        "Container-with-most-water style reasoning: move the side that limits you",
        "Merging two sorted arrays, including in place from the back",
        "Partitioning in three groups (Dutch national flag)",
    ],
    brief=md("""
        - **Opposite ends (sorted input):** `l = 0`, `r = n - 1`. Sum too small → `l += 1`; too big → `r -= 1`. O(n), O(1) space.
        - **Same direction:** a fast pointer reads, a slow pointer writes or lags behind (dedupe, remove, is-subsequence).
        - **3Sum:** sort, fix `a[i]`, run pair-sum on the rest. O(n²). Skip equal neighbours to avoid duplicate triplets. k-sum adds one loop per extra number: O(n^(k−1)).
        - **Most water / best pair:** always move the pointer that limits the answer; moving the other can't help.
        - **Merge sorted arrays:** compare heads, take the smaller. Filling `a` that has spare room at the end? Merge **from the back**.
        - **Dutch flag:** `low`, `mid`, `high` split 0s, 1s, 2s in one pass.
        - **Trap:** in the Dutch flag, don't advance `mid` after swapping with `high`: the value that arrived hasn't been checked yet.
    """),
    deep=md("""
        ### Why opposite ends works
        On a sorted array, look for two values that sum to a target. If `a[l] + a[r]` is too small, then `a[l]` paired with anything at or left of `r` is also too small, because those values are ≤ `a[r]`. So `a[l]` can never be part of an answer: discard it with `l += 1`. The mirror argument discards `a[r]` when the sum is too big. Each step throws away one candidate, so at most n steps.

        ```python
        def pair_sum(a, target):            # a is sorted
            l, r = 0, len(a) - 1
            while l < r:
                s = a[l] + a[r]
                if s == target:
                    return l, r
                if s < target:
                    l += 1
                else:
                    r -= 1
            return None
        ```

        Unsorted input? Sorting costs O(n log n) and loses the original indices; a hash map gives O(n) time but O(n) space. Say the trade-off.

        ### Same-direction pointers
        One pointer scans every element, the other moves only when something is kept or matched. "Is `s` a subsequence of `t`?": walk `t`, advance the `s` pointer on each match, answer `i == len(s)`. "Remove all copies of v": copy every non-v forward to the write pointer. Both are O(n), O(1).

        ### 3Sum and k-sum
        Sort, then for each i treat `-a[i]` as the target of a pair sum on `a[i+1:]`. To avoid duplicate triplets, skip `i` when `a[i] == a[i-1]`, and after recording a match skip equal values at `l`. Total O(n²), which is the expected bound. 4Sum fixes two values and is O(n³); in general k-sum is O(n^(k−1)) by peeling off one value at a time until a pair remains.

        ### Move the side that limits you
        Given heights of vertical bars, pick two to hold the most water: area = `min(h[l], h[r]) × (r − l)`. Start at both ends. The shorter bar caps the height. Moving the taller bar inward can only shrink the width while the height stays capped by the same short bar, so it can never help; move the shorter one. The same "the limiting side must move" argument shows up in trapping rain water and in many greedy pair problems.

        ### Merging sorted arrays
        Compare the heads and take the smaller, until one runs out, then copy the rest. If the first array has spare slots at its end for the second (a common in-place variant), fill **from the back**: compare the largest remaining values and write them into the last free slot. Writing from the front would overwrite values you haven't read yet.

        ### Dutch national flag
        Sort an array of only 0, 1 and 2 in one pass. Invariant: `a[:low]` are 0s, `a[low:mid]` are 1s, `a[high+1:]` are 2s, and `a[mid..high]` is unknown.

        ```python
        def sort012(a):
            low = mid = 0
            high = len(a) - 1
            while mid <= high:
                if a[mid] == 0:
                    a[low], a[mid] = a[mid], a[low]; low += 1; mid += 1
                elif a[mid] == 1:
                    mid += 1
                else:
                    a[mid], a[high] = a[high], a[mid]; high -= 1   # mid stays
        ```

        ```cpp
        void sort012(std::vector<int>& a) {
            int low = 0, mid = 0, high = (int)a.size() - 1;
            while (mid <= high) {
                if (a[mid] == 0) std::swap(a[low++], a[mid++]);
                else if (a[mid] == 1) mid++;
                else std::swap(a[mid], a[high--]);
            }
        }
        ```

        ```java
        void sort012(int[] a) {
            int low = 0, mid = 0, high = a.length - 1;
            while (mid <= high) {
                if (a[mid] == 0) { int t = a[low]; a[low++] = a[mid]; a[mid++] = t; }
                else if (a[mid] == 1) mid++;
                else { int t = a[high]; a[high--] = a[mid]; a[mid] = t; }
            }
        }
        ```

        The same three-way partition is what makes quicksort fast on arrays with many equal keys.

        Use it when: the input is sorted (or can be), you need a pair or triplet, you must work in place, or two sequences are walked together.
    """),
    interview=[
        card("Find two numbers in a sorted array that sum to a target in O(1) extra space.",
             "Pointers at both ends: if the sum is too small move left forward, if too big move right back. Each step safely discards one element because of sorting. O(n) time, O(1) space.",
             twists=["Prove that moving `l` never skips a valid pair.",
                     "The array is not sorted and you must return original indices. What changes?"]),
        card("Find all unique triplets that sum to zero.",
             "Sort, fix each `a[i]` (skipping repeats), and run two pointers on the rest for `-a[i]`, skipping repeated values after each match. O(n²) time, O(1) extra apart from the output.",
             twists=["Generalise to k numbers summing to a target. What's the complexity?",
                     "Can 3Sum be done in O(n log n)? What would you tell the interviewer?"]),
        card("In 'container with most water', why move the shorter line?",
             "The area is capped by the shorter line. Keeping it and moving the taller one only shrinks the width, so no better answer uses the shorter line with anything inside; discarding it is safe.",
             twists=["Both lines are equal height. Which do you move, and does it matter?"], trap=True),
        card("Merge `b` into `a`, where `a` has exactly `len(b)` empty slots at the end.",
             "Fill from the back: compare the last real elements of each, write the larger into the last empty slot, and move left. When `b` is exhausted, the rest of `a` is already in place. O(m + n), O(1) extra.",
             twists=["Why does merging from the front fail here?"]),
        card("Sort an array of 0s, 1s and 2s in one pass.",
             "Dutch national flag: keep `low`, `mid`, `high`. A 0 swaps to `low` (advance both), a 1 just advances `mid`, a 2 swaps to `high` and only `high` moves, because the incoming value is unexamined.",
             twists=["Counting sort also works. When would an interviewer still want the one-pass version?"]),
    ],
    checks=[
        predict("""
            def pair_sum(a, target):
                l, r = 0, len(a) - 1
                while l < r:
                    s = a[l] + a[r]
                    if s == target:
                        return l, r
                    if s < target:
                        l += 1
                    else:
                        r -= 1
                return None

            print(pair_sum([1, 3, 4, 6, 9, 12], 13), pair_sum([1, 2, 3], 7))
            """, ["(0, 5) None", "(2, 4) None", "(1, 4) None", "(0, 5) (2, 2)"], 0,
                "1 + 12 = 13 matches straight away at the ends. (2, 4) also sums to 13, but the pointers stop at the first match. For [1, 2, 3] nothing reaches 7, and `l < r` stops an element pairing with itself."),
        predict("""
            def three_sum(a):
                a = sorted(a)
                out = []
                for i in range(len(a) - 2):
                    if i and a[i] == a[i - 1]:
                        continue
                    l, r = i + 1, len(a) - 1
                    while l < r:
                        s = a[i] + a[l] + a[r]
                        if s < 0:
                            l += 1
                        elif s > 0:
                            r -= 1
                        else:
                            out.append((a[i], a[l], a[r]))
                            l += 1; r -= 1
                            while l < r and a[l] == a[l - 1]:
                                l += 1
                return out

            print(three_sum([2, -1, -1, 0, 1, -1]))
            """, ["[(-1, -1, 2), (-1, 0, 1)]", "[(-1, -1, 2), (-1, 0, 1), (-1, 0, 1)]", "[(-1, 0, 1)]", "[(-1, -1, 2)]"], 0,
                "Sorted: [-1, -1, -1, 0, 1, 2]. The skips stop the second and third -1 from producing the same triplets again."),
        review("An AI wrote 3Sum. What's wrong with its output?", """
            def three_sum(a):
                a.sort()
                out = []
                for i in range(len(a) - 2):
                    l, r = i + 1, len(a) - 1
                    while l < r:
                        s = a[i] + a[l] + a[r]
                        if s < 0: l += 1
                        elif s > 0: r -= 1
                        else:
                            out.append((a[i], a[l], a[r]))
                            l += 1; r -= 1
                return out
            """, ["It returns duplicate triplets when values repeat, e.g. [-1, -1, 0, 1, 2]", "It misses triplets that include 0",
                  "It is O(n³)", "Nothing is wrong"], 0,
             "With no skipping of equal `a[i]` (and equal `a[l]` after a match), the same triplet is reported once per copy. It also sorts the caller's list in place, which is worth mentioning."),
        predict("""
            vector<int> a{2, 0, 1, 2, 1, 0};
            int low = 0, mid = 0, high = (int)a.size() - 1;
            while (mid <= high) {
                if (a[mid] == 0) swap(a[low++], a[mid++]);
                else if (a[mid] == 1) mid++;
                else swap(a[mid], a[high--]);
            }
            for (int x : a) cout << x;
            cout << "\\n";
            """, ["001122", "012012", "000112", "221100"], 0, "One pass with three regions sorts the 0s, 1s and 2s.", lang="cpp"),
        review("An AI wrote the Dutch national flag. Which input breaks it?", """
            def sort012(a):
                low, mid, high = 0, 0, len(a) - 1
                while mid <= high:
                    if a[mid] == 0:
                        a[low], a[mid] = a[mid], a[low]; low += 1; mid += 1
                    elif a[mid] == 1:
                        mid += 1
                    else:
                        a[mid], a[high] = a[high], a[mid]; high -= 1; mid += 1
            """, ["[1, 2, 0]: the 0 swapped in from the end is never examined, giving [1, 0, 2]", "[0, 1]: the 0 is swapped with itself and lost", "An empty list: IndexError", "Nothing is wrong"], 0,
             "Advancing `mid` after swapping with `high` skips the value that just arrived from the unknown region. Only `high` should move in that branch."),
        fill("Fill in the condition so the loop finds the most water (prints 48).", """
            h = [3, 9, 4, 2, 7, 5, 1, 8, 6]
            l, r, best = 0, len(h) - 1, 0
            while l < r:
                best = max(best, min(h[l], h[r]) * (r - l))
                if ____:
                    l += 1
                else:
                    r -= 1
            print(best)
            """, ["h[l] < h[r]", "h[l] > h[r]", "h[l] == h[r]"], 0,
             "Move the shorter side; it limits the area. The best pair is the 9 at index 1 and the 8 at index 7: 8 × 6 = 48. Moving the taller side stops at 24.", expect="48"),
        predict("""
            int[] a = {1, 4, 7, 0, 0};
            int[] b = {2, 9};
            int i = 2, j = 1, k = 4;
            while (j >= 0) {
                if (i >= 0 && a[i] > b[j]) a[k--] = a[i--];
                else a[k--] = b[j--];
            }
            System.out.println(Arrays.toString(a));
            """, ["[1, 2, 4, 7, 9]", "[1, 4, 7, 2, 9]", "[2, 9, 1, 4, 7]", "Error: ArrayIndexOutOfBoundsException"], 0,
                "Filling from the back never overwrites an unread value of `a`.", lang="java"),
        concept("What's the time complexity of 4Sum with sorting and two pointers?", ["O(n³)", "O(n²)", "O(n⁴)", "O(n² log n)"], 0,
                "Two fixed loops plus a linear two-pointer scan: n · n · n."),
        scenario("A kirana app has prices sorted ascending and wants any two items that exactly use up a ₹500 gift card, on a cheap phone with little memory. Which approach?",
                 ["Two pointers from both ends: O(n) time, O(1) memory", "Check every pair: O(n²)", "A hash set of prices: O(n) memory",
                  "Binary search for every price: O(n log n)"], 0,
                 "Sorted input plus a pair-sum target is exactly the opposite-ends pattern; it needs no extra memory."),
        predict("""
            def is_subseq(s, t):
                i = 0
                for ch in t:
                    if i < len(s) and s[i] == ch:
                        i += 1
                return i == len(s)

            print(is_subseq("upi", "unified payments interface"), is_subseq("ipu", "upi"))
            """, ["True False", "True True", "False False", "False True"], 0,
                "The slow pointer moves only on a match; 'ipu' needs i before p before u, which 'upi' doesn't have."),
        order("Put the lines in order: merge two sorted lists (prints `[1, 2, 3, 5, 8]`).", [
            "def merge(a, b):",
            "    out, i, j = [], 0, 0",
            "    while i < len(a) and j < len(b):",
            "        if a[i] <= b[j]: out.append(a[i]); i += 1",
            "        else: out.append(b[j]); j += 1",
            "    return out + a[i:] + b[j:]",
            "print(merge([1, 3, 8], [2, 5]))",
        ], "Take the smaller head until one list runs out, then append the leftovers. `<=` keeps the merge stable.", expect="[1, 2, 3, 5, 8]"),
    ],
    hook=hook(
        "Two friends search a sorted bookshelf for two books that together cost exactly ₹500. One starts at the cheap end, one at the expensive end. Too cheap? The left friend steps right. Too costly? The right friend steps left. They never need to walk back.",
        "Each pointer move must throw away a candidate you've proven useless.",
    ),
))

# ---------------------------------------------------------------- sliding window
TOPICS.append(topic(
    "algo-arr-sliding-window", "Sliding window: fixed and variable", "core", 3, 5, 22,
    covers=[
        "Fixed-size windows with a running sum (add the new, drop the old)",
        "Variable windows: grow right, shrink left while the window is invalid",
        "Longest substring without repeating characters",
        "Minimum window containing all required characters",
        "At most k distinct, and the 'exactly k = at most k − at most (k − 1)' trick",
        "When sliding window fails (negative numbers) and what to use instead",
    ],
    brief=md("""
        - A **window** is a contiguous range `[left, right]`. Instead of recomputing it, update it as it moves: O(n) instead of O(n·k) or O(n²).
        - **Fixed size k:** add `a[right]`, subtract `a[right - k]` once the window is full.
        - **Variable size:** extend `right` every step; while the window breaks the rule, move `left` forward. Both pointers only go forward: O(n) total.
        - **Longest without repeats:** remember each character's last index; jump `left` to `max(left, last[c] + 1)`.
        - **Minimum window covering t:** count what's still missing; once nothing is missing, shrink from the left and record the best.
        - **Exactly k distinct** = atMost(k) − atMost(k − 1).
        - Works only when shrinking the window can never make it "more valid" in the wrong direction. With **negative numbers** use prefix sums instead.
        - **Trap:** `left = last[c] + 1` without `max(...)` can move `left` backwards ("abba").
    """),
    deep=md("""
        ### Fixed windows
        "Highest total footfall over any 7 consecutive days." Recomputing each 7-day sum is O(7n); updating is O(n):

        ```python
        def best_k(a, k):
            s = sum(a[:k])
            best = s
            for right in range(k, len(a)):
                s += a[right] - a[right - k]       # new day in, oldest day out
                best = max(best, s)
            return best
        ```

        ### Variable windows: the template
        ```python
        left = 0
        for right in range(len(a)):
            add(a[right])
            while window_is_invalid():
                remove(a[left]); left += 1
            update_answer(left, right)
        ```

        For "longest valid", update after shrinking. For "shortest valid", shrink while the window is still valid and update inside the loop. Each element enters once and leaves once, so it's O(n) even though there is a loop inside a loop.

        ### Longest substring without repeats
        Instead of removing characters one by one, store the last index of each character and jump:

        ```python
        def longest_unique(s):
            last, left, best = {}, 0, 0
            for i, c in enumerate(s):
                if c in last and last[c] >= left:
                    left = last[c] + 1
                last[c] = i
                best = max(best, i - left + 1)
            return best
        ```

        ```cpp
        int longestUnique(const std::string& s) {
            std::array<int, 256> last; last.fill(-1);
            int left = 0, best = 0;
            for (int i = 0; i < (int)s.size(); i++) {
                unsigned char c = s[i];
                if (last[c] >= left) left = last[c] + 1;
                last[c] = i;
                best = std::max(best, i - left + 1);
            }
            return best;
        }
        ```

        ```java
        int longestUnique(String s) {
            int[] last = new int[128];
            Arrays.fill(last, -1);
            int left = 0, best = 0;
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);        // assumes ASCII
                if (last[c] >= left) left = last[c] + 1;
                last[c] = i;
                best = Math.max(best, i - left + 1);
            }
            return best;
        }
        ```

        The `>= left` check matters: in "abba", when the second `a` arrives, its last index (0) is already outside the window, and jumping to 1 would move `left` backwards.

        ### Minimum window containing every character of t
        Keep `need[c]` (how many more of c we want) and `missing` (total still needed). Extend right; when `missing` hits 0, the window is valid, so shrink from the left as long as it stays valid, recording the shortest. A character whose `need` goes back above 0 makes the window invalid again. O(|s| + |t|).

        ### Exactly k: subtract two "at most" counts
        Counting windows with **exactly** k distinct values directly is awkward, because shrinking can go from k to k − 1 and back. Counting windows with **at most** k is easy: after shrinking, every window ending at `right` and starting at or after `left` is valid, which is `right − left + 1` windows. Then exactly(k) = atMost(k) − atMost(k − 1). The same trick counts subarrays with exactly k odd numbers or with sum exactly k in a 0/1 array.

        ### When the window lies
        Sliding window needs **monotonicity**: growing the window should only push it one way (sum up, distinct count up). With negative numbers, adding an element can lower the sum, so "shrink while sum > target" throws away answers. Example: `[4, 3, -1]` with target 6. The window reaches 7 at index 1, shrinks by dropping the 4, and never sees that the whole array sums to 6. Use prefix sums with a hash map for exact sums, or a monotonic deque of prefix sums for "shortest subarray with sum ≥ k" with negatives.

        Use it when: the problem asks for the longest, shortest or count of **contiguous** subarrays or substrings with a property that grows or shrinks steadily with the window.
    """),
    interview=[
        card("Find the length of the longest substring without repeating characters.",
             "Sliding window with the last index of each character. When the current character was last seen inside the window, jump `left` past it. Track the best width. O(n) time, O(alphabet) space.",
             twists=["Why do you need `last[c] >= left` (or `max`)? Give an input that breaks without it.",
                     "Now allow at most two repeats of any character. What changes?"]),
        card("Find the smallest substring of s that contains every character of t, counting duplicates.",
             "Count what t needs. Expand right, decreasing the missing count when a needed character arrives. When nothing is missing, shrink from the left while still valid, recording the shortest window. O(|s| + |t|).",
             twists=["t has repeated letters, like 'aab'. How does your count handle it?"]),
        card("Count subarrays with exactly k distinct values.",
             "Compute atMost(k) − atMost(k − 1). atMost uses a window that shrinks while it has more than k distinct values and adds `right − left + 1` windows at each step. O(n).",
             twists=["Why can't you count 'exactly k' directly with one shrinking window?"], trap=True),
        card("Why is a sliding window with a while loop inside a for loop still O(n)?",
             "`left` and `right` each move forward at most n times in total, so the inner loop runs at most n times across the entire run, not per iteration.",
             twists=["What change would break this guarantee?"]),
        card("Can you find the longest subarray with sum k using a sliding window?",
             "Only if all numbers are non-negative. With negatives, shrinking can discard valid answers because the sum isn't monotonic in the window size. Use prefix sums with a map of first-seen indices instead.",
             twists=["Give a three-element counterexample."], trap=True),
    ],
    checks=[
        predict("""
            def best_k(a, k):
                s = sum(a[:k])
                best = s
                for right in range(k, len(a)):
                    s += a[right] - a[right - k]
                    best = max(best, s)
                return best

            print(best_k([2, 1, 5, 1, 3, 2], 3), best_k([4, 4], 2))
            """, ["9 8", "8 8", "9 4", "11 8"], 0, "Windows of 3: 8, 7, 9, 6. The best is 5 + 1 + 3 = 9."),
        predict("""
            def longest_unique(s):
                last, left, best = {}, 0, 0
                for i, c in enumerate(s):
                    if c in last and last[c] >= left:
                        left = last[c] + 1
                    last[c] = i
                    best = max(best, i - left + 1)
                return best

            print(longest_unique("irctc"), longest_unique("aaaa"), longest_unique(""))
            """, ["4 1 0", "5 1 0", "3 1 0", "4 4 0"], 0, "'irct' has no repeat; the second 'c' forces the window to restart after the first."),
        review("An AI wrote 'longest substring without repeats'. Which input gives the wrong answer?", """
            def longest_unique(s):
                last, left, best = {}, 0, 0
                for i, c in enumerate(s):
                    if c in last:
                        left = last[c] + 1
                    last[c] = i
                    best = max(best, i - left + 1)
                return best
            """, ["'abba': returns 3 instead of 2", "'aaaa': returns 4", "'': raises KeyError", "Nothing is wrong"], 0,
             "At the last 'a', `last['a']` is 0, outside the window, so `left` jumps back from 2 to 1 and the window 'bba' is counted. Use `left = max(left, last[c] + 1)`."),
        predict("""
            from collections import Counter

            def min_window(s, t):
                need, missing = Counter(t), len(t)
                left, best = 0, None
                for right, ch in enumerate(s):
                    if need[ch] > 0:
                        missing -= 1
                    need[ch] -= 1
                    while missing == 0:
                        if best is None or right - left + 1 < len(best):
                            best = s[left:right + 1]
                        need[s[left]] += 1
                        if need[s[left]] > 0:
                            missing += 1
                        left += 1
                return best or ""

            print(min_window("kiranastore", "rst"), repr(min_window("abc", "d")))
            """, ["stor ''", "ranast ''", "rast ''", "stor None"], 0,
                "'ranast' covers r, s, t but 'stor' (s at 6, t at 7, r at 9) is shorter."),
        predict("""
            from collections import Counter

            def at_most(a, k):
                cnt, left, res = Counter(), 0, 0
                for right, x in enumerate(a):
                    cnt[x] += 1
                    while len(cnt) > k:
                        cnt[a[left]] -= 1
                        if cnt[a[left]] == 0:
                            del cnt[a[left]]
                        left += 1
                    res += right - left + 1
                return res

            a = [4, 4, 5, 4, 6]
            print(at_most(a, 2), at_most(a, 1), at_most(a, 2) - at_most(a, 1))
            """, ["12 6 6", "12 5 7", "15 6 9", "6 6 0"], 0,
                "atMost(2) counts 12 windows, atMost(1) counts 6, so exactly 2 distinct is 6."),
        concept("Why does 'shrink while sum > target' fail when the array has negative numbers?",
                ["Adding an element can lower the sum, so the sum isn't monotonic in window size and shrinking can discard answers",
                 "Negative numbers overflow", "The window can't hold negatives", "It doesn't fail; it just runs slower"], 0,
                "Sliding window relies on the window sum only rising as it grows. Use prefix sums with a hash map instead."),
        fill("Fill in the loop condition so the window shrinks only while it has more than k distinct values (prints 4).", """
            from collections import Counter
            s, k = "aabbcc", 2
            cnt, left, best = Counter(), 0, 0
            for right, ch in enumerate(s):
                cnt[ch] += 1
                while ____:
                    cnt[s[left]] -= 1
                    if cnt[s[left]] == 0:
                        del cnt[s[left]]
                    left += 1
                best = max(best, right - left + 1)
            print(best)
            """, ["len(cnt) > k", "len(cnt) >= k", "cnt[ch] > 1"], 0,
             "Shrink only while the rule is broken (more than k distinct). The best window is 'aabb'. `>=` shrinks valid windows too early.", expect="4"),
        predict("""
            vector<int> a{3, -1, 4, 1, 5, 9, 2};
            int k = 3, s = 0, best = INT_MIN;
            for (int i = 0; i < (int)a.size(); i++) {
                s += a[i];
                if (i >= k) s -= a[i - k];
                if (i >= k - 1) best = max(best, s);
            }
            cout << best << "\\n";
            """, ["16", "15", "14", "10"], 0, "The 3-wide sums are 6, 4, 10, 15, 16; the best is 5 + 9 + 2 = 16.", lang="cpp"),
        predict("""
            String s = "mumbai";
            int[] last = new int[128];
            Arrays.fill(last, -1);
            int left = 0, best = 0;
            for (int i = 0; i < s.length(); i++) {
                char c = s.charAt(i);
                if (last[c] >= left) left = last[c] + 1;
                last[c] = i;
                best = Math.max(best, i - left + 1);
            }
            System.out.println(best);
            """, ["5", "6", "4", "3"], 0, "The second 'm' moves left to 1; 'umbai' has five distinct letters.", lang="java"),
        scenario("A bank's fraud team wants the shortest run of consecutive transactions whose net amount is at least ₹1 lakh. Amounts include refunds (negative values). A teammate proposes a standard sliding window. What do you say?",
                 ["Refunds break the window's monotonicity; use prefix sums with a monotonic deque", "Sliding window is fine because amounts are integers",
                  "Sort the transactions first", "Use binary search on each transaction"], 0,
                 "With negatives, shrinking can throw away answers. The prefix-sum deque technique handles 'shortest with sum ≥ k' in O(n)."),
        order("Put the lines in order: the maximum sum of any 2 consecutive values (prints 9).", [
            "a, k = [1, 4, 2, 7, 1], 2",
            "s = best = sum(a[:k])",
            "for r in range(k, len(a)):",
            "    s += a[r] - a[r - k]",
            "    best = max(best, s)",
            "print(best)",
        ], "Start with the first window, then slide: add the new element and drop the oldest in one step.", expect="9"),
    ],
    hook=hook(
        "A sliding window is the train window on a Mumbai local: as the train moves, one new building enters on the right and one leaves on the left. You never need to look at the whole street again.",
        "Add the new, drop the old; both pointers only move forward.",
    ),
))

# ---------------------------------------------------------------- Kadane
TOPICS.append(topic(
    "algo-arr-kadane", "Kadane's algorithm and subarray problems", "interview", 3, 4, 20,
    covers=[
        "Maximum subarray sum: extend the current run or start fresh",
        "Tracking the start and end indices of the best subarray",
        "Maximum product subarray: keep both the max and the min",
        "Circular maximum subarray: total minus the minimum subarray",
        "Maximum sum with at most one deletion (two states)",
        "Subarray vs subsequence, and the all-negative edge case",
    ],
    brief=md("""
        - **Kadane:** `cur = max(x, cur + x)`, `best = max(best, cur)`. A run with a negative total only hurts what follows, so drop it. O(n), O(1).
        - Start `best` at `a[0]` (or −∞), never 0, or an all-negative array returns 0.
        - **Indices:** when `cur` restarts at x, remember that position as a tentative start; copy it to the answer when `best` improves.
        - **Max product:** a negative flips the biggest and smallest, so track both. Zeros reset.
        - **Circular:** the answer either doesn't wrap (plain Kadane) or wraps, which equals `total − minimum subarray`. If all values are negative, return plain Kadane.
        - **One deletion allowed:** keep two running values, "no deletion yet" and "one deletion used".
        - **Subarray** = contiguous; **subsequence** = any elements in order. Max subsequence sum is just the sum of the positives.
        - **Trap:** circular Kadane on an all-negative array gives 0 (the empty wrap) unless you guard it.
    """),
    deep=md("""
        ### The idea
        Walk left to right keeping `cur`, the best sum of a subarray that **ends here**. Either the best one ending here extends the best one ending at the previous position, or it starts fresh at this element. That's a one-line DP:

        ```python
        def kadane(a):
            cur = best = a[0]
            start = s = e = 0
            for i in range(1, len(a)):
                if cur + a[i] < a[i]:
                    cur, start = a[i], i        # restart here
                else:
                    cur += a[i]
                if cur > best:
                    best, s, e = cur, start, i
            return best, s, e
        ```

        ```cpp
        std::tuple<long long, int, int> kadane(const std::vector<int>& a) {
            long long cur = a[0], best = a[0];
            int start = 0, s = 0, e = 0;
            for (int i = 1; i < (int)a.size(); i++) {
                if (cur + a[i] < a[i]) { cur = a[i]; start = i; }
                else cur += a[i];
                if (cur > best) { best = cur; s = start; e = i; }
            }
            return {best, s, e};
        }
        ```

        ```java
        long[] kadane(int[] a) {
            long cur = a[0], best = a[0];
            int start = 0, s = 0, e = 0;
            for (int i = 1; i < a.length; i++) {
                if (cur + a[i] < a[i]) { cur = a[i]; start = i; }
                else cur += a[i];
                if (cur > best) { best = cur; s = start; e = i; }
            }
            return new long[]{best, s, e};
        }
        ```

        Start `best` at the first element. Starting at 0 silently assumes an empty subarray is allowed, which turns `[-3, -1, -2]` into 0 instead of −1. Ask the interviewer whether empty is allowed; it's a classic clarifying question.

        ### Maximum product
        Multiplying by a negative turns the largest product into the smallest and vice versa, so keep both:

        ```python
        def max_product(a):
            hi = lo = best = a[0]
            for x in a[1:]:
                if x < 0:
                    hi, lo = lo, hi
                hi = max(x, hi * x)
                lo = min(x, lo * x)
                best = max(best, hi)
            return best
        ```

        A zero makes both `hi` and `lo` restart at the next element because `max(x, 0 * x)` picks x. In C++ and Java products overflow fast; ask about the range, or use 64-bit and note the limit.

        ### Circular arrays
        A subarray of a circular array either sits inside the normal array (plain Kadane) or wraps around the end. A wrapping subarray is everything **except** a middle block, and it's largest when that block is the **minimum** subarray. So the answer is `max(kadane_max, total − kadane_min)`. If every value is negative, the minimum subarray is the whole array and `total − min` is 0, an empty wrap, so return `kadane_max` instead.

        ### One deletion
        Track two values at each index: `keep`, the best sum ending here with no deletion, and `dropped`, the best sum ending here with exactly one element deleted. `dropped` either deletes the current element (`keep` from before) or extends an earlier deletion (`dropped + x`):

        ```python
        dropped = max(dropped + x, keep)    # use the old keep
        keep = max(keep + x, x)
        best = max(best, keep, dropped)
        ```

        The same "small set of states per index" idea scales to k deletions and to the stock-trading family.

        ### Subarray vs subsequence
        A subarray is contiguous; there are n(n + 1)/2 of them. A subsequence keeps order but may skip elements; there are 2ⁿ. Maximum subsequence sum needs no algorithm at all: add the positives (or take the largest element if none are positive). Mixing up the two words changes the whole problem, so confirm which one is meant.

        Use it when: the question asks for the best contiguous sum, product or score, especially with "in one pass" or "O(1) space".
    """),
    interview=[
        card("Find the maximum subarray sum in O(n).",
             "Kadane: the best subarray ending at i is either a[i] alone or a[i] added to the best ending at i − 1. Keep that running value and the best seen. O(n) time, O(1) space.",
             twists=["All numbers are negative. What does your code return, and why is initialising with 0 wrong?",
                     "Return the start and end indices too."]),
        card("Find the maximum product subarray.",
             "Track both the maximum and minimum product ending at each index, because a negative number swaps them. Update best from the maximum. Zeros reset both.",
             twists=["Why isn't plain Kadane on products enough? Give an input."], trap=True),
        card("Maximum subarray sum in a circular array.",
             "Take the larger of the normal Kadane maximum and total minus the minimum subarray (the wrap-around case). If all elements are negative, return the normal maximum, since total − min would be an empty subarray.",
             twists=["Your answer for [-3, -2, -5] came out as 0. What did you miss?"], trap=True),
        card("Maximum subarray sum if you may delete at most one element.",
             "Keep two states per index: best ending here with no deletion, and with one deletion (either delete this element, or extend an earlier deletion). O(n), O(1).",
             twists=["The result must still be non-empty. Which input tests that?"]),
        card("What's the difference between a subarray and a subsequence?",
             "A subarray is contiguous; a subsequence keeps relative order but can skip elements. There are O(n²) subarrays and 2ⁿ subsequences, so the algorithms are completely different.",
             twists=["Maximum sum subsequence: does it need Kadane?"]),
    ],
    checks=[
        predict("""
            def kadane(a):
                cur = best = a[0]
                for x in a[1:]:
                    cur = max(x, cur + x)
                    best = max(best, cur)
                return best

            print(kadane([5, -9, 6, -2, 3, -8, 2]), kadane([-3, -1, -2]))
            """, ["7 -1", "7 0", "6 -1", "5 -1"], 0,
                "6 − 2 + 3 = 7 is the best block; the 5 is cut off by the −9. All-negative input returns the largest single value."),
        review("An AI wrote max subarray sum. Which input breaks it?", """
            def max_sub(a):
                cur = best = 0
                for x in a:
                    cur = max(0, cur + x)
                    best = max(best, cur)
                return best
            """, ["[-5, -2, -9]: returns 0 instead of -2", "[1, 2, 3]: returns 5", "[0]: raises an error", "Nothing is wrong"], 0,
             "Clamping at 0 assumes an empty subarray is allowed. If at least one element must be taken, start from `a[0]`."),
        predict("""
            def kadane_idx(a):
                cur = best = a[0]
                start = s = e = 0
                for i in range(1, len(a)):
                    if cur + a[i] < a[i]:
                        cur, start = a[i], i
                    else:
                        cur += a[i]
                    if cur > best:
                        best, s, e = cur, start, i
                return best, s, e

            print(kadane_idx([3, -5, 2, 2, -1, 4, -9]))
            """, ["(7, 2, 5)", "(8, 0, 5)", "(4, 5, 5)", "(7, 2, 6)"], 0,
                "After 3 − 5 = −2 the run restarts at index 2: 2 + 2 − 1 + 4 = 7 ends at index 5."),
        predict("""
            def max_product(a):
                hi = lo = best = a[0]
                for x in a[1:]:
                    if x < 0:
                        hi, lo = lo, hi
                    hi = max(x, hi * x)
                    lo = min(x, lo * x)
                    best = max(best, hi)
                return best

            print(max_product([2, -5, -2, -4, 3]), max_product([-2, 0, -1]))
            """, ["24 0", "20 0", "24 2", "240 0"], 0,
                "−2 × −4 × 3 = 24 beats 2 × −5 × −2 = 20. With a zero between two negatives, 0 is the best."),
        fill("Fill in the swap so the product version handles negatives (prints 24).", """
            a = [-2, 3, -4]
            hi = lo = best = a[0]
            for x in a[1:]:
                if x < 0:
                    ____
                hi = max(x, hi * x)
                lo = min(x, lo * x)
                best = max(best, hi)
            print(best)
            """, ["hi, lo = lo, hi", "hi = -hi", "lo = 0", "pass"], 0,
             "A negative turns the smallest product into the largest, so the two swap roles before multiplying: −2 × 3 × −4 = 24.", expect="24"),
        predict("""
            vector<int> a{8, -4, -6, 7};
            long long curMax = 0, curMin = 0, best = LLONG_MIN, worst = LLONG_MAX, total = 0;
            for (int x : a) {
                curMax = max<long long>(x, curMax + x); best = max(best, curMax);
                curMin = min<long long>(x, curMin + x); worst = min(worst, curMin);
                total += x;
            }
            cout << (best < 0 ? best : max(best, total - worst)) << "\\n";
            """, ["15", "8", "5", "10"], 0,
                "The wrap 7 + 8 = 15 skips the minimum block −4 − 6 = −10: total 5 − (−10) = 15.", lang="cpp"),
        review("An AI wrote circular max subarray. Which input breaks it?", """
            def circular_max(a):
                def kad(b):
                    cur = best = b[0]
                    for x in b[1:]:
                        cur = max(x, cur + x)
                        best = max(best, cur)
                    return best
                return max(kad(a), sum(a) + kad([-x for x in a]))
            """, ["[-3, -2, -5]: returns 0 instead of -2", "[4, -1, 4]: returns 7", "[1]: raises an error", "Nothing is wrong"], 0,
             "`sum(a) + kad(-a)` is total minus the minimum subarray. When everything is negative that's 0, an empty wrap. Return `kad(a)` if it is negative."),
        predict("""
            def one_deletion(a):
                keep, dropped, best = a[0], float("-inf"), a[0]
                for x in a[1:]:
                    dropped = max(dropped + x, keep)
                    keep = max(keep + x, x)
                    best = max(best, keep, dropped)
                return best

            print(one_deletion([3, -7, 4, 2]), one_deletion([-4, -2]))
            """, ["9 -2", "6 -2", "9 0", "9 -4"], 0,
                "Deleting −7 joins 3 and 4 + 2 for 9. With [−4, −2], the best non-empty choice is −2."),
        concept("How many subarrays and how many subsequences (including empty) does an array of 4 elements have?",
                ["10 subarrays, 16 subsequences", "16 subarrays, 10 subsequences", "4 and 8", "10 and 10"], 0,
                "Subarrays: n(n + 1)/2 = 10 non-empty. Subsequences: 2⁴ = 16 including the empty one."),
        predict("""
            int[] change = {-20, 50, -10, 30, -70, 40};
            long cur = change[0], best = change[0];
            for (int i = 1; i < change.length; i++) {
                cur = Math.max(change[i], cur + change[i]);
                best = Math.max(best, cur);
            }
            System.out.println(best);
            """, ["70", "40", "50", "90"], 0, "50 − 10 + 30 = 70 is the best run of daily price changes.", lang="java"),
        scenario("You have a stock's daily price changes for a year and want the most profit from one buy and one later sell. How does Kadane apply?",
                 ["Run Kadane on the daily changes: the best run is the best hold period", "Sort the prices", "Take max price minus min price",
                  "Kadane doesn't apply; use a heap"], 0,
                 "Profit from day i to j is the sum of changes between them. Max minus min ignores that the buy must come first."),
        order("Put Kadane's lines in order (prints 6).", [
            "a = [-1, 3, -2, 5]",
            "cur = best = a[0]",
            "for x in a[1:]:",
            "    cur = max(x, cur + x)",
            "    best = max(best, cur)",
            "print(best)",
        ], "Update the best-ending-here first, then the overall best; the other way round misses the run that ends at the last element (3 − 2 + 5 = 6).", expect="6"),
    ],
    hook=hook(
        "Kadane is a cricket team chasing a big partnership. If the current partnership has gone negative (it's costing you), you send in a fresh pair rather than carrying the losses forward, and you note the best partnership of the innings as you go.",
        "Extend or restart: cur = max(x, cur + x), and never start best at 0.",
    ),
))

# ---------------------------------------------------------------- string basics
TOPICS.append(topic(
    "algo-str-basics", "String manipulation patterns", "core", 3, 4, 20,
    covers=[
        "Frequency counts with an array of size 26 (or a hash map for Unicode)",
        "Palindromes: two-pointer check and expand around the centre",
        "Anagrams and character signatures (sorted key or count key)",
        "String building costs in Python, C++ and Java",
        "Parsing numbers and tokens, signs, spaces and overflow",
        "Comparing and sorting strings, including custom concatenation orders",
    ],
    brief=md("""
        - **Counts:** for lowercase letters use `cnt[ord(c) - ord('a')]` (`c - 'a'` in C++/Java): 26 ints, O(1) space. Use a map for Unicode.
        - **Palindrome check:** two pointers from both ends. **Longest palindromic substring:** expand around each of the 2n − 1 centres: O(n²) time, O(1) space.
        - **Anagram key:** sorted string (O(k log k)) or the tuple of 26 counts (O(k)). Group anagrams in a map from key to list.
        - **Building:** Python and Java strings are immutable; collect pieces and `''.join(...)` / use `StringBuilder`. C++ `std::string` is mutable; `s += x` is amortised O(1), but `s = s + x` copies.
        - **Parsing:** handle spaces, a sign, leading zeros and overflow. Java's `Integer.parseInt(" 42")` throws; Python's `int(" 42 ")` doesn't.
        - Strings compare **lexicographically**: `"10" < "9"`.
        - **Trap:** comparing strings with `==` in Java checks identity, not content. Use `.equals`.
    """),
    deep=md("""
        ### Counting characters
        Most string questions reduce to "how many of each character". For lowercase English letters a fixed array beats a hash map: no hashing, cache-friendly, and two arrays compare in O(26).

        ```python
        def is_anagram(a, b):
            if len(a) != len(b):
                return False
            cnt = [0] * 26
            for x, y in zip(a, b):
                cnt[ord(x) - 97] += 1
                cnt[ord(y) - 97] -= 1
            return all(v == 0 for v in cnt)
        ```

        ```cpp
        bool isAnagram(const std::string& a, const std::string& b) {
            if (a.size() != b.size()) return false;
            int cnt[26] = {};
            for (size_t i = 0; i < a.size(); i++) { cnt[a[i] - 'a']++; cnt[b[i] - 'a']--; }
            for (int v : cnt) if (v != 0) return false;
            return true;
        }
        ```

        ```java
        boolean isAnagram(String a, String b) {
            if (a.length() != b.length()) return false;
            int[] cnt = new int[26];
            for (int i = 0; i < a.length(); i++) { cnt[a.charAt(i) - 'a']++; cnt[b.charAt(i) - 'a']--; }
            for (int v : cnt) if (v != 0) return false;
            return true;
        }
        ```

        Ask about the character set. Uppercase, digits or Hindi text need a bigger array or a map, and in Java a `char` is a UTF-16 unit, so some characters (emoji) take two.

        ### Palindromes
        **Check:** compare `s[l]` and `s[r]` moving inward. A common variant ignores case and non-alphanumerics: skip such characters at each pointer, compare lowercased.

        **Longest palindromic substring:** every palindrome has a centre, either a character (odd length) or a gap between two (even length). Expand from each of the 2n − 1 centres while the ends match. O(n²) worst case, O(1) space, and usually what interviewers expect; Manacher's O(n) is in the advanced topic.

        ```python
        def longest_pal(s):
            best = ""
            for c in range(len(s)):
                for l, r in ((c, c), (c, c + 1)):          # odd, even
                    while l >= 0 and r < len(s) and s[l] == s[r]:
                        l -= 1; r += 1
                    if r - l - 1 > len(best):
                        best = s[l + 1:r]
            return best
        ```

        ### Signatures for grouping
        To group anagrams, map each word to a key that all its anagrams share: `"".join(sorted(w))`, or `tuple(counts)` which avoids the sort. The same idea (a canonical form) groups shifted strings ("abc", "bcd": key on the gaps between letters) and isomorphic strings (key on the pattern of first occurrences).

        ### What string building really costs
        | language | `s += piece` in a loop | the fast way |
        |---|---|---|
        | Python | may copy each time (CPython sometimes optimises, don't rely on it) | collect in a list, `''.join(parts)` |
        | Java | new `String` each time: O(n²) total | `StringBuilder.append` |
        | C++ | amortised O(1) on `std::string` | `+=` or `reserve` first; avoid `s = s + x` |

        Slicing and `substr`/`substring` copy in all three, so a loop of slices is O(n²).

        ### Parsing
        Writing your own `atoi` is a classic: skip leading spaces, read an optional sign, read digits, stop at the first non-digit, and clamp or reject on overflow **before** it happens (`if val > (MAX - d) / 10`). Library behaviour differs: Python `int(" -42 ")` strips spaces and returns −42; Java `Integer.parseInt(" 42")` throws `NumberFormatException`; C++ `std::stoi(" 42abc")` skips leading spaces, returns 42 and ignores the rest. For tokens, `split()` in Python, `istringstream >> word` in C++, `split("\\\\s+")` in Java.

        ### Comparing and sorting
        Strings compare character by character, so `"10" < "9"` and `"apple" > "app"`. Sort numbers stored as text by converting, or by `(len, s)` when they have no leading zeros. Some problems need a custom order: to arrange numbers into the largest concatenation, put a before b when `a + b > b + a`, then fix the all-zeros case ("00" should be "0").

        Use it when: counting, matching or rearranging characters, which covers most warm-up questions in campus and startup rounds.
    """),
    interview=[
        card("Check whether two strings are anagrams.",
             "Compare lengths, then count characters: increment for one string, decrement for the other, and check all counts are zero. O(n) time, O(1) space for a fixed alphabet; sorting both is O(n log n).",
             twists=["The strings may contain any Unicode character. What changes?",
                     "Find all start indices in s where an anagram of p begins."]),
        card("Find the longest palindromic substring.",
             "Expand around each of the 2n − 1 centres (characters and gaps) while the ends match, keeping the longest. O(n²) time, O(1) space. Manacher's algorithm does it in O(n).",
             twists=["Why do you need even-length centres? Give an input that fails without them."]),
        card("Group a list of words into anagram groups.",
             "Map each word to a canonical key, its sorted letters or its 26-letter count tuple, and append it to that key's list in a hash map. O(N·k log k) or O(N·k).",
             twists=["Which key is faster for long words, and why can't you use a plain list of counts as a Python dict key?"]),
        card("Why is building a string with `+=` in a Java loop slow?",
             "Java strings are immutable, so each `+=` creates a new string and copies the old content: O(n²) for n appends. `StringBuilder` appends in amortised O(1).",
             twists=["Is the same true for C++ `std::string`?"], trap=True),
        card("Arrange numbers to form the largest possible number.",
             "Convert to strings and sort with the rule 'a goes before b if a + b > b + a'. Join, and return '0' if the result starts with '0'.",
             twists=["Why doesn't plain descending string order work for 4 and 42?",
                     "What does your code print for [0, 0]?"], trap=True),
    ],
    checks=[
        predict("""
            from collections import Counter
            print(Counter("listen") == Counter("silent"), sorted("ratna") == sorted("tarun"))
            """, ["True False", "True True", "False False", "False True"], 0,
                "Same letters with the same counts make an anagram; 'ratna' has two a's and no u."),
        predict("""
            def longest_pal(s):
                best = ""
                for c in range(len(s)):
                    for l, r in ((c, c), (c, c + 1)):
                        while l >= 0 and r < len(s) and s[l] == s[r]:
                            l -= 1; r += 1
                        if r - l - 1 > len(best):
                            best = s[l + 1:r]
                return best

            print(longest_pal("xabacabay"), longest_pal("noonday"))
            """, ["abacaba noon", "aba noon", "abacaba oo", "bacab noon"], 0,
                "'abacaba' grows from the centre 'c'. 'noon' needs an even centre between the two o's."),
        review("An AI wrote this check for a login form. What's wrong?", """
            static boolean samePin(String typed, String stored) {
                return typed == stored;
            }
            """, ["`==` compares references, so equal text from different objects returns false; use `equals`", "It should use `compareTo` < 0",
                  "Strings can't be compared in Java", "Nothing is wrong"], 0,
             "Two strings with the same characters are often different objects. Use `typed.equals(stored)`; for secrets, a constant-time comparison is better still.",
             lang="java"),
        predict("""
            print(sorted(["10", "9", "100", "2"]), "10" < "9")
            """, ["['10', '100', '2', '9'] True", "['2', '9', '10', '100'] False", "['10', '100', '2', '9'] False", "['9', '2', '100', '10'] True"], 0,
                "String order compares the first characters: '1' < '2' < '9'. Convert to int, or sort by (len, s), for numeric order."),
        predict("""
            string a = "apple", b = "app";
            cout << (a < b) << " " << (a.compare(b) > 0) << " " << (string("Zoo") < string("apple")) << "\\n";
            """, ["0 1 1", "1 0 0", "0 1 0", "1 1 1"], 0,
                "A prefix is smaller than the longer string. Uppercase letters come before lowercase in ASCII, so 'Zoo' < 'apple'.", lang="cpp"),
        fill("Fill in the comparator so the numbers form the largest number (prints 945442).", """
            from functools import cmp_to_key
            nums = [4, 42, 45, 9]
            s = [str(x) for x in nums]
            s.sort(key=cmp_to_key(lambda a, b: ____))
            print("".join(s))
            """, ["(b + a > a + b) - (b + a < a + b)", "(a > b) - (a < b)", "(b > a) - (b < a)", "len(a) - len(b)"], 0,
             "Compare the two possible concatenations. Plain descending order puts '42' before '4', giving 945424, which is smaller than 945442.", expect="945442"),
        review("An AI wrote a palindrome check for a 'fun with words' app. Which input does it get wrong?", """
            def is_palindrome(s):
                return s == s[::-1]
            """, ["\"Madam, I'm Adam\": case and punctuation make it return False", "\"\": returns False", "\"a\": returns False", "Nothing is wrong"], 0,
             "Phrase palindromes need normalising: keep only alphanumerics and lowercase them. Ask whether the problem wants that."),
        predict("""
            int n = Integer.parseInt(" 42");
            System.out.println(n);
            """, ["Error: NumberFormatException", "42", " 42", "0"], 0,
                "Java's parseInt rejects the space. Call `trim()` (or `strip()`) first.", lang="java"),
        predict("""
            print(int(" -42 "), int("0042"))
            """, ["-42 42", "Error: ValueError", "-42 0042", "42 42"], 0,
                "Python's int() strips surrounding whitespace and accepts leading zeros in a decimal string."),
        concept("To group 10⁵ words of length up to 100 by anagram, which key is cheapest to build?",
                ["A tuple of 26 letter counts: O(k) per word", "The sorted word: O(k) per word", "The word reversed", "The length of the word"], 0,
                "Counting is O(k); sorting is O(k log k). Both are valid keys; length and reversal don't identify anagrams."),
        scenario("A Java service builds a 10⁵-line CSV report with `report += line + \"\\n\"` and takes minutes. What's the fix?",
                 ["Use a StringBuilder (or write lines straight to the output stream)", "Use `concat()` instead of `+=`", "Add more heap memory", "Use a char array of size 26"], 0,
                 "Each `+=` copies the whole report so far: O(n²) characters. StringBuilder appends in amortised O(1)."),
        order("Put the lines in order: a two-pointer palindrome check (prints `True False`).", [
            "def is_pal(s):",
            "    l, r = 0, len(s) - 1",
            "    while l < r:",
            "        if s[l] != s[r]: return False",
            "        l, r = l + 1, r - 1",
            "    return True",
            "print(is_pal('malayalam'), is_pal('kerala'))",
        ], "Compare the ends and move inward; one mismatch is enough to stop.", expect="True False"),
    ],
    hook=hook(
        "Two words are anagrams if they'd make the same pile of Scrabble tiles. You don't need to rearrange anything, just count the tiles of each letter and compare the piles.",
        "Count, don't sort; build with join or StringBuilder; compare with equals.",
    ),
))

# ---------------------------------------------------------------- string matching
TOPICS.append(topic(
    "algo-str-matching", "String matching: KMP, Z and rolling hash", "interview", 2, 5, 28,
    covers=[
        "The naive O(n·m) search and its worst case",
        "KMP and the prefix function (failure function)",
        "The Z-function",
        "Rabin-Karp rolling hash, collisions and double hashing",
        "Repeated-substring and period problems from the prefix function",
        "When to just use the built-in find, and its guarantees per language",
    ],
    brief=md("""
        - **Naive search:** O(n·m) worst case (text `aaaa…a`, pattern `aa…ab`).
        - **Prefix function:** `pi[i]` = length of the longest proper prefix of `s[:i+1]` that is also its suffix. Built in O(m).
        - **KMP:** on a mismatch, fall back to `pi[k - 1]` instead of restarting; the text pointer never moves back: O(n + m). Easy form: prefix function of `pattern + '#' + text`.
        - **Z-function:** `z[i]` = length of the longest common prefix of `s` and `s[i:]`. Matches are where `z == m` in `pattern + '#' + text`.
        - **Rabin-Karp:** hash each length-m window, updating in O(1) as it slides. Hashes can collide: verify, or use two moduli.
        - **Smallest period** of s is `p = n - pi[n - 1]`; s is a repetition of a block iff `p < n` and `n % p == 0`.
        - **Trap:** rolling-hash code that returns on a hash match without checking the characters gives wrong answers on collisions.
    """),
    deep=md("""
        ### Why naive search can be slow
        Try every start in the text and compare the pattern character by character. On normal text it's fast, because mismatches come early. On `text = "a" * n`, `pattern = "a" * (m - 1) + "b"` every start compares m characters before failing: O(n·m).

        ### The prefix function
        For each position, `pi[i]` says how long a prefix of the string reappears ending at i. For `"aabaaab"` it's `[0, 1, 0, 1, 2, 2, 3]`: at the end, `"aab"` is both a prefix and a suffix. It's computed by reusing earlier answers:

        ```python
        def prefix_function(s):
            pi = [0] * len(s)
            for i in range(1, len(s)):
                k = pi[i - 1]                    # best border so far
                while k and s[i] != s[k]:
                    k = pi[k - 1]                # fall back to a shorter border
                if s[i] == s[k]:
                    k += 1
                pi[i] = k
            return pi
        ```

        ```cpp
        std::vector<int> prefixFunction(const std::string& s) {
            std::vector<int> pi(s.size());
            for (size_t i = 1; i < s.size(); i++) {
                int k = pi[i - 1];
                while (k > 0 && s[i] != s[k]) k = pi[k - 1];
                if (s[i] == s[k]) k++;
                pi[i] = k;
            }
            return pi;
        }
        ```

        ```java
        int[] prefixFunction(String s) {
            int[] pi = new int[s.length()];
            for (int i = 1; i < s.length(); i++) {
                int k = pi[i - 1];
                while (k > 0 && s.charAt(i) != s.charAt(k)) k = pi[k - 1];
                if (s.charAt(i) == s.charAt(k)) k++;
                pi[i] = k;
            }
            return pi;
        }
        ```

        `k` rises by at most one per step and each fallback lowers it, so the total work is O(m), the same amortised argument as two pointers.

        **KMP search:** compute `pi` on `pattern + "#" + text` (any separator not in either string). Wherever `pi[i] == m`, a match ends at i, so it starts at `i − 2m` in the text. Total O(n + m), and the text is read once, left to right, which suits streams.

        ### The Z-function
        `z[i]` is how far `s[i:]` agrees with the start of `s`. For `"aabxaab"` it's `[0, 1, 0, 0, 3, 1, 0]`. It's computed in O(n) by keeping the rightmost matched box `[l, r)` and reusing values inside it. On `pattern + "#" + text`, matches are the positions where `z[i] == m`. KMP and Z solve the same problems; use whichever you can write correctly under pressure.

        ### Rabin-Karp
        Treat a window as a number in base B modulo a large prime M: `h = (c₀·B^(m−1) + … + c_(m−1)) mod M`. Sliding right removes the leading character and adds a new one in O(1):
        `h = ((h − c_out·B^(m−1))·B + c_in) mod M`.
        In C++ and Java keep values non-negative after the subtraction (`(x % M + M) % M`) and use 64-bit arithmetic for the product.

        Different strings can share a hash, so either verify each hash match by comparing characters (expected O(n + m), worst O(n·m)) or use two independent moduli to make collisions vanishingly rare. In contests, fixed known parameters can be broken by crafted tests: pick a random base and a large prime modulus. Plain unsigned overflow (modulus 2⁶⁴) is weak for every base, because Thue–Morse strings collide. Rabin-Karp shines when comparing **many** substrings: "longest repeated substring" via binary search on length, or checking whether two documents share any 50-character run.

        ### Periods and repetitions
        If a string has a border of length b, it has period `n − b`. The longest border is `pi[n − 1]`, so the smallest period is `p = n − pi[n − 1]`. `"abcabcabc"` has p = 3 and 9 % 3 == 0, so it's "abc" repeated. `"abcab"` has p = 3 too, but 5 % 3 ≠ 0: it's periodic without being a whole repetition. A neat alternative check: s is a repetition iff s occurs in `(s + s)[1:-1]`.

        ### When to use built-in find
        In an interview, say "I'd use the library unless you want me to implement matching". Know the guarantees: CPython's `str.find` uses a two-way algorithm for longer needles (since 3.10), so it avoids the quadratic worst case; C++ `std::string::find` and Java `indexOf` have no linear worst-case guarantee. C++17 adds `std::boyer_moore_searcher` for long patterns. Implement KMP or Z when the interviewer asks for it, when you need all occurrences with a guarantee, or when the problem needs the prefix or Z array itself (periods, borders, counting prefixes).

        Use it when: a problem talks about finding a pattern, repeated blocks, borders, or comparing many substrings for equality.
    """),
    interview=[
        card("What does the KMP prefix function store, and how does it make search linear?",
             "`pi[i]` is the length of the longest proper prefix that is also a suffix of `s[:i+1]`. On a mismatch, KMP jumps to that border instead of restarting, so the text pointer never moves back and the total work is O(n + m).",
             twists=["Why is computing the prefix function O(m) even though it has a while loop inside a for loop?"]),
        card("How do you check whether a string is some block repeated more than once?",
             "Compute `p = n − pi[n − 1]`; it is a repetition iff `p < n` and `n % p == 0`. Alternatively, check whether s appears in `(s + s)[1:-1]`.",
             twists=["'abcab' has period 3. Is it a repetition?"], trap=True),
        card("How does Rabin-Karp handle hash collisions?",
             "When two hashes match it compares the actual characters, or it uses two independent hashes so a false match is extremely unlikely. Without verification, collisions produce wrong answers.",
             twists=["Why is hashing modulo 2⁶⁴ (plain unsigned overflow) unsafe in contests even with a random base?",
                     "What is Rabin-Karp's worst-case time with verification?"]),
        card("When would you pick Z over KMP, or a rolling hash over both?",
             "Z and KMP both give O(n + m) exact matching; Z is often easier when you need 'how much of the prefix matches here'. Rolling hash is best for comparing many substrings in O(1) each, like binary-searching the length of the longest repeated substring.",
             twists=["Which of the three works on a stream where you can't look back?"]),
        card("Is calling `text.find(pattern)` acceptable in an interview?",
             "Usually yes for a sub-step, but say its complexity. CPython's find avoids quadratic worst case for long needles; C++ `string::find` and Java `indexOf` can be O(n·m). If matching is the question itself, implement KMP or Z.",
             twists=["The interviewer says 'assume find is O(n·m)'. When does that matter?"], trap=True),
    ],
    checks=[
        predict("""
            def prefix_function(s):
                pi = [0] * len(s)
                for i in range(1, len(s)):
                    k = pi[i - 1]
                    while k and s[i] != s[k]:
                        k = pi[k - 1]
                    if s[i] == s[k]:
                        k += 1
                    pi[i] = k
                return pi

            print(prefix_function("abcabcd"))
            """, ["[0, 0, 0, 1, 2, 3, 0]", "[0, 0, 0, 1, 2, 3, 4]", "[0, 1, 2, 3, 4, 5, 6]", "[0, 0, 0, 0, 0, 0, 0]"], 0,
                "'abc' reappears at positions 3-5, so the border grows 1, 2, 3; 'd' matches no prefix and drops it to 0."),
        predict("""
            def prefix_function(s):
                pi = [0] * len(s)
                for i in range(1, len(s)):
                    k = pi[i - 1]
                    while k and s[i] != s[k]:
                        k = pi[k - 1]
                    if s[i] == s[k]:
                        k += 1
                    pi[i] = k
                return pi

            def find_all(text, pat):
                pi = prefix_function(pat + "#" + text)
                m = len(pat)
                return [i - 2 * m for i in range(len(pi)) if pi[i] == m]

            print(find_all("abababa", "aba"), find_all("upiupiu", "piu"))
            """, ["[0, 2, 4] [1, 4]", "[0, 4] [1, 4]", "[2, 4, 6] [3, 6]", "[0, 2, 4] [1]"], 0,
                "Overlapping matches are all found: 'aba' starts at 0, 2 and 4."),
        predict("""
            def z_function(s):
                n = len(s)
                z = [0] * n
                l = r = 0
                for i in range(1, n):
                    if i < r:
                        z[i] = min(r - i, z[i - l])
                    while i + z[i] < n and s[z[i]] == s[i + z[i]]:
                        z[i] += 1
                    if i + z[i] > r:
                        l, r = i, i + z[i]
                return z

            print(z_function("aabxaab"), z_function("aaaaa"))
            """, ["[0, 1, 0, 0, 3, 1, 0] [0, 4, 3, 2, 1]", "[0, 1, 0, 0, 3, 1, 0] [0, 1, 1, 1, 1]", "[0, 0, 0, 0, 3, 0, 0] [0, 4, 3, 2, 1]", "[7, 1, 0, 0, 3, 1, 0] [5, 4, 3, 2, 1]"], 0,
                "z[4] = 3 because 'aab' at index 4 matches the prefix. z[0] is left 0 by convention here."),
        review("An AI wrote Rabin-Karp for a plagiarism checker. What's wrong?", """
            def find(text, pat, B=256, M=1_000_003):
                m = len(pat)
                if m > len(text):
                    return -1
                hp = ht = 0
                for i in range(m):
                    hp = (hp * B + ord(pat[i])) % M
                    ht = (ht * B + ord(text[i])) % M
                high = pow(B, m - 1, M)
                for i in range(len(text) - m + 1):
                    if hp == ht:
                        return i
                    if i + m < len(text):
                        ht = ((ht - ord(text[i]) * high) * B + ord(text[i + m])) % M
                return -1
            """, ["Line 11: a hash match is returned without comparing the characters, so collisions give false matches",
                  "Line 14: Python's % can return a negative number here", "Line 9: pow with three arguments is O(m²)", "Nothing is wrong"], 0,
             "Equal hashes don't prove equal strings. Check `text[i:i + m] == pat` before returning. (Python's % is never negative for a positive modulus; in C++ and Java you would need to fix that too.)"),
        predict("""
            def prefix_function(s):
                pi = [0] * len(s)
                for i in range(1, len(s)):
                    k = pi[i - 1]
                    while k and s[i] != s[k]:
                        k = pi[k - 1]
                    if s[i] == s[k]:
                        k += 1
                    pi[i] = k
                return pi

            for s in ["abcabcabc", "abcab", "aaaa"]:
                p = len(s) - prefix_function(s)[-1]
                print(s, p, p < len(s) and len(s) % p == 0)
            """, ["abcabcabc 3 True\nabcab 3 False\naaaa 1 True", "abcabcabc 3 True\nabcab 5 False\naaaa 1 True",
                  "abcabcabc 3 True\nabcab 3 True\naaaa 1 True", "abcabcabc 6 True\nabcab 2 False\naaaa 3 True"], 0,
                "Smallest period = n − pi[n − 1]. 'abcab' has period 3 but 5 isn't a multiple of 3, so it isn't a whole repetition."),
        fill("Fill in the fallback so the prefix function is correct (prints [0, 1, 0, 1, 2, 2, 3, 0]).", """
            s = "aabaaabb"
            pi = [0] * len(s)
            for i in range(1, len(s)):
                k = pi[i - 1]
                while k and s[i] != s[k]:
                    ____
                if s[i] == s[k]:
                    k += 1
                pi[i] = k
            print(pi)
            """, ["k = pi[k - 1]", "k -= 1", "k = 0"], 0,
             "Fall back to the next-shorter border, which is `pi[k - 1]`. `k -= 1` tries prefixes that aren't borders; `k = 0` skips borders that would still match.", expect="[0, 1, 0, 1, 2, 2, 3, 0]"),
        concept("Which input makes naive substring search take about n·m comparisons?",
                ["text = 'aaaa…a', pattern = 'aa…ab'", "text and pattern of random letters", "pattern longer than the text", "pattern = 'b', text = 'aaaa…a'"], 0,
                "Every start matches m − 1 characters before failing on the 'b'."),
        predict("""
            string s = "irctc-booking";
            cout << s.find("tc") << " " << s.find("tc", 3) << " " << (s.find("xyz") == string::npos) << "\\n";
            """, ["3 3 1", "2 3 1", "3 4 1", "3 3 0"], 0,
                "'tc' first appears at index 3 (i-r-c-t-c), and a search starting at 3 finds the same one. `find` returns `npos` when the text is absent.", lang="cpp"),
        predict("""
            String s = "banana";
            System.out.println(s.indexOf("ana") + " " + s.indexOf("ana", 2) + " " + s.lastIndexOf("ana") + " " + s.indexOf("nab"));
            """, ["1 3 3 -1", "1 1 3 -1", "1 3 1 -1", "1 3 3 0"], 0,
                "Overlapping occurrences at 1 and 3; indexOf returns −1 when absent.", lang="java"),
        scenario("You must check whether two 10⁶-character documents share any common run of 50 characters. Which tool fits best?",
                 ["Rolling hash of every 50-character window of one in a set, then slide over the other and verify hits", "Run KMP for every window of the first document",
                  "Sort both documents", "Built-in find for each window: O(n²·50)"], 0,
                 "Rolling hashes compare all windows in O(n) expected time; KMP per window would be O(n²)."),
        concept("Why do contest solutions often pick a random base for polynomial hashing?",
                ["With fixed, known parameters, test-setters can craft inputs that collide", "Random bases make hashing faster",
                 "Fixed bases overflow", "It's required by the language"], 0,
                "Anti-hash tests target known parameters; a random base with a large prime modulus defeats them. Modulus 2⁶⁴ stays breakable whatever the base."),
        order("Put the lines of the prefix function in order (prints [0, 0, 1, 2]).", [
            "def prefix_function(s):",
            "    pi = [0] * len(s)",
            "    for i in range(1, len(s)):",
            "        k = pi[i - 1]",
            "        while k and s[i] != s[k]: k = pi[k - 1]",
            "        if s[i] == s[k]: k += 1",
            "        pi[i] = k",
            "    return pi",
            "print(prefix_function('abab'))",
        ], "Start from the previous border, fall back while the next character doesn't match, extend on a match, then store.", expect="[0, 0, 1, 2]"),
    ],
    hook=hook(
        "KMP is a smart musician who loses their place in a song. Instead of starting from the first bar, they jump back to the last chorus that matches what they just played, and carry on without rewinding the tape.",
        "On a mismatch, fall back to the longest border; never move the text pointer back.",
    ),
))

# ---------------------------------------------------------------- matrix problems
TOPICS.append(topic(
    "algo-arr-matrix", "Matrix problems", "interview", 2, 4, 22,
    covers=[
        "Searching a row- and column-sorted matrix (staircase from a corner)",
        "Binary search on a fully sorted matrix treated as one array",
        "Setting matrix zeroes in O(1) extra space with marker rows",
        "Game of Life in place by encoding old and new state together",
        "Island perimeter and counting in grids, with neighbour offsets",
        "Diagonal and anti-diagonal traversal (group by i − j or i + j)",
        "Flattening 2D indices to 1D and back",
    ],
    brief=md("""
        - **Rows and columns sorted:** start at the top-right. Too big → move left; too small → move down. O(m + n).
        - **Whole matrix sorted row after row:** binary search over `0..m·n − 1`, reading `m[mid // cols][mid % cols]`. O(log(m·n)).
        - **Set zeroes in O(1) space:** the first row and column become markers; two flags remember their own zeros; fill them last.
        - **Game of Life in place:** store the next state in a spare bit (`cell |= 2`), then shift every cell right by one.
        - **Island perimeter:** 4 per land cell minus 2 per shared edge. Walk neighbours with a direction list and a bounds check.
        - **Diagonals:** cells on one diagonal share `i − j`; on one anti-diagonal they share `i + j`.
        - **Flatten:** `idx = r * cols + c`; back: `r, c = divmod(idx, cols)`.
        - **Trap:** zeroing rows and columns while you're still scanning spreads zeros that weren't in the input.
    """),
    deep=md("""
        ### Staircase search
        Each row and each column is sorted. Start at the **top-right** corner: everything to its left is smaller and everything below is bigger. If the value is too big, the whole column below is too big as well, so step left; if too small, the whole row to the left is too small, so step down. Each step removes a row or a column: O(m + n).

        ```python
        def search(m, target):
            r, c = 0, len(m[0]) - 1
            while r < len(m) and c >= 0:
                if m[r][c] == target:
                    return r, c
                if m[r][c] > target:
                    c -= 1
                else:
                    r += 1
            return None
        ```

        ```cpp
        std::optional<std::pair<int, int>> search(const std::vector<std::vector<int>>& m, int target) {
            int r = 0, c = (int)m[0].size() - 1;
            while (r < (int)m.size() && c >= 0) {
                if (m[r][c] == target) return std::pair{r, c};
                if (m[r][c] > target) c--; else r++;
            }
            return std::nullopt;
        }
        ```

        ```java
        int[] search(int[][] m, int target) {
            int r = 0, c = m[0].length - 1;
            while (r < m.length && c >= 0) {
                if (m[r][c] == target) return new int[]{r, c};
                if (m[r][c] > target) c--; else r++;
            }
            return null;
        }
        ```

        The bottom-left corner works too. The top-left doesn't: both neighbours are bigger, so you can't decide.

        If the matrix is sorted as one long sequence (each row starts after the previous row ends), treat it as a 1D array of `m·n` items and binary search, converting indices with `divmod(mid, cols)`.

        ### Set matrix zeroes with O(1) extra space
        The obvious fix for "zero the row and column of every 0" uses two boolean arrays. To avoid them, let row 0 and column 0 **be** those arrays: for every zero at (i, j) with i, j ≥ 1, set `m[i][0] = m[0][j] = 0`. Before that, record in two flags whether row 0 and column 0 originally contained a zero. Then zero inner cells whose row or column marker is zero, and finally handle row 0 and column 0 from the flags. Order matters: filling the markers first would destroy the information.

        ### Game of Life in place
        Every cell's next state depends on its neighbours' **current** state, so overwriting as you go corrupts later cells. Keep both states in one integer: bit 0 is now, bit 1 is next. Count live neighbours with `cell & 1`, set `cell |= 2` when it should live next round, then do a second pass of `cell >>= 1`. The same trick (encode two states, or use values like 2 and −1 to mean "was alive, now dead") solves any "update a grid simultaneously in place" problem.

        ### Grid counting
        Land cells are 1, water 0. Each land cell adds 4 edges, and every pair of adjacent land cells hides 2 of them, so perimeter = `4·land − 2·shared`. Count shared edges by checking only up and left to avoid double counting. Keep neighbour logic in one place:

        ```python
        DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        def neighbours(r, c, R, C):
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < R and 0 <= nc < C:
                    yield nr, nc
        ```

        Counting islands themselves is a DFS or BFS on this grid, covered in the graphs stage.

        ### Diagonals
        All cells on one top-left-to-bottom-right diagonal share `i − j` (from −(cols − 1) to rows − 1). All cells on one anti-diagonal share `i + j` (0 to rows + cols − 2). Group by those keys to print diagonals, check "every diagonal is constant" (a Toeplitz check: `m[i][j] == m[i-1][j-1]`), or produce zigzag order by reversing every other anti-diagonal. In the N-Queens problem the same keys mark attacked diagonals in O(1).

        ### Flattening
        Row-major order puts (r, c) at `r·cols + c`. Going back is `divmod(idx, cols)`. Use it to store a grid in one array (faster in C++ and Java), to give union-find one id per cell, or to binary search a sorted matrix. Divide by **cols**, not rows: with a 3×5 grid, cell (2, 4) is index 14.

        Use it when: the input is a grid or a table, or a problem asks to update a 2D structure in place.
    """),
    interview=[
        card("Search a matrix whose rows and columns are each sorted.",
             "Start at the top-right corner. If the value is bigger than the target, move left; if smaller, move down. Each step discards a column or a row, so O(m + n), O(1) space.",
             twists=["Why can't you start at the top-left?",
                     "The matrix is instead sorted as one long list row after row. What's faster?"]),
        card("Set the whole row and column to zero for every 0 in the matrix, using O(1) extra space.",
             "Use the first row and first column as markers for which columns and rows to zero, with two flags saying whether the first row and column themselves contained a zero. Fill the inner cells first, then the first row and column.",
             twists=["What goes wrong if you zero rows and columns as soon as you find each 0?"], trap=True),
        card("Update Conway's Game of Life in place.",
             "Every cell's next state needs its neighbours' current states, so store the next state in a second bit: count neighbours with `cell & 1`, set `cell |= 2` for cells that live, then shift every cell right by one.",
             twists=["The board is infinite and sparse. How do you represent it now?"]),
        card("How do you convert between (row, col) and a single index?",
             "`idx = row * cols + col`, and back with `row = idx // cols`, `col = idx % cols`. Always divide by the number of columns.",
             twists=["In a 3×5 grid, which cell is index 14? Which wrong answer do you get dividing by rows?"], trap=True),
        card("How do you tell which diagonal a cell is on?",
             "Cells on the same main-direction diagonal share `i − j`; cells on the same anti-diagonal share `i + j`. Use those as keys to group or mark diagonals in O(1).",
             twists=["How does this make N-Queens attack checks O(1)?"]),
    ],
    checks=[
        predict("""
            def search(m, t):
                r, c = 0, len(m[0]) - 1
                while r < len(m) and c >= 0:
                    if m[r][c] == t:
                        return r, c
                    if m[r][c] > t:
                        c -= 1
                    else:
                        r += 1
                return None

            M = [[2, 6, 9, 14], [3, 8, 12, 20], [7, 10, 15, 25], [11, 13, 18, 30]]
            print(search(M, 15), search(M, 16), search(M, 11))
            """, ["(2, 2) None (3, 0)", "(2, 2) (3, 2) (3, 0)", "(2, 2) None None", "None None (3, 0)"], 0,
                "From 14 at the top-right: 15 is bigger, so go down to 20, left to 12, down to 15. 16 isn't there."),
        predict("""
            def find(m, t):
                R, C = len(m), len(m[0])
                lo, hi = 0, R * C - 1
                while lo <= hi:
                    mid = (lo + hi) // 2
                    v = m[mid // C][mid % C]
                    if v == t:
                        return divmod(mid, C)
                    if v < t:
                        lo = mid + 1
                    else:
                        hi = mid - 1
                return None

            print(find([[2, 5, 9], [12, 15, 21], [30, 33, 40]], 21), find([[2, 5, 9], [12, 15, 21]], 10))
            """, ["(1, 2) None", "(2, 1) None", "(1, 2) (1, 0)", "5 None"], 0,
                "Index 5 in a 3-column grid is row 5 // 3 = 1, column 5 % 3 = 2."),
        review("An AI wrote 'set matrix zeroes'. What does it do wrong?", """
            def set_zeroes(m):
                for i in range(len(m)):
                    for j in range(len(m[0])):
                        if m[i][j] == 0:
                            for k in range(len(m[0])):
                                m[i][k] = 0
                            for k in range(len(m)):
                                m[k][j] = 0
                return m
            """, ["Zeros it writes are later found by the scan and spread further: one 0 can wipe the whole matrix",
                  "It only zeroes rows, not columns", "It is O(1) space, which is not allowed", "Nothing is wrong"], 0,
             "On [[1,2,3],[4,0,6],[7,8,9]] it returns all zeros except m[0][0]. Mark first (markers or flags), then zero."),
        predict("""
            def set_zeroes(m):
                R, C = len(m), len(m[0])
                row0 = any(m[0][j] == 0 for j in range(C))
                col0 = any(m[i][0] == 0 for i in range(R))
                for i in range(1, R):
                    for j in range(1, C):
                        if m[i][j] == 0:
                            m[i][0] = m[0][j] = 0
                for i in range(1, R):
                    for j in range(1, C):
                        if m[i][0] == 0 or m[0][j] == 0:
                            m[i][j] = 0
                if row0:
                    for j in range(C): m[0][j] = 0
                if col0:
                    for i in range(R): m[i][0] = 0
                return m

            print(set_zeroes([[1, 2, 3], [4, 0, 6], [7, 8, 9]]), set_zeroes([[0, 1], [1, 1]]))
            """, ["[[1, 0, 3], [0, 0, 0], [7, 0, 9]] [[0, 0], [0, 1]]", "[[0, 0, 0], [0, 0, 0], [0, 0, 0]] [[0, 0], [0, 1]]",
                  "[[1, 0, 3], [0, 0, 0], [7, 0, 9]] [[0, 1], [1, 1]]", "[[1, 0, 3], [4, 0, 6], [7, 0, 9]] [[0, 0], [0, 1]]"], 0,
                "Only row 1 and column 1 are zeroed in the first; the flags handle the zero in the corner of the second."),
        predict("""
            def life(b):
                R, C = len(b), len(b[0])
                for i in range(R):
                    for j in range(C):
                        live = sum(b[x][y] & 1 for x in range(max(0, i - 1), min(R, i + 2))
                                   for y in range(max(0, j - 1), min(C, j + 2)) if (x, y) != (i, j))
                        if (b[i][j] & 1 and live in (2, 3)) or (not b[i][j] & 1 and live == 3):
                            b[i][j] |= 2
                for i in range(R):
                    for j in range(C):
                        b[i][j] >>= 1
                return b

            print(life([[0, 1, 0], [0, 1, 0], [0, 1, 0]]))
            """, ["[[0, 0, 0], [1, 1, 1], [0, 0, 0]]", "[[0, 1, 0], [0, 1, 0], [0, 1, 0]]", "[[0, 0, 0], [0, 1, 0], [0, 0, 0]]", "[[1, 1, 1], [1, 1, 1], [1, 1, 1]]"], 0,
                "A vertical line of three flips to horizontal (a 'blinker'). Bit 1 stores the next state until the shift."),
        predict("""
            def perimeter(g):
                p = 0
                for i in range(len(g)):
                    for j in range(len(g[0])):
                        if g[i][j]:
                            p += 4
                            if i and g[i - 1][j]: p -= 2
                            if j and g[i][j - 1]: p -= 2
                return p

            print(perimeter([[0, 1, 0], [1, 1, 1], [0, 1, 0]]), perimeter([[1, 1], [1, 1]]))
            """, ["12 8", "20 16", "12 16", "10 8"], 0,
                "A plus shape: 5 cells × 4 = 20, minus 2 for each of its 4 shared edges = 12. A 2×2 block: 16 − 8 = 8."),
        predict("""
            from collections import defaultdict
            m = [[1, 2, 3], [4, 5, 6], [7, 8, 9]]
            diag = defaultdict(list)
            anti = defaultdict(int)
            for i in range(3):
                for j in range(3):
                    diag[i - j].append(m[i][j])
                    anti[i + j] += m[i][j]
            print(diag[0], diag[-1], [anti[k] for k in range(5)])
            """, ["[1, 5, 9] [2, 6] [1, 6, 15, 14, 9]", "[1, 5, 9] [4, 8] [1, 6, 15, 14, 9]", "[3, 5, 7] [2, 6] [1, 6, 15, 14, 9]", "[1, 5, 9] [2, 6] [1, 5, 9, 5, 1]"], 0,
                "i − j = −1 holds for (0, 1) and (1, 2): values 2 and 6. Anti-diagonal sums run 1, 2+4, 3+5+7, 6+8, 9."),
        fill("Fill in the conversion from a flat index back to (row, col) in a 3×5 grid (prints `2 4`).", """
            rows, cols = 3, 5
            idx = 14
            r, c = ____
            print(r, c)
            """, ["divmod(idx, cols)", "divmod(idx, rows)", "(idx % cols, idx // cols)"], 0,
             "Row-major: divide by the number of columns. Dividing by rows gives (4, 2), which isn't even a valid row.", expect="2 4"),
        predict("""
            int[][] g = {{1, 2, 3}, {4, 5, 6}};
            int[][] t = new int[3][2];
            for (int i = 0; i < 2; i++)
                for (int j = 0; j < 3; j++)
                    t[j][i] = g[i][j];
            System.out.println(Arrays.deepToString(t));
            """, ["[[1, 4], [2, 5], [3, 6]]", "[[1, 2, 3], [4, 5, 6]]", "[[4, 1], [5, 2], [6, 3]]", "Error: ArrayIndexOutOfBoundsException"], 0,
                "A non-square transpose needs a new cols × rows array; only square matrices can be transposed in place.", lang="java"),
        scenario("A train-booking backend stores each coach's 18 rows × 4 seats as one flat array of 72 seats. A user taps row 11, seat 3 (both counted from 0). Which index do you update?",
                 ["11 × 4 + 3 = 47", "11 × 18 + 3 = 201", "3 × 18 + 11 = 65", "11 + 3 = 14"], 0,
                 "Row-major index is row × columns + column, and the number of columns (seats per row) is 4."),
        order("Put the lines in order: a neighbour helper that stays inside the grid (prints [(0, 1), (1, 0)]).", [
            "def neighbours(r, c, R, C):",
            "    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):",
            "        nr, nc = r + dr, c + dc",
            "        if 0 <= nr < R and 0 <= nc < C:",
            "            yield nr, nc",
            "print(sorted(neighbours(0, 0, 3, 3)))",
        ], "Try each direction, compute the new cell, and yield it only if it's in bounds. A corner cell has just two neighbours.", expect="[(0, 1), (1, 0)]"),
        concept("Why does the staircase search start at the top-right (or bottom-left) corner?",
                ["From there one direction only decreases and the other only increases, so each comparison rules out a row or column",
                 "It's closest to the middle value", "The top-right is always the maximum", "Any corner works equally well"], 0,
                "At the top-left both neighbours are larger, so a comparison can't tell you which way to go."),
    ],
    hook=hook(
        "Staircase search is finding a seat in a stadium where prices rise to the right and downward. Start at the top-right block: too expensive, step left; too cheap, step down. Every step rules out a whole row or column of seats.",
        "Corner start for sorted grids; mark first, change later; idx = r · cols + c.",
    ),
))

# ---------------------------------------------------------------- cyclic sort
TOPICS.append(topic(
    "algo-arr-cyclic", "Cyclic sort and index-as-hash tricks", "interview", 2, 4, 22,
    covers=[
        "Placing each value at its own index (cyclic sort) in O(n)",
        "Missing number and first missing positive",
        "Finding the duplicate without changing the array (Floyd on indices)",
        "Marking seen values by negating the slot they point to",
        "Sum and XOR formulas, and their overflow",
        "When modifying the input is allowed, and how to restore it",
    ],
    brief=md("""
        - When values lie in **1..n** (or 0..n), the array can be its own hash table: value v belongs at index v − 1.
        - **Cyclic sort:** swap `a[i]` to its home until it's there or the home already holds that value. Each swap fixes one value for good: O(n), O(1).
        - **First missing positive:** cyclic sort ignoring values outside 1..n; the first index i with `a[i] != i + 1` gives i + 1, else n + 1.
        - **Duplicate in n + 1 values from 1..n, read-only:** follow `i → a[i]` like a linked list; Floyd's cycle start is the duplicate.
        - **Negation marking:** for each x, flip `a[abs(x) - 1]` negative; finding it already negative means x is a repeat.
        - **Missing number in 0..n:** `n(n+1)/2 − sum` (64-bit in C++/Java) or XOR of all indices and values.
        - **Trap:** `while a[i] != i + 1: swap` loops forever when a duplicate sits at the other slot. Compare with the target slot's value instead.
    """),
    deep=md("""
        ### The array as a hash table
        A hash map from value to "seen" costs O(n) memory. If the values are exactly the range of indices, the slot `v − 1` can carry that information instead: either by **moving** v there (cyclic sort) or by **marking** that slot (negation). Both need you to ask first: "may I modify the input?"

        ### Cyclic sort
        ```python
        def cyclic_sort(a):                 # values in 1..n
            i = 0
            while i < len(a):
                j = a[i] - 1                # home of a[i]
                if a[i] != a[j]:
                    a[i], a[j] = a[j], a[i]
                else:
                    i += 1
            return a
        ```

        Why O(n) with a nested-looking loop: every swap puts at least one value at its home, where it never moves again, so there are at most n swaps plus n increments. Comparing `a[i] != a[j]` (not `a[i] != i + 1`) is what stops duplicates from swapping forever.

        After sorting, scan: every index i with `a[i] != i + 1` is a missing value i + 1, and `a[i]` there is a duplicate. That one scan answers "find all missing", "find all duplicates" and "find the corrupt pair".

        ### First missing positive
        The answer is always in 1..n + 1. Run cyclic sort but only move values in 1..n; zeros, negatives and big values stay where they land. Then the first index whose value isn't i + 1 gives the answer. O(n) time, O(1) space, which is why interviewers love it: a hash set is the obvious idea and uses O(n).

        ### The duplicate, without touching the array
        n + 1 values from 1..n, so at least one repeats (pigeonhole). If you may not modify the array and must use O(1) space, read it as a function `i → a[i]`. Starting from index 0 (which no value points to), following the arrows must enter a cycle, and the cycle's entrance is a value that two indices point to: the duplicate. Floyd's tortoise and hare finds it:

        ```python
        def find_duplicate(a):
            slow = fast = a[0]
            while True:
                slow, fast = a[slow], a[a[fast]]
                if slow == fast:
                    break
            slow = a[0]                     # restart one pointer
            while slow != fast:
                slow, fast = a[slow], a[fast]
            return slow
        ```

        ```cpp
        int findDuplicate(const std::vector<int>& a) {
            int slow = a[0], fast = a[0];
            do { slow = a[slow]; fast = a[a[fast]]; } while (slow != fast);
            slow = a[0];
            while (slow != fast) { slow = a[slow]; fast = a[fast]; }
            return slow;
        }
        ```

        ```java
        int findDuplicate(int[] a) {
            int slow = a[0], fast = a[0];
            do { slow = a[slow]; fast = a[a[fast]]; } while (slow != fast);
            slow = a[0];
            while (slow != fast) { slow = a[slow]; fast = a[fast]; }
            return slow;
        }
        ```

        O(n) time, O(1) space, read-only. A simpler O(n log n) alternative: binary search on the value, counting how many elements are ≤ mid.

        ### Negation marking
        For each x, look at slot `abs(x) − 1`. If it's already negative, x has been seen before; otherwise make it negative. At the end, indices that stayed positive are missing values. Use `abs` everywhere, because earlier steps may have flipped the very element you're reading. Restore the array afterwards (`a[i] = abs(a[i])`) if the caller expects it unchanged. Negation needs values ≥ 1; zero can't carry a sign.

        ### Formulas
        For "0..n with one missing", the missing value is `n(n + 1)/2 − sum(a)`. In C++ and Java the product n(n + 1) overflows a 32-bit int once n passes about 46,000 (it's computed before the division), so use 64-bit. XOR avoids overflow entirely: XOR every index 0..n with every value, and pairs cancel (`x ^ x = 0`), leaving the missing number. With one missing and one duplicated value, sum and sum of squares give two equations; XOR plus a split by the lowest set bit also works.

        ### Ask before you mutate
        | allowed to modify? | need O(1) space? | use |
        |---|---|---|
        | yes | yes | cyclic sort or negation (restore after) |
        | no | yes | Floyd, formulas, binary search on value |
        | either | no | a hash set: simplest, O(n) memory |

        Use it when: the values are bounded by the array length (1..n, 0..n, "n + 1 numbers in 1..n") and the problem asks for missing, duplicate or misplaced values in O(1) space.
    """),
    interview=[
        card("Find the smallest missing positive integer in O(n) time and O(1) extra space.",
             "The answer is in 1..n + 1. Cyclic-sort the values that fall in 1..n into slot v − 1, ignoring the rest, then return the first i + 1 where `a[i] != i + 1`, or n + 1 if none.",
             twists=["Why is the answer never larger than n + 1?",
                     "What would you do if you weren't allowed to modify the array?"]),
        card("An array of n + 1 integers holds values 1..n. Find the repeated value without modifying it, in O(1) space.",
             "Treat `i → a[i]` as a linked list starting at index 0. The duplicate is the entrance of the cycle; find it with Floyd's slow and fast pointers, then restart one pointer from the start and move both one step until they meet.",
             twists=["Why must you start from index 0 rather than any index?",
                     "Give an O(n log n), O(1)-space method that's easier to prove."]),
        card("Why is cyclic sort O(n) when it has a while loop that swaps?",
             "Each swap moves at least one value to its final slot, where it never moves again, so there are at most n swaps in total, plus at most n index advances.",
             twists=["What input makes `while a[i] != i + 1` loop forever?"], trap=True),
        card("Find the missing number in 0..n.",
             "XOR all indices 0..n with all values; matching pairs cancel and the missing number remains. Or subtract the sum from n(n + 1)/2, using 64-bit integers in C++ and Java.",
             twists=["Which method has an overflow risk, and at what n for a 32-bit int?"]),
        card("Find all numbers that appear twice, values in 1..n, O(1) extra space.",
             "For each x, look at index `abs(x) − 1`: if it is already negative, x is a repeat; otherwise negate it. Use `abs` when reading and restore the signs afterwards if needed.",
             twists=["Why does this break if the array may contain 0?"]),
    ],
    checks=[
        predict("""
            def cyclic_sort(a):
                i = 0
                while i < len(a):
                    j = a[i] - 1
                    if a[i] != a[j]:
                        a[i], a[j] = a[j], a[i]
                    else:
                        i += 1
                return a

            print(cyclic_sort([3, 1, 5, 4, 2]), cyclic_sort([4, 3, 2, 4, 1]))
            """, ["[1, 2, 3, 4, 5] [1, 2, 3, 4, 4]", "[1, 2, 3, 4, 5] [1, 2, 3, 4, 1]", "[1, 2, 3, 4, 5] [4, 3, 2, 4, 1]", "[1, 2, 3, 4, 5] [1, 2, 4, 4, 3]"], 0,
                "With a duplicate, the extra copy ends up in the slot of the missing value (5 is missing, so index 4 holds the second 4)."),
        predict("""
            def first_missing_positive(a):
                n = len(a)
                for i in range(n):
                    while 1 <= a[i] <= n and a[a[i] - 1] != a[i]:
                        j = a[i] - 1
                        a[i], a[j] = a[j], a[i]
                for i in range(n):
                    if a[i] != i + 1:
                        return i + 1
                return n + 1

            print(first_missing_positive([7, 2, -3, 1, 5]), first_missing_positive([1, 2, 3]), first_missing_positive([2, 2]))
            """, ["3 4 1", "3 4 3", "6 4 1", "3 3 1"], 0,
                "1 and 2 are present, so 3 is first missing. [1, 2, 3] is complete, so n + 1 = 4. [2, 2] lacks 1."),
        predict("""
            def find_duplicate(a):
                slow = fast = a[0]
                while True:
                    slow, fast = a[slow], a[a[fast]]
                    if slow == fast:
                        break
                slow = a[0]
                while slow != fast:
                    slow, fast = a[slow], a[fast]
                return slow

            print(find_duplicate([2, 5, 1, 3, 4, 2]), find_duplicate([1, 1]))
            """, ["2 1", "5 1", "2 0", "4 1"], 0,
                "Following 0 → 2 → 1 → 5 → 2 enters a cycle at 2, the value two indices point to."),
        review("An AI wrote cyclic sort for an attendance list (roll numbers 1..n, one may repeat). What happens?", """
            def place(a):
                for i in range(len(a)):
                    while a[i] != i + 1:
                        j = a[i] - 1
                        a[i], a[j] = a[j], a[i]
                return a
            """, ["With a repeated roll number it can swap the two equal values forever: an infinite loop", "It is O(n²) because of the while loop",
                  "It fails when the list is already sorted", "Nothing is wrong"], 0,
             "If a[i] is 4 and slot 3 already holds 4, the swap changes nothing and the loop never ends. Check `a[a[i] - 1] != a[i]` instead."),
        predict("""
            def missing(a):
                x = len(a)
                for i, v in enumerate(a):
                    x ^= i ^ v
                return x

            print(missing([3, 0, 1]), missing([4, 2, 0, 1]), missing([0]))
            """, ["2 3 1", "2 3 0", "1 3 1", "2 4 1"], 0,
                "Every index and value that appear in both cancel; what remains is the missing number."),
        predict("""
            def repeats(a):
                out = []
                for x in a:
                    i = abs(x) - 1
                    if a[i] < 0:
                        out.append(abs(x))
                    else:
                        a[i] = -a[i]
                return out

            print(repeats([5, 1, 4, 4, 2, 1]))
            """, ["[4, 1]", "[1, 4]", "[3, 6]", "[4, 1, 2]"], 0,
                "Repeats are reported in the order their second copy appears: the second 4 comes before the second 1."),
        fill("Fill in the formula for the missing number in 0..n (prints 6).", """
            a = [0, 1, 2, 3, 4, 5, 7, 8]
            n = len(a)
            print(____)
            """, ["n * (n + 1) // 2 - sum(a)", "n * (n - 1) // 2 - sum(a)", "sum(a) - n", "(n + 1) // 2"], 0,
             "There are n + 1 numbers in 0..n, adding up to n(n + 1)/2: 36 − 30 = 6.", expect="6"),
        predict("""
            vector<int> a{0, 1, 3, 4, 5, 6};
            long long n = a.size();
            long long total = n * (n + 1) / 2;
            for (int x : a) total -= x;
            cout << total << "\\n";
            """, ["2", "21", "19", "7"], 0, "0..6 sums to 21; the array sums to 19. Use `long long` so n(n + 1) can't overflow for large n.", lang="cpp"),
        predict("""
            int[] a = {3, 7, 1, 2, 8, -1};
            int n = a.length;
            for (int i = 0; i < n; i++)
                while (a[i] >= 1 && a[i] <= n && a[a[i] - 1] != a[i]) {
                    int j = a[i] - 1, t = a[i]; a[i] = a[j]; a[j] = t;
                }
            int ans = n + 1;
            for (int i = 0; i < n; i++) if (a[i] != i + 1) { ans = i + 1; break; }
            System.out.println(ans);
            """, ["4", "5", "6", "7"], 0, "1, 2 and 3 are present; 4 is the first gap. 7 and 8 are bigger than n = 6 and stay put.", lang="java"),
        concept("You may NOT modify the array and must use O(1) extra space. Which technique still finds a duplicate in 'n + 1 values from 1..n'?",
                ["Floyd's cycle detection on i → a[i]", "Negation marking", "Cyclic sort", "Sorting in place"], 0,
                "The other three all write to the array. Floyd only reads it."),
        scenario("A school stores roll numbers 1..40 of students present today in an array of 39 entries, and the device has almost no spare memory. One student is absent. How do you find who?",
                 ["XOR (or sum) all of 1..40 against the entries: O(n) time, O(1) space", "Build a set of present roll numbers", "Sort and binary search each roll number",
                  "Compare every pair of entries"], 0,
                 "Pairs cancel under XOR; only the missing roll number remains, with no extra memory."),
        order("Put the lines in order: XOR finds the missing number in 0..n (prints 3).", [
            "a = [0, 1, 2, 4, 5]",
            "x = len(a)",
            "for i, v in enumerate(a):",
            "    x ^= i ^ v",
            "print(x)",
        ], "Start with n (the one index that has no slot), XOR in every index and value, and the survivor is the missing number.", expect="3"),
    ],
    hook=hook(
        "Cyclic sort is a hostel where room numbers match student numbers. Walk the corridor; if the student in front of you belongs elsewhere, walk them to their own room and swap. Once everyone's home, the empty room tells you who never checked in.",
        "Values 1..n? The index is the hash: send each value home, or mark its home.",
    ),
))

# ---------------------------------------------------------------- Boyer-Moore voting
TOPICS.append(topic(
    "algo-arr-voting", "Majority element and Boyer-Moore voting", "interview", 2, 4, 18,
    covers=[
        "The Boyer-Moore voting algorithm and why the majority survives",
        "Majority element II (more than n/3) with two candidates",
        "Verifying the candidate with a second pass",
        "Counting with a hash map vs O(1) space",
        "Leaders in an array (scan from the right)",
        "Streaming counts: Misra-Gries heavy hitters and their limits",
    ],
    brief=md("""
        - **Majority** means more than n/2 copies. Boyer-Moore keeps one candidate and a counter: same value → +1, different → −1, counter at 0 → adopt the current value. O(n), O(1).
        - It works because every −1 cancels one majority vote against one other vote, and the majority has more votes than everyone else combined.
        - If a majority isn't guaranteed, **verify** the candidate with a second counting pass.
        - **More than n/3:** at most two such values exist. Keep two candidates and two counters; check matches **before** checking for an empty slot. Verify both.
        - A hash map count is simpler and also O(n), but uses O(n) memory.
        - **Leaders** (bigger than everything to their right): scan from the right, keeping the running maximum.
        - **Trap:** returning the candidate without verifying. On `[1, 2, 3]` the algorithm still returns 3.
    """),
    deep=md("""
        ### Why pairing off works
        Imagine each element as a vote. Remove pairs of **different** votes, one pair at a time. If some value has more than half the votes, it can't be paired away completely, because every pair removes at most one of its votes and there aren't enough other votes. Boyer-Moore does this pairing in one pass with one counter:

        ```python
        def majority(a):
            cand, count = None, 0
            for x in a:
                if count == 0:
                    cand = x
                count += 1 if x == cand else -1
            return cand if a.count(cand) > len(a) // 2 else None   # verify
        ```

        ```cpp
        std::optional<int> majority(const std::vector<int>& a) {
            int cand = 0, count = 0;
            for (int x : a) {
                if (count == 0) cand = x;
                count += (x == cand) ? 1 : -1;
            }
            if (std::count(a.begin(), a.end(), cand) * 2 > (long)a.size()) return cand;
            return std::nullopt;
        }
        ```

        ```java
        Integer majority(int[] a) {
            int cand = 0, count = 0;
            for (int x : a) {
                if (count == 0) cand = x;
                count += (x == cand) ? 1 : -1;
            }
            int c = 0;
            for (int x : a) if (x == cand) c++;
            return c * 2 > a.length ? cand : null;
        }
        ```

        The candidate is only guaranteed correct **if** a majority exists. Without that promise, `[1, 2, 3]` ends with candidate 3 and `[1, 1, 2, 2]` with 1, neither a majority. The verify pass costs O(n) and turns the answer into a proof. Interviewers listen for "is a majority guaranteed?"

        ### More than n/3
        At most two values can each have more than n/3 copies (three would need more than n elements). Generalise the pairing: keep two candidates and remove **triples** of distinct values.

        ```python
        def over_third(a):
            c1 = c2 = None
            n1 = n2 = 0
            for x in a:
                if x == c1:   n1 += 1
                elif x == c2: n2 += 1
                elif n1 == 0: c1, n1 = x, 1
                elif n2 == 0: c2, n2 = x, 1
                else:         n1 -= 1; n2 -= 1
            return [c for c in (c1, c2) if c is not None and a.count(c) > len(a) // 3]
        ```

        The order of the branches matters. If you test `n1 == 0` before `x == c2`, a value already held as the second candidate can be copied into the first slot, and both slots end up tracking the same value. Verification is mandatory here: candidates are only "possible" answers. For "more than n/k", keep k − 1 candidates.

        ### Map vs O(1) space
        `Counter(a).most_common(1)`, `unordered_map<int,int>` or `HashMap.merge(x, 1, Integer::sum)` all solve it in O(n) time with O(n) memory, and they answer "how many times?" too. Mention it first as the safe solution, then offer Boyer-Moore when the interviewer asks for O(1) space. Sorting and taking the middle element also works when a majority is guaranteed, in O(n log n).

        ### Leaders
        An element is a leader if it's strictly greater than everything to its right; the last element always is. Scanning left to right compares each element with its whole suffix, O(n²). Scanning right to left with a running maximum is O(n): an element is a leader exactly when it beats the maximum so far. The same suffix-maximum idea answers "next greater to the right exists?" and "best day to sell after day i".

        ### Streaming
        Boyer-Moore needs only one pass and one counter, so it suits a stream, but verification needs a second pass you may not get. **Misra-Gries** keeps k − 1 counters: a new value takes a free counter, otherwise every counter drops by one. Every value occurring more than n/k times survives, with counts underestimated by at most n/k. That's how "trending hashtags" style heavy-hitter systems bound memory; when approximate counts for **every** item are needed, a **count-min sketch** is the usual tool.

        Use it when: the question says "appears more than n/2 (or n/k) times", asks for O(1) extra space, or processes a stream too large to store.
    """),
    interview=[
        card("Find the element that appears more than n/2 times in O(1) extra space.",
             "Boyer-Moore voting: keep a candidate and a counter; adopt the current value when the counter is 0, add 1 on a match and subtract 1 otherwise. The majority can't be cancelled out because it outnumbers everything else combined. O(n) time, O(1) space.",
             twists=["The problem doesn't promise a majority exists. What must you add?",
                     "Explain in one sentence why the cancellation argument works."]),
        card("Find all elements that appear more than n/3 times.",
             "There can be at most two. Keep two candidates and counters: increment on a match, fill an empty slot, otherwise decrement both. Then verify each candidate with a second pass.",
             twists=["Why must the `x == c2` check come before the `n1 == 0` check?",
                     "Generalise to more than n/k times. How many counters, and what's the complexity?"], trap=True),
        card("Find all leaders: elements greater than every element to their right.",
             "Scan from the right with a running maximum; an element is a leader when it is greater than that maximum. Collect and reverse. O(n) time.",
             twists=["Should equal values count as leaders? Ask, and show how one comparison changes."]),
        card("Boyer-Moore returned 3 for [1, 2, 3]. Is it broken?",
             "No: the algorithm only guarantees the candidate is the majority when one exists. Without that promise you must count the candidate in a second pass and report 'no majority' if it doesn't exceed n/2.",
             twists=["Construct an input where the final counter is positive but there's still no majority."], trap=True),
        card("How would you find frequent items in a stream too large to store?",
             "Use Misra-Gries with k − 1 counters: every item with frequency above n/k is guaranteed to remain among the candidates, with counts off by at most n/k. Exact verification needs a second pass; otherwise report approximate counts.",
             twists=["What would a count-min sketch give you that Misra-Gries doesn't?"]),
    ],
    checks=[
        predict("""
            def candidate(a):
                cand, count = None, 0
                for x in a:
                    if count == 0:
                        cand = x
                    count += 1 if x == cand else -1
                return cand

            print(candidate([2, 7, 2, 2, 5, 2, 7]), candidate([1, 2, 3]), candidate([1, 1, 2, 2]))
            """, ["2 3 1", "2 None None", "2 1 1", "7 3 2"], 0,
                "2 is a real majority. For the other two the algorithm still returns a candidate, which is why you verify."),
        predict("""
            def majority(a):
                cand, count = None, 0
                for x in a:
                    if count == 0:
                        cand = x
                    count += 1 if x == cand else -1
                return cand if a.count(cand) > len(a) // 2 else None

            print(majority([1, 2, 3]), majority([9, 9, 4, 9]))
            """, ["None 9", "3 9", "None None", "1 9"], 0,
                "The second pass rejects 3 (one copy out of three). 9 appears three times out of four."),
        review("An AI wrote 'elements appearing more than n/3 times'. Which input does it get wrong?", """
            def over_third(a):
                c1 = c2 = None
                n1 = n2 = 0
                for x in a:
                    if n1 == 0:   c1, n1 = x, 1
                    elif n2 == 0: c2, n2 = x, 1
                    elif x == c1: n1 += 1
                    elif x == c2: n2 += 1
                    else:         n1 -= 1; n2 -= 1
                return [c for c in (c1, c2) if c is not None and a.count(c) > len(a) // 3]
            """, ["[1, 1, 2, 2, 2]: returns only [2], missing 1", "[5, 6, 7]: returns [5]", "[4, 4, 4, 1]: returns []", "Nothing is wrong"], 0,
             "Checking for an empty slot before checking matches lets one value occupy both slots, so another real answer is lost. Test `x == c1` and `x == c2` first."),
        predict("""
            def over_third(a):
                c1 = c2 = None
                n1 = n2 = 0
                for x in a:
                    if x == c1:   n1 += 1
                    elif x == c2: n2 += 1
                    elif n1 == 0: c1, n1 = x, 1
                    elif n2 == 0: c2, n2 = x, 1
                    else:         n1 -= 1; n2 -= 1
                return sorted(c for c in (c1, c2) if c is not None and a.count(c) > len(a) // 3)

            print(over_third([3, 1, 3, 2, 1, 3, 1]), over_third([5, 6, 7]), over_third([4, 4, 4, 1]))
            """, ["[1, 3] [] [4]", "[3] [] [4]", "[1, 3] [5, 6] [4]", "[1, 3] [] [1, 4]"], 0,
                "With n = 7, more than 2 copies are needed: 1 and 3 have three each. In [5, 6, 7] nothing repeats."),
        predict("""
            def leaders(a):
                out, best = [], float("-inf")
                for x in reversed(a):
                    if x > best:
                        out.append(x)
                        best = x
                return out[::-1]

            print(leaders([12, 4, 10, 6, 6, 2]), leaders([5, 5]))
            """, ["[12, 10, 6, 2] [5]", "[12, 10, 6, 6, 2] [5, 5]", "[2, 6, 10, 12] [5]", "[12, 10, 6, 2] [5, 5]"], 0,
                "Strictly greater than everything to the right: the first 6 ties with the later 6, so it isn't a leader."),
        fill("Fill in the counter update so the vote finds the majority (prints 3).", """
            a = [4, 3, 3, 2, 3, 1, 3]
            cand, count = None, 0
            for x in a:
                if count == 0:
                    cand = x
                count += ____
            print(cand)
            """, ["1 if x == cand else -1", "1", "-1"], 0,
             "A match adds a vote and a mismatch cancels one. Without the −1 the first value is never replaced.", expect="3"),
        predict("""
            vector<int> a{6, 1, 6, 6, 3, 6, 2, 6};
            int cand = 0, count = 0;
            for (int x : a) {
                if (count == 0) cand = x;
                count += (x == cand) ? 1 : -1;
            }
            cout << cand << " " << (std::count(a.begin(), a.end(), cand) * 2 > (long)a.size()) << "\\n";
            """, ["6 1", "6 0", "2 0", "1 1"], 0, "6 appears 5 times out of 8, so it survives and passes the check.", lang="cpp"),
        predict("""
            int[] votes = {2, 3, 2, 1, 2};
            Map<Integer, Integer> cnt = new HashMap<>();
            int best = -1, bestCount = 0;
            for (int v : votes) {
                int c = cnt.merge(v, 1, Integer::sum);
                if (c > bestCount) { best = v; bestCount = c; }
            }
            System.out.println(best + " " + bestCount + " " + (bestCount * 2 > votes.length));
            """, ["2 3 true", "2 3 false", "3 1 false", "1 1 false"], 0,
                "The map approach also gives the count: 2 has 3 of 5 votes, a majority. O(n) memory, though.", lang="java"),
        concept("Why can at most two values appear more than n/3 times?",
                ["Three such values would need more than n elements in total", "Because Boyer-Moore keeps two counters", "Because n/3 rounds down", "It's a convention, not a fact"], 0,
                "3 × (more than n/3) is more than n. The two counters follow from this, not the other way round."),
        scenario("A live cricket app wants the top trending hashtags from millions of tweets per minute but can keep only 100 counters in memory. What fits?",
                 ["Misra-Gries with 100 counters: any tag above n/101 of the traffic is guaranteed to stay", "Store every tag in a hash map", "Sort all tweets each minute",
                  "Plain Boyer-Moore with one counter"], 0,
                 "Misra-Gries bounds memory and keeps every heavy hitter, with counts underestimated by at most n/(k + 1) for k counters."),
        order("Put the lines in order: find leaders from the right (prints [9, 8, 3, 1]).", [
            "a = [9, 7, 8, 3, 1]",
            "out, best = [], float('-inf')",
            "for x in reversed(a):",
            "    if x > best:",
            "        out.append(x); best = x",
            "print(out[::-1])",
        ], "Walk from the right, keep the maximum so far, and reverse the collected leaders at the end.", expect="[9, 8, 3, 1]"),
    ],
    hook=hook(
        "Boyer-Moore is a noisy hostel election: every time two students who support different candidates meet, they both walk out. If one candidate truly has more than half the hostel, their supporters are the ones still standing at the end.",
        "Cancel different pairs, keep the survivor, then count it to be sure.",
    ),
))

# ---------------------------------------------------------------- advanced strings
TOPICS.append(topic(
    "algo-str-advanced", "Advanced strings: Manacher and suffix structures", "mastery", 1, 5, 35,
    covers=[
        "Longest palindromic substring in O(n) with Manacher's algorithm",
        "Suffix arrays at a glance: what they are and how they're built",
        "Longest repeated substring from adjacent suffixes (LCP)",
        "Counting distinct substrings with the LCP array",
        "Lexicographically minimum rotation in O(n)",
        "When interviews expect these (rarely, but at the top end)",
        "Simpler O(n²) or O(n log n) alternatives to say first",
    ],
    brief=md("""
        - **Manacher:** insert separators (`#a#b#a#`) so every palindrome has odd length, then reuse the mirror of each centre inside the rightmost palindrome found so far. O(n), because the right edge only moves right.
        - **Suffix array:** the starting indices of all suffixes in sorted order. Built in O(n log n) (prefix doubling) or O(n log² n) with simple sorts; Kasai builds the **LCP** array (common prefix of neighbours) in O(n).
        - **Longest repeated substring** = the largest LCP between adjacent suffixes.
        - **Distinct substrings** = n(n + 1)/2 − sum of LCP.
        - **Minimum rotation:** a two-pointer scan over `s + s` (or Booth's algorithm) in O(n).
        - Asked mainly in quant, HFT and top-tier rounds, or as follow-ups. Always state the simpler method first: expand-around-centre O(n²), binary search + rolling hash O(n log n).
        - **Trap:** sorting suffix slices in Python builds O(n²) characters of keys before sorting even starts.
    """),
    deep=md("""
        ### Manacher's algorithm
        Expanding around every centre is O(n²) because each expansion starts from scratch. Manacher reuses work. First transform `s` so every palindrome has odd length: `"abba"` becomes `"^#a#b#b#a#$"` (the `^` and `$` sentinels stop expansions without bounds checks). `p[i]` is the palindrome radius around position i of the transformed string, which equals the palindrome's length in the original.

        Keep the palindrome that reaches furthest right, centred at `c` with right edge `r`. For a new position `i < r`, its mirror `2c − i` lies inside that palindrome, and inside it the text is symmetric, so `p[i]` is at least `min(r − i, p[mirror])`. Start from that and only expand beyond `r`.

        ```python
        def manacher(s):
            t = "^#" + "#".join(s) + "#$"
            p = [0] * len(t)
            c = r = 0
            for i in range(1, len(t) - 1):
                if i < r:
                    p[i] = min(r - i, p[2 * c - i])
                while t[i + p[i] + 1] == t[i - p[i] - 1]:
                    p[i] += 1
                if i + p[i] > r:
                    c, r = i, i + p[i]
            k = max(range(len(t)), key=p.__getitem__)
            start = (k - p[k]) // 2
            return s[start:start + p[k]]
        ```

        ```cpp
        std::string manacher(const std::string& s) {
            std::string t = "^#";
            for (char ch : s) { t += ch; t += '#'; }
            t += '$';
            std::vector<int> p(t.size(), 0);
            int c = 0, r = 0, best = 0, center = 0;
            for (int i = 1; i + 1 < (int)t.size(); i++) {
                if (i < r) p[i] = std::min(r - i, p[2 * c - i]);
                while (t[i + p[i] + 1] == t[i - p[i] - 1]) p[i]++;
                if (i + p[i] > r) { c = i; r = i + p[i]; }
                if (p[i] > best) { best = p[i]; center = i; }
            }
            return s.substr((center - best) / 2, best);
        }
        ```

        ```java
        String manacher(String s) {
            StringBuilder sb = new StringBuilder("^#");
            for (char ch : s.toCharArray()) sb.append(ch).append('#');
            String t = sb.append('$').toString();
            int[] p = new int[t.length()];
            int c = 0, r = 0, best = 0, center = 0;
            for (int i = 1; i + 1 < t.length(); i++) {
                if (i < r) p[i] = Math.min(r - i, p[2 * c - i]);
                while (t.charAt(i + p[i] + 1) == t.charAt(i - p[i] - 1)) p[i]++;
                if (i + p[i] > r) { c = i; r = i + p[i]; }
                if (p[i] > best) { best = p[i]; center = i; }
            }
            return s.substring((center - best) / 2, (center - best) / 2 + best);
        }
        ```

        Every successful expansion pushes `r` right, and `r` never moves left, so total expansions are O(n). The sentinels must be characters that never appear in the input.

        ### Suffix arrays at a glance
        List every suffix of `"papaya"`, sort them, and record where each starts: `a`(5), `aya`(3), `apaya`(1), `papaya`(0), `paya`(2), `ya`(4), so SA = `[5, 1, 3, 0, 2, 4]`. Building it:

        - **Naive:** sort the suffixes directly. Each comparison can cost O(n), so O(n² log n), fine for n ≤ a few thousand.
        - **Prefix doubling:** sort by the first 1, 2, 4, 8, … characters, using the previous round's ranks as keys. O(n log² n) with a normal sort, O(n log n) with radix sort.
        - **SA-IS / DC3:** linear time, used in libraries and bioinformatics tools, rarely written by hand.

        The **LCP array** stores the longest common prefix of each pair of adjacent suffixes in SA order; Kasai's algorithm computes it in O(n) using the fact that the LCP drops by at most one when you move from suffix i to suffix i + 1.

        ### What suffix arrays answer
        - **Longest repeated substring:** any substring that occurs twice is a common prefix of two suffixes, and the longest such prefix appears between **adjacent** suffixes in sorted order. Answer: max of the LCP array. For `"papaya"` that's `"pa"`.
        - **Distinct substrings:** every substring is a prefix of some suffix; adjacent suffixes share `lcp` prefixes already counted, so the count is n(n + 1)/2 − ΣLCP.
        - **Pattern search:** binary search the pattern over SA in O(m log n), after one O(n log n) build, for many queries on one text.

        Suffix automata and suffix trees answer the same questions with different trade-offs; know that they exist.

        ### Minimum rotation
        The smallest rotation of `"dcab"` is `"abdc"`. Brute force builds all n rotations and takes the minimum: O(n²). The linear method compares two candidate starts `i` and `j` on `s + s`, extending a matched length `k`. When `s2[i + k] > s2[j + k]`, no start from i to i + k can be minimal, so `i` jumps to `i + k + 1` (and symmetrically for j). Each jump discards at least k + 1 starts, giving O(n). It's used for canonical forms: two necklaces or circular strings are equal iff their minimum rotations are equal.

        ### What to say in an interview
        These come up mainly at quant firms, HFT shops and senior rounds at top companies, usually as "can you do better?" after the simple version. A strong answer:

        1. Give the simple method with its cost: expand-around-centre O(n²) for palindromes; binary search on length + rolling hash, O(n log n) expected, for the longest repeated substring; compare all rotations O(n²) for minimum rotation.
        2. Name the optimal structure and its complexity, and sketch why it works.
        3. Write it fully only if asked. A correct O(n log n) beats a buggy O(n).

        Use it when: n is around 10⁶ and quadratic methods are ruled out, or the question involves many substring queries on one fixed text.
    """),
    interview=[
        card("How does Manacher's algorithm find the longest palindromic substring in O(n)?",
             "Transform the string with separators so all palindromes are odd, then sweep keeping the rightmost palindrome [c, r]. Each new centre starts from its mirror's radius (capped at r − i) and only expands beyond r. Since r only moves right, total work is linear.",
             twists=["Why are the `#` separators needed?",
                     "What would go wrong if a sentinel character also appeared in the input?"]),
        card("What is a suffix array and what is the LCP array?",
             "The suffix array lists the starting positions of all suffixes in sorted order; the LCP array gives the longest common prefix of each adjacent pair. With both, many substring questions become scans or binary searches.",
             twists=["Build the suffix array of 'cocoa' by hand.",
                     "Why does the longest repeated substring always appear between adjacent suffixes?"]),
        card("Find the longest substring that occurs at least twice.",
             "Say the O(n log n) idea first: binary search on the length L, and check with a rolling hash whether any length-L window repeats. Optimal: build a suffix array and LCP array; the answer is the maximum LCP.",
             twists=["Why is the binary search on length valid? What property is monotonic?"], trap=True),
        card("Find the lexicographically smallest rotation of a string.",
             "Simple: compare all n rotations, O(n²). Linear: two candidate starts i and j on s + s with a match length k; on a mismatch, advance the larger side past the compared block. Booth's algorithm is another O(n) method.",
             twists=["How do you use this to check whether two circular strings are the same?"]),
        card("Count the distinct substrings of a string.",
             "n(n + 1)/2 total substrings, minus the sum of the LCP array, since each adjacent pair of sorted suffixes shares that many already-counted prefixes. A set of all substrings works for small n but costs O(n²) entries of up to n characters each.",
             twists=["What is the count for 'aaa' and why?"]),
    ],
    checks=[
        predict("""
            def manacher(s):
                t = "^#" + "#".join(s) + "#$"
                p = [0] * len(t)
                c = r = 0
                for i in range(1, len(t) - 1):
                    if i < r:
                        p[i] = min(r - i, p[2 * c - i])
                    while t[i + p[i] + 1] == t[i - p[i] - 1]:
                        p[i] += 1
                    if i + p[i] > r:
                        c, r = i, i + p[i]
                k = max(range(len(t)), key=p.__getitem__)
                start = (k - p[k]) // 2
                return s[start:start + p[k]]

            print(manacher("abbaxyz"), manacher("racecars"))
            """, ["abba racecar", "bb racecar", "abba cec", "a r"], 0,
                "The even palindrome 'abba' is found because of the separators; 'racecar' is odd."),
        predict("""
            def suffix_array(s):
                return sorted(range(len(s)), key=lambda i: s[i:])

            print(suffix_array("cocoa"), suffix_array("papaya"))
            """, ["[4, 2, 0, 3, 1] [5, 1, 3, 0, 2, 4]", "[0, 1, 2, 3, 4] [0, 1, 2, 3, 4, 5]", "[4, 0, 2, 1, 3] [5, 3, 1, 0, 2, 4]", "[1, 3, 0, 2, 4] [4, 2, 0, 3, 1, 5]"], 0,
                "'cocoa' sorted: a(4), coa(2), cocoa(0), oa(3), ocoa(1)."),
        predict("""
            def lrs(s):
                sa = sorted(range(len(s)), key=lambda i: s[i:])
                best = ""
                for x, y in zip(sa, sa[1:]):
                    k = 0
                    while x + k < len(s) and y + k < len(s) and s[x + k] == s[y + k]:
                        k += 1
                    if k > len(best):
                        best = s[x:x + k]
                return best

            print(lrs("papaya"), lrs("banana"), repr(lrs("abc")))
            """, ["pa ana ''", "a an ''", "pa ana 'a'", "pap anana ''"], 0,
                "Repeats sit next to each other in sorted order. In 'banana' the suffixes 'ana' and 'anana' share 'ana'."),
        predict("""
            def min_rotation(s):
                n, s2 = len(s), s + s
                i, j, k = 0, 1, 0
                while i < n and j < n and k < n:
                    a, b = s2[i + k], s2[j + k]
                    if a == b:
                        k += 1
                        continue
                    if a > b:
                        i += k + 1
                    else:
                        j += k + 1
                    if i == j:
                        j += 1
                    k = 0
                return min(i, j)

            i = min_rotation("dcab")
            print(i, "dcab"[i:] + "dcab"[:i])
            """, ["2 abdc", "3 bdca", "0 dcab", "2 bdca"], 0,
                "Rotations: dcab, cabd, abdc, bdca. The smallest starts at index 2."),
        review("An AI built a suffix array in Python for a 10⁵-character DNA string. What's the problem?", """
            def suffix_array(s):
                return sorted(range(len(s)), key=lambda i: s[i:])
            """, ["The key function builds every suffix slice up front: about n²/2 = 5·10⁹ characters of memory",
                  "sorted() is O(n²) on integers", "It returns the suffixes instead of their indices", "Nothing is wrong"], 0,
             "Python computes all keys before sorting, and each slice copies its characters. Use prefix doubling with integer ranks for large n."),
        fill("Fill in the starting radius that lets Manacher reuse the mirror (prints 7).", """
            s = "racecarx"
            t = "^#" + "#".join(s) + "#$"
            p = [0] * len(t)
            c = r = 0
            for i in range(1, len(t) - 1):
                if i < r:
                    p[i] = ____
                while t[i + p[i] + 1] == t[i - p[i] - 1]:
                    p[i] += 1
                if i + p[i] > r:
                    c, r = i, i + p[i]
            print(max(p))
            """, ["min(r - i, p[2 * c - i])", "p[2 * c - i] + 1", "r + i"], 0,
             "The mirror's radius is only trustworthy up to the edge r. Uncapped or invented radii overshoot and break the result.", expect="7"),
        predict("""
            for (string s : {"aaa", "abab", "cocoa"}) {
                set<string> seen;
                for (size_t i = 0; i < s.size(); i++)
                    for (size_t len = 1; i + len <= s.size(); len++)
                        seen.insert(s.substr(i, len));
                cout << seen.size() << " ";
            }
            cout << "\\n";
            """, ["3 7 12", "6 10 15", "3 6 12", "1 7 12"], 0,
                "'aaa' has only a, aa, aaa. For 'abab': 10 substrings minus 3 repeats (a, b, ab) = 7.", lang="cpp"),
        predict("""
            String s = "ninja";
            String best = s;
            for (int i = 1; i < s.length(); i++) {
                String rot = s.substring(i) + s.substring(0, i);
                if (rot.compareTo(best) < 0) best = rot;
            }
            System.out.println(best);
            """, ["aninj", "ninja", "injan", "ajnin"], 0,
                "The brute-force O(n²) method: compare all rotations. 'aninj' starts with the smallest letter.", lang="java"),
        concept("Why is Manacher's algorithm O(n) despite the inner while loop?",
                ["Each successful expansion moves the right edge r forward, and r never moves back", "The while loop runs at most once per i",
                 "It uses hashing", "Because palindromes are short on average"], 0,
                "The same amortised argument as two pointers: total expansions are bounded by the final value of r, which is O(n)."),
        scenario("A quant firm's online test asks for the longest palindromic substring of a 10⁶-character string within 1 second in C++. Your expand-around-centre solution times out on 'aaaa…a'. What next?",
                 ["Switch to Manacher's algorithm: O(n) even on repetitive input", "Use a faster compiler flag", "Use recursion with memoisation on (i, j)",
                  "Sort the string first"], 0,
                 "All-equal input is the worst case for expansion, O(n²) ≈ 10¹². Manacher guarantees linear time."),
        order("Put the lines in order: count distinct substrings with sorted suffixes and LCP (prints 7).", [
            "def distinct(s):",
            "    sa, total = sorted(range(len(s)), key=lambda i: s[i:]), len(s) * (len(s) + 1) // 2",
            "    for x, y in zip(sa, sa[1:]):",
            "        k = 0",
            "        while x + k < len(s) and y + k < len(s) and s[x + k] == s[y + k]: k += 1",
            "        total -= k",
            "    return total",
            "print(distinct('abab'))",
        ], "Sort the suffixes, measure what each neighbour pair shares, and subtract it from n(n + 1)/2 = 10.", expect="7"),
        concept("Which statement about suffix arrays is NOT true?",
                ["They can only be built in O(n²)", "The longest repeated substring is the maximum adjacent LCP",
                 "A pattern can be found by binary search over them", "Kasai's algorithm builds the LCP array in O(n)"], 0,
                "Prefix doubling gives O(n log n) and SA-IS gives O(n). Only the naive method is quadratic or worse."),
    ],
    hook=hook(
        "Manacher is reading a palindrome like a mirror on a wall: once you know a long stretch is symmetric, the right half of it is a reflection of the left, so you copy what you already learned instead of measuring again.",
        "Say the simple method first, then: Manacher for palindromes, suffix array plus LCP for repeats.",
    ),
))


MEDIA = {
    "algo-arr-basics": [
        diagram(
            "Rotate right by k = 2 with three reversals",
            "Reverse the whole array, then the first k, then the rest. Every element moves a constant number of times and no extra array is needed.",
            [
                box("start", "1 2 3 4 5", 0, 0, "original", "name"),
                box("all", "5 4 3 2 1", 1, 0, "reverse all", "plain"),
                box("first", "4 5 | 3 2 1", 2, 0, "reverse first k", "plain"),
                box("rest", "4 5 | 1 2 3", 3, 0, "reverse the rest", "accent"),
                box("mod", "k %= n first", 1, 1, "k = 7 acts like k = 2", "muted"),
            ],
            [arrow("start", "all"), arrow("all", "first"), arrow("first", "rest"), arrow("mod", "all", "always", True)],
        ),
    ],
    "algo-arr-prefix": [
        diagram(
            "A prefix array answers any range sum in O(1)",
            "p has one extra leading 0. The sum of days l..r is p[r + 1] − p[l]. A difference array is the reverse idea: mark two edges per update, then take one prefix pass.",
            [
                box("a", "a: 120 40 0 300 60", 0, 0, "spend per day", "name"),
                box("p", "p: 0 120 160 160 460 520", 0, 1, "running totals", "object"),
                box("q", "days 1..3", 1, 1, "p[4] − p[1] = 340", "accent"),
                box("d", "d[l] += v, d[r+1] −= v", 0, 3, "range update in O(1)", "plain"),
                box("rebuild", "prefix pass over d", 1, 3, "final values in O(n)", "accent"),
            ],
            [arrow("a", "p", "one O(n) pass"), arrow("p", "q", "two lookups"), arrow("d", "rebuild")],
        ),
    ],
    "algo-arr-two-pointers": [
        diagram(
            "Dutch national flag: four regions, one pass",
            "Everything before low is 0, low..mid−1 is 1, after high is 2, and mid..high is still unknown. Look at a[mid] and grow the right region.",
            [
                box("zeros", "0 0", 0, 0, "a[:low]", "name"),
                box("ones", "1 1", 1, 0, "a[low:mid]", "plain"),
                box("unknown", "? ? ?", 2, 0, "a[mid..high]", "muted"),
                box("twos", "2 2", 3, 0, "a[high+1:]", "object"),
                box("is0", "a[mid] == 0", 1, 2, "swap low; low++, mid++", "accent"),
                box("is2", "a[mid] == 2", 3, 2, "swap high; only high--", "accent"),
            ],
            [arrow("unknown", "is0"), arrow("unknown", "is2"), arrow("is0", "zeros", "grows", True), arrow("is2", "twos", "grows", True)],
        ),
    ],
    "algo-arr-sliding-window": [
        diagram(
            "The variable-window loop",
            "right moves every step; left moves only while the window breaks the rule. Each pointer passes each element once, so the whole loop is O(n).",
            [
                box("add", "add a[right]", 0, 0, "right += 1 each step", "name"),
                box("check", "window invalid?", 1, 0, "e.g. a repeat inside", "plain"),
                box("shrink", "remove a[left]", 1, 1, "left += 1", "object"),
                box("update", "update the answer", 2, 0, "best = max(...)", "accent"),
            ],
            [arrow("add", "check"), arrow("check", "shrink", "yes"), arrow("shrink", "check", "re-check", True),
             arrow("check", "update", "no"), arrow("update", "add", "next right", True)],
        ),
    ],
    "algo-str-matching": [
        diagram(
            "KMP falls back to a border, not to the start",
            "For 'aabaaab' the prefix function is [0, 1, 0, 1, 2, 2, 3]. On a mismatch after matching k characters, continue from pi[k − 1]: the longest prefix that is also a suffix of what matched.",
            [
                box("matched", "matched k chars", 0, 0, "text pointer at j", "name"),
                box("mis", "mismatch at j", 1, 0, "pattern[k] != text[j]", "plain"),
                box("fall", "k = pi[k − 1]", 2, 0, "reuse the border", "accent"),
                box("zero", "k == 0", 2, 1, "move j forward", "muted"),
                box("go", "compare again", 3, 0, "j never moves back", "object"),
            ],
            [arrow("matched", "mis"), arrow("mis", "fall"), arrow("fall", "go"), arrow("fall", "zero", "no border left", True)],
        ),
    ],
    "algo-arr-matrix": [
        diagram(
            "Staircase search for 15",
            "Start at the top-right. Bigger than the target: step left. Smaller: step down. Each step discards a whole column or row, so at most m + n steps.",
            [
                box("s14", "14", 3, 0, "start: too small", "name"),
                box("s20", "20", 3, 1, "too big", "plain"),
                box("s12", "12", 2, 1, "too small", "plain"),
                box("s15", "15", 2, 2, "found at (2, 2)", "accent"),
            ],
            [arrow("s14", "s20", "down"), arrow("s20", "s12", "left"), arrow("s12", "s15", "down")],
        ),
    ],
    "algo-arr-cyclic": [
        diagram(
            "Floyd on [2, 5, 1, 3, 4, 2]: follow i → a[i]",
            "Index 0 has no value pointing to it, so start there. Two indices (0 and 5) point to 2, which makes 2 the entrance of the cycle: the duplicate.",
            [
                box("i0", "index 0", 0, 0, "a[0] = 2", "name"),
                box("i2", "index 2", 1, 0, "a[2] = 1", "accent"),
                box("i1", "index 1", 2, 0, "a[1] = 5", "plain"),
                box("i5", "index 5", 2, 1, "a[5] = 2", "plain"),
            ],
            [arrow("i0", "i2"), arrow("i2", "i1"), arrow("i1", "i5"), arrow("i5", "i2", "back to 2: duplicate", True)],
        ),
    ],
    "algo-str-advanced": [
        diagram(
            "Manacher reuses the mirror",
            "Inside the rightmost palindrome [c − p[c], r], position i mirrors 2c − i. Start p[i] at min(r − i, p[mirror]) and expand only past r.",
            [
                box("left", "left edge", 0, 0, "c − p[c]", "muted"),
                box("mirror", "mirror = 2c − i", 1, 0, "radius known", "object"),
                box("c", "centre c", 2, 0, "rightmost palindrome", "name"),
                box("i", "position i", 3, 0, "starts from mirror", "accent"),
                box("r", "right edge r", 4, 0, "only moves right", "plain"),
            ],
            [arrow("mirror", "i", "copy radius", True), arrow("c", "r"), arrow("i", "r", "expand past r")],
        ),
    ],
}

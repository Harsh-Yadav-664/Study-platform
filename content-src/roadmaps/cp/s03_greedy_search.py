from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 3,
    "id": "cp-gs",
    "title": "Greedy, sorting and search techniques",
    "goal": "Use greedy arguments, sorting, binary search and two pointers the contest way.",
}

TOPICS = [
    topic(
        "cp-gs-greedy", "Greedy with proofs", "interview", 3, 5, 32,
        covers=[
            "Exchange arguments: swap two adjacent choices and compare",
            "Sorting by a key or a ratio (compare by cross-multiplying)",
            "Greedy with a priority queue",
            "Scheduling with deadlines (unit jobs with profits, Moore-Hodgson)",
            "Counterexamples that kill a greedy idea",
            "Regret greedy: take now, keep a cheap way to undo",
        ],
        brief=md("""
            - A greedy is only as good as its proof. The usual one is the **exchange argument**: swap two adjacent items that break your order and show the cost doesn't get worse.
            - The swap gives the **sort key**: to minimise the sum of `w × finish time`, put i before j when `t_i·w_j < t_j·w_i`. Cross-multiply; don't divide doubles.
            - **Priority-queue greedy:** keep candidates in a heap and take the best each time (merge the two smallest piles).
            - **Deadlines:** sort by deadline, push each job, drop the worst when the kept set no longer fits.
            - Attack your idea with tiny cases or a stress test before coding it.
            - **Regret greedy:** take the best move now and push an "undo" option so a better later move can replace it.
            - **Trap:** a greedy that passes the samples but has no proof. Coins `{1, 3, 4}` for 6: greedy takes 4+1+1, the best is 3+3.
        """),
        deep=md("""
            ### The adjacent-swap argument
            Most contest greedies are "sort, then sweep". The hard part is the sort key, and the exchange argument finds it for you. Suppose items are processed in some order and two neighbours i, j are swapped. Everything before and after them is unchanged, so only their own contribution matters. Write the cost of "i then j" and "j then i", subtract, and you get the rule.

            Example: n orders at a print shop, order i takes `t_i` minutes and its customer is worth `w_i`. Minimise the sum of `w_i × C_i`, where `C_i` is the time order i finishes. Let T be the time before the pair. "i then j" costs `w_i(T + t_i) + w_j(T + t_i + t_j)`; "j then i" costs `w_j(T + t_j) + w_i(T + t_j + t_i)`. The difference is `w_j·t_i − w_i·t_j`, so i goes first exactly when `t_i·w_j < t_j·w_i` (Smith's rule).

            ```cpp
            struct Job { long long t, w; };
            sort(jobs.begin(), jobs.end(), [](const Job& a, const Job& b) {
                return a.t * b.w < b.t * a.w;          // cross-multiply: exact, no doubles
            });
            ```

            Two things to check in such a comparator: the products fit (`10⁹ × 10⁹` needs `__int128`), and the rule is a **strict weak ordering** (here it is, since it compares the ratios t/w). The classic "smallest concatenation" rule `a + b < b + a` for strings is also an exchange argument, and is transitive, which is not obvious; that's why it works with `sort`.

            ### Greedy with a priority queue
            When the best choice changes as you go, keep candidates in a heap.

            - **Merging piles** (Huffman): always merge the two smallest; total cost is minimal.
            - **Unit jobs with deadlines and profits:** each job takes one day and pays `p` if finished by day `d`. Sort by deadline. Push each profit into a min-heap; if the heap now has more jobs than the current deadline allows, pop the smallest profit. The heap ends as the best set.

            ```cpp
            sort(jobs.begin(), jobs.end());            // {deadline, profit}
            priority_queue<long long, vector<long long>, greater<>> kept;
            for (auto [d, p] : jobs) {
                kept.push(p);
                if ((int)kept.size() > d) kept.pop();  // drop the least profitable
            }
            ```

            - **Jobs with durations, maximise how many meet their deadline** (Moore-Hodgson): sort by deadline, keep a max-heap of durations and the running total; if the total passes the deadline, pop the longest job.

            ### Killing a wrong greedy
            Plausible greedies that fail: largest value first for knapsack, biggest coin first for arbitrary coins, shortest interval first for interval scheduling. Spend two minutes trying n = 2 and n = 3 by hand. If you can't break it and can't prove it, write the brute force from the implementation stage and stress test. An exchange argument that needs "and the rest stays the same" is the usual hole: check that the swap really leaves the rest unchanged.

            ### Regret greedy
            Some problems need a choice you might later want to change. Instead of DP, take the best choice now and push an item that represents undoing it.

            A trader at a mandi can buy or sell one sack per day at price `p` (or do nothing) and wants maximum profit. Keep a min-heap of prices you could have bought at:

            ```cpp
            long long profit = 0;
            priority_queue<long long, vector<long long>, greater<>> pq;
            for (long long p : prices) {
                if (!pq.empty() && pq.top() < p) {
                    profit += p - pq.top();
                    pq.pop();
                    pq.push(p);                        // regret token: "I could sell at p later instead"
                }
                pq.push(p);                            // p as a future buying price
            }
            // prices 1 3 2 5 -> profit 5
            ```

            Say you bought at 1 and sold at 3, and a later day pays 5. Popping the token 3 adds 5 − 3 = 2, which turns "buy 1, sell 3" into "buy 1, sell 5" without undoing anything by hand. Each step is O(log n), so the whole thing is O(n log n) where a DP over stock held would be far slower.

            Use it when: the problem asks for a best order or best subset and n is too large for DP; prove the rule with a swap, or stress test it before trusting it.
        """),
        interview=[
            card("How do you prove a sort-based greedy is optimal?",
                 "Use an exchange argument: take any optimal order, find two adjacent items in the wrong order by your key, swap them and show the cost doesn't increase. Repeating the swaps turns the optimal order into yours with no loss.",
                 twists=["Your swap argument assumes the rest of the sequence is unchanged. When does that assumption fail?",
                         "Prove that sorting by end time maximises the number of non-overlapping meetings."]),
            card("Why compare `a.t * b.w < b.t * a.w` instead of `a.t / a.w < b.t / b.w`?",
                 "Integer division truncates and doubles round, so equal or nearly equal ratios can compare wrongly and even break the strict weak ordering `sort` needs. Cross-multiplying is exact, as long as the products fit (use `__int128` beyond about 3·10⁹ per factor).",
                 twists=["What can happen to `std::sort` if your comparator isn't a strict weak ordering?"], trap=True),
            card("Unit-time jobs each have a deadline and a profit. How do you pick the most profitable set?",
                 "Sort by deadline, push each profit into a min-heap, and pop the smallest whenever the heap holds more jobs than the current deadline. O(n log n).",
                 twists=["Jobs now have different durations and you maximise the number on time. What changes?"]),
            card("Give a greedy that sounds right but fails, and how you'd catch it in a contest.",
                 "Largest-coin-first with coins {1, 3, 4} and amount 6 (4+1+1 instead of 3+3). Catch it by trying tiny cases or stress testing against a brute force before submitting.",
                 twists=["For which coin systems is largest-first always optimal?"]),
            card("What is regret greedy?",
                 "Make the best choice now, but also push an option that undoes it at a known cost, so a better later choice can replace it. The buy-and-sell-one-unit-per-day problem is the classic: a heap of prices with a re-pushed token per sale.",
                 twists=["Why does the trading solution push the selling price twice?"]),
        ],
        checks=[
            predict("""
                vector<pair<int,int>> m{{1, 4}, {3, 5}, {0, 6}, {5, 7}, {8, 9}, {5, 9}};
                sort(m.begin(), m.end(), [](auto& a, auto& b) { return a.second < b.second; });
                int cnt = 0, last = INT_MIN;
                for (auto [s, e] : m)
                    if (s >= last) { cnt++; last = e; }
                cout << cnt << "\\n";
                """, ["3", "2", "4", "6"], 0, "Sorted by end: [1,4), [5,7), [8,9) are taken; the rest overlap a taken one."),
            predict("""
                struct Job { long long t, w; };
                vector<Job> j{{3, 1}, {1, 2}, {2, 2}};
                sort(j.begin(), j.end(), [](const Job& a, const Job& b) { return a.t * b.w < b.t * a.w; });
                long long time = 0, cost = 0;
                for (auto& x : j) { time += x.t; cost += x.w * time; }
                cout << cost << "\\n";
                """, ["14", "16", "19", "12"], 0,
                    "The order is (1,2), (2,2), (3,1): finishes at 1, 3, 6, so cost is 2 + 6 + 6 = 14."),
            predict("""
                vector<pair<int,long long>> jobs{{2, 50}, {1, 10}, {2, 40}, {1, 70}, {3, 5}};
                sort(jobs.begin(), jobs.end());
                priority_queue<long long, vector<long long>, greater<>> kept;
                for (auto [d, p] : jobs) {
                    kept.push(p);
                    if ((int)kept.size() > d) kept.pop();
                }
                long long total = 0;
                while (!kept.empty()) { total += kept.top(); kept.pop(); }
                cout << total << "\\n";
                """, ["125", "165", "120", "175"], 0,
                    "Keep 70 by day 1, then 50 as the second job, then 5 on day 3: 70 + 50 + 5 = 125."),
            review("An AI wrote this to pay an amount with the fewest coins. It passes the samples. What's wrong?", """
                int fewest(vector<int> coins, int amount) {   // coins like {1, 3, 4}
                    sort(coins.rbegin(), coins.rend());
                    int used = 0;
                    for (int c : coins) { used += amount / c; amount %= c; }
                    return used;
                }
                """, ["Line 2-4: largest-first isn't optimal for every coin set; 6 with {1,3,4} gives 3, not 2",
                      "Line 2: it should sort ascending",
                      "Line 4: `amount %= c` loses money",
                      "Nothing is wrong"], 0,
                   "Largest-first works for canonical systems like Indian rupee notes, not for arbitrary coins. Use DP over amounts."),
            concept("In an exchange argument for a sort key, what do you compare?",
                    ["The cost of two adjacent items in both orders, with everything else fixed",
                     "The first and the last item of the whole order",
                     "Every pair of items, including non-adjacent ones, in one step",
                     "Your answer against the sample output"], 0,
                    "Only the swapped pair's contribution changes, so the difference gives the rule."),
            predict("""
                vector<long long> prices{1, 3, 2, 5};
                long long profit = 0;
                priority_queue<long long, vector<long long>, greater<>> pq;
                for (long long p : prices) {
                    if (!pq.empty() && pq.top() < p) { profit += p - pq.top(); pq.pop(); pq.push(p); }
                    pq.push(p);
                }
                cout << profit << "\\n";
                """, ["5", "4", "2", "3"], 0, "Buy at 1 sell at 3, buy at 2 sell at 5: the regret heap finds 2 + 3 = 5."),
            fill("Fill in the comparator so the strings join into the smallest number (prints 30334).", """
                vector<string> v{"34", "3", "30"};
                sort(v.begin(), v.end(), [](const string& a, const string& b) { return ____; });
                string s;
                for (auto& x : v) s += x;
                cout << s << "\\n";
                """, ["a + b < b + a", "a < b", "a + b > b + a", "a.size() < b.size()"], 0,
                 "Compare the two ways of joining a pair: `\"30\" + \"3\"` is smaller than `\"3\" + \"30\"`.", expect="30334"),
            order("Put the lines in order: merge piles of sizes 4, 3, 2, 6, always the two smallest, and print the total cost (prints 29).", [
                "priority_queue<long long, vector<long long>, greater<>> pq;",
                "for (long long x : {4, 3, 2, 6}) pq.push(x);",
                "long long cost = 0;",
                "while (pq.size() > 1) {",
                "    long long a = pq.top(); pq.pop(); long long b = pq.top(); pq.pop();",
                "    cost += a + b; pq.push(a + b);",
                "}",
                "cout << cost << \"\\n\";",
            ], "Fill the heap, then merge the two smallest until one pile is left: 5, then 9, then 15, total 29.", expect="29"),
            scenario("In a contest, your 'take the most valuable item first' idea for a weight-limited bag passes all samples. The problem has n ≤ 100 and weights ≤ 10⁵. What do you do?",
                     ["Look for a counterexample or stress test against a brute force; the limits allow a knapsack DP",
                      "Submit it: passing samples is enough",
                      "Sort by weight instead and submit",
                      "Add randomisation to the greedy"], 0,
                     "Value-first fails on value 10 weight 10 against two items of value 6 weight 5 with capacity 10. The limits point to DP."),
            concept("Jobs have durations and deadlines; you want the smallest possible maximum lateness. Which order is optimal?",
                    ["Earliest deadline first", "Shortest duration first", "Longest duration first", "Largest deadline minus duration first"], 0,
                    "Swapping an adjacent pair out of deadline order never lowers the maximum lateness, so sorting by deadline is optimal."),
            review("An AI wrote this to choose the most non-overlapping lectures `[s, e)`. What's wrong?", """
                sort(v.begin(), v.end());               // sorts by start, then end
                int cnt = 0, last = INT_MIN;
                for (auto [s, e] : v)
                    if (s >= last) { cnt++; last = e; }
                """, ["Line 1: it must sort by end time; a long early lecture blocks many short ones",
                      "Line 4: it should be `s > last`",
                      "Line 2: last should start at 0",
                      "Nothing is wrong"], 0,
                   "With [0,10), [1,2), [3,4), start order takes only [0,10). End order takes the two short ones."),
            concept("Which statement about the comparator `a + b < b + a` for strings is true?",
                    ["It's a valid strict weak ordering, so `sort` works and gives the smallest concatenation",
                     "It's not transitive, so `sort` may crash",
                     "It's the same as `a < b`",
                     "It only works when all strings have the same length"], 0,
                    "It compares the strings as repeating decimals, which is transitive. That is the non-obvious part of the proof."),
        ],
        hook=hook(
            "A greedy is a shopkeeper who never takes anything back from a customer. That only works if each sale is one you'd never regret. Regret greedy is a shopkeeper who hands out exchange coupons: you sell now, and the coupon lets a better deal replace it later.",
            "Find the sort key by swapping two neighbours; no proof, no greedy.",
        ),
    ),
    topic(
        "cp-gs-binary-search", "Binary search on the answer and parallel binary search", "interview", 3, 5, 32,
        covers=[
            "Monotonic predicates: false...false, true...true",
            "Binary search over answers in big ranges (up to 10¹⁸) without overflow",
            "Precision with doubles: a fixed number of iterations",
            "Parallel binary search at a glance",
            "Binary search on prefix structures (prefix sums, sparse tables, Fenwick descent)",
            "Off-by-one templates that don't break (first true, last true)",
            "Minimise the maximum and maximise the minimum",
        ],
        brief=md("""
            - Binary search needs a **monotonic predicate**: `ok(x)` is false, then true. Find the flip in O(log range) calls.
            - **On the answer:** "minimise the maximum" or "maximise the minimum" means: guess x, check it greedily, halve.
            - One template: keep `ok(lo)` false and `ok(hi)` true, loop `while (hi - lo > 1)`, `mid = lo + (hi - lo) / 2`. `hi` ends as the first true.
            - Ranges up to 10¹⁸ are fine in `long long`; inside `ok`, compare `mid <= x / mid`, not `mid * mid <= x`.
            - **Doubles:** run 100 iterations, not `while (hi - lo > eps)`.
            - **Prefix structures:** sorted prefix sums find "first index where the sum reaches k" in O(log n).
            - **Parallel binary search:** many queries, each searching over time; run all searches together, one replay per round.
            - **Trap:** `lo = mid` with `mid = (lo + hi) / 2` loops forever when `hi = lo + 1`.
        """),
        deep=md("""
            ### One template, no off-by-one
            Write the question as a predicate that flips once. Keep two sentinels: `lo` where `ok` is false and `hi` where it is true (they may be just outside the range, never evaluated). Then:

            ```cpp
            long long lo = L - 1, hi = R;       // ok(L - 1) treated as false, ok(R) as true
            while (hi - lo > 1) {
                long long mid = lo + (hi - lo) / 2;
                if (ok(mid)) hi = mid; else lo = mid;
            }
            // hi = first true, lo = last false
            ```

            `mid` is always strictly between `lo` and `hi`, so the gap shrinks every step and the loop ends. If no value in range is true, `hi` stays at its sentinel: decide up front whether `R` is guaranteed true or must be checked. `lo + (hi - lo) / 2` avoids overflow and also rounds down for negative ranges, where `(lo + hi) / 2` truncates toward zero.

            The STL has the same idea: `partition_point(first, last, pred)` returns the first element where `pred` is false, and `lower_bound`/`upper_bound` are special cases.

            ### Binary search on the answer
            Parcels with weights `4 8 3 7 5` go out in order over D = 3 days, and each day's van has the same capacity. What is the smallest capacity? If capacity c works, c + 1 works too, so `ok(c)` is monotonic. Check it greedily: fill the day until the next parcel doesn't fit.

            ```cpp
            auto days = [&](long long cap) {
                int d = 1; long long load = 0;
                for (long long w : a) {
                    if (load + w > cap) { d++; load = 0; }
                    load += w;
                }
                return d;
            };
            long long lo = *max_element(a.begin(), a.end()) - 1, hi = accumulate(a.begin(), a.end(), 0LL);
            while (hi - lo > 1) {
                long long mid = lo + (hi - lo) / 2;
                if (days(mid) <= D) hi = mid; else lo = mid;
            }
            // hi = 12
            ```

            Cost: O(n log(sum)). The same pattern covers "maximise the minimum gap when placing k charging stations" (ok = can place k with gap ≥ x), "minimum time for machines to make m items" (ok = sum of t / speed ≥ m) and "k-th smallest value of a function" (ok = at least k values ≤ x).

            ### Big ranges
            Answers up to 10¹⁸ need about 60 steps. The danger is overflow inside `ok`: with `mid` near 10¹⁸, `mid * mid` or `mid * count` overflows. Divide instead (`mid <= x / mid`), stop counting once the total passes the target, or use `__int128`. Set `hi` to a value that is truly feasible; a too-small `hi` silently returns `hi`.

            ### Doubles
            ```cpp
            double lo = 0, hi = 2;
            for (int it = 0; it < 100; it++) {
                double mid = (lo + hi) / 2;
                if (mid * mid * mid < 2) lo = mid; else hi = mid;
            }
            ```

            100 halvings shrink any range far below a double's precision. `while (hi - lo > 1e-9)` is risky: near 10⁹ neighbouring doubles are about 10⁻⁷ apart, so the gap never gets that small and the loop never ends. If the answer must be within 10⁻⁶ relative or absolute error, 100 iterations is plenty.

            ### Searching prefix structures
            With non-negative values, prefix sums are sorted, so `lower_bound(pre.begin(), pre.end(), k)` finds the first prefix reaching k. Some properties are monotonic as a window grows from a fixed start: gcd only drops, OR only gains bits, max only rises. With a sparse table answering range gcd or max in O(1), binary search the farthest end for each start in O(log n). On a Fenwick tree you can walk down the powers of two to find the k-th element in O(log n) instead of O(log² n) (Fenwick trees are in the next stage).

            ### Parallel binary search at a glance
            Suppose M road openings happen in order and Q queries ask "after which opening are cities u and v first connected?". One binary search per query would replay the openings O(log M) times each: O(Q · M log M). Instead keep every query's `[lo, hi]` and run the searches **together**. In each of the O(log M) rounds, bucket queries by their `mid`, replay the openings once from the start (with a DSU here), and when the replay reaches step `mid`, check each query in that bucket and move its `lo` or `hi`. Total: O((M + Q) log M) updates and checks. It works whenever the predicate for one query is "has the state after t steps reached my condition?" and the state can be rebuilt by replaying.

            Use it when: the problem says "minimum possible maximum", "smallest x such that", or gives a huge answer range; check that the predicate really flips only once.
        """),
        interview=[
            card("How do you recognise that a problem wants binary search on the answer?",
                 "The question asks for the smallest or largest value with some property (minimise the maximum, maximise the minimum, earliest time), and checking a single guessed value is easy and monotonic: if x works, every larger (or smaller) x works.",
                 twists=["Your check is monotonic except at a few values. What happens to binary search?",
                         "Give a problem where checking is easy but the predicate is not monotonic."]),
            card("What invariant makes your binary search loop correct?",
                 "`ok(lo)` is false and `ok(hi)` is true at every step, and `mid` is strictly between them. When `hi = lo + 1`, `hi` is the first true value.",
                 twists=["What does your template return if no value in the range is true?"]),
            card("Why can `while (lo < hi) { mid = (lo + hi) / 2; if (ok(mid)) hi = mid; else lo = mid; }` loop forever?",
                 "When `hi = lo + 1`, `mid` equals `lo`, and if `ok(mid)` is false, `lo = mid` changes nothing. Either use `lo = mid + 1` or the `hi - lo > 1` template.",
                 twists=["With negative values, why can `(lo + hi) / 2` be worse than `lo + (hi - lo) / 2`?"], trap=True),
            card("How many iterations does a binary search on doubles need?",
                 "Each step halves the range, so 100 iterations take any realistic range below double precision. A fixed count is safer than an epsilon loop, which may never end when the epsilon is smaller than the gap between neighbouring doubles.",
                 twists=["The range is [0, 10⁹] and you need 10⁻⁶ absolute error. What's the minimum number of steps?"]),
            card("What is parallel binary search?",
                 "When many queries each binary-search over the same sequence of updates, run all the searches at once: each round replays the updates once and checks every query at its current mid. Cost drops from O(Q · M log M) to O((Q + M) log M) update-and-check operations.",
                 twists=["Which property must each query's predicate have for this to work?"]),
        ],
        checks=[
            predict("""
                vector<long long> a{4, 8, 3, 7, 5};
                int D = 3;
                auto days = [&](long long cap) {
                    int d = 1; long long load = 0;
                    for (long long w : a) { if (load + w > cap) { d++; load = 0; } load += w; }
                    return d;
                };
                long long lo = 7, hi = 27;
                while (hi - lo > 1) {
                    long long mid = lo + (hi - lo) / 2;
                    if (days(mid) <= D) hi = mid; else lo = mid;
                }
                cout << hi << "\\n";
                """, ["12", "11", "15", "9"], 0, "Capacity 12 gives days [4 8] [3 7] [5]; 11 needs four days."),
            predict("""
                long long x = 1000000000000000000LL, lo = 0, hi = 2000000000LL;
                while (hi - lo > 1) {
                    long long mid = lo + (hi - lo) / 2;
                    if (mid <= x / mid) lo = mid; else hi = mid;
                }
                cout << lo << "\\n";
                """, ["1000000000", "999999999", "1000000001", "-1"], 0,
                    "`mid <= x / mid` tests `mid² <= x` without overflow; the last true is 10⁹."),
            predict("""
                double lo = 0, hi = 2;
                for (int it = 0; it < 100; it++) {
                    double mid = (lo + hi) / 2;
                    if (mid * mid * mid < 2) lo = mid; else hi = mid;
                }
                cout << fixed << setprecision(6) << lo << "\\n";
                """, ["1.259921", "1.414214", "1.259920", "2.000000"], 0, "100 halvings find the cube root of 2 far beyond six decimals."),
            review("An AI wrote this to find the largest x with ok(x) true. It hangs on some tests. Why?", """
                long long lo = 0, hi = 1000000000;
                while (lo < hi) {
                    long long mid = (lo + hi) / 2;
                    if (ok(mid)) lo = mid;
                    else hi = mid - 1;
                }
                """, ["Line 3: when hi = lo + 1, mid = lo and `lo = mid` never moves; use `(lo + hi + 1) / 2`",
                      "Line 1: hi should be 10⁹ + 7",
                      "Line 5: should be `hi = mid`",
                      "Nothing is wrong"], 0,
                   "For a last-true search, round mid up so `lo = mid` always makes progress."),
            review("An AI binary-searches a real answer that can be as large as 10⁹. It sometimes times out. Why?", """
                double lo = 0, hi = 1e9;
                while (hi - lo > 1e-9) {
                    double mid = (lo + hi) / 2;
                    if (check(mid)) hi = mid; else lo = mid;
                }
                """, ["Line 2: near 10⁹ doubles are ~10⁻⁷ apart, so the gap may never drop below 1e-9; loop a fixed 100 times",
                      "Line 3: mid should be an int",
                      "Line 1: hi must be 1e18",
                      "Nothing is wrong"], 0,
                   "Once lo and hi are neighbouring doubles, mid equals one of them and nothing changes."),
            concept("Which predicate can you binary search over x?",
                    ["'Can all parcels ship in D days with van capacity x?'",
                     "'Is x a prime number?'",
                     "'Is f(x) = sin(x) positive?'",
                     "'Does x appear in this unsorted array?'"], 0,
                    "Only the first flips exactly once: a larger capacity never needs more days."),
            fill("Fill in the condition so this finds the integer square root of 49 (prints 7).", """
                long long n = 49, lo = 0, hi = n;
                while (lo < hi) {
                    long long mid = lo + (hi - lo + 1) / 2;
                    if (____) lo = mid; else hi = mid - 1;
                }
                cout << lo << "\\n";
                """, ["mid * mid <= n", "mid * mid < n", "mid * mid >= n", "mid <= n"], 0,
                 "A last-true search keeps `lo` where the predicate holds; `<` would stop at 6 for a perfect square.", expect="7"),
            predict("""
                vector<int> a{3, 1, 4, 1, 5};
                vector<long long> pre{0};
                for (int x : a) pre.push_back(pre.back() + x);
                cout << lower_bound(pre.begin(), pre.end(), 8) - pre.begin() << "\\n";
                """, ["3", "2", "4", "8"], 0,
                    "Prefix sums 0 3 4 8 9 14 are sorted; the first one ≥ 8 is at index 3, so the first 3 values reach 8."),
            predict("""
                vector<int> pos{1, 2, 8, 4, 9};
                int k = 3;
                sort(pos.begin(), pos.end());
                auto ok = [&](int gap) {
                    int placed = 1, last = pos[0];
                    for (int p : pos) if (p - last >= gap) { placed++; last = p; }
                    return placed >= k;
                };
                int lo = 0, hi = 9;
                while (hi - lo > 1) {
                    int mid = lo + (hi - lo) / 2;
                    if (ok(mid)) lo = mid; else hi = mid;
                }
                cout << lo << "\\n";
                """, ["3", "4", "2", "1"], 0,
                    "Maximise the minimum gap: stations at 1, 4, 8 give gap 3; gap 4 can place only two."),
            scenario("There are 2·10⁵ pipeline upgrades applied in order and 2·10⁵ queries, each asking 'after which upgrade does my pair of cities first become connected?'. One binary search per query is too slow. What's the standard technique?",
                     ["Parallel binary search: all queries search together, replaying the upgrades with a DSU once per round",
                      "Sort the queries by city number and answer them with a segment tree",
                      "A ternary search on the upgrade index for each query",
                      "A separate DSU for every query"], 0,
                    "O(log M) rounds, each replaying M unions and checking Q queries, instead of Q separate searches."),
            concept("For a fixed start i, why can you binary search the farthest end j such that gcd(a[i..j]) > 1?",
                    ["Extending a range can only keep or lower its gcd, so 'gcd > 1' flips once from true to false",
                     "Because the array is sorted",
                     "Because gcd is always even",
                     "You can't; gcd is not monotonic"], 0,
                    "Range gcd, max, min, OR and AND are monotonic as the window grows. With a sparse table each check is O(1)."),
            order("Put the lines in order: find the first index whose value is at least 6 in a sorted array (prints 3).", [
                "vector<int> a{1, 3, 5, 6, 8};",
                "int lo = -1, hi = (int)a.size();",
                "while (hi - lo > 1) {",
                "    int mid = lo + (hi - lo) / 2;",
                "    if (a[mid] >= 6) hi = mid; else lo = mid;",
                "}",
                "cout << hi << \"\\n\";",
            ], "Sentinels outside the array, shrink while the gap exceeds 1, and `hi` is the first true.", expect="3"),
        ],
        hook=hook(
            "Binary search on the answer is a tailor fitting a kurta: try a size, and the customer only says 'too tight' or 'fits'. Every 'fits' means bigger sizes fit too, so each try halves the sizes left.",
            "Find the predicate that flips once; keep ok(lo) false and ok(hi) true.",
        ),
    ),
    topic(
        "cp-gs-two-pointers", "Two pointers and sliding windows in contests", "core", 3, 4, 28,
        covers=[
            "Two pointers on sorted arrays (from both ends)",
            "Windows with a condition maintained by counts",
            "Counting subarrays with a property (r - l + 1 per right end; exactly k = at most k minus at most k - 1)",
            "Two pointers on two arrays",
            "Monotonic deque windows (window max/min, max - min ≤ d)",
            "Amortised analysis: each pointer moves at most n times",
            "When two pointers break (negative values)",
        ],
        brief=md("""
            - Two pointers turn an O(n²) scan of pairs or windows into O(n): both pointers only move forward, so there are at most 2n moves in total (**amortised** O(1) per step).
            - **Sorted array, both ends:** count pairs with `a[l] + a[r] ≤ K`: if it holds, all of `l+1..r` pair with `l`, so add `r - l` and move `l`; else move `r`.
            - **Window with counts:** extend `r`, update a count array, then `while` the window is bad, shrink from `l`.
            - It needs a **monotone** condition: if a window is good, every window inside it is good.
            - **Counting:** for "at most" conditions, each `r` adds `r - l + 1` windows. Exactly k = atMost(k) − atMost(k − 1).
            - **Window max/min:** a monotonic deque of indices gives each window's max in O(1) amortised.
            - **Trap:** sums with negative numbers aren't monotone; two pointers on "sum ≤ S" breaks.
        """),
        deep=md("""
            ### Why it's linear
            In a two-pointer loop the inner `while` can run many times for one `r`, which looks like O(n²). But `l` never moves back and can't pass `n`, so across the whole run the inner loop runs at most n times in total. That's **amortised analysis**: bound the total work, not the work per step. The same argument covers every pattern below.

            ### Pattern 1: sorted array, pointers from both ends
            ```cpp
            sort(a.begin(), a.end());
            long long pairs = 0;
            int l = 0, r = n - 1;
            while (l < r) {
                if (a[l] + a[r] <= K) { pairs += r - l; l++; }   // a[l] pairs with every index in (l, r]
                else r--;
            }
            ```

            The same skeleton finds a pair with a given sum, the pair closest to a target, and (with an outer loop) 3-sum in O(n²).

            ### Pattern 2: a window kept valid by counts
            Longest stretch of a string with at most k distinct letters:

            ```cpp
            int cnt[26] = {}, distinct = 0, best = 0;
            for (int l = 0, r = 0; r < (int)s.size(); r++) {
                if (cnt[s[r] - 'a']++ == 0) distinct++;
                while (distinct > k)
                    if (--cnt[s[l++] - 'a'] == 0) distinct--;
                best = max(best, r - l + 1);
            }
            ```

            The condition must be **monotone**: shrinking a good window keeps it good. "At most k distinct", "sum ≤ S with non-negative values", "max − min ≤ d" and "no repeated element" all are. "Sum exactly S" isn't directly, but with non-negative values it becomes "sum ≤ S" minus "sum ≤ S − 1".

            ### Pattern 3: counting subarrays
            For each `r`, after shrinking, `l` is the smallest start making `[l, r]` good, so exactly `r − l + 1` good subarrays end at `r`. Summing gives the count in O(n). For "exactly k distinct", count at most k and subtract at most k − 1. For "at least" conditions, flip it: each `r` adds `l` windows where `l` is the first start that makes the window fail the condition.

            ### Pattern 4: two arrays
            Merging-style scans walk `i` over one sorted array and `j` over another: count common elements (with repeats), find for each `a[i]` the nearest `b[j]`, or count pairs with `a[i] + b[j] ≤ K` by walking `j` down while `i` goes up. Each pointer moves at most its array's length.

            ### Pattern 5: monotonic deque
            Window max of size k: keep a deque of indices whose values are decreasing. Pop the back while it's ≤ the new value (it can never be a max again), push the new index, pop the front if it left the window. The front is the max.

            ```cpp
            deque<int> dq;
            for (int i = 0; i < n; i++) {
                while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                dq.push_back(i);
                if (dq.front() <= i - k) dq.pop_front();
                if (i >= k - 1) cout << a[dq.front()] << ' ';
            }
            // a = 4 2 12 3 8 1 5, k = 3  ->  12 12 12 8 8
            ```

            For a variable window ("longest stretch of days where max temperature − min temperature ≤ d"), keep a max-deque and a min-deque and move `l` forward while the fronts differ by more than d, popping fronts that fall behind `l`. Still O(n).

            ### When two pointers break
            With negative values, adding an element can make the sum smaller, so a bad window can turn good by growing. The monotone property is gone. Use prefix sums with a sorted structure, or a different idea (Kadane for maximum sum). Also watch the counting type: n(n+1)/2 subarrays for n = 2·10⁵ is 2·10¹⁰, so use `long long`.

            Use it when: pairs in a sorted array, longest or shortest window with a property, or counting subarrays where shrinking keeps a window valid.
        """),
        interview=[
            card("Why is the sliding-window loop O(n) even though it has a nested while?",
                 "The left pointer only moves forward and at most n times over the whole run, so the inner loop's total work is O(n). Together with n moves of the right pointer, that's O(n) amortised.",
                 twists=["Give a window problem where the left pointer would have to move backward. What do you do instead?"]),
            card("What property must a condition have for a sliding window to work?",
                 "It must be monotone: if a window is valid, every window inside it is valid (or the reverse for 'at least' conditions). Then the smallest valid `l` never decreases as `r` grows.",
                 twists=["Is 'subarray sum ≤ S' monotone when values can be negative?"], trap=True),
            card("How do you count subarrays with exactly k distinct values?",
                 "Count subarrays with at most k distinct and subtract those with at most k − 1. Each 'at most' count is a window where every r adds r − l + 1.",
                 twists=["Why can't one window count 'exactly k' directly?"]),
            card("How does a monotonic deque give the max of every window of size k?",
                 "It stores indices with decreasing values; a new value pops smaller ones from the back, and the front is dropped when it leaves the window. Each index is pushed and popped once, so it's O(n).",
                 twists=["Why pop on `<=` rather than `<`? Does it matter for the max value?",
                         "How would you get the longest window where max − min ≤ d?"]),
        ],
        checks=[
            predict("""
                vector<int> a{1, 2, 3, 5, 8};
                int K = 7, l = 0, r = 4;
                long long pairs = 0;
                while (l < r) {
                    if (a[l] + a[r] <= K) { pairs += r - l; l++; }
                    else r--;
                }
                cout << pairs << "\\n";
                """, ["5", "4", "6", "10"], 0, "Pairs (1,2) (1,3) (1,5) (2,3) (2,5) have sum ≤ 7."),
            predict("""
                string s = "abaccab";
                int k = 2, cnt[26] = {}, distinct = 0, best = 0;
                for (int l = 0, r = 0; r < (int)s.size(); r++) {
                    if (cnt[s[r] - 'a']++ == 0) distinct++;
                    while (distinct > k)
                        if (--cnt[s[l++] - 'a'] == 0) distinct--;
                    best = max(best, r - l + 1);
                }
                cout << best << "\\n";
                """, ["4", "3", "5", "7"], 0, "\"acca\" (positions 2-5) is the longest stretch with at most two letters."),
            predict("""
                vector<int> a{2, 1, 3, 2};
                int S = 4, l = 0;
                long long sum = 0, ways = 0;
                for (int r = 0; r < 4; r++) {
                    sum += a[r];
                    while (sum > S) sum -= a[l++];
                    ways += r - l + 1;
                }
                cout << ways << "\\n";
                """, ["6", "4", "5", "10"], 0, "Each right end adds the windows ending there: 1 + 2 + 2 + 1 = 6."),
            predict("""
                vector<int> a{4, 2, 12, 3, 8, 1, 5};
                int k = 3;
                deque<int> dq;
                for (int i = 0; i < (int)a.size(); i++) {
                    while (!dq.empty() && a[dq.back()] <= a[i]) dq.pop_back();
                    dq.push_back(i);
                    if (dq.front() <= i - k) dq.pop_front();
                    if (i >= k - 1) cout << a[dq.front()] << (i + 1 < (int)a.size() ? " " : "\\n");
                }
                """, ["12 12 12 8 8", "12 12 8 8 5", "4 12 12 12 8", "12 12 12 8 5"], 0,
                    "The windows are [4 2 12] [2 12 3] [12 3 8] [3 8 1] [8 1 5]."),
            review("An AI wrote this to find the shortest subarray with sum ≥ S. It fails on some tests. Why?", """
                // values can be negative, -10^9 ≤ a[i] ≤ 10^9
                int best = INT_MAX, l = 0;
                long long sum = 0;
                for (int r = 0; r < n; r++) {
                    sum += a[r];
                    while (sum >= S) { best = min(best, r - l + 1); sum -= a[l++]; }
                }
                """, ["Lines 4-7: with negative values the window isn't monotone, so shrinking can skip the answer",
                      "Line 2: best should start at 0",
                      "Line 6: should be `if` instead of `while`",
                      "Nothing is wrong"], 0,
                   "With S = 4 and values 3 −2 4, it reports length 3, but [4] alone works: dropping 3 lowered the sum and the loop stopped. Use prefix sums with a monotonic deque."),
            review("An AI keeps a window with no repeated values. Which line is the bug?", """
                int seen[100001] = {}, l = 0, best = 0;
                for (int r = 0; r < n; r++) {
                    seen[a[r]]++;
                    if (seen[a[r]] > 1) seen[a[l++]]--;
                    best = max(best, r - l + 1);
                }
                """, ["Line 4: `if` shrinks only one step; it must be `while`",
                      "Line 1: seen must be a map",
                      "Line 5: should be r - l",
                      "Nothing is wrong"], 0,
                   "If the repeat is several positions back, one step isn't enough; keep shrinking until the window is valid again."),
            fill("Fill in so it prints the number of subarrays with exactly two distinct values (prints 4).", """
                vector<int> a{1, 2, 1, 3};
                auto atMost = [&](int k) {
                    map<int, int> cnt; long long res = 0; int l = 0;
                    for (int r = 0; r < (int)a.size(); r++) {
                        cnt[a[r]]++;
                        while ((int)cnt.size() > k) { if (--cnt[a[l]] == 0) cnt.erase(a[l]); l++; }
                        res += r - l + 1;
                    }
                    return res;
                };
                cout << atMost(2) - ____ << "\\n";
                """, ["atMost(1)", "atMost(2)", "atMost(0)", "1"], 0,
                 "Exactly 2 = at most 2 (8 subarrays) − at most 1 (4 subarrays).", expect="4"),
            concept("A sliding-window loop has an inner `while` that can move `l` up to n steps. What's the total time?",
                    ["O(n): `l` moves at most n times over the whole run", "O(n²)", "O(n log n)", "It depends on the input order"], 0,
                    "Bound the total moves, not the moves per step. That's amortised analysis."),
            predict("""
                vector<int> a{1, 2, 2, 4, 7}, b{2, 2, 2, 3, 7, 9};
                int i = 0, j = 0, common = 0;
                while (i < (int)a.size() && j < (int)b.size()) {
                    if (a[i] == b[j]) { common++; i++; j++; }
                    else if (a[i] < b[j]) i++;
                    else j++;
                }
                cout << common << "\\n";
                """, ["3", "4", "2", "5"], 0, "Matched with repeats: 2, 2 and 7."),
            scenario("You need the longest stretch of days (n = 10⁶) where the highest and lowest AQI readings differ by at most 40. What's the efficient approach?",
                     ["Two pointers with a max-deque and a min-deque, O(n)",
                      "Check every pair of days, O(n²)",
                      "Sort the readings and take the longest run",
                      "Binary search on the length with a brute-force check, O(n² log n)"], 0,
                     "max − min ≤ 40 is monotone; the deques give the window's max and min in O(1) amortised. Sorting would lose the day order."),
            concept("Which condition does NOT work directly with a shrinking window?",
                    ["Subarray sum ≤ S when values can be negative",
                     "At most k distinct values",
                     "Sum ≤ S with non-negative values",
                     "No value repeated"], 0,
                    "Growing a window with negatives can lower the sum, so validity isn't monotone."),
            order("Put the lines in order: count subarrays of 3 1 2 1 whose sum is at most 3 (prints 6).", [
                "vector<int> a{3, 1, 2, 1};",
                "long long sum = 0, ways = 0;",
                "for (int l = 0, r = 0; r < 4; r++) {",
                "    sum += a[r];",
                "    while (sum > 3) sum -= a[l++];",
                "    ways += r - l + 1;",
                "}",
                "cout << ways << \"\\n\";",
            ], "Add the new value, shrink until valid, then count the windows ending at r.", expect="6"),
        ],
        hook=hook(
            "A sliding window is a train with a coach-count rule: new coaches join at the front, and the guard unhooks coaches from the back until the rule holds again. No coach ever rejoins, so the work is one pass.",
            "Extend right, shrink left while invalid, count r - l + 1.",
        ),
    ),
    topic(
        "cp-gs-ternary", "Ternary search and convexity", "mastery", 1, 5, 30,
        covers=[
            "Unimodal functions (strictly down, then strictly up)",
            "Ternary search on integers and reals",
            "Golden-section search: one new evaluation per step",
            "Convexity proofs: sums and maxima of convex functions, distance under linear motion",
            "When binary search on the derivative (f(x+1) − f(x)) is better",
            "Slope trick at a glance",
        ],
        brief=md("""
            - **Ternary search** finds the minimum of a **unimodal** function: strictly decreasing, then strictly increasing. Compare `f(m1)` and `f(m2)` at the thirds and drop the third that can't hold the minimum.
            - **Reals:** loop a fixed 100 times. **Integers:** loop while `hi - lo > 2`, then check the last few values by hand.
            - **Golden-section search** places the points so one is reused: one evaluation per step instead of two. Use it when `f` is expensive.
            - **Proving convexity:** `|x − a|` and `(x − a)²` are convex; sums, positive multiples and maxima of convex functions are convex. Distance between two objects in straight-line motion is convex in time.
            - On integers, **binary search on the derivative** (first x with `f(x+1) − f(x) ≥ 0`) is simpler and handles a flat bottom.
            - **Slope trick** stores a convex piecewise-linear function as a heap of breakpoints.
            - **Trap:** a flat stretch away from the minimum breaks ternary search.
        """),
        deep=md("""
            ### Why ternary search works
            Take `m1 < m2` inside `[lo, hi]`. If `f(m1) < f(m2)` and f is unimodal, the minimum can't be right of `m2` (f is already rising there), so set `hi = m2`. Otherwise set `lo = m1`. Each step keeps two thirds of the range.

            ```cpp
            double lo = 0, hi = 10;
            for (int it = 0; it < 100; it++) {
                double m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
                if (f(m1) < f(m2)) hi = m2; else lo = m1;
            }
            ```

            (2/3)¹⁰⁰ is about 2·10⁻¹⁸, so 100 steps (200 evaluations) are plenty. The function must be **strictly** unimodal, or at least flat only at the minimum. If `f(m1) == f(m2)` on a plateau away from the minimum, the step can throw the minimum away.

            ### Integers
            ```cpp
            long long lo = L, hi = R;
            while (hi - lo > 2) {
                long long m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
                if (f(m1) < f(m2)) hi = m2; else lo = m1;
            }
            long long best = lo;
            for (long long x = lo; x <= hi; x++) if (f(x) < f(best)) best = x;
            ```

            Stopping at `hi - lo > 2` matters: with a gap of 1, `m1 = lo` and `m2 = hi`, and `hi = m2` makes no progress.

            For a **convex** integer function there's a cleaner way: the differences `f(x+1) − f(x)` are non-decreasing, so binary search the first x where the difference is ≥ 0. That x is a minimum, plateaus included. It needs two evaluations per halving instead of per two-thirds, and the usual binary search template, so there's no off-by-one to invent. If you can compute the slope directly (for a sum of `|x − p_i|`: points left of x minus points right of x), you don't even need f.

            ### Golden-section search
            With the points at `a + 0.382(b − a)` and `a + 0.618(b − a)`, after dropping one end the surviving point lands exactly where the next step needs one, because 0.618² = 1 − 0.618. So each step costs **one** new evaluation and keeps 0.618 of the range, against two evaluations for 0.667 in ternary search. For the same precision that is about 2.4 times fewer calls. Worth it when one evaluation is a full O(n log n) simulation.

            ```cpp
            const double r = (sqrt(5.0) - 1) / 2;          // 0.618...
            double x1 = b - r * (b - a), x2 = a + r * (b - a), f1 = f(x1), f2 = f(x2);
            for (int it = 0; it < 100; it++) {
                if (f1 < f2) { b = x2; x2 = x1; f2 = f1; x1 = b - r * (b - a); f1 = f(x1); }
                else         { a = x1; x1 = x2; f1 = f2; x2 = a + r * (b - a); f2 = f(x2); }
            }
            ```

            ### Proving the function is convex
            Don't trust a plot of the samples. Build f from parts you know:

            | part | convex? |
            |---|---|
            | `abs(x − a)`, `(x − a)²`, `max(0, x − a)`, `e^x` | yes |
            | sum or positive multiple of convex functions | yes |
            | maximum of convex functions | yes |
            | minimum of convex functions | not in general |
            | norm of a linear function of t, like the distance between two straight-line movers | yes |

            Example: two delivery riders move in straight lines at constant speed; their distance at time t is the length of a vector that is linear in t, so it is convex and ternary search on t finds the closest approach. A total travel cost `Σ w_i·|x − p_i|` is convex, so ternary search works (and the weighted median gives it exactly).

            A common non-example: revenue `price × (customers whose budget ≥ price)` is a step function times a line. It has many local peaks, so ternary search can stop on the wrong one; try every distinct budget as the price instead.

            ### Slope trick at a glance
            A convex piecewise-linear function can be stored as the multiset of x-values where its slope increases by one. Adding `|x − a|`, adding `max(0, x − a)`, and taking a prefix minimum become heap operations. The classic use: make an array non-decreasing with the least total `|change|`.

            ```cpp
            priority_queue<long long> pq;          // breakpoints of the cost function
            long long ops = 0;
            for (long long x : a) {
                pq.push(x);
                if (pq.top() > x) { ops += pq.top() - x; pq.pop(); pq.push(x); }
            }
            // a = 5 2 4 1 3  ->  ops = 6
            ```

            O(n log n), where a DP over values would be O(n · V). Variants (strictly increasing: subtract i from a[i] first) appear in hard Div. 1 problems.

            Use it when: you must minimise a function you can prove is convex or unimodal over a range, or you meet a DP whose cost function is convex and piecewise linear.
        """),
        interview=[
            card("When does ternary search find the minimum, and when does it fail?",
                 "It works on strictly unimodal functions, or convex ones whose only flat part is the minimum. It fails on functions with several local minima or a plateau away from the minimum, because `f(m1) == f(m2)` there says nothing about where the minimum is.",
                 twists=["Is `f(x) = min((x − 2)², (x − 8)²)` safe for ternary search on [0, 10]?"], trap=True),
            card("On integers, why might you prefer binary search on f(x+1) − f(x) over ternary search?",
                 "For a convex function the differences are non-decreasing, so 'first x with difference ≥ 0' is a monotone predicate. It uses the standard binary search template, handles a flat bottom, and avoids the small-gap stall of integer ternary search.",
                 twists=["What do you return if the difference is negative everywhere in the range?"]),
            card("What does golden-section search save over ternary search?",
                 "It reuses one of the two inner points every step, so each step costs one evaluation and keeps 61.8% of the range, versus two evaluations for 66.7%. For an expensive f that's roughly 2.4 times fewer evaluations.",
                 twists=["Why exactly the golden ratio? What identity makes the reuse work?"]),
            card("How do you convince yourself a cost function is convex before ternary-searching it?",
                 "Write it as sums, positive multiples or maxima of known convex pieces (|x − a|, squares, distances under linear motion). Watch out for minima of convex functions and products with step functions, which usually aren't convex.",
                 twists=["Is the sum of two unimodal functions unimodal?"]),
        ],
        checks=[
            predict("""
                // rider A starts at (0, 0) moving +1 in x; rider B starts at (10, 5) moving -1 in x
                auto dist = [](double t) { double dx = 10 - 2 * t, dy = 5; return sqrt(dx * dx + dy * dy); };
                double lo = 0, hi = 10;
                for (int it = 0; it < 100; it++) {
                    double m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
                    if (dist(m1) < dist(m2)) hi = m2; else lo = m1;
                }
                cout << fixed << setprecision(4) << lo << " " << dist(lo) << "\\n";
                """, ["5.0000 5.0000", "0.0000 11.1803", "10.0000 11.1803", "2.5000 7.0711"], 0,
                    "Distance under straight-line motion is convex; they are closest at t = 5, 5 apart."),
            predict("""
                auto f = [](long long x) { return abs(x - 3) + abs(x - 7) + 2 * abs(x - 10); };
                long long lo = -1, hi = 20;
                while (hi - lo > 1) {
                    long long mid = lo + (hi - lo) / 2;
                    if (f(mid + 1) - f(mid) >= 0) hi = mid; else lo = mid;
                }
                cout << hi << " " << f(hi) << "\\n";
                """, ["7 10", "10 10", "8 10", "3 15"], 0,
                    "f is flat on [7, 10]; the first x where the slope stops being negative is 7."),
            review("An AI ternary-searches the best ticket price for a coaching class. It sometimes misses the best price. Why?", """
                // budgets of students, up to 2·10^5 of them
                auto revenue = [&](long long p) {
                    long long buyers = count_if(budget.begin(), budget.end(), [&](long long b) { return b >= p; });
                    return p * buyers;
                };
                // ternary search for the maximum of revenue(p) on [1, 1e9]
                """, ["Revenue is a line times a step function, with many local peaks, so it isn't unimodal; try each distinct budget as the price",
                      "count_if is O(n), so it's too slow",
                      "The range should start at 0",
                      "Nothing is wrong"], 0,
                   "The optimum is always at some student's budget; sort the budgets and test each one in O(n log n)."),
            review("An AI wrote integer ternary search. It hangs on some inputs. Which line is wrong?", """
                long long lo = 0, hi = 1000000;
                while (lo < hi) {
                    long long m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
                    if (f(m1) < f(m2)) hi = m2; else lo = m1;
                }
                """, ["Line 2: with hi = lo + 1, m1 = lo and m2 = hi, so `hi = m2` makes no progress; loop while hi - lo > 2 and finish by hand",
                      "Line 3: m2 should be (lo + hi) / 2",
                      "Line 1: hi is too large",
                      "Nothing is wrong"], 0,
                   "Small gaps stall the thirds. Stop early and scan the last two or three values."),
            concept("Why does golden-section search need only one new evaluation per step?",
                    ["One of the two inner points falls exactly where the next step needs a point, because 0.618² = 1 − 0.618",
                     "It evaluates f only at the ends",
                     "It uses the derivative instead of f",
                     "It caches every value of f"], 0,
                    "The golden ratio is the only split where the surviving point can be reused."),
            concept("Which function is NOT guaranteed to be convex if f and g are convex?",
                    ["min(f, g)", "f + g", "max(f, g)", "3f"], 0,
                    "The minimum of two bowls can have two dips, like min((x − 2)², (x − 8)²)."),
            scenario("Each evaluation of your cost function runs an O(n log n) simulation with n = 2·10⁵, and the cost is unimodal over the reals. Ternary search with 100 iterations is too slow. What's the cheapest fix?",
                     ["Golden-section search: one evaluation per step, and fewer steps for the same precision",
                      "Ternary search with 200 iterations",
                      "Evaluate f at a million evenly spaced points",
                      "Binary search on f itself"], 0,
                     "About 85 golden steps (85 evaluations) reach the precision that 100 ternary steps (200 evaluations) do."),
            fill("Fill in the comparison so the ternary search finds the minimum of (x − 2)² + 1 (prints 2.0000).", """
                auto f = [](double x) { return (x - 2) * (x - 2) + 1; };
                double lo = -10, hi = 10;
                for (int it = 0; it < 100; it++) {
                    double m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
                    if (f(m1) ____ f(m2)) hi = m2; else lo = m1;
                }
                cout << fixed << setprecision(4) << lo << "\\n";
                """, ["<", ">", "==", "!="], 0,
                 "If the left point is lower, the minimum isn't right of m2. Any other test moves toward the wrong end.", expect="2.0000"),
            predict("""
                vector<long long> a{5, 2, 4, 1, 3};
                priority_queue<long long> pq;
                long long ops = 0;
                for (long long x : a) {
                    pq.push(x);
                    if (pq.top() > x) { ops += pq.top() - x; pq.pop(); pq.push(x); }
                }
                cout << ops << "\\n";
                """, ["6", "5", "7", "10"], 0,
                    "Slope trick: the least total change to make 5 2 4 1 3 non-decreasing is 6 (for example to 3 3 3 3 3)."),
            concept("You minimise `Σ |x − p_i|` over integers x. What's the most direct method?",
                    ["Take a median of the p_i (or binary search on the slope: points left minus points right)",
                     "Ternary search over reals with 1000 iterations",
                     "Golden-section search",
                     "Try every x up to 10⁹"], 0,
                    "The slope changes sign at a median, so no search over f is needed at all."),
            concept("Integer ternary search keeps a range of about two thirds per step. Roughly how many steps does a range of 10⁹ need?",
                    ["About 52", "About 30", "About 20", "About 1000"], 0,
                    "log base 1.5 of 10⁹ is about 51; each step costs two evaluations."),
            order("Put the lines in order: integer ternary search for the minimum of (x − 6)² + 3 on [0, 20], finishing by hand (prints 6).", [
                "auto f = [](long long x) { return (x - 6) * (x - 6) + 3; }; long long lo = 0, hi = 20;",
                "while (hi - lo > 2) {",
                "    long long m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;",
                "    if (f(m1) < f(m2)) hi = m2; else lo = m1;",
                "}",
                "long long best = lo;",
                "for (long long x = lo; x <= hi; x++) if (f(x) < f(best)) best = x;",
                "cout << best << \"\\n\";",
            ], "Shrink while the gap is more than 2, then scan the last values.", expect="6"),
        ],
        hook=hook(
            "Ternary search is finding the lowest point of a valley in fog: stand at two spots, and the higher one tells you which side the bottom can't be on. A flat plateau on the hillside fools you, because both spots look equal.",
            "Prove convexity first; then 100 steps on reals, or binary search the slope on integers.",
        ),
    ),
    topic(
        "cp-gs-meet-middle", "Meet in the middle and bitset tricks", "mastery", 2, 5, 32,
        covers=[
            "Splitting a 2ⁿ search into two 2^(n/2) halves",
            "Subset sums with sorting and two pointers (count, closest, exact)",
            "std::bitset for 64x speed-ups: word-parallel &, |, ^, shifts, count",
            "Bitset knapsack (subset-sum feasibility)",
            "Bitset reachability and triangle counting",
            "When n ≤ 40 means meet in the middle",
        ],
        brief=md("""
            - **Meet in the middle (MITM):** 2⁴⁰ subsets is 10¹² (too many), but two halves of 2²⁰ ≈ 10⁶ each are easy. Enumerate each half, sort one, and combine with binary search or two pointers.
            - n ≤ 40 (or a grid path of length ~40) is the usual signal. Cost: O(2^(n/2) · n).
            - Typical combines: count pairs with `x + y ≤ T`, find the sum closest to T, count `x + y == T` with `equal_range`.
            - **`std::bitset<N>`** packs bits into 64-bit words, so `|`, `&`, `^` and shifts do 64 bits per operation. N must be a compile-time constant.
            - **Bitset knapsack:** `dp |= dp << w` marks every reachable sum: O(n · S / 64).
            - **Reachability:** `reach[v] |= reach[u]` over a DAG in reverse topological order; triangles via `(adj[u] & adj[v]).count()`.
            - **Trap:** `1 << n` for n ≥ 31 overflows int; write `1LL << n`.
        """),
        deep=md("""
            ### Meet in the middle
            Count subsets of n ≤ 40 numbers whose sum is at most T. Trying all 2⁴⁰ subsets is out. Split the numbers into halves A and B. Every subset is (subset of A) + (subset of B), so list the 2²⁰ sums of each half, sort them, and count pairs `x + y ≤ T` with two pointers:

            ```cpp
            vector<long long> subsetSums(const vector<long long>& v) {
                vector<long long> s{0};
                for (long long x : v) {
                    int m = s.size();
                    for (int i = 0; i < m; i++) s.push_back(s[i] + x);   // old sums, plus x
                }
                sort(s.begin(), s.end());
                return s;
            }
            // L = sums of the first half, R = sums of the second half
            long long ways = 0;
            int j = (int)R.size() - 1;
            for (long long x : L) {                  // x increases, so j only moves down
                while (j >= 0 && x + R[j] > T) j--;
                ways += j + 1;
            }
            ```

            That's about 2·10⁶ sums and a 2²⁰ log 2²⁰ sort: a fraction of a second. Memory is 8 MB per half. Variants on the same skeleton:

            - **exact sum:** for each x, `equal_range(R, T − x)`;
            - **closest to T:** for each x, `lower_bound(R, T − x)` and its neighbour;
            - **two halves of a path:** in an n × n grid, walk from the start to the anti-diagonal and from the end back to it, storing (cell, value) on the meeting line. A path of 2n − 2 moves becomes two of n − 1;
            - **bidirectional BFS** on puzzle states is the same idea for shortest paths.

            The signal is a limit that is just too big for 2ⁿ: n ≤ 40, or ≤ 36 with an extra factor. Watch the shifts: `1 << 35` is undefined behaviour in `int`; use `1LL << n`.

            ### std::bitset
            `bitset<N>` stores N bits in N/64 machine words. Every bulk operation (`&`, `|`, `^`, `~`, `<<`, `>>`, `count()`, `any()`) loops over words, so it is about 64 times faster than a loop over `bool`s. GCC also has `_Find_first()` and `_Find_next(i)` to walk set bits. The size is a template argument, so pick the maximum from the constraints (`bitset<100001>`).

            ```cpp
            bitset<8> b(5);                      // 00000101
            cout << (b << 1) << ' ' << b.count() << '\\n';   // 00001010 2
            ```

            ### Bitset knapsack
            "Can some subset of these weights sum to exactly S?" is a 0/1 knapsack over booleans. Bit s of `dp` means "sum s is reachable". Adding item w shifts every reachable sum by w:

            ```cpp
            bitset<100001> dp;
            dp[0] = 1;
            for (int w : weights) dp |= dp << w;
            // dp[S] answers the question for every S at once
            ```

            With n = 1000 items and S = 10⁵ that's 1000 × 10⁵ / 64 ≈ 1.6·10⁶ word operations. A related bound helps when the weights sum to S: there are at most about √(2S) distinct weights, so group equal weights and split each group into powers of two (1, 2, 4, ...) to keep the item count small: about O(S√S / 64) in total. A typical use is splitting a team so the two sides are as equal as possible: find the reachable sum nearest S/2.

            ### Bitset reachability
            For a DAG with n ≤ 2·10⁴ vertices, process vertices in reverse topological order and OR the children's sets:

            ```cpp
            for (int v : reverseTopo) {
                reach[v][v] = 1;
                for (int u : adj[v]) reach[v] |= reach[u];
            }
            ```

            That's O(n · m / 64) time and n² bits of memory (2·10⁴ squared bits is 50 MB). For larger n, process the targets in chunks of 64·k bits. The same trick counts triangles: for each edge (u, v), add `(nb[u] & nb[v]).count()`, which is O(m · n / 64), and divide by 3.

            ### Choosing between them
            - n ≤ 20: plain bitmask brute force.
            - n ≤ 40, values huge: meet in the middle.
            - n large, sums small (≤ 10⁶): bitset knapsack.
            - n² pairs of booleans that must be combined: bitset rows.

            Use it when: the limits are just out of reach for a plain exponential or quadratic loop, and the work is either splittable into two independent halves or a pile of boolean ORs.
        """),
        interview=[
            card("How does meet in the middle turn 2ⁿ into about 2^(n/2)?",
                 "Split the items into two halves, enumerate all 2^(n/2) results of each half separately, then combine them with sorting and binary search or two pointers. Combining costs O(2^(n/2) log 2^(n/2)) instead of trying all 2ⁿ joint choices.",
                 twists=["Which property of the problem lets the halves be combined independently?",
                         "n = 40 and you need the number of subsets with sum exactly T. How do you combine the halves?"]),
            card("Why is `std::bitset` faster than a `vector<bool>` loop for knapsack?",
                 "Shifts and ORs work on 64-bit words, so each operation handles 64 sums at once: O(n · S / 64) instead of O(n · S). The size is fixed at compile time, which lets the compiler unroll the word loops.",
                 twists=["What can't `bitset` do that `vector<bool>` can?"]),
            card("How do you compute which vertices each vertex of a DAG can reach, for n = 2·10⁴?",
                 "Keep a bitset per vertex, go in reverse topological order, set its own bit and OR in each child's bitset. O(n · m / 64) time and n² bits of memory (about 50 MB here).",
                 twists=["What changes if the graph has cycles?"]),
            card("A loop computes `long long total = 1 << n;` with n = 36. What's wrong?",
                 "`1` is an `int`, so shifting by 36 is undefined behaviour before the result is converted. Write `1LL << n`.",
                 twists=["Is `1u << 32` any better?"], trap=True),
        ],
        checks=[
            predict("""
                vector<long long> a{7, 3, 9, 4, 6, 2};
                long long T = 10;
                auto sums = [](const vector<long long>& v) {
                    vector<long long> s{0};
                    for (long long x : v) { int m = s.size(); for (int i = 0; i < m; i++) s.push_back(s[i] + x); }
                    sort(s.begin(), s.end());
                    return s;
                };
                auto L = sums(vector<long long>(a.begin(), a.begin() + 3));
                auto R = sums(vector<long long>(a.begin() + 3, a.end()));
                long long ways = 0;
                int j = (int)R.size() - 1;
                for (long long x : L) {
                    while (j >= 0 && x + R[j] > T) j--;
                    ways += j + 1;
                }
                cout << ways << "\\n";
                """, ["16", "15", "64", "8"], 0,
                    "Each half has 8 sums; two pointers count the 16 subsets (the empty one included) with sum ≤ 10."),
            predict("""
                bitset<8> b(5);
                cout << (b << 1) << " " << b.count() << "\\n";
                """, ["00001010 2", "00000101 2", "00001010 1", "10100000 2"], 0,
                    "5 is 101; shifting left gives 1010. The leftmost printed bit is bit 7."),
            predict("""
                bitset<20> dp;
                dp[0] = 1;
                for (int w : {3, 5, 9}) dp |= dp << w;
                cout << dp.count() << " " << dp[14] << dp[13] << "\\n";
                """, ["8 10", "7 10", "8 11", "3 10"], 0,
                    "Reachable sums: 0 3 5 8 9 12 14 17. 14 = 5 + 9 is there, 13 isn't."),
            review("An AI wrote the first half of a meet in the middle for n ≤ 40. Is anything wrong in this part?", """
                int h = n / 2;
                vector<long long> L;
                for (long long mask = 0; mask < (1 << h); mask++) {
                    long long s = 0;
                    for (int i = 0; i < h; i++) if (mask >> i & 1) s += a[i];
                    L.push_back(s);
                }
                """, ["Nothing is wrong here: h ≤ 20, so `1 << h` fits in an int",
                      "Line 3: `1 << h` overflows for n = 40",
                      "Line 5: `mask >> i & 1` parses as `mask >> (i & 1)`",
                      "Line 2: L should be a set"], 0,
                   "h = n / 2 is at most 20 and `1 << 20` is about 10⁶, well inside int. `>>` binds tighter than `&`, so line 5 is right too. Overflow would only start if one half had 31 or more items."),
            review("An AI checks whether some of n = 10⁴ items (total weight ≤ 10⁶) sum to exactly S. It gets TLE. What's the fix?", """
                vector<bool> can(S + 1, false);
                can[0] = true;
                for (int w : items)
                    for (int s = S; s >= w; s--)
                        if (can[s - w]) can[s] = true;
                """, ["Use `bitset<1000001> dp; dp |= dp << w;`: same logic, 64 sums per operation",
                      "Line 4: loop s upward instead",
                      "Line 1: use vector<int> instead",
                      "Nothing; 10¹⁰ steps fit in time"], 0,
                   "10⁴ × 10⁶ = 10¹⁰ bit updates is far too slow; divided by 64 it's about 1.6·10⁸ word operations."),
            concept("A problem has n ≤ 40 items with values up to 10¹². Which technique do the limits suggest?",
                    ["Meet in the middle: two halves of 2²⁰ subsets", "Bitset knapsack over the values", "A plain 2ⁿ brute force", "DP over the sum of values"], 0,
                    "2⁴⁰ is too many and the values are too big to index a DP, but 2²⁰ per half is easy."),
            concept("Why can't you write `bitset<n> b;` where n is read from input?",
                    ["The size is a template argument and must be known at compile time", "bitset only supports sizes that are powers of two",
                     "n must be a long long", "You can; bitset resizes itself"], 0,
                    "Use the maximum size from the constraints, or a template trick that picks a size at run time from a few fixed ones."),
            scenario("A social network graph has n = 3000 users and 5·10⁵ friendships. You must count triangles quickly. What's a good approach?",
                     ["Store each user's friends as a bitset and add `(nb[u] & nb[v]).count()` over every edge, then divide by 3",
                      "Try all n³ triples",
                      "Run BFS from every user",
                      "Sort the edges and use two pointers"], 0,
                     "5·10⁵ edges × 3000 / 64 ≈ 2.3·10⁷ word operations. Each triangle is counted once per edge, so three times."),
            fill("Fill in the operation so the bitset marks every reachable subset sum (prints 8).", """
                bitset<20> dp;
                dp[0] = 1;
                for (int w : {3, 5, 9}) dp |= dp ____ w;
                cout << dp.count() << "\\n";
                """, ["<<", ">>", "&"], 0,
                 "Shifting left by w adds w to every reachable sum.", expect="8"),
            predict("""
                int n = 5;
                vector<vector<int>> g{{1, 2}, {3}, {3}, {4}, {}};
                vector<bitset<5>> reach(n);
                for (int v = n - 1; v >= 0; v--) {
                    reach[v][v] = 1;
                    for (int u : g[v]) reach[v] |= reach[u];
                }
                int pairs = 0;
                for (int v = 0; v < n; v++) pairs += reach[v].count() - 1;
                cout << pairs << " " << reach[1].to_string() << "\\n";
                """, ["9 11010", "6 11010", "9 01011", "10 11111"], 0,
                    "Edges only go to larger ids, so going from n − 1 down is a reverse topological order. Vertex 1 reaches 3 and 4."),
            concept("Roughly how much work is meet in the middle for n = 40 (enumerate, sort, combine)?",
                    ["About 2²⁰ · 20 ≈ 2·10⁷ operations", "About 2⁴⁰ ≈ 10¹²", "About 40²", "About 2²⁰ · 2²⁰"], 0,
                    "Two halves of about 10⁶ sums each; sorting adds the log factor of 20."),
            order("Put the lines in order: a bitset knapsack over weights 4, 6, 9 that prints the number of reachable sums and whether 19 and 18 are reachable (prints 8 10).", [
                "bitset<32> dp;",
                "dp[0] = 1;",
                "for (int w : {4, 6, 9}) dp |= dp << w;",
                "cout << dp.count() << \" \" << dp[19] << dp[18] << \"\\n\";",
            ], "Only the empty sum is reachable at first; each weight shifts and ORs.", expect="8 10"),
        ],
        hook=hook(
            "Meet in the middle is two friends searching a long train for a lost bag: one starts from the engine, one from the guard's van, and they meet in the middle coach. Each walks half the train.",
            "n ≤ 40: split in two and combine sorted halves. Lots of booleans: bitset.",
        ),
    ),
    topic(
        "cp-gs-sweep", "Sweep line and events", "interview", 3, 5, 30,
        covers=[
            "Turning intervals into start and end events",
            "Sorting ties correctly (half-open vs closed intervals)",
            "Maximum overlap (and minimum rooms)",
            "Sweep with a multiset of active values (erase one copy with find)",
            "Coordinate compression with sweeps (union length)",
            "2D problems reduced to 1D sweeps (rectangle union, points in rectangles)",
        ],
        brief=md("""
            - A **sweep line** turns each interval into two **events**, a start and an end, sorts them by position, and walks them once while keeping a running state.
            - **Max overlap:** +1 at a start, −1 at an end, track the maximum of the running count. It's also the minimum number of rooms needed.
            - **Ties decide correctness.** Half-open `[l, r)`: ends before starts at the same x. Closed `[l, r]`: starts first, or turn integers into `[l, r + 1)`.
            - **Multiset sweep:** keep the active values in a `multiset`; the top is `*ms.rbegin()`. Remove one copy with `ms.erase(ms.find(v))`.
            - **Compression:** sort and dedupe the event positions; work between consecutive ones (union length, coverage).
            - **2D → 1D:** sweep x and keep a Fenwick or segment tree over y.
            - **Trap:** `ms.erase(v)` removes every copy of v, not one.
        """),
        deep=md("""
            ### From intervals to events
            ```cpp
            vector<pair<int, int>> ev;                 // {position, +1 or -1}
            for (auto [l, r] : segs) { ev.push_back({l, +1}); ev.push_back({r, -1}); }
            sort(ev.begin(), ev.end());
            int cur = 0, best = 0;
            for (auto [x, d] : ev) { cur += d; best = max(best, cur); }
            ```

            Sorting makes the walk O(n log n); the walk itself is O(n). The running count `cur` is the number of intervals covering the point just after x.

            ### Ties are the whole game
            At the same x, the order of events changes the answer:

            | intervals | meaning at x = 4 for [1,4] and [4,7] | process first |
            |---|---|---|
            | half-open `[l, r)` | the first has left, they don't overlap | ends |
            | closed `[l, r]` | both contain 4, they overlap | starts |

            With `pair(x, delta)`, the default sort puts −1 before +1, which is right for half-open intervals and wrong for closed ones. For integer endpoints, the simplest fix is to store closed `[l, r]` as `[l, r + 1)`. For other cases, encode the order explicitly: `(x, 0)` for whatever must go first, `(x, 1)` for the rest. Always ask which is meant: "a train arriving at 10:00 and one leaving at 10:00 need two platforms" is the closed reading.

            ### Maximum overlap and rooms
            The maximum overlap is also the answer to "fewest rooms so no two overlapping classes share one". It's a lower bound (that many classes are running at one moment), and greedy assignment (give each starting class any free room, sweeping by start time) achieves it. To actually assign rooms, keep a min-heap of `(end time, room)` and a stack of free rooms.

            ### Sweep with a multiset
            When events carry values, keep the active ones in a `multiset`. "At each moment, what is the highest active bid?" or the skyline of buildings:

            ```cpp
            multiset<int> active{0};                    // 0 = ground level
            for (auto [x, h, isStart] : events) {      // sorted by x
                if (isStart) active.insert(h);
                else active.erase(active.find(h));     // remove ONE copy
                int top = *active.rbegin();            // current tallest
            }
            ```

            `active.erase(h)` would remove every building of height h at once, a classic silent bug. Each operation is O(log n).

            ### Coordinate compression
            Endpoints up to 10⁹ but only 2n distinct values: collect them, `sort` + `unique`, and map each endpoint with `lower_bound`. Then a difference array over the compressed indices gives coverage between neighbouring points:

            ```cpp
            vector<long long> xs;                       // all l and r
            for (auto [l, r] : segs) { xs.push_back(l); xs.push_back(r); }
            sort(xs.begin(), xs.end());
            xs.erase(unique(xs.begin(), xs.end()), xs.end());
            vector<int> diff(xs.size() + 1);
            for (auto [l, r] : segs) {
                diff[lower_bound(xs.begin(), xs.end(), l) - xs.begin()]++;
                diff[lower_bound(xs.begin(), xs.end(), r) - xs.begin()]--;
            }
            long long covered = 0; int cur = 0;
            for (size_t i = 0; i + 1 < xs.size(); i++) {
                cur += diff[i];
                if (cur > 0) covered += xs[i + 1] - xs[i];
            }
            // [1,3) [2,6) [8,10) -> 7
            ```

            ### 2D reduced to 1D
            Many 2D problems become "sweep x, query y":

            - **Area of a union of rectangles:** events at each rectangle's left and right x; a segment tree over compressed y keeps "how much of y is covered at least once". Area += covered length × (next x − this x). O(n log n).
            - **Count points inside each query rectangle (offline):** split each query into prefix queries at x₁ − 1 and x₂, sort points and queries by x, and keep a Fenwick tree over y. Each query is `count(y₁..y₂)` at x₂ minus the same at x₁ − 1.
            - **Closest pair of points:** sweep by x and keep a `set` ordered by y of points within the current best distance.
            - **Manhattan distance** problems often become axis-aligned after rotating: `(x + y, x − y)`.

            Use it when: the input is intervals or rectangles and the question is about overlap, coverage or "what is active at time t"; sort the events, decide the tie order out loud, then walk once.
        """),
        interview=[
            card("How do you find the minimum number of meeting rooms for n meetings?",
                 "Turn each meeting into a +1 at its start and a −1 at its end, sort the events, and the maximum running count is the answer. It's O(n log n), and the greedy assignment shows the bound is reached.",
                 twists=["A meeting ends at 10:00 and another starts at 10:00. Do they need two rooms? How does your sort decide?",
                         "How would you also output which room each meeting uses?"]),
            card("Why does the tie order of events matter?",
                 "At equal positions, processing ends first means touching intervals don't overlap (half-open); starts first means they do (closed). Pick the order the statement means, or convert closed integer intervals to `[l, r + 1)`.",
                 twists=["Which reading does `sort` on `pair(x, ±1)` give by default?"], trap=True),
            card("In a sweep with a `multiset` of active heights, how do you remove a finished building?",
                 "`ms.erase(ms.find(h))` removes exactly one copy. `ms.erase(h)` removes all copies of h, which breaks the state when two buildings share a height.",
                 twists=["What happens if `find` returns `end()` and you erase it?"]),
            card("How do you find the area covered by n axis-aligned rectangles, n = 10⁵?",
                 "Sweep over x with an event at each rectangle's left and right edge. Keep a segment tree over compressed y that stores, per node, a cover count and the covered length. Between consecutive x events, add covered length × width. O(n log n).",
                 twists=["Why doesn't this segment tree need lazy propagation to be pushed down?"]),
        ],
        checks=[
            predict("""
                vector<pair<int,int>> segs{{1, 4}, {2, 5}, {4, 7}, {6, 8}};   // half-open [l, r)
                vector<pair<int,int>> ev;
                for (auto [l, r] : segs) { ev.push_back({l, +1}); ev.push_back({r, -1}); }
                sort(ev.begin(), ev.end());
                int cur = 0, best = 0;
                for (auto [x, d] : ev) { cur += d; best = max(best, cur); }
                cout << best << "\\n";
                """, ["2", "3", "4", "1"], 0, "At x = 4 the end (−1) sorts before the start (+1), so [1,4) and [4,7) never overlap."),
            predict("""
                vector<pair<int,int>> segs{{1, 4}, {2, 5}, {4, 7}, {6, 8}};   // closed [l, r]
                vector<pair<int,int>> ev;                                     // {x, 0 = start, 1 = end}
                for (auto [l, r] : segs) { ev.push_back({l, 0}); ev.push_back({r, 1}); }
                sort(ev.begin(), ev.end());
                int cur = 0, best = 0;
                for (auto [x, t] : ev) { cur += (t == 0 ? 1 : -1); best = max(best, cur); }
                cout << best << "\\n";
                """, ["3", "2", "4", "1"], 0, "Closed intervals: starts go first at x = 4, so [1,4], [2,5] and [4,7] all contain 4."),
            predict("""
                vector<pair<long long,long long>> segs{{1, 3}, {2, 6}, {8, 10}};
                vector<long long> xs;
                for (auto [l, r] : segs) { xs.push_back(l); xs.push_back(r); }
                sort(xs.begin(), xs.end());
                xs.erase(unique(xs.begin(), xs.end()), xs.end());
                vector<int> diff(xs.size() + 1);
                for (auto [l, r] : segs) {
                    diff[lower_bound(xs.begin(), xs.end(), l) - xs.begin()]++;
                    diff[lower_bound(xs.begin(), xs.end(), r) - xs.begin()]--;
                }
                long long covered = 0; int cur = 0;
                for (size_t i = 0; i + 1 < xs.size(); i++) { cur += diff[i]; if (cur > 0) covered += xs[i + 1] - xs[i]; }
                cout << covered << "\\n";
                """, ["7", "8", "9", "6"], 0, "[1,3) and [2,6) merge into [1,6) of length 5, plus [8,10) of length 2."),
            review("Trains occupy platforms over closed time ranges [arrive, depart] in minutes. An AI computes the platforms needed. What's wrong?", """
                vector<pair<int,int>> ev;
                for (auto [a, d] : trains) { ev.push_back({a, +1}); ev.push_back({d, -1}); }
                sort(ev.begin(), ev.end());
                int cur = 0, best = 0;
                for (auto [t, x] : ev) { cur += x; best = max(best, cur); }
                """, ["Line 3: at equal times −1 sorts before +1, so a train arriving as another departs gets no extra platform",
                      "Line 2: the depart event should be +1",
                      "Line 5: best should be updated before cur",
                      "Nothing is wrong"], 0,
                   "For closed ranges push `{d + 1, -1}` (integer minutes) or sort starts before ends."),
            predict("""
                multiset<int> a{5, 5, 3}, b{5, 5, 3};
                a.erase(5);
                b.erase(b.find(5));
                cout << a.size() << " " << b.size() << "\\n";
                """, ["1 2", "2 2", "2 1", "1 1"], 0, "`erase(value)` removes every 5; `erase(iterator)` removes one."),
            scenario("A coaching centre has 2·10⁵ class bookings, each with a start and end time (a class ending at 6:00 frees its room for one starting at 6:00). What's the fewest rooms they need, computed efficiently?",
                     ["Sweep start (+1) and end (−1) events sorted by time, ends first at ties; the maximum running count",
                      "The number of classes divided by the number of hours",
                      "Sort by length and greedily pack the longest first",
                      "Check every pair of classes for overlap, O(n²)"], 0,
                     "The room count is the maximum overlap, and the statement makes intervals half-open, so ends go first."),
            fill("Fill in so closed integer intervals [l, r] are stored as half-open ones and the maximum overlap is right (prints 2).", """
                vector<pair<int,int>> segs{{1, 3}, {3, 5}, {6, 6}, {5, 8}};   // closed [l, r]
                vector<pair<int,int>> ev;
                for (auto [l, r] : segs) { ev.push_back({l, +1}); ev.push_back({r + ____, -1}); }
                sort(ev.begin(), ev.end());
                int cur = 0, best = 0;
                for (auto [x, d] : ev) { cur += d; best = max(best, cur); }
                cout << best << "\\n";
                """, ["1", "0", "2"], 0,
                 "[l, r] on integers is the same set as [l, r + 1). With + 0, touching intervals stop overlapping; with + 2, intervals grow.", expect="2"),
            concept("Events are `pair(x, delta)` with delta +1 for a start and −1 for an end, sorted with the default `<`. At equal x, which comes first?",
                    ["The end (−1), which suits half-open intervals", "The start (+1), which suits closed intervals",
                     "Whichever was pushed first", "It's unspecified"], 0,
                    "Pairs compare the second element on ties, and −1 < +1."),
            concept("To find the area of a union of rectangles in O(n log n), what does the sweep keep?",
                    ["A segment tree over compressed y storing cover counts and covered length", "A multiset of rectangle areas",
                     "A 2D prefix-sum array over all coordinates up to 10⁹", "A stack of the tallest rectangles"], 0,
                    "Sweep x; the tree answers 'how much of y is covered now' after each event."),
            order("Put the lines in order: the maximum overlap of half-open intervals [1,5), [2,3), [4,6) (prints 2).", [
                "vector<pair<int,int>> segs{{1, 5}, {2, 3}, {4, 6}}, ev;",
                "for (auto [l, r] : segs) { ev.push_back({l, 1}); ev.push_back({r, -1}); }",
                "sort(ev.begin(), ev.end());",
                "int cur = 0, best = 0;",
                "for (auto [x, d] : ev) { cur += d; best = max(best, cur); }",
                "cout << best << \"\\n\";",
            ], "Make the events, sort them, then walk once keeping the running count.", expect="2"),
            concept("Coordinates go up to 10⁹ but there are only 2·10⁵ intervals. What's the first step before a difference array?",
                    ["Compress: sort and dedupe the endpoints, then map each with lower_bound", "Allocate an array of size 10⁹",
                     "Use an unordered_map from coordinate to count and iterate it in order", "Divide every coordinate by 1000"], 0,
                    "Only the 4·10⁵ endpoints matter; between neighbours, coverage is constant."),
            scenario("A train runs through stations numbered by distance in km (up to 10⁹). 2·10⁵ bookings each board at km a and leave at km b. Seats are freed when a passenger leaves. What's the most passengers on board at once?",
                     ["Sweep events +1 at a and −1 at b, sorted by km, leaving before boarding at the same km",
                      "A difference array of size 10⁹",
                      "Count the bookings that contain the middle station",
                      "Sort bookings by length and take the longest"], 0,
                     "A passenger leaving at km b frees the seat for one boarding at b, so the ranges are half-open."),
        ],
        hook=hook(
            "A sweep line is the ticket checker walking once from the first coach to the last: at each door they note who got on and who got off, and their running count is how full the train is.",
            "Intervals become events; sort them, settle ties on purpose, walk once.",
        ),
    ),
    topic(
        "cp-gs-contribution", "Counting by contribution", "interview", 3, 5, 30,
        covers=[
            "Counting each element's share of the answer (value × how many structures it is in)",
            "Sum over all subarrays of min or max (monotonic stack, i − L times R − i)",
            "Pairs counting with sorting (sum of |a_i − a_j|)",
            "Contribution of each bit (pairwise XOR, AND, OR sums)",
            "Contribution in trees (edges: size × (n − size))",
            "Avoiding double counting (one owner per structure, strict on one side)",
            "Overflow and modular answers",
        ],
        brief=md("""
            - **Contribution technique:** instead of listing every subarray, pair or path and adding its value, ask how many of them each element (or bit, or edge) contributes to. Answer = Σ value × count.
            - Index i (0-based) of n lies in `(i + 1)(n − i)` subarrays, so the sum of all subarray sums is `Σ a[i](i + 1)(n − i)`.
            - **Subarray minimums:** `a[i]` is the minimum of `(i − L)(R − i)` subarrays, where L and R are the nearest smaller elements found with a monotonic stack.
            - **Pairs:** sort, then `a[i]` is the larger value in i pairs: `Σ|a_i − a_j| = Σ (a[i]·i − prefix)`.
            - **Bits:** with c ones at bit b, `c(n − c)` pairs have that bit in their XOR.
            - **Trees:** an edge cutting off a subtree of size s lies on `s(n − s)` paths.
            - **Trap:** equal values counted by two owners. Make one side strict, the other non-strict.
        """),
        deep=md("""
            ### Turn the sum around
            Brute force: for each structure (subarray, pair, subset, path), compute its value and add it. That's O(n²) or worse. Contribution: for each small piece (an element, a bit, an edge), count how many structures it affects and by how much, then sum. It's the same total, grouped by piece instead of by structure, and usually O(n) or O(n log n).

            ### Every subarray
            Index i is inside subarrays `[l, r]` with `l ≤ i ≤ r`: `i + 1` choices of l and `n − i` of r.

            ```cpp
            long long total = 0;
            for (int i = 0; i < n; i++) total += a[i] * (i + 1) * (n - i);
            // a = 1 2 3 -> 1·3 + 2·4 + 3·3 = 20
            ```

            ### Sum of subarray minimums (or maximums)
            `a[i]` is the minimum of `[l, r]` when no smaller element sits inside. Let L be the index of the previous element smaller than `a[i]` and R the next element smaller than **or equal to** it. Then l ranges over `(L, i]` and r over `[i, R)`, giving `(i − L)(R − i)` subarrays. Both arrays come from a monotonic stack in O(n):

            ```cpp
            stack<int> st;
            for (int i = 0; i < n; i++) {                    // previous strictly smaller
                while (!st.empty() && a[st.top()] >= a[i]) st.pop();
                L[i] = st.empty() ? -1 : st.top();
                st.push(i);
            }
            // clear st, then from the right: pop while a[top] > a[i] (next smaller or equal)
            ```

            The **asymmetric tie rule** is the whole trick. In `2 2`, the subarray `[2, 2]` has two minimum positions. With strict on the left and non-strict on the right, only one of them owns it. Strict on both sides counts it twice; non-strict on both counts it zero times. The same gives the sum of maximums, and "sum over subarrays of (max − min)" is the sum of maximums minus the sum of minimums.

            ### Pairs, after sorting
            Σ over pairs of `|a_i − a_j|`: after sorting, the element at position i is the larger one in exactly i pairs, so it adds `a[i]·i` and subtracts the sum of everything before it.

            ```cpp
            sort(a.begin(), a.end());
            long long total = 0, prefix = 0;
            for (int i = 0; i < n; i++) { total += a[i] * i - prefix; prefix += a[i]; }
            ```

            Sorting is allowed because the answer doesn't depend on the order of the input. The same idea gives "sum of max over all subsets": after sorting, `a[i]` is the maximum of exactly `2^i` subsets.

            ### Bits
            Pairwise XOR sum: bits are independent. For bit b with c ones among n numbers, exactly `c(n − c)` pairs have different bits there, and each adds `2^b`. AND needs both ones: `c(c − 1)/2` pairs. OR is all pairs minus those with both zeros. Cost O(n log V). For XOR over all subarrays, apply the same count to prefix XORs (a subarray's XOR is `p[r + 1] ^ p[l]`).

            ### Trees
            The sum of distances over all pairs of nodes: cut edge (parent, child) and the tree splits into the child's subtree (size s) and the rest (n − s). Every pair with one node on each side uses that edge once:

            ```cpp
            // after a DFS that fills sz[]
            for each edge (p, c): total += 1LL * sz[c] * (n - sz[c]) * w;
            ```

            One DFS, O(n). The same "which paths cross this edge" thought answers expected distances, the number of paths through a vertex, and many rerooting problems later.

            ### Avoiding double counting
            Give every structure exactly one owner: the leftmost minimum, the smallest index among equals, the edge nearest the root. Then check on small random inputs against a brute force; double counting shows up instantly in a stress test.

            ### Sizes and overflow
            Counts get large: `(i + 1)(n − i)` reaches 10¹⁰ for n = 2·10⁵, and times a value of 10⁹ that's 10¹⁹, past `long long`'s 9.2·10¹⁸. Such problems usually ask for the answer modulo a prime; reduce the count first, then multiply. Otherwise use `__int128`.

            Use it when: the question sums or counts something over all subarrays, pairs, subsets or paths, and n is too large to list them.
        """),
        interview=[
            card("How do you compute the sum of the minimums of all subarrays in O(n)?",
                 "For each i, find the previous strictly smaller element L and the next smaller-or-equal element R with monotonic stacks. `a[i]` is the minimum of `(i − L)(R − i)` subarrays, so add `a[i]` times that.",
                 twists=["What goes wrong if both stacks use strict comparisons?",
                         "Extend it to the sum over all subarrays of (max − min)."]),
            card("What is the sum of |a_i − a_j| over all pairs, and how fast can you get it?",
                 "Sort the array; the i-th element (0-based) is the larger of i pairs, so it adds `a[i]·i − (sum of the first i elements)`. O(n log n) for the sort, O(n) after it.",
                 twists=["Why is sorting allowed when the question is about pairs of the original array?"]),
            card("How do you find the sum of XOR over all pairs?",
                 "Handle each bit separately: if c numbers have bit b set, `c(n − c)` pairs differ there, each adding `2^b`. O(n · bits).",
                 twists=["Now the sum of AND over all pairs. What changes?"]),
            card("In a tree, how do you sum the distances between all pairs of nodes?",
                 "Each edge is used by every pair split by it: if the child side has s nodes, that's `s(n − s)` pairs. One DFS for subtree sizes, then sum over edges.",
                 twists=["How would you get the sum of distances from every single node (rerooting)?"]),
            card("The answer is a sum over 2·10⁵ subarrays of values up to 10⁹, with no modulus. Does `long long` suffice?",
                 "Not always: a single index can be in about 10¹⁰ subarrays, so one term can reach 10¹⁹, above 9.2·10¹⁸. Use `__int128`, or the problem will usually ask for a modulus.",
                 twists=["Where exactly should you reduce modulo p to stay safe?"], trap=True),
        ],
        checks=[
            predict("""
                vector<long long> a{1, 2, 3};
                long long n = a.size(), total = 0;
                for (long long i = 0; i < n; i++) total += a[i] * (i + 1) * (n - i);
                cout << total << "\\n";
                """, ["20", "14", "6", "18"], 0, "Subarray sums 1, 2, 3, 3, 5, 6 add to 20; the formula counts each element's share."),
            predict("""
                vector<long long> a{3, 1, 2, 2};
                int n = a.size();
                vector<int> L(n), R(n);
                stack<int> st;
                for (int i = 0; i < n; i++) {
                    while (!st.empty() && a[st.top()] >= a[i]) st.pop();
                    L[i] = st.empty() ? -1 : st.top();
                    st.push(i);
                }
                while (!st.empty()) st.pop();
                for (int i = n - 1; i >= 0; i--) {
                    while (!st.empty() && a[st.top()] > a[i]) st.pop();
                    R[i] = st.empty() ? n : st.top();
                    st.push(i);
                }
                long long total = 0;
                for (int i = 0; i < n; i++) total += a[i] * (i - L[i]) * (R[i] - i);
                cout << total << "\\n";
                """, ["15", "17", "13", "8"], 0,
                    "The ten subarray minimums add to 15. The [2, 2] subarray is owned by one of the 2s only."),
            predict("""
                vector<long long> a{4, 1, 7, 3};
                sort(a.begin(), a.end());
                long long total = 0, prefix = 0;
                for (int i = 0; i < 4; i++) { total += a[i] * i - prefix; prefix += a[i]; }
                cout << total << "\\n";
                """, ["19", "15", "12", "24"], 0, "Sorted 1 3 4 7; the six differences are 2 3 6 1 4 3."),
            predict("""
                int n = 5;
                vector<vector<int>> g(n);
                for (auto [u, v] : vector<pair<int,int>>{{0, 1}, {0, 2}, {2, 3}, {2, 4}}) { g[u].push_back(v); g[v].push_back(u); }
                vector<long long> sz(n, 1);
                long long total = 0;
                auto dfs = [&](auto&& self, int v, int p) -> void {
                    for (int u : g[v]) if (u != p) { self(self, u, v); sz[v] += sz[u]; total += sz[u] * (n - sz[u]); }
                };
                dfs(dfs, 0, -1);
                cout << total << "\\n";
                """, ["18", "10", "16", "20"], 0,
                    "Three leaf edges carry 1·4 pairs each and edge 0-2 carries 3·2: 12 + 6 = 18."),
            review("An AI computes the sum of subarray minimums. On arrays with repeated values the answer is too big. Which line is wrong?", """
                for (int i = 0; i < n; i++) {
                    while (!st.empty() && a[st.top()] >= a[i]) st.pop();   // previous smaller
                    L[i] = st.empty() ? -1 : st.top(); st.push(i);
                }
                // st cleared
                for (int i = n - 1; i >= 0; i--) {
                    while (!st.empty() && a[st.top()] >= a[i]) st.pop();   // next smaller
                    R[i] = st.empty() ? n : st.top(); st.push(i);
                }
                """, ["Line 7: both sides are strict, so a subarray with two equal minimums is counted twice; pop on `>` here",
                      "Line 2: should pop on `<=`",
                      "Line 3: L should default to 0",
                      "Nothing is wrong"], 0,
                   "One side must stop at equal values so that each subarray has exactly one owner."),
            concept("Index i of an array of length n (0-based) lies in how many subarrays?",
                    ["(i + 1) · (n − i)", "n − i", "i · (n − i)", "n(n + 1) / 2"], 0,
                    "Choose a left end from 0..i and a right end from i..n − 1."),
            scenario("A quiz app needs the sum, over all non-empty subsets of 2·10⁵ scores, of the best score in the subset, modulo 10⁹ + 7. How do you do it?",
                     ["Sort ascending; the i-th score is the maximum of 2^i subsets, so add score · 2^i mod p",
                      "Enumerate subsets with bitmasks",
                      "Two pointers over the sorted scores",
                      "A segment tree over the scores"], 0,
                     "Each score's contribution is the number of subsets where it's the largest: any subset of the smaller ones, plus itself."),
            fill("Fill in the per-bit count so this prints the sum of XOR over all pairs of 1 2 3 4 (prints 24).", """
                vector<int> a{1, 2, 3, 4};
                long long n = a.size(), ans = 0;
                for (int b = 0; b < 30; b++) {
                    long long ones = 0;
                    for (int x : a) ones += x >> b & 1;
                    ans += (1LL << b) * ____;
                }
                cout << ans << "\\n";
                """, ["ones * (n - ones)", "ones * ones", "ones", "ones * (ones - 1) / 2"], 0,
                 "A pair contributes bit b to its XOR exactly when one number has it and the other doesn't.", expect="24"),
            order("Put the lines in order: the sum of |a_i − a_j| over all pairs of 5 2 9 (prints 14).", [
                "vector<long long> a{5, 2, 9};",
                "sort(a.begin(), a.end());",
                "long long total = 0, prefix = 0;",
                "for (int i = 0; i < 3; i++) {",
                "    total += a[i] * i - prefix;",
                "    prefix += a[i];",
                "}",
                "cout << total << \"\\n\";",
            ], "Sort first; each element adds its value times the count before it, minus their sum, and only then joins the prefix.", expect="14"),
            concept("Why must 'sum of subarray minimums' use strict comparison on one side and non-strict on the other?",
                    ["So each subarray with several equal minimums is assigned to exactly one of them",
                     "To make the stack faster",
                     "Because the minimum must be unique in every array",
                     "It doesn't matter; both give the same answer"], 0,
                    "Strict on both sides double counts; non-strict on both sides counts zero times."),
            review("An AI sums the sums of all subarrays for n ≤ 2·10⁵, 0 ≤ a[i] ≤ 10⁹, with no modulus. It is wrong on the largest test. Why?", """
                long long total = 0;
                for (int i = 0; i < n; i++)
                    total += a[i] * (i + 1) * (n - i);    // a is vector<long long>
                """, ["The true answer can exceed 9.2·10¹⁸; one term alone reaches about 10¹⁹, so use __int128",
                      "Line 3: should be i * (n - i)",
                      "Line 2: the loop should start at 1",
                      "Nothing is wrong"], 0,
                   "(i + 1)(n − i) is up to 10¹⁰; times 10⁹ overflows long long."),
            concept("Sum of distances between all pairs in a tree of n nodes: which quantity per edge do you add?",
                    ["size of the child's subtree × (n − that size)", "the depth of the child", "the degree of the parent", "n − 1"], 0,
                    "Every pair with one node on each side of the edge uses it exactly once."),
        ],
        hook=hook(
            "Counting by contribution is how a cricket team splits a prize: instead of replaying every match to see who was in it, count how many matches each player played and pay per match.",
            "Ask how many answers each piece is part of; sum value times count, with one owner per structure.",
        ),
    ),
]

MEDIA = {
    "cp-gs-binary-search": [
        diagram(
            "First true with two sentinels",
            "ok(x) flips once from false to true. lo always sits on a false value and hi on a true one; when they are neighbours, hi is the answer.",
            [
                box("lo", "lo: ok = false", 0, 0, "never evaluated at start", "muted"),
                box("f", "false false false", 1, 0, "too small", "muted"),
                box("mid", "mid = lo + (hi-lo)/2", 2, 0, "test ok(mid)", "accent"),
                box("t", "true true true", 3, 0, "big enough", "object"),
                box("hi", "hi: ok = true", 4, 0, "ends as the first true", "name"),
                box("rule", "ok(mid)? hi = mid", 2, 1, "else lo = mid", "plain"),
            ],
            [arrow("mid", "rule"), arrow("rule", "lo", "false", dashed=True), arrow("rule", "hi", "true", dashed=True)],
        ),
    ],
    "cp-gs-two-pointers": [
        diagram(
            "A sliding window kept valid",
            "The right pointer adds one element; the left pointer moves forward only while the window breaks the rule. Neither ever moves back, so the total work is O(n).",
            [
                box("out", "dropped", 0, 0, "left of l", "muted"),
                box("l", "l", 1, 0, "first index kept", "name"),
                box("win", "window [l, r]", 2, 0, "counts kept here", "accent"),
                box("r", "r", 3, 0, "newest element", "name"),
                box("next", "not read yet", 4, 0, "right of r", "muted"),
                box("cnt", "adds r - l + 1", 2, 1, "good windows ending at r", "object"),
            ],
            [arrow("r", "win", "extend"), arrow("l", "out", "shrink while bad"), arrow("win", "cnt")],
        ),
    ],
    "cp-gs-meet-middle": [
        diagram(
            "Meet in the middle for n = 40",
            "Each half lists its 2^20 subset sums. Sort one list, then for every sum x from the other look up the partner range T - x. About 2·10^7 steps instead of 10^12.",
            [
                box("all", "40 items", 2, 0, "2^40 subsets: too many", "muted"),
                box("a", "first 20 items", 1, 1, "2^20 sums", "object"),
                box("b", "last 20 items", 3, 1, "2^20 sums", "object"),
                box("sa", "list L", 1, 2, "any order", "plain"),
                box("sb", "list R, sorted", 3, 2, "binary search here", "plain"),
                box("join", "x + y <= T", 2, 3, "two pointers or bounds", "accent"),
            ],
            [arrow("all", "a"), arrow("all", "b"), arrow("a", "sa"), arrow("b", "sb"),
             arrow("sa", "join"), arrow("sb", "join")],
        ),
    ],
    "cp-gs-sweep": [
        diagram(
            "Events for [1,4) and [4,7)",
            "Each interval becomes a +1 and a -1. At x = 4 the end is processed before the start, so the running count never reaches 2: half-open intervals that touch don't overlap.",
            [
                box("e1", "x=1: +1", 0, 0, "count 1", "accent"),
                box("e2", "x=4: -1", 1, 0, "count 0 (end first)", "muted"),
                box("e3", "x=4: +1", 2, 0, "count 1", "accent"),
                box("e4", "x=7: -1", 3, 0, "count 0", "muted"),
                box("max", "max count = 1", 4, 0, "one room is enough", "object"),
                box("closed", "closed [1,4] [4,7]", 1, 1, "starts first: count 2", "plain"),
            ],
            [arrow("e1", "e2"), arrow("e2", "e3", "same x"), arrow("e3", "e4"), arrow("e4", "max"),
             arrow("e2", "closed", "other tie order", dashed=True)],
        ),
    ],
}

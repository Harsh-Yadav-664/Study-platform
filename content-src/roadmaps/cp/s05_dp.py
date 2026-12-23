from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 5,
    "id": "cp-dp",
    "title": "Dynamic programming for contests",
    "goal": "Recognise DP families fast and apply the standard optimisations.",
}

TOPICS = [
    topic(
        "cp-dp-classic", "Classic DP refresher: knapsack, LIS, LCS, grids", "core", 3, 5, 22,
        covers=[
            "State, transition, base case, answer",
            "0/1 and unbounded knapsack (loop direction)",
            "LIS in O(n log n) with lower_bound",
            "LCS and edit distance",
            "Grid paths with obstacles, modulo a prime",
            "Iterative DP to avoid stack overflow",
            "Rolling rows when memory is tight",
        ],
        brief=md("""
            - Every DP is four decisions: **state** (what a cell means), **transition**, **base case**, **answer cell**. Say the state in one sentence before coding.
            - **0/1 knapsack** in one array: loop capacity **downwards** (`for c = W..w`) so each item is used once. **Unbounded**: loop **upwards**.
            - **LIS in O(n log n):** keep `tails`; for each x, `lower_bound` (strict) or `upper_bound` (non-decreasing) and overwrite. `tails.size()` is the length, not the sequence.
            - **LCS** and **edit distance** are `dp[i][j]` over prefixes: O(nm) time, two rows of memory if you only need the value.
            - **Grid paths**: `dp[r][c] = dp[r-1][c] + dp[r][c-1]` mod p, zero on blocked cells.
            - Prefer loops to recursion when the depth can reach 10⁵-10⁶.
            - **Trap:** looping capacity upwards in 0/1 knapsack silently reuses items.
        """),
        deep=md("""
            ### The four decisions
            1. **State:** `dp[i][c]` = best value using the first i items with capacity c.
            2. **Transition:** skip item i, or take it if it fits.
            3. **Base:** `dp[0][c] = 0`.
            4. **Answer:** `dp[n][W]`, plus a fill order where every input is ready first.

            In contests, getting the state right is most of the work. If a state needs a list or a set, it's too big; look for what really matters (a count, a last element, a remainder).

            ### Knapsack and the loop direction
            With one array, the direction of the capacity loop decides whether an item can repeat:

            ```cpp
            vector<long long> dp(W + 1, 0);
            for (auto [w, v] : items)
                for (int c = W; c >= w; c--)          // downwards: 0/1, each item once
                    dp[c] = max(dp[c], dp[c - w] + v);
            // for (int c = w; c <= W; c++)            // upwards: unbounded, item reused
            ```

            Downwards, `dp[c - w]` still holds the value from before this item. Upwards, it may already include this item, so the item is taken again. The same split appears in counting: with coins in the outer loop and amounts inner, you count **combinations**; with amounts outer and coins inner, you count **orders** (sequences).

            Complexity is O(nW): fine for nW ≤ 10⁸, hopeless for W = 10⁹. When weights are huge but values are small, swap the roles: `dp[v]` = minimum weight to reach value v.

            ### LIS in O(n log n)
            `tails[k]` = the smallest possible last element of an increasing subsequence of length k + 1. It stays sorted, so each new x replaces the first element that is not smaller:

            ```cpp
            vector<int> tails;
            for (int x : a) {
                auto it = lower_bound(tails.begin(), tails.end(), x);   // upper_bound for non-decreasing
                if (it == tails.end()) tails.push_back(x); else *it = x;
            }
            // tails.size() is the LIS length
            ```

            `tails` is not a valid subsequence. To print one, store for each element the index it extended (`parent`) and the position it took, then walk back from the last length.

            ### LCS and edit distance
            Both compare prefixes `a[0..i)` and `b[0..j)`:

            - LCS: equal last characters give `dp[i-1][j-1] + 1`, otherwise `max(dp[i-1][j], dp[i][j-1])`.
            - Edit distance: `min(dp[i-1][j] + 1, dp[i][j-1] + 1, dp[i-1][j-1] + (a[i-1] != b[j-1]))`, with `dp[i][0] = i`, `dp[0][j] = j`.

            For "cricket" and "critic" the LCS is 4 ("cric") and the edit distance is 4. Row i reads only row i - 1, so two rows of length m + 1 are enough when you need only the number. With n = m = 10⁴ that's 80 KB instead of 400 MB.

            ### Grid paths
            Moves go right or down, some cells are blocked, and the count is taken mod 10⁹+7:

            ```cpp
            dp[0][0] = (g[0][0] == '.');
            for (int r = 0; r < R; r++)
                for (int c = 0; c < C; c++) {
                    if (g[r][c] == '#') { dp[r][c] = 0; continue; }
                    if (r) dp[r][c] = (dp[r][c] + dp[r - 1][c]) % MOD;
                    if (c) dp[r][c] = (dp[r][c] + dp[r][c - 1]) % MOD;
                }
            ```

            Row-major order guarantees the cell above and the cell to the left are done.

            ### Recursion depth
            A memoised recursion on a chain of 10⁶ states goes 10⁶ calls deep. Each frame costs tens of bytes or more, and the default Linux stack is 8 MB; some judges raise it, some don't. Contest habit: write top-down to find the recurrence, then submit it bottom-up when the depth can be large. Bottom-up also tends to be faster because it has no call overhead and walks memory in order.

            ### Limits that tell you the DP
            | limits | typical state |
            |---|---|
            | n, W ≤ 5000 | `dp[i][c]`, O(nW) |
            | n ≤ 2·10⁵, LIS-like | O(n log n) with binary search |
            | two strings ≤ 5000 | `dp[i][j]`, maybe two rows |
            | grid ≤ 2000 × 2000 | `dp[r][c]` in row order |

            Use it when: a problem builds an answer choice by choice and the brute-force recursion repeats the same arguments.
        """),
        interview=[
            card("Why does 0/1 knapsack loop capacity downwards when using one array?",
                 "Going down, `dp[c - w]` still holds the value from before the current item, so the item is counted at most once. Going up, `dp[c - w]` may already include it, which turns the code into unbounded knapsack.",
                 twists=["You swap the loops and the answer gets bigger on some tests. What happened?",
                         "Which direction counts coin combinations and which counts orders?"]),
            card("How does the O(n log n) LIS work, and what does `tails` hold?",
                 "`tails[k]` is the smallest last value of any increasing subsequence of length k + 1; it stays sorted, so each element does one binary search and overwrites. Its size is the LIS length, but it is not itself a subsequence.",
                 twists=["Which binary search gives the longest non-decreasing subsequence?", "How do you print an actual LIS?"], trap=True),
            card("Edit distance with n = m = 10⁴ and a 256 MB limit: how do you fit it?",
                 "The full table is 10⁸ cells (400 MB as int). Each row needs only the previous one, so keep two rows; that's O(m) memory and still O(nm) time.",
                 twists=["Now the interviewer also wants the actual edits. What changes? (Hirschberg, or store direction bits.)"]),
            card("Knapsack with W = 10⁹ but n ≤ 100 and values ≤ 1000. What do you do?",
                 "Flip the state: `dp[v]` = minimum weight to reach total value v, over v ≤ 10⁵. The answer is the largest v with `dp[v] ≤ W`.",
                 twists=["What if both weights and values are huge but n ≤ 40?"]),
            card("When should you avoid top-down DP in a contest?",
                 "When the recursion depth can reach 10⁵-10⁶ (stack overflow risk) or the constant factor matters. Find the recurrence top-down, then write it bottom-up in an order where every input is ready.",
                 twists=["Name a DP where top-down is clearly better.", "What breaks if you fill a 2D table in the wrong order?"]),
        ],
        checks=[
            predict("""
                vector<pair<int,int>> items{{3, 5}, {4, 6}};
                int W = 6;
                vector<int> one(W + 1, 0), many(W + 1, 0);
                for (auto [w, v] : items) {
                    for (int c = W; c >= w; c--) one[c] = max(one[c], one[c - w] + v);
                    for (int c = w; c <= W; c++) many[c] = max(many[c], many[c - w] + v);
                }
                cout << one[W] << " " << many[W] << "\\n";
                """, ["6 10", "10 6", "6 6", "11 11"], 0,
                    "Downwards each item is used at most once (best is the single item worth 6). Upwards the weight-3 item is taken twice: 10."),
            fill("Fill in the loop header so this is 0/1 knapsack (prints 6).", """
                vector<pair<int,int>> items{{3, 5}, {4, 6}};
                int W = 6;
                vector<int> dp(W + 1, 0);
                for (auto [w, v] : items)
                    for (____)
                        dp[c] = max(dp[c], dp[c - w] + v);
                cout << dp[W] << "\\n";
                """, ["int c = W; c >= w; c--", "int c = w; c <= W; c++", "int c = W - 1; c >= w; c--"], 0,
                 "Downwards keeps each item single. Upwards reuses the weight-3 item (10); starting at W - 1 never fills dp[W] (0).", expect="6"),
            predict("""
                vector<int> a{2, 2, 3, 1, 3};
                vector<int> strict, nondec;
                for (int x : a) {
                    auto it = lower_bound(strict.begin(), strict.end(), x);
                    if (it == strict.end()) strict.push_back(x); else *it = x;
                    auto jt = upper_bound(nondec.begin(), nondec.end(), x);
                    if (jt == nondec.end()) nondec.push_back(x); else *jt = x;
                }
                cout << strict.size() << " " << nondec.size() << "\\n";
                """, ["2 4", "4 2", "3 4", "2 3"], 0,
                    "Strictly increasing: 2, 3. Non-decreasing: 2, 2, 3, 3. upper_bound lets equal values extend the sequence."),
            predict("""
                vector<int> a{4, 5, 6, 1};
                vector<int> tails;
                for (int x : a) {
                    auto it = lower_bound(tails.begin(), tails.end(), x);
                    if (it == tails.end()) tails.push_back(x); else *it = x;
                }
                for (int x : tails) cout << x << " ";
                cout << "\\n";
                """, ["1 5 6", "4 5 6", "1", "1 4 5 6"], 0,
                    "The length 3 is right, but 1 5 6 is not a subsequence: the 1 comes last in the input. The real LIS is 4 5 6.",
                    prompt="What does this print? (Watch what `tails` holds.)"),
            predict("""
                string a = "cricket", b = "critic";
                int n = a.size(), m = b.size();
                vector<int> prev(m + 1), cur(m + 1);
                for (int j = 0; j <= m; j++) prev[j] = j;
                for (int i = 1; i <= n; i++) {
                    cur[0] = i;
                    for (int j = 1; j <= m; j++)
                        cur[j] = min({prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1])});
                    swap(prev, cur);
                }
                cout << prev[m] << "\\n";
                """, ["4", "3", "2", "5"], 0,
                    "Two rows give the same edit distance as the full table. After the final swap, `prev` holds the last row."),
            predict("""
                vector<string> g{"....", ".#..", "...."};
                const int MOD = 1e9 + 7;
                int R = g.size(), C = g[0].size();
                vector<vector<long long>> dp(R, vector<long long>(C, 0));
                dp[0][0] = 1;
                for (int r = 0; r < R; r++)
                    for (int c = 0; c < C; c++) {
                        if (g[r][c] == '#') { dp[r][c] = 0; continue; }
                        if (r) dp[r][c] = (dp[r][c] + dp[r - 1][c]) % MOD;
                        if (c) dp[r][c] = (dp[r][c] + dp[r][c - 1]) % MOD;
                    }
                cout << dp[R - 1][C - 1] << "\\n";
                """, ["4", "10", "6", "3"], 0,
                    "Without the block there would be C(5,2) = 10 paths; the 6 through the blocked cell are gone."),
            predict("""
                vector<int> coins{1, 2};
                int S = 3;
                vector<long long> comb(S + 1, 0), seq(S + 1, 0);
                comb[0] = seq[0] = 1;
                for (int c : coins)
                    for (int s = c; s <= S; s++) comb[s] += comb[s - c];
                for (int s = 1; s <= S; s++)
                    for (int c : coins) if (s >= c) seq[s] += seq[s - c];
                cout << comb[S] << " " << seq[S] << "\\n";
                """, ["2 3", "3 2", "2 2", "3 3"], 0,
                    "Coins outside counts {1,1,1} and {1,2}: 2 combinations. Amounts outside counts orders: 1+1+1, 1+2, 2+1."),
            review("An AI wrote this 0/1 knapsack for a contest. It passes the sample but fails. What's wrong?", """
                vector<long long> dp(W + 1, 0);
                for (int i = 0; i < n; i++)
                    for (int c = w[i]; c <= W; c++)
                        dp[c] = max(dp[c], dp[c - w[i]] + v[i]);
                cout << dp[W] << "\\n";
                """, ["Line 3: the upward loop lets an item be taken many times; loop c from W down to w[i]",
                      "Line 1: dp must start at -infinity", "Line 4: should be min, not max", "Nothing is wrong"], 0,
                   "Upwards, dp[c - w[i]] may already include item i. That is unbounded knapsack."),
            review("An AI memoised this DP on n ≤ 10⁶ positions. It works locally on small tests and crashes on the judge. Why?", """
                long long memo[1000005];
                bool seen[1000005];
                long long best(int i) {
                    if (i >= n) return 0;
                    if (seen[i]) return memo[i];
                    seen[i] = true;
                    return memo[i] = max(best(i + 1), a[i] + best(i + 2));
                }
                """, ["Line 7: the recursion goes about 10⁶ calls deep and can overflow the stack; fill it bottom-up",
                      "Line 1: global arrays are too slow", "Line 5: memo should be checked after the recursive calls",
                      "Line 7: max should be min"], 0,
                   "best(0) calls best(1), which calls best(2), ... before anything returns. A loop from i = n - 1 down to 0 does the same work with no stack."),
            scenario("LCS of two strings of length 2·10⁴, only the length is needed, memory limit 256 MB. Your full `int dp[20001][20001]` gets MLE. What's the fix?",
                     ["Keep two rows of length m + 1; each row only reads the previous one", "Use long long instead of int",
                      "Switch to recursion with memoisation", "Sort both strings first"], 0,
                     "4·10⁸ ints is 1.6 GB. Two rows are 160 KB and the time stays O(nm)."),
            concept("Which statement about the `tails` array in O(n log n) LIS is true?",
                    ["Its size equals the LIS length", "It is always a valid longest subsequence",
                     "It must be re-sorted after each insertion", "It works only for distinct values"], 0,
                    "tails stays sorted by construction and its length is the answer; recovering the sequence needs parent links."),
            order("Put the lines in order: LCS length of two strings with a full table (prints 3).", [
                "string a = \"mumbai\", b = \"bombay\";",
                "int n = a.size(), m = b.size();",
                "vector<vector<int>> dp(n + 1, vector<int>(m + 1, 0));",
                "for (int i = 1; i <= n; i++)",
                "    for (int j = 1; j <= m; j++)",
                "        dp[i][j] = a[i - 1] == b[j - 1] ? dp[i - 1][j - 1] + 1 : max(dp[i - 1][j], dp[i][j - 1]);",
                "cout << dp[n][m] << \"\\n\";",
            ], "Strings, sizes, a zeroed table (row 0 and column 0 are the empty-prefix base), the two loops, then the answer cell.", expect="3"),
        ],
        hook=hook(
            "A DP table is a railway timetable built station by station: you never recompute how to reach Pune; you look up the fastest arrival there and add one more leg.",
            "State in a sentence, fill in an order where inputs are ready, read the answer cell.",
        ),
    ),
    topic(
        "cp-dp-bitmask", "Bitmask DP", "interview", 3, 5, 25,
        covers=[
            "States over subsets: masks as sets",
            "Travelling salesman in O(2ⁿ n²)",
            "Assignment problems in O(2ⁿ n) using popcount",
            "Iterating submasks in O(3ⁿ) total",
            "Profile (broken profile) DP on grids",
            "Memory limits for 2ⁿ states",
        ],
        brief=md("""
            - A **mask** is a set of up to ~20 items: bit i set means item i is in. `mask | 1 << i` adds, `mask >> i & 1` tests, `__builtin_popcount(mask)` counts.
            - **TSP:** `dp[mask][v]` = cheapest path that visits exactly `mask` and ends at v. 2ⁿ·n states, n transitions each: O(2ⁿ n²), fine for n ≤ 16-18.
            - **Assignment:** `dp[mask]` with person number `popcount(mask)` choosing next: O(2ⁿ n).
            - **Submasks:** `for (s = m; s; s = (s - 1) & m)`. Over all m this totals **3ⁿ**, not 4ⁿ.
            - **Profile DP:** sweep a grid cell by cell or column by column; the mask is the "frontier" of cells already covered.
            - Memory: `long long dp[1 << 20][20]` is 160 MB. Use `int`, drop a dimension, or roll.
            - **Trap:** `for (s = m; s >= 0; s = (s - 1) & m)` never ends: `(0 - 1) & m` is m again.
        """),
        deep=md("""
            ### Seeing a bitmask DP
            The limits say it: n ≤ 20 with "choose an order", "visit all", "assign each" or "split into groups". The state is the set of things already used, as an int. Masks only grow by adding bits, and adding a bit makes the number bigger, so **looping masks in increasing order** is a valid fill order.

            Useful operations:

            ```cpp
            int has = mask >> i & 1;            // is i in?
            int with = mask | 1 << i;           // add i
            int without = mask & ~(1 << i);     // remove i
            int low = mask & -mask;             // lowest set bit as a value
            int cnt = __builtin_popcount(mask); // size; popcountll for 64-bit
            ```

            ### Travelling salesman (shortest Hamiltonian cycle)
            A delivery rider leaves the depot (city 0), visits every drop once and returns.

            ```cpp
            const long long INF = 1e18;
            vector<vector<long long>> dp(1 << n, vector<long long>(n, INF));
            dp[1][0] = 0;                                   // visited {0}, standing at 0
            for (int mask = 1; mask < (1 << n); mask++)
                for (int v = 0; v < n; v++) {
                    if (dp[mask][v] == INF) continue;
                    for (int u = 0; u < n; u++) if (!(mask >> u & 1))
                        dp[mask | 1 << u][u] = min(dp[mask | 1 << u][u], dp[mask][v] + d[v][u]);
                }
            long long best = INF;
            for (int v = 1; v < n; v++) best = min(best, dp[(1 << n) - 1][v] + d[v][0]);
            ```

            2ⁿ·n states with n moves each gives O(2ⁿ n²): about 1.7·10⁷ for n = 16, 8.5·10⁷ for n = 18 and 4·10⁸ for n = 20 (tight). Masks without bit 0 are never reached here, so you can skip them or drop city 0 from the mask to halve the work.

            ### Assignment in O(2ⁿ n)
            n people, n jobs, `cost[p][j]`. Give jobs to people in order 0, 1, 2, ...; then the mask of used jobs already tells you who is next: person `popcount(mask)`.

            ```cpp
            vector<int> dp(1 << n, INT_MAX);
            dp[0] = 0;
            for (int mask = 0; mask < (1 << n); mask++) {
                if (dp[mask] == INT_MAX) continue;
                int p = __builtin_popcount(mask);
                if (p == n) continue;
                for (int j = 0; j < n; j++) if (!(mask >> j & 1))
                    dp[mask | 1 << j] = min(dp[mask | 1 << j], dp[mask] + cost[p][j]);
            }
            ```

            Fixing the order removes a whole dimension. The same trick works whenever the "who" can be read off the mask.

            ### Submasks and the 3ⁿ bound
            Partition problems ("split the n friends into groups, each group has a cost") use `dp[mask] = min over submask s of dp[mask ^ s] + cost[s]`.

            ```cpp
            for (int s = mask; s > 0; s = (s - 1) & mask) { ... }
            ```

            `(s - 1) & mask` removes the lowest set bit of s and turns on every lower bit that is in mask, so it steps down through all submasks in decreasing order. Summed over all masks the work is 3ⁿ: each element is either outside mask, in mask but not s, or in s. For n = 16 that's 4.3·10⁷; for n = 20, 3.5·10⁹ is too slow. To avoid counting a partition once per order of its groups, force the group s to contain the lowest bit of mask.

            ### Profile DP on grids
            Count ways to tile a 3 × 4 grid with dominoes (answer 11). Sweep column by column. The mask says which cells of the **next** column are already covered by horizontal dominoes sticking out of this one. For each column and incoming mask, fill the free cells row by row: a vertical domino covers two free cells here, a horizontal one sets a bit in the outgoing mask. Blocked ("broken") cells are just bits already set. The cleaner version processes **one cell at a time**, so each step has only two or three choices and the total is O(R·C·2^R), with R the shorter side.

            ### Memory
            | state | n = 20 | bytes |
            |---|---|---|
            | `int dp[1 << 20]` | 10⁶ | 4 MB |
            | `int dp[1 << 20][20]` | 2·10⁷ | 80 MB |
            | `long long dp[1 << 20][20]` | 2·10⁷ | 160 MB |

            At n = 24 even one `int` per (mask, v) is 1.6 GB. That usually means a different idea: meet in the middle, or a state without the "last" dimension.

            Use it when: n ≤ 20 and the answer depends on which items are used, not just how many.
        """),
        interview=[
            card("Why is TSP with bitmask DP O(2ⁿ n²) and how large can n be?",
                 "There are 2ⁿ·n states (visited set, current city) and each tries n next cities. With about 10⁸ simple steps a second, n ≈ 16-18 is comfortable and 20 is borderline.",
                 twists=["How much memory does the table take for n = 20 with long long?", "How do you also print the route?"]),
            card("How do you solve the assignment problem in O(2ⁿ n) instead of O(2ⁿ n²)?",
                 "Assign people in a fixed order; the person whose turn it is equals `popcount(mask)`, so the state is just the mask of used jobs and each state tries n jobs.",
                 twists=["Which other DPs let you read 'who is next' from the mask?"]),
            card("Why does iterating all submasks of all masks cost 3ⁿ?",
                 "Each element is in one of three states for a (mask, submask) pair: not in the mask, in the mask but not the submask, or in both. So there are exactly 3ⁿ pairs.",
                 twists=["Is the empty submask visited by `for (s = m; s; s = (s - 1) & m)`?", "Write a loop that does include 0 without looping forever."], trap=True),
            card("What is broken profile DP?",
                 "A DP that sweeps a grid and keeps, as a bitmask, which cells on the frontier between processed and unprocessed parts are already filled. Tilings and placement-with-adjacency problems use it, with blocked cells as pre-set bits.",
                 twists=["Why put the shorter side of the grid into the mask?"]),
            card("Your bitmask DP needs n = 25. What do you consider?",
                 "2²⁵ masks times anything is too much memory or time, so look for meet in the middle (split into two halves of ~12), a state without the extra dimension, or structure (independent groups, small degree) that shrinks the space.",
                 twists=["Is 2²⁵ bools alone a problem? (32 MB: usually fine.)"]),
        ],
        checks=[
            predict("""
                int n = 4;
                vector<vector<int>> d{{0, 4, 9, 5}, {4, 0, 3, 7}, {9, 3, 0, 2}, {5, 7, 2, 0}};
                const int INF = 1e9;
                vector<vector<int>> dp(1 << n, vector<int>(n, INF));
                dp[1][0] = 0;
                for (int mask = 1; mask < (1 << n); mask++)
                    for (int v = 0; v < n; v++) if (dp[mask][v] < INF)
                        for (int u = 0; u < n; u++) if (!(mask >> u & 1))
                            dp[mask | 1 << u][u] = min(dp[mask | 1 << u][u], dp[mask][v] + d[v][u]);
                int best = INF;
                for (int v = 1; v < n; v++) best = min(best, dp[(1 << n) - 1][v] + d[v][0]);
                cout << best << "\\n";
                """, ["14", "22", "24", "10"], 0,
                    "The best tour is 0-1-2-3-0: 4 + 3 + 2 + 5 = 14."),
            predict("""
                int m = 0b1011;
                for (int s = m; s; s = (s - 1) & m) cout << s << " ";
                cout << "\\n";
                """, ["11 10 9 8 3 2 1", "11 10 9 8 3 2 1 0", "1 2 3 8 9 10 11", "11 9 3 1"], 0,
                    "Submasks come out in decreasing order, and the loop stops before the empty set."),
            predict("""
                int n = 4;
                long long total = 0;
                for (int m = 0; m < (1 << n); m++)
                    for (int s = m; ; s = (s - 1) & m) {
                        total++;
                        if (s == 0) break;
                    }
                cout << total << "\\n";
                """, ["81", "256", "64", "16"], 0,
                    "Including the empty submask, the count is 3⁴ = 81: each element is out, in m only, or in s."),
            predict("""
                vector<vector<int>> cost{{7, 3, 9}, {2, 6, 4}, {5, 8, 1}};
                int n = 3;
                vector<int> dp(1 << n, INT_MAX);
                dp[0] = 0;
                for (int mask = 0; mask < (1 << n); mask++) {
                    if (dp[mask] == INT_MAX) continue;
                    int p = __builtin_popcount(mask);
                    if (p == n) continue;
                    for (int j = 0; j < n; j++) if (!(mask >> j & 1))
                        dp[mask | 1 << j] = min(dp[mask | 1 << j], dp[mask] + cost[p][j]);
                }
                cout << dp[(1 << n) - 1] << "\\n";
                """, ["6", "14", "8", "3"], 0,
                    "Person 0 takes job 1 (3), person 1 job 0 (2), person 2 job 2 (1): total 6."),
            predict("""
                int m = 12;
                cout << __builtin_popcount(13) << " " << (13 & -13) << " " << __builtin_ctz(m) << "\\n";
                """, ["3 1 2", "3 13 2", "2 1 3", "3 1 3"], 0,
                    "13 = 1101 has three bits; its lowest set bit is 1; 12 = 1100 has two trailing zeros."),
            predict("""
                int R = 3, C = 4;
                vector<long long> dp(1 << R, 0), nd(1 << R);
                dp[0] = 1;
                auto go = [&](auto& self, int r, int cur, int nxt, long long ways) -> void {
                    if (r == R) { nd[nxt] += ways; return; }
                    if (cur >> r & 1) { self(self, r + 1, cur, nxt, ways); return; }
                    self(self, r + 1, cur, nxt | 1 << r, ways);
                    if (r + 1 < R && !(cur >> (r + 1) & 1)) self(self, r + 2, cur, nxt, ways);
                };
                for (int c = 0; c < C; c++) {
                    fill(nd.begin(), nd.end(), 0);
                    for (int m = 0; m < (1 << R); m++) if (dp[m]) go(go, 0, m, 0, dp[m]);
                    swap(dp, nd);
                }
                cout << dp[0] << "\\n";
                """, ["11", "5", "36", "0"], 0,
                    "Column-by-column profile DP: a 3 × 4 grid has 11 domino tilings. The final mask must be 0 (nothing sticks out past the last column).",
                    prompt="Profile DP counting domino tilings of a 3 × 4 grid. What does it print?"),
            review("An AI wrote this to visit every submask of m, including the empty one. What happens?", """
                int m = 0b101;
                for (int s = m; s >= 0; s = (s - 1) & m) {
                    process(s);
                }
                """, ["Line 2: after s = 0, (0 - 1) & m is m again, so the loop never ends",
                      "Line 2: it skips the submask m itself", "Line 2: it visits non-submasks like 0b010",
                      "Nothing is wrong"], 0,
                   "-1 has every bit set, so (s - 1) & m wraps back to m. Loop forever with a break after handling s == 0."),
            review("An AI's TSP gives wrong answers. The transition is right. What's wrong with the loops?", """
                for (int v = 0; v < n; v++)
                    for (int mask = 1; mask < (1 << n); mask++) {
                        if (dp[mask][v] == INF) continue;
                        for (int u = 0; u < n; u++) if (!(mask >> u & 1))
                            dp[mask | 1 << u][u] = min(dp[mask | 1 << u][u], dp[mask][v] + d[v][u]);
                    }
                """, ["Lines 1-2: v is outermost, so dp[mask][v] is read before paths ending at a later v reach it; loop mask outermost",
                      "Line 4: u should start at 1", "Line 5: should be max", "Nothing is wrong"], 0,
                   "States must be finished before they are pushed forward. With masks outermost, every state with a smaller mask is final."),
            scenario("A problem has n ≤ 24 workers to order, and your dp[mask][last] in long long gets MLE at once. What is the size, and what should you look for?",
                     ["2²⁴·24·8 bytes ≈ 3.2 GB; look for a state without `last` or a meet-in-the-middle split",
                      "About 400 MB; switch to int and it fits", "About 3 MB; the MLE must be elsewhere",
                      "Use unordered_map for dp to save memory"], 0,
                     "16.7 million masks times 24 is 4·10⁸ cells. Even bytes would be 400 MB; the state must change."),
            concept("Why can you loop masks from 0 to 2ⁿ - 1 in increasing order in most subset DPs?",
                    ["Adding an element sets a bit, which makes the number strictly bigger", "Masks are processed in popcount order by default",
                     "The order never matters in DP", "Because 2ⁿ is a power of two"], 0,
                    "A transition goes from mask to mask | bit, which is larger, so every source is final before it is used."),
            fill("Fill in the step that moves to the next smaller submask of m (prints 5 4 1).", """
                int m = 0b101;
                for (int s = m; s; ____) cout << s << " ";
                cout << "\\n";
                """, ["s = (s - 1) & m", "s = s - 1", "s = s & (s - 1)", "s >>= 1"], 0,
                 "s - 1 alone visits 3 and 2, which aren't submasks; s & (s - 1) only removes bits (5, 4); s >>= 1 visits 2, which isn't a submask.", expect="5 4 1"),
            order("Put the assignment DP lines in order (prints 6).", [
                "vector<vector<int>> cost{{7, 3, 9}, {2, 6, 4}, {5, 8, 1}};",
                "int n = 3;",
                "vector<int> dp(1 << n, 1e9); dp[0] = 0;",
                "for (int mask = 0; mask < (1 << n); mask++) {",
                "    int p = __builtin_popcount(mask); if (p == n) continue;",
                "    for (int j = 0; j < n; j++) if (!(mask >> j & 1)) dp[mask | 1 << j] = min(dp[mask | 1 << j], dp[mask] + cost[p][j]);",
                "}",
                "cout << dp[(1 << n) - 1] << \"\\n\";",
            ], "Data, table with dp[0] = 0, masks in increasing order, the next person from popcount, then the full mask.", expect="6"),
        ],
        hook=hook(
            "A bitmask is a row of light switches at the dhaba counter, one per table: on means served. The DP remembers, for each pattern of switches, the cheapest way you got there.",
            "n ≤ 20 means the set is the state; masks go up, submasks cost 3ⁿ.",
        ),
    ),
    topic(
        "cp-dp-digit", "Digit DP", "interview", 2, 5, 25,
        covers=[
            "Counting numbers in [L, R] with a digit property",
            "The tight flag",
            "Leading zeros and the 'started' flag",
            "Memoising on (position, state, tight)",
            "Digit-sum, remainder and divisibility states",
            "Turning [L, R] into f(R) − f(L−1)",
        ],
        brief=md("""
            - Use it when R is up to 10¹⁸ (or a 100-digit string) and the property depends on the **digits**: digit sum, remainder, banned digits, adjacent digits.
            - Write `f(x)` = count in [0, x], then answer **f(R) − f(L − 1)**.
            - Build the number left to right. **tight** = "so far equal to x's prefix": the next digit can go only up to x's digit; otherwise 0-9.
            - Add **started** when leading zeros would break the property (adjacent digits, "contains 0").
            - Memoise `(pos, state)` only for non-tight calls; tight paths happen once per position.
            - Work is O(digits · states · 10): 19 · 100 · 10 for digit sums up to 10¹⁸.
            - **Trap:** f(R) − f(L) drops L itself; it must be f(L − 1), and f(−1) = 0.
        """),
        deep=md("""
            ### The idea
            Counting numbers up to 10¹⁸ one by one is impossible, but a number is just a string of at most 19 digits. Most properties ("digit sum divisible by 7", "no digit 4", "no two equal neighbours") can be checked while reading digits left to right with a small amount of memory. That memory is the DP **state**, and the position is the other dimension.

            ### The tight flag
            Count x ≤ 352. Choose the first digit: 0, 1 or 2 makes the number already smaller than 352, so every later digit is free (0-9). Choosing 3 keeps you **tight**: the next digit can only go up to 5. Once you choose a digit below the limit, tight becomes false forever.

            ```cpp
            string s; int K;
            long long memo[20][100];
            bool vis[20][100];

            long long go(int pos, int rem, bool tight) {
                if (pos == (int)s.size()) return rem == 0;
                if (!tight && vis[pos][rem]) return memo[pos][rem];
                int lim = tight ? s[pos] - '0' : 9;
                long long res = 0;
                for (int d = 0; d <= lim; d++)
                    res += go(pos + 1, (rem + d) % K, tight && d == lim);
                if (!tight) { vis[pos][rem] = true; memo[pos][rem] = res; }
                return res;
            }

            long long f(long long x) {           // count of y in [0, x] with digit sum % K == 0
                if (x < 0) return 0;
                s = to_string(x);
                memset(vis, 0, sizeof vis);
                return go(0, 0, true);
            }
            // answer for [L, R]: f(R) - f(L - 1)
            ```

            Why memoise only non-tight states: a non-tight state's answer depends only on how many digits remain and the state, so it repeats a lot. A tight state happens once per position (there is one tight prefix), so caching it saves nothing, and mixing it into the same cache cell as the non-tight result is a classic bug. Some people key the memo by `tight` too; that's also correct.

            The non-tight answers depend only on the number of digits left, so if you index the memo by `s.size() - pos` you can keep it across calls and across test cases. With the index by `pos`, you must clear it for every new x, as above.

            ### Leading zeros
            Building 47 inside a 3-digit frame gives "047". For digit sums or remainders the leading 0 is harmless. For "no two adjacent digits equal" it isn't: "007" would be rejected because of the two zeros, though 7 is fine. Add a **started** flag: before the first nonzero digit, zeros are padding and don't count as a "last digit".

            ```cpp
            long long go(int pos, int last, bool started, bool tight) {
                if (pos == (int)s.size()) return started;          // count positive numbers only
                // memo on (pos, last, started) when !tight
                int lim = tight ? s[pos] - '0' : 9;
                long long res = 0;
                for (int d = 0; d <= lim; d++) {
                    if (started && d == last) continue;
                    bool ns = started || d != 0;
                    res += go(pos + 1, ns ? d : 10, ns, tight && d == lim);
                }
                return res;
            }
            ```

            In [1, 1000] there are 819 such numbers; ignoring leading zeros gives 729.

            ### Typical states
            | property | state |
            |---|---|
            | digit sum = S or ≤ S | running sum (≤ 9·19 = 171) |
            | divisible by K | `x mod K`, updated as `(rem * 10 + d) % K` |
            | digit sum divisible by K | `sum mod K` |
            | banned digit / pattern | last digit or a small automaton state |
            | "divisible by its digit sum" | target sum t (loop 1..171) × sum so far × `x mod t` |

            Note the two remainders: the **number's** remainder uses `rem * 10 + d`, the **digit sum's** uses `rem + d`. Mixing them up is a common wrong answer.

            ### Sums, not just counts
            To get the **sum of digit sums** over [1, 100] (901), return a pair (count, sum) from each state: when you place digit d, the sum gains `d × count` of the completions plus their own sum.

            ### Big bounds
            If R has 100 digits, read it as a string, compute L − 1 with string subtraction (or count [0, R] − [0, L] + check(L)), and take counts mod 10⁹+7.

            Use it when: the range is huge, the answer is a count or a sum over numbers, and the property can be checked digit by digit with a small state.
        """),
        interview=[
            card("What does the tight flag mean in digit DP?",
                 "It records whether the prefix chosen so far equals the prefix of the upper bound. If tight, the next digit can go only up to the bound's digit; once a smaller digit is chosen, all later digits are free.",
                 twists=["How many tight states are there at each position?", "What goes wrong if you memoise a tight call in the same cell as a free one?"]),
            card("How do you count numbers in [L, R] with a property using digit DP?",
                 "Write f(x) = count in [0, x] and return f(R) − f(L − 1), with f(−1) = 0. Each f is a left-to-right DP over x's digits with a tight flag.",
                 twists=["Why is f(R) − f(L) wrong?", "L and R have 200 digits. How do you handle L − 1?"], trap=True),
            card("When do leading zeros matter?",
                 "When the property looks at digit positions or neighbours: adjacent digits, 'contains a zero', number of digits. Track a started flag so padding zeros don't count as digits.",
                 twists=["Do leading zeros matter for 'digit sum divisible by 3'? Why not?"]),
            card("Count numbers up to 10¹⁸ that are divisible by the sum of their digits. Sketch the DP.",
                 "The digit sum is at most 162, so fix the target sum t from 1 to 162 and run a DP over (pos, sum so far, number mod t, tight), counting numbers whose sum ends at t and remainder 0. Worst case about 162 × 19 × 162 × 162 × 10 ≈ 8·10⁸ steps; cutting off sums above t makes it much less.",
                 twists=["Why can't you keep 'number mod digit sum' directly as the state?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                string s; int K = 3;
                long long memo[20][100]; bool vis[20][100];
                long long go(int pos, int rem, bool tight) {
                    if (pos == (int)s.size()) return rem == 0;
                    if (!tight && vis[pos][rem]) return memo[pos][rem];
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) res += go(pos + 1, (rem + d) % K, tight && d == lim);
                    if (!tight) { vis[pos][rem] = true; memo[pos][rem] = res; }
                    return res;
                }
                long long f(long long x) { if (x < 0) return 0; s = to_string(x); memset(vis, 0, sizeof vis); return go(0, 0, true); }
                int main() { cout << f(100) - f(0) << "\\n"; }
                """, ["33", "34", "100", "30"], 0,
                    "Digit sum divisible by 3 means the number is divisible by 3: 3, 6, ..., 99. f(100) counts 0 too, so subtract f(0)."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                string s;
                long long memo[20][200]; bool vis[20][200];
                long long go(int pos, int sum, bool tight) {
                    if (sum > 10) return 0;
                    if (pos == (int)s.size()) return sum == 10;
                    if (!tight && vis[pos][sum]) return memo[pos][sum];
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) res += go(pos + 1, sum + d, tight && d == lim);
                    if (!tight) { vis[pos][sum] = true; memo[pos][sum] = res; }
                    return res;
                }
                int main() { s = "1000"; cout << go(0, 0, true) << "\\n"; }
                """, ["63", "55", "66", "10"], 0,
                    "Two-digit numbers with sum 10: 9 (19 to 91). Three-digit: 54. 1000 itself has sum 1. Total 63."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                string s;
                long long go(int pos, bool tight) {
                    if (pos == (int)s.size()) return 1;
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) if (d != 4) res += go(pos + 1, tight && d == lim);
                    return res;
                }
                int main() { s = "50"; cout << go(0, true) << "\\n"; }
                """, ["37", "46", "45", "36"], 0,
                    "0..50 is 51 numbers. Those with a 4 are 4, 14, 24, 34 and 40-49: 14 of them. 51 − 14 = 37."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                string s;
                long long go(int pos, int last, bool started, bool tight) {
                    if (pos == (int)s.size()) return started;
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) {
                        if (started && d == last) continue;
                        bool ns = started || d != 0;
                        res += go(pos + 1, ns ? d : 10, ns, tight && d == lim);
                    }
                    return res;
                }
                int main() { s = "1000"; cout << go(0, 10, false, true) << "\\n"; }
                """, ["819", "729", "1000", "810"], 0,
                    "Numbers 1..1000 with no two equal neighbouring digits: 819. Treating padding zeros as digits would give 729.",
                    prompt="No memo here (the bound is small). What does it print?"),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                string s;
                pair<long long, long long> go(int pos, bool tight) {   // {count, sum of digit sums}
                    if (pos == (int)s.size()) return {1, 0};
                    int lim = tight ? s[pos] - '0' : 9;
                    long long cnt = 0, sum = 0;
                    for (int d = 0; d <= lim; d++) {
                        auto [c, t] = go(pos + 1, tight && d == lim);
                        cnt += c;
                        sum += t + 1LL * d * c;
                    }
                    return {cnt, sum};
                }
                int main() { s = "100"; cout << go(0, true).second << "\\n"; }
                """, ["901", "900", "1000", "450"], 0,
                    "Placing digit d adds d once per completion, so the sum grows by d × count. 1..99 give 900, and 100 adds 1."),
            review("An AI's digit DP gives wrong counts on some bounds. What's wrong?", """
                long long go(int pos, int rem, bool tight) {
                    if (pos == (int)s.size()) return rem == 0;
                    if (vis[pos][rem]) return memo[pos][rem];
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) res += go(pos + 1, (rem + d) % K, tight && d == lim);
                    vis[pos][rem] = true;
                    return memo[pos][rem] = res;
                }
                """, ["Lines 3 and 7: tight and free results share one memo cell, so a free call can reuse a smaller tight count",
                      "Line 2: the base case should return 1 always", "Line 6: % K should be applied to d only",
                      "Nothing is wrong"], 0,
                   "A tight call only counts up to the bound's digits. Cache only when !tight, or add tight to the key."),
            review("An AI answers 'how many numbers in [L, R] have property P' like this. What's wrong?", """
                long long answer(long long L, long long R) {
                    return f(R) - f(L);      // f(x) = count in [0, x]
                }
                """, ["Line 2: it drops L itself; use f(R) - f(L - 1) with f(-1) = 0",
                      "Line 2: it should be f(R + 1) - f(L)", "Line 2: it should be f(L) - f(R)", "Nothing is wrong"], 0,
                   "f(R) − f(L) counts (L, R]. When L has property P the answer is one short."),
            scenario("L and R have up to 10⁵ digits each and the answer is required mod 10⁹+7. Your digit DP is correct for small numbers. What must change?",
                     ["Read bounds as strings, take counts mod p, and handle L − 1 by string decrement (or add check(L) separately)",
                      "Use __int128 for L and R", "Switch to brute force for large inputs",
                      "Nothing; long long holds 10⁵ digits"], 0,
                     "The DP itself is linear in the number of digits; only the number handling changes."),
            concept("Which remainder update is right for 'the number is divisible by 7'?",
                    ["rem = (rem * 10 + d) % 7", "rem = (rem + d) % 7", "rem = (rem * d) % 7", "rem = d % 7"], 0,
                    "Appending digit d multiplies the number by 10 and adds d. Adding d alone tracks the digit sum."),
            concept("Why is memoising only the non-tight states enough?",
                    ["There is just one tight prefix, so each position has at most one tight call", "Tight states are never reached",
                     "Free states have no transitions", "The compiler caches tight calls"], 0,
                    "The tight path follows the bound's digits exactly; caching it saves nothing."),
            fill("Fill in how the tight flag carries to the next digit (prints 282: numbers in 0..352 without a 4).", """
                string s = "352";
                auto go = [&](auto& self, int pos, bool tight) -> long long {
                    if (pos == (int)s.size()) return 1;
                    int lim = tight ? s[pos] - '0' : 9;
                    long long res = 0;
                    for (int d = 0; d <= lim; d++) if (d != 4) res += self(self, pos + 1, ____);
                    return res;
                };
                cout << go(go, 0, true) << "\\n";
                """, ["tight && d == lim", "tight || d == lim", "d == lim", "false"], 0,
                 "You stay tight only if you were tight and chose the bound's digit. `d == lim` alone would let a free prefix become tight again.", expect="282"),
            order("Put the lines of f(x) in order for the digit DP above.", [
                "long long f(long long x) {",
                "    if (x < 0) return 0;",
                "    s = to_string(x);",
                "    memset(vis, 0, sizeof vis);",
                "    return go(0, 0, true);",
                "}",
            ], "Handle x < 0 first (so f(L − 1) works when L = 0), set the digit string, clear the memo indexed by position, start tight at position 0."),
        ],
        hook=hook(
            "Digit DP is filling an IRCTC PNR box digit by digit with a strict senior watching: while you copy the senior's number exactly, you can't go higher; the moment you write a smaller digit, the rest is yours.",
            "Count [0, x] with a tight flag, then subtract f(L − 1).",
        ),
    ),
    topic(
        "cp-dp-tree", "DP on trees and rerooting", "interview", 3, 6, 28,
        covers=[
            "Subtree DP with DFS: children first, then the parent",
            "Independent sets and matchings on trees",
            "Knapsack on trees and its O(n²) bound",
            "Rerooting to get the answer for every root",
            "Iterative DFS/BFS orders to avoid deep recursion",
            "Small-to-large merging on trees",
        ],
        brief=md("""
            - Root the tree; `dp[v]` describes v's **subtree** and is built from its children. Process children before parents.
            - **Independent set:** `dp[v][1] = w[v] + Σ dp[c][0]`, `dp[v][0] = Σ max(dp[c][0], dp[c][1])`. Matching is the same shape with "v matched to one child".
            - **Tree knapsack:** merge child tables with loops bounded by current sizes; the total is **O(n²)** (O(nk) with a cap k), not O(n³).
            - **Rerooting:** one pass down for subtree answers, one pass from the root to move the root across each edge. Sum of distances: `ans[c] = ans[v] + n − 2·sz[c]`.
            - Paths of 2·10⁵-10⁶ nodes can overflow recursion: build a BFS order and loop over it backwards.
            - **Small-to-large:** keep the biggest child's container, insert the rest: O(n log n) moves.
            - **Trap:** "take every other level" is not an independent-set algorithm.
        """),
        deep=md("""
            ### Subtree DP
            Pick a root (usually 0). Every vertex's subtree is disjoint from its siblings' subtrees, so a vertex's answer combines its children's answers. The fill order is "children before parents": post-order DFS, or a BFS order read backwards.

            ### Independent set and matching
            A courier company wants to put depots on junctions of a tree-shaped road network, never on two neighbouring junctions, maximising total demand `w[v]`.

            - `dp[v][1]` (v chosen) = `w[v] + Σ dp[c][0]`
            - `dp[v][0]` (v not chosen) = `Σ max(dp[c][0], dp[c][1])`

            Answer: `max(dp[root][0], dp[root][1])`. With weights 3, 13, 1, 4, 5, 6 on the tree 0-1, 0-2, 1-3, 1-4, 2-5 the best is 19 (vertices 1 and 5); taking alternate levels gives only 18.

            **Maximum matching** (pairs of adjacent vertices, each vertex in at most one pair): `dp[v][0]` = best with v free, `dp[v][1]` = best with v matched to one child c, which is `dp[v][0] − best(c) + dp[c][0] + 1` maximised over c, where `best(c) = max(dp[c][0], dp[c][1])`.

            ### Iterative order
            Recursion depth equals tree height, and a path of 10⁶ vertices is a valid tree. The safe pattern:

            ```cpp
            vector<int> order{0}, par(n, -1);
            for (int i = 0; i < (int)order.size(); i++) {
                int v = order[i];
                for (int u : g[v]) if (u != par[v]) { par[u] = v; order.push_back(u); }
            }
            for (int i = n - 1; i >= 0; i--) {     // children before parents
                int v = order[i];
                if (par[v] >= 0) { /* push dp[v] into dp[par[v]] */ }
            }
            ```

            A BFS order lists every parent before its children, so reading it backwards is a valid post-order for DP purposes.

            ### Knapsack on trees and the O(n²) bound
            "Choose exactly k vertices that form a connected piece containing the root" or "each vertex costs 1, a child may be taken only with its parent": `dp[v][j]` = best using j vertices from v's subtree. Merge children one at a time:

            ```cpp
            // cur has size sz[v] + 1, child table has size sz[c] + 1
            vector<long long> nxt(sz[v] + sz[c] + 1, NEG);
            for (int a = 0; a <= sz[v]; a++)
                for (int b = 0; b <= sz[c]; b++)
                    nxt[a + b] = max(nxt[a + b], cur[a] + child[b]);
            sz[v] += sz[c];
            ```

            The loops run to the **current** sizes, not to n. Each merge costs about sz[v] × sz[c], which is the number of vertex pairs (x in the part merged so far, y in c's subtree), and each pair of vertices is counted once, at their lowest common ancestor. So the whole DP is O(n²). Capping sizes at k gives O(nk). Looping both to n would be O(n³).

            ### Rerooting
            Many problems want an answer for **every** vertex as the root: sum of distances from each vertex, farthest vertex from each, number of ways to orient edges toward each root. Running the DP n times is O(n²). Rerooting does it in O(n):

            1. Root at 0. Compute subtree values (`sz`, `down`).
            2. Walk from the root outward. When the root moves from v to its child c, update using only v's full answer and c's subtree values.

            For the sum of distances: moving the root from v to c brings the `sz[c]` vertices in c's subtree one step closer and the other `n − sz[c]` one step farther, so

            ```cpp
            ans[0] = down[0];                      // down[v] = Σ over children (down[c] + sz[c])
            for (int i = 1; i < n; i++) {          // BFS order, parents first
                int c = order[i];
                ans[c] = ans[par[c]] + n - 2 * sz[c];
            }
            ```

            When the combine has no inverse (max, gcd), you can't "subtract the child". Keep **prefix and suffix** combinations of the children of v, so "v's answer without child c" is `prefix[i-1] ⊕ suffix[i+1] ⊕ up[v]`.

            ### Small-to-large
            Count distinct colours in every subtree. Give each vertex a set; at v, keep the largest child's set (swap, O(1)) and insert the smaller ones into it. An element moves only into a set at least twice the size of the one it left, so it moves O(log n) times: O(n log n) inserts, O(n log² n) with `std::set`. The same idea underlies "DSU on tree" (sack), which reuses one global counter array.

            Use it when: the input is a tree and the answer for a vertex depends on its subtree, or the question asks for the answer at every vertex.
        """),
        interview=[
            card("How do you find a maximum-weight independent set in a tree?",
                 "Root it and keep two values per vertex: best with v taken (w[v] plus children not taken) and best with v not taken (each child takes its better option). Process children first; the answer is the better of the root's two values. O(n).",
                 twists=["Why doesn't 'take all even levels or all odd levels' work?", "The graph is a cycle instead of a tree. What changes?"], trap=True),
            card("Why is tree knapsack O(n²) and not O(n³)?",
                 "If the merge loops run only up to the current sizes, the cost of merging is the number of vertex pairs split between the two parts. Each pair is counted once, at its LCA, so the total is O(n²); with a cap k it's O(nk).",
                 twists=["What happens to the bound if you loop j up to n in every merge?"]),
            card("What is rerooting and when do you need it?",
                 "A technique to get a tree DP's answer for every possible root in O(n): compute subtree values from one root, then move the root across each edge, fixing the answer using the parent's full answer and the child's subtree value.",
                 twists=["Give the rerooting formula for the sum of distances.", "How do you reroot when the combine is max, which can't be undone?"]),
            card("Your recursive tree DP gets RE on a 2·10⁵-vertex path. Fix?",
                 "Recursion depth equals tree height, and a path is as tall as it gets. Build a BFS order with a parent array and loop it backwards for bottom-up passes and forwards for top-down ones.",
                 twists=["Why is a BFS order reversed a valid order for subtree DP?"]),
            card("What is small-to-large merging and its complexity?",
                 "Merge the smaller container into the larger one. An element only moves into a container at least twice as big, so it moves O(log n) times; with a set that's O(n log² n) in total.",
                 twists=["What breaks if you always merge the parent's set into the child's?"]),
        ],
        checks=[
            predict("""
                int n = 6;
                vector<long long> w{3, 13, 1, 4, 5, 6};
                vector<vector<int>> g(n);
                for (auto [a, b] : vector<pair<int,int>>{{0, 1}, {0, 2}, {1, 3}, {1, 4}, {2, 5}}) { g[a].push_back(b); g[b].push_back(a); }
                vector<int> order{0}, par(n, -1);
                for (int i = 0; i < (int)order.size(); i++)
                    for (int u : g[order[i]]) if (u != par[order[i]]) { par[u] = order[i]; order.push_back(u); }
                vector<array<long long, 2>> dp(n);
                for (int i = n - 1; i >= 0; i--) {
                    int v = order[i];
                    dp[v][1] += w[v];
                    if (par[v] >= 0) { dp[par[v]][0] += max(dp[v][0], dp[v][1]); dp[par[v]][1] += dp[v][0]; }
                }
                cout << max(dp[0][0], dp[0][1]) << "\\n";
                """, ["19", "18", "32", "14"], 0,
                    "Taking vertices 1 and 5 gives 13 + 6 = 19. The alternate-level guess {0, 3, 4, 5} gives 18."),
            predict("""
                int n = 5;
                vector<vector<int>> g(n);
                for (auto [a, b] : vector<pair<int,int>>{{0, 1}, {1, 2}, {2, 3}, {1, 4}}) { g[a].push_back(b); g[b].push_back(a); }
                vector<int> order{0}, par(n, -1);
                for (int i = 0; i < (int)order.size(); i++)
                    for (int u : g[order[i]]) if (u != par[order[i]]) { par[u] = order[i]; order.push_back(u); }
                vector<long long> sz(n, 1), down(n, 0), ans(n);
                for (int i = n - 1; i > 0; i--) {
                    int v = order[i];
                    sz[par[v]] += sz[v];
                    down[par[v]] += down[v] + sz[v];
                }
                ans[0] = down[0];
                for (int i = 1; i < n; i++) { int c = order[i]; ans[c] = ans[par[c]] + n - 2 * sz[c]; }
                for (int v = 0; v < n; v++) cout << ans[v] << " ";
                cout << "\\n";
                """, ["8 5 6 9 8", "8 5 6 9 9", "8 8 8 8 8", "0 1 2 3 2"], 0,
                    "From 1 everything is close (5); from leaf 3 it's 9. One downward pass plus one rerooting pass gives all five."),
            predict("""
                int n = 5;
                vector<int> par{-1, 0, 1, 2, 1};
                vector<int> order{0, 1, 2, 4, 3};
                vector<int> sz(n, 1);
                for (int i = n - 1; i > 0; i--) sz[par[order[i]]] += sz[order[i]];
                for (int v = 0; v < n; v++) cout << sz[v] << " ";
                cout << "\\n";
                """, ["5 4 2 1 1", "1 1 1 1 1", "5 3 2 1 1", "5 4 3 2 1"], 0,
                    "Reading a BFS order backwards finishes every child before its parent, so sizes add up correctly."),
            predict("""
                int n = 5;
                vector<vector<int>> g(n);
                for (auto [a, b] : vector<pair<int,int>>{{0, 1}, {1, 2}, {2, 3}, {1, 4}}) { g[a].push_back(b); g[b].push_back(a); }
                vector<int> order{0}, par(n, -1);
                for (int i = 0; i < (int)order.size(); i++)
                    for (int u : g[order[i]]) if (u != par[order[i]]) { par[u] = order[i]; order.push_back(u); }
                vector<int> f0(n, 0), f1(n, -1000000);   // v free / v matched to a child
                for (int i = n - 1; i >= 0; i--) {
                    int v = order[i];
                    for (int c : g[v]) if (c != par[v]) {
                        int bc = max(f0[c], f1[c]);
                        f1[v] = max(f1[v] + bc, f0[v] + f0[c] + 1);
                        f0[v] += bc;
                    }
                }
                cout << max(f0[0], f1[0]) << "\\n";
                """, ["2", "3", "1", "4"], 0,
                    "Five vertices can hold at most two disjoint edges, for example (0,1) and (2,3)."),
            predict("""
                int n = 5;
                vector<int> col{1, 2, 1, 2, 3};
                vector<vector<int>> ch(n);
                vector<int> par{-1, 0, 0, 1, 1};
                for (int v = 1; v < n; v++) ch[par[v]].push_back(v);
                vector<set<int>> st(n);
                vector<int> distinct(n);
                for (int v = n - 1; v >= 0; v--) {          // children have larger numbers here
                    st[v].insert(col[v]);
                    for (int c : ch[v]) {
                        if (st[c].size() > st[v].size()) swap(st[c], st[v]);
                        for (int x : st[c]) st[v].insert(x);
                        st[c].clear();
                    }
                    distinct[v] = st[v].size();
                }
                for (int v = 0; v < n; v++) cout << distinct[v] << " ";
                cout << "\\n";
                """, ["3 2 1 1 1", "3 3 1 1 1", "1 1 1 1 1", "5 3 1 1 1"], 0,
                    "Subtree of 1 holds colours {2, 2, 3}: two distinct. The swap keeps the bigger set so small sets move."),
            review("An AI wrote the rerooting step for 'sum of distances from every vertex'. Answers are off. What's wrong?", """
                ans[0] = down[0];
                for (int i = 1; i < n; i++) {
                    int c = order[i];
                    ans[c] = ans[par[c]] - sz[c] + n;
                }
                """, ["Line 4: the n − sz[c] outside vertices get farther, so it must be ans[par] − sz[c] + (n − sz[c])",
                      "Line 2: the loop should go backwards", "Line 1: ans[0] should be 0", "Nothing is wrong"], 0,
                   "sz[c] vertices move one step closer and n − sz[c] one step farther: the net change is n − 2·sz[c]."),
            review("An AI's bottom-up tree DP uses a BFS order but gets wrong sizes. What's wrong?", """
                vector<int> sz(n, 1);
                for (int i = 1; i < n; i++) {
                    int v = order[i];           // BFS order from root 0
                    sz[par[v]] += sz[v];
                }
                """, ["Line 2: BFS order visits parents first; for subtree sums loop i from n − 1 down to 1",
                      "Line 1: sz should start at 0", "Line 4: should be sz[v] += sz[par[v]]", "Nothing is wrong"], 0,
                   "A child must be complete before it is added to its parent. Reading the BFS order backwards guarantees that."),
            scenario("Your recursive DFS DP passes all tests except one with n = 10⁶ where the tree is a single path; the verdict is RE. What's the most reliable fix?",
                     ["Build a BFS order with parents and run the DP in a loop over that order", "Make the arrays global",
                      "Use long long instead of int", "Root the tree at a leaf instead"], 0,
                     "Depth 10⁶ overflows the call stack on most judges. Iteration removes the depth entirely."),
            concept("In tree knapsack, both merge loops run only to the current sizes sz[v] and sz[c]. What is the total time?",
                    ["O(n²)", "O(n³)", "O(n log n)", "O(n² log n)"], 0,
                    "Each merge costs about sz[v]·sz[c], the number of vertex pairs meeting at v for the first time, and each pair meets once."),
            concept("Why does small-to-large merging cost O(n log n) element moves?",
                    ["An element moves only into a set at least as big as its own, so its set size at least doubles each move",
                     "Each set is merged only once", "Sets are sorted, so merging is linear", "Trees have at most log n levels"], 0,
                    "Doubling can happen at most log₂ n times before the set holds everything."),
            fill("Fill in the rerooting formula for the sum of distances (prints 8 5 6 9 8).", """
                int n = 5;
                vector<int> order{0, 1, 2, 4, 3}, par{-1, 0, 1, 2, 1};
                vector<long long> sz{5, 4, 2, 1, 1}, ans(n);
                ans[0] = 8;
                for (int i = 1; i < n; i++) { int c = order[i]; ans[c] = ____; }
                for (int v = 0; v < n; v++) cout << ans[v] << " ";
                cout << "\\n";
                """, ["ans[par[c]] + n - 2 * sz[c]", "ans[par[c]] - sz[c] + n", "ans[par[c]] + sz[c]", "ans[par[c]] - 1"], 0,
                 "Moving the root to c: sz[c] vertices get one closer, n − sz[c] one farther.", expect="8 5 6 9 8"),
            order("Put the lines in order: build a BFS order of a tree, then subtree sizes (prints 4 3 1 1).", [
                "vector<vector<int>> g{{1}, {0, 2, 3}, {1}, {1}};",
                "int n = g.size();",
                "vector<int> order{0}, par(n, -1), sz(n, 1);",
                "for (int i = 0; i < (int)order.size(); i++) for (int u : g[order[i]]) if (u != par[order[i]]) { par[u] = order[i]; order.push_back(u); }",
                "for (int i = n - 1; i > 0; i--) sz[par[order[i]]] += sz[order[i]];",
                "for (int v = 0; v < n; v++) cout << sz[v] << (v + 1 < n ? \" \" : \"\\n\");",
            ], "Adjacency, size, the order and parent arrays, BFS to fill the order, then sizes read backwards, then print.", expect="4 3 1 1"),
        ],
        hook=hook(
            "Tree DP is a family WhatsApp group passing up news: each child reports a summary to its parent, never the whole story. Rerooting is the same family asking, one by one, 'what would it look like if you were the eldest?'",
            "Children first, parents after; reroot by moving across one edge at a time.",
        ),
    ),
    topic(
        "cp-dp-sos", "SOS DP and subset transforms", "mastery", 2, 6, 30,
        covers=[
            "Sum over subsets in O(2ⁿ n)",
            "Superset sums",
            "Counting pairs with AND/OR conditions",
            "Zeta and Möbius transforms (and OR/AND convolution)",
            "XOR transforms (Walsh-Hadamard) at a glance",
            "Applications to counting (inclusion-exclusion over masks)",
        ],
        brief=md("""
            - Goal: `F[mask] = Σ a[s]` over all submasks s of mask, for every mask. Naive submask loops cost 3ⁿ; SOS costs **2ⁿ·n**.
            - Code: `for i in bits: for mask: if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];` The **bit loop is outside**.
            - **Supersets:** same loops with `if (!(mask >> i & 1)) F[mask] += F[mask | 1 << i]`.
            - This is the **zeta transform**; `-=` instead of `+=` is the inverse, the **Möbius transform**. OR-convolution = zeta both, multiply, Möbius.
            - Pairs with `a & b == 0`: b must be a submask of `~a`, so count with `F[~a & full]`.
            - **Walsh-Hadamard** does the same for XOR: `(u, v) → (u + v, u − v)`, divide by 2ⁿ at the end.
            - **Trap:** putting the mask loop outside counts some subsets many times.
        """),
        deep=md("""
            ### The problem
            Values live on bitmasks of n ≤ 20-23 bits: `a[mask]` might be how many students in a coaching batch know exactly the subject set `mask`. You want, for every mask, the total over its submasks (how many know only subjects from `mask`). Looping over submasks of every mask is 3ⁿ, about 3.5·10⁹ at n = 20. SOS DP gets it in 2ⁿ·n ≈ 2·10⁷.

            ### Why the bit loop goes outside
            Think of a mask as a point in an n-dimensional cube with side 2. "Sum over submasks" is a prefix sum in every dimension at once. You compute multi-dimensional prefix sums one dimension at a time, exactly like a 2D prefix sum is a row pass then a column pass:

            ```cpp
            vector<long long> F(a.begin(), a.end());      // size 1 << n
            for (int i = 0; i < n; i++)
                for (int mask = 0; mask < (1 << n); mask++)
                    if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];
            ```

            After processing bits 0..i, `F[mask]` sums `a[s]` over the s that agree with mask on bits above i and are submasks of it on bits 0..i. After the last bit that is every submask, each counted once. With the mask loop outside, a subset can arrive through several orders of removed bits and gets counted more than once (with a = 1..8 on 3 bits, F[7] comes out 51 instead of 36).

            ### Supersets and the inverse
            ```cpp
            for (int i = 0; i < n; i++)
                for (int mask = 0; mask < (1 << n); mask++)
                    if (!(mask >> i & 1)) G[mask] += G[mask | 1 << i];   // sum over supersets
            ```

            Replacing `+=` by `-=` undoes either transform: from submask sums you recover `a`. This pair is the **zeta transform** and the **Möbius transform** on the subset lattice. They give convolutions:

            - **OR convolution** `c[k] = Σ_{i | j = k} a[i]·b[j]`: subset-zeta both, multiply pointwise, subset-Möbius.
            - **AND convolution**: the same with superset transforms.
            - **XOR convolution**: Walsh-Hadamard (below).

            ### Counting pairs with a bit condition
            Count pairs i < j with `v[i] & v[j] == 0`. For a fixed x, a partner y works exactly when y is a submask of `~x & full`. With `cnt` the frequency array and F its SOS:

            ```cpp
            long long ordered = 0;
            for (int x = 0; x <= full; x++) ordered += cnt[x] * F[~x & full];
            ordered -= cnt[0];           // (i, i) pairs: only x = 0 satisfies x & x == 0
            long long pairs = ordered / 2;
            ```

            Similar shapes: "pairs where `v[j]` is a submask of `v[i]`", "for each x, the maximum value over its submasks" (replace + by max; that one needs no inverse).

            ### Inclusion-exclusion over masks
            Count non-empty subsets of the array whose AND is 0. Let `g[mask]` = how many elements are supersets of mask (superset SOS on `cnt`). A subset made only of such elements has an AND that contains mask: there are `2^g[mask] − 1` of them. By inclusion-exclusion,

            `answer = Σ over masks of (−1)^popcount(mask) · (2^g[mask] − 1)`

            For {3, 5, 6, 1} that gives 5. This "count by what's forced, then alternate signs" pattern is the Möbius transform evaluated at mask 0.

            ### Walsh-Hadamard at a glance
            For XOR convolution, transform each array with butterflies:

            ```cpp
            for (int len = 1; len < N; len <<= 1)
                for (int i = 0; i < N; i += len << 1)
                    for (int j = i; j < i + len; j++) {
                        long long u = A[j], v = A[j + len];
                        A[j] = u + v; A[j + len] = u - v;
                    }
            ```

            Multiply pointwise, transform again, divide each entry by N. Modulo a prime, divide by multiplying with the inverse of N. It counts, say, pairs with each XOR value in O(N log N).

            ### Limits and memory
            n = 20 is 10⁶ entries (8 MB as long long), 2·10⁷ steps per transform. n = 23 is 8·10⁶ entries and about 2·10⁸ steps: feasible, but watch memory if you keep several arrays.

            Use it when: values are indexed by bitmasks and the question sums, counts or maximises over submasks or supersets of every mask.
        """),
        interview=[
            card("What does SOS DP compute and how fast?",
                 "For every mask, the sum of a[s] over all submasks s. It does one prefix-sum pass per bit, so the cost is O(2ⁿ n) instead of the O(3ⁿ) of enumerating submasks.",
                 twists=["Why must the bit loop be the outer loop?", "How do you get sums over supersets instead?"]),
            card("Count pairs (i < j) with v[i] & v[j] = 0 for n = 10⁶ values below 2²⁰.",
                 "Build cnt, run SOS to get F[mask] = number of values that are submasks of mask, sum cnt[x]·F[~x & full] over x, remove the (i, i) pairs (only x = 0), and halve.",
                 twists=["Which single value can pair with itself here?", "Count pairs with v[i] | v[j] = full instead."], trap=True),
            card("What are the zeta and Möbius transforms on subsets?",
                 "Zeta turns a into its submask (or superset) sums; Möbius is its inverse, the same loops with subtraction. Together they give OR- and AND-convolutions and many inclusion-exclusion counts.",
                 twists=["Can you invert an SOS that used max instead of +? Why not?"]),
            card("How do you compute XOR convolution fast?",
                 "Walsh-Hadamard transform both arrays with the (u + v, u − v) butterfly, multiply pointwise, transform again and divide by the size. O(N log N) for N = 2ⁿ.",
                 twists=["How do you do the final division modulo 998244353?"]),
        ],
        checks=[
            predict("""
                int n = 3;
                vector<long long> F{1, 2, 3, 4, 5, 6, 7, 8};
                for (int i = 0; i < n; i++)
                    for (int mask = 0; mask < (1 << n); mask++)
                        if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];
                cout << F[3] << " " << F[5] << " " << F[7] << "\\n";
                """, ["10 14 36", "11 15 51", "4 6 8", "10 14 35"], 0,
                    "F[5] = a[0] + a[1] + a[4] + a[5] = 1 + 2 + 5 + 6 = 14, and F[7] adds all eight values."),
            predict("""
                int n = 3;
                vector<long long> F{1, 2, 3, 4, 5, 6, 7, 8};
                for (int mask = 0; mask < (1 << n); mask++)
                    for (int i = 0; i < n; i++)
                        if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];
                cout << F[3] << " " << F[7] << "\\n";
                """, ["11 51", "10 36", "4 8", "10 51"], 0,
                    "With the mask loop outside, a[0] reaches F[3] twice (through 1 and through 2), so 3 becomes 11 instead of 10.",
                    prompt="Same data, loops swapped. What does it print?"),
            concept("You ran SOS with max instead of + to get, for each mask, the best value among its submasks. Can the Möbius loops (with -=) recover the original array?",
                    ["No: max has no inverse, so the original values are lost", "Yes: use -= exactly as for sums",
                     "Yes, if you run the bit loop backwards", "Only when n is even"], 0,
                    "Möbius undoes addition because subtraction exists. max(a, b) = b tells you nothing about a. You rarely need the inverse for max anyway."),
            predict("""
                int n = 3;
                vector<long long> F{1, 3, 4, 10, 6, 14, 16, 36};
                for (int i = 0; i < n; i++)
                    for (int mask = 0; mask < (1 << n); mask++)
                        if (mask >> i & 1) F[mask] -= F[mask ^ 1 << i];
                for (auto x : F) cout << x << " ";
                cout << "\\n";
                """, ["1 2 3 4 5 6 7 8", "1 3 4 10 6 14 16 36", "0 2 3 4 5 6 7 8", "1 2 1 4 1 4 1 8"], 0,
                    "Subtracting with the same loops is the Möbius transform: it turns submask sums back into the original values."),
            predict("""
                int n = 3, full = 7;
                vector<int> v{3, 5, 6, 1, 2, 4, 0};
                vector<long long> F(1 << n, 0);
                for (int x : v) F[x]++;
                vector<long long> cnt = F;
                for (int i = 0; i < n; i++)
                    for (int mask = 0; mask <= full; mask++)
                        if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];
                long long ordered = 0;
                for (int x = 0; x <= full; x++) ordered += cnt[x] * F[~x & full];
                ordered -= cnt[0];
                cout << ordered / 2 << "\\n";
                """, ["12", "13", "24", "6"], 0,
                    "Ordered pairs (including (i, i) for the value 0) are counted, the self pair is removed, and halving gives the 12 unordered pairs."),
            predict("""
                int n = 3;
                vector<int> v{3, 5, 6, 1};
                vector<long long> g(1 << n, 0);
                for (int x : v) g[x]++;
                for (int i = 0; i < n; i++)
                    for (int mask = 0; mask < (1 << n); mask++)
                        if (!(mask >> i & 1)) g[mask] += g[mask | 1 << i];
                long long ans = 0;
                for (int mask = 0; mask < (1 << n); mask++) {
                    long long ways = (1LL << g[mask]) - 1;
                    ans += (__builtin_popcount(mask) % 2 ? -ways : ways);
                }
                cout << ans << "\\n";
                """, ["5", "15", "4", "11"], 0,
                    "Of the 15 non-empty subsets of {3, 5, 6, 1}, five have AND 0, such as {3, 5, 6} and {6, 1}. Inclusion-exclusion over forced bits finds them."),
            predict("""
                int N = 8;
                vector<long long> A(N, 0);
                for (int x : {1, 2, 3, 5}) A[x]++;
                auto wht = [&](vector<long long>& a) {
                    for (int len = 1; len < N; len <<= 1)
                        for (int i = 0; i < N; i += len << 1)
                            for (int j = i; j < i + len; j++) {
                                long long u = a[j], w = a[j + len];
                                a[j] = u + w; a[j + len] = u - w;
                            }
                };
                wht(A);
                for (auto& x : A) x *= x;
                wht(A);
                for (auto& x : A) cout << x / N << " ";
                cout << "\\n";
                """, ["4 2 2 2 2 0 2 2", "4 1 1 1 1 0 1 1", "1 2 3 5 0 0 0 0", "16 8 8 8 8 0 8 8"], 0,
                    "Entry k counts ordered pairs (i, j) with v[i] ^ v[j] = k: four pairs give 0 (each with itself), none give 5."),
            review("An AI computes 'for each mask, how many values are submasks of it'. Results are too big. What's wrong?", """
                for (int mask = 0; mask < (1 << n); mask++)
                    for (int i = 0; i < n; i++)
                        if (mask >> i & 1)
                            F[mask] += F[mask ^ (1 << i)];
                """, ["Lines 1-2: the mask loop must be inside the bit loop, or subsets are counted once per removal order",
                      "Line 3: the test should be !(mask >> i & 1)", "Line 4: should be F[mask | (1 << i)]",
                      "Nothing is wrong"], 0,
                   "SOS is a prefix sum per dimension. Doing all dimensions for one mask before the next mixes partial and finished values."),
            review("An AI counts unordered pairs i < j with v[i] & v[j] == 0 using SOS (F = submask counts). What's wrong?", """
                long long total = 0;
                for (int x = 0; x <= full; x++)
                    total += cnt[x] * F[~x & full];
                cout << total / 2 << "\\n";
                """, ["It never removes the (i, i) pairs: each 0 in the array pairs with itself, so subtract cnt[0] before halving",
                      "Line 3: should use F[x]", "Line 4: should divide by 4", "Nothing is wrong"], 0,
                   "x & x == 0 only for x = 0, so those self pairs sneak in. Without zeros in the input the code happens to be right."),
            scenario("You have 10⁶ coaching students, each with a subject mask over 20 subjects. For every mask you need how many students know only subjects within it. What do you run?",
                     ["Frequency array, then SOS over 20 bits: about 2·10⁷ steps", "For each mask, loop over all students: 10¹² steps",
                      "For each mask, enumerate submasks: 3²⁰ ≈ 3.5·10⁹ steps", "Sort students by popcount and binary search"], 0,
                     "Count each mask once, then one prefix-sum pass per bit."),
            fill("Fill in the condition so this computes submask sums (prints 10 14 36).", """
                int n = 3;
                vector<long long> F{1, 2, 3, 4, 5, 6, 7, 8};
                for (int i = 0; i < n; i++)
                    for (int mask = 0; mask < (1 << n); mask++)
                        if (____) F[mask] += F[mask ^ 1 << i];
                cout << F[3] << " " << F[5] << " " << F[7] << "\\n";
                """, ["mask >> i & 1", "!(mask >> i & 1)", "mask & 1", "i < n"], 0,
                 "Only a mask that has bit i can pull from the mask without it. The negated test reads from a mask with the bit added, which is a bigger index.",
                 expect="10 14 36"),
            order("Put the SOS lines in order (prints 36).", [
                "int n = 3;",
                "vector<long long> F{1, 2, 3, 4, 5, 6, 7, 8};",
                "for (int i = 0; i < n; i++)",
                "    for (int mask = 0; mask < (1 << n); mask++)",
                "        if (mask >> i & 1) F[mask] += F[mask ^ 1 << i];",
                "cout << F[(1 << n) - 1] << \"\\n\";",
            ], "Size, values, bit loop outside, mask loop inside, then the full mask holds the total.", expect="36"),
        ],
        hook=hook(
            "SOS is a 2D prefix sum in a hypercube: add along the first axis everywhere, then the second, and so on. Like counting votes ward by ward, then constituency by constituency, never mixing the two passes.",
            "Bits outside, masks inside; += builds, -= undoes.",
        ),
    ),
    topic(
        "cp-dp-optimisations", "DP optimisations: CHT, Li Chao, divide and conquer, Knuth", "mastery", 2, 8, 40,
        covers=[
            "Convex hull trick for linear transitions",
            "Li Chao tree",
            "Divide and conquer optimisation and the monotone split point",
            "Knuth's optimisation",
            "Aliens trick (Lagrangian relaxation)",
            "Recognising when each applies",
        ],
        brief=md("""
            - All four cut an O(n²) (or O(kn²), O(n³)) DP by exploiting structure in the transition.
            - **CHT:** `dp[i] = min_j (m_j · x_i + c_j) + extra(i)`: each j is a line, each i a query. Sorted slopes and sorted queries: a deque, O(n) total.
            - **Li Chao tree:** lines in any order, queries in any order: O(log C) each.
            - **Divide and conquer:** `dp_k[i] = min_{j<i} dp_{k−1}[j] + cost(j, i)` with `opt(i)` non-decreasing: O(kn log n).
            - **Knuth:** interval DP with `opt[l][r−1] ≤ opt[l][r] ≤ opt[l+1][r]`: O(n³) → O(n²).
            - **Aliens:** "exactly k groups" with a convex answer in k: charge λ per group, binary search λ: drops the k dimension.
            - **Trap:** cross-multiplying slopes in CHT overflows long long; compare with `__int128`.
        """),
        deep=md("""
            ### Convex hull trick
            A warehouse ships n parcels in order and splits them into consecutive trucks. A truck carrying total weight w costs w² + C. With prefix sums S:

            `dp[i] = min over j < i of dp[j] + (S[i] − S[j])² + C = S[i]² + C + min_j (−2·S[j]·S[i] + dp[j] + S[j]²)`

            For a fixed j the bracket is a line in x = S[i] with slope `−2·S[j]` and intercept `dp[j] + S[j]²`. So `dp[i]` is "lowest line at x = S[i]" plus terms that depend only on i. With positive weights, slopes strictly decrease as j grows and queries strictly increase, so keep the lower envelope in a deque:

            ```cpp
            struct Line { ll m, k; ll at(ll x) const { return m * x + k; } };
            bool bad(const Line& a, const Line& b, const Line& c) {   // is b never the minimum?
                return (__int128)(c.k - a.k) * (a.m - b.m) <= (__int128)(b.k - a.k) * (a.m - c.m);
            }
            // for each i:
            while (hull.size() >= 2 && hull[0].at(x) >= hull[1].at(x)) hull.pop_front();
            dp[i] = hull[0].at(x) + x * x + C;
            Line nw{-2 * x, dp[i] + x * x};
            while (hull.size() >= 2 && bad(hull[hull.size() - 2], hull.back(), nw)) hull.pop_back();
            hull.push_back(nw);
            ```

            Every line enters and leaves once: O(n). If queries are not sorted, binary search on the hull instead of popping the front: O(log n) per query. The `__int128` matters: with prefix sums near 10⁷, intercepts are near 10¹⁴ and slope gaps near 10⁷, so the products reach 10²¹.

            ### Li Chao tree
            When slopes arrive in any order (or lines are added and queries asked interleaved in any order), use a segment tree over the x range. Each node keeps one line, the one that is lower at the node's midpoint. Inserting compares the new line with the stored one at the midpoint, keeps the winner, and sends the loser to the one half where it can still win (two lines cross at most once):

            ```cpp
            void add(int node, int l, int r, Line nw) {
                int m = (l + r) / 2;
                bool left = nw.at(l) < t[node].at(l), mid = nw.at(m) < t[node].at(m);
                if (mid) swap(t[node], nw);
                if (l == r) return;
                if (left != mid) add(2 * node, l, m, nw); else add(2 * node + 1, m + 1, r, nw);
            }
            ```

            A query walks root to leaf taking the minimum: O(log C). For x up to 10⁹, compress the query points or build nodes on demand. Li Chao also handles segments (lines on a sub-range) in O(log² C).

            ### Divide and conquer optimisation
            For layered DPs like "split into exactly k groups", `dp_k[i] = min_{j<i} dp_{k−1}[j] + cost(j, i)`. If the best split `opt(i)` never moves left as i grows, compute the middle i first by scanning its whole allowed range, then the left half searches only up to `opt(mid)` and the right half only from `opt(mid)`:

            ```cpp
            void solve(int l, int r, int optl, int optr) {
                if (l > r) return;
                int mid = (l + r) / 2, best = optl;
                cur[mid] = INF;
                for (int j = optl; j <= min(mid - 1, optr); j++) {
                    ll v = prv[j] + cost(j, mid);
                    if (v < cur[mid]) { cur[mid] = v; best = j; }
                }
                solve(l, mid - 1, optl, best);
                solve(mid + 1, r, best, optr);
            }
            ```

            Each recursion level scans O(n) candidates in total, and there are log n levels, so a layer costs O(n log n) and k layers O(kn log n). It applies when cost satisfies the **quadrangle inequality** `cost(a, c) + cost(b, d) ≤ cost(a, d) + cost(b, c)` for a ≤ b ≤ c ≤ d. Squared sums, and "number of equal pairs in a segment", satisfy it. `cost` must be O(1) (prefix sums) or the bound breaks; for costs like "distinct pairs in a segment" people move two pointers Mo-style inside the recursion.

            ### Knuth's optimisation
            Interval DPs of the form `dp[l][r] = min_{l ≤ m < r} dp[l][m] + dp[m+1][r] + w(l, r)` (merging adjacent piles, optimal binary search trees) normally cost O(n³). If w satisfies the quadrangle inequality and is monotone on inclusion, the best split obeys `opt[l][r−1] ≤ opt[l][r] ≤ opt[l+1][r]`. Searching only that window makes the total over each diagonal telescope to O(n), so the whole DP is O(n²).

            ### Aliens trick
            "Choose exactly k groups (or k items) to minimise cost" adds a k dimension. If the optimum f(k) is **convex** in k, add a penalty λ to every group and solve the easier DP with no limit, also recording how many groups the optimum used. A larger λ uses fewer groups. Binary search λ until the count is k; then f(k) = (penalised optimum) − λ·k. On ties between counts, consistently prefer the smaller (or larger) count and read off the answer with that λ; the formula still works when k sits inside a flat stretch. With integer costs, integer λ is enough. It turns O(n²k) or O(nk) into O(n log C) times the inner DP.

            ### Recognising which one
            | transition looks like | try |
            |---|---|
            | `min_j (a_j · b_i + c_j)` after expanding | CHT (monotone) or Li Chao |
            | layers k, `opt(i)` monotone | divide and conquer |
            | `dp[l][r]` from splits m, QI cost | Knuth |
            | "exactly k" and the answer is convex in k | aliens |

            Prove or at least stress test monotonicity before trusting it: write the plain O(n²) DP and compare on random small inputs. A wrong monotonicity assumption fails silently.

            Use it when: the plain DP is correct but one dimension too slow, and the transition has one of the shapes above.
        """),
        interview=[
            card("When does the convex hull trick apply, and what is its complexity?",
                 "When, after expanding, the transition is a minimum (or maximum) over j of a linear function of something about i: dp[i] = min_j (m_j x_i + c_j) + g(i). With sorted slopes and sorted queries the envelope lives in a deque and the DP is O(n); otherwise O(n log n) with binary search or a Li Chao tree.",
                 twists=["The weights can be zero. What happens to the slopes, and how must bad() cope?", "Why use __int128 in the intersection test?"]),
            card("How does a Li Chao tree insert a line?",
                 "At each node, compare the new and stored lines at the midpoint and keep the lower one there. Two lines cross at most once, so the loser can only win on one side; recurse into that half only. O(log C) per insert and per query.",
                 twists=["How do you handle x up to 10⁹ without 4·10⁹ nodes?"]),
            card("What does divide and conquer optimisation need, and what does it give?",
                 "A layered DP dp_k[i] = min_{j<i} dp_{k−1}[j] + cost(j, i) whose best split opt(i) is non-decreasing in i (true when cost satisfies the quadrangle inequality) and an O(1) cost. Each layer drops from O(n²) to O(n log n).",
                 twists=["Why is it O(n log n) per layer and not O(n)?", "Your cost is O(segment length). Does the bound survive?"], trap=True),
            card("State Knuth's optimisation.",
                 "For dp[l][r] = min over splits m of dp[l][m] + dp[m+1][r] + w(l, r), with w satisfying the quadrangle inequality and monotone on inclusion, opt[l][r−1] ≤ opt[l][r] ≤ opt[l+1][r]. Restricting m to that window makes the DP O(n²).",
                 twists=["Why does restricting the window give O(n²) overall? (The ranges telescope along each diagonal.)"]),
            card("Explain the aliens trick.",
                 "For 'exactly k' problems whose optimum is convex in k, add a penalty λ per chosen group, solve without the count limit while tracking the count used, and binary search λ so the count is k. The answer is the penalised value minus λ·k.",
                 twists=["What goes wrong if f(k) isn't convex?", "How do you handle several counts tying at the same λ?"]),
        ],
        checks=[
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using ll = long long;
                struct Line { ll m, k; ll at(ll x) const { return m * x + k; } };
                bool bad(const Line& a, const Line& b, const Line& c) {
                    return (__int128)(c.k - a.k) * (a.m - b.m) <= (__int128)(b.k - a.k) * (a.m - c.m);
                }
                int main() {
                    vector<ll> a{3, 1, 4, 1, 5};
                    ll C = 10;
                    int n = a.size();
                    vector<ll> S(n + 1, 0), brute(n + 1, LLONG_MAX), dp(n + 1);
                    for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                    brute[0] = dp[0] = 0;
                    for (int i = 1; i <= n; i++)
                        for (int j = 0; j < i; j++) brute[i] = min(brute[i], brute[j] + (S[i] - S[j]) * (S[i] - S[j]) + C);
                    deque<Line> hull{{0, 0}};
                    for (int i = 1; i <= n; i++) {
                        ll x = S[i];
                        while (hull.size() >= 2 && hull[0].at(x) >= hull[1].at(x)) hull.pop_front();
                        dp[i] = hull[0].at(x) + x * x + C;
                        Line nw{-2 * x, dp[i] + x * x};
                        while (hull.size() >= 2 && bad(hull[hull.size() - 2], hull.back(), nw)) hull.pop_back();
                        hull.push_back(nw);
                    }
                    cout << brute[n] << " " << dp[n] << "\\n";
                }
                """, ["96 96", "96 94", "206 206", "Error: CompileError"], 0,
                    "The deque hull gives the same answer as the O(n²) DP: 96. Stress testing against the brute force like this is how you trust a CHT."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using ll = long long;
                struct Line { ll m, k; ll at(ll x) const { return m * x + k; } };
                const int LO = 0, HI = 10;
                vector<Line> t(4 * (HI - LO + 1), Line{0, LLONG_MAX});
                void add(int node, int l, int r, Line nw) {
                    int m = (l + r) / 2;
                    bool left = nw.at(l) < t[node].at(l), mid = nw.at(m) < t[node].at(m);
                    if (mid) swap(t[node], nw);
                    if (l == r) return;
                    if (left != mid) add(2 * node, l, m, nw); else add(2 * node + 1, m + 1, r, nw);
                }
                ll query(int node, int l, int r, int x) {
                    ll res = t[node].at(x);
                    if (l == r) return res;
                    int m = (l + r) / 2;
                    return min(res, x <= m ? query(2 * node, l, m, x) : query(2 * node + 1, m + 1, r, x));
                }
                int main() {
                    add(1, LO, HI, {-1, 10});
                    add(1, LO, HI, {1, 0});
                    add(1, LO, HI, {0, 4});
                    for (int x : {0, 3, 5, 8}) cout << query(1, LO, HI, x) << " ";
                    cout << "\\n";
                }
                """, ["0 3 4 2", "10 7 5 2", "0 3 5 2", "4 4 4 4"], 0,
                    "Lines 10 − x, x and 4: the lowest at 0, 3, 5, 8 is 0, 3, 4, 2. Lines arrived with slopes in no particular order."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                using ll = long long;
                int n, K;
                vector<ll> S, prv, cur;
                ll cost(int j, int i) { return (S[i] - S[j]) * (S[i] - S[j]); }
                void solve(int l, int r, int optl, int optr) {
                    if (l > r) return;
                    int mid = (l + r) / 2, best = optl;
                    cur[mid] = LLONG_MAX;
                    for (int j = optl; j <= min(mid - 1, optr); j++) {
                        if (prv[j] == LLONG_MAX) continue;
                        ll v = prv[j] + cost(j, mid);
                        if (v < cur[mid]) { cur[mid] = v; best = j; }
                    }
                    solve(l, mid - 1, optl, best);
                    solve(mid + 1, r, best, optr);
                }
                int main() {
                    vector<ll> a{4, 1, 3, 2, 5, 1, 2};
                    n = a.size(); K = 3;
                    S.assign(n + 1, 0);
                    for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                    prv.assign(n + 1, LLONG_MAX); prv[0] = 0; cur.assign(n + 1, LLONG_MAX);
                    for (int k = 1; k <= K; k++) { solve(1, n, 0, n - 1); prv = cur; }
                    cout << prv[n] << "\\n";
                }
                """, ["114", "324", "108", "18"], 0,
                    "The best split is {4, 1} {3, 2} {5, 1, 2}: 25 + 25 + 64 = 114. Sums close to 18 / 3 = 6 each keep the squares small.",
                    prompt="Split 4 1 3 2 5 1 2 into 3 groups, cost = Σ (group sum)². What does it print?"),
            predict("""
                vector<long long> a{4, 1, 3, 2, 5};
                int n = a.size();
                vector<long long> S(n + 1, 0);
                for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                vector<vector<long long>> dp(n, vector<long long>(n, 0));
                vector<vector<int>> opt(n, vector<int>(n, 0));
                for (int i = 0; i < n; i++) opt[i][i] = i;
                for (int len = 2; len <= n; len++)
                    for (int l = 0; l + len - 1 < n; l++) {
                        int r = l + len - 1;
                        dp[l][r] = LLONG_MAX;
                        for (int m = opt[l][r - 1]; m <= min(r - 1, opt[l + 1][r]); m++) {
                            long long v = dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l];
                            if (v < dp[l][r]) { dp[l][r] = v; opt[l][r] = m; }
                        }
                    }
                cout << dp[0][n - 1] << "\\n";
                """, ["34", "15", "45", "30"], 0,
                    "Merging adjacent piles 4 1 3 2 5 (cost = size of the merged pile) costs 34 at best; Knuth's window finds the same value as the O(n³) loop."),
            review("An AI's monotone CHT passes small tests but fails when prefix sums reach 10⁷. What's wrong?", """
                bool bad(const Line& a, const Line& b, const Line& c) {
                    return (c.k - a.k) * (a.m - b.m) <= (b.k - a.k) * (a.m - c.m);
                }
                """, ["Line 2: the products reach about 10²¹ and overflow long long; cast to __int128 (or compare in long double)",
                      "Line 2: the comparison should be >=", "Line 1: b should be compared with a only", "Nothing is wrong"], 0,
                   "Intercepts are about S² ≈ 10¹⁴ and slope gaps about 10⁷, so each product is near 10²¹, past long long's 9.2·10¹⁸."),
            review("An AI wrote the recursion of divide and conquer optimisation. It's sometimes wrong. Why?", """
                void solve(int l, int r, int optl, int optr) {
                    if (l > r) return;
                    int mid = (l + r) / 2, best = optl;
                    // ... scan j in [optl, min(mid - 1, optr)] and set best ...
                    solve(l, mid - 1, optl, best);
                    solve(mid + 1, r, best + 1, optr);
                }
                """, ["Line 6: the right half may also use split `best`; pass best, not best + 1",
                      "Line 5: the left half should search [best, optr]", "Line 3: best should start at optr",
                      "Nothing is wrong"], 0,
                   "Monotone means opt(i) ≥ opt(mid) for i > mid, not strictly greater. Excluding best can skip the true optimum."),
            scenario("dp[i] = min over j < i of dp[j] + h[j]·h[i] + c[j], where heights h come in any order and n = 2·10⁵. What do you use?",
                     ["A Li Chao tree over the h range (or compressed h values): O(n log C)", "A monotone deque CHT as is",
                      "Knuth's optimisation", "Divide and conquer optimisation"], 0,
                     "Each j is a line with slope h[j]; neither slopes nor queries are sorted, which a Li Chao tree doesn't need."),
            scenario("Split n = 2·10⁵ exam scores into exactly k groups (k up to n) minimising a convex group cost. dp[k][i] is far too big. What's the standard way out?",
                     ["Aliens trick: penalise each group by λ, solve without k, binary search λ until k groups are used",
                      "Divide and conquer optimisation over all k layers", "Run the DP only for k = 1 and multiply",
                      "Use a bitset"], 0,
                     "D&C still costs O(kn log n), which is O(n² log n) when k ~ n. Lagrangian relaxation removes the k dimension if f(k) is convex."),
            concept("Why does Knuth's optimisation make the interval DP O(n²)?",
                    ["For a fixed length, the windows [opt[l][r−1], opt[l+1][r]] telescope, so each diagonal costs O(n)",
                     "It removes one loop entirely", "It sorts the splits once", "It uses a segment tree over splits"], 0,
                    "Summing opt[l+1][r] − opt[l][r−1] + 1 along a diagonal cancels to O(n); n diagonals give O(n²)."),
            concept("Which condition makes the monotone-deque CHT valid without binary search?",
                    ["Slopes are added in sorted order and queries come in sorted order", "All intercepts are positive",
                     "n is a power of two", "The cost is convex in k"], 0,
                    "Sorted slopes let you append to one end; sorted queries mean the best line only moves forward."),
            fill("Fill in which half the losing line goes to in this Li Chao insert (prints 0 3 4 2).", """
                #include <bits/stdc++.h>
                using namespace std;
                using ll = long long;
                struct Line { ll m, k; ll at(ll x) const { return m * x + k; } };
                vector<Line> t(44, Line{0, LLONG_MAX});
                void add(int node, int l, int r, Line nw) {
                    int m = (l + r) / 2;
                    bool left = nw.at(l) < t[node].at(l), mid = nw.at(m) < t[node].at(m);
                    if (mid) swap(t[node], nw);
                    if (l == r) return;
                    if (____) add(2 * node, l, m, nw); else add(2 * node + 1, m + 1, r, nw);
                }
                ll query(int node, int l, int r, int x) {
                    ll res = t[node].at(x);
                    if (l == r) return res;
                    int m = (l + r) / 2;
                    return min(res, x <= m ? query(2 * node, l, m, x) : query(2 * node + 1, m + 1, r, x));
                }
                int main() {
                    add(1, 0, 10, {-1, 10}); add(1, 0, 10, {1, 0}); add(1, 0, 10, {0, 4});
                    for (int x : {0, 3, 5, 8}) cout << query(1, 0, 10, x) << " ";
                    cout << "\\n";
                }
                """, ["left != mid", "left == mid", "mid"], 0,
                 "If the winner changes between l and m, the lines cross in the left half, so the loser can still win only there.", expect="0 3 4 2"),
            order("Put one step of the monotone CHT in order (slopes decreasing, x increasing).", [
                "ll x = S[i];",
                "while (hull.size() >= 2 && hull[0].at(x) >= hull[1].at(x)) hull.pop_front();",
                "dp[i] = hull[0].at(x) + x * x + C;",
                "Line nw{-2 * x, dp[i] + x * x};",
                "while (hull.size() >= 2 && bad(hull[hull.size() - 2], hull.back(), nw)) hull.pop_back();",
                "hull.push_back(nw);",
            ], "Query first (drop front lines that lost forever), compute dp[i], then insert i's own line after removing lines it makes useless."),
        ],
        hook=hook(
            "CHT is choosing the cheapest mobile plan for your usage: each plan is a line (fixed fee plus per-GB rate), and for any usage the best plan is the lowest line. As your usage only grows, plans that lost once never come back.",
            "Expand the transition; if you see lines, use a hull; if you see monotone splits, divide and conquer or Knuth.",
        ),
    ),
    topic(
        "cp-dp-expectation", "Probability and expected-value DP", "interview", 2, 6, 28,
        covers=[
            "Expected steps with a DP over states",
            "States with self-loops: solving for E",
            "Probabilities and expectations modulo a prime",
            "DP over permutations (insertion DP)",
            "Inclusion-exclusion with DP (derangements)",
            "Markov chains: matrix power and linear systems",
        ],
        brief=md("""
            - `E[s]` = expected steps from state s to the end. `E[end] = 0`, `E[s] = 1 + Σ p(s → t) · E[t]`. Fill from the end backwards when moves only go forward.
            - **Self-loop** with probability q: `E[s] = 1 + q·E[s] + rest` ⇒ `E[s] = (1 + rest) / (1 − q)`. Solve the equation; don't read E[s] while it's still 0.
            - "Print P/Q mod 998244353": the same DP with every division as a multiplication by a **modular inverse**.
            - **Linearity of expectation** works without independence: expected fixed points of a random permutation is 1.
            - **Insertion DP** builds permutations by inserting the next largest element: inversions, descents, records.
            - Cycles between states need a **linear system** (Gaussian elimination, O(s³)); k steps of a chain need **matrix power**.
            - **Trap:** under a modulus, `/` is wrong; multiply by `pow(q, p − 2)`.
        """),
        deep=md("""
            ### Expected steps, backwards
            A shared auto in Gurugram moves along stops 0..n. Each minute, with probability 1/3 it waits (traffic), 1/3 it moves one stop, 1/3 it moves two. The ride ends when it reaches stop n or passes it. Expected minutes from stop 0?

            Let `E[i]` be the expected minutes from stop i; `E[i] = 0` for i ≥ n. For i < n:

            `E[i] = 1 + (1/3)·E[i] + (1/3)·E[i+1] + (1/3)·E[i+2]`

            E[i] is on both sides. Solve: `E[i] = (1 + (E[i+1] + E[i+2]) / 3) · 3/2`. Every other term is a later stop, already known, so a backward loop works. For n = 4, E[0] = 69/16 = 4.3125. Forgetting to solve the self-loop (reading E[i] as 0) gives about 2.04, a plausible-looking wrong answer.

            General rule: write the equation for one state, move all copies of `E[s]` to the left, divide. If states form longer cycles (you can move backwards), there's no fill order; set up one equation per state and solve the system with Gaussian elimination in O(s³), fine for a few hundred states.

            ### Forward probabilities vs backward expectations
            Two equivalent styles:

            - **Backward:** `E[s]` = expected remaining cost from s; answer `E[start]`.
            - **Forward:** `P[s]` = probability of ever being in s (or being there at time t); answer = Σ P[s] × (cost paid at s).

            Backward is usually simpler for "expected time until". Forward is natural when the process has a fixed number of steps or the cost is paid on visiting states.

            ### Modulo a prime
            Contest answers often say "output P · Q⁻¹ mod 998244353". The DP stays the same; every probability becomes a residue. 1/3 is `pow(3, MOD − 2)`, 3/2 is `3 · pow(2, MOD − 2)`. The auto ride's 69/16 prints as 686292997. Because MOD is prime and Q isn't a multiple of it, the inverse exists. Compute inverses of small constants once, outside the loop.

            ```cpp
            ll inv3 = power(3, MOD - 2), k = 3 * power(2, MOD - 2) % MOD;
            for (int i = n - 1; i >= 0; i--)
                E[i] = (1 + (E[i + 1] + E[i + 2]) % MOD * inv3) % MOD * k % MOD;
            ```

            ### Linearity of expectation
            `E[X + Y] = E[X] + E[Y]` always, even when X and Y depend on each other. Write the quantity as a sum of indicators and add their probabilities. Expected fixed points of a random permutation: each position is fixed with probability 1/n, n positions, so 1. Expected draws to collect all 3 kinds of cricket cards: with k kinds already, a new kind comes with probability (3 − k)/3, which takes 3/(3 − k) draws on average, so 3/3 + 3/2 + 3/1 = 5.5.

            ### DP over permutations
            Build a permutation of 1..n by inserting the values 1, 2, ..., n one at a time. Inserting value i into one of i gaps creates between 0 and i − 1 new inversions, depending on the gap, and never changes the old ones. So

            `dp[i][k] = Σ_{j=0}^{min(k, i−1)} dp[i−1][k−j]`

            counts permutations of i elements with k inversions (5 permutations of 4 elements have exactly 2). The inner sum is a window, so prefix sums make it O(nK). Divide by n! for a probability. The same insertion view handles descents and records.

            ### Inclusion-exclusion with DP
            A derangement has no fixed point. Inclusion-exclusion gives `D(n) = Σ (−1)^k C(n, k) (n − k)!`; the DP form is `D(n) = (n − 1)(D(n − 1) + D(n − 2))`, with D(0) = 1 and D(1) = 0. D(5) = 44, so the chance that nobody gets their own tiffin back when 5 tiffins are handed out at random is 44/120 ≈ 0.367 (tending to 1/e). Many contest counts are "inclusion-exclusion over a set of bad events, with a DP computing how many ways pick j bad events".

            ### Markov chains and matrices
            A chain with transition matrix P: the distribution after k steps is `v · P^k`. For k up to 10¹⁸ use fast matrix power, O(s³ log k). With P = [[0.9, 0.1], [0.5, 0.5]] (sunny/rainy), starting sunny, the chance of sun two days later is 0.9·0.9 + 0.1·0.5 = 0.86. Absorbing chains ("expected steps until absorbed") are the linear-system case above.

            ### Precision
            With doubles, print with enough digits (`setprecision(10)`), and avoid subtracting nearly equal numbers. If the answer is required mod p, never mix doubles in.

            Use it when: the statement says "expected", "probability" or "uniformly at random", and the process can be described by a small set of states.
        """),
        interview=[
            card("How do you handle a state that can transition to itself in an expected-value DP?",
                 "Write the equation E = 1 + q·E + Σ others, move the q·E term left and divide: E = (1 + Σ others) / (1 − q). All other terms must already be known.",
                 twists=["What answer do you get if you just run the loop and read E[i] as 0 on the right-hand side?", "What if q = 1?"]),
            card("How do you output a probability as P · Q⁻¹ mod 998244353?",
                 "Run the DP in modular arithmetic, replacing every division by multiplication with the modular inverse (Fermat: q^(MOD−2)), which exists because the modulus is prime.",
                 twists=["Why can't you compute the answer in double and convert at the end?"], trap=True),
            card("What does linearity of expectation let you skip?",
                 "Independence. The expectation of a sum is the sum of expectations, so split a count into indicators and add their probabilities, even when they are dependent.",
                 twists=["Expected number of fixed points of a random permutation of 10⁶ elements?", "Expected number of i with a[i] > a[i+1] in a random permutation of n?"]),
            card("Count permutations of n with exactly k inversions. Approach?",
                 "Insert values 1..n one by one; inserting value i adds 0 to i − 1 inversions. dp[i][k] = sum of dp[i−1][k−j] for j ≤ i − 1, sped up with prefix sums to O(nk).",
                 twists=["What is the maximum possible k for n elements?"]),
            card("States form cycles (you can move back). How do you get expected times?",
                 "There's no fill order, so write one linear equation per state and solve the system by Gaussian elimination, O(s³). For special structure (a line) a tridiagonal solve or expressing E[i] as a·E[0] + b works in O(s).",
                 twists=["What changes if you need the distribution after exactly k steps instead?"]),
        ],
        checks=[
            predict("""
                int n = 4;
                vector<double> E(n + 3, 0.0);
                for (int i = n - 1; i >= 0; i--)
                    E[i] = (1 + (E[i + 1] + E[i + 2]) / 3) * 1.5;
                cout << fixed << setprecision(4) << E[0] << "\\n";
                """, ["4.3125", "2.0370", "6.0000", "2.6667"], 0,
                    "Solving E = 1 + E/3 + (E[i+1] + E[i+2])/3 gives the factor 3/2. Ignoring the self-loop would give 2.0370."),
            predict("""
                const long long MOD = 998244353;
                auto power = [&](long long b, long long e) { long long r = 1; b %= MOD; while (e) { if (e & 1) r = r * b % MOD; b = b * b % MOD; e >>= 1; } return r; };
                int n = 4;
                long long inv3 = power(3, MOD - 2), k = 3 * power(2, MOD - 2) % MOD;
                vector<long long> E(n + 3, 0);
                for (int i = n - 1; i >= 0; i--)
                    E[i] = (1 + (E[i + 1] + E[i + 2]) % MOD * inv3) % MOD * k % MOD;
                cout << E[0] << "\\n";
                """, ["686292997", "4", "69", "332748118"], 0,
                    "The same DP with residues: 69/16 becomes 69 · 16⁻¹ mod 998244353 = 686292997."),
            predict("""
                int n = 3;
                double e = 0;
                for (int k = 0; k < n; k++) e += (double)n / (n - k);
                cout << fixed << setprecision(4) << e << "\\n";
                """, ["5.5000", "3.0000", "6.0000", "4.5000"], 0,
                    "With k kinds collected, a new kind needs n/(n − k) draws on average. By linearity: 1 + 1.5 + 3 = 5.5."),
            predict("""
                int n = 4, K = 2;
                vector<vector<long long>> dp(n + 1, vector<long long>(K + 1, 0));
                dp[0][0] = 1;
                for (int i = 1; i <= n; i++)
                    for (int k = 0; k <= K; k++)
                        for (int j = 0; j <= min(k, i - 1); j++) dp[i][k] += dp[i - 1][k - j];
                cout << dp[n][K] << "\\n";
                """, ["5", "6", "3", "24"], 0,
                    "Permutations of 4 by inversions: 1, 3, 5, 6, 5, 3, 1 for k = 0..6. Exactly 2 inversions: 5."),
            predict("""
                vector<long long> D(6);
                D[0] = 1; D[1] = 0;
                for (int i = 2; i <= 5; i++) D[i] = (i - 1) * (D[i - 1] + D[i - 2]);
                cout << D[5] << " " << fixed << setprecision(4) << D[5] / 120.0 << "\\n";
                """, ["44 0.3667", "53 0.4417", "44 0.3679", "120 1.0000"], 0,
                    "D(5) = 4 · (9 + 2) = 44, and 44/120 ≈ 0.3667; it tends to 1/e ≈ 0.3679 for large n."),
            predict("""
                double P[2][2] = {{0.9, 0.1}, {0.5, 0.5}};
                vector<double> v{1.0, 0.0};
                for (int step = 0; step < 2; step++) {
                    vector<double> w(2, 0.0);
                    for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) w[b] += v[a] * P[a][b];
                    v = w;
                }
                cout << fixed << setprecision(4) << v[0] << "\\n";
                """, ["0.8600", "0.8100", "0.9000", "0.8333"], 0,
                    "Sun stays sun (0.81) or goes rain then back to sun (0.05). The long-run share of sun would be 0.8333."),
            review("An AI computes an expected value mod 998244353. What's wrong?", """
                const long long MOD = 998244353;
                // E[i] = 1 + (E[i+1] + E[i+2]) / 2
                for (int i = n - 1; i >= 0; i--)
                    E[i] = (1 + (E[i + 1] + E[i + 2]) / 2) % MOD;
                """, ["Line 4: integer division by 2 is not division mod p; multiply by the inverse of 2 instead",
                      "Line 1: the modulus should be 10⁹ + 7", "Line 3: the loop should go forwards", "Nothing is wrong"], 0,
                   "E values are residues, not real numbers; halving a residue means multiplying by (MOD + 1)/2, the inverse of 2."),
            review("An AI's expected-steps DP has a 'stay put' move with probability 1/3. Its answers are too small. Why?", """
                vector<double> E(n + 3, 0.0);
                for (int i = n - 1; i >= 0; i--)
                    E[i] = 1 + E[i] / 3 + E[i + 1] / 3 + E[i + 2] / 3;
                """, ["Line 3: E[i] on the right is still 0; solve the equation for E[i] first",
                      "Line 3: should divide by 2, not 3", "Line 2: loop direction is wrong", "Nothing is wrong"], 0,
                   "The self-loop term needs algebra: E[i] = (1 + (E[i+1] + E[i+2])/3) / (2/3)."),
            scenario("A board game on 300 cells has snakes that send you backwards, and you need the expected number of turns. Your backward DP gives garbage. Why, and what fixes it?",
                     ["Moves form cycles, so there's no fill order; set up 300 equations and solve with Gaussian elimination",
                      "Use long double instead of double", "Fill the DP forwards instead", "Multiply the answer by 6"], 0,
                     "A snake makes a later state depend on an earlier one. 300³ = 2.7·10⁷ operations is cheap."),
            concept("Which is true about linearity of expectation?",
                    ["E[X + Y] = E[X] + E[Y] even when X and Y are dependent", "It needs X and Y to be independent",
                     "It works for products: E[XY] = E[X]E[Y] always", "It only holds for indicator variables"], 0,
                    "Independence is needed for products, not sums. That's why indicator sums are so useful."),
            fill("Fill in the denominator for a state that stays put with probability 1/3 (prints 4.3125).", """
                int n = 4;
                vector<double> E(n + 3, 0.0);
                for (int i = n - 1; i >= 0; i--)
                    E[i] = (1 + (E[i + 1] + E[i + 2]) / 3) / ____;
                cout << fixed << setprecision(4) << E[0] << "\\n";
                """, ["(1 - 1.0 / 3)", "(1.0 / 3)", "1", "(1 + 1.0 / 3)"], 0,
                 "Moving q·E to the left leaves (1 − q)·E. With q = 1/3 that's dividing by 2/3.", expect="4.3125"),
            order("Put the lines in order: probability that two dice sum to 7, printed mod 998244353 (prints 166374059).", [
                "const long long MOD = 998244353;",
                "auto power = [&](long long b, long long e) { long long r = 1; while (e) { if (e & 1) r = r * b % MOD; b = b * b % MOD; e >>= 1; } return r; };",
                "long long good = 0;",
                "for (int a = 1; a <= 6; a++) for (int b = 1; b <= 6; b++) good += (a + b == 7);",
                "cout << good % MOD * power(36, MOD - 2) % MOD << \"\\n\";",
            ], "Modulus, fast power, count the 6 good outcomes of 36, then multiply by the inverse of 36 (6/36 = 1/6).", expect="166374059"),
        ],
        hook=hook(
            "Expected-value DP is planning a Delhi metro trip: from each station you know the average time left, so the answer at your station is one ride plus the average over where that ride takes you. If the train can sit still, you solve for your own wait first.",
            "E[s] = 1 + Σ p·E[next]; move self-loops left; divide by inverses mod p.",
        ),
    ),
    topic(
        "cp-dp-intervals", "Interval DP", "interview", 2, 6, 28,
        covers=[
            "dp[l][r] over segments",
            "Merging-piles style problems (cost of combining neighbours)",
            "Palindromic segment DP",
            "O(n³) and Knuth for O(n²)",
            "Iterating by length (or l downwards)",
            "Reconstructing the split",
        ],
        brief=md("""
            - State: `dp[l][r]` = best answer for the segment `a[l..r]`. Base: segments of length 1 (or 0).
            - **Split transition:** `dp[l][r] = min over m of dp[l][m] + dp[m+1][r] + cost(l, r)`: O(n) per cell, **O(n³)** total, fine for n ≤ 400-500.
            - **End transition:** look only at `a[l]` and `a[r]`: palindromes, taking from either end. O(1) per cell, O(n²).
            - Fill order: by **length** from 2 to n, or `l` from n − 1 down to 0 with `r` from l + 1 up. Every shorter segment must be ready.
            - Use prefix sums for `cost(l, r)` = segment sum.
            - Store the best `m` in `split[l][r]` to print the plan; it also feeds **Knuth** (O(n²)) when the cost allows.
            - **Trap:** looping `l` upwards reads `dp[l+1][r]` before it is computed.
        """),
        deep=md("""
            ### The shape
            Some problems are about a row of things where you repeatedly combine or remove **neighbours**: merging sacks, multiplying a chain of matrices, cutting a bar, deleting a substring that collapses its sides together. The last operation on a segment splits it into two independent smaller segments, so the state is the segment itself.

            ### Merging neighbours
            A kirana wholesaler has n sacks in a row with weights a[i]. Two adjacent sacks (or merged piles) can be combined; the cost is the total weight of the new pile. Combine all into one at minimum cost.

            The last merge of `[l, r]` joins some `[l, m]` and `[m+1, r]`, each already merged optimally, and costs `sum(l, r)` whatever m is:

            ```cpp
            vector<ll> S(n + 1, 0);
            for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
            vector<vector<ll>> dp(n, vector<ll>(n, 0));
            vector<vector<int>> split(n, vector<int>(n, -1));
            for (int len = 2; len <= n; len++)
                for (int l = 0; l + len - 1 < n; l++) {
                    int r = l + len - 1;
                    dp[l][r] = LLONG_MAX;
                    for (int m = l; m < r; m++) {
                        ll v = dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l];
                        if (v < dp[l][r]) { dp[l][r] = v; split[l][r] = m; }
                    }
                }
            ```

            For 3 2 4 1 the best cost is 20: ((3 2) (4 1)). O(n³) time, O(n²) memory: n = 500 gives about 2·10⁷ steps. Note this is different from the greedy "merge any two smallest" (Huffman), which is optimal only when **any** two piles may be merged, not just neighbours.

            ### Fill order
            `dp[l][r]` reads segments strictly inside `[l, r]`. Two safe orders:

            - **By length:** all length-2 segments, then length 3, and so on.
            - **l downwards, r upwards:** `for (l = n − 1; l >= 0; l--) for (r = l + 1; r < n; r++)`. When you reach (l, r), every (l', r') with l' > l is done, and (l, r') with r' < r is done.

            Looping l upwards from 0 reads `dp[m+1][r]` while it is still 0; on 3 2 4 1 that prints 10, an impossible answer.

            ### Palindromic segments
            Minimum characters to insert to make s a palindrome:

            ```cpp
            for (int l = n - 1; l >= 0; l--)
                for (int r = l + 1; r < n; r++)
                    dp[l][r] = s[l] == s[r] ? dp[l + 1][r - 1] : 1 + min(dp[l + 1][r], dp[l][r - 1]);
            ```

            "tiffin" needs 2 insertions. Related cells: longest palindromic subsequence (`+2` when ends match, else max of dropping one end; "banana" gives 5, "anana"), and `pal[l][r]` = whether `s[l..r]` is a palindrome (`s[l] == s[r] && pal[l+1][r-1]`), which counts palindromic substrings in O(n²) and feeds "minimum cuts into palindromes" as a 1D DP on top.

            ### Reconstructing the split
            Keep `split[l][r]` and recurse:

            ```cpp
            string show(int l, int r) {
                if (l == r) return to_string(a[l]);
                int m = split[l][r];
                return "(" + show(l, m) + " " + show(m + 1, r) + ")";
            }
            ```

            For 4 1 3 2 5 this prints `((4 (1 3)) (2 5))` with total cost 34 (ties broken by the first minimum).

            ### Knuth: from O(n³) to O(n²)
            When `cost(l, r)` satisfies the quadrangle inequality and is monotone on inclusion, as the segment sum does, the best split moves monotonically: `split[l][r−1] ≤ split[l][r] ≤ split[l+1][r]`. Searching only that window makes each diagonal O(n) and the DP O(n²), so n = 5000 becomes feasible. Not every interval DP qualifies; when unsure, stress test against the O(n³) version.

            ### Variants to recognise
            | statement | transition |
            |---|---|
            | combine neighbours, cost = total | split m, + sum(l, r) |
            | cut a bar at marked points | split at a mark, + length of the piece |
            | remove ends, two players | `max(a[l] − dp[l+1][r], a[r] − dp[l][r−1])` |
            | make palindrome / longest palindromic subsequence | compare s[l] and s[r] |
            | "remove a block of equal colours, sides join" | extra dimension: how many equal to a[r] are attached |

            Use it when: operations act on contiguous blocks that shrink or merge, and the last operation splits the problem into independent left and right parts.
        """),
        interview=[
            card("What makes a problem an interval DP?",
                 "Operations act on contiguous segments, and the final operation on a segment leaves independent left and right parts (or peels an end). Then dp[l][r] over all O(n²) segments, combined by a split point or by the two ends.",
                 twists=["Why doesn't the 'merge the two smallest piles' greedy work when only neighbours can merge?"], trap=True),
            card("In what order must you fill dp[l][r]?",
                 "So that every segment strictly inside [l, r] is done first: by increasing length, or l from n − 1 down to 0 with r increasing. Looping l upwards reads unfilled cells.",
                 twists=["Does the order 'r upwards outside, l downwards inside' also work?"]),
            card("Give the DP for the minimum insertions to make a string a palindrome.",
                 "If s[l] == s[r] then dp[l][r] = dp[l+1][r−1], else 1 + min(dp[l+1][r], dp[l][r−1]). It equals n minus the longest palindromic subsequence. O(n²) time; O(n) memory with rolling rows.",
                 twists=["How do you get the number of deletions instead? (Same number.)"]),
            card("Your interval DP is O(n³) and n = 5000. Options?",
                 "Check whether Knuth's optimisation applies (cost satisfies the quadrangle inequality and is monotone), restricting splits to [opt[l][r−1], opt[l+1][r]] for O(n²). Otherwise look for a different formulation; 1.25·10¹¹ won't pass.",
                 twists=["How would you convince yourself Knuth's condition holds in a contest?"]),
        ],
        checks=[
            predict("""
                vector<long long> a{3, 2, 4, 1};
                int n = a.size();
                vector<long long> S(n + 1, 0);
                for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                vector<vector<long long>> dp(n, vector<long long>(n, 0));
                for (int len = 2; len <= n; len++)
                    for (int l = 0; l + len - 1 < n; l++) {
                        int r = l + len - 1;
                        dp[l][r] = LLONG_MAX;
                        for (int m = l; m < r; m++) dp[l][r] = min(dp[l][r], dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l]);
                    }
                cout << dp[0][n - 1] << "\\n";
                """, ["20", "19", "10", "23"], 0,
                    "Merge 3+2 (5), 4+1 (5), then 5+5 (10): 20. Merging 1 with 2 first isn't allowed; they aren't neighbours."),
            predict("""
                vector<long long> a{3, 2, 4, 1};
                int n = a.size();
                vector<long long> S(n + 1, 0);
                for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                vector<vector<long long>> dp(n, vector<long long>(n, 0));
                for (int l = 0; l < n; l++)
                    for (int r = l + 1; r < n; r++) {
                        dp[l][r] = LLONG_MAX;
                        for (int m = l; m < r; m++) dp[l][r] = min(dp[l][r], dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l]);
                    }
                cout << dp[0][n - 1] << "\\n";
                """, ["10", "20", "0", "Error: RuntimeError"], 0,
                    "With l upwards, dp[m+1][r] for m + 1 > l is still 0 when it's read, so the answer is just the final merge's cost.",
                    prompt="Same DP, but l loops upwards. What does it print?"),
            predict("""
                string s = "tiffin";
                int n = s.size();
                vector<vector<int>> dp(n, vector<int>(n, 0));
                for (int l = n - 1; l >= 0; l--)
                    for (int r = l + 1; r < n; r++)
                        dp[l][r] = s[l] == s[r] ? dp[l + 1][r - 1] : 1 + min(dp[l + 1][r], dp[l][r - 1]);
                cout << dp[0][n - 1] << "\\n";
                """, ["2", "4", "3", "1"], 0,
                    "The longest palindromic subsequence is \"iffi\" (4 letters), so 6 − 4 = 2 insertions are needed."),
            predict("""
                string s = "banana";
                int n = s.size();
                vector<vector<int>> dp(n, vector<int>(n, 0));
                for (int l = n - 1; l >= 0; l--) {
                    dp[l][l] = 1;
                    for (int r = l + 1; r < n; r++)
                        dp[l][r] = s[l] == s[r] ? dp[l + 1][r - 1] + 2 : max(dp[l + 1][r], dp[l][r - 1]);
                }
                cout << dp[0][n - 1] << "\\n";
                """, ["5", "3", "6", "4"], 0,
                    "\"anana\" is a palindromic subsequence of length 5."),
            predict("""
                string s = "banana";
                int n = s.size(), count = 0;
                vector<vector<bool>> pal(n, vector<bool>(n, false));
                for (int l = n - 1; l >= 0; l--)
                    for (int r = l; r < n; r++) {
                        pal[l][r] = s[l] == s[r] && (r - l < 2 || pal[l + 1][r - 1]);
                        count += pal[l][r];
                    }
                cout << count << "\\n";
                """, ["10", "9", "6", "15"], 0,
                    "6 single letters, \"ana\" twice, \"nan\" and \"anana\": 10 palindromic substrings."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                vector<long long> a{4, 1, 3, 2, 5};
                vector<vector<int>> split;
                string show(int l, int r) {
                    if (l == r) return to_string(a[l]);
                    int m = split[l][r];
                    return "(" + show(l, m) + " " + show(m + 1, r) + ")";
                }
                int main() {
                    int n = a.size();
                    vector<long long> S(n + 1, 0);
                    for (int i = 0; i < n; i++) S[i + 1] = S[i] + a[i];
                    vector<vector<long long>> dp(n, vector<long long>(n, 0));
                    split.assign(n, vector<int>(n, -1));
                    for (int len = 2; len <= n; len++)
                        for (int l = 0; l + len - 1 < n; l++) {
                            int r = l + len - 1;
                            dp[l][r] = LLONG_MAX;
                            for (int m = l; m < r; m++) {
                                long long v = dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l];
                                if (v < dp[l][r]) { dp[l][r] = v; split[l][r] = m; }
                            }
                        }
                    cout << dp[0][n - 1] << " " << show(0, n - 1) << "\\n";
                }
                """, ["34 ((4 (1 3)) (2 5))", "34 (((4 1) 3) (2 5))", "35 ((4 (1 3)) (2 5))", "34 (4 ((1 3) (2 5)))"], 0,
                    "split[l][r] records the first best m; recursing on it rebuilds the merge plan."),
            review("An AI's interval DP for merging neighbours is correct but TLEs at n = 400. Why?", """
                for (int len = 2; len <= n; len++)
                    for (int l = 0; l + len - 1 < n; l++) {
                        int r = l + len - 1;
                        for (int m = l; m < r; m++) {
                            long long sum = 0;
                            for (int k = l; k <= r; k++) sum += a[k];
                            dp[l][r] = min(dp[l][r], dp[l][m] + dp[m + 1][r] + sum);
                        }
                    }
                """, ["Lines 5-6: recomputing the segment sum inside the split loop makes it O(n⁴); use prefix sums",
                      "Line 1: lengths should start at 1", "Line 4: m should go up to r", "Nothing is wrong"], 0,
                   "n⁴ = 2.6·10¹⁰. The sum doesn't depend on m at all; compute it once per (l, r) or from prefix sums."),
            review("An AI fills a palindrome DP like this and gets wrong answers. What's wrong?", """
                for (int l = 0; l < n; l++)
                    for (int r = l + 1; r < n; r++)
                        dp[l][r] = s[l] == s[r] ? dp[l + 1][r - 1]
                                                : 1 + min(dp[l + 1][r], dp[l][r - 1]);
                """, ["Line 1: dp[l + 1][...] isn't filled yet when l goes upwards; loop l from n − 1 down",
                      "Line 3: should be dp[l + 1][r + 1]", "Line 4: should be max", "Nothing is wrong"], 0,
                   "The cell depends on row l + 1, so row l + 1 must be done first."),
            scenario("Cutting a long barfi bar at 3000 marked points, each cut costs the current piece's length. Your O(m³) interval DP over marks is too slow. What do you try?",
                     ["Knuth's optimisation: the cost is a segment length (monotone, quadrangle inequality), so restrict splits for O(m²)",
                      "Greedy: always cut in the middle", "Sort the marks by gap size", "A segment tree over marks"], 0,
                     "m³ = 2.7·10¹⁰. With Knuth's window the DP is about 9·10⁶ steps. Stress test it against O(m³) on small inputs."),
            concept("Why is 'iterate by length' a valid order for dp[l][r] with split transitions?",
                    ["Every segment a cell reads is strictly shorter, so it was filled in an earlier length round",
                     "Segments of equal length never depend on each other only by luck", "It makes the DP O(n²)",
                     "Because dp is symmetric"], 0,
                    "[l, m] and [m+1, r] are both shorter than [l, r]."),
            fill("Fill in the matching-ends transition (prints 2 for \"tiffin\").", """
                string s = "tiffin";
                int n = s.size();
                vector<vector<int>> dp(n, vector<int>(n, 0));
                for (int l = n - 1; l >= 0; l--)
                    for (int r = l + 1; r < n; r++)
                        dp[l][r] = s[l] == s[r] ? ____ : 1 + min(dp[l + 1][r], dp[l][r - 1]);
                cout << dp[0][n - 1] << "\\n";
                """, ["dp[l + 1][r - 1]", "dp[l + 1][r - 1] + 2", "1 + dp[l + 1][r - 1]", "dp[l + 1][r]"], 0,
                 "Matching ends cost nothing: solve the inside. The + 2 belongs to the longest-palindromic-subsequence DP, and dp[l + 1][r] wrongly throws away a matched letter.", expect="2"),
            order("Put the interval DP loops in order (merging 3 2 4 1, prints 20).", [
                "vector<long long> a{3, 2, 4, 1}, S{0, 3, 5, 9, 10};",
                "int n = 4;",
                "vector<vector<long long>> dp(n, vector<long long>(n, 0));",
                "for (int len = 2; len <= n; len++)",
                "    for (int l = 0, r = len - 1; r < n; l++, r++) {",
                "        dp[l][r] = LLONG_MAX;",
                "        for (int m = l; m < r; m++) dp[l][r] = min(dp[l][r], dp[l][m] + dp[m + 1][r] + S[r + 1] - S[l]);",
                "    }",
                "cout << dp[0][n - 1] << \"\\n\";",
            ], "Data and prefix sums, the table, length outside, the segment, reset to infinity, try every split, then print the whole segment.", expect="20"),
        ],
        hook=hook(
            "Interval DP is folding a long rangoli strip: whatever the last fold is, it joins a left part and a right part that were each folded the best way already. Try every place for the last fold.",
            "dp[l][r] from shorter segments; fill by length; remember the split.",
        ),
    ),
    topic(
        "cp-dp-counting", "Counting DP with combinatorics", "interview", 3, 6, 28,
        covers=[
            "Counting sequences with constraints",
            "Partitions and compositions",
            "DP with prefix sums for speed",
            "Counting modulo a prime (and negative remainders)",
            "Inclusion-exclusion with DP",
            "States that count, not optimise: count each object once",
        ],
        brief=md("""
            - A counting DP replaces `min`/`max` with `+`. Correctness now means **every object is counted exactly once**: one canonical way to build it.
            - **Sequences:** `dp[i][v]` = ways for the first i elements ending in value v.
            - **Compositions** (order matters) vs **partitions** (order doesn't): loop parts outside to count partitions, sums outside for compositions.
            - When a transition sums a **range** of previous states, keep prefix sums: O(n·m) instead of O(n·m²).
            - Take everything mod p; after subtracting, add p back: `(a - b + MOD) % MOD`.
            - **Inclusion-exclusion:** count with a constraint relaxed, subtract the ways that break it, add back double subtractions.
            - **Trap:** `(pre[r] - pre[l]) % MOD` can be negative in C++; the answer prints as a negative number.
        """),
        deep=md("""
            ### Count, don't optimise
            In an optimisation DP, reaching the same state twice is harmless: you keep the better value. In a counting DP it doubles the count. So design the state so every object (sequence, partition, tiling) has **exactly one** path through the DP. Typical tools: fix an order (parts in non-increasing order), decide one element at a time left to right, or always extend the canonical "first" choice.

            ### Sequences with constraints
            A temperature log has n readings, each from 1..m, and consecutive readings differ by at most d. How many logs are possible?

            `dp[i][v] = Σ dp[i−1][u]` over `|u − v| ≤ d`

            That is O(n·m·d). The inner sum is a contiguous range of the previous row, so build prefix sums of row i − 1 and read each range in O(1):

            ```cpp
            for (int i = 1; i < n; i++) {
                vector<ll> pre(m + 1, 0);
                for (int u = 1; u <= m; u++) pre[u] = (pre[u - 1] + dp[u]) % MOD;
                for (int v = 1; v <= m; v++) {
                    int lo = max(1, v - d), hi = min(m, v + d);
                    nd[v] = (pre[hi] - pre[lo - 1] + MOD) % MOD;
                }
                swap(dp, nd);
            }
            ```

            O(n·m) overall. For n = 4, m = 3, d = 1 there are 41 logs. Prefix sums over the previous layer are the single most common speed-up in counting DPs.

            ### Compositions and partitions
            - **Compositions** of n (ordered sums, 1 + 2 ≠ 2 + 1) into parts ≤ k: `dp[s] = dp[s−1] + ... + dp[s−k]`, a sliding window; with k = 2 you get Fibonacci (5 has 8 compositions into 1s and 2s).
            - **Partitions** (unordered): process part sizes one at a time, like coin change with coins outside: `for (p = 1..n) for (s = p..n) dp[s] += dp[s − p]`. p(10) = 42.
            - **Distinct parts:** the same loop but s downwards (0/1 knapsack): 10 partitions of 10.
            - **Exactly k parts:** `P(n, k) = P(n − 1, k − 1) + P(n − k, k)`: either some part is 1 (remove it) or all parts are ≥ 2 (subtract 1 from each). P(8, 3) = 5.

            The loop-order rule from knapsack decides which one you count: it's the canonical-order idea in code.

            ### Modulo a prime
            Counts explode, so problems ask mod 10⁹+7 or 998244353. Add and multiply mod p as you go (`1LL * a * b % MOD`). Subtraction is where people slip: in C++ `%` keeps the sign of the left operand, so `(5 − 10) % MOD` is −5. Always write `((a − b) % MOD + MOD) % MOD`, or `a − b + MOD` when both are already reduced. Division needs a modular inverse.

            ### Inclusion-exclusion with DP
            Count solutions of x₁ + x₂ + x₃ = 10 with 0 ≤ xᵢ ≤ 4. Without the upper bound, stars and bars gives C(12, 2) = 66. Subtract solutions where some xᵢ ≥ 5 (substitute xᵢ' = xᵢ − 5): C(3, 1)·C(7, 2) = 63. Add back two variables ≥ 5: C(3, 2)·C(2, 2) = 3. Total 66 − 63 + 3 = 6.

            ```cpp
            for (int j = 0; j <= k && j * (L + 1) <= S; j++) {
                ll term = C(k, j) * C(S - j * (L + 1) + k - 1, k - 1) % MOD;
                ans = (ans + (j % 2 ? MOD - term : term)) % MOD;
            }
            ```

            When the "bad events" aren't symmetric, a DP computes, for each j, the number of ways to choose j bad events with a sign, and the remaining freedom is counted by a formula. Derangements and "no two equal neighbours" counts are classic shapes.

            ### Checking a counting DP
            Counting bugs don't fail loudly. Before submitting, brute force all objects for tiny n (n ≤ 6) and compare. A double-count usually shows up as a too-large answer on n = 3.

            Use it when: the question says "how many ways" or "number of sequences/arrays/partitions", usually mod a prime.
        """),
        interview=[
            card("What changes when a DP counts instead of optimising?",
                 "Transitions add instead of taking min/max, and every object must be built by exactly one path; any ambiguity double counts. Fix a canonical order or decide one position at a time.",
                 twists=["Your count is exactly twice the expected answer on small tests. What do you suspect?"]),
            card("Partitions vs compositions of n: how does the code differ?",
                 "With part sizes in the outer loop and sums inner, each multiset of parts is counted once (partitions). With sums outer and parts inner, every order is counted (compositions).",
                 twists=["Which loop order counts partitions into distinct parts?"], trap=True),
            card("How do prefix sums speed up a counting DP?",
                 "When dp[i][v] sums a contiguous range of dp[i−1][·], precompute prefix sums of row i − 1 and read the range in O(1), dropping a factor of the range length.",
                 twists=["What do you add after the subtraction in modular arithmetic, and why?"]),
            card("Count x₁ + ... + x_k = S with 0 ≤ xᵢ ≤ L.",
                 "Inclusion-exclusion over the set of variables forced above L: Σ_j (−1)^j C(k, j) C(S − j(L + 1) + k − 1, k − 1). Alternatively a DP over variables with a sliding-window sum, O(kS).",
                 twists=["Which method do you pick when k = 10⁵ and S = 10⁵?"]),
        ],
        checks=[
            predict("""
                const long long MOD = 1e9 + 7;
                int n = 4, m = 3, d = 1;
                vector<long long> dp(m + 1, 1), nd(m + 1);
                dp[0] = 0;
                for (int i = 1; i < n; i++) {
                    vector<long long> pre(m + 1, 0);
                    for (int u = 1; u <= m; u++) pre[u] = (pre[u - 1] + dp[u]) % MOD;
                    for (int v = 1; v <= m; v++) {
                        int lo = max(1, v - d), hi = min(m, v + d);
                        nd[v] = (pre[hi] - pre[lo - 1] + MOD) % MOD;
                    }
                    swap(dp, nd);
                }
                long long total = 0;
                for (int v = 1; v <= m; v++) total += dp[v];
                cout << total << "\\n";
                """, ["41", "81", "27", "17"], 0,
                    "Of the 3⁴ = 81 logs, 41 keep every step within 1. The prefix sums make each row O(m)."),
            predict("""
                int n = 5, k = 2;
                vector<long long> dp(n + 1, 0);
                dp[0] = 1;
                for (int s = 1; s <= n; s++)
                    for (int j = 1; j <= k && j <= s; j++) dp[s] += dp[s - j];
                cout << dp[n] << "\\n";
                """, ["8", "3", "5", "13"], 0,
                    "Compositions of 5 into 1s and 2s follow Fibonacci: 1, 1, 2, 3, 5, 8."),
            predict("""
                int n = 10;
                vector<long long> p(n + 1, 0), q(n + 1, 0);
                p[0] = q[0] = 1;
                for (int part = 1; part <= n; part++) {
                    for (int s = part; s <= n; s++) p[s] += p[s - part];
                    for (int s = n; s >= part; s--) q[s] += q[s - part];
                }
                cout << p[n] << " " << q[n] << "\\n";
                """, ["42 10", "512 42", "42 42", "10 42"], 0,
                    "p(10) = 42 partitions; going downwards uses each part size at most once, giving the 10 partitions into distinct parts."),
            predict("""
                int N = 8, K = 3;
                vector<vector<long long>> P(N + 1, vector<long long>(K + 1, 0));
                P[0][0] = 1;
                for (int n = 1; n <= N; n++)
                    for (int k = 1; k <= K; k++)
                        P[n][k] = P[n - 1][k - 1] + (n >= k ? P[n - k][k] : 0);
                cout << P[N][K] << "\\n";
                """, ["5", "21", "10", "3"], 0,
                    "8 into exactly 3 parts: 6+1+1, 5+2+1, 4+3+1, 4+2+2, 3+3+2."),
            predict("""
                const long long MOD = 998244353;
                long long a = 5, b = 10;
                cout << (a - b) % MOD << " " << (a - b + MOD) % MOD << "\\n";
                """, ["-5 998244348", "998244348 998244348", "5 998244348", "-5 -5"], 0,
                    "C++ keeps the sign of the dividend, so (5 − 10) % MOD is −5. Adding MOD first gives the proper residue."),
            predict("""
                auto C = [](int n, int r) -> long long {
                    if (r < 0 || r > n) return 0;
                    long long res = 1;
                    for (int i = 0; i < r; i++) res = res * (n - i) / (i + 1);
                    return res;
                };
                int k = 3, S = 10, L = 4;
                long long ans = 0;
                for (int j = 0; j <= k && j * (L + 1) <= S; j++)
                    ans += (j % 2 ? -1 : 1) * C(k, j) * C(S - j * (L + 1) + k - 1, k - 1);
                cout << ans << "\\n";
                """, ["6", "66", "3", "9"], 0,
                    "66 unrestricted solutions, minus 63 with some variable ≥ 5, plus 3 with two: 6 (the permutations of 4+4+2 and 4+3+3)."),
            review("An AI counts the number of ways to pay ₹S with coins {1, 2, 5}, where order doesn't matter. Its answers are too big. Why?", """
                vector<long long> ways(S + 1, 0);
                ways[0] = 1;
                for (int s = 1; s <= S; s++)
                    for (int c : {1, 2, 5})
                        if (s >= c) ways[s] += ways[s - c];
                """, ["Lines 3-4: amounts outside counts every order (1+2 and 2+1); put the coin loop outside",
                      "Line 2: ways[0] should be 0", "Line 5: should be ways[s] = max(...)", "Nothing is wrong"], 0,
                   "With coins outside, each multiset is built in one fixed coin order, so it's counted once."),
            review("An AI's counting DP with prefix sums prints negative numbers on big tests. What's wrong?", """
                const long long MOD = 1e9 + 7;
                for (int v = 1; v <= m; v++) {
                    int lo = max(1, v - d), hi = min(m, v + d);
                    nd[v] = (pre[hi] - pre[lo - 1]) % MOD;
                }
                """, ["Line 4: pre values are reduced mod p, so the difference can be negative; add MOD before taking %",
                      "Line 3: lo should be v - d - 1", "Line 1: the modulus is wrong", "Nothing is wrong"], 0,
                   "pre[hi] may have wrapped past MOD while pre[lo − 1] hasn't. Write (pre[hi] − pre[lo − 1] + MOD) % MOD."),
            scenario("You count arrays of length n = 3000 with values 1..3000 where neighbours differ by at most d. Your DP sums the allowed previous values directly and TLEs. What's the fix?",
                     ["Prefix sums over the previous row so each state is O(1): O(n·m) ≈ 9·10⁶", "Use a map instead of a vector",
                      "Memoise recursively", "Switch to doubles"], 0,
                     "The direct sum is O(n·m·d), up to 2.7·10¹⁰. The allowed values form a range, which prefix sums read in O(1)."),
            concept("What must be true of a counting DP's transitions?",
                    ["Each object is built by exactly one sequence of transitions", "Every state is reached at least twice",
                     "Transitions must use min", "States must be sorted"], 0,
                    "Two paths to the same object count it twice; a canonical construction order prevents that."),
            fill("Fill in the second case of the 'exactly k parts' recurrence (prints 5).", """
                int N = 8, K = 3;
                vector<vector<long long>> P(N + 1, vector<long long>(K + 1, 0));
                P[0][0] = 1;
                for (int n = 1; n <= N; n++)
                    for (int k = 1; k <= K; k++)
                        P[n][k] = P[n - 1][k - 1] + (n >= k ? ____ : 0);
                cout << P[N][K] << "\\n";
                """, ["P[n - k][k]", "P[n - 1][k]", "P[n - k][k - 1]", "P[n][k - 1]"], 0,
                 "If every part is at least 2, subtract 1 from each of the k parts: a partition of n − k into exactly k parts.", expect="5"),
            order("Put the lines in order: count partitions of 6 (prints 11).", [
                "int n = 6;",
                "vector<long long> p(n + 1, 0);",
                "p[0] = 1;",
                "for (int part = 1; part <= n; part++)",
                "    for (int s = part; s <= n; s++) p[s] += p[s - part];",
                "cout << p[n] << \"\\n\";",
            ], "Size, table, the empty partition, part sizes outside, sums inside (upwards, parts may repeat), print.", expect="11"),
        ],
        hook=hook(
            "Counting DP is a wedding caterer counting thalis: if the dal can be placed before or after the sabzi and you count both, you've doubled the guests. Fix one serving order and count each thali once.",
            "Add instead of min; one canonical path per object; prefix sums for ranges; + MOD after -.",
        ),
    ),
    topic(
        "cp-dp-strings", "DP on strings and automata", "mastery", 2, 7, 35,
        covers=[
            "DP over KMP or Aho-Corasick automaton states",
            "Counting strings that avoid patterns",
            "Edit-distance style variants",
            "Subsequence counting (occurrences, distinct subsequences)",
            "Lexicographic k-th answers from counts",
            "Matrix power on automaton DPs for huge n",
        ],
        brief=md("""
            - To count strings of length n that **avoid** a pattern, build the pattern's **KMP automaton**: state = length of the longest pattern prefix that ends the text so far. DP over `(position, state)`, never entering the full-match state.
            - Many patterns: the same DP on an **Aho-Corasick** automaton, with "bad" marks pushed along failure links.
            - **Subsequence occurrences** of t in s: `dp[j] += dp[j−1]` when `s[i] == t[j−1]`, with j going **down**.
            - **Distinct subsequences:** `dp = 2·dp − dp_before_last_same_char`.
            - **k-th lexicographic** string: count completions from every state, then walk choosing the smallest letter whose count ≥ k. Cap counts to avoid overflow.
            - n up to 10¹⁸: the automaton DP is a matrix; use fast matrix power.
            - **Trap:** looping j upwards in subsequence counting reuses one character twice.
        """),
        deep=md("""
            ### Why an automaton
            "Count strings of length n over {a, b} that don't contain `aba`." A brute force needs the whole string. But to know whether the next letter completes `aba`, you only need how much of `aba` the current text ends with: 0, 1 (`a`) or 2 (`ab`). That number is a state of the **KMP automaton**, and the transition on a letter is what the prefix function computes:

            ```cpp
            string P = "aba";
            int m = P.size();
            vector<int> pi(m, 0);
            for (int i = 1; i < m; i++) {
                int k = pi[i - 1];
                while (k && P[i] != P[k]) k = pi[k - 1];
                if (P[i] == P[k]) k++;
                pi[i] = k;
            }
            vector<array<int, 2>> go(m + 1);
            for (int st = 0; st <= m; st++)
                for (int c = 0; c < 2; c++) {
                    char ch = 'a' + c;
                    if (st < m && P[st] == ch) go[st][c] = st + 1;
                    else go[st][c] = st ? go[pi[st - 1]][c] : 0;
                }
            ```

            Then `dp[i][st]` = number of length-i strings ending in state st that never reached m. Each step tries every letter; transitions into m are dropped. For n = 5 there are 21 such strings (of 32). Time O(n · m · Σ).

            Variants are the same DP with different bookkeeping: "contains the pattern at least once" (total minus avoiders, or a sticky state m), "exactly k occurrences" (add a count dimension, and from state m continue with `go[m]`), "maximise occurrences" (max instead of +).

            ### Many patterns: Aho-Corasick
            For a list of banned words (spam filter, profanity in usernames), build a trie of all patterns with failure links (the multi-pattern version of the prefix function). A node is **bad** if it ends a pattern or its failure link is bad; mark that while building in BFS order. The DP over (position, node) never enters a bad node. States = total pattern length + 1.

            ### Edit-distance variants
            The prefix-by-prefix table bends to many rules:

            - **Only inserts and deletes:** distance = n + m − 2·LCS ("chai" to "chaat" is 3).
            - **Weighted operations:** replace the 1s with costs per operation or per character pair.
            - **Adjacent swaps allowed** (typos like "teh"): add `dp[i−2][j−2] + 1` when the last two characters are swapped.
            - **At most k edits:** only cells with |i − j| ≤ k can be ≤ k, so fill a band: O(nk) instead of O(nm).
            - **Pattern with wildcards** (`?` any letter, `*` any run): `*` reads `dp[i−1][j]` (eat a text letter) or `dp[i][j−1]` (match empty).

            ### Counting subsequences
            How many times does t appear as a subsequence of s? Let `dp[j]` = ways to form `t[0..j)` so far:

            ```cpp
            vector<ll> dp(t.size() + 1, 0);
            dp[0] = 1;
            for (char ch : s)
                for (int j = t.size(); j >= 1; j--)
                    if (t[j - 1] == ch) dp[j] += dp[j - 1];
            ```

            Going down makes sure one character of s is used for at most one position of t, the same reason 0/1 knapsack goes down. "upi" occurs 8 times as a subsequence of "uupippi".

            **Distinct** subsequences (count each different string once): with `dp` = number of distinct subsequences including the empty one, a new character c doubles the set, but strings ending in c that existed before c's previous occurrence get created again; subtract the dp value from just before that previous occurrence. "abab" has 11 non-empty distinct subsequences.

            ### k-th lexicographic answer
            "Print the k-th smallest valid string" combines a count with a greedy walk. Compute `cnt[i][st]` = number of valid completions of length n − i from state st (backwards DP). Then build the answer letter by letter: try letters in order; if the completions after that letter are ≥ k, take it; otherwise subtract them from k and try the next. Counts can exceed 10¹⁸, so **cap** them: `cnt = min(cnt, LIMIT)` with LIMIT just above the largest k. Binary strings of length 4 without `11`, in order, have 0101 as the 5th.

            ### Huge n: matrix power
            The transition is the same at every position, so it's a matrix M of size states × states with `M[a][b]` = number of letters taking a to b. The count for length n is the sum over good states of `(e₀ · Mⁿ)`. With s states that's O(s³ log n): 50 states and n = 10¹⁸ is about 50³ · 60 ≈ 7.5·10⁶ multiplications. Avoiding `11` in binary strings gives the 2 × 2 Fibonacci matrix; length 50 has F(52) such strings.

            Use it when: the property is about substrings or subsequences of strings you build, especially "count", "how many avoid", "k-th smallest", or n far beyond any table.
        """),
        interview=[
            card("How do you count strings of length n that do not contain a given pattern?",
                 "Build the KMP automaton of the pattern (state = longest pattern prefix matching a suffix of the text) and run dp[i][state] over positions and states, never entering the full-match state. O(n·m·Σ); for huge n, matrix-power the transition matrix.",
                 twists=["Why isn't 'last few characters' a good enough state?", "What changes for 'contains at least once'?"]),
            card("Count how many times t appears as a subsequence of s.",
                 "dp[j] = ways to build t's first j characters; for each character of s, loop j from |t| down to 1 and add dp[j−1] to dp[j] when they match. O(|s|·|t|).",
                 twists=["What's wrong if j loops upwards?", "How do you stop the counts overflowing?"], trap=True),
            card("How do you find the k-th lexicographically smallest valid string?",
                 "Count, for each (position, state), how many valid completions exist; then pick letters left to right, taking the first letter whose completion count is at least k and subtracting counts of the letters you skip. Cap counts so they don't overflow.",
                 twists=["k is up to 10¹⁸ and counts reach 26¹⁰⁰. What do you store?"]),
            card("Many banned words, count allowed strings. What changes from one pattern?",
                 "Use Aho-Corasick: a trie of all patterns with failure links. Mark a node bad if it ends a word or its failure link is bad, then run the same DP over trie nodes.",
                 twists=["Why must 'bad' be propagated through failure links?"]),
        ],
        checks=[
            predict("""
                string P = "aba";
                int m = P.size(), n = 5;
                vector<int> pi(m, 0);
                for (int i = 1; i < m; i++) {
                    int k = pi[i - 1];
                    while (k && P[i] != P[k]) k = pi[k - 1];
                    if (P[i] == P[k]) k++;
                    pi[i] = k;
                }
                vector<array<int, 2>> go(m + 1);
                for (int st = 0; st <= m; st++)
                    for (int c = 0; c < 2; c++) {
                        if (st < m && P[st] == 'a' + c) go[st][c] = st + 1;
                        else go[st][c] = st ? go[pi[st - 1]][c] : 0;
                    }
                vector<long long> dp(m + 1, 0);
                dp[0] = 1;
                for (int i = 0; i < n; i++) {
                    vector<long long> nd(m + 1, 0);
                    for (int st = 0; st < m; st++)
                        for (int c = 0; c < 2; c++) nd[go[st][c]] += dp[st];
                    dp = nd;
                }
                long long ok = 0;
                for (int st = 0; st < m; st++) ok += dp[st];
                cout << ok << "\\n";
                """, ["21", "32", "11", "24"], 0,
                    "Of 32 strings over {a, b} of length 5, 21 avoid \"aba\". The DP drops every transition into state 3."),
            predict("""
                string s = "uupippi", t = "upi";
                vector<long long> dp(t.size() + 1, 0);
                dp[0] = 1;
                for (char ch : s)
                    for (int j = t.size(); j >= 1; j--)
                        if (t[j - 1] == ch) dp[j] += dp[j - 1];
                cout << dp[t.size()] << "\\n";
                """, ["8", "4", "12", "2"], 0,
                    "Both u's come before all three p's. The p at index 2 has two i's after it, the p's at 4 and 5 one each: 2 × (2 + 1 + 1) = 8."),
            predict("""
                string s = "abab";
                long long dp = 1;
                map<char, long long> before;
                for (char c : s) {
                    long long nd = 2 * dp - (before.count(c) ? before[c] : 0);
                    before[c] = dp;
                    dp = nd;
                }
                cout << dp - 1 << "\\n";
                """, ["11", "15", "9", "16"], 0,
                    "15 non-empty index subsets give only 11 different strings: a, b, aa, ab, ba, bb, aab, aba, abb, bab, abab."),
            predict("""
                int n = 4;
                long long k = 5;
                // cnt[i][last] = valid completions of length n - i when the previous bit is last
                vector<array<long long, 2>> cnt(n + 1);
                cnt[n] = {1, 1};
                for (int i = n - 1; i >= 0; i--) {
                    cnt[i][0] = cnt[i + 1][0] + cnt[i + 1][1];
                    cnt[i][1] = cnt[i + 1][0];
                }
                string ans;
                for (int i = 0; i < n; i++) {
                    // after a 1, every completion starts with 0, so the '0' branch always fits there
                    if (cnt[i + 1][0] >= k) ans += '0';
                    else { k -= cnt[i + 1][0]; ans += '1'; }
                }
                cout << ans << "\\n";
                """, ["0101", "0100", "1000", "0110"], 0,
                    "The valid strings in order: 0000, 0001, 0010, 0100, 0101, ... At each position, take 0 if at least k completions start with it; otherwise skip them and take 1.",
                    prompt="k-th (k = 5) binary string of length 4 with no \"11\". What does it print?"),
            predict("""
                const long long MOD = 1e9 + 7;
                using M = array<array<long long, 2>, 2>;
                auto mul = [&](const M& a, const M& b) {
                    M c{};
                    for (int i = 0; i < 2; i++) for (int k = 0; k < 2; k++) for (int j = 0; j < 2; j++)
                        c[i][j] = (c[i][j] + a[i][k] * b[k][j]) % MOD;
                    return c;
                };
                M T{{{1, 1}, {1, 0}}};       // state 0: last bit 0, state 1: last bit 1
                M R{{{1, 0}, {0, 1}}};
                long long n = 50;
                while (n) { if (n & 1) R = mul(R, T); T = mul(T, T); n >>= 1; }
                cout << (R[0][0] + R[0][1]) % MOD << "\\n";
                """, ["951279875", "20365011074", "12586269025", "0"], 0,
                    "Binary strings of length 50 with no \"11\" number F(52) = 32951280099, which is 951279875 mod 10⁹+7. Matrix power gets it in O(log n)."),
            predict("""
                string a = "chai", b = "chaat";
                int n = a.size(), m = b.size();
                vector<vector<int>> L(n + 1, vector<int>(m + 1, 0));
                for (int i = 1; i <= n; i++)
                    for (int j = 1; j <= m; j++)
                        L[i][j] = a[i - 1] == b[j - 1] ? L[i - 1][j - 1] + 1 : max(L[i - 1][j], L[i][j - 1]);
                cout << n + m - 2 * L[n][m] << "\\n";
                """, ["3", "2", "1", "5"], 0,
                    "The LCS is \"cha\" (3), so with only inserts and deletes it takes 4 + 5 − 6 = 3 operations: delete i, insert a and t."),
            review("An AI counts subsequence occurrences of t in s. For s = \"aa\", t = \"aa\" it prints 2 instead of 1. Why?", """
                vector<long long> dp(t.size() + 1, 0);
                dp[0] = 1;
                for (char ch : s)
                    for (int j = 1; j <= (int)t.size(); j++)
                        if (t[j - 1] == ch) dp[j] += dp[j - 1];
                """, ["Line 4: going upwards lets one character of s fill two positions of t; loop j downwards",
                      "Line 2: dp[0] should be 0", "Line 5: should be dp[j] = dp[j - 1]", "Nothing is wrong"], 0,
                   "With j upwards, dp[1] is updated by this 'a' and immediately used for dp[2] with the same 'a'."),
            review("An AI finds the k-th valid string of length 200 over 26 letters (k ≤ 10¹⁸). It works for short lengths and gives garbage for long ones. Why?", """
                // cnt[i][st] = number of valid completions from position i in state st
                for (int i = n - 1; i >= 0; i--)
                    for (int st = 0; st < S; st++) {
                        cnt[i][st] = 0;
                        for (int c = 0; c < 26; c++) cnt[i][st] += cnt[i + 1][go[st][c]];
                    }
                """, ["Line 5: counts reach about 26²⁰⁰ and overflow; cap them at a limit above the largest k",
                      "Line 2: the loop must go forwards", "Line 4: cnt should start at 1", "Nothing is wrong"], 0,
                   "You only need to compare counts with k, so min(sum, 2·10¹⁸) keeps every comparison correct."),
            scenario("Count lowercase strings of length 10¹⁸ that avoid the word \"upi\", mod 10⁹+7. Your dp[i][state] is perfect for small n. What now?",
                     ["Build the 3 × 3 automaton transition matrix (letter counts per move) and raise it to the 10¹⁸th power",
                      "Loop i up to 10¹⁸ with fast I/O", "Use the closed form 26ⁿ − 25ⁿ", "Memoise on n"], 0,
                     "The transition doesn't depend on i, so Mⁿ in O(s³ log n) replaces n steps."),
            concept("In the KMP automaton DP, what does the state mean?",
                    ["The length of the longest prefix of the pattern that is a suffix of the text built so far",
                     "The number of pattern occurrences so far", "The last character of the text",
                     "The position in the text modulo the pattern length"], 0,
                    "That one number decides whether the next letters can complete the pattern, which is all the DP needs."),
            fill("Fill in the mismatch transition of the KMP automaton (prints 21 for length-5 strings avoiding \"aba\").", """
                string P = "aba";
                int m = P.size(), n = 5;
                vector<int> pi{0, 0, 1};
                vector<array<int, 2>> go(m + 1);
                for (int st = 0; st <= m; st++)
                    for (int c = 0; c < 2; c++) {
                        if (st < m && P[st] == 'a' + c) go[st][c] = st + 1;
                        else go[st][c] = ____;
                    }
                vector<long long> dp(m + 1, 0);
                dp[0] = 1;
                for (int i = 0; i < n; i++) {
                    vector<long long> nd(m + 1, 0);
                    for (int st = 0; st < m; st++) for (int c = 0; c < 2; c++) nd[go[st][c]] += dp[st];
                    dp = nd;
                }
                cout << dp[0] + dp[1] + dp[2] << "\\n";
                """, ["st ? go[pi[st - 1]][c] : 0", "0", "st", "st ? pi[st - 1] : 0"], 0,
                 "On a mismatch, fall back to the longest border and retry the same letter. Resetting to 0 forgets matches: after \"a\", another 'a' should leave you in state 1, not 0.", expect="21"),
            order("Put the lines in order: count occurrences of \"ab\" as a subsequence of \"aabb\" (prints 4).", [
                "string s = \"aabb\", t = \"ab\";",
                "vector<long long> dp(t.size() + 1, 0);",
                "dp[0] = 1;",
                "for (char ch : s)",
                "    for (int j = t.size(); j >= 1; j--)",
                "        if (t[j - 1] == ch) dp[j] += dp[j - 1];",
                "cout << dp[t.size()] << \"\\n\";",
            ], "Strings, table, the empty prefix, each character of s, j downwards, the match update, then dp[|t|].", expect="4"),
        ],
        hook=hook(
            "An automaton DP is a spam filter reading a username letter by letter: it doesn't remember the whole name, only how far into a banned word it currently is. Count the paths that never reach the alarm.",
            "State = how much of the pattern you've matched; count paths that avoid the end state.",
        ),
    ),
]

MEDIA = {
    "cp-dp-bitmask": [
        diagram(
            "TSP states grow one bit at a time",
            "dp[mask][v]: the set already visited and where you stand. Every move adds one bit, so masks only increase and an increasing loop is a valid order.",
            [
                box("s0", "mask 0001, at 0", 0, 1, "start at the depot", "accent"),
                box("s1", "mask 0011, at 1", 1, 0, "+ d[0][1]", "plain"),
                box("s2", "mask 0101, at 2", 1, 2, "+ d[0][2]", "plain"),
                box("s3", "mask 0111, at 2", 2, 0, "+ d[1][2]", "plain"),
                box("s3b", "mask 0111, at 1", 2, 2, "+ d[2][1]", "plain"),
                box("s4", "mask 1111, at 3", 3, 1, "min over both ways in", "object"),
                box("end", "back to 0", 4, 1, "+ d[3][0]", "name"),
            ],
            [arrow("s0", "s1"), arrow("s0", "s2"), arrow("s1", "s3"), arrow("s2", "s3b"),
             arrow("s3", "s4"), arrow("s3b", "s4"), arrow("s4", "end")],
        ),
    ],
    "cp-dp-digit": [
        diagram(
            "The tight flag while counting up to 352",
            "Choosing a smaller digit than the bound frees every later digit. Only one path stays tight, so only free states are worth memoising.",
            [
                box("root", "first digit", 0, 1, "tight", "accent"),
                box("f1", "0, 1 or 2", 1, 0, "free: rest 0-9", "muted"),
                box("t1", "3", 1, 2, "still tight", "name"),
                box("f2", "0 to 4", 2, 1, "free: last digit 0-9", "muted"),
                box("t2", "5", 2, 3, "still tight", "name"),
                box("last", "0, 1 or 2", 3, 3, "last digit up to 2", "object"),
            ],
            [arrow("root", "f1"), arrow("root", "t1"), arrow("t1", "f2"), arrow("t1", "t2"), arrow("t2", "last")],
        ),
    ],
    "cp-dp-tree": [
        diagram(
            "Rerooting across one edge",
            "Moving the root from v to its child c: the sz[c] vertices under c get one step closer, the other n − sz[c] one step farther.",
            [
                box("v", "root at v", 0, 1, "ans[v] known", "accent"),
                box("c", "root at c", 3, 1, "ans[c] = ?", "name"),
                box("in", "c's subtree", 1, 0, "sz[c] vertices: −1 each", "object"),
                box("out", "everything else", 1, 2, "n − sz[c] vertices: +1", "plain"),
                box("res", "ans[v] + n − 2·sz[c]", 2, 1, "O(1) per edge", "muted"),
            ],
            [arrow("v", "in"), arrow("v", "out"), arrow("in", "res"), arrow("out", "res"), arrow("res", "c")],
        ),
    ],
    "cp-dp-intervals": [
        diagram(
            "One split of an interval",
            "dp[l][r] tries every last split m. Both sides are shorter segments, so filling by length makes them ready.",
            [
                box("lr", "dp[l][r]", 2, 0, "segment l..r", "accent"),
                box("left", "dp[l][m]", 1, 1, "left part", "object"),
                box("right", "dp[m+1][r]", 3, 1, "right part", "object"),
                box("cost", "+ cost(l, r)", 2, 2, "e.g. the segment sum", "plain"),
                box("len", "fill by length", 0, 2, "2, 3, ..., n", "muted"),
            ],
            [arrow("left", "lr"), arrow("right", "lr"), arrow("cost", "lr"), arrow("len", "left", dashed=True)],
        ),
    ],
    "cp-dp-strings": [
        diagram(
            "KMP automaton for the pattern aba",
            "Each state is how much of \"aba\" the text ends with. Self-loops not drawn: state 0 stays on b, state 1 stays on a. Counting strings that avoid the pattern means never entering state 3.",
            [
                box("q0", "state 0", 0, 1, "matched nothing", "plain"),
                box("q1", "state 1", 1, 1, "ends with a", "plain"),
                box("q2", "state 2", 2, 1, "ends with ab", "plain"),
                box("q3", "state 3", 3, 1, "aba found: forbidden", "accent"),
            ],
            [arrow("q0", "q1", "a"), arrow("q1", "q2", "b"), arrow("q2", "q3", "a"), arrow("q2", "q0", "b", dashed=True)],
        ),
    ],
}

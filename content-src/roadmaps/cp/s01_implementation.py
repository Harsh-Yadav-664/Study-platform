from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 1,
    "id": "cp-impl",
    "title": "Implementation and brute force",
    "goal": "Turn statements into correct code quickly, and know when brute force is enough.",
}

TOPICS = [
    topic(
        "cp-impl-simulation", "Simulation and careful implementation", "core", 3, 4, 16,
        covers=[
            "Reading the statement twice",
            "Simulating exactly what is described",
            "Grids, direction arrays and bounds checks",
            "String processing",
            "Off-by-one and overflow checks",
            "Writing helper functions to stay clear",
            "Knowing when the number of steps is too large to simulate",
        ],
        brief=md("""
            - Read the statement **twice**: once for the story, once for exact rules, indices (0- or 1-based), limits and output format.
            - **Simulate exactly** what is written, step by step, before looking for anything clever. Many Div 2 A/B problems are just this.
            - Grids: keep moves in **direction arrays** `dx[] = {-1, 0, 1, 0}`, `dy[] = {0, 1, 0, -1}` and one `inside(x, y)` check.
            - Strings: walk with an index, group equal runs, and use `std::string` methods (`substr`, `find`) carefully.
            - Before submitting, ask: first/last element right? Can any sum or product pass 2·10⁹?
            - Put each rule in a small **helper function** so `main` reads like the statement.
            - If the step count is huge (10¹⁸), simulation won't finish: look for a cycle or a formula.
            - **Trap:** checking `x <= n` instead of `x < n` on a 0-based grid reads one row past the end.
        """),
        deep=md("""
            ### Why implementation problems are hard
            The idea is usually given to you; the difficulty is doing exactly what the statement says, in every case, without a slip. Ratings below about 1400 are decided mostly by speed and accuracy here, and interviewers use the same kind of question ("design a parking lot ticket machine", "simulate this elevator") to see whether you write clean code.

            ### Read twice, then write the rules down
            On the second reading, note: are positions 0- or 1-based? Is the range inclusive? What exactly is printed (a count, the final state, "YES"/"NO" in which case)? What happens at the edges (empty string, n = 1, a robot walking off the grid)? Writing three or four rule lines on paper before coding is faster than debugging.

            ### Simulate exactly
            A custom example: in a cricket over the striker scores the runs on each ball. After an odd number of runs (1 or 3), the batters swap ends. After the sixth ball, they swap again because the bowling end changes. Who faces the next over?

            ```cpp
            int striker = 0;                         // batter 0 or 1
            int runs[6] = {1, 0, 4, 3, 2, 1};
            for (int b = 0; b < 6; b++)
                if (runs[b] % 2 == 1) striker ^= 1; // odd runs: swap
            striker ^= 1;                            // end of the over
            cout << striker << "\\n";                // 0
            ```

            Three odd balls swap three times (striker becomes 1), and the end of the over swaps back to 0. No formula, just the rules in order.

            ### Grids and directions
            Keep the four (or eight) moves in arrays and loop over them. One helper checks the bounds, so you never repeat the condition.

            ```cpp
            int n, m;
            vector<string> g;
            const int dx[4] = {-1, 0, 1, 0}, dy[4] = {0, 1, 0, -1}; // up, right, down, left
            bool inside(int x, int y) { return 0 <= x && x < n && 0 <= y && y < m; }

            int freeNeighbours(int x, int y) {
                int c = 0;
                for (int d = 0; d < 4; d++) {
                    int nx = x + dx[d], ny = y + dy[d];
                    if (inside(nx, ny) && g[nx][ny] == '.') c++;
                }
                return c;
            }
            ```

            With this order, "turn right" is `d = (d + 1) % 4` and "turn left" is `d = (d + 3) % 4`, which avoids negative remainders. For a warehouse robot that follows a command string like `"FFRFL"`, keep `x, y, d` and apply one character at a time.

            ### Strings
            - Group equal runs with two indices: `i` starts a run, `j` walks while `s[j] == s[i]`; the run is `[i, j)`. This handles compressions like `aaab` to `a3b1`.
            - `s.substr(pos, len)` takes a length, not an end index. `s.find(t)` returns `string::npos` when absent, so compare with `npos`, not `-1` in an `int`.
            - Characters are small integers: `c - 'a'` gives 0-25, `c - '0'` gives a digit.
            - Lines with spaces need `getline`, and leftover newlines need `cin >> ws` first.

            ### Off-by-one and overflow
            Check the loop bounds at the first and the last iteration in your head. Count fence posts: a road of length 10 with a pole every metre has 11 poles. For overflow, multiply the largest values from the limits: 2·10⁵ values of 10⁹ sum to 2·10¹⁴, so use `long long`. Products of two 10⁹ values need `1LL * a * b`.

            ### When not to simulate
            If the statement says "repeat this 10¹⁸ times", the state space is often small (a position in a grid, a value mod k). Simulate until a state repeats, measure the cycle length, then skip the remaining full cycles with arithmetic. If each step changes a value predictably, a closed formula may exist.

            ### Helpers keep you honest
            `inside()`, `turnRight()`, `applyCommand()` and `isVowel()` are each three lines, but they make the main loop read like the statement and they're tested once. In interviews this is also what "clean code" means.

            Use it when: the statement describes a process step by step and the number of steps fits the time limit.
        """),
        interview=[
            card("How do you avoid bounds bugs when moving around a grid?",
                 "Keep the moves in direction arrays and route every neighbour through one `inside(x, y)` helper that checks `0 <= x < n` and `0 <= y < m`. Then the condition is written once and tested once.",
                 twists=["Your robot turns left with `d = (d - 1) % 4`. What goes wrong when d is 0?"]),
            card("A process must run 10¹⁸ steps. How do you handle it?",
                 "You can't simulate it. If the state space is small, simulate until a state repeats, find the cycle start and length, and jump over full cycles with arithmetic. Otherwise look for a formula for the state after k steps.",
                 twists=["The state is a cell in a 1000 × 1000 grid. What's the longest the walk can go before it repeats?"]),
            card("What do you check before submitting an implementation problem?",
                 "The index base and inclusive ranges, the first and last loop iterations, the edge cases (n = 1, empty input, all equal), the largest possible sums and products for overflow, and the exact output format.",
                 twists=["Which of these does a sample test almost never catch?"]),
            card("Why write helper functions in a contest when time is short?",
                 "Each helper captures one rule from the statement, so the main loop mirrors the statement and bugs are isolated. The few seconds spent typing a name save minutes of debugging.",
                 twists=["Name a helper you'd write for a problem about moving pieces on a chessboard."]),
            card("`s.find(t)` returns what when `t` is absent, and why is `int pos = s.find(t); if (pos == -1)` risky?",
                 "It returns `string::npos`, the largest `size_t`. Storing it in an `int` narrows it (C++20 defines the result as -1), so it works only through a silent conversion that `-Wconversion` flags. The clean test compares the `size_t` result directly: `s.find(t) == string::npos`.",
                 twists=["What does `s.find(t) > 0` mean when t is absent?"], trap=True),
        ],
        checks=[
            predict("""
                int striker = 0;
                int runs[6] = {1, 0, 4, 3, 2, 1};
                for (int b = 0; b < 6; b++)
                    if (runs[b] % 2 == 1) striker ^= 1;
                striker ^= 1;
                cout << striker << "\\n";
                """, ["0", "1", "3", "6"], 0,
                    "Three odd-run balls swap three times (striker 1), then the end of the over swaps back to 0."),
            predict("""
                int n = 3, m = 3;
                int dx[4] = {-1, 0, 1, 0}, dy[4] = {0, 1, 0, -1};
                int corner = 0, centre = 0;
                for (int d = 0; d < 4; d++) {
                    int x = 0 + dx[d], y = 0 + dy[d];
                    if (0 <= x && x < n && 0 <= y && y < m) corner++;
                    x = 1 + dx[d]; y = 1 + dy[d];
                    if (0 <= x && x < n && 0 <= y && y < m) centre++;
                }
                cout << corner << " " << centre << "\\n";
                """, ["2 4", "4 4", "3 4", "2 8"], 0,
                    "A corner cell has two neighbours inside the grid; the centre of a 3 × 3 grid has all four."),
            predict("""
                string s = "aaabcc", out;
                for (int i = 0; i < (int)s.size();) {
                    int j = i;
                    while (j < (int)s.size() && s[j] == s[i]) j++;
                    out += s[i] + to_string(j - i);
                    i = j;
                }
                cout << out << "\\n";
                """, ["a3b1c2", "a3bc2", "3a1b2c", "a2b1c2"], 0,
                    "Each run [i, j) gives its letter and its length; i jumps to j for the next run."),
            predict("""
                string cmds = "FFRFFL";
                int dx[4] = {-1, 0, 1, 0}, dy[4] = {0, 1, 0, -1};
                int x = 5, y = 5, d = 0;
                for (char c : cmds) {
                    if (c == 'F') { x += dx[d]; y += dy[d]; }
                    else if (c == 'R') d = (d + 1) % 4;
                    else d = (d + 3) % 4;
                }
                cout << x << " " << y << " " << d << "\\n";
                """, ["3 7 0", "3 7 1", "7 3 0", "5 5 0"], 0,
                    "Two steps up to (3, 5), turn right, two steps to (3, 7), turn left back to facing up (d = 0)."),
            review("An AI wrote this to count '#' cells next to (x, y) on an n × m grid. What's wrong?", """
                int countWalls(vector<string>& g, int n, int m, int x, int y) {
                    int dx[4] = {-1, 0, 1, 0}, dy[4] = {0, 1, 0, -1}, c = 0;
                    for (int d = 0; d < 4; d++) {
                        int nx = x + dx[d], ny = y + dy[d];
                        if (nx >= 0 && nx <= n && ny >= 0 && ny <= m && g[nx][ny] == '#') c++;
                    }
                    return c;
                }
                """, ["Line 5: `<= n` and `<= m` let the index reach n and m, one past the last row and column",
                      "Line 2: direction arrays must be global", "Line 4: nx and ny should be long long", "Nothing is wrong"], 0,
                     "On a 0-based grid valid rows are 0..n-1. The `<=` version reads out of bounds on the bottom and right edges."),
            review("An AI wrote this to count words in a line typed by a user. It fails on some tests. Why?", """
                int countWords(const string& line) {
                    int spaces = 0;
                    for (char c : line) if (c == ' ') spaces++;
                    return spaces + 1;
                }
                """, ["Line 4: double spaces, leading or trailing spaces and an empty line all give the wrong count",
                      "Line 3: `char c` should be `int c`", "Line 1: the parameter must not be const", "Nothing is wrong"], 0,
                     "Count word starts instead: a non-space character whose previous character is a space or the start. Or read words with `istringstream >> w`."),
            fill("Fill in the turn-left update so it never goes negative (prints `3`).", """
                int d = 0;
                d = ____;
                cout << d << "\\n";
                """, ["(d + 3) % 4", "(d - 1) % 4", "d - 1", "(d + 1) % 4"], 0,
                 "In C++ `-1 % 4` is -1, not 3. Adding 3 instead of subtracting 1 stays non-negative.", expect="3"),
            concept("Which of these is the best first step on a long implementation problem?",
                    ["Re-read it and write down the exact rules, index base and output format", "Start coding the main loop immediately",
                     "Look for a known algorithm that matches the title", "Write the fast I/O macros"], 0,
                    "Most implementation WAs come from a misread rule, not a bad algorithm."),
            scenario("A statement asks for the robot's position after 10¹⁸ commands from a repeating pattern on a 100 × 100 grid. What do you do?",
                     ["Simulate until a (cell, direction, pattern index) state repeats, then skip whole cycles", "Simulate all 10¹⁸ steps with fast I/O",
                      "Use a segment tree", "Print the starting cell"], 0,
                     "There are at most 100·100·4·|pattern| states, so a repeat comes quickly; the rest is arithmetic on the cycle length."),
            predict("""
                int poles = 0;
                for (int metre = 0; metre <= 10; metre++) poles++;
                int gaps = 0;
                for (int metre = 0; metre < 10; metre++) gaps++;
                cout << poles << " " << gaps << "\\n";
                """, ["11 10", "10 10", "10 11", "11 11"], 0,
                    "Fence posts: a 10 m road with a pole every metre has 11 poles and 10 gaps. Inclusive vs exclusive bounds decide it."),
            order("Put the lines in order: count vowels in a name using a helper (prints 3).", [
                "#include <bits/stdc++.h>",
                "using namespace std;",
                "bool isVowel(char c) { return string(\"aeiou\").find(c) != string::npos; }",
                "int main() {",
                "    int c = 0;",
                "    for (char ch : string(\"ananya\")) c += isVowel(ch);",
                "    cout << c << \"\\n\";",
                "}",
            ], "The helper comes before main; main counts with it and prints.", expect="3"),
        ],
        hook=hook(
            "A railway ticket checker walks the coach seat by seat, in order, ticking each berth number against the chart. No shortcuts, no guessing: the job is to follow the chart exactly and not skip berth 1 or the last one.",
            "Read twice, write the rules, simulate exactly, then check the first, the last and the biggest values.",
        ),
    ),
    topic(
        "cp-impl-brute", "Brute force, complete search and bitmasks", "core", 3, 4, 18,
        covers=[
            "Iterating over all subsets with bitmasks",
            "Submask enumeration",
            "next_permutation for all orders",
            "Nested loops within the limits",
            "Pruning a search",
            "Brute force as a checker for faster solutions",
            "Meet in the middle preview",
        ],
        brief=md("""
            - **Subsets:** for n ≤ 20, loop `mask` from `0` to `(1 << n) - 1`; element `i` is chosen when `mask >> i & 1`. That's 2ⁿ·n ≈ 2·10⁷ steps at n = 20.
            - **Submasks** of `m`: `for (int s = m; s; s = (s - 1) & m)` visits every non-empty submask.
            - **All orders:** sort, then `do { ... } while (next_permutation(a.begin(), a.end()));`. n! is fine up to n ≈ 10 (3.6·10⁶).
            - **Nested loops** are fine when the product of the ranges fits about 10⁸: three loops to 300 is 2.7·10⁷.
            - **Prune:** abandon a branch the moment it breaks a rule or can't beat the best answer.
            - Keep the brute force even after finding a faster idea: it's your **checker**.
            - n ≈ 40: split into two halves of 20 and combine them (**meet in the middle**).
            - **Trap:** `next_permutation` on an unsorted array starts mid-way and silently skips orders.
        """),
        deep=md("""
            ### Start from the limits
            Before inventing anything, ask: can I just try everything? With n ≤ 8, all 8! = 40,320 orders cost nothing. With n ≤ 20, all 2²⁰ ≈ 10⁶ subsets are fine. Many contest problems are designed so that brute force over a small part is the whole solution, and in interviews a correct brute force is the first thing you should say out loud.

            ### Subsets as bitmasks
            Bit `i` of an integer says whether element `i` is in the subset. A custom example: you have n UPI cashback coupons and want to know how many ways pick coupons worth exactly X.

            ```cpp
            int n = 4, X = 10;
            vector<int> a{3, 5, 2, 8};
            int ways = 0;
            for (int mask = 0; mask < (1 << n); mask++) {
                int sum = 0;
                for (int i = 0; i < n; i++)
                    if (mask >> i & 1) sum += a[i];
                if (sum == X) ways++;
            }
            cout << ways << "\\n";   // 2: {3, 5, 2} and {2, 8}
            ```

            Useful bit tools (GCC): `__builtin_popcount(mask)` counts chosen elements, `__builtin_ctz(mask)` gives the lowest set bit, and `mask & (mask - 1)` clears it. For n up to 62 use `1LL << i` and `long long` masks, though you can't enumerate that many anyway.

            **Submasks.** To visit every subset `s` of a given set `m`, start at `m` and step `s = (s - 1) & m` until it reaches 0. Summed over all `m`, this is 3ⁿ work, which is the basis of many bitmask DPs later.

            ### All orders with next_permutation
            `next_permutation` rearranges the range into the next larger order and returns `false` after the largest one. Start from the sorted order to see every permutation once; duplicates are handled for you (`"aab"` gives 3 orders, not 6).

            ```cpp
            // shortest route visiting all shops once, starting and ending at shop 0
            vector<int> order(n - 1);
            iota(order.begin(), order.end(), 1);
            long long best = LLONG_MAX;
            do {
                long long len = dist[0][order[0]] + dist[order.back()][0];
                for (int i = 0; i + 1 < n - 1; i++) len += dist[order[i]][order[i + 1]];
                best = min(best, len);
            } while (next_permutation(order.begin(), order.end()));
            ```

            This is a kirana delivery route for a handful of shops: (n - 1)! · n steps, fine up to n ≈ 11.

            ### Nested loops within the limits
            Count the work: `for i < n, for j < n, for k < n` is n³; with n = 500 that's 1.25·10⁸, borderline but simple operations usually pass in 1-2 s. Tighten loops with `j > i` and `k > j` to divide by 6 when order doesn't matter. Iterate over the smaller dimension inside when you can.

            ### Pruning
            Recursive search (backtracking) builds an answer piece by piece. Prune when:
            - the partial answer already breaks a rule (sum over budget, two queens attacking);
            - even the best completion can't beat the answer you already have (a **bound**);
            - you're at a state that's symmetric to one already tried.

            Pruning doesn't change the worst case on paper, but it often makes real tests run in milliseconds. Sorting the items so that big ones are tried first makes bounds kick in sooner.

            ### Brute force as a checker
            Your fast greedy might be wrong. A brute force that is obviously correct, run on thousands of small random tests against the fast one, finds the counterexample in seconds. That's stress testing, the next-but-one topic, and it's why you write the brute force even when you don't submit it.

            ### Meet in the middle (preview)
            2⁴⁰ subsets is 10¹² (too many), but two halves of 20 are 2·10⁶. Enumerate all sums of each half, sort one list, and for each sum in the other look up the complement with binary search. O(2^(n/2) · n) instead of O(2ⁿ). It gets its own topic in the search stage.

            Use it when: the limits are small (n ≤ 10 for orders, n ≤ 20 for subsets, n³ ≤ 10⁸ for loops), or as a reference solution to test a faster one.
        """),
        interview=[
            card("How do you iterate over all subsets of n elements, and up to what n is it practical?",
                 "Loop `mask` from 0 to 2ⁿ - 1 and include element i when bit i is set. With the inner O(n) loop it's O(2ⁿ · n), practical up to n ≈ 20-22 in a second.",
                 twists=["Why does `1 << n` break for n = 31 or more, and what do you write instead?"]),
            card("What does `next_permutation` return, and why sort first?",
                 "It turns the range into the next lexicographically larger order and returns false when it was already the largest (leaving it sorted ascending). Sorting first means the loop starts at the smallest order and visits every distinct permutation exactly once.",
                 twists=["How many times does the loop body run for the values {1, 1, 2}?"], trap=True),
            card("What is pruning, and does it improve worst-case complexity?",
                 "Cutting off a branch of a search as soon as it can't lead to a valid or better answer. It usually doesn't change the worst-case bound, but on real inputs it can make an exponential search run fast.",
                 twists=["Give a bound you could use to prune a 'maximise value under a weight limit' search."]),
            card("How do you enumerate all submasks of a mask, and what's the total cost over all masks?",
                 "`for (s = m; s > 0; s = (s - 1) & m)` (handle the empty set separately). Over all 2ⁿ masks it's 3ⁿ, because each element is either outside m, in m but not s, or in both.",
                 twists=["Why does `(s - 1) & m` never skip a submask?"]),
            card("Subset sum with n = 40 and values up to 10¹². What do you do?",
                 "Meet in the middle: list all 2²⁰ sums of each half, sort one list, and for each sum in the other binary-search the complement. That's about 2·10⁷ log work instead of 10¹².",
                 twists=["Values are small (≤ 1000). Is there a better approach than meet in the middle?"]),
        ],
        checks=[
            predict("""
                int n = 4, X = 10;
                vector<int> a{3, 5, 2, 8};
                int ways = 0;
                for (int mask = 0; mask < (1 << n); mask++) {
                    int sum = 0;
                    for (int i = 0; i < n; i++) if (mask >> i & 1) sum += a[i];
                    if (sum == X) ways++;
                }
                cout << ways << "\\n";
                """, ["2", "1", "3", "16"], 0, "Only {3, 5, 2} and {2, 8} sum to 10."),
            predict("""
                string s = "aab";
                int cnt = 0;
                do cnt++; while (next_permutation(s.begin(), s.end()));
                cout << cnt << " " << s << "\\n";
                """, ["3 aab", "6 aab", "3 baa", "6 baa"], 0,
                    "Duplicates give 3 distinct orders. After the last one, next_permutation returns false and leaves the string sorted again."),
            predict("""
                string s = "bca";
                int cnt = 0;
                do cnt++; while (next_permutation(s.begin(), s.end()));
                cout << cnt << "\\n";
                """, ["3", "6", "1", "2"], 0, "Starting at bca, it visits bca, cab, cba and stops: abc, acb and bac are skipped."),
            predict("""
                int m = 0b1011, cnt = 0;
                for (int s = m; s > 0; s = (s - 1) & m) cnt++;
                cout << cnt << "\\n";
                """, ["7", "8", "11", "3"], 0, "m has 3 set bits, so it has 2³ = 8 submasks; the loop skips the empty one."),
            predict("""
                int cnt = 0;
                for (int mask = 0; mask < 16; mask++)
                    if (__builtin_popcount(mask) == 2) cnt++;
                cout << cnt << "\\n";
                """, ["6", "4", "8", "2"], 0, "Masks of 4 bits with exactly two set bits: C(4, 2) = 6."),
            fill("Fill in the test for 'element i is in the subset' (mask 5 picks 4 and 9, prints 13).", """
                int a[3] = {4, 7, 9}, mask = 5, sum = 0;
                for (int i = 0; i < 3; i++)
                    if (____) sum += a[i];
                cout << sum << "\\n";
                """, ["mask >> i & 1", "mask & i", "mask << i & 1", "i >> mask & 1"], 0,
                 "Shift the mask right by i and look at the lowest bit. `mask & i` tests the wrong thing.", expect="13"),
            review("An AI wrote this brute force over all orders of n jobs. It misses the best order. Why?", """
                long long bestOrder(vector<int> jobs) {
                    long long best = LLONG_MAX;
                    do {
                        best = min(best, cost(jobs));
                    } while (next_permutation(jobs.begin(), jobs.end()));
                    return best;
                }
                """, ["Line 3: jobs isn't sorted first, so orders smaller than the starting one are never tried",
                      "Line 2: LLONG_MAX overflows in min", "Line 5: next_permutation needs a comparator", "Nothing is wrong"], 0,
                     "Add `sort(jobs.begin(), jobs.end());` before the loop so it starts at the smallest order."),
            review("An AI enumerates subsets for n ≤ 40 values. What's the problem?", """
                long long countZeroSum(const vector<long long>& a) {
                    int n = a.size();
                    long long cnt = 0;
                    for (long long mask = 1; mask < (1 << n); mask++) {
                        long long s = 0;
                        for (int i = 0; i < n; i++) if (mask >> i & 1) s += a[i];
                        if (s == 0) cnt++;
                    }
                    return cnt;
                }
                """, ["Line 4: `1 << n` is an int shift (undefined for n ≥ 32), and 2⁴⁰ masks is far too slow anyway; use meet in the middle",
                      "Line 6: s should be int", "Line 3: cnt must start at 1", "Nothing is wrong"], 0,
                     "Even with `1LL << n`, 10¹² iterations won't finish. Split into halves of 20."),
            concept("n ≤ 9 and you need the best order of all items. Which approach fits the limits?",
                    ["Try all n! orders with next_permutation", "A segment tree over positions", "Binary search on the answer", "It needs a greedy proof; brute force is too slow"], 0,
                    "9! = 362,880, so even O(n! · n) is about 3·10⁶ operations."),
            scenario("You pick items under a budget with recursive search, and it's too slow on the worst test. Which change most likely helps?",
                     ["Sort items by value, then prune any branch whose value plus the best possible remainder can't beat the current best",
                      "Switch from recursion to a while loop with the same branches", "Use `endl` to see progress", "Make every variable long long"], 0,
                     "A bound cuts whole subtrees; rewriting the same search iteratively doesn't."),
            scenario("You found a greedy for a problem with n ≤ 2·10⁵ but you're not sure it's right. What's the brute force for?",
                     ["Comparing against it on many small random tests to find a counterexample", "Submitting instead of the greedy",
                      "Making the greedy faster", "Nothing; delete it"], 0,
                     "An obviously correct slow solution is the reference that catches a wrong fast one."),
            order("Put the lines in order: count subsets of {1, 2, 4} with sum ≤ 6 (prints 7).", [
                "int a[3] = {1, 2, 4}, cnt = 0;",
                "for (int mask = 0; mask < 8; mask++) {",
                "    int s = 0;",
                "    for (int i = 0; i < 3; i++) if (mask >> i & 1) s += a[i];",
                "    if (s <= 6) cnt++;",
                "}",
                "cout << cnt << \"\\n\";",
            ], "Reset the sum for each mask, add the chosen elements, then test it. Only the full set (sum 7) fails.", expect="7"),
        ],
        hook=hook(
            "A bitmask is a row of light switches above a shop counter, one per item. Every pattern of on and off switches is one basket. Counting from 0 to 2ⁿ - 1 flips through every basket exactly once.",
            "Small n means try everything: 2ⁿ subsets to 20, n! orders to 10, and keep the brute force as your checker.",
        ),
    ),
    topic(
        "cp-impl-constructive", "Constructive problems", "interview", 2, 4, 18,
        covers=[
            "Building an answer that satisfies conditions",
            "Small cases first and finding a pattern",
            "Parity and invariants",
            "Printing any valid answer",
            "Proving the construction works",
            "Typical Div 2 A/B constructions",
        ],
        brief=md("""
            - A **constructive** problem asks you to build any object (array, permutation, grid) meeting the conditions, or report that none exists.
            - Solve n = 1 to 6 by hand or with a tiny brute force, and look for a pattern.
            - Find an **invariant**: something the allowed operation never changes (parity of the sum, number of negatives mod 2). If the start and the target differ in it, the answer is NO.
            - The **checker** accepts any valid answer, not just the sample's.
            - Prove it: every condition holds for every n, and impossible cases really are impossible.
            - Common shapes: evens then odds; small and large alternating (1, n, 2, n - 1, ...); pairs `i, -i` that cancel; a shift by one (2, 3, ..., n, 1) so nothing stays in place.
            - **Trap:** a pattern found at n = 6 often fails at n = 1, 2 or 3. Test the small cases separately.
        """),
        deep=md("""
            ### What makes them different
            There's no standard algorithm to recall. You're asked to produce *something*, and the difficulty is seeing a structure that always works. Codeforces Div 2 A, B and C are full of these, and interviewers at quant firms like them because they test reasoning more than memory.

            ### Small cases first
            Write down every valid answer for n = 1, 2, 3, 4, 5. If that's tedious, a ten-line brute force with `next_permutation` prints them for you. Patterns jump out: "the answer always starts with the largest", "n = 2 and n = 3 have no answer", "it only works when n is even".

            **Example.** Build a permutation of 1..n where no two neighbours differ by exactly 1 (say, seating roll numbers so that friends with consecutive numbers aren't side by side).
            - n = 1: `1` works.
            - n = 2, 3: impossible. With n = 3, the value 2 differs by 1 from both others, and it must have a neighbour.
            - n ≥ 4: all even numbers in order, then all odd numbers: `2 4 6 1 3 5 7`.

            **Proof.** Within the evens, neighbours differ by 2; within the odds, by 2. At the join, the largest even (at least 4) sits next to 1, a difference of at least 3. Every value appears once, so it's a permutation.

            ```cpp
            if (n == 2 || n == 3) { cout << -1 << "\\n"; return; }
            for (int x = 2; x <= n; x += 2) cout << x << ' ';
            for (int x = 1; x <= n; x += 2) cout << x << ' ';
            cout << "\\n";
            ```

            ### Invariants and parity
            When the problem allows an operation any number of times, ask what it can't change.
            - "Add 2 to any element": every element keeps its parity. All elements can become equal only if they all have the same parity.
            - "Flip the signs of two adjacent elements": the number of negatives changes by -2, 0 or +2, so its parity is fixed (unless a zero is present, since flipping a zero changes nothing about its sign). To maximise the sum: if the count of negatives is even, or there's a zero, every value can be made non-negative; otherwise exactly one value stays negative, so choose the one with the smallest absolute value. The answer is `sum(|a|)` or `sum(|a|) - 2·min|a|`.
            - "Swap two elements": the parity of the permutation flips each time, which settles many "can you reach this order in exactly k swaps" questions.

            An invariant usually proves the NO case; a construction proves the YES case. You need both.

            ### Printing any valid answer
            When the statement says "if there are several answers, print any", the judge runs a checker program rather than comparing text. Your `2 4 1 3` is fine even if the sample shows `3 1 4 2`. When it doesn't say so, the answer is unique or a specific one is required (lexicographically smallest, for example).

            ### Shapes worth knowing
            - **Distinct non-zero values with sum 0:** for even n, `1 -1 2 -2 ...`; for odd n ≥ 3, start with `1 2 -3` and add pairs. n = 1 is impossible.
            - **No fixed points** (no p[i] = i): shift by one, `2 3 ... n 1`. Impossible for n = 1.
            - **Alternating small and large:** `1 n 2 n-1 ...` gives differences that shrink by one each step, all distinct.
            - **Fill a grid in a snake or a chessboard pattern** to keep neighbours different.
            - **Answer at the extremes:** often only the minimum, the maximum or the first element matters.

            ### Prove before you submit
            Say why, in one or two sentences, each condition holds for every n, including the smallest. If you can't, run a checker over n = 1..100 with your construction: a few lines that verify the conditions catch most broken patterns.

            Use it when: the statement says "construct", "find any", "print any valid", or asks whether an operation can reach a target.
        """),
        interview=[
            card("How do you approach a problem that says 'construct any array satisfying...'?",
                 "Solve small n by hand or with a brute force, look for a pattern, find which n are impossible and why, then prove the pattern works for every n and write a quick checker to confirm.",
                 twists=["Your pattern works for n = 4..10. What else must you test before submitting?"]),
            card("What is an invariant and how does it help?",
                 "A quantity the allowed operation never changes. If the start and target differ in it, the target is unreachable. Common ones are parity of a sum or a count, a value modulo k, or permutation parity.",
                 twists=["You may add 3 to any two elements at once. What stays fixed?"]),
            card("You can flip the signs of any two adjacent elements any number of times. What's the maximum sum?",
                 "The parity of the number of negatives is fixed unless there's a zero. If the count is even or a zero exists, the answer is the sum of absolute values; otherwise it's that minus twice the smallest absolute value.",
                 twists=["Why can the remaining negative be moved to any position?"], trap=True),
            card("Construct a permutation of 1..n with no p[i] = i.",
                 "Shift by one: 2, 3, ..., n, 1. Every value moves, so no fixed points. It's impossible only for n = 1.",
                 twists=["Now also require it to be the lexicographically smallest such permutation. Does the shift still work?"]),
            card("The sample prints `3 1 4 2`, you print `2 4 1 3`, and the statement says 'print any'. Is it wrong?",
                 "No. The judge uses a checker program that validates the conditions instead of comparing text, so any valid answer is accepted.",
                 twists=["When would a different valid answer still get WA?"]),
        ],
        checks=[
            predict("""
                int n = 7;
                for (int x = 2; x <= n; x += 2) cout << x << ' ';
                for (int x = 1; x <= n; x += 2) cout << x << ' ';
                cout << "\\n";
                """, ["2 4 6 1 3 5 7", "1 3 5 7 2 4 6", "2 4 6 7 5 3 1", "1 2 3 4 5 6 7"], 0,
                    "Evens in order, then odds in order. The join (6 next to 1) differs by 5."),
            predict("""
                auto good = [](int n) {
                    vector<int> p;
                    for (int x = 2; x <= n; x += 2) p.push_back(x);
                    for (int x = 1; x <= n; x += 2) p.push_back(x);
                    for (int i = 0; i + 1 < n; i++) if (abs(p[i] - p[i + 1]) == 1) return false;
                    return true;
                };
                int bad = 0;
                for (int n = 1; n <= 50; n++) if (!good(n)) bad++;
                cout << bad << "\\n";
                """, ["2", "0", "1", "3"], 0,
                    "A quick checker finds exactly the two impossible sizes, n = 2 (`2 1`) and n = 3 (`2 1 3`). The pattern needs those as special cases."),
            predict("""
                int n = 5;
                for (int i = 1; i <= n; i++) cout << (i % n) + 1 << (i < n ? ' ' : '\\n');
                """, ["2 3 4 5 1", "1 2 3 4 5", "5 1 2 3 4", "2 3 4 5 6"], 0, "Each position i gets i + 1, and the last wraps to 1: no fixed points."),
            predict("""
                vector<long long> a{-1, -2, -3, 4};
                long long sumAbs = 0, mn = LLONG_MAX;
                int neg = 0;
                bool zero = false;
                for (long long x : a) { sumAbs += llabs(x); mn = min(mn, llabs(x)); neg += x < 0; zero |= x == 0; }
                cout << (neg % 2 == 0 || zero ? sumAbs : sumAbs - 2 * mn) << "\\n";
                """, ["8", "10", "-2", "4"], 0,
                    "Three negatives (odd) and no zero, so one value must stay negative: choose |−1|, giving 10 − 2 = 8."),
            predict("""
                int n = 5;
                vector<int> v;
                int start = 1;
                if (n % 2 == 1) { v = {1, 2, -3}; start = 4; }
                for (int x = start; (int)v.size() < n; x++) { v.push_back(x); v.push_back(-x); }
                long long s = 0;
                for (int x : v) { cout << x << ' '; s += x; }
                cout << "| " << s << "\\n";
                """, ["1 2 -3 4 -4 | 0", "1 -1 2 -2 3 | 3", "1 2 -3 | 0", "4 -4 1 2 -3 | 0"], 0,
                    "For odd n, `1 2 -3` handles three values and the rest come in cancelling pairs starting above 3."),
            fill("Each move adds 2 to one element. Fill in the check so it prints whether all can become equal (prints YES).", """
                vector<int> a{-3, 1, 5};
                bool ok = true;
                for (int i = 1; i < (int)a.size(); i++)
                    if (____) ok = false;
                cout << (ok ? "YES" : "NO") << "\\n";
                """, ["(a[i] - a[0]) % 2 != 0", "a[i] % 2 != a[0] % 2", "a[i] != a[0]", "(a[i] + a[0]) % 2 == 0"], 0,
                 "All three are odd, so YES. In C++ `-3 % 2` is -1 while `1 % 2` is 1, so comparing remainders directly says NO. Test the difference instead.",
                 expect="YES"),
            review("An AI solved 'adding 2 to any element, can all become equal?' like this. What's wrong?", """
                bool canEqual(const vector<int>& a) {
                    long long sum = 0;
                    for (int x : a) sum += x;
                    return sum % 2 == 0;
                }
                """, ["Line 4: the invariant is each element's parity, not the parity of the sum; {1, 3, 2, 2} has an even sum but mixed parities",
                      "Line 2: sum must be int", "Line 4: should be sum % 2 == 1", "Nothing is wrong"], 0,
                     "Adding 2 never changes an element's parity, so all elements must already share one."),
            review("An AI built 'a permutation where no neighbours differ by 1'. Which input breaks it?", """
                void solve(int n) {
                    for (int x = 2; x <= n; x += 2) cout << x << ' ';
                    for (int x = 1; x <= n; x += 2) cout << x << ' ';
                    cout << "\\n";
                }
                """, ["n = 2 and n = 3: it prints `2 1` and `2 1 3` instead of -1", "n = 1: it prints nothing",
                      "n = 100: the join 100, 1 differs by 1", "Nothing is wrong"], 0,
                     "Those sizes have no valid answer at all, and the construction silently prints an invalid one."),
            concept("Which statement about constructive problems is true?",
                    ["If the statement says 'print any', a checker accepts every valid answer", "Your output must match the sample exactly",
                     "Constructive problems never have impossible cases", "A pattern that works for n = 5 works for all n"], 0,
                    "With a checker, only validity matters. Impossible cases and small-n exceptions are common."),
            scenario("You've stared at a 'build a string with these properties' problem for 15 minutes with no idea. What's the most productive next step?",
                     ["Write a brute force that prints all valid strings for small n and look for a pattern", "Read the editorial immediately",
                      "Submit the sample output", "Try a segment tree"], 0,
                     "Seeing actual answers for n = 1..6 usually reveals the structure."),
            concept("You may swap any two elements. Can you sort a permutation using exactly k swaps, for any k?",
                    ["Not always: each swap flips the permutation's parity, so k must have the right parity (and be large enough)",
                     "Yes, swaps can always be wasted", "Only if k equals n", "Only if the permutation is already sorted"], 0,
                    "Swapping the same pair twice wastes two swaps, so you can add swaps in pairs but never change parity."),
            order("Put the lines in order: build 1, n, 2, n-1, ... for n = 6 (prints 1 6 2 5 3 4).", [
                "int n = 6, lo = 1, hi = n;",
                "vector<int> p;",
                "while (lo <= hi) {",
                "    p.push_back(lo++);",
                "    if (lo <= hi) p.push_back(hi--);",
                "}",
                "for (int x : p) cout << x << ' ';",
            ], "Take the smallest left, then the largest left, until they meet.", expect="1 6 2 5 3 4"),
        ],
        hook=hook(
            "Seating students for an exam so that friends with consecutive roll numbers never sit together: put all even roll numbers in the first rows and all odd ones after. The only awkward desk is where the two groups meet, and you check that one desk.",
            "Try small n, find the pattern and the impossible cases, prove it, and remember any valid answer is accepted.",
        ),
    ),
    topic(
        "cp-impl-stress", "Stress testing and debugging under time", "core", 3, 4, 18,
        covers=[
            "A brute-force solution and a random test generator",
            "Comparing outputs in a loop",
            "Shrinking a failing test",
            "Debug prints that don't reach the judge",
            "Assertions in local runs",
            "Common causes of WA on test 2",
        ],
        brief=md("""
            - **Stress testing:** `sol` (your fast answer), `brute` (slow, obviously correct) and `gen` (a random small test from a seed).
            - A loop runs `gen`, feeds both, compares outputs with `cmp` and stops at the first difference.
            - Keep tests **tiny** (n ≤ 6, values ≤ 10). Small failing tests are easy to trace by hand; shrink a big one by deleting parts while it still fails.
            - Debug output goes to `cerr` through a macro that disappears unless you compile with `-DLOCAL`.
            - `assert(cond)` checks your own assumptions locally; on most judges a failing assert is a Runtime Error, which tells you more than a WA.
            - WA on test 2 usually means: globals not reset between test cases, an early `break` that leaves input unread, overflow, or n = 1.
            - **Trap:** a generator that never produces n = 1, equal values or negatives will never find the bug that lives there.
        """),
        deep=md("""
            ### Why it beats staring at code
            When your solution fails on a hidden test, you can't see the test. Stress testing manufactures thousands of tests and finds one where you're wrong, usually in under a minute. It needs a brute force, so this is the payoff for writing one.

            ### The three programs
            ```cpp
            // gen.cpp: prints one random small test; the seed comes from the command line
            #include <bits/stdc++.h>
            using namespace std;
            int main(int argc, char** argv) {
                mt19937 rng(atoi(argv[1]));
                int n = rng() % 6 + 1;                     // n from 1 to 6
                cout << n << "\\n";
                for (int i = 0; i < n; i++) cout << (int)(rng() % 11) - 5 << ' ';   // -5..5
                cout << "\\n";
            }
            ```

            `brute.cpp` reads the same input and solves it the dumbest correct way: all subarrays, all subsets, all orders. `sol.cpp` is what you plan to submit.

            ### The loop
            ```text
            g++ -O2 sol.cpp -o sol && g++ -O2 brute.cpp -o brute && g++ -O2 gen.cpp -o gen
            for i in $(seq 1 2000); do
                ./gen $i > in.txt
                ./sol < in.txt > a.txt && ./brute < in.txt > b.txt
                if ! cmp -s a.txt b.txt; then echo "seed $i"; cat in.txt; break; fi
            done
            ```

            On Windows, the same loop fits in a short Python script with `subprocess.run`. The seed makes every failing test reproducible: `./gen 1374` prints it again.

            ### Shrinking
            Random tests should already be small; that's a design choice, not luck. If a failing test is still large, delete elements one at a time and keep the deletion whenever the outputs still differ. A 4-element counterexample usually shows the bug the moment you trace it.

            A custom example: a "maximum subarray sum" that starts `best` at 0 passes every sample, because samples have a positive answer. The first tiny test with all negative values, `[-2]`, breaks it: the fast code says 0, the brute force says -2.

            ### Debug prints that never reach the judge
            ```cpp
            #ifdef LOCAL
            #define dbg(x) cerr << #x << " = " << (x) << endl
            #else
            #define dbg(x)
            #endif
            ```

            Compile locally with `-DLOCAL` and `dbg(sum)` prints `sum = 42` to the error stream; on the judge it expands to nothing. Printing debug output to `cout` is a classic WA on test 1. Even `cerr` costs time inside a hot loop, which is another reason to compile it away.

            ### Assertions
            `assert(x >= 0 && x < n);` documents an assumption and checks it. Locally with sanitizers it pinpoints the line. On the judge (most don't define `NDEBUG`), a failed assert aborts with RE, which is useful information: "my assumption is false on test 7" is better than a silent WA. Remove or keep them in loops that run 10⁸ times only if they don't cost too much.

            ### WA on test 2
            Test 1 is usually the sample. Test 2 is often the first test with many cases or extreme values. The usual suspects:
            - **Globals not reset** between test cases (counts, visited arrays, a running answer).
            - **Breaking out of the input loop early** when the answer is found, leaving numbers that the next test case then reads as its n.
            - **Overflow** that the small sample didn't reach.
            - **n = 1** or all-equal input that the sample didn't have.
            - **Output format**: "Yes" vs "YES", missing newline between cases.

            For the early-break bug, read the whole test first, then decide. Or keep reading after the answer is known and just ignore the values.

            ### Under contest time
            If a submission fails and you have no idea why, writing a brute force and a generator takes about five minutes. That's almost always cheaper than another 20 minutes of rereading your own code, and it often finds a second bug too.

            Use it when: you get WA and can't spot the cause within a few minutes, or before submitting a greedy you haven't proved.
        """),
        interview=[
            card("What is stress testing and what do you need for it?",
                 "Comparing your solution against a slow, obviously correct brute force on many random small inputs. You need the solution, the brute force, a seeded random generator and a loop that stops at the first differing output.",
                 twists=["Your brute force itself has a bug. How would stress testing reveal that?"]),
            card("Why should random tests be small?",
                 "Small tests (n ≤ 6, small values) hit edge cases more often in proportion and are easy to trace by hand when they fail. The bug is usually visible in a counterexample of 3 or 4 elements.",
                 twists=["When would you also want some large random tests?"]),
            card("How do you keep debug output from causing a wrong answer on the judge?",
                 "Send it to cerr through a macro that only exists when compiled with -DLOCAL; on the judge the macro expands to nothing, so it neither appears in the output nor costs time.",
                 twists=["Why can leaving `cerr` prints in a hot loop still cause TLE?"]),
            card("Your solution passes the samples but gets WA on test 2 of a multi-test problem. What do you check first?",
                 "State carried across test cases: globals or static arrays not reset, and an early break while reading a test's input that leaves numbers for the next case. Then overflow and n = 1.",
                 twists=["Show how an early `break` in a reading loop shifts the next test's input."], trap=True),
        ],
        checks=[
            predict("""
                auto fast = [](const vector<int>& a) {
                    long long best = 0, cur = 0;
                    for (int x : a) { cur = max(0LL, cur + x); best = max(best, cur); }
                    return best;
                };
                auto slow = [](const vector<int>& a) {
                    long long best = LLONG_MIN;
                    for (size_t i = 0; i < a.size(); i++) {
                        long long s = 0;
                        for (size_t j = i; j < a.size(); j++) { s += a[j]; best = max(best, s); }
                    }
                    return best;
                };
                for (int x = -2; x <= 2; x++) {
                    vector<int> a{x};
                    if (fast(a) != slow(a)) { cout << x << ": " << fast(a) << " vs " << slow(a) << "\\n"; break; }
                }
                """, ["-2: 0 vs -2", "-1: 0 vs -1", "2: 2 vs 2", "0: 0 vs 0"], 0,
                    "The first tiny test tried is [-2]. The fast version never goes below 0, so it disagrees immediately."),
            predict("""
                istringstream in("2\\n3 5 1 2\\n2 4 6\\n");
                int t;
                in >> t;
                while (t--) {
                    int n;
                    in >> n;
                    bool found = false;
                    for (int i = 0; i < n; i++) {
                        int x; in >> x;
                        if (x == 5) { found = true; break; }
                    }
                    cout << n << (found ? " YES" : " NO") << "\\n";
                }
                """, ["3 YES\n1 NO", "3 YES\n2 NO", "3 YES\n4 NO", "3 NO\n2 NO"], 0,
                    "The break leaves `1 2` unread, so the second test reads n = 1. Read the whole test before deciding."),
            predict("""
                #include <bits/stdc++.h>
                using namespace std;
                #ifdef LOCAL
                #define dbg(x) cerr << #x << " = " << (x) << endl
                #else
                #define dbg(x)
                #endif
                int main() {
                    int sum = 0;
                    for (int i = 1; i <= 4; i++) { sum += i; dbg(sum); }
                    cout << sum << "\\n";
                }
                """, ["10", "sum = 10\n10", "sum = 1\nsum = 3\nsum = 6\nsum = 10\n10", "Error: CompileError"], 0,
                    "Without -DLOCAL the macro expands to nothing, so only the answer reaches standard output."),
            fill("The generator should print values from -5 to 5. Fill it in (prints the smallest and largest of 1000 draws: -5 5).", """
                mt19937 rng(42);
                int lo = INT_MAX, hi = INT_MIN;
                for (int i = 0; i < 1000; i++) {
                    int x = (int)(____) - 5;
                    lo = min(lo, x); hi = max(hi, x);
                }
                cout << lo << " " << hi << "\\n";
                """, ["rng() % 11", "rng() % 10", "rng() % 5", "rng() % 6"], 0,
                 "There are 11 integers from -5 to 5, so take the remainder by 11, then shift by 5.", expect="-5 5"),
            review("An AI wrote this generator for a problem with 1 ≤ n ≤ 2·10⁵. Stress testing finds nothing, yet the solution fails on n = 1. Why?", """
                int main(int argc, char** argv) {
                    mt19937 rng(atoi(argv[1]));
                    int n = rng() % 5 + 2;
                    cout << n << "\\n";
                    for (int i = 0; i < n; i++) cout << rng() % 10 + 1 << ' ';
                    cout << "\\n";
                }
                """, ["Line 3: n is always 2 to 6, so n = 1 is never generated", "Line 2: the seed should be the time",
                      "Line 5: values must be up to 10⁹", "Nothing is wrong"], 0,
                     "A generator must cover the edge of the limits: n = 1, equal values, and the smallest values allowed."),
            review("An AI's maximum subarray sum passes all samples but gets WA. What's the bug?", """
                long long maxSub(const vector<long long>& a) {
                    long long best = 0, cur = 0;
                    for (long long x : a) {
                        cur = max(x, cur + x);
                        best = max(best, cur);
                    }
                    return best;
                }
                """, ["Line 2: best starts at 0, so an all-negative array returns 0 instead of its largest element",
                      "Line 4: should be max(0, cur + x)", "Line 1: the vector should be passed by value", "Nothing is wrong"], 0,
                     "Start best at a[0] (or LLONG_MIN) when the subarray must be non-empty. A stress test with n = 1 finds this at once."),
            review("An AI's solution prints the right answers locally but gets WA on test 1. What's wrong?", """
                int main() {
                    int n; cin >> n;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    sort(a.begin(), a.end());
                    cout << "sorted: " << a[0] << "\\n";
                    cout << a[n - 1] - a[0] << "\\n";
                }
                """, ["Line 6: debug output on cout becomes part of the answer", "Line 5: sort is too slow",
                      "Line 7: should be a[n] - a[0]", "Nothing is wrong"], 0,
                     "The judge compares all of standard output. Put debug lines on cerr behind a LOCAL macro."),
            concept("Stress testing found a failing test with n = 150. What should you do before debugging?",
                    ["Shrink it: make the generator smaller, or delete parts while it still fails", "Debug the 150-element test by hand",
                     "Increase n to 10⁵ to be sure", "Submit again and hope"], 0, "A 3-element counterexample is far quicker to trace."),
            concept("On most online judges, what happens when an `assert` fails?",
                    ["The program aborts, giving a Runtime Error", "It's ignored", "The judge gives Wrong Answer with a message", "It prints a warning and continues"], 0,
                    "Judges usually don't define NDEBUG, so assert stays active and aborts."),
            scenario("You have 25 minutes left and WA on test 5 of a problem you thought was solved. Which plan is best?",
                     ["Spend 5 minutes on a brute force and generator, then stress test", "Reread your code until you spot it",
                      "Rewrite the whole solution from scratch", "Move on and never return"], 0,
                     "A stress test usually finds a counterexample in seconds once it's written."),
            scenario("A multi-test problem: your solution keeps a global `vector<int> adj[200005]` and fails on test 2. What's the likely cause?",
                     ["The adjacency lists from the previous test case weren't cleared", "Global vectors are slower than local ones",
                      "200005 is too large", "Test 2 is broken"], 0,
                     "Clear `adj[0..n]` for this test's n at the start of each case; otherwise old edges remain."),
            order("Put the lines of the stress-test script in order.", [
                "g++ -O2 sol.cpp -o sol && g++ -O2 brute.cpp -o brute && g++ -O2 gen.cpp -o gen",
                "for i in $(seq 1 2000); do",
                "    ./gen $i > in.txt",
                "    ./sol < in.txt > a.txt && ./brute < in.txt > b.txt",
                "    if ! cmp -s a.txt b.txt; then echo \"seed $i\"; cat in.txt; break; fi",
                "done",
            ], "Compile once, then for each seed: generate, run both, compare, stop at the first difference."),
        ],
        hook=hook(
            "A food taster checks the new fast kitchen against grandma's slow recipe: same ingredients, both dishes tasted side by side, a thousand times. The first plate that tastes different tells you exactly which ingredients the fast kitchen gets wrong.",
            "Brute force, small random tests, compare in a loop, shrink the first failure.",
        ),
    ),
    topic(
        "cp-impl-stl", "The STL for contests: sort, bounds, unique and compression", "core", 3, 4, 18,
        covers=[
            "Sorting with lambdas and pairs",
            "lower_bound and upper_bound on vectors",
            "sort + unique + erase for distinct values",
            "Coordinate compression",
            "accumulate, iota, max_element",
            "map and set when values are huge",
            "Strict comparators and member lower_bound on sets",
        ],
        brief=md("""
            - `sort(a.begin(), a.end())` is O(n log n). Descending: `sort(..., greater<>())`. Custom order: a lambda that returns `true` when `x` must come before `y`.
            - Pairs and tuples compare **lexicographically**: first by `.first`, then by `.second`.
            - The comparator must be strict: `<`, never `<=`.
            - On a sorted vector: `lower_bound(..., x)` is the first element `≥ x`, `upper_bound` the first `> x`; their difference counts the copies of `x`. O(log n).
            - **Distinct values:** `sort`, then `a.erase(unique(a.begin(), a.end()), a.end())`.
            - **Coordinate compression:** replace values up to 10⁹ by their rank among the distinct values, so they fit array indices.
            - `accumulate(..., 0LL)`, `iota(..., 1)`, `*max_element(...)` and `max_element(...) - a.begin()` for its index.
            - `map`/`set` hold huge or sparse keys in O(log n) per operation.
            - **Trap:** `std::lower_bound(s.begin(), s.end(), x)` on a `set` is O(n). Use `s.lower_bound(x)`.
        """),
        deep=md("""
            ### Sorting with a key
            A custom example: exam results, sorted by marks (high first), ties by name (A to Z).

            ```cpp
            vector<pair<string, int>> v{{"ravi", 72}, {"asha", 91}, {"kiran", 72}, {"meera", 91}};
            sort(v.begin(), v.end(), [](const auto& x, const auto& y) {
                if (x.second != y.second) return x.second > y.second;
                return x.first < y.first;
            });
            // asha 91, meera 91, kiran 72, ravi 72
            ```

            A shortcut is to sort pairs of `{-marks, name}` with the default order, since pairs compare by the first element and then the second. `stable_sort` keeps equal elements in their original order when you need that.

            The comparator must define a **strict weak ordering**: `cmp(x, x)` must be false. Writing `<=` breaks that, and `std::sort` can then read past the end of the array or loop badly; it's undefined behaviour that often passes small tests and crashes on big ones with many equal values.

            ### Binary search on sorted vectors
            ```cpp
            vector<int> v{1, 2, 2, 2, 5, 7};
            auto lo = lower_bound(v.begin(), v.end(), 2) - v.begin();   // 1, first >= 2
            auto hi = upper_bound(v.begin(), v.end(), 2) - v.begin();   // 4, first > 2
            // copies of 2: hi - lo = 3; values < 2: lo; values <= 2: hi
            ```

            If nothing is `≥ x`, `lower_bound` returns `v.end()`, so check before dereferencing. To find the largest element `≤ x`, take `upper_bound` and step back one (if it isn't `begin`). `binary_search` only answers yes or no.

            ### Distinct values
            `unique` removes only **adjacent** duplicates and returns the new logical end; it doesn't shrink the vector. That's why it comes after `sort` and before `erase`:

            ```cpp
            sort(a.begin(), a.end());
            a.erase(unique(a.begin(), a.end()), a.end());
            ```

            ### Coordinate compression
            Values up to 10⁹ can't index an array, but if there are only 2·10⁵ of them, their **ranks** can. Many techniques (counting arrays, Fenwick trees, sweep lines) need this.

            ```cpp
            vector<int> a{100, 5, 100, 42};
            vector<int> vals = a;
            sort(vals.begin(), vals.end());
            vals.erase(unique(vals.begin(), vals.end()), vals.end());   // 5 42 100
            for (int& x : a) x = lower_bound(vals.begin(), vals.end(), x) - vals.begin();
            // a is now 2 0 2 1
            ```

            Order is preserved: `x < y` exactly when `rank(x) < rank(y)`. `vals[r]` turns a rank back into the original value. If queries use values that aren't in the array, add them to `vals` before compressing.

            ### Small helpers that save lines
            - `accumulate(a.begin(), a.end(), 0LL)` sums in `long long`; with `0` it sums in `int` and can overflow.
            - `iota(p.begin(), p.end(), 0)` fills 0, 1, 2, ...: handy for sorting indices by a key.
            - `*max_element(a.begin(), a.end())` is the largest value; subtracting `a.begin()` gives its index (the first one if tied). `minmax_element` gives both.
            - `count(a.begin(), a.end(), x)`, `reverse`, `fill`, `rotate`, `partial_sum` are all one line.
            - C++20 ranges allow `ranges::sort(a)` and `ranges::max(a)` without `begin()`/`end()`.

            ### map and set
            When keys are huge (phone numbers, IDs up to 10¹⁸) or sparse, `map<long long, int>` counts frequencies and keeps keys sorted; `set` stores distinct values and answers "smallest element ≥ x" with `s.lower_bound(x)` in O(log n). Use the **member** function: the free `std::lower_bound` on set iterators can't jump, so it walks one step at a time. `unordered_map` is faster on average but its iteration order is unspecified, and crafted inputs can make it slow (anti-hash tests). In a hot loop with up to 10⁶ operations, a sorted vector with binary search often beats both.

            Use it when: nearly every contest problem; sorting and binary search are the two most used tools in the STL.
        """),
        interview=[
            card("What do `lower_bound` and `upper_bound` return on a sorted vector?",
                 "Iterators to the first element `≥ x` and the first element `> x`. Their difference is the number of copies of x; `lower_bound - begin` counts elements smaller than x. Both are O(log n).",
                 twists=["How do you find the largest element `≤ x` with these two?"]),
            card("How does coordinate compression work, and why is it valid?",
                 "Sort the distinct values and replace each value by its index in that list (via lower_bound). It's an order-preserving map onto 0..k-1, so any algorithm that only compares values gives the same answer on ranks.",
                 twists=["Queries ask about values not present in the array. What do you change?"]),
            card("Why does `sort` with a `<=` comparator break?",
                 "sort requires a strict weak ordering, where cmp(x, x) is false. `<=` violates that, which is undefined behaviour: with many equal elements, the implementation can run past the array bounds or produce garbage.",
                 twists=["Which is safe: `return a.first < b.first || (a.first == b.first && a.second < b.second);` or `return a <= b;`?"], trap=True),
            card("Why must `unique` come after `sort`, and why is `erase` needed?",
                 "unique only collapses adjacent equal elements, so sorting groups equal values first. It returns the new logical end but doesn't change the size, so erase removes the leftover tail.",
                 twists=["What's in the vector after unique but before erase?"]),
            card("Your solution uses `std::lower_bound(s.begin(), s.end(), x)` on a `set` and gets TLE. Why?",
                 "set iterators are bidirectional, not random access, so the free function advances them one step at a time: O(n) per call. The member `s.lower_bound(x)` walks the tree in O(log n).",
                 twists=["Is the same true for `std::lower_bound` on a `vector`?"]),
        ],
        checks=[
            predict("""
                vector<pair<string, int>> v{{"ravi", 72}, {"asha", 91}, {"kiran", 72}, {"meera", 91}};
                sort(v.begin(), v.end(), [](const auto& x, const auto& y) {
                    if (x.second != y.second) return x.second > y.second;
                    return x.first < y.first;
                });
                for (auto& [name, m] : v) cout << name << ' ';
                cout << "\\n";
                """, ["asha meera kiran ravi", "meera asha ravi kiran", "kiran ravi asha meera", "asha kiran meera ravi"], 0,
                    "Higher marks first; within 91 and within 72, names alphabetically."),
            predict("""
                vector<int> v{1, 2, 2, 2, 5, 7};
                auto lb = lower_bound(v.begin(), v.end(), 2) - v.begin();
                auto ub = upper_bound(v.begin(), v.end(), 2) - v.begin();
                auto l3 = lower_bound(v.begin(), v.end(), 3) - v.begin();
                cout << lb << " " << ub << " " << ub - lb << " " << l3 << "\\n";
                """, ["1 4 3 4", "1 3 2 4", "0 4 4 3", "1 4 3 5"], 0,
                    "First ≥ 2 is index 1, first > 2 is index 4, so three 2s. The first ≥ 3 is the 5 at index 4."),
            predict("""
                vector<int> a{3, 1, 3, 3, 2, 1};
                vector<int> b = a;
                a.erase(unique(a.begin(), a.end()), a.end());
                sort(b.begin(), b.end());
                b.erase(unique(b.begin(), b.end()), b.end());
                cout << a.size() << " " << b.size() << "\\n";
                """, ["5 3", "3 3", "6 3", "4 3"], 0,
                    "Without sorting, unique only merges the adjacent 3, 3, 3 into one 3: {3, 1, 3, 2, 1} still has 5 elements."),
            predict("""
                vector<int> a{100, 5, 100, 42};
                vector<int> vals = a;
                sort(vals.begin(), vals.end());
                vals.erase(unique(vals.begin(), vals.end()), vals.end());
                for (int& x : a) x = lower_bound(vals.begin(), vals.end(), x) - vals.begin();
                for (int x : a) cout << x << ' ';
                cout << "\\n";
                """, ["2 0 2 1", "3 1 3 2", "2 0 1 1", "0 1 2 3"], 0, "Distinct sorted values are 5, 42, 100, so the ranks are 0, 1, 2."),
            predict("""
                vector<int> p(5);
                iota(p.begin(), p.end(), 1);
                vector<int> a{3, 9, 2, 9};
                cout << accumulate(p.begin(), p.end(), 0) << " "
                     << *max_element(a.begin(), a.end()) << " "
                     << max_element(a.begin(), a.end()) - a.begin() << "\\n";
                """, ["15 9 1", "15 9 3", "10 9 1", "15 3 1"], 0,
                    "iota fills 1..5 (sum 15). max_element returns the first maximum, at index 1."),
            predict("""
                map<long long, int> freq;
                for (long long x : {1000000000000LL, 5LL, 1000000000000LL}) freq[x]++;
                for (auto& [k, c] : freq) cout << k << ":" << c << ' ';
                cout << "\\n";
                """, ["5:1 1000000000000:2", "1000000000000:2 5:1", "5:1 1000000000000:1", "Error: CompileError"], 0,
                    "map keeps keys sorted, so 5 comes first, and huge keys cost nothing extra."),
            fill("Fill in the call that removes the leftover duplicates (prints 3).", """
                vector<int> a{4, 1, 4, 2, 1};
                sort(a.begin(), a.end());
                a.erase(____, a.end());
                cout << a.size() << "\\n";
                """, ["unique(a.begin(), a.end())", "a.begin()", "a.end()", "a.begin() + 1"], 0,
                 "unique returns the new logical end; erasing from there to end() shrinks the vector to the distinct values.", expect="3"),
            review("An AI sorts 2·10⁵ cricket scores in descending order. It crashes on tests with many equal scores. Why?", """
                vector<int> scores(n);
                for (auto& s : scores) cin >> s;
                sort(scores.begin(), scores.end(), [](int a, int b) {
                    return a >= b;
                });
                """, ["Line 4: `>=` isn't a strict ordering, which is undefined behaviour for sort; use `a > b`",
                      "Line 3: sort can't take a lambda", "Line 1: scores must be long long", "Nothing is wrong"], 0,
                     "cmp(x, x) must be false. With `>=`, equal elements make sort's inner loops run past the range."),
            review("An AI answers 2·10⁵ queries 'smallest booked seat number ≥ x' and gets TLE. What's wrong?", """
                set<int> booked;
                // ... fill booked ...
                for (int q = 0; q < Q; q++) {
                    int x; cin >> x;
                    auto it = lower_bound(booked.begin(), booked.end(), x);
                    cout << (it == booked.end() ? -1 : *it) << "\\n";
                }
                """, ["Line 5: std::lower_bound on set iterators is O(n); use booked.lower_bound(x)",
                      "Line 6: comparing with end() is O(n)", "Line 1: set is slower than map", "Nothing is wrong"], 0,
                     "Set iterators can't jump, so the free function walks them one by one. The member function uses the tree."),
            concept("On a sorted vector `v`, what is `upper_bound(v.begin(), v.end(), x) - v.begin()`?",
                    ["The number of elements ≤ x", "The number of elements < x", "The index of the last x", "The number of copies of x"], 0,
                    "upper_bound points to the first element > x, so everything before it is ≤ x."),
            scenario("You need a count array indexed by values up to 10⁹, but there are only 2·10⁵ values. What do you do?",
                     ["Compress the values to ranks 0..k-1 with sort, unique and lower_bound", "Declare an array of 10⁹ ints",
                      "Use the values modulo 2·10⁵ as indices", "Give up on arrays"], 0,
                     "10⁹ ints is 4 GB. Ranks preserve order and fit in 2·10⁵ slots; taking values modulo something makes different values collide."),
            order("Put the lines in order: compress the values and print their ranks (prints 1 0 1 2).", [
                "vector<int> a{70, 30, 70, 90};",
                "vector<int> vals = a;",
                "sort(vals.begin(), vals.end());",
                "vals.erase(unique(vals.begin(), vals.end()), vals.end());",
                "for (int& x : a) x = lower_bound(vals.begin(), vals.end(), x) - vals.begin();",
                "for (int x : a) cout << x << ' ';",
            ], "Copy, sort, remove duplicates, then look up each value's rank.", expect="1 0 1 2"),
        ],
        hook=hook(
            "Coordinate compression is giving runners chest numbers by finishing order instead of using their 10-digit phone numbers. The numbers become small enough to fit on a board, and who beat whom stays exactly the same.",
            "Sort, unique, erase; lower_bound is first ≥ x, upper_bound first > x; comparators use strict <.",
        ),
    ),
    topic(
        "cp-impl-cpp-traps", "C++ speed tricks and traps in contests", "interview", 3, 4, 20,
        covers=[
            "int overflow and when to use long long",
            "Recursion depth and stack size",
            "vector<bool> and bitset",
            "endl, cin without sync and slow I/O",
            "Global arrays vs vectors",
            "Undefined behaviour that passes samples and fails tests",
            "memset values, size_t underflow and floating-point sqrt",
        ],
        brief=md("""
            - `int` holds about ±2.1·10⁹. Products of two values near 10⁹, sums of many values and pair counts need `long long`; write `1LL * a * b`.
            - Deep recursion (a path of 10⁶ nodes) can overflow the stack; make DFS iterative.
            - `vector<bool>` packs bits and returns proxies, not `bool&`. `bitset<N>` does `count()`, shifts, `&`, `|` 64 bits at a time.
            - Slow I/O is a common TLE: fast-I/O lines on, `"\\n"` instead of `endl`.
            - Global arrays are zero-initialised and avoid the stack limit; vectors sized per test reset cheaply.
            - `memset` sets **bytes**: only 0, -1 and "big" values like `0x3f` make sense for `int`.
            - `a.size() - 1` on an empty vector is a huge unsigned number. Cast: `(int)a.size() - 1`.
            - `(long long)sqrt(x)` can be off by one near 10¹⁸; correct it with a loop.
            - **Trap:** undefined behaviour (signed overflow, out-of-bounds) often gives the right sample output and fails later.
        """),
        deep=md("""
            ### Overflow
            Signed overflow is undefined behaviour, not just a wrong number: the optimiser may assume it never happens and remove your checks. Habits that avoid it:
            - `long long` for sums, products and counts of pairs (n² / 2 for n = 2·10⁵ is 2·10¹⁰).
            - `1LL * a * b % MOD`: the cast happens before the multiplication. `(long long)(a * b)` casts too late.
            - `mid = l + (r - l) / 2` when `l + r` could pass 2·10⁹.
            - `1LL << k` for shifts of 31 or more; `1 << 40` is undefined.
            - `__int128` for 10¹⁸ × 10¹⁸ products, with your own print function.

            Compile locally with `-fsanitize=undefined` to make overflow fail loudly.

            ### Recursion depth
            Each call uses stack space. A DFS on a path-shaped tree of 10⁶ nodes nests 10⁶ calls. Some judges give a stack as large as the memory limit; many others, and your own machine (`ulimit -s` is often 8 MB), don't. Options: an explicit stack (`vector<int> st`) instead of recursion, BFS order where it works, or fewer and smaller locals per call.

            ### vector<bool> and bitset
            `vector<bool>` stores one bit per element, so `v[i]` returns a small proxy object, not a real reference. Surprises follow: `auto x = v[0];` gives a proxy that still refers to the vector, `&v[0]` isn't a `bool*`, and it can't be shared safely between threads by element. It's still fine as a memory-saving visited array.

            `bitset<N>` has N fixed at compile time and does word-level operations: `b1 & b2`, `b << 3` and `b.count()` work on 64 bits at once. That turns some O(n²) loops into O(n² / 64), the "bitset trick" that comes up again in the search stage.

            ```cpp
            bitset<8> b(0b10110);
            cout << b.count() << ' ' << b << ' ' << (b << 2).to_ulong() << "\\n";   // 3 00010110 88
            ```

            ### I/O
            Without `ios::sync_with_stdio(false)` and `cin.tie(nullptr)`, reading 10⁶ numbers with `cin` can take most of a second. `endl` flushes every line; with 10⁵ output lines that's 10⁵ system calls. Interactive problems are the exception: there you must flush after each query (`cout << flush` or `endl`).

            ### Global arrays vs vectors
            - `int a[200005];` at global scope is zero-initialised, lives in static memory (no stack limit) and is quick to write.
            - A local `int a[1000000];` lives on the stack and can crash.
            - `vector<int> a(n)` lives on the heap, is sized to this test's n, and resetting it costs O(n), which matters with many test cases.
            - `vector<vector<int>>` of 10⁶ small rows has noticeable overhead per row; a flat vector indexed `i * m + j` is faster.

            ### memset sets bytes
            ```cpp
            int a[3];
            memset(a, 1, sizeof a);      // each int becomes 0x01010101 = 16843009, not 1
            memset(a, -1, sizeof a);     // every byte 0xFF: each int is -1
            memset(a, 0x3f, sizeof a);   // 1061109567, a common "infinity" that survives adding two of them
            ```

            For any other value use `fill(a, a + n, value)` or `vector<int> a(n, value)`.

            ### Unsigned sizes
            `size()` returns an unsigned type. If `a` is empty, `a.size() - 1` wraps to the largest value, so `for (int i = 0; i < a.size() - 1; i++)` runs essentially forever and reads out of bounds. Cast first: `(int)a.size() - 1`. Similarly, `max(a.size(), 0)` doesn't compile, because the two arguments have different types; write `max<long long>(...)` or cast.

            ### Floating point
            A `double` has 53 bits of precision, so it can't represent every integer above 2⁵³ ≈ 9·10¹⁵. `sqrt(999999999999999999)` converts the argument to exactly 10¹⁸ first and returns 10⁹, one too many. Correct an integer square root with `while (r * r > x) r--; while ((r + 1) * (r + 1) <= x) r++;` (watch overflow near the top), or use `sqrtl` (long double) and still apply the same correction. `pow` returns a double too; write integer powers yourself.

            ### UB that passes samples
            Samples are small and friendly, so these often survive them: reading `a[n]` one past the end, signed overflow on big tests, an uninitialised local used as a counter, a function that forgets to `return` on one path, a sort comparator with `<=`, erasing from a container while iterating over it. With `-O2`, UB can change behaviour between your machine and the judge. Sanitizers and `-D_GLIBCXX_DEBUG` catch most of these locally.

            Use it when: before every submission, scan for these; most "it worked on my machine" failures are on this list.
        """),
        interview=[
            card("Why is `long long x = a * b;` wrong when a and b are ints near 10⁹, and how do you fix it?",
                 "The multiplication happens in int and overflows (undefined behaviour) before the result is converted. Cast an operand first: `1LL * a * b` or `(long long)a * b`.",
                 twists=["Is `(long long)(a * b)` a fix?"], trap=True),
            card("What's special about `vector<bool>`?",
                 "It's a space-optimised specialisation that stores bits, so `operator[]` returns a proxy object rather than `bool&`. `auto x = v[i]` keeps referring to the vector, you can't take a `bool*` to an element, and it's slower per access than `vector<char>`.",
                 twists=["When would you choose `bitset<N>` instead, and when can't you?"]),
            card("Your recursive DFS crashes only on the test where the tree is a long path. Why, and what are the fixes?",
                 "The recursion depth equals the path length, so 10⁶ nested calls overflow the stack. Rewrite with an explicit stack, use BFS order where possible, or reduce per-call stack use if the judge's stack is large enough.",
                 twists=["Why does the same code pass on Codeforces but crash on your laptop?"]),
            card("What does `memset(a, 1, sizeof a)` do to an int array?",
                 "memset writes bytes, so each 4-byte int becomes 0x01010101 = 16843009. Only 0, -1 and byte-repeating patterns like 0x3f are useful for ints; use fill for anything else.",
                 twists=["Why is `0x3f3f3f3f` popular as infinity rather than INT_MAX?"]),
            card("Name some undefined behaviour that passes samples but fails on hidden tests.",
                 "Signed overflow on large values, reading one past the end of an array, an uninitialised variable, a missing return value, a non-strict sort comparator, and erasing from a container while iterating it.",
                 twists=["Why can `-O2` make the same UB behave differently from `-O0`?"]),
        ],
        checks=[
            predict("""
                int a[3], b[3];
                memset(a, 1, sizeof a);
                memset(b, -1, sizeof b);
                cout << a[0] << " " << b[0] << "\\n";
                """, ["16843009 -1", "1 -1", "1 255", "16843009 255"], 0,
                    "memset writes the byte 0x01 four times (0x01010101), and 0xFF in every byte is -1 for an int."),
            predict("""
                vector<bool> vb{true};
                auto x = vb[0];
                vb[0] = false;
                vector<int> vi{1};
                auto y = vi[0];
                vi[0] = 0;
                cout << x << " " << y << "\\n";
                """, ["0 1", "1 1", "1 0", "0 0"], 0,
                    "For vector<bool>, `auto` captures a proxy that still points into the vector, so it sees the change. For vector<int>, `auto` copies the int."),
            predict("""
                bitset<8> b(0b10110);
                cout << b.count() << " " << b << " " << (b << 2).to_ulong() << "\\n";
                """, ["3 00010110 88", "3 01101000 88", "5 00010110 22", "3 10110 88"], 0,
                    "Three bits are set, a bitset prints all N bits with the highest first, and shifting 22 left by 2 gives 88."),
            predict("""
                vector<int> a{1, 2, 3};
                cout << max(a.size(), 0) << "\\n";
                """, ["Error: CompileError", "3", "0", "-1"], 0,
                    "a.size() is size_t and 0 is int, so the template can't deduce one type. Cast one of them."),
            predict("""
                long long x = 999999999999999999LL;
                long long r = (long long)sqrt((double)x);
                long long fixed = r;
                while (fixed * fixed > x) fixed--;
                cout << r << " " << fixed << "\\n";
                """, ["1000000000 999999999", "999999999 999999999", "1000000000 1000000000", "999999999 1000000000"], 0,
                    "As a double, x rounds to exactly 10¹⁸, whose root is 10⁹. The loop corrects it to the true floor."),
            fill("Fill in the correction so `r` becomes the true integer square root (prints 999999999).", """
                long long x = 999999999999999999LL;
                long long r = (long long)sqrt((double)x);
                while (____) r--;
                cout << r << "\\n";
                """, ["r * r > x", "r * r < x", "r > x", "r * r == x"], 0,
                 "Step down while the square is still too big. 10⁹ squared is 10¹⁸, larger than x by one.", expect="999999999"),
            review("An AI wrote binary search over prices up to 2·10⁹ stored in int. Which line has a bug?", """
                int lo = 0, hi = 2000000000;
                while (lo < hi) {
                    int mid = (lo + hi) / 2;
                    if (enough(mid)) hi = mid;
                    else lo = mid + 1;
                }
                """, ["Line 3: lo + hi can exceed 2.1·10⁹ and overflow; use lo + (hi - lo) / 2", "Line 2: should be lo <= hi",
                      "Line 5: should be lo = mid", "Nothing is wrong"], 0,
                     "Once lo passes about 1.5·10⁸ with hi at 2·10⁹, the sum is over INT_MAX: signed overflow, which is undefined."),
            review("An AI computes a product modulo 10⁹ + 7 for a counting problem. It's wrong on large tests. Why?", """
                const int MOD = 1000000007;
                int mulmod(int a, int b) {     // 0 <= a, b < MOD
                    long long r = a * b % MOD;
                    return (int)r;
                }
                """, ["Line 3: a * b is computed in int and overflows before reaching long long; write 1LL * a * b % MOD",
                      "Line 1: MOD must be long long", "Line 4: the cast to int loses data", "Nothing is wrong"], 0,
                     "The type of the variable on the left doesn't affect the arithmetic on the right."),
            review("An AI's DFS counts nodes in a tree of up to 10⁶ nodes. It passes on random trees and crashes on a path. Why?", """
                vector<vector<int>> g;
                int dfs(int u, int parent) {
                    int size = 1;
                    for (int v : g[u]) if (v != parent) size += dfs(v, u);
                    return size;
                }
                """, ["Line 4: recursion depth reaches 10⁶ on a path and can overflow the stack; use an explicit stack",
                      "Line 3: size should be long long", "Line 4: the parent check is wrong", "Nothing is wrong"], 0,
                     "Random trees are shallow; a path is as deep as it gets. Iterate with your own stack if the judge's stack may be small."),
            concept("Which of these is NOT undefined behaviour in C++20?",
                    ["Unsigned integer wrap-around, like `0u - 1`", "Signed int overflow", "Reading a[n] from an array of size n",
                     "Sorting with a `<=` comparator"], 0,
                    "Unsigned arithmetic is defined to wrap modulo 2ᴺ. The others are UB and can pass samples by luck."),
            scenario("t ≤ 10⁴ test cases with total n ≤ 2·10⁵. You keep `int cnt[200005]` global and `memset` it at the start of each test. It TLEs. What's the best fix?",
                     ["Use a `vector<int> cnt(n + 1)` per test, or clear only the entries you touched", "Make cnt a local array of 200005",
                      "Switch to `endl`", "Use `vector<bool>` instead"], 0,
                     "Clearing the full array per test is 10⁴ × 2·10⁵ = 2·10⁹ writes. Per-test work must follow that test's n."),
            order("Put the lines in order: a bitset sieve that counts primes up to 30 (prints 10).", [
                "bitset<31> composite;",
                "for (int i = 2; i * i <= 30; i++) {",
                "    if (composite[i]) continue;",
                "    for (int j = i * i; j <= 30; j += i) composite[j] = 1;",
                "}",
                "cout << 29 - (int)composite.count() << \"\\n\";",
            ], "Mark multiples of each prime up to √30; of the 29 numbers from 2 to 30, the unmarked ones are prime.", expect="10"),
        ],
        hook=hook(
            "An int is a petrol pump meter that rolls back to zero after 2.1 billion: perfect for daily sales, useless for a year's total. Pick the bigger meter (long long) before you start pumping, not after.",
            "Cast before multiplying, flatten deep recursion, memset only 0 or -1, and distrust samples about UB.",
        ),
    ),
]

MEDIA = {
    "cp-impl-simulation": [
        diagram(
            "Direction arrays on a grid",
            "Index d = 0..3 is up, right, down, left. Turning right is d + 1, turning left is d + 3, both mod 4.",
            [
                box("up", "d = 0: up", 1, 0, "dx -1, dy 0", "plain"),
                box("left", "d = 3: left", 0, 1, "dx 0, dy -1", "plain"),
                box("cell", "(x, y)", 1, 1, "check inside()", "accent"),
                box("right", "d = 1: right", 2, 1, "dx 0, dy +1", "plain"),
                box("down", "d = 2: down", 1, 2, "dx +1, dy 0", "plain"),
            ],
            [arrow("cell", "up"), arrow("cell", "right"), arrow("cell", "down"), arrow("cell", "left")],
        ),
    ],
    "cp-impl-brute": [
        diagram(
            "A bitmask chooses a subset",
            "Bit i of the mask says whether element i is in. Mask 5 = 101 in binary picks elements 0 and 2.",
            [
                box("mask", "mask = 5", 0, 1, "binary 101", "name"),
                box("b0", "bit 0 = 1", 1, 0, "a[0] = 4 in", "accent"),
                box("b1", "bit 1 = 0", 1, 1, "a[1] = 7 out", "muted"),
                box("b2", "bit 2 = 1", 1, 2, "a[2] = 9 in", "accent"),
                box("sum", "sum = 13", 2, 1, "4 + 9", "object"),
            ],
            [arrow("mask", "b0"), arrow("mask", "b1"), arrow("mask", "b2"), arrow("b0", "sum"), arrow("b2", "sum")],
        ),
    ],
    "cp-impl-stress": [
        diagram(
            "The stress-testing loop",
            "Generate a small test from a seed, run both programs, compare. The first difference is your counterexample.",
            [
                box("gen", "gen <seed>", 0, 1, "random small test", "name"),
                box("sol", "sol", 1, 0, "fast, maybe wrong", "plain"),
                box("brute", "brute", 1, 2, "slow, surely right", "plain"),
                box("cmp", "compare outputs", 2, 1, "cmp a.txt b.txt", "object"),
                box("same", "same: next seed", 3, 0, "loop again", "muted"),
                box("diff", "different: stop", 3, 2, "shrink and trace", "accent"),
            ],
            [arrow("gen", "sol"), arrow("gen", "brute"), arrow("sol", "cmp"), arrow("brute", "cmp"),
             arrow("cmp", "same"), arrow("cmp", "diff"), arrow("same", "gen", "seed + 1", dashed=True)],
        ),
    ],
    "cp-impl-stl": [
        diagram(
            "Coordinate compression",
            "Copy, sort, remove duplicates, then replace each value by its index in the distinct list. Order is kept.",
            [
                box("orig", "100 5 100 42", 0, 1, "original values", "name"),
                box("sorted", "5 42 100 100", 1, 1, "sorted copy", "plain"),
                box("uniq", "5 42 100", 2, 1, "after unique + erase", "object"),
                box("ranks", "2 0 2 1", 3, 1, "lower_bound index", "accent"),
            ],
            [arrow("orig", "sorted", "sort"), arrow("sorted", "uniq", "unique"), arrow("uniq", "ranks", "rank")],
        ),
    ],
}

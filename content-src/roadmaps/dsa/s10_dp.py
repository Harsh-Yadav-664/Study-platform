from lib import card, concept, fill, hook, md, order, predict, review, scenario, topic
from mediakit import arrow, box, diagram

STAGE = {
    "no": 10,
    "id": "algo-dp",
    "title": "Dynamic programming",
    "goal": "Turn recursive solutions into DP and recognise every common DP family.",
}

TOPICS = [
    topic(
        "algo-dp-intro", "From recursion to memoisation to tabulation", "core", 3, 5, 22,
        covers=[
            "Overlapping subproblems and optimal substructure",
            "Top-down memoisation",
            "Bottom-up tables",
            "Defining the state in words first",
            "Space optimisation with rolling arrays",
            "Fibonacci, climbing stairs, house robber",
        ],
        brief=md("""
            - **DP = recursion + remembering.** It works when a problem has **optimal substructure** (the best answer is built from best answers to smaller pieces) and **overlapping subproblems** (the same pieces come up again and again).
            - **Say the state in words first:** "`best[i]` = most money robbing houses `0..i`". If you can't say it, you can't code it.
            - **Top-down (memoisation):** write the recursion, cache each result. Easy to write; computes only the states it needs.
            - **Bottom-up (tabulation):** fill a table from the base cases upward. No recursion limit, usually faster.
            - **Rolling arrays:** if `dp[i]` needs only `dp[i-1]` and `dp[i-2]`, keep two variables: O(1) space.
            - Classics: Fibonacci, climbing stairs (`ways(n) = ways(n-1) + ways(n-2)`), house robber (`best[i] = max(best[i-1], best[i-2] + a[i])`).
            - **Trap:** in Python, deep memoised recursion hits the ~1000 recursion limit. For n = 10⁵ go bottom-up.
        """),
        deep=md("""
            ### The four questions
            Every DP solution answers four questions. Write them down before any code:

            1. **State:** what does one cell mean, in a sentence? `ways[i]` = number of ways to reach step i.
            2. **Transition:** how is a cell built from smaller ones? The last move was 1 step or 2, so `ways[i] = ways[i-1] + ways[i-2]`.
            3. **Base cases:** the smallest states you know directly. `ways[0] = 1` (one way to stand still), `ways[1] = 1`.
            4. **Order and answer:** fill so every cell's inputs are ready; the answer is `ways[n]`.

            ### Why plain recursion is slow
            `ways(n)` calls `ways(n-1)` and `ways(n-2)`; `ways(n-1)` calls `ways(n-2)` again. The same subproblem is solved again and again, so the call tree has about φⁿ ≈ 1.6ⁿ nodes. That repetition is **overlapping subproblems**. Merge sort also splits a problem, but its halves never repeat, so caching gains nothing: that is divide and conquer, not DP.

            ### Top-down: cache the recursion
            ```python
            from functools import cache

            @cache
            def ways(n):
                if n <= 1:
                    return 1
                return ways(n - 1) + ways(n - 2)
            ```
            Each n is computed once: O(n) time, O(n) cache plus O(n) call stack. `@cache` needs hashable arguments, so pass indices, not lists.

            ### Bottom-up: fill a table
            ```python
            def ways(n):
                dp = [1] * (n + 1)
                for i in range(2, n + 1):
                    dp[i] = dp[i - 1] + dp[i - 2]
                return dp[n]
            ```
            No recursion, so no stack limit. You must work out the fill order yourself; top-down finds it for you.

            ### Rolling: keep only what you need
            `dp[i]` reads only the last two cells, so two variables are enough. House robber (`a[i]` = cash in house i, no two neighbours) shows the pattern in all three languages:

            ```python
            def rob(a):
                prev2 = prev1 = 0          # best up to i-2, best up to i-1
                for x in a:
                    prev2, prev1 = prev1, max(prev1, prev2 + x)
                return prev1
            ```

            ```cpp
            long long rob(const std::vector<int>& a) {
                long long prev2 = 0, prev1 = 0;
                for (int x : a) {
                    long long cur = std::max(prev1, prev2 + x);
                    prev2 = prev1;
                    prev1 = cur;
                }
                return prev1;
            }
            ```

            ```java
            long rob(int[] a) {
                long prev2 = 0, prev1 = 0;
                for (int x : a) {
                    long cur = Math.max(prev1, prev2 + x);
                    prev2 = prev1;
                    prev1 = cur;
                }
                return prev1;
            }
            ```
            `rob([2, 7, 9, 3, 1])` is 12 (2 + 9 + 1). The state in words: "best total from the houses seen so far". The choice: skip this house (`prev1`) or rob it and add the best from two back (`prev2 + x`).

            ### Memo or table?
            | | top-down | bottom-up |
            |---|---|---|
            | writing it | straight from the recursion | must choose a fill order |
            | states computed | only reachable ones | all of them |
            | stack depth | O(depth), can overflow | none |
            | space trick | hard | rolling arrays are easy |

            ### Gotchas
            - Rolling loses the full table, so you can't walk back to see **which** houses were robbed. Keep the table if you must reconstruct.
            - Tuple assignment matters: `prev2 = prev1; prev1 = max(prev1, prev2 + x)` in two Python lines uses the new `prev2`. Use a temp or one tuple assignment.
            - Greedy "take every other house" fails: on `[2, 1, 1, 2]` both alternating sums are 3, but 2 + 2 = 4.

            Use it when: a brute-force recursion repeats the same arguments, or the problem says "number of ways", "minimum cost" or "maximum total" over choices made one by one.
        """),
        interview=[
            card("What two properties tell you a problem can use DP?",
                 "Optimal substructure: the best answer is built from best answers to subproblems. Overlapping subproblems: the same subproblems recur, so caching saves work. Without overlap it's plain divide and conquer.",
                 twists=["Merge sort has optimal substructure. Why don't we call it DP?"]),
            card("Memoisation or tabulation: which do you write in an interview?",
                 "Start top-down because it falls out of the recursion and is quick to get right, then convert to bottom-up if the interviewer wants no recursion, better constants or a rolling-array space cut.",
                 twists=["Which one can skip states that are never needed?", "Which one crashes in Python for n = 10⁵, and why?"]),
            card("Reduce house robber to O(1) space.",
                 "`best[i]` reads only `best[i-1]` and `best[i-2]`, so keep two variables and shift them each step: `prev2, prev1 = prev1, max(prev1, prev2 + x)`.",
                 twists=["The interviewer now wants the list of houses robbed. What do you have to give back?"]),
            card("Why does 'rob every other house' fail?",
                 "The best set isn't always alternating. On `[2, 1, 1, 2]` both alternating sums are 3, but robbing the two ends gives 4. Each house is a skip-or-take choice that depends on earlier choices.",
                 twists=["Give the smallest input where greedy 'always take the biggest free house' also fails."], trap=True),
            card("How do you find the DP state when you're stuck?",
                 "Write the brute-force recursion and look at which arguments change between calls; those arguments are the state. Then say in a sentence what the function returns for them.",
                 twists=["Your recursion takes `(index, remaining, used_list)`. Why is that a bad state?"]),
        ],
        checks=[
            predict("""
                from functools import cache
                calls = 0
                @cache
                def ways(n):
                    global calls
                    calls += 1
                    return 1 if n <= 1 else ways(n - 1) + ways(n - 2)
                print(ways(10), calls)
                """, ["89 11", "89 177", "55 11", "89 10"], 0,
                    "With the cache each n from 0 to 10 runs once: 11 calls. ways(10) is 89."),
            predict("""
                def rob(a):
                    prev2 = prev1 = 0
                    for x in a:
                        prev2, prev1 = prev1, max(prev1, prev2 + x)
                    return prev1
                print(rob([2, 7, 9, 3, 1]), rob([2, 1, 1, 2]))
                """, ["12 4", "11 3", "12 3", "10 4"], 0,
                    "2 + 9 + 1 = 12, and the two ends of [2, 1, 1, 2] give 4, beating both alternating sums."),
            predict("""
                long long a = 0, b = 1;
                for (int i = 0; i < 50; i++) { long long c = a + b; a = b; b = c; }
                cout << a << "\\n";
                """, ["12586269025", "-298632863", "7778742049", "Error: RuntimeError"], 0,
                    "fib(50) = 12586269025, which fits in a 64-bit `long long` but would overflow a 32-bit `int`.", lang="cpp"),
            predict("""
                int n = 5;
                long[] ways = new long[n + 1];
                ways[0] = 1;
                for (int i = 1; i <= n; i++)
                    for (int step = 1; step <= 3; step++)
                        if (i - step >= 0) ways[i] += ways[i - step];
                System.out.println(ways[n]);
                """, ["13", "8", "7", "24"], 0,
                    "With steps of 1, 2 or 3: 1, 1, 2, 4, 7, 13. Each cell sums the three before it.", lang="java"),
            predict("""
                from functools import cache
                @cache
                def total(a):
                    return sum(a)
                print(total([1, 2, 3]))
                """, ["Error: TypeError", "6", "[1, 2, 3]", "None"], 0,
                    "The cache stores arguments as dictionary keys, so they must be hashable. Pass a tuple or an index."),
            concept("Which problem has optimal substructure but no overlapping subproblems?",
                    ["Sorting with merge sort", "Climbing stairs", "Fibonacci", "House robber"], 0,
                    "Merge sort's halves never repeat, so caching gains nothing. That's divide and conquer."),
            concept("What is the main advantage of bottom-up over top-down in Python?",
                    ["No recursion depth limit and lower call overhead", "It always uses less memory than any other method",
                     "It computes fewer states", "It doesn't need base cases"], 0,
                    "Tabulation runs in a loop. Top-down can hit the recursion limit and pays for each function call."),
            review("An AI wrote a memoised house robber. Two calls with different streets give a wrong second answer. Why?", """
                def rob(a, i=0, memo={}):
                    if i >= len(a):
                        return 0
                    if i not in memo:
                        memo[i] = max(rob(a, i + 1, memo), a[i] + rob(a, i + 2, memo))
                    return memo[i]

                print(rob([1, 2, 3]), rob([10, 1, 1, 10]))
                """, ["Line 1: the default `memo={}` is shared between calls, so the second street reuses the first street's answers",
                      "Line 2: the base case should be `i > len(a)`", "Line 5: should be `min`", "Nothing is wrong"], 0,
                     "A mutable default is created once. Old entries keyed by index leak into the next call. Create the memo inside the function."),
            review("An AI rolled the Fibonacci table into two variables. What's wrong?", """
                def fib(n):
                    a, b = 0, 1
                    for _ in range(n):
                        a = b
                        b = a + b
                    return a
                """, ["Lines 4-5: `a` is overwritten before `b` uses it, so `b` just doubles",
                      "Line 2: should start at 1, 1", "Line 3: should loop n - 1 times", "Nothing is wrong"], 0,
                     "After `a = b`, `a + b` is `2b`. Use `a, b = b, a + b` or a temporary."),
            scenario("Your memoised solution passes for n = 500 but crashes with RecursionError at n = 100000 in Python. Best fix?",
                     ["Convert it to a bottom-up loop", "Add a second cache", "Switch the cache to a list of lists", "Sort the input first"], 0,
                     "Python's default limit is about 1000 frames. A loop has no depth at all."),
            fill("Fill in the house-robber transition so it prints 4.", """
                a = [2, 1, 1, 2]
                best = [0] * (len(a) + 2)
                for i in range(len(a)):
                    best[i + 2] = ____
                print(best[-1])
                """, ["max(best[i + 1], best[i] + a[i])", "best[i + 1] + a[i]", "max(best[i + 1], a[i])", "best[i] + a[i]"], 0,
                 "Skip the house (best so far) or rob it plus the best from two houses back. The two ends give 4.", expect="4"),
            order("Put the lines in order: bottom-up climbing stairs that prints 8 for n = 5.", [
                "def ways(n):",
                "    dp = [1] * (n + 1)",
                "    for i in range(2, n + 1):",
                "        dp[i] = dp[i - 1] + dp[i - 2]",
                "    return dp[n]",
                "print(ways(5))",
            ], "Base cases first (the 1s), then fill upward so each cell's two inputs are ready.", expect="8"),
        ],
        hook=hook(
            "A shopkeeper adding up the same bills every morning keeps a register instead: each day's total is yesterday's plus today's sales. DP is that register for a recursion: write each answer down once and look it up after.",
            "Say the state in words, write the transition, set the base cases, fill in an order where inputs are ready.",
        ),
    ),
    topic(
        "algo-dp-1d", "1D DP: decisions on a line", "core", 3, 6, 28,
        covers=[
            "Coin change: number of ways and minimum coins",
            "Decode ways",
            "Word break",
            "Jump game (DP view and the greedy shortcut)",
            "Longest increasing subsequence in O(n²) and O(n log n)",
            "Maximum sum of non-adjacent elements, negatives allowed",
        ],
        brief=md("""
            - `dp[i]` answers the question for the first i items, or for amount i.
            - **Minimum coins:** `dp[x] = 1 + min(dp[x - c])` over coins c; `dp[0] = 0`, the rest infinity. Greedy fails for {1, 3, 4}, amount 6.
            - **Ways to make change:** loop coins outside, amounts inside: `dp[x] += dp[x - c]`.
            - **Decode ways:** `dp[i] = dp[i-1]` if the last digit is 1-9, plus `dp[i-2]` if the last two are 10-26. A `'0'` alone decodes to nothing.
            - **Word break:** `dp[i]` is True if some `dp[j]` is True and `s[j:i]` is a word.
            - **Jump game:** DP is O(n²); tracking the furthest reach is O(n).
            - **LIS:** O(n²) with `dp[i] = 1 + max(dp[j])` for `a[j] < a[i]`; O(n log n) with a tails array and binary search.
            - **Non-adjacent max sum:** house robber; with negatives, allow taking nothing.
            - **Trap:** returning `dp[amount]` unchecked, so "impossible" comes back as a huge number.
        """),
        deep=md("""
            ### Minimum coins
            State: `dp[x]` = fewest coins summing to exactly x. The last coin is some c, so `dp[x] = 1 + min(dp[x - c])`.

            ```python
            def min_coins(coins, amount):
                INF = float("inf")
                dp = [0] + [INF] * amount
                for x in range(1, amount + 1):
                    for c in coins:
                        if c <= x and dp[x - c] + 1 < dp[x]:
                            dp[x] = dp[x - c] + 1
                return dp[amount] if dp[amount] != INF else -1
            ```

            ```cpp
            int minCoins(const std::vector<int>& coins, int amount) {
                const int INF = 1e9;
                std::vector<int> dp(amount + 1, INF);
                dp[0] = 0;
                for (int x = 1; x <= amount; x++)
                    for (int c : coins)
                        if (c <= x && dp[x - c] != INF) dp[x] = std::min(dp[x], dp[x - c] + 1);
                return dp[amount] == INF ? -1 : dp[amount];
            }
            ```

            ```java
            int minCoins(int[] coins, int amount) {
                final int INF = Integer.MAX_VALUE;
                int[] dp = new int[amount + 1];
                Arrays.fill(dp, INF);
                dp[0] = 0;
                for (int x = 1; x <= amount; x++)
                    for (int c : coins)
                        if (c <= x && dp[x - c] != INF) dp[x] = Math.min(dp[x], dp[x - c] + 1);
                return dp[amount] == INF ? -1 : dp[amount];
            }
            ```
            O(amount × coins) time. Note the `!= INF` guard in Java: `INT_MAX + 1` overflows. With coins {1, 3, 4} and amount 6, greedy takes 4 + 1 + 1 (3 coins); DP finds 3 + 3. Indian notes {1, 2, 5, 10, ...} happen to make greedy work, which is why the trap surprises people.

            ### Number of ways
            `ways[x] += ways[x - c]` with **coins in the outer loop** counts combinations (2+1 and 1+2 are the same). Swap the loops and you count ordered sequences. The counting topic goes deeper.

            ### Decode ways
            A message of digits maps 1 → A ... 26 → Z. State: `dp[i]` = decodings of the first i characters.

            ```python
            def decode_ways(s):
                dp = [1] + [0] * len(s)        # dp[0]: empty prefix, one way
                for i in range(1, len(s) + 1):
                    if s[i - 1] != "0":
                        dp[i] += dp[i - 1]
                    if i >= 2 and "10" <= s[i - 2:i] <= "26":
                        dp[i] += dp[i - 2]
                return dp[-1]
            print(decode_ways("226"), decode_ways("06"))   # 3 0
            ```
            String comparison works because both sides are two digits. "06" is not a valid pair and "0" alone isn't a letter, so the answer is 0.

            ### Word break
            `dp[i]` = can the first i characters be split into dictionary words? Try every last word `s[j:i]`. O(n²) substrings, each hashed in O(length); bound j by the longest word length to speed it up. For a UPI note like "chaipani" with words {chai, pan, pani, i}, `dp[4]` (chai) and then `dp[8]` (pani) are True.

            ### Jump game
            `a[i]` = the most steps you may jump from i. DP: `ok[i]` is True if some reachable j < i has `j + a[j] >= i`, O(n²). The greedy shortcut keeps `reach = max(reach, i + a[i])` and fails the moment `i > reach`: O(n). Show the DP first if asked "why does greedy work?": the reachable set is always a prefix, so one number describes it.

            ### Longest increasing subsequence
            O(n²): `dp[i]` = length of the longest strictly increasing subsequence ending at i = `1 + max(dp[j])` for j < i with `a[j] < a[i]`.

            O(n log n): keep `tails[k]` = the smallest possible last value of an increasing subsequence of length k + 1. For each x, `bisect_left(tails, x)` finds where it goes: replace that entry, or append if x is bigger than all.

            ```python
            from bisect import bisect_left
            def lis(a):
                tails = []
                for x in a:
                    k = bisect_left(tails, x)
                    if k == len(tails):
                        tails.append(x)
                    else:
                        tails[k] = x
                return len(tails)
            ```
            `tails` is **not** an actual subsequence; only its length is meaningful. Use `bisect_right` for non-decreasing. The LIS topic covers rebuilding the sequence.

            ### Non-adjacent sum with negatives
            House robber with negative values: `best = max(best_prev, best_prev2 + x)` already skips negatives, as long as both start at 0 (taking nothing is allowed). If the problem demands at least one element, start from the maximum single element instead.

            Use it when: the input is a sequence or an amount and each answer depends on a few smaller prefixes or amounts.
        """),
        interview=[
            card("Why does greedy fail for minimum coins, and when does it work?",
                 "Taking the largest coin first can block a better split: {1, 3, 4} for 6 gives 4+1+1 instead of 3+3. Greedy is correct only for 'canonical' systems like most real currencies; DP is correct for any coin set.",
                 twists=["Prove greedy wrong for {1, 5, 6, 9} with one amount."], trap=True),
            card("What does `tails` hold in the O(n log n) LIS?",
                 "`tails[k]` is the smallest tail value of any increasing subsequence of length k+1 seen so far. It stays sorted, which is why binary search works, but it is not itself a subsequence of the input.",
                 twists=["For a non-decreasing LIS, which bisect do you use?", "Why is replacing an entry never harmful?"]),
            card("Decode ways: what's tricky?",
                 "Zeros. '0' alone decodes to nothing, so '10' and '20' are valid only as pairs and '30' or a leading '0' makes the count 0. The pair check must be 10-26, not 1-26.",
                 twists=["What does '1201' return, and why?"]),
            card("Word break: what's the complexity and how do you speed it up?",
                 "O(n²) split points, and each substring lookup costs O(length), so O(n³) worst case in plain terms. Limiting the last word to the longest dictionary word length, or walking a trie from each start, cuts it down.",
                 twists=["Now return every possible sentence. What changes in the cost?"]),
            card("Jump game: DP or greedy?",
                 "Both work. DP marks each index reachable in O(n²). Greedy tracks the furthest reachable index in O(n), valid because the reachable indices always form a prefix.",
                 twists=["For the minimum number of jumps, what does the greedy look like?"]),
        ],
        checks=[
            predict("""
                def min_coins(coins, amount):
                    INF = float("inf")
                    dp = [0] + [INF] * amount
                    for x in range(1, amount + 1):
                        for c in coins:
                            if c <= x:
                                dp[x] = min(dp[x], dp[x - c] + 1)
                    return dp[amount] if dp[amount] != INF else -1

                def greedy(coins, amount):
                    n = 0
                    for c in sorted(coins, reverse=True):
                        n += amount // c
                        amount %= c
                    return n

                print(min_coins([1, 3, 4], 6), greedy([1, 3, 4], 6), min_coins([5, 10], 3))
                """, ["2 3 -1", "3 3 -1", "2 2 -1", "2 3 0"], 0,
                    "DP finds 3 + 3. Greedy grabs 4 first and needs 4 + 1 + 1. Amount 3 can't be made from {5, 10}."),
            predict("""
                def decode_ways(s):
                    dp = [1] + [0] * len(s)
                    for i in range(1, len(s) + 1):
                        if s[i - 1] != "0":
                            dp[i] += dp[i - 1]
                        if i >= 2 and "10" <= s[i - 2:i] <= "26":
                            dp[i] += dp[i - 2]
                    return dp[-1]
                print(decode_ways("226"), decode_ways("06"), decode_ways("1201"))
                """, ["3 0 1", "3 1 2", "3 0 2", "2 0 1"], 0,
                    "'226' is 2-2-6, 22-6, 2-26. '06' has no valid start. '1201' only splits as 1-20-1."),
            predict("""
                from bisect import bisect_left
                tails = []
                for x in [3, 1, 8, 2, 5, 9, 4]:
                    k = bisect_left(tails, x)
                    if k == len(tails):
                        tails.append(x)
                    else:
                        tails[k] = x
                print(len(tails), tails)
                """, ["4 [1, 2, 4, 9]", "4 [1, 2, 5, 9]", "3 [1, 2, 4]", "5 [1, 2, 4, 5, 9]"], 0,
                    "The length 4 is right (1, 2, 5, 9 is one LIS), but `tails` ends as [1, 2, 4, 9], which isn't a subsequence: 4 comes after 9."),
            predict("""
                def word_break(s, words):
                    dp = [True] + [False] * len(s)
                    for i in range(1, len(s) + 1):
                        dp[i] = any(dp[j] and s[j:i] in words for j in range(i))
                    return dp[-1]
                print(word_break("chaipani", {"chai", "pan", "pani", "i"}), word_break("chaipa", {"chai", "pan"}))
                """, ["True False", "True True", "False False", "False True"], 0,
                    "chai + pani covers the first string. 'chaipa' leaves 'pa', which isn't a word."),
            predict("""
                vector<int> coins{1, 2, 5};
                int amount = 5;
                vector<long long> ways(amount + 1, 0);
                ways[0] = 1;
                for (int c : coins)
                    for (int x = c; x <= amount; x++)
                        ways[x] += ways[x - c];
                cout << ways[amount] << "\\n";
                """, ["4", "9", "3", "5"], 0,
                    "Coins in the outer loop count combinations: 5, 2+2+1, 2+1+1+1, 1+1+1+1+1.", lang="cpp"),
            predict("""
                int[][] tests = {{3, 0, 0, 2, 0, 1}, {2, 1, 0, 3}};
                StringBuilder out = new StringBuilder();
                for (int[] a : tests) {
                    int reach = 0;
                    boolean ok = true;
                    for (int i = 0; i < a.length; i++) {
                        if (i > reach) { ok = false; break; }
                        reach = Math.max(reach, i + a[i]);
                    }
                    out.append(ok).append(" ");
                }
                System.out.println(out.toString().trim());
                """, ["true false", "false false", "true true", "false true"], 0,
                    "In the first array index 3 is reachable and jumps to the end. In the second, index 2 has 0 and nothing reaches 3.", lang="java"),
            concept("For a strictly increasing LIS with the tails method, which search do you use?",
                    ["bisect_left: an equal value replaces, never extends", "bisect_right: equal values extend", "Linear search from the end", "Either; they give the same length"], 0,
                    "With `bisect_left`, a repeated value lands on its equal and replaces it, so duplicates can't lengthen a strictly increasing run."),
            review("An AI wrote minimum coins. What's wrong?", """
                def min_coins(coins, amount):
                    dp = [amount + 1] * (amount + 1)
                    dp[0] = 0
                    for x in range(1, amount + 1):
                        for c in coins:
                            if c <= x:
                                dp[x] = min(dp[x], dp[x - c] + 1)
                    return dp[amount]
                """, ["Line 8: an impossible amount returns amount + 1 instead of -1",
                      "Line 2: amount + 1 is too small as 'infinity'", "Line 6: should be `c < x`", "Nothing is wrong"], 0,
                     "Using amount + 1 as infinity is fine (no answer needs more coins than that), but you must map it back to -1."),
            review("An AI wrote decode ways. Which input gives a wrong count?", """
                def decode_ways(s):
                    dp = [1] + [0] * len(s)
                    for i in range(1, len(s) + 1):
                        dp[i] = dp[i - 1]
                        if i >= 2 and 10 <= int(s[i - 2:i]) <= 26:
                            dp[i] += dp[i - 2]
                    return dp[-1]
                """, ["'10': it counts '1','0' as well as '10', returning 2", "'12': it returns 1", "'7': it returns 0", "No input; it's correct"], 0,
                     "Line 4 always counts the single last digit, even when it's '0'. Guard it with `if s[i - 1] != '0'`."),
            scenario("An interviewer asks for the LIS of 2·10⁵ stock prices. What do you reach for?",
                     ["The tails array with binary search, O(n log n)", "The O(n²) dp over all pairs", "Sorting the prices", "Kadane's algorithm"], 0,
                     "n² is 4·10¹⁰ steps. Patience-style tails with bisect is O(n log n)."),
            fill("Fill in the word-break condition so it prints `True False`.", """
                def can_split(s, words):
                    dp = [True] + [False] * len(s)
                    for i in range(1, len(s) + 1):
                        for j in range(i):
                            if ____:
                                dp[i] = True
                                break
                    return dp[len(s)]
                words = {"kirana", "store", "kir"}
                print(can_split("kiranastore", words), can_split("kiranstore", words))
                """, ["dp[j] and s[j:i] in words", "s[j:i] in words", "dp[j] or s[j:i] in words", "dp[i - 1] and s[i - 1] in words"], 0,
                 "A split ends at i only if the prefix before j is breakable and s[j:i] is a word. Without `dp[j]`, 'kiranstore' passes just because it ends in 'store'.", expect="True False"),
            order("Put the lines in order: minimum coins for 11 with coins {1, 2, 5}, printing 3.", [
                "coins, amount = [1, 2, 5], 11",
                "dp = [0] + [float('inf')] * amount",
                "for x in range(1, amount + 1):",
                "    for c in coins:",
                "        if c <= x:",
                "            dp[x] = min(dp[x], dp[x - c] + 1)",
                "print(dp[amount])",
            ], "Base case 0 coins for amount 0, then each amount takes the best last coin: 5 + 5 + 1.", expect="3"),
        ],
        hook=hook(
            "A kirana owner making change for ₹6 with ₹1, ₹3 and ₹4 coins grabs the ₹4 first and ends up with three coins. Their sharper nephew keeps a chart of the fewest coins for every amount up to 6 and spots two ₹3 coins.",
            "dp[x] looks back at a few smaller x. Fill left to right and check for impossible.",
        ),
    ),
    topic(
        "algo-dp-2d", "2D DP: grids and two sequences", "interview", 3, 6, 30,
        covers=[
            "Unique paths and minimum path sum",
            "Longest common subsequence",
            "Edit distance",
            "Longest palindromic subsequence and substring",
            "Interleaving strings",
            "Reconstructing the answer from the table",
        ],
        brief=md("""
            - Two indices in the state: a cell `(r, c)` of a grid, or prefixes `a[:i]` and `b[:j]` of two strings.
            - **Grid paths:** `paths[r][c] = paths[r-1][c] + paths[r][c-1]`; **min path sum** takes the `min` of the two and adds the cell.
            - **LCS:** if `a[i-1] == b[j-1]`, `dp[i][j] = dp[i-1][j-1] + 1`, else `max(dp[i-1][j], dp[i][j-1])`.
            - **Edit distance:** equal characters cost nothing; otherwise `1 + min(delete, insert, replace)`. Row 0 and column 0 are `j` and `i`.
            - **Palindromic subsequence** = LCS of `s` and `s[::-1]`; **palindromic substring** is best done by expanding around each centre.
            - **Interleaving:** `dp[i][j]` = can `a[:i]` and `b[:j]` form `c[:i+j]`.
            - **Reconstruct** by walking back from `dp[m][n]` along the choice that produced each cell.
            - Size tables `(m+1) × (n+1)` so row 0 and column 0 mean "empty prefix".
            - **Trap:** in Python, `dp[i-1]` at `i = 0` silently reads the last row. Pad the table instead.
        """),
        deep=md("""
            ### Grids
            A delivery rider in a city grid moves only right or down. Ways to reach `(r, c)` = ways from above + ways from the left. Row 0 and column 0 have one way each. The closed form is C(r+c, r), but the DP generalises: blocked cells become 0, and **minimum path sum** swaps `+` for `min` and adds the cell's cost.

            ### Longest common subsequence
            State: `dp[i][j]` = LCS length of the first i characters of `a` and the first j of `b`. Look at the last characters: if equal, they pair up; otherwise one of them is unused.

            ```python
            def lcs(a, b):
                m, n = len(a), len(b)
                dp = [[0] * (n + 1) for _ in range(m + 1)]
                for i in range(1, m + 1):
                    for j in range(1, n + 1):
                        if a[i - 1] == b[j - 1]:
                            dp[i][j] = dp[i - 1][j - 1] + 1
                        else:
                            dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                return dp[m][n]
            ```

            ```cpp
            int lcs(const std::string& a, const std::string& b) {
                int m = a.size(), n = b.size();
                std::vector<std::vector<int>> dp(m + 1, std::vector<int>(n + 1, 0));
                for (int i = 1; i <= m; i++)
                    for (int j = 1; j <= n; j++)
                        dp[i][j] = a[i - 1] == b[j - 1] ? dp[i - 1][j - 1] + 1
                                                        : std::max(dp[i - 1][j], dp[i][j - 1]);
                return dp[m][n];
            }
            ```

            ```java
            int lcs(String a, String b) {
                int m = a.length(), n = b.length();
                int[][] dp = new int[m + 1][n + 1];
                for (int i = 1; i <= m; i++)
                    for (int j = 1; j <= n; j++)
                        dp[i][j] = a.charAt(i - 1) == b.charAt(j - 1) ? dp[i - 1][j - 1] + 1
                                                                       : Math.max(dp[i - 1][j], dp[i][j - 1]);
                return dp[m][n];
            }
            ```
            O(mn) time and space. Row i reads only row i − 1, so two rows give O(n) space if you only need the length. `diff` and git merges are built on this idea.

            ### Edit distance (Levenshtein)
            `dp[i][j]` = fewest single-character edits turning `a[:i]` into `b[:j]`. Base: `dp[i][0] = i` (delete everything), `dp[0][j] = j` (insert everything). Otherwise:

            - equal last characters: `dp[i-1][j-1]`
            - different: `1 + min(dp[i-1][j] (delete), dp[i][j-1] (insert), dp[i-1][j-1] (replace))`

            "biryani" → "birthday" needs 5 edits. Spell checkers, DNA alignment and fuzzy search (matching a misspelt station name, say) use variants of this table.

            ### Palindromes
            - **Longest palindromic subsequence:** LCS of `s` and its reverse, or the interval DP `dp[i][j] = dp[i+1][j-1] + 2` when `s[i] == s[j]`, else `max(dp[i+1][j], dp[i][j-1])`. Fill by increasing length.
            - **Longest palindromic substring:** a boolean table `pal[i][j] = s[i] == s[j] and pal[i+1][j-1]` works in O(n²) time and space, but expanding around each of the 2n − 1 centres is O(n²) time and O(1) space and simpler to get right. Manacher's algorithm does it in O(n).

            ### Interleaving strings
            Can `c` be formed by merging `a` and `b` while keeping each one's order? `dp[i][j]` is True if `dp[i-1][j]` and `a[i-1] == c[i+j-1]`, or `dp[i][j-1]` and `b[j-1] == c[i+j-1]`. Check `len(a) + len(b) == len(c)` first. Greedy matching fails when both strings offer the same next character.

            ### Reconstructing the answer
            The table stores lengths; the actual subsequence comes from walking back from `(m, n)`:

            ```python
            i, j, out = m, n, []
            while i and j:
                if a[i - 1] == b[j - 1]:
                    out.append(a[i - 1]); i -= 1; j -= 1
                elif dp[i - 1][j] >= dp[i][j - 1]:
                    i -= 1
                else:
                    j -= 1
            print("".join(reversed(out)))
            ```
            Ties mean several valid answers exist; the tie-break picks one. Reconstruction needs the full table, so the two-row trick is out unless you use Hirschberg's divide-and-conquer (O(n) space, same time).

            Use it when: the problem talks about two strings, a grid, or a range `i..j` of one string, and the answer for a cell depends on its neighbours above, left or diagonal.
        """),
        interview=[
            card("Explain the edit distance recurrence.",
                 "`dp[i][j]` is the cost of turning `a[:i]` into `b[:j]`. If the last characters match, it's `dp[i-1][j-1]`; otherwise 1 plus the min of delete (`dp[i-1][j]`), insert (`dp[i][j-1]`) and replace (`dp[i-1][j-1]`). Row 0 and column 0 are `j` and `i`.",
                 twists=["Inserts cost 2 and deletes cost 1. What changes?", "Only inserts and deletes are allowed. How does the answer relate to LCS?"]),
            card("How do you get the LCS string, not just its length?",
                 "Keep the full table and walk back from `dp[m][n]`: on a match take the character and go diagonally, otherwise move toward the larger neighbour. Reverse the collected characters.",
                 twists=["Can you reconstruct with only two rows of memory?"]),
            card("Longest palindromic substring vs subsequence: what's the difference in approach?",
                 "A substring is contiguous: expand around each centre, O(n²) time, O(1) space. A subsequence can skip characters: interval DP or LCS with the reversed string, O(n²) time and space.",
                 twists=["Why is LCS(s, reverse(s)) wrong for the longest palindromic substring?"], trap=True),
            card("Your LCS table for two 10⁵-character strings won't fit in memory. What now?",
                 "If only the length is needed, keep two rows: O(n) space, still O(mn) time, which is 10¹⁰ and too slow anyway. Ask whether the alphabet or structure allows something faster, like LIS on positions when one string is a permutation.",
                 twists=["When both strings are permutations of 1..n, what's the O(n log n) trick?"]),
            card("Count unique grid paths with no DP.",
                 "Every path is r downs and c rights in some order, so the count is C(r + c, r). DP is still needed once cells can be blocked.",
                 twists=["A 2 × 10⁵ grid: is the closed form or DP better in Python?"]),
        ],
        checks=[
            predict("""
                grid = [[2, 1, 3],
                        [4, 1, 1],
                        [1, 5, 1]]
                R, C = len(grid), len(grid[0])
                best = [[0] * C for _ in range(R)]
                for r in range(R):
                    for c in range(C):
                        if r == 0 and c == 0:
                            best[r][c] = grid[r][c]
                        elif r == 0:
                            best[r][c] = best[r][c - 1] + grid[r][c]
                        elif c == 0:
                            best[r][c] = best[r - 1][c] + grid[r][c]
                        else:
                            best[r][c] = min(best[r - 1][c], best[r][c - 1]) + grid[r][c]
                print(best[-1][-1])
                """, ["6", "7", "5", "9"], 0, "2 → 1 → 1 → 1 → 1: right, down, right, down."),
            predict("""
                def lcs(a, b):
                    m, n = len(a), len(b)
                    dp = [[0] * (n + 1) for _ in range(m + 1)]
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if a[i - 1] == b[j - 1]:
                                dp[i][j] = dp[i - 1][j - 1] + 1
                            else:
                                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                    i, j, out = m, n, []
                    while i and j:
                        if a[i - 1] == b[j - 1]:
                            out.append(a[i - 1]); i -= 1; j -= 1
                        elif dp[i - 1][j] >= dp[i][j - 1]:
                            i -= 1
                        else:
                            j -= 1
                    return dp[m][n], "".join(reversed(out))
                print(lcs("biryani", "birthday"))
                """, ["(4, 'biry')", "(3, 'bir')", "(4, 'biya')", "(5, 'birya')"], 0,
                    "b, i, r, y appear in order in both. The walk back from the corner rebuilds them."),
            predict("""
                def edit(a, b):
                    m, n = len(a), len(b)
                    dp = [[0] * (n + 1) for _ in range(m + 1)]
                    for i in range(m + 1):
                        dp[i][0] = i
                    for j in range(n + 1):
                        dp[0][j] = j
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if a[i - 1] == b[j - 1]:
                                dp[i][j] = dp[i - 1][j - 1]
                            else:
                                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                    return dp[m][n]
                print(edit("chennai", "chenai"), edit("mumbai", "mumbaikar"), edit("", "abc"))
                """, ["1 3 3", "1 3 0", "2 3 3", "1 4 3"], 0,
                    "Delete one 'n'; insert 'kar'; insert all three letters into the empty string."),
            predict("""
                string s = "racecars";
                int n = s.size(), bestLen = 0, bestStart = 0;
                for (int centre = 0; centre < 2 * n - 1; centre++) {
                    int l = centre / 2, r = l + centre % 2;
                    while (l >= 0 && r < n && s[l] == s[r]) { l--; r++; }
                    if (r - l - 1 > bestLen) { bestLen = r - l - 1; bestStart = l + 1; }
                }
                cout << s.substr(bestStart, bestLen) << "\\n";
                """, ["racecar", "aceca", "cec", "racecars"], 0,
                    "Expanding around the centre 'e' grows to 'racecar'. 2n − 1 centres cover odd and even lengths.", lang="cpp"),
            predict("""
                String a = "dhaba", b = "dabba";
                int m = a.length(), n = b.length();
                int[] prev = new int[n + 1], cur = new int[n + 1];
                for (int i = 1; i <= m; i++) {
                    for (int j = 1; j <= n; j++)
                        cur[j] = a.charAt(i - 1) == b.charAt(j - 1) ? prev[j - 1] + 1 : Math.max(prev[j], cur[j - 1]);
                    int[] t = prev; prev = cur; cur = t;
                }
                System.out.println(prev[n]);
                """, ["4", "3", "5", "2"], 0,
                    "Two rows are enough for the length: 'daba' is common. After the last swap the answer is in `prev`.", lang="java"),
            predict("""
                def can_interleave(a, b, c):
                    if len(a) + len(b) != len(c):
                        return False
                    dp = [[False] * (len(b) + 1) for _ in range(len(a) + 1)]
                    dp[0][0] = True
                    for i in range(len(a) + 1):
                        for j in range(len(b) + 1):
                            if i and dp[i - 1][j] and a[i - 1] == c[i + j - 1]:
                                dp[i][j] = True
                            if j and dp[i][j - 1] and b[j - 1] == c[i + j - 1]:
                                dp[i][j] = True
                    return dp[-1][-1]
                print(can_interleave("ab", "ac", "aabc"), can_interleave("ab", "ac", "abca"))
                """, ["True False", "True True", "False False", "False True"], 0,
                    "'aabc' takes a (from b), a, b, c. In 'abca' the final 'a' can't come from either string in order."),
            concept("How can you find the longest palindromic subsequence with a function you already have?",
                    ["LCS of the string and its reverse", "Edit distance to the reverse", "LIS of the character codes", "Kadane on the string"], 0,
                    "A palindromic subsequence reads the same both ways, so it's common to s and reversed s. This trick does not work for substrings."),
            review("An AI wrote LCS without padding the table. Why does it give wrong answers instead of crashing?", """
                def lcs(a, b):
                    dp = [[0] * len(b) for _ in a]
                    for i in range(len(a)):
                        for j in range(len(b)):
                            if a[i] == b[j]:
                                dp[i][j] = dp[i - 1][j - 1] + 1
                            else:
                                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
                    return dp[-1][-1]
                """, ["Lines 6 and 8: at i = 0 or j = 0, index -1 reads the last row or column instead of an empty prefix",
                      "Line 2: the rows alias the same list", "Line 9: should return dp[0][0]", "Nothing is wrong"], 0,
                     "Python's negative indexing wraps around. Size the table (m+1) × (n+1) so index 0 means the empty prefix."),
            review("An AI wrote edit distance. On ('abc', '') it returns 0. What's missing?", """
                def edit(a, b):
                    m, n = len(a), len(b)
                    dp = [[0] * (n + 1) for _ in range(m + 1)]
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if a[i - 1] == b[j - 1]:
                                dp[i][j] = dp[i - 1][j - 1]
                            else:
                                dp[i][j] = 1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])
                    return dp[m][n]
                """, ["Base cases: dp[i][0] = i and dp[0][j] = j are never set",
                      "Line 7: equal characters should cost 1", "Line 9: should use max", "Nothing is wrong"], 0,
                     "Turning 'abc' into '' takes 3 deletes. With zeros in row 0 and column 0 every answer is too small."),
            scenario("You need the LCS length of two 20,000-character logs and memory is tight. What's the plan?",
                     ["Keep two rows of the table: O(n) memory, O(mn) time", "Store the full table in a dict", "Sort both logs first", "Use edit distance instead"], 0,
                     "Each row depends only on the previous one. 4·10⁸ cells is slow in Python, so mention C++ or a smarter structure too."),
            fill("Fill in the mismatch case of edit distance so it prints 3.", """
                a, b = "kitten", "sitting"
                m, n = len(a), len(b)
                dp = [[i + j if i == 0 or j == 0 else 0 for j in range(n + 1)] for i in range(m + 1)]
                for i in range(1, m + 1):
                    for j in range(1, n + 1):
                        if a[i - 1] == b[j - 1]:
                            dp[i][j] = dp[i - 1][j - 1]
                        else:
                            dp[i][j] = ____
                print(dp[m][n])
                """, ["1 + min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])", "1 + max(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])",
                      "min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1])", "1 + dp[i - 1][j - 1]"], 0,
                 "One edit plus the cheapest of delete, insert or replace.", expect="3"),
            order("Put the lines in order: count grid paths in a 3 × 4 grid, printing 10.", [
                "R, C = 3, 4",
                "paths = [[1] * C for _ in range(R)]",
                "for r in range(1, R):",
                "    for c in range(1, C):",
                "        paths[r][c] = paths[r - 1][c] + paths[r][c - 1]",
                "print(paths[-1][-1])",
            ], "First row and column have one path each; every other cell adds above and left. C(5, 2) = 10.", expect="10"),
        ],
        hook=hook(
            "Two friends compare their Spotify playlists. Lay one along the top of a sheet and one down the side: each square asks 'how many songs, in order, do the two lists share up to here?', and it only needs the squares above, left and diagonally behind it.",
            "Pad the table with an empty row and column, fill top-left to bottom-right, walk back to rebuild.",
        ),
    ),
    topic(
        "algo-dp-knapsack", "Knapsack family", "interview", 3, 6, 30,
        covers=[
            "0/1 knapsack",
            "Unbounded knapsack",
            "Subset sum and partition into equal subsets",
            "Target sum (assigning + and - signs)",
            "Bounded counts and binary splitting",
            "Iterating capacity in the right direction",
            "Pseudo-polynomial time and the bitset trick",
        ],
        brief=md("""
            - **0/1 knapsack:** each item once. `dp[w] = max(dp[w], dp[w - wt] + val)` with w going **down** from W to wt.
            - **Unbounded:** each item any number of times. Same line, w going **up**.
            - **Subset sum:** boolean knapsack, `can[s] |= can[s - x]`. **Partition equal subset** = subset sum to `total / 2` (odd total means no).
            - **Target sum:** signs split nums into P and N with `P - N = target`, so count subsets with sum `(total + target) / 2`. Check parity and `|target| <= total`.
            - **Bounded** (item i up to k copies): split k into 1, 2, 4, ... pieces and run 0/1 on them.
            - O(n·W) is **pseudo-polynomial**: fast for W ≈ 10⁵, hopeless for W = 10⁹.
            - **Trap:** looping capacity upward in 0/1 knapsack silently lets an item be used twice.
        """),
        deep=md("""
            ### 0/1 knapsack
            A delivery bike carries at most W kg; item i weighs `wt[i]` and earns `val[i]`. State: `dp[i][w]` = best value using the first i items with capacity w. Item i is either left (`dp[i-1][w]`) or taken (`dp[i-1][w - wt[i]] + val[i]`).

            Row i reads only row i − 1, so one array works **if you sweep w downward**: `dp[w - wt]` on the right is then still the previous row's value.

            ```python
            def knapsack(items, W):            # items: (weight, value)
                dp = [0] * (W + 1)
                for wt, val in items:
                    for w in range(W, wt - 1, -1):
                        dp[w] = max(dp[w], dp[w - wt] + val)
                return dp[W]
            ```

            ```cpp
            long long knapsack(const std::vector<std::pair<int, int>>& items, int W) {
                std::vector<long long> dp(W + 1, 0);
                for (auto [wt, val] : items)
                    for (int w = W; w >= wt; w--)
                        dp[w] = std::max(dp[w], dp[w - wt] + val);
                return dp[W];
            }
            ```

            ```java
            long knapsack(int[][] items, int W) {
                long[] dp = new long[W + 1];
                for (int[] it : items)
                    for (int w = W; w >= it[0]; w--)
                        dp[w] = Math.max(dp[w], dp[w - it[0]] + it[1]);
                return dp[W];
            }
            ```

            ### Unbounded: flip the direction
            Sweep w **upward** and `dp[w - wt]` may already include this item, which is exactly "use it again". With items (2 kg, 3) and (3 kg, 5) and W = 6: 0/1 gives 8, unbounded gives 10 (two of the 3 kg item). One loop direction is the whole difference.

            ### Subset sum and partition
            Replace values with booleans: `can[s] = can[s] or can[s - x]`, s going down. Partition into two equal halves is subset sum to `total // 2`, after rejecting odd totals.

            Python's big integers give a fast **bitset** version: bit s of `bits` means "sum s is reachable".

            ```python
            bits = 1
            for x in nums:
                bits |= bits << x
            print(bits >> (total // 2) & 1)
            ```
            Each shift-or handles all sums at once, roughly 64 at a time in machine words. C++ has `std::bitset<N>` for the same trick.

            ### Target sum
            Put + or − before each number to reach `target`. If P is the plus set and N the minus set, `P - N = target` and `P + N = total`, so `P = (total + target) / 2`. Count subsets with that sum:

            ```python
            def target_ways(nums, target):
                total = sum(nums)
                if abs(target) > total or (total + target) % 2:
                    return 0
                goal = (total + target) // 2
                ways = [1] + [0] * goal
                for x in nums:
                    for s in range(goal, x - 1, -1):
                        ways[s] += ways[s - x]
                return ways[goal]
            ```
            Zeros are handled correctly: each zero doubles the count, since +0 and −0 are different sign choices.

            ### Bounded counts
            Item i may be used up to `k[i]` times. Expanding into `k[i]` copies costs O(W·Σk). Instead split k into pieces 1, 2, 4, ..., plus a remainder: any count 0..k is a sum of some pieces, and there are only O(log k) of them. A monotonic queue per remainder class reaches O(nW), covered in the optimisation topic.

            ### Pseudo-polynomial
            O(nW) looks polynomial, but W is a number, and its input size is log W bits. Knapsack is NP-hard; the DP is only fast when W is small. When weights are huge but values are small, swap the roles: `minw[v]` = least weight achieving value v. When n ≤ 40 and W is huge, meet in the middle (split items in half, enumerate 2^20 sums each, sort and binary search).

            Use it when: you pick a subset of items under a sum limit, or ask whether or how many ways a sum can be hit.
        """),
        interview=[
            card("Why does 0/1 knapsack loop capacity downward in the 1D version?",
                 "So that `dp[w - wt]` still holds the value from before this item was considered. Going upward, `dp[w - wt]` may already include the item, which lets it be taken twice: that's the unbounded version.",
                 twists=["What answer does the upward loop give for items (2, 3), (3, 5) and W = 6?", "Does the 2D table need any particular direction?"], trap=True),
            card("Reduce target sum to subset sum.",
                 "Pluses P and minuses N satisfy P − N = target and P + N = total, so P = (total + target) / 2. Count subsets with that sum; return 0 if the parity is wrong or |target| > total.",
                 twists=["How do zeros in the input affect the count?"]),
            card("Is the O(nW) knapsack DP polynomial?",
                 "No, it's pseudo-polynomial: polynomial in the numeric value W but exponential in the number of bits needed to write W. Knapsack itself is NP-hard.",
                 twists=["W = 10⁹, n = 100, every value ≤ 100. What DP do you use instead?"], trap=True),
            card("How do you handle an item that can be used up to k times?",
                 "Binary splitting: turn it into items of size 1, 2, 4, ..., remainder (times its weight and value) and run 0/1 knapsack. Every count from 0 to k is reachable, with O(log k) items instead of k.",
                 twists=["Why can't you just run the unbounded loop with a counter?"]),
            card("Partition an array into two subsets with equal sums. Approach and complexity?",
                 "Reject odd totals, then subset sum to total / 2 with a boolean array swept downward: O(n · total) time, O(total) space. A bitset makes it about 64 times faster.",
                 twists=["Minimise the difference between the two subset sums instead."]),
        ],
        checks=[
            predict("""
                items = [(2, 3), (3, 5)]
                W = 6
                down = [0] * (W + 1)
                up = [0] * (W + 1)
                for wt, val in items:
                    for w in range(W, wt - 1, -1):
                        down[w] = max(down[w], down[w - wt] + val)
                    for w in range(wt, W + 1):
                        up[w] = max(up[w], up[w - wt] + val)
                print(down[W], up[W])
                """, ["8 10", "10 8", "8 8", "10 10"], 0,
                    "Downward each item is used once (2 + 3 kg = 8). Upward the 3 kg item is reused (5 + 5 = 10)."),
            predict("""
                def can_partition(nums):
                    total = sum(nums)
                    if total % 2:
                        return False
                    can = [True] + [False] * (total // 2)
                    for x in nums:
                        for s in range(total // 2, x - 1, -1):
                            can[s] = can[s] or can[s - x]
                    return can[-1]
                print(can_partition([3, 1, 4, 2, 2]), can_partition([2, 3, 7]))
                """, ["True False", "True True", "False False", "False True"], 0,
                    "4 + 2 = 6 = half of 12. For [2, 3, 7] the total is 12 but no subset sums to 6."),
            predict("""
                def target_ways(nums, target):
                    total = sum(nums)
                    if abs(target) > total or (total + target) % 2:
                        return 0
                    goal = (total + target) // 2
                    ways = [1] + [0] * goal
                    for x in nums:
                        for s in range(goal, x - 1, -1):
                            ways[s] += ways[s - x]
                    return ways[goal]
                print(target_ways([1, 2, 1, 2], 2), target_ways([0, 1], 1), target_ways([1, 2], 2))
                """, ["3 2 0", "3 1 0", "2 2 0", "3 2 1"], 0,
                    "Subsets summing to 4 in [1, 2, 1, 2]: three. +0+1 and −0+1 both count. ±1 ± 2 never makes 2."),
            predict("""
                bitset<16> b;
                b[0] = 1;
                for (int x : {3, 5, 7}) b |= b << x;
                cout << b.count() << " " << b[9] << " " << b[15] << "\\n";
                """, ["8 0 1", "8 1 1", "7 0 1", "16 0 1"], 0,
                    "Reachable sums: 0, 3, 5, 7, 8, 10, 12, 15. Nine isn't one of them.", lang="cpp"),
            predict("""
                int[][] items = {{1, 1}, {3, 4}, {4, 5}, {5, 7}};
                int W = 7;
                int[] dp = new int[W + 1];
                for (int[] it : items)
                    for (int w = W; w >= it[0]; w--)
                        dp[w] = Math.max(dp[w], dp[w - it[0]] + it[1]);
                System.out.println(dp[W]);
                """, ["9", "8", "12", "7"], 0,
                    "The 3 kg and 4 kg items together weigh 7 and earn 4 + 5 = 9.", lang="java"),
            predict("""
                nums = [4, 9, 2]
                bits = 1
                for x in nums:
                    bits |= bits << x
                print([s for s in range(16) if bits >> s & 1])
                """, ["[0, 2, 4, 6, 9, 11, 13, 15]", "[0, 2, 4, 9, 15]", "[2, 4, 6, 9, 11, 13, 15]", "[0, 4, 9, 13]"], 0,
                    "Bit s is set when some subset sums to s. Starting from bit 0 keeps the empty subset."),
            concept("Why is O(n · W) knapsack called pseudo-polynomial?",
                    ["It's polynomial in W's value but exponential in the number of bits that write W", "It only works on half the inputs",
                     "It uses randomness", "It's slower than brute force for every input"], 0,
                    "Input size counts digits. One more digit makes W ten times bigger, so the time grows exponentially in the input length."),
            review("An AI wrote partition-equal-subset. Which input does it get wrong?", """
                def can_partition(nums):
                    total = sum(nums)
                    if total % 2:
                        return False
                    half = total // 2
                    can = [True] + [False] * half
                    for x in nums:
                        for s in range(x, half + 1):
                            can[s] = can[s] or can[s - x]
                    return can[half]
                """, ["[1, 2, 5]: it says True by using 2 twice to make 4", "[1, 1]: it says False", "[3, 3, 2, 2]: it says False", "No input; it's correct"], 0,
                     "Sweeping s upward reuses x in the same pass. Loop `range(half, x - 1, -1)`."),
            review("An AI wrote target sum. On nums = [1, 2] and target = 2 it returns 1. Why?", """
                def target_ways(nums, target):
                    total = sum(nums)
                    goal = (total + target) // 2
                    ways = [1] + [0] * goal
                    for x in nums:
                        for s in range(goal, x - 1, -1):
                            ways[s] += ways[s - x]
                    return ways[goal]
                """, ["Line 3: no parity check, so an odd total + target is floored into a reachable goal",
                      "Line 6: the loop should go upward", "Line 4: ways[0] should be 0", "Nothing is wrong"], 0,
                     "(3 + 2) // 2 = 2, and {2} sums to 2, but no sign choice gives 2. Return 0 when `(total + target) % 2` or `abs(target) > total`."),
            scenario("n = 80 parcels, capacity W = 10⁹ grams, but each parcel's value is at most 50. Which DP fits?",
                     ["dp over total value: least weight to reach each value (≤ 4000), then the best value with weight ≤ W",
                      "dp over capacity 0..10⁹", "Greedy by value per gram", "Try all 2⁸⁰ subsets"], 0,
                     "Swap the roles of weight and value when values are small. 80 × 4000 states is tiny."),
            fill("Fill in the capacity loop so each item is used at most once (prints 8).", """
                items = [(2, 3), (3, 5)]
                W = 6
                dp = [0] * (W + 1)
                for wt, val in items:
                    for w in ____:
                        dp[w] = max(dp[w], dp[w - wt] + val)
                print(dp[W])
                """, ["range(W, wt - 1, -1)", "range(wt, W + 1)", "range(W + 1)", "range(wt - 1, W + 1)"], 0,
                 "Downward keeps dp[w - wt] from the previous item. Upward reuses items; the other two read negative indices.", expect="8"),
            order("Put the lines in order: count subsets of [2, 3, 5] summing to 5, printing 2.", [
                "nums, goal = [2, 3, 5], 5",
                "ways = [1] + [0] * goal",
                "for x in nums:",
                "    for s in range(goal, x - 1, -1):",
                "        ways[s] += ways[s - x]",
                "print(ways[goal])",
            ], "{2, 3} and {5}. Downward sweep so each number is used once.", expect="2"),
        ],
        hook=hook(
            "A Swiggy rider can carry 6 kg. Each order is either in the bag or not, and the rider's mental chart lists the best earnings for every weight from 6 down to 0, so no order gets counted twice.",
            "0/1: sweep capacity down. Unbounded: sweep up. Check parity before halving.",
        ),
    ),
    topic(
        "algo-dp-intervals", "Interval and partition DP", "mastery", 2, 7, 35,
        covers=[
            "Matrix chain multiplication",
            "Burst balloons (think of the last one burst)",
            "Minimum cost to cut a stick",
            "Palindrome partitioning II",
            "Choosing the split point",
            "O(n³) and when it is acceptable",
        ],
        brief=md("""
            - State `dp[i][j]` = best answer for the range `i..j`. Try every split point k inside and combine `dp[i][k]` and `dp[k][j]` (or `dp[k+1][j]`) plus a cost for joining.
            - **Fill by increasing length**, so both halves are ready before the whole.
            - **Matrix chain:** cost of joining is `p[i] · p[k+1] · p[j+1]` scalar multiplications.
            - **Burst balloons:** let k be the **last** balloon burst in the range; its neighbours are then the fixed range ends.
            - **Cutting a stick:** add 0 and L to the sorted cuts; each cut costs the current piece's length.
            - **Palindrome partitioning II:** a palindrome table plus a 1D min-cuts array: O(n²), not O(n³).
            - Typical cost O(n³): fine for n ≤ 500 in C++, about n ≤ 150 in Python.
            - **Trap:** filling by `i` then `j` in plain loops reads ranges that aren't computed yet.
        """),
        deep=md("""
            ### The template
            When the last step of a solution joins two smaller ranges, the state is a range:

            ```python
            for length in range(2, n + 1):          # short ranges first
                for i in range(n - length + 1):
                    j = i + length - 1
                    dp[i][j] = best(combine(dp[i][k], dp[k + 1][j], cost(i, k, j)) for k in range(i, j))
            ```
            n² ranges × up to n split points = O(n³) time, O(n²) space.

            ### Matrix chain multiplication
            Matrix t has shape `p[t] × p[t+1]`. Multiplying an a×b by a b×c costs a·b·c. The order of brackets changes the cost hugely: for shapes 10×30, 30×5, 5×60, `(AB)C` costs 1500 + 3000 = 4500 while `A(BC)` costs 27000. The last multiplication joins `i..k` and `k+1..j`:

            ```python
            def mcm(p):
                n = len(p) - 1
                dp = [[0] * n for _ in range(n)]
                for length in range(2, n + 1):
                    for i in range(n - length + 1):
                        j = i + length - 1
                        dp[i][j] = min(dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]
                                       for k in range(i, j))
                return dp[0][n - 1]
            ```

            ```cpp
            long long mcm(const std::vector<long long>& p) {
                int n = p.size() - 1;
                std::vector<std::vector<long long>> dp(n, std::vector<long long>(n, 0));
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = LLONG_MAX;
                        for (int k = i; k < j; k++)
                            dp[i][j] = std::min(dp[i][j], dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]);
                    }
                return dp[0][n - 1];
            }
            ```

            ```java
            long mcm(long[] p) {
                int n = p.length - 1;
                long[][] dp = new long[n][n];
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = Long.MAX_VALUE;
                        for (int k = i; k < j; k++)
                            dp[i][j] = Math.min(dp[i][j], dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]);
                    }
                return dp[0][n - 1];
            }
            ```
            Database query planners face a similar ordering problem when choosing a join order.

            ### Burst balloons: choose the last, not the first
            Bursting balloon k earns `left × k × right` using its current neighbours. If you pick the **first** balloon to burst, its neighbours then touch and the two sides are no longer independent. Pick the **last** balloon k burst inside the open range `(i, j)`: when it bursts, everything else inside is gone, so its neighbours are exactly `a[i]` and `a[j]`, and the left and right parts never interact. Pad the array with 1 at both ends:

            `dp[i][j] = max(dp[i][k] + dp[k][j] + a[i]·a[k]·a[j])` for i < k < j.

            This "last action" trick is the key idea of the whole family.

            ### Cutting a stick
            A stick of length L must be cut at given points, and each cut costs the length of the piece being cut. Sort the cuts and add 0 and L: `c = [0, ...cuts..., L]`. `dp[i][j]` = cheapest way to make every cut strictly between `c[i]` and `c[j]`; the first cut k splits the piece, costing `c[j] - c[i]` whatever k is. Forgetting to sort breaks the meaning of a range.

            ### Palindrome partitioning II
            Fewest cuts so every piece is a palindrome. A pure interval DP is O(n³), but two O(n²) passes do it:

            1. `pal[i][j]` = is `s[i..j]` a palindrome? (`s[i] == s[j]` and `pal[i+1][j-1]`, filling i downward.)
            2. `cuts[j]` = 0 if `s[0..j]` is a palindrome, else `min(cuts[i-1] + 1)` over i with `pal[i][j]`.

            "banana" needs 1 cut: "b | anana". When a range DP has a split point that only ever lands at one end, it usually collapses to 1D like this.

            ### Is O(n³) acceptable?
            The inner loops run about n³/6 times. n = 500 gives about 2·10⁷ steps: fast in C++ and Java, a few seconds in Python. Beyond that, look for structure: **Knuth's optimisation** (when the best split point is monotonic, as in optimal binary search trees) brings some of these to O(n²).

            Use it when: the answer for a whole range is built by joining two sub-ranges, or by choosing which element of a range acts last.
        """),
        interview=[
            card("Why do you fill interval DP by length?",
                 "`dp[i][j]` needs every shorter range inside it. Iterating length from small to large guarantees that. Plain `for i` / `for j` ascending reads `dp[k+1][j]` before it's computed.",
                 twists=["Which other loop order also works for interval DP?"]),
            card("In burst balloons, why choose the last balloon rather than the first?",
                 "After the first burst, its two neighbours become adjacent, so the left and right parts depend on each other. The last balloon in a range sees only the range's fixed ends, so the two sides are independent subproblems.",
                 twists=["What happens to the recurrence if you insist on 'first burst'?"], trap=True),
            card("Matrix chain: what's the state, the transition and the cost?",
                 "`dp[i][j]` = fewest scalar multiplications to compute matrices i..j. Try every last split k: `dp[i][k] + dp[k+1][j] + p[i]·p[k+1]·p[j+1]`. O(n³) time, O(n²) space.",
                 twists=["How do you print the optimal bracketing?"]),
            card("Palindrome partitioning II in under O(n³)?",
                 "Precompute a palindrome table in O(n²), then a 1D `cuts[j]` that tries every palindrome ending at j: O(n²) total.",
                 twists=["Can you drop the n² table and still be O(n²) time?"]),
        ],
        checks=[
            predict("""
                def mcm(p):
                    n = len(p) - 1
                    dp = [[0] * n for _ in range(n)]
                    for length in range(2, n + 1):
                        for i in range(n - length + 1):
                            j = i + length - 1
                            dp[i][j] = min(dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]
                                           for k in range(i, j))
                    return dp[0][n - 1]
                print(mcm([10, 30, 5, 60]), mcm([5, 10, 3, 12, 5]))
                """, ["4500 405", "27000 405", "4500 630", "1500 405"], 0,
                    "(AB)C wins for the first chain. The second chain's best order costs 405."),
            predict("""
                def burst(vals):
                    a = [1] + vals + [1]
                    n = len(a)
                    dp = [[0] * n for _ in range(n)]
                    for length in range(2, n):
                        for i in range(n - length):
                            j = i + length
                            dp[i][j] = max(dp[i][k] + dp[k][j] + a[i] * a[k] * a[j] for k in range(i + 1, j))
                    return dp[0][n - 1]
                print(burst([2, 4, 3]))
                """, ["33", "30", "36", "24"], 0,
                    "Burst 4 first (2·4·3 = 24), then 2 (1·2·3 = 6), then 3 (1·3·1 = 3): 33."),
            predict("""
                def min_cuts(s):
                    n = len(s)
                    pal = [[False] * n for _ in range(n)]
                    for i in range(n - 1, -1, -1):
                        for j in range(i, n):
                            pal[i][j] = s[i] == s[j] and (j - i < 2 or pal[i + 1][j - 1])
                    cuts = [0] * n
                    for j in range(n):
                        if not pal[0][j]:
                            cuts[j] = min(cuts[i - 1] + 1 for i in range(1, j + 1) if pal[i][j])
                    return cuts[-1]
                print(min_cuts("aabbc"), min_cuts("banana"), min_cuts("abcd"))
                """, ["2 1 3", "2 2 3", "3 1 3", "2 1 4"], 0,
                    "aa | bb | c, b | anana, and four single letters need three cuts."),
            predict("""
                int L = 10;
                vector<int> c{7, 2, 4};
                sort(c.begin(), c.end());
                c.insert(c.begin(), 0);
                c.push_back(L);
                int n = c.size();
                vector<vector<int>> dp(n, vector<int>(n, 0));
                for (int len = 2; len < n; len++)
                    for (int i = 0; i + len < n; i++) {
                        int j = i + len;
                        dp[i][j] = INT_MAX;
                        for (int k = i + 1; k < j; k++)
                            dp[i][j] = min(dp[i][j], dp[i][k] + dp[k][j]);
                        dp[i][j] += c[j] - c[i];
                    }
                cout << dp[0][n - 1] << "\\n";
                """, ["20", "23", "17", "30"], 0,
                    "Cut at 4 first (10), then 2 on the left piece (4) and 7 on the right (6): 20.", lang="cpp"),
            predict("""
                long[] p = {40, 20, 30, 10, 30};
                int n = p.length - 1;
                long[][] dp = new long[n][n];
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = Long.MAX_VALUE;
                        for (int k = i; k < j; k++)
                            dp[i][j] = Math.min(dp[i][j], dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1]);
                    }
                System.out.println(dp[0][n - 1]);
                """, ["26000", "30000", "27000", "36000"], 0,
                    "The best order is (A(BC))D: 6000 + 8000 + 12000 = 26000.", lang="java"),
            concept("Interval DP with n ≤ 400 and an O(n³) recurrence: should you worry?",
                    ["Not in C++ or Java: about 10⁷ inner steps", "Yes, 400³ is 6·10¹⁰", "Yes, interval DP needs O(n⁴)", "Only if n is odd"], 0,
                    "The k loop averages a third of the range, so the work is about n³/6 ≈ 1.1·10⁷."),
            concept("Why are the cut points sorted and padded with 0 and L in the stick-cutting DP?",
                    ["So a range i..j means one contiguous piece whose length is c[j] − c[i]", "To make the DP faster than O(n³)", "Because cuts must be made left to right", "To remove duplicate cuts"], 0,
                    "The state is a physical piece of stick. That only makes sense if the boundaries are in order and include the ends."),
            review("An AI wrote the interval DP loops like this. What's wrong?", """
                for i in range(n):
                    for j in range(i + 1, n):
                        dp[i][j] = min(dp[i][k] + dp[k + 1][j] + cost(i, k, j) for k in range(i, j))
                """, ["dp[k + 1][j] has a larger start index than i, so it hasn't been filled yet",
                      "range(i, j) should be range(i, j + 1)", "min should be max", "Nothing is wrong"], 0,
                     "Rows with larger i are filled later. Loop by increasing length, or run i from n − 1 down to 0."),
            review("An AI wrote burst balloons by simulating every order. It's correct on small inputs. What's the problem?", """
                def burst(a):
                    if not a:
                        return 0
                    best = 0
                    for k in range(len(a)):
                        left = a[k - 1] if k > 0 else 1
                        right = a[k + 1] if k + 1 < len(a) else 1
                        best = max(best, left * a[k] * right + burst(a[:k] + a[k + 1:]))
                    return best
                """, ["It tries every bursting order, about n! calls; the last-balloon interval DP is O(n³)",
                      "Lines 6-7 pick the wrong neighbours", "The base case should return 1", "Nothing is wrong"], 0,
                     "Choosing the first burst makes the sides depend on each other, so no small state exists. Choosing the last burst gives independent ranges."),
            scenario("Palindrome partitioning on strings of length 2000. Your interval DP is O(n³). What do you change?",
                     ["Precompute the palindrome table, then a 1D min-cuts pass: O(n²)", "Use a bigger array", "Try all 2ⁿ partitions", "Sort the string"], 0,
                     "8·10⁹ steps is far too slow; 4·10⁶ is instant."),
            fill("Fill in the joining cost for matrix chain so it prints 405.", """
                p = [5, 10, 3, 12, 5]
                n = len(p) - 1
                dp = [[0] * n for _ in range(n)]
                for length in range(2, n + 1):
                    for i in range(n - length + 1):
                        j = i + length - 1
                        dp[i][j] = min(dp[i][k] + dp[k + 1][j] + ____ for k in range(i, j))
                print(dp[0][n - 1])
                """, ["p[i] * p[k + 1] * p[j + 1]", "p[i] * p[k] * p[j]", "p[i] + p[k + 1] + p[j + 1]", "p[k] * p[k + 1]"], 0,
                 "The left product is p[i] × p[k+1], the right is p[k+1] × p[j+1]; multiplying them costs all three.", expect="405"),
            order("Put the lines in order: matrix chain by increasing range length, printing 4500.", [
                "p = [10, 30, 5, 60]",
                "n = len(p) - 1",
                "dp = [[0] * n for _ in range(n)]",
                "for length in range(2, n + 1):",
                "    for i in range(n - length + 1):",
                "        j = i + length - 1",
                "        dp[i][j] = min(dp[i][k] + dp[k + 1][j] + p[i] * p[k + 1] * p[j + 1] for k in range(i, j))",
                "print(dp[0][n - 1])",
            ], "Length is the outer loop so every shorter range is ready; j follows from i and the length.", expect="4500"),
        ],
        hook=hook(
            "Cutting a 10-metre roll of cloth at the tailor's: every cut costs the length of the piece on the table. Planning which cut comes first is the whole game, and each piece is its own small version of the problem.",
            "State = a range. Fill short ranges first. Ask which action comes last.",
        ),
    ),
    topic(
        "algo-dp-states", "DP on states: bitmask, trees and state machines", "mastery", 2, 7, 35,
        covers=[
            "Bitmask DP (travelling salesman for small n, assignment)",
            "DP on trees (house robber III, tree diameter)",
            "Buy and sell stock with cooldown and fees as a state machine",
            "Digit DP at a glance",
            "Counting paths with constraints by adding a dimension",
            "How to spot DP in disguise",
        ],
        brief=md("""
            - The state is what you must remember to continue: a set, a node, a mode, a digit position.
            - **Bitmask DP:** a set of up to ~20 items as an integer. TSP: `dp[mask][v]` = shortest path visiting `mask`, ending at v: O(2ⁿ · n²).
            - **Tree DP:** solve children first (post-order), return a small tuple. House robber III returns `(rob_this, skip_this)`; diameter returns the height and updates a best path.
            - **State machines:** stock with cooldown/fee has states like holding, free, cooling; each day moves between them.
            - **Digit DP:** count numbers ≤ N with a property using `(position, tight, extra)`.
            - **Constraints become dimensions:** "paths with at most k turns" adds k to the state.
            - Spot DP: "min / max / count" over sequential choices, greedy fails on a small example, and one parameter is suspiciously small.
            - **Trap:** in C++, `mask & (1 << j) == 0` parses as `mask & ((1 << j) == 0)`. Bracket it.
        """),
        deep=md("""
            ### Bitmask DP
            When n ≤ 20 and the answer depends on **which** items are used, store the used set as bits. Travelling salesman: `dp[mask][v]` = shortest route starting at city 0, visiting exactly the cities in `mask`, ending at v.

            ```python
            def tsp(D):
                n, INF = len(D), float("inf")
                dp = [[INF] * n for _ in range(1 << n)]
                dp[1][0] = 0
                for mask in range(1 << n):
                    for v in range(n):
                        if dp[mask][v] == INF:
                            continue
                        for u in range(n):
                            if not mask >> u & 1:
                                nxt = mask | 1 << u
                                dp[nxt][u] = min(dp[nxt][u], dp[mask][v] + D[v][u])
                return min(dp[-1][v] + D[v][0] for v in range(n))
            ```
            O(2ⁿ · n²): n = 16 is about 1.7·10⁷, fine in C++. Brute force is n!, which is 2·10¹³ for n = 16. Masks increase when you add a bit, so plain ascending order is a valid fill order.

            **Assignment** (n workers, n tasks) is simpler: the number of set bits tells you which worker is next, so `f[mask]` alone is enough: O(2ⁿ · n).

            ### DP on trees
            A tree has no overlapping subtrees, but each node's answer is built from its children, so one post-order pass does it.

            **House robber III:** no parent and child both robbed. Each node returns two numbers:

            ```python
            def rob(node):                 # node = (val, left, right) or None
                if node is None:
                    return (0, 0)          # (best if robbed, best if skipped)
                val, l, r = node
                lr, ls = rob(l)
                rr, rs = rob(r)
                return (val + ls + rs, max(lr, ls) + max(rr, rs))
            ```
            Returning a pair avoids recomputing grandchildren, which a naive "rob me plus grandchildren" recursion does exponentially often.

            **Diameter:** at each node, the longest path through it is left height + right height. Return the height, keep a running maximum. Same pattern for "maximum path sum" with negative values clipped at 0.

            ### State machines
            Some problems have a small set of **modes**. Stock trading with a fee: each day you're either holding a share or not.

            - `hold = max(hold, free - price)`: keep holding, or buy today.
            - `free = max(free, hold + price - fee)`: stay out, or sell today.

            Cooldown adds a third mode ("just sold, can't buy today"). The stock topic draws the full diagram. The same idea models a UPI transaction's states, a vending machine, or regex matching.

            ### Digit DP at a glance
            "How many numbers from 1 to 10¹⁸ have digit sum divisible by 7?" Walk the digits of N from the left. State: position, whether the prefix so far equals N's prefix (`tight`, which limits the next digit), and the property's running value (sum mod 7). 19 × 2 × 7 states, 10 transitions each. Count `f(R) − f(L − 1)` for a range. The competitive-programming track goes deeper.

            ### Constraints become dimensions
            "Grid paths that collect exactly k coins", "cheapest flight with at most k stops", "ways to reach step n without two 2-steps in a row": add the constrained quantity to the state. `dp[r][c][coins]` or `dp[stop][city]`. Cost multiplies by the size of the new dimension.

            ### Spotting DP in disguise
            - The question asks for a **count, min or max** over many combinations.
            - Decisions come in an order, and a decision only cares about a little of the past.
            - A small greedy counterexample exists.
            - Constraints hint at the state: n ≤ 20 → bitmask; N ≤ 10¹⁸ with digit questions → digit DP; a tree with 10⁵ nodes → tree DP; k ≤ 100 → extra dimension.

            Use it when: the brute force recursion has a few changing arguments, and they fit in a table once you name them.
        """),
        interview=[
            card("How do you solve travelling salesman for 15 cities?",
                 "Held-Karp bitmask DP: `dp[mask][v]` = shortest path from the start that visits exactly `mask` and ends at v. Transition by adding an unvisited city. O(2ⁿ · n²) time, O(2ⁿ · n) memory, versus n! for brute force.",
                 twists=["Memory is tight. What's the size of the table for n = 20 with 4-byte ints?", "How do you recover the route?"]),
            card("House robber on a binary tree: what does each call return?",
                 "A pair: the best total if this node is robbed (its value plus both children's 'skipped' values) and if it's skipped (each child's better option). One post-order pass, O(n).",
                 twists=["Why is the recursion 'max(me + grandchildren, children)' slow without memo?"]),
            card("What is digit DP and when do you use it?",
                 "Counting numbers up to N (often 10¹⁸) with a digit property. Process digits from the most significant, with state (position, tight flag, property so far); answer ranges as f(R) − f(L−1).",
                 twists=["What does the `tight` flag mean, and when does it switch off?"]),
            card("How do you recognise a DP problem that doesn't say 'DP'?",
                 "It asks for a count, min or max over combinations; choices are made in sequence and each depends on a small summary of the past; greedy fails on a small case; and a small constraint (n ≤ 20, k ≤ 100) hints at the state.",
                 twists=["The constraints say n ≤ 18. What does that suggest?"]),
            card("Why does `if (mask & (1 << j) == 0)` misbehave in C++?",
                 "`==` binds tighter than `&`, so it computes `mask & ((1 << j) == 0)`, and since `(1 << j) == 0` is false, that is `mask & 0`: the branch never runs. Write `((mask >> j) & 1) == 0`.",
                 twists=["Does the same line work in Python?"], trap=True),
        ],
        checks=[
            predict("""
                D = [[0, 4, 1, 9],
                     [4, 0, 6, 2],
                     [1, 6, 0, 5],
                     [9, 2, 5, 0]]
                n, INF = 4, float("inf")
                dp = [[INF] * n for _ in range(1 << n)]
                dp[1][0] = 0
                for mask in range(1 << n):
                    for v in range(n):
                        if dp[mask][v] == INF:
                            continue
                        for u in range(n):
                            if not mask >> u & 1:
                                dp[mask | 1 << u][u] = min(dp[mask | 1 << u][u], dp[mask][v] + D[v][u])
                print(min(dp[-1][v] + D[v][0] for v in range(n)))
                """, ["12", "13", "17", "8"], 0, "0 → 2 → 3 → 1 → 0 costs 1 + 5 + 2 + 4 = 12."),
            predict("""
                def rob(node):
                    if node is None:
                        return (0, 0)
                    val, l, r = node
                    lr, ls = rob(l)
                    rr, rs = rob(r)
                    return (val + ls + rs, max(lr, ls) + max(rr, rs))

                tree = (3, (4, (1, None, None), (3, None, None)), (5, None, (1, None, None)))
                print(max(rob(tree)))
                """, ["9", "8", "10", "12"], 0,
                    "Robbing 4 and 5 gives 9. Robbing the root with all grandchildren gives 3 + 1 + 3 + 1 = 8."),
            predict("""
                best = 0
                def height(node):
                    global best
                    if node is None:
                        return 0
                    _, l, r = node
                    hl, hr = height(l), height(r)
                    best = max(best, hl + hr)
                    return 1 + max(hl, hr)

                tree = (3, (4, (1, None, None), (3, None, None)), (5, None, (1, None, None)))
                height(tree)
                print(best)
                """, ["4", "3", "5", "6"], 0,
                    "The path 1 → 4 → 3 → 5 → 1 has 4 edges and passes through the root (heights 2 and 2)."),
            predict("""
                from functools import cache
                def no_four(N):
                    digits = list(map(int, str(N)))
                    @cache
                    def go(pos, tight):
                        if pos == len(digits):
                            return 1
                        limit = digits[pos] if tight else 9
                        return sum(go(pos + 1, tight and d == limit) for d in range(limit + 1) if d != 4)
                    return go(0, True)
                print(no_four(100), sum('4' not in str(x) for x in range(101)))
                """, ["82 82", "81 81", "82 81", "90 90"], 0,
                    "Digit DP counts 0..100 without a 4: 81 two-digit strings (with leading zeros) plus 100. Brute force agrees."),
            predict("""
                int cost[3][3] = {{9, 2, 7}, {6, 4, 3}, {5, 8, 1}};
                int n = 3;
                vector<int> f(1 << n, INT_MAX);
                f[0] = 0;
                for (int mask = 0; mask < (1 << n); mask++) {
                    int w = __builtin_popcount(mask);
                    if (w == n || f[mask] == INT_MAX) continue;
                    for (int t = 0; t < n; t++)
                        if (((mask >> t) & 1) == 0)
                            f[mask | 1 << t] = min(f[mask | 1 << t], f[mask] + cost[w][t]);
                }
                cout << f[(1 << n) - 1] << "\\n";
                """, ["9", "10", "7", "12"], 0,
                    "Worker 0 takes task 1 (2), worker 1 task 0 (6), worker 2 task 2 (1): 9. The popcount says which worker is next.", lang="cpp"),
            predict("""
                int[] prices = {3, 5, 1, 6, 4, 8};
                int fee = 1;
                long hold = -prices[0], free = 0;
                for (int i = 1; i < prices.length; i++) {
                    long newHold = Math.max(hold, free - prices[i]);
                    long newFree = Math.max(free, hold + prices[i] - fee);
                    hold = newHold;
                    free = newFree;
                }
                System.out.println(free);
                """, ["8", "11", "7", "6"], 0,
                    "Buy 3 sell 5 (+1 after fee), buy 1 sell 6 (+4), buy 4 sell 8 (+3): 8. Without fees it would be 11.", lang="java"),
            concept("A problem says n ≤ 18 and asks for the cheapest order to visit all n spots. What does the limit suggest?",
                    ["Bitmask DP over visited sets, about 2¹⁸ · 18² steps", "Sorting and greedy", "O(n!) brute force is fine", "Binary search on the answer"], 0,
                    "2¹⁸ · 324 ≈ 8.5·10⁷ is fine in C++; 18! is 6·10¹⁵."),
            order("Put the lines in order: bitmask assignment of 3 workers to 3 tasks, printing 9.", [
                "cost = [[9, 2, 7], [6, 4, 3], [5, 8, 1]]",
                "n = 3",
                "f = [0] + [float('inf')] * ((1 << n) - 1)",
                "for mask in range(1 << n):",
                "    w = bin(mask).count('1')",
                "    for t in range(n):",
                "        if w < n and not mask >> t & 1:",
                "            f[mask | 1 << t] = min(f[mask | 1 << t], f[mask] + cost[w][t])",
                "print(f[-1])",
            ], "The number of tasks already taken (set bits) says which worker is next; masks only grow, so ascending order works.", expect="9"),
            review("An AI wrote house robber III. It's correct but times out on a 10⁴-node tree. Why?", """
                def rob(node):
                    if node is None:
                        return 0
                    val, l, r = node
                    take = val
                    for child in (l, r):
                        if child:
                            take += rob(child[1]) + rob(child[2])
                    skip = rob(l) + rob(r)
                    return max(take, skip)
                """, ["Grandchildren are solved again from every ancestor, so the work grows exponentially",
                      "Line 3 should return -1", "It should use min", "Python recursion is always too slow"], 0,
                     "Return a (rob, skip) pair per node, or memoise by node. Then each node is visited once."),
            review("An AI wrote this C++ check inside a bitmask DP. What's the bug?", """
                for (int mask = 0; mask < (1 << n); mask++)
                    for (int j = 0; j < n; j++)
                        if (mask & (1 << j) == 0)
                            dp[mask | (1 << j)] = min(dp[mask | (1 << j)], dp[mask] + w[j]);
                """, ["`==` binds tighter than `&`, so the test is `mask & ((1 << j) == 0)`", "`1 << j` overflows for j = 1",
                      "The loop should start at mask = 1", "Nothing is wrong"], 0,
                     "Bracket it: `((mask >> j) & 1) == 0`. In Python, `&` binds tighter than `==`, so the same text works there.", lang="cpp"),
            scenario("Count the numbers between 1 and 10¹⁸ whose digits add up to exactly 50. Approach?",
                     ["Digit DP over (position, tight, sum so far)", "Loop over all numbers", "Bitmask DP", "Binary search"], 0,
                     "19 positions × 2 × at most 163 sums × 10 digits is tiny; looping is 10¹⁸."),
            fill("Fill in the 'skip this node' value for house robber III so it prints 9.", """
                def rob(node):
                    if node is None:
                        return (0, 0)
                    val, l, r = node
                    lr, ls = rob(l)
                    rr, rs = rob(r)
                    return (val + ls + rs, ____)

                tree = (3, (2, (1, None, None), (3, None, None)), (5, None, (1, None, None)))
                print(max(rob(tree)))
                """, ["max(lr, ls) + max(rr, rs)", "lr + rr", "ls + rs", "max(lr + rr, val)"], 0,
                 "A skipped node leaves each child free to be robbed or skipped, whichever is better. Here: skip 2 (its children give 4) and rob 5.", expect="9"),
        ],
        hook=hook(
            "A dabbawala planning a route through 12 offices keeps a notebook page for every set of offices already visited and the office they're standing at. Same set, same spot, same best future: no need to plan it twice.",
            "Name exactly what you must remember to continue. That is the state.",
        ),
    ),
    topic(
        "algo-dp-lis", "The LIS family", "interview", 2, 6, 30,
        covers=[
            "LIS with patience sorting",
            "Number of longest increasing subsequences",
            "Russian doll envelopes",
            "Longest chain of pairs",
            "Longest bitonic subsequence",
            "Reconstructing the sequence",
        ],
        brief=md("""
            - **Patience sorting:** deal numbers onto piles, each on the leftmost pile whose top is ≥ it, else a new pile. The number of piles is the LIS length: O(n log n).
            - **Rebuild the LIS:** store, for each element, the index of the tail of the pile to its left; follow those links back from the last pile.
            - **Number of LIS:** O(n²) with `length[i]` and `count[i]`; equal lengths **add** counts, longer ones **reset** them.
            - **Russian dolls:** sort by width ascending and, for equal widths, height **descending**; then strict LIS on heights.
            - **Chain of pairs** `(a, b)` → `(c, d)` with `b < c`: sort by end and pick greedily, O(n log n).
            - **Bitonic:** `inc[i] + dec[i] - 1`, LIS from the left plus LDS from the right.
            - **Trap:** the `tails` array is not the LIS. Only its length is.
        """),
        deep=md("""
            ### Patience sorting
            Deal the numbers like cards. Put each one on the **leftmost pile whose top is ≥ it**; if none, start a new pile on the right. The pile tops always increase from left to right, so binary search finds the pile. The number of piles equals the length of the longest strictly increasing subsequence. The `tails` array from the 1D DP topic is exactly the list of pile tops.

            Why it works: any increasing subsequence uses at most one card per pile (within a pile, later cards are smaller or equal), so LIS ≤ piles. And every card on pile k had a smaller card on pile k − 1 when it was placed, so following those back gives an increasing run of length "number of piles".

            ### Rebuilding the sequence
            Store the index of each pile's top and, when placing element i on pile k, remember `prev[i]` = the index currently on top of pile k − 1:

            ```python
            from bisect import bisect_left
            def lis(a):
                tails, tail_idx, prev = [], [], [-1] * len(a)
                for i, x in enumerate(a):
                    k = bisect_left(tails, x)
                    if k == len(tails):
                        tails.append(x); tail_idx.append(i)
                    else:
                        tails[k] = x; tail_idx[k] = i
                    prev[i] = tail_idx[k - 1] if k else -1
                out, i = [], tail_idx[-1]
                while i != -1:
                    out.append(a[i]); i = prev[i]
                return out[::-1]
            print(lis([3, 1, 8, 2, 5, 9, 4]))   # [1, 2, 5, 9]
            ```

            ```cpp
            std::vector<int> lis(const std::vector<int>& a) {
                std::vector<int> tails, tailIdx, prev(a.size(), -1);
                for (int i = 0; i < (int)a.size(); i++) {
                    int k = std::lower_bound(tails.begin(), tails.end(), a[i]) - tails.begin();
                    if (k == (int)tails.size()) { tails.push_back(a[i]); tailIdx.push_back(i); }
                    else { tails[k] = a[i]; tailIdx[k] = i; }
                    prev[i] = k ? tailIdx[k - 1] : -1;
                }
                std::vector<int> out;
                for (int i = tailIdx.empty() ? -1 : tailIdx.back(); i != -1; i = prev[i]) out.push_back(a[i]);
                std::reverse(out.begin(), out.end());
                return out;
            }
            ```

            ```java
            List<Integer> lis(int[] a) {
                List<Integer> tails = new ArrayList<>(), tailIdx = new ArrayList<>();
                int[] prev = new int[a.length];
                for (int i = 0; i < a.length; i++) {
                    int k = Collections.binarySearch(tails, a[i]);
                    if (k < 0) k = -k - 1;                      // insertion point
                    if (k == tails.size()) { tails.add(a[i]); tailIdx.add(i); }
                    else { tails.set(k, a[i]); tailIdx.set(k, i); }
                    prev[i] = k > 0 ? tailIdx.get(k - 1) : -1;
                }
                LinkedList<Integer> out = new LinkedList<>();
                for (int i = tailIdx.isEmpty() ? -1 : tailIdx.get(tailIdx.size() - 1); i != -1; i = prev[i]) out.addFirst(a[i]);
                return out;
            }
            ```
            `Collections.binarySearch` returns an exact index on equal values, which is what strict LIS wants (replace the equal one).

            ### Counting the LIS
            `length[i]` = LIS ending at i, `count[i]` = how many of them. For each j < i with `a[j] < a[i]`: if `length[j] + 1` beats `length[i]`, set the length and **copy** `count[j]`; if it ties, **add** `count[j]`. The answer sums `count[i]` over all i with the maximum length. For [2, 5, 3, 7, 4, 8] that's 3 sequences of length 4. A Fenwick tree keyed by value gets it to O(n log n).

            ### Russian doll envelopes
            Envelope (w, h) fits inside (W, H) only if `w < W` and `h < H`. Sort by width, then run LIS on heights. The catch: envelopes with the **same width** can't nest, but LIS on heights would happily chain (4, 5) → (4, 6). Sorting equal widths by height **descending** makes any two of them a decreasing pair, so strict LIS picks at most one. The same trick solves "boxes", "people on shoulders" and 2D chains.

            ### Chain of pairs
            Pairs (a, b) with a < b; (a, b) can precede (c, d) if b < c. The O(n²) DP sorts by start and does LIS. Better: sort by **end** and greedily take each pair that starts after the last chosen end. That's activity selection, proved by the exchange argument in the greedy stage.

            ### Bitonic subsequence
            Rises then falls (either part may be empty). `inc[i]` = LIS ending at i from the left, `dec[i]` = longest decreasing subsequence starting at i. Answer: `max(inc[i] + dec[i] - 1)`; the peak is counted twice, hence the −1. Each pass can be O(n log n).

            ### A useful fact
            **Dilworth/Mirsky:** the fewest non-increasing subsequences needed to cover the array equals the length of the longest strictly increasing subsequence. So "minimum number of piles", "minimum trains on a single track", or "minimum missile interceptors" are LIS in disguise.

            Use it when: you see "chain", "nest", "stack on top", "increasing order" or "fewest decreasing groups".
        """),
        interview=[
            card("Explain why patience sorting gives the LIS length.",
                 "An increasing subsequence can take at most one card from each pile, since each pile is non-increasing top to bottom, so LIS ≤ number of piles. Each card placed on pile k saw a smaller top on pile k−1, so walking those links back builds an increasing sequence with one card per pile.",
                 twists=["Which subsequence do the back-links produce: the first, the last, or some LIS?"]),
            card("Russian doll envelopes: why sort heights descending when widths tie?",
                 "Equal widths can't nest, but LIS on heights would chain them if heights increased. Descending heights within a width make them a decreasing run, so a strict LIS takes at most one per width.",
                 twists=["What answer does sorting both ascending give for (4, 5), (4, 6)?"], trap=True),
            card("How do you count the number of longest increasing subsequences?",
                 "O(n²) DP with `length[i]` and `count[i]`: a longer chain through j copies `count[j]`, an equal one adds it. Sum the counts at the maximum length. A Fenwick tree over values gives O(n log n).",
                 twists=["Why is the answer for [2, 2, 2] equal to 3?"]),
            card("What is the fewest non-increasing subsequences that together cover an array?",
                 "By Mirsky's theorem it equals the length of the longest strictly increasing subsequence, so compute LIS in O(n log n).",
                 twists=["Trains arrive in an order and each track must be in decreasing order. How many tracks?"]),
        ],
        checks=[
            predict("""
                from bisect import bisect_left
                def lis(a):
                    tails, tail_idx, prev = [], [], [-1] * len(a)
                    for i, x in enumerate(a):
                        k = bisect_left(tails, x)
                        if k == len(tails):
                            tails.append(x); tail_idx.append(i)
                        else:
                            tails[k] = x; tail_idx[k] = i
                        prev[i] = tail_idx[k - 1] if k else -1
                    out, i = [], tail_idx[-1]
                    while i != -1:
                        out.append(a[i]); i = prev[i]
                    return out[::-1]
                print(lis([3, 1, 8, 2, 5, 9, 4]), lis([5, 2, 6, 3, 7, 4, 8]))
                """, ["[1, 2, 5, 9] [2, 3, 4, 8]", "[1, 2, 4, 9] [2, 3, 4, 8]", "[1, 2, 5, 9] [5, 6, 7, 8]", "[3, 8, 9] [2, 3, 4, 8]"], 0,
                    "Back-links follow real indices, so the result is a genuine subsequence even though the final `tails` differs."),
            predict("""
                def count_lis(a):
                    n = len(a)
                    length, count = [1] * n, [1] * n
                    for i in range(n):
                        for j in range(i):
                            if a[j] < a[i]:
                                if length[j] + 1 > length[i]:
                                    length[i], count[i] = length[j] + 1, count[j]
                                elif length[j] + 1 == length[i]:
                                    count[i] += count[j]
                    best = max(length)
                    return best, sum(c for l, c in zip(length, count) if l == best)
                print(count_lis([2, 5, 3, 7, 4, 8]), count_lis([2, 2, 2]))
                """, ["(4, 3) (1, 3)", "(4, 2) (1, 1)", "(4, 3) (3, 1)", "(3, 3) (1, 3)"], 0,
                    "2-3-4-8, 2-3-7-8, 2-5-7-8. In [2, 2, 2] each single element is a longest strictly increasing subsequence."),
            predict("""
                from bisect import bisect_left
                def dolls(env):
                    env = sorted(env, key=lambda e: (e[0], -e[1]))
                    tails = []
                    for _, h in env:
                        k = bisect_left(tails, h)
                        if k == len(tails):
                            tails.append(h)
                        else:
                            tails[k] = h
                    return len(tails)
                print(dolls([(4, 5), (4, 6), (6, 7), (2, 3), (1, 1), (6, 8)]))
                """, ["4", "6", "5", "3"], 0,
                    "(1, 1) → (2, 3) → (4, 5) → (6, 7). Same-width envelopes can't both be used."),
            predict("""
                def bitonic(a):
                    n = len(a)
                    inc, dec = [1] * n, [1] * n
                    for i in range(n):
                        for j in range(i):
                            if a[j] < a[i]:
                                inc[i] = max(inc[i], inc[j] + 1)
                    for i in range(n - 1, -1, -1):
                        for j in range(i + 1, n):
                            if a[j] < a[i]:
                                dec[i] = max(dec[i], dec[j] + 1)
                    return max(inc[i] + dec[i] - 1 for i in range(n))
                print(bitonic([2, 6, 3, 9, 5, 4, 1, 7]), bitonic([1, 2, 3]))
                """, ["6 3", "7 3", "6 2", "5 3"], 0,
                    "2, 3, 9, 5, 4, 1 rises to 9 then falls. A purely increasing array is bitonic with an empty fall."),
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
                """, ["2 4", "2 3", "3 4", "4 4"], 0,
                    "Strictly increasing: 2, 3. Non-decreasing: 2, 2, 3, 3. `lower_bound` vs `upper_bound` is the only change.", lang="cpp"),
            predict("""
                int[][] pairs = {{5, 9}, {1, 3}, {2, 4}, {4, 6}, {7, 8}};
                Arrays.sort(pairs, (p, q) -> Integer.compare(p[1], q[1]));
                int count = 0, end = Integer.MIN_VALUE;
                for (int[] p : pairs) {
                    if (p[0] > end) { count++; end = p[1]; }
                }
                System.out.println(count);
                """, ["3", "4", "2", "5"], 0,
                    "Sorted by end: (1, 3), (2, 4), (4, 6), (7, 8), (5, 9). Greedy takes (1, 3), (4, 6), (7, 8).", lang="java"),
            concept("In patience sorting, what does the number of piles equal?",
                    ["The length of the longest strictly increasing subsequence", "The number of distinct values",
                     "The length of the longest decreasing subsequence", "log n"], 0,
                    "Each pile can contribute at most one element to an increasing subsequence, and back-links build one that uses every pile."),
            review("An AI solved Russian doll envelopes. On [(4, 5), (4, 6), (6, 7)] it returns 3. What's wrong?", """
                from bisect import bisect_left
                def dolls(env):
                    env.sort()
                    tails = []
                    for _, h in env:
                        k = bisect_left(tails, h)
                        if k == len(tails):
                            tails.append(h)
                        else:
                            tails[k] = h
                    return len(tails)
                """, ["Line 3: equal widths must be sorted by height descending, or (4, 5) → (4, 6) is counted as nesting",
                      "Line 6: should use bisect_right", "Line 11: should return tails[-1]", "Nothing is wrong"], 0,
                     "Sort with key `(w, -h)`. The answer for that input is 2. It also sorts the caller's list in place, a smaller issue."),
            review("An AI wrote 'number of LIS'. On [1, 3, 2, 4] it returns 1 instead of 2. Why?", """
                def count_lis(a):
                    n = len(a)
                    length, count = [1] * n, [1] * n
                    for i in range(n):
                        for j in range(i):
                            if a[j] < a[i]:
                                if length[j] + 1 > length[i]:
                                    length[i], count[i] = length[j] + 1, count[j]
                                elif length[j] + 1 == length[i]:
                                    count[i] = count[j]
                    best = max(length)
                    return sum(c for l, c in zip(length, count) if l == best)
                """, ["Line 10: a tie must add count[j], not overwrite it", "Line 7: should be `>=`", "Line 3: counts should start at 0", "Nothing is wrong"], 0,
                     "1-3-4 and 1-2-4 both end at 4. The tie through 2 overwrote the count from 3 instead of adding to it."),
            scenario("An interviewer gives 10⁵ meeting slots (start, end) and asks for the longest chain where each starts after the previous ends. Your plan?",
                     ["Sort by end time and pick greedily: O(n log n)", "O(n²) LIS over all pairs", "Bitmask DP", "Sort by length"], 0,
                     "The O(n²) DP is correct but too slow at 10⁵. The greedy by earliest end is provably optimal."),
            fill("Fill in the combine step for the longest bitonic subsequence so it prints 6.", """
                a = [2, 6, 3, 9, 5, 4, 1, 7]
                n = len(a)
                inc, dec = [1] * n, [1] * n
                for i in range(n):
                    for j in range(i):
                        if a[j] < a[i]:
                            inc[i] = max(inc[i], inc[j] + 1)
                for i in range(n - 1, -1, -1):
                    for j in range(i + 1, n):
                        if a[j] < a[i]:
                            dec[i] = max(dec[i], dec[j] + 1)
                print(max(____ for i in range(n)))
                """, ["inc[i] + dec[i] - 1", "inc[i] + dec[i]", "inc[i] * dec[i]", "max(inc[i], dec[i])"], 0,
                 "The peak is in both the rising and falling parts, so subtract one.", expect="6"),
            order("Put the lines in order: LIS length with bisect, printing 4.", [
                "from bisect import bisect_left",
                "tails = []",
                "for x in [6, 2, 9, 4, 5, 1, 7]:",
                "    k = bisect_left(tails, x)",
                "    tails[k:k + 1] = [x]",
                "print(len(tails))",
            ], "The slice assignment replaces tails[k], or appends when k == len(tails).", expect="4"),
        ],
        hook=hook(
            "Playing patience with a shuffled deck: each card goes on the leftmost pile with a bigger top, or starts a new pile. When the deck runs out, the number of piles is the longest rising run you could have picked.",
            "Piles = LIS length. Keep back-links to rebuild. Sort ties the opposite way for 2D.",
        ),
    ),
    topic(
        "algo-dp-counting", "Counting DP: paths, ways and partitions", "interview", 2, 6, 28,
        covers=[
            "Counting paths with obstacles",
            "Ways to make change: order matters vs not",
            "Counting with modulo (10⁹ + 7)",
            "Integer partitions",
            "Dice roll sums",
            "Avoiding double counting",
        ],
        brief=md("""
            - Counting DP replaces `min`/`max` with `+`: `ways[state] = Σ ways[previous states]`.
            - **Obstacles:** a blocked cell has 0 ways; everything else adds above and left. Cells after an obstacle in row 0 are 0, not 1.
            - **Combinations** (2+1 same as 1+2): coins outer loop, amount inner. **Sequences** (order matters): amount outer, coins inner.
            - **Modulo:** take `% MOD` after every add or multiply; for subtraction use `(a - b) % MOD + MOD` in C++/Java.
            - **Partitions of n** = coin change with coins 1..n; distinct parts use the 0/1 (downward) loop.
            - **Dice:** `dp[k][s] = Σ dp[k-1][s - face]`.
            - **Double counting:** count each object in one canonical form (sorted parts, a fixed first choice) or use the complement.
            - **Trap:** in C++/Java, `a * b % MOD` overflows `int` before the `%`. Use 64-bit.
        """),
        deep=md("""
            ### Paths with obstacles
            A robot moves right or down on a grid with blocked cells. `ways[r][c] = 0` if blocked, else `ways[r-1][c] + ways[r][c-1]`. The classic bug: setting all of row 0 to 1. Once a cell in row 0 is blocked, everything to its right is unreachable from the start.

            ```python
            def paths(grid):
                C = len(grid[0])
                row = [0] * C
                row[0] = 1
                for line in grid:
                    for c in range(C):
                        if line[c] == "#":
                            row[c] = 0
                        elif c:
                            row[c] += row[c - 1]
                return row[-1]
            ```
            One rolling row is enough: `row[c]` still holds the value from above when we add the left neighbour.

            ### Combinations vs sequences
            How many ways to pay ₹4 with ₹1 and ₹2 coins?

            - If {1, 1, 2} in any order counts once: **3** (1111, 112, 22). Coins outside, so each coin type is considered once, and combinations are built in a fixed coin order.
            - If 1+1+2, 1+2+1 and 2+1+1 are different: **5**. Amount outside, so every coin can be the last one at every amount. This is climbing stairs with steps {1, 2}.

            ```python
            combos = [1] + [0] * 4
            for c in (1, 2):
                for x in range(c, 5):
                    combos[x] += combos[x - c]
            seqs = [1] + [0] * 4
            for x in range(1, 5):
                for c in (1, 2):
                    if c <= x:
                        seqs[x] += seqs[x - c]
            print(combos[4], seqs[4])   # 3 5
            ```

            ### Modulo arithmetic
            Counts explode: paths in a 100 × 100 grid exceed 10⁵⁸. Problems ask for the answer mod 10⁹ + 7, a prime that fits in 32 bits, and two of them add without overflowing a signed 32-bit int. Rules:

            - Reduce after each `+` and each `*`.
            - A product of two reduced values reaches about 10¹⁸: use `long long` / `long`.
            - Subtraction can go negative: in C++ and Java `%` keeps the sign, so write `((a - b) % MOD + MOD) % MOD`. Python's `%` is already non-negative.
            - Division needs a modular inverse (`pow(x, MOD - 2, MOD)` since MOD is prime).

            ```cpp
            const long long MOD = 1'000'000'007;
            long long a = 999'999'999, b = 999'999'999;
            long long prod = a * b % MOD;              // fine in 64-bit
            long long diff = ((3 - 5) % MOD + MOD) % MOD;   // 1000000005
            ```

            ```java
            final long MOD = 1_000_000_007L;
            long prod = 999_999_999L * 999_999_999L % MOD;
            long diff = ((3 - 5) % MOD + MOD) % MOD;   // 1000000005
            ```

            Python's integers never overflow, but reducing still keeps numbers small and fast.

            ### Integer partitions
            p(n) counts ways to write n as a sum of positive integers, ignoring order: p(5) = 7 (5, 4+1, 3+2, 3+1+1, 2+2+1, 2+1+1+1, 1+1+1+1+1). It's coin change with coins 1..n, combinations style: O(n²). Partitions into **distinct** parts use the 0/1 knapsack direction (each part once): 5, 4+1, 3+2 gives 3.

            ### Dice sums
            Ways to roll a total of s with k six-sided dice: `dp[k][s] = Σ dp[k-1][s - f]` for f = 1..6. Two dice make 7 in 6 ways out of 36. A prefix sum over the previous row makes each cell O(1) instead of O(faces), useful when faces = 1000.

            ### Not counting the same thing twice
            - Choose a **canonical order**: partitions with parts in non-increasing order, or combinations with coin types in a fixed order. Each object then has one representation.
            - **Complement:** "strings with at least one vowel" = all strings − strings with no vowels.
            - **Inclusion–exclusion** when two conditions overlap.
            - Test on a tiny case by brute force. If brute force says 3 and your DP says 5, you're counting orders.

            Use it when: the question says "how many ways", "number of paths" or "count", usually with "modulo 10⁹ + 7".
        """),
        interview=[
            card("Coin change ways: why does swapping the loops change the answer?",
                 "Coins outside means each combination is built in one fixed coin order, so 1+2 and 2+1 are the same. Amount outside lets any coin be last at every step, so different orders count separately.",
                 twists=["Which loop order is 'climbing stairs'?", "Which one would you use to count UPI PIN-like sequences of digits summing to 10?"]),
            card("Why 10⁹ + 7, and what are the overflow rules?",
                 "It's prime (so inverses exist), and fits in 32 bits with room for one addition. Reduce after every operation, multiply in 64-bit, and fix negative results of subtraction by adding MOD in C++ and Java.",
                 twists=["Is `(a - b) % MOD` safe in Python?"], trap=True),
            card("Count grid paths avoiding obstacles. What's the common bug?",
                 "Initialising the whole first row and column to 1. After a blocked cell, the rest of that row or column is unreachable and must be 0. Let the general recurrence handle the edges.",
                 twists=["Do it in O(columns) memory."]),
            card("How do you avoid double counting in counting DP?",
                 "Give every object one canonical form (sorted parts, fixed order of choices) and count only that form; or count the complement; or use inclusion–exclusion. Check against brute force on tiny inputs.",
                 twists=["How many ways to write 4 as an unordered sum of 1s and 2s, and which loop order gives it?"]),
        ],
        checks=[
            predict("""
                def paths(grid):
                    C = len(grid[0])
                    row = [0] * C
                    row[0] = 1
                    for line in grid:
                        for c in range(C):
                            if line[c] == "#":
                                row[c] = 0
                            elif c:
                                row[c] += row[c - 1]
                    return row[-1]
                print(paths(["...", ".#.", "..."]), paths(["..#.", "....", "#...", "...."]))
                """, ["2 12", "6 12", "2 20", "3 12"], 0,
                    "The centre block leaves only the two border routes. The second grid has 12 routes around its two blocks."),
            predict("""
                combos = [1] + [0] * 4
                for c in (1, 2):
                    for x in range(c, 5):
                        combos[x] += combos[x - c]
                seqs = [1] + [0] * 4
                for x in range(1, 5):
                    for c in (1, 2):
                        if c <= x:
                            seqs[x] += seqs[x - c]
                print(combos[4], seqs[4])
                """, ["3 5", "5 3", "3 3", "5 5"], 0,
                    "Unordered: 1111, 112, 22. Ordered: 1111, 112, 121, 211, 22."),
            predict("""
                n = 5
                parts = [1] + [0] * n
                for k in range(1, n + 1):
                    for x in range(k, n + 1):
                        parts[x] += parts[x - k]
                distinct = [1] + [0] * n
                for k in range(1, n + 1):
                    for x in range(n, k - 1, -1):
                        distinct[x] += distinct[x - k]
                print(parts[n], distinct[n])
                """, ["7 3", "7 2", "5 3", "16 3"], 0,
                    "p(5) = 7. Distinct parts: 5, 4+1, 3+2. The downward loop uses each part once."),
            predict("""
                def dice(k, target, faces=6):
                    dp = [1] + [0] * target
                    for _ in range(k):
                        nxt = [0] * (target + 1)
                        for s in range(target + 1):
                            for f in range(1, faces + 1):
                                if s >= f:
                                    nxt[s] += dp[s - f]
                        dp = nxt
                    return dp[target]
                print(dice(2, 7), dice(3, 10))
                """, ["6 27", "6 25", "5 27", "7 27"], 0,
                    "Six pairs make 7. Three dice make 10 in 27 of the 216 outcomes."),
            predict("""
                const long long MOD = 1'000'000'007;
                long long a = 1, b = 1;
                for (int i = 2; i <= 100; i++) { long long c = (a + b) % MOD; a = b; b = c; }
                long long diff = ((3 - 5) % MOD + MOD) % MOD;
                cout << b << " " << diff << "\\n";
                """, ["782204094 1000000005", "782204094 -2", "573147844 1000000005", "Error: RuntimeError"], 0,
                    "Ways to climb 100 stairs, mod 10⁹ + 7. The negative difference is fixed by adding MOD.", lang="cpp"),
            predict("""
                long MOD = 7;
                System.out.println((3 - 5) % MOD + " " + ((3 - 5) % MOD + MOD) % MOD);
                """, ["-2 5", "5 5", "-2 -2", "2 5"], 0,
                    "Java's `%` keeps the sign of the left side. Add MOD and reduce again for a proper residue.", lang="java"),
            concept("You must count sequences of ₹1, ₹2 and ₹5 payments adding to ₹50, where order matters. Loop order?",
                    ["Amount in the outer loop, coins in the inner loop", "Coins in the outer loop, amount in the inner loop",
                     "Either; they count the same thing", "Amount downward, like 0/1 knapsack"], 0,
                    "With amount outside, every coin can be the last payment at every amount, so orders are distinct."),
            review("An AI counted grid paths with obstacles. On ['.#.', '...'] it returns 2. What's wrong?", """
                def paths(g):
                    R, C = len(g), len(g[0])
                    dp = [[0] * C for _ in range(R)]
                    for c in range(C):
                        dp[0][c] = 1
                    for r in range(R):
                        dp[r][0] = 1
                    for r in range(1, R):
                        for c in range(1, C):
                            dp[r][c] = 0 if g[r][c] == "#" else dp[r - 1][c] + dp[r][c - 1]
                    return dp[-1][-1]
                """, ["Lines 4-7: the first row and column ignore obstacles, so cells beyond a block still count 1",
                      "Line 10: should multiply", "Line 3: the rows alias each other", "Nothing is wrong"], 0,
                     "The block at (0, 1) cuts off (0, 2). The only real path goes down first: answer 1."),
            review("An AI counts ways modulo 10⁹ + 7 in C++. What's the bug?", """
                const int MOD = 1000000007;
                int combine(int ways_left, int ways_right) {
                    return ways_left * ways_right % MOD;
                }
                """, ["Line 3: the product of two ints near 10⁹ overflows before the %, which is undefined behaviour",
                      "Line 1: MOD should be 10⁹ + 9", "Line 3: % should come before *", "Nothing is wrong"], 0,
                     "Cast to 64-bit first: `1LL * ways_left * ways_right % MOD`.", lang="cpp"),
            scenario("An interviewer asks for the number of ways to climb n stairs (1 or 2 steps) with n up to 10¹⁸, mod 10⁹ + 7. What's the plan?",
                     ["Matrix exponentiation of [[1, 1], [1, 0]]: O(log n)", "A bottom-up loop to n", "Memoised recursion", "A closed form with floating-point φⁿ"], 0,
                     "Linear recurrences with constant coefficients become a matrix power; a loop to 10¹⁸ never finishes, and floats lose precision."),
            fill("Fill in the dice transition so it prints 6.", """
                target = 7
                dp = [1] + [0] * target
                for _ in range(2):
                    nxt = [0] * (target + 1)
                    for s in range(1, target + 1):
                        for f in range(1, 7):
                            if s >= f:
                                ____
                    dp = nxt
                print(dp[target])
                """, ["nxt[s] += dp[s - f]", "nxt[s] = dp[s - f]", "nxt[s] += dp[s]", "dp[s] += dp[s - f]"], 0,
                 "The new row adds every way the previous dice could reach s − face.", expect="6"),
            order("Put the lines in order: count partitions of 6, printing 11.", [
                "n = 6",
                "ways = [1] + [0] * n",
                "for part in range(1, n + 1):",
                "    for x in range(part, n + 1):",
                "        ways[x] += ways[x - part]",
                "print(ways[n])",
            ], "Coin change with coins 1..n, parts in the outer loop so each partition is counted once.", expect="11"),
        ],
        hook=hook(
            "Counting routes from home to college through Bengaluru's one-way grid: each junction's count is the sum of the junctions that feed into it, and a closed road just contributes zero.",
            "Swap min for plus. Fix an order so each object is counted once. Reduce mod after every step.",
        ),
    ),
    topic(
        "algo-dp-stocks", "Stock problems as one state machine", "interview", 3, 6, 28,
        covers=[
            "One transaction and unlimited transactions",
            "At most k transactions",
            "Cooldown and transaction fees",
            "States: holding vs not holding",
            "Reducing to O(1) space",
            "Explaining the state diagram",
        ],
        brief=md("""
            - Every variant is one machine: each day you are **holding** a share or **not holding**, and a buy or sell moves you between them.
            - `hold = max(hold, free - price)`; `free = max(free, hold + price)`. Start with `hold = -∞`, `free = 0`.
            - **One transaction:** track the lowest price so far; best = `max(price - low)`.
            - **Unlimited:** add every positive day-to-day rise (same as the machine).
            - **At most k:** one `(hold, free)` pair per transaction count: O(n·k). If `k ≥ n/2`, it's unlimited.
            - **Fee:** subtract it when selling. **Cooldown:** add a "just sold" state that can't buy next day.
            - All states only need yesterday, so O(1) space (O(k) for k transactions).
            - **Trap:** updating `hold` and then using the new `hold` to compute `free` on the same day. Use yesterday's values.
        """),
        deep=md("""
            ### The machine
            Draw two circles: **free** (no share) and **hold** (one share). Each day:

            - free → free (do nothing) or free → hold (buy: pay the price)
            - hold → hold (do nothing) or hold → free (sell: receive the price, minus any fee)

            Each state stores the best cash you can have while in it. Day by day:

            ```python
            def max_profit(prices, fee=0):
                hold, free = float("-inf"), 0
                for p in prices:
                    hold, free = max(hold, free - p), max(free, hold + p - fee)
                return free
            ```
            The tuple assignment uses yesterday's `hold` and `free` on the right. Buying and selling on the same day is harmless (profit 0 minus a fee), so even sequential updates give the same answer here, but in the cooldown version order matters.

            ### One transaction
            Only one buy is allowed, so the buy must come from 0 cash: `hold = max(hold, -p)`. Equivalent and easier to say: keep the lowest price so far and the best `p - low`. For prices `[7, 2, 5, 1, 6, 3]` that's buy at 1, sell at 6: 5.

            ### Unlimited transactions
            The machine above with no limit. The greedy view: every rise from one day to the next can be captured, so the answer is the sum of positive differences. For the same prices: (5 − 2) + (6 − 1) = 8.

            ### At most k transactions
            Add the count to the state. `buy[t]` = best cash holding a share bought in the t-th transaction; `sell[t]` = best cash after completing t transactions.

            ```python
            def max_profit_k(prices, k):
                buy = [float("-inf")] * (k + 1)
                sell = [0] * (k + 1)
                for p in prices:
                    for t in range(1, k + 1):
                        buy[t] = max(buy[t], sell[t - 1] - p)
                        sell[t] = max(sell[t], buy[t] + p)
                return sell[k]
            ```

            ```cpp
            long long maxProfitK(const std::vector<int>& prices, int k) {
                std::vector<long long> buy(k + 1, LLONG_MIN / 2), sell(k + 1, 0);
                for (int p : prices)
                    for (int t = 1; t <= k; t++) {
                        buy[t] = std::max(buy[t], sell[t - 1] - p);
                        sell[t] = std::max(sell[t], buy[t] + p);
                    }
                return sell[k];
            }
            ```

            ```java
            long maxProfitK(int[] prices, int k) {
                long[] buy = new long[k + 1], sell = new long[k + 1];
                Arrays.fill(buy, Long.MIN_VALUE / 2);
                for (int p : prices)
                    for (int t = 1; t <= k; t++) {
                        buy[t] = Math.max(buy[t], sell[t - 1] - p);
                        sell[t] = Math.max(sell[t], buy[t] + p);
                    }
                return sell[k];
            }
            ```
            The key detail: buying for transaction t uses `sell[t - 1]`, the cash after finishing t − 1 transactions. Using `sell[t]` would let one transaction count repeat. `LLONG_MIN / 2` avoids overflow when a price is added to "minus infinity". O(n·k) time, O(k) space. A profitable transaction needs at least two days, so with `k ≥ n / 2` the limit never binds: switch to the unlimited version (this matters when k = 10⁹).

            ### Fees and cooldown
            - **Fee:** pay it once per round trip, at the sell: `free = max(free, hold + p - fee)`.
            - **Cooldown** (after selling you must wait a day): three states. `hold`, `sold` (sold today), `rest` (free and allowed to buy).

            ```python
            hold, sold, rest = float("-inf"), 0, 0
            for p in prices:
                hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
            answer = max(sold, rest)
            ```
            You can only buy from `rest`, and `sold` flows into `rest` a day later. Here the simultaneous assignment is essential.

            ### Saying it in an interview
            "I'll model each day as a state machine with states holding and not holding. Each state is the best cash so far in that state. Transitions are buy, sell or wait. The variants just add states: a transaction counter for k, a 'just sold' state for cooldown, a fee on the sell edge. Each day only needs yesterday's values, so space is O(1)." That one paragraph covers six LeetCode-style problems and the follow-ups quant firms like (short selling adds a "short" state; a holding limit of 2 shares adds "hold 2").

            Use it when: decisions happen day by day and what you may do next depends on a small mode, not on the full history.
        """),
        interview=[
            card("Solve 'best time to buy and sell' for one transaction.",
                 "Scan once, keeping the lowest price so far and the best `price - low`. O(n) time, O(1) space. If prices only fall, the answer is 0 (don't trade).",
                 twists=["Return the buy and sell days, not just the profit.", "What if you must make exactly one trade even at a loss?"]),
            card("Why is unlimited-transaction profit the sum of positive daily differences?",
                 "Any rising stretch from a to b equals the sum of its daily rises, and a falling day is never worth holding through, so capturing every up-day is optimal and nothing better exists.",
                 twists=["Does that still hold with a fee per transaction?"], trap=True),
            card("At most k transactions: state and complexity?",
                 "`buy[t]` and `sell[t]` for t = 1..k; buy[t] comes from sell[t−1] minus today's price. O(n·k) time, O(k) space. If k ≥ n/2, the limit never matters, so use the unlimited solution.",
                 twists=["What breaks if buy[t] uses sell[t] instead of sell[t−1]?", "k = 10⁹ and n = 10⁵: what do you do?"]),
            card("Draw the state machine for cooldown.",
                 "Three states: hold, sold (sold today) and rest (free to buy). hold → sold by selling, sold → rest automatically, rest → hold by buying, and each of hold and rest can wait. The answer is max(sold, rest) at the end.",
                 twists=["Why must all three updates use yesterday's values?"]),
            card("A quant interviewer adds short selling. How does the model change?",
                 "Add a 'short' state: entering it sells at today's price, leaving it buys back. Each state still keeps the best cash, and transitions are the same max-of-options updates.",
                 twists=["Now you may hold up to 2 shares. How many states?"]),
        ],
        checks=[
            predict("""
                prices = [7, 2, 5, 1, 6, 3]
                low, best = float("inf"), 0
                for p in prices:
                    low = min(low, p)
                    best = max(best, p - low)
                print(best, sum(max(0, b - a) for a, b in zip(prices, prices[1:])))
                """, ["5 8", "5 5", "4 8", "6 8"], 0,
                    "One trade: buy 1, sell 6. Unlimited: (5 − 2) + (6 − 1)."),
            predict("""
                def max_profit_k(prices, k):
                    buy = [float("-inf")] * (k + 1)
                    sell = [0] * (k + 1)
                    for p in prices:
                        for t in range(1, k + 1):
                            buy[t] = max(buy[t], sell[t - 1] - p)
                            sell[t] = max(sell[t], buy[t] + p)
                    return sell[k]
                q = [2, 9, 1, 4, 3, 8, 5, 10]
                print(max_profit_k(q, 1), max_profit_k(q, 2), max_profit_k(q, 4))
                """, ["9 16 20", "9 14 20", "8 16 20", "9 16 19"], 0,
                    "k = 1: buy 1 sell 10. k = 2: 2→9 and 1→10. With 4 trades every rise is caught: 7 + 3 + 5 + 5."),
            predict("""
                prices = [1, 4, 2, 7, 5, 9]
                hold, sold, rest = float("-inf"), 0, 0
                for p in prices:
                    hold, sold, rest = max(hold, rest - p), hold + p, max(rest, sold)
                print(max(sold, rest))
                """, ["8", "12", "9", "6"], 0,
                    "Catching every rise needs a buy the day right after a sale, which cooldown forbids. Holding from 1 to 9 earns 8, more than any legal split (1 → 4 then 7 → 9 is only 5)."),
            predict("""
                vector<int> prices{3, 1, 4, 8, 7, 2, 5};
                int k = 2;
                vector<long long> buy(k + 1, LLONG_MIN / 2), sell(k + 1, 0);
                for (int p : prices)
                    for (int t = 1; t <= k; t++) {
                        buy[t] = max(buy[t], sell[t - 1] - p);
                        sell[t] = max(sell[t], buy[t] + p);
                    }
                cout << sell[1] << " " << sell[2] << "\\n";
                """, ["7 10", "7 7", "8 10", "7 11"], 0,
                    "One trade: 1 → 8. Two trades: 1 → 8 and 2 → 5.", lang="cpp"),
            predict("""
                int[] prices = {1, 4, 2, 7, 5, 9};
                int fee = 2;
                long hold = Long.MIN_VALUE / 2, free = 0;
                for (int p : prices) {
                    long h = Math.max(hold, free - p);
                    long f = Math.max(free, hold + p - fee);
                    hold = h;
                    free = f;
                }
                System.out.println(free);
                """, ["6", "7", "8", "12"], 0,
                    "Each round trip costs 2. One long hold (1 → 9), two trades (1 → 7, 5 → 9) and three trades (1 → 4, 2 → 7, 5 → 9) all net 6: fees take away the edge of trading often.", lang="java"),
            predict("""
                prices = [5, 4, 3, 2]
                hold, free = float("-inf"), 0
                for p in prices:
                    hold, free = max(hold, free - p), max(free, hold + p)
                print(free)
                """, ["0", "-1", "-3", "Error: OverflowError"], 0,
                    "Falling prices: never trading is best, and `free` stays 0."),
            concept("With n = 10⁵ days and at most k = 10⁹ transactions, what should the solution do?",
                    ["Notice k ≥ n/2 and use the unlimited version in O(n)", "Run the O(n·k) DP", "Return 0", "Use bitmask DP"], 0,
                    "A profitable trade takes at least two days, so you can never make more than n/2. The O(n·k) table would be 10¹⁴ steps."),
            review("An AI wrote one-transaction profit. On [3, 5, 4] it returns 5. Why?", """
                def max_profit(prices):
                    low, best = 0, 0
                    for p in prices:
                        low = min(low, p)
                        best = max(best, p - low)
                    return best
                """, ["Line 2: `low` starts at 0, so it never rises to a real price; use infinity or prices[0]",
                      "Line 5: should be `low - p`", "Line 4 and 5 are in the wrong order", "Nothing is wrong"], 0,
                     "With low = 0 the code returns the highest price, as if the share was free. Correct answer: 2."),
            review("An AI wrote the k-transaction DP. With k = 1 on [1, 5, 2, 6] it returns 8. What's wrong?", """
                def max_profit_k(prices, k):
                    buy = [float("-inf")] * (k + 1)
                    sell = [0] * (k + 1)
                    for p in prices:
                        for t in range(1, k + 1):
                            buy[t] = max(buy[t], sell[t] - p)
                            sell[t] = max(sell[t], buy[t] + p)
                    return sell[k]
                """, ["Line 6: buying must use sell[t - 1]; using sell[t] lets transaction t repeat forever",
                      "Line 2: buy should start at 0", "Line 7: should be buy[t] - p", "Nothing is wrong"], 0,
                     "With sell[t] the 'one transaction' can restart after selling, so k stops limiting anything. Correct answer: 5."),
            scenario("The interviewer says: 'Don't give me six solutions. Explain one model for all stock problems.' What do you say?",
                     ["States for holding / not holding (plus a counter, a cooldown or a fee edge as needed), each storing best cash, updated daily from yesterday",
                      "Always sum the positive differences", "Sort the prices and pair the smallest with the largest", "Use a heap of prices"], 0,
                     "One state machine; variants add states or edge costs. That's the answer they're fishing for."),
            fill("Fill in the cooldown transition for `rest` so it prints 9.", """
                prices = [2, 5, 1, 3, 0, 6]
                hold, sold, rest = float("-inf"), 0, 0
                for p in prices:
                    hold, sold, rest = max(hold, rest - p), hold + p, ____
                print(max(sold, rest))
                """, ["max(rest, sold)", "rest", "sold", "max(rest, hold)"], 0,
                 "Tomorrow's rest is either today's rest (keep waiting) or today's sold (cooldown is over). Here: 2 → 5, cool off on 1, then 0 → 6.", expect="9"),
            order("Put the lines in order: unlimited transactions as a state machine, printing 8.", [
                "prices = [7, 2, 5, 1, 6, 3]",
                "hold, free = float('-inf'), 0",
                "for p in prices:",
                "    hold, free = max(hold, free - p), max(free, hold + p)",
                "print(free)",
            ], "Initialise both states, update them together each day, answer with the not-holding state.", expect="8"),
        ],
        hook=hook(
            "A Dalal Street trader's day has only two moods: holding a share or holding cash. Every rule in every stock puzzle just adds a mood (cooling off after a sale) or a toll (brokerage on each sale).",
            "Name the states, give each the best cash so far, update all from yesterday.",
        ),
    ),
    topic(
        "algo-dp-strings-hard", "Hard string DP: regex, wildcard, distinct subsequences", "mastery", 2, 7, 35,
        covers=[
            "Regular expression matching with . and *",
            "Wildcard matching with ? and *",
            "Distinct subsequences",
            "Shortest common supersequence",
            "Scramble strings",
            "Careful base cases (empty string, empty pattern)",
        ],
        brief=md("""
            - All of these use `dp[i][j]` over prefixes `s[:i]` and `p[:j]` (or `t[:j]`), padded with an empty row and column.
            - **Regex:** `x*` means zero or more of x. `dp[i][j] = dp[i][j-2]` (zero copies) or (`x` matches `s[i-1]` and `dp[i-1][j]`) (one more copy).
            - **Wildcard:** `*` matches any run, so `dp[i][j] = dp[i][j-1] or dp[i-1][j]`; `?` matches one character.
            - **Distinct subsequences:** ways `t` appears in `s`: `dp[i][j] = dp[i-1][j] + (s[i-1] == t[j-1]) · dp[i-1][j-1]`.
            - **Shortest common supersequence:** length `m + n − LCS`; build it by walking the LCS table.
            - **Scramble:** memoise `(a, b)` substrings and try every split, swapped or not; prune when letter counts differ.
            - **Trap:** forgetting `dp[0][j]`: an empty string matches `a*b*` (regex) and `**` (wildcard).
        """),
        deep=md("""
            ### Regular expressions with `.` and `*`
            `.` matches any one character; `*` means zero or more of the **preceding** element. The pattern must match the whole string.

            ```python
            def regex(s, p):
                m, n = len(s), len(p)
                dp = [[False] * (n + 1) for _ in range(m + 1)]
                dp[0][0] = True
                for j in range(2, n + 1):                 # empty s vs a*, a*b*, ...
                    if p[j - 1] == "*":
                        dp[0][j] = dp[0][j - 2]
                for i in range(1, m + 1):
                    for j in range(1, n + 1):
                        if p[j - 1] == "*":
                            dp[i][j] = dp[i][j - 2] or (p[j - 2] in (s[i - 1], ".") and dp[i - 1][j])
                        else:
                            dp[i][j] = dp[i - 1][j - 1] and p[j - 1] in (s[i - 1], ".")
                return dp[m][n]
            ```

            ```cpp
            bool regex(const std::string& s, const std::string& p) {
                int m = s.size(), n = p.size();
                std::vector<std::vector<char>> dp(m + 1, std::vector<char>(n + 1, 0));
                dp[0][0] = 1;
                for (int j = 2; j <= n; j++) if (p[j - 1] == '*') dp[0][j] = dp[0][j - 2];
                for (int i = 1; i <= m; i++)
                    for (int j = 1; j <= n; j++) {
                        if (p[j - 1] == '*')
                            dp[i][j] = dp[i][j - 2] || ((p[j - 2] == s[i - 1] || p[j - 2] == '.') && dp[i - 1][j]);
                        else
                            dp[i][j] = dp[i - 1][j - 1] && (p[j - 1] == s[i - 1] || p[j - 1] == '.');
                    }
                return dp[m][n];
            }
            ```

            ```java
            boolean regex(String s, String p) {
                int m = s.length(), n = p.length();
                boolean[][] dp = new boolean[m + 1][n + 1];
                dp[0][0] = true;
                for (int j = 2; j <= n; j++) if (p.charAt(j - 1) == '*') dp[0][j] = dp[0][j - 2];
                for (int i = 1; i <= m; i++)
                    for (int j = 1; j <= n; j++) {
                        char pc = p.charAt(j - 1);
                        if (pc == '*') {
                            char prev = p.charAt(j - 2);
                            dp[i][j] = dp[i][j - 2] || ((prev == s.charAt(i - 1) || prev == '.') && dp[i - 1][j]);
                        } else {
                            dp[i][j] = dp[i - 1][j - 1] && (pc == s.charAt(i - 1) || pc == '.');
                        }
                    }
                return dp[m][n];
            }
            ```
            The star case reads `dp[i-1][j]`, the **same** pattern column: after eating one character, `x*` is still available to eat more. That's what makes "zero or more" work with only two options. Real regex engines (like Python's `re`) use backtracking or automata; this DP is the interview version.

            ### Wildcard matching
            `?` matches exactly one character, `*` any sequence including empty. Unlike regex, `*` stands alone:

            - `*`: `dp[i][j] = dp[i][j-1]` (star matches nothing) or `dp[i-1][j]` (star eats `s[i-1]` and continues).
            - otherwise: `dp[i-1][j-1]` and the characters match or the pattern has `?`.

            Base row: `dp[0][j]` is True only while the pattern so far is all stars. "upi-ref-42" matches "upi*42". A greedy two-pointer with backtracking to the last star also runs in O(mn) worst case and O(1) space.

            ### Distinct subsequences
            In how many ways does `t` appear as a subsequence of `s`? Each character of s is either used to match the current last character of t or skipped: `dp[i][j] = dp[i-1][j] + (s[i-1] == t[j-1]) · dp[i-1][j-1]`, with `dp[i][0] = 1` (the empty t appears once in anything). One rolling row works if j runs **downward**, exactly like 0/1 knapsack. "bananas" contains "ban" 3 times. Counts grow fast: use 64-bit or a modulus in C++ and Java.

            ### Shortest common supersequence
            The shortest string containing both a and b as subsequences has length `m + n − LCS(a, b)`: the common part is written once. Build it by walking the LCS table from the corner: on a match write the character once and go diagonally; otherwise write the character from the side you move away from; at the end, write what's left of either string. "chai" and "chat" give "chati" (or "chait").

            ### Scramble strings
            A string is scrambled by splitting it into two non-empty parts, optionally swapping them, and scrambling each part recursively. `b` is a scramble of `a` if, for some split k, either the halves match in order or crosswise:

            ```python
            from functools import cache
            @cache
            def scramble(a, b):
                if a == b:
                    return True
                if sorted(a) != sorted(b):
                    return False
                n = len(a)
                return any((scramble(a[:k], b[:k]) and scramble(a[k:], b[k:])) or
                           (scramble(a[:k], b[n - k:]) and scramble(a[k:], b[:n - k]))
                           for k in range(1, n))
            ```
            States are (start in a, start in b, length): O(n³) of them with O(n) splits, O(n⁴) overall; the letter-count check prunes most branches.

            ### Base cases decide everything
            - Empty string vs empty pattern: True. Empty pattern vs non-empty string: False.
            - Empty string vs `a*` (regex) or `*` (wildcard): True, so fill row 0 properly.
            - A regex pattern never starts with `*`; say that you assume valid input.
            - Distinct subsequences: column 0 is all 1s, row 0 (beyond column 0) is 0s.

            Use it when: two strings must be aligned character by character with special rules, and greedy matching fails on some example.
        """),
        interview=[
            card("Explain the `*` case in regex matching.",
                 "`x*` can match zero copies, so check `dp[i][j-2]` (skip `x*`), or, if x matches `s[i-1]`, match one copy and stay on the same pattern column: `dp[i-1][j]`. Staying on column j allows any number of further copies.",
                 twists=["Why does the star case look at `dp[i-1][j]` and not `dp[i-1][j-2]`?", "What should `dp[0][j]` be for the pattern 'a*b*c'?"]),
            card("How is wildcard `*` different from regex `*`?",
                 "Wildcard `*` is a standalone token matching any sequence; regex `*` repeats the previous element. So wildcard uses `dp[i][j-1] or dp[i-1][j]` while regex uses `dp[i][j-2]` and checks the previous pattern character.",
                 twists=["Does 'a*' mean the same in both? Give a string where they differ."], trap=True),
            card("Count distinct subsequences of s equal to t.",
                 "`dp[i][j] = dp[i-1][j] + (s[i-1] == t[j-1]) · dp[i-1][j-1]`, with an empty t counted once. O(mn) time; one row if j goes downward. Watch overflow in C++ and Java.",
                 twists=["What breaks if the rolling row is updated with j going upward?"]),
            card("Shortest common supersequence of two strings?",
                 "Its length is m + n − LCS. To build it, walk back through the LCS table, writing matched characters once and unmatched ones from whichever string you step away from, then add any leftover prefix.",
                 twists=["How is SCS related to the edit distance with only insertions and deletions?"]),
        ],
        checks=[
            predict("""
                def regex(s, p):
                    m, n = len(s), len(p)
                    dp = [[False] * (n + 1) for _ in range(m + 1)]
                    dp[0][0] = True
                    for j in range(2, n + 1):
                        if p[j - 1] == "*":
                            dp[0][j] = dp[0][j - 2]
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if p[j - 1] == "*":
                                dp[i][j] = dp[i][j - 2] or (p[j - 2] in (s[i - 1], ".") and dp[i - 1][j])
                            else:
                                dp[i][j] = dp[i - 1][j - 1] and p[j - 1] in (s[i - 1], ".")
                    return dp[m][n]
                print(regex("chaiii", "chai*"), regex("ab", ".*c"), regex("", "a*b*"), regex("aaa", "a*a"))
                """, ["True False True True", "True True True True", "True False False True", "False False True True"], 0,
                    "i* eats the extra i's; nothing makes the final 'c'; an empty string matches a*b*; a* takes two a's and the last a matches."),
            predict("""
                def wild(s, p):
                    m, n = len(s), len(p)
                    dp = [[False] * (n + 1) for _ in range(m + 1)]
                    dp[0][0] = True
                    for j in range(1, n + 1):
                        if p[j - 1] == "*":
                            dp[0][j] = dp[0][j - 1]
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if p[j - 1] == "*":
                                dp[i][j] = dp[i][j - 1] or dp[i - 1][j]
                            else:
                                dp[i][j] = dp[i - 1][j - 1] and p[j - 1] in (s[i - 1], "?")
                    return dp[m][n]
                print(wild("upi-ref-42", "upi*42"), wild("abc", "a?"), wild("", "*"), wild("abc", "**c"))
                """, ["True False True True", "True True True True", "True False False True", "False False True True"], 0,
                    "The star swallows '-ref-'; 'a?' covers only two characters; '*' matches empty; two stars still match 'ab'."),
            predict("""
                def distinct(s, t):
                    dp = [1] + [0] * len(t)
                    for ch in s:
                        for j in range(len(t), 0, -1):
                            if t[j - 1] == ch:
                                dp[j] += dp[j - 1]
                    return dp[-1]
                print(distinct("bananas", "ban"), distinct("aaaa", "aa"))
                """, ["3 6", "1 6", "3 4", "2 3"], 0,
                    "The b, then the first a with either later n, or the second a with the last n: 3 ways. 'aa' in 'aaaa' is C(4, 2) = 6."),
            predict("""
                from functools import cache
                @cache
                def scramble(a, b):
                    if a == b:
                        return True
                    if sorted(a) != sorted(b):
                        return False
                    n = len(a)
                    return any((scramble(a[:k], b[:k]) and scramble(a[k:], b[k:])) or
                               (scramble(a[:k], b[n - k:]) and scramble(a[k:], b[:n - k]))
                               for k in range(1, n))
                print(scramble("delhi", "edlhi"), scramble("abcd", "bdac"))
                """, ["True False", "True True", "False False", "False True"], 0,
                    "Split 'de|lhi' and swap the 'd' and 'e' inside the left part. 'bdac' can't be reached by any split-and-swap tree."),
            predict("""
                auto match = [](const string& s, const string& p) {
                    int m = s.size(), n = p.size();
                    vector<vector<char>> dp(m + 1, vector<char>(n + 1, 0));
                    dp[0][0] = 1;
                    for (int j = 2; j <= n; j++) if (p[j - 1] == '*') dp[0][j] = dp[0][j - 2];
                    for (int i = 1; i <= m; i++)
                        for (int j = 1; j <= n; j++) {
                            if (p[j - 1] == '*')
                                dp[i][j] = dp[i][j - 2] || ((p[j - 2] == s[i - 1] || p[j - 2] == '.') && dp[i - 1][j]);
                            else
                                dp[i][j] = dp[i - 1][j - 1] && (p[j - 1] == s[i - 1] || p[j - 1] == '.');
                        }
                    return (int)dp[m][n];
                };
                cout << match("irctc", "ir.*c") << match("irctc", "i*rctc") << match("irctc", "irc") << "\\n";
                """, ["110", "111", "100", "010"], 0,
                    "'.*' covers 'ct'; 'i*' takes the one i; 'irc' doesn't cover the whole string.", lang="cpp"),
            predict("""
                String s = "abac", t = "cab";
                int m = s.length(), n = t.length();
                int[][] dp = new int[m + 1][n + 1];
                for (int i = 1; i <= m; i++)
                    for (int j = 1; j <= n; j++)
                        dp[i][j] = s.charAt(i - 1) == t.charAt(j - 1) ? dp[i - 1][j - 1] + 1 : Math.max(dp[i - 1][j], dp[i][j - 1]);
                System.out.println(m + n - dp[m][n]);
                """, ["5", "4", "7", "3"], 0,
                    "LCS('abac', 'cab') is 2 ('ab'), so the shortest supersequence has 4 + 3 − 2 = 5 characters, e.g. 'cabac'.", lang="java"),
            concept("In regex matching, why does the zero-copies case look at `dp[i][j - 2]`?",
                    ["`*` and the character before it form one unit that is skipped together", "Patterns are stored two characters apart",
                     "It's an off-by-one that happens to work", "To skip two characters of s"], 0,
                    "'x*' with zero copies matches nothing, so drop both pattern characters."),
            review("An AI wrote wildcard matching. It says ('', '*') is False. What's missing?", """
                def wild(s, p):
                    m, n = len(s), len(p)
                    dp = [[False] * (n + 1) for _ in range(m + 1)]
                    dp[0][0] = True
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if p[j - 1] == "*":
                                dp[i][j] = dp[i][j - 1] or dp[i - 1][j]
                            else:
                                dp[i][j] = dp[i - 1][j - 1] and p[j - 1] in (s[i - 1], "?")
                    return dp[m][n]
                """, ["Row 0: dp[0][j] must be True while the pattern so far is all stars", "Line 8 should use dp[i - 1][j - 1]",
                      "Line 10 should allow '*' as well", "Nothing is wrong"], 0,
                     "The loops start at i = 1, so row 0 stays False after column 0. 'abc' against '*abc' fails for the same reason."),
            review("An AI wrote distinct subsequences with one row. On ('aa', 'aa') it returns 2 instead of 1. Why?", """
                def distinct(s, t):
                    dp = [1] + [0] * len(t)
                    for ch in s:
                        for j in range(1, len(t) + 1):
                            if t[j - 1] == ch:
                                dp[j] += dp[j - 1]
                    return dp[-1]
                """, ["Line 4: j must go downward, or dp[j - 1] already includes this character", "Line 2: dp[0] should be 0",
                      "Line 6: should multiply", "Nothing is wrong"], 0,
                     "Going upward, the first 'a' of s matches both t[0] and t[1] in the same pass. Same lesson as 0/1 knapsack."),
            scenario("Distinct subsequences on 1000-character strings in Java overflows `int`. What do you do?",
                     ["Use long or reduce mod 10⁹ + 7 as the problem states", "Switch to recursion", "Use float", "Sort the strings"], 0,
                     "Counts can be astronomically large. Ask whether the answer is guaranteed to fit, and use 64-bit or the modulus."),
            fill("Fill in the wildcard `*` case so it prints `True False`.", """
                def wild(s, p):
                    m, n = len(s), len(p)
                    dp = [[False] * (n + 1) for _ in range(m + 1)]
                    dp[0][0] = True
                    for j in range(1, n + 1):
                        if p[j - 1] == "*":
                            dp[0][j] = dp[0][j - 1]
                    for i in range(1, m + 1):
                        for j in range(1, n + 1):
                            if p[j - 1] == "*":
                                dp[i][j] = ____
                            else:
                                dp[i][j] = dp[i - 1][j - 1] and p[j - 1] in (s[i - 1], "?")
                    return dp[m][n]
                print(wild("pnr-8812", "pnr*2"), wild("pnr-8812", "pnr*9"))
                """, ["dp[i][j - 1] or dp[i - 1][j]", "dp[i - 1][j - 1]", "dp[i][j - 1]", "dp[i - 1][j]"], 0,
                 "The star matches nothing (left) or eats one more character and stays (up).", expect="True False"),
            order("Put the lines in order: shortest common supersequence length, printing 5.", [
                "a, b = 'chai', 'chat'",
                "dp = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]",
                "for i in range(1, len(a) + 1):",
                "    for j in range(1, len(b) + 1):",
                "        dp[i][j] = dp[i - 1][j - 1] + 1 if a[i - 1] == b[j - 1] else max(dp[i - 1][j], dp[i][j - 1])",
                "print(len(a) + len(b) - dp[-1][-1])",
            ], "LCS is 'cha' (3), so 4 + 4 − 3 = 5: 'chati'.", expect="5"),
        ],
        hook=hook(
            "Matching a railway PNR against a search pattern is two people reading in step: one reads the ticket, one reads the pattern. A star lets the pattern reader wait while the ticket reader skips ahead, and the table remembers every place they could both be.",
            "Pad with empty prefixes, fill row 0 for stars, and decide what each special symbol may eat.",
        ),
    ),
    topic(
        "algo-dp-games", "Game DP and minimax", "mastery", 2, 7, 32,
        covers=[
            "Predict the winner (pick from either end)",
            "Stone game variants",
            "Minimax with memoisation (negamax score difference)",
            "Winning and losing positions",
            "Nim and Grundy numbers preview",
            "Proving optimal play",
        ],
        brief=md("""
            - Two players, both playing **optimally**, take turns. The state is the position; whose turn it is usually doesn't need storing if you store the **score difference for the player to move**.
            - **Pick from either end:** `dp[i][j] = max(a[i] - dp[i+1][j], a[j] - dp[i][j-1])`. First player wins if `dp[0][n-1] ≥ 0`.
            - **Win/lose positions:** a position is winning if **some** move reaches a losing one; losing if **every** move reaches a winning one. Terminal "can't move" is losing.
            - Tabulate small cases and look for a pattern: take 1-3 stones loses exactly when `n % 4 == 0`.
            - **Nim:** first player wins iff the XOR of pile sizes is non-zero. **Grundy number** = mex of the Grundy numbers you can move to; independent games combine by XOR.
            - **Trap:** greedy "take the bigger end" isn't optimal play. The opponent's best reply matters.
        """),
        deep=md("""
            ### Score difference (negamax)
            Players alternately take a number from either end of a row; each wants the larger total. Storing "my score" and "your score" per state doubles the work. Instead store `dp[i][j]` = the best **lead** the player to move can get over the other from `a[i..j]`. Taking `a[i]` gives `a[i]` now, then the opponent leads by `dp[i+1][j]`:

            ```python
            def lead(a):
                n = len(a)
                dp = [[0] * n for _ in range(n)]
                for i in range(n):
                    dp[i][i] = a[i]
                for length in range(2, n + 1):
                    for i in range(n - length + 1):
                        j = i + length - 1
                        dp[i][j] = max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1])
                return dp[0][n - 1]
            ```

            ```cpp
            int lead(const std::vector<int>& a) {
                int n = a.size();
                std::vector<std::vector<int>> dp(n, std::vector<int>(n, 0));
                for (int i = 0; i < n; i++) dp[i][i] = a[i];
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = std::max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1]);
                    }
                return dp[0][n - 1];
            }
            ```

            ```java
            int lead(int[] a) {
                int n = a.length;
                int[][] dp = new int[n][n];
                for (int i = 0; i < n; i++) dp[i][i] = a[i];
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = Math.max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1]);
                    }
                return dp[0][n - 1];
            }
            ```
            The minus sign is the whole minimax idea: my best is the max over moves of (gain − opponent's best). Interval DP, O(n²). On `[2, 8, 3, 1]` the first player leads by 4 with best play, but a greedy "take the bigger end" player loses 5 to 9: taking 2 opens the 8.

            ### Stone game variants
            - **Even number of piles, odd total:** the first player always wins. Colour piles alternately; the first player can take all even-indexed or all odd-indexed piles (whichever sum is larger), because each of their moves can force the opponent onto the other colour. A strategy argument, no DP needed, though the DP confirms it.
            - **Take 1..M piles from the front, M grows** (and similar): the state gains a parameter: `(index, M)`, and suffix sums give "everything left" quickly: my best = suffix total − opponent's best.
            - **Remove a stone and score the rest's sum:** again a lead DP over ranges with prefix sums for the totals.

            ### Winning and losing positions
            For games with no scores, only "can the player to move force a win?":

            ```python
            win = [False] * 16                   # 0 stones: player to move has lost
            for n in range(1, 16):
                win[n] = any(n >= m and not win[n - m] for m in (1, 3, 4))
            print([n for n in range(16) if not win[n]])   # [0, 2, 7, 9, 14]
            ```
            With moves {1, 3, 4} the losing positions repeat with period 7 (n % 7 is 0 or 2). For huge n (10¹⁸), tabulate small n, spot the period, and **prove** it by checking that every losing position only reaches winning ones and every winning one reaches a losing one.

            ### Nim and Grundy numbers
            Nim: several piles, take any positive number from one pile, last to move wins. The first player wins exactly when `p₁ ⊕ p₂ ⊕ ... ≠ 0`: from non-zero XOR there's always a move to zero, and from zero every move makes it non-zero.

            The **Sprague–Grundy theorem** generalises this: every impartial game position has a Grundy number, `g(x) = mex{g(y) : y reachable from x}` (mex = smallest non-negative integer not in the set). A position is losing iff g = 0, and the Grundy number of several independent games played together is the XOR of theirs. For "take 1 or 2", g(n) = n % 3. The competitive-programming track goes further.

            ### Proving optimal play
            Interviewers at quant firms often ask "who wins and why?" rather than for code. Tools:

            - **Induction** on the win/lose table.
            - **Pairing / mirroring:** answer each move with a symmetric one (the second player copies on the opposite pile, or the first player takes the centre and mirrors).
            - **Strategy stealing:** if the second player had a winning strategy, the first could make a harmless move and adopt it, a contradiction (used for Chomp and Hex).
            - **Brute force small cases** with the DP to test a conjecture before you prove it.

            Use it when: two players alternate with full information, both play optimally, and you're asked who wins or by how much.
        """),
        interview=[
            card("Why store the score difference instead of both players' scores?",
                 "Both players face the same kind of decision, so one number, the lead for whoever is to move, captures the state. The recurrence `max(a[i] - dp[i+1][j], a[j] - dp[i][j-1])` is minimax in a single line.",
                 twists=["How do you recover each player's actual total from the lead?"]),
            card("Pick from either end: does the first player always win with an even number of piles?",
                 "They never lose: colour the piles alternately and the first player can always take every pile of the richer colour, since after each of their moves both ends have the other colour. So the first player gets at least half; with an odd total, strictly more.",
                 twists=["Does the argument work for an odd number of piles?"], trap=True),
            card("Define winning and losing positions.",
                 "A position with no moves is losing (under normal play). A position is winning if some move reaches a losing position, and losing if every move reaches a winning position.",
                 twists=["Moves are 'take 2, 5 or 7 stones'. How would you find the pattern for n = 10¹²?"]),
            card("When does the first player win at Nim, and why?",
                 "When the XOR of the pile sizes is non-zero. From non-zero XOR you can always move to XOR zero (reduce the pile whose top bit matches), and from zero every move makes it non-zero, so the player facing zero eventually faces the empty position.",
                 twists=["What is the Grundy number of a single Nim pile of size k?"]),
            card("Greedy 'always take the bigger end' – why does it lose?",
                 "It ignores what the move exposes. On `[2, 8, 3, 1]` taking the 2 hands the opponent the 8; optimal play takes the 1 first and still leads by 4.",
                 twists=["Construct a 4-number row where greedy and optimal agree."]),
        ],
        checks=[
            predict("""
                def lead(a):
                    n = len(a)
                    dp = [[0] * n for _ in range(n)]
                    for i in range(n):
                        dp[i][i] = a[i]
                    for length in range(2, n + 1):
                        for i in range(n - length + 1):
                            j = i + length - 1
                            dp[i][j] = max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1])
                    return dp[0][n - 1]
                print(lead([3, 9, 1, 2]), lead([2, 8, 3, 1]), lead([4, 7, 2, 6, 5]))
                """, ["7 4 -2", "7 4 2", "5 4 -2", "7 -4 -2"], 0,
                    "A negative lead means the first player loses: with five numbers the second player can come out ahead."),
            predict("""
                win = [False] * 16
                for n in range(1, 16):
                    win[n] = any(n >= m and not win[n - m] for m in (1, 3, 4))
                print([n for n in range(16) if not win[n]])
                """, ["[0, 2, 7, 9, 14]", "[0, 4, 8, 12]", "[0, 2, 7, 9, 14, 15]", "[2, 7, 9, 14]"], 0,
                    "Losing positions are those where every move lands on a winning one. With {1, 3, 4} they repeat every 7."),
            predict("""
                from functools import reduce
                from operator import xor
                for piles in ([3, 4, 5], [1, 2, 3]):
                    print(reduce(xor, piles) != 0, end=" ")
                print()
                """, ["True False", "False True", "True True", "False False"], 0,
                    "3 ⊕ 4 ⊕ 5 = 2, a first-player win. 1 ⊕ 2 ⊕ 3 = 0, so the player to move loses."),
            predict("""
                g = [0] * 7
                for n in range(1, 7):
                    reach = {g[n - m] for m in (1, 2) if n >= m}
                    mex = 0
                    while mex in reach:
                        mex += 1
                    g[n] = mex
                print(g)
                """, ["[0, 1, 2, 0, 1, 2, 0]", "[0, 1, 0, 1, 0, 1, 0]", "[0, 1, 2, 3, 4, 5, 6]", "[1, 2, 0, 1, 2, 0, 1]"], 0,
                    "For 'take 1 or 2' the Grundy number is n % 3. Zeros are the losing positions."),
            predict("""
                vector<int> a{6, 1, 5, 3};
                int n = a.size();
                vector<vector<int>> dp(n, vector<int>(n, 0));
                for (int i = 0; i < n; i++) dp[i][i] = a[i];
                for (int len = 2; len <= n; len++)
                    for (int i = 0; i + len - 1 < n; i++) {
                        int j = i + len - 1;
                        dp[i][j] = max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1]);
                    }
                int total = 6 + 1 + 5 + 3;
                cout << dp[0][n - 1] << " " << (total + dp[0][n - 1]) / 2 << "\\n";
                """, ["7 11", "7 8", "3 9", "-7 4"], 0,
                    "The lead is 7, and first + second = 15, so the first player scores (15 + 7) / 2 = 11.", lang="cpp"),
            predict("""
                StringBuilder sb = new StringBuilder();
                boolean[] win = new boolean[13];
                for (int n = 1; n <= 12; n++)
                    for (int m = 1; m <= 3; m++)
                        if (n >= m && !win[n - m]) win[n] = true;
                for (int n = 0; n <= 12; n++) if (!win[n]) sb.append(n).append(' ');
                System.out.println(sb.toString().trim());
                """, ["0 4 8 12", "0 3 6 9 12", "4 8 12", "0 2 4 6 8 10 12"], 0,
                    "Taking 1-3 stones: multiples of 4 are losing, because whatever you take, the opponent takes the rest of 4.", lang="java"),
            concept("Three independent games have Grundy numbers 2, 5 and 7. Played together, who wins?",
                    ["The player to move wins, since 2 ⊕ 5 ⊕ 7 ≠ 0",
                     "The player to move loses, since 2 ⊕ 5 ⊕ 7 = 0", "The player to move wins, since 2 + 5 + 7 is even", "It depends on who moved last"], 1,
                    "2 ⊕ 5 = 7, and 7 ⊕ 7 = 0. A total Grundy number of 0 is a losing position."),
            review("An AI wrote 'first player wins the pick-from-ends game?' On [2, 8, 3, 1] it says False. What's wrong?", """
                def first_wins(a):
                    a, me, you, turn = list(a), 0, 0, 0
                    while a:
                        x = a.pop(0) if a[0] >= a[-1] else a.pop()
                        if turn == 0:
                            me += x
                        else:
                            you += x
                        turn ^= 1
                    return me >= you
                """, ["Line 4: greedy 'take the bigger end' isn't optimal play; it must consider the reply (interval DP)",
                      "Line 9: should be `me > you`", "Line 4: pop(0) is O(n), the only problem", "Nothing is wrong"], 0,
                     "Greedy gives 5 vs 9, but optimal play takes 1 first and leads by 4."),
            review("An AI wrote the winning-position table. It marks every position as losing. What's wrong?", """
                win = [False] * 20
                for n in range(1, 20):
                    win[n] = any(n >= m and win[n - m] for m in (1, 3, 4))
                """, ["Line 3: a move wins if it reaches a LOSING position: `not win[n - m]`",
                      "Line 1: win[0] should be True", "Line 3: should use all() instead of any()", "Nothing is wrong"], 0,
                     "As written, a move only counts if it reaches a winning position. Position 0 is losing, so nothing ever becomes winning. Add the `not`."),
            scenario("A quant interviewer: 'n stones, take 1, 2 or 3; last stone wins; n = 10¹⁸. Who wins?' What do you do?",
                     ["Tabulate n = 0..12, spot that multiples of 4 lose, then prove it with the 'take 4 − x' reply",
                      "Run the DP to 10¹⁸", "Say the first player always wins", "Use Nim XOR on n"], 0,
                     "Small table, pattern, proof. The mirror reply keeps the count at a multiple of 4 for the opponent."),
            fill("Fill in the negamax transition so it prints 4.", """
                a = [2, 8, 3, 1]
                n = len(a)
                dp = [[0] * n for _ in range(n)]
                for i in range(n):
                    dp[i][i] = a[i]
                for length in range(2, n + 1):
                    for i in range(n - length + 1):
                        j = i + length - 1
                        dp[i][j] = ____
                print(dp[0][n - 1])
                """, ["max(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1])", "max(a[i] + dp[i + 1][j], a[j] + dp[i][j - 1])",
                      "min(a[i] - dp[i + 1][j], a[j] - dp[i][j - 1])", "max(a[i], a[j])"], 0,
                 "Gain now minus the opponent's best lead afterwards, maximised over the two ends.", expect="4"),
            order("Put the lines in order: Grundy numbers for 'take 1, 3 or 4', printing the losing positions below 10.", [
                "g = [0] * 10",
                "for n in range(1, 10):",
                "    reach = {g[n - m] for m in (1, 3, 4) if n >= m}",
                "    g[n] = min(set(range(5)) - reach)",
                "print([n for n in range(10) if g[n] == 0])",
            ], "mex is the smallest value not reachable; positions with Grundy 0 are losing.", expect="[0, 2, 7, 9]"),
        ],
        hook=hook(
            "Two kids splitting a row of laddoos, taking from either end. The clever one doesn't grab the biggest laddoo in reach; they ask what it leaves the other kid, and assume the other kid is just as clever.",
            "My best = max over moves of (what I get − the opponent's best from there).",
        ),
    ),
    topic(
        "algo-dp-optimise", "Optimising DP: space, monotonic queues and binary search", "mastery", 2, 7, 35,
        covers=[
            "Rolling arrays",
            "Monotonic deque for sliding-window DP",
            "Binary search inside DP (weighted interval scheduling)",
            "Prefix sums inside DP transitions",
            "Bitset speed-ups",
            "Recognising when an O(n²) DP needs O(n log n)",
        ],
        brief=md("""
            - First write the plain DP. Then ask what each transition scans, and replace the scan with a data structure.
            - **Rolling arrays:** keep only the rows you read: two rows, or index `i & 1`.
            - **Window max/min** (`dp[i] = a[i] + max(dp[i-k..i-1])`): a **monotonic deque** gives each step in amortised O(1).
            - **Window sum** (`dp[i] = Σ dp[i-k..i-1]`): keep a running sum; add the new cell, subtract the one leaving.
            - **Last compatible item** in sorted order: **binary search**, as in weighted interval scheduling and LIS.
            - **Boolean subset DP:** a bitset processes 64 sums per machine word.
            - n ≈ 10⁵ with a transition over all j < i means O(n²) is too slow; look for a window, a monotone order, or a value range (Fenwick/segment tree).
            - **Trap:** forgetting to drop out-of-window indices from the deque's front.
        """),
        deep=md("""
            ### Rolling arrays
            If row i reads only row i − 1, two rows are enough. With `cur, prev = prev, cur` (or `dp[i & 1]`), LCS, edit distance and grid DPs drop from O(mn) to O(n) memory. You lose the ability to reconstruct the answer, so roll only when you need the value.

            ### Monotonic deque: sliding-window max
            "Hop along a line of cells, at most k cells per hop, collecting `a[i]`; maximise the total." The plain DP is `dp[i] = a[i] + max(dp[i-k..i-1])`: O(nk), too slow for n = k = 10⁵. The window of candidates slides right, so keep a deque of indices whose dp values are **decreasing**: the front is the window's maximum.

            ```python
            from collections import deque
            def best_hops(a, k):
                dp = [0] * len(a)
                dp[0] = a[0]
                dq = deque([0])
                for i in range(1, len(a)):
                    while dq[0] < i - k:            # left the window
                        dq.popleft()
                    dp[i] = a[i] + dp[dq[0]]
                    while dq and dp[dq[-1]] <= dp[i]:   # never useful again
                        dq.pop()
                    dq.append(i)
                return dp[-1]
            ```

            ```cpp
            long long bestHops(const std::vector<int>& a, int k) {
                int n = a.size();
                std::vector<long long> dp(n);
                std::deque<int> dq{0};
                dp[0] = a[0];
                for (int i = 1; i < n; i++) {
                    while (dq.front() < i - k) dq.pop_front();
                    dp[i] = a[i] + dp[dq.front()];
                    while (!dq.empty() && dp[dq.back()] <= dp[i]) dq.pop_back();
                    dq.push_back(i);
                }
                return dp[n - 1];
            }
            ```

            ```java
            long bestHops(int[] a, int k) {
                int n = a.length;
                long[] dp = new long[n];
                Deque<Integer> dq = new ArrayDeque<>();
                dp[0] = a[0];
                dq.add(0);
                for (int i = 1; i < n; i++) {
                    while (dq.peekFirst() < i - k) dq.pollFirst();
                    dp[i] = a[i] + dp[dq.peekFirst()];
                    while (!dq.isEmpty() && dp[dq.peekLast()] <= dp[i]) dq.pollLast();
                    dq.addLast(i);
                }
                return dp[n - 1];
            }
            ```
            Each index enters and leaves once: O(n). An index behind a newer, better one can never be the maximum again, which is why popping from the back is safe. The same trick gives bounded knapsack in O(nW) and "max sum of a subsequence with gaps ≤ k".

            ### Window sums
            "Ways to climb n steps taking 1..k at a time" is `dp[i] = dp[i-1] + ... + dp[i-k]`. Keep a running `window`: after computing `dp[i]`, add it and subtract `dp[i-k]` once it leaves. O(n) instead of O(nk). Dice with 1000 faces, or "number of arrays with sum s and each element ≤ k", use the same move. With a modulus, subtract carefully (add MOD in C++/Java).

            ### Binary search inside DP
            **Weighted interval scheduling:** jobs with (start, end, profit), no two overlapping, maximise profit. Sort by end. For job i, `p(i)` = number of jobs that end by its start, found with `bisect_right(ends, start)`. Then `dp[i] = max(dp[i-1], profit_i + dp[p(i)])`. O(n log n) instead of O(n²). LIS's tails array is the same idea: the DP values are monotone along some order, so binary search finds the transition.

            ### Prefix sums and range structures
            When the transition is `min` or `max` over j with `a[j] < a[i]` (not a window of positions but a range of **values**), compress the values and keep a **Fenwick tree or segment tree** indexed by value: query the range, then insert `dp[i]`. O(n log n). Counting LIS in O(n log n) works this way.

            ### Bitsets
            Boolean DPs over sums (subset sum, partition) do `can |= can << x`. `std::bitset<N>` or a Python int does 64 bits per word, so n = 1000 items with sums to 10⁵ is about 1.6·10⁶ word operations.

            ### Recognising the need
            | transition scans | replace with |
            |---|---|
            | last k cells, max/min | monotonic deque |
            | last k cells, sum | running window sum |
            | all earlier items in a sorted order, monotone | binary search |
            | values in a range | Fenwick / segment tree |
            | sums as booleans | bitset |
            | lines `m·x + b` | convex hull trick (advanced) |

            Read the constraints: n = 10⁵ and an O(n²) transition is 10¹⁰. Names to know for harder rounds: **convex hull trick**, **divide-and-conquer optimisation**, **Knuth's optimisation**.

            Use it when: the plain DP is correct but each cell scans too many earlier cells.
        """),
        interview=[
            card("How does a monotonic deque speed up `dp[i] = a[i] + max(dp[i-k..i-1])`?",
                 "Keep indices with decreasing dp values. Drop indices that left the window from the front; drop indices whose dp is ≤ the new one from the back, since they can never be the maximum again. The front is the window max. Each index is pushed and popped once: O(n).",
                 twists=["Why is popping from the back safe?", "Which line changes for a window minimum?"]),
            card("Weighted interval scheduling: approach and complexity?",
                 "Sort jobs by end time. `dp[i] = max(dp[i-1], profit_i + dp[p(i)])` where `p(i)` counts jobs ending by job i's start, found by binary search. O(n log n).",
                 twists=["Jobs that end at time t: can the next one start at t? Which bisect handles it?"]),
            card("When can you roll a DP table, and what do you lose?",
                 "When each row reads only the previous row (or a fixed number of rows). You lose the full table, so you can't walk back to reconstruct the answer, unless you use something like Hirschberg's divide and conquer.",
                 twists=["Edit distance with two rows: which cell needs a saved temporary?"]),
            card("Your DP is O(n²) with n = 2·10⁵. How do you look for a faster version?",
                 "Look at what each transition scans: a fixed window (deque or running sum), a sorted, monotone set (binary search), or a value range (Fenwick/segment tree over compressed values). Also check whether a greedy or a known O(n log n) structure exists.",
                 twists=["`dp[i] = min(dp[j] + (x[i] − x[j])²)`: which technique does this shape suggest?"]),
        ],
        checks=[
            predict("""
                from collections import deque
                def best_hops(a, k):
                    dp = [0] * len(a)
                    dp[0] = a[0]
                    dq = deque([0])
                    for i in range(1, len(a)):
                        while dq[0] < i - k:
                            dq.popleft()
                        dp[i] = a[i] + dp[dq[0]]
                        while dq and dp[dq[-1]] <= dp[i]:
                            dq.pop()
                        dq.append(i)
                    return dp[-1]
                a = [2, -5, -1, 3, -4, -2, 6]
                print(best_hops(a, 2), best_hops(a, 3))
                """, ["8 11", "8 8", "11 11", "6 11"], 0,
                    "k = 2: 2, −1, 3, −2, 6. k = 3: 2, 3, 6 by hopping three cells at a time."),
            predict("""
                from bisect import bisect_right
                jobs = [(1, 4, 5), (3, 5, 1), (0, 6, 8), (4, 7, 4), (5, 9, 6), (7, 10, 3)]
                jobs.sort(key=lambda j: j[1])
                ends = [e for _, e, _ in jobs]
                dp = [0] * (len(jobs) + 1)
                for i, (s, e, w) in enumerate(jobs, 1):
                    p = bisect_right(ends, s, 0, i - 1)
                    dp[i] = max(dp[i - 1], w + dp[p])
                print(dp[-1])
                """, ["12", "11", "14", "9"], 0,
                    "(1, 4) + (4, 7) + (7, 10) earns 5 + 4 + 3. A job may start exactly when the previous one ends."),
            predict("""
                def climb(n, k):
                    dp = [1] + [0] * n
                    window = 1
                    for i in range(1, n + 1):
                        dp[i] = window
                        window += dp[i]
                        if i - k >= 0:
                            window -= dp[i - k]
                    return dp[n]
                print(climb(6, 3), climb(10, 2), climb(5, 10))
                """, ["24 89 16", "24 55 16", "13 89 16", "24 89 32"], 0,
                    "Steps 1-3: 24 ways to 6. Steps 1-2 is Fibonacci: 89. With k ≥ n every composition counts: 2⁴ = 16."),
            predict("""
                a, b = "ladoo", "lado"
                prev = list(range(len(b) + 1))
                for i in range(1, len(a) + 1):
                    cur = [i] + [0] * len(b)
                    for j in range(1, len(b) + 1):
                        if a[i - 1] == b[j - 1]:
                            cur[j] = prev[j - 1]
                        else:
                            cur[j] = 1 + min(prev[j], cur[j - 1], prev[j - 1])
                    prev = cur
                print(prev[-1])
                """, ["1", "0", "2", "4"], 0,
                    "Edit distance with two rows: deleting one 'o' turns 'ladoo' into 'lado'."),
            predict("""
                bitset<100001> can;
                can[0] = 1;
                vector<int> nums;
                for (int i = 1; i <= 100; i++) nums.push_back(i * 7);
                for (int x : nums) can |= can << x;
                cout << can.count() << " " << can[35350] << " " << can[35351] << "\\n";
                """, ["5051 1 0", "5050 1 0", "5051 0 0", "101 1 0"], 0,
                    "Every multiple of 7 from 0 to 7 · 5050 = 35350 is reachable (5051 values); nothing else is. 100 shift-ors do all the work.", lang="cpp"),
            predict("""
                int[] a = {4, -9, 1, -3, -2, 5};
                int k = 2, n = a.length;
                long[] dp = new long[n];
                Deque<Integer> dq = new ArrayDeque<>();
                dp[0] = a[0];
                dq.add(0);
                for (int i = 1; i < n; i++) {
                    while (dq.peekFirst() < i - k) dq.pollFirst();
                    dp[i] = a[i] + dp[dq.peekFirst()];
                    while (!dq.isEmpty() && dp[dq.peekLast()] <= dp[i]) dq.pollLast();
                    dq.addLast(i);
                }
                System.out.println(dp[n - 1]);
                """, ["8", "6", "10", "-4"], 0,
                    "Best route with hops of at most 2: 4 → 1 → −2 → 5 = 8. Stepping on −9 or −3 never pays.", lang="java"),
            concept("Which transition shape does a monotonic deque speed up?",
                    ["max or min over a window of the last k positions", "sum over all earlier positions", "max over values smaller than a[i]",
                     "any transition at all"], 0,
                    "The deque needs candidates that enter on the right and expire on the left in order. Value-range queries need a Fenwick or segment tree."),
            review("An AI optimised the hop DP with a deque. On a = [5, -100, -100, 1] with k = 2 it returns 6. What's wrong?", """
                from collections import deque
                def best_hops(a, k):
                    dp = [a[0]] + [0] * (len(a) - 1)
                    dq = deque([0])
                    for i in range(1, len(a)):
                        dp[i] = a[i] + dp[dq[0]]
                        while dq and dp[dq[-1]] <= dp[i]:
                            dq.pop()
                        dq.append(i)
                    return dp[-1]
                """, ["It never removes indices that are more than k behind, so the last hop jumps 3 cells from index 0",
                      "Line 7 should use `<`", "The deque should hold values, not indices", "Nothing is wrong"], 0,
                     "Add `while dq[0] < i - k: dq.popleft()` before using the front. The true answer is 5 − 100 + 1 = −94."),
            review("An AI wrote 'ways to climb with steps 1..k' using a running sum. The counts are too large. Why?", """
                def climb(n, k):
                    dp = [1] + [0] * n
                    window = 1
                    for i in range(1, n + 1):
                        dp[i] = window
                        window += dp[i]
                    return dp[n]
                """, ["The cell leaving the window, dp[i - k], is never subtracted, so it sums every earlier cell",
                      "Line 3 should start window at 0", "Line 5 should be `dp[i] = window + 1`", "Nothing is wrong"], 0,
                     "Without the subtraction every step size up to i is allowed: it returns 2ⁿ⁻¹ instead of the k-step count."),
            scenario("n = 2·10⁵ and the transition is `dp[i] = 1 + max(dp[j])` over j < i with `h[j] < h[i]` (heights up to 10⁹). What's the plan?",
                     ["Compress heights and use a Fenwick or segment tree for prefix max over values: O(n log n)", "A monotonic deque", "A running sum", "Bitset shifts"], 0,
                     "The candidates are defined by value, not by a position window. Prefix max over compressed values answers each step in O(log n)."),
            fill("Fill in the condition that drops expired indices so it prints 8.", """
                from collections import deque
                a, k = [2, -5, -1, 3, -4, -2, 6], 2
                dp = [a[0]] + [0] * (len(a) - 1)
                dq = deque([0])
                for i in range(1, len(a)):
                    while ____:
                        dq.popleft()
                    dp[i] = a[i] + dp[dq[0]]
                    while dq and dp[dq[-1]] <= dp[i]:
                        dq.pop()
                    dq.append(i)
                print(dp[-1])
                """, ["dq[0] < i - k", "dq[0] <= i - k - 2", "len(dq) > k + 1", "dq[0] < i - 2 * k"], 0,
                 "An index j can reach i only if i − j ≤ k, so drop the front while it's further back than i − k.", expect="8"),
            order("Put the lines in order: weighted interval scheduling with binary search, printing 12.", [
                "from bisect import bisect_right",
                "jobs = sorted([(1, 4, 5), (0, 6, 8), (4, 7, 4), (7, 10, 3)], key=lambda j: j[1])",
                "ends = [e for _, e, _ in jobs]",
                "dp = [0] * (len(jobs) + 1)",
                "for i, (s, e, w) in enumerate(jobs, 1):",
                "    dp[i] = max(dp[i - 1], w + dp[bisect_right(ends, s, 0, i - 1)])",
                "print(dp[-1])",
            ], "Sort by end, then each job either sits out or joins the best schedule of jobs that end by its start.", expect="12"),
        ],
        hook=hook(
            "A queue at a ration shop where anyone shorter than the newcomer behind them gives up and leaves: they'll never be the tallest in view again. The front of the line is always the tallest person still in the window.",
            "Write the plain DP, find what each cell scans, swap the scan for a deque, a running sum, a binary search or a tree.",
        ),
    ),
]

MEDIA = {
    "algo-dp-intro": [
        diagram(
            "Recursion tree vs memo",
            "Plain recursion solves ways(3) and ways(2) again and again. With a cache, each repeat (grey) becomes an instant lookup, so only n + 1 calls do real work.",
            [
                box("w5", "ways(5)", 2, 0, "computed", "accent"),
                box("w4", "ways(4)", 1, 1, "computed", "name"),
                box("w3b", "ways(3)", 3, 1, "cache hit", "muted"),
                box("w3", "ways(3)", 0, 2, "computed", "name"),
                box("w2b", "ways(2)", 2, 2, "cache hit", "muted"),
                box("w2", "ways(2)", 0, 3, "computed", "name"),
                box("w1", "ways(1)", 1, 3, "base case", "object"),
            ],
            [arrow("w5", "w4"), arrow("w5", "w3b", dashed=True), arrow("w4", "w3"), arrow("w4", "w2b", dashed=True),
             arrow("w3", "w2"), arrow("w3", "w1")],
        ),
    ],
    "algo-dp-2d": [
        diagram(
            "Where a cell of the LCS table looks",
            "dp[i][j] reads three neighbours. A match goes diagonally (+1); a mismatch takes the larger of up and left.",
            [
                box("diag", "dp[i-1][j-1]", 0, 0, "both shorter", "object"),
                box("up", "dp[i-1][j]", 1, 0, "drop a[i-1]", "plain"),
                box("left", "dp[i][j-1]", 0, 1, "drop b[j-1]", "plain"),
                box("cell", "dp[i][j]", 1, 1, "match: diag + 1", "accent"),
            ],
            [arrow("diag", "cell", "if equal"), arrow("up", "cell", "max"), arrow("left", "cell", "max")],
        ),
    ],
    "algo-dp-knapsack": [
        diagram(
            "Which way to sweep capacity",
            "Downward, dp[w − wt] is still last item's value, so each item is used once. Upward, it may already include this item, so items repeat.",
            [
                box("item", "next item (wt, val)", 1, 0, None, "name"),
                box("down", "w = W down to wt", 0, 1, "reads old dp[w − wt]", "accent"),
                box("up", "w = wt up to W", 2, 1, "reads new dp[w − wt]", "object"),
                box("zo", "0/1 knapsack", 0, 2, "each item once", "plain"),
                box("ub", "unbounded knapsack", 2, 2, "item may repeat", "plain"),
            ],
            [arrow("item", "down"), arrow("item", "up"), arrow("down", "zo"), arrow("up", "ub")],
        ),
    ],
    "algo-dp-intervals": [
        diagram(
            "Interval DP: try every split",
            "The whole range is the best join of a left range and a right range. Shorter ranges are filled first, so both halves are ready.",
            [
                box("whole", "dp[i][j]", 1, 0, "best over every k", "accent"),
                box("left", "dp[i][k]", 0, 1, "left part", "name"),
                box("right", "dp[k+1][j]", 2, 1, "right part", "name"),
                box("join", "join cost(i, k, j)", 1, 2, "e.g. p[i]·p[k+1]·p[j+1]", "object"),
            ],
            [arrow("left", "whole"), arrow("right", "whole"), arrow("join", "whole")],
        ),
    ],
    "algo-dp-stocks": [
        diagram(
            "Stock trading with cooldown",
            "Three states, each holding the best cash so far. You can only buy from rest; a sale forces one day in sold before rest.",
            [
                box("rest", "rest", 0, 0, "free, may buy", "name"),
                box("hold", "hold", 2, 0, "own one share", "accent"),
                box("sold", "sold", 1, 1, "sold today", "object"),
            ],
            [arrow("rest", "hold", "buy: − price"), arrow("hold", "sold", "sell: + price"), arrow("sold", "rest", "next day")],
        ),
    ],
    "algo-dp-optimise": [
        diagram(
            "Monotonic deque for a window max",
            "Indices in the deque have decreasing dp values. Expired ones leave from the front; ones beaten by the newcomer leave from the back.",
            [
                box("front", "front", 0, 0, "window max", "accent"),
                box("mid", "middle", 1, 0, "smaller dp", "plain"),
                box("back", "back", 2, 0, "smallest dp", "plain"),
                box("new", "new index i", 3, 0, "pops smaller from back", "name"),
                box("old", "expired j < i − k", 0, 1, "popped from front", "muted"),
            ],
            [arrow("front", "mid"), arrow("mid", "back"), arrow("new", "back", "push", dashed=True), arrow("front", "old", "drop", dashed=True)],
        ),
    ],
}

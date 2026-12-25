"""Contest DP and friends: digit DP, bitmask DP, LIS counting, tree DP, value knapsack, games, tilings, meet in the middle."""
from __future__ import annotations

import random
import textwrap

from plib import code, md, problem

JAVA_IO = textwrap.indent(
    """
static StreamTokenizer in = new StreamTokenizer(new BufferedReader(new InputStreamReader(System.in)));

static int ni() throws IOException {
    in.nextToken();
    return (int) in.nval;
}
""",
    " " * 20,
)  # lines up with the class body inside the code blocks below


def _digit_big():
    rnd = random.Random(2001)
    lines = ["50"]
    for _ in range(50):
        a, b = sorted((rnd.randint(1, 10**18), rnd.randint(1, 10**18)))
        lines.append(f"{a} {b} {rnd.randint(1, 162)}")
    return ["\n".join(lines)]


def _assign_big():
    rnd = random.Random(2002)
    n = 16
    rows = [" ".join(str(rnd.randint(0, 10**6)) for _ in range(n)) for _ in range(n)]
    return [f"{n}\n" + "\n".join(rows)]


def _lis_big():
    rnd = random.Random(2003)
    blocks = [v for v in range(1, 13_334) for _ in range(3)]  # LIS count is 3^13333 mod p
    rand = [rnd.randint(1, 10**6) for _ in range(40_000)]
    return [f"{len(blocks)}\n{' '.join(map(str, blocks))}", f"{len(rand)}\n{' '.join(map(str, rand))}"]


def _mis_big():
    rnd = random.Random(2004)
    n = 20_000
    par = [0, 0]
    for v in range(2, n + 1):
        par.append(v - 1 if rnd.random() < 0.85 else rnd.randint(1, v - 1))
    perm = list(range(2, n + 1))
    rnd.shuffle(perm)
    label = [0, 1] + perm
    new_par = [0] * (n + 1)
    for v in range(2, n + 1):
        new_par[label[v]] = label[par[v]]
    w = [rnd.randint(0, 9999) for _ in range(n)]
    return [f"{n}\n{' '.join(map(str, new_par[2:]))}\n{' '.join(map(str, w))}"]


def _knap_big():
    rnd = random.Random(2005)
    n = 100
    items = [(rnd.randint(1, 10**9), rnd.randint(1, 1000)) for _ in range(n)]
    W = sum(w for w, _ in items) // 3
    W = min(W, 10**9)
    return [f"{n} {W}\n" + "\n".join(f"{w} {v}" for w, v in items)]


def _coins_big():
    rnd = random.Random(2006)
    n = 2000
    return [f"{n}\n{' '.join(str(rnd.randint(0, 10**9)) for _ in range(n))}"]


def _grundy_big():
    rnd = random.Random(2007)
    n, k = 10_000, 10
    piles = [rnd.randint(1, 10**5) for _ in range(n)]
    moves = rnd.sample(range(1, 200), k)
    first = f"{n} {k}\n{' '.join(map(str, piles))}\n{' '.join(map(str, moves))}"
    moves2 = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
    piles2 = [rnd.randint(90_000, 10**5) for _ in range(n)]
    second = f"{n} {k}\n{' '.join(map(str, piles2))}\n{' '.join(map(str, moves2))}"
    return [first, second]


def _tiling_big():
    rnd = random.Random(2008)
    q = 1000
    ns = [rnd.randint(1, 10**18) for _ in range(q)]
    return [f"{q}\n" + "\n".join(map(str, ns))]


def _trail_big():
    rnd = random.Random(2009)
    n = m = 200
    # a snake: the longest trail walks every cell, so recursion depth would hit 40,000
    g = [[0] * m for _ in range(n)]
    k = 0
    for i in range(n):
        cols = range(m) if i % 2 == 0 else range(m - 1, -1, -1)
        for j in cols:
            g[i][j] = k
            k += 1
    snake = f"{n} {m}\n" + "\n".join(" ".join(map(str, r)) for r in g)
    rand = f"{n} {m}\n" + "\n".join(" ".join(str(rnd.randint(0, 999)) for _ in range(m)) for _ in range(n))
    return [snake, rand]


def _mitm_big():
    rnd = random.Random(2010)
    a = [rnd.randint(1, 1000) for _ in range(40)]
    b = [rnd.choice((10**8, 2 * 10**8, 3 * 10**8)) + rnd.randint(0, 3) for _ in range(40)]
    return [f"40 {sum(a) // 2}\n{' '.join(map(str, a))}", f"40 {sum(b) // 2}\n{' '.join(map(str, b))}"]


PROBLEMS = [
    # ------------------------------------------------------------------ digit DP
    problem(
        id="cp-digit-dp-sum-in-range",
        title="Ticket numbers with a lucky digit sum",
        difficulty="medium",
        track="cp",
        patterns=["dp", "digit-dp", "math"],
        related=["cp-dp-digit"],
        statement="""
            A lottery prints ticket numbers from `L` to `R`. A ticket is "lucky" if the **sum of its decimal
            digits** equals `s`. For example, 3061 has digit sum 3 + 0 + 6 + 1 = 10.

            You get `t` questions, each with its own `L`, `R` and `s`. For each, print how many lucky tickets lie in
            `[L, R]`. The numbers are far too large to check one by one.
        """,
        input_format="The first line has `t`. Each of the next `t` lines has `L R s`.",
        output_format="For each question, print the count on its own line.",
        constraints=["1 ≤ t ≤ 50", "1 ≤ L ≤ R ≤ 10^18", "0 ≤ s ≤ 200"],
        hints=[
            "Count the lucky numbers in `[0, N]` with a function `f(N)`; then the answer is `f(R) - f(L - 1)`.",
            "Walk the digits of `N` from the left. If at some position you place a digit **smaller** than `N`'s digit, every later position is free (0–9).",
            "Precompute `ways[k][x]`: how many strings of `k` digits (leading zeros allowed) have digit sum `x`. Then `f(N)` adds `ways[remaining][s - sum_so_far - c]` for every smaller digit `c`, plus 1 if `N` itself is lucky.",
        ],
        approach="""
            This is **digit DP**. Define `f(N)` = how many `x` in `[0, N]` have digit sum `s`; the answer is
            `f(R) - f(L - 1)`.

            Precompute `ways[k][x]` = number of `k`-digit strings (leading zeros allowed) whose digits add to `x`:
            `ways[0][0] = 1` and `ways[k][x] = Σ_{c=0..9} ways[k-1][x - c]`. With `k ≤ 19` and `x ≤ 171` this is
            tiny.

            To compute `f(N)`, read `N`'s digits `d_1 d_2 … d_len` from the left, keeping `pre`, the sum of the
            digits fixed so far (equal to `N`'s prefix). At position `i`, any number that matches `N` before `i` and
            has a digit `c < d_i` here is already **smaller** than `N`, so its remaining `len - i` digits are free:
            add `ways[len - i][s - pre - c]` (when that index is valid). Then fix `d_i` and continue. At the end, if
            `pre = s`, count `N` itself.

            Every number below `N` is counted exactly once, at the first position where it drops below `N`, and
            leading zeros just mean a shorter number, so nothing is double counted.

            Each query is O(19 · 10). Traps: `s` can exceed 162 (the largest digit sum here), so guard the index;
            and in Java read `R` as a `long` string, because `double` can't hold 10^18 exactly.
        """,
        complexity="O(19 · 171 · 10) precomputation, O(19 · 10) per question",
        starter={
            "python": """
                import sys


                def solve(L: int, R: int, s: int) -> int:
                    # Return how many x in [L, R] have digit sum exactly s.
                    return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    t = int(data[0])
                    out = []
                    for i in range(t):
                        L, R, s = int(data[1 + 3 * i]), int(data[2 + 3 * i]), int(data[3 + 3 * i])
                        out.append(solve(L, R, s))
                    print("\\n".join(map(str, out)))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return how many x in [L, R] have digit sum exactly s.
                long long solve(long long L, long long R, int s) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int t;
                    cin >> t;
                    while (t--) {
                        long long L, R;
                        int s;
                        cin >> L >> R >> s;
                        cout << solve(L, R, s) << '\\n';
                    }
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return how many x in [L, R] have digit sum exactly s.
                    static long solve(long L, long R, int s) {
                        return 0;
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        int t = Integer.parseInt(br.readLine().trim());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < t; i++) {
                            StringTokenizer st = new StringTokenizer(br.readLine());
                            long L = Long.parseLong(st.nextToken()), R = Long.parseLong(st.nextToken());
                            int s = Integer.parseInt(st.nextToken());
                            sb.append(solve(L, R, s)).append('\\n');
                        }
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys

                MAXD, MAXS = 19, 171
                WAYS = [[0] * (MAXS + 1) for _ in range(MAXD + 1)]
                WAYS[0][0] = 1
                for k in range(1, MAXD + 1):
                    for x in range(MAXS + 1):
                        WAYS[k][x] = sum(WAYS[k - 1][x - c] for c in range(10) if x - c >= 0)


                def count_upto(N: int, s: int) -> int:
                    # how many x in [0, N] have digit sum s
                    if N < 0:
                        return 0
                    digits = list(map(int, str(N)))
                    total, pre = 0, 0
                    for i, d in enumerate(digits):
                        rem = len(digits) - i - 1
                        for c in range(d):
                            need = s - pre - c
                            if 0 <= need <= 9 * rem:
                                total += WAYS[rem][need]
                        pre += d
                    return total + (pre == s)


                def solve(L: int, R: int, s: int) -> int:
                    return count_upto(R, s) - count_upto(L - 1, s)


                def main() -> None:
                    data = sys.stdin.read().split()
                    t = int(data[0])
                    out = []
                    for i in range(t):
                        L, R, s = int(data[1 + 3 * i]), int(data[2 + 3 * i]), int(data[3 + 3 * i])
                        out.append(solve(L, R, s))
                    print("\\n".join(map(str, out)))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                const int MAXD = 19, MAXS = 171;
                long long ways[MAXD + 1][MAXS + 1];

                long long countUpto(long long N, int s) {
                    if (N < 0) return 0;
                    string digits = to_string(N);
                    int len = digits.size(), pre = 0;
                    long long total = 0;
                    for (int i = 0; i < len; i++) {
                        int d = digits[i] - '0', rem = len - i - 1;
                        for (int c = 0; c < d; c++) {
                            int need = s - pre - c;
                            if (need >= 0 && need <= 9 * rem) total += ways[rem][need];
                        }
                        pre += d;
                    }
                    return total + (pre == s);
                }

                long long solve(long long L, long long R, int s) {
                    return countUpto(R, s) - countUpto(L - 1, s);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    ways[0][0] = 1;
                    for (int k = 1; k <= MAXD; k++)
                        for (int x = 0; x <= MAXS; x++)
                            for (int c = 0; c <= 9 && c <= x; c++) ways[k][x] += ways[k - 1][x - c];
                    int t;
                    cin >> t;
                    while (t--) {
                        long long L, R;
                        int s;
                        cin >> L >> R >> s;
                        cout << solve(L, R, s) << '\\n';
                    }
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final int MAXD = 19, MAXS = 171;
                    static long[][] ways = new long[MAXD + 1][MAXS + 1];

                    static {
                        ways[0][0] = 1;
                        for (int k = 1; k <= MAXD; k++)
                            for (int x = 0; x <= MAXS; x++)
                                for (int c = 0; c <= 9 && c <= x; c++) ways[k][x] += ways[k - 1][x - c];
                    }

                    static long countUpto(long N, int s) {
                        if (N < 0) return 0;
                        String digits = Long.toString(N);
                        int len = digits.length(), pre = 0;
                        long total = 0;
                        for (int i = 0; i < len; i++) {
                            int d = digits.charAt(i) - '0', rem = len - i - 1;
                            for (int c = 0; c < d; c++) {
                                int need = s - pre - c;
                                if (need >= 0 && need <= 9 * rem) total += ways[rem][need];
                            }
                            pre += d;
                        }
                        return total + (pre == s ? 1 : 0);
                    }

                    static long solve(long L, long R, int s) {
                        return countUpto(R, s) - countUpto(L - 1, s);
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        int t = Integer.parseInt(br.readLine().trim());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < t; i++) {
                            StringTokenizer st = new StringTokenizer(br.readLine());
                            long L = Long.parseLong(st.nextToken()), R = Long.parseLong(st.nextToken());
                            int s = Integer.parseInt(st.nextToken());
                            sb.append(solve(L, R, s)).append('\\n');
                        }
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "2\n1 100 10\n1 20 3",
            "1\n1 1000000000000000000 1",
            "1\n5 5 5",
            "1\n10 99 1",
            "1\n1 1000000000000000000 162",
            "2\n1 9 0\n1 1000 200",
            "1\n123456789 987654321 45",
            "3\n1 1 1\n999 1001 28\n100 200 2",
            "2\n999999999999999999 1000000000000000000 162\n1 1000000000000000000 81",
        ],
        big=_digit_big,
    ),
    # ------------------------------------------------------------------ bitmask assignment
    problem(
        id="cp-bitmask-assign-delivery-routes",
        title="Assigning drivers to delivery routes",
        difficulty="medium",
        track="cp",
        patterns=["dp", "bitmask"],
        related=["cp-dp-bitmask"],
        statement="""
            A courier hub has `n` drivers and `n` delivery routes. Driver `i` would spend `c[i][j]` rupees on fuel to
            run route `j` (different drivers know different shortcuts). Every driver must take **exactly one**
            route and every route must get exactly one driver.

            Print the smallest possible total fuel cost.
        """,
        input_format="The first line has `n`. Each of the next `n` lines has `n` integers: row `i` is `c[i][1] … c[i][n]`.",
        output_format="Print the minimum total cost.",
        constraints=["1 ≤ n ≤ 16", "0 ≤ c[i][j] ≤ 10^6"],
        hints=[
            "Trying every assignment is `n!`, about 2·10^13 for n = 16.",
            "Give routes to drivers in order 1, 2, 3, …. After the first `k` drivers are done, all that matters for the future is **which set** of routes is taken, not who took which.",
            "`dp[mask]` = cheapest way to give the routes in `mask` to the first `popcount(mask)` drivers. From `mask`, the next driver takes any route not in `mask`.",
        ],
        approach="""
            The key observation: if drivers `1..k` have been assigned, the rest of the problem depends only on the
            **set of routes already taken**, a subset we can store as a bitmask. So define

            `dp[mask]` = minimum cost to assign the routes in `mask` to drivers `1 … popcount(mask)`.

            `dp[0] = 0`. From a state `mask` with `k = popcount(mask)` routes taken, the next driver `k + 1` can take
            any free route `j`: `dp[mask | (1 << j)] = min(…, dp[mask] + c[k][j])`. Process masks in increasing
            order; every transition goes to a larger mask, so each `dp[mask]` is final when we reach it. The answer
            is `dp[2^n - 1]`.

            There are `2^n` states and `n` transitions each: **O(2^n · n)**, about 10^6 for `n = 16`, against `n!`
            for brute force. (The Hungarian algorithm solves the same problem in O(n³) and is the tool for big `n`,
            but bitmask DP is the contest-style idea to learn here.)

            Traps: the driver index comes from `popcount(mask)`, not from a separate loop; and `dp` needs an
            "infinity" larger than 16 · 10^6.
        """,
        complexity="O(2^n · n) time, O(2^n) space",
        starter={
            "python": """
                import sys


                def solve(c: list[list[int]]) -> int:
                    # c[i][j] = cost of driver i on route j. Return the minimum total of a perfect assignment.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + n * n]))
                    print(solve([nums[i * n : (i + 1) * n] for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // c[i][j] = cost of driver i on route j. Return the minimum total of a perfect assignment.
                long long solve(const vector<vector<int>>& c) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<vector<int>> c(n, vector<int>(n));
                    for (auto& row : c)
                        for (auto& x : row) cin >> x;
                    cout << solve(c) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // c[i][j] = cost of driver i on route j. Return the minimum total of a perfect assignment.
                    static long solve(int[][] c) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[][] c = new int[n][n];
                        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) c[i][j] = ni();
                        System.out.println(solve(c));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(c: list[list[int]]) -> int:
                    n = len(c)
                    full = (1 << n) - 1
                    INF = float("inf")
                    dp = [INF] * (1 << n)
                    dp[0] = 0
                    for mask in range(full):
                        cur = dp[mask]
                        row = c[bin(mask).count("1")]  # the next driver to assign
                        free = full ^ mask
                        while free:
                            low = free & -free
                            free ^= low
                            nm = mask | low
                            v = cur + row[low.bit_length() - 1]
                            if v < dp[nm]:
                                dp[nm] = v
                    return dp[full]


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    nums = list(map(int, data[1 : 1 + n * n]))
                    print(solve([nums[i * n : (i + 1) * n] for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                long long solve(const vector<vector<int>>& c) {
                    int n = c.size(), full = (1 << n) - 1;
                    vector<long long> dp(1 << n, LLONG_MAX);
                    dp[0] = 0;
                    for (int mask = 0; mask < full; mask++) {
                        int k = __builtin_popcount(mask);
                        for (int j = 0; j < n; j++) {
                            if (mask >> j & 1) continue;
                            int nm = mask | (1 << j);
                            dp[nm] = min(dp[nm], dp[mask] + c[k][j]);
                        }
                    }
                    return dp[full];
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<vector<int>> c(n, vector<int>(n));
                    for (auto& row : c)
                        for (auto& x : row) cin >> x;
                    cout << solve(c) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long solve(int[][] c) {
                        int n = c.length, full = (1 << n) - 1;
                        long[] dp = new long[1 << n];
                        Arrays.fill(dp, Long.MAX_VALUE);
                        dp[0] = 0;
                        for (int mask = 0; mask < full; mask++) {
                            int k = Integer.bitCount(mask);
                            for (int j = 0; j < n; j++) {
                                if ((mask >> j & 1) == 1) continue;
                                int nm = mask | (1 << j);
                                dp[nm] = Math.min(dp[nm], dp[mask] + c[k][j]);
                            }
                        }
                        return dp[full];
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[][] c = new int[n][n];
                        for (int i = 0; i < n; i++) for (int j = 0; j < n; j++) c[i][j] = ni();
                        System.out.println(solve(c));
                    }
                }
            """,
        },
        tests=[
            "3\n9 2 7\n6 4 3\n5 8 1",
            "4\n10 1 10 10\n1 10 10 10\n10 10 10 1\n10 10 1 10",
            "1\n42",
            "2\n5 3\n4 9",
            "4\n0 0 0 0\n0 0 0 0\n0 0 0 0\n0 0 0 0",
            "3\n1000000 1000000 1000000\n1000000 1000000 1000000\n1000000 1000000 1000000",
            "5\n7 3 9 2 8\n4 6 1 9 3\n8 2 5 7 6\n3 9 4 1 5\n6 5 8 3 2",
            "2\n1 100\n100 1",
        ],
        big=_assign_big,
    ),
    # ------------------------------------------------------------------ number of LIS
    problem(
        id="cp-count-longest-rising-subsequences",
        title="How many best rising streaks",
        difficulty="hard",
        track="cp",
        patterns=["dp", "fenwick-tree", "binary-search"],
        related=["cp-dp-classic", "cp-ds-fenwick"],
        statement="""
            A batsman's scores over `n` innings are written in order. A **rising streak** is a choice of innings
            `i_1 < i_2 < … < i_k` whose scores are **strictly increasing**. Let `K` be the length of the longest
            rising streak.

            Print `K` and the number of different rising streaks of length `K`, modulo 10^9 + 7. Two streaks are
            different if they use a different set of innings, even when the scores are the same.
        """,
        input_format="The first line has `n`. The second line has the `n` scores.",
        output_format="Print `K` and the count modulo 10^9 + 7, separated by a space.",
        constraints=["1 ≤ n ≤ 4·10^4", "-10^9 ≤ score ≤ 10^9"],
        hints=[
            "The O(n²) DP keeps, for each `i`, the best length ending at `i` and how many streaks achieve it, looking at every earlier `j` with a smaller score. That's 1.6·10^9 steps here.",
            "For position `i` you need, over all earlier scores **strictly smaller** than `a_i`: the maximum length, and the total count of streaks that reach that maximum. That's a prefix query over score ranks.",
            "Use a Fenwick tree over compressed score ranks whose cells hold a pair (length, count). Combine two pairs by taking the larger length, and adding counts when lengths tie. Query ranks `< rank(a_i)`, then update at `rank(a_i)`.",
        ],
        approach="""
            Let `len[i]` be the longest rising streak ending at innings `i` and `cnt[i]` how many streaks of that
            length end there. Then over all `j < i` with `a_j < a_i`:

            `len[i] = 1 + max len[j]`, and `cnt[i] = Σ cnt[j]` over those `j` achieving the max (or `cnt[i] = 1` if
            there is no such `j`).

            Doing this directly is O(n²). Notice the inner part is a **prefix query** if we index by score: among
            all earlier scores with rank `< rank(a_i)`, find the best length and the total count for it. Pairs
            `(length, count)` combine associatively: keep the larger length; on a tie, add the counts (mod p). So a
            **Fenwick tree over compressed ranks** storing pairs answers the query in O(log n), and after computing
            `(len[i], cnt[i])` we merge it into position `rank(a_i)`.

            Processing innings left to right guarantees only earlier innings are in the tree. Querying ranks
            strictly below `rank(a_i)` enforces the strictly increasing condition; equal scores share a rank and
            don't see each other.

            Finally combine all `(len[i], cnt[i])` the same way to get `K` and the total count. **O(n log n)**.

            Traps: counts explode (3^13333 for 40,000 scores), so reduce mod p, but compare **lengths**, never
            counts; and "strictly" means equal scores can't chain.
        """,
        complexity="O(n log n) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int]) -> tuple[int, int]:
                    # Return (length of the longest strictly increasing subsequence, how many there are mod 1e9+7).
                    return (0, 0)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(*solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return {length of the longest strictly increasing subsequence, how many there are mod 1e9+7}.
                pair<int, long long> solve(const vector<int>& a) {
                    return {0, 0};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    auto [k, ways] = solve(a);
                    cout << k << ' ' << ways << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {length of the longest strictly increasing subsequence, how many there are mod 1e9+7}.
                    static long[] solve(int[] a) {
                        return new long[] {0, 0};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        long[] ans = solve(a);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys

                MOD = 10**9 + 7


                def solve(a: list[int]) -> tuple[int, int]:
                    rank = {v: i + 1 for i, v in enumerate(sorted(set(a)))}
                    m = len(rank)
                    tl = [0] * (m + 1)  # best length stored in each Fenwick cell
                    tc = [0] * (m + 1)  # number of streaks reaching that length
                    best_len, best_cnt = 0, 0
                    for v in a:
                        r = rank[v]
                        L, C = 0, 0
                        i = r - 1  # strictly smaller scores only
                        while i > 0:
                            if tl[i] > L:
                                L, C = tl[i], tc[i]
                            elif tl[i] == L:
                                C += tc[i]
                            i -= i & -i
                        L, C = L + 1, (C % MOD if L else 1)
                        if L > best_len:
                            best_len, best_cnt = L, C
                        elif L == best_len:
                            best_cnt = (best_cnt + C) % MOD
                        i = r
                        while i <= m:
                            if L > tl[i]:
                                tl[i], tc[i] = L, C
                            elif L == tl[i]:
                                tc[i] = (tc[i] + C) % MOD
                            i += i & -i
                    return (best_len, best_cnt)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(*solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1000000007;
                using Pair = pair<int, long long>;  // (length, count)

                void merge(Pair& into, const Pair& p) {
                    if (p.first > into.first) into = p;
                    else if (p.first == into.first) into.second = (into.second + p.second) % MOD;
                }

                pair<int, long long> solve(const vector<int>& a) {
                    vector<int> vals = a;
                    sort(vals.begin(), vals.end());
                    vals.erase(unique(vals.begin(), vals.end()), vals.end());
                    int m = vals.size();
                    vector<Pair> tree(m + 1, {0, 0});
                    Pair best = {0, 0};
                    for (int v : a) {
                        int r = lower_bound(vals.begin(), vals.end(), v) - vals.begin() + 1;
                        Pair got = {0, 0};
                        for (int i = r - 1; i > 0; i -= i & -i) merge(got, tree[i]);
                        Pair cur = {got.first + 1, got.first ? got.second : 1};
                        merge(best, cur);
                        for (int i = r; i <= m; i += i & -i) merge(tree[i], cur);
                    }
                    return best;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> a(n);
                    for (auto& x : a) cin >> x;
                    auto [k, ways] = solve(a);
                    cout << k << ' ' << ways << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    static long[] solve(int[] a) {
                        int n = a.length;
                        int[] vals = a.clone();
                        Arrays.sort(vals);
                        int m = 0;
                        for (int i = 0; i < n; i++) if (i == 0 || vals[i] != vals[i - 1]) vals[m++] = vals[i];
                        int[] tl = new int[m + 1];
                        long[] tc = new long[m + 1];
                        int bestLen = 0;
                        long bestCnt = 0;
                        for (int v : a) {
                            int r = Arrays.binarySearch(vals, 0, m, v) + 1;
                            int L = 0;
                            long C = 0;
                            for (int i = r - 1; i > 0; i -= i & -i) {
                                if (tl[i] > L) {
                                    L = tl[i];
                                    C = tc[i];
                                } else if (tl[i] == L) {
                                    C = (C + tc[i]) % MOD;
                                }
                            }
                            C = L == 0 ? 1 : C;
                            L++;
                            if (L > bestLen) {
                                bestLen = L;
                                bestCnt = C;
                            } else if (L == bestLen) {
                                bestCnt = (bestCnt + C) % MOD;
                            }
                            for (int i = r; i <= m; i += i & -i) {
                                if (L > tl[i]) {
                                    tl[i] = L;
                                    tc[i] = C;
                                } else if (L == tl[i]) {
                                    tc[i] = (tc[i] + C) % MOD;
                                }
                            }
                        }
                        return new long[] {bestLen, bestCnt};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] a = new int[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        long[] ans = solve(a);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        tests=[
            "6\n1 3 5 4 7 2",
            "8\n1 1 2 2 3 3 4 4",
            "1\n7",
            "5\n2 2 2 2 2",
            "5\n5 4 3 2 1",
            "6\n1 2 3 4 5 6",
            "7\n3 1 2 1 2 3 3",
            "6\n-5 -1000000000 1000000000 0 -5 7",
            "9\n2 1 4 3 6 5 8 7 9",
        ],
        big=_lis_big,
    ),
    # ------------------------------------------------------------------ tree DP: max independent set
    problem(
        id="cp-tree-dp-committee-no-mentor",
        title="Best committee without a mentor and mentee together",
        difficulty="medium",
        track="cp",
        patterns=["dp", "trees"],
        related=["cp-dp-tree"],
        statement="""
            A college club has `n` members, numbered 1 to `n`. Member 1 founded it; every other member `v` was
            brought in by a mentor `p_v`, so the mentor links form a tree. Member `v` has an enthusiasm score `w_v`.

            The club is picking a festival committee. To keep opinions independent, a member and their **direct**
            mentor may not both be on it. Print the largest possible total enthusiasm of the committee (an empty
            committee scores 0).
        """,
        input_format="""
            The first line has `n`. The second line has `p_2 … p_n` (empty when `n = 1`). The third line has
            `w_1 … w_n`.
        """,
        output_format="Print the maximum total score.",
        constraints=["1 ≤ n ≤ 2·10^4", "0 ≤ w_v ≤ 10^9", "the mentor links form a tree rooted at 1"],
        hints=[
            "Greedy picks (take the biggest score, drop its neighbours) can go wrong. Think about each member's subtree on its own.",
            "For every member compute two numbers: the best total in their subtree if they **are** on the committee, and if they are **not**.",
            "`take[v] = w_v + Σ skip[c]` and `skip[v] = Σ max(take[c], skip[c])` over children `c`. Compute children before parents (reverse BFS order).",
        ],
        approach="""
            This is the **maximum-weight independent set on a tree**, a textbook tree DP.

            For every member `v` keep two values about `v`'s subtree:

            - `take[v]`: best total if `v` **is** on the committee. Then no child can be, so
              `take[v] = w_v + Σ skip[c]`.
            - `skip[v]`: best total if `v` is **not**. Each child is free to be in or out, independently, so
              `skip[v] = Σ max(take[c], skip[c])`.

            The answer is `max(take[1], skip[1])`.

            Why it's correct: the only rule couples a member with their direct mentor, so once we fix whether `v`
            is on the committee, the subtrees of `v`'s children don't interact with each other at all, and each can
            be optimised separately.

            Order matters: every child must be finished before its mentor. Get a BFS order from the founder and
            process it **backwards**. That avoids recursion, which would overflow on a 20,000-long mentor chain in
            Python (and possibly Java). The whole thing is **O(n)**.

            Traps: totals reach 2·10^13 (use 64-bit), and mentor numbers can be larger than member numbers, so don't
            assume `p_v < v`.
        """,
        complexity="O(n) time and space",
        starter={
            "python": """
                import sys


                def solve(n: int, parent: list[int], w: list[int]) -> int:
                    # parent[v] for v = 2..n (parent[1] = 0); w[v] for v = 1..n (w[0] unused).
                    # Return the best total with no member chosen together with their direct mentor.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    parent = [0, 0] + [int(x) for x in data[1 : n]]
                    w = [0] + [int(x) for x in data[n : 2 * n]]
                    print(solve(n, parent, w))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // parent[v] for v = 2..n (parent[1] = 0); w[v] for v = 1..n (w[0] unused).
                // Return the best total with no member chosen together with their direct mentor.
                long long solve(int n, const vector<int>& parent, const vector<long long>& w) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<long long> w(n + 1, 0);
                    for (int v = 1; v <= n; v++) cin >> w[v];
                    cout << solve(n, parent, w) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // parent[v] for v = 2..n (parent[1] = 0); w[v] for v = 1..n (w[0] unused).
                    // Return the best total with no member chosen together with their direct mentor.
                    static long solve(int n, int[] parent, long[] w) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        long[] w = new long[n + 1];
                        for (int v = 1; v <= n; v++) w[v] = ni();
                        System.out.println(solve(n, parent, w));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(n: int, parent: list[int], w: list[int]) -> int:
                    children: list[list[int]] = [[] for _ in range(n + 1)]
                    for v in range(2, n + 1):
                        children[parent[v]].append(v)
                    order = [1]
                    for v in order:  # BFS from the founder
                        order.extend(children[v])
                    take = w[:]
                    skip = [0] * (n + 1)
                    for v in reversed(order):  # children before parents
                        if v != 1:
                            p = parent[v]
                            take[p] += skip[v]
                            skip[p] += max(take[v], skip[v])
                    return max(take[1], skip[1])


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    parent = [0, 0] + [int(x) for x in data[1 : n]]
                    w = [0] + [int(x) for x in data[n : 2 * n]]
                    print(solve(n, parent, w))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                long long solve(int n, const vector<int>& parent, const vector<long long>& w) {
                    vector<vector<int>> children(n + 1);
                    for (int v = 2; v <= n; v++) children[parent[v]].push_back(v);
                    vector<int> order = {1};
                    for (int i = 0; i < (int)order.size(); i++)
                        for (int c : children[order[i]]) order.push_back(c);
                    vector<long long> take = w, skip(n + 1, 0);
                    for (int i = n - 1; i > 0; i--) {
                        int v = order[i], p = parent[v];
                        take[p] += skip[v];
                        skip[p] += max(take[v], skip[v]);
                    }
                    return max(take[1], skip[1]);
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<int> parent(n + 1, 0);
                    for (int v = 2; v <= n; v++) cin >> parent[v];
                    vector<long long> w(n + 1, 0);
                    for (int v = 1; v <= n; v++) cin >> w[v];
                    cout << solve(n, parent, w) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long solve(int n, int[] parent, long[] w) {
                        int[] start = new int[n + 2];
                        for (int v = 2; v <= n; v++) start[parent[v] + 1]++;
                        for (int v = 1; v <= n + 1; v++) start[v] += start[v - 1];
                        int[] kids = new int[Math.max(1, n - 1)], fill = start.clone();
                        for (int v = 2; v <= n; v++) kids[fill[parent[v]]++] = v;
                        int[] order = new int[n];
                        int tail = 0;
                        order[tail++] = 1;
                        for (int head = 0; head < tail; head++) {
                            int v = order[head];
                            for (int k = start[v]; k < start[v + 1]; k++) order[tail++] = kids[k];
                        }
                        long[] take = w.clone(), skip = new long[n + 1];
                        for (int i = n - 1; i > 0; i--) {
                            int v = order[i], p = parent[v];
                            take[p] += skip[v];
                            skip[p] += Math.max(take[v], skip[v]);
                        }
                        return Math.max(take[1], skip[1]);
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        int[] parent = new int[n + 1];
                        for (int v = 2; v <= n; v++) parent[v] = ni();
                        long[] w = new long[n + 1];
                        for (int v = 1; v <= n; v++) w[v] = ni();
                        System.out.println(solve(n, parent, w));
                    }
                }
            """,
        },
        tests=[
            "5\n1 1 2 2\n3 2 1 10 1",
            "3\n1 2\n5 100 5",
            "1\n\n7",
            "4\n1 1 1\n1 1 1 1",
            "4\n1 2 3\n0 0 0 0",
            "6\n1 2 3 4 5\n1 2 3 4 5 6",
            "7\n7 7 1 1 4 4\n5 1 1 6 1 1 2",
            "3\n3 1\n1000000000 1000000000 1000000000",
            "8\n1 1 2 2 3 3 7\n4 9 2 3 3 8 1 6",
        ],
        big=_mis_big,
    ),
    # ------------------------------------------------------------------ knapsack by value
    problem(
        id="cp-knapsack-heavy-cargo-by-value",
        title="Cargo plane with huge weights",
        difficulty="medium",
        track="cp",
        patterns=["dp", "knapsack"],
        related=["cp-dp-classic"],
        statement="""
            A cargo plane can carry at most `W` kilograms. There are `n` crates; crate `i` weighs `w_i` kilograms and
            earns `v_i` thousand rupees if flown. Each crate is either taken whole or left behind.

            Print the largest total earning of crates whose total weight is at most `W`. Weights and the capacity
            are huge, but earnings are small.
        """,
        input_format="The first line has `n` and `W`. Each of the next `n` lines has `w_i v_i`.",
        output_format="Print the maximum total value.",
        constraints=["1 ≤ n ≤ 100", "1 ≤ W ≤ 10^9", "1 ≤ w_i ≤ 10^9", "1 ≤ v_i ≤ 1000"],
        hints=[
            "The usual knapsack table indexed by weight would need 10^9 columns.",
            "Swap the roles: the total **value** is at most 100 · 1000 = 10^5. What is the lightest way to earn exactly `V`?",
            "`best[V]` = minimum weight that earns exactly `V`. Process crates one by one, updating `V` from high to low (0/1 knapsack). The answer is the largest `V` with `best[V] ≤ W`.",
        ],
        approach="""
            The classic knapsack DP indexes by weight, which is hopeless with weights up to 10^9. But the total value
            is at most `Σ v_i ≤ 10^5`, so index by **value** instead:

            `best[V]` = the minimum total weight of a set of crates whose values add up to exactly `V` (∞ if
            impossible), with `best[0] = 0`.

            For each crate `(w, v)`, update `best[V] = min(best[V], best[V - v] + w)` for all `V ≥ v`, going from
            **high to low** `V` so each crate is used at most once (or compute the new row from a copy of the old
            one). After all crates, the answer is the largest `V` with `best[V] ≤ W`.

            Correctness is the same exchange argument as ordinary 0/1 knapsack: any optimal set either uses the
            current crate or not, and we keep the lightest option for each exact value.

            Complexity is **O(n · Σv)**, about 10^7 here, independent of `W`.

            Traps: weights add up to 10^11, so store `best` in 64-bit integers; iterating `V` upward would let one
            crate be taken several times; and remember `best[V]` is for **exactly** `V`, so scan all values at the
            end rather than reading one cell.
        """,
        complexity="O(n · Σv) time, O(Σv) space",
        starter={
            "python": """
                import sys


                def solve(W: int, items: list[tuple[int, int]]) -> int:
                    # items[i] = (weight, value). Return the best total value with total weight <= W.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, W = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * n]))
                    print(solve(W, [(nums[2 * i], nums[2 * i + 1]) for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // items[i] = {weight, value}. Return the best total value with total weight <= W.
                int solve(long long W, const vector<pair<long long, int>>& items) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long W;
                    cin >> n >> W;
                    vector<pair<long long, int>> items(n);
                    for (auto& [w, v] : items) cin >> w >> v;
                    cout << solve(W, items) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Crate i weighs w[i] and is worth v[i]. Return the best total value with total weight <= W.
                    static int solve(long W, long[] w, int[] v) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        long W = ni();
                        long[] w = new long[n];
                        int[] v = new int[n];
                        for (int i = 0; i < n; i++) {
                            w[i] = ni();
                            v[i] = ni();
                        }
                        System.out.println(solve(W, w, v));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(W: int, items: list[tuple[int, int]]) -> int:
                    INF = float("inf")
                    best = [0]  # best[V] = lightest weight that earns exactly V
                    for w, v in items:
                        old = best + [INF] * v
                        shifted = [INF] * v + [x + w for x in best]
                        best = list(map(min, old, shifted))  # each crate used at most once
                    return max(V for V, wt in enumerate(best) if wt <= W)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, W = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + 2 * n]))
                    print(solve(W, [(nums[2 * i], nums[2 * i + 1]) for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                int solve(long long W, const vector<pair<long long, int>>& items) {
                    int total = 0;
                    for (auto& it : items) total += it.second;
                    const long long INF = LLONG_MAX / 2;
                    vector<long long> best(total + 1, INF);
                    best[0] = 0;
                    for (auto [w, v] : items)
                        for (int V = total; V >= v; V--) best[V] = min(best[V], best[V - v] + w);
                    for (int V = total; V >= 0; V--)
                        if (best[V] <= W) return V;
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long W;
                    cin >> n >> W;
                    vector<pair<long long, int>> items(n);
                    for (auto& [w, v] : items) cin >> w >> v;
                    cout << solve(W, items) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int solve(long W, long[] w, int[] v) {
                        int total = 0;
                        for (int x : v) total += x;
                        final long INF = Long.MAX_VALUE / 2;
                        long[] best = new long[total + 1];
                        Arrays.fill(best, INF);
                        best[0] = 0;
                        for (int i = 0; i < w.length; i++)
                            for (int V = total; V >= v[i]; V--) best[V] = Math.min(best[V], best[V - v[i]] + w[i]);
                        for (int V = total; V >= 0; V--)
                            if (best[V] <= W) return V;
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        long W = ni();
                        long[] w = new long[n];
                        int[] v = new int[n];
                        for (int i = 0; i < n; i++) {
                            w[i] = ni();
                            v[i] = ni();
                        }
                        System.out.println(solve(W, w, v));
                    }
                }
            """,
        },
        tests=[
            "3 8\n3 30\n4 50\n5 60",
            "2 1\n1000000000 1000\n2 5",
            "1 1000000000\n1000000000 1000",
            "4 10\n5 10\n4 40\n6 30\n3 50",
            "3 100\n10 1\n20 2\n30 3",
            "3 1000000000\n500000000 7\n500000000 8\n500000001 9",
            "2 5\n5 3\n5 3",
            "5 6\n1 1\n2 3\n3 4\n4 6\n5 7",
        ],
        big=_knap_big,
    ),
    # ------------------------------------------------------------------ interval DP game
    problem(
        id="cp-interval-dp-coin-row-game",
        title="Taking coins from either end",
        difficulty="medium",
        track="cp",
        patterns=["dp", "intervals", "game-theory"],
        related=["cp-dp-intervals", "cp-game-dp"],
        statement="""
            Two friends, Meera and Kabir, play with `n` coins laid in a row; coin `i` is worth `a_i` rupees. They
            take turns, Meera first. On a turn a player takes **either the leftmost or the rightmost** remaining
            coin and keeps it. The game ends when no coins remain.

            Both play perfectly to maximise their own total. Print Meera's total and Kabir's total.
        """,
        input_format="The first line has `n`. The second line has `a_1 … a_n`.",
        output_format="Print Meera's total and Kabir's total, separated by a space.",
        constraints=["1 ≤ n ≤ 2000", "0 ≤ a_i ≤ 10^9"],
        hints=[
            "Always taking the bigger end coin can lose. Play `2 1 100 3` greedily and then carefully, and compare.",
            "Every position of the game is a contiguous block `a[i..j]` plus whose turn it is. Since the game is zero-sum, think in terms of the **difference**: (my total) − (opponent's total) from here on.",
            "`d[i][j] = max(a_i - d[i+1][j], a_j - d[i][j-1])`, with `d[i][i] = a_i`. Meera's total is `(sum + d[1][n]) / 2`.",
        ],
        approach="""
            The remaining coins are always a contiguous block `a[i..j]`, so the game state is just `(i, j)` (whose
            turn it is follows from how many coins are gone). Because the total is fixed, maximising your own total
            is the same as maximising the **difference** `you − opponent` over the coins still on the table.

            Let `d[i][j]` be that best difference for the player about to move on block `i..j`. If they take `a_i`,
            the opponent then gets difference `d[i+1][j]` on the rest, so the mover's difference is
            `a_i - d[i+1][j]`; similarly for the right end. Hence

            `d[i][j] = max(a_i - d[i+1][j], a_j - d[i][j-1])`, with `d[i][i] = a_i`.

            Fill blocks in increasing length: each needs only blocks one shorter, so you can keep a single array of
            length-`L` answers. That's **O(n²)** time and O(n) memory, about 2·10^6 steps.

            With `S` the sum of all coins and `D = d[1][n]`: Meera gets `(S + D) / 2` and Kabir `(S - D) / 2`
            (both totals are integers because `S` and `D` have the same parity).

            Traps: greedy "take the bigger end" fails (for `2 1 100 3` it hands the 100 to the opponent); totals
            reach 2·10^12, so use 64-bit integers.
        """,
        complexity="O(n²) time, O(n) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int]) -> tuple[int, int]:
                    # Return (first player's total, second player's total) under perfect play.
                    return (0, 0)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(*solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return {first player's total, second player's total} under perfect play.
                pair<long long, long long> solve(const vector<long long>& a) {
                    return {0, 0};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    auto [first, second] = solve(a);
                    cout << first << ' ' << second << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return {first player's total, second player's total} under perfect play.
                    static long[] solve(long[] a) {
                        return new long[] {0, 0};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        long[] ans = solve(a);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(a: list[int]) -> tuple[int, int]:
                    n = len(a)
                    d = a[:]  # d[i] = best difference on the block of the current length starting at i
                    for length in range(2, n + 1):
                        d = [max(a[i] - d[i + 1], a[i + length - 1] - d[i]) for i in range(n - length + 1)]
                    total, diff = sum(a), d[0]
                    return ((total + diff) // 2, (total - diff) // 2)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    print(*solve([int(x) for x in data[1 : 1 + n]]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                pair<long long, long long> solve(const vector<long long>& a) {
                    int n = a.size();
                    vector<long long> d = a;  // d[i] = best difference on the current-length block starting at i
                    for (int len = 2; len <= n; len++)
                        for (int i = 0; i + len <= n; i++) d[i] = max(a[i] - d[i + 1], a[i + len - 1] - d[i]);
                    long long total = accumulate(a.begin(), a.end(), 0LL);
                    return {(total + d[0]) / 2, (total - d[0]) / 2};
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    auto [first, second] = solve(a);
                    cout << first << ' ' << second << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long[] solve(long[] a) {
                        int n = a.length;
                        long[] d = a.clone();
                        for (int len = 2; len <= n; len++)
                            for (int i = 0; i + len <= n; i++) d[i] = Math.max(a[i] - d[i + 1], a[i + len - 1] - d[i]);
                        long total = 0;
                        for (long x : a) total += x;
                        return new long[] {(total + d[0]) / 2, (total - d[0]) / 2};
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        long[] ans = solve(a);
                        System.out.println(ans[0] + " " + ans[1]);
                    }
                }
            """,
        },
        tests=[
            "4\n2 1 100 3",
            "3\n5 3 7",
            "1\n10",
            "2\n4 4",
            "6\n1 1 1 1 1 1",
            "5\n0 0 0 0 0",
            "5\n1000000000 1000000000 1000000000 1000000000 1000000000",
            "7\n8 15 3 7 10 1 4",
            "4\n1 100 1 1",
        ],
        big=_coins_big,
    ),
    # ------------------------------------------------------------------ Sprague-Grundy
    problem(
        id="cp-grundy-pebble-piles-move-set",
        title="Pebble piles with fixed move sizes",
        difficulty="medium",
        track="cp",
        patterns=["game-theory", "dp", "math"],
        related=["cp-game-grundy"],
        statement="""
            Asha and Bilal play with `n` piles of pebbles. There is a fixed list of `k` allowed move sizes
            `s_1 … s_k`. On a turn, a player picks **one** pile with at least `s_j` pebbles, for some allowed size
            `s_j`, and removes exactly `s_j` pebbles from it. A player who has no legal move loses. Asha moves first
            and both play perfectly.

            Print `First` if Asha wins and `Second` if Bilal wins.
        """,
        input_format="""
            The first line has `n` and `k`. The second line has the `n` pile sizes. The third line has the `k`
            allowed move sizes (all different).
        """,
        output_format="Print `First` or `Second`.",
        constraints=["1 ≤ n ≤ 10^4", "1 ≤ k ≤ 10", "1 ≤ pile ≤ 10^5", "1 ≤ s_j ≤ 10^5"],
        hints=[
            "With one pile you can label every size as winning or losing for the player to move. With many piles, win/lose labels aren't enough to combine.",
            "Give every pile size `x` a Grundy number: `g(x) = mex{ g(x - s_j) : s_j ≤ x }`, where mex is the smallest non-negative integer not in the set.",
            "Sprague–Grundy theorem: a sum of games is lost for the player to move exactly when the XOR of the Grundy numbers is 0.",
        ],
        approach="""
            Each pile is an independent game, and a turn moves in exactly one of them, so the whole position is a
            **sum of games**. The **Sprague–Grundy theorem** says every such game behaves like a single Nim heap of
            size `g(position)`, and a sum is a loss for the player to move **exactly when the XOR** of those values
            is 0.

            For one pile of size `x`, the moves go to `x - s_j` (when `s_j ≤ x`), so

            `g(x) = mex { g(x - s_j) : s_j ≤ x }`, with `g(0) = 0`,

            where `mex` is the smallest non-negative integer missing from the set. A position with no moves has
            `g = 0` (a loss), matching the rules.

            Compute `g` for every size up to the largest pile. With `k ≤ 10` options, each `g(x)` is at most 10, and
            the mex of at most 10 small numbers is quick (a bitmask works well). That's **O(max_pile · k)**, about
            10^6. Then XOR `g(pile)` over all piles: non-zero means `First`.

            Traps: plain Nim's "XOR the pile sizes" is wrong here, because the move set is restricted; and the
            mex must ignore moves larger than the pile.
        """,
        complexity="O(max_pile · k + n) time, O(max_pile) space",
        starter={
            "python": """
                import sys


                def solve(piles: list[int], moves: list[int]) -> str:
                    # Return "First" if the player to move wins under perfect play, else "Second".
                    return "First"


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    piles = [int(x) for x in data[2 : 2 + n]]
                    moves = [int(x) for x in data[2 + n : 2 + n + k]]
                    print(solve(piles, moves))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return "First" if the player to move wins under perfect play, else "Second".
                string solve(const vector<int>& piles, const vector<int>& moves) {
                    return "First";
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<int> piles(n), moves(k);
                    for (auto& x : piles) cin >> x;
                    for (auto& x : moves) cin >> x;
                    cout << solve(piles, moves) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return "First" if the player to move wins under perfect play, else "Second".
                    static String solve(int[] piles, int[] moves) {
                        return "First";
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), k = ni();
                        int[] piles = new int[n], moves = new int[k];
                        for (int i = 0; i < n; i++) piles[i] = ni();
                        for (int i = 0; i < k; i++) moves[i] = ni();
                        System.out.println(solve(piles, moves));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(piles: list[int], moves: list[int]) -> str:
                    top = max(piles)
                    moves = sorted(moves)
                    g = [0] * (top + 1)
                    for x in range(1, top + 1):
                        seen = 0  # bitmask of Grundy values reachable from x
                        for s in moves:
                            if s > x:
                                break
                            seen |= 1 << g[x - s]
                        g[x] = (~seen & (seen + 1)).bit_length() - 1  # lowest unset bit = mex
                    x = 0
                    for p in piles:
                        x ^= g[p]
                    return "First" if x else "Second"


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    piles = [int(x) for x in data[2 : 2 + n]]
                    moves = [int(x) for x in data[2 + n : 2 + n + k]]
                    print(solve(piles, moves))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                string solve(const vector<int>& piles, const vector<int>& moves) {
                    int top = *max_element(piles.begin(), piles.end());
                    vector<int> g(top + 1, 0);
                    for (int x = 1; x <= top; x++) {
                        unsigned seen = 0;
                        for (int s : moves)
                            if (s <= x) seen |= 1u << g[x - s];
                        int mex = 0;
                        while (seen >> mex & 1) mex++;
                        g[x] = mex;
                    }
                    int x = 0;
                    for (int p : piles) x ^= g[p];
                    return x ? "First" : "Second";
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<int> piles(n), moves(k);
                    for (auto& x : piles) cin >> x;
                    for (auto& x : moves) cin >> x;
                    cout << solve(piles, moves) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static String solve(int[] piles, int[] moves) {
                        int top = 0;
                        for (int p : piles) top = Math.max(top, p);
                        int[] g = new int[top + 1];
                        for (int x = 1; x <= top; x++) {
                            int seen = 0;
                            for (int s : moves)
                                if (s <= x) seen |= 1 << g[x - s];
                            g[x] = Integer.numberOfTrailingZeros(~seen);
                        }
                        int x = 0;
                        for (int p : piles) x ^= g[p];
                        return x != 0 ? "First" : "Second";
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), k = ni();
                        int[] piles = new int[n], moves = new int[k];
                        for (int i = 0; i < n; i++) piles[i] = ni();
                        for (int i = 0; i < k; i++) moves[i] = ni();
                        System.out.println(solve(piles, moves));
                    }
                }
            """,
        },
        tests=[
            "1 2\n5\n1 2",
            "2 1\n3 3\n1",
            "1 1\n1\n2",
            "3 3\n7 4 9\n1 3 4",
            "1 1\n100000\n100000",
            "4 2\n2 2 2 2\n2 3",
            "2 2\n10 6\n5 7",
            "3 2\n6 6 1\n2 5",
            "5 3\n1 2 3 4 5\n1 3 4",
        ],
        big=_grundy_big,
    ),
    # ------------------------------------------------------------------ 3 x n tilings
    problem(
        id="cp-tiling-three-row-dominoes",
        title="Tiling a 3-row footpath with dominoes",
        difficulty="hard",
        track="cp",
        patterns=["dp", "math", "matrix-exponentiation"],
        related=["cp-dp-counting", "cp-math-matrix"],
        statement="""
            A municipal footpath is a strip **3 cells wide** and `n` cells long. It is to be paved with identical
            rectangular tiles of size 1 × 2, each covering exactly two neighbouring cells (placed along or across the
            strip). Tiles may not overlap or stick out, and every cell must be covered.

            For each of `q` lengths `n`, print the number of different pavings modulo 10^9 + 7.
        """,
        input_format="The first line has `q`. Each of the next `q` lines has one `n`.",
        output_format="For each `n`, print the number of pavings modulo 10^9 + 7 on its own line.",
        constraints=["1 ≤ q ≤ 1000", "1 ≤ n ≤ 10^18"],
        hints=[
            "If `n` is odd, the strip has an odd number of cells: there is no paving at all.",
            "Small cases by hand: length 2 has 3 pavings. Think about the first place, from the left, where a vertical cut splits the paving cleanly: the first block is either length 2 (3 ways) or a longer interlocked block (exactly 2 ways for each even length ≥ 4).",
            "That gives `f(n) = 4·f(n-2) - f(n-4)` with `f(0) = 1, f(2) = 3`. With `n` up to 10^18, raise the 2×2 matrix `[[4, -1], [1, 0]]` to a power in O(log n).",
        ],
        approach="""
            Odd `n` gives 0: `3n` cells can't be split into pairs.

            For even lengths let `f(n)` be the count. Look at the **first clean break**: the smallest `k > 0` such
            that no tile crosses the line after column `k`. The block before it is either

            - length 2: there are **3** ways to pave a 3 × 2 block (three horizontal tiles, or one horizontal plus a
              vertical pair, in two positions), or
            - length `2j ≥ 4`: there are exactly **2** "unbreakable" pavings (one interlocking pattern and its mirror
              image).

            So `f(n) = 3f(n-2) + 2(f(n-4) + f(n-6) + … + f(0))`. Subtracting the same identity for `n - 2` makes the
            tail cancel: **`f(n) = 4f(n-2) - f(n-4)`**, with `f(0) = 1`, `f(2) = 3` (then 11, 41, 153, …).

            With `n` up to 10^18 we can't iterate. Write `g(k) = f(2k)`; then
            `[g(k), g(k-1)] = M · [g(k-1), g(k-2)]` with `M = [[4, -1], [1, 0]]`, so
            `[g(k), g(k-1)] = M^(k-1) · [3, 1]`. **Fast matrix exponentiation** computes `M^(k-1)` in O(log k) 2×2
            multiplications, all mod p.

            Each query is O(log n). Traps: the `-1` entry must be stored as `p - 1` (or the result fixed with
            `+ p`) so nothing goes negative mod p; and multiply in 64-bit, since two residues near 10^9 overflow
            32-bit.
        """,
        complexity="O(log n) per query",
        starter={
            "python": """
                import sys


                def solve(n: int) -> int:
                    # Return the number of 1x2 domino tilings of a 3 x n strip, mod 1e9+7.
                    return 0


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    print("\\n".join(str(solve(int(x))) for x in data[1 : 1 + q]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the number of 1x2 domino tilings of a 3 x n strip, mod 1e9+7.
                long long solve(long long n) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    while (q--) {
                        long long n;
                        cin >> n;
                        cout << solve(n) << '\\n';
                    }
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the number of 1x2 domino tilings of a 3 x n strip, mod 1e9+7.
                    static long solve(long n) {
                        return 0;
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        int q = Integer.parseInt(br.readLine().trim());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(solve(Long.parseLong(br.readLine().trim()))).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys

                MOD = 10**9 + 7


                def mat_mul(A: list[list[int]], B: list[list[int]]) -> list[list[int]]:
                    return [
                        [(A[0][0] * B[0][0] + A[0][1] * B[1][0]) % MOD, (A[0][0] * B[0][1] + A[0][1] * B[1][1]) % MOD],
                        [(A[1][0] * B[0][0] + A[1][1] * B[1][0]) % MOD, (A[1][0] * B[0][1] + A[1][1] * B[1][1]) % MOD],
                    ]


                def solve(n: int) -> int:
                    if n % 2:
                        return 0
                    k = n // 2  # g(k) = f(2k): g(0) = 1, g(1) = 3, g(k) = 4 g(k-1) - g(k-2)
                    e = k - 1
                    result = [[1, 0], [0, 1]]
                    base = [[4, MOD - 1], [1, 0]]
                    while e:
                        if e & 1:
                            result = mat_mul(result, base)
                        base = mat_mul(base, base)
                        e >>= 1
                    return (result[0][0] * 3 + result[0][1] * 1) % MOD


                def main() -> None:
                    data = sys.stdin.read().split()
                    q = int(data[0])
                    print("\\n".join(str(solve(int(x))) for x in data[1 : 1 + q]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                const long long MOD = 1000000007;
                using Mat = array<array<long long, 2>, 2>;

                Mat mul(const Mat& A, const Mat& B) {
                    Mat C{};
                    for (int i = 0; i < 2; i++)
                        for (int j = 0; j < 2; j++)
                            C[i][j] = (A[i][0] * B[0][j] + A[i][1] * B[1][j]) % MOD;
                    return C;
                }

                long long solve(long long n) {
                    if (n % 2) return 0;
                    long long e = n / 2 - 1;
                    Mat result = {{{1, 0}, {0, 1}}}, base = {{{4, MOD - 1}, {1, 0}}};
                    for (; e > 0; e >>= 1) {
                        if (e & 1) result = mul(result, base);
                        base = mul(base, base);
                    }
                    return (result[0][0] * 3 + result[0][1]) % MOD;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int q;
                    cin >> q;
                    while (q--) {
                        long long n;
                        cin >> n;
                        cout << solve(n) << '\\n';
                    }
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static final long MOD = 1_000_000_007L;

                    static long[][] mul(long[][] A, long[][] B) {
                        long[][] C = new long[2][2];
                        for (int i = 0; i < 2; i++)
                            for (int j = 0; j < 2; j++)
                                C[i][j] = (A[i][0] * B[0][j] + A[i][1] * B[1][j]) % MOD;
                        return C;
                    }

                    static long solve(long n) {
                        if (n % 2 == 1) return 0;
                        long e = n / 2 - 1;
                        long[][] result = {{1, 0}, {0, 1}}, base = {{4, MOD - 1}, {1, 0}};
                        for (; e > 0; e >>= 1) {
                            if ((e & 1) == 1) result = mul(result, base);
                            base = mul(base, base);
                        }
                        return (result[0][0] * 3 + result[0][1]) % MOD;
                    }

                    public static void main(String[] args) throws IOException {
                        BufferedReader br = new BufferedReader(new InputStreamReader(System.in));
                        int q = Integer.parseInt(br.readLine().trim());
                        StringBuilder sb = new StringBuilder();
                        for (int i = 0; i < q; i++) sb.append(solve(Long.parseLong(br.readLine().trim()))).append('\\n');
                        System.out.print(sb);
                    }
                }
            """,
        },
        tests=[
            "3\n2\n4\n3",
            "2\n6\n8",
            "1\n1",
            "1\n1000000000000000000",
            "4\n10\n12\n30\n31",
            "1\n999999999999999999",
            "2\n100\n1000",
            "3\n14\n16\n18",
        ],
        big=_tiling_big,
    ),
    # ------------------------------------------------------------------ longest increasing path in grid
    problem(
        id="cp-grid-longest-rising-trek",
        title="Longest uphill trek on a height map",
        difficulty="easy",
        track="cp",
        patterns=["dp", "matrix", "sorting", "dfs"],
        related=["cp-gr-dag", "cp-dp-classic"],
        statement="""
            A trekking map of the Western Ghats is a grid of `n` rows and `m` columns; each cell has a height. A trek
            starts at any cell and moves up, down, left or right, one cell at a time, and every step must go to a
            **strictly higher** cell.

            Print the largest number of cells a trek can visit (a trek of a single cell counts as 1).
        """,
        input_format="The first line has `n` and `m`. Each of the next `n` lines has `m` integers: the heights.",
        output_format="Print the length of the longest strictly rising trek, counted in cells.",
        constraints=["1 ≤ n, m ≤ 200", "-10^9 ≤ height ≤ 10^9"],
        hints=[
            "Strictly rising steps can never come back to a cell, so the moves form a DAG and \"longest path\" is easy here.",
            "Let `best[c]` be the longest trek **ending** at cell `c`. It is 1 plus the best of its strictly lower neighbours.",
            "Compute `best` in order of increasing height (sort the cells), so every lower neighbour is done first. This avoids memoised recursion, which can go 40,000 levels deep.",
        ],
        approach="""
            Draw an arrow from each cell to every neighbour that is **strictly higher**. Heights strictly increase
            along arrows, so there are no cycles: the grid becomes a **DAG**, and the longest trek is the longest
            path in it.

            Let `best[c]` be the longest trek **ending** at cell `c`:

            `best[c] = 1 + max(best[nb])` over neighbours `nb` with `height[nb] < height[c]` (or 1 if there are none).

            Every lower neighbour must be computed first. Sorting the cells by height gives a valid order (a
            topological order of the DAG); equal heights never point at each other, so their relative order doesn't
            matter. The answer is the largest `best[c]`.

            The popular alternative is a memoised DFS (`dfs(c) = 1 + max dfs(higher neighbour)`). It is the same DP,
            but a "snake" map can make the recursion 40,000 deep, which crashes Python and can crash Java, so the
            sorted order is safer.

            Sorting costs O(nm log(nm)) and the DP O(nm): about 40,000 cells × 4 neighbours here.

            Trap: steps must be **strictly** higher; using `≤` would let a trek walk along a flat plateau forever.
        """,
        complexity="O(nm log(nm)) time, O(nm) space",
        starter={
            "python": """
                import sys


                def solve(h: list[list[int]]) -> int:
                    # Return the most cells on a path where every step goes to a strictly higher neighbour.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + n * m]))
                    print(solve([nums[i * m : (i + 1) * m] for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the most cells on a path where every step goes to a strictly higher neighbour.
                int solve(const vector<vector<int>>& h) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<vector<int>> h(n, vector<int>(m));
                    for (auto& row : h)
                        for (auto& x : row) cin >> x;
                    cout << solve(h) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the most cells on a path where every step goes to a strictly higher neighbour.
                    static int solve(int[][] h) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] h = new int[n][m];
                        for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) h[i][j] = ni();
                        System.out.println(solve(h));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys


                def solve(h: list[list[int]]) -> int:
                    n, m = len(h), len(h[0])
                    flat = [x for row in h for x in row]
                    best = [1] * (n * m)
                    for c in sorted(range(n * m), key=flat.__getitem__):  # lower cells first
                        r, col = divmod(c, m)
                        hc, b = flat[c], best[c]
                        for nb, ok in ((c - m, r > 0), (c + m, r < n - 1), (c - 1, col > 0), (c + 1, col < m - 1)):
                            if ok and flat[nb] < hc and best[nb] + 1 > b:
                                b = best[nb] + 1
                        best[c] = b
                    return max(best)


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    nums = list(map(int, data[2 : 2 + n * m]))
                    print(solve([nums[i * m : (i + 1) * m] for i in range(n)]))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                int solve(const vector<vector<int>>& h) {
                    int n = h.size(), m = h[0].size();
                    vector<int> order(n * m);
                    iota(order.begin(), order.end(), 0);
                    sort(order.begin(), order.end(), [&](int a, int b) { return h[a / m][a % m] < h[b / m][b % m]; });
                    vector<int> best(n * m, 1);
                    const int dr[] = {-1, 1, 0, 0}, dc[] = {0, 0, -1, 1};
                    int ans = 1;
                    for (int c : order) {
                        int r = c / m, col = c % m;
                        for (int k = 0; k < 4; k++) {
                            int nr = r + dr[k], nc = col + dc[k];
                            if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                            if (h[nr][nc] < h[r][col]) best[c] = max(best[c], best[nr * m + nc] + 1);
                        }
                        ans = max(ans, best[c]);
                    }
                    return ans;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<vector<int>> h(n, vector<int>(m));
                    for (auto& row : h)
                        for (auto& x : row) cin >> x;
                    cout << solve(h) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static int solve(int[][] h) {
                        int n = h.length, m = h[0].length, total = n * m;
                        long[] keyed = new long[total];  // height shifted to be non-negative, then the cell index
                        for (int c = 0; c < total; c++) keyed[c] = ((long) h[c / m][c % m] + (1L << 31)) * total + c;
                        Arrays.sort(keyed);
                        int[] best = new int[total];
                        int[] dr = {-1, 1, 0, 0}, dc = {0, 0, -1, 1};
                        int ans = 1;
                        for (long key : keyed) {
                            int c = (int) (key % total), r = c / m, col = c % m;
                            best[c] = 1;
                            for (int k = 0; k < 4; k++) {
                                int nr = r + dr[k], nc = col + dc[k];
                                if (nr < 0 || nr >= n || nc < 0 || nc >= m) continue;
                                if (h[nr][nc] < h[r][col]) best[c] = Math.max(best[c], best[nr * m + nc] + 1);
                            }
                            ans = Math.max(ans, best[c]);
                        }
                        return ans;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni(), m = ni();
                        int[][] h = new int[n][m];
                        for (int i = 0; i < n; i++) for (int j = 0; j < m; j++) h[i][j] = ni();
                        System.out.println(solve(h));
                    }
                }
            """,
        },
        tests=[
            "3 3\n9 9 4\n6 6 8\n2 1 1",
            "3 3\n1 2 3\n8 9 4\n7 6 5",
            "1 1\n5",
            "2 2\n7 7\n7 7",
            "1 5\n1 2 3 4 5",
            "3 3\n3 4 5\n3 2 6\n2 2 1",
            "2 3\n-1000000000 5 2\n4 3 1000000000",
            "4 1\n4\n3\n3\n1",
        ],
        big=_trail_big,
    ),
    # ------------------------------------------------------------------ meet in the middle
    problem(
        id="cp-meet-middle-exact-bill-subsets",
        title="Bills that add up to an exact amount",
        difficulty="hard",
        track="cp",
        patterns=["meet-in-the-middle", "hashing", "sorting", "bitmask"],
        related=["cp-gs-meet-middle"],
        statement="""
            An accountant has `n` unpaid bills with amounts `a_1 … a_n` rupees. A cheque for exactly `S` rupees has
            arrived, and she wants to know in how many ways it could be settling bills: count the **subsets** of the
            bills whose amounts add up to exactly `S`.

            Bills are different even when their amounts are equal. The empty subset counts when `S = 0`.
        """,
        input_format="The first line has `n` and `S`. The second line has `a_1 … a_n`.",
        output_format="Print the number of subsets.",
        constraints=["1 ≤ n ≤ 40", "1 ≤ a_i ≤ 10^9", "0 ≤ S ≤ 4·10^10", "the answer can be close to 2^40, so use 64-bit integers"],
        hints=[
            "All 2^40 ≈ 10^12 subsets is too many, and the amounts are too large for a DP over sums.",
            "Split the bills into two halves of about 20. Each half has only about 10^6 subsets. A good subset is a subset `A` of the first half plus a subset `B` of the second with `sum(A) + sum(B) = S`.",
            "List all subset sums of each half. For each sum `x` of the second half, add how many first-half sums equal `S - x` (a hash map of counts, or sort both lists and walk two pointers).",
        ],
        approach="""
            **Meet in the middle.** Split the bills into a left half (`n/2` bills) and a right half. Any subset is
            a left part plus a right part, and its sum is `sum(left) + sum(right)`.

            1. Enumerate all subset sums of each half. With 20 bills that's 2^20 ≈ 10^6 sums per half; build them
               by doubling: start with `[0]`, and for each bill append `x + bill` for every sum `x` so far.
            2. Count pairs `(x, y)` with `x` from the left list, `y` from the right list and `x + y = S`.
               - **Hash map**: count how often each left sum occurs, then add `count[S - y]` for every right sum.
               - **Sort + two pointers**: sort both lists, walk one upward and the other downward, and when
                 `x + y = S`, multiply the sizes of the two runs of equal values.

            Every subset is counted exactly once, as the pair of its two halves. Time is
            **O(2^(n/2) · n/2)** to generate (plus sorting), about 2·10^7 here, instead of 2^40.

            Traps: the answer reaches about 10^11 for equal small amounts (e.g. 40 bills of 1 with `S = 20` gives
            `C(40, 20)`), so use 64-bit counts; with two pointers, multiply run lengths when values repeat instead of
            counting one pair; and sums go up to 4·10^10, beyond 32-bit.
        """,
        complexity="O(2^(n/2) · n) time, O(2^(n/2)) space",
        starter={
            "python": """
                import sys


                def solve(a: list[int], S: int) -> int:
                    # Return the number of subsets of a whose sum is exactly S.
                    return 0


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, S = int(data[0]), int(data[1])
                    print(solve([int(x) for x in data[2 : 2 + n]], S))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                // Return the number of subsets of a whose sum is exactly S.
                long long solve(const vector<long long>& a, long long S) {
                    return 0;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long S;
                    cin >> n >> S;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    cout << solve(a, S) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    // Return the number of subsets of a whose sum is exactly S.
                    static long solve(long[] a, long S) {
                        return 0;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        in.nextToken();
                        long S = (long) in.nval;
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        System.out.println(solve(a, S));
                    }
                }
            """,
        },
        solution={
            "python": """
                import sys
                from collections import Counter


                def subset_sums(items: list[int]) -> list[int]:
                    sums = [0]
                    for x in items:
                        sums += [s + x for s in sums]
                    return sums


                def solve(a: list[int], S: int) -> int:
                    half = len(a) // 2
                    left = Counter(subset_sums(a[:half]))
                    return sum(left.get(S - y, 0) for y in subset_sums(a[half:]))


                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, S = int(data[0]), int(data[1])
                    print(solve([int(x) for x in data[2 : 2 + n]], S))


                main()
            """,
            "cpp": """
                #include <bits/stdc++.h>
                using namespace std;

                vector<long long> subsetSums(const vector<long long>& items) {
                    vector<long long> sums = {0};
                    for (long long x : items) {
                        int k = sums.size();
                        for (int i = 0; i < k; i++) sums.push_back(sums[i] + x);
                    }
                    sort(sums.begin(), sums.end());
                    return sums;
                }

                long long solve(const vector<long long>& a, long long S) {
                    int half = a.size() / 2;
                    vector<long long> L = subsetSums({a.begin(), a.begin() + half});
                    vector<long long> R = subsetSums({a.begin() + half, a.end()});
                    long long count = 0;
                    int i = 0, j = (int)R.size() - 1;
                    while (i < (int)L.size() && j >= 0) {
                        long long s = L[i] + R[j];
                        if (s < S) i++;
                        else if (s > S) j--;
                        else {
                            long long runL = 0, runR = 0, x = L[i], y = R[j];
                            while (i < (int)L.size() && L[i] == x) i++, runL++;
                            while (j >= 0 && R[j] == y) j--, runR++;
                            count += runL * runR;
                        }
                    }
                    return count;
                }

                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long S;
                    cin >> n >> S;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    cout << solve(a, S) << '\\n';
                }
            """,
            "java": """
                import java.io.*;
                import java.util.*;

                public class Main {
                    static long[] subsetSums(long[] a, int from, int to) {
                        long[] sums = new long[1 << (to - from)];
                        int k = 1;
                        for (int t = from; t < to; t++) {
                            for (int i = 0; i < k; i++) sums[k + i] = sums[i] + a[t];
                            k *= 2;
                        }
                        Arrays.sort(sums);
                        return sums;
                    }

                    static long solve(long[] a, long S) {
                        int half = a.length / 2;
                        long[] L = subsetSums(a, 0, half), R = subsetSums(a, half, a.length);
                        long count = 0;
                        int i = 0, j = R.length - 1;
                        while (i < L.length && j >= 0) {
                            long s = L[i] + R[j];
                            if (s < S) i++;
                            else if (s > S) j--;
                            else {
                                long runL = 0, runR = 0, x = L[i], y = R[j];
                                while (i < L.length && L[i] == x) {
                                    i++;
                                    runL++;
                                }
                                while (j >= 0 && R[j] == y) {
                                    j--;
                                    runR++;
                                }
                                count += runL * runR;
                            }
                        }
                        return count;
                    }
                """ + JAVA_IO + """
                    public static void main(String[] args) throws IOException {
                        int n = ni();
                        in.nextToken();
                        long S = (long) in.nval;
                        long[] a = new long[n];
                        for (int i = 0; i < n; i++) a[i] = ni();
                        System.out.println(solve(a, S));
                    }
                }
            """,
        },
        tests=[
            "4 5\n1 2 3 4",
            "5 6\n2 2 2 2 2",
            "3 0\n1 2 3",
            "1 7\n7",
            "3 100\n1 2 3",
            "40 20\n" + " ".join(["1"] * 40),
            "6 1000000000\n500000000 500000000 500000000 1 999999999 1000000000",
            "2 3\n1 2",
            "1 0\n5",
            "40 40000000000\n" + " ".join(["1000000000"] * 40),
        ],
        big=_mitm_big,
    ),
]

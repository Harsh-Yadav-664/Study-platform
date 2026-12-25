"""Classic dynamic programming: stairs, robbers, coins, grids, decoding, word splits and LCS."""
from __future__ import annotations

import random
import textwrap

from plib import code, md, problem

JAVA_IO = r"""
static BufferedReader br = new BufferedReader(new InputStreamReader(System.in), 1 << 16);
static StringTokenizer st;

static String next() throws IOException {
    while (st == null || !st.hasMoreTokens()) st = new StringTokenizer(br.readLine());
    return st.nextToken();
}

static int nextInt() throws IOException {
    return Integer.parseInt(next());
}

static long nextLong() throws IOException {
    return Long.parseLong(next());
}
"""


def _fill(tpl: str, fn: str) -> str:
    """Put the function `fn` where the template has a line `@FN`, and the Java reader where it has `@IO`."""
    out = []
    for line in textwrap.dedent(tpl).strip("\n").split("\n"):
        tag = line.strip()
        if tag in ("@FN", "@IO"):
            ind = line[: len(line) - len(line.lstrip())]
            body = textwrap.dedent(fn if tag == "@FN" else JAVA_IO).strip("\n")
            out += [ind + x if x.strip() else "" for x in body.split("\n")]
        else:
            out.append(line)
    return "\n".join(out)


def _langs(py: tuple[str, str, str], cpp: tuple[str, str, str], java: tuple[str, str, str]) -> dict:
    """Each tuple is (program template, starter function, solution function)."""
    langs = {"python": py, "cpp": cpp, "java": java}
    return {
        "starter": {k: _fill(t, s) for k, (t, s, _) in langs.items()},
        "solution": {k: _fill(t, f) for k, (t, _, f) in langs.items()},
    }


def _rand_line(seed: int, n: int, lo: int, hi: int) -> str:
    rnd = random.Random(seed)
    return " ".join(str(rnd.randint(lo, hi)) for _ in range(n))


# ---------------------------------------------------------------- big inputs

def _stairs_big():
    return ["1000000", "999983"]


def _street_big():
    return [f"45000\n{_rand_line(1101, 45000, 0, 10**5)}", f"25000\n{_rand_line(1111, 25000, 10**8, 10**9)}"]


def _ring_big():
    return [f"45000\n{_rand_line(1102, 45000, 0, 10**5)}", f"24999\n{' '.join(['1000000000'] * 24999)}"]


def _fewest_big():
    rnd = random.Random(1103)
    coins = rnd.sample(range(37, 10001), 100)
    evens = [2 * x for x in rnd.sample(range(1, 5001), 100)]
    return [f"100 10000\n{' '.join(map(str, coins))}", f"100 9999\n{' '.join(map(str, evens))}"]


def _combos_big():
    rnd = random.Random(1104)
    coins = sorted(rnd.sample(range(1, 2001), 49) + [1])
    return [f"50 50000\n{' '.join(map(str, coins))}"]


def _rocks_big():
    rnd = random.Random(1105)
    rows = []
    for r in range(500):
        rows.append("".join("#" if rnd.random() < 0.08 and (r, c) not in ((0, 0), (499, 499)) else "." for c in range(500)))
    return ["500 500\n" + "\n".join(rows), "500 500\n" + "\n".join(["." * 500] * 500)]


def _walk_big():
    rnd = random.Random(1106)
    rows = [" ".join(str(rnd.randint(0, 99)) for _ in range(300)) for _ in range(300)]
    return ["300 300\n" + "\n".join(rows)]


def _decode_big():
    rnd = random.Random(1107)
    a = "".join(rnd.choice("1112226") for _ in range(100000))
    b = "".join(rnd.choice("0123456789") for _ in range(100000))
    return [a, "1" + b[1:]]


def _wordsplit_big():
    rnd = random.Random(1108)
    trap = "a" * 5000 + "b"
    trap_words = ["a" * k for k in range(1, 21)]
    letters = "abcdefghij"
    vocab = sorted({"".join(rnd.choice(letters) for _ in range(rnd.randint(1, 20))) for _ in range(1000)})[:1000]
    s, parts = "", []
    while len(s) < 4980:
        w = rnd.choice(vocab)
        parts.append(w)
        s += w
    return [
        f"{trap}\n{len(trap_words)}\n{' '.join(trap_words)}",
        f"{s}\n{len(vocab)}\n{' '.join(vocab)}",
    ]


def _lcs_big():
    rnd = random.Random(1109)
    a = "".join(rnd.choice("abcd") for _ in range(1000))
    b = "".join(rnd.choice("abcd") for _ in range(1000))
    return [f"{a}\n{b}"]


# ---------------------------------------------------------------- shared program templates

# Read n, then n numbers; call best(values); print one number.
PY_ARRAY = r"""
    import sys


    @FN


    def main() -> None:
        data = sys.stdin.read().split()
        n = int(data[0])
        values = [int(x) for x in data[1 : 1 + n]]
        print(best(values))


    main()
"""

CPP_ARRAY = r"""
    #include <bits/stdc++.h>
    using namespace std;

    @FN

    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int n;
        cin >> n;
        vector<long long> values(n);
        for (auto& v : values) cin >> v;
        cout << best(values) << '\n';
    }
"""

JAVA_ARRAY = r"""
    import java.io.*;
    import java.util.*;

    public class Main {
        @IO

        @FN

        public static void main(String[] args) throws IOException {
            int n = nextInt();
            long[] values = new long[n];
            for (int i = 0; i < n; i++) values[i] = nextLong();
            System.out.println(best(values));
        }
    }
"""

# Read k and amount, then k coins; call solve(coins, amount); print one number.
PY_COINS = r"""
    import sys


    @FN


    def main() -> None:
        data = sys.stdin.read().split()
        k, amount = int(data[0]), int(data[1])
        coins = [int(x) for x in data[2 : 2 + k]]
        print(solve(coins, amount))


    main()
"""

CPP_COINS = r"""
    #include <bits/stdc++.h>
    using namespace std;

    @FN

    int main() {
        ios::sync_with_stdio(false);
        cin.tie(nullptr);
        int k, amount;
        cin >> k >> amount;
        vector<int> coins(k);
        for (auto& c : coins) cin >> c;
        cout << solve(coins, amount) << '\n';
    }
"""

JAVA_COINS = r"""
    import java.io.*;
    import java.util.*;

    public class Main {
        @IO

        @FN

        public static void main(String[] args) throws IOException {
            int k = nextInt();
            int amount = nextInt();
            int[] coins = new int[k];
            for (int i = 0; i < k; i++) coins[i] = nextInt();
            System.out.println(solve(coins, amount));
        }
    }
"""

MOD_NOTE = "Print the answer modulo `1 000 000 007`."

PROBLEMS = [
    # ------------------------------------------------------------ 1
    problem(
        id="footbridge-step-ways",
        title="Ways up the footbridge",
        difficulty="easy",
        track="dsa",
        patterns=["dp", "math"],
        related=["algo-dp-intro", "algo-dp-1d"],
        statement="""
            The footbridge at a railway station has `n` steps. Meera climbs it every morning, and with each stride
            she goes up either **one step or two steps**. To keep things interesting she wants to use a different
            sequence of strides every day.

            How many different stride sequences take her from the ground to exactly the top step? Two sequences are
            different if they differ in at least one stride (so `1 2` and `2 1` are different).

            The number grows very fast, so print it modulo `1 000 000 007`.
        """,
        input_format="A single integer `n`.",
        output_format="Print the number of stride sequences modulo `1 000 000 007`.",
        constraints=["1 ≤ n ≤ 10^6"],
        hints=[
            "Think about her **last** stride onto the top step. It was either a 1 or a 2.",
            "If `ways[i]` counts sequences reaching step `i`, then `ways[i]` depends only on `ways[i-1]` and `ways[i-2]`.",
            "`ways[i] = ways[i-1] + ways[i-2]` with `ways[0] = ways[1] = 1`. You only ever need the last two values.",
        ],
        approach="""
            Every sequence that ends on step `i` has a last stride. If it was a 1-stride, what came before is any
            sequence ending on step `i-1`; if it was a 2-stride, any sequence ending on step `i-2`. These two groups
            don't overlap and together cover everything, so

            `ways[i] = ways[i-1] + ways[i-2]`, with `ways[0] = 1` (the empty climb) and `ways[1] = 1`.

            That is the Fibonacci recurrence. Plain recursion recomputes the same steps again and again and takes
            exponential time; filling the values **from the bottom up** takes one addition per step. Since each value
            needs only the previous two, two variables are enough: **O(n) time, O(1) space**.

            Take the modulo after every addition. In C++ and Java the sum of two values below `10^9+7` still fits in
            a 32-bit signed int only barely, so use 64-bit numbers to be safe. A common slip is starting with
            `ways[1] = 1, ways[2] = 1`: there are two ways to climb two steps (`1 1` and `2`).
        """,
        complexity="O(n) time, O(1) space",
        **_langs(
            py=(
                r"""
                    import sys

                    MOD = 1_000_000_007


                    @FN


                    def main() -> None:
                        n = int(sys.stdin.read().split()[0])
                        print(count_ways(n))


                    main()
                """,
                r"""
                    def count_ways(n: int) -> int:
                        # Return the number of 1/2-stride sequences that reach step n, modulo MOD.
                        return 0
                """,
                r"""
                    def count_ways(n: int) -> int:
                        before, current = 1, 1  # ways to reach step 0 and step 1
                        for _ in range(n - 1):
                            before, current = current, (before + current) % MOD
                        return current
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    const long long MOD = 1'000'000'007LL;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        int n;
                        cin >> n;
                        cout << countWays(n) << '\n';
                    }
                """,
                r"""
                    // Return the number of 1/2-stride sequences that reach step n, modulo MOD.
                    long long countWays(int n) {
                        return 0;
                    }
                """,
                r"""
                    long long countWays(int n) {
                        long long before = 1, current = 1;  // ways to reach step 0 and step 1
                        for (int i = 2; i <= n; i++) {
                            long long next = (before + current) % MOD;
                            before = current;
                            current = next;
                        }
                        return current;
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        static final long MOD = 1_000_000_007L;

                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            int n = nextInt();
                            System.out.println(countWays(n));
                        }
                    }
                """,
                r"""
                    // Return the number of 1/2-stride sequences that reach step n, modulo MOD.
                    static long countWays(int n) {
                        return 0;
                    }
                """,
                r"""
                    static long countWays(int n) {
                        long before = 1, current = 1; // ways to reach step 0 and step 1
                        for (int i = 2; i <= n; i++) {
                            long next = (before + current) % MOD;
                            before = current;
                            current = next;
                        }
                        return current;
                    }
                """,
            ),
        ),
        tests=["4", "6", "1", "2", "3", "30", "50", "100", "12345"],
        big=_stairs_big,
    ),
    # ------------------------------------------------------------ 2
    problem(
        id="donation-drive-no-neighbours",
        title="Donation drive without knocking on neighbours",
        difficulty="easy",
        track="dsa",
        patterns=["dp"],
        related=["algo-dp-1d"],
        statement="""
            A college club is collecting donations along one straight lane of `n` houses. From a survey they know
            house `i` would give `a[i]` rupees. But neighbours chat: if the club knocks on two **adjacent** houses on
            the same evening, the second one hears about it and refuses, so the club never knocks on two houses next
            to each other.

            Choose a set of houses, no two adjacent, with the largest total donation. Print that total. Knocking on no
            house at all (total 0) is allowed.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]`.",
        output_format="Print the largest possible total.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ a[i] ≤ 10^9 (the total can exceed 32-bit range)"],
        hints=[
            "Greedy picks like \"every other house\" or \"always the biggest\" fail. Try `5 1 1 5`.",
            "Walk left to right. For the best total using houses `0..i`, house `i` is either skipped or taken.",
            "`best[i] = max(best[i-1], best[i-2] + a[i])`. Keep just two running values.",
        ],
        approach="""
            Let `best[i]` be the largest total using only houses `0..i`. Look at house `i`:

            - **skip it**: the answer is `best[i-1]`;
            - **take it**: house `i-1` is forbidden, so the answer is `best[i-2] + a[i]`.

            Every valid choice falls into exactly one case, and each case is optimal on its own prefix, so
            `best[i] = max(best[i-1], best[i-2] + a[i])` with `best[-1] = best[-2] = 0`.

            Only the previous two values are ever used, so two variables replace the whole table: **O(n) time,
            O(1) space**.

            Traps: the alternating patterns (all even positions or all odd positions) are not always best — in
            `5 1 1 5` the answer takes the two ends. And the total can reach `10^14`, so use 64-bit integers in C++ and
            Java.
        """,
        complexity="O(n) time, O(1) space",
        **_langs(
            py=(
                PY_ARRAY,
                r"""
                    def best(values: list[int]) -> int:
                        # Return the largest total of values with no two chosen positions adjacent.
                        return 0
                """,
                r"""
                    def best(values: list[int]) -> int:
                        two_back, one_back = 0, 0
                        for x in values:
                            two_back, one_back = one_back, max(one_back, two_back + x)
                        return one_back
                """,
            ),
            cpp=(
                CPP_ARRAY,
                r"""
                    // Return the largest total of values with no two chosen positions adjacent.
                    long long best(const vector<long long>& values) {
                        return 0;
                    }
                """,
                r"""
                    long long best(const vector<long long>& values) {
                        long long twoBack = 0, oneBack = 0;
                        for (long long x : values) {
                            long long cur = max(oneBack, twoBack + x);
                            twoBack = oneBack;
                            oneBack = cur;
                        }
                        return oneBack;
                    }
                """,
            ),
            java=(
                JAVA_ARRAY,
                r"""
                    // Return the largest total of values with no two chosen positions adjacent.
                    static long best(long[] values) {
                        return 0;
                    }
                """,
                r"""
                    static long best(long[] values) {
                        long twoBack = 0, oneBack = 0;
                        for (long x : values) {
                            long cur = Math.max(oneBack, twoBack + x);
                            twoBack = oneBack;
                            oneBack = cur;
                        }
                        return oneBack;
                    }
                """,
            ),
        ),
        tests=[
            "5\n4 1 2 9 3",
            "4\n5 1 1 5",
            "1\n8",
            "2\n3 3",
            "3\n0 0 0",
            "6\n10 1 1 10 1 1",
            "7\n1 1000000000 1 1000000000 1 1000000000 1",
            "8\n2 9 4 1 1 7 3 6",
        ],
        big=_street_big,
    ),
    # ------------------------------------------------------------ 3
    problem(
        id="ring-colony-donation-drive",
        title="Donation drive around a ring road",
        difficulty="medium",
        track="dsa",
        patterns=["dp"],
        related=["algo-dp-1d"],
        statement="""
            The same club now visits a housing colony built around a **circular** road. There are `n` houses in a
            ring, house `i` would give `a[i]` rupees, and house `n-1` is next door to house `0`.

            As before, the club never knocks on two adjacent houses on the same evening. Find the largest total
            donation. Choosing no house is allowed. With a single house, it has no neighbour and can be chosen.
        """,
        input_format="The first line has `n`. The second line has `n` integers `a[0] … a[n-1]` in ring order.",
        output_format="Print the largest possible total.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ a[i] ≤ 10^9"],
        hints=[
            "The only new rule compared to a straight lane is that house 0 and house `n-1` can't both be chosen.",
            "So at least one of them is left out. What if you simply decide which one?",
            "Solve the straight-lane problem twice — on houses `0..n-2` and on `1..n-1` — and take the larger. Handle `n = 1` on its own.",
        ],
        approach="""
            On a straight lane the classic recurrence `best = max(skip, take)` works. The ring adds exactly one extra
            conflict: the first and last house are neighbours. Any valid choice leaves out **house 0 or house n-1**
            (or both).

            - If house `n-1` is left out, the problem is a straight lane on houses `0..n-2`.
            - If house `0` is left out, it is a straight lane on houses `1..n-1`.

            Every valid ring choice is valid in at least one of these lanes, and every lane choice is valid on the
            ring, so the answer is the maximum of the two lane answers. Each lane is solved in one pass with two
            running values: **O(n) time, O(1) space**.

            Edge case: with `n = 1` both lanes are empty, but the lone house has no neighbour, so the answer is
            `a[0]`. A common bug is to run the lane DP on the full ring and then "fix" it by subtracting, which does
            not work. Use 64-bit totals.
        """,
        complexity="O(n) time, O(1) space",
        **_langs(
            py=(
                PY_ARRAY,
                r"""
                    def best(values: list[int]) -> int:
                        # Return the largest total with no two chosen houses adjacent on the ring.
                        return 0
                """,
                r"""
                    def lane(values: list[int], lo: int, hi: int) -> int:
                        two_back, one_back = 0, 0
                        for i in range(lo, hi):
                            two_back, one_back = one_back, max(one_back, two_back + values[i])
                        return one_back


                    def best(values: list[int]) -> int:
                        n = len(values)
                        if n == 1:
                            return values[0]
                        return max(lane(values, 0, n - 1), lane(values, 1, n))
                """,
            ),
            cpp=(
                CPP_ARRAY,
                r"""
                    // Return the largest total with no two chosen houses adjacent on the ring.
                    long long best(const vector<long long>& values) {
                        return 0;
                    }
                """,
                r"""
                    long long lane(const vector<long long>& v, int lo, int hi) {
                        long long twoBack = 0, oneBack = 0;
                        for (int i = lo; i < hi; i++) {
                            long long cur = max(oneBack, twoBack + v[i]);
                            twoBack = oneBack;
                            oneBack = cur;
                        }
                        return oneBack;
                    }

                    long long best(const vector<long long>& values) {
                        int n = values.size();
                        if (n == 1) return values[0];
                        return max(lane(values, 0, n - 1), lane(values, 1, n));
                    }
                """,
            ),
            java=(
                JAVA_ARRAY,
                r"""
                    // Return the largest total with no two chosen houses adjacent on the ring.
                    static long best(long[] values) {
                        return 0;
                    }
                """,
                r"""
                    static long lane(long[] v, int lo, int hi) {
                        long twoBack = 0, oneBack = 0;
                        for (int i = lo; i < hi; i++) {
                            long cur = Math.max(oneBack, twoBack + v[i]);
                            twoBack = oneBack;
                            oneBack = cur;
                        }
                        return oneBack;
                    }

                    static long best(long[] values) {
                        int n = values.length;
                        if (n == 1) return values[0];
                        return Math.max(lane(values, 0, n - 1), lane(values, 1, n));
                    }
                """,
            ),
        ),
        tests=[
            "5\n6 2 3 8 1",
            "3\n7 4 7",
            "1\n9",
            "2\n4 6",
            "6\n1 1 1 1 1 1",
            "5\n0 0 0 0 0",
            "4\n100 1 1 100",
            "7\n3 8 2 9 4 1 6",
            "3\n1000000000 1000000000 1000000000",
        ],
        big=_ring_big,
    ),
    # ------------------------------------------------------------ 4
    problem(
        id="ticket-machine-fewest-coins",
        title="Fewest coins for the ticket machine",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "knapsack"],
        related=["algo-dp-knapsack", "algo-dp-1d"],
        statement="""
            A metro ticket machine only accepts coins and gives no change. You have an unlimited supply of coins in
            `k` denominations and need to pay **exactly** `amount` rupees.

            Print the smallest number of coins that adds up to `amount`, or `-1` if it can't be done. Paying `0`
            needs zero coins.
        """,
        input_format="The first line has `k` and `amount`. The second line has the `k` denominations.",
        output_format="Print the fewest number of coins, or `-1`.",
        constraints=["1 ≤ k ≤ 100", "1 ≤ denomination ≤ 10^4", "0 ≤ amount ≤ 10^4"],
        hints=[
            "Always taking the biggest coin that fits is not safe. Try coins `1 6 9` and amount `12`.",
            "Let `fewest[v]` be the answer for amount `v`. The last coin used was some denomination `c`.",
            "`fewest[v] = 1 + min(fewest[v - c])` over coins `c ≤ v`, with `fewest[0] = 0` and \"impossible\" as infinity.",
        ],
        approach="""
            Define `fewest[v]` as the minimum number of coins summing to exactly `v`. In any optimal payment of `v`,
            remove one coin `c`: what remains is a payment of `v - c`, and it must itself be optimal (otherwise we
            could swap in a better one). So

            `fewest[v] = 1 + min over coins c ≤ v of fewest[v - c]`, with `fewest[0] = 0`.

            Fill the table for `v = 0, 1, …, amount`, using a large sentinel for "unreachable", and print `-1` if
            `fewest[amount]` is still the sentinel. Looping coins on the outside and amounts on the inside (upwards)
            gives the same result, because each coin may be reused.

            There are `amount + 1` states and `k` choices each: **O(k · amount) time, O(amount) space**.

            The classic trap is greedy: with coins `1 6 9`, paying `12` greedily gives `9+1+1+1` (4 coins) while
            `6+6` uses 2. Greedy only works for special coin systems, so the DP is the safe general answer.
        """,
        complexity="O(k · amount) time, O(amount) space",
        **_langs(
            py=(
                PY_COINS,
                r"""
                    def solve(coins: list[int], amount: int) -> int:
                        # Return the fewest coins that sum exactly to amount, or -1 if impossible.
                        return -1
                """,
                r"""
                    def solve(coins: list[int], amount: int) -> int:
                        inf = amount + 1
                        fewest = [0] + [inf] * amount
                        for c in set(coins):
                            for v in range(c, amount + 1):
                                cand = fewest[v - c] + 1
                                if cand < fewest[v]:
                                    fewest[v] = cand
                        return fewest[amount] if fewest[amount] < inf else -1
                """,
            ),
            cpp=(
                CPP_COINS,
                r"""
                    // Return the fewest coins that sum exactly to amount, or -1 if impossible.
                    int solve(const vector<int>& coins, int amount) {
                        return -1;
                    }
                """,
                r"""
                    int solve(const vector<int>& coins, int amount) {
                        const int INF = amount + 1;
                        vector<int> fewest(amount + 1, INF);
                        fewest[0] = 0;
                        for (int c : coins)
                            for (int v = c; v <= amount; v++)
                                fewest[v] = min(fewest[v], fewest[v - c] + 1);
                        return fewest[amount] < INF ? fewest[amount] : -1;
                    }
                """,
            ),
            java=(
                JAVA_COINS,
                r"""
                    // Return the fewest coins that sum exactly to amount, or -1 if impossible.
                    static int solve(int[] coins, int amount) {
                        return -1;
                    }
                """,
                r"""
                    static int solve(int[] coins, int amount) {
                        final int INF = amount + 1;
                        int[] fewest = new int[amount + 1];
                        Arrays.fill(fewest, INF);
                        fewest[0] = 0;
                        for (int c : coins)
                            for (int v = c; v <= amount; v++)
                                fewest[v] = Math.min(fewest[v], fewest[v - c] + 1);
                        return fewest[amount] < INF ? fewest[amount] : -1;
                    }
                """,
            ),
        ),
        tests=[
            "3 12\n1 6 9",
            "2 7\n2 4",
            "1 0\n5",
            "1 10000\n1",
            "4 99\n7 11 13 50",
            "3 1\n2 3 4",
            "5 37\n1 5 10 20 25",
            "3 8\n4 4 3",
            "2 10000\n9999 10000",
            "3 23\n5 10 20",
        ],
        big=_fewest_big,
    ),
    # ------------------------------------------------------------ 5
    problem(
        id="coin-mixes-count-mod",
        title="Count the coin mixes",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "knapsack", "counting"],
        related=["algo-dp-counting", "algo-dp-knapsack"],
        statement="""
            A temple's donation counter wants to know in how many ways a devotee could put exactly `amount` rupees
            in the box using coins of `k` **distinct** denominations (any number of each).

            Only the **mix** matters, not the order: `2 + 5` and `5 + 2` are the same mix. Two mixes differ if some
            denomination is used a different number of times. Paying `0` has exactly one mix (no coins).

            Print the number of mixes modulo `1 000 000 007`.
        """,
        input_format="The first line has `k` and `amount`. The second line has the `k` distinct denominations.",
        output_format="Print the number of mixes modulo `1 000 000 007`.",
        constraints=["1 ≤ k ≤ 50", "1 ≤ denomination ≤ 5·10^4, all different", "0 ≤ amount ≤ 5·10^4"],
        hints=[
            "If you loop amounts outside and coins inside, you count `2+5` and `5+2` separately. Order is the enemy.",
            "Fix an order on the coins: decide how many of coin 1, then coin 2, and so on. Process one coin at a time.",
            "`ways[v] += ways[v - c]` for `v` going up, with the loop over coins on the **outside** and `ways[0] = 1`.",
        ],
        approach="""
            Let `ways[v]` be the number of mixes for amount `v` using only the coins processed so far. Start with no
            coins: `ways[0] = 1`, everything else 0.

            Now add coin `c`. A mix that may use `c` either uses none of it (counted already) or uses at least one —
            and removing one `c` leaves a mix of `v - c` that may still use `c`. So, sweeping `v` **upwards**,
            `ways[v] += ways[v - c]`. The upward sweep is what allows several copies of `c`.

            Putting the coin loop **outside** the amount loop is the whole trick: each mix is built in a fixed coin
            order, so it is counted exactly once. Swap the loops and you count ordered sequences instead (`2+5` and
            `5+2` twice) — a very common bug.

            That's **O(k · amount) time and O(amount) space**. Take the modulo after each addition; in C++ and Java
            keep values in 64-bit or reduce right away so the sum never overflows.
        """,
        complexity="O(k · amount) time, O(amount) space",
        **_langs(
            py=(
                PY_COINS.replace("import sys\n", "import sys\n\n    MOD = 1_000_000_007\n", 1),
                r"""
                    def solve(coins: list[int], amount: int) -> int:
                        # Return the number of order-free coin mixes that sum to amount, modulo MOD.
                        return 0
                """,
                r"""
                    def solve(coins: list[int], amount: int) -> int:
                        ways = [1] + [0] * amount
                        for c in coins:
                            for v in range(c, amount + 1):
                                ways[v] = (ways[v] + ways[v - c]) % MOD
                        return ways[amount]
                """,
            ),
            cpp=(
                CPP_COINS.replace("using namespace std;\n", "using namespace std;\n\n    const long long MOD = 1'000'000'007LL;\n", 1),
                r"""
                    // Return the number of order-free coin mixes that sum to amount, modulo MOD.
                    long long solve(const vector<int>& coins, int amount) {
                        return 0;
                    }
                """,
                r"""
                    long long solve(const vector<int>& coins, int amount) {
                        vector<long long> ways(amount + 1, 0);
                        ways[0] = 1;
                        for (int c : coins)
                            for (int v = c; v <= amount; v++)
                                ways[v] = (ways[v] + ways[v - c]) % MOD;
                        return ways[amount];
                    }
                """,
            ),
            java=(
                JAVA_COINS.replace("public class Main {\n", "public class Main {\n        static final long MOD = 1_000_000_007L;\n\n", 1),
                r"""
                    // Return the number of order-free coin mixes that sum to amount, modulo MOD.
                    static long solve(int[] coins, int amount) {
                        return 0;
                    }
                """,
                r"""
                    static long solve(int[] coins, int amount) {
                        long[] ways = new long[amount + 1];
                        ways[0] = 1;
                        for (int c : coins)
                            for (int v = c; v <= amount; v++)
                                ways[v] = (ways[v] + ways[v - c]) % MOD;
                        return ways[amount];
                    }
                """,
            ),
        ),
        tests=[
            "3 10\n2 3 5",
            "2 3\n2 4",
            "1 0\n7",
            "1 9\n3",
            "1 10\n3",
            "4 100\n1 2 5 10",
            "3 7\n10 20 30",
            "6 1000\n1 2 5 10 20 50",
            "5 30000\n1 7 13 29 101",
        ],
        big=_combos_big,
    ),
    # ------------------------------------------------------------ 6
    problem(
        id="orchard-paths-around-rocks",
        title="Paths through a rocky orchard",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "matrix", "counting"],
        related=["algo-dp-2d", "algo-dp-counting"],
        statement="""
            A farm robot starts in the top-left cell of an orchard laid out as an `r × c` grid and must reach the
            bottom-right cell. Each move goes either **one cell right or one cell down**. Some cells hold rocks
            (`#`) that the robot can't enter; the rest are free (`.`).

            Count the different routes from the top-left to the bottom-right cell. If either corner is a rock, there
            are no routes. Print the count modulo `1 000 000 007`.
        """,
        input_format="""
            The first line has `r` and `c`. Then `r` lines follow, each a string of `c` characters, `.` or `#`.
        """,
        output_format="Print the number of routes modulo `1 000 000 007`.",
        constraints=["1 ≤ r, c ≤ 500"],
        hints=[
            "A route into cell `(i, j)` arrives either from above or from the left.",
            "So `paths[i][j] = paths[i-1][j] + paths[i][j-1]` for a free cell, and `0` for a rock.",
            "Fill row by row. One row of size `c` is enough: `row[j] += row[j-1]`, and set `row[j] = 0` on rocks.",
        ],
        approach="""
            Let `paths[i][j]` be the number of routes from the start to cell `(i, j)`. The last move into a free cell
            came from the cell above or the cell to the left, and those two groups of routes are disjoint, so

            `paths[i][j] = paths[i-1][j] + paths[i][j-1]` (missing neighbours count as 0),

            with `paths[0][0] = 1` if the start is free. A rock cell has `paths = 0`, which automatically stops routes
            from passing through it.

            Filling rows top to bottom and columns left to right guarantees both neighbours are ready. Because only
            the previous row is needed, keep a single array: when you process `row[j]`, it still holds the value from
            the row above, and `row[j-1]` already holds the current row. **O(r · c) time, O(c) space.**

            Traps: forgetting that a rock in the first row or column blocks everything after it (the DP handles this
            if you don't special-case edges as "always 1"), and forgetting the modulo — counts grow like binomial
            coefficients.
        """,
        complexity="O(r · c) time, O(c) space",
        **_langs(
            py=(
                r"""
                    import sys

                    MOD = 1_000_000_007


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        r, c = int(data[0]), int(data[1])
                        grid = data[2 : 2 + r]
                        print(count_routes(grid))


                    main()
                """,
                r"""
                    def count_routes(grid: list[str]) -> int:
                        # Return the number of right/down routes avoiding '#', modulo MOD.
                        return 0
                """,
                r"""
                    def count_routes(grid: list[str]) -> int:
                        c = len(grid[0])
                        row = [0] * c
                        row[0] = 1
                        for line in grid:
                            for j in range(c):
                                if line[j] == "#":
                                    row[j] = 0
                                elif j:
                                    row[j] = (row[j] + row[j - 1]) % MOD
                        return row[c - 1]
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    const long long MOD = 1'000'000'007LL;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        int r, c;
                        cin >> r >> c;
                        vector<string> grid(r);
                        for (auto& line : grid) cin >> line;
                        cout << countRoutes(grid) << '\n';
                    }
                """,
                r"""
                    // Return the number of right/down routes avoiding '#', modulo MOD.
                    long long countRoutes(const vector<string>& grid) {
                        return 0;
                    }
                """,
                r"""
                    long long countRoutes(const vector<string>& grid) {
                        int c = grid[0].size();
                        vector<long long> row(c, 0);
                        row[0] = 1;
                        for (const string& line : grid)
                            for (int j = 0; j < c; j++) {
                                if (line[j] == '#') row[j] = 0;
                                else if (j) row[j] = (row[j] + row[j - 1]) % MOD;
                            }
                        return row[c - 1];
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        static final long MOD = 1_000_000_007L;

                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            int r = nextInt();
                            int c = nextInt();
                            String[] grid = new String[r];
                            for (int i = 0; i < r; i++) grid[i] = next();
                            System.out.println(countRoutes(grid));
                        }
                    }
                """,
                r"""
                    // Return the number of right/down routes avoiding '#', modulo MOD.
                    static long countRoutes(String[] grid) {
                        return 0;
                    }
                """,
                r"""
                    static long countRoutes(String[] grid) {
                        int c = grid[0].length();
                        long[] row = new long[c];
                        row[0] = 1;
                        for (String line : grid)
                            for (int j = 0; j < c; j++) {
                                if (line.charAt(j) == '#') row[j] = 0;
                                else if (j > 0) row[j] = (row[j] + row[j - 1]) % MOD;
                            }
                        return row[c - 1];
                    }
                """,
            ),
        ),
        tests=[
            "3 3\n...\n.#.\n...",
            "3 4\n..#.\n.#..\n#...",
            "1 1\n.",
            "1 1\n#",
            "1 5\n.....",
            "2 2\n.#\n#.",
            "3 3\n...\n...\n..#",
            "4 5\n.....\n.#...\n...#.\n#....",
            "5 1\n.\n.\n#\n.\n.",
            "6 6\n......\n......\n......\n......\n......\n......",
        ],
        big=_rocks_big,
    ),
    # ------------------------------------------------------------ 7
    problem(
        id="toll-grid-cheapest-walk",
        title="Cheapest walk across the toll grid",
        difficulty="easy",
        track="dsa",
        patterns=["dp", "matrix"],
        related=["algo-dp-2d"],
        statement="""
            A delivery van crosses a city laid out as an `r × c` grid of blocks. Entering each block costs a toll,
            and the van pays the toll of every block it visits, **including the first and the last**. It starts at
            the top-left block, must end at the bottom-right block, and can only move **right or down** one block at
            a time.

            Print the smallest total toll the van can pay.
        """,
        input_format="The first line has `r` and `c`. Then `r` lines follow, each with `c` integers: the tolls.",
        output_format="Print the minimum total toll.",
        constraints=["1 ≤ r, c ≤ 300", "0 ≤ toll ≤ 1000"],
        hints=[
            "The van enters block `(i, j)` from the block above or the block to the left.",
            "The cheapest way to reach `(i, j)` is its toll plus the cheaper of those two neighbours.",
            "First row and first column have only one neighbour each. One running row of size `c` is enough.",
        ],
        approach="""
            Let `cost[i][j]` be the cheapest total toll to arrive at block `(i, j)`, counting its own toll. The last
            move into `(i, j)` came from above or from the left, and whatever happened before that should itself be
            as cheap as possible, so

            `cost[i][j] = toll[i][j] + min(cost[i-1][j], cost[i][j-1])`.

            In the first row only the left neighbour exists, and in the first column only the one above;
            `cost[0][0] = toll[0][0]`. Fill row by row and print `cost[r-1][c-1]`.

            Keeping one array of size `c` works because `row[j]` still holds the value from the row above when we
            update it, and `row[j-1]` already holds the current row. **O(r · c) time, O(c) space.**

            A greedy walk that always steps to the cheaper next block fails: a cheap block can lead into an expensive
            corridor. Also remember the first block's toll is paid too.
        """,
        complexity="O(r · c) time, O(c) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        r, c = int(data[0]), int(data[1])
                        nums = [int(x) for x in data[2 : 2 + r * c]]
                        grid = [nums[i * c : (i + 1) * c] for i in range(r)]
                        print(cheapest(grid))


                    main()
                """,
                r"""
                    def cheapest(grid: list[list[int]]) -> int:
                        # Return the minimum toll sum of a right/down walk from top-left to bottom-right.
                        return 0
                """,
                r"""
                    def cheapest(grid: list[list[int]]) -> int:
                        c = len(grid[0])
                        row = [0] * c
                        for i, tolls in enumerate(grid):
                            for j in range(c):
                                if i == 0 and j == 0:
                                    row[j] = tolls[0]
                                elif i == 0:
                                    row[j] = row[j - 1] + tolls[j]
                                elif j == 0:
                                    row[j] += tolls[0]
                                else:
                                    row[j] = min(row[j], row[j - 1]) + tolls[j]
                        return row[c - 1]
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        int r, c;
                        cin >> r >> c;
                        vector<vector<int>> grid(r, vector<int>(c));
                        for (auto& line : grid)
                            for (auto& x : line) cin >> x;
                        cout << cheapest(grid) << '\n';
                    }
                """,
                r"""
                    // Return the minimum toll sum of a right/down walk from top-left to bottom-right.
                    long long cheapest(const vector<vector<int>>& grid) {
                        return 0;
                    }
                """,
                r"""
                    long long cheapest(const vector<vector<int>>& grid) {
                        int r = grid.size(), c = grid[0].size();
                        vector<long long> row(c, 0);
                        for (int i = 0; i < r; i++)
                            for (int j = 0; j < c; j++) {
                                if (i == 0 && j == 0) row[j] = grid[0][0];
                                else if (i == 0) row[j] = row[j - 1] + grid[i][j];
                                else if (j == 0) row[j] += grid[i][0];
                                else row[j] = min(row[j], row[j - 1]) + grid[i][j];
                            }
                        return row[c - 1];
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            int r = nextInt();
                            int c = nextInt();
                            int[][] grid = new int[r][c];
                            for (int i = 0; i < r; i++)
                                for (int j = 0; j < c; j++) grid[i][j] = nextInt();
                            System.out.println(cheapest(grid));
                        }
                    }
                """,
                r"""
                    // Return the minimum toll sum of a right/down walk from top-left to bottom-right.
                    static long cheapest(int[][] grid) {
                        return 0;
                    }
                """,
                r"""
                    static long cheapest(int[][] grid) {
                        int r = grid.length, c = grid[0].length;
                        long[] row = new long[c];
                        for (int i = 0; i < r; i++)
                            for (int j = 0; j < c; j++) {
                                if (i == 0 && j == 0) row[j] = grid[0][0];
                                else if (i == 0) row[j] = row[j - 1] + grid[i][j];
                                else if (j == 0) row[j] += grid[i][0];
                                else row[j] = Math.min(row[j], row[j - 1]) + grid[i][j];
                            }
                        return row[c - 1];
                    }
                """,
            ),
        ),
        tests=[
            "3 3\n4 2 8\n1 9 3\n6 1 2",
            "2 4\n1 1 50 1\n9 9 9 1",
            "1 1\n7",
            "1 4\n3 0 5 2",
            "4 1\n2\n2\n2\n2",
            "2 2\n0 0\n0 0",
            "3 4\n1 100 1 1\n1 100 1 100\n1 1 1 1",
            "3 3\n1000 1000 1000\n1000 1000 1000\n1000 1000 1000",
        ],
        big=_walk_big,
    ),
    # ------------------------------------------------------------ 8
    problem(
        id="letter-code-decodings-mod",
        title="Decode the number message",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings", "counting"],
        related=["algo-dp-1d", "algo-dp-counting"],
        statement="""
            Two friends send secret notes by writing each letter as its position in the alphabet: `A` is `1`, `B` is
            `2`, …, `Z` is `26`, all written next to each other with no spaces. So `LAB` becomes `1212`, but `1212`
            could also be read as `ABAB`, `AUB`, `LAB` or `ABL`.

            Given the digit string, count how many letter strings it could have come from. A piece can't start with
            `0` (`06` is not `F`), and only `1` to `26` are letters. The answer may be 0.

            Print the count modulo `1 000 000 007`.
        """,
        input_format="One line with the digit string `s`.",
        output_format="Print the number of decodings modulo `1 000 000 007`.",
        constraints=["1 ≤ |s| ≤ 10^5", "`s` contains only digits `0`-`9`"],
        hints=[
            "Look at the end of a decoding: the last letter used either one digit or two digits.",
            "Let `ways[i]` count decodings of the first `i` digits. When is a one-digit piece valid? A two-digit piece?",
            "`ways[i] = (s[i-1] != '0' ? ways[i-1] : 0) + (10 ≤ s[i-2..i-1] ≤ 26 ? ways[i-2] : 0)`, `ways[0] = 1`.",
        ],
        approach="""
            Let `ways[i]` be the number of decodings of the prefix `s[0..i-1]`, with `ways[0] = 1` (the empty
            prefix decodes one way). The last letter of a decoding of that prefix used:

            - **one digit** `s[i-1]`: valid when it isn't `0`; then the rest is any decoding of the first `i-1` digits;
            - **two digits** `s[i-2] s[i-1]`: valid when they form a number from `10` to `26` (which also rules out a
              leading zero); then the rest is any decoding of the first `i-2` digits.

            The two cases are disjoint and cover everything, so `ways[i]` is the sum of the valid terms. Only the two
            previous values matter, so two variables suffice: **O(n) time, O(1) space.**

            Traps: a `0` can never stand alone, so `30` or `100` give 0 ways, while `10` and `20` are fine. Checking
            "two digits ≤ 26" without also requiring the first digit be non-zero counts `05` as a letter. And plain
            recursion without memo is exponential.
        """,
        complexity="O(n) time, O(1) space",
        **_langs(
            py=(
                r"""
                    import sys

                    MOD = 1_000_000_007


                    @FN


                    def main() -> None:
                        s = sys.stdin.read().split()[0]
                        print(count_decodings(s))


                    main()
                """,
                r"""
                    def count_decodings(s: str) -> int:
                        # Return how many letter strings encode to s, modulo MOD.
                        return 0
                """,
                r"""
                    def count_decodings(s: str) -> int:
                        two_back, one_back = 1, 1 if s[0] != "0" else 0  # ways[0], ways[1]
                        for i in range(1, len(s)):
                            cur = one_back if s[i] != "0" else 0
                            if s[i - 1] == "1" or (s[i - 1] == "2" and s[i] <= "6"):
                                cur += two_back
                            two_back, one_back = one_back, cur % MOD
                        return one_back
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    const long long MOD = 1'000'000'007LL;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        string s;
                        cin >> s;
                        cout << countDecodings(s) << '\n';
                    }
                """,
                r"""
                    // Return how many letter strings encode to s, modulo MOD.
                    long long countDecodings(const string& s) {
                        return 0;
                    }
                """,
                r"""
                    long long countDecodings(const string& s) {
                        long long twoBack = 1, oneBack = s[0] != '0' ? 1 : 0;  // ways[0], ways[1]
                        for (size_t i = 1; i < s.size(); i++) {
                            long long cur = s[i] != '0' ? oneBack : 0;
                            if (s[i - 1] == '1' || (s[i - 1] == '2' && s[i] <= '6')) cur += twoBack;
                            twoBack = oneBack;
                            oneBack = cur % MOD;
                        }
                        return oneBack;
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        static final long MOD = 1_000_000_007L;

                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            String s = next();
                            System.out.println(countDecodings(s));
                        }
                    }
                """,
                r"""
                    // Return how many letter strings encode to s, modulo MOD.
                    static long countDecodings(String s) {
                        return 0;
                    }
                """,
                r"""
                    static long countDecodings(String s) {
                        long twoBack = 1, oneBack = s.charAt(0) != '0' ? 1 : 0; // ways[0], ways[1]
                        for (int i = 1; i < s.length(); i++) {
                            char a = s.charAt(i - 1), b = s.charAt(i);
                            long cur = b != '0' ? oneBack : 0;
                            if (a == '1' || (a == '2' && b <= '6')) cur += twoBack;
                            twoBack = oneBack;
                            oneBack = cur % MOD;
                        }
                        return oneBack;
                    }
                """,
            ),
        ),
        tests=["1212", "301", "0", "7", "10", "27", "100", "1010", "2626", "11111111111111111111111111111111111111111111111111", "90817263540"],
        big=_decode_big,
    ),
    # ------------------------------------------------------------ 9
    problem(
        id="hashtag-split-into-words",
        title="Split the hashtag into words",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings", "hashing"],
        related=["algo-dp-1d"],
        statement="""
            A social media tool wants to turn a hashtag like `chaipanibiscuit` back into separate words. It has a
            dictionary of `k` allowed words. The hashtag can be split if it can be cut into pieces so that **every
            piece is a dictionary word** (a word may be used any number of times).

            Print `YES` if the hashtag can be split completely, otherwise `NO`.
        """,
        input_format="""
            The first line has the hashtag `s` (lowercase letters). The second line has `k`. The third line has the
            `k` dictionary words.
        """,
        output_format="Print `YES` or `NO`.",
        constraints=["1 ≤ |s| ≤ 5000", "1 ≤ k ≤ 1000", "1 ≤ word length ≤ 20, lowercase letters"],
        hints=[
            "Taking the longest matching word first can paint you into a corner. Try `abcd` with words `abc ab cd`.",
            "Let `ok[i]` mean \"the first `i` letters can be split\". `ok[0]` is true.",
            "`ok[i]` is true if some word `w` ends at `i` (that is, `s[i-len(w)..i-1] == w`) and `ok[i - len(w)]` is true. Only lengths up to 20 matter.",
        ],
        approach="""
            Let `ok[i]` be true when the prefix `s[0..i-1]` can be split into dictionary words, with `ok[0] = true`.
            A split of that prefix ends with some dictionary word `w`; removing it leaves a splittable prefix. So

            `ok[i] = OR over word lengths L of ( ok[i - L] and s[i-L..i-1] is in the dictionary )`.

            Put the words in a hash set and only try lengths that actually occur (at most 20 different ones). Each
            check slices at most 20 characters, so the work is about **O(|s| · 20 · 20)** — tiny — with O(|s| + total
            word length) space.

            Why not backtracking? Trying words greedily and undoing on failure is exponential on inputs like
            `aaaa…ab` with words `a, aa, aaa, …`: the same suffix is re-explored again and again. The `ok` array
            remembers each prefix's answer once, which is exactly what memoising that recursion would do.
        """,
        complexity="O(|s| · L²) time with L ≤ 20, O(|s|) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        s, k = data[0], int(data[1])
                        words = data[2 : 2 + k]
                        print("YES" if can_split(s, words) else "NO")


                    main()
                """,
                r"""
                    def can_split(s: str, words: list[str]) -> bool:
                        # Return True if s can be cut into pieces that are all in words.
                        return False
                """,
                r"""
                    def can_split(s: str, words: list[str]) -> bool:
                        vocab = set(words)
                        lengths = sorted({len(w) for w in vocab})
                        n = len(s)
                        ok = [False] * (n + 1)
                        ok[0] = True
                        for i in range(1, n + 1):
                            for length in lengths:
                                if length > i:
                                    break
                                if ok[i - length] and s[i - length : i] in vocab:
                                    ok[i] = True
                                    break
                        return ok[n]
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        string s;
                        int k;
                        cin >> s >> k;
                        vector<string> words(k);
                        for (auto& w : words) cin >> w;
                        cout << (canSplit(s, words) ? "YES" : "NO") << '\n';
                    }
                """,
                r"""
                    // Return true if s can be cut into pieces that are all in words.
                    bool canSplit(const string& s, const vector<string>& words) {
                        return false;
                    }
                """,
                r"""
                    bool canSplit(const string& s, const vector<string>& words) {
                        unordered_set<string> vocab(words.begin(), words.end());
                        set<int> lengths;
                        for (const auto& w : words) lengths.insert(w.size());
                        int n = s.size();
                        vector<char> ok(n + 1, 0);
                        ok[0] = 1;
                        for (int i = 1; i <= n; i++)
                            for (int len : lengths) {
                                if (len > i) break;
                                if (ok[i - len] && vocab.count(s.substr(i - len, len))) {
                                    ok[i] = 1;
                                    break;
                                }
                            }
                        return ok[n];
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            String s = next();
                            int k = nextInt();
                            String[] words = new String[k];
                            for (int i = 0; i < k; i++) words[i] = next();
                            System.out.println(canSplit(s, words) ? "YES" : "NO");
                        }
                    }
                """,
                r"""
                    // Return true if s can be cut into pieces that are all in words.
                    static boolean canSplit(String s, String[] words) {
                        return false;
                    }
                """,
                r"""
                    static boolean canSplit(String s, String[] words) {
                        HashSet<String> vocab = new HashSet<>(Arrays.asList(words));
                        TreeSet<Integer> lengths = new TreeSet<>();
                        for (String w : words) lengths.add(w.length());
                        int n = s.length();
                        boolean[] ok = new boolean[n + 1];
                        ok[0] = true;
                        for (int i = 1; i <= n; i++)
                            for (int len : lengths) {
                                if (len > i) break;
                                if (ok[i - len] && vocab.contains(s.substring(i - len, i))) {
                                    ok[i] = true;
                                    break;
                                }
                            }
                        return ok[n];
                    }
                """,
            ),
        ),
        tests=[
            "chaipanibiscuit\n4\npani chai biscuit pan",
            "bookshelfs\n4\nbook shelf books he",
            "abcd\n3\nabc ab cd",
            "a\n1\na",
            "a\n1\nb",
            "aaaaaaab\n3\na aa aaa",
            "cricketcricketcricket\n2\ncricket cricketcricket",
            "trainstation\n5\ntrain rain station st ation",
            "xyzxyz\n2\nxy zx",
            "goodmorningindia\n6\ngood morning in india go od",
        ],
        big=_wordsplit_big,
    ),
    # ------------------------------------------------------------ 10
    problem(
        id="shared-gene-subsequence-length",
        title="Longest shared subsequence of two strings",
        difficulty="medium",
        track="dsa",
        patterns=["dp", "strings"],
        related=["algo-dp-2d"],
        statement="""
            A biology lab compares two DNA-like strings `a` and `b` made of lowercase letters. A **subsequence** is
            what you get by deleting some characters (possibly none) without changing the order of the rest: `ace` is
            a subsequence of `abcde`, but `aec` is not.

            Print the length of the longest string that is a subsequence of **both** `a` and `b`. If they share no
            character, print `0`.
        """,
        input_format="The first line has `a`. The second line has `b`.",
        output_format="Print one integer: the length of the longest common subsequence.",
        constraints=["1 ≤ |a|, |b| ≤ 1000", "lowercase letters only"],
        hints=[
            "Compare the last characters of the two strings. What happens if they match? If they don't?",
            "Let `L[i][j]` be the answer for the first `i` letters of `a` and the first `j` letters of `b`.",
            "Match: `L[i][j] = L[i-1][j-1] + 1`. No match: `max(L[i-1][j], L[i][j-1])`. Two rows of the table are enough.",
        ],
        approach="""
            Let `L[i][j]` be the LCS length of the prefixes `a[0..i-1]` and `b[0..j-1]`; an empty prefix gives 0.

            - If `a[i-1] == b[j-1]`, some longest common subsequence uses this pair as its last character (any
              solution that doesn't can be changed to one that does), so `L[i][j] = L[i-1][j-1] + 1`.
            - Otherwise the two last characters can't both be in the common subsequence, so drop one of them:
              `L[i][j] = max(L[i-1][j], L[i][j-1])`.

            Fill the table row by row; the answer is `L[|a|][|b|]`. That's **O(|a| · |b|) time**. Each row only
            looks at the row above, so two rows (or one row plus a saved diagonal) give **O(|b|) space**.

            Traps: confusing subsequence with substring (substrings must be contiguous, which is a different DP), and
            trying all subsequences of one string — that's `2^n`. Also note `L[i-1][j-1] + 1` must use the
            *previous* row's diagonal, not the value you just overwrote when you squeeze into one row.
        """,
        complexity="O(|a| · |b|) time, O(|b|) space",
        **_langs(
            py=(
                r"""
                    import sys


                    @FN


                    def main() -> None:
                        data = sys.stdin.read().split()
                        print(lcs_length(data[0], data[1]))


                    main()
                """,
                r"""
                    def lcs_length(a: str, b: str) -> int:
                        # Return the length of the longest common subsequence of a and b.
                        return 0
                """,
                r"""
                    def lcs_length(a: str, b: str) -> int:
                        m = len(b)
                        prev = [0] * (m + 1)
                        for ch in a:
                            cur = [0] * (m + 1)
                            for j in range(m):
                                if ch == b[j]:
                                    cur[j + 1] = prev[j] + 1
                                else:
                                    cur[j + 1] = prev[j + 1] if prev[j + 1] > cur[j] else cur[j]
                            prev = cur
                        return prev[m]
                """,
            ),
            cpp=(
                r"""
                    #include <bits/stdc++.h>
                    using namespace std;

                    @FN

                    int main() {
                        ios::sync_with_stdio(false);
                        cin.tie(nullptr);
                        string a, b;
                        cin >> a >> b;
                        cout << lcsLength(a, b) << '\n';
                    }
                """,
                r"""
                    // Return the length of the longest common subsequence of a and b.
                    int lcsLength(const string& a, const string& b) {
                        return 0;
                    }
                """,
                r"""
                    int lcsLength(const string& a, const string& b) {
                        int m = b.size();
                        vector<int> prev(m + 1, 0), cur(m + 1, 0);
                        for (char ch : a) {
                            for (int j = 0; j < m; j++)
                                cur[j + 1] = ch == b[j] ? prev[j] + 1 : max(prev[j + 1], cur[j]);
                            swap(prev, cur);
                        }
                        return prev[m];
                    }
                """,
            ),
            java=(
                r"""
                    import java.io.*;
                    import java.util.*;

                    public class Main {
                        @IO

                        @FN

                        public static void main(String[] args) throws IOException {
                            String a = next();
                            String b = next();
                            System.out.println(lcsLength(a, b));
                        }
                    }
                """,
                r"""
                    // Return the length of the longest common subsequence of a and b.
                    static int lcsLength(String a, String b) {
                        return 0;
                    }
                """,
                r"""
                    static int lcsLength(String a, String b) {
                        int m = b.length();
                        int[] prev = new int[m + 1], cur = new int[m + 1];
                        for (int i = 0; i < a.length(); i++) {
                            char ch = a.charAt(i);
                            for (int j = 0; j < m; j++)
                                cur[j + 1] = ch == b.charAt(j) ? prev[j] + 1 : Math.max(prev[j + 1], cur[j]);
                            int[] t = prev;
                            prev = cur;
                            cur = t;
                        }
                        return prev[m];
                    }
                """,
            ),
        ),
        tests=[
            "gattaca\ntacgat",
            "monsoon\nsummer",
            "abc\nxyz",
            "a\na",
            "a\nb",
            "aaaa\naa",
            "abcdef\nfedcba",
            "kolkata\nkottayam",
            "zzzzzzzzzz\nzzzzzzzzzz",
            "abcab\nbacba",
        ],
        big=_lcs_big,
    ),
]

"""Array problems: one pass, prefix sums, in-place tricks, voting and permutations."""
from __future__ import annotations

import random
import textwrap

from plib import code, problem

_JAVA_IO = r"""
static BufferedReader br = new BufferedReader(new InputStreamReader(System.in), 1 << 16);
static StringTokenizer st;

static String next() throws IOException {
    while (st == null || !st.hasMoreTokens()) {
        String line = br.readLine();
        if (line == null) return null;
        st = new StringTokenizer(line);
    }
    return st.nextToken();
}

static int nextInt() throws IOException {
    return Integer.parseInt(next());
}

static long nextLong() throws IOException {
    return Long.parseLong(next());
}
"""


def _py(func: str, main: str) -> str:
    return "import sys\n\n\n" + code(func) + "\n\n" + code(main) + "\n\nmain()\n"


def _cpp(func: str, main: str) -> str:
    return "#include <bits/stdc++.h>\nusing namespace std;\n\n" + code(func) + "\n" + code(main)


def _java(func: str, main: str) -> str:
    body = code(func) + "\n" + code(_JAVA_IO) + "\n" + code(main)
    return "import java.io.*;\nimport java.util.*;\n\npublic class Main {\n" + textwrap.indent(body, "    ") + "}\n"


def _progs(py: tuple[str, str, str], cpp: tuple[str, str, str], java: tuple[str, str, str]) -> dict:
    """Each argument is (stub function, solved function, main). Returns starter and solution programs."""
    out: dict = {"starter": {}, "solution": {}}
    for lang, (stub, sol, main), wrap in (("python", py, _py), ("cpp", cpp, _cpp), ("java", java, _java)):
        out["starter"][lang] = wrap(stub, main)
        out["solution"][lang] = wrap(sol, main)
    return out


def _row(vals) -> str:
    return " ".join(map(str, vals))


# ---------- big tests (fixed seeds) ----------

def _big_trade():
    rnd = random.Random(101)
    n = 40_000
    return [f"{n}\n{_row(rnd.randint(1, 99_999) for _ in range(n))}"]


def _big_kadane():
    rnd = random.Random(102)
    n = 30_000
    a = [rnd.randint(-99_999, 99_999) for _ in range(n)]
    b = [rnd.randint(-99_999, 30_000) for _ in range(n)]
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_product():
    rnd = random.Random(103)
    n = 30_000
    a = [rnd.randint(1, 99_999) for _ in range(n)]
    b = list(a)
    b[rnd.randrange(n)] = 0
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_ranges():
    rnd = random.Random(104)
    n, u, q = 15_000, 7_000, 7_000
    lines = [f"{n} {u} {q}", _row(rnd.randint(-999, 999) for _ in range(n))]
    for _ in range(u):
        l = rnd.randint(1, n)
        r = rnd.randint(l, n)
        lines.append(f"{l} {r} {rnd.randint(-9999, 9999)}")
    for _ in range(q):
        l = rnd.randint(1, n)
        lines.append(f"{l} {rnd.randint(l, n)}")
    return ["\n".join(lines)]


def _big_sum_k():
    rnd = random.Random(105)
    n = 40_000
    return [f"{n} 7\n{_row(rnd.randint(-9, 9) for _ in range(n))}", f"{n} 0\n{_row(rnd.choice((-1, 0, 1)) for _ in range(n))}"]


def _big_rotate():
    rnd = random.Random(106)
    n = 40_000
    return [f"{n} 999999937\n{_row(rnd.randint(-9999, 9999) for _ in range(n))}"]


def _big_missing():
    rnd = random.Random(107)
    n = 40_000
    vals = list(range(n + 1))
    vals.remove(rnd.randint(0, n))
    rnd.shuffle(vals)
    return [f"{n}\n{_row(vals)}"]


def _big_merge():
    rnd = random.Random(108)
    n = m = 20_000
    a = sorted(rnd.randint(-99_999, 99_999) for _ in range(n))
    b = sorted(rnd.randint(-99_999, 99_999) for _ in range(m))
    return [f"{n} {m}\n{_row(a)}\n{_row(b)}"]


def _big_third():
    rnd = random.Random(109)
    n = 40_000
    a = [7] * 14_000 + [-3] * 13_400 + [rnd.randint(-50_000, 50_000) for _ in range(n - 27_400)]
    rnd.shuffle(a)
    b = [rnd.randint(1, 3) for _ in range(n)]
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_nextperm():
    rnd = random.Random(110)
    n = 40_000
    a = [rnd.randint(0, 9) for _ in range(n)]
    tail = sorted(a[n // 2 :], reverse=True)
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(a[: n // 2] + tail)}"]


PROBLEMS = [
    problem(
        id="mango-crate-best-trade",
        title="Best single trade on mango prices",
        difficulty="easy",
        track="dsa",
        patterns=["arrays", "greedy"],
        related=["algo-arr-basics"],
        statement="""
            A mango wholesaler in Ratnagiri writes down the price of one crate every morning for `n` days. She may
            **buy one crate on one day and sell it on a later day**, once. Print the largest profit she can make.
            If prices only fall, she simply doesn't trade, so print `0`.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the price on each day.",
        output_format="Print one integer: the best profit (sell price minus buy price), or `0`.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ price ≤ 10^9"],
        hints=[
            "Checking every buy day against every later sell day is O(n²). Fix the sell day instead: which buy day is best for it?",
            "For a given sell day, the best buy day is simply the cheapest day before it.",
            "Walk left to right keeping the lowest price seen so far and the best `price - lowest` seen so far.",
        ],
        approach="""
            For any sell day `j`, the best trade buys at the **minimum price among days before `j`**. So one pass is
            enough: keep `low`, the cheapest price seen so far, and `best`, the best profit so far. At each new price
            `p`, first try selling today (`best = max(best, p - low)`), then let today become a buying option
            (`low = min(low, p)`).

            Why it's correct: every valid pair (buy `i`, sell `j`, `i < j`) is considered at step `j`, where `low` is
            at most `price[i]`, so `p - low` is at least that pair's profit. Starting `best` at 0 covers the "never
            trade" case.

            **O(n) time, O(1) space.** A common trap is taking `max(prices) - min(prices)`: the maximum may come
            *before* the minimum, and selling before buying isn't allowed. Another is updating `low` before trying
            to sell, which is harmless here (profit 0) but breaks variants that need two different days.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def max_profit(prices: list[int]) -> int:
                    # Return the best (sell - buy) with the buy day before the sell day, or 0.
                    return 0
                """,
                r"""
                def max_profit(prices: list[int]) -> int:
                    best = 0
                    low = prices[0]
                    for p in prices:
                        if p - low > best:
                            best = p - low
                        if p < low:
                            low = p
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    prices = [int(x) for x in data[1 : 1 + n]]
                    print(max_profit(prices))
                """,
            ),
            cpp=(
                r"""
                // Return the best (sell - buy) with the buy day before the sell day, or 0.
                long long maxProfit(const vector<long long>& prices) {
                    return 0;
                }
                """,
                r"""
                long long maxProfit(const vector<long long>& prices) {
                    long long best = 0, low = prices[0];
                    for (long long p : prices) {
                        best = max(best, p - low);
                        low = min(low, p);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> prices(n);
                    for (auto& p : prices) cin >> p;
                    cout << maxProfit(prices) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the best (sell - buy) with the buy day before the sell day, or 0.
                static long maxProfit(long[] prices) {
                    return 0;
                }
                """,
                r"""
                static long maxProfit(long[] prices) {
                    long best = 0, low = prices[0];
                    for (long p : prices) {
                        best = Math.max(best, p - low);
                        low = Math.min(low, p);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] prices = new long[n];
                    for (int i = 0; i < n; i++) prices[i] = nextLong();
                    System.out.println(maxProfit(prices));
                }
                """,
            ),
        ),
        tests=[
            "6\n42 35 51 30 48 44",
            "4\n90 75 60 20",
            "1\n500",
            "2\n1 1000000000",
            "5\n70 70 70 70 70",
            "7\n20 95 10 30 80 10 100",
            "6\n100 10 120 20 30 200",
            "5\n50 40 30 20 60",
            "3\n5 4 6",
        ],
        big=_big_trade,
    ),
    problem(
        id="food-stall-best-stretch",
        title="Best stretch of days at a food stall",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "dp", "kadane"],
        related=["algo-arr-kadane"],
        statement="""
            A chaat stall's owner records the profit of each day for `n` days. Rainy days are losses, so some
            numbers are negative. For a newspaper story she wants the **best block of consecutive days**: the one
            with the largest total. The block must contain at least one day.

            Print that largest total.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the profit of each day.",
        output_format="Print one integer: the largest sum of a non-empty block of consecutive days.",
        constraints=["1 ≤ n ≤ 10^5", "-10^9 ≤ profit ≤ 10^9 (use 64-bit sums)"],
        hints=[
            "Think about the best block that **ends** at day `i`. How does it relate to the best block ending at day `i - 1`?",
            "The best block ending at `i` either starts fresh at `i`, or extends the best block ending at `i - 1`. Extending only helps if that one is positive.",
            "Keep `cur = max(a[i], cur + a[i])` and the overall maximum of `cur`. Don't start the answer at 0: every day might be a loss.",
        ],
        approach="""
            This is **Kadane's algorithm**. Let `cur` be the best total of a block that ends exactly at today. Either
            the block is just today, or it is yesterday's best block plus today, so
            `cur = max(a[i], cur + a[i])`. The answer is the largest `cur` seen on any day, because every block ends
            somewhere.

            Why it's correct: if the best block ending yesterday has a negative total, dragging it along can only
            lower today's total, so we drop it and start again. If it's positive, keeping it always helps.

            **O(n) time, O(1) space.** Two traps: starting the answer at `0` (wrong when every day is a loss: the
            answer is then the least bad single day), and 32-bit overflow, since `10^5` days of `10^9` reach `10^14`.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def best_block(profit: list[int]) -> int:
                    # Return the largest sum of a non-empty run of consecutive days.
                    return 0
                """,
                r"""
                def best_block(profit: list[int]) -> int:
                    cur = best = profit[0]
                    for x in profit[1:]:
                        cur = x if cur < 0 else cur + x
                        if cur > best:
                            best = cur
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    profit = [int(x) for x in data[1 : 1 + n]]
                    print(best_block(profit))
                """,
            ),
            cpp=(
                r"""
                // Return the largest sum of a non-empty run of consecutive days.
                long long bestBlock(const vector<long long>& profit) {
                    return 0;
                }
                """,
                r"""
                long long bestBlock(const vector<long long>& profit) {
                    long long cur = profit[0], best = profit[0];
                    for (size_t i = 1; i < profit.size(); i++) {
                        cur = max(profit[i], cur + profit[i]);
                        best = max(best, cur);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> profit(n);
                    for (auto& x : profit) cin >> x;
                    cout << bestBlock(profit) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the largest sum of a non-empty run of consecutive days.
                static long bestBlock(long[] profit) {
                    return 0;
                }
                """,
                r"""
                static long bestBlock(long[] profit) {
                    long cur = profit[0], best = profit[0];
                    for (int i = 1; i < profit.length; i++) {
                        cur = Math.max(profit[i], cur + profit[i]);
                        best = Math.max(best, cur);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] profit = new long[n];
                    for (int i = 0; i < n; i++) profit[i] = nextLong();
                    System.out.println(bestBlock(profit));
                }
                """,
            ),
        ),
        tests=[
            "8\n4 -6 3 5 -2 6 -9 2",
            "4\n-7 -3 -8 -5",
            "1\n-12",
            "1\n40",
            "5\n0 0 0 0 0",
            "6\n5 -1 5 -1 5 -100",
            "3\n1000000000 1000000000 1000000000",
            "7\n-2 1 -3 4 -1 2 1",
            "6\n3 -10 3 -10 3 -10",
            "5\n-1 -1 10 -1 -1",
        ],
        big=_big_kadane,
    ),
    problem(
        id="product-of-the-others-mod",
        title="Product of everyone else",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "prefix-sums"],
        related=["algo-arr-prefix"],
        statement="""
            In a classroom game, `n` students stand in a row and each holds a number card. Each student must call
            out the **product of every other student's card**, leaving out their own. Products get huge, so
            everything is taken modulo `1 000 000 007`.

            Some cards show `0`, and you may **not** use division (not even a modular inverse). Print what each
            student calls out, in order.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the cards.",
        output_format="Print `n` integers on one line: for each position, the product of all other cards modulo 1 000 000 007.",
        constraints=["2 ≤ n ≤ 10^5", "0 ≤ card ≤ 10^9"],
        hints=[
            "The product of \"everyone else\" splits into two parts: everyone to the left and everyone to the right.",
            "Product of the left part for every position is a running (prefix) product. The right part is the same thing from the other end.",
            "Fill the answer with prefix products in one pass, then sweep from the right multiplying by a running suffix product. Take `% MOD` after every multiplication.",
        ],
        approach="""
            For position `i`, the answer is `(a[0]·…·a[i-1]) · (a[i+1]·…·a[n-1])`: a **prefix product** times a
            **suffix product**. Make one pass left to right storing the running product *before* each position in the
            answer array, then one pass right to left multiplying each entry by the running product *after* it. Both
            running products start at 1, so the ends work without special cases.

            Why not divide the total by `a[i]`? A zero card breaks division, and with one zero every other position
            gets 0 while the zero's own position gets a real product. Prefix and suffix products handle zeros with no
            case analysis.

            **O(n) time** and O(1) extra space besides the output. Trap: in C++ and Java, reduce after every
            multiplication and use 64-bit numbers, since two values below `10^9 + 7` multiply to almost `10^18`.
        """,
        complexity="O(n) time, O(1) extra space besides the output",
        **_progs(
            py=(
                r"""
                MOD = 1_000_000_007


                def others_product(cards: list[int]) -> list[int]:
                    # Return a list where entry i is the product of all cards except cards[i], modulo MOD.
                    return []
                """,
                r"""
                MOD = 1_000_000_007


                def others_product(cards: list[int]) -> list[int]:
                    n = len(cards)
                    out = [1] * n
                    left = 1
                    for i in range(n):
                        out[i] = left
                        left = left * cards[i] % MOD
                    right = 1
                    for i in range(n - 1, -1, -1):
                        out[i] = out[i] * right % MOD
                        right = right * cards[i] % MOD
                    return out
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    cards = [int(x) for x in data[1 : 1 + n]]
                    print(" ".join(map(str, others_product(cards))))
                """,
            ),
            cpp=(
                r"""
                const long long MOD = 1000000007LL;

                // Return a vector where entry i is the product of all cards except cards[i], modulo MOD.
                vector<long long> othersProduct(const vector<long long>& cards) {
                    return {};
                }
                """,
                r"""
                const long long MOD = 1000000007LL;

                vector<long long> othersProduct(const vector<long long>& cards) {
                    int n = cards.size();
                    vector<long long> out(n, 1);
                    long long left = 1;
                    for (int i = 0; i < n; i++) {
                        out[i] = left;
                        left = left * (cards[i] % MOD) % MOD;
                    }
                    long long right = 1;
                    for (int i = n - 1; i >= 0; i--) {
                        out[i] = out[i] * right % MOD;
                        right = right * (cards[i] % MOD) % MOD;
                    }
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> cards(n);
                    for (auto& x : cards) cin >> x;
                    vector<long long> out = othersProduct(cards);
                    for (size_t i = 0; i < out.size(); i++) cout << out[i] << (i + 1 < out.size() ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                static final long MOD = 1_000_000_007L;

                // Return an array where entry i is the product of all cards except cards[i], modulo MOD.
                static long[] othersProduct(long[] cards) {
                    return new long[0];
                }
                """,
                r"""
                static final long MOD = 1_000_000_007L;

                static long[] othersProduct(long[] cards) {
                    int n = cards.length;
                    long[] out = new long[n];
                    long left = 1;
                    for (int i = 0; i < n; i++) {
                        out[i] = left;
                        left = left * (cards[i] % MOD) % MOD;
                    }
                    long right = 1;
                    for (int i = n - 1; i >= 0; i--) {
                        out[i] = out[i] * right % MOD;
                        right = right * (cards[i] % MOD) % MOD;
                    }
                    return out;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] cards = new long[n];
                    for (int i = 0; i < n; i++) cards[i] = nextLong();
                    long[] out = othersProduct(cards);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < out.length; i++) sb.append(i > 0 ? " " : "").append(out[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "4\n2 3 5 4",
            "5\n6 0 2 7 1",
            "2\n9 11",
            "3\n0 4 0",
            "4\n1 1 1 1",
            "3\n1000000000 1000000000 1000000000",
            "5\n7 3 0 2 5",
            "6\n10 20 30 40 50 60",
            "2\n0 0",
        ],
        big=_big_product,
    ),
    problem(
        id="station-crowd-range-totals",
        title="Platform crowd totals after announcements",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "prefix-sums"],
        related=["algo-arr-prefix"],
        statement="""
            A railway line has `n` stations numbered `1..n`, and station `i` starts with `a[i]` people waiting.
            Then `u` announcements happen. Announcement `l r v` changes the crowd at **every** station from `l` to
            `r` by `v` (negative `v` means people leave).

            After all announcements, the control room asks `q` questions `l r`: how many people are waiting in
            total across stations `l..r`? Answer each one.
        """,
        input_format="""
            The first line has `n u q`. The second line has `n` integers `a[1..n]`. The next `u` lines each have
            `l r v`. The next `q` lines each have `l r`.
        """,
        output_format="Print `q` lines: the total for each question, in order.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ u ≤ 10^5", "1 ≤ q ≤ 10^5", "1 ≤ l ≤ r ≤ n", "-10^9 ≤ a[i] ≤ 10^9", "-10^4 ≤ v ≤ 10^4"],
        hints=[
            "Applying each announcement station by station is O(n) per announcement. You only need the final crowds, not the ones in between.",
            "Record an announcement with two marks: `+v` at `l` and `-v` at `r + 1`. A running sum of these marks gives each station's total change (a difference array).",
            "Once you know the final crowd at each station, a prefix sum array answers every question as `pre[r] - pre[l-1]`.",
        ],
        approach="""
            Two classic tools in a row. First a **difference array**: for each announcement add `v` to `d[l]` and
            subtract it from `d[r+1]`. The running sum of `d` up to station `i` is exactly the total change at `i`,
            because each announcement adds `v` from `l` onwards and takes it back after `r`. That's O(1) per
            announcement plus one O(n) sweep.

            Then **prefix sums**: `pre[i] = crowd[1] + … + crowd[i]`, so a question `l r` is
            `pre[r] - pre[l-1]` in O(1).

            Total **O(n + u + q) time, O(n) space**, against O(n·u + n·q) for the direct way. Traps: size `d` as
            `n + 2` so `r + 1` never falls off the end, keep indices 1-based or convert carefully, and use 64-bit
            sums since a total can reach about `2·10^14`. This trick only works because all updates come before
            all questions; mixed updates and questions need a Fenwick or segment tree.
        """,
        complexity="O(n + u + q) time, O(n) space",
        **_progs(
            py=(
                r"""
                def range_totals(a: list[int], updates: list[tuple[int, int, int]], queries: list[tuple[int, int]]) -> list[int]:
                    # a is 0-based; updates (l, r, v) and queries (l, r) are 1-based and inclusive.
                    # Return the answer to each query after all updates.
                    return []
                """,
                r"""
                def range_totals(a: list[int], updates: list[tuple[int, int, int]], queries: list[tuple[int, int]]) -> list[int]:
                    n = len(a)
                    diff = [0] * (n + 2)
                    for l, r, v in updates:
                        diff[l] += v
                        diff[r + 1] -= v
                    pre = [0] * (n + 1)
                    change = total = 0
                    for i in range(1, n + 1):
                        change += diff[i]
                        total += a[i - 1] + change
                        pre[i] = total
                    return [pre[r] - pre[l - 1] for l, r in queries]
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, u, q = int(data[0]), int(data[1]), int(data[2])
                    a = [int(x) for x in data[3 : 3 + n]]
                    p = 3 + n
                    updates = []
                    for _ in range(u):
                        updates.append((int(data[p]), int(data[p + 1]), int(data[p + 2])))
                        p += 3
                    queries = []
                    for _ in range(q):
                        queries.append((int(data[p]), int(data[p + 1])))
                        p += 2
                    print("\n".join(map(str, range_totals(a, updates, queries))))
                """,
            ),
            cpp=(
                r"""
                // a is 0-based; updates {l, r, v} and queries {l, r} are 1-based and inclusive.
                // Return the answer to each query after all updates.
                vector<long long> rangeTotals(const vector<long long>& a, const vector<array<long long, 3>>& updates,
                                              const vector<pair<int, int>>& queries) {
                    return {};
                }
                """,
                r"""
                vector<long long> rangeTotals(const vector<long long>& a, const vector<array<long long, 3>>& updates,
                                              const vector<pair<int, int>>& queries) {
                    int n = a.size();
                    vector<long long> diff(n + 2, 0), pre(n + 1, 0);
                    for (const auto& [l, r, v] : updates) {
                        diff[l] += v;
                        diff[r + 1] -= v;
                    }
                    long long change = 0;
                    for (int i = 1; i <= n; i++) {
                        change += diff[i];
                        pre[i] = pre[i - 1] + a[i - 1] + change;
                    }
                    vector<long long> out;
                    out.reserve(queries.size());
                    for (auto [l, r] : queries) out.push_back(pre[r] - pre[l - 1]);
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, u, q;
                    cin >> n >> u >> q;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    vector<array<long long, 3>> updates(u);
                    for (auto& up : updates) cin >> up[0] >> up[1] >> up[2];
                    vector<pair<int, int>> queries(q);
                    for (auto& [l, r] : queries) cin >> l >> r;
                    for (long long x : rangeTotals(a, updates, queries)) cout << x << '\n';
                }
                """,
            ),
            java=(
                r"""
                // a is 0-based; updates[k] = {l, r, v} and queries[k] = {l, r} are 1-based and inclusive.
                // Return the answer to each query after all updates.
                static long[] rangeTotals(long[] a, long[][] updates, int[][] queries) {
                    return new long[0];
                }
                """,
                r"""
                static long[] rangeTotals(long[] a, long[][] updates, int[][] queries) {
                    int n = a.length;
                    long[] diff = new long[n + 2];
                    long[] pre = new long[n + 1];
                    for (long[] up : updates) {
                        diff[(int) up[0]] += up[2];
                        diff[(int) up[1] + 1] -= up[2];
                    }
                    long change = 0;
                    for (int i = 1; i <= n; i++) {
                        change += diff[i];
                        pre[i] = pre[i - 1] + a[i - 1] + change;
                    }
                    long[] out = new long[queries.length];
                    for (int k = 0; k < queries.length; k++) out[k] = pre[queries[k][1]] - pre[queries[k][0] - 1];
                    return out;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt(), u = nextInt(), q = nextInt();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    long[][] updates = new long[u][3];
                    for (int k = 0; k < u; k++) {
                        updates[k][0] = nextLong();
                        updates[k][1] = nextLong();
                        updates[k][2] = nextLong();
                    }
                    int[][] queries = new int[q][2];
                    for (int k = 0; k < q; k++) {
                        queries[k][0] = nextInt();
                        queries[k][1] = nextInt();
                    }
                    StringBuilder sb = new StringBuilder();
                    for (long x : rangeTotals(a, updates, queries)) sb.append(x).append('\n');
                    System.out.print(sb);
                }
                """,
            ),
        ),
        tests=[
            "5 2 3\n10 20 30 40 50\n2 4 5\n1 3 -10\n1 5\n2 2\n4 5",
            "4 0 2\n3 -1 4 -1\n1 4\n2 3",
            "1 1 1\n7\n1 1 -7\n1 1",
            "6 3 4\n0 0 0 0 0 0\n1 6 1\n3 3 10\n6 6 -2\n1 1\n3 3\n6 6\n1 6",
            "3 2 2\n1000000000 1000000000 1000000000\n1 3 10000\n2 2 -10000\n1 3\n2 3",
            "5 1 2\n-5 -4 -3 -2 -1\n5 5 100\n5 5\n1 4",
            "4 4 1\n1 1 1 1\n1 1 1\n2 2 2\n3 3 3\n4 4 4\n1 4",
        ],
        big=_big_ranges,
    ),
    problem(
        id="stretches-adding-to-k",
        title="Count stretches that add up to k",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "prefix-sums", "hashing"],
        related=["algo-arr-prefix", "algo-hash-patterns"],
        statement="""
            A cricket scorer has the net run change of each over for `n` overs: positive for runs scored, negative
            after penalty adjustments. A commentator asks: how many **stretches of consecutive overs** have a total
            of exactly `k`?

            Count every pair `(i, j)` with `i ≤ j` such that `a[i] + a[i+1] + … + a[j] = k`.
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers.",
        output_format="Print one integer: the number of stretches whose sum is exactly `k`.",
        constraints=["1 ≤ n ≤ 10^5", "-10^4 ≤ a[i] ≤ 10^4", "-10^9 ≤ k ≤ 10^9", "the count can exceed 32 bits"],
        hints=[
            "With prefix sums `P`, the stretch `i..j` adds to `P[j+1] - P[i]`. What must an earlier prefix sum equal for a stretch ending at `j` to work?",
            "For a stretch ending at `j` we need an earlier prefix sum equal to `P[j+1] - k`. You want to count how many there are, quickly.",
            "Keep a hash map from prefix sum to how many times it has appeared, seeded with `{0: 1}`. Look up before you insert.",
        ],
        approach="""
            Let `P` be the running prefix sum. A stretch ending at the current position has sum `k` exactly when some
            **earlier** prefix sum equals `P - k`. So walk once, and keep a hash map `count[s]` = how many earlier
            prefixes had sum `s`. At each element, update `P`, add `count[P - k]` to the answer, then record `P`.

            The map starts as `{0: 1}` for the empty prefix, so stretches starting at index 0 are counted. Looking up
            before inserting stops a zero-length stretch being counted when `k = 0`.

            Sliding windows don't work here because values can be negative: growing the window can lower the sum.

            **O(n) expected time, O(n) space.** Traps: the answer can be about `n²/2 ≈ 5·10^9`, so use a 64-bit
            counter, and forgetting the `{0: 1}` seed misses every stretch that starts at the first over.
        """,
        complexity="O(n) expected time, O(n) space",
        **_progs(
            py=(
                r"""
                def count_stretches(a: list[int], k: int) -> int:
                    # Return how many contiguous stretches of a sum to exactly k.
                    return 0
                """,
                r"""
                def count_stretches(a: list[int], k: int) -> int:
                    seen = {0: 1}
                    prefix = 0
                    total = 0
                    for x in a:
                        prefix += x
                        total += seen.get(prefix - k, 0)
                        seen[prefix] = seen.get(prefix, 0) + 1
                    return total
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    print(count_stretches(a, k))
                """,
            ),
            cpp=(
                r"""
                // Return how many contiguous stretches of a sum to exactly k.
                long long countStretches(const vector<long long>& a, long long k) {
                    return 0;
                }
                """,
                r"""
                long long countStretches(const vector<long long>& a, long long k) {
                    unordered_map<long long, long long> seen;
                    seen.reserve(a.size() * 2 + 1);
                    seen[0] = 1;
                    long long prefix = 0, total = 0;
                    for (long long x : a) {
                        prefix += x;
                        auto it = seen.find(prefix - k);
                        if (it != seen.end()) total += it->second;
                        seen[prefix]++;
                    }
                    return total;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long k;
                    cin >> n >> k;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    cout << countStretches(a, k) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return how many contiguous stretches of a sum to exactly k.
                static long countStretches(long[] a, long k) {
                    return 0;
                }
                """,
                r"""
                static long countStretches(long[] a, long k) {
                    HashMap<Long, Integer> seen = new HashMap<>();
                    seen.put(0L, 1);
                    long prefix = 0, total = 0;
                    for (long x : a) {
                        prefix += x;
                        total += seen.getOrDefault(prefix - k, 0);
                        seen.merge(prefix, 1, Integer::sum);
                    }
                    return total;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long k = nextLong();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    System.out.println(countStretches(a, k));
                }
                """,
            ),
        ),
        tests=[
            "6 5\n2 3 -1 4 2 3",
            "5 0\n0 0 0 0 0",
            "1 4\n4",
            "1 4\n5",
            "6 0\n1 -1 1 -1 1 -1",
            "5 -3\n-1 -2 3 -3 0",
            "4 1000000000\n1 2 3 4",
            "7 6\n6 0 0 6 -6 6 0",
            "5 2\n1 1 1 1 1",
        ],
        big=_big_sum_k,
    ),
    problem(
        id="rotate-coach-order-right",
        title="Rotate the coach order",
        difficulty="easy",
        track="dsa",
        patterns=["arrays", "two-pointers"],
        related=["algo-arr-basics"],
        statement="""
            A train's `n` coaches carry numbers, listed from engine to end. In the yard, the last coach is unhooked
            and attached at the front, and this is repeated `k` times. Print the final order.

            Try to do it **in place**, without a second array, and without actually moving coaches one step at a
            time (`k` can be huge).
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers: the coach numbers in order.",
        output_format="Print the `n` numbers after rotating right by `k`, on one line.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ k ≤ 10^9", "-10^9 ≤ value ≤ 10^9"],
        hints=[
            "Rotating by `n` gives back the same order, so only `k mod n` matters.",
            "After rotating right by `k`, the last `k` items come first, in their original order, followed by the rest.",
            "Reverse the whole array, then reverse the first `k` items, then reverse the remaining `n - k`.",
        ],
        approach="""
            First reduce `k` to `k mod n`, since every full turn restores the original order. The goal is: the last
            `k` items, then the first `n - k`, each block in its original order.

            The **triple reversal** trick does this in place. Reversing the whole array puts the last `k` items at
            the front, but backwards, and the rest after them, also backwards. Reversing each block on its own fixes
            the order inside it. Each reversal is a two-pointer swap from both ends.

            Every element is swapped at most twice, so it's **O(n) time and O(1) extra space**. A copy into a new
            array with `b[(i + k) % n] = a[i]` is also O(n) but uses O(n) memory.

            Traps: not reducing `k` first (simulating `10^9` single steps is far too slow, and `k > n` breaks the
            block reversals), and an off-by-one when `k mod n` is 0.
        """,
        complexity="O(n) time, O(1) extra space",
        **_progs(
            py=(
                r"""
                def rotate_right(a: list[int], k: int) -> None:
                    # Rotate a to the right by k positions, in place.
                    pass
                """,
                r"""
                def rotate_right(a: list[int], k: int) -> None:
                    n = len(a)
                    k %= n

                    def reverse(i: int, j: int) -> None:
                        while i < j:
                            a[i], a[j] = a[j], a[i]
                            i += 1
                            j -= 1

                    reverse(0, n - 1)
                    reverse(0, k - 1)
                    reverse(k, n - 1)
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    rotate_right(a, k)
                    print(" ".join(map(str, a)))
                """,
            ),
            cpp=(
                r"""
                // Rotate a to the right by k positions, in place.
                void rotateRight(vector<long long>& a, long long k) {
                }
                """,
                r"""
                void rotateRight(vector<long long>& a, long long k) {
                    int n = a.size();
                    int s = k % n;
                    reverse(a.begin(), a.end());
                    reverse(a.begin(), a.begin() + s);
                    reverse(a.begin() + s, a.end());
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long k;
                    cin >> n >> k;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    rotateRight(a, k);
                    for (int i = 0; i < n; i++) cout << a[i] << (i + 1 < n ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                // Rotate a to the right by k positions, in place.
                static void rotateRight(long[] a, long k) {
                }
                """,
                r"""
                static void reverse(long[] a, int i, int j) {
                    while (i < j) {
                        long t = a[i];
                        a[i++] = a[j];
                        a[j--] = t;
                    }
                }

                static void rotateRight(long[] a, long k) {
                    int n = a.length;
                    int s = (int) (k % n);
                    reverse(a, 0, n - 1);
                    reverse(a, 0, s - 1);
                    reverse(a, s, n - 1);
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long k = nextLong();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    rotateRight(a, k);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < n; i++) sb.append(i > 0 ? " " : "").append(a[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "6 2\n11 12 13 14 15 16",
            "4 9\n5 6 7 8",
            "1 1000000000\n42",
            "5 0\n1 2 3 4 5",
            "5 5\n1 2 3 4 5",
            "3 1\n-1 -2 -3",
            "7 3\n4 4 1 4 4 2 4",
            "2 1\n1000000000 -1000000000",
            "8 15\n1 2 3 4 5 6 7 8",
        ],
        big=_big_rotate,
    ),
    problem(
        id="missing-token-zero-to-n",
        title="The missing token number",
        difficulty="easy",
        track="dsa",
        patterns=["arrays", "math", "bit-manipulation"],
        related=["algo-arr-cyclic"],
        statement="""
            A clinic hands out token numbers `0, 1, 2, …, n` each morning, which is `n + 1` tokens. At noon the
            receptionist finds only `n` tokens in the box, all different, in no particular order. Exactly one token
            is missing.

            Print the missing number using O(1) extra memory.
        """,
        input_format="The first line has `n`. The second line has `n` distinct integers from `0..n`.",
        output_format="Print the missing number.",
        constraints=["1 ≤ n ≤ 10^5", "the values are distinct and lie in 0..n"],
        hints=[
            "You know exactly which numbers *should* be there. What do you know about their total?",
            "`0 + 1 + … + n = n(n+1)/2`. Compare it with the total of what you actually have.",
            "XOR works too and can't overflow: XOR all of `0..n` together with all the values; equal pairs cancel out.",
        ],
        approach="""
            The full set `0..n` has a known sum, `n(n+1)/2`. The tokens in the box have that sum minus the missing
            one, so **missing = n(n+1)/2 − (sum of the values)**. One pass, O(1) extra space.

            An overflow-free alternative is **XOR**: `x ^ x = 0` and XOR is order-independent, so XOR-ing every
            number in `0..n` with every value leaves only the number that appeared once, the missing one.

            Sorting and scanning for the first gap also works but costs O(n log n). A boolean "seen" array is O(n)
            time but O(n) memory. Cyclic sort (place each value at its own index, then look for the index that
            doesn't hold itself) is a useful pattern for harder versions, like finding several missing numbers.

            **O(n) time, O(1) space.** Traps: the missing number can be `0` or `n` itself, so don't assume it lies
            strictly inside, and in C++/Java use 64-bit for the sum formula on larger inputs.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def missing_token(tokens: list[int]) -> int:
                    # tokens holds n distinct values from 0..n; return the one value that is absent.
                    return -1
                """,
                r"""
                def missing_token(tokens: list[int]) -> int:
                    n = len(tokens)
                    return n * (n + 1) // 2 - sum(tokens)
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    tokens = [int(x) for x in data[1 : 1 + n]]
                    print(missing_token(tokens))
                """,
            ),
            cpp=(
                r"""
                // tokens holds n distinct values from 0..n; return the one value that is absent.
                long long missingToken(const vector<long long>& tokens) {
                    return -1;
                }
                """,
                r"""
                long long missingToken(const vector<long long>& tokens) {
                    long long n = tokens.size();
                    long long acc = n;
                    for (long long i = 0; i < n; i++) acc ^= i ^ tokens[i];
                    return acc;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> tokens(n);
                    for (auto& x : tokens) cin >> x;
                    cout << missingToken(tokens) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // tokens holds n distinct values from 0..n; return the one value that is absent.
                static long missingToken(long[] tokens) {
                    return -1;
                }
                """,
                r"""
                static long missingToken(long[] tokens) {
                    long n = tokens.length;
                    long total = n * (n + 1) / 2;
                    for (long x : tokens) total -= x;
                    return total;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] tokens = new long[n];
                    for (int i = 0; i < n; i++) tokens[i] = nextLong();
                    System.out.println(missingToken(tokens));
                }
                """,
            ),
        ),
        tests=[
            "5\n4 0 5 1 3",
            "3\n1 2 3",
            "1\n0",
            "1\n1",
            "4\n0 1 2 3",
            "6\n6 5 4 2 1 0",
            "7\n7 0 6 1 5 2 3",
            "2\n2 0",
        ],
        big=_big_missing,
    ),
    problem(
        id="merge-two-sorted-merit-lists",
        title="Merge two sorted merit lists",
        difficulty="easy",
        track="dsa",
        patterns=["arrays", "two-pointers", "sorting"],
        related=["algo-arr-two-pointers"],
        statement="""
            Two coaching centres each publish a merit list of test scores in **non-decreasing** order. The board
            wants one combined list, also in non-decreasing order, with every score from both lists (duplicates
            kept).

            Merge them in O(n + m) time, without sorting again.
        """,
        input_format="""
            The first line has `n` and `m`. The second line has `n` sorted integers (empty if `n = 0`). The third
            line has `m` sorted integers (empty if `m = 0`).
        """,
        output_format="Print the `n + m` merged scores on one line.",
        constraints=["0 ≤ n, m ≤ 10^5", "1 ≤ n + m", "-10^9 ≤ score ≤ 10^9", "each list is sorted in non-decreasing order"],
        hints=[
            "The smallest score overall is at the front of one of the two lists.",
            "Keep one pointer per list. Take the smaller front element, append it, and move that pointer.",
            "When one list runs out, copy the rest of the other. For an in-place version, fill from the back instead.",
        ],
        approach="""
            Keep a pointer `i` into the first list and `j` into the second. At each step the next element of the
            merged list must be `min(a[i], b[j])`, since both lists are sorted and everything already taken is no
            larger. Take it, advance that pointer, and repeat. When one list is used up, the remainder of the other
            is already sorted and goes on the end.

            Each element is looked at once: **O(n + m) time**. Concatenating and sorting is simpler to write but
            costs O((n+m) log(n+m)) and ignores the order you were given.

            For the classic in-place variant, where the first array has `m` empty slots at the end, run the same
            idea **from the back**: compare the largest remaining elements and write into the last free slot, so
            nothing unread is ever overwritten.

            Traps: forgetting the leftover tail of one list, and empty lists (`n = 0` or `m = 0`).
        """,
        complexity="O(n + m) time",
        **_progs(
            py=(
                r"""
                def merge_lists(a: list[int], b: list[int]) -> list[int]:
                    # a and b are sorted; return one sorted list with all their elements.
                    return []
                """,
                r"""
                def merge_lists(a: list[int], b: list[int]) -> list[int]:
                    out = []
                    i = j = 0
                    while i < len(a) and j < len(b):
                        if a[i] <= b[j]:
                            out.append(a[i])
                            i += 1
                        else:
                            out.append(b[j])
                            j += 1
                    out.extend(a[i:])
                    out.extend(b[j:])
                    return out
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, m = int(data[0]), int(data[1])
                    a = [int(x) for x in data[2 : 2 + n]]
                    b = [int(x) for x in data[2 + n : 2 + n + m]]
                    print(" ".join(map(str, merge_lists(a, b))))
                """,
            ),
            cpp=(
                r"""
                // a and b are sorted; return one sorted vector with all their elements.
                vector<long long> mergeLists(const vector<long long>& a, const vector<long long>& b) {
                    return {};
                }
                """,
                r"""
                vector<long long> mergeLists(const vector<long long>& a, const vector<long long>& b) {
                    vector<long long> out;
                    out.reserve(a.size() + b.size());
                    size_t i = 0, j = 0;
                    while (i < a.size() && j < b.size()) out.push_back(a[i] <= b[j] ? a[i++] : b[j++]);
                    while (i < a.size()) out.push_back(a[i++]);
                    while (j < b.size()) out.push_back(b[j++]);
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, m;
                    cin >> n >> m;
                    vector<long long> a(n), b(m);
                    for (auto& x : a) cin >> x;
                    for (auto& x : b) cin >> x;
                    vector<long long> out = mergeLists(a, b);
                    for (size_t i = 0; i < out.size(); i++) cout << out[i] << (i + 1 < out.size() ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                // a and b are sorted; return one sorted array with all their elements.
                static long[] mergeLists(long[] a, long[] b) {
                    return new long[0];
                }
                """,
                r"""
                static long[] mergeLists(long[] a, long[] b) {
                    long[] out = new long[a.length + b.length];
                    int i = 0, j = 0, k = 0;
                    while (i < a.length && j < b.length) out[k++] = a[i] <= b[j] ? a[i++] : b[j++];
                    while (i < a.length) out[k++] = a[i++];
                    while (j < b.length) out[k++] = b[j++];
                    return out;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt(), m = nextInt();
                    long[] a = new long[n], b = new long[m];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    for (int i = 0; i < m; i++) b[i] = nextLong();
                    long[] out = mergeLists(a, b);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < out.length; i++) sb.append(i > 0 ? " " : "").append(out[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "4 3\n35 60 72 90\n40 60 95",
            "3 0\n-5 0 5\n",
            "0 2\n\n7 8",
            "1 1\n3\n3",
            "5 5\n1 3 5 7 9\n2 4 6 8 10",
            "3 4\n100 200 300\n1 2 3 4",
            "4 2\n-1000000000 -1000000000 0 1000000000\n-1000000000 1000000000",
            "2 3\n5 5\n5 5 5",
        ],
        big=_big_merge,
    ),
    problem(
        id="ballot-values-above-third",
        title="Candidates with more than a third of the votes",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "boyer-moore", "counting"],
        related=["algo-arr-voting"],
        statement="""
            A college election records `n` votes, each a candidate's roll number. The rules say a candidate wins a
            committee seat if they get **strictly more than `⌊n/3⌋` votes**.

            Print every such roll number in increasing order, or `-1` if nobody qualifies. Aim for O(n) time and O(1)
            extra memory.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the votes.",
        output_format="Print the qualifying roll numbers in increasing order on one line, or `-1`.",
        constraints=["1 ≤ n ≤ 10^5", "-10^9 ≤ vote ≤ 10^9"],
        hints=[
            "How many different candidates can each have more than a third of the votes at the same time?",
            "At most two. Generalise majority voting: keep two candidates with counters, and when a vote matches neither and both counters are positive, cancel one vote from each.",
            "The voting pass only gives *possible* winners. Count both candidates again in a second pass before printing.",
        ],
        approach="""
            At most **two** values can each exceed `n/3` votes, since three of them would need more than `n` votes.
            The **Boyer–Moore voting** idea extends to two slots: keep two candidates with counters. A vote for a
            candidate increments its counter; a vote into an empty slot (counter 0) takes it; any other vote
            decrements both counters, which throws away three distinct votes together.

            Why it works: each cancellation removes three different values, which can happen at most `n/3` times.
            A value with more than `n/3` votes can't be fully cancelled, so it survives in a slot. The survivors are
            only candidates, though, so a **second pass counts them** and keeps those above `⌊n/3⌋`.

            **O(n) time, O(1) space.** A hash map of counts is simpler and also O(n), but uses O(n) memory. Traps:
            skipping the verification pass, letting both slots hold the same value (check the matches before the
            empty-slot case), and forgetting the sorted output order.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def strong_candidates(votes: list[int]) -> list[int]:
                    # Return the values seen more than len(votes) // 3 times, in increasing order.
                    return []
                """,
                r"""
                def strong_candidates(votes: list[int]) -> list[int]:
                    c1 = c2 = None
                    n1 = n2 = 0
                    for v in votes:
                        if v == c1:
                            n1 += 1
                        elif v == c2:
                            n2 += 1
                        elif n1 == 0:
                            c1, n1 = v, 1
                        elif n2 == 0:
                            c2, n2 = v, 1
                        else:
                            n1 -= 1
                            n2 -= 1
                    limit = len(votes) // 3
                    return sorted(c for c in {c1, c2} if c is not None and votes.count(c) > limit)
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    votes = [int(x) for x in data[1 : 1 + n]]
                    ans = strong_candidates(votes)
                    print(" ".join(map(str, ans)) if ans else -1)
                """,
            ),
            cpp=(
                r"""
                // Return the values seen more than votes.size() / 3 times, in increasing order.
                vector<long long> strongCandidates(const vector<long long>& votes) {
                    return {};
                }
                """,
                r"""
                vector<long long> strongCandidates(const vector<long long>& votes) {
                    long long c1 = LLONG_MIN, c2 = LLONG_MAX;
                    int n1 = 0, n2 = 0;
                    for (long long v : votes) {
                        if (n1 > 0 && v == c1) n1++;
                        else if (n2 > 0 && v == c2) n2++;
                        else if (n1 == 0) c1 = v, n1 = 1;
                        else if (n2 == 0) c2 = v, n2 = 1;
                        else n1--, n2--;
                    }
                    vector<long long> out;
                    size_t limit = votes.size() / 3;
                    for (long long c : {c1, c2}) {
                        if (c == LLONG_MIN || c == LLONG_MAX) continue;
                        if ((size_t)count(votes.begin(), votes.end(), c) > limit && find(out.begin(), out.end(), c) == out.end())
                            out.push_back(c);
                    }
                    sort(out.begin(), out.end());
                    return out;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> votes(n);
                    for (auto& x : votes) cin >> x;
                    vector<long long> out = strongCandidates(votes);
                    if (out.empty()) cout << -1 << '\n';
                    for (size_t i = 0; i < out.size(); i++) cout << out[i] << (i + 1 < out.size() ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                // Return the values seen more than votes.length / 3 times, in increasing order.
                static long[] strongCandidates(long[] votes) {
                    return new long[0];
                }
                """,
                r"""
                static long[] strongCandidates(long[] votes) {
                    long c1 = 0, c2 = 0;
                    int n1 = 0, n2 = 0;
                    for (long v : votes) {
                        if (n1 > 0 && v == c1) n1++;
                        else if (n2 > 0 && v == c2) n2++;
                        else if (n1 == 0) { c1 = v; n1 = 1; }
                        else if (n2 == 0) { c2 = v; n2 = 1; }
                        else { n1--; n2--; }
                    }
                    int f1 = 0, f2 = 0;
                    for (long v : votes) {
                        if (v == c1) f1++;
                        else if (v == c2) f2++;
                    }
                    int limit = votes.length / 3;
                    TreeSet<Long> out = new TreeSet<>();
                    if (f1 > limit) out.add(c1);
                    if (f2 > limit) out.add(c2);
                    long[] res = new long[out.size()];
                    int k = 0;
                    for (long c : out) res[k++] = c;
                    return res;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] votes = new long[n];
                    for (int i = 0; i < n; i++) votes[i] = nextLong();
                    long[] out = strongCandidates(votes);
                    StringBuilder sb = new StringBuilder();
                    if (out.length == 0) sb.append(-1);
                    for (int i = 0; i < out.length; i++) sb.append(i > 0 ? " " : "").append(out[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "7\n12 7 12 3 7 12 7",
            "6\n1 2 3 4 5 6",
            "1\n-8",
            "2\n5 9",
            "2\n4 4",
            "9\n2 2 2 1 1 1 3 3 3",
            "10\n6 6 6 6 1 2 3 4 5 6",
            "8\n-1000000000 1000000000 -1000000000 1000000000 -1000000000 1000000000 0 0",
            "3\n0 0 1",
            "5\n3 3 1 2 3",
        ],
        big=_big_third,
    ),
    problem(
        id="next-seating-arrangement",
        title="The next seating arrangement",
        difficulty="medium",
        track="dsa",
        patterns=["arrays", "two-pointers", "greedy"],
        related=["algo-arr-basics"],
        statement="""
            A wedding planner writes each seating plan as a row of guest numbers and tries the plans in **dictionary
            (lexicographic) order**. Given the current plan, print the very next one: the smallest arrangement of
            the same numbers that is strictly larger.

            If the current plan is already the largest, the planner wraps around to the smallest arrangement (all
            numbers in increasing order). Numbers can repeat. Do it in place with O(1) extra memory.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the current arrangement.",
        output_format="Print the next arrangement on one line.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ value ≤ 10^9"],
        hints=[
            "To get the *smallest* increase, change as far to the right as possible. Which suffix is already at its largest arrangement?",
            "Find the rightmost `i` with `a[i] < a[i+1]`. Everything after `i` is non-increasing, so it can't grow on its own; `a[i]` has to go up.",
            "Swap `a[i]` with the rightmost element after it that is larger than `a[i]`, then reverse the suffix after `i`. If no such `i` exists, reverse the whole array.",
        ],
        approach="""
            Scan from the right for the first position `i` with `a[i] < a[i+1]`, the **pivot**. The suffix after it
            is non-increasing, which means it is already the largest arrangement of its own numbers, so any bigger
            plan must increase position `i`.

            To increase it as little as possible, swap `a[i]` with the **smallest value in the suffix that is still
            larger than `a[i]`**. Because the suffix is non-increasing, that's the rightmost element greater than
            `a[i]`. After the swap the suffix is still non-increasing, so **reversing** it makes it as small as
            possible.

            If no pivot exists, the whole row is non-increasing (the largest plan), and reversing all of it gives the
            smallest, which is the wrap-around the planner wants.

            **O(n) time, O(1) space.** Traps: using `≤` and `≥` the wrong way with duplicates (use strict `<` for
            the pivot and strict `>` for the swap target), and sorting the suffix instead of reversing it, which
            costs O(n log n) for no reason.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def next_arrangement(a: list[int]) -> None:
                    # Change a in place into the next larger arrangement (or the smallest one if a is the largest).
                    pass
                """,
                r"""
                def next_arrangement(a: list[int]) -> None:
                    n = len(a)
                    i = n - 2
                    while i >= 0 and a[i] >= a[i + 1]:
                        i -= 1
                    if i >= 0:
                        j = n - 1
                        while a[j] <= a[i]:
                            j -= 1
                        a[i], a[j] = a[j], a[i]
                    a[i + 1 :] = a[i + 1 :][::-1]
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    a = [int(x) for x in data[1 : 1 + n]]
                    next_arrangement(a)
                    print(" ".join(map(str, a)))
                """,
            ),
            cpp=(
                r"""
                // Change a in place into the next larger arrangement (or the smallest one if a is the largest).
                void nextArrangement(vector<long long>& a) {
                }
                """,
                r"""
                void nextArrangement(vector<long long>& a) {
                    int n = a.size();
                    int i = n - 2;
                    while (i >= 0 && a[i] >= a[i + 1]) i--;
                    if (i >= 0) {
                        int j = n - 1;
                        while (a[j] <= a[i]) j--;
                        swap(a[i], a[j]);
                    }
                    reverse(a.begin() + (i + 1), a.end());
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> a(n);
                    for (auto& x : a) cin >> x;
                    nextArrangement(a);
                    for (int i = 0; i < n; i++) cout << a[i] << (i + 1 < n ? ' ' : '\n');
                }
                """,
            ),
            java=(
                r"""
                // Change a in place into the next larger arrangement (or the smallest one if a is the largest).
                static void nextArrangement(long[] a) {
                }
                """,
                r"""
                static void nextArrangement(long[] a) {
                    int n = a.length;
                    int i = n - 2;
                    while (i >= 0 && a[i] >= a[i + 1]) i--;
                    if (i >= 0) {
                        int j = n - 1;
                        while (a[j] <= a[i]) j--;
                        long t = a[i];
                        a[i] = a[j];
                        a[j] = t;
                    }
                    for (int l = i + 1, r = n - 1; l < r; l++, r--) {
                        long t = a[l];
                        a[l] = a[r];
                        a[r] = t;
                    }
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    nextArrangement(a);
                    StringBuilder sb = new StringBuilder();
                    for (int i = 0; i < n; i++) sb.append(i > 0 ? " " : "").append(a[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "5\n2 5 4 3 1",
            "4\n9 6 6 2",
            "1\n7",
            "3\n1 2 3",
            "3\n1 1 1",
            "4\n1 3 3 2",
            "5\n4 1 2 5 5",
            "6\n3 2 1 6 5 4",
            "2\n1000000000 0",
            "5\n1 5 1 5 1",
        ],
        big=_big_nextperm,
    ),
]

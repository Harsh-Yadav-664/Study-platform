"""Two pointers and sliding windows: pairs, triples, water, deduping and window lengths."""
from __future__ import annotations

import random
import string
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
    """Leading import lines of the function block move up next to `import sys`."""
    lines = code(func).split("\n")
    head = ["import sys"]
    while lines and lines[0].startswith(("import ", "from ")):
        head.append(lines.pop(0))
    while lines and not lines[0].strip():
        lines.pop(0)
    return "\n".join(head) + "\n\n\n" + "\n".join(lines) + "\n\n" + code(main) + "\n\nmain()\n"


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

def _big_sorted_pair():
    rnd = random.Random(301)
    n = 34_000
    vals = [4 * v for v in rnd.sample(range(-10**6, 10**6), n - 2)]
    x, y = 4 * rnd.randint(-10**5, 10**5) + 1, 4 * rnd.randint(-10**5, 10**5) + 2
    vals += [x, y]
    vals.sort()
    return [f"{n} {x + y}\n{_row(vals)}"]


def _big_triples():
    rnd = random.Random(302)
    n = 1500
    a = [rnd.randint(-5000, 5000) for _ in range(n)]
    b = rnd.sample(range(-100_000, 100_001), n)
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_container():
    rnd = random.Random(303)
    n = 40_000
    a = [rnd.randint(0, 99_999) for _ in range(n)]
    b = [min(i, n - 1 - i) * 3 + rnd.randint(0, 5) for i in range(n)]
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_rain():
    rnd = random.Random(304)
    n = 40_000
    a = [rnd.randint(0, 99_999) for _ in range(n)]
    b = [abs(n // 2 - i) * 4 + rnd.randint(0, 3) for i in range(n)]
    return [f"{n}\n{_row(a)}", f"{n}\n{_row(b)}"]


def _big_dedupe():
    rnd = random.Random(305)
    n = 40_000
    a = sorted(rnd.randint(-30_000, 30_000) for _ in range(n))
    return [f"{n}\n{_row(a)}"]


def _big_norepeat():
    rnd = random.Random(306)
    chars = [chr(c) for c in range(33, 127)]
    s1 = "".join(rnd.choice(chars) for _ in range(100_000))
    s2 = ("".join(chars) * 1100)[:100_000]
    return [s1, s2]


def _big_kinds():
    rnd = random.Random(307)
    n = 40_000
    a = [rnd.choice((3, 141, 59, 26, 5358, 97, 93)) for _ in range(n)]
    b = []
    while len(b) < n:
        b += [rnd.randint(1, 9)] * rnd.randint(1, 40)
    return [f"{n} 3\n{_row(a)}", f"{n} 4\n{_row(b[:n])}"]


def _big_fixed_window():
    rnd = random.Random(308)
    n = 40_000
    return [f"{n} 20000\n{_row(rnd.randint(-9999, 9999) for _ in range(n))}"]


def _big_reach():
    rnd = random.Random(309)
    n = 40_000
    a = [rnd.randint(1, 99) for _ in range(n)]
    return [f"{n} 900000\n{_row(a)}", f"{n} 5000000\n{_row(a)}"]


def _big_repaint():
    rnd = random.Random(310)
    s1 = "".join(rnd.choice("AB") for _ in range(100_000))
    s2 = "".join(rnd.choice(string.ascii_uppercase) for _ in range(100_000))
    return [f"{s1}\n1000", f"{s2}\n50"]


PROBLEMS = [
    problem(
        id="sorted-menu-exact-budget-pair",
        title="Two dishes for an exact budget (sorted menu)",
        difficulty="easy",
        track="dsa",
        patterns=["two-pointers", "arrays"],
        related=["algo-arr-two-pointers"],
        statement="""
            A canteen menu lists `n` dish prices in **increasing order** (some prices repeat). Two friends have a
            meal coupon worth exactly `target` rupees and want **two different dishes** whose prices add up to it.
            Exactly one such pair of positions exists.

            Print the two positions (1-based, smaller first). Use O(1) extra memory: the sorted order is enough.
        """,
        input_format="The first line has `n` and `target`. The second line has `n` integers in non-decreasing order.",
        output_format="Print the two 1-based positions `i < j` separated by a space.",
        constraints=["2 ≤ n ≤ 10^5", "-10^9 ≤ price ≤ 10^9", "exactly one pair of positions adds up to target"],
        hints=[
            "A hash map would work, but the list is sorted. Look at the cheapest and the most expensive dish together.",
            "If those two add up to too little, the cheapest dish can't be part of any pair. If too much, the most expensive can't.",
            "Keep a pointer at each end and move one inward each step, depending on whether the sum is too small or too big.",
        ],
        approach="""
            Put `i` at the start and `j` at the end. Compare `a[i] + a[j]` with `target`:

            - equal: that's the pair;
            - too small: every partner of `a[i]` is at most `a[j]`, so `a[i]` can't be in any pair. Move `i` right;
            - too big: every partner of `a[j]` is at least `a[i]`, so drop `a[j]`. Move `j` left.

            Each move throws away one dish that provably can't be in the answer, so the true pair is never skipped.
            The pointers meet after at most `n` steps: **O(n) time, O(1) space**, against O(n) extra memory for the
            hash-map method and O(n²) for trying all pairs.

            This "shrink from both ends" pattern needs sorted input; it's the inner loop of three-number sums and
            many other problems. Traps: 1-based output, and 32-bit overflow when adding two prices near `10^9` in
            C++ or Java.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def pair_positions(prices: list[int], target: int) -> tuple[int, int]:
                    # prices is sorted; return 1-based (i, j), i < j, with prices[i] + prices[j] == target.
                    return (-1, -1)
                """,
                r"""
                def pair_positions(prices: list[int], target: int) -> tuple[int, int]:
                    i, j = 0, len(prices) - 1
                    while i < j:
                        s = prices[i] + prices[j]
                        if s == target:
                            return (i + 1, j + 1)
                        if s < target:
                            i += 1
                        else:
                            j -= 1
                    return (-1, -1)
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, target = int(data[0]), int(data[1])
                    prices = [int(x) for x in data[2 : 2 + n]]
                    i, j = pair_positions(prices, target)
                    print(i, j)
                """,
            ),
            cpp=(
                r"""
                // prices is sorted; return 1-based {i, j}, i < j, with prices[i] + prices[j] == target.
                pair<int, int> pairPositions(const vector<long long>& prices, long long target) {
                    return {-1, -1};
                }
                """,
                r"""
                pair<int, int> pairPositions(const vector<long long>& prices, long long target) {
                    int i = 0, j = (int)prices.size() - 1;
                    while (i < j) {
                        long long s = prices[i] + prices[j];
                        if (s == target) return {i + 1, j + 1};
                        if (s < target) i++;
                        else j--;
                    }
                    return {-1, -1};
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long target;
                    cin >> n >> target;
                    vector<long long> prices(n);
                    for (auto& p : prices) cin >> p;
                    auto [i, j] = pairPositions(prices, target);
                    cout << i << ' ' << j << '\n';
                }
                """,
            ),
            java=(
                r"""
                // prices is sorted; return 1-based {i, j}, i < j, with prices[i] + prices[j] == target.
                static int[] pairPositions(long[] prices, long target) {
                    return new int[] {-1, -1};
                }
                """,
                r"""
                static int[] pairPositions(long[] prices, long target) {
                    int i = 0, j = prices.length - 1;
                    while (i < j) {
                        long s = prices[i] + prices[j];
                        if (s == target) return new int[] {i + 1, j + 1};
                        if (s < target) i++;
                        else j--;
                    }
                    return new int[] {-1, -1};
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long target = nextLong();
                    long[] prices = new long[n];
                    for (int i = 0; i < n; i++) prices[i] = nextLong();
                    int[] ans = pairPositions(prices, target);
                    System.out.println(ans[0] + " " + ans[1]);
                }
                """,
            ),
        ),
        tests=[
            "6 110\n20 35 40 55 70 95",
            "5 -4\n-9 -6 1 2 8",
            "2 14\n7 7",
            "4 2000000000\n-5 3 1000000000 1000000000",
            "5 11\n1 2 3 4 10",
            "6 0\n-8 -3 -1 2 5 8",
            "7 60\n5 10 10 12 30 30 40",
            "3 -2000000000\n-1000000000 -1000000000 7",
        ],
        big=_big_sorted_pair,
    ),
    problem(
        id="zero-balance-triples",
        title="Three accounts that balance to zero",
        difficulty="medium",
        track="dsa",
        patterns=["two-pointers", "sorting", "arrays"],
        related=["algo-arr-two-pointers"],
        statement="""
            An auditor has `n` ledger entries (credits positive, debits negative; values can repeat). She looks for
            **triples of entries that add up to exactly zero**, but she counts them by value: two triples count
            once if they use the same three values, whatever positions they came from.

            Print how many **distinct value triples** `{x, y, z}` (taken from three different positions) satisfy
            `x + y + z = 0`.
        """,
        input_format="The first line has `n`. The second line has `n` integers.",
        output_format="Print one integer: the number of distinct value triples that sum to zero.",
        constraints=["3 ≤ n ≤ 1500", "-10^5 ≤ value ≤ 10^5"],
        hints=[
            "Sort the entries first. Then fix the smallest value of the triple. What problem is left for the other two?",
            "With `a[i]` fixed, you need two later entries summing to `-a[i]` in a sorted list: two pointers from both ends.",
            "To count each value triple once, skip a fixed value equal to the previous one, and after a match move both pointers past all copies of their values.",
        ],
        approach="""
            **Sort**, then fix the first (smallest) value `a[i]` and solve a two-pointer pair-sum on the part to its
            right with target `-a[i]`: `l = i + 1`, `r = n − 1`; if the sum is too small move `l` right, if too big
            move `r` left.

            Distinct triples come from **skipping duplicates** in two places. Skip `i` when `a[i] == a[i−1]`, since
            that first value was already handled with the same choices. After a match, count it once, then move `l`
            past every copy of `a[l]` and `r` past every copy of `a[r]`, so the same `(y, z)` pair isn't counted
            again. Because the list is sorted, each value triple is found exactly once, as `x ≤ y ≤ z`.

            You can stop as soon as `a[i] > 0`: three positive numbers can't sum to zero.

            **O(n²) time** after an O(n log n) sort, O(1) extra space. Trying all triples is O(n³), about `5·10^8`
            steps at `n = 1500`. Traps: counting position triples instead of value triples, and skipping duplicates
            before recording a match instead of after.
        """,
        complexity="O(n²) time, O(1) extra space",
        **_progs(
            py=(
                r"""
                def zero_triples(values: list[int]) -> int:
                    # Return how many distinct value triples (from three different positions) sum to 0.
                    return 0
                """,
                r"""
                def zero_triples(values: list[int]) -> int:
                    a = sorted(values)
                    n = len(a)
                    count = 0
                    for i in range(n - 2):
                        x = a[i]
                        if x > 0:
                            break
                        if i and x == a[i - 1]:
                            continue
                        l, r = i + 1, n - 1
                        while l < r:
                            s = x + a[l] + a[r]
                            if s < 0:
                                l += 1
                            elif s > 0:
                                r -= 1
                            else:
                                count += 1
                                lv, rv = a[l], a[r]
                                while l < r and a[l] == lv:
                                    l += 1
                                while l < r and a[r] == rv:
                                    r -= 1
                    return count
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    values = [int(x) for x in data[1 : 1 + n]]
                    print(zero_triples(values))
                """,
            ),
            cpp=(
                r"""
                // Return how many distinct value triples (from three different positions) sum to 0.
                long long zeroTriples(vector<long long> a) {
                    return 0;
                }
                """,
                r"""
                long long zeroTriples(vector<long long> a) {
                    sort(a.begin(), a.end());
                    int n = a.size();
                    long long count = 0;
                    for (int i = 0; i + 2 < n && a[i] <= 0; i++) {
                        if (i > 0 && a[i] == a[i - 1]) continue;
                        int l = i + 1, r = n - 1;
                        while (l < r) {
                            long long s = a[i] + a[l] + a[r];
                            if (s < 0) l++;
                            else if (s > 0) r--;
                            else {
                                count++;
                                long long lv = a[l], rv = a[r];
                                while (l < r && a[l] == lv) l++;
                                while (l < r && a[r] == rv) r--;
                            }
                        }
                    }
                    return count;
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
                    cout << zeroTriples(a) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return how many distinct value triples (from three different positions) sum to 0.
                static long zeroTriples(long[] a) {
                    return 0;
                }
                """,
                r"""
                static long zeroTriples(long[] a) {
                    Arrays.sort(a);
                    int n = a.length;
                    long count = 0;
                    for (int i = 0; i + 2 < n && a[i] <= 0; i++) {
                        if (i > 0 && a[i] == a[i - 1]) continue;
                        int l = i + 1, r = n - 1;
                        while (l < r) {
                            long s = a[i] + a[l] + a[r];
                            if (s < 0) l++;
                            else if (s > 0) r--;
                            else {
                                count++;
                                long lv = a[l], rv = a[r];
                                while (l < r && a[l] == lv) l++;
                                while (l < r && a[r] == rv) r--;
                            }
                        }
                    }
                    return count;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    System.out.println(zeroTriples(a));
                }
                """,
            ),
        ),
        tests=[
            "7\n-4 1 3 0 -1 2 -2",
            "6\n2 2 -4 2 -4 1",
            "3\n0 0 0",
            "3\n1 2 3",
            "5\n0 0 0 0 0",
            "8\n-1 -1 -1 2 2 0 1 1",
            "6\n100000 -100000 0 50000 -50000 7",
            "4\n-3 1 1 2",
            "9\n-5 -3 -2 -1 0 1 2 3 5",
        ],
        big=_big_triples,
    ),
    problem(
        id="widest-tank-between-poles",
        title="Biggest water tank between two poles",
        difficulty="medium",
        track="dsa",
        patterns=["two-pointers", "greedy", "arrays"],
        related=["algo-arr-two-pointers"],
        statement="""
            A row of `n` vertical poles stands one metre apart; pole `i` has height `h[i]`. Pick **two poles** and
            stretch a sheet between them to make a tank. The tank holds water up to the **shorter** pole, across
            the distance between them, so its capacity is `min(h[i], h[j]) × (j − i)`.

            Print the largest capacity possible. (The poles in between don't matter.)
        """,
        input_format="The first line has `n`. The second line has `n` integers: the heights.",
        output_format="Print one integer: the maximum capacity.",
        constraints=["2 ≤ n ≤ 10^5", "0 ≤ h[i] ≤ 10^9 (the answer can exceed 32 bits)"],
        hints=[
            "Start with the widest tank: the first and last poles. To find something better, you must give up width. Which end should move?",
            "Moving the *taller* pole inward can never help: the water level stays capped by the shorter one while the width shrinks.",
            "Move the shorter pole inward each step, and keep the best capacity seen.",
        ],
        approach="""
            Start with `i = 0`, `j = n − 1`, the widest choice, and record its capacity. Then move the **shorter**
            pole inward (either one if they're equal) and repeat until the pointers meet.

            Why it's safe to discard the shorter pole, say `h[i] ≤ h[j]`: any other tank using pole `i` pairs it with
            some `k` between `i` and `j`. Its width is smaller than `j − i` and its level is at most `h[i]`, so it
            holds less than the tank `(i, j)` we've already recorded. Pole `i` has nothing more to offer, so
            dropping it loses no answer.

            Every step removes one pole: **O(n) time, O(1) space**, against O(n²) for checking every pair.

            Traps: moving the taller pole (it can skip the best answer), and 32-bit overflow, since `10^9 × 10^5`
            is `10^14`.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def best_tank(h: list[int]) -> int:
                    # Return the largest min(h[i], h[j]) * (j - i) over all pairs i < j.
                    return 0
                """,
                r"""
                def best_tank(h: list[int]) -> int:
                    i, j = 0, len(h) - 1
                    best = 0
                    while i < j:
                        if h[i] <= h[j]:
                            best = max(best, h[i] * (j - i))
                            i += 1
                        else:
                            best = max(best, h[j] * (j - i))
                            j -= 1
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    h = [int(x) for x in data[1 : 1 + n]]
                    print(best_tank(h))
                """,
            ),
            cpp=(
                r"""
                // Return the largest min(h[i], h[j]) * (j - i) over all pairs i < j.
                long long bestTank(const vector<long long>& h) {
                    return 0;
                }
                """,
                r"""
                long long bestTank(const vector<long long>& h) {
                    int i = 0, j = (int)h.size() - 1;
                    long long best = 0;
                    while (i < j) {
                        best = max(best, min(h[i], h[j]) * (j - i));
                        if (h[i] <= h[j]) i++;
                        else j--;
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
                    vector<long long> h(n);
                    for (auto& x : h) cin >> x;
                    cout << bestTank(h) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the largest min(h[i], h[j]) * (j - i) over all pairs i < j.
                static long bestTank(long[] h) {
                    return 0;
                }
                """,
                r"""
                static long bestTank(long[] h) {
                    int i = 0, j = h.length - 1;
                    long best = 0;
                    while (i < j) {
                        best = Math.max(best, Math.min(h[i], h[j]) * (j - i));
                        if (h[i] <= h[j]) i++;
                        else j--;
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] h = new long[n];
                    for (int i = 0; i < n; i++) h[i] = nextLong();
                    System.out.println(bestTank(h));
                }
                """,
            ),
        ),
        tests=[
            "8\n3 9 4 2 6 1 8 2",
            "2\n5 5",
            "2\n0 7",
            "5\n1 1 1 1 1",
            "4\n10 1 1 10",
            "6\n1 2 3 4 5 6",
            "3\n1000000000 1 1000000000",
            "5\n0 0 0 0 0",
            "7\n2 8 1 1 1 8 2",
        ],
        big=_big_container,
    ),
    problem(
        id="rain-trapped-on-rooftops",
        title="Rain trapped between rooftops",
        difficulty="hard",
        track="dsa",
        patterns=["two-pointers", "arrays", "prefix-sums"],
        related=["algo-arr-two-pointers", "algo-arr-prefix"],
        statement="""
            A lane in old Delhi has `n` houses side by side, each one metre wide, with roofs of height `h[i]`. After
            heavy rain, water collects in the dips between taller roofs; water above the first or last house runs
            off the ends of the lane.

            Print the **total amount of water** (in square metres of the side view) that stays trapped.
        """,
        input_format="The first line has `n`. The second line has `n` integers: the roof heights.",
        output_format="Print one integer: the total trapped water.",
        constraints=["1 ≤ n ≤ 10^5", "0 ≤ h[i] ≤ 10^9 (the total can exceed 32 bits)"],
        hints=[
            "Look at a single house. How high can water stand above it? It depends on the tallest roof to its left and the tallest to its right.",
            "Water above house `i` is `min(maxLeft[i], maxRight[i]) − h[i]`. Prefix and suffix maximum arrays give an O(n) solution with O(n) memory.",
            "For O(1) memory, use two pointers from both ends and keep `leftMax` and `rightMax`. Process the side with the smaller max: its water level is already decided.",
        ],
        approach="""
            Water above house `i` reaches `min(L, R)`, where `L` is the tallest roof at or left of `i` and `R` the
            tallest at or right of `i`. So house `i` holds `min(L, R) − h[i]`, and the answer is the sum over all
            houses. Prefix-maximum and suffix-maximum arrays compute this in O(n) time and O(n) memory.

            The **two-pointer** version needs O(1) memory. Keep `i` at the left end with `leftMax`, `j` at the right
            end with `rightMax`. If `leftMax ≤ rightMax`, house `i`'s level is exactly `leftMax`: its true right
            maximum is at least `rightMax`, which is at least `leftMax`, so the left side is the bottleneck. Add
            `leftMax − h[i]` and move `i` right. Otherwise, do the mirror step on the right.

            Each step settles one house: **O(n) time, O(1) space**. A monotonic stack that fills water layer by
            layer also runs in O(n).

            Traps: counting water above the end houses (it runs off), 32-bit overflow of the total, and updating
            the max *after* adding water, which can give negative amounts.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def trapped_water(h: list[int]) -> int:
                    # Return the total water trapped between the roofs.
                    return 0
                """,
                r"""
                def trapped_water(h: list[int]) -> int:
                    i, j = 0, len(h) - 1
                    left_max = right_max = 0
                    total = 0
                    while i <= j:
                        if left_max <= right_max:
                            left_max = max(left_max, h[i])
                            total += left_max - h[i]
                            i += 1
                        else:
                            right_max = max(right_max, h[j])
                            total += right_max - h[j]
                            j -= 1
                    return total
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    h = [int(x) for x in data[1 : 1 + n]]
                    print(trapped_water(h))
                """,
            ),
            cpp=(
                r"""
                // Return the total water trapped between the roofs.
                long long trappedWater(const vector<long long>& h) {
                    return 0;
                }
                """,
                r"""
                long long trappedWater(const vector<long long>& h) {
                    int i = 0, j = (int)h.size() - 1;
                    long long leftMax = 0, rightMax = 0, total = 0;
                    while (i <= j) {
                        if (leftMax <= rightMax) {
                            leftMax = max(leftMax, h[i]);
                            total += leftMax - h[i++];
                        } else {
                            rightMax = max(rightMax, h[j]);
                            total += rightMax - h[j--];
                        }
                    }
                    return total;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    cin >> n;
                    vector<long long> h(n);
                    for (auto& x : h) cin >> x;
                    cout << trappedWater(h) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the total water trapped between the roofs.
                static long trappedWater(long[] h) {
                    return 0;
                }
                """,
                r"""
                static long trappedWater(long[] h) {
                    int i = 0, j = h.length - 1;
                    long leftMax = 0, rightMax = 0, total = 0;
                    while (i <= j) {
                        if (leftMax <= rightMax) {
                            leftMax = Math.max(leftMax, h[i]);
                            total += leftMax - h[i++];
                        } else {
                            rightMax = Math.max(rightMax, h[j]);
                            total += rightMax - h[j--];
                        }
                    }
                    return total;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] h = new long[n];
                    for (int i = 0; i < n; i++) h[i] = nextLong();
                    System.out.println(trappedWater(h));
                }
                """,
            ),
        ),
        tests=[
            "9\n4 1 3 0 2 5 1 2 3",
            "5\n1 2 3 4 5",
            "1\n7",
            "2\n9 9",
            "3\n5 0 5",
            "6\n0 3 0 0 3 0",
            "7\n5 4 3 2 3 4 5",
            "4\n1000000000 0 0 1000000000",
            "8\n2 0 2 0 2 0 2 0",
            "6\n6 1 4 1 2 1",
        ],
        big=_big_rain,
    ),
    problem(
        id="squash-repeats-in-sorted-list",
        title="Squash repeated values in a sorted list",
        difficulty="easy",
        track="dsa",
        patterns=["two-pointers", "arrays"],
        related=["algo-arr-two-pointers", "algo-arr-basics"],
        statement="""
            A sports app keeps a sorted list of jersey numbers, but a sync bug inserted duplicates. Remove the
            duplicates **in place**: rearrange the array so its first `k` cells hold each distinct value once, in
            increasing order, where `k` is the number of distinct values. Don't use a second array.

            Print `k`, then the first `k` cells.
        """,
        input_format="The first line has `n`. The second line has `n` integers in non-decreasing order.",
        output_format="Print `k` on the first line, and the first `k` values (after your in-place change) on the second.",
        constraints=["1 ≤ n ≤ 10^5", "-10^9 ≤ value ≤ 10^9", "the list is sorted in non-decreasing order"],
        hints=[
            "In a sorted list, all copies of a value sit next to each other. When is a value \"new\"?",
            "A value is new exactly when it differs from the last value you *kept*.",
            "Use a write pointer `k`: scan with a read pointer, and when `a[read] != a[k-1]`, copy it to `a[k]` and increase `k`.",
        ],
        approach="""
            Use a **slow write pointer and a fast read pointer**. Keep `a[0]` and set `k = 1`. For each later
            `a[r]`, compare it with the last kept value `a[k−1]`. If it's different, it's the first copy of a new
            value: write it to `a[k]` and increase `k`. If it's equal, skip it.

            Why it works: the list is sorted, so copies are adjacent and a value differs from the last kept one
            exactly when it's new. The write pointer never passes the read pointer, so nothing unread is
            overwritten.

            **O(n) time, O(1) extra space.** Building a set and sorting it is O(n log n) and needs extra memory,
            which breaks the in-place rule.

            Traps: comparing with `a[r−1]` instead of the last *kept* value (fine here, but wrong in the "keep at
            most two copies" variant), and starting `k` at 0, which loses the first value.
        """,
        complexity="O(n) time, O(1) extra space",
        **_progs(
            py=(
                r"""
                def squash_in_place(a: list[int]) -> int:
                    # Rearrange a in place so a[:k] holds each distinct value once, sorted; return k.
                    return 0
                """,
                r"""
                def squash_in_place(a: list[int]) -> int:
                    k = 1
                    for r in range(1, len(a)):
                        if a[r] != a[k - 1]:
                            a[k] = a[r]
                            k += 1
                    return k
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n = int(data[0])
                    a = [int(x) for x in data[1 : 1 + n]]
                    k = squash_in_place(a)
                    print(k)
                    print(" ".join(map(str, a[:k])))
                """,
            ),
            cpp=(
                r"""
                // Rearrange a in place so a[0..k-1] holds each distinct value once, sorted; return k.
                int squashInPlace(vector<long long>& a) {
                    return 0;
                }
                """,
                r"""
                int squashInPlace(vector<long long>& a) {
                    int k = 1;
                    for (size_t r = 1; r < a.size(); r++)
                        if (a[r] != a[k - 1]) a[k++] = a[r];
                    return k;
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
                    int k = squashInPlace(a);
                    cout << k << '\n';
                    for (int i = 0; i < k; i++) cout << a[i] << (i + 1 < k ? " " : "");
                    cout << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Rearrange a in place so a[0..k-1] holds each distinct value once, sorted; return k.
                static int squashInPlace(long[] a) {
                    return 0;
                }
                """,
                r"""
                static int squashInPlace(long[] a) {
                    int k = 1;
                    for (int r = 1; r < a.length; r++)
                        if (a[r] != a[k - 1]) a[k++] = a[r];
                    return k;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long[] a = new long[n];
                    for (int i = 0; i < n; i++) a[i] = nextLong();
                    int k = squashInPlace(a);
                    StringBuilder sb = new StringBuilder();
                    sb.append(k).append('\n');
                    for (int i = 0; i < k; i++) sb.append(i > 0 ? " " : "").append(a[i]);
                    System.out.println(sb);
                }
                """,
            ),
        ),
        tests=[
            "9\n4 4 7 9 9 9 12 15 15",
            "4\n-2 -1 0 3",
            "1\n42",
            "5\n8 8 8 8 8",
            "6\n-1000000000 -1000000000 0 0 1000000000 1000000000",
            "7\n1 2 2 3 3 3 4",
            "2\n5 6",
            "8\n0 0 1 1 1 2 3 3",
        ],
        big=_big_dedupe,
    ),
    problem(
        id="longest-password-run-no-repeat",
        title="Longest stretch with no repeated character",
        difficulty="medium",
        track="dsa",
        patterns=["sliding-window", "hashing", "strings"],
        related=["algo-arr-sliding-window"],
        statement="""
            A password checker scans a long string of keyboard symbols (letters, digits and punctuation; no spaces)
            and reports the length of the **longest contiguous stretch in which no character appears twice**.

            Print that length.
        """,
        input_format="One line with the string `s` (printable ASCII characters, no spaces).",
        output_format="Print one integer: the length of the longest stretch without a repeated character.",
        constraints=["1 ≤ |s| ≤ 10^5", "characters have codes 33 to 126"],
        hints=[
            "If a stretch has no repeats, so does every stretch inside it. Try growing a window to the right and shrinking it from the left only when you must.",
            "When the new character `c` already appears in the window, the window's left edge must jump just past that earlier `c`.",
            "Store the last index of every character. On reading `s[r]`, set `left = max(left, last[s[r]] + 1)`, then update `last` and the best length.",
        ],
        approach="""
            Keep a window `s[left..r]` with no repeats and slide `r` across the string. Record `last[c]`, the most
            recent index of each character. When `s[r]` was last seen at index `p ≥ left`, the window would contain
            it twice, so move `left` to `p + 1`. The `max` in `left = max(left, last[c] + 1)` matters: an old
            occurrence *before* the window must not pull `left` backwards.

            Why it's correct: for each `r`, `left` ends at the smallest start such that `s[left..r]` has no repeats,
            so `r − left + 1` is the longest valid stretch ending at `r`. The best over all `r` is the answer.

            Each index is visited once and `left` only moves forward: **O(n) time, O(Σ) space** for the
            alphabet (here 128). Traps: forgetting the `max` (moving `left` back to an earlier position), and
            shrinking one step at a time with nested loops while recomputing a set, which is slower and easy to get
            wrong.
        """,
        complexity="O(n) time, O(alphabet) space",
        **_progs(
            py=(
                r"""
                def longest_unique_run(s: str) -> int:
                    # Return the length of the longest substring of s with no repeated character.
                    return 0
                """,
                r"""
                def longest_unique_run(s: str) -> int:
                    last: dict[str, int] = {}
                    left = 0
                    best = 0
                    for r, ch in enumerate(s):
                        p = last.get(ch, -1)
                        if p >= left:
                            left = p + 1
                        last[ch] = r
                        if r - left + 1 > best:
                            best = r - left + 1
                    return best
                """,
                r"""
                def main() -> None:
                    print(longest_unique_run(sys.stdin.read().split()[0]))
                """,
            ),
            cpp=(
                r"""
                // Return the length of the longest substring of s with no repeated character.
                int longestUniqueRun(const string& s) {
                    return 0;
                }
                """,
                r"""
                int longestUniqueRun(const string& s) {
                    array<int, 128> last;
                    last.fill(-1);
                    int left = 0, best = 0;
                    for (int r = 0; r < (int)s.size(); r++) {
                        unsigned char c = s[r];
                        left = max(left, last[c] + 1);
                        last[c] = r;
                        best = max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string s;
                    cin >> s;
                    cout << longestUniqueRun(s) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the length of the longest substring of s with no repeated character.
                static int longestUniqueRun(String s) {
                    return 0;
                }
                """,
                r"""
                static int longestUniqueRun(String s) {
                    int[] last = new int[128];
                    Arrays.fill(last, -1);
                    int left = 0, best = 0;
                    for (int r = 0; r < s.length(); r++) {
                        char c = s.charAt(r);
                        left = Math.max(left, last[c] + 1);
                        last[c] = r;
                        best = Math.max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    System.out.println(longestUniqueRun(next()));
                }
                """,
            ),
        ),
        tests=[
            "pa$$w0rd!",
            "aaaa",
            "x",
            "abcdef",
            "abcabcbb",
            "abba",
            "tmmzuxt",
            "A1b2C3a1B2c3",
            "dvdf",
            "!@#!@#$%",
        ],
        big=_big_norepeat,
    ),
    problem(
        id="longest-stretch-few-crop-types",
        title="Longest stretch of fields with at most k crop types",
        difficulty="medium",
        track="dsa",
        patterns=["sliding-window", "hashing", "two-pointers"],
        related=["algo-arr-sliding-window"],
        statement="""
            Along a village road, `n` fields grow crops; field `i` grows crop type `c[i]` (a number). A harvesting
            team can only carry equipment for **at most `k` different crop types** on one trip, and works a
            **contiguous stretch** of fields.

            Print the length of the longest stretch that uses at most `k` distinct crop types.
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers: the crop types.",
        output_format="Print one integer: the length of the longest valid stretch.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ k ≤ n", "1 ≤ c[i] ≤ 10^9"],
        hints=[
            "If a stretch has at most `k` types, any smaller stretch inside it does too. That makes a growing and shrinking window safe.",
            "Extend the right end one field at a time. When the window has more than `k` types, shrink it from the left until it's valid again.",
            "A hash map from type to its count inside the window tells you the number of distinct types (the map's size) in O(1).",
        ],
        approach="""
            Slide a window `[left, r]` and keep `count[type]` for the types inside it. Add field `r`. While the map
            holds more than `k` types, remove field `left` (decrement its count, delete the key at zero) and move
            `left` right. Now the window is the longest valid stretch ending at `r`; record its length.

            Why it's correct: validity is **monotone**. Shrinking a window never adds types, and if `[left, r]` is
            invalid, every window starting further left and ending at `r` is invalid too. So `left` never has to
            move backwards, and for each `r` we stop at the smallest valid `left`.

            Both pointers only move forward: **O(n) expected time, O(k) space** for the map. Traps: deciding the
            number of types from count values instead of deleting zero-count keys (the map's size then lies), and
            shrinking with `if` instead of `while` (that only works in the deliberate "window never shrinks"
            variant, which reports the best length as `n − left` at the end).
        """,
        complexity="O(n) expected time, O(k) space",
        **_progs(
            py=(
                r"""
                def longest_few_types(crops: list[int], k: int) -> int:
                    # Return the length of the longest contiguous stretch with at most k distinct values.
                    return 0
                """,
                r"""
                def longest_few_types(crops: list[int], k: int) -> int:
                    count: dict[int, int] = {}
                    left = 0
                    best = 0
                    for r, c in enumerate(crops):
                        count[c] = count.get(c, 0) + 1
                        while len(count) > k:
                            d = crops[left]
                            count[d] -= 1
                            if count[d] == 0:
                                del count[d]
                            left += 1
                        best = max(best, r - left + 1)
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    crops = [int(x) for x in data[2 : 2 + n]]
                    print(longest_few_types(crops, k))
                """,
            ),
            cpp=(
                r"""
                // Return the length of the longest contiguous stretch with at most k distinct values.
                int longestFewTypes(const vector<long long>& crops, int k) {
                    return 0;
                }
                """,
                r"""
                int longestFewTypes(const vector<long long>& crops, int k) {
                    unordered_map<long long, int> count;
                    int left = 0, best = 0;
                    for (int r = 0; r < (int)crops.size(); r++) {
                        count[crops[r]]++;
                        while ((int)count.size() > k) {
                            auto it = count.find(crops[left++]);
                            if (--it->second == 0) count.erase(it);
                        }
                        best = max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<long long> crops(n);
                    for (auto& x : crops) cin >> x;
                    cout << longestFewTypes(crops, k) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the length of the longest contiguous stretch with at most k distinct values.
                static int longestFewTypes(long[] crops, int k) {
                    return 0;
                }
                """,
                r"""
                static int longestFewTypes(long[] crops, int k) {
                    HashMap<Long, Integer> count = new HashMap<>();
                    int left = 0, best = 0;
                    for (int r = 0; r < crops.length; r++) {
                        count.merge(crops[r], 1, Integer::sum);
                        while (count.size() > k) {
                            long d = crops[left++];
                            int c = count.get(d) - 1;
                            if (c == 0) count.remove(d);
                            else count.put(d, c);
                        }
                        best = Math.max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt(), k = nextInt();
                    long[] crops = new long[n];
                    for (int i = 0; i < n; i++) crops[i] = nextLong();
                    System.out.println(longestFewTypes(crops, k));
                }
                """,
            ),
        ),
        tests=[
            "10 2\n5 3 5 5 8 8 3 8 8 1",
            "5 1\n7 7 2 7 7",
            "1 1\n99",
            "4 4\n1 2 3 4",
            "6 2\n1 2 3 4 5 6",
            "7 3\n4 4 4 4 4 4 4",
            "8 2\n1000000000 1 1000000000 1 2 2 2 1",
            "9 3\n1 2 1 3 4 3 5 3 4",
        ],
        big=_big_kinds,
    ),
    problem(
        id="best-k-day-ticket-sales",
        title="Best k-day stretch of ticket sales",
        difficulty="easy",
        track="dsa",
        patterns=["sliding-window", "arrays"],
        related=["algo-arr-sliding-window"],
        statement="""
            A cinema logs the net ticket revenue for each of `n` days (refunds can make a day negative). The manager
            wants to advertise the best **run of exactly `k` consecutive days**. Print the largest total revenue of
            any `k` consecutive days.
        """,
        input_format="The first line has `n` and `k`. The second line has `n` integers: the daily revenue.",
        output_format="Print one integer: the maximum sum of `k` consecutive days.",
        constraints=["1 ≤ k ≤ n ≤ 10^5", "-10^9 ≤ revenue ≤ 10^9 (use 64-bit sums)"],
        hints=[
            "Adding up `k` numbers for every start is O(n·k). Two neighbouring windows share almost all their days.",
            "Moving the window one day right adds one new day and drops one old day.",
            "Compute the first window's sum, then for each `i ≥ k` do `sum += a[i] − a[i−k]` and keep the maximum.",
        ],
        approach="""
            This is the **fixed-size sliding window**. Sum the first `k` days. To slide the window one day right,
            add the day that enters (`a[i]`) and subtract the day that leaves (`a[i − k]`). After each slide,
            compare with the best so far.

            Why it's correct: the windows starting at `0, 1, …, n − k` are exactly all runs of `k` consecutive
            days, and each update keeps `sum` equal to the current window's total.

            **O(n) time, O(1) space**, against O(n·k) for recomputing every window, which at `n = 10^5` and
            `k = n/2` is billions of additions. Prefix sums give the same O(n) with `P[i+k] − P[i]` but use O(n)
            memory.

            Traps: starting `best` at 0 (all windows may be negative), off-by-one in which day leaves, and 32-bit
            overflow, since `k` days of `10^9` reach `10^14`.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def best_window(revenue: list[int], k: int) -> int:
                    # Return the largest sum of k consecutive values.
                    return 0
                """,
                r"""
                def best_window(revenue: list[int], k: int) -> int:
                    s = sum(revenue[:k])
                    best = s
                    for i in range(k, len(revenue)):
                        s += revenue[i] - revenue[i - k]
                        if s > best:
                            best = s
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, k = int(data[0]), int(data[1])
                    revenue = [int(x) for x in data[2 : 2 + n]]
                    print(best_window(revenue, k))
                """,
            ),
            cpp=(
                r"""
                // Return the largest sum of k consecutive values.
                long long bestWindow(const vector<long long>& revenue, int k) {
                    return 0;
                }
                """,
                r"""
                long long bestWindow(const vector<long long>& revenue, int k) {
                    long long s = 0;
                    for (int i = 0; i < k; i++) s += revenue[i];
                    long long best = s;
                    for (int i = k; i < (int)revenue.size(); i++) {
                        s += revenue[i] - revenue[i - k];
                        best = max(best, s);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n, k;
                    cin >> n >> k;
                    vector<long long> revenue(n);
                    for (auto& x : revenue) cin >> x;
                    cout << bestWindow(revenue, k) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the largest sum of k consecutive values.
                static long bestWindow(long[] revenue, int k) {
                    return 0;
                }
                """,
                r"""
                static long bestWindow(long[] revenue, int k) {
                    long s = 0;
                    for (int i = 0; i < k; i++) s += revenue[i];
                    long best = s;
                    for (int i = k; i < revenue.length; i++) {
                        s += revenue[i] - revenue[i - k];
                        best = Math.max(best, s);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt(), k = nextInt();
                    long[] revenue = new long[n];
                    for (int i = 0; i < n; i++) revenue[i] = nextLong();
                    System.out.println(bestWindow(revenue, k));
                }
                """,
            ),
        ),
        tests=[
            "7 3\n120 -40 300 80 -10 200 50",
            "4 2\n-5 -9 -1 -3",
            "1 1\n-100",
            "5 5\n1 2 3 4 5",
            "6 1\n3 9 2 9 1 4",
            "3 2\n1000000000 1000000000 1000000000",
            "8 4\n0 0 0 0 0 0 0 0",
            "9 3\n5 -2 -2 5 -2 -2 5 6 -20",
        ],
        big=_big_fixed_window,
    ),
    problem(
        id="fewest-coaches-to-seat-target",
        title="Fewest consecutive coaches to seat a group",
        difficulty="medium",
        track="dsa",
        patterns=["sliding-window", "two-pointers", "arrays"],
        related=["algo-arr-sliding-window"],
        statement="""
            A train has `n` coaches in a row, and coach `i` has `a[i]` empty seats (at least one). A school group of
            `s` students wants to sit in **consecutive coaches** so teachers can walk between them. Print the
            **smallest number of consecutive coaches** whose empty seats add up to at least `s`, or `0` if even the
            whole train isn't enough.
        """,
        input_format="The first line has `n` and `s`. The second line has `n` positive integers: the empty seats per coach.",
        output_format="Print one integer: the minimum number of consecutive coaches, or `0`.",
        constraints=["1 ≤ n ≤ 10^5", "1 ≤ a[i] ≤ 10^9", "1 ≤ s ≤ 10^14 (use 64-bit sums)"],
        hints=[
            "All values are positive. What happens to a window's sum when you add a coach on the right, or drop one on the left?",
            "Grow the window until it reaches `s`. Then it's worth trying to drop coaches from the left: the window might still be enough.",
            "For each right end: while `sum ≥ s`, record the window's length, subtract `a[left]` and move `left` right.",
        ],
        approach="""
            Because every coach has a **positive** number of seats, adding a coach always raises the sum and dropping
            one always lowers it. That makes a **variable-size sliding window** work. Move `r` right, adding `a[r]`.
            While the sum is at least `s`, the window is valid: record its length, then remove `a[left]` and move
            `left` right to look for something shorter.

            Why it's correct: for each `r`, the loop stops at the largest `left` whose window still reaches `s`,
            which is the shortest valid window ending at `r`. A later `r` never needs a smaller `left`, so `left`
            never moves back.

            Each pointer moves at most `n` times: **O(n) time, O(1) space**. With prefix sums and binary search it's
            O(n log n), and checking all windows is O(n²).

            Traps: this only works for positive values (negatives break the monotonicity, and you'd need a deque on
            prefix sums), 32-bit overflow, and forgetting to print `0` when the whole train falls short.
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def fewest_coaches(seats: list[int], s: int) -> int:
                    # Return the minimum length of a contiguous run with sum >= s, or 0 if none.
                    return 0
                """,
                r"""
                def fewest_coaches(seats: list[int], s: int) -> int:
                    best = len(seats) + 1
                    total = 0
                    left = 0
                    for r, x in enumerate(seats):
                        total += x
                        while total >= s:
                            if r - left + 1 < best:
                                best = r - left + 1
                            total -= seats[left]
                            left += 1
                    return best if best <= len(seats) else 0
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.buffer.read().split()
                    n, s = int(data[0]), int(data[1])
                    seats = [int(x) for x in data[2 : 2 + n]]
                    print(fewest_coaches(seats, s))
                """,
            ),
            cpp=(
                r"""
                // Return the minimum length of a contiguous run with sum >= s, or 0 if none.
                int fewestCoaches(const vector<long long>& seats, long long s) {
                    return 0;
                }
                """,
                r"""
                int fewestCoaches(const vector<long long>& seats, long long s) {
                    int n = seats.size(), best = n + 1, left = 0;
                    long long total = 0;
                    for (int r = 0; r < n; r++) {
                        total += seats[r];
                        while (total >= s) {
                            best = min(best, r - left + 1);
                            total -= seats[left++];
                        }
                    }
                    return best <= n ? best : 0;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    int n;
                    long long s;
                    cin >> n >> s;
                    vector<long long> seats(n);
                    for (auto& x : seats) cin >> x;
                    cout << fewestCoaches(seats, s) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the minimum length of a contiguous run with sum >= s, or 0 if none.
                static int fewestCoaches(long[] seats, long s) {
                    return 0;
                }
                """,
                r"""
                static int fewestCoaches(long[] seats, long s) {
                    int n = seats.length, best = n + 1, left = 0;
                    long total = 0;
                    for (int r = 0; r < n; r++) {
                        total += seats[r];
                        while (total >= s) {
                            best = Math.min(best, r - left + 1);
                            total -= seats[left++];
                        }
                    }
                    return best <= n ? best : 0;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    int n = nextInt();
                    long s = nextLong();
                    long[] seats = new long[n];
                    for (int i = 0; i < n; i++) seats[i] = nextLong();
                    System.out.println(fewestCoaches(seats, s));
                }
                """,
            ),
        ),
        tests=[
            "8 60\n12 30 5 18 25 40 2 9",
            "4 100\n10 20 30 39",
            "1 5\n5",
            "1 6\n5",
            "5 3\n1 1 1 1 1",
            "6 7\n2 3 1 2 4 3",
            "3 3000000000\n1000000000 1000000000 1000000000",
            "5 4\n1 1 10 1 1",
            "7 15\n5 1 3 5 10 7 4",
        ],
        big=_big_reach,
    ),
    problem(
        id="longest-same-letter-after-repaints",
        title="Longest single-colour run after k repaints",
        difficulty="medium",
        track="dsa",
        patterns=["sliding-window", "strings", "two-pointers"],
        related=["algo-arr-sliding-window"],
        statement="""
            A row of beach huts is painted in colours written as capital letters (`R` red, `B` blue and so on).
            The council can afford to **repaint at most `k` huts**, each to any colour. After repainting, they want
            the **longest possible run of consecutive huts in one colour**.

            Print the length of that run.
        """,
        input_format="The first line has the string of hut colours (capital letters A-Z). The second line has `k`.",
        output_format="Print one integer: the longest run of one colour achievable with at most `k` repaints.",
        constraints=["1 ≤ number of huts ≤ 10^5", "0 ≤ k ≤ number of huts"],
        hints=[
            "Pick a window of huts. If you make it all one colour, which colour should you choose, and how many repaints does that cost?",
            "Keep the most common colour: the cost is `window length − (count of its most frequent letter)`. The window is valid when that's at most `k`.",
            "Slide a window with letter counts. Grow it on the right; while `length − maxCount > k`, shrink from the left. Track the best length.",
        ],
        approach="""
            For a window of huts, the cheapest way to make it one colour is to keep its **most frequent colour** and
            repaint the rest, costing `len − maxCount`. So a window works exactly when `len − maxCount ≤ k`.

            Slide a window with 26 counters. Add hut `r`, update `maxCount`. While `len − maxCount > k`, remove hut
            `left` and move `left` right. The window is then valid, so record its length.

            A neat detail: you don't even have to lower `maxCount` when shrinking. A stale, too-large `maxCount`
            can only keep a window at a length we've **already achieved**, never report a longer one, because the
            best length only grows when a real count beats the old maximum. Recomputing the max over 26 counters is
            also fine and easier to trust.

            **O(n · 26) or O(n) time, O(1) space.** Trying every window and every colour is O(n² · 26). Traps:
            assuming the target colour must be the first hut's colour, and forgetting that `k` can be 0 (then it's
            just the longest existing run).
        """,
        complexity="O(n) time, O(1) space",
        **_progs(
            py=(
                r"""
                def longest_after_repaints(huts: str, k: int) -> int:
                    # Return the longest one-colour run possible after repainting at most k huts.
                    return 0
                """,
                r"""
                def longest_after_repaints(huts: str, k: int) -> int:
                    count = [0] * 26
                    left = 0
                    max_count = 0
                    best = 0
                    for r, ch in enumerate(huts):
                        c = ord(ch) - 65
                        count[c] += 1
                        if count[c] > max_count:
                            max_count = count[c]
                        while r - left + 1 - max_count > k:
                            count[ord(huts[left]) - 65] -= 1
                            left += 1
                        if r - left + 1 > best:
                            best = r - left + 1
                    return best
                """,
                r"""
                def main() -> None:
                    data = sys.stdin.read().split()
                    print(longest_after_repaints(data[0], int(data[1])))
                """,
            ),
            cpp=(
                r"""
                // Return the longest one-colour run possible after repainting at most k huts.
                int longestAfterRepaints(const string& huts, int k) {
                    return 0;
                }
                """,
                r"""
                int longestAfterRepaints(const string& huts, int k) {
                    array<int, 26> count{};
                    int left = 0, maxCount = 0, best = 0;
                    for (int r = 0; r < (int)huts.size(); r++) {
                        maxCount = max(maxCount, ++count[huts[r] - 'A']);
                        while (r - left + 1 - maxCount > k) count[huts[left++] - 'A']--;
                        best = max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                int main() {
                    ios::sync_with_stdio(false);
                    cin.tie(nullptr);
                    string huts;
                    int k;
                    cin >> huts >> k;
                    cout << longestAfterRepaints(huts, k) << '\n';
                }
                """,
            ),
            java=(
                r"""
                // Return the longest one-colour run possible after repainting at most k huts.
                static int longestAfterRepaints(String huts, int k) {
                    return 0;
                }
                """,
                r"""
                static int longestAfterRepaints(String huts, int k) {
                    int[] count = new int[26];
                    int left = 0, maxCount = 0, best = 0;
                    for (int r = 0; r < huts.length(); r++) {
                        maxCount = Math.max(maxCount, ++count[huts.charAt(r) - 'A']);
                        while (r - left + 1 - maxCount > k) count[huts.charAt(left++) - 'A']--;
                        best = Math.max(best, r - left + 1);
                    }
                    return best;
                }
                """,
                r"""
                public static void main(String[] args) throws IOException {
                    String huts = next();
                    int k = nextInt();
                    System.out.println(longestAfterRepaints(huts, k));
                }
                """,
            ),
        ),
        tests=[
            "RBRRBBRB\n2",
            "ABCDE\n0",
            "Z\n0",
            "Z\n1",
            "AAAA\n2",
            "ABAB\n4",
            "AABABBA\n1",
            "XYZXYZXYZ\n3",
            "BBBABBBCBBB\n1",
        ],
        big=_big_repaint,
    ),
]
